"""The viewer's renderer (moderngl, OpenGL 3.3 core): the stage's parts with their textures, bones and animations,
picking by part, and the camera (orbit / pan / zoom in 3D, or the side view: orthographic along -z, the z = 0 plane
the fighters play on). Used by the window's viewport (a QOpenGLWidget's context) and by offscreen renders."""
import math

import numpy as np

from . import formats as FM
from . import render as RD

VS = '''
#version 330
uniform mat4 mvp;
uniform mat4 model;
uniform vec4 uvx;
in vec3 in_pos;
in vec3 in_nrm;
in vec2 in_uv;
in vec4 in_col;
out vec3 v_nrm;
out vec2 v_uv;
out vec4 v_col;
void main() {
    gl_Position = mvp * model * vec4(in_pos, 1.0);
    v_nrm = mat3(model) * in_nrm;
    v_uv = in_uv * uvx.xy + uvx.zw;
    v_col = in_col;
}
'''
FS = '''
#version 330
uniform sampler2D tex;
uniform int lit;
uniform float alpha_ref;
uniform vec4 tint;
uniform vec4 gain;
uniform vec3 amb;
uniform vec3 ldir[3];
uniform vec3 lcol[3];
in vec3 v_nrm;
in vec2 v_uv;
in vec4 v_col;
out vec4 color;
void main() {
    vec4 t = texture(tex, v_uv);
    vec4 c = t * clamp(v_col, 0.0, 2.0) * gain;
    if (c.a < alpha_ref) discard;
    if (lit == 1) {
        vec3 n = normalize(v_nrm);
        vec3 l = amb;
        for (int i = 0; i < 3; i++) l += lcol[i] * max(dot(n, ldir[i]), 0.0);
        c.rgb *= l;
    }
    c.rgb = mix(c.rgb, tint.rgb, tint.a);
    color = c;
}
'''
PICK_FS = '''
#version 330
uniform vec4 pick;
uniform sampler2D tex;
uniform float alpha_ref;
uniform float galpha;
in vec2 v_uv;
in vec4 v_col;
out vec4 color;
void main() {
    if (texture(tex, v_uv).a * v_col.a * galpha < alpha_ref) discard;
    color = pick;
}
'''

# (1.13) the selection's outline: a mask of the selected parts, then a ring around it (the outline colour inside, a dark
# rim outside it, so it reads on light and dark pictures)
OUT_VS = '''
#version 330
in vec2 in_pos;
void main() { gl_Position = vec4(in_pos, 0.0, 1.0); }
'''
OUT_FS = '''
#version 330
uniform sampler2D mask;
uniform vec2 px;
uniform vec4 col;
uniform float r;
out vec4 color;
void main() {
    vec2 uv = gl_FragCoord.xy * px;
    if (texture(mask, uv).r > 0.5) discard;
    float best = 1e9;
    for (int i = 0; i < 24; i++) {
        float a = 6.2831853 * float(i) / 24.0;
        vec2 dir = vec2(cos(a), sin(a));
        for (int k = 1; k <= 5; k++) {
            float d = (r + 1.5) * float(k) / 5.0;
            if (texture(mask, uv + dir * d * px).r > 0.5) { best = min(best, d); break; }
        }
    }
    if (best > r + 1.5) discard;
    color = best <= r ? col : vec4(0.0, 0.0, 0.0, 0.7);
}
'''

# (1.17) a part being placed (the ghost): drawn whole into its own picture, then laid over the view see-through and
# tinted, with a solid rim around its silhouette (it reads over any stage, in front of what would hide it)
GHOST = '\x00ghost:'
GHOST_FS = '''
#version 330
uniform sampler2D img;
uniform vec2 px;
uniform vec4 tint;
uniform float alpha;
out vec4 color;
void main() {
    vec2 uv = gl_FragCoord.xy * px;
    vec4 c = texture(img, uv);
    if (c.a > 0.01) { color = vec4(mix(c.rgb, tint.rgb, tint.a), alpha); return; }
    float e = 0.0;
    for (int i = 0; i < 12; i++) {
        float a = 6.2831853 * float(i) / 12.0;
        vec2 dir = vec2(cos(a), sin(a));
        for (int k = 1; k <= 2; k++) {
            if (texture(img, uv + dir * float(k) * px).a > 0.01) { e = 1.0; }
        }
    }
    if (e < 0.5) discard;
    color = vec4(tint.rgb, 0.95);
}
'''


