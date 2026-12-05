#!/usr/bin/env python3
"""Cementoss v2's executable cave: runtime cement collision (docs/runtime-collision.md) and his skill HUD
(fighters/cementoss/README.md "v2"). The code is C (tools/cementoss_cave.c) and assembly hooks
(tools/cementoss_cave_hooks.S), compiled with clang --target=powerpc-unknown-eabi -mcpu=750 (Espresso: a 750CL) and
linked with ld.lld at CAVE; this prints / writes rpx_patch.py arguments for an executable that has the acmd_ext cave,
Line_Test (tools/line_test_cave.py) and Greninja's panel hook (exe_v46z_gkb21_cem2 and later). Every replaced word is
asserted (the game's, or the previous cave's branch it chains to).

  python3 tools/cementoss_cave.py --rpx IN.rpx [--out ARGS.txt] [--info]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)

What it writes:
- the cave at CAVE (the text region grown to LIMIT: textregion / grow), its tables in its .bss (zero in the RPX; v3.3.3.1,
  cem13: at BSS 0x04BFE800, the grown text's last 6 KB, past the weapon kinds' data); v3.3.5 (cem15): its second region
  CAVE2 0x04C00000 - LIMIT2 (the text grown to 0x04C10000): `.text.cave2` code, all its read-only data and .data, its
  `.bss.cave2` tables from BSS2; 0x3F0 - 0x3F2 (CEM_PLAT, CEM_PDX, CEM_PDY: a block carried by the line it stands on);
  v3.3.6 (cem16): 0x3F3 - 0x3F5 (CEM_TILT, CEM_PIVX, CEM_PIVY: a block turned about its pivot, sloped cement), and the
  safety pass, the carry, the hit test, the sweep and the placement moved to region 2 (region 1: 2.9 KB free);
- hv_var's hvv_zero (user_entry IDs nothing earlier answers; Line_Test's lt_var holds it now): b cem_var_hook, which
  takes 0x3DB - 0x3EF (CEM_X0 ... CEM_HUD_U, CEM_BELT: v3.1's up special word and ramp belt; CEM_HITID: v3.3.1) and sends the rest to Line_Test as before;
- v3.1 (cem9): CEM_OP 4, a ramp (one sloped floor line: his stairs); --over PREV_ARGS builds over cem8 (its cave
  replaced word for word);
- 0x02FF4F18 (bl 0x02D48510, the ground manager's per-frame update): bl cem_frame_hook (the stale-entry sweep first);
- 0x02D47B28 (the ground manager's init, its first word): b cem_init_hook (the table cleared per stage);
- v3.3.2 (cem12): 0x02C0F2E4 (b 0x02C1118C, the hit log search before every hit): b cem_log_hook (hit groups);
- v3.3.4 (cem14): 0x02FF5118 (bl 0x02C117F4, the battle step's collision pair pass): bl cem_pair_hook (the blocks hit
  by attacks first: cem_hitpass); 0x3E9 - 0x3EF (CEM_DMG ... CEM_SWEEP: damage, full size, placement, the balls' sweep);
- the damage panel's update (InfoGadgetDmg vtable +0x3C, a data word): cem_panel_hook, which calls what it pointed at
  (Greninja's gk_panel -> the trait badge -> the game's) then his HUD;
- the pools' slack (the stage's computed path 0x02D48068 and Stage Builder's 0x0264B228): + RESERVE_G grounds and
  handles, + RESERVE_L lines, + RESERVE_V vertices;
- cem_acc_of = the acmd_ext cave's acc_of (WorkModule -> accessor, for the layer pick);
- kind 0x48's motion table: the slots in MOTIONS get his own animations (aim strips' shots, beta's parts, the air tech);
- Mewtwo's cave (tools/mewtwo_cave.py: the Time Stacks HUD, the shadow ball count), laid over these words as the last
  step (`mewtwo_cave.layer`): the executable is read without it (`mewtwo_cave.without`: the panel update word as the
  update his hook chained), his hook stays the outermost update and chains cem_panel_hook, once, however often this
  runs. `--no-mewtwo`: this cave's words alone (cem16 and before, byte for byte). The regions: tools/exe_layout.py.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as R  # noqa: E402
import line_test_cave as LT  # noqa: E402
import mewtwo_cave as M  # noqa: E402

SRC_C = os.path.join(HERE, 'cementoss_cave.c')
SRC_S = os.path.join(HERE, 'cementoss_cave_hooks.S')
CAVE, LIMIT = R.span('cementoss')  # 0x04BF8000 - 0x04BFD000: past gekkouga_clone_cave.py's LIMIT_CART 0x04BF8000, then
                                  # the weapon kinds' data (weapon_expand_append.py --append-at); tools/exe_layout.py
# v3.3.3.1 (cem13): the cave's .bss (its tables, zero in the RPX) moved out of the cave to the grown text's last 6 KB, so
# the cave's code has LIMIT - CAVE to itself (cem12's code + tables filled it to 0x04BFCD6C). Reserved: the weapon kinds'
# data (weapon_expand_append.py --append-at 0x04BFD000) ends at 0x04BFE258 (Cementoss's article list and its zero
# terminator entry 0x04BFE248 - 0x04BFE257; cem12's last non-zero word 0x04BFE240), so a later append must stop at BSS
# (--append-limit 0x04BFE800): 1.4 KB left for it
BSS, BSS_END = R.span('cementoss_bss')   # 0x04BFE800 - 0x04C00000 (the grown text's end until cem14)
WEAPON_DATA_END = 0x04BFE258
# v3.3.5 (cem15): the cave's second region, the text grown past 0x04C00000 (nothing else in the repo grows there:
# docs/runtime-collision.md section 7): code put in `.text.cave2` (CAVE2 in cementoss_cave.c), then the cave's whole
# read-only data and .data (out of the first region, which v3.3.4 had filled), to LIMIT2; its tables (`.bss.cave2`)
# from BSS2. The first region keeps the rest of the code (its hooks' targets unchanged in kind)
CAVE2, LIMIT2 = R.span('cementoss2')     # 0x04C00000 - 0x04C0C000
BSS2, GROW = R.span('cementoss_bss2')    # 0x04C0C000 - 0x04C10000: this cave's end, the text region grown to here
                                         # (cem13 - cem14: 0x04C00000; with Mewtwo's cave laid over: his region's end)
FRAME_SITE = 0x02FF4F18           # bl 0x02D48510 (the ground manager's update), r3 = [0x102F7DB4]
MGR_UPDATE = 0x02D48510
INIT_SITE = 0x02D47B28            # the ground manager's init: stwu r1, -0x40(r1)
LOG_SITE = 0x02C0F2E4             # v3.3.2 (cem12): the hit log question's tail call b 0x02C1118C (the search)
LOG_SEARCH = 0x02C1118C
PAIR_SITE = 0x02FF5118            # v3.3.4 (cem14): the battle step's collision pair pass call bl 0x02C117F4 (r3 [0x10338CB0])
PAIR_UPDATE = 0x02C117F4
PANEL_VT = R.PANEL_VT              # InfoGadgetDmg's update
RESERVE_G, RESERVE_L, RESERVE_V = 48, 240, 240
SLACK = [  # (address, the game's word, the field, how much more)
    (0x02D480B0, 0x38A50016, 'grounds (computed path) addi r5, r5, 0x16', RESERVE_G),
    (0x02D480B8, 0x394A0016, 'handles (computed path) addi r10, r10, 0x16', RESERVE_G),
    (0x02D480D0, 0x38C600B8, 'lines (computed path) addi r6, r6, 0xB8', RESERVE_L),
    (0x02D480DC, 0x38E700CE, 'vertices (computed path) addi r7, r7, 0xCE', RESERVE_V),
    (0x0264B22C, 0x3800003C, 'grounds / handles (Stage Builder) li r0, 0x3C', RESERVE_G),
    (0x0264B234, 0x392001FE, 'lines (Stage Builder) li r9, 0x1FE', RESERVE_L),
    (0x0264B23C, 0x3940023A, 'vertices (Stage Builder) li r10, 0x23A', RESERVE_V),
]
# his motion slots with an animation of their own (fighters/cementoss/motions.json "new"): Mario's slot (a custom move's,
# unused: Cementoss has no custom moves) -> the file in his main.pac. The kind's motion table is kind_expand.py's copy in
# its cave ({anim hash, flags} a slot); the hash asserted Mario's before (extra_kinds.json "motions" records the same)
MOTIONS = {
    0x212: ('FitMarioBodyMainD00SpecialN', 'FitMarioBodyMainD00SpecialNShot'),        # alpha's shot (ground)
    0x216: ('FitMarioBodyMainD00SpecialAirN', 'FitMarioBodyMainD00SpecialAirNShot'),  # alpha's shot (air)
    0x21A: ('FitMarioBodyMainD01SpecialS', 'FitMarioBodyMainD01SpecialSHold'),        # beta's hold (sa001)
    0x21B: ('FitMarioBodyMainD01SpecialS', 'FitMarioBodyMainD01SpecialSEnd'),         # beta's rise (sa002)
    0x21E: ('FitMarioBodyMainD01SpecialAirS', 'FitMarioBodyMainD01SpecialAirSDive'),  # beta's dive (sa011)
    0x21F: ('FitMarioBodyMainD01SpecialAirS', 'FitMarioBodyMainD01SpecialAirSLand'),  # beta's landing (sa012)
    0x220: ('FitMarioBodyMainD01SpecialAirS', 'FitMarioBodyMainD01SpecialAirSEnd'),   # beta's air ending (sa013)
    0x22A: ('FitMarioBodyMainD03SpecialLwStart', 'FitMarioBodyMainF05PassiveAir'),    # the air tech (co055)
}
# v2.1: his crawl (fighter_param 0x11B squat_walk_enable = 1): Mario's table has no SquatF / SquatB (slots 0x37 / 0x38
# {0, 0}: Mario can't crawl) -> the files in his main.pac, with the flags every crawler's slots have (0x06000006:
# Greninja, Luigi, Pikachu, Yoshi, Bowser, Lucario, Diddy, Duck Hunt, Pac-Man, Rosalina, Sheik, Wii Fit; Wario's 0x6)
CRAWL = {
    0x37: ('FitMarioBodyMainA05SquatF', 0x06000006),     # the crawl forward (Ch000 co153_CrouchFront)
    0x38: ('FitMarioBodyMainA05SquatB', 0x06000006),     # the crawl back (co154_CrouchBack)
}
KIND = 0x48
CFLAGS = ['--target=powerpc-unknown-eabi', '-mcpu=750', '-O2', '-ffreestanding', '-fno-builtin', '-fno-pic',
          '-fno-common', '-fno-stack-protector', '-fno-jump-tables',
          '-Wall', '-Werror']
# user_entry IDs
VARS = [
    (0x3DB, 'CEM_X0', 'Cement box left, world X (write: the box asked for; read: the box the collision has)'),
    (0x3DC, 'CEM_Y0', 'Cement box bottom, world Y'),
    (0x3DD, 'CEM_X1', 'Cement box right, world X'),
    (0x3DE, 'CEM_Y1', 'Cement box top, world Y'),
    (0x3DF, 'CEM_OP', 'write 1 solid box / 2 passable platform (made, then moved to the box) / 0 remove; read: 0 '
                      'none, 1 live, 2 held (a fighter in the way), 3 refused (no room)'),
    (0x3E0, 'CEM_FREE', 'read: how many more boxes fit now'),
    (0x3E1, 'CEM_LIVE', 'read: boxes alive (every object)'),
    (0x3E2, 'CEM_HUD_A', 'Cementoss skill HUD word, alpha (neutral special): shots + 8 x max + 64 x reload left '
                         '(0-100) + 6464 x penalty + 12928 x level (1-9)'),
    (0x3E3, 'CEM_HUD_B', 'Cementoss skill HUD word, beta (side special)'),
    (0x3E4, 'CEM_HUD_G', 'Cementoss skill HUD word, gamma (down special)'),
    (0x3E5, 'CEM_HUD_U', 'Cementoss skill HUD word, the up special (v3.1, cem9): 64 x the cooldown left (0-100)'),
    (0x3E6, 'CEM_BELT', 'v3.1 (cem9): a ramp\'s belt speed, units a frame along it (+ toward X1, Y1): its riders carried '
                        'by the game\'s moving-ground carry'),
    (0x3E7, 'CEM_HITID', 'v3.3.1 (cem11): read: which of this object\'s hitbox ids hit a hurtbox (its AttackModule\'s '
                         'hit logs): the sum of 2^id, ids 0 - 15 (v3.4.5, cem18: each record\'s own id over every '
                         'Part\'s log; cem11 - cem17 read the n-th Part\'s log as id n)'),
    (0x3E8, 'CEM_HITGROUP', 'v3.3.2 (cem12): write a key (1 or more) every frame: this object joins hit group key; a '
                            'fighter any member has hit (a hurtbox or shield record in its hit logs) is never hit by '
                            'another member (the group keeps its victims while it lives); write 0: leave'),
    (0x3E9, 'CEM_DMG', 'v3.3.4 (cem14): write its owner\'s player slot (0 - 7); read: the damage other fighters\' attacks '
                       'and projectiles did to this block (its box) since the last read, then 0 (once a hitbox Part; '
                       'an attack the game would not let hit its owner, e.g. a teammate\'s with friendly fire off, none)'),
    (0x3EA, 'CEM_DMG_OWN', 'v3.3.4 (cem14): read: the damage its owner\'s own attacks did to it since the last read, then 0'),
    (0x3EB, 'CEM_HIT_X', 'v3.3.4 (cem14): read: the latest hit\'s point on the block, world X'),
    (0x3EC, 'CEM_HIT_Y', 'v3.3.4 (cem14): read: the latest hit\'s point, world Y'),
    (0x3ED, 'CEM_FINAL', 'v3.3.4 (cem14): write a family key (0 none): the box written (CEM_X0 - CEM_Y1) is this block\'s '
                         'full size (what CEM_PLACE keeps other blocks out of); read: 1 when it has one'),
    (0x3EE, 'CEM_PLACE', 'v3.3.4 (cem14): write base + 8 x way: the box written is a new block\'s full size; moved out of '
                         'every other block\'s full size (not its family) through the face its ball came from (way 1 - 16, '
                         'its flight in 22.5-degree steps from -180) or along its growth (base 1 +X, 2 -X, 3 +Y, 4 -Y); '
                         'read: 1 as it was, 2 moved (X0 - Y1 read the moved box), 3 refused, 0 no entry'),
    (0x3EF, 'CEM_SWEEP', 'v3.3.4 (cem14): write 1 (3: slab tops too): the step written (X0, Y0) -> (X1, Y1) against the live '
                         'blocks; read: 0 none, 10 + kind (1 floor, 2 wall, 3 ceiling); X0 / Y0 read the point, X1 the '
                         'normal X, Y1 the fraction of the step (a start inside a box: the face it came in through)'),
    (0x3F0, 'CEM_PLAT', 'v3.3.5 (cem15): write the way to the surface this block stands on (1 a floor under it, 2 / 3 a '
                        'wall at its left / right face, 4 a ceiling over it; 0 forget it); read every frame: 0 not on a '
                        'line (yet), 1 on it (CEM_PDX / CEM_PDY read its move since the last read), 2 that line went '
                        '(switched off or freed: sticky)'),
    (0x3F1, 'CEM_PDX', 'v3.3.5 (cem15): read: X move of its surface at the last CEM_PLAT read (move the block by it)'),
    (0x3F2, 'CEM_PDY', 'v3.3.5 (cem15): read: Y move of its surface at the last CEM_PLAT read'),
    (0x3F3, 'CEM_TILT', 'v3.3.6 (cem16): write this block\'s angle in the stage plane (degrees, + counter-clockwise) about '
                        'its pivot (CEM_PIVX / CEM_PIVY): its box (CEM_X0 - CEM_Y1, its full size, CEM_PLACE\'s box) is '
                        'still written upright and the cave turns it (collision, line kinds, every test); 0 upright; '
                        'read: the tilt'),
    (0x3F4, 'CEM_PIVX', 'v3.3.6 (cem16): write the tilted block\'s pivot X (world: its base point on its surface); read: '
                        'the pivot (after CEM_PLACE moved it: moved with its box)'),
    (0x3F5, 'CEM_PIVY', 'v3.3.6 (cem16): write the tilted block\'s pivot Y; read: the pivot Y'),
]


def bl(src, dst, link=True):
    off = dst - src
    assert -0x2000000 <= off < 0x2000000 and off % 4 == 0, '0x%08X -> 0x%08X out of reach' % (src, dst)
    return (18 << 26) | (off & 0x3FFFFFC) | (1 if link else 0)


def compile_link(syms, workdir):
    """the cave image (bytes from CAVE) and its symbols"""
    oc, os_, elf = (os.path.join(workdir, n) for n in ('c.o', 's.o', 'cave.elf'))
    subprocess.run(['clang'] + CFLAGS + ['-c', SRC_C, '-o', oc], check=True)
    subprocess.run(['clang', '--target=powerpc-unknown-eabi', '-mcpu=750', '-c', SRC_S, '-o', os_], check=True)
    ld = os.path.join(workdir, 'cave.ld')
    with open(ld, 'w') as f:
        # v3.3.5 (cem15): region 2 first (lld gives an input section to the first rule it matches): `.text.cave2`, then
        # every read-only constant and .data word (region 1 keeps only code), its tables at BSS2
        f.write('SECTIONS {\n  .text2 0x%08X : { *(.text.cave2) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) }\n'
                '  .bss2 0x%08X (NOLOAD) : { *(.bss.cave2) }\n'
                '  .text 0x%08X : { *(.text*) }\n'
                '  .bss 0x%08X (NOLOAD) : { *(.bss*) *(.sbss*) *(COMMON) }\n'
                '  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }\n}\n' % (CAVE2, BSS2, CAVE, BSS))
    args = ['ld.lld', '-T', ld, '-o', elf, oc, os_, '--no-dynamic-linker', '-static', '-e', '0']
    for k, v in sorted(syms.items()):
        args.append('--defsym=%s=0x%08X' % (k, v))
    subprocess.run(args, check=True)
    return read_elf(elf)


def read_elf(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fELF' and d[5] == 2, 'a big-endian ELF'
    shoff, = struct.unpack_from('>I', d, 0x20)
    shentsize, shnum, shstrndx = struct.unpack_from('>HHH', d, 0x2E)
    secs = [struct.unpack_from('>10I', d, shoff + i * shentsize) for i in range(shnum)]
    strtab = secs[shstrndx]
    name = lambda off, base: d[base + off:d.index(b'\0', base + off)].decode()  # noqa: E731
    image = {}
    symtab = None
    for s in secs:
        nm = name(s[0], strtab[4])
        typ, flags, addr, off, size = s[1], s[2], s[3], s[4], s[5]
        if flags & 2 and size:                          # SHF_ALLOC
            assert addr >= CAVE, nm
            image[(addr, nm)] = b'\0' * size if typ == 8 else d[off:off + size]
        if typ == 2:
            symtab = s
    syms = {}
    if symtab:
        strs = secs[symtab[6]]
        for i in range(symtab[5] // 16):
            st_name, st_value, _sz, info, _o, shndx = struct.unpack_from('>IIIBBH', d, symtab[4] + 16 * i)
            if st_name and shndx:
                syms[name(st_name, strs[4])] = st_value
    bss = [(a, len(b), n) for (a, n), b in image.items() if n.startswith(('.bss', '.sbss'))]
    for a, n, nm in bss:                                # v3.3.3.1: the tables at BSS; v3.3.5: region 2's at BSS2
        lo, hi = (BSS2, GROW) if nm == '.bss2' else (BSS, BSS_END)
        assert lo <= a and a + n <= hi, '%s 0x%08X + 0x%X outside 0x%08X - 0x%08X' % (nm, a, n, lo, hi)
    code = {k: b for k, b in image.items() if not k[1].startswith(('.bss', '.sbss'))}
    blobs = []
    for lo, hi in ((CAVE, LIMIT), (CAVE2, LIMIT2)):
        mine = {k: b for k, b in code.items() if lo <= k[0] < hi}
        assert all(k[0] + len(b) <= hi for k, b in mine.items()), 'region 0x%08X too big' % lo
        end = max([a + len(b) for (a, _n), b in mine.items()] + [lo])
        blob = bytearray(end - lo)
        for (a, _n), b in mine.items():
            blob[a - lo:a - lo + len(b)] = b
        blobs.append(bytes(blob))
    syms['__bss_end'] = max([a + n for a, n, nm in bss if nm != '.bss2'] + [BSS])
    syms['__bss2_end'] = max([a + n for a, n, nm in bss if nm == '.bss2'] + [BSS2])
    return blobs, syms


def build(img):
    orig = img.w
    s = LT.find(orig)
    hz = orig(s['hvv_zero'])
    assert hz >> 26 == 18, 'hvv_zero 0x%08X: 0x%08X is not a b (Line_Test not installed?)' % (s['hvv_zero'], hz)
    var_prev = LT.bdecode(s['hvv_zero'], hz)
    assert orig(FRAME_SITE) == bl(FRAME_SITE, MGR_UPDATE), 'the manager update call: 0x%08X' % orig(FRAME_SITE)
    assert orig(INIT_SITE) == 0x9421FFC0, 'the manager init: 0x%08X' % orig(INIT_SITE)
    assert orig(LOG_SITE) == bl(LOG_SITE, LOG_SEARCH, link=False), 'the hit log search: 0x%08X' % orig(LOG_SITE)
    assert orig(PAIR_SITE) == bl(PAIR_SITE, PAIR_UPDATE), 'the pair pass call: 0x%08X' % orig(PAIR_SITE)
    panel_prev = orig(PANEL_VT)
    assert 0x02000000 <= panel_prev < 0x05000000, 'the panel update 0x%08X' % panel_prev
    for a, w, what, _n in SLACK:
        assert orig(a) == w, '%s 0x%08X: 0x%08X' % (what, a, orig(a))
    syms_in = dict(UE_OUT=s['ue_out'], VAR_PREV=var_prev, MGR_UPDATE=MGR_UPDATE, INIT_BACK=INIT_SITE + 4,
                   PANEL_PREV=panel_prev, LOG_SEARCH=LOG_SEARCH, PAIR_UPDATE=PAIR_UPDATE)
    with tempfile.TemporaryDirectory() as td:
        (blob, blob2), syms = compile_link(syms_in, td)
    assert CAVE + len(blob) <= LIMIT, 'cave too big: 0x%X bytes' % len(blob)
    assert CAVE2 + len(blob2) <= LIMIT2, 'cave region 2 too big: 0x%X bytes' % len(blob2)
    blob, blob2 = bytearray(blob), bytearray(blob2)
    acc = syms['cem_acc_of']
    struct.pack_into('>I', *((blob, acc - CAVE) if acc < LIMIT else (blob2, acc - CAVE2)), s['acc_of'])
    words = {}
    for base, bl_ in ((CAVE, blob), (CAVE2, blob2)):
        for i in range(0, len(bl_), 4):
            w = struct.unpack_from('>I', bl_ + b'\0' * 4, i)[0]
            if w:
                words[base + i] = w
    # v3.3.3.1: over an older cave (--over) every word the old one wrote and the new one doesn't is written 0: only
    # non-zero words are written, so an old word under a new zero one (a double's zero half, a 0.0f, a zeroed table)
    # stayed (cem13's first build: the int -> float constant 0x43300000 00000000 kept cem12's code word: 0 read 5e-05)
    for a in getattr(img, 'prev', {}):
        if (CAVE <= a < LIMIT or BSS <= a < BSS_END or CAVE2 <= a < GROW) and a not in words:
            words[a] = 0
    relocs = img.relocs()
    for a in (s['hvv_zero'], FRAME_SITE, INIT_SITE, PANEL_VT, LOG_SITE, PAIR_SITE) + tuple(a for a, _w, _t, _n in SLACK):
        assert a not in relocs or a == PANEL_VT, '0x%08X has a relocation' % a
    words[s['hvv_zero']] = bl(s['hvv_zero'], syms['cem_var_hook'], link=False)
    words[FRAME_SITE] = bl(FRAME_SITE, syms['cem_frame_hook'])
    words[INIT_SITE] = bl(INIT_SITE, syms['cem_init_hook'], link=False)
    words[PANEL_VT] = syms['cem_panel_hook']
    words[LOG_SITE] = bl(LOG_SITE, syms['cem_log_hook'], link=False)
    words[PAIR_SITE] = bl(PAIR_SITE, syms['cem_pair_hook'])
    for a, w, _what, n in SLACK:
        words[a] = (w & 0xFFFF0000) | ((w & 0xFFFF) + n)
    mtable = motion_table(img)
    for slot, (old, new) in MOTIONS.items():
        a = mtable + 8 * slot
        assert orig(a) == anim_hash(old), 'motion 0x%X: 0x%08X, not %s' % (slot, orig(a), old)
        words[a] = anim_hash(new)
    for slot, (new, flags) in CRAWL.items():
        a = mtable + 8 * slot
        assert (orig(a), orig(a + 4)) == (0, 0), 'motion 0x%X: 0x%08X 0x%08X, not empty' % (slot, orig(a), orig(a + 4))
        words[a] = anim_hash(new)
        words[a + 4] = flags
    info = dict(syms=syms, size=len(blob), size2=len(blob2), var_prev=var_prev, panel_prev=panel_prev, hv=s, mtable=mtable)
    return words, info


def anim_hash(name):
    import zlib
    return zlib.crc32(name.encode(), 0xFFFFFFFF)


def motion_table(img):
    """kind 0x48's motion table: its descriptor copy (kind_expand.py's cave: {kind, motion info, article list}) -> the
    motion info's first word"""
    import kind_expand as K
    import weapon_expand as W
    found = [a for a in range(K.CAVE, W.CAVE, 8) if img.w(a) == KIND and K.CAVE <= img.w(a + 4) < W.CAVE]
    assert len(found) == 1, 'kind 0x%X descriptor: %s' % (KIND, found)
    return img.w(img.w(found[0] + 4))


