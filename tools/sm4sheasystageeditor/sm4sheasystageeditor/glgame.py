"""(1.7) The game view: the stage drawn as Smash 4 draws it (shading.py has the rules and where each comes from), its
always-on particle effects (stagefx.py), and the picture's glare. Uses the simple renderer's (gl.Renderer) uploaded
models and textures; its own vertex buffers (every UV set), programs and HDR framebuffer.

Passes: the models into a floating-point picture (opaque, then blended far to near, then the particles); the glare
(the over-bright parts, above 1, blurred at a quarter size and added back: the game's own glare settings aren't read,
an approximation); the picture clamped into the window's framebuffer. Selection is tinted as in the simple view; the
overlay (collision, points) is drawn on top by the viewport as always."""
import math

import numpy as np

from . import render as RD
from . import shading as SH
from . import stagefx as FX

VS = '''
#version 330
uniform mat4 mvp;
uniform mat4 model;
uniform vec3 eye;
uniform int lit;
uniform int use_fog;
uniform int use_vcol;
uniform vec3 amb;
uniform vec3 ldir[3];
uniform vec3 lcol[3];
uniform vec4 fogp;
uniform vec3 fogc;
uniform vec4 vgain;
uniform vec4 uvx0;
uniform vec4 uvx1;
uniform vec4 uvx2;
in vec3 in_pos;
in vec3 in_nrm;
in vec2 in_uv0;
in vec2 in_uv1;
in vec2 in_uv2;
in vec4 in_col;
out vec3 v_light;
out vec4 v_k;
out vec3 v_fog;
out vec2 v_uv0;
out vec2 v_uv1;
out vec2 v_uv2;
out vec3 v_nrm;
out vec3 v_view;
void main() {
    vec4 wp = model * vec4(in_pos, 1.0);
    gl_Position = mvp * wp;
    vec3 n = normalize(mat3(model) * in_nrm);
    // the stage programs' per-vertex lighting: light 1 + (ambient + lights 2 and 3), sat(dot(N, -lightDir))
    v_light = vec3(1.0);
    if (lit == 1) {
        v_light = lcol[0] * clamp(dot(n, -ldir[0]), 0.0, 1.0) + amb
                + lcol[1] * clamp(dot(n, -ldir[1]), 0.0, 1.0) + lcol[2] * clamp(dot(n, -ldir[2]), 0.0, 1.0);
    }
    // the per-vertex fog: smoothstep of the eye distance between fogParams x / y, clamped to [z, w]
    float f = 0.0;
    if (use_fog == 1) {
        float d = length(eye - wp.xyz);
        float t = clamp((d - fogp.x) / max(fogp.y - fogp.x, 1e-6), 0.0, 1.0);
        f = min(fogp.w, max(fogp.z, t * t * (3.0 - 2.0 * t)));
    }
    vec4 c = (use_vcol == 1) ? in_col : (use_vcol == 2) ? clamp(in_col, 0.0, 1.0) : vec4(1.0);
    c *= vgain;
    v_k = vec4(c.rgb * (1.0 - f), c.a);
    v_fog = fogc * f;
    v_uv0 = (in_uv0 + uvx0.zw) * uvx0.xy;
    v_uv1 = (in_uv1 + uvx1.zw) * uvx1.xy;
    v_uv2 = (in_uv2 + uvx2.zw) * uvx2.xy;
    v_nrm = n;
    v_view = eye - wp.xyz;
}
'''
FS = '''
#version 330
uniform sampler2D t0;
uniform sampler2D t1;
uniform sampler2D t2;
uniform int mode;
uniform int refl;
uniform vec3 diffuse;
uniform vec4 g1;
uniform vec4 g2;
uniform vec4 g3;
uniform vec3 refl_col;
uniform float alpha_ref;
uniform vec4 tint;
in vec3 v_light;
in vec4 v_k;
in vec3 v_fog;
in vec2 v_uv0;
in vec2 v_uv1;
in vec2 v_uv2;
in vec3 v_nrm;
in vec3 v_view;
out vec4 color;
void main() {
    vec4 a = texture(t0, v_uv0);
    vec3 c;
    float alpha;
    if (mode == 1) {            // colour layers: mix(t0 g1, t1 g2, t1.a g2.w) + t2 g3 t2.a g3.w
        vec4 b = texture(t1, v_uv1);
        vec4 d = texture(t2, v_uv2);
        c = mix(a.rgb * g1.rgb, b.rgb * g2.rgb, b.a * g2.w) + d.rgb * g3.rgb * d.a * g3.w;
        alpha = a.a;
    } else if (mode == 2) {     // the 0xE46... grass: t1 + t0 g1 g1.w t1.a
        vec4 b = texture(t1, v_uv1);
        c = b.rgb + a.rgb * g1.rgb * g1.w * b.a;
        alpha = b.a;
    } else {
        c = a.rgb;
        alpha = a.a;
    }
    vec3 base = diffuse * c * v_light;
    if (refl == 1) {            // 0xA6...: a screen blend of the reflection, t0.a x cube x reflectionParams.x
        vec3 r = refl_col * a.a;
        base = max(base, r + clamp(base, 0.0, 1.0) * clamp(1.0 - r, 0.0, 1.0));
    }
    vec3 col = base * v_k.rgb + v_fog;
    float al = alpha * v_k.a;
    if (al < alpha_ref) discard;
    col = mix(col, tint.rgb, tint.a);
    color = vec4(max(col, vec3(0.0)), al);
}
'''
FX_VS = '''
#version 330
uniform mat4 mvp;
in vec3 in_pos;
in vec2 in_uv;
in vec4 in_col;
out vec2 v_uv;
out vec4 v_col;
void main() {
    gl_Position = mvp * vec4(in_pos, 1.0);
    v_uv = in_uv;
    v_col = in_col;
}
'''
FX_FS = '''
#version 330
uniform sampler2D tex;
uniform int red_alpha;
in vec2 v_uv;
in vec4 v_col;
out vec4 color;
void main() {
    vec4 t = texture(tex, v_uv);
    float a = (red_alpha == 1) ? t.r : t.a;
    color = vec4(v_col.rgb * t.rgb, clamp(v_col.a * a, 0.0, 1.0));
}
'''
QUAD_VS = '''
#version 330
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
'''
BRIGHT_FS = '''
#version 330
uniform sampler2D src;
in vec2 v_uv;
out vec4 color;
void main() {
    vec3 c = texture(src, v_uv).rgb;
    color = vec4(clamp(c - vec3(1.0), 0.0, 1.0), 1.0);
}
'''
BLUR_FS = '''
#version 330
uniform sampler2D src;
uniform vec2 step;
in vec2 v_uv;
out vec4 color;
void main() {
    float w[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
    vec3 c = texture(src, v_uv).rgb * w[0];
    for (int i = 1; i < 5; i++) {
        c += texture(src, v_uv + step * float(i)).rgb * w[i];
        c += texture(src, v_uv - step * float(i)).rgb * w[i];
    }
    color = vec4(c, 1.0);
}
'''
COMPOSE_FS = '''
#version 330
uniform sampler2D src;
uniform sampler2D glare;
uniform float glare_k;
in vec2 v_uv;
out vec4 color;
void main() {
    vec3 c = texture(src, v_uv).rgb + texture(glare, v_uv).rgb * glare_k;
    color = vec4(clamp(c, 0.0, 1.0), 1.0);
}
'''
FOG = True             # (tests) off: the same picture without fog
GLARE = 1.0            # the glare's strength (not read from the game: render_param.bin's glare values aren't mapped)
DEFAULT_SET = {'ambient': (0.5, 0.5, 0.5), 'dirs': [((-0.3, -0.9, -0.5), (0.65, 0.65, 0.65))], 'fog': (1.0, 1.0, 1.0)}

