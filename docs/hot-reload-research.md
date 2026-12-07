# Hot reload in Cemu: research

Research only, nothing built yet. The question: can a mod file (ACMD, MSC, params) changed on the PC be picked up
by a running Smash 4 in Cemu, (1) at the start of the next match and (2) when training mode is reset, and how would
that be built as Cemu patches (0136 and later, after cemu/README.md's 0101-0135).

Addresses are `cross_f.rpx` (the user's GigaMac_v18 exe). The resource code (0x032D0000-0x032EE000) is identical to
vanilla v288 except the effect-slot patch at 0x032EE0xx; 0x02BEE1BC / 0x02BEE2C0 / 0x02BEE3C0 are our ACMD-extension
cave hooks. Function names in `code` style come from Manifold (docs/manifold-notes.md) where it has them.

Marks: **[E]** established (read in the exe's code or Cemu's source), **[I]** inferred (follows from what was read,
not seen running), **[?]** open (needs the user's game).

Helper: `tools/rf_diff.py` (read-only) diffs two resource tables and says what a running game would do with each
change, and checks loose / packed files on disk against a table (`--selftest` builds synthetic tables).

---

## 1. How the game finds and reads files

### The resource system

- **[E]** One `ResourceContext`, 0x133FC0 bytes, singleton at `[0x10423B14]`. Created by 0x032E29FC -> 0x032E0E24,
  called from boot (0x033FA2C0 / 0x033FA378). 0x032E06D4 starts its threads: Reading, Dividing, Compaction and
  CheckModified.
- **[E]** Mount table at 0x10423148: mount 0 is `/vol/content/`. `GetAbsolutePath` 0x032D12C0 prefixes relative
  paths with `<mount>/`; FS open 0x032D15F4. Thin file wrappers: open 0x032D530C, read 0x032D4DC8, close 0x032D529C.
- **[E]** Two "ResThing" file sources hang off the context: base at ctx+8 (the `dt` / `ls` archives) and patch at
  ctx+0xC (root `patch/`, i.e. `/vol/content/patch/`).

### The table (`resource(us_en)`), read once at boot

- **[E]** 0x032DFE9C (called from the init at 0x032E19CC) opens `resource` + region through the patch ResThing if
  it has one, otherwise the base one, and parses it with `read_resource_dtls` 0x032DEAA4(ctx, fh, setFlag20=0).
  If neither opens it falls back to a dev host path (0x032DFD4C; only when 0x032DAEE8, i.e. `[ctx+0x68] != 0`;
  retries every second; parses with setFlag20=1). `ls` is read at 0x032E0044, the patch list at 0x032E0450 (its
  nodes get flag 0x2000 / 0x4000).
- **[E]** Nothing else re-reads the table in retail (see "The game's own reload" below). Every size and offset the
  game uses for the rest of the session is the boot copy.
- **[E]** Table layout (also tools/rf_check.py, Sm4shExplorer RFManager.cs): header 0x80 (`+0x14` timestamp,
  `+0x18` compressed size, `+0x1C` decompressed size, `+0x20` names offset), zlib body, entries 24 bytes
  `{packOffset, nameInfo, cmpSize, decSize, timestamp, flags}`. Flags: low byte depth, 0x200 folder, 0x400 package,
  0x800 no localisation, 0x4000 override (loose patch file). **Sm4shExplorer writes 0 for both timestamps**
  (RFManager.cs lines 506 and 629).

### Nodes

- **[E]** `ResourceNode`, 0x2C bytes, one per entry (`CreateResourceNode` 0x032D72E0):
  `+0` override node, `+4` parent, `+8` first child, `+0xC` next, `+0x10` u16 flags, `+0x12` depth,
  `+0x14` data block, `+0x18` nameInfo, `+0x1C` u16 refcount, `+0x1E` u16 lock count (&0x7FFF),
  `+0x20` packOffset, `+0x24` cmpSize, `+0x28` decSize.
- **[E]** Node flags: 2 loading, 4 released/removed, 8 loaded, 0x10 folder, 0x20 DIRECT (read by absolute path from
  the root string at ctx+0x170), 0x40 reload pending, 0x80 free on release, 0x100 packed, 0x400 localised,
  0x800 modified, 0x2000 / 0x4000 from the patch list (read through the patch ResThing), 0x8000 override.
- **[E]** Lookup: `resolvePath` 0x032D6CE4 / `findChildNode` 0x032D6B24.

### When and how a file is read

- **[E]** Loading is on request (`lib::Resource` ctor 0x032D7220, load 0x032D9434, request 0x032D9894); the
  Reading thread does the I/O. Dispatch 0x032D58C0:
  - node flag 0x20 (DIRECT): `ReadResourceFile` 0x032D53D8, path built by 0x032D51D0 as `"%sdata%s/%s"` (or
    `.../packed` for a folder node) from the root at ctx+0x174;
  - otherwise 0x032D5620: ResThing vtable +0x14 open, +0x24 read(dest, offset, size). Patch ResThing when the node
    has 0x2000 (or 0x4000 with the region).
- **[E]** The size read is the table's: `buildPackSpan` 0x032DCA88 / 0x032D4D38 = the entry's cmpSize (or, for a
  run of packed files, end.off + end.cmp - start.off). A loose override file is read from offset 0.
- **[E]** The file is opened by path for every load: no handle or content cache in the game besides the node's own
  data block while it is loaded.
- **[E]** A short read in 0x032D5620 falls back to 0x032D53D8, whose loop retries forever (0x032D4F70, then
  `b 0x032D5408`). The Reading thread never finishes; whatever waits on the file waits forever.
- **[E]** Decompression `DecompressResource` 0x032DB070 -> 0x032DAEF8 into a buffer of decSize.

### Cemu

- **[E]** No content caching: every guest open goes to the host file again (`FSCVirtualFile_Host::OpenFile`).
- **[E]** Graphic-pack file replacement (fscDeviceRedirect.cpp) builds its redirect tree once at game launch
  (`GraphicPack2::_iterateReplacedFiles`, ~line 916). A replaced file's *contents* can change afterwards; a file
  added to the pack after launch is not redirected until Cemu restarts. Files installed into the mlc / game folder
  are opened directly and have no such limit.
- **[E]** Our probe already sees FS commands (Smash4Probe::OnFsCommand in coreinit_FS.cpp, patch 0033) and can hook
  guest functions (HookEntry / CanDisplace) and call guest code (PPCCoreCallback).

---

## 2. When fighter files are loaded and freed

### Per-player fighter resources

- **[E]** A per-player loader (getter 0x030C3368: `[[0x102F9028] + 0x58 + 4*player]`) keeps an id -> Resource map
  with refcounts (0x030BEEE0 add, 0x030BF00C lookup; Resource from path 0x032D69B8; synchronous load when the entry
  asks for it, else a request). Its request function 0x030C0828 registers, among others:
  - the fighter's `.mscsb`: type 3, id `kind*0x11 + 5` (0x030C0A00-0x030C0A20);
  - the ACMD folder `fighter/<name>/script/animcmd/body/`: type 4, id `kind*0x11 + 4`, asynchronous.
- **[E]** At fighter creation (0x02E13048, via 0x02E420F8) the ACMD holder takes the folder from that loader
  (0x030BF0FC with id `kind*0x11+4`) and opens `game.bin`, `effect.bin`, `sound.bin`, `expression.bin` inside it
  (0x032D7140 + 0x032D69B8), then adds each to its sets (0x02E42088) and the common sets (0x02E420E4).
- **[E]** Unload: the loader's release virtuals (0x030BFA90 and neighbours) have no direct callers, so they are
  reached through a vtable. **[I]** They run when the match / CSS state is torn down, so each match loads the files
  again. **[?]** Whether a fighter's files stay referenced across a rematch with the same fighter (the resource
  system frees a node only when no ancestor is still referenced, 0x032D40B4), which decides whether "next match"
  re-reads from disk without extra help.

### Params

- **[E]** `FighterParamManager` (singleton `[0x102FF448]`, 0x40B0 bytes in the modded exe): 0x02E4E654 ->
  0x02EA5BC0 re-reads and re-binds `fighter_param.bin`, `_common`, `_etc`, `_power_up`, `_equipment_ability` on
  every call. Callers: battle set-ups 0x0290FBC0, 0x02912B80, 0x02FF6774. So params are re-read **every match**.
- **[E]** Each fighter's `vl.mpb`: 0x02EA6BC4 at fighter creation (0x02E11C60; refcount at mgr+0x1220), unloaded
  by 0x02EA5D64 (from 0x02E13A54).
- **[I]** Because the read goes through the resource node, a changed param file is picked up only if the node's
  data was freed in between and the size still matches the boot table (section 3).

### ACMD: parsed in place

- **[E]** Holder: 16 slots x 0x40 (0x02E420FC; ctors 0x02E4E81C / 0x02E41FDC). Data pointers come from the lock
  call 0x032D8B9C and are kept at +0x434 / +0x438 etc.; the node stays locked while the fighter exists.
- **[E]** Adding a file (0x02E42088 -> 0x02BEE1CC set / 0x02BEE2F8 append): if file `+4 == 2` it converts every
  command's CRC to a command index **in the buffer itself** (0x02BEE154 plus our cave at 0x04B9003C), then writes
  `+4 = 1`. A set is a list of nodes `{file, next}`.
- **[E]** Binding happens on every motion change: 0x027606C0 -> 0x02BEE560 -> 0x02BEE404 (binary search by script
  hash), agent `+4` = a pointer into the file. A running script keeps that pointer until the next motion change.
- **[E]** Other sets: weapons 0x0320D478 / 0x0320D56C, items 0x0307709C, common `fighter/common/script/animcmd/`
  0x02E41E1C.

### MSC

- **[E]** Only its registration with the per-player loader (above).
- **[I]** Its runtime (how the `.mscsb` is parsed, whether scripts are interpreted from the buffer or copied, what
  per-status state points into it) was not researched; nothing in this document covers swapping it.

---

## 3. A loose patch file that changes on disk

The running game uses the boot table's offset and cmpSize (section 1). For a loose override file (flag 0x4000):

| Change on disk | What the running game does |
|---|---|
| Same size, new bytes | **[E]** The next fresh load reads the new bytes. **[I]** Only when the old copy is no longer loaded (refcount 0 and freed); a locked/referenced node keeps the old data. |
| Shorter | **[E]** Short read -> retry loop in 0x032D53D8 -> the Reading thread hangs, the game waits on the file forever. |
| Longer | **[E]** Only the old cmpSize is read. **[I]** A zlib file fails to inflate; a raw file is cut off (ACMD / MSC / params read garbage or crash). |
| New file | **[E]** No node exists, the game never asks for it. |
| Removed file | **[E]** Open fails -> same retry loop -> hang. |
| File in a package (`<folder>/packed`) rebuilt | **[E]** Entries after the first changed file move; every one of them is read at its old offset. |

`tools/rf_diff.py OLD NEW` labels each of these; `tools/rf_diff.py RESOURCE --files PATCH_DIR` finds files on disk
that no longer match the table the game booted with.

Note: Sm4shExplorer rebuilds the table on every export, so after a size change the table on disk is right but the
running game's copy is not.

### The game's own reload (dev, off in retail)

- **[E]** The CheckModified thread 0x032E3DC0 -> 0x032DC504 runs every 5 ms (OSSleep 0x033FCBBC). It acts only when
  0x032DAEE8 is true (`[ctx+0x68] != 0`), the idle flag ctx+0x133FB8 is set (set at init 0x032E1034 and by 0x032DCA34
  when no request is pending, cleared by 0x032DCA78), and 500 ms have passed. It then locks ctx+0x30 and calls
  0x032DC4F0 -> (when ctx+0x133A75, set at init 0x032E1A88) 0x032DBD38.
- **[E]** 0x032DBD38 (needs 0x032DAEE8 and `ctx+0x133FA5 == 0`) opens `<root>resource<region>` with no ResThing,
  where root is the std::string at ctx+0x170. On open failure it loops with no sleep. If the header says `RF` and
  `+0x14` differs from the stored timestamp ctx+0x133A78, it reads and inflates the table and merges it with
  0x032DB358(ctx, entries, ..., 1):
  - an entry whose packOffset / cmpSize / decSize changed: update the node, flag 0x800, 0x032DB2BC (flag 0x20 DIRECT
    on the node **and every ancestor**), then 0x032D60BC(ctx, node, 1);
  - new entries: new nodes (0x032D72E0); removed entries: flag 4, sizes 0.
- **[E]** 0x032D60BC (reload one node): no data -> clear 0x40; locked -> set 0x40 and queue on ctx+0xC8380 (done by
  unlock 0x032D8E08 -> 0x032D8D40 when the count reaches 0); loaded and unlocked -> allocate (0x032D48C8,
  decSize+0x80), read (0x032D6000), free the old block (0x032D403C), set its owner (0x032D3578), store at +0x14.
  Release 0x032D66A8 also runs the pending reload, and frees modified (0x800) data at refcount 0.
- **[E]** Why it's off: the root string is a static std::string at 0x1057712C, initialised empty and never written,
  so `[ctx+0x68]` (its length) is 0 and 0x032DAEE8 is false. **[E]** It would also never fire on Sm4shExplorer
  tables: the timestamp it compares is always 0.

---

## 4. Training reset

- **[E]** The battle sequence's restart virtual 0x02FF5E7C calls the clear-all 0x02FB3498 among others.
- **[E]** The training restart step 0x02FBA350 walks the FighterManager (`[0x102F7024]`) entries: 0x02E49F94(fighter, 0),
  removes extra entries 0x02E44770, then 0x02E50D70 / 0x02E50F34.
- **[I]** Fighters are reset in place, not destroyed and recreated: no fighter-creation path (0x02E13048, 0x02E11C60)
  is reached from these. So the per-player loader, the ACMD holder and the vl file are not touched by a reset.
- **[?]** Confirm in game (a log of fighter creation / ACMD-add calls around a reset).
- What still points at script data during and right after a reset **[I]**: running ACMD agents (+4 into the file,
  until the next motion change), the fighter's articles / weapons with their own sets, effect and sound handles,
  the status (MSC) state. The safe point is inside the reset, after the clear-all and before the first frame that
  runs scripts, because every fighter is put into a fresh status / motion there (each re-binds by hash).

---

## 5. Feasibility and design

Both are feasible. Stage 1 is mostly reuse of the game's own code; stage 2 needs our own buffer swap.

### Stage 1: reload on a new match (patch 0136)

Goal: any change, including size changes and new files, is picked up when the next match loads its files.

1. **Host watcher (Cemu, C++)** **[design]**: poll the patch folder's `resource(<region>)` (the one the game booted
   from; the probe knows it from the FS log) for mtime + size, once a second. Treat it as changed only when it has
   been stable for ~1 s (Sm4shExplorer writes the table last; a half-written table is the main risk). Optional:
   `rf_diff`-style check that every loose file matches the new table before arming.
2. **Hook a safe point** **[design]**: the battle set-up that re-reads params (0x02E4E654, or its callers 0x0290FBC0 /
   0x02912B80 / 0x02FF6774) or the CSS entry. At that point no fighter of the next match is loaded yet. HLE hook
   (HookEntry on the first instruction); when armed, call the game's own refresh from the hook through PPCCoreCallback.
3. **Make the game's refresh run once** **[design, based on E]**:
   - give ctx+0x170 a root of `/vol/content/patch/` (write a guest std::string; or hook 0x032D51D0 / the open in
     0x032DBD38 to use the patch ResThing),
   - make 0x032DAEE8 return true only during our call (HLE-replace it; leave the CheckModified thread off),
   - make the timestamp differ (write ctx+0x133A78 = header +0x14 XOR 1 before the call),
   - take the context lock (ctx+0x30) as 0x032DC504 does, and only when the idle flag ctx+0x133FB8 is set,
   - call 0x032DBD38(ctx).
4. **New files**: for a graphic pack install, add them to Cemu's redirect tree (`fscDeviceRedirect_add`) before
   arming; mlc installs need nothing.
5. **Afterwards**: the merged nodes have 0x20 DIRECT; DIRECT reads use ctx+0x174's root and `data/` names, so the
   root string must stay set (or the DIRECT path must map onto the patch folder). Fighter files of the next match
   then load fresh from disk at the new sizes.

Alternative if the dev merge misbehaves **[design]**: do the merge in Cemu: parse the new table on the host, and for
each changed entry find the node (`resolvePath` 0x032D6CE4 via PPCCoreCallback, or walk the tree from the context),
write its cmpSize / decSize / packOffset, and, when it is loaded and unlocked, drop its data so the next request
reads it again. No new nodes: new files still need a restart. Less of the game's dev code, more of ours.

Risks:
- **[I]** The dev path was never shipped: 0x032DBD38 with a real root has not run in retail. The open has no sleep in
  its failure loop (busy hang if the table is missing at that moment); the merge sets DIRECT on ancestors (folder
  nodes, packages) and changes how they are read.
- **[E]** A node still locked when merged is reloaded on unlock (0x40 queue) at its new size: fine for data nobody
  reads by pointer, dangerous for a buffer something kept a pointer into. Hence the "no fighter loaded" safe point.
- **[E]** A removed file in the new table: flag 4, but anything that still asks for it by an old path hangs.
- **[I]** Partial writes (table updated, a loose file not yet): debounce plus the files check.
- **[E]** The 0122 resource heap guard (rollback) and anything that snapshots the resource heap: disable hot reload
  whenever netplay / rollback is on (probe `s_active`, `CEMU_SMASH4_NET` / RB environment).

Work: about 2-3 days including in-game testing (hook + watcher half a day, refresh call and root string a day, new
files / redirect and testing the rest).

### Stage 2: reload on training reset (patch 0137)

Goal: ACMD edits show up on the reset button, without leaving the match. Fighters are not recreated (section 4), so
the game will not re-read anything on its own.

1. **Hook** **[design]**: the training restart step 0x02FBA350 (or the clear-all 0x02FB3498), after it runs.
2. **Detect** which ACMD bins changed (host side, mtime + size; table refresh from stage 1 first if sizes changed).
3. **Swap per changed bin** **[design, based on E]**:
   - allocate a new guest buffer (resource heap 0x032D2AC8 or the general allocator 0x03374578) of the new size,
     copy the file in with `+4 = 2`,
   - let the game convert it: call the add path's converter (0x02BEE154 and our cave) on the new buffer, or add it
     through 0x02BEE1CC on a scratch set and take the file pointer,
   - point the holder's set node `{file, next}` (and +0x434 / +0x438) at the new buffer,
   - never free the old buffer during the match (running agents point into it until their next motion change; the
     reset puts every fighter into a new motion, so they rebind by hash to the new file). Leak it, or free it at the
     next match set-up.
4. **Params**: call 0x02EA5BC0 again to re-read / re-bind. **[?]** Anything that cached a param value at fighter
   creation (vl values, sizes) keeps the old one.
5. **MSC**: not in this stage. Needs its own research (section 2) first.
6. Off under netplay / rollback, as stage 1.

Risks:
- **[I]** Articles / weapons have their own sets (0x0320D478 / 0x0320D56C); a weapon alive across the reset keeps
  the old pointer (safe: the old buffer is kept). Their bins need the same swap to pick up edits.
- **[?]** Whether our ACMD-extension caves keep any state keyed by script pointer: check before shipping.
- **[I]** Effects / sounds started by the old script keep running; harmless.

Work: about 2 days for ACMD + params, plus MSC research (unknown, likely 2-4 days).

### What can be tested offline vs in game

Offline (this repo, no game):
- `tools/rf_diff.py` on two exported tables (sizes, moves, new / removed files).
- Emulating the merge 0x032DB358 and the ACMD converter on extracted code (unicorn) with synthetic tables.
- Building Cemu with the patches; checking the hooks' first instructions are displaceable (CanDisplace).

Needs the user's game:
- A log of FS opens per match and per training reset (which files load when, whether a rematch re-reads).
- Whether a training reset creates fighters (log 0x02E13048 / 0x02E42088 calls).
- That the forced dev refresh works in retail (no hang, DIRECT reads resolve, fighter loads afterwards).
- Timing of the refresh on a full table.
- How the user installs mods (graphic pack or mlc), which decides the redirect step.

---

## Recommended build plan

1. **0136 log only** (half a day): probe logs FS opens with a per-match / per-reset marker, fighter creation and ACMD
   adds. Run by the user once: answers the [?]s above.
2. **0136 stage 1** (2-3 days): watcher, safe-point hook, forced dev refresh (fallback: Cemu-side node patch), redirect
   additions, disabled under netplay / rollback. Test: change a param and an ACMD bin (same size, then larger), new
   match, see the change; then delete a file and add one.
3. **0137 stage 2** (2 days): training-reset hook, ACMD buffer swap through the game's converter, param re-bind.
4. **MSC** research and swap (later).

## Open questions (the user's game)

1. Are a fighter's files released between matches, and between a rematch with the same fighters?
2. Does a training reset recreate fighters, or reset them in place?
3. Mods installed as a graphic pack or into the mlc / game folder?
4. Does the forced dev refresh (0x032DBD38 with a real root) run cleanly in retail, and how long does it take?
5. MSC runtime: is the `.mscsb` interpreted from its buffer, and what keeps pointers into it?
