#!/usr/bin/env python3
"""Yuya phase 1 (fighters/yuya/README.md) in his compiled MSC and his Luma's, run in the MSC interpreter of
tools/rolloff_hold_test.py with the game's modules mocked:

  python3 tools/yuya_msc_test.py YUYA.mscsb TICO.mscsb [fighters/yuya/yuya.c] [fighters/yuya/weapons/tico.c]
      [--vl fighter_param_vl_yuya.bin] [--acmd BODY_GAME_BIN] [--base OLD_YUYA.mscsb OLD_TICO.mscsb OLD_yuya.c OLD_tico.c]

--vl: the param file the WorkModule reads of categories 4 - 8 are served from (custom slot 0); default the repo's dump of
the shipped one (reference/params/vl/Yuya_and_Highway_Star.csv, Default column).

Yuya (the status-shift hook func_80 -> yy_status_shift, the Entry init func_2161, GuardOn / Guard's loops func_400 /
func_406, GuardOff's loop func_410; func_16, the status request, recorded instead of run):
  A  his Luma made once at match start (Entry, whichever of the hook and the init runs first) and after a KO (the first
     status after Dead), never while he has one; the claim (VAR_26) set when made
  B  the Stand toggle: shield + special on the ground (GuardOn and Guard) asks GuardOff; GuardOff's loop holds him
     (no other code) for yy_toggle_total() frames, the Stand flips on frame yy_toggle_startup(), then Wait is asked;
     no toggle in the air or without the special press; a toggle with the Stand on turns it off
  C  a hit during the toggle cuts it short: before the switch frame the Stand stays as it was, after it the new one
  D  Highway Star hides (VAR_25 = 1) in every status yy_hide_status() lists (each one named from
     reference/msc-note-sheet/Actions_Fighters.csv: every hit, flinches included, grabs, dizzy / sleep, KO, respawn) and
     in no other; the Stand flag (VAR_24) is kept through the hidden statuses, so he comes back on leaving them only if
     the Stand was on when the hit landed
  E  KO: the Stand goes off at Dead (he respawns in Stand off), no Luma made at Dead / the waiting status, one after it
  K  the air switch (EscapeAir's loop func_377, Fall's loop func_503): the air dodge run as the game runs it (its main
     func_375 on its frame 1, then each frame its per-frame function func_379 and its loop); special on air dodge
     frames 1 - yy_air_window() asks Fall (and ends the dodge's intangibility), on frame 6 or later or without the
     press nothing; in Fall the switch is held on the ground toggle's clock (the press the switch's frame 1, the Stand
     flips on frame yy_toggle_startup(), Fall's own loop runs again on frame yy_toggle_total()); a hit before / after
     the flip; a landing hands the rest to GuardOff with the count kept (flip / Wait on the same frames); a plain Fall,
     and a Fall after a ground toggle, not held; a ledge grab (Fall's cliff check func_56, run before the hold) cuts
     the switch short as a hit does (CliffCatchMove 0x72; before the flip the old Stand, after it the new); nothing
     else let through while held (every transition on, every input in, the probe flag set)
Luma (his status table as func_43 leaves it, the per-frame hook global14):
  F  every status 0 - 0x31: pre / main / end Yuya's (yy_pre / yy_main / yy_end), init / exec / the 6th none; yy_pre's
     StatusModule(5, ...) the vanilla status 4's (situation 5, kinetic 2, GC 0)
  G  the pin, every frame: Yuya's position + (yy_offset_fwd() x his facing, yy_offset_up()), his facing; not moved
     while Yuya is Dead / waiting; the hurtbox off (HitModule(0x2710, 3)) every frame; the attacks cleared every
     frame while hidden (Stand off, Yuya hidden, no Yuya), never while shown (his paired motion's hitboxes)
  H  visible iff the Stand is on (SLOTn_SHARED_0) and not hidden (SLOTn_SHARED_1)
  I  the owner: the Yuya whose claim is 1 (the claim then 2), nearest of those; else the nearest Yuya; a slot that is
     no longer Yuya is searched again; no Yuya: hidden, not moved
  J  hidden, or shown with a Yuya motion that has no pair: the idle (motion 0x3D, FitRosettaTicoMainA00FreeWait1),
     replayed when it isn't playing or has ended
Hitboxes phase (the Stand-on motions, exe step yuya_motions):
  M  Yuya: every motion change (func_22, through global21 = func_107) plays the base slot's StandOn motion (0x253 -
     0x264, STANDON below) while the Stand is on and he isn't hidden, the base slot otherwise; SpecialHi's in the air
     StandOnSpecialAirHi; the custom-special offsets (global51 - 55) still apply to an unmapped slot; func_32 (the
     specials' ground / air switch) takes the StandOn motion as the slot's; other slots untouched
  N  Yuya publishes his motion and frame every frame (func_82): VAR_27 / VAR_28
  P  Highway Star, shown: Yuya's motion (SLOTn_SHARED_3) -> his paired motion (PAIRS below, from yuya_motions.json
     "tico"), started on Yuya's frame (SLOTn_SHARED_4) at rate 1; kept while within 1.5 frames of Yuya's, put back
     on Yuya's frame past that; a Stand-on attack (Yuya's 0x253 - 0x264) pins him at offset 0, everything else at
     the placeholder; hidden: the idle, the placeholder
Size (phase 2 fixes):
  S  Yuya publishes his size every frame (func_82): VAR_29 = fighter_param 44 (0x300002C) x his posture scale; Highway
     Star takes it as his posture scale (PostureModule 0x2713, set only when it differs), 1 before Yuya has published
The Stand-off specials (README "Stand-off specials"):
  U  Yuya: Stand off each special's main is the footprints' (Stand on the Stand-on one, hidden neither): the neutral
     held on its frame 29 while special is held (60 at most), released by the stick (up 0x215, forward 0x21D, down
     0x225), its charge in VAR_27's fraction; the side held on 22, its footprints sent on 23 (mode 11) 13 - 69.6 ahead;
     the down's runner sent 14 x his size ahead (mode 12); modes alternate their fraction; a footprint mode outlives
     his status changes, ends at Highway Star's 19, a hit, the Stand turned on, a KO; the drain (mode 13): its ticks
     (ASBR's 0.2 a tick x 0.4), his heal as gray health (never past his %), its print, no time limit, none while the
     victim is intangible, over on the victim's KO / his hit (no tick on the hit's frame, clinging) / his throw; the
     gray: 0.8 a tick, nothing back for 180 frames after the last tick, then 0.2 % a frame, lost on a hit (his % up,
     a hit status) and his KO, capped at his %; the HUD values VAR_16 - VAR_19 (the absorb effect's frame 1 - 50 from
     each tick and again if ticks landed meanwhile, the victim's slot + 1, the tick in tenths, the gray in tenths),
     written only when they change; the Stand turned on (ground / air switch) ends modes 11 / 12 / 13 on the flip
     frame, no drain tick on it or after; the up special's Stand-off hold (24) and shortest travel (23.5), the
     Stand-on one's kept
  V  Highway Star: the neutral's carriers (attack12 / 13 / 100) hidden, on Yuya's frame, at his place + the charge
     along the aim, hits live; the Stand-off up special shown with HsOffSpecialHi, its flight at SPA_04's speeds from
     frame 34; the prints' turn (VAR_0 - VAR_2 by his facing); the side's hits on the ground under their place (in
     the air off the stage), their end (19, frame 30); the down's runner along the floor (1.5), homing, its flat
     prints, the leap (within 15, aimed once, 14 frames at 1.25, then 0.75 falling), the catch (13), a shield (caught:
     unblockable), an intangible target, a floor's end (no lifetime), sent in the air; the cling on the victim; the
     Stand turned on in every mode and the neutral's carrier (hits cleared, prints killed, shown); done (19); teams
     (SLOTn_TEAM, tools/team_vars_cave.py, mocked: unset = the slot number, free-for-all): Yuya's teammates never
     targeted or caught (an ally nearer than the enemy, only allies left = no target), free-for-all as before
  X  the values read from fighter_param_vl_yuya.bin (README "Editing Yuya / Highway Star's params"): each moved function
     (VL_MOVED) and Highway Star's offsets / speeds (yy_vl, VL_INLINE) give the old constant bit for bit, the file holds
     them; with --base his place (every Stand-on motion's frames) and the up special's travel speeds as the previous
     build's; a copy of the file with one value changed changes the move: his down smash forward offset, the down
     special runner's speed, the drain's amount, the gray health's delay, the neutral's charge distance
  Z  the cancel chain (bug 1216 G9): jab > tilt > smash > special on a hit / shield (his or Highway Star's, VAR_26),
     any direction, skipping, forward only, aerials into specials, Stand off too, not specials in Stand Rush; never on
     a whiff; the buffer (a press in the startup or hitlag fires on the first open frame, hitlag doesn't age it, 10
     frames, older dropped, no delay once open); the chained normals' VAR_20 0.6 (Highway Star's VAR_3), a chained
     smash's no charge, chained specials full knockback
  SJ the single jab (README "Single jab"): the jab (Stand on and off, every jab type, any combo count before, every jab
     flag on, attack pressed / held, hits) plays jab 1 only and asks no jab (0x25) or rapid jab (0x26) before its
     cancel frame; a new jab from the cancel frame is jab 1 again; the ground attack never asks the rapid jab; yuya.c
     asks 0x26 nowhere; Stand off the dash attack plays Attack11 (jab 1: --acmd BODY_GAME_BIN checks its script has
     the hit), keeps his speed (no stop) and cancels on the motion's frame; Stand on it is StandOnAttackDash as before;
     the up smash term's latch in it whatever jab 1's script did to flag 0x2100000D
  ST README "Stand-on tuning" (request 2026-12-19; standon_tuning_checks): the side special's rapid hits link into its
     finisher at every charge (ss_sim: the build's MSC placing Highway Star on Yuya's frame and carrying the victim,
     its set knockback, the boxes' FK centres SS_BOX; ground / air, two starts, three weights; also counted without the
     carry), the carry's marking (a hit's victim in hitstun in the box; no whiff, teammate, far one, own hitstop); the
     forward air's hit 1 into hit 2 (fa_sim); the down special's shield stun (q 7 = 1025, its hitstop and two frames
     out; none on a hurtbox hit, out of GuardDamage, a teammate, a far one, another move); the up special's hit effect
     from MSC; its constants (the way back: R; its distances / charge: Q, X)
  UL the Stand-off up special's hits link (report 2026-12-19; upb_sim, also `--upb-trace OUT` for the frame-by-frame
     table): in his hitlag (StopModule 1) he stands still (no step, no distance used, no frame counted); his flight
     waits at its end until hit 3's window is over (motion frame 56); a fighter in hitstop / hitstun at hit 1 / hit 2
     is marked (not Yuya, not a teammate, not one outside the box) and carried a 1 / (frames left) part of the way to
     the next hit's place out of hitlag (none in his or its own hitstop), its collision the air's; the victim's path
     simulated frame by frame (a medium body, Smash 4 hitlag, set knockback 50's 20 frames of hitstun, gravity) at 0 %
     and 100 %, ground and air, tapped and full charge, up / diagonal / forward, with angle 367 giving it his motion,
     nothing, or a 361-like push away (its effect is unconfirmed): all three hits land; the previous build's misses
  W  (with --base, the previous build) Stand on unchanged: the same Stand-on scenarios (every special: charges, Stand
     Rush, the command grab, the travel and ledge pull; the publish, the shifts; Highway Star's follow, split,
     travel, hit, hidden) run in both builds give the same calls (all but the reads), requests, motions, VARs, places
  RS Training Mode's Reset with the Stand on (README "Training reset"; reset_checks): Highway Star kept, his globals
     with him, Yuya set up again in place with his VARs forgotten or kept: no second Highway Star, he keeps his
     Yuya, reads no slot past 0 - 7, requests effects only from bank 0x34A's 0x00 - 0x2F, is placed at Yuya's new
     place; VARs forgotten: hidden, the off flash, the aura killed, and the on flash and a new aura when the Stand
     comes on again; VARs kept: still shown, the aura (killed by the game's clear-all) made again the frame after the
     reset (its handle no longer live: EffectModule 0x1A), then only by its 0x190-frame renewal
  HL his "hit since the move started" record started again on each motion change / restart (hitlog_checks)
  TW (report 2026-12-19, "Highway Star glows magenta"): Luma's native twinkle effects (TwinkleFree 0x3270016,
     TwinkleAttack 0x3270003, Warp 0x3270015: Rosalina's bank, asked by the native code on flag 0x20000011,
     tools/yuya_twinkle_test.py) killed at once (EffectModule 0x2723, particles too) on every frame, shown or hidden,
     in every mode; no other effect of that bank killed or asked
  HC (report 2026-12-19, "if an attack is cancelled ... the hitbox doesn't go away"): whenever his motion is switched
     to follow Yuya's (a landing cutting an aerial, a hit cutting a tilt, a chain cancel, a follow-up, the Stand-off
     neutral's carrier) his attacks are cleared (AttackModule 0x2719) before the switch, once; never mid-move, never on
     a special's air / ground switch (StandOnSpecial(Air)N / S / Hi / Lw), never through a split or the travel (the
     moves he finishes alone keep their hitboxes); his hit record starts again after the switch (0x2724)
  NP package 1219p (p1219_checks; README "1219p"): NP1 the air Stand Rush's shield press never air dodges (func_62's
     yy_ad_ok, Fall's first frame included), a new press does; no special in a Stand Rush from a status's first frame
     (global25 - 28 = yy_spec_ok); NP2 the Stand-on side special's multihit at 0.8 (Yuya, Highway Star, the split);
     NP3 a Stand-on move cancelled into itself starts its motion (and scripts) again, the footprint carrier too, never
     on a held frame, a drift or a loop; NP4 / NP9 the claim put back (0 / 1 -> 2) so Highway Star's chain and
     autocombo reports reach Yuya; NP7 no crawl, no angled forward smash; NP10 the autocombo's neutral special 6 frames
     sooner, its smash's values; NP11 the Stand-off up special from the ground goes on past a floor's end
Each check prints ok / FAIL; exit 1 on a failure.
"""
import csv
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rolloff_hold_test as rh  # noqa: E402
import fighter_param_vl as FV  # noqa: E402

f2i, i2f = rh.f2i, rh.i2f
FAILS = []
VAR = 0x0F000318          # VAR_24 (Stand on), VAR_25 (hidden), VAR_26 (claim)
SHARED = 0x0F000340       # SLOTn_SHARED_k = 0x0F000340 + 8n + k: slot n's VAR_24 + k seen by another object
POS, KIND = 0x0F000020, 0x0F0000A0
TEAM_OF = 0x0F000510      # TEAM_OF target t (tools/team_vars_cave.py): t 3 - 10 slots 1 - 8; their team, -1 none
POWER_MUL_5TH, REACTION_MUL = 0x0F0003FA, 0x0F0003FB   # power_mul: the object's own damage / knockback multipliers
SS_MH, SS_MH_RATE = (16.0, 38.0), 0.8     # 1219p: the Stand-on side special's multihit frames and their rate (both files)
UPB_LIVE = 0x0F000304     # 1219p: Highway Star's VAR_4, the Stand-on up special's hit live (tico.c yy_hi_live)
HURT26, SHIELD26 = 256, 512   # Highway Star's report in Yuya's VAR_26: his move hit a hurtbox / a shield (the autocombo)
STARTUP, TOTAL = 6, 16    # yy_toggle_startup() / yy_toggle_total() (placeholders; README)
AIR_WINDOW = 5            # yy_air_window(): the air dodge's frames 1 - 5 (the user)
ESC_FRAME = 0x11000002    # EscapeAir's own frame count (status int)
PROBE = 0x2000000B        # a flag Fall's vanilla loop answers (func_549: status 0xD8): shows the loop ran
VL_CSV = os.path.join(ROOT, 'reference', 'params', 'vl', 'Yuya_and_Highway_Star.csv')
VL = {}                   # (who, category, field) -> the vl word (u32): who 'y' Yuya, 'h' Highway Star (load_vl)
FWD, UP = math.hypot(40.0, 50.0) * 0.1, 1.0   # ASBR's STAND_MODE preset (40, 50, 10) x 0.1 x his scale 1: forward
                          # (phase 4 fix: the sideways 50 turned into distance in front: tico.c yy_flatten_depth), up


def near(a, b, eps=1e-3):
    """two positions (tuples) within eps"""
    return len(a) == len(b) and all(abs(x - y) <= eps for x, y in zip(a, b))
IDLE = 0x3D
TWINKLE = (0x3270016, 0x3270003, 0x3270015)     # Luma's native twinkle: free, attack (the magenta flare), warp


# the Stand-on map (fighters/yuya/yuya.c yy_standon_motion): base slot -> StandOn motion
STANDON = {0x50: 0x253, 0x56: 0x254, 0x58: 0x255, 0x5D: 0x256, 0x5F: 0x257, 0x65: 0x258, 0x69: 0x259, 0x6B: 0x25A,
           0x6C: 0x25B, 0x68: 0x25C, 0x221: 0x25D, 0x211: 0x25E, 0x235: 0x25F, 0x231: 0x260, 0x23D: 0x262,
           0x24D: 0x263, 0x249: 0x264,
           0x5C: 0x267, 0x63: 0x268, 0x64: 0x268, 0x6A: 0x269}   # borrowed moves (exe step yuya_motions3)
# Yuya's motion -> Highway Star's (yuya_motions.json "tico" with the exe's tables; tico.c yy_hs_motion): a sample of
# every kind (Luma's own name, a new Hs* motion, a StandOn attack, a special, the Stand-off up special's HsOff)
PAIRS = {0x0: 0x24, 0x253: 0x8, 0x254: 0xD, 0x255: 0x13, 0x256: 0x15, 0x257: 0x17, 0x258: 0x1C, 0x259: 0xF,
         0x25B: 0x12, 0x25C: 0xE, 0x25D: 0x8D, 0x25E: 0x8E, 0x25F: 0x8F, 0x260: 0x62, 0x261: 0x92, 0x262: 0x6A,
         0x263: 0x93, 0x264: 0x72, 0x23D: 0x91, 0x23E: 0x91, 0x265: 0x94, 0x266: 0x95,
         0x25A: 0x11, 0x267: 0x14, 0x268: 0x1A, 0x269: 0x16}    # borrowed moves (tools/yuya_borrow.py)
NO_PAIR = (0x51, 0x72, 0x5C)              # Attack12, Catch, AttackHi3 (Stand off: Yuya's own)


def check(what, good, detail=''):
    print('%s %s%s' % ('ok  ' if good else 'FAIL', what, (': ' + detail) if detail else ''))
    if not good:
        FAILS.append(what)


def names(cpath):
    src = open(cpath).read()
    fns, gls = [], []
    for m in re.finditer(r'^(?:(int|void|float)\s+(\w+)\s*\([^;{]*\)\s*\{|(int|float)\s+(\w+)\s*;)', src, re.M):
        if m.group(2):
            fns.append(m.group(2))
        else:
            gls.append(m.group(4))
    return fns, gls



def voice_calls(y):
    """(vc row 0x4A5 lines played, the voice ids stopped before the first of them) of y.calls: SoundModule 0x2710 / 0x2714"""
    import yuya_asbr_voice as V
    said, stopped = [], []
    for c in y.calls:
        if c[0] != 0x1E or len(c[1]) < 2:
            continue
        if c[1][0] == 0x2710 and (c[1][1] >> 16) == V.VC_ROW:
            said.append(c[1][1])
        elif c[1][0] == 0x2714 and not said:
            stopped.append(c[1][1])
    return said, stopped

def load_vl(path=None, edits=()):
    """VL from a fighter_param_vl_yuya.bin (custom slot 0's entries) or, by default, the repo's dump of the shipped one
    (reference/params/vl/Yuya_and_Highway_Star.csv: its Default column, generated from the file by
    tools/yuya_param_labels.py). Yuya's WorkModule: category 4 = m16, 5 - 8 = m12 - m15 entry 0; Highway Star's: category
    4 = m18 entry 0 (his param getter), 5 - 8 = his owner's (tico native 0x031E358C copies them). edits: (who, cat,
    field, value) overrides (a float, or an int for a u32 field)"""
    VL.clear()
    if path and not path.endswith('.csv'):
        vf = FV.load(path, 'yuya')
        for lp, tok, top, entry, f in vf.leaves():
            if tok.t not in (5, 6, 7):
                continue
            w = int.from_bytes(tok.raw, 'big')
            if top in (12, 13, 14, 15) and entry == 0:
                VL[('y', top - 7, f)] = VL[('h', top - 7, f)] = w
            elif top == 16:
                VL[('y', 4, f)] = w
            elif top == 18 and entry == 0:
                VL[('h', 4, f)] = w
    else:
        with open(path or VL_CSV, newline='', encoding='utf-8') as fh:
            for r in csv.DictReader(fh):
                m = re.match(r'm(\d+)(?:\[(\d+|\*)\])?\.?(\d+)?$', r['Path'])
                if not m or r['Type'] not in ('u32', 's32', 'f32') or m.group(2) not in (None, '0', '*'):
                    continue
                top, f = int(m.group(1)), int(m.group(3) or 0)
                v = r['Default']
                w = f2i(float(v)) if r['Type'] == 'f32' else int(float.fromhex(v) if v.startswith('0x') else float(v)) \
                    & 0xFFFFFFFF
                if top in (12, 13, 14, 15):
                    VL[('y', top - 7, f)] = VL[('h', top - 7, f)] = w
                elif top == 16 and m.group(3) is None:
                    VL[('y', 4, 0)] = w
                elif top == 18:
                    VL[('h', 4, f)] = w
    for who, cat, f, v in edits:
        w = f2i(float(v)) if isinstance(v, float) else int(v) & 0xFFFFFFFF
        for o in (('y', 'h') if cat > 4 else (who,)):
            VL[(o, cat, f)] = w


def vl_word(who, i):
    """the word a WorkModule read of ID i gets from the vl (categories 4 - 8), None for any other ID"""
    if not isinstance(i, int) or not 4 <= (i >> 24) & 0xF <= 8 or i >> 29 or i & 0xFF0000:
        return None
    return VL.get((who, (i >> 24) & 0xF, i & 0xFFFF), 0)


def hidden_list():
    """the statuses Highway Star hides in (fighters/yuya/yuya.c yy_hide_status), as the README lists them"""
    s = set(range(0x3F, 0x4D)) | set(range(0x4D, 0x69)) | set(range(0x83, 0x8A)) | {0xB1, 0xB2, 0x14C}
    s |= set(range(0xB4, 0xC8)) | {0xCD, 0xDA, 0xF6, 0xF7} | set(range(0xDF, 0xF1)) | set(range(0x100, 0x104))
    s |= {0x109} | set(range(0x110, 0x113)) | set(range(0x114, 0x14C))
    return s


class VM(rh.VM):
    def call(self, script, args=()):
        if script is self.hold:
            self.sim.requests.append(tuple(args))
            return None
        return rh.VM.call(self, script, args)


class Base:
    def __init__(self, path, cpath):
        fns, gls = names(cpath)
        self.vm = vm = VM(path)
        if len(fns) != len(vm.m.scripts):
            raise SystemExit('%s: %d functions in the source, %d scripts' % (cpath, len(fns), len(vm.m.scripts)))
        self.fn = {n: vm.m.scripts[i] for i, n in enumerate(fns)}
        self.name = {id(vm.m.scripts[i]): n for i, n in enumerate(fns)}
        self.gi = {n: i for i, n in enumerate(gls)}
        vm.sim, vm.game, vm.hold = self, self, None
        self.floats, self.calls, self.requests = {}, [], []

    def G(self, n):
        return self.vm.g.get(self.gi[n], 0)

    def gset(self, n, v):
        self.vm.g[self.gi[n]] = v

    def run(self, n, *args):
        self.vm.steps = 0
        return self.vm.call(self.fn[n], args)

    def var(self, k):
        return self.floats.get(VAR + k, 0.0)


class Yuya(Base):
    def __init__(self, path, cpath):
        Base.__init__(self, path, cpath)
        self.vm.hold = self.fn['func_16']
        self.luma, self.made, self.pressed, self.status = False, 0, set(), 0
        self.held = set()                                       # ControlModule(0x2712): held
        self.ints, self.flags = {}, set()
        self.ledge, self.trans = False, set()
        self.motion, self.mframe, self.mrate = 0, 0.0, None
        self.fx, self.fx_next, self.fx_last, self.fxpos = {}, 1, 0, {}  # his effects by handle (the scent mark)
        self.fxop, self.fxsize = {}, {}                         # each record's request op (0x3 world / 0x272C bone)

    def sys(self, sid, a):
        self.calls.append((sid, tuple(a)))
        op = a[0] if a else None
        if sid == 0x1C and op in (0x3, 0x272C, 0x2730, 0x30, 0x1A, 0x6, 0x8, 0x17):  # EffectModule by handle
            if op in (0x3, 0x272C, 0x2730):                   # a request: a record (0x3 in the world: its place)
                self.fx_last, self.fx_next = self.fx_next, self.fx_next + 1
                self.fx[self.fx_last] = a[1]
                self.fxop[self.fx_last] = op
                if op == 0x3:
                    self.fxpos[self.fx_last] = tuple(i2f(w) for w in a[2:5])
                    self.fxsize[self.fx_last] = i2f(a[8])
                return 1
            if op == 0x30:
                return self.fx_last
            if op == 0x1A:
                return int(a[1] in self.fx)
            if op == 0x17:
                if a[1] in self.fx:
                    self.fxpos[a[1]] = tuple(i2f(w) for w in a[2:5])
                return 0
            self.fx.pop(a[1], None)
            return 0
        if sid == 0x17 and op == 0 and vl_word('y', a[1]) is not None:   # WorkModuleF(0, a vl param)
            return vl_word('y', a[1])
        if sid == 0x17:                                       # WorkModuleF(0, var)
            return f2i(self.floats.get(a[1], 0.0)) if op == 0 else f2i(0.0)
        if sid == 0x16 and op == 0:                           # WorkModule(0, value, var): a float var set
            self.floats[a[2]] = i2f(a[1])
            return 0
        if sid == 0x16 and op == 0x6 and vl_word('y', a[1]) is not None:  # WorkModule(6, a vl param)
            return vl_word('y', a[1])
        if sid == 0x16 and op == 0x6:                         # WorkModule(6, var): an int
            return self.ints.get(a[1], 0)
        if sid == 0x16 and op == 0x7:                         # WorkModule(7, value, var): an int set
            self.ints[a[2]] = a[1]
            return 0
        if sid == 0x16 and op == 0x9:                         # WorkModule(9, var): an int + 1
            self.ints[a[1]] = self.ints.get(a[1], 0) + 1
            return 0
        if sid == 0x16 and op == 0x10:                        # WorkModule(0x10, flag)
            return int(a[1] in self.flags)
        if sid == 0x16 and op == 0x15:                        # WorkModule(0x15, transition): on?
            return int(self.trans is True or a[1] in self.trans)
        if sid == 0x1A and op in (0x2724, 0x2725):            # GroundModule: a ledge to catch (func_56)
            return int(self.ledge)
        if sid == 0x20:                                       # ArticleModule
            if op == 0x2717 and a[1] == 0:
                return int(self.luma)
            if op == 0x2710 and a[1] == 0:
                self.luma, self.made = True, self.made + 1
            return 0
        if sid == 0xE and op == 0x2710:                       # ControlModule: pressed
            return int(a[1] in self.pressed)
        if sid == 0xE and op == 0x2712:                       # ControlModule: held
            return int(a[1] in self.held)
        if sid == 0x15:                                       # PostureModuleF: facing
            return f2i(1.0)
        if sid == 0x12 and op in (0x1, 0x26):                 # MotionModule(1 / 0x26, kind, frame, rate): change
            self.motion = a[1]
            if len(a) > 2:
                self.mframe = i2f(a[2])
            if len(a) > 3:
                self.mrate = i2f(a[3])
            return 0
        if sid == 0x12 and op == 0x2713:                      # MotionModule(0x2713, frame): set the frame
            self.mframe = i2f(a[1])
            return 0
        if sid == 0x12 and op == 0x4:                         # MotionModule(4, rate)
            self.mrate = i2f(a[1])
            return 0
        if sid == 0x12 and op == 0x7:                         # MotionModule(7): the kind playing
            return self.motion
        if sid == 0x13 and op == 0x1:                         # MotionModuleF(1): the frame
            return f2i(self.mframe)
        return 0

    def count(self, sid, args):
        return sum(1 for c in self.calls if c[0] == sid and c[1][:len(args)] == args)

    def shift(self, s):
        """a status change: the hook as func_80 runs it (global4 the new status)"""
        self.gset('global5', self.G('global4'))
        self.gset('global4', s)
        self.status = s
        self.run('func_80')


class Luma(Base):
    def __init__(self, path, cpath):
        Base.__init__(self, path, cpath)
        self.reg, self.vis, self.pos, self.lr = {}, None, (100.0, 50.0, 0.0), 1.0
        self.motion, self.ended, self.slots, self.pre = None, False, {}, None
        self.mframe, self.rate, self.sets = 0.0, None, []
        self.fx, self.fx_next, self.fx_last = {}, 1, 0     # live effects {handle: id}, the last request's handle
        self.fxpos = {}                 # a world request's place {handle: (x, y, z)}, moved by op 0x17
        self.fxborn, self.t = {}, 0     # a request's frame (self.t: frames run): the prints end with their animation
        self.scale = 1.0
        self.playing = set()            # sounds SoundModule(0x271E, id) reads as playing; 0x2714 stops them
        self.teams = {}                 # slot -> its team (TEAM_OF); unset: the slot number (free-for-all: all differ)

    def slot(self, s, kind=0x4A, x=0.0, y=0.0, z=0.0, lr=1.0, status=0, on=0.0, hide=0.0, claim=0.0, motion=0x0,
             frame=0.0, scale=None, mode=0.0):
        self.floats[POS + 4 * s], self.floats[POS + 4 * s + 1] = x, y
        self.floats[POS + 4 * s + 2], self.floats[POS + 4 * s + 3] = z, lr
        self.floats[KIND + 8 * (s + 3) + 5] = float(kind)
        self.floats[KIND + 8 * (s + 3) + 2] = float(status)
        for k, v in enumerate((on, hide, claim, float(motion), frame)):
            self.floats[SHARED + 8 * s + k] = v
        if scale is not None:
            self.floats[SHARED + 8 * s + 5] = scale
        self.floats[SHARED + 8 * s + 7] = mode

    def shared(self, s, k):
        return self.floats.get(SHARED + 8 * s + k, 0.0)

    def sys(self, sid, a):
        if sid == 0xA and a and a[0] == 0:                    # MathF(0, x): sqrt
            self.calls.append((sid, tuple(a)))
            return f2i(math.sqrt(max(i2f(a[1]), 0.0)))
        self.calls.append((sid, tuple(a)))
        op = a[0] if a else None
        if sid == 0x1E and op == 0x2710:                      # SoundModule: play (a one-shot: playing until stopped)
            self.playing.add(a[1])
            return 0
        if sid == 0x1E and op == 0x271E:                      # SoundModule: is it playing
            return int(a[1] in self.playing)
        if sid == 0x1E and op == 0x2714:                      # ... stop
            self.playing.discard(a[1])
            return 0
        if sid == 0x1C:                                       # EffectModule: the effect system's records
            if op in (0x3, 0x2710, 0x2711, 0x2712, 0x2717, 0x272C, 0x2730):   # a request: a new record, its handle
                self.fx_last, self.fx_next = self.fx_next, self.fx_next + 1
                self.fx[self.fx_last] = a[1]
                self.fxborn[self.fx_last] = self.t
                if op == 0x3:                                 # a world request: its place; returns the handle
                    self.fxpos[self.fx_last] = tuple(i2f(w) for w in a[2:5])
                    return self.fx_last
            elif op == 0x17:                                  # (handle, x, y, z): a world place (vt +0x11C)
                if a[1] in self.fx:
                    self.fxpos[a[1]] = tuple(i2f(w) for w in a[2:5])
            elif op == 0x30:                                  # the last request's handle (vt +0x2FC: +0x14)
                return self.fx_last
            elif op == 0x1A:                                  # is_exist(handle) (0x0334C78C)
                life = FOOT_LIFE.get(self.fx.get(a[1]))       # a print: gone when its model's animation ends
                if life is not None and self.t - self.fxborn.get(a[1], 0) >= life:
                    self.fx.pop(a[1], None)
                return int(a[1] in self.fx)
            elif op in (0x6, 0x8):                            # kill by handle
                self.fx.pop(a[1], None)
            elif op == 0x2723 and a[2]:                       # end every effect of this id at once (a fade: kept)
                self.fx = {h: i for h, i in self.fx.items() if i != a[1]}
            return 0
        if sid == 0x3 and op == 1:                            # sv_set_mem(1, kind, status, fn)
            self.reg[(a[1], a[2])] = a[3]
            return 0
        if sid == 0x17 and op == 0 and TEAM_OF + 3 <= a[1] <= TEAM_OF + 10:   # TEAM_OF slot n (team_vars_cave.py)
            n = a[1] - TEAM_OF - 3
            return f2i(float(self.teams.get(n, n)))
        if sid in (0x16, 0x17) and op in (0, 0x6) and len(a) == 2 and vl_word('h', a[1]) is not None:  # a vl param
            return vl_word('h', a[1])
        if sid == 0x17:
            return f2i(self.floats.get(a[1], 0.0)) if op == 0 else f2i(0.0)
        if sid == 0x16 and op == 0:
            self.floats[a[2]] = i2f(a[1])
            return 0
        if sid == 0x15:                                       # PostureModuleF: 0 facing, 1 / 2 / 3 x, y, z, 7 scale
            return f2i(self.lr if op == 0 else self.pos[op - 1] if op in (1, 2, 3) else self.scale if op == 7 else 0.0)
        if sid == 0x14:                                       # PostureModule
            if op == 0x2713:                                  # the scale
                self.scale = i2f(a[1])
            elif op == 0x2714:
                self.pos = (i2f(a[1]), i2f(a[2]), i2f(a[3]))
            elif op == 0x1:                                   # turn round (0x2: the rotation it goes with)
                self.lr = -self.lr
            return 0
        if sid == 0x39 and op == 0x2710:                      # VisibilityModule(0x2710, on)
            self.vis = a[1]
            return 0
        if sid == 0x13 and op == 0x1:                         # MotionModuleF(1): the frame
            return f2i(self.mframe)
        if sid == 0x12:                                       # MotionModule
            if op == 0x1:
                self.motion, self.ended = a[1], False
                self.mframe, self.rate = i2f(a[2]), i2f(a[3])
            elif op == 0x2713:                                # set the frame
                self.mframe = i2f(a[1])
                self.sets.append(self.mframe)
            elif op == 0x4:                                   # set the rate
                self.rate = i2f(a[1])
            elif op == 0x7:
                return self.motion if self.motion is not None else 0xFFFFFFFF
            elif op == 0x2712:
                return int(self.ended)
            return 0
        if sid == 0x18 and op == 0x5:                         # StatusModule(5, situation, kinetic, GC, ...)
            self.pre = tuple(a)
        return 0

    def frame(self):
        """func_13's per-frame call of global14"""
        self.t += 1
        self.calls = []
        self.vm.steps = 0
        tgt = self.vm.at.get(self.G('global14'))
        if tgt is None:
            raise SystemExit('global14 is not a function')
        self.vm.call(tgt)

    def count(self, sid, args):
        return sum(1 for c in self.calls if c[0] == sid and c[1][:len(args)] == args)

    def clear_effects(self):
        """the game's clear-all (0x02FB3498: match start / end, Training's Reset): every effect killed (the manager's
        kill-all 0x032EE7F8: each live record -> 0x0334D568, its handle word zeroed by 0x0334CDB4)"""
        self.fx = {}


# The values moved from MSC constants into fighter_param_vl_yuya.bin (README "Editing Yuya / Highway Star's params"):
# the function, whose script ('y' yuya.c, 'h' tico.c), the vl word it reads ((who, category, field)), the old constant
# (README "Stand-on tuning": the Stand-on up special's travel 33 - 139.297 -> 40 - 110 in the file, fields 6 / 8; its
# charge 60 -> 40 an MSC constant, yy_hi_on_charge_max, the Stand-off one still field 17: VL_TUNED)
VL_MOVED = [
    ('yy_toggle_startup', 'y', ('y', 8, 5), 6), ('yy_toggle_total', 'y', ('y', 8, 11), 16),
    ('yy_s_charge_max', 'y', ('y', 8, 17), 60),
    ('yy_fn_charge_max', 'y', ('y', 8, 17), 60), ('yy_fs_charge_max', 'y', ('y', 8, 17), 60),
    ('yy_hi_dist_min', 'y', ('y', 8, 6), 40.0), ('yy_hi_dist_max', 'y', ('y', 8, 8), 110.0),
    ('yy_hio_dist_min', 'y', ('y', 8, 9), 23.5), ('yy_fs_dmin', 'y', ('y', 8, 10), 13.0),
    ('yy_fs_dmax', 'y', ('y', 8, 12), 69.6), ('yy_dr_absorb', 'y', ('y', 8, 13), 0.2),
    ('yy_dr_recover', 'y', ('y', 8, 14), 0.2), ('yy_gr_recover_cmn', 'y', ('y', 8, 15), 1.0),
    ('yy_gr_delay', 'y', ('y', 8, 16), 180), ('yy_dr_every', 'y', ('y', 5, 15), 20),
    ('yy_tv_dmin', 'h', ('y', 8, 6), 40.0), ('yy_tv_dmax', 'h', ('y', 8, 8), 110.0),
    ('yy_flatten_depth', 'h', ('h', 4, 47), 1), ('yy_shake_amp', 'h', ('h', 4, 44), 0.3),
    ('yy_n_travel', 'h', ('h', 4, 52), 90.0), ('yy_tv_speed_l', 'h', ('h', 4, 35), 1.5),
    ('yy_tv_speed_h', 'h', ('h', 4, 37), 3.0), ('yy_tv_box_front', 'h', ('h', 4, 41), 15.0),
    ('yy_tv_box_back', 'h', ('h', 4, 42), 9.0), ('yy_tv_box_high', 'h', ('h', 4, 43), 23.0),
    ('yy_fn_dist', 'h', ('h', 4, 45), 40.0), ('yy_fd_speed', 'h', ('h', 4, 46), 1.5),
    ('yy_fd_turn', 'h', ('h', 4, 48), 0.2), ('yy_fd_life', 'h', ('h', 4, 38), 0),
    ('yy_fd_leap_x', 'h', ('h', 4, 49), 15.0), ('yy_fd_leap_speed', 'h', ('h', 4, 50), 1.25),
    ('yy_fd_leap_max', 'h', ('h', 4, 39), 14), ('yy_fd_reach', 'h', ('h', 4, 53), 5.0),
    ('yy_fd_guard', 'h', ('h', 4, 51), 0), ('yy_fd_trail', 'h', ('h', 4, 40), 6),
]
VL_U32 = {('y', 8, 5), ('y', 8, 11), ('y', 5, 15), ('h', 4, 38), ('h', 4, 39), ('h', 4, 40), ('h', 4, 47), ('h', 4, 51)}
# tico.c's STAND_MODE offsets and travel speeds, read through yy_vl(field) (yy_live / yy_trav_out): field -> old constant
VL_INLINE = {0: 40.0, 1: 10.0, 2: 50.0, 3: 50.0, 4: -10.0, 11: 30.0, 12: 80.0, 19: 10.0, 20: 50.0, 21: 50.0, 26: -40.0,
             27: 50.0, 30: 50.0, 36: 20.0, 54: 30.0, 13: 25.0, 14: 15.0, 15: 70.0, 16: 40.0, 17: 10.0, 18: 5.0, 31: 30.0,
             32: 5.0, 33: 10.0, 34: 12.0}


def ftype(cpath, n):
    m = re.search(r'^(int|float) %s\(' % n, open(cpath).read(), re.M)
    return m.group(1)


def vl_variant(src, edits):
    """VL from a temporary copy of the vl file with edits [(who, category, field, value)] applied (fighter_param_vl.py's
    own writer; the CSV default: the same edits over its values)"""
    if not src or src.endswith('.csv'):
        load_vl(src, edits)
        return
    import tempfile
    vf = FV.load(src, 'yuya')
    for who, cat, f, v in edits:
        for lp, tok, top, entry, fi in vf.leaves():
            if fi == f and (who == 'h' and cat == 4 and top == 18 and entry == 0 or
                            cat in (5, 6, 7, 8) and top == cat + 7):
                tok.set(v)
    d = tempfile.mkdtemp()
    out = os.path.join(d, 'fighter_param_vl_yuya.bin')
    with open(out, 'wb') as fh:
        fh.write(vf.build())
    load_vl(out)


def vl_checks(ypath, yc, tpath, tc, src, base=None):
    """X: the values read from fighter_param_vl_yuya.bin (README "Editing Yuya / Highway Star's params")"""
    def yuya_of(path, cpath):
        return spec_yuya(path, cpath, on=0.0)

    def hs_of(path, cpath, **k):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, **dict(dict(x=10.0, y=20.0, on=1.0, claim=2.0, scale=1.0), **k))
        return L
    y, L = yuya_of(ypath, yc), hs_of(tpath, tc)
    bad, words = [], []
    for n, who, key, old in VL_MOVED:
        sim, cp = (y, yc) if who == 'y' else (L, tc)
        r = sim.run(n)
        fl = ftype(cp, n) == 'float'
        want = f2i(old) if fl else old
        if r != want:
            bad.append((n, i2f(r) if fl else r, old))
        if VL[key] != (old if key in VL_U32 else f2i(float(old))):
            words.append((key, VL[key], old))
    check('X every value moved into the vl reads back as its old constant, bit for bit (%d functions: %s)' % (
        len(VL_MOVED), ', '.join(n for n, _w, _k, _o in VL_MOVED)), not bad, str(bad))
    check('X the vl file holds each old constant (%d words; Yuya\'s categories 5 / 8 = groups 13 / 16, Highway Star\'s 4 = '
          'group 17)' % len(VL_MOVED), not words, str(words))
    # README "Stand-on tuning": the up special's charge: Stand on the constant 40, Stand off vl field 17 (60); the
    # Stand-off longest travel the constant 139.297 (yuya.c yy_hio_dist_max, tico.c yy_tvo_dmax: field 8's old value)
    y.gset('yy_hi_off', 0)
    a = (y.run('yy_hi_charge_max'), i2f(y.run('yy_hi_dmax')), i2f(y.run('yy_hi_dmin')))
    y.gset('yy_hi_off', 1)
    b = (y.run('yy_hi_charge_max'), i2f(y.run('yy_hi_dmax')), i2f(y.run('yy_hi_dmin')))
    y.gset('yy_hi_off', 0)
    check('X up special: Stand on charge 40 frames (constant) over 40 - 110 (fields 6 / 8), Stand off 60 (field 17) '
          'over 23.5 - 139.297 (field 9, the constant yy_hio_dist_max)',
          a == (HI_CHARGE, HI_MAX, HI_MIN) and b[0] == HIO_CHARGE and abs(b[1] - HIO_MAX) < 1e-3
          and abs(b[2] - 23.5) < 1e-4 and i2f(L.run('yy_tvo_dmax')) == i2f(f2i(HIO_MAX)), str((a, b)))
    bad = [(f, i2f(L.run('yy_vl', f)), old) for f, old in sorted(VL_INLINE.items()) if L.run('yy_vl', f) != f2i(old)]
    check('X Highway Star\'s STAND_MODE offsets and travel speeds (yy_vl, group 17 fields %s) read back as the old '
          'constants' % sorted(VL_INLINE), not bad, str(bad))
    if base:
        # the same answers as the previous build's constants, over every Stand-on motion's frames
        L0 = hs_of(base[1], base[3])
        bad = []
        for ym in (0x0, 0x253, 0x254, 0x255, 0x256, 0x257, 0x258, 0x259, 0x25D, 0x25E, 0x25F, 0x260, 0x261, 0x262,
                   0x263, 0x264, 0x50):
            for k in range(0, 280):
                yf = k * 0.25
                for c in (0, 1, 2):
                    a, b = L.run('yy_live', ym, f2i(yf), c), L0.run('yy_live', ym, f2i(yf), c)
                    if a != b:
                        bad.append(('live', hex(ym), yf, c))
                for q in (0.0, 0.5, 1.0):
                    a = L.run('yy_place_fwd', f2i(ym + q), f2i(yf))
                    if a != L0.run('yy_place_fwd', f2i(ym + q), f2i(yf)):
                        bad.append(('place', hex(ym), q, yf))
        check('X Highway Star\'s place (yy_live, yy_place_fwd: every Stand-on motion, frames 0 - 70 by 0.25, charge 0 / '
              '0.5 / 1) the same as the previous build\'s, bit for bit', not bad, str(bad[:5]))
        bad = [l for l in [x * 0.5 for x in range(0, 320)]
               if L.run('yy_tv_speed_of', f2i(l)) != L0.run('yy_tv_speed_of', f2i(l))]
        check('X the Stand-on up special\'s travel speed (yy_tv_speed_of, distances 0 - 160) the same as the previous '
              'build\'s from the same file (its speeds: group 17 fields 35 / 37)', not bad, str(bad[:5]))
        bad = [l for l in [x * 0.5 for x in range(0, 320)]
               if abs(i2f(L.run('yy_tvo_speed_of', f2i(l))) - (1.0 + min(max((l - HIO_MIN) / (HIO_MAX - HIO_MIN), 0.0),
                                                                              1.0))) > 1e-4]
        check('X the Stand-off up special\'s travel speed (yy_tvo_speed_of, distances 0 - 160): 1 at %g - 2 at %g (bug '
              '1216 G2; the previous build 0.5 - 1.5)' % (HIO_MIN, HIO_MAX), not bad, str(bad[:5]))

    # changing one value in a copy of the file changes the move
    def place(pos_of):
        Lx = hs_of(tpath, tc, motion=0x258, frame=12.0)
        Lx.frame()
        return pos_of(Lx)
    fx0 = place(lambda Lx: Lx.pos[0] - 10.0)
    vl_variant(src, [('h', 4, 12, 100.0)])
    fx1 = place(lambda Lx: Lx.pos[0] - 10.0)
    load_vl(src)
    check('X a copy with Highway Star\'s down smash forward offset (group 17 field 12) 80 -> 100: he stands 9.434 -> '
          '11.180 in front of Yuya (hypot(forward, sideways 50) x 0.1) on its frame 12',
          abs(fx0 - math.hypot(80, 50) * 0.1) < 1e-3 and abs(fx1 - math.hypot(100, 50) * 0.1) < 1e-3, str((fx0, fx1)))

    def runner_steps():
        Lx = LumaSp(tpath, tc)
        Lx.run('func_43')
        Lx.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x249, frame=2.0, scale=1.0, mode=12.0)
        s2 = 2
        Lx.floats[POS + 4 * s2], Lx.floats[POS + 4 * s2 + 1], Lx.floats[POS + 4 * s2 + 3] = 80.0, 0.0, 1.0
        Lx.floats[KIND + 8 * (s2 + 3) + 5] = 3.0
        xs = []
        for _ in range(6):
            Lx.frame()
            xs.append(Lx.pos[0])
        return [round(xs[i + 1] - xs[i], 4) for i in range(2, 5)]
    st0 = runner_steps()
    vl_variant(src, [('h', 4, 46, 3.0)])
    st1 = runner_steps()
    load_vl(src)
    check('X a copy with the down special runner\'s speed (group 17 field 46) 1.5 -> 3: it runs 3 units a frame',
          st0 == [1.5] * 3 and st1 == [3.0] * 3, str((st0, st1)))

    def drained(frames):
        yx = spec_yuya(ypath, yc, on=0.0)
        yx.own = 10.0
        s2 = 2
        yx.floats[POS + 4 * s2 + 3] = 1.0
        yx.floats[POS + 4 * s2], yx.floats[POS + 4 * s2 + 1] = 30.0, 0.0
        yx.floats[SLOTIN + 0x20 * (s2 + 3) + 0x17] = 50.0
        yx.floats[VAR + 7], yx.floats[VAR + 6] = 13.0, float(s2)
        for _ in range(frames):
            yx.calls = []
            yx.run('func_82')
        return yx, yx.floats[SLOTIN + 0x20 * (s2 + 3) + 0x17] - 50.0
    _y, d0 = drained(DR_EVERY)
    vl_variant(src, [('y', 8, 13, 0.4)])
    _y, d1 = drained(DR_EVERY)
    load_vl(src)
    check('X a copy with the drain\'s amount (AbsorbLifeDamage, group 16 field 13) 0.2 -> 0.4: a tick deals 0.8 -> 1.6 %',
          abs(d0 - 0.8) < 1e-4 and abs(d1 - 1.6) < 1e-4, str((d0, d1)))

    def gray_back():
        yx, _d = drained(3 * DR_EVERY)
        yx.floats[VAR + 7], yx.floats[VAR + 6] = 0.0, 0.0
        for f in range(400):
            yx.calls = []
            yx.run('func_82')
            if yx.own < 10.0 - 1e-6:
                return f
        return None
    g0 = gray_back()
    vl_variant(src, [('y', 8, 16, 60.0)])
    g1 = gray_back()
    load_vl(src)
    check('X a copy with the gray health\'s delay (group 16 field 16) 180 -> 60: it starts coming back 60 frames after '
          'the last tick', g0 == 180 and g1 == 60, str((g0, g1)))

    def carrier():
        Lx = hs_of(tpath, tc, on=0.0, motion=0x21D, frame=44.0)     # its last hit: all of the charge's way (G5)
        Lx.floats[SHARED + 8 + 3] = 0x21D + 0.5
        Lx.frame()
        return round(Lx.pos[0] - 10.0, 4)
    c0 = carrier()
    vl_variant(src, [('h', 4, 45, 80.0)])
    c1 = carrier()
    load_vl(src)
    check('X a copy with the neutral\'s charge distance (group 17 field 45) 40 -> 80: half a charge puts its kick %g + 20 '
          '-> %g + 40 ahead (on its last hit; report 2026-12-18: %g uncharged)' % (FN_LEN, FN_LEN, FN_LEN),
          c0 == FN_LEN + 20.0 and c1 == FN_LEN + 40.0, str((c0, c1)))


def status_names():
    p = os.path.join(ROOT, 'reference', 'msc-note-sheet', 'Actions_Fighters.csv')
    out = {}
    for r in list(csv.reader(open(p)))[1:]:
        try:
            out[int(r[0], 16)] = (r[1] or r[2]).strip() or '?'
        except ValueError:
            pass
    return out


def yuya_checks(path, cpath):
    # A: the Luma made at match start, whichever runs first, and only once
    for order in (('hook', 'init'), ('init', 'hook')):
        y = Yuya(path, cpath)
        y.gset('global1', 0x4A)
        for step in order:
            if step == 'hook':
                y.shift(0x14F)
            else:
                y.gset('global4', 0x14F)
                y.run('func_2161')
        check('A Entry (%s first): one Luma made, claim 1' % order[0], y.made == 1 and y.var(2) == 1.0,
              'made %d, claim %s' % (y.made, y.var(2)))
    y = Yuya(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    for s in (0x0, 0x1B, 0x45, 0x0):
        y.shift(s)
    check('A no second Luma while he has one', y.made == 1, 'made %d' % y.made)
    y.gset('global1', 0x27)
    y.luma = False
    y.gset('global4', 0x14F)
    y.run('func_2161')
    check('A Rosalina (0x27) Entry still makes hers', y.made == 2)

    # B: the toggle
    def toggle(y, guard=0x1B, air=False, press=True):
        y.gset('global18', 2 if air else 0)
        y.shift(guard)
        y.requests = []
        y.pressed = {1} if press else {3}
        y.run('func_400' if guard == 0x1B else 'func_406')
        y.pressed = set()
        return list(y.requests)

    for guard in (0x1B, 0x1C):
        y = Yuya(path, cpath)
        y.gset('global1', 0x4A)
        y.shift(0x14F)
        y.shift(0)
        r = toggle(y, guard)
        check('B %s + special on the ground asks GuardOff' % ('GuardOn' if guard == 0x1B else 'Guard'),
              r == [(0x1D, 1)], str(r))
        y.shift(0x1D)
        flips, reqs, fr = [], [], 0
        for fr in range(1, 40):
            y.requests = []
            before = y.var(0)
            y.run('func_410')
            if y.var(0) != before:
                flips.append(fr)
            if y.requests:
                reqs.append((fr, y.requests[:]))
                break
        check('B the Stand switches on GuardOff frame %d (on)' % (STARTUP - 1), flips == [STARTUP - 1] and y.var(0) == 1.0,
              'flips %s, stand %s' % (flips, y.var(0)))
        check('B Wait asked after the end lag (frame %d), nothing before' % (TOTAL - 1),
              reqs == [(TOTAL - 1, [(0, 0)])], str(reqs))
    # B: off again; in the air; no press
    y.shift(0)
    toggle(y)
    y.shift(0x1D)
    for _ in range(TOTAL):
        y.run('func_410')
    check('B a second toggle turns the Stand off', y.var(0) == 0.0, str(y.var(0)))
    y.shift(0)
    check('B no toggle in the air', (0x1D, 1) not in toggle(y, air=True))
    check('B no toggle without the special press', (0x1D, 1) not in toggle(y, press=False))
    y.gset('global18', 0)
    y.shift(0x1D)                                            # a plain GuardOff: the vanilla loop
    check('B a plain GuardOff is not held', y.run('yy_toggle_step') == 0)
    # SE (README "ASBR sound effects"): the flip plays S_std_appear (0x4A40028) to on, S_std_disappear (0x4A4002A) to
    # off, once, on the flip's frame
    se, vc = [], []
    y = Yuya(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    for _ in range(2):
        y.shift(0)
        toggle(y)
        y.shift(0x1D)
        for fr in range(1, TOTAL):
            y.calls = []
            before = y.var(0)
            y.run('func_410')
            n_on, n_off = y.count(0x1E, (0x2710, 0x4A40028)), y.count(0x1E, (0x2710, 0x4A4002A))
            if n_on or n_off or y.var(0) != before:
                se.append((fr, y.var(0), n_on, n_off))
            said, stopped = voice_calls(y)
            if said or stopped:
                vc.append((fr, y.var(0), said, sorted(stopped)))
    import yuya_asbr_voice as V
    check('VC the ground toggle: Yuya\'s line once on the flip (frame %d; on: styleOn_01 0x4A50064, off: styleOff_01 '
          '0x4A50065), every voice id of his stopped before it (yy_vc_stop: %d, yuya_asbr_voice.py\'s list)' % (
              STARTUP - 1, len(V.STOPS)),
          vc == [(STARTUP - 1, 1.0, [0x4A50064], V.STOPS), (STARTUP - 1, 0.0, [0x4A50065], V.STOPS)],
          str([(f, st, [hex(x) for x in sd], len(sp)) for f, st, sd, sp in vc]))
    check('SE the ground toggle: S_std_appear once on the flip to on, S_std_disappear once on the flip to off (GuardOff '
          'frame %d), no other sound' % (STARTUP - 1), se == [(STARTUP - 1, 1.0, 1, 0), (STARTUP - 1, 0.0, 0, 1)],
          str(se))

    # C: a hit cuts the toggle short
    for hit_at, want in ((STARTUP - 2, 0.0), (STARTUP + 1, 1.0)):
        y = Yuya(path, cpath)
        y.gset('global1', 0x4A)
        y.shift(0x14F)
        toggle(y)
        y.shift(0x1D)
        for _ in range(hit_at):
            y.run('func_410')
        y.shift(0x45)
        y.shift(0)
        y.shift(0x1D)
        check('C hit on GuardOff frame %d: Stand %s, the toggle over' % (hit_at, 'on' if want else 'off'),
              y.var(0) == want and y.run('yy_toggle_step') == 0, 'stand %s' % y.var(0))

    # D: the hide statuses
    hid, nm = hidden_list(), status_names()
    y = Yuya(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    wrong = []
    for s in range(0, 0x157):
        if s in (0xB1,):
            continue
        y.floats[VAR] = 1.0
        y.shift(s)
        if (y.var(1) == 1.0) != (s in hid) or y.var(0) != 1.0:
            wrong.append('0x%X %s' % (s, nm.get(s, '?')))
    check('D hidden in exactly the listed statuses (%d), the Stand flag kept' % len(hid), not wrong, ', '.join(wrong[:8]))
    for s in (0x45, 0x46, 0x47, 0x3F, 0x5D, 0x41):
        check('D 0x%X %s hides' % (s, nm.get(s, '?')), s in hid)
    for s in (0x1E, 0x7D, 0x14F, 0x150, 0x152):
        check('D 0x%X %s does not' % (s, nm.get(s, '?')), s not in hid)
    for stand in (1.0, 0.0):
        y.floats[VAR] = stand
        y.shift(0)
        seen = []
        for s in (0x45, 0x46, 0x4C, 0x50, 0x54, 0x0):
            y.shift(s)
            seen.append(y.var(0) > 0.5 and y.var(1) < 0.5)
        check('D Stand %s at the hit: hidden through flinch / tumble / down, %s after' % (
              'on' if stand else 'off', 'back' if stand else 'still off'),
              seen == [False] * 5 + [bool(stand)], str(seen))
    y.floats[VAR] = 1.0
    y.shift(0)
    for s in (0x3F, 0x40, 0x44, 0x0):
        y.shift(s)
    check('D grabbed and thrown, then back with the Stand on', y.var(0) == 1.0 and y.var(1) == 0.0)

    # E: KO
    y = Yuya(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    y.floats[VAR] = 1.0
    y.shift(0x47)
    y.luma = False                                         # the game removes it with him (or not: the check below)
    made = y.made
    y.shift(0xB1)
    a = (y.var(0), y.var(1), y.made - made)
    y.shift(0x14C)
    b = (y.var(1), y.made - made)
    y.shift(0xB2)
    c = (y.var(1), y.made - made, y.var(2))
    y.shift(0)
    d = (y.var(0), y.var(1), y.made - made)
    check('E Dead: Stand off, hidden, no Luma made', a == (0.0, 1.0, 0), str(a))
    check('E waiting: hidden, no Luma made', b == (1.0, 0), str(b))
    check('E Rebirth: hidden, his Luma made, claim 1', c == (1.0, 1, 1.0), str(c))
    check('E back: Stand off (no carry-over), shown state off, one Luma', d == (0.0, 0.0, 1), str(d))
    y = Yuya(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    y.shift(0xB1)
    y.shift(0xB2)
    check('E a Luma that outlived the KO is kept (none made)', y.made == 1)


def air_checks(path, cpath):
    def yuya(stand=0.0):
        y = Yuya(path, cpath)
        y.gset('global1', 0x4A)
        y.shift(0x14F)
        y.shift(0xE)
        y.floats[VAR] = stand
        return y

    def dodge(y, press_on=None, frames=8):
        """the air dodge from its first frame: frame 1 its main (which runs its loop once, as callFunc3 does here),
        then per frame func_379 (global16, func_11's per-frame call) and the loop; special pressed on press_on.
        Returns (the frame a status was asked, the requests, the dodge's frame count then)"""
        y.gset('global18', 2)
        y.shift(0x22)
        y.ints = {}
        for fr in range(1, frames + 1):
            y.requests, y.calls = [], []
            y.pressed = {1} if fr == press_on else set()
            if fr == 1:
                y.run('func_375')
            else:
                y.vm.steps = 0
                y.vm.call(y.vm.at[y.G('global16')])
                y.run('func_377')
            y.pressed = set()
            if y.requests:
                return fr, list(y.requests), y.ints.get(ESC_FRAME)
        return None, [], y.ints.get(ESC_FRAME)

    # the window: frames 1 - 5 only, and the count is the dodge's frame number
    got = {}
    for fr in range(1, 9):
        y = yuya()
        at, req, n = dodge(y, fr)
        got[fr] = (at, req, n, y.G('yy_tog_t'), y.G('yy_tog_air'), y.count(0x2D, (0x2710, 0)))
    ok = [fr for fr in range(1, 9) if got[fr][:2] == (fr, [(0xE, 0)]) and got[fr][2] == fr and got[fr][3:5] == (1, 1)]
    check('K special on air dodge frames 1 - %d cancels it into Fall (the switch), the count = the frame' % AIR_WINDOW,
          ok == list(range(1, AIR_WINDOW + 1)), str({k: v[:3] for k, v in got.items()}))
    check('K ... and ends its intangibility (HitModule(0x2710, 0)) there',
          all(got[fr][5] == 1 for fr in range(1, AIR_WINDOW + 1)), str([got[fr][5] for fr in range(1, 9)]))
    late = [fr for fr in range(AIR_WINDOW + 1, 9) if got[fr][1] or got[fr][3] or got[fr][4]]
    check('K special on frames %d - 8: no switch (the air dodge goes on)' % (AIR_WINDOW + 1), not late,
          str({k: got[k] for k in late}))
    y = yuya()
    at, req, n = dodge(y, None, 30)
    check('K no special: no switch through 30 frames of the air dodge', at is None and y.G('yy_tog_t') == 0 and n == 30,
          'asked %s %s, count %s' % (at, req, n))
    y = yuya()
    y.pressed = {3}
    y.gset('global18', 2)
    y.shift(0x22)
    y.ints = {}
    y.requests = []
    y.run('func_375')
    check('K another button (shield) on frame 1: no switch', not y.requests and y.G('yy_tog_t') == 0)
    y = yuya()
    y.gset('global18', 0)                                  # the air dodge's landing frame: the game's own landing
    y.shift(0x22)
    y.ints = {ESC_FRAME: 2}
    y.requests = []
    y.pressed = {1}
    y.run('func_377')
    y.pressed = set()
    check('K on the ground (the dodge\'s landing frame): no switch', (0xE, 0) not in y.requests and y.G('yy_tog_t') == 0,
          str(y.requests))

    def switch(y, at=3):
        """cancel on air dodge frame `at`, then the status change to Fall"""
        dodge(y, at)
        y.calls = []
        y.shift(0xE)
        return y.count(0x2D, (0x2710, 0)), y.G('yy_tog_t'), y.G('yy_tog_air')

    # the switch in Fall: the flip, the end lag, his own loop again
    for stand in (0.0, 1.0):
        y = yuya(stand)
        hits = switch(y)
        y.flags = {PROBE}
        flips, held, free, fr = [], [], None, 1
        for run in range(1, 20):
            fr = run + 1                                    # the switch's frame (the press its frame 1)
            y.requests = []
            before = y.var(0)
            r = y.run('func_503')
            if y.var(0) != before:
                flips.append(fr)
            if y.requests == [(0xD8, 0)]:
                free = fr
                break
            held.append(bool(r is None and not y.requests))
        check('K Fall entered for the switch: the intangibility cleared again, the switch kept (frame 1, air)',
              hits == (1, 1, 1), 'HitModule(0x2710, 0) x %d, t %d, air %d' % hits)
        check('K Stand %s -> %s: flips on the switch\'s frame %d, nothing else' % (
              'off' if not stand else 'on', 'on' if not stand else 'off', STARTUP),
              flips == [STARTUP] and y.var(0) == 1.0 - stand, 'flips %s, stand %s' % (flips, y.var(0)))
        check('K Fall\'s own loop held on frames 2 - %d, runs again on frame %d (he can act)' % (TOTAL - 1, TOTAL),
              free == TOTAL and all(held) and len(held) == TOTAL - 2, 'free on %s, held %s' % (free, held))
        check('K the switch over: no state left', y.G('yy_tog_t') == 0 and y.G('yy_tog_air') == 0)
        y.requests = []
        y.run('func_503')
        check('K the next Fall frame: his own loop', y.requests == [(0xD8, 0)], str(y.requests))
    y = yuya()
    y.flags = {PROBE}
    y.requests = []
    y.run('func_503')
    check('K a plain Fall is not held', y.requests == [(0xD8, 0)], str(y.requests))
    # SE: the air switch's flip, the same sounds (and VC: Yuya's line, the air alternates)
    se, vc = [], []
    for stand in (0.0, 1.0):
        y = yuya(stand)
        switch(y)
        y.flags = {PROBE}
        for run in range(1, TOTAL):
            y.calls = []
            before = y.var(0)
            y.run('func_503')
            n_on, n_off = y.count(0x1E, (0x2710, 0x4A40028)), y.count(0x1E, (0x2710, 0x4A4002A))
            if n_on or n_off or y.var(0) != before:
                se.append((run + 1, y.var(0), n_on, n_off))
            said, stopped = voice_calls(y)
            if said or stopped:
                vc.append((run + 1, y.var(0), said, sorted(stopped)))
    import yuya_asbr_voice as V
    check('VC the air switch (Fall): Yuya\'s line once on the flip (frame %d; on: styleOn_02 0x4A50066, off: '
          'styleOff_02 0x4A50067, ASBR\'s alternates), every voice id of his stopped before it' % STARTUP,
          vc == [(STARTUP, 1.0, [0x4A50066], V.STOPS), (STARTUP, 0.0, [0x4A50067], V.STOPS)],
          str([(f, st, [hex(x) for x in sd], len(sp)) for f, st, sd, sp in vc]))
    check('SE the air switch (Fall): S_std_appear once on the flip to on, S_std_disappear once on the flip to off '
          '(the switch\'s frame %d)' % STARTUP, se == [(STARTUP, 1.0, 1, 0), (STARTUP, 0.0, 0, 1)], str(se))

    # a hit during the switch: before the flip the old state, after it the new; the switch over
    for hit_fr, want in ((STARTUP - 2, 0.0), (STARTUP - 1, 0.0), (STARTUP, 1.0), (STARTUP + 4, 1.0)):
        y = yuya()
        switch(y)
        for _ in range(hit_fr - 1):
            y.run('func_503')
        y.shift(0x46)
        y.shift(0xE)
        y.flags = {PROBE}
        y.requests = []
        y.run('func_503')
        check('K hit after the switch\'s frame %d: Stand %s, the switch over (Fall not held)' % (
              hit_fr, 'on' if want else 'off'),
              y.var(0) == want and y.G('yy_tog_t') == 0 and y.requests == [(0xD8, 0)],
              'stand %s, t %s, %s' % (y.var(0), y.G('yy_tog_t'), y.requests))

    # landing: GuardOff takes the rest, the count kept
    for land_fr in (3, STARTUP - 1, STARTUP, STARTUP + 4, TOTAL - 1):
        y = yuya()
        switch(y)
        flips, fr = [], 1
        for fr in range(2, land_fr + 1):
            y.gset('global18', 0 if fr == land_fr else 2)
            y.requests = []
            before = y.var(0)
            y.run('func_503')
            if y.var(0) != before:
                flips.append(fr)
        asked = list(y.requests)
        y.shift(0x1D)
        reqs = []
        for fr in range(land_fr + 1, 40):
            y.requests = []
            before = y.var(0)
            y.run('func_410')
            if y.var(0) != before:
                flips.append(fr)
            if y.requests:
                reqs.append((fr, y.requests[:]))
                break
        check('K landing on the switch\'s frame %d: GuardOff, the Stand flips on frame %d, Wait on frame %d' % (
              land_fr, STARTUP, TOTAL),
              asked == [(0x1D, 1)] and flips == [STARTUP] and reqs == [(TOTAL, [(0, 0)])] and y.var(0) == 1.0,
              'asked %s, flips %s, %s' % (asked, flips, reqs))
    y = yuya()
    switch(y)
    for fr in range(2, TOTAL + 1):
        y.gset('global18', 0 if fr == TOTAL else 2)
        y.requests = []
        y.run('func_503')
    check('K landing on frame %d (the lag over): the game\'s own landing, no GuardOff' % TOTAL,
          (0x1D, 1) not in y.requests and y.G('yy_tog_t') == 0 and y.var(0) == 1.0, str(y.requests))

    # a ledge grab interrupts the switch, as a hit: before the flip the old Stand, after it the new
    for ledge_fr, want in ((3, 0.0), (STARTUP, 0.0), (8, 1.0)):
        y = yuya()
        switch(y)
        y.gset('global32', f2i(0.5))                        # the stick not held down (func_56)
        y.trans = {0x1E00001F}                              # CliffCatch allowed
        for fr in range(2, ledge_fr):
            y.requests = []
            y.run('func_503')
        y.ledge = True
        y.requests = []
        y.run('func_503')
        asked = list(y.requests)
        y.shift(0x72)
        a = (y.var(0), y.var(1), y.G('yy_tog_t'), y.G('yy_tog_air'))
        y.ledge = False
        y.shift(0xE)
        y.flags = {PROBE}
        y.requests = []
        y.run('func_503')
        check('K ledge grab on held frame %d: CliffCatchMove, Stand %s (not hidden), the switch over, Fall not held' % (
              ledge_fr, 'on' if want else 'off'),
              asked == [(0x72, 1)] and a == (want, 0.0, 0, 0) and y.requests == [(0xD8, 0)],
              'asked %s, (stand, hidden, t, air) %s, then %s' % (asked, a, y.requests))
    # nothing else let through while held: every transition on, every input, the probe flag; no ledge
    y = yuya()
    switch(y)
    y.trans, y.flags = True, {PROBE}
    y.gset('global32', f2i(0.5))
    let = []
    for fr in range(2, TOTAL + 1):
        y.requests = []
        y.pressed = {0, 1, 2, 3, 4, 9}
        for g in ('global24', 'global31', 'global29', 'global38', 'global45'):
            y.gset(g, 0xFFFFFFFF)
        y.run('func_503')
        if y.requests:
            let.append((fr, list(y.requests)))
    check('K held frames 2 - %d: nothing let through (every transition, input and the probe on), his loop on %d' % (
          TOTAL - 1, TOTAL), len(let) == 1 and let[0][0] == TOTAL, str(let[:4]))
    y.pressed = set()
    y = yuya()                                              # the control: the same inputs, no probe, a plain Fall
    y.gset('global18', 2)
    y.trans = True
    y.gset('global32', f2i(0.5))
    y.pressed = {0, 1, 2, 3, 4, 9}
    for g in ('global24', 'global31', 'global29', 'global38', 'global45'):
        y.gset(g, 0xFFFFFFFF)
    y.requests = []
    y.run('func_503')
    y.pressed = set()
    check('K (control) those inputs in a plain Fall: an action taken', bool(y.requests) and (0xD8, 0) not in y.requests,
          str(y.requests))

    # the ground toggle's GuardOff then a fall (a platform gone): Fall not held, the toggle over
    y = yuya()
    y.gset('global18', 0)
    y.shift(0x1B)
    y.pressed = {1}
    y.run('func_400')
    y.pressed = set()
    y.shift(0x1D)
    y.run('func_410')
    y.gset('global18', 2)
    y.shift(0xE)
    y.flags = {PROBE}
    y.requests = []
    y.run('func_503')
    check('K a ground toggle\'s GuardOff, then Fall: not held, the toggle over',
          y.requests == [(0xD8, 0)] and y.G('yy_tog_t') == 0 and y.var(0) == 0.0, str(y.requests))
    # no limit per airtime: a second air dodge in the same airtime switches back
    y = yuya()
    switch(y)
    for _ in range(TOTAL - 1):
        y.run('func_503')
    switch(y)
    for _ in range(TOTAL - 1):
        y.run('func_503')
    check('K two switches in one airtime: on, then off again', y.var(0) == 0.0 and y.G('yy_tog_t') == 0)


def luma_checks(path, cpath):
    L = Luma(path, cpath)
    L.run('func_43')
    want = {L.fn['yy_pre'].bounds[0]: 0, L.fn['yy_main'].bounds[0]: 1, L.fn['yy_end'].bounds[0]: 2}
    bad = []
    for s in range(0x32):
        got = [L.reg.get((k, s)) for k in (0, 1, 2, 3, 4, 6)]
        if [want.get(g) for g in got[:3]] != [0, 1, 2] or got[3:] != [0, 0, 0]:
            bad.append('0x%X' % s)
    check('F every status 0 - 0x31 is the pinned idle (pre / main / end ours, init / exec none)', not bad, ' '.join(bad))
    check('F global14 is the per-frame hook yy_frame (the pin, then his hit record per move)',
          L.vm.at.get(L.G('global14')) is L.fn['yy_frame'])
    L.run('yy_pre')
    check('F pre: StatusModule(5, ...) as Luma\'s vanilla status 4 (situation 5, kinetic 2, GC 0)', L.pre is not None and L.pre[1:4] == (5, 2, 0), str(L.pre))

    # G / H / I / J
    L = Luma(path, cpath)
    L.run('func_43')
    L.slot(0, kind=0x05, x=500.0)                            # someone else
    L.slot(2, x=30.0, y=10.0, z=0.0, lr=1.0, on=1.0, claim=1.0)
    L.slot(5, x=110.0, y=50.0, lr=-1.0, on=1.0)              # another Yuya, nearer, no claim
    L.frame()
    check('I the claimed Yuya (claim 1) over a nearer one; claim set 2', L.G('yy_slot') == 2 and L.shared(2, 2) == 2.0,
          'slot %s, claim %s' % (L.G('yy_slot'), L.shared(2, 2)))
    check('G pinned: his position + (%.3f x facing, %.0f)' % (FWD, UP), near(L.pos, (30.0 + FWD, 10.0 + UP, 0.0)), str(L.pos))
    check('G hurtbox off; shown: attacks not cleared (but by the switch to his first motion: HC)',
          L.count(0x2D, (0x2710, 3)) == 1 and other_clears(L) == 0, str(clear_kinds(L)))
    check('H Stand on, not hidden: shown', L.vis == 1)
    check('P Yuya\'s Wait1 (0): his A00Wait1 (0x24)', L.motion == 0x24, '0x%X' % (L.motion or 0))
    trail = []
    for f, (x, lr) in enumerate([(31.5, 1.0), (33.0, 1.0), (33.0, -1.0), (20.0, -1.0)]):
        L.slot(2, x=x, y=10.0 + f, lr=lr, on=1.0, claim=2.0)
        L.frame()
        trail.append(near(L.pos, (x + FWD * lr, 10.0 + f + UP, 0.0)) and L.lr == lr)
    check('G each frame his position + offset and his facing (turns with him)', all(trail), str(trail))
    L.slot(2, x=40.0, y=10.0, lr=-1.0, on=1.0, hide=1.0, claim=2.0)
    L.frame()
    check('H hidden (a hit): not shown, still pinned, hurtbox off',
          L.vis == 0 and near(L.pos, (40.0 - FWD, 10.0 + UP, 0.0)) and L.count(0x2D, (0x2710, 3)) == 1)
    check('G hidden: attacks cleared', L.count(0x2E, (0x2719,)) == 1)
    L.slot(2, x=40.0, y=10.0, lr=-1.0, on=0.0, claim=2.0, motion=0x50)
    L.frame()
    check('H Stand off: not shown, hurtbox off, attacks cleared, the idle (no pairing)',
          L.vis == 0 and L.count(0x2D, (0x2710, 3)) == 1 and L.count(0x2E, (0x2719,)) == 1 and L.motion == IDLE)
    for st in (0xB1, 0x14C):
        L.slot(2, x=999.0, y=999.0, lr=-1.0, status=st, on=0.0, hide=1.0, claim=2.0)
        p = L.pos
        L.frame()
        check('G Yuya 0x%X: not moved, hidden' % st, L.pos == p and L.vis == 0)
    check('J hidden: the idle', L.motion == IDLE)
    L.slot(2, x=40.0, y=10.0, lr=1.0, on=1.0, claim=2.0, motion=0x51)
    L.frame()
    check('J shown, a Yuya motion with no pair (Attack12): the idle', L.motion == IDLE)
    L.ended = True
    L.frame()
    check('J the idle replayed when it ended', L.motion == IDLE and not L.ended)
    L.motion = 0x24
    L.frame()
    check('J the idle replayed over another motion', L.motion == IDLE)
    # SN (report 2026-12-19, the whirling Luma loop): every frame he runs, whatever he does, stops 0x4A4004B
    sn = []
    for kw in (dict(on=1.0), dict(on=0.0), dict(on=1.0, hide=1.0), dict(on=0.0, motion=0x225, frame=10.0),
               dict(on=1.0, status=0xB1)):
        for playing in (True, False):
            L.calls = []
            L.playing = {0x4A4004B} if playing else set()
            L.slot(2, x=40.0, y=10.0, lr=1.0, claim=2.0, **kw)
            L.frame()
            sn.append((L.count(0x1E, (0x2714, 0x4A4004B)), len(L.playing)))
    check('SN every frame (Stand on / off / hidden / the neutral\'s low carrier / KO): Luma\'s Attack100 loop '
          '0x4A4004B stopped when it plays (once), not asked to stop when it doesn\'t', sn == [(1, 0), (0, 0)] * 5,
          str(sn))
    L.slot(2, kind=0x27)                                      # slot 2 no longer Yuya
    L.frame()
    check('I a slot no longer Yuya: the other Yuya found', L.G('yy_slot') == 5, str(L.G('yy_slot')))
    L.slot(5, kind=0x27)
    L.frame()
    check('I no Yuya: hidden', L.vis == 0 and L.G('yy_slot') == 0xFFFFFFFF, str(L.G('yy_slot')))
    # I: two Lumas, two Yuyas (a ditto): each takes the one that made it
    L1, L2 = Luma(path, cpath), Luma(path, cpath)
    for L_ in (L1, L2):
        L_.run('func_43')
    L1.pos, L2.pos = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    for L_ in (L1, L2):
        L_.slot(1, x=-50.0, on=1.0, claim=2.0)               # Yuya 1's Luma already has him
        L_.slot(3, x=60.0, on=1.0, claim=1.0)                # Yuya 3 just made his
    L2.frame()
    check('I a ditto: the new Luma takes the Yuya that made it, though the other is nearer', L2.G('yy_slot') == 3,
          str(L2.G('yy_slot')))


def motion_checks(path, cpath):
    """M / N: Yuya's Stand-on map and what he publishes"""
    def yuya(on, hide=0.0, situation=0):
        y = Yuya(path, cpath)
        y.floats[VAR], y.floats[VAR + 1] = on, hide
        y.gset('global21', y.fn['func_107'].bounds[0])
        y.gset('global18', situation)
        y.gset('global51', 0xFFFFFFFF)
        return y

    y = yuya(1.0)
    bad = []
    for base, so in sorted(STANDON.items()):
        y.run('func_22', base, f2i(0.0), f2i(1.0))
        if y.motion != so:
            bad.append('0x%X -> 0x%X' % (base, y.motion))
    check('M Stand on: each base slot plays its StandOn motion (%d slots)' % len(STANDON), not bad, ' '.join(bad))
    ya = yuya(1.0, situation=2)
    ya.run('func_22', 0x23D, f2i(0.0), f2i(1.0))
    check('M Stand on, SpecialHi in the air: StandOnSpecialAirHi (0x261)', ya.motion == 0x261, '0x%X' % ya.motion)
    other = [m for m in (0x0, 0x51, 0x52, 0x72, 0x78, 0x79, 0x239, 0x245, 0x251) if
             (y.run('func_22', m, f2i(0.0), f2i(1.0)), y.motion)[1] != m]
    check('M Stand on: other slots untouched (jab 2 / 3, grab, throws, up special start, Final Smash, idle)',
          not other, str([hex(m) for m in other]))
    for on, hide, why in ((0.0, 0.0, 'Stand off'), (1.0, 1.0, 'Stand on but hidden')):
        y2 = yuya(on, hide)
        bad = [b for b in STANDON if (y2.run('func_22', b, f2i(0.0), f2i(1.0)), y2.motion)[1] != b]
        check('M %s: the base slots play as they are' % why, not bad, str([hex(b) for b in bad]))
    y3 = yuya(0.0)
    y3.gset('global51', 0x211)
    y3.gset('global52', 0x221)
    y3.gset('global53', 0x231)
    y3.gset('global54', 0x239)
    y3.gset('global55', 0x24D)
    y3.ints[0x10000048] = 2
    y3.run('func_22', 0x211, f2i(0.0), f2i(1.0))
    check('M Stand off: the custom-special offset still applies (SpecialN + 2)', y3.motion == 0x213, '0x%X' % y3.motion)
    y4 = yuya(1.0)
    got = [y4.run('func_32', so, b) for b, so in STANDON.items() if b != 0x23D]
    check('M func_32: the StandOn motion counts as its base slot\'s (the ground / air switch keeps the frame)',
          all(g == 1 for g in got), str(got))
    check('M func_32: an unrelated motion does not', y4.run('func_32', 0x253, 0x58) == 0)
    y5 = yuya(1.0)
    y5.motion, y5.mframe = 0x255, 7.0
    y5.run('func_82')
    check('N func_82 publishes VAR_27 = his motion, VAR_28 = its frame', (y5.var(3), y5.var(4)) == (float(0x255), 7.0),
          str((y5.var(3), y5.var(4))))
    # phase 4: VAR_27's fraction = his smash charge (power - 1) on a Stand-on smash
    y5.floats[0x0300002C] = 1.15
    y5.motion, y5.mframe = 0x257, 12.0
    y5.gset('yy_charge', f2i(1.3))
    y5.run('func_82')
    check('N Stand-on smash: VAR_27 = 0x257 + 0.3 (his charge), VAR_29 = his size 1.15',
          abs(y5.var(3) - (0x257 + 0.3)) < 1e-3 and abs(y5.var(5) - 1.15) < 1e-6, str((y5.var(3), y5.var(5))))
    y5.motion = 0x253
    y5.run('func_82')
    check('N another motion: no fraction, the charge back to 1', y5.var(3) == float(0x253) and i2f(y5.G('yy_charge')) == 1.0)
    y5.floats[VAR + 7] = 3.0
    y5.floats[VAR + 4] = 77.0
    y5.floats[0x0300002C] = 1.3
    y5.mframe = 5.0
    y5.run('func_82')
    check('N an up-special mode (VAR_31 3): VAR_28 (the travel vector) left alone, VAR_29 still his size',
          y5.var(4) == 77.0 and abs(y5.var(5) - 1.3) < 1e-6, str((y5.var(4), y5.var(5))))
    y5.floats[VAR + 7] = 0.0
    # phase 4: the Stand-on smash flow: start -> hold (Yuya held in his StandOn pose at the hold frame) -> release
    # (borrowed moves: the up smash's too, StandOnAttackHi4 0x268; its hold / release take the motion as an argument)
    for start, hold, holdfn, hargs, atkfn, aargs, so, what in (
            (0x5F, 0x62, 'func_288', (), 'func_292', (), 0x257, 'forward'),
            (0x65, 0x67, 'func_305', (), 'func_308', (), 0x258, 'down'),
            (0x63, 0x64, 'func_297', (0x64,), 'func_300', (0x63,), 0x268, 'up')):
        y6 = yuya(1.0)
        check('S %s smash start -> StandOn 0x%X' % (what, so), y6.run('func_107', start) == so)
        check('S %s smash hold motion 0x%X -> StandOn 0x%X' % (what, hold, so), y6.run('func_107', hold) == so)
        y6.motion, y6.mframe, y6.mrate = so, 9.0, 1.0
        y6.ints[0x1300005b] = y6.ints[0x1300005c] = y6.ints[0x1300005d] = 60
        y6.floats[0x30000e1] = 1.0
        y6.run(holdfn, *hargs)
        check('S %s smash hold: Yuya stays in 0x%X at the hold frame 9, rate 0' % (what, so),
              (y6.motion, y6.mframe, y6.mrate) == (so, 9.0, 0.0), str((hex(y6.motion), y6.mframe, y6.mrate)))
        y6.ints[0x11000002] = start
        y6.floats[0x1000006] = 9.0
        y6.mrate = None
        y6.run(atkfn, *aargs)
        check('S %s smash release: 0x%X goes on from the hold frame (MotionModule 0x26)' % (what, so),
              y6.motion == so and y6.mframe == 9.0, str((hex(y6.motion), y6.mframe)))
        y7 = yuya(0.0)
        y7.motion, y7.mframe = start, 9.0
        y7.ints[0x1300005b] = y7.ints[0x1300005c] = y7.ints[0x1300005d] = 60
        y7.floats[0x30000e1] = 1.0
        y7.run(holdfn, *hargs)
        check('S Stand off: the %s smash hold plays its own hold motion 0x%X (unchanged)' % (what, hold),
              y7.motion == hold, hex(y7.motion))
        want = [0.9, 0.7, -1.0, 0.8, 0.8, -1.0] if what == 'down' else [-1.0] * 6
        for yy, st in ((y6, 'on'), (y7, 'off')):
            got = [c[1] for c in yy.calls if c[0] == 0x44 and c[1][0] == 7]
            ok = len(got) == 1 and [round(i2f(v), 4) for v in got[0][1:7]] == want and got[0][7] == 0xFFFFFFFF
            check('S Stand %s: the %s smash hold starts the charge shake (PhysicsModule 7, START_CHARGE %s)'
                  % (st, what, want), ok, str(got))
    y8 = yuya(1.0)
    check('S Stand on: the angled forward smashes (0x5E / 0x61) are the straight StandOn one',
          [y8.run('func_107', m) for m in (0x5E, 0x61)] == [0x257, 0x257])
    # borrowed moves (README "Borrowed moves"): the back / up air's landing lag is the source's, Stand on / off
    for on, want in ((1.0, (22.0, 9.0)), (0.0, (18.0, 11.0))):
        yl = yuya(on)
        for i in range(5):
            yl.floats[0x300001C + i] = 30.0 + i
        got = tuple(i2f(yl.run('yy_land_lag', 0x300001C + i)) for i in range(5))
        check('BM landing lag, Stand %s: N / F the params (30, 31), B %g, Hi %g, Lw the param (34)'
              % ('on' if on else 'off', want[0], want[1]), got == (30.0, 31.0) + want + (34.0,), str(got))
        yl.ints[0x11000004] = int(want[0]) - 2              # func_589 counts this frame first (+1)
        yl.run('func_589', 0x300001E)
        early = yl.count(0x16, (0x11, 0x2100000D))
        yl.run('func_589', 0x300001E)
        at = yl.count(0x16, (0x11, 0x2100000D))
        check('BM landing (func_589), Stand %s: the back air\'s lag is over on frame %g, not before'
              % ('on' if on else 'off', want[0]), (early, at) == (0, 1), str((early, at)))
    yc = yuya(1.0)
    yc.floats[0x0300002C] = 1.15
    yc.motion, yc.mframe = 0x268, 10.0
    yc.gset('yy_charge', f2i(1.25))
    yc.run('func_82')
    check('BM Stand-on up smash: VAR_27 = 0x268 + 0.25 (his charge: Highway Star\'s hits take it)',
          abs(yc.var(3) - (0x268 + 0.25)) < 1e-3, str(yc.var(3)))
    y5.floats[0x300002C] = 1.15                       # his fighter_param 44 (the posture scale mocked 1)
    y5.run('func_82')
    check('S func_82 publishes VAR_29 = fighter_param 44 x the posture scale', abs(y5.var(5) - 1.15) < 1e-6, str(y5.var(5)))


def pair_checks(path, cpath):
    """P: Highway Star's paired motion, frame and offset"""
    L = Luma(path, cpath)
    L.run('func_43')
    bad = []
    for ym, hm in sorted(PAIRS.items()):
        L.motion = None
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=ym, frame=5.0)
        L.frame()
        if L.motion != hm or L.mframe != 5.0 or L.rate != 1.0:
            bad.append('0x%X -> %s f%s r%s' % (ym, hex(L.motion) if L.motion is not None else None, L.mframe, L.rate))
    check('P each Yuya motion -> its pair, on Yuya\'s frame, rate 1 (%d pairs)' % len(PAIRS), not bad, '; '.join(bad))
    bad = []
    for ym in NO_PAIR:
        L.motion = None
        L.slot(1, on=1.0, claim=2.0, motion=ym, frame=5.0)
        L.frame()
        if L.motion != IDLE:
            bad.append(hex(ym))
    check('P no pair: the idle', not bad, str(bad))
    L.motion = None
    L.slot(1, on=1.0, claim=2.0, motion=0x253, frame=3.0)
    L.frame()
    L.sets = []
    L.mframe = 4.0                    # his own motion ran a frame
    L.slot(1, on=1.0, claim=2.0, motion=0x253, frame=4.5)
    L.frame()
    check('P within 1.5 frames of Yuya\'s: left alone', L.sets == [] and L.motion == 0x8)
    L.mframe = 4.0                    # Yuya ran on while he stood (his hitlag)
    L.slot(1, on=1.0, claim=2.0, motion=0x253, frame=8.0)
    L.frame()
    check('P drifted: put back on Yuya\'s frame', L.sets == [8.0] and L.motion == 0x8, str(L.sets))
    # phase 4: ASBR's live STAND_MODE offset (tico.c yy_live), x 0.1 x Yuya's scale, forward along his facing, up
    def at(ym, f, lr=1.0, scale=None):
        L.slot(1, x=10.0, y=20.0, lr=lr, on=1.0, claim=2.0, motion=ym, frame=f, scale=scale)
        if 'yy_gb_reset' in L.fn:
            L.run('yy_gb_reset')            # each row a placement of its own (bug 1216's glide: GB)
        L.frame()
        return tuple(round(v, 3) for v in L.pos)
    P = math.hypot
    rows = [(0x253, 1.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'jab: the preset (40, 50, 10): 64 in front'),
            (0x257, 1.0, -1.0, (10 - P(40, 50) / 10, 21.0, 0.0), 'forward smash facing left: the preset, mirrored'),
            (0x0, 1.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'Wait: the preset'),
            (0x258, 5.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'down smash before game 9.33: the preset'),
            (0x258, 12.0, 1.0, (10 + P(80, 50) / 10, 21.0, 0.0), 'down smash 9.33 - 19.33: 2H\'s SET (80, 50, 10)'),
            (0x258, 21.33, 1.0, (10 + P(60, 50) / 10, 21.0, 0.0), 'down smash RESET half-way (19.33 - 23.33)'),
            (0x258, 30.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'down smash after the RESET: the preset'),
            (0x254, 2.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'dash attack before 4.44: the preset'),
            (0x254, 13.34, 1.0, (10 + (P(50, 30) + 7.5 * (13.34 - 13.333)) / 10, 19.0, 0.0),
             'dash attack 13.34: SPA_S_15\'s (50, 30, -10), its travel just starting (v 15 from 13.33)'),
            (0x254, 40.0, 1.0, (10 + (P(50, 30) + 330.0) / 10, 19.0, 0.0),
             'dash attack 40: + its FWDVELOCITY travel 15 / 70 / 40 / 10 cm (v / 2 a frame): 330'),
            (0x255, 2.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'forward tilt 2: no travel yet (v 30 from game 3)'),
            (0x255, 9.0, 1.0, (10 + (P(40, 50) + 90.0) / 10, 21.0, 0.0), 'forward tilt 9: 5M\'s v 30 over 3 - 9: 90 out'),
            (0x255, 20.333, 1.0, (10 + (P(40, 50) + 90.0 * 0.5 ** 3.25) / 10, 21.0, 0.0),
             'forward tilt 20.33: its GOBACK 6 (14.33 - 26.33) half-way: (1/2) ^ 3.25 of the way left'),
            (0x255, 30.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'forward tilt 30: back'),
            (0x257, 12.0, 1.0, (10 + (P(40, 50) + 75.0) / 10, 21.0, 0.0), 'forward smash 12: 5H\'s v 25 over 5.33 - 11.33'),
            (0x263, 30.0, 1.0, (10 + (P(40, 50) + 97.0) / 10, 21.0, 0.0), 'down special 30: SPA_S_12 M: 97'),
            (0x260, 51.0, 1.0, (10 + (P(40, 50) + 2.5 * (51.0 - 6.4)) / 10, 21.0, 0.0),
             'side special 51, uncharged: L v 5 from 6.4'),
            (0x260 + 0.5, 51.0, 1.0, (10 + (P(40, 50) + 10.0 * (51.0 - 6.4)) / 10, 21.0, 0.0),
             'side special 51, half charge (VAR_27 + 0.5): v 20 (M)'),
            (0x259, 5.0, 1.0, (10 + P(45, 50) / 10, 18.5, 0.0), 'forward air frame 5: half-way to 8M\'s (50, 50, -40)'),
            (0x262, 30.0, 1.0, (15.0, 22.0, 0.0), 'up special 16.81 - 52.73: SPA_S_11\'s (50, 0, 20)'),
            (0x262, 70.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'up special after its RESET: the preset'),
            # borrowed moves: Highway Star's back air (0x269) goes round behind Yuya and back (tico.c yy_bair_side)
            (0x269, 0.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'back air frame 0: in front (the preset)'),
            (0x269, 2.5, 1.0, (10.0, 21.0, 0.0), 'back air frame 2.5: half-way round (on Yuya)'),
            (0x269, 20.0, 1.0, (10 - P(40, 50) / 10, 21.0, 0.0), 'back air frame 20: behind Yuya'),
            (0x269, 20.0, -1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'back air frame 20 facing left: behind (mirrored)'),
            (0x269, 50.0, 1.0, (10.0, 21.0, 0.0), 'back air frame 50: half-way back'),
            (0x269, 60.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'back air frame 60: in front again'),
            (0x267, 9.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'up tilt: the preset'),
            (0x268, 21.0, 1.0, (10 + P(40, 50) / 10, 21.0, 0.0), 'up smash: the preset')]
    for ym, f, lr, want, what in rows:
        got = at(ym, f, lr)
        check('P offset: 0x%X frame %g: %s' % (int(ym), f, what), near(got, want), str((got, want)))
    got = at(0x253, 1.0, 1.0, scale=1.2)
    check('P offset scales with Yuya (VAR_29 = his scale 1.2): (64, 10) x 0.12',
          near(got, (10 + P(40, 50) * 0.12, 21.2, 0.0)), str(got))
    L.slot(1, x=10.0, y=20.0, lr=1.0, on=0.0, claim=2.0, motion=0x257, frame=1.0, scale=1.0)
    L.frame()
    check('P Stand off with a StandOn motion published: hidden, the preset, the idle',
          L.vis == 0 and near(L.pos, (10.0 + FWD, 20.0 + UP, 0.0)) and L.motion == IDLE, str((L.vis, L.pos, L.motion)))
    # phase 4: the smash charge hold: Yuya's frame stands still -> Highway Star holds the same frame (rate 0)
    L.motion = None
    L.slot(1, on=1.0, claim=2.0, motion=0x257, frame=9.0)
    L.frame()
    L.slot(1, on=1.0, claim=2.0, motion=0x257, frame=9.0)
    L.mframe = 10.0
    L.frame()
    check('P smash hold (Yuya\'s frame still): his AttackS4S held on Yuya\'s frame, rate 0',
          L.motion == 0x17 and L.rate == 0.0 and L.mframe == 9.0, str((hex(L.motion), L.rate, L.mframe)))
    L.slot(1, on=1.0, claim=2.0, motion=0x257, frame=10.0)
    L.frame()
    check('P released: rate 1 again', L.rate == 1.0, str(L.rate))
    # borrowed moves: the up smash's hold (StandOnAttackHi4 0x268) the same: his AttackHi4 (0x1A) held, shaken
    L.motion = None
    L.slot(1, on=1.0, claim=2.0, motion=0x268, frame=10.0)
    L.frame()
    L.slot(1, on=1.0, claim=2.0, motion=0x268 + 0.4, frame=10.0)
    L.mframe = 11.0
    L.calls = []
    L.frame()
    shook = L.count(0x14, (0x2714,))
    check('BM up smash hold (Yuya\'s frame still): his AttackHi4 (0x1A) held on Yuya\'s frame, rate 0, shaken (placed '
          'twice: the pin, then yy_charge_shake), his hits x Yuya\'s charge (AttackModule 0x2728 1.4)',
          L.motion == 0x1A and L.rate == 0.0 and L.mframe == 10.0 and shook == 2
          and any(c[0] == 0x2E and c[1][0] == 0x2728 and abs(i2f(c[1][1]) - 1.4) < 1e-4 for c in L.calls),
          str((hex(L.motion), L.rate, L.mframe, shook)))
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x257, frame=9.0, scale=1.0)
    if 'yy_gb_reset' in L.fn:
        L.run('yy_gb_reset')                # (frame 10 -> 9 reads as a restart: bug 1216's glide, GB)
    L.frame()
    xs = []
    for _ in range(3):
        L.frame()
        xs.append(L.pos[0])
    base = (math.hypot(40.0, 50.0) + 12.5 * (9.0 - 5.333)) / 10
    check('P smash hold: Highway Star shakes +-0.3 (x Yuya\'s size) about his place every frame (yy_charge_shake)',
          all(abs(abs(x - base) - 0.3) < 1e-3 for x in xs) and xs[0] != xs[1] and xs[0] == xs[2], str((base, xs)))
    L.slot(1, on=1.0, claim=2.0, motion=0x257 + 0.3, frame=11.0)
    L.frame()
    check('P Yuya\'s charge in VAR_27\'s fraction: his power x1.3, the motion still 0x257\'s pair',
          any(c[0] == 0x2E and c[1][0] == 0x2728 and abs(i2f(c[1][1]) - 1.3) < 1e-4 for c in L.calls) and L.motion == 0x17,
          str([c for c in L.calls if c[0] == 0x2E]))


def scale_checks(path, cpath):
    """S: Highway Star at Yuya's size"""
    L = Luma(path, cpath)
    L.run('func_43')
    L.slot(1, on=1.0, claim=2.0)
    L.frame()
    check('S nothing published yet: his own scale (1), not set', L.scale == 1.0 and L.count(0x14, (0x2713,)) == 0,
          str(L.scale))
    L.floats[SHARED + 8 * 1 + 5] = 1.15
    L.frame()
    check('S Yuya\'s VAR_29 1.15: his posture scale 1.15', abs(L.scale - 1.15) < 1e-6 and L.count(0x14, (0x2713,)) == 1,
          str(L.scale))
    L.frame()
    check('S the same next frame: not set again', L.count(0x14, (0x2713,)) == 0)
    L.floats[SHARED + 8 * 1 + 5] = 2.3
    L.slot(1, on=0.0, hide=1.0, claim=2.0)
    L.frame()
    check('S hidden too: follows a change (a mushroom: 2.3)', abs(L.scale - 2.3) < 1e-6, str(L.scale))


# ---------------------------------------------------------------------------------------------------------------- phase 4
GROUPS = (0x1F000000, 0x1F000001, 0x1F000002, 0x1F000003, 0x1F00000A, 0x1F00000B, 0x1F00000C, 0x1F00000E)
# yuya.c yy_hi_dist_min / _max / yy_hi_charge_max, Stand on (README "Stand-on tuning": were 33 / 139.297 / 60); the
# Stand-off up special's longest travel and charge (yy_hio_dist_max, vl group 16 field 17)
HI_MIN, HI_MAX, HI_CHARGE = 40.0, 110.0, 40
HIO_MAX, HIO_CHARGE = 139.297, 60


class YuyaSp(Yuya):
    """Yuya with the modules the Stand-on specials use"""
    def __init__(self, path, cpath):
        Yuya.__init__(self, path, cpath)
        self.lr, self.px, self.py = 1.0, 0.0, 0.0
        self.caught, self.sit, self.damage_added = 0, 0, []
        self.own = 0.0                                          # his damage (DamageModuleF(0))
        self.defer, self.pending = False, 0.0                   # bug 1216 G4: DamageModule 9 into a pending sum
        self.hit = 0                                            # AttackModule(0x2726, 6): his move hit / shielded
        self.hit27 = 0                                          # AttackModule(0x2727): hit since the record's start

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x2E and op == 0x2727:                      # AttackModule(0x2727): a hit in the record
            self.calls.append((sid, tuple(a)))
            return int(self.hit27)
        if sid == 0x2E and op == 0x2724:                      # AttackModule(0x2724): the record from 0
            self.calls.append((sid, tuple(a)))
            self.hit27 = 0
            return 0
        if sid == 0x25 and op == 0:                           # DamageModuleF(0): his damage
            self.calls.append((sid, tuple(a)))
            return f2i(self.own)
        if sid == 0xA:                                        # MathF
            self.calls.append((sid, tuple(a)))
            v = [i2f(x) for x in a[1:]]
            return f2i({0: lambda: math.sqrt(max(v[0], 0.0)), 1: lambda: math.atan2(v[0], v[1]),
                        4: lambda: math.cos(v[0]), 5: lambda: math.sin(v[0])}[op]())
        if sid == 0x15:                                       # PostureModuleF: 0 facing, 1 / 2 x / y, 7 scale
            self.calls.append((sid, tuple(a)))
            return f2i({0: self.lr, 1: self.px, 2: self.py}.get(op, 1.0))
        if sid == 0x14 and op == 0x271C:                      # func_33: turn
            self.calls.append((sid, tuple(a)))
            self.lr = -self.lr
            return 0
        if sid == 0x3B and op == 0x2712:                      # CatchModule(0x2712): caught
            self.calls.append((sid, tuple(a)))
            return self.caught
        if sid == 0x18 and op == 0x1:                         # StatusModule(1): situation
            self.calls.append((sid, tuple(a)))
            return self.sit
        if sid == 0x2E and op == 0x2726:                      # AttackModule(0x2726, mask): 2 a hurtbox, 4 a shield
            self.calls.append((sid, tuple(a)))
            return hit_answer(self.hit, a[1] if len(a) > 1 else 0)
        if sid == 0x12 and op == 0x2712:                      # MotionModule(0x2712): the motion is over
            self.calls.append((sid, tuple(a)))
            return int(getattr(self, 'ended', False))
        if sid == 0x24 and op == 0x9:                         # DamageModule(9, %): adds
            self.calls.append((sid, tuple(a)))
            self.damage_added.append(i2f(a[1]))
            if self.defer:
                self.pending += i2f(a[1])                     # as the exe: the damage entry's pending +0xC4
            else:
                self.own += i2f(a[1])                         # his % follows (the gray's recovery lowers it)
            return 0
        return Yuya.sys(self, sid, a)


def hit_answer(hit, mask):
    """AttackModule(0x2726, mask) in the mocks: hit is what the move connected with this frame: 1 (or True) a hurtbox
    (the older checks' "hit"), else the kind bits (2 a hurtbox, 4 a shield: 6 both); a dict {mask: answer} the G7
    checks' (their {2: 1, 6: 1} a hurtbox, {2: 0, 6: 1} a shield; the ST checks' {4: 1} a shield, {2: 1} a hurtbox): a
    mask it names answers as given, another from the kinds it implies. The game's: (kinds & mask) != 0
    (docs/native-notes.md "What an attack connected with")"""
    if isinstance(hit, dict):
        if mask in hit:
            return int(bool(hit[mask]))
        hurt = int(bool(hit.get(2, 0)))
        shield = int(bool(hit.get(4, 0)) or (bool(hit.get(6, 0)) and not hurt))
        bits = 2 * hurt + 4 * shield
    else:
        bits = 2 if hit in (1, True) else int(hit)
    return int((bits & (mask if mask else 0x7F)) != 0)


def spec_yuya(path, cpath, on=1.0, air=False):
    y = YuyaSp(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    y.shift(0)
    y.floats[VAR], y.floats[VAR + 1] = on, 0.0
    y.floats[VAR + 5] = 1.0
    y.gset('global21', y.fn['func_107'].bounds[0])
    y.gset('global51', 0xFFFFFFFF)
    y.gset('global18', 2 if air else 0)
    y.sit = 2 if air else 0
    y.floats[0x200006C] = -0.7                               # func_56: the stick's least y for a ledge catch
    return y


def special_checks(path, cpath):
    """Q: the Stand-on specials, Yuya's side"""
    # Q side special: the StandOn motion; the Stand Rush window (anm 11 - 26: game 18 - 44.29, the last frame in); the
    # down special's from anm 7 (game 17.5; was anm 11, 26.5: README "Stand-on tuning")
    for main, so, lo, hi, what in (('func_2277', 0x260, 18.0, 44.285, 'side'), ('func_2298', 0x264, 17.5, 53.189, 'down')):
        y = spec_yuya(path, cpath)
        y.calls = []
        y.run(main)
        check('Q %s special, Stand on: its StandOn motion 0x%X' % (what, so), y.motion == so, '0x%X' % y.motion)
        if what == 'down':
            check('Q down special, Stand on: no gravity field (no article made)', y.count(0x20, (0x2710,)) == 0)
        loop = 'yy_s_loop' if what == 'side' else 'yy_lw_loop'
        got = []
        for f in (lo - 0.5, lo, hi - 0.01, hi + 0.01):
            y.gset('yy_rush_on', 0)
            y.floats[VAR + 7] = 0.0
            y.motion, y.mframe, y.pressed = so, f, {3}
            y.run(loop)
            got.append(y.G('yy_rush_on'))
        check('Q %s special: shield splits them in game %g - %g only' % (what, lo, hi), got == [0, 1, 1, 0], str(got))
        y.gset('yy_rush_on', 0)
        y.floats[VAR + 7] = 0.0
        y.motion, y.mframe, y.pressed = so, lo + 2, set()
        y.run(loop)
        check('Q %s special: no shield, no split' % what, y.G('yy_rush_on') == 0)
        y.pressed = {3}
        y.run(loop)
        check('Q %s special split: VAR_30 -1 (the scripts\' World_Stop cue), VAR_31 1' % what,
              (y.var(6), y.var(7)) == (-1.0, 1.0), str((y.var(6), y.var(7))))
        y.requests = []
        y.run(loop)
        check('Q %s special: no answer yet, nothing asked' % what, y.requests == [], str(y.requests))
        y.floats[VAR + 6] = 2.0
        y.run(loop)
        check('Q %s special: the pause answered (VAR_30 2) -> Wait, VAR_30 back to 0' % what,
              y.requests == [(0, 0)] and y.var(6) == 0.0, str((y.requests, y.var(6))))
    # Q side special charge (phase 4 fix): held, Yuya's pose holds on 6 (up to 60 frames); the charge in VAR_27's fraction
    for held, what in ((0, 'uncharged'), (30, 'half'), (90, 'held past the full charge')):
        y = spec_yuya(path, cpath)
        y.run('func_2277')
        y.motion, y.mframe, y.mrate, y.held = 0x260, 6.0, 1.0, {1}
        frames = []
        for _ in range(held):
            y.run('yy_s_loop')
            frames.append((y.mframe, y.mrate))
        y.held = set()
        y.run('yy_s_loop')
        c = min(held, 60)
        ok = all(fr == (6.0, 0.0) for fr in frames[:60]) and y.G('yy_s_c') == c and y.mrate == 1.0
        y.run('func_82')
        ok = ok and abs(y.var(3) - (0x260 + min(c / 60.0, 0.999))) < 1e-3
        check('Q side special %s: pose held on 6 for %d frames, then on (rate 1); VAR_27 0x260 + %.3f'
              % (what, c, min(c / 60.0, 0.999)), ok, str((frames[-2:], y.G('yy_s_c'), y.mrate, y.var(3))))
    # Q dash attack (phase 4 fix): kinetic GROUND_STOP 0x6 (not MOTION 0xf: no root travel), speed 0 at its start
    for on in (0.0, 1.0):
        y = spec_yuya(path, cpath, on=on)
        y.calls = []
        y.run('func_245')
        pre = [c[1] for c in y.calls if c[0] == 0x18 and c[1][0] == 5]
        y.calls = []
        y.run('func_272')
        clr = (y.count(0x10, (0x11, 3, 0, 0)), y.count(0x10, (0x11, 2, 0)))
        y.calls = []
        y.mframe = 1.0
        y.run('func_271')
        clr1 = y.count(0x10, (0x11, 3, 0, 0))
        y.calls = []
        y.mframe = 5.0
        y.run('func_271')
        clr5 = y.count(0x10, (0x11, 3, 0, 0))
        if on:
            check('Q dash attack, Stand on: kinetic 0x6, energies 3 and 2 X cleared at its start and frames < 3 only',
                  pre and pre[0][2] == 6 and min(clr) >= 1 and clr1 == 1 and clr5 == 0, str((pre, clr, clr1, clr5)))
        else:
            check('Q dash attack, Stand off (single jab: jab 1, his run\'s speed kept): kinetic 0x6, no energy cleared '
                  'at its start or on frames 1 / 5', pre and pre[0][2] == 6 and clr == (0, 0) and clr1 == 0 and
                  clr5 == 0, str((pre, clr, clr1, clr5)))

    # Q: no answer: Yuya goes on after yy_rush_wait() frames (3)
    y = spec_yuya(path, cpath, air=True)
    y.run('func_2277')
    y.motion, y.mframe, y.pressed = 0x25F, 20.0, {3}
    y.run('yy_s_loop')
    n = 0
    while not y.requests and n < 10:
        y.run('yy_s_loop')
        n += 1
    check('Q no answer from the pause: Fall after 4 frames (in the air)', y.requests == [(0xE, 0)] and n == 4,
          str((y.requests, n)))
    # Q: move only while Highway Star finishes alone; his end -> Stand off
    y.calls = []
    y.shift(0xE)
    y.motion = 0x24
    y.run('func_82')
    got = [g for g in GROUPS if y.count(0x16, (0x1A, g))]
    check('Q during the split (bug 1216 G8): only the special groups off, ground 1F000000 and air 1F00000A (every '
          'Stand-off special needs Highway Star); his attacks, aerials, grabs and item throws (1F000001 - 03, 0B, 0C, '
          '0E) on', got == [0x1F000000, 0x1F00000A], ' '.join('%X' % g for g in got))
    check('Q during the split: Yuya\'s own (Stand-off) motions', y.run('yy_standon_motion', 0x50) == 0x50)
    check('Q during the split: the Stand-on specials are not his (yy_on 0)', y.run('yy_on') == 0)
    y.floats[VAR + 7] = 2.0
    y.run('func_82')
    check('Q Highway Star\'s attack ended (VAR_31 2): Stand off, back to mode 0',
          (y.var(0), y.var(7), y.G('yy_rush_on')) == (0.0, 0.0, 0), str((y.var(0), y.var(7))))
    y.calls = []
    y.run('func_82')
    check('Q after it: only the air dodge (1F00000D) off while the Stand Rush\'s shield press is held (the user, '
          '2026-12-19)', [c[1] for c in y.calls if c[0] == 0x16 and c[1][0] == 0x1A] == [(0x1A, 0x1F00000D)],
          str([c[1] for c in y.calls if c[0] == 0x16]))
    y.pressed = set()
    y.calls = []
    y.run('func_82')
    let_go = (y.count(0x16, (0x1A, 0x1F00000D)), y.G('yy_rush_ad'))
    y.calls = []
    y.run('func_82')
    still = y.count(0x16, (0x1A, 0x1F00000D))
    y.pressed = {3}
    y.calls = []
    y.run('func_82')
    again = (y.count(0x16, (0x1A,)), y.G('yy_rush_ad'))
    check('Q Stand Rush air dodge: let go still off (the buffered press can\'t dodge), a new press dodges, then no '
          'group off', let_go == (1, 2) and still == 1 and again == (0, 0), str((let_go, still, again)))
    y.pressed = {3}
    y.run('func_2277')
    y.motion, y.mframe = 0x25F, 20.0
    y.run('yy_s_loop')
    y.calls = []
    y.run('func_82')
    in_move = y.count(0x16, (0x1A, 0x1F00000D))
    y.shift(0xB1)
    y.calls = []
    y.run('func_82')
    check('Q Stand Rush air dodge: off from the split on, cleared by a KO',
          in_move == 1 and y.G('yy_rush_ad') == 0 and y.count(0x16, (0x1A, 0x1F00000D)) == 0,
          str((in_move, y.G('yy_rush_ad'))))
    # Q: a hit during the split: Stand off; a hit on Highway Star: his damage is Yuya's, Stand off
    for how in ('Yuya hit', 'Highway Star hit'):
        y = spec_yuya(path, cpath)
        y.run('func_2277')
        y.motion, y.mframe, y.pressed = 0x260, 20.0, {3}
        y.run('yy_s_loop')
        y.floats[VAR + 6] = 2.0
        y.run('yy_s_loop')
        y.shift(0)
        if how == 'Yuya hit':
            y.shift(0x45)
            y.shift(0)
            ok = y.var(0) == 0.0 and y.var(7) == 0.0 and y.G('yy_rush_on') == 0
        else:
            y.floats[VAR + 7], y.floats[VAR + 6] = 9.0, 7.5
            y.run('func_82')
            ok = y.damage_added == [7.5] and y.var(0) == 0.0 and y.var(7) == 0.0
        check('Q %s during the split: Stand off%s' % (how, ', the 7.5% his' if how != 'Yuya hit' else ''), ok,
              str((y.var(0), y.var(7), y.damage_added)))
    # Q: Stand off: the specials stay Rosalina's (the guards return 0)
    y = spec_yuya(path, cpath, on=0.0)
    check('Q Stand off: none of the Stand-on mains runs', [y.run(f) for f in ('yy_s_main', 'yy_lw_main', 'yy_n_main',
          'yy_hi_main')] == [0, 0, 0, 0])

    # Q neutral special: the command grab
    y = spec_yuya(path, cpath)
    y.run('func_2259')
    check('Q neutral special pre, Stand on: Rosalina\'s situation / kinetic, not her Luma redirect',
          y.count(0x18, (0x5,)) == 1 and not y.requests, str(y.requests))
    y.run('func_2260')
    check('Q neutral special: StandOnSpecialN 0x25E', y.motion == 0x25E, '0x%X' % y.motion)
    res = []
    for f, caught in ((26.0, 1), (27.0, 0), (28.0, 0), (28.0, 1)):
        y.requests, y.caught, y.mframe, y.motion = [], caught, f, 0x25E
        y.gset('yy_n_grab', 0)
        y.run('yy_n_loop')
        res.append(list(y.requests))
    check('Q command grab: nothing on 26; on 27 (the frame before its box) -> Catch 0x35 (phase 4 fix: the game takes '
          'a catch only in Catch / CatchDash / CatchTurn); a catch on 28 -> CatchPull',
          res == [[], [(0x35, 0)], [], [(0x36, 0)]], str(res))
    y.gset('global4', 0x3A)
    y.requests = []
    y.run('yy_specials_frame')
    check('Q command grab: CatchWait asks its throw at once', y.requests == [(0x3E, 1)] and
          y.ints.get(0x11000003) == 0x1E00006A, str(y.requests))
    y.gset('global6', 0x3E)
    y.run('func_1065')
    check('Q command grab: the throw is ThrowF 0x78 (spa_08_hit\'s stand-in)', y.ints.get(0x11000002) == 0x78,
          str(y.ints.get(0x11000002)))
    y.shift(0)
    check('Q command grab: over after the throw (Wait)', y.G('yy_n_cmd') == 0)
    z = spec_yuya(path, cpath)
    z.run('func_2260')
    z.requests, z.caught, z.mframe, z.motion = [], 0, 27.0, 0x25E
    z.run('yy_n_loop')
    z.shift(0x35)
    z.motion, z.mframe = None, None
    z.run('func_1034')
    check('Q command grab\'s Catch: StandOnSpecialN 0x25E on from frame 27 (not Rosalina\'s Catch motion 0x72)',
          z.motion == 0x25E and z.mframe == 27.0 and z.G('yy_n_grab') == 1, str((z.motion, z.mframe)))
    z.shift(0x36)
    check('Q the game\'s catch from it (CatchPull): the command grab\'s (its throw follows)',
          z.G('yy_n_cmd') == 1 and z.G('yy_n_grab') == 0)
    z = spec_yuya(path, cpath)
    z.shift(0x35)
    z.motion = None
    z.run('func_1034')
    check('Q a plain grab (Catch, no command grab): Rosalina\'s Catch (motion 0x72)', z.motion == 0x72, str(z.motion))
    y = spec_yuya(path, cpath)
    y.run('func_2260')
    y.floats[POS + 4 * 2 + 3] = 1.0
    y.floats[POS + 4 * 2], y.floats[POS + 4 * 2 + 1] = 15.0, 3.0
    y.floats[KIND + 8 * 5 + 2] = 63.0
    y.mframe, y.motion = 29.0, 0x25E
    y.run('yy_n_loop')
    check('Q command grab: a fighter in the capture (0x3F) within reach counts as caught', y.requests == [(0x36, 0)],
          str(y.requests))
    y = spec_yuya(path, cpath, air=True)
    y.run('func_2260')
    y.caught, y.mframe, y.motion, y.requests = 1, 28.0, 0x25D, []
    y.run('yy_n_loop')
    check('Q command grab in the air: no catch (Smash\'s catch is a ground one)', y.requests == [], str(y.requests))

    # Q up special
    y = spec_yuya(path, cpath, air=True)
    y.calls = []
    y.run('func_2283')
    slow = (y.count(0x10, (0xF, 1)), y.count(0x10, (0x15, 1)))
    check('Q up special in the air: StandOnSpecialAirHi, the slow fall set', y.motion == 0x261 and min(slow) >= 1,
          str((hex(y.motion), slow)))
    y.calls = []
    y.run('func_2283')
    check('Q up special again in the same airtime: no slow fall', y.count(0x10, (0xF, 1)) == 0)
    y.sit = 0
    y.run('yy_specials_frame')
    check('Q landing gives the slow fall back', y.G('yy_hi_slow_used') == 0)

    def charge(held, stick=(0.0, 0.0), air=True, lr=1.0):
        y = spec_yuya(path, cpath, air=air)
        y.lr = lr
        y.run('func_2283')
        y.gset('global48', f2i(stick[0]))
        y.gset('global32', f2i(stick[1]))
        y.mframe, y.pressed, y.held = 25.0, {1}, {1}
        y.run('yy_hi_loop')
        y.pressed = set()                                   # phase 4 fix: held, not pressed, charges (0x2712)
        for _ in range(held):
            y.run('yy_hi_loop')
        y.held = set()
        y.run('yy_hi_loop')
        return y
    y = charge(0)
    d = HI_MIN
    check('Q up special, no charge, stick neutral: Highway Star sent straight up %g (VAR_28 / VAR_30), mode 3' % d,
          abs(y.var(4)) < 1e-4 and abs(y.var(6) - d) < 1e-3 and y.var(7) == 3.0, str((y.var(4), y.var(6), y.var(7))))
    y = charge(30, (0.6, 0.8))
    d = HI_MIN + (HI_MAX - HI_MIN) * 30 / HI_CHARGE
    check('Q half charge, stick up-forward: %g along (0.6, 0.8)' % d,
          abs(y.var(4) - 0.6 * d) < 1e-3 and abs(y.var(6) - 0.8 * d) < 1e-3, str((y.var(4), y.var(6))))
    y = charge(90, (-1.0, 0.0))
    check('Q full charge (held past it), stick back: %g back, Yuya turned' % HI_MAX,
          abs(y.var(4) + HI_MAX) < 1e-3 and abs(y.var(6)) < 1e-3 and y.lr == -1.0, str((y.var(4), y.var(6), y.lr)))
    check('Q the travel vector is not overwritten by his motion frame (VAR_28) while it runs',
          (y.run('func_82'), abs(y.var(4) + HI_MAX) < 1e-3)[1], str(y.var(4)))
    # ends: no ledge -> Fall (no special fall), mode back to 0
    y = charge(0)
    y.floats[VAR + 7] = 6.0
    y.requests = []
    y.run('yy_hi_loop')
    check('Q his travel ended with no ledge: Fall (not FallSpecial), Highway Star back (mode 0)',
          y.requests == [(0xE, 0)] and y.var(7) == 0.0, str((y.requests, y.var(7))))
    y = charge(0, air=False)
    y.floats[VAR + 4], y.floats[VAR + 6], y.floats[VAR + 7] = 70.0, 0.0, 7.0
    y.requests = []
    y.run('yy_hi_loop')
    check('Q started on the ground, Stand on: a ledge does not pull him, Highway Star flies back first (mode 8, no '
          'request)', y.requests == [] and y.var(7) == 8.0, str((y.requests, y.var(7))))
    for _ in range(10):
        y.run('yy_hi_loop')
    check('Q ... he waits for Highway Star in mode 8 (no request, mode kept)', y.requests == [] and y.var(7) == 8.0,
          str((y.requests, y.var(7))))
    y.floats[VAR + 7] = 6.0
    y.run('yy_hi_loop')
    check('Q ... Highway Star back (mode 6): ends (Wait)', y.requests == [(0, 0)], str(y.requests))
    y = charge(0, air=False)
    y.floats[VAR + 7] = 8.0
    y.requests = []
    for _ in range(200):
        y.run('yy_hi_loop')
        if y.requests:
            break
    check('Q mode 8 never ending: the travel safety ends it (yy_hi_travel_max 180)', y.requests == [(0, 0)]
          and y.G('yy_hi_t') > 180, str((y.requests, y.G('yy_hi_t'))))
    y = charge(0, air=False)
    y.gset('yy_hi_off', 1)
    y.floats[VAR + 4], y.floats[VAR + 6], y.floats[VAR + 7] = 70.0, 0.0, 7.0
    y.requests = []
    y.run('yy_hi_loop')
    check('Q started on the ground, Stand off: a ledge does not pull him (ends, Wait; no flight back)',
          y.requests == [(0, 0)], str(y.requests))
    # a ledge (the stage on its left: mode 7) -> pulled under it, then the ledge grab
    y = charge(0)
    y.px, y.py = 100.0, -30.0
    y.floats[VAR + 4], y.floats[VAR + 6], y.floats[VAR + 7] = 70.0, 0.0, 7.0
    y.requests = []
    y.run('yy_hi_loop')
    tgt = (70.0 + 3.0, -12.0)
    n = y.G('yy_hi_pn')
    path_ = []
    for _ in range(n):
        y.run('yy_hi_loop')
        path_.append((round(y.floats.get(0x0F000000, 0.0), 3), round(y.floats.get(0x0F000001, 0.0), 3)))
    check('Q a ledge at (70, 0), the stage on its left: Yuya pulled in %d frames to (73, -12) under it, facing it' % n,
          path_[-1] == tgt and y.lr == -1.0 and not y.requests, str((path_[-1], y.lr, y.requests)))
    for _ in range(7):
        y.run('yy_hi_loop')
    check('Q no ledge to grab there: Fall after the grace frames', y.requests[:1] == [(0xE, 0)], str(y.requests))
    y = charge(0)
    y.floats[VAR + 4], y.floats[VAR + 6], y.floats[VAR + 7] = 70.0, 0.0, 7.0
    y.run('yy_hi_loop')
    y.run('yy_hi_loop')
    y.ledge, y.trans, y.requests = True, True, []
    y.run('yy_hi_loop')
    check('Q the pull reaches the ledge: his cliff check catches it (CliffCatch 0x72)', y.requests == [(0x72, 1)],
          str(y.requests))
    y.shift(0x72)
    check('Q on the ledge: Highway Star back (mode 0), the slow fall back', y.var(7) == 0.0 and
          (y.run('yy_specials_frame'), y.G('yy_hi_slow_used'))[1] == 0)


class Stage:
    """a Smashville-like stage of one-sided lines (each hit only from its normal's side): the main floor y 0 from -70 to
    70, its walls down to -20, its underside, a passable platform y 30 from -24 to 24"""
    LINES = [(-70.0, 0.0, 70.0, 0.0, 1, False), (70.0, 0.0, 70.0, -20.0, 2, False), (-70.0, -20.0, -70.0, 0.0, 2, False),
             (70.0, -20.0, -70.0, -20.0, 3, False), (-24.0, 30.0, 24.0, 30.0, 1, True)]

    @staticmethod
    def test(x0, y0, x1, y1, solid, lines=None):
        best = None
        dx, dy = x1 - x0, y1 - y0
        for ax, ay, bx, by, kind, passable in (lines or Stage.LINES):
            if passable and solid:
                continue
            ex, ey = bx - ax, by - ay
            nx, ny = -ey, ex                                     # the normal: the line's left side (outward)
            if dx * nx + dy * ny >= 0:
                continue
            den = dx * ey - dy * ex
            if abs(den) < 1e-9:
                continue
            t = ((ax - x0) * ey - (ay - y0) * ex) / den
            u = ((ax - x0) * dy - (ay - y0) * dx) / den
            if 0 <= t <= 1 and 0 <= u <= 1 and (best is None or t < best[0]):
                best = (t, x0 + dx * t, y0 + dy * t, kind)
        return best


def polygon(pts):
    """a closed collision outline (an .lvd's vertices in order, its normals on each line's left) as Stage lines: the kind
    from the normal as the line test gives it (floor ny >= 0.6, ceiling <= -0.6, else wall)"""
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        ex, ey = bx - ax, by - ay
        ln = math.hypot(ex, ey)
        ny = ex / ln
        out.append((ax, ay, bx, by, 1 if ny >= 0.6 else 3 if ny <= -0.6 else 2, False))
    return out


# the melee stages' main collision outlines (XVillage00.lvd / BattleField_f00.lvd COL_00_Floor01, read with tools/lvd.py):
# Smashville's ledges at (-69.05, 0.10) / (70.25, 0.10) on 2.5-unit walls over sloped undersides; Battlefield's at
# (-77.98, 0.11) / (77.96, 0.11) on 1.25-unit walls over its overhang
SMASHVILLE = polygon([(62.49, -14.03), (45.25, -20.48), (-44.05, -20.48), (-55.45, -16.21), (-61.73, -9.96),
                      (-69.05, -2.40), (-69.05, 0.10), (-64.05, 0.10), (-36.23, 0.10), (0.0, 0.10), (36.16, 0.10),
                      (65.25, 0.10), (70.25, 0.10), (70.25, -2.40), (66.01, -9.97)])
BATTLEFIELD = polygon([(2.19, -49.49), (-22.18, -47.09), (-22.18, -33.16), (-31.02, -24.32), (-46.93, -24.32),
                       (-58.80, -19.15), (-77.98, -1.14), (-77.98, 0.11), (-72.98, 0.11), (72.96, 0.11), (77.96, 0.11),
                       (77.96, -1.14), (53.39, -24.32), (44.63, -33.16), (44.63, -47.09), (19.15, -49.49)]) + \
    [(-59.21, 24.23, -24.58, 24.23, 1, True), (-17.21, 47.30, 17.42, 47.30, 1, True), (24.79, 24.23, 59.42, 24.23, 1, True)]


class LumaSp(Luma):
    """Highway Star with the stage line test, his status / damage, hurtbox and attacks"""
    def __init__(self, path, cpath):
        Luma.__init__(self, path, cpath)
        self.status, self.damage, self.hurt, self.lines = 0, 0.0, None, 0
        self.stage = None                                       # Stage.LINES unless set
        self.hit = 0                                            # AttackModule(0x2726, 6) (G9)

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x16 and op == 0 and a[2] == 0x0F0003D4:     # LINE_TEST = Space + 2 x Floors
            self.calls.append((sid, tuple(a)))
            self.lines += 1
            f = self.floats
            r = Stage.test(f[0x0F0003D0], f[0x0F0003D1], f[0x0F0003D2], f[0x0F0003D3], i2f(a[1]) > 2.5, self.stage)
            f[0x0F0003D4] = 1.0 if r else 0.0
            if r:
                f[0x0F0003D6], f[0x0F0003D7], f[0x0F0003D8] = r[1], r[2], float(r[3])
            return 0
        if sid == 0xA:
            self.calls.append((sid, tuple(a)))
            return f2i(math.sqrt(max(i2f(a[1]), 0.0)))
        if sid == 0x18 and op == 0:
            self.calls.append((sid, tuple(a)))
            return self.status
        if sid == 0x25 and op == 0:
            self.calls.append((sid, tuple(a)))
            return f2i(self.damage)
        if sid == 0x2D and op == 0x2710:
            self.hurt = a[1]
        if sid == 0x2E and op == 0x2726:
            self.calls.append((sid, tuple(a)))
            return hit_answer(self.hit, a[1] if len(a) > 1 else 0)    # 2 a hurtbox, 4 a shield (G7 / G9)
        return Luma.sys(self, sid, a)


def hs_special_checks(path, cpath):
    """R: the Stand-on specials, Highway Star's side"""
    def hs(x=0.0, y=0.0, motion=0x0, frame=0.0):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, x=x, y=y, on=1.0, claim=2.0, motion=motion, frame=frame, scale=1.0)
        L.frame()
        return L
    # R the split
    L = hs(10.0, 20.0, 0x260, 20.0)
    L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x260, frame=21.0, scale=1.0, mode=1.0)
    L.frame()
    p0 = L.pos
    L.slot(1, x=60.0, y=0.0, on=1.0, claim=2.0, motion=0x24, frame=3.0, scale=1.0, mode=1.0)
    L.frame()
    check('R split: he stays where he was (Yuya moved away), shown, a hurtbox, his attack at rate 1 (0.8 in the side '
          'special\'s multihit, frames 16 - 38: 1219p; frame %g)' % L.mframe,
          L.pos == p0 and L.vis == 1 and L.hurt == 0 and L.motion == 0x62 and
          abs(L.rate - (SS_MH_RATE if SS_MH[0] <= L.mframe < SS_MH[1] else 1.0)) < 1e-6,
          str((p0, L.pos, L.vis, L.hurt, L.motion, L.rate)))
    check('R split: his attacks not cleared while it runs', L.count(0x2E, (0x2719,)) == 0)
    f0 = L.mframe
    L.mframe = f0 + 19.0
    L.frame()
    check('R split (side special, uncharged): his own travel goes on on his frame (L v 5: 2.5 a frame x 0.1)',
          near(L.pos, (p0[0] + 0.25 * 19.0, p0[1], p0[2])), str((p0, L.pos, f0)))
    L.mframe = f0
    L.ended = True
    L.frame()
    check('R split: his attack over -> VAR_31 2 (Yuya: Stand off)', L.shared(1, 7) == 2.0, str(L.shared(1, 7)))
    L.frame()
    check('R mode 2: no hurtbox, attacks cleared, still where he was', L.hurt == 3 and L.count(0x2E, (0x2719,)) == 1
          and L.pos == p0)
    L.slot(1, x=60.0, y=0.0, on=1.0, claim=2.0, motion=0x0, frame=3.0, scale=1.0, mode=0.0)
    L.frame()
    check('R mode 0 again: with Yuya', near(L.pos, (60.0 + FWD, UP, 0.0)), str(L.pos))
    for what, hit in (('his status changes', 'status'), ('his damage goes up', 'damage')):
        L = hs(10.0, 20.0, 0x260, 20.0)
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x260, frame=21.0, scale=1.0, mode=1.0)
        L.frame()
        if hit == 'status':
            L.status = 0x12
        else:
            L.damage = 6.0
        L.frame()
        check('R split, hit (%s): VAR_31 9, VAR_30 the damage (%g)' % (what, L.damage),
              (L.shared(1, 7), L.shared(1, 6)) == (9.0, L.damage) and L.hurt == 3, str((L.shared(1, 7), L.shared(1, 6))))

    # R bug 1216 G6: the up special's hit (FRAME 19 of his pair; was 26: README "Stand-on tuning") not out while Yuya
    # charges: Yuya's frame goes 0 - 25 and holds on 25 (yy_hi_hold_f) for 40 frames; Highway Star's frame steps by his
    # rate after his MSC, as the game's (capped on 18, yy_hi_pre_last; was 25). 1219p: the charge's pose is frame 20
    # (the pose he held in the flight): the pair stands on 20, and the hit (FRAME 19) is in Float_Var_Compare(VAR_4 > 0.5)
    # (tools/yuya_1219p_acmd.py), his VAR_4 0 all the while (1 from the launch)
    for ym in (0x262, 0x261):
        L = hs(0.0, 0.0, ym, 0.0)                    # Yuya's frame 0 (his publish: the frame at the frame's start)
        L.mframe += L.rate
        top, seq, live = 0.0, [L.mframe], set()
        for k in range(1, 66):
            yf = float(min(k, 25))
            L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=ym, frame=yf, scale=1.0)
            L.frame()
            live.add(L.floats.get(UPB_LIVE, 0.0))
            L.mframe += L.rate or 0.0
            top = max(top, L.mframe)
            seq.append(L.mframe)
        check('R up special (%s, bug 1216 G6; 1219p): before the launch Highway Star\'s pair stands on frame 20 (the '
              'charge\'s pose; highest %g) while Yuya holds 25, its hit not made (his VAR_4 0 every frame)' % (
                  'ground' if ym == 0x262 else 'air', top), top <= 20.0 and seq[-1] == 20.0 and seq[10] == 11.0
              and live == {0.0}, str((top, seq[8:12], seq[24:28], seq[-1], live)))

    # R the up special's travel (Yuya at (x, y): Highway Star starts at his place + (4, 1))
    def travel(x, y, vx, vy, frames=60):
        L = hs(x, y, 0x261, 0.0)                              # before SPA_S_11's offset: (4, 1)
        L.slot(1, x=x, y=y, on=1.0, claim=2.0, motion=0x261, frame=vx, scale=1.0, mode=3.0)
        L.floats[SHARED + 8 + 6] = vy
        trace = []
        for _ in range(frames):
            L.frame()
            trace.append((L.pos, L.shared(1, 7)))
            if L.shared(1, 7) > 4.5:
                break
        return L, trace
    def speed(d):
        """tico.c yy_tv_speed_of (bug 1216 G2): ASBR's M 30 cm per 1/30 s (1.5 units a frame) uncharged - 3 at full
        charge, by the distance's charge"""
        return 1.5 + 1.5 * min(max((d - HI_MIN) / (HI_MAX - HI_MIN), 0.0), 1.0)
    L, tr = travel(0.0, 0.0, 0.0, 40.0)
    n = math.ceil(40.0 / speed(40.0))
    check('R straight up 40 (through the passable platform): %d frames of %.3f (1.5 - 3 by the charge), ends at '
          '(FWD, 41), mode 8 (Stand on: flies back)' % (n, speed(40.0)),
          len(tr) == n and near(tr[-1][0], (FWD, 41.0, 0.0)) and tr[-1][1] == 8.0, str((len(tr), tr[-2:])))
    check('R his flight motion (README "Stand-on tuning"; bug 1216 G2; 1219p): the up special\'s pair 0x92 from frame 20 '
          '(the charge\'s pose), its hit made (VAR_4 1: the launch\'s change to frame 20 runs FRAME 19)',
          L.motion == 0x92 and L.mframe == 20.0 and L.floats.get(UPB_LIVE, 0.0) == 1.0,
          str((L.motion, L.mframe, L.floats.get(UPB_LIVE))))
    check('R in flight: a hurtbox, shown', L.hurt == 0 and L.vis == 1)
    got = []
    for d in (HI_MIN, HI_MAX):
        L, tr = travel(0.0, 60.0, 0.0, d, frames=200)
        got.append((len(tr), round(d / len(tr), 3)))
    check('R (bug 1216 G2; README "Stand-on tuning") uncharged (40; was 33) at ASBR\'s M speed (1.5 a frame: 27 frames), '
          'full (110; was 139.3) at 3 (37 frames; was 47)', got == [(27, 1.481), (37, 2.973)], str(got))
    # the pose over a long flight, the motion's frame stepped by its rate as the game does
    for hm_y, hold, what in ((0x23D, 57.0, 'Stand off: after SPA_04\'s third hit (54 - 56)'),):
        L = hs(0.0, 60.0, hm_y, 0.0)
        L.slot(1, x=0.0, y=60.0, on=1.0 if hm_y == 0x261 else 0.0, claim=2.0, motion=hm_y, frame=0.0, scale=1.0,
               mode=3.0)
        L.floats[SHARED + 8 + 6] = HIO_MAX
        fr, n = [], 0
        while n < 200:
            L.frame()
            fr.append((L.mframe, L.rate, L.shared(1, 7)))
            if L.shared(1, 7) > 4.5:
                break
            L.mframe += L.rate
            n += 1
        L.frame()
        flying = [f for f in fr if f[2] < 4.5]
        check('R the flight\'s pose (bug 1216 G2, %s): rate 1 from its hit frame, then held on %g (rate 0) for the rest of '
              'the flight (%d frames), rate 1 again at its end' % (what, hold, len(flying)),
              max(f[0] for f in flying) == hold and flying[-1][:2] == (hold, 0.0) and
              [f[0] for f in flying[:3]] == [fr[0][0], fr[0][0] + 1.0, fr[0][0] + 2.0] and L.rate == 1.0,
              str((fr[:3], flying[-1], L.rate)))
    # R 1219p ("keep the current pose for Highway Star as the charge pose for Stand on Up special, but make it continue
    # the animation after the release"): Stand on, from the launch the motion plays on from frame 20 at
    # (43.5 - 20) / the flight's frames (its dive over the flight, the hit, removed on 44, live all the way), held on
    # 43.5 if longer; his way back (mode 8) the rest at rate 1, its last frame held (the mock's motion "ends" on 60);
    # once back (mode 6) rate 1 (from 44 at least). Uncharged (40: 26.7 frames) and full (110: 36.7)
    for dist in (HI_MIN, HI_MAX):
        L = hs(0.0, 60.0, 0x261, 0.0)
        L.slot(1, x=0.0, y=60.0, on=1.0, claim=2.0, motion=0x261, frame=0.0, scale=1.0, mode=3.0)
        L.floats[SHARED + 8 + 6] = dist
        fr, n = [], 0
        while n < 300 and L.shared(1, 7) != 6.0:
            L.frame()
            fr.append((L.mframe, L.rate, L.shared(1, 7)))
            L.mframe += L.rate
            if L.mframe >= 60.0:
                L.mframe, L.ended = 60.0, True
            n += 1
        fly = [f for f in fr if f[2] == 4.0]
        back = [f for f in fr if f[2] == 8.0]
        want = (43.5 - 20.0) / (dist / speed(dist))
        check('R the flight\'s pose (Stand on, %g; 1219p): from frame 20 at rate %.3f over the whole flight (%d frames, '
              'up to %.2f, never past 43.5), the way back (%d frames) at rate 1 to the motion\'s end and held there, '
              'rate 1 once back (mode 6)' % (dist, want, len(fly), max(f[0] for f in fly), len(back)),
              fly and back and fly[0][0] == 20.0 and all(abs(f[1] - want) < 1e-4 for f in fly[:-1])
              and max(f[0] for f in fly) <= 43.5 + 1e-4 and max(f[0] for f in fly) > 42.0
              and all(f[1] == (1.0 if f[0] < 60.0 else 0.0) for f in back)
              and fr[-1][1:] == (1.0, 6.0), str((fly[:2], fly[-2:], back[-2:], fr[-1])))
    # R README "Stand-on tuning": his way back to Yuya (mode 8, tico.c yy_ur_step): 4 a frame (x Yuya's size) toward
    # Yuya + (FWD, UP), facing his way, a hurtbox, no hits; there: mode 6 (Yuya ends the up special); the Stand off
    # still mode 6 at the flight's end
    def back_trip(x, y, vx, vy, scale=1.0, yx=None, yy=None, lr=1.0):
        L = hs(x, y, 0x261, 0.0)
        L.slot(1, x=x, y=y, lr=lr, on=1.0, claim=2.0, motion=0x261, frame=vx, scale=scale, mode=3.0)
        L.floats[SHARED + 8 + 6] = vy
        tr = []
        for _ in range(400):
            L.frame()
            if L.shared(1, 7) == 8.0 and yx is not None:
                L.slot(1, x=yx, y=yy, lr=lr, on=1.0, claim=2.0, motion=0x261, frame=vx, scale=scale, mode=8.0)
            tr.append((L.pos, L.shared(1, 7), L.hurt, L.lr))
            if L.shared(1, 7) == 6.0:
                break
        return L, tr
    L, tr = back_trip(0.0, 60.0, 0.0, HI_MAX)
    bk = [t for t in tr if t[1] == 8.0]
    steps = [math.hypot(bk[i + 1][0][0] - bk[i][0][0], bk[i + 1][0][1] - bk[i][0][1]) for i in range(len(bk) - 1)]
    n = math.ceil(HI_MAX / 4.0)
    check('R way back (Stand on, straight up %g): %d frames at 4 a frame down to Yuya + (FWD, UP), then mode 6' % (
          HI_MAX, n), abs(len(bk) - n) <= 1 and all(abs(d - 4.0) < 1e-3 for d in steps[:-1])
          and near(tr[-1][0], (FWD, 60.0 + UP, 0.0)) and tr[-1][1] == 6.0,
          str((len(bk), n, steps[:3], tr[-1])))
    check('R way back: a hurtbox all the way (a hit there is Yuya\'s), no hitbox made', all(t[2] == 0 for t in bk))
    L, tr = back_trip(0.0, 60.0, 0.0, HI_MAX, scale=1.5)
    bk = [t for t in tr if t[1] == 8.0]
    st = [math.hypot(bk[i + 1][0][0] - bk[i][0][0], bk[i + 1][0][1] - bk[i][0][1]) for i in range(len(bk) - 1)]
    check('R way back x Yuya\'s size (1.5): 6 a frame, to Yuya + 1.5 (FWD, UP)',
          all(abs(d - 6.0) < 1e-3 for d in st[:-1]) and near(tr[-1][0], (1.5 * FWD, 60.0 + 1.5 * UP, 0.0)),
          str((st[:3], tr[-1])))
    L, tr = back_trip(0.0, 60.0, 100.0, 0.0, yx=40.0, yy=20.0)
    bk = [t for t in tr if t[1] == 8.0]
    check('R way back to where Yuya is now (he fell / moved: (40, 20)), facing his way back (left), Yuya\'s facing once '
          'there', near(tr[-1][0], (40.0 + FWD, 20.0 + UP, 0.0)) and tr[-1][1] == 6.0 and all(t[3] == -1.0 for t in bk[1:])
          and tr[-1][3] == 1.0, str((tr[-1], [t[3] for t in bk][:3])))
    L.frame()
    check('R back at Yuya (mode 6): he waits there (no hurtbox), no flight', L.hurt == 3 and L.shared(1, 7) == 6.0,
          str((L.hurt, L.shared(1, 7))))
    L = hs(0.0, 60.0, 0x23D, 0.0)
    L.slot(1, x=0.0, y=60.0, on=0.0, claim=2.0, motion=0x23D, frame=0.0, scale=1.0, mode=3.0)
    L.floats[SHARED + 8 + 6] = HIO_MIN
    mds = []
    for _ in range(200):
        L.frame()
        mds.append(L.shared(1, 7))
        if L.shared(1, 7) > 4.5:
            break
    check('R Stand off: the flight ends in mode 6 (no way back)', mds[-1] == 6.0 and 8.0 not in mds, str(mds[-3:]))
    k = math.sqrt(0.5)
    L, tr = travel(0.0, 20.0, 60.0 * k, -60.0 * k)
    end = tr[-1][0]
    check('R aimed down-forward at the ground (60): lands at x FWD + 21, slides on what is left, mode 8 (way back)',
          abs(end[0] - (FWD + 21.0 + 60.0 - 21.0 * math.sqrt(2))) < 1e-3 and abs(end[1]) < 1e-6 and tr[-1][1] == 8.0,
          str(tr[-1]))
    L, tr = travel(0.0, 20.0, 120.0 * k, -120.0 * k)
    check('R the slide off the stage\'s end: a ledge at (70, 0), the stage on its left (mode 7)',
          tr[-1][1] == 7.0 and (L.shared(1, 4), L.shared(1, 6)) == (70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    L, tr = travel(86.0, -11.0, -60.0, 0.0)
    check('R aimed at the stage\'s wall under its top: the wall\'s ledge (70, 0), mode 7',
          tr[-1][1] == 7.0 and (L.shared(1, 4), L.shared(1, 6)) == (70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    L, tr = travel(-86.0, -11.0, 60.0, 0.0)
    check('R the same on the left: ledge (-70, 0), the stage on its right (mode 5)',
          tr[-1][1] == 5.0 and (L.shared(1, 4), L.shared(1, 6)) == (-70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    L, tr = travel(81.0, 1.0, -60.0, 3.0)
    check('R flying over the stage\'s edge just above it: its ledge (70, 0), mode 7',
          tr[-1][1] == 7.0 and (L.shared(1, 4), L.shared(1, 6)) == (70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    L, tr = travel(-86.0, -60.0, 60.0, 0.0)
    check('R a flight that meets nothing: its distance, mode 8 (way back)', tr[-1][1] == 8.0
          and abs(tr[-1][0][0] - (FWD - 26.0)) < 1e-3, str(tr[-1]))
    held = tr[-1][0]
    L.frame()
    check('R at his end he starts back for Yuya (mode 8, a hurtbox, moved toward him)', L.pos != held and L.hurt == 0
          and L.shared(1, 7) == 8.0 and abs(L.pos[0] - (-86.0 + FWD)) < abs(held[0] - (-86.0 + FWD)),
          str((held, L.pos, L.hurt)))
    # R the ledge box (yy_tv_box_*: Yuya's own vanilla ledge box (0, 9, 15, 14) with 0.6 w behind, its bottom at -4)
    got = [L.run(n) for n in ('yy_tv_box_front', 'yy_tv_box_back', 'yy_tv_box_low', 'yy_tv_box_high', 'yy_tv_box_step')]
    check('R ledge box: front 15, behind 9, -4 to 23 over his feet, a probe every 2.5 (x his size)',
          [round(i2f(v), 4) for v in got] == [15.0, 9.0, -4.0, 23.0, 2.5], str(got))

    def stage_travel(stage, x, y, vx, vy, lr=1.0, scale=1.0, frames=80):
        L = hs(x, y, 0x261, 0.0)
        L.stage = stage
        L.slot(1, x=x, y=y, lr=lr, on=1.0, claim=2.0, motion=0x261, frame=vx, scale=scale, mode=3.0)
        L.floats[SHARED + 8 + 6] = vy
        trace = []
        for _ in range(frames):
            L.frame()
            trace.append((L.pos, L.shared(1, 7)))
            if L.shared(1, 7) > 4.5:
                break
        return L, trace

    def ledge_of(L, tr):
        return tr[-1][1], round(L.shared(1, 4), 2), round(L.shared(1, 6), 2)
    k = math.sqrt(0.5)
    cases = [
        ('Smashville, aimed up-left at the right ledge from off-stage below', SMASHVILLE, (95.0, -30.0, -60 * k, 60 * k),
         (7.0, 70.25, 0.1)),
        ('Smashville, aimed left at the sloped underside under the right ledge (a ceiling line: phase 4 stopped)',
         SMASHVILLE, (80.0, -12.0, -60.0, 0.0), (7.0, 70.25, 0.1)),
        ('Smashville, aimed right at the left ledge\'s 2.5-unit wall', SMASHVILLE, (-90.0, -2.0, 60.0, 0.0),
         (5.0, -69.05, 0.1)),
        ('Smashville, aimed straight up beside the left ledge, 10 out', SMASHVILLE, (-83.0, -40.0, 0.0, 60.0),
         (5.0, -69.05, 0.1)),
        ('Battlefield, aimed up-right at the left ledge from off-stage below', BATTLEFIELD,
         (-100.0, -30.0, 60 * k, 60 * k), (5.0, -77.98, 0.11)),
        ('Battlefield, aimed at its overhang under the right ledge (phase 4 stopped there)', BATTLEFIELD,
         (85.0, -20.0, -60.0, 0.0), (7.0, 77.96, 0.11)),
        ('Battlefield, aimed left flying 3 over the right ledge', BATTLEFIELD, (95.0, 2.0, -60.0, 0.0),
         (7.0, 77.96, 0.11))]
    for what, stg, (x, y, vx, vy), want in cases:
        L, tr = stage_travel(stg, x, y, vx, vy, lr=-1.0 if vx < 0 else 1.0)
        check('R ledge box: %s: its ledge %s' % (what, str(want)), ledge_of(L, tr) == want, str((ledge_of(L, tr),
              tr[-1])))
    for what, stg, (x, y, vx, vy) in (
            ('Smashville, straight up under the stage\'s middle (through the stage)', SMASHVILLE, (0.0, -40.0, 0.0, 60.0)),
            ('Battlefield, up into the overhang under its middle', BATTLEFIELD, (-40.0, -45.0, 0.0, 60.0)),
            ('Smashville, from far below: straight up 30 out of reach under the ledge', SMASHVILLE,
             (74.0, -90.0, 0.0, 40.0)),
            ('Battlefield, over the stage flying right just over its floor (no ledge from above the stage)',
             BATTLEFIELD, (0.0, 1.0, 60.0, 0.0))):
        L, tr = stage_travel(stg, x, y, vx, vy)
        check('R ledge box: %s: no ledge (mode 8: the way back)' % what, tr[-1][1] == 8.0,
              str((ledge_of(L, tr), tr[-1])))
    L = hs(0.0, 0.0, 0x261, 25.0)
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x261, frame=0.0, scale=1.0, mode=3.0)
    L.floats[SHARED + 8 + 6] = 100.0
    L.frame()
    L.frame()
    L.damage = 4.0
    L.frame()
    check('R hit in flight: VAR_31 9, VAR_30 4', (L.shared(1, 7), L.shared(1, 6)) == (9.0, 4.0))
    # R the command grab's travel: SPA_S_13's 90 forward over game 17.39 - 27.83, back over 53.83 - 60.08
    got = []
    for f in (10.0, 27.83, 40.0, 60.08):
        L = hs(10.0, 20.0, 0x25E, f)
        got.append(round(L.pos[0] - 10.0, 3))
    want = [round(math.hypot(40.0, 50.0) / 10, 3), round(math.hypot(130.0, 50.0) / 10, 3)]
    check('R command grab: Highway Star goes 9 forward (90 x 0.1) and back', got == [want[0], want[1], want[1], want[0]],
          str(got))

# ---------------------------------------------------------------------------------------------------------------
# The Stand-off specials (fighters/yuya/README.md "Stand-off specials")
FN_HOLD, FN_MAX, FN_DIST = 29.0, 60, 40.0          # yuya.c yy_fn_hold_f / yy_fn_charge_max / yy_fn_dist
FN_TAP = 11                                        # yy_fn_tap_f
FN_FIRST = {0x215: 18, 0x21D: 24, 0x225: 18}       # yy_fn_first_hit: ASBR's command list, startup L / M / H
FN_CLIP_HIT = {0x215: 21.0, 0x21D: 29.0, 0x225: 21.0}   # yy_fn_clip_hit: the release clips' own first hit
FS_HOLD, FS_SPAWN, FS_MIN, FS_MAX = 22.0, 23.0, 13.0, 69.6   # yy_fs_*
FL_SPAWN = 14.0                                    # yy_fl_spawn
DR_EVERY = 20                                      # yuya.c yy_dr_every
# yy_dr_tick / yy_dr_heal_tick: 4fgm01_constParam AbsorbLifeDamage / AbsorbLifeRecover 0.2 health a tick (1/30 s),
# x 0.4 (DMG_K) a Smash %, x DR_EVERY / 2 ticks: 0.8 % a tick of 20 frames; no time limit (yy_dr_frames 0)
DR_TICK = DR_HEAL = 0.2 * 0.4 * DR_EVERY / 2.0
# gray health (yy_gr_*): 4fgm01_constParam AbsorbRecoverDelay 90 ticks = 180 frames after the last tick, then 2.3.3's
# common rate (0cmn01_constParam cureLifeRecoverValue 1 health a tick) x 0.4 / 2 = 0.2 % a frame
GR_DELAY, GR_RATE = 180, 1.0 * 0.4 / 2.0
HUD = 0x0F000310                                   # VAR_16 - VAR_19: effect frame, victim slot + 1, tick 0.1 %, gray
DH_LEN = 50                                        # yy_dh_len: btl_absorption_hhg_01's 25 anm frames x 2
HIO_HOLD, HIO_MIN = 24.0, 23.5                     # yy_hio_*
FD_SPEED, FD_TRAIL = 1.5, 6                        # tico.c yy_fd_*: 4fgm_skl_spa01_bullet Velocity 30 cm / tick
FD_LEAP_X, FD_LEAP_V, FD_LEAP_N = 15.0, 1.25, 14   # CLOSE_TO_TARGET_HORIZONAL 150, action 1 Velocity 25, 7 ticks
FD_DROP, FD_GRAV = 0.75, 0.05                      # action 2 Velocity 15, Gravity 2
FD_SPINE, FD_AIM_UP = 8.0, 2.0                     # the aim: spine stand-in + InductiveOffset_Z 20 cm
FD_HIT_Y0, FD_HIT_Y1 = 4.0, 12.0                  # the arrival's box over the victim's feet (tico.c yy_fd_hit_y0 / _y1)
FP_TILT, FP_UP_AIM = 25.0, 46.0                    # tico.c yy_fp_tilt / yy_fp_up_aim (yuya_fx.py FOOT_TILT)
FS_LIFE = 30.0                                     # tico.c yy_fs_life: spa02's 5 + 5 x 2 ticks
FS_WALK, FS_PATH_FROM, FS_PATH_END = 16.0, 9.0, 25.0   # tico.c yy_fs_walk / _path_from / _path_end (report 2026-12-18:
                          # the side's stomps walk on from their place, first to last stomp)
FN_LEN = 12.0                                      # tico.c yy_fn_len: the neutral's travel uncharged (report 2026-12-18)
FOOT_LIFE = {0x34A002E: 13, 0x34A003E: 13, 0x34A002F: 40}   # yuya_fx.py VOLLEY_LIFE / FOOTSOLE_LIFE (one-shot models)
DRAIN_PRINT = 0x34A002F   # the down special's prints (EffYuyaFootSole), killed when the Stand comes on
DRAIN_MARK = 0x34A003F    # 1219l: the drain's mark on the victim (EffYuyaDrainMark), a world request popped each tick
FN_PATH = {0x215: (20.0, 36.0), 0x21D: (28.0, 44.0), 0x225: (20.0, 36.0)}   # tico.c yy_fn_path_from / _to (G5)
FV_FLY = 10                                        # tico.c yy_fv_fly / yuya_fx.py VOLLEY_FLY (report 2026-12-19)
SLOTIN = 0x0F000100                                # slot input / state vars: + 0x20 (slot + 3) + quantity


def i2f_g(v):
    """an MSC float global (the VM keeps its bits)"""
    return i2f(v) if isinstance(v, int) else v


def gray_checks(path, cpath, drain):
    """U gray health (yy_gray_frame) and the HUD's values (yy_hud_frame, VAR_16 - VAR_19)"""
    def close(a, b):
        return abs(a - b) < 1e-3

    def frames(y, k, hit_at=None, own_add=None):
        """k more frames with the drain over (mode 0); a list of (his %, gray, VAR_16 - 19) after each"""
        out = []
        for f in range(k):
            if own_add is not None and f == own_add[0]:
                y.own += own_add[1]
            if hit_at is not None and f == hit_at:
                y.gset('global4', 0x45)
            y.calls = []
            y.run('func_82')
            out.append((y.own, gr(y), tuple(y.floats.get(HUD + i, 0.0) for i in range(4))))
        return out

    def gr(y):
        return i2f_g(y.G('yy_gr'))

    def ended(n_ticks, own=10.0):
        y, _d, _f = drain(n_ticks * DR_EVERY, own=own)
        y.floats[VAR + 7], y.floats[VAR + 6] = 0.0, 0.0           # the drain over (e.g. Highway Star cleared)
        return y
    # gray accrues a tick at a time, his % unchanged
    y, _d, _f = drain(3 * DR_EVERY)
    check('U gray: +%.2g a tick (3 ticks: %.2g), his %% still 10, no DamageModule' % (DR_HEAL, 3 * DR_HEAL),
          close(gr(y), 3 * DR_HEAL) and close(y.own, 10.0) and y.damage_added == [], str((gr(y), y.own)))
    # nothing before the delay, then the rate
    y = ended(3)
    tr = frames(y, GR_DELAY + 20)
    before = tr[GR_DELAY - 1]                               # drain() ends on a tick frame
    first = next(i for i, t in enumerate(tr) if t[0] < 10.0 - 1e-6)
    steps = [round(tr[i][0] - tr[i + 1][0], 4) for i in range(first, first + 5)]
    check('U gray: nothing back for %d frames after the last tick (frame %d of the wait: %% 10, gray %.2g), then %.2g %% '
          'a frame (2.3.3: the common cureLifeRecoverValue 1 a tick x 0.4 / 2) into his %%' % (
              GR_DELAY, GR_DELAY, 3 * DR_HEAL, GR_RATE),
          close(before[0], 10.0) and close(before[1], 3 * DR_HEAL) and first == GR_DELAY and
          all(close(d, GR_RATE) for d in steps), str((before, first, steps)))
    check('U gray: all of it back (10 - %.2g = %.2g), gray 0, VAR_19 0' % (3 * DR_HEAL, 10 - 3 * DR_HEAL),
          close(tr[-1][0], 10.0 - 3 * DR_HEAL) and tr[-1][1] == 0 and tr[-1][2][3] == 0.0, str(tr[-1]))
    # a hit loses it: his % rising, or a hit status
    y = ended(3)
    tr = frames(y, GR_DELAY + 20, own_add=(30, 5.0))
    check('U gray: lost when he is hit (his % up by 5 on wait frame 30): gray 0, VAR_19 0, his % 15, nothing back',
          tr[30][1] == 0 and tr[30][2][3] == 0.0 and close(tr[-1][0], 15.0), str((tr[29], tr[30], tr[-1])))
    y = ended(3)
    tr = frames(y, 40, hit_at=10)
    check('U gray: lost in a hit status (flinch 0x45, no damage change)', tr[10][1] == 0 and tr[9][1] > 0,
          str((tr[9], tr[10])))
    # bug 1216 G4: DamageModule 9 is deferred in the game (v288 0x02C22E94 adds to the damage entry's pending +0xC4;
    # the damage update 0x02C220EC puts it into his % later, not every frame). Mocked: the pending heal lands only on
    # the update's frames (every frame before the MSC; every other frame; every third)
    got = []
    for every in (1, 2, 3):
        y = ended(3)
        y.defer = True
        for f in range(GR_DELAY + 60):
            if f % every == 0:
                y.own += y.pending
                y.pending = 0.0
            y.run('func_82')
        y.own += y.pending
        got.append((every, round(y.own, 4), round(gr(y), 4)))
    check('U gray (bug 1216 G4): with the heal landing late (on the damage update\'s frames: every 1 / 2 / 3 frames) all '
          'of it still comes back (10 - %.2g = %.2g, gray 0); phase 4 lost it after one step (0.2)' % (
              3 * DR_HEAL, 10 - 3 * DR_HEAL),
          all(close(g[1], 10.0 - 3 * DR_HEAL) and g[2] == 0 for g in got), str(got))
    y = ended(3)
    y.defer = True
    tr = []
    for f in range(GR_DELAY + 40):
        if f % 2 == 0:
            y.own += y.pending
            y.pending = 0.0
        if f == GR_DELAY + 10:
            y.own += 5.0
        y.run('func_82')
        tr.append(gr(y))
    k = GR_DELAY + 10
    check('U gray (bug 1216 G4): a hit while it comes back (his %% up 5, wait frame %d) is still seen with the late '
          'heal: gray lost' % k, 0 < tr[k - 1] < 3 * DR_HEAL and tr[k] == 0 and tr[-1] == 0, str(tr[k - 2:k + 2]))
    y = ended(3)
    y.shift(0xB1)
    tr = frames(y, 2)
    check('U gray: lost on his KO (Dead 0xB1)', tr[-1][1] == 0 and tr[-1][2][3] == 0.0, str(tr[-1]))
    y = ended(3)
    y.own = 1.0
    tr = frames(y, 1)
    check('U gray: never more than his % (1 % left: gray 1)', close(tr[0][1], 1.0), str(tr[0]))
    y = ended(3, own=1.0)
    check('U gray at a low %: capped at it (1 %: gray 1, not 2.4)', close(gr(y), 1.0), str(gr(y)))
    # a recovery past the delay while the drain still ticks: each tick restarts the delay
    y, _d, _f = drain(GR_DELAY + 3 * DR_EVERY)
    check('U gray: each tick restarts the delay: nothing back while the drain runs', y.damage_added == [] and
          close(gr(y), (GR_DELAY + 3 * DR_EVERY) // DR_EVERY * DR_HEAL), str((y.damage_added[:3], gr(y))))
    # the HUD values on each tick
    y, _d, _f = drain(DR_EVERY)
    v = tuple(y.floats.get(HUD + i, 0.0) for i in range(4))
    check('U HUD on a tick (slot 2 drained): VAR_16 1 (the effect\'s first frame), VAR_17 3 (slot + 1), VAR_18 8 '
          '(+0.8 %), VAR_19 8 (his -0.8 % gray)', v == (1.0, 3.0, 8.0, 8.0), str(v))
    seq = []
    y = spec_yuya(path, cpath, on=0.0)
    y.own = 10.0
    s = 2
    y.floats[POS + 4 * s + 3] = 1.0
    y.floats[SLOTIN + 0x20 * (s + 3) + 0x17] = 50.0
    y.floats[VAR + 7], y.floats[VAR + 6] = 13.0, float(s)
    for f in range(1, 4 * DR_EVERY + 1):
        y.run('func_82')
        seq.append(y.floats.get(HUD, 0.0))
    st = [i + 1 for i in range(len(seq)) if seq[i] == 1.0]
    check('U HUD: the effect starts on the first tick (frame %d), plays %d frames, then again at once while ticks '
          'landed meanwhile (VAR_16 1 on frames %s)' % (DR_EVERY, DH_LEN, [DR_EVERY, DR_EVERY + DH_LEN]),
          st[:1] == [DR_EVERY] and seq[DR_EVERY - 1:DR_EVERY + DH_LEN - 1] == [float(k) for k in range(1, DH_LEN + 1)],
          str(st))
    y.floats[VAR + 7] = 0.0                                 # the drain over: the effect plays out, not again
    seq = []
    for f in range(2 * DH_LEN):
        y.run('func_82')
        seq.append((y.floats.get(HUD, 0.0), y.floats.get(HUD + 1, 0.0), y.floats.get(HUD + 2, 0.0)))
    last = max(i for i, t in enumerate(seq) if t[0] > 0)
    check('U HUD: the drain over: the effect plays out its %d frames once, then VAR_16 / 17 / 18 0' % DH_LEN,
          seq[last][0] == float(DH_LEN) and all(t == (0.0, 0.0, 0.0) for t in seq[last + 1:]) and last < DH_LEN,
          str((last, seq[last], seq[-1])))
    # writes only on a change (the Stand-on frames write nothing new: W)
    y = spec_yuya(path, cpath, on=1.0)
    y.calls = []
    for _ in range(5):
        y.run('func_82')
    w = [c for c in y.calls if c[0] == 0x16 and c[1][:1] == (0,) and HUD <= c[1][2] < HUD + 4]
    check('U HUD: nothing written while there is nothing to show (VAR_16 - 19 written only on a change)', w == [],
          str(w))


def standoff_checks(path, cpath):
    """U: the Stand-off specials, Yuya's side"""
    # U neutral
    y = spec_yuya(path, cpath, on=0.0)
    y.floats[VAR + 7] = 12.0
    y.calls = []
    r = y.run('func_2259')
    check('U neutral pre, Stand off: the footprints\' status setup (StatusModule 5 as the Stand-on one), not her '
          'Luma redirect', r == 0 and y.count(0x18, (0x5,)) == 1 and not y.requests, str((r, y.requests)))
    y.held = {1}
    y.run('func_2260')
    check('U neutral, Stand off: SpecialN 0x211 (spa_03), a running footprint mode ended (VAR_31 0)',
          y.motion == 0x211 and y.var(7) == 0.0, str((hex(y.motion), y.var(7))))

    def neutral(held, stick_y, air=False, frames=200):
        """the status frame by frame (status frame 1: the main, whose func_78 runs the loop once; then the motion
        advanced by its rate before each loop); special held for HELD status frames. (y, first hit's status frame or
        None, (release's status frame, entered frame), trace [(t, motion, frame, rate)])"""
        y = spec_yuya(path, cpath, on=0.0, air=air)
        y.gset('global32', f2i(stick_y))
        y.held = {1} if held >= 1 else set()
        trace, rel, hit = [], None, None
        for t in range(1, frames + 1):
            if t > held:
                y.held = set()
            if t == 1:
                y.run('func_2260')
            else:
                y.mframe += y.mrate or 0.0
                y.run('yy_fn_loop')
            trace.append((t, y.motion, round(y.mframe, 3), y.mrate))
            if y.motion in FN_CLIP_HIT:
                if rel is None:
                    rel = (t, y.mframe)
                if y.mframe >= FN_CLIP_HIT[y.motion] - 1 - 1e-6:
                    hit = t
                    break
        return y, hit, rel, trace
    got = []
    for sy, want in ((0.8, 0x215), (0.0, 0x21D), (0.3, 0x21D), (-0.8, 0x225)):
        y, hit, rel, tr = neutral(20, sy)
        got.append((hex(y.motion), y.motion == want, y.mrate))
    check('U neutral release by the stick: up 0x215 (spa_03_01), neutral / slight 0x21D (spa_03_02), down 0x225 '
          '(spa_03_03, crouching), at rate 1', all(g[1] and g[2] == 1.0 for g in got), str(got))
    got, ok = [], True
    for m, sy in ((0x215, 0.8), (0x21D, 0.0), (0x225, -0.8)):
        for held in (0, 1, 2, 5, FN_TAP):
            for air in (False, True):
                y, hit, rel, tr = neutral(held, sy, air=air)
                got.append((hex(m), held, air, hit))
                ok = ok and hit == FN_FIRST[m] and y.G('yy_fn_c') == 0
    check('U neutral uncharged (special up on status frame 1 / 2 / 3 / 6 / %d, ground and air): the first hit on ASBR\'s '
          'startup, up %d, forward %d, low %d (command list L / M / H)' % (FN_TAP, FN_FIRST[0x215], FN_FIRST[0x21D],
                                                                           FN_FIRST[0x225]), ok, str(got))
    got = [neutral(h, 0.0)[2] for h in (0, 1)]
    check('U neutral tapped: released on the frame special is up (status frame 1 / 2: no wait for the start), entered '
          'at its frame %g / %g (clip hit 29 - 1 - first hit 24 + the frame)' % (
              FN_CLIP_HIT[0x21D] - FN_FIRST[0x21D], FN_CLIP_HIT[0x21D] - FN_FIRST[0x21D] + 1),
          got == [(1, FN_CLIP_HIT[0x21D] - FN_FIRST[0x21D]), (2, FN_CLIP_HIT[0x21D] - FN_FIRST[0x21D] + 1)], str(got))
    y, hit, rel, tr = neutral(40, 0.0)
    start = [f for t, mo, f, r in tr if mo == 0x211]
    held_fr = [(f, r) for t, mo, f, r in tr if mo == 0x211 and t > FN_TAP + 1]
    check('U neutral held: the start (0x211) at x %.3f to its frame %g by status frame %d, then held there (rate 0) '
          'while special is held' % (FN_HOLD / FN_TAP, FN_HOLD, FN_TAP + 1),
          abs(start[FN_TAP] - FN_HOLD) < 1e-3 and all(fr == (FN_HOLD, 0.0) for fr in held_fr) and
          y.G('yy_fn_c') == 40 - FN_TAP - 1 + 1, str((start[:3], start[FN_TAP - 1:FN_TAP + 2], y.G('yy_fn_c'))))
    check('U neutral released from the hold: its first hit %d frames after the let-go (forward: first hit - tap - 1)'
          % (FN_FIRST[0x21D] - FN_TAP - 1), rel[0] == 41 and hit == 41 + FN_FIRST[0x21D] - FN_TAP - 1,
          str((rel, hit)))
    y.run('func_82')
    c = 40 - FN_TAP
    check('U neutral: its charge in VAR_27\'s fraction (0x21D + %d / 60)' % c,
          abs(y.var(3) - (0x21D + c / 60.0)) < 1e-4, str(y.var(3)))
    got = []
    for m, sy in ((0x215, 0.8), (0x21D, 0.0), (0x225, -0.8)):
        y, hit, rel, tr = neutral(300, sy, air=True, frames=300)
        y.run('func_82')
        got.append((hex(m), y.G('yy_fn_c'), rel[0], hit, round(y.var(3) - m, 3)))
    check('U neutral held past the full charge (in the air): released by itself after %d frames of charge, the first '
          'hit (up / forward / low) %s, VAR_27 + 0.999' % (FN_MAX, [FN_TAP + 1 + FN_MAX + FN_FIRST[m] - FN_TAP - 1
                                                                     for m in (0x215, 0x21D, 0x225)]),
          [g[1:4] for g in got] == [(FN_MAX, FN_TAP + 1 + FN_MAX, FN_TAP + 1 + FN_MAX + FN_FIRST[m] - FN_TAP - 1)
                                    for m in (0x215, 0x21D, 0x225)] and all(g[4] == 0.999 for g in got), str(got))
    y, hit, rel, tr = neutral(3, 0.0)
    y.run('func_82')
    check('U neutral let go early: uncharged (VAR_27 0x21D)', y.motion == 0x21D and y.G('yy_fn_c') == 0 and
          y.var(3) == float(0x21D), str((hex(y.motion), y.var(3))))
    y.requests = []
    y.mframe = 30.0
    y.run('yy_fn_loop')
    check('U neutral release: plays to its end (no interruption before)', y.requests == [], str(y.requests))
    y = spec_yuya(path, cpath, on=1.0)
    y.motion = 0x215
    y.run('func_82')
    check('U Stand on: VAR_27 carries no neutral charge (0x215 is never a Stand-on motion)', y.var(3) == float(0x215))

    # U side
    def side(held, lr=1.0, air=False):
        y = spec_yuya(path, cpath, on=0.0, air=air)
        y.lr, y.px, y.py = lr, 10.0, 5.0
        y.run('func_2277')
        check_m = y.motion
        y.held = {1}
        y.mframe, y.mrate = FS_HOLD, 1.0
        for _ in range(held):
            y.run('yy_fs_loop')
        y.held = set()
        y.run('yy_fs_loop')
        rate = y.mrate
        y.mframe = FS_SPAWN
        y.run('yy_fs_loop')
        return y, check_m, rate
    got = []
    for held, lr in ((0, 1.0), (30, 1.0), (90, -1.0)):
        y, m0, rate = side(held, lr)
        d = FS_MIN + (FS_MAX - FS_MIN) * min(held, 60) / 60.0
        got.append((m0 == 0x231, rate == 1.0, int(y.var(7)), round(y.var(4) - 10.0, 3), y.var(6),
                    round(lr * d, 3)))
    check('U side: SpecialS 0x231, held on %g, on frame %g the footprints sent (mode 11) %g - %g ahead by the charge '
          '(none / half / full, facing left)' % (FS_HOLD, FS_SPAWN, FS_MIN, FS_MAX),
          all(g[0] and g[1] and g[2] == 11 and g[3] == g[5] and g[4] == 5.0 for g in got), str(got))
    y, _m, _r = side(0)
    k1 = y.var(7)
    y.run('func_2277')
    y.mframe = FS_SPAWN
    y.run('yy_fs_loop')
    check('U side again: a new footprint mode value (11 / 11.25 in turn: Highway Star starts it anew)',
          {k1, y.var(7)} == {11.0, 11.25}, str((k1, y.var(7))))
    y.shift(0)
    y.shift(0xE)
    check('U the footprints outlive Yuya\'s status changes (Wait, Fall)', y.var(7) in (11.0, 11.25))
    y.floats[VAR + 7] = 19.0
    y.run('func_82')
    check('U Highway Star done (mode 19): back to 0', y.var(7) == 0.0)
    y.floats[VAR + 7] = 11.0
    y.shift(0x45)
    check('U Yuya hit: his footprints gone (mode 0)', y.var(7) == 0.0)
    y.shift(0)
    y.floats[VAR + 7] = 12.0
    y.floats[VAR] = 1.0
    y.run('func_82')
    check('U the Stand turned on: the footprints gone (mode 0)', y.var(7) == 0.0)
    y.floats[VAR] = 0.0
    y.floats[VAR + 7] = 12.0
    y.shift(0xB1)
    check('U KO: gone', y.var(7) == 0.0)

    # U down
    for air, lr, m in ((False, 1.0, 0x249), (True, -1.0, 0x24D)):
        y = spec_yuya(path, cpath, on=0.0, air=air)
        y.lr, y.px, y.py = lr, 10.0, 5.0
        y.floats[VAR + 5] = 1.15
        y.calls = []
        y.run('func_2298')
        check('U down (%s): SpecialLw 0x%X, the runner sent %g x his size ahead (mode 12), no gravity field' %
              ('air' if air else 'ground', m, FL_SPAWN), y.motion == m and int(y.var(7)) == 12 and
              abs(y.var(4) - (10.0 + lr * FL_SPAWN * 1.15)) < 1e-4 and y.var(6) == 5.0 and y.count(0x20, (0x2710,)) == 0,
              str((hex(y.motion), y.var(4), y.var(6), y.var(7))))
    # report 2026-12-18: only the side special's place depends on the charge; the down special's start never does
    starts = []
    for held in (0, 30, 90):
        y = spec_yuya(path, cpath, on=0.0)
        y.lr, y.px, y.py = 1.0, 10.0, 5.0
        y.floats[VAR + 5] = 1.15
        y.held = {1}
        y.run('func_2298')
        for _ in range(held):
            y.run('yy_fl_loop')
        y.held = set()
        y.run('yy_fl_loop')
        starts.append((round(y.var(4), 4), y.var(6)))
    check('U down: no charge: special held 0 / 30 / 90 frames sends the runner from the same start (%g x his size ahead)'
          % FL_SPAWN, len(set(starts)) == 1 and abs(starts[0][0] - (10.0 + FL_SPAWN * 1.15)) < 1e-4, str(starts))
    # U the drain
    def drain(frames, own=10.0, inv=False, ko_at=None, heal_have=True):
        y = spec_yuya(path, cpath, on=0.0)
        y.own = own
        s = 2
        y.floats[POS + 4 * s + 3] = 1.0
        y.floats[POS + 4 * s], y.floats[POS + 4 * s + 1] = 30.0, 0.0
        y.floats[SLOTIN + 0x20 * (s + 3) + 0x17] = 50.0
        if inv:
            y.floats[SLOTIN + 0x20 * (s + 3) + 0x1B] = 3.0
        y.floats[VAR + 7], y.floats[VAR + 6] = 13.0, float(s)
        fx = 0
        for f in range(frames):
            if ko_at is not None and f == ko_at:
                y.floats[KIND + 8 * (s + 3) + 2] = float(0xB1)
            y.calls = []
            y.run('func_82')
            fx += y.count(0x1C, (0x3, DRAIN_MARK))
        return y, y.floats[SLOTIN + 0x20 * (s + 3) + 0x17], fx
    def close(a, b):
        return abs(a - b) < 1e-3

    y, dmg, fx = drain(180)
    n = 180 // DR_EVERY
    check('U drain: %.2g%% every %d frames (ASBR 0.2 health a tick x 0.4), %d ticks in 180 frames (50 -> %g), Yuya '
          'gains %.2g gray a tick (%.2g in all, his %% not lowered yet: the delay runs from the last tick), the mark '
          'on the victim made on the first frame and again (its pop) each tick, the mode on' % (DR_TICK, DR_EVERY, n, 50 + n * DR_TICK, DR_HEAL, n * DR_HEAL),
          close(dmg, 50 + n * DR_TICK) and y.damage_added == [] and close(i2f_g(y.G('yy_gr')), n * DR_HEAL) and
          close(y.own, 10.0) and fx == n + 1 and y.var(7) == 13.0,
          str((dmg, y.damage_added, i2f_g(y.G('yy_gr')), fx, y.var(7))))
    y, dmg, fx = drain(1200)
    n = 1200 // DR_EVERY
    check('U drain: no time limit (ASBR\'s ailment has none): 1200 frames, %d ticks, still on' % n,
          close(dmg, 50 + n * DR_TICK) and fx == n + 1 and y.var(7) == 13.0, str((dmg, fx, y.var(7))))
    # 1219l (the user: "down special ... don't attach"): the drain's mark is a WORLD request (EffectModule 0x3) on the
    # victim's chest moved there by its handle (0x17) every frame. Before, it was a bone request (0x272C) moved by
    # 0x17, which the game places in the bone's frame (docs/native-notes.md, Sephiroth test 65): it drifted off and the
    # victim showed nothing; and each tick left a print (0x34A002F) where his feet were, hanging in the air
    y, dmg, fx = drain(DR_EVERY)
    bone = [c[1] for c in y.calls if c[0] == 0x1C and c[1][:1] in ((0x272C,), (0x2730,))]
    pr = y.count(0x1C, (0x3, DRAIN_PRINT))
    h = y.G('yy_dm_h')
    sc = y.var(5) if y.var(5) > 0.3 else 1.0
    check('U drain (1219l): no print left at the victim\'s feet on a tick (0x34A002F), no bone request; the mark '
          'popped there instead: a world request (0x3) of 0x34A003F, size %g x Yuya\'s size, on his chest (30, %g, 0)'
          % (1.0, 9.0 * sc), pr == 0 and not bone and y.fx.get(h) == DRAIN_MARK and y.fxop.get(h) == 0x3 and
          near(y.fxpos.get(h, (0, 0, 0)), (30.0, 9.0 * sc, 0.0)) and abs(y.fxsize.get(h, 0) - sc) < 1e-4,
          str((pr, bone, h, y.fx.get(h), y.fxop.get(h), y.fxpos.get(h), y.fxsize.get(h), sc)))
    y, dmg, fx = drain(1)
    allmk, moved, bone = 0, [], 0
    for f in range(DR_EVERY - 2):                     # frames 2 .. DR_EVERY - 1: no tick, the victim walking
        s = 2
        y.floats[POS + 4 * s], y.floats[POS + 4 * s + 1] = 30.0 + f, 2.0 * f
        y.calls = []
        y.run('func_82')
        allmk += y.count(0x1C, (0x3, DRAIN_MARK))
        bone += sum(1 for c in y.calls if c[0] == 0x1C and c[1][:1] in ((0x272C,), (0x2730,)))
        moved.append(near(y.fxpos.get(y.G('yy_dm_h'), (0, 0, 0)), (30.0 + f, 2.0 * f + 9.0 * sc, 0.0)))
    h = y.G('yy_dm_h')
    alive = y.fx.get(h) == DRAIN_MARK
    y.fx.pop(h, None)                                   # the clear-all
    y.calls = []
    y.run('func_82')
    remade = y.count(0x1C, (0x3, DRAIN_MARK))
    h2 = y.G('yy_dm_h')
    y.shift(0x45)                                       # Yuya hit: over
    y.calls = []
    y.run('func_82')
    end_ok = h2 not in y.fx and y.G('yy_dm_h') == 0 and y.count(0x1C, (0x17,)) == 0
    y2, _d, _f = drain(45, ko_at=30)
    ko_ok = y2.G('yy_dm_h') == 0 and not any(i == DRAIN_MARK for i in y2.fx.values())
    check('U drain (1219l): the mark follows the victim (moved onto his chest by its handle every frame, no new '
          'request between ticks, never a bone request), made again after a clear-all, ended by its handle when Yuya '
          'is hit (no move after) and when the victim is KO\'d',
          allmk == 0 and bone == 0 and all(moved) and alive and remade == 1 and h2 != h and end_ok and ko_ok,
          str((allmk, bone, moved, alive, remade, h, h2, end_ok, ko_ok)))
    y, dmg, fx = drain(180, own=0.0)
    check('U drain at 0%: nothing to heal (no gray, no negative damage)', y.damage_added == [] and
          i2f_g(y.G('yy_gr')) == 0 and close(dmg, 50 + 9 * DR_TICK), str((y.damage_added, y.G('yy_gr'))))
    gray_checks(path, cpath, drain)
    y, dmg, fx = drain(60, inv=True)
    check('U drain: the victim intangible: no tick lands', dmg == 50.0 and y.damage_added == [], str(dmg))
    y, dmg, fx = drain(45, ko_at=30)
    check('U drain: the victim KO\'d: over (mode 0) after the tick before (1)', close(dmg, 50 + DR_TICK) and
          y.var(7) == 0.0, str((dmg, y.var(7))))
    y, dmg, fx = drain(25)
    y.shift(0x45)
    check('U drain: Yuya hit: over (mode 0)', y.var(7) == 0.0)
    # Yuya hit while the footprints cling (mode 13): no tick on the hit's frame or after, whichever way the hit
    # arrives: its status change first (func_80: the mode ended), or the frame's func_82 already in the hit status
    got = []
    for way in ('shift', 'status'):
        y, dmg0, fx = drain(2 * DR_EVERY - 1)          # the next tick is due on the next frame
        heal0 = list(y.damage_added)
        if way == 'shift':
            y.shift(0x45)
        else:
            y.gset('global4', 0x45)
        s = 2
        fx = 0
        for _ in range(3 * DR_EVERY):
            y.calls = []
            y.run('func_82')
            fx += y.count(0x1C, (0x3, DRAIN_MARK))
        dmg = y.floats[SLOTIN + 0x20 * (s + 3) + 0x17]
        got.append((way, close(dmg0, 50 + DR_TICK), dmg == dmg0, y.damage_added == heal0, fx, y.var(7)))
    check('U drain: Yuya hit while clinging (mode 13): the drain stops on that frame (the tick due then and every one '
          'after never lands, no heal, no print, mode 0), by the status change or a hit status at the tick',
          all(g[1] and g[2] and g[3] and g[4] == 0 and g[5] == 0.0 for g in got), str(got))
    y, dmg, fx = drain(25)
    y.shift(0x3E)
    check('U drain: Yuya\'s throw (Throw 0x3E) ends it (jojowiki: the ailment ends on his throw)', y.var(7) == 0.0)
    y, dmg, fx = drain(25)
    for st in (0x0, 0x2B, 0x34, 0x3A):
        y.shift(st)
    check('U drain: his normal attacks / grab (not a throw) don\'t end it', y.var(7) == 13.0, str(y.var(7)))

    # U the Stand turned on (the user: it stops every Stand-off footprint at once): the switch's flip frame
    # (yy_toggle_startup, the ground switch's yy_toggle_step or the air one's yy_air_step) ends mode 11 / 12 / 13 there
    # (VAR_31 0), kills his drain prints, and no drain tick lands on that frame (its func_82 runs before the status loop
    # that flips: func_13) or after
    TOG = 6                                         # yuya.c yy_toggle_startup

    def stand_on(md, air=False, tick_due=False):
        if md == 13:
            y, _d, _f = drain(2 * DR_EVERY - (1 if tick_due else 6))
        else:
            y = spec_yuya(path, cpath, on=0.0, air=air)
            y.floats[VAR + 7] = float(md)
        s = 2
        dmg0, heal0 = y.floats.get(SLOTIN + 0x20 * (s + 3) + 0x17, 0.0), list(y.damage_added)
        y.gset('yy_tog_t', TOG - 1)
        if air:
            y.gset('yy_tog_air', 1)
            y.gset('global18', 2)
        y.calls = []
        y.run('func_82')                            # the flip frame's per-frame hook first (a tick due on it)
        fx = y.count(0x1C, (0x3, DRAIN_MARK))
        y.run('yy_air_step' if air else 'yy_toggle_step')
        kill = y.count(0x1C, (0x2723, DRAIN_PRINT, 1, 1))
        flip = (y.var(0), y.var(7))
        for _ in range(3 * DR_EVERY):
            y.calls = []
            y.run('func_82')
            fx += y.count(0x1C, (0x3, DRAIN_MARK))
        dmg = y.floats.get(SLOTIN + 0x20 * (s + 3) + 0x17, 0.0)
        return flip, kill, dmg == dmg0, y.damage_added == heal0, fx, y.var(7)
    got = [(md, air, tick) + stand_on(md, air, tick) for md, air, tick in (
        (11, False, False), (11.25, True, False), (12, False, False), (12.25, True, False), (13, False, False),
        (13, True, False), (13, False, True), (13, True, True))]
    check('U the Stand turned on (ground / air switch): stomps (11), runner (12), cling (13) over on the flip frame '
          '(VAR_24 1, VAR_31 0, his drain prints killed), no drain tick, heal or print on that frame (a tick due then '
          'too) or after', all(g[3] == (1.0, 0.0) and (g[4] == 1) and g[5] and g[6] and g[7] == 0 and g[8] == 0.0
                               for g in got), str(got))
    # in hitstun the Stand can't come on (a hit cuts the switch: yy_status_shift; the hit already ended the
    # footprints); should VAR_24 be 1 in a hit status with the cling still set, func_82 ends it, no tick
    y, _d, _f = drain(2 * DR_EVERY - 1)
    y.gset('yy_tog_t', TOG - 1)
    y.shift(0x45)
    cut = (y.G('yy_tog_t'), y.var(7))
    y.floats[VAR + 7], y.floats[VAR] = 13.0, 1.0
    dmg0 = y.floats[SLOTIN + 0x20 * 5 + 0x17]
    for _ in range(2 * DR_EVERY):
        y.run('func_82')
    check('U hitstun: the hit cuts the switch and ends the footprints; the Stand on in a hit status with a cling left: '
          'over, no tick', cut == (0, 0.0) and y.var(7) == 0.0 and y.floats[SLOTIN + 0x20 * 5 + 0x17] == dmg0,
          str((cut, y.var(7))))

    # U up special, Stand off
    def charge_off(held, stick=(0.0, 0.0), on=0.0):
        y = spec_yuya(path, cpath, on=on, air=True)
        y.run('func_2283')
        m = y.motion
        y.gset('global48', f2i(stick[0]))
        y.gset('global32', f2i(stick[1]))
        y.mframe, y.held = HIO_HOLD if on < 0.5 else 25.0, {1}
        y.run('yy_hi_loop')
        hold = (y.mframe, y.mrate)
        for _ in range(held):
            y.run('yy_hi_loop')
        y.held = set()
        y.run('yy_hi_loop')
        return y, m, hold
    y, m, hold = charge_off(0)
    check('U up special, Stand off: SpecialHi 0x23D (spa_04), held on %g, uncharged %g straight up (mode 3)' %
          (HIO_HOLD, HIO_MIN), m == 0x23D and hold == (HIO_HOLD, 0.0) and abs(y.var(6) - HIO_MIN) < 1e-3 and
          y.var(7) == 3.0, str((hex(m), hold, y.var(6), y.var(7))))
    y, m, hold = charge_off(90, (1.0, 0.0))
    check('U up special, Stand off, full charge forward: %g' % HIO_MAX, abs(y.var(4) - HIO_MAX) < 1e-3, str(y.var(4)))
    y, m, hold = charge_off(0, on=1.0)
    check('U up special, Stand on, still its own: hold 25, %g' % HI_MIN, m == 0x261 and abs(y.var(6) - HI_MIN) < 1e-3,
          str((hex(m), y.var(6))))
    # U the guards: Stand on the Stand-on mains, Stand off these
    y = spec_yuya(path, cpath, on=1.0)
    check('U Stand on: none of the Stand-off mains runs', [y.run(f) for f in ('yy_fn_main', 'yy_fs_main', 'yy_fl_main',
          'yy_hio_main')] == [0, 0, 0, 0])
    y = spec_yuya(path, cpath, on=0.0)
    y.floats[VAR + 1] = 1.0
    check('U hidden (hit): none of them', [y.run(f) for f in ('yy_fn_main', 'yy_fs_main', 'yy_fl_main',
          'yy_hio_main')] == [0, 0, 0, 0])


def standoff_hs_checks(path, cpath):
    """V: the Stand-off specials, Highway Star's side"""
    def hs(x=0.0, y=0.0, motion=0x0, frame=0.0, mode=0.0, lr=1.0, scale=1.0):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, x=x, y=y, lr=lr, on=0.0, claim=2.0, motion=motion, frame=frame, scale=scale, mode=mode)
        return L
    # V neutral carriers
    got = []
    for m, hm, (ux, uy) in ((0x215, 0x9, (0.695, 0.719)), (0x21D, 0xA, (1.0, 0.0)), (0x225, 0xB, (1.0, 0.0))):
        for q, lr in ((0.0, 1.0), (0.5, -1.0)):
            L = hs(10.0, 20.0, m, 21.0, lr=lr, scale=1.15)
            L.floats[SHARED + 8 + 3] = m + q
            L.frame()
            d = (FN_LEN + q * FN_DIST) * 1.15 * min(max((21.0 - FN_PATH[m][0]) / (FN_PATH[m][1] - FN_PATH[m][0]), 0.0),
                                                     1.0)
            want = (10.0 + lr * ux * d, 20.0 + uy * d, 0.0)
            got.append((hex(m), q, near(L.pos, want), L.vis, L.motion == hm, L.mframe, L.rate,
                        other_clears(L), L.hurt))
    check('V neutral: hidden, attack12 / 13 / 100 (motions 9 / 10 / 11) on Yuya\'s frame at rate 1, at Yuya + (%g + '
          'the charge x %g) x his size along the aim (up (0.695, 0.719), forward, low) x its way so far (bug 1216 G5, '
          'report 2026-12-18), facing his way, hits live, no hurtbox' % (FN_LEN, FN_DIST), all(g[2] and g[3] == 0 and g[4] and g[5] == 21.0 and g[6] == 1.0 and g[7] == 0 and g[8] == 3
                         for g in got), str(got))
    # bug 1216 G5: a charged release starts where an uncharged one does; the charge's distance is covered from the
    # first hit to the last (attack12 / 100: 20 - 36, attack13: 28 - 44), farther and faster with more charge
    got, ok = [], True
    for m, (ux, uy) in ((0x215, (0.695, 0.719)), (0x21D, (1.0, 0.0)), (0x225, (1.0, 0.0))):
        f0, f1 = FN_PATH[m]
        row = []
        for q in (0.0, 0.5, 0.75):
            L = hs(10.0, 20.0, m, 0.0)
            L.floats[SHARED + 8 + 3] = m + q
            xs = []
            for f in (0.0, f0, (f0 + f1) / 2.0, f1, f1 + 2.0):
                L.floats[SHARED + 8 + 4] = f
                L.frame()
                xs.append(round(math.hypot(L.pos[0] - 10.0, L.pos[1] - 20.0), 3))
            row.append(xs)
            d = FN_LEN + q * FN_DIST
            ok = ok and xs == [0.0, 0.0, round(d / 2.0, 3), round(d, 3), round(d, 3)]
        got.append((hex(m), row))
    check('V neutral (bug 1216 G5, report 2026-12-18): uncharged / half / full charge all start at Yuya\'s place (frame '
          '0 and the first hit), half the way at the middle hit, all of it (%g / %g / %g) on the last hit and after: '
          'uncharged it travels too, the charge makes it go farther in the same frames (faster)' % (
              FN_LEN, FN_LEN + 0.5 * FN_DIST, FN_LEN + 0.75 * FN_DIST), ok, str(got))
    # report 2026-12-19 ("All of the footprints from neutral special and side special don't move as a group with
    # layers of footprints, they just slide"): the cause in game was the prints' layout, not their motion: one footmark
    # per hit box (op 3 once on the first hit), all slid together with the carrier (op 0x17), the same rigid row the whole
    # move. Now volleys (EffYuyaFootmark: three layered feet in their rings): one a hit, from frame path_from - 2 every 4
    # frames, each made at the line's start (the first box's place, Yuya's hand, whatever the charge) and flown in
    # FV_FLY frames to the line's end at its full length (12 + the charge x 40, x his size, plus the last box): several
    # in flight at once, at different points of the way (the layers), the charge making them go farther and faster
    pts = {0x215: [(4.0, 13.5), (11.0, 20.5), (18.0, 27.5)], 0x21D: [(7.83, 12.0), (24.17, 12.0)],
           0x225: [(7.83, 6.0), (24.17, 6.0)]}
    got, ok, speed = [], True, {}
    for m, (ux, uy) in ((0x215, (0.695, 0.719)), (0x21D, (1.0, 0.0)), (0x225, (1.0, 0.0))):
        f0, f1 = FN_PATH[m]
        for q, lr in ((0.0, 1.0), (1.0 - 1e-3, 1.0), (0.5, -1.0)):
            L = hs(10.0, 20.0, m, 0.0, lr=lr, scale=1.15)
            L.floats[SHARED + 8 + 3] = m + q
            made, at, alive = [], {}, []
            for f in range(int(f0) - 4, int(f0) + 32):
                L.floats[SHARED + 8 + 4] = float(f)
                L.frame()
                made += [(f, None, c[1]) for c in L.calls
                         if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A002E)]
                hs_ = sorted(h for h, i in L.fx.items() if i == 0x34A002E)
                for h in hs_:
                    at.setdefault(h, []).append((f, L.fxpos.get(h)))
            sc = 1.15
            S = (10.0 + lr * pts[m][0][0] * sc, 20.0 + pts[m][0][1] * sc)
            full = (FN_LEN + q * FN_DIST) * sc
            E = (10.0 + lr * (ux * full + pts[m][-1][0] * sc), 20.0 + uy * full + pts[m][-1][1] * sc)
            frames = [mf for mf, _h, _c in made]
            alive = [sum(1 for t in frames if t <= f < t + FV_FLY) for f in range(int(f0) - 4, int(f0) + 32)]
            starts = [tuple(i2f(w) for w in c[2:4]) for _f, _h, c in made]
            hs_all = sorted(at)
            ends, mids = [], []
            for h in hs_all:
                tr = dict(at[h])
                t0 = at[h][0][0]
                ends.append(tr.get(t0 + FV_FLY))
                mids.append(tr.get(t0 + FV_FLY // 2))
            want_mid = ((S[0] + E[0]) / 2.0, (S[1] + E[1]) / 2.0)
            step = math.hypot(E[0] - S[0], E[1] - S[1]) / FV_FLY
            speed.setdefault(hex(m), {})[q] = round(step, 3)
            r = (hex(m), q, lr, frames, starts and tuple(round(v, 2) for v in starts[0]),
                 ends[:1] and ends[0] and tuple(round(v, 2) for v in ends[0][:2]), max(alive))
            got.append(r)
            ok = ok and (frames == [f0 - 2 + 4 * k for k in range(5)] and all(near(st, S) for st in starts) and
                         all(e is not None and near(e[:2], E, 5e-3) for e in ends) and
                         all(md is not None and near(md[:2], want_mid, 5e-3) for md in mids) and
                         max(alive) == 3)
    check('V neutral (report 2026-12-19): five volleys (EffYuyaFootmark), one a hit from frame %g / %g (path_from - 2, '
          'every 4), each made at the line\'s start (the first box, the same whatever the charge), half way at %d frames, '
          'at the line\'s end (%g + the charge x %g, x his size 1.15, plus the last box) at %d, three in flight at once '
          '(layered along the way), both facings' % (FN_PATH[0x215][0] - 2, FN_PATH[0x21D][0] - 2, FV_FLY // 2,
                                                       FN_LEN, FN_DIST, FV_FLY), ok, str(got))
    check('V neutral (report 2026-12-19): the charge raises the volleys\' speed and their way\'s length at every angle '
          '(the user: "neutral special at all angles when charged should increase speed and length of the feet")',
          all(v[1.0 - 1e-3] > v[0.0] * 2.0 and v[0.5] > v[0.0] for v in speed.values()), str(speed))
    got = []
    for lr in (1.0, -1.0):
        L = hs(10.0, 20.0, 0x21D, 21.0, lr=lr)
        L.frame()
        got.append(tuple(round(L.floats.get(0x0F000300 + k, 0.0), 3) for k in range(3)))
    want = [(-FP_TILT * lr, 90.0 * lr, (90.0 + FP_UP_AIM) * lr) for lr in (1.0, -1.0)]
    check('V the prints\' turn for his effect scripts (VAR_0 - VAR_2: YRot -%g x lr, ZRot 90 / %g x lr): facing right '
          'and left' % (FP_TILT, 90 + FP_UP_AIM), got == want, str(got))
    L = hs(10.0, 20.0, 0x21D, 21.0)
    L.frame()
    L.slot(1, x=10.0, y=20.0, on=0.0, claim=2.0, motion=0x21D, frame=22.0, scale=1.0)
    L.frame()
    L.slot(1, x=10.0, y=20.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0)
    L.frame()
    check('V neutral: kept on Yuya\'s frame; his release over -> the hidden idle, attacks cleared',
          L.motion == IDLE and L.count(0x2E, (0x2719,)) == 1 and L.vis == 0, str((hex(L.motion), L.vis)))
    L = hs(10.0, 20.0, 0x21D, 21.0)
    L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x21D, frame=21.0, scale=1.0)
    L.frame()
    check('V Stand on: no carrier (shown, his pair / idle)', L.vis == 1 and L.motion != 0xA)
    # V up special, Stand off: shown with his rising chop before the launch; SPA_04's flight
    L = hs(10.0, 20.0, 0x23D, 12.0)
    L.frame()
    check('V up special, Stand off, before the launch: shown, HsOffSpecialHi 0x91 on Yuya\'s frame',
          L.vis == 1 and L.motion == 0x91 and L.mframe == 12.0, str((L.vis, hex(L.motion), L.mframe)))
    got = []
    for d in (HIO_MIN, HIO_MAX):
        L = hs(0.0, 60.0, 0x23D, 24.0)
        L.frame()
        L.slot(1, x=0.0, y=60.0, on=0.0, claim=2.0, motion=0x23D, frame=0.0, scale=1.0, mode=3.0)
        L.floats[SHARED + 8 + 6] = d
        n = 0
        while n < 300:
            L.frame()
            n += 1
            if L.shared(1, 7) > 4.5:
                break
            L.mframe = min(L.mframe + L.rate, 57.0) if L.rate else L.mframe   # (its motion plays: report 2026-12-19's
                                                                             # flight waits for motion frame 56)
        got.append((n, round(d / n, 3), L.vis))
    check('V up special, Stand off (bug 1216 G2): the flight at SPA_04\'s M (1 a frame, uncharged %g: 24 frames; was L '
          '0.5) - 2 (full %g: 70 frames; was 1.5), shown' % (HIO_MIN, HIO_MAX),
          got[0][:2] == (24, 0.979) and got[1][0] == 70 and got[0][2] == 1, str(got))
    L = hs(0.0, 60.0, 0x23D, 24.0)
    L.slot(1, x=0.0, y=60.0, on=0.0, claim=2.0, motion=0x23D, frame=0.0, scale=1.0, mode=3.0)
    L.floats[SHARED + 8 + 6] = 40.0
    L.frame()
    check('V its motion (bug 1216 G2): HsOffSpecialHi from frame 34 at rate 1 (its three hits on 35 / 45 / 55; was '
          'stretched over the flight)', L.motion == 0x91 and L.mframe == 34.0 and L.rate == 1.0,
          str((hex(L.motion), L.mframe, L.rate)))
    # V side: the stomps
    L = hs(0.0, 0.0, 0x231, 30.0, mode=11.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 30.0, 20.0
    L.frame()
    p0 = L.pos
    check('V side (mode 11, report 2026-12-18): appears at its place (Yuya\'s charged distance: (30, 20) -> on the '
          'ground (30, 0)), attackairb (motion 16) from 0, hidden, hits live, no hurtbox', near(p0, (30.0, 0.0, 0.0)) and
          L.motion == 0x10 and L.mframe == 0.0 and L.vis == 0 and L.count(0x2E, (0x2719,)) == 0 and L.hurt == 3,
          str((p0, hex(L.motion), L.mframe)))
    walk = []
    for f in (5.0, 9.0, 13.0, 17.0, 21.0, FS_PATH_END, 28.0):
        L.slot(1, x=-50.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=40.0, scale=1.0, mode=11.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 30.0, 20.0
        L.mframe = f
        L.frame()
        walk.append((f, round(L.pos[0], 3), round(L.pos[1], 3), L.mframe))
    want = [(f, round(30.0 + FS_WALK * min(max((f - FS_PATH_FROM) / (FS_PATH_END - FS_PATH_FROM), 0.0), 1.0), 3), 0.0,
             f) for f in (5.0, 9.0, 13.0, 17.0, 21.0, FS_PATH_END, 28.0)]
    check('V side (report 2026-12-18): it walks on from its place along the ground, %g ahead (1 a frame) from the first '
          'stomp (frame %g) to the last (%g), then stays; Yuya gone elsewhere changes nothing, its motion not restarted'
          % (FS_WALK, FS_PATH_FROM, FS_PATH_END), walk == want, str(walk))
    p0 = L.pos
    L.mframe = FS_LIFE - 1.0
    L.frame()
    m29 = L.shared(1, 7)
    L.mframe = FS_LIFE
    L.frame()
    check('V side: at its frame %g done (mode 19: spa02\'s 15 ticks), hits cleared; on before' % FS_LIFE,
          m29 == 11.0 and L.shared(1, 7) == 19.0 and L.count(0x2E, (0x2719,)) == 1, str((m29, L.shared(1, 7))))
    check('V side: the prints\' turn set for its effect script (VAR_0 / VAR_1)', (L.floats.get(0x0F000300),
          L.floats.get(0x0F000301)) == (-FP_TILT, 90.0), str((L.floats.get(0x0F000300), L.floats.get(0x0F000301))))
    L = hs(0.0, 0.0, 0x231, 30.0, mode=11.25)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 100.0, 20.0
    L.frame()
    wp = []
    for f in (5.0, 17.0, FS_PATH_END):
        L.mframe = f
        L.frame()
        wp.append(tuple(round(v, 3) for v in L.pos[:2]))
    check('V side sent off the stage, in the air (100, 20): it walks on along the line, %g ahead by the last stomp'
          % FS_WALK, wp == [(100.0, 20.0), (100.0 + FS_WALK / 2.0, 20.0), (100.0 + FS_WALK, 20.0)], str(wp))
    L = hs(0.0, 0.0, 0x231, 30.0, mode=11.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 60.0, 0.0
    L.frame()
    ed = []
    for f in range(1, 30):
        L.mframe = float(f)
        L.frame()
        ed.append(round(L.pos[0], 3))
    check('V side near the floor\'s end (60, its edge 70): it walks on to the edge and is held there (on the floor)',
          max(ed) <= 70.0 and ed[-1] >= 69.0 and L.pos[1] == 0.0, str(ed))
    # report 2026-12-19 ("side special releases feet sideways like unangled neutral special rather than a group of
    # diagonally descending feet"): the cause in game: the side drew the neutral's footmark (EffYuyaFootmark, turned
    # as the neutral's: its way ahead) slid along the walk at the stomps' top. Now ASBR's spa02 volleys
    # (EffYuyaFootStomp, turned -70: down its way): one a stomp, made 6 frames before it at the way's top (24.3 x his
    # size up the way from the spot, 20 degrees off straight down from behind: attackairb's capsule, ASBR's RotPitch
    # -20), landing on the walk's spot FV_FLY frames later, a sole pair left there on landing (the steps)
    got = []
    for lr in (1.0, -1.0):
        sc = 1.15
        L = hs(0.0, 0.0, 0x231, 30.0, mode=11.0, lr=lr, scale=sc)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 30.0 * lr, 0.0
        soles, made, at, spot, old = [], [], {}, {}, 0
        for f in range(0, 31):
            if f:
                L.mframe = float(f)
            L.frame()
            soles += [(f, round(i2f(c[1][2]), 2)) for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A002F)]
            made += [(f, tuple(round(i2f(w), 3) for w in c[1][2:8])) for c in L.calls
                     if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A003E)]
            old += L.count(0x1C, (0x3, 0x34A002E))
            spot[f] = (L.pos[0] - lr * 1.08 * sc, L.pos[1] + 0.7 * sc)
            for h in sorted(h for h, i in L.fx.items() if i == 0x34A003E):
                at.setdefault(h, {})[f] = L.fxpos.get(h)
        way = (-lr * 0.342 * 24.3 * sc, 0.94 * 24.3 * sc)
        tops = [near(m[:2], (spot[f][0] + way[0], spot[f][1] + way[1]), 2e-3) for f, m in made]
        turn = [m[3:6] for _f, m in made]
        lands = []
        for (f, _m), h in zip(made, sorted(at)):
            e = at[h].get(f + FV_FLY)
            lands.append(e is not None and near(e[:2], spot[f + FV_FLY], 2e-3))
        sx = [x for _f, x in soles]
        got.append((lr, [f for f, _m in made], all(tops), all(lands), [f for f, _x in soles], sx, old, turn[0]))
    want_turn = lambda lr: (1.5708, round((90.0 - FP_TILT) * 0.0174533 * lr, 3), round(20.0 * 0.0174533 * lr, 3))
    check('V side (report 2026-12-19): five stomp volleys (EffYuyaFootStomp 0x34A003E, not the neutral\'s footmark), '
          'made 6 frames before each stomp (3 / 7 / 11 / 15 / 19) at the way\'s top (24.3 x his size 1.15 up, 20 '
          'degrees off straight down from behind), turned down their way (ZRot (90 - 70) x lr), each landing on the '
          'walk\'s spot %d frames later, a sole pair left there on each landing (13 / 17 / 21 / 25 / 29, farther each '
          'time: the steps); both facings' % FV_FLY,
          all(g[1] == [3, 7, 11, 15, 19] and g[2] and g[3] and g[4] == [13, 17, 21, 25, 29] and
              all(g[0] * (b - a) > 3.0 for a, b in zip(g[5], g[5][1:4])) and g[6] == 0 and
              near(g[7], want_turn(g[0]), 2e-3) for g in got), str(got))
    # report 2026-12-19 ("side special only does the flat foot effect if it touches a floor"): a landing's sole pair
    # only where a ground ray from the stomp's spot finds a floor (at the floor's height); none in the air or off the
    # stage
    def side_soles(x, y, md=11.0):
        L = hs(0.0, 0.0, 0x231, 30.0, mode=md)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = x, y
        out = []
        for f in range(0, 31):
            if f:
                L.mframe = float(f)
            L.frame()
            out += [(f, round(i2f(c[1][3]), 3)) for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A002F)]
        return out
    on_floor = side_soles(30.0, 0.0)
    on_plat = side_soles(-10.0, 30.0)
    off_stage = side_soles(100.0, 20.0)
    in_air = side_soles(-40.0, 60.0)
    check('V side (report 2026-12-19): a sole pair only where it touches a floor: on the stage 5 at its height (0.5 up), '
          'on the platform 5 at 30.5, sent off the stage in the air none, high in the air (60 over the stage, out of '
          'the ground ray\'s reach) none',
          [y for _f, y in on_floor] == [0.5] * 5 and [y for _f, y in on_plat] == [30.5] * 5 and off_stage == [] and
          in_air == [], str((on_floor, on_plat, off_stage, in_air)))
    # V down: the runner
    def runner(tx, ty, frames, x0=0.0, y0=0.0, status=0, sit=0, inv=0.0, tlr=1.0):
        L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = x0, y0
        s = 2
        L.floats[POS + 4 * s], L.floats[POS + 4 * s + 1], L.floats[POS + 4 * s + 3] = tx, ty, tlr
        L.floats[KIND + 8 * (s + 3) + 5] = 3.0
        L.floats[KIND + 8 * (s + 3) + 2] = float(status)
        L.floats[SLOTIN + 0x20 * (s + 3) + 0x16] = float(sit)
        L.floats[SLOTIN + 0x20 * (s + 3) + 0x1B] = inv
        tr, fx = [], 0
        for _ in range(frames):
            L.frame()
            fx += L.count(0x1C, (0x3, 0x34A002F))
            tr.append((L.pos, L.shared(1, 7)))
            if L.shared(1, 7) > 12.5:
                break
        return L, tr, fx
    def prints(L):
        return [c[1] for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A002F)]

    def runner_fx(tx, frames):
        L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, 0.0
        s = 2
        L.floats[POS + 4 * s], L.floats[POS + 4 * s + 1], L.floats[POS + 4 * s + 3] = tx, 0.0, 1.0
        L.floats[KIND + 8 * (s + 3) + 5] = 3.0
        out = []
        for _ in range(frames):
            L.frame()
            out += prints(L)
        return out
    L, tr, fx = runner(60.0, 0.0, 60)
    xs = [round(p[0], 3) for p, _m in tr]
    check('V down: along the floor at %g a frame (spa01 action 0 Velocity 30 cm a tick) toward its target, a sole print '
          'every %d frames, hidden, no hits' % (FD_SPEED, FD_TRAIL), xs[:3] == [1.5, 3.0, 4.5] and fx >= 2 and
          L.vis == 0, str((xs[:4], fx)))
    # SE (README "ASBR sound effects"): S_4fgm_walk (0x4A40027) on its first frame and every 20 while it runs on the
    # ground (the one before stopped first), none in the leap, stopped on its first frame off the ground (yy_snd_guard)
    L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, 0.0
    L.floats[POS + 8], L.floats[POS + 9], L.floats[POS + 11] = 60.0, 0.0, 1.0
    L.floats[KIND + 8 * 5 + 5] = 3.0
    plays, stops, air_at, n = [], [], None, 0
    while n < 80:
        n += 1
        L.frame()
        plays += [n for c in L.calls if c[0] == 0x1E and c[1][:2] == (0x2710, 0x4A40027)]
        stops += [n for c in L.calls if c[0] == 0x1E and c[1][:2] == (0x2714, 0x4A40027)]
        if air_at is None and L.G('yy_fd_air') != 0:
            air_at = n                                  # its first frame off the ground (the leap)
    check('SE down: the runner\'s steps S_4fgm_walk on frames 1 / 21 (every 20 on the ground), none in the leap '
          '(from frame %s), stopped before each new one and on the leap\'s first frame (yy_snd_guard, after the runner), '
          'nothing playing after' % air_at, air_at is not None and plays == [f for f in (1, 21, 41, 61) if f < air_at]
          and stops == plays[1:] + [air_at] and 0x4A40027 not in L.playing,
          str((plays, stops, air_at, sorted(L.playing))))
    # report 2026-12-18: the runner's newest sole pair runs with it (op 0x17 every frame), a new one every 6 frames
    # (from its first step) leaving the one before where it was: the trail
    L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, 0.0
    L.floats[POS + 8], L.floats[POS + 9], L.floats[POS + 11] = 60.0, 0.0, 1.0
    L.floats[KIND + 8 * 5 + 5] = 3.0
    made, head, lag = [], [], []
    for f in range(1, 25):
        L.frame()
        made += [f for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A002F)]
        newest = max(h for h, i in L.fx.items() if i == 0x34A002F)
        head.append(round(L.fxpos[newest][0], 3))
        lag.append(round(L.fxpos[newest][0] - L.pos[0], 3))
    olds = sorted(round(L.fxpos[h][0], 3) for h, i in L.fx.items() if i == 0x34A002F)
    check('V down (report 2026-12-18): its newest print made on its first step and every %d frames, moved with it every '
          'frame (on it each frame: %s), the ones before left where it was the frame before the next (a trail every %g)' % (
              FD_TRAIL, sorted(set(lag)), FD_TRAIL * FD_SPEED),
          made == [1, 7, 13, 19] and set(lag) == {0.0} and head[:3] == [1.5, 3.0, 4.5] and
          olds[:3] == [FD_TRAIL * FD_SPEED, 2 * FD_TRAIL * FD_SPEED, 3 * FD_TRAIL * FD_SPEED], str((made, head[:8], olds)))
    got = []
    for tx in (60.0, -60.0):
        pr = runner_fx(tx, 40)                  # the last print: going the target's way (behind: turned round)
        pr = [c for c in pr if abs(i2f(c[3]) - 0.3) < 1e-4]     # on the floor (bug 1216 G3: the leap prints too)
        lr = 1.0 if tx > 0 else -1.0
        got.append((tuple(round(i2f(w), 4) for w in pr[-1][3:9]),
                    (0.3, 0.0, 1.5708, round((90.0 - FP_TILT) * 0.0174533 * lr, 4), round(1.5708 * lr, 4), 1.0)))
    check('V down: its prints flat on the floor (0.3 up), turned (90, %g x lr, 90 x lr) degrees in the world (the '
          'ground tilted %g toward the camera), toes its way (right, left)' % (90 - FP_TILT, FP_TILT),
          all(g[0] == g[1] for g in got), str(got))
    # the leap: a target within 15 sideways; aimed at its spine + 2 (every frame: bug 1216 G3; a target standing still:
    # a straight line), 14 frames at 1.25 (its aim point reached: no more aiming), then 0.75 and gravity
    L, tr, fx = runner(40.0, 0.0, 120, inv=3.0)
    k = next(i for i, (p, _m) in enumerate(tr) if p[1] > 0.0)
    p0 = tr[k - 1][0]
    dx, dy = 40.0 - p0[0], FD_SPINE + FD_AIM_UP - p0[1]
    ln = math.hypot(dx, dy)
    steps = [(tr[i][0][0] - tr[i - 1][0][0], tr[i][0][1] - tr[i - 1][0][1]) for i in range(k, k + FD_LEAP_N + 1)]
    lead = [round(math.hypot(*st), 4) for st in steps[:FD_LEAP_N]]
    v0 = (dx / ln * FD_LEAP_V, dy / ln * FD_LEAP_V)
    drop = (v0[0] * FD_DROP / FD_LEAP_V, v0[1] * FD_DROP / FD_LEAP_V - FD_GRAV)
    check('V down: the leap starts within %g sideways (from %.2f: the frame before %.2f), aimed at the target\'s '
          'spine + %g (%g + %g up), %d frames at %g a frame, then on at %g with gravity %g' % (
              FD_LEAP_X, 40.0 - p0[0], 40.0 - tr[k - 2][0][0], FD_SPINE + FD_AIM_UP, FD_SPINE, FD_AIM_UP, FD_LEAP_N,
              FD_LEAP_V, FD_DROP, FD_GRAV),
          40.0 - p0[0] <= FD_LEAP_X and 40.0 - tr[k - 2][0][0] > FD_LEAP_X and lead == [FD_LEAP_V] * FD_LEAP_N and
          all(abs(st[0] - v0[0]) < 1e-3 and abs(st[1] - v0[1]) < 1e-3 for st in steps[:FD_LEAP_N]) and
          abs(steps[FD_LEAP_N][0] - drop[0]) < 1e-3 and abs(steps[FD_LEAP_N][1] - drop[1]) < 1e-3,
          str((k, p0, lead, steps[FD_LEAP_N], drop)))
    check('V down: an intangible target: through him, no catch (it lands past him, turns, leaps again)',
          all(m < 12.5 for _p, m in tr) and max(p[0] for p, _m in tr) > 45.0, str(tr[-1]))
    # bug 1216 G3: the leap shows (prints in the air too) and follows a target high above (no platform in the mock:
    # one standing 30 up), which ASBR's one aim (14 frames at 1.25: 17.5 units) can't reach
    L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, 0.0
    L.floats[POS + 8], L.floats[POS + 9], L.floats[POS + 11] = 40.0, 0.0, 1.0
    L.floats[KIND + 8 * 5 + 5] = 3.0
    air, gnd, n, leap = [], [], 0, 0
    while n < 80 and L.shared(1, 7) < 12.5:
        L.frame()
        up = L.pos[1] > 0.01
        leap += up
        for c in prints(L):
            (air if i2f(c[3]) > 0.31 else gnd).append((n, up))
        n += 1
    check('V down (report 2026-12-19: "its prints on the ground"): along the leap its prints go on the floor under it '
          '(0.3 up, every %d frames), none in the air, then the catch' % FD_TRAIL,
          air == [] and leap > FD_TRAIL and any(u for _n, u in gnd) and L.shared(1, 7) == 13.0,
          str((air, gnd, leap, n, L.shared(1, 7))))
    L, tr, fx = runner(40.0, 30.0, 120, sit=2)
    top = max(p[1] for p, _m in tr)
    check('V down (bug 1216 G3): a target 30 up (40, 30): the leap follows it up there and catches it (ASBR\'s single '
          'aim reaches 17.5)', tr[-1][1] == 13.0 and top > 25.0, str((len(tr), tr[-1], top)))
    L, tr, fx = runner(40.0, 0.0, 60)
    check('V down: a fighter on the ground (40, 0): the leap catches him -> mode 13, VAR_30 his slot (2)',
          tr[-1][1] == 13.0 and L.shared(1, 6) == 2.0 and tr[-1][0][1] > 0.0 and len(tr) <= 30,
          str((len(tr), tr[-1], L.shared(1, 6))))
    L.frame()
    check('V cling (mode 13): on the victim (+%g up), hidden, no hits' % FD_SPINE, near(L.pos, (40.0, FD_SPINE, 0.0))
          and L.vis == 0 and L.count(0x2E, (0x2719,)) == 1, str(L.pos))
    L, tr, fx = runner(-40.0, 0.0, 80)
    xs = [round(p[0], 2) for p, _m in tr[:12]]
    check('V down: a target behind: it turns (its speed changes by 0.2 a frame: a stand-in) and goes back for it, '
          'caught', xs[0] == 1.3 and tr[-1][1] == 13.0 and min(p[0] for p, _m in tr) <= -25.0, str((xs, tr[-1])))
    L, tr, fx = runner(40.0, 0.0, 60, status=0x1C)
    check('V down: a shielding target: caught all the same (spa01\'s GuardImp: unblockable)', tr[-1][1] == 13.0,
          str(tr[-1]))
    L, tr, fx = runner(30.0, 18.0, 60, sit=2)
    check('V down: an airborne target in reach: the leap, caught in the air', tr[-1][1] == 13.0 and
          max(p[1] for p, _m in tr) > 5.0, str(tr[-1]))
    L, tr, fx = runner(200.0, 0.0, 300)
    check('V down: a target off the floor\'s end: held at the edge (70), still running after 300 frames (no '
          'lifetime or range: spa01 has none)', tr[-1][1] == 12.0 and len(tr) == 300 and
          max(p[0] for p, _m in tr) <= 70.0, str((len(tr), tr[-1])))
    L, tr, fx = runner(40.0, 0.0, 120, y0=25.0, x0=-40.0)
    ys = [round(p[1], 3) for p, _m in tr[:3]]
    check('V down sent in the air (report 2026-12-19): on the floor under its place at once (ASBR\'s action 0 walks the '
          'ground), runs; caught', ys == [0.0, 0.0, 0.0] and tr[-1][1] == 13.0, str((ys, tr[-1])))
    # ... from a platform (y 30, -24 to 24) and from the air over it: it runs on the platform, its prints on it
    def plat_run(y0):
        L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = -10.0, y0
        L.floats[POS + 8], L.floats[POS + 9], L.floats[POS + 11] = 60.0, 0.0, 1.0
        L.floats[KIND + 8 * 5 + 5] = 3.0
        ys, py = [], []
        for _ in range(12):
            L.frame()
            ys.append(round(L.pos[1], 3))
            py += [round(i2f(c[3]), 3) for c in prints(L)]
        return ys, py
    pl = [plat_run(30.0), plat_run(50.0)]
    check('V down from a platform (30) and from the air over it (50): on the platform at once, along it, its prints on '
          'it (30.3)', all(set(ys) == {30.0} and py and set(py) == {30.3} for ys, py in pl), str(pl))
    # report 2026-12-19: the arrival is a hit (spa01 action 1's SkillAttack: Amount 0 -> 0.5 %, a flinch: 361 KBG 80 BKB
    # 30, unblockable, no hitlag, no native graphic) on the victim's body, ASBR's burst (PtcYuyaHitL) at his spine; the
    # box stays out that frame and is cleared by the cling's next frame
    L, tr, fx = runner(40.0, 0.0, 60)
    box = [c[1] for c in L.calls if c[0] == 0x2E and c[1][:1] == (0x272C,)]
    after = [c[1] for c in L.calls if c[0] == 0x2E][-1:]
    burst = [c[1] for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A0030)]
    b = box[0] if box else None
    ok = b is not None and len(b) == 44 and round(i2f(b[4]), 3) == 0.5 and b[5:9] == (0x169, 0x50, 0, 0x1E) and \
        b[29] == 0 and b[38] == 1 and b[39] == 1 and i2f(b[15]) == 0.0
    vic = None
    if b is not None:
        vic = (L.pos[0] + i2f(b[12]), L.pos[1] + i2f(b[11]) - FD_HIT_Y0, L.pos[1] + i2f(b[42]) - FD_HIT_Y1)
    check('V down: the arrival is a hit: one box (0.5 %%, 361, KBG 80, BKB 30, unblockable, hitlag 0, no hitlag, no '
          'native graphic) over the victim\'s body (%g - %g up), still out at the frame\'s end; ASBR\'s burst '
          '(0x34A0030) at his spine (%g up)' % (FD_HIT_Y0, FD_HIT_Y1, FD_SPINE),
          ok and len(box) == 1 and after == [b] and vic is not None and abs(vic[0] - 40.0) < 1e-3 and
          abs(vic[1]) < 1e-3 and abs(vic[2]) < 1e-3 and len(burst) == 1 and
          near(tuple(i2f(w) for w in burst[0][2:5]), (40.0, FD_SPINE, 0.0)), str((b, after, vic, burst)))
    # V the Stand turned on: Highway Star's footprints over on the first frame he sees it (Yuya's VAR_31 still the mode,
    # or already 0): hits cleared, every print of his killed, then shown on Yuya's frame; nothing on the next frames
    def on_after(L, mode):
        L.slot(1, x=-60.0, y=0.0, on=1.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=mode)
        L.frame()
        first = (L.count(0x2E, (0x2719,)) >= 1, L.count(0x1C, (0x2723, 0x34A002E, 1, 1)),
                 L.count(0x1C, (0x2723, 0x34A002F, 1, 1)), L.vis, L.motion not in (0x9, 0xA, 0xB, 0x10))
        later = 0
        for _ in range(20):
            L.slot(1, x=-60.0, y=0.0, on=1.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=0.0)
            L.frame()
            later += (sum(1 for c in L.calls if c[0] == 0x1C and c[1][:1] == (0x2723,) and c[1][1] not in TWINKLE) +
                      L.count(0x1C, (0x3, 0x34A002F)) + L.count(0x1C, (0x17,)) +
                      (L.motion in (0x9, 0xA, 0xB, 0x10)) + (L.vis != 1))
        return first, later
    got = []
    for mode in (11.0, 0.0):
        L = hs(0.0, 0.0, 0x231, 30.0, mode=11.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 30.0, 0.0
        L.frame()
        L.mframe = 10.0
        L.frame()
        got.append(('stomps', mode) + on_after(L, mode))
        L, tr, fx = runner(60.0, 0.0, 10)
        got.append(('run', mode) + on_after(L, mode))
        L, tr, fx = runner(40.0, 0.0, 20)
        got.append(('leap', mode, tr[-1][0][1] > 0.0) + on_after(L, mode))
        L, tr, fx = runner(40.0, 0.0, 60)
        L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=13.0)
        L.floats[SHARED + 8 + 6] = 2.0
        L.frame()
        got.append(('cling', mode) + on_after(L, 13.0 if mode else 0.0))
    L = hs(10.0, 20.0, 0x21D, 21.0)
    L.frame()
    got.append(('neutral', 0.0) + on_after(L, 0.0))
    check('V the Stand turned on (Yuya\'s mode still on, or already 0): stomps, runner, leap, cling, the neutral\'s '
          'carrier: hits cleared, his footmark / sole prints killed, shown on his Stand-on self that frame; no print, '
          'print moved (op 0x17), carrier motion or clean-up after', all(g[-2] == (True, 1, 1, 1, True) and g[-1] == 0 for g in got) and
          got[2][2], str(got))
    # V teams (TEAM_OF): the runner never targets, catches or drains a fighter on Yuya's team (slot 1)
    def team_run(fighters, teams, frames=120):
        L = hs(-60.0, 0.0, 0x249, 2.0, mode=12.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, 0.0
        for s, tx in fighters.items():
            L.floats[POS + 4 * s], L.floats[POS + 4 * s + 1], L.floats[POS + 4 * s + 3] = tx, 0.0, 1.0
            L.floats[KIND + 8 * (s + 3) + 5] = 3.0
        L.teams.update(teams)
        tr = []
        for _ in range(frames):
            L.frame()
            tr.append((L.pos, L.shared(1, 7)))
            if L.shared(1, 7) > 12.5:
                break
        return L, tr
    L, tr = team_run({2: 20.0, 3: -45.0}, {1: 0, 2: 0, 3: 1})
    check('V teams: an ally (slot 2, 20 ahead) nearer than the enemy (slot 3, 45 behind): the enemy targeted, caught '
          '(VAR_30 3), the ally never', tr[-1][1] == 13.0 and L.shared(1, 6) == 3.0 and tr[-1][0][0] < -30.0 and
          max(p[0] for p, _m in tr) < 10.0, str((len(tr), tr[-1], L.shared(1, 6))))
    L, tr = team_run({2: 20.0, 3: -45.0}, {1: 2, 2: 2, 3: 0})
    check('V teams (Yuya on team 2): the same', tr[-1][1] == 13.0 and L.shared(1, 6) == 3.0, str((tr[-1],
                                                                                                 L.shared(1, 6))))
    L, tr = team_run({2: 20.0, 3: 40.0}, {1: 1, 2: 1, 3: 1}, 300)
    L0, tr0 = team_run({}, {}, 300)
    check('V teams: only allies left (slots 2 and 3 on his team): no target, none caught (mode 12 on, VAR_30 untouched), '
          'its way the same as with no fighter at all', tr == tr0 and tr[-1][1] == 12.0 and L.shared(1, 6) == 0.0,
          str((tr[-1], tr0[-1], L.shared(1, 6))))
    L, tr = team_run({2: 20.0, 3: -45.0}, {})
    check('V free-for-all (every team differs): the nearest (slot 2, 20 ahead) targeted and caught, as before',
          tr[-1][1] == 13.0 and L.shared(1, 6) == 2.0, str((tr[-1], L.shared(1, 6))))
    L, tr = team_run({2: 20.0, 3: -45.0}, {1: -1, 2: -1, 3: -1})
    check('V Yuya\'s own team -1 (TEAM_OF: no fighter read): nothing filtered, the nearest caught', tr[-1][1] == 13.0 and L.shared(1, 6) == 2.0,
          str((tr[-1], L.shared(1, 6))))
    L, tr = team_run({2: 20.0, 3: -45.0}, {1: 0, 2: 0, 3: 0, 4: 1})
    L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=13.0)
    L.floats[SHARED + 8 + 6] = 2.0
    L.frame()
    check('V teams: the cling follows only the slot it caught (VAR_30), never looked up by team',
          near(L.pos, (20.0, FD_SPINE, 0.0)), str(L.pos))
    L, tr, fx = runner(40.0, 0.0, 5)
    L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=19.0)
    L.frame()
    check('V done (19): held, hidden, no hits', L.vis == 0 and L.count(0x2E, (0x2719,)) == 1)
    L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=0.0)
    L.frame()
    check('V mode 0 again: his hidden place with Yuya, the idle', near(L.pos, (-60.0 + FWD, UP, 0.0)) and
          L.motion == IDLE, str((L.pos, hex(L.motion))))


# ---------------------------------------------------------------------------------------------------------------
# Z: the cancel chain (bug 1216 G9; docs/yuya-moveset-plan.md "Cancel chain"; yuya.c yy_chain_*, tico.c
# yy_chain_report). Yuya's VAR_20 0x0F000314 (chained normal's knockback), VAR_21 the buffered press, VAR_22 frames
# left + 64 x last flags, VAR_23 the step / hit / chained / asked
CH_KB, CH_BUF = 0.6, 10                              # yy_chain_kb / yy_chain_buf


class YuyaJab(YuyaSp):
    """Yuya with the modules the jab uses: ComboModule (0x26: 0 the count, (1, 0) one more, 2 start over),
    FighterUtil(0x1E) = Attack11 (jab 1's motion), StatusModule(6) (the status's own start), CancelModule(0x2713) (the
    cancel frame), AttackModule(0x2727) (his attack hit)"""
    def __init__(self, path, cpath):
        YuyaSp.__init__(self, path, cpath)
        self.combo, self.start, self.cancel, self.ahit = 0, 0, 0, 0

    def sys(self, sid, a):
        op = a[0] if a else None
        if sid == 0x26:
            self.calls.append((sid, tuple(a)))
            if op == 0:
                return self.combo
            if op == 0x1:
                self.combo += 1
            if op == 0x2:
                self.combo = 0
            return 0
        if sid == 0xC and op == 0x1E:
            self.calls.append((sid, tuple(a)))
            return 0x50
        if sid == 0x18 and op == 0x6:
            self.calls.append((sid, tuple(a)))
            return self.start
        if sid == 0x23 and op == 0x2713:
            self.calls.append((sid, tuple(a)))
            return self.cancel
        if sid == 0x2E and op == 0x2727:
            self.calls.append((sid, tuple(a)))
            return self.ahit
        return YuyaSp.sys(self, sid, a)


JAB_FLAGS = {0x2100000D, 0x2100000E, 0x21000010, 0x21000011, 0x21000012, 0x21000013, 0x2100001A, 0x2100001D,
             0x2100001E, 0x2100001F}   # the jab's flags (jab on, rapid, next jab asked, ...): all on, every frame


def jab_yuya(path, cpath, on=1.0, jab_type=2, combo=0):
    y = YuyaJab(path, cpath)
    y.gset('global1', 0x4A)
    y.shift(0x14F)
    y.shift(0)
    y.floats[VAR], y.floats[VAR + 1] = on, 0.0
    y.floats[VAR + 5] = 1.0
    y.gset('global21', y.fn['func_107'].bounds[0])
    y.gset('global51', 0xFFFFFFFF)
    y.gset('global18', 0)
    y.sit = 0
    # Rosalina's row (reference/fighter_param_attributes.csv): jab type 2, 3 jabs, a rapid jab, 6 presses for it
    y.ints.update({0x13000106: jab_type, 0x13000107: 3, 0x13000108: 1, 0x13000056: 6})
    y.combo = combo
    return y


def single_jab_acmd(game):
    """SJ with --acmd (the installed body game.bin): the Stand-off dash attack's motion (Attack11) has jab 1's hit"""
    import acmd
    f = acmd.ACMDFile.load(game)
    sc = f.script('attack11')
    names = [c.name for c in sc] if sc else []
    hits = [c for c in (sc or []) if 'Hitbox' in c.name and 'Remove' not in c.name and 'Change' not in c.name]
    check('SJ the Stand-off dash attack (Attack11\'s script, %s): jab 1\'s hit (%d hitbox(es)), removed after'
          % (os.path.basename(game), len(hits)), len(hits) >= 1 and 'Remove_All_Hitboxes' in names, str(names))


def single_jab_checks(path, cpath):
    """SJ: the single jab (README "Single jab"): jab 1 only, no rapid jab, Stand off the dash attack is jab 1"""
    JAB = {0.0: 0x50, 1.0: 0x253}
    BAD = {0x51, 0x52, 0x53, 0x54, 0x55, 0x56, 0x254, 0x266}   # jab 2 / 3, the rapid jab (+ end), the old dash attack
    for on in (0.0, 1.0):
        for jt in (0, 1, 2):
            for combo in (0, 1, 2):
                y = jab_yuya(path, cpath, on=on, jab_type=jt, combo=combo)
                y.shift(0x25)
                y.start = 1
                y.requests = []
                y.run('func_263')
                m0 = y.motion
                y.start = 0
                y.flags = set(JAB_FLAGS)
                y.held, y.pressed, y.ahit, y.hit = {0, 1}, {0, 1}, 1, 1
                y.trans = True
                y.ints[0x11000003] = 20                       # every press counted for the rapid jab
                motions, reqs = {m0}, []
                for t in range(1, 30):
                    y.requests = []
                    y.mframe = float(t)
                    y.run('func_268')                         # global15: the in-status next jab
                    y.run('func_267' if jt else 'func_266')   # global16
                    y.run('func_270')                         # the loop (before the cancel frame)
                    motions.add(y.motion)
                    reqs += y.requests
                y.ended = True
                y.requests = []
                y.run('func_270')
                end = list(y.requests)
                check('SJ jab, Stand %s, jab type %d, combo count %d before: plays 0x%X only, every jab flag on and '
                      'attack pressed / held with hits for 29 frames: no 0x25 / 0x26 asked, no jab 2 / 3 / rapid '
                      'motion; its end -> Wait' % ('on' if on else 'off', jt, combo, JAB[on]),
                      m0 == JAB[on] and motions == {JAB[on]} and not reqs and end == [(0, 0)] and y.combo == 1,
                      str((hex(m0), [hex(m) for m in motions], reqs, end, y.combo)))
    # a new jab from the cancel frame (func_39, the ground attack term 0x1e000052): 0x25 again, which is jab 1 again
    for on in (0.0, 1.0):
        y = jab_yuya(path, cpath, on=on)
        y.shift(0x25)
        y.start = 1
        y.run('func_263')
        y.start = 0
        y.cancel = 1
        y.trans = {0x1E000052, 0x1E000053}
        y.gset('global24', 0x1)
        y.requests = []
        y.run('func_270')
        r = list(y.requests)
        y.shift(0x25)
        y.start = 1
        y.run('func_263')
        check('SJ Stand %s: jab 1 past its cancel frame, attack pressed -> the jab again (0x25), which plays 0x%X '
              '(jab 1, the count started over)' % ('on' if on else 'off', JAB[on]),
              r == [(0x25, 1)] and y.motion == JAB[on] and y.combo == 1, str((r, hex(y.motion), y.combo)))
    # the ground attack (func_47) with every jab type: never the rapid jab first (jab type 3 asked 0x26 before)
    got = []
    for jt in (0, 1, 2, 3):
        y = jab_yuya(path, cpath, jab_type=jt)
        y.trans = {0x1E000052, 0x1E000053}
        y.gset('global24', 0x1)
        y.requests = []
        y.run('func_47')
        got.append(list(y.requests))
    check('SJ the ground attack: jab types 0 - 3 all ask the jab 0x25, never the rapid jab 0x26',
          got == [[(0x25, 1)]] * 4, str(got))
    # the source: no request of the rapid jab anywhere, and the jab's loop asks no jab
    src = open(cpath).read()
    check('SJ yuya.c asks status 0x26 (the rapid jab) nowhere', not re.search(r'func_16\(0x26\b', src),
          str(re.findall(r'.*func_16\(0x26\b.*', src)))
    # the dash attack: Stand off jab 1 (Attack11 0x50: its hits, cancel frame, effects, sounds), its own status (0x27:
    # kinetic GROUND_STOP 0x6, no stop: the run's speed kept); Stand on Highway Star's lunge (StandOnAttackDash 0x254)
    # as it was, with its stop
    for on in (0.0, 1.0):
        y = jab_yuya(path, cpath, on=on)
        y.shift(0x27)
        y.calls = []
        y.run('func_245')
        pre = [c[1] for c in y.calls if c[0] == 0x18 and c[1][0] == 5]
        y.calls = []
        y.run('func_272')
        m0 = y.motion
        stops = y.count(0x10, (0x11,))
        motions, asked = {m0}, []
        for t in range(1, 30):
            y.calls, y.requests = [], []
            y.mframe = float(t)
            y.run('func_271')
            y.run('func_273')
            stops += y.count(0x10, (0x11,))
            motions.add(y.motion)
            asked += y.requests
        if on:
            check('SJ dash attack, Stand on: StandOnAttackDash 0x254 as before (kinetic 0x6, the stop in its main, its '
                  'first per-frame run and frames 1 - 2)', m0 == 0x254 and motions == {0x254} and pre and
                  pre[0][2] == 6 and stops == 8
                  and not asked, str((hex(m0), [hex(m) for m in motions], pre, stops, asked)))
        else:
            check('SJ dash attack, Stand off: plays Attack11 0x50 (jab 1), only it; kinetic 0x6; no speed set (no '
                  'dash stop); nothing asked before its cancel frame', m0 == 0x50 and motions == {0x50} and pre and
                  pre[0][2] == 6 and stops == 0 and not asked,
                  str((hex(m0), [hex(m) for m in motions], pre, stops, asked)))
        y.cancel = 1
        y.calls = []
        y.run('func_273')
        check('SJ dash attack, Stand %s: from the cancel frame (CancelModule 0x2713: the motion\'s vl cancel frame, '
              'Attack11\'s 23 Stand off, StandOnAttackDash\'s 72 Stand on) its loop takes the game\'s transitions (func_39)' % ('on' if on else 'off'),
              y.count(0x23, (0x2713,)) == 1, str([c for c in y.calls if c[0] == 0x23]))
    y = jab_yuya(path, cpath, on=1.0)
    y.shift(0x27)
    y.floats[VAR + 1] = 1.0
    y.run('func_272')
    check('SJ dash attack, Stand on but Highway Star hidden: Attack11 0x50 (the Stand-off move)', y.motion == 0x50,
          hex(y.motion))
    # the up smash term's latch in the dash attack: the term itself, whatever jab 1's script did to flag 0x2100000D
    for flag in (False, True):
        y = jab_yuya(path, cpath)
        y.shift(0x27)
        y.run('func_272')
        y.trans = {0x1E00005C}
        if flag:
            y.flags.add(0x2100000D)                       # jab 1's ON_FLAG (StandOnAttack11 frame 5, Attack11 8)
        y.ints[0x11000003] = 5
        y.ints[0x1300000C] = 5
        y.calls = []
        y.run('func_271')
        check('SJ dash attack: the up smash term (0x1e00005c) closed on the jump-squat frame, flag 0x2100000D %s'
              % ('already on (jab 1\'s script)' if flag else 'off'), y.count(0x16, (0x17, 0x1E00005C)) == 1,
              str([c for c in y.calls if c[0] == 0x16]))


def chain_checks(path, cpath, tpath, tcpath):
    """Z: the cancel chain"""
    def mk(air=False, s=0x25, on=1.0):
        y = spec_yuya(path, cpath, on=on, air=air)
        y.shift(s)
        return y

    def fr(y, cmd=0, stop=0, hit=0):
        y.hit = hit
        y.gset('global24', cmd)
        y.gset('global3', stop)
        y.requests = []
        y.run('func_82')
        return [r for r in y.requests]

    def var(y, a):
        return y.floats.get(a, 0.0)
    check('Z yy_chain_kb %g, yy_chain_buf %d (yuya.c); Highway Star\'s yy_chain_kb the same' % (CH_KB, CH_BUF),
          abs(i2f(mk().run('yy_chain_kb')) - CH_KB) < 1e-6 and mk().run('yy_chain_buf') == CH_BUF and
          abs(i2f(LumaSp(tpath, tcpath).run('yy_chain_kb')) - CH_KB) < 1e-6)
    # the steps: from (status, air) a press of (command flag) -> the status asked (None: nothing)
    S3, HI3, LW3, S4, HI4, LW4, SN, SS, SH, SL = 0x2, 0x4, 0x8, 0x10, 0x20, 0x40, 0x1000, 0x2000, 0x4000, 0x8000
    rows = [('jab', 0x25, False, LW3, 0x2A), ('rapid jab (unreachable: no step)', 0x26, False, S3, None),
            ('jab', 0x25, False, S4, 0x2B),
            ('jab, skipping', 0x25, False, SH, 0x154), ('jab', 0x25, False, 0x1, None),
            ('forward tilt', 0x28, False, HI3, None), ('up tilt', 0x29, False, LW4, 0x2E),
            ('down tilt, skipping', 0x2A, False, SN, 0x152), ('side smash', 0x2D, False, HI4, None),
            ('side smash', 0x2D, False, S3, None), ('up smash', 0x33, False, SL, 0x155),
            ('down smash', 0x30, False, SS, 0x153), ('side special', 0x153, False, SH, None),
            ('up special', 0x154, False, S4, None), ('aerial', 0x34, True, S3, None), ('aerial', 0x34, True, HI4, None),
            ('aerial', 0x34, True, SL, 0x155), ('Stand-on dash attack (no step)', 0x27, False, S3, None),
            ('grab (no step)', 0x37, False, SS, None)]
    for what, st, air, cmd, want in rows:
        y = mk(air, st)
        fr(y)
        a = fr(y, hit=1)
        b = fr(y, cmd)
        check('Z %s (0x%X) hit, then 0x%X pressed -> %s' % (what, st, cmd, 'status 0x%X' % want if want else 'nothing'),
              a == [] and b == ([(want, 1)] if want else []), str((a, b)))
    # both specials and normals pressed: the special first (the highest step); priority S / Hi / Lw / N like func_45
    y = mk()
    fr(y, hit=1)
    check('Z jab hit, tilt + special pressed together -> the special', fr(y, S3 | SS) == [(0x153, 1)])
    # forward only: the same step never twice
    y = mk(s=0x29)
    fr(y, hit=1)
    check('Z up tilt hit: another tilt pressed -> nothing (forward only)', fr(y, S3) == [] and fr(y, 0) == [])
    # Stand Rush: no specials (yy_rush_on), the normals still chain
    y = mk()
    y.gset('yy_rush_on', 1)
    y.floats[VAR + 7] = 1.0                      # VAR_31 1: Stand Rush
    fr(y, hit=1)
    check('Z Stand Rush on: jab hit, special pressed -> nothing; a tilt then -> the tilt',
          fr(y, SS) == [] and fr(y, S3) == [(0x28, 1)])
    # Stand off: the same chain
    y = mk(on=0.0)
    fr(y, hit=1)
    check('Z Stand off: jab hit, up smash pressed -> up smash', fr(y, HI4) == [(0x31, 1)])
    # single jab: the Stand-off dash attack is jab 1 (Attack11): a jab step
    for cmd, want in ((S3, 0x28), (SS, 0x153), (0x1, None)):
        y = mk(s=0x27, on=0.0)
        fr(y)
        a = fr(y, hit=1)
        b = fr(y, cmd)
        check('Z single jab: Stand-off dash attack (jab 1) hit, then 0x%X pressed -> %s'
              % (cmd, 'status 0x%X' % want if want else 'nothing'), a == [] and b == ([(want, 1)] if want else []),
              str((a, b)))
    # single jab: each jab is its own move: a jab that hit, then a new jab (0x25 again, from the cancel frame) whiffs ->
    # the chain shut (the old jab-combo rule kept the hit through 0x25 -> 0x25)
    y = mk()
    fr(y, hit=1)
    y.shift(0x25)
    check('Z single jab: a jab hit, a new jab (0x25 again) whiffs, tilt pressed -> nothing', fr(y) == [] and
          fr(y, S3) == [] and var(y, 0x0F000317) == 1.0, str(var(y, 0x0F000317)))
    # the Stand toggle is a special (the user, 2026-12-19): its press (special with shield held) is buffered like a
    # special's and the chain cancels into it (ground: GuardOff 0x1D; air: the air switch's held Fall), ending the chain
    def tog(y, cmd=0, stop=0, hit=0):
        y.pressed = {1, 3}
        r = fr(y, cmd, stop, hit)
        y.pressed = set()
        return r
    for what, st, air, want, tair in (('jab', 0x25, False, (0x1D, 1), 0), ('forward tilt', 0x28, False, (0x1D, 1), 0),
                                      ('side smash', 0x2D, False, (0x1D, 1), 0), ('aerial', 0x34, True, (0xE, 0), 1)):
        y = mk(air, st)
        fr(y, hit=1)
        got = tog(y, SS)
        check('Z Stand toggle: %s (0x%X) hit, special pressed with shield held -> the toggle %s, before the special'
              % (what, st, 'GuardOff' if not air else 'held Fall'),
              got == [want] and y.G('yy_tog_t') == 1 and y.G('yy_tog_air') == tair and
              int(var(y, 0x0F000317)) // 32 == 4 and var(y, 0x0F000315) == 0.0,
              str((got, y.G('yy_tog_t'), y.G('yy_tog_air'), var(y, 0x0F000317))))
    y = mk(s=0x153)
    fr(y, hit=1)
    check('Z Stand toggle: from a special -> nothing (forward only)', tog(y, SH) == [] and y.G('yy_tog_t') == 0)
    y = mk()
    y.gset('yy_rush_on', 1)
    y.floats[VAR + 7] = 1.0
    fr(y, hit=1)
    check('Z Stand toggle: Stand Rush on (no specials) -> nothing', tog(y, SS) == [] and y.G('yy_tog_t') == 0)
    y = mk()
    seq = [tog(y), fr(y), fr(y, hit=1, stop=1), fr(y, stop=1), fr(y)]
    check('Z Stand toggle buffered: pressed in the startup, the hit 2 frames later -> the toggle on the first open frame',
          seq[:-1] == [[]] * 4 and seq[-1] == [(0x1D, 1)], str(seq))
    y = mk()
    seq = [tog(y)] + [fr(y) for _ in range(CH_BUF - 1)] + [fr(y, hit=1)]
    check('Z Stand toggle buffered: older than %d frames -> nothing' % CH_BUF, all(g == [] for g in seq), str(seq))
    y = mk()
    fr(y, hit=1)
    y.pressed = {1}
    got = fr(y, SS)
    y.pressed = set()
    check('Z Stand toggle: special alone (no shield) -> the special, not the toggle', got == [(0x153, 1)], str(got))
    # out of a move's lag (no chain): the press buffered, then the shield (GuardOn) toggles without a new press
    y = mk(s=0x2A)
    tog(y)
    fr(y)
    y.shift(0x1B)
    y.requests = []
    y.run('func_400')
    check('Z Stand toggle buffered out of lag: pressed 2 frames before GuardOn -> GuardOn toggles (no new press), the '
          'buffer used', y.requests == [(0x1D, 1)] and y.G('yy_tog_t') == 1 and var(y, 0x0F000315) == 0.0,
          str((y.requests, var(y, 0x0F000315))))
    y = mk(s=0x2A)
    tog(y)
    for _ in range(CH_BUF):
        fr(y)
    y.shift(0x1B)
    y.requests = []
    y.run('func_400')
    check('Z Stand toggle buffered out of lag: %d frames old -> no toggle' % CH_BUF, y.requests == [], str(y.requests))
    # the hit: shielded counts the same (AttackModule 0x2726 is hurtbox or shield); a whiff never opens it
    y = mk()
    got = [fr(y, S3 if k % 3 == 0 else 0) for k in range(40)]
    check('Z whiff: 40 frames of tilt presses, no hit -> nothing, chain shut (VAR_23 step 1 only)',
          all(g == [] for g in got) and var(y, 0x0F000317) == 1.0, str(var(y, 0x0F000317)))
    # the hit latched for the move: the query true only on the hit frame, the chain stays open
    y = mk()
    fr(y, hit=1)
    later = [fr(y) for _ in range(5)] + [fr(y, LW3)]
    check('Z the hit latched: 5 frames after it, a press still chains', later[-1] == [(0x2A, 1)] and
          all(g == [] for g in later[:-1]) and var(y, 0x0F000317) % 16 >= 8)
    # Buffer 1: a press in the startup of a move that then hits: fires on the chain's first open frame (past hitlag)
    y = mk()
    seq = [fr(y, HI3), fr(y), fr(y), fr(y, hit=1, stop=1)] + [fr(y, stop=1) for _ in range(4)] + [fr(y)]
    check('Z buffer: a press in the startup (frame 1), the hit on 4 (hitlag 4 - 8) -> fires on 9, the first open frame',
          seq[:-1] == [[]] * 8 and seq[-1] == [(0x29, 1)], str(seq))
    # Buffer 2: a press in hitlag
    y = mk()
    seq = [fr(y), fr(y, hit=1, stop=1), fr(y, stop=1), fr(y, S4, stop=1)] + [fr(y, stop=1) for _ in range(6)] + [fr(y)]
    check('Z buffer: a press in hitlag -> fires on the first frame after it', seq[:-1] == [[]] * 10 and
          seq[-1] == [(0x2B, 1)], str(seq))
    # Buffer 3: the press is held over hitlag however long (hitlag frames don't count)
    y = mk()
    seq = [fr(y, LW3), fr(y, hit=1, stop=1)] + [fr(y, stop=1) for _ in range(20)] + [fr(y)]
    check('Z buffer: 20 frames of hitlag don\'t age the press', seq[-1] == [(0x2A, 1)], str(seq[-1]))
    # Buffer 4: a whiff: the press dropped, nothing (also no later hit picks it up past 10 frames)
    y = mk()
    seq = [fr(y, S3)] + [fr(y) for _ in range(30)]
    check('Z buffer: a press, the move whiffs -> nothing; the press dropped after %d frames' % CH_BUF,
          all(g == [] for g in seq) and var(y, 0x0F000315) == 0.0, str(var(y, 0x0F000315)))
    # Buffer 5: the edge: a press is good on its own frame and the %d - 1 after
    for n, want in ((CH_BUF - 1, [(0x28, 1)]), (CH_BUF, [])):
        y = mk()
        seq = [fr(y, S3)] + [fr(y) for _ in range(n - 1)] + [fr(y, hit=1)]
        check('Z buffer: a press, the hit (chain open) %d frames later -> %s' % (n, 'fires' if want else
              'nothing (older than the buffer)'), seq[-1] == want and all(g == [] for g in seq[:-1]), str(seq))
    # Buffer 6: a press after the chain opened acts on its own frame (no delay)
    y = mk()
    seq = [fr(y, hit=1), fr(y), fr(y), fr(y, SL)]
    check('Z a press with the chain open fires on its own frame', seq == [[], [], [], [(0x155, 1)]], str(seq))
    # a held flag (the same command flags frame after frame) is one press: not renewed while held
    y = mk()
    seq = [fr(y, S3) for _ in range(CH_BUF + 3)] + [fr(y, S3, hit=1)]
    check('Z a held command flag is still read on the open frame (the game\'s own flags: their category held)',
          seq[-1] == [(0x28, 1)], str(seq[-1]))
    # the direction is the press's: a tilt press buffered, then the stick held another way: the buffered press's
    y = mk()
    seq = [fr(y, S3), fr(y), fr(y, hit=1)]
    check('Z the buffered press keeps its direction (forward tilt pressed, asked forward tilt)', seq[-1] == [(0x28, 1)])
    # the shift: VAR_23 / VAR_20 / REACTION_MUL
    y = mk()
    fr(y, hit=1)
    fr(y, LW3)
    y.calls = []
    y.shift(0x2A)
    check('Z the chained tilt: VAR_23 2 + 16 (chained), VAR_20 = %g, REACTION_MUL put back to 1 (its script sets it)'
          % CH_KB, var(y, 0x0F000317) == 18.0 and abs(var(y, 0x0F000314) - CH_KB) < 1e-6 and
          y.count(0x2E, (0x272E, f2i(1.0))) == 1, str((var(y, 0x0F000317), var(y, 0x0F000314))))
    fr(y, hit=1)
    fr(y, S4)
    y.shift(0x2B)
    c1 = var(y, 0x0F000317), var(y, 0x0F000314)
    y.shift(0x2C)
    a = fr(y)
    y.shift(0x2D)
    c2 = var(y, 0x0F000317), var(y, 0x0F000314)
    check('Z the chained smash: no charge (hold -> its attack 0x2D at once), VAR_20 %g through start / hold / attack'
          % CH_KB, a == [(0x2D, 1)] and c1 == (19.0, c1[1]) and abs(c1[1] - CH_KB) < 1e-6 and c2[0] == 19.0 and
          abs(c2[1] - CH_KB) < 1e-6, str((c1, a, c2)))
    fr(y, hit=1)
    fr(y, SS)
    y.shift(0x153)
    check('Z the chained special: full knockback (VAR_20 0), VAR_23 4 + 16', var(y, 0x0F000314) == 0.0 and
          var(y, 0x0F000317) == 20.0, str((var(y, 0x0F000314), var(y, 0x0F000317))))
    y = mk(s=0)
    y.shift(0x2B)
    y.shift(0x2C)
    a = [fr(y) for _ in range(3)]
    check('Z a smash not chained: charges (no request in its hold), VAR_20 0', a == [[]] * 3 and
          var(y, 0x0F000314) == 0.0)
    y = mk()
    fr(y, hit=1)
    fr(y, S3)
    y.shift(0x28)
    y.shift(0)
    y.shift(0x29)
    check('Z a tilt after the chained one ended (not chained): VAR_20 0, VAR_23 2', var(y, 0x0F000314) == 0.0 and
          var(y, 0x0F000317) == 2.0)
    # Highway Star: Yuya's VAR_26 (2 claimed) carries the chain: 6 in a chained normal; his hit adds 1
    y = mk()
    y.floats[VAR + 2] = 2.0
    fr(y, hit=1)
    fr(y, S3)
    y.shift(0x28)
    v6 = y.var(2)
    y.shift(0)
    check('Z VAR_26: 6 while the chained normal runs, 2 after', v6 == 6.0 and y.var(2) == 2.0, str((v6, y.var(2))))
    y = mk()
    y.floats[VAR + 2] = 2.0
    fr(y)
    y.floats[VAR + 2] = 3.0                      # Highway Star's report: he hit
    a = fr(y)
    b = fr(y, HI4)
    check('Z Highway Star\'s hit (VAR_26 3) opens Yuya\'s chain', a == [] and b == [(0x31, 1)], str((a, b)))
    for claim, hit, want3, want26 in ((2.0, 0, 0.0, 2.0), (2.0, 1, 0.0, 3.0 + HURT26), (6.0, 0, CH_KB, 6.0),
                                      (6.0, 1, CH_KB, 7.0 + HURT26)):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=claim, motion=0x253, frame=5.0, scale=1.0)
        L.hit = hit
        L.frame()
        got = (L.floats.get(0x0F000303, 0.0), L.shared(1, 2))
        check('Z Highway Star, Yuya\'s VAR_26 %g, %s: his VAR_3 %g, VAR_26 -> %g' % (claim, 'his hit' if hit else
              'no hit', want3, want26), abs(got[0] - want3) < 1e-6 and got[1] == want26, str(got))



AC_DMG, AC_KB, AC_RATE = 0.4, 0.5, 1.5                  # yuya.c / tico.c yy_ac_dmg / yy_ac_kb / yy_ac_rate
AC_KB_HS = 0.75                                          # tico.c yy_ac_kb (Highway Star's: no hitstun x for him)
AC_KB_SMASH, AC_STUN_SMASH = 0.4, 3.75                   # yuya.c yy_ac_kb_smash / yy_ac_stun_smash (1219p)
AC_FN_CUT = 6.0                                          # yuya.c yy_ac_fn_cut (1219p)
AC_OFF = (0x25, 0x28, 0x2B, 0x152)                      # the autocombos: Stand off jab 1 -> forward tilt -> side smash
AC_ON = (0x25, 0x2A, 0x2B, 0x153)                       # -> neutral special; Stand on ... down tilt ... side special


def autocombo_checks(path, cpath, tpath, tcpath):
    """AC: the autocombo (README "Autocombo"); SH: the cancel chain on a shield, Stand on and off"""
    S3, HI3, LW3, S4, HI4, SN, SS = 0x2, 0x4, 0x8, 0x10, 0x20, 0x1000, 0x2000
    HURT, SHIELD, BOTH = 2, 4, 6

    def mk(on=1.0, s=0x25, held=True, air=False, claim=None):
        y = spec_yuya(path, cpath, on=on, air=air)
        if claim is not None:
            y.floats[VAR + 2] = claim
        y.held = {0} if held else set()
        y.shift(s)
        return y

    def fr(y, cmd=0, stop=0, hit=0, held=True):
        y.held = {0} if held else set()
        y.hit = hit
        y.gset('global24', cmd)
        y.gset('global3', stop)
        y.requests = []
        y.run('func_82')
        return list(y.requests)

    def var(y, a, d=0.0):
        return y.floats.get(a, d)

    def st(y):
        return int(var(y, 0x0F000317))

    def lag(y, hit, n=4, held=True, cmd=0):
        """the hit's frame and n - 1 more of hitlag (global3 1), then the first open frame"""
        out = [fr(y, cmd, stop=1, hit=hit, held=held)] + [fr(y, stop=1, held=held) for _ in range(n - 1)]
        return out, fr(y, held=held)

    check('AC yy_ac_dmg %g, yy_ac_kb %g, yy_ac_rate %g (yuya.c); Highway Star\'s (tico.c) %g / %g / %g' % (
          AC_DMG, AC_KB, AC_RATE, AC_DMG, AC_KB_HS, AC_RATE),
          all(abs(i2f(mk().run(n)) - v) < 1e-6 and abs(i2f(LumaSp(tpath, tcpath).run(n)) - w) < 1e-6
              for n, v, w in (('yy_ac_dmg', AC_DMG, AC_DMG), ('yy_ac_kb', AC_KB, AC_KB_HS),
                              ('yy_ac_rate', AC_RATE, AC_RATE))))
    # the whole autocombo, each step on the first frame after hitlag, attack held throughout, every step a hurtbox
    for on, seq, what in ((0.0, AC_OFF, 'Stand off'), (1.0, AC_ON, 'Stand on')):
        y = mk(on)
        a = fr(y)
        before, got1 = lag(y, HURT)
        y.shift(seq[1])
        t = (st(y), var(y, 0x0F000314), var(y, POWER_MUL_5TH, 1.0))
        r = fr(y)
        rate1 = y.mrate
        b2, got2 = lag(y, HURT)
        y.shift(seq[2])
        y.shift(seq[2] + 1)
        hold = fr(y)
        y.shift(seq[2] + 2)
        m = (st(y), var(y, 0x0F000314), var(y, POWER_MUL_5TH, 1.0))
        fr(y)
        rate2 = y.mrate
        b3, got3 = lag(y, HURT)
        y.mrate = None
        y.shift(seq[3])
        e = (st(y), var(y, 0x0F000314), var(y, POWER_MUL_5TH, 1.0))
        fr(y)
        rate3 = y.mrate
        b4, got4 = lag(y, HURT)
        check('AC %s: jab 1 (attack held) hits a hurtbox -> 0x%X on the first frame after hitlag, then 0x%X (no charge: '
              'its hold asks 0x%X at once), then 0x%X; nothing after the special' % ((what,) + seq[1:3] + (seq[2] + 2,
                                                                                     seq[3])),
              a == [] and before == [[]] * 4 and got1 == [(seq[1], 1)] and b2 == [[]] * 4 and got2 == [(seq[2], 1)] and
              hold == [(seq[2] + 2, 1)] and b3 == [[]] * 4 and got3 == [(seq[3], 1)] and got4 == [] and b4 == [[]] * 4,
              str((a, before, got1, got2, hold, got3, got4)))
        check('AC %s: the tilt and the smash are autocombo steps (VAR_23 + 2048, attack held + 1024; VAR_20 = %g the '
              'tilt, %g the smash (1219p), POWER_MUL_5TH %g, motion rate %g); the special full (VAR_20 0, POWER_MUL_5TH '
              '1, its own rate), VAR_23 + 8192 (the autocombo\'s special, 1219p)'
              % (what, AC_KB, AC_KB_SMASH, AC_DMG, AC_RATE),
              t[0] & 0x800 and t[0] & 0x400 and t[0] % 8 == 2 and abs(t[1] - AC_KB) < 1e-6 and abs(t[2] - AC_DMG) < 1e-6
              and r == [] and rate1 == AC_RATE and m[0] & 0x800 and m[0] % 8 == 3 and abs(m[1] - AC_KB_SMASH) < 1e-6
              and abs(m[2] - AC_DMG) < 1e-6 and rate2 == AC_RATE and not e[0] & 0x800 and e[0] & 0x2000 and
              e[1] == 0.0 and e[2] == 1.0 and rate3 is None, str((t, rate1, m, rate2, e, rate3)))
    # jab 1 itself: full (nothing written but the resets)
    y = mk(0.0)
    check('AC jab 1: full damage and knockback (VAR_20 0, POWER_MUL_5TH 1), its rate not touched',
          var(y, 0x0F000314) == 0.0 and var(y, POWER_MUL_5TH, 1.0) == 1.0 and (fr(y) == [] and y.mrate is None),
          str((var(y, 0x0F000314), var(y, POWER_MUL_5TH), y.mrate)))
    # the rate is set only out of hitlag (the hit stop holds the motion)
    y = mk(0.0)
    lag(y, HURT)
    y.shift(0x28)
    y.mrate = None
    fr(y, stop=1)
    r1 = y.mrate
    fr(y)
    check('AC the autocombo tilt\'s rate: not set in hitlag, %g on the next frame' % AC_RATE,
          r1 is None and y.mrate == AC_RATE, str((r1, y.mrate)))
    # Highway Star's report (Stand on: his hits): VAR_26 + 1 and + 256 a hurtbox, + 512 a shield
    for k26, want, what in ((3.0 + HURT26, [(0x2A, 1)], 'a hurtbox (VAR_26 3 + 256) -> down tilt'),
                            (3.0 + SHIELD26, [], 'a shield (3 + 512) -> nothing'),
                            (3.0 + HURT26 + SHIELD26, [], 'a hurtbox and a shield (3 + 768) -> nothing'),
                            (3.0, [], 'the hit without its kind (3: an older Highway Star) -> nothing')):
        y = mk(1.0, claim=2.0)
        fr(y)
        y.floats[VAR + 2] = k26
        got = fr(y)
        check('AC Stand on, Highway Star\'s jab report %s' % what, got == want, str(got))
    y = mk(1.0, claim=2.0)
    fr(y)
    y.floats[VAR + 2] = 3.0 + HURT26
    fr(y)
    y.shift(0x2A)
    check('AC Stand on: Yuya\'s VAR_26 2 + 4 (chained) + 128 (an autocombo step) in the down tilt, 2 after it',
          y.var(2) == 134.0, str(y.var(2)))
    y.shift(0)
    check('AC ... 2 after it', y.var(2) == 2.0, str(y.var(2)))
    # no autocombo on a shield, from jab 1 or any later step; a hurtbox and a shield in the same move: none either
    for on, seq, what in ((0.0, AC_OFF, 'Stand off'), (1.0, AC_ON, 'Stand on')):
        for hit, name in ((SHIELD, 'shielded'), (BOTH, 'a shield and a hurtbox at once')):
            y = mk(on)
            _b, got = lag(y, hit)
            more = [fr(y) for _ in range(5)]
            check('AC %s: jab 1 %s, attack held -> no autocombo' % (what, name), got == [] and more == [[]] * 5,
                  str((got, more)))
        y = mk(on)
        lag(y, HURT)
        y.shift(seq[1])
        fr(y)
        _b, got = lag(y, SHIELD)
        press = fr(y, S4)
        check('AC %s: the autocombo\'s tilt shielded -> no smash; a smash pressed then (the chain: open on a shield) -> '
              'the side smash' % what, got == [] and press == [(0x2B, 1)], str((got, press)))
        y.shift(0x2B)
        check('AC %s: ... that smash is the chain\'s, not the autocombo\'s (VAR_20 %g, POWER_MUL_5TH 1, no + 2048)'
              % (what, CH_KB), abs(var(y, 0x0F000314) - CH_KB) < 1e-6 and var(y, POWER_MUL_5TH, 1.0) == 1.0 and
              not st(y) & 0x800, str((st(y), var(y, 0x0F000314), var(y, POWER_MUL_5TH))))
        y = mk(on)
        lag(y, HURT)
        y.shift(seq[1])
        fr(y)
        lag(y, HURT)
        y.shift(seq[2])
        y.shift(seq[2] + 1)
        fr(y)
        y.shift(seq[2] + 2)
        fr(y)
        _b, got = lag(y, SHIELD)
        check('AC %s: the autocombo\'s smash shielded -> no special' % what, got == [], str(got))
    # attack let go: before the hit, in hitlag, before the next step; not held at the jab's start (a buffered jab)
    y = mk(0.0)
    fr(y, held=False)
    _b, got = lag(y, HURT)
    check('AC attack let go before the hit (held again after) -> no autocombo', got == [], str(got))
    y = mk(0.0)
    fr(y)
    b, got = lag(y, HURT, held=False)
    check('AC attack let go in hitlag -> no autocombo', got == [], str((b, got)))
    y = mk(0.0)
    fr(y)
    out = [fr(y, stop=1, hit=HURT)] + [fr(y, stop=1) for _ in range(3)] + [fr(y, held=False)]
    check('AC attack let go on the first open frame -> no autocombo', out == [[]] * 5, str(out))
    y = mk(0.0, held=False)
    _b, got = lag(y, HURT)
    check('AC jab 1 started without attack held (a buffered jab), held after -> no autocombo', got == [], str(got))
    y = mk(0.0)
    lag(y, HURT)
    y.shift(0x28)
    fr(y)
    fr(y, held=False)
    _b, got = lag(y, HURT)
    check('AC attack let go during the autocombo\'s tilt (held again) -> the tilt\'s hit gives no smash', got == [],
          str(got))
    y = mk(0.0)
    lag(y, HURT)
    y.held = set()
    y.shift(0x28)
    check('AC attack let go on the step\'s first frame: the tilt runs but the autocombo is over (no + 1024)',
          st(y) & 0x800 and not st(y) & 0x400, str(st(y)))
    # every step must connect: a whiffed tilt with attack held -> nothing
    y = mk(0.0)
    lag(y, HURT)
    y.shift(0x28)
    got = [fr(y) for _ in range(30)]
    check('AC the autocombo\'s tilt whiffs (attack held 30 frames) -> nothing', got == [[]] * 30, str(got[:3]))
    y = mk(0.0)
    got = [fr(y) for _ in range(30)]
    check('AC jab 1 whiffs, attack held -> nothing', got == [[]] * 30)
    # a different input still uses the normal chain (it goes first, and the autocombo is over)
    for on, cmd, want, what in ((0.0, LW3, 0x2A, 'down tilt pressed (Stand off: not the autocombo\'s forward tilt)'),
                                (1.0, S3, 0x28, 'forward tilt pressed (Stand on: not the autocombo\'s down tilt)'),
                                (0.0, SS, 0x153, 'side special pressed')):
        y = mk(on)
        fr(y)
        _b, got = lag(y, HURT, cmd=cmd)
        y.shift(want)
        check('AC jab 1 hits a hurtbox, attack held, %s -> 0x%X, the chain\'s (no + 2048 / + 1024)' % (what, want),
              got == [(want, 1)] and not st(y) & 0xC00, str((got, st(y))))
    # Stand Rush (G8): no special; the normals still go on
    y = mk(0.0)
    y.gset('yy_rush_on', 1)
    y.floats[VAR + 7] = 1.0
    lag(y, HURT)
    y.shift(0x28)
    fr(y)
    _b, g2 = lag(y, HURT)
    y.shift(0x2B)
    y.shift(0x2C)
    fr(y)
    y.shift(0x2D)
    fr(y)
    _b, g3 = lag(y, HURT)
    check('AC Stand Rush on: the tilt -> the smash, then no special', g2 == [(0x2B, 1)] and g3 == [], str((g2, g3)))
    # the air: no autocombo (jab 1 is a ground move; an aerial held through its hit -> nothing)
    y = mk(0.0, s=0x34, air=True)
    _b, got = lag(y, HURT)
    check('AC the air: an aerial hits a hurtbox with attack held -> nothing', got == [], str(got))
    y = mk(0.0)
    y.gset('global18', 2)
    _b, got = lag(y, HURT)
    check('AC jab 1 in the air (off a ledge) -> no autocombo', got == [], str(got))
    # 1219p ("make it so stand off dash attack can start autocombos and is treated the same as jab"): the Stand-off dash
    # attack (jab 1's clip, a jab step) starts one as jab 1 does; the Stand-on one (Highway Star's lunge, no step) not
    y = mk(0.0, s=0x27)
    live = st(y)
    _b, got = lag(y, HURT)
    y.shift(0x28)
    t2 = (st(y), var(y, 0x0F000314))
    check('AC the Stand-off dash attack (jab 1\'s clip) hits, attack held -> the autocombo\'s forward tilt (1219p: '
          'as jab 1: step 1 + 1024 live; the tilt + 2048, VAR_20 %g)' % AC_KB,
          live % 8 == 1 and live & 0x400 and got == [(0x28, 1)] and t2[0] & 0x800 and abs(t2[1] - AC_KB) < 1e-6,
          str((live, got, t2)))
    y = mk(0.0, s=0x27, held=False)
    _b, got = lag(y, HURT)
    check('AC the Stand-off dash attack started without attack held -> no autocombo (as jab 1)', got == [], str(got))
    y = mk(1.0, s=0x27)
    _b, got = lag(y, HURT)
    check('AC the Stand-on dash attack (Highway Star\'s lunge, no step) -> no autocombo', got == [] and st(y) % 8 == 0,
          str((got, st(y))))
    # hitlag: however long, the step waits for it
    y = mk(0.0)
    b, got = lag(y, HURT, n=12)
    check('AC 12 frames of hitlag: nothing in them, the tilt on the 13th', b == [[]] * 12 and got == [(0x28, 1)],
          str((b, got)))
    # the queries: one reader, hurtbox (mask 2) and shield (mask 4)
    y = mk(0.0)
    y.calls = []
    fr(y)
    masks = sorted({c[1][1] for c in y.calls if c[0] == 0x2E and c[1][:1] == (0x2726,)})
    check('AC / SH Yuya\'s hit query: AttackModule(0x2726) with mask 2 (a hurtbox) and 4 (a shield)', masks == [2, 4],
          str(masks))

    # SH: the cancel chain on a shield, Stand off (his own hit) and Stand on (Highway Star's report, VAR_26 + 1 + 512)
    rows = [('jab', 0x25, False, S3, 0x28), ('forward tilt', 0x28, False, S4, 0x2B), ('down tilt', 0x2A, False, SN, 0x152),
            ('side smash', 0x2D, False, SS, 0x153), ('up smash', 0x30, False, SN, 0x152), ('aerial', 0x34, True, SS, 0x153)]
    for on, what in ((0.0, 'Stand off (his hit, mask 4)'), (1.0, 'Stand on (Highway Star\'s, VAR_26 3 + 512)')):
        for name, s0, air, cmd, want in rows:
            y = mk(on, s=s0, air=air, held=False, claim=2.0)
            fr(y, held=False)
            if on:
                y.floats[VAR + 2] = 3.0 + SHIELD26
                b, got = [fr(y, stop=1, held=False)], fr(y, cmd, held=False)
            else:
                b, got = [fr(y, stop=1, hit=SHIELD, held=False)], fr(y, cmd, held=False)
            check('SH %s: %s shielded, then 0x%X pressed -> 0x%X' % (what, name, cmd, want),
                  b == [[]] and got == [(want, 1)], str((b, got)))
    # a press buffered through the shield's hitlag fires on the first frame after it
    for on in (0.0, 1.0):
        y = mk(on, held=False, claim=2.0)
        seq = [fr(y, HI3, held=False), fr(y, held=False)]
        if on:
            y.floats[VAR + 2] = 3.0 + SHIELD26
            seq += [fr(y, stop=1, held=False) for _ in range(6)]
        else:
            seq += [fr(y, stop=1, hit=SHIELD, held=False)] + [fr(y, stop=1, held=False) for _ in range(5)]
        seq.append(fr(y, held=False))
        check('SH Stand %s: up tilt pressed in the startup, the jab shielded (6 frames of shield hitlag) -> the up tilt '
              'on the first frame after it' % ('on' if on else 'off'), seq[:-1] == [[]] * 8 and seq[-1] == [(0x29, 1)],
              str(seq))
    # Highway Star's side: his report on a hurtbox / a shield / both, once per move for the + 1
    for claim, hit, want, what in ((2.0, HURT, 3.0 + HURT26, 'a hurtbox'), (2.0, SHIELD, 3.0 + SHIELD26, 'a shield'),
                                   (2.0, BOTH, 3.0 + HURT26 + SHIELD26, 'both'), (6.0, SHIELD, 7.0 + SHIELD26,
                                                                                  'a shield, a chained normal'),
                                   (2.0, 0, 2.0, 'a whiff')):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=claim, motion=0x253, frame=5.0, scale=1.0)
        L.hit = hit
        L.frame()
        check('SH Highway Star\'s report, %s: Yuya\'s VAR_26 %g -> %g' % (what, claim, want), L.shared(1, 2) == want,
              str(L.shared(1, 2)))
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x253, frame=5.0, scale=1.0)
    L.hit = HURT
    L.frame()
    L.slot(1, x=10.0, y=20.0, on=1.0, claim=L.shared(1, 2), motion=0x253, frame=6.0, scale=1.0)
    L.hit = SHIELD
    L.frame()
    check('SH Highway Star: a hurtbox, then a shield next frame: + 1 once, both kinds (VAR_26 3 + 768)',
          L.shared(1, 2) == 3.0 + HURT26 + SHIELD26, str(L.shared(1, 2)))
    # Highway Star in an autocombo step (VAR_26 + 128): his knockback, damage and rate; else as before
    for claim, k3, pm, rate, what in ((134.0, AC_KB_HS, AC_DMG, AC_RATE, 'an autocombo step (2 + 4 + 128)'),
                                      (6.0, CH_KB, 1.0, 1.0, 'a chained normal (6)'), (2.0, 0.0, 1.0, 1.0, 'a move (2)')):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=claim, motion=0x256, frame=2.0, scale=1.0)
        L.frame()
        a = (L.floats.get(0x0F000303, 0.0), L.floats.get(POWER_MUL_5TH, 1.0), L.rate)
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=claim, motion=0x256, frame=2.0 + rate, scale=1.0)
        L.frame()
        b = L.rate
        check('AC Highway Star, %s: his VAR_3 %g, POWER_MUL_5TH %g, his paired motion at %g (started and kept)'
              % (what, k3, pm, rate), abs(a[0] - k3) < 1e-6 and abs(a[1] - pm) < 1e-6 and a[2] == rate and b == rate,
              str((a, b)))


# ---------------------------------------------------------------------------------------------------------------- bug 1216
GB_MOVES = {0x255: (14.333, 12), 0x257: (26.0, 14), 0x25F: (51.429, 12), 0x260: (51.429, 12), 0x263: (50.89, 12),
            0x264: (50.89, 12)}    # tico.c yy_gb_*: the GOBACK moves, (GOBACK start, its 2n frames)


def glide_checks(path, cpath):
    """GB: a GOBACK move cut short: Highway Star's glide back (tico.c yy_gb_*)"""
    def mk():
        L = LumaSp(path, cpath)
        L.run('func_43')
        return L

    T = mk()

    def target(ym, f, x=10.0, y=20.0, lr=1.0):
        """his place with no glide (a fresh placement)"""
        T.slot(1, x=x, y=y, lr=lr, on=1.0, claim=2.0, motion=ym, frame=f, scale=1.0)
        T.run('yy_gb_reset')
        T.frame()
        return T.pos

    def put(L, ym, f, x=10.0, y=20.0, lr=1.0, **k):
        L.slot(1, x=x, y=y, lr=lr, on=k.pop('on', 1.0), claim=2.0, motion=ym, frame=f, scale=1.0, **k)
        L.frame()
        return L.pos

    def blend(t, s, w):
        return tuple(a + (b - a) * w for a, b in zip(t, s))

    def play(L, ym, a, b):
        for f in range(a, b + 1):
            p = put(L, ym, float(f))
        return p

    # each GOBACK move cut at a frame before its GOBACK (a chain into the jab), then mid-GOBACK (Wait)
    for ym, (g0, n) in sorted(GB_MOVES.items()):
        for cut, into in ((int(g0) - 4, 0x253), (int(g0) + 3, 0x0)):
            L = mk()
            start = play(L, ym, 0, cut)
            got, want = [], []
            for k in range(1, n + 3):
                got.append(put(L, into, float(k - 1)))
                w = (max(n - k, 0) / float(n)) ** 3.25
                want.append(blend(target(into, float(k - 1)), start, w))
            check('GB 0x%X cut on frame %d (%s its GOBACK at %g) into 0x%X: %d frames back to his place, eased '
                  '((left / %d) ^ 3.25), then on it' % (ym, cut, 'before' if cut < g0 else 'into', g0, into, n, n),
                  all(near(u, v) for u, v in zip(got, want)), str([(u, v) for u, v in zip(got, want) if not near(u, v)][:2]))
    # played to its end: no glide (the motion's own GOBACK brought him back)
    L = mk()
    play(L, 0x255, 0, 30)
    got = put(L, 0x0, 0.0)
    check('GB forward tilt played past its GOBACK (frame 30) -> Wait: at his place at once', near(got, target(0x0, 0.0)),
          str(got))
    # the same move again (a restart: its frame back to 0) glides too; the air / ground switch is the same move
    L = mk()
    start = play(L, 0x255, 0, 9)
    got = put(L, 0x255, 0.0)
    check('GB forward tilt restarted on frame 9 (its frame back to 0): the glide', near(got, blend(
        target(0x255, 0.0), start, (11 / 12.0) ** 3.25)), str((got, start)))
    L = mk()
    play(L, 0x25F, 20, 30)
    got = put(L, 0x260, 31.0)
    check('GB air side special landing (0x25F frame 30 -> 0x260 frame 31): the same move, no glide',
          near(got, target(0x260, 31.0)), str(got))
    # hitlag: Yuya's frame still
    L = mk()
    play(L, 0x255, 0, 9)
    got = [put(L, 0x255, 9.0) for _ in range(3)]
    check('GB hitlag (Yuya\'s frame standing still): no glide', all(near(g, target(0x255, 9.0)) for g in got), str(got))
    # every other move snaps (the dash attack, which has no GOBACK, among them)
    bad = []
    for ym in [m for m in range(0x253, 0x267) if m not in GB_MOVES]:
        L = mk()
        play(L, ym, 0, 40 if ym == 0x254 else 12)
        got = put(L, 0x0, 0.0)
        if not near(got, target(0x0, 0.0)):
            bad.append('0x%X %s' % (ym, got))
    check('GB every other StandOn motion cut short: at his place at once (a snap)', not bad, '; '.join(bad))
    # the live target: Yuya moving on during the glide
    L = mk()
    start = play(L, 0x255, 0, 9)
    got, want = [], []
    for k in range(1, 6):
        got.append(put(L, 0x0, float(k - 1), x=10.0 + 3 * k))
        want.append(blend(target(0x0, float(k - 1), x=10.0 + 3 * k), start, ((12 - k) / 12.0) ** 3.25))
    check('GB the glide goes to where he belongs now (Yuya walking on: his place moves with him)',
          all(near(u, v) for u, v in zip(got, want)), str((got, want)))
    # Yuya turning mid-glide: the start mirrored about Yuya's X
    L = mk()
    start = play(L, 0x255, 0, 9)
    put(L, 0x0, 0.0)
    got = put(L, 0x0, 1.0, lr=-1.0)
    want = blend(target(0x0, 1.0, lr=-1.0), (20.0 - start[0], start[1], start[2]), (10 / 12.0) ** 3.25)
    check('GB Yuya turns mid-glide: its start mirrored about his X', near(got, want), str((got, want)))
    # the snaps: Stand off / hidden / a mode / dead / a jump (Training's reset) / another owner
    def snapped(change, what):
        L = mk()
        play(L, 0x255, 0, 9)
        put(L, 0x0, 0.0)
        a = change(L)
        b = put(L, 0x0, 3.0)
        check('GB %s mid-glide: the glide over (at his place, and no glide after)' % what, near(b, target(0x0, 3.0)) and
              (a is None or a), str((a, b)))
    snapped(lambda L: near(put(L, 0x0, 1.0, on=0.0), target(0x0, 1.0)), 'the Stand toggled off and on')
    snapped(lambda L: near(put(L, 0x0, 1.0, hide=1.0), target(0x0, 1.0)), 'Highway Star hidden (Yuya hit) and back')
    snapped(lambda L: put(L, 0x0, 1.0, mode=9.0) and None, 'a mode (VAR_31 9: he waits where he is)')
    snapped(lambda L: put(L, 0x0, 1.0, status=0xB1) and None, 'Yuya dead (and back)')
    snapped(lambda L: put(L, 0x0, 1.0, status=0xB2) and None, 'Yuya respawning (0xB2)')
    L = mk()
    play(L, 0x255, 0, 9)
    put(L, 0x0, 0.0)
    got = put(L, 0x0, 1.0, x=90.0)
    check('GB Yuya\'s place jumping 80 in a frame (Training\'s reset): at his place at once',
          near(got, target(0x0, 1.0, x=90.0)), str(got))
    L = mk()
    play(L, 0x255, 0, 9)
    put(L, 0x0, 0.0)
    L.slot(1, kind=0x10)                        # slot 1 no longer Yuya; another (made, unclaimed) in slot 2
    L.slot(2, x=10.0, y=20.0, on=1.0, claim=1.0, motion=0x0, frame=1.0, scale=1.0)
    L.frame()
    check('GB another owner (his Yuya gone, another found): at the new one\'s place at once',
          L.G('yy_slot') == 2 and near(L.pos, target(0x0, 1.0)), str((L.G('yy_slot'), L.pos)))


# 1219l (tools/yuya_followups_acmd.py G7_*, picked): 5 small hits 5 frames apart from ASBR's first landing (16), set
# knockback, the motion at rate 0.65, the final hit (the game script's Extra_Special_Hitbox) on follow-up frame 41
DH_FRAMES = [16, 21, 26, 31, 36]
DH_DMG = [3.5] * 5
DH_RATE, DH_FINAL = 0.65, 41
DH_OFF = 23                                 # its ME_STAND_DISAPPEARANCE (anm 13), 0-based at rate 1
DH_PLACE = (14.0, 6.0)                      # the final hit's place ((forward, up) x Yuya's size)
HITSTUN, HITSTOP = 0x0F000058, 0x0F00005B   # + 8 x slot: hitstun / hitstop left


def followup_checks(ypath, ycpath, tpath, tcpath):
    """FU: bug 1216 G1 (the command grab's throw plays spa_08_hit) and G7 (the dash attack's follow-up)"""
    # G1: the throw's motion
    y = spec_yuya(ypath, ycpath)
    got = []
    for cmd, on in ((1, 1.0), (0, 1.0), (1, 0.0)):
        y.gset('yy_n_cmd', cmd)
        y.floats[VAR] = on
        got.append(y.run('yy_standon_motion', 0x78))
    check('FU G1 ThrowF (0x78): the command grab\'s -> StandOnSpecialNHit 0x265 (whatever the Stand flag); a plain one '
          'stays ThrowF', got == [0x265, 0x78, 0x265], str([hex(g) for g in got]))
    y = spec_yuya(ypath, ycpath)
    y.gset('yy_n_cmd', 1)
    y.ints[0x11000002] = 0x78
    y.shift(0x3E)
    y.run('func_1082')
    check('FU G1 the command grab\'s Throw status: plays 0x265, its throw kind (int 0x11000002) still 0x78 (ThrownF)',
          y.motion == 0x265 and y.ints[0x11000002] == 0x78, '0x%X' % y.motion)
    y = spec_yuya(ypath, ycpath)
    y.ints[0x11000002] = 0x78
    y.shift(0x3E)
    y.run('func_1082')
    check('FU G1 a plain forward throw: ThrowF (0x78)', y.motion == 0x78, '0x%X' % y.motion)

    # G7, Highway Star: his lunge's hit -> the fighter it hit, in VAR_26
    def hs(victim=None, motion=0x254):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=motion, frame=20.0, scale=1.0)
        L.frame()
        if victim is not None:
            L.slot(2, kind=0x10, x=L.pos[0] + 3.0, y=20.0, **victim)
        return L

    def run(L, hits, motion=0x254, between=None):
        out = []
        for i, h in enumerate(hits):
            if between:
                between(L, i)
            L.slot(1, x=10.0, y=20.0, on=1.0, claim=L.shared(1, 2), motion=motion, frame=20.0 + i, scale=1.0)
            L.hit = h
            L.frame()
            out.append(L.shared(1, 2))
        return out
    HIT, SHIELD = {2: 1, 6: 1}, {2: 0, 6: 1}
    L = hs(dict(status=0x45))
    got = run(L, [HIT, {}, {}])
    check('FU G7 his lunge hits a fighter (slot 2, Damage 0x45): VAR_26 2 -> 3 (the chain) + 8 x 3 = 27, once (+ 256: a hurtbox)',
          got == [27.0 + HURT26] * 3, str(got))
    L = hs(dict(status=0))
    got = run(L, [HIT] + [{}] * 9)
    check('FU G7 the hit fighter in no damage status, no hitstun / hitstop (invincible): no follow-up (9 frames)',
          got == [3.0 + HURT26] * 10, str(got))
    L = hs(dict(status=0))
    got = run(L, [HIT] + [{}] * 5, between=lambda L, i: L.slot(2, kind=0x10, x=L.pos[0] + 3.0, y=20.0,
                                                               status=0x45 if i == 3 else 0))
    check('FU G7 ... its damage status a few frames late (hitlag): found then', got[:3] == [3.0 + HURT26] * 3 and got[3] == 27.0 + HURT26,
          str(got))
    L = hs(dict(status=0))
    got = run(L, [HIT] + [{}] * 9, between=lambda L, i: L.slot(2, kind=0x10, x=L.pos[0] + 3.0, y=20.0,
                                                               status=0x45 if i >= 9 else 0))
    check('FU G7 ... too late (past yy_dh_look(), 8 frames): no follow-up', got[-1] == 3.0 + HURT26, str(got))
    L = hs(dict(status=0))
    L.floats[0x0F000058 + 8 * 2] = 12.0
    got = run(L, [HIT])
    check('FU G7 ... hitstun (slot var 0x0F000058 + 8 x slot) counts as hit', got == [27.0 + HURT26], str(got))
    L = hs(dict(status=0x45))
    got = run(L, [SHIELD, {}])
    check('FU G7 his lunge shielded: the chain\'s 3 (+ 512: a shield), no follow-up', got == [3.0 + SHIELD26] * 2,
          str(got))
    L = hs(dict(status=0x45), motion=0x253)
    got = run(L, [HIT, {}], motion=0x253)
    check('FU G7 another move\'s hit (the jab): no follow-up', got == [3.0 + HURT26] * 2, str(got))
    L = hs()
    L.slot(2, kind=0x10, x=L.pos[0] + 60.0, y=20.0, status=0x45)
    got = run(L, [HIT])
    check('FU G7 the only fighter in damage 60 away (past 40 x his size): no follow-up', got == [3.0 + HURT26], str(got))
    L = hs(dict(status=0x45))
    L.teams = {1: 0, 2: 0}
    got = run(L, [HIT])
    check('FU G7 the only fighter in damage on Yuya\'s team (TEAM_OF): no follow-up', got == [3.0 + HURT26], str(got))
    L = hs()
    L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x254, frame=20.0, scale=1.0, status=0x45)
    got = run(L, [HIT])
    check('FU G7 Yuya himself is never the victim', got == [3.0 + HURT26], str(got))
    # Highway Star in the follow-up: where his lunge left him, his C00HsAttackDashHit
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    for f in range(25, 31):
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x254, frame=float(f), scale=1.0)
        L.frame()
    at = L.pos
    got = []
    for f in range(0, 12):
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x266, frame=float(f), scale=1.0)
        L.frame()
        got.append(L.pos)
    check('FU G7 Highway Star through the follow-up: held at his lunge\'s place (dash attack frame 30), playing 0x95',
          all(near(g, at) for g in got) and L.motion == 0x95, str((at, got[:2], L.motion)))

    # G7, Yuya: the follow-up
    def dash(k26, on=1.0, sc=1.15):
        y = spec_yuya(ypath, ycpath, on=on)
        y.floats[VAR + 5] = sc
        y.px, y.py = 10.0, 0.0
        y.shift(0x27)
        y.run('func_272')
        y.floats[VAR + 2] = k26
        y.floats[POS + 4 * 2], y.floats[POS + 4 * 2 + 1], y.floats[POS + 4 * 2 + 3] = 40.0, 5.0, -1.0
        return y
    y = dash(27.0)
    m0 = y.motion
    y.mframe = 20.0
    y.run('func_273')
    check('FU G7 Stand-on dash attack (0x254), VAR_26 27 (his report: slot 2): -> StandOnAttackDashHit 0x266 from 0, '
          'VAR_26 back to 3', m0 == 0x254 and y.motion == 0x266 and y.mframe == 0.0 and y.var(2) == 3.0 and
          y.G('yy_dh_s') == 2, str((hex(m0), hex(y.motion), y.mframe, y.var(2))))
    rate = [i2f(c[1][1]) for c in y.calls if c[0] == 0x12 and c[1][:1] == (0x4,)]
    check('FU G7 (1219l) the follow-up\'s motion at rate %g (the user: "far too fast"), its hit record from 0 (0x2724)'
          % DH_RATE, rate and abs(rate[-1] - DH_RATE) < 1e-4 and y.count(0x2E, (0x2724,)) >= 1, str(rate))
    hits, clears, stand, reqs, fxs, path = [], [], [], [], [], []
    s = 2
    sc = 1.15
    y.floats[HITSTUN + 8 * s] = 0.0
    for t in range(1, 50):
        y.calls, y.requests = [], []
        y.mframe = float(min(t, 27))
        y.ended = t >= 27
        if t == 17:
            y.hit27 = 1                                 # the first small box (frame 16) hit him
            y.floats[HITSTUN + 8 * s] = 30.0            # in hitstun from it (no hitstop: DisableHitlag)
        y.run('func_273')
        for sid, a in y.calls:
            if sid == 0x2E and a[0] == 0x272C:
                hits.append((t, a))
            if sid == 0x2E and a[0] == 0x2719:
                clears.append(t)
            if sid == 0x1C and a[0] == 0x3:
                fxs.append((t, a[1], tuple(round(i2f(w), 3) for w in a[2:5])))
        stand.append(y.var(0))
        reqs.append((t, list(y.requests)))
        path.append((round(y.floats[POS + 4 * s], 3), round(y.floats[POS + 4 * s + 1], 3)))
    ft = [t for t, a in hits]
    check('FU G7 (1219l) the small hits on frames %s (tools/yuya_followups_acmd.py G7_SMALL / G7_GAP), each box '
          'cleared the next frame' % DH_FRAMES, ft == DH_FRAMES and all(t + 1 in clears for t in ft), str((ft, clears)))
    dm = [round(i2f(a[4]), 3) for t, a in hits]
    check('FU G7 (1219l) their damage %s: %g %%' % (DH_DMG, sum(DH_DMG)), dm == DH_DMG, str(dm))
    t, a = hits[0]
    vals = dict(id=a[1], part=a[2], bone=a[3], angle=a[5], kbg=a[6], fkb=a[7], bkb=a[8], size=i2f(a[9]),
                x=i2f(a[10]), y=i2f(a[11]), z=i2f(a[12]), hitlag=i2f(a[15]), sfx=a[21], type=a[24], facing=a[35],
                nohitlag=a[38], y2=i2f(a[42]), z2=i2f(a[43]))
    want = dict(id=0, part=0, bone=0, angle=80, kbg=100, fkb=40, bkb=40, size=6.0 / sc, x=0.0, y=(5.0 + 4.0) / sc,
                z=30.0 / sc, hitlag=0.0, sfx=2, type=6, facing=0, nohitlag=1, y2=(5.0 + 12.0) / sc, z2=30.0 / sc)
    check('FU G7 (1219l) a small hit: set knockback (angle 80, KBG 100, FKB 40, BKB 40), no hitlag, on the fighter '
          'where he is (bone 0, Yuya\'s size 1.15: z 30 / 1.15, a capsule from 4 to 12 above his feet), %d args'
          % (len(a) - 1), len(a) == 44 and all(abs(vals[k] - want[k]) < 1e-3 for k in want),
          str({k: (vals[k], want[k]) for k in want if abs(vals[k] - want[k]) >= 1e-3}))
    # tumble (80) at every weight: the set knockback's ((10 / 10 + 10 x FKB / 20) x 200 / (w + 100) x 1.4 + 18) x KBG / 100
    # + BKB, w up to 135 (Bowser, reference/fighter_param_attributes.csv)
    kbs = [((1.0 + 10.0 * 40 / 20.0) * 200.0 / (w + 100.0) * 1.4 + 18.0) * 100 / 100.0 + 40 for w in (60, 100, 122, 135)]
    check('FU G7 (1219l) the small hits tumble every fighter (knockback 80+ from weight 60 to 135): %s'
          % [round(k, 1) for k in kbs], all(k >= 80.0 for k in kbs), str(kbs))
    imp = [f for f in fxs if f[1] in (0x34A0036, 0x34A0032)]
    chest = (40.0, 5.0 + 9.5 * sc, 0.0)
    check('FU G7 (1219l) a hit that lands (0x2727): ASBR\'s ink + heavy hit (0x34A0036, 0x34A0032) on the fighter\'s '
          'chest that frame, the record cleared (once each), and the drain attached to him (yy_da 3: slot 2 + 1, src 3)',
          sorted(i for t_, i, _p in imp) == [0x34A0032, 0x34A0036] and all(t_ == 17 for t_, i, _p in imp) and
          near(imp[0][2], chest, 0.05) and y.G('yy_da_s') == 3 and y.G('yy_da_src') == 3,
          str((imp, y.G('yy_da_s'), y.G('yy_da_src'))))
    tx, ty = 10.0 + DH_PLACE[0] * sc, 0.0 + DH_PLACE[1] * sc
    check('FU G7 (1219l) the fighter carried in his hitstun from the first hit to the final hit\'s place (%g, %g) '
          '(forward %g, up %g x Yuya\'s size), there on frame %d; not moved before it; the air\'s stage collision (+6 '
          '5.0)' % (tx, ty, DH_PLACE[0], DH_PLACE[1], DH_FINAL),
          all(p_ == (40.0, 5.0) for p_ in path[:16]) and path[16] != (40.0, 5.0) and
          near(path[DH_FINAL - 1], (tx, ty), 1e-2) and y.floats.get(KIND + 8 * (s + 3) + 6) == 5.0,
          str((path[14:18], path[DH_FINAL - 2:DH_FINAL + 1], y.floats.get(KIND + 8 * (s + 3) + 6))))
    off = DH_OFF / DH_RATE
    t_off = next(t for t in range(1, 60) if t >= off)
    check('FU G7 (1219l) the Stand off on follow-up frame %d (ASBR\'s ME_STAND_DISAPPEARANCE, anm 13, at rate %g)'
          % (t_off, DH_RATE), stand[:t_off - 1] == [1.0] * (t_off - 1) and
          stand[t_off - 1:] == [0.0] * (len(stand) - t_off + 1), str(stand))
    first = [t for t, r in reqs if r]
    check('FU G7 (1219l) its last frame held through the final hit\'s window (frames %d - %d), then Wait'
          % (DH_FINAL, DH_FINAL + 1), first and first[0] == DH_FINAL + 2 and reqs[first[0] - 1][1] == [(0, 0)],
          str(reqs[DH_FINAL - 3:DH_FINAL + 4]))
    # a fighter not in hitstun (shielding, hit but out of it) isn't carried
    y2 = dash(27.0)
    y2.mframe = 20.0
    y2.run('func_273')
    for t in range(1, 30):
        y2.mframe = float(min(t, 27))
        y2.run('func_273')
    check('FU G7 (1219l) a fighter not in hitstun is not carried, nothing attached without a hit',
          (y2.floats[POS + 4 * 2], y2.floats[POS + 4 * 2 + 1]) == (40.0, 5.0) and y2.G('yy_da_s') == 0,
          str((y2.floats[POS + 4 * 2], y2.floats[POS + 4 * 2 + 1], y2.G('yy_da_s'))))
    for k26, on, what in ((3.0, 1.0, 'VAR_26 3 (his hit shielded / no fighter found)'),
                          (27.0, 0.0, 'Stand off (single jab: Attack11 0x50)')):
        y = dash(k26, on=on)
        y.mframe = 20.0
        y.run('func_273')
        check('FU G7 %s: no follow-up' % what, y.motion == (0x254 if on else 0x50), hex(y.motion))
    y = dash(27.0)
    y.run('func_273')
    y.gset('global18', 2)
    y.sit = 2
    y.requests = []
    y.mframe, y.ended = 27.0, True
    for _ in range(2):
        y.run('func_273')
    check('FU G7 the follow-up in the air (off a ledge): no hold, Fall', (0xE, 0) in y.requests, str(y.requests))

    # 1219l: the drain attached by his forward / back throw and the command grab's throw (the user: "moves that attach
    # footprints to the opponent (forward throw, back throw) don't attach"; "life steal" on them): in Throw (0x3E) with
    # ThrowF / ThrowB's kind (status int 0x11000002), the fighter he holds (capture / thrown status, near him) drained
    def throw(kind, st=0x44, on=0.0, cmd=0, x=12.0, frames=DR_EVERY):
        y = spec_yuya(ypath, ycpath, on=on)
        y.own = 10.0
        y.px, y.py = 10.0, 0.0
        s = 2
        y.floats[POS + 4 * s], y.floats[POS + 4 * s + 1], y.floats[POS + 4 * s + 3] = x, 0.0, 1.0
        y.floats[KIND + 8 * (s + 3) + 2] = float(st)
        y.floats[SLOTIN + 0x20 * (s + 3) + 0x17] = 50.0
        y.ints[0x11000002] = kind
        y.gset('yy_n_cmd', cmd)
        y.shift(0x3E)
        marks = 0
        for _ in range(frames):
            y.calls = []
            y.run('func_82')
            marks += y.count(0x1C, (0x3, DRAIN_MARK))
        return y, y.floats[SLOTIN + 0x20 * (s + 3) + 0x17], marks
    got = {}
    for kind, st, cmd, what in ((0x78, 0x44, 0, 'ThrowF'), (0x79, 0x44, 0, 'ThrowB'), (0x79, 0x3F, 0, 'ThrowB (capture)'),
                                (0x78, 0x44, 1, 'the command grab\'s throw'), (0x7A, 0x44, 0, 'ThrowHi'),
                                (0x7B, 0x44, 0, 'ThrowLw')):
        y, dmg, marks = throw(kind, st, cmd=cmd)
        got[what] = (y.G('yy_da_s'), y.G('yy_da_src'), round(dmg, 3), marks)
    w = round(50.0 + DR_TICK, 3)
    check('FU (1219l) forward / back throw (either status of the held fighter) attach the drain to him (src 1), the '
          'command grab\'s throw (src 2); a tick %g %% at frame %d and the mark on him; up / down throw none' %
          (DR_TICK, DR_EVERY),
          all(got[k][:3] == (3, 1, w) and got[k][3] >= 1 for k in ('ThrowF', 'ThrowB', 'ThrowB (capture)')) and
          got['the command grab\'s throw'][:3] == (3, 2, w) and
          all(got[k][0] == 0 and got[k][2] == 50.0 and got[k][3] == 0 for k in ('ThrowHi', 'ThrowLw')), str(got))
    y, dmg, marks = throw(0x78, x=60.0)
    check('FU (1219l) a fighter in a capture / thrown status 50 away (past 30 x his size): not the thrown one',
          y.G('yy_da_s') == 0 and dmg == 50.0, str((y.G('yy_da_s'), dmg)))
    # the drain goes on after the throw (no time limit), ended by a special, Yuya hit, or the victim KO'd
    y, dmg, marks = throw(0x79)
    for st in (0x0, 0x2B, 0x34):
        y.shift(st)
    for _ in range(4 * DR_EVERY):
        y.run('func_82')
    on_after = (y.G('yy_da_s'), round(y.floats[SLOTIN + 0x20 * 5 + 0x17], 3))
    ends = []
    for how in ('special', 'hit', 'ko'):
        y, dmg, marks = throw(0x79)
        if how == 'special':
            y.shift(0x152)
        elif how == 'hit':
            y.shift(0x45)
        else:
            y.floats[KIND + 8 * 5 + 2] = float(0xB1)
        y.calls = []
        for _ in range(2 * DR_EVERY):
            y.run('func_82')
        ends.append((how, y.G('yy_da_s'), y.G('yy_dm_h'), any(i == DRAIN_MARK for i in y.fx.values()),
                     round(y.floats[SLOTIN + 0x20 * 5 + 0x17], 3)))
    check('FU (1219l) the throw\'s drain goes on through his other moves (4 more ticks), and ends (mark gone, no tick) '
          'on a special, Yuya hit, the victim KO\'d', on_after == (3, round(50.0 + 5 * DR_TICK, 3)) and
          all(e[1] == 0 and e[2] == 0 and not e[3] and e[4] == w for e in ends), str((on_after, ends)))
    # the command grab's steal: half the damage its hits deal on the throw (motion 0x265) healed at once
    st = []
    for cmd in (1, 0):
        y, dmg, marks = throw(0x78, cmd=cmd, frames=2)
        y.motion = 0x265
        for d in (5.25, 0.0, 6.25):
            y.floats[SLOTIN + 0x20 * 5 + 0x17] += d
            y.run('func_82')
        st.append([round(x, 3) for x in y.damage_added if x < 0])
    check('FU (1219l) the command grab\'s throw steals half its hits\' damage at once (5.25 -> 2.625, 6.25 -> 3.125 '
          'off Yuya\'s %), a forward throw none', st == [[-2.625, -3.125], []], str(st))


# W: Stand on unchanged: the previous build and this one run the same Stand-on scenarios; every system call that
# does something (all but the reads; script addresses by name), status request, motion / frame / rate, VAR_24 - 31
# and position the same.
# the reads (they change nothing: the new code reads VAR_31 / Yuya's motion more often): left out of the comparison
READS = {0x17, 0x15, 0x13, 0x1D, 0x25, 0xA, 0x2F}


def reset_checks(ypath, ycpath, tpath, tcpath):
    """Training Mode's Reset with the Stand on (fighters/yuya/README.md "Training reset"): what the game does, as read in
    the executable: Highway Star stays (the reset's article removal, 0x02E48080 -> ArticleModule vt +0x3C(4), takes
    only kinds whose article flags have bit 0x80; Luma's 0x1C4C has not), his MSC globals with him; the effect
    manager's clear-all kills every effect; Yuya is set up again in place, or not (not settled: both are replayed). If
    his object set-up runs, the WorkModule reset (acmd_ext_cave's hk_wmreset) forgets his VARs: VAR_24 - 31 read 0,
    so Highway Star sees SLOTn_SHARED 0 - 7 at 0."""
    # Yuya: one Highway Star made, Stand on
    for wm in (True, False):
        y = Yuya(ypath, ycpath)
        y.gset('global1', 0x4A)
        y.shift(0x14F)
        y.floats[VAR] = 1.0
        y.shift(0x0)
        if wm:                                               # his object set-up: the VARs forgotten
            y.floats = {k: v for k, v in y.floats.items() if not 0x0F000300 <= k < 0x0F000340}
            y.gset('global4', 0x14F)
            y.run('func_2161')
        for st in (0x14F, 0x0, 0x0):
            y.shift(st)
        what = 'VARs cleared' if wm else 'VARs kept'
        check('RS reset (%s): no second Highway Star (he stays: ArticleModule 0x2717 says so)' % what, y.made == 1,
              'made %d' % y.made)
        check('RS reset (%s): the Stand %s' % (what, 'off (VAR_24 0)' if wm else 'still on'),
              y.var(0) == (0.0 if wm else 1.0), str(y.var(0)))

    def fx(L, op, idx):
        return L.count(0x1C, (op, idx))

    # Highway Star across the reset
    for wm in (True, False):
        L = Luma(tpath, tcpath)
        L.run('func_43')
        L.slot(2, x=30.0, y=10.0, on=1.0, claim=1.0)
        L.frame()
        on0 = (L.vis, fx(L, 0x3, 0x34A002A), fx(L, 0x2712, 0x34A002D))
        for _ in range(3):
            L.slot(2, x=30.0, y=10.0, on=1.0, claim=2.0)
            L.frame()
        check('RS before: shown, the on flash and the aura once', on0 == (1, 1, 1) and L.vis == 1, str(on0))
        what = 'VARs cleared' if wm else 'VARs kept'
        alive = L.fx_last in L.fx and L.fx.get(L.fx_last) == 0x34A002D
        L.clear_effects()                                    # the reset's clear-all
        if wm:
            L.slot(2, x=-60.0, y=0.0, on=0.0, hide=0.0, claim=0.0, scale=0.0)
        else:
            L.slot(2, x=-60.0, y=0.0, on=1.0, claim=2.0)
        L.frame()
        calls = list(L.calls)
        reads = sorted({c[1][1] for c in calls if c[0] == 0x17 and c[1][0] == 0 and 0x0F000000 <= c[1][1] < 0x10000000})
        bad = [hex(r) for r in reads if not (POS <= r < POS + 32 or KIND + 8 * 3 <= r < KIND + 8 * 11 or
                                             SHARED <= r < SHARED + 64 or TEAM_OF + 3 <= r <= TEAM_OF + 10 or
                                             r == POWER_MUL_5TH)]
        check('RS reset (%s): Highway Star keeps his Yuya (slot 2) and reads only slots 0 - 7' % what,
              L.G('yy_slot') == 2 and reads and not bad, 'slot %s, %d reads, out of range %s' % (L.G('yy_slot'), len(reads),
                                                                                         bad))
        ids = sorted({c[1][1] for c in calls if c[0] == 0x1C and c[1][0] in (0x3, 0x2712, 0x2723) and
                      not (c[1][0] == 0x2723 and c[1][1] in TWINKLE)})    # TW's kills of Luma's twinkle: no request
        check('RS reset (%s): effects only from his bank (0x34A00xx, the .efc\'s 0x00 - 0x2F)' % what,
              all(0x34A0000 <= i <= 0x34A002F for i in ids), ' '.join('0x%X' % i for i in ids))
        check('RS reset (%s): placed at Yuya\'s new place' % what, abs(L.pos[0] - (-60.0 + FWD)) < 1e-3, str(L.pos))
        if wm:
            check('RS reset (VARs cleared): hidden, the off flash once, the aura killed, attacks cleared',
                  (L.vis, fx(L, 0x3, 0x34A002B), L.count(0x1C, (0x2723, 0x34A002D, 1, 1)), L.count(0x2E, (0x2719,)))
                  == (0, 1, 1, 1))
            L.slot(2, x=-60.0, y=0.0, on=1.0, claim=0.0)       # his Stand turned on again
            L.frame()
            check('RS after (VARs cleared): the Stand on again: shown, the on flash and a new aura',
                  (L.vis, fx(L, 0x3, 0x34A002A), fx(L, 0x2712, 0x34A002D)) == (1, 1, 1))
        else:
            # the clear-all killed the aura while he stays shown: yy_vis sees its handle gone (EffectModule 0x1A,
            # is_exist) and makes it again on the first frame after the reset, with no flash
            check('RS before: the aura live (its handle from EffectModule 0x30)', alive, str(L.fx))
            check('RS reset (VARs kept): still shown, no flash, the aura made again the frame after the reset',
                  (L.vis, fx(L, 0x3, 0x34A002A), fx(L, 0x3, 0x34A002B), fx(L, 0x2712, 0x34A002D),
                   L.count(0x1C, (0x1A,)) >= 1) == (1, 0, 0, 1, True),
                  'vis %s, on / off flash %d / %d, aura %d' % (L.vis, fx(L, 0x3, 0x34A002A), fx(L, 0x3, 0x34A002B),
                                                               fx(L, 0x2712, 0x34A002D)))
            n = []
            for _ in range(0x1A0):
                L.slot(2, x=-60.0, y=0.0, on=1.0, claim=2.0)
                L.frame()
                n.append(fx(L, 0x2712, 0x34A002D))
            check('RS after (VARs kept): the aura alive: made again only by its renewal (frame %s)'
                  % [i + 1 for i, k in enumerate(n) if k],
                  [i + 1 for i, k in enumerate(n) if k] == [0x190], str(sum(n)))


def hitlog_checks(tpath, tcpath):
    """HL, report 2026-12-19 ("hit effects even when not hitting an opponent"): the effect scripts' polls read his
    "has hit since the move started" record (Hit_Check When 0: AttackModule +0xC8), which only a status change or
    AttackModule(0x2724) starts again; he plays every move in one status, so tico.c's per-frame hook starts it again
    (0x2724) on every motion change or restart, after the frame's motion change, and never mid-move"""
    L = LumaSp(tpath, tcpath)
    L.run('func_43')

    def step(motion, frame):
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=motion, frame=frame, scale=1.0)
        L.frame()
        resets = [i for i, c in enumerate(L.calls) if c[0] == 0x2E and c[1][:1] == (0x2724,)]
        changes = [i for i, c in enumerate(L.calls) if c[0] == 0x12 and c[1][:1] in ((0x1,), (0x26,))]
        return resets, changes, L.motion
    first = step(0x253, 0.0)
    mid = [step(0x253, float(f))[0] for f in range(1, 12)]
    other = step(0x255, 0.0)
    again = [step(0x255, float(f))[0] for f in range(1, 6)]
    restart = step(0x255, 0.0)
    idle = step(0x0, 0.0)
    held = [step(0x0, 0.0)[0] for _ in range(5)]
    check('HL a new move (Yuya\'s 0x253 -> his attack): his hit record started again once, after the motion change',
          len(first[0]) == 1 and first[2] != IDLE and (not first[1] or first[0][0] > first[1][-1]), str(first))
    check('HL through the move (frames 1 - 11): never started again (a hit stays seen by the polls)',
          all(not r for r in mid), str(mid))
    check('HL another move (0x255): started again; through it: not', len(other[0]) == 1 and other[2] != first[2]
          and all(not r for r in again), str((other, again)))
    check('HL the same move over again (Yuya\'s frame back to 0): started again', len(restart[0]) == 1, str(restart))
    check('HL back to his wait (Yuya\'s 0): started again once, then not while he waits', len(idle[0]) == 1
          and idle[2] != other[2] and all(not r for r in held), str((idle, held)))


def clear_kinds(L):
    """each AttackModule(0x2719) of the frame: 'cut' when it is yy_cut's (right after its MotionModule(7) read, a motion
    switch in the next calls), else 'other' (the hidden / mode clears)"""
    out = []
    for i, c in enumerate(L.calls):
        if c[0] == 0x2E and c[1][:1] == (0x2719,):
            cut = (i > 0 and L.calls[i - 1] == (0x12, (0x7,)) and
                   any(d[0] == 0x12 and d[1][:1] in ((0x1,), (0x26,)) for d in L.calls[i + 1:i + 8]))
            out.append('cut' if cut else 'other')
    return out


def other_clears(L):
    return sum(1 for k in clear_kinds(L) if k == 'other')


def twinkle_checks(tpath, tcpath):
    """TW, report 2026-12-19 ("Highway Star glows magenta after hitting an opponent with a normal attack until hitting
    them again"): Luma's native per-frame code keeps a twinkle on joint 0x7D2 from Rosalina's bank (base_effects loads
    it with Yuya): TwinkleAttack 0x3270003 is the magenta flare (tools/yuya_twinkle_test.py). Whatever it asks for,
    the per-frame hook ends at once (EffectModule 0x2723, id, 1, 1), on his own EffectModule: every frame, every mode"""
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    rows = []
    for name, kw in (('shown', dict(on=1.0, motion=0x255, frame=6.0)), ('idle', dict(on=1.0, motion=0x0)),
                     ('hidden', dict(on=0.0)), ('split', dict(on=1.0, motion=0x25E, frame=20.0, mode=2.0)),
                     ('no Yuya', None)):
        for _ in range(3):
            if kw is None:
                L.slot(1, kind=0x05, x=0.0, y=0.0)
            else:
                L.slot(1, x=0.0, y=0.0, claim=2.0, scale=1.0, **kw)
            L.fx[999] = 0x3270003                 # the native code's TwinkleAttack, asked since the last frame
            L.frame()
            kills = [c[1] for c in L.calls if c[0] == 0x1C and c[1][:1] == (0x2723,) and c[1][1] in TWINKLE]
            rows.append((name, sorted(k[1] for k in kills) == sorted(TWINKLE) and all(k[2:] == (1, 1) for k in kills),
                         999 in L.fx))
    check('TW every frame (shown in a move, idle, hidden, a split, his Yuya gone): TwinkleFree / Attack / Warp each '
          'ended at once (0x2723, id, 1, 1), the magenta flare gone the frame it was asked',
          all(k and not live for _, k, live in rows), str(rows))
    other = sorted({c[1][1] for c in L.calls if c[0] == 0x1C and 0x3270000 <= (c[1][1] if len(c[1]) > 1 else 0) <
                    0x3280000 and c[1][1] not in TWINKLE})
    check('TW no other effect of Rosalina\'s bank (0x327xxxx) asked or ended by his MSC', not other, str(other))


def cut_checks(tpath, tcpath):
    """HC, report 2026-12-19 ("There's also a bug with Highway Star's attacks where if an attack is cancelled in some
    way (ex. landing during an aerial) the hitbox doesn't go away"): he plays every move in one status (his statuses
    are pinned), so only the outgoing script's own Remove_All_Hitboxes ended its hitboxes; a move cut before it left
    them out. tico.c yy_cut: when his motion is switched to follow Yuya's, AttackModule(0x2719) first (before the new
    motion, whose script sets its own), except for an air / ground switch of one special; the modes he plays alone
    (split, travel) never come here"""
    def run(seq, mode=0.0):
        """seq: (Yuya's motion, its frame) per frame; out: per frame (clears, cut clears, the order ok, his motion,
        hit-record restarts after the switch)"""
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        out = []
        for m, f in seq:
            L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=m, frame=float(f), scale=1.0, mode=mode)
            L.frame()
            kinds = clear_kinds(L)
            ci = [i for i, c in enumerate(L.calls) if c[0] == 0x2E and c[1][:1] == (0x2719,)]
            mi = [i for i, c in enumerate(L.calls) if c[0] == 0x12 and c[1][:1] in ((0x1,), (0x26,))]
            ri = [i for i, c in enumerate(L.calls) if c[0] == 0x2E and c[1][:1] == (0x2724,)]
            order = not ci or (mi and ci[-1] < mi[0] and (not ri or ri[0] > mi[-1]))
            out.append((len(ci), kinds.count('cut'), bool(order), L.motion, len(ri)))
        return out

    def summary(tr, at):
        return [(i, tr[i][0], tr[i][3]) for i in at]
    # an aerial (forward air 0x259 -> his AttackAirF 0xF) cut by a landing (A05LandingLight 0x3A -> 0x32) on frame 8
    tr = run([(0x259, f) for f in range(9)] + [(0x3A, f) for f in range(6)])
    check('HC an aerial (Yuya\'s 0x259, his AttackAirF) cut by a landing on its frame 9: his hitboxes cleared that '
          'frame, before the landing motion, once; none through the aerial (frames 1 - 8) or the landing after',
          tr[9][:3] == (1, 1, True) and tr[9][3] == 0x32 and all(t[0] == 0 for t in tr[1:9] + tr[10:]),
          str(summary(tr, range(len(tr)))))
    check('HC ... and his hit record started again after the switch (0x2724)', tr[9][4] == 1, str(tr[9]))
    # a tilt (forward tilt 0x255 -> AttackS3S 0x13) cut by a hit: Yuya in a damage motion (no pair: his idle)
    tr = run([(0x255, f) for f in range(7)] + [(0x80, f) for f in range(5)])
    check('HC a tilt (0x255, his AttackS3S) cut by a hit on its frame 7 (Yuya\'s damage motion: no pair, his idle '
          '0x%X): cleared once that frame, before the idle; not again' % IDLE,
          tr[7][:3] == (1, 1, True) and tr[7][3] == IDLE and all(t[0] == 0 for t in tr[1:7] + tr[8:]),
          str(summary(tr, range(len(tr)))))
    # a chain cancel: jab (0x253 -> Attack11 0x8) into forward tilt (0x255) on frame 5, then into down tilt (0x256)
    tr = run([(0x253, f) for f in range(6)] + [(0x255, f) for f in range(5)] + [(0x256, f) for f in range(4)])
    check('HC a chain (jab 0x253 -> forward tilt 0x255 on frame 6 -> down tilt 0x256 on frame 11): cleared at each '
          'link, before the next move\'s motion (so its own first boxes stay), once; never mid-move',
          [i for i, t in enumerate(tr) if t[0]] == [0, 6, 11] and all(tr[i][1:3] == (1, True) for i in (6, 11)) and
          (tr[5][3], tr[6][3], tr[11][3]) == (0x8, 0x13, 0x15), str(summary(tr, range(len(tr)))))
    # a follow-up: the dash attack (0x254) into its hit follow-up (0x266, HsAttackDashHit 0x95)
    tr = run([(0x254, f) for f in range(6)] + [(0x266, f) for f in range(4)])
    check('HC the dash attack\'s follow-up (0x254 -> 0x266 on frame 6): the dash attack\'s boxes cleared, the follow-up '
          'plays (its script sets its own)', [i for i, t in enumerate(tr) if t[0]] == [0, 6] and tr[6][3] == 0x95,
          str(summary(tr, range(len(tr)))))
    # an air / ground switch of one special: the same move goes on
    rows = []
    for a, b, ha, hb in ((0x25D, 0x25E, 0x8D, 0x8E), (0x25F, 0x260, 0x8F, 0x62), (0x261, 0x262, 0x92, 0x6A),
                         (0x263, 0x264, 0x93, 0x72)):
        for x, y, hx, hy in ((a, b, ha, hb), (b, a, hb, ha)):
            tr = run([(x, f) for f in range(5)] + [(y, f) for f in range(5, 10)])
            rows.append(('0x%X->0x%X' % (x, y), [i for i, t in enumerate(tr) if t[0] and i], tr[4][3] == hx,
                         tr[5][3] == hy))
    check('HC a Stand-on special\'s air / ground switch (N, S, Hi, Lw, both ways): his motion switches, his hitboxes '
          'stay (the move goes on): no clear after his first frame',
          all(r[1] == [] and r[2] and r[3] for r in rows), str(rows))
    # the same motion held (hitlag: Yuya's frame standing still) and a frame re-sync: no clear
    tr = run([(0x255, f) for f in range(5)] + [(0x255, 4)] * 6 + [(0x255, f) for f in range(8, 12)])
    check('HC Yuya\'s frame standing still (hitlag) or jumping ahead (the re-sync): never cleared',
          not [i for i, t in enumerate(tr) if t[0] and i], str(summary(tr, range(len(tr)))))
    # the moves he finishes alone: a split (mode 1: the side special's / Stand Rush's, he goes on alone) holds him
    split = []
    for sm, hm in ((0x260, 0x62), (0x25E, 0x8E)):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        for f in range(5):
            L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=sm, frame=float(f), scale=1.0)
            L.frame()
        for m in (sm, 0x3A, 0x0, 0x80):
            L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=m, frame=6.0, scale=1.0, mode=1.0)
            L.frame()
            split.append((hex(sm), hex(m), L.count(0x2E, (0x2719,)), L.motion == hm))
    check('HC a split (mode 1: he goes on alone): Yuya landing, idling or hit doesn\'t switch his motion or clear his '
          'hitboxes (yy_modes holds him before the follow)', all(c == 0 and same for _, _, c, same in split), str(split))


def nhit_checks(tpath, tcpath):
    """NH, report 2026-12-19 ("Stand on neutral special isn't aligned with the opponent when hitting them"): Highway
    Star's place through the command grab's throw (Yuya's 0x265, his HsSpecialNHit 0x94) is the one
    tools/yuya_nhit_hold.py puts the held fighter in front of (HS_FWD: ThrowN = it + his fists' reach + its MARGIN)"""
    import yuya_nhit_hold as NH
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    got = []
    for f in (0, 17, 49, 73, 97, 139):
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x265, frame=float(f), scale=1.0)
        L.frame()
        got.append((f, round(L.pos[0], 3), round(L.pos[1], 3), L.motion))
    check('NH through the throw (0x265) Highway Star plays HsSpecialNHit at %.3f in front of Yuya (size 1), the place '
          'yuya_nhit_hold.py holds the fighter in front of' % NH.HS_FWD,
          all(abs(g[1] - NH.HS_FWD) < 0.01 and g[3] == 0x94 for g in got), str(got))


def sidegrav_checks(tpath, tcpath):
    """SG, report 2026-12-19 ("make Stand on side special not have gravity for Highway Star after being released"):
    the Stand-on side special (Yuya's StandOnSpecialAirS 0x25F / StandOnSpecialS 0x260, ASBR SPA_S_10) lets him go at
    game 1.6 (ME_STAND_FOLLOW_OFF anm 1): from there he keeps his height and the x Yuya let him go from (his travel
    forward along that facing), however Yuya falls or drifts, until the GOBACK (game 51.43, 12 frames), which eases him
    back onto Yuya's place; other moves follow Yuya as before"""
    def run(motion, fall, drift, frames=70):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        out = []
        for f in range(frames):
            y = 50.0 - fall * f
            x = 10.0 + drift * f
            L.slot(1, x=x, y=y, on=1.0, claim=2.0, motion=motion, frame=float(f), scale=1.0)
            L.frame()
            out.append((f, x, y, L.pos[0], L.pos[1]))
        return out
    for motion in (0x25F, 0x260):
        tr = run(motion, 0.8, 0.3)
        rel = [p for p in tr if 2 <= p[0] <= 51]
        ys = [round(p[4], 3) for p in rel]
        early = [p for p in tr if p[0] == 1][0]
        end = tr[-1]
        off_y = early[4] - early[2]                   # his up offset over Yuya before the release
        check('SG 0x%X: after the release (game 2 - 51) his height stays where he was let go (Yuya falls 0.8 a frame)'
              % motion, max(ys) - min(ys) < 1e-3 and abs(ys[0] - (50.0 - 0.8 * 2 + off_y)) < 0.81,
              str((ys[0], ys[-1], off_y)))
        xs = [p[3] for p in rel]
        check('SG 0x%X: his x is the release x plus his own travel (never back: Yuya drifting 0.3 a frame isn\'t in it)'
              % motion, all(b >= a - 1e-4 for a, b in zip(xs, xs[1:])) and xs[-1] - xs[0] > 5.0,
              str((round(xs[0], 2), round(xs[-1], 2))))
        back = [p for p in tr if 52 <= p[0] <= 63]
        check('SG 0x%X: the GOBACK eases him back down onto Yuya\'s place; after it he follows Yuya again' % motion,
              all(b[4] <= a[4] + 1e-4 for a, b in zip(back, back[1:])) and abs(end[4] - end[2] - off_y) < 1e-3,
              str([(p[0], round(p[4], 2)) for p in back[::3]] + [(end[0], round(end[4] - end[2], 3))]))
    tr = run(0x255, 0.8, 0.0, 20)
    check('SG another move (0x255) still follows Yuya down', all(abs((p[4] - p[2]) - (tr[0][4] - tr[0][2])) < 1e-3
                                                                 for p in tr), str([round(p[4] - p[2], 3) for p in tr[:4]]))


def reset2_checks(ypath, ycpath, tpath, tcpath):
    """RS2, report 2026-12-19 (fighters/yuya/README.md "Training reset"): Training's Reset with the Stand off (Highway
    Star hidden), and with the Stand-off down special latched on an opponent (mode 13: VAR_30 the victim, Highway Star
    clinging to him, Yuya draining him and printing EffYuyaFootSole on him every tick). Replayed the ways the reset
    may treat Yuya: set up again (his VARs forgotten by hk_wmreset, his entry status 0x14F's init, then Wait) or in
    place (VARs kept, through the entry status or no status change); the game's clear-all kills every effect, the
    victim is put back at 0 %% somewhere else."""
    def hs_reads(calls):
        reads = sorted({c[1][1] for c in calls if c[0] == 0x17 and c[1][0] == 0 and 0x0F000000 <= c[1][1] < 0x10000000})
        return [hex(r) for r in reads if not (POS <= r < POS + 32 or KIND + 8 * 3 <= r < KIND + 8 * 11 or
                                             SHARED <= r < SHARED + 64 or TEAM_OF + 3 <= r <= TEAM_OF + 10 or
                                             SLOTIN + 0x20 * 3 <= r < SLOTIN + 0x20 * 11)]

    def after(L, n, fill):
        """n frames after the reset: (vis each frame, effect ids asked, op 0x17 moves on a handle the clear-all
        killed, reads out of range, places)"""
        dead = set(range(1, L.fx_next))                       # every handle made before the reset: killed
        vis, ids, moves, bad, pos = [], set(), 0, set(), []
        for _ in range(n):
            fill(L)
            L.frame()
            vis.append(L.vis)
            ids |= {c[1][1] for c in L.calls if c[0] == 0x1C and c[1][0] in (0x3, 0x2710, 0x2711, 0x2712, 0x2717,
                                                                              0x272C, 0x2730)}
            moves += sum(1 for c in L.calls if c[0] == 0x1C and c[1][0] == 0x17 and c[1][1] in dead)
            bad |= set(hs_reads(L.calls))
            pos.append(L.pos)
        return vis, ids, moves, sorted(bad), pos

    # Highway Star, Stand off (hidden) at the reset
    for wm in (True, False):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        for _ in range(30):
            L.slot(1, x=10.0, y=0.0, on=0.0, claim=2.0, scale=1.0)
            L.frame()
        p_before, vis_before = L.pos, L.vis
        L.clear_effects()

        def fill(L, wm=wm):
            if wm:
                L.slot(1, x=-60.0, y=0.0, on=0.0, hide=0.0, claim=0.0, scale=0.0)
            else:
                L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, scale=1.0)
        vis, ids, moves, bad, pos = after(L, 3, fill)
        what = 'VARs cleared' if wm else 'VARs kept'
        dx = round(pos[-1][0] - p_before[0], 4)
        check('RS2 Stand off (%s): hidden before and on every frame after, no effect asked (no flash, no aura), no '
              'print moved, his Yuya kept, reads only slots 0 - 7, his hidden place moved with Yuya (-70)' % what,
              vis_before == 0 and vis == [0, 0, 0] and not ids and moves == 0 and not bad and L.G('yy_slot') == 1
              and dx == -70.0, str((vis_before, vis, sorted(hex(i) for i in ids), moves, bad, L.G('yy_slot'), dx)))
        L.slot(1, x=-60.0, y=0.0, on=1.0, claim=0.0 if wm else 2.0, scale=1.0)
        L.frame()
        check('RS2 Stand off (%s): the Stand on again: shown, the on flash and the aura' % what,
              (L.vis, L.count(0x1C, (0x3, 0x34A002A)), L.count(0x1C, (0x2712, 0x34A002D))) == (1, 1, 1),
              str((L.vis, L.count(0x1C, (0x3, 0x34A002A)), L.count(0x1C, (0x2712, 0x34A002D)))))

    # Highway Star clinging to the down special's victim (mode 13) at the reset
    def cling(wm, victim_live=True):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        s = 2

        def at(L, x, live=1.0):
            L.floats[POS + 4 * s], L.floats[POS + 4 * s + 1], L.floats[POS + 4 * s + 3] = x, 0.0, live
            L.floats[KIND + 8 * (s + 3) + 5] = 3.0
        for _ in range(10):
            L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=13.0)
            L.floats[SHARED + 8 + 6] = float(s)
            at(L, 20.0)
            L.frame()
        p_before, vis_before = L.pos, L.vis
        L.clear_effects()

        def fill(L):
            if wm:
                L.slot(1, x=-60.0, y=0.0, on=0.0, hide=0.0, claim=0.0, scale=0.0, mode=0.0)
                L.floats[SHARED + 8 + 6] = 0.0
            else:
                L.slot(1, x=-60.0, y=0.0, on=0.0, claim=2.0, motion=0x0, frame=0.0, scale=1.0, mode=13.0)
                L.floats[SHARED + 8 + 6] = float(s)
            at(L, 40.0, 1.0 if victim_live else 0.0)
        return (L, p_before, vis_before) + after(L, 3, fill)
    for wm in (True, False):
        what = 'VARs cleared' if wm else 'VARs kept'
        L, p0, v0, vis, ids, moves, bad, pos = cling(wm)
        hits = L.count(0x2E, (0x2719,))
        if wm:
            ok = near(p0, (20.0, FD_SPINE, 0.0)) and v0 == 0 and vis == [0, 0, 0] and not ids and moves == 0 and \
                not bad and pos[-1][0] < -50.0 and L.shared(1, 7) == 0.0
            check('RS2 down special on a victim (VARs cleared: mode 0): clinging before (on him at the spine, hidden); '
                  'after: hidden, back at his hidden place by Yuya, no effect asked, no print moved by a killed '
                  'handle, reads in range, the mode left at 0', ok, str((p0, v0, vis, sorted(hex(i) for i in ids),
                                                                          moves, bad, pos[-1], L.shared(1, 7), hits)))
        else:
            ok = v0 == 0 and vis == [0, 0, 0] and not ids and moves == 0 and not bad and \
                near(pos[-1], (40.0, FD_SPINE, 0.0)) and L.shared(1, 7) == 13.0
            check('RS2 down special on a victim (VARs kept: mode 13 on): hidden, on the victim at his new place (40), '
                  'no effect asked, no print moved by a killed handle, reads in range', ok,
                  str((v0, vis, sorted(hex(i) for i in ids), moves, bad, pos[-1], L.shared(1, 7))))
    L, p0, v0, vis, ids, moves, bad, pos = cling(False, victim_live=False)
    check('RS2 down special, the victim not live after the reset (VARs kept): hidden, where he was, nothing asked or '
          'moved, reads in range', vis == [0, 0, 0] and not ids and moves == 0 and not bad and
          near(pos[-1], p0), str((vis, sorted(hex(i) for i in ids), moves, bad, pos[-1], p0)))

    # Yuya draining (mode 13) at the reset
    def drain_reset(how):
        y = spec_yuya(ypath, ycpath, on=0.0)
        y.own = 10.0
        s = 2
        y.floats[POS + 4 * s + 3] = 1.0
        y.floats[POS + 4 * s], y.floats[POS + 4 * s + 1] = 30.0, 0.0
        y.floats[SLOTIN + 0x20 * (s + 3) + 0x17] = 50.0
        y.floats[VAR + 7], y.floats[VAR + 6] = 13.0, float(s)
        for _ in range(2 * DR_EVERY):
            y.calls = []
            y.run('func_82')
        before = (y.floats[SLOTIN + 0x20 * (s + 3) + 0x17], y.var(7))
        # the reset: the victim back at 0 %% elsewhere, Yuya at 0 %%
        y.floats[SLOTIN + 0x20 * (s + 3) + 0x17] = 0.0
        y.floats[POS + 4 * s] = 40.0
        y.own = 0.0
        if how == 'cleared':
            y.floats = {k: v for k, v in y.floats.items() if not 0x0F000300 <= k < 0x0F000340}
        if how in ('cleared', 'entry'):
            y.gset('global4', 0x14F)
            y.run('func_2161')
            y.shift(0x14F)
            y.shift(0x0)
        prints, calls = 0, []
        hud = []
        for _ in range(3 * DR_EVERY + DH_LEN):
            y.calls = []
            y.run('func_82')
            prints += y.count(0x1C, (0x3, DRAIN_MARK))
            calls += y.calls
            hud.append(tuple(y.floats.get(0x0F000310 + k, 0.0) for k in range(4)))
        return y, before, y.floats[SLOTIN + 0x20 * (s + 3) + 0x17], prints, calls, hud
    for how in ('cleared', 'entry', 'place'):
        y, before, dmg, prints, calls, hud = drain_reset(how)
        ids = sorted({c[1][1] for c in calls if c[0] == 0x1C and c[1][0] in (0x3, 0x2710, 0x2711, 0x2712)})
        heal = [d for d in y.damage_added if d < 0]
        what = {'cleared': 'set up again, VARs cleared', 'entry': 'through the entry status, VARs kept',
                'place': 'in place, VARs kept'}[how]
        if how == 'place':
            n = (3 * DR_EVERY + DH_LEN) // DR_EVERY
            check('RS2 drain at the reset (%s): the reset is not seen (no status, the VARs kept): the drain goes on '
                  'from the victim\'s 0 %% (%d ticks, the mark popped each), only the mark asked, no heal past his 0 %%'
                  % (what, n), abs(before[0] - 50 - 2 * DR_TICK) < 1e-3 and before[1] == 13.0 and abs(dmg - n * DR_TICK) < 1e-3 and prints == n
                  and ids == [DRAIN_MARK] and y.own >= 0.0, str((before, dmg, prints, ids, y.own)))
        else:
            check('RS2 drain at the reset (%s): the drain over (mode 0, VAR_30 0), no tick on the victim after '
                  '(0 %% stays 0), no print, no heal (his %% 0), the HUD\'s absorb effect played out (VAR_16 / 17 0 at the '
                  'end) and no gray left' % what,
                  abs(before[0] - 50 - 2 * DR_TICK) < 1e-3 and before[1] == 13.0 and dmg == 0.0 and prints == 0 and not ids and y.var(7) == 0.0
                  and y.var(6) == 0.0 and hud[-1][:2] == (0.0, 0.0) and hud[-1][3] == 0.0 and y.own >= 0.0,
                  str((before, dmg, prints, ids, y.var(7), y.var(6), hud[-1], heal, y.own)))


def is_read(sid, a):
    op = a[0] if a else None
    return sid in READS or sid == 0x12 and op in (0x7, 0x2712) or sid == 0x18 and op in (0, 0x1, 0x6) or sid == 0xE \
        or sid == 0x16 and op == 0x6 or sid == 0x1C and op in (0x1A, 0x30)


def norm(sim, calls):
    """the calls that do something, script addresses by name"""
    names = {s.bounds[0]: sim.name.get(id(s)) for s in sim.vm.m.scripts}
    return [(sid, tuple(names.get(x, x) if isinstance(x, int) and x > 0x1000 else x for x in a)) for sid, a in calls
            if not is_read(sid, a)]


def yuya_trace(path, cpath, air, script):
    y = spec_yuya(path, cpath, on=1.0, air=air)
    y.px, y.py = 20.0, 10.0
    out = []
    for step in script:
        y.calls, y.requests = [], []
        kind = step[0]
        if kind == 'run':
            y.run(step[1])
        elif kind == 'set':
            for k, v in step[1].items():
                setattr(y, k, v) if not k.startswith('V') else y.floats.__setitem__(VAR + int(k[1:]), v)
        elif kind == 'stick':
            y.gset('global48', f2i(step[1]))
            y.gset('global32', f2i(step[2]))
        elif kind == 'shift':
            y.shift(step[1])
        out.append((step, norm(y, y.calls), list(y.requests), y.motion, y.mframe, y.mrate,
                    tuple(y.floats.get(VAR + k, 0.0) for k in range(8)), list(y.damage_added)))
    return out


def luma_trace(path, cpath, script, no_glide=False):
    L = LumaSp(path, cpath)
    L.run('func_43')
    out = []
    for step in script:
        if no_glide and step[0] == 'frame' and 'yy_gb_reset' in L.fn:
            L.run('yy_gb_reset')
        if step[0] == 'slot':
            L.slot(1, **step[1])
            if len(step) > 2:
                for k, v in step[2].items():
                    L.floats[SHARED + 8 + k] = v
            continue
        if step[0] == 'set':
            for k, v in step[1].items():
                setattr(L, k, v)
            continue
        L.frame()
        out.append((norm(L, L.calls), L.pos, L.motion, L.mframe, L.rate, L.vis, L.hurt, L.lr,
                    tuple(L.shared(1, k) for k in range(8))))
    return out


def standon_same_checks(new_y, new_yc, old_y, old_yc, new_t, new_tc, old_t, old_tc):
    loop = lambda n, k: [('run', n)] * k                                  # noqa: E731
    frames = lambda n, a, b: [x for f in range(a, b) for x in (('set', {'mframe': float(f)}), ('run', n))]  # noqa
    scen = {
        'neutral (command grab)': (False, [('run', 'func_2259'), ('run', 'func_2260')] + frames('yy_n_loop', 0, 32) +
                                   [('set', {'caught': 1}), ('set', {'mframe': 28.0}), ('run', 'yy_n_loop'),
                                    ('shift', 0x36), ('shift', 0x3A), ('run', 'func_82'), ('shift', 0x3E),
                                    ('run', 'func_82'), ('shift', 0)]),
        'side (charge, Stand Rush)': (False, [('run', 'func_2276'), ('run', 'func_2277'), ('set', {'held': {1}})] +
                                      frames('yy_s_loop', 0, 12) + [('set', {'held': set()})] +
                                      frames('yy_s_loop', 12, 20) + [('run', 'func_82'), ('set', {'pressed': {3}})] +
                                      frames('yy_s_loop', 20, 22) + [('set', {'V6': 2.0})] + loop('yy_s_loop', 2) +
                                      [('run', 'func_82'), ('set', {'V7': 2.0}), ('run', 'func_82'), ('shift', 0)]),
        'side air, no answer': (True, [('run', 'func_2277'), ('set', {'pressed': {3}, 'motion': 0x25F})] +
                                frames('yy_s_loop', 18, 26) + [('shift', 0xE), ('run', 'func_82'), ('shift', 0x45),
                                                              ('shift', 0)]),
        'down (Stand Rush, hit on him)': (False, [('run', 'func_2298')] + frames('yy_lw_loop', 0, 28) +
                                          [('set', {'pressed': {3}})] + frames('yy_lw_loop', 28, 30) +
                                          [('set', {'V7': 9.0, 'V6': 7.5}), ('run', 'func_82'), ('shift', 0)]),
        'up (charge, travel, ledge pull)': (True, [('run', 'func_2282'), ('run', 'func_2283'), ('stick', 0.6, 0.8),
                                                   ('set', {'held': {1}})] + frames('yy_hi_loop', 20, 40) +
                                            [('set', {'held': set()}), ('run', 'yy_hi_loop'), ('run', 'func_82'),
                                             ('set', {'V7': 4.0}), ('run', 'yy_hi_loop'),
                                             ('set', {'V4': 70.0, 'V6': 0.0, 'V7': 7.0, 'px': 100.0, 'py': -30.0})] +
                                            loop('yy_hi_loop', 12) + [('shift', 0xE), ('run', 'func_82')]),
        'up, ground, no ledge': (False, [('run', 'func_2283')] + frames('yy_hi_loop', 22, 27) +
                                 [('set', {'V7': 6.0}), ('run', 'yy_hi_loop'), ('shift', 0), ('run', 'func_82')]),
        'smash charge / publish / shifts': (False, [('set', {'motion': 0x257, 'mframe': 9.0}), ('run', 'func_82'),
                                                    ('set', {'motion': 0x25F}), ('run', 'func_82'), ('shift', 0x45),
                                                    ('run', 'func_82'), ('shift', 0), ('shift', 0x154),
                                                    ('set', {'V7': 4.0}), ('shift', 0xE), ('shift', 0xB1),
                                                    ('shift', 0xB2), ('shift', 0)]),
    }
    # the changes bug 1216 meant (each tested on its own: Q / R / Z): left out of both traces before they are compared;
    # the cancel chain's bookkeeping (G9, tested in Z) out of every scenario
    rush_ok = {0x1F000001, 0x1F000002, 0x1F000003, 0x1F00000B, 0x1F00000C, 0x1F00000E}

    def no_rush_groups(tr):
        """G8: Stand Rush blocks only the specials (the other six groups were blocked before)"""
        return [st[:1] + ([c for c in st[1] if not (c[0] == 0x16 and c[1][:1] == (0x1A,) and c[1][1] in rush_ok)],)
                + st[2:] for st in tr]
    def chain_call(c):
        """G9: the cancel chain's bookkeeping (Yuya's VAR_20 - 23, Highway Star's VAR_3, REACTION_MUL, the hit query)"""
        return c[0] == 0x16 and len(c[1]) == 3 and c[1][0] == 0 and (0x0F000314 <= c[1][2] <= 0x0F000317 or c[1][2] == 0x0F000303) \
            or c[0] == 0x2E and c[1][:1] in ((0x272E,), (0x2726,))

    def no_chain(tr):
        return [st[:1] + ([c for c in st[1] if not chain_call(c)],) + st[2:] for st in tr]
    yintended = {'side (charge, Stand Rush)': ('G8 Stand Rush groups', no_rush_groups),
                 'side air, no answer': ('G8 Stand Rush groups', no_rush_groups)}
    for what, (air, sc) in scen.items():
        a = no_chain(yuya_trace(old_y, old_yc, air, sc))
        b = no_chain(yuya_trace(new_y, new_yc, air, sc))
        if what in yintended:
            what = '%s (but for bug 1216 %s)' % (what, yintended[what][0])
            a, b = yintended[what.split(' (but')[0]][1](a), yintended[what.split(' (but')[0]][1](b)
        diff = [i for i, (u, v) in enumerate(zip(a, b)) if u != v]
        check('W Stand on unchanged, Yuya, %s: %d steps, every call / request / motion / VAR the same' % (what, len(a)),
              not diff and len(a) == len(b), 'first differing step %s: %s' % (diff[:1], str(a[diff[0]][0]) if diff
                                                                            else ''))
    S = lambda **k: ('slot', dict(dict(x=10.0, y=20.0, on=1.0, claim=2.0, scale=1.15), **k))  # noqa: E731
    F = ('frame',)
    lscen = {
        'follow (pairs, the smash hold, side charge)': [S(motion=0x253, frame=3.0), F, S(motion=0x253, frame=4.0), F,
                                                        S(motion=0x257 + 0.4, frame=9.0), F, F,
                                                        S(motion=0x25F + 0.5, frame=30.0), F, S(motion=0x262, frame=20.0),
                                                        F, S(motion=0x0, frame=1.0), F, S(motion=0x50, frame=0.0), F,
                                                        S(motion=0x23D, frame=5.0), F, S(motion=0x21D, frame=5.0), F],
        'Stand Rush split': [S(motion=0x260, frame=20.0), F, S(motion=0x260, frame=21.0, mode=1.0), F,
                             S(x=60.0, motion=0x24, frame=3.0, mode=1.0), F, ('set', {'ended': True}), F, F,
                             S(motion=0x0, mode=0.0), F],
        'up special travel to a ledge': [S(x=86.0, y=-11.0, motion=0x261, frame=0.0), F,
                                         S(x=86.0, y=-11.0, motion=0x261, frame=-60.0, mode=3.0), {6: 0.0}] + [F] * 30,
        'travel, hit': [S(motion=0x261, frame=0.0, mode=3.0), F, ('set', {'damage': 4.0}), F, F,
                        S(motion=0x0, mode=0.0), F],
        'hidden, Stand off idle': [S(hide=1.0), F, S(on=0.0, motion=0x0), F, S(on=0.0, motion=0x50), F],
    }
    lintended = {'up special travel to a ledge', 'travel, hit'}
    glide_cut = {'follow (pairs, the smash hold, side charge)'}     # it cuts the forward smash short (0x257 -> 0x25F)

    def no_flight_motion(tr):
        """G2: the flight's motion at rate 1, held on its last hit frame (its MotionModule writes, frame and rate)"""
        return [([c for c in st[0] if c[0] != 0x12],) + st[1:3] + st[5:] for st in tr]
    for what, sc in lscen.items():
        sc2 = []
        for st in sc:
            if isinstance(st, dict):
                sc2[-1] = (sc2[-1][0], sc2[-1][1], st)
            else:
                sc2.append(st)
        a = [([c for c in st[0] if not chain_call(c)],) + st[1:] for st in luma_trace(old_t, old_tc, sc2)]
        b = [([c for c in st[0] if not chain_call(c)],) + st[1:] for st in luma_trace(new_t, new_tc, sc2,
                                                                                     what in glide_cut)]
        if what in glide_cut:
            what = '%s (but for bug 1216\'s glide back, reset before each frame: GB tests it)' % what
        if what in lintended:
            a, b = no_flight_motion(a), no_flight_motion(b)
            what = '%s (but for bug 1216 G2\'s flight motion rate / frame)' % what
        diff = [i for i, (u, v) in enumerate(zip(a, b)) if u != v]
        check('W Stand on unchanged, Highway Star, %s: %d frames, every call / place / motion the same' % (what, len(a)),
              not diff and len(a) == len(b), 'first differing frame %s' % diff[:1])


# ---- UL: the Stand-off up special's three hits (report 2026-12-19, README "Up special (Stand off): hitlag and the carry")
# HsOffSpecialHi's hits (tico game.bin after tools/yuya_upb_link_acmd.py; bone 0x7D0 = TransN, his feet: up to 1219e
# 0x7D1, which the game reads as RotN, tools/yuya_tico_joints.py; offsets and radii x his size): (first motion frame,
# forward, up, radius, damage); each live 2 frames
UPB_HITS = [(34.0, 7.5, 12.0, 4.63, 6.0), (44.0, 7.0, 12.0, 6.0, 6.0), (54.0, 5.5, 15.5, 6.0, 8.0)]
UPB_STUN = 20                     # set knockback 50: 50 x 0.4 frames of hitstun (README "Up special (Stand off)")
UPB_BODY = (3.0, 13.0, 4.0)       # the victim's body: a capsule from 3 to 13 over its feet, radius 4 (a medium fighter)
UPB_GRAV, UPB_FALL, UPB_DECAY = 0.087, 1.5, 0.051   # its gravity / fall speed (Mario's), Smash 4's knockback decay a frame
UPB_VICTIM = 2                    # its player slot (Yuya: 1)
HITSTUN, HITSTOP = 0x0F000058, 0x0F00005B           # + 8 x slot (tools/position_vars_cave.py)


class LumaUp(LumaSp):
    """Highway Star with his hitlag (StopModule(1): self.stop frames)"""
    def __init__(self, path, cpath):
        LumaSp.__init__(self, path, cpath)
        self.stop = 0

    def sys(self, sid, a):
        if sid == 0x30 and a and a[0] == 0x1:                 # StopModule(1): in hitlag
            self.calls.append((sid, tuple(a)))
            return int(self.stop > 0)
        return LumaSp.sys(self, sid, a)


def upb_hitlag(dmg):
    """Smash 4's hitlag: floor(damage x 0.3846154 + 5) (hitlag multiplier 1)"""
    return int(dmg * 0.3846154 + 5.0)


def upb_touch(hx, hy, r, vx, vy):
    lo, hi, br = UPB_BODY
    cy = min(max(hy, vy + lo), vy + hi)
    return math.hypot(hx - vx, hy - cy) < r + br


def upb_sim(path, cpath, aim=(0.0, 1.0), dist=HIO_MIN, air=False, pct=0.0, push='367', hs_lag=True, scale=1.15,
            x0=-40.0, frames=140, trace=None):
    """the victim's path through the Stand-off up special, frame by frame, with the build's tico MSC moving Highway Star
    (and, from this build, carrying the victim). Yuya at (x0, 0) on the stage (air: (x0, 60)), facing right, sends Highway
    Star along aim over dist; the victim (slot 2) stands where hit 1 reaches on its first frame. Each game frame: his MSC
    (pin / flight / carry: it reads the motion frame), the victim's own move (out of its hitstop: its speed, knockback
    decay, gravity, the floor unless the carry gave it the air's collision), the hits live on that motion frame tested
    against its body, then his motion frame + 1 out of hitlag. A hit: Smash 4 hitlag for both (hs_lag False: him none),
    hits 1 / 2 20 frames of hitstun and a push (push '367': his motion over that frame, 0 on a hitbox's first; 'none';
    'away': 50 x 0.03 at 45 degrees away from him); hit 3: done. pct: only hit 3's knockback reads it (hits 1 / 2 are set
    knockback), noted in the trace. Returns (the hits that landed [(hit, motion frame, game frame)], the trace rows)"""
    L = LumaUp(path, cpath)
    L.run('func_43')
    y0 = 60.0 if air else 0.0
    L.stage = Stage.LINES
    L.slot(1, x=x0, y=y0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=scale)
    L.frame()                                                  # pinned beside Yuya, his rising chop on Yuya's frame
    hx, hy = L.pos[0], L.pos[1]
    vx, vy = hx + UPB_HITS[0][1] * scale, (0.0 if not air else hy + (UPB_HITS[0][2] - 8.0) * scale)
    svx, svy, stun, stop, in_air = 0.0, 0.0, 0, 0, air
    L.slot(UPB_VICTIM, kind=0x3, x=vx, y=vy, lr=-1.0)
    L.slot(1, x=x0, y=y0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=scale, mode=3.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = aim[0] * dist, aim[1] * dist
    landed, rows, last = [], [], None
    for g in range(frames):
        f = L.floats
        f[POS + 4 * UPB_VICTIM], f[POS + 4 * UPB_VICTIM + 1] = vx, vy
        f[HITSTUN + 8 * UPB_VICTIM], f[HITSTOP + 8 * UPB_VICTIM] = float(stun), 1.0 if stop > 0 else 0.0
        f.pop(KIND + 8 * (UPB_VICTIM + 3) + 6, None)
        before = L.pos
        L.frame()
        md = L.shared(1, 7)
        if md < 3.5:                                           # (the launch is on the first frame)
            L.slot(1, x=x0, y=y0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=scale, mode=3.0)
        cx, cy = f[POS + 4 * UPB_VICTIM], f[POS + 4 * UPB_VICTIM + 1]
        carried = (cx, cy) != (vx, vy)
        vx, vy = cx, cy
        if f.get(KIND + 8 * (UPB_VICTIM + 3) + 6) == 5.0:
            in_air = True
        if stop > 0:
            stop -= 1
        else:
            if stun > 0:
                stun -= 1
            vx, vy = vx + svx, vy + svy
            sp = math.hypot(svx, svy)
            if sp > 0:
                k = max(sp - UPB_DECAY, 0.0) / sp
                svx, svy = svx * k, svy * k
            if in_air:
                svy = max(svy - UPB_GRAV, -UPB_FALL)
            if not air and vy < 0.0 and -70.0 <= vx <= 70.0:  # the stage's floor
                vy, svy, in_air = 0.0, 0.0, False
        mf = L.mframe
        hit_now = None
        if md > 3.5 and md < 4.5:
            for n, (hf, fwd, up, r, dmg) in enumerate(UPB_HITS):
                if hf <= mf < hf + 2.0 and n not in [h[0] for h in landed] and \
                        upb_touch(L.pos[0] + L.lr * fwd * scale, L.pos[1] + up * scale, r * scale, vx, vy):
                    hit_now = n
                    landed.append((n, mf, g))
                    lag = upb_hitlag(dmg)
                    stop = lag
                    if hs_lag:
                        L.stop = lag + 1                       # (counted down below this frame)
                    if n < 2:
                        stun = UPB_STUN
                        if push == '367':
                            svx, svy = (0.0, 0.0) if mf == hf else (L.pos[0] - before[0], L.pos[1] - before[1])
                        elif push == 'away':
                            svx, svy = L.lr * 1.5 * math.cos(math.pi / 4), 1.5 * math.sin(math.pi / 4)
                        else:
                            svx, svy = 0.0, 0.0
                        in_air = in_air or svy > 0
                    break
        if trace is not None:
            rows.append((g, round(mf, 1), L.stop > 0, round(L.pos[0], 2), round(L.pos[1], 2), round(vx, 2), round(vy, 2),
                         carried, stun, stop, hit_now, md))
        if hit_now == 2 or md > 4.5:
            break
        if L.stop > 0:
            L.stop -= 1
        elif L.rate:
            L.mframe += L.rate
        last = md
    if trace is not None:
        trace.append(rows)
    return landed, rows


UPB_CASES = [(pct, air, name, dist, aim)
             for pct in (0.0, 100.0) for air in (False, True)
             for name, dist in (('tapped', HIO_MIN), ('charged', HIO_MAX))
             for aim in ((0.0, 1.0), (0.7071, 0.7071), (1.0, 0.0))]


def upb_link_checks(path, cpath, base=None, trace_out=None):
    """UL: the Stand-off up special's hits link"""
    sc = 1.15
    # hitlag: he stands still
    L = LumaUp(path, cpath)
    L.run('func_43')
    L.slot(1, x=0.0, y=60.0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc)
    L.frame()
    L.slot(1, x=0.0, y=60.0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc, mode=3.0)
    L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, HIO_MIN
    L.frame()
    p1 = L.pos
    L.mframe += 1.0
    L.stop = 7
    ps = []
    for _ in range(7):
        L.frame()
        ps.append(L.pos)
        L.stop -= 1
    L.frame()
    check('UL in his hitlag (StopModule 1, 7 frames) he stands still, no distance used, no frame counted; then on at '
          '1 x %g' % sc, all(p == p1 for p in ps) and near(L.pos, (p1[0], p1[1] + sc, p1[2]))
          and L.G('yy_tv_t') == 2, str((p1, ps[-1], L.pos, L.G('yy_tv_t'))))
    # the end waits for hit 3
    got = []
    for d, lr in ((HIO_MIN, 1.0), (HIO_MIN, -1.0)):
        L = LumaUp(path, cpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=60.0, lr=lr, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc)
        L.frame()
        L.slot(1, x=0.0, y=60.0, lr=lr, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc, mode=3.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, d
        end, n, ys = None, 0, []
        while n < 200:
            L.frame()
            ys.append(L.pos[1])
            n += 1
            if L.shared(1, 7) > 4.5:
                end = L.mframe
                break
            L.mframe = min(L.mframe + L.rate, 57.0) if L.rate else L.mframe
        got.append((n, end, round(ys[-1] - 60.0, 3)))
    want = (23, 56.0, round(HIO_MIN + UP * sc, 3))          # (from his pinned place: Yuya's + UP x his size)
    check('UL the uncharged flight (%g at 1 x %g: 20.4 frames) waits at its end until hit 3\'s window is over (motion '
          'frame 56), then ends (mode 6); facing right and left' % (HIO_MIN, sc),
          all(g[0] == want[0] and g[1] == want[1] and abs(g[2] - want[2]) < 0.05 for g in got), str(got))
    # marking and the carry
    def flight(victims, teams=None, frame=34.0, stop=0, stun=20.0, hstop=0.0):
        L = LumaUp(path, cpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=0.0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc)
        L.frame()
        for s, (x, y) in victims.items():
            L.slot(s, kind=0x3, x=x, y=y, lr=-1.0)
            L.floats[HITSTUN + 8 * s], L.floats[HITSTOP + 8 * s] = stun, hstop
        if teams:
            L.teams.update(teams)
        L.slot(1, x=0.0, y=0.0, on=0.0, claim=2.0, motion=0x23D, frame=HIO_HOLD, scale=sc, mode=3.0)
        L.floats[SHARED + 8 + 4], L.floats[SHARED + 8 + 6] = 0.0, HIO_MAX
        L.stop = stop
        L.frame()
        return L
    L = flight({2: (0.0, 0.0), 3: (60.0, 0.0), 4: (2.0, 3.0)}, teams={4: 1, 1: 1})
    L.floats[POS + 8], L.floats[POS + 9] = 0.0, 0.0           # (the launch frame carried it already)
    L.mframe = 36.0
    L.frame()
    m = L.G('yy_hc_mask')
    tx, ty = L.pos[0] + 7.0 * sc, L.pos[1] + 4.0 * sc
    want = (0.0 + (tx - 0.0) / 8.0, 0.0 + (ty - 0.0) / 8.0)
    got = (L.floats[POS + 8], L.floats[POS + 9])
    check('UL hit 1: the one in hitstun in the box marked (slot 2), not the one 60 away (3) nor Yuya\'s teammate (4); on '
          'frame 36 it is moved 1 / 8 of the way to hit 2\'s place (7, 12 - 8 up x %g), the air\'s collision; the others '
          'stay' % sc, m == 0x4 and near(got, want) and L.floats.get(KIND + 8 * 5 + 6) == 5.0
          and (L.floats[POS + 12], L.floats[POS + 13]) == (60.0, 0.0) and (L.floats[POS + 16], L.floats[POS + 17]) ==
          (2.0, 3.0), str((hex(m), got, want)))
    L.stop = 3
    L.floats[POS + 8], L.floats[POS + 9] = 1.0, 1.0
    L.frame()
    check('UL none moved in his hitlag', (L.floats[POS + 8], L.floats[POS + 9]) == (1.0, 1.0))
    L.stop = 0
    L.floats[HITSTOP + 16] = 1.0
    L.frame()
    check('UL none moved in its own hitstop', (L.floats[POS + 8], L.floats[POS + 9]) == (1.0, 1.0))
    L.floats[HITSTOP + 16] = 0.0
    L.mframe = 44.0
    L.frame()
    check('UL on hit 2\'s frame all the way to its place', near((L.floats[POS + 8], L.floats[POS + 9]),
          (L.pos[0] + 7.0 * sc, L.pos[1] + 4.0 * sc)), str(((L.floats[POS + 8], L.floats[POS + 9]), L.pos)))
    L.mframe = 50.0
    L.frame()
    x0, y0 = L.floats[POS + 8], L.floats[POS + 9]
    L.frame()
    tx, ty = L.pos[0] + 5.5 * sc, L.pos[1] + 7.5 * sc
    check('UL after hit 2: towards hit 3\'s place (5.5, 15.5 - 8 up), 1 / 4 of the way on frame 50',
          near((L.floats[POS + 8], L.floats[POS + 9]), (x0 + (tx - x0) / 4.0, y0 + (ty - y0) / 4.0)),
          str(((L.floats[POS + 8], L.floats[POS + 9]), (tx, ty))))
    L.floats[HITSTUN + 16] = 0.0
    L.floats[POS + 8], L.floats[POS + 9] = 1.0, 1.0
    L.frame()
    check('UL out of hitstun: no longer carried', (L.floats[POS + 8], L.floats[POS + 9]) == (1.0, 1.0))
    L = flight({2: (0.0, 0.0)}, stun=0.0)
    L.mframe = 36.0
    L.frame()
    check('UL a fighter not in hitstop / hitstun: not marked', L.G('yy_hc_mask') == 0, str(L.G('yy_hc_mask')))
    L = flight({2: (0.0, 0.0)})
    L.gset('yy_hc_mask', 0)
    L.mframe = 40.0
    L.frame()
    check('UL between the hits\' windows (frame 40) nobody is marked', L.G('yy_hc_mask') == 0, str(L.G('yy_hc_mask')))
    # the simulation
    tr = [] if trace_out else None
    bad, base_bad, n = [], [], 0
    for pct, air, name, dist, aim in UPB_CASES:
        for push in ('367', 'none', 'away'):
            for lag in (True, False):
                landed, rows = upb_sim(path, cpath, aim=aim, dist=dist, air=air, pct=pct, push=push, hs_lag=lag,
                                       trace=tr)
                n += 1
                if [h[0] for h in landed] != [0, 1, 2]:
                    bad.append((pct, air, name, aim, push, lag, landed))
                if base and push == '367' and lag:
                    bl, _ = upb_sim(base[0], base[1], aim=aim, dist=dist, air=air, pct=pct, push=push, hs_lag=lag)
                    if [h[0] for h in bl] != [0, 1, 2]:
                        base_bad.append((pct, air, name, aim, [h[0] for h in bl]))
    check('UL simulated (0 %% / 100 %%, ground / air, tapped / full charge, up / diagonal / forward, 367 his motion / '
          'nothing / pushed away, his hitlag or none: %d runs): hits 1, 2 and 3 all land' % n, not bad, str(bad[:4]))
    if base:
        check('UL the previous build (367 as his motion, his hitlag): hit 2 / 3 missed in %d of %d of the same flights'
              % (len(base_bad), len(UPB_CASES)), len(base_bad) == len(UPB_CASES), str(base_bad[:4]))
    if trace_out:
        with open(trace_out, 'w') as fh:
            fh.write('game frame, motion frame, his hitlag, his x, y, victim x, y, carried, its hitstun, its hitstop, hit, '
                     'mode\n')
            k = 0
            for pct, air, name, dist, aim in UPB_CASES:
                for push in ('367', 'none', 'away'):
                    for lag in (True, False):
                        rows = tr[k]
                        k += 1
                        if push != '367' or not lag:
                            continue
                        fh.write('\n== %g %%, %s, %s (%g), aim (%g, %g), 367 his motion, his hitlag\n'
                                 % (pct, 'air' if air else 'ground', name, dist, aim[0], aim[1]))
                        for r in rows:
                            fh.write(' '.join(str(v) for v in r) + '\n')


# ---------------------------------------------------------------------------------------------------------------- ST
# README "Stand-on tuning" (request 2026-12-19). The boxes' centres (forward, up; his model's units, x his size) per
# motion frame: FK of tico game.bin's boxes (tools/hitbox_plane.py evaluate over tico main.pac / model.vbn, the
# shipped files after tools/yuya_standon_tuning_acmd.py); their radius x his size.
SS_BOX = {16: (8.12, 11.4), 17: (7.84, 12.18), 18: (7.49, 12.9), 19: (6.86, 13.46), 20: (6.76, 11.65),
          21: (6.51, 11.67), 22: (6.38, 11.56), 23: (6.29, 11.52), 24: (6.54, 11.43), 25: (6.86, 11.37),
          26: (7.11, 11.51), 27: (7.23, 11.42), 28: (7.25, 11.15), 29: (7.04, 10.85), 30: (7.12, 11.04),
          31: (7.04, 10.95), 32: (6.98, 10.95), 33: (6.93, 10.91), 34: (6.92, 10.89), 35: (7.01, 10.85),
          36: (6.94, 11.52), 37: (6.86, 11.37), 38: (7.71, 10.99)}
SS_NEW = (16, 20, 22, 23, 25, 28, 30, 32, 33, 35)    # a rapid hit's box made (Remove_All_Hitboxes before: hits again)
SS_FIN, SS_R = 38, 5.13                              # the finisher's single frame; the boxes' radius
FA_BOX = {10: (6.21, 12.54), 11: (6.44, 12.74), 18: (7.11, 11.22), 19: (7.02, 11.18), 20: (6.85, 11.18),
          21: (6.73, 11.24)}
FA_R = 3.42


def st_kb(fkb, w=100.0, kbg=100.0):
    """Smash 4 set knockback (damage-independent): ((10 x FKB / 20 + 1) x 1.4 x 200 / (w + 100) + 18) x KBG / 100"""
    return ((10.0 * fkb / 20.0 + 1.0) * 1.4 * 200.0 / (w + 100.0) + 18.0) * kbg / 100.0


def ss_sim(path, cpath, q, air, start, w=100.0, carry=True, scale=1.15, lr=1.0):
    """the Stand-on side special (Yuya's 0x260 / air 0x25F, Highway Star's 0x62 / 0x8F) frame by frame with the build's
    tico MSC (his place on Yuya's frame: offset + the charge q's travel; the carry): Yuya at (0, 0) (air: (0, 60)), the
    victim (slot 2) in front where the first box reaches ('centre': its centre; 'edge': its far edge). Each frame: his
    MSC (AttackModule 0x2726 2 answers the last frame's hit), the victim's own move (out of hitstun: none; the rapid
    hits' set knockback 25: st_kb, 361 = 0 on the ground (under 32... the floor holds it: along it), 44 degrees in the
    air; Smash 4's decay, gravity), then the boxes on that frame against its body (no hitlag: DisableHitlag). carry False:
    as if no carry (AttackModule never answers). Returns the rapid hits landed and whether the finisher did"""
    L = LumaSp(path, cpath)
    L.run('func_43')
    ym = 0x25F if air else 0x260
    y0 = 60.0 if air else 0.0
    L.slot(1, x=0.0, y=y0, lr=lr, on=1.0, claim=2.0, motion=ym, frame=15.0, scale=scale)
    L.floats[SHARED + 8 + 3] = ym + q
    L.frame()
    hx, hy = L.pos[0], L.pos[1]
    bf, bu = SS_BOX[16]
    reach = bf * scale + (SS_R * scale + UPB_BODY[2] - 0.5 if start == 'edge' else 0.0)
    vx = hx + lr * reach
    vy = hy + (bu - 8.0) * scale if air else 0.0
    svx, svy, stun, in_air = 0.0, 0.0, 0, air
    rapid, fin, hit_last, boxes_hit = 0, False, 0, set()
    kb = st_kb(25.0, w)
    g = 16.0
    while g < 40.0:
        f = L.floats
        L.slot(UPB_VICTIM, kind=0x3, x=vx, y=vy, lr=-lr)
        f[HITSTUN + 8 * UPB_VICTIM], f[HITSTOP + 8 * UPB_VICTIM] = float(stun), 0.0
        f[KIND + 8 * (UPB_VICTIM + 3) + 6] = 5.0 if in_air else 0.0
        L.hit = hit_last if carry else 0
        L.slot(1, x=0.0, y=y0, lr=lr, on=1.0, claim=2.0, motion=ym, frame=float(g), scale=scale)
        L.floats[SHARED + 8 + 3] = ym + q
        L.frame()
        g += SS_MH_RATE if SS_MH[0] <= g < SS_MH[1] else 1.0   # 1219p: Yuya's motion at 0.8 over the multihit
        vx, vy = f[POS + 4 * UPB_VICTIM], f[POS + 4 * UPB_VICTIM + 1]
        if f.get(KIND + 8 * (UPB_VICTIM + 3) + 6) == 5.0:
            in_air = True
        if stun > 0:
            stun -= 1
            vx, vy = vx + svx, vy + svy
            sp = math.hypot(svx, svy)
            if sp > 0:
                k = max(sp - UPB_DECAY, 0.0) / sp
                svx, svy = svx * k, svy * k
            if in_air:
                svy = max(svy - UPB_GRAV, -UPB_FALL)
        if not air and vy < 0.0:
            vy, svy, in_air = 0.0, 0.0, False
        hit_last = 0
        mf = int(round(L.mframe))
        L.mframe += L.rate or 0.0                          # (his motion steps after his MSC, as the game's)
        if mf not in SS_BOX:
            continue
        bf, bu = SS_BOX[mf]
        box = max(b for b in SS_NEW + (SS_FIN,) if b <= mf)
        if box in boxes_hit:
            continue
        if upb_touch(L.pos[0] + L.lr * bf * scale, L.pos[1] + bu * scale, SS_R * scale, vx, vy):
            boxes_hit.add(box)
            hit_last = 1
            if box == SS_FIN:
                fin = True
                break
            rapid += 1
            stun = int(kb * 0.4)
            a = 0.0 if not in_air else math.radians(44.0)
            svx, svy = L.lr * kb * 0.03 * math.cos(a), kb * 0.03 * math.sin(a)
    return rapid, fin


def fa_sim(path, cpath, drift, low, w=100.0, carry=True, scale=1.15):
    """the Stand-on forward air (Yuya's 0x259, Highway Star's 0xf): Yuya in the air at (0, 60) (low: just over the
    floor, the victim standing on it) drifting forward `drift` a frame; the victim where hit 1 reaches; hit 1 (frames
    10 - 11) set knockback 40 (st_kb), 367: the hitbox's own movement that frame (0 on its first), 18 frames of hitstun at
    w 100; then hit 2 (18 - 21). Returns (hit 1, hit 2) landed"""
    L = LumaSp(path, cpath)
    L.run('func_43')
    y0 = 4.0 if low else 60.0
    L.slot(1, x=0.0, y=y0, on=1.0, claim=2.0, motion=0x259, frame=9.0, scale=scale)
    L.frame()
    bf, bu = FA_BOX[10]
    vx = L.pos[0] + bf * scale
    vy = 0.0 if low else L.pos[1] + (bu - 8.0) * scale
    svx, svy, stun, in_air = 0.0, 0.0, 0, not low
    h1 = h2 = False
    hit_last, before = 0, L.pos
    yx = 0.0
    kb = st_kb(40.0, w)
    for g in range(10, 23):
        f = L.floats
        yx += drift
        L.slot(UPB_VICTIM, kind=0x3, x=vx, y=vy, lr=-1.0)
        f[HITSTUN + 8 * UPB_VICTIM], f[HITSTOP + 8 * UPB_VICTIM] = float(stun), 0.0
        f[KIND + 8 * (UPB_VICTIM + 3) + 6] = 5.0 if in_air else 0.0
        L.hit = hit_last if carry else 0
        before = L.pos
        L.slot(1, x=yx, y=y0, on=1.0, claim=2.0, motion=0x259, frame=float(g), scale=scale)
        L.frame()
        vx, vy = f[POS + 4 * UPB_VICTIM], f[POS + 4 * UPB_VICTIM + 1]
        if f.get(KIND + 8 * (UPB_VICTIM + 3) + 6) == 5.0:
            in_air = True
        if stun > 0:
            stun -= 1
            vx, vy = vx + svx, vy + svy
            sp = math.hypot(svx, svy)
            if sp > 0:
                k = max(sp - UPB_DECAY, 0.0) / sp
                svx, svy = svx * k, svy * k
            if in_air:
                svy = max(svy - UPB_GRAV, -UPB_FALL)
        if vy < 0.0:
            vy, svy, in_air = 0.0, 0.0, False
        hit_last = 0
        mf = int(round(L.mframe))
        L.mframe += L.rate or 0.0
        if mf not in FA_BOX:
            continue
        bf, bu = FA_BOX[mf]
        if upb_touch(L.pos[0] + L.lr * bf * scale, L.pos[1] + bu * scale, FA_R * scale, vx, vy):
            if mf < 12 and not h1:
                h1, hit_last = True, 1
                stun = int(kb * 0.4)
                mv = (0.0, 0.0) if mf == 10 else (L.pos[0] - before[0], L.pos[1] - before[1])
                m = math.hypot(*mv)
                svx, svy = (mv[0] / m * kb * 0.03, mv[1] / m * kb * 0.03) if m > 1e-6 else (0.0, 0.0)
            elif mf >= 18 and h1:
                h2 = True
                break
    return h1, h2


def standon_tuning_checks(path, cpath):
    """ST: README "Stand-on tuning" (request 2026-12-19), Highway Star's side"""
    # ST the side special's link at every charge
    runs, miss, nocarry = 0, [], []
    for q in [i / 10.0 for i in range(10)] + [0.999]:     # (yuya.c caps it at 0.999: 1 would be the next motion)
        for air in (False, True):
            for start in ('centre', 'edge'):
                for w in (70.0, 100.0, 120.0):
                    runs += 1
                    r, fin = ss_sim(path, cpath, q, air, start, w)
                    if not fin or r < 3:
                        miss.append((q, air, start, w, r, fin))
                    r0, fin0 = ss_sim(path, cpath, q, air, start, w, carry=False)
                    if not fin0:
                        nocarry.append((q, air, start, w))
    check('ST side special: the rapid hits link into the finisher at every charge (0 - 0.9 by 0.1 and 0.999, ground / air, the '
          'victim at the first box\'s centre / far edge, weight 70 / 100 / 120: %d runs; without the carry %d of them '
          'miss it)' % (runs, len(nocarry)), not miss, str(miss[:6]))
    r, fin = ss_sim(path, cpath, 0.999, False, 'centre', lr=-1.0)
    check('ST side special: facing left, full charge: links too', fin, str((r, fin)))
    # ST the marking: not Yuya's teammate, not one in its own hitstop is moved, not outside the box, not on a whiff
    def side(q=0.5, frame=24.0, hit=1, team=None, hstop=0.0, x=None, ground=True):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x260, frame=frame, scale=1.15)
        L.floats[SHARED + 8 + 3] = 0x260 + q
        L.frame()
        tx = L.pos[0] + 7.0 * 1.15 if x is None else x
        L.slot(2, kind=0x3, x=tx + 3.0, y=0.0 if ground else 5.0, lr=-1.0)
        L.floats[HITSTUN + 16], L.floats[HITSTOP + 16] = 10.0, hstop
        L.floats[KIND + 8 * 5 + 6] = 0.0 if ground else 5.0
        if team is not None:
            L.teams.update({2: team, 1: team})
        L.hit = hit
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x260, frame=frame + 1.0, scale=1.15)
        L.floats[SHARED + 8 + 3] = 0x260 + q
        L.mframe = frame + 1.0
        L.frame()
        return L, tx + 3.0
    L, x0 = side()
    k = 0.6
    want = x0 + (L.pos[0] + 7.0 * 1.15 - x0) * k
    check('ST side special: the hit one (in hitstun, in the box) marked and moved 0.6 of the way to the boxes\' place '
          '(forward 7.0 x his size), along the floor only (grounded: y kept, no air collision)',
          L.G('yy_lk_mask') == 0x4 and abs(L.floats[POS + 8] - want) < 1e-3 and L.floats[POS + 9] == 0.0
          and L.floats[KIND + 8 * 5 + 6] == 0.0, str((L.G('yy_lk_mask'), L.floats[POS + 8], want)))
    L, x0 = side(ground=False)
    ty = L.pos[1] + (11.2 - 8.0) * 1.15
    check('ST side special, an airborne one: y too (its feet 8 under the boxes\' 11.2), the air\'s collision',
          abs(L.floats[POS + 9] - (5.0 + (ty - 5.0) * 0.6)) < 1e-3 and L.floats[KIND + 8 * 5 + 6] == 5.0,
          str((L.floats[POS + 9], ty)))
    got = [side(hit=0)[0].G('yy_lk_mask'), side(team=7)[0].G('yy_lk_mask'), side(x=300.0)[0].G('yy_lk_mask'),
           side(frame=12.0)[0].G('yy_lk_mask'), side(frame=37.5)[0].G('yy_lk_mask')]
    check('ST side special: none marked on a whiff (AttackModule 0x2726 2 = 0), a teammate, one far off, before the boxes '
          '(frame 13), on the finisher\'s frame (38.5)', got == [0, 0, 0, 0, 0], str(got))
    L, x0 = side(hstop=1.0)
    check('ST side special: one in its own hitstop marked but not moved', L.G('yy_lk_mask') == 0x4
          and L.floats[POS + 8] == x0, str((L.G('yy_lk_mask'), L.floats[POS + 8], x0)))
    # ST the forward air's hit 1 links into hit 2
    runs, miss = 0, []
    for drift in (0.0, 0.5, 1.0):
        for low in (False, True):
            for w in (70.0, 100.0, 120.0):
                runs += 1
                h1, h2 = fa_sim(path, cpath, drift, low, w)
                if not (h1 and h2):
                    miss.append((drift, low, w, h1, h2))
    check('ST forward air: hit 1 (autolink 367, set knockback) links into hit 2 (Yuya drifting 0 / 0.5 / 1 a frame, in '
          'the air / just over the floor, weight 70 / 100 / 120: %d runs)' % runs, not miss, str(miss))
    # ST the down special's shield stun (q 7 = 1000 + 25 frames)
    Q7 = KIND + 8 * 5 + 7

    def lw(status=0x1E, hit=None, team=None, x=8.0, motion=0x264, frame=28.0):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=motion, frame=frame, scale=1.15)
        L.frame()
        L.slot(2, kind=0x3, x=x, y=0.0, lr=-1.0, status=status)
        if team is not None:
            L.teams.update({2: team, 1: team})
        L.floats[HITSTOP + 16] = 1.0
        L.hit = {0x4: 1} if hit is None else hit
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=motion, frame=frame + 1.0, scale=1.15)
        L.frame()
        return L
    L = lw()
    seq = [L.floats.get(Q7)]
    L.hit = 0
    for hs_ in (1.0, 1.0, 0.0, 0.0, 0.0):
        L.floats[HITSTOP + 16] = hs_
        L.floats[Q7] = 1008.0 if hs_ == 0.0 else L.floats[Q7]
        L.frame()
        seq.append(L.floats.get(Q7))
    check('ST down special on a shield: 25 frames of shield stun (q 7 = 1025) through its hitstop and its first frame '
          'out, 1024 the second, then left to run (vanilla 11)', seq == [1025.0, 1025.0, 1025.0, 1025.0, 1024.0, 1008.0]
          and L.G('yy_lw_mask') == 0, str(seq))
    got = [lw(status=0x1D).floats.get(Q7), lw(hit={0x2: 1}).floats.get(Q7), lw(team=5).floats.get(Q7),
           lw(x=200.0).floats.get(Q7), lw(motion=0x260).floats.get(Q7)]
    check('ST down special: no shield stun written for one not in GuardDamage, a hit on a hurtbox, a teammate, one far '
          'off, another move (the side special)', got == [None] * 5, str(got))
    L = lw()
    L.hit = 0
    for _ in range(45):
        L.frame()
    check('ST down special: a mark ends after 40 frames (one held in hitstop)', L.G('yy_lw_mask') == 0)
    L = lw(motion=0x263)
    check('ST down special in the air (HsSpecialAirLw 0x93): the same', L.floats.get(Q7) == 1025.0, str(L.floats.get(Q7)))
    # ST the up special's hit effect (0x34A0032) from MSC, once, on its first hit on a hurtbox
    L = LumaSp(path, cpath)
    L.run('func_43')
    L.slot(1, x=0.0, y=60.0, on=1.0, claim=2.0, motion=0x261, frame=0.0, scale=1.15, mode=3.0)
    L.floats[SHARED + 8 + 6] = HI_MAX
    L.frame()
    fx = lambda: [c for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A0032)]
    L.calls = []
    L.frame()
    none = fx()
    L.hit = {0x2: 1}
    L.calls = []
    L.frame()
    one = fx()
    at = L.pos
    L.calls = []
    L.frame()
    again = fx()
    pos = tuple(round(i2f(w), 3) for w in one[0][1][2:5]) if one else None
    check('ST up special: its hit effect 0x34A0032 from MSC on the flight\'s first hit on a hurtbox (none before, not again), '
          'nobody struck near: at his hitbox (TransN + 6 x his size up), 0.5 x his size',
          not none and len(one) == 1 and not again and pos == (round(at[0], 3), round(at[1] + 6.0 * 1.15, 3), 0.0)
          and abs(i2f(one[0][1][8]) - 0.5 * 1.15) < 1e-4, str((none, one, again, pos, at)))
    # ST ... drawn on the fighter hit (README "Hit effects on the victim"): its body point nearest the hitbox (forward
    # within 3.5 of its place, 2 - 13 over its feet); a teammate / one not struck / one far off is not taken
    def upfx(victims, teams=None):
        L = LumaSp(path, cpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=60.0, on=1.0, claim=2.0, motion=0x261, frame=0.0, scale=1.15, mode=3.0)
        L.floats[SHARED + 8 + 6] = HI_MAX
        L.frame()
        p = L.pos
        for s_, (dx, dy, st) in victims.items():
            L.slot(s_, kind=0x3, x=p[0] + dx, y=p[1] + 3.45 + dy, lr=-1.0)
            L.floats[HITSTUN + 8 * s_] = 10.0 if st else 0.0
        if teams:
            L.teams.update(teams)
        L.hit = {0x2: 1}
        L.calls = []
        L.frame()
        c = [c for c in L.calls if c[0] == 0x1C and c[1][:2] == (0x3, 0x34A0032)]
        return L.pos, tuple(round(i2f(w), 3) for w in c[0][1][2:4]) if c else None
    p, got = upfx({2: (10.0, 0.0, True)})
    by = p[1] + 6.0 * 1.15
    w1 = (round(p[0] + 10.0 - 3.5, 3), round(min(max(by, p[1] + 2.0), p[1] + 13.0), 3))
    p2, got2 = upfx({2: (0.0, -20.0, True)})
    w2 = (round(p2[0], 3), round(p2[1] - 20.0 + 13.0, 3))
    p3, got3 = upfx({2: (6.0, 0.0, True), 3: (2.0, 0.0, True), 4: (1.0, 0.0, False), 5: (1.5, 0.0, True)},
                    teams={5: 1, 1: 1})
    w3 = (round(p3[0], 3), round(p3[1] + 6.0 * 1.15, 3))
    p4, got4 = upfx({2: (200.0, 0.0, True)})
    check('ST up special\'s hit effect on the victim: one 10 ahead -> its near side (3.5 before it) at the box\'s height; '
          'one 20 below -> 13 over its feet; the nearest struck one (not the unstruck one, not a teammate) -> inside it, '
          'the box\'s place; one 200 off -> the box\'s centre', got == w1 and got2 == w2 and got3 == w3
          and got4 == (round(p4[0], 3), round(p4[1] + 6.0 * 1.15, 3)), str(((got, w1), (got2, w2), (got3, w3), got4)))
    # ST the up special's numbers (tico): the held pose 20, the pre-launch cap 18, ledge play-on 44, the way back 4
    got = [round(i2f(L.run(n)), 3) for n in ('yy_tv_hold_f', 'yy_tv_rest_f', 'yy_ur_speed', 'yy_tvo_dmax')]
    check('ST up special constants: held pose frame 20 (was 43), on again from 44, back at 4 a frame, the Stand-off '
          'longest travel 139.297', got == [20.0, 44.0, 4.0, 139.297], str(got))


def bone_mark_checks(yc, tc):
    """1219l: port_check E20 (msc-bone-effect-moved) finds the drain mark's old form (a 0x272C bone request moved with
    0x17: it drifted off the victim) and passes the sources as they are"""
    import port_check as PC
    old = """void mark(int s)
{
    if (yy_dm_h == 0 || EffectModule(0x1a, yy_dm_h) == 0)
    {
        EffectModule(0x272c, 0x34a002d, 0, 0.0f, 0.0f, 0.0f, 0, 0, 0, 1.0f, 0, 0, 0, 0, 0, 0, 120, 146, 2550);
        yy_dm_h = EffectModule(0x30);
    }
    EffectModule(0x17, yy_dm_h, x, y, z);
}
"""
    new = old.replace('EffectModule(0x272c, 0x34a002d, 0, 0.0f, 0.0f, 0.0f, 0, 0, 0, 1.0f, 0, 0, 0, 0, 0, 0, 120, 146, '
                      '2550)', 'EffectModule(0x3, 0x34a003f, x, y, z, 0.0f, 0.0f, 0.0f, 1.0f, 0, 0xffffffff)')
    got = [PC.bone_effects_moved(t) for t in (old, new, open(yc).read(), open(tc).read())]
    check('E20 (1219l): port_check finds a bone request (0x272C) moved by its handle (0x17), not a world one (0x3); '
          'yuya.c / tico.c clean', [len(g) for g in got] == [1, 0, 0, 0] and got[0][0][1:] == ('yy_dm_h', 0x272C),
          str(got))


# ---------------------------------------------------------------------------------------------------------------- 1219p
def p1219_checks(path, cpath, tpath, tcpath):
    """NP: package 1219p (requests 2026-12-19; README "1219p")"""
    S4, SN, SS = 0x10, 0x1000, 0x2000
    AIRDODGE = 0x400000

    # P1 the air Stand Rush's shield press: no air dodge, also on the frame its end asks Fall (whose main turns the air
    # groups back on and runs its loop at once); a new press still dodges
    def dodge(ad, cmd=AIRDODGE):
        y = spec_yuya(path, cpath, air=True)
        y.run('func_2241')
        y.gset('global18', 2)
        y.gset('yy_rush_ad', ad)
        y.gset('global24', cmd)
        y.trans = True
        y.requests = []
        y.run('func_62')
        return [r for r in y.requests if r[0] == 0x22]
    got = [dodge(ad) for ad in (0, 1, 2)]
    check('NP1 func_62 (the air dodge\'s one way in): the Stand Rush\'s press held (yy_rush_ad 1) or let go and not '
          'pressed again (2) -> no air dodge; 0 -> the air dodge', got == [[(0x22, 1)], [], []], str(got))
    y = spec_yuya(path, cpath, air=True)
    y.run('func_2241')
    y.gset('global18', 2)
    y.run('func_2277')
    y.motion, y.mframe, y.pressed = 0x25F, 20.0, {3}
    y.run('yy_s_loop')                                      # the Stand Rush asked (its press: yy_rush_ad 1)
    y.floats[VAR + 6] = 2.0                                 # the pause's answer: Fall next
    y.requests = []
    y.run('yy_s_loop')
    asked = list(y.requests)
    y.shift(0xE)
    y.trans = True
    y.gset('global24', AIRDODGE)                            # the press still in the buffer (it didn't age in the pause)
    y.requests = []
    y.run('func_82')                                        # the hook, then Fall's main (func_40: the groups on) + loop
    y.run('func_501')
    first = [r for r in y.requests if r[0] == 0x22]
    y.pressed = set()
    y.requests = []
    y.run('func_82')
    y.run('func_503')
    let_go = [r for r in y.requests if r[0] == 0x22]
    y.pressed = {3}
    y.requests = []
    y.run('func_82')
    y.run('func_503')
    again = [r for r in y.requests if r[0] == 0x22]
    check('NP1 air Stand Rush (the user: "airdodge happens immediately as well"): its end asks Fall; Fall\'s first frame '
          '(main + loop, the press still buffered, every group on) -> no air dodge; let go -> none; a new press -> the '
          'air dodge', asked == [(0xE, 0)] and first == [] and let_go == [] and again == [(0x22, 1)],
          str((asked, first, let_go, again)))
    # ... the specials the same way: every special ask goes through func_72(global25 - 28)
    y = spec_yuya(path, cpath)
    y.run('func_2241')
    fns = [y.G(g) for g in ('global25', 'global26', 'global27', 'global28')]
    ok = all(f == y.fn['yy_spec_ok'].bounds[0] for f in fns)
    y.gset('yy_rush_on', 1)
    during = [y.run('func_72', f) for f in fns]
    y.gset('yy_rush_on', 0)
    after = [y.run('func_72', f) for f in fns]
    check('NP1 specials: global25 - 28 (side / up / down / neutral) are yy_spec_ok: 0 in a Stand Rush (its first-frame '
          'loop too), 1 otherwise', ok and during == [0] * 4 and after == [1] * 4, str((fns, during, after)))
    y = spec_yuya(path, cpath)
    y.run('func_2241')
    y.gset('yy_rush_on', 1)
    y.trans = True
    y.gset('global24', SS)
    y.requests = []
    y.run('func_43')
    blocked = list(y.requests)
    y.gset('yy_rush_on', 0)
    y.requests = []
    y.run('func_43')
    check('NP1 a ground status\'s special ask (func_43, side special pressed, its group on): none in a Stand Rush, the '
          'side special after it', blocked == [] and y.requests == [(0x153, 1)], str((blocked, y.requests)))

    # P2 the side special's multihit at 0.8, Yuya's and Highway Star's (the same values)
    rates = []
    y = spec_yuya(path, cpath)
    y.run('func_2277')
    for f in (6.0, 10.0, 16.0, 20.0, 37.0, 38.0, 45.0):
        y.motion, y.mframe = 0x260, f
        y.run('yy_s_loop')
        rates.append(y.mrate)
    L = LumaSp(tpath, tcpath)
    same = all(abs(i2f(y.run('yy_s_mh_rate', f2i(f))) - i2f(L.run('yy_s_mh_rate', f2i(f)))) < 1e-6
               for f in (0.0, 15.9, 16.0, 30.0, 37.9, 38.0, 50.0))
    check('NP2 side special (Stand on): Yuya\'s motion at 1, 0.8 on frames 16 - 38 (the ten rapid hits in 27.5 frames, '
          'not 22), 1 after; tico.c\'s yy_s_mh_rate the same', [round(r, 3) for r in rates] ==
          [1.0, 1.0, 0.8, 0.8, 0.8, 1.0, 1.0] and same, str(rates))
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x260, frame=10.0, scale=1.0)
    L.frame()
    seen = []
    for f in (11.0, 16.0, 20.0, 30.0, 38.0):
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=0x260, frame=f, scale=1.0)
        L.frame()
        seen.append(L.rate)
    check('NP2 Highway Star\'s pair follows at Yuya\'s rate: 1 / 0.8 / 0.8 / 0.8 / 1', [round(r, 3) for r in seen] ==
          [1.0, 0.8, 0.8, 0.8, 1.0], str(seen))
    sp = []
    for f in (21.0, 40.0):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x260, frame=20.0, scale=1.0)
        L.frame()
        L.slot(1, x=10.0, y=20.0, on=1.0, claim=2.0, motion=0x260, frame=21.0, scale=1.0, mode=1.0)
        L.frame()
        L.mframe = f
        L.frame()
        sp.append(L.rate)
    check('NP2 ... and alone in a Stand Rush\'s split (yy_split): 0.8 on frame 21, 1 on 40', [round(r, 3) for r in sp]
          == [0.8, 1.0], str(sp))

    # P3 a Stand-on move cancelled into itself (IASA: up air -> up air): its motion and scripts start again
    def follow(seq, ym=0x25B):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        out = []
        for f in seq:
            L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, motion=ym, frame=f, scale=1.0)
            L.frame()
            out.append((L.count(0x12, (0x1,)), L.count(0x2E, (0x2719,)), L.mframe))
        return L, out
    L, out = follow([0.0, 1.0, 10.0, 25.0, 1.0])
    hm = L.motion
    check('NP3 the same Stand-on move again (Yuya\'s frame 25 -> 1, up air 0x25B -> his 0x%X): the motion started again '
          'on Yuya\'s frame (its game / effect scripts from the start), the old hitboxes cleared first' % hm,
          out[0][0] == 1 and out[1][0] == 0 and out[3][0] == 0 and out[4][0] == 1 and out[4][1] >= 1 and
          out[4][2] == 1.0, str(out))
    _L, out = follow([0.0, 10.0, 10.0, 10.0, 11.0, 9.0, 12.0])
    check('NP3 no restart on a held frame (hitlag, the smash charge) or a small drift back (resync)',
          [o[0] for o in out] == [1, 0, 0, 0, 0, 0, 0], str(out))
    _L, out = follow([0.0, 40.0, 0.0], ym=0x0)
    check('NP3 no restart for a looping motion (the idle: Yuya\'s frame back to 0 every loop)', [o[0] for o in out[1:]]
          == [0, 0], str(out))
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=2.0, scale=1.0)
    L.frame()
    L.run('yy_fp_follow', 0x9, f2i(1.0))
    L.run('yy_fp_follow', 0x9, f2i(30.0))
    L.calls = []
    L.run('yy_fp_follow', 0x9, f2i(1.0))
    check('NP3 the footprint carrier (Stand-off neutral) restarts the same way', L.count(0x12, (0x1, 0x9)) == 1 and
          L.count(0x2E, (0x2719,)) >= 1, str(L.calls[:6]))

    # P4 / P9 the claim: Highway Star puts it back every frame (it read 0 in game), so his chain and autocombo reports
    # reach Yuya
    for claim, want in ((0.0, 2.0), (1.0, 2.0), (2.0, 2.0), (134.0, 134.0), (6.0, 6.0)):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=claim, motion=0x0, frame=1.0, scale=1.0)
        L.frame()
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=claim, motion=0x0, frame=2.0, scale=1.0)
        L.frame()
        check('NP4 Highway Star with an owner, Yuya\'s VAR_26 %g -> %g (below 1.5 claimed again, the chain\'s bits kept)'
              % (claim, want), L.shared(1, 2) == want, str(L.shared(1, 2)))
    for name, s0, air, ym, cmd, want in (('up air', 0x34, True, 0x25B, SS, 0x153), ('down tilt', 0x2A, False, 0x256,
                                                                                   SN, 0x152)):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=0.0, y=0.0, on=1.0, claim=0.0, motion=ym, frame=5.0, scale=1.0)
        L.hit = 1
        L.frame()
        k = L.shared(1, 2)
        y = spec_yuya(path, cpath, air=air)
        y.held = set()
        y.shift(s0)
        y.floats[VAR + 2] = k
        y.gset('global24', 0)
        y.requests = []
        y.run('func_82')
        y.gset('global24', cmd)
        y.requests = []
        y.run('func_82')
        check('NP4 Stand on, the claim lost (VAR_26 0): Highway Star\'s %s hits -> VAR_26 %g, Yuya\'s chain opens, '
              'special pressed -> 0x%X' % (name, k, want), k == 3.0 + HURT26 and y.requests == [(want, 1)],
              str((k, y.requests)))
    L = LumaSp(tpath, tcpath)
    L.run('func_43')
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=0.0, motion=0x253, frame=3.0, scale=1.0)
    L.hit = 1
    L.frame()
    y = spec_yuya(path, cpath)
    y.held = {0}
    y.shift(0x25)
    y.floats[VAR + 2] = L.shared(1, 2)
    y.gset('global24', 0)
    y.requests = []
    y.run('func_82')
    step2 = list(y.requests)
    y.shift(0x2A)
    L.slot(1, x=0.0, y=0.0, on=1.0, claim=y.var(2), motion=0x256, frame=1.0, scale=1.0)
    L.hit = 0
    L.frame()
    check('NP9 Stand on, the claim lost (0): Highway Star\'s jab hits a hurtbox, attack held -> the autocombo\'s down '
          'tilt; Yuya\'s VAR_26 2 + 4 + 128 then, Highway Star\'s down tilt at the autocombo\'s knockback (VAR_3 %g)'
          % AC_KB_HS, step2 == [(0x2A, 1)] and y.var(2) == 134.0 and
          abs(L.floats.get(0x0F000303, 0.0) - AC_KB_HS) < 1e-6, str((step2, y.var(2), L.floats.get(0x0F000303))))

    # P7 no crawl, no angled forward smash
    class YuyaAngles(YuyaSp):
        def sys(self, sid, a):
            if sid == 0x12 and a and a[0] == 0xC:            # MotionModule(0xC, kind): the motion exists
                self.calls.append((sid, tuple(a)))
                return 1
            if sid == 0xF and a and a[0] == 0x4:             # ControlModuleF(4): the stick's y
                self.calls.append((sid, tuple(a)))
                return f2i(self.sticky)
            return YuyaSp.sys(self, sid, a)
    picks = []
    for sy in (1.0, 0.0, -1.0):
        y = YuyaAngles(path, cpath)
        y.sticky = sy
        y.run('func_291', 1)
        picks.append(y.ints.get(0x11000002))
    check('NP7 forward smash: AttackS4S (0x5F) whatever the stick (up / level / down; AttackS4Hi / Lw there)',
          picks == [0x5F] * 3, str(picks))
    y = spec_yuya(path, cpath)
    y.ints[0x1300011B] = 1
    y.calls = []
    y.run('func_601')
    crawl_on = y.count(0x16, (0x1B, 0x1E00002D)) + y.count(0x16, (0x16, 0x1E000037)) + y.count(0x16, (0x16, 0x1E000038))
    y.trans = True
    y.gset('global31', 0xC00)
    y.requests = []
    a, b = y.run('func_619'), y.run('func_621')
    check('NP7 no crawl: Squat\'s main turns no crawl term on (even with "Has Crawl" 1), SquatF / SquatB never asked',
          crawl_on == 0 and (a, b) == (0, 0) and y.requests == [], str((crawl_on, a, b, y.requests)))

    # P10 the autocombo's neutral special: 6 frames sooner (VAR_23 + 8192)
    got = []
    for bit in (0, 0x2000):
        y = spec_yuya(path, cpath, on=0.0)
        y.floats[0x0F000317] = float(0x14 + bit)
        y.gset('yy_fn_t', 1)
        y.gset('yy_fn_c', 0)
        y.gset('global32', 0)
        y.run('yy_fn_release')
        got.append(y.mframe)
    check('NP10 the autocombo\'s neutral special (Stand off, forward, let go at once): its release entered on frame %g, '
          'not %g (yy_ac_fn_cut %g): the first hit 18 frames on, not 24' % (got[1], got[0], AC_FN_CUT),
          got == [29.0 - 1.0 - 24.0 + 1.0, 29.0 - 1.0 - 24.0 + 1.0 + AC_FN_CUT], str(got))
    import yuya_autocombo_acmd as ACT
    y = spec_yuya(path, cpath)
    vals = (i2f(y.run('yy_ac_kb_smash')), i2f(y.run('yy_ac_stun_smash')), i2f(y.run('yy_ac_fn_cut')))
    check('NP10 yuya.c yy_ac_kb_smash / yy_ac_stun_smash %s: tools/yuya_autocombo_acmd.py STUN attacks4 %s (0.4 x 3.75 = '
          '1.5 x the smash\'s own hitstun); the tilt\'s %s kept' % (vals[:2], ACT.STUN['attacks4'], ACT.STUN['attacks3']),
          all(abs(a - b) < 1e-6 for a, b in zip(vals, ACT.STUN['attacks4'] + (AC_FN_CUT,))) and
          ACT.STUN['attacks3'] == (AC_KB, 2.4) and abs(vals[0] * vals[1] - 1.5) < 1e-5, str(vals))

    # P11 the Stand-off up special from the ground: no ledge ends it; from the air its ledge pull is kept
    def off_travel(x, y, vx, vy, sit, frames=200):
        L = LumaSp(tpath, tcpath)
        L.run('func_43')
        L.slot(1, x=x, y=y, on=0.0, claim=2.0, motion=0x23D, frame=0.0, scale=1.0)
        L.frame()
        L.slot(1, x=x, y=y, on=0.0, claim=2.0, motion=0x23D, frame=vx, scale=1.0, mode=3.0)
        L.floats[SHARED + 8 + 6] = vy
        L.floats[SLOTIN + 0x20 * (1 + 3) + 0x16] = float(sit)
        tr = []
        for _ in range(frames):
            L.frame()
            tr.append((L.pos, L.shared(1, 7)))
            if L.shared(1, 7) > 4.5:
                break
        return L, tr
    L, tr = off_travel(50.0, 0.0, 60.0, 0.0, 0)
    mds = [t[1] for t in tr]
    check('NP11 Stand off from the ground, level toward the stage\'s end (Yuya at 50): no ledge (mode 5 / 7), on past '
          'it (x %.1f) to its distance\'s end (mode 6)' % tr[-1][0][0], 5.0 not in mds and 7.0 not in mds and
          mds[-1] == 6.0 and tr[-1][0][0] > 100.0, str(tr[-1]))
    L, tr = off_travel(50.0, 0.0, 60.0, 0.0, 2)
    check('NP11 ... from the air (SITUATION 2): its ledge (70, 0) as before (mode 7: the recovery\'s pull)',
          tr[-1][1] == 7.0 and (L.shared(1, 4), L.shared(1, 6)) == (70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    k = math.sqrt(0.5)
    L, tr = off_travel(20.0, 20.0, 120.0 * k, -120.0 * k, 0)
    mds = [t[1] for t in tr]
    lev = [t[0][1] for t in tr if t[0][0] > 71.0]
    check('NP11 Stand off from the ground, aimed down at the floor: he slides, off its end (70) he flies on level (y %s) '
          'with what is left, no ledge, mode 6 at the end' % sorted(set(round(v, 3) for v in lev)),
          5.0 not in mds and 7.0 not in mds and mds[-1] == 6.0 and lev and all(abs(v) < 1e-6 for v in lev),
          str(tr[-3:]))
    L, tr = off_travel(20.0, 20.0, 120.0 * k, -120.0 * k, 2)
    check('NP11 ... from the air: the slide off the stage\'s end is its ledge (70, 0), mode 7, as before',
          tr[-1][1] == 7.0 and (L.shared(1, 4), L.shared(1, 6)) == (70.0, 0.0), str((tr[-1], L.shared(1, 4))))
    L, tr = off_travel(-86.0, -11.0, 60.0, 0.0, 0)
    check('NP11 Stand off from the ground into a wall: ended there (mode 6; no ledge)', tr[-1][1] == 6.0,
          str(tr[-1]))


def main():
    a = sys.argv[1:]
    base, vl = None, None
    if '--vl' in a:
        i = a.index('--vl')
        vl, a = a[i + 1], a[:i] + a[i + 2:]
    load_vl(vl)
    acmd_game = None
    if '--acmd' in a:
        i = a.index('--acmd')
        acmd_game, a = a[i + 1], a[:i] + a[i + 2:]
    upb_trace = None
    if '--upb-trace' in a:
        i = a.index('--upb-trace')
        upb_trace, a = a[i + 1], a[:i] + a[i + 2:]
    if '--base' in a:
        i = a.index('--base')
        base, a = a[i + 1:i + 5], a[:i]
    if len(a) < 2:
        raise SystemExit(__doc__)
    yc = a[2] if len(a) > 2 else os.path.join(ROOT, 'fighters', 'yuya', 'yuya.c')
    tc = a[3] if len(a) > 3 else os.path.join(ROOT, 'fighters', 'yuya', 'weapons', 'tico.c')
    yuya_checks(a[0], yc)
    air_checks(a[0], yc)
    luma_checks(a[1], tc)
    t = open(tc).read()
    check('VC Highway Star (tico.c) plays no voice: no vc row 0x4A5 id (Luma\'s Chico_Sad KO cry out, README "ASBR voices")',
          not re.search(r'0x4a5[0-9a-f]{4}\b', t, re.I), str(re.findall(r'0x4a5[0-9a-f]{4}', t, re.I)))
    motion_checks(a[0], yc)
    pair_checks(a[1], tc)
    scale_checks(a[1], tc)
    special_checks(a[0], yc)
    hs_special_checks(a[1], tc)
    standoff_checks(a[0], yc)
    standoff_hs_checks(a[1], tc)
    reset_checks(a[0], yc, a[1], tc)
    reset2_checks(a[0], yc, a[1], tc)
    hitlog_checks(a[1], tc)
    twinkle_checks(a[1], tc)
    cut_checks(a[1], tc)
    sidegrav_checks(a[1], tc)
    bone_mark_checks(yc, tc)
    nhit_checks(a[1], tc)
    if 'float yy_vl(' in open(tc).read():
        vl_checks(a[0], yc, a[1], tc, vl, base)
    else:
        print('--   X skipped: this tico.c has no yy_vl (a build from before the vl params)')
    chain_checks(a[0], yc, a[1], tc)
    if 'yy_ac_pick' in open(yc).read():
        autocombo_checks(a[0], yc, a[1], tc)
    single_jab_checks(a[0], yc)
    if acmd_game:
        single_jab_acmd(acmd_game)
    if 'yy_gb_step' in open(tc).read():
        glide_checks(a[1], tc)
        followup_checks(a[0], yc, a[1], tc)
    if 'yy_hc_carry' in open(tc).read():
        upb_link_checks(a[1], tc, (base[1], base[3]) if base else None, upb_trace)
    if 'yy_lk_frame' in open(tc).read():
        standon_tuning_checks(a[1], tc)
    if 'yy_restart_due' in open(tc).read():
        p1219_checks(a[0], yc, a[1], tc)
    if base:
        standon_same_checks(a[0], yc, base[0], base[2], a[1], tc, base[1], base[3])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
