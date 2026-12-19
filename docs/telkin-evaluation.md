# Telkin and Tachyon: a fit for the modpack's executable on a console and on Cemu? (an evaluation)

2026-12-19. Research only: nothing in the modpack, the exe chain or the Cemu build changed. The question: could Zenith Team's
Telkin loader ("a dynamic Wii U mod loader and runtime patching framework") and its build tool Tachyon run our executable
changes on a real Wii U and on Cemu from one codebase, so that a console player and a Cemu player can play one rollback match
(`docs/rollback-console.md`, "The modpack doesn't run on a console")?

**What was read**, all at these commits:

| repo | commit | licence |
|---|---|---|
| Zenith-Team/Telkin | `8112e39b1bda4f4d0a05adf20fd0b9246d685de7` (2026-10-12), with its submodules DynamicLibs `b44426b8` and semver.c `bd1db234` | MPL-2.0 (`LICENSE.txt`) |
| Zenith-Team/Tachyon | `7f801722556fd61d5f58725253974f3345fe4ec3` (v5.2, 2026-10-12) | "Source-Available only" for now; a rewrite is promised under the MPL (`README.md`, "License") |
| cemu-project/Cemu | `29f2f1fae4631e2317977debd9eacd55cc28dd7d`, the commit our Cemu patches are against (`cemu/README.md`) | MPL-2.0 |

Citations: `telkin:` and `tachyon:` are paths in those repos, `cemu-src:` in Cemu's, at those commits; plain paths are ours.
**Unconfirmed** marks what the code read here doesn't show. Nothing of theirs was built or run: the compiler Tachyon needs
(Red Hills) is a binary download from their releases (`tachyon:src/commands/setup.ts:18`), and the sysroot is fetched from
GitHub at setup (`setup.ts:173`). The 13 chain steps' word counts below come from our own executables (the chain's
intermediate files of 2026-12-18, compared word by word).

## The answer in short

**Not as the way to run the modpack's executable, as things stand.** Telkin is small, readable and works the way its
README says, but:

1. **No: one mod is not one binary.** Tachyon builds two RPLs from the same source, one for Cemu and one for a console, with
   the game's addresses baked in for each (section 2). The source is shared; the file isn't. Only Telkin's own loader RPL is
   the same on both.
2. **Its hooks can't reach most of Smash 4's code.** A hook is one direct `b` / `bl` (±32 MiB) from the game into the mod. On
   Cemu a mod loads above the game's text, and Smash 4's text is about 44 MiB, so everything below about 0x02C4xxxx is out of
   reach. Telkin has no far jump and no trampoline of its own (section 1.4).
3. **The hard part of a console build isn't what Telkin solves.** Our chain's 13 steps sit on a base executable (c5f30431)
   that holds about forty older cave regions, the kind expansion's hundreds of words changed in place and data written into
   `.text`. Telkin would let us rewrite all of that as C++ with normal relocations, but nothing about it is less work than
   the alternatives, and several of our patterns (address halves pointing at mod data, chained hooks on one word, data
   changed per platform) have no Telkin hook type (section 3).
4. **For rollback it is workable but adds jobs:** its mods' writable data sits in the game's default heap, outside our
   snapshot regions, at an address that depends on which mods load; it writes the game's code after our Cemu probe has
   checked and hooked it; and the hello's exe check no longer sees the executable changes (section 4).

**Recommendation.** Deliver the console build the way Sm4shCloneTool already does, proven on a real Wii U: a WUPS plugin with a
relocatable cave, FunctionPatcher hooks and kernel writes, fed by the same patch the Cemu rpx is built from (section 5).
Its prerequisite, a relocation classifier for every cave word, is also what a relocated rpx would need. Keep Telkin in view
for writing new code as C++ later. If the user wants Telkin tried anyway, the one-step proof on Cemu in section 6 is small and
settles the open questions.

## 1. How Telkin works, from the code

### 1.1 The mod format Tachyon produces

- **An RPL**, the Wii U's shared-library format, written by Tachyon itself:
  - the ELF is linked by LLD with the code in the code area (link address 0x02000000), data at 0x10000000 and exports at
    0xC0000000 (`tachyon:src/commands/compile/linker.ts:7-69`);
  - then turned into an RPL with `.rplcrcs` and `.rplfileinfo` sections (`tachyon:src/cafe/elf-rpl-convert.ts:3-35`);
  - its data sections are all made writable (`elf-rpl-convert.ts:12-18`);
  - only these relocation types are allowed: ADDR32, ADDR16_LO / HI / HA, REL24, REL14 and the two TLS ones
    (`elf-rpl-convert.ts:52-68`).
- **The system loader relocates the mod's own code and data.** A mod's own addresses never need fixing by hand.
- **Calls into the game** go through stubs Tachyon generates for every code symbol of the symbol map (below):
  `lis r2 / ori r2 / mtctr r2 / bctr` to the absolute address (`tachyon:src/commands/compile/redirects.ts:13-19`).
  - r2 is clobbered. That is safe for Smash 4: a scan of v288's code found no load, store or `addi` based on r2 or r13 (of
    4,973,198 D-form instructions), so the game doesn't use small-data anchors.
