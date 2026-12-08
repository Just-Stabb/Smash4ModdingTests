#!/usr/bin/env python3
"""Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset: the victim side of Hit_Check (docs/acmd-extra-commands.md "Got_Hit_Check").
Was this fighter / article (or another: a Target) hit, how (its body, through armour, its shield, a counter shape, while
invincible, while intangible, grabbed), by what (a fighter's own hitbox, a projectile, a reflected projectile, anything
else) and by whom (a player slot). Built on GigaMac v27's executable (7ff4603c: v24's d23e83f5 + Lucario's 87ba777c +
tools/gigamac_uspec_cave.py), tools/gigamac_exe_build.py step 12c.

  python3 tools/got_hit_cave.py --rpx IN.rpx [--out ARGS.txt]          (prints nothing on an exe that has it)
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/got_hit_cave.py --rpx IN.rpx)
  python3 tools/got_hit_cave.py --labels tools/Sm4shCommand/param_labels.json     (Sm4shCommand's entries)
  python3 tools/got_hit_cave_test.py OUT.rpx IN.rpx                               (unicorn, the game's code)

What is recorded (Kinds bits), where (static reading of the vanilla exe, v288; tested in unicorn with the game's code
around every hook, not yet in game):
  1 HURT        a hit reached the body: DamageModule vt +0x94 (0x02C22EF0, shared by every class: fighters' vtable
                0x1012B6C8), the armour check 0x02C24C88 and the owner's reaction decision (vt +0x14C, 0x02E76BB4 for
                fighters). Hook DMG_HOOK 0x02C22F48 (`lwz r0, 0x14(r1)`, right after that decision): r30 the
                DamageModule (+4 its accessor: the victim), r31 the hit info (+0x2C the attacker's object id), r3 the
                decision. Every hit the dispatcher 0x02C25100 sends there: one with no knockback and hit info +0xC <= 0
                (0x02C24DF4's pre-check) never gets here.
  2 FLINCH      ... and it reacted (the decision 0: knockback / hitstun / a flinch).
  4 ARMOR       ... and it did not react (the decision non-zero: super armour / heavy armour / the armour MSC sets, or
                the owner's own no-reaction): the damage is still taken.
  8 SHIELD      its guard bubble was hit: the shield-hit event 0x10's fighter handler 0x02E35794 (r29 the fighter F:
                [F +0x28] its accessor, checked by [acc +0x20] == [F +0x7494] the StatusModule; r30 the message: +0x10 the
                collision record, +0x18 the attacker's id). Hook SHD_HOOK 0x02E35804 (`lwz r0, 8(r29)`, after
                specializer slot 42; the `lis r25` before it is relocated). SHIELD when its status is 0x1B - 0x1E (GuardOn, Guard, GuardOff, GuardDamage).
                Fighters only (the event is the fighter's).
  16 INVINCIBLE a hitbox connected while the part was invincible (nothing taken): the hurt-record pass 0x02C43348's
                handler 2 0x02C4235C computes r27 = 1 exactly when the attacker's AttackModule vt +0xA4(id, part) is 0
                and HitModule vt +0x104(part) is 1 (the invincible state), the case handler 1 0x02C42060 returns early
                without the damage event. Hook INV_HOOK 0x02C423CC (`mulli r11, r31, 0x174`): r28 the HitModule (+4 the
                accessor), r30 the record (+0x18 the attacker's id). Any object with a HitModule.
  32 INTANGIBLE a hitbox overlapped the part while it was intangible (the game records nothing: an attack node's w1
                state field (bits 8-11) is 3 = normal + invincible (7 with HitAllStates), a hurt node's w0 field 1 << its
                state (0x02C443E8: 1 normal, 2 invincible, 4 intangible), so the pair pass 0x02C0F6F0's mask test
                0x02D42C44 fails). Hook PASS_HOOK 0x02C0F8FC (the `beq 0x02C0FBD0` after the mask test's `cmpwi r3, 0`;
                through PASS_TRAMP, out of the cave's reach): no meeting, an attack container (+0x14 0) against a hurt
                container (+0x14 1), its node (r21) intangible (w0 field 4): the mask test again with a copy of the
                node marked normal (through the call the exe makes at 0x02C0F8EC: gigamac_nspec_cave.py's `pair`, so its
                rules hold), then the game's shape tests 0x02D42CEC / 0x02D430D8 on the real nodes; both pass: recorded
                for the hurt container's HitModule (container - 8; +4 the accessor), the attacker the attack container's
                +0x18. The team / hit-log / facing tests before it are the game's. Every frame of the overlap (the game
                keeps no log of it). HitAllStates attacks (w1 7) meet intangible parts by the masks: the game's own rules
                then (the record pass skips them when vt +0xAC says so), not INTANGIBLE.
  64 GRABBED    it went into a capture status (its StatusModule's change, STATUS_AT 0x02E88D00 `stw r28, 0x48(r30)`,
                var_reset_cave.py's vr_chg chained): CapturePull 0x3F (a grab) or a command grab's first status (the
                community sheet reference/msc-note-sheet/Actions_Fighters.csv: 0xB8, 0xBA - 0xBF, 0xDF, 0xE9, 0xEC,
                0xEE, 0xF6, 0xF7, 0x100, 0x114, 0x124), from a status that is not one of those or their follow-ups
                (0x40 - 0x44, 0xC0, 0xC1, 0xE2 - 0xE5, 0xED, 0xEF). The grabber is not read: slot 0, source FIGHTER.
  128 COUNTER   a shield shape was hit outside the guard statuses: a counter's shape (ShieldModule group 1: Marth, Ike,
                Lucina, Roy, Shulk, Peach, Palutena, Corrin, Greninja, Little Mac ...), Link's / Toon Link's Hylian
                shield, Ultra Instinct's counter. Same hook as SHIELD.
Kinds 0 = 0xCF: every real hit (1, 2, 4, 8, 64, 128), not INVINCIBLE / INTANGIBLE (asked for by their bits).

Source (bits 8-11, the attacker's object id's category id >> 28 and its objects): 256 FIGHTER (category 0: a fighter's
own hitbox; grabs), 512 PROJECTILE (category 1: a weapon article), 1024 REFLECTED (a weapon whose reflect module,
accessor +0x7C with vtable 0x1010B00C, counts a reflect at +0x1C: docs/native-notes.md "Reflection"), 2048 OTHER (items
4, stage / enemies 2, none 0x50000000). Who: the player slot (1 - 8, the fighter table [[0x1035184C]] entries of 0x76B0,
+0 the id, +0x1E >= 4 live) of the fighter, or of the owner chain for anything else (supamario_ui_cave.py's: the owner
module [acc +0x6C] +0x34, the current owner, a reflector after a reflect; else LinkModule [acc +0x68] link 0; at most 4
steps; objects by handle 0x02BF2108 / 0x02BEF50C, [handle] +0xC its accessor); 0 = none found (a stage hazard, a gone
owner, a grab).

Per object (TABLE: N entries of ENTRY bytes, keyed by the module accessor; a hit makes one, the oldest replaced when
full): +4 SINCE[4 sources][9 slots] and +0x28 FRESH[4][9] bytes of Kinds bits, +0x4C / +0x4D the newest attacker's slot
(since / fresh), +0x50 the hits recorded.
- FRESH: emptied at the object's motion step after its ACMD (FRAME_HOOK 0x02C5F430, acmd_ext_cave.py's apc_fhook
  chained; it does not run in hitlag): When 1 is true from the first time the script runs after the game registered the
  hit (after the hitlag: the damage is taken in the victim's update; a hitlag-running thread (Thread Flags 1) sees it
  every hitlag frame) for that one run.
- SINCE: a fighter's status change (STATUS_AT, a different kind) sets it to FRESH (the hits of the frame the status
  started in stay: a damage status sees the hit that put it there); Got_Hit_Reset empties it. An article's only by the
  reset and by its set-up.
- The object's set-up (WM_RESET 0x02BF5864, through WMR_TRAMP: var_reset_cave.py's vr_wmreset chained) frees its entry.

Commands (CRC = zlib.crc32 of the name; indices INDEX.., through the command tables' fallbacks chained as
line_test_cave.py's / gigamac_uspec_cave.py's):
- Got_Hit_Check(Target, When, Kinds, From) (5 words), a condition (state +0xC: 1 True / 0 Else).
- Got_Hit_Get(Target, When, Variable, AttackerVariable) (5 words): Variable = the Kinds bits seen | the sources'
  bits (one per source with any); AttackerVariable (0: not stored) = the newest attacker's slot (0 none).
- Got_Hit_Reset(Target) (2 words).
Target: acmd_ext's (0 this object, 1 nearest, 2 last hit, 3-10 slots 1-8, 11 last attacker, 12 this attack's hit:
nc_target) + 13 the owner (a fighter: itself; an article: its owner chain's fighter). From: 0 anyone, 1-13 that target's
player slot (an article: its owner's), 14 no fighter (slot 0: items without a fighter owner, stage hazards, grabs).

Space: tools/exe_layout.py region 'got_hit' (0x04C1C000 - 0x04C1F000; the text grows to it): 'GHT1', the code, TABLE at
the end; PASS_TRAMP 0x037EE510 / WMR_TRAMP 0x037EE514 (zero in v27: the Havok cave's zero run 0x037EE4DC - 0x037EE51C).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppcasm import Asm  # noqa: E402
import exe_layout as XL  # noqa: E402
import line_test_cave as LT  # noqa: E402

CAVE, LIMIT = XL.span('got_hit')
MAGIC = 0x47485431               # 'GHT1'
CODE_AT = CAVE + 0x10
N, ENTRY = 48, 0x60
TABLE_AT = LIMIT - N * ENTRY
SINCE, FRESH, LAST_S, LAST_F, COUNT = 0x04, 0x28, 0x4C, 0x4D, 0x50
INDEX = 3000                     # (gigamac_uspec 2900 - 2901, KB 2800 - 2802)
NAMES = ['Got_Hit_Check', 'Got_Hit_Get', 'Got_Hit_Reset']
SIZES = {'Got_Hit_Check': 5, 'Got_Hit_Get': 5, 'Got_Hit_Reset': 2}
HANDLERS = {'Got_Hit_Check': 'h_ghc', 'Got_Hit_Get': 'h_ghg', 'Got_Hit_Reset': 'h_ghr'}

HURT, FLINCH, ARMOR, SHIELD, INVINCIBLE, INTANGIBLE, GRABBED, COUNTER = 1, 2, 4, 8, 16, 32, 64, 128
KINDS = [('HURT', HURT), ('FLINCH', FLINCH), ('ARMOR', ARMOR), ('SHIELD', SHIELD), ('INVINCIBLE', INVINCIBLE),
         ('INTANGIBLE', INTANGIBLE), ('GRABBED', GRABBED), ('COUNTER', COUNTER)]
DEFAULT_KINDS = HURT | FLINCH | ARMOR | SHIELD | GRABBED | COUNTER          # 0xCF
SRC_FIGHTER, SRC_PROJECTILE, SRC_REFLECTED, SRC_OTHER = 0, 1, 2, 3          # bits 256 << n
GRAB_ID = 0x0FFFFFFF             # a grab's attacker: category 0 (FIGHTER), never a real id (slot 0)

DMG_HOOK, DMG_BACK = 0x02C22F48, 0x02C22F4C
INV_HOOK, INV_BACK = 0x02C423CC, 0x02C423D0
SHD_HOOK, SHD_BACK = 0x02E35804, 0x02E35808
PASS_HOOK, PASS_MEET, PASS_SKIP = 0x02C0F8FC, 0x02C0F900, 0x02C0FBD0
PASS_TRAMP, WMR_TRAMP = 0x037EE510, 0x037EE514
PAIR_HOOK = 0x02C0F8EC           # mr r3, r26 / mr r4, r21 / bl 0x02D42C44 / cmpwi r3, 0 (gigamac_nspec: lis / ori / mtctr / bctrl)
PAIR_VANILLA = (0x7F43D378, 0x7EA4AB78, 0x48133351, 0x2C030000)
STATUS_AT = 0x02E88D00           # stw r28, 0x48(r30) (var_reset_cave.py: b vr_chg)
FRAME_HOOK = 0x02C5F430          # li r0, 1 (acmd_ext_cave.py: b apc_fhook)
WM_RESET = 0x02BF5864            # lwz r3, 0x28(r31) (var_reset_cave.py: b vr_wmreset)
ORIGINAL = {DMG_HOOK: 0x80010014, INV_HOOK: 0x1D7F0174, SHD_HOOK: 0x801D0008,
            PASS_HOOK: 0x41820000 | (PASS_SKIP - PASS_HOOK)}
CHAINED = {STATUS_AT: 0x939E0048, FRAME_HOOK: 0x38000001, WM_RESET: 0x807F0028}   # the game's words (a cave's b now)
MASKS, SHAPE1, SHAPE2 = 0x02D42C44, 0x02D42CEC, 0x02D430D8
HANDLE, GONE, MGR = 0x02BF2108, 0x02BEF50C, 0x102F6C30
FIGHTERS, FIGHTER_ENTRY = 0x1035184C, 0x76B0
REFLECT_VT = 0x1010B00C
F_ACC, F_STATUS = 0x28, 0x7494   # the fighter object (event 0x10's r29): its accessor, its StatusModule
GUARD_LO, GUARD_HI = 0x1B, 0x1E
CAPTURE_IN = [0x3F, 0xB8, 0xBA, 0xBB, 0xBC, 0xBD, 0xBE, 0xBF, 0xDF, 0xE9, 0xEC, 0xEE, 0xF6, 0xF7, 0x100, 0x114, 0x124]
CAPTURE_ALL = CAPTURE_IN + [0x40, 0x41, 0x42, 0x43, 0x44, 0xC0, 0xC1, 0xE2, 0xE3, 0xE4, 0xE5, 0xED, 0xEF]
STATUS_BITS = 0x140
OWNER_DEPTH = 4
DBG = ['records', 'body hits', 'invincible', 'shield / counter', 'intangible', 'grabbed', 'next']   # gh_dbg words


def crc(name):
    return LT.crc(name)


_TARGET = ('Whose hits: 0 this object (fighter or article), 1 the nearest opponent, 2 the last fighter this one hit, 3-10 '
           'player slots 1-8, 11 the last fighter that hit this one, 12 the fighter this attack hit (Hit_Check\'s: its '
           'newest hit while the attack is out), 13 the owner (an article\'s fighter; a fighter: itself). 1, 2, 11 and 12 '
           'are found from a fighter\'s own script.')
_WHEN = ('0: since this fighter\'s status (move) started, counting the hits of the frame it started in (an article: '
         'since it was made), or since the last Got_Hit_Reset. 1: this frame only: the hits the game registered since '
         'the script last ran (true for the first run after the hit\'s hitlag; a thread with Flags 1 sees it through the '
         'hitlag).')
_KINDS = ('How it was hit (bits, add them): 1 its body took a hit (damage, armoured or not), 2 ... and reacted (knockback / '
          'hitstun / flinch), 4 ... through armour (no reaction, damage taken), 8 its shield (guard bubble), 16 an attack '
          'connected while it was invincible (nothing taken), 32 a hitbox overlapped it while it was intangible (every frame '
          'of the overlap), 64 grabbed (a grab or a command grab), 128 a counter / shield shape outside the guard (Marth\'s '
          'counter, Link\'s shield). 0 = every real hit (207: 1 2 4 8 64 128; 16 and 32 only when asked). From whom '
          '(add, 0 = all): 256 a fighter\'s own hitbox (and grabs), 512 a projectile, 1024 a reflected projectile, 2048 '
          'anything else (items, stage hazards, enemies). E.g. 1 + 512 = 513: its body hit by a projectile.')
_FROM = ('Who hit it: 0 anyone; 1-13 a Target (as above): that fighter\'s player slot (a projectile, an item or an article '
         'counts as its owner\'s; a reflected one as the reflector\'s); 3-10 player slots 1-8; 14 no fighter (a stage hazard, '
         'an ownerless item, a grab). A Target that is nobody: False.')
NEW_CMDS = [
    ('Got_Hit_Check', [
        ('Target', 0, _TARGET),
        ('When', 0, _WHEN),
        ('Kinds', 0, _KINDS),
        ('From', 0, _FROM)],
     'Checks whether this fighter / article (or another: Target) was hit, how (body, armour, shield, counter, while '
     'invincible / intangible, grabbed), by what (a fighter, a projectile, a reflected one) and by whom; True / Else after it '
     'run on the result. The victim side of Hit_Check. New command: needs the patched cross_f.rpx (tools/got_hit_cave.py).'),
    ('Got_Hit_Get', [
        ('Target', 0, _TARGET),
        ('When', 0, _WHEN),
        ('Variable', 3, 'Float variable that gets the Kinds bits seen (1 body, 2 reacted, 4 armour, 8 shield, 16 '
                        'invincible, 32 intangible, 64 grabbed, 128 counter) + one source bit per source seen (256 fighter, '
                        '512 projectile, 1024 reflected, 2048 other); 0 = not hit.'),
        ('AttackerVariable', 3, 'Float variable that gets the newest attacker\'s player slot (1-8; 0 = none / not a '
                                'fighter\'s). 0x0 (no variable) = don\'t store it.')],
     'Stores how this fighter / article (or another) was hit (the Kinds and source bits) and the player slot of the newest '
     'attacker in variables. New command: needs the patched cross_f.rpx (tools/got_hit_cave.py).'),
    ('Got_Hit_Reset', [
        ('Target', 0, _TARGET)],
     'Forgets the hits Got_Hit_Check / Got_Hit_Get When 0 see (this frame\'s are kept for When 1). New command: needs the '
     'patched cross_f.rpx (tools/got_hit_cave.py).'),
]


def _acmd():
    """acmd_ext's labels (nc_target, nc_slot, nc_set, i2f) and its built words, to check the executable's copy"""
    import hitbox_kb_cave as KB
    labels, built, _C = KB._acmd()
    return labels, built


def far(addr, reg='r12', link=False):
    return '        lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        mtctr %s\n        %s\n' % (
        reg, addr >> 16, reg, reg, addr & 0xFFFF, reg, 'bctrl' if link else 'bctr')


def chk(reg, fail, tmp='r0'):
    """branch to fail unless reg is a word-aligned pointer in 0x10000000-0x8FFFFFFF"""
    return """
        addis %(t)s, %(r)s, -0x1000
        rlwinm. %(t)s, %(t)s, 0, 0, 0
        bne %(f)s
        andi. %(t)s, %(r)s, 3
        bne %(f)s