# ---------------------------------------------------------------- camera
def perspective(fov, aspect, near, far):
    f = 1.0 / math.tan(math.radians(fov) / 2)
    m = np.zeros((4, 4))
    m[0, 0], m[1, 1] = f / aspect, f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = 2 * far * near / (near - far)
    m[3, 2] = -1
    return m


def ortho(l, r, b, t, n, f):
    m = np.eye(4)
    m[0, 0], m[1, 1], m[2, 2] = 2 / (r - l), 2 / (t - b), -2 / (f - n)
    m[0, 3], m[1, 3], m[2, 3] = -(r + l) / (r - l), -(t + b) / (t - b), -(f + n) / (f - n)
    return m


def look_at(eye, target, up=(0, 1, 0)):
    eye, target, up = (np.asarray(x, dtype=np.float64) for x in (eye, target, up))
    f = target - eye
    f /= np.linalg.norm(f)
    s = np.cross(f, up)
    if np.linalg.norm(s) < 1e-9:
        s = np.array([1.0, 0, 0])
    s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = s, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m



def far_layer(doc):
    """(1.12) the parts drawn as the far layer (before the stage, the depth cleared after them): variants.far_parts"""
    from . import variants as VR
    try:
        return VR.far_parts(doc)
    except Exception:               # noqa: BLE001
        return {n for n, p in doc.parts.items() if p.is_background}


def _part_error(renderer, name, e):
    """(1.12) a part that fails to draw is left out (logged once), the others drawn"""
    seen = renderer.__dict__.setdefault('part_errors', {})
    if name not in seen:
        seen[name] = '%s: %s' % (type(e).__name__, e)
        import sys
        print('Sm4shEasyStageEditor: %s not drawn (%s)' % (name, seen[name]), file=sys.stderr)


def clear_depth(fbo):
    """(1.11) the depth buffer cleared, the colours kept: the stage's layer drawn over the background layers (draw
    range 2 and up), however near their models are, as the game draws its far layers behind the stage"""
    cm = fbo.color_mask
    fbo.color_mask = (False, False, False, False)
    fbo.clear(0.0, 0.0, 0.0, 0.0, depth=1.0)
    fbo.color_mask = cm
    fbo.use()                       # (moderngl applies a framebuffer's colour mask when it is used)

