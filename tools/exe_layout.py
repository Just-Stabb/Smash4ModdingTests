#!/usr/bin/env python3
"""The master executable's grown text: one table of the cave regions past the base's code, and the damage panel's
update chain (docs/runtime-collision.md section 7, docs/native-notes.md "The release chain's regions").

  python3 tools/exe_layout.py                  the table (asserted: in order, no overlap)
  python3 tools/exe_layout.py --chain RPX      the damage panel's update chain in RPX, outermost first

The release executable is built in this order: the base (exe_v46z_ui10: every older cave, docs/native-notes.md) ->
Greninja's cave (tools/gekkouga_clone_cave.py: exe_v46z_gkbN) -> kind 0x48, his weapon kinds and Cementoss's cave
(tools/cementoss_cave.py: _cemN) -> Mewtwo's cave (tools/mewtwo_cave.py) -> ... -> Giga Mac's (tools/gigamac_exe_build.py)
-> Lucario's (tools/lucario_cave.py, over GigaMac v24's executable). Each builder takes its addresses from REGIONS
(an import fails when two regions overlap, so a region that grows has to move the next one here, not in its tool).

The executable shipped since css_portraits_fix_v2 is rebuilt by tools/exe_chain.py: a fixed base (Incineroar v5's
c5f30431) then ordered steps, each its own builder and test. The series step rewrites the series cave
(tools/series_cave.py, 0x04B8B000 - 0x04B8C000, inside the base's old caves, so not in REGIONS); a new step takes a
region here.

The damage panel's update (InfoGadgetDmg's vtable 0x100871D8 + 0x3C, a data word with no relocation) is a chain: each
cave's hook calls the update it found there, then draws its own HUD. Mewtwo's hook is always the outermost one: every
builder that hooks the word (Greninja's, Cementoss's) reads it as tools/mewtwo_cave.py's `without()` shows it (Mewtwo's
hook taken out: the update his header chained), writes its own hook, and then lays Mewtwo's cave over its words again
(`mewtwo_cave.layer`), so his hook is in every executable they build, once.
"""
import struct
import sys

TEXT_BASE = 0x02000000
PANEL_VT = 0x100871D8 + 0x3C      # InfoGadgetDmg's update (docs/native-notes.md "Damage panel")
GAME_UPDATE = 0x02661808          # the game's own update (the end of the chain)

