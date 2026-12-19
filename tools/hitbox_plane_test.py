#!/usr/bin/env python3
"""tools/hitbox_plane.py (port_check S42 hitbox-plane) and tools/yuya_tico_joints.py.

    python3 -I tools/hitbox_plane_test.py [--vanilla VANILLA_ROOT] [--yuya INSTALL_ROOT] [--fixed TICO_GAME_BIN]
                                          [--fixed-effect TICO_EFFECT_BIN]

Pure: the joint numbering the exe uses (a body's n = jtb table 0 entry n - 1, 1000 + k = table 1 entry k, a weapon's
2000 + k = its one table's entry k, 0 the root, anything else unresolved), the jtb's two layouts, the live windows
(FRAME / WAIT, a box replaced, removed, Remove_All_Hitboxes), the plane gap of a sphere and of a capsule crossing it,
and the joint remap (2001 - 2014 down one, Luma's own commands kept, a second run refused, effects only on request).
--vanilla (the game root: fighter/rosetta): Rosalina's body and Luma evaluated on the plane (no unresolved joint, no
sphere 4+ off). --yuya (a merged install root holding fighter/yuya) and --fixed (Highway Star's game.bin from this
fix): the installed one has the two joints past his jtb (AttackLw4's 2014) and the forward smash's box 6+ off the plane,
the fixed one none, and every fixed box where the generators meant it (the old file read with entry + 1);
--fixed-effect (his effect.bin from this fix): the installed one's 2014s, the fixed one's none, only joint ids changed,
each moved effect where its generator meant it.
"""
import argparse
import os
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402
import hitbox_plane as H  # noqa: E402
import yuya_tico_joints as TJ  # noqa: E402

FAILS = []