""" % dict(t=tmp, r=reg, f=fail)


def bitmap(kinds):
    b = bytearray(STATUS_BITS // 8)
    for k in kinds:
        b[k >> 3] |= 0x80 >> (k & 7)
    return ''.join('        .word 0x%08X\n' % int.from_bytes(b[i:i + 4], 'big') for i in range(0, len(b), 4))


def find(orig):
    s = LT.find(orig)
    for k in ('lk_none', 's1', 's2', 'f'):
        if s[k + '_word'] >> 26 == 18:
            assert not CAVE <= LT.bdecode(s[k], s[k + '_word']) < LIMIT, 'already patched (%s)' % k
    for a, w in sorted(ORIGINAL.items()):
        assert orig(a) == w, '0x%08X: 0x%08X, not the game\'s 0x%08X (already patched?)' % (a, orig(a), w)
    for a, w in sorted(CHAINED.items()):
        got = orig(a)
        assert got >> 26 == 18, '0x%08X: 0x%08X, not a cave\'s b (the chain this cave needs: acmd_ext / var_reset)' % (a, got)
        dst = LT.bdecode(a, got)
        assert not CAVE <= dst < LIMIT and dst not in (PASS_TRAMP, WMR_TRAMP), '0x%08X already ours' % a
        s['next_%08X' % a] = dst
    for t in (PASS_TRAMP, WMR_TRAMP):
        assert orig(t) == 0, 'trampoline 0x%08X not free (0x%08X)' % (t, orig(t))
    w = [orig(PAIR_HOOK + 4 * i) for i in range(4)]
    if w[0] >> 16 == 0x3D80 and w[1] >> 16 == 0x618C and w[2:] == [0x7D8903A6, 0x4E800421]:
        s['pair_fn'] = ((w[0] & 0xFFFF) << 16) | (w[1] & 0xFFFF)       # gigamac_nspec_cave.py's pair (r3, cr0)
    else:
        assert tuple(w) == PAIR_VANILLA, 'the pair pass\'s mask call at 0x%08X: unknown words' % PAIR_HOOK
        s['pair_fn'] = None
    labels, built = _acmd()
    for name in ('nc_target', 'nc_slot', 'nc_set', 'i2f'):
        at = labels[name]
        bad = [hex(at + 4 * i) for i in range(4) if built.get(at + 4 * i) is not None and orig(at + 4 * i) != built[at + 4 * i]]
        assert not bad, 'acmd_ext\'s %s differs in this executable at %s' % (name, bad)
        s[name] = at
    for x in range(CAVE, LIMIT, 4):
        try:
            v = orig(x)
        except KeyError:
            continue
        assert v == 0, 'cave word 0x%08X not free (0x%08X)' % (x, v)
    return s


def src(s, hands):
    D = dict(base=INDEX, n=len(NAMES), N=N, ent=ENTRY, since=SINCE, fresh=FRESH, lasts=LAST_S, lastf=LAST_F,
             count=COUNT, hurt=HURT, flinch=FLINCH, armor=ARMOR, shield=SHIELD, inv=INVINCIBLE, intan=INTANGIBLE,
             grab=GRABBED, counter=COUNTER, kdef=DEFAULT_KINDS, dmg_back=DMG_BACK, inv_back=INV_BACK,
             shd_back=SHD_BACK, masks=MASKS, shape1=SHAPE1, shape2=SHAPE2, fh=FIGHTERS >> 16, fl=FIGHTERS & 0xFFFF,
             fe=FIGHTER_ENTRY, mgrh=MGR >> 16, mgrl=MGR & 0xFFFF, hf=HURT | FLINCH, ha=HURT | ARMOR, ent4=ENTRY - 4, reflh=REFLECT_VT >> 16, refll=REFLECT_VT & 0xFFFF,
             facc=F_ACC, fst=F_STATUS, glo=GUARD_LO, ghi=GUARD_HI, sbits=STATUS_BITS, depth=OWNER_DEPTH,
             gidh=GRAB_ID >> 16, gidl=GRAB_ID & 0xFFFF, next_off=4 * DBG.index('next'),
             chg_next=s['next_%08X' % STATUS_AT], frame_next=s['next_%08X' % FRAME_HOOK],
             wmr_next=s['next_%08X' % WM_RESET], nc_target=s['nc_target'], nc_slot=s['nc_slot'],
             nc_set=s['nc_set'], i2f=s['i2f'])
    out = '# --- the command tables\' fallbacks ' + '-' * 60 + '\ngh_lookup:\n'
    for k, name in enumerate(NAMES):
        c = crc(name)
        out += """        lis r12, 0x%04X
        ori r12, r12, 0x%04X
        cmplw r3, r12
        bne ghl_%d
        li r3, %d
        blr
