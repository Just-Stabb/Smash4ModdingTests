#!/usr/bin/env python3
"""Supamario's Ultra Instinct v16 (fighters/supamario/README.md "Ultra Instinct v16"): fixes to v15's vanishes. The values
added to / changed from tools/supamario_ui15.py (whose AERIAL / AERIAL_AT tables this module extends with neutral air);
msc_values() is v15's dict with these on top (tools/supamario_ui_build.py takes it).

  python3 -I tools/supamario_ui16.py measure MARIO_BODY_C00_DIR MAIN_PAC GAME_BIN
      v15's measure with neutral air's placement hitbox too (supamario_ui15.measure)
  python3 -I tools/supamario_ui16.py taps
      how many tap / hold vanishes fit in one full charge, v15's cooldown and v16's

The user's requests (v16): "Supamario's full charge kamehameha vanish gets stuck on slopes. Also please slightly reduce
the amount of small vanishes that can be done during the charging by increasing the cooldown slightly. Please make the
throw vanishes go into the buffered attack slightly later and make it so that the throw vanishes can be canceled into any
attack after teleporting to the opponent and that the aerials allow Supamario to drift. Also please make it so the button
pressed with no directional input does a vanish neutral air and make it so that back throw with a forward + attack input
does forward air instead of back air and vice versa."

1. The full-charge Kamehameha vanish on slopes (km_full / km_put): the spot's floor found by KM_PROBE_UP (50, was 30)
   over the opponent's height (a floor slope, normal Y >= 0.6, rises at most 4/3 of the 35 to the spot: 46.7); beside a
   grounded opponent a lower floor is followed (walked) from its feet in KM_WALK_N steps, each step's floor within
   KM_SLOPE x the step + KM_WALK_PAD of the last (a slope; off a ledge or a platform's edge: in the air at its height, as
   v15); a spot on a floor puts him in the
   air KM_LAND_LIFT over it falling at KM_LAND_V (the air charge's float limit, KAME_N_FALL_MAX), so the game's own
   landing puts him on that floor's line (never "his X only" on the ground: the game keeps a grounded fighter on the
   floor line he stands on). The taps: a grounded sideways tap walks his floor (up / down a slope; v15's line at his
   knees stopped him a few units up a slope); any other grounded tap that isn't upward ends on the floor under its end
   (to KM_TAP_DROP under it); his X only when that floor is within KM_FLAT_DY of his height (v15's flat ground), else
   the same landing.
2. KM_TAP_CD 12 -> 14: a direction held through a full charge (100 frames, the first at the charge's frame 8) gives 7
   vanishes, was 8 (taps()).
3-5. The throw vanish: he reappears in Fall (the game's own air state: his drift, every air action), and TV_AIR_WAIT
   frames later, nothing else done, the queued aerial starts from it (an air-to-air change, as a normal aerial). Any
   attack / special (or jump, air dodge) in those frames is his own, by the input, and ends the vanish. The prediction
   and his own fall count those frames.
6. Attack in the throw with the stick under TV_DIR_MIN (no direction): neutral air (AERIAL[5]: its clean hit, frame 3,
   ID 1 on the front knee, LKneeJ, radius 4).
7. The back throw (motion TV_BACK_MOTION 0x79: he turns to face the way he throws) reads forward / back along the way
   he faces at its end (the way the fighter is thrown): forward + attack -> forward air. Forward / up throws: along his
   facing (they don't turn him).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import supamario_ui15 as U15  # noqa: E402

# ---------------------------------------------------------------- the throw vanish
TV_AIR_WAIT = 4                      # frames in Fall from his reappearing to the queued aerial (v15: 0, the aerial at once)
TV_BACK_MOTION = 0x79                # ThrowB: the stick read along the way he faces at its end
ST_FALL = 0xE
AIR_MOTION = {**U15.AIR_MOTION, 5: 0x68}          # 5: neutral air
STICK_CODE = {5: 1, 1: 2, 2: 3, 3: 4, 4: 5}             # the aerial as ControlModule(0x10) gives it (func_311's)
AERIAL = {**U15.AERIAL, 5: dict(name='neutral air', frame=3, id=1, bone=5, off=(0.8, 0.0, 0.0), r=4.0)}
AERIAL_AT = {**U15.AERIAL_AT, 5: (4.708, 5.293)}   # measure()'s (forward, up)
SCRIPT_NAME = {**U15.SCRIPT_NAME, 5: 'AttackAirN'}

# ---------------------------------------------------------------- the Kamehameha's vanishes
KM_TAP_CD = 14                       # v15 12
KM_PROBE_UP = 50.0                   # v15 30: a floor slope (normal Y >= 0.6, at most 53.1 degrees) over 35 rises 46.7
KM_WALK_N = 7                        # km_slope: a floor followed (walked) to a spot in 7 steps (the full charge's 5 each,
KM_SLOPE = 4.0 / 3.0                 # a tap's 2.1), each step's floor within KM_SLOPE x the step + KM_WALK_PAD of the last
KM_WALK_PAD = 0.5                    # one's (a floor slope, normal Y >= 0.6, rises / drops at most 4/3 of a step)
KM_NONE = -1000000.0                 # km_slope: no floor followed there
KM_LAND_LIFT = 0.3                   # a spot on a floor: put this far over it ...
KM_FLAT_DY = 0.5                     # a grounded tap whose floor is within this of his height: his X only (v15's)
KM_TAP_DROP = round(U15.KM_TAP_DIST * 4.0 / 3.0, 3)     # a grounded tap: the floor under its end found this far down


def land_v():
    """... falling at the air charge's float limit (KAME_N_FALL_MAX: kame_n_air sets it every air frame of the charge)"""
    import supamario_kame_build as kb
    return kb.N_FALL_MAX


