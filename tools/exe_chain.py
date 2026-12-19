#!/usr/bin/env python3
"""Rebuild the modpack's executable from its base through an ordered list of re-appliable steps.

  python3 tools/exe_chain.py BASE.rpx OUT.rpx [--upto NAME] [--work DIR]

BASE must be the executable named in BASE_SHA1 (refused otherwise). Each step runs a tool that prints rpx_patch.py
arguments for the executable as the steps before it left it, and rpx_patch.py writes the next one; every step's
SHA-1 is printed, and OUT is the last step's executable (or the one --upto names). A step is appended to STEPS, in
order; each step's own test is named with it (run it against the step's input and output).

The chain (docs/kind-expansion.md "The series symbol"):
- base: c5f30431 (Incineroar v5's executable: be400445 got_hit -> 6aedc74c motion_trail v1.1 -> bb57c70e Incineroar v2
  -> 4edb0479 v3 -> 192d299e Kirby builder -> 34572ef7 v4 -> c5f30431 v5)
- series: tools/series_cave.py --add 0x2B:dragonquest --add 0x2C:myheroacademia (the cave 0x04B8B000 - 0x04B8C000
  rebuilt with 0x2A minecraft kept; test tools/series_test.py OUT IN --add ...)
- gaogaen_rope: tools/gaogaen_rope_cave.py (Incineroar v8: his rope article, weapon kind 0x1AA, a copy of Mario's
  fireball with his own article list, through tools/weapon_expand_append.py; region gaogaen_rope 0x04C22000 -
  0x04C24000; test tools/gaogaen_rope_cave.py test OUT IN)
- acmd_vars: tools/acmd_vars_cave.py (acmd_vars v1: variables in the number fields of the effect, speed, motion-rate,
  position / rotation and the mod's own ACMD commands; region acmd_vars 0x04C25000 - 0x04C28000, the text grown to it,
  trampolines 0x037EE500 / 0x037EE504 / 0x037EE508; test tools/acmd_vars_test.py OUT IN; order-free with the other
  steps: it reads the hooks' targets from its input)
- trail_guard: tools/trail_guard_cave.py (trail_guard v1: the trail draws' four vertex locks checked, a failed one
  skips that trail's frame instead of writing through 0; live trails capped at the manager's create, 12 per object
  and 48 in all; region trail_guard 0x04C28000 - 0x04C29000; test tools/motion_trail_test.py OUT IN --guard; reads
  and asserts its hooked words on its input)
- line_guard: tools/line_guard_cave.py (line_guard v1: lt_core's ray call goes on only for a GroundModule of a class
  with the game's own ray check (the 0x10-byte placeholder of Mario's pump and the like: r3 0, nothing met), and
  acmd_ext's accessor cache loses a dead object's entry when a new object with its WorkModule address is set up
  (WM_RESET 0x02BF5864 -> trampoline 0x037EE50C); the session 29 crash at 0x02C39FEC; region line_guard 0x04C29000 -
  0x04C2A000; test tools/line_guard_test.py OUT IN; reads and asserts its hooked words on its input)
- yuya: tools/yuya_cave.py (Yuya phase 1: kind 0x4A on Rosalina through kind_expand_incremental with kind_expand's
  cave spilled past 0x04BAD800 into region kind_spill 0x04C2A000 - 0x04C2C000, the words other caves wrote in it
  moved, his sound alias row, his own tico weapon kind 0x1AB in region yuya_weapons 0x04C2C000 - 0x04C2D000; the text
  grown to it; test tools/yuya_cave.py test OUT IN)
- jojo_series: tools/series_cave.py --add 0x2D:jojo (Yuya phase 2: the JoJo series symbol, his ui_character_db series;
  the series cave 0x04B8B000 - 0x04B8C000 rebuilt from its copy with 0x2A - 0x2C kept, the stub's count 0xCF -> 0xD0,
  the only original word changed; test tools/series_test.py OUT IN --add 0x2D:jojo)
- yuya_motions: tools/yuya_motion_cave.py (Yuya hitboxes phase: kind 0x4A's motion table 0x253 -> 0x265 (his Stand-on
  motions) and tico 0x1AB's 121 -> 148 (Highway Star's paired motions), from extra_kinds.json's yuya "motions_new" /
  "weapon_motions_new"; region yuya_motions 0x04C2E000 - 0x04C34000, the text grown to it (0x04C2D000 - 0x04C2E000
  left for the Stand Rush World_Stop); 5 motion-info words in place, all in caves; test tools/yuya_motion_test.py
  OUT IN)
- world_stop: tools/world_stop_cave.py (Yuya phase 4: the ACMD command World_Stop(Frames, Keep), the Stand Rush
  start's world stop, chained in front of Supamario's ws_* hooks; region world_stop 0x04C2D000 - 0x04C2E000,
  trampolines 0x037EE4E0 - 0x037EE4F4; test tools/world_stop_test.py OUT IN)
- yuya_stats: tools/yuya_stats_cave.py (Yuya phase 4: his Stand-on movement stats from his vl special_n while his
  Stand is on, through the fighters' get_float head 0x02F1DBE4; region yuya_stats 0x04C34000 - 0x04C35000, the text
  grown to it; test tools/yuya_stats_test.py OUT IN)
- team_vars: tools/team_vars_cave.py (Yuya's Stand-off down special skips teammates: TEAM_OF, the read-only variables
  0x0F000510 + target (0 - 10, 12), another fighter's TeamModule team id, -1 for no fighter, on position_vars' get_float
  exit for IDs past 0x400 (0x037EDC94, in front of costume_group's) and their writes dropped on its set_float exit
  (0x037EDCB4); region team_vars 0x04C35000 - 0x04C36000, the text grown to it; test tools/team_vars_test.py OUT IN)
- yuya_drain_hud: tools/yuya_drain_hud_cave.py (Yuya's drain on the damage panels: ASBR's absorb effect as one
  ribbon from the drained fighter's percent to his, the victim's "+0.8%" and his gray health "-X.X%", from his
  VAR_16 - VAR_19; the panel update chain under Mewtwo's hook (mewtwo -> yuya_drain_hud -> lucario -> ...); version 3:
  the layout the game shows (the panel's +0xA0) and each slot's panel by its ordinal; region yuya_drain_hud 0x04C36000 -
  0x04C37000, the text grown to it; test tools/yuya_drain_hud_cave_test.py OUT IN)
- yuya_motions2: tools/yuya_motion_cave.py --stage 2 (bug 1216 G1 / G7: kind 0x4A's motion table 0x265 -> 0x267
  (StandOnSpecialNHit, StandOnAttackDashHit: the command grab's and the dash attack's follow-ups) and tico 0x1AB's 148 ->
  150 (HsSpecialNHit, HsAttackDashHit), from extra_kinds.json's yuya "motions_new2" / "weapon_motions_new2": stage 1's
  tables copied with the new entries appended into region yuya_motions2 0x04C37000 - 0x04C3D000, the text grown to it,
  the same 5 motion-info words rewritten (asserted: stage 1's values or its own); every earlier step's output unchanged;
  test tools/yuya_motion_test.py OUT IN --stage 2)
- yuya_motions3: tools/yuya_motion_cave.py --stage 3 (the borrowed moves, fighters/yuya/README.md "Borrowed moves":
  kind 0x4A's motion table 0x267 -> 0x26A (StandOnAttackHi3, StandOnAttackHi4, StandOnAttackAirB: Yuya's StandOn
  bodies beside Highway Star's up tilt / up smash / back air) from extra_kinds.json's yuya "motions_new3", the move
  flag 0x4 ORed into AttackS3 0x58 / AttackHi3 0x5C (yuya_motion_cave.FLAG_SET: Little Mac's jab 2 and Bayonetta's
  forward tilt 2 move him); tico 0x1AB's 150 entries copied, none new; region yuya_motions3 0x04C3D000 - 0x04C43000,
  the text grown to it, the same 5 motion-info words rewritten (asserted: stage 2's values or its own); every earlier
  step's output unchanged; test tools/yuya_motion_test.py OUT IN --stage 3)
- (next steps go here, each in its own region: tools/exe_layout.py)
"""
import argparse
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA1 = 'c5f304317bcaaaa4136402279048eab0b6aeb9ad'
SERIES_ADD = ['--add', '0x2B:dragonquest', '--add', '0x2C:myheroacademia']
# (name, the command printing rpx_patch arguments ({rpx}: this step's input), its test ({out} / {rpx}))
STEPS = [
    ('series', ['series_cave.py', '--rpx', '{rpx}'] + SERIES_ADD,
     ['series_test.py', '{out}', '{rpx}'] + SERIES_ADD),
    ('gaogaen_rope', ['gaogaen_rope_cave.py', '--rpx', '{rpx}'],
     ['gaogaen_rope_cave.py', 'test', '{out}', '{rpx}']),
    ('acmd_vars', ['acmd_vars_cave.py', '--rpx', '{rpx}'], ['acmd_vars_test.py', '{out}', '{rpx}']),
    ('trail_guard', ['trail_guard_cave.py', '--rpx', '{rpx}'], ['motion_trail_test.py', '{out}', '{rpx}', '--guard']),
    ('line_guard', ['line_guard_cave.py', '--rpx', '{rpx}'], ['line_guard_test.py', '{out}', '{rpx}']),
    ('yuya', ['yuya_cave.py', '--rpx', '{rpx}'], ['yuya_cave.py', 'test', '{out}', '{rpx}']),
    ('jojo_series', ['series_cave.py', '--rpx', '{rpx}', '--add', '0x2D:jojo'],
     ['series_test.py', '{out}', '{rpx}', '--add', '0x2D:jojo']),
    ('yuya_motions', ['yuya_motion_cave.py', '--rpx', '{rpx}'], ['yuya_motion_test.py', '{out}', '{rpx}']),
    ('world_stop', ['world_stop_cave.py', '--rpx', '{rpx}'], ['world_stop_test.py', '{out}', '{rpx}']),
    ('yuya_stats', ['yuya_stats_cave.py', '--rpx', '{rpx}'], ['yuya_stats_test.py', '{out}', '{rpx}']),
    ('team_vars', ['team_vars_cave.py', '--rpx', '{rpx}'], ['team_vars_test.py', '{out}', '{rpx}']),
    ('yuya_drain_hud', ['yuya_drain_hud_cave.py', '--rpx', '{rpx}'], ['yuya_drain_hud_cave_test.py', '{out}', '{rpx}']),
    ('yuya_motions2', ['yuya_motion_cave.py', '--rpx', '{rpx}', '--stage', '2'],
     ['yuya_motion_test.py', '{out}', '{rpx}', '--stage', '2']),
    ('yuya_motions3', ['yuya_motion_cave.py', '--rpx', '{rpx}', '--stage', '3'],
     ['yuya_motion_test.py', '{out}', '{rpx}', '--stage', '3']),
]


