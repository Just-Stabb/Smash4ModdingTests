# Weapon (article) kind expansion: new projectiles for new fighters

Goal: a new fighter kind (first: Supamario, kind `0x41`, docs/kind-expansion.md) gets weapon kinds
of its own (`0x185` and up), so its projectiles load from its own folder
(`fighter/supamario/model|motion/<article>/`, `script/animcmd/weapon/<article>/`,
`script/msc/<article>/`) and can be changed without touching Mario's. First milestone: copies of
Mario's six weapon kinds (0 fireball, 1 mantle, 2 pump, 3 pumpwater, 4 hugeflame, 5 dokan) owned by
"supamario", their ACMD on Supamario's effect banks (`0x341` / `0x441`).

Scoping (static analysis of `cross_f.rpx`, nothing patched yet):
- [weapon-expansion-code.md](weapon-expansion-code.md): tables, switches, descriptors, the plan.
- [weapon-expansion-ram.md](weapon-expansion-ram.md): RAM structures (none to grow found), data files,
  id rewrites, `add_fighter.py` changes.

## How it fits together

- A fighter's descriptor `+8` -> `{entries, count}`: its **article list**, 16 bytes per article id
  (`{weapon kind (bit 31 special), max count, callback, extra}`; Mario's at `0x1013B1DC`: fireball 5,
  mantle 1, pump 1, hugeflame 1, dokan 1). Scripts and native code use the local article id, so
  Supamario's MSC / ACMD need no change if its own list keeps Mario's order. Pumpwater is the pump's
  sub-article (the pump's weapon descriptor `+0x14`). `kind_expand.py`'s copy of Mario's descriptor
  for kind `0x41` points at Mario's list today; pointing it at a new list is data only.
- A **weapon descriptor** per kind (switch `0x0320D934`): `+8` motion info, `+0x14` sub-articles,
  `+0x18` get_param (reads the owner's vl slot at a fixed offset: Mario's fireball `[mgr+0x1128]`),
  `+0x1C` the kind.
- **Files**: the path builders `0x030BC8E4` / `0x030BCB10` take the owner / name / folder from four
  389-pointer tables (root `0x104189DC`, owner `0x10418FF0`, name `0x10419604`, folder `0x10419C18`;
  contiguous, so they move to the cave). Resources are keyed `kind * 0x29 + n` in a refcounted map:
  no array to grow.
- **Static info**: u32 `0x1018A1D4`, u8 `0x1018A7E8`, u16 flags `0x1018A970` (12 unbounded accessors).
- **13 switches** on the kind (`cmplwi 0x184`): the descriptor getter, a per-kind singleton getter,
  and 11 weapon virtual methods (vtable `0x100F7A90`-`0x100F7B8C`) whose new-kind cases go to their
  base's.
- **Effects**: weapon ACMD effect ids name the owner fighter's bank (`0x3KK` / `0x4KK`), not the
  weapon kind: copies get `0x303` -> `0x341`, `0x403` -> `0x441` (fireball 8, pump 13, pumpwater 8,
  hugeflame 1 ids).
- **Params**: Supamario's vl file already has Mario's weapon blocks at the same offsets; copies of
  the get_param / accessors (`0x031B21CC`, `0x031B21FC`, `0x031B2A80`, `0x02B1A5C4`, `0x02B1A088`)
  pointed at kind `0x41`'s slot (manager `+0x26B4`) give the new weapons their own params.

## Plan (capacity e.g. 0x1C0)

1. Executable (`tools/weapon_expand.py`, driven by a `weapons` map in `tools/extra_kinds.json`):
   relocate the 4 name tables + 3 static tables to the cave (27 relocation pairs moved, the bound at
   `0x0320E5AC` raised); the descriptor / singleton getters extended past their `bgt`; the 11 method
   switches' bound-and-dispatch replaced by far jumps to a cave stub sending new kinds to their base's
   case; per new kind a writable descriptor copy (`+0x1C` = kind, own motion info, remapped
   sub-articles, optionally its own get_param); Supamario's article list set in kind_expand's
   descriptor copy. Estimated ~105 in-place words, ~200 cave words, ~11 KB data. Unicorn tests as
   for kind_expand.
2. Data (`add_fighter.py`): copy the article folders into `fighter/<new>/` (names unchanged), rewrite
   effect ids in `script/animcmd/weapon/*` too, log the weapon kinds.
3. Then `base_effects_cave.py` is no longer needed for a kind whose weapons are its own.

Open risks: native code testing specific weapon kinds inline (copies fail such checks: needs a
data-flow scan), the article callbacks reading the owner's specializer (fine while Supamario uses
Mario's), writable descriptors in the grown code space on a real console, two article sets (Mario +
Supamario) in one match sharing fixed load pools, CPU projectile handling by kind.

