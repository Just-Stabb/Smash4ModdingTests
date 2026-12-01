"""(1.7) Q. the game view (shading.py, glgame.py, stagefx.py, lighting.py): the material decoding, the light-angle
convention and the fog colours, the fog maths, the stage effects' files, against values read off the game's own shaders
(shader/texas_cross.nsh) and code (cross_f.rpx v288); then (render_gl_test.py, under xvfb-run) the GPU programs against
the reference maths and pictures of the game's stages in the game view.

    render_checks(check, work, stages, shots=None)       (run_all.py)
"""

import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
if TOOL not in sys.path:
    sys.path.insert(0, TOOL)

# what the game's programs do, per shader id (texas_cross.nsh, read with tools/texas_shader_sym.py): lit (reads
# lightDirColor1), fog (reads fogParams), vertex colour (reads a_Color)
GAME_SHADERS = {
    0xA4011001: (True, True, True), 0xA4001041: (True, False, True), 0xA4010001: (True, True, False),
    0xA4011041: (True, True, True), 0xA4001001: (True, False, True), 0xA6101045: (True, False, True),
    0xA2001001: (False, False, True), 0xA2011001: (False, True, True), 0xA2001041: (False, False, True),
    0xA3C01081: (False, False, True), 0xA3E01081: (False, False, True), 0xA3C01901: (False, False, True),
    0xB0201000: (False, False, True), 0xE2041901: (False, False, True), 0xE4605109: (True, False, True),
    0xABA15101: (True, True, True), 0xABA09601: (False, False, True), 0xADA19101: (True, True, True),
    0xAA415049: (True, True, True), 0xAA605E09: (False, False, True), 0xABA0D101: (False, False, True),
    0x92C01101: (False, False, True), 0xA5C11041: (True, True, True), 0xA4415049: (True, True, True),
}


