# Sm4shCloneTool Aroma plugin

A Wii U plugin (Aroma, WUPS 0.8.1) that applies a Sm4shCloneTool clone patch to Super Smash Bros. for Wii U in memory
when the game starts, so the console runs the game's **own, unmodified cross_f.rpx**. One plugin binary works for every
clone set: the clones are in the patch file the tool writes (`--exe-output aroma`, or "Aroma plugin patch file" in the
window).

**Not yet run on a console.** What was checked, and how, is at the end of this file. (1.5 - 2.1 shipped a plugin
that Aroma refused, "Failed to load plugin": see "When Aroma does not load it". 2.1.1's loads as far as the loader's
own checks go, which the tests now run on the shipped file.)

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

**The update's number (2.2.1).** 2.1.1 - 2.2.0 refused to patch when the console's update title version was not 288
("the game's update is v304, the patch is for v288"). A console can report the same last update, the same
`cross_f.rpx` as Cemu's v288, as v304. The number is no longer checked: every word the patch changes is compared with
v288's original first (hundreds of words across the executable), so a different build is still refused, writing
nothing ("N word(s) of the game are not v288's ... update v304 is a different build, or another mod is installed").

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
2. checks the file: magic, format, CRC-32, the running title in its list, the update's title version (`MCP_GetTitleInfo`
   of `0005000E-...`) = the file's (288);