def args(img, words, mewtwo=False):
    """rpx_patch.py's args: the text grown to this cave's end (with Mewtwo's cave laid over: to his region's end)"""
    return R.grow_args(max(GROW, M.GROW) if mewtwo else GROW) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def build_all(rpx, over=None, mewtwo=True):
    """(words, info): everything this builder writes over RPX (a path or a kind_expand.Image): the executable read
    without Mewtwo's cave (and, with OVER, without this cave: OverImage), this cave's words, then Mewtwo's cave laid over
    them (MEWTWO). info: build()'s, + 'view' (the executable as both were before) and 'mewtwo' (mewtwo_cave.build's
    info, or None)"""
    import kind_expand as K
    base = K.Image(rpx) if isinstance(rpx, str) else rpx
    img = M.without(base)
    if over:
        img = OverImage(img, over)
    for x in list(range(CAVE, min(LIMIT, CAVE + 0x10000), 4)) + list(range(WEAPON_DATA_END, GROW, 4)):
        try:
            assert img.w(x) == 0 or (over and x in img.prev), 'cave word 0x%08X not free' % x
        except KeyError:
            if x < LIMIT:
                break                                   # past the text: grown
    words, info = build(img)
    info['view'] = img
    info['mewtwo'] = None
    if mewtwo:
        words, info['mewtwo'] = M.layer(img, words, base)
    return words, info


