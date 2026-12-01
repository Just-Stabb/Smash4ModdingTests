"""(1.7) The game view on the GPU (needs an OpenGL 3.3 context: run_all runs it under xvfb-run): its programs against the
reference maths (shading.py), and pictures of the game's stages (game view, and the simple view beside it).

    python3 render_gl_test.py OUT STAGE_FOLDER...      (Battlefield first; prints ok / FAIL lines, 'N checks, M failed')
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
RES = []


def check(what, got, want=True):
    ok = got == want
    RES.append(ok)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    sys.stdout.flush()


def program_checks(ctx):
    """one pixel of each kind of material through glgame's programs against shading.shade / the layer formula"""
    from sm4sheasystageeditor import glgame as GG
    from sm4sheasystageeditor import shading as SH
    import nud
    p = ctx.program(vertex_shader=GG.VS, fragment_shader=GG.FS)
    w = h = 8
    fbo = ctx.framebuffer([ctx.texture((w, h), 4, dtype='f4')])
    pos = np.array([[-1, -1, 0], [3, -1, 0], [-1, 3, 0]], np.float32)
    arr = np.zeros((3, 16), np.float32)
    arr[:, 0:3] = pos
    arr[:, 3:6] = (0, 1, 0)
    arr[:, 12:16] = (1.0, 1.0, 1.0, 1.0)
    vbo = ctx.buffer(arr.tobytes())
    vao = ctx.vertex_array(p, [(vbo, '3f 3f 2f 2f 2f 4f', 'in_pos', 'in_nrm', 'in_uv0', 'in_uv1', 'in_uv2', 'in_col')])

    def tex(rgba):
        return ctx.texture((1, 1), 4, np.array(rgba, np.uint8).tobytes())
    ls = {'ambient': (0.1, 0.12, 0.14), 'dirs': [((0.0, -1.0, 0.0), (1.2, 1.0, 0.8)),
                                                  ((0.0, 0.0, -1.0), (0.3, 0.3, 0.6)),
                                                  ((-1.0, 0.0, 0.0), (0.2, 0.1, 0.0))], 'fog': (0.4, 0.7, 1.0)}

    def run(mat, texs, ls_, vgain=(1, 1, 1, 1), gains=((1, 1, 1, 1), (1, 1, 1, 0), (1, 1, 1, 0))):
        fbo.use()
        ctx.viewport = (0, 0, w, h)
        ctx.clear(0, 0, 0, 0)
        eye4 = np.eye(4, dtype='f4')
        p['mvp'].write(eye4.tobytes())
        p['model'].write(eye4.tobytes())
        vals = {'eye': (0.0, 0.0, 500.0), 'lit': int(mat.lit), 'use_fog': int(mat.fog), 'use_vcol': int(mat.vcol),
                'amb': tuple(ls_['ambient']), 'fogp': tuple(mat.fog_params), 'fogc': tuple(ls_['fog']),
                'vgain': tuple(vgain), 'uvx0': (1.0, 1.0, 0.0, 0.0), 'uvx1': (1.0, 1.0, 0.0, 0.0),
                'uvx2': (1.0, 1.0, 0.0, 0.0), 'mode': mat.mode(), 'refl': 0, 'diffuse': tuple(mat.diffuse),
                'g1': tuple(gains[0]), 'g2': tuple(gains[1]), 'g3': tuple(gains[2]), 'alpha_ref': 0.0,
                'tint': (0.0, 0.0, 0.0, 0.0), 't0': 0, 't1': 1, 't2': 2}
        for k, v in vals.items():
            if k in p:
                p[k].value = v
        dirs = ls_['dirs'] + [((0.0, -1.0, 0.0), (0.0, 0.0, 0.0))] * (3 - len(ls_['dirs']))
        p['ldir'].write(np.array([d for d, _c in dirs], 'f4').tobytes())
        p['lcol'].write(np.array([c for _d, c in dirs], 'f4').tobytes())
        for k, t in enumerate(texs):
            t.use(k)
        vao.render()
        return np.frombuffer(fbo.read(components=4, dtype='f4'), np.float32).reshape(h, w, 4)[h // 2, w // 2]

    def mat(flags, props=()):
        m = nud.Material(flags)
        m.textures = [dict(hash=0x20000001 + k) for k in range(3)]
        m.props = [('NU_colorSamplerUV', [1, 1, 0, 0]), ('NU_diffuseColor', [0.9, 0.8, 1.0, 1])] + list(props)
        return SH.Material(m)
    grey = tex((128, 128, 128, 255))
    t0v = 128 / 255.0
    rows = []
    # lit + fog (0xA4011001), the fog clamped to 0.5 everywhere: f constant over the triangle
    m1 = mat(0xA4011001, [('NU_fogParams', [0, 1, 0.5, 0.5])])
    got = run(m1, [grey, grey, grey], ls)
    want = SH.shade(m1, ls, (0, 1, 0), (0, 0, 0), (0, 0, 500), tex=(t0v, t0v, t0v, 1.0))
    rows.append(('lit, fogged (0xA4011001)', got, want))
    # unlit, no fog (0xA2001001)
    m2 = mat(0xA2001001)
    got = run(m2, [grey, grey, grey], ls)
    rows.append(('unlit (0xA2001001)', got, SH.shade(m2, ls, (0, 1, 0), (0, 0, 0), (0, 0, 500), tex=(t0v,) * 3 + (1,))))
    # the colour gain on the vertex colour (0xA3C01081)
    m3 = mat(0xA3C01081, [('NU_finalColorGain', [0.5, 1.0, 2.0, 0.5])])
    vc, _g = SH.gains(m3, {}, 0)
    got = run(m3, [grey, grey, grey], ls, vgain=vc)
    rows.append(('colour gain on the vertex colour (0xA3C01081)', got,
                 SH.shade(m3, ls, (0, 1, 0), (0, 0, 0), (0, 0, 500), tex=(t0v,) * 3 + (1,), vc_gain=vc)))
    # two layers (0xABA15101): mix(t0 g1, t1 g2, t1.a g2.w), lit, fogged
    m4 = mat(0xABA15101, [('NU_colorSampler2UV', [1, 1, 0, 0]), ('NU_fogParams', [0, 1, 0.25, 0.25]),
                          ('NU_finalColorGain2', [1.1, 1.0, 1.0, 0.5])])
    vc, g = SH.gains(m4, {}, 0)
    red, half_blue = tex((255, 0, 0, 255)), tex((0, 0, 255, 128))
    got = run(m4, [red, half_blue, grey], ls, vgain=vc, gains=g)
    k = (128 / 255.0) * g[1][3]
    layer = np.array([1.0, 0, 0]) * (1 - k) + np.array([0, 0, 1.0]) * np.array(g[1][:3]) * k
    l1, rest = SH.light_terms((0, 1, 0), ls)
    want = np.r_[np.array(m4.diffuse) * layer * (1 - 0.25) * (l1 + rest) + np.array(ls['fog']) * 0.25, 1.0]
    rows.append(('two layers (0xABA15101)', got, want))
    for name, got, want in rows:
        check('Q the game view\'s program = the reference maths: %s (%s vs %s)' % (
            name, [round(float(x), 4) for x in got], [round(float(x), 4) for x in want]),
            bool(np.allclose(got, want, atol=2e-3)))
    for o in (vao, vbo, fbo, grey, red, half_blue, p):
        o.release()


def pictures(out, folders):
    from PIL import Image
    from sm4sheasystageeditor import gl as G
    from sm4sheasystageeditor import glgame as GG
    from sm4sheasystageeditor import lighting
    from sm4sheasystageeditor import stage as ST
    W, H = 960, 540

    def cam_at(target, yaw, pitch, dist):
        c = G.Camera()
        c.target = np.array(target, float)
        c.yaw, c.pitch, c.dist = yaw, pitch, dist
        return c

    def save(img, name):
        Image.fromarray(img[:, :, :3]).save(os.path.join(out, name + '.png'))

    def lum(img):
        return float((img[:, :, :3].astype(float) @ [0.299, 0.587, 0.114]).mean())
    bf = ST.StageDoc.load(folders[0])
    L = lighting.Lights(bf.files)
    cam = cam_at((0, 20, 0), 0, 8, 420)
    day, sd = GG.offscreen(bf, cam, W, H, frame=2835, lights=L)
    night, sn = GG.offscreen(bf, cam, W, H, frame=0, lights=L)
    simple = G.offscreen(bf, cam, W, H, frame=2835, lights=L)
    save(day, 'battlefield_day')
    save(night, 'battlefield_night')
    save(simple, 'battlefield_day_simple_view')
    check('Q Battlefield in the game view: day (frame 2835) and night (frame 0) drawn (%d parts\' polygons), night '
          'darker (mean %.0f vs %.0f), the leaves drawn (%d particles at midday)' % (
              sd['batches'], lum(night), lum(day), sd['particles']),
          (sd['batches'] > 100, lum(night) < lum(day) * 0.8, sd['particles'] > 20), (True, True, True))
    check('Q the game view differs from the simple view (its own shading)', bool(np.abs(
        day[:, :, :3].astype(int) - simple[:, :, :3].astype(int)).mean() > 2), True)
    # fog: the same picture without fog, the far backdrop nearer the sets' fog colours with it
    GG.FOG = False
    nofog, _s = GG.offscreen(bf, cam, W, H, frame=2835, lights=L)
    GG.FOG = True
    diff = np.abs(day[:, :, :3].astype(int) - nofog[:, :, :3].astype(int)).sum(2)
    save(nofog, 'battlefield_day_without_fog')
    check('Q the fog changes the picture (%.0f%% of the pixels, most of all the far backdrop: top half %.1f vs bottom '
          'centre %.1f)' % (100.0 * (diff > 6).mean(), diff[:H // 2].mean(), diff[H // 2:, W // 3:2 * W // 3].mean()),
          bool((diff > 6).mean() > 0.2), True)
    # the effects close up: the leaves over the stage, with and without
    close = cam_at((0, 25, 0), 25, 12, 150)
    fx_on, so = GG.offscreen(bf, close, W, H, frame=1800, lights=L)
    fx_off, _s = GG.offscreen(bf, close, W, H, frame=1800, lights=L, effects=False)
    save(fx_on, 'battlefield_leaves_close')
    d = np.abs(fx_on[:, :, :3].astype(int) - fx_off[:, :, :3].astype(int)).sum(2)
    check('Q Battlefield\'s always-on leaves drawn at their place (close up: %d particles, %d pixels changed)' % (
        so['particles'], int((d > 10).sum())), (so['particles'] > 20, int((d > 10).sum()) > 50), (True, True))
    far = cam_at((0, 200, -3000), 0, 4, 9000)
    img, _s = GG.offscreen(bf, far, W, H, frame=2835, lights=L)
    save(img, 'battlefield_far_haze')
    for folder in folders[1:]:
        doc = ST.StageDoc.load(folder)
        Ld = lighting.Lights(doc.files)
        c = cam_at((0, 30, 0), 0, 8, 600)
        if doc.lvd.camera:                  # framed on the stage's camera box, as a match starts
            b = doc.lvd.camera[0]
            c = cam_at(((b.left + b.right) / 2, (b.top + b.bottom) / 2, 0), 0, 6,
                       max(200.0, (b.right - b.left) * 0.9 / (2 * np.tan(np.radians(15)) * W / H)))
        frames = (0, 4530) if Ld.kind == 'animated' else (0,)
        for f in frames:
            img, st = GG.offscreen(doc, c, W, H, frame=f, lights=Ld)
            save(img, '%s_%d' % (doc.name, f))
            check('Q %s in the game view (frame %d, %s): drawn (%d polygons, mean %.0f)' % (
                doc.name, f, Ld.kind, st['batches'], lum(img)), (st['batches'] > 0, lum(img) > 5), (True, True))


def skin_pictures(out, folders):
    """U. (1.9) a rigged part (meshes weighted to several bones) skinned in both views: drawn moving with its bones
    (its picture at frame 0 and at a later frame differ), where 1.8 drew it in its rest pose"""
    from PIL import Image
    from sm4sheasystageeditor import formats as FM
    from sm4sheasystageeditor import gl as G
    from sm4sheasystageeditor import glgame as GG
    from sm4sheasystageeditor import lighting
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    W, H = 480, 360
    for folder in folders:
        doc = ST.StageDoc.load(folder)
        rig = [n for n, p in doc.parts.items() if p.files.get('model.nud') and p.animation() is not None
               and p.bones() and FM.nud_skin(p.files['model.nud'])]
        if not rig:
            continue
        name = sorted(rig, key=lambda n: doc.parts[n].animation().frames)[0]
        pm = RD.PartModel(doc.parts[name])
        lo, hi = pm.bounds(0)
        c = G.Camera()
        c.target = (lo + hi) / 2
        c.yaw, c.pitch, c.dist = 0.0, 8.0, float(np.linalg.norm(hi - lo)) * 1.6 + 10.0
        L = lighting.Lights(doc.files)
        f2 = max(1, pm.anim.frames // 4)
        got = {}
        for view, fn in (('game view', lambda f: GG.offscreen(doc, c, W, H, frame=f, lights=L, visible={name})[0]),
                         ('simple view', lambda f: G.offscreen(doc, c, W, H, frame=f, lights=L, visible={name}))):
            a, b = fn(0), fn(f2)
            Image.fromarray(np.concatenate([a, b], 1)[:, :, :3]).save(
                os.path.join(out, 'skinned_%s_%s.png' % (name, view.split()[0])))
            d = np.abs(a[:, :, :3].astype(int) - b[:, :, :3].astype(int)).max(2)
            got[view] = int((d > 24).sum())
        check('U (1.9) %s: a rigged part (%d skinned polygons) drawn moving with its bones in the game view and the '
              'simple view (pixels changed between frame 0 and %d: %s)' % (
                  name, sum(1 for b in pm.batches if b.skin is not None), f2,
                  ', '.join('%s %d' % kv for kv in got.items())), all(v > 150 for v in got.values()), True)
        return


def village_pictures(out, folders):
    """(1.10) Smashville's guests drawn where its code puts them (placement.py), in both views: a picture of its
    background with its guests and one without them"""
    from PIL import Image
    from sm4sheasystageeditor import gl as G
    from sm4sheasystageeditor import glgame as GG
    from sm4sheasystageeditor import lighting
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import stage as ST
    src = next((f for f in folders if os.path.exists(os.path.join(f, 'param', 'XVillage_stdat.bin'))), None)
    if src is None:
        return
    doc = ST.StageDoc.load(src, 'XVillage')
    shown, _o = PL.guest_poses(doc)
    L = lighting.Lights(doc.files)
    c = G.Camera()
    c.target = np.array((10.0, 8.0, -50.0))
    c.yaw, c.pitch, c.dist = 0, 10, 120
    W, H = 960, 540
    a, _s = GG.offscreen(doc, c, W, H, frame=0, lights=L)
    s = G.offscreen(doc, c, W, H, frame=0, lights=L)
    for n in shown:
        doc.parts.pop(n)
    b, _s = GG.offscreen(doc, c, W, H, frame=0, lights=L)
    Image.fromarray(a[:, :, :3]).save(os.path.join(out, 'smashville_guests.png'))
    Image.fromarray(s[:, :, :3]).save(os.path.join(out, 'smashville_guests_simple_view.png'))
    d = np.abs(a[:, :, :3].astype(int) - b[:, :, :3].astype(int)).sum(2)
    check('Q (1.10) Smashville\'s %d guests drawn at their places behind the stage, in the game view (%d pixels theirs)'
          % (len(shown), int((d > 10).sum())), bool(len(shown) and (d > 10).sum() > 500), True)


def main():
    out = sys.argv[1]
    folders = sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    from sm4sheasystageeditor import _paths  # noqa: F401
    import moderngl
    ctx = moderngl.create_standalone_context(require=330)
    try:
        program_checks(ctx)
    finally:
        ctx.release()
    pictures(out, folders)
    skin_pictures(out, folders)
    village_pictures(out, folders)
    print('%d checks, %d failed' % (len(RES), RES.count(False)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