3. compares every word of the game the patch changes (about 450 for a few clones) with the original the file records;
   **one mismatch and nothing is written** (another mod, another executable, the tool's patched rpx installed too);
4. copies the code cave (the tool's code space: code, tables, and the data the game writes at run time) into the
   plugin's own memory (`sCave` in `src/main.c`: a 512 KB + 64 KB block of its `.bss`, see "Where the cave lives") at
   an address equal to the file's link base modulo 0x10000, and relocates it (below);
5. writes the game's words through the kernel (`KernelCopyData` on physical addresses, Aroma's libkernel: the game's
   code is read-only to applications) after the cave is flushed; then flushes / invalidates the caches.

`src/patch_core.c` holds steps 2-5 without any Wii U call (the tool's tests compile it on a PC and compare it with the
Python implementation, `sm4shclonetool/patchset.py`), `src/main.c` the Wii U side.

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
| REL24 game -> cave | a hook (`b` / `bl` into the cave) | made absolute: `ba` / `bla` (the cave is below 0x02000000, where an absolute branch reaches from anywhere) |
| REL24 cave -> game | the cave's calls / jumps back into the game (out of reach from the plugin's memory) | already in the file as a branch to a veneer `lis rN / ori rN / mtctr rN / bctr`, appended to the cave; rN and ctr dead at the target (checked on the game's code by `ppcflow.py`) |

The relocation table is checked when it is made (it must predict the generators' own output at another base word for
word), and the tests run the relocated image in the tool's hook emulations.

## The patch file (format 1, big-endian)

```
0x00  "S4CTPTCH"
0x08  u32 format (1)          u32 game version (288)     u32 link base (0x04B78000)   u32 align (0x10000)
0x18  u32 cave size           u32 game words (N)         u32 cave relocations (R)     u32 title ids (T)
0x28  u32 meta length (M)
0x2C  T x u64 title ids
      M bytes: zlib(JSON) {tool, fighters, stages, source_sha1, image}, padded to 4
      N x {u32 address, u32 original, u32 new (at the link base), u32 kind: 0 abs, 1 HA16, 2 ADDR32, 3 REL24}
      R x u32 (cave offset | kind << 28), kinds 1 / 2
      the cave (cave size bytes, as at the link base, veneers included)
      u32 CRC-32 of everything before it
```

`python cli.py patchinfo --patch FILE.patch [--exe cross_f.rpx]` prints what a file holds (and whether that
executable's words are the originals).

### Where the cave lives

In the plugin's `.bss` (`static uint8_t sCave[CAVE_KB * 1024 + 0x10000]`, 64-byte aligned): a reserve the plugin
loader allocates and zeroes when it loads the plugin, kept for as long as the plugin is loaded (the cave is copied in
again, and the game's words written again, at every start of the game). `.bss` takes no room in the file; the loader
takes it from the same heap as the plugin's code (Aroma's module heap, `0x00800000`-`0x01000000`: below `0x02000000`,
where an absolute branch reaches from the game's code; the plugin checks the address and refuses otherwise).

Not in `.text` any more: 1.5 - 2.1 reserved the cave there as 1 MB + 64 KB of zeros with a 256-byte alignment, which
the loader refuses (above). And not from `MEMAllocFromDefaultHeap(Ex)`: in a plugin the loader redirects those to the
memory mapping module's heap (`MEMAllocFromMappedMemoryEx`, effective addresses from `0x80000000`), out of the game's
branches' reach. The reserve is fixed when the plugin is built: 512 KB (`CAVE_KB`) holds about 50 fighter clones
(40 fighters + 8 stages need 381 KB). A bigger project's patch is refused by the plugin ("the cave needs ... KB, the
plugin has 512 KB"); the tool warns about it at build time; build the plugin with `make CAVE_KB=1024` (or more) for it
(it then needs that much more of Aroma's plugin memory).

## Build

Needs devkitPPC, wut, WUPS 0.8.1 and Aroma's libkernel and libnotifications. The shipped plugin is built with the
wiiu-env docker images (each one's files under `/artifacts` go to `$DEVKITPRO`):

| image | what | where |
|---|---|---|
| `ghcr.io/wiiu-env/devkitppc:20240505` | devkitPPC (release 45.2, GCC 13.1.0) and wut | `/opt/devkitpro` = `$DEVKITPRO` |
| `ghcr.io/wiiu-env/wiiupluginsystem:20240505` | WUPS 0.8.1 | `$DEVKITPRO/wups` |
| `ghcr.io/wiiu-env/libkernel:20230621` | `KernelCopyData` (module `homebrew_kernel`) | `$DEVKITPRO/wums` |
| `ghcr.io/wiiu-env/libnotifications:20240426` | notifications (found at run time) | `$DEVKITPRO/wums` |

Then `make` (`DEVKITPRO`, `DEVKITPPC` set; `make CAVE_KB=1024` for a bigger cave). Keep to WUPS 0.8.1: a plugin built
with a newer WUPS says so in its meta (`wups=0.9.1`) and every loader older than that WUPS refuses it. The Makefile
also sets the build date (`SOURCE_DATE_EPOCH`, which WUPS writes as the meta's `buildtimestamp`) to the toolchain's,
May 2024: the newest loaders disable a WUPS 0.7.1 - 0.9.0 plugin built after January 2026 (see "When Aroma does not
load it"). `src/typecheck-gcc.h` stands in for a header libnotifications' C header includes but does not install. The
meta's `version=` is the tool's (`../sm4shclonetool/__init__.py`).

(2.2.0) The shipped `.wps` is 2.1.1's build with its meta's `version=` string set to `v2.2.0` (the same length; the
`.wups.meta` section recompressed at zlib level 6, its size unchanged, and its CRC in the RPL CRC table updated): the
version string is the only place the tool's version is in the plugin (`WUPS_PLUGIN_VERSION`), so the code is what
`make` builds from this source; the patch file's format is unchanged (2.2's meta also holds the registry, which the
plugin skips).

The tool ships the plugin it was tested with (`sm4shclonetool.wps`); the package's builds copy it into `INSTALL_TO_sd/`.
`tests/plugin_wps_test.py` (run by the tool's test suite) reads it as the loader does and fails on: a WUPS version
other than 0.8.1, a meta version other than the tool's, a loaded section aligned to more than 64 bytes, a `.text` of
256 KB or more, a cave reserve other than `patchset.AROMA_CAVE_KB`, an import from a module other than `coreinit`,
`homebrew_kernel`, `homebrew_notifications`, and a build date the newest loaders disable.

Its imports (2.1.1): `coreinit` (file system: `FSA*`; `MCP_Open` / `MCP_GetTitleInfo` / `MCP_Close`; `OSGetTitleID`,
`OSEffectiveToPhysical`, `DCFlushRange`, `ICInvalidateRange`, `OSReport`, `OSFatal`, mutexes, atomics, thread cleanup,
`OSDynLoad_*`; the data imports `MEMAllocFromDefaultHeapEx`, `MEMFreeToDefaultHeap`) and `homebrew_kernel`
(`KernelCopyData`). The notification module is found at run time (`OSDynLoad`); without it the plugin still patches,
silently.

## What was checked, and what was not

Checked (the tool's tests, on the game's v288 executable):
- the patch set applied at the tool's own base equals the patched rpx's memory image byte for byte (every section,
  but the marker block);
- relocated as the plugin places it (0x00908000), the tool's hook emulations (the results screen's announcer call, the
  sound aliases, Kirby's copy grant / resources / names / voice bound / copy scripts / copy bank, the random select's
  refill / pick / remove / count, the online helper, the stage refill, the custom-move map) give what they give on the
  patched rpx;
- the C code (`patch_core.c`, built for a PC) writes the same game words and cave bytes as the Python implementation,
  and refuses (writing nothing) a changed word (with any update number), a damaged file, another title, a buffer out of
  reach; 2.2.1: update v304 with v288's code is patched exactly as v288;
- the plugin builds (no warnings), and the shipped `.wps` passes the plugin loader's own checks as its source does them
  (WiiUPluginLoaderBackend: the WUPS versions it accepts, the sections' alignment against its 64-byte buffers, the
  "reent bug" build-date rule; `tests/plugin_wps_test.py`).

Not confirmed on a console:
- that `ON_APPLICATION_START` comes after the loader has finished with `cross_f.rpx` and before the game runs (it is
  where Aroma plugins patch game code; the original-word check refuses if the code isn't there yet);
- that the plugin loads on a console (2.1.1's fixes follow the loader's source; not yet seen on a Wii U);
- that Aroma's plugin memory (where its `.bss`, and so the cave, are: the same heap as its code) is below 0x02000000,
  **executable** and **writable** from the game (the plugin refuses an address at or past 0x02000000; it can't test
  the permissions without risking a crash: if that memory is not executable, the game faults at its first call into
  the cave; if not writable, at its first write to it, e.g. at the character select's random pick);
- that the console's v304 update runs v288's `cross_f.rpx` (the user's console reports v304; 2.2.1 patches it when its
  words are v288's, else refuses with the update's number in the message);
- the other regions' v288 executables being the same as the USA one (the original-word check refuses any difference).