## Built (unicorn-tested, not yet run in game)

`tools/weapon_expand.py` (records' `weapons` maps in `tools/extra_kinds.json`, `weapon_capacity`
0x1C0): Supamario's weapons `0x185`-`0x18A` = Mario's fireball, mantle, pump, pumpwater, hugeflame,
dokan, owner "supamario". Cave `0x04B8C000`-`0x04B8F804` (now `0x04BB0000`-`0x04BB8000`: with Hero's articles the old one, up to `0x04B92000`, ran into acmd_ext_cave.py's code at `0x04B90000`): Supamario's article list first (Mario's
order; `kind_expand.py` sets its descriptor copy's `+8` to it via `weapon_expand.article_lists()`),
the 4 name tables and 3 static tables with 0x1C0 entries (27 HA/LO pairs repointed, the `0x0320E5AC`
bound raised), the 13 switches' bounds raised in place (and `0x02B83B84` / `0x02B83C74`) with a far
jump after each `bgt` (its temp register one the original writes there) to a stub that dispatches old
kinds as before and a new kind as its base (the descriptor getter returns the new kind's own
descriptor), per new kind a descriptor copy (`+0x1C` = kind, own motion info, the pump's sub-article
remapped to `0x188`) and param getter copies reading Supamario's vl slot (`+0x26B4`: fireball x2, pump,
pumpwater, hugeflame). 122 words in place, 80 relocations moved. `weapon_expand_test.py`: 78 checks
(every switch for every kind 0-0x1C0+, descriptors, sub-articles, param getters, the 14 table
accessors, the path builders building `fighter/supamario/...`, the article list, no overlap).
Inline weapon-kind checks: none found (12 candidates in weapon / Mario code, all count / null tests or
a param-type switch; a heuristic scan).

`add_fighter.py`: a record with `weapons` copies those articles' folders (names unchanged) and moves
their weapon ACMD effect ids to the new kind's banks (fireball 8, pump 13, pumpwater 8, hugeflame 1).

Kept: `base_effects_cave.py` (Mario's native code may still call effects by Mario's bank; set
`"effects_base": false` once a game test shows nothing missing). Native per-kind code still reads
Mario's vl slot at fixed offsets; the copies' bound params are Supamario's.

Build: the eight scripts' outputs to `rpx_patch.py` (biome_select, monster_roll, trait_badge,
kind_expand, base_effects, base_customs, series, weapon_expand).

## First game test (user's Cemu log): the module rows

