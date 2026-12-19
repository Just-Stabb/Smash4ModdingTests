#!/usr/bin/env python3
"""Yuya's Stand-on tuning (request 2026-12-19, package yuya_standon_tuning_1219m; fighters/yuya/README.md "Stand-on
tuning"): the game / effect script changes, made on the shipped files (so it can be run again over another change's
output: each step checks what it finds and leaves a script it already changed as it is).

  python3 -I tools/yuya_standon_tuning_acmd.py TICO_GAME TICO_EFFECT BODY_GAME BODY_EFFECT OUTDIR
  python3 -I tools/yuya_standon_tuning_acmd.py --check TICO_GAME TICO_EFFECT BODY_GAME BODY_EFFECT

OUTDIR gets weapon/tico/game.bin, weapon/tico/effect.bin, body/game.bin, body/effect.bin (every other script byte for
byte its input's). --check: only report whether the inputs are already this tool's output (exit 1 if not).

Highway Star (tico game.bin):
- attackairf (Stand-on forward air): hit 1 (5 %, motion frames 10 - 11) an autolink: angle 367 (the victim is given the
  hitbox's own movement: docs/native-notes.md "Special angles 365 - 367"; 367 pulls a grounded victim too), set
  knockback FKB 40 / KBG 100 / BKB 0 (Smash 4's set knockback: (21 x 1.4 x 200 / (w + 100) + 18) = 47.4 at weight 100:
  18 frames of hitstun at any percent, under tumble), SDI 0.5;
  tico.c yy_lk_* carries the victim into hit 2's place (motion frames 18 - 21). Hit 2 unchanged.
- specialhi / hsspecialairhi (Stand-on up special): weaker (26 % -> 18 %, KBG 105 -> 90, BKB 71 -> 60) and its box
  moved for the new held pose (motion frame 20, before the slide: tico.c yy_tv_hold_f): FRAME(26) -> FRAME(19), from
  LHandN (0x7DB, the slide pose's leading hand) to TransN (0x7D0) at (0, 6, 0) (his body's middle in the frame-20
  pose: hip (-1.5 fwd, 4.1 up), head (-0.5, 7.8)), size 3.78 -> 4.5. Remove_All_Hitboxes stays at FRAME(44).
- specials / hsspecialairs (Stand-on side special): the ten rapid hits 1.5 % -> 1 %, DisableHitlag 1 (no hitlag on
  either side: Highway Star follows Yuya's frame, which runs on through Highway Star's hitlag, so a rapid hit's hitlag
  put his script, his travel and his finisher's single live frame (motion frame 38) past a frozen victim; the finisher
  only landed in a Stand Rush, where his motion runs on his own frame and stops in his hitlag); the finisher 15 % ->
  10 %, KBG 105 -> 85 (BKB 30). tico.c yy_lk_* carries the rapid hits' victim along with him into the finisher.
- speciallw / hsspecialairlw (Stand-on down special): ShieldDamage 0 -> 1: (16 + 1) x 1.19 (the common shield damage
  multiplier, fighter_param_common 0x020000CA) = 20.2 of the shield's 50 HP (0x020000C2): 2/5. Its high shieldstun is
  tico.c's (yy_lw_guard_*: the position variables' q 7, docs/position-variables.md).
Highway Star (tico effect.bin):
- specialhi / hsspecialairhi: the hit-effect polls of frames 27 - 45 can't run while his motion is held on frame 20
  (a held motion's script waits), so they are dropped (1219o's victim-placed ones too: tico.c yy_tv_hit_fx plays
  0x34A0032 once, on the fighter hit); the swing trail (Sword_Glow on LHandN) from FRAME(28) to FRAME(20),
  Terminate_Sword_Glow kept at FRAME(44).
Yuya (body game.bin / effect.bin):
- standonspeciallw / standonspecialairlw: the Stand Rush window starts at game 17.5 (anm 7; was 26.5, anm 11):
  yuya.c yy_rush_lw_start(); the scripts' cue (game) and flash (effect) blocks from FRAME(18) (were from 27), their
  flash on spine1's place each frame (FK of StandOnSpecialLw on the body vbn: FLASH_POS below).
- standonspecialn: the command grab box radius 5.34 -> 8.0 (GRAB_R_MUL 1.5 in tools/yuya_specials_acmd.py), its
  place kept. The air script has no box (as before).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402

SPECIAL = acmd.BY_NAME['special_hitbox']
END = acmd.END
VAR_30 = 0x0F00031E

FAIR = ('attackairf',)
FAIR_LINK = dict(Angle=367, KBG=100, FKB=40, BKB=0, SDI=0.5)
UPB = ('specialhi', 'hsspecialairhi')
UPB_OLD_FRAME, UPB_FRAME = 26.0, 19.0
UPB_HIT = dict(Damage=18.0, KBG=90, BKB=60, Bone=0x7D0, X=0.0, Y=6.0, Z=0.0, Size=4.5)
SIDE = ('specials', 'hsspecialairs')
SIDE_RAPID = dict(Damage=1.0, DisableHitlag=1)
SIDE_FINISH = dict(Damage=10.0, KBG=85)
DOWN = ('speciallw', 'hsspecialairlw')
DOWN_SHIELD = 1
UPB_FX_OLD_GLOW, UPB_FX_GLOW = 28.0, 20.0
RUSH_LW = ('standonspeciallw', 'standonspecialairlw')
RUSH_LO_OLD, RUSH_LO = 27, 18
GRAB_SIZE_OLD, GRAB_SIZE = 5.34, 8.0
# Yuya's spine1 (bone 0 place: up, forward) on StandOnSpecialLw frames 18 - 26 (FK, body vbn; frame 27 is the
# shipped block's 12.68 / -2.2, matching)
FLASH_POS = {18: (12.68, -2.03), 19: (12.68, -2.06), 20: (12.68, -2.08), 21: (12.68, -2.11), 22: (12.68, -2.13),
             23: (12.68, -2.14), 24: (12.68, -2.16), 25: (12.68, -2.18), 26: (12.68, -2.19)}


def P(c, n):
    return c.params[c.info['syntax'].index(n)]


def setp(c, **kv):
    syn, fmt = c.info['syntax'], c.info['format']
    for k, v in kv.items():
        i = syn.index(k)
        c.params[i] = float(v) if fmt[i] == 1 else int(v)


def hits(sc):
    return [c for c in sc if c.ident == SPECIAL]


def fair(sc):
    h = hits(sc)
    assert len(h) == 2, 'attackairf: %d hitboxes' % len(h)
    if P(h[0], 'Angle') == 367:
        return False
    assert P(h[0], 'Angle') == 361 and P(h[0], 'Damage') == 5.0, str(h[0])
    setp(h[0], **FAIR_LINK)
    return True


def upb(sc):
    h = hits(sc)
    assert len(h) == 1, 'specialhi: %d hitboxes' % len(h)
    if P(h[0], 'Bone') == UPB_HIT['Bone']:
        return False
    assert P(h[0], 'Damage') == 26.0, str(h[0])
    setp(h[0], **UPB_HIT)
    fr = [c for c in sc if c.name == 'FRAME' and c.params[0] == UPB_OLD_FRAME]
    assert len(fr) == 1
    fr[0].params[0] = UPB_FRAME
    return True


def side(sc):
    h = hits(sc)
    assert len(h) == 11, 'specials: %d hitboxes' % len(h)
    if P(h[-1], 'Damage') == SIDE_FINISH['Damage']:
        return False
    assert all(P(c, 'Damage') == 1.5 for c in h[:10]) and P(h[-1], 'Damage') == 15.0
    for c in h[:10]:
        setp(c, **SIDE_RAPID)
    setp(h[-1], **SIDE_FINISH)
    return True


def down(sc):
    h = hits(sc)
    assert len(h) == 1
    if P(h[0], 'ShieldDamage') == DOWN_SHIELD:
        return False
    assert P(h[0], 'ShieldDamage') == 0
    setp(h[0], ShieldDamage=DOWN_SHIELD)
    return True


def upb_fx(sc):
    """drop the hit-effect poll blocks (Float_Var_Compare .. its True block) and the latch, move the trail"""
    glow = [c for c in sc if c.name == 'Sword_Glow']
    if glow and not any(c.name == 'Hit_Check' for c in sc):
        return False
    assert len(glow) == 1
    out, i, t = [], 0, 0.0
    term = [c for c in sc if c.name == 'Terminate_Sword_Glow']
    assert len(term) == 1
    out = [acmd.Command(acmd.BY_NAME['frame'], [UPB_FX_GLOW]), glow[0],
           acmd.Command(acmd.BY_NAME['frame'], [44.0]), term[0], acmd.Command(END)]
    sc[:] = out
    return True


def C(name, *p):
    return acmd.Command(acmd.BY_NAME[name.lower()], list(p))


def block_of(sc, frame):
    """the commands of FRAME(frame) up to the next FRAME"""
    for i, c in enumerate(sc):
        if c.name == 'FRAME' and c.params[0] == frame:
            j = i + 1
            while j < len(sc) and sc[j].name != 'FRAME' and sc[j].ident != END:
                j += 1
            return i, sc[i + 1:j]
    return None, None


def rush_early(sc, effect):
    """FRAME(18) - FRAME(26) blocks, copies of FRAME(27)'s (the effect's flash at spine1's place that frame)"""
    first = [c.params[0] for c in sc if c.name == 'FRAME']
    if first and first[0] <= RUSH_LO:
        return False
    i, blk = block_of(sc, float(RUSH_LO_OLD))
    assert i is not None and first[0] == RUSH_LO_OLD, first[:3]
    assert any(c.name == 'World_Stop' for c in blk) if not effect else any(c.name == 'Graphic_Effect2' for c in blk)
    new = []
    for n in range(RUSH_LO, RUSH_LO_OLD):
        new.append(C('FRAME', float(n)))
        for c in blk:
            d = acmd.Command(c.ident, list(c.params))
            if effect and d.name == 'Graphic_Effect2':
                setp(d, Y=FLASH_POS[n][0], Z=FLASH_POS[n][1])
            new.append(d)
    sc[i:i] = new
    return True