class Camera:
    def __init__(self):
        self.side = False
        self.target = np.array([0.0, 20.0, 0.0])
        self.yaw, self.pitch, self.dist = 0.0, 12.0, 330.0
        self.fov = 30.0
        self.half_h = 120.0           # side view: half the height shown (units)
        self.far_layers = True

    def eye(self):
        cy, sy = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        cp, sp = math.cos(math.radians(self.pitch)), math.sin(math.radians(self.pitch))
        return self.target + self.dist * np.array([sy * cp, sp, cy * cp])

    def view(self):
        if self.side:
            return look_at((self.target[0], self.target[1], 5000.0), (self.target[0], self.target[1], 0.0))
        return look_at(self.eye(), self.target)

    def proj(self, w, h):
        a = w / max(1, h)
        if self.side:
            return ortho(-self.half_h * a, self.half_h * a, -self.half_h, self.half_h, 1.0, 400000.0)
        near = max(0.5, self.dist / 200.0)
        far = max(self.dist * 40.0, 400000.0 if self.far_layers else 20000.0)
        return perspective(self.fov, a, near, far)

    def matrix(self, w, h):
        return self.proj(w, h) @ self.view()

    def orbit(self, dx, dy):
        self.yaw -= dx * 0.4
        self.pitch = max(-89.0, min(89.0, self.pitch + dy * 0.4))

    def pan(self, dx, dy, h):
        if self.side:
            k = 2 * self.half_h / max(1, h)
            self.target += np.array([-dx * k, dy * k, 0.0])
            return
        k = 2 * self.dist * math.tan(math.radians(self.fov) / 2) / max(1, h)
        v = self.view()
        right, up = v[0, :3], v[1, :3]
        self.target += (-dx * right + dy * up) * k

    def zoom(self, steps, about=None):
        f = 0.87 ** steps
        if self.side:
            old = self.half_h
            self.half_h = max(2.0, min(200000.0, self.half_h * f))
            if about is not None:
                self.target[:2] = about[:2] + (self.target[:2] - about[:2]) * (self.half_h / old)
        else:
            self.dist = max(5.0, min(500000.0, self.dist * f))

    def frame(self, lo, hi):
        lo, hi = np.asarray(lo, dtype=np.float64), np.asarray(hi, dtype=np.float64)
        c = (lo + hi) / 2
        size = max(1.0, float(np.max(hi - lo)))
        self.target = c.copy()
        if self.side:
            self.target[2] = 0
            self.half_h = max(10.0, max(hi[1] - lo[1], (hi[0] - lo[0]) / 1.6) * 0.6)
        else:
            self.dist = size / (2 * math.tan(math.radians(self.fov) / 2)) * 1.1

    def ray(self, x, y, w, h):
        """(origin, direction) of the ray through pixel (x, y)"""
        inv = np.linalg.inv(self.matrix(w, h))
        nx, ny = 2 * x / max(1, w) - 1, 1 - 2 * y / max(1, h)
        a = inv @ np.array([nx, ny, -1.0, 1.0])
        b = inv @ np.array([nx, ny, 1.0, 1.0])
        a, b = a[:3] / a[3], b[:3] / b[3]
        d = b - a
        return a, d / np.linalg.norm(d)

    def plane_point(self, x, y, w, h):
        """where the ray through pixel (x, y) meets the z = 0 plane (x, y), or None"""
        o, d = self.ray(x, y, w, h)
        if abs(d[2]) < 1e-9:
            return None
        t = -o[2] / d[2]
        if t < 0:
            return None
        p = o + t * d
        return float(p[0]), float(p[1])

    def project(self, pts, w, h):
        """[n, 3] world -> [n, 2] pixels (and [n] depth sign: True in front)"""
        pts = np.asarray(pts, dtype=np.float64).reshape(-1, 3)
        m = self.matrix(w, h)
        q = np.c_[pts, np.ones(len(pts))] @ m.T
        front = q[:, 3] > 1e-6
        q = q[:, :3] / np.where(np.abs(q[:, 3:4]) < 1e-9, 1e-9, q[:, 3:4])
        return np.c_[(q[:, 0] + 1) * w / 2, (1 - q[:, 1]) * h / 2], front

    def state(self):
        return dict(side=self.side, target=list(map(float, self.target)), yaw=self.yaw, pitch=self.pitch,
                    dist=self.dist, half_h=self.half_h)