- **The game's data symbols** become absolute symbols in a linker script (`tachyon:src/commands/compile/maps-loader.ts:57-70`).
- **Hooks** are 0x20-byte records in a section `.loaderdata`, bracketed by `__loaderdata_start` / `__loaderdata_end`
  (`linker.ts:61-65`, `telkin:core/include/telkin/Hooks.h:8-71`). Telkin reads them through the RPL's exports.
- **Every mod exports a small interface**, generated by Tachyon (`tachyon:src/commands/compile/initializer.ts:34-105`):
  `getModID`, `getTitleID`, `getModuleType`, `getDependencyManifest` (its dependencies with version ranges), `getVersion`
  and `__rpl_start`. `__rpl_start` runs the mod's constructors and then its `main()`.
- **Module types** (`telkin:core/include/telkin/Mod.h:7-13`, handled in `telkin:core/src/Main.cpp:429-491`):
  - `CoreAPI`: at most one. Its hooks are applied first and its start function runs first.
  - `CoreMod`: refused when a CoreAPI is present.
  - `Standard`: needs a CoreAPI.
  - `Special`: Telkin itself.
  For NSMBU the CoreAPI is Zenith's RedCore (Tachyon's README). We would write our own.
- **Packages:**
  - `tachyon package` zips the RPLs, the config, the include folders, the symbol map and the conversion maps
    (`tachyon:src/commands/compile/compile-pipeline.ts:229-292`), as a dependency for other projects;
  - `tachyon bundle` makes the playable bundle (`tachyon:src/commands/bundle.ts:38-188`):
    - `code/` with every RPL;
    - `content/telkin/<title id>/core/` and `.../mods/` with an empty file named after each RPL (the load list);
    - the Cemu launcher's `rules.txt` and `patch_Loader.asm`.
    One bundle serves both platforms: the console's RPLs are named `...,C.rpl` and listed under the console-tagged title id
    (`bundle.ts:140-171`).

### 1.2 Where a mod's code and data go

**Cemu: a graphic pack plus RPLs. No patched rpx.**
- `tachyon launch` puts the bundle in Cemu's `graphicPacks/.tachyonLaunchGraphicPacks/` and adds it to `settings.xml`
  (`tachyon:src/commands/launch/cli-handler.ts:49-63, 70-90`). The pack holds:
  - `rules.txt`: `path = "Mods/<name>"`, version 8 (`telkin:launcher/cemu/rules.txt`);
  - `patch_Loader.asm`: a Cemu patch in Cemu's code-cave area with `.callback entry TelkinBootstrap`
    (`telkin:launcher/cemu/main.asm:4-8`).
- Our Cemu commit supports both:
  - `.callback entry` is parsed (`cemu-src:src/Cafe/GraphicPack/GraphicPack2PatchesParser.cpp:434-456`);
  - a pack's `code/` folder is mapped over the title's code folder (`cemu-src:src/Cafe/GraphicPack/GraphicPack2.cpp:955-964`).
- Entry callbacks run in `coreinit_start` after the RPL entry points and before the game's own entry point
  (`cemu-src:src/Cafe/OS/libs/coreinit/coreinit_Init.cpp:201-231`).
- The bootstrap then does three things (`main.asm:10-63`):
  - `OSDynLoad_Acquire("Telkin")`, which Cemu loads from `/internal/current_title/code/Telkin.rpl`, the pack's `code/`
    (`cemu-src:src/Cafe/OS/RPL/rpl.cpp:2151-2153`);
  - finds its export `init`;
  - calls `init(OSDynLoad_Acquire, OSDynLoad_FindExport, nullptr)`.
- A null write function tells Telkin it runs on Cemu. It then patches with plain `OSBlockMove`
  (`telkin:core/src/Main.cpp:114-131`).
- **Code:** Cemu puts every RPL's text in its code heap from 0x02000000 (`rpl.cpp:39, 535, 1429`). The rpx is loaded first,
  so Telkin and the mods land above the game's text.
  - With today's modpack rpx that is above 0x04C3D000 (`tools/exe_layout.py`: the text ends there).
  - That the heap gives the lowest free block is likely, but its policy (VHeap) wasn't read: unconfirmed.
- **Data:** an RPL loaded after the game has control takes its data from the OSDynLoad allocator (`rpl.cpp:104-117,
  1563-1572, 2325-2328`). Cemu sets that allocator to `MEMAllocFromDefaultHeapEx` (`cemu-src:src/Cafe/OS/libs/coreinit/coreinit_MEM.cpp:505-513,
  608-610`). So every mod's `.data`, `.bss` and `.loaderdata` are blocks in MEM2's default heap, made before the game's
  `main` runs.
  - Telkin's own `operator new` and `calloc` also use the default heap (`telkin:core/include/telkin/Runtime.h:16-40`,
    `telkin:core/src/Runtime.cpp:18-40`).
  - The bootstrap's three words are in Cemu's code-cave area (0x01800000 - 0x01C00000, `cemu-src:src/Cafe/HW/MMU/MMU.h:148-149`).

