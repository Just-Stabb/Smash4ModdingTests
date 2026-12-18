#!/usr/bin/env python3
"""Yuya's Stand-off up special: Highway Star's three hits link, the third launches up (the user, 2026-12-18).

  python3 -I tools/yuya_upb_link_acmd.py IN_tico_game.bin OUT_tico_game.bin

The user: "Can you make it so Yuya's up special hits connect into each other with the 3rd hit launching the opponent
up with medium knockback capped at 140kb using our Extra_ hitboxes?"

Highway Star's HsOffSpecialHi / HsOffSpecialAirHi (motion 0x91, ASBR 4hws01 SPA_04, fighters/yuya/README.md "Up")
has three hits, on game 34 / 44 / 54 (live 2 frames each), while he flies along the aim at 1 - 2 units a frame
(tico.c yy_tvo_speed_*): ASBR's 6% at 361 (KBG 105, BKB 30), 6% the same, 8% at 86 (KBG 105, BKB 70). At 361 the
first two knocked the victim away while Highway Star flew on, 10 - 20 units in the 10 frames between hits, so the
next one missed. Now:

- Hits 1 and 2: Extra_Special_Hitbox (47 parameters), angle 367: the victim is given the hitbox's own motion over the
  frame (docs/native-notes.md "Special angles 365 - 367": Highway Star's flight, whatever moves him), on the ground
  too (366 pulls only an airborne one), so he is carried along the flight into the next hit. Set knockback (FKB) 50,
  KBG 100, BKB 0: 20 frames of hitstun (knockback x 0.4) at any percent, more than the 10 frames to the next hit plus
  hitlag, and under tumble (80), so the victim flinches in place along the pull. SDI x 0.5 (was 1) so mashing out
  of the 10-frame gap is harder. Damage, hitbox place, effect, sound and hitlag stay.
- Hit 3: Extra_Special_Hitbox with KBMin / KBMax (49 parameters): ASBR's own launch (8%, angle 86, KBG 105, BKB 70:
  about 104 knockback at 0%, 140 at 50%, 177 at 100% before the hits, 100-weight) held to KBMax 140 (reached from
  about 50%), so it launches up with medium knockback and never more than 140 (a 4.2 a frame launch). Needs the knockback limits (exe_v46z_ui13 / gkb24,
  tools/hitbox_kb_cave.py): in Yuya's exe chain (c5f30431 base and every step after; checked at 0x02C218EC).
- Hits 2 and 3 are 6.0 (were 4.63 / 4.89): the pull eases the victim's speed toward Highway Star's over a few frames
  and each hit sits at its own offset on the bone (Z 7.5 / 7 / 5.5, Y 12 / 12 / 15.5), so the larger boxes catch a
  victim that lags or drifts a little behind.

The flight must last past the third hit: it starts on motion frame 34 and an uncharged one (23.5 units at 1 a frame,
both x his size) lasts 23.5 frames, to 57.5, after hit 3's 54 - 56. A flight cut short (a wall with no ledge, a
ceiling, a ledge caught) clears the hits there (tico.c yy_tv_end / yy_ledge), as before.

Hit frames are unchanged, so tools/yuya_fx.py hitfx (the hit effects, polled on these windows) is rerun after this
on the result. Each step checks what it finds: running the tool again on its own output changes nothing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402

SCRIPTS = ('hsoffspecialhi', 'hsoffspecialairhi')
SPECIAL = acmd.BY_NAME['special_hitbox']
EXTRA = acmd.BY_NAME_SIZE[('extra_special_hitbox', 48)]          # 47 parameters
EXTRA_KB = acmd.BY_NAME_SIZE[('extra_special_hitbox', 50)]       # + KBMin, KBMax
EXTRAS = dict(HitstunMul=0.0, HitstopMul=0.0, HitstopFrames=0, SelfHitstopMul=0.0, SelfHitstopFrames=0, DIMul=0.0)

LINK = dict(Angle=367, KBG=100, FKB=50, BKB=0, SDI=0.5)        # hits 1 and 2
LINK_SIZE = {1: 6.0}                                            # hit index -> size (hit 2)
LAUNCH = dict(Angle=86, KBG=105, FKB=0, BKB=70, Size=6.0)        # hit 3 (ASBR's launch, the box larger)
KB_MAX = 140.0


def convert(c, ident, changes, extra=None):
    """c (a Special_Hitbox or an earlier output of this tool) as `ident` with `changes`"""
    src = acmd.INFO[c.ident]['syntax']
    vals = dict(zip(src, c.params))
    vals.update(changes)
    vals.update({k: v for k, v in EXTRAS.items() if k not in vals or c.ident == SPECIAL})
    if extra:
        vals.update(extra)
    names = acmd.INFO[ident]['syntax']
    params = []
    for i, n in enumerate(names):
        v = vals[n]
        fmt = acmd.INFO[ident]['format'][i]
        params.append(float(v) if fmt == 1 else int(v))
    return acmd.Command(ident, params)


def edit(script):
    hits = [i for i, c in enumerate(script) if c.ident in (SPECIAL, EXTRA, EXTRA_KB)]
    assert len(hits) == 3, 'expected three hitboxes, found %d' % len(hits)
    for n, i in enumerate(hits):
        if n < 2:
            ch = dict(LINK)
            if n in LINK_SIZE:
                ch['Size'] = LINK_SIZE[n]
            script[i] = convert(script[i], EXTRA, ch)
        else:
            script[i] = convert(script[i], EXTRA_KB, dict(LAUNCH), dict(KBMin=0.0, KBMax=KB_MAX))
    return script


def main():
    src, dst = sys.argv[1], sys.argv[2]
    f = acmd.ACMDFile.load(src)
    for name in SCRIPTS:
        s = f.script(name)
        assert s is not None, name
        edit(s)
    f.save(dst)
    g = acmd.ACMDFile.load(dst)
    for name in SCRIPTS:
        print('%s:' % name)
        print(acmd.fmt_script(g.script(name)))


if __name__ == '__main__':
    main()