ghl_%d:
""" % (c >> 16, c & 0xFFFF, k, INDEX + k, k)

    def replay(at, word, back, label, reg):
        if word >> 26 == 18:
            return LT.replay(at, word, back, label)
        return '%s:\n        .word 0x%08X\n' % (label, word) + far(back, reg)
    out += LT.replay(s['lk_none'], s['lk_none_word'], s['lk_none'] + 4, 'ghl_none') + """
gh_size1:                               # r3 index -> r0 its size (r12 free)
        addi r12, r3, -%(base)d
        cmplwi r12, %(n)d
        bge ghs1_orig
        slwi r12, r12, 2
        addis r12, r12, gh_sizes@ha
        lwz r0, gh_sizes@l(r12)
""" + far(s['s1_back'], 'r12') + replay(s['s1'], s['s1_word'], s['s1_back'], 'ghs1_orig', 'r12') + """
gh_size2:                               # r3 index -> r12 its size (r0 free, r11 live)
        addi r0, r3, -%(base)d
        cmplwi r0, %(n)d
        bge ghs2_orig
        slwi r12, r0, 2
        addis r12, r12, gh_sizes@ha
        lwz r12, gh_sizes@l(r12)
""" + far(s['s2_back'], 'r0') + replay(s['s2'], s['s2_word'], s['s2_back'], 'ghs2_orig', 'r0') + """
gh_fetch:                               # r7 index -> r0 its handler (r6 free, r12 live)
        addi r6, r7, -%(base)d
        cmplwi r6, %(n)d
        bge ghf_orig
        slwi r6, r6, 2
        addis r6, r6, gh_hands@ha
        lwz r0, gh_hands@l(r6)