# (name, lo, hi, owner, what), in address order; hi is the region's end (exclusive)
REGIONS = [
    ('base', 0x04BB8670, 0x04BEA000, 'exe_v46z_ui10',
     'every older cave (docs/native-notes.md), Supamario\'s last (0x04BE8000 - 0x04BEA000)'),
    ('greninja', 0x04BEA000, 0x04BF8000, 'tools/gekkouga_clone_cave.py',
     'Greninja\'s cave (CAVE - LIMIT_CART; without the cart feature it stops at LIMIT 0x04BF4000)'),
    ('cementoss', 0x04BF8000, 0x04BFD000, 'tools/cementoss_cave.py',
     'Cementoss\'s cave, region 1: code (CAVE - LIMIT)'),
    ('weapon_data', 0x04BFD000, 0x04BFE800, 'tools/weapon_expand_append.py',
     'the appended weapon kinds\' data (--append-at 0x04BFD000 --append-limit 0x04BFE800; used to 0x04BFE258; GigaMac v23\'s Platinum '
     '0x04BFE260 - 0x04BFE7C0: tools/gigamac_exe_build.py step 10)'),
    ('cementoss_bss', 0x04BFE800, 0x04C00000, 'tools/cementoss_cave.py', 'region 1\'s tables (.bss, zero in the RPX)'),
    ('cementoss2', 0x04C00000, 0x04C0C000, 'tools/cementoss_cave.py',
     'Cementoss\'s cave, region 2: .text.cave2, all its read-only data and .data (CAVE2 - LIMIT2)'),
    ('cementoss_bss2', 0x04C0C000, 0x04C10000, 'tools/cementoss_cave.py', 'region 2\'s tables (.bss.cave2)'),
    ('mewtwo', 0x04C10000, 0x04C11000, 'tools/mewtwo_cave.py',
     'Mewtwo\'s cave: its header (\'MW2H\', the update it chains), the Time Stacks HUD'),
    ('status_trail', 0x04C11000, 0x04C13000, 'tools/status_trail_cave.py',
     'the Status_Set / Hitstun_Set hold and Effect_Loop (exe_v46z_ui12 on: code, then its tables; in every executable '
     'of the chain, so the text grows to here from the base on)'),
    ('gigamac_copy', 0x04C13000, 0x04C14000, 'tools/gigamac_copy_cave.py',
     'Kirby copies Giga Mac (kind 0x49, GigaMac v3) as Little Mac\'s copy: the copy list, its hooks\' code (v2\'s '
     'gigamac_css region: its select-screen part is kind_expand.py\'s now); the text grows to here'),
    ('kirby_cem_copy', 0x04C14000, 0x04C15000, 'tools/kirby_cem_copy_cave.py',
     'Kirby copies Cementoss (kind 0x48 granted as Mario\'s copy, marker 0x48): its hooks\' stubs, the names, Mario\'s '
     'copy list with his ball / pillar; on gkb23_cem18 on, with or without gigamac_copy, so the text grows to here'),
    ('gigamac_ground_cap', 0x04C15000, 0x04C16000, 'tools/gigamac_ground_cap_cave.py',
     'GigaMac v7: no ground H speed cap (common param 0x2000289, 17) for kind 0x49; the text grows to here'),
    ('kb_limit', 0x04C16000, 0x04C17000, 'tools/hitbox_kb_cave.py',
     'knockback limits (exe_v46z_ui13 / gkb24 on): Hitbox_KB_Limit and the Extra commands\' KBMin / KBMax: code, then '
     'KBX (128 x 0x10) at 0x04C16800; the text grows to here'),
    ('gigamac_guard', 0x04C17000, 0x04C18000, 'tools/gigamac_guard_cave.py',
     'GigaMac v14: the side special punch\'s guard point for kind 0x49 (shield group 2, 3 shapes; Little Mac\'s '
     'specializer slots 0 / 42 / 43 hooked): code, then the shapes and their desc; the text grows to here'),
    ('gigamac_nspec', 0x04C18000, 0x04C19000, 'tools/gigamac_nspec_cave.py',
     'GigaMac v18: the neutral special\'s line (wins every clank, meets every projectile) and body boxes (projectiles '
     'lose on them, the guard mark) for kind 0x49: the clank pass\'s mask test and the clank compare hooked; the text '
     'grows to here'),
    ('gigamac_dspec', 0x04C19000, 0x04C1A000, 'tools/gigamac_dspec_cave.py',
     'GigaMac v23: SLOT_FACE (user variable 0x3CE: turn the fighter in a slot right / left; the down special\'s pull), '
     'hooked on hv_var\'s chain; the text grows to here'),
    ('lucario', 0x04C1A000, 0x04C1B000, 'tools/lucario_cave.py',
     'Lucario\'s Aura Charges: PLAYER_KEEP (user variable 0x3CF, a float per player kept through KOs and the form '
     'change, on hv_var\'s chain; emptied on the clear-all chain) and the damage panel\'s aura level (under Mewtwo\'s '
     'hook); the text grows to here'),
    ('gigamac_uspec', 0x04C1B000, 0x04C1C000, 'tools/gigamac_uspec_cave.py',
     'GigaMac v27: Hitbox_KB_Weight / Throw_KB_Weight (a hitbox / throw knocking back as if every target weighed W: '
     'the knockback function\'s weight term, set_attack / set_absolute clear) and the up special\'s catch (the guard '
     'cave\'s slot 38 accepts 0x162 too), over Lucario\'s 87ba777c; the text grows to here'),
    ('got_hit', 0x04C1C000, 0x04C1F000, 'tools/got_hit_cave.py',
     'Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset (was this object hit: body, armour, shield, counter, invincible, '
     'intangible, grabbed; by what and by whom): the damage reaction, the hurt records, the shield event, the pair '
     'pass, the status change, the motion step and the set-up hooked; over GigaMac v27\'s 7ff4603c; the text grows '
     'to here (its two trampolines 0x037EE510 / 0x037EE514 in the Havok cave\'s zero run)'),
    ('motion_trail', 0x04C1F000, 0x04C21000, 'tools/motion_trail_cave.py',
     'Motion_Get\'s new targets (13 the owner, 100 + N this object\'s article N, 200 + N the owner\'s) and Trail_Start / '
     'Trail_Stop (persistent trails by ID): Motion_Get\'s handler-table word, the trail create / key loops, the '
     'EffectModule end-all 0x02C28550 (mflr r0 -> b mt_emend, which replays it from 0x02C28554), '
     'the frame tick and the set-up hooked; over got_hit\'s be400445; the text grows to here (its trampoline '
     '0x037EE518, next to got_hit\'s 0x037EE510 / 0x037EE514 in the Havok cave\'s zero run)'),
    ('power_mul', 0x04C21000, 0x04C22000, 'tools/power_mul_cave.py',
     'attack-power multipliers (user variables 0x3F8 - 0x3FC: the AttackModule\'s power_mul / a status-scoped one / '
     'power_mul_5th / reaction_mul / reaction_mul_3rd, Ultimate\'s set_power_mul family) on hv_var\'s chain, the '
     'status-scoped one reset at the fighter\'s status change (STATUS_AT, chained in front of got_hit\'s); over '
     'motion_trail\'s 6aedc74c chain (Incineroar v2\'s bb57c70e); the text grows to here'),
    ('gaogaen_rope', 0x04C22000, 0x04C24000, 'tools/gaogaen_rope_cave.py',
     'Incineroar\'s rope article (weapon kind 0x1AA, a copy of Mario\'s fireball: Alolan Whip\'s ropes) through '
     'tools/weapon_expand_append.py: its per-kind table entries, descriptor copy / cases, singleton, static param '
     'getter and his own article list (exe_chain.py step gaogaen_rope, Incineroar v8; tables and code only)'),
    ('kirby_copy_more', 0x04C24000, 0x04C25000, 'tools/kirby_copy_more_cave.py',
     'Kirby copies Incineroar (0x43) as Bowser\'s copy: one more row in gigamac_copy\'s copy list, his motion folder / '
     'hat names chained in front of kirby_cem_copy\'s stubs (kirby_copies_v1, on Incineroar v3\'s 4edb0479; '
     '0x04C22000 - 0x04C24000 left for the Incineroar ropes cave); the text grows to here'),
    ('acmd_vars', 0x04C25000, 0x04C28000, 'tools/acmd_vars_cave.py',
     'variables in the number fields of the effect, speed, motion-rate, position / rotation and the mod\'s own ACMD '
     'commands (exe_chain.py step acmd_vars, acmd_vars v1): the interpreter\'s handler call 0x02BEE854 (`mtctr r0` -> '
     'trampoline 0x037EE504, back by 0x037EE500), the motion step\'s FRAME_HOOK and WM_RESET chains (trampoline 0x037EE508): code, the '
     'command descriptors, the FOLLOW table at the end (writable: the snapshot\'s cave range runs to the text end); '
     'the text grows to here'),
    ('trail_guard', 0x04C28000, 0x04C29000, 'tools/trail_guard_cave.py',
     'trail_guard v1 (exe_chain.py step trail_guard): the trail manager\'s four vertex locks checked (the sword / tube '
     'draws\' bctrl -> b a check that goes to the draw\'s epilogue on 0) and a cap on live trails at the manager\'s '
     'create 0x032F9128 (12 per object, 48 in all; the oldest killed, motion_trail\'s last): code only (no writable '
     'data); the text grows to here'),
    ('line_guard', 0x04C29000, 0x04C2A000, 'tools/line_guard_cave.py',
     'line_guard v1 (exe_chain.py step line_guard, after trail_guard 0x04C28000 - 0x04C29000): line_test\'s ray call only on '
     'a GroundModule with the game\'s full ray check (lt_core\'s bctrl -> bl lg_ray), and acmd_ext\'s accessor cache '
     'cleared of a dead object\'s WorkModule at a new object\'s set-up (WM_RESET -> trampoline 0x037EE50C -> lg_wmr): '
     'code only (no writable data); the text grows to here'),
    ('kind_spill', 0x04C2A000, 0x04C2C000, 'tools/yuya_cave.py',
     'kind_expand.py\'s cave past 0x04BAD800 (kind_expand.SPILL, kind_expand_incremental.py --spill): with ten kinds '
     '(Yuya, 0x4A) its tail cases, switch and sound-name tables move here, clear of costume_group / sound_alias / '
     'kirby_copy_pool in its old tail (exe_chain.py step yuya); descriptor copies stay below 0x04BAD800; the text grows '
     'to here'),
    ('yuya_weapons', 0x04C2C000, 0x04C2D000, 'tools/yuya_cave.py',
     'Yuya\'s weapon kind 0x1AB (his own tico, a copy of Rosalina\'s Luma, article 0) through '
     'tools/weapon_expand_append.py: its per-kind table entries, descriptor copy / cases, singleton and his article '
     'list (exe_chain.py step yuya); the text grows to here'),
    ('world_stop', 0x04C2D000, 0x04C2E000, 'tools/world_stop_cave.py',
     'World_Stop(Frames, Keep) (exe_chain.py step world_stop, after yuya_motions: Yuya\'s Stand Rush pause): chained in '
     'front of Supamario\'s fill / step / post hooks, the weapon update / second update, the clear-all chain\'s end and '
     'the command tables\' fallbacks; trampolines 0x037EE4E0 - 0x037EE4F4 (the Havok cave\'s zero run); wst_data '
     'writable (inside the snapshot\'s cave range)'),
    ('yuya_motions', 0x04C2E000, 0x04C34000, 'tools/yuya_motion_cave.py',
     'Yuya\'s new motion slots (exe_chain.py step yuya_motions, after jojo_series): kind 0x4A\'s main table (0x253 + '
     'his Stand-on motions; written at run time by 0x02EA9008, inside the snapshot\'s cave range), its part list and '
     'grown part tables, and tico 0x1AB\'s entries (121 + Highway Star\'s paired motions; static); the text grows to '
     'here'),
    ('yuya_stats', 0x04C34000, 0x04C35000, 'tools/yuya_stats_cave.py',
     'Yuya\'s Stand-on stats (exe_chain.py step yuya_stats, after world_stop): the fighters\' get_float head 0x02F1DBE4 '
     'answers his movement stats from his vl special_n (m12) while his VAR_24 (Stand) is on; code only (no writable '
     'data); the text grows to here'),
    ('team_vars', 0x04C35000, 0x04C36000, 'tools/team_vars_cave.py',
     'TEAM_OF (exe_chain.py step team_vars, after yuya_stats): the read-only variables 0x0F000510 + target, another '
     'fighter\'s TeamModule team id, on position_vars\' get_float path for IDs past 0x400 (in front of costume_group); '
     'their writes dropped on the set_float path; code only (no writable data); the text grows to here'),
    ('yuya_drain_hud', 0x04C36000, 0x04C37000, 'tools/yuya_drain_hud_cave.py',
     'Yuya\'s drain on the damage panels (exe_chain.py step yuya_drain_hud, after team_vars): the panel update chain '
     'under Mewtwo\'s hook (yd_panel_hook): ASBR\'s absorb effect as one ribbon from the drained fighter\'s percent to '
     'Yuya\'s, the victim\'s "+0.8%" and Yuya\'s gray health, from his VAR_16 - VAR_19; its atoms and debug tables in .bss '
     '(inside the rollback snapshot\'s range); the text grows to here'),
    ('yuya_motions2', 0x04C37000, 0x04C3D000, 'tools/yuya_motion_cave.py --stage 2',
     'Yuya\'s follow-up motion slots (exe_chain.py step yuya_motions2, after yuya_drain_hud; bug 1216 G1 / G7): kind '
     '0x4A\'s main table again (stage 1\'s 0x265 + StandOnSpecialNHit / StandOnAttackDashHit; written at run time by '
     '0x02EA9008, inside the snapshot\'s cave range), its part list and part tables, tico 0x1AB\'s entries (148 + '
     'HsSpecialNHit / HsAttackDashHit; static); stage 1\'s tables stay where they are, unused; the text grows to here'),
    ('yuya_motions3', 0x04C3D000, 0x04C43000, 'tools/yuya_motion_cave.py --stage 3',
     'Yuya\'s borrowed moves\' motion slots (exe_chain.py step yuya_motions3, after yuya_motions2; fighters/yuya/README.md '
     '"Borrowed moves"): kind 0x4A\'s main table again (stage 2\'s 0x267 + StandOnAttackHi3 / StandOnAttackHi4 / '
     'StandOnAttackAirB, the move flag 0x4 on AttackS3 / AttackHi3; written at run time by 0x02EA9008, inside the '
     'snapshot\'s cave range), its part list and part tables, tico 0x1AB\'s 150 entries (copied, none new; static); stage '
     '2\'s tables stay where they are, unused; the text grows to here'),
]
# regions a cave held in an executable already shipped, before it moved (name, lo, hi): its builder looks for its old
# copy there too, and zeroes it (none has moved yet)
RETIRED = []