Supamario crashed in a match: Cemu stopped in the recompiler running `0x02BE5E4C` (an ACMD command
handler), called from `0x02BCB5D4`, with r8 = `0xAA30` = `0x185 * 0x70`. `0x02BCB42C(object, kind)`
(from `0x02BCB964`, an article's set-up, kind = descriptor `+0x4C`) builds the article's modules
from its kind's row of 28 constructors, table `0x103464A8` (0x70 a row, 389 rows), with no bound. Row
`0x185` is past the table, in the next one (whose rows also look like constructor rows: a scan for
389-row tables misses it), so the fireball's set-up called a wrong function. The table's only
reference is that `mulli r8, r30, 0x70` / `addis r30, r8, 0x1034` / `lwzu r10, 0x64A8(r30)`;
`weapon_expand.py` now replaces the `mulli` (`MODULE_ROW`) with a call to a stub that swaps a new kind
for its base (the base-kind table) first. `weapon_expand_test.py`: every kind 0-0x1C0 gets the row
unpatched code gives it (a new kind its base's); kind 0x185 = row 0 (`0x103464A8`). The check fails
on the previous build (rows past the table) and passes on this one.

User afterwards: that crashing build was also missing Supamario's parameters and other files, which
they had forgotten to add (adding them fixed their crash). The out-of-table read above is real for
kind 0x185 on any build without this fix (the unpatched code indexes the table with the kind
unconditionally), so the fix stays; whether the fireball runs on an older RPX with the files in
place would tell whether something else gates that path.

**In game (user, Minecraft World v18i's RPX with the fix and Supamario's files): every special works**
(fireball, cape, F.L.U.D.D. and up special).

Still possible: other per-kind data indexed without a bound, met further into a match. A crash log
with a different address would show the next one.

## Brand-new articles: their own hit method and more motions (Supamario's Kamehameha)

A record's `weapons` entry `{"kind", "base", "max"}` makes a brand-new article (a copy of the base
kind under its own name and folders; kamehameha `0x18B` = a fireball copy, Supamario's article 5).
Two more options for it:

- **`"on_hit": N`.** The base weapon class calls the kind's singleton (`0x03210C30(kind)`, a static
  `{vtable, vtable 2}` in `.bss` set by a static initializer: the fireball's `0x1056AA00` =
  `{0x10179298, 0x101791BC}`) at vtable `+0xAC` with `(singleton, weapon, result bits)` when its
  attack connects or is clanked / reflected. The fireball's `+0xAC` is the default `0x0320EE2C`:
  bits `0x13` remove the weapon (`+0x1E14` / `+0x1E18`), `0x4` removes it unless byte `+0x46`,
  `0x8` the reflect / absorb checks (Mii Gunner's flame pillar overrides it the same way:
  `docs/miigunner-flame-pillar.md`). With `on_hit`, the kind gets its own singleton in the cave:
  the base's vtable copied (`{0, fn}` pairs) with `+0xAC` = a method that, on bits `0x13` (the
  default's remove bits; test 13: with `0x3` only, a beam fired point-blank vanished), asks the
  StatusModule (`[[weapon+0x28]+0x20]`, vt `+0x8C` status, vt `+0x2C(N)` change) for status N
  unless it is N or more already, and returns 0 (not removed); other bits go to the base's method.
  The singleton getter's cave stub returns it for that kind (`singleton cases` table). The base's
  vtable 2 and its other methods are shared (the fireball's set-up stores the base singleton's
  `+4`: its vtable 2, the same).
- **`"motions": N`.** Its motion info copy gets N entries (the base's, the last repeated: every
  slot plays the base's animation), so its `motion.mtable` can name N scripts. **Not working in
  game as far as test 10 shows:** the Kamehameha's finish in slots 4-6 never played (the beam never
  ended). Not used now; slots past the base's count likely need more than the motion info. (Since then Sephiroth's flash,
  dein's 8 -> 12, plays its slots 8 - 11 in game; Byleth v15 grows his whip's, an already built copy's, in a cave of its
  own: `tools/master_whip_motion_cave.py`, docs/native-notes.md "Whip motion table".)

`weapon_expand_test.py` also checks: the getter returns the own singleton; it is {the copy, the
base's vtable 2}; the copy differs from the base's only at `+0xAC`; the hit method against a fake
StatusModule (statuses below / at / above N, bits 1 / 2 / 3 / 0x11 / 4 / 8 / 0x10); the motion info
copies (count, entries).

## The custom number past the param vector (multi-instance bugs v1)

A weapon's custom number (its init block `+0x5C`, copied from the owner's custom slot int `0x10000048` /
`0x10000049`: docs/native-notes.md "Weapon custom number") also picks its param block: the descriptor's `+0x18`
getter returns vector data + custom x entry size with no bound (`0x02BCC3BC` copies that block into the weapon,
`+0x1A5C`). The vl weapon vectors hold 4 entries (custom 0-3; `{element fn, entry size, count, data, flag}`, the count
at data - 4). Hero's MSC put his player slot in the number (Whack / Thwack: level + 4 x slot): for P2 and later it
was 4 / 5 and the weapon was bound to the heap after Robin's Thunder vector; only a P1 Hero's Whack / Thwack ever
appeared (user). Robin's Thunder's native code also indexes a 4-entry table by the number (`0x031DDBA4`: the motion
names `Bound`, `Bound_C2`-`_C4` at `0x10420928`, a null past them).
- `weapon_expand.py` `CUSTOM_CLAMP` (default on): every getter copy that indexes a vector by the custom number gets,
  right after its vl struct load, `lwz r11, data - 4(rV); cmplw r4, r11; blt ok; clrlwi r4, r4, 30; cmplw r4, r11;
  blt ok; li r4, 0` (7 words; 25 getters, the cave now ends at `0x04BB7E90`, `0x170` bytes before Smash Run's
  `0x04BB8000`). The MSC still sees the full number (the weapon's int `0x10000005` is the init block's).
- `weapon_expand_test.py`: every getter copy with customs 0-5, 8, 9, 29, 33 against a count-4 vector: within it
  (custom & 3); the base's getters read past it (0xB0, 0xDC, 0x160 for the fireball's 4, 5, 8).