""" + far(s['f_back'], 'r6') + ("""
ghf_orig:
        b 0x%08X
""" % LT.bdecode(s['f'], s['f_word']) if s['f_word'] >> 26 == 18 else """
ghf_orig:
        slwi r6, r7, 2
        lwzx r0, r6, r29
""" + far(s['f_back'], 'r6'))

    # ---- the table
    out += """
# --- gh_find(r3 accessor, r4 make) -> r3 its entry or 0 (make: a free one, else the oldest, emptied). Leaf: r0 r3
#     r10 r11 r12 -------------------------------------------------------------------------------------------------
gh_find:""" + chk('r3', 'gf_none') + """        lis r12, gh_tab@ha
        addi r12, r12, gh_tab@l
        li r11, %(N)d
        li r10, 0
gf_loop:
        lwz r0, 0(r12)
        cmplw r0, r3
        beq gf_have
        cmpwi r10, 0
        bne gf_next
        cmpwi r0, 0
        bne gf_next
        mr r10, r12
gf_next:
        addi r12, r12, %(ent)d
        addi r11, r11, -1
        cmpwi r11, 0
        bne gf_loop
        cmpwi r4, 0
        beq gf_none
        cmpwi r10, 0
        bne gf_new
        lis r12, gh_dbg@ha
        addi r12, r12, gh_dbg@l
        lwz r11, %(next_off)d(r12)
        mulli r10, r11, %(ent)d
        addi r11, r11, 1
        cmplwi r11, %(N)d
        blt gf_wrap
        li r11, 0
gf_wrap:
        stw r11, %(next_off)d(r12)
        lis r12, gh_tab@ha
        addi r12, r12, gh_tab@l
        add r10, r10, r12
gf_new:
        li r0, 0
        li r11, %(ent4)d
gf_zero:
        stwx r0, r10, r11
        addi r11, r11, -4
        cmpwi r11, 0
        bgt gf_zero
        stw r3, 0(r10)
        mr r3, r10
        blr
gf_have:
        mr r3, r12
        blr
gf_none:
        li r3, 0
        blr

# --- gh_clr9(r3 a word-aligned address): 9 words (36 bytes: one SINCE / FRESH block) zeroed. Leaf: r0 r11 ---------
gh_clr9:
        li r0, 0
        li r11, 32
gc9_loop:
        stwx r0, r3, r11
        addi r11, r11, -4
        cmpwi r11, 0
        bge gc9_loop
        blr

# --- gh_idok(r3 object id) -> r3 1 an object id (not -1 / 0x50000000 none, category 0 - 2 or 4), else 0. Leaf: r0 ----
gh_idok:
        cmpwi r3, -1
        beq gio_no
        lis r0, 0x5000
        cmpw r3, r0
        beq gio_no
        rlwinm r0, r3, 4, 28, 31
        cmplwi r0, 3
        beq gio_no
        cmplwi r0, 4
        bgt gio_no
        li r3, 1
        blr