def check():
    last = 0
    names = set()
    for name, lo, hi, _o, _w in REGIONS:
        assert name not in names, 'region %s twice' % name
        names.add(name)
        assert lo < hi and lo % 4 == 0 and hi % 4 == 0, 'region %s 0x%08X - 0x%08X' % (name, lo, hi)
        assert lo >= last, 'region %s (0x%08X) overlaps the one before it (to 0x%08X)' % (name, lo, last)
        last = hi
    for name, lo, hi in RETIRED:
        assert name in names and lo < hi, name


check()


def span(name):
    """(lo, hi) of a region"""
    for n, lo, hi, _o, _w in REGIONS:
        if n == name:
            return lo, hi
    raise KeyError(name)


def homes(name):
    """every (lo, hi) the region has had: the current one first, then the retired ones"""
    return [span(name)] + [(lo, hi) for n, lo, hi in RETIRED if n == name]


def region_of(a):
    for n, lo, hi, _o, _w in REGIONS:
        if lo <= a < hi:
            return n
    return None


def text_end():
    """the end of the last region: the text region every full build grows to"""
    return REGIONS[-1][2]


def grow_args(end):
    return ['textregion:0x%X' % (end - TEXT_BASE), 'grow:0x%08X' % end]


class View:
    """an executable (kind_expand.Image) seen with `words` (address -> u32) written over it, and the `zero` spans
    ((lo, hi), ...) reading 0 (an address past its sections there reads 0 too, as a grown text would). Reads through
    w / h / b / blob / cstr; everything else (relocs, text_end, mem, path) is the executable's."""

    def __init__(self, img, words=None, zero=()):
        self.img = img
        self.words = dict(words or {})
        self.zero = list(zero)

    def _zeroed(self, a):
        return any(lo <= a < hi for lo, hi in self.zero)

    def w(self, a):
        if not a & 3:
            if a in self.words:
                return self.words[a]
            if self.zero and self._zeroed(a):
                return 0
            try:
                return self.img.w(a)
            except KeyError:
                pass
        return struct.unpack('>I', self.blob(a, 4))[0]

    def blob(self, a, n):
        try:
            data = bytearray(self.img.blob(a, n))
        except KeyError:
            covered = all(self._zeroed(x) or (x & ~3) in self.words for x in range(a, a + n))
            if not covered:
                raise
            data = bytearray(n)
        for x in range(a & ~3, a + n, 4):
            if x in self.words:
                v = struct.pack('>I', self.words[x])
            elif self._zeroed(x):
                v = b'\0' * 4
            else:
                continue
            for i in range(4):
                if a <= x + i < a + n:
                    data[x + i - a] = v[i]
        return bytes(data)

    def h(self, a):
        return struct.unpack('>H', self.blob(a, 2))[0]

    def b(self, a):
        return self.blob(a, 1)[0]

    def cstr(self, a):
        out = b''
        while True:
            c = self.blob(a + len(out), 1)
            if c == b'\0':
                return out.decode('latin1')
            out += c

    def __getattr__(self, n):
        return getattr(self.img, n)


