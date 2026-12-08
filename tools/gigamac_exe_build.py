#!/usr/bin/env python3
"""GigaMac v3's executable, reproducibly: kind 0x49 (Giga Mac, fighter/gigamac, base Little Mac) and the caves that
go with it, laid on the user's gkb23_cem18 + status trail (sha1 0dd953f0...). One command, every step's arguments kept:

  python3 tools/gigamac_exe_build.py BASE.rpx WORKDIR [--clean]  -> WORKDIR/cross_f.rpx (+ WORKDIR/stepN_*.args, .rpx;
                                                                 --clean: each step's .rpx removed once the next is made)

Steps (fighters/gigamac/README.md "Executable"):
1. kind_expand.py / base_effects_cave.py / base_customs_cave.py with the "gigamac" record of tools/extra_kinds.json, run
   on BASE as on a virtual base (tools/kind_expand_incremental.py build; the old spec = extra_kinds.json without it;
   --list: Byleth's and Cementoss's article lists where tools/weapon_expand_append.py put them). Adding a kind re-lays
   kind_expand's whole cave (0x04BA0000 - 0x04BAD6FC with nine kinds: below costume_group_cave's 0x04BAD800), which
   natively gives character id 67 its name ("Gigamac"), its save record and the random scan's entry; base_customs maps
   id 67 to Little Mac's custom moves; base_effects loads Little Mac's effect banks with kind 0x49.
2. the words other caves wrote into kind_expand's region, at the new places (the incremental build lists them as the
   words the old spec doesn't reproduce): Greninja's descriptor case (tools/gekkouga_clone_cave.py DESC_TABLE + 4 x
   0x30 = his case) and kirby_copy_pool_cave.py's two hooks on Sephiroth's vl load / unload cases (the same stubs; the
   tool itself can't run on this chain any more: the reserved weapon kinds 0x1A1 - 0x1A4 break its owner scan).
3. tools/sound_alias_cave.py's table row for 0x49 (reference/port_sound_ids.json "gigamac": se 2062 / vc 6057 Giga Mac's
   transformation banks' rows, cheer 6093 Little Mac's): only that row's words differ.
4. tools/gigamac_copy_cave.py (Kirby copies Giga Mac as Little Mac's copy, marker 0x49).
5. tools/kirby_cem_copy_cave.py (Kirby copies Cementoss).
   (steps 1-5: GigaMac v3's executable, sha1 be919098...; step5.rpx)
6. tools/gigamac_ground_cap_cave.py (GigaMac v7: no ground H speed cap, 17, for kind 0x49).
7. tools/hitbox_kb_cave.py (knockback limits: Hitbox_KB_Limit, the Extra commands' KBMin / KBMax; sha1 90be328c...).
8. tools/gigamac_guard_cave.py (GigaMac v14: the side special punch's guard point, shield group 2, for kind 0x49;
   v15: the guard point from the leap's apex too, and the punch's catch: his specializer's slot 38 answers event 8).
   (step8.rpx: GigaMac v15 - v17's executable, sha1 1ed84190...)
9. tools/gigamac_nspec_cave.py (GigaMac v18: the neutral special's line wins every clank and meets every projectile,
   projectiles lose on its body boxes with the guard mark, for kind 0x49).
   (step9.rpx: GigaMac v18 - v22's executable, sha1 12128c25...; v24: the categories as bytes, a new sha1)
10. GigaMac v23's down special: tools/weapon_expand_append.py adds the "gigamac" record's weapons (Giga Mac Platinum,
   weapon kind 0x1A9, base Mario's fireball, a static param getter; his article list with it at index 4) in the
   weapon_data region past Cementoss's (--append-at 0x04BFE260 --append-limit 0x04BFE800), then
   tools/gigamac_dspec_cave.py (SLOT_FACE, region gigamac_dspec). Steps 1 - 9 run with the spec without the gigamac
   record's weapons (WORKDIR/kinds_step1.json; kirby_cem_copy_cave.py's owner table too), so they make what they
   always made (step9.rpx 12128c25).
   v24: step 9's cave reads the owner categories as the bytes they are (tools/gigamac_nspec_cave.py: five lwz -> lbz,
   same addresses), so step9.rpx is no longer 12128c25 and everything after it changes with it; then
   10c. tools/gigamac_guard_hold_cave.py (GigaMac v24: the side special's guard point through the catch hold and the
   command throw: the guard cave's slot 43 answers 0x15F too; region gigamac_guard, past v15's cave).
11. tools/status_trail_cave.py --v2 (status_trail v2, not Giga Mac's: Status_Set into a damage reaction 0x45 - 0x48 /
   0x13A no longer held over the hit's own reaction; the new command Status_Set_Hold (Target, Status, Hold
   0 auto / 1 always / 2 never, Frames); region status_trail, past v1's tables, which BASE carries). Mewtwo's cave is
   BASE's and untouched (no step hooks the panel chain).
   (step11.rpx: GigaMac v24 - v26's executable, sha1 d23e83f5...)
12. GigaMac v27, over Lucario's executable: 12a. tools/lucario_cave.py (Lucario aura v1.2, not Giga Mac's: step11.rpx
   d23e83f5 -> 87ba777c, the executable the user runs with Lucario); 12b. tools/gigamac_uspec_cave.py (the knockback
   weight commands Hitbox_KB_Weight / Throw_KB_Weight, and the up special's catch: the guard cave's slot 38 answers
   0x162 too; region gigamac_uspec 0x04C1B000 - 0x04C1C000, past Lucario's 0x04C1A000 - 0x04C1B000).
   (step12b.rpx: GigaMac v27's executable, sha1 7ff4603c...)
   12c. tools/got_hit_cave.py (Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset: was this object hit, how, by what, by whom;
   region got_hit 0x04C1C000 - 0x04C1F000, its trampolines 0x037EE510 / 0x037EE514).
   (cross_f.rpx: the executable with Got_Hit_Check, docs/acmd-extra-commands.md "Got_Hit_Check")
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402

BASE_SHA1 = '0dd953f0207edf111293bfadfbbbe73e01226414'
LISTS = ['0x47=0x04B9C728', '0x48=0x04BFE1B0']      # Byleth's / Cementoss's article lists (weapon_expand_append.py)
NEW = 'gigamac'
GK_KIND, GK_DESC_CASE = 0x30, 0x04BF49E0             # Greninja's descriptor case (gekkouga_clone_cave.py)
POOL_LO, POOL_HI = 0x04BAFA00, 0x04BB0000            # kirby_copy_pool_cave.py's region
DESC_SWITCH = 0x02E43150                             # lis r0, hi / ... / addic r0, r0, lo (+8): the descriptor table
VL_LOAD_SWITCH, VL_UNLOAD_SWITCH = 0x02EA6C9C, 0x02EA5DAC
VL_UNLOAD_TAIL = 0x02EA6AF4


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def sx(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def table(img, at):
    return (((img.w(at) & 0xFFFF) << 16) + sx(img.w(at + 8))) & 0xFFFFFFFF


def target(at, x):
    off = x & 0x03FFFFFC
    return at + (off - 0x04000000 if off & 0x02000000 else off)


def branch(at, to, link):
    return (18 << 26) | ((to - at) & 0x03FFFFFC) | (1 if link else 0)


def vl_cases(img, kind):
    """(load case, the unload case's ending branch address) of a new kind"""
    load = img.w(table(img, VL_LOAD_SWITCH) + 4 * kind)
    a = img.w(table(img, VL_UNLOAD_SWITCH) + 4 * kind)
    for _i in range(64):
        x = img.w(a)
        if x >> 26 == 18 and x & 3 == 0 and (target(a, x) == VL_UNLOAD_TAIL or POOL_LO <= target(a, x) < POOL_HI):
            return load, a
        a += 4
    raise AssertionError('kind 0x%X: no end in its vl unload case' % kind)


def patch(src, dst, args, argfile):
    open(argfile, 'w').write(' '.join(args) + '\n')
    subprocess.run([sys.executable, os.path.join(HERE, 'rpx_patch.py'), src, dst] + args, check=True,
                   stdout=subprocess.DEVNULL)
    print('  %s: %d args -> %s (sha1 %s)' % (os.path.basename(argfile), len(args), os.path.basename(dst), sha1(dst)[:8]))


def main():
    argv = [x for x in sys.argv[1:] if x != '--clean']
    clean = len(argv) != len(sys.argv) - 1
    if len(argv) != 2:
        sys.exit(__doc__)
    base, work = argv

    def drop(p):
        if clean:
            os.remove(p)
    os.makedirs(work, exist_ok=True)
    if sha1(base) != BASE_SHA1:
        print('warning: %s is not 0dd953f0 (sha1 %s)' % (base, sha1(base)))
    spec = json.load(open(K.SPEC))
    old = dict(spec, kinds=[r for r in spec['kinds'] if r['name'] != NEW])
    assert len(old['kinds']) == len(spec['kinds']) - 1, 'no "%s" record in %s' % (NEW, K.SPEC)
    old_path = os.path.join(work, 'kinds_without_%s.json' % NEW)
    json.dump(old, open(old_path, 'w'), indent=1)
    # steps 1 - 9: the gigamac record without its weapons (step 10 appends them: kind_expand would lay its article list)
    s1spec = dict(spec, kinds=[dict((k, v) for k, v in r.items() if not (r['name'] == NEW and k == 'weapons'))
                               for r in spec['kinds']])
    s1_path = os.path.join(work, 'kinds_step1.json')
    json.dump(s1spec, open(s1_path, 'w'), indent=1)
    kind = int([r for r in spec['kinds'] if r['name'] == NEW][0]['kind'], 0)

    # 1. kind_expand / base_effects / base_customs
    a1 = os.path.join(work, 'step1_kind_expand.args')
    out = subprocess.run([sys.executable, os.path.join(HERE, 'kind_expand_incremental.py'), 'build', base, old_path,
                          s1_path, a1, '--list'] + LISTS, check=True, capture_output=True, text=True).stdout
    print(out.strip())
    s1 = os.path.join(work, 'step1.rpx')
    patch(base, s1, open(a1).read().split(), a1)

    # 2. Greninja's descriptor case; kirby_copy_pool's hooks on the moved vl cases
    b, n = K.Image(base), K.Image(s1)
    args = []
    old_desc, new_desc = table(b, DESC_SWITCH), table(n, DESC_SWITCH)
    assert b.w(old_desc + 4 * GK_KIND) == GK_DESC_CASE, 'Greninja\'s case not in BASE\'s descriptor table'
    args.append('0x%08X=0x%08X' % (new_desc + 4 * GK_KIND, GK_DESC_CASE))
    for k in range(0x41, kind):
        ol, ou = vl_cases(b, k)
        nl, nu = vl_cases(n, k)
        x = b.w(ol)
        if x >> 26 == 18 and x & 3 == 1 and POOL_LO <= target(ol, x) < POOL_HI:
            args.append('0x%08X=0x%08X' % (nl, branch(nl, target(ol, x), True)))
        x = b.w(ou)
        if POOL_LO <= target(ou, x) < POOL_HI:
            args.append('0x%08X=0x%08X' % (nu, branch(nu, target(ou, x), False)))
    print('step 2: descriptor table 0x%08X -> 0x%08X; %d words' % (old_desc, new_desc, len(args)))
    assert len(args) == 3, args
    s2 = os.path.join(work, 'step2.rpx')
    patch(s1, s2, args, os.path.join(work, 'step2_moved_words.args'))
    drop(s1)

    # 3. sound alias row
    import sound_alias_cave as SA
    img = K.Image(s2)
    words, hooks, labels = SA.build()
    args = ['0x%08X=0x%08X' % (SA.CAVE + 4 * i, x) for i, x in enumerate(words) if img.w(SA.CAVE + 4 * i) != x]
    args += ['0x%08X=0x%08X' % (at, x) for at, x in sorted(hooks.items()) if img.w(at) != x]
    row = labels['table'] + 16 * (kind - SA.FIRST_KIND)
    assert all(row <= int(x.split('=')[0], 16) < row + 16 for x in args), 'sound alias: more than the 0x%X row' % kind
    s3 = os.path.join(work, 'step3.rpx')
    patch(s2, s3, args, os.path.join(work, 'step3_sound_alias.args'))
    drop(s2)

    # 4. Kirby's copy of Giga Mac
    import gigamac_copy_cave as GC
    args = GC.args(K.Image(s3).w)
    s4 = os.path.join(work, 'step4.rpx')
    patch(s3, s4, args, os.path.join(work, 'step4_gigamac_copy.args'))
    drop(s3)

    # 5. Kirby's copy of Cementoss
    import kirby_cem_copy_cave as KC
    import kirby_copy_pool_cave as KP
    KP.new_owners.__defaults__ = (s1_path,)     # its owner table: the weapon kinds of steps 1 - 9's spec (not 0x1A9)
    args = KC.args(K.Image(s4).w)
    s5 = os.path.join(work, 'step5.rpx')
    patch(s4, s5, args, os.path.join(work, 'step5_kirby_cem_copy.args'))
    drop(s4)
    print('step5.rpx (GigaMac v3) sha1 %s' % sha1(s5))

    # 6. no ground H speed cap for Giga Mac (v7)
    import gigamac_ground_cap_cave as GG
    args = GG.args(K.Image(s5).w)
    s6 = os.path.join(work, 'step6.rpx')
    patch(s5, s6, args, os.path.join(work, 'step6_gigamac_ground_cap.args'))
    print('step6.rpx (GigaMac v7) sha1 %s' % sha1(s6))
    drop(s5)

    # 7. knockback limits (tools/hitbox_kb_cave.py; region kb_limit)
    import hitbox_kb_cave as KB
    args = KB.args(K.Image(s6).w)
    s7 = os.path.join(work, 'step7.rpx')
    patch(s6, s7, args, os.path.join(work, 'step7_kb_limit.args'))
    print('step7.rpx (knockback limits) sha1 %s' % sha1(s7))
    drop(s6)

    # 8. the side special's guard point and the punch's catch (v14 / v15; region gigamac_guard, after kb_limit)
    import gigamac_guard_cave as GP
    args = GP.args(K.Image(s7).w)
    s8 = os.path.join(work, 'step8.rpx')
    patch(s7, s8, args, os.path.join(work, 'step8_gigamac_guard.args'))
    print('step8.rpx (GigaMac v15 - v17) sha1 %s' % sha1(s8))
    drop(s7)

    # 9. the neutral special's line and body boxes in the clank code (v18; region gigamac_nspec, after gigamac_guard)
    import gigamac_nspec_cave as NS
    args = NS.args(K.Image(s8).w)
    s9 = os.path.join(work, 'step9.rpx')
    patch(s8, s9, args, os.path.join(work, 'step9_gigamac_nspec.args'))
    print('step9.rpx (GigaMac v18 - v22: 12128c25; v24 with the byte fix) sha1 %s' % sha1(s9))
    drop(s8)

    # 10. the down special: Giga Mac Platinum (weapon kind 0x1A9) and SLOT_FACE (v23; regions weapon_data, gigamac_dspec)
    a10 = os.path.join(work, 'step10a_platinum.args')
    subprocess.run([sys.executable, os.path.join(HERE, 'weapon_expand_append.py'), s9, s1_path, K.SPEC, a10,
                    '--append-at', '0x04BFE260', '--append-limit', '0x04BFE800'], check=True, stdout=subprocess.DEVNULL)
    s10 = os.path.join(work, 'step10a.rpx')
    patch(s9, s10, open(a10).read().split(), a10)
    drop(s9)
    import gigamac_dspec_cave as DS
    args = DS.args(K.Image(s10).w)
    s10b = os.path.join(work, 'step10b.rpx')
    patch(s10, s10b, args, os.path.join(work, 'step10b_gigamac_dspec.args'))
    drop(s10)
    print('step10b.rpx (GigaMac v23 with step 9\'s v24 byte fix) sha1 %s' % sha1(s10b))

    # 10c. v24: the side special's guard point through the catch hold / command throw (slot 43 answers 0x15F too)
    import gigamac_guard_hold_cave as GH
    args = GH.args(K.Image(s10b).w)
    s10c = os.path.join(work, 'step10c.rpx')
    patch(s10b, s10c, args, os.path.join(work, 'step10c_gigamac_guard_hold.args'))
    drop(s10b)
    print('step10c.rpx (GigaMac v24) sha1 %s' % sha1(s10c))

    # 11. status_trail v2: damage reactions not held by default, Status_Set_Hold (region status_trail, past v1's tables)
    import status_trail_cave as ST
    args = ST.args_v2(K.Image(s10c).w)
    s11 = os.path.join(work, 'step11.rpx')
    patch(s10c, s11, args, os.path.join(work, 'step11_status_trail_v2.args'))
    drop(s10c)
    print('step11.rpx (GigaMac v24 - v26: d23e83f5) sha1 %s' % sha1(s11))

    # 12a. Lucario aura v1.2's cave (the executable the user has: 87ba777c); 12b. GigaMac v27 (KB weight, 0x162 catch)
    import lucario_cave as LC
    words, _info = LC.build_all(K.Image(s11))
    s12a = os.path.join(work, 'step12a.rpx')
    patch(s11, s12a, LC.args(words), os.path.join(work, 'step12a_lucario.args'))
    drop(s11)
    print('step12a.rpx (Lucario aura v1.2: 87ba777c) sha1 %s' % sha1(s12a))
    import gigamac_uspec_cave as U
    args = U.args(K.Image(s12a).w)
    s12b = os.path.join(work, 'step12b.rpx')
    patch(s12a, s12b, args, os.path.join(work, 'step12b_gigamac_uspec.args'))
    drop(s12a)
    print('step12b.rpx (GigaMac v27: 7ff4603c) sha1 %s' % sha1(s12b))
    # 12c. Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset (region got_hit)
    import got_hit_cave as GH
    args = GH.args(K.Image(s12b).w)
    final = os.path.join(work, 'cross_f.rpx')
    patch(s12b, final, args, os.path.join(work, 'step12c_got_hit.args'))
    drop(s12b)
    print('cross_f.rpx (GigaMac v27 + Got_Hit_Check) sha1 %s' % sha1(final))


if __name__ == '__main__':
    main()