def grab(sc):
    g = [c for c in sc if c.name == 'Grab_Collision2']
    assert len(g) == 1
    if abs(P(g[0], 'Size') - GRAB_SIZE) < 1e-4:
        return False
    assert abs(P(g[0], 'Size') - GRAB_SIZE_OLD) < 1e-3, str(g[0])
    setp(g[0], Size=GRAB_SIZE)
    return True


STEPS = [('tico_game', FAIR, fair), ('tico_game', UPB, upb), ('tico_game', SIDE, side), ('tico_game', DOWN, down),
         ('tico_effect', UPB, upb_fx), ('body_game', RUSH_LW, lambda s: rush_early(s, False)),
         ('body_effect', RUSH_LW, lambda s: rush_early(s, True)), ('body_game', ('standonspecialn',), grab)]
OUT = {'tico_game': ('weapon', 'tico', 'game.bin'), 'tico_effect': ('weapon', 'tico', 'effect.bin'),
       'body_game': ('body', 'game.bin'), 'body_effect': ('body', 'effect.bin')}


def run(paths, out=None):
    files = {k: acmd.ACMDFile.load(p) for k, p in paths.items()}
    changed = []
    for key, names, fn in STEPS:
        for n in names:
            sc = files[key].script(n)
            assert sc is not None, (key, n)
            if fn(sc):
                changed.append((key, n))
    if out:
        for k, f in files.items():
            p = os.path.join(out, *OUT[k])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            f.save(p)
    return files, changed


def main():
    a = sys.argv[1:]
    check = '--check' in a
    a = [x for x in a if x != '--check']
    if len(a) != (4 if check else 5):
        raise SystemExit(__doc__)
    paths = dict(zip(('tico_game', 'tico_effect', 'body_game', 'body_effect'), a[:4]))
    files, changed = run(paths, None if check else a[4])
    if check:
        print('to change: %s' % (', '.join('%s %s' % c for c in changed) or 'nothing'))
        sys.exit(1 if changed else 0)
    for key, n in changed:
        print('%s %s:' % (key, n))
        print(acmd.fmt_script(files[key].script(n))[:4000])


if __name__ == '__main__':
    main()
