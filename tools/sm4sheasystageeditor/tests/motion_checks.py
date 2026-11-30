"""M. (1.4) Motion: a stage clone's bound collision moves in game (Sm4shCloneTool 2.5's stage motion, in the project's
build) where the editor's preview puts it (repository tests: run_all.py's project checks call it on their build).

- the build carries the patch: the patched cross_f.rpx's hook (0x02D1CFDC, the generic stage's call of its base update)
  calls the stage motion code, word for word what Sm4shCloneTool's generator gives for the project's registry; its
  patch set (the Aroma patch file's and the Cemu graphic pack's source) has the hook as a relocatable site and the code
  in its cave;
- the bound collision written: the copied Kongo Jungle 64 platform in the clone's collision file with the game's binding
  (rig flag, its folder as the link, use_start / start at the bone's rest), its scene status "bound (moves in game)";
- the game's code (unicorn on the built executable: the generic update, the cave, the ground manager; Sm4shCloneTool's
  tests/stage_motion_test.py's machine) puts the platform's line where the editor's preview does (scene.game_points)
  over its animation's 499-frame loop (500 frames: the game loops every frame count - 1), the joint's matrix being
  the editor's bone matrix at that frame;
- rotation, scale and another joint: the editor's formula (scene.game_transform) = the game's code for turned / scaled
  joints.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CT_TESTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sm4shclonetool', 'tests')

from sm4sheasystageeditor import formats as FM  # noqa: E402
from sm4sheasystageeditor import scene as SC  # noqa: E402


def motion_checks(check, doc, rpx, folder, work):
    from sm4shclonetool import exe as X
    from sm4shclonetool import patchset as PS
    from sm4shclonetool import stage_motion as SM
    from sm4shclonetool.rpx import Rpx
    from sm4shclonetool import VERSION as CT_VERSION
    import lvd as L
    x = Rpx(rpx)
    base, rec = X.find_marker(x)
    reg = rec['registry']
    lay = X.layout(base, reg)
    view = X.vanilla_view(rpx)[0]                       # the executable before the patch (the originals put back)
    words, info = SM.build(view.r32, reg['stages'], *lay['stage_motion'])
    hook = x.r32(SM.HOOK)
    check('M the build carries stage motion: 0x02D1CFDC (the generic stage\'s call of its base update) calls it, and '
          'its %d words are Sm4shCloneTool\'s (2.5 on) for the project (%d stage clone kinds)' % (len(words), 2 * len(
              reg['stages'])), (hook, all(x.r32(a) == w for a, w in words.items()), rec.get('tool')),
          (words[SM.HOOK], True, CT_VERSION))
    ps = PS.export(rpx, reg, log=lambda _s: None, work=work)
    site = [s for s in ps.sites if s['addr'] == SM.HOOK]
    cave = info['labels']['motion'] - PS.LINK
    check('M the patch set (the Aroma patch file and the Cemu graphic pack): the hook a relocatable call into the cave, '
          'the code in the cave', ([PS.KIND_NAMES[s['kind']] for s in site], ps.blob_link[cave:cave + 4 * (len(
              words) - 1)] == b''.join(struct.pack('>I', words[info['labels']['motion'] + 4 * i]) for i in range(
                  len(words) - 1))), (['rel24'], True))
    # the bound collision, written
    lv = L.LVD()
    lv.read(open(os.path.join(folder, 'param', [f for f in os.listdir(os.path.join(folder, 'param'))
                                                  if f.endswith('.lvd')][0]), 'rb').read())
    pc = next(c for c in lv.collisions if c.subname == 'dyr_MovePlate_01')
    part = doc.parts['dyr_MovePlate_01']
    rest = FM.bone_worlds(part.bones())[0]
    st = doc.scene.status(doc, 'col:' + pc.name)
    check('M the copied platform\'s collision in the clone: bound the game\'s way (rig flag, link dyr_MovePlate_01, its '
          'start the bone\'s rest), status "%s"' % SC.STATUS_TEXT[st[0]],
          (pc.flags[L.FLAG_RIG], pc.use_start, [round(v, 3) for v in pc.start[:2]], st[0], 'moves with that bone'
           in st[1]), (1, 1, [round(float(rest[0, 3]), 3), round(float(rest[1, 3]), 3)], 'bound', True))
    # the game's code against the editor's preview
    sys.path.insert(0, CT_TESTS)
    import stage_motion_test as MT
    m = MT.M(rpx)
    m.manager()
    c = next(c for c in doc.lvd.collisions if c.subname == 'dyr_MovePlate_01')
    rel = [(float(v[0]), float(v[1])) for v in c.verts]
    h = m.ground(rel, (float(c.start[0]), float(c.start[1])))
    sk = m.skeleton(len(part.bones()))
    lk = m.link(c.subname, [h], int(c.unk3))
    m.models([m.model(part.name, sk)])
    stage = m.stage(reg['stages'][0]['kind'], [lk])
    bones, anim = part.bones(), part.animation()
    bad, n = [], 0
    for f in range(0, anim.frames, 17):
        for j, w in enumerate(FM.bone_worlds(bones, anim, f)):
            put_matrix(m, sk, j, w)
        m.frame(stage)
        got = m.line(h)
        want = SC.game_points(c, part, f)
        n += 1
        if not all(abs(a - b) < 2e-3 for p, q in zip(got, want) for a, b in zip(p, q)):
            bad.append((f, got, want))
    check('M the game\'s code (the generic update, the patch, the ground manager, in unicorn on the build) puts the '
          'platform where the editor\'s preview does, over its %d-frame loop (%d frames)' % (anim.frames - 1, n), bad[:2],
          [])
    # turned, scaled, another joint
    cases = [(0, (5.0, 60.0), 30.0, 2.0, 0.5), (0, (-40.0, 10.0), -135.0, 1.0, 1.5), (0, (0.0, 0.0), 0.0, 1.0, 1.0)]
    bad = []
    for j, t, deg, sx, sy in cases:
        a = math.radians(deg)
        w = [[math.cos(a) * sx, -math.sin(a) * sy, 0, t[0]], [math.sin(a) * sx, math.cos(a) * sy, 0, t[1]], [0, 0, 1, 0],
             [0, 0, 0, 1]]
        put_matrix(m, sk, j, w)
        m.frame(stage)
        want = SC.apply_2d(SC.game_transform(w), rel)
        if not all(abs(p - q) < 2e-3 for u, v in zip(m.line(h), want) for p, q in zip(u, v)):
            bad.append((deg, m.line(h), want))
    check('M a turned / scaled joint (30 degrees 2 x 0.5, -135 degrees 1 x 1.5, rest): the editor\'s formula = the '
          'game\'s code', bad, [])
    return len(MT.FAILS)


def put_matrix(m, sk, j, w):
    a = m.w(sk + 0x24) + 0x30 * j
    m.mu.mem_write(a, b''.join(struct.pack('>4f', *[float(w[r][k]) for k in range(4)]) for r in range(3)))