# ---------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, ctx):
        import moderngl
        self.mgl = moderngl
        self.ctx = ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.pick_prog = ctx.program(vertex_shader=VS, fragment_shader=PICK_FS)
        self.models = {}        # part name -> (key, PartModel, [(vao, vbo, ibo, batch)])
        self.texsets = {}       # part name -> (key, {tex id: moderngl texture})
        white = np.full((4, 4, 4), 255, np.uint8)
        self.white = ctx.texture((4, 4), 4, white.tobytes())
        grey = np.full((4, 4, 4), 128, np.uint8)               # (1.12) a texture id no part has: neutral grey
        grey[..., 3] = 255
        self.missing = ctx.texture((4, 4), 4, grey.tobytes())
        self.pick_fbo = None
        self.pick_size = None

    def release(self):
        for _k, _m, objs in self.models.values():
            for vao, vbo, ibo, _b in objs:
                vao.release()
                vbo.release()
                ibo.release()
        for _k, texs in self.texsets.values():
            for t in texs.values():
                t.release()
        self.models, self.texsets = {}, {}

    def _upload(self, name, part):
        key = RD.part_key(part)
        have = self.models.get(name)
        if have is not None and have[0] == key and have[1].anim_key != RD.anim_key(part):
            have[1].anim = part.animation()          # (1.5) keys edited: the animation only
            have[1].anim_key = RD.anim_key(part)
        if have is None or have[0] != key:
            if have:
                for vao, vbo, ibo, _b in have[2]:
                    vao.release()
                    vbo.release()
                    ibo.release()
            pm = RD.PartModel(part)
            pm.anim_key = RD.anim_key(part)
            objs = []
            for b in pm.batches:
                vbo = self.ctx.buffer(b.verts.astype('f4').tobytes())
                ibo = self.ctx.buffer(b.idx.astype('u4').tobytes())
                vao = self.ctx.vertex_array(self.prog, [(vbo, '3f 3f 2f 4f', 'in_pos', 'in_nrm', 'in_uv', 'in_col')],
                                            ibo)
                objs.append((vao, vbo, ibo, b))
            self.models[name] = (key, pm, objs)
        else:
            have[1].set_pose(part)                  # (1.14) a preview track attached after the stage opened
        tkey = RD.texture_key(part)
        th = self.texsets.get(name)
        if th is None or th[0] != tkey:
            if th:
                for t in th[1].values():
                    t.release()
            texs = {}
            if part.files.get('model.nut'):
                try:
                    imgs = FM.nut_images(part.files['model.nut'])
                except Exception:      # noqa: BLE001
                    imgs = {}
                for tid, img in imgs.items():
                    t = self.ctx.texture((img.shape[1], img.shape[0]), 4, np.ascontiguousarray(img).tobytes())
                    t.build_mipmaps()
                    t.filter = (self.mgl.LINEAR_MIPMAP_LINEAR, self.mgl.LINEAR)
                    t.repeat_x = t.repeat_y = True
                    texs[tid] = t
            self.texsets[name] = (tkey, texs)
        return self.models[name]

    def sync(self, doc):
        for name in list(self.models):
            if name not in doc.parts and not name.startswith(GHOST):
                _k, _m, objs = self.models.pop(name)
                for vao, vbo, ibo, _b in objs:
                    vao.release()
                    vbo.release()
                    ibo.release()
        for name in list(self.texsets):
            if name not in doc.parts and not name.startswith(GHOST):
                for t in self.texsets.pop(name)[1].values():
                    t.release()
        for name, part in doc.parts.items():
            self._upload(name, part)

    def model(self, name):
        m = self.models.get(name)
        return m[1] if m else None

    def _tex(self, part_name, tid):
        t = self.texsets.get(part_name, (None, {}))[1].get(tid)
        if t is None:
            for _k, texs in self.texsets.values():
                if tid in texs:
                    return texs[tid]
            return self.missing
        return t

    DEFAULT_LIGHT = ((0.5, 0.5, 0.5), [((0.3, 0.9, 0.5), (0.65, 0.65, 0.65))])

    def draw(self, doc, cam, w, h, frame=0, visible=None, show_far=True, selected=(), preview=None,
             clear=(0.16, 0.17, 0.19), fbo=None, lights=None, loop=True):
        """preview: {part name: 4x4} extra transforms (a move being dragged)"""
        ctx = self.ctx
        mgl = self.mgl
        self.sync(doc)
        if fbo is not None:
            fbo.use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(*clear, 1.0, depth=1.0)
        ctx.enable(mgl.DEPTH_TEST)
        mvp = cam.matrix(w, h)
        self.prog['mvp'].write(mvp.T.astype('f4').tobytes())
        self.prog['tex'].value = 0
        opaque, blended = [], []
        eye = cam.eye() if not cam.side else np.array([cam.target[0], cam.target[1], 5000.0])
        from . import events as EV
        sched = EV.schedule(doc)                     # (1.9) each keyed part's own clock (once, events)
        far = far_layer(doc)                         # (1.12) the far layer: draw range 2 / 5 and far by geometry
        for name, part in doc.parts.items():
            if visible is not None and name not in visible:
                continue
            if not show_far and part.is_background:
                continue
            try:
                ent = self.models.get(name)
                if ent is None:
                    continue
                _k, pm, objs = ent
                pf, pl = EV.part_frame(doc, name, frame, loop, sched)
                mats = pm.bone_matrices(pf, pl)
                extra = (preview or {}).get(name)
                ls = lights.light_set(part.lightset or 0, frame, loop) if lights is not None else None
                ls = ls or self.DEFAULT_LIGHT
                for vao, vbo, ibo, b, inst in [o + (i,) for i in RD.instance_mats(pm, frame) for o in objs]:
                    m = mats[b.bone] if 0 <= b.bone < len(mats) else np.eye(4)
                    if b.skin is not None and mats:                      # (1.9) a rigged mesh: skinned at the frame
                        key = (pf, pl, pm.anim_key)
                        if getattr(b, 'gl_skin', None) != key:
                            vbo.write(pm.skinned_verts(b, mats, key).astype('f4').tobytes())
                            b.gl_skin = key
                    if inst is not None:                                 # (1.13) a copy its stage's code moves
                        m = inst @ m
                    if extra is not None:
                        m = extra @ m
                    item = (name, vao, b, m, ls, b.at(pf, pl))
                    bg = name in far
                    if b.state.blend:
                        c = b.verts[:, :3].mean(0)
                        wc = m[:3, :3] @ c + m[:3, 3]
                        blended.append((bg, float(np.linalg.norm(wc - eye)), item))
                    else:
                        opaque.append((bg, item))
            except Exception as e:      # noqa: BLE001  (1.12) one part can never blank the view
                _part_error(self, name, e)
        sel = set(selected)
        for layer in (True, False):                  # (1.11) the background layers first, the stage over them
            ctx.disable(mgl.BLEND)
            for bg, it in opaque:
                if bg == layer:
                    self._draw_item(it, sel)
            ctx.enable(mgl.BLEND)
            for bg, _d, it in sorted(blended, key=lambda x: -x[1]):
                if bg != layer:
                    continue
                b = it[2]
                ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE) if b.state.blend == 'add' else \
                    (mgl.SRC_ALPHA, mgl.ONE_MINUS_SRC_ALPHA)
                ctx.depth_mask = False if b.state.blend == 'add' else True
                self._draw_item(it, sel)
            ctx.depth_mask = True
            if layer and (any(bg for bg, _i in opaque) or any(bg for bg, _d, _i in blended)):
                clear_depth(fbo if fbo is not None else ctx.fbo)
        ctx.disable(mgl.BLEND)

    def _draw_item(self, it, sel):
        name, vao, b, m, ls, (g, uv, tex, vis) = it
        if not vis or g[3] <= 0.001:
            return                      # hidden / faded out by its material animation
        mgl = self.mgl
        if b.state.cull:
            self.ctx.enable(mgl.CULL_FACE)
        else:
            self.ctx.disable(mgl.CULL_FACE)
        p = self.prog
        p['model'].write(m.T.astype('f4').tobytes())
        p['lit'].value = 1 if b.state.lit else 0
        p['alpha_ref'].value = b.state.alpha_ref
        p['tint'].value = tuple(getattr(self, 'select_tint', (0.5, 0.83, 1.0, 0.12))) if name in sel else \
            (0.0, 0.0, 0.0, 0.0)
        p['gain'].value = g
        p['uvx'].value = uv
        amb, dirs = ls
        p['amb'].value = tuple(float(x) for x in amb)
        dl = [tuple(float(x) for x in d) for d, _c in dirs] + [(0.0, 1.0, 0.0)] * (3 - len(dirs))
        cl = [tuple(float(x) for x in c) for _d, c in dirs] + [(0.0, 0.0, 0.0)] * (3 - len(dirs))
        p['ldir'].write(np.array(dl[:3], 'f4').tobytes())
        p['lcol'].write(np.array(cl[:3], 'f4').tobytes())
        self._tex(name, tex).use(0)
        vao.render()

    def pick(self, doc, cam, w, h, x, y, frame=0, visible=None, show_far=True, exclude=(), loop=True):
        """the part drawn at pixel (x, y), or None. (1.13) An ID picture drawn the way draw() draws: the far layer
        first and the depth cleared after it, then the stage's layer; see-through materials only where they are seen
        (their alpha, their material animation's), additive glows and hidden / faded meshes never: so what is picked
        is what is seen in front at that pixel, whatever its layer. exclude: parts left out (Alt+click: the next one
        behind)"""
        ids = self.id_image(doc, cam, w, h, frame, visible, show_far, exclude, loop, (int(x), int(h - 1 - y), 1, 1))
        names = list(doc.parts)
        idv = int(ids[0, 0])
        return names[idv - 1] if 0 < idv <= len(names) else None

    def outline(self, doc, cam, w, h, names, frame=0, color=(0.5, 0.83, 1.0, 1.0), width=3.0, fbo=None, loop=True,
                preview=None):
        """(1.13) a ring of the outline colour around the selected parts (their whole silhouette, in front of
        everything), drawn over the picture in fbo"""
        names = [n for n in names if n in self.models]
        if not names:
            return
        ctx, mgl = self.ctx, self.mgl
        if getattr(self, 'out_size', None) != (w, h):
            for o in ('out_fbo', 'out_tex', 'out_depth'):
                if getattr(self, o, None) is not None:
                    getattr(self, o).release()
            self.out_tex = ctx.texture((w, h), 4)
            self.out_tex.filter = (mgl.NEAREST, mgl.NEAREST)
            self.out_tex.repeat_x = self.out_tex.repeat_y = False
            self.out_depth = ctx.depth_renderbuffer((w, h))
            self.out_fbo = ctx.framebuffer([self.out_tex], self.out_depth)
            self.out_size = (w, h)
        if getattr(self, 'out_prog', None) is None:
            self.out_prog = ctx.program(vertex_shader=OUT_VS, fragment_shader=OUT_FS)
            self.out_vbo = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes())
            self.out_vao = ctx.vertex_array(self.out_prog, [(self.out_vbo, '2f', 'in_pos')])
        self.out_fbo.use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(0, 0, 0, 0, depth=1.0)
        ctx.enable(mgl.DEPTH_TEST)
        ctx.disable(mgl.BLEND)
        ctx.disable(mgl.CULL_FACE)
        p = self.pick_prog
        p['mvp'].write(cam.matrix(w, h).T.astype('f4').tobytes())
        p['pick'].value = (1.0, 1.0, 1.0, 1.0)
        if 'galpha' in p:
            p['galpha'].value = 1.0
        from . import events as EV
        sched = EV.schedule(doc)
        for name in names:
            _k, pm, objs = self.models[name]
            pf, pl = EV.part_frame(doc, name, frame, loop, sched)
            mats = pm.bone_matrices(pf, pl)
            extra = (preview or {}).get(name)
            for _vao, vbo, ibo, b, inst in [o + (i,) for i in RD.instance_mats(pm, frame) for o in objs]:
                if not b.at(pf, pl)[3]:
                    continue
                m = mats[b.bone] if 0 <= b.bone < len(mats) else np.eye(4)
                if inst is not None:
                    m = inst @ m
                if extra is not None:
                    m = extra @ m
                p['model'].write(m.T.astype('f4').tobytes())
                p['alpha_ref'].value = max(b.state.alpha_ref, 0.1 if b.state.blend else 0.0)
                if 'uvx' in p:
                    p['uvx'].value = (1.0, 1.0, 0.0, 0.0)
                self._tex(name, b.tex).use(0)
                vao2 = ctx.vertex_array(p, [(vbo, '3f 3f 2f 4f', 'in_pos', 'in_nrm', 'in_uv', 'in_col')], ibo)
                vao2.render()
                vao2.release()
        if fbo is not None:
            fbo.use()
        else:
            ctx.screen.use()
        ctx.viewport = (0, 0, w, h)
        ctx.disable(mgl.DEPTH_TEST)
        ctx.enable(mgl.BLEND)
        ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE_MINUS_SRC_ALPHA)
        self.out_tex.use(0)
        op = self.out_prog
        op['mask'].value = 0
        op['px'].value = (1.0 / w, 1.0 / h)
        op['col'].value = tuple(float(c) for c in color)
        op['r'].value = float(width)
        self.out_vao.render()
        ctx.disable(mgl.BLEND)
        ctx.enable(mgl.DEPTH_TEST)

    # ------------------------------------------------------------ (1.17) the ghost of a part being placed
    def release_ghost(self, keep=()):
        """the ghost's models and textures let go (keep: ghost names still wanted)"""
        for name in [n for n in self.models if n.startswith(GHOST) and n not in keep]:
            for vao, vbo, ibo, _b in self.models.pop(name)[2]:
                vao.release()
                vbo.release()
                ibo.release()
        for name in [n for n in self.texsets if n.startswith(GHOST) and n not in keep]:
            for t in self.texsets.pop(name)[1].values():
                t.release()

    def draw_ghost(self, parts, cam, w, h, fbo=None, tint=(0.35, 0.85, 1.0, 0.25), alpha=0.6):
        """parts: [(key, Part, 4x4 world matrix)] drawn at frame 0 into a picture of their own, then over fbo
        see-through (alpha), tinted (tint's alpha: how much) and rimmed in the tint's colour. Texture-only parts (no
        model.nud) only lend their textures"""
        ctx, mgl = self.ctx, self.mgl
        keys = set()
        for key, part, _m in parts:
            k = GHOST + key
            keys.add(k)
            self._upload(k, part)
        self.release_ghost(keep=keys)
        if getattr(self, 'ghost_size', None) != (w, h):
            for o in ('ghost_fbo', 'ghost_tex', 'ghost_depth'):
                if getattr(self, o, None) is not None:
                    getattr(self, o).release()
            self.ghost_tex = ctx.texture((w, h), 4)
            self.ghost_tex.filter = (mgl.NEAREST, mgl.NEAREST)
            self.ghost_tex.repeat_x = self.ghost_tex.repeat_y = False
            self.ghost_depth = ctx.depth_renderbuffer((w, h))
            self.ghost_fbo = ctx.framebuffer([self.ghost_tex], self.ghost_depth)
            self.ghost_size = (w, h)
        if getattr(self, 'ghost_prog', None) is None:
            self.ghost_prog = ctx.program(vertex_shader=OUT_VS, fragment_shader=GHOST_FS)
            self.ghost_vbo = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes())
            self.ghost_vao = ctx.vertex_array(self.ghost_prog, [(self.ghost_vbo, '2f', 'in_pos')])
        self.ghost_fbo.use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(0, 0, 0, 0, depth=1.0)
        ctx.enable(mgl.DEPTH_TEST)
        ctx.disable(mgl.BLEND)
        mvp = cam.matrix(w, h)
        self.prog['mvp'].write(mvp.T.astype('f4').tobytes())
        self.prog['tex'].value = 0
        for key, part, wm in parts:
            if not part.files.get('model.nud'):
                continue
            ent = self.models.get(GHOST + key)
            if ent is None:
                continue
            _k, pm, objs = ent
            mats = pm.bone_matrices(0, True)
            for vao, vbo, ibo, b in objs:
                m = mats[b.bone] if 0 <= b.bone < len(mats) else np.eye(4)
                if b.skin is not None and mats:
                    k2 = (0, True, pm.anim_key)
                    if getattr(b, 'gl_skin', None) != k2:
                        vbo.write(pm.skinned_verts(b, mats, k2).astype('f4').tobytes())
                        b.gl_skin = k2
                self._draw_item((GHOST + key, vao, b, np.asarray(wm, np.float64) @ m, self.DEFAULT_LIGHT,
                                 b.at(0, True)), ())
        if fbo is not None:
            fbo.use()
        else:
            ctx.screen.use()
        ctx.viewport = (0, 0, w, h)
        ctx.disable(mgl.DEPTH_TEST)
        ctx.disable(mgl.CULL_FACE)
        ctx.enable(mgl.BLEND)
        ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE_MINUS_SRC_ALPHA)
        self.ghost_tex.use(0)
        gp = self.ghost_prog
        gp['img'].value = 0
        gp['px'].value = (1.0 / w, 1.0 / h)
        gp['tint'].value = tuple(float(c) for c in tint)
        gp['alpha'].value = float(alpha)
        self.ghost_vao.render()
        ctx.disable(mgl.BLEND)
        ctx.enable(mgl.DEPTH_TEST)

    def id_image(self, doc, cam, w, h, frame=0, visible=None, show_far=True, exclude=(), loop=True, viewport=None):
        """(1.13) [h, w] (or the viewport's) part numbers (1 + index in doc.parts; 0 none) as drawn"""
        ctx, mgl = self.ctx, self.mgl
        self.sync(doc)
        if self.pick_size != (w, h):
            if self.pick_fbo:
                self.pick_fbo.release()
            self.pick_fbo = ctx.framebuffer(ctx.renderbuffer((w, h)), ctx.depth_renderbuffer((w, h)))
            self.pick_size = (w, h)
        self.pick_fbo.use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(0, 0, 0, 0, depth=1.0)
        ctx.enable(mgl.DEPTH_TEST)
        ctx.disable(mgl.BLEND)
        ctx.disable(mgl.CULL_FACE)
        p = self.pick_prog
        p['mvp'].write(cam.matrix(w, h).T.astype('f4').tobytes())
        names = list(doc.parts)
        from . import events as EV
        sched = EV.schedule(doc)
        far = far_layer(doc)
        items = []
        for k, name in enumerate(names):
            part = doc.parts[name]
            if visible is not None and name not in visible or name in exclude:
                continue
            if not show_far and part.is_background:
                continue
            ent = self.models.get(name)
            if not ent:
                continue
            try:
                _k, pm, objs = ent
                pf, pl = EV.part_frame(doc, name, frame, loop, sched)
                mats = pm.bone_matrices(pf, pl)
                for _vao, vbo, ibo, b, inst in [o + (i,) for i in RD.instance_mats(pm, frame) for o in objs]:
                    g, uv, tex, vis = b.at(pf, pl)
                    if not vis or g[3] <= 0.001 or b.state.blend == 'add':
                        continue
                    m = mats[b.bone] if 0 <= b.bone < len(mats) else np.eye(4)
                    if inst is not None:
                        m = inst @ m
                    if b.skin is not None and mats:
                        key = (pf, pl, pm.anim_key)
                        if getattr(b, 'gl_skin', None) != key:
                            vbo.write(pm.skinned_verts(b, mats, key).astype('f4').tobytes())
                            b.gl_skin = key
                    ref = max(b.state.alpha_ref, 0.1) if b.state.blend else b.state.alpha_ref
                    items.append((name in far, bool(b.state.blend), k + 1, vbo, ibo, b, m, g[3], uv, tex, name))
            except Exception as e:      # noqa: BLE001
                _part_error(self, name, e)
        for layer in (True, False):
            for blend in (False, True):
                for bg, bl, idv, vbo, ibo, b, m, ga, uv, tex, name in items:
                    if bg != layer or bl != blend:
                        continue
                    p['pick'].value = ((idv & 255) / 255.0, ((idv >> 8) & 255) / 255.0, 0.0, 1.0)
                    if 'uvx' in p:
                        p['uvx'].value = tuple(float(v) for v in uv)
                    p['model'].write(m.T.astype('f4').tobytes())
                    p['alpha_ref'].value = max(b.state.alpha_ref, 0.1) if bl else b.state.alpha_ref
                    if 'galpha' in p:
                        p['galpha'].value = float(ga)
                    self._tex(name, tex).use(0)
                    vao2 = ctx.vertex_array(p, [(vbo, '3f 3f 2f 4f', 'in_pos', 'in_nrm', 'in_uv', 'in_col')], ibo)
                    vao2.render()
                    vao2.release()
            if layer and any(it[0] for it in items):
                clear_depth(self.pick_fbo)
        vp = viewport or (0, 0, w, h)
        px = np.frombuffer(self.pick_fbo.read(viewport=vp, components=4), np.uint8).reshape(vp[3], vp[2], 4)
        return px[..., 0].astype(np.int64) | (px[..., 1].astype(np.int64) << 8)


def offscreen(doc, cam, w, h, **kw):
    """an RGBA image [h, w, 4] of the stage drawn offscreen (needs an OpenGL 3.3 context: a display, or EGL)"""
    import moderngl
    if 'lights' not in kw:
        from . import lighting
        kw['lights'] = lighting.Lights(doc.files)
    ctx = moderngl.create_standalone_context(require=330)
    try:
        r = Renderer(ctx)
        fbo = ctx.framebuffer(ctx.renderbuffer((w, h), samples=0), ctx.depth_renderbuffer((w, h)))
        fbo.use()
        r.draw(doc, cam, w, h, fbo=fbo, **kw)
        data = fbo.read(components=4)
        img = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1].copy()
        r.release()
        return img
    finally:
        ctx.release()