def render_checks(check, work, stages, shots=None):
    from sm4sheasystageeditor import lighting
    from sm4sheasystageeditor import shading as SH
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor import stagefx as FX
    from sm4sheasystageeditor import formats as FM
    bf = ST.StageDoc.load(stages['BattleField_f'])

    # ---- materials: the flags as the game's shaders read them
    got = {f: (SH.lighting_of(f), SH.Material(_mat(f)).fog, SH.Material(_mat(f)).vcol) for f in GAME_SHADERS}
    check('Q the material flags decoded as the game\'s shaders use them (lit / fog / vertex colour, %d shaders read '
          'from texas_cross.nsh)' % len(GAME_SHADERS), got, GAME_SHADERS)
    mats = {}
    for part in bf.parts.values():
        if not part.files.get('model.nud'):
            continue
        for m in FM.read_nud(part.files['model.nud']):
            for p in m.polygons:
                for mt in p.materials:
                    mats.setdefault(mt.flags, mt)
    want = {0xA4011001: ('lit', 'fog', 0, False), 0xA2001001: ('unlit', '', 0, False),
            0xA3C01081: ('unlit', '', 0, True), 0xABA15101: ('lit', 'fog', 1, False),
            0xE4605109: ('lit', '', 2, False), 0xADA19101: ('lit', 'fog', 1, False)}
    seen = {}
    for f in want:
        if f in mats:
            m = SH.Material(mats[f])
            seen[f] = ('lit' if m.lit else 'unlit', 'fog' if m.fog else '', m.mode(), m.gain_on_colour)
    check('Q Battlefield\'s materials: the ring (0xA4011001 lit, fogged), platforms (0xA2001001 unlit), moon '
          '(0xA3C01081: its colour gain on the vertex colour), far ruins (0xABA15101: two layers), grass (0xE4605109: '
          'two textures), sky (0xADA19101: three layers)', seen, want)
    a6 = SH.Material(mats[0xA6101045]) if 0xA6101045 in mats else None
    e2 = SH.Material(mats[0xE2041901]) if 0xE2041901 in mats else None
    uvp = list((e2.p.get('NU_colorSamplerUV') if e2 is not None else None) or [1, 1, 0, 0])
    check('Q the ring\'s reflection material (0xA6101045: NU_reflectionParams, a cube) and the neon\'s UV scroll '
          '(0xE2041901: bit 0x800, (uv + zw x seconds) x xy: frame 120 = 2 seconds)',
          (a6 is not None and a6.reflection, e2 is not None and e2.uv_scroll,
           [round(x, 4) for x in SH.uv_params(e2, {}, 120)[0]] if e2 is not None else None),
          (True, True, [round(uvp[0], 4), round(uvp[1], 4), round(uvp[2] * 2, 4), round(uvp[3] * 2, 4)]))
    plain = SH.Material(mats[0xA4011001])
    plain.p['NU_colorSamplerUV'] = [2.0, 3.0, 0.5, 0.25]
    off = SH.Material(mats[0xABA15101])
    off.p['NU_colorSamplerUV'] = [2.0, 3.0, 0.5, 0.25]
    check('Q UV: a plain shader reads only NU_colorSamplerUV.xy (uv x scale), one with a second layer (uv + zw) x xy',
          (SH.uv_params(plain, {}, 0)[0], SH.uv_params(off, {}, 0)[0]),
          ((2.0, 3.0, 0.0, 0.0), (2.0, 3.0, 0.5, 0.25)))

    # ---- fog maths (the vertex programs: smoothstep between x and y, clamped to [z, w])
    fp = (300.0, 3000.0, 0.15, 0.35)
    vals = [round(float(SH.fog_amount(d, fp)), 4) for d in (0, 300, 1650, 2500, 3000, 9000)]
    check('Q fog: f = min(w, max(z, t^2 (3 - 2t))), t = sat((d - x) / (y - x)) (Battlefield\'s [300, 3000, 0.15, 0.35] '
          'at 0, 300, 1650, 2500, 3000, 9000)', vals, [0.15, 0.15, 0.35, 0.35, 0.35, 0.35])
    check('Q fog in between its clamps (NU_fogParams [0, 1000, 0, 1] at 250 and 750: the smoothstep 0.15625, '
          '0.84375; Battlefield\'s far haze [3000, 3900, 0.1, 0.44] at 3300: 0.259)',
          [round(float(SH.fog_amount(d, p)), 5) for d, p in ((250, (0, 1000, 0, 1)), (750, (0, 1000, 0, 1)),
                                                              (3300, (3000, 3900, 0.1, 0.44)))],
          [0.15625, 0.84375, round(max(0.1, min(0.44, (1 / 3) ** 2 * (3 - 2 / 3))), 5)])

    # ---- lighting: the angle convention (cross_f 0x03413A08's words, run symbolically), fog colours
    dirs = [tuple(round(x, 4) for x in lighting.angle_direction(*a))
            for a in ((-35.2644, 45, 0), (-35.2644, -45, 0), (45, 0, 0), (0, 90, 0), (0, 0, 90), (30, 60, 20))]
    check('Q light_set_param angles -> the direction the light travels, as the game\'s code: (0, 0, -1) turned '
          '(-35.26, 45, 0) (-0.577, -0.577, -0.577), (45, 0, 0) (0, 0.707, -0.707), (0, 90, 0) (-1, 0, 0), (0, 0, 90) '
          '(0, 0, -1), (30, 60, 20) (-0.876, 0.213, -0.433)', dirs,
          [(-0.5774, -0.5774, -0.5774), (0.5774, -0.5774, -0.5774), (0.0, 0.7071, -0.7071), (-1.0, 0.0, -0.0),
           (-0.0, 0.0, -1.0), (-0.8758, 0.2133, -0.433)])
    L = lighting.Lights(bf.files)
    g1 = L.game_set(1, 2835)
    check('Q Battlefield\'s light.bin: each set\'s fog colour (the block\'s last 4 bytes: set 1 (110, 182, 255), its '
          'materials\' NU_fogColor), 3 directional lights and an ambient a set, the main light from above at midday',
          (tuple(round(c * 255) for c in g1['fog']), len(g1['dirs']), g1['dirs'][0][0][1] < 0,
           max(L.game_set(4, 2835)['dirs'][0][1]) > max(L.game_set(4, 0)['dirs'][0][1])),
          ((110, 182, 255), 3, True, True))
    if '64Jungle' in stages:
        j = ST.StageDoc.load(stages['64Jungle'])
        Lj = lighting.Lights(j.files)
        gj = Lj.game_set(1, 0)
        check('Q Kongo Jungle 64 (light_set_param.bin): enabled + type 1 directional, type 0 ambient, the angles as '
              'the game turns them, the fog group\'s HSV colours',
              ([tuple(round(x, 3) for x in d) for d, _c in gj['dirs']], tuple(round(x, 3) for x in gj['ambient']),
               tuple(round(x, 3) for x in gj['fog'])),
              ([(-0.577, -0.577, -0.577), (0.577, -0.577, -0.577), (0.0, 0.707, -0.707)], (0.2, 0.2, 0.2),
               (1.0, 1.0, 1.0)))

    # ---- one vertex shaded (the reference the GPU program is held to in render_gl_test.py)
    ls = {'ambient': (0.1, 0.1, 0.1), 'dirs': [((0.0, -1.0, 0.0), (1.0, 0.9, 0.8)), ((1.0, 0.0, 0.0), (0.2, 0.2, 0.4))],
          'fog': (0.4, 0.7, 1.0)}
    m = SH.Material(_mat(0xA4011001, fog=[0, 1000, 0, 1]))
    c = SH.shade(m, ls, (0, 1, 0), (0, 0, 0), (0, 0, 500), tex=(0.5, 0.5, 0.5, 1.0), vcol=(1.0, 1.0, 1.0, 1.0))
    f = 0.5
    want = [0.5 * (1 - f) * (1.0 + 0.1) + 0.4 * f, 0.5 * (1 - f) * (0.9 + 0.1) + 0.7 * f,
            0.5 * (1 - f) * (0.8 + 0.1) + 1.0 * f, 1.0]
    check('Q a lit, fogged vertex: diffuse x texture x colour (1 - f) x (light 1 + ambient + lights 2-3) + fog colour '
          'x f (light from above on an upward normal, the side light not reaching it, f 0.5 at 500)',
          [round(float(x), 5) for x in c], [round(x, 5) for x in want])

    # ---- effects: the locator and the .ptcl
    fx = FX.StageEffects(bf.files)
    leaf = fx.ptcl.sets[fx.ptcl.set_index('PtcBattlefield_f_00_always_leaf')]['emitters'][0] if fx.ptcl else None
    check('Q Battlefield\'s effect_locator.xmb: one entry, PtcBattlefield_f_00_always_leaf at locator7, type 1 '
          '(always on: drawn), the fireflies (unique_hotaru) left to the stage\'s code',
          ([(e['effect'], e['id'], e['type']) for e in fx.entries], [en['effect'] for en, _si in fx.drawn],
           [n for n, _w in fx.listed]),
          ([('PtcBattlefield_f_00_always_leaf', 'locator7', 1)], ['PtcBattlefield_f_00_always_leaf'],
           ['PtcBattlefield_f_00_unique_hotaru']))
    check('Q Battlefield\'s .ptcl: the leaves\' emitter (Wind_leaf: rate 1 every 31 frames, life 300 - 90, a filled '
          'cylinder 100 x 30 x 60, 0.75 along +x, the 3-key alpha 0 -> 1 -> 0, its texture 64 x 64 in 2 cells)',
          (leaf.name, leaf.rate, leaf.interval, leaf.life, leaf.life_random, leaf.volume, list(leaf.radius),
           leaf.dir_speed, tuple(round(a, 2) for a in leaf.alpha[:3]), fx.ptcl.texture(leaf)[0].shape,
           fx.ptcl.texture(leaf)[1]) if leaf else None,
          ('Wind_leaf', 1.0, 30, 300, 90, 9, [100.0, 30.0, 60.0], 0.75, (0.0, 1.0, 0.0), (64, 64, 4), (0.5, 1.0)))
    a = fx.frame(600)
    b2 = fx.frame(600)
    n = sum(len(p) for _e, _en, p in a)
    allpos = np.concatenate([p.pos for _e, _en, p in a if len(p)])
    check('Q the leaves at frame 600: particles alive from every emitter, the same each time (deterministic), all '
          'within reach of their volume (|x| < 450, |z| < 100)',
          (all(len(p) > 0 for _e, _en, p in a), n == sum(len(p) for _e, _en, p in b2),
           bool(np.allclose(allpos, np.concatenate([p.pos for _e, _en, p in b2 if len(p)]))),
           bool(np.abs(allpos[:, 0]).max() < 450 and np.abs(allpos[:, 2]).max() < 100)), (True, True, True, True))
    e0, en0, p0 = a[0]
    q = FX.quads(e0, p0, (1, 0, 0), (0, 1, 0), FX.emitter_matrix(e0, en0)[:3, :3])
    check('Q a particle\'s quad: 4 corners around its centre, its size', (q.shape[1:], bool(np.allclose(
        q.mean(1), p0.pos, atol=1e-6))), ((4, 3), True))
    if '64Jungle' in stages:
        jf = FX.StageEffects(ST.StageDoc.load(stages['64Jungle']).files)
        check('Q Kongo Jungle 64: its barrel smoke placed at Chara_Smoke, type 0 (the stage\'s code starts it): not '
              'drawn', ([en['effect'] for en, _si in jf.drawn], [n for n, _w in jf.listed]),
              ([], ['Ptc64Jungle_00_unique_Smoke']))
    check('Q the xmb reader: the names pool at header word 9 (effect_locator.xmb; model.xmb has it at 8 = 9)',
          [nm for nm, _p, _q in FX.read_xmb(bf.files['effect/effect_locator.xmb'])], ['stage_effect', 'entry'])

    # ---- the GPU side and the pictures (a display: xvfb-run)
    gl_checks(check, work, stages, shots)


