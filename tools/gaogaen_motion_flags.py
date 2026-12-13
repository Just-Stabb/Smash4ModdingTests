#!/usr/bin/env python3
"""Incineroar v4: his motion table's move / loop flags as Ultimate's motion_list has them (fighters/gaogaen/README.md
"v4"). Data words only: no code, no cave, no hook.

  python3 tools/gaogaen_motion_flags.py --rpx IN.rpx [--out ARGS.txt]      (prints nothing on an exe that has them)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/gaogaen_motion_flags.py --rpx IN.rpx)
  python3 tools/gaogaen_motion_flags_test.py OUT.rpx IN.rpx

Built on Incineroar v3's executable (4edb0479: Giga Mac v27 -> got_hit -> motion_trail v1.1 -> his jab 3 -> power_mul).
Kind 0x43's motion table is kind_expand.py's copy of Bowser's (its descriptor found by scanning every section for the
word 0x43 followed by a pointer to (table, count): v3's 0x04BA35D0 -> 0x04BA3608 -> 0x04BA3620, 601 entries of (the
animation's crc32, flags)). Its flags were Bowser's for every slot, but Incineroar's specials sit in Bowser's special
slots with Ultimate's animations (tools/ultimate_fighter.py KOOPA_MOTIONS), whose motion_list flags differ:

- move (0x4: the root's movement is the fighter's). Ultimate's special_hi_start / special_air_hi_start (the rise, 50 up),
  special_s_start / special_air_s_start (the dash, 34.9 forward), special_hi_bound (the bounce, 12.9 up and back),
  special_air_lw (the air counter) and special_lw (the ground counter: 3.6 back), attack_hi3, throw_b and final_start /
  final_air_start (Giga Bowser's start, on Ultimate's animation) have it; Bowser's
  slots don't. Without it Smash 4 draws the root's translation as an offset from where he is and snaps back at the end
  (port_check M12): v3's Cross Chop and Alolan Whip didn't move him (user, v3: "up special and side special don't move
  him");
- loop (0x2). Bowser's fire breath slots (Darkest Lariat's 0x215 - 0x218 / 0x221 - 0x224) and his Flying Slam fall
  (Revenge's air counter 0x231 - 0x234) loop; Ultimate's special_n / special_air_n / special_air_lw don't (motion_list
  0x80 / 0x84), so the motion never ended and Darkest Lariat went on with no input (user, v3). vl group 1 byte 0 = 1
  goes with it (tools/gaogaen_build.py writes the vl file).

Each word is asserted to be Bowser's (v3's) before it changes; a second run on the result adds nothing. The table's
words carry no relocation (asserted). Kirby's copy builders touch other kinds' rows only, so the two apply in either
order. tools/extra_kinds.json's gaogaen record "motions" holds the same flags (kind_expand_incremental.py keeps them).

v5 (NEW): Ultimate's follow-through poses (its status_Attack*_Main change_motion to attack_*_hit after a hit:
lua2cpp_gaogaen 0x7205810da0 and the others; fighters/gaogaen/README.md "v5") get slots of their own, empty in
Bowser's table and in v4's (crc 0, flags 0, asserted) and reached by no status of his: 0x53 - 0x55 (the rapid jab's
start / loop / end: Attack100 only on fighter_param 264 "has rapid jab", 0 for him) and 0x60 / 0x66 (the forward /
down smash's second combo hit: fighter_param 266 / 267 = 1). Each gets its animation's crc32 and Ultimate's
motion_list move bit (attack_13_hit / attack_dash_hit / attack_s4_s_hit 0x84, attack_hi4_hit / attack_lw4_hit 0x80);
fighters/gaogaen/specials_acmd.json names their scripts at those slots (motion.mtable, vl) and gaogaen.c gao_follow
plays them. Built on Incineroar v4's executable (34572ef7); a second run adds nothing.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

KIND = 0x43
# slot -> (Bowser's / v3's flags, Ultimate's: the slot's animation's motion_list move / loop bits), the animation
FLAGS = {}
for _lo, _hi, _old, _new, _anim, _ult in (
        (0x215, 0x218, 0x2, 0x0, 'FitKoopaBodyMainD00SpecialN', 'special_n 0x80'),
        (0x219, 0x21C, 0x0, 0x4, 'FitKoopaBodyMainD00SpecialNEnd', 'special_hi_bound 0x84'),
        (0x221, 0x224, 0x2, 0x0, 'FitKoopaBodyMainD00SpecialAirN', 'special_air_n 0x80'),
        (0x229, 0x22C, 0x0, 0x4, 'FitKoopaBodyMainD01SpecialSAirCatch', 'special_air_s_start 0x84'),
        (0x22D, 0x230, 0x0, 0x4, 'FitKoopaBodyMainD01SpecialSCatch', 'special_s_start 0x84'),
        (0x231, 0x234, 0x2, 0x4, 'FitKoopaBodyMainD01SpecialSFall', 'special_air_lw 0x84'),
        (0x241, 0x244, 0x0, 0x4, 'FitKoopaBodyMainD02SpecialHi', 'special_hi_start 0x84'),
        (0x245, 0x248, 0x0, 0x4, 'FitKoopaBodyMainD02SpecialAirHi', 'special_air_hi_start 0x84'),
        (0x251, 0x254, 0x0, 0x4, 'FitKoopaBodyMainD03SpecialLwLanding', 'special_lw 0x84'),
        (0x5C, 0x5C, 0x0, 0x4, 'FitKoopaBodyMainC02AttackHi3', 'attack_hi3 0x84'),
        (0x79, 0x79, 0x1, 0x5, 'FitKoopaBodyMainE01ThrowB', 'throw_b 0x85'),
        # Bowser's Giga Bowser still runs here, on Ultimate's final_start animation (its root moves 4.2)
        (0x255, 0x255, 0x0, 0x4, 'FitKoopaBodyMainD04FinalStart', 'final_start 0x84'),
        (0x257, 0x257, 0x0, 0x4, 'FitKoopaBodyMainD04FinalAirStart', 'final_air_start 0x84')):
    for _i in range(_lo, _hi + 1):
        FLAGS[_i] = (_old, _new, _anim, _ult)


# v5: slot -> (the animation, Ultimate's flags, the motion): words (0, 0) before
NEW = {
    0x53: ('FitKoopaBodyMainC00Attack13Hit', 0x4, 'attack_13_hit 0x84'),
    0x54: ('FitKoopaBodyMainC00AttackDashHit', 0x4, 'attack_dash_hit 0x84'),
    0x55: ('FitKoopaBodyMainC04AttackHi4Hit', 0x0, 'attack_hi4_hit 0x80'),
    0x60: ('FitKoopaBodyMainC03AttackS4SHit', 0x4, 'attack_s4_s_hit 0x84'),
    0x66: ('FitKoopaBodyMainC04AttackLw4Hit', 0x0, 'attack_lw4_hit 0x80'),
}


def crc(anim):
    import zlib
    return zlib.crc32(anim.encode(), 0xFFFFFFFF) & 0xFFFFFFFF


def table(img):
    """(descriptor, motion info, table, count) of kind 0x43's motion table: the word KIND followed by a pointer p with
    [p] = table, [p + 4] = count (200 - 2000), searched in every section"""
    found = []
    for base, data in img.mem:
        for o in range(0, len(data) - 8, 4):
            if struct.unpack_from('>I', data, o)[0] != KIND:
                continue
            p = struct.unpack_from('>I', data, o + 4)[0]
            try:
                t, n = img.w(p), img.w(p + 4)
            except Exception:  # noqa: BLE001
                continue
            if 200 <= n <= 2000 and 0x02000000 <= t < 0x20000000:
                try:
                    img.w(t + 8 * (n - 1) + 4)
                except Exception:  # noqa: BLE001
                    continue
                found.append((base + o, p, t, n))
    assert len(found) == 1, 'kind 0x%X motion table: %d candidates %s' % (KIND, len(found),
                                                                          ['0x%08X' % f[0] for f in found])
    return found[0]


def build(img):
    """{address: word} to write ({} when every flag is Ultimate's already)"""
    import zlib
    _d, _m, t, n = table(img)
    out = {}
    for i, (old, new, anim, _ult) in sorted(FLAGS.items()):
        assert i < n, 'slot 0x%X past the table (%d)' % (i, n)
        h, fl = img.w(t + 8 * i), img.w(t + 8 * i + 4)
        want = zlib.crc32(anim.encode(), 0xFFFFFFFF) & 0xFFFFFFFF
        assert h == want, 'slot 0x%X plays 0x%08X, not %s (0x%08X)' % (i, h, anim, want)
        if fl == new:
            continue
        assert fl == old, 'slot 0x%X flags 0x%X: neither Bowser\'s 0x%X nor Ultimate\'s 0x%X' % (i, fl, old, new)
        out[t + 8 * i + 4] = new
    for i, (anim, fl_new, _ult) in sorted(NEW.items()):
        assert i < n, 'slot 0x%X past the table (%d)' % (i, n)
        h, fl = img.w(t + 8 * i), img.w(t + 8 * i + 4)
        if (h, fl) == (crc(anim), fl_new):
            continue
        assert (h, fl) == (0, 0), 'slot 0x%X is not empty: 0x%08X / 0x%X' % (i, h, fl)
        out[t + 8 * i] = crc(anim)
        if fl_new:
            out[t + 8 * i + 4] = fl_new
    return out


def args(img):
    return ['0x%08X=0x%08X' % kv for kv in sorted(build(img).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='Incineroar v3\'s executable (4edb0479) or one built on it (v4\'s 34572ef7 for NEW)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    rel = img.relocs()
    words = build(img)
    for at in words:
        assert not any(at + k in rel for k in range(4)), 'word 0x%08X has a relocation' % at
    text = ' '.join('0x%08X=0x%08X' % kv for kv in sorted(words.items()))
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    d, m, t, n = table(img)
    sys.stderr.write('gaogaen_motion_flags: kind 0x%X table 0x%08X (descriptor 0x%08X, %d entries): %s\n' % (
        KIND, t, d, n, '%d words' % len(words) if words else 'already applied'))


if __name__ == '__main__':
    main()