def first_call(img, fn, words=32):
    """the target of a hook's first call: a `bl`, or `lis rX / ori (addi) rX / mtctr rX / bctrl` (a far call); None if
    none"""
    for i in range(words):
        a = fn + 4 * i
        try:
            x = img.w(a)
        except KeyError:
            return None
        if x >> 26 == 18 and x & 3 == 1:
            off = x & 0x3FFFFFC
            return a + (off - 0x4000000 if off & 0x2000000 else off)
        if x >> 26 == 15 and (x >> 16) & 0x1F == 0:                     # lis rX, hi
            r = (x >> 21) & 0x1F
            try:
                o, m, c = img.w(a + 4), img.w(a + 8), img.w(a + 12)
            except KeyError:
                return None
            if o >> 26 in (24, 14) and (o >> 21) & 0x1F == r and (o >> 16) & 0x1F == r and \
                    m == (0x7C0903A6 | (r << 21)) and c == 0x4E800421:  # ori / addi rX, rX, lo; mtctr rX; bctrl
                lo = o & 0xFFFF
                if o >> 26 == 14 and lo & 0x8000:
                    lo -= 0x10000
                return (((x & 0xFFFF) << 16) + lo) & 0xFFFFFFFF
    return None


def panel_chain(img, limit=16):
    """the damage panel's update chain: [(region name or 'game', the hook's address)], outermost first, ending with the
    game's update. A Mewtwo hook's next update is its header's; any other hook's is its first call."""
    import mewtwo_cave as M
    out = []
    v = img.w(PANEL_VT)
    for _ in range(limit):
        if v == GAME_UPDATE:
            out.append(('game', v))
            return out
        home = M.home_of(img, v)
        if home:
            out.append(('mewtwo', v))
            v = img.w(home[0] + 8)
            continue
        name = region_of(v) or ('trait_badge' if v == 0x04B84000 else 'other')
        out.append(('cementoss' if name.startswith('cementoss') else name, v))
        nxt = first_call(img, v)
        if nxt is None:
            return out
        v = nxt
    raise AssertionError('the panel chain does not end: %s' % ['%s 0x%08X' % x for x in out])


def chain_names(img):
    return [n for n, _a in panel_chain(img)]


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--chain':
        import kind_expand as K
        for n, a in panel_chain(K.Image(sys.argv[2])):
            print('0x%08X %s' % (a, n))
        return
    for name, lo, hi, owner, what in REGIONS:
        print('0x%08X - 0x%08X %-15s %s: %s' % (lo, hi, name, owner, what))
    print('text end 0x%08X (textregion:0x%X)' % (text_end(), text_end() - TEXT_BASE))


if __name__ == '__main__':
    sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
    main()