# NUD blending factors (Smash Forge's table, NudEnums.cs, not confirmed in the game's code; but source 3 one, the
# premultiplied blend an earlier stage conversion's smoke loaded with in game, and source 4 one: Kongo Jungle 64's
# backdrop, 4 / 0, drawn black by Forge's zero)
SRC = {0: 'ONE', 1: 'SRC_ALPHA', 2: 'ONE', 3: 'ONE', 4: 'ONE', 5: 'SRC_ALPHA', 6: 'DST_ALPHA', 7: 'DST_ALPHA',
       8: 'DST_COLOR', 10: 'DST_COLOR'}
DST = {0: 'ZERO', 1: 'ONE_MINUS_SRC_ALPHA', 2: 'ONE', 3: 'ONE', 4: 'SRC_ALPHA', 5: 'SRC_ALPHA',
       6: 'ONE_MINUS_DST_ALPHA',
       7: 'ONE', 8: 'ZERO', 10: 'ZERO'}


def eye_of(cam):
    """the camera's place for the fog's distances: the 3D eye, or in the side view the eye of a 30-degree camera
    framing the same height"""
    if cam.side:
        return np.array([cam.target[0], cam.target[1], cam.half_h / math.tan(math.radians(15.0))])
    return cam.eye()


class GameRenderer:
    def __init__(self, base):
        """base: the window's gl.Renderer (its models, textures and context)"""
        self.base = base
        self.ctx = base.ctx
        self.mgl = base.mgl
        ctx = self.ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.fx_prog = ctx.program(vertex_shader=FX_VS, fragment_shader=FX_FS)
        self.bright = ctx.program(vertex_shader=QUAD_VS, fragment_shader=BRIGHT_FS)
        self.blur = ctx.program(vertex_shader=QUAD_VS, fragment_shader=BLUR_FS)
        self.compose = ctx.program(vertex_shader=QUAD_VS, fragment_shader=COMPOSE_FS)
        self.quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes())
        self.qvaos = {p: ctx.vertex_array(p, [(self.quad, '2f', 'in_pos')])
                      for p in (self.bright, self.blur, self.compose)}
        self.vaos = {}           # part name -> (PartModel, [(vao, vbo)])
        self.curves = {}         # part name -> (mta key, {hash: curves})
        self.mats = {}           # id(batch) -> shading.Material
        self.fx_tex = {}         # (ptcl id, emitter offset) -> (texture, uv scale, red alpha)
        self.fx_buf = None
        self.size = None
        self.targets = None
        self.effects = None      # (files key, stagefx.StageEffects)
        self.stats = {}

    # ------------------------------------------------------------ resources
    def release(self):
        for _pm, objs in self.vaos.values():
            for vao, vbo in objs:
                vao.release()
                vbo.release()
        self.vaos = {}
        for t, _s, _r in self.fx_tex.values():
            t.release()
        self.fx_tex = {}
        self._release_targets()

    def _release_targets(self):
        if self.targets:
            for o in self.targets.values():
                o.release()
        self.targets = None

    def _targets(self, w, h):
        if self.size == (w, h) and self.targets:
            return self.targets
        self._release_targets()
        ctx = self.ctx
        t = {}
        t['hdr'] = ctx.texture((w, h), 4, dtype='f2')
        t['depth'] = ctx.depth_renderbuffer((w, h))
        t['fbo'] = ctx.framebuffer([t['hdr']], t['depth'])
        qw, qh = max(1, w // 4), max(1, h // 4)
        for k in ('g1', 'g2'):
            t[k] = ctx.texture((qw, qh), 4, dtype='f2')
            t[k].repeat_x = t[k].repeat_y = False
            t['f' + k] = ctx.framebuffer([t[k]])
        t['hdr'].repeat_x = t['hdr'].repeat_y = False
        self.targets, self.size = t, (w, h)
        return t

    def _vaos(self, name, pm):
        have = self.vaos.get(name)
        if have is not None and have[0] is pm:
            return have[1]
        if have is not None:
            for vao, vbo in have[1]:
                vao.release()
                vbo.release()
        ent = self.base.models.get(name)
        objs = []
        for _vao, _vbo, ibo, b in ent[2]:
            v = b.verts
            n = len(v)
            uvs = getattr(b, 'uvs', None) or [v[:, 6:8]]
            arr = np.zeros((n, 16), np.float32)
            arr[:, 0:3], arr[:, 3:6] = v[:, 0:3], v[:, 3:6]
            for k in range(3):
                u = uvs[k] if k < len(uvs) and len(uvs[k]) == n else uvs[0] if len(uvs[0]) == n else v[:, 6:8]
                arr[:, 6 + 2 * k:8 + 2 * k] = u
            arr[:, 12:16] = v[:, 8:12] * (127.0 / 127.5)        # byte / 127 -> 2 x byte / 255, as the programs
            if b.skin is not None:
                b.game_arr = arr                     # (1.9) a rigged mesh: its positions / normals written each frame
                b.game_skin = None
            vbo = self.ctx.buffer(arr.tobytes())
            vao = self.ctx.vertex_array(self.prog, [(vbo, '3f 3f 2f 2f 2f 4f', 'in_pos', 'in_nrm', 'in_uv0', 'in_uv1',
                                                     'in_uv2', 'in_col')], ibo)
            objs.append((vao, vbo))
        self.vaos[name] = (pm, objs)
        return objs

    def _curves(self, part):
        import zlib
        data = part.files.get('model.mta', b'')
        key = (len(data), zlib.crc32(data))
        have = self.curves.get(part.name)
        if have is None or have[0] != key:
            have = (key, SH.mta_curves(data) if data else {})
            self.curves[part.name] = have
        return have[1]

    def _material(self, b):
        m = self.mats.get(id(b))
        if m is None or m[0] is not b:
            m = (b, SH.Material(getattr(b, 'mat', None)))
            self.mats[id(b)] = m
        return m[1]

    # ------------------------------------------------------------ drawing
    def draw(self, doc, cam, w, h, frame=0, visible=None, show_far=True, selected=(), preview=None,
             clear=(0.16, 0.17, 0.19), fbo=None, lights=None, loop=True, effects=True):
        from .gl import far_layer, _part_error
        ctx, mgl, base = self.ctx, self.mgl, self.base
        base.sync(doc)
        for name in list(self.vaos):
            if name not in doc.parts:
                for vao, vbo in self.vaos.pop(name)[1]:
                    vao.release()
                    vbo.release()
        t = self._targets(w, h)
        t['fbo'].use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(*clear, 1.0, depth=1.0)
        ctx.enable(mgl.DEPTH_TEST)
        vp = cam.matrix(w, h)
        eye = eye_of(cam)
        p = self.prog
        p['mvp'].write(vp.T.astype('f4').tobytes())
        p['eye'].value = tuple(float(x) for x in eye)
        for k, n in enumerate(('t0', 't1', 't2')):
            if n in p:
                p[n].value = k
        opaque, blended = [], []
        sel = set(selected)
        n_batches = 0
        from . import events as EV
        sched = EV.schedule(doc)                     # (1.9) each keyed part's own clock (once, events)
        far = far_layer(doc)                         # (1.12) the far layer: draw range 2 / 5 and far by geometry
        for name, part in doc.parts.items():
            if visible is not None and name not in visible:
                continue
            if not show_far and part.is_background:
                continue
            try:
                ent = base.models.get(name)
                if ent is None:
                    continue
                _k, pm, objs = ent
                mine = self._vaos(name, pm)
                pf, pl = EV.part_frame(doc, name, frame, loop, sched)
                mats = pm.bone_matrices(pf, pl)
                extra = (preview or {}).get(name)
                ls = lights.game_set(part.lightset or 0, frame, loop) if lights is not None else None
                ls = ls or DEFAULT_SET
                curves = self._curves(part)
                for (vao, _vbo), (_v0, _b0, _i0, b), inst in [(a, o, i) for i in RD.instance_mats(pm, frame)
                                                               for a, o in zip(mine, objs)]:
                    g, _uv, tex, vis = b.at(pf, pl)
                    if not vis:
                        continue
                    m = mats[b.bone] if 0 <= b.bone < len(mats) else np.eye(4)
                    if inst is not None:                                 # (1.13) a copy its stage's code moves
                        m = inst @ m
                    if b.skin is not None and mats and getattr(b, 'game_arr', None) is not None:     # (1.9) skinned
                        key = (pf, pl, pm.anim_key)
                        if b.game_skin != key:
                            pos, nrm = pm.skinned(b, mats, key)
                            b.game_arr[:, 0:3], b.game_arr[:, 3:6] = pos, nrm
                            _vbo.write(b.game_arr.tobytes())
                            b.game_skin = key
                    if extra is not None:
                        m = extra @ m
                    item = (name, vao, b, m, ls, tex, curves.get(SH_hash(b), {}), name in sel, pf, pl)
                    n_batches += 1
                    bg = name in far
                    if b.state.blend:
                        c = b.verts[:, :3].mean(0)
                        wc = m[:3, :3] @ c + m[:3, 3]
                        blended.append((bg, float(np.linalg.norm(wc - eye)), item))
                    else:
                        opaque.append((bg, item))
            except Exception as e:      # noqa: BLE001  (1.12) one part can never blank the view
                _part_error(self, name, e)
        from .gl import clear_depth
        for layer in (True, False):                  # (1.11) the background layers first, the stage over them
            ctx.disable(mgl.BLEND)
            for bg, it in opaque:
                if bg == layer:
                    self._draw_item(it, it[8], it[9])
            ctx.enable(mgl.BLEND)
            for bg, _d, it in sorted(blended, key=lambda x: -x[1]):
                if bg == layer:
                    self._draw_item(it, it[8], it[9])
            ctx.depth_mask = True
            if layer and (any(bg for bg, _i in opaque) or any(bg for bg, _d, _i in blended)):
                clear_depth(t['fbo'])
        n_particles = 0
        if effects:
            n_particles = self._draw_effects(doc, cam, w, h, frame)
        ctx.disable(mgl.BLEND)
        ctx.disable(mgl.CULL_FACE)
        ctx.disable(mgl.DEPTH_TEST)
        self._post(t, w, h, fbo)
        self.stats = {'batches': n_batches, 'particles': n_particles}

    def _draw_item(self, it, frame, loop):
        name, vao, b, m, ls, tex, curves, selected = it[:8]
        mat = self._material(b)
        mgl, ctx, p = self.mgl, self.ctx, self.prog
        vc, gl3 = SH.gains(mat, curves, frame, loop)
        if vc[3] <= 0.001 and not mat.layers > 1:
            return
        if b.state.blend:
            src = SRC.get(getattr(b.mat, 'src', 0) if getattr(b, 'mat', None) is not None else 1, 'SRC_ALPHA')
            dst = DST.get(getattr(b.mat, 'dst', 0) if getattr(b, 'mat', None) is not None else 1, 'ONE_MINUS_SRC_ALPHA')
            if getattr(b, 'mat', None) is None or (b.mat.src == 0 and b.mat.dst == 0):
                src, dst = 'SRC_ALPHA', 'ONE_MINUS_SRC_ALPHA'      # (an MTA opacity curve: drawn blended)
            ctx.blend_func = (getattr(mgl, src), getattr(mgl, dst))
            ctx.depth_mask = dst != 'ONE'
        if b.state.cull:
            ctx.enable(mgl.CULL_FACE)
        else:
            ctx.disable(mgl.CULL_FACE)
        p['model'].write(m.T.astype('f4').tobytes())
        put = lambda k, v: k in p and setattr(p[k], 'value', v)       # noqa: E731
        put('lit', 1 if mat.lit else 0)
        put('use_fog', 1 if mat.fog and FOG else 0)
        put('use_vcol', (2 if mat.vcol_clamp else 1) if mat.vcol else 0)
        amb = tuple(float(x) for x in ls['ambient'])
        dirs = list(ls['dirs'])[:3]
        dl = [tuple(float(x) for x in d) for d, _c in dirs] + [(0.0, -1.0, 0.0)] * (3 - len(dirs))
        cl = [tuple(float(x) for x in c) for _d, c in dirs] + [(0.0, 0.0, 0.0)] * (3 - len(dirs))
        put('amb', amb)
        if 'ldir' in p:
            p['ldir'].write(np.array(dl, 'f4').tobytes())
            p['lcol'].write(np.array(cl, 'f4').tobytes())
        put('fogp', tuple(float(x) for x in mat.fog_params))
        put('fogc', tuple(float(x) for x in (ls.get('fog') or (1.0, 1.0, 1.0))))
        put('vgain', tuple(float(x) for x in vc))
        uvs = SH.uv_params(mat, curves, frame, loop)
        for k in range(3):
            put('uvx%d' % k, tuple(float(x) for x in uvs[k]))
        put('mode', mat.mode())
        put('diffuse', tuple(float(x) for x in mat.diffuse))
        put('g1', tuple(float(x) for x in gl3[0]))
        put('g2', tuple(float(x) for x in gl3[1]))
        put('g3', tuple(float(x) for x in gl3[2]))
        put('alpha_ref', b.state.alpha_ref)
        put('tint', tuple(getattr(self.base, 'select_tint', (0.5, 0.83, 1.0, 0.12))) if selected else
            (0.0, 0.0, 0.0, 0.0))
        texs = [tex] + mat.textures[1:3] if mat.textures else [tex]
        refl = 0
        if mat.reflection:
            refl = 1
            cube = self._mean(name, mat.textures[-1])
            k = float((mat.p.get('NU_reflectionParams') or [0.0])[0])
            put('refl_col', tuple(float(c) * k for c in cube))
        put('refl', refl)
        for unit in range(3):
            tid = texs[unit] if unit < len(texs) else tex
            self.base._tex(name, tid).use(unit)
        vao.render()

    def _mean(self, part_name, tid):
        """a texture's average colour (the reflection cube, its faces not decoded)"""
        key = ('mean', part_name, tid)
        if key not in self.mats:
            t = self.base._tex(part_name, tid)
            try:
                img = np.frombuffer(t.read(), np.uint8).reshape(-1, 4)
                self.mats[key] = tuple(img[:, :3].mean(0) / 255.0)
            except Exception:      # noqa: BLE001
                self.mats[key] = (0.5, 0.5, 0.5)
        return self.mats[key]

    # ------------------------------------------------------------ the particles
    def stage_effects(self, doc):
        import zlib
        names = sorted(n for n in doc.files if n.startswith('effect/'))
        key = tuple((n, len(doc.files[n]), zlib.crc32(doc.files[n])) for n in names)
        if self.effects is None or self.effects[0] != key:
            self.effects = (key, FX.StageEffects(doc.files))
            for t, _s, _r in self.fx_tex.values():
                t.release()
            self.fx_tex = {}
        return self.effects[1]

    def _fx_texture(self, fx, e):
        key = e.offset
        if key not in self.fx_tex:
            got = fx.ptcl.texture(e)
            if got is None:
                img, scale, red = np.full((4, 4, 4), 255, np.uint8), (1.0, 1.0), False
            else:
                img, scale, red = got
            t = self.ctx.texture((img.shape[1], img.shape[0]), 4, np.ascontiguousarray(img).tobytes())
            t.build_mipmaps()
            t.filter = (self.mgl.LINEAR_MIPMAP_LINEAR, self.mgl.LINEAR)
            self.fx_tex[key] = (t, scale, red)
        return self.fx_tex[key]

    def _draw_effects(self, doc, cam, w, h, frame):
        fx = self.stage_effects(doc)
        if fx.ptcl is None or not fx.drawn:
            return 0
        ctx, mgl, p = self.ctx, self.mgl, self.fx_prog
        view = cam.view()
        right, up = view[0, :3], view[1, :3]
        p['mvp'].write(cam.matrix(w, h).T.astype('f4').tobytes())
        p['tex'].value = 0
        ctx.enable(mgl.BLEND)
        ctx.enable(mgl.DEPTH_TEST)
        ctx.disable(mgl.CULL_FACE)
        ctx.depth_mask = False
        total = 0
        for e, place, parts in fx.frame(frame):
            if not len(parts):
                continue
            tex, scale, red = self._fx_texture(fx, e)
            lin = FX.emitter_matrix(e, place)[:3, :3]
            q = FX.quads(e, parts, right, up, lin)
            n = len(parts)
            uv = np.array([[0, 0], [scale[0], 0], [scale[0], scale[1]], [0, scale[1]]], np.float32)
            arr = np.zeros((n, 4, 9), np.float32)
            arr[:, :, 0:3] = q
            arr[:, :, 3:5] = uv
            arr[:, :, 5:9] = parts.rgba[:, None, :]
            idx = (np.arange(n)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).astype('u4')
            vbo = ctx.buffer(arr.tobytes())
            ibo = ctx.buffer(idx.tobytes())
            vao = ctx.vertex_array(p, [(vbo, '3f 2f 4f', 'in_pos', 'in_uv', 'in_col')], ibo)
            p['red_alpha'].value = 1 if red else 0
            tex.use(0)
            if e.blend == 1:
                ctx.blend_equation = mgl.FUNC_ADD
                ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE)
            elif e.blend == 2:
                ctx.blend_equation = mgl.FUNC_REVERSE_SUBTRACT
                ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE)
            else:
                ctx.blend_equation = mgl.FUNC_ADD
                ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE_MINUS_SRC_ALPHA)
            vao.render()
            vao.release()
            vbo.release()
            ibo.release()
            total += n
        ctx.blend_equation = mgl.FUNC_ADD
        ctx.depth_mask = True
        return total

    # ------------------------------------------------------------ the picture
    def _post(self, t, w, h, fbo):
        ctx = self.ctx
        qw, qh = max(1, w // 4), max(1, h // 4)
        t['fg1'].use()
        ctx.viewport = (0, 0, qw, qh)
        t['hdr'].use(0)
        self.bright['src'].value = 0
        self.qvaos[self.bright].render()
        for src, dst, step in (('g1', 'fg2', (1.0 / qw, 0.0)), ('g2', 'fg1', (0.0, 1.0 / qh))):
            t[dst].use()
            t[src].use(0)
            self.blur['src'].value = 0
            self.blur['step'].value = step
            self.qvaos[self.blur].render()
        if fbo is not None:
            fbo.use()
        else:
            ctx.screen.use()
        ctx.viewport = (0, 0, w, h)
        t['hdr'].use(0)
        t['g1'].use(1)
        self.compose['src'].value = 0
        self.compose['glare'].value = 1
        self.compose['glare_k'].value = GLARE
        self.qvaos[self.compose].render()


def SH_hash(b):
    from . import render as RD
    return RD.material_hash(getattr(b, 'mat', None))


def offscreen(doc, cam, w, h, **kw):
    """an RGBA image [h, w, 4] of the stage in the game view drawn offscreen (an OpenGL 3.3 context)"""
    import moderngl
    from . import gl as G
    if 'lights' not in kw:
        from . import lighting
        kw['lights'] = lighting.Lights(doc.files)
    ctx = moderngl.create_standalone_context(require=330)
    try:
        r = G.Renderer(ctx)
        g = GameRenderer(r)
        fbo = ctx.framebuffer(ctx.renderbuffer((w, h)), ctx.depth_renderbuffer((w, h)))
        g.draw(doc, cam, w, h, fbo=fbo, **kw)
        data = fbo.read(components=4)
        img = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1].copy()
        stats = dict(g.stats)
        g.release()
        r.release()
        return img, stats
    finally:
        ctx.release()