def check(what, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %s' % detail))
    if not ok:
        FAILS.append(what)


def cmd(name, **kw):
    ident = acmd.BY_NAME[name]
    info = acmd.INFO[ident]
    syn = info['syntax']
    params = []
    for i in range(info['size'] - 1):
        n = syn[i] if i < len(syn) else None
        params.append(kw.get(n, 0.0 if info['format'][i] == 1 else 0) if n else 0)
    return acmd.Command(ident, params)


def hitbox(i, bone, x=0.0, y=0.0, z=0.0, size=3.0, dmg=5.0):
    return cmd('special_hitbox', ID=i, Bone=bone, X=x, Y=y, Z=z, Size=size, Damage=dmg)


def pure():
    t0, t1 = [0, 1, 2, 5, 9], [7, 8]
    check('body: joint 0 is the root', H.joint_bone(0, t0, t1, False) == 'root')
    check('body: joint n is table 0 entry n - 1 (1 -> bone 0, 4 -> bone 5)',
          (H.joint_bone(1, t0, t1, False), H.joint_bone(4, t0, t1, False)) == (0, 5))
    check('body: 1000 + k is table 1 entry k', H.joint_bone(1001, t0, t1, False) == 8)
    check('body: past the tables unresolved (6, 1002)',
          H.joint_bone(6, t0, t1, False) is None and H.joint_bone(1002, t0, t1, False) is None)
    w = list(range(14))
    check('weapon: 2000 + k is entry k (the exe\'s converter 0x030B63A0): 2000 -> 0, 2001 -> 1, 2013 -> 13',
          [H.joint_bone(j, w, [], True) for j in (2000, 2001, 2013)] == [0, 1, 13])
    check('weapon: 2014 past 14 entries, 1999 and 5 unresolved',
          [H.joint_bone(j, w, [], True) for j in (2014, 1999, 5)] == [None, None, None])
    body = struct.pack('>HH', 5, 2) + struct.pack('>7h', *(t0 + t1))
    weap = struct.pack('>H', 14) + struct.pack('>14h', *w)
    check('jtb: a body\'s two tables', H.read_jtb(body, False) == (t0, t1))
    check('jtb: a weapon\'s one table (u16 count, entries)', H.read_jtb(weap, True) == (w, []))
    check('gap: a sphere 5 off with radius 3 is 2 off; one crossing is -size',
          abs(H.seg_gap([5.0], 3.0) - 2.0) < 1e-9 and H.seg_gap([-1.0, 4.0], 2.0) == -2.0)
    # live windows: FRAME 3 box 0, WAIT 2 box 0 replaced, FRAME 9 box 1, Remove_All at 12
    sc = [cmd('frame', Frames=3.0), hitbox(0, 0), cmd('wait', Frames=2.0), hitbox(0, 0, y=5.0),
          cmd('frame', Frames=9.0), hitbox(1, 0), cmd('frame', Frames=12.0), cmd('remove_all_hitboxes'),
          acmd.Command(acmd.END)]
    f = acmd.ACMDFile({0x1234: sc})
    lv = sorted((t0_, t1_, int(H.P(c, 'ID'))) for t0_, t1_, c in H.live_boxes(f, sc, 30))
    check('live windows: replaced at 5, both cleared at 12', lv == [(3.0, 5.0, 0), (5.0, 12.0, 0), (9.0, 12.0, 1)], lv)


def remap():
    van = acmd.ACMDFile({0xAA: [cmd('frame', Frames=5.0), hitbox(0, 2002, x=5.0), acmd.Command(acmd.END)]})
    src = acmd.ACMDFile({
        0xAA: [cmd('frame', Frames=5.0), hitbox(0, 2002, x=5.0), hitbox(1, 2008, y=4.0), acmd.Command(acmd.END)],
        0xBB: [hitbox(0, 2001, y=12.0, z=7.5), hitbox(1, 2014), hitbox(2, 0, z=9.0),
               cmd('graphic_effect2', Graphic=0x1000010, Bone=2012), acmd.Command(acmd.END)]})
    check('remap: a file with a non-vanilla 2014 (RHandN) is in the old numbering', TJ.numbering(src, van) == 'old')
    moved = TJ.convert(src, van)
    bones = {(k, int(H.P(c, 'ID'))): int(H.P(c, 'Bone')) for k, sc in src.scripts.items() for c in sc
             if 'Hitbox' in c.name}
    check('remap: Luma\'s own command (vanilla, same script) kept on 2002', bones[(0xAA, 0)] == 2002, bones)
    check('remap: 2008 -> 2007, 2001 -> 2000, 2014 -> 2013, bone 0 kept',
          (bones[(0xAA, 1)], bones[(0xBB, 0)], bones[(0xBB, 1)], bones[(0xBB, 2)]) == (2007, 2000, 2013, 0), bones)
    eff = [c for c in src.scripts[0xBB] if c.name == 'Graphic_Effect2'][0]
    check('remap: an effect left alone without --all-commands', int(H.P(eff, 'Bone')) == 2012)
    check('remap: 3 joints moved', len(moved) == 3, moved)
    check('remap: a second run is refused (a non-vanilla box on 2000: the new numbering)',
          bool(TJ.already_new(src, van)) and TJ.numbering(src, van) == 'new')
    neither = acmd.ACMDFile({0xCC: [cmd('graphic_effect2', Graphic=0x1000010, Bone=2012), acmd.Command(acmd.END)]})
    check('remap: a file with neither 2000 nor 2014 can\'t be told (needs --assume-old)',
          TJ.numbering(neither, van, True) is None)
    TJ.convert(src, van, all_commands=True)
    check('remap --all-commands: the effect too (2012 -> 2011)', int(H.P(eff, 'Bone')) == 2011)


def real_vanilla(root):
    import omo
    for label, sub, weapon in (('rosetta body', 'body', False), ('Luma', 'tico', True)):
        d = os.path.join(root, 'fighter', 'rosetta')
        game = os.path.join(d, 'script', 'animcmd', 'weapon/tico' if weapon else 'body', 'game.bin')
        mdir = os.path.join(d, 'model', sub, 'c00')
        rows = H.evaluate(game, omo.pac_read(os.path.join(d, 'motion', sub, 'main.pac')),
                          os.path.join(mdir, 'model.vbn'), open(os.path.join(mdir, 'model.jtb'), 'rb').read(), weapon)
        placed = [r for r in rows if r['gap'] is not None]
        check('vanilla %s: %d boxes placed, no unresolved joint, none 4+ off the plane (max gap %.2f)' % (
            label, len(placed), max(r['gap'] for r in placed)),
              placed and not any(r['bad_joint'] for r in rows) and all(r['gap'] <= 4.0 for r in placed))


def real_yuya_effects(root, fixed_effect):
    """Highway Star's effect.bin: the installed one's joints past his jtb, the fixed one's none, every moved joint where
    its generator (acmd_joint, 2000 + entry + 1) meant it"""
    import numpy as np
    import omo
    d = os.path.join(root, 'fighter', 'yuya')
    mdir = os.path.join(d, 'model', 'tico', 'c00')
    jtb = open(os.path.join(mdir, 'model.jtb'), 'rb').read()
    t0, t1 = H.read_jtb(jtb, True)
    old = acmd.ACMDFile.load(os.path.join(d, 'script', 'animcmd', 'weapon', 'tico', 'effect.bin'))
    new = acmd.ACMDFile.load(fixed_effect)
    A, B = H.command_joints(old), H.command_joints(new)
    ua, ub = H.unresolved_joints(old, jtb, True), H.unresolved_joints(new, jtb, True)
    check('installed Highway Star effects: joints past his jtb (2014: %d)' % len(ua), ua and all(x[3] == 2014 for x in ua))
    check('fixed Highway Star effects: none past his jtb', not ub, ub[:5])
    mot = H.motions_of(omo.pac_read(os.path.join(d, 'motion', 'tico', 'main.pac')))
    sk = H.Skeleton(os.path.join(mdir, 'model.vbn'))

    def place(crc, t, j, off):
        b = H.joint_bone(j, t0, t1, True)
        if b is None or crc not in mot or off is None:
            return None
        if b == 'root':
            return np.array(off)
        W = sk.world(omo.Omo(mot[crc][1]), crc, int(t))[b]
        return W[:3, :3] @ np.array(off) + W[:3, 3]
    same = len(A) == len(B) and all((a[0], a[3], a[5]) == (b[0], b[3], b[5]) for a, b in zip(A, B))
    moved = [(a, b) for a, b in zip(A, B) if a[4] != b[4]]
    diffs = []
    for a, b in moved:
        p, q = place(a[0], a[1], a[4] - 1, a[5]), place(b[0], b[1], b[4], b[5])
        if p is not None and q is not None:
            diffs.append(float(np.linalg.norm(p - q)))
    check('fixed Highway Star effects: only joint ids changed, each one down (%d), %d placed where the generator meant '
          '(max %.6f apart)' % (len(moved), len(diffs), max(diffs or [0])),
          same and moved and all(b[4] == a[4] - 1 for a, b in moved) and diffs and max(diffs) < 1e-4)


def real_yuya(root, fixed, fixed_effect=None):
    import numpy as np
    import omo
    d = os.path.join(root, 'fighter', 'yuya')
    mdir = os.path.join(d, 'model', 'tico', 'c00')
    ents = omo.pac_read(os.path.join(d, 'motion', 'tico', 'main.pac'))
    vbn, jtb = os.path.join(mdir, 'model.vbn'), open(os.path.join(mdir, 'model.jtb'), 'rb').read()
    old = os.path.join(d, 'script', 'animcmd', 'weapon', 'tico', 'game.bin')
    A = H.evaluate(old, ents, vbn, jtb, True)
    bad = sorted({(r['script'], r['bone']) for r in A if r['bad_joint']})
    far = sorted({r['script'] for r in A if r['gap'] is not None and r['gap'] > 6.0})
    check('installed Highway Star: AttackLw4\'s 2014 past his jtb, the forward smash (down) 6+ off the plane',
          bad == [('AttackLw4', 2014)] and far == ['AttackS4Lw'], (bad, far))
    if not fixed:
        return
    B = H.evaluate(fixed, ents, vbn, jtb, True)
    check('fixed Highway Star: no unresolved joint, none 4+ off the plane (max gap %.2f, depth %.2f)' % (
        max(r['gap'] for r in B if r['gap'] is not None), max(r['depth'] for r in B if r['depth'] is not None)),
          not any(r['bad_joint'] for r in B) and all(r['gap'] <= 4.0 for r in B if r['gap'] is not None))
    orig = H.joint_bone
    H.joint_bone = lambda j, t0, t1, w: orig(int(j) - 1 if w and int(j) > 2000 else j, t0, t1, w)
    try:
        M = H.evaluate(old, ents, vbn, jtb, True)          # the old file as its generators meant it
    finally:
        H.joint_bone = orig
    diff = max(float(np.linalg.norm(np.array(p) - np.array(q))) for a, b in zip(M, B)
               for wa, wb in zip(a['world'], b['world']) for p, q in zip(wa, wb))
    check('fixed Highway Star: every box where the generators meant it (%d boxes, max %.6f units off)' % (len(B), diff),
          len(M) == len(B) and diff < 1e-4)
    # port_check S42 over an install holding the fixed file: no S42 line; over the installed one: two ERRORs
    import port_check as PC
    old_eff = os.path.join(d, 'script', 'animcmd', 'weapon', 'tico', 'effect.bin')
    for label, game, eff, want in (('installed', old, old_eff if fixed_effect else None, 2),
                                   ('fixed', fixed, fixed_effect, 0)):
        with tempfile.TemporaryDirectory() as tmp:
            dst = os.path.join(tmp, 'fighter', 'yuya')
            for rel in ('motion/tico/main.pac', 'model/tico/c00/model.vbn', 'model/tico/c00/model.jtb',
                        'motion/body/main.pac', 'model/body/c00/model.vbn', 'model/body/c00/model.jtb',
                        'script/animcmd/body/game.bin'):
                os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
                os.symlink(os.path.realpath(os.path.join(d, rel)), os.path.join(dst, rel))
            os.makedirs(os.path.join(dst, 'script/animcmd/weapon/tico'))
            os.symlink(os.path.realpath(game), os.path.join(dst, 'script/animcmd/weapon/tico/game.bin'))
            if eff:
                os.symlink(os.path.realpath(eff), os.path.join(dst, 'script/animcmd/weapon/tico/effect.bin'))
            inst = PC.Install([tmp])
            rep = PC.Report()
            PC.check_hitbox_plane(inst, 'yuya', rep)
            errs = [x for x in rep.items if x[1].startswith('S42') and x[0] == 'ERROR']
            check('port_check S42 over the %s file%s: %d ERROR%s' % (
                label, ' and effect.bin' if eff else '', want, ' (its effects\' 2014s among the joints)' if
                eff and want else ''), len(errs) == want and (not eff or not want or 'effect.bin' in errs[0][2]),
                rep.items)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--vanilla')
    ap.add_argument('--yuya')
    ap.add_argument('--fixed')
    ap.add_argument('--fixed-effect')
    a = ap.parse_args()
    pure()
    remap()
    if a.vanilla:
        real_vanilla(a.vanilla)
    if a.yuya:
        real_yuya(a.yuya, a.fixed, a.fixed_effect)
    if a.yuya and a.fixed_effect:
        real_yuya_effects(a.yuya, a.fixed_effect)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
