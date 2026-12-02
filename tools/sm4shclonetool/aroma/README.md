# Sm4shCloneTool Aroma plugin

A Wii U plugin (Aroma, WUPS 0.8.1) that applies a Sm4shCloneTool clone patch to Super Smash Bros. for Wii U in memory
when the game starts, so the console runs the game's **own, unmodified cross_f.rpx**. One plugin binary works for every
clone set: the clones are in the patch file the tool writes (`--exe-output aroma`, or "Aroma plugin patch file" in the
window).

**2.4's plugin has not been run on a console yet.** What was checked, and how, is at the end of this file. (1.5 - 2.1
shipped a plugin that Aroma refused, "Failed to load plugin": see "When Aroma does not load it". 2.2.1's loaded on a
Wii U and refused to patch, "the plugin's memory (0x8...) is out of the game's branches' reach": see "2.3: the hooks
through FunctionPatcher". 2.3.x's loaded and found none of the game's words where Cemu has them: see "2.4: where the
console puts the game".)

## 2.12: the same plugin

2.12 adds a 4 KB `stage_forms` part after the stage enemies part when a stage clone has a form schedule (the `kinds`
part then moves 4 KB more: the patch file says where; without one nothing moves) and two `bl` hooks in the generic
stage (`0x02D1CFD4` in its update, `0x02D1A6B8` in its constructor: r11 / ctr dead at both, the meta's liveness proof).
The file format is still 3 and the plugin's code is unchanged; the `.wps` was rebuilt only for its version (`v2.12.0` in
its meta: the same length, recompressed in its place, the CRC table's entry updated). The part's code (its `fm_tick`,
which after a record switch calls `0x03141FCC` to hand the record's boxes to the camera manager, a relative `bl` past
`0x03000000` like its three lvd calls) is made at build time and carried by the patch file, not the plugin.

## 2.11: the same plugin

2.11 adds a 4 KB `stage_enemies` part after the stage gimmicks part when a stage clone has enemy spawns (the `kinds`
part then moves 4 KB more: the patch file says where; without enemy spawns nothing moves) and six branch hooks in the
enemy manager's code (`0x02D9E2DC`, `0x02D99FF8`, `0x02D9A4D4`, `0x02D9A568`, `0x02D9B6C4`, `0x02D9B6F8`), each a plain
`b` / `bl` into the part as the earlier ones. The file format is still 3 and the plugin's code is unchanged; the `.wps`
was rebuilt only for its version (`v2.11.0` in its meta: the same length, recompressed in its place at the same size,
the CRC table's entry updated).

## 2.10: the same plugin

2.10 grows the stage gimmicks part to 16 KB (the stage logic interpreter at its `+0x2800`; the `kinds` part moves 4 KB
more: the patch file says where); no new hook (2.9's tick and setup hooks reach it through two changed words of the
part); its two calls below `0x03000000` (the battle's random numbers `0x02AB9AA8`, the battle settings `0x02FFFF4C`) go
through ctr as declared game addresses. The file format is still 3 and the plugin's code is unchanged; the `.wps` was
rebuilt only for its version (`v2.10.0` in its meta, one character longer: the spare byte 2.9 left after it used;
recompressed in its place, the CRC table's entry updated).

## 2.9: the same plugin

2.9 grows the stage gimmicks part to 12 KB (the `kinds` part moves 4 KB: the patch file says where) and adds four
branch hooks (StageBaseCafe's destructor `0x02D1A72C`, the fighter's tornado status `0x02E5A044` / `0x02E5A6E0` /
`0x02E5A86C`), each through FunctionPatcher as before (r11 / ctr written before they are read after each: the meta's
liveness proof); its calls below `0x03000000` (Hyrule Castle 64's tornado classes) go through ctr as declared game
addresses. The file format is still 3 and the plugin's code is unchanged; the `.wps` was rebuilt only for its version
(`v2.9.0` in its meta: recompressed in its place, using the byte after it, the CRC table's entry updated).

## 2.8: the same plugin

2.8 adds the stage animations' events to the stage gimmicks part (in its 8 KB: no hook, no part moved; its calls are
all past `0x03000000`, relative as before) and rewrites its falling platform; the file format is still 3 and the
plugin's code is unchanged. The `.wps` was rebuilt only for its version (`v2.8.0` in its meta: the meta section
recompressed in its place, the CRC table's entry updated).

## 2.7: the same plugin

2.7 adds a hook to the stage gimmicks part (`0x02D1D0E8`, the generic stage's update's epilogue: the per-frame
hazards) and grows the part to 8 KB, its calls below `0x03000000` (Kongo Jungle 64's barrel class, the ground mover)
declared game addresses moved on a console like 2.4's; r11 / ctr proven dead at the new hook; the file format is still 3
and the plugin's code is unchanged. The `.wps` was rebuilt only for its version (`v2.7.0` in its meta).

## 2.6: the same plugin

2.6 adds a part to the patch (stage gimmicks: branch hooks at `0x0314279C` and `0x02D1CF64` and their code in the cave,
for projects with stage clones), made relocatable like every other part (its two calls below `0x03000000` are declared
game addresses, moved on a console like 2.4's); r11 / ctr proven dead at both hooks; the file format is still 3 and the
plugin's code is unchanged. The `.wps` was rebuilt only for its version (`v2.6.0` in its meta).

## 2.5: the same plugin

2.5 adds a part to the patch (stage motion: a call hook at `0x02D1CFDC` and its code in the cave, for projects with
stage clones), made relocatable like every other part; the file format is still 3 and the plugin's code is unchanged.
The `.wps` was rebuilt only for its version (`v2.5.0` in its meta); a 2.4 `.wps` applies 2.5 patch files too.

## 2.4: where the console puts the game

**Confirmed on a real Wii U (2026-11-29):** a project rebuilt with 2.4 and the 2.4 `.wps` patches the game and the
clones work on console (Aroma, title 0005000010144F00, update v304).

What 2.3.6's report from a Wii U showed (title 0005000010144F00, update v304, whose `cross_f.rpx` is the v288 file Cemu
runs): the game's code was mapped at 0x0C000000 - 0x0FFFFFFF, nothing at 0x02000000; the patch's original words were
found at 0x0C000000 + (address - 0x02000000), 52 of the first 64. A Wii U loads the executable's code at 0x0C000000 (the
top of the application's code area), not at the 0x02000000 the file is linked for (where Cemu loads it), and its
loader applies the file's relocation sections for the move: every word they name (an absolute address of the game's
code or data: R_PPC_ADDR32, ADDR16_LO / HI / HA) gets its target's new address. Of the first 64 words of the tests'
patch (the console's project had other clones), 12 are words of that kind: a `lis` / `addic` pair naming the code and
5 pairs naming the data. With the code moved by 0x0A000000 (a multiple of 64 KB) only the code's `lis` changes: 63
would match; with the data moved too by an amount that is not a multiple of 64 KB, 53. The console showed 52: the data
probably moved as well, and one more word differed (its project's first 64 words are not exactly the tests'). The
plugin assumes neither: it measures both moves.

What 2.4 does:

1. **The patch file says how each word moves** (format 3, below). For every game word the patch changes: its original
   as the loader relocates it (the game's own relocation of that word, read from the executable: its type, the code or
   the data, the target), and the new word's own game address, if it holds one; for the cave: every word that holds an
   address of the game. The tool finds those words by construction, not by their values: the tables, descriptors,
   vtables and code it copies from the game are traced by a second run of its generators on a copy of the game whose
   relocated words are moved (`sm4shclonetool/gamerel.py`: every word that comes out different is a copy of one, and
   how it changed says its kind); the addresses the generators make themselves (their constants, the switch tables they
   build from the game's branches, their jumps back into the game) are marked where they are made (`ppcasm.py`'s
   `NUMBER@ha` / `@h` / `@l` and `.addr`, `game_word`); the veneers' targets are known. A check over the whole patch
   then looks for any `lis` pair that builds an address in the game's sections and is none of these: the export stops
   if one is found (none is, for any of the tests' projects); the data words whose value merely falls in those ranges
   (byte tables, motion tables' hashes and flags) are counted in the meta, not moved.
2. **The plugin finds the game** when it starts (`s4ct_locate` in `src/patch_core.c`): a signature of 24 words of the
   game's code that no relocation touches (the first one's value occurs once in the whole code section) is looked for
   in the code area (0x01000000 - 0x0FFFFFFF, in 32-byte steps: the code section's alignment); it must be found at
   exactly one place, Cemu's 0x02000000 being one of the candidates like any other. That gives the code's move. Then 4
   + 8 `lis` / `addi` pairs of the game's code that the loader relocated, read where the code is: their values minus
   their targets give the code's move (must be the same) and the data's (all 8 the same); then 16 words of the data's
   constant text are checked where that puts the data. Any of these failing: nothing is patched, "the game's code was
   not found ..." / "... found at N places" / "the game's relocated words don't agree ...", with the report. If the
   game is not found at the start (not loaded yet), a thread looks again every 50 ms for up to 10 s.
3. **Everything moves with it**: each site's address (by the code's or the data's move), each original (compared as
   the loader relocated it), each new word's game address, the cave's game addresses, the hooks (FunctionPatcher's
   physical addresses at the moved sites; the `bl` hooks' stubs set lr to the moved site + 4). On Cemu both moves are 0
   and nothing changes. 2.3.3's restart (its own words accepted, the words put back at the game's end), 2.3.2's "both
   routes" message, the notifications and the report work as before, on the moved addresses.

The report (`sd:/wiiu/sm4shclonetool/report.txt`) adds where the game was found: the code's and the data's addresses
and moves, how often the signature's key and the whole signature were found, the probes and the data check, and the
words moved with the game (the originals checked, the game words written, the cave's), by kind.

A 2.3.x patch file (format 2, Cemu's addresses only) is refused: "the patch file is from Sm4shCloneTool 2.3: rebuild
it with Sm4shCloneTool 2.4 (or later)".

The other routes: **the patched cross_f.rpx** gets a relocation entry for each of its words with an address of the game
or of its code space (the code space is in the game's `.text`, so it moves with the code), in the relocation section
of the word's section, named relative to the same section symbols the game's own entries use; the file info's
`tempSize` (the loader's room for the relocation tables) grows by as much. The marker records both, so a later build
starts again from the game's own file. Its code space is still in the read-only code region on a console (see the main
README, "The patched rpx on a console"). **The Cemu graphic pack** is unchanged: Cemu loads the game at its link
addresses and applies a pack's addresses to the module as loaded.

## 2.3: the hooks through FunctionPatcher

What 2.1.1 - 2.2.1 assumed, and was wrong: that Aroma's plugin loader gives a plugin's `.bss` (where the code cave,
`sCave`, lives) memory from Aroma's module heap (`0x00800000`-`0x01000000`), which an absolute `ba` reaches from the
game's code. In WiiUPluginLoaderBackend (`PluginLinkInformationFactory.cpp`, `HeapMemoryFixedSize.cpp`) a plugin's
text pool and data pool are both `make_unique_nothrow<uint8_t[]>`, and the backend links with the memory mapping
module's allocator (`libmappedmemory.ld`): its memory is at effective addresses from `0x80000000`. The plugin's own code
runs from that kind of memory, so it is executable (and its `.bss` writable); but no 24-bit branch of the game reaches
it, so the plugin refused: "the plugin's memory (0x8...) is out of the game's branches' reach".

What 2.3 does instead, the way Aroma means a plugin to patch code: **every hook into the cave goes through Aroma's
FunctionPatcher module** (`homebrew_functionpatcher`, one of Aroma's base modules). For each hook (a `b` / `bl` of the
game into the cave, the `rel24` sites) the plugin adds a patch at that address (`FunctionPatcher_AddFunctionPatch`,
`REPLACE_BY_LIB_OR_ADDRESS` with `LIBRARY_OTHER`, the physical address from `OSEffectiveToPhysical`, every process),
whose replacement is in the plugin's memory:

- a `b` hook: the replacement is the cave target itself;
- a `bl` hook: a 16-byte stub the plugin puts past the cave: `lis r11, (hook + 4)@h / ori r11, r11, (hook + 4)@l /
  mtlr r11 / b target`. FunctionPatcher's patched word is a `ba` (no link), so the stub sets lr as the `bl` did.

FunctionPatcher writes `ba jump` at the hook, `jump` being its stub in its own jump heap (128 KB of its `.data`, in the
module area below `0x02000000`); for a replacement past `0x01FFFFFC` that stub is `lis r11 / ori r11 / mtctr r11 /
bctr` (FunctionPatcherModule `PatchedFunctionData.cpp`, `generateReplacementJump`, `FP_TARGET_PROCESS_ALL`). So a hook
clobbers **r11 and ctr** (no condition register, nothing else). The tool proves, when it makes the patch, that neither
is used at any hook (`patchset.far_hook_check`, with `ppcflow.py`, the liveness check the Cemu veneers already use):

- a `b` hook: r11 and ctr are written before they are read on every path from its target, through the cave and back
  into the game's code;
- a `bl` hook: the same from the hook itself, the cave code it calls followed as code (its `blr` returns after the
  hook), so neither a value the game left in r11 / ctr nor one the cave code was to keep reaches a read;
- else, a `b` hook on a function's first word (the game's word there is the prologue's `stwu r1, -N(r1)`, and the
  game's code calls that address with a `bl`): dead by the Wii U's EABI (r11 and ctr are volatile and carry no
  argument at a call). The path search alone can't prove it there when the function itself has a jump table (an
  indirect `bctr` counts as reading everything): the importer's fighter_param_vl unload hook (`0x02EA5D64`, made when
  an article is imported for another fighter's params). The hooks proven this way are listed in the meta
  (`far_hook_check.abi`).

A hook that fails stops the build (none does: 39 hooks, 18 `b` and 21 `bl`, for the tests' clone set; the one that
first failed, Kirby's copy-id hook at `0x033EC060`, jumps back into the game with `lis r12 / addi r12 / mtctr r12 /
bctr`, which the check now follows to its constant target instead of counting it as an unknown jump). The result is
in the patch's meta (`"far_hooks": 1`, `"far_hook_check"`) and the plugin reads it as the file's format: **format 2**.
The 2.3 plugin refuses a format 1 file (2.2.x's: its hooks were never checked) with "the patch file is from
Sm4shCloneTool 2.2 or older: rebuild it with Sm4shCloneTool 2.3"; a 2.2.x plugin refuses a format 2 file ("update the
plugin").

The other words are written as before (through the kernel): the data words and `lis` / `addi` pairs that point into
the cave are full 32-bit addresses, which work at `0x8...`; the cave's calls and jumps back into the game were already
veneers (`lis / ori / mtctr / bctr`, absolute: they work from any address).

FunctionPatcher re-applies an address patch at every application start and every RPL load, whatever is at that address
by then. So the plugin **removes its hooks when the game ends** (`ON_APPLICATION_ENDS`; FunctionPatcher writes the
original words back) and when it is unloaded (`DEINITIALIZE_PLUGIN`), and adds them again at the game's next start: no
other title loaded at `0x02000000` is ever patched. (Not at `ON_RELEASE_FOREGROUND`: the HOME menu leaves the game
running, hooked.)

It is all or none: the original words are checked first (one mismatch: nothing written), the cave and its stubs are
copied into the plugin's memory, then the hooks are added (one refused by FunctionPatcher: every hook added is removed,
nothing of the game changed, "Aroma's FunctionPatcher refused the hook at ..."), then the other words written.

## Which Aroma

Aroma's plugin loader (WiiUPluginLoaderBackend) **v0.3.3 (May 2024) or later**: the plugin is built with WUPS 0.8.1,
which every loader since then accepts, the newest (v0.4.x, 2026) included. An older Aroma refuses it ("Incompatible
version"): update Aroma (its updater, or a fresh copy of the Aroma files on the SD card).

## Install

From a package built with the Aroma output, copy the contents of `INSTALL_TO_sd/` to the root of the SD card:

```
wiiu/environments/aroma/plugins/sm4shclonetool.wps     the plugin
wiiu/sm4shclonetool/0005000010144F00.patch             the project's patch (USA)
wiiu/sm4shclonetool/0005000010145000.patch             (EUR)
wiiu/sm4shclonetool/0005000010110E00.patch             (JPN)
```

and the clones' data files (`INSTALL_TO_data/`) as for any build (your mod's `content/patch/data`). Keep the game's own
`code/cross_f.rpx`: the plugin refuses a modified one. The game needs its last update (Cemu calls it v288; a console
can report the same update as v304: 2.2.1 accepts any update number whose code is v288's, see below).

At every start of Smash 4 the plugin shows a notification: "clone patch applied" or why it patched nothing.
(2.3.4) It also writes `sd:/wiiu/sm4shclonetool/report.txt` at every start: what it read, what it did, and when it
refused, which words of the game differ (the first 16 with their values).

**The update's number (2.2.1).** 2.1.1 - 2.2.0 refused to patch when the console's update title version was not 288
("the game's update is v304, the patch is for v288"). A console can report the same last update, the same
`cross_f.rpx` as Cemu's v288, as v304. The number is no longer checked: every word the patch changes is compared with
v288's original first (hundreds of words across the executable), so a different build is still refused, writing
nothing ("N word(s) of the game are not v288's ... update v304 is a different build, or another mod is installed").

## "N of M words not v288's ... a modified cross_f.rpx is in use"

The plugin compares every word it changes with the game's own `cross_f.rpx` first. When most of them differ (2.3.1
names it this way; 2.2.1 - 2.3.0 said "update v304 is a different build, or another mod"), the game is running a
modified executable: a mod's `code/cross_f.rpx`, for example through SDCafiine or a mod pack's code folder. Nothing is
written. Start the game with its own executable (turn that mod's code replacement off) to use the plugin. Messages
stay on screen for 20 seconds (2.3.1) and are also in Aroma's log.

## "N of M words not v288's" right after "clone patch applied"

(Fixed in 2.3.3.) Smash 4 restarts itself while booting, and the system can keep its code loaded across that restart:
2.3 - 2.3.2 took the hooks off at the game's end but left the other words in place, then refused its own words at the
next start. 2.3.3 accepts them ("clone patch applied again") and puts the game's words back at the game's end.

## "the clones are already in the game's executable ... not both"

(2.3.2) The tool's patched `cross_f.rpx` is the executable in use (for example loaded by SDCafiine from your SD card)
while the plugin is on too: the clones are already there. Use one route: the plugin with the game's own executable,
or the patched `cross_f.rpx` without the plugin (remove `sm4shclonetool.wps` or the patch file).

## When Aroma does not load it

Aroma says why it skipped a plugin in a notification at boot (and on its log, `udplogserver`). Read the end of the line:

- `Failed to load plugin: fs:/vol/external01/wiiu/environments/aroma/plugins/sm4shclonetool.wps. Incompatible version.`:
  the loader does not know the plugin's WUPS version. With 2.1.1's plugin (WUPS 0.8.1): Aroma is older than May 2024,
  update it. (1.5 - 2.1's plugin was WUPS 0.9.1: every loader older than April 2026 said this.)
- `Failed to load plugin: .../sm4shclonetool.wps` and nothing after it: the loader read the plugin's information but
  could not place it in memory or link it. 1.5 - 2.1's plugin always risked this: its code section asked for 256-byte
  alignment, which the loader's buffers (aligned to 64 bytes) only met by chance, and it was 1.1 MB of code. 2.1.1's
  asks for at most 64 and is about 90 KB of code; if it still happens, Aroma's plugin memory may be full (the plugin
  needs about 800 KB of it, the cave's 576 KB included): remove some plugins and try again.
- "Some plugins have been disabled to avoid potential crashes": the newest loaders (v0.4.0 on) disable plugins of WUPS
  0.7.1 - 0.9.0 built after January 2026 (newlib's "reent bug" of the wut of that time). 2.1.1's plugin is built with
  the May 2024 wut and carries that build date, so it is not one of them; if it was disabled anyway, enable it again in
  Aroma's config menu (L + down + minus).
- No message, but no "clone patch applied" either when Smash 4 starts: the plugin loaded but found no patch file (its
  log line: "no patch file for ..."), see Install.

## What it does

At each application start (`ON_APPLICATION_START`), for the running title only if it is Smash 4 (USA / EUR / JPN):

1. reads `sd:/wiiu/sm4shclonetool/<title id>.patch` (else `sm4sh.patch` in that folder);
2. (2.4) finds where the console put the game's code and data (above; not found: it looks again on a thread for up to
   10 s, then refuses);
3. checks the file: magic, format (3; 2 and 1 are 2.3's and 2.2's: "rebuild it"), CRC-32, the running title in its
   list (the update's title version, `MCP_GetTitleInfo` of `0005000E-...`, is read for the messages only since 2.2.1);
4. compares every word of the game the patch changes (about 450 for a few clones), where the game is, with the
   original the file records as the loader relocated it; **one mismatch and nothing is written** (another mod, another
   executable, the tool's patched rpx installed too);
5. copies the code cave (the tool's code space: code, tables, and the data the game writes at run time) into the
   plugin's own memory (`sCave` in `src/main.c`: a 512 KB + 64 KB block of its `.bss`, see "Where the cave lives") at
   an address equal to the file's link base modulo 0x10000, relocates it (below; 2.4: its game addresses moved with
   the game), and puts a stub per `bl` hook after it; then flushes / invalidates the caches;
6. (2.3) adds every hook through FunctionPatcher (above; all or none);
7. writes the game's other words (2.4: their game addresses moved with the game) through the kernel (`KernelCopyData` on physical addresses, Aroma's libkernel: the
   game's code is read-only to applications); then flushes / invalidates the caches.

When the game ends (`ON_APPLICATION_ENDS`) the hooks are removed.

`src/patch_core.c` holds steps 2-7 without any Wii U call (the tool's tests compile it on a PC, with a stand-in of
FunctionPatcher, and compare it with the Python implementation, `sm4shclonetool/patchset.py` `apply_far`), `src/main.c`
the Wii U side.

### Why the cave moves, and how

The patched rpx puts the cave at `0x04B78000`, after the game's code, and grows the executable's code section (and its
text region past `0x04BB8670` for many clones). In memory, after the console's loader, neither is possible: the loader
maps the text region the file asked for, and the game's code region is read-only to the game (it executes, it does
not write). The cave also holds data the game writes at run time (the character select's random pools, Kirby's copy
table, the new characters' records), so it must be writable as well as executable: the plugin's own memory.

The patch is relocatable because the tool's generators take the code space's base as a parameter: the tool generates
the patch at its base and at three probe bases and classifies every word that changes (`patchset.py`):

| kind | what | relocated by the plugin (cave base = link base + delta, delta a multiple of 0x10000) |
|---|---|---|
| ADDR32 | a cave address as data (tables, descriptors, pointers) | `+= delta` |
| HA16 / HI16 | the high half of a cave address (`lis` / `addis`) | immediate `+= delta >> 16` |
| LO16 | the low half (`addi`, `ori`, a load's displacement) | unchanged at that alignment |
| REL24 game -> cave | a hook (`b` / `bl` into the cave) | (2.3) a FunctionPatcher hook to the cave target (`b`) or to the plugin's stub for it (`bl`); r11 / ctr proven dead (2.1.1 - 2.2.1: made absolute, `ba` / `bla`, for a cave below 0x02000000, which it never is) |
| REL24 cave -> game | the cave's calls / jumps back into the game (out of reach from the plugin's memory) | already in the file as a branch to a veneer `lis rN / ori rN / mtctr rN / bctr`, appended to the cave; rN and ctr dead at the target (checked on the game's code by `ppcflow.py`) |

The relocation table is checked when it is made (it must predict the generators' own output at another base word for
word), and the tests run the relocated image in the tool's hook emulations.

## The patch file (format 3, big-endian)

Format 3 (2.4): every address and word at the game's link addresses (code 0x02000000, data 0x10000000), with how
each moves where the console's loader puts the game. The 2.4 plugin reads format 3 only (format 2, 2.3's, has format
1's layout; its hooks were checked for FunctionPatcher, as format 3's are).

```
0x00  "S4CTPTCH"
0x08  u32 format (3)          u32 game version (288)     u32 link base (0x04B78000)   u32 align (0x10000)
0x18  u32 cave size           u32 game words (N)         u32 cave relocations (R)     u32 title ids (T)
0x28  u32 meta length (M)     u32 cave game relocations (C)
0x30  u32 code start, end     u32 data start, end        (the game's code and data at their link addresses)
0x40  u32 signature words (S) u32 probes (P)             u32 data signature words (Q) u32 0
0x50  T x u64 title ids
      M bytes: zlib(JSON) {tool, fighters, stages, source_sha1, image, registry, ..., far_hooks, far_hook_check,
      game_relocs}, padded to 4
      N x {u32 address, u32 original, u32 new (at the link base), u32 kind: 0 abs, 1 HA16, 2 ADDR32, 3 REL24,
           u32 original's relocation, u32 its target, u32 new word's game relocation, u32 its target}
      R x u32 (cave offset | kind << 28), kinds 1 / 2
      C x {u32 cave offset, u32 relocation, u32 target}
      S x {u32 address, u32 word}           the code signature (the first one the search's key)
      P x {u32 lis address, u32 addi address, u32 group, u32 target}   the probes (code first, then data)
      Q x {u32 address, u32 word}           the data signature
      the cave (cave size bytes, as at the link base, veneers included)
      u32 CRC-32 of everything before it
```

A relocation is `type | group << 8` (0: none): type 1 ADDR32, 4 LO16, 5 HI16, 6 HA16 (the ELF numbers), group 1 the
game's code, 2 its data; the target is the address at the link addresses; the word moved by the group's move d is the
word with that field set for target + d (the low half for the 16-bit types).

`python cli.py patchinfo --patch FILE.patch [--exe cross_f.rpx]` prints what a file holds (its format and hook check
too, and whether that executable's words are the originals).

### Where the cave lives

In the plugin's `.bss` (`static uint8_t sCave[CAVE_KB * 1024 + 0x10000]`, 64-byte aligned): a reserve the plugin
loader allocates and zeroes when it loads the plugin, kept for as long as the plugin is loaded (the cave is copied in
again, and the hooks and words written again, at every start of the game). `.bss` takes no room in the file. (2.3)
The loader takes it, like the plugin's code, from the memory mapping module's memory (effective addresses from
`0x80000000`), not from Aroma's module heap as 2.1.1 - 2.2.1 assumed: see "2.3: the hooks through FunctionPatcher".
The plugin only checks that the cave's first and last words are mapped (`OSEffectiveToPhysical`; the memory mapping
module makes that work for its memory).

Not in `.text` any more: 1.5 - 2.1 reserved the cave there as 1 MB + 64 KB of zeros with a 256-byte alignment, which
the loader refuses (above). The reserve is fixed when the plugin is built: 512 KB (`CAVE_KB`) holds the cave and the
`bl` hooks' stubs (16 bytes each) of about 50 fighter clones (40 fighters + 8 stages need 381 KB). A bigger project's
patch is refused by the plugin ("the cave needs ... KB, the plugin has 512 KB"); the tool warns about it at build
time; build the plugin with `make CAVE_KB=1024` (or more) for it (it then needs that much more of Aroma's plugin
memory).

## Build

Needs devkitPPC, wut, WUPS 0.8.1, Aroma's libkernel and libnotifications, and (2.3) libfunctionpatcher. The shipped
plugin is built with the wiiu-env docker images (each one's files under `/artifacts` go to `$DEVKITPRO`):

| image | what | where |
|---|---|---|
| `ghcr.io/wiiu-env/devkitppc:20240505` | devkitPPC (release 45.2, GCC 13.1.0) and wut | `/opt/devkitpro` = `$DEVKITPRO` |
| `ghcr.io/wiiu-env/wiiupluginsystem:20240505` | WUPS 0.8.1 | `$DEVKITPRO/wups` |
| `ghcr.io/wiiu-env/libkernel:20230621` | `KernelCopyData` (module `homebrew_kernel`) | `$DEVKITPRO/wums` |
| `ghcr.io/wiiu-env/libnotifications:20240426` | notifications (found at run time) | `$DEVKITPRO/wums` |
| libfunctionpatcher, built from source (below) | the hooks (Aroma's FunctionPatcher module, found at run time) | `$DEVKITPRO/wums`, or `make FUNCTIONPATCHER=<dir>` |

libfunctionpatcher (2.3) is built with the same toolchain from its source,
[wiiu-env/libfunctionpatcher](https://github.com/wiiu-env/libfunctionpatcher) at commit `5173f86` (2024-10-12; its
source and headers are those of the current main, `8e6f361` of 2026-03-31, which since changed only its CI and Docker
files and dropped `-save-temps` from its Makefile, as the shipped build does): `make` in it (devkitPPC's C++ compiler is
needed), then its `lib/` and `include/` go to `$DEVKITPRO/wums` (as the wiiu-env image does) or `make
FUNCTIONPATCHER=<its folder>` here. Its API (`FunctionPatcher_InitLibrary` / `AddFunctionPatch` /
`RemoveFunctionPatch`, `function_replacement_data_t` version 3) is what the FunctionPatcher module of every Aroma since
2023 accepts (`FPAddFunctionPatch` takes struct versions 2 and 3, API version 2). It finds the module at run time
(`OSDynLoad_Acquire("homebrew_functionpatcher")`), as libnotifications finds its own, so the plugin has no import from
it; without the module (an Aroma too old or broken) the plugin says so and patches nothing.

Then `make` (`DEVKITPRO`, `DEVKITPPC` set; `make CAVE_KB=1024` for a bigger cave). Keep to WUPS 0.8.1: a plugin built
with a newer WUPS says so in its meta (`wups=0.9.1`) and every loader older than that WUPS refuses it. The Makefile
also sets the build date (`SOURCE_DATE_EPOCH`, which WUPS writes as the meta's `buildtimestamp`) to the toolchain's,
May 2024: the newest loaders disable a WUPS 0.7.1 - 0.9.0 plugin built after January 2026 (see "When Aroma does not
load it"). `src/typecheck-gcc.h` stands in for a header libnotifications' C header includes but does not install. The
meta's `version=` is the tool's (`../sm4shclonetool/__init__.py`). (2.3) The shipped `.wps` is `make`'s own build of
this source.

(2.2.0) The shipped `.wps` is 2.1.1's build with its meta's `version=` string set to `v2.2.0` (the same length; the
`.wups.meta` section recompressed at zlib level 6, its size unchanged, and its CRC in the RPL CRC table updated): the
version string is the only place the tool's version is in the plugin (`WUPS_PLUGIN_VERSION`), so the code is what
`make` builds from this source; the patch file's format is unchanged (2.2's meta also holds the registry, which the
plugin skips).

The tool ships the plugin it was tested with (`sm4shclonetool.wps`); the package's builds copy it into `INSTALL_TO_sd/`.
`tests/plugin_wps_test.py` (run by the tool's test suite) reads it as the loader does and fails on: a WUPS version
other than 0.8.1, a meta version other than the tool's, a loaded section aligned to more than 64 bytes, a `.text` of
256 KB or more, a cave reserve other than `patchset.AROMA_CAVE_KB`, an import from a module other than `coreinit`,
`homebrew_kernel`, `homebrew_notifications`, `homebrew_functionpatcher` (2.3: none is imported from the last two, their
libraries find them at run time; they are allowed so that a library that links them directly still passes), no
FunctionPatcher use or no `ON_APPLICATION_ENDS` hook (2.3), and a build date the newest loaders disable.

Its imports (2.1.1): `coreinit` (file system: `FSA*`; `MCP_Open` / `MCP_GetTitleInfo` / `MCP_Close`; `OSGetTitleID`,
`OSEffectiveToPhysical`, `DCFlushRange`, `ICInvalidateRange`, `OSReport`, `OSFatal`, mutexes, atomics, thread cleanup,
`OSDynLoad_*`; the data imports `MEMAllocFromDefaultHeapEx`, `MEMFreeToDefaultHeap`) and `homebrew_kernel`
(`KernelCopyData`). The notification module is found at run time (`OSDynLoad`); without it the plugin still patches,
silently. (2.3) So is the FunctionPatcher module; without it the plugin patches nothing.

## What was checked, and what was not

Checked (the tool's tests, on the game's v288 executable):
- the patch set applied at the tool's own base equals the patched rpx's memory image byte for byte (every section,
  but the marker block);
- (2.3) r11 and ctr are dead at every hook (`far_hook_check`, at every export: the build stops otherwise);
- relocated as the plugin places it (2.3: the cave at 0x81238000, as in the memory mapping module's memory, every hook
  a `ba` to a stand-in of FunctionPatcher's jump stub, `lis r11 / ori r11 / mtctr r11 / bctr`, the `bl` hooks through
  the plugin's stubs), the tool's hook emulations (the results screen's announcer call, the sound aliases, Kirby's
  copy grant / resources / names / voice bound / copy scripts / copy bank, the random select's refill / pick / remove /
  count, the online helper, the stage refill, the custom-move map; the importer's motion tables, articles and vl hooks)
  give what they give on the patched rpx, running through the jump stubs (17 of the 39 hooks on the tests' paths);
- the C code (`patch_core.c`, built for a PC with a stand-in FunctionPatcher that does what the module's source does)
  makes the same hooks, jump stubs, game words, cave and stubs as the Python implementation (`patchset.apply_far`),
  with the cave at 0x8xxxxxxx (and below 0x02000000, where FunctionPatcher's hook is a direct `ba`), and refuses
  (writing nothing) a changed word (with any update number), a damaged file, another title, a 2.2 (format 1) file, a
  hook FunctionPatcher refuses (the ones added before it removed), a cave too big for its reserve; update v304 with
  v288's code is patched exactly as v288;
- (2.4) with the game's code at 0x0C000000 and its data at 0x10000000 or moved too (to 0x11004000: not by a multiple
  of 64 KB, so the low halves move as well), the game's image made as the console's loader makes it (every relocation
  of the file applied; the file is checked to be linked for its own addresses): the Python search and the C search
  find it at one place (also over the whole 47 MB image), the C code makes the same words at the moved addresses, the
  same hooks at the moved sites, jump stubs, cave and stubs as `patchset.apply_far` there, and the emulations above
  (the importer's included) give what they give at the link addresses; taking out the cave's code addresses, or its
  data addresses with the data moved, makes them crash (the test sees the moves). The C code refuses (writing nothing)
  the code not found, found twice, a probe disagreeing, the data signature missing, the originals not relocated, one
  relocated original changed, a 2.3 (format 2) file; 2.3.3's second start and the restore work there. At the link
  addresses the search finds the game where it is linked and nothing moves;
- (2.4) the patched rpx moved by its own relocation entries as the loader moves it: its plain game words are the
  plugin's there, and the emulations give the same results; 2.3's patched rpx (no entries for its words) crashes there;
- the graphic pack's expressions evaluated at the plugin's base give the plugin's cave and other words (an independent
  relocation);
- the plugin builds (no warnings), and the shipped `.wps` passes the plugin loader's own checks as its source does them
  (WiiUPluginLoaderBackend: the WUPS versions it accepts, the sections' alignment against its 64-byte buffers, the
  "reent bug" build-date rule; `tests/plugin_wps_test.py`), uses FunctionPatcher and removes its hooks at
  `ON_APPLICATION_ENDS`.

Seen on a console (2.2.1 - 2.3.6, the user's Wii U): the plugin loads, finds the patch file, and its memory is at
0x8...; the game's code is mapped at 0x0C000000 - 0x0FFFFFFF when the game starts, and the patch's original words that
no relocation touches are at 0x0C000000 + (address - 0x02000000).

Not confirmed on a console:
- (2.4) that the search finds the game there (the code's signature at one place, the probes agreeing, the data
  signature), where the data is (its move is measured, not assumed: the report will say), and that the moved patch
  runs; that the code and the data each move as one block (the loader names every target relative to the .syscall or
  the .rodata section symbol, so the game itself needs that);
- (2.4) that a console's loader accepts the patched rpx's added relocation entries and its grown tempSize;
- 2.3's plugin at all: that FunctionPatcher makes the hooks as its source says (`ba` to its jump stub, nothing but r11
  / ctr touched), removes them when the game ends (`ON_APPLICATION_ENDS` is called before the next title's
  application start, and the game's code is still where FunctionPatcher writes the original words back) and has jump
  heap to spare for 39 more patches (about 5 KB of its 128 KB, shared with every other plugin's patches);
- that `ON_APPLICATION_START` comes after the loader has finished with `cross_f.rpx` and before the game runs (it is
  where Aroma plugins patch game code; the original-word check refuses if the code isn't there yet);
- that the plugin's memory is **executable** and **writable** from the game (Aroma runs the plugin's own code from the
  same kind of memory, so it should be; the plugin can't test it without risking a crash: if it is not executable,
  the game faults at its first call into the cave; if not writable, at its first write to it, e.g. at the character
  select's random pick); and that the game's code never treats a pointer into the cave (now at 0x8...) as signed or as
  out of its own ranges (the emulations show none of the tested paths does);
- that the console's v304 update runs v288's `cross_f.rpx` (the user's console reports v304; 2.2.1 patches it when its
  words are v288's, else refuses with the update's number in the message);
- the other regions' v288 executables being the same as the USA one (the original-word check refuses any difference).