**Console: an Aroma (WUPS) plugin plus RPLs on the SD card.**
- `Telkin-loader.wps` (`telkin:launcher/aroma/src/Main.cpp`) does three things at `ON_APPLICATION_START` (lines 106-115):
  - merges `sd:/telkin/<title id>/content/` over `/vol/content/` with ContentRedirection, and adds an `aoc` layer
    (lines 69-92);
  - loads `~/telkin/<title id>/code/Telkin.rpl` with `OSDynLoad_Acquire` (lines 36-67);
  - calls `init` with a write function that copies through the kernel (`KernelCopyData` on physical addresses, lines 32-34).
- It also replaces two of the system loader's functions at fixed physical addresses (`LiFindRPLByName`,
  `__OSDynLoad_InternalAcquire`, lines 132-183). With them any RPL the game asks for is looked for under
  `~|telkin|<title id>|code|` first, so a mod can also replace a system or game RPL.
  - Those addresses belong to one system software version. That they are 5.5.x's is unconfirmed.
- How the loader resolves `~` module paths is Aroma's business, not read here: unconfirmed.
- Mods are acquired as `~/telkin/<title id>/code/<name>` (`Main.cpp:336-342`).
- **Where the console's loader puts a mod's code: unconfirmed.** It matters for branch reach (1.4). The game's own code is
  at 0x0C000000 there (`tools/sm4shclonetool/aroma/README.md`, "2.4").
- That a mod's data comes from the game process's default heap, as on Cemu, is likely (the same OSDynLoad allocator), but
  unconfirmed.
- The plugin itself lives in Aroma's plugin memory, from 0x80000000 (our `tools/sm4shclonetool/aroma/README.md`, "2.3").
- It is built against 2026 releases of wut, WUPS, libkernel and libcontentredirection
  (`telkin:launcher/aroma/Dockerfile:3-8`). Which Aroma it needs is unconfirmed. Our plugins use WUPS 0.8.1.

### 1.3 How addresses are resolved: at build time, per title and per platform

- **The symbol map** (`syms.map`): `name = address;` lines with an `@addresses_from "<title id>"` header
  (`tachyon:src/shared/symbolmap.ts:11-61`).
- **The conversion map** (`conv/<title id>.convmap`): address ranges with an offset each
  (`tachyon:src/shared/convmap.ts:4-100`).
  - Global ranges move one title's (region's) addresses to another's.
  - `@platform EMULATOR:` and `@platform CONSOLE:` sections add each platform's offset. For Smash 4 that would be the
    console's code move of +0x0A000000 and data move of +0x00503000 (`docs/rollback-console.md` section 1).
- **The target platform** comes from a "console tag": the title id with 0xC000000000000000 set
  (`tachyon:src/utils/titleid.ts:25-33`). `--console` sets it (`tachyon:src/shared/projectconfig.ts:232-234`), and
  maps-loader picks the platform from it (`maps-loader.ts:11`).
- **What is converted:**
  - every symbol of the map, when it is read (`symbolmap.ts:56`);
  - every hook's game address in `.loaderdata`, after linking (`compile-pipeline.ts:298-312`);
  - and each target gets `-D__CONSOLE__` or `-D__EMULATOR__` and `-D__TITLEID__` (`compile-pipeline.ts:175-180`).
- **What is not converted: a patch's data.** It is written as given (`HookApplicators.cpp:75-90`). A patched word that holds
  an address, or a `lis` the console's loader would relocate, needs its own value per platform (`#ifdef __CONSOLE__`).
- **Nothing is resolved at run time.** Telkin trusts the baked addresses:
  - it checks only the low 32 bits of the title id (`Main.cpp:222, 352-356`): not the update version, and not the
    console tag, so a console RPL put in Cemu's folder would load;
  - it never compares the original word before writing (`HookApplicators.cpp:21-90`).
  - Our Cemu patches and Sm4shCloneTool both check the original words first (`HookExact`, `cemu/patches/0105-...patch:1481`;
    `tools/sm4shclonetool/aroma/README.md`, "2.3", "all or none").

### 1.4 Hook types, trampolines, pinned hooks

| hook | what Telkin writes | source |
|---|---|---|
| Branch (`tBranch`) | one `b` or `bl` at the game address to an exported function of the mod. The target is found with `OSDynLoad_FindExport` and must be within ±32 MiB, else the load fails ("Hook target out of range") | `Hooks.h:22-31, 85-110`; `HookApplicators.cpp:21-59, 92-109` |
| Pointer (`tPointerCode`, `tPointerData`) | one 32-bit word: the address of an exported function or variable of the mod (a vtable slot, a table pointer) | `Hooks.h:37-46`; `HookApplicators.cpp:61-73, 111-128` |
| Patch (`tPatch8u` ... `tPatch64f`, `tPatchNop`, `tPatchBlr`) | an array of 8-, 16-, 32- or 64-bit values, as given | `Hooks.h:52-61, 156-196`; `HookApplicators.cpp:75-90, 130-152` |
| Null | padding | `Hooks.h:68-71` |

