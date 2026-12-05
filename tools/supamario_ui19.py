#!/usr/bin/env python3
"""Supamario's Ultra Instinct v19 (fighters/supamario/README.md "Ultra Instinct v19"): the counter rushes connect, the
transformation's intangibility lingers. The user: "Can you make Ultra Instinct Supamario's rush and transformation
counter connect better by giving the multihits more hitstun and shieldstun? Also please give the transformation itself 6
frames of lingering invulnerability afterwards".

- Hitstun: every rush hit (the long rush's 14 and the short rush's 10; not the finisher) is the same Extra hitbox with
  HitstunMul = -RUSH_HITSTUN_ADD: the exe's hitstun extra (exe_v46y and later, hk_stun) adds that many frames to the
  hit's own (knockback x 0.4). The rush hits have no knockback growth (BKB 15, KBG 0), so the hitstun is the same at
  every percent and weight: 6 -> 10 frames (crouching 5 -> 9). Each hit is a new 2-frame box (Hit_Log_Clear, the box,
  Hitbox_Hold mode 2; removed 2 frames later), so the extras' 128-entry round robin can't drop it (README v19, the exe's
  table). Damage, angle, knockback, hitlag unchanged: the totals stay 24.8% / 20%.
- Shieldstun: Smash 4's hitboxes have no shieldstun field (the six extras act on hurtbox hits only), so the MSC holds
  it: while a rush is going (its first hit's frame to the frame before the finisher) and the fighter it hits is in
  GuardDamage (0x1E), its guard count is kept at RUSH_GUARD frames (the position variable PUSH, 1000 + frames, Core
  Breaker's way, cb_shield_tick). The shield can't drop between hits; after the window it runs out on its own.
- The linger: when the transformation ends by itself (its 325 frames), the timed intangible frames
  HitModule(0x2, FORM_LINGER + 1): the frame it ends and FORM_LINGER more; they lapse by themselves (cleared at once on
  a KO).

patch_game(src, dst): the committed game.bin (v13's, unchanged since) with the 24 rush hits replaced by rush_box()'s,
everything else asserted identical. msc_values() is v18's dict with these on top (tools/supamario_ui_build.py takes it).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import supamario_ui18 as U18  # noqa: E402

RUSH_HITSTUN_ADD = 4          # frames added to each rush hit's hitstun (Extra hitbox HitstunMul -4)
RUSH_GUARD = 8                # the rush's shieldstun held (frames, the guard count) while the rush goes on
FORM_LINGER = 6               # intangible frames after the transformation's last
ST_GUARD_DAMAGE = 0x1E        # GuardDamage (the shield's hit status)


def fl(v):
    return '%sf' % repr(float(v))


def windows():
    """the rushes' windows in ui_loop's counter frames n (the long rush plays its motion from 0, the short one from
    STRIKE_S_AT: n is the frame in it): (first hit, finisher) for the long and the short rush"""
    import supamario_ui_build as B
    return (B.RUSH_AT[0], B.STRIKE_AT), (B.RUSH_S_AT[0], B.STRIKE_S_HIT)


def msc_values():
    v = U18.msc_values()
    (lon, loff), (son, soff) = windows()
    v.update({'UI_FORM_LINGER': '0x%X' % FORM_LINGER, 'UI_FORM_LINGER_N': '0x%X' % (FORM_LINGER + 1),
              'UI_RUSH_GUARD': fl(1000 + RUSH_GUARD), 'UI_ST_GUARD_DAMAGE': fl(ST_GUARD_DAMAGE),
              'UI_RUSH_ON': fl(lon), 'UI_RUSH_OFF': fl(loff), 'UI_RUSH_S_ON': fl(son), 'UI_RUSH_S_OFF': fl(soff)})
    return v


def _close(a, b):
    return abs(a - b) <= 1e-4 * max(1.0, abs(a), abs(b))


def same(c1, c2):
    """two commands equal (floats to float32's rounding)"""
    if c1.ident != c2.ident or len(c1.params) != len(c2.params):
        return False
    return all(_close(a, b) if isinstance(a, float) or isinstance(b, float) else a == b
               for a, b in zip(c1.params, c2.params))


def old_rush_box():
    """v13-v18's rush hit (HitstunMul 0)"""
    import supamario_ui_build as B
    import supamario_sledgehammer_build as SB
    return SB.hitbox(ID=0, Part=0, Bone=0, Damage=B.RUSH_DMG, Angle=361, KBG=0, FKB=0, BKB=15, Size=B.RUSH_SIZE,
                     Y=B.RUSH_Y, Z=B.RUSH_Z, Hitlag=0.5, SDI=0.0, Clang=0, Rebound=0, SFXLevel=0, SFXType=1, NoGFX=0)


RUSH_SCRIPTS = (('speciallwheavy', 14), ('speciallwheavy_c2', 10))


def patch_game(src, dst):
    """src game.bin -> dst with every rush hit (old_rush_box) replaced by supamario_ui_build.rush_box(); returns
    {script: count}. Asserts each script's count and that nothing else differs"""
    import acmd
    import supamario_ui_build as B
    f = acmd.ACMDFile.load(src)
    old, new = old_rush_box(), B.rush_box()
    assert not same(old, new), 'rush_box() is still v18\'s'
    done = {}
    for name, want in RUSH_SCRIPTS:
        cmds = f.script(name)
        n = 0
        for i, c in enumerate(cmds):
            if same(c, old):
                cmds[i] = new
                n += 1
        assert n == want, '%s: %d rush hits, want %d' % (name, n, want)
        done[name] = n
    f.save(dst)
    a, b = acmd.ACMDFile.load(src), acmd.ACMDFile.load(dst)
    assert sorted(a.scripts) == sorted(b.scripts)
    for k in a.scripts:
        x, y = a.scripts[k], b.scripts[k]
        assert len(x) == len(y), 'script 0x%08X length' % k
        for c1, c2 in zip(x, y):
            assert same(c1, c2) or (same(c1, old) and same(c2, new)), 'script 0x%08X: %s -> %s' % (k, c1, c2)
    return done


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'patch':
        print(patch_game(sys.argv[2], sys.argv[3]))
    else:
        sys.exit(__doc__ + '\nusage: supamario_ui19.py patch SRC_GAME_BIN DST_GAME_BIN')