class OverImage:
    """v3.1 (cem9): an executable that already has this cave (cem8), seen as it was before it (PREV_ARGS: the args that
    put it there): the cave's words 0, every hook site the word the builder found then (the Line_Test branch and the
    panel's previous update read back out of the old cave's own hooks, the motion slots Mario's), so the new cave's
    args replace the old one word for word"""

    def __init__(self, img, prev_args):
        self.img = img
        prev = {}
        for tok in open(prev_args).read().split():
            if '=' in tok:
                k, v = tok.split('=')
                prev[int(k, 16)] = int(v, 16)
        # args written with Mewtwo's cave laid over (this builder's default now): his words are his builder's (IMG is
        # read without his cave: mewtwo_cave.without); the update word this cave wrote is the one his header chains
        for lo, hi in R.homes('mewtwo'):
            if lo <= prev.get(PANEL_VT, 0) < hi and lo + 8 in prev:
                prev[PANEL_VT] = prev[lo + 8]
        prev = {a: w for a, w in prev.items()
                if a != M.SB_COUNT and not any(lo <= a < hi for lo, hi in R.homes('mewtwo'))}
        self.prev = prev
        s = LT.find(img.w)
        self.pre = {}
        for a in prev:
            if CAVE <= a < LIMIT or CAVE2 <= a < GROW:
                self.pre[a] = 0
        hook = LT.bdecode(s['hvv_zero'], img.w(s['hvv_zero']))
        self.pre[s['hvv_zero']] = bl(s['hvv_zero'], LT.bdecode(hook + 0x28, img.w(hook + 0x28)), link=False)
        self.pre[FRAME_SITE] = bl(FRAME_SITE, MGR_UPDATE)
        self.pre[INIT_SITE] = 0x9421FFC0
        if LOG_SITE in prev:                            # v3.3.3: over cem12, whose cave hooks the hit log search
            self.pre[LOG_SITE] = bl(LOG_SITE, LOG_SEARCH, link=False)
        if PAIR_SITE in prev:                           # v3.3.4: over cem14, whose cave hooks the pair pass call
            self.pre[PAIR_SITE] = bl(PAIR_SITE, PAIR_UPDATE)
        ph = img.w(PANEL_VT)
        self.pre[PANEL_VT] = LT.bdecode(ph + 0x14, img.w(ph + 0x14) & ~1)     # its bl PANEL_PREV
        for a, w, _what, _n in SLACK:
            self.pre[a] = w
        mtable = motion_table(img)
        for slot, (old, _new) in MOTIONS.items():
            self.pre[mtable + 8 * slot] = anim_hash(old)
        for slot in CRAWL:
            self.pre[mtable + 8 * slot] = self.pre[mtable + 8 * slot + 4] = 0
        missing = [a for a in prev if a not in self.pre]
        assert not missing, 'the old args touch words not accounted for: %s' % ', '.join('0x%08X' % a for a in missing)
        for a, w in prev.items():
            assert img.w(a) == w, 'not the old cave: 0x%08X = 0x%08X, its args say 0x%08X' % (a, img.w(a), w)

    def w(self, a):
        return self.pre[a] if a in self.pre else self.img.w(a)

    def relocs(self):
        return self.img.relocs()

    def __getattr__(self, n):
        return getattr(self.img, n)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--out')
    ap.add_argument('--info', action='store_true')
    ap.add_argument('--over', metavar='PREV_ARGS', help='v3.1: RPX already has this cave, put there by PREV_ARGS (cem8\'s '
                    'cave_args.txt): build against it as it was before, the new words replacing the old')
    ap.add_argument('--no-mewtwo', action='store_true', help='leave Mewtwo\'s cave out (tools/mewtwo_cave.py; laid over '
                    'by default): the args of cem16 and before')
    a = ap.parse_args()
    words, info = build_all(a.rpx, a.over, not a.no_mewtwo)
    out = args(info['view'], words, not a.no_mewtwo)
    if a.out:
        open(a.out, 'w').write(' '.join(out) + '\n')
    else:
        print(' '.join(out))
    sys.stderr.write('cementoss cave: 0x%08X - 0x%08X (%d bytes, %d free), region 2 0x%08X - 0x%08X (%d bytes, %d free), '
                     '.bss 0x%08X - 0x%08X, .bss2 0x%08X - 0x%08X, %d words; var chain -> 0x%08X, panel -> 0x%08X\n' % (
                         CAVE, CAVE + info['size'], info['size'], LIMIT - CAVE - info['size'], CAVE2,
                         CAVE2 + info['size2'], info['size2'], LIMIT2 - CAVE2 - info['size2'], BSS,
                         info['syms']['__bss_end'], BSS2, info['syms']['__bss2_end'], len(words), info['var_prev'],
                         info['panel_prev']))
    mw = info['mewtwo']
    if mw:
        sys.stderr.write('mewtwo cave laid over: 0x%08X - 0x%08X, panel -> 0x%08X (chains cem_panel_hook 0x%08X), shadow '
                         'ball max %d\n' % (M.CAVE, M.CAVE + mw['size'], mw['syms']['mw_panel_hook'], mw['prev'], M.SB_NEW))
    if a.info:
        for k, v in sorted(info['syms'].items(), key=lambda kv: kv[1]):
            sys.stderr.write('  0x%08X %s\n' % (v, k))


if __name__ == '__main__':
    main()