def _mat(flags, fog=None):
    import nud
    m = nud.Material(flags)
    m.textures = [dict(hash=0x20000001)]
    m.props = [('NU_colorSamplerUV', [1, 1, 0, 0]), ('NU_diffuseColor', [1, 1, 1, 1])]
    if fog is not None:
        m.props.append(('NU_fogParams', list(fog)))
    return m


def isolated(script, args):
    """(1.10) a command running script with `python3 -I` (no environment, no current folder on the path: the stage
    folders given are the user's game files), this process's import path given explicitly"""
    path = [p for p in sys.path if p and os.path.isdir(p)]
    code = ('import runpy, sys; sys.path[:0] = %r; sys.argv = %r; runpy.run_path(%r, run_name="__main__")'
            % (path, [script] + list(args), script))
    return [sys.executable, '-I', '-c', code]


def gl_checks(check, work, stages, shots):
    out = os.path.join(work, 'render_shots')
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    args = [out] + [stages[n] for n in ('BattleField_f', '64Jungle', 'DxYorster') if n in stages]
    extra = os.environ.get('SM4SHEASYSTAGEEDITOR_RENDER_STAGES', '')
    args += [p for p in extra.split(os.pathsep) if p and os.path.isdir(p)]
    sv = os.environ.get('SM4SHEASYSTAGEEDITOR_SMASHVILLE', '')     # (1.10) Smashville's guests in the game view
    if sv and os.path.isdir(sv) and sv not in args:
        args.append(sv)
    cmd = isolated(os.path.join(HERE, 'render_gl_test.py'), args)    # (1.10) python -I: the user's stage files
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(
            e.stdout, bytes) else e.stdout or '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:], ln.startswith('ok  '))
    check('Q the game view\'s GPU test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                      ': ' + r.stderr[-800:]),
          (r.returncode, '0 failed' in r.stdout, len(lines) >= 8), (0, True, True))
    if shots:
        os.makedirs(shots, exist_ok=True)
        for f in sorted(os.listdir(out)):
            if f.endswith('.png'):
                shutil.copy(os.path.join(out, f), os.path.join(shots, 'game_view_' + f))