- **No trampolines.** A branch hook replaces one instruction and keeps nothing of it; there is no "call the original". The
  mod writes the replaced instruction and the way back itself, in assembly: `tAssembly` gives naked functions, `tRegSave`
  gives clang's `preserve_all`, and there is a constexpr assembler (`telkin:core/include/telkin/Assembly.h:12-17`).
- **No far jump either:** an out-of-range branch hook is an error, not a veneer.
- **Pinned hooks** (`tBranchPin`, `tPatchPin32u` ...) carry a title id. They are converted with the platform offset only, not
  the global (region) offsets (`compile-pipeline.ts:307-309`). Applying one under another title is fatal
  (`HookApplicators.cpp:7-19`). They are for code that exists in one region's executable only.
- **Overlapping hooks between any two mods stop the load** (`Main.cpp:602-637`). Two mods can't both hook one word, so a
  chain of hooks on one word (our damage-panel chain, World_Stop in front of Supamario's hooks) has to live in one mod.
- **Mods may also write anything at run time,** through Telkin's exported `tk::privilegedWrite`
  (`telkin:core/include/telkin/Privilege.h:8`, `telkin:docs/pages/privilege.md`). Such writes aren't in `.loaderdata`,
  so Telkin's overlap check doesn't see them.
- Small defects seen:
  - `_tPointerCodePin4` names a `titleid` it doesn't take (`Hooks.h:134-136`);
  - the module-type lookup checks the wrong pointer (`Main.cpp:389`);
  - the Cemu bootstrap's early `beqlr` returns without popping its stack frame (`main.asm:22`). It runs once, so it is
    harmless.

### 1.5 When hooks are applied; removal

- **Once, at the title's start:**
  - mods load in directory order (`FSReadDir`; `core/`, then `mods/`, `Main.cpp:224-261`);
  - dependencies and overlaps are checked (`Main.cpp:273`);
  - every hook is written, the CoreAPI's first (`Main.cpp:280-283`);
  - then the start functions run (`Main.cpp:284-295`).
  - Hooks go on before any mod code runs, so a mod can't veto or check a hook.
- **Not per RPL load.** Telkin registers no load notification. Every hook names an absolute address, so only code at a
  fixed address (the rpx) can be hooked.
- **Never removed.** No code puts an original word back. On a console the Aroma plugin releases `Telkin.rpl` at
  `ON_APPLICATION_ENDS` (`launcher/aroma/src/Main.cpp:117-130`) but not the mods.
- **A console risk for Smash 4: unconfirmed.** Smash 4 restarts itself while booting with its code still loaded
  (`tools/sm4shclonetool/README.md`, 2.3.3). Telkin overwrites each branch hook's target field in place, from symbol name to
  resolved address (`HookApplicators.cpp:103, 122`). If the mods stay loaded across that restart and Telkin runs again,
  that field is no longer a name, and the second load would fail. Needs a console test.

### 1.6 Cache invalidation

- **The CPU caches:**
  - branch and patch hooks: `DCFlushRange`, `ICInvalidateRange`, `isync`;
  - pointer hooks: `DCFlushRange` only (`HookApplicators.cpp:54-56, 70, 85-87`).
- **On Cemu `ICInvalidateRange` doesn't reach the rpx's code.** It only tells the recompiler about OSCodegen's JIT area
  (`cemu-src:src/Cafe/OS/libs/coreinit/coreinit_CodeGen.cpp:57-66, 97-117`). Telkin's writes take effect only because they
  come before the game's code has run, and so before any of it is recompiled.
- **The build cache:** Tachyon rebuilds everything when the project file's mtime, the command-line flags or the toolchain
  lock change (`compile-pipeline.ts:149-174`).

### 1.7 Semantic versioning

- Each mod has a version string, and each dependency a range: `>=`, `<=`, `>`, `<`, `=`, `~`, `^`, `!=`, or wildcards
  (`*`, `1.2.x`). They are checked with semver.c after loading (`Main.cpp:639-777, 798-834`).
- A missing mod, a mismatch or a duplicate mod id is fatal (`OSFatal`, `telkin:core/include/telkin/Print.h:106-118`).
- Telkin lists itself as mod `telkin` (`Main.cpp:162`), so mods can require a Telkin version.
- Tachyon's package manager installs dependencies from GitHub releases with a lockfile (`tachyon:src/pkgmgr/`).

### 1.8 What is NSMBU-specific

- **Nothing in these two repos holds an NSMBU address.** The game-specific parts are in the packages that bring the symbol
  maps and conversion maps (RedCore for NSMBU).
- Telkin's error text points at the NSMBU community's support (`Main.cpp:274, 282`).
- Tachyon warns about non-game title types (`compile-pipeline.ts:85-98`).
- The Aroma launcher's loader hooks depend on the system software version (1.2), not on the game.
- So for Smash 4 we would supply our own symbol map, conversion map and CoreAPI.

## 2. Same build on both? No

- **One source, two binaries.** For each target Tachyon compiles twice, once as is and once with `--console`
  (`compile-pipeline.ts:66-72`). The console output is `<name>,<target>,C.rpl` (line 138).
- **Where the two builds differ:**
  - every converted game address (symbols and hook sites);
  - the `__CONSOLE__` / `__EMULATOR__` macro;
  - the console tag in `getTitleID`.
- **The two launchers:**

  | | Cemu | console |
  |---|---|---|
  | started from | a graphic-pack entry callback, before the game's entry point | WUPS `ON_APPLICATION_START` |
  | game code written with | `OSBlockMove` | `KernelCopyData` |
  | files from | the pack's `code/` and `content/` folders | the SD card through ContentRedirection and the loader hooks |
  | load list | `content/telkin/<title id>/` | `content/telkin/C<title id>/` |

- **The same file on both sides:** only `Telkin.rpl`, which is "Freestanding" with one "Universal" target
  (`telkin:core/project.json5:6-7, 26`), and the content.
- **For cross-play this matters:** a hello can't compare the two sides' mod files. They differ by design.

## 3. Fit for our exe chain

### 3.1 What carries over, and what doesn't

| our pattern | with Telkin | note |
|---|---|---|
| a `b` / `bl` from the game into a cave | a branch hook, if the site is within 32 MiB of the mod's text | on Cemu, sites below about 0x02C4xxxx are out of reach (text above 0x04C3D000). Keep our dead-word trampolines (0x037EE4E0 - 0x037EE73C, mid-text): the site's branch to the trampoline is a patch hook (relative, so the same on both platforms); the trampoline's word is a branch hook to the mod. On a console, reach depends on where the loader puts the mod (unconfirmed) |
| a cave calling the game | a C++ call through the redirect stubs, or the game symbol's address | the symbol map gives each platform's address |
| immediates changed in place (bounds, counts, sizes: the kind expansion's 165 immediates, 2 sizes, 3 loop counts) | patch hooks | fine. The addresses move with the convmap, the values stay |
| a `lis` / `addi` pair or a data word pointing at a cave table (the kind switches' address tables, the repointed table readers, the motion-info words) | **no hook type.** A pointer hook covers one full 32-bit word. Address halves need run-time writes from the CoreAPI's start (`tk::privilegedWrite`), or a branch to mod code that loads the address | the convmap converts hook addresses, never data (1.3) |
| a patch over a word the console's loader relocates | the value must be given per platform | the console moves code by 0x0A000000 and data by 0x00503000 |
| data in `.text`, written at run time (ACC_CACHE, THREADS, FOLLOW, wst_data, the motion tables written by 0x02EA9008) | the mod's `.data` / `.bss`, writable on both platforms | moves the data into MEM2's default heap (4.1) |
| several caves hooking one word in a chain | one mod owns the word and dispatches | Telkin refuses overlapping hooks between mods (`Main.cpp:602-637`) |
| moved relocations (the kind expansion moved 32 to a dead word, `docs/kind-expansion.md`) | not needed: Telkin writes after the loader, so the loader never puts old words back | the reverse hazard is in 4.4 |
| the tools' "read and assert the hooked words on the input" | no run-time check (1.3) | would move to an offline check over the RPL's `.loaderdata` |
| our generators (Python, words assembled by `ppcasm`) | rewritten as C++ or `tAssembly`; Red Hills is a clang | about 3 - 30 KB of hand assembly per step |

### 3.2 The kind expansion and data kept in `.text`

- **The kind expansion** (`docs/kind-expansion.md`, "Implementation"):
  - 247 words in place: immediates are fine as patches;
  - six kind switches turned into address tables in a cave: a C++ table of game symbols gets each platform's addresses
    from the symbol map, and the RPL's relocations fix the mod's own;
  - name and size tables copied with their readers repointed: those are address halves (3.1), so run-time writes;
  - the FighterParamManager's grown allocation: immediates.
  - So all of it can be expressed, but it is the base's work, not one step's.
- **Data in `.text`** becomes ordinary mod data. That solves the console's read-only code region, as Sm4shCloneTool's
  plugin does with its own memory (`tools/sm4shclonetool/README.md` "The patched rpx on a console"). It also moves the
  data out of the snapshot's `cave` region (4.1).

### 3.3 The 13 chain steps

- Counts are words changed by each step: each `tools/exe_chain.py` step's output compared word by word with its input (the
  2026-12-18 build, from the base c5f30431). "Game code" means the game's own text (hooks, immediates, trampolines).
  "Older caves" means caves of the base or of an earlier step.
- Effort is for writing the step as a Telkin mod on Cemu, on top of the rpx without that step. On a console every step also
  needs the base ported first.

| # | step | own region | game words (`b`/`bl`) | older caves' words (`b`/`bl`) | writable data | data must move? | effort |
|---|---|---|---|---|---|---|---|
| 1 | series | 4 KB (inside the base's series cave) | 1 (0): the stub's count 0x0293DD4C | 0 | no | no: the table can be mod rodata plus a pointer | low alone, but the series stub is the base's |
| 2 | gaogaen_rope | 8 KB | 0 | 10 (0): the weapon expansion's per-kind table entries | no | the entries are in the base's tables | medium: needs the weapon expansion's tables owned by a mod |
| 3 | acmd_vars | 12 KB | 6 (6): 0x02BEE854, 0x02BF5864, 0x02C5F430 + trampolines 0x037EE500 - 08 | 0 | FOLLOW table | yes, to `.data` | medium-high: about 12 KB of assembly; two sites below Cemu's direct reach, 0x02C5F430 only about 140 KB inside it (the trampolines solve it) |
| 4 | trail_guard | 4 KB | 5 (5): 0x032F7780 - 0x032F9128 | 0 | no | no | low-medium: all in reach |
| 5 | line_guard | 4 KB | 2 (2): 0x02BF5864, trampoline 0x037EE50C | 1 (1): lt_core's call 0x04BCA1A4, a base cave | no | no | low-medium; one hook sits in a base cave |
| 6 | yuya | 12 KB (kind_spill, yuya_weapons) | 35 (2): random-pick counts, UI counts, 8 `lis` | 10,285 (91): the kind cave rebuilt and spilled (switch tables, descriptors, vl cases, sound tables) | descriptors, motion table | yes | **high**: this is the kind expansion |
| 7 | jojo_series | 4 KB (the series cave) | 1 (0) | 0 | no | no | low alone, like 1 |
| 8 | yuya_motions | 24 KB | 0 | 5 (0): motion-info pointers 0x04BAC3A8 - B0, 0x04C2C008 - 0C | the main table (written by 0x02EA9008) | yes | medium: pointer words in other caves |
| 9 | world_stop | 4 KB | 11 (11): 0x02B6B790, 0x02B73A68 (both out of reach), 0x02BFB97C, 0x02E22454, 0x02E40B90 + trampolines 0x037EE4E0 - F4 | 5 (5): chained in front of Supamario's hooks 0x04B90034 - B4, 0x04C1A074 | wst_data | yes | medium-high: chained onto base caves |
| 10 | yuya_stats | 4 KB | 1 (1): 0x02F1DBE4 | 0 | **none** (stateless) | no | **low: the proof candidate** |
| 11 | team_vars | 4 KB | 2 (2): position_vars' exits 0x037EDC94 / 0x037EDCB4 | 0 | no | no | low-medium: on the base's chain |
| 12 | yuya_drain_hud | 4 KB | 0 | 1 (0): Mewtwo's header word 0x04C10008 (the panel chain) | `.bss` atoms, debug tables | yes | medium: chain under Mewtwo's hook |
| 13 | yuya_motions2 | 24 KB | 0 | 5 (0): the same motion-info pointers | the main table again | yes | medium, like 8 |
| - | **the base c5f30431** (be400445 got_hit, motion_trail, Incineroar v2 - v5, the Kirby builder, every region in `tools/exe_layout.py`, the kind and weapon expansions) | 0x04B78000 - 0x04C25000 | hundreds | - | many (ACC_CACHE, THREADS, random pools, copy tables) | yes | **very high**: the console build is mostly this |

- **The steps are thin; the base isn't.** All but trail_guard hook or extend something of the base's: an older cave, a
  chain head, or its tables. On Cemu they could be Telkin mods today, over the base rpx. On a console nothing works until the base itself is ported, because the base
  rpx has the same console faults as the whole modpack.

## 4. Fit for rollback

### 4.1 Where Telkin's state and the mods' writable data live

- **Cemu:**
  - mod code in the code heap above the rpx's text;
  - each mod's `.data`, `.bss` and `.loaderdata`, and Telkin's heap objects, in MEM2's default heap (1.2);
  - the bootstrap's words in Cemu's code-cave area.
- **The placement is not fixed.** It depends on the rpx's size, Cemu's loader, which mods load and in which order. The order
  is the host folder's `FSReadDir` order; whether Cemu sorts it is unconfirmed.
- **Not inside today's snapshot.**
  - The probe's regions: the rpx's `.data` / `.bss` (`data`); heaps by their creators (`root` and the rest); the rpx's grown
    text from 0x04B78000 to the rpx module's text end (`cave`, `cemu/patches/0105-smash4-probe-rollback.patch:4116-4122`).
  - A mod's data blocks are allocated before the game makes its heaps, so they are in none of these.
  - **What it would take:** the probe already looks modules up (`RPLLoader_FindModuleByCodeAddr`, same lines). It would add
    each loaded non-rpx module's data region (`regionMappingBase_data` / `regionSize_data`, `cemu-src:rpl.cpp:533-549`) as
    a region. `CEMU_SMASH4_RB_REGIONS` (`0105...patch:4123`) can do it by hand for a test.
- **Telkin's own state** (the mod list, the hook records) is written once at boot and only read after. It doesn't need to be
  in the snapshot.
- **A side effect to measure:** Telkin's allocations and frees happen before the game creates its heaps. If the root heap is
  carved from what is left of the default heap, its start moves by Telkin's total. The probe finds most heaps by their
  creation and adapts. Fixed fallbacks (the root heap's default placement, `0105...patch:4099`) wouldn't.
- **Console:** likely the same default heap (unconfirmed). The console's snapshot design is open research anyway
  (`docs/rollback-console.md` 2.1).

### 4.2 Deterministic?

- **Within one side, yes:** the same mods, the same order and the same Cemu give the same placement.
- **Between a console and Cemu, no,** and it needn't be: each side snapshots its own memory. But any game state that holds a
  pointer into a mod (a vtable slot written by a pointer hook, a table pointer) differs between the two sides, so the G line
  must hash none of those. It hashes values, not addresses (`docs/rollback-console.md` 3.1).
- **Compiled mod code adds a floating-point risk our hand-written caves don't have.** Clang fuses `a * b + c` into `fmadd` by
  default (`-ffp-contract=on`), and Tachyon's options don't turn it off (`tachyon:src/shared/project.ts:162-185`). Cemu's
  `fmadd` isn't fused (`docs/rollback-console.md` 3.2), so the two sides' float results could differ. A cross-play build
  would set `-ffp-contract=off`. Red Hills' own default is unconfirmed.

### 4.3 Per-frame cost

- **Telkin itself: none.** After `init` returns it runs nothing: no thread, no callback, no per-frame hook.
- **A mod's hooks are direct branches:** no dispatcher in between.

### 4.4 `check_gameplay_sites`, `check_loaded_words`, `rpx_reloc_at`

- **All three read the rpx file.** With Telkin the rpx would hold fewer of the changes, and the rest would be written at boot.
- **The order on Cemu matters.** Cemu links the rpx, then our probe's `Install` runs from `GamePatch_scan`
  (`cemu-src:src/Cafe/CafeSystem.cpp:394-407`; `cemu/patches/0101-smash4-hooks-cpu-memory.patch:36`). It checks the
  words and writes its HLE hooks. Only later are the graphic packs activated (`CafeSystem.cpp:421`) and Telkin's callback
  run.
  - So **Telkin writes after the probe has checked.** A Telkin hook on a word the probe hooked would erase the probe's hook
    silently.
  - A hook inside code whose words the probe checked would make that check stale.
- **What the tools would need to learn:**
  - **Read each mod's `.loaderdata`**, from the ELF records (`Hooks.h:8-71`), as Tachyon's `convHooks` does
    (`compile-pipeline.ts:298-312`). Make the as-running image: patches as written; branches and pointers as "a branch to /
    the address of mod symbol X" (the address is known only at run time).
  - **Refuse any overlap** between that write set and `check_gameplay_sites.py`'s sites or the patches' checked and hooked
    words (`check_loaded_words.py`'s tables). Overlap is allowed only where the patch's table names the new word.
  - **Check that the console RPL's hook list is the Cemu one moved** by the convmap (`ConvMap.revert`, `convmap.ts:86-100`).
  - **Import relocations:** Telkin writes after the loader, so a hook on an import's word is no longer undone by the loader.
    `rpx_reloc_at.py`'s rule could relax to "no hook on a word the probe checks as loaded".
- **The probe could also read the hook list itself:** each mod exports `__loaderdata_start` / `_end` (`Main.cpp:494-506`).
  It could then log and hash it, and re-check its own words after Telkin has run, at the first frame.

### 4.5 Coexisting with our Cemu patches and the hello

- **The launcher coexists.** It is an ordinary graphic pack with a `code/` folder (1.2). It replaces no file of ours, and our
  "Mods/Edit" pack's `code/cross_f.rpx` is a different file.
- **The hello's `exe` key goes blind.** It hashes the rpx Cemu loaded (`cemu/patches/0147-smash4-friend-kit.patch:956-1022`,
  `cemu/README.md` lines 5505-5514). Telkin leaves that file as it is, so the key no longer covers the changes in the mods.
  - Today the mods would show only in `~code`, the code folder's other files, which is information and never refused
    (`cemu/README.md` 5513).
  - **A new key would be needed.** For cross-play it can't be a file hash (section 2). It would be the mods' ids and
    versions plus a hash of their hook lists in link-address form, or a build id both builds stamp.
- **On a console, Telkin's plugin and our rb_probe** both run at the title's start. Their written words must be disjoint, as
  on Cemu (rb_probe checks 0x033FA7D4 and others, `docs/rollback-console.md` section 8).
- **The plugin's `/vol/content` redirection** layers SD-card content for the whole title. It has to agree with however the
  console modpack's content is delivered.

## 5. Alternatives

| | (A) keep RPX patching, add a relocation pass | (B) our own WUPS plugin, like Sm4shCloneTool's | Telkin |
|---|---|---|---|
| one binary on both | **yes**: the same `cross_f.rpx`; the console's loader relocates it, Cemu loads it at its link addresses | no: the rpx on Cemu, a patch file plus plugin on a console, from one patch | no: two RPLs a mod |
| data in `.text` | must move to `.data` / `.bss` (the console's code region is read-only) | stays with the cave in plugin memory (writable and executable) | moves to mod data |
| hook reach | unchanged (the cave stays in the text) | FunctionPatcher's absolute jumps (r11 / ctr dead, proven per hook) | ±32 MiB direct; trampolines by hand |
| what must be built | a classifier for every cave word holding an address (Sm4shCloneTool 2.4 does it for its own patch by generating at probe bases, `tools/sm4shclonetool/aroma/README.md` "Why the cave moves"); the data moved; relocation entries and `tempSize` written (Sm4shCloneTool 2.4 does that too, not yet confirmed on a console's loader) | the same classifier; the plugin's format 3 (exists: locate, move, FunctionPatcher, kernel writes) grown to the modpack's size | everything rewritten as mods, plus far hooks, run-time address patches and an offline check |
| proven on a console | the relocated rpx: no | **yes** (Sm4shCloneTool 2.4, 2026-11-29) | not on Smash 4; Zenith use it for NSMBU |
| rollback rules | unchanged (the same words at the same link addresses on Cemu) | unchanged on Cemu; on a console the cave's data is in plugin memory | new regions, new hello key, new tool checks (section 4) |
| risk | medium-high: the base's generators can't all re-run ("no un-grown base is kept", `docs/kind-expansion.md`), so some classification is by scanning; and the data has to move | medium: the classifier, and the base's size (Sm4shCloneTool's cave is 512 KB by default; the modpack's is about 0.8 MB) | high: a forked or extended Telkin, a source-available build tool, a binary compiler, and the whole base rewritten |

- **The common prerequisite of (A) and (B)** is the same tool: classify every cave word (an address of the game's code, of
  its data, of the cave, or none). Build it once; then (B) needs little more, because the plugin side exists.
- **For cross-play identity,** (A) is best (one file), (B) needs one shared patch id, and Telkin needs a new hook-list key.

## 6. Verdict and staged plan

**Verdict: don't move the modpack to Telkin now.**
- It would not give one build for both platforms.
- It can't reach most of Smash 4's code without hand-made trampolines.
- It leaves the real work (the base executable's caves and data) as big as before, and adds a forked toolchain and a
  source-available build tool to our dependencies.
- **Go with (B) for the console build,** after the cave-word classifier, keeping today's rpx for Cemu; or (A) if the user
  prefers one file over the plugin.
- Telkin stays worth knowing as a way to write new code as C++ if it gains far hooks.

**If the user wants Telkin tried all the same, a staged plan.** Each stage is cheap next to the next; stop at the first gate
that fails.

**T0: offline, no game.**
- Install Tachyon and Red Hills on the user's PC. That fetches binaries from GitHub, so it is the user's step.
- Write a Smash 4 CoreAPI with:
  - a symbol map for v288 (`@addresses_from "00050000-10144F00"`) holding only the symbols the step uses;
  - a convmap with `@platform CONSOLE:` lines for the code (+0x0A000000) and the data (+0x00503000).
- Add our checker, `tools/telkin_hooks.py`: it reads both RPLs' `.loaderdata` and checks them against
  `check_gameplay_sites.py`, `check_loaded_words.py` and the convmap (4.4).
- **Gate:** both RPLs build, and the checker passes.

**T1: Cemu, one step (yuya_stats: one hook at 0x02F1DBE4, stateless, in reach).**
- Build the exe chain without `yuya_stats`. Write `ys_get` as a Telkin mod: `tBranch(0x02F1DBE4, ys_get, b)`, calling the
  previous head 0x037EDC78 through the symbol map.
- Play Yuya with his Stand on and off: his movement stats must match the RPX-patched build's (`tools/yuya_stats_test.py`'s
  expectations).
- Log and check:
  - where Cemu put the mod's text and data;
  - the root heap's start with and without Telkin (4.1);
  - the probe's region list;
  - that the hook word is the mod's after boot.
- Run a rollback stress session (`CEMU_SMASH4_NET=stress`) with the mod's data region added by hand
  (`CEMU_SMASH4_RB_REGIONS`): G lines identical to the RPX-patched build's on the same tape.
- **Gate:** the same play, the same G lines, no shift of the game's heaps (or one the probe follows).

**T2: Cemu, one step with data and a trampoline (world_stop or acmd_vars).** It tests the run-time address patches, the
out-of-reach sites through 0x037EE4E0 - 0x037EE73C, and writable mod data in the snapshot (the probe adds module data
regions itself).

**T3: a console, vanilla game, no modpack (none runs there yet).**
- Use a trivial mod: one patch hook at a harmless site and a log line.
- It answers the console unknowns:
  - where the loader puts the mod's text relative to 0x0C000000 (branch reach);
  - whether the data move really is 0x00503000 (the convmap's assumption);
  - what Smash 4's self-restart does to Telkin's second load (1.5);
  - whether it coexists with rb_probe.
- **Gate:** the hook holds through the restart, and the mod's text is within reach of the sites we need, or the trampolines
  are.

**T4: only then decide** whether to port the base. That is the real cost (3.3), and it is the same cost for (A) and (B).