def taps(cd, first=U15.KM_FIRST, full=100):
    """the charge counts (1 .. full) that make a vanish, a direction held through the charge (km_tap's rule)"""
    out, c = [], 0.0
    for n in range(1, full + 1):
        if c > 0.5:
            c -= 1.0
        if n >= first and c <= 0.5:
            out.append(n)
            c = float(cd)
    return out


def msc_values():
    v = U15.msc_values()
    fl = U15.fl
    a, (fwd, up) = AERIAL[5], AERIAL_AT[5]
    v.update({'UI_TV_A5': str(a['frame']), 'UI_TV_F5': fl(fwd), 'UI_TV_U5': fl(up), 'UI_TV_R5': fl(a['r']),
              'UI_TV_AIR_WAIT': str(TV_AIR_WAIT), 'UI_TV_BACK_MOTION': '0x%X' % TV_BACK_MOTION,
              'UI_TV_ST_FALL': fl(ST_FALL),
              'UI_KM_TAP_CD': fl(KM_TAP_CD), 'UI_KM_PROBE_UP': fl(KM_PROBE_UP), 'UI_KM_WALK_N': str(KM_WALK_N),
              'UI_KM_WALK_NF': fl(KM_WALK_N), 'UI_KM_SLOPE': fl(round(KM_SLOPE, 4)), 'UI_KM_WALK_PAD': fl(KM_WALK_PAD),
              'UI_KM_NONE': fl(KM_NONE),
              'UI_KM_LAND_LIFT': fl(KM_LAND_LIFT), 'UI_KM_LAND_V': fl(land_v()),
              'UI_KM_FLAT_DY': fl(KM_FLAT_DY), 'UI_KM_TAP_DROP': fl(KM_TAP_DROP)})
    for k in range(1, 6):
        v.pop('UI_TV_M%d' % k, None)     # v16: the aerial goes by func_311's own stick code (tv_motion), not the motion
    assert KM_LAND_LIFT < land_v()   # the first frame's fall crosses the floor's line
    return v


def measure(c00, main_pac, game_bin=None):
    """U15.measure / script_check over AERIAL (neutral air too)"""
    saved = dict(U15.AERIAL), dict(U15.SCRIPT_NAME)
    U15.AERIAL.update(AERIAL)
    U15.SCRIPT_NAME.update(SCRIPT_NAME)
    try:
        return U15.measure(c00, main_pac, game_bin)
    finally:
        U15.AERIAL.clear()
        U15.AERIAL.update(saved[0])
        U15.SCRIPT_NAME.clear()
        U15.SCRIPT_NAME.update(saved[1])


def main():
    a = sys.argv[1:]
    if a[:1] == ['measure'] and len(a) in (3, 4):
        got, bad = measure(a[1], a[2], a[3] if len(a) > 3 else None)
        for k in sorted(got):
            print('%-12s frame %2d: forward %.3f up %.3f (depth %.3f)  AERIAL_AT %s' % (
                AERIAL[k]['name'], AERIAL[k]['frame'], got[k][0], got[k][1], got[k][2], AERIAL_AT[k]))
        same = all(abs(got[k][0] - AERIAL_AT[k][0]) < 0.01 and abs(got[k][1] - AERIAL_AT[k][1]) < 0.01 for k in got)
        print('AERIAL_AT %s; scripts %s' % ('matches' if same else 'DIFFERS', bad or 'match'))
        sys.exit(0 if same and not bad else 1)
    if a == ['taps']:
        for name, cd in (('v15', U15.KM_TAP_CD), ('v16', KM_TAP_CD)):
            t = taps(cd)
            print('%s: cooldown %d -> %d vanishes in a full charge, at charge frames %s' % (name, cd, len(t), t))
        sys.exit(0)
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
