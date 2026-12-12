# Cemu patches: Smash 4 rollback netplay

Rollback netplay for Smash 4 runs in Cemu (docs/rollback-netplay.md). The Cemu changes are kept here
as patches against one pinned Cemu commit; you build Cemu yourself.

- Base: `cemu-project/Cemu` commit `29f2f1fae4631e2317977debd9eacd55cc28dd7d` (2026-10-22).
- Patches, applied in order: every `patches/0*.patch` at the top level, 0101 - 0147 (phase 3's fold, "The folded stack
  (0101 - 0119)" below, and GekkoNet, "GekkoNet (0120 - 0121)" below, with run 66's fix 0122, run 67's 0123 and run 68's 0124; stage 2's
  two Cemus, "Two Cemus (0125 - 0127)" below, with run 70's fix 0128, run 71's diagnostics 0129, run 72's replay fix 0130 and run 72's
  N4 crash fix 0131, with run 73's fix for its choppy picture, 0132, and run 74's fix for 0132's crash, 0133, and run 75's fix for its choppy tags and effects and its GPU crash, 0134, and run 76's fix for the fighters a frame behind after the 4-frame batches, 0135, and run 77's fix for its rollback rate (both fighters choppy on both sides), 0136, and run 78's input delay from the link (DK still choppy), 0137, and run 79's fixes to it with the N4K A/B (run 72's draw path), 0138, and run 82's lower delay (Orca's rule), the press-to-use probe and a cheaper heap check per rollback, 0139, and run 83's N7A crash fix (a model's per-bone buffers) with the head / face lag probe, 0140, and run 84's head lag measurement with a wait for the faces' palettes after a batch, 0141, and run 85's N9A crash fix (a model's member in the rendering area) with the rendering heap's frees quarantined and the faces measured on the GPU, 0142, and run 87's less delay (the local input taken at the game's read, the other side's late records caught off a side channel, the display path measured), 0143, and run 86's crash family's fix (run 72's draw path by default for host / join, NU's command manager's update nodes retired once, the faces' measurement at the DMA'd block), 0144, and run 88's countdown without lockstep (the start held until a stable round trip and agreed, the auto delay decided there), 0145, and run 89's N13C crash fix (the effect manager's end marker kept off the pending display lists, the GPU's indirect buffers checked, the GPU waits bounded), 0146, and the friend kit for run 91 (two PCs over a VPN: each side's own controller, the results screen confirming only the local player, the hello's exe and mod files check, run 90's bad GPU call cut at its list's end), 0147).
- GekkoNet (`HeatXD/GekkoNet`, BSD-2-Clause) commit `5d7b05cd8cc067e890b34d3c7757c707145fd408` (2026-12-02), cloned into
  `dependencies/GekkoNet` (0120 builds it; not a patch). Its licence and its libraries' (asio, zpp_bits) are in
  `THIRD_PARTY_NOTICES.txt`, which the artifact carries.

| patch | what |
|---|---|
| `patches/0101-smash4-hooks-cpu-memory.patch` | The squash of 0001 - 0070, 1 of 6: the CPU and memory hooks (CMakeLists, GamePatch, the recompiler's clock and its traced-pass guard, the HLE census, MMU, MemMapper) |
| `patches/0102-smash4-hooks-coreinit.patch` | The squash, 2 of 6: the coreinit and VPAD hooks (clock, heaps, threads, FS, the pad read) |
| `patches/0103-smash4-hooks-sound.patch` | The squash, 3 of 6: the AX hooks |
| `patches/0104-smash4-hooks-gpu.patch` | The squash, 4 of 6: the GX2 and Latte hooks |
| `patches/0105-smash4-probe-rollback.patch` | The squash, 5 of 6: `src/Cafe/Smash4/Smash4Probe.cpp` / `.h` as 0001 - 0069 left them |
| `patches/0106-smash4-rollback-defaults.patch` | The squash, 6 of 6: 0070 unchanged (phase 2's final defaults) |
| `patches/0107-smash4-fold-present-wait.patch` - `patches/0119-smash4-fold-gpu-check.patch` | Dead code out, one family each, and a startup line for each removed setting given (the list below) |
| `patches/0120-smash4-gekkonet-build.patch` | Phase 3 stage 1, 1 of 2: GekkoNet's `GekkoLib` in the build (static, linked into CemuCafe), and `src/Cafe/Smash4/Smash4Net.h` / `.cpp`: a GekkoNet session and the mapping of its events onto the probe's saves, restores and re-runs (nothing calls it yet) |
| `patches/0121-smash4-net-stress.patch` | Phase 3 stage 1, 2 of 2: `CEMU_SMASH4_NET=stress`, a `GekkoStressSession` driving the rollbacks (the mode `net`); NET unset changes nothing |
| `patches/0122-smash4-resource-heap-guard.patch` | Run 66's crash: no rollback back past the file resource heap's allocations or frees (its control block is in the snapshot, its blocks aren't), in every mode; net mode's corrections from 240 again |
| `patches/0123-smash4-even-rerun-passes.patch` | Run 67's crash, garbled HUD and choppy DK: a batch re-runs an even number of draw passes (one frame further back where needed), so NU's command buffer half (outside the snapshot) is the save point's after a restore |
| `patches/0124-smash4-cm-half-recover.patch` | Run 68's P199 (garbled HUD, choppy DK again): after a batch left odd, the next batches go back past the seam it left (two frames) or one frame further anyway, so the command buffer's half is the save point's again; slips and recoveries counted |
| `patches/0125-smash4-net-game-session.patch` | Phase 3 stage 2, 1 of 3: Smash4Net's game sessions (the UDP link, the hello and the match agreed at the frame-0 barrier, the simulated link, pacing, GekkoNet's desync check, the recording and its replay, the 32-byte pad record) |
| `patches/0126-smash4-pad-calls.patch` | Phase 3 stage 2, 2 of 3: `VPADRead` / `KPADRead(Ex)` name their pad to the probe (`OnPadCall`) |
| `patches/0127-smash4-net-host-join.patch` | Phase 3 stage 2, 3 of 3: `CEMU_SMASH4_NET=host` / `join` / `replay` in the probe: virtual pad reads from both ports' records, predicted frames re-run, the hello's hashes, a desync's V lines and dump, `smash4_net_result.txt` |
| `patches/0128-smash4-net-window-before-agree.patch` | Run 70's N1 (a desync at GO): the prediction window the probe asks for before the agreement (0 before `RB_FROM`) is handed to GekkoNet when the agreement makes its session, so it waits instead of predicting from its first frame; the agreed line and a `[net] 0128:` line say the window at the start |
| `patches/0129-smash4-gpu-guard-device-lost.patch` | Run 71's N3 (the guest's Vulkan device lost 9 ms after a restore, 28 frames after a KO): diagnostics with protection. Latte's draws checked before Vulkan gets them (garbage counts, instances, ranges and Cemu's 32-bit sums that wrap: not drawn, logged); every pipeline with robust vertex inputs; GX2DrawIndexedEx's index data kept and moved like the binds; VK_EXT_device_fault, VK_NV_device_diagnostic_checkpoints and the probe's `[rb] 0129: GPU FATAL` report (the frame, the last restore, the last command buffers and draws); the replay mispredicting (`CEMU_SMASH4_NET_REPLAY_PREDICT` / `_LAG` / `_SCHEDULE`): a game session's corrections on one Cemu |
| `patches/0130-smash4-net-replay-any-build.patch` | Run 72's repro (N3's recording, made on 0128, refused on 0129: "the recording's build or setup differs: build: ..."): `CEMU_SMASH4_NET_REPLAY_BUILD=any` plays a recording of another build of this series, its hello's `patches` and `build` let through and logged (the result file, the screen, the checksum log); the protocol, GekkoNet's commit, the game's hashes, the window, the input size, the seeds and the match still compared, every frame still checked against the recording; the default stays strict; the hello's patch list 0101-0130 |
| `patches/0131-smash4-cm-half-keep-guard.patch` | Run 72's N4 retry (both Cemus crashed at frame 2812, 0.2 ms after a restore, after DK's KO: NU's command manager called a node at its buffer half's +0x140 whose vtable word was an address): `CEMU_SMASH4_RB_CM_KEEP` (on by default; `count`; `0` / `off`) keeps the command buffer's half in use (to its write pointer, the lists being built, the small allocator) with each save point and puts it back at a restore on that half with the command manager idle; `CEMU_SMASH4_RB_CM_GUARD` (on; `0` / `off`) checks each node's vtable before the command manager calls it (a bad one is not run, with the rest of its list); the crash report names a ctr that isn't code; the hello's patch list 0101-0131 |
| `patches/0132-smash4-cm-merge-render-nodes.patch` | Run 73's N4 (0131: no crash, but a choppy picture at full speed; 0129's draws a third of run 72's): 0131's put-back dropped the scene nodes the live frame's render added to the command buffer's half after the live save, so the present after every restore drew no scene. `CEMU_SMASH4_RB_CM_MERGE` (on by default in 0132; 0133 turns it off by default: it crashed run 74) merges the save point's half with the live save at the step return and the half now: the save point's part put back, the render's later links and nodes kept (put back whole where they can't be merged, counted); a 600-frame `0132:` line with the merges, the keep's copy times and the presents' GPU draw counts (none right after a restore: a stale picture); the hello's patch list 0101-0132 |
| `patches/0133-smash4-last-render-merge-off.patch` | Run 74's N4 (0132): both games crashed after GO at the same frame, NU's command manager's draw-item walk (0x036DECC4) reading an item whose object word was 0: 0132's merge kept the render's nodes over the save point's step part, whose draw items they point at. `CEMU_SMASH4_RB_CM_MERGE` off by default (the half put back whole, as 0131); instead the batch's last re-run pass's scene render is made (`CEMU_SMASH4_RB_LAST_RENDER`, on by default) and its present is the first after the batch, the live render's present taken back at the restore: one present a frame, each with a scene. The walk's items checked at 0x036DED68 (a bad one ends the list, logged; `CEMU_SMASH4_RB_CM_GUARD`); the crash note names the walk and lists the registers pointing into the command buffer; 600-frame `0133:` lines; the hello's patch list 0101-0133 |
| `patches/0134-smash4-last-pass-lists-in-place.patch` | Run 75's N4 (0133): the stage smooth but the fighters' effects and tags choppy, then a GPU crash on a display list's placeholder word (0xCAFEBEEF, run 50's / 51's registers): 0133's last re-run render called the lists of the frame before its kick at their arena addresses, while the re-run pass had built them in 0055's scratch buffer, so the arena still held the predicted frame's lists (and placeholders no render filled). `CEMU_SMASH4_RB_LAST_LISTS` (on by default): the batch's last re-run pass builds its lists in place; a 600-frame `0134:` line counts the calls and presents after a batch by whose lists they call; the crash note flags 0xCAFEBEEF in a host register; the hello's patch list 0101-0134 |
| `patches/0135-smash4-redirect-every-depth.patch` | Run 76's N4 (0134): no crash, the pacing right (the clip's timer: 182 game frames over 184 vsyncs), but the fighters and their tags a frame behind on the present right after each batch of 4 frames (matched with the checksum log through the timer), the 2-frame batches clean. The one path the probe takes only for deep batches is 0057's `auto` (every re-run pass built in place); `CEMU_SMASH4_RB_DL_REDIRECT` now defaults to on (the redirect at every depth, the last pass in place by 0134); a 600-frame `0135:` line counts the batches and the presents after them by length; the hello's patch list 0101-0135 |
| `patches/0136-smash4-net-input-tag.patch` | Run 77's N4 (0135): no crash, no desync, 0134's and 0135's counts clean and the pacing run 76's, but "both characters appeared choppy for both the host and the guest": a batch on 63 % of the guest's frames, the local fighter (never predicted) choppy too, so the choppiness goes with the batches. 0125's frame tag in the pad record made GekkoNet re-run every frame run on a prediction (it compares whole records): 43 % of the guest's batches (the host's about 80 %, run 76) re-ran inputs that were right. `CEMU_SMASH4_NET_TAG=input` (the default): the records untagged, so only a real misprediction rolls back; a correction bringing other records takes its frames' G lines again, the match's end is decided once its frame is final; the hello says the mode. `=frame`: 0125's (the A/B). Counted: a `[net] 0136:` line (corrections bringing other inputs / the same, G lines taken again, the match end held) and an `[rb] 0136:` line (the presents after a batch by the display lists they called); the hello's patch list 0101-0136 |
| `patches/0137-smash4-net-auto-delay.patch` | Run 78's N4 (0136, both sides' files and a clip of the guest's window): no desync, "Mario was somewhat less choppy but DK seemed about the same". 0136 cut the batches to 27 % of the guest's frames (1030) and 10 % of the host's (391), all real mispredictions of the other player (the guest's of DK's tape stick, the host's of Mario), 21 % / 34 % of them changing the game's state; the clip shows the fighters now and then a frame behind at a batch's present (Mario 24 % against 8 %), so Mario (local on the guest) got better with fewer batches while DK, the guest's remote fighter, is corrected by each of them. The rate left is the link's: delay 2 frames against a one-way trip of about 3.5. `CEMU_SMASH4_NET_DELAY=auto` (the default): when the window opens each side raises its delay to its one-way trip in frames (GekkoNet's round trip), 2 - `CEMU_SMASH4_NET_DELAY_MAX` (4); a number fixes it (the A/B: `N4F_host.bat` / `N4F_join.bat`, 2). Counted: `[net] 0137: input delay ...` at the decision and `[net] ... 0137:` every 600 frames (corrections by what the other inputs changed and how many changed the state, G lines taken again / differing, rollbacks by depth); the hello's patch list 0101-0137 |
| `patches/0138-smash4-delay-before-go-n4k.patch` | Run 79's N4F (delay 2) and N4T (frame tag), both "still choppy", no desync: N4F as run 78 (guest 1030 corrections, host 394), N4T 2512 / 2447. 0137's two faults the logs show: the window opens at RB_FROM (frame 240, 20 frames after GO), so `auto` would raise the delay after GO (2 inputs left out); a correction bringing the same records (frame tag only) was counted as buttons. Now the delay is decided at the session's first frames once GekkoNet has a round trip (before GO), and those corrections have their own count. N4K (`N4K_host.bat` / `N4K_join.bat`): run 72's draw path (`CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`) with 0131's node guard and 0133's walk check on, said at start (`[rb] 0138: the draw path: ...`); the hello's patch list 0101-0138 |
| `patches/0139-smash4-orca-delay-press-probe-ties.patch` | Run 82's N6A / N6B (0138, the delay cap raised to 8): no desync, "very smooth visually but the input delay was high" (5 - 7 frames). `CEMU_SMASH4_NET_DELAY=auto` now takes Orca's rule: the fewest frames, `CEMU_SMASH4_NET_DELAY_MIN` (1) - `CEMU_SMASH4_NET_DELAY_MAX` (6, was 4), that leave at most `CEMU_SMASH4_NET_ROLLBACK_MARGIN` (1.75, 0: run 82's rule) frames of the one-way trip to rollbacks (run 82's trips: 4 - 5 instead of 5 - 7), decided before GO as 0138 does. The press-to-use probe (read only): each press from rest this side sends, matched to the frame the game's frames-since-press counter (ControlModule's struct +0x51 + 2 n) goes back to 0 (`[net] 0139: press N: ...`, a 600-frame summary with the path to the screen): delay D gives D + 1 frames plus the game's own. `CEMU_SMASH4_RB_HEAP_CHECK=ties` (the default in a netplay game session): 0023's walk before a restore on the first restore and every `CEMU_SMASH4_RB_HEAP_WALK_EVERY`-th (30), 0025's ties checked at their blocks (about 0.9 ms less a rollback); the hello's patch list 0101-0139; run 83's bats N7A / N7B / N7C |
| `patches/0140-smash4-actor-bone-buffers.patch` | Run 83's N7A guest (0139) crashed at frame 2874 (pc 0, lr 0x037168CC, at a live save): NU::ActorObject's destructor released its per-bone parameter buffers (+0x9C, the loop 0x03716870) and one had the vtable word 0xFFFFFFFC, at an address that was an instance 0046 tore down at 2712 and 0060 deleted. Guards at the loop's vtable read (0x037168BC) and the whole-model buffer's (0x03716AD0) leave such an object (counted, the first 16 logged; `CEMU_SMASH4_RB_BONEBUF_GUARD`), the probe's own calls into the game are named (crash stage, the call, a ring of the instances they let go), every live save checks the per-bone buffers of the ActorObjects the probe knows (`CEMU_SMASH4_RB_BONEBUF_SCAN`), and run 83's head / face lag is probed: the bone-bound parts' buffer stamps and matrices counted per scene render, after a batch apart (`CEMU_SMASH4_RB_BONE_REDO`: `count`, `on` recomputes them after a batch, `0`). Run 84's bats N8A / N8B / N8C (run 83's N7A / N7B / N7C with 0140). |
| `patches/0141-smash4-face-palettes.patch` | Run 84 (0140): no crash, every side to the end with no desync, the faces still a frame behind now and then. 0140's counts rule out the stamp cache (none carried after a batch) and show the render after a batch's "same 64 bytes as the render before" (75 - 92 %) is the same game frame drawn twice (the dropped live render K and the batch's last render; lower on the hosts, where the re-run changed the remote fighter more often). The bone-bound parts read their bone from the model's NU::MatrixPalette (0x0370F1C8 from 0x036DAA50), written by ActorObject::SetBoneMatrices (0x0370F814) once per NU::CommandManager epoch (outside the snapshot); where it's called isn't in the code read. 0141 counts SetBoneMatrices by thread, pass and gate, and each part's palette in a render as rewritten since the render before or not (with its age), by render (after a batch, the first live one after, others); after a batch an animated palette not rewritten since the render before is waited for (`CEMU_SMASH4_RB_FACE_WAIT`: `on`, `count` the A / B, `0`; `CEMU_SMASH4_RB_FACE_WAIT_US` 1000). Run 85's bats N9A / N9B / N9C. |
| `patches/0142-smash4-teardown-quarantine.patch` | Run 85's N9A (0141): the guest crashed at frame 2671 in the model teardown 0x0341EE14 (the model 0x13A616C0's +0x2A0, an NU::ShaderParameterBuffer at 0x41858840 in the rendering area, had word 0 = 1; read at 0x0341F18C); the faces' palettes were rewritten before every render after a batch (waits 0), the lag still seen. 0142 checks the teardown's and the model destructors' vtable loads (15 sites; a bad member left, not released: `CEMU_SMASH4_RB_TEARDOWN_GUARD`), quarantines the rendering heap's frees made while rollbacks run or in the probe's calls (NU::ThreadSafeTLSFHeapAllocator's free 0x036D3D5C: held until out of reach and 4 saves past the last batch, poisoned, compared at the release; a double free not made; a taken-back free the re-run doesn't make given back: `CEMU_SMASH4_RB_QUARANTINE`, `CEMU_SMASH4_RB_QUARANTINE_MB`), checks the +0x2A0 / +0x790 of the models 0046 handled after each batch, adds the registers' objects and the back chain to the crash report and TD lines to the checksums log, and measures which palette epoch the GPU drew each face part with against its body (`CEMU_SMASH4_RB_FACE_GPU`). 0141's wait defaults to `count`. Run 86's bats N10A / N10B. |
| `patches/0143-smash4-late-input.patch` | Run 87, less delay (Brawl Online's / Orca's latency cuts). The late input (`CEMU_SMASH4_NET_LATE`: `on`, the default for host / join with `CEMU_SMASH4_NET_TAG=input`; `count`; `off`): `CEMU_SMASH4_NET_DELAY` is the press-to-use D, GekkoNet's local delay D - 1, this side's record added and sent at the game's live read in step P (lands at P + D; 0142: P + D + 1), a tape's or no pad's at the scene step, the boundary's add a fallback; a mirror of GekkoNet's InputBuffer rules; the records also on the link's side channel (a control datagram sharing GekkoNet's datagram's simulated draw), the other side's read at the scene step before each live frame: a record GekkoNet mispredicted replaced before the step (a late catch, LC lines), GekkoNet's later correction with the same records answered from the held saves (a no-op load, LN lines), a catch never confirmed ends the session as a desync. `count`: 0142's path, the catches counted. The hello refuses a mix. The display path measured (the guest's swap to Latte's, `SwapBuffer`'s parts, presents shown within 1 / 2 / 3+ presents via `VK_KHR_present_wait`), the swapchain's line, `CEMU_SMASH4_VSYNC` (the Vulkan present mode). The auto delay decided at battle frame 180 - 200 on the median of the round trips sampled since the session's start. Run 87's bats N11A / N11B / N11C (run 86's N10B draw path). |
| `patches/0144-smash4-retire-lists.patch` | Run 86's N10A crash family (N7A, N9A, N10A: a NU::ShaderParameterBuffer deleted while held): 0131's put-back wrote the command manager's retire list being built (+0x50 / +0x58) and the half's bytes back at a restore, so the save point's CommandUpdateConstantBuffer nodes, already retired by the timeline that went on, were retired again by the re-run's hand-overs (an internal reference released twice), and the live list was never retired. Host / join sessions now run run 72's draw path unless the bat sets it (`CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`; a startup line says which and why); the retire counter on every path (0x036DF964 / 0x036DF998 hooked: a node retired again with no construction between, 0 expected; the 600-frame "0144:" line); the fix for the old path (`CEMU_SMASH4_RB_CM_RETIRE_FIX`, on: the live list's dropped nodes retired first, the save point's list relinked with its nodes not retired since); a restore's reach in a net session GekkoNet's window + 4 (10); 0142's quarantine `keep` by default for host / join; 0142's face measurement records the block at r21 (the buffer's mapping), not r23 (the locked cache), and logs the first stream-out draws' vertex resources against the palette records (kinds 5 / 6 in 0049's ranges), its time in the 600-frame line. Run 87's bats unchanged but for the comments and `CEMU_SMASH4_RB_CM_RETIRE_FIX=on` |
| `patches/0145-smash4-free-countdown.patch` | Run 88 (the delay fixed at 2): smooth after GO, but the "3, 2, 1, GO!" laggy on every link (55 - 58 fps on N12A / N12B's ~200 ms): 0144's countdown ran in lockstep (the window 0 before `RB_FROM`), every frame waiting a round trip. The countdown without lockstep (Slippi's way; `CEMU_SMASH4_NET_COUNTDOWN=free`, the default for host / join): the players get control in battle frame 221 (`CEMU_SMASH4_NET_CONTROL_AT`; FighterManager::start_battle 0x02E4FBDC sets FighterManager +0xA7 at 0x02E4FC04, the fighters' input code reads it at 0x0274FF04), every pad record before it is the filler (every port at rest) on both sides, so GekkoNet's prediction is always right there: the window open, nothing corrected, neither side waiting; lockstep from 221 to `RB_FROM` (232 by default with it; a file resource heap change before it keeps the window 0 for 2 frames after it, not 6: 11 - 13 frames). GekkoNet's start held (`CEMU_SMASH4_NET_HOLD_MS`, 750 ms at least) until the link's round trip is stable, the delay decided there, frame 0's records sent and the start agreed (the host plans it, the guest starts at its estimate of the host's time). `CEMU_SMASH4_NET_DELAY=auto` on the hold's round trip with the floor 2 and the margin 2.4: 2 up to 146.7 ms, 3 to 180, 4 to 213.3, 5 to 246.7, 6 above (fitted to runs 87 / 88's rollback depths). The re-run's draw side not skipped (why: "0145" below) |
| `patches/0146-smash4-eft-marker-gpu-guard.patch` | Run 89's N13C guest (delay 2, ~200 ms) froze at frame 1685 and Cemu died on the GPU thread: an indirect buffer calling the effect library's shader display list 0x48768500 with the size word 0xCAFEBEEF (Latte's "Size 0x747180bc" is the end it computed), then reads past guest memory and a 13 GB dump. The effect manager writes 16 words of 0xCAFEBEEF at its arena's pointer after each frame's effect lists (0x032EFE00); in a re-run pass 0055 redirects, the pointer runs short and the marker lands inside a pending display list, which the GPU reads when it's called late or through 0057's copy at the next restore (run 89: a render running late and two batches back to back). The marker written by the probe and not over a pending list in a re-run pass (`CEMU_SMASH4_RB_MARKER`); Latte's indirect buffers checked against the display lists begun, GX2's pool and the probe's buffers, a bad one not run (`CEMU_SMASH4_GPU_IB_GUARD`), a command buffer error skipping the rest of its buffer with a bounded dump; TCL's waits for the GPU in a session bounded: a GPU finishing nothing for `CEMU_SMASH4_RB_GPU_STALL_MS` (10 s) ends the session with "the GPU stopped" (run 89's freeze). Run 90's bats N14A / N14B (why: "0146" below) |
| `patches/0147-smash4-friend-kit.patch` | The friend kit (F1, run 91): two PCs over Radmin VPN, each player on their own controller. `CEMU_SMASH4_NET_PADS=remap`: each side's Controller 1 plays its own port, a stand-in pad (`CEMU_SMASH4_NET_OTHER_PAD`, auto: the next controller Cemu has) the other side's; the hellos compare the stand-in's controller type with the other side's own. `CEMU_SMASH4_NET_PEER=any` (the host): the socket on every interface, the peer learned from the first hello. The results screen (`CEMU_SMASH4_NET_RESULTS`, auto): the other side's slot's "confirms here" bit (PLAYERINFO 0x10472888 + slot x 0x3A0 + 0x54, bit 31) cleared at the builder's read (0x0218117C), so only the local player confirms; the fallback reads the other side's pad as unplugged. The hello's hashes: the RPX Cemu loaded (run 90 hashed /vol/code, which Cemu doesn't mount) and the update's patch folder, with plain refusals naming the folders that differ. Run 90's N14AJ command buffer error: a GPU call into a pending display list cut at that list's end (0146's guard kept behind it). Bats `cemu/phase3/F1_host.bat` / `F1_join.bat`, guide `docs/friend-beta-guide.md` (why: "0147" below) |

Phase 2's patches (0001 - 0070) are in `patches/phase2-history/` as text: the workflow doesn't apply them; 0101 - 0106 are the same
tree. Each one's section below stays as its history:

| phase 2 patch | what |
|---|---|
| `patches/phase2-history/0001-smash4-rollback-probe.patch` | Probe: logs battle seeds, clock seeds, threads, time reads, heap creation, frame times and which memory a battle writes; can force the seeds |
| `patches/phase2-history/0002-smash4-rollback-probe2.patch` | Probe 2 (phase 0, on top of 0001): CPU time per battle logic step for every guest thread, logic steps per input read / per presented frame, which thread reads the pads, Latte's writes into guest memory, snapshot save / restore timings |
| `patches/phase2-history/0003-smash4-rollback-determinism.patch` | Determinism (phase 1, on top of 0001 + 0002): seeds from settings, a virtual clock on the battle's logic thread, one logic step per main-loop pass, an input tape (record / replay) of the three pad reads, per-frame checksums of the battle memory with dumps on a mismatch |
| `patches/phase2-history/0004-smash4-rollback-gameplay-checksum.patch` | Gameplay checksum (phase 1, on top of 0001 - 0003): with each checksum a G line hashing the battle itself (fighters, weapons, items, the RNG, the game speed, the stage's collision) through the game's pointers, with no addresses; V lines with the decoded values; dumps of those objects |
| `patches/phase2-history/0005-smash4-rollback-match-end-freeze.patch` | Match-end freeze and match records (phase 1, on top of 0001 - 0004): the load hold puts the victory screen's portrait loads, which set the match-end freeze's length, on a fixed frame; the G lines gain the match clock, the FighterManager's battle words and each FighterEntry's match record (stocks, KOs, falls); L lines log the held loads |
| `patches/phase2-history/0006-smash4-rollback-match-end-remake.patch` | Match end and the re-make hold (phase 1, on top of 0001 - 0005): the match's end from the game's own state (the FighterManager's game-set byte) as an `E ... match_end` line, where netplay's session ends; the victory screen's fighters re-made on a fixed frame (the re-make gate); the victory controller traced per player; 0005's load hold off by default (it never ran) |
| `patches/phase2-history/0007-smash4-rollback-snapshot-harness.patch` | Rollback harness (phase 2, on top of 0001 - 0006): the battle's region set saved at every frame boundary (write-watched dirty pages, a ring of per-frame deltas), restored, and the frames since re-run inside the scene-step hook without drawing; the sync test, the misprediction test and the save-only ground truth (`CEMU_SMASH4_RB`); effect requests de-duplicated in re-runs; the AX tick held during re-runs; write attribution by thread; K / Q / Y lines |
| `patches/phase2-history/0009-smash4-rollback-park-watchdog.patch` | Parking and the watchdog (phase 2, on top of 0001 - 0008): saves and restores only with the render threads idle (they're parked at the step's return), their own bytes kept in the snapshot; a watchdog logging every guest thread when the game stops progressing after a rollback; KB / KR lines and the checksum log flushed every frame from the first rollback |
| `patches/phase2-history/0008-smash4-rollback-whole-passes.patch` | Whole passes (phase 2, on top of 0001 - 0007): the snapshot at the step's return, and a rollback re-runs whole main-loop passes (draw side and render threads included) instead of only the scene step; GPU command memory (GX2's command pool, display lists) never restored or compared; GX2 work counted by phase; Q lines name the differing G fields, W lines the values; attribution by the logic thread's phase, A lines |
| `patches/phase2-history/0010-smash4-rollback-effects-rewound.patch` | Effects rewound (phase 2, on top of 0001 - 0009): the effect heap is a region of the snapshot and the effect manager is no longer left out, so effects go back with the battle as one system (run 3 hung in the manager's lists, whose nodes the restore put back under it); re-runs make their effects again and the request hooks check them against the first run; parked threads' heap operations no longer skip rollbacks; the watchdog reads saved contexts big-endian |
| `patches/phase2-history/0011-smash4-rollback-crash-reports-clock-hunt.patch` | Crash reports and the clock hunt (phase 2, on top of 0001 - 0010): unhandled exceptions, abort(), C++ throws and invalid CRT parameters reported in the probe log with the rollback state; GX2RSetAttributeBuffer with an offset past its buffer uses offset 0 and is reported; one lock for the probe log; a one-pass hunt for the match clock's source (H lines) and watched words around rollbacks (WW lines) |
| `patches/phase2-history/0012-smash4-rollback-after-eft-watchpoints-dumps.patch` | The area after the effect heap, watchpoints and crash dumps (phase 2, on top of 0001 - 0011): region `aft` (the battle state the logic thread writes in its step right after the effect heap); hardware watchpoints on the match clock and its candidate sources for two frames; first-chance access violations reported with a minidump |
| `patches/phase2-history/0013-smash4-rollback-anim-heap-traced-step.patch` | The animation heap and the traced step (phase 2, on top of 0001 - 0012): 0012's hardware watchpoints removed (they broke the recompiler's dispatch); region `anim`, the whole model animation heap, replaces `aft`; one live step run in Cemu's interpreter, logging every instruction that changes the match clock and every load from outside the snapshot (T lines) |
| `patches/phase2-history/0014-smash4-rollback-traced-passes.patch` | Traced passes (phase 2, on top of 0001 - 0013): the recompiler kept out of a traced pass (0013's trace never ran: Cemu's interpreter enters recompiled code at every call), and the pass after each of the first two restores traced: the match clock's writes and the step's and draw side's loads from outside the snapshot, the exact guest state in a crash report |
| `patches/phase2-history/0015-smash4-rollback-clock-source-batch-trace.patch` | The clock's source and the whole batch traced (phase 2, on top of 0001 - 0014): a traced pass follows each write of the match clock back through its loads and stores (taint), a rollback's trace covers its whole re-run batch, crash reports add the last loads and where the GPRs point |
| `patches/phase2-history/0016-smash4-rollback-gpu-cmd-per-battle.patch` | GPU command memory per battle (phase 2, on top of 0001 - 0015): display lists left out only for the bytes they used (from GX2EndDisplayList) and only from the battle they belong to (stale menu lists had left the match clock's object and run 8's crash chain out of the snapshot); in-step writes inside left-out bytes listed |
| `patches/phase2-history/0017-smash4-rollback-sound-handles.patch` | Sound handles (phase 2, on top of 0001 - 0016): a sound handle's release holds its refcount decrement until no rollback can reach before it, a restore undoes the references taken and drops the releases held after its save point, a handle on a dead object reads as finished; V lines print the weapons' energies and the ground pools' hashes |
| `patches/phase2-history/0018-smash4-rollback-sound-starts-render-present.patch` | Sound starts, the rendering area, presents (phase 2, on top of 0001 - 0017): a re-run's sound start that matches the first run's keeps the first run's voice, and the voices nothing asks for again lose their reference at the batch's end; the rendering area `0x36600000`-`0x42220000` is in the snapshot (run 11 crashed on a render object the draw side had torn down); the GPU is drained before a restore and the restored pages reported to its buffer cache; re-run passes present nothing and don't wait for vsyncs; traced passes off by default; V lines print positions' and speeds' bits |
| `patches/phase2-history/0019-smash4-rollback-render-threads-cond-wake.patch` | Render threads' bytes, condition wake-ups (phase 2, on top of 0001 - 0018): in the rendering area only the logic thread's bytes go back (run 12 deadlocked on NU's command manager handshake that 0018 restored); after a restore the conditions parked threads wait on are woken; display list calls that don't start with a packet are counted and logged |
| `patches/phase2-history/0020-smash4-rollback-teardown-hold-render-out.patch` | Teardowns held, rendering area out (phase 2, on top of 0001 - 0019): the rendering area is left out of the snapshot again (runs 12 and 13 broke NU's command manager); the model render data's teardown (run 11's crash) is held while a rollback can reach it, dropped by a restore before it and made once out of reach; its release loops skip dead entries |
| `patches/phase2-history/0021-smash4-rollback-destructor-releases-dl-blocks.patch` | Destructor releases held, display-list blocks, rollback time (phase 2, on top of 0001 - 0020): every release a model destructor makes through a vtable is held while a rollback can reach it (run 14 crashed at the next one after 0020's); a display list's whole heap block (64 KiB - 2 MiB) is left out of the snapshot; each rollback's real time split by guest thread (KT lines) |
| `patches/phase2-history/0022-smash4-rollback-deferred-frees-sound-sites-waits.patch` | Deferred frees, all sound starts, waits (phase 2, on top of 0001 - 0021): the effect library's deferred frees held while a rollback can reach them and its lists in the snapshot (run 15 froze in a free from that flush); the sound de-dup on all nine start paths, in the step and after it; the logic thread's waits during rollbacks logged |
| `patches/phase2-history/0023-smash4-rollback-skip-scene-render-heap-check.patch` | Scene renders skipped, heaps checked (phase 2, on top of 0001 - 0022): the scene render thread doesn't draw re-run passes (run 16: 14.4 ms of each rollback waited on it); the snapshot's heaps are walked around every restore and held operation, the first damage logged and rollbacks stopped |
| `patches/phase2-history/0024-smash4-rollback-gpu-writes-heap-repair-clean-stop.patch` | GPU writes in heaps, heap repair, clean stops (phase 2, on top of 0001 - 0023): GPU-written ranges in heap regions stay in the snapshot (run 17's effect heap damage); a heap damaged by a restore is restored again whole; rollbacks stop only at a batch's end, with the sound settled; the draw side's wait for the scene render skipped in re-run passes |
| `patches/phase2-history/0025-smash4-rollback-heap-ranges-by-block.patch` | Left-out heap ranges tied to their block (phase 2, on top of 0001 - 0024): GPU-written ranges in heaps left out again (0024's kept effects on screen), every left-out range inside a heap put back once its heap block isn't the same allocation; the draw side's wait for the scene render made again in re-run passes (run 18's every-frame hang) |
| `patches/phase2-history/0026-smash4-rollback-bad-dl-display-waiters-waits.patch` | Bad display lists, display waiters, all waits (phase 2, on top of 0001 - 0025): a display list call that doesn't start with a packet isn't sent to the GPU (run 19's 1080p death); threads already waiting for a vsync / flip are released at a rollback's start (the 12.8 ms wait); every thread's waits during rollbacks logged; a KH breadcrumb at each re-run step |
| `patches/phase2-history/0027-smash4-rollback-untracked-sound-handles.patch` | Untracked sound handles (phase 2, on top of 0001 - 0026): a sound handle the snapshot leaves out is released and attached as without rollbacks (run 20's every-frame test broke the sound thread's voice lists); no sound refcount decremented below 0 |
| `patches/phase2-history/0028-smash4-rollback-live-pacing-effect-kill.patch` | Live pacing, effects killed before a restore (phase 2, on top of 0001 - 0027): a batch waits at its end for the emulated vsync its restore released, so live frames stay at 60 on any display; the effects a restore takes back are killed first through the game, so nothing outside the snapshot keeps drawing them |
| `patches/phase2-history/0029-smash4-rollback-undo-kill-writes.patch` | Kills undone in the snapshot (phase 2, on top of 0001 - 0028): the pages 0028's effect kills write are put back to the last save before the restore (run 22's crash right after a restore) |
| `patches/phase2-history/0030-smash4-rollback-presents-follow-kick.patch` | Presents follow the kicking pass (phase 2, on top of 0001 - 0029): the scene render's draw / present skips follow the pass that kicked the render, not the current state (run 23's every-frame test showed almost nothing); the effect library's system logged (ES lines) |
| `patches/phase2-history/0031-smash4-rollback-handle-words-wait-state.patch` | Handles by their words, waits by the state (phase 2, on top of 0001 - 0030): sound handles tracked when their object / generation words are restored (0027 had untracked most, and re-run sound starts were all made again); vsync / flip waits follow the current state again, only the present follows the kicking pass |
| `patches/phase2-history/0032-smash4-rollback-live-render-first-no-loading.patch` | The live render first, no rollback past loading (phase 2, on top of 0001 - 0031): a restore waits for the live frame's scene render to finish (0030 let it run on the rewound state: the sound died); no rollback back past the game's loading threads' work (run 25's freeze after the match end); untracked sound handles logged |
| `patches/phase2-history/0033-smash4-rollback-file-commands-cheap-attribution.patch` | File commands stop a rollback, a cheaper attribution (phase 2, on top of 0001 - 0032): a rollback is skipped across a file command (not across any slice of the loading threads: run 26 skipped every rollback), the loading threads logged; the write attribution reads the write watch only where the writer's class changes and its repeats watch the regions only (run 26's frame drop every 10 s) |
| `patches/phase2-history/0034-smash4-rollback-render-wait-queue-stack-sound.patch` | The render wait fixed, sound on stack handles (phase 2, on top of 0001 - 0033): 0032's wait for the live frame's render looks at the start event's thread queue (+ 0x10, not + 0xC: it ran its full 50 ms at every restore), capped at 20 ms with its time-outs counted; re-run sound starts on handles on the logic thread's stack get their first run's voice back (the repeated sounds) |
| `patches/phase2-history/0035-smash4-rollback-render-present-ax-repeats.patch` | The render wait at the present, repeated voices muted (phase 2, on top of 0001 - 0034): the wait for the live frame's render ends once the render side has presented that frame and waits for the display; an AX voice a re-run starts again after a restore isn't mixed (the repeated sounds); display lists are followed to find what keeps drawing the effects |
| `patches/phase2-history/0036-smash4-rollback-measure-calls-sound-commands.patch` | Measure first (phase 2, on top of 0001 - 0035): an HLE call census (the game's calls into Cemu by name), the sound engine's command allocator counted by thread and pass (and, as a test, failed in re-run passes), the blocked render thread's call chain and who presents |
| `patches/phase2-history/0037-smash4-rollback-safe-measurements-crash-reports.patch` | 0036's measurements made safe, crashes reported (phase 2, on top of 0001 - 0036): the render chain's walk inside the render thread's stack, the per-thread counts in fixed tables, the census's names built on first use; fatal exceptions reported from a helper thread, std::terminate and pure virtual calls, Windows Error Reporting's local dumps |
| `patches/phase2-history/0038-smash4-rollback-rerun-sound-draws-dropped.patch` | Re-run sound commands and GPU draws dropped (phase 2, on top of 0001 - 0037): a re-run pass's sound command fails while it repeats the recorded run's (the repeated sounds; a misprediction's corrected sounds go through), and its own GPU draws outside display lists are skipped |
| `patches/phase2-history/0039-smash4-rollback-stream-reads-sound-match-draw-wait.patch` | The sound stream, sound commands matched forward, the draw side's wait (phase 2, on top of 0001 - 0038): no rollback back past the sound engine's streaming reads (the frame-852 crash in `__FSPrepareCmd`); re-run sound commands all fail in sync mode, matched forward otherwise; the re-run passes' display lists and the GPU's writes followed; the draw side's wait timed |
| `patches/phase2-history/0040-smash4-rollback-presents-per-render-sound-union-fx-free-binds.patch` | Presents per scene render, sound lists merged, draws from the effect heap's free blocks (phase 2, on top of 0001 - 0039): during rollbacks a present is shown once per scene render made (the slow start: re-run passes' presents each took a vsync); re-run sound commands matched out of order against a merged recorded list, a stack second argument not compared; GPU buffers bound into the effect heap's free blocks counted and their draws not made |
| `patches/phase2-history/0041-smash4-rollback-fx-free-chain-streamout-data.patch` | The effect heap's free chain, the GPU's stream-out data (phase 2, on top of 0001 - 0040): 0040's free-block test made to work (the block type is at +0x10) and the effect heap's frees since the save followed; the GPU's stream-out data in the effect heap kept across a restore (Cemu's signature written back) and zeroed in free blocks; GPU particle draws counted and, as a test, not made |
| `patches/phase2-history/0042-smash4-rollback-memory-dumps-locked-cache.patch` | Memory dumps against a run without rollbacks, the locked caches (phase 2, on top of 0001 - 0041): every 4 KB page of the snapshot regions and the three locked caches hashed at chosen frames (`CEMU_SMASH4_FXDUMP`), compared with an earlier run's files (`CEMU_SMASH4_FXDUMP_REF`) and the differing pages written whole; the locked caches' allocations counted at each save |
| `patches/phase2-history/0043-smash4-rollback-teardown-tag-dump-mask-word-trace.patch` | The held teardowns' tag after a restore, the dumps' noise mask, a word trace (phase 2, on top of 0001 - 0042): a restore sets the held teardowns' tag to its point (with a rollback every frame the model teardowns and the effect library's deferred frees held in a re-run's first step were lost); pages that differ between two runs without rollbacks left out of a dump's differences (`CEMU_SMASH4_FXDUMP_MASK`), the written pages named; words traced at every live save (`CEMU_SMASH4_FXWORDS`) |
| `patches/phase2-history/0044-smash4-rollback-held-frees-made-again.patch` | Held frees a restore undid, made again (phase 2, on top of 0001 - 0043): a held effect-library deferred free made at a save that the next rollback went back past was undone with the save while its held entry was gone, so its block leaked (run 37: the effect heap's top grew by 0x44000+ bytes of frozen particle arrays); now a restore holds it again and the re-run's saves make it at the same save (`CEMU_SMASH4_RB_TD_REMAKE`); `CEMU_SMASH4_RB_TD_SAFE=1` makes nothing at a save a coming rollback undoes |
| `patches/phase2-history/0045-smash4-rollback-draw-buffers-followed.patch` | The draws' buffers followed and recorded (phase 2, on top of 0001 - 0044): every draw's attribute buffers in the effect heap (and with `CEMU_SMASH4_DRAWTRACK=all` the rendering area) hashed and followed across frames (bytes unchanged for 60+ frames counted, the longest named every 600 frames); `CEMU_SMASH4_DRAWREC=frames`: one frame's draws written to `smash4_draws_s<session>_f<frame>.txt`; `CEMU_SMASH4_RB_GPU_FLUSH=all`: the whole memory reported to Latte's buffer cache after each restore |
| `patches/phase2-history/0046-smash4-rollback-forgotten-render-data.patch` | Forgotten model render data torn down (phase 2, on top of 0001 - 0045): a model's render data (`[model + 0x6E4]`, the NU model instances the draw side draws, registered in the rendering area) made in frames a restore takes back is torn down right before the restore (`0x034786D4(object, 3)`), and a held teardown of render data the restored model won't hold is made instead of dropped (with a model made after the restored point, its other held releases too); the snapshot pages these write put back to the save's state; `CEMU_SMASH4_RB_ORPHANS=0`: off |
| `patches/phase2-history/0047-smash4-rollback-draw-owners-searched.patch` | The draws' owners searched for (phase 2, on top of 0001 - 0046): each recorded draw gets the drawing thread's r24 - r31 and return addresses; after each draw record the memory is searched for the words pointing at its uniform blocks in the rendering area, its registers' objects and the instances 0046 tore down, then at the objects holding those, written to `smash4_refs_s<session>_f<frame>.txt`; RD / RT lines in the checksum log for every render data store and 0046 teardown; `CEMU_SMASH4_DRAWREFS=0`: no search |
| `patches/phase2-history/0048-smash4-rollback-instances-out-of-scenes.patch` | The forgotten instances taken out of the scenes (phase 2, on top of 0001 - 0047): right before each of 0046's render data teardowns, the instances the game's hide names (each LOD's +0x0, [+0x4]'s first word, [+0x8]'s second, +0xC, +0x10, and the model's own +0x6F0 when the restored model holds another) are taken out of every NU scene holding them, the way the scene manager's remove request does; after the restore they're looked for again; every 600 frames the counts and the scenes' sizes; `CEMU_SMASH4_RB_UNSCENE=0`: off |
| `patches/phase2-history/0049-smash4-rollback-buffer-cache-check.patch` | The buffer cache against memory (phase 2, on top of 0001 - 0048): with `CEMU_SMASH4_GPUCHECK`, after each draw's buffers are synced on Latte's thread, every attribute buffer and uniform block it reads in the effect heap or the rendering area has its pages compared with what Latte's buffer cache holds (stale pages counted, the first 8 named; `=sync`: uploaded again before the draw); buffers holding stream-out data counted anywhere; every 600 frames a `0049:` line; `CEMU_SMASH4_GPUSEQ=from-to`: the GPU frames of those live frames, each effect / stream-out draw and stream-out write, in `smash4_gpuseq_s<session>.txt` |
| `patches/phase2-history/0050-smash4-rollback-present-before-restore.patch` | The last render presented before a rollback (phase 2, on top of 0001 - 0049): after 0035's wait for the scene render thread, while a scene render made hasn't been presented by NU's command manager (0040's credit above 0), the rollback waits for that present (up to 50 ms, `CEMU_SMASH4_RB_PRESENT_WAIT`), so 0018's drain then lets the GPU draw that frame before the restore rewrites its buffers; every 600 frames a `0050:` line |
| `patches/phase2-history/0051-smash4-rollback-eft-frame-buffers.patch` | The effect library's per-frame buffers left out of the snapshot (phase 2, on top of 0001 - 0050): at a live save, until found, the effect heap's used blocks of 0xE3800 (the emitters' attribute / uniform blocks, written by the draw side) and 0x63C00 (the view blocks, written by NU's command manager), three of each, are left out (tied to their blocks by 0025's check, looked for again if one changes), so a restore no longer puts the save point's bytes under the frame recorded before it; just before each restore NU's command manager's state and GX2's per-core command buffers holding unsubmitted commands are counted; every 600 frames a `0051:` line; 0050's wait off by default; `CEMU_SMASH4_RB_EFT_FRAMEBUF=0`: kept (as 0050) |
| `patches/phase2-history/0052-smash4-rollback-eft-frame-buffers-by-binds.patch` | The effect library's per-frame buffers picked by the draws' binds (phase 2, on top of 0001 - 0051): run 45 found six used blocks of 0xE3800, not three, so 0051 left the emitter ring in; now every used block of the sizes is a candidate, the GX2 attribute / uniform-block binds falling in each are counted, and a candidate the draws bind (or one named by address in `CEMU_SMASH4_RB_EFT_FRAMEBUF`) leaves the snapshot at the next live save; a size nobody binds goes out after 60 live saves when it has exactly three; each candidate is logged with its binds and the words in the effect heap pointing at it; every 600 frames a `0052:` line |
| `patches/phase2-history/0053-smash4-rollback-eft-pending-buffers-kept.patch` | The effect buffers of the frame drawn after a rollback kept (phase 2, on top of 0001 - 0052): every GX2 attribute / uniform-block bind into the effect heap is recorded (the last two live frames'); before a restore those ranges' bytes are copied (not the rings 0052 leaves out, not stream-out data, only inside a used block), and after it each range the restore changed is written back when its block is the same one at the restored point or the range is in a free block there (trail buffers: run 46's thin streaks); ranges rewritten by the re-run passes counted at the batch's end; every 600 frames a `0053:` line; `CEMU_SMASH4_RB_EFT_KEEP=count`: counted only |
| `patches/phase2-history/0054-smash4-rollback-display-lists-stream-wait.patch` | Display lists and the sound stream across deeper rollbacks (phase 2, on top of 0001 - 0053): every display list ended in a session is copied with its frame, and after a restore to point P the copies of frames P-2 and P-1 that differ from memory are written back (NU's three display-list arenas are built into in turn, so 3+ frames back the restored command manager called another frame's list: run 48's flashes and crash at depth 4); the sound stream's reads no longer stop a rollback: its FS objects are left out of the snapshot and a rollback waits for its thread to be idle (`CEMU_SMASH4_RB_SKIP_STREAM=wait`, the default; run 48's misprediction sessions stopped at the first read); 0049's frame window goes on after rollbacks stop; every 600 frames a `0054:` line (0055 replaced its display-list write-back) |
| `patches/phase2-history/0055-smash4-rollback-display-lists-redirect.patch` | A re-run pass's display lists kept off the lists the command manager hasn't called yet (phase 2, on top of 0001 - 0054): run 49's bad calls all came right after the restore, as the draw side of the rollback point's frame before ran again and built into the arena of the live frame K - 1 the command manager was still drawing (4 and 7 frames back; 0054's write-back did the same); now 0054's write-back is gone, a list the logic thread begins in a re-run pass over the live lists of frames K - 2 / K - 1 is built into a scratch buffer in Cemu's area (`CEMU_SMASH4_RB_DL_REDIRECT`), and those lists are checked (written back if changed) at the batch's end; a misprediction window starts only at a parked save point (run 49's P113 stopped at 2034); every 600 frames a `0055:` line |
| `patches/phase2-history/0056-smash4-rollback-display-lists-keep-count.patch` | 0055's batch-end write-back off by default (phase 2, on top of 0001 - 0055): run 50's P116 crashed on the GPU thread executing a SET_RESOURCE packet still holding the game's 0xCAFEBEEF placeholder words, which the game fills in after `GX2EndDisplayList`; 0055 had written the end-time copies (placeholders included) back over the pending lists at every batch's end. Now `CEMU_SMASH4_RB_DL_KEEP` defaults to `count`, and the comparison (and `=on`'s write-back) uses the lists' bytes just before the restore; the first 12 batches get a line each and the threads ending display lists are named |
| `patches/phase2-history/0057-smash4-rollback-display-list-call-copies.patch` | During a rollback's batch the command manager's calls into the lists it hadn't called before the restore get copies of them as they were then (phase 2, on top of 0001 - 0056): run 51's P120 crashed like P116 with 0056's write-back off (the GPU executing a SET_RESOURCE packet holding 0xCAFEBEEF in frame K - 1's list, during the first re-run draw side), and P121 without the redirect flashed and died on Vulkan buffer memory. `CEMU_SMASH4_RB_DL_CALL` (on): the copies; `CEMU_SMASH4_RB_DL_REDIRECT=auto` (default): the redirect for batches under 4 frames, in place from 4; a census of the placeholder words (as lists end, before the restore, in what calls hand the GPU, new at a batch's end, written past the redirect) |
| `patches/phase2-history/0058-smash4-rollback-effect-ring-copies.patch` | In rollbacks 3 frames back or more the effect library's per-frame rings are copied at the restore and the live frames' draws during the batch read the copy (phase 2, on top of 0001 - 0057): run 52's 4-frame sessions ran the whole match with no crash, flash or HUD problem but choppy effects and a flashing shield; going back 4 (or 7) frames, the first re-run frame writes its effect data into the ring block frame K - 1 is drawn from. `CEMU_SMASH4_RB_EFT_RINGCOPY` (`auto`): the copy, the ring binds in the pending lists' copies (0057) and other threads' binds during the batch moved to it; counted by thread |
| `patches/phase2-history/0059-smash4-rollback-correction-copies-sound-window.patch` | 0058's effect copies in every correction too, with the effect-heap ranges the pending frames bind; sound commands matched across the batch's frames; the torn-down instances' classes logged (phase 2, on top of 0001 - 0058): run 53 ended the 4-frame flashing, streaks and choppiness, but left a one-frame black or misplaced effect at every depth (the black dust lines up with 0046's teardowns), a doubled hit sound in corrections, and 7 frames back too slow (55 fps) with DK jittery and the HUD garbled. `CEMU_SMASH4_RB_EFT_RINGCOPY=auto` now copies in corrections at any depth; `CEMU_SMASH4_RB_SND_WINDOW` (on) |
| `patches/phase2-history/0060-smash4-rollback-deferred-instance-release.patch` | the model instances of render data 0046 tears down released 4 frames later, after the pending frames are drawn; a rollback's parts timed; a lighter heap check to choose (phase 2, on top of 0001 - 0059): run 54 ended the doubled sound, but the one-frame misplaced effects stayed at every depth (run 54's shot one frame before 0046's teardowns, whose NU instances are deleted while the pending frames draw them) and 4 frames back every 4th frame with the byte check on ran at 54 - 59 fps. `CEMU_SMASH4_RB_RD_DEFER` (4 frames; 0: as before), `CEMU_SMASH4_RB_HEAP_CHECK=restore` (one heap check a rollback), the `0060:` timing line |
| `patches/phase2-history/0061-smash4-rollback-misplaced-effect-detection.patch` | the one-frame misplaced or black effects found by the logs (phase 2, on top of 0001 - 0060): the user can't see them reliably. `CEMU_SMASH4_FXJUMP=1` records each draw call's effect-heap and rendering-area buffers' bytes (hashes) and flags a GPU draw that reads bytes none of them had, as FJ lines (frame, match timer, rollback, nearest teardown, buffer, shaders, the bytes as built and drawn) |
| `patches/phase2-history/0062-smash4-rollback-detector-noise-instance-watch.patch` | 0061's noise cut and the black dust's memory watched (phase 2, on top of 0001 - 0061): run 56's FJ lines were the game's writes after a draw call and reset records. Each address keeps 6 builds with size and kind, the bytes are hashed again at the next live save, only the effect heap by default (`CEMU_SMASH4_FXJUMP=2` adds the rendering area), no line before the match; every model instance 0046 / 0060 releases is watched for 8 frames and the GPU's reads over it compared with its bytes before the release (FR lines) |
| `patches/phase2-history/0063-smash4-rollback-frame-rate-cuts-draws-written.patch` | The frame rate cut and measured, the draws written (phase 2, on top of 0001 - 0062): re-run saves no later rollback lands on merged into the batch's next one (`CEMU_SMASH4_RB_RERUN_SAVES`), 0025 reuses 0023's walk, every present timed (late ones counted every 600 frames, batches by wall time); the GPU check sees the remapped uniform blocks (the models') and, while 0062 watches, the textures; `CEMU_SMASH4_FXJUMP=watch`; `CEMU_SMASH4_FXDRAWS` writes every draw of chosen live frames with its bytes |
| `patches/phase2-history/0064-smash4-unattended-runs.patch` | Unattended runs (phase 2, on top of 0001 - 0063): the menus recorded once and replayed by scene (`CEMU_SMASH4_MENUTAPE`), `smash4_done.txt` written when the run is over or has failed (`CEMU_SMASH4_AUTO_EXIT`, `AUTO_START_WAIT`, `AUTO_STOP_FRAME`), for `RUN58.bat` / `smash4_auto.ps1` to close Cemu and go on |
| `patches/phase2-history/0065-smash4-rollback-pass-split.patch` | Where a pass's time goes (phase 2, on top of 0001 - 0064): the logic thread's time between a pass's marks (restore end, save done, draw wait called / returned, render kick, scene step, step return), live and re-run apart, logged every 600 frames; the write watch's addresses gathered in a per-thread buffer instead of a 0.5 MB zeroed vector at each save |
| `patches/phase2-history/0066-smash4-rollback-ring-shift-late-presents.patch` | Effects from draw side K's ring block, late presents named (phase 2, on top of 0001 - 0065): run 59's misplaced first-frame effects are all in the GPU frame drawn from draw side K during a batch, which binds the view ring through the restored state's block pointer. `CEMU_SMASH4_RB_EFT_RINGSHIFT=view` / `all` moves those binds to the block the live draw side bound last; `CEMU_SMASH4_RB_EFT_RANGES_AT=kick` gives 0059's range copies the bytes as built at the live kick (both off by default); each present over 25 ms logged with its frame (`LP` lines in the checksum log); `CEMU_SMASH4_RB_HEAP_CHECK=sample[:N]` |
| `patches/phase2-history/0067-smash4-rollback-ring-shift-learned-start-hitch.patch` | The ring shift's target learned, the start-of-match hitch cut (phase 2, on top of 0001 - 0066): run 60's ring shift moved nothing (the logic thread never binds the view ring); `CEMU_SMASH4_RB_EFT_RINGSHIFT` now takes the block other threads bind live at the same live kick count mod 3. The first attribution (198 ms at frames 230 - 232, the 55 fps at the match's start) watches the snapshot's regions only (`CEMU_SMASH4_RB_ATTRIB_FIRST=full`: as before); defaults: no attribution repeats (`CEMU_SMASH4_RB_ATTRIB_EVERY`), the heap check before each restore only (`CEMU_SMASH4_RB_HEAP_CHECK=on`: as before) |
| `patches/phase2-history/0068-smash4-rollback-ring-shift-lead.patch` | The ring shift one live kick ahead (phase 2, on top of 0001 - 0067): run 61's frame drawn during each batch bound the view block of the frame before it (the thread that binds the view ring draws frame K before kick K + 1, and 0067 chose the block of K's own kick count, K - 1's). `CEMU_SMASH4_RB_EFT_RINGSHIFT` now takes the block voted at the next kick count (`CEMU_SMASH4_RB_EFT_RINGSHIFT_LEAD`, default 1; 0: 0067's choice); the first moved bind of each of the first 12 batches is logged. The shift stays off by default until run 62 shows it right |
| `patches/phase2-history/0069-smash4-rollback-view-bind-fresh.patch` | The batch's view as the bind finds it (phase 2, on top of 0001 - 0068): run 62's frame drawn during each batch read frame K - 3's view from 0058's copy of 0068's block (run 61's K - 1's): the render thread writes a frame's view when it draws it, after the restore, so no copy made at the restore holds it. `CEMU_SMASH4_RB_EFT_VIEWBIND=fresh` gives another thread's uniform-block bind into the view ring during the batch a copy of the bytes as the bind finds them; `ring` leaves the bind on the ring; `copy` (default) as before. The first 12 batches log the view's hashes |
| `patches/phase2-history/0070-smash4-rollback-final-defaults.patch` | Phase 2's final defaults (on top of 0001 - 0069): run 63 showed `CEMU_SMASH4_RB_EFT_VIEWBIND=fresh` exact (every view of every frame drawn during a batch equal to the run without rollbacks) and the user saw no misplaced effect at 60 fps; it's the default now (`copy`: as before), the ring shift stays off. The byte check (`CEMU_SMASH4_RB_CHECK`), 0045's draw tracking (`CEMU_SMASH4_DRAWTRACK`) and 0047's refs file (`CEMU_SMASH4_DRAWREFS`), set off in every test since run 54, are off by default (`=1` brings each back) |

The phase 0 checklist the user follows (which build, which sessions, what to send back) is
`docs/rollback-phase0.md`; phase 1's is `docs/rollback-phase1.md`; phase 2's is `docs/rollback-phase2.md`; phase 3's is `docs/rollback-phase3.md`.

## Ready-made build (GitHub Actions)

`.github/workflows/cemu-smash4.yml` builds Cemu at the commit above with every `patches/0*.patch` (the top level),
on GitHub's Windows machines, whenever a patch changes (or by hand: Actions tab > "Cemu (Smash 4
patches)" > Run workflow). On the finished run's page, under **Artifacts**, download
`cemu-smash4-windows-x64`: `Cemu.exe` with its `gameProfiles` and `resources` folders. Unzip it to its
own folder and run `Cemu.exe`; it uses your normal Cemu settings (`%APPDATA%\Cemu`). The first run
takes about 1-2 hours (it builds Cemu's libraries; later runs reuse them from the cache).

## Build on Windows yourself

Needs git and Visual Studio 2022 with "C++ CMake tools for Windows" and a Windows 10/11 SDK (Cemu's
BUILD.md).

```
git clone --recursive https://github.com/cemu-project/Cemu Cemu-smash4
cd Cemu-smash4
git checkout 29f2f1fae4631e2317977debd9eacd55cc28dd7d
git submodule update --init --recursive
git apply path\to\Smash4ModdingTests\cemu\patches\0101-smash4-hooks-cpu-memory.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0102-smash4-hooks-coreinit.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0103-smash4-hooks-sound.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0104-smash4-hooks-gpu.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0105-smash4-probe-rollback.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0106-smash4-rollback-defaults.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0107-smash4-fold-present-wait.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0108-smash4-fold-heap-check-sample.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0109-smash4-fold-ring-shift.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0110-smash4-fold-full-store.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0111-smash4-fold-effects-dedupe-kill.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0112-smash4-fold-teardown-switches.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0113-smash4-fold-dl-keep-on.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0114-smash4-fold-gpu-flush-all.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0115-smash4-fold-traced-passes.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0116-smash4-fold-draw-records.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0117-smash4-fold-fx-dumps.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0118-smash4-fold-fxjump-detector.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0119-smash4-fold-gpu-check.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0120-smash4-gekkonet-build.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0121-smash4-net-stress.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0122-smash4-resource-heap-guard.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0123-smash4-even-rerun-passes.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0124-smash4-cm-half-recover.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0125-smash4-net-game-session.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0126-smash4-pad-calls.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0127-smash4-net-host-join.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0128-smash4-net-window-before-agree.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0129-smash4-gpu-guard-device-lost.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0130-smash4-net-replay-any-build.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0131-smash4-cm-half-keep-guard.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0132-smash4-cm-merge-render-nodes.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0133-smash4-last-render-merge-off.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0134-smash4-last-pass-lists-in-place.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0135-smash4-redirect-every-depth.patch
git clone https://github.com/HeatXD/GekkoNet dependencies\GekkoNet
git -C dependencies\GekkoNet checkout 5d7b05cd8cc067e890b34d3c7757c707145fd408
```

For the iroh connection (0162, `CEMU_SMASH4_NET_TRANSPORT=iroh`), build the Rust library first (Rust from rustup.rs, stable), with
the static C runtime as Cemu's, then pass it to CMake (Visual Studio: CMakeSettings / CMakePresets, or the command line):

```
cd path\to\Smash4ModdingTests\tools\iroh_spike
set RUSTFLAGS=-C target-feature=+crt-static
rustup target add x86_64-pc-windows-msvc
cargo rustc --release --locked --target x86_64-pc-windows-msvc --lib --crate-type staticlib
cmake ... -DSMASH4_IROH_LIB=path/to/Smash4ModdingTests/tools/iroh_spike/target/x86_64-pc-windows-msvc/release/smash4_iroh.lib -DSMASH4_IROH_INCLUDE=path/to/Smash4ModdingTests/tools/iroh_spike/include
```

Without the two settings Cemu builds as before, and `CEMU_SMASH4_NET_TRANSPORT=iroh` says it was built without iroh.

Then open the `Cemu-smash4` folder in Visual Studio ("Open a local folder"), Project > Configure CMake
(the first time takes a long while: it builds the dependencies), choose the release configuration,
and Build All. The exe lands in `bin\`. It uses the same settings folder as your installed Cemu
(`%APPDATA%\Cemu`: game paths, keys, controllers, graphic packs) unless a folder named `portable`
sits next to the exe, in which case it keeps its own settings there.

Checked here: the patches apply to that commit in order (also with the workflow's own apply step), and
every file they change compiles (g++ 13 `-fsyntax-only -std=c++20` against Cemu's headers with
Cemu's precompiled header forced in, and fmt 12.1, Boost 1.83, glm, pugixml and the EGL headers;
the probe file (0001 + 0002 + 0003) also with `-Wall -Wextra`, clean). A full build wasn't possible here (no room for
the dependencies), and nothing could be run: no Windows build, no game. The MSVC build on Actions is the
compile check that counts.

## Probe (0001): how to run it and what to send back

For phase 0, follow `docs/rollback-phase0.md` instead: its part A is this section's sessions with
fixed names, and part B the extra session for probe 2.

The probe turns itself on only when the game's code matches Smash 4's executable at its two hook
addresses (vanilla or the modpack's). It writes `smash4_probe.log` in Cemu's user folder (next to
`log.txt`: `%APPDATA%\Cemu`, or the `portable` folder). Set `CEMU_SMASH4_PROBE_OFF=1` to disable it.

1. Settings: CPU mode **Single-core recompiler** (Cemu's own game profile for the USA / EUR versions
   already sets it; set it by hand for the Japanese one).
2. Run the modpack, play two short matches in Training or Smash mode (one on Battlefield, one on the
   Minecraft stage if you can), leave to the menu, close Cemu.
3. Send me `smash4_probe.log` and `log.txt`.

Determinism check (optional, after that): start Cemu from a command prompt with a fixed seed,

```
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
Cemu.exe
```

and play the same CPU-vs-CPU match twice (same characters, stage, rules, no inputs once it starts).
With both seeds fixed, the logged `rng0` / `rng1` values should match line for line between the two
runs if the battle depends only on the seeds; where they part is where something else (time, threads,
loading) leaks in.

What the log shows:
- `battle seed 0x... (caller ...)`: each time the game seeds the battle RNG (instance 0), and the
  active threads at that moment (name, entry point, priority).
- `clock seed taken`: each time the game seeds from the clock (RNG instance 1, used by menus, our
  biome / monster picks).
- every 60 input reads: average / longest frame time, both RNG states, and the game's time reads by
  calling address.
- every 600 reads after a battle seed (`CEMU_SMASH4_HASH_EVERY`, 0 = off): which 64 KiB blocks of
  the 1 GiB MEM2 changed since the last sample. That's the memory a rollback snapshot has to cover.
  Each sample reads all of MEM2, so expect a short hitch every 10 s.
- `heap create`: the game's expanded heaps (start, size, caller).

## Probe 2 (0002): what it adds

Same log file (`smash4_probe.log`), same switches as 0001 (`CEMU_SMASH4_PROBE_OFF`, the seed
overrides, `CEMU_SMASH4_HASH_EVERY`). It hooks three more game addresses the same way (an HLE opcode
in place of a function's first instruction, which the handler then runs: `mflr r0`, `stwu r1` or a
cave's `b`): `0x02BF2544` (the battle object world's first phase: once per battle logic step) and the
game's pad-read wrappers `0x03370848` (VPADRead), `0x03371CF4` (KPADReadEx), `0x03458640` (HPADRead).
It also counts in Cemu's scheduler (thread load / store), `GX2SwapScanBuffers`, and every place
Latte (Cemu's GPU thread) or the vsync timer writes guest memory. It changes nothing the game sees.

Extra switches: `CEMU_SMASH4_PROBE2_OFF=1` turns only probe 2 off (0001's lines stay);
`CEMU_SMASH4_SNAP=0` skips the snapshot timing; `CEMU_SMASH4_SNAP_MAX_MB` caps its two buffers
(default 512 MiB each: the timing needs up to 1 GiB of free RAM).

New log lines (0001 builds never write these):
- `probe 2 installed: ...`: which hooks are on, and Cemu's CPU mode (it must say `single-core
  recompiler`; the per-thread times assume it).
- `[step N] logic step (0x02bf2544) runs on thread ...`: the thread running the battle's logic
  step and its caller (logged again whenever either changes).
- `[step N] 60 steps: wall A / B ms per step, guest threads C / D ms (avg / max); steps per
  VPADRead(0) 0:.. 1:.. 2:.. 3+:..; per swap ...`: every 60 logic steps. **C is the measure for the
  rollback gate**: the host CPU time all guest threads took per battle frame, which a re-run frame
  costs at least (the probe's own sampling is left out). The histograms count main-loop passes by the
  logic steps they ran: anything outside the `1:` column means a pass ran 0 or 2+ steps.
- `[step N] K logic steps since the last VPADRead(0) / GX2SwapScanBuffers`: the first 20 passes that
  ran two or more steps.
- every 600 steps, `[step N] per thread over the last 600 steps`: each guest thread's host CPU ms per
  step (average and the largest single step) and emulated Mcycles per step, the logic step's thread
  marked; then `pad VPADRead / KPADReadEx / HPADRead (...): N calls from thread ... (caller ...), the
  logic step's thread / NOT the logic step's thread`; the swap thread; and `gpu writes KIND: count
  (per step), bytes, blocks: ranges` for each kind of Latte write (MEM_WRITE, EOP_TIMESTAMP,
  SEMAPHORE, REG_SHADOW, STRMOUT_*, SAMPLE_TIMER, BOP_TIMESTAMP, QUERY_RESULT, TEX_READBACK,
  SURFACE_*, FLIP_COUNT).
- at each MEM2 sample (every 600 reads, as 0001): `snapshot timing (probe 2): battle-written MEM2 X
  MiB in R ranges; save (game -> buffer) .. ms, restore (buffer -> scratch copy, not the game) ..
  ms`: copying every 64 KiB block the battle has written so far into a buffer and from that buffer
  into a second scratch buffer, twice; plus the copy rate and what a full 1 GiB copy would take.
- `page hashes (probe 2)` and, one frame later, `1-frame dirty (probe 2): P of Q pages (KiB) in R
  runs`: how much of that memory one frame writes, at 4 KiB pages (Windows' write-watch grain), and
  how long copying just those pages takes.
- `logic steps resume after N ms`: the averages restart after a pause, the menus or loading.

Added after run 1 (0001's first results, `docs/rollback-netplay.md` "Phase 0 results: run 1"):
- The `[step N] 60 steps` line ends with `rng0 changed in A steps, rng1 in B`: in how many logic steps
  each RNG instance changed.
- `probe 2 census: ...`: the census hooks installed.
  - Function entries: `0x033FB734` (the OSGetTime helper behind ~45 reads a frame), `0x04AE185C` (NU's
    timer), `0x024F6BE8` (RNG instance 1 % n).
  - Every inline step of RNG instance 1 in the vanilla code: the first store into `0x105759D0`-`DF`
    after a `lis 0x1057`. It finds 93 in the modpack's executable.
  - The hooks also accept `lis` and `stw` as the replaced instruction.
- Every 600 steps, `census NAME 0x...: X per step from caller 0x... on thread ...` for the function
  entries, and `census RNG1 inline step at 0x...: X per step` for each inline step that ran.
- `[step N] write attribution over 1 logic step (probe 2)` then `writes by THREAD: K KiB in R runs:
  ranges`, once every 1800 steps (single-core only).
  - Pages: the 4 KiB pages of the MEM2 blocks the battle has written.
  - Each page goes to the guest thread during whose slice it changed, or to "between threads" (Cemu's
    host side: the GPU thread, audio, alarms).
  - Latte runs at the same time, so cross-check with `gpu writes`.
  - Costs up to ~2 s once (a budget; `ABORTED` if it runs over). `CEMU_SMASH4_ATTRIB=0` turns it off.
- `heap create kind 1 / 2 / 3 / 4`: frame heaps, unit heaps, user heaps, and default-heap blocks of 512
  KiB or more (0001 logs only kind 0, the expanded heaps).

How to run it and what to send back: `docs/rollback-phase0.md`, part B.

## Determinism (0003)

Phase 1 of the rollback plan (`docs/rollback-netplay.md`, "Phase 1"). The user's test is
`docs/rollback-phase1.md`. It is off unless one of `CEMU_SMASH4_DET=1`, `CEMU_SMASH4_TAPE` or
`CEMU_SMASH4_CHECKSUM` is set; then it logs to the same `smash4_probe.log` (lines starting `[det]`, and a
`determinism (0003) on: ...` line listing its hooks). The probe's own switches stay as they were; with
`CEMU_SMASH4_PROBE_OFF=1` the probe's logging is off but the determinism features still work.

**Settings.** Every switch (0001's and 0002's too) is read from the environment first, then from
`smash4_rollback.ini` next to `Cemu.exe` (or the file `CEMU_SMASH4_INI` names): one `NAME=value` per line,
`#` or `;` for comments, a leading `set ` is ignored (so lines copied from a command prompt work). The log's
`settings file ...` line says which file was read. Example: `cemu/smash4_rollback.ini.example` (it's in the
build's artifact too).

| setting | what |
|---|---|
| `CEMU_SMASH4_SEED`, `CEMU_SMASH4_CLOCKSEED` | the battle seed (RNG instance 0) and the clock seed (RNG instance 1, our biome / monster picks), as 0001 |
| `CEMU_SMASH4_DET` | `1` turns the determinism features on without a tape or checksums; `0` keeps them off even with them |
| `CEMU_SMASH4_TAPE` | `record` or `replay` |
| `CEMU_SMASH4_TAPE_FILE` | the tape (default `smash4_tape.bin`; a relative path is in Cemu's user folder, next to `log.txt`) |
| `CEMU_SMASH4_CHECKSUM` | a checksum every N frames (default 1 with a tape, else 0 = off) |
| `CEMU_SMASH4_CHECKSUM_REF` | a checksum log to compare with as the game runs (relative: the user folder); the first mismatch dumps the regions |
| `CEMU_SMASH4_DUMP_AT` | frames to dump anyway (`600,1200`) |
| `CEMU_SMASH4_VCLOCK`, `CEMU_SMASH4_ONE_STEP` | `0` turns the virtual clock / one step per pass off (to see what each one fixes) |
| `CEMU_SMASH4_VOLATILE` | `0` hashes the fields normally left out (below) |
| `CEMU_SMASH4_REGIONS` | `name:start:size,...` replaces the checksum's region set |
| `CEMU_SMASH4_EXCLUDE` | `start-end` or `start+size`, comma-separated: more ranges to leave out |
| `CEMU_SMASH4_CHECKSUM_BLOCKS` | `0`: no per-block lines (smaller log, but the comparison can't say where) |
| `CEMU_SMASH4_IDLE_FRAMES` | frames without a battle step that end a session (default 3600, one minute) |

**The battle session.** It starts at the first battle logic step (`0x02BF2544`) after a battle seed (`0x02D87E00`),
and ends when the battle world hasn't stepped for `CEMU_SMASH4_IDLE_FRAMES` frames (the match is over: a pause
shorter than that doesn't end it) or at the next battle seed. A **frame** is one scene step of the game's main loop:
the hook at `0x033FA7D4` (and `0x033FA840` in its catch-up loop) runs before each one. Frame 0 is the rest of the scene
step the session started in. Pad reads earlier in that first scene step aren't on the tape (it's in the countdown).

**What it changes during a session** (hooks are HLE opcodes in place of one instruction, which the handler then
runs; every site's word is checked first, and the log says `no hook at ...` if it isn't the expected one):
- **Virtual clock.** On the logic step's thread only, `OSGetTime`, `OSGetSystemTime`, `OSGetTick`,
  `OSGetSystemTick` (the exports in `coreinit_Time.cpp`) and `mftb` (the recompiler's `PPCRecompiler_GetTBL` /
  `GetTBU`) return `600 s + frame x 62,156,250 / 60` timer ticks (plus 2000-01-01 to 2026-01-01 for `OSGetTime` /
  `OSGetTick`: frame 0 is 2026-01-01 00:10:00). The same value for every read in a frame; past 20,000 reads in one
  frame (a wait loop) it creeps 1 us per read. Other threads (render, sound, Cemu itself) keep the real clock. Not
  covered: `mftb` in code Cemu runs in its interpreter (the recompiler compiles nearly everything).
- **One logic step per main-loop pass.** The frame pacer's catch-up test `0x033F3AA8` returns 0, so the loop never
  runs an extra scene step after a stall (the game slows down instead). The `[det] every 600 frames` lines count the
  passes by the scene steps they ran (`passes by scene steps 0:.. 1:.. 2:.. 3+:..`) and the catch-up steps it
  suppressed.
- **The main loop's frame stopwatch** (start at `8(r1)` of the main loop, end read at `0x033FA718`) is re-based at
  the first end read after each clock switch (hook `0x033FA71C`), so the frame time it stores at `0x1042BA90`
  never spans the jump between the real and the virtual clock.
- **Input tape.** Right after each of the game's three pad calls (`0x03370888` after `VPADRead`, `0x03371D88`
  after `KPADReadEx`, `0x03458680` after `HPADRead`), on the logic step's thread: record writes the return value,
  `VPADRead`'s error word and the buffer Cemu fills (one `VPADStatus`, 0xAC bytes; one `KPADStatus`, 0xF0;
  `HPADRead` has no Cemu implementation and returns 0, so only that) keyed by (session, frame, read index in the
  frame); replay writes them back instead of the live result. A tape that ends early, or a read that doesn't match
  the tape's next one (another kind, more or fewer reads in a frame), is logged (`[det] tape: replay stopped ...`)
  and the pads are live from there. Format: `S4TAPE01` header (the forced seeds), then 28-byte records
  (`TapeRecord` in the patch) each followed by its buffer bytes.
- **Checksums** (`smash4_checksums.log` in the user folder, overwritten at each start like the probe log): after
  every Nth frame (taken before the next scene step), a 64-bit hash per region and one in all (`F` lines), plus the
  64 KiB blocks whose hash changed (`B` lines). Regions (`R` lines): `data` (.data / .bss `0x102F6C00`-`0x10CFAAD4`),
  `rng` (`0x105759C0`, 64 bytes, also inside `data`), `heap` (the 60 MiB battle heap `0x47E00000`), `sub1` / `sub2`
  (the battle sub-heaps `0x11A78500` 8 MiB and `0x12D2FF80` 0x1C2000), `cave` (the modpack's grown `.text` from
  `0x04B78000`: the caves' data). The heaps are placed at each session start on the newest expanded heap of that
  size created since the last session (logged when that moves them). Not in it: rendering (`0x36600000`-`0x42220000`),
  sound (`0x4E8xxxxx`), GX2 / OS fence and timestamp memory. Left out of the hashes (`X` lines; `CEMU_SMASH4_VOLATILE=0`
  hashes them): the frame pacer's host-timed words (`0x1042B9A0`, `0x1042B9B4`-`B9BB`, `0x1042B9C0`-`B9C7`), the
  main loop's pass count since boot (`0x1042BA94`), every stopwatch found in the regions at session start (the
  stopwatch class `{s64 start; s64 elapsed; vtable 0x1019E458}`: the pad layer's hold timers keep start times from
  the menus until a button changes), and every OS thread object and stack (looked up at each checksum). With
  `CEMU_SMASH4_CHECKSUM_REF` the first frame that differs from the reference is logged and the regions dumped to
  `smash4_dump_s<session>_f<frame>.bin` (a text header with the regions and left-out ranges, then the bytes).

**Built** with MSVC on Actions: run 46507325659 (all steps passed). Not run yet: `docs/rollback-phase1.md` is the test.

**Comparing runs.** `tools/rollback/compare_checksums.py A_smash4_checksums.log B_smash4_checksums.log` gives each
session's first differing frame, the regions and 64 KiB ranges that differ there, and whether it's after the match
ended; with two dumps it lists the differing byte ranges by region. Tests: `tools/rollback/compare_checksums_test.py`.

**Cost.** Hashing the regions (about 80 MB) takes a few ms per frame (the `checksums ... ms avg` figure in the
`[det]` lines); `CEMU_SMASH4_CHECKSUM=2` or more halves it. A tape grows about 2.3 KB per frame (17 MB for two
minutes); the checksum log a few KB per frame (its `B` lines list every 64 KiB block the frame changed), so tens of
MB for a match: zip it before sending.

## Gameplay checksum (0004)

Phase 1, run 2 (`docs/rollback-netplay.md`, "Phase 1 results: run 2") showed why 0003's memory checksum can't tell two
runs' battles apart: what differs in its regions is the effect heap (the "battle heap" `0x47E00000` is eft's), sound,
UI and free heap memory, all from before the battle or presentation, and the fighters, weapons, items and the stage's
collision live in the root heap, outside its regions. 0004 adds a **gameplay checksum**, read through the game's own
pointers each time a checksum is taken. It adds no hook and changes nothing the game sees.

**G lines** (in `smash4_checksums.log`, after each F line): `G session frame total field=hash ...`. No address goes into a
hash (two PCs place objects differently), and of an object id only its category and index (the low half is a serial).

| field | what is hashed |
|---|---|
| `rng` | the 4 RNG instances (`0x105759C0`, 64 bytes) |
| `speed` | the game speed: the battle singleton `0x10470D00` (`0x02FFFB4C`) `+0x1C`, the stage update's rate (`0x02FFA104`) |
| `f<i>` | each live fighter, by its index in the fighter table: kind, status kind, motion kind and frame, position x / y / z, facing, every kinetic energy (speed x / y, enabled), damage, shield |
| `fighters` | how many fighters are live |
| `wp`, `c2`, `c3`, `it` | every live weapon, object of categories 2 and 3, item: index, status, motion and frame, position, facing, kinetic energies |
| `ground` | the ground manager `[0x102F7DB4]`: every ground in use (on, masks), vertex (position) and handle (position, rotation, scale, on): moving and appearing collision |

Where each value is (read in the vanilla v288 executable; the modpack's has the same words, checked by
`tools/rollback/check_gameplay_sites.py`): objects `[0x1035184C] + 4 x category` = the managers (`+0` entries, `+8`
capacity), entry = entries + index x stride (fighters `0x76B0`, weapons `0x1E20`, category 2 `0x34D8`, category 3
`0x170`, items `0x3B88`; `0x02BF4A88`-`0x02BF4D08`), live when byte `+0x1E` >= 4, `+0xC` the module accessor;
accessor `+0x18` PostureModule (position `+0x10`, facing `+0x60`), `+0x20` StatusModule (kind `+0x48`), `+0x28`
WorkModule (the shield: float 3, `[[[+8] + 0] + 4] + 0xC`), `+0x34` KineticModule (`[+0xC]` energies of 0x10 at
`+0x18`; an energy: speed `+0` / `+4`, enabled `+0x18`), `+0x44` MotionModule (kind `+0x38`, frame `+0x3C`), `+0x54`
DamageModule (the damage `[[+0xC] + 0]`, `DamageModuleF(0)`); the ground manager's pools as `docs/runtime-collision.md`
(free elements: `+0x70` / `+0x30` / `+0x160` = 0xFFFF, `0x02D54430` / `0x02D545B8` / `0x02D49E68`). Every pointer is
range-checked; a missing module hashes as absent.

**V lines**: `V session frame object values`: the same values decoded (`world speed=.. battle_frames=.. counter20=..
grounds=.. vertices=.. handles=..`, then `f0 id=.. kind=.. st=.. mo=.. fr=.. pos=x,y,z lr=.. dmg=.. shield=.. speed=..`,
and the first 64 other objects), every `CEMU_SMASH4_GAMEPLAY_VALUES` frames (default 60; 0 = only at a mismatch) and
at the first G mismatch with the reference.

**Against a reference** (`CEMU_SMASH4_CHECKSUM_REF`) whose log has G lines, the G lines decide: the first G mismatch is
logged (`[det] gameplay checksum: FIRST MISMATCH ...`), writes the V lines and triggers the dump; an F mismatch is only
logged. With an older reference (no G lines) the dump follows the F lines as in 0003.

**Dumps** carry, after 0003's regions, the objects the G lines read, as named regions: `g_f` / `g_wp` / `g_c2` / `g_c3`
/ `g_it` (each category's whole entry array), `g_groundmgr`, `g_grounds`, `g_vertices`, `g_handles`, `g_fightermgr` and
`g_fighterentry<i>` (`[0x102F7024]`, `+0x24 + 4 x i`), `g_stagemgr` (`[0x102F7020]`), `g_objholder`. With
`CEMU_SMASH4_DUMP_GAMEPLAY=1` a dump holds only these (a few MB, not 85).

| setting | what |
|---|---|
| `CEMU_SMASH4_GAMEPLAY` | `0` turns the G and V lines off (on by default whenever checksums are) |
| `CEMU_SMASH4_GAMEPLAY_VALUES` | V lines every N frames (default 60; 0: only at the first G mismatch) |
| `CEMU_SMASH4_DUMP_GAMEPLAY` | `1`: dumps hold only the gameplay objects |

**Comparing runs.** `compare_checksums.py` compares the G lines when both logs have them: the first frame whose G line
differs, the fields that differ, and the V lines of both runs at or before it; exit 0 when every G line both logs have is
equal, whatever the F lines say (`--memory` makes those count too). Without G lines it behaves as before. Tests:
`tools/rollback/compare_checksums_test.py` (25).

Checked here: 0001 - 0004 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made
from); `Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1,
Boost 1.83: clean), and so do 0003's other two files; `check_gameplay_sites.py` finds all 57 sites in the vanilla
executable and two of the modpack's. **Built** with MSVC on Actions: run 46530566456 (commit 2772c7c; apply, configure,
build, package and upload passed; `Smash4Probe.cpp` compiled without a warning). Not checked here: the values in a
running game (the fighters aren't in any dump yet; run 3 is the test).

## Match-end freeze and match records (0005)

Phase 1, after run 3 (`docs/rollback-netplay.md`, "Phase 1, after run 3"): every G field matched on every battle frame, and
the one difference left was the freeze at the match's end: 21 frames in some runs, 22 in others, so everything after it ran a
frame apart. 0005 fixes that and adds the match's score to the G lines.

**What set the freeze's length.** In the freeze the fighters are taken down (frame 3938 in every run) and re-made for the
victory screen; that happened at 3950 or 3951. The victory controller (`0x02FCECB8`, a state per player) asks the two
damage-panel UIs for the player's new portraits and re-makes the fighter only once both say "ready" (`0x02FCEF68` ->
`0x028FA85C`). A panel's slot update (A `0x026610B8`, panel `+0x754`; B `0x0266DBB4`, panel `+0x7B8`) polls "are the slot's
three textures loaded" (A `0x0266100C`, B `0x0266DB08`, through the UI texture manager `0x02900D84` to the ResourceSystem's
file state), swaps them in when they are, and is ready 5 updates later. The textures load on the ResourceSystem threads in
real time, so that poll's first "yes" came a frame earlier or later from run to run. Not the cause: the scene's ready gate
(`0x02FF8510`; its sync manager `[0x102FDCFC]` only blocks online), sound, vsync.

**The load hold.** During a battle session, hooks right after the two polls (A `0x02661114`, B `0x0266DC10`, both
`cmpwi r3, 0`) answer "not loaded" until the slot has been polled for `CEMU_SMASH4_LOAD_HOLD` frames (default 20; run 3's
loads took about 5), then pass the real answer. If the load still isn't done then, the logic thread sleeps in 1 ms steps
(other guest threads, the loaders among them, keep running) and asks again until it is, up to `CEMU_SMASH4_LOAD_WAIT_MS`
(default 10000; past that it gives up, logs it, and that load lands on a host-timed frame). The waiting happens inside one
frame, so frame numbers, the tape and the checksums don't move. Result: the swap, the panels' ready bytes and the fighters'
re-making land on the same frame in every run and on every PC; the freeze gets up to about 20 frames (a third of a second)
longer. The panels' readiness has one reader (`0x028FA85C`), so nothing in the battle can change. Log: `[det] load hold:
panel A slot 0: polled from frame .., really loaded at frame .., released at frame ..` and an `L` line in the checksum log
(`L session frame panel slot first_poll real_ready released waited_ms`); `CEMU_SMASH4_LOAD_HOLD=0` turns it off.

The other pause, frames 3826-3831, is the time-up: the match clock reaches 60 seconds at frame 3820 (it started at 220, at
"GO"), the world goes to quarter speed at 3822 (the battle singleton's divisor, `0x02FFA168`), stops for 6 frames, runs at
full speed 23 frames, then at quarter speed from 3855 until the victory screen. It is counted in frames and was identical in
all nine sessions so far.

**New G fields** (V lines decode them):

| field | what |
|---|---|
| `timer` | the match clock: frames of match time since "GO", `.bss` `0x104881F0` (run 2's `.data` dumps: 0 at frame 0, 1580 at frame 1800 in both C4 and C5). Nothing addresses it directly (its object is reached through a pointer), so `check_gameplay_sites.py` can't check it; V lines print it (`world ... timer=..`) |
| `fm` | FighterManager `[0x102F7024]` `+0x70`-`+0xC0`: its battle words (no pointers; `+0x7C` changes during the battle, `+0xA0`-`+0xBB` the match-end flags) |
| `e<i>` | FighterEntry i (`[FM + 0x24 + 4 x i]`, i < `[FM + 0x18]`) `+0x80`-`+0x9EC`: the fighter's match record, pointer-free in every run 3 dump: the damage copy `+0xB4`, the KO and fall tallies from `+0xC0` (in C8 DK's `+0xCC` and `+0x130` and Mario's `+0xC0` went 0 -> 1 when DK KO'd Mario), the results screen's statistics `+0x830`-`+0x9E8`, and the stock count (which word isn't confirmed: every run so far was timed). V lines: `e0 dmg=.. 84=.. c0=..`, every non-zero word in `+0x80`-`+0x150` |

Dumps also carry `g_clock` (`0x104881C0`, 0x40 bytes).

**Against a reference from another build** (a run 3 log without these fields), the G lines are compared on the field kinds
both have (the log says which were left out), in the game and in `compare_checksums.py`. `compare_checksums.py` also lists
the stretches where the battle world paused in each log (for example `battle world paused (same in both): 3826-3831 (6), 3935-...`)
and the loads the hold released (L lines). Tests: `tools/rollback/compare_checksums_test.py` (31).

| setting | what |
|---|---|
| `CEMU_SMASH4_LOAD_HOLD` | frames a battle's portrait load is held after its first poll (default 20; 0 = off) |
| `CEMU_SMASH4_LOAD_WAIT_MS` | the longest real-time wait at the release frame (default 10000) |

Checked here: 0001 - 0005 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made from);
`Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1, Boost 1.83:
no warning in it); `check_gameplay_sites.py` finds its 77 sites (0005's hook sites and the code around them among them) in the
vanilla executable and two of the modpack's. **Built** with MSVC on Actions: run 46543827746 (commit 49068ec; apply,
configure, build, package and upload passed; `Smash4Probe.cpp` compiled without a warning). **Run 4: the load hold never
ran** (no panel texture poll came in the freeze, which still lasted 21 or 22 frames); the timer field is the match clock
(0 / 1580 / 3380 at frames 0 / 1800 / 3600). 0006 replaces the hold with the re-make hold and turns it off by default.

## Match end and the re-make hold (0006)

Phase 1, run 4 (`docs/rollback-netplay.md`, "Phase 1 results: run 4" and "Phase 1, after run 4"): 0005's load hold never
ran. Its two hooks were installed in every session, but no panel texture poll came during the match-end freeze (the
portrait requests didn't need a load), so the freeze still lasted 21 or 22 frames: the fighters came back for the victory
screen at 3950 in C11 / C12 and 3951 in C10. From that frame on, C10 was C11 one frame later on every G field, through the
whole victory screen (3951-4490): the re-make's frame is the one host-timed decision. 0006 fixes that frame and gives the
match a defined end.

**The match's end (E line).** At the end of every session frame, the FighterManager's game-set byte (`[0x102F7024]
+0xA8`) is read. `0x02E4FC4C` sets it (and clears each entry's `+0xDAC` / `+0xDAD`) when the match is over; the
fighters' code reads it (e.g. `0x02DDC06C`, `0x02E23B80`); the match's start clears it (`0x02E4FBE0`). The first frame
that finds it set is the match's end: logged (`[det] match over at session 1 frame ..: ..; match clock .. frames`) and
written to the checksum log as `E session frame match_end game_set timer=.. fighters=.. last_world_frame=..`. In run 4 the
byte was set at frame 3820, the frame the match clock reached 3600 (60 s), on the same frame in all three runs. Netplay
ends its rollback session there (`docs/rollback-netplay.md`, "The end of a netplay session"); `compare_checksums.py
--to-end` compares two logs only up to it. The session's own end line (`E session frame last_world_frame ..`, 0003) is
unchanged.

**The re-make hold.** The victory controller's per-frame step (`0x02FCE1B4`, run by `0x02FCE644`) takes a player in
state 3 / sub-state 4 through the sync manager's wait (`0x02A4B6B4`) to state 4, and re-makes a player in state 4
(`0x02E45C04` and the rest, then state 0) on its next step. The gate is a hook on that step's state test (`0x02FCE284`,
`cmpwi r11, 3`; r11 the state, r19 the player, r26 the controller): after the match's end, a player in state 4 isn't
re-made before frame anchor + `CEMU_SMASH4_REMAKE_HOLD` (default 30), where the anchor is the first frame after the match's
end with no live fighter (the freeze takes them down: 3938 in every run so far). Until then the hook makes r11 0 (neither
3 nor 4: the loop goes on to the next player, and r11 isn't read again), so the player stays in state 4 and is re-made on
the release frame. A player who reaches state 4 only after the release frame is re-made when it does (late: host-timed
again; logged as `LATE` and counted). Run 4's re-makes came 12 or 13 frames after the anchor, so the freeze gets about 17
frames (0.3 s) longer. Nothing in the battle reads the re-make's frame before it happens, so the match's result can't
change. Log: `[det] re-make hold: anchor at frame ..`, `[det] re-make hold: player 0 re-made at frame ..: state 4 from frame
.., anchor .., release frame ..` and an H line in the checksum log (`H session frame player state4_at anchor release`).

**The trace.** Which of the controller's earlier waits takes a host-timed number of frames isn't known (the panel polls
weren't it). The steps before the re-make run in its sync task `0x02FCECB8` (registered with the sync manager
`[0x102FDCFC]` at `0x02FCC610`, run by its update `0x02A4A6A8`): state 2 waits for the FighterEntry (`+0x14F5` clear),
state 3 sub-states 1-3 register the player's sync id (`0x02A4AF64`), request the portraits (`0x028FA678`), wait for the
panels (`0x028FA85C`) and commit (`0x02A4B100`). A second hook (`0x02FCED68`, `cmpwi r4, 2`, log only) and the gate log each
player's state / sub-state when it changes, with the frame and the thread (`[det] victory: frame .. player .. state .. / ..
(sync task 0x02FCECB8 | re-make step 0x02FCE1B4, controller .., thread ..)`). Dumps add the controller (`g_victory`, 0x300
bytes: states `+0xA0`, sub-states `+0xC0`, sync ids `+0xE8`) and the sync manager (`g_syncmgr`, 0x900 bytes: the request
ring `+0x420`-`+0x430`, the tasks `+0x8D8`).

**0005's load hold** is off unless `CEMU_SMASH4_LOAD_HOLD` is set; its hooks stay, and each panel poll is logged (`[det]
panel poll: panel A slot 0 polled at frame ..`), so a run that does load a portrait shows it.

| setting | what |
|---|---|
| `CEMU_SMASH4_REMAKE_HOLD` | frames from the anchor (the first frame without a live fighter after the match's end) to the victory screen's re-make (default 30; 0 = off) |
| `CEMU_SMASH4_LOAD_HOLD` | 0005's portrait-load hold, now off by default (0) |

Checked here: 0001 - 0006 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made from);
`Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1, Boost
1.83: no warning in it); `check_gameplay_sites.py` finds its 93 sites (0006's hook sites, the game-set byte's writers and
a reader, and the code around them among them) in the vanilla executable and in the modpack's (`exe_v46z_gkb21_cem16`, the
one run 4 ran: RPX hash `f86510a2` in its log); `compare_checksums_test.py`: 41 tests. **Built** with MSVC on Actions: run
46553686319 (commit e8be9f9; apply, configure, build, package and upload passed; `Smash4Probe.cpp` compiled without a
warning). Not run yet: run 5 (`docs/rollback-phase1.md`) is the test.

## Rollback harness (0007)

Phase 2 of the rollback plan (`docs/rollback-netplay.md`, "Phase 2"). The user's test is `docs/rollback-phase2.md`. Off unless
`CEMU_SMASH4_RB` is `save`, `sync` or `mispredict` (it turns the determinism features of 0003 on by itself). Lines start `[rb]` in
`smash4_probe.log`; the checksum log gains K, Q, Y and RB lines. It needs the single-core recompiler and one scene step per pass
(0003's default); without them it logs why and stays off.

**What it does, in a battle session.** At the scene-step hook (0x033FA7D4, before each scene step: the start of frame F) it saves
the region set, then (sync / mispredict) may roll back:
- **The region set** (built at the session's first frame from the heaps seen since the game started; `RB ... region` lines):
  `data` .data / .bss `0x102F6C00`-`0x10CFAAD4`; `root` the root heap, the expanded heap MEM_ARENA_2's set-up makes at boot
  (caller `0x03374518`; `0x11039068`, 137.8 MiB); `fm` the expanded heap holding the FighterManager `[0x102F7024]` (`0x19A00000`,
  2 MiB) and `nu` the one after it from the same creator (`0x19C00000`, 14 MiB); `cave` the modpack's grown .text from `0x04B77E20`
  to the executable's text end. Rounded out to 4 KiB pages; the bytes outside a region in its edge pages are left out.
- **Left out inside it** (kept live on a restore, not compared): every OS thread object and stack (the thread list is read again
  at each rollback); every OS sync object found by its tag (mutex, event, cond, semaphore, fast mutex / cond, message queue and its
  array, alarm: at the session's start, then in the saved pages every 60 frames); the main loop's words (the frame pacer
  `0x1042B994`-`0x1042B9CC`, the frame time and pass count `0x1042BA90`-`0x1042BA98`); the effect manager `[0x10353CA4]` (its heap
  block); the bytes write attribution sees other threads write (below); the bytes Latte writes (0002's GPU-write sites, on in
  sessions); `CEMU_SMASH4_RB_EXCLUDE`.
- **The store.** By default a mirror of the regions plus, per frame, the pre-images of the pages the frame wrote, in a ring of
  `depth + 3` frames (`CEMU_SMASH4_RB_STORE=full`: a full copy per frame instead, about 165 MiB each). Dirty pages come from
  Windows' write watch: Cemu reserves the guest's 4 GiB with `MEM_WRITE_WATCH` (`MemMapperWin.cpp`; set
  `CEMU_SMASH4_WRITEWATCH=0` in the environment to reserve it as before); without it (or `CEMU_SMASH4_RB_DIRTY=compare`) every page
  is compared with the mirror. `CEMU_SMASH4_RB_VERIFY=N` compares every N frames as well and logs pages the write watch missed.
- **A rollback** to frame f restores each page's oldest pre-image since f (left-out bytes untouched), then re-runs the scene steps
  f .. F-1 inside the hook: the framework's vt +0x14 called exactly as the main loop's `bctrl` at 0x033FA7E4 calls it (the frame's
  own registers from its first run, r3 the framework, the same stack pointer, LR 0x033FA7E8, where a hook ends the re-run), so the
  re-runs never draw, swap or present. Each re-run frame gets its first run's main-loop words and pad input (the tape isn't read
  again), the virtual clock of its frame, and a save after it (so the ring holds the re-run timeline). Cemu's AX frame tick is held
  for the whole batch (`AXOut_update` returns at once; `CEMU_SMASH4_RB_HOLD_AUDIO=0` turns that off). Then the live step F runs.
- **Effects.** The effect manager and eft's heap aren't rewound. In a re-run frame, the k-th request to the manager
  (`0x032F00A0`, hooked) that matches the k-th of that frame's previous run (r4-r10, 32 bytes at each of them that points into MEM2,
  the two stack arguments) returns the previous run's handle without making an effect; a request that doesn't match is made. The
  previous run's requests nothing matched are killed after the batch (`0x0334C6A8(handle, 0)`; `CEMU_SMASH4_RB_KILL=0` keeps them).
  Only requests inside a scene step count. `CEMU_SMASH4_RB_EFFECTS=duplicate` makes every re-run request again (for comparison).
- **Write attribution** (`CEMU_SMASH4_RB_ATTRIB=3` frames at frame `CEMU_SMASH4_RB_ATTRIB_AT=230`, again every
  `CEMU_SMASH4_RB_ATTRIB_EVERY=600`): at every guest thread switch the write watch of MEM2, MEM1 and the foreground bucket is read
  and reset, and each changed byte of the regions is put down to the thread that ran (or to "between threads": the host). Bytes
  only other threads changed are left out from then on; bytes the logic thread changed too ("shared") as well, unless
  `CEMU_SMASH4_RB_SHARED=keep`. The report lists both, by thread, with names; and what each thread wrote outside the regions (the
  logic thread's, by heap: state the snapshot may miss).
- **Heap operations by other threads.** Cemu's `MEMAllocFromExpHeapEx` / `MEMFreeToExpHeap` report to the probe: another thread
  (or the host) allocating or freeing in a heap inside the regions makes a rollback across it unsafe, so it's skipped
  (`CEMU_SMASH4_RB_SKIP_FOREIGN=0` doesn't) and the first 16 are logged; the logic thread allocating outside the regions is logged too.

**The modes.**

| `CEMU_SMASH4_RB` | what |
|---|---|
| `save` | a snapshot every frame, no rollback: the ground truth with the snapshot's costs and attribution |
| `sync` | every `CEMU_SMASH4_RB_EVERY` (1) frames from frame `CEMU_SMASH4_RB_FROM` (240), back `CEMU_SMASH4_RB_DEPTH` (2) frames and re-run them on the same input; each re-run frame's G checksum is compared with its first run's (a mismatch: a Q line, the values in the probe log), and after the batch the snapshot is compared byte for byte with the first run's (`CEMU_SMASH4_RB_CHECK`, on; a difference: a Y line, the ranges named in the probe log, the first one's pages dumped to `smash4_rbdiff_s<session>_f<frame>_first.bin` / `_rerun.bin`) |
| `mispredict` | needs a tape being replayed. When the tape's input for frame F differs from frame F-1's (a "repeat the last input" prediction would be wrong), frames F .. F+`CEMU_SMASH4_RB_DELAY`-1 (4) run on frame F-1's input; then the state goes back to F and the frames are re-run on the tape's. Windows are `CEMU_SMASH4_RB_GAP` (8) frames apart at least. The checksum lines of the predicted frames are written when they're corrected, so the log is the confirmed timeline, comparable with a ground truth |

Rollbacks stop at the match's end (0006's E line), as netplay's will.

**Log lines.** `[rb] rollback (0007) on: ...` (settings, hooks); `[rb] region ...`, `[rb] the snapshot covers ...` (the set and what's
left out, by kind); `[rb] attribution ...` (per thread); `[rb] every 600 frames: ...` (saves: ms and pages, the write watch's ms;
rollbacks: restore ms, re-run ms a frame, the re-run saves' ms, checks; skipped and why; mismatches; effects re-attached, made,
killed; windows); `[rb] byte check ...`, `[rb] sync test: re-running frame ...`. In the checksum log: `RB s region NAME start end`,
`K s F f N restore_ms rerun_ms saves_ms check_ms pages same|DIFFERS|corrected killed`, `Q s frame from G_rerun G_first fields`,
`Y s F f bytes ranges first_address`, `RB s totals ...`. `tools/rollback/rollback_report.py LOG [--truth TRUTH_LOG]` summarises
them and compares the G lines with a ground truth up to the match's end; tests: `tools/rollback/rollback_report_test.py`.

| setting | what |
|---|---|
| `CEMU_SMASH4_RB` | `save`, `sync` or `mispredict` (off by default) |
| `CEMU_SMASH4_RB_DEPTH`, `_EVERY`, `_FROM` | sync: frames back (2), how often (every 1 frames), from which frame (240) |
| `CEMU_SMASH4_RB_DELAY`, `_GAP` | mispredict: frames on the wrong input (4), frames between windows (8) |
| `CEMU_SMASH4_RB_STORE` | `full`: full copies instead of deltas |
| `CEMU_SMASH4_RB_DIRTY`, `_VERIFY` | `compare`: no write watch; verify every N frames |
| `CEMU_SMASH4_RB_CHECK` | `0`: no byte check after sync rollbacks (the default since 0070; `1`: the check) |
| `CEMU_SMASH4_RB_EFFECTS`, `_KILL` | `duplicate`: re-run requests make effects again; `0`: don't kill a misprediction's effects |
| `CEMU_SMASH4_RB_HOLD_AUDIO` | `0`: AX frames keep coming during re-runs |
| `CEMU_SMASH4_RB_ATTRIB`, `_ATTRIB_AT`, `_ATTRIB_EVERY` | write attribution: frames per sample (3; 0 off), the first (230), then every N (600) |
| `CEMU_SMASH4_RB_ATTRIB_DEFER`, `_ATTRIB_REPEAT` | 0033: `0`: the attribution reads the write watch at every thread switch; `full`: its repeats watch MEM2, MEM1 and the foreground bucket, not only the regions |
| `CEMU_SMASH4_RB_WAIT_RENDER`, `_WAIT_RENDER_MS` | 0032 / 0034 / 0035: `0`: a restore doesn't wait for the live frame's render first; `done`: it waits for the render's start event, not its present; the wait's limit in ms (20) |
| `CEMU_SMASH4_RB_SND_DROP` | 0036 / 0038: (default) a re-run pass's sound command fails while it repeats the recorded run's; `0`: none fail; `all`: every re-run command fails |
| `CEMU_SMASH4_RB_SKIP_STREAM` | 0054: `wait` (default): the sound stream's reads don't stop a rollback; their FS objects are left out of the snapshot and a rollback first waits (at most 100 ms) for the stream thread's idle wait, else it's skipped. `1`: 0039's rule (a rollback back past one is skipped); `0`: not counted (0033) |
| `CEMU_SMASH4_RB_PRESENTS` | 0040: `kick`: during rollbacks the command manager's presents follow the pass that last kicked the render (0031), not one shown per scene render made |
| `CEMU_SMASH4_RB_FX_ORPHAN` | 0040: (default) the draw right after a GPU buffer bound into one of the effect heap's free blocks isn't made during rollbacks; `count`: counted only; `0`: off. 0041: blocks freed since the save count as free too |
| `CEMU_SMASH4_RB_SO_KEEP` | 0041: (default) a restore's change to the GPU's stream-out data in the effect heap (a 16-byte piece holding Cemu's signature) is undone; `count`: counted only; `0`: off |
| `CEMU_SMASH4_RB_SO_SCRUB` | 0041: (default) at a save, stream-out data in one of the effect heap's free blocks is zeroed and the buffer cache told; `count`: counted only; `0`: off |
| `CEMU_SMASH4_RB_SO_DRAWS` | 0041: `skip`: draws that read the GPU's stream-out data in the effect heap as a vertex buffer aren't made at all (a test: the GPU particles aren't drawn) |
| `CEMU_SMASH4_FXDUMP` | 0042: frames (a comma list, e.g. `302,1202,2402,3602`) at whose end (the live pass, after the save, before a rollback starts) every 4 KB page of the snapshot regions and the three locked caches is hashed; written to `smash4_fxpages_s<session>_f<frame>.bin` in the log folder. Off by default |
| `CEMU_SMASH4_FXDUMP_REF` | 0042: the prefix of an earlier run's renamed dump files (e.g. `P69_`: `P69_smash4_fxpages_s1_f1202.bin`): the pages whose hash differs from that file's at the same session and frame are counted by region, named in the log (the first 40) and written whole into this run's file. Without it (or the file missing) only the hashes are written |
| `CEMU_SMASH4_FXDUMP_PAGES` | 0042: how many differing pages a dump writes whole (default 192, 1024 with a mask (0043), at most 4096): the effect heap's first, then `.data`, the locked caches, the root heap, the rest |
| `CEMU_SMASH4_FXDUMP_MASK` | 0043: two prefixes of runs without rollbacks (e.g. `P69_,P72_`): a page whose hash differs between their files at that frame is noise, counted apart in the log and not written; without both files nothing is taken as noise |
| `CEMU_SMASH4_FXWORDS` | 0043: `default` (or `addr[:words],...`): those words at every live save, as `FW session frame word ...` lines in `smash4_checksums.log` (hex; `-` where not mapped). `default`: the effect library's object word `0x48254AA4`, the effect heap's chains `0x47E00040`, the deferred-free lists' pointer, index, buffers and counts, the camera / view matrix (`0x12C8165C`) and the effect library's copy (`0x47E45B4C`), and the other words run 35's byte checks name |
| `CEMU_SMASH4_RB_TD_RETAG` | 0043: (default) a restore sets the held teardowns' tag to its point; `0`: as before (the newest save's tag until the re-run's first save) |
| `CEMU_SMASH4_RB_TD_REMAKE` | 0044: (default) a held effect-library deferred free that a save after a restore's point made is held again by the restore and made again by the re-run's saves (not when its pointer is in a free block of the effect heap by then); `0`: as before (lost: its block leaks) |
| `CEMU_SMASH4_RB_TD_SAFE` | 0044: `1`: no held teardown or free is made at a save the coming rollback goes back past (sync: the rollback after the first save that is a multiple of `CEMU_SMASH4_RB_EVERY`, back `CEMU_SMASH4_RB_DEPTH`; mispredict: an open window); it waits for the next save, at most 64 frames past its first chance. Off by default: the frees then come a save or two later than without rollbacks |
| `CEMU_SMASH4_DRAWTRACK` | 0045: `1` (the default until 0070) every draw's attribute buffers bound since the thread's last draw, in the effect heap, hashed and followed across live frames (unchanged for 60+ frames counted; the 8 longest named every 600 frames); `all`: the rendering area's too (up to 64 KiB each); `0`: off (the default since 0070) |
| `CEMU_SMASH4_DRAWREC` | 0045: live frames (e.g. `1202,2402,3602`): the draws from the first present shown after each to the next written to `smash4_draws_s<session>_f<frame>.txt` (thread, `list` / `now`, every bound attribute buffer `a<slot>` (`~`: bound before this draw) and uniform block `v` / `p` / `g<slot>` as address+size#hash, attribute buffers with /frames unchanged) |
| `CEMU_SMASH4_RB_GPU_FLUSH` | 0018: (default) the restored pages are reported to Latte's buffer cache after a restore; `0`: not; 0045: `all`: the whole snapshot and the rendering area instead |
| `CEMU_SMASH4_RB_ORPHANS` | 0046: (default) before a restore, a model's render data made in the frames it takes back that the restored model won't hold is torn down (live, or held by 0020: made instead of dropped, with a model made after the point its other held releases too); every 600 frames a `0046:` line; `0` (or `off`): not (as 0045) |
| `CEMU_SMASH4_DRAWREFS` | 0047: (default) after each `CEMU_SMASH4_DRAWREC` record, the words in 0x10000000 - 0x50000000 pointing at its uniform blocks in the rendering area, its draws' r24 - r31 objects and 0046's torn-down instances (L1, 24 each), then at the objects holding those (their heap block up to 0x4000 bytes, else the 0x200 bytes below: L2, 12 each), to `smash4_refs_s<session>_f<frame>.txt`; `0`: not searched |
| `CEMU_SMASH4_RB_UNSCENE` | 0048: (default) right before each render data teardown 0046 makes, its instances (and its model's +0x6F0 when the restored model holds another) are taken out of every NU scene holding them (`0x0334095C`, then the scene's vt +0x64, as the scene manager's op 2); after the restore they're looked for again; every 600 frames a `0048:` line with the scenes' sizes; `0` (or `off`): not (as 0047) |
| `CEMU_SMASH4_GPUCHECK` | 0049: `1` (or `on`): during a session, after each GPU draw's buffers are synced (Latte's thread), every attribute buffer (the range the draw reaches) and uniform block it reads in the effect heap or the rendering area (up to 64 KiB) has its 1 KiB pages' memory hashes compared with Latte's buffer cache (stale pages counted, the first 8 stale buffers named); buffers elsewhere have only their stream-out pages counted; every 600 frames a `0049:` line; `sync`: and the stale pages uploaded again before the draw; unset or `0`: off (as 0048) |
| `CEMU_SMASH4_GPUSEQ` | 0049, with `CEMU_SMASH4_GPUCHECK`: `from-to` (live frames, e.g. `240-840`): for the GPU frames presented while the newest live frame is in that range, every draw with an effect-heap buffer or stream-out data (its shaders' hashes, its buffers' addresses, sizes, memory hashes, stale and stream-out pages), every stream-out write, and a line per GPU frame (live frame, restores so far, draws, stale draws), written to `smash4_gpuseq_s<session>.txt` when the window ends; unset: none |
| `CEMU_SMASH4_RB_PRESENT_WAIT` | 0050: (default `50`; 0051: off by default, `50` waits as run 44 did) before a rollback, after 0035's wait, while a scene render made hasn't been presented by NU's command manager (0040's credit above 0), the logic thread waits up to this many milliseconds for that present (polling every 0.25 ms), so 0018's drain covers its draws before the restore; every 600 frames a `0050:` line; `0` (or `off`): not (as 0049) |
| `CEMU_SMASH4_RB_EFT_FRAMEBUF` | 0051: (default on, sizes `0xE3800,0x63C00`) the effect heap's used blocks of these sizes, three of a size, found at a live save and left out of the snapshot (the effect library's per-frame buffers: a restore leaves them as they are); a comma-separated list of sizes replaces the default; `0` (or `off`): kept in the snapshot (as 0050). 0052: every used block of these sizes is a candidate, and the ones the draws bind go out (three of a size nobody binds after 60 live saves); a value from `0x10000000` up in the list is a block's data address, that block (any size) going out at the first live save after the look, e.g. `0xE3800,0x63C00,0x47F71A00,0x48055300,0x48138C00` |
| `CEMU_SMASH4_RB_EFT_KEEP` | 0053: (default `on`) the effect-heap buffers the frame recorded before a restore binds (the last two live frames' attribute / uniform-block binds) are copied before the restore and written back after it where the restore changed them, when the block is the same one at the restored point or the range is in a free block there; `count`: counted, not written back (as 0052); `0` (or `off`): not looked at |
| `CEMU_SMASH4_RB_DL_KEEP` | 0054: (default `on`) every display list ended in a session is copied with its frame; after a restore to point P the copies of frames P-2 and P-1 that differ from memory are written back, the copies of P on dropped; `count`: compared, not written back; `0` (or `off`): not copied. 0055: copied in live passes only; nothing is written back after the restore; at a batch's end the pending lists (frames K - 2 / K - 1 of a rollback at the step return of K) are compared with their copies and written back where they changed (`count`: compared only; `0`: no copies, so nothing pending and no redirect). 0056: the default is `count`; the comparison and `on`'s write-back use the lists' bytes just before the restore (the game fills placeholder packets after a list's end: writing the end-time copies back crashed run 50's P116) |
| `CEMU_SMASH4_RB_DL_REDIRECT` | 0055: (default on) a display list the logic thread begins in a re-run pass over one of the pending lists is built into a 512 KiB scratch buffer in Cemu's area instead (the game gets its size as usual); `0` (or `off`): built in place (as 0054). 0057: `auto` (its default) redirects in batches of fewer than 4 frames and builds in place from 4; `1` (or `on`): always (0135's default: run 76's fighters lagged after the 4-frame batches built in place) |
| `CEMU_SMASH4_RB_DL_CALL` | 0057: (default on) at a rollback's restore the pending lists (frames K - 2, K - 1) are copied into a 1 MiB ring in Cemu's area, and during the batch a call into one of them by another thread (the command manager) hands the GPU the copy; `0` (or `off`): the arena, as before |
| `CEMU_SMASH4_RB_EFT_RINGCOPY` | 0058: (default `auto`) in a rollback 3 frames back or more, the effect library's per-frame rings (0051 / 0052's six blocks) are copied at the restore into a 4 MiB buffer in Cemu's area; the buffer binds into a ring in the pending lists' copies (0057) and those another thread than the logic thread makes during the batch point at the copy; `1` (or `on`): at every rollback; `0` (or `off`): not copied (0057). 0059: `auto` also copies in every correction (any depth), and with the rings the effect-heap ranges the pending frames bind (0053's list), whose binds move the same way |
| `CEMU_SMASH4_RB_SND_WINDOW` | 0059: (default on) at a restore the recorded sound commands of the batch's frames are counted; a re-run command not in its own frame's recorded list fails while the batch hasn't sent it more often than the recorded run did in those frames (a sound a correction moved by a frame or two); `0`: let through (0039 / 0040) |
| `CEMU_SMASH4_RB_SND_LOOPS` | 0167: (default on) a re-run's start of a sound its first run made (the NU starts' voice makers 0x03672398 / 0x036724C4) is given the first run's voice while it plays, so the game's stop reaches it; a voice the corrected timeline doesn't start again is stopped if still playing `CEMU_SMASH4_RB_SND_ORPHAN` frames after it was made; `0`: neither (a loop a rollback re-ran played on forever) |
| `CEMU_SMASH4_RB_SND_ORPHAN` | 0167: frames (default 120, at most 36000) a voice no re-run took back may play before it is stopped as a loop; `0`: never stopped |
| `CEMU_SMASH4_NET_FRIENDS_PROBE` | 0168: (the environment only, default off) the With Friends probe: `1` logs how far the game's own Online -> With Friends screens get, `2` adds the login trick T1; Cemu offline and the game's network calls refused for the whole run, netplay not started (F5_probe.bat) |
| `CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT` | 0168: seconds (default 45, 5 to 600) a lib::net task may run before the probe ends it with an error |
| `CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS` | 0168: `stop` (default): at level 2 the tasks other than Login don't run while NEX isn't logged in; `run`: they run |
| `CEMU_SMASH4_RB_RERUN_DRAWS` | 0038: `1`: a re-run pass's own GPU draws (the logic thread's, outside display lists) are drawn, not skipped |
| `CEMU_SMASH4_RB_AX_DEDUP`, `_AX_WINDOW_MS` | 0035: `0`: AX voices that repeat one started before a restore are only counted, not muted; the window (150 ms) |
| `CEMU_SMASH4_RB_SKIP_LOADING`, `_SKIP_LOADING_MAX` | 0032 / 0033: `files` (default): no rollback back past a file command (not the sound's streams); `slices`: past a loading thread's slice (0032); `0`: neither; the rule stops for the session after N skips in a row (30; 0 never) |
| `CEMU_SMASH4_RB_SHARED` | `keep`: bytes the logic thread and another write stay in the snapshot |
| `CEMU_SMASH4_RB_SKIP_FOREIGN` | `0`: roll back across another thread's heap operations anyway |
| `CEMU_SMASH4_RB_REGIONS`, `_EXCLUDE` | `name:start:size,...` more regions; `start-end` / `start+size` more left out |
| `CEMU_SMASH4_RB_SCAN_EVERY` | frames between scans of the saved pages for new OS objects (60) |
| `CEMU_SMASH4_WRITEWATCH` | environment only, read at Cemu's start: `0` reserves guest memory without the write watch |

**New hooks** (each word checked first; `check_gameplay_sites.py` checks them and the code around them in both executables):
`0x033FA7E8` (`cmpwi r18, 1`, where the main loop's step call returns; ends a re-run, marks the live step's end), `0x032F00A0`
(`stwu r1, -0x48(r1)`, the effect manager's request), `0x032F0250` (`mr r3, r30`, its return with the handle), `0x032F0174`
(`li r3, 0`, its refusals). Other Cemu changes: `MemMapper` (the write-watched reservation, `GetWrittenPages` /
`ResetWrittenPages`), `MMU.cpp` (uses it), `ax_out.cpp` (the AX hold), `coreinit_MEM_ExpHeap.cpp` (heap operations).

Checked here: 0001 - 0007 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made from); g++ 13
syntax check (`-Wall -Wextra`, no warning in `Smash4Probe.cpp`) of `Smash4Probe.cpp`, `MMU.cpp`, `MemMapperUnix.cpp`, `ax_out.cpp`,
`coreinit_MEM_ExpHeap.cpp` (`MemMapperWin.cpp` only builds on Windows: the Actions build is its check); `check_gameplay_sites.py`:
118 of 118 sites in the vanilla executable and in `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (the snapshot store:
`Smash4Probe.cpp` itself, compiled with stubs for Cemu) passes: spans around left-out bytes, deltas and full copies restore every
kept byte and no left-out one, a re-run of the same frames passes the byte check, a changed frame fails it by exactly the changed
bytes, a later rollback over re-run frames, OS objects by tag; `rollback_report_test.py`: 10 tests. **Built** with MSVC on Actions: run 46567681859 (commit b0aac3a; apply, configure, build,
package and upload passed on its second attempt, the first stopped at the vcpkg.exe download; `Smash4Probe.cpp` and
`MemMapperWin.cpp` compiled without a warning). Not run yet: run 1 (`docs/rollback-phase2.md`) is the test.

## Whole passes (0008)

Phase 2, run 1 (`docs/rollback-netplay.md`, "Phase 2 results: run 1"): with 0007, P1 (save only) ran normally, but P2's first
rollback froze the game: Latte found a bad command in a display list (`0x136D19AC`) that the restore had changed, and the frames
re-run by calling only the scene step already gave other gameplay checksums. What differed after re-running 238-239 (145,330
bytes) was GX2 command data (PM4 packets in GX2's 4 MiB command pool, a root-heap block at `0x111C6E00`, and in display lists at
`0x135D1xxx` / `0x136D1xxx`), the stage's moving collision, the fighters' joint matrices and the camera: things computed between
two steps, by the main loop's draw side (vt `+0x2C`, `0x023A8150`: the managers' draws, the scene's draw `0x02FF53FC` with the
object world's draw phase `0x02BF3C68` and the effects' update) and the render threads it kicks. 0008:

- **The snapshot is taken where the step returns** (`0x033FA7E8`, already hooked by 0007): save point k + 1 is the state after
  step k. **A rollback restores the state after step f - 1 there and lets the main loop carry on**: the rest of that pass, then
  for each re-run frame the frame timing, the frame pacer, the draw side and the render threads' work, the scene-step hook and the
  step, exactly as the first run did. The frame counter goes back with the restore; each re-run frame gets its recorded pad input;
  the virtual clock's frame stopwatch is re-based at the jump; effect requests are still de-duplicated per frame. The rollback ends
  at the last re-run frame's step return (the byte check, the K line). Re-run frames are presented like any frame and take a pass
  each (16.7 ms): the sync test at depth 2 runs the match at a third of its speed, and the picture jumps back each frame. Phase 3
  makes re-runs skip presentation. The in-hook step re-run of 0007 is gone.
- **The AX hold is off by default** (`CEMU_SMASH4_RB_HOLD_AUDIO=1` turns it on): a re-run now spans whole passes in real time,
  and holding sound that long could starve the sound thread. Sounds of re-run frames play again.
- **GPU command memory** is never restored or compared: Cemu's GX2 reports its command pool (`GX2Init`), every display list the game
  builds (`GX2BeginDisplayList(Ex)`) and every one it calls (`GX2CallDisplayList`, `GX2DirectCallDisplayList`); logged as `[rb] GPU
  command memory: ...`. GX2 command-space reservations (`GX2ReserveCmdSpace`) and display lists begun are counted by who makes them:
  the logic thread in its step, the logic thread outside it, other threads (the `[rb] every 600 frames` line): whether the step
  itself builds GPU commands.
- **Checksums.** A frame closes (its F / G lines, the match's end) when it's confirmed: a frame on predicted input when it's
  corrected; a sync re-run of a frame whose first run was checked is compared with it (a Q line: `Q s frame from G_rerun G_first
  fields_that_differ field=hash ...`, flushed at once, and W lines with the re-run's values; the first run's are V lines, every frame
  with `CEMU_SMASH4_GAMEPLAY_VALUES=1`); the last re-run frame, whose first run never closed, is taken then.
- **Write attribution by phase.** The logic thread's writes are split into its step and outside it (between the step's return and
  the next scene-step hook: the draw side and the loop). Every range goes to the checksum log as an A line (`A s frame kind start end
  threads name`: `o` only other threads, `s` the logic thread too, `d` only the logic thread outside its step). The draw side's
  bytes stay in the snapshot (the next pass's draw side writes them again); `CEMU_SMASH4_RB_DRAWSIDE=exclude` leaves them out.
- K lines gain the rollback's wall time (restore to check); `rollback_report.py` reads the new columns, the Q lines' fields and the
  A lines (tests: 12).

Checked here: 0001 - 0008 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patches were made from); g++
13 syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it) and `GX2_Command.cpp`; `check_gameplay_sites.py`: 127 of 127
sites (0008's: the draw call, the draw side's calls into the scene's and the object world's draws and the effects' update, the step's
read of the catching-up flag) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0008: a
rollback over whole passes, `RbBegin` / `RbFinish` with the byte check passing and then failing on a changed frame, GPU command
memory left out of the restore, how a frame's checksum is closed) passes. **Built** with MSVC on Actions: run 46576713463 (commit
19a4925; every step passed; no warning in `Smash4Probe.cpp` or `GX2_Command.cpp`). Not run yet: run 2 (`docs/rollback-phase2.md`, P6).

## Parking and the watchdog (0009)

Phase 2, run 2 (`docs/rollback-netplay.md`, "Phase 2 results: run 2"): with 0008 the GPU error was gone, but the first whole-pass
rollback (frame 240) hung the game, and nothing after frame 235 reached the logs. 0008 saved and restored at the step's return
whenever, with the render threads (core0_scene_render, NU::CommandManager, ...) still working on the frame the draw side had kicked,
and it restored the logic thread's side of their handover while keeping theirs (the attribution had seen only them write it).

- **Parking.** At the step's return, before a save (and so before any restore, which follows a save at the same point), the logic
  thread sleeps 0.25 ms at a time until every thread on the park list is idle: waiting, and not for a mutex
  (`CEMU_SMASH4_RB_PARK_WAIT=game`: and only on an object in MEM2, not Cemu's own). The list: `CEMU_SMASH4_RB_PARK`, name prefixes,
  default `core0_scene_render,NU::CommandManager,NU::CPUSkinningManager,MultitaskEngine` (`none` parks nothing). Past
  `CEMU_SMASH4_RB_PARK_MS` (100; 5 after five misses in a row) the save is taken anyway and marked unparked; a rollback goes only
  from a parked save point to a parked one (else it's skipped and counted). The first three parks log each thread's wait (the
  object, whether it's in the snapshot); every miss logs who was busy. Read in the code: core0_scene_render (entry `0x0330218C`)
  waits for a frame on its object's event `+0x2618` and signals `+0x263C` when it takes one, then renders: an OS-event handover the
  snapshot leaves out, so a parked render thread can be rewound with the logic thread.
- **The render threads' bytes are kept in the snapshot.** An attribution range only park-list threads (and the logic thread)
  wrote is no longer left out (A line kind `r`): with both sides parked, their part of a handover goes back with the logic
  thread's. Other threads' bytes (sound, the host, GX2's event thread) stay out, and so do every thread's object and stack.
- **The watchdog**, a host thread: from a session's first rollback on, when the logic thread makes no progress (no scene-step hook,
  no step return) for 3 s it logs, flushed, every guest thread: its state, pc, lr and stack pointer (from its saved context, or the
  live registers for the running logic thread), up to 8 callers from its back chain, the queue it waits on with the object holding
  it (event, mutex, message queue, ...), whether that object is in the snapshot, and whether its page was written by the last
  restore; again at 12 s. `[rb] WATCHDOG: ...` lines.
- **Nothing lost on a hang.** Before a restore a `KB s F f begin` line, after it `KR s F f restored pages ms`, both flushed; from the
  first rollback on the checksum log is flushed at every hook and step return; the probe log was flushed each line (now also locked,
  the watchdog writes it too). `rollback_report.py` reports a rollback begun and not finished, and the `r` ranges (tests: 13).

Checked here: 0001 - 0009 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13 syntax
check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 133 of 133 sites (0009's: the render
thread's loop) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0009: a fake render
thread ready, waiting on an event, waiting for a mutex; rollbacks refused from an unparked save point and allowed between parked
ones; the watchdog's dump over it) passes. **Built** with MSVC on Actions: run 46580093412 (commit 28c7d2d; every step passed; no
warning in `Smash4Probe.cpp`). Not run yet: run 3 (`docs/rollback-phase2.md`, P7).

## Effects rewound (0010)

Phase 2, run 3 (`docs/rollback-netplay.md`, "Phase 2 results: run 3"): the first rollback restored, then the logic thread spun in
the effect manager's per-frame release (`0x032EE2E0` -> `0x032F3090` -> `std::list::sort` `0x032F4190`, which loops while the list
at manager `+0x44` `+0x28` counts non-zero, and found it empty). 0007-0009 left the manager's heap block out of the snapshot but
restored the game's small-object allocator (`0x10575A54`, `.data`) its lists' nodes come from, and the manager's `+0x44` object
also allocates in the effect heap. A restore put the nodes back and kept the counts.

- **`CEMU_SMASH4_RB_EFFECTS=rewind`** (the default): region `eft` is the effect heap, `[effect manager + 0]` / `[+ 4]` (what the
  manager's set-up `0x032EF7D4` gives NU's heap code at each battle's start; `0x47E00000` + 60 MiB in the modpack), and the
  manager's heap block is no longer left out. The manager, eft and the allocators they share go back together; eft's GPU command
  memory stays out (0008), and so do Latte's writes (0002). If the heap isn't found, a line says effects aren't consistent.
- **Re-runs make their effects again.** The request hooks (`0x032F00A0`, returns `0x032F0250` / `0x032F0174`) only check: a re-run
  frame's k-th request in the step should have the first run's arguments and get its handle. The K line gets a last field, the
  requests that differed in that rollback (`-` when effects aren't rewound); the session line counts both; the first 8 differences
  are logged. Nothing is killed. `rollback_report.py` reports the count for sync rollbacks (tests: 15).
- `CEMU_SMASH4_RB_EFFECTS=dedupe` keeps 0007-0009's way (manager and effect heap left out, re-run requests de-duplicated,
  a misprediction's leftovers killed): it hangs as run 3 did, kept for comparison. `duplicate` leaves them out and makes them again.
- **Heap operations by parked threads** (the park list) in the snapshot's heaps no longer count as foreign (which skipped rollbacks
  across them): those threads are idle at both ends of a rollback, so their operations go back with them, as their bytes have
  since 0009. They're counted in the session line.
- **The watchdog** reads a waiting thread's saved `lr` and `r1` big-endian, as Cemu's `__OSThreadStoreContext` stores them (`srr0`
  stays a host word: for a thread in an OS call, Cemu's export stub). 0009 printed them byte-swapped, so it walked no callers.

Checked here: 0001 - 0010 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 141 of 141 sites (0010's: the
effect heap's set-up, the release, the list sort and the node allocator) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0010: the effect heap found from the manager, the saved context read big-endian, re-run
requests checked in rewind mode, de-duplicated and killed in dedupe mode) passes. **Built** with MSVC on Actions: run 46583925905
(commit c287277; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 4 (`docs/rollback-phase2.md`, P8).

## Crash reports and the clock hunt (0011)

Phase 2, run 4 (`docs/rollback-netplay.md`, "Phase 2 results: run 4"): the first rollback went through and the fight came back
right, but the match clock (`0x104881F0`) came out 2 ahead (restored, then recomputed from something the snapshot doesn't rewind),
and Cemu died at the second rollback with no crash log, after a burst of "GX2RSetAttributeBuffer(): Offset exceeds buffer size".

- **Crash reports** (`[rb] CRASH REPORT: ...` in the probe log, `# [rb] CRASH REPORT: ...` in the checksum log, both flushed), set up
  with a session's rollbacks: an unhandled exception (a filter chained in front of Cemu's own, which still writes its crash log;
  for an access violation the host address read or written and its guest address), `abort()` (SIGABRT: where an uncaught C++
  exception ends), a C++ exception thrown on any thread once rollbacks have begun (a first-chance vectored handler: its type and
  `what()`, at most 4, it may still be caught), a stack overflow / heap corruption / stack buffer overrun seen first-chance, an
  invalid C runtime parameter. Each has the host thread (the CPU thread running guest code, Latte, or another), the host address
  with its module and offset, up to 24 host return addresses, and the rollback state (session, frame, re-running which frames, in
  the step or the draw side, the last restore's frame, pages and age, the logic thread's guest pc / lr). At most 6 reports.
- **`GX2RSetAttributeBuffer`** (`GX2_Resource.cpp`): an offset past the buffer's size made Cemu hand Latte `size - offset` (wrapped)
  and an address past the buffer. Now offset 0 is used, and `Smash4Probe::OnGx2rBadOffset` logs the first 16: the GX2RBuffer and
  its data (in the snapshot or not, which heap block), its flags and element size / count, the attribute index, stride and
  offset, the guest caller, the frame and the phase; the session line counts them. The game's only call is NU's attribute-buffer
  setter `0x036F3CE4`.
- **One lock for the probe log**: 0009 made `Log` lock a `static std::recursive_mutex` inside the template, one per argument list,
  so two threads (the watchdog, a crash report) could write the stream at once.
- **The clock hunt** (`CEMU_SMASH4_RB_HUNT_AT`, default the frame 2 after the first attribution window: 235; 0 turns it off): from
  the step return of the frame before to that frame's step return (its draw side and step), every 32-bit word that changes in the
  pages the logic thread wrote outside the snapshot during the attribution and in the bytes left out inside it (thread stacks, OS
  objects, the main loop's words, other threads' ranges; not GPU command memory). `H s F clock|plus1 0xADDR before after
  outside|left-out` lines for the words equal to the clock afterwards and the words that went up by exactly 1; the first 48 also
  in the probe log with where they are. The attribution's "outside the snapshot" lines now split the logic thread's writes into
  its step and the rest, the step's listed in full.
- **Watched words** (`CEMU_SMASH4_RB_WATCH`, default `0x104881F0,0x10470D14`: the clock and the battle frame count): for the first 4
  rollbacks, their values live (before the restore), restored, after each re-run pass's draw side (`dN`) and step (`sN`); a `WW`
  line and a probe-log line, with whether each word's page was restored.
- `rollback_report.py` reports H, WW and crash-report lines (a crash report fails the report; tests: 17).

Checked here: 0001 - 0011 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it) and `GX2_Resource.cpp`; the Windows-only crash-report code
also checked with clang against the mingw-w64 headers (stub types for the rest); `check_gameplay_sites.py`: 144 of 144 sites
(0011's: the GX2RSetAttributeBuffer call, the pass counter's getter) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0011: 11 depth-2 rollbacks in a row, each from a save point a re-run took, the state and the
mirror checked after each; the hunt's word compare; the GX2R report) passes, also built with AddressSanitizer and UBSan
(`RB_TEST_ASAN=1`). **Built** with MSVC on Actions: run 46588760938 (commit 564fea0, attempt 3: the first two failed in vcpkg's
download of ninja from GitHub's releases, before any compile; every step passed; no warning in `Smash4Probe.cpp` or
`GX2_Resource.cpp`). Not run yet: run 5 (`docs/rollback-phase2.md`, P9).

## The area after the effect heap, watchpoints and crash dumps (0012)

*0013 replaced region `aft` with the whole animation heap and removed the watchpoints (run 6: they broke the recompiler's
dispatch at frame 236). The access-violation reports and the minidump stay.*

Phase 2, run 5 (`docs/rollback-netplay.md`, "Phase 2 results: run 5"): the restore puts the match clock back and the re-run step
then adds 3; the logic thread writes 50 pages in its step right after the effect heap that no region covered; Cemu died of an
access violation in its recompiled code that no handler saw.

- **Region `aft`**: from the effect heap's end (`[effect manager + 0] + [+ 4]`) for `CEMU_SMASH4_RB_AFTER_EFT` bytes (default
  0x360000: `0x4BA00000`-`0x4BD60000`, the range phase 0 saw written; 0 leaves it out; it never reaches nus3's `0x4E800000`).
- **Watchpoints** (Windows; `CEMU_SMASH4_RB_DR`: four addresses, the first watched for writes, the others for reads and writes;
  default `0x104881F0,0x4BA02368,0x366222C0,0x39E400A4`; `0` turns them off): at the starts of frames s_rbHuntAt + 1 and + 3 (236,
  238) a helper thread suspends the CPU thread and sets / clears its DR0-DR3 and DR7. A vectored handler, first in line, takes the
  single-step exceptions they raise: the guest thread, frame and phase, the guest LR and the word before it, the word's value, the
  host RIP (recompiled code or Cemu's), at most 64; it clears DR6 and goes on. When the window closes the hits go to the probe log
  and DR lines. Cemu's own debugger and GDB stub use the same registers only while debugging.
- **Watched words** default to the clock, the battle frame count and the three candidate counters.
- **Access violations**: the vectored handler (0011) now also reports the first two access violations once rollbacks have run
  (first chance: recompiled code has no unwind data, so an exception there never reaches a filter; Windows ends the process with
  "StackHash"): the host address with its module (none: recompiled code), read / write / execute and the address, its guest
  address when it lies in guest memory, the guest pc / lr / ctr and GPRs as the recompiler last stored them, a host stack. The
  first also writes a minidump (`MiniDumpWriteDump`, indirectly referenced memory, thread info) to Cemu's folder as
  `smash4_crash_s<session>_f<frame>.dmp`, from a helper thread.
- `rollback_report.py` reports DR lines (tests: 18).

Checked here: 0001 - 0012 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); the Windows-only parts (crash reports, watchpoints,
minidump) with clang against the mingw-w64 headers (stub types for the rest); `check_gameplay_sites.py`: 144 of 144 sites in the
vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0012: the area's range, the watchpoint window
closing where the registers can't be set) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run
46593865781 (commit 838eac3; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 6 (`docs/rollback-phase2.md`,
P10).

## The animation heap and the traced step (0013)

Phase 2, run 6 (`docs/rollback-netplay.md`, "Phase 2 results: run 6"): Cemu crashed at frame 236, before any rollback, in the
recompiler's dispatch, right after 0012's debug-register watchpoints were armed; the guest was in a barrel's model animation code
with r3 a motion object in region `aft`.

- **No hardware watchpoints.** 0012's DR0-DR3 code and `CEMU_SMASH4_RB_DR` are gone.
- **Region `anim`** (`CEMU_SMASH4_RB_ANIM=0` leaves it out): the model animation heap. Its block comes from MEM_ARENA_2's bump
  allocator (`0x033746FC`, called at `0x03326314`) right after the effect heap's; the start is kept at `[0x1042428C]`; the size is
  what the call at `0x03326310` returns, decoded at run time: `lis r3, N; blr` (vanilla's getter `0x02010B18`: 22 MiB) or the
  modpack's cave (`0x04BAF024`: 46 MiB, 160 MiB when the word it tests is set). The heap's allocator object is at `[0x1057DBD8]`
  (`.data`, so in the snapshot since 0007). In the modpack: `0x4BA00000`-`0x4E800000`. Replaces 0012's `aft`.
- **The traced step** (`CEMU_SMASH4_RB_TRACE_AT`, default the frame after the hunt, 236; 0 turns it off): after the scene-step
  hook's own work (`HLE_DetSceneStep`), the step runs in Cemu's interpreter (`PPCInterpreterSlim_executeInstruction`) until the
  instruction pointer reaches the step's return (`0x033FA7E8`, not executed: the recompiler resumes there and runs the step-return
  hook), a quantum (`ppcThreadQuantum`) at a time with `OSYieldThread` in between, as `PPCCore_executeCallbackInternal` does. `mftb`
  is given the virtual clock (Cemu's interpreter reads the real time base). Before each instruction a load's address is worked out
  (lwz / lwzu / lbz / lbzu / lhz / lhzu / lha / lhau / lmw / lfs / lfsu / lfd / lfdu and their X forms, lwbrx / lhbrx); after it the
  match clock is read again. Logged: each change of the clock (`T s F clock 0xPC 0xLR before after`), each instruction that loaded
  from outside the snapshot (o) or from bytes left out of it (x), apart from the logic thread's own stack (`T s F load 0xPC o|x count
  0xFIRST 0xLAST 0xVALUE`, up to 8192 instructions), and the loads by page; the first 80 outside loads also in the probe log. Cut
  short at 400 million instructions.
- `rollback_report.py` reports T lines (tests: 19).

Checked here: 0001 - 0013 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 149 of 149 sites (0013's: the
animation heap's set-up and the motion object's size) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0013: the size from both kinds of call target, the flag, the range; the load decoder; a
fake step traced through a stub interpreter, its T lines checked) passes, also with AddressSanitizer and UBSan. **Built** with
MSVC on Actions: run 46598772175 (commit 62dcb76; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 7
(`docs/rollback-phase2.md`, P11).

## Traced passes (0014)

Phase 2, run 7 (`docs/rollback-netplay.md`, "Phase 2 results: run 7"): 0013's traced step never traced: Cemu's interpreter calls
`PPCRecompiler_attemptEnter` at every `bl` / `blr` / `bctr`, so the step ran recompiled and the probe's loop never saw its return.

- **`Smash4Probe::InterpretOnly(hCPU)`**: true while that thread's pass is traced; `PPCRecompiler_attemptEnter` and
  `PPCRecompiler_attemptEnterWithoutRecompile` (`PPCRecompiler.cpp`) then return at once, so the traced pass runs wholly in
  `PPCInterpreterSlim_executeInstruction`. Between quanta the loop yields (`OSYieldThread`) with the flag off; the other threads
  have their own `PPCInterpreter_t` and keep the recompiler throughout.
- **Traced by default** (`CEMU_SMASH4_RB_TRACE=0` turns it off): after each of the first two restores, the pass that follows, from
  the step-return hook (after the restore, `HLE_RbStepReturn`) to the next step's return: the draw side of re-run frame p0, then
  its step. `CEMU_SMASH4_RB_TRACE_AT=N` also traces live frame N's step (0013's, off by default now).
- T lines: `T s F clock 0xPC 0xLR before after draw|step`, `T s F load 0xPC o|x count 0xFIRST 0xLAST 0xVALUE draw|step`; the probe
  log lists the clock writes and the first 80 loads from outside the snapshot or, in the step, from bytes left out.
- A crash report during a traced pass ends with the last 64 guest pcs and the interpreter's pc / lr / ctr / GPRs (exact, unlike
  the recompiler's last stored values).
- `rollback_report.py` shows each T line's frame and phase (tests: 19).

Checked here: 0001 - 0014 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it) and `PPCRecompiler.cpp` (no new warning);
`check_gameplay_sites.py`: 153 of 153 sites (0014's: the draw-side list walk and the child's `+0x5BC` read run 7 crashed on) in the
vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0014: the stub interpreter sees InterpretOnly
during the traced pass and not after) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46602354364
(commit 98e8d00; every step passed; no warning in `Smash4Probe.cpp` or `PPCRecompiler.cpp`). Not run yet: run 8
(`docs/rollback-phase2.md`, P12).

## The clock's source and the whole batch traced (0015)

Phase 2, run 8 (`docs/rollback-netplay.md`, "Phase 2 results: run 8"): the traced pass named the clock's writer (`0x02FD348C`, a
copy of its object's `+0x314`) and the second rollback crashed again, in the re-run pass after the traced one.

- **Taint** (traced passes only): each GPR carries up to 4 load addresses its value came from; loads set it, the common integer
  ops (addi / addis / mulli / addic / subfic, rlwinm / rlwimi / rlwnm, ori / oris / xori / andi., add / subf / addc / subfc / adde /
  subfe / mullw / mulhw / divw / divwu / neg / addze / addme, and / or / xor / andc / nor / nand / eqv / orc / slw / srw / sraw /
  srawi / extsh / extsb / cntlzw) combine their sources'; other instructions leave it as it was (so the chain can lose a value; it
  says so). Every integer store (stw / stwu / stb / stbu / sth / sthu and their X forms, stwbrx / sthbrx) is kept: address -> pc,
  lr, value, the stored register's sources (up to 2^20 words).
- **A clock write followed back**: the stored register's sources; for each, whether it lies in the snapshot, left out or outside
  (with its region / heap), its value, and the store in this pass that wrote it (pc, lr) with that store's sources, breadth-first
  up to depth 6 and 24 words. `TC s F 0xPC | depth 0xADDR (where) = value, written at ... from ... | ...` and the probe log.
- **A rollback's trace covers its whole batch**: it ends at the step's return only once the frame counter has reached the batch's last
  frame; the intermediate step-return hooks run inside the interpreter (they save, as usual) and the trace goes on into the next
  pass's draw side.
- **Crash reports during a traced pass** add the last 32 loads (pc: address = value) and, for each GPR holding a MEM2 address,
  where it lies (region and heap block, or outside the snapshot and which heap).
- `rollback_report.py` shows TC lines (tests: 19).

Checked here: 0001 - 0015 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 159 of 159 sites (0015's: the
clock's writer and the `+0x314` setter) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp`
(0015: the store and taint decoders; a fake traced pass whose clock write is followed back to an outside load) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46607394616 (commit 10afd46; every step passed; no warning in
`Smash4Probe.cpp`). Not run yet: run 9 (`docs/rollback-phase2.md`, P13).

## GPU command memory per battle (0016)

Phase 2, run 9 (`docs/rollback-netplay.md`, "Phase 2 results: run 9"): the match clock's source (`0x12B60A94`) and the second
rollback's crash chain (`0x12B639C0`, `0x12C89A80`) lay in three 512 KiB display lists the menus had begun (0008 kept every
range since boot, at `GX2BeginDisplayList`'s capacity), whose heap blocks the battle had since reused.

- **`GX2EndDisplayList`** (`GX2_Command.cpp`) now reports the list's used size (`OnGpuCommandMemory` kind 3). `GX2BeginDisplayList` /
  `Ex` (kind 1) only note the list as being built; it is left out from its end, for the bytes used. `GX2CallDisplayList` /
  `GX2DirectCallDisplayList` (kind 2) and the command pool (kind 0) as before.
- **Per battle**: `Det_OnBattleSeed` calls `RbGpuCmdBattleStart`: every display list seen so far is forgotten (counted), the command
  pool kept. The session's region set (`RbTakeGpuCmd(true)`) then has only the pool and the battle's own lists.
- **The in-step check**: when an attribution window closes, every byte the logic thread changed in its step that an exclusion
  covers is counted by the exclusion's kind; outside the loop's words, thread objects / stacks and OS objects, the ranges are
  listed (probe log, first 24) and written as `LX s F 0xSTART 0xEND why` lines.
- `rollback_report.py` reports LX lines (tests: 20).

Checked here: 0001 - 0016 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it) and `GX2_Command.cpp` (no new warning);
`check_gameplay_sites.py`: 161 of 161 sites (0016's: the step's store to the clock object's `+0x314`) in the vanilla executable and
`exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0016: a begun list left out only once ended, for its used size; a
battle's start keeping only the pool) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run
46611314869 (commit cbeef49; every step passed; no warning in `Smash4Probe.cpp` or `GX2_Command.cpp`). Not run yet: run 10
(`docs/rollback-phase2.md`, P14).

## Sound handles (0017)

Phase 2, run 10 (`docs/rollback-netplay.md`, "Phase 2 results: run 10"): the fourth rollback crashed calling a sound handle's
object that the sound thread had freed and reused; the handle had come back with the restore, the object's refcount hadn't.

- **The handle** (read in the code): `{ +0 object, +4 generation [0x10446614], +8 magic 0x00876500, +0xC flag }`; its object's
  refcount at `+0x18` (atomic inc `0x0369945C` / dec `0x03699478`, called through `0x03674660` / `0x03674668`).
- **Hooks** (each first word `mflr r0`, run afterwards; installed when the words around them are as expected): `0x036733C0` release,
  `0x03673424` attach, `0x03673234` check. They act only on the logic thread while rollbacks run (`CEMU_SMASH4_RB_SOUND=0`: never).
- **Release**: if the handle holds an object and its generation is current, the decrement is recorded with the latest save point
  (`RbSave` tags), the handle cleared (`+0xC` = 0, `+0` = 0) and the function returns without decrementing. At each save point k
  the held decrements tagged before k - (ring size + 1) are applied (the probe writes `+0x18` - 1; the guest is single-core). A
  restore to p0 drops those tagged p0 or later.
- **Attach**: recorded with the latest save point when the handle's magic is right; the game's code then runs (its own release of
  the old object goes through the hook above). A restore to p0 decrements the objects attached at p0 or later.
- **Check**: if the handle's object doesn't look alive (vtable at `+0x2C` not in the executable's data, its `+0x24` / `+0x6C` not
  code, refcount 0 or over 0xFFFF) it returns 1 (finished) without running the game's check.
- The session's end applies every held decrement. The session line counts held / applied / dropped releases, taken / undone
  references and stale handles.
- **V lines**: non-fighters print `en=` (each energy's two words and flag) and `id16=`; the world line `pools=` (the ground
  manager's three pools' hashes).

Checked here: 0001 - 0017 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 173 of 173 sites (0017's: the sound
handle code) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0017: a release held then
dropped by a restore, held then applied out of reach, an attach undone, a dead object reported finished, the flush) passes, also
with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46616311167 (commit 827851b; every step passed; no warning in
`Smash4Probe.cpp`). Not run yet: run 11 (`docs/rollback-phase2.md`, P15).

## Sound starts, rendering area, presents (0018)

Phase 2, run 11 (`docs/rollback-netplay.md`, "Phase 2 results: run 11"): no sound effect was heard with a rollback every frame;
landing, dash and shield-hit effects stayed on screen; the picture looked rolled back all the time; Cemu crashed at session 1 frame
966 in the draw side of a re-run pass.

- **Sound starts.** The SoundModule's two starts (`0x03673854`, called at `0x033F191C`; `0x03673974`, at `0x033F1948`) release the
  handle (`r5`, kept in `r28`), make a voice with a NUS command (`bl 0x036768F0` at `0x03673934` / `bl 0x03676FA0` at
  `0x03673A54`; `r3` player, `r4` the sound's description, `r5` where the voice goes) and attach the handle to it when that
  returns 0. Those two calls are hooked (installed when their words are those `bl`s), on the logic thread in the step while
  rollbacks run:
  - first run: each start is recorded in its frame's list (path, `r3`, `r4`, the description's first 0x20 bytes, handle or not);
    the start's own attach that follows (0017's hook, called from `0x03673950` / `0x03673A70`) records the voice;
  - a restore to p0 no longer drops at once the references attached at p0 or later: they wait for the batch's end;
  - re-run: the k-th start of a frame that matches the k-th of the previous run's list keeps that voice: the maker isn't called
    (`r3` = 0, the voice written where it goes), and, with a handle, the voice's waiting reference is dropped right before the
    game's attach takes it again; without a handle the voice just plays on. A start that doesn't match makes its own voice. The
    frame's list becomes the re-run's;
  - at the batch's end the references nothing took back are dropped: the voices the corrected timeline doesn't ask for stop.
  - `CEMU_SMASH4_RB_SOUND_DEDUPE=0`: re-runs make every voice again, as with 0017. The session line counts first-run starts,
    re-run starts given the first run's voice (with / without a handle) and starts made again.
- **The rendering area** `0x36600000`-`0x42220000` (no heap the probe saw: NU's render objects, GX2 register shadows, skinned
  vertices, stream-out) is a snapshot region, `render`. Run 11's crash: the model teardown `0x0341EE14` runs `0x034786D4` on
  `[model + 0x6E4]` (at `0x0341F154`), which calls each entry's vtable slot `+0x14` (lr `0x03478718`); the entry `0x417DD040`, in
  this area, had been torn down by the first run's draw side, and the restore brought the model back but not it (pc 0). As in
  the other regions, the attribution leaves out bytes only non-parked threads or the GPU write (run 11: `0x36EBE000`-`0x36EC6000`
  among them, written by Latte) and keeps the parked render threads' own (0009: NU's command manager and skinning threads and
  `core0_scene_render` are parked at every save point). `CEMU_SMASH4_RB_RENDER=0` leaves the area out.
- **The GPU before a restore.** The restore waits until the GPU has retired every command buffer submitted (host-side, on the
  retire timestamp; nothing is added to the command stream; at most 0.5 s). Run 11 logged "Detected error in GPU command buffer"
  at `0x136D1A20` (an effect draw list in the root heap) as restores rewrote memory the GPU was still reading.
  `CEMU_SMASH4_RB_GPU_DRAIN=0` turns it off. After the restore, the restored pages go to Latte's buffer cache as a DCFlush would
  (`LatteBufferCache_notifyDCFlush`, in runs of pages), so vertex, uniform and effect buffers it caches are read again
  (`CEMU_SMASH4_RB_GPU_FLUSH=0`: not).
- **Re-run passes present nothing.** While a batch re-runs, `GX2SwapScanBuffers` (NU's present `0x036F4E88`) returns at once
  (no flip asked, nothing on screen) and `GX2WaitForVsync` (NU's frame wait `0x036F5008`) and `GX2WaitForFlip` don't wait; the
  pass after the batch presents as usual. `CEMU_SMASH4_RB_SKIP_PRESENT=0`: re-run passes present and wait as live ones.
- **No park while the attribution samples.** Run 11's only failed parks (three 100 ms waits each time, at frames 230-232 and
  830-832) came while the attribution was sampling, when no rollback runs anyway; the park now returns at once then (the save
  point is marked unparked, as before), counted on the session line.
- **Traced passes** (0014 / 0015) are off unless `CEMU_SMASH4_RB_TRACE=1`: run 11's wp / ground differences came only in the two
  traced batches (run in the interpreter). V lines add `posx=` (the position's three float bits) and `speedx=` (the summed speed's).
- The session line adds the GPU drains (count, ms avg / max, timeouts), the ranges reported to the buffer cache and the presents /
  vsync waits skipped; the install log a `[rb] 0018:` line with the settings.

Checked here: 0001 - 0018 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `GX2.cpp` and `GX2_Event.cpp` (`-Wall -Wextra`, no new warning); `check_gameplay_sites.py`:
183 of 183 sites (0018's: the voice makers' calls, the present and vsync calls, run 11's crash site) in the vanilla executable and
`exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0018: a start kept with and without a handle, one dropped at the
batch's end, one made again, none recorded outside the step; the GPU drain; restored pages reported in runs; presents skipped only
in re-runs; no park tried while the attribution samples) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on
Actions: run 46624083956 (commit 31e8383; every step passed; no warning in `Smash4Probe.cpp`, `GX2.cpp` or `GX2_Event.cpp`). Not
run yet: run 12 (`docs/rollback-phase2.md`, P16).

## Render threads' bytes, condition wake-ups (0019)

Phase 2, run 12 (`docs/rollback-netplay.md`, "Phase 2 results: run 12"): Cemu froze at session 1 frame 269, after 29 rollbacks,
re-running 267 .. 268.

- **The deadlock.** NU's command manager and the draw side hand work over through `{ +0 cond, +0x1C mutex, +0x48 a 64-bit state }`
  at manager `+ 0x120` (`0x39E40960` in run 12); `0x036D50D8` locks the mutex and waits on the cond until the state equals the
  value it wants. The draw side waits for 0 (idle, `0x036ECDF4`), the manager for 1 (work, `0x036ED4D4`). The state word
  `0x39E409AC` is written only by `core0_scene_render` and the manager, both parked, so 0018 kept it in the snapshot (the 0009 rule
  for parked threads' own bytes) and the restore wrote it back under the two waiting threads, with no signal: each waited for the
  other.
- **In the rendering area, no other thread's bytes go back.** The attribution now leaves out the parked render threads' own
  bytes inside `0x36600000`-`0x42220000` too (elsewhere the 0009 rule stays), so what goes back there is what the logic thread
  wrote (and bytes no thread was seen writing while it sampled). The draw side's render objects (run 11's
  crash) are the logic thread's and still go back. The attribution's log line counts the bytes left out this way.
- **Conditions woken after a restore.** Every condition variable a parked thread waits on (its queue's owner tagged `cNdV`) is
  woken once after each restore, without a reschedule: a spurious wake-up, after which the waiter checks its predicate and waits
  again if it doesn't hold. Any predicate a restore changes under a waiting thread is then seen. `CEMU_SMASH4_RB_COND_WAKE=0`
  turns it off. Counted on the session line.
- **Display list calls checked.** Run 12 had 164 "Detected error in GPU command buffer" dumps on eft data in the root heap
  (`0x136D1C40`, `0x136D2800`, block `0x136D0F20` of 512 KiB, written by the draw side) run as display lists. Each
  `GX2CallDisplayList` / `GX2DirectCallDisplayList` during a session now checks the list's first word (a PM4 type-3 or filler
  header); one that isn't is counted and the first 16 logged with the calling thread, its lr, the frame and live / re-running, to
  tell a stale list address the game got back from a restore from a stale call queued in a command buffer.

Checked here: 0001 - 0019 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 187 of 187 sites (0019's: the
handshake wait, its two callers) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0019: a
parked thread's cond woken, not an event nor an unparked thread, the switch; the rendering area's bounds; a bad display list call
counted) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46629162905 (commit 21ab105; every
step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 13 (`docs/rollback-phase2.md`, P17).

## Teardowns held, rendering area out (0020)

Phase 2, run 13 (`docs/rollback-netplay.md`, "Phase 2 results: run 13"): Cemu crashed at the first rollback, in NU::CommandManager's
first pass after the restore (guest pc `0x03729378`, called from `0x036F4600`, reading `0xC`). With 0019 the logic thread's side of the
manager's queue went back and the manager's own side didn't. Run 12 (the whole area restored) had deadlocked the manager; run 11
(the area left out) ran 966 frames and about 700 rollbacks before its one crash.

- **The rendering area is left out again** (0018's region off by default). `CEMU_SMASH4_RB_RENDER=1` puts it back, with 0019's rule
  (only the logic thread's bytes there).
- **The model render data's teardown is held.** Run 11's crash: the model teardown `0x0341EE14` calls `0x034786D4` on
  `[model + 0x6E4]` (at `0x0341F154`, its only caller); that releases 3 x 5 entries (vtable slot `+0x14` on `+0x0`, `+0xC`, `+0x10`;
  the animation manager on `+0x4`; `[0x1042E94C]` on `+0x8`) and deletes the object. The entries' render objects are in the area. On
  the logic thread while rollbacks run, that call isn't made: the object and flags are recorded with the latest save point, and
  the model clears its pointer and goes on as usual.
  - A restore to p0 drops the held teardowns from p0 on: the restored model points at the object again, intact, and the re-run
    tears it down again (held again).
  - At save point k, the teardowns tagged before k - reach are made (`PPCCoreCallback(0x034786D4, object, flags)`) at the top of
    `RbSave`, before the save; reach = the deepest rollback the mode makes (`max(depth, delay)`) + 2.
  - The session's end makes the rest. `CEMU_SMASH4_RB_TEARDOWN_HOLD=0`: not held.
  - For those few frames the object's render objects stay registered; the model itself is gone.
- **Release loops guarded.** In `0x034786D4`'s three loops (`0x03478708`, `0x03478788`, `0x034787C4`) an entry whose vtable isn't in
  the executable's data or whose slot `+0x14` isn't code is skipped and cleared, as after a release (counted; the first 8 logged).
  The game's code runs as usual outside sessions.
- 0019's condition wake-ups and display-list call checks stay. The session line counts teardowns held / made / dropped by a restore
  / leaked and the entries skipped.

Checked here: 0001 - 0020 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 194 of 194 sites (0020's: the release
loops and their clears, the delete) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0020:
a teardown held, dropped by a restore, let go out of reach, made outside rollbacks; the guard on a live and a dead entry and outside
a session; the area off by default) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run
46633394354 (commit aab33b2; every step passed).

## Destructor releases held, display-list blocks, rollback time (0021)

Phase 2, run 14 (`docs/rollback-netplay.md`, "Phase 2 results: run 14"): 724 sync rollbacks with no G mismatch, then a crash at
session 1 frame 966 again, re-running 967 .. 968 in the draw side: guest pc `0x0341F158` (the code after 0020's held call, entered on
its own), lr `0x0341F178`, ctr 2. The model teardown `0x0341EE14` had gone on to release `[model + 0x790]` through its vtable slot
`+0x14` at `0x0341F174`: another render object the first run had destroyed.

- **Every release a model destructor makes through a vtable is held** like 0020's teardown: 15 sites, each a `bctrl` after
  `lwz rX, 0x14(rY)` (`0x1C` at `0x0341F128`) and `mtctr rX`, checked at install:
  - `0x0341EE14`: the arrays at `+0x750` / `+0x760` / `+0x770` (`0x0341EF94`, `0x0341F018`, `0x0341F090`), `+0x7A8` (`0x0341F128`),
    `+0x790`, `+0x2A0`, `+0x748` (`0x0341F174`, `0x0341F194`, `0x0341F1B4`);
  - the base destructor `0x0341F2EC` (`+0x2A0`, `0x0341F3CC`) and its four derived destructors (`0x0341DEF8`; `0x03429870`,
    `0x03429890`, `0x034298B0`, `0x034298D0`; `0x03429D9C`; `0x0342E380`).
  On the logic thread while rollbacks run, with an object in r3, the call isn't made: the object, r4 and the slot read (ctr) are
  recorded with the latest save point. A restore before it drops it; once out of reach it is made (`PPCCoreCallback(slot, object,
  r4)`) at the top of `RbSave`; the session's end makes the rest. `CEMU_SMASH4_RB_TEARDOWN_HOLD=0` turns 0020's and these off.
- **Display lists' heap blocks.** When a display list (0016's, at its end) lies in a heap block of 64 KiB to 2 MiB in the snapshot,
  the whole block is left out (as GPU command memory, for the battle). Run 14's three "Detected error in GPU command buffer" were
  NU::CommandManager (lr `0x032F2338`, `GX2CallDisplayList` at `0x032F2334`) calling a list at `0x13651A00` in the 512 KiB block
  `0x13650F00`, whose first word a restore had put back from an older frame's layout. `CEMU_SMASH4_RB_DL_BLOCKS=0`: only the lists'
  bytes, as in 0016. The first 8 blocks are logged.
- **Where a rollback's time goes.** Between the restore and the check, each guest thread's slices are timed by kind: the logic
  thread (its re-run steps reported apart), the parked render threads, the others; the rest is time with no guest thread running.
  A `KT s F f wall logic steps render other rest` line per rollback in the checksum log (`rollback_report.py` prints the averages);
  averages on the session line.

Checked here: 0001 - 0021 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 211 of 211 sites (0021's: the 15
releases, the base destructor's call of the teardown, NU's display list call) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0021: a release held with its slot, dropped by a restore, made outside rollbacks; the time
split by thread kind) passes, also with AddressSanitizer and UBSan; `rollback_report_test.py` (21 tests: KT lines). **Built** with MSVC on Actions: run 46638084785 (commit 7ce8532; every
step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 15 (`docs/rollback-phase2.md`, P19 / P20).

## Deferred frees, all sound starts, waits (0022)

Phase 2, run 15 (`docs/rollback-netplay.md`, "Phase 2 results: run 15"): P19 (a rollback every 4th frame) ran 570 rollbacks with no G
mismatch, past frame 966, and froze at frame 2528 with the sound; sounds sometimes repeated; effects stayed on screen.

- **The freeze.** The watchdog found the logic thread running (not waiting) at a Cemu export stub, lr `0x04A58D08`: inside a free
  called from the effect library's deferred-free flush `0x04A58C8C`. That flush runs once a frame: it moves to the list of three
  frames back (index `[0x10455824]`, lists `[0x10CD00E8 + 4i]`, counts `[0x10CD00F4 + 4i]`) and gives every pointer in it, up to a
  0, to the allocator `[0x1045581C]`'s slot `+0x1C` (at `0x04A58D04`); the append (`0x04A58B04`) has no bound. Most likely a
  pointer the first run had freed went to the allocator again from the re-run (or a list kept entries past a rewound count), and
  the heap's lists broke; the logs can't show which.
  - The free at `0x04A58D04` is held like 0021's releases (it is in their site table): recorded with the allocator, the pointer and
    the slot, dropped by a restore before it (the restored list holds the pointer again and the re-run frees it again), made once
    out of reach before the save. The session line counts them apart.
  - The three lists (`[0x10455820]` pointers each) are added to the snapshot when they're outside its regions, so a restore can't
    leave entries past a rewound count; the install log says where they are.
- **Sound starts.** 0018 hooked two start paths, and in a battle they made no start at all (the session lines: "sound starts 0");
  the fighters' sounds go through seven others, called through function pointers. All nine are hooked now (`RB_SND_SITES`, checked
  at install with the attach after each):

  | start | maker call | voice | handle |
  |---|---|---|---|
  | `0x03673854` | `0x03673934` -> `0x036768F0` | `[r5]` | r28 |
  | `0x03673974` | `0x03673A54` -> `0x03676FA0` | `[r5]` | r28 |
  | `0x03673A98` | `0x03673B80` -> `0x036771D8` | `[r7]` | r28 |
  | `0x03673BC4` | `0x03673C68` -> `0x036777DC` | `[r5]` | r31 |
  | `0x03673CA8` | `0x03673D4C` -> `0x036779BC` | `[r5]` | r31 |
  | `0x03673E0C` | `0x03673E80` -> `0x03677C24` | `[r3]` | r31 (required) |
  | `0x03673EB0` | `0x03673F20` -> `0x03678BB4` | r3 | r31 (required) |
  | `0x03673F48` | `0x03673FBC` -> `0x03677AEC` | r3 | r30 |
  | `0x03674014` | `0x03674088` -> `0x03678640` | r3 | r30 |

  A start is hashed from r3 - r6 (not the voice's out pointer) and, for the first five, the sound description's first 0x20 bytes at
  r4, plus whether it has a handle. Starts are recorded on the logic thread in and out of the step: under key 2F in frame F's step,
  2F + 1 after it (the next pass's draw side); a restore to p0 resumes at 2(p0 - 1) + 1, and a re-run key's list replaces the old
  one when the key changes. A matched start with a voice returned in r3 gets the first run's voice (without a handle: 1, the caller
  only tests it).
- **The logic thread's waits.** While a rollback runs (restore to check), each time the logic thread is taken off the CPU waiting,
  the time until it's put back is summed by its wait object and lr; the longest six go to the log with each session line ("0022:
  what the logic thread waited on"). Run 15: 13.2 of a rollback's 20 ms ran no guest thread.

Checked here: 0001 - 0022 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 228 of 228 sites (0022's: the seven
start paths' maker calls and attaches, the deferred free) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0022: starts keyed by the step and after it, a start whose voice comes back in r3, the deferred
free held, a wait summed) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46707876212 (commit
9953b57; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 16 (`docs/rollback-phase2.md`, P21 / P22).

## Scene renders skipped, heaps checked (0023)

Phase 2, run 16 (`docs/rollback-netplay.md`, "Phase 2 results: run 16"): P21 ran 553 rollbacks with no G mismatch, then froze at
frame 2463, the logic thread running inside an allocation from the effect library (`0x04A58AE0` -> `[0x1045581C]`'s slot `+0x14` ->
`0x032F1FE0`, which calls its heap's slot `+0x1C`; lr `0x032F2014`). Run 15 had frozen inside a free from the same library. A heap's
lists or lock were broken before then; the logs can't say where.

- **The scene render thread doesn't draw re-run passes.** core0_scene_render's loop (`0x0330218C`) waits for its start event
  (`+0x263C`), draws the scene (`bl 0x03333A48` at `0x033021CC`) and signals its done event (`+0x2618`); the draw side waits for that
  (`0x033026EC`). 0022's wait log: 14.4 ms of each rollback went there (queue `0x10491328`, lr `0x033026F0`), with no guest thread
  running: the GPU drawing frames nobody sees, at the user's 4K. In re-run passes the call is skipped (the thread still signals);
  live passes draw as before. Counted on the session line. `CEMU_SMASH4_RB_SKIP_RENDER=0`: re-run passes are drawn.
- **The snapshot's heaps are checked.** At the session's first check, every expanded heap whose header is in the snapshot and whose
  chains are whole is listed (the log names them); from then on each is walked before and after every restore, after the held
  operations made at a save (0020 - 0022) and after a batch's last re-run step: the free and used chains (`+0x40` / `+0x48`: each
  block inside the heap's bounds, its back link, the tails, no cycle) and the spinlock (`+0x20`) not held. The first damage is
  logged ("HEAP DAMAGE (0023)": the heap, where it was found, the frame, what is wrong; also in the checksum log) and rollbacks
  stop for the session, so the match goes on without them if the heap still works. `CEMU_SMASH4_RB_HEAP_CHECK=0`: no checks.

Checked here: 0001 - 0023 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 234 of 234 sites (0023's: the scene
render's draw and events, the draw side's wait, run 16's freeze site) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0023: a whole heap passes; a held spinlock, a broken back link and a cycle are damage; the scene
render skipped only in re-runs) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run
46712819705 (commit fea778a; every step passed).

## GPU writes in heaps, heap repair, clean stops (0024)

Phase 2, run 17 (`docs/rollback-netplay.md`, "Phase 2 results: run 17"): 0023's check found the effect heap's free chain broken
right after a restore at frame 2239: block `0x49489D00`'s back link `0x49488780`, not `0x49488D00`. `0x49489D00`-`0x49489D50` was one of
86 ranges left out since the GPU had written them (0x100-byte eft blocks, the GPU's particle data); the heap had since reused the
address for a free block, whose header the restore kept live. Rollbacks then stopped in the middle of the batch 2238 .. 2239: the
game went on from the restored state with the tape past it (a desync), the audio died at DK's fall, and the game crashed at frame
3233 in the deferred free on the broken heap.

- **GPU-written ranges in heap regions stay in the snapshot.** A range the GPU wrote is left out only in .data and the caves
  (GX2's fences and timestamps); in every heap region (root, fm, nu, eft, anim, the deferred-free lists) it goes back with the rest
  (the GPU writes it again; the restored pages are reported to the buffer cache as in 0018). Counted; the first 8 logged.
- **A heap damaged by a restore is restored again whole.** When the check right after a restore fails, that heap's pages are
  restored again from the same pre-images with every byte but OS objects, thread objects and stacks, the main loop's words and the
  page edges (display lists, GPU writes and other threads' bytes included), then checked again: whole, the rollback goes on
  (counted, logged); still damaged, rollbacks stop at the batch's end.
- **Clean stops.** Damage found before a restore stops rollbacks at once (no restore runs); found during a batch (after a restore
  and its repair, after held operations made at a re-run save, after the batch) it stops them when the batch ends (`RbFinish`), so
  the re-run frames are replayed with their recorded input. A stop (also the tape's and a mispredict window's) settles what the
  rollbacks hold: the held sound releases go through and the references waiting for the batch's end are dropped (0017 / 0018's
  flush), the held teardowns / frees are made (or dropped if a heap was ever found damaged), every waiting condition is woken once,
  and the sound state (the counts, the sound system's flags, the sound threads' waits) is logged before and after.
- **The draw side's wait for the scene render is skipped in re-run passes** (`bl 0x033026D8` at `0x033026EC`: `OSWaitEvent(+0x2618)`).
  Run 17: with the draws skipped, the logic thread still waited 13.3 ms once a rollback there, for the live frame's render still
  on the GPU when the batch began. The re-run passes still signal the render thread, which skips its draw and signals done, so
  the first live pass after the batch waits as before. `CEMU_SMASH4_RB_SKIP_RENDER=0`: neither is skipped.

Checked here: 0001 - 0024 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 235 of 235 sites in the vanilla
executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0024: a damaged heap found without stopping, a stop held
to the batch's end, a stop settling a held sound release and dropping held teardowns, the draw wait skipped only in re-runs, a
GPU-written range kept in a heap region, a header in a left-out range put back by the repair) passes, also with AddressSanitizer
and UBSan. **Built** with MSVC on Actions: run 46719655071 (commit 08d4157; every step passed).

## Left-out heap ranges tied to their block (0025)

Phase 2, run 18 (`docs/rollback-netplay.md`, "Phase 2 results: run 18"): P25 (every 4th frame) played the whole match (891
rollbacks, no G mismatch, no heap damage, the audio right) but dust, wind and shield-hit effects stayed on screen for good, into
the menus; P26 (every frame) hung at frame 346.

- **GPU-written ranges in heaps are left out again** (0024 kept them in the snapshot: the effects the GPU draws from those eft
  blocks were then put back with stale contents and stayed). What run 17's damage needed instead: **every range left out inside an
  expanded heap in the snapshot** (GPU-written, GPU command memory, other threads' and shared bytes) is tied, before the first
  restore that sees it, to the used heap block holding it (0023's heap list; the used chain walked once a restore). Before each
  restore a range whose block is gone, is now a different allocation (start or size), or that doesn't lie inside one used block
  (it would cover a block header) goes back in the snapshot (counted; the first 12 logged); a GPU-written one the GPU writes again
  is left out again, tied to its new block. `CEMU_SMASH4_RB_EX_BLOCKS=0`: not checked (nor with `CEMU_SMASH4_RB_HEAP_CHECK=0`).
- **The draw side's wait for the scene render is made again in re-run passes** (`CEMU_SMASH4_RB_SKIP_DRAW_WAIT=1` skips it as 0024
  did). P26 hung with it skipped: the logic thread waited on NU::CommandManager's handshake while the manager ran on in its
  command-list walk (`0x037313C0`, lr `0x03731420`) with its stack apparently past its end (sp `0x115C6D58`, under its thread object,
  whose name was overwritten): the draw side had gone on building into what the manager was still walking. The scene render's
  draws stay skipped in re-run passes (0023).
- Kept from 0024: the heap repair after a restore and the clean stops (sound settled at a stop).

Checked here: 0001 - 0025 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 235 of 235 sites in the vanilla
executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0025: a GPU-written range tied to its block, kept out
while the block stays, put back when the block changes or the range overruns it; the draw wait off by default) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46725509372 (commit f3d24ef; every step passed).

## Bad display lists, display waiters, all waits (0026)

Phase 2, run 19 (`docs/rollback-netplay.md`, "Phase 2 results: run 19"): P28 (every frame, 4K) and P27 (every 4th frame, 4K) played
the whole match with no G mismatch; P27 at 1080p died with no crash report right after a restore, 10 s after a "Detected error in
GPU command buffer" at `0x135D19E0`; the logic thread's 12.8 ms wait a rollback on the scene render was the same at 1080p as at 4K.

- **Bad display lists aren't sent to the GPU.** During a session, `GX2CallDisplayList` and `GX2DirectCallDisplayList` (GX2_Command.cpp)
  ask the probe right after reporting the call (0019's check): a list whose first word isn't a PM4 type-3 or filler header isn't
  sent (counted; 0019 logs the first 16 with the caller). What followed such a word in run 19 (NU's display-list block
  `0x135D0EE0`) went to the GPU as commands; the process died 10 s later with no exception the handlers saw (a GPU fault ending the
  process is the likeliest). `CEMU_SMASH4_RB_DL_SKIP_BAD=0`: sent as before.
- **The display waiters are released at a rollback's start.** Re-run passes skip `GX2WaitForVsync` / `GX2WaitForFlip` (0018), but a
  thread that entered one in the live pass before the batch began went on waiting for the next display frame, and the scene
  render's done event (the draw side's wait, 0x10491328) with it: 12.8 ms a rollback whatever the resolution. Right after each
  restore `GX2RollbackWakeDisplayWaiters` (GX2_Event.cpp) wakes the vsync and flip queues (counted; not with
  `CEMU_SMASH4_RB_SKIP_PRESENT=0`).
- **Every thread's waits during rollbacks.** Besides the logic thread's (0022), each other thread's waits that end between a restore
  and its check are summed by thread, wait object and lr (a thread already waiting at the restore counted from then); the longest
  eight are logged with each session line ("0026: the other threads' waits").
- **A breadcrumb at each re-run step**: a `KH s F` line, flushed, in the checksum log when a re-run pass reaches its scene step;
  `rollback_report.py` names the steps an unfinished rollback reached (none: it died in the first re-run pass's draw side).

Checked here: 0001 - 0026 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `GX2_Command.cpp` and `GX2_Event.cpp` (`-Wall -Wextra`, no new warning); `check_gameplay_sites.py`:
235 of 235 sites; `cemu/tests/rollback_store_test.cpp` (0026: a bad list's call not made, asked once, sent with the switch off; another
thread's wait from the rollback's start; the display waiters released by the rollbacks) passes, also with AddressSanitizer and
UBSan; `rollback_report_test.py` (KH lines). **Built** with MSVC on Actions: run 46732423405 (commit 69d4fb2; every step passed;
no warning in `Smash4Probe.cpp`, `GX2_Command.cpp` or `GX2_Event.cpp`). Not run yet: run 20 (`docs/rollback-phase2.md`, P29 / P30).

## Untracked sound handles (0027)

Phase 2, run 20 (`docs/rollback-netplay.md`, "Phase 2 results: run 20"): with 0026 a rollback took 7.3 ms (P29) / 6.8 ms (P30);
P29 played the whole match; in P30 (every frame) the audio stopped early for good and the game hung after the results.

- **The hang is the sound thread.** The watchdog found nus::DeviceUpdateThread running, not waiting, in its voice-list walk
  (`0x0367591C` - `0x036759EC`: 17 lists from `[0x10573784 + 4i]`, each voice updated, a finished one unlinked (`0x03674538`) and given
  back to its pool (`0x036741A4`); lr `0x036759A0`): a list that never ends. The audio thread outranks the logic thread, which was
  sleeping (`OSSleepTicks`, lr `0x033FCC04`) and never got the CPU back.
- **Why** (the likeliest): 0017 holds every release and records every attach the logic thread makes on a sound handle, and a restore
  drops the held releases and undoes the attaches after its save point, since the restored handles hold, or don't hold, those
  references again. That is only true for a handle the restore puts back. The sound system's own handles, in its .data that the
  sound thread writes too, are left out of the snapshot: for them a reference was counted twice or not at all, and with a restore
  every frame the sound thread was soon freeing a voice still in a list.
- **Now** a release or attach on a handle outside the regions or overlapping a left-out range runs the game's own code and isn't
  recorded (counted on the session line), and a held or undone decrement never takes a refcount below 0 or touches a word that
  isn't one (`0` or `>= 0x10000`: refused, counted).

Checked here: 0001 - 0027 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 239 of 239 sites (0027's: the sound
thread's voice-list walk) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0027: a handle
outside the regions or in a left-out range untracked, its release the game's own; a refcount at 0 not decremented) passes, also
with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46738338533 (commit bda6afd; every step passed; no
warning in `Smash4Probe.cpp`). Not run yet: run 21 (`docs/rollback-phase2.md`, P31 / P32).

## Live pacing, effects killed before a restore (0028)

Phase 2, run 21 (`docs/rollback-netplay.md`, "Phase 2 results: run 21"): the sound and the way back to the menus held in both
tests, but once rollbacks ran the game played too fast (live passes every 8.3 ms in P31, 2.5 ms in P32), and dust, wind and
shield-hit effects still stayed on screen for good.

- **Live passes stay at the emulated 60 Hz.** 0026 releases the threads already waiting for a vsync or a flip when a restore
  happens, so the re-run passes don't wait for the display. That wait belonged to the live frame, and nothing made up for it: on
  the user's 160 Hz display the host's present didn't pace the game either. Now Cemu counts the emulated vsyncs
  (`GX2RollbackVsyncCount`, GX2_Event.cpp); a restore that released a waiter notes the count, and the batch's end (`RbFinish`) waits,
  host-side and at most 50 ms, until the next emulated vsync has come. The re-run passes run inside the display wait the live frame
  had anyway, and the next live pass starts on its slot. Counted, with the average wait. `CEMU_SMASH4_RB_KEEP_PACE=0`: no wait.
  The session line also gives live game frames and presents per wall second since the line before: 60 on any display.
- **Effects a restore takes back are killed first.** The effect manager (`[0x10353CA4]`) and the effect heap go back with the
  snapshot, but what draws an effect doesn't all: the effect library's system (`[0x10429074]`, its emitter lists, what it registers
  on the draw side). An effect the first run made after the save point was forgotten by the restored manager and kept being drawn,
  for the rest of the session and into the menus. Right before a restore, each effect the frames being taken back made (0010's
  records of their requests' handles) that the manager still holds is killed at once, as the game kills one: its slot (the
  manager's kill at `0x032F0268` gives the count (100), the stride (0x1C0) and the offset (0x1540; the modpack's 0x4040), read from
  its code) is passed to `0x0334F308(slot, 1, 0, 0)`, which calls the library's immediate emitter-set kill (`0x04A55714`; the
  manager's own kill passes 0: a fade). The library lets go of it; the restore then puts the manager back as before the effect,
  and the re-run makes it again. Counted. `CEMU_SMASH4_RB_FX_KILL_FIRST=0`: not killed. Where the library's system lives is logged
  once a session.

Checked here: 0001 - 0028 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` and `GX2_Event.cpp` (`-Wall -Wextra`, no new warning); `check_gameplay_sites.py`: 245 of 245 sites
(0028's: the manager's kill and the immediate kill) in the vanilla executable and `exe_v46z_gkb21_cem16`;
`cemu/tests/rollback_store_test.cpp` (0028: a batch waiting for the next vsync only when owed; presents counted; the per-second
text) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46745575377 (commit 910ab33; every step
passed; no warning in `Smash4Probe.cpp` or `GX2_Event.cpp`). Not run yet: run 22 (`docs/rollback-phase2.md`, P33 / P34).

## Kills undone in the snapshot (0029)

Phase 2, run 22 (`docs/rollback-netplay.md`, "Phase 2 results: run 22"): P33 crashed at frame 369, 1 ms after a restore, in the
draw side of the first re-run pass: the walk of the list at `0x10573F08` (`0x03306830`, called at `0x033026F4`) called `0x03352E70`
(lr `0x033068C4`) on a node's object that read 2.

- **Why**: 0028 kills the effects being taken back right before the restore, but after the save at the same step's return. The
  restore puts back the pages the frames since its save point wrote (their deltas); the pages the kills wrote after the last save are
  in no delta, so the restore left them as the kills had made them: here a node the kill path added, in a page the restore didn't
  touch, under a list head the restore did put back.
- **Now**, when any effect was killed, every region page written since that save (the write watch, or a compare with the mirror) is
  put back to the mirror, the state at that save, before the restore runs (left-out bytes keep the kills' writes, as everything
  outside the snapshot does: that is what the kills are for). Counted on the session line.
- The logic thread's longer rollback time in run 22 (11.6 ms against 4.4) is 0028's wait for the display slot at the batch's end,
  counted in its slice: by design.
- For a bisect if this misses: `CEMU_SMASH4_RB_FX_KILL_FIRST=0` (no kills) and `CEMU_SMASH4_RB_KEEP_PACE=0` (no display wait), each
  in a bat of run 23.

Checked here: 0001 - 0029 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 247 of 247 sites (0029's: the draw
side's list walk) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0029: writes after a
save put back, a left-out byte's kept) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46749490462
(commit 7ea097e; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 23 (`docs/rollback-phase2.md`, P35 - P38).

## Presents follow the kicking pass (0030)

Phase 2, run 23 (`docs/rollback-netplay.md`, "Phase 2 results: run 23"): P35 (every 4th frame) and P36 (every frame) played the whole
match with no G mismatch, but P36 presented 0.46 frames a wall second with 55 live frames: the user could rarely see anything.

- **Why**: the main loop kicks the scene render thread (`0x03302E88`: `OSSignalEvent(+0x263C)`, called at `0x033FA7BC`) before each
  scene step, and the render thread draws and presents that frame while the logic thread goes on. With a rollback every frame, the
  live frame's render ran while the step after it returned and its batch re-ran frames, and 0018's present skip and 0023's draw
  skip, deciding by the current "re-running" state, threw the live frame away too.
- **Now** the kick is hooked (`addi r3, r3, 0x263C` displaced) and notes whether the pass that made it is a re-run. The render
  thread's draw skip (0023), and every present and vsync / flip wait made off the logic thread (0018), follow that note; on the logic
  thread they follow the current state as before. Each live frame's render is drawn and presented once, whatever the rollback rate.
- **ES lines** (the effect library): with each session line, the checksum log gets the library's system object (`[0x10429074]`, 0xC28
  bytes, in hex) and the number of live slots in the effect manager, to see what the library still holds while effects stay on
  screen (run 23: dash dust, shield hit, up-special wind, with 0028's kills firing).

Checked here: 0001 - 0030 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 249 of 249 sites (0030's: the kick and
its call) in the vanilla executable and `exe_v46z_gkb21_cem16`; `cemu/tests/rollback_store_test.cpp` (0030: a live kick's render drawn
and presented while a batch runs, a re-run kick's skipped) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions:
run 46755588354 (commit 89b23d1; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 24 (`docs/rollback-phase2.md`).

## Handles by their words, waits by the state (0031)

Phase 2, run 24 (`docs/rollback-netplay.md`, "Phase 2 results: run 24"): P39 (every 4th frame) stayed in sync, but the audio died at
40 s, the game froze after the time-out, and each rollback took 33.6 ms (24 with no guest thread).

- **Sound starts found their voices again.** The session lines, P35's under 0029 too, said "sound starts 600 (in re-runs: given the
  first run's voice 0, made again 298)": since 0027 a handle went untracked when any of its 0x10 bytes overlapped a left-out range,
  and the flag byte at `+0xC`, which the sound thread writes too, is left out on most fighters' handles (3,600 - 4,500 untracked
  releases per 600 frames). Their attaches weren't recorded, so no re-run start was given its first run's voice, and the voices made
  again ran the pool out (P39 at 40 s; the freeze after the time-out most likely waited on that sound). Now a handle is tracked when
  its object and generation words (`+0`, `+4`) are restored; the sound system's own handles, whose object word is left out, stay
  untracked (0027).
- **The vsync / flip waits follow the current state again.** 0030 made them follow the pass that kicked the render, with the present:
  the live frame's render, which 0030 rightly no longer skips, then waited for the display inside each batch (12.5 ms on the scene
  render's done event, 14 ms on NU's command manager handshake, in the logic thread's wait log) before the batch's first re-run
  pass could go on. Now only the present follows the kicking pass: the live frame is drawn and presented, and during a batch nobody
  waits for the display (0028's wait at the batch's end paces the next live frame).

Checked here: 0001 - 0031 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 249 of 249 sites;
`cemu/tests/rollback_store_test.cpp` (0031: a handle with its flag byte left out tracked, with its object word left out not; a
re-run start given its first run's voice and none made again; a live kick's render presented but its vsync wait skipped during a
batch; a re-run kick's render skipped) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46759929608
(commit 6856939; every step passed; no warning in `Smash4Probe.cpp`). Not run yet: run 25 (`docs/rollback-phase2.md`, P42 / P43).

## The live render first, no rollback past loading (0032)

Phase 2, run 25 (`docs/rollback-netplay.md`, "Phase 2 results: run 25"): P42 (every 4th frame) stayed in sync (no Q), but the sound
effects died within seconds and all audio by 37 s, the play was choppy (45.65 live frames a wall second, presents 56.99), and the
game froze right after the match's end.

- **The live frame's render runs before the restore, on the live state.** 0030 stopped skipping the live frame's scene render when
  a batch begins (the kick's pass decides), so it ran during the batch: on the state the restore had just rewound and the re-runs
  were changing. Runs 24 and 25 (0030, 0031) lost their sound within seconds; run 23 (0029, which dropped that render) didn't
  (the session counters of sound handles and starts are the same in all three). Now, after 0028's kills (and 0029's undo of their
  snapshot writes), the logic thread lets the render thread run (`OSSleepTicks`, 0.25 ms at a time, at most 50 ms) until it waits on
  its start event again (the kick's object `+ 0x263C`, its queue `+ 0xC`): the live frame is drawn and presented, its display wait
  included, before anything is rewound; 0026's release of display waiters and 0028's wait at the batch's end then have nothing to do.
  Counted, with the average wait. `CEMU_SMASH4_RB_WAIT_RENDER=0`: not.
- **No rollback back past the game's loading.** The match ended at 3820, and the last rollback (back to 3818 at 3820) re-ran the
  frames that started the results screen's loads while the game's loading threads (ResourceSystem:Reading / Dividing / CheckModified
  / Compaction, GsbResourceManager) worked on them. Afterwards they waited on objects whose pages that restore had put back, and the
  logic thread polled for the loads for good (`OSSleepTicks`, lr `0x033FCC04`). Now each slice those threads run is counted
  (`OnThreadLoad`) and a save point notes the count; a rollback back to a save point before one of their slices is skipped (counted on
  the session line). `CEMU_SMASH4_RB_SKIP_LOADING=0`: not.
- **Untracked sound handles logged.** 0031 tracks a handle by its object and generation words, yet run 25 still had 4,457 untracked
  releases per 600 frames and no re-run start given its first run's voice: the first 12 untracked handles are now logged with their
  address, where they lie and the left-out range that covers them, to fix that next.
- The byte check's differences in run 25 (750 - 890 bytes from `0x1044694C` / `0x1057B6EA`) are the sound system's globals: the
  re-runs make their sounds again (none reused), so its voice bookkeeping differs; the gameplay checksum (G) matched throughout.

Checked here: 0001 - 0032 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 249 of 249 sites;
`cemu/tests/rollback_store_test.cpp` (0032: a loading thread's slices counted, another thread's not) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46861941044 (commit 10a9183; every step passed; no
warning in `Smash4Probe.cpp`). Not run yet: run 26 (`docs/rollback-phase2.md`, P44 / P45).

## File commands stop a rollback, a cheaper attribution (0033)

Phase 2, run 26 (`docs/rollback-netplay.md`, "Phase 2 results: run 26"): P44 (every 4th frame) and P45 (every frame) ran no rollback
at all: from frame 239 on, 0032's rule skipped every one (896 and 3582), because some of the loading threads run a slice every frame
or two during the battle too. As a run without rollbacks it ran at full speed with the sound and the effects right, through the
results and back to the menus, but the frames dropped every 10 s.

- **A file command stops a rollback, not a slice.** What now counts as loading work is a file command (coreinit's FS: an open, a read
  or a write) issued since the rollback's target frame by any guest thread but the sound's streaming ones (`nusc*`, `nus::*`), which
  read all the time. If the rule skips 30 rollbacks in a row it stops for the session and says so, with the threads that tripped it
  (`CEMU_SMASH4_RB_SKIP_LOADING_MAX`). `CEMU_SMASH4_RB_SKIP_LOADING=slices`: 0032's rule; `0`: none.
- **The loading threads are logged.** Every 600 frames a line gives, for each loading thread (ResourceSystem:*, GsbResourceManager,
  SaveStorage) and each thread that issued a file command, its slices, its file commands and where its slices resumed (the call it
  waited in), so the threads that run in the battle and what they do then show in the next run.
- **The attribution is cheaper.** The drop every 10 s was the write attribution's repeat (frames 230, 830, 1430, ...: the 60-frame
  windows with a 230 - 280 ms frame): it read the write watch of MEM2, MEM1 and the foreground bucket at every guest thread switch,
  about 1,200 in its 3 frames at 0.55 ms each, 640 - 720 ms (the battle ran 56.2 - 56.7 frames a wall second over each 600 frames,
  60.1 after it; the 600-frame report lines cost nothing visible). The decisions it makes depend only on the writer's class (the
  logic thread, a parked render thread, any other thread), so the write watch is now read only where the class changes, a gap
  between two slices going with the slices around it; and the repeats (which still find a few new ranges: 19, 12, 5, 5, 2 in P44)
  watch only the snapshot's regions. Its line says how many reads it made. `CEMU_SMASH4_RB_ATTRIB_DEFER=0` /
  `CEMU_SMASH4_RB_ATTRIB_REPEAT=full`: as before.
- **Untracked sound handles**: run 26's 12 lines were the same two handles every frame (`0x0E206E98`, released from lr
  `0x033EF380`, 3 a frame; `0x0E2070B8`, lr `0x033EFCD8`, 1 a frame), outside the snapshot's regions; now each address and caller is
  logged once, and one on the logic thread's stack is named so.
- 0032's restore after the live frame's render stays: no rollback ran in run 26 to judge it. Runs 21 and 23 (0027, 0029) got back to
  the menus with rollbacks, runs 24 and 25 (0030, 0031) froze at 3948: the freeze goes with 0030's live render during the batch, as
  the sound did, so 0032's render wait should fix both; the file-command rule stays as a guard.

Checked here: 0001 - 0033 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` and `coreinit_FS.cpp` (`-Wall -Wextra`, no warning in `Smash4Probe.cpp`); `check_gameplay_sites.py`:
249 of 249 sites; `cemu/tests/rollback_store_test.cpp` (0033: a file command counts, a sound stream's doesn't, slices don't; the
attribution's reads where the class changes) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46868559093 (commit 4c3857d; every step passed; no
warning in `Smash4Probe.cpp` or `coreinit_FS.cpp`). Not run yet: run 27 (`docs/rollback-phase2.md`, P46 / P47).

## The render wait fixed, sound on stack handles (0034)

Phase 2, run 27 (`docs/rollback-netplay.md`, "Phase 2 results: run 27"): the rollbacks ran again (P46 891, P47 3557, no Q), the
sound lasted the whole match, both got back to the menus and the drop every 10 s was gone. But P46 played at about half speed and
P47 at a third, every sound was repeated, and the effects still stayed (more of them with more rollbacks), shield effects popped in
and out, and some effects flashed red, green or blue as they started.

- **The render wait looked at the wrong word.** Every restore took 52.4 ms (P46; 51.8 P47; 2.0 ms in run 25), of a rollback's
  57.8 ms wall 51.6 ms with no guest thread running, and the session line said "restores that waited for the live frame's render 149
  (50.156 ms avg)": 0032 looked for the render thread waiting on its start event's queue at the event + 0xC, which is the event's
  state word; an OSEvent's thread queue is at + 0x10. The render thread was back there within a millisecond or two (no guest thread
  ran for the rest), but the wait never saw it and ran its full 50 ms each time: about 12.5 ms a frame at every 4th frame, 50 at
  every frame. Now it looks at + 0x10, gives up after 20 ms (`CEMU_SMASH4_RB_WAIT_RENDER_MS`), and counts the waits that ran out
  (the first ones logged with the render thread's state and wait queue).
- **Sound starts on stack handles keep their first run's voice.** 0033's log put the untracked sound handles on the logic thread's
  stack (`0x0E107340`-`0x0E207340`; handles `0x0E206C10`-`0x0E2070B8`, released from lr `0x033EF380`, `0x033EFCD8`, `0x033EB730`,
  `0x033EB8E0`, `0x0367348C`, `0x0367233C`, `0x033EC2C0`, `0x033EFDBC`, ...): the game starts a sound through a temporary handle and
  lets it go at once; the voice plays on, holding its own reference. 0027 recorded a start's voice only on a handle the restore puts
  back, so none was known and every re-run start made its sound again (P46: 298 per 600 frames, P47: 1,190, given the first run's
  voice 0). Now a start's own attach records its voice on any handle, and a re-run start on a handle the snapshot doesn't hold that
  matches the first run's start gets that voice back while it still plays: the maker isn't called, the game's attach takes one
  reference and the handle's (untracked) release gives it back. A voice that has ended is made again, as before. Counted on the
  session line, with the re-run starts that differ from the first run's or have none to match (the first ones logged).
- **Effects: not fixed.** Every effect a restore takes back is killed first (0028) and asked for again, the same, by the re-run (per
  600 frames P46: 39 killed, 39 asked for again; P47: 116 / 116, 308 / 308): an effect started in the 2 frames a rollback re-runs is
  killed and started again, which fits the shield effects popping and an effect showing its first frame's colours again. The ones
  that stay are still drawn by something outside the snapshot. Run 28's P50 runs P48 without the kills to separate the two.

Checked here: 0001 - 0034 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 249 of 249 sites;
`cemu/tests/rollback_store_test.cpp` (0034: the render wait ends at once on the event's thread queue and runs out on 0032's address;
a start on a stack handle gets its first run's voice back, makes an ended one again, counts one that differs) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46874222302 (commit afa0c96; every step passed; no
warning in `Smash4Probe.cpp`). Not run yet: run 28 (`docs/rollback-phase2.md`, P48 / P49 / P50).

## The render wait at the present, repeated voices muted (0035)

Phase 2, run 28 (`docs/rollback-netplay.md`, "Phase 2 results: run 28"): P48 (every 4th frame), P49 (every frame) and P50 (P48
without 0028's effect kills) stayed in sync and got back to the menus. But they ran below full speed for most of the match, every
sound was repeated, and the effects still stayed, the same with and without the kills.

- **The render wait ends at the render's present.** No wait ran out any more, but a restore took 15.5 ms (P48), 13.1 - 13.5 ms of it
  the wait, and of a rollback's 20.5 ms wall 14.9 ms had no guest thread running, the render thread 0.4 ms: the render was quick and
  then waited for the display (its vsync or flip wait) before it got back to its start event. A restore must not overlap the
  render's reading of the game, which ends with its present. Now the render loop's return from its start event (`0x033021BC` the
  first time, `0x033021E0` after: `lbz r0, 0x2660(r31)`) counts its iterations, the kick notes which one it starts, and the wait ends
  once the render side has presented (`GX2SwapScanBuffers` off the logic thread) in that iteration and the render thread waits for a
  vsync or a flip; else, as before, at its start event. `CEMU_SMASH4_RB_WAIT_RENDER=done`: the start event only. Every 600 frames a
  line says how the waits ended and what the render thread was doing while the wait polled (running, its vsync or flip wait, its
  start event, elsewhere with where), and which thread presents.
- **AX voices a re-run starts again are muted.** 0034's path for starts on stack handles never ran ("given the first run's voice 0",
  made again 298 per 600 frames): the start paths the probe hooks see one start a frame (600 per 600 frames, in the menus too), the
  same each frame, while the fighters' sounds take another way. Whatever the way, a sound is heard through an AX voice the game
  starts with `AXSetVoiceState(1)`. Now a voice that starts after a restore with the samples (address, start offset, format) of
  one started before that restore, within 150 ms, is taken as the re-run's repeat of it, once per earlier voice and restore: it
  plays on for the game as usual (it ends, is freed and reused as always) but the mixer leaves it out. Counted every 600 frames
  with the threads that start voices; the first starts after the first rollback are logged with their thread and caller.
  `CEMU_SMASH4_RB_AX_DEDUP=0`: only counted; `CEMU_SMASH4_RB_AX_WINDOW_MS`: the window.
- **Effects: what draws them is followed.** The effects that stay are the same with 0028's kills (P48) and without (P50). The
  effect library's system (`0x12C811C0`) read the same at every 600th frame in P48 (891 rollbacks) and P49 (3557), so the
  rollbacks leave no extra effect in it; after the match it is replaced (`0x12B158C0`), while run 18 saw the effects stay into the
  menus: what keeps drawing them is outside the snapshot (the rendering area, NU's lists), not the effect library's own state. A
  candidate is a display list a re-run pass's draw side builds that the render side then calls for good: display lists are now
  followed (begun when, in a re-run pass or not; called when), and every 600 frames a line gives those called, those still called
  300 frames or more after they were built (and of them built in a re-run, with their addresses), and the calls of lists never
  begun in the session.
- P48's dump is small (5,710 bytes) because its first gameplay mismatch with the reference came at 4503, after the battle world had
  stopped (4491) and the fighters were gone: the dump holds only the managers. P49 and P50 had the victory screen's known one-frame
  re-make offset at 3950 (with the fighters: 4.7 MB); P48's re-make fell on the reference's frame.

Checked here: 0001 - 0035 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `GX2_Event.cpp`, `ax_voice.cpp` and `ax_mix.cpp` (`-Wall -Wextra`, no warning in the changed
code); `check_gameplay_sites.py`: 253 of 253 sites (the render loop's start-event return added); `cemu/tests/rollback_store_test.cpp`
(0035: the wait ends at the present only in the kicked iteration and in a display wait; repeated voices muted once per restore,
within the window; display lists followed and forgotten) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46883920421 (commit bad86a5; every step passed; no
warning in the changed files). Not run yet: run 29 (`docs/rollback-phase2.md`, P51 / P52).

## Measure first: the calls, the sound commands, the render chain (0036)

Phase 2, run 29 (`docs/rollback-netplay.md`, "Phase 2 results: run 29"): P51 (every 4th frame) and P52 (every frame) stayed in sync
and got back to the menus, but 0035's two mechanisms never fired, and 0034's stack-handle path hadn't either. So 0036 changes no
behaviour by default: it measures what the next fix has to be built on, and every new hook or count has a line in the first 600
frames that shows it ran (or says it didn't).

- **What run 29 showed.** "AX voices (0035): started 0" on every line, menus included: the game never starts a voice through
  `AXSetVoiceState`, so its sound engine reaches AX some other way. The render wait never ended at a present ("after its present 0"):
  the render thread doesn't present (presents "by others" 781 - 898 per 600 frames), and while the wait polled, the render thread
  was blocked at lr `0x04AE1C18` (4,650 - 7,839 polls per 600 frames), in NU's semaphore wait `0x04AE1BEC`, which only a bounded
  queue calls (its put `0x0373C204` when full, its get `0x0373C514` when empty). Display lists don't keep the effects: of the 66 - 84
  lists called per 600 frames none was built 300 frames or more before (none in a re-run); the 60 lists never begun in the session
  were built before it (while the battle loaded, presumably) and are called about 10 times a frame throughout.
- **An HLE call census.** Cemu's HLE dispatcher (`PPCInterpreter_getHLECall`, interpreter and recompiler alike) counts every call by
  function while a session runs. Every 600 frames a line gives the sound libraries' calls (`snd_core.`, `sndcore2.`, `snd_user.`),
  GX2's draws and the 12 busiest other calls: how the sound engine feeds AX, and whether the draws grow with the effects that stay
  (against P54, the same match without rollbacks).
- **The sound engine's commands.** The engine's command allocator `0x03674C00` (95 callers in the engine; every start, stop and
  parameter change of a sound allocates a command there) is hooked and counted: on the logic thread live and in re-run passes, on
  other threads by name, with its busiest callers. `CEMU_SMASH4_RB_SND_DROP=1` (a test, P55) makes it fail in re-run passes (its
  callers' "no command space" path, `0x03677B34`: 0 back is the error), so a re-run frame sends the sound engine nothing: no
  repeated sound if the re-run's commands are what repeats them; the gameplay checksum says whether the game's kept sound handles
  then differ.
- **The render chain.** The render wait's polls take the blocked render thread's call chain (its stack's back chain from the saved
  `r1`) once a wait, and the presents are counted by thread name: which queue the render thread waits on, from where in its frame,
  and which thread presents (NU's command manager?), so the wait can end where the render stops reading the game.
- **Effects, what's left.** The effect library's state, display lists and 0028's kills are ruled out. Left: (1) NU's draw lists in
  the rendering area (left out of the snapshot), which the logic thread writes in its step every frame (`0x36602000`-`0x3660C000`)
  and which could hold an effect's draw entry past its rollback; (2) the effect library's GPU-side buffers in the rendering area
  (the step writes an alternating `0x7C000`-byte buffer at `0x36E4B000` / `0x37E4B000`), drawn with what another effect wrote
  (the colours); (3) ranges left out inside the snapshot (none of the attribution's in the effect heap besides the GPU's writes).
  The census decides between (1) and (2): if the GX2 draws grow with the rollbacks and stay after the match, something issues extra
  draws (1); if they match P54's, the stuck images are stale GPU-side data (2).

Checked here: 0001 - 0036 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `PPCInterpreterHLE.cpp`, `BackendX64.cpp` and `PPCInterpreterImpl.cpp` (`-Wall -Wextra`, no
warning in the changed code); `check_gameplay_sites.py`: 256 of 256 sites (the allocator, its error path, the render thread's
wait); `cemu/tests/rollback_store_test.cpp` (0036: the allocator's hook counted and its displaced `mflr` run; the census line)
passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46890941420 (commit 34431bf; every step passed; no
warning in the changed files). Not run yet: run 30 (`docs/rollback-phase2.md`, P53 / P54 / P55).

## 0036's measurements made safe, crashes reported (0037)

Run 30's P53 (`docs/rollback-netplay.md`, "Phase 2 results: run 30") died during frame 853, 21 frames after the attribution's repeat
(830 - 832) and one frame after a rollback (852 back to 850) that completed. P54, the same build and match without rollbacks, ran the
whole tape (to 8091) at 60 frames a wall second with every 0036 count in place, so the crash needs rollbacks: what of 0036 acts only
around them is the render chain's walk (in the wait before a restore) and the allocator hook in re-run passes. There was no CRASH REPORT line (0012's vectored handler
reports access violations, C++ throws and stack overflows once rollbacks have run) and nothing in Cemu's log: the process ended
without an exception a handler saw (a fast fail, such as a heap corruption check or a stack buffer overrun), or with a stack
overflow whose report needed more stack than was left. The logs point at no line, so the cause isn't known; 0036's additions that run
every frame were reviewed, and what in them could misbehave is made safe:

- **The render chain's walk** read the blocked render thread's back chain anywhere in MEM2; now only inside that thread's own stack
  (`stackEnd` .. `stackBase`), each word checked before it's read, and the walk stops at the first link that leaves it.
- **The presents' threads and the sound command allocator's threads and callers** were counted in maps keyed by thread names built in
  the hooks themselves (the present on NU's command manager thread, the allocator on whatever thread): now in fixed tables of thread
  addresses and counts (8 threads and 32 callers, the rest as "others"), nothing allocated in the hooks; names are looked up when the
  line is logged.
- **The HLE census's names** were a static array of strings filled at registration, which can happen before that array is built
  (the order of static initialisation across files isn't fixed): now a function-local table built on first use, written and read
  under the HLE table's lock.

And the crash reports, so the next one says where:
- **Fatal exceptions from a helper thread**: a stack overflow, a breakpoint (a failed `cemu_assert`), an illegal or privileged
  instruction, heap corruption or a stack buffer overrun is handed (in the vectored handler, now first in the chain) to a helper
  thread made at the start, with its own stack, which writes the CRASH REPORT line and a minidump (`smash4_crash_*.dmp`) while the
  faulting thread waits (up to 15 s).
- `std::terminate` and pure virtual calls are reported.
- **Windows Error Reporting's local dumps**: where Windows has `WerRegisterAppLocalDump` (Windows 10 1709 on), Cemu asks it to keep a
  dump of a crash no handler sees in `%LOCALAPPDATA%\CemuSmash4Dumps` (the line at the start says whether it could).
- Each report names where the probe last was (a save, a rollback's start, the render wait, the render chain's walk, a restore, a
  batch's end, the 600-frame lines, the attribution).

P53's first 600-frame lines (the measurements did run, and each showed it):
- **Sound**: the HLE census saw no call into Cemu's sound libraries at all during the session (`snd_core.` / `sndcore2.`), so the
  game's sound engine doesn't drive AX voices call by call: it mixes its sounds itself and hands Cemu the result through callbacks
  set up before the battle. A repeated sound has to be stopped inside the engine. Its command allocator `0x03674C00` was called 196
  times live and 60 times in re-run passes in the first 600 frames, all on the logic thread, from `0x036918DC` (158), `0x03677FEC`
  (79) and `0x03687BEC` (19).
- **The render chain**: NU's command manager presents (781 per 600 frames); the render thread, while the wait polled, was blocked at
  the start of its frame: `0x04AE1C18` (the semaphore wait) on `0x366015BC`, called from `0x0371F540` (a virtual call, slot `+0x144`,
  that takes a command buffer), from the render function `0x03333A88` (slot `+0x1AC` of its renderer, 0x40 bytes in), from the render
  loop `0x033021D0`. It waits for NU's command manager to free a command buffer, which follows the display; it hasn't drawn yet, so a
  restore can't start before that wait is over.
- **GX2 draws**: 64,151 `GX2DrawEx` and 5,022 `GX2DrawIndexedEx` in the first 600 frames, against P54's (no rollback) 62,931 and
  3,513; P54's battle drew 62,900 - 77,900 / 2,900 - 6,200 per 600 frames. P53's counts include the re-run passes' draw sides, so they
  don't compare: now **GX2's draws are counted by thread and pass** (`GX2DrawEx`, `GX2DrawIndexedEx`, `...Ex2`, `...ImmediateEx` call
  the probe): the logic thread's in live passes and in re-run passes, the render thread's and the others'. The live picture's draws
  then compare with P54's: draws that grow with the rollbacks and stay mean something outside the snapshot issues the effects that
  stay.

Checked here: 0001 - 0037 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `PPCInterpreterHLE.cpp` and `GX2_Draw.cpp` (`-Wall -Wextra`, no warning in the changed code; the
Windows crash code is checked by the MSVC build); `check_gameplay_sites.py`: 256 of 256 sites; `cemu/tests/rollback_store_test.cpp`
(0037: the fixed per-thread and caller tables, the render chain's walk stopping where its back chain leaves the stack, the draws by
thread) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46897749533 (commit 71e520b; every step passed; no
warning in the changed files). Not run yet: run 31 (`docs/rollback-phase2.md`, P56 / P57).

## Re-run sound commands and GPU draws dropped (0038)

Phase 2, run 31 (`docs/rollback-netplay.md`, "Phase 2 results: run 31"): P56 (every 4th frame, with 0037's counts) and P57 (the same
with every re-run sound command failed, `CEMU_SMASH4_RB_SND_DROP=1`) both ran the whole match in sync (891 rollbacks each, no Q, no
crash: P53's crash didn't come back). P57's sound played once each, nothing cut short or stuck.

- **The re-run passes' sound commands are what repeated the sounds; failing them is the default now, matched.** Each live pass's
  calls of the sound engine's command allocator `0x03674C00` are recorded (frame and side of the step, caller, size and second
  argument). In a re-run pass the k-th allocation fails (the engine's "no command space" path) while it matches the k-th recorded
  one. From the first that doesn't, the rest of that frame side's commands go through, and the re-run's list replaces the recorded
  one, so a later rollback over the same frame compares with the corrected timeline. In sync mode every re-run matches, so all fail,
  as in P57. With a misprediction, the corrected timeline's new sounds (a hit that only happens with the right input) are made: the
  re-run matches the predicted run until the inputs make the game ask for something else, and from there on its commands go
  through. What the rule can't do: a sound the predicted run started that the corrected timeline doesn't have still plays (it was
  already heard), and a looping sound started in the re-run frames keeps its first run's voice, which the game no longer holds (its
  re-run handle got the error), so it could keep playing; P57 had none. Counted (failed as repeats, let through as different).
  `CEMU_SMASH4_RB_SND_DROP=0`: none fail; `=all`: every re-run command fails (P57's test).
- **The re-run passes' own GPU draws are skipped.** Against P54 (no rollback), the HLE census's draws of P56 and P57 are higher,
  window by window, by exactly the logic thread's draws in re-run passes (600: 2,729 more and 2,623 re-run draws; 1200: 3,936 /
  3,930; 1800: 3,674 / 3,676; 2400: 3,959 / 3,952; 3000: 6,897 / 6,890; 3600: 4,825 / 4,851). NU's command manager (126,692 -
  229,821 draws per 600 frames, about 95 % of all) and the live passes draw the same as without rollbacks, and after the match the
  counts equal P54's. So the effects that stay aren't extra draws of the picture: they're in what the existing draws draw. The
  logic thread's own draws (its draw side's, about 10 - 23 a frame, outside NU's command buffers: the effect library's GPU work,
  such as its stream-out particle updates) go to the GPU in re-run passes too, and what they write (GPU-side particle buffers in the
  rendering area, the stream-out offsets the GPU stores into the effect heap's blocks, which the snapshot leaves out) isn't
  rewound: each rollback ran that GPU work twice more over the same frames. Now a re-run pass's draw on the logic thread that isn't
  going into a display list is skipped (`GX2DrawEx`, `GX2DrawIndexedEx`, `...Ex2`, `...ImmediateEx`, and `GX2RDrawIndexed` through
  them). The GPU-side state then stays where the first run left it, which in sync mode is the corrected timeline's; with a
  misprediction the GPU-side particles keep the predicted run's work (a visual difference only). Counted on the draws line
  (skipped, into display lists); `CEMU_SMASH4_RB_RERUN_DRAWS=1`: drawn as before. Whether this is what keeps the effects (and
  flashes their colours) is what run 32 shows.
- **Speed: a different rollback point (proposed, not built).** The ~13 ms each restore waits is the live render waiting, at the start
  of its frame, for NU's command manager to free a command buffer (run 30). In every pass the logic thread waits for that render
  anyway, in its draw side (`0x033026EC`, OSWaitEvent on the render's done event, at the next pass's start). A rollback started
  right after that wait returns (`0x033026F0`, called from the main loop at `0x033FA75C`) has nothing left to wait for. Costs and
  risks: the snapshot and the re-run start are built around the step's return; starting a rollback later in the next pass means
  either taking the snapshots there (the re-runs then run from the draw side on; the save, the start keys of 0018 / 0022 / 0038 and
  the re-run accounting move with it), or keeping them at the step's return and putting the logic thread back there (its registers
  and the main loop's stack frame saved with each snapshot, a jump back into guest code): new and riskier. Either way the part of
  the next pass before that wait (the loop's end and the draw side's start: GX2 state, the engine's per-frame calls; whether it
  reads the pad or the clock is to be checked) runs once more per rollback. Next: a diagnostic that times the draw side's wait in live
  passes and lists what runs between the step's return and it, before building it.

Checked here: 0001 - 0038 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` and `GX2_Draw.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`:
256 of 256 sites; `cemu/tests/rollback_store_test.cpp` (0038: re-run commands fail while they match the recorded run's, the rest go
through from the first difference and replace the record; `all`) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46903353629 (commit f2eda5c; every step passed; no
warning in the changed files). Not run yet: run 32 (`docs/rollback-phase2.md`, P58 / P59).

## The sound stream, sound commands matched forward, the draw side's wait (0039)

Phase 2, run 32 (`docs/rollback-netplay.md`, "Phase 2 results: run 32"): P58 (every 4th frame) had its sound right and its effects as
before; P59 (every frame) repeated sounds and crashed at frame 852, as P53 (0036) had.

- **The crash: a file command on a busy command block.** 0037's report caught it this time: a breakpoint (a failed `cemu_assert`)
  at `Cemu.exe+0x38036E`, on the CPU thread, while the logic thread waited for the live render before a rollback (other guest
  threads run then). From the Actions build's `Cemu.exe` (no symbols: by its code), `+0x38036E` is the shared `int3` at the end of
  the function at `+0x380250`, which tests a command block's status for `0xD900A21` / `0xD900A24`: Cemu's `__FSPrepareCmd`, and its
  `cemu_assert(false)` when a file command is made on a command block that isn't idle. The minidump's stack has it under the FS
  API's callers. In the battle only the sound engine's streaming thread makes file commands (nuscFileAsyncRequest, 4 - 6 reads per
  600 frames: the music), and 0033's loading rule left the sound's threads out ("they read all the time": they don't). A rollback
  back past one of its reads put the engine's stream state (in the snapshot) back to before the read while the read (in Cemu's FS,
  outside it) went on, and the thread asked again on the same, still busy, block. Both crashes were at frame 852 (the music's read
  falls there in this match); P56 and P58 passed it because the read had finished in time. Now the streaming thread's file commands
  and its slices (where it handles a read's completion) count as loading work: a rollback back past one is skipped (about 10 - 20
  per 600 frames). And the wait for the live render now comes first in a rollback's start, before the checks, so they also see what
  ran during it. `CEMU_SMASH4_RB_SKIP_STREAM=0`: as 0033.
- **Sound commands matched forward; all failed in sync mode.** P58's matcher failed 12 - 36 re-run commands per 600 frames and let
  24 - 66 through (P59: 23 and 159 in its first 600 frames): a re-run pass makes fewer sound commands than its live pass (36 against 196 in the first 600 frames,
  re-runs covering half the frames: an engine call that sends a command only when a value changed sees the value the live run
  already sent, the engine being outside the snapshot), so the k-th re-run command wasn't the live k-th. Now a re-run command matches
  when it appears in the recorded run from the current position on (searched forward, the position moving past the match). In sync
  mode, where a re-run is the live run again, every re-run command fails (as P57) and the matcher only runs as a check: the ones it
  would have let through are counted ("not in the recorded run", should be 0) and the first 8 logged. With a misprediction the
  matcher decides: a command found further on in the recorded run fails, one found nowhere goes through.
- **Effects: what the re-run passes leave.** Every re-run draw on the logic thread went into a display list (P58: 2,641 of 2,641), so
  0038's skip (draws outside one) never fired: the draw side records into display lists. Now calls of lists whose last build was in
  a re-run pass are counted (0 would mean the re-run passes' drawing never reaches the GPU), and so are the GPU's writes into guest
  memory by kind, with how many land in the effect heap (stream-out offsets: the GPU-side particle state the snapshot doesn't
  rewind, the next candidate for the effects that stay).
- **Speed: the draw side's wait timed.** For the later rollback point: the draw side's wait for the render (`0x033026EC`, the 0024
  hook, now always in place, to its return `0x033026F0`, hooked) is timed in live passes, with the time from the step's return to
  it (what a rollback started after the wait would run once more). If the wait in live passes is about the 13 ms a restore waits,
  moving the rollback there saves that much.

Checked here: 0001 - 0039 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`: 258 of 258 sites (the
draw side's wait and its return); `cemu/tests/rollback_store_test.cpp` (0039: the stream's reads and slices count, a re-run with
fewer commands still matches forward, sync fails all and counts) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46910573791 (commit 62f4d88; every step passed; no
warning in `Smash4Probe.cpp`). Run 33: see the next section.

## Presents per scene render, sound lists merged, draws from the effect heap's free blocks (0040)

Phase 2, run 33 (`docs/rollback-netplay.md`, "Phase 2 results: run 33"): P60 (every 4th frame) and P61 (every frame) ran to the end
without a crash and without doubled or cut sound; both were slower than 60 at first (P60 until about 39 s, P61 until about 16 s, then
smooth); the effects stayed as before.

- **The slow start: re-run passes' presents.** NU's command manager presents once per main-loop pass (through a vtable, `0x036F4E88`),
  re-run passes included, and each present that is shown takes an emulated vsync. 0031's rule (a present follows the pass that last
  kicked the render) skipped only part of them: in the first 600 frames P60 skipped 90 of its 178 re-run passes' presents, P61 349 of
  698, and the share grew as the passes' phase against the render drifted. Live fps = 60 x live frames / presents shown fits every
  600-frame window within 0.3 fps: P60 48.5 / 50.0 / 53.0 / 55.6 / 58.2 measured against 48.5 / 50.0 / 52.9 / 55.6 / 58.3 predicted,
  P61 36.6 / 57.0 / 59.4 against 36.7 / 57.1 / 59.6. P54 (no rollbacks) presented once per frame and ran at 60 from the start. The
  draw side's wait (0039) was about 13.7 ms a pass without rollbacks: vsync pacing, not a late render. P61's render-wait run-outs
  (348 / 381 / 30 / 4 / 1 / 0 per 600 frames) fall with the same curve: the render was waiting on the extra vsyncs. Now, during
  rollbacks, a present off the logic thread is shown only when a scene render was made since the last shown one (HLE_RbSceneRender
  adds a credit, at most 3; a re-run kick's skipped render adds none); outside rollbacks every present is shown. Logged every 600
  frames: "presents (0040, ...)": renders made, shown, skipped, shown outside rollbacks, renders beyond 3, and how often 0031's rule
  would have decided otherwise. Shown should be about the live frames, and fps 60 from the first window.
  `CEMU_SMASH4_RB_PRESENTS=kick`: 0031's rule.
- **Sound: "not in the recorded run" in P61.** P61's matcher check counted 34 / 74 / 66 re-run commands per 600 frames that the
  recorded run didn't have (P60: 0). With a rollback every frame each frame is re-run twice, and 0038 replaced a frame's recorded
  list with its re-run's: the second re-run compared against the first re-run's list, which is shorter (an engine call that sends a
  command only when a value changed). And the logged commands differed only in their second argument (r4), an address on the logic
  thread's stack (`0x0E206B80` / `0x0E206B98` / `0x0E206AD0`), which depends on the call path's depth. Now a re-run command matches
  any command of its frame's recorded list not matched yet (forward from the position first, then from the start: out of order,
  counted); the commands a re-run makes that the list doesn't have are added to it at their positions when the frame's re-run ends
  (a union: the live run's stay); a second argument inside the logic thread's stack isn't compared (counted). The allocator line
  adds "0040: matched out of order, added to a recorded list, second arguments on the logic thread's stack". The sync check should
  say 0 in P63 too.
- **Effects: draws from the effect heap's free blocks.** What run 33 rules out: P60 called no display list last built in a re-run
  pass (0 in every window) and its effects stuck as P61's (438 / 521 calls), so the re-run passes' display lists aren't the holder; P61's
  calls of them follow its render-wait run-outs (the live render late, not the re-run's drawing). The GPU's stream-out writes into
  the effect heap are once per live frame in both (174 / 182 in the second 600 frames) and don't depend on rollbacks. The byte check
  (P60's first / re-run dumps at frame 240) shows the effect library's view matrices and its triple buffers (`0x47E45F00`,
  `0x47EA9C00`, `0x47F0D900`, 0x63C00 bytes each) differing between a frame's first run and its re-run: blocks the render side
  writes and the snapshot keeps. The most likely holder now (not shown yet): a restore puts the effect heap's allocator (in the snapshot) back while the render side goes on
  drawing with buffers it bound from that heap: a block the restore made free again (an emitter's particle buffer allocated after
  the save) is still drawn from, and a new emitter can be given the same bytes. Run 18 (0012) restored those GPU-written blocks
  and every dust effect stayed for good, the same picture. The test: at each save the effect heap's free blocks are read
  (an expanded heap: 'EXPH', its free chain at +0x40, blocks 'FR' with their size at +4 and next at +0xC, data at +0x14); every
  vertex attribute buffer (`GX2SetAttribBuffer`) and uniform block (`_GX2SubmitUniformBlock`) bound into the effect heap is
  checked against them and the live chain (a block found free at the save and allocated since counts as "stale", not free). A
  bind into a free block is counted, the first 8 logged with the binding thread's call chain, and during rollbacks the draw right
  after it isn't made. Logged every 600 frames: "GPU buffers bound (0040, ...)": binds, into the effect heap, into a free block,
  stale, draws right after such a bind, not made, the free blocks at the last save. If the free-block binds are non-zero in
  rollback windows and the stuck effects go (P62 against P64, the same every-4th-frame session with `CEMU_SMASH4_RB_FX_ORPHAN=count`), that's the holder; if they're 0,
  the render side isn't drawing from freed memory and the next candidate is the effect library's emitter state outside its heap.

Checked here: 0001 - 0040 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `GX2_Draw.cpp` and `GX2_shader_legacy.cpp` (`-Wall -Wextra`, no warning in the changed code);
`check_gameplay_sites.py`: 258 of 258 sites (0040 adds none: its hooks are Cemu's GX2 calls); `cemu/tests/rollback_store_test.cpp`
(0040: a present per render made, the cap of 3, every present outside rollbacks; out-of-order matches, the union list in sync mode,
a stack second argument; a bind into a free block, the draw after it not made, a slot bound again, a stale block, `count`) passes,
also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46975399014 (commit 6138a9b; every step passed; no
warning in `Smash4Probe.cpp`, `GX2_Draw.cpp` or `GX2_shader_legacy.cpp`). Run 34: see the next section.

## The effect heap's free chain, the GPU's stream-out data (0041)

Phase 2, run 34 (`docs/rollback-netplay.md`, "Phase 2 results: run 34"): P62 (every 4th frame), P63 (every frame) and P64 (P62 with
0040's skip only counting) ran at full speed from the start, the sound right, no G mismatch; the effects still stuck (P63 more: the
blast-zone KO effect too) and some flashed red, green or blue; P64 looked as P62. The user: the stuck effects light up a little at
every turn of DK's neutral-special charge, and briefly when he rolls (both make new effects).

- **0040's test had nothing to test.** Every window said "into the effect heap 35,918 (its free blocks not read) ... into one of its
  free blocks 0 ... free blocks at the last save 0" (P62; 41,326 next, P63 67,258 / 79,092). The effect heap is an expanded heap
  (`heap create kind 0 0x47e00000 size 0x3c00000`, caller `0x04a49ac4`), but 0040 took a block's type from the upper half of its
  first word; Cemu's `MBlock2_t` keeps it at +0x10 (`typeCode`, `coreinit_MEM_ExpHeap.cpp`), so the first free block failed the check
  and the read gave up. Now the chain is read with the type at +0x10 (the store test has a block typed the old way, refused, and
  the right way, read). Blocks the game frees after the save (`MEMFreeToExpHeap` on the effect heap, followed until they're allocated
  again) count as free too: a bind into one is a draw from memory the effect library has let go of in the live timeline. A failed
  read is counted. The 0040 line adds "freed since the save", "the free chain not read" and "the effect heap's frees": free blocks at
  the last save and the frees should be non-zero from the first window.
- **The GPU's stream-out data in the effect heap.** The GPU's stream-out writes into the effect heap (0039's count) are 0x10- and
  0x20-byte writes into 0x100-byte blocks in pairs 0x400 apart, with the buffer's offset word at +0x50 / +0x80 (P62's "the GPU wrote"
  lines: `0x49475300` / `0x49475700`, ...): the effect library's GPU particles. Cemu keeps what a stream-out draw writes only in its
  host buffer cache and writes a 16-byte signature into guest memory instead (`LatteBufferCache.cpp`, `c_streamoutSig0` / `1`); a
  later upload of the page skips the 16-byte pieces that still hold it, so the host keeps the GPU's data. 0025 leaves such a range out
  of the snapshot while its heap block is the same allocation and puts it back when it isn't (P62 / P64: "isn't in the same heap block
  any more: back in the snapshot", 12 logged each); a restore that then writes other bytes over a piece holding the signature makes
  the buffer cache upload them over the GPU's particles, and a range left in a freed block keeps a dead emitter's GPU data on the host
  for whatever is put there next. Now every range the GPU streams out to in the effect heap is followed (from Latte's stream-out
  write): before a restore the 16-byte pieces holding the signature are noted; after it a piece the restore turned into other bytes
  is counted and gets the signature back, before the restored pages go to the buffer cache (`CEMU_SMASH4_RB_SO_KEEP=count`: counted
  only, `=0`: off); at each save a range inside one of the effect heap's free blocks (its emitter gone) has its signatures zeroed and
  the buffer cache told, and isn't followed any more (`CEMU_SMASH4_RB_SO_SCRUB=count` / `0`). Binds of stream-out data as a vertex
  buffer and the draws right after them are counted; `CEMU_SMASH4_RB_SO_DRAWS=skip` doesn't make those draws at all, a test: the GPU
  particles aren't drawn, so if the stuck effects stay, they aren't GPU particles. Logged every 600 frames: "the GPU's stream-out data
  in the effect heap (0041; ...)". Run 34's stream-out writes into the effect heap were 0 in the first 600 frames (0 / 174 / 0 / 174 /
  174 / 258 / 0 a window, the same in all three sessions), so these counters can be 0 in the first window; the free-block ones can't.
- **The light-up clue.** The stuck effects brighten when new effects are made (each turn of DK's charge, a roll's dust): they're
  drawn by draws that exist without rollbacks too (0038: the render side's draws equal P54's, window by window) with data that new
  effects write. Both tests above are about that: a draw reading a block the effect library freed (whose bytes the next effect
  writes) and GPU particle data the host keeps for a dead or rewound emitter.
- **Gameplay and the dumps.** G mismatches 0 in every window of all three sessions; no Q lines. The first mismatch with the
  reference is after the match: P62 / P64 at 3950 (the fighters re-made one frame before the reference, the known match-end offset of
  runs 3 and 4: `fighters=3abf2a20650683e7` here, `0000000000000000` there); P63 re-made them at 3951 as the reference and first differs
  at 4503, on the results screen (only the rng; no fighter exists, so its dump holds only the FighterManager, the clock and the sync
  manager: 3 regions, 5,710 bytes, where P62's at 3950 holds the 16 gameplay objects, 4.7 MB).
- **Sound in P63.** 0040's merge works (out of order 0; P62 / P64 0 "not in the recorded run"), but P63 still counts 33 / 73 / 65 / 73 /
  89 / 63 / 25 a window: all one command, caller `0x03677FEC`, r3 `0x1CC`, its second argument on the logic thread's stack, which a re-run
  makes more often than the live run (the first re-run's extras are then added to the list). In sync mode they all fail, so nothing
  is heard; in misprediction mode they'd go through. Not changed yet.

Checked here: 0001 - 0041 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`: 258 of 258 sites (0041
adds none); `cemu/tests/rollback_store_test.cpp` (0041: a block typed at +0 refused and at +0x10 read; a block freed since the save,
bound and its draw not made, then allocated again in part; stream-out ranges noted from the GPU's write (not outside the effect heap,
not the offset word), a bind as a vertex buffer counted and skipped with `skip`, a restore's change undone and with `count` only
counted, a signature put back counted; a range in a free block counted, then zeroed, the buffer cache told, no longer followed) passes,
also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46984040843 (commit 6854ce5; every step passed; no
warning in `Smash4Probe.cpp`). Run 35: see the next section.

## Memory dumps against a run without rollbacks, the locked caches (0042)

Phase 2, run 35 (`docs/rollback-netplay.md`, "Phase 2 results: run 35"): P65 (every 4th frame), P66 (every frame), P67 (P65 with
0041's changes only counting) and P68 (P65 with the GPU particle draws not made) ran at full speed, the sound right, through the results
to the menu, no G mismatch in any window. The effects still stuck and flashed colours in all four (P66 more: the blast-zone KO effect
too); P68 looked like P65 and P67.

- **Both of 0041's theories are out.** The free chain is read now (free blocks at the last save 4 / 3 / 8 / 10 / 22 / 30 a window in
  P65, 1 - 2 in P66; frees 39 - 197 a window; "the free chain not read" 0), and no GPU buffer was bound into a free block or one freed
  since the save, in any window of any session: the effect library doesn't draw from memory it let go of. Its binds into the effect heap
  settle at a flat 27,600 a window on the menu, so it sub-allocates inside its own blocks and the heap's chain says little about
  what it uses. The GPU's stream-out into the effect heap is rare (174 / 258 writes in some windows, 0 in the others; 239 particle
  draws a window at most) and no restore turned a signature (0 in every window, also in P66 with 35,092 - 149,660 pieces checked a
  window); P68 made none of those draws and the stuck effects stayed. Stream-out is not the cause. `CEMU_SMASH4_RB_SO_KEEP` /
  `_SO_SCRUB` stay on by default: both only act on pieces holding Cemu's signature, and P65 / P67 look the same.
- **The byte check points elsewhere.** At every byte check (the first 12 rollbacks: frames 240 - 284 every 4th, P66 240 - 251) 538 -
  5,019 bytes differ between the first run of a frame and its re-run, in the same places: 45 bytes at `0x12c8165f` in a root-heap
  block (`0x12c811c0`, 0xc28 bytes: floats near 1.0, a camera / view matrix) and the same 45 bytes copied into the effect library's
  view block (`0x47e45a80`, 0x280 bytes) and into the start of its three 0x63C00-byte frame buffers (`0x47E45F00`, `0x47EA9C00`,
  `0x47F0D900`) and the 0xE3800-byte blocks after them, plus a float in `.data` at `0x1057b744` and counters near `0x1057b627`. The
  fight is the same (G lines), but the re-run's camera isn't quite: something the camera reads isn't in the snapshot or isn't the same
  in a re-run, and the effect library takes its view from it every frame. That alone would move effects, not leave them; which effect
  memory ends up different is what 0042 measures.
- **What a restore can't miss.** The write watch is the OS's (`VirtualAlloc(MEM_WRITE_WATCH)` on the whole guest range, 0007), so
  writes Cemu makes itself for the game (HLE `memcpy`, `DCZeroRange`, `LCStoreDMABlocks`) mark pages as the game's own stores do. Cemu's
  locked-cache DMA is a synchronous `memcpy` (`coreinit_LockedCache.cpp`; `LCWaitDMAQueue` does nothing), so no DMA is in flight
  across a save or a restore; but the locked caches themselves (`0xFFC00000` / `0xFFC40000` / `0xFFC80000`, 16 KB each) aren't in
  the snapshot. Cemu's `lcAllocatedBlocks` count is off (an allocation adds the mask length, a free takes 1), so 0042 reads the
  allocation masks (`lcCacheMask`) instead.
- **Memory dumps at fixed frames.** `CEMU_SMASH4_FXDUMP=302,1202,2402,3602` hashes every 4 KB page of every snapshot region (data,
  root, fm, nu, cave, eft, anim: 270 MiB, 69,221 pages) and the three locked caches at the end of those frames' live passes (after
  the save, before a rollback decision: no rollback in flight; the frames aren't multiples of 4, so every-4th-frame runs aren't on a
  rollback frame either) and writes `smash4_fxpages_s<session>_f<frame>.bin`: a text header (`S4FXPG01`, the session, frame, rollbacks
  so far, the mode, the reference; `R name start end` per range, `X start end kind` per range left out of the snapshot; `E`), then a
  32-bit hash per page in range order, then the count and (address, 4,096 bytes) of the differing pages written. With
  `CEMU_SMASH4_FXDUMP_REF=P69_` the run reads `P69_smash4_fxpages_s1_f1202.bin` (an earlier run's file, renamed by its .bat) and
  compares page by page: "[rb] 0042: memory dump at frame 1202 ...: N pages differ (eft a, data b, lc1 c, ...); bytes of M written; the
  first (by priority):" and up to 40 pages named (region, heap block). Up to `CEMU_SMASH4_FXDUMP_PAGES` (192) differing pages are
  written whole, the effect heap's first; a file is about 0.3 MB of hashes plus 4 KB a page written, so about 1 MB. Two runs without
  rollbacks give the pages that differ anyway (timing); what a run with rollbacks adds beyond them, and where, is what a restore leaves
  different.
- **The locked caches at a save.** At each live save the allocation masks of the three cores' locked caches are read: logged every
  600 frames, "the locked caches (0042): live saves N, with locked-cache memory allocated M (at most X bytes); dumps written D". If M
  isn't 0, the game holds data in a locked cache across frames, outside the snapshot.
- **Gameplay.** G mismatches 0 in every window of all four; no Q lines; the first mismatch with the reference is after the match (the
  fighters re-made at 3950 / 3951, the known offset; P66 at 4508 on the results screen, only the rng, a 5,710-byte dump).

Checked here: 0001 - 0042 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`: 258 of 258 sites (0042
adds none); `cemu/tests/rollback_store_test.cpp` (0042: a dump without a reference written and read back, its hashes right; one with a
reference after an effect-heap, a `.data` and a locked-cache byte changed: 3 pages differ, written effect heap first, `.data`, the locked
cache, their bytes right; the page cap; a missing reference; locked-cache allocations counted at a save and the counters reset by the
log) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 46991665136 (commit b77ccb0; every step passed; no
warning in `Smash4Probe.cpp`). Run 36: see the next section.

## The held teardowns' tag after a restore, the dumps' noise mask, a word trace (0043)

Phase 2, run 36 (`docs/rollback-netplay.md`, "Phase 2 results: run 36"): P69 (no rollback), P70 (every 4th frame), P71 (every frame)
and P72 (no rollback again), the memory hashed at frames 302 / 1202 / 2402 / 3602. Both 0042 hooks fired: the dumps at all four frames
in every session; "live saves 599, with locked-cache memory allocated 599 (at most 45056 bytes)" in the first window.

- **Most of the differences are noise.** P69 against P72, both without rollbacks (offline, from P72's file, which has every page's
  hash): 3,496 / 3,612 / 3,630 / 3,721 pages differ (root 3,050 - 3,067, eft 222 - 422, nu 144 - 145, anim 34 - 41, fm 20, data 20,
  cave 5, lc0 1), as many as P70 (3,369 - 3,783) or P71 (3,526 - 3,937) differ from P69. fm's 20 pages are noise too. The pages that
  are the same in P69 and P72 and differ in P70 (both against P69 and in P72 against P70): 67 / 106 / 132 / 251 (eft 20 / 55 / 78 /
  151, root 37 / 39 / 43 / 87, nu 8 - 9, data 2, lc0 0 - 1, fm 0 - 1); in P71 74 / 86 / 115 / 248, 33 / 49 / 69 / 177 of them the same
  pages as P70's. The noise had taken the 192 pages written whole, so most of these have no bytes in the files.
- **The bytes there are.**
  - `0x48254aa4`, a word of an effect-library object (`0x48254a60` points to `0x10cd0108`, next to its deferred-free lists at
    `0x10CD00E8`), is 1 without rollbacks and 0 in P70 and P71 at all four frames. Its `.data` page `0x10cd0000` is among the
    rollback-only pages at every frame too (no bytes).
  - The effect-heap pages around `0x484cb000` - `0x484d1000` and `0x48523000` - `0x48532000` hold matrices and floats a little
    different (the 4th - 6th digit): view-dependent data, like run 35's camera / view matrix (root page `0x12c81000` is a rollback-only
    page at every frame). `0x485b9000` holds particle-like records (a float, a step, a type 1 / 2, a counter 9 - 14) in another order.
  - `0x4813f000` (in a `0xe3800`-byte effect frame buffer, little-endian floats: 1.0 x3 and +inf x3) is zero in P70 at 302 only.
- **The effect heap fragments with rollbacks.** Its header (`0x47e00040`: free head, free tail, used head, used tail) differs in
  every run, so it's noise by the mask, but the used tail climbs only with rollbacks: `0x494688ec` / `0x49468dec` at 1202 / 3602
  without, `0x4947cbec` / `0x494ca2ec` in P70 and `0x4947f9ec` / `0x494ee96c` in P71; the growing rollback-only pages `0x49468000` -
  `0x4948c000` are that top. 0040's line agrees: free blocks at a save 3 / 2 / 1 / 1 / 6 / 1 a window without rollbacks, 4 / 3 / 8 / 10 /
  21 / 31 in P70. Run 35's byte check showed the heap's free head itself (`eft+0x42`: `...8700` first, `...8f80` re-run) different
  after a re-run.
- **A rollback every frame lost the held teardowns and deferred frees.** The session lines: P69 made 139 / 140 / 180 / 187 / 403 /
  377 held model teardowns and effect deferred frees a window; P70 the same (139 / 140 / 180 / 187 / 403 / 377, dropped by a restore 69
  - 197); P71 made 20 / 4 / 1 / 4 / 6 / 17 and dropped 378 / 389 / 537 / 549 / 1,214 / 1,084. 0020 tags a hold with the newest save point; after a restore the
  tag stayed the live save's (K + 1) until the first re-run step's save, so what that step held (the re-run of p0) carried K + 1; the
  next rollback, a frame later, goes back to p0 + 1 and dropped it (K + 1 is past that point), and step p0 isn't re-run after that,
  so it was never made. The
  model render data of torn-down models and the effect library's freed memory stayed (P71's heap tail the highest); P66 / P71's
  extra stuck effects (the blast-zone KO effect) fit. With a rollback every 4th frame the next restore comes later and the hold was
  only made 2 frames late. Now a restore to p0 sets the tag to p0 (`CEMU_SMASH4_RB_TD_RETAG=0`: as before); logged every 600
  frames: "0043: teardowns / frees held in a re-run's first step N (the tag set to the restored point at M restores)". Both are
  non-zero from the first window (run 36's first window held 215 / 398 teardowns and frees in P70 / P71).
- **The locked caches.** 45,056 bytes (88 of the three cores' 96 blocks) are allocated at every save of the match, with and without
  rollbacks: the game holds them for good, outside the snapshot. One page (`0xffc03000`, lc0) is a rollback-only page from frame 1202 on; its
  bytes come with the masked dumps.
- **The dumps' noise mask.** `CEMU_SMASH4_FXDUMP_MASK=P69_,P72_` reads both files at the dump's frame: a page whose hash differs
  between them is noise, counted by region apart ("besides them N that differ between ... too, the noise: M; of them here: ...")
  and not written. With a mask, up to 1,024 pages are written (`CEMU_SMASH4_FXDUMP_PAGES`); after them come their names (`N count`,
  then `0xaddress region+offset [block start+offset of size]` lines), and the header gets a `mask` line. Run 36's rollback-only pages
  (up to 251) then all fit, about 1 MB a file.
- **A word trace.** `CEMU_SMASH4_FXWORDS=default` writes `FW session frame word ...` at every live save into `smash4_checksums.log`:
  `0x48254aa4` (2 words), the effect heap's chains (`0x47e00040`, 4), the deferred-free lists' pointer and index (`0x10455820`, 2),
  buffers and counts (`0x10CD00E8`, 6), the camera / view matrix (`0x12c8165c`, 13) and the effect library's copy (`0x47e45b4c`, 13),
  `.data` `0x1057b624` (2) / `0x1057b744` (2), `0x127a6ccc`, `0x111b2af0`: 46 words. A run with rollbacks against one without shows
  the first frame each one differs (the flag's, the camera's, the heap's).
- **Gameplay.** G mismatches 0 in all four; the first mismatch with the reference is after the match.

Checked here: 0001 - 0043 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`: 258 of 258 sites (0043
adds none); `cemu/tests/rollback_store_test.cpp` (0043: a rollback every frame back 2: a teardown of step 30 held again by the
re-runs, kept after the restore to 31 and let go once out of reach, and with `CEMU_SMASH4_RB_TD_RETAG=0` lost as in P71; the counters
and their reset; a masked dump: the page that differs between the two mask files counted as noise and not written, the other two
written with their names, the header's mask line; a missing mask file takes nothing as noise; the word trace parsed (`default`: 10
items, 46 words; an address aligned down), its FW line written, `0` off) passes, also with AddressSanitizer and UBSan. **Built** with
MSVC on Actions: run 46998715681 (commit 821da77; every step passed; no warning in `Smash4Probe.cpp`). Run 37: see the next section.

## Held frees a restore undid, made again (0044)

Phase 2, run 37 (`docs/rollback-netplay.md`, "Phase 2 results: run 37"): P73 (every 4th frame), P74 (every frame), P75 (no
rollback), with 0043's retag on, the memory against P69 with P69 / P72 as the noise mask, 46 words traced at every live save. 0043's
counters fired from the first window ("held in a re-run's first step 24 / 122 (the tag set to the restored point at 89 / 352
restores)" in P73 / P74, 0 / 0 in P75). The user saw no change in the effects: stuck effects that light up when new effects are made
(DK's charge, rolls) and flash red / green / blue, common particles (wind, shield, landing, dust).

- **The real damage** (pages the same in P69, P72 and P75 and different in the run): P73 29 / 44 / 72 / 173 pages at 302 / 1202 /
  2402 / 3602, eft 11 / 26 / 46 / 105 of them, growing; P74 about the same. All have bytes now.
- **The effect heap leaks with rollbacks.** Its used tail (`0x47e0004c`, FW word 6): P75 stays at `0x4945d2ec` - `0x4946d0ec` up to
  frame 3900; P73 climbs `0x4946a56c` (250) / `0x4946f76c` (600) / `0x4947fc6c` (2400) / `0x494a7f6c` (3600) / `0x494d6c6c` (4200), P74
  to `0x4951a46c`. The pages `0x49468000` - `0x494ad000` are used blocks in P73 at 3602 (56 named at page starts, `0x100` - `0x1200`
  bytes: `0x80`-byte particle records, floats 1.0 for the scale, colours like 0.26 / 0.51 / 0.23, lives like 7.0 / 10.0 / 16.0) and
  free (never written) in P75, and they never change again: frames 2402 and 3602 byte for byte the same.
- **Why: a held free made at a save that the next rollback went back past.** 0020 / 0022 make a held teardown or effect-library
  deferred free (`0x04A58D04`) at the top of `RbSave(k)` once it's out of reach, so save k holds the free, and the rollback right after
  (at the same step end, back to k - depth) restores an older save: the block is allocated again, the held entry is gone, nothing
  frees it. P74's word trace shows it at frame 253: the free that P75 makes there (the free head becomes `0x49468f80`) is in P74's
  frame 253 and gone at 254. In P73 the makes of 2 saves in 4 (the live saves 4j - 1 and 4j) were undone; in P74 almost all.
  The window counts hid it: "made 139" a window in all three runs (the undone makes counted too).
- **The camera isn't the root.** The camera (`0x12c8165c`) and the effect library's copy (`0x47e45b4c`) are one update ahead of P75
  in the first live step after a batch (P73: the frames 4j, 753 of about 915; P74: about 3,037 of 3,660) and equal again the step
  after: a one-frame difference that doesn't stay. The effect library's flag word `0x48254aa4` never differed in run 37; the
  deferred-free lists (`0x10CD00E8`) drain the same (0 - 2 entries); their index is in another phase from frame 1 (noise).
- **What the stuck effects are, as far as the files go.** The leaked blocks are the effect library's particle arrays (frozen after
  their emitters died); a leaked block holds memory but isn't drawn by itself. The other undone makes are the model teardowns and
  releases (`0x0341F154`, the destructors' vtable releases): their render objects are outside the snapshot and stay torn down, but
  whatever those calls change inside the snapshot (lists, heap blocks) comes back with the restore, a dead object's leftovers. Run
  38 tells which of the two the stuck effects follow.
- **0044.** A restore to p0 now looks at what the saves after p0 made (kept until no restore can reach them): an effect-library
  deferred free is held again with its own tag (before p0) and made again by the re-run's saves, at the same save as the first time,
  so the frees come at the frames they come without rollbacks; not when its pointer is in a free block of the effect heap by then.
  The model teardowns / releases are counted, not made twice (their render objects are already gone). `CEMU_SMASH4_RB_TD_REMAKE=0`:
  as before. `CEMU_SMASH4_RB_TD_SAFE=1` (off by default) instead makes nothing at a save the coming rollback goes back past (sync:
  the rollback after the first save that is a multiple of `CEMU_SMASH4_RB_EVERY` from this one, or past the batch for a re-run's
  save, and none before `CEMU_SMASH4_RB_FROM`; mispredict: an open window): it waits for the next save (at most 64 frames), which
  covers the model teardowns too, but a free then comes a save or two later than without rollbacks. Logged every 600 frames and at
  the end: "0044: saves that made nothing because the coming rollback goes back past them N (E entries waited), made there anyway
  after waiting 64+ frames L; made at a save a restore then went back past U: effect-library deferred frees held again A (made again
  R, in a free block by then F), other teardowns / releases (made once only) O; held now H, made and still reachable M". With the
  defaults U, A and R fire from the first window of a run with rollbacks (the waits only with `CEMU_SMASH4_RB_TD_SAFE=1`; with it, U
  should stay 0).

Checked here: 0001 - 0044 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed code); `check_gameplay_sites.py`: 258 of 258 sites (0044
adds none); `cemu/tests/rollback_store_test.cpp` (0044: the safe-save rule for sync every 4 / every frame, a re-run's saves, before
the first rollback frame, mispredict windows, no rollbacks, off; a due entry waiting at an unsafe save and made at the next, made
anyway after 64 frames; a restore past the save that made a deferred free and a release: the free held again with its tag, the
release counted, the one made at the restored point kept; made again unless its pointer is in a free block of a test heap; `0` for
the remake: counted only; the made list pruned once out of reach; the counters reset by the log) passes, also with AddressSanitizer
and UBSan. **Built** with MSVC on Actions: run 47007280545 (commit 6028650; every step passed; no warning in
`Smash4Probe.cpp`). Not run yet: run 38 (`docs/rollback-phase2.md`, P76 / P77 / P78). Run 38: see the next section.

## The draws' buffers followed and recorded (0045)

Phase 2, run 38 (`docs/rollback-netplay.md`, "Phase 2 results: run 38"): P76 (every 4th frame), P77 (every frame), P78 (every 4th
frame, `CEMU_SMASH4_RB_TD_SAFE=1`). The user: "I didn't notice any differences between P76 and P78. They both still have the same
effect issues previously mentioned. P77 is also the same as P74."

- **0044's fix works.** The effect heap's used tail (FW word 6) is P75's at every frame: `0x4946b0ec` / `0x4945d2ec` / `0x49468dec`
  at 600 / 2400 / 3600 in all three. First window: P76 "made at a save a restore then went back past 56: effect-library deferred
  frees held again 20 (made again 20, in a free block by then 0), other teardowns / releases 36"; P77 150 (74 frees, 76 others);
  P78 "saves that made nothing ... 28 (82 entries waited)" and 0 undone, as it should. Against P69 (two-run mask): P76 68 / 89 /
  103 / 166 pages at 302 / 1202 / 2402 / 3602 (eft 18 / 39 / 46 / 63), P73 had 126 / 123 / 151 / 238 (eft 69 / 71 / 91 / 136).
  G mismatches 0 everywhere.
- **The stuck effects are not the leak nor the model teardowns** (P78 waited them out with no visible change). Four rounds of game
  memory fixes haven't changed what the user sees, so 0045 asks where the stuck draws read their data.
- **What a stuck particle should look like in the draws.** The effect library draws its particles from attribute buffers in the
  effect heap (0040 counted about 106 such binds a frame); a particle that stays in place is a draw whose buffer bytes stay the same
  frame after frame. The user's clue (they light up when DK charges or rolls, and flash colours) fits a draw whose geometry is old
  while its uniform blocks are current.
- **0045.** Every GX2 draw a live pass or another thread makes (not a re-run pass's) looks at the attribute buffers bound since
  that thread's last draw (`GX2SetAttribBuffer`, which `GX2RSetAttributeBuffer` calls: address and size; `OnGx2Bind` now takes the
  size), in the effect heap and, with `CEMU_SMASH4_DRAWTRACK=all`, the rendering area (`0x36600000`-`0x42220000`, up to 64 KiB);
  it hashes their bytes and keeps per buffer since which live frame they haven't changed. Every 600 frames: "0045: draws N (...);
  with an effect-heap attribute buffer bound since the last draw E, its bytes unchanged for 60+ frames F; rendering-area buffers R,
  unchanged R2, over 64 KiB not hashed B; buffers drawn in the last 600 frames K, unchanged for 60+ frames when last drawn Z: the
  8 longest (address+size (name) unchanged from frame X to Y, draws, uniform blocks vs / ps); draw records written W, presents shown
  P; whole-memory buffer-cache reports after a restore G". `CEMU_SMASH4_DRAWREC=1202,2402,3602`: the draws from the first present
  shown after the live step end of that frame to the next (`OnPresentShown`, called by `GX2SwapScanBuffers` once it presents) go
  to `smash4_draws_s<session>_f<frame>.txt`: one `D` line per draw (thread, `list` if it goes into a display list, every bound
  attribute buffer and uniform block with address, size, hash, the attribute buffers' frames unchanged). Against a run without
  rollbacks (P80, same heap layout now) the draws whose bytes differ, or that only the rollback run makes, are the stuck effects,
  with their addresses. `CEMU_SMASH4_RB_GPU_FLUSH=all`: after each restore the whole snapshot and the rendering area are reported to
  Latte's buffer cache (a visual A/B: if the stuck effects go, they are the cache's).
- **What it decides.** Frozen effect-heap buffers drawn only in the rollback run: the stuck effects are game memory (the effect
  library still draws dead particles; the addresses say whose). None (the rollback run's draws match P80's): they don't come from
  the draws the CPU issues from memory (the GPU side: Latte's caches, stream-out data, display lists built before).

Checked here: 0001 - 0045 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `GX2.cpp`, `GX2_Draw.cpp`, `GX2_shader_legacy.cpp` (`-Wall -Wextra`, no warning in the changed
code); `check_gameplay_sites.py`: 258 of 258 sites (0045 adds none); `cemu/tests/rollback_store_test.cpp` (0045: a buffer drawn
with the same bytes 70 frames later counted as unchanged, a draw with no new bind not looked at, changed bytes start over, the
rendering area only with `all`, a buffer over 64 KiB not hashed; a draw record armed at its frame, taken between two presents,
its header and `D` line (the new binding, an older one marked `~`, the uniform block, frames unchanged); the log's reset and a
buffer not drawn for 600 frames dropped; `CEMU_SMASH4_RB_GPU_FLUSH=all` reporting the region and the rendering area, and without it
the restored page only) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 47014893893 (commit 688de6a; every step passed; no warning
in the changed files). Not run yet: run 39 (`docs/rollback-phase2.md`,
P79 / P80 / P81). Run 39: see the next section.

## Forgotten model render data torn down (0046)

Phase 2, run 39 (`docs/rollback-netplay.md`, "Phase 2 results: run 39"): P79 (every 4th frame, draws recorded), P80 (no rollback,
draws recorded), P81 (every 4th frame, `CEMU_SMASH4_RB_GPU_FLUSH=all`). The user: "About 4 seconds in, after DK lands from being hit
by Mario's down throw the first effect gets stuck." "P81 has stuck effects, and the same amount as in P78." "P81 has a consistently
lower framerate and runs slower."

- **Not the GPU's caches.** P81 reported the whole snapshot and the rendering area to Latte's buffer cache after every restore (88 -
  147 times a window) and the stuck effects stayed. `CEMU_SMASH4_RB_GPU_FLUSH=all` stays off.
- **Extra draws.** "0045: draws" per 600 frames, P79: 132897 / 151491 / 165862 / 182675 / 220900 / 236971; P80: 131499 / 136994 /
  137917 / 138998 / 149050 / 149542 (P81 as P79). Rendering-area buffers bound: P79 62776 -> 146358, P80 61 - 63k throughout.
  The recorded frames: 1202: 289 draws against 250, 2402: 328 / 225, 3602: 403 / 252. Aligned draw by draw (rendering-area
  addresses ignored), P79's list is P80's plus 39 / 103 / 151 draws and nothing missing; every extra one is drawn at once (not into
  a display list) by NU's command manager (`0x115C6E20`), with a model's mesh as attribute buffer 0 (static vertex buffers in the
  rendering area: one buffer drawn from several offsets, e.g. `0x3FFA4E00` - `0x3FFA79E0`, `0x3FFFBF00` - `0x3FFFF4F0`; up to
  `0x403B9380` by 3602) and its own 0x2A0-byte uniform block `v7` (`0x41748300` - `0x4183D700`), 1 - 7 draws per instance: 9 model
  instances (4 meshes) at 1202, 22 (8) at 2402, 37 (9) at 3602. The meshes were first drawn at frames about 74 (the match's own), 242, 408, 633, 860,
  934, 1366, 1814, 2082: the first just after the first rollback (240), which is when the user saw the first stuck effect.
  So the stuck effects are model instances the run without rollbacks doesn't draw, piling up; their own uniform block is frozen and
  the shared ones (light, camera) are current, which is why they light up with DK's charge.
- **0038's "the picture draws the same as without rollbacks"** compared the census's first 600 frames, where the gap is about 1 %
  (P79 132897 against P80 131499); run 31's NU command manager counts (126,692 - 229,821 a window) were already growing, with no
  per-window baseline to compare them with.
- **Whose instances.** A model's render data (`[model + 0x6E4]`, 0x68 bytes from the heap, constructor `0x034785F4`) holds per LOD
  the NU model instances (`+0x0` / `+0xC` / `+0x10`, made by `0x033344F0` and set by `0x03478A18`) the draw side draws; run 11's
  crash entry `0x417DD040` was one, in the same range as the extra draws' uniform blocks. It's made in four places, each storing it
  right after: `0x0341DF9C` (`stw r3, 0x6E4(r29)`), `0x03421AB8` (`stw r12, 0x6E4(r28)`), `0x034222DC` (`stw r29, 0x6E4(r30)`,
  after the copy `0x03478C68`, whose `bnel` at `0x03478C98` calls the constructor) and `0x0342E424` (`stw r3, 0x6E4(r29)`); it's
  torn down only by `0x034786D4(object, 3)` from the model teardown `0x0341EE14` at `0x0341F154` (0020 holds that call). The
  instances are registered in the rendering area, outside the snapshot. Render data made in a frame a restore takes back:
  - live at the restore: the restored model doesn't point at it, nothing ever tears it down, its instances are drawn for good;
  - torn down after the restored point too: 0020 held the teardown, and the restore drops it (that rule is for a model the restore
    brings back still holding its render data, which the re-run tears down again), so it's never made.
- **0046.** The four stores are hooked: render data made on the logic thread while rollbacks run is recorded with 0020's tag (the
  save point of the step that made it) and its model. Right before a restore to p0 (after 0028's effect kills):
  - the word the restored model will have at `+0x6E4` is read from the state at p0: the oldest pre-image of its page among the
    frames taken back (the full copy with the full store; the word as it is when no frame wrote the page or it isn't in the
    snapshot);
  - each held render data teardown tagged p0 or later whose object isn't that word is made (`0x034786D4(object, 3)`) instead of
    dropped; when the word isn't 0 either (the model's memory held something else at p0: the model itself was made after it), that
    model's other held releases from `0x0341EE14` (its arrays at `+0x750` / `+0x760` / `+0x774`, `+0x7A8`, `+0x790`, `+0x2A0`, ...;
    the model is `r31` there, now kept with each held entry) tagged p0 or later are made too, in the order they were held;
  - each recorded render data tagged p0 or later that its model still holds and that isn't that word is torn down; the models made
    after p0 among them are counted, and those with another render object (`+0x790`, `+0x7A8`, `+0x2A0` or `+0x748` set: left as
    they are) too;
  - then every snapshot page written since the live save is put back to the save's state (0029's undo, as after 0028's kills), so
    the restore stays exact and only what lies outside the snapshot (the instances' release in the rendering area) keeps the
    teardowns. The heaps are checked after.
  The ones still held at p0's state are dropped as before (counted "kept"). A teardown made now, held or not, forgets its record;
  the session's start clears them. The first 8 teardowns are logged ("0046: before the restore to p0 (frame F): render data /
  release 0x... of model 0x... (tag, its word +0x6E4 then 0x..., now 0x...)"), and every 600 frames: "0046: render data recorded N
  (live now L); before a restore torn down T at R restores (live, made after the restored point: X, of them with a model made after
  it too Y (Z with other render objects left); held teardowns made instead of dropped H, their models' other releases O; kept: live
  KL, held KH); pages put back U; no guest thread 0". `CEMU_SMASH4_RB_ORPHANS=0`: off (as 0045).
- **Expected in the first window** (P82): render data recorded and torn down from the first rollback (240) on, as the user's first
  stuck effect came then; the draws per window close to P80's (131 - 150k) and the recorded frames' draw lists equal to P80's. If
  the counts fire and the extra draws stay, the instances come from another owner (the other render objects, counted).

Checked here: 0001 - 0046 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 270 of 270 sites in the vanilla
executable and `exe_v46z_gkb21_cem16` (0046's 12: the constructor, its four callers and stores, the copy's `bnel`, the teardown's
`r31` and its render data load); `cemu/tests/rollback_store_test.cpp` (0046: the four stores recorded with their tag and model
(not outside rollbacks); a held teardown kept by a model holding its object at p0 and one made with its model's other release
(not the effect library's deferred free); render data live at the restore torn down (a model made after the point, counted with
its other render object, and an older model's lazily made render data); kept when its model held the same object at p0, not
looked at before p0, left when its model no longer holds it; the word at p0 from the frames' pre-images, an unwritten word and one
outside the snapshot as they are now, and from the full store's copy; no guest thread: nothing taken; a teardown made now forgets
its record; the log's reset) passes, also with AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 47029432432 (commit b6b534b; every step passed;
no warning in `Smash4Probe.cpp`). Not run yet: run 40
(`docs/rollback-phase2.md`, P82 / P83). Run 40: see the next section.

## The draws' owners searched for (0047)

Phase 2, run 40 (`docs/rollback-netplay.md`, "Phase 2 results: run 40"): P82 (every 4th frame) and P83 (every frame), both with 0046.
The user: "I couldn't tell any difference from previous tests."

- **0046 fired and changed nothing.** P82 tore down 11 / 13 / 18 / 14 / 28 render data per window (all live ones made after the
  restored point; held ones all still held by their models at the point: kept 12 / 13 / 17 / 14 / 28), from the first rollbacks on
  ("before the restore to 250 (frame 251): render data 0x1382c140 of model 0x13a5c380 (tag 251, its word +0x6E4 then 0x00000000,
  now 0x1382c140)"); P83 41 / 38 in its first two windows. The draws: P82 132225 / 149859 / 165862 / 182675 / 220900 / 236971 per
  window, from frame 1800 on P79's to the draw; its records 546 / 327 / 402 draws (P79 289 / 328 / 403, P80 250 / 225 / 252), aligned
  against P80 297 / 103 / 151 extra, all NU's command manager's, 19 / 22 / 37 instances; P83 367 / 546 / 865 (340 / 322 / 822
  extra), up to 477568 draws a window. So what 0046 tears down isn't what's drawn, or its release doesn't stay.
- **The extra instances' uniform block** `v7` (0x2A0 bytes, `0x41748300` - `0x4183D700` in P79) holds the same bytes (hash
  `46ef2938`) in every one of them at every recorded frame, the same address from 1202 to 3602; P80 draws no block in that range at
  1202, 2402 or 3602 at all. Their meshes and their own block never change: whatever holds them isn't updated, yet it's drawn.
- **"its word +0x6E4 then 0x0000803f"** (P83, model `0x13a5de80` at the restore to 241): the word read is the page's oldest
  pre-image among the frames taken back, in the guest's byte order like everything the restore writes (the test checks it against
  the delta and full stores). That memory wasn't that model yet at the point (it's counted as a model made after it), so it's
  whatever was there; the decision only needs it to differ from the object, which it does either way.
- **Model `0x13a5c380`** gets new render data every 20 frames (`0x1382c140`, `0x1382c680`, `0x1382c700`, `0x1382c840` at 251, 271,
  291, 311 in P82): whether that's the game's own cycle or only with rollbacks, the RD lines (below) in P84 and P85 will show.
- **0047** finds the owners instead of inferring them:
  - every recorded draw also gets the drawing thread's `r24` - `r31`, `lr` and up to 6 return addresses from the stack's back
    chain (` r=...,... lr=... ret=...`), so the NU draw code's object pointers come with each draw;
  - after each draw record one pass over `0x10000000` - `0x50000000` finds every word pointing at the record's uniform blocks in
    the rendering area, at the registers' objects (`r24` - `r31` values in that range) and at the NU instances 0046 tore down (L1,
    at most 24 each), and a second pass the words pointing at the objects holding those (the heap block if a known expanded heap
    holds the word and it's at most 0x4000 bytes, else the 0x200 bytes below it: L2, at most 12 each); `smash4_refs_s<session>_f<frame>.txt`
    gets `L1 target+size what <- address name` and `L2 target+size what <- address (-> value) name` lines (name: region, heap
    block, its first word if it looks like a vtable) and `T` lines for 0046's teardowns (frame, point, object, model, the 9
    instance words `+0x0` / `+0xC` / `+0x10` of the 3 LODs). Against the run without rollbacks (P85, same search) the owners of
    the extra draws' blocks are named, and an L1 line on a torn-down instance says its release didn't take;
  - the checksum log gets `RD frame tag live|rerun site model object` for every render data store and `RT frame point object
    model e0 .. e8` for every render data 0046 tears down;
  - every 600 frames: "0046: ...; 0047: RD lines N, RT lines M (torn down kept for the reference search K)" and "0047: draw
    records' reference searches written F (on; words found W, T ms)". `CEMU_SMASH4_DRAWREFS=0`: no search.
- **Expected in the first window:** RD lines from the first render data stored, RT lines from the first teardown (P82: 251); the
  draw records and searches start at 1202 (not in the first window).

Checked here: 0001 - 0047 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 270 of 270 sites in the vanilla
executable and `exe_v46z_gkb21_cem16` (0047 adds none); `cemu/tests/rollback_store_test.cpp` (0047: a uniform block taken as a
target once, with its first label, a block of size 0 not; one pass finding a word pointing into a block and one at a range's
object, the word just past a block not, the cap; the file's header, T line, L1 lines for a block and a torn-down instance still
referenced, the L2 line for the 0x200 bytes below an L1 word; no file with `CEMU_SMASH4_DRAWREFS=0`) passes, also with
AddressSanitizer and UBSan. **Built** with MSVC on Actions: run 47035334576 (commit a1a7863; every step passed; no warning in
`Smash4Probe.cpp`). Run 41: see the next section.

## The forgotten instances taken out of the scenes (0048)

Phase 2, run 41 (`docs/rollback-netplay.md`, "Phase 2 results: run 41"): P84 (every 4th frame, 0046 on, the owners searched for)
against P85 (the same tape without rollbacks, the same search). The user sent the files without comments.

- **The same extra draws.** Aligned against P85 (the draws' slots, sizes and call stacks; P85's scratch blocks sit elsewhere, so
  addresses aren't compared), P84 has 39 / 103 extra draws at 1202 / 2402, P79's numbers, every one NU's command manager's through
  the same call chain (`0x036ED4E0` -> `0x036ED2C0` (a list of draw packets, vt +0xC) -> `0x037174EC` -> the draw); at 3602 761
  against 251. Per window P84 drew 132225 / 149859 / 165862 / 182675 / 220900 / 236971, P85 131499 / 136994 / 137917 / 138996 / 149050.
- **The uniform blocks' first-level owners are the command buffer.** Every `v7` block, extra or not, P84's or P85's, has its 24
  L1 words (the cap) in one 4 MiB block of the root heap (`0x111C6E00`, right below the command manager's thread `0x115C6E20`): the
  GPU commands that bind it, in pairs 0x24 / 0x6C apart. The scan reached the cap there, so no other owner of a uniform block is
  named, in either run; comparing the two runs' second-level owners shows nothing.
- **The torn-down instances are still in NU's scenes.** The instances 0046 tore down (the RT lines' LOD 0 word: `0x4173D440` -
  `0x417C8C40`; only LOD 0 is set) are pointed at from the rendering area, among others by `0x3B0B0778` - `0x3B0B0970` (10 of them at
  1202, 28 at 2402): 12-byte list nodes `{prev, next, instance}` linked to their neighbours (L2: `0x3B0B057C` -> `0x3B0B0584`,
  `0x3B0B0584` -> `0x3B0B0578`). The extra draws' `v7` blocks lie right behind torn-down instances (`0x4175F8C0` -> `0x41761400`,
  `0x4178ABC0` -> `0x4178C700`, `0x417A76C0` -> `0x417A9200`: 0x1B40 on; `0x4176E640` -> `0x41770200`, `0x417C8C40` -> `0x417CA800`:
  0x1BC0), 9 blocks at 1202 for 10 listed instances, 22 at 2402 for 28.
- **How the game takes them out.** It shows a model by putting its render data's instances in NU's scenes (`0x03424898` calls
  `0x03479300`: op 1 requests) and hides it by queueing their removal (`0x03424954` calls `0x034793F4`: per LOD the instance +0x0,
  [+0x4]'s first word, [+0x8]'s second, +0xC, +0x10, and then the model's +0x6F0: op 2 requests `{2, instance, 3}` to the scene
  manager `[0x10423DD4]`, queued by `0x033412A0` / `0x03340E64` in lists at manager +0x4C). The manager's flush `0x03340B7C` makes
  them: for op 2, if scene k (`[manager + 4 + 4k]`, k = 0 - 2) holds the instance (`0x0334095C`, a walk of the scene's vt +0x74 /
  +0x7C), `scene->vt[0x64](instance)`. The model teardown (`0x0341EE14`, the render data's `0x034786D4`, which deletes each
  instance through its vt +0x14) takes nothing out: it comes after a hide. 0046 tears down render data shown in a frame the restore
  takes back and never hidden, so the scenes keep its deleted instances and draw them from their freed bytes, with one uniform
  block that's never written again. The scenes and their nodes are in the rendering area, outside the snapshot, so a restore
  doesn't take them out either; without 0046 (P79) the instances weren't deleted, but still drawn and never updated.
- **Model `0x13A5C380`'s render data every 20 frames is the game's own:** P85 has the same RD lines (site 2, the copy at
  `0x034222DC`, at 224, 251, 271, 291, 311, then 631, 764, ...): a model object the game reuses, set up from another model when its
  `+0x6E4` is 0 (`0x03422258`).
- **0048** takes them out the way the game does: right before each of 0046's render data teardowns, every instance the hide's
  list names, and the model's own instance `+0x6F0` when the restored model holds another one there (the word as of the point, as
  0046 reads it), is taken out of each scene that holds it (`0x0334095C`, then the scene's vt +0x64); those already in no scene
  (hidden before their teardown, as the game does) are counted. After the restore each one is looked for in the scenes again
  (none should be back). Every 600 frames: "0048: on; instances looked for before 0046's teardowns L, taken out of the scenes T
  (R removals; the model's +0x6F0 M), in no scene already O; looked for again after the restore C, in a scene again B; no scene
  manager N; the scenes hold a / b / c instances" (counted on the game's logic thread; the same line without rollbacks gives the
  baseline sizes). The first 8 instances taken out are logged ("0048: before the restore to ... instance ... taken out of N
  scene(s)"). `CEMU_SMASH4_RB_UNSCENE=0`: off (as 0047). The scene manager's code is checked at start (`0x03479428`,
  `0x0334095C`, `0x03340984` / `0x03340988`, `0x03340CF4`); if it differs, 0048 is off and says so.
- **Expected in the first window:** with rollbacks every 4th frame, the first teardown at 251 (as in P84) takes its instance
  out ("taken out of the scenes" above 0 by frame 600), none in a scene again after the restore; P86's per-window draws and draw
  records at P85's (about 137000 a window, 249 / 224 / 251 records), its refs files with no `L1 ... torn...` line from
  `0x3B0B0xxx`; the scenes' sizes as P87's (no rollbacks).

Checked here: 0001 - 0048 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 285 of 285 sites in the vanilla
executable and `exe_v46z_gkb21_cem16` (0048 adds 15: the scene manager's global in the hide's list, the list's instance words, the
hide's call and its +0x6F0, the flush's lists, scenes and op 2, the holds-it test and its walk); `cemu/tests/rollback_store_test.cpp`
(0048: the hide's instance list from a render data, 0 words left out; the manager's scenes, a missing manager or scene or vtable
giving none; no manager at a teardown counted with no call made; a release and `CEMU_SMASH4_RB_UNSCENE=0` not looked at; nothing
looked for again after a restore without a guest thread; the census not counted off the logic thread) passes, also with
AddressSanitizer and UBSan. The game's calls themselves can't run in the test (no guest thread). **Built** with MSVC on Actions: run
47046374581 (commit 82305c1; every step passed; no warning in `Smash4Probe.cpp`). Run 42: see the next section.

## The buffer cache against memory (0049)

Phase 2, run 42 (`docs/rollback-netplay.md`, "Phase 2 results: run 42"): P86 (every 4th frame) and P88 (every frame), both with
0046 and 0048 on, against P87 (the same tape without rollbacks). The user: "P86: The lingering effects are gone. The color issue
and flickering on effects still happens. The flickering issue seems to have gotten worse (ex. Shield starting effect or dust
flickering). P87: Looks normal. P88: Same as P86 but with worse flickering. Even Mario's fireball flickers now, when it hadn't
been before."

- **0048 works.** Its first window: P86 looked for 13 instances before 0046's teardowns, took 3 out of the scenes (10 were in
  none already), none back after the restore; P88 41 / 20 / 21 / 0. The scenes hold 19 / 128 / 43 instances at 600 in all three
  runs and the same sizes at every window after (12 / 216 / 43 at 7800).
- **The draws are the baseline's.** Per 600 frames P86 drew 131679 / 137050 / 137938 / 139168 / 149146 / 149604, P88 131691 /
  137039 / 137881 / 139075 / 149113 / 149541, P87 131499 / 136994 / 137917 / 138996 / 149050 / 149542 (run 41's P84: up to 236971).
  The draw records at 1202 / 2402 / 3602 have the same draws in the same order as P87's; only their buffers' hashes differ, and a
  record in a run with rollbacks isn't the same rendered frame as the baseline's, so the records can't say which frame flickers.
- **The effect library's frame index keeps step.** Its 3-way index (`0x10455824`, the word after its deferred-free lists' pointer,
  in the FW lines) goes up by exactly one per live frame through the whole battle (frames 5 - 4491) in P86 and P88 as in P87: a
  restore and its re-run leave it where the live run had it. (It is one behind P87's from frame 1, before any rollback, and
  stays so.) So the per-frame GPU buffers aren't picked out of turn after a rollback; what is still open is whether the GPU
  draws them with the bytes in memory.
- **Smash 4's buffer cache is never flushed at a present.** Latte keeps vertex and uniform data in a host buffer cache and reads
  a 1 KiB page from memory again only when its hash is checked: at a new cache node, after `ActiveSettings::FlushGPUCacheOnSwap`
  (a few listed games, not Smash 4), or for the pages a `DCFlushRange` / `DCStoreRangeNoSync` / `GX2Invalidate` (CPU) / 0018's restore
  flush reported, at the GPU thread's next non-incremental draw. A page written without such a report keeps its old bytes on the
  GPU: an older frame's particles or colours. And the effect library's GPU particles (stream-out, 0041) live only in that cache:
  run 42 counted about 17 stream-out writes a frame (10315 a window), none in the effect heap; re-run passes make no draws, so none
  of their stream-out.
- **0049** looks at what the GPU draws. With `CEMU_SMASH4_GPUCHECK=1`, at the end of `LatteBufferCache_Sync` (after the draw's buffers
  are synced and bound), every attribute buffer (the range the draw reaches, as the sync computes it) and uniform block (full-cbank
  shaders) the draw reads in the effect heap or the rendering area (up to 64 KiB) has its pages' memory hashes compared with the
  cache's (`LatteBufferCache_rbStalePages`, a new `BufferCacheNode` method using the cache's own page hash; stream-out pages left
  out); a page that differs is stale. Buffers elsewhere have only their stream-out pages counted (the cache's page flags, nothing
  hashed). `=sync`: the stale pages are uploaded again before the draw, a fix if they are the flicker. Every 600 frames: "0049: GPU
  draws checked D (counted); buffers checked B (not in the cache U); draws with an effect-heap buffer E, with a rendering-area
  buffer R; draws with a stale buffer: effect heap SE, others SR; stale pages P (uploaded again Q); GPU frames G, with a restore GR;
  GPU frames with a stale draw: with a restore FR, others FO; restores so far N; sequence frames S, files written W; draws reading
  stream-out pages O, stream-out writes OW; first stale: ...". `CEMU_SMASH4_GPUSEQ=240-840`: for the GPU frames presented while
  the newest live frame is 240 - 840, `smash4_gpuseq_s1.txt`: per GPU frame, each draw with an effect-heap buffer or stream-out data
  (`d <index> vs <vertex shader hash> ps <pixel shader hash>` and `a / v / p / g<address>+<size>#<memory hash>[!<stale pages>][~<stream-out
  pages>]`), each stream-out write (`o <address>+<size>`), then `F <GPU frame> live <frame> restores <n> [(restore)] draws ... eft ...
  ra ... stale ... pages ... so ... sowrites ... efthash ...`. Frame by frame within a run (an effect draw missing for one frame, a
  buffer's hash going back to an older frame's, a stream-out pair written or drawn out of turn) and against P90 on the same tape.
- **Expected in the first window:** "0049: GPU draws checked" about 130000 (the draws per window), effect-heap draws in the tens of
  thousands, "GPU frames" about 600, "stream-out writes" about 10000 (run 42's count), "restores so far" about 146 (P89) / 585
  (P91) / 0 (P90: no rollback, so 0 by design), "sequence frames" 0 (the window starts at 240 but is written at its end, 840: the
  second window's line says "files written 1"). The stale counts are the finding: above 0 only with rollbacks means a write the
  cache missed (fix: report those pages); 0 in all runs means the GPU draws what memory holds and the difference is in what the game
  wrote (the sequence file then shows which draws change).

Checked here: 0001 - 0049 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp`, `LatteBufferCache.cpp` and `LatteBufferData.cpp` (`-Wall -Wextra`, no warning in the lines 0049
adds); `check_gameplay_sites.py`: 285 of 285 sites in the vanilla executable and `exe_v46z_gkb21_cem16` (0049 adds none: it hooks
only Cemu's code); `cemu/tests/rollback_store_test.cpp` (0049, with the cache stubbed: off without the setting or a session;
buffers outside both regions asked only for stream-out pages, a rendering-area block over 64 KiB checked over its first 64 KiB, an
uncached buffer counted; stale pages counted, named and, with `sync`, asked to be uploaded again; the sequence window opening
after the first GPU frame in range, a draw with no effect buffer left out, the stream-out write line, a restore marked on its GPU
frame, the file written once when the window ends; the log resetting the counts) passes, also with AddressSanitizer and UBSan.
Latte's buffer cache itself can't run in the test (no GPU). **Built** with MSVC on Actions: run 47054626505 (commit d06b33a;
every step passed; no warning in `Smash4Probe.cpp`, `LatteBufferCache.cpp` or `LatteBufferData.cpp`). Run 43: see the next section.

## The last render presented before a rollback (0050)

Phase 2, run 43 (`docs/rollback-netplay.md`, "Phase 2 results: run 43"): P89 (every 4th frame), P90 (no rollback), P91 (every
frame), P92 (every 4th frame, 0049's stale pages uploaded again), all with 0049's check and its GPU frames of live frames 240 - 840.
The user: "In P89 mario's fireball plays its projectile effect playing in the same way it played about 1s after hitting DK, most
effects still flicker and show red, green or blue, the shield effect flickers and colors flash. It seems like the shield flickers
happen frequently, but the other effects seem choppy and possibly replaying in the same path on a delay. I also noticed in P91 many
effects seem less full and end much earlier than usual (ex. DK forward air trail seems to disappear early). P92 didn't seem any
different from P89."

- **The buffer cache isn't it.** Stale pages are normal in Smash 4: P90 (no rollback) has as many stale draws and pages as P89
  (12750 / 16144 "others", 26641 / 34963 pages against P89's 10762 / 13027 a window), and P92 uploaded 3370 / 2802 pages again with
  nothing changed on screen. 0049's check stays off by default.
- **One wrong frame per rollback.** Each GPU frame's effect draws compared with P90's at the same live frame (the effect buffers'
  bytes, in draw order): in P89 the GPU frame a restore falls in differs in 121 of 145 cases, and the three GPU frames after it
  match P90 in 144 / 144 / 143 of 145 (P92 the same: 122 of 147, then 146 / 146 / 145); in P91 (a restore in every GPU frame) 492
  of 585 differ. So everything the game computes is right, and one frame per rollback is drawn wrong.
- **That frame is drawn from the restored memory.** In it the effect draws, their shaders and their buffer addresses are P90's
  (the effect library's three per-frame buffers in turn: 0x47F72xxx, 0x48055xxx, 0x48139xxx), but the bytes in them are the restore
  point's. At live frame 252 (P89's restore at that frame): the particle blocks `0x47F720C0` / `0x47F72180` / `0x47F72000` /
  `0x47F72240` (+0x100, shaders 5092d9 / f9dfbe) hold `caf7` / `5611` / `5227` / `d1a0`, which is what P90 had at those addresses at
  frame 249, three frames earlier, when the same buffer was last used; the uniform block `0x47F72400` (+0xB0) holds bytes that in
  frame 249 were the tail of the block at `0x47F723C0`. Over P89's restore frames 704 effect buffers equal P90's three frames back,
  2971 equal no nearby frame (the restore point's bytes of another layout), and the view block (+0x160) is right: the camera isn't it.
- **Why.** The rollback runs at the step return of frame K (inside its pass) and goes back to save point K - 1 (state after K - 2),
  re-running K - 1 and K without their scene renders (0023). Frame K - 1 was built into display lists in its own pass, and NU's
  command manager calls them and presents it during pass K (0040: one present per scene render made). 0035's wait ends when the
  scene render thread is back at its start event; 0018's drain covers only what has been submitted. So the command manager's calls
  of K - 1's lists and its present often come after the restore, and the GPU draws frame K - 1 from buffers the restore has just
  set back to the state after K - 2, where frame K - 1's buffer (used every third frame) still holds frame K - 4's particles. With
  a rollback every 4th frame that's a flicker of old particles and colours at every 4th frame; with one every frame (P91) every
  frame is drawn from three frames back, so effects look thinner, end early and lag on their path.
- **0050** waits for that present. In `RbBegin`, right after 0035's wait: if a scene render made hasn't been presented (0040's
  credit, `s_rbPresentCredit`, above 0), the logic thread polls every 0.25 ms (other threads run) until the command manager has
  presented it (credit 0), up to `CEMU_SMASH4_RB_PRESENT_WAIT` ms (default 50; `0`: off); 0018's drain later in `RbBegin` then waits
  for the GPU to retire what the present submitted, before 0046's teardowns and the restore change memory. Every 600 frames: "0050:
  the last render's present before a rollback (waited for, up to 50 ms): rollbacks begun B, already presented A, waited W (avg /
  max ms), timed out T, not waited (off) O; the unpresented renders seen 0 / 1 / 2 / 3+: ...".
- **Expected in the first window:** "rollbacks begun" equal to the rollbacks (about 88 in P93's first window, as P89), most of them
  "waited" with 1 unpresented render seen, a few ms each, none timed out; in 0049's GPU frames (P93, P94) the restore frames' effect
  bytes equal P90's at the same live frame, as the other frames' do. If every wait times out, the command
  manager can't present while the logic thread waits, and the next step is to keep the restore from the buffers of the frame not yet
  drawn instead.

Checked here: 0001 - 0050 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 285 of 285 sites in the vanilla
executable and `exe_v46z_gkb21_cem16` (0050 adds none); `cemu/tests/rollback_store_test.cpp` (0050: nothing unpresented, no wait;
one unpresented and never presented here, a 1 ms wait timed out; `CEMU_SMASH4_RB_PRESENT_WAIT=0` and `CEMU_SMASH4_RB_PRESENTS=kick`
not waited; the counts reset by the log) passes, also with AddressSanitizer and UBSan. The command manager itself can't run in the
test (no guest thread). **Built** with MSVC on Actions: run 47061377705 (commit 3870f9f; every step passed; no warning in
`Smash4Probe.cpp`). Run 44: see the next section.

## The effect library's per-frame buffers (0051)

Phase 2, run 44 (`docs/rollback-netplay.md`, "Phase 2 results: run 44"): P93 (every 4th frame), P94 (every frame), both with
0049's GPU frames of live frames 240 - 840, and P95 (every 4th frame, no check), all with 0050's wait. The user: "The effects still
flicker and flash colors, especially after a few seconds in once DK first shields. Effects still replay and end early. I didn't
notice any slowdown, and nothing crashed. P94 looked same as the last rollback each frame test. All tests ran at seemingly full
speed, so P95 did nothing. P93 didn't seem like it fixed anything."

- **0050's premise was wrong.** Its line: P93 "rollbacks begun 91, already presented 90, waited 1 (50.153 ms), timed out 1" and
  148 of 149 in the next window; P94 360 of 361, then 594 of 597; P95 as P93. At almost every rollback the last scene render had
  been presented already, and the few waits (one in each first window, the session's first rollbacks) all ran out. The gameplay checksums still match P1 to frame 3949 in all three. One side effect: P93's effect bytes differ
  from P90's in most frames from the start (P89's matched outside the restore frames), the effects' look after a 50 ms stall drifts;
  0050's wait is off by default now.
- **Which buffers, written by whom.** Run 43's P89 against P90, draw by draw, by the blocks the buffers sit in: the effect draws read
  two rings of three per-frame blocks in the effect heap. The emitters' attribute and uniform blocks are the used blocks of 0xE3800
  at `0x47F71A00` / `0x48055300` / `0x48138C00` (0050 named their insides, `0x47F72xxx` ...); 0033's attribution (every sample,
  frames 233 .. 3233 of P93) has the logic thread write them on its draw side, outside the step (class `d`). The view blocks are the
  used blocks of 0x63C00 at `0x47E45F00` / `0x47EA9C00` / `0x47F0D900`, written by `NU::CommandManager` (class `r`), as is the
  effect renderer's own block `0x47E45A80` (+0x1C8 holds the view ring's current pointer: the byte checks' `0x47e45c49` "first
  `ea9e` re-run `e461`").
- **The restore frame.** In the GPU frame a restore falls in, the emitter draws use exactly P90's addresses for that frame (same
  block, same offsets), but the bytes there are the save point's: 704 buffers equal P90's three frames back (that block's previous
  use), 2944 equal no frame (the save point's bytes under a layout it didn't have); its view blocks hold the right view but sit one
  ring slot on (the command manager's pointer, restored two frames back). The three frames after it match P90 byte for byte. So the
  frame drawn after the restore was recorded, with its emitter data written, before the restore, and the restore put the save
  point's bytes back under it: a flicker of old particles and wrong colours (other bytes read as colour) at each rollback, and with a
  rollback every frame every frame drawn from three frames back.
- **0051** leaves both rings out of the snapshot. They're output only: the GPU alone reads them, and each frame's draw side writes all
  it draws before it records the draw (the allocator's state, in the effect library's objects, still goes back with the rest). At a
  live save, until found, the effect heap's used blocks of each size in `CEMU_SMASH4_RB_EFT_FRAMEBUF` (default `0xE3800,0x63C00`)
  are found, three of a size or none of it, and left out (a new kind, "the effect library's per-frame buffers (0051)"); 0025's check
  ties them to their blocks, and if one changes all go back in and they're looked for again. Just before each restore it also counts
  what `NU::CommandManager` is doing (running, ready, or waiting on which queue from which lr) and which of GX2's per-core command
  buffers hold commands written and not yet submitted (or a display list being written). Every 600 frames: "0051: the effect
  library's per-frame buffers left out (from frame F): N used blocks walked: 3 of 0xe3800 (...), 3 of 0x63c00 (...); restores that
  left them alone R, looks L, found 1, lost 0; just before the restores (R): NU::CommandManager running ..., waiting ... (on ... from
  lr ...); GX2 command buffers holding commands not yet submitted: core 0 ..., core 1 ..., core 2 ...; display lists being written:
  ...". `CEMU_SMASH4_RB_EFT_FRAMEBUF=0` keeps them in the snapshot (the A/B session).
- **Expected in the first window:** the blocks found at the first live save of the match (the line at the session's start, frame
  1 or so), "restores that left them alone" equal to the rollbacks (about 89 in P96 / P99, about 355 in P98), "lost 0"; in 0049's GPU
  frames (P96, P98) the restore frames' effect bytes equal P90's, and P97 (`=0`) shows run 43's pattern again. The command manager
  counts tell whether the frame was waiting in the command manager or already in a GX2 buffer at the restore.

Checked here: 0001 - 0051 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in it); `check_gameplay_sites.py`: 285 of 285 sites in the vanilla
executable and `exe_v46z_gkb21_cem16` (0051 adds none); `cemu/tests/rollback_store_test.cpp` (0051: the effect heap not known yet,
looked for again 60 saves later; three of one size left out, four of another not; not at a re-run pass's save; a restore leaves a
byte inside a block and puts one outside back; 0025 dropping one block puts all back and looks again; `=0` looks for nothing; the
command manager waiting / running, a core's unsubmitted words and another's display list counted; the counts reset by the log)
passes, also with AddressSanitizer and UBSan. The effect library and the command manager themselves can't run in the test.
**Built** with MSVC on Actions: run 47069772681 (commit 91e6c08; every step passed; no warning in `Smash4Probe.cpp`). Run 45: see
the next section.

## The effect library's per-frame buffers by the draws' binds (0052)

Phase 2, run 45 (`docs/rollback-netplay.md`, "Phase 2 results: run 45"): P96 (every 4th frame), P97 (the same with
`CEMU_SMASH4_RB_EFT_FRAMEBUF=0`), P98 (every frame), all three with 0049's GPU frames of live frames 240 - 840, and P99 (every 4th
frame, no check), on the 0051 build.

- **0051 left the wrong set out.** Its line, the same in P96 / P98 / P99 from frame 1: "5166 used blocks walked: 6 of 0xe3800, 3 of
  0x63c00 (0x47e45f00 0x47ea9c00 0x47f0d900)". Six blocks of 0xE3800, not three, so the three-of-a-size rule rejected that size:
  only the view ring left the snapshot (restores that left it alone: 89 / 146 per window in P96, 350 / 583 in P98, 88 / 146 in
  P99), and the emitter ring (`0x47F71A00` / `0x48055300` / `0x48138C00`) still went back with every restore.
- **The GPU frames say the same.** Matched by content against P90 (same tape, no rollback): P96's frames between the restores match
  P90's; its restore frames still have about 2920 emitter buffers whose bytes are no P90 frame's (the save point's bytes under that
  frame's layout), as in P89. P97 (`=0`) drifts in the frames between as well. P98 (a rollback every frame): about 13300 such
  buffers. The other three 0xE3800 blocks are never named in any of run 45's logs (attribution, byte checks, GPU frames): only the
  three above are.
- **What was waiting at the restore.** 0051's counts: at every restore of every session `NU::CommandManager` was waiting on its
  handshake condition (the thread queue `0x39E4096C`, from lr `0x036D512C`), never running or ready, and no core's GX2 command
  buffer held commands written and not yet submitted (no display list being written either). 0018's drain (it waits until GX2's
  retired timestamp reaches the last submitted one; the retired one is written by Latte's end-of-pipe event when it gets there)
  found nothing to wait for ("drained 0 times" in P96, once for 0.2 ms in P98). So the wrong frame isn't in Latte, or in a GX2
  buffer, when the restore runs: its commands go to the GPU after the restore, read the emitter ring then, and find the save point's
  bytes. A wait for Latte to retire everything before the restore can't change that, so 0052 doesn't add one; leaving the ring out
  does.
- **0052** picks the blocks by the draws. At a live save, until found, every used block of the sizes in
  `CEMU_SMASH4_RB_EFT_FRAMEBUF` (default `0xE3800,0x63C00`) becomes a candidate (up to 16), published to `OnGx2Bind`, which counts
  the GX2 attribute-buffer and uniform-block binds that fall in each (and as what: attributes, vertex / pixel / geometry uniforms).
  The words in the effect heap holding a candidate's start are found too (the first three, with the used block each is in), so the
  log says what owns each block. At each live save after that, a candidate the draws have bound leaves the snapshot (the same kind
  as 0051's, tied to its block by 0025's check); a size none of whose blocks were bound in 60 live saves goes out if it has exactly
  three (0051's rule, for a ring bound some other way); a block named by its data address in the setting (a value from
  `0x10000000` up, any size) goes out at once. A candidate whose block header changed before it goes out, or a left-out block
  0025 drops: all go back in and they're looked for again.
- **Log lines.** At the look: "0052: candidates for the effect library's per-frame buffers at frame F: N used blocks walked: 6 of
  0xe3800, 3 of 0x63c00: 0x47f71a00 (0xe3800) kept, binds 0, K words point at it: 0x... (+0x.. in the used block 0x... of 0x...);
  ...". When blocks go out: "0052: effect library per-frame buffers left out of the snapshot at frame F (S live saves after the
  look): ..." with each candidate's binds, kinds and state. Every 600 frames: "0052: GX2 attribute / uniform-block binds in the
  effect heap B, in a candidate C; candidates (S live saves watched): 0x... (0xe3800) left out, binds W (all T) as attributes/vertex
  uniforms; ..." (W this window, T since the look). The `0051:` line still gives the left-out count, the restores and the command
  manager counts.
- **Expected in the first window:** the candidates at frame 1 or so (nine: six of 0xE3800, three of 0x63C00); binds in a candidate
  non-zero; the emitter ring `0x47F71A00` / `0x48055300` / `0x48138C00` left out within the first frames that draw an effect, with
  binds as attributes / uniforms; the other three 0xE3800 blocks either bound too (then they're another ring the draws read, and
  their pointers say whose) or kept with 0 binds; the view ring left out by its binds or after 60 live saves. In 0049's GPU frames
  (P100, P102) the restore frames' emitter bytes should equal P90's; P101 names the emitter ring by address, the same result if
  the binds find it.

Checked here: 0001 - 0052 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed lines); `check_gameplay_sites.py`: 285 of 285 sites
in the vanilla executable and `exe_v46z_gkb21_cem16` (0052 adds none); `cemu/tests/rollback_store_test.cpp` (0052: six blocks of
one size and three of another published as candidates, nothing out before a bind; a pointer to one found with the used block
holding it; three binds through `OnGx2Bind` (attributes, vertex and pixel uniforms) take that ring out at the next live save, a
bind just past a block and one outside the heap count for no candidate; the unbound three of the other size out at the 60th live
save, the unbound blocks of the first size kept; a restore keeps a byte in a block left out and puts one in a block kept back;
0025 dropping one block puts all back and publishes the candidates again; a bound candidate whose header changed: all looked for
again, nothing out; blocks named by address (one of a size not asked for) out at the first live save; the window counts reset by
the log, `=0` looks for nothing) passes, also with AddressSanitizer and UBSan. The effect library and real draws can't run in the
test. **Built** with MSVC on Actions: run 47077685965 (commit 52f1f6c; every step passed; no warning in `Smash4Probe.cpp`). Run 46: see
the next section.

## The effect buffers of the frame drawn after a rollback (0053)

Phase 2, run 46 (`docs/rollback-netplay.md`, "Phase 2 results: run 46"): P100 (every 4th frame), P101 (the same with the emitter
ring named by address), P102 (every frame), all three with 0049's GPU frames of live frames 240 - 840, and P103 (every 4th frame,
no check), on the 0052 build. The user: "P100 fixes the effect issues and they look correct except there's a thin streak after
about 14s, 16s, 25s, and more often at other points that happens occasionally after various actions such as rolling, charging DK
neutral special, doing a throw, dashing, etc, and a large white flash after about 36s." P101 the same (the flash maybe missed),
P102 and P103 like P100.

- **0052 picked the right blocks.** At frame 1, nine candidates: the emitter ring `0x47F71A00` / `0x48055300` / `0x48138C00`
  (each pointed at from the 0x280 block `0x47F71580`, +0x250 / +0x254 / +0x258), a second ring of 0xE3800 `0x4821C900` /
  `0x48300200` / `0x483E3B00` (from the 0x280 block `0x4821C480`, the same offsets), and the view ring `0x47E45F00` / `0x47EA9C00` /
  `0x47F0D900` (from `0x47E45A80`, the same offsets: three objects of one class, one per ring). The emitter ring went out at frames
  25 - 27, at its first binds (20 each, as attributes, vertex and pixel uniforms), the view ring at 27 - 29 (2 binds each, as
  vertex and pixel uniforms; bound, so not by the three-of-a-size rule). The second ring had 0 binds in every window of every
  session: kept. Lost 0 everywhere. P101 had the emitter ring out from frame 2 (named), otherwise the same.
- **The restore frames' rings now match.** Matched by content against P90: P100's restore frames have 43 emitter buffers whose
  bytes are no P90 frame's (run 45's P96: 2920), 5293 equal. P101 and P102 differ from P90 in every frame, restore or not, by
  10 - 50 emitter buffers in the same pattern (480: 46, 540: 17, 840: 49 in both): their particles took another random course from
  the start (the effect library's randomness isn't all in the tape; P100's matched P90's). Against each other, P102 (a rollback every
  frame) matches P101 but for one or two buffers per restore frame.
- **What's left: trail buffers.** Those one or two (P100: 1 - 3 in a restore frame, none between) are attribute buffers (slots 1 -
  4) of 0x80 - 0x780 bytes in small used blocks of the effect heap at `0x49468780` - `0x4946CB00`, the size growing frame by frame
  at one address (`0x4946A580`: 0x100, 0x180 ...): trails (stripes). In the restore frame each is at P90's address for that frame
  but holds the save point's bytes (no P90 frame's, or P90's 2 - 5 frames back). The same mechanism as the rings: written by the
  draw side of the frame recorded before the restore, read by the GPU after it, rewritten by the restore. These look like the thin
  streaks the user saw.
- **The white flash** (about 36 s, P100 only) is past the window of P100's GPU frames (240 - 840); nothing in its log marks it.
  Run 47's GPU frames cover live frames 240 - 2640.
- **0053** keeps what the frame drawn after the restore reads, whatever buffer it is. Every GX2 attribute-buffer and uniform-block
  bind into the effect heap is recorded (the binds of the last two live frames: the list turns over at each live save). Before a
  restore the bytes of those ranges are copied: merged where they overlap, not those already left out (0052's rings), not 0041's
  stream-out data, and only ranges inside a used block of the effect heap. After the restore each range it changed is written back
  when its block is the same one at the restored point (the header's first word, size and type unchanged) or the range lies in
  a free block's data there (allocated after the restored point), and otherwise left as restored (another block is there) and
  counted. The pages written are restored ones, so 0018's flush reports them to the buffer cache and the write watch takes them
  into the next save. At the batch's end (after the re-run passes) the ranges written back are compared again: one a re-run pass's
  draw side rewrote is counted (the GPU may have drawn it by then or not).
- **Log line** every 600 frames: "0053: the pending frame's effect-heap buffers kept across a restore (on): binds recorded B
  (dropped 0); at the restores (R): ranges N (left out already X, stream-out S, not in a used block U), changed by the restore C (D
  bytes) (in the 64 KiB at 0x49460000 xC ...), written back W (the same block W1, free at the restored point W2), left as restored
  L; at the batches' ends (R): written back ones checked K, rewritten by the re-run passes V". `CEMU_SMASH4_RB_EFT_KEEP=count`:
  counted, nothing written back (run 46's behaviour); `=0`: off.
- **About the 24 frames before 0052 takes the emitter ring out:** a block no draw has bound yet isn't read by any recorded frame,
  so a restore then can't put wrong bytes under one; and 0053 keeps whatever the pending frame binds, ring or not, from the first
  frame.
- **Expected in the first window:** binds recorded non-zero (about 60 a frame), ranges at each restore (about 50, most of them
  "left out already"), "changed by the restore" a few per restore in the 64 KiB at `0x49460000`, written back nearly all of them,
  "left as restored" near 0; in P105 (`=count`) the same "changed" counts and nothing written back. In 0049's GPU frames, P104's and
  P106's restore frames should match P107's (the same match without rollbacks) wherever their particles took the same course, and
  the user should see no thin streaks in P104 / P106 while P105 still has them.

Checked here: 0001 - 0053 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra`, no warning in the changed lines); `check_gameplay_sites.py`: 285 of 285 sites
in the vanilla executable and `exe_v46z_gkb21_cem16` (0053 adds none); `cemu/tests/rollback_store_test.cpp` (0053: seven binds
through `OnGx2Bind`, one without a size not recorded; turned over at a live save, not at a re-run pass's; before a real restore,
ranges merged, one in a left-out ring and one in no used block passed over; after it, a range in the same block written back, one
in a block allocated after the restored point (free there) written back with the free block's header untouched, one where another
block was at the restored point left as restored, an unchanged one not counted; a re-run rewrite counted at the batch's end; the
counts reset by the log; `=count` counts and writes nothing; `=0` records nothing) passes, also with AddressSanitizer and UBSan. The
effect library and real draws can't run in the test. **Built** with MSVC on Actions: run 47085432905 (commit 141ffc0; every step
passed; no warning in `Smash4Probe.cpp`). Run 47: see the next section.

## Display lists and the sound stream across deeper rollbacks (0054)

Phase 2, run 48 (`docs/rollback-netplay.md`, "Phase 2 results: run 48"): the first misprediction run, with no new patch. The user
saw nothing wrong in P108, P109 and P111 (misprediction 2, 4 and 2 frames deep); P110 (sync, 4 frames back every 4th frame) had
giant flashes of light, shield effects coming back late, and crashed. The logs:

- **Deeper rollbacks called another frame's display list.** P110 had 113 "Detected error in GPU command buffer" dumps in Cemu's
  log and 16 calls of a display list not starting with a packet (0019's check), every one by `NU::CommandManager` (lr
  `0x032F2338`) right after a restore; then a failed `cemu_assert` on the GPU thread (`Cemu.exe+0x33B1AF`) while re-running 3136 -
  3139, and the abort. P109 (4 frames) had 23 such dumps in its 12 rollbacks; no session going 2 frames back ever had one (runs 45 -
  48). The lists called are pieces of NU's three 512 KiB display-list arenas in the root heap (`0x135D0EE0`, `0x13650F00`,
  `0x136D0F20`, left out of the snapshot since 0021), and the arena of each bad call follows the frame number mod 3 (frames 239, 359,
  815: the first; 699, 843: the second; 271, 283, 487, 631, 775, 823: the third). The draw side builds each frame's draws into the
  arenas in turn; a restore puts the command manager's queue back to the save point, where it still holds pieces of the list built
  just before it. Two frames back, the draw sides since used the other two arenas; three or more back, one of them built into that
  arena again, and the queue's pieces then point into another frame's list: stale draws (the flashes, the old shield effects) and
  garbage commands (the dumps, the crash).
- **The misprediction sessions stopped rolling back at the first music read.** P108 after 61 rollbacks (frame 433), P109 after 12 and
  P111 after 24 (frame 294): "rollback ... skipped: the game issued a file command since the target frame (0033)", then "the window
  ... couldn't be corrected: rollbacks stop". The only file commands in the battle are the sound stream's (`nuscFileAsyncRequest`, 4
  - 5 reads a 600 frames: the music), which 0039 made stop a rollback; in sync mode that only skips one (P110: 5 - 6 a 600 frames),
  but a misprediction window that can't be corrected ends the session's rollbacks, and the window's guessed input stays: P109 and
  P111 left P1's course at frame 294 (the first G mismatch), P108's guess at 432 - 433 happened to change nothing. So run 48's
  "nothing wrong" covers 1 - 3 seconds of rollbacks; the rest of each match ran without any. Netplay can't skip a correction.
- P108 / P109 wrote no `smash4_gpuseq_` file: 0049's window ends when the live frame passes its end, and that frame came from the
  rollback saves, which stopped with the rollbacks.

0054:

- **Display lists kept.** Every display list ended in a session (`GX2EndDisplayList`, its used size, at most 512 KiB) is copied with
  its frame (the copies age out after the ring's length + 3 frames). After a restore to point P (the state after step P - 1), the
  copies of frames P - 2 and P - 1 that differ from memory are written back, in the order they were built, before any other guest
  thread runs (the GPU is drained by then, 0018); the copies of frames P on are dropped, the re-run passes build them again.
  `CEMU_SMASH4_RB_DL_KEEP=count`: compared only; `0`: off.
- **The sound stream waited for, not skipped** (`CEMU_SMASH4_RB_SKIP_STREAM=wait`, the new default). 0039's crash (run 32: a file
  command on a command block that wasn't idle) came from a restore that put the stream's FS state back to a read in flight. Now the
  FS client, command block and result queue the stream thread's file commands use are left out of the snapshot (as OS objects, from
  its first command; logged), so a restore never puts them back, and a rollback first waits (0.25 ms sleeps, at most 100 ms) until
  the stream thread is back in its wait for a request (saved lr `0x03695FC4`: no read in flight or unhandled). If it isn't, the
  rollback is skipped and counted. The rollbacks that go back past the stream's work (0039 would have skipped them) are counted and
  the first few logged. What a restore does to the game's own stream state (if any is in the snapshot) is what run 49 listens for:
  the music skipping, stopping or repeating. `=1`: 0039's rule; `=0`: 0033's.
- **0049's frame window** goes on after rollbacks stop: the live frame is taken at every step's end.
- **Rumble in the HLE census.** The 600-frame "HLE calls (0036)" line gets a "rumble (0054):" part: every HLE function with
  `Motor` in its name (`VPADControlMotor`, `VPADStopMotor`, `WPADControlMotor`, ...) and its calls in the battle, to tell whether
  the battle rumbles at all.
- **Log line** every 600 frames: "0054: display lists ...: ended N (bytes), copies held H; at the restores (R): copies of the 2
  frames before the point F (none at Z restores), the same as memory S, differing D (bytes; of the frame 2 before, 1 before), written
  back W; copies dropped for the re-runs X. The sound stream (...): file commands C, FS objects left out O (outside the snapshot);
  rollbacks waiting for it ... , not idle in time T, rollbacks back past its work B". At depth 2 the differing count should stay 0;
  at depth 4 and 7 it's the fix at work.

Checked here: 0001 - 0054 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++ 13
syntax check of `Smash4Probe.cpp` and `coreinit_FS.cpp` (`-Wall -Wextra`, no warning in the changed lines); 0054 adds no hook site;
`cemu/tests/rollback_store_test.cpp` (0054: lists ended through `OnGpuCommandMemory`, one built again in the same frame replacing
its copy; a restore 4 frames back writes back the two lists whose arenas were built into again, in order, and drops the later
copies; a restore 2 frames back finds them the same; `=count` compares and writes nothing; old copies aged out; `=0` copies
nothing; the stream's FS objects left out inside the snapshot only, each once; its thread idle in its request wait, not in the FS
wait, where the rollback's wait gives up after 100 ms and counts it; `=1` doesn't wait) passes, also with AddressSanitizer and UBSan.
NU's arenas, the command manager and the stream thread can't run in the test. **Built** with MSVC on Actions: run 47133251697
(commit 876e531; every step passed; no warning in `Smash4Probe.cpp` or `coreinit_FS.cpp`). Run 49: `docs/rollback-phase2.md`.

## Display lists kept off the pending frames' lists (0055)

Phase 2, run 49 (`docs/rollback-phase2.md`, "Results: run 49"), with 0054: the music was right in all four sessions (0054's stream
wait works: 0 time-outs, 1 - 4 rollbacks a 600 frames back past the stream's work), P113 (misprediction, 2 frames) looked and
sounded right, P114 (misprediction, 4) ran the whole match. But P112 (sync, 4 frames back every 4th frame), P114 and P115 (sync, 7)
still had occasional flashes, effects popping and late effects (a fireball trailing its path from a moment before), more at 7; P115
also showed the HUD's raw images for a moment (the damage digits' and timer's atlas) and DK somewhat choppy. Cemu's logs: 224, 118
and 288 "Detected error in GPU command buffer" dumps; P113 none. The logs:

- **The bad calls come right after the restore, from the live frame's lists.** Every logged bad call (0019: a display list not
  starting with a packet, all by `NU::CommandManager`, lr `0x032F2338`) was made while the probe's frame was the rollback point's
  p0 - 1: P112's at frames 235, 243, 247, 259, ... (rollbacks back to 236, 244, 248, 260), P115's all at multiples of 4 (its rollbacks
  go back to 1 more); run 48's P110 (no 0054) had the same. The snapshot is taken at the step's return, so a restore resumes
  before the draw side of p0 - 1, and that draw side runs again first. The list called is the live frame K - 1's (the rollback runs
  at the step return of frame K; K - 1's lists, built in its pass, are called by the command manager during pass K, 0050): P112's
  call at `0x136518E0` (0x820 bytes) in the rollback at 239 back to 236 is exactly frame 238's second list (`0x13650F00+0x9E0`,
  `0x136518E0+0x820`, from 0054's log), not frame 235's (`0x13650F00+0xD20`, `0x13651C20+0x200`), whose bytes were there by then.
  The draw side of p0 - 1 = K - d (d frames re-run) builds into the arena of K - 1 whenever d is 1 more than a multiple of 3: 4 and 7
  (the bad sessions), never 2. 0054's write-back of frames p0 - 2 / p0 - 1 wrote p0 - 1's lists into that same arena just before:
  it didn't help and added to it. Just before the restores the command manager waits on its condition (`0x39E4096C`, lr
  `0x036D512C`: 148 of 148 in P112's second window, 0051's count); what it does once woken (by 0019's wake or the draw side's kick)
  includes calling K - 1's lists. 0054's reading (the restored queue holding the save point's pieces) doesn't fit the call seen.
- **Why 0054's counters looked busy:** its copies differed from memory at almost every restore at depth 4 and 7 (about 600 a 600
  frames, 500 - 650 bytes each) and at 170 of 460 at depth 2 (about 86 bytes): the arenas had been built into by the live frames
  since; writing them back was the harm above.
- **P113's stop at 2034:** its window began at frame 2033, and save point 2033 was taken while 0033's attribution sampled (frames
  2030 - 2032, every 600 frames from 230), when no park is tried; the correction ("save point 2033 or 2035 was taken with a render
  thread busy") was skipped and a window that can't be corrected ends the session's rollbacks. So P113's clean result covers frames
  up to 2034 of 8091 (445 rollbacks). Nothing in the game: the harness's own sampling.
- P112's byte-check differences (886 of 886 rollbacks) are the known noise of every sync session with the check on (run 47's P104:
  869 of 869); no G mismatch between a re-run and its first run in any session. The first gameplay
  mismatch with the reference run, at frame 3950 (P115: 4508), is after the match's end (3950: the fighters re-made for the
  victory poses, `docs/rollback-netplay.md`).
- P115's choppy DK isn't slow frames or skipped presents: 16.67 ms frames, one present per scene render (599 of 599 a 600 frames),
  0.64 ms a re-run frame. Most likely the same stale lists (and per-frame data) drawn for K - 1: unconfirmed.

0055:

- **0054's write-back after the restore is gone**, and display lists are copied in live passes only.
- **A re-run pass's lists built elsewhere.** At a rollback (at the step return of frame K) the live lists of frames K - 2 and K - 1
  (0054's copies) are the pending ones. A display list the logic thread begins in a re-run pass (`GX2BeginDisplayList(Ex)`, the draw
  side right after the restore included) whose range overlaps one of them is built into a 512 KiB scratch buffer taken from Cemu's
  own area (0x0E000000; `coreinit_allocFromSysArea`) instead; the game gets the list's size as usual. The arenas are outside the
  snapshot and a re-run pass presents nothing, so nothing reads those lists; the command manager keeps reading K - 1's. A list begun
  with more than 512 KiB is built in place (counted). `CEMU_SMASH4_RB_DL_REDIRECT=0`: off.
- **At the batch's end** the pending lists are compared with their copies and written back where they changed
  (`CEMU_SMASH4_RB_DL_KEEP=on`; `count`: compared only), the first few logged.
- **Misprediction windows start only at a parked save point** (counted as "put off"); the attribution's frames no longer end a
  session's corrections.
- **Log line** every 600 frames: "0055: display lists ended in live passes N (bytes), copies held H; rollbacks R (without pending
  lists Z), pending lists L (frames K - 2 / K - 1); re-run passes' lists begun B, built in the scratch buffer S (on), too big T; the
  command manager's calls during batches: into the pending lists P (a whole one Q), elsewhere E, a whole list a re-run pass built
  R, not a packet X (outside batches Y); at the batches' ends the pending lists as built A, changed C (bytes), written back W;
  misprediction windows put off for an unparked save point M. 0054: the sound stream ...". Run 50 checks: S above 0 at depth 4 and
  7, X 0 (the errors gone), P above 0 (the command manager does call the live lists during batches), R 0 (it never wants a re-run
  pass's list: if it did, the redirect would be wrong and R says so), C 0 (nothing else writes the lists).

What 0055 can't cover: other per-frame data K - 1's draws read (uniform blocks, skinning output) that a re-run rewrites before the
command manager is done (0053 keeps the effect heap's); if flashes stay with X at 0, that is next.

Checked here: 0001 - 0055 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0055: lists copied in live passes only; a rollback at the step return of 14 makes 12's and 13's
lists pending; in a re-run pass a list begun over 12's arena goes to the scratch buffer, one in 11's arena and one bigger than the
buffer stay in place, a list ended in a re-run pass isn't copied, a list begun off the logic thread, with `=0`, or in a live pass
stays in place; the command manager's calls during the batch counted into / outside the pending lists and as not a packet, and
outside batches, a whole pending list and a whole redirected list told apart; at the batch's end a changed pending list written back and the other found as built; `count` compares only; the
log resets the counts; old copies aged out leave nothing pending; `DL_KEEP=0` copies nothing) passes, also with AddressSanitizer
and UBSan. NU's arenas and the command manager can't run in the test. **Built** with MSVC on Actions: run 47145851296 (commit
881adec; every step passed; no warning in `Smash4Probe.cpp` or `GX2_Command.cpp`). Run 50: `docs/rollback-phase2.md`.

## Display-list write-back off, the first batches logged (0056)

**Corrected after run 51** (section 0057 below): the cause given here is wrong. P120 crashed the same way with the write-back off;
the pending lists never changed between their end and the restore (so the game doesn't fill placeholders after the end, as said
below); the bytes 0055 wrote back at the batch's end were changes made *during* the batch, and the crash came 0.9 ms after the
restore, before any batch end. The write-back itself was mostly undoing those changes.

Phase 2, run 50 (`docs/rollback-phase2.md`, "Results: run 50"): P116 (sync, 4 frames back every 4th frame, 0055) froze about 5 s
into the match ("P116 froze entirely after 5s"); P117 - P119 weren't run. The logs:

- **The crash.** 0.9 ms after the restore for the re-run of 560 - 563 (596 pages; the session's frame 559 at that moment), an
  access violation on the GPU thread in Latte's command processor (`Cemu.exe+0x34FE14`, called from `+0x34D59C` / `+0x34E214`),
  reading host memory beyond a table (`0x7FF9A8DF4AA8`; the probe's "guest 0x3AE54AA8" is that address minus the guest base, not a
  guest read); unhandled at frame 561, then heap corruption on the CPU thread and a third host thread's fault reading 0x48: the
  freeze. No "Detected error in GPU command buffer" dump before it (P112, run 49, had 224 in a match).
- **What the GPU read.** The crash dump (`P116_smash4_crash_s1_f559.dmp`) holds the memory around the registers: RBX pointed at
  `0x136D1E84` in NU's third arena (R12 its start, `0x136D0F20`), the payload of a SET_RESOURCE packet (`0xC0076D00`) whose seven
  words were all `0xCAFEBEEF`; the packets around it carry real buffer addresses (`0x000008D5 0x48EDC040 ...`,
  `0x000007F5 0x4813A000 ...`). The game builds these packets with a placeholder and fills them in after `GX2EndDisplayList`;
  a resource slot of 0xCAFEBEEF sends Latte past its tables.
- **How the placeholders got there.** 0054's copies are taken at the list's end, and 0055 wrote them back over the pending lists
  wherever they differed at every batch's end: "0x136D1960+0x820 of frame 238 (64 bytes differed)", "0x135D1D20+0xAC0 of frame 242
  (64 bytes)", ... (two packets' worth of filled-in words) and the list at `0x0E206260` (0x120 bytes, in Cemu's own area, every
  frame: 144 - 164 bytes against K - 2's copy, 6 - 9 against K - 1's). Each write-back put placeholders back into a list the command
  manager still called (wrong, see above). That P116's crash came from this write-back (and not the redirect, which only moves a re-run pass's own list
  bytes into the scratch buffer and can't put placeholders into an arena) is the reading of the dump and the code; which batch wrote
  the placeholders the GPU then read isn't in the logs (the batch-end lines stop after 8).
- 0054's write-back after the restore (run 49) wrote the same kind of end-time copies; some of run 49's bad calls and flashes may
  have been that too (unconfirmed).

0056:

- **`CEMU_SMASH4_RB_DL_KEEP` defaults to `count`**: the pending lists are compared at the batch's end, nothing is written back.
- **The comparison uses the lists' bytes just before the restore** (as the game left them), not the end-time copies; `=on` writes
  those back (a list the re-runs changed goes back to what the command manager had). Lists that changed since their end are counted
  ("changed since they ended"); a list pending twice at one address (`0x0E206260`, built every frame) is taken once.
- **The first 12 batches** of a session get a line each: "0056: the batch P .. K: pending lists (address, size, frame, changed since
  its end); re-run lists begun B, in the scratch buffer S; the command manager's calls during it: into the pending lists, a whole one,
  elsewhere, a whole list a re-run pass built, not a packet; pending lists changed during it". A crash in the first seconds still
  leaves them.
- **The threads ending display lists** are named once per (thread, address) pair, up to 12 ("0056: display list ... ended by thread
  ..."): which thread builds the list at `0x0E206260`.
- The redirect (0055) stays on.

Checked here: 0001 - 0056 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0056: a list changed after its end is kept as it is at the batch's end, not put back to the
end-time copy; one changed during the batch goes back (with `=on`) to its bytes before the restore; a list pending twice at one
address is taken once; the first batch logged; the builders named once each) passes, also with AddressSanitizer and UBSan. Built with MSVC on Actions: run 47153104083 (commit 523115c; every step passed; no warning in the changed files).

## Calls given the pending lists' copies (0057)

Phase 2, run 51 (`docs/rollback-phase2.md`, "Results: run 51"). The user: "P120 crashed." "P121 had all of the previous flashing and
effect issues aside from the UI issue. It froze after about 50s after mario threw a fireball. P122 ran fine." P123 wasn't run.

- **P120** (0056: write-back off, redirect on, sync 4 frames back every 4th frame) crashed at frame 301 as P116 had at 561: an
  access violation on the GPU thread (`Cemu.exe+0x350D04`), then heap corruption on the CPU thread. Its dump: RBX at guest
  `0x135D2904` (R15 the guest base), a SET_RESOURCE packet (`0xC0076D00`) at `0x135D28FC` in NU's first arena, frame K - 1's (302;
  pending 301 / 302 for the batch 300 - 303), its payload `0xCAFEBEEF`; RDI held the word as read (`0xEFBEFECA`), the read was R9 +
  R14 (`0x40024`): a table indexed by it. P116's dump has the same registers (RDI `0xEFBEFECA`, R14 `0x40024`, RBX in the third arena,
  K - 1's). Both came 0.9 ms after the restore, with the frame counter at p0 - 1: the first re-run draw side, which 4 frames back
  builds into K - 1's arena. The dumped part of 302's list (`0x135D2780` - `0x135D2EE0`) holds four 64-byte blocks of `0xCAFEBEEF`
  (at `0x2900`, `0x2CC0`, `0x2E40`, `0x2EA0`) among blocks holding real resources. The probe's "guest 0xBFCB5A28" is the host
  address minus the guest base cut to 32 bits: no guest address.
- **Its batch lines:** re-run lists begun 12, in the scratch buffer 10 every batch: 4 re-run draw sides (p0 - 1 .. K - 1) build 3
  lists each (the 0x120-byte list at `0x0E206260` and two arena lists); the two built in place are p0's, in the third arena (K - 3's,
  called already), not over a pending list. `0x0E206260` is "changed since its end" in every batch because it is rebuilt at the same
  address every frame (K - 1 over K - 2's). Every list, `0x0E206260` included, is ended by 'Default Core 1' (`0x0E006600`), the logic
  thread. The arena lists of K - 2 and K - 1 never changed between their end and the restore; during the batch K - 1's second list
  changed by 64 bytes (one placeholder block's size) in 6 of the 12 batches logged, K - 2's never.
- **P121** (the same with the redirect off) ran about 50 s with run 49's flashes and effect problems (not the HUD's), 265 "Detected
  error in GPU command buffer" in `log.txt` and 2 - 10 calls a 600 frames that weren't a packet, all during batches; then a
  `std::runtime_error` "Failed to allocate buffer memory for VkBufferChunkedHeap" on the GPU thread and abort() at frame 3137, where
  run 48's P110 (4 frames back, no 0054 - 0056) stopped too. No dump. Its pending lists were the same at every batch's end as before
  the restore (the re-runs rebuild them byte for byte).
- **P122** (mispredict, 2 frames, redirect on) was clean: 699 rollbacks (frames 240 - 4200, the match ends near 3950), no GPU errors,
  no G mismatch before the usual one at 3950; the logged batch-end lines show only `0x0E206260` changed during a batch.

**Reading (not confirmed).** Two ways the placeholders could reach the GPU: (H1) the game fills them after the list's end, and the
redirect sends the re-runs' fills to the scratch buffer; (H2) the game writes the placeholder blocks (and their fills) through its
own pointer into the arena, past GX2's write pointer that the redirect moves, so the first re-run draw side writes blocks into
K - 1's live list while the GPU runs it. H1 doesn't fit the lists being unchanged from their end to the restore (K - 2's would have
been filled by then); H2 fits the timing, the 64-byte changes only with the redirect, and none without it. Either way the command
manager is drawing the live frame's lists from an arena the re-runs are writing: with the redirect only the blocks (crash), without
it the whole list (flashes, bad packets, P121's end).

0057:

- **The command manager's calls get copies** (`CEMU_SMASH4_RB_DL_CALL`, on): at the restore the pending lists' bytes go into a 1 MiB
  ring in Cemu's area, and during the batch a call (not on the logic thread) that lies inside one of them hands the GPU the copy
  (`GX2CallDisplayList`'s indirect buffer, `GX2DirectCallDisplayList`'s submit); the arenas are left to the re-runs. Calls into a
  pending list that run past it keep the arena (counted).
- **`CEMU_SMASH4_RB_DL_REDIRECT=auto`** (the default): 0055's redirect for batches of fewer than 4 frames (P122 as it was), in place
  from 4 (after the batch the arena holds the re-run's lists, as the game's state expects). `1`: always (P120's), `0`: never.
- **The placeholder census:** `0xCAFEBEEF` words in lists as they end (live / re-running), in the pending lists before the restore,
  in what calls hand the GPU (outside / during batches), new in the pending lists at a batch's end; with the redirect, a pending list
  that changed while a redirected re-run list was built (written past the redirect, H2's sign), logged with its first 16 words. The
  first 12 sightings are logged at once; the totals in a `0057:` line every 600 frames, and per batch in the first 12 batch lines.
  Live lists ending with placeholders and calls outside batches handing the GPU none would be H1; no live list with any and pending
  lists changed past the redirect (P127) would be H2.

Checked here: 0001 - 0057 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0057: the copies taken at the restore and handed out for calls inside a pending list during the
batch only, once per call, not for calls past a list's end or outside batches or with `DL_CALL=0`; built in place 4 frames back with
`auto`, redirected 2 frames back and with `1`; placeholder words counted as lists end, before the restore, in calls and new at the
batch's end; a pending list written while a redirected list is built counted) passes, also with AddressSanitizer and UBSan.
Built with MSVC on Actions: run 47212251486 (commit 0c204dc; every step passed; no warning in the changed files; the first build, 47210514171, failed on a cast in `GX2DirectCallDisplayList`, fixed in 0c204dc).

## The effect rings copied (0058)

Phase 2, run 52 (`docs/rollback-phase2.md`, "Results: run 52"). The user: "P124 Didn't crash or freeze, there weren't late effects
or flashing and the timer/damage hud had no issues. There were other effect issues before that got reintroduced like the shield
effect flashing but no lingering effects, but the effects seemed slightly choppy." "P125 had no noticeable issues whatsoever." "P126
was the same as P124." "P127 no crash or flashes, choppy effects, rgb issue on effects sometimes happen occasionally, shield effects
flashing, no lingering effects, no damage hud/timer issues."

- **All four played the whole match:** no crash, no "Detected error in GPU command buffer" in `log.txt`, the first G mismatch at
  the match's end (3949 / 3950, as every run), rollbacks to the end (P124 and P127 886 batches, P125 699, P126 421). 0057's copies
  fixed run 50 / 51's crash and flashes at 4 frames.
- **H1 or H2 (0057's question): H2.** P127 (redirect forced on): in the first 600 frames no list ended live or in a re-run with a
  placeholder word, no call handed the GPU any (outside or during batches, 2760 calls in batches), none in the pending lists before
  the restores; while redirected re-run lists were built, the pending K - 1 list changed 191 times (10457 bytes, 432 placeholder
  words, 16 a time: "pending list 0x13651940+0x820 of frame 238 changed: 64 bytes, the first at +0x4e0; placeholder words 16 (before
  0)"). The game writes its placeholder blocks (and their fills) through its own pointer into the arena, past GX2's write pointer the
  redirect moves; nothing is filled after a list's end. With 0057's copies the GPU never reads them (124 calls given a copy).
- **The effects at 4 frames: the rings (reading, not confirmed).** The effect library's per-frame buffers (0051 / 0052: three
  emitter blocks of `0xE3800` at `0x47F71A00`, `0x48055300`, `0x48138C00`, three view blocks of `0x63C00`) are used in turn by
  frame (P124's 0052 lines: frame 25 binds the first, 26 the second, 27 the third) and left out of the snapshot, like NU's display
  list arenas. A rollback's re-runs (p0 - 1 .. K - 1) write each frame's effect data into its block while the command manager draws
  the pending frames K - 2 and K - 1 from theirs. 2 frames back, the re-runs are K - 2 and K - 1 themselves: each block gets its
  own frame's data again (the same but for the corrected input). 4 frames back the first re-run is K - 4, which uses K - 1's block:
  K - 1 can be drawn with the effect vertices and colours of 3 frames earlier, then K - 1's own come back at its re-run: choppy
  effects, a flashing shield bubble, wrong colours now and then (the view blocks hold the colour / matrix uniforms). 7 frames back
  K - 7 and K - 5 hit K - 1's and K - 2's blocks; 3 frames back none. The binds into the rings scale with frames built, not drawn
  (per 600 frames at frame 1200: P124 54212 binds over 1192 frames built, P125 36593 over 884, P126 38635 over 936: 41 - 46 a
  frame), so they are most likely made by the logic thread into the display lists, not by the command manager.
- 0053's keeps work as before (P124 at frame 3600: 297 ranges written back, 4 left as restored, none rewritten by the re-runs).

0058:

- **The rings copied** (`CEMU_SMASH4_RB_EFT_RINGCOPY`, `auto`: 3 frames back or more; `1` every rollback; `0` off): at the restore
  (the GPU drained by 0018) the six ring blocks (`0x3D5C00` bytes) are copied into a 4 MiB buffer in Cemu's area, each at the same
  offset within 256 bytes, and the GPU's buffer cache is told to read it again. The buffer is taken once, only with 1 MiB of Cemu's
  32 MiB area left after it (else counted as too big and not copied).
- **The pending lists' binds moved:** in 0057's copies of K - 2 and K - 1, every SET_RESOURCE packet (`0xC0076D00` .. `0xC0000000`,
  what `GX2SetAttribBuffer` and the uniform-block binds write) whose address lies in a ring gets the copy's address, so the GPU
  draws the live frames with the effect data they were built with whatever the re-runs write.
- **Other threads' binds moved:** during the batch, a bind into a ring by a thread other than the logic thread is handed the copy
  (`GX2SetAttribBuffer`, `_GX2SubmitUniformBlock`); the logic thread's (live or re-running) keep the ring.
- **Counted** in a `0058:` line every 600 frames: copies, bytes, time per copy, too big; binds into the rings by the logic thread live
  / re-running and by other threads, the ones moved; words moved in the pending lists' copies. If the effects' binds are in the
  lists (the reading above), "words moved" is non-zero in every 4-frame window and "other threads" stays 0.

Checked here: 0001 - 0058 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0058: no copy 2 frames back with `auto`, one 4 frames back and with `1` at 2; the copy's bytes
and 256-byte offsets; the ring binds in the pending lists' copies moved, other binds and the arena's lists not; other threads' binds
moved during the batch only, the logic thread's not; nothing moved outside a batch or with `0`; the counters reset by the 600-frame
line) passes, also with AddressSanitizer and UBSan.
Built with MSVC on Actions: run 47273405389 (commit 9545e79; every step passed; no warning in the changed files).

## Effect copies in corrections, sounds across the batch (0059)

Phase 2, run 53 (`docs/rollback-phase2.md`, "Results: run 53"). The user: "P128 seemed to have no issues except the small effect
issue I just noted. No flashing or streaks or display issues. P129 was seemingly the same as P128. P130 was the same except I heard
the fireball hit sound twice, only that sound specifically played twice. P131 still had DK extremely jittery, he looked "laggy",
garbled hud elements frequently, displaced effects occasionally like the other tests do but seemingly more often, black effects on
dust like the other tests do, effect stretching/long streaks. It didn't crash but unlike the other tests, it didn't run at full
speed; only 55fps normally." The small issue: an effect drawn in a wrong place (DK's back-air trail near the top-left corner,
a second hit ring left of Mario in P129) or black (the dust under Mario landing or rolling, DK dashing or charging) for the first
frame or two after it appears; never without rollbacks.

- **All four played the whole match:** no GPU command error, no crash; the first G mismatch at the match's end (P128, P130, P131
  3950; P129 4520, the menu, as P104); 886 / 699 / 421 / 890 rollbacks. 0058 copied at every 4-frame rollback (P128 91 of the first
  600 frames' rollbacks, 0.18 ms each; 5367 list words moved) and at none in P129 (2 frames).
- **The black dust is 0046's teardowns (by timing).** The match timer counts down from 1:00 at frame 220 (README "timer"), so a
  shot at 0:T is frame 220 + (60 - T) x 60. P128's five black-dust shots (0:23.36, 0:22.50, 0:16.30, 0:14.36, 0:08.96: frames 2418,
  2470, 2842, 2958, 3282) each sit one frame before an RT line (0046 tearing down render data the rollback's window made: 2419,
  2471, 2843, 2959, 3283), with teardowns only about 1 in 18 frames there; the back-air trail (the "4" countdown, about frame 3580)
  has one at 3583. The torn-down render data is the dust's mesh (the byte check's differing blocks at `0x1382C...` name
  `smoke2_O_OBJ`). 0046 runs before the restore; the command manager draws the pending frames K - 2 and K - 1 after it, with the
  instances just released (and possibly their memory reused by the re-run's new ones). P129's misplaced hit ring (0:43.76, frame
  1194) has no teardown near it (the nearest at 1205): there, a correction 2 frames back rewrites the effect ring and the per-emitter
  effect-heap buffers K - 2 binds while K - 2 is drawn, which 0058 didn't cover (it copied nothing under 3 frames).
- **The doubled hit sound (P130):** 0039 / 0040 match a re-run's sound command only against its own frame's recorded list; a
  correction that moves a hit by a frame makes its command in another frame, so it was "let through as different" (P130 5 - 21 per
  600 frames, P129 5 - 18) and played a second time.
- **7 frames back (P131):** a batch takes 14.8 ms on average (restore 2.5, re-run steps 4.6, re-run saves 2.2, the rest - draw
  sides, waits - 5.5) against P128's 10.7 at 4 frames (restore 2.4, steps 3.0, saves 1.3, rest 3.9) and P129's 6.0 at 2. 0058's
  copy is 0.18 ms of the restore, 0057's list copies about 2 KB each (well under 0.1 ms). With every 4th frame rolled back, a 14.8 ms
  batch doesn't fit in the frame it runs in (the live passes wait about 9 ms for the render on average), so that frame misses its
  vsync: 55 fps, and every 4th frame shown twice, which is at least part of DK looking jittery. The garbled HUD (the damage numbers
  as raw blocks) and the stretched effects at 7 frames are not explained: the pending frames are still only K - 2 and K - 1 (NU's
  pipeline, not the rollback's depth), and 0057's copies covered every call into them (195 of 195); what more the command manager
  reads from memory the re-runs rewrite (the rendering area's per-frame data, outside the snapshot) isn't known.

0059:

- **Effect copies in corrections, with the pending frames' effect-heap ranges** (`CEMU_SMASH4_RB_EFT_RINGCOPY=auto`): the copy now
  runs in every correction too, whatever the depth (sync rollbacks under 3 frames still copy nothing), and after the rings it copies
  the effect-heap ranges the pending frames bind (0053's list: binds of the last two live frames inside used blocks, not the rings,
  not stream-out data; their bytes as they are before the restore) into the same buffer (now 4.5 MiB); the binds into them in the
  pending lists' copies and other threads' binds during the batch move to the copy as the rings' do.
- **Sounds across the batch's frames** (`CEMU_SMASH4_RB_SND_WINDOW`, on): at the restore the recorded sound commands of frames
  p0 - 1 .. K (both sides) are counted; a re-run command not in its own frame's list fails while this batch hasn't sent it more often
  than the recorded run did in those frames, and goes through past that count. Sync mode is unchanged (every re-run command fails).
- **RT lines** (one per 0046 teardown, in `smash4_checksums.log`) now end with each LOD instance's vtable and its `+0x14` entry, the
  call the teardown makes on it (`0x034786D4`: `[obj + l * 0x14]`, `+0xC`, `+0x10`, then `0x0340CB3C`, `0x03478668`, `0x034488A8`
  and the free): what deferring the instances' release past the pending frames needs. Not done here: the teardown has to run before
  the restore (the render data lives in the snapshot's heap), and only its effects outside the snapshot (the instances' release in the
  rendering area) could wait for the pending frames.
- **Counted:** a `0059:` line every 600 frames (copies made in corrections, ranges copied and their bytes, no room, other threads'
  binds moved); 0059's sound counts in the sound engine's line (batches counted, failed as moved, past the count).

Checked here: 0001 - 0059 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0059: no copy 2 frames back in sync, one in a correction with the ranges; the ranges' bytes and
offsets; their binds moved in the pending lists' copies and for other threads during the batch only; a sound moved to another of the
batch's frames fails, a second one goes through, a new one goes through, and with the window off it goes through; the counters reset)
passes, also with AddressSanitizer and UBSan.
Built with MSVC on Actions: run 47283083514 (commit 50ac45b; every step passed; no warning in the changed files).

## Torn-down instances released later, a rollback's parts timed (0060)

Phase 2, run 54 (`docs/rollback-phase2.md`, "Results: run 54"). The user: "The double fireball sound is gone from P134. P132 runs
between 54-59fps. All of the tests still have the misplaced effects for one frame. I didn't notice the black dust in P135."

- **All four played to the end:** no crash, no GPU command error (the 24 `GX2RSetAttributeBuffer(): Offset exceeds buffer size`
  lines at the end of every `log.txt` are there in run 53 too, at shutdown); the first G mismatch at the match's end (P132 3949,
  P133 / P135 3950, P134 4502, the menu); 886 / 699 / 421 / 886 rollbacks, the same as run 53's P128 - P130.
- **0059's sound window:** P134 let 47 re-run commands through (P130: 72): 9 of the difference failed as moved within the batch's
  frames (P133: 4), the other 16 weren't sent by P134's re-runs at all. Every command it let through was one the recorded run
  didn't send as often in the batch's frames (counted "past"); sync (P132, P135) is unchanged: all 478 re-run commands failed, none
  let through, none moved. By its rule it only stops a command the batch hasn't sent more often than the recorded run did in
  the batch's frames (every command counts toward that, the ones found in their own frame too), so a second real occurrence still
  goes through; the user heard nothing missing. That nothing real was stopped is not checked beyond that.
- **Misplaced effects:** run 54's shot at 0:25.33 (frame 2300: a white attack trail on the ground left of DK) falls one frame
  before RT lines at 2299 in P132, P133 and P134 (which session it was is not known), each a render data made at 2298 (live), torn
  down before the restore and made again by the re-run in 2298: a model the rollback's window made, like run 53's black dust. Every
  instance in the RT lines is NU's class `0x10207B48`, and only LOD 0's (`[obj + 0]`) is set; its `+0x14` (`0x0370E1DC`) takes one
  off a count at `+0x44` and at 0 deletes it (`0x0370E164`: its parts released, its bytes given back to its allocator `[+0x48]`).
  By timing (not confirmed in memory): the command manager's pending frames (K - 2, K - 1) still draw that instance after the teardown, from bytes the re-run's new
  instance (made in the same frame) or anything else may by then hold: one frame drawn with another instance's matrices (in the
  wrong place) or with garbage (black). P135 (0046 off) still showed misplaced effects to the user, with no teardowns at all: there
  is at least one other cause, not found (as P129's ring in run 53, 11 frames from any teardown).
- **Speed:** P132's batches took 10.95 ms on average (median 10.67, 41 % over 11 ms) against P128's 10.66 (10.38, 34 %): restore
  2.42 against 2.42, re-run steps 3.15 against 3.04, re-run saves 1.33 against 1.30, byte check 0.24 against 0.24, the rest 3.81
  against 3.66. 0059's copy is 0.17 ms of the restore in both (0058 copied the rings at depth 4 already; 0059's ranges are about
  1.8 KB a rollback). P134 against P130 (the same build change, no byte check) shows no cost at all (10.31 against 10.34): P132's
  extra 0.3 ms is run-to-run spread, and sync every 4th frame at 4 deep with the byte check sits right at the edge of the user's
  frame budget (the live frame's pass waits about 9 ms for the render; a median batch over about 10.5 ms starts costing frames).
  Without the byte check: P135 10.43 ms (median 10.26, 27 % over 11 ms), P134 10.31 (10.09, 25 %), P130 10.34 (10.06, 24 %), the
  last two at full speed for the user. 2 frames deep takes 6.5 ms (P133; 6.0 in P129: 0059 copies in every correction now).

0060:

- **Instances released after the pending frames** (`CEMU_SMASH4_RB_RD_DEFER`, frames to wait, 4 by default, at most 60; `0`: as
  before): before 0046 tears down a render data, each of its instances (`+0x0`, `+0xC`, `+0x10` of each LOD) that lies outside the
  snapshot and is of the class above is taken off it (its word zeroed, a snapshot write that 0029's undo and the restore put back),
  so the teardown skips it; it is released the game's way (`vtable + 0x14`, r4 = 3) at the first live save that many frames after
  the rollback's live save, by when the pending frames are drawn. It stays out of the scenes meanwhile (0048 takes it out before
  the teardown as before). Instances in the snapshot or of another class are left to the teardown (counted). The rest of the
  teardown is unchanged: each LOD's `+0x4` / `+0x8` objects (`0x0340CB3C`, `0x0343A9A8`), now in the RT lines as `w0=` .. `w2=`
  and counted, are still released by it; whether those also need to wait is for the RT lines to show.
- **A rollback's parts timed:** each part of the restore (the heap check before it, 0025, 0028's kills, 0046, 0051 / 0021, the GPU
  drain, 0041 / 0053, 0058 / 0059's copies, 0055 / 0057's lists, the pages put back, what follows the restore, the heap check after
  it), the heap check after the batch, the batch's end, and the saves' own work and page copies (live and re-run apart); every heap
  check's time and blocks walked. One `0060:` line every 600 frames.
- **A lighter heap check to choose** (`CEMU_SMASH4_RB_HEAP_CHECK=restore`): only the check before each restore runs; damage a
  batch or a held operation makes is found at the next restore and stops the rollbacks there, and 0024's repair after a restore
  isn't tried (no heap damage at all in the logs of runs 50 - 54, 16 sessions). The default stays as before.
- **Counted:** a `0060 (CEMU_SMASH4_RB_RD_DEFER=...)` line (instances taken off, left to the teardown in the snapshot / of another
  class, released, deleted, at the session's end, the latest frames past due, waiting; render data with `+0x4` / `+0x8` set) and
  the `0060:` timing line, both every 600 frames; the startup `[rb] 0060:` line.

Checked here: 0001 - 0060 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0060: the instances of NU's class outside the snapshot taken off and queued 4 frames on, one of
another class and one in the snapshot left; none due a frame early, both a frame late; with no guest thread they wait, and at the
session's end they're counted as dropped; with the setting 0 nothing is taken off; the `+0x4` / `+0x8` counts; the light heap check
leaves out every check but the one before a restore and still finds damage there; the counters reset) passes, also with
AddressSanitizer and UBSan.
Built with MSVC on Actions: run 47292747784 (commit 0594118; every step passed; no warning in the changed files).

## Misplaced effects found by the logs (0061)

The user: "The misplaced effects are hard to find other than at the specific times because they're only seen for one frame." So
the logs look for them. A one-frame misplaced or black effect, by everything runs 53 and 54 showed, is a draw of the pending frames
(K - 2, K - 1: their display lists built before a restore) that the GPU makes after the restore, reading its buffers from memory
then; a re-run, or a reuse the restore allows (a torn-down instance's bytes, 0046 / 0060), can have written other bytes there. That
can be seen without knowing what the bytes mean: the bytes the GPU reads aren't any the game had there when it made a draw call.

- **`CEMU_SMASH4_FXJUMP=1`** (off by default; on in run 56's bats): every draw call a live pass or another thread makes (not a
  re-run's: those are skipped) records, for each buffer it bound since its last draw call in the effect heap or the rendering area
  (attribute buffers and uniform blocks, up to 64 KiB), the hash of its bytes, keeping the last 4 different builds per address with
  their live frame, and a uniform block's first 0x400 bytes. On Latte's thread, after each draw's buffers are synced (0049's hook,
  now also on for this), each buffer the draw reads there is hashed again; a read of 0058 / 0059's effect copy is mapped back to the
  address it copies (the newest copy's maps are kept past the batch's end, since the GPU draws from it afterwards). Bytes that match
  the newest build are fine, an earlier build is counted, and none of them is a **flag**: within 3 GPU frames of a restore ("after a
  restore") or not ("quiet": the noise, e.g. a game write after its draw call).
- **FJ lines** in `smash4_checksums.log`, at most 200 after restores and 50 quiet ones per 600 frames:
  `FJ <live frame> timer <0:SS.ss> gpu <GPU frame> restore+<GPU frames since it> | quiet rollback <live save> <- <p0> (as its K line) RT <nearest 0046
  teardown> (<frames from it>) [in torn-down instance <address>+<offset> (RT <frame>)] <a|v|p|g><address>+<size> (<owner>) [read
  from the copy <address>] vs <vertex shader hash> ps <pixel shader hash> built at <live frame> [words differing <n>, first at
  +<offset>: built (<4 floats>) drawn (<4 floats>)]`. The timer is the match timer at that live frame (1:00 at frame 220, counting
  down: the frame is the newest live frame when the GPU drew it, so the draw itself can be from up to 2 frames before). The kind:
  `a` attribute buffer, `v` / `p` / `g` vertex / pixel / geometry uniform block. The owner is the block's name as other lines give
  it (the effect heap, the rendering area, a heap block); the shader hashes say which kind of effect it is (the same hashes for the
  same effect across runs).
- **Counted:** a `0061 (CEMU_SMASH4_FXJUMP=...)` line every 600 frames: buffers recorded at draw calls and the time spent there,
  buffers checked on Latte's thread and the time, as built last / an earlier build / flagged after restores and quiet (and in how
  many GPU frames), not recorded, the effect copy's reads (not mapped, shorter than the build), FJ lines and those left out.

What it covers: any effect or model drawn from the effect heap or the rendering area whose buffer bytes, when the GPU reads them,
are none the game had there at a draw call: a torn-down instance's memory reused (run 54's 0:25.33 trail, by its RT line), a
re-run's or a correction's rewrite of buffers the pending frames read that 0058 / 0059's copies don't cover (P129's 1194 ring, by
its timing), a copy holding the wrong bytes.

What it can't catch:
- an effect placed wrongly by the game itself (a re-run's state wrong, so the bytes are built wrong): the bytes match a build;
- reading the bytes of another frame's build at the same address (an earlier build's): counted, not flagged;
- buffers outside the effect heap and the rendering area, textures, uniforms set as registers (shaders without uniform blocks),
  bytes past the first 64 KiB of a buffer, and the GPU particles' stream-out data (kept only on the host);
- a buffer bound once and drawn several times while its bytes change between the draw calls (only fresh binds are recorded);
- Latte's buffer cache: it can draw older bytes than memory holds (a write not flushed): a flag the screen doesn't show, or a
  stale draw this misses;
- positions on screen: the bytes' layout isn't known, so the line gives the first differing 16 bytes as floats (for a model's
  uniform block often part of a matrix), not a screen position; and no effect or emitter name (the shaders and the owner instead).

Checked against the known moments, as far as the logs allow before a run: run 54's 0:25.33 (frame 2300) is one frame after RT lines
at 2299 (P132: the teardown before the rollback whose K line is 2300 <- 2296; P133 / P134 likewise), the instance (`0x417A0440` in P132) and its uniform block (`+0x1B40`) in
the rendering area, so with the meshes released at once (P144, `RB_RD_DEFER=0`) its FJ lines should come at about 2299 - 2301,
restore+0 - 2, "in torn-down instance"; with 0060 on, none there if 0060 fixed it. The back-air trail (about 3580): P132's nearest
teardowns at 3563 and 3575 (rollbacks 3572 <- 3568, 3576 <- 3572, 3580 <- 3576), P128's at 3583. P129's ring (1194): corrections
1190 <- 1188 and 1192 <- 1190 just before it (the same in P133), so the pending frames at 1194 come right after a correction: an FJ
line there would name the effect-heap buffer. `cemu/tests/rollback_store_test.cpp` replays the 2300 case (a block built in 2299 and
2300, a restore, the instance's bytes rewritten: flagged restore+0 with the RT line and the instance named, the built and drawn
floats), an earlier build (not flagged), the copy (as built when it holds the build's bytes, flagged and named when not, a read
outside its maps counted), an unrecorded buffer, a quiet flag 4 frames on, the FJ lines' text, the counters' reset, and off.

Checked here: 0001 - 0061 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); the test
above passes, also with AddressSanitizer and UBSan; no warning in `Smash4Probe.cpp` with GCC's `-Wall -Wextra`.
Built with MSVC on Actions: run 47334258827 (commit 171f2a8; every step passed; no warning in the changed files).

## The detector's noise cut, released instances watched (0062)

Run 56 (`docs/rollback-phase2.md`, "Results: run 56"): the user saw no black dust in P140 - P143 (0060 on) and saw it several
times in P144 (`CEMU_SMASH4_RB_RD_DEFER=0`; re-run to frame 2700). So the black dust is 0046's teardowns releasing the instances
while the pending frames still draw them, and 0060's wait ends it. 0061's FJ lines didn't show that:
- **The same lines with and without the dust.** `FJ 2299 timer 0:25.35 ... restore+3 rollback 2300 <- 2296 RT 2299 (+0)
  a4805xxxx+160 (eft ... [block 0x48055300 ...]) read from the copy ... words differing 80, first at +0x0: built (7.007e-26 1.969e+34
  1.948 6.191) drawn (22.07 3.394 0.6875 1)` stands in P140, P143 and P144 alike (P140 at `0x47f71c00`, the same values). Of the
  rollbacks with a teardown, P144 had a line at 32 of 113 and P140 at 51 of 182 (both 28 %; without a teardown 15 - 16 %).
- **What the flagged bytes are.** The "built" bytes are leftovers (`4.601e-41` = `0x00008042` repeated, huge exponents), the
  "drawn" bytes sane values (a position and a 1). Some effect buffers are filled after their draw call; the graphics side reads
  them later, so it draws the filled bytes, and the hash taken at the draw call can't match. A read as an attribute buffer whose
  record holds a uniform block's bytes (82 of P140's restore lines from the copy; 81 more the other way round) shows the other
  fault: when a ring address came back with another size or kind, the record was reset and the pending frames' builds lost.
- **The rate:** in P141 (2 frames on a wrong guess; many frames far from a rollback) the flags far from one outnumber those right
  after one in most windows of the match (458 to 65 in all), so they don't come from the rollbacks. Before the match every line
  was a 64 KiB rendering-area attribute buffer (probably streaming buffers appended to after the draw call); after it, quiet
  effect-heap uniform blocks.
- **No line in a torn-down instance.** P144's 124 RT lines name instances at `0x4173B6C0 - 0x41782BC0`; no FJ line in any session
  fell in `0x40000000 - 0x42220000` at all (the rendering-area lines were all `0x36xxxxxx - 0x38xxxxxx` attribute buffers). Why,
  not confirmed: a new instance's build at the same address before the GPU drew the pending frames would match it (any of the last
  4 builds counted), the dust's draws may read the instance's bytes unchanged (the dust then coming from another freed object:
  `+0x4` / `+0x8` or a texture), or its reads may not be in the buffers Latte's hook passes (uniforms as registers, textures).

0062 (`CEMU_SMASH4_FXJUMP=1`, on in run 57's play bats):
- **Records keep 6 builds with their size and kind**: a ring address used again with another size or kind no longer resets the
  pending frames' builds. On the GPU side each size the entries have is hashed once (nearly always one) and every entry of that
  size compared.
- **The game's writes after the draw call:** at every live save the bytes each address the last frame's draw calls hashed is
  hashed again; a change since the draw call is kept as an entry "as the game left it". A GPU read that matches one is counted,
  not flagged.
- **The effect heap only** by default; `CEMU_SMASH4_FXJUMP=2` records and checks the rendering area too (0061's scope). No FJ
  line before the match (counted).
- **The released instances watched:** every model instance 0046's teardown releases at a restore (0060 off, or one it leaves) and
  every one 0060 releases later is watched for 8 frames: its first 0x2000 bytes (the instance and the uniform blocks behind it,
  `+0x1B40` / `+0x1BC0`) taken just before the release, and every buffer the GPU reads over them (any kind, recorded or not)
  compared with those bytes. **FR lines** in `smash4_checksums.log`, each instance and buffer once, 100 per 600 frames:
  `FR <live frame> timer <0:SS.ss> gpu <GPU frame> restore+<n> | quiet instance <address> released at <frame> (at a restore, 0046 |
  deferred, 0060) read <a|v|p|g><address>+<size> (+<offset> in it) words changed <n> of <m>[, first at +<offset>: before (<4
  floats>) now (<4 floats>)] vs <vertex shader hash> ps <pixel shader hash>`.
- **Counted:** the 600-frame `0061` line adds reads matching the game's bytes after the draw call, FJ lines before the match, and
  the live saves' second hashes (and their time, and how many changed); a new `0062:` line: instances watched (at a restore / deferred,
  let go early past 64), the GPU's reads of their bytes and how many saw them changed, FR lines.

What it can decide: P147 (0060 off) shows whether the GPU reads a released instance's memory after the release and whether those
bytes changed by then, near the timers the user notes; P145 (0060 on) should show no changed reads before the deferred release.
What it still can't see: textures and objects other than the instances (the `+0x4` / `+0x8` objects the teardown still releases);
uniforms the shaders take as registers; reads Latte's hook doesn't pass (it gives the attribute buffers and the uniform blocks of
shaders that use them); the rendering area's misdraws by default (only the instances are watched there); an effect the game itself
builds in a wrong place; and a game write after the next live save (later than one frame after the draw call: still a flag).

Checked here: 0001 - 0062 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0061's cases with the rendering area on; 0062: a uniform block filled after its draw call,
kept at the live save and then drawn as the game left it; the same address built again as an attribute buffer of another size,
the earlier build still matched, a third set of bytes flagged; the rendering area left alone with `FXJUMP=1`; an instance
released at a restore watched: an unchanged read, a changed read of the same buffer counted without a second line, another
buffer's changed read with its floats, a read past its 0x2000 bytes ignored; a flag before the match counted without a line; the
FR lines' text; the watch let go 8 frames on; deferred watches counted; off) passes, also with AddressSanitizer and UBSan; no
warning in `Smash4Probe.cpp` with GCC's `-Wall -Wextra`.
Built with MSVC on Actions: run 47344583173 (commit 5b3c5e3; every step passed; no warning in the changed files).

## The frame rate, and the draws written (0063)

Run 57 (`docs/rollback-phase2.md`, "Results: run 57"): 4 frames back every 4th frame ran at 57 - 59 live frames a second with or
without 0061's detector (P145 / P148), 2 frames back on wrong guesses at 60.0 (P146). A sync batch took 10.5 ms on average: the
restore 2.4 ms (heap check before it 0.64, 0025's block walk 0.62, pages put back 0.39, copies 0.17) plus heap checks after it
(0.2) and after the batch (0.29), and four re-run passes of about 1.9 ms (the step 0.78, the save 0.33, the draw side the rest).
The draw side waits about 9 ms a frame for the render, so the logic thread's own work is about 7.7 ms a frame and a batch has
about 9 ms of room in its frame. 0062's watch saw no read of a released instance, and 0061's last FJ lines were noise (none near
the back-air trail at 0:04).

0063:
- **Re-run saves merged** (`CEMU_SMASH4_RB_RERUN_SAVES=reach`, the default; `=all` as before). A rollback begins at frame
  `p0`; the next can't go back before `L + every - depth` in sync (`L` the batch's last save, the next rollback at the next
  multiple of `RB_EVERY`, as deep as this one) or `L + RB_GAP` in mispredict. A re-run save before that frame isn't made: its
  pages stay with the write watch and go, with the pre-images of the last save made (the batch's restored point), into that
  save's delta at the batch's next made save; the frames between keep an empty delta and are marked merged. A restore across
  them is whole; one back to a merged frame is refused ("save point N was merged into an earlier one (0063)", counted). In sync
  every 4th frame 4 back, 3 of the 4 re-run saves go (about 0.9 ms a batch by run 57's 0.3 ms a save); in mispredict all but the
  last.
- **0025 reuses 0023's walk.** The heap check before a restore keeps each heap's used blocks and 0025's check right after takes
  them (sorted only if they aren't) instead of walking the chain again (most of its 0.62 ms, not measured yet).
- **Heap checks only before restores** in run 58's play bats (`CEMU_SMASH4_RB_HEAP_CHECK=restore`, 0060): about 0.5 ms a batch.
- **The frame rate in the logs.** Every game present (Latte's thread, after `SwapBuffers`) is timed against the one before; every
  600 frames a line: `0063: presents N (F a second between them), late (over 20 ms after the one before) n (over 25 ms, over
  41.7 ms; within 2 presents of a restore k of the m presents there), the longest; batches by wall time: under 6 ms, 6 - 8,
  8 - 10, 10 - 12, 12 - 16, 16 or more (the longest); re-run saves merged ... into ... made ones (... pages), rollbacks refused for
  a merged save point; 0025's block lists from 0023's walk ..., walked again ...`. At 60 Hz with vsync a late present is a frame
  shown twice (33.3 ms).
- **The models' uniform blocks seen.** Cemu gives a shader whose uniform reads all use fixed offsets (the models') its uniforms in
  the remapped mode, which reads the entries straight from memory at the draw; 0049's hook only passed the blocks of the other
  mode. Now each remapped block is passed too (its start to the end of the last entry read), and while 0062 watches a released
  instance the draw's textures (kind `t`, base address, pitch x height x 4 bytes, at most 4 MiB). So FR lines can appear now.
- **`CEMU_SMASH4_FXJUMP=watch`:** 0062's watch of the released instances without 0061's FJ check (`=1` / `=2` as before).
- **`CEMU_SMASH4_FXDRAWS=from-to[,from-to ...]`** (live frames, up to 4 windows): every GPU draw made while the newest live frame
  is in a window, with a buffer in the effect heap or the rendering area, written to `smash4_fxdraws_s<session>.txt`: `D <live>
  g<GPU frame> r<restores> s<GPU frames since the last restore> vs <hash> ps <hash>`, then per buffer `<a|v|p|g><e|r>[c]<address>
  +<size>#<hash>:<hex>` (`c`: read from 0058 / 0059's copy, the address it copies; the first 0x80 bytes of a uniform block, 0x40 of
  an attribute buffer); 64 MiB at most, a `0063` line every 600 frames. `tools/rollback/compare_fxdraws.py LIVE REF` lists the
  draws of a rollback run that a run without rollbacks (same tape, same windows) didn't make, with the floats each read and the
  nearest reference draw's: the direct check of a misplaced first frame (an emitter's matrix or position in its uniform block).

The effect barrier (Brawlback's `SnapshotExecutionBarrier`: before a restore, wait until the command manager is idle with no
frame queued, drain the GPU, then restore) isn't built. Here the command manager always holds the lists of the two frames before
the rollback when one begins (they are the frames on their way to the screen: 0055 / 0057), and 0050 showed every render was
already presented at rollback begin, so "nothing queued" means letting those two frames be called and presented first: up to two
vsyncs (33 ms) at every rollback, against the 0 - 1 ms the frame has left. At sync every 4th frame that is about 30 fps; with
rollbacks every 5 frames (P146) still well under 60. That contradicts the frame-rate exit condition; the alternative kept is to
make what the pending lists read consistent (0057 - 0059's copies, 0060's deferred release) and find the remaining misplaced
draw with the FXDRAWS comparison. The particles' random course (the effect library's own random state) isn't reseeded yet.

Checked here: 0001 - 0064 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0063: sync every 4th frame 4 back over 8 batches with the re-run saves merged, the state
after each batch the first run's and the mirror equal to memory, the merged frames marked, a rollback back to one refused, one
6 frames back across them whole, `=all` making every save; 0025 taking 0023's walk; FXDRAWS' windows, a draw in and out of
them, its line's text, a texture left out; `FXJUMP=watch` recording nothing; the presents' late counts and the batches' bands;
0064's cases below) passes, also with AddressSanitizer and UBSan; no warning in `Smash4Probe.cpp` with GCC's `-Wall -Wextra`.
`tools/rollback/compare_fxdraws_test.py` passes.
Built with MSVC on Actions: run 47356261085 (commit c2fff3d; every step passed; no warning in the changed files).

## Unattended runs (0064)

The user asked for runs that need nobody at the PC: one file to start, one zip to send. 0064 and run 58's files:
- **The menus replayed** (`CEMU_SMASH4_MENUTAPE=record | replay`, `CEMU_SMASH4_MENUTAPE_FILE`, default `smash4_menutape.bin` in
  the log folder; run 58 uses `menutape_C8.bin`). Outside battle sessions the game's own pad reads (the three sites the input
  tape hooks: VPADRead, KPADReadEx, HPADRead) are recorded, each with the scene and its index among that scene's reads. The scene
  is the object the main loop steps (`[r31 + 0x160]` at the scene-step hook `0x033FA7D4`, with its first word); each change is
  logged (`[auto] scene N: the main loop steps ...`, 300 at most). In replay, a scene's start puts the tape on that scene's first
  recorded read, so a load that takes longer than it did when recorded shifts nothing past the next scene's start; a read with no
  record (another count or kind) is left to the live pads; the counts go in the logs and in `smash4_done.txt`. Battles still
  replay the input tape (`CEMU_SMASH4_TAPE`), so the battle is C8's whatever the menus did.
- **The run's end** (`CEMU_SMASH4_AUTO_EXIT=N`): `smash4_done.txt` in the log folder says `OK` N seconds after the battle session
  ends (`CEMU_SMASH4_AUTO_STOP_FRAME=F`: at the battle's frame F instead), or `FAILED: ...` at once when no battle starts within
  `CEMU_SMASH4_AUTO_START_WAIT` seconds (300) of the game's first scene step, when a second battle starts, or when the first battle
  isn't the input tape's (its G checksum differs from the reference's, or the input tape stops, in its first 60 frames).
- **`smash4_auto.ps1`** (run 58's zip): waits for that file (or Cemu closing, or a time limit), closes Cemu (asked, then forced
  after 20 s), prints the state; finds the game's `cross_f.rpx` in Cemu's `mlc01` folder, its `mlc_path` or its game paths
  (`settings.xml`); zips the run's files. It reads and writes only Cemu's folder and its log folder.
- **`RUN58.bat`** runs P149 - P154 in turn (`call P15x_....bat auto`, Cemu started with `-g <the game>`), records the menus the
  first time (P149 with `record`: the user sets up the match once), keeps each session's `smash4_done.txt` as `P15x_smash4_done.txt`,
  writes `run58_summary.txt`, and zips everything into `Run58_results.zip` next to `Cemu.exe`. If a session's automatic start
  fails, its files are kept as `P15xfailed_...` and the rest of the run asks for the user, session by session, as before.

Not confirmed: that `[r31 + 0x160]` changes once per scene (if it changes every frame, the key falls back to the frame count
since the last change, and longer loads can shift the menu presses: the `[auto] scene` lines say which); that the game's menus
are the same on every boot (a remembered cursor, a save message at another time); `smash4_auto.ps1` hasn't been run here (no
PowerShell in this environment).
Visual checks of whole frames (captured, hashed per region, against the reference) aren't built: they need a readback in the
renderer that can't be tried here, and until the particles' random course is reseeded every frame with particles would differ.
The FXDRAWS comparison checks the draws' bytes instead.

Checked here: the menu tape recorded over two scenes and replayed with a read fewer in the first (the next scene's start puts
it back on its reads), a read past the tape left to the live pads, `smash4_done.txt`'s OK after the session's end, FAILED on a
second battle and on no battle in time (`cemu/tests/rollback_store_test.cpp`).
Built with MSVC on Actions: run 47356261085 (commit c2fff3d; every step passed; no warning in the changed files).

## Where a pass's time goes (0065)

Run 57's sync batches, 4 frames back every 4th frame (P148's 886 `K` / `KT` lines, medians): 10.0 ms a batch, of it the restore
2.26 ms (0060's parts: the heap walk before it 0.73, 0025's ranges 0.63, the pages 0.39, the after-checks 0.5 with
`RB_HEAP_CHECK=on`, the kills, teardowns and copies 0.4), the four re-run steps 2.85 ms, their saves 1.22 ms, and the rest of the
four passes with the other threads about 3.7 ms (`KT`: the logic thread's guest time 7.54 ms in all, the parked render threads'
0.46, the others' 0.54, no guest thread 1.48). 0063 takes off about 2 ms of that (merged re-run saves about 0.9, one heap walk
about 0.6, `RB_HEAP_CHECK=restore` about 0.5): about 8 ms is expected in run 59's P156, against a budget of about 9 ms (the frame's
16.7 ms less the logic thread's own 7.7 ms). Each re-run pass costs about 1.9 ms (`re-run passes 1.87 - 1.94 ms avg`), of which
the step 0.77 and the save 0.32; the other 0.8 isn't broken down by any log yet. 0065:
- **The pass split.** The logic thread's time between consecutive marks: the restore's end, a save done (live and re-run), the
  draw side's wait for the render called and returned (0x033026EC / 0x033026F0), the render kick (0x03302E88), the scene step's
  start (0x033FA7D4) and the step's return (0x033FA7E8), summed by (from, to), live and re-run passes apart, logged every 600
  frames (`0065: the logic thread's time between marks (N marks); live passes; ...; re-run passes; ...`, each pair with its count,
  average and longest). Timestamps only: nothing the game sees changes; the mark count is the counter. A pair across a live /
  re-run change isn't counted.
- **The write watch's buffer.** 0007's `GetWrittenPages` made the caller's vector one entry per page of the range (69,221 for the
  270 MiB snapshot: 0.5 MB zeroed at every save, live and re-run) before `GetWriteWatch` filled it; now a per-thread buffer that
  only grows takes the addresses and only the written ones are appended. Same pages, same order. The write watch itself (about
  0.35 ms a save: `write watch 0.348 - 0.435 ms avg`) is most of a save's cost and stays.

What can't be cut (from the code and the logs):
- **The re-run draw sides.** Run 1 (P2) showed the draw side computes state the next step reads (the stage's moving collision,
  the fighters' joint matrices, the camera; `Smash4Probe.cpp`, "the re-run (0008): whole main-loop passes"), and display lists a
  re-run pass builds are called later by live renders (`calls of lists last built in a re-run pass` 35 - 69 per 600 frames in P148).
  Skipping the draw side, or its GX2 calls, in re-run passes would break both. The split shows how much of the 0.8 ms is the draw
  side and how much is waiting.
- **The re-run steps** (0.71 ms each): the game's own simulation, as in every emulator rollback (GGPO, Brawlback on Dolphin and
  RetroArch's run-ahead all re-run the frames whole; they stay under budget by a cheap state copy, not by skipping frames).
- **The park** (render threads idle at each save): 0.008 - 0.012 ms avg a park in P148, not a cost.

Checked here: 0001 - 0065 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from);
`cemu/tests/rollback_store_test.cpp` (0065's case: the pairs summed live and re-run apart, none across the change or outside a
session, the log clearing them) passes, also with AddressSanitizer. The Windows write-watch change can't be compiled here.
Built with MSVC on Actions: run 47364181515 (commit 482f6da; every step passed; no warning in the changed files).

## Effects from draw side K's block, late presents named (0066)

Run 59 (`docs/rollback-phase2.md`, "Results: run 59"): the gameplay stayed identical to P1 in every session; 0063's cuts took
sync depth 4's batch from 9.97 ms (P157, run 57's costs) to 7.69 ms (P156) median; the misplaced first-frame effects are the stale
ring slot. 0066:
- **The ring shift** (`CEMU_SMASH4_RB_EFT_RINGSHIFT=view` / `all`; off by default). `compare_fxdraws.py P159 P155`: of 13,828 draws
  in the two windows 294 differ, 177 of them in the third GPU frame after a restore: the frame the command manager makes from draw
  side K during the batch. Its effect draws bind the effect library's view ring (`0x47E45F00` / `0x47EA9C00` / `0x47F0D900`, one
  block a frame in address order) through the restored state's block pointer: 4 frames back, (K - 4) mod 3, the block of frame
  K - 1, so an effect new at K is drawn from the view of the frame before. With the setting, another thread's bind into a ring during
  the batch goes to the block of that ring the live draw side bound last before the restore (draw side K's; a block is known only if
  it was bound within 3 frames of K), the offset in the block kept, then to 0058's copy of it. `view`: the view ring only; `all`: the
  emitter rings too (blocks of one size in address order, three a ring). Counted (`0066: other threads' binds into the rings during
  a batch`): moved to draw side K's block, already in it, no live block known; restores, rings known / unknown.
- **The pending ranges as built** (`CEMU_SMASH4_RB_EFT_RANGES_AT=kick`; default `restore`). 0059 copies the effect-heap ranges the
  pending frames bind as they are at the restore, after step K ran on them. At each live render kick (`0x03302E88`, the draw side
  built) the ranges bound since the last live save are copied (merged, at most 4 MiB; the last two kicks kept), and at a restore
  0059's copy takes a range's bytes from the newest kick image that holds all of it. 0053's write-back (what the restored state
  reads) is unchanged. Counted: kick images and their bytes and time, ranges from the newest kick, the one before, neither, and
  those differing from the restore's bytes.
- **Late presents named.** Each present over 25 ms after the one before is queued on Latte's thread with the newest live frame,
  the GPU frames since the last restore and whether 0033's attribution was sampling; the logic thread writes them every 600 frames
  to the checksum log as `LP <frame> <ms> <since restore (99: none near)> <attribution 0 / 1>`, counted in the `0063: presents`
  line (`0066: LP lines N (dropped M)`). Run 59 found a 30 - 61 ms hitch at each of the attribution's repeats (frames 830, 1430,
  ..., 3230) in every session, P155 included; the LP lines say whether the dips the user sees are those.
- **The heap check sampled** (`CEMU_SMASH4_RB_HEAP_CHECK=sample[:N]`, N 2 - 1000, default 8): as `restore`, but 0023's walk before a
  restore runs at every Nth restore only (0025 walks the heaps it needs itself in between, `0063: ... walked again`). Damage is
  found up to N - 1 rollbacks later. The walk was 0.73 ms of run 57's restore. Counted: the walks left out (the `0060:` line's
  `sample:N, skipped M`).

What it doesn't change: the re-run passes' draw sides (0065: 0.63 - 0.73 ms each, state the next step reads), the steps, the saves.

Checked here: 0001 - 0066 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra -Wshadow`: no new warning); `cemu/tests/rollback_store_test.cpp` (0066's case:
the sampled walks finding damage at the next sampled one, an LP line queued and written, other threads' ring binds moved to draw side
K's block's copy and the restored block's without the setting, re-run binds not taken as live, a stale block not used, the kick
image's bytes in 0059's copy) passes, also with AddressSanitizer.
Built with MSVC on Actions: run 47464655577 (commit 363a761; every step passed; no warning in the changed files).

## The ring shift learned, the start-of-match hitch (0067)

Run 60 (`docs/rollback-phase2.md`, "Results: run 60"): the gameplay stayed identical to P1 in every session; 0066's ring shift
moved no bind (`rings known 0`, `no live block known` 248 - 528 a window in P163; P168's `all` knew the emitter rings only), so
the back-air trail was still misplaced; the stutter every 600 frames was 0033's attribution repeat (gone with
`RB_ATTRIB_EVERY=0`: P165 - P167 at a steady 60); the dip at the match's start is the first attribution. 0067:
- **The ring shift's target, learned.** P168's frame 3576 (sync, 4 back every 4th frame; the rollback at 3576 restores the save of
  3572): its effects' view uniform block was `0x47E45F00`, the block of 3572 (the restored point), from 0058's copy, where P155
  (no rollback) read `0x47EA9C00`; its emitter-ring buffers (in the pending lists, 0057's copies) were 3576's own. The logic thread
  never binds the view ring: another thread does, for frame K after K's step return, through the effect library's pointer, which
  the restore has rewound. Now other threads' binds into a ring outside batches are counted by block and by the live render kicks so
  far mod 3; at a restore each ring's target is the block those binds used at the live kick count then (16 binds at least and 4 to 1
  against any other block of the ring, else none: counted as before). The votes are halved every 600 frames and logged
  (`0067: other threads' ring binds outside batches`); the first 12 restores log each ring's votes and choice and the first 12
  batches the binds moved. Still `CEMU_SMASH4_RB_EFT_RINGSHIFT=view` / `all`, off by default until a run shows it right.
- **The first attribution over the regions only** (default; `CEMU_SMASH4_RB_ATTRIB_FIRST=full`: MEM2, MEM1 and the foreground
  bucket, as before). Run 60: 198 ms over frames 230 - 232 (333 write-watch reads), four presents of 41 - 88 ms (`LP 230` - `LP 232`,
  attribution 1) in every session: the 55 fps at the match's start. Pages outside the snapshot's regions only feed the "outside the
  snapshot" log; the ranges it leaves out (79 at the first) all come from the regions. The repeats over the regions took 45 - 48 ms.
- **No attribution repeats by default** (`CEMU_SMASH4_RB_ATTRIB_EVERY=600`: as before). They found 3 - 11 new ranges each; P165 - P167
  ran without them with the gameplay identical to P1 and nothing seen wrong.
- **The heap check before each restore only, by default** (`CEMU_SMASH4_RB_HEAP_CHECK=on` / `1`: around restores, after batches and
  held operations, as before). Runs 58 - 60 played with it. 0066's `sample` saved nothing: with the walk before the restore left out,
  0025 walks the heaps itself (P164: heap check 0.11 ms + 0025's ranges 1.06 ms, against 0.83 + 0.37 in P163).
- `CEMU_SMASH4_RB_EFT_RANGES_AT=kick` stays off: run 60's kick images never differed from the restore's bytes (0 of 615 - 3224 ranges a
  window), so it changes nothing.

Checked here: 0001 - 0067 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra -Wshadow`: no new warning); `cemu/tests/rollback_store_test.cpp` (0067: the votes
from other threads' binds by live kicks, none from the logic thread or during a batch, the target from them, an unclear vote left
unknown, the votes halved by the log; the first attribution over the regions, `full` over the three areas) passes, also with
AddressSanitizer.

Built with MSVC on Actions: run 47480066294 (commit f429579; every step passed; no warning in the changed files). The
artifact's `bats-included.txt` lists P169 - P174 and `built-from-commit.txt` says f429579.

## The ring shift one kick ahead (0068)

Run 61 (`docs/rollback-phase2.md`, "Results: run 61"): the gameplay stayed identical to P1 in every session and the frame rate is
solved (P171 - P174 at 60 from the match's start: the first attribution over the regions took 38 - 51 ms, one present of 35 - 39 ms
at 232; P172's attribution in the countdown gave a very short stutter there and 60 after). The first-frame effects were still off.
0067 learned the view ring cleanly (each block bound at one live kick count mod 3 only) and every batch's binds were "in the block
already". P169 against P170 (the same build without rollbacks): in every frame drawn during a batch (22 of 22, 110 draws) the effects
bound the view block of the frame drawn before it, P170 the next block (3574: `0x47F0D900`, 3573's view bytes, against
`0x47E45F00`); every other frame matched, and the same frames' emitter buffers were their own. The thread that binds the view ring
draws frame f after the live kick of f + 1, so the votes at kick count k are frame k - 1's block. Frame K, drawn during the batch,
comes before kick K + 1, so the block for it is the one voted at K + 1, not at K: 0067 took K - 1's, which at depth 4 is also the
restored pointer's (K - 4 = K - 1 mod 3), hence "in the block already" and run 60's reading. 0068:
- **The shift one kick ahead**: `CEMU_SMASH4_RB_EFT_RINGSHIFT=view` / `all` moves the batch's other-thread binds into the ring to the
  block voted at (the live kick count + `CEMU_SMASH4_RB_EFT_RINGSHIFT_LEAD`) mod 3; the lead defaults to 1 (0: 0067's choice). Only
  the key changes: no new cost, and corrections (mispredict) take the same path. The restore's log shows `lead` and `key`; the first
  12 batches' logs add the first moved bind (`0068: the first 0x... -> 0x...`, the ring address before 0058's copy move). Still off
  by default until run 62 shows it right.
- Nothing else changes: the speed settings (`RB_RERUN_SAVES=reach`, `RB_HEAP_CHECK=restore`, `RB_ATTRIB_FIRST=regions`,
  `RB_ATTRIB_EVERY=0`) were already the defaults in 0067; `CEMU_SMASH4_RB_ATTRIB_AT` stays.
- Still a hypothesis: that 0058's copy of the chosen block, made at the restore, holds frame K's whole view (P175's moved draws'
  bytes against P176's show it).

Checked here: 0001 - 0068 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra -Wshadow`: no new warning); `cemu/tests/rollback_store_test.cpp` (0068: lead 0
keeps 0067's block, lead 1 moves the bind to the next kick count's block with the first move logged, a bind already in the target
left) passes, also with AddressSanitizer.

Built with MSVC on Actions: run 47484947878 (commit dc4aeba; every step passed; no warning in the changed files). The
artifact's `bats-included.txt` lists P175 - P179 and `built-from-commit.txt` says dc4aeba.

## The view as the bind finds it (0069)

Run 62 (`docs/rollback-phase2.md`, "Results: run 62"): the gameplay stayed identical to P1; 0068 moved the batch's view binds one
block ahead (4 a batch, 2,662 in the session) and the first-frame effects were still off. P175 against P176 (the same build without
rollbacks): the frames not drawn during a batch read P176's view bytes for the same frame; every frame drawn during a batch read
0058's copy of the chosen block, whose bytes are frame K - 3's view (3578 read 3575's three views; 9 of 13 shown so, the other 4 with no
effect draws three frames before in the windows). Run 61's were K - 1's. Both are the chosen block as it was at the restore. The
view ring is written by the render thread that binds it (the attribution's other-thread writes into each view block), when it draws
the frame, after the next live kick: at the restore frame K's view is in no block, so a copy made there can't hold it whichever block
is chosen. During the batch that thread writes K's view, binds it, and 0058 moved the bind to the older copy. 0069:
- **The view copied at the bind** (`CEMU_SMASH4_RB_EFT_VIEWBIND=fresh`): another thread's uniform-block bind into the view ring (the
  0x63C00 blocks) during a batch gets a copy of the bytes as the bind finds them, made there, in the last 64 KiB of 0058's buffer
  (kept from 0059's ranges when fresh is on): one per address and bytes (the same view bound again reuses it), the ring's own
  address when there's no room. The copies stay until the next restore (the GPU is drained there) and are mapped back to the ring in
  fxdraws (0063) and 0061's check. `BindAddress` takes the bind's size (the uniform blocks give it; attribute buffers don't and keep
  0058's copy). No ring shift is needed with it.
- **Or left on the ring** (`ring`): the bind isn't moved at all (no shift, no copy); the GPU reads the ring, which the render thread
  has just written and the re-runs don't write.
- `copy` (the default until run 63 shows one right): 0058 / 0066 - 0068 as before.
- **Logged**: the first 12 batches (with `VIEWBIND` or `RINGSHIFT` set) their first view bind's hashes in fxdraws' form (the ring's
  bytes, 0058's copy of the address, the shifted block's copy) and the fresh copies whose ring bytes changed after the bind (written
  after it); the session end counts fresh copies, reuses, no room, binds left on the ring, copies changed after the bind.
- Cost: one copy of 0x100 - 0x160 bytes per new view in the batch's drawn frame (a few a batch).

Checked here: 0001 - 0069 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++
syntax check of `Smash4Probe.cpp` and `GX2_shader_legacy.cpp` (`-Wall -Wextra -Wshadow`: no new warning);
`cemu/tests/rollback_store_test.cpp` (0069: fresh copies the bytes as the bind finds them into the fresh area, reuses the same
bytes, copies again when they change, maps the copy back for fxdraws, leaves a bind without a size and the emitter ring to 0058's
copy, counts the copies changed after the bind and logs the hashes; ring leaves the bind on the ring; copy as before) passes, also
with AddressSanitizer.

Built with MSVC on Actions: run 47488117281 (commit 4600281; every step passed; no warning in the changed files). The
artifact's `bats-included.txt` lists P180 - P184 and `built-from-commit.txt` says 4600281.

## The final defaults (0070)

Run 63 (`docs/rollback-phase2.md`, "Results: run 63"): `RB_EFT_VIEWBIND=fresh` fixed the first-frame effects. Every view buffer
of every frame drawn during a batch in P180 had the bytes of P181 (no rollbacks) for the same frame (41 of 41 in 12 frames, 149
draws; run 62: 0 of 13), no fresh copy was ever written again after its bind (0 of 1,339), none lacked room, and the user saw no
misplaced effect in P180, P182 (mispredict 4) or P183 (mispredict 2), at 60 fps; the gameplay matched P1 in all five sessions. P184
(`ring`) drew the same bytes with a few more single late presents (13 against 7; its batches no slower). 0070:
- `CEMU_SMASH4_RB_EFT_VIEWBIND` defaults to `fresh` (`copy`: 0058 / 0066 - 0068's way; `ring`: P184's).
- The ring shift (0066 - 0068, `CEMU_SMASH4_RB_EFT_RINGSHIFT`) stays off: with `fresh` the view binds never reach it, and no block's
  copy can hold the drawn frame's view (run 62).
- Three diagnostics every phase 2 test since run 54 turned off are off by default: `CEMU_SMASH4_RB_CHECK` (the sync test's byte
  check), `CEMU_SMASH4_DRAWTRACK` (0045's draw hashing), `CEMU_SMASH4_DRAWREFS` (0047's refs file); `=1` brings each back.

**Phase 2's final settings** (runs 55 - 63's switches; everything else as in the table below):

| Setting | Default | Since | Why |
|---|---|---|---|
| `CEMU_SMASH4_RB_EFT_VIEWBIND` | `fresh` | 0069 / 0070 | the misplaced first frames (run 63) |
| `CEMU_SMASH4_RB_EFT_RINGSHIFT`, `_LEAD` | off, lead 1 | 0066 - 0068 | superseded by `fresh`; kept for diagnosis |
| `CEMU_SMASH4_RB_EFT_RANGES_AT` | `restore` | 0066 | `kick` changed nothing (run 60) |
| `CEMU_SMASH4_RB_EFT_RINGCOPY` | `auto` (3+ frames back, every correction) | 0058 / 0059 | crashes, flashes, choppy effects (runs 52 - 54) |
| `CEMU_SMASH4_RB_RD_DEFER` | 4 | 0060 | the black dust (run 56) |
| `CEMU_SMASH4_RB_SND_WINDOW` | on | 0059 | a sound twice in a correction (run 54) |
| `CEMU_SMASH4_RB_DL_CALL`, `_DL_REDIRECT`, `_DL_KEEP` | on, on (0135; `auto` until 0134), `count` | 0055 - 0057, 0135 | the display lists at depth 4 (runs 49 - 52); run 76's fighters a frame behind after the 4-frame batches |
| `CEMU_SMASH4_RB_SKIP_STREAM` | `wait` | 0054 | corrections past the music's reads (run 49) |
| `CEMU_SMASH4_RB_RERUN_SAVES` | `reach` | 0063 | the batch's time (run 57) |
| `CEMU_SMASH4_RB_HEAP_CHECK` | `restore` | 0067 (0066's `sample` saved nothing) | the batch's time |
| `CEMU_SMASH4_RB_ATTRIB_FIRST`, `_ATTRIB_EVERY`, `_ATTRIB_AT` | `regions`, 0 (no repeats), 230 | 0067 | the start-of-match dip, the 600-frame stutter (runs 60, 61) |
| `CEMU_SMASH4_RB_PRESENT_WAIT` | off | 0050 | never helped |
| `CEMU_SMASH4_FXJUMP` | off (`watch` for tests) | 0061 / 0062 | its detector was noise |
| `CEMU_SMASH4_FXDRAWS` | unset | 0063 | a diagnostic (the draws of chosen frames, with their bytes) |
| `CEMU_SMASH4_RB_CHECK`, `CEMU_SMASH4_DRAWTRACK`, `CEMU_SMASH4_DRAWREFS` | off | 0070 | diagnostics, off in every test since run 54 |
| `CEMU_SMASH4_MENUTAPE`, `AUTO_EXIT`, `AUTO_START_WAIT`, `AUTO_STOP_FRAME` | unset | 0064 | unattended test runs |
| the rollback depth | 4 at most | run 53 | 7 frames back takes ~15 ms a batch |

Checked here: 0001 - 0070 apply at `29f2f1f` with the workflow's loop (the result is the tree the patches were made from); g++
syntax check of `Smash4Probe.cpp` (`-Wall -Wextra -Wshadow`: no new warning); `cemu/tests/rollback_store_test.cpp` (0070: the
settings read with nothing set give `fresh`, the byte check, draw tracking and the refs file off; `copy`, `ring`, `fresh` and `=1`
read back) passes, also with AddressSanitizer.

Built with MSVC on Actions: run 47493246747 (commit 6e1cd6c; every step passed; no warning in the changed files). The
artifact's `bats-included.txt` lists P185 - P187 and `built-from-commit.txt` says 6e1cd6c.

## Where phase 2 stands (after run 57)

Run 47 (`docs/rollback-netplay.md`, "Phase 2 results: run 47" and "Phase 2 milestone"): with 0001 - 0053, sync rollbacks two
frames deep, every 4th frame (P104) and every frame (P106), keep the match's gameplay identical to the run without rollbacks and
look right: no effect problems, no streaks, no flash, sound right, full speed. P105 (0053 only counting) still showed the streaks
and the flash, and 0053's counts match: every range the restores changed (52 - 202 a window in P104, all in the 64 KiB at
`0x49460000` / `0x49470000`) written back, none left as restored, none rewritten by the re-run passes.

**Recommended configuration for play** (everything not listed at its default):

| Setting | Value | Why |
|---|---|---|
| `CEMU_SMASH4_RB_EFFECTS` | `rewind` (default) | the effects go back with the snapshot |
| `CEMU_SMASH4_RB_EFT_FRAMEBUF`, `CEMU_SMASH4_RB_EFT_KEEP` | default (on) | 0052 / 0053: the effect rings out of the snapshot, the next frame's effect buffers kept |
| `CEMU_SMASH4_RB_SO_KEEP`, `RB_SO_SCRUB`, `RB_FX_ORPHAN`, `RB_TD_RETAG`, `RB_TD_REMAKE`, `RB_ORPHANS`, `RB_UNSCENE`, `RB_KILL`, `RB_GPU_FLUSH` | default (on) | the effect and render fixes of 0018 - 0048 |
| `CEMU_SMASH4_DRAWTRACK` | `0` (the default since 0070) | 0045's draw hashing: a diagnostic |
| `CEMU_SMASH4_RB_CHECK` | `0` (the default since 0070) | the sync test's byte check (0.24 ms a rollback in run 54, enough to tip 4 frames back every 4th frame under 60 fps); `1` for tests |
| `CEMU_SMASH4_GPUCHECK`, `GPUSEQ`, `DRAWREC`, `DRAWREFS`, `FXDUMP`, `FXWORDS`, `GAMEPLAY_VALUES` | unset | diagnostics |
| `CEMU_SMASH4_FXJUMP` | unset (off); `watch` in tests | 0061 / 0062's detector (`1` the effect heap and the released instances, `2` the rendering area too) was noise in run 57; `watch` keeps only 0062's watch of the released instances (0063) |
| `CEMU_SMASH4_FXDRAWS` | unset | 0063: every draw of chosen live frames written with its bytes (a diagnostic) |
| `CEMU_SMASH4_RB_RERUN_SAVES` | default (`reach`) | 0063: re-run saves no later rollback lands on merged (`all`: every one made, run 57's cost) |
| `CEMU_SMASH4_MENUTAPE`, `CEMU_SMASH4_AUTO_EXIT`, `AUTO_START_WAIT`, `AUTO_STOP_FRAME` | unset | 0064: unattended test runs |
| `CEMU_SMASH4_RB_PRESENT_WAIT` | unset (off) | 0050's wait never helped |
| `CEMU_SMASH4_RB_DL_KEEP`, `CEMU_SMASH4_RB_DL_REDIRECT`, `CEMU_SMASH4_RB_DL_CALL`, `CEMU_SMASH4_RB_EFT_RINGCOPY`, `CEMU_SMASH4_RB_SND_WINDOW`, `CEMU_SMASH4_RB_SKIP_STREAM`, `CEMU_SMASH4_RB_RD_DEFER` | default (`count`, `auto`, on, `auto`, on, `wait`, 4) | 0054 - 0060: needed 3+ frames back and for corrections (run 49: the stream wait works; run 51: 2 frames back clean with the redirect, 4 frames back crashed with it and without it; run 52: 0057's copies end the crashes and flashes at 4 frames, the effects stay choppy; run 53: 0058 ends the choppiness; run 54: 0059 ends the doubled sound; run 56: 0060 ends the black dust, P144 with `RB_RD_DEFER=0` still had it) |
| `CEMU_SMASH4_RB_HEAP_CHECK` | default (`restore` since 0067; `ties` in a netplay game session since 0139) | 0023's heap check before each restore (`on`: around restores and after batches too, run 57's cost); 0066's `sample[:N]` saved nothing in run 60 (0025 walks the heaps itself then); 0139's `ties` walks before every 30th restore and checks 0025's ranges at their blocks in between (0025 doesn't walk then) |
| `CEMU_SMASH4_RB_EFT_RINGSHIFT`, `_LEAD` | unset (off), lead 1 | 0066 - 0068: the batch's other-thread binds into the view ring moved to another block; run 62 showed no block's copy holds the frame's view (0069) |
| `CEMU_SMASH4_RB_EFT_VIEWBIND` | default (`fresh` since 0070) | 0069: the batch's other-thread view binds given the view as the render thread has just written it (run 59 - 62's misplaced first frames; run 63: exact) |
| `CEMU_SMASH4_RB_EFT_RANGES_AT` | unset (`restore`) | 0066's `kick` changed nothing in run 60 |
| `CEMU_SMASH4_RB_ATTRIB_EVERY`, `CEMU_SMASH4_RB_ATTRIB_FIRST`, `CEMU_SMASH4_RB_ATTRIB_AT` | default (no repeats; the first over the regions at frame 230, since 0067) | 0033's attribution: the first finds the ranges other threads write; its repeats were the stutter every 600 frames (runs 59, 60); run 61: 60 fps from the match's start with these (`_AT=120` moves its one short stutter into the countdown) |
| `CEMU_SMASH4_RB_DEPTH` / the netplay's rollback limit | at most 4 | run 53: 7 frames back takes 14.8 ms a batch (55 fps on the user's PC) and still garbles the HUD; 4 takes 10.7 ms and plays at full speed |

Run 48 (the first misprediction run) showed that the above holds 2 frames deep only and that corrections stopped at the first music
read: 0054, above. Run 49: corrections now go on past the music's reads with the music right, and 2 frames deep stays clean; 4 and 7
frames deep still flash (the command manager reading K - 1's lists while the first re-run draw side rebuilds that arena): 0055.
Run 50: P116 crashed 4 frames deep; 0056 blamed the batch-end write-back. Run 51: P120 crashed the same way without it, P121
(no redirect) flashed and died on Vulkan memory; the GPU reads K - 1's lists while the re-runs write into its arena: 0057.
Run 52: with 0057, 4 frames back plays the whole match with no crash, flash or HUD problem; the effects are choppy and the shield
flashes (the first re-run writes K - 1's effect ring block, by the reading above): 0058. 2 frames back stays clean.
Run 53: 0058 ends that; left are a black or misplaced effect for a frame at every depth (the dust: 0046's teardowns before the
restore, by timing), a sound a correction moves played twice, and 7 frames back too slow and still garbled: 0059 for the second
and part of the first; depth capped at 4 for now.
Run 54: 0059 ends the doubled sound; the misplaced effect of a frame also falls next to 0046's teardowns (the instances released
while the pending frames still draw them): 0060 releases them 4 frames later. P135 (no teardowns) still showed one, so another
cause is left. 4 frames back every 4th frame with the byte check on runs at 54 - 59 fps (batches 10.7 ms median), without it at
the level that ran at full speed (10.1 - 10.3 ms median); 0060 times a rollback's parts to find what to cut.
Run 56 (run 55 was replaced before it ran): no black dust with 0060 at any depth, and it's back with 0060 off (P144): 0060 is the
fix. 2 and 4 frames on wrong guesses played at 60 fps with single-frame dips and no sound or snapping problems; 4 frames back every
4th frame at 54 - 60 with 0061's detector on. The detector's lines were noise (0062 cuts it and watches the released instances);
whether depth 4 every 4th frame holds 60 without it is run 57's P148.
Run 57: it doesn't (57.8 - 59.6 live frames a second without the detector): a 10.5 ms batch every 4th frame runs past the frame's
room; 2 frames back on wrong guesses holds 60.0. The black dust (0060 off) falls one frame before each teardown; 0062 couldn't see
the models' reads (Cemu's remapped uniforms). 0063 cuts the batch (merged re-run saves, one heap walk) and counts late presents;
0064 makes the runs unattended. Holding 60 fps at depth 4 every 4th frame and in mispredict 4 is now an exit condition of phase 2.
After run 57, with no tests: 0065 splits a pass's time and trims the write watch's buffer; run 59 (by hand, P155 - P161)
replaces run 58 with the same sessions on that build (`docs/rollback-phase2.md`, "Run 59").
Run 59: the gameplay identical to P1 everywhere; depth 4 every 4th frame at 59 - 60 with the cuts (P156), 52 - 59 without (P157);
mispredict 4 at 58 - 60, mispredict 2 at 55 - 60; the misplaced first frames are the frame drawn from draw side K binding the
restored state's ring block. 0066 shifts those binds (`RB_EFT_RINGSHIFT`), copies the pending ranges as built
(`RB_EFT_RANGES_AT=kick`), names each late present (`LP`) and samples the heap check; run 60 (P162 - P168) tests them.
Run 60: the gameplay identical to P1; 60 fps steady without the attribution's repeats (P165 - P167), a dip at the match's start
(the first attribution, 198 ms); the misplaced trail stayed (0066's shift never found its block). 0067 learns the shift's block
from the binds that need it, makes the first attribution cheaper and turns the repeats off; run 61 (P169 - P174) tests them.
Run 61: the gameplay identical to P1; 60 fps from the match's start in every rollback session (the frame rate is solved); the
first frames still off: the frame drawn during a batch bound the view block of the frame before it (0067 keyed the block one live
kick early). 0068 keys it one kick ahead; run 62 (P175 - P179) tests it.
Run 62: the gameplay identical to P1; 0068 moved the binds and the first frames stayed off: the moved block's copy held frame K - 3's
view, because the render thread writes frame K's view only when it draws it, after the restore. 0069 copies the view at the bind
(or leaves the bind on the ring); run 63 (P180 - P184) tests it.
Run 63: the gameplay identical to P1; `fresh` exact (41 of 41 batch-frame views equal to the run without rollbacks) and no misplaced
effect at 60 fps in sync 4, mispredict 4 and mispredict 2. Phase 2's goal is met on the C8 test (`docs/rollback-phase2.md`, "Phase 2
status"); 0070 makes `fresh` and the play settings the defaults; run 64 (P185 - P187, optional) confirms them; phase 3 (GekkoNet) is
planned in `docs/rollback-phase3.md`.

The checksum's G line stays: it is the desync digest a netplay session would exchange. 0001 - 0070 are folded into 0101 - 0119
("The folded stack (0101 - 0119)" below; `docs/rollback-phase3.md`, "Stage 0: the fold"), the base for phase 3 (GekkoNet); the older
plan for what's left before real netplay is in `docs/rollback-netplay.md`, "What's left before real netplay".

## The folded stack (0101 - 0119)

Phase 3, stage 0 (`docs/rollback-phase3.md`, "Stage 0: the fold"): phase 2's 70 patches folded into a base that is easier to read
and to move to a newer Cemu, before GekkoNet goes in. The workflow applies only `patches/0*.patch` at the top level; 0001 - 0070
are in `patches/phase2-history/` (text only), and their sections above are their history.

**The squash (0101 - 0106), no code change.** `Smash4Probe.cpp`'s areas are interleaved line by line (498 blame runs over 16,190
lines), so it is one patch and the other files are split by area:

| patch | the files | phase 2's patches it holds |
|---|---|---|
| 0101 | `src/Cafe/CMakeLists.txt`, `GamePatch.cpp`, `HW/Espresso` (the recompiler's clock and traced-pass guard, the HLE census), `HW/MMU`, `util/MemMapper` | 0001, 0003, 0007, 0014, 0036, 0037, 0065 |
| 0102 | `OS/libs/coreinit` (clock, heaps, threads, FS), `OS/libs/vpad` | 0001, 0002, 0003, 0007, 0033, 0054 |
| 0103 | `OS/libs/snd_core` | 0007, 0035 |
| 0104 | `OS/libs/gx2`, `HW/Latte` | 0002, 0008, 0011, 0016, 0018, 0026, 0028, 0035, 0037, 0038, 0040, 0045, 0049, 0055, 0057, 0058, 0063, 0069 |
| 0105 | `src/Cafe/Smash4/Smash4Probe.cpp`, `.h` | 0001 - 0069 |
| 0106 | `Smash4Probe.cpp` | 0070, unchanged |

The proof: two clean trees at `29f2f1f`, 0001 - 0070 applied to one with the workflow's loop and 0101 - 0106 to the other: `git diff
--stat` between them empty, the same git tree (`2d8b437`), and `cmp` of every file (1,574 in each) finds none different.

**Dead code out (0107 - 0119)**, one family a patch, so a regression points at one removal. Each: `cemu/tests/rollback_store_test.cpp`
passes (normal and AddressSanitizer / UBSan), no warning in `Smash4Probe.cpp` with `-Wall -Wextra` (none before either), and the
startup log for the defaults and for run 65's four sessions names the same settings with the same values (only the removed
features' words go: 0042 / 0043's dump and word-trace notes, 0044's `(off)` wait, 0050's wait, the 0066 line, 0061's line, the
traced passes, `kill off`). 0107 adds the removed-settings list: a removed setting given (environment or `smash4_rollback.ini`)
logs one startup line, `[rb] removed setting NAME=VALUE given: ignored (...)`, so an old bat that names one shows it.

| patch | removed | settings removed (the values that count as removed) | what is used instead |
|---|---|---|---|
| 0107 | 0050's present wait | `CEMU_SMASH4_RB_PRESENT_WAIT` | off, the default since 0051 |
| 0108 | 0066's sampled heap check | `CEMU_SMASH4_RB_HEAP_CHECK=sample[:N]` | `restore`, the default (0 / 1 / `on` / `restore` unchanged) |
| 0109 | 0066 - 0068's ring shift and its votes; 0066's kick images | `CEMU_SMASH4_RB_EFT_RINGSHIFT`, `_RINGSHIFT_LEAD`, `CEMU_SMASH4_RB_EFT_RANGES_AT` | 0069's fresh view copies; the ranges' bytes at the restore |
| 0110 | the full-copy store | `CEMU_SMASH4_RB_STORE=full` | the mirror + deltas store |
| 0111 | 0007 - 0009's dedupe / duplicate, dedupe's kills | `CEMU_SMASH4_RB_EFFECTS` (anything but `rewind`), `CEMU_SMASH4_RB_KILL` | effects rewound with the snapshot |
| 0112 | 0043 / 0044's teardown switches | `CEMU_SMASH4_RB_TD_RETAG`, `_TD_REMAKE`, `_TD_SAFE` | retag and remake always on, no safe-save wait |
| 0113 | 0054's write-back of the pending lists | `CEMU_SMASH4_RB_DL_KEEP` (anything but `count`, 0, `off`) | `count` |
| 0114 | 0045's whole-memory buffer-cache report | `CEMU_SMASH4_RB_GPU_FLUSH=all` | the restored pages reported (on; 0 unchanged) |
| 0115 | 0013 - 0015's passes traced in the interpreter, the recompiler's guard (`PPCRecompiler.cpp` is Cemu's again) | `CEMU_SMASH4_RB_TRACE`, `CEMU_SMASH4_RB_TRACE_AT` | none |
| 0116 | 0045's draw records and 0047's reference searches (made only from a draw record) | `CEMU_SMASH4_DRAWREC`, `CEMU_SMASH4_DRAWREFS` | `DRAWTRACK`'s hashing and the presents count stay |
| 0117 | 0042 / 0043's page-hash memory dumps and the word trace | `CEMU_SMASH4_FXDUMP`, `_FXDUMP_REF`, `_FXDUMP_MASK`, `_FXDUMP_PAGES`, `CEMU_SMASH4_FXWORDS` | the locked caches still counted |
| 0118 | 0061's detector (FJ lines, 0062's second hash at the live save) | `CEMU_SMASH4_FXJUMP` (anything but `watch`, 0, `off`) | taken as `watch`: 0062's watch of released instances (FR lines) |
| 0119 | 0049's buffer-cache check and GPU frame sequence, the cache's stale-page query in `LatteBufferCache.cpp` | `CEMU_SMASH4_GPUCHECK`, `CEMU_SMASH4_GPUSEQ` | none (Latte's draw and swap hooks stay for 0062 / 0063) |

Kept on purpose: 0036's call measurements (the HLE census and the sound engine's command allocator stats). They have no switch:
they run in every session (the 600-frame `HLE calls` and allocator lines), and the allocator's hook is the one 0038 / 0059's
re-run sound drop works through, so taking them out changes the default build. The diagnostics phase 3 keeps, all off by default
and under their names: the G checksum with its V lines and dumps, `FXDRAWS`, the `LP` / `K` / `KT` lines, the attribution log,
`RB_CHECK`, `DRAWTRACK`, `FXJUMP=watch`, the 0069 hashes, and the sync and mispredict modes.

Checked here: 0101 - 0119 apply at `29f2f1f` with the workflow's loop and give the tree the removals were made in (git tree
`d76d8a6`); `cemu/tests/rollback_store_test.cpp` (each family's tests rewritten or removed with it; the removed settings logged
once each and the kept values read back) passes against it, also with AddressSanitizer and UBSan. `PPCRecompiler.cpp` (0115) and
`LatteBufferCache.cpp` (0119) change by removals only and aren't compiled here: the Actions build is their check. Run 65 (P188 -
P191, `cemu/phase3/`) is the confirmation run (`docs/rollback-phase3.md`, "Run 65").

Built with MSVC on Actions: run 47500471481 (commit 21276ec; every step passed; no warning in the changed files). The
artifact's `patches-applied.txt` lists 0101 - 0119 only, `bats-included.txt` lists P188 - P191 and `built-from-commit.txt` says 21276ec.

## GekkoNet (0120 - 0121)

Phase 3, stage 1 (`docs/rollback-phase3.md`, "Stage 1: GekkoNet in the build, a stress session" and "Stage 1 as built"):
[GekkoNet](https://github.com/HeatXD/GekkoNet)'s sessions drive the probe's rollbacks. Stage 1 runs a `GekkoStressSession`: one
Cemu, the C8 tape as player 1's input, GekkoNet loading and re-running on purpose and comparing the checksums.

**The build.** GekkoNet isn't in a patch: the workflow clones `HeatXD/GekkoNet` at `5d7b05cd8cc067e890b34d3c7757c707145fd408` into
`dependencies/GekkoNet` and checks that `Smash4Net.h`'s `GEKKONET_COMMIT` names the same commit. 0120's root `CMakeLists.txt` stops
with a message when it isn't there, adds `dependencies/GekkoNet/GekkoLib` (`add_subdirectory`, `EXCLUDE_FROM_ALL`, a static
library with `GEKKONET_STATIC`, the static CRT as Cemu's), and `src/Cafe/CMakeLists.txt` links it into `CemuCafe` with
`Smash4Net.cpp`. `THIRD_PARTY_NOTICES.txt` (next to this file, and in the artifact) holds GekkoNet's BSD-2 licence, asio's notice
and the Boost Software License 1.0 text (asio 1.38.1, vendored in GekkoNet) and zpp_bits' MIT licence, each verbatim; the workflow
checks that the pinned sources' licence texts are in it.

**0120** (`Smash4Net.h` / `.cpp`, the standard library and `gekkonet.h` only): `Session` (start, the frame boundary, a frame's save
answered, the window, the end) and `MakePlan`, which reads one update's Save / Load / Advance events in the probe's terms and checks
their order (a mapping it doesn't expect ends the session with the reason). **0121** (`Smash4Probe.cpp`): the mode `net`, at each
live step return: GekkoNet's Save events answered with an 8-byte token (the save point and its generation) and the G checksum
folded to 32 bits, the local input given, a Load and its rolling Advances run as one correction (`RbBegin`, the inputs fed to the
re-runs' pad reads), the live Advance's input fed to the next frame's pad reads. A desync logs, writes both runs' V lines and the
dump, and ends the session; so does the match's end.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_NET` | unset / `0` / `off` (default), `stress` | `stress`: a `GekkoStressSession` drives the rollbacks (`CEMU_SMASH4_RB` is then ignored, with a line; the tape must replay). Other values: a line, no session (stage 2 adds the game sessions) |
| `CEMU_SMASH4_NET_CHECK` | 1 - 12, default 4 | the stress session's check distance: each update loads that many frames back and re-runs the frames between |
| `CEMU_SMASH4_NET_WINDOW` | 0 - 8, default 4 | the prediction window (a game session's; a stress session doesn't predict). The reach and the save ring follow `max(check, window)` |
| `CEMU_SMASH4_RB_ATTRIB_AT`, `CEMU_SMASH4_RB_FROM` | as before | in net mode the attribution's default is 120 (the countdown) instead of 230; `RB_FROM` keeps its default, 240 (0121 made it 123: run 66 crashed, 0122 below) |

The log: a `[net] GekkoNet (0120, commit 5d7b05c) drives the rollbacks: ...` startup line (net mode only), `[net] session N: ...`
when it starts, `[net] frame N: ...` every 600 frames and `[net] end of frame N: ...` (loads, frames re-run, declined, batches,
inputs fed, tokens refused, desyncs, checksum and update times), GekkoNet's own messages as `[gekko] ...`, and in the checksum log
`NET N end ...` (or `NET N ended ...` when a desync, a 5 s stall or a refused mapping ended it early) and, on a desync,
`# GekkoNet desync ...` with V (the latest run) and VF (the first) lines. `gekko_rollback_stats` stays 0 in a stress session (only a
game session fills it); the `[net]` counts stand in.

**Tests** (Linux, g++ 13):

```
bash cemu/tests/run_net_mapping_test.sh CEMU_TREE GEKKONET_DIR
bash cemu/tests/run_rollback_store_test.sh CEMU_TREE FMT_INCLUDE_DIR GEKKONET_DIR
```

`CEMU_TREE` is Cemu at `29f2f1f` with 0101 - 0124 applied, `GEKKONET_DIR` a GekkoNet checkout at the pinned commit (both scripts
build `GekkoLib` from it); `RB_TEST_ASAN=1` adds AddressSanitizer and UBSan. `net_mapping_test.cpp` drives a real `GekkoStressSession`
against a fake game (a counter and its checksum) at check distances 4, 2 and 8 (the Save / Load / Advance order, the token's round
trip, the final state the straight run's), a desync (logged, the session ended), declined corrections, a real `GekkoGameSession`'s
first save, and scripted stalls, timeouts and bad tokens. `rollback_store_test.cpp`'s `TestNet0120` runs the probe itself under a
real stress session (55 loads as 55 batches, 165 frames re-run, the state byte for byte the run without it; a desync's report and
dump; a refused token; corrections declined while the window is 0) and `TestNetSettings` the settings.

Checked here: 0101 - 0121 apply at `29f2f1f` with the workflow's loop (git tree `a3e49f9`); both tests pass against it, also with
AddressSanitizer and UBSan; `Smash4Probe.cpp` and `Smash4Net.cpp` have no warning with `-Wall -Wextra`; a CMake project with 0120's
`add_subdirectory` lines builds `GekkoLib` on Linux. With `CEMU_SMASH4_NET` unset nothing changes: the startup log built from 0119
and from 0121 is the same byte for byte for run 65's four sessions' settings, the bare and empty environments and the removed
settings. Run 66 (P192 - P193, `cemu/phase3/`) is the confirmation run (`docs/rollback-phase3.md`, "Run 66").

Built with MSVC on Actions: run 47507534501 (commit bfa0845; every step passed, GekkoNet's `GekkoLib` and asio included). The
artifact's `patches-applied.txt` lists 0101 - 0121 only, `bats-included.txt` has P192 and P193, `built-from-commit.txt` says bfa0845,
and `THIRD_PARTY_NOTICES.txt` (GekkoNet BSD-2, asio BSL-1.0, zpp_bits MIT) is in it. Run 66 on it crashed just after GO! in both sessions: 0122 below.

### 0122: the file resource heap guard (run 66's crash)

Run 66's P192 and P193 crashed at frame 227, just after GO!, in the game's heap code (`0x032D2xxx`) freeing into the file resource
heap (`docs/rollback-phase3.md`, "Run 66 crash"). That heap's control block is in `.data` (`0x10577064`, 0xC0 bytes, in the
snapshot) and its blocks are in its own memory (not in it), so a restore back past one of its allocations or frees desynchronised
the two. 0121's corrections from frame 123 went back past the countdown's end, where the game uses it; phase 2's from 240 never had.

- Every save keeps the control block's hash. A rollback whose save points, from its target to now, don't all match the block now
  is skipped (in net mode the correction is declined), in every mode.
- In net mode the window is 0 for the reach's frames after such a change.
- It logs `[rb] rollback at frame N skipped: the file resource heap ... (0122)` (the first 8 skips) and, at the session's end,
  `[rb] 0122: N rollbacks skipped ...`.
- It is armed only when the block's fill words (`0xDEADBEA1` at `+0x04` - `+0x20`) are there; otherwise one session line says so.
- Net mode's `RB_FROM` is its default again (240); the first attribution stays at 120.

Checked here:
- `TestResHeap0122`: a real stress session with the heap changed in frame 20 declines the 3 loads back past it, the window is 0
  to 25, there is no desync, and the state is the run without the session's. Without the fill words the guard is off.
- `TestNetSettings`: 120 / 240.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning; 0101 - 0122 apply at `29f2f1f`
  (git tree `7350076`).
- With NET unset the startup log is 0119's byte for byte.
- Run 67 (P194 - P196) is the confirmation; P196 corrects in the countdown again on purpose (`RB_FROM=123`), to show the guard
  where run 66 crashed.

Built with MSVC on Actions: run 47510496423 (commit ca12a80; every step passed). The artifact's `patches-applied.txt` lists
0101 - 0122, `bats-included.txt` has P194 - P196 (the same bytes as `cemu/phase3/`), `built-from-commit.txt` says ca12a80, and
`THIRD_PARTY_NOTICES.txt` is in it. Run 67 on it: P194 played to frame 3581 with the HUD garbled and DK choppy, then crashed: 0123 below.

### 0123: an even number of re-run draw passes (run 67's crash and draws)

Run 67's P194 (a correction at every update, 3 frames re-run) garbled the HUD, drew DK choppy and crashed at frame 3581 on
`NU::CommandManager`'s thread: a group node's child (`0x3A040EC0`) had a null vtable (`docs/rollback-phase3.md`, "Run 67 crash").
The command manager (object `0x39E40840`) gives the draw sides' command nodes out of two halves of a 4 MiB buffer used in turn (the
half in use at `+0x38`); both are in the rendering area, outside the snapshot. A restore leaves the half in use as it is while the
game's state goes back d draw passes (d: the frames re-run), so with d odd the restored state's pointers into the command buffer
point into the half the re-run rebuilds or the one being run. Every 2 / 4-frame session had d even; phase 2's P131 (7 frames) had the
same garbled HUD and jittery DK.

- The half is read at every save and before each restore (the object found from the command manager's thread, waiting on its
  condition at `+0x120`, and checked before use). A batch that would end on the other half goes back one frame further; that frame
  re-runs with the input it ran with. Where the half can't be read, the frame count decides (odd: one more).
- In net mode the save point GekkoNet asked for keeps its token when the added frame makes it again with the same checksum.
- One frame can't be added where the ring has no earlier save point, or it was taken with a render thread busy or across a heap,
  file or loading change: the batch then runs as asked (counted; the first 8 logged).
- The ring holds one more frame, and the merged saves' reach is one more.
- Log: `[rb] 0123: NU::CommandManager's object at ...` once, a startup line, and every 600 frames `[rb] ... 0123: NU's command
  buffer ...` (the half at the batches asked for: the save point's or the other; the frame count's parity against it; frames added;
  the added frame's checksum the same; batches left as asked; the half after the restores: the save point's or the other).

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_EVEN` | `on` (default), `count`, `off` / `0` | `count`: the halves read and compared, no frame added; `off`: not read |

Checked here:
- `TestEven0123`: a stress session as long as a match (3700 frames, a correction at every update, 3695 batches) with the command
  manager modelled outside the snapshot (a draw pass after every step return, the halves used in turn, the game's state holding the
  node its last draw built). With 0123, by the halves or by the frame count: every batch 4 frames, no draw pass finds a stale node,
  every added frame remakes its save point with the same checksum, no token refused or desync, the state byte for byte the run
  without the session's. With `count` or `off`: 3 frames, a stale node at every batch's first draw pass, the state parts. At check
  distance 2 (P198's): 2 frames a batch, no stale node. Then the pick's rules one by one, the object found from a fake thread and
  checked, and the setting.
- `TestNet0120`: 55 batches of 4 frames (220 re-run), the same state.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning; 0101 - 0123 apply at `29f2f1f`
  (git tree `8e42f8f`).
- With NET unset the startup log is 0122's but for the new `0123:` line.
- Run 68 (P197 - P199, `cemu/phase3/`) is the confirmation.

Built with MSVC on Actions: run 47514669099 (commit f3dbfcd; every step passed). The artifact's `patches-applied.txt` lists
0101 - 0123, `bats-included.txt` has P197 - P199 (the same bytes as `cemu/phase3/`), `built-from-commit.txt` says f3dbfcd, and
`THIRD_PARTY_NOTICES.txt` is in it.

### 0124: the command buffer's half after a batch left odd (run 68's P199)

Run 68's P199 (corrections from frame 123, in the countdown) had the garbled HUD and choppy DK back with 0123 on, and the 0123 line
said why: at every one of its 3,687 batches the half in use was the other one, no frame was added, every batch was left as asked and
every restore was on the other half (`docs/rollback-phase3.md`, "Run 68's results: P199"). Its first batch that re-ran (frame 126 back
to save point 124) couldn't go one frame further back (save point 123, the attribution's, was taken with a render thread busy) and
re-ran 3 passes. A save point's half is what the command manager held when it was made, so the save points that batch made again
(125 - 127) have the half as it then was and the ones before it (124 and earlier) the half from before: two save points in a row on
the same half, a seam. The next batch's save point and the one before it then both have the other half; 0123 had no way past that,
ran 3 frames again and moved the seam one frame on, to the match's end.

- A batch whose save point and the one before it both have the other half goes back to the save point two back when that one has
  the half in use (the seam right after a batch left odd: the restore on the save point's half, two frames added).
- Where no save point it can go back to has the half in use (a run of odd batches, as P199's first ones, or the save point before it
  can't be restored), it goes back one frame further anyway (two where the one before can't be restored). That restore is on the
  other half once more, but the save points its re-run makes reach back far enough for the next batch's save point or the one before
  it to have the half in use: the next batch is even and on the save point's half again.
- The command manager's own half isn't written back: its object belongs to another thread (outside the snapshot, running during a
  batch's re-run), and what the game does with the write pointer and end (`+0x3C` / `+0x40`) when it switches halves isn't known here.
- In net mode the save points the added frames make again keep their GekkoNet tokens when their checksums come out the same (0123's
  rule, now for two). The ring holds two more frames than without 0123, the merged saves' reach is two more.
- Log: the 600-frame `0123:` line adds `two frames added`, `re-anchored`, and `0124: slips S, recovered R (the longest N restores on
  the other half)` (a slip: a restore on the other half after one on its save point's half; recovered: the next restore on its save
  point's half), with `one open since frame F` while one is; the first picks, slips and recoveries as `[rb] 0124: ...` lines.
  `CEMU_SMASH4_RB_EVEN` as 0123's (`count` counts the slips too, `off` reads nothing).

Checked here:
- `TestEven0124`: P199's start in the model, a match long (3,700 frames, the live save points 28 - 30 taken with a render thread
  busy, corrections from 30): the first correction declined (its save point busy), the second left as asked (the slip), the third
  re-anchored, and from the fourth every batch 4 frames on the save point's half: 3,668 batches, 2 restores on the other half, 1 slip
  recovered, no stale node after it, no desync or refused token, the game's state the run without the session's. The same scenario
  on 0123 (the test built against the 0123 tree): every batch left as asked, every restore on the other half, a stale node at nearly
  every batch: P199's log. Then a batch left odd in mid-match (`count` for one batch): the next goes two frames back, on the half in
  use, recovered at once. `TestEven0123`'s pick rules updated: where 0123 ran as asked with the save point before it busy or on the
  other half, 0124 re-anchors (or takes two back where that one has the half in use); a heap change and the ring's end still leave it.
- `TestEven0123` and `TestNet0120` unchanged in their counts (0124 doesn't change a batch 0123 could make even).
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0124 apply
  at `29f2f1f` (git tree `6fad500`).
- With NET unset the startup log is 0123's but for the 0123 line's added words (on, the default).
- Run 69 (P200 - P201, `cemu/phase3/`) is the confirmation.

Built with MSVC on Actions: run 47596082707 (commit 69a9cd9; every step passed). The artifact's `patches-applied.txt` lists
0101 - 0124, `bats-included.txt` has P200 - P201 (the same bytes as `cemu/phase3/`), `built-from-commit.txt` says 69a9cd9, and
`THIRD_PARTY_NOTICES.txt` is in it.

## Two Cemus (0125 - 0127)

Phase 3, stage 2 (`docs/rollback-phase3.md`, "Stage 2: two Cemu instances on one PC" and "Stage 2 as built"): two Cemus play one
match over UDP through GekkoNet's game session, each sending its own player's pad; a session's recording plays back on one Cemu.

**0125** (`Smash4Net.h` / `.cpp`): the game session. A `Link` (non-blocking UDP; Windows: `SIO_UDP_CONNRESET` off) carries
GekkoNet's datagrams and our own control messages (the hello, the match descriptor, their acks, a refusal; resent until
acknowledged). The barrier (the first boundary) waits until both sides agree on both, or ends the session with every key that
differs; then GekkoNet's game session starts (host port 1, guest port 2) and the boundary waits for `GekkoSessionStarted`. Also:
a simulated link (latency, jitter, loss) on a sender thread; frame-advantage pacing; GekkoNet's events read after every poll; a
desync ends the session after a 300 ms linger; the recording (confirmed inputs, every frame's checksum, the hellos and the
descriptor) written at the end; `Kind::Replay` plays one back (`GekkoReplaySession`) and stops at the first checksum that differs.
The 32-byte pad record (the read's kind, flags with the frame's low 6 bits as a tag, buttons, sticks) and its codec: a record
whose tag isn't its frame's is GekkoNet's prediction.

**0126** (`vpad.cpp`, `padscore.cpp`, `Smash4Probe.h`): `VPADRead` and `KPADRead(Ex)` call `Smash4Probe::OnPadCall` with the
channel, the buffers and whether Cemu has a controller there (the game's reads don't say which pad they read).

**0127** (`Smash4Probe.cpp`): `CEMU_SMASH4_NET=host` / `join` / `replay`. In a battle session every `VPADRead` / `KPADReadEx` of the
logic step is virtual:
- the pad each port plays on gets that port's record of the frame (the rest of the buffer as Cemu writes it at rest);
- every other pad reads as a GamePad at rest or a KPAD channel with no controller;
- before the session's frame 0, and in the delay frames, every pad reads at rest.

Each side's input is its pad's read: the tape's, when one is replayed, else the latest live one. A frame run on a prediction closes
no G line; it is re-run when the real record comes. The hello (the patches, the build, the hashes of `/vol/code` and
`/vol/content/patch`, the seeds, the window, the role, the pad) and the match descriptor (the G checksum and its fields at the first
simulation frame) are agreed at the barrier. A desync writes both checksums, the frame's V lines and the dump.
`smash4_net_result.txt` (the log folder) and a message on screen say how it went.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_NET` | `host`, `join`, `replay` (and stage 1's `stress`) | a game session as port 1 / port 2; a recording played back. Other values: a line, no session |
| `CEMU_SMASH4_NET_PORT` | default 7000 (host), 7001 (join) | this side's UDP port |
| `CEMU_SMASH4_NET_PEER` | `ip[:port]`, `any` (0147, the host), default `127.0.0.1` | the other side (its port defaults to the other role's); `any`: the host's socket on every interface, the peer the first hello's sender (a loopback peer still binds loopback only) |
| `CEMU_SMASH4_NET_DELAY` | `auto` (0137's default), 0 - 8 | this side's input delay in frames: a number fixes it (2 before 0137; 0 allowed since 0139); `auto` (0139): starts at `CEMU_SMASH4_NET_DELAY_MIN` and is set at the session's first frames, before GO (0138), by Orca's rule: the fewest frames that leave at most `CEMU_SMASH4_NET_ROLLBACK_MARGIN` frames of the one-way trip (GekkoNet's round trip / 2 / 16.7 ms) to rollbacks, `ceil(one-way - margin)`, between the floor and `CEMU_SMASH4_NET_DELAY_MAX` (0137 - 0138: `ceil(one-way)`, at least 2). A press read in frame P is used at P + delay + 1 (0139's press lines). 0143: with `CEMU_SMASH4_NET_LATE=on` (host / join's default) the delay is the press-to-use: a press read in frame P is used at P + delay (GekkoNet's own delay is the delay - 1), and 0 becomes 1 (logged); `auto` is decided on the median of GekkoNet's round trips sampled since the session's start, at the first boundary from battle frame 180 with 5 or more samples, else at 200 (the samples logged). 0145: with the free countdown (host / join's default) `auto` is decided in the hold before the first input, on the larger of the two sides' median link round trips (GekkoNet's own reads about 13 - 20 ms more), and the session runs at it from frame 0 (0143's decision at frames 180 - 200 not made); a number is set there too |
| `CEMU_SMASH4_NET_DELAY_MAX` | 1 - 8, default 6 (4 before 0139) | 0137: the most `CEMU_SMASH4_NET_DELAY=auto` sets the delay to |
| `CEMU_SMASH4_NET_DELAY_MIN` | 0 - 8, default 2 (0145; 1 before) | 0139: the least `auto` sets the delay to, and the delay the session starts at until it's decided (0 would leave every input change to a rollback at 1 frame or more; the maximum is raised to it if lower). 0143: 0 becomes 1 with the late input on (logged) |
| `CEMU_SMASH4_NET_ROLLBACK_MARGIN` | 0 - 6 frames (a decimal), default 2.4 (0145; Orca's 1.75 before) | 0139: the frames of the one-way trip `auto` leaves to rollbacks; 0: the delay covers the whole trip, run 82's rule; anything else: a line, 2.4. 0145's 2.4 keeps the average rollback depth at about 3 frames or less on runs 87 / 88's measurements (2 up to a round trip of 146.7 ms, 3 to 180, 4 to 213.3, 5 to 246.7) |
| `CEMU_SMASH4_NET_COUNTDOWN` | `free` (the default for host / join), `lockstep` / `0` / `off` | 0145: `free`: every pad record before the control frame is the filler on both sides (every port reads at rest), the window open there (nothing is ever corrected), lockstep from the control frame to `RB_FROM`; GekkoNet's start held and agreed (`CEMU_SMASH4_NET_HOLD_MS`). `lockstep`: 0144's start (the window 0 before `RB_FROM`, no hold). Both sides must agree (the hello's `countdown=free:C`; a mix refused). A replay plays its recording's. Other values: a line, the default |
| `CEMU_SMASH4_NET_CONTROL_AT` | 3 - 100000, default 221 | 0145: the battle frame the players get control in (FighterManager::start_battle sets FighterManager +0xA7 there; the fighters read their pads only with it set): the first frame whose pad records are real with the free countdown. The 600-frame `0145:` line gives the frame +0xA7 was first seen set in (a WARNING if before this one). Out of range: a line, 221 |
| `CEMU_SMASH4_NET_HOLD_MS` | 0 - 10000, default 750 | 0145: with the free countdown, the least time GekkoNet's start is held at the battle's first frame (then until the link's round trip is stable: 16 pings, the last 8's median within max(8 ms, 10 %) of the last 64's; 10 s at most); the delay is decided and the start agreed there. 0: no hold (0144's start: the delay decided at frames 180 - 200) |
| `CEMU_SMASH4_RB_FROM` (host / join) | default 232 with the free countdown (0145); 240 otherwise | 0145: the first battle frame a correction may go back to. The window opens at the later of it and 2 frames after the last file resource heap change at or before it (0122 / 0123) |
| `CEMU_SMASH4_RB_HEAP_CHECK` | `ties` (0139: the default in a netplay game session; `restore` elsewhere), `restore`, `on`, `0` | 0139's `ties`: 0023's whole heap walk before a restore runs on the session's first restore and every `CEMU_SMASH4_RB_HEAP_WALK_EVERY`-th after it; in between 0025's left-out ranges are checked at the block each is tied to (a used block of the tied size, linked both ways in the used chain: the walk's verdict); `restore` keeps the walk before every restore everywhere |
| `CEMU_SMASH4_RB_HEAP_WALK_EVERY` | 1 - 100000, default 30 | 0139: with `ties`, the whole walk before every Nth restore (1: every one, as `restore`) |
| `CEMU_SMASH4_RB_BONEBUF_GUARD` | on (default), `0` / `off` | 0140: an ActorObject's per-bone / whole-model parameter buffer whose object isn't one is left, not released (run 83's N7A crash), counted and logged |
| `CEMU_SMASH4_RB_BONEBUF_SCAN` | on (default), `0` / `off` | 0140: the per-bone buffers of the ActorObjects the probe knows checked at every live save (a bad one logged the first time it is seen) |
| `CEMU_SMASH4_RB_BONE_REDO` | `count` (default), `on`, `0` / `off` | 0140: the bone-bound parts' buffers (face, eyes) counted per scene render; `on`: after a batch, one whose stamp already holds the render's view is computed again; `0`: not hooked |
| `CEMU_SMASH4_RB_FACE_WAIT` | `count` (default since 0142; `on` before), `on` / `1`, `0` / `off` | 0141: the bone-bound parts' palettes measured (their writer, SetBoneMatrices, by thread / pass / gate; their reads, rewritten since the render before or not); `on`: in the render after a batch, an animated palette not rewritten since the render before is waited for; `count`: measured only; `0`: not hooked |
| `CEMU_SMASH4_RB_FACE_WAIT_US` | 0 - 8000, default 1000 | 0141: the most a render after a batch waits in all for the bone-bound parts' palettes (after 8 waits in a row that time out, no more for the session) |
| `CEMU_SMASH4_RB_TEARDOWN_GUARD` | on (default), `0` / `off` | 0142: the model teardown's and destructors' vtable loads (15 sites) checked in a session: a member whose object isn't readable, whose vtable isn't in the game's read-only data or whose release isn't code is left, not released (leaked; counted, the first 16 logged) |
| `CEMU_SMASH4_RB_QUARANTINE` | `on` (default; 0144: `keep` for host / join when unset), `keep`, `0` / `off` | 0142: NU's graphics allocator's frees of rendering-area blocks by the logic thread while rollbacks run, or in the probe's calls, held until out of reach and 4 saves past the last batch that went back past them, then made; `on`: the held bytes poisoned (0xDEADB10C) and compared at the release; `keep`: left as they are, a copy compared; a second free not made (a double free); a taken-back free the re-run doesn't make given back to the game; `0`: the frees are the game's |
| `CEMU_SMASH4_RB_QUARANTINE_MB` | 1 - 256, default 16 | 0142: the most bytes the quarantine holds; past it the oldest are freed early (logged) |
| `CEMU_SMASH4_RB_FACE_GPU` | on (default), `0` / `off` | 0142: the bone-bound parts' matrix blocks and the palettes' elements recorded and looked up in Latte's draws: which palette epoch the GPU drew each actor's parts with against its body (measured only) |
| `CEMU_SMASH4_RB_CM_KEEP`, `CEMU_SMASH4_RB_LAST_RENDER`, `CEMU_SMASH4_RB_CM_GUARD` | host / join, when unset (0144): `0`, `0` (on only with the keep set on), `1`; elsewhere 0131's / 0133's defaults (on, on, on) | 0144: run 72's draw path (run 86's N10B) by default in a game session: NU's command buffer not kept with the save points, the batch's last re-run render not made, the node / item guards on. Any of the three set: the bat's settings (the rest 0144's); `CEMU_SMASH4_RB_CM_KEEP=1` is the old path for an A / B. The startup line `[rb] 0144: the draw path: ...` says which and why |
| `CEMU_SMASH4_RB_CM_RETIRE_FIX` | on (default), `0` / `off` | 0144: with `CEMU_SMASH4_RB_CM_KEEP=1`, 0131's put-back retires the live list's nodes it drops first (their vt +0x24, as the hand-over would; no guest thread: counted as leaked) and puts the save point's retire list back with only its nodes not retired since (relinked, the CommandInitialState head kept); `off`: 0131's put-back as it was (its update nodes retired twice). The retire counter runs on every path either way |
| `CEMU_SMASH4_RB_MARKER` | on (default), `count`, `0` / `off` | 0146: the effect manager's end marker (16 words of 0xCAFEBEEF at its arena's pointer after the frame's effect lists, 0x032EFE00) written by the probe: in a session's re-run pass not where its 64 bytes overlap a pending display list (run 89's N13C crash); `count`: written as the game does, counted; `0`: not hooked |
| `CEMU_SMASH4_GPU_IB_GUARD` | on (default), `log`, `0` / `off` | 0146: Latte's indirect buffers (the ring's command buffers, display list calls) checked before they're run: over 32 MiB, not readable guest memory, or past the display list (every GX2BeginDisplayList(Ex) noted), GX2's command pool, 0055's scratch buffer or 0057's copy they're in: not run, counted, the first 16 logged; a command buffer error skips the rest of its buffer (64 words dumped for the first 8); `log`: only what's over 32 MiB or can't be read isn't run; `0`: Cemu's own |
| `CEMU_SMASH4_RB_GPU_STALL_MS` | 0 - 600000, default 10000 | 0146: in a session TCL's waits for the GPU (GX2WaitTimeStamp, GX2DrawDone, the command ring's room) go in 100 ms slices; a GPU that finishes nothing for this long is taken as failed, the waits end and the session ends at the logic thread's next frame ("the GPU stopped" in `smash4_net_result.txt` and on screen; the watchdog writes it after 5 s otherwise); `0`: Cemu's endless wait |
| `CEMU_SMASH4_NET_LATE` | `on` (the default for host / join with `CEMU_SMASH4_NET_TAG=input`), `count`, `0` / `off` | 0143: `on`: `CEMU_SMASH4_NET_DELAY` is the press-to-use; this side's record added to GekkoNet (delay - 1) at the game's live read (a tape's / no pad's at the scene step), the records also sent on a side channel, the other side's read before each live step and a record GekkoNet mispredicted replaced (a late catch; GekkoNet's later correction with the same records a no-op load; a catch never confirmed within the window + 2 frames ends the session as a desync); `count`: 0142's input path (the record added at the boundary, press-to-use delay + 1), the side channel counting what would have been caught; `off`: 0142's, no side channel. Both sides must agree (the hello refuses a mix). Replay, stress and `CEMU_SMASH4_NET_TAG=frame`: off (a setting other than `off` logged). Other values: a line, the default |
| `CEMU_SMASH4_VSYNC` | `immediate` / `off` / `0`, `fifo` / `on` / `1`, `mailbox` / `2`; unset: Cemu's VSync setting | 0143: the Vulkan present mode of the swapchains (`fifo` with Cemu's queue limit of 1, the others none) instead of the one Cemu's VSync setting picks; one the surface doesn't offer: Cemu's own (logged). The game's pacing stays the setting's (Cemu's timer, or the display's vblank with "match emulated display"). Other values: logged, Cemu's own. Not read by OpenGL |
| `CEMU_SMASH4_NET_WINDOW` | 0 - 8, default 6 for a game session | GekkoNet's prediction window; the save ring follows it (0 before `RB_FROM`, during the attribution and near a busy save point: GekkoNet waits instead) |
| `CEMU_SMASH4_NET_SIM` | `latency_ms,jitter_ms,loss_percent`, unset | the simulated link for what this side sends (set on both for each way) |
| `CEMU_SMASH4_NET_PACE` | on (default), `off` / `0` | frame-advantage pacing |
| `CEMU_SMASH4_NET_LOCAL_PAD` | `auto` (default), `none`, `vpad0`, `kpad0` - `kpad6` | this side's pad; auto: the replayed tape's most pressed pad, else the first pad Cemu has a controller on |
| `CEMU_SMASH4_NET_PADS` | `same` (default), `remap` | 0147: `same`: both sides' players on their own pads as before (the two sides on one pad refused); `remap`: each side's own pad plays its own port and the stand-in plays the other side's (two PCs, both on Controller 1); both hellos must say it; a replay plays on its host's layout |
| `CEMU_SMASH4_NET_OTHER_PAD` | `auto` (default), `vpad0`, `kpad0` - `kpad6` | 0147, with `remap`: the stand-in pad for the other side's player; auto: the first pad Cemu has a controller on that isn't this side's own. Its controller type must be the other side's own controller's ("Wii U Pro Controller" on both) |
| `CEMU_SMASH4_NET_RESULTS` | `auto` (default for host / join), `unplug`, `off` | 0147: the results screen after a session that started: `auto`: the other side's player's "confirms here" bit cleared at the builder's read, the unplug fallback when its slot isn't known; `unplug`: only the fallback (the other side's pad reads as unplugged for 5 s from the builder's read); `off`: the game's own (every human panel waits for its pad); a replay: off |
| `CEMU_SMASH4_NET_WAIT` | seconds, default 600 | the barrier's timeout |
| `CEMU_SMASH4_NET_RECORD` | a file name, default `smash4_net_replay.bin`; `off` | the recording (host / join), in the log folder |
| `CEMU_SMASH4_NET_REPLAY` | a file name, default `smash4_net_replay.bin` | `replay`: the recording to play back |
| `CEMU_SMASH4_NET_TAG` | `input` (0136's default), `frame` | 0136: `input`: the pad records carry no frame tag, GekkoNet re-runs only the frames it mispredicted; `frame`: 0125's tag (every frame run on a prediction re-run, runs 70 - 77). Both sides (and a recording and its replay) must agree: the hello refuses a mix. Other values: a line, `input` |

The log: the startup `[net] GekkoNet (0120 - 0127, ...) drives the rollbacks: ...` line, `[net] this side's pad: ...`, the hello's
hashes, `[net] waiting for the other side ...` every 5 s at the barrier, `[net] agreed with the other side ... in N ms` (or the
refusal), `[net] port 1 plays on ..., port 2 on ...`, the 600-frame `[net]` lines with GekkoNet's stats (frames ahead, ping, jitter,
rollbacks, stalls, pacing) and the pad reads' counts, and at the end the recording's line and `[net] the GekkoNet session ends: ...`.

**Tests** (Linux, g++ 13; the commands above). `net_mapping_test.cpp`: two real game sessions over loopback UDP (two threads), with
no simulated link and with 20 ms (+- 8, 3 % lost) each way; every frame last run with its real inputs, in the straight run's state.
Also: the replay round trip, a corrupted recording caught, the refusals (build, match, roles, pads, the barrier's timeout, a port
taken), a desync found on both sides, a side that leaves, the codec. `rollback_store_test.cpp`'s `TestGame0127`: the probe itself, two
sides as two processes over loopback UDP (each its own memory, saves, re-runs and virtual pad reads; the host replays a tape, the
guest plays a Pro Controller live). With the simulated link 20 ms (+- 6, 3 %): about 100 loads and 500 predicted frames a side, and
every compared save point's checksum the same on both sides; the host's recording played back gives the same checksums; a gameplay
file that differs is refused at the hello; a side whose state differs is a desync on both. `TestNetSettings`: the stage-2 settings.

Checked here: 0101 - 0127 apply at `29f2f1f` with the workflow's loop (git tree `bea5bdf`); both tests pass three times in a row and
with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; `vpad.cpp` and `padscore.cpp` compile
against Cemu's headers. With `CEMU_SMASH4_NET` unset or `stress` the pad reads aren't touched (the virtual reads need a game session).
Run 70 (N1 - N4, `cemu/phase3/`, and `C16_record_p2.bat` in `cemu/phase1/`) is the confirmation (`docs/rollback-phase3.md`, "Run 70").

Built with MSVC on Actions: run 47606531017 (commit 172e33f; every step passed; no warning in the changed files). The artifact's
`patches-applied.txt` lists 0101 - 0127, `bats-included.txt` has `N1_host` - `N4_join`, `N_replay` and `C16_record_p2` (the same
bytes as `cemu/phase3/` and `cemu/phase1/`), `built-from-commit.txt` says 172e33f, and `THIRD_PARTY_NOTICES.txt` is in it.

### 0128: the window asked for before the agreement (run 70's N1)

Run 70's N1 parted at GO (`docs/rollback-phase3.md`, "Run 70's N1: the desync at GO"): the guest ran 1,196 frames on a prediction
and declined the 201 corrections that brought other inputs ("before RB_FROM", from session frame 7); GekkoNet's check found a desync
at frame 220 (battle 222), and the checksum logs' G lines differ from frame 237 in `f0` (DK) / `e0`. Both sides' end line said "the
window changed 1 times".

The cause, in 0125 / 0127: a game session (`IsPeer`, no test source) opens the link in `Session::Start` and returns with no GekkoNet
source; `Session::Agree` (the frame-0 barrier, inside the first `AtBoundary`) makes it through `MakeGekkoSource`, whose config has
`max_input_prediction_window = cfg.window` (6). The probe calls `SetWindow(0)` (before `RB_FROM`, `RbNetWindowZeroWhy`) before that
boundary: `Session::SetWindow` kept the 0 and counted the change but skipped the source (none yet), and every later `SetWindow(0)`
returned early (the same window). GekkoNet predicted with 6 through the countdown, the probe declined every correction before 240.

- `Session::Agree` hands the new source the window asked for before the agreement (`m_src->SetWindow(m_window)` when it isn't the
  configured one), before GekkoNet's first update. GekkoNet (`game_session.cpp`): `gekko_start` sets the window to the config's
  maximum and `gekko_add_actor` copies it into the remote player's input buffer; `gekko_set_input_prediction_window` sets every
  remote's buffer at once, so it is in force from the first frame. The config's maximum stays the configured window: a maximum of 0
  is GekkoNet's lockstep mode (`IsLockstepActive`), where `gekko_set_input_prediction_window` returns at once (the 6 from `RB_FROM`
  would never reach it), and it sizes GekkoNet's state storage.
- Log: `[net] agreed with the other side ...: ..., window 6 (0 in force from GekkoNet's first frame, asked for before the agreement)`,
  and the probe's `[net] 0128: GekkoNet's prediction window from its first frame: 0 (before RB_FROM: until frame 240 (RB_FROM)), 6
  from then: until then GekkoNet waits for the other side's inputs instead of predicting`.
- Nothing else the session holds is lost the same way: the window is the only setting the probe gives before the agreement (the
  delay, the disconnect timeout and the recording are the config's, given to the source when it is made; `FrameSaved` before it has
  no Save waiting; `End`, `StatsText` and the recording check for the source).

Checked here:
- `net_mapping_test.cpp`'s `TestWindowBeforeAgreement`: two real game sessions over loopback UDP with the simulated link (20 ms
  +- 8, 3 % lost each way), both asking for the window 0 at every boundary before frame 150 (the first before the agreement) and
  for 6 from it. On 0127 (the test built against the 0127 tree) it fails as N1 did: frames from 2 run on a prediction, their
  corrections declined, GekkoNet's desync at frame 2 - 4. With 0128: no frame before 150 run on a prediction, no correction
  declined, every frame last run with its real inputs in the straight run's state, then about 570 frames a side run on a prediction
  and about 115 loads after 150 (the 6 reached GekkoNet). Three runs in a row and with AddressSanitizer and UBSan.
- `rollback_store_test.cpp`'s `TestGame0128`: the probe in two processes, `RB_FROM` 60, the simulated link 20 ms (+- 6, 3 %): on
  0127 "DESYNC at battle frame 4" on both sides (3 / 4 corrections declined); with 0128 the 168 compared checksums the same on both
  sides, none declined, about 70 loads a side, both log lines there. `TestGame0127` unchanged.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` and `Smash4Net.cpp` have no warning with `-Wall
  -Wextra`; 0101 - 0128 apply at `29f2f1f` with the workflow's loop (git tree `a392f50`).
- The N bats: the set-aside loop before `start "" /wait` (`move /Y ... earlier_... >nul`) also sends its errors to nul (a name
  without a wildcard that isn't there printed "The system cannot find the file specified.").
- Run 71 (N1 - N4 again, `cemu/phase3/`) is the confirmation.

Built with MSVC on Actions: run 47611635087 (commit bc86b74; every step passed; no warning in the changed files). The artifact's
`patches-applied.txt` lists 0101 - 0128, `bats-included.txt` has `N1_host` - `N4_join` and `N_replay` (the same bytes as
`cemu/phase3/`), `built-from-commit.txt` says bc86b74, and `THIRD_PARTY_NOTICES.txt` is in it.

### 0129: the GPU guard, the device-lost report, the mispredicting replay (run 71's N3)

Run 71's N3 (the C8 tape as DK on the host, the C16 tape as Mario on the guest, the simulated link 50 ms +- 10, 1 % each way): DK
walked off the bottom left and was KO'd at session frame 592; at 01:03:52.721 the guest stopped with "Unrecoverable error in Vulkan
renderer / vkGetFenceStatus returned unexpected error -4" (`VK_ERROR_DEVICE_LOST`), then `abort()` (Windows' BEX64 c0000409, P9 7).
The NVIDIA driver logged Event 153 ("Error occurred on GPUID: 100") at 01:03:52, with no 4101. The probe's crash report: "session 1
frame 629; not re-running; outside the step; the last restore: frame 630, 507 pages, 9.0 ms ago; the probe last at: a batch's end";
the last K line `KB 1 630 628`. The host had no crash and no desync (its session ended at 636, "the other side left"), the G lines
agree on frames 0 - 628: the game's state was right, what the guest's GPU got was not (`docs/rollback-phase3.md`, "Run 71's N3").
The cause isn't proven; 0129 is diagnostics with protection, the run 72 repro decides.

- **The draw guard** (`VulkanRenderer::draw_rbGuard`, `Smash4Probe::GpuDrawGuard`, `LatteBufferCache_rbLargestRange`): before
  `LatteIndices_decode` (stage 0: the count and the instances) and after it (stage 1: the index max and the attribute buffer read
  furthest), on Latte's thread. A count past 16M, instances past 64K, an attribute range past 64 MiB, or a 32-bit sum of Cemu's that
  wraps (the index max + the base vertex; `LatteBufferCache_Sync`'s `stride * maxStrideIndex + totalAttribRangeSize`, which for
  garbage u32 indices syncs a few bytes while the GPU reads gigabytes past the bound buffer: a fault) is not drawn, nor the rest of
  its sequence (`m_state.drawSequenceSkip`; stream-out draws are made, their operation is under way). The first 16 are logged
  (`[rb] 0129: a garbage draw not made ...`, with the frame and the last restore). Reading past the size the game gave the buffer is
  counted only. `CEMU_SMASH4_GPU_GUARD=log` records and logs them but draws them (as before 0129); `=0` turns the guard and the
  records off.
- **Robust pipelines**: every pipeline gets `VkPipelineRobustnessCreateInfoEXT` with robust vertex inputs, uniform and storage
  buffers (Cemu gives it only to its full-constant-bank and stream-out shaders, vertex inputs at the device default, and turns the
  device's `robustBufferAccess` off): an out-of-range fetch reads zeros instead of faulting. `CEMU_SMASH4_GPU_ROBUST=0`: Cemu's own
  choice. Read from the environment once (pipelines are made before the probe starts); the first start after it compiles the
  pipelines again (the driver's cache doesn't have these).
- **Index data** (`Smash4Probe::IndexAddress` in `GX2DrawIndexedEx` / `Ex2`): counted by where it is; in the effect heap, kept across
  a restore as a bind is (0053's `RbPbBind`); during a batch another thread's from one of the pending frames' copied ranges goes to
  0059's copy. `RbRcPatchList` moves `IT_DRAW_INDEX_2`'s index address (`C0042701 FFFFFFFF addr 0 count 0`) in the pending lists'
  copies as it moves `SET_RESOURCE`'s.
- **The device-lost report**: `VK_EXT_device_fault` (its feature) and `VK_NV_device_diagnostic_checkpoints` are enabled when the
  device has them (`CEMU_SMASH4_GPU_DIAG=0`: not). Checkpoints (`CEMU_SMASH4_GPU_CHECKPOINTS`): `submit` (the default) one at each
  command buffer's end (its number, odd marker), `sequence` also before each sequence's first draw, `draw` before every draw (the draw
  record's number, even marker); `off`. `VulkanRenderer::UnrecoverableError` (every fence / wait / submit error ends there) calls
  `rbDeviceLostText` (the driver's fault description, faulting addresses and vendor codes; the checkpoints the queue reached, top and
  bottom of pipe) and `Smash4Probe::OnGpuFatal`, which writes `[rb] 0129: GPU FATAL: <Vulkan's message>; <the probe's state: frame,
  re-running or not, the last restore and how long ago, the logic thread's pc>`, the driver's text, the last 32 command buffers (number,
  its last draw, how many had finished, frame, live / re-running, a batch's moves on, restores so far, ms ago) and the last 48 draws
  (count, instances, index data and max, the buffer read furthest, the shaders, frame, live / re-running, restores, the guard's
  verdict) to the probe log and the checksum log (`#` lines), before the exception. Cemu's log.txt has `Vulkan (Smash 4 probe, patch
  0129): VK_EXT_device_fault on / not available, ...` at the start and the driver's text at the error.
- **600-frame line**: `[rb] ... 0129: draws checked N (the largest count, instances, attribute range); past the limits: count, instances,
  range, 32-bit wrap, past the game's size; not made N (made anyway N); GX2DrawIndexedEx's index data: N draws, in the effect heap N,
  moved to 0059's copy N, moved in the pending lists' copies N; checkpoints ..., robust pipelines ...`.
- **The mispredicting replay** (`Smash4Net::ReplayPredictSource`, `ScheduleFromChecksumLog`): with `CEMU_SMASH4_NET=replay` and
  `CEMU_SMASH4_NET_REPLAY_PREDICT=port1` / `port2` / `both`, a recording plays back as a game session would have it: the chosen
  ports' records arrive late, by `CEMU_SMASH4_NET_REPLAY_LAG=min,max[,seed]` frames (1,3,1 by default; 0 - 8) or as
  `CEMU_SMASH4_NET_REPLAY_SCHEDULE`'s corrections (a checksum log, e.g. `N3J_smash4_checksums.log`: its first session's `KB s P p0
  begin` lines, in session frames with F0 the first boundary's frame + 1: the same rollbacks at the same frames back to the same save
  points). Until then the frames run on a prediction (the last record that arrived, as GekkoNet predicts), and when it arrives a Load
  of the frame before the first mispredicted one and its re-runs follow, as in a game session (the probe's batches, restores, the
  0129 records). The window (0 before `RB_FROM`) holds as in a game session. Every frame is still checked against the recording's
  checksum once it ran on its real inputs (a GekkoReplaySession fed in order); a mismatch ends it as the plain replay's "differs from
  its recording" does. Log: the `[net] GekkoNet ... drives the rollbacks` line names the mode, `[net] 0129: the corrections of ...
  (its session 1: 274 KB lines, the first at frame 242 back to 240, ...) made in this replay`; the end line has "0129's mispredicting
  replay (port ...): loads, re-run frames, predicted, compared".
- `cemu/phase3/N3_repro.bat` (run 72, `docs/rollback-phase3.md`, "Run 72"): N3's host recording on the guest's Cemu with the guest's
  corrections, checkpoints before every draw; the GPU protections off (`GUARD=log`, `ROBUST=0`: as run 71) or on, or a random lag.

Checked here:
- `net_mapping_test.cpp`'s `TestReplayPredict`: a 400-frame recording played back mispredicting port 1 (lag 1 - 3: 185 loads, 433
  re-run frames), port 2 (1 - 4), both (2), port 1 with a schedule (exactly its 60 loads, 120 re-run frames, the first prediction at
  118), each with every frame compared and no difference; a recording with frame 150 corrupted: "the replay differs from its
  recording at frame 150"; `ScheduleFromChecksumLog` (the first session with KB lines, 60 entries, `(120,118)` .. `(297,295)`).
- `rollback_store_test.cpp`'s `TestGpu0129`: the verdicts (a normal draw 0; a count past 16M; instances past 64K; the index max +
  the base vertex wrapping; garbage u32 indices with a 32-byte stride: a 4 GiB range Cemu's sum wraps to 32 bytes: wrap and range;
  96 MiB: range; garbage u16 indices: 2 MiB, drawn; past the game's size: counted only), the records and their numbers, a skip, a
  stream-out draw made, stage 0 recording only what it skips, `log` mode (recorded, drawn), 40 submissions in the 32-entry ring, the
  report, the 600-frame line's reset, the defaults. `TestEftRingCopy`: the pending lists' `IT_DRAW_INDEX_2` moved into 0059's copy
  (the arena's list untouched), `IndexAddress` for another thread during the batch (moved), outside the range / the logic thread /
  after the batch (kept). `TestNetSettings`: the three replay settings and their bad values. `TestGame0127`: the host's recording
  played back through the probe mispredicting port 1 (1 - 3: 126 loads), both ports (2 - 4: 125 loads, 439 frames on a prediction)
  and a checksum log's three corrections (3 loads, 7 frames): the host's checksums on all 168 compared frames, no desync.
- The tests as they were at 0128 pass on the 0129 tree (nothing they check changed). With 0129's tests: both files pass, also with
  AddressSanitizer and UBSan;
  `Smash4Probe.cpp` and `Smash4Net.cpp` have no warning with `-Wall -Wextra`. The Vulkan files (`VulkanRenderer.cpp`,
  `VulkanRendererCore.cpp`, `VulkanPipelineCompiler.cpp`) and `LatteBufferData.cpp` / `GX2_Draw.cpp` were checked with
  `g++ -fsyntax-only` here (no error in the changed code; the platform and imgui headers stubbed); MSVC builds them on Actions.
  0101 - 0129 apply at `29f2f1f` with the workflow's loop (git tree `0ebf05e`).

Built with MSVC on Actions: run 47619848322 (commit 584f467; every step passed; no warning in the changed files). The artifact's
`patches-applied.txt` lists 0101 - 0129, `bats-included.txt` has `N3_repro` with `N1_host` - `N4_join` and `N_replay` (the same
bytes as `cemu/phase3/`), `built-from-commit.txt` says 584f467, and `THIRD_PARTY_NOTICES.txt` is in it.

### 0130: a replay of another build's recording (run 72's repro)

Run 72's first step, `N3_repro.bat` on the 0129 build, stopped before the match: "Netplay: not started: [net] the replay isn't played:
the recording's build or setup differs: build: here ..., there ...". The cause, in 0125 / 0127: a replay compares the recording's
hello (port 1's, kept in GekkoNet's replay user data with port 2's and the match descriptor) with this build's (`Session::Start`'s
Replay branch: `Compare(cfg.hello, m_hello[0], { "role", "pad", "padtype", "~delay", "~sim", "~pace", "~local" })`) and refuses
any difference. The hello (`RbNetHello`) has `build=__DATE__ __TIME__`: N3's recording was made on run 71's build (0101 - 0128), so
every replay of it on 0129 was refused. Nothing else would have refused it: `patches=` was the constant `0101-0127` on both builds
(`RbNetPatches`, unchanged since 0127), `proto`, `gekkonet`, the game's hashes (`rpx` = `/vol/code`, `files` =
`/vol/content/patch`: N3's agreement already found the two Cemus' the same), `window` (6), `input` (32), `seed` / `clockseed` (the
bat's) are the same, the `~` keys are information only, and the match descriptor (the G checksum and fields at the first frame, the
fighters' kinds) didn't change in 0129. The tests had only replayed recordings of the same build.

- **`CEMU_SMASH4_NET_REPLAY_BUILD=any`** (`Config::replayAnyBuild`; `same` / `strict` / `off` or unset: the default, as before; another
  value is logged and strict): the hello's build keys (`Smash4Net::ReplayBuildKeys`: `patches`, `build`) aren't compared. Everything
  else still is: `proto`, `gekkonet`, `rpx`, `files`, `window`, `input`, `seed`, `clockseed` and the match descriptor; a difference
  there refuses the replay as before, the message also naming what the setting let through. Every frame's checksum is still the
  recording's (the plain replay's GekkoReplaySession, the mispredicting replay's verifier): a gameplay difference between the two
  builds ends it as "the replay differs from its recording at frame N".
- **Loud**: the probe log has `[net] 0130: WARNING: the recording is from ANOTHER BUILD, played anyway
  (CEMU_SMASH4_NET_REPLAY_BUILD=any); let through: build: here X, there Y; patches: here ..., there ...` and what still agreed; the
  start line names the setting; `smash4_net_result.txt` (and the on-screen message) carries "the recording is from ANOTHER BUILD, let
  through (CEMU_SMASH4_NET_REPLAY_BUILD=any): ..." when the replay starts and when it ends; the checksum log has a `# 0130:` line. With
  the setting and the same build: "nothing let through". Without it, a refusal where only the build differs says so and names the
  setting.
- The hello's patch list is now `0101-0130` (it had stayed `0101-0127`); the build keys are variables (`s_netHelloPatches`,
  `s_netHelloBuild`) so the tests can make another build's recording.
- `cemu/phase3/N3_repro.bat` sets `CEMU_SMASH4_NET_REPLAY_BUILD=any` for all four variants (A - D). `N_replay.bat` stays strict (it
  plays a session's recording on the build that made it); a recording of an earlier run on it is refused with the message naming the
  setting.
- Shipped with it (bats only): run 72's N4 refused at the barrier ("pad: both sides play on kpad0 ... (also: local: here tape, there
  live)"): `N4_join.bat` set `CEMU_SMASH4_NET_LOCAL_PAD=kpad0`, the host's C8 tape's pad. It now plays on the pad the C16 tape used in
  N3 (`kpad1`, Cemu's controller 3), read from `N3J_smash4_probe.log`'s "[net] this side's pad: ... (the tape's reads" line (`kpad1`
  without it), and names the controller; `N4_host.bat`'s text says the same.

Checked here:
- `net_mapping_test.cpp`'s `TestReplayOtherBuild`: a recording made by two real game sessions whose hellos are the probe's with run
  71's `patches` / `build`, replayed with this build's: refused by default ("build: here ..., there ...; patches: here 0101-0130,
  there 0101-0127 (only the build differs: CEMU_SMASH4_NET_REPLAY_BUILD=any ...)"); with `replayAnyBuild` played to its end (302
  frames, every one compared with the recording's checksum, the same states), also mispredicting port 1 (189 loads), the keys let
  through logged and kept; frame 120 corrupted: "differs from its recording at frame 120"; the same build with the setting: nothing
  let through. With the setting still refused when `rpx`, `files`, `gekkonet`, `proto`, `window`, `input`, `seed`, `clockseed` or the
  match differ. `OnlyKeys`.
- `rollback_store_test.cpp`'s `TestGame0130`: the probe in two processes records a match with run 71's patch list and another compile
  time; this build's replay of it is refused by default (the result "not started: ... only the build differs ..."), played with the
  setting, plain and mispredicting port 1 (103 loads): the host's checksums on all 128 compared frames, no desync, the result and the
  on-screen message naming what was let through; with the setting and a gameplay file that differs: refused ("files: here ...").
  `TestNetSettings`: `any` / `ANY` / `same` / a bad value, a replay's setting only.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` and `Smash4Net.cpp` have no warning with `-Wall
  -Wextra`; 0101 - 0130 apply at `29f2f1f` with the workflow's loop (git tree `2ef7863`).

Built with MSVC on Actions: run 47624139783 (commit ee1f063; every step passed). The artifact's `patches-applied.txt` lists 0101 -
0130, `bats-included.txt` has `N3_repro` (with `CEMU_SMASH4_NET_REPLAY_BUILD=any`), `N4_join` / `N4_host` (the C16 tape's pad) with
`N1_host` - `N4_join` and `N_replay` (the same bytes as `cemu/phase3/`), `built-from-commit.txt` says ee1f063, and
`THIRD_PARTY_NOTICES.txt` is in it. (Run 47623425595, commit 3a06d0b, was cancelled: it lacked the N4 bats.)

### 0131: NU's command buffer kept with the save points, its nodes checked (run 72's N4 crash)

Run 72's N4 retry (two Cemus over loopback, 0130) crashed both processes at the same game frame: session 1 frame 2812, re-running
2813 .. 2814, 0.2 ms after the restore of frame 2815 (556 pages), 2 - 3 frames after DK's KO (the checksum log's `RD 2813` /
`RT 2813` lines: the respawn's render data), with no desync before it. Both crash reports: an access violation executing 0x0, guest
lr `0x0373141c`, ctr a data word (host `0x36622640`, guest `0x36626940`), r3 the command buffer's half + 0x140 (host `0x3a040ec0`,
half 1; guest `0x39e40ec0`, half 0: each side on its own save point's half, 0123), r10 its "vtable word" (`0x368df040` /
`0x3662ef40`, addresses in the rendering area). From the minidumps and the RPX:

- `0x037313BC` is NU::CommandManager's group node: it walks its children and calls each through `[[child + 4] + 0xC]`
  (`0x03731404 lwz r10,4(r31)` .. `0x0373141c bctrl`); the command manager (object `0x39e40840`, thread `0x115c6e20`) runs its
  lists the same way at `0x036ED2A8` / `0x036ED318` (`lwz r12,4(r31)`).
- The child was the half's +0x140, the first node queued after the hand-over (the half starts with the list heads): what the restored
  game state's pointer (in the snapshot) pointed at. The command buffer (2 MiB halves at `0x39e40d80` / `0x3a040d80`) is in the
  rendering area, outside the snapshot (0018 / 0020); the live passes after the save point rebuilt the half, and with the layout
  changed by the KO, +0x140 held the last live pass's raw data, not a node. The re-run's draw side wrapped it in a group, handed it
  over and kicked; the command manager called the garbage.
- Run 67's crash (a vtable word 0, the same parity rules) looks like the same thing; run 71's device loss may be (not shown).
- Not proven: which object of the snapshot holds the pointer (the dumps don't hold that memory); the mechanism above fits every word
  the dumps do hold (the command manager's allocator, its lists, the halves, the nodes, the call chain) and 0123's parity held (no slip).

The fix:
- **`CEMU_SMASH4_RB_CM_KEEP`** (`on`, the default): each save point keeps the half in use from its start to its write pointer (+0x3C:
  the list heads and the step's nodes), the lists being built (+0x44 .. +0x70) and the small allocator at +0x74 (its half to its write
  pointer); at most 1 MiB. A restore whose half in use is the save point's (0123 keeps it so) and whose command manager is idle (waiting
  on its condition, queue +0x12C) puts them back when they differ, and tells the buffer cache. `count`: compared and counted, not put
  back; `0` / `off`: not kept.
- **`CEMU_SMASH4_RB_CM_GUARD`** (on; `0` / `off`): the command manager's three node calls (`0x03731404`, `0x036ED2A8`, `0x036ED318`) are
  hooked, only when their words are the expected ones: a node whose vtable word isn't in the game's data or whose function isn't code
  is not called and its loop is left (the rest of that list skipped): a stale node costs one frame's draws, not the process.
- The crash report names a ctr that isn't code: `; 0131: ctr ... isn't code (a call through a word read from data; r3 ... (NU's
  command buffer's half H +0x..): r3's words; [r3 + 4] ...: the vtable's words)`.
- The hello's patch list is `0101-0131`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_CM_KEEP` | `on` (default; 0144: `off` for host / join when unset), `count`, `off` / `0` | `count`: kept and compared at the restores, not put back; `off`: not kept |
| `CEMU_SMASH4_RB_CM_GUARD` | on (default; 0144: on for host / join when unset, whatever else is set), `off` / `0` | `off`: the command manager's node calls not hooked |

Lines: at start `[rb] 0131: NU's command buffer's half in use at each save ... kept with the save point and put back by a restore on
that half (on, the default); the command manager's nodes checked before it runs them ...`; the first 8 restores that differ `[rb]
0131: the restore at frame K to save point P: NU's command buffer's half H (0x...) as the save left it differs: N of its M words (the
first at +0x..: ... now, ... at the save), the write pointer +0x.. now, +0x.. at the save, the lists being built the same /
different: put back`; the first 16 skipped nodes `[rb] 0131: the command manager's node 0x... (NU's command buffer's half ...) not
run at 0x... (...): its vtable word 0x... isn't the game's; it and the rest of its list skipped; frame F, re-running A .. B, T ms after
the restore of frame R` (and a `# 0131:` line in the checksum log); every 600 frames and at the end `[rb] ... 0131: NU's command
buffer's half in use kept with the save points (CEMU_SMASH4_RB_CM_KEEP=on): saves ..., restores ...: as the save point left it ...,
different ... , put back ...; on the other half ..., the command manager not idle ..., not kept ...; the nodes it runs
(CEMU_SMASH4_RB_CM_GUARD=on): checked ..., not run ...`. Run 73: "put back" should follow "different" and "not run" stay 0; a "not
run" means a stale node the keep didn't cover (its line names where).

Checked here:
- `rollback_store_test.cpp`'s `TestCmKeep0131`: 0123's draw-side model with each draw pass laying out raw data of a length changing by
  frame before its node (tagged with its frame): a straight run (every node checked the right one); stress sessions of 1500 frames, a
  correction at every update (1495 batches, 4 frames each with 0123): on, every node run after a restore is the one the restored state
  expects (7464 checked, 0 raw, 0 another frame's; 1495 restores different, 1495 put back) and the state ends as the straight run's;
  `count` and `off`, 597 batches run the raw data (the crash); 0123 counted only (the other half), nothing put back. One restore by
  hand: not put back with the command manager running or waiting on another queue; put back (bytes, write pointer, lists, the small
  allocator); `count`; the other half; not kept; no object. The guard at all three sites (a valid node; run 72's address; run 67's 0;
  a function that isn't code; no node), installed only on the expected words, and off. The crash report's note. The settings.
- `TestGame0130`'s patch list `0101-0131`; `run_net_mapping_test.sh` passes.
- Both test files pass, the store test also with AddressSanitizer and UBSan; no new warning; 0101 - 0131 apply at `29f2f1f` and give
  the patched tree (git tree `643ffd4`).

### 0132: the restore's put-back merged with the live frame's scene nodes (run 73's choppy N4)

Run 73's N4 (two Cemus over loopback, 0101 - 0131) passed DK's KOs with no crash and no desync, but "now it's drawn extremely laggy at
60fps. All elements of the game seemed laggy during the match" and "The game wasn't running slower, it was very choppy though"
(`docs/rollback-phase3.md`, "Run 73: N4 passed the KO, but choppy (0132)"). From both sides' logs:
- 0063: 59.5 - 59.7 presents a second, 17 - 38 late per 600 (run 72: 27 - 33), the longest ~31 ms: the presents' pace is run 72's.
- 0131: every restore "different" and "put back" (380 - 435 per 600), none on the other half or with the command manager busy, no node
  not run; each restore line "the write pointer +0xd180 now, +0x1e00 at the save" (the first word different +0xa8: 0 at the save,
  now `0x3a042ba0`, half 1's +0x1e20); the saves 7.7 - 8.1 KB on average (most hold 0x1e00 bytes), 58 KB at most; the copies small.
- 0129's draws checked per 600 frames in the match: 37 - 51 thousand (guest), 41 - 48 thousand (host), against run 72's 135 - 145
  thousand (0129, smooth) with the same rollback rate (~410 restores per 600 in both). Run 72: ~233 draws a frame; run 73: ~233 for the
  ~190 frames without a restore and none for the ~410 with one.

The cause. The main loop kicks the scene render (`core0_scene_render`) right before the step (0030, 0065's marks: draw wait, its return,
kick, step, step return, save). The render adds its scene's nodes to NU's command buffer's half in use (~0xB380 bytes, past the step's
~0x1E00) and links them into the half's lists (+0xa8 is one of the list heads) while the step runs and after it returns; the next draw
side hands the half over and the command manager runs it, which is where the frame's draws come from (re-run passes, whose renders are
skipped (0023), draw nothing: run 72's ~233 draws a frame were all live). So the live save at the step return (K + 1) holds the step's
part (0x1E00), and the rollback waits for the render (0032 / 0035) before the restore: the half then holds 0xD180. 0131's restore put the
write pointer, the lists and the bytes back to the save point's: the render K's nodes were unlinked and the re-run's draw side allocated
over them. The batch's first hand-over (the re-run of p0 - 1's draw side) is the present the live render's credit makes the one shown
(0040), and it drew no scene: the screen showed the picture before it again, at every restore (two frames of three), at a steady 60
presents a second. The keep's copy cost (7.7 KB a save) and the presents' pace are not it.

The fix:
- **`CEMU_SMASH4_RB_CM_MERGE`** (on, the default; `0` / `off`: 0131's put-back): a restore merges three copies of the half: the save point's
  (P: what the restored state points at), the live save made at this step return (B: the batch's K + 1, the latest keep, on this half) and
  the half now (L). A word the live run wrote after B (L != B: the render's links) stays as it is; any other word up to P's write pointer
  takes P's value (0131's protection: every node of the save point's step part as it left it); past P's write pointer the half stays as it
  is (the render's nodes), and the write pointer stays the live one when it is further on (P's where the live one is short of it). The
  lists being built (+0x44 .. +0x70) and the small allocator at +0x74 the same. Nothing is written unless all of it merges.
- Not merged, put back whole as 0131 (that frame's scene dropped, counted, the first 8 logged): a word P and the live run both changed
  from B; the render's nodes past B's write pointer where P's part reaches (the step part shrank since the save point: run 72's crash
  case, where both can't be at the same addresses); no live save B at this step return on this half.
- A list word the live save already held another way (the render linked before the step returned) is put back to P's: those nodes are
  dropped (counted: "a list the live save already held another way").
- The presents' draws: 0129's guard counts each draw on Latte's thread and each present reads the count since the one before: right after
  a restore (a restore since the present before) or not, the average, none, under a quarter of the usual (an average of the presents
  after no restore). A present right after a restore with no draws is a stale picture.
- The keep's copies timed: at the saves, at the restores.
- The hello's patch list is `0101-0132`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_CM_MERGE` | on (default), `off` / `0` | `off`: a restore puts the half back whole, as 0131 |

Lines: at start `[rb] 0132: a restore's put-back merged with what the live frame's scene render added after the live save (on, the
default) ...; presents counted by the GPU's draws since the one before`; the first 8 restores `[rb] 0132: the restore at frame K to save
point P: NU's command buffer's half H merged: the save point's words put back N (its part to +0x..), the live run's words kept M (written
after the live save, +0x..), the live nodes past it kept (+0x.. .. +0x..), the write pointer +0x..; the small allocator ...` or `... not
merged: <why> (<where>); put back whole as 0131 does (the write pointer ... now, ... at the save point, ... at the live save): the live
frame's scene nodes past +0x.. are dropped`; every 600 frames and at the end, after 0131's line, `[rb] ... 0132: NU's command buffer at
the restores (CEMU_SMASH4_RB_CM_MERGE=on): merged with the live frame's scene nodes N (the save point's words put back ..., the live run's
words kept ..., the live nodes past the live save kept ... bytes avg; a list the live save already held another way ...), put back whole
as 0131 (that frame's scene dropped) F: the live nodes reaching into the save point's part ..., a word both changed ..., no live save to
compare with ...; the keep's copies: at the saves ... ms avg (... max), at the restores ...; presents by the GPU's draws since the one
before (0129's guard on): right after a restore R (D draws avg; none Z, under a quarter of the usual T), the others O (... avg; none ...,
under a quarter ...)`. Run 74: "right after a restore" should draw as many as "the others" with "none" near the "put back whole" count,
and 0129's draws checked back near run 72's (135 thousand or more per 600 frames in the match).

Checked here:
- `rollback_store_test.cpp`'s `TestCmMerge0132`: 0131's draw model with the live frame's render: three nodes added past the write pointer
  after the live save and linked into the half's list (its head cell in the half's first 0x40 bytes, its tail at +0x4C), a present credit
  per render (0040), each hand-over's list the picture shown when there is a credit; the step part's length changing every 50 frames. The
  straight run: 1500 renders, 1500 presents, each its own frame. A correction at every update (1495 batches of 4 frames): merged 1459, put
  back whole 36 (the step part shrank), every present shown the latest render's frame once but those 36 (none older, none repeated, no bad
  list), every node run after a restore the one the restored state expects (7464 checked), the state the straight run's. 0131's put-back
  (`CEMU_SMASH4_RB_CM_MERGE=0`): a stale present after every one of the 1495 restores (run 73). The keep off: the presents right, 116 raw
  data nodes run (run 72's crash) and 1376 of another frame. Renders before the live save on 15 frames: those lists put back (15), their
  presents stale, nothing else. Then the word rules (kept, put, both changed, the overlap, past the live write pointer), one restore by
  hand (merged in place: the save point's part, the render's link and nodes, the write pointer; no live save at this step return; off),
  the presents' draw counts (none / under a quarter, after a restore or not; not counted with the guard off) and the setting.
- `TestCmKeep0131` unchanged in its counts (the merge on, no render in its model); `TestGame0130`'s patch list `0101-0132`;
  `run_net_mapping_test.sh` passes.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`;
  0101 - 0132 apply at `29f2f1f` and give the patched tree (git tree `4efa8dc`).

What this can't show here: that the render's nodes are the only words the live run writes into the half after the live save (the model
has it so; the logs' first difference, a list head at +0xa8 pointing at +0x1e20, fits), and how often the step part shrinks across a
batch in a real match (each one a frame's scene dropped, as 0131): run 74's `0132:` line counts both.

Built with MSVC on Actions: run 47632087922 (commit 95edeab; every step passed), artifact 15980388024 (`cemu-smash4-windows-x64`,
sha256 `d53ab448c1bf390f6eafb3bc19a7fbdfb32e93176dcf68e5f33e2c695fe12b4c`). Its `patches-applied.txt` ends with
`0132-smash4-cm-merge-render-nodes.patch`, `built-from-commit.txt` says 95edeab, and `THIRD_PARTY_NOTICES.txt` is in it.

### 0133: the merge off, the batch's last re-run render made instead (run 74's crash after GO)

Run 74's N4 (two Cemus over loopback, 0101 - 0132) crashed on both sides right after GO, at the same game frame (guest 278, host 277,
each re-running two frames ~0.2 s after a restore), with identical registers (`docs/rollback-phase3.md`, "Run 74: 0132 crashed after GO
(0133)"): NU's command manager (r1 `0x115D6D98`) in its draw-item walk, reading guest 0.
- The walk (`0x036DECC4`): a node's slots are bound through the render context's `[[r30] + 0x64]` (`0x036F3AC4`, the slot binder), then
  its draw items run from r28 = `[node + 0xC]` to r27 = `[[node + 0x10] + 0x34]`, each item's next at +0x34, its object at +0x1C called
  through `[[object] + 0x3C]`. The report's r28 `0x3A042420` (half 1 + 0x16A0) and r10 `0x3A042A40` (+0x1CC0, the list's end) are an item
  and its list in NU's command buffer; the read of guest 0 is the item's object word (0) read through at `0x036DEDAC`. The report's pc
  `0x036F3C10` and lr `0x036DED50` are the binder's last import call (ctr `0x00E05D44`, that import's entry in Cemu's trampoline area,
  not data as 0131's note said) and its return into the walk: Cemu's registers are as of that call.
- The draw items are built in the half's step part; the scene render's nodes hold them. 0132's merge kept the render's nodes (and its
  links written after the live save) while it put the save point's step part back under them: where the step part changed between the
  save point and the live frame, the kept nodes pointed into other bytes. The logs' first 8 merges show it: frame 250's (guest) merged
  with a live save already holding the render (+0xD120), nothing kept, 1124 words of the save point's part put back; three others not
  merged because the step part shrank. The merge at the crash itself isn't logged (only the first 8 are).
- Not provable byte by byte: the minidumps hold no guest memory. The registers, the walk's code and 0132's restore lines agree, and the
  test's model (below) shows the merge's crash with renders allocated before the live save and linked after it.

The fix:
- **`CEMU_SMASH4_RB_CM_MERGE` is off by default** (`1` / `on`: 0132's merge, a test only; it turns the last render off): a restore puts
  the half back whole as 0131 (run 73 ran with it: no crash past the KOs).
- **`CEMU_SMASH4_RB_LAST_RENDER`** (on, the default; `0` / `off`): the frame 0131's put-back drops (the live render K's scene: run 73's
  choppiness) comes from the batch. The kick of the batch's last re-run pass (the one that steps K again) isn't marked a re-run kick, so
  0023 doesn't skip its render: it is made as a live pass's is, into the half the first live pass after the batch hands over, and that
  hand-over's present shows the re-run frame K's scene (the corrected one). Its present (0040's credit) is owed until the next live kick
  or a present made while the half being built isn't the one the render began on (the command manager presents the half it runs; the
  batch's last hand-over, which holds no scene, isn't given it). At the restore the live render's present is taken back (only when the
  render the last kick started was made and gave a credit; an owed one from a batch right before is dropped; a present of an earlier
  hand-over the command manager hasn't made yet keeps its credit). One present shown per live frame as before, each with a scene. Needs
  0023's render hook, 0030's kick hook and 0040's rule; else off (said at start). The render costs the batch's end about what a live
  render costs (the next live pass's draw wait, 0039, waits for it).
- **The walk checked** (`CEMU_SMASH4_RB_CM_GUARD`, as 0131's): a hook at `0x036DED68` (`lwz r0, 0x38(r28)`: each item, the loop's back
  edge too; installed only where the word is `0x801C0038`) checks the item: readable, in the half its list's end is in (when both are in
  the buffer), its object readable with a vtable in the game's data and a function in the code at +0x3C; a walk over 1M items (a list that
  doesn't reach its end) too. A bad one ends the walk at its exit (`0x036DEFF8`: the rest of the list not drawn, the frame's draws lost
  instead of a crash), the first 16 logged.
- **The crash note**: a ctr in `0x00E00000` - `0x00FFFFFF` is an import's entry; a pc or lr in the walk or its binder is named with r28 /
  r27 and the guard's counts; every register holding an address in NU's command buffer is listed with its half, offset and 8 words.
- The hello's patch list is `0101-0133`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_CM_MERGE` | off (default), `1` / `on` | `on`: 0132's merge (crashed run 74; turns the last render off) |
| `CEMU_SMASH4_RB_LAST_RENDER` | on (default; 0144: for host / join when unset, on only with `CEMU_SMASH4_RB_CM_KEEP` set on), `0` / `off` | `off`: the last re-run pass's render skipped as the others (run 73's choppy picture) |

Lines: at start `[rb] 0133: a batch's last re-run pass's scene render made, its present the first after the batch; the live render's
present taken back at the restore (on, the default); NU's command buffer at a restore put back whole as 0131 (the merge off, the
default); the command manager's draw items checked before it draws them (0x036DED68): an item whose object isn't one ends its list (on)`;
a bad item `[rb] 0133: the command manager's draw item 0x... (NU's command buffer's half H +0x...) not drawn at 0x036ded68 (the draw-item
walk 0x036decc4, its list's end 0x...): <why> (object, vtable, function); the rest of its list skipped; frame F, ... ms after the restore
of frame R` (16 at most); every 600 frames and at the end, after 0040's line, `[rb] ... 0133: a batch's last re-run pass's scene render
(made, CEMU_SMASH4_RB_LAST_RENDER=on): kicked N, made N, its present given at the next live kick N; at the restores the live render's
present taken back N (a batch's last render's, a new batch right after it, N; none to take back N); presents shown while a batch ran N`,
and after 0132's line `[rb] ... 0133: the command manager's draw items (0x036ded68, CEMU_SMASH4_RB_CM_GUARD=on): checked N, lists ended at
a bad item N (N in the session)`.

Checked here:
- `rollback_store_test.cpp`'s `TestLastRender0133`: 0132's model with a draw item per step node (in the step part) and render nodes that
  hold items (the state's node's, the render's own), the command manager's walk following them (an item that isn't one, or a list into
  other bytes: the crash); the kick (`HLE_RbRenderKick`), the render (`HLE_RbSceneRender`) and each present (`RbPresentByRenders`)
  decided by the probe's own code, the restore's take-back in its restore path. 1500 frames, a correction at every update (1495
  batches), the step part growing and shrinking every 50 frames: no bad item, list or node, no stale present, every frame's scene shown
  once (1500 of 1500, the corrected one where re-run), 1495 last renders made and given, 1495 presents taken back, the state the straight
  run's; the same with the command manager presenting at the hand-over, at the next step return, or after the restore (its vsync wait
  woken), with renders before the live save, and with renders allocated before the live save and linked after it. 0132's merge in that
  last model: 18 lists into other bytes (the crash) and 917 items of another frame; the keep off: run 72's raw-data nodes; the last
  render off: a stale present after every restore (run 73). Then the take-back by hand (only the last kick's render, only its credit; an
  earlier present's credit kept; an owed one dropped; over the cap nothing), the owed present given at the live kick or at a present of
  the render's half, the guard (good item, run 74's 0 object word, a word that isn't a vtable, a function that isn't code, the other
  half, unaligned, a list over 1M items), the crash note on run 74's registers, the install, the settings.
- `TestCmMerge0132` with the merge set on explicitly; `TestGame0130`'s patch list `0101-0133`; `run_net_mapping_test.sh` passes.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0133 apply at
  `29f2f1f` and give the patched tree (git tree `8bcd651`).

What this can't show here: the game's own order of the command manager's present against the next hand-over (the model covers three
orders; a command manager that presents the batch's last hand-over after the next hand-over flipped the halves would show that frame
stale and the next one late, counted as "presents shown while a batch ran"), and the render's cost at the batch's end in a real match
(0039's draw wait and 0063's presents a second say).

Built with MSVC on Actions: run 47638704041 (commit 903c005; every step passed), artifact 15984000248 (`cemu-smash4-windows-x64`,
sha256 `8c017eefc0a9a94bf3a625aec68535effa0127561645cd06c28bffde3f7298c0`). Its `patches-applied.txt` should end with
`0133-smash4-last-render-merge-off.patch` and `built-from-commit.txt` say 903c005.

### 0134: the batch's last re-run pass's display lists built in place (run 75's choppy tags and effects, its GPU crash)

Run 75's N4 (two Cemus over loopback, 0101 - 0133): "DK and Mario and their effects look choppy now as opposed to the entire game", "the
tags looked choppy too"; then the guest crashed on the GPU thread at frame 1786 (`docs/rollback-phase3.md`, "Run 75: the stage smooth,
the fighters choppy (0134)").
- The clip, measured frame by frame: the stage scrolls smoothly and Mario's body with it; the P2 tag above him jumps against both by about
  two frames of the camera's motion (along it, not across), in runs, where rollbacks happen, none with the camera still. Mario is local;
  the camera follows DK, whose inputs are predicted.
- The logs: 0039's "calls of lists last built in a re-run pass" 336 / 559 per 600 frames (host 334 / 502 / 624) against 5 - 18 in run 71
  (no last render): about 1.3 a batch; 0057's placeholder words in lists called and in a pending list just before the restore at 1786.
- The crash: Cemu.exe+0x36a2e4 (Latte's command processor), RDI `0x00000000EFBEFECA` (0xCAFEBEEF as read), R14 `0x40024`: run 50's P116
  and run 51's P120 exactly (a placeholder word of a display list indexing a table), then a read of 0x48 on another thread and abort().
  All Cemu.exe frames: not the capture tool's hook.
- The cause (mechanism from the code and the counts; each jump's link inferred): the logic thread's draw side of frame f builds its lists
  (the effects and the tags, ~6 GX2 draws a live frame) into NU's arena f % 3 (`0x135D0EE0` / `0x13650F00` / `0x136D0F20`) and the list at
  `0x0E206260`. At a restore the live lists of K - 2 and K - 1 are pending, and in batches under 4 frames (0057's auto) a re-run pass's list
  over a pending one goes to 0055's scratch buffer. 0133's last render calls the lists of the draw side before its kick (frame K - 1,
  always over the pending K - 1 list, so always redirected) at their arena addresses, which still hold the live K - 1 list built on the
  predicted inputs, with the re-runs' writes past the redirect on top (0057's H2: placeholder blocks, filled only by made renders). The
  corrected scene was shown with the predicted frame's effects and tags; a list with placeholders no render filled could reach the GPU.

The fix:
- **`CEMU_SMASH4_RB_LAST_LISTS`** (on, the default; `0` / `off`: 0133's redirect, counted): the lists the batch's last re-run pass begins
  (its draw side, `s_frame + 1 >=` the batch's last frame outside the step, and its step) are built in place over the pending list, as a
  live pass's: what the presented render calls is that pass's own list, filled by that render. Needs 0133's last render (else as 0057
  decides) and 0055's redirect. The command manager's calls into pending lists during the batch keep 0057's copies; 0131's put-back and
  0133's last render (the merge off) are unchanged.
- **Counted by the lists the presents call**: at the batch's end the lists its re-run passes left in the scratch buffer are noted (a live
  pass beginning a list there takes its range back); the command manager's calls after the batch into a list the last pass built in place
  and into one left in the scratch buffer (its arena holding another frame's list; with placeholder words), and the presents shown with
  such calls (the batch's first present, later ones). The first 8 calls into another frame's list are logged.
- **The crash note** flags a host register holding 0xCAFEBEEF (as read or swapped), with the session's count of calls into another
  frame's list and the last one's address.
- The hello's patch list is `0101-0134`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_LAST_LISTS` | on (default), `0` / `off` | `off`: the last re-run pass's lists over a pending one go to the scratch buffer as 0133 (run 75's choppy tags and effects) |

Lines: at start `[rb] 0134: the display lists of a batch's last re-run pass built in place: the render 0133 makes calls them after the
batch, so its arenas hold that frame's lists (on, the default); presents counted by the display lists they call after a batch`; a call
into another frame's list `[rb] 0134: a display list a re-run pass built in the scratch buffer called after its batch: 0x... (0x... bytes)
by thread ..., frame F: its arena holds another frame's list[, N placeholder words (0xCAFEBEEF)] (CEMU_SMASH4_RB_LAST_LISTS=...)` (8 at
most); every 600 frames and at the end, after 0133's line, `[rb] ... 0134: the display lists of a batch's last re-run pass
(CEMU_SMASH4_RB_LAST_LISTS=on): built in place over a pending list N, left in the scratch buffer N; after the batches (N): the command
manager's calls into a list the last pass built in place N, into a list a re-run pass left in the scratch buffer (its arena holding
another frame's list) N (with placeholder words N); presents after a batch N: calling the last pass's own lists N, calling another
frame's N; later presents calling another frame's N`.

Checked here:
- `rollback_store_test.cpp`'s `TestLastLists0134`: the draw side of each frame builds a list in its arena (frame % 3) and one at a fixed
  address, each with a header (frame, build, version: the predicted inputs live, the corrected ones in a re-run) and a placeholder block
  the game writes through its own pointer (past the redirect) and the made render fills; the redirect (`RedirectDisplayList`), the
  pending lists (`RbDkAtRestore` / `RbDkAtBatchEnd`), the kick, the render and the present (`HLE_RbRenderKick`, `HLE_RbSceneRender`,
  `RbPresentByRenders`) and the calls (`OnGpuCommandMemory`, `CalledDisplayListAddress`) are the probe's own code. 3000 frames,
  rollbacks of 1 - 4 frames (2004 batches): with 0134 no presented render calls another pass's list or a placeholder, every batch's first
  present shown with its own lists; with `LAST_LISTS=0` (0133) 1497 of the 2004 batches' first presents (those under 4 frames) call the
  predicted frame's lists, 1025 with placeholder words, and the probe's counts match the model's; no last render: none. Then the crash
  note on run 75's registers and the setting.
- `TestGame0130`'s patch list `0101-0134`; `run_net_mapping_test.sh` passes.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0134 apply at
  `29f2f1f` and give the patched tree (git tree `adab528`).

What this can't show here: that the tags' jumps in the clip are these calls frame by frame (the model shows the mechanism and the logs
the count; run 76's 0134 line says whether any present still calls another frame's list), and whether anything else on the render side
reads from another frame. Batches of 4 frames were already built in place (0057's auto) and aren't counted as the last pass's own.

Built with MSVC on Actions: run 47645109255 (commit e425038; every step passed), artifact 15986625253 (`cemu-smash4-windows-x64`,
sha256 `9acf93c4aa23261f32f8a1f39c0c73bbb7822485ba8311e4ec80ef6997a02edf`). Its `patches-applied.txt` should end with
`0134-smash4-last-pass-lists-in-place.patch` and `built-from-commit.txt` say e425038.

### 0135: the redirect at every depth (run 76: the fighters a frame behind after the 4-frame batches)

Run 76's N4 (0101 - 0134): no crash, no delay felt, "N4 still looks choppy"; with the host's shader cache copied to the guest, "the
characters and effects are still choppy" (`docs/rollback-phase3.md`, "Run 76: the fighters a frame behind after the deep batches
(0135)").
- The clip (the guest's, 172 frames), measured frame by frame: the match timer read on every frame gives 182 game frames over 184
  vsyncs (one repeat, one skip; the rest is the recorder's jitter), so the pacing is right (0063: 59.04 presents a second); the stage
  scrolls smoothly; on single frames the P2 tag and Mario's body (the local fighter) stand about one frame's motion behind the stage and
  catch up on the next.
- Matched with the guest's checksum log through the timer (session frame = 220 + 3600 - the frames left, within one or two), those
  frames are the presents right after the batches of 4 frames (`K` lines 1137, 1140, 1143 against lag frames 1136, 1139, 1142; also
  near 979 and 1125); the 10 frames 1126 - 1135, each after a batch of 2, show none. 0134's counts agree: every present after a batch
  calls the last pass's own lists or (the "other 25 %") comes after a batch 0057's auto built in place (54 per 600 frames) or one with
  no pending list (41).
- The only path the probe takes for batches of 4 frames or more, and not for shorter ones, is 0057's `CEMU_SMASH4_RB_DL_REDIRECT=auto`:
  every re-run pass builds in place, the first (the draw side of K - 4) over the arena of the pending live K - 1 list.
- Established: the pacing, the lag frames and their match with the deep batches. Inferred: that the in-place earlier passes cause it.
  The mechanism isn't known: Mario's body is drawn by the scene render thread, not by the logic thread's lists, so something those
  passes write besides the lists (or their order against the render) would have to carry it.

The fix:
- **`CEMU_SMASH4_RB_DL_REDIRECT` defaults to on**: 0055's redirect at every depth, the batch's last pass in place (0134), so a batch of 4
  frames or more builds its lists as a 2-frame one does (which run 76 shows clean). `auto`: 0057's (in place from 4 frames); `0` / `off`:
  never redirected. Run 51's crash with the redirect at 4 frames (P120) was before 0057's copies, which stay on.
- **Counted** every 600 frames after 0134's line: the batches by the frames re-run (1 / 2 / 3 / 4+), those 0057's auto built in place,
  and the presents right after them by length, calling the last pass's own lists.
- The hello's patch list is `0101-0135`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_RB_DL_REDIRECT` | on (0135's default), `auto`, `0` / `off` | `auto`: 0057's in-place build from 4 frames (run 76's lag frames) |

Lines: at start `[rb] 0135: a batch's re-run passes' display lists over a pending one built in the scratch buffer at every depth, the
last pass's in place (on, the default); batches and the presents after them counted by the frames re-run`; every 600 frames and at the
end, after 0134's line, `[rb] ... 0135: batches by the frames re-run 1 / 2 / 3 / 4+: N / N / N / N (CEMU_SMASH4_RB_DL_REDIRECT=on; built in
place by 0057's auto N); presents right after them 1 / 2 / 3 / 4+: N / N / N / N, calling the last pass's own lists N / N / N / N; after a
batch built in place N`.

Not changed (`docs/rollback-phase3.md` says why): the rollback rate. On N4's simulated 50 ms link every frame run on a prediction is
re-run, because the pad record carries its frame's tag and GekkoNet compares whole records; the recordings show the inputs changed on
34 % (port 1, the tape) and 9 % (port 2) of frames. The batches of 2 frames on every frame present cleanly, so the rate isn't what shows.

Checked here:
- `rollback_store_test.cpp`'s `TestDepth0135`: 0134's model (LlSoak) with rollbacks of 1 - 4 frames, 2004 batches, 507 of 4 frames.
  With 0135: no earlier re-run pass writes over a pending list where it lies, at any depth; every present after a batch calls the last
  pass's own lists (472 / 528 / 497 / 507 by length, as many as the batches); no other frame's list, no placeholder. With `auto`: the deep
  batches' earlier passes write over the pending lists 2535 times, and the presents after them aren't counted as the last pass's own (507
  after a batch built in place). The setting. The model holds no fighter data: the lag itself isn't reproduced here (the clip and the
  log are the evidence).
- `TestGame0130`'s patch list `0101-0135`; the game tests (two processes, replays, mispredicting) pass with the new default;
  `run_net_mapping_test.sh` passes.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0135 apply at
  `29f2f1f` and give the patched tree (git tree `1d9f137`).

Built with MSVC on Actions: run 47677167173 (commit f46cbc0; every step passed), artifact 16000197278 (`cemu-smash4-windows-x64`,
sha256 `5864d95d2c6a25edd83ada95f381b9f29fc12e2afa86c1edd7b92fde26f7a211`). Its `patches-applied.txt` should end with
`0135-smash4-redirect-every-depth.patch` and `built-from-commit.txt` say f46cbc0.

### 0136: the frame tag out of GekkoNet's input compare (run 77: both fighters choppy on both sides)

Run 77's N4 (0101 - 0135; the files sent are the guest's, N4J: `join`, port 2, its pad `kpad1`; it ended at battle frame 2039 when the
host was closed): no crash, no desync, "both characters appeared choppy for both the host and the guest" (`docs/rollback-phase3.md`,
"Run 77: both fighters choppy on both sides (0136)").
- **Not a regression from 0135**: its counts are as meant (built in place by 0057's auto 0; no present calling another frame's list or a
  placeholder, 0134's "another frame's 0"); the pacing is run 76's (600 presents per 600 frames, 59.0 - 59.2 a second).
- **What run 76 and 77 share is the rollback rate**: a batch on 63 % of the guest's frames (251 / 367 / 379 per 600; run 76 about 73 %),
  20 % of them 4 frames long. And the local fighter is choppy too, whose inputs are never predicted (its side has them at once): the
  choppiness goes with the batches themselves (each re-run and its present), not with what a correction changes. Run 76's "2-frame
  batches look clean" was one 10-frame stretch of the clip; run 77's report covers the whole match.
- **The rate is 0125's frame tag**: the pad record carries its frame's low 6 bits (flags bits 2 - 7) so the probe can tell a prediction
  (GekkoNet repeats the last record that came, its tag the old frame's), and GekkoNet compares whole records (`memcmp`), so no prediction
  ever matches and every frame run on one is re-run. The recording: the records (tag aside) change on 46 % of the frames for port 1 (the
  C8 tape) and 4 % for port 2 (the user); 43 % of the guest's batches re-ran inputs that were right (the host's, which predicts port 2,
  about 80 % in run 76).
- **Not settled**: why the presents right after a batch called the last pass's own lists less often than in run 76 (0135's count: 2-frame
  batches 60 - 69 % against run 76's 83 - 91 %; 4-frame 80 / 62 / 23 % over the match). 0136 counts the rest (below).

Confidence: high that 0135 didn't regress and that the batches go with the chop (both fighters, both sides, local inputs included);
medium that cutting their number is the fix (the render path of a batch's present isn't understood): run 78's A/B settles it.

The fix:
- **`CEMU_SMASH4_NET_TAG=input`** (the default): the pad records carry no frame tag (flags bits 2 - 7 cleared; a filler unchanged), so
  GekkoNet re-runs a frame only when the other side's input differs from its prediction. Expected on N4: the guest's batches on at most
  about 46 % of frames (port 1's changes), the host's on about 4 - 10 %.
- A record can't say then whether it was a prediction (a filler past its side's delay still does), so the checksum log's G lines work
  differently: every frame closes its G line when it runs; a correction bringing other records takes the G line again of each frame it
  re-runs from the first with other records on (`compare_checksums.py` keeps a frame's last G line, the final one); a frame re-run before
  that is compared with its first run as before (a Q line on a difference). Against a reference (`CEMU_SMASH4_CHECKSUM_REF`, the
  host's P1 log) a G line is compared when it's taken, so after the window's first frames (window 0 until the attribution: no
  prediction) the "FIRST MISMATCH with the reference" can name a frame a correction later took again: in N4 it differs anyway (Mario
  played by hand).
- **The match's end** (FighterManager's game-set byte) is noted at a frame's close and decided once the frame is final: at the live save
  `window + 2` frames later (GekkoNet predicts at most the window's frames), so a game set seen on a prediction a correction undoes
  doesn't end the session. The E line then says `(0136: seen at its close, decided at the live save of frame K ...)`.
- **The hello** carries `tag=input` (none in frame mode, as 0125 - 0135): two sides in different modes, or a recording played in the
  other mode, are refused (`tag: here input, there (none)`). `N_replay.bat` plays N4T's recording with `frame`, the others with
  `input`; `N3_repro.bat` (N3's recording, 0128) with `frame`.
- `CEMU_SMASH4_NET_TAG=frame`: 0125's tag (runs 70 - 77), for the A/B: `N4T_host.bat` / `N4T_join.bat` (logs `N4TH_` / `N4TJ_`).
- **Counted**: at the start `[net] 0136: the pad records carry no frame tag (CEMU_SMASH4_NET_TAG=input, the default): GekkoNet re-runs a
  frame only when the other side's input differs from its prediction; ...` (or `... carry their frame's tag (CEMU_SMASH4_NET_TAG=frame,
  0125's) ...`); every 600 frames and at the end `[net] ... 0136: the records' frame tag left out (CEMU_SMASH4_NET_TAG=input);
  corrections made bringing other inputs (the records, their tag aside) N, the same inputs N; G lines taken again after a correction with
  other inputs N; the match's end held until its frame was final N`; and after 0135's line `[rb] ... 0136: presents right after a batch by
  the display lists the command manager called since the one before: the last pass's own N, other lists only N, none N; the other
  presents: some list N, none N` (0135 counted a present as "own" only when it called one of the last pass's lists: this says whether
  the rest called no list at all).
- The hello's patch list is `0101-0136`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_NET_TAG` | `input` (0136's default), `frame` | `frame`: 0125's frame tag in the records (every frame run on a prediction re-run). Both sides the same |

Checked here:
- `rollback_store_test.cpp`'s `TestGame0136`: two processes over loopback UDP (20 ms +- 6, 3 % lost each way), the guest tapping a
  button for one frame every 7, every frame closed as the scene-step hook closes it (`NetGameClose`, `Rb_CloseKind`), in both modes:
  168 frames the same on both sides and the final taken G of every frame the same on both sides and in both modes; re-runs compared
  with a different G 0. Frame mode: 101 / 104 loads, 33 / 77 of them bringing only the tag. Input mode: 61 / 28 loads, all bringing
  other inputs; 237 / 93 G lines taken again. Before the taken-again rule covered the frames after a tap (their records match the
  prediction again, their state doesn't), 20 final G lines differed: that case is the test's. The match's end held until final (decided
  at `N - 8`, the window 6 + 2) in input mode, not held in frame mode. The input-mode recording played back plain and mispredicting both
  ports (2 - 4 frames late: 74 loads, the same final G). A frame-mode recording refused by an input-mode replay and played by a
  frame-mode one; a frame-mode host and an input-mode guest refused at the hello on both sides. The setting (`TestNetSettings`).
- The game harness's re-run frames now take `RBK_PREDICTED` when run on a predicted record, as `Rb_OnFrameStart` does.
- `TestGame0130`'s patch list `0101-0136`; the other game tests pass with the new default; `run_net_mapping_test.sh` passes.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0136 apply at
  `29f2f1f` and give the patched tree (git tree `cf1b55e`).
- Not reproduced here: the chop itself (the harness has no renderer). Run 78 is the evidence.

Built with MSVC on Actions: run 47803163279 (commit 2d57221; every step passed), artifact 16054110505 (`cemu-smash4-windows-x64`,
sha256 `aba3a9fb7eda58069a1bc3274201bbaad1eea6714f99a8f7534bb12ec9755c98`). Its `patches-applied.txt` should end with
`0136-smash4-net-input-tag.patch`, `built-from-commit.txt` say 2d57221, and `bats-included.txt` list `N4T_host.bat` / `N4T_join.bat`.

### 0137: the input delay from the link (run 78: DK still choppy, Mario better)

Run 78's N4 (0101 - 0136, `CEMU_SMASH4_NET_TAG=input`; both sides' files, N4H and N4J, and a clip of the guest's window): no crash,
no desync (ended at battle frame 3828, the match's end), "Mario was somewhat less choppy but DK seemed about the same as before"
(`docs/rollback-phase3.md`, "Run 78: DK still choppy, Mario better (0137)").
- **0136 worked**: a batch on 27 % of the guest's frames (1030; run 77 63 %) and 10 % of the host's (391); corrections bringing the
  same inputs 0 on both sides. The presents after a batch call the last pass's own lists (guest 935, other lists only 95, none 0; host
  350 / 41 / 0); pacing 59.7 (guest) / 60.1 (host) presents a second.
- **What is left are real mispredictions of the other player**, read from the recordings against the K lines (the recording's frame is
  the session's - 2): on the guest every batch has DK's records changing (port 1, the host's C8 tape, an analog stick): buttons or kind
  314, the stick only 716 (by under 0.01 145, under 0.05 112, under 0.2 221, more 238); on the host every batch has Mario's (port 2, the
  guest's live pad): buttons 146, the stick by 0.2 or more 245. Most change nothing: a G line taken again after the batch differs for
  215 of the guest's (21 %) and 133 of the host's (34 %).
- **The clip is the guest's window** (Mario is the local fighter, the P2 tag's), the timer as the clock: the stage and camera are
  smooth; at the present right after a batch the fighters are now and then a frame behind (Mario held still on 24 % of those presents,
  8 % on the others), for batches that changed nothing too. Mario, local on the guest and never predicted there, got better because
  the batches fell from 63 % to 27 % of the frames; DK is the guest's remote fighter, corrected by each of its batches (the 21 % that
  change the state snap him), so he looks the same.
- **The rate is the link's**: N4's simulated link holds every packet 50 ms (+- 10) each way, a one-way trip of about 3.5 frames, and the
  input delay is 2: most of the other side's inputs come after their frame ran on a prediction, and the tape's stick moves on 46 % of
  the frames, so a prediction (the last input repeated) is often wrong.

Confidence: high on the numbers and that the remaining batches are the other side's real input changes arriving late; medium that
the remaining chop is per batch (the clip's stall at a batch's present, whose render path is still not understood); the delay cuts
the batches whatever that path is, and run 79's A/B (auto against 2) settles how much it helps.

The fix:
- **`CEMU_SMASH4_NET_DELAY=auto`** (the default): the session starts at 2 (or the setting's number); when the prediction window opens
  (after the attribution, about frame 150 in the real game, before the countdown's end at about 220) each side raises its own delay
  to its one-way trip in frames, `ceil(GekkoNet's average round trip / 2 / 16.7 ms)`, at least 2, at most `CEMU_SMASH4_NET_DELAY_MAX`
  (default 4, 2 - 8): about 4 on N4's link. It waits up to 60 frames for a round trip (GekkoNet measures it every 500 ms) and keeps 2
  without one. Through `gekko_set_local_delay`: GekkoNet repeats this side's last input over the frames added and leaves the next
  old-delay's worth of local inputs out once (before the countdown's end, so no player input is lost); the probe reads the tape's
  record for frame + delay as before, so the tape stays on its frames. Each side decides its own (a mix runs). Replay sessions and
  the frame tag mode keep the delay. A raised delay goes back to the setting's at the next battle.
- `CEMU_SMASH4_NET_DELAY=N`: fixed (runs 70 - 78's 2): the A/B `N4F_host.bat` / `N4F_join.bat` (logs `N4FH_` / `N4FJ_`;
  `N_replay.bat` plays N4F too). `N4_host.bat` / `N4_join.bat` say `auto`.
- **Counted**: at the decision `[net] 0137: input delay D at frame F (CEMU_SMASH4_NET_DELAY=auto, at most M): GekkoNet's round trip X ms
  avg (jitter J ms), a one-way trip Y frames; raised from 2: ...` (or `kept`, or `not measured yet`); every 600 frames and at the end
  `[net] ... 0137: input delay D (fixed | auto, decided at frame F); corrections by what the other inputs changed (changing the game's
  state): buttons N (N), the stick only: under 0.01 N (N), under 0.05 ..., under 0.2 ..., more ...; G lines taken again N, different N;
  GekkoNet's rollbacks by the frames re-run 1 / 2 / 3 / 4+: ...` (a correction's kind is its first frame's: the other side's record
  against the one predicted; it "changes the state" when a G line it took again differs from the frame's first). Run 79 reads per side
  what is still mispredicted and whether it matters, live, without the recordings.
- The hello's patch list is `0101-0137`.

| setting | values | what |
|---|---|---|
| `CEMU_SMASH4_NET_DELAY` | `auto` (0137's default), 0 - 8 | a number: fixed; `auto`: 2 raised to the one-way trip in frames when the window opens |
| `CEMU_SMASH4_NET_DELAY_MAX` | 2 - 8, default 4 | the most `auto` raises it to |

Checked here:
- `rollback_store_test.cpp`'s `TestGame0137`: two processes over loopback UDP (50 ms +- 10, 1 % lost each way, as N4), the guest
  tapping, frames closed as the scene-step hook closes them, the delay fixed at 2 and auto: 188 frames the same on both sides and the
  final taken G of every frame the same; fixed 66 / 23 loads, auto 1 / 6 (delay 4 decided at frame 60 on both sides, the window's
  opening in the test); the counters add up (corrections by kind = batches = rollbacks by depth; G lines taken again = the harness's).
  The auto recording played back ("ended at battle frame 220 with no desync"). The setting and `AutoDelay` (`TestNetSettings`).
- `TestGame0130`'s patch list `0101-0137`; the other game tests pass; `run_net_mapping_test.sh` passes.
- Both test files pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0137 apply at
  `29f2f1f` and give the patched tree (git tree `ad30aaf`).
- Not reproduced here: the chop itself (the harness has no renderer) and the feel of 4 frames of delay. Run 79 is the evidence.

Built with MSVC on Actions: run 47895679792 (commit 669c669; every step passed), artifact 16094819636 (`cemu-smash4-windows-x64`,
sha256 `c98190ac87233f154dbf7fad2aae88bafe3de4509783a541204fe1159ef1cb5f`). Its `patches-applied.txt` should end with
`0137-smash4-net-auto-delay.patch`, `built-from-commit.txt` say 669c669, and `bats-included.txt` list `N4F_host.bat` / `N4F_join.bat`.

### 0138: the delay before GO, frame-mode corrections counted, N4K (run 79)

Run 79 (0101 - 0137): N4F (`CEMU_SMASH4_NET_DELAY=2`, the input tag) and N4T (the frame tag; 0137 keeps its delay at 2), both sides'
files and a clip of N4F's guest window; no desync in either (N4F ended at battle frame 3828, N4T at 3821); the user: "N4F was still
choppy", "N4T was also choppy" (`docs/rollback-phase3.md`, "Run 79: N4F and N4T both choppy (0138)").
- **N4F is run 78 again**: corrections bringing other inputs 1030 on the guest (run 78 1030) and 394 on the host (391), the same inputs 0;
  G lines taken again 620 / 239 (607 / 252). 0137's counters: the guest's by what DK's input changed: buttons 234 (36 changing the
  state), the stick only by under 0.01 262 (16), under 0.05 160 (24), under 0.2 232 (47), more 142 (38): 161 of 1030 (16 %) changed it;
  the host's (Mario): buttons 165 (21), the stick by 0.2 or more 229 (95): 116 of 394 (29 %). GekkoNet's rollbacks by frames re-run
  1 / 2 / 3 / 4+: guest 436 / 569 / 24 / 1, host 165 / 219 / 10 / 0.
- **N4T** (frame tag): 2512 corrections on the guest (1542 bringing only the tag), 2447 on the host (2163), re-running 4700 / 4114 frames
  (1 / 2 / 3 / 4+: 781 / 1291 / 424 / 16 and 1002 / 1233 / 203 / 9). So N4F re-ran 2.8x (guest) and 6.5x (host) fewer frames than N4T,
  and both were choppy: the rate alone at these levels doesn't make it smooth. N4 (auto) takes it to near zero (0137's test: 1 / 6
  loads against 66 / 23); if N4 is still choppy, the batches aren't the cause.
- **The clip** (N4F, the guest's window: the overlay says "this side is port 2"; the timer 0:54.16 to 0:41.80, battle frames about
  570 - 1310; 677 frames, Medal skipping 72): the game showed one repeated frame in 747; no whole-frame freeze. Lined up with the
  guest's K lines by the timer (read per frame), the camera's step departs from its neighbours' by over 2 px on 14 - 15 % of the
  presents right after a batch against 8 % of the others; Mario's tag is too noisy here to tell his steps apart (DK was KO'd at the
  clip's start).
- **N4TJ's log.txt (489 KB)**: Cemu's "Detected error in GPU command buffer", 25 dumps (each walking on 4 bytes and printing the
  buffer): 16 in the display list 0x136D1920 - 0x136D24C0 and 9 in 0x13651900 - 0x13653840, about 35 and 38 s into the battle (battle
  frames about 2100 and 2300). Both are in NU's display-list arenas (blocks 0x136D0F20 / 0x13650F00), the class 0019 counts: the probe
  logged 15 "a display list called ... not a packet" lines on N4TJ, all while re-running (frames 843 - 3658), 2 on N4TH, 1 on N4FH, 0 on
  N4FJ (run 78: 0 / 0). They go with the batch rate and depth (frame mode's 4-deep batches), not with 0137; no crash followed.
- **0137 in both modes**: N4F's 600-frame line says `input delay 2 (fixed)`, its counters add up; N4T's decision line says `input delay 2
  kept at frame 240 (CEMU_SMASH4_NET_TAG=frame ...)`. Two faults:
  - **The window opens at RB_FROM**, frame 240 in the real game (the timer's 0 is about frame 220): `auto` would raise the delay 20
    frames after GO, leaving out 2 of the player's inputs and repeating one over the frames added, not "before the countdown's end" as
    0137 said. Now the decision is made at the session's first frames (window 0 or not: GekkoNet waits for the other side then) as soon
    as GekkoNet has a round trip, at most 60 frames after the first try: before GO.
  - **A correction bringing the same records** (frame mode: the tag only) was counted as buttons (N4TH: buttons 2283, of them 2163 the
    tag only). Now its own count, `the same records (the frame tag only) N`; in frame mode the "(changing the state)" counts and the G lines
    taken again are none by design (a re-run is compared with its first run: the Q lines), and the line says so.

N4K (the user's question why run 72 was smooth at any delay: 0130 didn't keep NU's command buffer, so a restore left the live frames'
scene in it and every live present drew; 0131's put-back for run 72's crash is where the choppiness began):
- **`N4K_host.bat` / `N4K_join.bat`** (logs `N4KH_` / `N4KJ_`): N4 (the delay auto) with run 72's draw path: `CEMU_SMASH4_RB_CM_KEEP=0`
  (the half not kept) and `CEMU_SMASH4_RB_LAST_RENDER=0` (no last render: with the half not put back the live render's present is
  shown, as 0130; 0134's last-pass lists follow it off), `CEMU_SMASH4_RB_CM_GUARD` on. Everything else is today's (0135's redirect,
  0136's input tag).
- **The guards cover both crashes**: run 72's was the group node's child call (`0x03731404 lwz r10,4(r31)` .. `0x0373141c bctrl`)
  through a vtable word that was an address in the rendering area (`0x368DF040`); 0131's guard hooks that load (and the command manager's
  two list runs) and doesn't call a node whose vtable word isn't in the game's data or whose function isn't code: the rest of that list
  isn't drawn that frame. Run 74's was the draw-item walk reading an item whose object word was 0; 0133's check at `0x036DED68` ends the
  walk there. Both are on whatever `CEMU_SMASH4_RB_CM_KEEP` says (`RbCgInstall` reads only `CEMU_SMASH4_RB_CM_GUARD`).
- **Not covered**: a stale pointer that lands on a real node of another frame passes the guard (a real vtable) and is run: wrong draws
  for that pass, not a crash, unless that node's own fields point at bytes a later frame rebuilt. The model counts these.
- **The start line**: `[rb] 0138: the draw path: run 72's (N4K: CEMU_SMASH4_RB_CM_KEEP=0, ...; the last render off (as 0130 ...)); a stale
  node ... stopped by 0131's guard ..., a stale draw item by 0133's walk check ...` (a warning if a guard isn't in place); otherwise `[rb]
  0138: the draw path: NU's command buffer kept and put back by a restore (0131, the default), the last render on, the guards on`. The
  stops are counted in 0131's and 0133's 600-frame lines (`not run N`, `lists ended at a bad item N`) and their first 16 logged.
- The hello's patch list is `0101-0138`.

Checked here:
- `TestGame0137` (auto): the delay 4 decided at frame 15 on both sides, before the window opens at 60; loads 2 / 0. `TestGame0136`'s
  frame mode: the corrections by kind add up to the batches, the same records equal to its corrections bringing only the tag (34 / 70).
- `TestKeepOff0138`: 0133's model (1500 frames, a correction at every update, the step part's length changing every 50 frames: 30 layout
  changes like a KO's) with the nodes carrying vtable words and the items objects, the probe's own guards judging them. N4K (keep off,
  last render off, guards on): 1500 presents shown for 1500 frames, none stale, none repeated, every frame's scene shown once; of 7464
  nodes run after a restore, 80 raw data stopped by 0131's guard (0130 without it: 80 run, the crash), 36 another node and 1376 another
  frame's let through (wrong draws in re-run passes, not shown with the last render off); no list or item that isn't one run. Keep off with
  the last render on: the same counts. The default (keep on): the guards stop nothing, as before.
- Both test files pass, also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes; `Smash4Probe.cpp` has no warning with
  `-Wall -Wextra`; 0101 - 0138 apply at `29f2f1f` and give the patched tree (git tree `99f6268`).
- Not reproduced here: the picture. Run 80 is the evidence.

Built with MSVC on Actions: run 47903889429 (commit b86a272; every step passed), artifact 16099057388 (`cemu-smash4-windows-x64`,
sha256 `cbd09ac95bedcb5eda18b9da798506cc722b40eff2a9d7b36811978ecb2aeef9`). Checked: `patches-applied.txt` ends with
`0138-smash4-delay-before-go-n4k.patch`, `built-from-commit.txt` says b86a272, `bats-included.txt` lists `N4K_host.bat` / `N4K_join.bat`
(the same bytes as `cemu/phase3/`).

### 0139: Orca's delay rule, the press-to-use probe, the heap check by ties (run 82)

Run 82 (0101 - 0138; N6A / N6B: run 81's links with `CEMU_SMASH4_NET_DELAY_MAX=8`): no desync, no crash, "N6A and N6B were very smooth
visually but the input delay was high. The reason for people to use rollback over delay exclusively is to have as low input delay as
possible with game smoothness intact when possible." Their delays were 5 - 7 (the whole one-way trip), nearly every rollback 1 frame
(`docs/rollback-phase3.md`, "Run 82" and "Run 83").
- **`auto` by Orca's rule.** The delay is the fewest whole frames that leave at most `CEMU_SMASH4_NET_ROLLBACK_MARGIN` (1.75, Orca's)
  frames of the one-way trip to rollbacks: `ceil(rtt / 2 / 16.667 ms - margin)`, between `CEMU_SMASH4_NET_DELAY_MIN` (1) and
  `CEMU_SMASH4_NET_DELAY_MAX` (6, was 4). Orca's table: a round trip of 30 / 60 ms gives 1, 100 / 120 ms 2, 166 ms 4, 200 ms 5, 300 ms
  6; run 82's 161 / 168 ms give 4, 204 ms 5 (run 82: 5 / 6 / 7). Decided once, before GO, where 0138 decides it (as soon as GekkoNet has
  a round trip; not measured within 60 frames: the floor). Margin 0 is run 82's rule (`ceil(one-way)`); `CEMU_SMASH4_NET_DELAY=N` is
  still a fixed delay (0 - 8, 0 now allowed). The decision line keeps its start (`[net] 0137: input delay D at frame F (CEMU_SMASH4_NET_DELAY=auto,
  0139's rule: the fewest frames, 1 - 6, leaving at most 1.75 frames of the one-way trip to rollbacks, ...)`) and adds the frames left to
  rollbacks and the press-to-use it gives (D + 1); the session's start line `[net] 0139: input delay ...` names the rule, the heap check
  and the window.
- **The floor stays 1**: 0 would make every input change a rollback of at least a frame even on a LAN (the input is needed in the frame
  it's read), and a 1-frame batch costs 6 - 9 ms with two Cemus on one PC (run 82). **The prediction window stays 6**
  (`CEMU_SMASH4_NET_WINDOW`, up to 8, unchanged): the 1.75 margin keeps rollbacks within about 2 - 3 frames, a deeper batch doesn't
  fit the frame anyway (run 82: 2.4 ms a re-run pass on top of the batch's fixed cost), and 0123 / 0131 / reach were tested at 6. A
  side whose rollbacks go past 6 stalls instead of rolling back further.
- **What delay D costs a press** (read from the code, measured by the probe below and in the test): GekkoNet fixes frame S's inputs at
  the boundary after frame S - 1, and the game reads its pad inside step S, after it. So the record this side hands GekkoNet at the
  boundary after frame K is the pad the game read in step K, and it is used at frame T = K + 1 + D: a press read in frame P is used
  D + 1 frames later, not D (with D = 0 it would still be 1). Offline the game uses it in the step that reads it. Taking the sample at
  the boundary instead would win about 1 ms of the 16.7 (the step is about 1 ms; the draw wait after it 13.5 ms); the real fix,
  GekkoNet's boundary just before the game's poll, moves the point the saves, the restores and 0123's passes sit on: a larger change,
  measured and written up here, not made.
- **The press-to-use probe** (read only; live boundaries only, re-run passes skipped): at each live boundary this side's fighter's
  controller struct (FighterEntry `port - 1` of the fighter manager `0x102F7024`, its object's accessor, ControlModule at accessor +0x24,
  the struct at ControlModule +0xA0) is read: the frames since each button's last press, bytes `+0x51 + 2 n` (MSC `0x2722`; 0 on the
  update that takes a press, +1 per update, held at 0xFE; `+0x50 + 2 n` is the gap between two presses, not used). A record this side
  sends that goes from no button to some is a press: read in frame P (the tape's: its frame T), sent at the boundary after K for frame T;
  the frame G whose boundary finds a counter gone back to 0 (down from the frame before) takes the oldest such press whose T has come.
  The first 16: `[net] 0139: press N: buttons 0x.... read by Cemu (this side's live VPAD / KPAD read) at frame P, sent to GekkoNet at the
  boundary after frame K for frame T (input delay D); the game's counter of button n (struct +0x..) back to 0 at frame G: press-to-use
  G - P frames (T - P to the frame it was sent for, G - T the game's own)`. Every 600 frames: `[net] ... 0139: presses ..., taken by the
  game ..., not within 8 frames ..., presses the game took that no record started ...; press-to-use ... avg (min - max; 0 / 1 / ... / 7+:
  ...), the game's own ... avg, input delay D; the path to the screen (live frames, N): this side's read -> its step's return ... ms, ->
  the draw side's kick ... ms, kick -> the render side's next GX2SwapScanBuffers ... ms, read -> swap ... ms avg (... max; Cemu's own
  presenter after it)`. G - T answers whether Smash 4 uses a frame-old copy of the pad (0: no; 1: one frame more); the path line says
  when the frame reaches the swap (Cemu's own presenter and the display after it aren't seen from here).
- **The batch's fixed cost** (run 82's N6BJ, a restore 2.11 ms: 0023's walk before it 0.87 ms over about 25500 blocks, 0025's ranges
  0.43, the pages 0.41, 0058 / 0059's copies 0.19, 0041 / 0053 0.11). `CEMU_SMASH4_RB_HEAP_CHECK=ties`, the default in a netplay game
  session (`restore` elsewhere, unchanged): the walk has two jobs, 0025's ties (a range left out inside a heap stays out only while the
  used block it was tied to is the same allocation: run 17's damage) and the damage check (nothing found since 0025, runs 18 - 82). The
  ties are now checked at the tied block itself (its header at data - 0x14 a used block, 'UD', of the tied size, its neighbours' links
  pointing back at it and used too, or the heap's head / tail at the ends): the walk's verdict, since used blocks don't overlap. A heap
  with a range not tied yet is still walked for it (0025's own walk). The whole walk runs before the session's first restore and every
  `CEMU_SMASH4_RB_HEAP_WALK_EVERY`-th (30; 1: every restore), so damage is still found, up to 29 restores later. The 0060 line says
  `ties: the walk before X of Y restores, every 30th (0139), 0025's ranges checked at their block N (bad, ms)`. Kept: 0123's even passes
  (every 1-frame GekkoNet rollback re-runs 2 frames; 0131's command-buffer put-back depends on them) and every other guard: no evidence
  they are redundant.
- The hello's patch list is `0101-0139`. Run 83's bats: `N7A_*` (N6B's link, `CEMU_SMASH4_NET_SIM=100,25,2`, the new `auto`), `N7B_*`
  (the same link, `CEMU_SMASH4_NET_DELAY=3`), `N7C_*` (N6A's link, `75,15,1`, the new `auto`: 3 - 4, about run 81's N5A delay of 4 on the same
  link, so N7C against N5A shows what 0139's cheaper batch does at about the same depth).

Checked here:
- `TestNetSettings`: the defaults (auto from 1, at most 6, margin 1.75), a fixed 3 and a fixed 0, the floor and the cap and the margin
  settings, the maximum raised to the floor, a bad margin back to 1.75; Orca's table and run 82's round trips (161 / 168 -> 4, 204 -> 5).
- `TestGame0139`: two processes over 50 ms +- 10 (1 % lost), `auto`: delay 2 / 2 decided at frames 11 / 12 (3 / 3), before GO; a model
  fighter's struct whose counters take the press on the step that reads the pad: press-to-use 3 frames on every press (D + 1 + 0); one
  that uses last frame's read: 4 (D + 1 + 1), the game's own 1 each. The press before the model reads its pad: not taken (counted).
- `TestTies0139`: three tied blocks in a modelled ExpHeap, seven cases (unchanged; the middle block freed and unlinked; freed with its header
  left (merged into a free block); another size at the address; freed and made again the same size; the tail freed; the head freed): the
  ties keep the same ranges as the walk in every case with no walk; the walk runs before restores 0, 30, 60 ...; damage put in between is
  found at the next walk. 25000 used blocks, 175 tied ranges: 0.17 - 0.20 ms a restore with the walk (`restore`), 0.008 - 0.009 ms with
  the ties.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes; `tools/rollback/*_test.py`
  pass; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0139 apply at `29f2f1f` and give the patched tree (git tree
  `6fc4c06`).
- Not confirmed here: the game's own G - T and the path to the screen on real hardware (the probe's lines in run 83 are the evidence;
  the fighter entry index is assumed to be port - 1, the probe logs which struct it reads); that `ties` saves run 82's 0.87 ms in the real
  heaps (the 0060 line's heap check ms); how 4 - 5 frames (N7A), 3 - 4 (N7C) and 3 (N7B) feel and whether they stay smooth.

Built with MSVC on Actions: run 48085960883 (commit 0c8a073; every step passed), artifact 16180019772 (`cemu-smash4-windows-x64`,
sha256 `289fda5daf48c57353e4dac6401c785ffdab87408da0a313894168ec72d85147`, sha1 of the zip `f989174472bd225c747cc2481501391ee4f0a39f`).
Checked: `patches-applied.txt` ends with `0139-smash4-orca-delay-press-probe-ties.patch`, `built-from-commit.txt` says 0c8a073,
`bats-included.txt` lists `N7A_*` / `N7B_*` / `N7C_*` (the same bytes as `cemu/phase3/`), `Cemu.exe` carries the hello's `0101-0139`.

### 0140: run 83's N7A crash (a model's per-bone buffers), the head / face lag probe (run 83)

Run 83 (0101 - 0139; N7A: N6B's link, `CEMU_SMASH4_NET_SIM=100,25,2`, `auto`: delays 5 / 4): "the guest crashed after using medal
repeatedly", and on N7A "DK and Mario were very slightly choppy ... face or head parts would sometimes lag behind slightly"
(`docs/rollback-phase3.md`, "Run 83's N7A result").
- **The crash.** The guest's crash report: frame 2874, at a live save ("the probe last at: a save", outside the step, not re-running, 8
  frames after the restore of 2866), pc 0, lr 0x037168CC, r3 0x417E6F40 (`fffffffc 00000001 00000000 00000100 417cd440 3a37fa40`),
  r30 0x417EFCDC, r31 1. 0x037168CC follows the bctrl of NU::ActorObject's per-bone parameter buffers' release loop (0x03716870, from the
  array destructor 0x03716A94, from the ActorObject destructor 0x0370DF98 when its refcount (+0x44) reaches 0 through 0x0370E1DC): r30
  is the ActorObject 0x417EFC40's +0x9C array (entries of 8 bytes: an NU::ShaderParameterBufferTypeVolatile, vtable 0x102024F0, and a
  stamp; one per bone of the skeleton), r31 the entry. Entry 1's object has a live buffer's words (refcount 1, size 0x100, its GPU
  handle and manager) but its vtable word is 0xFFFFFFFC: the call through [vt + 0x14] went to 0. The checksum log's RT line for frame
  2712 shows 0x417E6F40 was an ActorObject instance 0046 took off a render data it tore down before a restore, which 0060 released 4
  frames later (deleted): the rendering heap (outside the snapshot) later gave the memory to the buffer, and something still holding
  the old instance, or a second free, wrote its first word. Who isn't in run 83's files (the minidump holds no guest memory; no "0140"
  lines then). The save at 2874 is where the probe makes 0020's held teardowns (out of reach), 0021's held releases and 0060's
  deferred releases, so the destructor most likely ran inside one of them.
- **The guards.** At the loop's vtable read (0x037168BC, `lwz r8, 0(r3)`, word 0x81030000) and the array destructor's whole-model
  buffer's (0x03716AD0, `lwz r11, 0(r3)`, 0x81630000) the object is checked (readable, a vtable in the game's read-only data, a release
  that is code); a bad one is left, not released (one buffer leaked instead of a call into data), counted, and the first 16 logged:
  `[rb] 0140: an ActorObject's per-bone parameter buffer not released at 0x037168bc (the per-bone loop): entry 1 of N of 0x... (the
  ActorObject 0x..., NU::ActorObject), its object 0x...: <8 words>: its vtable word isn't the game's (vtable word 0xfffffffc); left as it
  is; the probe's last there: 0x... was <what> at frame F; 0140's scan saw it bad first at the live save of frame K; inside <the probe's
  call>; frame F, re-running ..., X ms after the restore of frame R`, and a `# 0140:` checksum-log line. `CEMU_SMASH4_RB_BONEBUF_GUARD`
  (on; `0` / `off`: not hooked).
- **The probe's own calls named.** 0020's held teardowns and 0021's held releases (out of reach at a save, or 0046's before a restore)
  and 0060's deferred releases run under a name: the crash stage "a game release / teardown the probe makes (0140 names it)", the call,
  its object, model, tag and frame in the crash report (`0140: inside ...`); the instances each lets go are kept in a ring (the last
  512, with the frame and what let them go), which the guard's and the scan's lines and the crash report look up.
- **The scan.** At every live save, before the probe's releases (`CEMU_SMASH4_RB_BONEBUF_SCAN`, on; `0` / `off`): the per-bone buffers
  (and the whole-model one) of every ActorObject the probe knows (instances of render data made in the session, of 0020's held
  teardowns, 0060's waiting) are checked as the guard does; a bad one is logged the first time it is seen (`[rb] 0140: at the live
  save of frame K: the ActorObject 0x... (...) has a per-bone parameter buffer that isn't one: entry i of N 0x...: <words>: ...`): with
  the guard's line that brackets when it went bad.
- **The head / face lag probe.** A mesh part bound to one bone (a face, eyes, a hat: NU::ModelRenderablePart, vtable 0x10200D00, its
  draw 0x036DA9C8) is drawn with the ActorObject's per-bone buffer, filled at draw time from the skeleton's world matrix ([actor +
  0xB4], 0x0370F1C8) times [actor + 0x78] and cached by a stamp: `cmplw r31, r10` at 0x036DAA14 (the entry's +4 against the view);
  equal, the buffer is drawn as an earlier draw filled it. A part with no bone uses the whole-model buffer the same way (`cmplw r31, r0`
  at 0x0370FB08). The skinned body takes the skeleton's matrix palette instead, so the face and the body can come from different copies
  of the pose. Hooked at the two compares and at 0x036DAA64 (the part's LocalToWorld just computed, in r20): per scene render (the
  render after a batch, 0133's last re-run render, apart) each buffer's first draw, how often its stamp already held the render's view
  at that first draw (an earlier render's matrix drawn), and each per-bone matrix computed first in a render against the one the render
  before computed (the same 64 bytes: the bone didn't move), and how many were computed while the logic thread re-ran a batch's frames
  (0030: a batch runs while the live frame renders; if the skeleton's matrices are the re-run step's then, a face drawn from them shows
  a re-run frame's pose; the first 8 logged: `[rb] 0140: a bone-bound part's matrix ... computed by the scene render ... while the logic
  thread re-ran frames A .. B`). `CEMU_SMASH4_RB_BONE_REDO`: `count` (the default: the game's behaviour,
  counted), `on` (after a batch, a buffer already holding the view at its first draw is computed again), `0` / `off` (not hooked). The
  first 8 carried after a batch are logged.
- **The lines.** At start: `[rb] 0140: an ActorObject's per-bone parameter buffers' release (0x03716870, run 83's N7A crash) checked
  ...; their state at the live saves looked at ...; the bone-bound parts' buffers (face, eyes: run 83's head lag) counted ...`. Every
  600 frames two lines: `0140: ActorObjects' per-bone parameter buffers: the release loop ... checked C, not released S (T in the
  session); at the live saves ...: scans, instances (of render data made in the session, of held teardowns, waiting for 0060; not an
  ActorObject, a bad array), buffers, not one B (new N in the session, the first at frame F), another class, ms avg (max); probe calls
  named P` and `0140: the bone-bound parts' buffers (CEMU_SMASH4_RB_BONE_REDO=count): scene renders after a batch A, others L; per-bone:
  draws after a batch / others, first in their render, of them already holding the view (an earlier render's matrix), computed again;
  matrices computed first in their render, the same 64 bytes as the render before; while the logic thread re-ran a batch; whole-model:
  ...` (each pair: after a batch / the others).
- The hello's patch list is `0101-0140`. Run 84's bats: `N8A_*` (N7A again: N6B's link, `auto`), `N8B_*` (N7B: the same link, delay 3),
  `N8C_*` (N7C: N6A's link, `auto`), each with the three 0140 settings at their defaults written out.

Checked here:
- `TestBoneBuf0140`: run 83's object (its six words) in entry 1 of a modelled ActorObject: the loop's guard leaves it (the next entry),
  a live buffer goes through (r8 its vtable), the whole-model guard the same; an object outside MEM2 and one whose release isn't code
  left too. The ring: the latest of two at an address, the 0x400 bytes after it, nothing before it. The scan over render data made in
  the session, 0060's waiting and another class: 2 ActorObjects, 5 buffers, 1 bad (first seen at that save, not again), 1 of another
  class; a count no skeleton has not read; off and outside a session nothing. The crash report's note with run 83's registers names the
  loop, the entry, the words, what let the address go and the probe call it is in. The bone probe: a first draw, a second draw and
  another view in the same render, the render after a batch with the stamp holding its view (drawn as before with `count`, computed again
  with `on`), a live render (not computed again), the same 64 bytes counted, a matrix computed while a batch re-ran counted and logged;
  the whole-model stamp the same (r27 its displaced addi).
  The log lines, the install (only on the expected words) and the three settings.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes; `tools/rollback/*_test.py`
  pass; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0140 applies after 0101 - 0139 at `29f2f1f` (git tree `d23c116`).
- Not confirmed here: which holder wrote the stale word (run 84's guard, scan and ring lines are the evidence); that a skipped
  release has no other effect than one leaked buffer in the game (a buffer whose memory was given to another object is left alone);
  whether the head lag is the stamp cache at all (the counts say whether bone-bound buffers are drawn from an earlier render after a
  batch; if they are not, the candidates in `docs/rollback-phase3.md`, "Run 84", are next); what Medal (the clip recorder) did beyond
  longer stalls.

Built with MSVC on Actions: run 48159576984 (commit c344c4c; every step passed), artifact 16213599379 (`cemu-smash4-windows-x64`,
sha256 `e5d6702588d8303650bb4ebd9f3c74b6c6fc12cec9d925a08533465b9f70aac2`, sha1 of the zip `d65b1ad93826a627a7964e4323e290cacea76aac`).
Checked: `patches-applied.txt` ends with `0140-smash4-actor-bone-buffers.patch`, `built-from-commit.txt` says c344c4c,
`bats-included.txt` lists `N8A_*` / `N8B_*` / `N8C_*` (the same bytes as `cemu/phase3/`), `Cemu.exe` carries the hello's `0101-0140`
and the 0140 settings.

### 0141: the head lag: who writes the bone-bound parts' palettes, and a wait after a batch (run 84)

Run 84 (0101 - 0140; N8A / N8B / N8C: every side ended at battle frame 3828 with no desync, no crash, no 0140 guard or scan line):
DK's and Mario's face or head parts still lag their bodies by a frame now and then. 0140's counts (`docs/rollback-phase3.md`, "Run 84's
result"):
- **Candidate 1 (the stamp cache) is ruled out**: no bone-bound buffer already held the render's view at its first draw after a batch,
  in any of the six logs.
- **"The same 64 bytes as the render before" after a batch is the same game frame drawn twice**, not a stale pose. In the render after a
  batch 75 - 86 % (hosts) / 89 - 92 % (guests) of the bone-bound matrices were the same as the render before computed, 4 - 7 % in the
  others. The render before is the live render K that 0133 drops (its present taken back): it drew the state after step K - 1 as first
  run, and the batch's last render draws that state again as re-run. The share is lower on the hosts, where the re-run changed the
  remote fighter more often (the checksum logs' G lines of a re-run frame against its first run: the remote fighter's hash differs in 44 - 50 % of re-run
  frames on the hosts, 27 - 34 % on the guests, the local one's ~0 %): a stale source would give ~100 % everywhere. The first live
  render after a batch is with the others (4 - 7 %), so fresh too.
- **"Computed while the logic thread re-ran a batch" is 100 % after a batch by construction** (the batch's last render runs beside its
  last re-run step, as every live render runs beside its step), not candidate 2 shown.

Where a bone-bound part reads its pose (from the code):
- The part's draw (NU::ModelRenderablePart, 0x036DA9C8) calls 0x0370F1C8 (the bl at 0x036DAA50, word 0x48034779): with a skeleton
  ([[actor + 0x50] + 0x34] != 0), [actor + 0xB4] (NU::SkinningInfo, vtable 0x10202AAC) vt +0x8C = its +0x40, an NU::MatrixPalette
  (vtable 0x102027EC); vt +0x4C(0) = [palette + 0x34], element 0 (NU::MatrixPaletteElement, vtable 0x102028BC); vt +0x34 = [element +
  0x14] vt +0x64 (NU::MatrixPaletteBufferCommandBuffer, vtable 0x10208BB0: its base +0x10) + [element + 0x18]. Without a skeleton the
  ActorObject's own array [actor + 0x74].
- Both are written by ActorObject::SetBoneMatrices (vt +0xDC, 0x0370F814; the game's model code 0x03423628 calls it at 0x03423680 /
  0x034236B8 with [model + 0x710] or [model + 0x6F4]). The gate 0x0370F2BC -> 0x036EA6FC skips it when the palette's epoch (+0x10 /
  +0x14) isn't behind NU::CommandManager's (vtable 0x10202C50, +0x180 / +0x184, vt +0x6C 0x036EDAF8; +1 at every hand-over, 0x036ED144
  in 0x036ED08C). Otherwise the matrices are copied to [actor + 0x74] and MatrixPalette's update (vt +0x44, 0x036EA5C4) takes a fresh
  buffer from the command manager (0x0371C05C -> its vt +0x4C) and writes them, stamping the epoch: once per epoch.
- The command manager is in the rendering area (outside the snapshot) and its epoch only grows, so a palette written before a restore
  is behind it after: the gate can't keep the pre-rollback pose once the re-run calls SetBoneMatrices. Where SetBoneMatrices runs (the
  step, the draw side, a job, the scene render; the re-run passes' renders are skipped) isn't in the code read: **the cause of the
  visible lag isn't pinned statically.**

0141 measures both ends and waits for the one case that would be the lag:
- **The writer.** SetBoneMatrices hooked at its entry (0x0370F814, `mflr r0`, 0x7C0802A6): every call counted by the thread (the logic
  thread in the step, the logic thread outside it (the draw side), the scene render thread, another), by the logic thread's pass (live,
  re-run, the batch's last re-run pass) and by the gate (written; skipped, already this epoch; no palette: no skeleton). The first 2 of
  each writer kind and the first 2 more in re-run passes logged: `[rb] 0141: ActorObject::SetBoneMatrices (0x0370f814) called by the
  logic thread outside the step (the draw side) (0x... 'name'), frame F, the batch's last re-run pass, lr 0x...: the ActorObject 0x...:
  its palette 0x... (epoch E, the command manager 0x...'s C) written`.
- **The reads.** At each part's read (0x036DAA50), per palette, its first read in a render: rewritten since the render before or not
  (its epoch against the one it had at the render before), rewound (older), the read before not in the render before, its age in
  hand-overs (the command manager's epoch minus the palette's: 0 / 1 / 2 / 3+ / ahead), by the render (after a batch, the first live one
  after it, the others); 0140's "the same 64 bytes as the render before" split by whether the palette was rewritten (rewritten: the
  same frame unchanged; not: the render before's pose, the lag).
- **The fix (aimed at the lag, not proven by run 84's files).** In the render after a batch, a palette that was rewritten between the
  two renders before (an animated one) but not since the render before is waited for before the part reads it: polled every 20 us with
  the lock let go, at most `CEMU_SMASH4_RB_FACE_WAIT_US` (1000 by default, 8000 at most) in all in one render. After 8 waits in a row
  that time out it stops for the session (`[rb] 0141: 8 waits in a row ... timed out (frame F): its writer doesn't come ...`). The first
  8 stale reads after a batch logged: `[rb] 0141: in the scene render after a batch (frame F, re-ran A .. B): the palette 0x... of the
  ActorObject 0x... wasn't rewritten since the render before (...): waited, written meanwhile` / `: waited, still not` / `: not waited
  for (no wait left)`.
- `CEMU_SMASH4_RB_FACE_WAIT`: `on` (the default: measured and waited for), `count` (measured only: the A / B), `0` / `off` (not
  hooked). 0140's counts and settings are unchanged.
- **The lines.** At start `[rb] 0141: the bone-bound parts' palettes (face, eyes: the head lag) measured: their writer (SetBoneMatrices
  0x0370f814) and their reads (0x036daa50); after a batch, one not rewritten since the render before waited for (at most 1000 us a
  render; ...)`. Every 600 frames: `0141: the bone-bound parts' palettes (CEMU_SMASH4_RB_FACE_WAIT=on): written by SetBoneMatrices
  (0x0370f814; written / skipped, already this epoch / no palette): the logic thread in the step a / b / c, outside it (the draw side)
  ..., the scene render thread ..., other threads ...; the logic thread's live passes w / s, re-run passes ..., the batches' last passes
  ...; read by the parts (0x036daa50; after a batch / the first live render after one / others): reads, none before, rewritten since the
  render before, not, rewound, the read before not in the render before; age in hand-overs 0 / 1 / 2 / 3+ / ahead: ...; the same 64 bytes
  as the render before (0140) with the palette rewritten A / N / O, not ...; not a known palette N; waits W (written meanwhile G, timed
  out T, no budget left B), X ms (Y max); the first palette 0x... (in / outside the snapshot), its command manager 0x... (...)`.
- The hello's patch list is `0101-0141`. Run 85's bats: `N9A_*` (N8B again: `CEMU_SMASH4_NET_SIM=100,25,2`, delay 3, the wait on),
  `N9B_*` (the same, `count`: the A / B), `N9C_*` (N8A again: the same link, `auto`, the wait on), with 0140's and 0141's settings
  written out.

Checked here:
- `TestFace0141`: SetBoneMatrices from the logic thread in the step and outside it, the scene render thread and another thread, in live,
  re-run and the batch's last passes, written / skipped by the epoch gate / no skeleton, and its log lines; reads in the render after a
  batch, the first live one after it and the others: none before, rewritten, not, rewound, ahead, an unknown palette, the age
  buckets; 0140's same split through `HLE_RbBpMatrix`; the wait with a writer thread stamping the palette 300 us in (written
  meanwhile), timeouts, no budget left, the give-up after 8 and its line; the stale-read lines; the 600-frame line's text; the install
  (only on the expected words, not with `off`) and the two settings.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes (also with ASan);
  `tools/rollback/*_test.py` pass; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0141 applies after 0101 - 0140 at `29f2f1f`
  (git tree `3be2e79`).
- Not confirmed here: where SetBoneMatrices runs (run 85's "written by" counts say); whether the render after a batch ever reads a
  palette not rewritten since the render before (the "not" count after a batch; 0 with the lag still seen means the lag isn't the
  palette's age, and the next suspect is the per-bone volatile buffers' GPU side or the body's +0x44 source, not looked at here);
  whether the wait helps (N9A against N9B) and what it costs (the "ms" in the waits).

Built with MSVC on Actions: run 48173894417 (commit 3699ea0; every step passed), artifact 16225905322 (`cemu-smash4-windows-x64`,
sha256 `4dc86c51b3f260ac79ec7772d22988b8e103090eac8e6e253d3415c31d616e3b`, sha1 of the zip `132affc58b1909678340bf283776f121c05b50df`).
Checked: `patches-applied.txt` ends with `0141-smash4-face-palettes.patch`, `built-from-commit.txt` says 3699ea0,
`bats-included.txt` lists `N9A_*` / `N9B_*` / `N9C_*` (the same bytes as `cemu/phase3/`), `Cemu.exe` carries the hello's `0101-0141`
and the 0141 settings.

### 0142: run 85's N9A guest crash (a model's member in the rendering area), the rendering heap's frees quarantined, the faces on the GPU

Run 85 (0101 - 0141; N9A only): the guest crashed at frame 2671 (`N9AJ_smash4_crash_s1_f2671.dmp`), the host ended at 2681 ("the
other side left"). The crash: an access violation reading 0x00000015 on the CPU thread, guest pc 0x0341f178 (the block after the
release of the model's +0x790) lr 0x0341ef44 ctr 0x0371b32c, r3 0x41858840, r31 0x13a616c0, not re-running, outside the step, 5
frames after the restore of frame 2666, the probe last at "a save". That is the model teardown 0x0341EE14 (vt +0x4C of the model
classes; the base destructor 0x0341F2EC calls it at 0x0341F318) on the model r31 0x13A616C0 (root heap, in the snapshot): it released
its +0x790 (an NU::ShaderParameterBufferBinder) and read the vtable of its +0x2A0 (an NU::ShaderParameterBuffer at 0x41858840, in the
rendering area, outside the snapshot): its word 0 was 1, so `lwz r11, 0x14(r10)` at 0x0341F18C read 0x15. Run 83's crash was the same
kind (a word 0xFFFFFFFC in an object of that area still held). 0021 holds the teardown's bctrls (0x0341F174 / 0x0341F194 ...), not the
vtable loads before them. The guest's checksums log shows the model's history: `RD 2656 2656 live 2 13a616c0 13912f80` (0046: its
render data made at frame 2656), then four batches that went back past 2656 (`RT 2656 2651`, `RT 2657 2652`, `RT 2658 2655`, `RT 2659
2656`: 0046 tore its render data down before each restore) and re-made it in each re-run (`RD 2656 2656 rerun ...`): a model whose
creation was re-run four times, with the rendering-area objects of each discarded timeline left where they were. Which object its
+0x2A0 pointed at by 2671 (one made in a timeline a restore took back, or a block freed and reused) the files can't say: 0142 records
both.

0142:
- **The teardown's vtable loads guarded.** 15 sites, every word checked against the vanilla v288 rpx (and `tools/rollback/
  check_gameplay_sites.py`), hooked only when all 15 match, each `lwz rX, 0(r3)` before `lwz rY, slot(rX)`, `mtctr rY`, `bctrl`: the
  teardown's 0x0341EF88 / 0x0341F00C / 0x0341F084 (the arrays at +0x750 .. +0x75C, +0x760 / +0x764, +0x774 / +0x778), 0x0341F11C (+0x7A8,
  slot +0x1C), 0x0341F168 (+0x790), 0x0341F188 (+0x2A0), 0x0341F1A8 (+0x748); the base destructor's 0x0341F3C0 (+0x2A0, the model in
  r30); the derived destructors 0x0341DE7C (0x0341DEEC: +0x10880, 4 of them), 0x03429824 (0x03429864 / 0x03429884 / 0x034298A4 /
  0x034298C4: +0x860 / +0x864 / +0x86C / +0x868), 0x03429D44 (0x03429D90) and 0x0342E328 (0x0342E374: +0x14880, 4). In a session the
  object must be readable (at 0x10000000 or above), its word 0 in the game's read-only data (0x10000000 - 0x102F6C00) and the slot it
  calls code; otherwise the code goes on at the load + 0x10: the store that zeroes the member (or, in the arrays' loops, the count's
  reload: the next element). The object is leaked, not called through garbage. Outside a session (or `CEMU_SMASH4_RB_TEARDOWN_GUARD=0`)
  the load is the game's. Counted; the first 16 logged: `[rb] 0142: a model's member not released at 0x0341f188 (the model teardown
  0x0341EE14, its +0x2A0 (NU::ShaderParameterBuffer)): the model 0x13a616c0 (vtable 0x101a0128), the member 0x41858840: 00000001 ...: its
  vtable word isn't the game's (vtable word 0x00000001); not called: the code goes on after the release (the member zeroed, or the loop's
  next element), the object left (leaked); the probe's last there: ... (0140's ring); 0142's quarantine: ...; the game's own call (no probe
  call running) / inside ...; frame F, X ms after the restore of frame R`, and `# 0142: member ... of model ... not released at ...` in
  the checksums log.
- **The rendering heap's frees quarantined.** The rendering area's objects come from NU's graphics allocator: the ActorObjects' creator
  0x0370E9F8 allocates through its allocator's vt +0x1C (size, 0x40), NU::ActorObject's delete 0x0370E164 frees through [+0x48]'s vt
  +0x24; 0x0372E9F0 makes that allocator's heap ("nuGraphicsAllocator/Mem2", options +8 = 1: thread-safe) through 0x036D18F0 ->
  0x036D3E90 -> NU::ThreadSafeTLSFHeapAllocator (vtable 0x1020012C; vt +0x1C 0x036D3CF4 the allocation, vt +0x24 0x036D3D5C the free:
  its lock, then the TLSF at +0x44 frees the block when it's in {start, size} (0x036D47D4) and its 0x40-byte header (+0x10 the size, +0x14
  2: in use) says in use (0x036D4800)). The free's entry (`mflr r0`, 0x7C0802A6) and the allocation's `blr` (0x036D3D58) are hooked when
  their words and the vtable's two slots match. A free by the logic thread while rollbacks run, or inside one of the probe's calls into
  the game (0020 / 0021 / 0022 / 0046 / 0060), of a block of that heap in the rendering area isn't made at once: the block stays in use
  (nothing else can get it), its bytes (not the header) are poisoned with 0xDEADB10C (`keep`: left as they are, a copy kept), and it is
  freed at a live save once out of reach (its tag + max(depth, delay) + 2 < k) and at least 4 saves after the live save of the last batch
  that went back past it, its bytes put back first. A restore drops nothing (the area isn't restored). One that takes back a game's free
  puts its bytes back (the restored frames may read them) until the re-run frees the block again (held and poisoned again, not a double
  free); a block the re-run doesn't free again is **given back to the game** when out of reach, not freed: the timeline that went on still
  holds it (as run 85's model may have held its +0x2A0). A second free of a held block (any thread) is a double free: not made, counted,
  logged (`[rb] 0142: a double free of 0x... (... held since frame F: ...) by ... : not made`). At the release the bytes are compared: a
  changed word is a stale writer (`[rb] 0142: a held block written after its free: 0x... (0x... bytes, freed by ... at frame F, tag T), N
  word(s) changed by frame G (the live save of frame K), the first at +0xO: +0xO = 0x... (was 0x...)`). Held bytes are capped
  (`CEMU_SMASH4_RB_QUARANTINE_MB`, 16 MiB): past it the oldest are freed early, logged. Everything held is freed at the session's end
  (the given-back ones left to the game). With `CEMU_SMASH4_RB_RENDER=1` (the area in the snapshot) nothing is poisoned or copied. The
  first two holds log the allocator and its heap's range (a run's confirmation of the static reading).
- **The members of the models 0046 handled.** The logic thread's allocations in the session are recorded (the allocation's return); a
  restore marks those it takes back; after each batch the +0x2A0 / +0x790 of the models 0046 tore down or released before its restore are
  looked up: made in frames a restore took back (logged: `[rb] 0142: after the batch (frame F): the model 0x... (0046 handled it before
  the restore to P) holds at +0x2a0 0x..., made by the logic thread at the live save of frame K (tag T) in frames the restore of frame R
  took back`, and a `# 0142: model ...` line), made in this timeline, or not known (made before the session or by another thread).
- **The crash report.** The teardown's context when the crash is in it (the model, its +0x2A0 / +0x790, the guards' counts), the 8 words
  at r3 and at r31 and at up to 8 more registers pointing into the rendering area, each with 0140's ring and the quarantine's entry, and
  the guest's back chain from r1 (up to 8 return addresses).
- **TD lines** in the checksums log for every release the probe makes into the game: `TD frame tag site object owner word0 kind` (kind
  0020 / 0021 / 0022 / 0046 / 0060; word0 the object's first word before the call).
- **The faces on the GPU (measured; nothing changed).** Run 85: the bone-bound parts' palettes were rewritten before every render after
  a batch (waits 0), and the lag was still seen. What's left is the GPU side. A part's draw (0x036DA9C8) fills a 0x180-byte block from
  NU's command buffer (r23: the world, world-view and world-view-projection matrices, byte-swapped in place) and hands it to the GPU
  (0x04B7F718) before its unlock; the body is skinned on the GPU (NU::GPUStreamOutSkinningManagerWiiU) from the palette's elements. 0142
  records each part's first 0xC0 bytes at 0x036DAB84 (`lwz r7, 0(r24)`, after the swap: the render, its class, the palette epoch its bone
  read found) and each palette element's matrices (at most 0x400 bytes) at the update's end 0x036EA6D8 (`li r3, 0`, r30 the palette: its
  epoch). Each Latte draw's buffers (0049's ranges, after they are synced) are looked up: a record whose bytes the GPU reads unchanged gives
  the epoch it drew with; changed bytes: the slot was overwritten before the GPU read it. At each present, each actor's parts' epoch
  against its body's: the same, 1 behind, 2+ behind, ahead, parts only, parts from two epochs, body only, by the parts' render class (after
  a batch, the first live one after it, others). The first 8 "behind" logged: `[rb] 0142: a GPU frame drew the ActorObject 0x...'s
  bone-bound parts from the palette epoch E and its body from epoch B (the parts' render: ...; guest frame F)`.
- `CEMU_SMASH4_RB_FACE_WAIT` (0141) defaults to `count` now (run 85: waits 0); `on` / `1` waits as before. 0140's and 0141's counts stay.
- **The lines.** At start `[rb] 0142: the model destructors' vtable loads checked (15 sites); the rendering heap's frees quarantined (the
  free 0x036d3d5c, poisoned with 0xDEADB10C; at most 16 MiB held; the allocations recorded); the faces on the GPU measured (...)`. Every
  600 frames three `0142:` lines: the guards (checked, not released); the quarantine (held (in the probe's calls, bytes), freed (frames
  held on average), held now (at most), double frees, freed again by a re-run, bytes put back by a restore (given back to the game),
  written after their free, freed early over the cap, not held (not in use, another allocator), too big to poison, leaked, the logic
  thread's allocations (taken back), the models' members (made in frames a restore took back / in this timeline / not known), the
  allocator and its heap); the faces (the parts' blocks recorded / read as written / read changed / never read, the palettes' elements
  the same, GPU frames, and per class the same / behind 1 / behind 2+ / ahead / parts only / two epochs, body only).
- The hello's patch list is `0101-0142`. Run 86's bats: `N10A_*` (N9A again: `CEMU_SMASH4_NET_SIM=100,25,2`, delay 3, 0142 at its
  defaults, 0141's wait `count`) and `N10B_*` (the same on run 72's draw path, run 80's N4K settings `CEMU_SMASH4_RB_CM_KEEP=0`,
  `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`: no render after a batch, the A / B for the faces).

Checked here:
- `TestTeardown0142`: run 85's registers (the model 0x13A616C0, its +0x2A0 0x41858840 with word 0 = 1): not released, the code on at the
  zeroing store, logged with the ring's entry (0021's release at frame 2669) and in the checksums log; the binder at +0x790 released as
  the game does; the base destructor's site (a slot that isn't code), +0x7A8's (an unreadable object), an array's (the loop's next
  element); outside a session and with the setting off the game's load; the crash note from run 85's registers (the teardown, r3, r31, a
  rendering-area register, the back chain from r1 0x0E2070B8); at most 16 logged; the install (all 15 words or none; not with `off`);
  the setting.
- `TestQuarantine0142` (a fake allocator and heap, the free replaced by one that runs the hook as the game's free would): a game's free
  held and poisoned with the header left; a double free not made; let through on another thread, outside the session, outside the area,
  outside rollbacks; held inside the probe's call; not in use, another allocator; held until out of reach and 4 saves past the save it
  was held at, then freed with its bytes put back and a stale word reported with its offset; a restore dropping nothing, a game's free it
  takes back getting its bytes back and the re-run's free held again; 4 saves past a batch when that's later than the reach; a taken-back
  free the re-run doesn't make given back (not freed, also at the session's end); the cap; `keep`; the logic thread's allocations (not
  another thread's), a restore taking one back and the model's members after the batch; the TD line; no guest thread (leaked, counted);
  `CEMU_SMASH4_RB_RENDER=1`; off; the 600-frame line's text; the install; the two settings.
- `TestFace0142`: records at the palette's update (once per epoch) and the part's draw (with the bone read's epoch, or the actor's palette
  without one); the GPU's reads as written / changed / never; the same, 1 behind (after a batch), 2+ behind, ahead, parts only, two
  epochs, body only, by class; the class after a batch with no render after it; the draw check on for the measurement alone; outside a
  session nothing; the 600-frame line; the install; the setting. `TestFace0141` takes the new default.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes (also with ASan);
  `tools/rollback/*_test.py` pass; `Smash4Probe.cpp` has no new warning with `-Wall -Wextra` (the three unused-function warnings are
  older); 0142 applies after 0101 - 0141 at `29f2f1f` (git tree `0d83f1f`); `check_gameplay_sites.py` on the vanilla v288 rpx: 0 of 338
  differ (the 0142 sites included). `TestGame0139`'s auto-delay check is timing-dependent (it failed in 2 of 3 runs of the unchanged
  0141 test too).
- Not confirmed here: that NU's graphics allocator is the only allocator of the rendering area's model objects (the first hold logs the
  heap's range; frees through another allocator are counted as "another allocator"); that the parts' 0xC0-byte blocks reach Latte as
  a buffer range 0049 sees (0x04B7F718 is an import; "never read" on every part would say no); Cemu's own buffer cache isn't compared
  (the compare is against guest memory when the draw's buffers are synced); a held block the GPU still draws from shows the poison
  (`CEMU_SMASH4_RB_QUARANTINE=keep` leaves the bytes); whether 0142 stops run 85's crash (a "not released" line or a quarantine line
  where it would have crashed).

Built with MSVC on Actions: run 48193251381 (commit 7de6ee8; every step passed), artifact 16232732055 (`cemu-smash4-windows-x64`,
sha256 `80a90d4d47c65b675c996a271b1c3411535628806d01f4451a9c0a7c788b9df6`, sha1 of the zip `3722669b2b8aea9f8768723edcc155de5a5c253a`).
Checked: `patches-applied.txt` ends with `0142-smash4-teardown-quarantine.patch`, `built-from-commit.txt` says 7de6ee8,
`bats-included.txt` lists `N10A_*` / `N10B_*` (the same bytes as `cemu/phase3/`), `Cemu.exe` carries the 0142 settings and log lines.
Tests rerun on 0101-0142 applied from scratch at 29f2f1f: the store test and the net mapping test pass (also with ASan + UBSan),
`tools/rollback/*_test.py` pass, `check_gameplay_sites.py` on the v288 rpx: 0 of 338 sites differ.

### 0143: run 87, less delay (the local input at the game's read, late catches, the display path)

Run 86 (0101 - 0142): N10A (the default draw path) crashed on the guest at frame 2366 and looked more jittery; N10B (run 72's draw
path) ran both sides to the end with no desync (`docs/rollback-phase3.md`, "Run 86's result"). The friends beta's second milestone is
less delay (Brawl Online's and Orca's latency cuts). 0139's press lines measured a press read in frame P used at P + D + 1: GekkoNet
fixes a frame's inputs at the boundary before the step that reads the pad, so this side's read of frame P went to GekkoNet at the
boundary after P, as frame P + 1 + D. 0143 takes it at the read.

0143:
- **The late input** (`CEMU_SMASH4_NET_LATE`, `on` by default for host / join with `CEMU_SMASH4_NET_TAG=input`; `Smash4Net::Late`).
  `CEMU_SMASH4_NET_DELAY` is now the press-to-use D: GekkoNet's local delay is D - 1 (`GekkoDelay`; a fixed 0 and `DELAY_MIN` 0 become 1,
  logged). In a live step, this side's live pad read (`RbNetVirtualPad` → `RbNetLateRead` → `Session::AddLocalLate`) adds the record to
  GekkoNet at once: after the live advance GekkoNet's current frame is P + 1 (`AddLocalInput` adds at the current frame + its delay), so it
  lands at P + D, and a poll sends it at once (the session events that poll brings are held for the boundary, GekkoNet's `UpdateSession`
  would drop them). A side replaying a tape, or with no pad (`CEMU_SMASH4_NET_LOCAL_PAD=none`), adds frame s_frame + D's record at the
  scene step (`Det_OnSceneStep` → `RbNetSceneStep`), the frame 0142's boundary add gave it. The boundary still adds (the first frame and
  its fillers, a step that read no pad); GekkoNet refuses a frame already there. One add a frame (the frame's first read).
- **The mirror** (`LocalInputMirror`): GekkoNet's `InputBuffer` rules for the local player (fillers 0 .. delay - 1 when the slot was never
  used, frames only in order, a raised delay repeating the last record over last + 1 .. last + the new delay, a lowered one only noted):
  which frame each add lands at and the records GekkoNet now has, so the probe's press lines and the side channel know them.
- **The side channel**: the mirror's last 4 records (first frame, count, 32 bytes each) in a control datagram `L` on the link, not
  acknowledged; armed by each add and carried right after GekkoNet's next datagram with the same simulated loss and delay draw
  (`CEMU_SMASH4_NET_SIM`), else sent on its own draw. It opens the window + 2 frames after the delay is final (fixed: the session's frame
  0; auto: the decision), logged.
- **The late catch**: at the scene step before each live frame (`Session::LateCatch`), the other port's record of the frame from the side
  channel, when GekkoNet predicted another at the boundary, replaces it before the step reads it (logged, the first 8; an `LC session
  frame port first-byte` line in the checksums log; 0065's mark "late catch"). GekkoNet's own correction comes later with the same records:
  `Game::RanWith` finds every frame of the load already ran with them, so nothing is restored or re-run and the load's save events are
  answered from the held saves (a no-op load; an `LN session frame save-point frames` line). A correction with other records is a batch as
  before. The safety net: a caught frame no load has covered by its frame + the window + 2 (the side channel lied, or GekkoNet never had
  that record) ends the session as a desync (the report, the dump, `# 0143:` in the checksums log).
- **`count`**: 0142's input path (the add at the boundary, GekkoNet's delay D, press-to-use D + 1) with the side channel running and the
  catches counted only ("would have caught"); `off`: 0142's (no side channel). Replay, stress and `CEMU_SMASH4_NET_TAG=frame`: off.
- **The hello**: the patch list `0101-0143`, a `late=on` / `count` / `off` line for host / join with `TAG=input`: a mix is refused (`late:
  here on, there count`); a replay skips the key.
- **The press lines** (0139): 0139's boundary hook is split into its counters and the sent record; a record added at the read says so
  (`(0143) at the read in frame P`), and the boundary's sent record is taken only when the mirror says it landed there.
- **The display path, measured** (both sides; the PC's path, "the host" of the emulation): the guest's `GX2SwapScanBuffers` (a present not
  skipped) → Latte's HLE swap (`LatteRenderTarget_itHLESwapScanBuffer`) → `VulkanRenderer::SwapBuffer` and its parts (the image's acquire
  and its fence, the previous frame's command buffer, the present wait of Cemu's queue limit, `vkQueuePresentKHR`); with
  `VK_KHR_present_wait`, present ids on every present while the probe runs, and at each present `vkWaitForPresentKHR(id, 0)` (a poll, no
  wait) on the earlier ones: shown within 1 / 2 / 3+ presents, not seen shown. OpenGL: the canvas's swap only (no present id). The
  swapchain's line when it's made (Cemu's log `Smash 4 (0143): the swapchain: ...` and the probe's `[display] 0143: the swapchain: ...`:
  Cemu's VSync setting, `CEMU_SMASH4_VSYNC`, the present mode, the images, present wait, the queue limit, fullscreen, the pacing source).
- **`CEMU_SMASH4_VSYNC`** (`immediate` / `mailbox` / `fifo`) picks the Vulkan present mode in `SwapchainInfoVk::ChoosePresentMode`
  instead of Cemu's VSync setting's (fifo with Cemu's queue limit 1, the others none; a mode the surface doesn't offer: Cemu's own,
  logged). The game's pacing stays the setting's (with "match emulated display" the display's vblank thread still paces it).
- **Not done: "draw right after the logic"** (Orca's phase shift of the scene render to just after the step): a later experiment, once
  run 87 says what the display path costs.
- **The auto delay's decision** (0137 - 0139): GekkoNet's round trip sampled from the session's start (its last measure, each time its
  measure (last, average, jitter) changes, or 600 ms on; GekkoNet measures one every 500 ms at most), decided at the first boundary from
  battle frame 180 with 5 samples or more, else at 200 with what there is (none: the floor kept), on their median; Orca's rule, the
  margin 1.75 and 0139's settings unchanged. The decision's line lists the samples and the press-to-use (on: D; else D + 1). Before GO
  (about 220) and the window (240).
- **The lines.** At the agreement `[net] 0143: the late input on: press-to-use D, GekkoNet's local delay D - 1 (...)`; the channel's
  opening; every 600 frames `[net] ... 0143: the late input ...` (the adds at the read / at the scene step / left out / at the boundary,
  GekkoNet's polls and the events held, frames looked at, late catches (LC lines), would have caught, the side record as GekkoNet had it /
  not there, caught then confirmed / re-run otherwise / never confirmed, no-op loads (frames, LN lines), the side datagrams (with
  GekkoNet's, on their own, dropped by the simulation, received, records, bad), the other side's records there in time for their frame's
  step) and `[display] ... 0143: the host's display path (Vulkan): ...` (the swaps, the times, presents and when they were shown).
- Run 87's bats (run 86's N10B draw path, `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`,
  because of run 86; `CEMU_SMASH4_NET_SIM=100,25,2`, delay 4 fixed; 0142's other settings at their defaults): `N11A_*` (late on,
  press-to-use 4), `N11B_*` (late `count`, press-to-use 5), `N11C_*` (N11A with `CEMU_SMASH4_VSYNC=immediate` on both sides).

Where the design was changed by the code:
- Whether a side record came before GekkoNet's own datagram of that frame isn't seen (GekkoNet reads its datagrams itself; its wire
  format isn't parsed): the line counts the other side's records there in time for their frame's step instead.
- The safety net uses the configured window (its maximum), not the window of the moment.
- `count` only drains the socket at the scene step (`Link::Poll`): GekkoNet is polled as in 0142.
- With `CEMU_SMASH4_VSYNC` set and Cemu's "match emulated display", the vblank thread is still started (the pacing unchanged).
- The decision's thresholds are variables (`s_ndFrom`, `s_ndBy`, `s_ndMinSamples`): the game tests decide from frame 20 on one sample.

Checked here:
- `net_mapping_test.cpp`: `TestLocalMirror` (the mirror against GekkoNet's own `InputBuffer`, 7 cases: local delays 0, 1 and 3, a raise
  1 → 4 and a lowering 4 → 2, adds that skip and repeat frames, a first add past frame 0: the same frames taken, left out and repeated, the
  same records; the side datagram's codec, the median); `TestLateSimSameDelay` (the side channel on a simulated link, 30 ms +- 10, 20 %
  lost: a side datagram goes through exactly when its GekkoNet datagram does, within 4 ms of it); `TestLateInput` on (500 frames, press-to-use 3 raised
  to 4: the same inputs and states on both sides, late catches, no-op loads, nothing caught left unconfirmed) and count (would have
  caught, nothing replaced); `TestLateBadSideChannel` (a side channel that lies from frame 100: the safety net ends the session by frame
  109; with GekkoNet's desync detection on, either ends it).
- `rollback_store_test.cpp`: `TestGame0143` (the two processes over N4's link, 50 ms +- 10, 1 % lost, the delay fixed at 3, the game's
  controller struct modelled): with the late input on, on N10B's draw path, and counting, the same frames, records and final G on both
  sides; the guest's presses used 3 frames after the read on, 4 counting; GekkoNet's delay 2 / 3; the host's tape records added at the
  scene step, the guest's at the read; the tape side's records at the same frames in both modes, the guest's a frame earlier on; every
  late catch confirmed (none unconfirmed); N10B's draw path the same records and final G per frame as the default's; the recording
  played back with no desync; a host on and a guest counting refused at the hello with `late:` named. (One run: late catches 39 / 13 (host /
  guest), all confirmed, no-op loads 31 / 8; counting: would have caught 27 / 13, loads 27 / 13 against 16 / 18.) `TestNetSettings`:
  `CEMU_SMASH4_NET_LATE` (the defaults, count, off, other values, replay / stress / `TAG=frame` off), the delay 0 → 1 and `DELAY_MIN`
  0 → 1 with it on (not with count / off), `GekkoDelay`, the hello's line and a mix's refusal, `CEMU_SMASH4_VSYNC`'s parsing, the
  decision's sampling, due rule and median. The game tests before 0143's run with 0142's input path (late off).
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes (also with ASan; it now
  adds GekkoNet's `include/private` for the mirror's reference); `tools/rollback/*_test.py` pass; no new `-Wall -Wextra` warning on a
  line 0143 touches (`Smash4Probe.cpp`, `Smash4Net.cpp`, the four renderer files syntax-checked with g++ against the tree, glslang
  stubbed); 0101 - 0143 apply from scratch at `29f2f1f` (git tree `f826f2c`); `check_gameplay_sites.py` on the vanilla v288 rpx: 0 of
  338 differ (0143 hooks no game code). `TestGame0139`'s auto-delay check now allows a delay of 1: it decides on one round trip there,
  and one over 50 +- 10 ms each way can be under 92 ms, where the rule gives 1 (the timing-dependent failure 0142's notes mention).
- Not confirmed here: the renderer changes are built by MSVC on Actions only (g++ syntax checks here); whether the user's driver offers
  `VK_KHR_present_wait` and answers `vkWaitForPresentKHR` with a timeout of 0 without waiting; how long the game's dead window between
  the boundary and the step is in Cemu (how many late records it catches); that GekkoNet's 500 ms health checks give 5 round trips by
  battle frame 180 (else the decision waits for 200); OpenGL's "shown" isn't measured.

Built with MSVC on Actions: run 48233392287 (commit 45bd3a3; every step passed), artifact 16251307769 (`cemu-smash4-windows-x64`,
sha256 `17224a6b33d1c53ff1e1a8336a8a309308fecd656c6aacaf59178990d0d0a821`, sha1 of the zip `e3ea3ca92ee6cc5c06b9298ec1d469f0192c7d59`).
Checked: `patches-applied.txt` ends with `0143-smash4-late-input.patch` (43 patches), `built-from-commit.txt` says 45bd3a3,
`bats-included.txt` lists `N11A_*` / `N11B_*` / `N11C_*` (every bat the same bytes as `cemu/phase1` - `phase3`), `Cemu.exe` carries
the hello's `0101-0143`, `CEMU_SMASH4_NET_LATE`, `CEMU_SMASH4_VSYNC` and the 0143 log lines (the late input, the side channel, the late
catch, the swapchain, the display path, the decision's samples). Tests rerun on 0101-0143 applied from scratch at 29f2f1f: the store test
and the net mapping test pass (also with ASan + UBSan), `tools/rollback/*_test.py` pass, `check_gameplay_sites.py` on the v288 rpx: 0 of
338 sites differ.

### 0144: run 87, run 72's draw path by default, NU's command manager's update nodes retired once

Run 86's N10A (the default draw path: 0131's put-back, 0133's last render) crashed on the guest, as N7A and N9A had: a
NU::ShaderParameterBuffer deleted while an ActorObject's per-bone entry, a binder slot or a model's +0x2A0 still held it. N10B (run 72's
draw path: `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`), which never rewinds the command
manager, ran clean. The likely mechanism (read from the code, medium-high confidence): the buffer's flush makes a
NU::CommandUpdateConstantBuffer node per dirty buffer (the constructor 0x036DF998, vtable 0x102016B8, the buffer at +0xC) that owns one
internal reference of it (+8); the command manager links the node into the retire list being built (+0x50 the head, +0x58 the last node,
the links at node +8, through vt +0xB4 0x036ED210 → 0x0371826C). The hand-over 0x036ED08C calls 0x036ECD78(cm, [cm + 0x54]) at
0x036ED0D8: each node on +0x54 is retired through its vt +0x24 (`lwz r12, 4(r31); lwz r0, 0x24(r12); bctrl` at 0x036ECDA0; the update
node's 0x036DF964 drops its buffer's +8 through the buffer's vt +0x54; at 0 the buffer is deleted), then +0x50 moves to +0x54, the halves
flip and 0x036ECE9C starts the next list with a NU::CommandInitialState (vtable 0x1020811C, its retire 0x03718884 `li r3, 0; blr`: nothing).
0131's put-back writes +0x50 / +0x58 and the half's bytes back at a restore (an even number of hand-overs back, 0123): the save point's
list, whose update nodes the timeline that went on already retired, goes back to be retired again by the re-run's hand-overs, and the
live list it replaces is never retired.

0144:
- **Run 72's draw path by default** in host / join sessions: `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0` (when unset: on
  only with the keep set on, 0133's pair), `CEMU_SMASH4_RB_CM_GUARD=1`, each unless the bat sets it (`Rb144Defaults`, after the settings
  are read). The startup line `[rb] 0144: the draw path: run 72's (...)` says which path, why (0144's default, the bat's settings, not a
  host / join session), the retire fix, whether the counter is hooked, a restore's reach and the quarantine's mode. Replay, stress and no
  netplay keep 0131's defaults. The old path stays selectable (`CEMU_SMASH4_RB_CM_KEEP=1`) for an A / B; 0131's and 0133's lines say
  "0144's default for host / join" when the default put them off.
- **The retire counter** (every path): the update node's retire (0x036DF964) and constructor (0x036DF998) entries hooked (both `mflr r0`,
  checked with the vtable's +0x24; else a `[det] 0144` line and nothing hooked). Each construction is a serial; a node retired a second
  time with no construction at its address in between is counted with its buffer and the buffer's +4 / +8 before that retire (the first
  16 logged `[rb] 0144: frame F ...: NU's command manager retires its update node ... again`, a `# 0144:` line in the checksums log). A
  put-back puts the save point's constructions back at their addresses (they are kept with the save point: the half's bytes are back), so
  a re-run's second retire is counted though the timeline that went on built on those addresses since. The 600-frame line `[rb] ...
  0144: NU's command manager's update nodes ...`: made, retired, retired again (0 expected on run 72's path), never seen made, and the
  fix's counts.
- **The fix for the old path** (`CEMU_SMASH4_RB_CM_RETIRE_FIX`, on by default; `0` / `off`: 0131's put-back as it was): before the bytes
  go back, the live list being built is walked and each node the put-back drops (not kept, not on +0x54, not already retired) is retired
  as the hand-over would (its vt +0x24 through `PPCCoreCallback`; no guest thread: counted as leaked, its reference kept); after the
  bytes, the save point's list is relinked with only its update nodes not retired since and not on the list retired next (+0x54), and its
  CommandInitialState head (other kinds kept as 0131 had them); nothing left: +0x50 / +0x58 = 0, as the hand-over leaves them. A list that
  can't be walked (a link that isn't a node, more than 4096 nodes) is left to 0131's put-back (counted). 0132's merge path isn't covered.
- **A restore's reach** (`RbTdReach`: how far back the held teardowns and frees, 0020 and 0142's quarantine, must stay held): in a net
  session max(RB_DEPTH, RB_DELAY, GekkoNet's window + 2 for 0123's even restores) + 2: 10 at the game sessions' window of 6 (0142's 6
  was RB_DEPTH / RB_DELAY's; run 86's batches reached 6 back).
- **The quarantine** (0142) defaults to `keep` (not poisoned) for host / join when `CEMU_SMASH4_RB_QUARANTINE` is unset (N10A's own crash
  was a poison read inside 0021's release). The N11 bats set `on`. The "given back" path stays a zombie risk on either mode: a free a
  restore took back that the re-run doesn't make again is left to the game, not freed (the timeline that went on is taken to hold it),
  so a block nothing references any more stays in use (a leak), and a stale holder reading it gets its old bytes; with `keep` such a read
  is silent where `on` would show 0xDEADB10C. 0142's lines count the blocks given back (the first 4 logged).
- **The faces' measurement** (0142, `CEMU_SMASH4_RB_FACE_GPU`): the part's record is the block at r21 (the volatile buffer's mapping
  `[r22]` vt +0x3C gave; LCStoreDMABlocks(r21, r23, 6) at 0x036DAB78 and LCWaitDMAQueue at 0x036DAB80 copied it there, a synchronous
  memcpy in Cemu), not r23 (the locked-cache staging at 0xFFC00000 + ..., which Latte never reads and 0142 didn't record: no part was
  recorded). r23 stays the fallback when r21 isn't memory. The palettes: Latte's stream-out draws (`VGT_STRMOUT_EN`, the GPU skinning) while the measurement runs add their
  vertex uniform-block slots whole (kind 5, the size the game set) and their vertex textures (kind 6) to 0049's ranges (the other
  consumers skip kinds above 3); the first 16 are logged `[rb] 0144: stream-out draw N of the session ...` with each range, its kind and any
  palette element in it, and, for a FULL_CFILE vertex shader, the uniform registers holding a palette element's first 16 bytes (as written
  or byte-swapped). 0142's 600-frame line gains `0144: the faces' measurement: ...` (parts at r21 / r23 / none, stream-out draws and those
  with a palette element, register hits, the measurement's ms on the game's threads and on Latte's with its draws and µs each).
- The hello's patch list is `0101-0144`. Run 87's bats (`N11A_*`, `N11B_*`, `N11C_*`) keep their 0143 settings (run 72's path written
  out, `CEMU_SMASH4_RB_QUARANTINE=on`) and add `CEMU_SMASH4_RB_CM_RETIRE_FIX=on` (its default) with 0144's comments.

Where the design was changed by the code:
- The counter's "no construction in between" is per construction (a serial), and a put-back relabels the save point's nodes' addresses
  with their constructions: by address alone, the re-run's second retire of a node whose address the live list reused would read as the
  live node's first.
- The fix classifies the save point's nodes by the construction kept with it (retired since or not); a node without one (made before the
  hook) by its address's latest construction (made again since the save: dropped).
- The fix's retire of the live list's nodes runs before the bytes go back (they overwrite those nodes); the save point's head is kept, so
  the list stays one the game appends to.

Checked here:
- `rollback_store_test.cpp`: `TestRetire0144` models the retire lists (the command manager at `NET_CM` with its two halves; 64 buffers,
  each held by an entry, the renders using 3 - 5 of them by frame, rotating; the CommandInitialState head; the hand-over retiring +0x54
  through the hooked retire; a ledger of each construction's retires). A restore 1 - 6 hand-overs back after 19 frames, the re-run and 6
  live frames: with 0131's put-back as it was, the even distances (the save point's half) retire 5 / 3 / 4 nodes again (2 / 4 / 6 back;
  the counter and the ledger agree), delete as many buffers while their entries hold them and never retire the live list's 4; the odd
  ones are the other half (not put back, nothing wrong). With the fix every construction is retired exactly once, nothing is deleted and
  every buffer's +8 is its entry's plus the pending lists' nodes; the save point's nodes dropped as retired since, the live list's retired
  then; with no guest thread they are counted as leaked (never retired, nothing deleted). `CEMU_SMASH4_RB_CM_KEEP=0` and `count`: no
  put-back, every node retired once, fix on or off. Also the hook words (a wrong vtable slot or constructor word: not hooked, nothing
  written), the counter alone (retired again counted and logged; made again there: not), a save point whose node isn't retired yet
  (kept, relinked, retired once later), a bad link (not walked, counted). `TestDefaults0144`: the reach (10 at window 6, never under
  RB_DEPTH / RB_DELAY + 2), host / join's defaults, the N11 bats' settings, the old path with the keep alone (the last render follows
  it), the guard alone, replay / stress / no netplay unchanged, `CEMU_SMASH4_RB_CM_RETIRE_FIX`'s values. `TestFace0144`: the record from
  a block DMA'd from the locked cache to the mapping (r21; r23 a locked-cache address: nothing at r23), the fallback, the stream-out
  draw's palette lookup (kind 5 over the element, past it, the shader's range), the FULL_CFILE registers (byte-swapped and as written),
  the first 16 logged, the counts reset by the 600-frame line.
- Both test files pass, the store test also with AddressSanitizer and UBSan; `run_net_mapping_test.sh` passes (also with ASan);
  `tools/rollback/*_test.py` pass; no new `-Wall -Wextra` warning on a line 0144 touches (`Smash4Probe.cpp` through the store test,
  `LatteBufferData.cpp` syntax-checked against the tree); 0101 - 0144 apply from scratch at `29f2f1f`; `check_gameplay_sites.py` on the
  vanilla v288 rpx: 0 of 347 differ (0144's 9 sites added: the two hooked entries, the retire walk, the CommandInitialState's retire).
- Not confirmed here: that the buffers' counts live outside the snapshot (the model keeps them live, as the crash family says; if a
  restore rewound them, every path would be off by the lists' different buffers and the fix's immediate retire of the live list would
  release references the restored counts don't hold); that the restored run list (+0x44) doesn't run the save point's update nodes the
  fix drops (their buffers read after the timeline that went on released them; 0131's guard checks only the node's vtable); that the
  stream-out draws read the palettes from a uniform block or the registers (the first run's lines say); whether run 72's path is smooth
  enough with 0143's late input (the user's verdict).

Built with MSVC on Actions: run 48240825232 (commit 605525d; every step passed), artifact 16256220482 (`cemu-smash4-windows-x64`,
sha256 `dad1b3947b3d7d06cecdec1c5041720e2cad7a49b253966d2c94f4b2ff03e5ac`, sha1 of the zip `6314aee87fd243b07fdbff6611064920814462f8`).
Checked: `patches-applied.txt` ends with `0144-smash4-retire-lists.patch` (44 patches), `built-from-commit.txt` says 605525d,
`bats-included.txt` lists `N11A_*` / `N11B_*` / `N11C_*` (every bat the same bytes as `cemu/phase1` - `phase3`), `Cemu.exe` carries
the hello's `0101-0144`, `CEMU_SMASH4_RB_CM_RETIRE_FIX`, the hooks `rbRtRetire` / `rbRtCtor` and the 0144 log lines (the draw path, the
retire again, the `# 0144:` checksums line, the stream-out draws, the faces' measurement, 0131's / 0133's "0144's default for host /
join"). Tests rerun on 0101-0144 applied from scratch at 29f2f1f: the store test and the net mapping test pass (also with ASan + UBSan),
`tools/rollback/*_test.py` pass, `check_gameplay_sites.py` on the v288 rpx: 0 of 347 sites differ.

### 0145: run 89, the countdown without lockstep, the start held and agreed, the auto delay in the hold

Run 88 (the delay fixed at 2): N12A and N12B (the ~200 ms link) were smooth after GO but ran at 55 - 58 fps with a very laggy "3, 2, 1,
GO!"; N12C (~120 ms) was "identical to offline play", but its countdown was laggy too. No desync and no crash on any side. 0144's
countdown ran in lockstep: the window is 0 before `RB_FROM` (240), so GekkoNet waited for the other side's input on every frame of it (a
round trip each time the delay didn't cover it), and the two sides started at unrelated times.

**The control frame.** The players get control in battle frame 221. FighterManager::start_battle (0x02E4FBDC) sets FighterManager
(`[0x102F7024]`) +0xA7 (`stb r9, 0xa7(r3)` at 0x02E4FC04), and the fighters' input code (0x0274FE18) reads their pads only with it set
(`lwz r11, 0x7024(r11)` at 0x0274FEFC, `lbz r0, 0xa7(r11)` at 0x0274FF04). In every run 87 / 88 session the G line's `fm` and the match
timer change in frame 221. The probe checks it at every boundary until it sees +0xA7 set (the 600-frame `0145:` line names the frame).

**Run 66's countdown crash.** 0121's corrections went back as far as frame 123, past the countdown's end, where the game allocates from
and frees into the file resource heap (about frames 219, 227 and 229 / 230 in run 87 / 88's sessions). That heap's control block
(0x10577064) is in the snapshot, its blocks are not, so a restore across one of those changes left the control block and the blocks
disagreeing, and the next free walked corrupt lists (the crash at 0x032D2B18, frame 227). 0122 declines such a correction and keeps the
window 0 after a change; 0144 kept the whole countdown in lockstep before `RB_FROM` 240.

0145 (`CEMU_SMASH4_NET_COUNTDOWN=free`, the default for host / join; `lockstep`: 0144's start):
- **The free countdown.** Every pad record that lands before the control frame (session frames below Smash4Net's `Config::realFrom`, 221 -
  F0) is the filler (zeros) on both sides: the side's own record is replaced at `LocalAdd`, so every port reads at rest there. GekkoNet
  predicts a missing record as the last one, the filler, so its prediction is always right before the control frame: no correction there,
  ever, the window is open (6) and neither side waits for the other. A filler before the control frame isn't counted as a prediction (the
  hello's `countdown=free:221`, also kept in the recording). A button held into frame 221 is a press there in the press-to-use counters.
  The game ignores pads before frame 221 (its fighters don't read them), so nothing the players do is lost: a press read in frame P lands
  at P + the delay, and every record landing from frame 221 on is real, with the delay setting's latency.
- **Lockstep from the control frame to `RB_FROM`.** From frame 221 the records are real, so a misprediction could be corrected, and a
  correction across the heap's last changes would be run 66's crash. `RB_FROM` defaults to 232 with the free countdown
  (`CEMU_SMASH4_RB_FROM` overrides it), and a heap change at or before `RB_FROM` keeps the window 0 for `RB_REACH_EVEN` (2) frames after
  it, not the window's 6 (the 2 frames 0123 / 0124 may add to a correction then stay after the change). The window opens at the later of
  `RB_FROM` and the last change's frame + 4: lockstep 221 - 231 (11 frames, 183 ms at 60 fps) at the least; with run 87 / 88's last
  changes (frame 229 or 230) 12 - 13 frames (221 - 232 / 233; the 600-frame line gives it). This span can't be shorter while a correction
  can't cross a heap change (0122). Its cost is how far the delay falls short of the one-way trip: on N12A's link the tests measure 177 -
  205 ms for 11 frames at delay 4 (about one frame lost) and 545 - 642 ms at delay 2 (about 0.4 s: a hitch at GO).
- **The hold** (Smash4Net `Session::Hold`, `CEMU_SMASH4_NET_HOLD_MS`, 750 ms at least; 0: none). At the battle's first boundary, after the
  agreement, GekkoNet is started without a local input (its updates make no frame then) and the link pings the other side every 20 ms ('P'
  / 'Q' control messages, through the simulated link like GekkoNet's datagrams). Ready: GekkoNet started, 750 ms since, 16 pings, and the
  median of the last 8 within max(8 ms, 10 %) of the last 64's (or 10 s: then with what there is, logged). The guest sends its median
  ('R'); the host decides the delay on the larger median, plans the start max(80, 1.5 x round trip + 40) ms ahead and sends the time left
  every 10 ms ('S'); the guest decides the same delay, starts at the earliest arrival + the time left - half the least round trip, and
  answers ('s'; after its hold its link still answers a late 'S'); the host plans again when no answer came by the planned time. Both
  sides set the delay before the first add (GekkoNet's SetDelay then only sets it) and send frame 0's fillers in the hold, so the other
  side has them before it starts (otherwise its first frames wait a one-way trip for the first datagram). The barrier's timeout ends a
  hold with no start (`0145: no start agreed with the other side ...`).
- **The auto delay in the hold** (`CEMU_SMASH4_NET_DELAY=auto`, host / join's default): 0139's rule, ceil(round trip / 2 / 16.67 ms -
  margin) within `CEMU_SMASH4_NET_DELAY_MIN` and `_MAX`, on the hold's round trip, with the floor 2 (was 1) and the margin 2.4 (was 1.75):
  2 up to 146.7 ms, 3 to 180, 4 to 213.3, 5 to 246.7, 6 above. Fitted to runs 87 / 88's average rollback depths: depth = 0.705 x (one-way
  frames - D) + 1.80 (N12A 4.68 / 4.77 at D 2, N11A 3.13 / 3.25 at 4, N11B 2.50 / 2.55 at 5, N12C 2.59 / 2.17 at 2, from the
  hold-equivalent round trips 200 / 100 ms); the margin 2.4 keeps the predicted depth between 2.8 and 3.5 frames wherever the delay is
  above the floor (about 3.1 on average), and under that at the floor. N12C's ~120 ms link gets 2; N12A's (the hold's ping about 200 - 202
  ms) gets 4. GekkoNet's own round trip reads about 13 - 20 ms more than the hold's ping (its own processing), which is why the hold
  measures its own. The session runs at the decided delay from frame 0; 0143's decision at frames 180 - 200 isn't made. A fixed delay (a
  number) is set in the hold the same way.
- **Logs.** `[net] 0145: the start: held N ms (GekkoNet started after .., the round trip ready after ..), round trip X ms (...), input
  delay D from frame 0, decided in the hold (...), the start agreed (planned L ms ahead; the other side's start +-x ms from this side's),
  the countdown free from frame 2 to 220 (219 frames ...), lockstep 221 - 231 (11 frames ...; longer if a heap change comes later),
  rollbacks from 232`. Every 600 frames: `[net] ... 0145: the free countdown: N frames before the control frame 221 (stalls, ms;
  stretched; corrections asked for, 0 expected; GekkoNet's loads there; run on a prediction), lockstep N frames (221 - .., the window open
  from ..) (stalls, ms; stretched; corrections), after it N frames, N stalls (ms) since the last line; GekkoNet's frames ahead in the
  countdown min / avg / max; the control: FighterManager +0xA7 set in frame N; the file resource heap's changes N (in frames ...; N at or
  after the window opened)`. The startup line `[net] 0145: the countdown free ...; the input delay auto: 2 - 6 frames ...` gives the
  settings. The net summary adds `0145: held N ms (round trip X ms, input delay D), GekkoNet's loads in the free countdown N`.
- The hello's patch list is `0101-0145`; its `countdown=free:221` line refuses a mix of free and lockstep (or another control frame).

**A cheaper re-run frame (researched, not done).** Skipping the draw side of every re-run pass but the last would save about 0.9 ms per
re-run frame, but the draw side isn't separable from what the patches keep consistent: NU's command buffer flips its halves on every pass
(0123 / 0124 count on the passes' parity), the effect library's rings advance on its draw calls (0051 - 0053, 0058, 0067 / 0068), 0141's
palettes and their epoch are written there, the draw side writes inside the snapshot (the attribution's addresses 0x04be0c38 (the cave +
0x68e18), 0x04be26f8, 0x10352568 (.data + 0x5b968), 0x1042e718, 0x10455824, 0x1048ed0c, 0x1042b9bc) that the next pass's logic reads, and
0134 / 0135's redirect depends on which pass draws. None of this can be shown safe without the game (the store test models none of it),
and a mistake would be a desync or run 67's crash again, so it isn't implemented; the batches' cost stays as in run 88.

Where the design was changed by the code:
- The first remote datagram arrives a one-way trip after the start, so on a 200 ms link the first frames stalled even in the free
  countdown; frame 0's fillers are now sent in the hold, before the start (0 stalls in every test after that).
- The heap guard's reach for the start's changes is 2 frames, not the window's 6 (the window would otherwise stay 0 to about frame 236).

Checked here:
- `net_mapping_test.cpp`: the delay rule's values (146 / 147 ms: 2 / 3, 180 / 181: 3 / 4, 213 / 214: 4 / 5, 246 / 247: 5 / 6, none
  measured and loopback: the floor 2, 400 ms: the maximum 6; 0139 - 0144's floor 1 and margin 1.75 still give their values); the countdown
  over loopback with two GekkoNet sessions (frames at 16 ms): no link, 40 ms +- 5 (2 % lost), N12A's link (100 ms +- 25, 2 % lost) at the
  auto delay (4) and fixed at 2, against 0144's lockstep countdown. Free: 0 stalls before the control frame in every run (one run of the
  ASan build: 1 ms at delay 2), every record before it the filler and every port at rest, 0 corrections, both sides' hold round trips 200
  - 206 ms on N12A's link, the same delay on both sides, both sides' first frames within 3 ms of each other (the host's estimate of the
  guest's start within 10 ms); the lockstep span 177 - 205 ms at delay 4 and 545 - 642 ms at delay 2 (both sides together); 0144's
  lockstep countdown 6.7 - 7.2 s of stalls, its sides' first frames 100 ms apart.
- `rollback_store_test.cpp`: `TestGame0145`, the probe in two processes over N12A's link with the control frame at 100, `RB_FROM` 112 and
  heap changes in frames 98, 106 and 109: the delay 4 on both sides, round trip 201 ms, the start 9 ms apart; 98 frames before the control
  frame with 0 stalls, 0 corrections, 0 GekkoNet loads and 0 frames on a prediction, records the filler before it and real after; lockstep
  13 frames (100 - 112: the last heap change in 109 + 3 is past `RB_FROM`), 182 / 203 ms; the window open from 113; the same frames on
  both sides; the press-to-use 4; the whole session's stalls 385 ms against 0144's lockstep countdown's 5457 ms; frames ahead 1.3 at most
  in the countdown; the recording played back the same. `TestNetSettings`: the countdown, control frame and hold settings, `RB_FROM`'s
  default and override, the floor 2 and margin 2.4, the replay's, the hello's `countdown=free:221` and a mix refused.
- Both test files pass, also with AddressSanitizer and UBSan; `tools/rollback/*_test.py` pass; no `-Wall -Wextra` warning on the lines
  0145 touches; 0101 - 0145 apply from scratch at `29f2f1f`; `check_gameplay_sites.py` on the vanilla v288 rpx: 0 of 350 differ (0145's 3
  sites added: the `stb` at 0x02E4FC04 and the two loads at 0x0274FEFC / 0x0274FF04).
- Not confirmed here: the 60 fps countdown and the hitch at GO on the user's PC (the tests run the frames at 16 ms on a quiet machine);
  that the game reads nothing from the pads before frame 221 that matters (a pause or a taunt in the countdown: the fighters' input is
  off, the pause wasn't checked); that the file resource heap's changes end by frame 230 in every match (other stages and fighters: the
  600-frame line lists them, a change after the window opened is counted, and 0122 still declines a correction across one); the hold's
  round trip against a real Internet link (the tests use the simulated one); the depth fit beyond runs 87 / 88's two links.

Built with MSVC on Actions: run 48261815240 (commit cdde376; every step passed), artifact 16264312396 (`cemu-smash4-windows-x64`,
sha256 `80e0a6276a540b08fc79bd981103ada8516da036b7190afbb6ca68f1cabac80b`, sha1 of the zip `b4c651889467cb5a18007e6e6762fd6c7fbae870`).
Checked: `patches-applied.txt` ends with `0145-smash4-free-countdown.patch` (45 patches), `built-from-commit.txt` says cdde376,
`bats-included.txt` lists `N13A_*` / `N13B_*` / `N13C_*` (every bat the same bytes as `cemu/phase1` - `phase3`), `Cemu.exe` carries
the hello's `0101-0145`, `CEMU_SMASH4_NET_COUNTDOWN`, `CEMU_SMASH4_NET_CONTROL_AT`, `CEMU_SMASH4_NET_HOLD_MS`, the hello's
`countdown=free` and the 0145 log lines (the start, the free countdown, the hold, no start agreed). Tests run on 0101-0145 applied from
scratch at 29f2f1f: the store test and the net mapping test pass (also with ASan + UBSan), `tools/rollback/*_test.py` pass,
`check_gameplay_sites.py` on the v288 rpx: 0 of 350 sites differ.

### 0146: run 90, the effect manager's end marker kept off the pending display lists, the GPU's indirect buffers checked, the GPU waits bounded

Run 89's N13C guest (delay 2, ~200 ms) froze at battle frame 1685 and the user closed it with Task Manager. Its log: Latte's
"Detected error in GPU command buffer", "Buffer 0x48768500 Size 0x747180bc ... Error at 0x48768644", then an access violation on the GPU
thread reading guest 0x50000000 (past the end of guest memory), heap corruption, abort(), and a 13 GB dump; the logic thread waited on
the command manager's condition (OSWaitCond at 0x036D5128), the command manager in GX2WaitTimeStamp (pc 0x00e060e0, lr 0x036f4f5c).

**The cause.** Latte prints the buffer's end as "Size": 0x48768500 + 4 x 0xCAFEBEEF = 0x747180bc (mod 2^32), so an INDIRECT_BUFFER
packet calling 0x48768500 had the size word 0xCAFEBEEF. 0x48768500 is a valid display list: one of the effect library's shader lists,
0x140 bytes of SET_CONTEXT_REG packets padded with 0x80000000 fillers, its size 0x140 stored at 0x48768700; Latte ran it, went on past
its end (the zero words, then the library's data: the uniform-block names run 89's notes took for "text bytes") and read off the end
of guest memory. The game's only writer of 0xCAFEBEEF is the effect manager's per-frame function 0x032EFD04: after the frame's effect
lists (0x032EF034; each list locks its arena's pointer, 0x032F3CEC, GX2BeginDisplayListEx over the rest of the arena, GX2EndDisplayList,
unlock with the used size, 0x032F3D24, which advances the pointer) it writes 16 words of 0xCAFEBEEF at the arena's pointer
(0x032EFE00 .. 0x032EFE18: `li r0,16; lis r9,0xCAFF; addi r10,r3,-4; mtctr r0; addi r9,r9,-0x4111; stwu r9,4(r10); bdnz`), unlocks with 0
(the pointer not advanced) and invalidates the 64 bytes for the GPU (0x032EFE3C). A placeholder the next frame's list overwrites. In a
re-run pass whose draw side 0055 redirects into its scratch buffer (every depth since 0135), the arena's pointer still moves by the
re-run list's size, but the arena still holds the pending live list (K - 1's or K - 2's); wherever the re-run list is shorter than the
pending one, the marker lands inside the pending list (0057's "H2"). Run 89's 0056 lines show it: 64 bytes at +0x8c0 of frame 245's
0xda0-byte pending list after a 0x8c0-byte re-run list; N13CJ's 0057 census: 352 placeholder words in the pending lists before the
restores, 992 new at the batches' ends. Normally nobody calls those words: K - 1's list is called during the batch from 0057's clean copy
taken at the restore ("calls handing the GPU some: 0" in every window of runs 88 / 89). Two things together make the GPU read them:
- **a render running late**: "0034: the wait for the live frame's render ran out (20 ms) at frame 1687" and eight 0140 lines of the
  scene render running through the next batch (re-running 1684 .. 1687);
- **back-to-back restores**: the batch of the restore at 1687 (re-running 1683 .. 1686) marked 1686's list in arena 0 through 1683's
  re-run draw side; the restore at 1688 copied 1686's list (pending again, as K - 2) with the marker in it, and the command manager
  called it (from the copy, or from the arena running late). One of the list's INDIRECT_BUFFER packets to the effect shaders' lists
  had its size word overwritten by the marker: the address 0x48768500 kept, the size 0xCAFEBEEF. The crash came in the second batch's re-run 1685.

Confidence: high on the mechanism (the size word is exactly the marker, the only writer is the effect manager, the marker's place over the
pending lists is logged in every session), medium-high on the path: the call that handed the GPU the bad packet isn't in the log (the
session died before the 600-frame line, and 0057's "in a display list called" line shares its 12-line budget with the restore lines,
used up by then), and the minidump has no guest memory. What confirms it: run 90's 0146 lines (markers over a pending list not written
> 0), 0057's census at 0 ("placeholder words in the pending lists before the restores 0, new at the batches' ends 0"), the late calls
handing the GPU placeholder words 0, no GPU command buffer error; and if wanted, an A/B with `CEMU_SMASH4_RB_MARKER=count`, where the
guard's refusal lines name a 0xCAFEBEEF size word in a copy or a pending list.

0146:
- **The marker** (`CEMU_SMASH4_RB_MARKER`): 0x032EFE00 hooked after its seven words are checked (`[det] no hook` otherwise). The probe
  writes the 16 words as the game does (r0, r9, r10 and ctr left as the loop leaves them, back at 0x032EFE1C), except, in a session's
  re-run pass, where its 64 bytes overlap a pending display list (0057's list of the last restore's pending lists): there it isn't
  written. Nothing reads it: the next list overwrites it, and the GPU stops at each list's own size. `count`: written as the game does,
  counted; `0`: not hooked.
- **Latte's indirect buffers checked** (`CEMU_SMASH4_GPU_IB_GUARD`): every GX2BeginDisplayList(Ex) is noted (address, capacity, frame,
  pass, thread; its used size at the end), with GX2's command pool, 0055's scratch buffer and 0057's copies (with their restore). An
  indirect buffer (the ring's command buffers and the nested display list calls) over 32 MiB, not readable guest memory, or past the
  list, pool, scratch buffer or copy its address is in is not run: counted, the first 16 logged with what the probe knows (the packet's
  place, the list it calls, their frames and passes, the pending lists, a 0xCAFEBEEF size). `log`: only an unreadable or over-32-MiB one
  is refused. A command buffer error (an invalid packet, a packet past its buffer's end) skips the rest of that buffer, with 64 words
  dumped around it for the first 8 (Cemu dumps the whole buffer and goes on); a packet setting registers past Latte's is skipped.
- **The GPU waits bounded** (`CEMU_SMASH4_RB_GPU_STALL_MS`, 10000): in a session TCL's waits for the GPU (GX2WaitTimeStamp, GX2DrawDone,
  the command ring's room) go in 100 ms slices; a GPU that retires nothing for that long is taken as failed, the waits end, and the
  session ends at the logic thread's next frame (after a batch under way): "the GPU stopped (0146: no command buffer finished for N s,
  at frame F; bad GPU command buffers before it: ...); Cemu's log has the GPU's errors" in `smash4_net_result.txt` and on screen. The
  watchdog writes the result when the logic thread doesn't get there in 5 s. Cemu's TCLWaitTimestamp had no timeout (run 89's freeze).
- The hello's patch list is `0101-0146`.

Logs: `[rb] 0146: the effect manager's end marker (16 words of 0xCAFEBEEF at 0x032efe00, in 0x032efd04, after the frame's effect lists)
...` at the start; the first 8 markers over a pending list (`in the re-run pass of frame F (the batch ..): over the pending list ...: not
written`); the first 8 calls into the last batch's pending lists after it; the first 16 refused buffers (`an indirect buffer the GPU was
handed ...: not run`); the first 8 command buffer errors; the GPU's stop. Every 600 frames (and at the session's end): `0146: the effect manager's end
marker (0x032efe00, CEMU_SMASH4_RB_MARKER=on): written live N, in re-run passes N, over a pending list N (not written N); calls into the
last batch's pending lists after it N (handing the GPU placeholder words N); the GPU's indirect buffers (CEMU_SMASH4_GPU_IB_GUARD=on):
checked N, in no list or region known N, not run N (over 32 MiB, not readable, past their list, past their region), run past their list
N; command buffer errors N (...); lists noted N, dropped by a call past them N; the GPU waited for in 100 ms slices (...)` (`STOPPED:
...` once it stopped).

Checked here:
- `rollback_store_test.cpp`: `TestMarker0146`, a model of NU's arenas by frame (one effect list per frame: a filler word and the IB
  packets to the shaders' lists, a re-run's list its IB packets only, so shorter), 0055's redirect at every depth, 0057's copies, the
  marker through the HLE, a command manager calling the lists during the batch and now and then a pass late, GX2's pool, and a PM4 walker
  in Latte's place calling `GpuIndirectBufferOk`; 1481 batches over 3000 frames. With the game's marker (`count`): 1515 markers over a
  pending list, 6454 placeholder words in the pending lists at the restores, 126 late calls (78 handing the GPU placeholder words), 154
  calls reading them, 154 indirect buffers of size 0xCAFEBEEF, every one refused by the guard (over 32 MiB), 152 packets past their
  buffer. With 0146 (`on`): the same 1515 not written, 0 placeholder words, 0 such calls, 0 refused, 0 errors. Run 89's case
  reproduced in the copy's description ("in 0057's copy 0x0e300000+0x300 of the pending list 0x13650f00 of frame 1686, taken at the
  restore at 1688"). The hook's seven words and the setting. `TestGuard0146`: the guard's cases (a list's end, the pool, the scratch
  buffer, a copy, unreadable memory, over 32 MiB, a stale entry dropped by a CPU call past it), `log` / `0`, the command errors'
  answers, the GPU waits' slices and the give-up, the session's end after a batch ("the GPU stopped (0146: no command buffer finished
  for 10 s, at frame 1685; bad GPU command buffers before it: 8 not run, 10 errors)"), the watchdog's result, the settings.
- `TestGame0137`'s loads check made robust: it asked for the auto delay's loads to be under half the fixed delay 2's, which a quiet run
  meets (0 vs 62) but a busy machine's GekkoNet timing sometimes doesn't. Now: the auto delay has fewer loads than delay 2, under half
  only when both sides' auto delay is 4 or more, and a pair outside that runs once more (logged) before the check.
- The store test and the net mapping test pass, also with AddressSanitizer and UBSan; `tools/rollback/*_test.py` pass; 0101 - 0146
  apply from scratch at `29f2f1f`; `check_gameplay_sites.py` on the vanilla v288 rpx: 0 of 362 differ (0146's 12 sites added:
  0x032EFDF4 .. 0x032EFE3C, the marker's loop and the invalidate).
- Not confirmed here: the exact path in run 89 (0057's copy at 1688 or the arena called late: both are covered); the Latte and TCL
  changes are syntax-checked here and built by MSVC on Actions, not run by the tests (the test's PM4 walker stands in for Latte's);
  garbage inside a well-formed packet's payload isn't caught beyond 0129's draw guard; the 10 s stall against a very long shader compile
  on a slow PC (a GPU busy that long would end the session; `CEMU_SMASH4_RB_GPU_STALL_MS` raises it); after the GPU is taken as failed, TCLWaitForRBSpace no longer
  waits, so the ring's unread words can be overwritten (the session is ending then).

Built with MSVC on Actions: run 48278338540 (commit d891adc; every step passed), artifact 16273095129 (`cemu-smash4-windows-x64`,
sha256 `2d0ad5daa8b6299cfdf01c01ed1a84500baedce56b03ac9f572e362e9ac215c1`, sha1 of the zip `6b4ef4ae72ccd85d74de51fe147dccba965c9a10`).
Checked: `patches-applied.txt` ends with `0146-smash4-eft-marker-gpu-guard.patch` (46 patches), `built-from-commit.txt` says d891adc,
`bats-included.txt` lists `N14A_*` / `N14B_*` (every bat in the zip the same bytes as `cemu/phase1` - `phase3`), `Cemu.exe` carries the
hello's `0101-0146`, `CEMU_SMASH4_RB_MARKER`, `CEMU_SMASH4_GPU_IB_GUARD`, `CEMU_SMASH4_RB_GPU_STALL_MS`, the `rbEftMarker` hook and the
0146 log lines (the marker, a refused indirect buffer, a command buffer error, the GPU stopped) and Latte's 0146 dump line. Tests run on
0101-0146 applied from scratch at 29f2f1f: the store test and the net mapping test pass (also with ASan + UBSan),
`tools/rollback/*_test.py` pass, `check_gameplay_sites.py` on the v288 rpx: 0 of 362 sites differ.

### 0147: run 91, the friend kit: two PCs, each side's own controller, the results screen, the hello's exe and mod files, run 90's bad GPU call cut

Run 90 (0146) was clean on one PC: no crash, no freeze, no desync on all four sides; 56 - 59 fps from the batches' cost with both
Cemus on one PC. The next test is the friend kit: the user (Windows) and a friend in the US on two PCs over Radmin VPN (26.x
addresses, nothing forwarded), both on the modpack's exe be400445. What that needs, and what run 90's logs showed:
- **Each player on their own controller.** Until 0146 both Cemus ran on one PC, each side's player on its own pad (the host on
  Controller 1, the guest on Controller 2), and the hello refused two sides on one pad. On two PCs both players are on Controller 1.
- **The results screen.** Every human panel waits for its own pad's A (docs/room-design.md 1.6); on two PCs the other side's pad is a
  stand-in nobody presses, so the screen never finishes.
- **The exe check never ran.** Run 90's hello hashed `/vol/code/*.rpx`, which Cemu doesn't mount: "exe" was the hash of nothing on
  both sides, so two different exes would have met. Its "files" key mixed in the regional folders and the code folder's xml, which
  differ between a US and an EU dump with the same modpack.
- **N14AJ's GPU command buffer error** (run 90, frame 660): the command manager called the pending display list 0x136d0f20 with 0xb40
  bytes while the list held 0xae0; Latte read on into the live marker and 0146 stopped there.

0147:
- **The pads** (`CEMU_SMASH4_NET_PADS=remap`, both hellos must say it): this side's own pad (`CEMU_SMASH4_NET_LOCAL_PAD`, auto: Cemu's
  Controller 1) plays its own port, a stand-in pad (`CEMU_SMASH4_NET_OTHER_PAD`, auto: the next pad Cemu has a controller on, kpad1
  with Controller 2 set) the other side's: what the game reads from the stand-in is the other side's player's records. The
  two-sides-on-one-pad rule stays for `same` (the default; the one-PC bats) and is replaced for `remap` by a check that each side's
  stand-in is the kind of controller the other side's own is (the device type and format bytes of the KPAD read; a refusal names both
  and says to set both controllers to "Wii U Pro Controller"). The descriptor's `slots=` key names whose player is in each slot
  ("P1:host,P2:guest"; '?' for a slot on neither pad, not refused); the two sides' slots must agree, so the host's fighter is P1 and the
  guest's P2 on both PCs (the guide gives the A-press order). A replay plays a remapped recording on its host's layout.
- **The host on every interface** (`CEMU_SMASH4_NET_PEER=any`): the socket binds 0.0.0.0, the peer is the first hello's sender
  (logged: "the other side's hello came from"); a loopback peer still binds loopback only. The join gives the host's address.
- **The results screen** (`CEMU_SMASH4_NET_RESULTS`, auto for host / join): after a session that started (not refused, not a
  replay) ends, the other side's player's slot is found: the human PLAYERINFO entry (0x10472888 + slot x 0x3A0) whose pad index (+9)
  is the other port's pad (the GamePad 0, KPAD channel N 2 + N), else, when this side's pad is on exactly one human, the other humans.
  Its "confirms here" bit (+0x54 bit 31) is cleared at the results builder's read of it (0x0218117C, `lwz r12,0x54(r17)` in
  0x02180C54: hooked after the read's and the next word are checked; the HLE clears a marked slot's bit, loads r12 and goes on at
  0x02181180), so that panel neither waits nor reads that pad; with the read not hooked, the bit is cleared at the session's end.
  Read in the code (direct calls, 8 deep): from the results scene's functions (its vtable 0x10022994, the builder, the per-frame loop)
  and the match records at state 6 (0x021773A8, 0x030087D0) no other reader of the bit is reached; the one other reader of the 8
  slots' bit (0x02FFD734, counting the humans with it) is called only from Tournament mode's popups (0x02858B58, 0x0285A13C); the next
  character select's confirm sets it again (0x0301491C), checked at the next battle's start (logged). The fallback (no slot found, or
  `unplug`): the other side's pad reads as unplugged for 5 s from the builder's read (a panel whose reader is invalid for 30 frames
  confirms itself), 120 s from the session's end when the read isn't hooked. `off`: the game's own.
- **The hello's hashes**, in a thread started with the game (the hello waits for it at the barrier; the wait is logged):
  - `exe`: the RPX Cemu loaded (CafeSystem's `_pathToExecutable` through Cemu's file system: the base's, the update's or a graphic
    pack's replacement): the first 8 hex digits of its SHA-1 (what the modpack's exes are named by: be400445_got_hit.rpx's SHA-1 starts
    be4004451287), its size, Cemu's own hash of it (its log's "RPX hash (updated)": f3f8810d for be400445) and the probe's 64-bit hash.
    Run 90's logs say "RPX hash (updated): f86510a2" (TitleVersion v304) on all four sides: none of the modpack exes kept here
    (be400445's is f3f8810d), so the file the user's Cemu loads is another build or another packing of it; the dry run's hello line
    names it, and both PCs need that same file.
  - `files`: the update's content/patch folder without its regions' folders (`data(us_en)` ...): every path and size, the bytes of
    files up to 1 MiB, the first and last 64 KiB of bigger ones.
  - Information only (named in a refusal's "also", never a refusal by themselves): `~files_regional`, `~code` (the code folder's other
    files: its xml names the region), `~content` (the base content's paths and sizes), the file counts.
  - A refusal says it plainly: "the game's exe differs: here be400445 (N bytes), there ... (both sides need the same exe: the
    modpack's)", "the mod files differ (the update's content/patch folder: ...; both sides need the same modpack installed)", and for
    the mod files each side sends its patch folder's parts (the folders three deep, hashed apart, in 'p' control messages) so both
    name the folders: "the mod folders: different in data/fighter/mario; only here: ...; only there: ...". The descriptor's refusal says
    what must match ("on both PCs the same stage and rules, the host's fighter in P1 and the guest's in P2, the same fighters and
    colours").
- **A GPU call cut at its pending list's end**: a call (the ring's or a nested indirect buffer) into a pending display list (0055's
  live lists of the restore's batch, 0057's copy of one, 0146's pending lists of the last batch) that runs past where that list ended
  is cut there; counted, the first 8 logged with 0146's where / when and a 0xCAFEBEEF past the end; 0146's checks run after it (the
  backstop). Latte calls `GpuIndirectBufferCheck` (the size by reference). Not looked at while the probe's list lock is held elsewhere.
- The hello's patch list is `0101-0147`.

Logs (`[net] 0147: ...`): the hello's hashes ("the exe XXXXXXXX (path: SHA-1 ..., N bytes, Cemu's hash ...) ..."), "the other side's hello came from",
"the other side's player plays here on kpad1 (the stand-in: ...)", "the controllers remapped (CEMU_SMASH4_NET_PADS=remap): port 1 (the
host's player) plays here on ..., port 2 ...", at the end "the results (CEMU_SMASH4_NET_RESULTS=auto): the other side's player is in
P2 ...", a line per human panel the builder makes ("the results screen's panel N is slot S (a human): pad index I (PLAYERINFO +9);
confirms here 1 -> 0 ...: the panel waits for ..."), "the results' cleared ..." / the fallback's unplug lines, and at the next battle
whether the bits came back. `[rb] 0147: a GPU call into ... cut at that list's end ...` (the first 8); the 600-frame 0146 line gains
"0147: calls cut at their pending list's end N (N words, 0xCAFEBEEF past the end in N ...)".

The bats (`cemu/phase3/F1_host.bat`, `F1_join.bat`, CRLF; the guide `docs/friend-beta-guide.md`, `friend-beta-guide.txt` in the
zips): no settings file read (`CEMU_SMASH4_INI` points at a missing one), the seeds fixed (0x12345678 / 0x9ABCDEF0), run 90's checksum,
dump and guard settings (0140 - 0146 as run 90 ran them), no tape, no reference, no simulated link, no replay; `PADS=remap`,
`LOCAL_PAD=auto`, `OTHER_PAD=auto`, `RESULTS=auto`, `TAG=input`, `COUNTDOWN=free`, `HOLD_MS=750`, `DELAY=auto`, `WINDOW=6`, `LATE=on`,
the recording on. The host: port 7000, `PEER=any`, shows this PC's Radmin (26.x) address from ipconfig. The join: asks for the host's
address (`set /p`, IPv4 checked, four numbers 0 - 255; 127.0.0.1 allowed; a note when it isn't 26.x), port 7001, `PEER=<address>:7000`;
it refuses to start in a folder where the host's bat is running (a lock file). Both: the log folder found as Cemu finds it (the
`portable` folder next to Cemu.exe, else `settings.xml` next to it, else `%APPDATA%\Cemu`), a warning when `controller0.xml` /
`controller1.xml` aren't Wii U Pro Controllers, earlier logs moved to `earlier_`, the logs renamed `F1H_` / `F1J_` and zipped
(`F1H_logs.zip` / `F1J_logs.zip`, dumps and zips left out), the folder opened with the zip selected. The one-PC dry run: `F1_host.bat`
in one Cemu folder, `F1_join.bat` in a second with a `portable` folder, 127.0.0.1 (docs/rollback-phase3.md "Run 91").

The Actions build also uploads `cemu-smash4-friend-kit-windows-x64`: Cemu.exe, gameProfiles, resources, the two F1 bats, the guide,
THIRD_PARTY_NOTICES, patches-applied and built-from-commit (what a friend needs, without the test bats and docs).

Checked here:
- `rollback_store_test.cpp`: `TestResults0147` (the builder's read through the HLE: the other side's slot cleared with its other
  bits kept, the local slot and a CPU untouched, a second build the same; host and guest; hooked and not hooked; the slot by pad index
  and by "this side's pad on exactly one human"; the fallback: the other side's pad unplugged for 5 s from the builder's read, then as
  Cemu has it; `unplug`, `off`, a replay; a read of a slot nobody marked; the next battle's check; the settings), `TestCut0147` (run
  90's case: a call 0xb40 bytes into a pending list of 0xae0 -> cut at 0xae0; a call inside the list and one past it as handed; 0057's
  copy and a late list cut; a late list begun over again no longer cut; `log` not cutting), `TestHello0147` (the exe through `_pathToExecutable`, the patch folder without its regions, the refusals' text: "the game's exe
  differs: here 1c6828de (5000 bytes), there 09c81e82 (6000 bytes) ..."; the SHA-1 against hashlib's on FIPS 180's vectors and the
  padding's edges), `TestGame0147` (two Cemus: another exe and a fighter's file
  refused with "the mod folders: different in data/fighter/mario"; a remapped match with both sides' own player on kpad0: 88 frames
  the same on both sides, "ended at battle frame 120 with no desync", each side's results clearing the other's slot; the guest's slots
  the wrong way round refused: "the players are in different slots (here P1:host,P2:guest, there P1:guest,P2:host)").
- `net_mapping_test.cpp`: `TestFriend0147` (the plain refusals, the stand-in check's text, the slots, the host on any address: 120
  frames on both sides with the guest learned from its hello, the mod folders' parts: "different in data/fighter/mario; only here:
  data/stage/s1; only there: data/param/p").
- The store test and the net mapping test pass, also with AddressSanitizer and UBSan; `tools/rollback/*_test.py` pass; 0101 - 0147
  apply from scratch at `29f2f1f`; `check_gameplay_sites.py`: 0 of 374 sites differ on the vanilla v288 rpx and on the modpack's
  be400445 (0147's sites added: the builder's read and its neighbours 0x02181040 .. 0x021811AC, the other reader 0x02FFD750 / 54).
  `tools/bat_paren_check.py` passes on the F1 bats (0 ERROR).
- Not confirmed here: the pad index of a KPAD channel (2 + N, from the code; the panel lines log it); Smash 4's slots by A-press
  order with two pads; the bats on Windows (ipconfig's lines, the controller files' check, PowerShell's zip); the firewall's prompt;
  a real two-PC link; the results' clear in the real game; whether N14AJ's long call recurs (cut when it does); the bit's readers
  through virtual calls (not followed); the hashes' time on a full modpack folder (logged as the hello's wait).

Built with MSVC on Actions: run 48377197807 (commit b38d2d6; every step passed), artifacts 16322949150 (`cemu-smash4-windows-x64`,
sha256 `81e97ec8f941ade83e33297c64d030bce5124230986924b5acf17eb00aabd830`, sha1 of the zip `b7935c73186f5bd502d2e7f63a589e9257f29175`)
and 16322692748 (`cemu-smash4-friend-kit-windows-x64`, sha256 `00adc3bfb3075fc5c6ba3adb2cef7849aa4c5e1d52977449931999ff2995470d`,
sha1 of the zip `9952fedacd31eb2916ee72541acc15cb22c07a64`). Checked: `patches-applied.txt` ends with `0147-smash4-friend-kit.patch`
(47 patches), `built-from-commit.txt` says b38d2d6, `bats-included.txt` lists `F1_host.bat` / `F1_join.bat` (every bat in the zip the
same bytes as `cemu/phase1` - `phase3`), `friend-beta-guide.txt` the guide with CRLF; the friend kit holds Cemu.exe, gameProfiles,
resources, the two F1 bats, the guide, THIRD_PARTY_NOTICES, patches-applied and built-from-commit, each the same bytes as the main zip's;
`Cemu.exe` carries the hello's `0101-0147`, `CEMU_SMASH4_NET_PADS`, `CEMU_SMASH4_NET_OTHER_PAD`, `CEMU_SMASH4_NET_RESULTS`, the `rresRead`
hook and the 0147 log lines (the hashes with the SHA-1, the hello's sender, the controllers remapped, the results' panels, the cut
call) and refusals (the exe, the mod folders, the slots).

### 0148: run 92, the friend kit F2: the host's match copied to the guest

Run 91's guest (the user's friend) found setting up the exact same match on his PC too hard: both players had to pick the same rules,
stage, both fighters, costumes and slot order, and 0147's descriptor refused any mismatch. 0148: **the host sets the match up and the
guest's game takes it from the host** (`CEMU_SMASH4_NET_MATCH=copy`, the F2 bats; `off`, the default, keeps 0147's by-hand set-up, so
the earlier bats behave as before). docs/room-design.md's readings (made from code only) were checked by disassembling both exes
(cross_f v288 and be400445) at every address used; all the words are the same in both but the stage kinds' limit at 0x03014720 (0x80 /
0x96), which is read at run time.

- **The match link** (Smash4Net::MatchLink): its own UDP socket on the battle's port + 2 (the host 7002, the guest 7003; the battle's
  session on 7000 / 7001 is untouched), open from the game's start. The host (`PEER=any`) learns the guest from its first hello. Each
  side's early hello: `f2` (the link's version), `role`, `match=copy`, `patches` (0101-0148), `stagekinds` (0x03014720's cmplwi), `hooks`
  (on / off); a mismatch (`Smash4Net::MatchHelloCompare`) is logged and notified and nothing is copied (the guest doesn't hold). Messages:
  'M' the set-up (1198 bytes: D's 8 slot records 0x400, D +0x404, D +0x448 - +0x46F, MODE +0x00 - +0x1A, MODE's 8 pad entries, the host's
  own and stand-in pad indexes, the custom preset table bytes), 'T' SETTINGS (0x23C), 'S' the stage (D +0x470 - +0x47B). Each carries the
  run's nonce, a type and a sequence number (the set-up's count), is resent every 100 ms until acknowledged ('a'), and the receiver keeps
  the latest per type (a resent or older one acknowledged and dropped; a new nonce, the other side started again, starts over).
- **Three hooks**, placed only when 34 code words (`s_f2Words`, also in `check_gameplay_sites.py`) and the limit's cmplwi read as
  expected; otherwise `[net] 0148: no hook (the match copy): ...` naming the words, no link, 0147's behaviour:
  - **0x02176C04** (`mflr r0`, the match set-up's entry: MeleeLocalSequenceScene, the character select confirmed with result 2): the
    guest holds here (the game thread waits, as at the battle's barrier; "Netplay: waiting for the host's match (N s ...)" every 4 s;
    at most `CEMU_SMASH4_NET_MATCH_WAIT` s, 120) for a set-up newer than the last one taken to a battle, then writes D (0x1048BDCC,
    MENUSAVE = 0x10470D00 + 0x1B0CC, read in 0x0300266C) slot records (every slot's name index SEL +1 = 0: no name, 0x02FFC8E4 returns 0
    for it), D +0x404, D +0x448 - +0x46F (the slots' words, the rules +0x458 read by 0x0301347C, the stage choice mode) and MODE +0x00 -
    +0x1A (0x10488240 = 0x10470D00 + 0x127EC + 0x4D54; the rules 0x0301347C copies: 10, 8, 9 bytes) before the game reads them. Holding
    inside this hook avoids room-design's risk at 0x030CB3C8 (the scene's result is already taken; nothing re-reads it).
  - **The pads:** PSEL +0x9C (-> PLAYERINFO +9) is byte 0 of MODE +0xB58 + slot x 0xC (0x0301491C at 0x030149E8 / 0x030149F0). The host's
    human slots' pads are mapped to this side (the host's own pad -> the guest's stand-in, the host's stand-in -> the guest's own; auto:
    Controller 1 kpad0 = 2, Controller 2 kpad1 = 3). When the guest joined them in other slots, the whole 12-byte entries are moved into
    the host's slots (logged "moved P1 <- P2's ..."); when one isn't joined at all, nothing is moved and a notification asks for both A
    presses. So the guest still presses A on the keyboard and on his controller, **in either order**, and picks anything.
  - **0x02176C60** (`bl 0x030133FC`: SETTINGS 0x10470D30 built by 0x03013858, PLAYERINFO not yet by 0x03014D3C): the host sets its own
    name indexes to 0 (logged) and posts 'M' / 'T' (logged: every slot's type, fighter, costume, team, handicap, pad; the rules; a SETTINGS
    hash); the guest writes SETTINGS +0x70 - +0x9F (the stage and item switches, from each console's save) from the host's and logs every
    other SETTINGS byte that differs (the seed +0xA8 aside: netplay's own).
  - **0x03014E68** (`addi r3, r3, 0x470` in 0x03014E28, state 4, r3 = D): the host posts its stage pick; the guest (when it copied a
    set-up in this flow) holds for it and writes it (logged old -> new; a pick past the limit noted). Only for D = 0x1048BDCC (offline).
- Every write is logged with its old and new bytes. The guest's own picks are overwritten; 0147's descriptor stays the check at the
  battle (a set-up that didn't arrive in time means the guest's own set-up, refused unless it is the host's).
- The hello's patch list is `0101-0148`.

Logs (`[net] 0148: ...`): "the match copy (CEMU_SMASH4_NET_MATCH=copy): hooked at ...", "the match link: the other side's hello came
from ...: they go together", the host's "the match set-up N sent to the guest (...): P1 human fighter F costume C ... pad 2; P2 ...", "the
stage (D +0x470: ...) sent with set-up N"; the guest's "the character select confirmed (0x02176C04) ...", "the guest holds for the
host's match set-up", "the host's match (set-up N) written into this side's D ... and MODE ...: N bytes changed; P1: fighter a -> b, ...",
"the pads: ...", "SETTINGS (...): the stage and item switches ... written from the host's; every other byte the same as the host's", "the
host's stage written (D +0x470): ... -> ...".

The bats `cemu/phase3/F2_host.bat` / `F2_join.bat` (CRLF; from F1's, F1's kept): `CEMU_SMASH4_NET_MATCH=copy` (0149: `pick`),
`CEMU_SMASH4_NET_MATCH_WAIT=120`, the logs `F2H_` / `F2J_`, zipped as `F2H_logs.zip` / `F2J_logs.zip`; the steps they print: the host
sets everything (his fighter on his controller in P1, the guest's on the keyboard in P2, the stage not Random), the guest presses A on the
keyboard and on his controller, picks anything, starts, picks any stage. The friend kit's artifact now carries the F2 bats (F1's stay in
the main zip). The guide (`docs/friend-beta-guide.md`) has the guest's steps as 12 numbered one-action lines and the host's as 9.

Checked here:
- `net_mapping_test.cpp`: `TestMatchLink0148` (the host learning the guest from its hello, the guest's first two hellos lost and resent,
  a 1198-byte set-up posted before the guest was heard from, a message lost three times and an ack lost: both delivered once, a newer
  set-up kept over a late older one, the host started again (a new nonce) and its numbering taken, the hellos' compare text).
- `rollback_store_test.cpp`: `TestF2_0148` (the settings; an unknown exe: no hook, no link, the code words untouched; `off`; the host
  hooked, its set-up and stage read at its hooks and sent over a real match link on loopback; the guest with its own different fighters,
  costumes, rules, switches, stage, names and its pads joined the other way round: after its hooks D's slots (names 0), rules, MODE's rules,
  SETTINGS (but the seed) and the stage are the host's and its pad entries moved into the host's slots; a second match with the host's
  set-up coming 300 ms into the guest's hold (the notification shown); the stage and the set-up timeouts leaving this side's own; a host
  hello with another stage kinds' limit: refused, no hold).
- Both tests pass; `tools/rollback/*_test.py` pass; `check_gameplay_sites.py`: 0 of 408 sites differ on cross_f v288 and on be400445
  (0148's 34 sites added); `tools/bat_paren_check.py cemu`: 0 ERROR; 0148 applies on 0101 - 0147.
- Not confirmed here (needs the game): that D written at 0x02176C04 loads the written fighters (room-design's probe 3); the pad entries'
  other 11 bytes moved with byte 0 (byte 1 -> PLAYERINFO +0x26, low); the custom preset index (SEL +9) copied verbatim (its table byte on
  each side is logged); the stage pick's encoding for Random (the guide says not Random); whether blocking the game thread in the
  character select's confirm shows the notification (the barrier's hold does).

### 0149: run 92, each player picks his own fighter; the controls ids the same on both PCs

0148 had the host pick both fighters. 0149 (`CEMU_SMASH4_NET_MATCH=pick`, the F2 bats from now; `copy` keeps 0148's): **each player
picks only his own fighter, on his own controller (Controller 1)**; the rules and the stage stay the host's. The Smash 4 character
select needs two entrants before it starts, so each player still adds a second fighter (A on the keyboard, or a CPU): the merge
replaces it.

- **The pick ('P', both ways, at each side's 0x02176C04)**: this side's own player is the human slot (D slot +0x1E == 2) whose pad
  entry's byte 0 is this side's own pad (Controller 1, kpad0 = 2). Its message, versioned with room for a name tag: [0] the version 1,
  [1] flags (bit 0: a name-tag block follows; 0150's), [2] the player's pad entry's byte 1, [4 - 0x84) its D slot record (the name
  index 0), [0x84 - 0x86) the block's size (u16 LE), then the block. No own player found: no pick, a notification ("your own
  controller (Controller 1) didn't join the character select"), the host's set-up goes as it is (flags 0).
- **The host's merge**: at its confirm it holds (as 0148's guest: "Netplay: waiting for the other player's pick", every 4 s, at most
  `CEMU_SMASH4_NET_MATCH_WAIT` s) for the guest's pick newer than the one taken to its last battle; then **P1 = its own record, P2 =
  the guest's, P3 - P8 none** (type 1), logged old -> new. The pad entries: P1 this side's own pad, P2 the stand-in (Controller 2,
  kpad1 = 3); an entry nobody joined here is **made** from this side's own entry (byte 0 the pad, +8 -1: no amiibo), the others moved
  in order. Read for it (both exes): 0x02FFB118's reset (byte 0 -1, byte 1 0x78, +8 -1), byte 1 -> PSEL +0x121 (0x030149F4) ->
  PLAYERINFO +0x26 (0x03012E80), +8 an amiibo's id (0x03012FE8 with 0x02936950).
- **The guest** sends its pick, then takes the host's set-up ('M', its new flags byte +0x4AE bit 0: the picks merged) only when its P2
  is the guest's **current** pick (a pick changed after the host confirmed: "doesn't have this side's current pick in P2 ... waiting for
  the host to confirm again"); its pads as 0148, an entry for the stand-in made when not joined.
- **MatchLink**: a peer that started again (a new nonce) gets everything this side posted sent again (else the host's set-up acked
  by an earlier run of the guest never reached the new one).
- **The controls id fix** (docs/nametag-controls-research.md 6.1). The battle installs each human slot's control layout from
  **PLAYERINFO +0x26**, a name-table id that comes from the pad entry's **byte 1** (MODE +0xB58 + slot x 0xC + 1 -> PSEL +0x121), not
  from the name index (SEL +1) 0148 set to 0. 0148 moved the guest's own entries with their byte 1, so a name tag's layout (or Tap
  Jump off) gave the two games different controls for that slot from the first press. Now **both sides** (copy and pick) set byte 1 to
  **0x78 (none)** and the name index (D slot +0x19) to 0 in every human slot at 0x02176C60, before PSEL / PLAYERINFO are built (logged
  "the human slots (P1,P2): the controls ids ... set to none: P2 0x05 -> 0x78"). With 0x78 each game installs the default layout, and
  the match-end per-name records skip the slots (RESULT +7 = PLAYERINFO +0x26 == 0x78: the save untouched).
- **The descriptor's "controls"** (compared at the battle's agreement, both kinds): for each human slot `P<n>:<+0x26>/<+0x2E>/<hash>`,
  the hash of the record 0x030195F8 installs for it (+0x26 < 0x78: the name's, T = [0x1048EC94] + id x 0x4100 + 0x40B8; 0x78 and a 3DS
  pad: MODE +0xBBE + (pad - 0x11) x 0x3C; else the default 0x1014F2C0) with 0x030B6B74's derived word (`RbCtlWord`, replicating
  0x030B6B9C - 0x030B6C4C). A difference is refused: "the controls differ for P2 (here 05/00/..., there 78/00/...)". A side without the
  key (a recording from before 0149) is not refused. "~controlsmgr" (information): the input manager's copy at F0 for each slot, and
  each slot's record logged (`[net] 0149: P1's controls: id 0x78 ..., the record the default ...; the input manager's copy at this frame
  ... the same / differs`): whether the battle's start installed it before F0 (research probe P4 / P5).
- 37 more code words checked (`s_f2Words` and `check_gameplay_sites.py`): the pad entries' reset and readers, 0x030195F8's record
  choice, the name table's getter, the default record, the 3DS records, 0x030B6B74's copy and word, the name text's path (D slot +0x5C ->
  PSEL +0x5C, 0x030149C0; PSEL +0x5C -> PLAYERINFO +0xE8, 0x03013164).
- The hello's patch list `0101-0149`.

### 0150: run 92, name tags and controls (design A)

docs/nametag-controls-research.md 6.3. **Each player may use his own name tag: both PCs install its controls for him and show its
name**; the save is never written (the controls ids stay 0x78: no per-name records for netplay matches).

- **The block** (the pick's name-tag block, flags bit 0, 0x60 bytes): [0] the version 1, [1] the player's slot on its own PC, [2] its
  controls id (its pad entry's byte 1 at the confirm, before 0149's 0x78), [3] the record's source (0 the default, 1 the name's, 2 a
  3DS pad's), [4 - 8) the name's flags word (T + id x 0x4100 + 0x40F4: rumble per pad type; information, not applied), [8 - 0x44) the
  0x3C-byte record 0x030195F8 would install for it on its own PC (every button, Tap Jump, A+B smash, the modpack's Stick Smash and stick
  clicks: `tools/smash_button_cave.py`'s battle code reads only this record, its mapping state, the stick scale and its own click bytes),
  [0x44 - 0x5C) its name text (D slot +0x5C, UTF-16BE, at most 10 characters, terminated), [0x5C - 0x60) a hash of the rest. A block
  past the table, unterminated, of another version or with a wrong hash is refused (that player gets the default controls).
- **The host** merges the guest's block with its pick and, when both sides have the controls hook (the hellos' `controls=on`), arms
  both blocks at 0x02176C60 and posts them ('N', the set-up's sequence: [0] 1, [1] the slots 3, P1's and P2's blocks); 'M' carries
  flags bit 1 and both blocks' hashes (+0x4AF, +0x4B3; M is 1207 bytes). Otherwise 'N' with no slots and "no names or controls
  exchanged (why)": the default controls for both on both PCs.
- **The guest** takes the set-up only when its P2 block's hash is its current block's (a name tag changed after the host confirmed is
  held for, as a fighter), waits for the 'N' of the same sequence (whole, both blocks valid, their hashes the set-up's) and arms the
  same blocks at its 0x02176C60.
- **Armed** (both sides, logged "the names and controls for this battle (the same on both PCs); P1 (the host's player): name ...,
  controls id ..., the name's record ..."): the names written into D slot +0x5C (-> PSEL +0x5C -> PLAYERINFO +0xE8: drawn over the
  fighter and on the results), and the hook installs the records.
- **The install hook at 0x030B97A0** (`bl 0x030B6B74` in 0x030B976C: r3 the input manager's config, r4 the slot, r5 the record the game
  picked): for an armed slot, **only in the battle's install** (the saved return addresses on the stack: [r1 + 0x1C] = 0x030196F0 (in
  0x030195F8), [r1 + 0x94] = 0x02FC23C4 (the battle's start) or 0x0301976C with [r1 + 0xAC] = 0x030B9570 (a controller change's
  reinstall); and r3 = [0x102F7038] + 0xC), the exchanged record is written in place at r3 + r4 x 0x3C and r5 pointed at it:
  0x030B6B74's copy is then a copy onto itself and derives its word from it. The Controls menu's install (0x021B65F8), 0x0222E650's,
  the online mode's (0x030B990C), another config or an unarmed slot are left alone (logged, the first 4). Placed only when its own 85
  code words read as expected (`s_f2CtlWords`: 0x030B976C - 0x030B97BC, 0x030B6B74 - 0x030B6C50, the calls the gate reads); else "no
  controls hook" and `controls=off` in the hello (the rest of F2 still hooked).
- **Put away** when the battle's netplay session ends (and at the next set-up), logging the installs per slot ("the battle's start 1, a
  controller change 0"; "NEVER installed" if a battle ended with none: research probe P4). The descriptor's "controls" then uses the
  exchanged records for P1 / P2, so the two sides agree only when both installed the same.
- The hello's patch list `0101-0150`; the F2 bats and the guide say each player may use his own name tag.

Checked here (0149 / 0150):
- `rollback_store_test.cpp`: `TestF2Pick0149` (a stand-in guest's pick over a real link; the host's merge, P1 / P2 / none, the
  stand-in's entry made; the guest taking only a set-up with its current pick, held for a newer one, the timeout; a host whose
  controller didn't join; the pick's layout with its block; the ids 0x78 on both sides); `TestF2_0148` (copy: the ids 0x78 on both
  sides, the guest's own bytes 1 moved first); `TestControls0149` (0x030B6B74's word on hand-read vectors, the record each slot gets,
  the descriptor's values, the compare: a slot that differs refused, the manager's copy information, an older side not); `TestNames0150`
  (the blocks and their checks, the host arming and sending, the guest taking them only with its current name tag (held otherwise),
  both PCs armed the same with the names in D and the ids none, the descriptor the same on both, the install hook: the battle's start
  and a controller change written in place, the Controls menu's, 0x0222E650's, the online mode's, another config and an unarmed slot
  left alone, put away; a guest without the hook; an exe whose install code differs).
- `net_mapping_test.cpp`: the match link's resend to a peer that started again.
- `check_gameplay_sites.py`: 0 of 528 sites differ on cross_f v288 and on be400445 (0149's 37 and 0150's 83 new sites);
  `tools/bat_paren_check.py cemu`: 0 ERROR; 0149 applies on 0101 - 0148, 0150 on 0101 - 0149.
- Not confirmed here (needs the game, run 92's probes P1 - P8 in docs/rollback-phase3.md): that the pad entry's byte 1 holds the
  picked name's id at the confirm (P2: if not, the block says 0x78 and that player gets the default controls, logged); that the
  battle's start reaches 0x030B97A0 through 0x02FC23C0 (P4: the "installed" log lines); the names drawn (P6); no save write (P7, P8).
  Rumble per name isn't applied (the default on both). A replay of a match played with a name tag's controls is refused by the
  descriptor (the records aren't in the recording yet). The custom preset index (SEL +9) is still copied verbatim.

### 0151: the Extended Memory pack (MEM2 to 0x80000000) and the graphic packs in the hellos

The modpack now needs its **Extended Memory graphic pack** (a `[RAM]` mapping: MEM2 0x10000000 - 0x80000000). be400445's cave
(0x04BAF000: MEM2's free bytes at boot >= 0x50000000 set the flag [0x04BAF078]) then grows the pools: animation 46 -> 160 MiB, effect
60 -> 128, file resources 444 -> 704, the default heap to about 464 MiB, and the heaps and the arena (MEM2's top) sit above 0x50000000.
Every run before 0151 was without the pack, and 0105 - 0150 bounded guest pointers and ranges at 0x50000000.

- **MEM2's end read once** (`Mem2Read`, at the probe's install): `mmuRange_MEM2` as Cemu mapped it for the title (CafeSystem's
  `memory_mapForCurrentTitle` sets its end from the active packs' `[RAM]` mappings before the game loads). A base other than
  0x10000000, an end within 1 MiB of it or past 0xA0000000 isn't believed (the default kept, a WARNING). Logged at boot:
  `[mem] 0151: MEM2 0x10000000-0x80000000 (1792 MiB) as Cemu mapped it for this title: EXTENDED by a graphic pack's [RAM] mapping ...`
  or `...: the default ...`.
- **Every hardcoded MEM2 end** in 0101 - 0150 (grep for 0x50000000 / 0x4FFFFFFF), classified:

  | where | what it bounds | 0151 |
  |---|---|---|
  | `RbPlausiblePtr` (0105, the OS objects' scan) | a list pointer in MEM2 | MEM2's mapped end |
  | `RbEftRange` (0105, the effect heap from the effect manager) | the heap's range | inside MEM2 as mapped; the 256 MiB size cap kept (the pack's: 128) |
  | `RbFxHash` (0105, the effect requests' hash) | a request's name pointer | inside MEM2 as mapped |
  | `RbAnimRange` (0105, the animation heap) | the heap's range | inside MEM2 as mapped; the 512 MiB cap kept (the pack's: 160) |
  | `RbSndHash` (0105, the sound starts' hash) | the sound handle's bytes | inside MEM2 as mapped |
  | `RbFgAddrOk` (0142, the fighters' face / body GPU records) | a record's address | inside MEM2 as mapped |
  | `RbCtlRange` (0149, the controls records) | a record's range | inside MEM2 as mapped and accessible |
  | the rendering area 0x36600000 - 0x42220000 (0105) | the GPU's area (restored around, left out of the snapshot) | fixed without the pack; with it NU's graphics heap's range, learned (below) |
  | 0105's ref scan (lines removed by 0115 / 0116), 0146's comment, 7325's comment | nothing (gone) | notes only |
  | the exe's cave's test (`RbExtMemFlagText`, `RbAnimSize`) | the cave's own threshold 0x50000000 | kept: it is the exe's constant |
  | `CEMU_SMASH4_RB_WATCH`'s debug defaults | mapped addresses read, debug only | kept (note) |
  | Smash4Net `Mem2Range`'s default | a hello without `mem2` (a recording before 0151) | kept: those were all without the pack |

- **The rendering area with the pack**: the GPU's command buffers live in NU's graphics heap, whose only `NU::ThreadSafeTLSFHeapAllocator`
  (vtable 0x1020012C, made at 0x036D3DE0 for the graphics Mem2 heap, 0x0372EB34) holds its range at +0x44 / +0x48. 0142's free hook
  (0x036D3D5C) learns it from its first free (in the menus) and logs `[rb] 0151: NU's graphics heap (its allocator ...): 0x...-0x...`
  (without the pack it also says whether it lies inside the fixed area). With the pack and before it is learned the area is empty
  (the render region dropped, loudly).
- **The snapshot's regions, logged at each battle with their addresses** (0127's region set), plus `[rb] 0151: MEM2 ... (... MiB,
  extended by a graphic pack); the exe's Extended Memory flag [0x04baf078] set: the pools are grown ...; regions above 0x50000000:
  eft 0x6c400000-..., anim ...`. A region not mapped, overlapping, or not found (fm, nu, eft, anim, the root heap without its creation
  seen with MEM2 extended) is a `WARNING: ... DROPPED from the snapshot` line, and `WARNING: the snapshot is MISSING region(s) ...` sums
  them; without `data` or `root` rollback is off for the session (`0151: rollback OFF for this session`). The "not in the snapshot"
  line names the rendering area as known and the file resource heap (by design: loaded files; 0122 guards its control block).
- **The cost, logged at each battle**: `[rb] 0151: the snapshot's mirror: N MiB of host RAM (...), allocated and filled (the first
  save) in X ms; MEM2 ...`. In the store test's model of the two layouts: 270 MiB of mirror without the pack (first save 162 - 167 ms), 778 MiB with it (root 464 MiB, eft 128, anim 160; first save 424 - 486 ms) on this container; the real numbers come from the battle's line.
- **The hellos** (the battle's and the F2 match link's): `mem2=0x10000000-0x80000000` and `gpacks=` the active packs that change the
  game's memory or code (`name [ram]`, `[patches]`, sorted; "(not read)" until Cemu activated them: not compared), and the battle's
  `~gpacks_all=` every active pack with its presets and flags as Cemu's log's "Activate graphic pack:" lines
  (`Super Smash Bros. for Wii U/Graphics [Presets: 1920x1080] [patches]; .../Mods/Edit [content]`; information). CafeSystem.cpp calls
  `Smash4Probe::OnGraphicPacks` right after `GraphicPack2::ActivateForCurrentTitle` (GamePatch_scan, the probe's install, runs before
  it), so the F2 hello goes out once the packs are known. Refused with plain words, the sides named by their roles (the refused side
  shows the other's words, so "here" / "there" would read backwards there): "the Extended Memory pack is on for the guest's PC, off for
  the host's PC (MEM2 1792 MiB with it, 1024 MiB without): both PCs need the same graphic packs, with the modpack's Extended Memory pack
  on (Cemu: Options, Graphic packs)", "the graphic packs that change the game's memory or code differ (only on the host's PC: ...; only
  on the guest's PC: ...)" (packs that only change the picture don't matter). A replay names "this PC" and "the recording".
- **The game's files as Cemu loads them** (the user's dry run: the modpack is a graphic pack, "Super Smash Bros. for Wii U/Mods/Edit",
  whose content replacement lays its files over /vol/content/patch, and `Cemu_guest`'s portable `graphicPacks` held an older copy:
  "the mod files differ ... patch_files: here 4138, there 4282"):
  - the hashes' thread (0147) now starts from `OnGraphicPacks`, once the packs' redirects are in place: started at the probe's install
    (before the packs) it walked /vol/content/patch while Cemu added them, so its hash could depend on the timing;
  - each pack's content folder (CafeSystem passes it) is listed, so every file and each part (the folders three deep) is told apart:
    a graphic pack's content replacement or the update (`~patch_gp_files=`, a part's hash followed by `g` / `m`), logged `[net] 0151:
    /vol/content/patch as Cemu loads it: N files, M from the graphic packs' content replacement (... per pack), ... from the update`;
  - the refusal: "the game's files as Cemu loads them differ (the modpack's graphic pack laid over the update's content/patch folder: on
    the host's PC 4282 files, 4244 from graphic packs, on the guest's PC 4138 files, ...; the graphic packs active on the host's PC: ...;
    on the guest's PC: ...): both players need an exact copy of the same modpack graphic pack folder (copy the host's to the other PC,
    deleting the old copy first) and the same graphic packs ticked; the folders that differ: different in data/fighter/mario [here
    graphic pack, there update]; only here: ... [graphic pack]".
- The guide: both PCs with the same graphic packs and presets, the Extended Memory pack on; the guest deletes his modpack graphic pack
  folder and copies the host's in its place (the portable `graphicPacks` when the new Cemu has one); the new messages.
- The hello's patch list `0101-0151`. The patch touches CafeSystem.cpp (the call) and GraphicPack2.h (`HasRAMMappings`).

Checked here (0151):
- `rollback_store_test.cpp`: `TestMem0151` (MEM2's end read and not believed; every bound with and without the pack: pointers,
  the effect / animation heaps above 0x50000000, the effect and sound hashes, the fighters' GPU records, the controls records; the OS objects'
  scan; the graphics heap learned, a second allocator and one outside MEM2 logged; the rendering area fixed / learned / empty; the region
  set over the pack's layout with every region present, a dropped one loud, rollback off without root; the mirror's cost: a save /
  restore with writes in every heap), `TestGame0151` (the pack on the guest only: refused on both PCs with the same words; both with it
  and a snapshot region at 0x6C400000 the inputs write, the simulated link's corrections: 128 frames the same, loads 34 / 21, no desync;
  the recording replayed with the pack the same, without it refused), `TestHello0147`'s 0151 part (a content-replacing pack's files and
  parts told apart, "g" / "m"; the thread started by `OnGraphicPacks` when Rb_Install deferred it; the packs' texts), the 0147 / 0130
  refusals in the new words.
- `net_mapping_test.cpp`: `TestPacks0151` (Mem2Words / GpacksWords with and without roles, a replay's "this PC" / "the recording",
  the battle's Compare and the match link's MatchHelloCompare), `TestFriend0147` (the files refusal with the dry run's counts and packs,
  the same words from both sides; the folders' sources over a real link).
- Both tests pass, also with AddressSanitizer / UBSan; `tools/rollback/*_test.py` pass; `check_gameplay_sites.py`: 0 of 528 sites differ
  on cross_f v288 and on be400445 (0151 adds no code site); `tools/bat_paren_check.py cemu`: 0 ERROR; 0151 applies on 0101 - 0150.

Not confirmed here (needs the game with the pack): the layout with the pack (the tests use an estimate: root to 0x2E000000, the arena
at MEM2's top, eft 0x6C400000, anim 0x74400000); that the graphics heap's range is learned in the menus (the `NU's graphics heap` line)
and that the rendering area with the pack is that heap; the mirror's real size and first save's time with the pack (the battle's
log line). CafeSystem.cpp's call was syntax-checked here and built on Actions (below).

Built with MSVC on Actions (0148 - 0151, the friend kit F2's build): run 48447548278 (commit 212e9ac; every step passed), artifacts
16357075147 (`cemu-smash4-windows-x64`, sha256 `7024977e981ddd9aaedec59c082dcc8a0044b22b4ccecbcc28db2d6203842031`, sha1 of the zip
`a48c6bcd8b7bc0666cb6925e2442391ecb24f5a8`) and 16357105165 (`cemu-smash4-friend-kit-windows-x64`, sha256
`f8bdd573be6f5d00a1c7623f3ac144591b7389310cadbc582b92d0a259e34914`, sha1 of the zip `f2c66698dcc9f114b2f6bb85b97a7e9812e72e4f`).
Checked: `patches-applied.txt` ends with `0151-smash4-extended-memory.patch` (51 patches), `built-from-commit.txt` says 212e9ac;
`F2_host.bat` / `F2_join.bat` in both zips the same bytes as `cemu/phase3`; the friend kit's Cemu.exe, patches-applied,
built-from-commit, THIRD_PARTY_NOTICES and guide (CRLF, with the modpack graphic pack folder's steps) the same bytes as the main zip's;
`Cemu.exe` carries the hello's `0101-0151`, `~gpacks_all=`, the 0151 log lines (MEM2 as mapped, the graphics heap, the regions
DROPPED, the mirror's cost, /vol/content/patch as Cemu loads it) and refusals (the Extended Memory pack, the game's files).

### 0152: run 92's dry run, the player-number key, each side's own stage, the character select put back

The user's F2 dry run (one PC, two Cemus, the two set-ups different on purpose: the host Smash, Time 2 min, items off, P1 DK on its pad,
P2 keyboard fighter 21, Kongo Jungle 64; the guest Stock, P1 Mario costume 1 with the name tag "GUEST" on its pad, P2 keyboard fighter
30, Battlefield) ended at battle frame 7428 with no desync, but on **both** windows: stocks shown in a Time match (1), P2's HUD drawing
every modpack element (MP gauge, command menu, trait label) without a proper % / emblem (2), DK's panel with Mario's stock icon (3), no
hits between P1 and P2 (4), a white box instead of Mario on the results (6), and back at the character select a new panel for the pad
user with the old ones kept (7). The control test (both set-ups the same, no differing merge, no pad move) was all normal.

**The root cause of 1 - 4 and 6: D slot +0x21 is the slot's player-number key.** It was read as SEL +9 "custom preset" (room-design,
0148 - 0151's logs). The game:
- the D init gives slot s the key s and MENUSAVE +0x490 + s = s (`0x02867B30 stb r25, 0x21(r23)`, `0x02867B48 stb r25, 0x490(r11)`);
- `0x02909BB4(slot)` returns MENUSAVE +0x490 [D slot +0x21] (`0x02909C08` / `0x02909C14`) -> PSEL +0x98 (`0x03014A14`) -> **PLAYERINFO
  +3** (`0x03012E14`: the player's number, its HUD panel and results panel) and, in a free-for-all, PSEL +0x9B -> `0x028E208C` (rules
  +0 == 0: r6) -> **PLAYERINFO +0xC** (`0x03012EA0`: its colour, what decides who can hit whom);
- the table is only rewritten online (`0x02868E0C`, after `0x029094DC`'s online check); the game's own record move (`0x02C8F524`:
  `0x02C8F698 lbz r6, 0xa1(r5)` ... `0x02C8F6DC stb r6, 0x21(r5)`) keeps each destination slot's key.

0149's merge copied the guest's own slot-0 record whole into P2, its key 0 with it, and the guest copied that set-up: both PCs built two
players number 0 (the logs' "P2 ... custom preset 1 -> 0" on both sides; the V lines' FighterEntry e1 record at frame 0 has no `9c=1` as
in run 91, the same team / number as e0; DK took 0 damage all match). P1's HUD panel was bound twice (P2 last: Mario's icon on DK's
panel), P2's never (the modpack's caves draw every element, the default stock heads: the stocks in a Time match), the two had one colour
(no hits), and the results built panel 0 only (`0147: the results screen's panel 0 is slot P1` on both sides, no panel 1: the white box).
SETTINGS was the host's on both PCs (`every other byte the same as the host's`; the timer ran down: a Time match).

**The fix**: every record written into a slot (the host's merge, the guest's copy) keeps that slot's own key; the logs name it `key`
and print `0152: the player-number keys (D slot +0x21 -> MENUSAVE +0x490 -> PLAYERINFO +3 / +0xC): P1 key 0 -> number 0, P2 key 1 ->
number 1` (on the guest: `kept as this side's own slots'`, and where the host's key / number differs, which the battle's check then
refuses). The guest's hold for the host's set-up compares its pick without the key. The match descriptor gets **`players=P1:0/0,P2:1/1`**
(each entrant's PLAYERINFO +3 / +0xC, compared): different on the two PCs: refused ("the players' numbers / colours differ"); two
entrants with one number (with the match copy on: only a write into the select's records makes that): `,dup=P1+P2`, refused on both
sides even when both are the same ("two players have the same player number ...: the match set-up is broken (a stale or mixed copy ...);
go back to the character select and start again"). A recording from before 0152 has no key: not compared. The 0147 results bit clear is
unchanged: it finds the other side's player by its pad (PLAYERINFO +9), and with two numbers the builder makes panel 1 too.

**Item 5: each player's own stage (`CEMU_SMASH4_NET_STAGE=each`, the F2 bats; `host`: 0149's flow).** No hold at the character
select's confirm (0x02176C04): each side goes on to its own stage select (`0152: the character select confirmed ... no hold here`; the
confirm's set-up is the side's own for now: nothing sent or written). The stage select's pick ends in D +0x470 at state 3's entry
(`0x0217721C`: `0x02177294 bl 0x03014638` copies the chooser slot's +0x74 there); the hook at **`0x02177298`** (`bl 0x03014E28`, the
stage step's call) then:
- each side sends its pick ('P', as 0149) and its stage ('G': version 1, D +0x470, the pick's sequence): `0152: the stage select done
  ...: this side's stage pick (D +0x470) 001c... sent with its pick 1`;
- the host holds for the guest's pick and stage (the side that picked first waits: "waiting for the other player's pick (... they pick
  their fighter and stage and start)"), merges (keys kept) and draws: two picks that count -> a seed from both picks and their sequences
  (FNV-1a, the same numbers on both PCs) picks one (`0152: the stage: the host's pick ..., the guest's ...: drawn from the two picks
  (seed ...: the guest's)`); the same pick -> it; a pick still at the random id (D +0x471 = 0x030A9B54's `li r3, 0x2e`) yields to the
  other; both random -> the host's (the game resolves it);
- the guest holds for the host's set-up as 0149 (M / T / N, with its current pick in P2) and its stage ('S': 48 bytes, the drawn stage,
  the host's and the guest's picks, the seed, both sequences), checks its own pick is the one drawn with and the draw comes out the same;
- the set-up **runs again** from the hook: LR = 0x02177298, IP = 0x02176C04, so the game's own set-up (the rules, SETTINGS, PLAYERINFO
  from the merged D, the amiibo) runs with its hooks (the entry knows it is the second run; the SETTINGS step does the host's sending /
  the guest's switches, the names and controls as 0150) and returns to the hook, which writes the drawn stage into D +0x470 and makes
  the displaced call (`0152: the match set-up (0x02176C04) runs again from the stage step`, `0152: the stage ... sent with set-up 1`).
  The stage step (0x03014E68) checks D +0x470 (`0152: the stage step: D +0x470 = the drawn stage ...`).
State 3's update (0x02176DFC: `0x03017BE4`, the fighters' use counts) runs after the entry: it counts the merged players. The match
link's hello carries `stage=each|host` (compared: "CEMU_SMASH4_NET_STAGE: here each, there host ...").

**Item 7: the character select put back.** The guest's copy moves its pad entries into the host's slots (`moved P1 <- P2's (pad 3),
P2 <- P1's (pad 2)`), which the control test never did; back at the character select the select found its own pad in another slot (a
new panel, the old ones kept). Now the first write of a flow (the merge, the copy, the SETTINGS step's name ids) snapshots the select's
own state (D's records and +0x404 - +0x46F, MODE +0x00 - +0x1A, the pad entries), the SETTINGS step snapshots what was written, and the
hook at **`0x0217750C`** (`bl 0x02A4C6F0`, state 1's entry: the select entered the first time, back from the stage select, after a
battle's results) puts back every byte that still holds what was written (the game's own changes since are left): `0152: the character
select's own state put back (...): N bytes ...; the records P1 (...) ...; the pad entries P1 pad 3 -> 2 ..., P2 pad 2 -> 3 ...`. Each PC
then shows its own picks, name tags and rules again.

The hellos' patch list `0101-0152`. The F2 bats set `CEMU_SMASH4_NET_STAGE=each` (their names kept: the settings are the same but
that line).

**Code words** (s_f2Words, both exes the same; `check_gameplay_sites.py`'s 0152 sites): the key's init, read, PLAYERINFO +3 / +0xC,
the record move, the online rewrite; state 3's entry (0x021775C8 / CC, 0x02177270 - 0x0217729C, 0x03014638's copy, the random check
0x021772DC, 0x030A9B54) and state 1's (0x021774C0, 0x0217750C - 0x02177534). An exe that differs: no hook at all (0147's by-hand set-up).

Checked here (0152):
- `rollback_store_test.cpp`: `TestF2Each0152` (the settings; the hellos' stage; the draw: deterministic, a random pick yields, both
  outcomes; run 92's merge rebuilt through a model of 0x03014D3C: two players number 0, refused, the keys kept: `P1:0/0,P2:1/1`; the
  dry run's two set-ups with **two different name tags** ("HOST" id 5, "GUEST" id 6), different rules, fighters, switches and stages: no
  hold at either confirm, the host holding 300 ms for the guest's later pick, the merge (P2's key 1), the set-up run again through its
  hooks, the drawn stage on both PCs, the guest's pad move as in the dry run, both PCs with the same D, rules, SETTINGS switches,
  players, controls (ids 0x78, the exchanged records: 0150's path unchanged) and stage, and each PC's character select put back (a byte
  the game changed since left)); 0149 / 0150's tests now expect P2's own key; `F2Side` gives the slots the init's keys.
- `net_mapping_test.cpp`: `TestEach0152` (the "players" compare: dup on either side, a difference, a side without it; the match link's
  stage hello; 'P' / 'G' (lost twice) and the 48-byte 'S' over a real link).
- Both tests pass, also with AddressSanitizer / UBSan; `tools/rollback/*_test.py` pass; `check_gameplay_sites.py`: 0 of 564 sites
  differ on cross_f v288 and on be400445; `tools/bat_paren_check.py cemu`: 0 ERROR; 0152 applies on 0101 - 0151.

Not confirmed here (needs the game): the set-up's second run at state 3's entry (the tests model the game's calls; the code it runs is
global getters and writes from D, no allocation seen in 0x02176C04, 0x030133FC, 0x03014D3C, 0x03014C34); that the HUD, hits and results
are right with two numbers (the code path read; the dry run's case is the only evidence); where a Random stage pick is resolved (the
stage select may resolve it itself: 0x03019780 / 0x03014700 have no random draw; a pick still at 0x2E yields); the restore's effect on
the select's own panels (the D / pad state is the select's input; its panel objects aren't mapped: docs/room-design.md "The character
select's panel state").

Built with MSVC on Actions (0152, the friend kit F2's second build): run 48462038173 (commit 57bd8e2; every step passed), artifacts
16361987659 (`cemu-smash4-windows-x64`, sha256 `4655348f58ee4f0ed25534d629d5a99a0d0ba32f646477500e770186b0faf433`, sha1 of the zip
`bf4b883707f52df0162ce30be3c1e8ba78e14cb8`) and 16362611633 (`cemu-smash4-friend-kit-windows-x64`, sha256
`702f1ec066f9018262eefa5dc1659659764710799a91f798c243a0c11f4b6184`, sha1 of the zip `072d9a5233a1cb927023625d9a4f631b32be69aa`).
Checked: `patches-applied.txt` ends with `0152-smash4-net-player-keys-stage.patch` (52 patches), `built-from-commit.txt` says 57bd8e2;
`F2_host.bat` / `F2_join.bat` in the friend kit the same bytes as `cemu/phase3`; the friend kit's Cemu.exe the same bytes as the main
zip's, its guide the same as `docs/friend-beta-guide.md` (CRLF); `Cemu.exe` carries the hello's `0101-0152` and `CEMU_SMASH4_NET_STAGE`.
Checked on a fresh tree (29f2f1f + 0101 - 0152): the store test and the net mapping test pass; the site checks 0 of 564 differ on
cross_f v288 and on be400445; the bats' bracket check 0 ERROR.

### 0153: only the Smash mode's matches are netplay matches (the Controls test played locally)

The user: "make it so loading into the Control Test menu doesn't try to sync with a 2nd player". Options > Controls' test area is a
real battle: OptionViewButtonScene's init (0x021B01EC) builds it with battle mode 0xA (**`0x021B02E0` `li r3, 0xa`, `0x021B02E4`
`bl 0x03014540`**, the generic builder, which calls 0x03013858(mode): `0x03013924` `stb r31, 0x14(r30)`, SETTINGS +0x14 byte 0). Every
battle-world mode seeds its battle at the same place (the battle object's 0x02FF69A8, `0x02FF6A0C` `bl 0x02D87E00`: the det session's
seed hook), and `Det_OnBattleSeed` armed a session at every seed with no look at the mode: with `CEMU_SMASH4_NET=host` / `join` the
first boundary started the netplay session (the hello, the barrier wait for the second player). So the Controls test waited for a
second player, and so did **Training (0x18), the Home-Run Contest (0x12), Target Blast (0x13), Trophy Rush (0x14), Multi-Man (0x15 /
0x1A), Classic (0x16), All-Star (0x17), the Stage Builder's test (0xB), Events (0x1E), Master / Crazy Orders (0x1C / 0x1D) and a
challenger's battle (7)**. F2's stage step hook (0x03014E68) also ran for Training's and the online practice's stage steps (0x02C8FB84,
0x02FDA3D8: they call 0x03014E28 too).

The gate (`RbNgNetplayBattle`, at the seed): a battle is a netplay match only when it was set up through the Smash mode's character
select. The match set-up's entry **`0x02176C04`** (0148's hook; 0153 places it, and the character select's entry hook **`0x0217750C`**,
whatever `CEMU_SMASH4_NET_MATCH` says) marks the next battle (`[net] 0153: the Smash mode's match set-up (0x02176C04): the next battle
is a netplay match`); the character select's entry clears the mark (a set-up whose battle never came) and disarms F2's controls install;
and the battle mode must be one that set-up builds (0x02176BB4: menu mode 0x31 -> 5 Smash, 0x32 -> 6 8-Player, else 0). The mark stays
for the whole match (a second seed in it, e.g. sudden death, is still the netplay match's). Any other battle:
`[net] 0153: the Controls test (battle mode 0x0a, Options > Controls' test area; not set up through the Smash mode's character select
(0x02176C04)) isn't a netplay match: played locally (no hello, no hold, no session; netplay is for the Smash mode's matches)`, a note
on screen ("The Controls test is played locally (netplay is for Smash matches)"), the det session not armed (no session, no hello, no
hold, no merge, nothing written to the menus' state), F2's controls install disarmed. A Smash battle mode without the set-up, or a mark
with another mode's SETTINGS, is played locally with a WARNING in the line. The stage step's hook outside a Smash set-up leaves the
step alone (`[net] 0153: the stage step (0x03014E28, from 0x02c8fb88: Training) outside a Smash set-up: left alone (nothing sent, held
for or written)`; its caller from the prologue's saved LR at [r1 + 0xC]). Only for the game kinds (host, join, replay); the stress /
tape kinds and the match link's boot hello are unchanged.

**Code words** (s_ngModeWords / s_ngSetupWords, checked at boot; both exes the same; `check_gameplay_sites.py`'s 0153 sites, 612 in
all): 0x03013858's store (0x03013864, 0x03013910 / 18 / 24), the SETTINGS getter (0x02FFFF64 / 6C, 0x03000334), the set-up's mode
(0x02176BC4 - 0x02176BEC, 0x02176C54 - 5C), the set-up's and stage step's prologues (0x02176C04 - 0C, 0x03014E28 - 30), the confirm's
call 0x02176D90, state 1's entry (0x021774C0, 0x0217750C / 10); every mode's `li r3, mode` / `bl` pair is in the site check. A hook
site already hooked (F2 on) is told by its hook word. If the set-up's words differ, the battle mode alone decides (5 / 6:
`[net] 0153: only the Smash mode's matches are netplay matches, told by the battle mode alone ...`); if the battle mode's differ, no
gate (`[net] 0153: NO GATE: ...`, every battle as before 0153). The hellos' patch list `0101-0153`.

Checked here (0153):
- `rollback_store_test.cpp`: `TestLocal0153` (F2 off: the gate and both hooks placed; the Controls test's seed: not armed, no session,
  no net, under 50 ms, the menus' state (D, MODE with the pad entries, SETTINGS, PLAYERINFO) unchanged, the exact log line and note; 13
  other modes the same; a Smash match after the set-up armed (5, 6, 0), still armed at a second seed, the mark cleared at the character
  select; mode 5 without the set-up and a stale mark with mode 0xA local with the WARNING; F2's controls disarmed; the stage step from
  Training (0x02C8FB88) left alone, with the mark written; the fallbacks (0x02176D90 changed: the battle mode alone; 0x03013924 changed:
  no gate); the stress kind ungated, the join kind gated; **two Cemus**: the Controls test local on both, then the character select, the
  set-up and a Smash match: started, 58 frames the same on both sides, host "ended at battle frame 90 with no desync: the match ended").
- `net_mapping_test.cpp` passes unchanged; `tools/rollback/*_test.py` pass; `check_gameplay_sites.py`: 0 of 612 sites differ on cross_f
  v288 and on be400445; `tools/bat_paren_check.py cemu`: 0 ERROR; 0153 applies on 0101 - 0152.

Not confirmed here (needs the game): that the Controls test and the other modes play normally with host / join set (no wait, the
on-screen note shown once); that the set-up's mark is always followed by its battle (a mode reached from the character select without
the battle, e.g. backing out of the stage select, clears it at the select's entry; another path out of the Smash menu with the mark set
would leave it until then: the battle mode check still makes the next non-Smash battle local); the challenger's battle (7) and the
online modes not tried.

### 0154: run 93's crash: the fighters' preload set once, so the set-up's second pass left the confirm's fighters in it

Run 93's first 0152 dry run (one PC, `CEMU_SMASH4_NET_STAGE=each`; the host DK on its pad and the keyboard's fighter 21, Kongo Jungle 64;
the guest Mario on its pad and the keyboard's fighter 30, its stage 0x01) crashed **both** Cemus while the battle loaded; so did the
retry with later syncing and the one with the same stage on both sides. Both logs end at the same point: the set-up run again from the
stage step, SETTINGS, `the stage step: D +0x470 = the drawn stage 0a0a...`, the battle's heaps (0x800000, then the seed, `[det]
armed`, P1 / P2's controls installed, 0x1c2000, the effect heap 0x6c800000 size 0x8000000), one frame line, nothing. Run 92 (0151's
host-stage flow: one set-up pass, at the confirm, with the merged picks) loaded the same heaps, then the fighters, and played. The
stage is not it: 0x0A is the host's own pick (run 92 played it), the same-stage retry crashed too, and D +0x470 is the chooser slot's
+0x74 copied whole (0x03014638, 12 bytes; byte 1 the stage kind, which 0x03019780 resolves, the random id 0x2E included).

**The cause: the second pass through the match set-up (0x02176C04) can't change the fighters' preload.** 0x03014D3C (PLAYERINFO from D,
`0x02176C68`) ends with a loop calling **`0x03014584`** per player (**`0x03014E04`**), which calls `0x02E4DC90`: the preload manager
(`[0x10309028]`) keeps one entry per player (`0x030C3368`: manager + 0x58 + PLAYERINFO +0x55 x 4; made by `0x030C2D70` when there is
none) and **`0x030BFD84`** writes its fighter (+0x24 = PLAYERINFO +1) and costume (+0x28 = PLAYERINFO +6) **once**:
`0x030BFD88 lwz r12, 0x58(r11)`, `clrlwi. r0, r12, 31`, `0x030BFD90 bnelr` (bit 0 of +0x58 set: return), then sets the bit and queues
the entry's request (0x030BFD70). Only the character select's entry clears it (state 1's `0x0217750C bl 0x02A4C6F0` -> `0x02A4C744 bl
0x030BFFD8`: +0x58 = 0, the requests taken back, a release queued and waited for, `0x030C00C0`): in the game a confirm, a back-out to
the character select and a confirm again get a fresh entry. The battle's start loads each entry's fighter (`0x02FF22BC bl 0x030BFDF8`
over the battle's fighters). 0152 ran the set-up at the confirm with each side's own picks, then again from the stage step (no
character select in between) with the merged ones: the entries kept the confirm's fighters. On the host P2 stayed the keyboard's fighter
21 while PLAYERINFO named the guest's Mario; on the guest P1 / P2 stayed Mario / fighter 30 (PLAYERINFO: DK / Mario). Each battle
loaded fighters other than the ones it then built, on both PCs: the crash in the load. The rest of the second pass is rebuilt whole
(the rule object on the stack, SETTINGS, PSEL / PLAYERINFO); the amiibo step `0x03014C34` has a similar path but only for amiibo
players (none in netplay). The emulated call is sound: 0x02176C04 saves LR in the caller frame's LR word (r1 + 4 of 0x0217721C's frame,
the callee's slot), returns with r1 restored and the nonvolatile registers kept, and 0x03014E28 takes no argument (it reads MENUSAVE / D
itself); the stage select's scene changes come after 0x03014E28 in state 3's entry. Certainty: high from the code (the latch is
unconditional, and every merged slot whose fighter changed kept the old one); the game has to confirm (below).

**The fix** (only with `CEMU_SMASH4_NET_STAGE=each`): the confirm's pass leaves the preload call out, so the pass after the stage
select is the preload's only pass, from the merged picks - what the game does with a single pass. A hook at **`0x03014E04`** (`bl
0x03014584`): when 0x03014D3C was called from the match set-up (its return address 0x02176C6C at [r1 + 0x14C]) in the confirm's pass of
the each flow, the call is skipped (the loop goes on; `[net] 0154: the confirm's set-up: the fighters' preload (0x03014584 at
0x03014E04) left out; it is made once, from the merged picks, when the set-up runs again after the stage select ...`). The stage
select reads PLAYERINFO / SETTINGS from the confirm's pass (the player count for its stage list, the rules), not the preload, so it
is unchanged. Everything else of the confirm's pass is kept (no hold before the stage select, each side's own stage, the later picker
waits, the drawn stage the same on both PCs, as 0152). The set-up always runs again when the confirm left the preload out, also when the
guest's take of the host's set-up failed (`[net] 0154: the host's set-up wasn't taken: the set-up runs again for the fighters'
preload, from this side's own set-up`; the battle's check then refuses a mismatch as before). At the stage step each player's entry is
checked against PLAYERINFO: `[net] 0154: the fighters' preload (the battle's start loads each entry's fighter): P1 fighter 5 costume 0;
P2 fighter 4 costume 0 (left out of the confirm's pass, made by the set-up run again: 8 calls)`; an entry set by an earlier pass is
named `STALE` with a note on screen (go back to the character select). The hook goes in with 0x02177298's or not at all (then `each`
falls back to the host's stage, as 0152 did without 0x02177298). Another mode's set-up calling 0x03014D3C (the return address differs)
is left alone; 0153's mark / stage-step gate / character select hooks are unchanged and don't touch 0x03014E04.

`CEMU_SMASH4_NET_STAGE=host`: no hook at 0x03014E04 or 0x02177298 (0149 / 0151's flow: one pass, at the confirm, with the merged
picks; run 92 loaded fine on it) - the fallback if `each` still fails. The hellos' patch list `0101-0154`.

**Code words** (s_f2Words, 130 now; both exes the same; `check_gameplay_sites.py`'s 0154 sites, 637 in all): 0x03014D3C's frame and
saved LR (0x03014D3C, 0x03014D4C), the set-up's call and return (0x02176C68 / 6C), the loop (0x03014DF4 - 0x03014E08), 0x03014584's
call (0x030145F0), 0x02E4DC90's index / make / costume / set (0x02E4DCB8, DD50, DD70, DDE8), the latch (0x030BFD88 - 90, A0, AC), the
entry table (0x030C3368 / 70), the character select's reset (0x02A4C728, 0x02A4C744; 0x030C0004 in the site check) and the battle's
load call (0x02FF22BC, site check).

Checked here (0154):
- `rollback_store_test.cpp`: a model of the preload in `TestF2Each0152` (`F2GamePre`: 0x03014E04's hook, 0x02E4DC90's entry by
  PLAYERINFO +0x55, 0x030BFD84's set-once latch; `F2PreCssReset`: 0x02A4C6F0; `F2PreMatches`: what the battle's start loads against
  PLAYERINFO; `F2GameBuild` now writes PLAYERINFO +1 / +6 / +0x55). **0152's game** (no hook: every pass makes the call): the confirm
  latches P1 fighter 4 and P2 fighter 0x15, the second pass with the guest's fighter 3 can't change P2 (`STALE, the entry has fighter 21`); the test's
  checks fail on 0152's behaviour (built with the skip taken out: 7 FAILs, among them both sides' `F2PreMatches()` after the
  stage step: the host's battle would load P2's keyboard fighter). 0154: the confirm
  makes no preload call on either side (`s_f2PreSkipped` P1 + P2), the set-up run again makes all 8, and both PCs end with the merged
  fighters in the entries (`P1 fighter 4 costume 0; P2 fighter 3 costume 1`, the same on both); the guest whose host doesn't answer
  still runs the set-up again for the preload; `STAGE=host`: neither hook placed (the words unchanged).
- A test-only fix to 0153's `TestLocal0153` (part 8, the two Cemus' Smash match): it desynced at its first frames (`DESYNC at battle
  frame 4`, 5 FAILs) whenever `TestGpuCmdBattle` ran before it, on a fresh 0101 - 0153 tree with 0153's own test too (the whole suite:
  3 runs of 3 there; that test then `TestLocal0153` alone: fails; `TestLocal0153` alone: passes). `TestGpuCmdBattle` leaves GX2's
  command pool (A + 0x3000 - 0x4000, kept across battles, left out of the snapshots) registered; part 8 now plays its match with the
  GX2 command state cleared and puts it back after (as `TestLastLists0134` keeps its own). The whole suite then passes (`all passed`).
- `net_mapping_test.cpp` passes unchanged; `tools/rollback/*_test.py` pass; `check_gameplay_sites.py`: 0 of 637 sites differ on cross_f
  v288 and on be400445; `tools/bat_paren_check.py cemu/phase3/*.bat`: 0 ERROR; 0154 applies on 0101 - 0153.

Not confirmed here (needs the game): that the battle loads and plays with `each` (run 93's set-ups: DK + fighter 21 on the host, Mario
+ fighter 30 on the guest, two different stages); that the fighters' preload left out of the confirm costs nothing more than a longer
battle load (the stage select shows no fighters); that nothing else in the set-up's second pass is set once (the logs' `0154: the
fighters' preload` line shows the entries; a crash with that line clean points elsewhere).

Built with MSVC on Actions (0153 + 0154, the friend kit F2's third build): run 48474962130 (commit 6315029; every step passed), artifacts
16367994836 (`cemu-smash4-windows-x64`, sha256 `17e4358fc76497ab92ba329f877f811ba34c7d4bbaa0fb480c2a4e312179202a`, sha1 of the zip
`a3c786260711bc1444dfa46f4fa7879f7f12514b`) and 16368074862 (`cemu-smash4-friend-kit-windows-x64`, sha256
`d35561f6034e9b5dcf1a1b0597288e77122000507986aa28e3fc5ccb3ede9ef8`, sha1 of the zip `f131670f841a3030813087edfb4eaeacae793801`).
Checked: `patches-applied.txt` ends with `0154-smash4-net-preload-once.patch` (54 patches), `built-from-commit.txt` says 6315029;
`F2_host.bat` / `F2_join.bat` in both zips the same bytes as `cemu/phase3`; the friend kit's Cemu.exe the same bytes as the main zip's,
its guide the same as `docs/friend-beta-guide.md` (CRLF); `Cemu.exe` carries the hello's `0101-0154`, the 0153 lines and the 0154
preload line. Checked on a fresh tree (29f2f1f + 0101 - 0154): the store test and the net mapping test pass; the site checks 0 BAD on
cross_f v288 and on be400445; the bats' bracket check 0 ERROR.

### 0155: one controller per PC (the other player's place a CPU panel, the lobby, a virtual Controller 2), 0154's diagnostic fixed

Up to 0154 each PC needed two controllers: its own player's (Cemu's Controller 1) and a stand-in for the other player (Controller 2, the
keyboard). The stand-in had two jobs. In the character select it joined as a second fighter, since the select needs two entrants to
start; the other player's pick then replaced it. In the battle its KPAD channel (kpad1, pad index 3) was the one the other player's
records were read on. 0155 does both without a second controller.

**The character select's panels (what could and couldn't be driven).** A panel is made from D (0x1048BDCC, 8 x 0x80) and the pad
entries (MODE +0xB58) when the select's scene starts (CharacterSelectNormalScene: factory 0x02A6D5FC, ctor 0x0204681C, size 0x3C8; its
init 0x020469A0; the per-slot panel objects at scene +0x3B4, read at 0x02047538 -> 0x0204D0FC, which reads D slot +0x1E / +0x1A / +0x1C).
While the scene runs, a slot changes only through **0x0204C188** (a panel's join / pick: the scene, a player object from the global
manager [0x102F72C4] (+0xB its slot), the pick, the costume, ...), which calls **0x0290ADA4** (slot, the 0x5C-byte SEL): it copies D,
sets the slot's SEL, resolves Random (0x030A0EFC) and the costume (SEL +7 = SEL +2, SEL +8 from SEL +4: 0x0290AF38 / 0x0290AF48), then
writes D through 0x02868FB4 (MENUSAVE, &D, 2, 0: a 0x490-byte copy and a listener's notify) or, online, sends it (0x029E813C). The
human join paths (0x0204CB30, 0x0204CC08, 0x0204CD10) and the amiibo join (0x0204CE5C, which prefers a "none" slot, then a CPU) all go
there. Driving a panel live means calling that UI code with the select's own player objects (they persist across scenes: run 92's
"extra panel" came from a pad entry left in another slot), which can't be checked without the game. So 0155 uses the route that
needs no call into the select: **the other player's place is a CPU in D, written at the select's entry**, the state the game itself
keeps between matches when a CPU took part.

**The placeholder** (`CEMU_SMASH4_NET_OTHER_PANEL=cpu`, set by the F2 bats; `plain`: the default fighter always; `off`, the default:
none). At the character select's entry (0x0217750C, 0152's hook, after its put-back), in the Smash mode (MODE +0x68 = 0x31, or 0x32
8-Player: 0x02176B60 reads it through 0x02FFB52C `addi r3, r3, 0x68`; 0x02176BB4 maps them to battle modes 5 / 6), a CPU record goes into
P2 (else P1, else the first of P3 - P8 that is "none" or a CPU; never over this side's own player): D slot +0x1E = 0 (CPU), the fighter
+0x1A / +0x1F and costume +0x1C / +0x20 the other player's latest pick (the lobby below; else its last 'P'; else the panel's own CPU's;
else Mario, UI id 4, costume 0), +0x19 (a CPU's level: 0x03014A7C `lbz r5, 1(r30)` -> 0x028E26F8) kept when 1 - 9, else 3 (the D init's),
the slot's pad entry the reset one. Nothing is written when another human or an amiibo is in the select (the two-controller way: the
keyboard joined) or in another menu. The player joins with his one controller and confirms (two entrants). The merge (host) and the
copy (guest) then put the other player in P2 / P1 exactly as before: 0149's pad step makes the stand-in's pad entry (pad index 3) since
nobody joined on it here (`P2 made for pad 3 (not joined here)`). 0152's put-back restores the select with the placeholder in it, and
the next entry refreshes its fighter. Logs: `[net] 0155: the other player's place: P2 a CPU panel (was none), fighter 4 costume 0
(nothing from the other player yet: the default); this side's own player not joined yet ...`; the first time a note on screen: `P2 is the
other player's place (a CPU panel until the match starts): join with your own controller and pick`.

**The lobby ('L').** Each side sends its player's state over the match link (latest kept, resent until acked): [0] version 1, [1] 0 not
joined / 1 choosing / 2 ready (the confirm, 0x02176C04), [2] its slot, [3] its pad entry's byte 1, [4 .. 0x84) its D record (name index
0). It is looked at every 15th GamePad read (OnPadRead, the game thread; a mutex as the hooks may run on another core) while in the
select, sent when it changes; the other side's is logged (`[net] 0155: the other player is choosing: P1 fighter 4 costume 1, "GUEST"
('L' 3)`) and shown as a notification when its state, fighter, costume or name changes, and it gives the next placeholder its fighter.
The panel itself isn't redrawn while the select runs (the notifications are the live part).

**The virtual Controller 2** (`CEMU_SMASH4_NET_VIRTUAL_PAD=auto`, the default; `off`). The game reads a KPAD channel only once its
connect callback ran for it: 0x033712E0 (channel, error) sets the channel's entry (0x10575700 + ch x 0x24) +1 = 1 on success
(0x03371368), and the game's read 0x03371CF4 calls KPADReadEx (0x03371D84) only when +1 != 0 (0x03371D3C / 0x03371D4C). Cemu calls the
callback with "connected" only for channels it has a controller on (padscore's TickFunction). Without a Controller 2 the game would
never read kpad1, and 0127's virtual reads (which give the stand-in's pad the other player's records in a battle session) would never
run. So, with `CEMU_SMASH4_NET_PADS=remap`, the stand-in on a KPAD channel (`OTHER_PAD` auto: kpad1) with no controller in Cemu and every
channel before it used (Controller 1 a Wii U Pro Controller on kpad0), CafeSystem.cpp makes a **Wii U Pro Controller with no device**
(`InputManager::set_controller(n, Pro)`, the first Controller number nobody set; checked to have landed on that channel, else removed)
right after the graphic packs. `Smash4Probe::VirtualStandinWanted` decides and `OnVirtualStandin` logs: `[net] 0155: Cemu's Controller 2
made as a Wii U Pro Controller with no device on kpad1 (CEMU_SMASH4_NET_PADS=remap, the stand-in on kpad1 (pad index 3), no controller
there in Cemu) ...`. It isn't saved (opening Cemu's input settings and saving there while the game runs would save it as Controller 2,
harmless: it then simply is the stand-in). It reads at rest outside the battle sessions (it never joins the select); in them it is the
other player's pad, as the keyboard was: the barrier's auto stand-in is the next connected pad (kpad1), the merge's pad index 3, the
results' "confirms here" bit of that slot cleared (0147). A Controller 2 that is set (the keyboard) stays the stand-in: the two-controller
way is unchanged (`... kpad1 has a controller in Cemu already (Controller 2, the two-controller way): it is the stand-in, none made`).

**0154's diagnostic.** The preload manager is **`[0x102F9028]`**: the code builds it as `lis rX, 0x1030` then `-0x6fd8(rX)` = 0x10300000 -
0x6FD8 (0x02A4C70C / 0x02A4C728 at the select's entry, 0x02E4DCF8 / 0x02E4DD04 in the entry's set-up, 0x02FF2294 / 0x02FF22A8 at the
battle's start). 0154 read 0x10309028 (the offset's sign lost): run 95's `the preload manager isn't there`, nothing compared. Now the
stage step's line compares, and the entries are logged again at the battle session's start (`[net] 0155: the fighters' preload at the
battle's start (the manager [0x102f9028], loaded by 0x02FF22BC -> 0x030BFDF8): P1 fighter 5 costume 0; P2 fighter 4 costume 1`).

The hellos' patch list `0101-0155`. Code words: s_f2Words 136 (6 added: the manager's three `lis` / `-0x6fd8` pairs, the battle's
load call); `check_gameplay_sites.py` 657 sites (20 for 0155: the manager, the menu mode, the CPU level, the select's slot write, the
KPAD connect callback and read).

Checked here (0155):
- `rollback_store_test.cpp`, `TestOnePad0155`: the manager's address computed from the code words (0x102F9028) and the stage step's
  comparison made there (and not at 0x10309028); the virtual Controller 2's decision (one pad: made on kpad1 as Controller 2, or 3 when
  Controller 2 is a GamePad; a real Controller 2: none; no Controller 1: none; `OTHER_PAD=kpad2` / vpad0; `PADS=same`; `off`); then
  both sides with one human each over real loopback match links: the host's select gets P2 as a CPU Mario (two entrants), the guest's
  lobby states shown (choosing, ready, with "GUEST"), its own sent (not joined, choosing with DK and "HOST", ready); the merge (P2 the
  guest's Mario, a human, on pad index 3; P1 DK on 2; keys 0 / 1; "HOST" / "GUEST"); the fighters' preload once, from the merged picks;
  the battle's pads (P2 on the virtual controller's channel); the results (the other player's bit cleared, on both sides); the put-back
  (P1 DK on its pad, P2 the placeholder again, now the guest's Mario); none with a human in P2 (the two-controller way) or outside the
  Smash mode; then the guest: the host's state shown, its placeholder the host's DK, its own Mario on its one pad, the host's set-up
  taken (P1 the host's DK on pad index 3, P2 its own on 2), the same players / controls / preload as the host, its results and its
  put-back. Without the fix it fails: built against 0101 - 0154 it doesn't compile (no placeholder, lobby or virtual pad); with 0154's
  manager address and no placeholder (the two changes taken out of this tree): 12 FAILs. The whole suite: `all passed`.
- `run_net_mapping_test.sh`: passes; `tools/rollback/*_test.py`: pass; `check_gameplay_sites.py`: 0 of 657 sites differ on cross_f v288
  and on be400445; `tools/bat_paren_check.py cemu/phase3/*.bat`: 0 ERROR; 0155 applies on 0101 - 0154 (a fresh 29f2f1f tree, the same
  bytes as the tree it was made in). CafeSystem.cpp's block checked for syntax against the tree's headers (the store test doesn't build it).

Not confirmed here (needs the game): that a CPU record written at the select's entry shows as a CPU panel with that fighter and lets
one human confirm (the game keeps CPUs in D between matches, so the select should build it as its own); that the human's first press
takes P1 and leaves the CPU in P2 (the join's slot choice for a human isn't mapped; if it took the CPU's place, the select would hold
one entrant again: then the fallback is the keyboard as Controller 2, as before); that the game connects and reads the device-less Pro Controller on kpad1 as it did the keyboard's (the connect
callback also needs the channel's entry +0 set, 0x0337131C, which run 95's keyboard on kpad1 had); that a Mii Fighter or a modpack
fighter shown as the CPU placeholder is drawn without trouble (the default Mario avoids it with `plain`).

Built with MSVC on Actions (0155, the one-pad friend kit): run 48484753307 (commit 09cea8a; every step passed), artifacts
16373196827 (`cemu-smash4-windows-x64`, sha256 `932327c8916968425ebd62ea5e8f2c050cbab1d0911a58398ce1b5a00b414ad0`, sha1 of the zip
`85df64e2710f3e80c704754f49d6e266e347acea`) and 16371958670 (`cemu-smash4-friend-kit-windows-x64`, sha256
`d45c36eab54d9081511338e6cf1850664b0f0fc67388eb7e7e8bb71474d39987`, sha1 of the zip `07d323ea1fba90eafd49cdc5147c489e6cf838cd`).
Checked: `patches-applied.txt` ends with `0155-smash4-net-one-pad.patch` (55 patches), `built-from-commit.txt` says 09cea8a;
`F2_host.bat` / `F2_join.bat` in both zips the same bytes as `cemu/phase3`; the friend kit's Cemu.exe the same bytes as the main zip's
(so CafeSystem.cpp's virtual Controller 2 compiled with MSVC), its guide the same as `docs/friend-beta-guide.md` (CRLF); `Cemu.exe`
carries the hello's `0101-0155`, `CEMU_SMASH4_NET_OTHER_PANEL` and `CEMU_SMASH4_NET_VIRTUAL_PAD`. Checked on a fresh tree (29f2f1f +
0101 - 0155): the store test and the net mapping test pass; the site checks 0 BAD on cross_f v288 and on be400445; the bats' bracket
check 0 ERROR.

### 0156: the CPU panel made (run 96: the Smash menu's select is menu mode 0x1), with the game's own CPU path's fields

Run 96 (the 0155 kit): "the CPU panel doesn't appear", "the P2 slot was empty". Both logs, at every entry of the select: `[net] 0155:
the character select entered in menu mode 0x1 (MODE +0x68; not 0x31 Smash or 0x32 8-Player): no placeholder`. 0155 never wrote it.

**The menu mode.** 0155 took 0x31 / 0x32 as the Smash modes from 0x02176BB4 (0x31 -> battle mode 5, 0x32 -> 6) and from the scene's
init 0x020469A0 (0x31 -> its +0x3C4 = 0x370003). The Smash menu's select runs in mode **0x1** (run 96, both sides, every entry); 0x32 is
8-Player Smash (0x02176FAC: `bl 0x2176b60; cmpwi r3, 0x32` picks CharacterSelectMelee8Scene, else CharacterSelectNormalScene). The
hook (0x0217750C) is state 1 of the Smash sequence itself (its vtable entry 0x10020E0C = 0x02177468), so every entry is that flow's
select: 0156 makes the placeholder in any menu mode there and logs the mode and the scene (`[net] 0156: the character select entered
in menu mode 0x1 (the Smash sequence's select: CharacterSelectNormalScene)`).

**The game's own CPU path.** A panel's type button is **0x028BB95C** (the panel class, vtable 0x100AE6A8 +0x8C; the panel's +0x18 its
slot). From "none" it goes to "human" when a controller is on the panel, else to a CPU (0x028BBB00), and for a CPU (0x028BBB50 on):
SEL +0 (D slot +0x18) = `[0x103393F0]` (0), SEL +1 (+0x19, the level) = `[0x103393EC]` (3), MODE +0xDDC + slot x 4 (0x02FFC950) =
`[0x103393F4]` (150); with no pick (+0x1A 0xFF, 0x028BBC70) **0x028BB88C**: +0x58 (SEL +0x40) = -1, **+0x1B (SEL +3, the pad / player
driving the slot) = 0xFF**, +0x50 (SEL +0x38) = -1, a pick (random when `[0x103393F8]` is set); then 0x0290ADA4(slot, SEL) writes it
(offline: the copy into D, each slot's costume made unique by 0x0290A05C, D's listener told through 0x02868FB4 -> 0x02868AE4). 0155
wrote the type, pick, costume and level only. 0156 writes every field the path writes (the three values read from the exe at run time;
a slot that is a CPU already keeps its level, as the game keeps it between matches); the pick stays the other player's latest. The costume
isn't made unique against this side's own (the merge replaces P2 anyway).

**The scene reads D itself**, so no call into it is needed: its running state (0x030AD118, set once its load is done, calls vtable +0xFC
= **0x02053988**) calls each panel's **0x028BBDE0** (vtable +0x24), which reads the slot's D +0x1E (0x028BBE10) and redraws the panel
when it isn't the type the panel shows (+0x54: -1 at the panel's making 0x028BB0CC, set at 0x028BBF08). A D write before the scene is
made (the hook runs before 0x02177534 makes it) or while it runs shows on its next update. (0155's README said the panels were built from
D at the start and "not driven from outside"; they needn't be.) A controller's join (0x0289EF8C, offline) takes the first panel, in
order, that isn't an amiibo's and has no player object on it (through 0x0289EC94, which also needs the panel's reserved pad -1 or that
pad): this side's one human takes P1, the CPU stays in P2.

**The watch and the logs.** At the write: `[net] 0156: P2 before: type 1 +18 00 level 3 pick ff/ff ...; after (the game's CPU path's
fields): type 0 +18 00 level 3 pick 04/04 costume 00/00 pad ff +50 ffffffff +58 ffffffff MODE+DDC 150 ...`. Then at every 15th GamePad
read in the select: the slot's first change is logged with every field (`P2 changed by the character select N GamePad reads in: ...`);
cleared back to "none" within 300 reads (about 5 s: the select's start, before anyone could reach its button) the placeholder is put
back once (`P2 cleared by the character select ... put back once`); still the CPU written after 300 reads, logged once (`P2 still the
CPU panel written, 300 GamePad reads into the character select`).

**Another exe.** The 34 code words the path relies on (s_f2PanelWords: the scene choice, the toggle's CPU branch, its three data loads,
MODE +0xDDC, 0x028BB88C's resets, the slot write, the refresh) are checked at the install; a mismatch means no placeholder (logged: `no
placeholder panel: this exe's CPU-panel code isn't the one read (...)`), the rest of F2 unaffected. Both exes have them, and the same
data (3, 0, 150).

**The bats.** Run 96 had Controller 2 still set on both PCs (`no virtual Controller 2: kpad1 has a controller in Cemu already`), so the
one-controller way's virtual pad never ran. The bats' note is now a WARNING that says how to turn it off (Cemu on its own: Options, Input
settings, the "Controller 2" tab, "Emulated controller": Disabled; or, with Cemu closed, rename `controllerProfiles\controller1.xml`).

The hellos' patch list `0101-0156`. `check_gameplay_sites.py` 688 sites (31 added for 0156; 0155's "0x31 Smash" line corrected).

Checked here (0156):
- `rollback_store_test.cpp`, `TestCpuPanel0156`: the select as the game builds it, modelled: menu mode 0x1 (run 96), state 1's entry
  (the hook), then the scene made (each panel's shown type -1) and updated (D +0x1E against the type shown): P2 shows a CPU; its fields
  equal what the game's CPU path (modelled from 0x028BB95C / 0x028BB88C) writes on the same slot, pick and costume aside (+0x18 0, level 3,
  +0x1B 0xFF, +0x50 / +0x58 -1, MODE +0xDDC 150, from stale values); the watch: cleared by the select's start, put back once and shown
  again, cleared again, logged and left; left alone, "still the CPU" after 300 reads, a later change kept; a CPU slot already there keeps
  its level and its +0x1B / +0x50 / +0x58 (the game's path resets them only with no pick), in modes 0x32 and 0x31 too; another exe's
  toggle (one word changed): no placeholder, P2 none. `TestOnePad0155` runs with mode 0x1 now (and "another exe" in place of "another
  menu"). With 0155's mode check put back into this tree: 19 FAILs (the new test's and 0155's own flow); 0155's tree doesn't compile it
  (no s_f2PanelWords). The whole suite: `all passed`.
- `run_net_mapping_test.sh`: passes; `tools/rollback/*_test.py`: pass; `check_gameplay_sites.py`: 0 of 688 sites differ on cross_f v288
  and on be400445; `tools/bat_paren_check.py cemu/phase3/*.bat`: 0 ERROR; 0156 applies on 0101 - 0155 (a fresh 29f2f1f tree, the same
  bytes as the tree it was made in).

Not confirmed here (needs the game): that the scene's update draws the CPU panel with the other player's fighter (read: 0x028BBDE0's
five handlers run with the new type; what each draws isn't traced), and that one human can then confirm; that nothing in the select's
start (0x0204FD7C) clears it later than the watch's 5 s (of what it calls, 0x0290B744 and 0x0286827C keep the slots' types, read;
0x02867FD0 / 0x02868B4C not traced through); that the human's first press takes P1 (0x0289EF8C's order, read) in the real select.

Built with MSVC on Actions (0156, the CPU panel): run 48490533129 (commit 344b1b5; every step passed), artifacts 16375985649
(`cemu-smash4-windows-x64`, sha256 `a12c8d8dc6956a97bbc18bafe34d2c70b755d317019064f279e4d87efb569748`, sha1 of the zip
`deae4fe534fc013d52ffef7194fdbef558b8cea8`) and 16376085426 (`cemu-smash4-friend-kit-windows-x64`, sha256
`5a48fdc7a71b7251b66d4d1eb4680449c95663afb7f9ebe66dd883b3a68fdcac`, sha1 of the zip `adfb03613e5cfb0e966f4618d1ec2404ffb8284a`).
Checked: `patches-applied.txt` ends with `0156-smash4-net-cpu-panel.patch` (56 patches), `built-from-commit.txt` says 344b1b5; the
friend kit's F2 bats and guide the same as 344b1b5's; its Cemu.exe the same bytes as the main zip's and carries `0101-0156`. Checked on
a fresh tree (29f2f1f + 0101 - 0156): the store test and the net mapping test pass; the site checks 0 BAD on cross_f v288 and on
be400445; the bats' bracket check 0 ERROR.

### 0157: the Online button enters netplay (the F3 bats); the Smash button stays local

The user, after run 97: "make the Online mode button skip to a different screen so that offline play is intact". With
`CEMU_SMASH4_NET_ENTRY=online` (the F3 bats) the main menu's **Online** button starts the netplay flow: no Nintendo Network prompt, no
login, no Online menu, straight to the 1on1 character select (`CEMU_SMASH4_NET_CSS=1on1`, the default; `internet` / `normal`), then
the stage select, the draw (0152) and the match. The **Smash** button and everything under it stay the game's own and local, with the
F3 bats too. A Cemu runtime hook like the others: the rpx on disk isn't changed. Read in both exes (the same words; `docs/room-design.md`
1.11):
- The main menu is MenuButtonSequenceScene's page 0; its results go through 0x0218AAA0. Online (result 4) -> 0x0218ABD8 `li r5, 0;
  li r4, 9; mr r3, r31; bl 0x029ACFC0`, the key 9 posted to the root; the Smash page's result 3 posts the key 3 the same way
  (0x0218AD78). The root maps 3 -> state 0x23 (0x02C8648C) and 9 -> 0x2A (0x02C8752C); its launcher starts 0x23 as menu mode 1
  (0x02C884FC), MENUSAVE +9 = 0 and MeleeLocalSequenceScene (0x02C8856C), and 0x2A as WifiViewTopScene. Nothing else is read on the
  way, so posting 3 for the Online button runs the Smash sequence exactly as the Smash button does (MODE +0x68 = 1, Smash's).
- **The hooks.** 0x0218ABDC (`li r4, 9`): r4 = 3 and the "from Online" flag set. 0x02176FC0 (`addi r31, r31, 0xc8c` in 0x02176FAC, the
  select's name, called only by MeleeLocal: state 1's entry, state 9's preload, 0x0217783C): on the Online path CharacterSelect1on1Scene
  (0x10020F54; Internet 0x10020F34, Normal 0x10020C8C). 0x02C87D30 (`li r9, 3`, the root after the Smash sequence ends: the Smash page):
  on the Online path 2, the main menu (as the Online menu's own back, 0x02C87E98); the flag cleared. 0x02189EEC (`mflr r0`,
  MenuButtonSequenceScene's init): the flag and F2's state cleared whenever the menu comes back (the title too). Optional, logging only:
  0x02047C54 (the select's btn_03 builder).
- **Only the Online path's battles are netplay matches**: 0153's mark is set only there. On the Smash button's path every F2 hook runs
  its displaced word only: no CPU placeholder, no lobby, no merge, no hello, no session (`[net] 0157: the Smash button's match set-up
  (0x02176C04): a local match ...`); 0153's note for it names the Online button.
- **The top bar.** btn_02's refresh 0x028AD950 reads D +0x458 itself (mode_2 when set, else mode_<argument>; the 1on1 scene passes
  1), so it follows the host's rules toggle with no change: logged at the select's start with the scene's +0x154 / +0x158 and D +0x6BC
  (`[net] 0157: the select's start (the Online path at 0x..., from 0x02034B70: CharacterSelect1on1Scene): local panels +0x154 ..,
  places +0x158 ..; the top bar mode_1 (D +0x458 0 ...); D +0x6BC 0: the start needs 2 entrants (0x0290CDFC); the placeholder in P2`).
- **The placeholder (0156's CPU panel) defaults on with ENTRY=online.** The select's start (0x0290CDFC) needs two entrants unless D
  (MENUSAVE 0x1048BDCC) +0x6BC is set; MeleeLocal's start runs the D init (0x02176908 -> 0x02867ACC stores 0 there) and the 1on1 scene
  never writes it, so with one human per PC the second place must be filled. `CEMU_SMASH4_NET_OTHER_PANEL` stays overridable (`off`).
- The logs: the Online press, the select's name, the select's start (above), the confirm (`[net] 0157: the CharacterSelect1on1Scene
  confirmed (the set-up 0x02176C04, from 0x02176D90): this side's stage select next`), the stage select (`[net] 0157: the stage select
  done on the Online path ...`), the back (`[net] 0157: back out of the ...: the main menu (the root's menu state 2, not the Smash
  page's 3)`).
- **Another exe, or no 0153 mark:** 40 code words and the three names checked at the install; a mismatch means no redirect (`[net] 0157:
  CEMU_SMASH4_NET_ENTRY=online: NO REDIRECT (...)`, shown: "the Online button can't be used for netplay with this game"), and F2 on the
  Smash button as before. The hello carries `entry=` (a side with the F2 bats against one with the F3 bats is refused, named) and
  `patches=0101-0157`.

`check_gameplay_sites.py`: 38 sites added for 0157 (the data words, the names and the root's table, are checked at the install only).

### 0158: Sudden Death played over netplay (a new session at the game's own Sudden Death transition)

The user (run 97): "Sudden Death doesn't allow players to move because netplay ends with the timer", and "the fix must cover every
path into Sudden Death: Time ties and timed Stock ties ... Key it on the game's own Sudden Death transition, not on the rule type".
Read in both exes (the same words; `docs/room-design.md` 1.12):
- The netplay session ends at the first frame whose end finds the FighterManager's game-set byte (`[0x102F7024] +0xA8`) set. A tie at
  time-up sets it too (0x02E4FC4C, from the battle object's game set 0x02FF86BC): the session ended at the timer, then the game went into
  Sudden Death **in the same battle** (no battle seed: 0x02D87E00 / 0x02FF69A8 not reached), so no new session, and the pads read as
  Cemu has them: the other player's stand-in (virtual) reads nothing, and the guest's own player sits on that pad index after the merge.
- **The transition.** The battle's sequence runs its states from (enter, update, exit) tables (0x1014B344 .., 0x1014B964 ..). State 3's
  enter **0x02FB8C30** (referenced only by the data words 0x1014B38C / 0x1014B9AC) calls 0x02FB8604: SETTINGS copied to the sequence
  +0x13C, **SETTINGS +0x14 |= 0x00100000** (the Sudden Death bit), each fighter re-made at 300 % (0x02FB8884 `li r22, 0x12c`). Every
  way into Sudden Death (a Time tie, a timed Stock tie, a simultaneous last KO if the game sends it there) goes through it: the hook
  keys on it, not on the rules.
- **The game-set byte isn't cleared on the way**: its only clear (0x02E4FC8C) isn't reached from state 3's enter / update / exit. In
  Sudden Death's session a set byte counts only after it has been seen clear (logged when it clears; a WARNING at the session's frame
  600 if it never does).
- **0158.** At the enter (live), after a netplay match's session ended at its end: at the frame's end the det session ends and the next
  is armed; it starts at the next logic step and its first boundary starts a new GekkoNet session (the hello, the barrier: both PCs are
  at the same enter after the same match), the pads virtual again, the exchanged controls (0150) armed again. **No free countdown**
  (0145's records before the control frame are the filler: nobody could move for 3.7 s); the rollback window from
  `CEMU_SMASH4_NET_SD_FROM` (0 - 600, 60; lockstep before it). Its end, Sudden Death's own game set, closes it as any match: 0147's
  results armed again. The recording goes to `<recording>_sudden_death.<ext>`. A battle that wasn't a netplay match, a re-run inside a
  correction, a replay, or `CEMU_SMASH4_NET_SUDDEN_DEATH=off`: as before (logged). 17 code words checked at the install (another exe:
  `[net] 0158: NO Sudden Death session (...)`). The hello's `patches=0101-0158`.
- The logs: `[net] 0158: Sudden Death (the battle sequence's state 3, 0x02FB8C30) gets a netplay session of its own ...` at boot; at the
  tie `[net] 0158: Sudden Death (0x02FB8C30, the sequence 0x..., session N frame F; ...): the match's netplay session ended at its end;
  a new one for Sudden Death from the next frame ...`, `[det] 0158: armed for Sudden Death ...`, `[net] 0158: Sudden Death's session:
  no free countdown ..., rollbacks from its frame 60 ...`, `[det] 0158: Sudden Death's session frame F: the game-set byte
  (FighterManager +0xA8) clear: its next set ends Sudden Death`.

`check_gameplay_sites.py`: 12 sites added for 0158 (738 in all; 0 differ on cross_f v288 and on be400445).

Checked here (0157, 0158):
- `rollback_store_test.cpp`, `TestOnline0157`: the settings (ENTRY, CSS, OTHER_PANEL's default with ENTRY=online and `off`); ENTRY=smash:
  nothing placed; ENTRY=online: the 4 hooks; **the Smash button's path untouched** (no placeholder, no lobby, no mark, no memory write,
  its back the Smash page 3, its select's name the game's); **the Online path** (the key 3 for 9, the flag, the 1on1 name and the
  internet / normal ones, the placeholder, 0153's mark set, the battle a netplay match); **the swap only on the Online path**; **back
  returns to the main menu** (r9 2, the flag and the mark cleared, then the Smash button local again); the title / the menu's init
  clearing it; the fallbacks (a word, a name, no 0153 mark: no redirect, logged and shown, F2 on the Smash button as before); the
  hellos' `entry` compared.
- `TestSuddenDeath0158`: the settings; the install (another exe's word, off, a stress run: no hook); the enter in a local battle, with
  off, in a replay, in a re-run: no session; with the det session idle: armed at once; the session start's overrides (no free countdown,
  RB_FROM from SD_FROM, the controls armed again) and their restore at the next seed; the game-set byte left set from the timed match
  isn't Sudden Death's end, cleared then set is; **two Cemus (two processes over loopback), a Time tie (D +0x458 0) and a timed Stock
  tie (1)**: the match's session ends at the game set, the enter, a new session with rollbacks to its own game set, the same frames on
  both sides, no desync, the results armed again (twice).
- Without the patches the new tests don't compile (their symbols are 0157's / 0158's). The whole suite: `all passed` (the two Sudden
  Death runs: 58 frames the same on both sides each, "ended at battle frame 90 with no desync").
- `run_net_mapping_test.sh`, `tools/rollback/*_test.py`, `tools/bat_paren_check.py cemu`: pass; 0157 and 0158 apply on 0101 - 0156 (a
  fresh 29f2f1f tree, the same bytes as the tree tested).

Not confirmed here (needs the game): that CharacterSelect1on1Scene runs in MeleeLocal's sequence like the Normal one (its confirm and
back codes, the "Left: N" countdown and what it does at 0, a popup watchdog; `docs/room-design.md` 1.10's probe list) and hands over to
the stage select; that the match then has the rules last set in the Smash menu's Normal select (the 1on1 select has no rules button;
MeleeLocal builds the rules from what the menu holds, `docs/room-design.md` 1.10); that the Sudden Death session's hello / barrier meet in time on both PCs and its first 60 lockstep frames play
smoothly; whether the game-set byte clears in Sudden Death (the WARNING says if not); whether a simultaneous last KO goes to Sudden
Death (any route goes through the hooked enter).

Built with MSVC on Actions (0157 + 0158, the Online button and Sudden Death): run 48498019855 (started by the push of commit
7911a8a; every step passed), artifacts 16378932349 (`cemu-smash4-windows-x64`, sha256
`8af0a40efe4b4769c61a885424057d1874c801389e26188d6deee31ddcf170e4`, sha1 of the zip `4483ebdfa9fda15be75b484ce89c8e362d511269`) and
16379242161 (`cemu-smash4-friend-kit-windows-x64`, sha256 `14bd303f3b4d1ac4ef90332e2a60bafd7624d210a852c749947ca72a770aad01`, sha1 of
the zip `80a56e86bfbefdc5d996e79e0e00665e52bb4086`). Checked: `patches-applied.txt` ends with `0158-smash4-net-sudden-death.patch` (58
patches), `built-from-commit.txt` says 7911a8a; the friend kit's F2 and F3 bats the same as the repo's; its Cemu.exe (sha1
`4c89a21befb3109e94e2b94d74a99ee1bab66866`) the same bytes as the main zip's and carries `CEMU_SMASH4_NET_ENTRY`,
`CEMU_SMASH4_NET_SUDDEN_DEATH`, `CEMU_SMASH4_NET_SD_FROM` and `CharacterSelect1on1Scene`. Checked on a fresh tree (29f2f1f + 0101 -
0158): the store test (incl. TestOnline0157, TestSuddenDeath0158) and the net mapping test pass; the site checks 0 of 738 differ on cross_f
v288 and on be400445; the bats' bracket check 0 ERROR. 0157 / 0158's addresses read by hand in both exes (0x0218ABDC `li r4,9`,
0x0218AD7C `li r4,3`, 0x02176FC0, 0x02C87D30 `li r9,3`, 0x0290CDFC, 0x02867ACC, 0x02FB8C30 with its only references 0x1014B38C /
0x1014B9AC and its call to 0x02FB8604 at 0x02FB8C44, 0x02E4FC4C / 0x02E4FC8C, 0x02FF86BC, 0x02177B44 -> 0x02867DCC).


### 0159: the match's rules all the host's (run 98's item desyncs), the RNG draws named, the Online select's countdown off

Run 98's four desyncs (two PCs, every one at the first "rng" difference: three at session frame 849, one at 931; only RNG instance 0
differed; the host had one extra draw) were explained by the swap-hosts run r98e and the clean run r98f (`docs/rollback-phase3.md`
"Run 98's result"). Read in both exes (the same words):
- **The cause.** SETTINGS (0x10470D30, 0x23C bytes) **+0x6C is the item frequency**. The set-up's builder 0x03013858 copies it from
  **each console's own save**: 0x030138B0 `bl 0x02FFB53C` (`addi r3, r3, 0xe4`: r18 = the save's item block, the save object
  0x0300174C(0x104D162C)); past the gate 0x03013A8C (`bl 0x029EDF64`, 0 on the Smash set-up), 0x03013A98 `lbz r12, 0(r18)` and
  0x03013AA0 `stb r12, 0x18(r28)` (r28 = SETTINGS +0x54). 0148 copied only the switches (+0x70 - +0x9F), so +0x6C stayed each PC's:
  2 on the user's (Medium), 0 on the tester's (None). An item spawner tests it: 0x02CC4854 `lbz r0, 0x6c(r3)` (SETTINGS from
  0x02FFFF4C), 0x02CC485C `beq`, then 0x02CC486C `bl 0x02AB9A60`, an RNG instance 0 draw (its last store 0x02AB9AA0). Instance 0's
  sequence is the same in every match (the fixed battle seed), so the extra roll came at the same frame. Other readers of +0x6C:
  0x023FB0B8, 0x024136AC, 0x0248D6F4, 0x025369F8, 0x025927A4, 0x025CDBA4, 0x027F1FC0, 0x02CBD184, 0x02CC6EF8, 0x02CC96E8, 0x03054B08.
  The Online path (0157) runs the Smash button's set-up, so its +0x6C is the PC's Smash rules' too; the 1on1 select shows no item
  setting. Confirmed by the user: Item frequency None on their PC -> r98f, 7075 frames, no desync.
- **0159, the rules.** The guest takes **every SETTINGS byte from the host's but the seed** (+0xA8 - +0xAB, per side;
  `Smash4Net::SettingsTakeHost`): the rules (+0x00 - +0xB3) and the rest (+0xB4 - +0x23B) the same on both PCs. Logged:
  `[net] 0148: SETTINGS (0x10470d30): ...; 0159: N other bytes made the host's (the seed +0xA8 kept): +0x6c 02 -> 00 (the item
  frequency), ...; the rules hash now X (the host's X)`. **Items**: `CEMU_SMASH4_NET_ITEMS=auto` (the default: **off on the Online
  button's path**, as its select shows; the host's Smash rules' on the Smash button's path, whose rules screen sets them) / `host`
  (the host's Smash rules' items on both PCs, shown on screen at the set-up: "items are ON in this match") / `off`. (0163: `auto` is
  the host's rules on the Online path too, now that its select has the Rules button; the set-up shows the match's rules instead.) The host sets +0x6C
  before it sends the set-up (`[net] 0159: the items off for the netplay match (...): SETTINGS +0x6C 2 -> 0` or `the item frequency
  ... N`). **The check**: the descriptor (the first frame's barrier) carries `rules=<hash of +0x00 - +0xB3, the seed as 0>,items=N`
  and `~rules.rest=`: a difference refuses the match, named ("the match's rules differ between the two games (the items are on
  (frequency 2) here, off (0) there) ..."); `CEMU_SMASH4_NET_RULES_CHECK=info` shows it only.
- **0159, the RNG draws named.** The 247 code sites that store an RNG instance's last word (+0xC; the four instances at 0x105759C0, 16
  bytes each) are HLE hooks that run the store and note (site, caller, instance) on the logic thread in a session: an `RN session frame
  site:caller:instance ... ?N` line after each frame's G line in the checksum log (`?N`: instance N changed with no noted draw), the
  last 32 frames' in the probe log at a desync (`[net] 0159: the RNG draws of the last frames before the desync ...`), a draw on another
  thread logged (`[det] 0159: RNG instance N drawn on another thread ...`, the first 8). `compare_checksums.py` prints the two sides' RN
  lines before the first difference (one-sided draws starred). `CEMU_SMASH4_RNG_LOG=off`: no hooks.
- **0159, the Online select's countdown.** The 1on1 select's enter (0x02034B30) and the Internet one's (0x02040BFC) start a pick
  countdown: `li r4, 0xa8c; bl 0x02054410` (2700 frames, 45 s, "Left: N"): +0x218 1 (running), +0x210 / +0x214 the frames as floats,
  its widget shown. The update (0x02053314) counts it down; **at 0** (0x02051CD0: +0x218 set and +0x214 == 0.0) the game makes the
  remaining picks for the players (0x02051738 / 0x02051B00, by the entrants at 0x102F72C4 +8) and stops. On the Online path the call
  is left out (+0x218 / +0x219 0: never running, never ended, its widget stays hidden as the scene's build left it): no "Left" time
  and nobody picked for (`CEMU_SMASH4_NET_CSS_COUNTDOWN=on`: the game's). `[net] 0159: the select's countdown (2700 frames,
  0x02034b48: CharacterSelect1on1Scene) not started on the Online path ...`.
- **Dropped: the calendar.** Smashville's load (0x025CC3C4, from the stage init 0x025CC6DC) reads the local date and time (0x033F2694:
  OSGetTime at 0x033F26A8, OSTicksToCalendarTime) and keeps the hour, minute and a day period in its state (+0x18DC - +0x18E1): two
  PCs in different time zones load it differently. No desync was seen from it (run 98's were all the items) and nothing shows it
  reaches gameplay, so 0159 leaves it alone; run 99 plays Smashville across time zones to find out.
- The hello's `patches=0101-0160` (with 0160).

`check_gameplay_sites.py`: the 0159 sites (+0x6C's builder path and the spawner's test, the 247 RNG stores, the countdown's 7):
1004 in all, 0 differ on cross_f v288 and on be400445.

### 0160: the character select's pads watched after each entry (run 98's last match: the host's controller dead after the results)

Run 98's last match (r98g: "ended at battle frame 11611 with no desync" on both sides): after the results the host's player went on
to the character select, and there **the host's controller did nothing**; the guest's worked. Read from both logs and the code: outside
the battle session nothing in the probe touches this side's pad reads. The det session (on until 3600 frames without a battle) sends
them to `Rb_PadLive` once the netplay game is over (recorded only: the game's records feed none in a game kind); 0147's results fallback
only reads the other side's pad (kpad1 here) as unplugged and wasn't on (no line); the virtual Controller 2 is on kpad1 and holds no
device; the remap is identity on the host. Both sides' 0152 put-backs and 0155 / 0156 lines are alike (the host's 22 bytes, the
guest's 35); the one sign is the host's own record going to fighter 255 a second after the entry (`0155: this side's player is
choosing: P1 fighter 255`), with no input from the tester. The cause isn't in the logs, so 0160 adds what would show it (read only):
- **The select's pads**, for about 15 s after every entry of the netplay path's select, a line every 2 s when something changed:
  `[net] 0160: the character select (entry N of this run), T GamePad ticks in: pads read kpad0 R reads (last return r, changed c, no
  controller n), kpad1 ...; the KPAD connect table (+1, ch 0 - 3) 1 1 0 0; P1 type 2 fighter 66 pad 2 +50 ..., entry pad 2 byte 1 0x21
  (the 12 bytes), PLAYERINFO +9 2 +0x54 ...; ...; det session on, netplay over yes, 0147's unplug off`. "changed" counts Cemu's reads
  that differ from the read before: a controller the game reads and that moves. `CEMU_SMASH4_NET_CSS_WATCH=off`: none.
- **0152's put-back named byte by byte**: `[net] 0160: the bytes put back: P1+1b 02->02 pad P1+1 78->21 ...; the game's since: ...`.
- What to capture in run 99: both probe logs from the second select entry on, with the tester moving the stick and pressing A for 10 s
  there; if "kpad0 ... changed 0" the input doesn't reach the game (Cemu's side: the window's focus, the controller's API); if it
  changes and P1's record or pad entry differs from the first entry's line, the put-back or the results left the select a slot it
  doesn't drive.

Checked here (0159, 0160):
- `rollback_store_test.cpp`, `TestF2_0148`: the guest's +0x6C (2), +0x14 and +0x1F0 made the host's, its seed byte kept, the log's
  list, the rules value equal after. `TestRules0159`: the helpers (every byte but the seed, the rules value, its words), `Compare`'s
  `rules` (the same, different: refused and named, info), the items' settings (auto off on the Online path only, host, off), the
  countdown's setting; the RNG hooks (247 placed, the draws noted with their callers, a pointer that isn't an instance, `?N`, another
  thread, the RN line and the desync's lines, `RNG_LOG=off`). `TestOnline0157`: the countdown's two hooks placed, the Online path's
  call left out (+0x218 / +0x219 0, the floats), the game's with `on` and on the Smash button's path. `TestCssWatch0160`: host and
  guest, the select entered again after a match with the det session on and the netplay game over: this side's kpad0 reads reach the
  game as Cemu made them (6 moving reads, each the same bytes), the stand-in's kpad1 as Cemu has it, the watch's line, its end, `off`.
- `compare_checksums_test.py` (the hunt H lines, the RN report), the other `tools/rollback/*_test.py`, `run_net_mapping_test.sh`,
  `tools/bat_paren_check.py cemu/phase3/*.bat` (0 ERROR); a fresh 29f2f1f tree with 0101 - 0160 applied: the same tests pass.

Not confirmed here (needs the game): that the guest's rules then match on screen and in play with the host's Smash rules' item
frequency on (`CEMU_SMASH4_NET_ITEMS=host`) and none with the default; that the 1on1 select without its countdown hands over to the
stage select as before; the cause of r98g's dead controller (0160's lines).

Built with MSVC on Actions (0159 + 0160, the host's rules, RNG draws named, no select countdown, the select's pads watched): run
48514765944 (started by the push of commit 60abe9d; every step passed), artifacts 16391531130 (`cemu-smash4-windows-x64`, sha256
`de21791cf737230d970da5c9ed34fa63c8b17087154328a0bf215385dd04e1e8`, sha1 of the zip `c80d4de139da17b8a4992098b3f8487d1b01b712`) and
16391351210 (`cemu-smash4-friend-kit-windows-x64`, sha256 `8bbae3a2e7d83dfc06c53dd450124bdfb1f8483f9d766234c5a4c5beaccc4261`, sha1 of
the zip `f5a1ccb47d79bf4e211080c6cee9fea1052f997c`). Checked: `patches-applied.txt` ends with `0160-smash4-net-css-pad-watch.patch` (60
patches), `built-from-commit.txt` says 60abe9d; the friend kit's F2 and F3 bats the same as the repo's, its guide the repo's (CRLF); its
Cemu.exe (sha1 `fa71400ac065a6f7ff269dc4f3191477092a380d`) the same bytes as the main zip's and carries `CEMU_SMASH4_NET_ITEMS`,
`CEMU_SMASH4_NET_RULES_CHECK`, `CEMU_SMASH4_RNG_LOG`, `CEMU_SMASH4_NET_CSS_COUNTDOWN` and `CEMU_SMASH4_NET_CSS_WATCH`. Checked on a
fresh tree (29f2f1f + 0101 - 0160): the store test and the net mapping test pass; the site checks 0 of 1004 differ on cross_f v288 and
on be400445; the Python tests ok; the bats' bracket check 0 ERROR. 0159's addresses read by hand in both exes (0x030138B0 `bl
0x02FFB53C`, 0x03013A98 `lbz r12,0(r18)`, 0x03013AA0 `stb r12,0x18(r28)`, 0x02CC4854 `lbz r0,0x6c(r3)`, 0x02CC485C, 0x02CC486C `bl
0x02AB9A60`, 0x02034B48 / 0x02040C14 `bl 0x02054410`, 0x02051CD0, 0x025CC3C4, 0x033F2694).

### 0161: the select's PLAYERINFO and input manager put back after the results (run 99: the guest's controller dead), one calendar time for the match's load (run 99's Smashville refused)

Run 99 (r99a: "ended at battle frame 7487 with no desync", the items off and the rules equal; r99b: Smashville, refused at battle
frame 1, `g.rng: here e6013f1c5aa6858a, there e25991248bdb3dcd`).

**The dead controller after the results was the guest's** (the tester's), in r98g too. 0160's watch on the guest's second entry: `P1
type 2 fighter 23 ... entry pad 2 byte 1 0x22 ..., PLAYERINFO +9 3 +0x54 00000000; P2 type 0 fighter 63 ... PLAYERINFO +9 2 +0x54
80010000`; on the host (works): `P1 ... entry pad 2 ..., PLAYERINFO +9 2 +0x54 80000000`. 0152 puts D, the rules and the pad entries
back as the select had them, but PLAYERINFO stays the match's: on the guest the host's player was P1 on the stand-in's pad 3, so its
own player, P1 again in its select on pad entry 2, has PLAYERINFO +9 3. Read in both exes (the same words):
- the input manager ([0x102F7038]) keeps a slot -> pad table at +0x2F4 + slot x 4 (written only by 0x030B96A8: `stw r30,0x2f4(r11)`
  at 0x030B96DC; 0x030B929C resets it to -1). It is built from PLAYERINFO +2 / +9: the battle's start 0x0290FBC0 (0x0290FE90 `lbz
  r0,2(r10)`, 0x0290FEA0 `lbz r5,9(r12)`, 0x0290FEB0 `bl 0x030B96A8`), 0x0222E4E0 (0x0222E5B8 / 0x0222E5C4), and 0x030195F8 (0x03019648
  / 0x0301964C `lbz r30,9(r31)`, 0x030196EC `bl 0x030B976C`: the slot's pad and its controls installed);
- the manager's update 0x030B9428 (from 0x030B97C0) reads PLAYERINFO +0x54 bit 31 and +2 with the table (0x030B94D0 `lwz r8,0x54(r30)`,
  0x030B94D4, 0x030B94DC, 0x030B94F0 `lwz r5,0x2f4(r12)`) and builds it again from PLAYERINFO (0x030B956C `bl 0x0301972C` ->
  0x030195F8), so 0147's results bit (+0x54 bit 31) is read outside the results screen too;
- a slot's pad and controller are read from the table by 0x030BA1F8 (0x030BA200 `lwz r3,0x2f4(r12)`; 23 callers) and 0x030B9A28
  (0x030B9A30). The select's own panel code reads D and the pad entries, never PLAYERINFO (docs/room-design.md 1.2); which of these
  table readers its cursor goes through isn't pinned to an instruction (inferred: slot P1's input came from pad 3 on the guest).

So 0161 puts both back with 0152's snapshot (taken before the merge / the copy writes anything, the select's own state):
- **PLAYERINFO [0, 0x60) of the 8 slots** (+2 kind, +3 number, +9 / +0x50 pad, +0xC colour, +0x26 controls, +0x2E name, +0x54 bits,
  the rest of the first 0x60 bytes) and **the input manager's per-slot state** (its controls copies +0xC + slot x 0x3C, their words
  +0x2D4 + slot x 4, the table +0x2F4 + slot x 4) are put back at the select's entry (0x0217750C) with 0152's, whatever the match or the
  game wrote since (the next confirm builds PLAYERINFO again): `[net] 0161: PLAYERINFO put back (the character select entered
  (0x0217750C)) as the character select had it before the match was merged / copied: N bytes: P1 (4 bytes): kind 0 pad 3 (+0x50 3)
  number 0 colour 0 controls 0x78 name 0 +0x54 00000000 -> kind 0 pad 2 (+0x50 2) ... +0x54 80000000; ...; the input manager
  (0x........): N bytes put back; its slot -> pad table (+0x2F4) P1 3 -> 2, P2 2 -> -1; the controls copies (+0xC, +0x2D4) of P1, P2`.
  The manager moved since the snapshot: left alone and said so.
- **0160's watch** counts the buttons and sticks only: KPAD +0x00 - +0x0B and the extension's +0x60 - +0x7B (a Pro Controller's
  buttons and sticks: 0160 hashed +0x00 - +0x5F, so "changed" stayed 0 where input worked), VPAD +0x00 - +0x1B; `a button held N`
  added; the line ends with `the input manager's slot pads (+0x2F4, P1 - P8) 2 -1 ...`.

**Smashville across time zones.** r99b's host's clock was an hour ahead of the guest's. The G lines differed in `rng` only from session
frame 0, the RN lines at frame 1 in Smashville's code (host `02ab9aa0:025d0c58:0` x7; guest x6 + `02ab9aa0:025d1e10:0`). Smashville's
load reads the calendar before the session's first frame: 0x033F2694 calls OSGetTime (0x033F26A8, so its return 0x033F26AC) and
OSTicksToCalendarTime (0x033F26B0) and packs the hour / minute / weekday; the stage's init 0x025CC6DC calls 0x025CC3C4 (0x025CC750),
whose 0x025CC5F8 reads it (unless 0x025CC34C, a mode test, picks a random time): the hour gives the time of day (4-7 morning, 8-15 day,
16-18 evening, 19-22 night, else late night; Saturday 19:30 - 22 K.K. Slider), and 0x025CF770 reads it again (0x025CF794). The virtual
clock only covers the session's logic thread, so each PC used its own local time: another time of day, other draws. The 37 callers
of 0x033F2694 (both exes): 0x025CC5F8 and 0x025CF794 (Smashville, its constructor's vtable reaches 0x025CF770), 0x023E5F38 (in
0x023E5F14, the same hour / minute pattern, reached from the stage kind 0x54's constructor), 0x033F295C (0x033F2938, a common date read
reached from many stages' constructors and the clock seed's 0x033740E8; the clock seed is forced already), the rest menus (save dates,
the clock shown). The other date source 0x033F26D4 (71 callers) reads 0x0338B284's object, not OSGetTime (not covered: its callers are
menu and online code, 0x021753D8 - 0x023064A0, 0x02859A24, 0x029F8904 - 0x02A4079C; none in 0x02310000 - 0x02850000, where the stage readers above are).
- **Every calendar read (LR 0x033F26AC) on any thread from the netplay match's set-up (0x02176C04's mark) to its session's end gives
  one time on both PCs.** `CEMU_SMASH4_NET_CALENDAR=host` (the default): the host's own local time (Cemu's OSGetTime: the PC's local
  clock), read when the host sends its set-up and sent with SETTINGS in 'T' (9 more bytes: the mode and the time), so Smashville shows
  the host's time of day on both PCs; `fixed`: 2026-01-01 00:10 (a Thursday, late night) on both; `real`: each PC's own (as before).
  The host's setting decides. The guest's battle can't load before its 'T' (the copy waits for it); a read before it gets the fixed
  time. Logged: `[net] 0161: the calendar for this match (CEMU_SMASH4_NET_CALENDAR=host): the host's local time 2026-12-10 08:59
  Thursday: Smashville's time of day on both PCs; sent to the guest with the set-up`, on the guest `[net] 0161: the calendar for this
  match: the host's (...): the host's local time ... (this PC's own ...)`, and each read `[net] 0161: the calendar read by 0x025cc5f8
  (Smashville's time of day, its load) (the battle's load): ... given (the host's); this PC's own ...` (16 at most).
- **The battle's load's RNG draws**: from the battle's arming (its seed) to the session's first frame, every thread's, written as one
  `RP <session> <count> site:caller:instance ...` line before frame 0's RN line, and `[det] 0161: N RNG draws in the battle's load
  (...): 0x... xN, ...`. `tools/rollback/compare_checksums.py` names the first that differs when `rng` differs.
- A replay (`CEMU_SMASH4_NET=replay`) has no 'T': its calendar is the fixed time (a recording of a Smashville match made with `host`
  may differ from frame 0).
- The hello's `patches=0101-0161`.

Checked here (0161):
- `rollback_store_test.cpp`, `TestPlayerInfo0161`: the guest's layout from run 99 (its select: P1 its own on pad 2, controls 0x22,
  +0x54 bit 31; the match: P1 the host's on pad 3, P2 the guest's on pad 2, the controls copies rewritten): after the select's entry
  the pad entries, PLAYERINFO and the manager's table and copies are the select's again, the PLAYERINFO slot of this side's pad (2) is
  P1, the log's lines; once only; the manager moved (left alone, said); nothing changed. `TestCalendar0161`: the host's wall 08:59, the
  guest's 07:59 on 2026-12-10 (Smashville: day against morning): with `host` both read 08:59 (the same hour, minute, weekday and time of
  day), with `fixed` both 00:10, with `real` each its own; before the host's 'T' the fixed time; in the session too; another OSGetTime
  caller its own; after the session's end each its own; a 'T' without the time; not a netplay game; the setting; the date text
  (2000-02-29, the weekdays). `TestRnPre0161`: draws before the arming not noted, the load's on any thread, the RP line before frame 0's
  RN line, once. `TestCssWatch0160`: the new counts.
- `compare_checksums_test.py` (`test_load_draws_named`), the other `tools/rollback/*_test.py`, `run_net_mapping_test.sh`,
  `check_gameplay_sites.py` (27 more sites: 0 of 1031 differ on cross_f v288 and on be400445); a fresh 29f2f1f tree with 0101 - 0161
  applied: the same tests pass.

Not confirmed here (needs the game): that the guest's controller drives its select after the results with PLAYERINFO and the table put
back (0161's line and 0160's watch: `kpad0 ... changed` above 0, `a button held`, the table `2 -1 ...`), and which table reader the
select's cursor uses; that Smashville starts on both PCs with the host's time of day (the calendar lines on both sides, the RP lines
equal, no refusal at frame 1).

Built with MSVC on Actions (0161, the select's PLAYERINFO and input manager put back, one calendar time for the match's load): run
48525072236 (started by the push of commit 3186331; every step passed), artifacts 16398070557 (`cemu-smash4-windows-x64`, sha256
`8d47b7164dd921e6180e60e704bcea3676e9f26ef9bf19be9f22d5348e203406`, sha1 of the zip `8ff1549269cef24053165f9a4d25dd02f37a9e5e`) and
16398220289 (`cemu-smash4-friend-kit-windows-x64`, sha256 `57df0a18ee7e0cff631059b0facc09cd3c7c359b3ccdc2f30559cf01cc5824bc`, sha1 of
the zip `760b1243d9a2e06f64177b21fa7f6d8a7b4855dd`). Checked: `patches-applied.txt` ends with
`0161-smash4-net-select-playerinfo-calendar.patch` (61 patches), `built-from-commit.txt` says 3186331; the friend kit's F2 and F3 bats
the same as the repo's, its guide the repo's (CRLF); its Cemu.exe (sha1 `4c87a46f87df0b8622832824ebe56db0822b4f79`) the same bytes as the
main zip's and carries `CEMU_SMASH4_NET_CALENDAR`, the `0161: PLAYERINFO put back` line and the hello's `0101-0161`. Checked on a fresh
tree (29f2f1f + 0101 - 0161): the store test and the net mapping test pass; the site checks 0 of 1031 differ on cross_f v288 and on
be400445; the Python tests ok; the bats' bracket check 0 ERROR. 0161's addresses read by hand in both exes (0x030B96DC `stw
r30,0x2f4(r11)`, 0x0290FE90 / 0x0290FEA0 / 0x0290FEB0 `bl 0x30b96a8`, 0x0222E5C4, 0x03019648 / 0x0301964C / 0x030196EC `bl 0x30b976c`,
0x030B94D0 `lwz r8,0x54(r30)`, 0x030B94F0, 0x030B956C, 0x030BA200, 0x030B9A30, 0x0217750C, 0x025CC750 `bl 0x25cc3c4`, 0x025CC5F8 /
0x023E5F38 / 0x033F295C `bl 0x33f2694`, 0x033F26A8 `bl` OSGetTime's stub with its return 0x033F26AC).

### 0162: the iroh connection (an invite code instead of Radmin VPN and an IP address; the F4 bats)

`CEMU_SMASH4_NET_TRANSPORT=iroh` connects the two players with an **invite code**: no VPN, no IP address typed or shown, no port to
open. Underneath is iroh (QUIC datagrams, a direct path between the two PCs when their routers allow it, else through a relay; the
spike in `tools/iroh_spike` and `docs/iroh-spike.md`). `udp` (the default) is 0101 - 0161's link, unchanged: the F1 - F3 bats work as before.

- **The library.** `tools/iroh_spike` (iroh `=1.6.0`, its `Cargo.lock`, the C API `include/smash4_iroh.h`) is the one source: the
  workflow builds it as a staticlib for `x86_64-pc-windows-msvc` with the static C runtime (`RUSTFLAGS=-C target-feature=+crt-static`:
  Cemu is `/MT`, `MSVC_RUNTIME_LIBRARY MultiThreaded`, vcpkg's `x64-windows-static`; the spike's own test program is `/MD`), checks
  that rustc's `native-static-libs` are all in the list CMake links, and hands it to CMake: `-DSMASH4_IROH_LIB=<smash4_iroh.lib>
  -DSMASH4_IROH_INCLUDE=<tools/iroh_spike/include>` (the root `CMakeLists.txt`); `src/Cafe/CMakeLists.txt` defines `SMASH4_IROH` for
  CemuCafe and links the library with `bcrypt advapi32 kernel32 ntdll userenv ws2_32 dbghelp synchronization legacy_stdio_definitions`
  (Linux: `dl pthread rt m util`). Without them Cemu builds as before and `iroh` fails in words ("this Cemu was built without iroh").
  Cargo's registry and the crate's `target/` are cached (key: `Cargo.lock`). The Rust crates' licences:
  `THIRD_PARTY_NOTICES_IROH.txt` in both zips, written at each build by `tools/iroh_spike/third_party_notices.py` from `cargo metadata`.
- **The room** (`Smash4Net::IrohRoom`): one iroh connection for the whole Cemu run, made at the first install (a game restart keeps it:
  nobody pastes a new code). The host opens it (`s4i_host`) and gets the code; the guest joins with it (`CEMU_SMASH4_NET_CODE`, or
  pasted into the room window; checked offline with `s4i_check_code`). A thread reads `s4i_status` every 100 ms: the state (opening /
  waiting / connecting / connected / lost / failed), the path (direct / relay), the RTT and the datagram size go to the log as they
  change, with a summary every 60 s (RTT min / avg / max, datagrams, path changes): `[net] 0162: the room is open after N ms (the code
  names n0's public relays): waiting for the other player (the invite code is in the room window and the clipboard; it isn't logged)`,
  `[net] 0162: connected to the other player N ms after the room opened, on a direct path; RTT x ms; datagrams up to N bytes on this
  path (this build sends at most 1162)`, `[net] 0162: the connection ended: ...`. **Never an IP address and never the code** in the
  log, the checksum log or on screen (the code only in the host's own room window and clipboard). A lost connection: the window comes
  back; the host's "New room (new code)" opens a new one, the guest pastes again.
- **The channels** (`Smash4Net::Mux`): every datagram on the connection starts with a 1-byte tag: **1** the battle's link (GekkoNet's
  datagrams and the link's own control messages: hello, match, pings, the side channel, the hold, the parts), **2** the match link
  (0148 - 0161's messages: the hello, P / L / T / N / M / S / G, with its own resend-until-acked every 100 ms, unchanged; 0161's 'T'
  with the calendar is 581 bytes, one datagram). A message over 1161 bytes goes in fragments (`[0x80 | channel][id lo][id hi][index][count]`,
  at most 1157 bytes each; the match link's 'M' set-up, 1207 bytes, is two): **no datagram over 1162 bytes** (`WIRE_MAX`, the least
  iroh promises on a fresh path), counted (`the largest datagram X bytes (at most 1162)`). A message with a lost fragment is lost whole
  (partials dropped after 2 s), and each link resends as it does over UDP. A channel nobody holds (between two battles) drops its
  datagrams; attaching starts empty, like a fresh socket.
- **The links.** `Link::Open(mux, ...)` and `MatchLink::Open(mux, ...)` instead of a port; GekkoNet's adapter (0125's, over the link)
  gets a fixed 1-byte peer address (`"\x01"`): the room has one other player. The session logs the channels at its agreement and end:
  `[net] 0162: the link: iroh, direct, RTT 45.2 ms (direct); the battle channel: N messages sent, N received; the match channel: ...;
  N sent in fragments (...); the largest datagram N bytes (at most 1162); not taken by the connection N`. While the connection isn't up
  the agreement's wait says so ("the iroh connection to the other player isn't up").
- **The room window** (`src/gui/wxgui/Smash4RoomWindow`: MainWindow's 500 ms timer opens it when the room starts and when the
  connection is lost; its own timer reads the room's state): the host's **"Netplay room (host)"**: the code (read-only, monospace), **Copy** (the code is also put on the
  clipboard as soon as it exists), "New room (new code)" after a lost connection; the guest's **"Netplay room (join)"**: a paste box
  checked as you type ("The code looks right: press Connect." / "Not a good code yet: ..."), **Paste**, **Connect**; both: the status in
  bold (opening the room ... / waiting for the other player (send them the invite code) / connecting ... / Connected (direct), 45 ms /
  Connected (relay), 80 ms / the error)
  and **Hide**. It hides itself 4 s after connecting. The state also goes on screen (`Netplay: connected to the other player (direct), 45 ms`).
- **Settings** (both PCs the same but the code): `CEMU_SMASH4_NET_TRANSPORT=iroh|udp`; `CEMU_SMASH4_NET_CODE` (the guest: the host's
  code; empty: the room window); `CEMU_SMASH4_NET_RELAY` (one relay URL both set; empty / `n0` / `default`: n0's public relays);
  `CEMU_SMASH4_NET_IROH_PATH=auto|relay` (`relay`: always through the relay, the other player never sees this PC's address);
  `CEMU_SMASH4_NET_IROH_DISCOVERY=on|off`, `CEMU_SMASH4_NET_IROH_PORTMAP=on|off` (UPnP / NAT-PMP / PCP on the router).
  `CEMU_SMASH4_NET_PORT` / `_PEER` aren't read with iroh. A replay never uses it. The install line: `[net] 0162:
  CEMU_SMASH4_NET_TRANSPORT=iroh: this side opens a room ... (smash4_iroh 0.1.0 (iroh 1.6.0); relay: n0's public relays; path: direct
  when the routers allow it, else the relay; discovery on, port mapping on); the match link and every battle's link are channels of
  the one connection (a 1-byte tag; messages over 1162 bytes in fragments), no IP address given or shown`.
- **The bats:** `cemu/phase3/F4_host.bat` / `F4_join.bat`, F3's with `CEMU_SMASH4_NET_TRANSPORT=iroh` and no address prompt (the host's
  window says to send the code from the room window; the join's to paste it there); logs `F4H_` / `F4J_`. In the friend kit with F2 / F3.
- The hello's `patches=0101-0162`.

Checked here (0162):
- `cemu/tests/run_iroh_link_test.sh` (new; `iroh_link_test.cpp`): the Rust library built for Linux, GekkoLib, and `Smash4Net.cpp` with
  `SMASH4_IROH`; then, in one process: the channels' encoding (0 - 60000 bytes: one datagram up to 1161, fragments after, none over
  1162, over 255 fragments refused); the mux over an in-memory pipe with 10 % loss, repeats and reordering (no broken message, the
  channels apart, a detached channel's datagrams dropped, a pipe that's down); two GekkoNet game sessions (two threads, fake games
  folding both players' records) for 500 frames over the in-memory pipe with 2 % loss with the match link's 50 set-ups (1207 bytes, two
  fragments), stages and picks at the same time; then **two real iroh connections** through `examples/local_relay` (no discovery, no
  port mapping, no internet): the host's room, the code (checked; a typo refused; the host can't join), the guest's join, connected
  (direct, RTT 0.2 - 0.3 ms), 600 frames with no desync (18 / 21 rollbacks), 600 more with the simulated link on top (20 ms +- 8, 3 %
  lost: 279 / 270 rollbacks, no desync), the match link's traffic through all of it, the largest datagram 1162 bytes, none refused
  by iroh; the host closing: the guest's window back ("the other player closed the connection"), New room; a guest forced onto the
  relay (`relay`, RTT 0.6 ms), the match link through it; no IPv4 address and never the code in any log line. All pass (about 35 s with
  cargo's cache).
- `rollback_store_test.cpp`, `TestIroh0162`: the settings (udp by default, `IROH`, a bad value udp and said, a replay never iroh, the
  path / discovery / relay / code read), the room in a build without iroh (not started, said in the log and on screen, the config's
  channels set all the same: never back to UDP silently, the room window's calls refused), the room kept across installs and made
  again for the other role, `udp` with no channels, the match link installed over a mux (no port, no address, its 'M' in fragments
  tagged 0x82 with the match link's header, none over 1162 bytes; the channel released at its close), no address and no code in the log.
  The hellos' `0101-0162`.
- `run_net_mapping_test.sh`, `run_rollback_store_test.sh`, `check_gameplay_sites.py`, `tools/rollback/*_test.py`, the bats' bracket
  check: a fresh 29f2f1f tree with 0101 - 0162 applied. `Smash4Net.cpp` compiles with and without `SMASH4_IROH` (`-Wall -Wextra`
  clean), `Smash4RoomWindow.cpp` against wxWidgets 3.2's headers.

Not confirmed here (needs two PCs): a direct path between two real routers (NAT hole punching) and how often it falls back to the
relay; the relay's latency and limits over a whole match; Windows Firewall's prompt for Cemu; the room window on Windows (its look,
the clipboard, over a fullscreen game).

Built with MSVC on Actions (0162, the iroh connection): run 48531874799 (started by the push of commit 2a6dc07; every step passed),
artifacts 16399529297 (`cemu-smash4-windows-x64`, sha256 `435c5f3c142d805bb92036e37d8886cb31c99b358c787c39d5c32bf28a6c1a16`, sha1 of
the zip `1224be7ada8bdec774c6dd6ab1c74e81777d9be5`) and 16399274393 (`cemu-smash4-friend-kit-windows-x64`, sha256
`d93cba83e65224832e6f3c7e7eb360517a3d1ca0ec67a8155bcf07bce6724e70`, sha1 of the zip `85a2233d9755736333b0b78df2e343439e14b532`). The
Rust step: rustc's `native-static-libs: legacy_stdio_definitions.lib bcrypt.lib advapi32.lib kernel32.lib ntdll.lib userenv.lib
ws2_32.lib dbghelp.lib synchronization.lib /defaultlib:libcmt` (the static C runtime, all in CMake's list); the link's warnings the
same as 0161's (none new). Checked: `patches-applied.txt` ends with `0162-smash4-net-iroh.patch` (62 patches), `built-from-commit.txt`
says 2a6dc07; the friend kit's F2, F3 and F4 bats the same as the repo's, `THIRD_PARTY_NOTICES_IROH.txt` (266 crates) in both zips;
its Cemu.exe (sha1 `acb784cea2c423c8c8a08cb5bee9998a70227175`) the same bytes as the main zip's and carries `smash4_iroh 0.1.0 (iroh
1.6.0)`, the room window's titles, the `0162: the room is open` line and the hello's `0101-0162`, not the build-without-iroh text.

### 0163: the host sets the match's rules on the Online path (the Smash select's own Rules button in the 1on1 select)

The user, after run 98: "the new online screen doesn't allow for the host switching the ruleset, but uses the default for the smash
mode". The Online path (0157) runs the Smash button's set-up with CharacterSelect1on1Scene, whose title bar shows the rules but has no
button: the host could only change them in Smash before pressing Online. Now **the host's Online select has the Rules button the
Smash select has**, and it opens the game's own rules screen.

- **What the game does** (both exes, cross_f v288 and be400445, the same words; `check_gameplay_sites.py`'s 0163 sites): the Smash
  select's start builds the title bar's `title_group/btn_03` with **0x020479C4**: the pressable rule button 0x028ACF90 and its callback
  **0x02049DF0** (0x02047A90 `lis r7, 0x205` / 0x02047A98 `addi r7, r7, -0x6210`). The 1on1 select's start (0x02034B30) builds the
  same part with 0x02047C54 (**0x02034B70** `bl 0x2047c54`; the Internet select's **0x02040CFC** / **0x02040D34**): the display-only
  subclass 0x028AD2EC (0x02047CD8), no callback. All the selects load the same layout and share the base class that drives the
  buttons. 0x02049DF0 is the **Rules action** (not a back): 0x02049E04 `lwz r3, 0(r31)`, 0x02049E08 `li r4, 3`, 0x02049E0C
  `bl 0x30cb500` (the select's result 3), 0x02049E14 `bl 0x204d778` (+0x150 = 5: the select ends). MeleeLocalSequenceScene's state 1
  maps the result 3 to state 6 (0x02176D20 `cmplwi r12, 3`, 0x02176D28 `beq 0x2176eb8`, 0x02176EBC `li r4, 6`, 0x02176EC0 `b 0x2176da8`,
  0x02176DA8 `bl 0x3400260`: the push); state 6's entry (0x021774D4 `b 0x217760c`) passes 1 (0x02177614 `bl 0x30cb3a8`) and pushes
  **RuleSequenceScene** (0x02177630 `addi r4, r4, 0xd20`: the name at 0x10020D20); its update (0x02176CE4 `b 0x2176e64`) pops back
  (0x02176E68 `bl 0x3400280`, 0x02176E70 `stw r12, 0xe8(r28)`) to state 1: the select again (0157's name hook names the 1on1 one). The
  select's results: 1 back, 2 confirm, **3 rules**, 4 / 5 CharaMake, 7 a join (`docs/room-design.md` had them one off: corrected).
- **The hooks** (HLE, no exe change): the three `bl 0x2047c54` sites go to **0x020479C4 on the host's Online path** (LR the site + 4)
  and to 0x02047C54 everywhere else (0157's log hook still runs for them; the host's button logs 0157's select-start line too). The
  rules screen is the game's: Time / Stock, the stocks, the time limit, items (frequency and switches), handicap, damage ratio, the
  stage choice ...; what the host sets there is its Smash rules (saved as the game saves them) and the set-up's SETTINGS, which 0159
  already gives the guest byte for byte (the descriptor's rules check unchanged). B returns to the select with the host's pick kept.
  **0x02049DF0** (`mflr r0`) does nothing on the **guest's** Online path (it returns to its caller: no result, the select stays;
  "Netplay: the host sets the match's rules (this PC plays them)"); the guest's bar is the game's display-only one anyway.
- **Both players see the rules.** The host sends them ('R' on the match link: version, flags (in the rules screen / ITEMS=off), the
  item frequency, D +0x458 - +0x46F, MODE's 0x1B rule bytes) at each select entry and when it opens the rules screen; the guest shows
  them when they change: `Netplay: the host's rules for the match: Stock: 3 stocks, no time limit; items on (frequency 2)` (`(the
  host is setting them now)` while it is). The host, back in its select: `the match's rules (the guest plays them): ...`. At the
  set-up both show `this match's rules (yours, the host's): ...` / `this match's rules (the host's): ...` from SETTINGS (+0x08 type,
  +0x60 frames, +0x64 stocks, +0x6C items). The host's lobby state (0155's 'L') has **3: "is setting the match's rules"** (joined or
  not), shown on the guest; the guest's waits for the host's set-up don't count down while it is (`[net] 0163: the host is in its rules
  screen (the host's set-up's wait paused)`; `waiting for the host: it is setting the match's rules`).
- **Settings.** `CEMU_SMASH4_NET_RULES=button` (the default) / `first` (the rules screen also opens by itself once, 30 frames into the
  host's first select after each Online press: 0x02049DF0 called with the select from the selects' update, hooked at **0x020532B0**
  `mr r31, r3` in 0x020532A4) / `off` (0157's select: no button; the host's Smash rules as saved). A word not as read or the name not
  at 0x10020D20: no button, the hooks not placed (`[net] 0163: NO Rules button on the Online select (...)`, on screen: set the rules in
  Smash -> Rules before Online). **`CEMU_SMASH4_NET_ITEMS=auto`** (the default) is now **the host's rules on the Online path too**
  (0159 had it off there because the 1on1 select showed no item setting; the Rules screen sets them now); `off` forces none (`host`
  is the same as auto). The bats are unchanged (F3 / F4: the default `button`).
- Logs: `[net] 0163: CEMU_SMASH4_NET_RULES=button: the host's Online select has the Smash select's Rules button ...; 36 code words
  checked`, `[net] 0163: the 1on1 select's title bar (0x02034b70, scene 0x...): the Rules button (0x020479C4 ...)` (the guest's: `the
  game's (display only: the host sets the rules)`), `[net] 0163: the host's Rules button (0x02049DF0 from 0x...): the select ends with
  the result 3, MeleeLocal's state 6 (RuleSequenceScene ...); the rules now: ...`, `[net] 0163: back in the select from the rules
  screen ...`, `[net] 0163: this side's rules sent to the guest ('R' N, ...)`, `[net] 0163: the host's rules ('R' N): ...; its D +0x458
  ..., MODE +0x00 ... (this side's own Smash rules: ...)`, `[net] 0163: this match's rules (the host's, SETTINGS +0x08 / +0x60 / +0x64 /
  +0x6C): ...`.
- The hello's `patches=0101-0163`.

Checked here (0163):
- `rollback_store_test.cpp`, `TestRulesHost0163`: the rules in words (Stock / Time / Coin, the time limit, frames rounded up to
  minutes, the items; 'R' made and read, another version or size not read); the settings (button by default, first, off / 0, on, a bad
  value said); the host with ENTRY=online: the four hooks on the words as both exes have them (0x020532B0 only with `first`), the bar
  on the Online path the Rules button (0157's select-start line logged), on the Smash button's path and with `off` the game's; the
  select's entry sends 'R'; the Rules action: the displaced `mflr`, the lobby's 'L' 3 ("is setting the match's rules"), 'R' with the
  in-screen flag; back in the select: shown, 'R' with the new rules; ITEMS=off's flag and frequency 0; `first`: the rules screen opened
  once a press after 30 updates of the select its bar built (not another scene's), again after the next press; `off`, a changed word,
  the name missing: no hooks, said; the guest: the display-only bar, the Rules action returns to its caller and says so, the host's
  'R' shown on screen and logged, its wait paused while the host's 'L' says 3 (a 300 ms wait still answered at 800 ms) and counting again
  after. `TestOnline0157` checks the 0163 hooks are placed with ENTRY=online and absent with smash, and the select's entry's 'R';
  `TestRules0159`'s items: auto is the host's rules on the Online path.
- `check_gameplay_sites.py`: the 36 sites above, the same in both exes (1067 sites, none differ). The fresh-tree check: 29f2f1f with
  0101 - 0163 applied, `run_rollback_store_test.sh`, `run_net_mapping_test.sh`, `run_iroh_link_test.sh`, `tools/rollback/*_test.py`,
  the bats' bracket check.

Not confirmed here (needs the game): that the Normal select's builder draws and drives the button in the 1on1 / Internet select as
in the Smash one (the same layout part, the same base class: read, not run), that the rules screen returns to the 1on1 select with
both picks kept, and `first`'s call from the update.

Built with MSVC on Actions (0163, the host's Rules button on the Online select): run 48633550254 (started by the push of commit
8ed1a9f; every step passed), artifacts 16451405481 (`cemu-smash4-windows-x64`, sha256
`2929b9b2459465c435be443f02fc700af51b9c88d80b0caac335aa1af767dafc`) and 16449494620 (`cemu-smash4-friend-kit-windows-x64`, sha256
`99604e87e14361d3072629958d4007e5148e1ce348bc0dc16fe5c1bd23add648`, sha1 of the zip `53a6d347e4d147af26907a5cf2ee1ecc422398cd`). Checked:
`patches-applied.txt` ends with `0163-smash4-net-host-rules.patch` (63 patches), `built-from-commit.txt` says 8ed1a9f; the kit's F2, F3
and F4 bats the same as the repo's, its guide the repo's; its Cemu.exe (sha1 `9c3ea7c9ef29bfbf6f7a42db4dd4a08d6774d79c`) carries
`CEMU_SMASH4_NET_RULES`, the hello's `0101-0163` and the iroh library. Checked on a fresh tree (29f2f1f + 0101 - 0163): the store
test, the net mapping test and the iroh link test pass; the site checks 0 of 1067 differ on cross_f v288 and on be400445; the Python
tests ok; the bats' bracket check 0 ERROR. 0163's words read by hand in both exes (0x020479C4 / 0x02049DF0 / 0x02047C54 entries,
0x02034B70 / 0x02040CFC / 0x02040D34 `bl 0x2047c54`).

### 0164: the iroh room opens at the main menu's Online press (F4.bat: Host or Join picked there)

The user: "please move the netplay host/join popups to the Online menu". With 0162 the room window opened as the game started, its
role fixed by the bat (F4_host / F4_join). Now **nothing opens at the start**: the main menu's **Online** press opens the room window,
and with `F4.bat` (`CEMU_SMASH4_NET=online`) the player picks **Host a room** (the invite code, Copy, already on the clipboard,
"waiting for the other player") or **Join a room** (the paste box checked as typed, Connect) there. The status lines are 0162's.

- **What waits on what.** 0157's Online hook (**0x0218ABDC** `li r4, 9`, in 0x0218AAA0, MenuButtonSequenceScene's page-result handler:
  page 0's result 4) now **holds the game thread in the hook** until the room is connected (the way 0157's barrier and F2's waits hold
  it): the main menu stays as it was (frozen), the window polls the probe every 250 ms, the hook every 20 ms. Connected: 0157's path
  (the key 3, CharacterSelect1on1Scene). **Cancel** in the window (or closing it): the room closes and the hook resumes at the game's own
  "go to page 0" (**0x0218BA8C** `mr r3, r31` / 0x0218BA90 `li r4, 0` / 0x0218BA94 `bl 0x29acea4`: what the Smash page's back runs,
  0x0218AE80 `beq 0x218ba8c`): the main menu, no key posted, not the Online path. `CEMU_SMASH4_NET_ROOM_CANCEL=smash` goes to the Smash
  page instead (**0x0218ABB0** `mr r3, r31` / 0x0218ABB4 `li r4, 1` / 0x0218ABB8 `bl 0x29acea4`: page 0's result 3, the Smash button's
  own code; B from there is the main menu). Cemu stopping while it waits (`OSIsSchedulerActive` false) ends the wait the same way.
- **Online again.** The room is kept for the Cemu run: a press with the connection up goes straight on to the select (no new code;
  `the room's connection is up ...: straight on to the select`); a press after the connection ended (Lost / Failed) closes that room
  and opens the window for a new one. "Leave the room" in the window (the Cancel button's label once connected, in the 4 s before the window hides itself) closes it; the next
  Online press opens a new one. The window's "New room" (the host's, before a connection) is 0162's restart.
- **The role at run time.** What 0162 fixed at the start from `CEMU_SMASH4_NET` and is now set at the pick (`RbRoomSetRole`): the
  session kind (host / join: the GekkoNet session and the battle hello read it at each match's start, so nothing else moves), the
  room's `host` option, the sim seed (1 / 2), the match hello's `role=` line, and `smash4_net_role.txt` (`host` / `join`, for F4.bat's
  log names). The 0155 stand-in pad (Controller 2 on kpad1) and the player slots (the host's P1) don't depend on the role until the
  match link's agreement; ports / peer are UDP's only. **One mux for the run**, over a slot (`RbRoomSlot`) that forwards to the
  current room: the match link and the battles are made on it at the install, before any room exists (no room: not connected,
  nothing sent). Each new room **relinks the match link** (`RbRoomRelink`): its counters, picks, set-up, lobby and rules state reset,
  the link opened again on the mux (a new nonce), the hello sent again with the new role; both sides of a new room start clean.
- **Settings.** `CEMU_SMASH4_NET=online` (new): the role picked in the window; it needs `CEMU_SMASH4_NET_TRANSPORT=iroh` (with UDP:
  netplay off, said on screen: the F1 - F3 bats set host / join) and the Online entry (its default; another `CEMU_SMASH4_NET_ENTRY` is
  said and ignored). `CEMU_SMASH4_NET_ROOM=online` (the default with iroh and the Online entry) / `start` (0162's: the room at the
  game's start; not with `online`). `CEMU_SMASH4_NET_ROOM_CANCEL=menu` (default) / `smash`. With `host` / `join` (F4_host / F4_join)
  the window opens at the press **with that role already chosen** (the host's code, the guest's paste box or its `CEMU_SMASH4_NET_CODE`);
  the window's Host / Join aren't offered. A game whose Online button isn't redirected (0157's words differ): a fixed role opens the
  room at the start (0162's way); `online` can't start netplay (said). The back-out's 18 code words differ: a Cancel goes on to the
  select with no connection (said; B backs out of it).
- **The window** (`Smash4RoomWindow`, rewritten): one dialog in three modes from the probe's `NetRoomPanel` (1 the pick, 2 the host's
  code, 3 the guest's paste box). It opens when a press starts waiting (`askSeq`), when a room's connection is lost (0162's), and in
  `ROOM=start` mode when the room opens; it hides itself 4 s after the connection is up and when nothing is open. Cancel /
  "Leave the room" call `NetRoomCancel`; Host / Join call `NetRoomChoose` (taken only while a press waits).
- **The bats.** New **`F4.bat`**: F4_host's settings with `CEMU_SMASH4_NET=online`, no code; its logs zipped as `F4H_` / `F4J_` from
  the role file (`F4_` if no room was opened). F4_host / F4_join keep their role (the window at the Online press with that role) and add
  `CEMU_SMASH4_NET_ROOM=online` / `_ROOM_CANCEL=menu`. F3 (Radmin / UDP) unchanged. The friend kit carries F4.bat.
- Logs: `[net] 0164: CEMU_SMASH4_NET_TRANSPORT=iroh: the room opens at the main menu's Online press, not now (...)`, `[net] 0164: the
  room at the Online press: the player picks Host or Join in the room window (CEMU_SMASH4_NET=online); a cancelled press goes back to
  the main menu (0x0218BA8C) (18 code words the same)`, `[net] 0164: the main menu's Online press N (0x0218ABDC): no connection yet:
  the game waits here (...)`, `[net] 0164: Host picked in the room window: this side HOSTS: the room opened ...` / `Join picked ...:
  this side JOINS ...`, `[net] 0164: the match link opened again on the new room's match channel (its hello role=...)`, `[net] 0164:
  connected N s after the Online press (this side hosts, ...): on to the select (0157's way)`, `[net] 0164: the Online press cancelled
  after N s (the room window: the room closed): back to the main menu (0x0218ba8c, ...)`, `[net] 0164: the main menu's Online press N:
  the room's connection is up (...): straight on to the select (no new code)`, `[net] 0164: still waiting at the Online press (N s)`
  every 30 s. Never an IP address or the code (0162's rule).
- The hello's `patches=0101-0164`.

Checked here (0164):
- `rollback_store_test.cpp`, `TestRoom0164`: the settings (online with iroh: the room at the press, the Online entry forced; online
  with UDP: netplay off; ROOM / ROOM_CANCEL values); the install: one mux, no room, the panel's mode 0; a press waits (mode 1, askSeq),
  Host picked: the room opened as host, the kind / sim seed / hello role / role file set, the match link reopened and its hello sent on
  the new room, connected: on to the select (r4 = 3); a second press reuses the connection (no wait); "Leave the room"; a press then
  Cancel: PC 0x0218BA8C, no key; Join picked: the guest's room, its role everywhere; a Lost room at a press closed and a new one, with
  ROOM_CANCEL=smash's 0x0218ABB0; Cemu stopping while it waits; the back-out's words changed: on to the select; a fixed join role: the
  room opened at the press with that role, the window's Host not taken; the game restarting keeps the room; ROOM=start: 0162's way,
  Cancel a no-op. `TestIroh0162` / `TestOnline0157` / `TestRulesHost0163` unchanged and passing (their hellos `0101-0164`).
- `check_gameplay_sites.py`: the 18 sites (0x0218AB68 `cmplwi r5, 0xa`, 0x0218AB94 `b 0x218abd8`, 0x0218ABB0 - 0x0218ABBC,
  0x0218AE7C `cmpwi r10, 0`, 0x0218AE80 `beq 0x218ba8c`, 0x0218BA8C - 0x0218BA98, 0x029ACEA4 `stwu r1, -0x20(r1)`, 0x029ACEC0
  `lwz r12, 0x90(r30)`, 0x029ACF5C `stw r31, 0x94(r30)`, 0x029ACF68 `bctrl`, 0x029AD1C4 `lwz r4, 0x90(r31)`, 0x029AD1CC
  `bl 0x29acea4`), the same in both exes (1085 sites, none differ). 0x029ACEA4 is the sequence's "go to page" (+0x90 the page shown,
  +0x94 the target, the page's virtual +0xDC); the sequence's own 0x029AD1C4 calls it with the page already shown, so page 0 to page 0
  is a path the game takes. `bat_paren_check.py` over the bats (F4.bat with them).

Not confirmed here (needs the game): the main menu redrawn after a cancelled press (page 0 again, from the Online button), the frozen
main menu while it waits (the music, the window over a fullscreen game), a real iroh connection made at the press. **No Actions build
of 0164 yet** (committed with the next fixes, built together): the Windows build and the kit with F4.bat are unverified.

### 0165: a transformation (Mega Lucario, Giga Bowser, Wario-Man, Giga Mac) lands on the same frame on both sides

The dry run of 0163's kit (two Cemu folders on one PC, iroh, 2026-12-11) reproduced the tester's desync: GekkoNet found it at
session frame 1052 as player 1's Lucario turned into Mega Lucario. The G lines (`compare_checksums.py`): identical to battle frame
1040; at **1041 both sides take the fighter down** (f0 absent, `fighters` b456bcfc...); the host has him back as lucariom (kind 61)
at **1054**, the guest at **1058**, with the **same f0 hashes 4 frames apart** (e035f567... at 1054 / 1058, d48897c2... at 1055 /
1059, ...). First G difference 1054: f0, fighters, wp (the guest's wp4 at f0's place), e0. Nothing else differed: the re-make itself
is deterministic, its frame isn't. The host made 0 rollbacks; the file resource heap changed in frames 1043, 1047, 1050 - 1052 on the
host and 1043, 1049, 1050, 1052 - 1055 on the guest (the guest's updates up to 1152 ms: its loads were slower). The tester's two-PC
report (desync at 8301, 220 TD releases there) fits the same event: the host's f0 is kind 61 by 8340.

- **What the game does** (both exes, the same words; `check_gameplay_sites.py`'s 0165 sites). The Final Smash's event in the
  specializer (lucario 0x02F128B8 `b 0x2e43068`, littlemac 0x02F0C9E0, koopa 0x02F06FD8 `bl 0x2e43068`, wario 0x02F86330; back:
  koopag 0x02F054BC, warioman 0x027DC350) goes through 0x02E43068 / 0x02E50F68 (0x02E50FA4 `bl 0x2e499c0`) to the **request
  0x02E499C0**: the FighterEntry's +0x14EA = the new kind's index in its kinds (+0x10: lucario 30, lucariom 61), **+0x14EF = 3** (a
  re-make), +0x14EC = 0. The entry's **re-make task 0x02E44C80** (a sync task: the FighterEntry constructors register {entry,
  0x02E44C80} with the sync manager [0x1030DCFC]; its update 0x02A4A6A8 runs it every frame) steps +0x14EC (0x02E44CA0
  `lbz r12, 0x14ec(r31)`, jump table 0x02E44CC8): 0 the sync id; 1 the objects' jobs queued (0x02000CBC, the worker queue
  [0x102F6C08]); **2 wait for them** (0x02E44E18 `lbz r7, 3(r11)`, +0x14CC); 3 the objects removed (0x02BF1F50) and the pack
  released (0x02E44EDC `bl 0x30bffd8`): the frame f0 goes; **4 wait for the release** (0x02E44F0C `bl 0x30c006c`); 5 the sync commit
  (0x02E45ECC); **6 a free pack** of the preload manager [0x102F9028] (0x02E45004 `bl 0x30c321c`), the kinds swapped (0x02E45010 /
  0x02E45014), the pack's entry set (0x02E450CC `bl 0x30bfd84`) and **the load issued** (0x02E450DC `bl 0x30bfdf8` -> 0x030BFE34
  `bl 0x30c4d28`); **7 wait for the load** (0x02E45148 `bctrl`: the pack's vt+0x34 0x030BFEC8 -> the ResourceSystem's file state;
  and 0x02E45154 `bl 0x330079c`); 8 the new objects made (0x02E45ECC, jobs 0x02000B20); **9 wait for those jobs** (0x02E4519C
  `lbz r12, 3(r4)`, +0x14D4); 10 - 12 the sync steps (0x02E45ECC), +0x14EF = 6. The waits poll work the worker thread and the
  ResourceSystem's loading threads do in real time: each passes on the first frame its poll finds the work done, so the fighter's
  return lands on a host-timed frame. The **rebirth step 0x02E461C0** (+0x14ED, from 0x02E4636C, the battle sequences' call: a
  transformed fighter back to its base kind between scenes) has two such waits: **3** the release (0x02E462A8 `bl 0x30c006c`),
  then the base kind's load (0x02E46304 `bl 0x30bfdf8`) and **4** its poll (0x02E4632C `bctrl`).
- **No preload.** The game holds no transformation's pack in advance: a free pack is taken at state 6 (0x030C321C), and pre-held
  packs (0x030C2E24, called at 0x030C3238) exist only for the Mii enemies (kinds 0x3E - 0x40) and kinds 0 - 2 in two modes; the
  re-make releases the base's pack (state 3) before it loads the new one, so 0154 / 0155's way (load at the battle's start) doesn't
  fit without changing what the pool holds.
- **The fix: each wait finishes its work before it answers.** HLE hooks at the tasks' prologues, after the LR is saved and the entry is
  in its register (**0x02E44C90** `stw r0, 0x5c(r1)`, r31; **0x02E461D0** `stw r0, 0x44(r1)`, r28; the `mr` before each and the
  epilogues 0x02E45234 `lmw r24, 0x38(r1)` / 0x02E46358 `lmw r26, 0x28(r1)` checked too). During a session, on the logic thread, with
  the task in a waiting state (2, 4, 6 (not with kinds[0] -1), 7, 9; rebirth 3, 4) the hook calls the task itself (PPCCoreCallback)
  until the state moves on, sleeping 1 ms between calls so the loading threads run, then returns from the task through its epilogue.
  The first call is the frame's own poll; each later one is the poll the game would make a frame later, so the state moves on in the
  frame its poll first came, whatever the disk's speed. The task re-entered from the hook runs as the game's (the hook knows its own
  call). At most **`CEMU_SMASH4_TRANSFORM_WAIT_MS`** (default **2500**, at most 4500: under GekkoNet's 5 s disconnect timeout and the
  watchdog's 3 s; **0** no waits, only the log) per poll: past it the state is left to the game's own frames (host-timed again: logged
  `NOT done`, counted, not waited for again in that state). Off the logic thread: not waited for, logged once.
- **Rollbacks, the quarantine, the checksums.** Nothing in the snapshot changes: the waits only make the passing frame fixed. The load
  is still a file command and a file resource heap change in the frames it runs, so 0033 still declines a rollback back past it and
  0122 still puts the window to 0 around it (both sides now change the heap in the same frames, up to the loading threads' work
  between frames). A re-run that meets a waiting state waits the same way (logged `(a rollback's re-run)`). 0142's quarantine is
  unchanged (the pack's release frees the file resource heap, not the rendering heap; the re-make's model teardown goes through
  0142's held frees as before, at the same frame on both sides now). The checksums are unchanged; the G lines' f0 / fighters now
  come back on the same frame.
- **The log.** `[det] 0165: player P re-made from frame F: lucario (30) -> lucariom (61) (the entry ..., kinds 0 / 1, ...)`, each
  sub-state `[det] 0165: player P re-make sub-state A -> B at frame F`, the end `[det] 0165: player P re-made: the entry's state 6
  at frame F (N frames from F0); now lucariom (61); W waits, T ms`, the rebirth steps `rebirth state A -> B`, each wait that slept
  `[det] 0165: player P re-make state S at frame F: done (state S+1) after N polls, T ms` (or `NOT done ... host-timed`), a summary
  at the session's end and every 600 frames. In the checksum log: **TF** `session frame player field old new kind_from kind_to`
  (field `state`, `sub`, `rebirth`) and **TW** `session frame player machine state polls ms done` (machine 0 the re-make, 1 the
  rebirth), reported by `compare_checksums.py` (`fighters re-made (0165, A): ...`, `re-make steps (0165): same frames in both` or
  `DIFFERENT from step N`). At the start `[det] 0165: a fighter's transformation (and its rebirth back) waits for the loading
  threads at each poll, 2500 ms at most a poll ...; hooks re-make task 0x02e44c90 on, rebirth step 0x02e461d0 on`.
- The hello's `patches=0101-0165`.

Checked here (0165):
- `rollback_store_test.cpp`, `TestTransform0165`: a model of the task (sub-states 0 - 12, the waiting ones passing when their work,
  timed on a model clock, is done; 16 ms a frame, 1 ms per hook call) driven through the real hooks (the displaced `stw`, the return
  through the epilogue, the hook's own calls re-entering it): without the waits work of 3 ms and 70 ms end on different frames; with
  them work of 3, 70 and 400 ms gives the same frame-by-frame states, the same TF lines and TW lines at 12, 14, 16, 17 and 19; a wait
  that runs out (TW done 0, logged, not waited for again in that state, the next one waited for); off the logic thread and outside a
  session nothing waits; the rebirth step's 3 / 4; state 6 with no kind isn't a wait; the hooks' words (a different `mr`: no hooks).
  `compare_checksums_test.py`: TF / TW parsed, reported, the same / different steps, a bad TF line.
- `check_gameplay_sites.py`: the 38 sites (the two tasks' prologues, hook sites, state loads and epilogues, each wait's call, the
  load, the request and its caller, the four Final Smash calls and two of the back-transformations, 0x030C3238's pre-held packs),
  the same in both exes (1123 sites, none differ).

Not confirmed here (needs the game): which thread runs the sync manager's update (the hooks wait only on the logic thread and log
it once if another runs the task); that the waits pass on the same frame on two PCs (the TF lines and G lines of a match with a
transformation); that states 5, 8 and 10 - 12 (the sync manager's) depend only on frames (0005 / 0006 found the sync manager blocks
only online); Assist Trophies, Poke Balls and items: their resources go through the same preload manager (the item paths
`item/assist/%s` built at 0x030BC078, reference-counted loads at 0x030C242C from 0x0307ACE0 / 0x0307B4AC / 0x0307C03C), whether any
loads in the battle and how its spawn waits for it wasn't traced (not covered by 0165; no report of one so far).

### 0166: the select's places' pads put back after the results (run 103: the guest's controller still dead), the select watched for its whole stay

Run 103's dry run (one PC, kit 0163): "The guest still has to close and reopen the game to be able to move after on css after the
results screen." The host is fine every time. With 0161 every field 0160 / 0161 logged on the guest's second entry was the host's:
P1 a human on pad entry 2, PLAYERINFO +9 2 (0161 put P1's pad 3 back to 2), the input manager's slot pads `2 -1 ...`; 0160's watch
covered 60 GamePad reads (about 1 s: its "15 s" was wrong, a tick is one GamePad read), so its `a button held 0` said nothing.

**What binds the select's cursor to a pad** (read in both exes, the same words): not D, the pad entries or PLAYERINFO but MENUSAVE's
**place -> pad bytes, +0x4AC + place** (a place is a player's number: MENUSAVE +0x490 [D slot +0x21], 0152's key).
- The select's shared init 0x0204ED88 copies MENUSAVE +0x490 - +0x6B3 (**0x0204EFAC** `addi r4, r26, 0x48c`, 0x89 words); back from a
  battle (the scene's parameter 3, **0x0204EFD0** `cmpwi r3, 3`) it sets -1 for each place whose slot (0x029098C4: the first slot whose
  key gives that number, 0x0290992C `lbzx r11, r11, r10`) isn't a human (0x0204F008 / 0x0204F010; **0x0204F018** `stb r24, 0(r25)`)
  and writes the copy back (0x0204F038 `bl 0x2869044`). Then **0x0289E98C** (0x0204F070) makes the panels: local panel i (i < the
  scene's +0x154: one in the 1on1 select) is bound to place i's pad (0x0289EA78 / 0x0289EA80: MENUSAVE +0x490 kept at r1 + 0xC;
  **0x0289EBB8** `lbz r0, 0x1c(r10)`, -1: not bound; 0x0289EBD4 `bl 0x3372158`: the pad's object [0x1057581C + pad x 4]; 0x0289EBE0;
  **0x0289EBF4** `stw r14, 0x38(r8)`: the panel's pad), the joined count +8 one more.
- The join scan 0x0289F0AC lets a pad join only while the joined count is below the local panels (**0x0289F0E4** `bge 0x289f164`;
  the pad's connected byte 0x0289F110 `lbz r0, 0x87(r3)`); a join writes its place's pad (0x0289EE24 `stbx r31, r5, r30`), a leave -1
  (0x0289F37C); a bound panel lets its pad go only when that pad reads as not connected for 100 updates (0x0289D39C `li r0, 0x64`).
  The D init sets every place -1 (**0x02867B58** `stb r22, 0x4ac(r11)`): why restarting the game cured it.
- **The battle writes the bytes from the match's PLAYERINFO**: 0x0222E4E0 (0x0222E600: its copy of MENUSAVE +0x490; **0x0222E628**
  `lbz r6, 3(r12)`: each slot's number; **0x0222E634** `lbz r0, 9(r12)`: its pad; **0x0222E638** `stbx r0, r10, r6`; 0x0222E648
  `bl 0x2869044`: written back).

So on the guest the match's P1 is the host's player, number 0, on the stand-in's pad 3 (run 103's guest: `P1 made for pad 3`, numbers
`P1:0/0,P2:1/1`): place 0, its own player's place in its select, becomes pad 3. Back in the 1on1 select its one local panel is bound to
pad 3 (the virtual Controller 2: connected, nobody moves it), the joined count is full, and its own pad 2 can't join. On the host P1 is
its own player on pad 2: place 0 stays 2. The mechanism is proven from the code; that the guest's place 0 held 3 is inferred from the
match's PLAYERINFO (the bytes weren't logged): the next log shows them.

What 0166 does:
- **The places' pads put back with 0152's snapshot** (the select's state before the merge / the copy wrote anything: +0x4AC - +0x4B3
  read with 0152's / 0161's) at the select's entry (0x0217750C, before the select is made: 0152's / 0161's put-back): `[net] 0166: the
  select's places' pads (MENUSAVE +0x4AC, the pad each local panel is bound to when the select is made: 0x0289EBB8) put back (the
  character select entered (0x0217750C)) as the select had them before the match was merged / copied: 3 2 -1 -1 -1 -1 -1 -1 -> 2 -1 -1
  -1 -1 -1 -1 -1: place 1 (number 0) 3 -> 2, place 2 (number 1) 2 -> -1 ...`; on the host place 1 (the guest's player's number: the CPU
  panel's place, cleared by the init anyway) goes back to -1 and place 0 stays 2. Nothing different: `as the select had them, nothing
  to put back`. `CEMU_SMASH4_NET_PLACE_PADS=off`: logged (`NOT put back`), not written. The battle writes them again at each match (one
  controller per PC in the match is 0155's, unchanged). F3 and F4 the same (the select's entry is the same hook).
- **0160's watch for the whole stay.** The first 60 GamePad reads as before (a line every 8), then while the select is shown a line each
  60 GamePad reads (about 1 s) when something moved or changed, else each 600 (`... GamePad ticks in (0166: the stay)`), at most 400
  per entry; its end: `[net] 0166: the character select's watch (entry N) ends T GamePad ticks in (the select left: its confirm or its
  back): K lines over the stay`. Each pad adds `; Cemu's buttons 0x........ stick x y, the game got 0x........ stick x y (return r),
  changed by the probe's hooks N` (the buttons: VPAD +0, KPAD the core's +0 | the extension's +0x60; the left stick VPAD +0xC, KPAD
  +0x6C; Cemu's read against the game's after Det_OnPadResult: the tape, the netplay reads, 0147's unplug). Each line adds the select's
  panel manager ([0x102F72C4], made at 0x0204EDEC): `local panels 1, places 2, joined 1; panel 1 pad 2 (its pad object 0x........: the
  game's for that pad) +0x41 1; place 1 object +0x1C .. +0x1D .. +0x10 x +0x14 y` and `the places' pads (MENUSAVE +0x4AC) 2 -1 ...`.
- **"det session on" at the select** is the determinism session left on after a match (it ends after 3600 frames without a battle
  step); it only records reads there: the netplay reads need the netplay on (`netplay over yes`), 0147's unplug is the other side's pad
  only, the remap applies in the netplay reads. The watch's `changed by the probe's hooks 0` on every pad says so in the next log.

Sites added to `tools/rollback/check_gameplay_sites.py` (both exes): the init's copy / clear / write-back / bind call, 0x0289E98C's
MENUSAVE pointer, place read, pad object and panel's pad, the join scan's limit and connected byte, a join's and a leave's write, the
100-update drop, the D init's -1 and 0x02868E04's, the battle writer's copy, number, pad and store, 0x03372158's table and 0x029098C4's
number read. Test: `TestSelectPads0166` (the guest's run-103 layout: off binds the one panel to pad 3, on to pad 2; once; the host's
place 0 kept; the watch's stay lines, Cemu's buttons against the game's, a panel's pad change, its end) and `TestOnePad0155` (a host
and a guest each going select -> match -> results -> select with the game's place writes modelled: each one's panel bound to its own
pad 2 again).

- The hello's `patches=0101-0166`.

Checked on a fresh tree (29f2f1f + 0101 - 0166): the store test (all passed), the net mapping and iroh link tests,
`check_gameplay_sites.py` on both exes (0 differ), the `tools/rollback` tests and the bats' bracket check.

If the guest's controller is still dead, the next log shows which: the `0166: ... put back` line (or `nothing to put back` with the
bytes), then the watch's lines over the stay: `panel 1 pad N` (not 2: another binder), kpad0's `Cemu's buttons` moving while `the game
got` doesn't (`changed by the probe's hooks` > 0: a hook), both moving with the panel on pad 2 and `place 1 object` +0x10 / +0x14 still
(the cursor fed elsewhere), or Cemu's buttons still (the input never reached Cemu).

### 0167: looping sounds a rollback left playing (Diddy Kong's up special whirling on)

The user: "Sounds that loop will loop forever and stack with other looping sounds if cancelled or used" ("Diddy Kong up special will
loop and whirl forever": Rocketbarrel Boost's charge and flight loops). Cemu runtime hooks only.

- **Why** (read in the code, both exes the same words; `check_gameplay_sites.py`'s 0167 sites): every SoundModule start (play_se
  0x02C72214 -> 0x02C71DB8 -> the app layer's 0x033EC0D0 / 0x033EC2EC / 0x033EC688 / 0x033EC9D4, an article's too) ends in one of two
  NU starts, **0x03672300** (called only at 0x033EC228) and **0x036723E8** (only at 0x033EC5B4). Each releases its out handle, checks the
  player's handle, calls the player object's +0x12C (0x03672388 `lwz r0, 0x12c(r12)`, 0x03672394 `addi r5, r1, 0xc`, **0x03672398**
  `bctrl`; **0x036724B4 / 0x036724C0 / 0x036724C4** in the other) and attaches the out handle to the voice it made (0x036723B4 / 0x03672500
  `bl 0x3673424`). The SE player's +0x12C (0x0367D0B4) makes the voice through its +0x1F4 (0x0367D0CC `lwz r10, 0x1f4(r11)` ->
  0x0367D3FC -> 0x0367D4B8 `bl 0x3677f88`), whose allocation is **0x03677FE8** `bl 0x3674c00` (`li r3, 0x1cc` before it; caller
  0x03677FEC, the second busiest in the 600-frame allocator lines), then starts it. The fighter keeps the voice in a slot handle of its
  SoundModule (16 at +0xA8, stride 0x38; 4 at +0x430; one at +0x510), which the snapshot holds. 0038 / 0039 / 0059 fail a re-run's
  sound allocation that repeats the recorded run's, and a voice's out pointer is on the logic thread's stack, so **a re-run's start of
  a sound its first run made fails**: the restored slot stays empty while the first run's voice plays on (the engine holds a playing
  voice; a handle's reference doesn't keep it). A one-shot ends by itself (why 0038 works); **a loop never does**: the game's stop
  (stop_se_handle 0x02C73750 -> 0x033EFF00: 'kyof' with a fade) finds the slot empty and posts nothing, and the next use makes another
  voice: the loops stack. Inferred from the code and the logs (run 101's sound line: `made again 192 - 460` a 600 frames; the allocator's
  0x03677FEC failures in re-runs); reproduced in the store test. A stop doesn't allocate (0x03676670 copies the command into the queue
  [0x10446634] through 0x036765C4 -> 0x03697E14): re-run stops already go through (proven from the code).
- **The fix**: the two `bctrl`s are hooked (HLE `rbSlMake0` / `rbSlMake1`, the words above checked first). A live start is recorded with
  its frame key, player object, sound id and the voice the attach right after it takes (0017's attach hook, lr 0x036723B8 / 0x03672504:
  its serial +4 (0x03674528's store), vtable +0x2C, the sound system's generation). At a restore the records of the re-run frames are
  the re-runs' to take; **a re-run start of the same player, sound and path whose recorded voice still plays** (finished byte +0x3D 0:
  0x0367C958, the vtable's +0x24) **gets that voice** (the nearest by frame, so a start a correction moved still matches): the maker isn't
  called, r3 = 0 and the voice written to the out pointer, and the game's attach takes it, so the slot holds the voice the engine is
  playing and the game's own stop reaches it. A start with nothing to take runs as before (a one-shot that ended isn't played again).
  At the batch's end a recorded voice no re-run took back is an **orphan** (the corrected timeline didn't start it: nothing in the game's
  state can stop it); an orphan that ends by itself is forgotten, one still playing `CEMU_SMASH4_RB_SND_ORPHAN` frames (120) after it was
  made is stopped at a live frame's start ('stop' posted to it through 0x03676670, as 0x03678D0C does), also once rollbacks have
  stopped. A later batch can still take an orphan back. Records no rollback can reach any more are dropped.
- **Settings.** `CEMU_SMASH4_RB_SND_LOOPS` (default on; `0`: neither, as before 0167), `CEMU_SMASH4_RB_SND_ORPHAN` (frames, default 120,
  at most 36000; `0`: orphans never stopped). The hello's `patches=0101-0167`.
- **Logs:** at start `[rb] 0167: looping sounds (CEMU_SMASH4_RB_SND_LOOPS=on): the NU starts' voice makers (0x03672398, 0x036724c4)
  hooked: a re-run start of a sound the first run made is given that voice while it plays; a voice the corrected timeline doesn't
  start again is stopped if still playing 120 frames after it was made (CEMU_SMASH4_RB_SND_ORPHAN)` (or `NOT hooked (...)`); every 600 frames
  `0167 (looping sounds, ...): starts recorded N; re-run starts N, given the first run's voice N (orphans taken back N), made again N (a
  recorded voice of theirs had ended N); voices a corrected timeline didn't start again N: ended by themselves N, stopped as loops N
  (CEMU_SMASH4_RB_SND_ORPHAN=120), playing now N`; one line each stopped (200 a session at most): `[rb] 0167: a looping sound a rollback
  left playing stopped: sound 0x... (player 0x..., voice 0x...), made at frame F, not started again by the corrected timeline of the
  batch back to frame P (to K), still playing at frame F'`.
- **Only the game can confirm:** that Diddy's Rocketbarrel charge / flight loops and the loose barrels' whirl stop with the move (charge
  -> launch -> cancel / hit / the barrels exploding) across rollbacks, and how often `stopped as loops` fires in real matches (a
  mispredicted start of a loop: up to 2 s of it before the stop). **Left as it was:** a stop the first run made that the corrected
  timeline doesn't make leaves that loop silent (the 'kyof' was already sent); a take-back doesn't use up 0059's batch count of the
  allocation it skips, so a genuinely new start of the same size in that batch may still fail; a mispredicted one-shot over 2 s long that
  the corrected timeline doesn't make is cut at 2 s; voices made outside the two NU starts aren't tracked.

Checked here (0167):
- `rollback_store_test.cpp`, `TestLoops0167`: the bug as it was (LOOPS off: the re-run's start fails, the game's stop finds the slot
  empty, the loop plays on, the next use stacks a second); with 0167: the sync re-run takes the first run's voice back (the maker not
  called, the refcounts as without a rollback) and the game's stop ends it; a misprediction's loop orphaned and stopped at its 120th
  frame (one line, the counts), its one-shot left to end by itself; an ended one-shot not given back; a start a correction moved two
  frames still matched; two instances of a sound each keeping their own; a start before the restored point not taken; a voice whose
  serial changed (reused) not given; an orphan taken back by a later batch; ORPHAN=0; another thread's start; old records pruned; the
  install (the words checked, a changed word: not hooked). `TestLoopSettings0167`: the two settings.
- `check_gameplay_sites.py`: the 25 sites above, the same in both exes (1185 sites, none differ). The fresh-tree check: 29f2f1f with
  0101 - 0167 applied: `run_rollback_store_test.sh` (all passed), `run_net_mapping_test.sh`, `run_iroh_link_test.sh`,
  `tools/rollback/*_test.py` all pass; the bats' bracket check 0 ERROR.

### 0168: the With Friends probe (how far the game's own Online -> With Friends screens get offline; F5_probe.bat)

A probe for the choice between (a) making the game's real With Friends screens work over our link and (b) our own With
Friends-style room on the Online select (`docs/with-friends-piggyback.md` 10). It only logs: nothing is made to work, no NEX / Pia /
server is emulated, no online file is needed, and nothing reaches any server. Cemu runtime hooks and Cemu-side changes that apply only
while the probe is on; no rpx change.

- **The setting.** `CEMU_SMASH4_NET_FRIENDS_PROBE` = `1` (`on`, `log`; any other value is read as 1 and logged) / `2` (`login`) / unset
  or `0` / `off` (the default). It is read **from the environment only** (F5_probe.bat): Cemu's online mode is decided when an account
  loads, before the probe's settings file is read, and a value in `smash4_rollback.ini` is logged and ignored. Netplay isn't started
  with it: a `CEMU_SMASH4_NET` is logged (`CEMU_SMASH4_NET=... ignored: the With Friends probe ... runs without netplay`) and treated as
  off, so 0157 / 0164's Online redirect isn't placed and the Online press is the game's own (key 9, the root's state 0x2A,
  `WifiViewTopScene`). `CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT` (seconds, default 45, 5 to 600): the watchdog.
  `CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS` = `stop` (the default) / `run`: level 2's rule below.
- **The offline guard (Cemu's side, the whole run).** `ActiveSettings::IsOnlineEnabled()` returns false (so iosu_act gives no token
  and principal id 0, fpd's login doesn't reach a server, BOSS tasks fail, whatever online files or account Cemu has). The game's
  network calls are refused through `Smash4Probe::FriendsProbeDeny`: nsysnet `connect` (-1, ECONNRESET), `send` / `sendto` /
  `sendto_multi` (dropped, reported as sent), `gethostbyname` (NULL) / `getaddrinfo` (Cemu's host-not-found code), nlibcurl
  `curl_easy_perform` (6, couldn't resolve). Each is logged (the first 8 of each, then at powers of two) with a port, a host name or a
  size, never an address. Sockets are still made: nsysnet's paths for a missing socket stop in `assert_dbg` without returning.
- **The call trace (Cemu's side).** `PPCInterpreter_hleTraceSet(cb, prefixes)` (PPCState.h, PPCInterpreterHLE.cpp): while a callback is
  set, `PPCInterpreter_getHLECall` returns a thunk for each function whose registered name starts with a prefix. The interpreter and both
  recompilers call what it returns at once on the same thread; the thunk runs the function and then calls the callback with r3 - r6 as
  the call had them, the LR and the result in r3. Off (nullptr): the dispatch is as before. The probe traces `nn_act.`, `nn_fp.`,
  `nn_ac.`, `nsysnet.`, `nlibcurl.`: the first 6 calls of each function and then each new (caller, result), at most 80 lines a
  function and 4000 in all, a count at powers of two from 64. nn_act's `GetErrorCode` / nn_fp's `ResultToErrorCode` are decoded as the
  game shows the code (`102-1021`) and shown on screen; `IsApplicationConnected`, `GetConnectStatus` / `GetLastErrorCode`,
  `GetFriendList`'s count and the looked-up host names are decoded (`GetAssignedAddress`'s address isn't logged).
- **Hooks** (all words checked first: 49 code words and the 12 request APIs, the same in cross_f v288 and be400445,
  `check_gameplay_sites.py`'s 0168 sites; one differs: nothing hooked, said on screen, Cemu still offline). Each emulates the instruction
  it replaces:

  | Site | Word | Logs |
  |---|---|---|
  | 0x0218ABDC | `li r4, 9` (38800009) | the main menu's Online press (the key stays 9); resets the run's ladder |
  | 0x02189EEC | `mflr r0` | MenuButtonSequenceScene's init: back at the main menu after a press: the summary (log, screen, `smash4_friends_probe.txt`) |
  | 0x033B9F18 / 0x033BA034 | `mflr r0` | a sequence's scene push / change: the request's name (r4 +8), the sequence (r3), the caller |
  | 0x033A8EFC | `lwz r12, 0x70(r29)` (819D0070) | the lib::net task step 0x033A8E9C, before a task's start: its name (+4), vtable; level 2 may skip the start (to 0x033A8F0C) |
  | 0x033A8F30 | `lwz r12, 0x70(r29)` | before its update: the Login task's state (+0x78) and type (+0x7C), NEX's login state (NetSystem [0x104292EC] +0x108); the watchdog; a forced result (r3, to 0x033A8F44) |
  | 0x033A8F4C / 0x033A8F60 / 0x033A8F74 | `li r10, 4 / 5 / 3` | the task's result 1 / 2 / 3, its updates and time, on 2 its error info +0x44 - +0x57 |
  | 0x0338B8B4 ... 0x0338C8E8 (12) | `stwu r1, -N(r1)` | the request APIs: Login (x2), Logout, InetStart, TerminateStart, Search, Referee, Matching A / B / C, Cleanup, Update, with the caller and r3 - r6 |
  | 0x02A5E100 | `mflr r0` | the popup manager's show: the popup (r4), r5 - r7, the event before it |
  | 0x02179644 | `lwz r11, 0x8c(r31)` (817F008C) | the net sequences' phase dispatch: each phase change, the sequence's scenes (+0xB4 / +0xB8; With Friends: WifiViewFriendListScene / CharacterSelectFriendScene) |

  At each event (and each second in a net sequence) NETROOM ([0x102F711C], 0x137D0 bytes: the online byte +0x137B3, the station table
  +0x48, the four station records R + 4 + i * 0x3A18 with R = +0x2E00 (+4 state, +0x138 ready mask), the slot maps R + 0xE867 / R +
  0xE86B, R + 0xED14, a hash of the rest), the session object ([0x104292F0] +0) and NEX's login state are compared with the last scan:
  one line naming what changed (`station record 1 touched: state 2 (present), ready 0x...`), 400 at most.
- **Level 1** changes nothing of the game's but **the watchdog**: a task still running after the timeout ends with result 2 (its update
  not run), so the game takes its own error path (its popup, then back) instead of waiting. **Level 2** adds **T1** (0x033AA7E0
  `beq 0x33aa97c` 4182019C -> `b` 4800019C: a Login request succeeds once nn_ac is connected, nn_fp's and NEX's logins skipped) and,
  while NEX isn't logged in, **no other task runs**: Logout / TaskCleanup / TerminateStart end with 1 (nothing to tear down), every other
  one with 2 (logged and shown: `stopped at the task TaskMatching (level 2: NEX not logged in, the task not run)`), so no NEX / Pia
  object that was never made is used. `..._TASKS=run` lets them run (the watchdog only: a riskier pass).
- **It never hangs:** every task has the watchdog, every stop goes through the game's own error path back to the main menu (or leaves
  the game's error popup), and the screen says where it stopped (`Friends probe: stopped at ...`, then `Friends probe: back at the main
  menu: got as far as ...; stopped at ...`). The ladder: the Online press, the Online menu (WifiViewTopScene), the Login task / the
  Online menus, the Login task's success, a net sequence, the friend list, a matching request, the friend character select, the stage
  select, the waiting stage, the battle.
- **Logs** (`smash4_probe.log`, all `[fp] 0168`): the install line (`the With Friends probe, level N (...): ... N hooks placed`), `the
  main menu's Online press`, `scene push / change`, `lib::net request`, `task ... starts / state / ended`, `popup N shown`, `net sequence
  ... phase`, `the room state at ...`, `call ...`, `... refused (the probe's offline guard ...)`, `got as far as`, `STOPPED at`, `back at
  the main menu`, `the traced calls so far`. `smash4_friends_probe.txt`: the level, how far, where it stopped, the last error code, the
  scenes since the press, the counts. `docs/with-friends-piggyback.md` 10 says which question each line answers. The hello's
  `patches=0101-0168`.

Checked here (0168):
- `rollback_store_test.cpp`, `TestFriendsProbe0168`: the setting (off by default; 1 / on / log, 2 / login, a bad value 1, 0 / off; the
  settings file's value logged and not taken; the first call's own read of the environment; TASKS run / stop / a bad value; TIMEOUT
  clamped); CEMU_SMASH4_NET=online ignored with the probe on (no session kind, no room, the Online entry the game's) and netplay's again
  with it off; the offline guard on / off; the install (a changed word: nothing hooked, the trace still set, said; level 1: 23 hooks, no
  T1; level 2: T1); each handler's emulation (the key 9, the mflr / lwz / li / stwu replaced, the IPs); the Login task's state lines;
  the game's own error with its info and the stop on screen; 102-1021 decoded from a traced GetErrorCode; the trace's rate limit; the
  watchdog's forced 2; a popup; the With Friends phases, the touched station record named (and only it); the main menu's summary (screen,
  file, the traced calls); level 2's TaskMatching stopped, TaskCleanup skipped with 1, Login and a task with NEX logged in run,
  TASKS=run; off again (the trace cleared).
- `check_gameplay_sites.py`: the 61 sites above (1246 sites, none differ in either exe). The fresh-tree check: 29f2f1f with 0101 - 0168
  applied: `run_rollback_store_test.sh` (all passed), `run_net_mapping_test.sh`, `run_iroh_link_test.sh`, `tools/rollback/*_test.py` all
  pass; the bats' bracket check (F5_probe.bat included) 0 ERROR. The Cemu-side files are only syntax-checked here (PPCInterpreterHLE.cpp
  and nsysnet.cpp whole, nlibcurl.cpp's and ActiveSettings.cpp's changed lines: their other headers aren't here); the Actions build compiles them.

### Build record: 0164 - 0168 (one build)

Built with MSVC on Actions (0164 the room at the Online press, 0165 transformations on the same frame, 0166 the select's places' pads,
0167 looping sounds across rollbacks, 0168 the With Friends probe; held locally and pushed together, as the user asked): run 48849908842
(started by the push of commit 816ec72; every step passed), artifacts 16558929118 (`cemu-smash4-windows-x64`, sha256
`5c7c793c7938286314e48f95c571bff75efeb32aadc4b9b38eba8b7755cc44e3`) and 16559067639 (`cemu-smash4-friend-kit-windows-x64`, sha256
`8949209574e5340c2ed89b6f7dca097fe97e318cdde66ce8b3639a006fd52c48`; the kit zip sent, `cemu-smash4-0168-friend-kit-F5.zip`, sha1
`6134faac6ab114a53dc603db3b42fecc757aed7f`). Checked: `patches-applied.txt` ends with `0168-smash4-net-friends-probe.patch` (68
patches), `built-from-commit.txt` says 816ec72; the kit's F2, F3, F4 (F4.bat, F4_host, F4_join) and F5_probe bats the same as the
repo's, its guide the repo's; the kit's and the main zip's Cemu.exe the same (sha1 `0b93312bd9ed934c926e6b44694821bdc4768b6e`,
39 MB), carrying the hello's `0101-0168`, `CEMU_SMASH4_NET_ROOM_CANCEL`, `CEMU_SMASH4_TRANSFORM_WAIT_MS`, `CEMU_SMASH4_NET_PLACE_PADS`,
`CEMU_SMASH4_RB_SND_LOOPS`, `CEMU_SMASH4_NET_FRIENDS_PROBE` and the iroh library. Checked on a fresh tree (29f2f1f + 0101 - 0168): the
store test, the net mapping test and the iroh link test pass; the site checks 0 of 1246 differ on cross_f v288 and on be400445; the
Python tests ok; the bats' bracket check 0 ERROR (94 bats). Each patch's words read by hand in both exes (0164: 0x0218ABDC,
0x0218BA8C - 94, 0x0218ABB0 - B8; 0165: 0x02E44C90, 0x02E461D0 and the callers; 0166: the select init, bind, join scan, D init and
battle writer sites; 0167: the two NU starts' makers 0x03672398 / 0x036724C4, the voice allocation 0x03677FE8, the 'stop' tag;
0168: the Online press, the scene push / change, the task step / results, the 12 request APIs, T1 0x033AA7E0).

### 0169: the With Friends probe installed with determinism off (F5_probe.bat's run)

Run 104's F5 / F5L2 logs (the user's two probe passes, 2026-12-11) had no `[fp]` line at all, no hook and no
`smash4_friends_probe.txt`: 0168's `RbFpInstall` (and its settings, `RbNetReadSettings`) were only reached from `Rb_Install`, which
`InstallDeterminism` calls only with determinism on, and F5_probe.bat runs without determinism or netplay. 0168's tests called
`RbFpInstall` directly, so they didn't see it. The game showed its own `102-1021` (ErrEula) at the Online press in both passes (pass
2's login trick T1 wasn't written either). Fix: `InstallDeterminism`'s "off" branch reads the netplay settings and installs the probe
when `CEMU_SMASH4_NET_FRIENDS_PROBE` is on (`[fp] 0169: the With Friends probe installed with determinism off`); with it off, nothing
changes. Cemu stayed offline in run 104 all the same (`IsOnlineEnabled` and the nsysnet / nlibcurl guards read the level themselves).
Hello string `0101-0169`. Test: `TestFriendsProbe0168`'s 0169 part goes through `InstallDeterminism` with determinism off (installed,
23 hooks, the trace set; with the probe off nothing installed).

### 0170: a cancelled Online press undoes the press (the screen stayed black after Cancel)

The user (0164 - 0168's build, Actions run 48849908842): "if a player cancels netplay on the online screen the screen stays black".
No log yet; the cause is read from the game's code (cross_f v288 and be400445, the same words), not seen in a log.

- **What the Online press does before 0164's hook.** The main menu's page update (0x029ABDF0, its page class's vt +0x5C) acts on its
  button controller's decision ([page +0x228] +0x48; the decided state 0x0299FB8C sets it every frame, so it stays) one of two ways:
  a button the menu data marks as leaving the scene (0x029ABE5C `bl 0x299f51c`; Online: its key 9 ends the sequence) starts the
  **screen fade to black** (0x029ABE78 / 0x029ABE7C `bl 0x3023b18` on the fade object [0x102F704C]: +8 the way, 1 out; +0 its done byte)
  and leaves the controller as it is; any other button (Smash: a page change) sends the page's buttons out instead (0x029ABE88 - 0x029ABE98,
  its vt +0xDC(0): 0x03099F30, the controller's state +0x20 = 4). The result (+0x138, 4 Online, 0x029ABEBC) reaches 0x0218AAA0 in the
  same frame, so 0164's hook holds the press with the fade just started (the frozen menu is the last frame drawn).
- **Why the screen stayed black (cause, from the code).** 0164's Cancel went to the page change (0x0218BA8C, go to page 0) and nothing
  undid the fade: the only fade in for the main menu is its own start (0x029ACE30 - 0x029ACE38 `bl 0x3023acc` in the sequence's first
  page), which a page change doesn't run. The fade ran on to black and stayed there while the menu under it came back. Two more defects
  under the black: the controller's kept decision (0x029ABE18 `cmpwi r12, 3`, 0x029ABE38 `cmpwi r11, 1`) would choose Online again the
  first frame the fade isn't out, and page 0 -> page 0 made page 0 the page going out as well as the page shown (0x029AD098 `stw r12,
  0x8c(r31)`; 0x029AD330 updates the going-out page until its controller is gone: twice a frame). The fade way is the one a black screen
  fits; which button takes it is the menu data's (0x0299F51C reads it), not read here: the new log line at the press says it (below).
- **The fix.** On Cancel (the game thread, still in the held press's frame of 0x0218AAA0, r31 the sequence), through `PPCCoreCallback`:
  - menu (default): page 0 **restarted in place**, 0x029AB9B8 (what the sequence runs for each page it shows, 0x029AD090, and how another
    scene restarts its own page, 0x0217ED18: +0x138 = 0, vt +0xDC(1): the old controller deleted at 0x029ABF80, a new one at 0x029ABFEC,
    the buttons in), then the **fade undone**, 0x03023ACC (in, at the press's speed 2; nothing when it isn't out), and the press resumes
    at **0x0218ABE8** (0x0218AAA0's epilogue after the Online case's `bl 0x29acfc0`): no key, no page change, the going-out page untouched.
    The page is the sequence's own getter's (0x029ACC74 with +0x90, the page shown).
  - `CEMU_SMASH4_NET_ROOM_CANCEL=smash`: page 0's buttons sent out (its vt +0xDC(0), what the Smash button's own press does, only when the
    press took the fade way), the fade undone, then 0164's 0x0218ABB0 (the Smash page).
  - Cemu stopping while the press waits: 0164's back-out, no game calls. No page object (+0x90 -1): the fade undone, 0164's page change.
    The 74 words (`s_rmUndoWords`) not as read: 0164's cancel, said at the install.
  - A later Online press: the new controller decides again and the fade goes out again from "in": the same hold (test 3 below).
- Logs: at the install `[net] 0170: a cancelled Online press undoes the press: the press's fade to black undone (0x03023ACC) and page 0
  restarted in place (0x029AB9B8), no page change (74 code words the same)`; at each held press `[net] 0170: at the Online press N: the
  screen fade out (to black) (+8 1, done 0)` (the fade way: the cause confirmed; `in` would mean the buttons-out way); at a Cancel **the
  path taken**: `[net] 0170: the cancel's path: menu: page 0 restarted in place (...); the press's fade to black undone (...); resumed at
  0x0218abe8 (...) (before: the screen fade out (to black) (+8 1, done 0); the page shown 0 (+0x90; +0x8C -1), its button controller's state
  3, decided; after: the screen fade in (+8 0, done 0); ..., its button controller's state 0)`, or `... smash: page 0's buttons sent out
  ...`, `... menu without a page object ...`, `... Cemu stopping: 0164's ...`, `... 0164's (... the screen may stay black): this exe's
  code isn't the one read`; 0164's cancel line then names the resume (`0x0218abe8, 0x0218AAA0's own code: its epilogue, page 0 restarted
  in place (0170)`).
- The hello's `patches=0101-0170`.

Checked here (0170):
- `rollback_store_test.cpp`, `TestRoom0170`: a model of the press's frame (the page with its controller decided, the fade out, or the
  controller's state 4 when the press didn't fade) and of the game functions the undo calls (the getter, the page start's vt +0xDC(1), vt
  +0xDC(0), the fade in) on that memory: 0164's cancel (the words not as read) leaves the fade out; Cancel: the getter, the page start (a
  new controller), the fade in, in that order, PC 0x0218ABE8, the key not posted, no page change, the next frame's update not pressing
  Online again (with the fade only undone it would: why the restart); a later press, Host picked, connected: on to the select; a press
  that didn't fade; ROOM_CANCEL=smash (the buttons out, the fade in, 0x0218ABB0; the buttons not sent twice); no page object; Cemu
  stopping (no calls); a word changed at the install. `TestRoom0164` unchanged and passing (its hellos `0101-0170`).
- `check_gameplay_sites.py`: the 74 words (1320 sites, none differ in either exe).
- A fresh tree (29f2f1f + 0101 - 0171): `run_rollback_store_test.sh` (all passed), `run_net_mapping_test.sh`, `run_iroh_link_test.sh`,
  `tools/rollback/*_test.py`, `bat_paren_check.py` over the bats.

Not confirmed here (needs the game): the main menu back after a Cancel (a short fade from black, the buttons in, the cursor on Online),
which way the Online press takes (the new press line), the Smash page after a Cancel with `ROOM_CANCEL=smash`.

### 0171: the match link's hello sent again after 0164's relink (run 105: both ready, the match never started)

Run 105 (the user and the tester, two PCs, F4_host / F4_join, 0164 - 0168's build): both sides confirmed their fighters, saw the
other's "ready" ('L' 2), did their stage select and sent their pick, then held on a black screen: the host "holds for the other
player's pick", the guest "holds for the host's match set-up", both "the match link: nothing from the other side yet", and neither log
has 0148's "the other side's hello came" (run 103's 0163 log has it at the same point). Cause: 0164's `RbRoomRelink` opens the match
link again on the new room's channel and sets its hello; `MatchLink::Open` emptied the send queue but kept the hello's text, and
`SetHello` returns at once when the text is the one it has, so the hello was never queued again. With the role fixed by the bat
(F4_host / F4_join) the text is always the same, so neither side's hello went out; 0148 builds nothing until it has the other side's
hello. The lobby's 'L' messages are queued afresh, which is why "ready" still got through. Fix: both `MatchLink::Open` overloads clear
the hello too. Test: `TestRelinkHello` in `iroh_link_test.cpp` (two links over the in-memory mux opened three times with the same
hellos: both through and acknowledged each time, a pick after) fails twice without the fix (rounds 2 and 3) and passes with it. Only
Smash4Net.cpp; the hello string isn't changed.

### Build record: 0169 - 0171 (one build)

Built with MSVC on Actions (0169 the probe without determinism, 0170 the cancelled Online press's black screen, 0171 the match link's
hello after a relink): run 48860344185 (started by the push of commit 99ab2ba; every step passed), artifacts 16564436266
(`cemu-smash4-windows-x64`, sha256 `d16c32c82cd45bbce61c0c55b1fc63cfa5513d564a3691d6b7d3614ee4b4363b`) and 16564671124
(`cemu-smash4-friend-kit-windows-x64`, sha256 `e1ea5752e0ddc38085cf4782ec873976ceb444038738c46d81cf8cb39b665d55`; the kit zip sent,
`cemu-smash4-0171-friend-kit-F5.zip`, sha1 `8206c3dc88af89f69f234fc3a1b7b78400d90498`). Checked: `patches-applied.txt` ends with
`0171-smash4-net-relink-hello.patch` (71 patches), `built-from-commit.txt` says 99ab2ba; the kit's F2 - F5 bats and guide the repo's;
the kit's and the main zip's Cemu.exe the same (sha1 `349e8611ccf80551a9639d2c6c3d6fbc10e72a73`), carrying the hello's `0101-0170`
(0171 doesn't change it), `[fp] 0169`, `0170: the cancel's path` and the iroh library. Checked on a fresh tree (29f2f1f + 0101 - 0171):
the store test, the net mapping test and the iroh link test (with 0171's relink test) pass; the site checks 0 of 1320 differ on cross_f
v288 and on be400445; the Python tests ok; the bats' bracket check 0 ERROR. 0170's words read by hand in both exes (the page update's
fade / send-out branches 0x029ABE5C - 0x029ABEBC, the menu's fade-in 0x029ACE30 - 38, the decision 0x0299FB8C / 90, the page restart
0x029AB9B8 and its callers, the fade-in 0x03023ACC, the resume 0x0218ABE8).

### 0172: the With Friends probe's pass 3 (past where pass 2 stopped; a made-up profile and a made-up friend; F5_probe.bat 3)

Run 106's pass 2 stopped in `WifiViewTopScene` ("loading" for ever) after the probe ended `TaskConfig` and `TaskProfile` with result
2. **Why it hung (cause, from the code):** a lib::net task's result reaches the game's handler through the delegate caller 0x033A8DFC
(called each frame from 0x0339C29C), which passes r5 = the task's result getter (vtable +0x34: `lwz r3, 0x74(r3); blr`, the task's
+0x74, which a task's own update writes). 0168 put the result in r3 at the task step's read (0x033A8F44) only, so +0x74 stayed 0:
TaskProfile's delegate 0x022BF26C took 0 (not 1, 2 or 3: the scene's +0x154 left at 3) and the scene's step 0x022BE278 waited on it
for ever; TaskConfig's handler 0x02A336DC took 0 as a success. Levels 1 / 2 are left as they were (the brief: as before).

Level 3 (`CEMU_SMASH4_NET_FRIENDS_PROBE=3`, also `tasks` / `fake`; the environment only, as 0168) is level 2 (T1, Cemu offline, every
nsysnet / nlibcurl call refused and logged, nothing contacted, no online files, no netplay) plus:
- **Each task gets a result the game's code reads as the offline console's own outcome, written where the game reads it** (+0x74, once
  the getter reads as `lwz r3, 0x74(r3); blr`; otherwise said and not written), or a **stop** where a success would leave a NEX / Pia
  object unmade. Its start and update are not run (no NEX / Pia object is touched). From each task's code (docs/with-friends-piggyback.md 11):
  - `TaskConfig` 2: its update needs the NEX client (0x02A2CAE4 is 0 without one); its handler 0x02A336DC only clears GameNet +2 on
    2 / 3 (the built-in settings kept, the holder 0x1048C490 not marked received); the scene doesn't wait for it.
  - `TaskProfile` 2: the scene's delegate 0x022BF26C sets +0x154 = 2, and 0x022BE278 goes on to 0x022BE32C (1 would also write the
    local save: 0x0300B404 / 0x030C73F0 / 0x030C6568).
  - `TaskWFP` 2: its handler 0x02A33778 clears GameNet +3 (0x022BE38C's wait) and parses only on 1; the friends' one's callback
    0x022BF298 sets +0x158 = 2 (0x022BE798 goes on).
  - `TaskReport` 2: its handler 0x02A338D0 keeps the result at GameNet +0x38 (0x022BE81C waits for it to be nonzero).
  - `TaskCommunity` / `TaskReplay` / `TaskShared` / `TaskTournament` 2 (their handlers not read: the game's error path); a task the
    table doesn't name: 2, said. Teardowns (`Logout`, `TaskCleanup`, `TerminateStart`): 1.
  - **Stopped** (2, said on screen and in the summary): `InetStart` (Pia's transport start: 0x033AA144 calls the game's Pia wrapper
    0x0345E2F0 - 0x0345E700 on NetSystem +0xF4), `TaskMatching` (Create Room / Join: a gathering and a Pia session never made),
    `Search`, `Referee`, `Update`, `DataStore`. `Login` runs (T1). `CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS=run`: every task runs.
- **This player's made-up profile** (Cemu's nn_act, iosu_act's `FillAccountData`): the principal id `0x7Exxxxxx` from a random value kept
  in `smash4_net_fake_id.txt` next to Cemu's settings (made once; never an account's), the account id `npxxxxxx` from it, and
  `CEMU_SMASH4_NET_NAME` as the screen name when it is set (else the account's own Mii name, `Player` if it has none; the Mii data
  itself is left). The account stays an offline one. nn_fp's GetMyPrincipalId / GetMyAccountId / GetMyScreenName read them from nn_act.
  Made so a later step can give each player their own (the id file is per PC) and swap the made-up friend for the other player's.
- **A made-up friend** (Cemu's nn_fp, iosu_fpd, while it has no friend server session): principal id `0x7FF00001`, account id
  `NetplayFriend`, name `Net friend`, relationship 3, online, in this game (joinGameId = lib::net +0x24, the id 0x023A7770 sets;
  0x10110E00 when lib::net isn't made yet), joinGameMode 1, its own host, gathering 0x7FF0A001, appSpecificData {1, 0, 0, 0, 1, 0 ...}:
  the presence the With Friends list's classifier 0x029CED14 reads as status 0 (a room to join; inferred from the code) and Cemu's
  IsJoinable accepts (matchmakeType 1). Its Mii: a copy of this player's, renamed, its CRC re-made (left as it was if the CRC isn't the
  one expected). GetFriendList / GetFriendListAll / GetFriendListEx / GetFriendPresence / GetFriendRelationship / GetFriendAccountId /
  GetFriendScreenName / GetFriendMii / GetBasicInfoAsync give it; IsOnline says 1; UpdateGameMode (the game's own room presence) is
  accepted, logged and sent nowhere.
- Three more hooks: the root sequence's update (0x02C876F8 `mr r31, r3`, each frame: its state +0x8C, WifiViewTopScene's step +0x150
  named, the stall guard), WifiViewTopScene's login step's NETROOM read (0x022BDDC0 `bl 0x29ee2a4`: the scene taken; the stall guard's
  exit) and lib::net's task queue (0x033AC4D0 `addi r3, r3, 8`: every task requested and the request's call, e.g. `task TaskConfig
  (...) requested by 0x02a30700 (0x02A30504 (TaskConfig))`).
- **The stall guard** (`CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE`, 30 s, 5 - 600): no scene change, task event, popup, request, phase, root
  state or scene step for that long after the Online press **while something is pending** (a task running, or WifiViewTopScene's step
  one of its read init-chain waits): (1) a running task ends with 2 and its handler is given 2 (the game's own error path; proven through
  0x033A8DFC); else (2) the scene's step goes back to its login step 0x022BDDA4 and that step's NETROOM read gives 2 once: **the game's
  own login error exit** (0x022BDE04 - 0x022BDE38: NETROOM's teardown 0x022BCD74, `0x030CB500([scene], 1)`, the step 0x022BDE54); the
  root's state 0x2A takes a child result 1 to the main menu (0x02C87AC0 - 0x02C87ACC -> 0x02C87E98). That exit brought pass 1 back to
  the main menu from the login step; from a later step (after the scene already gave its parent the result 2 at 0x022BDDDC, and with
  the scene's parent not proven to be the root) it is not proven: the log says whether the main menu came back (`back at the main menu: the stall guard's exit ... came back`); else (3)
  "no safe exit proven: quit Cemu", said. Idle with nothing pending (the player on the friend list) is only said.
- Logs: `[fp] 0172: pass 3 (56 more code words checked ...)` with the made-up profile at the install; `[fp] 0172 +s: task X (...)
  requested by ...`, `... starts; ...; pass 3: given the result 2: <why>` / `STOPPED with 2`, `... the probe's result 2 (its update not
  run); +0x74 = 2 (its getter ...)`, `the root sequence ...: state 0x2a -> 4`, `WifiViewTopScene ...: step 0x022be278 (TaskProfile's
  result wait ...) (+0x154 ..., GameNet +2 / +3 / +0x38)`, `Cemu's nn_fp GetFriendPresence faked: ...`, `STALLED at ...`, `idle at ...`.
  The summary (`smash4_friends_probe.txt`) adds "screens reached", the screen a stop happened on, and pass 3's lines (results given,
  what Cemu faked, the made-up profiles, the scene's last step, the stall guard).
- F5_probe.bat asks 1 / 2 / 3; pass 3's logs are `F5L3_*` in `F5L3_logs.zip`; its steps: Online, OK, With Friends, the friend list
  ("Net friend"), Create Room, back, Join "Net friend", OK on errors.
- Hello string `0101-0172`.

Checked here (0172):
- `rollback_store_test.cpp`, `TestFriendsProbe0172`: the setting (3 / tasks / fake; IDLE clamped); below level 3 no profile, friend or
  file; the id file made, read again (the same id), another player's file, a damaged one; `CEMU_SMASH4_NET_NAME`; UTF-8 -> UTF-16; the
  made-up friend's presence through a model of the classifier 0x029CED14 (status 0; offline 0xE; another game 0xC) and of Cemu's
  IsJoinable, the game's own id followed; the Mii renamed with its CRC-16 re-made (the CRC's check value), a bad CRC left; Cemu's side's
  rate-limited lines; the install (a pass-3 word changed: nothing hooked at level 3; level 2 doesn't read them; as read: 11 + 12 + 3
  hooks, T1); the press, the root's state, the scene taken at its login step (the call made); a request queued and its call found;
  every task's rule (given with +0x74, a getter not as read, the six stops, Login, TASKS=run); the stall guard (idle with nothing
  pending, a running task ended with +0x74 = 2, the scene's own error exit once, no safe exit, the scene gone); back at the main menu
  and the summary's lines; level 2 as before (no +0x74). `TestFriendsProbe0168` (levels 1 / 2) unchanged and passing; the hellos
  `0101-0172`.
- `check_gameplay_sites.py`: the 56 words (1376 sites, none differ in cross_f v288 or be400445).
- The Cemu-side files beyond Smash4Probe.cpp (`iosu_act.cpp`, `iosu_fpd.cpp`, `Smash4Probe.h`) only syntax-checked here (g++
  `-fsyntax-only` against the tree); their fakes are run only in the game.
- A fresh tree (29f2f1f + 0101 - 0172): `run_rollback_store_test.sh`, `run_net_mapping_test.sh`, `run_iroh_link_test.sh`,
  `tools/rollback/*_test.py`, `bat_paren_check.py` over the bats.

Not confirmed here (needs the game, pass 3's log): what follows TaskReport (WifiViewTopScene's steps 0x022BE878 on are not read), whether
the friend cache picks the made-up friend up (`nn_fp.GetFriendList` -> 1 friend at the boot or after), whether the With Friends list
shows it and what Create Room and Join request (Matching A / B / C; TaskMatching is stopped), which nn_act / nn_fp calls read the
made-up profile, and whether the stall guard's exit from a later step brings the main menu back.

### Build record: 0172 (the With Friends probe's pass 3)

Built with MSVC on Actions: run 48873365351 (started by the push of commit e24bd04; every step passed), artifacts 16569279363
(`cemu-smash4-windows-x64`, sha256 `cd17ee64fd8a9243468238eef2d9dc8b59e7ff01f4bd45bc44ca5640038d305d`) and 16568393795
(`cemu-smash4-friend-kit-windows-x64`, sha256 `8f55c97c45aebd3d2a25fc9e78955fe025ec167a5559f26d9c9f40805167105a`; the kit zip sent,
`cemu-smash4-0172-friend-kit-F5.zip`, sha1 `ebe9d16ba462e8699cbbeffa8863572113c087ec`). Checked: `patches-applied.txt` ends with
`0172-smash4-friends-probe-pass3.patch` (72 patches), `built-from-commit.txt` says e24bd04; the kit's F2 - F5 bats and guide the
repo's; the kit's and the main zip's Cemu.exe the same (sha1 `dee1e44de7e364ac784aaa85aff73606f514fea5`), carrying the hello's
`0101-0172`, `CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE`, `smash4_net_fake_id.txt` and the iroh library. Checked on a fresh tree (29f2f1f +
0101 - 0172): the store test, the net mapping test and the iroh link test pass; the site checks 0 of 1376 differ on cross_f v288 and on
be400445; the Python tests ok; the bats' bracket check 0 ERROR. 0172's words read by hand in both exes (the delegate caller 0x033A8DFC
and its call 0x0339C29C, TaskProfile's delegate 0x022BF26C, the scene's steps 0x022BDDA4 - 0x022BE278, the root update 0x02C876E4 /
0x02C87AC0 / 0x02C87ACC, 0x030CB500, the request sites and 0x0338B764, the friend cache 0x03384E88 / EC8 / EEC, the classifier
0x029CED14). The made-up account and friend (iosu_act.cpp / iosu_fpd.cpp) only act at level 3 (FriendsProbeLevel() >= 3); the
friend's name is "Net friend" (a Mii name's 10 characters).

### 0173: up to 4 players, stage 1: the net core (a mesh of 3 - 4 PCs over iroh, GekkoNet of N players, the host's match links to every guest)

The design for 1 - 4 players (one human per PC, the other slots CPUs or empty as the host sets them; free-for-all and teams) is
`docs/rollback-4p.md`: every place that assumes two players, what each becomes, the staged plan and its risks, the game-exe claims
marked proven / inferred. 0173 is stage 1, the core in `Smash4Net.cpp` / `.h`; **two players play exactly as before** (the 2-player
paths are untouched: every test of 0101 - 0172 passes unchanged) and the probe still plays two (stages 2 - 3: the select, the set-up
and the room window for more).
- **The mesh over iroh** (tools/iroh_spike: the library's mesh mode, backwards compatible: `s4i_set_max_peers`, `s4i_dial`,
  `s4i_peer_count`, `s4i_peer_status`, `s4i_send_to`, `s4i_recv_from`; `IrohRoom::Options::maxPeers` > 1; `PeerNet`): every PC opens
  its own room; the guests dial the host's code; the host (`Mesh`) gives slots 1 - 3 in join order and sends each guest the roster
  (`'Y'`: the players, the room's id, its slot, the other guests' codes: never logged or shown); each guest reports its code and the
  slots it reaches (`'K'`); the later guest dials the earlier ones and says its slot on the mux's new channel 3 (`CH_MESH`, `S4MH`);
  ready when every PC reaches every other. A connection after the room is full is left alone; a guest gone before the room is ready
  frees its slot; a failed dial is tried again.
- **GekkoNet of N players** (`Config::peerMuxes` / `localSlot` / `leave`; `IsMesh`): the actors in slot order on every PC (handle =
  slot, a remote's address its slot + 1), a `Link` per remote player (`Link::Open(mux, .., peerId, name)`), the adapter routing by the
  address; the agreement on every link (`AgreeMesh`: a refusal names the player; `Game::AgreedAll` gets every hello; the recording's
  `[port1]` - `[portN]`); the hold for all (`HoldMesh`: every PC pings every other, the host decides one delay from the slowest
  connection and plans the start for everyone); the late input's side channel to and from every player; ping / stats per remote
  (the slowest one's for the pacing).
- **A desync names the player** ("GekkoNet found a desync with player N at frame F ...", `Game::DesyncWith`). **A player who leaves
  mid-match:** `CEMU_SMASH4_NET_LEAVE=play` (the default) lets the others play on, its input neutral from the frame they agree on
  (`Game::PlayerLeft`, `Session::LeftMask`; the stall limit starts again at a leave); `end` ends every match. The PC that leaves sends
  GekkoNet's disconnect messages at once and takes nothing in meanwhile (else a peer's handshake connected it again and it claimed the
  others gone: found by the leave test, which failed now and then before the fix).
- **The host's match links to every guest** (`MatchHub`: each guest's hello and picks, one set-up posted to all and acknowledged by
  all); `Compare` / `MatchHelloCompare`: two guests both "join" when their `slot` keys differ, one slot on two PCs refused.
- The probe: `CEMU_SMASH4_NET_PLAYERS=2` (default) - 4 read and logged (more than 2: "the net core for 3 - 4 players ... the match is
  played by 2 PCs"), `CEMU_SMASH4_NET_LEAVE` read. Hello string `0101-0173`. No game-exe address added (the site check unchanged).
- UDP / Radmin (F2 / F3) stays two players (docs/rollback-4p.md: 3 - 6 addresses and port pairs by hand).
- The library's version string is now `smash4_iroh 0.1.0 (iroh 1.6.0; mesh)`. The workflow's iroh check looked for the old one, so
  the first build of 0173 - 0174 (run 48898625455) compiled and then failed that check; the check now names the mesh string.

Checked here (0173):
- `iroh_link_test.cpp`: rooms of 3 and 4 PCs over an in-memory net (`MemNet`, 2 % loss, 5 % reordering): slots in join order, the
  muxes, a fourth PC refused by a full room of three; the match link (every guest's hello and pick at the host, one 0x4B7-byte set-up
  acknowledged by all); GekkoNet battles of 3 and 4 players, 500 frames, with and without the simulated link (20 ms +- 8, 3 % lost):
  every PC the same states, every player's inputs, no desync; one of three leaving at frame 200 (the other two to frame 700, the same
  state at every frame, its input neutral); a desync of player 2 named by players 1 and 3; then three real iroh rooms in mesh mode
  through the local relay (connected, the match link, a battle of 400 frames, no code in any log line). The 2-player tests unchanged
  and passing; also with AddressSanitizer and UBSan (`RB_TEST_ASAN=1`).
- `net_mapping_test.cpp` `TestMesh0173`: the hello rules, the roster / report / mesh hello on the wire (round trips, bad ones refused).
- tools/iroh_spike `cargo test`: `mesh_of_three` and the earlier tests pass.
- A tree of 29f2f1f + 0101 - 0173: `run_rollback_store_test.sh` (the hellos `0101-0173`), `run_net_mapping_test.sh`,
  `run_iroh_link_test.sh`, `check_gameplay_sites.py` (0 of 1376 differ on cross_f v288 and be400445), `tools/rollback/*_test.py`,
  `bat_paren_check.py` over the bats.

Not done (stages 2 - 4, docs/rollback-4p.md): the probe's ports, stand-ins and select for 3 - 4 players, teams, the room window's list
and Start, tests in the game with 3 - 4 PCs.

### 0174: the probe's code check takes a call into a system library as Cemu's loader leaves it (run 109: pass 3 hooked nothing)

Run 109 (the 0172 kit, `F5_probe.bat` 1, 2 and 3 in turn on one PC): passes 1 and 2 went as in run 106 (pass 1: the Login task,
102-1021, back at the menu; pass 2: T1's login, then TaskConfig and TaskProfile stopped, the loading screen pass 3 is for). Pass 3
hooked **nothing**: "NOTHING HOOKED (0x03384ec8 is 0x48e10d63, expected 0x497f3681 (bl 0x4b78548: the friend cache, nn_fp's
GetFriendRelationship); 0x03384eec is 0x48e10d73, expected 0x497f364d ...)", so the Online press was the game's own (102-1021 again)
while Cemu's side of pass 3 (the made-up profile and friend) was still given.
- **Why:** 0172 checks those two calls into nn_fp, words read from the exe file. A call into a system library (an import) is a bl
  whose REL24 relocation points at the import; the import is out of a bl's reach from the game's code, so Cemu's loader
  (`RPLLoader_ApplySingleReloc`, `RPL_RELOC_REL24`) makes it an absolute `bla` to a far-jump trampoline in its own low memory
  (0x00E10D60 / 0x00E10D70 in run 109). What memory holds there is never the file's word. They are the only checked words of any
  patch at a relocation to an import (`tools/rollback/check_loaded_words.py`, below), which is why every other check passed.
- **The fix:** `RbWordAsLoaded`: the word-table check (`RbNgWordsOk`, every table that uses it) takes a bl read as a bla (the same
  link bit; the target is the loader's). The vanilla code has no absolute branch (be400445's 75 are in its added code from
  0x04B85CB8, none at a checked word), so a bla where a bl was read is that relocation; every other word must still be the same.
- **`tools/rollback/check_loaded_words.py cross_f.rpx ...`** (new): reads each exe's relocations to imports and lists every word a
  patch checks at one: a REL24 call is fine (0174); any other relocation (an address's halves, a pointer) is an ERROR. Both exes:
  the two 0172 calls, 0 ERROR.
- **The trace's friend count:** run 109's `nn_fp.GetFriendList ... -> 0x0: 0 friends` was the log's mistake: the count is on the
  caller's stack in Cemu's own area (0x0E206F20), and the trace read only MEM2. The game had the made-up friend: its next calls were
  GetFriendRelationship and GetFriendPresence for 0x7FF00001, both answered. 0174 reads any mapped address there.
- Hello string unchanged (`0101-0173`): 0174 touches only the probe.

Checked here (0174):
- `rollback_store_test.cpp` `TestFriendsProbe0172`: the two calls written as run 109 read them (bla 0x00E10D60 / 0x00E10D70), level 3
  installs every hook; `RbWordAsLoaded` takes a bl read as a bla and refuses a plain branch, a bl to another place, another
  instruction and a bla where something else was read. **Without the fix the test fails as run 109 did** (NOTHING HOOKED, no hook).
  The trace of a GetFriendList whose count is at 0x0E206F20: "1 friends".
- A fresh tree of 29f2f1f + 0101 - 0174: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1376 differ),
  `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (94 bats, 0 ERROR).

### Build record: 0173 - 0174 (one build; the kit for pass 3 again)

- Actions run 48898625455 (ceddbe0): compiled, then failed the iroh check (the library's version text changed in 0173; fixed in
  6e3b5b8). Run 48901195638 (6e3b5b8): success.
- Kit artifact 16584022993 (sha256 13a30ac1...); main artifact 16584787694 (sha256 fabe2e45...). Cemu.exe sha1 a983facb... in both.
- built-from-commit 6e3b5b8; patches-applied ends with 0174; the F2 / F3 / F4 / F5_probe bats and the guide match the repo; the exe
  carries `smash4_iroh 0.1.0 (iroh 1.6.0; mesh)`, the hello `0101-0173`, `CEMU_SMASH4_NET_PLAYERS` / `CEMU_SMASH4_NET_LEAVE`.
- 0x03384EC8 / 0x03384EEC / 0x03384EF0 / 0x033852A8 read the same in cross_f v288 and be400445.
- Sent as `cemu-smash4-0174-friend-kit-F5.zip` (sha1 e71ce7f0...), for `F5_probe.bat` 3.

### 0175: pass 3 reads the game's code and Cemu's stacks, and watches every frame (run 111: the Online menu waited for good)

Run 111 (the 0174 kit, `F5_probe.bat` 3, one PC): pass 3 hooked (26 hooks, 56 more words) and the made-up profile and friend were
given. After the Online press: T1's login, then TaskConfig and TaskProfile (twice) given the result 2, then nothing for 100 s (the
loading screen; frames kept running, `nn_ac.IsApplicationConnected` polled ~10 a second from 0x033846AC). Two faults:
- **The result never reached the game.** `RbFp3SetResult` writes +0x74 only when the task's result getter (vtable +0x34) reads as
  `lwz r3, 0x74(r3); blr`. TaskConfig's getter 0x02A451F0 and TaskProfile's 0x02A4557C are exactly that in both exes, but the probe's
  reader (`RbFpRead32`) only read MEM2, so code (0x02xxxxxx) read as 0: "isn't lwz r3, 0x74(r3); blr: +0x74 not written". The scene
  kept waiting for +0x154 != 3. The same reader missed the request's call site on the stack (Cemu's own area 0x0E000000) and the
  traced calls' out values (0174's friend count). **Fix:** `RbFpRead32` / `RbFpRead8` read any address Cemu maps
  (`memory_isAddressRangeAccessible`).
- **The stall guard never looked.** It ran only from the root sequence's update (0x02C876F8), which runs while the root changes state
  (run 111: its last line at the Online press), so WifiViewTopScene's steps weren't logged either. **Fix:** `FriendsProbeFrame`, from
  `OnPadRead`'s channel 0 (each frame): the step watch (`RbFp3Watch`, shared with the root's update) and the guard. The summary adds
  "pass 3 (0175): frames watched since the press N; WifiViewTopScene's steps seen N".
- Hello string unchanged (`0101-0173`): 0175 touches only the probe.

Checked here (0175):
- `rollback_store_test.cpp` `TestFriendsProbe0172` with the getter at 0x02A451F0 (its place in the game) and the stack at 0x0E20F000:
  +0x74 written, the request's site found; WifiViewTopScene's step seen from `OnPadRead(0)` (not from channel 1) and its next step the
  next frame; the stall guard's "nothing pending" and its login-step exit from a frame; the summary's 0175 line. **Against the 0174
  probe the same test fails as run 111 did** (+0x74 not written, no site, no step seen).
- A fresh tree of 29f2f1f + 0101 - 0175: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1376 differ),
  `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (94 bats, 0 ERROR).

### Build record: 0175 (the kit for pass 3, third try)

- Actions run 48905293197 (d9c255e): success. Kit artifact 16586976218 (sha256 2ba58e5a...); main artifact 16587046128 (sha256
  62fe1187...). Cemu.exe sha1 cea3f94b... in both.
- built-from-commit d9c255e; patches-applied ends with 0175; the F2 / F3 / F4 / F5_probe bats and the guide match the repo; the exe
  carries 0175's summary line ("frames watched since the press"), the mesh library and the hello `0101-0173`.
- 0x02A451F0 / 0x02A4557C (`lwz r3, 0x74(r3); blr`) and 0x033846AC read the same in cross_f v288 and be400445.
- Sent as `cemu-smash4-0175-friend-kit-F5.zip` (sha1 3970d28b...), for `F5_probe.bat` 3.

### 0176: the With Friends probe's pass 4: InetStart given 1, the Pia wrapper and NetSystem +0xF0 logged and guarded (run 113)

Run 113 (the 0175 kit, `F5_probe.bat` 3, three tries, the same each time): pass 3 went through WifiViewTopScene's whole init chain
and the Online menu; With Friends pushed `MeleeFriendSequenceScene` (from 0x02C887CC) and `WifiViewFriendListScene` (the made-up
friend's Mii and name read); the list asked for `InetStart` (0x0338BBDC from 0x029D9258), pass 3 stopped it with 2 (its rule), and the
game took its error path: popup 3 (from 0x02ABB1D8), Cleanup and TerminateStart (given 1), popup 1 (from 0x02177C78),
`MenuButtonSequenceScene`. And the probe said "back at the main menu" at +16.0, when WifiViewTopScene's result 2 took the root
(0x115F0AC8) to the Online menu, which is `MenuButtonSequenceScene` too: that cleared pass 3's scene, so the summary's
"WifiViewTopScene's last step: (the scene not seen)" and "back at the main menu: 1" were wrong.

What was read (cross_f v288 and be400445; all 96 + 10 words and the 13 vtable slots the same in both; docs/with-friends-piggyback.md
12 has the full reading):
- **InetStart's start 0x033AA144** sets up Pia on the Pia manager `[NetSystem +0xF4]`: 0x03397018 (-> 0x0345E260, the library), the
  game's Pia wrapper 0x0345E2F0 / 0x0345E340 / 0x0345E518 / 0x0345E6A0 / 0x0345E700, `[0x103408D8]`, 0x03394D20, the backend's
  vtable +0x24, 0x033934BC: it makes Pia's NexFacade (`[0x104501F8]`) and transport (`[0x10450294]`). Its update 0x033AA24C calls
  `[NetSystem +0xF0]`'s vtable (0x1019B0F8 at +0x5C) +0x1C, then +0x24. Proven.
- **Its requester and handler.** The room controller (NETROOM +0x132C8) requests kind 1 through 0x029D8EE8 (+0x44C = 0, NETROOM
  +0x137B0 = 1) with the delegate 0x029DBE68; on **1** that handler writes NETROOM +0x1379C = 2 (0x029EE0DC), +0x137B0 = 0 and the
  controller's +0x44C = 1; on **2** NETROOM's error 0x029EB9D0 (run 113's popup and teardown). So the game's handler writes all the
  state its next step reads: **no extra state is needed** (proven). The controller then stays in its state 0 until a Join (+0x3E8,
  0x029DAD74 -> kind 6) or Create Room (+0x344, 0x029DACE0 -> kind 2) or its Search countdown (kind 4), each a NEX task pass 3 stops
  (read; which button takes which, inferred, is what the run shows). The friend list's state 1 doesn't wait for InetStart (0x022957C0:
  its list, state 2).
- **The Pia wrapper** 0x0345E260 - 0x0345E944 (13 functions; r3 the Pia manager, 0x4C bytes, ctor 0x0345DF14, made at lib::net's init
  with NetSystem +0xF0, 0x03396EF0) is called only by `bl`: InetStart's start, TaskMatching's helpers, Cleanup's update, +0xF0's +0x4C.
  Four have a failure return of their own (0x0345E518, 0x0345E7D0, 0x0345E83C, 0x0345E944: 0), as do +0xF0's +0x1C, +0x3C, +0x4C and
  +0x5C (0); the others return 1 or nothing.
- **The main menu vs the Online menu.** The root's state enter 0x02C881D4 (r31 the root) changes to `MenuButtonSequenceScene` for its
  states 1 - 0x22 (0x02C84170; the change at 0x02C88288, r31 still the root at 0x033BA034's entry); the main menu is the state 2
  (0x02C87E98, WifiViewTopScene's result 1), the Online menu the state 4 (0x02C87AD0 - 0x02C87B04, its result 2).

What 0176 does (`CEMU_SMASH4_NET_FRIENDS_PROBE=4` / `inet` / `pia`; levels 1 - 3 as before, except the menu fix at level 3):
- **Pass 4 = pass 3 + InetStart given 1**: its start and update not run, +0x74 = 1 (its getter 0x033AA334). Nothing else written,
  nothing started: Cemu stays offline, the game's network calls are still refused, no Pia / NEX object is made or faked.
  TaskMatching / Search / Referee / Update / DataStore stay stopped with 2.
- **27 hooks, all or none**: the 13 Pia wrapper entries and the 13 +0xF0 methods (`fp4Pia` / `fp4Net`, the displaced `mflr r0` /
  `stwu r1` / `li r3, 0` run by `RunDisplacedDet`) and the handler 0x029DBE68 (`fp4Handler`); 70 more words (the request, the handler,
  the controller's reads, InetStart's calls, NetSystem's stores, every failure exit a guard returns) and the 13 vtable slots checked
  at the install (`RbNgWordsOk`, so 0174's `bla` words pass). One not as read: none of pass 4 placed, InetStart stopped as pass 3, said.
- **Each call logged**: the function, its caller (LR - 4), r3 - r6, r3 mapped / null / unmapped (and whether it is NetSystem +0xF0
  or the Pia manager), Pia's three singletons; the first 8 calls per function, then the 16th, 32nd, ... (a guarded one up to 64).
  **Guarded**: a function with a failure return of its own, called with an object it reads null or unmapped (`RbFpRead32` /
  `memory_isAddressRangeAccessible`), returns that value (0) to its caller at once: "GUARDED (the session [0x10450290] 0x00000000
  null): returns 0 (0x0345E80C - 0x0345E824: ...)". A function without one runs, said ("UNGUARDED, it runs: ... (no failure return of
  its own: ...)"): the probe doesn't invent a return the game never gives.
- **The room controller** (+0x444 / +0x44C / +0x451 / +0x344 / +0x3E8 / +0x441) and NETROOM +0x1379C / +0x137B0, each frame: a line
  when they change (an event for the stall guard). The handler's call is logged with the result and the state before it.
- **The menu fix** (levels 3 and 4; its 10 words checked, else the old rule, said): the root's state at the 0x02C88288 change is kept;
  `MenuButtonSequenceScene`'s init after the press is the main menu only for the state 2 (or a state not seen); else "... for the
  root's state 0x4 (the game's Online menu ...): not the main menu; the run goes on": the trail, the press and pass 3's state stay,
  WifiViewTopScene is marked ended (its last step kept; the step watch and the stall guard no longer read it). At the real main menu
  its last step is kept for the summary too.
- **The summary**: "back at the main menu: N; the Online menu (...) shown: N"; WifiViewTopScene's last step "(the scene ended: ...)";
  "pass 4 (0176): InetStart given 1 ...: N; the game's InetStart handler 0x029DBE68 called: N", the Pia wrapper's and +0xF0's calls
  with counts, the guarded calls (with the last reason), "screens after the friend list", the controller's last state.
- `F5_probe.bat` offers 4 (`F5L4_*`, `F5L4_logs.zip`), with its steps (Join "Net friend", then Create Room; the Online menu is fine).
- Hello string unchanged (`0101-0173`): 0176 touches only the probe.
- Open: whether the game calls into Pia at all before the next NEX task (run 113 stopped before any); what the list and each button
  do with the controller idle; the +0xF0 methods +0x14 / +0x24 / +0x2C / +0x44 / +0x54 / +0x64 whose failure returns weren't read
  (they run, logged).

Checked here (0176):
- `rollback_store_test.cpp` `TestFriendsProbe0176` (game words at their addresses, the stack in Cemu's area 0x0E20E000): the setting;
  the install all or none (a failure exit, a hook entry, a vtable slot each refuse pass 4 and keep pass 3; level 3 doesn't place it;
  the menu words' own check); InetStart given 1 (+0x74 = 1, no stop; the NEX tasks still stopped); the handler and the controller's
  lines; every hook run with its objects mapped (its displaced word) and each guard on a null / unmapped object (12 cases) returning 0
  to the caller, the unguarded ones said and run, the rate limit; the Online menu (the root's state 4) kept as not the main menu and
  then the main menu (state 2); the screens after the friend list; the stall guard at level 4; the summary's lines. **Without the fix**
  (the menu check and InetStart's rule turned off) the same test fails as run 113 did: the Online menu taken for the main menu (the
  press and pass 3's scene cleared), InetStart stopped with 2. `TestFriendsProbe0168` / `0172` unchanged and pass.
- A fresh tree of 29f2f1f + 0101 - 0176: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1482 differ),
  `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (94 bats, 0 ERROR).

### Build record: 0176 (the With Friends probe's pass 4)

- Actions run 48913327000 (cb299fb): success. Kit artifact 16589388539 (sha256 8b7b5791...); main artifact 16590701429 (sha256
  dfe2a264...). Cemu.exe sha1 0fdfb196... in both.
- built-from-commit cb299fb; patches-applied ends with 0176; the F2 / F3 / F4 / F5_probe bats (F5_probe.bat offers 4: `F5L4_logs.zip`)
  and the guide match the repo; the hello stays `0101-0173`.
- InetStart's start / update (0x033AA144 / 0x033AA24C), the Pia wrapper's entries (0x0345E2F0 - 0x0345E944), the handler 0x029DBE68
  (1: NETROOM +0x1379C = 2, controller +0x44C = 1; 2: the error 0x029EB9D0), the request 0x029D9258 and the root's state change
  0x02C88288 read the same in cross_f v288 and be400445.
- Sent as `cemu-smash4-0176-friend-kit-F5.zip` (sha1 3cd4c1db...), for `F5_probe.bat` 4.

### 0177: the guest takes the host's rules again at the battle's first frame; a refused match said on screen; each player's build shown

Runs 114, 117, 118 and 119 (two PCs, the F4 bats, the host never opened the Rules screen). Run 114's first match played clean (9602
frames); its second match was refused at battle frame 1: "the match's rules differ between the two games (the time, stock, switches
or other rules)". Run 118's first match was refused the same way. Runs 117 (10980 frames) and 119 (8480 frames) played clean. In
every one of these set-ups the guest had taken the host's SETTINGS (its take's hash equal to the host's, `1e96e32694665ac4,items=2`),
and its 'M' writes changed only player bytes: D +0x404 / +0x448 - +0x46F and MODE +0x00 - +0x1A were already the host's. The bytes
changed after the set-up: the clean matches' first-frame hash (`7850dca54d916ce7,items=2` on both PCs) is not the set-up's, so the
game writes the rules range between the set-up and the first frame on every match, and in the refused ones it wrote different bytes
on the two PCs. The refusals came with the stage picks differing (run 118: host `0a0a00...`, guest `1e1e01...`), and with them the
same (run 114's second match, both `1e1e01...`); run 114's first match had them different and played. So the cause isn't the picks
alone; the writer wasn't found in the code read (below), and the descriptor now carries the bytes so the next refusal names them.

What was read (cross_f v288 and be400445, every word the same; `check_gameplay_sites.py`'s 0177 sites, 0 of 1515 differ):
- **The set-up** 0x02176C04: 0x02176C1C bl 0x0301347C (the rule object from MODE, the save's rules via 0x0300174C, and from D +0x458:
  0x03013530 lbz +0x45B the type, +0x460 the stocks / minutes, +0x468 Stock's time limit, +0x48C the seed), 0x02176C5C bl 0x03013858
  (SETTINGS built: +0x08 the type 0x0301391C, +0x14 the mode 0x03013924, +0x54 the object's +0x2C 0x03013A24, +0x58 = 0, +0x5C - +0x5E
  8 / 0xFF / 0x78, +0x60 the time in frames, +0x64 the stocks, +0x6C the items, +0xA0 / +0xA4 floats, +0xA8 the seed 0x03013A50,
  +0xAC / +0xAD / +0xB0 = 0), 0x02176C60 (0148's hook: no SETTINGS write in 0x030133FC). The stage step 0x02177294 / 0x02177298
  (0x03014638: the pick into D +0x470; 0x03014E28 -> 0x0301480C) writes the stage block at MENUSAVE +0x26C, just past SETTINGS (not in it).
- **SETTINGS' writers** (every store through its two getters 0x02FFFF4C / 0x03003348, 931 callers): the select keeps +0x58 and puts it
  back (0x02173B7C / 0x02173C58); the battle's start writes +0xAC / +0xA8 (0x028321EC / 0x02832234, the net path's seed), +0xAD
  (0x0286475C) and +0xB0 (0x02864730; 0x02A5EDEC, a word of the scene manager [0x102F7050]); the rest are other modes' (Event's +0x48 /
  +0x4B, Classic, the Orders, a replay's copy). None of them explains a per-PC difference in +0x00 - +0xAB: **not found**.
- **The battle sequence's copy**: SETTINGS (0x23C bytes) copied into the sequence's +0x13C before the battle's frames at 0x02FF0BE0
  (in 0x02FF0B7C, after its mode's vtable +0x284 call: a mode's own set-up, the likeliest writer, not read) and 0x02832238 (the net
  path). Both memcpy calls are hooked (the copy's address noted, the copy runs as the game's).

What 0177 does:
- **The take at the agreement** (CEMU_SMASH4_NET_RULES_TAKE=first, the default; off: refused as 0159 - 0176). The guest's descriptor
  says `~rules.take=will`. When the host's descriptor differs from it in the rules alone (`rules`; every other key equal, the
  gameplay checksum `g` included), the link hands it to the probe (Smash4Net's `Config::rulesTake`): the guest writes every byte of
  SETTINGS +0x00 - +0xAB that differs from the host's (`~rules.bytes`), the seed +0xA8 - +0xAB kept, into SETTINGS, into the sequence's
  copy (when it holds this side's bytes) and into the rollback store's saved copy (the mirror: F0 was saved just before, so a restore
  to F0 keeps the host's bytes), logs them byte by byte ("[net] 0177: the host's rules taken at the battle's first frame ... +0x0b 00
  -> 01, ..."), and agrees with its descriptor built again (`~rules.take=done`). Once a battle session; never from another guest (a room
  of 3 - 4: each guest takes the host's, its new descriptor goes to every link). The host's side holds (no refusal) while the guest's
  says `will`. +0xAC - +0xB3 (written on each PC at the battle's start, not rules) are compared but never taken: when they differ the
  take fails (`~rules.take=failed`) and the match is refused with the bytes named.
- **Why it is safe** (inferred, not proven): the take runs at the first boundary (battle frame 1 in runs 114 / 118), before any frame
  of the session; the gameplay checksum at F0 is compared at the same barrier, so a rule the game had already turned into
  state (the fighters' stocks, the timer) shows there and is refused as before; the item spawners read +0x6C live (0x02CC4854), and
  read the same byte on both PCs afterwards; desync detection checks every frame after.
- **The bytes in the descriptor**: `~rules.bytes` (SETTINGS +0x00 - +0xB3 at the first frame as hex, the seed 00; info only) and
  `~rules.setup` (what changed since this side's set-up). A rules refusal names each run of bytes: "SETTINGS +0x62 - +0x63 here 6270,
  there 0000 (the time in frames)". The first frame's log line: "[net] 0177: this match's rules (the battle's SETTINGS at its first
  frame ...): Stock: 3 stocks, 7-minute limit; ...; since the set-up's end: N bytes changed: +0x.. aa -> bb (field)": the 0163 line as
  the match plays it (the set-up's lines stay, labelled as before).
- **The host's 'R' (0163)**: run 114's 'R' 1, sent at the select's entry (0x0217750C), carried D +0x458 as zeros ("Time: no time
  limit") before the select filled it from the Smash rules; the guest was shown that. 'R' isn't sent while D +0x458 is all zeros, and
  the lobby's tick sends it again whenever what it carries changes (the fill, the Rules screen, a rematch's select). The guest shows each
  new one ("the host's rules for the match: ..."). The guest's own select display isn't rewritten: D +0x458 / MODE are what 0152 puts
  back at the select's entry and MODE is the save's rules; every set-up still writes the host's into both ('M', 0148) and SETTINGS
  ('T', 0159), and the first frame takes them again.
- **A refused match** (never started): each PC plays on alone (ending the battle for both wasn't shown safe, so it isn't done). The
  screen says, until the next character select or battle session (pushed again every 10 s), in plain words by reason: "This match
  isn't synced: the two games' rules differ. Leave the match (pause, then press L + R + A + Start together) and start again from the
  character select." (rules / the players' places / controls / builds / no answer / the battle itself). 0147's results are armed as for
  a started session: the other player's "confirms here" bit is cleared (run 114's refused match went to the results with both panels
  waiting on this PC's pads). The next match (read in the code, not yet played): the select's entry puts 0152's bytes back as after
  any battle, and the match link's sequence numbers go on as after a played match.
- **Each player's build** (the user's request): the hellos (the battle's and the match link's) carry `~build=0177 abc1234` (the last
  patch applied and the commit built from: the workflow passes `-DSMASH4_PATCH_LAST` / `-DSMASH4_BUILD_COMMIT`; "local" without them;
  info only, so builds of one protocol play together). "[net] this build: patches 0101-0177, commit abc1234" at start-up; "[net] 0177:
  the other player's build: ...; the same as this one" (or "different ..., the protocol the same, so you can play") when its match-link
  hello comes (also on screen) and at the battle's agreement. A protocol refusal names both builds. The workflow's exe check also
  looks for the commit.
- **The hello: 0101-0177.** The descriptor's agreement has a new step (a rules-only difference held, the take, the 'd' answer naming
  the descriptor it agreed to), which a 0101-0173 build doesn't have: a mix would be refused as rules anyway, so the protocol says so.

Checked here (0177):
- `net_mapping_test.cpp` `TestRulesTake0177`: the byte words, the take offsets, the build words; two real sessions with run 114's pair
  of SETTINGS (the guest's own Time, the host's Stock 3 / 7 minutes): without the take refused ("the match's rules differ ... SETTINGS
  +0x62 - +0x63 here 0000, there 6270"); with it the guest takes the bytes once (the seed kept) and both play 50 frames; the rules and
  `g` both differing: refused, no take; a failed take refused. **Without the fix** (the take turned off in the link) the take case fails
  as run 114 did: refused at the first frame.
- `rollback_store_test.cpp` `TestRules0177`: the setting, the hellos' `~build` (not compared), the guest's descriptor keys, the take
  (SETTINGS, the store's mirror and the sequence's copy written, byte by byte in the log; once; not from a guest; +0xAC - +0xB3 never;
  no bytes: failed; off / the host: no take), the copy hooks (a word not as read: none), the refused notice's words and its 10 s
  repeat; `TestRulesHost0163`: 'R' not sent with D +0x458 zeros, sent once filled, again only when it changes. The hello tests now
  `0101-0177`. **Without the fix** (the take and the 'R' refresh turned off in the probe) 18 checks fail: the 'R' refresh (never
  sent once filled or changed) and the take (SETTINGS not written, no log line, no notice, the +0xAC and no-bytes cases not refused).
- A fresh tree of 29f2f1f + 0101 - 0177: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1515 differ),
  `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py`.
- Open: which code writes SETTINGS' rules range between the set-up and the first frame (the mode's vtable +0x284 call before the
  sequence's copy is the first place to read); the next refusal's `~rules.bytes` words name the offsets.

### 0178: the sound stream's file objects left out of the snapshot in every session (run 120: the host crashed in a rematch)

Run 120 (two PCs over iroh, the F4 bats, the 0175 kit). Session 1 (16458 frames) ended clean; the players went back to the main
menu, pressed Online again and played a rematch. At session 2 frame 3856, just after a Captain Falcon forward tilt hit, the host
crashed: a failed `cemu_assert` (a breakpoint) at Cemu.exe+0xbc907e on the CPU thread, 16 frames (279 ms) after a restore at frame
3840 (back to save point 3838). The guest saw "the other side left".

What the crash dump proves (the 0175 exe):
- **The assert**: +0xbc907e is the shared `int3` of `__FSPrepareCmd` (+0xbc8f60). `rax` held 0x0D900A22 (loaded from the command
  block body's +0x93C at +0xbc8f85 and byte-swapped), with the client and the block not null: the "block not idle" branch, the block's
  status **queued** (FSA_CMD_STATUS_CODE_D900A22, which only `__FSQueueCmd` writes).
- **The command**: the return addresses are +0xbcadc7 (in `FSSetPosFileAsync`: it writes the shim's operation 0x12, SETPOS),
  +0xbcaf56 (the synchronous `FSSetPosFile`: `__FSAsyncToSyncInit` inlined, then `__FSProcessAsyncResult`) and +0xbd9466 (its HLE
  export): **a synchronous FSSetPosFile**.
- **The objects**: the client body and the block line up with guest memory based at 0x1957FFA0000 (the client 0x1056e488's body
  0x1056e4c0, the block 0x115ed580, and the call's async parameters naming the queue 0x115edf18, the block's +0x998): **the same three
  objects 0054 left out in session 1** (the probe log's 0054 lines), not new ones.
- **The thread**: the async parameters sit on the guest stack of `nuscFileAsyncRequest` (OSThread 0x7e822550, its stack at
  0x7e823xxx): saved returns 0x033F16E0 (0x033F16A4 calling 0x033F1640, whose 0x033F1670 is the FSSetPosFile call, returning to
  0x033F1674), 0x036960E4 (the request loop's virtual call 0x036960E0) and 0x0369D270. The same game code in cross_f v288 and be400445
  (0x033F1408 - 0x033F173F, 0x03695F90 - 0x03695FE0 with the idle `OSWaitEvent` 0x03695FC0 / 0x03695FC4, 0x036960C0, 0x0369D250).
  In every session 2 period the stream thread was the only one making file commands (the 0033 lines). The crash report named only
  the logic thread, which was waiting in OSWaitEvent elsewhere.

Why (the probe's code, proven): 0054's seen set (`s_rbStreamExSeen`, the objects already queued for leaving out) lived for the
process, while every session's start (`Rb_SessionInit` -> `RbBuildRegions`) clears the exclusions. In the rematch the stream thread
used the same client and block, already "seen", so they were never left out again: session 2's snapshots held them. Its 0054 lines
hid it: "FS objects left out 3" is a count kept since the process started, and the one-by-one lines of rollbacks back past the
stream's work had used their budget in session 1. 0054's design needs the objects out of the snapshot: a live save taken while a seek
or read is queued keeps the block queued (and the client's command queue busy); a restore of it after the command ended, with the
stream thread idle again (0054's wait), puts that back, and the thread's next command fails the assert (or, with only the client put
back, would wait for good).

Inferred, not proven: that save point 3838 was taken while a seek or read was queued (the per-rollback lines were out of budget; the
queued status after the restore says so, since the stream's commands are synchronous and nothing else uses that block); that the
forward tilt's hit only caused the misprediction behind the restore at 3840 (nothing about the move reads a file); session 2 read
twice per seek (8 reads for 4 seeks every 600 frames against 4 / 4 in session 1), likely another BGM track: more chances, not a cause.

What 0178 does:
- **The known objects** (`s_rbStreamExKnown`, the process's life, at most 64): every object a stream command used. At each session's
  start, right after the regions are built (`RbStreamSessionReset`), the seen set is emptied and every known object that is still the
  FS object it was is queued and left out at once (from the session's first save); one that isn't is dropped. The check: a client's
  body (its 64-byte alignment) names it at +0x161C (`selfClient`); a block's body names it at +0x9F8 (`selfCmdBlock`) and its status
  at +0x93C is 0xD900A21 / 22 / 24 / 26; a queue has its 'mSgQ' tag. Logged: "[rb] 0178: the sound stream's FS objects from earlier
  sessions left out again: N (no longer FS objects: M)". The session's counts and log budgets start from 0.
- **At a rollback**: after 0054's wait, objects the stream's commands used since the last live save are left out before the restore
  (0054 left them out at the next live save only: a rollback first could restore the session's first command's block).
- **The 600-frame 0054 line**: the session's numbers (left out in the session, from earlier sessions, no longer FS objects, at
  rollbacks) and "known objects inside the exclusions now X of Y (outside the snapshot Z)": run 120's session 2 would have said 0 of 3.
- **The crash report** names the guest thread on the faulting host thread: "the guest thread there: 0x7e822550
  'nuscFileAsyncRequest' pc .. lr 0x033f1674 r1 ..", taken on the faulting thread (the PPC instance and `OSGetCurrentThread`, two
  thread-local reads) and written by the helper; no instance, no thread or an unmapped one only say so. The access-violation report
  gets the same words.
- No game addresses are new (Cemu's own FS structures only), so `check_gameplay_sites.py` is unchanged; the wire protocol is
  unchanged, the hello stays `0101-0177`.

Checked here (0178):
- `rollback_store_test.cpp` `TestStream0178`: a client (unaligned, as 0x1056e488) and a block (as 0x115ed580) as Cemu's FS leaves
  them, the stream's FSSetPosFile queued over a live save, done, then a rollback back to that save point: (a) session 1: the block
  idle after the restore; (b) session 2 (the exclusions built again) with the same objects: left out again, the block idle; (c) a
  block freed and reused not left out again, the client and the queue still; the validity checks; (d) a fresh process's first command
  noted after the last live save and a rollback (`RbBegin`) before the next one: left out before the restore; the 600-frame line's
  "now 3 of 3"; the crash report's guest-thread words (named, no instance, no thread, unmapped). `TestDlKeepAndStream` no longer
  empties the seen set by hand. **Without the fix** (the session's re-add and the rollback's take taken out of the probe) 10 checks
  fail, (b) and (d) among them: the block comes back queued (0xD900A22), as in run 120.
- A fresh tree of 29f2f1f + 0101 - 0178: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1515 differ),
  `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (0 ERROR).

### 0179: the With Friends probe's pass 5: Referee answered at its getter's +0x80, the tasks after it logged (run 116)

Run 116 (`F5_probe.bat` 4, the F5L4 logs, two tries): pass 4 went through the Online menu and With Friends to the friend list;
InetStart was given 1 both times and its handler 0x029DBE68 ran (twice), no Pia wrapper function was called, NetSystem +0xF0's +0x14
was (27382 times, never guarded). Then the controller asked for **Referee** (from 0x029D9B8C, lib::net 0x0338BF18): pass 4 stopped it
with 2 at +0x74, the run's note said its getter doesn't read +0x74, and the controller sat in its state 4 until popup 3 came up about
60 s later (both tries), then Cleanup, TerminateStart and the Online menu.

What was read (cross_f v288 and be400445; all 86 code words, the 14 request sites and the 18 getters' 34 words the same in both;
docs/with-friends-piggyback.md 13 has the full reading):
- **Referee's result is +0x80, not +0x74.** Its getter 0x033ACB08 is `lwz r3, 0x80(r3); blr`. Its ctor writes its own completion
  delegate at +0x74 (0x033AC60C - 0x033AC638), +0x80 = 0 (0x033AC640) and its state +0x84 = 1; its update 0x033AC828 returns +0x80
  (0x033ACA74), its success callback writes 1 (0x033ACA90), its error path 2 (0x033AC904), 3 when NetSystem +0x100 is null. So pass
  4's 2 at +0x74 overwrote the delegate and the game read +0x80 = 0: "still running", run 116's wait. Proven.
- **Every other task's getter reads +0x74** (all 18 found through the callers of the base ctor 0x033A8A80: TaskCommunity, Config,
  Profile, Replay, Report, Shared, Tournament, WFP, Cleanup, DataStore, InetStart, Login, Logout, TaskMatching, Referee, Search,
  TerminateStart, Update). Proven; the table's getter words are checked at the install.
- **The consumer.** The Referee request (kind 6, 0x029D9AC4) hands the delegate caller 0x033A8DFC the game's handler 0x029DBD34, which
  only writes NETROOM +0x137B0 = 0 and the controller's +0x44C = the result. The controller's update 0x029DA120 (its jump table
  0x029DA1C8), state 4 (0x029DA4B4): **0** waits; **1** goes to state 5 (0x029DA4F4: 0x033931CC, 0x0338B590 copying NetSystem +0x100's
  +0xA8 record, which Referee never fetched here, then 0x02A16714, a save-data write, nonzero -> NETROOM error -0x3EF); **anything
  else** goes to 0x029DA52C -> 0x029DA030, the next matching request: +0x3E8 set -> TaskMatching kind 7 (state 6) or kind 3 (state
  2, by +0x348 == 1, 0x029DA020); +0x441 set -> kind 5 (state 3); neither -> NETROOM error -0x3EC (0x029DA0E8). So **2** is the
  value that moves the game a step on without the unfetched record or a save write. Proven (the reading); the run shows it.
- **The tasks after Referee: TaskMatching** (vtable 0x1019BBE8, getter 0x033AC148 +0x74), kinds 2 / 3 / 7 (handler 0x029DBCB0) and
  5 (0x029DBD50). On 2 / 3 those handlers write +0x458 = 2 and call NETROOM's error 0x029EB9D0; on 1 the controller makes its own
  station through the lib::net session object (0x029D9FA0 -> 0x029EBE54, state 7) and waits up to 0x708 frames for NETROOM +0x2E00 == 2
  (else -0x3EC). No local answer gets further without a real session, so **TaskMatching stays stopped with 2**, as pass 3 / 4 (logged).
- **Run 116's 60 s popup is the controller's timer**: +0x3E8 (0x029DAD74, from the friend list 0x02295C04, which copies 0xA0 bytes to
  +0x348) and +0x441 (0x029DAEB8 / 0x029DAF4C, from 0x0217F114 and 0x02295F48 / 0x02295F74) each start 0x029DAC78 with 0xE10 frames;
  0x029DB378 (from NETROOM's 0x029ED1D8) counts it and on expiry calls NETROOM's error -0x3EB (0x029ED1EC). Proven. Which button sets
  which flag is inferred (pass 4's watch calls +0x3E8 "join"; run 116's first try set +0x441, its second +0x3E8).

What 0179 does (`CEMU_SMASH4_NET_FRIENDS_PROBE=5` / `referee` / `match`; levels 1 - 4 as before):
- **Pass 5 = pass 4 + Referee given 2 at +0x80** (its getter's field): its start and update not run, +0x74 (its delegate) not
  written. `RbFp3SetResult` writes the field each task's getter reads (the 18-entry table); only Referee's differs. Nothing else
  written, nothing started: Cemu stays offline, no NEX / Pia object is made, no online files are needed. TaskMatching, Search,
  Update and DataStore stay stopped with 2.
- **Each task from Referee on logged**: "[fp] 0179 +T: task NAME (0x...): vtable .., its result getter (+0x34) .. reads +0x..; asked
  by: ..", the request's kind and site (0x029D8EE8's 14 callers) and its caller's lr from the back chain (up to 8 frames), and the
  request line at the queue ("requested: .."). The game's Referee handler 0x029DBD34 and the matching handlers 0x029DBCB0 / 0x029DBD50
  are hooked (displaced `lis r12` / `mflr r0`): the controller, the result, its state. The watch line adds +0x348, +0x440, +0x458,
  the timer +0x46C / +0x474 and NETROOM +0x2E00.
- **3 hooks, all or none**, with 86 more code words, the 18 getters (vtable slot and its word) and the 14 request sites checked at the
  install. One not as read, or pass 4 not placed: "[fp] 0179: pass 5 NOT placed (..): Referee stays stopped as pass 4".
- The summary: "pass 5 (0179): Referee given 2 through its getter's +0x80 (0x033ACB08): N; the game's Referee handler 0x029DBD34
  called: N (the last result R); the matching handlers .. called: N", the results written at a getter's own field, the tasks after
  Referee; the reach ladder gains "a matching request: TaskMatching (the kind N, ..)".
- `F5_probe.bat` offers 5 (F5L5_logs.zip); its steps 3 and 4 no longer fall through to the next level's text. The wire protocol is
  unchanged, the hello stays `0101-0177`.

Checked here (0179):
- `rollback_store_test.cpp` `TestFriendsProbe0179`: Referee's vtable and getter as read, given 2 at +0x80 with its +0x74 delegate
  kept; a model of the game's consumer (the handler and the state 4 branch) asks for TaskMatching kind 7 / 3 / 5 by the flags; the
  task and request lines with their kinds, sites and back-chain callers; the handlers' lines; TaskMatching still stopped with 2; a
  changed word (none placed, Referee stopped as pass 4); the summary lines. **Without the fix** (Referee's policy and the +0x80 write
  taken out) 13 checks fail: Referee stopped, +0x80 not 2, the game model's +0x44C 0 and its state staying 4 (run 116's wait),
  no matching request, the summary.
- A fresh tree of 29f2f1f + 0101 - 0179: the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1649 differ: the
  134 0179 sites), `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (0 ERROR).

### Build record: 0177 - 0179 (one build: the host's rules every match, the rematch crash fix, the With Friends probe's pass 5)

- Actions run 48927717522 (c127674): success. Kit artifact 16596888398 (sha256 23dfbbb6...); main artifact 16597222770 (sha256
  0d30f73d...). Cemu.exe sha1 c7ff7977... in both.
- built-from-commit c127674; patches-applied ends with 0179; the F2 / F3 / F4 / F5_probe bats (F5_probe.bat offers 5: `F5L5_logs.zip`)
  and the guide match the repo; the hello is `0101-0177`; the exe holds `[net] this build: `, `~build=` and the commit.
- The battle sequence's SETTINGS copies 0x02FF0BE0 (bl 0x04B811C0, coreinit memcpy) / 0x02832238 (bl 0x0201F310), Referee's getter
  0x033ACB08 (`lwz r3,0x80(r3)`) and its writes of +0x80 (0x033AC640 / 0x033ACA94 / 0x033AC908), the controller's state 4
  0x029DA4B4 (1: state 5; 0: wait; else 0x029DA030), the handler 0x029DBD34 and TaskMatching's getter 0x033AC148 (+0x74) read the
  same in cross_f v288 and be400445.
- A fresh tree of 29f2f1f + 0101 - 0179 (79 patches): every test and check above passed again before the push.
- Sent as `cemu-smash4-0179-friend-kit-F5.zip` (sha1 ec6c89ef...), for two-PC rematches (the F4 bats) and `F5_probe.bat` 5.

### 0180: the With Friends probe's pass 6: Create Room opens the game's own room on one PC (the room bridge's stage 1)

Run 122 (`F5_probe.bat` 5) showed Create Room asking for TaskMatching kind 3 and Join kind 5, both stopped with 2 (popup 3). 0180 is
the first stage of the room bridge (docs/with-friends-piggyback.md 15.9 and 16): **on one PC, Create Room should open the game's own
With Friends room (its character select) with only this player in it.** Nothing is connected (no iroh traffic: that is 0183), Cemu
stays offline (no Nintendo or Pretendo server, no NEX / Pia object made, no online files).

What was read beyond section 15 (cross_f v288 and be400445, all 95 words the same; 16.1 has the addresses):
- **The room reads the Pia context's +8 block itself**, not only the session object: R's per-frame 0x029E62B4 (from NETROOM's update
  at 0x029ED308) looks the host's member up there (0x0339B150 at 0x029E6318, keyed on the block's +0x10) and can write the join state
  3 (0x029E6364). So the bridge's block goes into **both** the context `[0x103408D8]` +8 (the per-frame copy's source) and the session
  object `[0x104292F0]`, again after each frame's copy (0x0339C25C). Proven.
- The block as the real host leaves it (NetSystem +0xF0's +0x6C 0x03399CE0, lib::net's add 0x0339B388, the reset 0x0339AF58 /
  0x0339AE9C); the own station 0x029EBE54's host path (the station table 0x029EBBC8, 0x029E6F18's join state 2 and R +0xED14 = 1 for
  NETROOM +0x1C4's players, +0x1C4 set to 1 by 0x029EE3B8); the join state's reset before each InetStart (0x029ECC98 -> R's init
  0x029E2AB4); the state 7's 2 -> the state 8, +0x458 = 1, NETROOM +0x1378C = 2; the friend sequence's phase 3 tests (0x02179848);
  the Update request's gate on the context's +0x192 (0 offline: no Update asked for in 0180); the senders' gate `[0x104292E8]` and the
  send queue 0x033949DC's header, return and sequence rule (0x033949B4). Proven.

What 0180 does (`CEMU_SMASH4_NET_FRIENDS_PROBE=6` / `room`; levels 1 - 5 as before):
- **TaskMatching kind 3 given 1** (at +0x74, its start and update not run) once the bridge's block is written: +0 1 (in session), +4 1
  (the host), +8 0, +0xC / +0x10 the made-up principal id (pass 3's, 0x7E......: this player's station id and the host's), +0x14 -1,
  member 0 {2, the id, the id}, the other 15 free. Guards: a made-up id, both objects mapped, the context's byte 0 / +4 not both set
  (Pia's fill 0x0339B228 stays off), the same objects every frame (else given up and said). A guard failing keeps pass 5's stop.
  The block is put back at TaskCleanup / TerminateStart / InetStart, the main menu or a new press.
- **Join (kind 5) stays stopped with 2**: on one PC there is no host. Given 1 it would take the guest's path (0x8D to nobody, the join
  state 1 for 0x708 frames, then -0x3EC, the same popup later), and its per-frame host look-up reads a member only Pia, or 0183's
  bridge with a real host, fills.
- **Every message the game sends is logged and swallowed** at 0x033949DC's entry (type, channel, length, route, sequence, caller and
  back chain, the first 16 bytes); lib::net's own types (below 0x7F) dropped; the sequence returned as the game's rule makes it.
- **Logged**: the own station before and after, the join state, R +0xED14, the controller's states, the station table, NETROOM
  +0x13788 / +0x1378C / +0x1C4, the phases, the popups. **The watch line now reads NETROOM +0x11B10** (the join state; 0179's read
  +0x2E00, R +0). The summary gains the pass 6 lines and "pass 6 checklist (15.9, 0180): kind 3 given 1 ..; 0x029EBE54 called ..;
  NETROOM +0x11B10 0 -> 2 ..; the controller 7 -> 8 .., +0x458 1 ..; NETROOM +0x1378C 2 ..; phase 3 -> 4 ..;
  CharacterSelectFriendScene ..; messages logged N; Pia / +0xF0 calls since the block N".
- **4 hooks, all or none** (0x0339C25C, 0x033949DC, 0x029EBE54, 0x029D9FD8), 95 more code words checked at the install, only on pass
  5. One not as read: "[fp] 0180: pass 6 NOT placed (..): Create Room stays stopped as pass 5".
- `F5_probe.bat` offers 6 (F5L6_logs.zip): Create Room (the room should open with only you; note the panel, any message, wait about
  20 s), back out (note what shows), then Join once (note the error code). The wire protocol is unchanged, the hello stays
  `0101-0177`.

Checked here (0180):
- `rollback_store_test.cpp` `TestFriendsProbe0180`: the setting; the install (a word not as read, pass 5 not placed, level 5: none of
  pass 6); Create Room given 1 with the block in both places; the copy and the write-over; a model of the game (the own station's host
  path, the controller 4 -> 2 -> 7 -> 8 with the join state 0 -> 2, +0x458, NETROOM +0x1378C, the phases 3 -> 4, the character
  select); the send hook (the sequence, lib::net's own dropped); the put-back at TaskCleanup and the main menu; Join stopped; the guards
  (Pia's fill on, no context, the session object remade); the summary's checklist. **Without the fix**: the kind 3 -> 1 rule taken out,
  43 checks fail (stopped with 2, no block, the join state never 2, no state 8, the checklist); 1 given but the block not written, 21
  fail (the own station takes the guest's path: the 0x8D, the join state 1, the state 7 never 8). `TestFriendsProbe0176` / `0179`'s
  "not a level" value is now 7, and 0179's watch line expectation reads +0x11B10.
- A fresh tree of 29f2f1f + 0101 - 0180 (80 patches): the store, net mapping and iroh link tests, `check_gameplay_sites.py` (0 of 1744
  differ: the 95 0180 sites), `check_loaded_words.py` (0 ERROR), `tools/rollback/*_test.py`, `bat_paren_check.py` (0 ERROR).

### 0181: the music out of the rules' compare (runs 123 / 124: rematches refused); 0177's copy hook moved after its call; the log zips finished or not at all

Run 123's rematch and run 124's session 2 (two PCs, the F4 bats, the same rules) were refused at battle frame 1: "SETTINGS +0xb3 here
84, there 80 (words written at the battle's start on each PC ...)". And every run since 0177 logged "no hook at 0x02ff0be0 ...: its
word is 0x48e10043": the battle sequence's SETTINGS copy was never noted.

What was read (cross_f v288 and be400445, every word the same):
- **+0xB0 - +0xB3 is the battle's music**: the BGM id of SoundBGM's current request, `[[0x102F7050] + 0x2A8] + 0x110` (the getter
  0x0311B854 -> 0x0311B848), stored into SETTINGS at the battle's start at 0x028646EC (and 0x02864730 / 0x02A5EDEC). The track is
  SoundBGM's My Music pick (0x03118FB0, called at 0x0311A8D4, stored at 0x0311A9CC): each song's weight from this PC's save (its My
  Music rate), one draw of RNG instance 3 (stored back at 0x03119290) modulo the weights' sum. Both PCs had the same RNG state, so
  the two saves' different weights picked different songs (0x684 / 0x680). No reader in the battle: only the two writers. Proven
  (the code); that the different saves explain the field's values is inferred.
- **0x02FF0BE0 is a call into coreinit** (memcpy, an import). Cemu's loader rewrites an import's REL24 call into a `bla` to its
  trampoline at 0x00E00000: the file's 0x49B905E1 is loaded as 0x48E10043 (not a graphic pack). 0174's `RbWordAsLoaded` takes a bl
  read as a bla, but `HookExact` compares the exact word, so 0177 never placed the hook. The sequence stays in r30 across the call
  (0x02FF0B8C `mr r30, r3`); 0x02FF0BE4 (`lwz r11, 0(r28)`, 0x817C0000) runs right after the copy. The upstream graphic packs for
  the game (the aspect ratio pack, the only one with code) patch 0x03301E2C / 0x03301E34 only.

What 0181 does:
- **The music isn't compared** (Smash4Net `SettingsNotCompared`: the seed and +0xB0 - +0xB3): out of the `rules` hash and of the
  refusal's byte runs; never taken (as before). +0xAC / +0xAD are still compared. Logged at the agreement: "[net] 0181: the music:
  here 0x684, there 0x680; each PC plays its own song (My Music: each PC's own save picks it; not compared)", or "the music the same
  on both PCs (BGM 0x..)". The refusal text and `SettingsFieldName` now name +0xAC - +0xAF and the music apart.
- **The hello is bumped to 0101-0181**: what the descriptor compares changed, so a 0177 - 0180 build would refuse a match on the
  music that this one plays. Both PCs need 0181 (an older build is refused at the hello, with both builds named).
- **The copy hook at 0x02FF0BE4** (0x817C0000; 0x02FF0B8C's `mr r30, r3` checked with it, all or none with 0177's words; 0x02FF0BE0
  itself no longer required): the copy at r30 + 0x13C, made whoever made it, is noted when its bytes are SETTINGS' (otherwise logged
  and not noted); the displaced load runs. The install names the word before it: the file's bl 0x49B905E1, the loader's bla
  0x48E10043, or another word ("not the game's call (made by a graphic pack's code?); the copy's bytes are checked after it").
- **`check_loaded_words.py`** applies the patches in order (a later patch's `-` line drops an entry) and makes an import's REL24 call
  that a patch HOOKs with its exact word an ERROR: on the 0101 - 0179 patches it reports 0177's 0x02ff0be0 (the old tool: 0 ERROR).
- **The bats' log zips** (F1 - F4's and `F5_probe.bat`, CRLF kept): Compress-Archive writes `..._logs.partial.zip`, renamed to
  `..._logs.zip` only when it succeeded (`-ErrorAction Stop`, both in one `try`); a window closed mid-zip leaves only a
  `.partial.zip` (deleted before the next zip). docs/friend-beta-guide.md section 8 says so.

Checked here (0181):
- `net_mapping_test.cpp` `TestRulesTake0177`: run 124's pair (the same rules, the music 0x684 / 0x680) plays 50 frames on both
  sides with the music named on each; the same music said so; +0xAD still refused. **Without the fix** (0101 - 0180's Smash4Net):
  11 checks fail, the match refused with "SETTINGS +0xb3 here 84, there 80".
- `rollback_store_test.cpp` `TestRules0177`: the hook at 0x02FF0BE4 with r30 / r28 (the copy noted, a copy without SETTINGS' bytes
  not); the music differing plays (+0xAD differing: refused, "include +0xAC - +0xAF"); the install with 0x49B905E1, 0x48E10043
  (hooked at 0x02FF0BE4, the copy written: the field case) and 0x60000000 at 0x02FF0BE0. Without the fix: 0177's hook is never placed
  on 0x48E10043 (the field logs' "no hook at 0x02ff0be0"), which `check_loaded_words.py` now reports.
- `check_gameplay_sites.py`: 12 0181 sites (and 0x02FF0BE0's line: not hooked).

### 0182: the scene instances a rollback leaves behind taken out (runs 123 / 124: the guest fighter's effects stuck on the host's screen)

Runs 123 and 124: on the host only, guest Link's arrow flash and guest Roy's yellow / white wedge stayed on screen, the wedge into the
character select and the next battle. The host's 0048 counts grew (scene 2 +15 / +22 instances over the guest's), with 0048's "in no
scene already" and 0046's "other render objects left".

What was read (both exes the same; docs/rollback-phase3.md "Runs 123 - 124" has the walk):
- **NU's scene manager `[0x10423DD4]` queues its requests**: lists at +0x4C + buffer `[+0xB8]` x 0x24 + scene k x 0xC, a node {next,
  prev, op, instance, arg}. The flush 0x03340B7C runs once a pass at the pass's top (0x033FA7AC -> 0x033027FC -> 0x033027DC ->
  0x03338554's tail b), after the last step and before the render's kick: op 0 / 1 put the instance in scene k (vtable +0x5C, the
  bctrls 0x03340C38 / 0x03340CAC), op 2 takes it out (+0x64, 0x03340D00), any other op is passed over (0x03340C00).
- **A rollback starts at a step's return** (0x033FA7E8), so at a restore to p0 the queue holds the dropped step's requests, flushed
  after the restore; and the instances the dropped frames put in a scene, or took out, stay so: the scenes aren't in the snapshot.
  The host re-runs the guest's frames (its input arrives late), so the guest fighter's effects are the ones left. Inferred from the
  code and the counts (the field logs have no per-instance line before 0182).

What 0182 does (`CEMU_SMASH4_RB_SCENE_FIX`, on by default; `off`: 0181's behaviour):
- **Notes every flush add / remove** with its frame (the three bctrls hooked; each emulates the bctrl), per (instance, scene).
- **At a restore to p0**: before it, every instance first put in a scene from p0 on and still in it is taken out (vtable +0x64); after
  it, every queued request in the current buffer gets the op 3 (passed over by the flush), and every instance first taken out from p0
  on is put back with its recorded arg. Only instances whose first word is not 0142's quarantine poison and whose vtable is the one
  noted (0020 / 0142's holds and the quarantine: freed memory is never touched); an instance already in the scene isn't put back.
- **The net at the battle's end**: at the results screen's build (0x02180C54, hooked; after the battle's teardown) and at the next
  session's start, every instance the session's frames put in a scene and nothing took out is taken out (not deleted), logged; an
  instance put in after the session's end is never touched.
- **Logged**: "[rb] {when} session N frame F: 0182 (CEMU_SMASH4_RB_SCENE_FIX): on; the flush's adds N, removes N; at N restores:
  queued requests passed over N (op 0 / 1 / 2), instances ... taken out N, ... put back N; this session's instances in the scenes
  a / b / c ..." with 0048's line every 600 frames and at the session's end: the host's and the guest's counts should match.
- **30 code words all or none** (the flush's ops, the lists, the bctrls, the results' builder); one not as read: "[rb] 0182: NU's scenes
  not kept to the timeline: 0x.. is 0x.., expected 0x..; no hook placed". 0048's counters and its own take-outs are unchanged. The
  wire protocol is unchanged.

Checked here (0182):
- `rollback_store_test.cpp` `TestSceneFix0182`: a model of the manager (the lists, the double buffer, the flush's ops) and a rollback:
  the queued requests passed over, the dropped frames' adds taken out and removes put back, the alive guard (a poisoned or remade
  instance left), the results' net and the next session's, the install's words. **Without the fix** (the same scenario, the fix off):
  the dropped frames' B, C and D are left in (C torn down by 0046: a freed instance still drawn) and A is taken out by a hide the
  corrected frames don't make; the scenes hold [41730000], [], [41710000 41720000] against the timeline's [], [41760000], [41700000].
- `check_gameplay_sites.py`: 31 0182 sites.

Risks (inferred, for the field run): a take-out assumes the re-run frames put their instances back through the flush (the show state
isn't in the snapshot); the results' builder is assumed to run after the battle's teardown.

- A fresh tree of 29f2f1f + 0101 - 0182 (82 patches): the store, net mapping and iroh link tests (all passed),
  `check_gameplay_sites.py` (0 of 1787 sites differ on both exes: 43 new), `check_loaded_words.py` (0 ERROR on both),
  `tools/rollback/*_test.py`, `bat_paren_check.py` (94 bats, 0 ERROR).

### Build record: 0180 - 0182 (one build: the room bridge's stage 1, the music out of the compare, the scene fix)

- Actions run 48943922343 (b007cc8): success. Kit artifact 16604158770 (sha256 f3c23a94...); main artifact 16604576417 (sha256
  2edefd50...). Cemu.exe sha1 3b658ef7... in both.
- built-from-commit b007cc8; patches-applied ends with 0182; the F2 / F3 / F4 / F5_probe bats (F5_probe.bat offers 6: `F5L6_logs.zip`;
  every bat zips to `..._logs.partial.zip` first) and the guide match the repo; the hello is `0101-0181`.
- The hooks 0x0339C25C / 0x033949DC / 0x029EBE54 / 0x029D9FD8 (0180), 0x02FF0BE4 with 0x02FF0B8C (0181) and 0x03340C38 / 0x03340CAC /
  0x03340D00 / 0x02180C54 (0182) read the same in cross_f v288 and be400445, and none is an import relocation (`check_loaded_words.py`,
  which now reports one, 0 ERROR).
- A fresh tree of 29f2f1f + 0101 - 0182 (82 patches): every test and check passed again before the push.
- Sent as `cemu-smash4-0182-friend-kit-F5.zip` (sha1 798020bc...), for two-PC rematches (the F4 bats) and `F5_probe.bat` 6.

### 0183: the With Friends room on two PCs (the room bridge's stage 2; `F6_host.bat` / `F6_join.bat`)

Run 126 (0180, one PC) opened the game's own With Friends room with only the host in it; run 127 (the same kit, one PC) readied, picked
a stage and reached the waiting stage (docs/rollback-phase3.md "Run 127"). 0183 puts **two PCs in one room**: the guest sees the host
in its With Friends list (the host's name and Mii), Join puts it in the host's room, and each PC shows both panels with each player's
own name. Cemu stays offline (no Nintendo or Pretendo server, no NEX / Pia object, no online files); the two Cemus talk over the iroh
link the F4 bats use. Level 7 of `CEMU_SMASH4_NET_FRIENDS_PROBE` (also `rooms`) is level 6 plus this.

What was read beyond section 15 (cross_f v288 and be400445, the 71 words the same in both; docs/with-friends-piggyback.md 18.1):
- **The guest's join state reaches 2 through the game's own store**: R's per-frame 0x029E62B4 (r28 = R +0xED10), on the guest's
  branch (0x029E63A4), stores 2 at **0x029E65A4** when the join state is 1 and 0x029E5C48 says joined (R +0xED14, which the host's
  0x8E sets through 0x029EE424 -> 0x029E763C). Section 15.1's open point is closed; no setter call and no fallback are needed.
- **The receive path**: lib::net's drain 0x033948B8 hands each record to the listener `[[0x104292E8] +0xA9874]`'s vtable +0x14, the
  event hub 0x030B68B8, with (listener, the sender's station, the type, the record); the record is lib::net's (+0 the type, +4 the
  sequence, +8 the destination, +0xC the sender, +0x10 the flags, +0x14 the length, +0x18 a pointer to the data at +0x1C). The hub
  finds the type's channel and its listeners; channel 3's 0x029E1ED4 checks the data's CRC and dispatches (0x8D's handler 0x029EE40C
  -> the host's join 0x029EBD0C, which adds the station and answers 0x8E / 0x8F).
- **The leave**: NETROOM's "station left" 0x029EBFC4(NETROOM, station) (the table, the record freed; the game's own path for an event
  of channel 6); a guest whose host went also gets NETROOM's network error 0x029EB730(NETROOM, -0x3EB, 2, 0) (its popup: inferred).
- **The name**: the friend list builds the player block (0x02295308: the name's 0x16 bytes, 11 units, from the Mii database
  0x0309EEFC) and copies it into NETROOM +0xB0 through 0x029EE3B8; NETROOM's own record (and so the 0x92 the other PC gets) is built
  from it (inferred).

What 0183 does (`CEMU_SMASH4_NET_FRIENDS_PROBE=7` / `rooms`, `CEMU_SMASH4_NET_FRIENDS_ROLE=host` / `join`):
- **The room link**: at the install, the iroh room of the F4 bats (the host opens it: an invite code in the room window and on the
  clipboard; the guest pastes it), kept for the Cemu run. A new mux channel **CH_ROOM = 4** carries a reliable, ordered link
  (`Smash4Net::RoomLink`: "S4RL" v1, 'D' data / 'A' acknowledgements, resent every 250 ms, a keep-alive every 1 s, the other side
  gone after 8 s; a Cemu started again is a new epoch: both directions start over). On it: the bridge's hello ('H': the made-up
  principal id, the room state (none / hosting / in the host's room), the room's host, the name, the own account's Mii) and the game's
  messages ('G': the type, flags, destination, sender, sequence, data; types 0x7F - 0xFF, up to 0x4000 bytes).
- **The send hook (0180's 0x033949DC)** forwards the game's own types (0x7F and up) to the other PC: to all, to the host when this PC
  is the guest, or to a station that is the other PC's id; lib::net's own types (below 0x7F) are still dropped; the sequence is
  returned as before. Logged "SENT to the other PC (0183: the room channel 4)" / "kept on this PC (0183: why)".
- **The receive**: each message from the other PC goes into an inbox and is handed to the hub at the next 0x0339C25C (0180's copy
  hook, after the session block is written; up to 64 a frame), as lib::net's record built on the guest stack below r1 (bounds-checked
  against the thread's stack), with all registers saved and put back. Guards: NetSystem, the listener and its vtable mapped, the
  vtable's +0x14 the hub, the drain's enable byte (+0xA9C7C) set; one failing keeps the message and logs why.
- **The friend list**: nn_fp's friend is the other PC's player: its principal id, its name and its own account's Mii (sent in the
  hello; the made-up friend of passes 3 - 6 when no other PC is there), its presence "in a joinable room" while it hosts one.
- **Join (kind 5) given 1** when the link is up and the other PC hosts its room; the guest's session block (+4 0: not the host, +8 1,
  +0xC this PC's id, +0x10 the host's; members the host and this PC). The host's block gains the guest as a member once it is in.
  Otherwise Join stays stopped with 2, as pass 6.
- **The name** (one setting for every place it shows): `smash4_net_name.txt` in Cemu's settings folder, one UTF-8 line (written
  atomically: a .tmp then a rename); printable ASCII and Latin-1 only, at most 10 UTF-16 units; missing, empty or all spaces:
  **PLAYER**. `CEMU_SMASH4_NET_NAME` is a test override only (logged, never written). The module `Smash4NetName` (Get / Set) is what a
  later Profile editor reuses. One hook, **0x029EE3B8** (`li r6, 0x12`), writes it into the player block's name before the game copies
  it into NETROOM +0xB0; the hello carries it to the other PC's friend list. The own-name getter 0x0309ECCC (78 callers, offline
  screens too) is not hooked.
- **A dropped link** (8 s without a datagram, or the other PC's restart): the game's own "station left" for the other PC's station; a
  guest also gets the network error -0x3EB. Logged with the station table.
- **Logged**: every message (sent, kept, received, delivered, not delivered and why), the hellos, the join state and the station table
  on each change (both PCs' stations: "both in the room"), the scenes and popups as before; the station records' line also gives
  +0x126 / +0x128 (the 0x9A message's other words: the character select's ready is likely there, 18.4). The summary gains the pass 7
  lines and "pass 7 checklist (18, 0183; the host's and the guest's together): ...".
- **71 code words checked at the install, all or none**, with one new hook (0x029EE3B8); one not as read: "[fp] 0183: pass 7 NOT
  placed (..): one PC, as pass 6". None is an import relocation.
- **The hello is bumped to 0101-0183**: the new mux channel (an 0182 build's mux drops channel 4), so the F4 netplay refuses a pair of
  an older build and this one at the hello, with both builds named.
- `F6_host.bat` / `F6_join.bat` (F6H_logs.zip / F6J_logs.zip, zipped as 0181's): ask for the name (Enter keeps it; written to
  `smash4_net_name.txt`), set level 7 and the role, the iroh options of the F4 bats, and clear every F2 - F4 netplay setting.

Checked here (0183):
- `rollback_store_test.cpp` `TestFriendsProbe0183`, with the other PC modelled on the far end of an in-memory link (its own Mux and
  RoomLink, the probe's encoders): (A) the name setting (PLAYER, a BOM, CRLF, spaces, Latin-1 kept, CJK / emoji / controls dropped, cut
  at 10, the atomic write, the override); (B) this PC hosts: the install (a pass 7 word not as read: pass 6 only), the hellos, Create
  Room, the other PC's 0x8D handed to the hub as lib::net's record, the 0x8E back, its member in the block, 0x92 / 0x95 carried,
  lib::net's own not, the panel's name, a dropped link: the station left; (C) this PC joins: the joinable host, Join given 1, the
  guest's block, the 0x8D, the host's 0x8E delivered, the join state 2 (the game's store modelled), the select, the checklist, the host
  leaving (the station left and the error), the other PC's restart. **Without the fix** (D: level 6, the same two PCs) 6 fail: the
  other PC's player in the friend list; Join given 1; the 0x8D to the host; the 0x8E delivered (so no join state 2); the panel's name;
  the dropped link's station left. The level-parse tests' "not a level" is now 8.
- `iroh_link_test.cpp` `TestRoomLink`: loss, duplicates and reordering, the timeout, a restart (both directions from 1), a bad
  version, a detach.
- `check_gameplay_sites.py`: 71 0183 sites.
- A fresh tree of 29f2f1f + 0101 - 0183 (83 patches): the store, net mapping and iroh link tests (all passed),
  `check_gameplay_sites.py` (0 of 1858 sites differ on both exes), `check_loaded_words.py` (1283 checked words, 0 ERROR on both),
  `tools/rollback/*_test.py`, `bat_paren_check.py` (96 bats, 0 ERROR).

Next (recorded, not in 0183; docs/with-friends-piggyback.md 18.6): **Quit in the waiting stage keeps the room**: host and guest back
to the character select, unreadied, picks cleared, no Cleanup / TerminateStart / "player left", so the host can change the rules (the
game's rules message to the guests) before the match. Run 127 showed the Quit's path is today the leave (a 0x9A, phase 7 -> 0xB ->
Cleanup -> 0xC -> TerminateStart).

### 0184: the Profile screen's name editor (Online > Internet Options > Profile; on by default, `CEMU_SMASH4_PROFILE_NAME=off`)

The player's name for the With Friends room (0183's one setting) gets its place in the game: the purple oval on the Profile screen
(OptionViewProfileScene) shows it, the cursor reaches it, and pressing it opens the game's own keyboard, as the fighter-naming screens
do. The design is docs/with-friends-piggyback.md 19 (the reading in both exes: the scene 0x021BED00 - 0x021C5800, the keyboard task,
the game's swkbd wrapper, the Mii manager, the menu input: 0 differences). Cemu stays offline; only Cemu code and runtime hooks.

What was read (cross_f v288 and be400445, the 100 words the same in both; none at an import relocation):
- **The oval is lm_prof's text slot 0 = the scene +0x728**, filled at the init 0x021BF3D8 by the Mii getter 0x0309ECCC (the own
  Mii, id 0x6F) and shown by the first state (0x021C20C8 - 0x021C20D4). Empty in Cemu: slot 0 of the Mii database loads from
  nn_act.GetMii at boot only when FFL is up (`[0x1044D348]`, 0x03785C98).
- **The cursor** (0x021C1584, scene +0x160): 1 the icon, 2 the greeting, 3 - 6 the taunts; A returns the position, B -1; the move table
  0x021C162C (no Up on 1 / 2); a position past 6 falls to "no move" at the bound check 0x021C1610 / 0x021C1614; the change tail
  0x021C18F4 plays the cursor sound and `cursole_N` (frames 1 - 6 only).
- **The keyboard path** (state 3, 0x021C33F8 - 0x021C352C): the config 0x02907638 (+0x110 the length, +0x118 / +0x119 / +0x11B, +0x11C
  no word filter), the task's set-up 0x02907EA0(task, kind, config) and start 0x02907F04, +0x168 = the selection; the result frames
  copy a decided, non-empty text to +0x768, set the slot +0x168 - 1 (0x021C31A4 / 0x0309A84C) and store it with 0x021C1D10, which does
  **nothing for 1** (0x021C1D2C - 0x021C1D34). The fighter-naming call (0x02196010 - 0x02196044): kind 2, +0x110 10, +0x118 / +0x119 /
  +0x11B 1. The string object (0x033FDCCC): +0 its hash (0x0211B51C), +4 the length, +8 the units.
- **The lumen flag** 0x03268704(handle, on): the node's +0xDA byte (0x032588C8), what the scene sets 1 / 0 on its icon items.

What 0184 does (four hooks, all or none; outside OptionViewProfileScene, its vtable 0x10029568 at +0x54, each only runs its word):
- **H1 0x021BF408** (`li r30, 0`, after the getter): +0x728 = `Smash4NetName::Get16()` (PLAYER when none is set), so the game's first
  state shows it in the oval whenever the screen opens. Once a run, the Mii diagnosis line: FFL's word, slot 0's name, whether
  nn_act.GetMii ran at boot and whether the account's Mii passed its CRC (the white square is not changed).
- **H2 0x021C1608** (`lwz r11, 0x160(r31)`, after A / B): a 7th position, the oval. Up at 1 or 2 (the game's own button test
  0x03098A50, called as the table calls it) -> 7, the cursor sound, the game's cursor hidden (0x03268704(+0x140, 0)); Down at 7 ->
  where it came from (1 or 2), the cursor shown again, the game's tail (the sound, `cursole_N`); Left / Right at 7 nothing; A at 7
  is the game's (it returns 7). A touch: a press inside the oval moves the cursor there, its release inside returns 7 with the decide
  sound; outside, dragged out, or a touch held when the screen comes back (the keyboard's check mark): nothing until released.
- **H3 0x021C34F0** (`li r4, 0`): the selection 7 -> the fighter-naming config (kind 2, 10, +0x118 / +0x119 / +0x11B 1, the game's word
  filter on) with the current name as the initial text (the string object as 0x033FDCCC sets it); r30 1, so +0x168 = 1; +0x174 1 (no
  front layer: prof_front has no name item). Cemu's HLE swkbd draws it (the text, 10 characters, the PC's keyboard types into it).
- **H4 0x021C31A4** (`addi r4, r12, -1`): +0x168 1 after H3 -> the text made fit (printable ASCII / Latin-1, 10 UTF-16 units) and
  saved with `Smash4NetName::Set` (smash4_net_name.txt, atomic); +0x768 / +0x728 = the saved name, which the game's own 0x0309A84C(lm_prof,
  0, +0x768) shows in the oval at once; nothing printable left: the old name kept (said on screen); characters dropped: said on screen.
  The profile data and the save are never written (0x021C1D10 with 1). 0183's room link sends the new name with its next hello.
- **The highlight: the design's Stage 1.** The game's red cursor has frames for the six positions only, and moving it onto the oval
  (Stage 2) needs lumen's transform setters and the layout's geometry, which aren't in the code (the lumen file isn't read): not
  provable here. So at 7 the game's cursor is hidden and Cemu draws the same red frame (#FF3A3A, about 0.65 % of the image's width,
  rounded ends, a thin white inner line, a slow pulse) around the oval on both windows (`Smash4Probe::ProfileNameFrame`, drawn in
  LatteRenderTarget.cpp before the swkbd) while the cursor handler runs with 7 (it goes with the screen's fades and the keyboard).
- **The touch capture**: `VPADController::update_touch` hands the touch it gives the game (image-relative, the window) to
  `Smash4Probe::ProfileNameTouch`, taken only while the editor is on. The oval x 0.278 - 0.617, y 0.209 - 0.298 of the image, the touch
  area x 0.27 - 0.625, y 0.195 - 0.285 (screenshot 121; calibration: `CEMU_SMASH4_PROFILE_NAME_OVAL` / `_TOUCH` = `x0,y0,x1,y1`);
  each touch is logged with its position, its window and inside / outside, so the field run can correct them.
- **Settings**: `CEMU_SMASH4_PROFILE_NAME=off` (or 0): none of it (the base game's screen). `CEMU_SMASH4_NET_NAME` stays 0183's test
  override (shown, logged, never written). Nothing else changes: no offline gameplay path, no netplay protocol (the hello stays
  0101-0183; the build line says 0184).
- **Logged** (`[pn] 0184` in smash4_probe.log): the install (4 hooks, 100 words as read) or why not; each Profile screen and the name
  set in the oval; the Mii diagnosis; each cursor move to / from the oval; each touch; each name keyboard (kind, max, text, task,
  keyboard object); each result (typed, saved or not, the file's bytes).

Checked here (0184):
- `rollback_store_test.cpp` `TestProfileName0184`, the scene's code as read modelled (the init, the cursor handler with its table and
  tail, state 3's keyboard path, the result frames, 0x021C1D10's store): the install (a word not as read: nothing placed, said on
  screen; the switch off; the calibration settings); PLAYER by default and the diagnosis once; every move of 1 - 6 as before; Up from 1
  and 2 to the oval (the sound, the cursor hidden, the frame), Left / Right / Up there nothing, Down back (the tail, `cursole_N`), B;
  A: kind 2, 10, the flags, the name and its hash; the result "Ana" saved, shown, the profile data untouched; 12 W cut at 10,
  Latin-1 kept, CJK only refused (the old name kept), emoji / controls dropped (said), the filter's stars kept; empty and undecided
  results write nothing; the greeting's keyboard as before (kind 0, 16, the front layer, stored in the profile data); the touch
  (inside on the GamePad window, outside, dragged out, a quick click on the TV window, held across the keyboard and at the init); the
  gating (another vtable, H4 without H3); the override; **without each hook** (the user's steps: open, Up, A, "Ana", reopen): H1 the
  oval not PLAYER and not shown on the next visit; H2 the oval never reached (no keyboard, nothing saved); H3 not the name keyboard
  (kind 0, +0x168 7: slot 6), nothing saved; H4 nothing saved, not shown on the next visit.
- `check_gameplay_sites.py`: 100 0184 sites.
- A fresh tree of 29f2f1f + 0101 - 0184 (84 patches): the store, net mapping and iroh link tests (all passed), `check_gameplay_sites.py`
  (0 of 1958 sites differ on both exes), `check_loaded_words.py` (1383 checked words, 0 ERROR on both), `tools/rollback/*_test.py`,
  `bat_paren_check.py` (96 bats, 0 ERROR).

The field run (one PC, no netplay; docs/with-friends-piggyback.md 19.4): Online > Internet Options > Profile; PLAYER in the oval; Up,
A, type, Enter; the oval; reopen; click the oval. Inferred until then: that slot 0 is the text drawn in the oval; that the menus are
mirrored on the GamePad (a click on the TV window); the oval's rectangle; that 10 wide letters fit; the font's Latin-1; that a
name-only change asks no "save changes?"; that 0x03268704 hides the cursor.

### 0185: the With Friends list shows the host's room (run 128: the guest saw the host's entry with Join greyed out and no name)

Run 128 (two Cemus on one PC, the 0183 kit, `F6_host.bat` / `F6_join.bat`, the names HOST / GUEST): the room link came up and each
PC had the other's hello, but on the guest's With Friends list the host's entry never showed its room: Join was greyed out and the
name was blank, although the host was hosting (docs/with-friends-piggyback.md 18.9). The cause is in Cemu, not the bridge: the game
read the host's presence once, 8.8 s in, before the host had made its room (mode 0, no gathering), and nothing ever made it read
again. Cemu stays offline; only Cemu code and runtime hooks; the exes unchanged.

What was read (cross_f v288 and be400445, the 81 words the same in both; none at an import relocation; with-friends-piggyback.md 18.9):
- **The friend manager** (`[lib::net +0xC]`) keeps one entry per friend (0x38 bytes: +1 online, +2 a friend, +4 the pid, +8 - +0x1C
  the presence's game mode, +0x20 its app data). It reads nn_fp at its list fill 0x03385278 (GetFriendList, then each friend's add
  0x03385198: GetFriendRelationship, GetFriendPresence), which runs at its init, the login's callback and 0x03385ABC only, and again
  only from its **notification handler 0x033855C8** (set with nn_fp's SetNotificationHandler at 0x03385860, the mask 0xFFFFF): 6, the
  presence changed -> the entry's update 0x03384E88 (GetFriendPresence again, then the event 0xD); 9, a friend added -> 0x03385198.
- **Cemu's nn_fp never delivered a notification offline**: iosu_fpd's TimerUpdate, the only place that sends them without a waiting
  request, returned at once while there is no friend server session.
- **The list** (WifiViewFriendListScene) builds its rows from the manager's entries (0x02294BA4: when it opens, and every 600 frames
  with no input for 120, 0x02295AD4) and gives each friend a status with the classifier 0x029CED14: a friend, online, this game's id
  (lib::net +0x24), a gathering, joinGameMode & 0xF == 1, its host a friend online in the list, app data [0] / [4] under 4: the
  status [1] bit 1 (0 / 1); [0] or [4] 4 or more: 2 / 3 (full); no gathering 0xB / 0xA; another game 0xC; offline 0xE.
- **Join's enable** (0x022959B0 - 0x022959C8): the selected row's status 0 or 1; anything else plays the refused sound (Join grey).
- **The name**: the row's 0x029D0344 calls GetFriendScreenName for one pid. Cemu's handler cleared 11 names (0xF2 bytes) whatever
  the count; one name's IPC buffer is 0x80 bytes with the pid list at +0x20 (FPIpcContext: each vector 32-byte aligned, outputs first),
  so the pid read back 0, matched nobody and the name came back empty (GetFriendMii, the same pid pointer, logged "faked"; the name
  never did). An upstream Cemu bug that only shows with one name and a made-up friend.
- **The greeting balloon**: the row builder (0x02293FC0) calls 0x029CFC94, which looks for the friend's pid in the save's 100 friend
  profiles (`[0x1048EC8C] +0x240`, 0xE8 each) and copies its greeting (+0xA, 17 units: 16 and the end), +8 (-> +0x22) and +4 (-> +0x24)
  into the row's 0x28-byte record; none found: 0 (**0x029CFD68** `li r3, 0`) and an empty balloon. The loaded profile outside the
  Profile scene is the save's own record, `[0x1048EC8C] +0xB0` (0x030C7404; the save loaded when `[0x104976D4]` is set, 0x0300B404's
  fast path), the same layout (the greeting setter 0x030C646C takes 40 units).
- **The game's own presence** (UpdateGameMode, NetSystem +0x98): offline, the host's Create Room sent all its NEX fields 0 and app data
  `00000000 01 00..` ([4] the room's players, set by NETROOM's 0x029E3D24; [1] bit 2 when full).

What 0185 does (level 7 only, `CEMU_SMASH4_NET_FRIENDS_PROBE=7` / `rooms`, while there is no friend server session; one more hook):
- **Notifications** (iosu_fpd.cpp): TimerUpdate, at level 7 with no session, takes the probe's notifications, queues them in the
  notification queue NEX's use and sends them to every client as Cemu does online (the mask's filter, the waiting GetNotificationAsync),
  so nn_fp calls the game's handler. The probe queues one when the other PC's player changes as the game would read it (its presence,
  its name, its Mii, its greeting; a dropped link): 6 when the game's list holds it (GetFriendList answered it, or a 9 was sent), else
  9; held while the game's handler isn't set (SetNotificationMask tells the probe its mask). The list's rows show it at their next
  rebuild (when the list opens, or the 10-s idle refresh).
- **The presence**: while the other PC hosts and the link is up, 0183's joinable presence (this game's id, mode 1, its host itself, the
  made-up gathering 0x7FF0A001) with the host game's own UpdateGameMode fields where it made them (in practice its app data: the
  players, full), carried in the hello. A host of a 0183 / 0184 build: 0183's app data ([0] / [4] 1).
- **The name**: GetFriendScreenName clears the count's names at level 7 (iosu_fpd.cpp), so the pid survives and the other PC's name
  (`Smash4NetName`, PLAYER by default) comes back.
- **The greeting**: each PC reads its own greeting from the save's profile (every 500 ms once the save is loaded; 40 units at most)
  and sends it in the hello, again when it changes (the Profile screen's greeting edit reaches the other PC within a second, as 0184's
  name does). The hook at **0x029CFD68** gives the other PC's pid its own greeting (16 units and the end, +0x22 / +0x24 from its
  profile's +8 / +4) and 1; an empty greeting: found, empty (the game's own empty balloon); no greeting came (an older build) or any
  other pid: 0 as before. Only the row's record is written, **never the save**.
- **The Mii square**: unchanged. nn_fp's GetFriendMii already gives the other PC's own account Mii (0183); drawing it needs FFL's
  resources, which Cemu doesn't have offline (inferred: the same blank square as the Profile screen's, 0184's Mii diagnosis).
- **The checklist** (`smash4_friends_probe.txt`): "the other PC offered in the friend list (it hosts; 0185: the presence the game
  read)" is yes only when GetFriendPresence gave the game a presence the list's classifier (modelled) puts at 0 / 1, not from this
  PC's own state (0183 counted any nn_fp call that built the friend). A new line gives the notifications sent, the presence reads and
  the last one's status, the greetings shown, and each PC's greeting.
- **The hello grows** (a tail after 0183's: 0x85, the game's presence, the profile's greeting with +8 / +4; a 0183 / 0184 build reads
  past it): **the netplay hello is bumped to 0101-0185**, so the F4 netplay refuses a 0183 / 0184 build paired with this one.
- **Logged** (`[fp] 0185`): the install (81 words, the hook) or why not ("pass 7 as 0183"); the game's handler and its mask; each
  notification (6 / 9, why); each presence the game read and the list's status (modelled); each greeting shown; this player's greeting
  read / changed; the game's own presence. **81 code words checked, all or none** (one not as read: pass 7 stays as 0183).

Checked here (0185):
- `rollback_store_test.cpp` `TestFriendsProbe0185`, with the game's friend manager (list fill, handler, entry update), the list's
  classifier and Join's enable modelled from the code, the other PC on an in-memory room link: (A) the hello's tail (the presence, the
  greeting cut at 40; an older hello reads as before; a cut tail as none); (B) the install (a 0185 word not as read: pass 7 as 0183, the
  site untouched; as read: 2 hooks, the protocol 0101-0185, the build "0185 local"); (C) the guest: the manager starts before the
  other PC's hello (9: added, Join off), its list read again (listed), the host's Create Room (6: in a room to join, the host game's own
  app data, **Join on**), its room full (status 2, Join off) and not, a host of an older build, the name through the IPC buffer model,
  the greeting in the row's balloon (16 units, an empty one, none from an older build, another friend's row; the save byte-for-byte
  untouched), this player's greeting from the save (not loaded: none; loaded; changed: sent again; 45 units cut at 40), the game's own
  presence carried, a dropped link (Join off) and back, the checklist (NO before the game read, yes after), a handler not set yet
  (held). **Without the fix** (D: a 0185 word not as read, Cemu's 11-name clear) 5 fail: the presence read again; Join on; the name;
  the greeting; the checklist's offered from the game's read. The 0183 test's checklist line and the hello / build expectations
  (0101-0185, "0185 local") follow.
- `iroh_link_test.cpp` `TestRoomLink`: the largest 0185 hello (370 bytes) whole and in order through 30 % loss.
- `check_gameplay_sites.py`: 81 0185 sites.
- A fresh tree of 29f2f1f + 0101 - 0185 (85 patches): the rollback store test all passed (the 0185 checks; without the fix 5 fail), the net mapping test all passed, `TestRoomLink` passed (built against the tree's Smash4Net.cpp; the rest of `iroh_link_test` not run here: the iroh cargo build ran out of disk), `check_gameplay_sites.py` 0 of 2039 sites differ on both exes, `check_loaded_words.py` 1463 words, 0 ERROR on both exes (no 0185 word at an import relocation), the python tests and `bat_paren_check` (96 bats, 0 ERROR) pass.

The field run (one PC, two Cemus; docs/with-friends-piggyback.md 18.9): as run 128, then on the guest the host's entry shows HOST, its
room (Join lit) and its greeting; Join puts the guest in the room. Inferred until then: that the list's rows show the change at their
next rebuild (not traced live); that the balloon draws the record as the game's own profile path leaves it; the Mii square stays
blank (FFL).

### 0186: an even 60 fps on both sides in netplay (run 129: the host choppier than the guest; `CEMU_SMASH4_NET_CLOCK`)

Run 129 (the 0183 kit, F4 bats, two Cemus on one PC, the rematch worked; docs/rollback-phase3.md "Run 129"): the host never rolled
back, stalled or paced, yet its window (the left one in the clip, confirmed) jumped 76 times in 11 s against the guest's 14 and ran
about one video frame behind it. What the logs show (proven unless marked):
- **No frame was slow in the battle.** The host's 17.9 ms "frame ms" average is the whole log, menus and loading included (a 21 s
  block before the first session); session 2's battle blocks average 16.63 ms on both sides. Live saves 0.72 ms avg, 1.3 - 2.0 ms max
  (10.3 ms only at a session's first frame); the GekkoNet update 0.65 ms; checksums 0.03 ms; 0063's presents 600 per 600 frames at
  60.11 a second, none over 20 ms in any battle window on either side. The blocks over 40 ms are the session starts (frames 3 - 9),
  the attribution (frames 120 - 122, the countdown), the match's end (3747) and the results / loading after it: 4 late presents over
  25 ms in the host's two battles (25 - 32 ms). So not the save, GC, the link, audio or shaders.
- **The frames were uneven on both sides.** Every 60-frame block's longest frame is 19.2 - 21 ms on both sides, all match long.
  Both Cemus ran Cemu's VSync "match emulated display" (the swapchain line: setting 3, fifo): the emulated vsync comes from the
  display's vblanks through `LatteTiming_NotifyHostVSync`'s ladder, which lets a vblank through when 1 / 60.12 s has passed since
  its last point. On a 60 Hz display every vblank passes (60.00 a second); the logs' 60.11 - 60.15 a second (the blocks' 16.67 /
  16.67 / 16.56 ms pattern) is the ladder's own rate, so the display refreshes faster than 60.12 Hz, and each emulated vsync waits
  for the first vblank after the ladder's point. Inferred from the longest frames (19 - 21 ms, never 20.8+ in most blocks): a
  ~165 Hz display, where the frames are 12.1 and 18.2 ms (one in four short); 144 Hz would give 13.9 / 20.8. The model in
  `net_mapping_test.cpp` (Cemu's ladder copied) gives 0 % of the emulated vsyncs within 0.5 ms of 16.67 on 144 / 165 Hz, 99 - 100 %
  on 60 Hz.
- **Why the host, not the guest.** The game's frame pacer counts vsyncs (0x1042B9C4, fed by GX2's vsync callback 0x033F3B78) and
  resets the count each pass at 0x033FA788 (0x033F3868), after the pass's wait for the scene render's done event (0x033FA75C ->
  0x033026E0, lr 0x033026F0). The `[det]` lines' "catch-up steps suppressed" is a pass that saw a vsync land between that reset and
  its catch-up test (0x033FA82C), i.e. inside its draw side and step: in session 2 the host 600 of 600 passes in every window, the
  guest 0 (after 209 in its first 600 frames); in session 1 both 600. Offline (phase 1) it is 0: the logic thread waits for the
  render at the top of the pass and the vsync comes during that wait. So the host's logic thread ran late against the vsync all of
  session 2 (it didn't wait at the top; the vsync fell in its work), the guest's on time. Inferred: a late pass needs its work done
  by the next emulated vsync, and with 12.1 ms frames among the 18.2 ms ones it misses some: that present shows the old frame, the
  next one two steps at once (the clip's repeats then jumps; the left window a frame behind). Which phase a side settles in looks like
  chance (a stall or a hold can move it); with even 16.67 ms vsyncs neither phase misses (the model: a 14 ms pass on the 165 Hz
  ladder 921 repeated frames a minute, on an even clock 0).
- **The guest's pacing did nothing but hold.** The guest was ahead on every frame of session 2 (13,965 frames "stretched", 4.6 s in
  all, frames ahead up to 7.5 at the start), yet never got level: 0125's stretch is a 0.27 ms sleep in the step, and the game's wait
  for the vsync swallows it. Its 55 whole-frame holds (each a skipped vsync, a hitch on the guest) were the only correction.
- **Two Cemus on one PC**: both windows share the display's vblanks (the cause above happens on any display that isn't 60 Hz, one
  PC or two) and the CPU (run 82: a 1-frame batch 6 - 9 ms there). What is left on two PCs: the same uneven vsync on any 144 / 165 /
  240 Hz display, the guest-ahead imbalance at every start, and 0125's holds.

What 0186 does (Cemu runtime hooks only: no game word is hooked, no exe changed):
- **The even clock** (`CEMU_SMASH4_NET_CLOCK`, host / join / online; read with the netplay settings): `auto` (the default) measures
  the display's first 120 vblanks when Cemu's VSync is "match emulated display"; a 60 Hz display (59 - 61 Hz) keeps them (they are
  already even); any other rate, Cemu's own timer, or no vblank within 2 s of the setting, gets the even clock: a thread of its own signals the emulated
  vsync (`LatteTiming_signalVsync`, as the display's vblank thread does) at start + n x 1 / `CEMU_SMASH4_NET_CLOCK_HZ` (60; 50 - 75),
  absolute deadlines (a late wake never moves the next), on a high-resolution waitable timer to 1.5 ms before, then yielding; after
  a stall of more than 2 frames it starts again from now (no burst). While it runs `LatteTiming_NotifyHostVSync` and
  `LatteTiming_HandleTimedVsync` signal nothing (Cemu's queries / readbacks still run on its timer). `timer`: always the clock;
  `display`: always Cemu's path; `off`: 0186's clock not used (the measures stay). On a 165 Hz display without VRR the picture is
  still shown on 6.06 ms vblanks (a steady 3-3-3-2 pattern, any 60 fps video's), but every game frame is 16.67 ms, so no pass misses
  its vsync; with G-Sync / FreeSync, or at 60 / 120 / 240 Hz, the presents are even too.
- **The pacing on the clock** (`Session::Pace` -> `Game::PaceClock`, `Smash4Net::ClockPacer`): the side GekkoNet says is 0.6 frames
  or more ahead runs its clock 1.5 % slower (16.92 ms frames, still even) until it is 0.2 or less ahead; no sleep in the step. A whole
  frame is held only if it is 2.5 ahead for 120 frames in a row (a safety; the model never needs it). Off the clock (`display`,
  `off`, or a replay) 0125's sleep and holds as before. The model: from 1.3 / 3 frames apart, one PC and +-50 ppm, 0 / 60 ms round
  trips: level in 60 - 172 frames, 0 holds, every frame 16.67 or 16.92 ms; 0125's model 1 - 3 holds and no convergence under 1.5.
- **The measures** (every 600 frames, `[rb] ... 0186:` in smash4_probe.log, both sides; the session's totals after `[rb] session N
  totals`): the emulated vsync's source (and for the clock: fired, late avg / max, restarts, slowing now, the timer kind);
  histograms (counts per bin, avg, max) of the presents' intervals at Latte's swap (with the share within 16.17 - 17.17 ms), the
  emulated vsyncs' intervals, the display's vblank intervals (when Cemu has them), the logic step's wall time (the scene step to the
  catch-up test: the netplay boundary, the save, a rollback batch and the game's step) and the live saves' wall time. The `[net]`
  line's pacing adds "0186: on the even clock N frames, its period lengthened on N, slowing started / stopped N times, held whole
  there N; frames ahead now X". The stalls and 0125's stretches / holds are the `[net]` line's as before.
- **The delay**: unchanged. 0186 holds no input back and adds no frame of buffering: the delay (2, auto's floor; run 129 ran at 2 on
  both sides), the window, 0143's late input and the auto delay's rule are as they were. The clock's 1.5 % on the side ahead lasts
  about a second after a start (0.25 ms a frame) and balances the frame advantage, which shares the prediction between the sides
  (the host stops being the one that never predicts); the input-to-screen time of each side's own presses does not change. Not
  done: a lower delay floor (the run-88 policy stays; 0186 gives no evidence for 1).
- **Rollbacks' cost: measured, not cut.** Run 129's guest: restore 1.57 ms, a re-run frame 1.06 ms plus its save 0.68 ms (a 1-frame
  rollback about 3.4 ms), live saves 0.72 ms (0.49 of it the write watch). The host's choppiness came with 0 rollbacks, so they are not
  its cause, and every frame had over 6 ms to spare. The candidates (fewer saves where no rollback can reach, a cheaper write watch,
  the draw side left out of re-run frames but the last) each change what GekkoNet's save / load mapping or the re-run's draw path
  relies on and none could be proven safe here without a field run, so none is in 0186; the new step and save histograms are the
  baseline for them.

Settings: `CEMU_SMASH4_NET_CLOCK` = `auto` (default) / `timer` / `display` / `off`; `CEMU_SMASH4_NET_CLOCK_HZ` (60). The netplay
hello's protocol is unchanged (0101-0185, 0185's): a 0186 side plays a side without it (each runs its own clock; the pacing reads only
GekkoNet's frame advantage). The build's patch number (`SMASH4_PATCH_LAST`, the hello's info-only `~build`) is 0186.
Cemu's `LatteTiming.cpp` gets three calls (`LatteTiming_signalVsync`: the vsync timed; `LatteTiming_NotifyHostVSync`: the
vblank measured, nothing signalled while the clock runs; `LatteTiming_HandleTimedVsync`: its signal skipped while the clock runs).

The first Actions build of 0186 (8af599a) failed on MSVC: the clock pacer's counter was named `far`, which Windows' headers
define as an empty macro (`uint32_t far = 0;` became `uint32_t = 0;`). It is `farRun` now, and `run_rollback_store_test.sh`
compiles `Smash4Net.cpp` with `-Dfar= -Dnear=` so a fresh tree catches the next one (the old patch fails there at the same lines).

Checked here (0186):
- `net_mapping_test.cpp` `TestClock0186` (the timing model): auto's choice (60 / 59.94 Hz -> display; 120 / 144 / 165 Hz and none ->
  the clock); Cemu's ladder on 60 / 120 / 144 / 165 / 240 Hz displays (0.3 ms wake jitter) against the clock (100 % within 16.17 -
  17.17 ms, no drift, still even while slowing, a restart after a stall); the pipeline (a pass 1 ms after its vsync, 9 / 14 ms of
  work: 921 repeated frames a minute on the 165 Hz ladder at 14 ms, 0 on the clock at either); the pacing model (two sides on their
  clocks, GekkoNet's advantage history, 1.3 / 3 frames apart, 0 / +-50 ppm, 0 / 60 ms: level, no hold, every frame even; 0125's
  holds). `TestPeersClock0186`: two real GekkoNet game sessions with the clock in force: every live frame paced through
  `PaceClock`, no 0125 sleep, the same states.
- `rollback_store_test.cpp` `TestNetClock0186` (the probe): off, not netplay, auto on Cemu's timer (the clock at once) and with
  the vblank thread silent (the clock after 2 s), auto on a 60 Hz display (kept) and on a 165 Hz one (the
  clock: 30 vsyncs in 500 ms through `LatteTiming_signalVsync`, Cemu's sources silent), the pacing's stretch, the histograms and both
  lines. The tests before it run with `CEMU_SMASH4_NET_CLOCK=off` (their fake games run unpaced, with no vsync for the clock to slow).
- The game words the reading cites (the pass at 0x033FA70C - 0x033FA83C, the wait 0x033026CC - 0x033026FC) are the same in both exes
  (`ppcdump.py`), and `importname.py` names none of 0x033FA714 / 0x033FA788 / 0x033FA828 / 0x033026F0 (no import thunk). 0186
  hooks no game word.
- A fresh tree of 29f2f1f + 0101 - 0186 (86 patches, 0185 included): the store, net mapping and iroh link tests (all passed),
  `check_gameplay_sites.py` (0 of 2039 sites differ), `check_loaded_words.py` (0 ERROR), the tools' tests (OK) and the bats' check
  (96 files, 0 ERROR).

The field run (one PC with two Cemus, then two PCs; nothing else changed in the bats): in both probe logs
- `[net] 0186: the frame clock ...` and either `auto: the display's vblanks every X ms (Y Hz), not 60 Hz` with "the even frame
  clock: the emulated vsync every 16.667 ms", or "a 60 Hz display, its vblanks kept";
- the 600-frame `0186:` line: the emulated vsyncs and the presents within 16.17 - 17.17 ms 99 % or more on the clock (run 129: the
  longest frame 19 - 21 ms in every window), the clock's lateness under 0.5 ms avg; the display's vblanks naming the refresh rate;
  the logic steps (how much of 16.67 ms a frame uses on each side) and the live saves;
- `[det]`'s "catch-up steps suppressed" on each side (the phase; with the clock either value should look smooth);
- the `[net]` pacing: "held whole" 0 (run 129's guest: 55), frames ahead under 1 after the first seconds, "0186: on the even clock"
  on every live frame; the rollbacks and stalls no higher than run 129's at the same delay;
- the delay chosen (2, as run 129);
- a clip of both windows: no jumps on either side (run 129: 76 on the host, 14 on the guest). If one side still jumps with
  "the even clock" in force, its logic steps' histogram says whether frames ran over 16.67 ms.

### 0187: Quit in the waiting stage keeps the room (back to the room's character select); the waiting stage's probe (`CEMU_SMASH4_ROOM_QUIT`)

The user: Quit from the waiting stage should keep the room up and put the host back on the character select, its fighter and stage
choice reverted, so the rules can be changed before the match; the guests go back to the character select too. Today's Quit is the
room's leave itself (run 127: the 0x9A, phase 7 -> 0xB, Cleanup, 0xC, TerminateStart). Netplay changes stay Cemu runtime hooks; the
exes unchanged; nothing runs in a battle and nothing adds input delay (menu code; the host's message rides 0183's room channel).

What was read (cross_f v288 and be400445: the 72 words the same in both, none at an import relocation; with-friends-piggyback.md 20):
- **The waiting stage's ingame call** (SystemIngameCallScene) gives its scene result in **0x02859720**: +0x188 -> 6, +0x18C -> 4,
  +0x18B -> 0xA, +0x189 (left through the pause menu) -> by the pause item +0x19C (stored at **0x0285A4A4**): 4 -> 7; 5 (the leave:
  Quit) -> `bl 0x02859680`, then **0x02859890 `li r3, 4`**; else 5; +0x18A (the battle) -> 1; none set -> 9 when MODE +0xB1C is set
  (0x028598F0 -> 0x02FFC910), else 0. The pause menu's leave path (items 4 / 5): a sound, 0x029EF23C(NETROOM, 0x30) (this PC's 0x10 /
  0x20 cleared: a 0x9A), then +0x189 = 1 and the end state 0x0285A8EC (+0x18D = 0, the fade).
- **0x02859680 acts only when MODE +0x68 (the menu mode) is 0x37** (0x02FFC41C `xori r12, r12, 0x37`): it calls 0x02869680, the
  tournament's report. With Friends is 0x17 / 0x18, so it does nothing there: **the design's fallback hook at 0x02859810 is not
  needed** (the leave's 5 is not what tears the room down; the friend sequence's handler is).
- **The friend sequence's handler after phase 7** (**0x021787D0**, the result byte `+0x27D5` of 0x0300134C's object): 1 -> phase 8,
  7 -> 4 (+0x98 0) or 5, 4 / 6 / 0xA -> 0xB (the leave: Cleanup, TerminateStart), **9 -> 4**, the room's character select, pushed at
  phase 4 with the sequence's +0xBC as its parameter (0x021799AC / 0x021799B4); +0xBC is 0 after every select result (0x0217867C),
  phase 0xA sets 3. The select's "fresh entry" test 0x0204EAEC takes 0 / 1 / 6 (the CPU defaults reset, scene +0x150 = 0).
- **The waiting stage's exit** 0x02FD8FE8 (the result read at **0x02FD903C**): 7 / 9 -> the room's clean-up 0x029EF244
  (0x029DA8BC(ctrl, 0), 0x029EF23C(0x30): the flags cleared and a 0x9A, 0x029E6998); every other result but 1 -> 0x02A4C83C(0).
- **MODE +0xB1C is the game's own "back to the select"**: the rules watcher 0x02A5C474 sets it (0x02A5C630) when the host's record's
  rules (+0x14F, +0x155 - +0x157) differ from this PC's copy (NETROOM +0x137B5 = 1 at 0x02A5C568; the copy taken, a popup); the ingame
  call's update (0x028595AC) then takes the end state and its result is 9; the stage select (0x02246340) ends with 4 (-> phase 4); the
  select's confirm clears it (0x02178714 / 0x02178718). 0x02FFC910 has those three callers only.
- **The start machine** (the waiting stage's object +0x3A4, a state stack: [+0x40] the index, 0x03400324) runs each frame from
  0x02FDC244; state 1 (0x02FDB4C4; its setter 0x02FD9478) holds while NETROOM +0x137B5 is set (0x02FDB4F0), else sets 0x10.

What 0187 does (level 7, `CEMU_SMASH4_NET_FRIENDS_PROBE=7` / `rooms`, with 0183's pass 7 placed; 6 hooks):
- **H1 0x02859890** (`38600004`): while this PC is in a room through the bridge (its block on) and the With Friends sequence is in the
  waiting stage (phase 7), the leave item's 4 becomes **9**: the exit's clean-up (the 0x9A: this PC's 0x10 / 0x20 cleared on every
  PC) and phase 4, the room's character select, with the room kept: no Cleanup, no TerminateStart, no "player left". Anywhere else
  (not in a room, the stage select, `CEMU_SMASH4_ROOM_QUIT=leave`): the game's 4 (the leave).
- **The host's quit takes the guest back**: when this PC hosts and the other PC is in its room, a **'Q'** (the host's station, a
  count) goes on the room link (in order, once). The guest takes it only from its own room's host, sets MODE +0xB1C on its game thread
  (the next lib::net update) while in the stage select or the waiting stage (phases 5 - 7), and the game takes it back through its
  own rules-change path (the waiting stage: 9; the stage select: 4). The handler's 9 puts MODE +0xB1C back to 0 when 0187 set it; a
  +0xB1C the game had set (a rules change) is left for the select's confirm. A guest's own Quit sends nothing (the host stays).
- **The picks**: the select is re-entered as on a first visit (the parameter 0, the fresh-entry path) and the stage is picked again
  after the next confirm (phase 5). **Whether the fighter is cleared is not confirmed** (D's slots may keep the last fighter): the
  probe logs D's slots and the stage pick at the quit and on the select 3 s after, and says "NOT cleared by the game" when they're the
  same. If the run shows them kept, the next stage clears them.
- **A rules change after the quit** reaches the guest through the game's own path (proven by reading): the host's record's rules
  travel in its 0x92; the guest's rules watcher sets NETROOM +0x137B5 and MODE +0xB1C, and the guest's next waiting stage holds state
  1 until the copies agree; 0177's first-frame copy stays the backstop. The probe logs +0x137B5 and each station's record rules.
- **`CEMU_SMASH4_ROOM_QUIT`**: `css` (the default) / `leave` (the base game's Quit: 4, no 'Q' sent or taken); anything else: css.
- **The netplay hello is bumped to 0101-0187** (a room protocol change: a 0185 / 0186 guest ignores the 'Q' and stays in the waiting
  stage for a host that left it), so the F4 netplay refuses a 0185 / 0186 build paired with this one.
- **The probe** (`[rm] 0187` lines, logs only): the start machine's state at each change with every station's +0x126 / +0x128 /
  +0x138 (named 0x10 / 0x20 / 0x80 / 0x800 / 0x40), NETROOM +0x137B5 and the record rules, the present count and the timer +0x400;
  R +0xE860 - +0xE870 (the slot maps at +0xE867 / +0xE86B) each second when it changes; the state 1 setter's calls (P5 0x02FD9478);
  the pause item (P1), the result byte and the next phase (P2), the exit's result (P3); the bytes that change between successive 0x92
  / 0x95 of one station, sent and delivered (8 bytes per range, 12 ranges per line); the picks. These answer run 127's missing 0x10
  (only three 0x9A: state 1 never ran, or +0x137B5 held it) and the character select's ready (a byte of the 0x92's station part).
  A summary line `0187 (Quit keeps the room): ...` in `smash4_friends_probe.txt`. 72 code words checked, all or none ("NOT placed":
  Quit leaves as the base game).

Checked here (0187):
- `rollback_store_test.cpp` `TestRoomQuit0187` (the ingame call's result, the handler and the exit modelled by their hooks; the other
  PC on an in-memory room link): (A) the install (a word not as read: not placed, every word untouched; as read: 6 hooks, the protocol
  0101-0187); (B) not in a room: 4, each hook's displaced instruction (the pause item stored, the result byte, the exit, mflr); (C) the
  start machine's states, the room each second (only when it changes), the state 1 setter; (D) a 0x92's changed bytes (per type and
  station, sent and delivered, a longer message); (E) the host: 9 and one 'Q' to the other PC, the handler's 9 -> phase 4 (+0xBC 0),
  the picks 3 s later (the same: "NOT cleared"; changed: said), the exit's 9 / 4, the handler's other results, the stage select: 4,
  the other PC not in the room: 9 and no 'Q'; (F) the guest: the 'Q' -> MODE +0xB1C on the next frame (the waiting stage, the stage
  select), put back by the bounce's 9; on the select: nothing; already set by a rules change: kept; another station's 'Q' ignored; a
  cut 'Q'; its own Quit sends nothing; the summary line; (G) `leave`, an unknown value (css), level 6 (off: the game's 4). **Without the
  fix** (`leave`) 3 fail: the host's Quit back to the select; the other PC told; the guest taken back. The hello / build expectations
  of the earlier tests follow (0101-0187, "0187 local").
- `check_gameplay_sites.py`: 72 0187 sites.
- A fresh tree of 29f2f1f + 0101 - 0187 (87 patches): the store test all passed (the 0187 checks; without the fix 3 fail), the net
  mapping and iroh link tests all passed (the iroh crate's existing build, not rebuilt), `check_gameplay_sites.py` 0 of 2111 sites
  differ on both exes, `check_loaded_words.py` 1534 words, 0 ERROR on both exes (no 0187 word at an import relocation), the tools'
  tests (OK) and the bats' check (96 files, 0 ERROR).

The field run (one PC, two Cemus with `F6_host.bat` / `F6_join.bat`, as 18.9; docs/with-friends-piggyback.md 20.8): both in the
host's room, pick fighters and a stage to the waiting stage; the host pauses and Quits; both should be on the character select with
the room kept; the host changes a rule; both pick again and start. The `[rm] 0187` lines and the summary line answer it.

### 0188: Miiverse selectable in the room, Minecraft World's biome the same on both PCs, the random pick fixed, a seed per match (`CEMU_SMASH4_SEED=match`)

The user: the online room doesn't let Miiverse be picked (and offline Miiverse shows nothing even on the main build: it may load
empty, but nothing may try to reach a server); Minecraft World can be picked but "always gives the other player their stage pick"
and has to come out with the same biome on both PCs, chosen once per match; every F4 match has the same random events (the bats fix
the seeds). Netplay changes stay Cemu runtime hooks; the exes unchanged; nothing adds input delay or buffering (the new values ride
the set-up's messages that already go before the battle loads; nothing new is waited for).

What was read (cross_f v288 and be400445; the 73 words of the Miiverse / pick / folder / room tables the same in both, none at an
import relocation; the cave's 16 be400445 only):
- **Miiverse** is UI id 0x2E (0x030A9B54 `li r3, 0x2e`), kind 0x17 (Omega 0x45). StageSelectScene's ctor 0x0223FC8C clears its
  +0x249 (the Miiverse panel's "selectable") when NETROOM's online byte is set (**0x0223FCD0** `bl 0x029EDF64`: [r3 + 0x137B3]) or
  `[[0x102F7184] + 0]` isn't 0 (0x0223FCF0); with +0x249 0 the panel plays "lock". The net sequence base (**0x02177E10**) and the
  non-chooser's pick (**0x03014F48**) take Miiverse's id out of MODE's four random draw bags (+0xA4 / +0xB4 / +0xC4 / +0xD4, word 1
  bit 0x4000; 0x02FFC644 / 0x02FFC710 return at once on 0xFF: 0x02FFC604 `cmpwi r4, 0xff; beqlr`), and the three random pickers
  (0x030197FC, 0x03019FD8, 0x0301A5F8) clear bit 0x2E again when the online byte is set (six calls: **0x03019A24, 0x03019EA8,
  0x0301A1F4, 0x0301A4E0, 0x0301A810, 0x0301AAF8**). The posts: the loader starts from the stage select only when 0x02FFA61C (a net
  type, not a replay) is 0 (**0x0264FFAC**, behind the kind tests 0x17 / 0x45); the stage's sub-object [1] reads posts only when the
  loader's state is 2 (**0x024EA08C** `bl 0x0264FE20`), else it returns before any RNG or object. Offline, with Cemu offline, the
  loader never gets to 2 (the user's empty Miiverse).
- **The random pick (0152's draw)**: the select's confirm writes the block at r1 + 8: +0 the panel pressed (0x02245BAC `stb r29`; 0
  for Random, 0x030A9B24 `li r3, 0`), +1 the stage (Random resolved), +2 1 normal / 0 Omega (0x02245BC0). 0152 compared the blocks
  with 0x030A9B54's id, which is Miiverse's: **a Miiverse pick always lost, and a Random press counted as a pick**. The draw's seed was
  the two set-up numbers and the blocks only: the same pair of picks gave the same winner every session.
- **Minecraft World** (UI id 0x38, kind 0x80 on be400445; the vanilla exe turns kind 0x80 into Battlefield): be400445's biome cave
  (0x02D1FDD8 -> 0x04B7F000, `tools/biome_select_cave.py`) picks one of 12 folders (`NewStage01`, `_forest`, `_savanna`, `_taiga`,
  `_tundra`, `_shore`, then the `_off` hazards-off ones) at the stage setting build (LR 0x03158060) from **each PC's own** held buttons
  (L + R / up / right / down / left, ZL or Z hazards off) or its own time base (`mftb`), stores it at [0x04B7F158] and uses it at
  **0x04B7F144** (`slwi r9, r9, 2`) on every kind-0x80 path (the setting build, a window hit, the prefetch). Omega (0x81) is plains
  without the cave. So both PCs drew their own biome: different stages under one match.
- **The stage path** 0x02D1FDA0 (a leaf) loads the folder's format (`stage/melee/%s`, `stage/end/%s`, `stage/other/%s`) into r4 and its
  name into r5, then `crclr cr1eq` (**0x02D1FDE0 / 0x02D1FDF4 / 0x02D1FE08**) and the tail call to sprintf.
- **The room's resolution** (the room's host, 0x029E9D38) stores the winning station at **0x029EA3FC** (the winner's record r3, its
  block at +0x54) or **0x029EA418** (the fallback: r28's own block at +0x5C).
- **The seeds**: SEED_SITE 0x02D87E00 (r4 the battle seed, then 0x0337413C) and CLOCKSEED_SITE 0x033740D8 (its caller 0x033741B0, the
  clock seed of RNG instance 1). The F4 bats set both to fixed numbers, so every match drew the same.

What 0188 does (hooks with HookExact; a `bl` hook makes the call itself when its gate is off):

| Hook | Site (word) | In | Does |
|---|---|---|---|
| H1 | 0x0223FCD0 (`487AE295` bl 0x029EDF64) | the room | 0: the select doesn't lock Miiverse (the second gate still runs; logged) |
| H2 x6 | 0x03019A24 / 0x03019EA8 / 0x0301A1F4 / 0x0301A4E0 / 0x0301A810 / 0x0301AAF8 (bl 0x029EDF64) | the room | 0: Random can land on Miiverse |
| H3 / H4 | 0x02177E10 (`48F31D45`) / 0x03014F48 (`48094C0D`) (bl 0x030A9B54) | the room | 0xFF: the bags keep Miiverse |
| H5 | 0x0264FFAC (`489AA671` bl 0x02FFA61C) | the room, netplay | 1: the posts' loader never starts (no olv request) |
| H6 | 0x024EA08C (`48165D95` bl 0x0264FE20) | the room, netplay | 0: the posts area always empty (the same on both PCs, no RNG) |
| H7 | 0x02246170 (`486C706D` bl 0x0290D1DC) | netplay, the room | the pick logged; a Minecraft World pick takes this PC's held buttons (the request) |
| H8 | 0x04B7F144 (`5529103A` slwi r9, r9, 2) | be400445's cave only | a shared biome armed: r9 and [0x04B7F158] the shared index |
| H9 x3 | 0x02D1FDE0 / 0x02D1FDF4 / 0x02D1FE08 (`4CC63182` crclr cr1eq) | netplay, the room | the folder recorded at the setting build (stage.folder=) |
| H10 / H11 | 0x029EA3FC / 0x029EA418 (`995C0660` stb r10, 0x660(r28)) | the room's host (pass 7) | the biome decided and sent ('d') |

- **Miiverse in the room**: with the bridge's block on (0180's `s_fp6Room`: Create Room / Join to the teardown) H1 - H4 answer as
  offline, so the panel is selectable and Random / the per-station fill can draw it. H5 / H6 keep its posts off in the room and in
  netplay: nothing on the stage talks to a server (Cemu stays offline; nothing connects to Nintendo or Pretendo), and the stage is the
  same on both PCs (its posts area empty).
- **The random pick**: Random is +0 == 0x030A9B24's id (0), not Miiverse's. The draw's seed mixes both link nonces in (the host's and
  the guest's, from the F2 hello): a new session gives a new winner for the same picks; the same on both PCs. The 0152 lines say the
  pick's kind (`(the stage kind 0x17: Miiverse)`, `(a Random press)`, past the kinds' limit).
- **This match's seed** (`Smash4Net::MatchSeed(hostSeed, guestSeed, matchIndex)` in Smash4Net.h / .cpp, FNV-1a and a finaliser,
  never 0; `MatchSeedPart(S, part)` derives the parts): F2 passes the host's link nonce, the guest's and the set-up number
  (`s_f2Seq`). The host puts S in its 'S' (each: 48 -> 56 bytes; host: 12 -> 20); the guest takes it (and recomputes it: "agrees").
  At a netplay battle's seed both PCs use **S as the battle seed and MatchSeedPart(S, 1) as the clock seed**: each match has its own
  random events, the same on both. 0188's room path uses it the same way for the biome (H10: the host's session seed, the other
  PC's station id, the room's round). No 'S' (an older host can't pair: the hello) or a battle with no F2 set-up: the old constants
  0x12345678 / 0x9ABCDEF0 on both. A replay takes the recording's `~seeds`. **A With Friends battle (SETTINGS +0x14 battle mode 0x0D)
  is left alone**: its seeds are the room's (0189's 'S', forced at its arming seed before this runs), so 0188 changes neither seed
  there (`[net] 0188: a With Friends battle ...`).
- **For 0189** (written in parallel; it applies after 0188): its one seed call, `st.seed = RoomMatchSeed(hostSeed, st.k, st.epoch)` in
  `RmmSendStartLocked`, can become `Smash4Net::MatchSeed(hostSeed, st.epoch, st.k)` and its clock seed
  `Smash4Net::MatchSeedPart(st.seed, 1)` (Smash4RoomMatch.h then includes Smash4Net.h; the tests already link Smash4Net.cpp). Not done
  here: 0189's own values and tests stay as they are until it is changed in 0189 itself.
- **`CEMU_SMASH4_SEED` / `CEMU_SMASH4_CLOCKSEED`**: unset or `match` the match's own (above); a number forces it every battle (tests:
  it wins over the match's); `game` the game's own. The hello's `seed=` / `clockseed=` say `match`, `none` or the number (compared).
- **Minecraft World's biome**, once per match: the request is the confirming PC's held buttons as the cave reads them (L + a
  direction a biome, ZL / Z hazards off; byte: 0x80, 0x40 hazards off, 0x10 + the biome when L). F2: the guest's rides 'G' [2]; the host
  decides with the winning side's request (both picked it: S's bit 1 says whose), else **MatchSeedPart(S, 2) % 6** (uniform, 1/6 each),
  + 6 for hazards off; Omega no biome (plains). The decision rides 'S' ([48] the index or 0xFF, [49] its source, [50] / [51] the two
  requests, [52..56) S). The room: the guest's confirm sends 'b' (its request and block) on 0183's room link; the host's resolution
  (H10 / H11) decides from the winning block (S = MatchSeed(its session seed, the other's id, its round)) and sends 'd'; the guest takes
  'd' only from its room host. Both PCs then arm H8: the cave's use loads the shared folder. **H8 is be400445's only**: placed only
  when the 16 cave words and its 12 (or 6) folder names are as read; on cross_f the cave is absent and H8 isn't placed (Minecraft World
  can't load there; the rest the same).
- **`stage.folder=`** in the descriptor (the battle's first frame): the folder of the setting build (`melee/NewStage01_taiga`);
  `Smash4Net::Compare` refuses a different one on the two PCs ("the two games loaded different stage folders ... Minecraft World's
  biome wasn't shared") and lets a missing one through (an older build can't pair anyway). `~stage.biome=` and `~seeds=` are
  information.
- **The snapshot** (read, `RbBuildRegions`): data, the root heap (MEM_ARENA_2's, by the creator 0x03374518, whole), the FighterManager's
  heap and the one after it, the cave range (0x04B77E20 to the text's end: both caves and their data, the biome pick and the block
  tables included), the effect / animation heaps. Whether Minecraft World's gimmick objects and Miiverse's stage heaps are inside is
  not provable from the code (they are made from the stage's heaps at run time). **Logged, not widened**: at the battle's frame 120 a
  `[st] 0188: the snapshot and this stage` line lists the expanded heaps seen made outside the regions and where each Minecraft
  World block wrapper lives (`RbRegionName`); anything OUTSIDE is measured first, then added (`CEMU_SMASH4_RB_REGIONS` meanwhile).
- **The netplay hello is bumped to 0101-0188** ('G' / 'S' grew; the room link's 'b' / 'd'), so a 0187 build can't pair with this one
  (with 0189 on top: 0101-0189; 0189's patch got a context refresh for 0188's lines, nothing else in it changed).
- **The bats**: F4.bat, F4_host.bat, F4_join.bat set `CEMU_SMASH4_SEED=match` / `CEMU_SMASH4_CLOCKSEED=match` (a commented line shows
  how to force the old numbers). F1 - F3 and the N / P bats keep their fixed seeds (their netplay has no F2 'S').
- **The lines**: `[mv] 0188` (the install, H1 with the online byte and the second gate, H2 - H6), `[st] 0188: pick: block ...; request
  ...` (H7), `[mc] 0188: biome: ... source ...` (the host's decision), `[mc] 0188: biome from the host ... recomputed here: agrees`,
  `[mc] 0188 H8: the biome cave's use ... -> the shared N`, `[mc] 0188: the stage setting build ...: stage/melee/NewStage01_...`,
  `[net] 0188: this match's seed ...`, `[net] 0188: this netplay battle's seeds (...)`, `[read N] 0188: the clock seed -> this match's
  ...`, `[st] 0188: the snapshot and this stage ...`; with the friends probe a summary line `0188 (the room's stages): ...`.

Checked here (0188):
- `rollback_store_test.cpp` `TestStages0188`: (A) nothing on: nothing placed; (B) the room: 16 hooks with the cave (18 with pass 7), every one's answer
  (Miiverse selectable, the pickers, the bags' 0xFF, the loader, the posts), out of the room every hook's own call; the vanilla exe
  (H8 not placed, said why); a word not as read (its group all or none); (C) Random 0 not Miiverse (Miiverse drawn like any pick), the
  nonces: different sessions different winners, both sides the same; the kinds' text; (D) MatchSeed: per match, both sides, never 0,
  1000 distinct; the biome draw uniform over 6000 matches; (E) the request from the buttons, the decision, the host's 8 bytes and the
  guest's take (the host's / the guest's buttons, both picked, the seed's draw, 24 matches always agreeing with 4+ biomes, Omega), H8
  armed / not, H7 with the pads; (F) the seeds: a With Friends battle (mode 0x0D) left alone, shared (the clock seed through HLE_ClockSeed), the next match's another, the fallback,
  a number wins (the battle's, then both), `game`; (G) H9 at the setting build and another caller, `stage.folder` compared, the
  snapshot line; (H) the room: 'b' on the host, H10's decision, 'd' on the guest (another station's ignored); the summary line.
  **Without the fix** 5 fail (Miiverse locked in the room; Miiverse's pick always losing; the same winner every session; each PC's own
  biome; the same random events every match). TestF2Each0152's draws use real blocks now (+0 the panel) and the nonces.
- `check_gameplay_sites.py`: 73 0188 sites (both exes) and the cave's 16 where 0x02D1FDD8 branches to it ("absent" on cross_f).
- Each hook word and the word after it: the same in both exes (H8 be400445 only) and no import relocation (`importname.py`: only
  0x02246176, the `lis r3, 0x102f` after H7, a .rodata address half, not an import and not hooked).
- A fresh tree of 29f2f1f + 0101 - 0189 (89 patches: 0188, then 0189 with its context refreshed): the store test all passed (0188's
  and 0189's), the net mapping and iroh link tests all passed (the iroh crate's existing build), `check_gameplay_sites.py` 0 of 2214
  sites differ on both exes, `check_loaded_words.py` 1656 words, 0 ERROR on both exes, the tools' tests (OK) and the bats' check (96
  files, 0 ERROR). (0101 - 0188 alone, before the rebase: the same, 2184 sites, 1626 words.)

The field run (one PC, two Cemus): **F6_host.bat / F6_join.bat** (the room): Miiverse can be picked and plays empty; Minecraft World
picked by each side several times (sometimes holding L + a direction): the same biome on both screens. **F4_host.bat / F4_join.bat**:
the same with Minecraft World (each side's pick, held buttons, both picking it), random picks over several sessions (the winners
differ), and two or three matches in a row (the random events differ: items, Smashville's balloon, Final Smash ball spots). The
`[mv] / [mc] / [st] / [net] 0188` lines and the descriptor's `stage.folder` / `~stage.biome` / `~seeds` answer it.
### Build record: 0183 (the With Friends room on two PCs)

- Actions run 48952392471 (16785f8): success. Kit artifact 16607986847 (sha256 fd3f2527...); main artifact 16608081646 (sha256
  ff9951fc...). Cemu.exe sha1 b1d17f4a... in both.
- built-from-commit 16785f8; patches-applied ends with 0183; every bat (F6_host.bat / F6_join.bat new, zipping to `..._logs.partial.zip`
  first) and the guide match the repo; the hello is `0101-0183`.
- The hooks 0x029EE3B8, 0x029E65A4, 0x030B68B8, 0x029EBFC4, 0x029EB730, 0x0339C25C and 0x033949DC read the same in cross_f v288 and
  be400445, and none is an import relocation.
- A fresh tree of 29f2f1f + 0101 - 0183 (83 patches): every test and check passed before the push.
- Sent as `cemu-smash4-0183-friend-kit-F6.zip` (sha1 836c0655...), for run 128 (two Cemus, one PC: the guest's list stale; fixed in 0185).

### Build record: 0184 - 0187 (the Profile name editor, the friend list's room, an even 60 fps, Quit keeps the room)

- Actions run 48961247596 (48b0178, 0184 + 0185): success, not sent (0186 followed within the hour).
- Actions run 48962205983 (8af599a, + 0186): **failure** on MSVC: 0186's clock pacer had a member named `far`, an empty macro in
  Windows' headers (Smash4Net.h 509 / 528, C2059). Fixed in d89357f (`farRun`); `run_rollback_store_test.sh` now compiles
  `Smash4Net.cpp` with `-Dfar= -Dnear=` so a Linux fresh tree fails the same way. Actions run 48964248347 (d89357f): success, not sent.
- Actions run 48965391535 (f3b6bd1, 0184 - 0187): success. Kit artifact 16614155974 (sha256 e92371f7...); main artifact 16613233530
  (sha256 3413f5fb...). Cemu.exe sha1 c38bff63... in both.
- built-from-commit f3b6bd1; patches-applied ends with 0187; all 10 bats and the guide match the repo; the hello is `0101-0187`;
  `CEMU_SMASH4_NET_CLOCK` and `CEMU_SMASH4_ROOM_QUIT` are in the exe.
- Hooks checked in cross_f v288 and be400445 (the same words, no import relocation): 0184's four (0x021BF408, 0x021C1608, 0x021C34F0,
  0x021C31A4); 0185's 0x029CFD68 and its 111 checked words; 0186 hooks no game word; 0187's six (0x02859890, 0x0285A4A4, 0x021787D0,
  0x02FD903C, 0x02FDC244, 0x02FD9478).
- Fresh trees before each push: 84 / 85 / 86 / 87 patches, every test and check passed (one 86-patch run failed the wall-clock check of
  `TestNetClock0186` on a loaded machine and passed on reruns; the same for `TestSuddenDeath0158`'s two-session check once).
- Sent as `cemu-smash4-0187-friend-kit-F6.zip` (sha1 c291a971...), for the room run (F6 bats: the friend list, Quit back to the
  select, the Profile name) and an F4 run for the even clock.

### 0189: the With Friends room's match on the rollback session (`CEMU_SMASH4_ROOM_MATCH=rollback` / `pia`; `F6_host.bat` / `F6_join.bat`)

The user: the match started from the With Friends room (the waiting stage, then the real battle) plays over our rollback netplay
instead of the game's Pia lockstep, with the lowest possible input delay ("keeping delay as low as possible is very important"). This
is the room design's option (c) (its stage "0188", renumbered: 0188 is another change). Rematch, a rules change between matches and a
leave mid-match are out of scope, but a finished match returns cleanly to the room's character select and the next one starts. Cemu
runtime hooks only, the exes unchanged; Cemu stays offline.

What was read (cross_f v288 and be400445: the 30 words below the same in both, none at an import relocation; with-friends-piggyback.md 21):
- **The friend sequence's phase dispatch** (0x02179A90 - 0x02179ADC): phase 9 -> **0x021791A4** (the real battle: its seed
  0x0290DDF8, MeleeScene pushed), 0xA -> **0x02179494** (after the battle: phase 4 with +0xBC 3, the room's select, the room kept).
- **The battle start** 0x02FF2868: the net type 0x02FFA61C (0x02FF28AC), the room 0x029EF648 == 4 (**0x02FF28C4** / 0x02FF28C8),
  the room's battle set-up (0x029EF688, 0x029EF0F0, 0x02FFA6E8, 0x029F340C), then **0x02FF298C `li r4, 1`** / 0x02FF2990 `bl
  0x030BA1C8`: the input manager [0x102F7038]'s mode (1: Pia's lockstep input, 0: local), then 0x02A4AE40(mode == 1).
  **Forcing 0x02FF28C4's result away from 4 is not safe**: not 4 goes to the network error 0x029EB730(NETROOM, -0x3EB, 3) or a retried
  start 0x029EB79C. **r4 = 0 at 0x02FF298C is**: the room's own set-up calls still run, only the lockstep input isn't started.
- **The arming seed**: the battle object's seed call 0x02FF6A0C `bl 0x02D87E00` (its return 0x02FF6A10) with SETTINGS +0x14 = 0xD
  (the friend battle); the waiting stage's practice battles seed from elsewhere. The clock seed 0x033740D8 is taken inside it
  (0x0337413C), so a clock seed forced there is the battle's.
- **The online checks, with lockstep skipped** (each read; logged at the install and at the skip with SETTINGS +0):
  - 0x02FAA644: called only for SETTINGS +0 0x14 / 0x15 / 0x10 (0x02FAAB50 - 0x02FAAB6C; its agreed-flag wait 0x02FAA6AC). Not a
    friend battle's net type (0x02FFA5BC: 0x12, 0x13, 0x17, 0x18, 0x1B, 0x1C, 0x1F, 0x28 - 0x2A): inert.
  - 0x02FAA900: called only for 0x2C (0x02FAABCC / 0x02FAABD8): inert.
  - 0x02FD88E0 / 0x02FD9F88: only in the waiting stage's vtables (0x1014CD54 / 0x1014D304 +0x454 / +0x46C), not the battle's: inert.
  - 0x02FF31A4 (every battle vtable): its fade skip only for 0xF / 0x15; a friend battle gets the normal fade: inert.
  None of them waits on Pia in the battle; each is left as the game has it.

What 0189 does (level 7 with 0183's pass 7 and 0187 placed, determinism on; 3 hooks):
- **Netplay as the room link's role**: with `CEMU_SMASH4_ROOM_MATCH=rollback` (the default) and `CEMU_SMASH4_NET_FRIENDS_ROLE`
  host / join, the netplay settings become a host / join session over iroh (`CEMU_SMASH4_NET` and `_TRANSPORT` left empty), the
  room link's host port 1, its guest port 2, PADS=remap. The F2 - F4 menu parts are off (the match copy, the Online entry, the
  select's places, the watch): the room's select is the game's. At the install **the battle's config takes the room link's own mux**:
  GekkoNet's session runs on CH_BATTLE of the iroh connection the room already uses (no new connect).
- **The room's round trip**: 'R' / 'r' timed pings, unreliable datagrams (`RoomLink::SendDatagram`, new: sent at once, no resend) on
  CH_ROOM every 100 ms each way through the room's select, stage select and waiting stage (phases 4 - 8); the answer carries its own
  hold time and the answering PC's median. The link's thread pumps every 2 ms in those phases (10 ms otherwise). Stable as 0145's
  test (16 samples, the last 8's median within 10 % / 8 ms).
- **'S' / 's'**: the room's host sends 'S' at its waiting stage's state 7 / 8 (0187's start-machine hook; before its 0x40, so it is
  in order on the room link before anything that ends the waiting stage), else at phase 9's enter. It carries the match index k, the
  seed, the clock seed, the ports, the rules' hash (FNV-1a of SETTINGS [0, 0xB4) less 0177's per-side seed and 0181's music), the delay
  (0145's rule, `CEMU_SMASH4_NET_DELAY=auto`'s 2 - 6 and margin, on the larger of the two medians) and whether both round trips are
  stable. The guest answers 's' (ok / pia / another room epoch / no session).
- **The seed** is one function, `Smash4RoomMatch::RoomMatchSeed(the host's record +0x654, k, the host's room link epoch)`
  (Smash4RoomMatch.h; the clock seed `RoomClockSeed`). **When this is rebased on 0188, swap it for 0188's
  `Smash4Net::MatchSeed(nonces, matchIndex)`**: only its call in RmmSendStartLocked (Smash4RoomMatch.inl) changes; 'S' still carries
  the result, so the guest needs nothing new.
- **The mark** (M1 0x021791A4 `stwu r1, -0x70(r1)`): at phase 9's enter, set when the agreement is in hand (the host: 's' ok; the
  guest: 'S'; each waits up to 2.5 s for it). Not marked (no agreement, the other PC not in the room, determinism off): the base
  game's battle, logged with a WARNING. Cleared at phase 0xA, on a phase out of the battle (<= 7, 0xB, 0xC) and on the link's loss.
- **While marked**: L1 0x02FF298C `li r4, 1` gives 0 (Pia's lockstep skipped); the arming seed (from 0x02FF6A10, mode 0xD) is forced
  to 'S''s with its clock seed, and only it arms the session (the waiting stage's practice battles and anything else play locally);
  the send hook drops the battle-time messages 0x80 - 0x8C (lib::net's battle channels); 0177's first-frame rules take stays the
  backstop (a rules-hash mismatch is logged, not refused: refusing on one side would desync the two). The session's start: the other
  PC's player on the stand-in (PLAYERINFO +9; inferred: the room may give both humans the same pad index), the first frame's checksum
  noted.
- **No 0145 hold when the room's round trip is stable**: `Config::presetRttMs` (new, Smash4Net) makes the hold ready as soon as
  GekkoNet started, with the room's round trip as its own; the delay and the start are agreed as 0145's (the host's plan, the guest's
  's') and Game::HoldDelay gives the delay from 'S'. Not stable: 0145's hold as before (its own pings, 750 ms in the bats).
- **The end** (M2 0x02179494 `mflr r0`, phase 0xA: the battle's result 1): the session ends (Det_EndSession), the clock seed is put
  back, 'E' (k, the result, the first frame's checksum) goes both ways and the two first-frame checksums are compared in the log, the
  host's next match is k + 1. The game goes to phase 4, the room's character select, with the room kept.
- **`CEMU_SMASH4_ROOM_MATCH=pia`**: nothing placed, no netplay settings, the base game's lockstep (an 'S' from the other PC is
  answered 'pia'). Anything else: rollback.
- **The netplay hello is bumped to 0101-0189** (the room link carries 'S' / 's' / 'E' and the datagrams).
- **The bats**: F6_host / F6_join set `CEMU_SMASH4_ROOM_MATCH=rollback` and F4's determinism, pads, countdown, hold, delay and guard
  settings (no fixed seeds: the room's); their instructions now play a match and come back to the room's select.

The delay (0145's rule, DELAY_MIN 2, the margin 2.4, the max 6; before: 0145's hold on the session's own pings; after: the room's
pings, about +1 - 2 ms of polling): 20 ms -> 2 / 2, 60 ms -> 2 / 2, 120 ms -> 2 / 2, 200 ms -> 4 / 4 (0 frames more). What the user
gains is the start: no 750 ms hold (the session's start agreed in one round trip and a lead of 80 ms or 1.5 round trips + 40 ms).

Checked here (0189):
- `rollback_store_test.cpp` `TestRoomMatch0189` (the friend sequence's phases 9 / 0xA, the battle start's input mode and the seed
  call modelled by their hooks; the other PC on the room link's far end): (A) the settings (host over iroh, the menu parts off), the
  install (a word not as read: none; then 3 hooks, the session's mux the room link's); (B) not marked: every displaced instruction,
  Pia's mode 1; (C) the pings each 100 ms, the other PC's 'R' answered, its answers stable after 16; (D) 'S' at state 7 once (the
  seed RoomMatchSeed(+0x654, 0, epoch), the ports, the rules' hash, the delay 2 from 44 ms, both stable), phase 9 without 's': not
  marked; (E) 's' ok: marked, the lockstep skipped (the online checks' line), 0x80 - 0x8C dropped, the practice's seed and another
  mode's not armed, the arming seed forced and armed with its clock seed; (F) the other PC's slot on the stand-in, no hold (presetRtt 44
  ms), HoldDelay the agreed 2; (G) phase 0xA: the end, 'E' both ways (the first frame's checksums agree), the next 'S' is k = 1 with
  another seed, marked again; a link loss ends it; (H) the guest: a wrong epoch's 'S' refused, 'S' ok -> marked with the host's seed,
  not stable -> 0145's hold; no 'S' -> not marked; the summary line; (I) pia: nothing placed, 's' answers pia, the RbNg gate the base's;
  an unknown value; no role. **Without the fix** (pia) 3 fail: the room battle marked; Pia's lockstep skipped; the battle on the
  rollback session with the host's seed. The hello / build expectations of the earlier tests follow (0101-0189, "0189 local").
- `net_mapping_test.cpp` `TestRoomPreset0189` (two GekkoNet sessions): the delay table above; a preset round trip of 1.5 / 42 / 200
  ms (no link / 20 +- 3 ms, 1 % lost / no link): the hold ready 0 ms after GekkoNet's start, the delay 2 / 2 / 4 on both sides, no
  desync; 0145's own hold on the same link: ready after 751 ms.
- `iroh_link_test.cpp` `TestRoomLink`: the datagrams at once, in order beside the reliable messages, with their times, 256 kept at
  most, too big refused.
- `check_gameplay_sites.py`: 30 0189 sites.
- A fresh tree of 29f2f1f + 0101 - 0189 (88 patches): the store, net mapping and iroh link tests all passed (the iroh crate's
  existing build, not rebuilt), `check_gameplay_sites.py` 0 of 2141 sites differ on both exes, `check_loaded_words.py` 1564 words, 0
  ERROR on both exes (no 0189 word at an import relocation), the tools' tests (OK) and the bats' check (96 files, 0 ERROR).

The field run (one PC, two Cemus, `F6_host.bat` / `F6_join.bat`, as 18.9): connect, Create Room / Join, pick, ready, the stage, the
waiting stage, the battle; play it to the end; both should land on the room's character select. Send F6H_logs.zip / F6J_logs.zip:
every `[rm] 0189` line (the round trip, 'S' / 's', the mark, the lockstep skip, the arming seed, the session's no-hold line, the end and
'E''s checksum compare), the `0189 (the room's match ...)` summary line, and the `[net]` / `[det]` lines of the session.

### 0190: the room's rematch, the host's rules in every match, a leave mid-match, a guest's quit in the waiting stage (`CEMU_SMASH4_ROOM_GUEST_QUIT` / `_LEAVE` / `_RULES_HOLD`)

The user: "keep the lobby up and put the host back on character select, reverting their character and stage choice", "so that they
can change the rules before the match if needed"; "Guests should go back to the character select too"; "The rules should update to
match the host's rules on every match, if the host changes the rules after match 1, the guests should also match their rules"; the
results screen "only requires confirmation from the player rather than the opponent because their inputs would stop being synced
after the match ends". Cemu runtime hooks only (one new hook), the exes unchanged; nothing runs in a battle's frame: no input delay.

What was read (cross_f v288 and be400445: the 38 words below the same in both, none at an import relocation; with-friends-piggyback.md 22):
- **After the battle** the child scene's handler (0x02178868; its call 0x021788A0) takes the result 1 to **0x0217825C**, which goes to
  phase 0xA only for the menu modes 0x36 / 0x38 (0x02FFCEF0) or 0x37 (0x02FFC41C), else **straight to phase 4 with +0xBC 3**
  (0x02178440 / 0x02178448). With Friends is 0x17 / 0x18: **phase 0xA never comes there**, so 0189's M2 (0x02179494) never fired in
  the room; 0189's match end came from RmmFrame seeing phase 4 ("left the battle without phase 0xA", the result 0xFE).
- **The real battle's SETTINGS are built after 0189's mark**: phase 9's vt+0xD4 (**0x02176380**, called at 0x02179214 after M1)
  builds them (0x03014540(0xD) at 0x021763A0) and the host writes its record's +0x654 there (0x02176538). At 'S' time (the waiting
  stage's state 7) SETTINGS still hold the waiting stage's practice battle (0x02FE3E00: 0x03013858(0x16)): **0189's rules hash in 'S'
  was not comparable** with the guest's at its arming seed. The room's own rules are what the game's rules watcher **0x02A5C474**
  compares: this PC's own station record (0x029E2BD0) +0x14F, +0x156, +0x157, +0x155 (0x02A5C4F0 - 0x02A5C4FC) with its copy; a
  difference sets NETROOM +0x137B5 (0x02A5C568) and MODE +0xB1C (the game's own back to the select, 0187).
- **The waiting stage's start machine dispatch**: its per-frame 0x02FDC244 (0187's P4) calls vt+0x574 / vt+0x564, reads its state
  (0x02FDC280 `bl 0x03400324`), `cmplwi r3, 9` / `bgt 0x02FDC398`, then the jump table 0x02FDC2A4 through **`bctr` at 0x02FDC2A0**.
  0x02FDC398 is its epilogue: the game's own path for the states 0, 2 and > 9. State 5 (0x02FDBAF4: the players, or its 10 s
  fallback), 6, 7 (0x02FDC01C: 0x800, on agreed 0x800 the next battle's set-up) and 8 (0x02FDC130: the loaded checks, then 0x40) are
  table entries; state 9 waits for agreed 0x40. A state sent to the epilogue doesn't run that frame (its timers don't advance); the
  practice battle and the ingame call (which takes MODE +0xB1C) go on.
- **0147's results** (`CEMU_SMASH4_NET_RESULTS=auto`, the default) cover the room's match: the results builder 0x02180C54 (called at
  0x021823F0) has no agreed-flag waits; 0147 clears the other player's "confirms here" bit when a session that started ends
  (RbNetEnd). **Gap**: a session ended mid-match ends in RbNetBoundary's Ended branch, which armed 0147 only for a session that never
  started; RbNetEnd returns early for an ended one.

What 0190 does (0187's P4 placed: D1 one hook; 0189's code changed in place):
- **D1 0x02FDC2A0 `bctr`** (`4E800420`, the next word `480000F4` `b 0x2fdc398`): the HLE goes to CTR as the game, or to the epilogue
  0x02FDC398 while P4 decided a hold for that object and state. The decision is `Smash4RoomMatch::HoldFor` (the tests model it).
- **The rematch**: RmmFrame takes phase 4 after a marked match as its **normal end** (the result 1 in 'E', logged "the battle and its
  results are over: the room's select"); M2 stays for the modes that have phase 0xA. Every match is a new session on the same room
  link: the index k + 1, 'S' again at the next waiting stage, a new seed. **The seed is 0188's mixer**: `S = Smash4Net::MatchSeed(the
  host's record +0x654, the host's room link epoch, k)` (`RoomSeed`), the clock seed `MatchSeedPart(S, 1)` (`RoomClockSeed`), a re-arm
  within one match (a second arming seed) `MatchSeedPart(S, 0x100 + n)` (`RoomRearmSeed`) with its clock seed `MatchSeedPart(that,
  1)`; 0189's own `Mix32` / `RoomMatchSeed` are gone. 'S' gets a **serial** (each 'S' its own; 's' names it): an 'S' of a waiting stage
  that ended without its battle (a quit, back to the select) is **dropped** at the exit (the host sends a new one, the same k; the
  guest forgets it), so a stale 's' is ignored. The match's end logs whether 0147 armed ("only this PC's confirm needed"), and warns
  when `CEMU_SMASH4_NET_RESULTS=off`.
- **The host's rules in every match**: 'S' carries the room's rules from the host's own record (+0x14F, +0x155, +0x156, +0x157) and
  their hash. The guest's 's' for an ok 'S' is no longer sent on receipt: the guest compares its own record's bytes with 'S''s at its
  waiting stage's state 7 / 8 (the game thread) and sends 's' when they agree. **At state 8 (before its 0x40) it holds** (D1) while they
  differ, or while 'S' hasn't come, at most `CEMU_SMASH4_ROOM_RULES_HOLD` ms (5000; `0` / `off`: no hold, 's' at once): logged HELD,
  released (agree / the time up), and 's' says what happened (agree, held N ms, timed out, no hold). The host's state 9 waits for the
  guest's 0x40, so the host waits with it. A time-out goes on with a WARNING (0177's first-frame rules take is the backstop, as before).
  'E' carries the battle's own SETTINGS hash at the arming seed (what 0189 meant to compare); the two are compared at the end.
- **Leaving mid-match**: when the room link loses the other PC during a marked match (0183's RbFp7PeerGone), the session is asked to
  end at once (`Smash4Net::Session::Abort`, new: thread-safe; taken at the session's next boundary, in its stall, its agreement or its
  hold) instead of after GekkoNet's 5 s stall; the battle plays on locally (as F4's after a disconnect) and **the det session is no
  longer ended mid-battle** (0189 called Det_EndSession there); 0183's leave runs the game's own "a player left" (the station left
  0x029EBFC4; a guest whose host left gets the network error 0x029EB730 -0x3EB). 0147's results are armed for a room match's session
  that ends mid-match too. `CEMU_SMASH4_ROOM_LEAVE=wait`: 0189's (the session ends after its stall).
- **A guest's quit in the waiting stage**: its Quit (0187's H1 9) now sends 'Q' too, and a waiting stage left by the result 7 / 9
  that 0187 didn't send for (the pause item 4, the game's bounce) sends one with a reason byte (1 Quit, 2 back to the select, 3 the
  game's bounce); never back for a 'Q' that bounced this PC. The host takes its room guest's 'Q' (0187 took only the host's): MODE
  +0xB1C in phases 5 - 7 (the game's own way back to the select: the host lands on the room's character select with the room kept),
  and **either PC's start machine is held in the states 5 - 8** while the other's quit is known (state 5's 10 s fallback would start
  a battle without that player), until its waiting stage ends (logged each 3 s; at most 20 s, then released with a WARNING).
  `CEMU_SMASH4_ROOM_GUEST_QUIT=off`: 0187's (the guest's quit not sent or taken; nothing held).
- **The picks (fighter and stage) on the room's re-entry: NOT changed (blocked)**. The select keeps them (D 0x1048BDCC / 0x104FC094,
  0187 logs "NOT cleared by the game"). The select reads D through 0x02868080 at about 30 sites and writes a slot through 0x0290ADA4;
  what an unpicked human slot must hold (and whether the parameter 0 entry restores picks) is unread, and writing D blind could leave
  a fighter id the select indexes with. 0187's picks lines stay; the next step is the field run's picks lines and the select's own
  unpick (B) path as the template.
- **The netplay hello is bumped to 0101-0190** ('S' / 's' / 'E' / 'Q' changed).

Checked here (0190):
- `rollback_store_test.cpp` `TestRoomRematch0190` (0189's model, 0187's P4 and 0190's D1): (A) a word not as read: D1 not placed;
  then 1 hook, the defaults; (B) **three matches in a row** as the host: each 'S' the next k and serial, the seed
  `MatchSeed(0xABCD1234, epoch, k)` and its clock seed, the room's rules from the record, 's' ok, marked, armed with that seed, a
  re-arm `MatchSeedPart(S, 0x101)`, phase 8 not the end, phase 4 the end (result 1, 0147 armed once, 'E' with the arming hash, the
  other's 'E' AGREE), three different seeds; (C) a stale 'S' dropped at the result 7 (a 'Q' reason 2), its 's' ignored, a new 'S' the
  same k, serial + 1; (D) the guest: the host's new rules (+0x157 4) against its copy (1): no 's' at state 7, HELD at state 8 (D1 to the
  epilogue), the copy updated after 1200 ms: 's' agree + held 1200, released, marked with the host's seed; never agreeing: held 5000
  ms, 's' timed out, released; 'S' late: held until it comes; `RULES_HOLD=0`: no hold, 's' no-hold; (E) the guest's 'Q' on the host:
  MODE +0xB1C, held at state 5 (logged each 3 s), the exit (9) ends it with no 'Q' back, the bounce puts MODE back; a 'Q' while on the
  select holds nothing later; the 20 s bound; `GUEST_QUIT=off` (**without the fix**): ignored, state 5 not held; (F) a link loss mid
  match: Session::Abort asked, the match ends next frame (0xFF in 'E') without the det session ended mid-battle; `LEAVE=wait`: no
  abort; (G) D untouched; the summary line. `TestRoomQuit0187`: the guest's own Quit now sends 'Q' (reason 1). `TestRoomMatch0189`:
  `RoomSeed`, the serial in 's', the 'S' line, the guest's 's' at phase 9's enter. The hello / build expectations 0101-0190, "0190 local".
- `iroh_link_test.cpp` `TestRematch0190` (two GekkoNet sessions in memory, 2 % lost, 5 % reordered): three 300-frame matches in a row
  on the same two muxes with the room link up between them (each a new session, the same states, no desync, CH_BATTLE detached after
  each); then the guest stops at frame 100 as a closed Cemu: the host's session, stalled for its inputs, ends 1 ms after its Abort
  (its stall timeout 5000 ms), no desync.
- `check_gameplay_sites.py`: 38 0190 sites.
- A fresh tree (29f2f1f + 0101-0190, 90 patches applied): the store test all passed (a first run under load had 5 timing
  failures; two reruns, one on a new fresh tree, all passed), the net mapping test and the iroh link test all passed, 0 of 2252
  sites differ, `check_loaded_words.py` 0 ERROR, the `tools/rollback` Python tests OK, 96 bat files 0 ERROR. D1's words
  (`bctr` at 0x02FDC2A0, then `b 0x2fdc398`) are the same in both exes and neither is an import relocation.

The delay: nothing added. D1 runs in the waiting stage (a menu), Abort only on a lost link, 'S' / 's' / 'Q' ride the room link before
the battle; the battle's frames run exactly as 0189's (the same session, the same 0145 rule and preset round trip).

The field run (one PC, two Cemus with the 0190 build, `F6_host.bat` / `F6_join.bat`, as 18.9 / 21.6): see
docs/with-friends-piggyback.md 22.6.

### Build record: 0188 - 0189 (the room's stages and seeds, the room's match on rollback)

- Actions run 48973344270 (d1e18f7): success. Kit artifact 16616539053 (sha256 60dc0e1f...); main artifact 16617086634 (sha256
  7da3f66d...). Cemu.exe sha1 e556aeeb... in both.
- built-from-commit d1e18f7; patches-applied ends with 0189; all 10 bats (F4 seeds "match", F6 `CEMU_SMASH4_ROOM_MATCH=rollback`) and
  the guide match the repo; the hello is `0101-0189`.
- Hooks checked in cross_f v288 and be400445 (the same words and the next word, no import relocation): 0188's H1 0x0223FCD0, H2
  0x03019A24 / 0x03019EA8 / 0x0301A1F4 / 0x0301A4E0 / 0x0301A810 / 0x0301AAF8, H3 0x02177E10, H4 0x03014F48, H5 0x0264FFAC, H6
  0x024EA08C, H7 0x02246170, H9 0x02D1FDE0 / 0x02D1FDF4 / 0x02D1FE08, H10 / H11 0x029EA3FC / 0x029EA418, and H8 0x04B7F144 in
  be400445 only (placed with the cave's signature); 0189's 0x021791A4, 0x02179494, 0x02FF298C. 0188's refresh of 0189's patch changed
  only its context (the added lines the same but one comment).
- Fresh trees before the push: 88 patches (0189) and 89 (0188 under it): every test and check passed.
- Sent as `cemu-smash4-0189-friend-kit-F6.zip` (sha1 675def1a...), for the room's match on rollback (F6), the room's stages and the seeds
  (F4 / F6).

## Updating the base

When moving to a newer Cemu: check out the new commit, `git apply --3way` each top-level patch (0101 - 0187), fix conflicts,
regenerate the patch with `git diff`, update the commit above. A rebase is its own step with its own confirmation run, never in the
same build as a fold step (`docs/rollback-phase3.md`).