- Hero's Whack / Thwack pass the level only now; the deathball finds his slot itself (shot.c `sh_find_owner`: the
  fighter of his kind nearest to where it was made, his hand).
- `port_check` X4 (an unclamped getter in the install's executable: ERROR), W10 (a slot worked into a custom number in
  the fighter's MSC: an ERROR since Kirby's Hero copy fix v4, after Hero's Magic Burst past P1 never appeared).

## Inline kind compares in the base fighter's code (multi-instance bugs v2)

A base fighter's specializer can handle an article event by the article's kind: `bl 0x02BEF5F4` (the object's
category) `cmp 1` (a weapon), then `bl 0x02BEF604` (its kind) `cmpwi r3, K`. A copy of K has another number and never
matched. Two in the game (a scan of every `bl 0x02BEF604` followed by a compare with a base kind of a copy, the
weapon category tested in the 12 words before, a cr0 branch after):
- Zelda's +0x13C (`0x02F979EC`, compare `0x02F97A40`, kind 0x26 Phantom): kills the Phantom's alarm on her hand
  (PtcZeldaPhantomAlarm `0x3100021`, endless emitters, played on bone 0x11 by the Phantom's article-list extra
  `0x02F97F0C`, its handle at int-array `+0x20C`, its sound at `+0x210`) when the Phantom ends. Sephiroth's Phantom
  (0x19B) never matched: the purple glow stayed at his hand after every release (user's clip).
- Mario's (`0x02F1A8B0`, kind 4: the Mario Finale article) calls `0x02E165EC` when it ends: Supamario's copy (0x189)
  never did (not reported; matched now).
`weapon_expand.py` `kind_compares` (default): each such compare becomes a branch to a stub `cmp K; beq.far back;
cmp copy; ...; b back` (eq for K and every copy). 2 stubs, 0x28 bytes; the cave ends at `0x04BB7EB8`.
`weapon_expand_test.py` runs each compare on both executables with K, its copies and others (unpatched: only K).
`port_check` X5 lists any still plain in an install's executable. Not covered: compares without the weapon-category
test before them (other fighters' reflect / absorb lists naming 0x22 / 0x26: they treat the copies as other kinds).

## Adding kinds to a built executable (`tools/weapon_expand_append.py`, Byleth / exe_v46q)

weapon_expand.py builds its cave from an un-grown base RPX in one pass, and its cave is full (exe_v46p: 0x04BB7EB8 of
0x04BB8000). `weapon_expand_append.py EXE OLD_SPEC NEW_SPEC ARGS` adds the NEW spec's new kinds into what is there: their
entries in the 7 per-kind tables (each found by its first 0x185 entries), descriptor copies / cases / getter copies,
base-kinds entries, kind-compare stubs (bases with no copies before), the new fighter's article list and kind_expand's
descriptor +8 (with `kind_expand_incremental.py build ... --list KIND=ADDR`), in 0x04B9C000-0x04B9D000. `test PATCHED
EXE OLD NEW` runs weapon_expand_test.py over every kind with the layout read from the executable.

## Greninja's clone (kind 0x1A1, exe_v46z_gk1)

Not a new fighter's article: Greninja (vanilla kind 0x30) gets a brand-new article kind **0x1A1** ("clone", base
bunshin 0xFE, own module row, own singleton, his 668 body motions) written into this cave's tables by
`tools/gekkouga_clone_cave.py` (docs/native-notes.md "Greninja's clones"), and his own article list through a copy of
his fighter descriptor. The next appended kind starts at **0x1A2** (weapon_expand_append.py asserts a kind is unused).

## Incineroar's ropes (kind 0x1AA, exe chain step `gaogaen_rope`)

Incineroar (kind 0x43, Bowser's descriptor copy) had no article list of his own; `tools/gaogaen_rope_cave.py`
(`tools/exe_chain.py` step `gaogaen_rope`, region `gaogaen_rope` 0x04C22000-0x04C24000 in `tools/exe_layout.py`) runs
`weapon_expand_append.build` with his record's `weapons.rope` (tools/extra_kinds.json: base mario/fireball, max 1, the
four anims FitGaogaenRopeAppear / Wait / Bend / End) and points his descriptor +8 at a new list [Bowser's breath 0x5F,
the rope 0x1AA]: the rope is his **article 1** (`ArticleModule(0x2710, 1)`). Tables and data only, every word inside the
rollback snapshot's cave range; no code word moves (fighters/gaogaen/README.md "v8"). Kinds used so far run to
0x1AA: the next appended kind is **0x1AB**.