def sha1(path):
    return hashlib.sha1(open(path, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('out')
    ap.add_argument('--upto')
    ap.add_argument('--work', help='where the intermediate executables go (default: next to OUT)')
    a = ap.parse_args()
    got = sha1(a.base)
    if got != BASE_SHA1:
        sys.exit('exe_chain: the base is %s, not %s' % (got, BASE_SHA1))
    work = a.work or os.path.dirname(os.path.abspath(a.out))
    cur = a.base
    print('base   %s  %s' % (got, a.base))
    for name, cmd, test in STEPS:
        nxt = os.path.join(work, 'chain_%s.rpx' % name)
        argv = [sys.executable, '-I', os.path.join(HERE, cmd[0])] + [x.format(rpx=cur) for x in cmd[1:]]
        args = subprocess.run(argv, check=True, capture_output=True, text=True).stdout.split()
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'rpx_patch.py'), cur, nxt] + args, check=True,
                       capture_output=True)
        print('%-6s %s  %s  (test: %s)' % (name, sha1(nxt), nxt, ' '.join([test[0]] + [x.format(rpx=cur, out=nxt)
                                                                                   for x in test[1:]])))
        cur = nxt
        if name == a.upto:
            break
    with open(cur, 'rb') as f, open(a.out, 'wb') as g:
        g.write(f.read())
    print('out    %s  %s' % (sha1(a.out), a.out))


if __name__ == '__main__':
    main()