gio_no: li r3, 0
        blr

# --- gh_fslot(r3 a fighter's object id) -> r3 its player slot 1-8 (fighter table entry + 1, live), 0. Leaf: r0 r10-r12
gh_fslot:
        mr r11, r3
        lis r12, 0x%(fh)04X
        lwz r12, 0x%(fl)04X(r12)""" + chk('r12', 'gfs_none') + """        lwz r12, 0(r12)""" + chk('r12', 'gfs_none') + """        lwz r10, 8(r12)                 # count
        lwz r12, 0(r12)                 # entries""" + chk('r12', 'gfs_none') + """        li r3, 0
gfs_loop:
        cmplw r3, r10
        bge gfs_none
        cmplwi r3, 8
        bge gfs_none
        lbz r0, 0x1E(r12)               # live
        cmplwi r0, 4
        blt gfs_next
        lwz r0, 0(r12)
        cmplw r0, r11
        bne gfs_next
        addi r3, r3, 1
        blr
gfs_next:
        addi r3, r3, 1
        addi r12, r12, %(fe)d
        b gfs_loop
gfs_none:
        li r3, 0
        blr

# --- gh_slotacc(r3 slot 1-8) -> r3 that fighter's accessor (live) or 0. Leaf: r0 r10-r12 ---------------------------
gh_slotacc:
        addi r11, r3, -1
        cmplwi r11, 8
        bge gsa_none
        lis r12, 0x%(fh)04X
        lwz r12, 0x%(fl)04X(r12)""" + chk('r12', 'gsa_none') + """        lwz r12, 0(r12)""" + chk('r12', 'gsa_none') + """        lwz r10, 8(r12)
        cmplw r11, r10
        bge gsa_none
        lwz r12, 0(r12)""" + chk('r12', 'gsa_none') + """        mulli r11, r11, %(fe)d
        add r12, r12, r11
        lbz r0, 0x1E(r12)
        cmplwi r0, 4
        blt gsa_none
        lwz r3, 0xC(r12)""" + chk('r3', 'gsa_none') + """        blr
gsa_none:
        li r3, 0
        blr

# --- gh_idacc(r3 object id) -> r3 its module accessor (the object there: handle 0x02BF2108, not gone 0x02BEF50C,
#     [handle] +0xC), or 0 ---------------------------------------------------------------------------------------------
gh_idacc:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        bl gh_idok
        cmpwi r3, 0
        beq gia_none
        lis r3, 0x%(mgrh)04X
        lwz r3, 0x%(mgrl)04X(r3)""" + chk('r3', 'gia_none') + """        addi r4, r1, 0x10
        mr r5, r31
        li r6, 0
""" + far(HANDLE, link=True) + """        addi r3, r1, 0x10
""" + far(GONE, link=True) + """        cmpwi r3, 0
        bne gia_none
        lwz r3, 0x10(r1)""" + chk('r3', 'gia_none') + """        lwz r3, 0xC(r3)""" + chk('r3', 'gia_none') + """        b gia_out
gia_none:
        li r3, 0
gia_out:
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- gh_ownslot(r3 an object's accessor, r4 its id) -> r3 the player slot of its owner chain's fighter, 0: each step
#     the owner module's [acc +0x6C] +0x34 (the current owner: the reflector after a reflect), else LinkModule [acc
#     +0x68] link 0 (vt +0x5C(0) has it, vt +0x6C(0, 1) its id); a fighter ends it; at most %(depth)d steps --------
gh_ownslot:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r28, 0x20(r1)
        mr r31, r3
        mr r30, r4
        li r29, %(depth)d
gos_step:""" + chk('r31', 'gos_none') + """        lwz r11, 0x6C(r31)""" + chk('r11', 'gos_link') + """        lwz r28, 0x34(r11)
        mr r3, r28
        bl gh_idok
        cmpwi r3, 0
        beq gos_link
        cmpw r28, r30
        bne gos_next
gos_link:
        lwz r3, 0x68(r31)""" + chk('r3', 'gos_none') + """        lwz r12, 0(r3)""" + chk('r12', 'gos_none') + """        lwz r12, 0x5C(r12)
        mtctr r12
        li r4, 0
        bctrl
        cmpwi r3, 0
        beq gos_none
        lwz r3, 0x68(r31)
        lwz r12, 0(r3)
        lwz r12, 0x6C(r12)
        mtctr r12
        li r4, 0
        li r5, 1
        bctrl
        mr r28, r3
        bl gh_idok
        cmpwi r3, 0
        beq gos_none
gos_next:
        cmpw r28, r30                   # itself again: a loop
        beq gos_none
        rlwinm. r0, r28, 4, 28, 31
        bne gos_obj
        mr r3, r28                      # a fighter
        bl gh_fslot
        b gos_out
gos_obj:
        addi r29, r29, -1
        cmpwi r29, 0
        beq gos_none
        mr r30, r28
        mr r3, r28
        bl gh_idacc
        mr r31, r3
        b gos_step
gos_none:
        li r3, 0
gos_out:
        lmw r28, 0x20(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- gh_src(r3 the attacker's object id) -> r3 its byte in a SINCE / FRESH block (source x 9 + slot), r4 its slot ----
gh_src:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stmw r29, 0x14(r1)
        mr r31, r3
        li r30, 3                       # OTHER
        li r29, 0                       # no fighter
        bl gh_idok
        cmpwi r3, 0
        beq gs_done
        rlwinm. r0, r31, 4, 28, 31
        bne gs_obj
        li r30, 0                       # FIGHTER: its slot
        mr r3, r31
        bl gh_fslot
        mr r29, r3
        b gs_done
gs_obj:
        cmpwi r0, 1
        bne gs_acc
        li r30, 1                       # PROJECTILE (a weapon)
gs_acc:
        mr r3, r31
        bl gh_idacc
        mr. r29, r3
        beq gs_done
        cmpwi r30, 1
        bne gs_own
        lwz r11, 0x7C(r29)              # its reflect module: a reflect counted (+0x1C) -> REFLECTED""" + chk('r11', 'gs_own') + """        lwz r12, 0(r11)
        lis r0, 0x%(reflh)04X
        ori r0, r0, 0x%(refll)04X
        cmplw r12, r0
        bne gs_own
        lwz r12, 0x1C(r11)
        cmpwi r12, 0
        beq gs_own
        li r30, 2
gs_own:
        mr r3, r29
        mr r4, r31
        bl gh_ownslot
        mr r29, r3
gs_done:
        mulli r3, r30, 9
        add r3, r3, r29
        mr r4, r29
        lmw r29, 0x14(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- gh_rec(r3 the victim's accessor, r4 Kinds bits, r5 the attacker's object id): into its SINCE and FRESH -------
gh_rec:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stmw r29, 0x14(r1)
        mr r31, r4
        mr r30, r5
        li r4, 1
        bl gh_find
        mr. r29, r3
        beq gr_out
        mr r3, r30
        bl gh_src
        stb r4, %(lasts)d(r29)
        stb r4, %(lastf)d(r29)
        add r12, r29, r3
        lbz r0, %(since)d(r12)
        or r0, r0, r31
        stb r0, %(since)d(r12)
        lbz r0, %(fresh)d(r12)
        or r0, r0, r31
        stb r0, %(fresh)d(r12)
        lwz r11, %(count)d(r29)
        addi r11, r11, 1
        stw r11, %(count)d(r29)
        li r3, 0
        bl gh_count
gr_out:
        lmw r29, 0x14(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- gh_count(r3 a gh_dbg word index): +1. Leaf: r11 r12 ----------------------------------------------------------
gh_count:
        slwi r12, r3, 2
        addis r12, r12, gh_dbg@ha
        addi r12, r12, gh_dbg@l
        lwz r11, 0(r12)
        addi r11, r11, 1
        stw r11, 0(r12)
        blr

# --- gh_bit(r3 a status kind, r4 a bitmap) -> r3 1 / 0. Leaf: r0 r11 r12 -------------------------------------------
gh_bit:
        cmplwi r3, %(sbits)d
        bge gb_no
        srwi r12, r3, 3
        lbzx r12, r4, r12
        andi. r0, r3, 7
        li r11, 0x80
        srw r11, r11, r0
        and. r3, r12, r11
        beqlr
        li r3, 1
        blr
gb_no:  li r3, 0
        blr
"""

    # ---- the hooks
    out += """
# --- DMG_HOOK 0x02C22F48 (DamageModule vt +0x94 after the owner's reaction decision; the replaced lwz r0, 0x14(r1)
#     last): r3 the decision (0 reacted), r30 the DamageModule (+4 the victim's accessor), r31 the hit info -----------
gh_dmg:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r3, 0x10(r1)
        li r4, %(hf)d
        cmpwi r3, 0
        beq gd_rec
        li r4, %(ha)d
gd_rec:
        lwz r3, 4(r30)
        lwz r5, 0x2C(r31)
        bl gh_rec
        li r3, 1
        bl gh_count
        lwz r3, 0x10(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        lwz r0, 0x14(r1)
        b 0x%(dmg_back)08X

# --- INV_HOOK 0x02C423CC (the hurt record's handler 2: r27 1 = the invincible case, r28 the HitModule, r30 the
#     record; the replaced mulli r11, r31, 0x174 last) ----------------------------------------------------------------
gh_inv:
        cmpwi r27, 1
        bne gi_out
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        lwz r3, 4(r28)
        li r4, %(inv)d
        lwz r5, 0x18(r30)
        bl gh_rec
        li r3, 2
        bl gh_count
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
gi_out:
        mulli r11, r31, 0x174
        b 0x%(inv_back)08X

# --- SHD_HOOK 0x02E35804 (the fighter's shield-hit event, after slot 42: r29 the fighter, r30 the message, r25 live;
#     the replaced lwz r0, 8(r29) last) ----------------------------------------------------------------------------------
gh_shd:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        lwz r3, %(facc)d(r29)""" + chk('r3', 'gsh_out') + """        lwz r6, %(fst)d(r29)""" + chk('r6', 'gsh_out') + """        lwz r0, 0x20(r3)
        cmplw r0, r6
        bne gsh_out
        lwz r5, 0x10(r30)""" + chk('r5', 'gsh_out') + """        lwz r5, 0x18(r5)
        lwz r6, 0x48(r6)
        li r4, %(shield)d
        cmplwi r6, %(glo)d
        blt gsh_ctr
        cmplwi r6, %(ghi)d
        ble gsh_rec
gsh_ctr:
        li r4, %(counter)d
gsh_rec:
        bl gh_rec
        li r3, 3
        bl gh_count
gsh_out:
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        lwz r0, 8(r29)
        b 0x%(shd_back)08X

# --- PASS_HOOK 0x02C0F8FC (via PASS_TRAMP; the pair pass after the mask test's cmpwi r3, 0: cr0) ------------------
gh_mfail:
        bne gp_meet
        lwz r3, 0x14(r30)               # an attack container
        cmpwi r3, 0
        bne gp_skip
        lwz r3, 0x14(r31)               # against a hurt container
        cmpwi r3, 1
        bne gp_skip
        lwz r3, 0(r21)                  # its node intangible (w0 bits 8-11: 4)
        rlwinm r3, r3, 24, 28, 31
        cmpwi r3, 4
        bne gp_skip
        bl gh_intan
gp_skip:
""" + far(PASS_SKIP) + """gp_meet:
""" + far(PASS_MEET) + """
# --- gh_intan (the pass's r26 attack node, r21 the intangible hurt node, r30 / r31 the containers): the masks with
#     the node marked normal, then the shapes: INTANGIBLE for the hurt container's object --------------------------
gh_intan:
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stw r21, 0x2C(r1)
        lwz r0, 0(r21)
        rlwinm r0, r0, 0, 24, 19        # the state field (bits 8-11) cleared
        ori r0, r0, 0x100               # normal
        stw r0, 0x10(r1)
        lwz r0, 4(r21)
        stw r0, 0x14(r1)
        addi r21, r1, 0x10
""" + (far(s['pair_fn'], link=True) if s['pair_fn'] else """        mr r3, r26
        mr r4, r21
        bl 0x%(masks)08X
""") + """        lwz r21, 0x2C(r1)
        cmpwi r3, 0
        beq gin_out
        mr r3, r26
        mr r4, r21
        bl 0x%(shape1)08X
        cmpwi r3, 0
        bne gin_hit
        mr r3, r26
        mr r4, r21
        bl 0x%(shape2)08X
        cmpwi r3, 0
        beq gin_out
gin_hit:
        lwz r3, -4(r31)                 # the HitModule (container - 8): +4 its accessor
        li r4, %(intan)d
        lwz r5, 0x18(r30)
        bl gh_rec
        li r3, 4
        bl gh_count
gin_out:
        lwz r21, 0x2C(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

# --- STATUS_AT 0x02E88D00 (a fighter's status change: r28 the new kind, r30 the StatusModule, the old kind at +0x48;
#     r0 r3-r12 LR free), then var_reset's vr_chg (it stores the kind) ------------------------------------------------
gh_chg:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        stw r29, 0x18(r1)
        lwz r3, 0x9C(r30)""" + chk('r3', 'gch_out') + """        lwz r3, 0x28(r3)""" + chk('r3', 'gch_out') + """        lwz r0, 0x20(r3)
        cmplw r0, r30
        bne gch_out
        lwz r29, 0x48(r30)              # the kind it leaves
        cmpw r29, r28
        beq gch_out
        mr r31, r3
        li r4, 0
        bl gh_find
        cmpwi r3, 0
        beq gch_grab
        li r11, 0                       # SINCE = FRESH
gch_copy:
        addi r12, r11, %(fresh)d
        lwzx r0, r3, r12
        addi r12, r11, %(since)d
        stwx r0, r3, r12
        addi r11, r11, 4
        cmpwi r11, 36
        blt gch_copy
        lbz r0, %(lastf)d(r3)
        stb r0, %(lasts)d(r3)
gch_grab:
        mr r3, r28
        lis r4, gh_capin@ha
        addi r4, r4, gh_capin@l
        bl gh_bit
        cmpwi r3, 0
        beq gch_out
        mr r3, r29
        lis r4, gh_capall@ha
        addi r4, r4, gh_capall@l
        bl gh_bit
        cmpwi r3, 0
        bne gch_out
        mr r3, r31
        li r4, %(grab)d
        lis r5, 0x%(gidh)04X
        ori r5, r5, 0x%(gidl)04X
        bl gh_rec
        li r3, 5
        bl gh_count
gch_out:
        lwz r29, 0x18(r1)
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        b 0x%(chg_next)08X

# --- FRAME_HOOK 0x02C5F430 (every object's motion step after its ACMD, not in hitlag; r31 the MotionModule: +4 the
#     accessor; volatile registers free): its FRESH emptied, then acmd_ext's apc_fhook ------------------------------
gh_frame:
        lwz r3, 4(r31)
        li r4, 0
        bl gh_find
        cmpwi r3, 0
        beq gfr_out
        li r0, 0
        stb r0, %(lastf)d(r3)
        addi r3, r3, %(fresh)d
        bl gh_clr9
gfr_out:
        b 0x%(frame_next)08X

# --- WM_RESET 0x02BF5864 (via WMR_TRAMP; the object's set-up, r31 its accessor; everything kept): its entry freed,
#     then var_reset's vr_wmreset ------------------------------------------------------------------------------------
gh_wmr:
        stwu r1, -0x30(r1)
        stw r0, 0x10(r1)
        stw r3, 0x14(r1)
        stw r4, 0x18(r1)
        stw r10, 0x1C(r1)
        stw r11, 0x20(r1)
        stw r12, 0x24(r1)
        mflr r0
        stw r0, 0x28(r1)
        mfcr r0
        stw r0, 0x2C(r1)
        mr r3, r31
        li r4, 0
        bl gh_find
        cmpwi r3, 0
        beq gw_out
        li r0, 0
        li r11, %(ent4)d
gw_zero:
        stwx r0, r3, r11
        addi r11, r11, -4
        cmpwi r11, 0
        bge gw_zero
gw_out:
        lwz r0, 0x2C(r1)
        mtcrf 0xFF, r0
        lwz r0, 0x28(r1)
        mtlr r0
        lwz r0, 0x10(r1)
        lwz r3, 0x14(r1)
        lwz r4, 0x18(r1)
        lwz r10, 0x1C(r1)
        lwz r11, 0x20(r1)
        lwz r12, 0x24(r1)
        addi r1, r1, 0x30
        b 0x%(wmr_next)08X
"""

    # ---- the commands
    def pro(lab, n, skip):
        return """
%s:
        stwu r1, -0x50(r1)
        mflr r0
        stw r0, 0x54(r1)
        stmw r22, 0x28(r1)
        mr r31, r5                      # script state
        mr r30, r7                      # parameters
        mr r29, r3                      # this object's accessor
        li r28, %d
""" % (lab, 4 * n) + ("""        lbz r0, 8(r6)
        cmpwi r0, 0
        beq gh_out
""" if skip else '')
    out += """
# --- the handlers' epilogue: step over the command (r28 bytes) when running; frame 0x50, r22-r31 -----------------
gh_out:
        lwz r3, 8(r31)
        cmpwi r3, -1
        bne gh_ret
        lwz r11, 4(r31)
        add r11, r11, r28
        stw r11, 4(r31)
        li r3, 2
gh_ret:
        lmw r22, 0x28(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr

# --- gh_tacc(r3 accessor, r4 Target) -> r3 that target's accessor or 0: acmd_ext's nc_target, + 13 the owner --------
gh_tacc:
        cmpwi r4, 13
        beq gt_own
        b 0x%(nc_target)08X
gt_own:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        bl 0x%(nc_slot)08X
        cmpwi r3, 0
        bne gto_self
        mr r3, r31
        lis r4, 0x5000
        bl gh_ownslot
        bl gh_slotacc
        b gto_out
gto_self:
        mr r3, r31
gto_out:
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

# --- gh_accslot(r3 accessor) -> r3 its player slot (a fighter's, else its owner chain's), 0 ------------------------
gh_accslot:
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        bl 0x%(nc_slot)08X
        cmpwi r3, 0
        bne gas_out
        mr r3, r31
        lis r4, 0x5000
        bl gh_ownslot
gas_out:
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr
"""
    out += pro('h_ghc', SIZES['Got_Hit_Check'], False) + """        li r0, 0
        stw r0, 0xC(r31)                # False unless found""" + chk('r29', 'gh_out') + """        mr r3, r29
        lwz r4, 0(r30)
        bl gh_tacc
        cmpwi r3, 0
        beq gh_out
        li r4, 0
        bl gh_find
        mr. r27, r3
        beq gh_out                      # never hit
        li r26, -1                      # From 0: every slot
        lwz r4, 12(r30)
        cmpwi r4, 0
        beq ghc_k
        li r26, 0
        cmpwi r4, 14                    # no fighter
        beq ghc_k
        addi r26, r4, -2
        addi r0, r4, -3
        cmplwi r0, 7                    # 3-10: slots 1-8
        ble ghc_k
        mr r3, r29
        bl gh_tacc
        cmpwi r3, 0
        beq gh_out
        bl gh_accslot
        mr. r26, r3
        beq gh_out
ghc_k:
        lwz r25, 8(r30)                 # Kinds
        andi. r24, r25, 0xFF
        bne ghc_s
        li r24, %(kdef)d
ghc_s:
        rlwinm r25, r25, 24, 28, 31     # the sources (0: all)
        cmpwi r25, 0
        bne ghc_w
        li r25, 0xF
ghc_w:
        addi r23, r27, %(since)d
        lwz r0, 4(r30)
        cmpwi r0, 0
        beq ghc_go
        addi r23, r27, %(fresh)d
ghc_go:
        li r22, 0
        li r5, 0
ghc_src:
        srw r0, r25, r5
        andi. r0, r0, 1
        beq ghc_nsrc
        mulli r6, r5, 9
        add r6, r6, r23
        cmpwi r26, 0
        blt ghc_all
        lbzx r0, r6, r26
        or r22, r22, r0
        b ghc_nsrc
ghc_all:
        li r7, 0
ghc_sl:
        lbzx r0, r6, r7
        or r22, r22, r0
        addi r7, r7, 1
        cmpwi r7, 9
        blt ghc_sl
ghc_nsrc:
        addi r5, r5, 1
        cmpwi r5, 4
        blt ghc_src
        and. r0, r22, r24
        beq gh_out
        li r0, 1
        stw r0, 0xC(r31)
        b gh_out
"""
    out += pro('h_ghg', SIZES['Got_Hit_Get'], True) + chk('r29', 'gh_out') + """        li r24, 0
        li r25, 0
        mr r3, r29
        lwz r4, 0(r30)
        bl gh_tacc
        cmpwi r3, 0
        beq ghg_st
        li r4, 0
        bl gh_find
        mr. r27, r3
        beq ghg_st
        addi r23, r27, %(since)d
        li r26, %(lasts)d
        lwz r0, 4(r30)
        cmpwi r0, 0
        beq ghg_go
        addi r23, r27, %(fresh)d
        li r26, %(lastf)d
ghg_go:
        lbzx r25, r27, r26              # the newest attacker's slot
        li r5, 0
ghg_src:
        mulli r6, r5, 9
        add r6, r6, r23
        li r7, 0
        li r8, 0
ghg_sl:
        lbzx r0, r6, r7
        or r8, r8, r0
        addi r7, r7, 1
        cmpwi r7, 9
        blt ghg_sl
        cmpwi r8, 0
        beq ghg_n
        or r24, r24, r8
        li r0, 0x100
        slw r0, r0, r5
        or r24, r24, r0
ghg_n:
        addi r5, r5, 1
        cmpwi r5, 4
        blt ghg_src
        cmpwi r24, 0
        bne ghg_st
        li r25, 0
ghg_st:
        mr r3, r24
        bl 0x%(i2f)08X
        mr r3, r29
        lwz r4, 8(r30)
        bl 0x%(nc_set)08X
        lwz r4, 12(r30)
        cmpwi r4, 0
        beq gh_out
        mr r3, r25
        bl 0x%(i2f)08X
        mr r3, r29
        lwz r4, 12(r30)
        bl 0x%(nc_set)08X
        b gh_out
"""
    out += pro('h_ghr', SIZES['Got_Hit_Reset'], True) + chk('r29', 'gh_out') + """        mr r3, r29
        lwz r4, 0(r30)
        bl gh_tacc
        cmpwi r3, 0
        beq gh_out
        li r4, 0
        bl gh_find
        cmpwi r3, 0
        beq gh_out
        li r0, 0
        stb r0, %(lasts)d(r3)
        addi r3, r3, %(since)d
        bl gh_clr9
        b gh_out
"""
    out += """
gh_capin:                               # the capture statuses entered (bit k: kind k)
""" + bitmap(CAPTURE_IN) + """gh_capall:                              # ... and every capture status (their follow-ups)
""" + bitmap(CAPTURE_ALL) + """gh_dbg:                                 # %s
""" % ', '.join(DBG) + ''.join('        .word 0\n' for _ in DBG) + """gh_sizes:
""" + ''.join('        .word %d\n' % SIZES[n] for n in NAMES) + """gh_hands:
""" + ''.join('        .word 0x%08X\n' % h for h in hands)
    return out % D


def build(orig):
    s = find(orig)
    hands = [0] * len(NAMES)
    for _p in range(2):
        a = Asm(CODE_AT)
        a.labels.update(gh_tab=TABLE_AT)
        a.asm(src(s, hands))
        a.labels.update(gh_tab=TABLE_AT)
        hands = [a.addr(HANDLERS[n]) for n in NAMES]
    words = a.words()
    assert CODE_AT + 4 * len(words) <= TABLE_AT, 'cave too big: 0x%08X' % (CODE_AT + 4 * len(words))
    out = {CAVE: MAGIC}
    out.update({CODE_AT + 4 * i: w for i, w in enumerate(words)})
    L = a.labels
    out[s['lk_none']] = LT.branch(s['lk_none'], L['gh_lookup'])
    out[s['s1']] = LT.branch(s['s1'], L['gh_size1'])
    out[s['s2']] = LT.branch(s['s2'], L['gh_size2'])
    out[s['f']] = LT.branch(s['f'], L['gh_fetch'])
    out[DMG_HOOK] = LT.branch(DMG_HOOK, L['gh_dmg'])
    out[INV_HOOK] = LT.branch(INV_HOOK, L['gh_inv'])
    out[SHD_HOOK] = LT.branch(SHD_HOOK, L['gh_shd'])
    out[PASS_HOOK] = LT.branch(PASS_HOOK, PASS_TRAMP)
    out[PASS_TRAMP] = LT.branch(PASS_TRAMP, L['gh_mfail'])
    out[STATUS_AT] = LT.branch(STATUS_AT, L['gh_chg'])
    out[FRAME_HOOK] = LT.branch(FRAME_HOOK, L['gh_frame'])
    out[WM_RESET] = LT.branch(WM_RESET, WMR_TRAMP)
    out[WMR_TRAMP] = LT.branch(WMR_TRAMP, L['gh_wmr'])
    return out, L, s


def present(w):
    try:
        return w(CAVE) == MAGIC
    except Exception:  # noqa: BLE001
        return False


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if present(w):
        return []
    words, _L, _s = build(w)
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def labels(path):
    """the three commands' entries in tools/Sm4shCommand/param_labels.json (apply_param_labels.py then puts them in
    Events.cfg and tools/acmd_info.json; group, help and examples from acmd_ext_help.py)"""
    import json
    from acmd_ext_help import GROUP, HELP, EXAMPLES
    d = json.load(open(path))
    for name, params, desc in NEW_CMDS:
        e = {'_command': name, '_new': True, '_name': name, '_size': 1 + len(params), '_desc': desc,
             '_format': [t for _n, t, _d in params]}
        for k, (pname, _t, pdesc) in enumerate(params):
            e[str(k)] = {'name': pname, 'desc': pdesc, 'confidence': 'high'}
        e['_example'] = EXAMPLES.get(name, [])
        e['_group'], e['_help'] = GROUP.get(name), HELP.get(name, [])
        d['%08X' % crc(name)] = e
    json.dump(dict(sorted(d.items())), open(path, 'w'), indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', help='an executable of the GigaMac chain (GigaMac v27: 7ff4603c)')
    p.add_argument('--out', help='write the rpx_patch.py arguments here (else stdout)')
    p.add_argument('--labels', help='update this param_labels.json with the three commands')
    a = p.parse_args()
    if a.labels:
        labels(a.labels)
        return
    if not a.rpx:
        p.error('--rpx or --labels')
    import kind_expand as K
    img = K.Image(a.rpx)
    out = args(img.w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    if out:
        _w, L, _s = build(img.w)
        sys.stderr.write('got_hit: %d words, indices %d-%d (%s), code end 0x%08X, TABLE 0x%08X, gh_dbg 0x%08X\n' % (
            len(out) - 2, INDEX, INDEX + len(NAMES) - 1, ' '.join('0x%08X' % crc(n) for n in NAMES),
            L['gh_hands'] + 4 * len(NAMES), TABLE_AT, L['gh_dbg']))
    else:
        sys.stderr.write('got_hit: already applied\n')


if __name__ == '__main__':
    main()
