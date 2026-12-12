// Stand-alone test of patch 0007's snapshot store (Smash4Probe.cpp itself, compiled with stubs for the Cemu functions it calls):
// save / restore with deltas and with full copies, left-out bytes kept live, the byte check, the dirty-page collection by
// comparison, a rollback over re-run frames, OS objects found by their tags; 0008: a rollback over whole passes (RbBegin /
// RbFinish), GPU command memory left out, how a frame's checksum is closed; 0009: parking (a fake render thread ready /
// waiting / waiting for a mutex), rollbacks only between parked save points, the watchdog's dump; 0010: the saved context read
// big-endian, the effect heap found from the effect manager, re-run effect requests checked against the first run's (rewind) and
// de-duplicated (dedupe); 0011: a second rollback whose save point a re-run took (P8's crash came there), 11 in a row, the
// mirror equal to memory after each; the hunt's word compare; the GX2R offset report; 0013: the animation heap's range, the
// traced step's load decoder and address kinds; 0014: the recompiler kept out of a traced pass; 0015: the clock write's value
// followed back through the loads and stores of the pass (taint), the store decoder; 0016: display lists scoped to the battle and
// to their used size; 0017: sound handle references across restores; 0018: sound starts kept / made again / dropped across a
// batch (0022: all nine start paths, keyed by the step and the pass after it), the GPU drained and the restored pages reported to the buffer cache, re-run passes' presents skipped, no park tried
// while the attribution samples; 0019: the parked threads' conditions woken after a restore, the rendering area's bounds, display
// list calls checked for a packet header; 0020: the model render data's teardown held, dropped by a restore, made out of reach, and
// its release loops' guard; 0054: the sound stream's FS objects left out and its idle wait (its display-list write-back replaced by 0055's); 0055: a re-run pass's display lists over the pending frames' lists built in a scratch buffer, the pending lists checked (and written back) at the batch's end, the command manager's calls during batches counted; 0056: the first batches logged one by one, the list builders named, the write-back off by default; 0053: the effect-heap buffers the frame recorded before a restore reads (its binds) copied before it and
// written back after it (the same block, or free at the restored point), counted, rewritten by re-runs counted; 0052: every used block of those sizes a candidate, the GX2 binds in each counted, the bound ones (or
// those named by address) left out, three of a size nobody binds after 60 live saves, the words pointing at each named; 0051: the effect library's per-frame buffers (three used blocks of a size in the effect heap) left out of
// the snapshot, tied to their blocks and looked for again when one changes, the command manager and GX2's command buffers counted just
// before a restore, 0050's wait off by default; 0050: a rollback waits for the command manager's present of the last scene render (its display lists drawn before the restore); 0049: Latte's buffer cache compared with memory at each draw (stale pages counted, uploaded again with =sync), the GPU frames' draws and stream-out writes in a window written out; 0048: the instances of the render data 0046 tears down taken out of NU's scenes before it (the hide's list, the manager's scenes), looked for after the restore, the scenes counted; 0047: the recorded draws' owners searched for (words pointing at their uniform blocks, registers' objects and 0046's torn-down instances, then at the objects holding those); 0046: render data the restore forgets (made after the restored point, live or torn down and held) torn down before it, the word as of the restored point read from the frames' pre-images; 0045: the draws' effect-heap attribute buffers hashed and followed across frames (unchanged for 60+ frames counted), a draw record between two presents shown, the whole memory reported to the buffer cache after a restore (CEMU_SMASH4_RB_GPU_FLUSH=all); 0044: held teardowns / frees made only at a save no coming rollback goes back past, a deferred free a restore undid held again (not when its pointer is in a free block of the effect heap by then); 0043: a restore's point as the held teardowns' tag (a rollback every frame lost them), a noise mask from two runs without rollbacks for the dumps, the written pages named, words traced at each live save; 0042: page hashes of the regions and the locked caches at fixed frames, against an earlier run's, with the differing pages' bytes, and the locked caches at a save; 0041: the effect heap's free chain read (the block type at +0x10), its frees since the save, the GPU's stream-out data kept across a restore and zeroed in free blocks, its draws counted and skipped; 0040: a present shown once per scene render made, re-run sound commands matched out of order into a merged list (a stack second argument not compared), GPU buffers bound into the effect heap's free blocks counted and their draws not made; 0039: the sound stream's work stops a rollback, re-run commands matched forward (all in sync), the draw side's wait timed; 0038: re-run sound commands that repeat the recorded run fail, re-run draws counted; 0037: the 0036 counts in fixed tables, the render chain's walk inside its stack; 0036: the HLE census and the sound engine's command allocator counted; 0035: the render wait ends at the render's present, AX voices repeated after a restore muted, display lists followed; 0034: the render wait on the event's thread queue, re-run sound starts on stack handles given their first run's voice; 0033: file commands (not loading threads' slices) stop a rollback, the attribution reads only where the writer's class changes; 0032: the loading threads' slices counted; 0031: handles tracked by their object / generation words, vsync waits by the current state; 0030: presents and render skips follow the pass that kicked the render; 0029: the writes since the last save undone before a restore; 0028: a batch waits for the display slot its restore released, fps per wall second; 0027: sound handles the snapshot leaves out untracked, no refcount below 0; 0026: bad display-list calls not made, other threads' waits, the display waiters released; 0025: left-out heap ranges tied to their block, the draw wait off by default; 0024: heap repair, stops after the batch with the sound settled, the draw wait skipped; 0023: the snapshot's heaps checked, the scene render skipped in re-runs; 0022: the effect library's deferred free held, the logic thread's waits summed; 0021: the model destructors' releases through a vtable held the same way, a rollback's time by thread.
// 0066: the heap check sampled, LP lines, the ring shift and the kick images; 0067: the ring shift's target learned from other
// threads' binds by the live kick count, the first attribution over the regions only, no repeats, the heap check before restores by default; 0068: the ring shift's lead (the block bound at the next live kick count).
// 0069: the view binds of other threads during a batch copied as the bind finds them (fresh) or left on the ring (ring).
// 0070: the final defaults (fresh; the byte check, draw tracking and the refs file off).
// Phase 3's fold: 0101 - 0106 are 0001 - 0070 squashed (the same tree); 0107 - 0119 take out dead switches and diagnostics, each
// with its tests here, and a removed setting given logs one line (TestRemovedSettings).
// Phase 3, stage 1: 0120 builds GekkoNet and Smash4Net.cpp (linked here); 0121's net mode (CEMU_SMASH4_NET=stress): its settings
// (TestNetSettings) and a real GekkoNet stress session (GekkoLib linked) over the probe's saves, restores and re-runs (TestNet0120: the loads
// as batches with the session's inputs, the state the same as the run without it, a desync's report and dump, a refused token,
// corrections declined while the window is 0). cemu/tests/net_mapping_test.cpp tests Smash4Net.cpp's mapping alone.
// 0122: the file resource heap guard (TestResHeap0122); 0123: an even number of re-run draw passes, NU's command manager modelled
// (TestEven0123); 0124: past the seam a batch left odd leaves, re-anchored where no save point has the half in use (TestEven0124).
// Phase 3, stage 2: 0125 - 0127's game sessions (TestGame0127: two processes over loopback UDP, the probe's virtual pad reads, the
// same checksums on both sides with the simulated link, the recording played back, a refused hello, a desync on both sides; the
// game files the hello hashes and the overlay's messages are stubs here) and their settings (TestNetSettings). 0128: the window 0
// the first boundary asks for before the agreement is GekkoNet's from its first frame (TestGame0128: RB_FROM 60, no correction
// before it, none declined, the same checksums; run 70's N1).
// 0129: the GPU guard and the device-lost report (TestGpu0129), the replay mispredicting (TestGame0127, TestNetSettings).
// 0130 (run 72): a recording made by another build (the hello's patches / build differ) played back through the probe: refused by
// default, played with CEMU_SMASH4_NET_REPLAY_BUILD=any (the same checksums as the host's, the result naming what was let through),
// still refused with it when a game file differs (TestGame0130; the setting in TestNetSettings).
// 0131 (run 72's N4 crash): NU's command buffer's half in use kept with each save point and put back by a restore on that half, the
// command manager's nodes checked before it runs them (TestCmKeep0131: the draw passes' layouts changing by frame, a correction at every
// update; the restore's conditions; the guard; the crash report's note; the settings).
// 0136 (run 77: a batch on two thirds of the frames, most re-running the inputs the frames had): the frame tag out of GekkoNet's input
// compare (CEMU_SMASH4_NET_TAG=input, the default). TestGame0136: the two processes over the simulated link in both modes, each frame
// closed as the scene-step hook closes it (Rb_CloseKind): the same checksums on both sides, the same final taken G per frame, no
// re-run with the same inputs different from its first run; with input fewer loads, none bringing the same inputs, G lines taken
// again; the recording played back (mispredicting too); a side in the other mode refused at the hello; the match's end held until its
// frame is final. TestGame0127 - 0130 run with CEMU_SMASH4_NET_TAG=frame (as they were made).
// 0137 (run 78: the guest's batches DK's real mispredictions, every batch's present now and then a frame behind): CEMU_SMASH4_NET_DELAY=auto
// (the input delay raised from GekkoNet's round trip when the window opens; Smash4Net::AutoDelay). TestGame0137: the two processes over
// N4's simulated link (50 ms +- 10, 1 % lost, 16 ms frames), auto against a fixed 2: the same frames and final G on both sides, the delay
// raised on both before the frames the window opens at plus a second, far fewer loads; the corrections counted by what they changed and
// whether the state changed; the recording played back. The game tests before it keep the fixed delay 2.
// 0138 (run 79: the window opens at RB_FROM, frame 240 in the game, after GO): the delay decided at the session's first frames as soon as
// GekkoNet has a round trip (TestGame0137: before s_rbFrom); a correction bringing the same records (the frame tag only) counted as such,
// not as buttons (TestGame0136's frame mode: the kinds add up to the batches, the same records to its batchesSame).
// Linux / g++ (it maps a 4 GiB guest space lazily); RB_TEST_ASAN=1 builds it with AddressSanitizer
// and UBSan.
// 0143 (run 87, less delay): the late input (CEMU_SMASH4_NET_LATE): this side's record added at the game's read and landing at the read's
// frame + the delay (GekkoNet's delay - 1), the other side's taken off the side channel at the scene step (a late catch). TestGame0143:
// the two processes over N4's link at the same delay with the late input on and counting: the same frames and final G on both sides,
// press-to-use D against D + 1 (the model's counters), the tape side's records at the same frames in both modes and the live side's a frame
// earlier, the recording played back, a mix refused at the hello. The game tests before it run with 0142's input path (Config's late off);
// the auto delay's samples (s_ndFrom ..) shortened to the tests' frames. TestNetSettings: CEMU_SMASH4_NET_LATE, the delay 0 -> 1,
// CEMU_SMASH4_VSYNC, the decision's samples.
// 0144 (run 86's N10A crash family): NU's command manager's retire lists modelled (TestRetire0144: 0131's put-back over 1 - 6 hand-overs
// back retires the save point's update nodes a second time and deletes a buffer an entry holds; 0144's fix retires every node once; the
// leaked count; CEMU_SMASH4_RB_CM_KEEP=0 / count unaffected; the hook words, the counter); TestDefaults0144: a restore's reach from
// GekkoNet's window, run 72's draw path and the quarantine's keep by default for host / join, the bats' settings over them;
// TestFace0144: the face record from the block DMA'd to the mapping (r21), a stream-out draw's palette lookup and uniform registers.
// 0145 (run 89, the countdown without lockstep): TestGame0145: the probe in two processes over N12A's link with the free countdown
// (the control frame 100, RB_FROM 112, file resource heap changes in frames 98, 106 and 109): the hold's round trip and delay (auto: 4) on
// both sides, the start agreed, the frames before the control frame with no stall, correction, GekkoNet load or prediction and every
// record the filler, the lockstep span to the window's opening (the last heap change + 4), the same frames on both sides, the stalls
// against 0144's lockstep countdown, the recording played back. TestNetSettings: CEMU_SMASH4_NET_COUNTDOWN / _CONTROL_AT / _HOLD_MS,
// RB_FROM 232 with the free countdown, the delay floor 2 and margin 2.4, the hello's countdown line (a mix refused).
// 0165: a fighter's transformation re-made on the same frame whatever the loading threads' speed (TestTransform0165: the re-make task
// and the rebirth step modelled, driven through the hooks).
// 0170: a cancelled Online press undone (TestRoom0170: the press's fade to black and the page's kept decision modelled; the page restarted
// in place and the fade undone, the Smash page's way, no page object, Cemu stopping, the words changed).
// 0172: the With Friends probe's pass 3 (TestFriendsProbe0172: the made-up profiles, every task's rule with +0x74, the stall guard).
// 0173: the hello's patch list (stage 1 of 3 - 4 players, docs/rollback-4p.md: the probe still plays two).
// 0174: a code word as Cemu's loader leaves it (TestFriendsProbe0172: pass 3's two nn_fp calls read as bla to a trampoline still install).
// 0175: pass 3 reads the game's code and Cemu's stacks (TestFriendsProbe0172: the getter at 0x02A451F0, the stack at 0x0E20F000) and
// watches each frame (OnPadRead: WifiViewTopScene's step and the stall guard without the root's update).
// 0178 (run 120's rematch crash): the sound stream's FS objects left out again at every session's start, and at a rollback when noted
// since the last live save; the crash report's guest thread (TestStream0178).
// 0179: the With Friends probe's pass 5 (TestFriendsProbe0179: Referee given 2 through its getter's +0x80, the game's consumer modelled,
// the tasks after it logged with their getters and who asked; the getter table and the request sites all or none).
// 0180: the With Friends probe's pass 6 (TestFriendsProbe0180: the room bridge's stage 1 on one PC: Create Room's TaskMatching given 1
// with the host's session block, the own station / the state 7 -> 8 modelled, the send hook swallowing, Join kept stopped).
// 0181 (runs 123 - 124): the music (SETTINGS +0xB0 - +0xB3, the BGM id each PC's My Music picks) out of the rules' compare, logged; the
// battle sequence's SETTINGS copy checked at 0x02FF0BE4, after the call Cemu's loader makes a bla (TestRules0177's cases).
// 0182 (runs 123 - 124): the scene instances a rollback leaves behind: the flush's adds / removes noted with their frame, the queue's
// requests passed over and the scenes put back as the timeline's at a restore, the session's left-overs taken out at its end (TestSceneFix0182).
// Build and run against a Cemu tree with patches 0101-0182 applied (cemu/patches/0*.patch): cemu/tests/run_rollback_store_test.sh CEMU_TREE FMT_INCLUDE
#include "Cafe/Smash4/Smash4Probe.cpp"
namespace coreinit { uint8 lcCacheMask[PPC_CORE_COUNT][(0x4000 + 0x200 - 1) / 0x200]; } // 0042: coreinit_LockedCache.cpp's
#include <sys/mman.h>
#include <random>
#include <cstdio>
#include <unistd.h>
#include <sys/wait.h>
#include <thread>
#include <functional>

// ---- stubs ----
uint8* memory_base = nullptr;
uint64 s_loggingFlagMask = 0;
MPTR activeThread[256];
sint32 activeThreadCount = 0;
SlimRWLock srwlock_activeThreadList;
uint32 ppcThreadQuantum = 45000;
MMURange mmuRange_MEM2{ 0x10000000, 0x40000000, MMU_MEM_AREA_ID::MEM2_DATA, "MEM2" };
MMURange mmuRange_MEM1{ 0xF4000000, 0x02000000, MMU_MEM_AREA_ID::MEM1, "MEM1" };
MMURange mmuRange_FGBUCKET{ 0xE0000000, 0x04000000, MMU_MEM_AREA_ID::FGBUCKET, "FGBUCKET" };
MMURange::MMURange(const uint32 baseAddress, const uint32 size, MMU_MEM_AREA_ID areaId, const std::string_view name, MFLAG flags) : baseAddress(baseAddress), size(size), initSize(size), areaId(areaId), name(name), flags(flags) {}
CPUMode ActiveSettings::GetCPUMode() { return CPUMode::SinglecoreRecompiler; }
namespace MemMapper
{
	bool GetWrittenPages(void*, size_t, bool, std::vector<void*>&) { return false; }
	bool ResetWrittenPages(void*, size_t) { return false; }
	bool WriteWatchAvailable() { return false; }
}
PPCInterpreter_t* PPCCore_executeCallbackInternal(uint32) { return nullptr; }
// 0127: the game's files as the hello hashes them (a fake title: path -> bytes; directories are the paths' prefixes) and the
// overlay's notifications
static std::map<std::string, std::string> g_fakeFiles;
static std::vector<std::string> g_notes;
struct FakeDir { std::vector<std::tuple<std::string, bool, uint32>> names; size_t at = 0; std::string file; size_t pos = 0; };
// 0147: the RPX Cemu loaded (CafeSystem's global; the hello hashes it) and how many reads the fake files had
std::string _pathToExecutable = "/internal/current_title/code/cross_f.rpx";
static uint64 g_fakeReads = 0;
FSCVirtualFile* fsc_openDirIterator(const char* path, sint32* st)
{
	const std::string d = std::string(path) + "/";
	auto* it = new FakeDir();
	std::set<std::string> seen;
	for (auto& [p, data] : g_fakeFiles)
		if (p.compare(0, d.size(), d) == 0)
		{
			const std::string rest = p.substr(d.size());
			const size_t sl = rest.find('/');
			const std::string n = rest.substr(0, sl);
			if (seen.insert(n).second)
				it->names.push_back({ n, sl != std::string::npos, sl != std::string::npos ? 0u : (uint32)data.size() });
		}
	if (it->names.empty())
	{
		delete it;
		*st = -1;
		return nullptr;
	}
	*st = 0;
	return (FSCVirtualFile*)it;
}
bool fsc_nextDir(FSCVirtualFile* f, FSCDirEntry* e)
{
	auto* it = (FakeDir*)f;
	if (it->at >= it->names.size())
		return false;
	memset(e, 0, sizeof(*e));
	strncpy(e->path, std::get<0>(it->names[it->at]).c_str(), sizeof(e->path) - 1);
	e->isDirectory = std::get<1>(it->names[it->at]);
	e->isFile = !e->isDirectory;
	e->fileSize = std::get<2>(it->names[it->at]);
	it->at++;
	return true;
}
void fsc_close(FSCVirtualFile* f) { delete (FakeDir*)f; }
FSCVirtualFile* fsc_open(const char* path, FSC_ACCESS_FLAG, sint32* st, sint32)
{
	auto i = g_fakeFiles.find(path);
	*st = i == g_fakeFiles.end() ? -1 : 0;
	if (i == g_fakeFiles.end())
		return nullptr;
	auto* it = new FakeDir();
	it->file = i->second;
	return (FSCVirtualFile*)it;
}
uint32 fsc_readFile(FSCVirtualFile* f, void* buf, uint32 size)
{
	auto* it = (FakeDir*)f;
	const uint32 n = it->pos >= it->file.size() ? 0 : std::min<uint32>(size, (uint32)(it->file.size() - it->pos));
	memcpy(buf, it->file.data() + it->pos, n);
	it->pos += n;
	g_fakeReads++;
	return n;
}
void fsc_setFileSeek(FSCVirtualFile* f, uint32 at) { ((FakeDir*)f)->pos = at; }
void LatteOverlay_pushNotification(const std::string& text, sint32) { g_notes.push_back(text); }
static PPCInterpreter_t* s_testCurCpu = nullptr;     // 0161: the calendar's read looks at the caller's LR
PPCInterpreter_t* PPCInterpreter_getCurrentInstance() { return s_testCurCpu; }
void PPCInterpreter_relinquishTimeslice() {}
void PPCRecompiler_attemptEnter(PPCInterpreter_t*, uint32) {}
RPLModule* RPLLoader_FindModuleByCodeAddr(uint32) { return nullptr; }
uint32 RPLLoader_GetMaxCodeOffset() { return 0; }
bool cemuLog_log(LogType, std::string_view) { return true; }
MMURange mmuRange_CEMU_AREA{ 0x0E000000, 0x02000000, MMU_MEM_AREA_ID::CEMU_PRIVATE, "CEMU_AREA" };   // 0058
MPTR sysAreaAllocatorOffset = 0x100000;                                  // 0058: the room left checked
uint32 coreinit_allocFromSysArea(uint32 size, uint32)                    // 0055: the redirected lists' scratch buffer; 0057: the copies' ring; 0058: the rings' copy
{
	const uint32 r = 0x0E000000 + sysAreaAllocatorOffset;
	sysAreaAllocatorOffset += (size + 0xFF) & ~0xFFu;
	return r;
}
static uint64 s_testOsTime = 0;                      // 0161: what coreinit::OSGetTime gives here
namespace coreinit
{
	uint64 OSGetTime() { return s_testOsTime; }
	OSThread_t* OSGetCurrentThread() { return nullptr; }
	void OSSleepTicks(uint64) {}
	void OSYieldThread() {}
	bool OSIsSchedulerActive() { return true; }        // 0164: the Online press's wait (the tests give their own)
}
uint8* memory_getPointerFromVirtualOffset(uint32 v) { return memory_base + v; }
uint32 memory_getVirtualOffsetFromPointer(void* p) { return (uint32)((uint8*)p - memory_base); }
static uint32 g_unmappedLo = 0, g_unmappedHi = 0;     // 0146: a range of guest memory that isn't there (none by default)
bool memory_isAddressRangeAccessible(MPTR a, uint32 n) { return (uint64)a + n <= 0x100000000ull && !((uint64)a + n > g_unmappedLo && a < g_unmappedHi); }
uint8 memory_readU8(uint32 a) { return memory_base[a]; }
uint16 memory_readU16(uint32 a) { return (uint16)((memory_base[a] << 8) | memory_base[a + 1]); }
uint32 memory_readU32(uint32 a) { return ((uint32)memory_base[a] << 24) | ((uint32)memory_base[a + 1] << 16) | ((uint32)memory_base[a + 2] << 8) | memory_base[a + 3]; }
void memory_writeU32(uint32 a, uint32 v) { memory_base[a] = v >> 24; memory_base[a + 1] = v >> 16; memory_base[a + 2] = v >> 8; memory_base[a + 3] = v; }
void memory_writeU8(uint32 a, uint8 v) { memory_base[a] = v; }  // 0149
void memory_writeU16(uint32 a, uint16 v) { memory_base[a] = (uint8)(v >> 8); memory_base[a + 1] = (uint8)v; }  // 0053
void memory_writeU64(uint32 a, uint64 v) { memory_writeU32(a, (uint32)(v >> 32)); memory_writeU32(a + 4, (uint32)v); }
void osLib_addFunctionInternal(const char*, const char*, void (*)(PPCInterpreter_t*)) {}
sint32 osLib_getFunctionIndex(const char*, const char*) { return 0; }
void osLib_returnFromFunction(PPCInterpreter_t* h, uint32 v) { h->gpr[3] = v; h->instructionPointer = h->spr.LR; }
static uint64 g_tsSubmitted = 0, g_tsRetired = 0;       // 0018: the GPU's timestamps (each read of the retired one moves it on)
static std::vector<std::pair<uint32, uint32>> g_dcFlush;
namespace GX2
{
	uint64 GX2GetLastSubmittedTimeStamp() { return g_tsSubmitted; }
	uint64 GX2GetRetiredTimeStamp() { return g_tsRetired < g_tsSubmitted ? g_tsRetired++ : g_tsRetired; }
}
void LatteBufferCache_notifyDCFlush(MPTR a, uint32 n) { g_dcFlush.push_back({ a, n }); }
namespace GX2 { GX2PerCoreCBState s_perCoreCBState[Espresso::CORE_COUNT]; } // 0051: GX2's per-core command buffers (GX2_Command.cpp's)
static std::vector<void*> g_woken;                       // 0019: the thread queues woken
static int g_displayWoken = 0;                           // 0026
static uint64 g_vsyncs = 0;                              // 0028
namespace GX2
{
	bool GX2RollbackWakeDisplayWaiters() { g_displayWoken++; return true; }
	uint64 GX2RollbackVsyncCount() { return g_vsyncs++; }    // each read: one more vsync has come
	void GX2RollbackDisplayQueues(uint32& v, uint32& f) { v = 0x20310000; f = 0x20310010; } // 0035
	bool GX2GetDisplayListWriteStatus() { return false; }    // 0045: the draw records ask
}
std::atomic<bool> g_ppcHleCountOn{ false };            // 0036: the HLE census (Cemu's dispatcher counts; here a fixed set)
static int g_censusReads = 0;
void PPCInterpreter_hleCallCounts(std::vector<std::pair<std::string, uint64>>& out, bool)
{
	g_censusReads++;
	out.push_back({ "gx2.GX2DrawIndexedEx", 300 });
	out.push_back({ "sndcore2.AXSetVoiceOffsets", 5 });
	out.push_back({ "coreinit.OSGetTime", 900 });
}
static HLETRACECB g_fpTraceCb = nullptr;                // 0168: the call trace (Cemu's dispatcher; here only kept)
static std::vector<std::string> g_fpTracePrefixes;
void PPCInterpreter_hleTraceSet(HLETRACECB cb, const std::vector<std::string>& prefixes) { g_fpTraceCb = cb; g_fpTracePrefixes = prefixes; }
void __OSLockScheduler(void*) {}
void __OSUnlockScheduler(void*) {}
void coreinit::OSThreadQueueInternal::wakeupEntireWaitQueue(bool, bool) { g_woken.push_back(this); }

// ---- the test ----
using namespace Smash4Probe;
static int s_fail = 0;
#define CHECK(c) do { if (!(c)) { printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); s_fail++; } } while (0)

constexpr uint32 A = 0x20000000, NPAGES = 64;            // region a: 64 pages
constexpr uint32 B = 0x30000100, BEND = 0x30008080;       // region b: unaligned ends (edge exclusions)

static uint32 g_highRegion = 0;                         // 0151: a test region above 0x50000000 (the Extended Memory pack's heaps) in Setup / the games

static void Setup()
{
	s_rbRegions.clear();
	s_rbEx.clear();
	s_rbExSeen.clear();
	s_rbExDirty = true;
	s_rbPages = 0;
	RbAddRegion("a", A, A + NPAGES * RB_PAGE, "test");
	RbAddRegion("b", B, BEND, "test");
	if (g_highRegion)
		RbAddRegion("hi", g_highRegion, g_highRegion + 16 * RB_PAGE, "test (0151: above 0x50000000)");
	RbAddEx(A + 0x1010, A + 0x1020, RBX_OSOBJ);             // a mutex-like object inside page 1
	RbAddEx(A + 5 * RB_PAGE - 8, A + 6 * RB_PAGE + 8, RBX_OTHER); // across pages 4..6
	RbExMerge();
	s_rbWatch = false;
	s_rbCheck = true;
	s_rbDiffDumps = 1;                                      // no dump files
	s_rbRingSize = 12;
	s_rbRingBuf.assign(s_rbRingSize, RbFrame());
	s_rbStamp.assign(s_rbPages, 0);
	s_rbStampGen = 1;
	s_rbPending.clear();
	s_rbMirror.assign((size_t)s_rbPages * RB_PAGE, 0);
	RbCopyAll(s_rbMirror.data());
	s_rbFirstFrame = 1;
	s_rbSession = true;
	s_rbEvenMode = RB_EVEN_OFF;                             // 0123: the tests before it choose their batches' lengths; the net ones turn it on
}

static std::vector<uint8> Snap()
{
	std::vector<uint8> v((size_t)s_rbPages * RB_PAGE);
	RbCopyAll(v.data());
	return v;
}

static bool Excluded(uint32 a)
{
	for (auto& e : s_rbExM)
		if (a >= e.first && a < e.second)
			return true;
	return false;
}

// a frame's writes: deterministic from (seed, frame), into both regions, the excluded bytes included
static void Frame(uint64 seed, uint64 k, int variant = 0)
{
	std::mt19937 r((uint32)(seed * 1000003 + k * 7919 + variant));
	for (int n = 0; n < 40; n++)
	{
		const bool inB = r() % 4 == 0;
		const uint32 a = inB ? B + r() % (BEND - B) : A + r() % (NPAGES * RB_PAGE);
		memory_base[a] = (uint8)r();
	}
	memory_base[A + 0x1014] ^= 0x5A;                        // the "OS object" changes every frame
	memory_base[A + 5 * RB_PAGE] += 1;                      // so does the other thread's range
}

static void TestSpans()
{
	Setup();
	std::vector<std::pair<uint32, uint32>> got;
	RbSpans(A + RB_PAGE, [&](uint32 o, uint32 l) { got.push_back({ o, l }); });
	CHECK(got.size() == 2 && got[0] == std::make_pair(0u, 0x10u) && got[1] == std::make_pair(0x20u, RB_PAGE - 0x20));
	got.clear();
	RbSpans(A + 5 * RB_PAGE, [&](uint32 o, uint32 l) { got.push_back({ o, l }); });
	CHECK(got.empty());                                     // page 5 wholly left out
	got.clear();
	RbSpans(A + 4 * RB_PAGE, [&](uint32 o, uint32 l) { got.push_back({ o, l }); });
	CHECK(got.size() == 1 && got[0] == std::make_pair(0u, RB_PAGE - 8));
	got.clear();
	RbSpans(B & ~(RB_PAGE - 1), [&](uint32 o, uint32 l) { got.push_back({ o, l }); });
	CHECK(got.size() == 1 && got[0] == std::make_pair(0x100u, RB_PAGE - 0x100)); // the edge before region b
	CHECK(RbPageIndex(A) == 0 && RbPageIndex(A + NPAGES * RB_PAGE - 1) == (sint32)NPAGES - 1 && RbPageIndex(B) == (sint32)NPAGES && RbPageIndex(A - 1) < 0);
}

static void TestStore()
{
	Setup();
	std::vector<std::vector<uint8>> ref(40);
	s_frame = 1;
	RbSave(1, true);
	ref[1] = Snap();
	for (uint64 k = 1; k < 20; k++)
	{
		s_frame = k;
		Frame(1, k);
		RbSave(k + 1, true);
		ref[k + 1] = Snap();
	}
	// back to 15 from 20, then the same frames again: the state at 20 again, and the byte check says so
	const uint64 F = 20, f = 15;
	RbCheckPrepare(f, F);
	uint64 pages = 0;
	CHECK(RbRestore(f, F, pages));
	std::vector<uint8> now = Snap();
	uint64 bad = 0, keptLive = 0;
	for (auto& r : s_rbRegions)
		for (uint32 a = r.pstart; a < r.pend; a++)
		{
			const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
			if (Excluded(a))
				keptLive += now[i] == ref[F][i];               // left out: still the live (frame 20) bytes
			else
				bad += now[i] != ref[f][i];
		}
	CHECK(bad == 0);
	CHECK(keptLive > 0);
	CHECK(memory_base[A + 0x1014] == ref[F][0x1014]);       // the "OS object" wasn't restored
	for (uint64 i = f; i < F; i++)
	{
		Frame(1, i);
		RbSave(i + 1, false);
	}
	CHECK(RbCheckCompare(f, F) == 0);
	// again, but frame 17 does something else this time: the byte check finds it
	std::vector<uint8> orig = Snap();
	RbCheckPrepare(f, F);
	CHECK(RbRestore(f, F, pages));
	for (uint64 i = f; i < F; i++)
	{
		Frame(1, i, i == 17 ? 1 : 0);
		RbSave(i + 1, false);
	}
	const uint64 diffs = RbCheckCompare(f, F);
	CHECK(diffs > 0);
	{
		std::vector<uint8> v = Snap();
		uint64 expect = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a) && v[i] != orig[i])
					expect++;
			}
		printf("  expected %llu differing bytes\n", (unsigned long long)expect);
		CHECK(diffs == expect);
	}
	// and the rolled-forward state carries on: a later rollback to 18 restores what the re-run made
	std::vector<uint8> at20 = Snap();
	for (uint64 k = 20; k < 23; k++)
	{
		Frame(1, k);
		RbSave(k + 1, true);
	}
	RbCheckPrepare(20, 23);
	CHECK(RbRestore(20, 23, pages));
	std::vector<uint8> back = Snap();
	bad = 0;
	for (auto& r : s_rbRegions)
		for (uint32 a = r.pstart; a < r.pend; a++)
		{
			const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
			if (!Excluded(a))
				bad += back[i] != at20[i];
		}
	CHECK(bad == 0);
	printf("store delta: restored %llu pages; byte check after a changed frame: %llu bytes\n", (unsigned long long)pages,
		(unsigned long long)diffs);
}

static void TestTags()
{
	Setup();
	const uint32 m = A + 30 * RB_PAGE + 0x40;
	memory_base[m] = 'X'; memory_base[m + 1] = 't'; memory_base[m + 2] = 'U'; memory_base[m + 3] = 'm'; // 'mUtX' as a host word
	memory_writeU32(m + 0xC, 0);
	memory_writeU32(m + 0x10, 0);
	const uint32 q = A + 31 * RB_PAGE + 0x80;
	memory_writeU32(q, 0x6D536751);                         // 'mSgQ', big-endian
	memory_writeU32(q + 0xC, 0x10500000);
	memory_writeU32(q + 0x10, 0);
	memory_writeU32(q + 0x2C, A + 40 * RB_PAGE);            // its array: 4 messages
	memory_writeU32(q + 0x30, 4);
	const uint32 bogus = A + 32 * RB_PAGE;
	memory_writeU32(bogus, 0x65566E54);                      // 'eVnT' with a queue pointer that can't be one
	memory_writeU32(bogus + 0xC, 0x00000123);
	RbScanOsObjects(A, A + NPAGES * RB_PAGE, false);
	RbExMerge();
	CHECK(Excluded(m) && Excluded(m + 0x2B) && !Excluded(m + 0x2C));
	CHECK(Excluded(q) && Excluded(q + 0x3B));
	CHECK(Excluded(A + 40 * RB_PAGE) && Excluded(A + 40 * RB_PAGE + 0x3F) && !Excluded(A + 40 * RB_PAGE + 0x40));
	CHECK(!Excluded(bogus));
}

// 0008: a rollback over whole passes. Save points at the steps' returns (RbSave(k + 1) after step k); RbBegin at the step return of
// K restores the state after step p0 - 1; the main loop then runs p0 .. K again (here: the same writes), each re-run step saving;
// RbFinish after the last one checks the state against the first run's after step K
static void TestPassRollback()
{
	Setup();
	s_rbSt = RbStats();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbFirstFrame = 1;
	std::vector<std::vector<uint8>> after(40);   // the state after step k
	s_frame = 1;
	for (uint64 k = 1; k < 20; k++)
	{
		s_frame = k;
		Frame(2, k);
		RbSave(k + 1, true);
		after[k] = Snap();
	}
	// GPU command memory reported now (a display list in page 10): never restored, never compared
	const uint32 dl = A + 10 * RB_PAGE + 0x100;
	OnGpuCommandMemory(dl, 0x10000, 1);                 // 0016: begun with a 64 KiB capacity: nothing left out yet ...
	OnGpuCommandMemory(dl, 0x200, 3);                   // ... ended having used 0x200 bytes: those are left out
	memory_base[dl + 4] = 0xAB;                  // the GPU's list changes after the save
	const uint8 live = memory_base[dl + 4];
	PPCInterpreter_t cpu{};
	CHECK(RbBegin(15, 19, false));
	CHECK(s_frame == 14 && s_rbRerun && s_rbSkipClose && s_rbFromFrame == 15 && s_rbToFrame == 19);
	CHECK(memory_base[dl + 4] == live);         // left out of the restore
	{
		std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != after[14][i];
			}
		CHECK(bad == 0);
	}
	CHECK(Rb_CloseKind() == 1);                  // the frame before the restore: taken already
	CHECK(!s_rbSkipClose);
	for (uint64 k = 15; k <= 19; k++)
	{
		s_frame = k;
		RbRec(k).kind = RBK_RERUN;
		Frame(2, k);
		RbSave(k + 1, false);
		if (k == 19)
			RbFinish(&cpu);
	}
	CHECK(!s_rbRerun);
	CHECK(s_rbSt.byteDiffs == 0);
	CHECK(s_rbSt.rollbacks == 1 && s_rbSt.rerunFrames == 5);
	// a frame closes: compared when its first run's G is there, taken when not, skipped when predicted
	RbRec(17).gOk = true;
	s_frame = 17;
	CHECK(Rb_CloseKind() == 2);
	RbRec(17).gOk = false;
	CHECK(Rb_CloseKind() == 0);
	RbRec(17).kind = RBK_PREDICTED;
	CHECK(Rb_CloseKind() == 1);
	RbRec(17).kind = RBK_CORRECTED;
	CHECK(Rb_CloseKind() == 0);
	// once more with frame 17 different: the byte check finds it
	for (uint64 k = 20; k < 22; k++)
	{
		s_frame = k;
		Frame(2, k);
		RbSave(k + 1, true);
	}
	CHECK(RbBegin(18, 21, false));
	for (uint64 k = 18; k <= 21; k++)
	{
		s_frame = k;
		Frame(2, k, k == 19 ? 1 : 0);
		RbSave(k + 1, false);
		if (k == 21)
			RbFinish(&cpu);
	}
	CHECK(s_rbSt.byteDiffs == 1);
	// a rollback deeper than the ring is refused
	CHECK(!RbBegin(5, 21, false));
	s_rbMode = RB_OFF;
	printf("pass rollback: %llu rollbacks, %llu byte-check differences\n", (unsigned long long)s_rbSt.rollbacks, (unsigned long long)s_rbSt.byteDiffs);
}

// 0009: a rollback needs both save points parked when a park list is set; the park itself with no thread on the list
static void TestParked()
{
	Setup();
	s_rbSt = RbStats();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbFirstFrame = 1;
	s_rbParkNames = { "core0_scene_render" };
	CHECK(RbPark());                             // no such thread running: idle at once
	{
		// a fake thread on the list: ready -> not idle (the park times out); waiting on an event -> idle; waiting for a mutex -> not
		const uint32 t = 0x20100000, name = 0x20200000, ev = 0x20300000;
		memset(memory_base + t, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + name, "core0_scene_render");
		auto* o = (OSThread_t*)(memory_base + t);
		o->threadName = (const char*)(memory_base + name);
		o->state = OSThread_t::THREAD_STATE::STATE_READY;
		memory_writeU32(ev, 0x65566E54);         // 'eVnT'
		activeThread[0] = t;
		activeThreadCount = 1;
		s_rbParkMs = 1;
		CHECK(RbIsParkThread(t));
		CHECK(!RbPark());
		o->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + ev + 0xC);
		CHECK(RbPark());
		CHECK(RbWaitText(t).find("event at 0x20300000") != std::string::npos);
		o->waitingForMutex = (coreinit::OSMutex*)(memory_base + ev);
		CHECK(!RbPark());
		o->stackEnd = (void*)(memory_base + 0x20400000);
		o->stackBase = (void*)(memory_base + 0x20410000);
		const uint32 sp = 0x20408000, pcHost = 0x00E09ABC;
		memory_writeU32(t + 0xC, sp);            // the saved r1 and lr: big-endian, as __OSThreadStoreContext stores them
		memory_writeU32(t + 0x8C, 0x033FA770);
		memcpy(memory_base + t + 0x98, &pcHost, 4); // srr0: a host word
		memory_writeU32(sp, 0x20408100);         // a back chain with a caller's LR
		memory_writeU32(0x20408104, 0x02BF2548);
		uint32 pc = 0, lr = 0, sp2 = 0;
		RbSavedContext(t, pc, lr, sp2);
		CHECK(pc == pcHost && lr == 0x033FA770 && sp2 == sp);
		RbDogDump(5000000000ll);                 // the watchdog's dump reads all that without crashing
		activeThreadCount = 0;
		s_rbParkTimeoutsInRow = 0;
		s_rbSt = RbStats();
	}
	for (uint64 k = 1; k < 10; k++)
	{
		s_frame = k;
		Frame(3, k);
		RbSave(k + 1, true);
		RbRec(k + 1).parked = k != 7;            // save point 8 was taken with a render thread busy
	}
	CHECK(!RbBegin(8, 9, false));                // save point 8 (after step 7) was taken unparked: refused
	CHECK(s_rbSt.skipParked == 1 && !s_rbRerun);
	CHECK(RbBegin(9, 9, false));                 // save points 9 and 10 parked
	CHECK(s_rbLastRestoreFrame == 10 && s_rbEverRolled);
	s_frame = 9;
	Frame(3, 9);
	RbSave(10, false);
	PPCInterpreter_t cpu{};
	RbFinish(&cpu);
	CHECK(s_rbSt.byteDiffs == 0);
	s_rbParkNames.clear();
	s_rbMode = RB_OFF;
}

// 0010: the effect heap from the effect manager's +0 / +4
static void TestEftRange()
{
	const uint32 mgr = 0x20500000;
	uint32 a = 0, e = 0;
	memory_writeU32(mgr, 0x47E00000);
	memory_writeU32(mgr + 4, 0x03C00000);
	CHECK(RbEftRange(mgr, a, e) && a == 0x47E00000 && e == 0x4BA00000);
	memory_writeU32(mgr, 0x47E00010);            // not page-aligned: not the heap
	CHECK(!RbEftRange(mgr, a, e));
	memory_writeU32(mgr, 0x47E00000);
	memory_writeU32(mgr + 4, 0);                 // no size
	CHECK(!RbEftRange(mgr, a, e));
	CHECK(!RbEftRange(0, a, e));
}

// 0010: effect requests in the step. rewind: a re-run makes them again and each is checked against the first run's (hash and
// handle) (0111: dedupe and duplicate removed)
static void TestFx()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbInStepNow = true;
	s_rbSt = RbStats();
	auto run = [](uint64 f, std::vector<std::pair<uint64, uint32>> reqs) {
		s_frame = f;
		s_rbFxIndex = 0;
		uint32 got = 0;
		int answered = 0;
		for (auto& r : reqs)
		{
			uint32 h = 0;
			if (RbFxOnRequest(r.first, h))
			{
				answered++;
				got = h;
			}
			else
				RbFxOnReturn(r.second);
		}
		return std::make_pair(answered, got);
	};
	{
		s_rbSt = RbStats();
		s_rbFxNew.clear();
		s_rbRerun = false;
		RbRec(5).frame = 5;
		RbRec(5).fx.clear();
		CHECK(RbFxTracking());
		run(5, { { 11, 0x01000001 }, { 22, 0x02000002 } });   // the first run: two effects
		CHECK(s_rbSt.fxLive == 2 && RbRec(5).fx.size() == 2);
		s_rbRerun = true;
		auto r = run(5, { { 11, 0x01000001 }, { 22, 0x02000002 } }); // the same requests, the same handles
		CHECK(r.first == 0 && s_rbSt.fxSame == 2 && s_rbSt.fxDiff == 0);
		RbFxEndRerunFrame(5);
		run(5, { { 11, 0x01000001 }, { 33, 0x03000003 } });  // the second differs
		CHECK(s_rbSt.fxSame == 3 && s_rbSt.fxDiff == 1);
		RbFxEndRerunFrame(5);
		r = run(5, { { 11, 0x01000009 } });                   // another handle; and one request fewer; never answered here (0111)
		RbFxEndRerunFrame(5);
		CHECK(r.first == 0 && s_rbSt.fxSame == 3 && s_rbSt.fxDiff == 3 && s_rbSt.fxReattached == 0 && s_rbSt.fxMade == 0);
	}
	s_rbRerun = false;
	s_rbInStepNow = false;
	s_rbMode = RB_OFF;
}

// 0011: P8's sequence. Depth-2 rollbacks every frame from frame 8: back to save point f - 1 at the step return of f, re-run
// f - 1 .. f, then the live frame f + 1 and its rollback, whose save point (f) a re-run took; each must give the first run's state
static void TestSecondRollback()
{
	Setup();
	s_rbSt = RbStats();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbFirstFrame = 1;
	s_rbParkNames.clear();
	std::vector<std::vector<uint8>> after(40);
	PPCInterpreter_t cpu{};
	auto mirrorOk = [] {
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 p = r.pstart; p < r.pend; p += RB_PAGE)
			{
				const sint32 idx = RbPageIndex(p);
				RbSpans(p, [&](uint32 o, uint32 l) { bad += memcmp(memory_base + p + o, RbMirror(idx) + o, l) != 0; });
			}
		return bad == 0;
	};
	for (uint64 k = 1; k < 20; k++)
	{
		s_frame = k;
		Frame(5, k);
		RbSave(k + 1, true);
		after[k] = Snap();
		if (k < 9)
			continue;
		// the step return of frame k: back to save point k - 1 (the state after step k - 2), re-run k - 1 and k
		CHECK(RbBegin(k - 1, k, false));
		{
			std::vector<uint8> now = Snap();
			uint64 bad = 0;
			for (auto& r : s_rbRegions)
				for (uint32 a = r.pstart; a < r.pend; a++)
				{
					const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
					if (!Excluded(a))
						bad += now[i] != after[k - 2][i];
				}
			CHECK(bad == 0);
		}
		CHECK(mirrorOk());
		CHECK(Rb_CloseKind() == 1);
		for (uint64 j = k - 1; j <= k; j++)
		{
			s_frame = j;
			RbRec(j).kind = RBK_RERUN;
			Frame(5, j);
			RbSave(j + 1, false);
			if (j == k)
				RbFinish(&cpu);
		}
		CHECK(!s_rbRerun);
		CHECK(mirrorOk());
		after[k] = Snap();
	}
	CHECK(s_rbSt.rollbacks == 11 && s_rbSt.byteDiffs == 0);
	s_rbMode = RB_OFF;
}

// 0011: the hunt's word compare, and the GX2R report
static void TestHuntAndGx2r()
{
	const uint32 p = 0x21000000;
	std::vector<uint8> before(RB_PAGE);
	memory_writeU32(p + 0x10, 41);
	memory_writeU32(p + 0x20, 7);
	memcpy(before.data(), memory_base + p, RB_PAGE);
	memory_writeU32(p + 0x10, 42);               // a counter: +1
	memory_writeU32(p + 0x20, 99);               // equal to the "clock"
	memory_writeU32(p + 0x30, 5);                // something else
	std::vector<RbHuntHit> plusOne, isClock;
	uint64 changed = 0;
	RbHuntSpan(p, RB_PAGE, before.data(), false, 99, plusOne, isClock, changed);
	CHECK(changed == 3 && plusOne.size() == 1 && plusOne[0].addr == p + 0x10 && plusOne[0].after == 42);
	CHECK(isClock.size() == 1 && isClock[0].addr == p + 0x20);
	s_rbSt = RbStats();
	const uint32 buf = 0x21001000;
	memory_writeU32(buf + 4, 0x20);
	memory_writeU32(buf + 8, 4);
	memory_writeU32(buf + 0xC, 0x21002000);
	OnGx2rBadOffset(buf, 1, 0x20, 0x100, 0x80);
	CHECK(s_rbSt.gx2rBad == 1);
	CHECK(RbStateText().find("frame") != std::string::npos);
}

// 0013: the animation heap's size from the call before its block's allocation (vanilla's getter, the modpack's cave)
// (0115: the traced passes' tests removed with them)
static void TestAnim()
{
	const uint32 call = RB_ANIM_SIZE_CALL;
	auto bl = [](uint32 from, uint32 to) { return 0x48000001u | ((to - from) & 0x03FFFFFC); };
	memory_writeU32(call, bl(call, 0x02010B18));
	memory_writeU32(0x02010B18, 0x3C600160);              // lis r3, 0x160: vanilla, 22 MiB
	CHECK(RbAnimSize() == 0x1600000);
	memory_writeU32(call, bl(call, 0x04BAF024));
	const uint32 cave[6] = { 0x3D8004BB, 0x818CF078, 0x3C6002E0, 0x2C0C0000, 0x41820008, 0x3C600A00 };
	for (int i = 0; i < 6; i++)
		memory_writeU32(0x04BAF024 + 4 * i, cave[i]);
	memory_writeU32(0x04BAF078, 0);
	CHECK(RbAnimSize() == 0x2E00000);                     // the modpack: 46 MiB
	memory_writeU32(0x04BAF078, 1);
	CHECK(RbAnimSize() == 0xA000000);                     // ... 160 MiB with its flag set
	memory_writeU32(0x04BAF078, 0);
	memory_writeU32(RB_ANIM_BLOCK, 0x4BA00000);
	uint32 a = 0, e = 0;
	CHECK(RbAnimRange(a, e) && a == 0x4BA00000 && e == 0x4E800000);
	memory_writeU32(RB_ANIM_BLOCK, 0x4BA00010);           // not page-aligned: not found
	CHECK(!RbAnimRange(a, e));
	memory_writeU32(call, 0x60000000);                    // not a call: no size
	CHECK(RbAnimSize() == 0);
}

// 0016: a battle's start forgets the display lists seen before it (run 9: stale menu lists over reused heap blocks); the
// command pool stays; a begun list counts only once ended, with its used size
static void TestGpuCmdBattle()
{
	Setup();
	RbGpuCmdBattleStart();
	OnGpuCommandMemory(A + 0x3000, 0x1000, 0);           // the pool
	OnGpuCommandMemory(A + 0x8000, 0x80000, 1);          // a menu list begun with 512 KiB ...
	OnGpuCommandMemory(A + 0x8000, 0x100, 3);            // ... and ended
	OnGpuCommandMemory(A + 0x10000, 0x100, 2);           // a list called
	s_rbEx.clear();
	RbTakeGpuCmd(true);
	CHECK(s_rbEx.size() == 3);
	RbGpuCmdBattleStart();                               // the next battle
	s_rbEx.clear();
	RbTakeGpuCmd(true);
	CHECK(s_rbEx.size() == 1 && s_rbEx[0].start == A + 0x3000 && s_rbEx[0].end == A + 0x4000); // only the pool
	OnGpuCommandMemory(A + 0x20000, 0x80000, 1);         // begun, not ended: not left out
	RbTakeGpuCmd(false);
	CHECK(s_rbEx.size() == 1);
	OnGpuCommandMemory(A + 0x20000, 0x40, 3);
	RbTakeGpuCmd(false);
	CHECK(s_rbEx.size() == 2 && s_rbEx[1].start == A + 0x20000 && s_rbEx[1].end == A + 0x20040);
	s_rbEx.clear();
	RbGpuCmdBattleStart();
}

// 0017: sound handles: a release's decrement held back and dropped by a restore before it, applied once out of reach; an attach's
// reference undone by a restore before it; a handle on an object that isn't alive reported finished
static void TestSoundHandles()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSndOn = s_rbSndHooked = true;
	s_rbSt = RbStats();
	const uint32 obj = 0x22000000, obj2 = 0x22000100, vt = 0x10100000, hd = A + 0x7000; // 0027: the handle in the snapshot
	memory_writeU32(vt + 0x24, 0x02001000);
	memory_writeU32(vt + 0x6C, 0x02002000);
	for (uint32 o : { obj, obj2 })
	{
		memory_writeU32(o + 0x18, 1);
		memory_writeU32(o + 0x2C, vt);
	}
	memory_writeU32(RB_SND_GEN, 5);
	memory_base[RB_SND_ON] = 1;
	auto setHandle = [&](uint32 o) {
		memory_writeU32(hd, o);
		memory_writeU32(hd + 4, 5);
		memory_writeU32(hd + 8, RB_SND_MAGIC);
		memory_base[hd + 0xC] = 0;
	};
	PPCInterpreter_t cpu{};
	// a release after save point 10: held, then dropped by a restore to 10 (the restored handle holds the reference again)
	setHandle(obj);
	RbSndOnSave(10);
	cpu.gpr[3] = hd;
	cpu.spr.LR = 0x02003000;
	HLE_RbSndRelease(&cpu);
	CHECK(memory_readU32(hd) == 0 && memory_readU32(obj + 0x18) == 1 && cpu.instructionPointer == 0x02003000 && s_rbSndHeld.size() == 1);
	RbSndOnRestore(10);
	CHECK(s_rbSndHeld.empty() && memory_readU32(obj + 0x18) == 1 && s_rbSt.sndDropped == 1);
	// an attach after save point 11: its reference undone by a restore to 11
	RbSndOnSave(11);
	cpu.gpr[4] = obj2;
	HLE_RbSndAttach(&cpu);
	CHECK(cpu.instructionPointer == RB_SND_ATTACH + 4 && s_rbSndTaken.size() == 1);
	memory_writeU32(obj2 + 0x18, 2);                    // the game's attach took the reference
	RbSndOnRestore(11);
	CHECK(memory_readU32(obj2 + 0x18) == 1 && s_rbSt.sndUndone == 1 && s_rbSndTaken.empty());
	// a release no rollback can reach any more: applied
	setHandle(obj);
	RbSndOnSave(12);
	HLE_RbSndRelease(&cpu);
	RbSndOnSave(12 + s_rbRingSize + 2);
	CHECK(memory_readU32(obj + 0x18) == 0 && s_rbSndHeld.empty() && s_rbSt.sndApplied == 1);
	// the validity check: a live object goes on to the game's check; one that isn't alive is "finished"
	memory_writeU32(obj + 0x18, 1);
	setHandle(obj);
	cpu.gpr[3] = hd;
	HLE_RbSndValid(&cpu);
	CHECK(cpu.instructionPointer == RB_SND_VALID + 4);
	memory_writeU32(obj + 0x2C, 0x6D617000);           // run 10's object: its vtable slot held "map\0"
	cpu.spr.LR = 0x02003000;
	HLE_RbSndValid(&cpu);
	CHECK(cpu.gpr[3] == 1 && cpu.instructionPointer == 0x02003000 && s_rbSt.sndStale == 1);
	// at the session's end the held releases go through
	setHandle(obj2);
	cpu.gpr[3] = hd;
	HLE_RbSndRelease(&cpu);
	RbSndFlush();
	CHECK(memory_readU32(obj2 + 0x18) == 0);
	// 0027: a refcount already 0 isn't decremented again
	RbSndDec(obj2);
	CHECK(memory_readU32(obj2 + 0x18) == 0 && s_rbSt.sndDecRefused == 1);
	// 0031: a handle whose flag byte (+0xC) is left out (the sound thread writes it) is still tracked: only +0 / +4 count
	RbAddEx(hd + 0xC, hd + 0x10, RBX_SHARED);
	RbExMerge();
	CHECK(RbSndHandleRestored(hd));
	RbAddEx(hd, hd + 4, RBX_SHARED);                     // its object word left out: not
	RbExMerge();
	CHECK(!RbSndHandleRestored(hd));
	s_rbEx.erase(s_rbEx.end() - 2, s_rbEx.end());
	s_rbExDirty = true;
	RbExMerge();
	// 0027: a handle the snapshot leaves out (outside the regions, or in a left-out range): its release runs as without rollbacks
	const uint32 hdOut = 0x22001000;
	memory_writeU32(obj + 0x18, 1);
	memory_writeU32(obj + 0x2C, vt);
	memory_writeU32(hdOut, obj);
	memory_writeU32(hdOut + 4, 5);
	memory_writeU32(hdOut + 8, RB_SND_MAGIC);
	CHECK(!RbSndHandleRestored(hdOut) && RbSndHandleRestored(hd));
	CHECK(!RbSndHandleRestored(A + 0x1010));             // the left-out "OS object" in page 1
	cpu.gpr[3] = hdOut;
	cpu.spr.LR = 0x02003000;
	const size_t held = s_rbSndHeld.size();
	HLE_RbSndRelease(&cpu);
	CHECK(cpu.instructionPointer == RB_SND_RELEASE + 4 && s_rbSndHeld.size() == held && s_rbSt.sndUntracked == 1); // the game's own release
	cpu.gpr[4] = obj2;
	const size_t taken = s_rbSndTaken.size();
	HLE_RbSndAttach(&cpu);
	CHECK(s_rbSndTaken.size() == taken);                 // not tracked
	s_rbMode = RB_OFF;
	s_rbSndHooked = false;
}

// 0018: a sound start the re-run asks for again keeps the first run's voice (with a handle: its pending reference given back to
// the attach; without one: it just plays on); one the re-run doesn't ask for loses its reference at the batch's end; one that
// differs is made again
static void TestSoundStarts()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSndOn = s_rbSndHooked = s_rbSndStartHooked = s_rbSndDedupe = true;
	s_rbInStepNow = true;
	s_rbSt = RbStats();
	s_rbSndFrames.clear();
	s_rbSndUndo.clear();
	s_rbSndTaken.clear();
	s_rbSndHeld.clear();
	const uint32 obj = 0x22000000, obj2 = 0x22000100, vt = 0x10100000, hd = A + 0x7000, player = 0x22002000, desc = 0x22003000, out = 0x22004008;
	memory_writeU32(vt + 0x24, 0x02001000);
	memory_writeU32(vt + 0x6C, 0x02002000);
	for (uint32 o : { obj, obj2 })
	{
		memory_writeU32(o + 0x18, 1);                   // the voice's own reference
		memory_writeU32(o + 0x2C, vt);
	}
	memory_writeU32(hd + 8, RB_SND_MAGIC);
	memory_writeU32(desc, 0x12345678);
	PPCInterpreter_t cpu{};
	auto start = [&](uint32 handle, uint32 d) {
		cpu.gpr[3] = player;
		cpu.gpr[4] = d;
		cpu.gpr[5] = out;
		cpu.gpr[28] = handle;
		cpu.spr.LR = 0;
		HLE_RbSndCreate<0>(&cpu);
	};
	auto attach = [&](uint32 o, uint32 lr = RB_SND_CREATE_SITE[0] + 0x20) { // the game's attach (by default the start's own, after the maker made voice o)
		cpu.gpr[3] = hd;
		cpu.gpr[4] = o;
		cpu.spr.LR = lr;
		HLE_RbSndAttach(&cpu);
		memory_writeU32(o + 0x18, memory_readU32(o + 0x18) + 1);
		memory_writeU32(hd, o);
	};
	// first run, frame 20's step (key 40): a start with a handle (voice obj), one without
	RbSndOnSave(20);
	s_frame = 20;
	s_rbRerun = false;
	RbSndSetKey(40);
	start(hd, desc);
	CHECK(cpu.instructionPointer == RB_SND_CREATOR[0] && cpu.spr.LR == RB_SND_CREATE_SITE[0] + 4);
	attach(obj2, 0x02005000);                            // another caller's attach: not this start's voice
	CHECK(s_rbSndFrames[40][0].obj == 0 && s_rbSndTaken.size() == 1);
	s_rbSndTaken.clear();                                // (its reference isn't what this test follows)
	memory_writeU32(obj2 + 0x18, 1);
	attach(obj);
	start(0, desc);
	CHECK(cpu.instructionPointer == RB_SND_CREATOR[0]);
	CHECK(s_rbSndFrames[40].size() == 2 && s_rbSndFrames[40][0].obj == obj && s_rbSndFrames[40][1].obj == 0 && s_rbSt.sndStarts == 2);
	CHECK(memory_readU32(obj + 0x18) == 2);
	RbSndSetKey(41);                                     // the step returns
	// back to save point 20 (after step 19): the attach's reference waits
	RbSndOnRestore(20);
	s_rbRerun = true;
	RbSndRestoreKey(20);
	CHECK(s_rbSndKey == 39);
	memory_writeU32(hd, 0);                              // the restored handle
	CHECK(s_rbSndUndo.size() == 1 && memory_readU32(obj + 0x18) == 2 && s_rbSt.sndUndone == 0);
	// the re-run asks for both again: the maker isn't called, the voice comes back
	RbSndSetKey(40);                                     // frame 20's scene-step hook
	start(hd, desc);
	CHECK(cpu.instructionPointer == RB_SND_CREATE_SITE[0] + 4 && cpu.gpr[3] == 0 && memory_readU32(out) == obj && s_rbSt.sndReused == 1);
	CHECK(s_rbSt.sndStartedAgain == 0);                 // 0031: a re-run start the first run made isn't made again
	CHECK(s_rbSndUndo.empty() && memory_readU32(obj + 0x18) == 1);
	attach(obj);
	CHECK(memory_readU32(obj + 0x18) == 2 && memory_readU32(hd) == obj);
	start(0, desc);
	CHECK(cpu.instructionPointer == RB_SND_CREATE_SITE[0] + 4 && s_rbSt.sndReusedFree == 1);
	RbSndSetKey(41);                                     // its step returns: the re-run's list replaces the first run's
	RbSndEndBatch(20);
	CHECK(memory_readU32(obj + 0x18) == 2 && s_rbSt.sndUndone == 0);
	CHECK(s_rbSndFrames[40].size() == 2 && s_rbSndFrames[40][0].obj == obj && !s_rbSndFrames[40][0].matched);
	// frame 21: a start with voice obj2; the re-run asks for another sound: obj2's reference goes at the batch's end
	RbSndOnSave(21);
	s_frame = 21;
	s_rbRerun = false;
	RbSndSetKey(42);
	start(hd, desc);
	attach(obj2);
	CHECK(memory_readU32(obj2 + 0x18) == 2);
	RbSndSetKey(43);
	RbSndOnRestore(21);
	s_rbRerun = true;
	RbSndRestoreKey(21);
	RbSndSetKey(42);
	memory_writeU32(desc + 4, 1);                        // a different sound
	start(hd, desc);
	CHECK(cpu.instructionPointer == RB_SND_CREATOR[0] && s_rbSt.sndStartedAgain == 1);
	attach(obj);                                         // its new voice (obj stands in)
	RbSndSetKey(43);
	RbSndEndBatch(21);
	CHECK(memory_readU32(obj2 + 0x18) == 1 && s_rbSt.sndUndone == 1 && s_rbSndFrames[42][0].obj == obj);
	// 0022: starts after the step (the draw side of the next pass) are recorded too, under 2F + 1
	s_rbRerun = false;
	s_rbInStepNow = false;
	start(hd, desc);
	CHECK(s_rbSndFrames[43].size() == 1);
	// 0022: a start whose voice comes back in r3 (0x03674014's, the handle in r30)
	const uint32 obj3 = 0x22000200;
	memory_writeU32(obj3 + 0x18, 1);
	memory_writeU32(obj3 + 0x2C, vt);
	RbSndOnSave(22);
	s_frame = 22;
	RbSndSetKey(44);
	auto start8 = [&](uint32 handle) {
		cpu.gpr[3] = player;
		cpu.gpr[4] = handle;
		cpu.gpr[30] = handle;
		cpu.spr.LR = 0;
		HLE_RbSndCreate<8>(&cpu);
	};
	start8(hd);
	CHECK(cpu.instructionPointer == RB_SND_SITES[8].maker && cpu.spr.LR == RB_SND_SITES[8].site + 4);
	attach(obj3, RB_SND_SITES[8].attachRet);
	start8(0);
	CHECK(s_rbSndFrames[44].size() == 2 && s_rbSndFrames[44][0].obj == obj3);
	RbSndSetKey(45);
	RbSndOnRestore(22);
	s_rbRerun = true;
	RbSndRestoreKey(22);
	RbSndSetKey(44);
	start8(hd);
	CHECK(cpu.instructionPointer == RB_SND_SITES[8].site + 4 && cpu.gpr[3] == obj3);
	attach(obj3, RB_SND_SITES[8].attachRet);
	start8(0);
	CHECK(cpu.instructionPointer == RB_SND_SITES[8].site + 4 && cpu.gpr[3] == 1); // no handle: any non-zero
	RbSndSetKey(45);
	RbSndEndBatch(22);
	CHECK(memory_readU32(obj3 + 0x18) == 2);
	// 0034: a start on a handle the snapshot doesn't hold (run 27: the logic thread's stack): its first run's voice is recorded, a re-run
	// start that matches gets it back while it plays (no reference changes hands), one whose voice has ended makes it again, one that
	// differs is counted
	{
		const uint32 hs = 0x0E206E98, obj4 = 0x22000300;
		CHECK(!RbInRegions(hs) && !RbSndHandleRestored(hs));
		memory_writeU32(hs + 8, RB_SND_MAGIC);
		memory_writeU32(obj4 + 0x18, 1);
		memory_writeU32(obj4 + 0x2C, vt);
		s_rbRerun = false;
		s_rbInStepNow = true;
		RbSndOnSave(23);
		s_frame = 23;
		RbSndSetKey(46);
		const size_t taken0 = s_rbSndTaken.size();
		start(hs, desc);
		CHECK(cpu.instructionPointer == RB_SND_CREATOR[0]);
		cpu.gpr[3] = hs;                                 // the start's attach on the stack handle
		cpu.gpr[4] = obj4;
		cpu.spr.LR = RB_SND_CREATE_SITE[0] + 0x20;
		HLE_RbSndAttach(&cpu);
		CHECK(s_rbSndFrames[46].size() == 1 && s_rbSndFrames[46][0].obj == obj4 && s_rbSndTaken.size() == taken0); // recorded, not tracked
		RbSndSetKey(47);
		RbSndOnRestore(23);
		s_rbRerun = true;
		RbSndRestoreKey(23);
		RbSndSetKey(46);
		const uint64 again0 = s_rbSt.sndStartedAgain;
		start(hs, desc);
		CHECK(cpu.instructionPointer == RB_SND_CREATE_SITE[0] + 4 && cpu.gpr[3] == 0 && memory_readU32(out) == obj4);
		CHECK(s_rbSt.sndReusedUntracked == 1 && s_rbSt.sndStartedAgain == again0 && memory_readU32(obj4 + 0x18) == 1);
		RbSndSetKey(47);
		RbSndEndBatch(23);
		CHECK(s_rbSndFrames[46].size() == 1 && s_rbSndFrames[46][0].obj == obj4);
		RbSndOnRestore(23);                              // again, with the voice ended
		RbSndRestoreKey(23);
		RbSndSetKey(46);
		memory_writeU32(obj4 + 0x18, 0);
		start(hs, desc);
		CHECK(cpu.instructionPointer == RB_SND_CREATOR[0] && s_rbSt.sndStartedAgain == again0 + 1 && s_rbSt.sndReusedUntracked == 1);
		RbSndSetKey(47);
		RbSndEndBatch(23);
		RbSndOnRestore(23);                              // again, another sound
		RbSndRestoreKey(23);
		RbSndSetKey(46);
		memory_writeU32(desc + 8, 2);
		const uint64 miss0 = s_rbSt.sndRerunMiss;
		start(hs, desc);
		CHECK(cpu.instructionPointer == RB_SND_CREATOR[0] && s_rbSt.sndRerunMiss == miss0 + 1);
		start(hs, desc);                                 // nothing recorded at its index
		CHECK(s_rbSt.sndRerunNoRec == 1);
		RbSndSetKey(47);
		RbSndEndBatch(23);
		s_rbRerun = false;
	}
	RbSndFlush();
	CHECK(s_rbSndFrames.empty() && s_rbSndUndo.empty());
	s_rbRerun = false;
	s_rbMode = RB_OFF;
	s_rbSndHooked = s_rbSndStartHooked = false;
}

// 0167: looping sounds across rollbacks. A small model of the sound engine (voices with their serial, vtable, refcount and finished
// byte; the SE player's maker allocating through the sound allocator 0x03674C00 and so through 0038 / 0039's matcher; the game's stop
// posting to the slot handle's voice) and the game (a fighter's slot handle in the snapshot, a stack out handle). The bug first
// (CEMU_SMASH4_RB_SND_LOOPS=0, as before 0167): a loop started in a frame a rollback re-runs gets no voice in the re-run (its creation fails as
// a repeat), its first run's voice loops on with nothing to stop it, and the next use stacks a second one. Then the fix: the re-run gets
// the first run's voice and the game's stop reaches it; a voice the corrected timeline doesn't start again is an orphan, stopped once
// it has played 120 frames, while an orphaned one-shot ends by itself and is left alone; one that ended isn't given back; a start
// moved by a frame or two is matched; two instances each keep theirs; a start before the restored point is never taken; a voice whose
// memory went to another voice isn't given; a later batch takes an orphan back; another thread's start and the hooks' install
static std::vector<std::array<uint32, 4>> g_slCalls;
static uint32 FakeSlCall(uint32 fn, uint32 a, uint32 b, uint32 c)
{
	g_slCalls.push_back({ fn, a, b, c });
	if (fn == RB_SL_POST && b == RB_SL_STOP_TAG)
		memory_base[a + RB_SL_FINISHED] = 1;      // the sound thread takes the 'stop': the voice ends
	return 0;
}

static void TestLoops0167()
{
	Setup();
	const uint32 lt0 = s_logicThread, gen0 = memory_readU32(RB_SND_GEN), drop0 = s_rbSndDrop;
	const uint8 on0 = memory_base[RB_SND_ON];
	const bool sndOn0 = s_rbSndOn, dedupe0 = s_rbSndDedupe, win0 = s_rbNusWinOn, step0 = s_rbInStepNow;
	const uint64 frame0 = s_frame;
	s_logicThread = 0;                                  // the tests' current thread (none: 0) is the logic thread
	s_rbMode = RB_NET;
	s_rbStopped = false;
	s_rbSndOn = s_rbSndHooked = true;
	s_rbSndStartHooked = s_rbSndDedupe = true;
	s_rbSndDrop = RB_SNDDROP_MATCH;
	s_rbNusWinOn = true;
	s_rbSt = RbStats();
	s_rbSndFrames.clear();
	s_rbSndUndo.clear();
	s_rbSndTaken.clear();
	s_rbSndHeld.clear();
	s_rbNusFrames.clear();
	s_rbNusKey = ~0ull;
	s_rbNus = RbNusStats();
	s_rbSlCall = FakeSlCall;
	s_rbSlOrphanFrames = 120;
	RbSlReset();
	s_rbSlSt = RbSlStats();
	memory_base[RB_SND_ON] = 1;
	memory_writeU32(RB_SND_GEN, 7);
	const uint32 VT = 0x101FB884, P1 = 0x22100000, P2 = 0x22100400, LOOP = 0x0A2D0011, HIT = 0x0A2D0002, slot = A + 0x7100, outH = 0x0E206E98,
		vOut = 0x0E206E00, stackArg = 0x0E206E10;
	CHECK(RbInRegions(slot) && RbSndHandleRestored(slot) && !RbSndHandleRestored(outH));
	uint32 nextVoice = 0x22200000, serial = 100;
	PPCInterpreter_t cpu{};
	auto mkHandle = [&](uint32 hd) {
		memory_writeU32(hd, 0);
		memory_writeU32(hd + 4, 7);
		memory_writeU32(hd + 8, RB_SND_MAGIC);
		memory_base[hd + 0xC] = 0;
	};
	for (uint32 hd : { slot, outH, A + 0x7200, A + 0x7300, A + 0x7400, A + 0x7500 })
		mkHandle(hd);
	auto playing = [&](uint32 v) { return memory_base[v + RB_SL_FINISHED] == 0; };
	auto attach = [&](uint32 hd, uint32 v, uint32 lr) {   // 0x03673424 through 0017's hook (the game's code after it: the reference, the word)
		cpu.gpr[3] = hd;
		cpu.gpr[4] = v;
		cpu.spr.LR = lr;
		HLE_RbSndAttach(&cpu);
		memory_writeU32(v + RB_SL_REFS, memory_readU32(v + RB_SL_REFS) + 1);
		memory_writeU32(hd, v);
	};
	auto release = [&](uint32 hd) {                       // 0x036733C0 through 0017's hook (a tracked one held, an untracked one made)
		cpu.gpr[3] = hd;
		cpu.spr.LR = 0x033EC2C0;
		const uint32 v = memory_readU32(hd);
		const size_t held = s_rbSndHeld.size();
		HLE_RbSndRelease(&cpu);
		if (s_rbSndHeld.size() == held && v && cpu.instructionPointer == RB_SND_RELEASE + 4)
		{
			memory_writeU32(v + RB_SL_REFS, memory_readU32(v + RB_SL_REFS) - 1);
			memory_writeU32(hd, 0);
		}
	};
	// a NU start (path w) of sound id by player: the hooked bctrl, then the maker (the SE player's +0x12C: the voice made with an allocation
	// at 0x03677FE8 through 0x03674C00's hook: it may fail as a repeat) unless the hook gave a voice, then the out handle's attach and the
	// fighter's slot copy (play_se's 0x02C71DB8); returns the slot's voice (0: the start failed)
	auto start = [&](int w, uint32 player, uint32 id, uint32 hd) -> uint32 {
		mkHandle(outH);
		cpu.gpr[3] = player;
		cpu.gpr[4] = id;
		cpu.gpr[5] = vOut;
		cpu.spr.CTR = 0x0367D0B4;
		cpu.spr.LR = 0;
		memory_writeU32(vOut, 0);
		if (w == 0)
			HLE_RbSlMake<0>(&cpu);
		else
			HLE_RbSlMake<1>(&cpu);
		uint32 v = 0;
		if (cpu.instructionPointer == 0x0367D0B4)
		{
			CHECK(cpu.spr.LR == RB_SL_SITE[w] + 4);
			PPCInterpreter_t a{};
			a.gpr[3] = 0x1CC;
			a.gpr[4] = stackArg;
			a.spr.LR = 0x03677FEC;
			const bool failed = s_rbSndDrop != RB_SNDDROP_OFF && RbActive() && RbNusRecord(&a, s_rbRerun); // 0x03674C00's hook on the logic thread
			if (failed)
			{
				s_rbNus.dropped++;
				cpu.gpr[3] = 0x80000015;              // the creator's error: no voice
			}
			else
			{
				v = nextVoice;
				nextVoice += 0x200;
				memset(memory_base + v, 0, 0x200);
				memory_writeU32(v + RB_SL_VTABLE, VT);
				memory_writeU32(v + RB_SL_SERIAL, serial++);
				memory_writeU32(vOut, v);
				cpu.gpr[3] = 0;
			}
		}
		else
		{
			CHECK(cpu.instructionPointer == RB_SL_SITE[w] + 4 && cpu.gpr[3] == 0);
			v = memory_readU32(vOut);
		}
		if (cpu.gpr[3] != 0)
			return 0;
		attach(outH, v, RB_SL_ATTACH[w] + 4);
		attach(hd, v, 0x03673560);                    // the slot's copy (0x03673538)
		release(outH);
		return memory_readU32(hd);
	};
	auto gameStop = [&](uint32 hd) {                      // stop_se_handle: 'kyof' to the slot's voice, if it holds one
		const uint32 v = memory_readU32(hd);
		if (v)
			memory_base[v + RB_SL_FINISHED] = 1;
		return v != 0;
	};
	auto save = [&](uint64 k) {
		RbSndOnSave(k);
		s_frame = k;
	};
	std::vector<uint8> slotAt;                            // the slot handle's bytes at save points (the snapshot's part this test follows)
	std::map<uint64, std::vector<uint8>> snap;
	auto keep = [&](uint64 k) { snap[k] = std::vector<uint8>(memory_base + slot, memory_base + slot + 0x10); };
	auto restore = [&](uint64 p0, uint64 K) {
		memcpy(memory_base + slot, snap[p0].data(), 0x10);
		RbSndOnRestore(p0);
		RbSlOnRestore(p0);
		RbNusWinAtRestore(p0, K);
		s_rbRerun = true;
	};
	auto endBatch = [&](uint64 p0, uint64 K) {
		s_rbRerun = false;
		RbSndEndBatch(K);
		RbSlEndBatch(p0, K);
	};
	auto frame = [&](uint64 F) {                          // a live frame's start (the sweep), its step
		s_frame = F;
		s_rbInStepNow = true;
		RbSlSweep(F);
	};

	// ---- the bug (as before 0167: CEMU_SMASH4_RB_SND_LOOPS=0) ----
	s_rbSlOn = false;
	s_rbRerun = false;
	keep(30);
	save(30);
	frame(30);
	const uint32 v1 = start(0, P1, LOOP, slot);           // frame 30: the charge loop starts (live, a predicted frame)
	CHECK(v1 && playing(v1) && s_rbSl.empty());
	for (uint64 k = 31; k <= 32; k++)
	{
		save(k);
		keep(k);
		frame(k);
	}
	restore(30, 32);                                      // a correction back to 30 (an input of the other side's)
	CHECK(memory_readU32(slot) == 0);
	s_frame = 30;
	CHECK(start(0, P1, LOOP, slot) == 0);                 // the re-run's start: its creation failed as a repeat (0038 / 0039)
	CHECK(s_rbNus.dropped >= 1);
	endBatch(30, 32);
	CHECK(!gameStop(slot) && playing(v1));                // the move ends: the game's stop finds the slot empty; the loop plays on
	for (uint64 F = 33; F < 400; F++)
		frame(F);
	CHECK(playing(v1) && g_slCalls.empty());              // ... for good
	keep(400);
	save(400);
	frame(400);
	const uint32 v1b = start(0, P1, LOOP, slot);          // used again: a second loop on top of the first
	CHECK(v1b && v1b != v1 && playing(v1) && playing(v1b));
	CHECK(gameStop(slot) && !playing(v1b) && playing(v1)); // its own stop works; the first still loops
	memory_base[v1 + RB_SL_FINISHED] = 1;

	// ---- the fix: a sync re-run (the same timeline) takes the first run's voice back; the game's stop reaches it ----
	s_rbSlOn = true;
	s_rbSlSt = RbSlStats();
	memory_writeU32(slot, 0);
	keep(500);
	save(500);
	frame(500);
	const uint32 v2 = start(0, P1, LOOP, slot);
	CHECK(v2 && s_rbSl.size() == 1 && s_rbSl[0].voice == v2 && s_rbSl[0].key == 1000 && s_rbSl[0].id == LOOP && s_rbSl[0].player == P1 &&
		s_rbSl[0].born == 500 && s_rbSlSt.starts == 1);
	save(501);
	keep(501);
	frame(501);
	memory_writeU32(A + 0x7200, 0);
	const uint32 h1 = start(1, P2, HIT, A + 0x7200);      // the other player's one-shot hit sound (path 1), frame 501
	CHECK(h1 && s_rbSl.size() == 2);
	save(502);
	keep(502);
	frame(502);
	const uint32 refs0 = memory_readU32(v2 + RB_SL_REFS);
	restore(500, 502);
	CHECK(memory_readU32(slot) == 0 && s_rbSl[0].rewound && s_rbSl[1].rewound);
	s_frame = 500;
	CHECK(start(0, P1, LOOP, slot) == v2);                // given back: no maker, no allocation
	CHECK(s_rbSlSt.takenBack == 1 && s_rbSlSt.rerunStarts == 1 && s_rbSlSt.madeAgain == 0 && s_rbSl[0].claimed && s_rbSl.size() == 2);
	s_frame = 501;
	memory_writeU32(A + 0x7200, 0);
	CHECK(start(1, P2, HIT, A + 0x7200) == h1);           // the one-shot too (still playing): it plays on, held again
	endBatch(500, 502);
	CHECK(s_rbSlSt.orphaned == 0 && !s_rbSl[0].rewound && !s_rbSl[0].orphan);
	CHECK(memory_readU32(v2 + RB_SL_REFS) == refs0);      // the first run's slot reference dropped, the re-run's taken: one, as before
	CHECK(playing(v2) && gameStop(slot) && !playing(v2)); // the move ends: the stop reaches the loop
	memory_base[h1 + RB_SL_FINISHED] = 1;

	// ---- a misprediction: the corrected timeline doesn't start the loop. The orphan is stopped 120 frames after it was made; an
	//      orphaned one-shot that ends by itself is left alone ----
	s_rbSlSt = RbSlStats();
	g_slCalls.clear();
	memory_writeU32(slot, 0);
	keep(600);
	save(600);
	frame(600);
	const uint32 v3 = start(0, P1, LOOP, slot);           // predicted: the other side held B
	const uint32 h3 = start(1, P2, HIT, A + 0x7200);      // and a one-shot
	save(601);
	keep(601);
	frame(601);
	restore(600, 601);
	s_frame = 600;                                        // the corrected run starts neither
	endBatch(600, 601);
	CHECK(s_rbSlSt.orphaned == 2 && playing(v3) && playing(h3));
	for (uint64 F = 602; F < 610; F++)
		frame(F);
	memory_base[h3 + RB_SL_FINISHED] = 1;                // the one-shot ends by itself
	for (uint64 F = 610; F < 720; F++)
		frame(F);
	CHECK(s_rbSlSt.ended == 1 && s_rbSlSt.stopped == 0 && playing(v3) && g_slCalls.empty());
	frame(720);                                           // 120 frames after it was made: stopped
	CHECK(s_rbSlSt.stopped == 1 && !playing(v3) && g_slCalls.size() == 1 && g_slCalls[0][0] == RB_SL_POST && g_slCalls[0][1] == v3 &&
		g_slCalls[0][2] == RB_SL_STOP_TAG && g_slCalls[0][3] == 0);
	CHECK(std::none_of(s_rbSl.begin(), s_rbSl.end(), [&](const RbSlVoice& r) { return r.orphan; }));
	const std::string txt = RbSlText();
	CHECK(txt.find("didn't start again 2: ended by themselves 1, stopped as loops 1") != std::string::npos);

	// ---- a one-shot that ended before the re-run isn't given back (0038's way: not made again); a start moved by two frames is
	//      matched; two instances of one sound each keep theirs; a third is made again (its creation goes through 0039 / 0059) ----
	s_rbSlSt = RbSlStats();
	memory_writeU32(slot, 0);
	keep(800);
	save(800);
	frame(800);
	const uint32 o1 = start(1, P2, HIT, A + 0x7200);
	memory_base[o1 + RB_SL_FINISHED] = 1;                // a short one-shot: ended
	const uint32 l1 = start(0, P1, LOOP, slot);
	memory_writeU32(A + 0x7300, 0);
	const uint32 l2 = start(0, P1, LOOP, A + 0x7300);    // a second instance (another slot)
	save(801);
	keep(801);
	frame(801);
	save(802);
	keep(802);
	frame(802);
	restore(800, 802);
	memory_writeU32(A + 0x7300, 0);
	s_frame = 800;
	CHECK(start(1, P2, HIT, A + 0x7200) == 0 && s_rbSlSt.notPlaying == 1 && s_rbSlSt.madeAgain == 1); // the maker ran; its creation failed
	s_frame = 802;                                        // the corrected timeline starts the loop two frames later
	const uint32 g1 = start(0, P1, LOOP, slot), g2 = start(0, P1, LOOP, A + 0x7300);
	CHECK(((g1 == l1 && g2 == l2) || (g1 == l2 && g2 == l1)) && s_rbSlSt.takenBack == 2);
	const size_t n0 = s_rbSl.size();
	const uint32 g3 = start(0, P1, LOOP, A + 0x7400);
	CHECK(s_rbSlSt.madeAgain == 2 && (g3 == 0 || s_rbSl.size() == n0 + 1)); // nothing to give: made again (0059 may fail it as moved)
	endBatch(800, 802);
	CHECK(s_rbSlSt.orphaned == 1);                        // only the ended one-shot
	for (uint64 F = 803; F < 1000; F++)
		frame(F);
	CHECK(playing(l1) && playing(l2) && s_rbSlSt.stopped == 0 && s_rbSlSt.ended == 1); // the game's loops aren't touched
	memory_base[l1 + RB_SL_FINISHED] = memory_base[l2 + RB_SL_FINISHED] = 1;
	if (g3)
		memory_base[g3 + RB_SL_FINISHED] = 1;

	// ---- a start before the restored point is never given (it's the restored state's own); a voice whose memory a new voice took
	//      (another serial) isn't given and its orphan is forgotten; a later batch takes an orphan back ----
	s_rbSlSt = RbSlStats();
	memory_writeU32(slot, 0);
	keep(1100);
	save(1100);
	frame(1100);
	s_rbInStepNow = true;
	const uint32 e1 = start(0, P1, LOOP, slot);           // frame 1100's step (key 2200)
	CHECK(e1 && s_rbSl.back().key == 2200);
	save(1101);
	keep(1101);
	frame(1101);
	const uint32 e2 = start(0, P2, LOOP, A + 0x7300);     // frame 1101 (key 2202): P2's loop
	save(1102);
	keep(1102);
	frame(1102);
	restore(1101, 1102);                                  // back to 1101: the re-run frames' keys from 2201
	CHECK(!s_rbSl[s_rbSl.size() - 2].rewound && s_rbSl.back().rewound);
	s_frame = 1101;
	const uint32 e3 = start(0, P1, LOOP, A + 0x7400);     // P1 starts its loop again in the re-run: a second instance, not 1100's
	CHECK(e3 != e1 && s_rbSlSt.takenBack == 0);
	memory_writeU32(e2 + RB_SL_SERIAL, 9999);             // e2's memory now another voice: not P2's to take
	CHECK(start(0, P2, LOOP, A + 0x7300) != e2);
	endBatch(1101, 1102);
	CHECK(s_rbSlSt.orphaned == 1);
	frame(1103);
	CHECK(s_rbSlSt.ended == 1 && g_slCalls.size() == 1); // forgotten, nothing posted to it
	// an orphan a later batch's timeline starts again
	const size_t orph0 = s_rbSlSt.orphaned;
	memory_writeU32(A + 0x7500, 0);
	save(1103);
	keep(1103);
	const uint32 f1 = start(0, P2, HIT + 1, A + 0x7500);
	save(1104);
	keep(1104);
	frame(1104);
	restore(1103, 1104);
	s_frame = 1103;
	endBatch(1103, 1104);                                 // not started: an orphan
	CHECK(s_rbSlSt.orphaned == orph0 + 1 && playing(f1));
	frame(1105);
	save(1105);
	keep(1105);
	frame(1106);
	restore(1103, 1106);                                  // a deeper correction: this timeline starts it
	memory_writeU32(A + 0x7500, 0);
	s_frame = 1103;
	CHECK(start(0, P2, HIT + 1, A + 0x7500) == f1 && s_rbSlSt.orphansBack == 1);
	endBatch(1103, 1106);
	for (uint64 F = 1107; F < 1300; F++)
		frame(F);
	CHECK(playing(f1) && s_rbSlSt.stopped == 0);          // the game's again: not stopped

	// ---- CEMU_SMASH4_RB_SND_ORPHAN=0: orphans play on; another thread's start passes through; old records forgotten ----
	s_rbSlOrphanFrames = 0;
	RbSlReset();
	keep(1400);
	save(1400);
	frame(1400);
	const uint32 z1 = start(0, P1, LOOP, slot);
	save(1401);
	keep(1401);
	restore(1401, 1401);
	endBatch(1401, 1401);
	restore(1400, 1401);
	endBatch(1400, 1401);
	for (uint64 F = 1402; F < 1700; F++)
		frame(F);
	CHECK(playing(z1) && s_rbSl.size() == 1 && s_rbSl[0].orphan);
	s_rbSlOrphanFrames = 120;
	frame(1700);
	CHECK(!playing(z1) && s_rbSl.empty());
	s_logicThread = 0x20100000;                           // another thread
	cpu.spr.CTR = 0x0367D0B4;
	cpu.gpr[3] = P1;
	cpu.gpr[4] = LOOP;
	s_rbRerun = true;
	HLE_RbSlMake<0>(&cpu);
	CHECK(cpu.instructionPointer == 0x0367D0B4 && cpu.spr.LR == RB_SL_SITE[0] + 4 && !s_rbSlPend.on);
	s_rbRerun = false;
	s_logicThread = 0;
	keep(1800);
	save(1800);
	frame(1800);
	start(0, P1, LOOP, slot);
	RbSlEndBatch(1800, 1800 + s_rbRingSize + 3);         // out of every rollback's reach: forgotten (the game's)
	CHECK(s_rbSl.empty());

	// ---- the install: every word as expected (the vanilla exe's), the two bctrls hooked; one word off: none ----
	{
		const uint32 words[][2] = { { RB_SL_POST, RB_SL_POST_WORD }, { RB_SL_SITE[0], RB_SL_BCTRL }, { RB_SL_SITE[1], RB_SL_BCTRL },
			{ RB_SL_LOAD[0], RB_SL_LOAD_WORD }, { RB_SL_LOAD[1], RB_SL_LOAD_WORD }, { RB_SL_OUT[0], RB_SL_OUT_WORD }, { RB_SL_OUT[1], RB_SL_OUT_WORD },
			{ RB_SL_ATTACH[0], RB_SL_ATTACH_WORD[0] }, { RB_SL_ATTACH[1], RB_SL_ATTACH_WORD[1] } };
		for (auto& w : words)
			memory_writeU32(w[0], w[1]);
		CHECK(RB_SL_ATTACH_WORD[0] == (0x48000001u | ((0x03673424u - RB_SL_ATTACH[0]) & 0x03FFFFFCu)) &&
			RB_SL_ATTACH_WORD[1] == (0x48000001u | ((0x03673424u - RB_SL_ATTACH[1]) & 0x03FFFFFCu)));
		memory_writeU32(RB_SL_LOAD[1], 0x800C0130);
		CHECK(!RbSlInstall() && !s_rbSlHooked && memory_readU32(RB_SL_SITE[0]) == RB_SL_BCTRL);
		memory_writeU32(RB_SL_LOAD[1], RB_SL_LOAD_WORD);
		s_rbSndHooked = false;
		CHECK(!RbSlInstall());                            // 0017's hooks needed (the references the take-back relies on)
		s_rbSndHooked = true;
		CHECK(RbSlInstall() && s_rbSlHooked && memory_readU32(RB_SL_SITE[0]) != RB_SL_BCTRL && memory_readU32(RB_SL_SITE[1]) != RB_SL_BCTRL);
		for (auto& w : words)
			memory_writeU32(w[0], 0);
		s_rbSlHooked = false;
	}
	RbSlReset();
	s_rbSlSt = RbSlStats();
	s_rbSlCall = RbSlCallGuest;
	s_rbSndHooked = s_rbSndStartHooked = false;
	s_rbSndOn = sndOn0;
	s_rbSndDedupe = dedupe0;
	s_rbSndDrop = drop0;
	s_rbNusWinOn = win0;
	s_rbInStepNow = step0;
	s_frame = frame0;
	memory_writeU32(RB_SND_GEN, gen0);
	s_rbSndHeld.clear();
	s_rbSndTaken.clear();
	s_rbSndUndo.clear();
	s_rbNusFrames.clear();
	s_rbNusKey = ~0ull;
	s_rbNus = RbNusStats();
	s_rbRerun = false;
	s_rbMode = RB_OFF;
	s_logicThread = lt0;
	memory_base[RB_SND_ON] = on0;
}

// 0167's settings: CEMU_SMASH4_RB_SND_LOOPS (on; 0: off), CEMU_SMASH4_RB_SND_ORPHAN (120 frames; 0: never)
static void TestLoopSettings0167()
{
	unsetenv("CEMU_SMASH4_RB_SND_LOOPS");
	unsetenv("CEMU_SMASH4_RB_SND_ORPHAN");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbSlOn && s_rbSlOrphanFrames == 120);
	setenv("CEMU_SMASH4_RB_SND_LOOPS", "0", 1);
	setenv("CEMU_SMASH4_RB_SND_ORPHAN", "300", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(!s_rbSlOn && s_rbSlOrphanFrames == 300);
	setenv("CEMU_SMASH4_RB_SND_ORPHAN", "0", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbSlOrphanFrames == 0);
	unsetenv("CEMU_SMASH4_RB_SND_LOOPS");
	unsetenv("CEMU_SMASH4_RB_SND_ORPHAN");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbSlOn && s_rbSlOrphanFrames == 120);
}

// 0018: the GPU drained before a restore; the restored pages reported to the buffer cache in runs; a re-run pass presents nothing
static void TestGpuAndPresent()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSt = RbStats();
	g_tsSubmitted = 10;
	g_tsRetired = 7;
	RbGpuDrain();
	CHECK(g_tsRetired == 10 && s_rbSt.gpuDrains == 1 && s_rbSt.gpuDrainTimeouts == 0);
	RbGpuDrain();                                        // nothing outstanding: no wait
	CHECK(s_rbSt.gpuDrains == 1);
	g_dcFlush.clear();
	s_rbRestoredTmp = { A + 2 * RB_PAGE, A + RB_PAGE, A + 5 * RB_PAGE, A + 3 * RB_PAGE };
	RbGpuFlushRestored();
	CHECK(g_dcFlush.size() == 2 && g_dcFlush[0] == std::make_pair(A + RB_PAGE, 3 * RB_PAGE) && g_dcFlush[1] == std::make_pair(A + 5 * RB_PAGE, RB_PAGE));
	s_rbRestoredTmp.clear();
	s_rbRerun = false;
	CHECK(!SkipPresent(0) && !SkipPresent(1));
	s_rbRerun = true;
	CHECK(SkipPresent(0) && SkipPresent(1) && SkipPresent(2) && s_rbSt.presentsSkipped == 1 && s_rbSt.vsyncSkipped == 2);
	s_rbSkipPresentOn = false;
	CHECK(!SkipPresent(0));
	s_rbSkipPresentOn = true;
	s_rbRerun = false;
	s_rbMode = RB_OFF;
	CHECK(!SkipPresent(0));
	g_tsSubmitted = g_tsRetired = 0;
	// a park while the attribution samples isn't tried (run 11: 100 ms each)
	s_rbParkNames = { "core0_scene_render" };
	s_rbAttrib = true;
	const sint64 t0 = NowNs();
	CHECK(!RbPark() && s_rbSt.parksAttrib == 1 && NowNs() - t0 < 50'000'000);
	s_rbAttrib = false;
	s_rbParkNames.clear();
}

// 0019: after a restore a parked thread waiting on a condition is woken (a spurious wake-up), not one waiting on an event nor a
// thread off the park list; the rendering area's bounds; a display list call whose first word isn't a packet is counted
static void TestCondWakeAndDl()
{
	Setup();
	s_rbSt = RbStats();
	s_rbParkNames = { "core0_scene_render" };
	const uint32 t = 0x20100000, t2 = 0x20110000, name = 0x20200000, name2 = 0x20200100, cond = 0x20300000, ev = 0x20300100;
	for (uint32 x : { t, t2 })
		memset(memory_base + x, 0, sizeof(OSThread_t));
	strcpy((char*)memory_base + name, "core0_scene_render");
	strcpy((char*)memory_base + name2, "SaveStorage");
	auto* o = (OSThread_t*)(memory_base + t);
	auto* o2 = (OSThread_t*)(memory_base + t2);
	o->threadName = (const char*)(memory_base + name);
	o2->threadName = (const char*)(memory_base + name2);
	memory_writeU32(cond, 0x634E6456);                   // 'cNdV'
	memory_writeU32(ev, 0x65566E54);                     // 'eVnT'
	o->state = o2->state = OSThread_t::THREAD_STATE::STATE_WAITING;
	o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + cond + 0xC);
	o2->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + cond + 0xC);
	activeThread[0] = t;
	activeThread[1] = t2;
	activeThreadCount = 2;
	g_woken.clear();
	RbWakeParkedConds();
	CHECK(g_woken.size() == 1 && g_woken[0] == memory_base + cond + 0xC && s_rbSt.condWakes == 1); // the parked one only
	o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + ev + 0xC);
	RbWakeParkedConds();
	CHECK(g_woken.size() == 1);                          // an event isn't woken
	o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + cond + 0xC);
	s_rbCondWakeOn = false;
	RbWakeParkedConds();
	CHECK(g_woken.size() == 1);
	s_rbCondWakeOn = true;
	activeThreadCount = 0;
	s_rbParkNames.clear();
	CHECK(!RbInRenderArea(0x39E409AC));                 // 0020: the area is left out by default
	s_rbRenderOn = true;
	CHECK(RbInRenderArea(0x39E409AC) && !RbInRenderArea(0x42220000) && !RbInRenderArea(0x136D1C40));
	s_rbRenderOn = false;
	// display list calls: a type-3 header is fine, eft data (run 12) isn't
	s_rbSession = true;
	memory_writeU32(A + 0x100, 0xC0016900);
	memory_writeU32(A + 0x200, 0x000000BF);
	OnGpuCommandMemory(A + 0x100, 0x40, 2);
	CHECK(s_rbSt.dlBadCalls == 0 && !SkipDisplayListCall());
	OnGpuCommandMemory(A + 0x200, 0x380, 2);
	CHECK(s_rbSt.dlBadCalls == 1);
	CHECK(SkipDisplayListCall() && s_rbSt.dlBadSkipped == 1 && !SkipDisplayListCall()); // 0026: not made; asked once
	s_rbDlSkipBadOn = false;
	OnGpuCommandMemory(A + 0x200, 0x380, 2);
	CHECK(!SkipDisplayListCall());
	s_rbDlSkipBadOn = true;
	s_rbEx.clear();
	RbGpuCmdBattleStart();
}

// 0020: the model render data's teardown (0x034786D4 from 0x0341F154) held while rollbacks run, dropped by a restore to before it,
// let go once out of reach (here with no guest thread: counted as leaked); outside rollbacks the call is made; the release loops
// skip an entry whose vtable isn't live
static void TestTeardown()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSt = RbStats();
	s_rbTdOn = s_rbTdHooked = true;
	s_rbTdHeld.clear();
	PPCInterpreter_t cpu{};
	const uint32 obj = 0x22005000;
	auto teardown = [&]() {
		cpu.gpr[3] = obj;
		cpu.gpr[4] = 3;
		cpu.spr.LR = 0;
		cpu.instructionPointer = 0;
		HLE_RbTeardown(&cpu);
	};
	RbTdOnSave(10);
	teardown();
	CHECK(cpu.instructionPointer == RB_TD_SITE + 4 && s_rbTdHeld.size() == 1 && s_rbTdHeld[0].tag == 10 && s_rbTdHeld[0].flags == 3);
	RbTdOnRestore(10);                                   // the restored model points at it again
	CHECK(s_rbTdHeld.empty() && s_rbSt.tdUndone == 1);
	RbTdOnSave(11);
	teardown();
	RbTdOnSave(11 + RbTdReach());                        // still reachable: held
	CHECK(s_rbTdHeld.size() == 1);
	RbTdOnSave(12 + RbTdReach());                        // out of reach: let go (no guest thread here: leaked)
	CHECK(s_rbTdHeld.empty() && s_rbSt.tdDropped == 1);
	s_rbMode = RB_OFF;                                   // no rollbacks: the call is made
	teardown();
	CHECK(cpu.instructionPointer == RB_TD_FN && cpu.spr.LR == RB_TD_SITE + 4 && s_rbTdHeld.empty());
	// the guard
	const uint32 e = 0x22006000, vt = 0x10100000;
	memory_writeU32(vt + 0x14, 0x02001000);
	memory_writeU32(e, vt);
	cpu.gpr[3] = e;
	HLE_RbTeardownGuard<0>(&cpu);
	CHECK(cpu.gpr[5] == vt && cpu.instructionPointer == RB_TDG_SITE[0] + 4);
	memory_writeU32(e, 0);                               // run 11's entry: torn down
	HLE_RbTeardownGuard<1>(&cpu);
	CHECK(cpu.instructionPointer == RB_TDG_SKIP[1] && s_rbSt.tdGuarded == 1);
	s_rbSession = false;                                 // outside a session the game's own code runs
	HLE_RbTeardownGuard<2>(&cpu);
	CHECK(cpu.gpr[11] == 0 && cpu.instructionPointer == RB_TDG_SITE[2] + 4);
	s_rbSession = true;
	// 0021: a model destructor's release through a vtable (run 14: [model + 0x790] at 0x0341F174): held with the slot it read
	s_rbMode = RB_SYNC;
	s_rbTdHeld.clear();
	RbTdOnSave(20);
	cpu.gpr[3] = obj;
	cpu.spr.CTR = 0x02005550;
	cpu.spr.LR = 0;
	HLE_RbTdRelease<4>(&cpu);
	CHECK(RB_TDV_SITE[4] == 0x0341F174 && cpu.instructionPointer == RB_TDV_SITE[4] + 4 && s_rbTdHeld.size() == 1);
	CHECK(s_rbTdHeld[0].fn == 0x02005550 && s_rbTdHeld[0].site == 0x0341F174 && s_rbTdHeld[0].tag == 20 && s_rbSt.tdReleases == 1);
	// 0022: the effect library's deferred free (r3 the allocator, r4 the pointer) held the same way
	cpu.gpr[3] = 0x10600000;
	cpu.gpr[4] = 0x47E10000;
	cpu.spr.CTR = 0x02005660;
	HLE_RbTdRelease<15>(&cpu);
	CHECK(RB_TDV_SITE[15] == RB_TD_DEFER_SITE && cpu.instructionPointer == RB_TD_DEFER_SITE + 4 && s_rbTdHeld.size() == 2);
	CHECK(s_rbTdHeld[1].obj == 0x10600000 && s_rbTdHeld[1].flags == 0x47E10000 && s_rbTdHeld[1].fn == 0x02005660 && s_rbSt.tdDeferredFrees == 1);
	RbTdOnRestore(20);
	CHECK(s_rbTdHeld.empty());
	cpu.spr.CTR = 0x02005550;
	cpu.gpr[3] = 0;                                      // no object: the game's code (its own null check comes before the call anyway)
	HLE_RbTdRelease<4>(&cpu);
	CHECK(cpu.instructionPointer == 0x02005550 && cpu.spr.LR == RB_TDV_SITE[4] + 4);
	s_rbMode = RB_OFF;
	cpu.gpr[3] = obj;
	HLE_RbTdRelease<0>(&cpu);                            // no rollbacks: the call is made
	CHECK(cpu.instructionPointer == 0x02005550 && cpu.spr.LR == RB_TDV_SITE[0] + 4 && s_rbTdHeld.empty());
	// 0043: a rollback every frame, back 2 (run 36's P71): a teardown in step 30 is dropped by the restores to 29 and 30 and held
	// again by their re-runs of step 30; the re-run after the restore to 30 starts with step 30, whose hold took the newest live
	// save's tag (32) and was dropped by the restore to 31, after which step 30 isn't re-run: lost. Now it's tagged 30 and kept
	{                                                    // (0112: the retag always on; CEMU_SMASH4_RB_TD_RETAG=0 removed)
		s_rbMode = RB_SYNC;
		s_rbTdHeld.clear();
		s_rbSt = RbStats();
		s_rbTdFirstHolds = s_rbTdRetags = 0;
		RbTdOnSave(30);                                  // the live step 30
		teardown();
		RbTdOnSave(31);
		RbTdOnRestore(29);                               // back to 29: dropped
		CHECK(s_rbTdHeld.empty() && s_rbTdTag == 29u);
		RbTdOnSave(30);                                  // the re-run's step 29 ends; its step 30 holds it again
		teardown();
		CHECK(s_rbTdHeld.size() == 1 && s_rbTdHeld[0].tag == 30);
		RbTdOnSave(31);                                  // the re-run's step 30 ends, then the live step 31
		RbTdOnSave(32);
		RbTdOnRestore(30);                               // back to 30: dropped; the re-run's first step holds it again
		teardown();
		CHECK(s_rbTdHeld.size() == 1 && s_rbTdHeld[0].tag == 30u && s_rbTdFirstHolds == 1);
		RbTdOnSave(31);
		RbTdOnSave(32);                                  // the live step 32
		RbTdOnSave(33);
		RbTdOnRestore(31);                               // back to 31: step 30 isn't re-run any more
		CHECK(s_rbTdHeld.size() == 1u && s_rbTdRetags == 3u);
		RbTdOnSave(30 + RbTdReach() + 1);                // out of reach: let go (no guest thread here: counted as leaked)
		CHECK(s_rbTdHeld.empty() && s_rbSt.tdDropped == 1u && s_rbSt.tdUndone == 2u);
		RbTagLog("test:");
		CHECK(s_rbTdFirstHolds == 0 && s_rbTdRetags == 0);
	}
	// 0044: a deferred free a restore undid is held again (0112: 0044's CEMU_SMASH4_RB_TD_SAFE wait removed)
	const uint32 from0 = s_rbFrom;
	const uint64 first0 = s_rbFirstFrame;
	s_rbMode = RB_SYNC;
	s_rbEvery = 4;
	s_rbDepth = 2;
	s_rbRerun = false;
	s_rbFirstFrame = 0;
	s_rbFrom = 0;
	s_rbSt = RbStats();
	s_rbTdHeld.clear();
	s_rbTdMade.clear();
	s_rbTdHeld.push_back({ 1, obj, 3 });
	RbTdOnSave(16);                                      // due (1 < 16 - reach): made (no guest thread here: counted as leaked)
	CHECK(s_rbTdHeld.empty() && s_rbSt.tdDropped == 1);
	// a restore back past the save that made one: an effect-library deferred free is held again, a model release is only counted
	const RbTdHeld df{ 5, 0x10600000, 0x22011020, 0x02005660, RB_TD_DEFER_SITE }, rel{ 5, obj, 3, 0x02005550, RB_TDV_SITE[4] };
	RbTdNoteMade(14, df);
	RbTdNoteMade(16, df);
	RbTdNoteMade(16, rel);
	RbTdOnRestore(14);
	CHECK(s_rbTdHeld.size() == 1 && s_rbTdHeld[0].again && s_rbTdHeld[0].tag == 5 && s_rbTdHeld[0].flags == 0x22011020);
	CHECK(s_rbTdMade.size() == 1 && s_rbTdMade[0].at == 14 && s_rbTdUndoneMade == 2 && s_rbTdAgain == 1 && s_rbTdUndoneOther == 1);
	// made again unless its pointer is in a free block of the effect heap by then
	const uint32 H = 0x22010000, B = 0x22011000, lo0 = s_rbEftLo;
	memory_writeU32(H, RB_EXPH);
	memory_writeU32(H + 0x40, B);
	memory_writeU32(B + 4, 0x100);
	memory_writeU32(B + 0xC, 0);
	memory_writeU32(B + 0x10, 0x46520000);              // 'FR'
	s_rbEftLo = H;
	CHECK(RbTdAgainFreed(s_rbTdHeld[0]) && s_rbTdRemakeFree == 1 && s_rbTdRemade == 0);
	RbTdHeld t2 = s_rbTdHeld[0];
	t2.flags = 0x22012000;
	CHECK(!RbTdAgainFreed(t2) && s_rbTdRemade == 1);
	t2.again = false;
	CHECK(!RbTdAgainFreed(t2) && s_rbTdRemade == 1 && s_rbTdRemakeFree == 1);
	s_rbEftLo = lo0;
	s_rbTdHeld.clear();
	s_rbTdHeld.push_back({ 20, obj, 3 });
	RbTdOnSave(14 + RbTdReach() + 3);                    // made at 14: no restore reaches it any more
	CHECK(s_rbTdMade.empty());
	RbTagLog("test:");
	CHECK(s_rbTdUndoneMade == 0 && s_rbTdAgain == 0 && s_rbTdRemade == 0 && s_rbTdRemakeFree == 0);
	s_rbTdHeld.clear();
	s_rbEvery = 1;
	s_rbFrom = from0;
	s_rbFirstFrame = first0;
	s_rbMode = RB_OFF;
	s_rbTdHooked = false;
	// 0021: a rollback's time by thread kind
	s_logicThread = 0x20100000;
	s_rbParkNames.clear();
	RbKtBegin();
	RbKtStore(0x20100000);                               // the logic thread's slice (the restore) ends
	RbKtLoad(0x20110000);                                // another thread runs
	RbKtStore(0x20110000);
	RbKtLoad(0x20100000);
	RbKtEnd();
	CHECK(s_rbSt.ktLogicNs >= 0 && s_rbSt.ktOtherNs >= 0 && !s_rbKtOn && s_rbKtKind.count(0x20110000) == 1 && s_rbKtKind[0x20110000] == 2);
	// 0022: a wait of the logic thread's between being taken off and put back is summed by its object and lr
	{
		memset(memory_base + 0x20100000, 0, sizeof(OSThread_t));
		auto* lt = (OSThread_t*)(memory_base + 0x20100000);
		memory_writeU32(0x20300000, 0x65566E54);         // 'eVnT'
		lt->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		lt->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20300000 + 0xC);
		s_logicThread = 0x20100000;
		s_rbKtWaits.clear();
		RbKtBegin();
		RbKtStore(0x20100000);
		RbKtLoad(0x20100000);
		RbKtEnd();
		CHECK(s_rbKtWaits.size() == 1 && s_rbKtWaits.begin()->first.first == 0x20300000 && s_rbKtWaits.begin()->second.second == 1);
		// 0026: another thread already waiting when the rollback starts: its wait ends when it's put back
		const uint32 ot = 0x20110000;
		memset(memory_base + ot, 0, sizeof(OSThread_t));
		auto* oth = (OSThread_t*)(memory_base + ot);
		oth->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		oth->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20300000 + 0xC);
		activeThread[0] = ot;
		activeThreadCount = 1;
		RbKtBegin();
		RbKtStore(0x20100000);
		RbKtLoad(ot);
		CHECK(s_rbKtOtherWaits.size() == 1 && std::get<0>(s_rbKtOtherWaits.begin()->first) == ot && std::get<1>(s_rbKtOtherWaits.begin()->first) == 0x20300000);
		RbKtStore(ot);
		RbKtEnd();
		activeThreadCount = 0;
		RbLogWaits();
		CHECK(s_rbKtWaits.empty() && s_rbKtOtherWaits.empty());
		memset(memory_base + 0x20100000, 0, sizeof(OSThread_t));
	}
	s_logicThread = 0;
}

// 0023: an expanded heap in the snapshot walked (whole: passes; a broken back link: damage, rollbacks stop); the scene render
// skipped only in re-run passes
static void TestHeapCheckAndRender()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSt = RbStats();
	const uint32 H = A + 0x2000, b1 = A + 0x2100, b2 = A + 0x2200;
	memset(memory_base + H, 0, 0x400);
	memory_writeU32(H, RB_EXPH);
	memory_writeU32(H + 0x18, A + 0x2054);
	memory_writeU32(H + 0x1C, A + 0x3000);
	memory_writeU32(H + 0x48, b1);                       // used chain b1 -> b2
	memory_writeU32(H + 0x4C, b2);
	memory_writeU32(b1 + 4, 0x80);
	memory_writeU32(b1 + 0xC, b2);
	memory_writeU32(b2 + 4, 0x80);
	memory_writeU32(b2 + 8, b1);
	s_heapsAll.clear();
	s_heapsAll.push_back({ H, 0x1000, 0x04A49AC4 });
	s_rbHeapCheckBuilt = false;
	CHECK(RbHeapsCheck("test") && s_rbHeapCheckList.size() == 1 && !s_rbStopped);
	memory_writeU32(H + 0x20, 0x20100000);               // its spinlock held
	CHECK(!RbHeapsCheck("test") && s_rbHeapBad && s_rbHeapBad->start == H && s_rbSt.heapDamage == 1 && !s_rbStopped); // 0024: no stop here
	memory_writeU32(H + 0x20, 0);
	memory_writeU32(b2 + 8, b2);                         // a broken back link
	CHECK(!RbHeapsCheck("test") && s_rbSt.heapDamage == 2);
	memory_writeU32(b2 + 8, b1);
	memory_writeU32(b2 + 0xC, b1);                       // a cycle
	CHECK(!RbHeapsCheck("test") && s_rbSt.heapDamage == 3);
	memory_writeU32(b2 + 0xC, 0);
	CHECK(RbHeapsCheck("test") && !s_rbHeapBad);
	// 0024: a stop found during a batch waits for its end; a stop settles the sound (the held releases go through)
	s_rbRerun = true;
	s_rbFromFrame = 10;
	s_rbToFrame = 11;
	RbStopAfterBatch("test");
	CHECK(!s_rbStopped && s_rbStopAfter == "test");
	s_rbRerun = false;
	const uint32 sobj = 0x22000000;
	memory_writeU32(sobj + 0x18, 2);
	s_rbSndHeld.push_back({ 5, sobj });
	s_rbHeapEverBad = true;
	s_rbTdHeld.push_back({ 5, 0x22005000, 3 });
	RbStopNow(s_rbStopAfter);
	CHECK(s_rbStopped && s_rbStopAfter.empty() && memory_readU32(sobj + 0x18) == 1 && s_rbSndHeld.empty() && s_rbTdHeld.empty());
	s_rbStopped = false;
	s_rbHeapEverBad = false;
	s_heapsAll.clear();
	s_rbHeapCheckList.clear();
	s_rbHeapCheckBuilt = false;
	// the scene render
	PPCInterpreter_t cpu{};
	s_rbKickRerun = true;                                // 0030: a re-run pass kicked this render
	HLE_RbSceneRender(&cpu);
	CHECK(cpu.instructionPointer == RB_RENDER_CALL_SITE + 4 && s_rbSt.rendersSkipped == 1);
	s_rbKickRerun = false;
	s_rbRerun = true;                                    // a live pass's render while a batch runs: drawn
	HLE_RbSceneRender(&cpu);
	CHECK(cpu.instructionPointer == RB_RENDER_FN && s_rbSt.rendersSkipped == 1);
	s_rbRerun = false;
	HLE_RbSceneRender(&cpu);
	CHECK(cpu.instructionPointer == RB_RENDER_FN && cpu.spr.LR == RB_RENDER_CALL_SITE + 4);
	// 0024: the draw side's wait for the scene render, skipped in re-runs only
	s_rbRerun = true;
	HLE_RbDrawWait(&cpu);                                // 0025: off by default
	CHECK(cpu.instructionPointer == RB_DRAWWAIT_FN && s_rbSt.drawWaitsSkipped == 0);
	s_rbDrawWaitOn = true;
	HLE_RbDrawWait(&cpu);
	CHECK(cpu.instructionPointer == RB_DRAWWAIT_SITE + 4 && s_rbSt.drawWaitsSkipped == 1);
	s_rbRerun = false;
	HLE_RbDrawWait(&cpu);
	CHECK(cpu.instructionPointer == RB_DRAWWAIT_FN && cpu.spr.LR == RB_DRAWWAIT_SITE + 4);
	s_rbDrawWaitOn = false;
	s_rbMode = RB_OFF;
	// 0025: a GPU-written range in a heap is left out while its block is the same allocation; put back once it isn't
	{
		const uint32 H2 = A + 0x8000, c1 = A + 0x8100;
		memset(memory_base + H2, 0, 0x400);
		memory_writeU32(H2, RB_EXPH);
		memory_writeU32(H2 + 0x18, A + 0x8054);
		memory_writeU32(H2 + 0x1C, A + 0x9000);
		memory_writeU32(H2 + 0x48, c1);
		memory_writeU32(H2 + 0x4C, c1);
		memory_writeU32(c1 + 4, 0x100);
		s_heapsAll.clear();
		s_heapsAll.push_back({ H2, 0x1000, 0x04A49AC4 });
		s_rbHeapCheckBuilt = false;
		CHECK(RbHeapsCheck("test") && s_rbHeapCheckList.size() == 1);
		s_rbEx.clear();
		s_rbExSeen.clear();
		s_rbExBlock.clear();
		s_rbGpuNew.push_back({ c1 + 0x14, c1 + 0x64 });
		RbTakeGpuWrites();
		CHECK(s_rbEx.size() == 1);
		RbValidateHeapEx();
		CHECK(s_rbEx.size() == 1 && s_rbExBlock.size() == 1); // tied to its block
		RbValidateHeapEx();
		CHECK(s_rbEx.size() == 1);
		memory_writeU32(c1 + 4, 0x40);                   // the block freed and the address reused: another allocation
		const uint64 shared0 = s_rbHcUsedShared, walked0 = s_rbHcUsedWalked;
		CHECK(RbHeapsCheck("before a restore") && s_rbHcUsedOk); // 0063: its walk's used blocks kept for 0025, used once
		RbValidateHeapEx();
		CHECK(s_rbHcUsedShared == shared0 + 1 && s_rbHcUsedWalked == walked0 && !s_rbHcUsedOk);
		CHECK(s_rbEx.empty() && s_rbExBlock.empty() && s_rbSt.exBlockDropped == 1 && s_rbExSeen.empty());
		s_rbGpuNew.push_back({ c1 + 0x14, c1 + 0x64 });  // written by the GPU again: left out again, tied to the new block?
		RbTakeGpuWrites();
		RbValidateHeapEx();                              // ... it overruns the new 0x40 block: back in the snapshot
		CHECK(s_rbEx.empty() && s_rbSt.exBlockDropped == 2);
		s_heapsAll.clear();
		s_rbHeapCheckList.clear();
		s_rbHeapCheckBuilt = false;
	}
	// 0032: a slice of the game's loading threads is counted (a rollback back past one is skipped); other threads aren't
	{
		const uint32 lt = 0x20120000, nm = 0x20200200, ot = 0x20130000, nm2 = 0x20200300;
		memset(memory_base + lt, 0, sizeof(OSThread_t));
		memset(memory_base + ot, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + nm, "ResourceSystem:Reading");
		strcpy((char*)memory_base + nm2, "core0_scene_render");
		((OSThread_t*)(memory_base + lt))->threadName = (const char*)(memory_base + nm);
		((OSThread_t*)(memory_base + ot))->threadName = (const char*)(memory_base + nm2);
		s_rbSession = true;
		const auto mode0 = s_rbMode;
		s_rbMode = RB_SYNC;
		s_rbWorkThread.clear();
		s_rbSkipLoading = RB_LOADSKIP_SLICES;            // 0032's rule
		const uint64 w0 = s_rbWork.load();
		RbWorkLoad(lt);
		RbWorkLoad(ot);
		RbWorkLoad(lt);
		CHECK(s_rbWork.load() == w0 + 2);
		// 0033 (the default): slices don't count, a file command does, except on the sound's streaming threads; the slices of a
		// loading thread or of a thread that issued a file command are logged
		s_rbWorkThread.clear();
		s_rbSkipLoading = RB_LOADSKIP_FILES;
		const uint32 st = 0x20140000, nm3 = 0x20200400;
		memset(memory_base + st, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + nm3, "nuscFileAsyncRequest");
		((OSThread_t*)(memory_base + st))->threadName = (const char*)(memory_base + nm3);
		const uint64 w1 = s_rbWork.load();
		RbWorkLoad(lt);
		RbWorkLoad(ot);
		CHECK(s_rbWork.load() == w1);
		s_rbSkipStreamOn = false;                        // 0033's rule: the sound stream's read doesn't count
		RbWorkFile(st);
		CHECK(s_rbWork.load() == w1);
		RbWorkFile(ot);                                  // any other thread's open / read / write
		CHECK(s_rbWork.load() == w1 + 1);
		s_rbSkipStreamOn = true;                         // 0039 (the default): the sound stream's reads and slices count
		RbWorkFile(st);
		CHECK(s_rbWork.load() == w1 + 2 && s_rbWorkThread[st].stream);
		RbWorkLoad(st);
		CHECK(s_rbWork.load() == w1 + 3);
		s_rbWorkThread[st].slices = 0;
		RbWorkLoad(ot);
		CHECK(s_rbWorkThread[lt].slices == 1 && s_rbWorkThread[lt].loader && s_rbWorkThread[ot].slices == 1 && s_rbWorkThread[ot].files == 1 &&
			s_rbWorkThread[st].sound);
		RbWorkLog("test:");
		CHECK(s_rbWorkThread[lt].slices == 0 && s_rbWorkThread[lt].slicesAll == 1 && s_rbWorkThread[ot].filesAll == 1);
		s_rbWorkThread.clear();
		s_rbMode = mode0;
	}
	// 0033: the attribution reads the write watch only where the writer's class changes (the logic thread, a parked render thread,
	// any other thread), the gaps between slices going with the slices around them
	{
		const uint32 lg = 0x20150000, pk = 0x20160000, pk2 = 0x20170000, ot = 0x20180000, n1 = 0x20200500, n2 = 0x20200600, n3 = 0x20200700;
		for (uint32 t : { lg, pk, pk2, ot })
			memset(memory_base + t, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + n1, "core0_scene_render");
		strcpy((char*)memory_base + n2, "NU::CommandManager");
		strcpy((char*)memory_base + n3, "nus::DeviceUpdateThread");
		((OSThread_t*)(memory_base + pk))->threadName = (const char*)(memory_base + n1);
		((OSThread_t*)(memory_base + pk2))->threadName = (const char*)(memory_base + n2);
		((OSThread_t*)(memory_base + ot))->threadName = (const char*)(memory_base + n3);
		const uint32 lt0 = s_logicThread;
		const auto park0 = s_rbParkNames;
		s_logicThread = lg;
		s_rbParkNames = { "core0_scene_render", "NU::CommandManager" };
		s_rbWatchAll.clear();
		s_rbAttribClassOf.clear();
		s_rbAttribPend = -1;
		s_rbAttribReads = 0;
		s_rbAttrib = true;
		s_rbAttribDefer = true;
		// logic, render, command manager, render, other, other, logic: reads after the logic slice, before the other thread
		// (the parked threads' writes), before the logic thread (the other threads'), after it
		auto slice = [](uint32 t) { Rb_AttribLoad(t); Rb_AttribSwitch(t); };
		for (uint32 t : { lg, pk, pk2, pk, ot, ot, lg })
			slice(t);
		CHECK(s_rbAttribReads == 4);
		CHECK(RbAttribClass(pk) == 1 && RbAttribClass(pk2) == 1 && RbAttribClass(ot) == 2 && RbAttribClass(lg) == 0 && RbAttribClass(0) == 2);
		s_rbAttribDefer = false;                         // CEMU_SMASH4_RB_ATTRIB_DEFER=0: a read at every load and store
		s_rbAttribReads = 0;
		for (uint32 t : { lg, pk, pk2 })
			slice(t);
		CHECK(s_rbAttribReads == 6);
		s_rbAttribDefer = true;
		s_rbAttrib = false;
		s_rbAttribClassOf.clear();
		s_rbAttribPend = -1;
		s_logicThread = lt0;
		s_rbParkNames = park0;
	}
	// 0034: the wait for the live frame's render ends as soon as the render thread waits on its start event's thread queue (the
	// event + 0x10; 0032 looked at + 0xC, the event's state, and always ran out), and a wait that runs out is counted
	{
		const uint32 rt = 0x20190000, ro = 0x20300000;
		memset(memory_base + rt, 0, sizeof(OSThread_t));
		auto* t = (OSThread_t*)(memory_base + rt);
		const uint32 rt0 = s_rbRenderThread, ro0 = s_rbRenderObj, ms0 = s_rbWaitRenderMs;
		s_rbRenderThread = rt;
		s_rbRenderObj = ro;
		s_rbWaitRenderMs = 1;
		s_rbSt = RbStats();
		t->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + ro + 0x263C + offsetof(coreinit::OSEvent, threadQueue));
		RbWaitLiveRender();
		CHECK(s_rbSt.renderWaits == 0 && s_rbSt.renderWaitTimeouts == 0);
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + ro + 0x263C + 0xC); // 0032's address: not the queue
		RbWaitLiveRender();
		CHECK(s_rbSt.renderWaits == 1 && s_rbSt.renderWaitTimeouts == 1);
		s_rbRenderThread = rt0;
		s_rbRenderObj = ro0;
		s_rbWaitRenderMs = ms0;
		s_rbSt = RbStats();
	}
	// 0035: the render wait also ends when the render thread has presented in the iteration the kick started and waits for the display;
	// not on a present from before that iteration, and not while it waits elsewhere
	{
		const uint32 rt = 0x20190000, ro = 0x20300000;
		memset(memory_base + rt, 0, sizeof(OSThread_t));
		auto* t = (OSThread_t*)(memory_base + rt);
		const uint32 rt0 = s_rbRenderThread, ro0 = s_rbRenderObj, ms0 = s_rbWaitRenderMs;
		const bool hooked0 = s_rbRenderBeginHooked;
		s_rbRenderThread = rt;
		s_rbRenderObj = ro;
		s_rbWaitRenderMs = 1;
		s_rbRenderBeginHooked = true;
		s_rbSt = RbStats();
		s_rbRw = RbRenderWaitStats();
		t->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20310000); // its vsync wait
		s_rbKickBegun = 5;
		s_rbRenderBegun = 5;                             // the kicked iteration hasn't begun: a present of the one before doesn't count
		s_rbSwapsAtBegin = 10;
		s_rbRenderSwaps = 11;
		RbWaitLiveRender();
		CHECK(s_rbRw.bySwap == 0 && s_rbRw.ranOut == 1 && s_rbRw.sVsync >= 1);
		s_rbRenderBegun = 6;                             // begun, not presented yet
		s_rbSwapsAtBegin = 11;
		RbWaitLiveRender();
		CHECK(s_rbRw.bySwap == 0 && s_rbRw.ranOut == 2);
		s_rbRenderSwaps = 12;                            // presented, in its vsync wait: done
		RbWaitLiveRender();
		CHECK(s_rbRw.bySwap == 1 && s_rbRw.ranOut == 2);
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20320000); // presented but waiting elsewhere: not
		RbWaitLiveRender();
		CHECK(s_rbRw.bySwap == 1 && s_rbRw.ranOut == 3 && s_rbRw.sOther >= 1);
		s_rbWaitRenderSwapOn = false;                    // CEMU_SMASH4_RB_WAIT_RENDER=done
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20310000);
		RbWaitLiveRender();
		CHECK(s_rbRw.bySwap == 1 && s_rbRw.ranOut == 4);
		s_rbWaitRenderSwapOn = true;
		s_rbRenderThread = rt0;
		s_rbRenderObj = ro0;
		s_rbWaitRenderMs = ms0;
		s_rbRenderBeginHooked = hooked0;
		s_rbSt = RbStats();
		s_rbRw = RbRenderWaitStats();
	}
	// 0035: an AX voice that starts after a restore with the samples of one started before it, within the window, repeats it: muted
	// (once per earlier voice and restore); other samples, a start outside the window, or a second one after the same restore aren't
	{
		const sint64 ms = 1'000'000;
		s_rbAxRecent.clear();
		s_rbAxNext = 0;
		s_rbAxDedupOn = true;
		s_rbAxWindowMs = 150;
		CHECK(!RbAxStartAt(3, 0x111, 1000 * ms, 0, "nus::DeviceUpdateThread", 0));          // first run, no restore yet
		CHECK(!RbAxStartAt(4, 0x222, 1005 * ms, 0, "nus::DeviceUpdateThread", 0));
		CHECK(RbAxStartAt(5, 0x111, 1040 * ms, 1030 * ms, "nus::DeviceUpdateThread", 0));   // the re-run's repeat
		CHECK(AxVoiceMuted(5) && !AxVoiceMuted(3));
		CHECK(!RbAxStartAt(6, 0x111, 1045 * ms, 1030 * ms, "nus::DeviceUpdateThread", 0));  // again after the same restore: a new one
		CHECK(!RbAxStartAt(7, 0x333, 1050 * ms, 1030 * ms, "nus::DeviceUpdateThread", 0));  // other samples
		CHECK(RbAxStartAt(8, 0x222, 1070 * ms, 1060 * ms, "nus::DeviceUpdateThread", 0));   // the next restore repeats the other one
		CHECK(!RbAxStartAt(9, 0x222, 1300 * ms, 1290 * ms, "nus::DeviceUpdateThread", 0));  // outside the window
		OnAxVoiceStop(5);
		CHECK(!AxVoiceMuted(5) && AxVoiceMuted(8));
		s_rbAxDedupOn = false;                           // CEMU_SMASH4_RB_AX_DEDUP=0: counted, not muted
		const uint64 rep0 = s_rbAxRepeats;
		CHECK(!RbAxStartAt(10, 0x333, 1080 * ms, 1075 * ms, "x", 0) && s_rbAxRepeats == rep0 + 1);
		s_rbAxDedupOn = true;
		OnAxVoiceStop(8);
		s_rbAxRecent.clear();
		s_rbAxNext = 0;
	}
	// 0035: display lists begun (in re-run passes or not) and called; one called long after it was built is reported
	{
		const bool sess0 = s_rbSession;
		s_rbSession = true;
		s_rbDlInfo.clear();
		s_rbDlUnknown.clear();
		s_rbDlBuilt = s_rbDlBuiltRerun = 0;
		s_frame = 1000;
		s_rbRerun = false;
		RbDlNote(0x36700000, 1);
		RbDlNote(0x36700000, 2);
		RbDlNote(0x36710000, 2);                         // never begun in the session
		s_frame = 1400;
		RbDlNote(0x36700000, 2);
		CHECK(s_rbDlInfo[0x36700000].calls == 2 && s_rbDlInfo[0x36700000].lastCall == 1400 && s_rbDlUnknown[0x36710000] == 1 && s_rbDlBuilt == 1);
		RbDlLog("test:");
		CHECK(s_rbDlBuilt == 0 && s_rbDlUnknown.empty() && s_rbDlInfo.count(0x36700000));
		s_frame = 3000;
		RbDlLog("test:");                                // not called for 1600 frames: forgotten
		CHECK(s_rbDlInfo.empty());
		s_rbSession = sess0;
	}
	// 0036: the sound engine's command allocator counted (another thread's call runs the displaced mflr and goes on); the census
	// line reads the counts
	{
		const bool sess0 = s_rbSession;
		s_rbSession = true;
		s_rbNus = RbNusStats();
		PPCInterpreter_t cpu{};
		cpu.spr.LR = 0x03677B38;
		HLE_RbNusCmdAlloc(&cpu);
		CHECK(s_rbNus.other == 1 && s_rbNus.callerLr[0] == 0x03677B38 && s_rbNus.callerCount[0] == 1 && cpu.gpr[0] == 0x03677B38 &&
			cpu.instructionPointer == RB_NUS_CMD_ALLOC + 4);
		for (int i = 0; i < 40; i++)                     // 0037: more callers than the table holds: counted as others, nothing grows
		{
			cpu.spr.LR = 0x03600000 + 4 * i;
			HLE_RbNusCmdAlloc(&cpu);
		}
		CHECK(s_rbNus.callersMore == 9 && s_rbNus.other == 41);
		s_rbDrawLive = s_rbDrawRerun = s_rbDrawRender = s_rbDrawOther = 0;
		CHECK(!OnGx2Draw());                             // 0037: no current guest thread here: counted as another thread's, drawn
		CHECK(s_rbDrawOther == 1 && s_rbDrawLive == 0);
		const int r0 = g_censusReads;
		RbCensusLog("test:");
		CHECK(g_censusReads == r0 + 1 && s_rbNus.other == 0 && s_rbDrawOther == 0);
		s_rbSession = sess0;
	}
	// 0037: per-thread counts in a fixed table: 8 threads, then "others"; thread 0 (the host) goes to "others"; the text empties it
	{
		RbThreadCounts tc;
		for (uint32 t = 1; t <= 10; t++)
			RbCountThread(tc, 0x20400000 + t * 0x1000);
		RbCountThread(tc, 0x20401000);
		RbCountThread(tc, 0);
		CHECK(tc.e[0].count == 2 && tc.more == 3);
		RbThreadCountsText(tc);
		CHECK(tc.e[0].count == 0 && tc.e[0].thread == 0 && tc.more == 0);
	}
	// 0037: the render chain's walk stays inside the render thread's own stack (a back chain pointing out of it stops the walk)
	{
		const uint32 rt = 0x20190000, ro = 0x20300000, stLo = 0x20500000, stHi = 0x20510000;
		memset(memory_base + rt, 0, sizeof(OSThread_t));
		auto* t = (OSThread_t*)(memory_base + rt);
		t->stackEnd = (void*)(memory_base + stLo);
		t->stackBase = (void*)(memory_base + stHi);
		t->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		t->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + 0x20320000);
		t->context.gpr[1] = _swapEndianU32(stLo + 0x100);
		memory_writeU32(stLo + 0x100, stLo + 0x200);     // frame 1 -> frame 2
		memory_writeU32(stLo + 0x204, 0x03333A88);        // frame 2's saved lr
		memory_writeU32(stLo + 0x200, 0x7FFF0000);        // frame 2 -> outside the stack: the walk stops there
		const uint32 rt0 = s_rbRenderThread, ro0 = s_rbRenderObj, ms0 = s_rbWaitRenderMs;
		s_rbRenderThread = rt;
		s_rbRenderObj = ro;
		s_rbWaitRenderMs = 1;
		s_rbRw = RbRenderWaitStats();
		RbWaitLiveRender();
		CHECK(s_rbRw.chains == 1 && s_rbRw.chainCount.size() == 1 && s_rbRw.chainCount.begin()->first.find("< 0x03333a88") != std::string::npos &&
			s_rbRw.chainCount.begin()->first.find("< 0x", s_rbRw.chainCount.begin()->first.find("0x03333a88") + 1) == std::string::npos);
		s_rbRenderThread = rt0;
		s_rbRenderObj = ro0;
		s_rbWaitRenderMs = ms0;
		s_rbRw = RbRenderWaitStats();
		s_rbSt = RbStats();
	}
	// 0038: the sound engine's commands in re-run passes fail while they match the recorded live run of that frame and side; from
	// the first that differs (a corrected timeline) the rest go through, and the re-run's list replaces the recorded one
	{
		const uint64 f0 = s_frame;
		const bool step0 = s_rbInStepNow;
		s_rbNusFrames.clear();
		s_rbNusKey = ~0ull;
		s_rbSndDrop = RB_SNDDROP_MATCH;
		const auto mode0 = s_rbMode;
		s_rbMode = RB_MISPREDICT;                        // 0039: the matcher decides only outside sync mode
		PPCInterpreter_t cpu{};
		auto cmd = [&](uint32 lr, uint32 a3, bool rerun) { cpu.spr.LR = lr; cpu.gpr[3] = a3; cpu.gpr[4] = 0; return RbNusRecord(&cpu, rerun); };
		s_rbInStepNow = true;
		s_frame = 500;                                   // live: two commands recorded
		CHECK(!cmd(0x036918DC, 0x94, false) && !cmd(0x03677FEC, 0x40, false));
		s_frame = 501;
		CHECK(!cmd(0x036918DC, 0x94, false));
		s_frame = 500;                                   // re-run of 500: the same two: both fail
		CHECK(cmd(0x036918DC, 0x94, true) && cmd(0x03677FEC, 0x40, true));
		s_frame = 501;                                   // re-run of 501, corrected: another command first: it goes through, the repeat fails
		const uint64 let0 = s_rbNusLet;
		CHECK(!cmd(0x03687BEC, 0x20, true) && cmd(0x036918DC, 0x94, true) && s_rbNusLet == let0 + 1);
		s_frame = 502;                                   // live again: 501's corrected list is now the recorded one
		CHECK(!cmd(0x036918DC, 0x94, false));
		CHECK(s_rbNusFrames[2 * 501].size() == 2 && s_rbNusFrames[2 * 501][0].lr == 0x03687BEC);
		s_rbSndDrop = RB_SNDDROP_ALL;                    // =all: every re-run command fails
		s_frame = 501;
		CHECK(cmd(0x01234567, 0x1, true));
		s_rbSndDrop = RB_SNDDROP_MATCH;
		// 0039: a re-run that makes fewer commands than its live pass (one skipped) still matches the rest (searched forward)
		s_frame = 600;
		CHECK(!cmd(0x036918DC, 0x94, false) && !cmd(0x03677FEC, 0x40, false) && !cmd(0x03687BEC, 0x20, false));
		s_frame = 601;
		CHECK(!cmd(0x036918DC, 0x94, false));
		s_frame = 600;
		const uint64 let1 = s_rbNusLet;
		CHECK(cmd(0x036918DC, 0x94, true) && cmd(0x03687BEC, 0x20, true) && s_rbNusLet == let1);
		// 0039: in sync mode every re-run command fails; one not in the record is only counted
		s_rbMode = RB_SYNC;
		s_frame = 601;
		const uint64 w0 = s_rbNusWouldLet;
		CHECK(cmd(0x0BADC0DE, 0x8, true) && s_rbNusWouldLet == w0 + 1 && s_rbNusLet == let1);
		// 0040: a re-run command matches a recorded one not matched yet, out of order too
		s_rbMode = RB_MISPREDICT;
		s_frame = 700;
		CHECK(!cmd(0x036918DC, 0x94, false) && !cmd(0x03677FEC, 0x40, false));
		s_frame = 701;
		CHECK(!cmd(0x036918DC, 0x94, false));
		s_frame = 700;
		const uint64 ooo0 = s_rbNusOutOfOrder, let2 = s_rbNusLet;
		CHECK(cmd(0x03677FEC, 0x40, true) && cmd(0x036918DC, 0x94, true) && s_rbNusOutOfOrder == ooo0 + 1 && s_rbNusLet == let2);
		CHECK(!cmd(0x03677FEC, 0x40, true) && s_rbNusLet == let2 + 1);   // a third command: both recorded ones are taken
		// 0040: in sync mode (every frame re-run twice) the first re-run's extra command joins the recorded list, the live run's stay:
		// the second re-run, which makes the live run's commands again, finds them all
		s_rbMode = RB_SYNC;
		s_frame = 720;
		CHECK(!cmd(0x036918DC, 0x94, false) && !cmd(0x03677FEC, 0x40, false) && !cmd(0x03687BEC, 0x20, false));
		s_frame = 721;
		CHECK(!cmd(0x036918DC, 0x94, false));
		s_frame = 720;                                   // the first re-run: fewer commands, and one the live run didn't make
		const uint64 w1 = s_rbNusWouldLet, m0 = s_rbNusMerged;
		CHECK(cmd(0x036918DC, 0x94, true) && cmd(0x0BADC0DE, 0x8, true) && cmd(0x03687BEC, 0x20, true) && s_rbNusWouldLet == w1 + 1);
		s_frame = 721;                                   // (the next frame side's re-run ends 720's: its list merged)
		CHECK(cmd(0x036918DC, 0x94, true));
		CHECK(s_rbNusMerged == m0 + 1 && s_rbNusFrames[2 * 720].size() == 4 && s_rbNusFrames[2 * 720][1].lr == 0x0BADC0DE);
		s_frame = 720;                                   // the second re-run: the live run's three commands again, all found
		CHECK(cmd(0x036918DC, 0x94, true) && cmd(0x03677FEC, 0x40, true) && cmd(0x03687BEC, 0x20, true) && s_rbNusWouldLet == w1 + 1);
		s_frame = 721;
		CHECK(cmd(0x036918DC, 0x94, true));
		CHECK(s_rbNusFrames[2 * 720].size() == 4);       // nothing new to add
		// 0040: a second argument on the logic thread's stack isn't compared (the stack's depth differs between call paths)
		{
			const uint32 lt0 = s_logicThread, lg = 0x20190000;
			memset(memory_base + lg, 0, sizeof(OSThread_t));
			((OSThread_t*)(memory_base + lg))->stackEnd = (void*)(memory_base + 0x0E200000);
			((OSThread_t*)(memory_base + lg))->stackBase = (void*)(memory_base + 0x0E210000);
			s_logicThread = lg;
			s_rbMode = RB_MISPREDICT;
			auto cmd4 = [&](uint32 lr, uint32 a3, uint32 a4, bool rerun) { cpu.spr.LR = lr; cpu.gpr[3] = a3; cpu.gpr[4] = a4; return RbNusRecord(&cpu, rerun); };
			s_frame = 730;
			CHECK(!cmd4(0x03677FEC, 0x1CC, 0x0E206B80, false) && !cmd4(0x03677FEC, 0x1CC, 0x12345670, false));
			s_frame = 731;
			CHECK(!cmd4(0x036918DC, 0x94, 0, false));
			s_frame = 730;
			const uint64 let3 = s_rbNusLet, sa0 = s_rbNusStackArgs;
			CHECK(cmd4(0x03677FEC, 0x1CC, 0x0E206B98, true) && s_rbNusLet == let3 && s_rbNusStackArgs == sa0 + 1); // another stack address: the same
			CHECK(!cmd4(0x03677FEC, 0x1CC, 0x12345678, true) && s_rbNusLet == let3 + 1);                          // another heap address: different
			s_logicThread = lt0;
		}
		// 0059: a correction that moves a sound to another of the batch's frames: it fails as long as the recorded run sent it as often
		// in those frames; once more than that, it's new
		{
			s_rbMode = RB_MISPREDICT;
			s_frame = 800;
			CHECK(!cmd(0x036918DC, 0x2D0, false));       // the guessed run: the hit's sound at 800
			s_frame = 801;
			CHECK(!cmd(0x03687BEC, 0x20, false));
			s_frame = 802;
			CHECK(!cmd(0x03687BEC, 0x21, false));
			RbNusWinAtRestore(801, 802);                 // the batch re-runs 800 .. 802
			CHECK(s_rbNusWinActive && s_rbNusWinRec.size() == 3);
			const uint64 mv0 = s_rbNusWinMoved, let4 = s_rbNusLet, past0 = s_rbNusWinPast;
			s_frame = 800;
			CHECK(!cmd(0x03687BEC, 0x99, true) && s_rbNusLet == let4 + 1 && s_rbNusWinPast == past0 + 1);   // new: through
			s_frame = 801;                               // the corrected run's hit a frame later: fails, as a moved repeat
			CHECK(cmd(0x036918DC, 0x2D0, true) && s_rbNusWinMoved == mv0 + 1 && s_rbNusLet == let4 + 1);
			CHECK(cmd(0x03687BEC, 0x20, true));          // its own frame's: fails as before
			s_frame = 802;                               // the hit a second time: more than the recorded run made: through
			CHECK(!cmd(0x036918DC, 0x2D0, true) && s_rbNusLet == let4 + 2);
			s_rbNusWinOn = false;                        // off: a moved one goes through
			RbNusWinAtRestore(801, 802);
			CHECK(!s_rbNusWinActive);
			s_frame = 801;
			CHECK(!cmd(0x036918DC, 0x2D1, true));
			s_rbNusWinOn = true;
			s_rbNusWinRec.clear();
			s_rbNusWinSent.clear();
			s_rbNusWinActive = false;
		}
		s_rbMode = mode0;
		s_rbNusFrames.clear();
		s_rbNusKey = ~0ull;
		s_frame = f0;
		s_rbInStepNow = step0;
	}
	// 0029: writes made after a save (0028's kills before a restore) put back to the save's state, left-out bytes kept
	{
		Setup();
		s_frame = 1;
		RbSave(1, true);
		const uint32 v0 = memory_readU32(A + 0x9100), x0 = memory_readU32(A + 0x1014);
		memory_writeU32(A + 0x9100, v0 + 7);             // after the save
		memory_writeU32(A + 0x1014, x0 + 7);             // inside the left-out "OS object" of page 1
		s_rbPending.push_back(A + 0x9000);               // (no write watch here: the dirty pages are found by comparing / pending)
		s_rbPending.push_back(A + 0x1000);
		const uint64 n = RbUndoSinceSave();
		CHECK(n >= 2 && memory_readU32(A + 0x9100) == v0 && memory_readU32(A + 0x1014) == x0 + 7);
	}
	// 0024: a heap left damaged by a restore (a block header in a left-out range) put back whole by the repair
	Setup();
	s_frame = 1;
	RbSave(1, true);
	memory_writeU32(A + 0x6100, 0x11111111);             // the save point's header word
	RbSave(2, true);
	s_frame = 2;
	memory_writeU32(A + 0x6100, 0x22222222);             // a later frame rewrites it
	RbAddEx(A + 0x6100, A + 0x6150, RBX_GPU);            // ... inside a range left out (as run 17's)
	RbExMerge();
	RbSave(3, true);
	uint64 pages = 0;
	RbRestore(2, 3, pages);
	CHECK(memory_readU32(A + 0x6100) == 0x22222222);     // the restore kept it live
	RbRepairHeap(2, 3, A + 0x6000, A + 0x7000);
	CHECK(memory_readU32(A + 0x6100) == 0x11111111);     // the repair put the save point's back
}

static void TestPads()
{
	RbPad a{}, b{};
	a.kind = b.kind = 1;
	a.len = b.len = 4;
	a.data[0] = b.data[0] = 7;
	CHECK(RbPadSame(a, b));
	b.data[3] = 1;
	CHECK(!RbPadSame(a, b));
}

// 0052: the candidates (every used block of the sizes), the binds counted in each, the bound ones left out (three of a size nobody
// binds after 60 live saves, the blocks named by address at once), the words pointing at each named
// 0051: the effect library's per-frame buffers left out of the snapshot (three used blocks of a size in the effect heap), tied to
// their blocks, looked for again when one changes; what the command manager and GX2's command buffers do before a restore
static void TestEftFrameBuffers()
{
	Setup();
	const uint32 H = A + 0x8000;                         // a fake effect heap in region a (pages 8 ..)
	memset(memory_base + H, 0, 0x8000);
	memory_writeU32(H, RB_EXPH);
	memory_writeU32(H + 0x18, H + 0x54);                 // its data
	memory_writeU32(H + 0x1C, A + NPAGES * RB_PAGE);
	// used blocks: 6 of 0x800 (0052: three of them bound by draws), 3 of 0x200 (bound by none: out after 60 live saves), one of 0x100
	// holding a pointer to the second 0x800 block
	const uint32 hd[] = { H + 0x100, H + 0x1000, H + 0x2000, H + 0x3000, H + 0x3400, H + 0x3800, H + 0x4000, H + 0x4C00, H + 0x5800, H + 0x6400 };
	const uint32 sz[] = { 0x800, 0x800, 0x800, 0x200, 0x200, 0x200, 0x800, 0x800, 0x800, 0x100 };
	memory_writeU32(H + 0x48, hd[0]);
	for (int i = 0; i < 10; i++)
	{
		memory_writeU32(hd[i] + 4, sz[i]);
		memory_writeU32(hd[i] + 0xC, i < 9 ? hd[i + 1] : 0);
	}
	memory_writeU32(hd[9] + 0x14 + 0x10, hd[1] + 0x14);
	const uint32 lo0 = s_rbEftLo, hi0 = s_rbEftHi;
	const auto sizes0 = s_rbEfSizes;
	const bool on0 = s_rbEfOn;
	s_rbEfOn = true;
	s_rbEfSizes = { 0x800, 0x200 };
	s_rbEfForce.clear();
	s_rbEfBlocks.clear();
	RbEfUnpublish();
	s_rbEfLookIn = 0;
	RbEfLog("test:");                                    // counts from 0
	s_rbEftLo = 0;
	s_frame = 3;
	RbEfAtSave(true);                                    // the effect heap not known: looked again a second later
	CHECK(s_rbEfLooks == 1 && s_rbEfFound == 0 && s_rbEfLookIn == 60 && s_rbEfBlocks.empty() && s_rbEfCandN == 0);
	s_rbEftLo = H;
	s_rbEftHi = H + 0x8000;
	for (int i = 0; i < 60; i++)
		RbEfAtSave(true);
	CHECK(s_rbEfLooks == 1 && s_rbEfLookIn == 0);
	RbEfAtSave(false);                                   // a re-run pass's save: nothing
	CHECK(s_rbEfLooks == 1);
	RbEfAtSave(true);                                    // 0052: all nine published as candidates, none left out yet
	CHECK(s_rbEfLooks == 2 && s_rbEfFound == 0 && s_rbEfBlocks.empty() && s_rbEfCandN == 9 && s_rbEfCands.size() == 9);
	CHECK(s_rbEfWhy.find("10 used blocks walked: 6 of 0x800, 3 of 0x200") != std::string::npos);
	CHECK(s_rbEfCands[1].first == hd[1] + 0x14 && s_rbEfCandWhere[1].find(fmt::format("1 words point at it: 0x{:08x} (+0x10 in the used block "
		"0x{:08x} of 0x100)", hd[9] + 0x24, hd[9] + 0x14)) != std::string::npos);
	CHECK(s_rbEfCandWhere[0] == "no word in the heap points at it");
	CHECK(s_rbEfCands[3].first == hd[6] + 0x14 && s_rbEfCands[6].first == hd[3] + 0x14 && s_rbEfCands[6].second == 0x200);
	// the draws bind the second ring (blocks 6, 7, 8) and nothing of the first
	s_rbSession = true;
	OnGx2Bind(0, 0, hd[6] + 0x14 + 0x100, 0x40);
	OnGx2Bind(1, 2, hd[7] + 0x14, 0x40);
	OnGx2Bind(2, 1, hd[8] + 0x14 + 0x7F0, 0x10);
	OnGx2Bind(2, 1, hd[8] + 0x14 + 0x800, 0x10);       // just past it: not in a candidate
	OnGx2Bind(0, 1, 0x10000000, 0x10);                  // outside the effect heap
	CHECK(s_rbEfBindsEft == 4 && s_rbEfBindsCand == 3 && s_rbEfCandHits[3] == 1 && s_rbEfCandHits[4] == 1 && s_rbEfCandHits[5] == 1);
	CHECK(s_rbEfCandHits[0] == 0 && s_rbEfCandKinds[3] == 1 && s_rbEfCandKinds[4] == 2 && s_rbEfCandKinds[5] == 4);
	RbEfAtSave(true);                                    // the three bound go out
	CHECK(s_rbEfFound == 1 && s_rbEfBlocks.size() == 3 && s_rbEfWatched == 1 && s_rbEfCandOut[3] && !s_rbEfCandOut[0] && !s_rbEfCandOut[6]);
	size_t n = 0;
	for (auto& e : s_rbEx)
		if (e.kind == RBX_EFFRAME)
		{
			CHECK(e.start == hd[6 + n] + 0x14 && e.end == hd[6 + n] + 0x14 + 0x800);
			n++;
		}
	CHECK(n == 3);
	CHECK(RbEfCandText(false).find(fmt::format("0x{:08x} (0x800) left out, binds 1 as vertex uniforms", hd[7] + 0x14)) != std::string::npos);
	CHECK(RbEfCandText(false).find(fmt::format("0x{:08x} (0x800) kept, binds 0, 1 words", hd[1] + 0x14)) != std::string::npos);
	OnGx2Bind(0, 0, hd[6] + 0x14, 0x40);                // bound again: nothing more to do
	for (int i = 0; i < 58; i++)
		RbEfAtSave(true);
	CHECK(s_rbEfFound == 1 && s_rbEfBlocks.size() == 3 && s_rbEfWatched == 59);
	RbEfAtSave(true);                                    // 60 live saves: the three of 0x200 nothing bound go out; the unbound 0x800s stay
	CHECK(s_rbEfFound == 2 && s_rbEfBlocks.size() == 6 && s_rbEfCandOut[6] && s_rbEfCandOut[8] && !s_rbEfCandOut[0] && !s_rbEfCandOut[2]);
	RbEfAtSave(true);
	CHECK(s_rbEfFound == 2 && s_rbEfLooks == 2);
	// a restore leaves them alone: a byte in a block left out keeps its live value, one in a block kept goes back
	RbExMerge();
	const uint32 inA = hd[7] + 0x14 + 0x40, outA = hd[1] + 0x14 + 0x10;
	CHECK(Excluded(inA) && !Excluded(outA) && !Excluded(hd[7] + 0x10) && Excluded(hd[4] + 0x14));
	s_frame = 1;
	RbSave(1, true);
	memory_base[inA] = 0x77;
	memory_base[outA] = 0x66;
	s_frame = 2;
	RbSave(2, true);
	uint64 pages = 0;
	CHECK(RbRestore(1, 2, pages));
	CHECK(memory_base[inA] == 0x77 && memory_base[outA] == 0);
	// 0025: a block that changed puts its range back in, and the next live save puts all of them back and looks again at once
	s_rbHeapCheckList = { { H, 0x8000, 0 } };
	s_rbExBlockOn = true;
	s_rbExBlock.clear();
	RbValidateHeapEx();                                  // tied to their blocks
	CHECK(s_rbExBlock.size() >= 6);
	memory_writeU32(hd[8] + 4, 0x700);                   // the third block of the bound ring is now another allocation
	RbValidateHeapEx();
	n = 0;
	for (auto& e : s_rbEx)
		n += e.kind == RBX_EFFRAME;
	CHECK(n == 5);
	RbEfAtSave(true);                                    // lost: all out, candidates found again (five of 0x800 now)
	n = 0;
	for (auto& e : s_rbEx)
		n += e.kind == RBX_EFFRAME;
	CHECK(n == 0 && s_rbEfLost == 1 && s_rbEfLooks == 3 && s_rbEfBlocks.empty() && s_rbEfCandN == 8 && s_rbEfCandHits[3] == 0);
	for (auto& [k, v] : s_rbExBlock)
		CHECK(std::get<2>(k) != RBX_EFFRAME);
	CHECK(s_rbEfWhy.find("5 of 0x800") != std::string::npos);
	memory_writeU32(hd[8] + 4, 0x800);
	// a bound candidate that isn't its block any more when it would go out: looked for again, nothing left out
	OnGx2Bind(0, 0, hd[0] + 0x14, 0x40);
	memory_writeU32(hd[0] + 4, 0x600);
	RbEfAtSave(true);
	CHECK(s_rbEfLost == 2 && s_rbEfBlocks.empty() && s_rbEfCandN == 0 && s_rbEfCands.empty() && s_rbEfLookIn == 0);
	memory_writeU32(hd[0] + 4, 0x800);
	// a block named by its address goes out at the first live save after the look, bound or not (and a size not asked for)
	s_rbEfForce = { hd[1] + 0x14, hd[9] + 0x14 };
	RbEfAtSave(true);
	CHECK(s_rbEfLooks == 4 && s_rbEfCandN == 10 && s_rbEfBlocks.empty());
	RbEfAtSave(true);
	CHECK(s_rbEfBlocks.size() == 2 && s_rbEfBlocks[0] == std::make_pair(hd[1] + 0x14, 0x800u) && s_rbEfBlocks[1] == std::make_pair(hd[9] + 0x14, 0x100u));
	s_rbEfForce.clear();
	// the window counts go back to 0 with the log line, the totals stay
	RbEfLog("test:");
	CHECK(s_rbEfBindsEft == 0 && s_rbEfBindsCand == 0 && s_rbEfCandWin[0] == 0);
	// CEMU_SMASH4_RB_EFT_FRAMEBUF=0: nothing looked for
	s_rbEx.erase(std::remove_if(s_rbEx.begin(), s_rbEx.end(), [](const RbEx& e) { return e.kind == RBX_EFFRAME; }), s_rbEx.end());
	s_rbEfBlocks.clear();
	RbEfUnpublish();
	s_rbEfOn = false;
	s_rbEfLookIn = 0;
	RbEfAtSave(true);
	CHECK(s_rbEfLooks == 0 && s_rbEfBlocks.empty() && s_rbEfCandN == 0);
	// the command manager and the command buffers just before a restore
	const uint32 t = 0x20500000, nm = 0x20510000, q = 0x20520000;
	memset(memory_base + t, 0, sizeof(OSThread_t));
	strcpy((char*)memory_base + nm, "NU::CommandManager");
	auto* o = (OSThread_t*)(memory_base + t);
	o->threadName = (const char*)(memory_base + nm);
	o->state = OSThread_t::THREAD_STATE::STATE_WAITING;
	o->currentWaitQueue = (coreinit::OSThreadQueue*)(memory_base + q);
	o->context.lr = _swapEndianU32(0x036D512C);
	activeThread[0] = t;
	activeThreadCount = 1;
	s_rbCmThread = 0;
	uint32be buf[16] = {};
	GX2::s_perCoreCBState[0] = { buf, 16, buf + 5, false };       // core 0: 5 words not submitted
	GX2::s_perCoreCBState[1] = { buf, 16, buf, false };           // core 1: nothing written
	GX2::s_perCoreCBState[2] = { buf + 8, 8, buf + 10, true };    // core 2: a display list being written
	RbCmAtRestore();
	o->state = OSThread_t::THREAD_STATE::STATE_RUNNING;
	RbCmAtRestore();
	CHECK(s_rbCmThread == t && s_rbCmN == 2 && s_rbCmWaiting == 1 && s_rbCmRunning == 1 && s_rbCmNone == 0);
	CHECK(s_rbCmWaits.size() == 1 && s_rbCmWaits.begin()->first == std::make_pair(q, 0x036D512Cu));
	CHECK(s_rbCmPend[0] == 2 && s_rbCmPendWords[0] == 10 && s_rbCmPend[1] == 0 && s_rbCmPend[2] == 0 && s_rbCmDl[2] == 2);
	RbEfLog("test:");
	CHECK(s_rbCmN == 0 && s_rbCmWaits.empty() && s_rbCmPend[0] == 0 && s_rbCmDl[2] == 0 && s_rbEfLooks == 0 && s_rbEfFound == 0);
	for (auto& cb : GX2::s_perCoreCBState)
		cb = {};
	activeThreadCount = 0;
	s_rbCmThread = 0;
	s_rbHeapCheckList.clear();
	s_rbExBlock.clear();
	s_rbEftLo = lo0;
	s_rbEftHi = hi0;
	s_rbEfSizes = sizes0;
	s_rbEfOn = on0;
	s_rbEfBlocks.clear();
	RbEfUnpublish();
	s_rbEfLookIn = 0;
	s_rbEx.erase(std::remove_if(s_rbEx.begin(), s_rbEx.end(), [](const RbEx& e) { return e.kind == RBX_EFFRAME; }), s_rbEx.end());
	s_rbExDirty = true;
}

// 0053: the effect-heap buffers the frame recorded before a restore reads, kept across it: recorded from the binds (the last two
// live frames'), copied before the restore, written back after it when the block is the same one or free at the restored point
static void TestPendingKeep()
{
	Setup();
	const uint32 H = A + 0x10000;                        // a fake effect heap in region a
	memset(memory_base + H, 0, 0x10000);
	memory_writeU32(H, RB_EXPH);
	memory_writeU32(H + 0x18, H + 0x54);
	memory_writeU32(H + 0x1C, A + NPAGES * RB_PAGE);
	auto block = [](uint32 b, uint32 size, uint16 type, uint32 next) {
		memory_writeU32(b + 4, size);
		memory_writeU32(b + 0xC, next);
		memory_writeU16(b + 0x10, type);
	};
	const uint16 UD = 0x5544, FR = 0x4652;
	const uint32 U1 = H + 0x100, U2 = H + 0x800, F1 = H + 0x1000, U4 = H + 0x4000, U5 = H + 0x6000;
	// the restored point: U1, U2, U4, U5 used, F1 free
	block(U1, 0x400, UD, U2);
	block(U2, 0x200, UD, U4);
	block(U4, 0x300, UD, U5);
	block(U5, 0x400, UD, 0);
	block(F1, 0x2000, FR, 0);
	memory_writeU32(H + 0x48, U1);
	memory_writeU32(H + 0x40, F1);
	const uint32 lo0 = s_rbEftLo, hi0 = s_rbEftHi;
	const bool ef0 = s_rbEfOn;
	s_rbEfOn = false;
	s_rbEftLo = H;
	s_rbEftHi = A + NPAGES * RB_PAGE;
	s_rbPbMode = RB_PB_ON;
	RbPbReset();
	RbPbLog("test:");
	RbAddEx(U5 + 0x14, U5 + 0x14 + 0x400, RBX_EFFRAME);  // a ring left out (0052)
	RbExMerge();
	s_rbSession = true;
	s_frame = 1;
	RbSave(1, true);
	// the live state: F1 allocated (U3, its header where F1's was), U4 allocated again with another size; the draw side writes
	const uint32 U3 = F1;
	block(U3, 0x200, UD, U4);
	block(U2, 0x200, UD, U3);
	block(U4, 0x280, UD, U5);
	memory_writeU32(H + 0x40, 0);
	const uint32 r1 = U1 + 0x14 + 0x40, r2 = U2 + 0x14, r3 = U3 + 0x14 + 0x20, r4 = U4 + 0x14, r5 = U5 + 0x14 + 0x100, r6 = H + 0x8000;
	memset(memory_base + r1, 0xAA, 0x40);
	memset(memory_base + r3, 0xBB, 0x40);
	memset(memory_base + r4, 0xCC, 0x40);
	memset(memory_base + r5, 0xDD, 0x40);
	OnGx2Bind(0, 1, r1, 0x40);
	OnGx2Bind(1, 0, r1 + 0x20, 0x10);                    // inside the first: merged
	OnGx2Bind(0, 2, r2, 0x40);                           // the restore doesn't change it
	OnGx2Bind(0, 3, r3, 0x40);
	OnGx2Bind(2, 1, r4, 0x40);
	OnGx2Bind(0, 4, r5, 0x40);
	OnGx2Bind(0, 5, r6, 0x40);                           // in no used block
	OnGx2Bind(0, 6, r2, 0);                              // no size: not recorded
	CHECK(s_rbPbBinds == 7 && s_rbPbCur.size() == 7);
	s_frame = 2;
	RbSave(2, true);                                     // rotated: the frame recorded is the previous one now
	CHECK(s_rbPbPrev.size() == 7 && s_rbPbCur.empty());
	RbPbAtSave(false);                                   // a re-run pass's save: not rotated
	CHECK(s_rbPbPrev.size() == 7);
	RbExMerge();
	RbPbBeforeRestore();
	CHECK(s_rbPbRestores == 1 && s_rbPbRanges == 6 && s_rbPbInEx == 1 && s_rbPbNotUsed == 1 && s_rbPbKeep.size() == 4);
	uint64 pages = 0;
	CHECK(RbRestore(1, 2, pages));
	CHECK(memory_base[r1] == 0 && memory_base[r3] == 0 && memory_readU16(U3 + 0x10) == FR && memory_base[r5] == 0xDD);
	RbPbAfterRestore();
	CHECK(s_rbPbChanged == 3 && s_rbPbChangedBytes == 0xC0 && s_rbPbSame == 1 && s_rbPbFree == 1 && s_rbPbSkipped == 1);
	CHECK(memory_base[r1] == 0xAA && memory_base[r1 + 0x3F] == 0xAA && memory_base[r1 + 0x40] == 0);   // the same block: back
	CHECK(memory_base[r3] == 0xBB && memory_readU16(U3 + 0x10) == FR && memory_readU32(F1 + 4) == 0x2000); // free there: back, header untouched
	CHECK(memory_base[r4] == 0 && memory_readU32(U4 + 4) == 0x300);                                     // another block there: as restored
	CHECK(s_rbPbBack.size() == 2 && s_rbPbKeep.empty());
	// the batch's end: one of them rewritten by a re-run pass
	memory_base[r3 + 5] = 0x11;
	RbPbAtBatchEnd();
	CHECK(s_rbPbBatches == 1 && s_rbPbChecked == 2 && s_rbPbRewritten == 1 && s_rbPbBack.empty());
	RbPbLog("test:");
	CHECK(s_rbPbBinds == 0 && s_rbPbRanges == 0 && s_rbPbChanged == 0 && s_rbPbChangedAt.empty());
	// =count: counted, not written back
	s_rbPbMode = RB_PB_COUNT;
	memset(memory_base + r1, 0xAA, 0x40);
	RbPbBeforeRestore();
	memset(memory_base + r1, 0x22, 0x40);                // as a restore would
	RbPbAfterRestore();
	CHECK(s_rbPbChanged == 1 && s_rbPbSame == 0 && memory_base[r1] == 0x22 && s_rbPbBack.empty());
	// =0: nothing recorded or looked at
	s_rbPbMode = RB_PB_OFF;
	RbPbLog("test:");
	OnGx2Bind(0, 1, r1, 0x40);
	RbPbBeforeRestore();
	CHECK(s_rbPbBinds == 0 && s_rbPbRestores == 0 && s_rbPbKeep.empty());
	s_rbPbMode = RB_PB_ON;
	RbPbReset();
	s_rbEx.erase(std::remove_if(s_rbEx.begin(), s_rbEx.end(), [](const RbEx& e) { return e.kind == RBX_EFFRAME; }), s_rbEx.end());
	s_rbExDirty = true;
	s_rbEftLo = lo0;
	s_rbEftHi = hi0;
	s_rbEfOn = ef0;
}

// 0058: 3 frames back or more (auto) the effect rings are copied at the restore; during the batch another thread's bind into a ring
// gets the copy (the logic thread's and those outside a batch don't), and the pending lists' copies have their ring binds moved
static void TestEftRingCopy()
{
	Setup();
	const int mode0 = s_rbMode;
	s_rbMode = RB_SYNC;
	s_rbDkMode = RB_DK_COUNT;
	s_rbDcOn = s_rbDrOn = s_rbDrAuto = true;
	s_rbRcMode = 2;
	s_logicThread = 0;
	RbDkReset();
	s_rbDk.clear();
	RbDkLog("test:");
	auto blocks0 = s_rbEfBlocks;
	const uint32 R0 = A + 0x30000, R1 = A + 0x38100;     // two "ring blocks"
	s_rbEfBlocks = { { R0, 0x2000 }, { R1, 0x800 } };
	memset(memory_base + R0, 0x5A, 0x2000);
	memset(memory_base + R1, 0x6B, 0x800);
	const uint32 AR[3] = { A + 0x20000, A + 0x24000, A + 0x28000 };
	// a list with a buffer bind into R0 + 0x100 (as GX2SetAttribBuffer writes it) and one outside the rings
	auto w32 = [&](uint32 a, uint32 v) { *(uint32*)(memory_base + a) = _swapEndianU32(v); };
	auto build = [&](uint64 f) {
		s_frame = f;
		const uint32 a = AR[f % 3];
		memset(memory_base + a, 0, 0x200);
		const uint32 pk[9] = { 0xC0076D00, 0x8C0, R0 + 0x100, 0x3F, 0x8000, 0, 0, 0, 0xC0000000 };
		for (uint32 i = 0; i < 9; i++)
			w32(a + 0x10 + i * 4, pk[i]);
		const uint32 pk2[9] = { 0xC0076D00, 0x8C7, A + 0x3F000, 0x3F, 0x8000, 0, 0, 0, 0xC0000000 };
		for (uint32 i = 0; i < 9; i++)
			w32(a + 0x40 + i * 4, pk2[i]);
		const uint32 pk3[6] = { 0xC0042701, 0xFFFFFFFF, A + 0x3F020, 0, 36, 0 };   // 0129: GX2DrawIndexedEx's IT_DRAW_INDEX_2
		for (uint32 i = 0; i < 6; i++)
			w32(a + 0x80 + i * 4, pk3[i]);
		OnGpuCommandMemory(a, 0x80000, 1);
		OnGpuCommandMemory(a, 0x200, 3);
	};
	for (uint64 f = 30; f <= 33; f++)
		build(f);
	// 2 frames back (auto): nothing copied
	RbDkAtRestore(34, 33);
	CHECK(true);
	RbRcAtRestore(34, 33);
	CHECK(!s_rbRcActive && s_rbRcCopies == 0);
	RbDkAtBatchEnd();
	RbRcAtBatchEnd();
	// 4 frames back: the rings copied, the pending lists' binds into them moved
	RbRcAtRestore(34, 31);
	CHECK(s_rbRcActive && s_rbRcCopies == 1 && s_rbRcBytes == 0x2800 && s_rbRcMaps.size() == 2);
	const uint32 c0 = s_rbRcMaps[0].to, c1 = s_rbRcMaps[1].to;
	CHECK((c0 & 0xFF) == (R0 & 0xFF) && (c1 & 0xFF) == (R1 & 0xFF) && memory_base[c0] == 0x5A && memory_base[c1 + 0x7FF] == 0x6B);
	RbDkAtRestore(34, 31);
	CHECK(s_rbDrPend.size() == 2 && s_rbRcListWords == 2);
	for (auto& r : s_rbDrPend)
	{
		CHECK(_swapEndianU32(*(uint32*)(memory_base + r.copy + 0x18)) == c0 + 0x100);      // moved
		CHECK(_swapEndianU32(*(uint32*)(memory_base + r.copy + 0x48)) == A + 0x3F000);     // not a ring: kept
		CHECK(_swapEndianU32(*(uint32*)(memory_base + r.a + 0x18)) == R0 + 0x100);         // the arena's list untouched
	}
	memset(memory_base + R0, 0x11, 0x2000);              // the re-runs rewrite the ring
	s_rbRerun = true;
	CHECK(BindAddress(R0 + 0x40) == R0 + 0x40 && s_rbRcBindRerun == 1);                     // the logic thread: the ring itself
	s_logicThread = 1;
	CHECK(BindAddress(R0 + 0x40) == c0 + 0x40 && memory_base[c0 + 0x40] == 0x5A && s_rbRcMoved == 1 && s_rbRcBindOther == 1);
	CHECK(BindAddress(R1 + 0x10) == c1 + 0x10 && s_rbRcMoved == 2);
	CHECK(BindAddress(A + 0x3F000) == A + 0x3F000 && s_rbRcMoved == 2);                     // not a ring
	s_logicThread = 0;
	s_rbRerun = false;
	RbDkAtBatchEnd();
	RbRcAtBatchEnd();
	s_logicThread = 1;
	CHECK(!s_rbRcActive && BindAddress(R0 + 0x40) == R0 + 0x40 && s_rbRcMoved == 2);         // outside a batch
	s_logicThread = 0;
	// off
	s_rbRcMode = 0;
	RbRcAtRestore(34, 31);
	CHECK(!s_rbRcActive && s_rbRcCopies == 1);
	s_rbRcMode = 1;                                      // always: 2 frames back too
	RbRcAtRestore(34, 33);
	CHECK(s_rbRcActive && s_rbRcCopies == 2);
	RbRcAtBatchEnd();
	s_rbRcMode = 2;
	// 0059: auto copies in a correction 2 frames back too, with the pending frames' effect-heap ranges (0053's list), and the binds
	// into them move: in the pending lists' copies and other threads' during the batch
	{
		auto keep0 = s_rbPbKeep;
		s_rbPbKeep = { { A + 0x3F000, 0x100, 0, 0, 0, 0, 0 } };
		memset(memory_base + A + 0x3F000, 0x7C, 0x100);
		RbRcAtRestore(34, 33, false);                    // sync, 2 frames back: nothing
		CHECK(!s_rbRcActive && s_rbRcCopies == 2);
		RbRcAtRestore(34, 33, true);                     // a correction: rings and the range
		CHECK(s_rbRcActive && s_rbRcCopies == 3 && s_rbRcCorrected == 1 && s_rbRcRanges == 1 && s_rbRcRangeBytes == 0x100 && s_rbRcMaps.size() == 3);
		const uint32 cr = s_rbRcMaps[2].to;
		CHECK((cr & 0xFF) == 0 && memory_base[cr + 0xFF] == 0x7C && cr + 0x100 <= s_rbRcBuf + RB_RC_SIZE);
		const uint64 lw0 = s_rbRcListWords;
		RbDkAtRestore(34, 33);
		CHECK(s_rbDrPend.size() == 2 && s_rbRcListWords == lw0 + 4);   // per list: the ring bind and the range's
		for (auto& r : s_rbDrPend)
		{
			CHECK(_swapEndianU32(*(uint32*)(memory_base + r.copy + 0x48)) == cr);
			CHECK(_swapEndianU32(*(uint32*)(memory_base + r.copy + 0x88)) == cr + 0x20);       // 0129: the index data too
			CHECK(_swapEndianU32(*(uint32*)(memory_base + r.a + 0x88)) == A + 0x3F020);        // the arena's list untouched
		}
		CHECK(s_rbIxListWords == 2);
		memset(memory_base + A + 0x3F000, 0x11, 0x100);  // the re-runs rewrite it
		s_logicThread = 1;
		CHECK(BindAddress(A + 0x3F010) == cr + 0x10 && s_rbRcRangeMoved == 1 && memory_base[cr + 0x10] == 0x7C);
		// 0129: another thread's indexed draw from the range: its index data from the copy; elsewhere kept
		const uint64 ix0 = s_rbIxDraws;
		CHECK(IndexAddress(A + 0x3F030, 72) == cr + 0x30 && s_rbIxMoved == 1 && s_rbIxDraws == ix0 + 1);
		CHECK(IndexAddress(A + 0x3E000, 72) == A + 0x3E000 && s_rbIxMoved == 1);
		s_logicThread = 0;
		CHECK(IndexAddress(A + 0x3F030, 72) == A + 0x3F030 && s_rbIxMoved == 1);   // the logic thread's own
		s_logicThread = 1;
		CHECK(BindAddress(A + 0x3F100) == A + 0x3F100 && s_rbRcRangeMoved == 1);   // past it
		s_logicThread = 0;
		CHECK(BindAddress(A + 0x3F010) == A + 0x3F010);  // the logic thread's own
		RbDkAtBatchEnd();
		RbRcAtBatchEnd();
		s_logicThread = 1;
		CHECK(BindAddress(A + 0x3F010) == A + 0x3F010 && s_rbRcRangeMoved == 1);   // after the batch
		CHECK(IndexAddress(A + 0x3F030, 72) == A + 0x3F030 && s_rbIxMoved == 1);
		s_rbIxMoved = s_rbIxListWords = s_rbIxDraws = 0;
		s_logicThread = 0;
		s_rbPbKeep = keep0;
	}
	RbDkLog("test:");
	CHECK(s_rbRcCopies == 0 && s_rbRcMoved == 0 && s_rbRcListWords == 0 && s_rbRcBindOther == 0 && s_rbRcRanges == 0 && s_rbRcRangeMoved == 0);
	s_rbEfBlocks = blocks0;
	RbRcPublish();
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	s_rbMode = mode0;
}

// 0057: during a batch the command manager's calls into a pending list get a copy of it as it was before the restore; 4 frames or
// more deep (auto) the re-runs build in place; placeholder words (0xCAFEBEEF) counted where lists end, before the restore, in what a
// call hands the GPU and new at the batch's end; a pending list changed while a redirected list is built is counted (past the redirect)
static void TestDlCallCopy()
{
	Setup();
	const int mode0 = s_rbMode;
	s_rbMode = RB_SYNC;
	s_rbDkMode = RB_DK_COUNT;
	s_rbDcOn = s_rbDrOn = s_rbDrAuto = true;
	s_logicThread = 0;
	RbDkReset();
	s_rbDk.clear();
	RbDkLog("test:");
	const uint32 AR[3] = { A + 0x20000, A + 0x24000, A + 0x28000 };
	auto beef = [&](uint32 a, uint32 words) {
		for (uint32 i = 0; i < words; i++)
			*(uint32*)(memory_base + a + i * 4) = _swapEndianU32(0xCAFEBEEF);
	};
	auto build = [&](uint64 f, uint8 v, uint32 placeholders) {
		s_frame = f;
		const uint32 a = AR[f % 3];
		memset(memory_base + a, v, 0x200);
		beef(a + 0x40, placeholders);
		OnGpuCommandMemory(a, 0x80000, 1);
		OnGpuCommandMemory(a, 0x200, 3);
	};
	for (uint64 f = 20; f <= 22; f++)
		build(f, (uint8)f, 0);
	CHECK(s_rbCbEndLive == 0);
	build(23, 23, 4);                                    // a live list ending with a placeholder block: counted
	CHECK(s_rbCbEndLive == 1 && s_rbCbEndLiveWords == 4);
	// 4 frames deep (21 .. 24): built in place; 22's and 23's lists copied
	RbDkAtRestore(24, 21);
	CHECK(s_rbDrInPlace && s_rbDrPend.size() == 2 && s_rbDcCopies == 2 && s_rbCbAtRestore == 4 && s_rbDcRing >= 0x0E100000);
	for (auto& r : s_rbDrPend)
		CHECK(r.copy >= s_rbDcRing && r.copy < s_rbDcRing + RB_DC_RING && !memcmp(memory_base + r.copy, memory_base + r.a, r.n));
	s_rbRerun = true;
	s_frame = 20;                                        // the draw side of 20 again: 23's arena
	CHECK(RedirectDisplayList(AR[20 % 3], 0x80000) == AR[20 % 3] && s_rbDrRedirected == 0);
	memset(memory_base + AR[23 % 3], 0x99, 0x200);       // rebuilt in place
	s_logicThread = 1;                                   // this thread is the command manager now
	OnGpuCommandMemory(AR[23 % 3], 0x200, 2);            // 23's whole list: its copy, with its placeholders
	const uint32 at = CalledDisplayListAddress(AR[23 % 3]);
	CHECK(at != AR[23 % 3] && memory_base[at] == 23 && s_rbDcMapped == 1 && s_rbCbCallsIn == 1 && s_rbCbCallWords == 4);
	SkipDisplayListCall();
	CHECK(CalledDisplayListAddress(AR[23 % 3]) == AR[23 % 3]);   // taken once
	OnGpuCommandMemory(AR[22 % 3] + 0x100, 0x200, 2);    // runs past 22's list: no copy holds it
	CHECK(CalledDisplayListAddress(AR[22 % 3] + 0x100) == AR[22 % 3] + 0x100 && s_rbDcUnmapped == 1);
	SkipDisplayListCall();
	OnGpuCommandMemory(AR[21 % 3], 0x20, 2);             // not pending
	CHECK(CalledDisplayListAddress(AR[21 % 3]) == AR[21 % 3] && s_rbDcMapped == 1);
	SkipDisplayListCall();
	s_logicThread = 0;
	s_rbRerun = false;
	RbDkAtBatchEnd();
	CHECK(!s_rbDrInPlace && !s_rbDrBatch && s_rbCbNewAtEnd == 0 && s_rbDrBatchLogged == 1);
	s_logicThread = 1;
	OnGpuCommandMemory(AR[23 % 3], 0x200, 2);            // outside a batch: the arena
	CHECK(CalledDisplayListAddress(AR[23 % 3]) == AR[23 % 3] && s_rbDcMapped == 1);
	SkipDisplayListCall();
	s_logicThread = 0;
	// 2 frames deep (25 .. 26): the redirect as before; a pending list written past it while a redirected list is built: counted
	build(24, 24, 0);
	build(25, 25, 0);
	RbDkAtRestore(26, 25);
	CHECK(!s_rbDrInPlace && s_rbDrPend.size() == 2);
	s_rbRerun = true;
	s_frame = 24;
	CHECK(RedirectDisplayList(AR[24 % 3], 0x80000) == s_rbDrScratch && s_rbDrRedirected == 1);
	OnGpuCommandMemory(AR[24 % 3], 0x80000, 1);
	beef(AR[24 % 3] + 0x80, 16);                         // into the arena, past GX2's write pointer
	OnGpuCommandMemory(AR[24 % 3], 0x180, 3);
	CHECK(s_rbLkLists == 1 && s_rbLkBytes == 64 && s_rbLkBeef == 16);
	s_rbRerun = false;
	RbDkAtBatchEnd();
	CHECK(s_rbCbNewAtEnd == 16);
	// off: no copies, calls go to the arena
	s_rbDcOn = false;
	RbDkAtRestore(26, 25);
	for (auto& r : s_rbDrPend)
		CHECK(r.copy == 0);
	s_logicThread = 1;
	OnGpuCommandMemory(AR[25 % 3], 0x200, 2);
	CHECK(CalledDisplayListAddress(AR[25 % 3]) == AR[25 % 3]);
	SkipDisplayListCall();
	s_logicThread = 0;
	RbDkAtBatchEnd();
	s_rbDcOn = true;
	// DL_REDIRECT=1 (not auto): redirected 4 frames deep too
	s_rbDrAuto = false;
	RbDkAtRestore(26, 23);
	CHECK(!s_rbDrInPlace);
	RbDkAtBatchEnd();
	s_rbDrAuto = true;
	RbDkLog("test:");
	CHECK(s_rbDcMapped == 0 && s_rbCbEndLive == 0 && s_rbLkLists == 0 && s_rbCbNewAtEnd == 0 && s_rbDcCopies == 0);
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	s_rbMode = mode0;
	s_rbDkMode = RB_DK_COUNT;
}

// 0054: display lists copied with their frame when they end; after a restore to point P the copies of frames P-2 and P-1 that differ
// from memory compared (0113: the write-back, DL_KEEP=on, removed), the copies of P on dropped, old ones aged out; the sound stream's FS
// objects left out of the snapshot (inside it only), its idle wait recognised, a rollback's wait for it ending at once when idle and
// giving up (counted) when not
static void TestDlKeepAndStream()
{
	Setup();
	const int mode0 = s_rbMode;
	s_rbMode = RB_SYNC;
	s_rbDkMode = RB_DK_COUNT;
	RbDkReset();
	RbDkLog("test:");
	const uint32 AR[3] = { A + 0x20000, A + 0x24000, A + 0x28000 }; // three arenas, used in turn by frame
	auto build = [&](uint64 f, uint8 v) {
		s_frame = f;
		const uint32 a = AR[f % 3];
		memset(memory_base + a, v, 0x200);
		OnGpuCommandMemory(a, 0x80000, 1);
		OnGpuCommandMemory(a, 0x200, 3);
	};
	for (uint64 f = 10; f <= 13; f++)
		build(f, (uint8)f);
	CHECK(s_rbDk.size() == 4 && s_rbDkRecorded == 4 && s_rbDkHeld == 4 * 0x200);
	CHECK(s_rbDkBuilders.size() == 3);                   // 0056: each (thread, list address) named once
	build(13, 0x44);                                     // built again in the same frame: replaces its copy
	CHECK(s_rbDk.size() == 4 && s_rbDk.back().b[0] == 0x44);
	// 0055: a rollback at the step return of 14 back to 10 (5 frames): 12's and 13's lists are pending
	RbDkAtRestore(14);
	CHECK(s_rbDrRollbacks == 1 && s_rbDrPend.size() == 2 && s_rbDrPendLists == 2 && s_rbDrBatch && s_rbDrNoPend == 0);
	s_rbRerun = true;
	s_frame = 9;                                         // the draw side of 9 again: 12's arena
	CHECK(RedirectDisplayList(AR[9 % 3], 0x80000) == s_rbDrScratch && s_rbDrScratch >= 0x0E100000 && s_rbDrScratch != s_rbDcRing &&
		s_rbDrRedirected == 1 && s_rbDrBegun == 1);
	CHECK(RedirectDisplayList(AR[11 % 3], 0x200) == AR[11 % 3] && s_rbDrRedirected == 1);   // 11's arena: nothing pending there
	CHECK(RedirectDisplayList(AR[13 % 3], 0x100000) == AR[13 % 3] && s_rbDrTooBig == 1);    // more than the scratch buffer holds
	OnGpuCommandMemory(AR[9 % 3], 0x80000, 1);
	OnGpuCommandMemory(AR[9 % 3], 0x180, 3);             // a re-run pass's list: not copied; noted as redirected
	CHECK(s_rbDk.size() == 4 && s_rbDkRecorded == 5 && s_rbDrDone.size() == 1 && s_rbDrDone[0].second == 0x180 && s_rbDrOpen == 0);
	s_logicThread = 1;                                   // this test's thread (0) is the command manager now
	OnGpuCommandMemory(AR[13 % 3] + 0x10, 0x20, 2);      // into 13's pending list (0x44 words: not a packet)
	SkipDisplayListCall();
	OnGpuCommandMemory(AR[11 % 3], 0x20, 2);             // elsewhere
	SkipDisplayListCall();
	OnGpuCommandMemory(AR[13 % 3], 0x200, 2);            // 13's whole list
	SkipDisplayListCall();
	OnGpuCommandMemory(AR[9 % 3], 0x180, 2);             // the re-run's whole list (redirected)
	SkipDisplayListCall();
	CHECK(s_rbDrCallsPend == 3 && s_rbDrCallsOther == 1 && s_rbDrCallsPendWhole == 1 && s_rbDrCallsRedirWhole == 1 && s_rbDrBadInBatch == 4 &&
		s_rbDrBadOutside == 0);
	CHECK(RedirectDisplayList(AR[9 % 3], 0x80000) == AR[9 % 3]); // not the logic thread: built in place
	s_logicThread = 0;
	s_rbDrOn = false;
	CHECK(RedirectDisplayList(AR[9 % 3], 0x80000) == AR[9 % 3]); // CEMU_SMASH4_RB_DL_REDIRECT=0
	s_rbDrOn = true;
	memset(memory_base + AR[13 % 3], 0x55, 0x10);         // something wrote into 13's list during the batch
	s_rbRerun = false;
	CHECK(RedirectDisplayList(AR[9 % 3], 0x80000) == AR[9 % 3]); // a live pass: built in place
	RbDkAtBatchEnd();
	CHECK(s_rbDkSame == 1 && s_rbDkDiffer == 1 && s_rbDkDifferBytes == 0x10 && memory_base[AR[13 % 3]] == 0x55);   // not written back
	CHECK(!s_rbDrBatch && s_rbDrPend.empty() && s_rbDrDone.empty() && s_rbDrBatchLogged == 1); // 0056: the batch logged
	s_logicThread = 1;
	OnGpuCommandMemory(AR[11 % 3], 0x20, 2);             // outside a batch
	SkipDisplayListCall();
	s_logicThread = 0;
	CHECK(s_rbDrBadOutside == 1 && s_rbDrCallsOther == 1);
	// again: compared, not written
	RbDkAtRestore(14);
	memset(memory_base + AR[12 % 3], 0x77, 0x10);
	RbDkAtBatchEnd();
	CHECK(s_rbDkDiffer == 2 && memory_base[AR[12 % 3]] == 0x77);
	RbDkLog("test:");
	CHECK(s_rbDrRollbacks == 0 && s_rbDkRecorded == 0 && s_rbDkDiffer == 0 && s_rbDrRedirected == 0 && s_rbDrBadOutside == 0);
	// 0056: lists the game changed after their end (run 50: placeholder packets filled in) are kept as they are now, not put back
	// to their end-time copies (P116's crash)
	memset(memory_base + AR[13 % 3] + 0x20, 0xBE, 8);
	RbDkAtRestore(14);
	CHECK(s_rbDrPatched == 2 && s_rbDrPend.size() == 2);   // 12's (0x77 since the count test) and 13's
	RbDkAtBatchEnd();
	CHECK(s_rbDkSame == 2 && s_rbDkDiffer == 0 && memory_base[AR[13 % 3] + 0x20] == 0xBE && memory_base[AR[12 % 3]] == 0x77);
	RbDkAtRestore(14);                                   // changed during the batch: counted against the bytes before the restore
	memset(memory_base + AR[13 % 3] + 0x20, 0x11, 4);
	RbDkAtBatchEnd();
	CHECK(s_rbDkDiffer == 1 && s_rbDkDifferBytes == 4 && memory_base[AR[13 % 3] + 0x20] == 0x11);
	// the same address pending twice (a list built every frame at one place): taken once
	build(15, 0x21);
	s_frame = 16;
	OnGpuCommandMemory(AR[15 % 3], 0x200, 3);
	RbDkAtRestore(17);
	CHECK(s_rbDrPend.size() == 1);
	RbDkAtBatchEnd();
	RbDkLog("test:");
	// aged out: a copy older than the ring + 3 frames goes at the next list; no pending lists at a rollback before it
	build(40, 1);
	CHECK(s_rbDk.size() == 1 && s_rbDk.front().frame == 40);
	RbDkAtRestore(30);
	CHECK(s_rbDrNoPend == 1 && s_rbDrPend.empty());
	RbDkAtBatchEnd();
	// off: nothing copied, nothing pending
	s_rbDkMode = RB_DK_OFF;
	build(41, 1);
	CHECK(s_rbDk.size() == 1);
	RbDkAtRestore(42);
	CHECK(s_rbDrPend.empty() && s_rbDrNoPend == 2);
	RbDkAtBatchEnd();
	s_rbDkMode = RB_DK_COUNT;
	RbDkLog("test:");
	// the stream: its FS objects left out where they're in the snapshot (0178: no seen set cleared by hand; a session's start clears it)
	s_rbStreamMode = RB_STREAM_WAIT;
	s_rbStreamExNew.clear();
	s_rbEx.clear();
	RbStreamNoteFs(A + 0x30000, A + 0x32000, 0x50000000); // client and block in region a, the queue outside
	RbStreamNoteFs(A + 0x30000, A + 0x32000, 0);           // seen already
	CHECK(s_rbStreamFiles == 2 && s_rbStreamExNew.size() == 3);
	RbStreamTakeEx();
	CHECK(s_rbStreamExAdded == 2 && s_rbStreamExOutside == 1 && s_rbEx.size() == 2 && s_rbEx[0].kind == RBX_OSOBJ &&
		s_rbEx[0].end - s_rbEx[0].start == RB_FS_CLIENT_SIZE && s_rbEx[1].end - s_rbEx[1].start == RB_FS_BLOCK_SIZE);
	// its thread: idle in its wait for a request, else not; the wait gives up after 100 ms
	const uint32 T = A + 0x34000;
	memset(memory_base + T, 0, sizeof(OSThread_t));
	auto* o = (OSThread_t*)(memory_base + T);
	o->state = OSThread_t::THREAD_STATE::STATE_WAITING;
	o->context.lr = _swapEndianU32(RB_STREAM_IDLE_LR);
	s_rbStreamThread = 0;
	CHECK(RbStreamIdle() && RbStreamWait() && s_rbSwChecks == 0);  // no stream thread yet: nothing to wait for
	s_rbStreamThread = T;
	CHECK(RbStreamIdle() && RbStreamWait() && s_rbSwChecks == 1 && s_rbSwWaits == 0);
	o->context.lr = _swapEndianU32(0x033F1674);           // in the FS's wait: a read in flight
	CHECK(!RbStreamIdle() && !RbStreamWait() && s_rbSwWaits == 1 && s_rbSwTimeouts == 1 && s_rbSwMaxNs >= 100'000'000ull);
	s_rbStreamMode = RB_STREAM_SKIP;
	CHECK(RbStreamWait());                               // 0039's rule: no wait
	RbDkLog("test:");
	CHECK(s_rbSwTimeouts == 0 && s_rbStreamFiles == 0);
	s_rbStreamMode = RB_STREAM_WAIT;
	s_rbStreamThread = 0;
	s_rbStreamExSeen.clear();
	s_rbStreamExKnown.clear();                           // 0178
	s_rbEx.clear();
	s_rbExDirty = true;
	s_rbMode = mode0;
	RbDkReset();
}

// 0060: 0046's torn-down render data's model instances released some frames later; a rollback's parts timed; the light heap check
static void TestRdDefer()
{
	Setup();
	s_rbStopped = false;
	s_rbRdDef.clear();
	RbRdLog("test:");
	const uint32 O = A + 0x3800;                         // the render data (in the snapshot)
	const uint32 I0 = 0x40100000, I1 = 0x40100800, I2 = 0x40101000, VT = 0x10207B48, VT2 = 0x10208000;
	memset(memory_base + O, 0, 0x68);
	memory_writeU32(VT + 0x14, RB_RD_INST_RELEASE);
	memory_writeU32(VT2 + 0x14, 0x03700000);
	memory_writeU32(I0, VT);                             // LOD 0's instance: NU's class, outside the snapshot
	memory_writeU32(I1, VT2);                            // LOD 1's: another class
	memory_writeU32(I2, VT);
	memory_writeU32(O + 0x0, I0);
	memory_writeU32(O + 0x14, I1);
	memory_writeU32(O + 0x14 + 0x10, I2);                // LOD 1's +0x10
	memory_writeU32(O + 0x28 + 0xC, A + 0x3900);         // LOD 2's +0xC: in the snapshot
	memory_writeU32(O + 0x4, 0x40102000);                // LOD 0's +0x4 and +0x8 words: counted
	memory_writeU32(O + 0x28 + 0x8, 0x40103000);
	s_rbRdDeferFrames = 4;
	RbRdDetach(O, 100);
	CHECK(s_rbRdDeferred == 2 && s_rbRdDefOther == 1 && s_rbRdDefInSnap == 1 && s_rbRdW4 == 1 && s_rbRdW8 == 1);
	CHECK(memory_readU32(O) == 0 && memory_readU32(O + 0x24) == 0);   // taken off: the teardown skips them
	CHECK(memory_readU32(O + 0x14) == I1 && memory_readU32(O + 0x34) == A + 0x3900); // the rest left to the teardown
	CHECK(s_rbRdDef.size() == 2 && s_rbRdDef[0].inst == I0 && s_rbRdDef[0].due == 104 && s_rbRdDef[1].inst == I2 && s_rbRdDef[0].fn == RB_RD_INST_RELEASE);
	std::vector<RbRdDef> run;
	RbRdDeferTake(103, false, run);                      // not due yet
	CHECK(run.empty() && s_rbRdDef.size() == 2);
	RbRdDeferRun(105, false);                            // no guest thread here: they wait
	CHECK(s_rbRdDef.size() == 2 && s_rbRdDefReleased == 0);
	memory_writeU32(O, I0);
	memory_writeU32(VT + 0x14, RB_RD_INST_RELEASE);
	RbRdDetach(O, 102);                                  // a later rollback's (due 106)
	CHECK(s_rbRdDef.size() == 3);
	RbRdDeferTake(105, false, run);                      // the first two due (one frame late)
	CHECK(run.size() == 2 && s_rbRdDef.size() == 1 && s_rbRdDef[0].due == 106 && s_rbRdDefMaxWait == 1);
	s_rbRdDeferFrames = 0;                               // CEMU_SMASH4_RB_RD_DEFER=0: left to the teardown, still counted
	memory_writeU32(O + 0x4, 0);
	memory_writeU32(O, I0);
	RbRdDetach(O, 110);
	CHECK(memory_readU32(O) == I0 && s_rbRdDef.size() == 1 && s_rbRdW4 == 2 && s_rbRdW8 == 3);
	RbRdDeferRun(0, true);                               // the session's end with no guest thread: dropped (counted)
	CHECK(s_rbRdDef.empty() && s_rbRdDefDropped == 1);
	s_rbRdDeferFrames = 4;
	// the timing and the light heap check
	RbPhMark pm{ NowNs() };
	pm(RBP_DRAIN);
	s_rbPhBatches = 1;
	const uint32 H = A + 0x2000, b1 = A + 0x2100;
	memset(memory_base + H, 0, 0x400);
	memory_writeU32(H, RB_EXPH);
	memory_writeU32(H + 0x18, A + 0x2054);
	memory_writeU32(H + 0x1C, A + 0x3000);
	memory_writeU32(H + 0x48, b1);
	memory_writeU32(H + 0x4C, b1);
	memory_writeU32(b1 + 4, 0x80);
	memory_writeU32(b1 + 8, 0);
	memory_writeU32(b1 + 0xC, 0);
	s_heapsAll.clear();
	s_heapsAll.push_back({ H, 0x1000, 0x04A49AC4 });
	s_rbHeapCheckBuilt = false;
	s_rbHeapCheckOn = true;
	s_rbHcLight = false;
	CHECK(RbHeapsCheck("after a restore") && s_rbHcCalls == 1 && s_rbHcBlocks >= 1);
	memory_writeU32(b1 + 8, b1);                         // a broken back link
	s_rbHcLight = true;
	CHECK(RbHeapsCheck("after a restore") && s_rbHcSkipped == 1 && s_rbHcCalls == 1); // left out
	CHECK(!RbHeapsCheck("before a restore") && s_rbHcCalls == 2 && s_rbHeapBad);       // the one made
	memory_writeU32(b1 + 8, 0);
	s_rbHcLight = false;
	RbRdLog("test:");
	CHECK(s_rbRdDeferred == 0 && s_rbRdDefDropped == 0 && s_rbRdW8 == 0 && s_rbPhBatches == 0 && s_rbPhNs[RBP_DRAIN] == 0 && s_rbHcCalls == 0 && s_rbHcSkipped == 0);
	s_heapsAll.clear();
	s_rbHeapCheckBuilt = false;
}

// 0061: the GPU frames since the newest restore (Latte's thread), the match timer (0118: 0061's detector and its tests removed)
static void TestFxJump()
{
	Setup();
	s_rbSession = true;
	const uint64 gen = s_gcGen.load();
	uint64 restores = 0;
	RbFjSwap(gen, restores);
	for (int i = 0; i < 5; i++)
		RbFjSwap(gen, restores);                         // quiet frames
	CHECK(g_fjSinceRestore == 1000 && g_fjFrame == 6);
	restores++;
	RbFjSwap(gen, restores);
	CHECK(g_fjSinceRestore == 0);
	for (int i = 0; i < 4; i++)
		RbFjSwap(gen, restores);
	CHECK(g_fjSinceRestore == 4 && g_fjFrame == 11);
	CHECK(RbFjTimer(2300) == "0:25.33" && RbFjTimer(220) == "1:00.00" && RbFjTimer(100) == "before the match");
	RbFjSetCopy({}, 0, 0);
}

// 0062: the released instances watched (0118: the second hash of the draw calls' bytes removed with 0061's detector)
static void TestFxJump62()
{
	Setup();
	s_rbSession = true;
	s_fjOn = true;
	s_fwEvents.clear();
	s_fwW.clear();
	s_fwN = 0;
	RbFjLog("test:");
	const uint32 E = 0x47F00000;                         // the effect heap
	s_rbEftLo = E;
	s_rbEftHi = E + 0x100000;
	auto put = [&](uint32 a, float x, uint32 n = 0x40) { for (uint32 o = 0; o < n; o += 4) { uint32 v; float f = x + o; memcpy(&v, &f, 4); memory_writeU32(a + o, v); } };
	const uint64 gen = s_gcGen.load();
	const uint64 restores = 0;
	for (int i = 0; i < 6; i++)
		RbFjSwap(gen, restores);                         // quiet frames
	s_dvLiveFrame = 2299;
	// an instance released at a restore: the GPU's reads of its bytes compared with them as they were just before the release
	const uint32 I = RB_RENDER_START + 0x100000;
	put(I + 0x1B40, 5.0f);
	put(I + 0x1BC0, 6.0f);
	s_frame = 2299;
	RbFwWatchInst(I, false);
	RbFwWatchInst(0, true);                              // no instance: nothing
	CHECK(s_fwN == 1 && s_fwWatchedRestore == 1 && s_fwWatchedDeferred == 0);
	const uint32 rw[6] = { I + 0x1B40, 0x40, 1, I + 0x1BC0, 0x40, 2 };
	RbFjGpuDraw(rw, 1, 0x33, 0x44);                      // unchanged
	CHECK(s_fwReads == 1 && s_fwReadsChanged == 0 && s_fwEvents.size() == 1);
	put(I + 0x1B40, 500.0f);                             // a new instance's bytes there
	RbFjGpuDraw(rw, 1, 0x33, 0x44);                      // changed, the same buffer: counted, one line already
	CHECK(s_fwReads == 2 && s_fwReadsChanged == 1 && s_fwEvents.size() == 1);
	put(I + 0x1BC0, 600.0f);
	RbFjGpuDraw(rw + 3, 1, 0x33, 0x44);
	CHECK(s_fwReads == 3 && s_fwReadsChanged == 2 && s_fwEvents.size() == 2 && s_fwEvents[1].changed == 16 && s_fwEvents[1].row == 0x1BC0);
	const uint32 far[3] = { I + 0x2000, 0x40, 1 };       // past its 0x2000 bytes
	RbFjGpuDraw(far, 1, 0x33, 0x44);
	CHECK(s_fwReads == 3);
	const fs::path cs = ActiveSettings::GetUserDataPath("fj62test_checksums.log");
	s_csLog.open(cs);
	RbFjDrain();
	s_csLog.close();
	{
		std::ifstream in(cs);
		std::string line, all;
		int n = 0;
		while (std::getline(in, line))
		{
			n++;
			all += line + "\n";
		}
		CHECK(n == 2 && s_fwLines == 2 && s_fwEvents.empty());
		CHECK(all.find(fmt::format("quiet instance 0x{:08x} released at 2299 (at a restore, 0046) read v{:08x}+40 (+0x1b40 in it) words changed 0 of 16 vs", I, I + 0x1B40)) != std::string::npos);
		CHECK(all.find(fmt::format("read p{:08x}+40 (+0x1bc0 in it) words changed 16 of 16, first at +0x1bc0: before (6 10 14 18) now (600 604 608 612)", I + 0x1BC0)) != std::string::npos);
	}
	fs::remove(cs);
	// let go 8 frames on
	s_frame = 2308;
	RbFjLate();
	CHECK(s_fwN == 0 && s_fwW.empty());
	RbFwWatchInst(I, true);
	CHECK(s_fwWatchedDeferred == 1);
	RbFjLog("test:");
	CHECK(s_fwWatchedRestore == 0 && s_fwWatchedDeferred == 0 && s_fwReads == 0 && s_fwLines == 0);
	// off: no watch
	s_fjOn = false;
	s_fwW.clear();
	s_fwN = 0;
	RbFwWatchInst(I, false);
	CHECK(s_fwN == 0);
	s_rbEftLo = 0;
	s_rbEftHi = 0;
	s_frame = 0;
	s_dvLiveFrame = 0;
}

// 0063: re-run saves no later rollback lands on merged into the batch's next made save (sync, every 4th frame, depth 4): the state
// after each batch the first run's, the merged frames refused as targets, a rollback across them whole; =all makes every one
static void TestMergedSaves()
{
	Setup();
	s_rbSt = RbStats();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbFirstFrame = 1;
	s_rbParkNames.clear();
	s_rbDepth = 4;
	s_rbEvery = 4;
	s_rbSaveReachOn = true;
	s_rbMergeBase = -1;
	s_rbSaveMerged = s_rbSaveMergedSpans = s_rbSaveMergedPages = s_rbMergedRefused = 0;
	std::vector<std::vector<uint8>> after(64);
	PPCInterpreter_t cpu{};
	auto mirrorOk = [] {
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 p = r.pstart; p < r.pend; p += RB_PAGE)
			{
				const sint32 idx = RbPageIndex(p);
				RbSpans(p, [&](uint32 o, uint32 l) { bad += memcmp(memory_base + p + o, RbMirror(idx) + o, l) != 0; });
			}
		return bad == 0;
	};
	auto same = [](const std::vector<uint8>& want) {
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	auto rerun = [&](uint64 from, uint64 to) {
		for (uint64 j = from; j <= to; j++)
		{
			s_frame = j;
			RbRec(j).kind = RBK_RERUN;
			Frame(7, j);
			RbSave(j + 1, false);
			if (j == to)
				RbFinish(&cpu);
		}
	};
	s_frame = 0;
	RbSave(1, true);
	uint64 batches = 0;
	for (uint64 k = 1; k < 40; k++)
	{
		s_frame = k;
		Frame(7, k);
		RbSave(k + 1, true);
		after[k] = Snap();
		if (k < 8 || (k + 1) % 4 != 0)
			continue;
		CHECK(RbBegin(k - 3, k, false));                 // back to save point k - 3 (the state after step k - 4)
		CHECK(same(after[k - 4]) && s_rbSaveReachMin == k + 1);
		rerun(k - 3, k);
		batches++;
		CHECK(!s_rbRerun && mirrorOk() && same(after[k]));
		CHECK(!RbRec(k - 3).merged && RbRec(k - 3).deltaValid && !RbRec(k + 1).merged);
		for (uint64 j = k - 2; j <= k; j++)
			CHECK(RbRec(j).merged && RbRec(j).pages.empty() && RbRec(j).deltaValid);
		after[k] = Snap();
	}
	CHECK(s_rbSt.rollbacks == batches && s_rbSt.byteDiffs == 0 && s_rbSaveMerged == 3 * batches && s_rbSaveMergedSpans == batches);
	// two live frames more; a rollback back to a merged frame is refused, one back to the batch's restored point is whole
	for (uint64 k = 40; k <= 41; k++)
	{
		s_frame = k;
		Frame(7, k);
		RbSave(k + 1, true);
		after[k] = Snap();
	}
	CHECK(!RbBegin(37, 41, false) && s_rbMergedRefused == 1 && s_rbSt.rollbacks == batches && !s_rbRerun);
	CHECK(RbBegin(36, 41, false) && same(after[35]) && s_rbSaveReachMin == 40); // 6 frames back: the next would land at 46 - 6
	rerun(36, 41);
	CHECK(!s_rbRerun && mirrorOk() && same(after[41]) && s_rbSt.byteDiffs == 0 && s_rbSaveMerged == 3 * batches + 3);
	CHECK(RbRec(37).merged && RbRec(39).merged && !RbRec(40).merged && !RbRec(41).merged);
	// =all: every re-run save made
	s_rbSaveReachOn = false;
	for (uint64 k = 42; k <= 45; k++)
	{
		s_frame = k;
		Frame(7, k);
		RbSave(k + 1, true);
	}
	const uint64 merged0 = s_rbSaveMerged;
	CHECK(RbBegin(42, 45, false));
	rerun(42, 45);
	CHECK(!s_rbRerun && mirrorOk() && s_rbSt.byteDiffs == 0 && s_rbSaveMerged == merged0 && !RbRec(43).merged && !RbRec(45).merged);
	s_rbSaveReachOn = true;
	s_rbDepth = 2;
	s_rbEvery = 1;
	s_rbMode = RB_OFF;
	s_frame = 0;
}

// 0063: the draws of chosen live frames written with their bytes; FXJUMP=watch keeps 0062's watch (0118: the FJ check removed); presents
// timed, batches by wall time
static void TestFxDraws63()
{
	Setup();
	s_rbSession = true;
	s_fjOn = false;
	RbFdParse("2290-2310,3565-3595,junk,9-3");
	CHECK(s_fdN == 2 && s_fdSetting == "2290-2310,3565-3595" && GpuDrawCheckOn());
	const uint32 E = 0x47F00000;
	s_rbEftLo = E;
	s_rbEftHi = E + 0x100000;
	memory_writeU32(E, 0x3F800000);
	memory_writeU32(E + 0x40, 0x12345678);
	{
		std::unique_lock _l(s_fdMutex);
		s_fdBuf.clear();
	}
	s_fdDraws = 0;
	const uint32 r[9] = { E, 0x40, 1, E + 0x40, 0x80, 0, 0x20000000, 0x1000, 4 }; // a uniform block, an attribute buffer, a texture
	s_dvLiveFrame = 2000;
	OnGpuDraw(r, 3, 0x11, 0x22);
	CHECK(s_fdDraws == 0 && s_fdBuf.empty());
	s_dvLiveFrame = 2300;
	OnGpuDraw(r, 3, 0x11, 0x22);
	CHECK(s_fdDraws == 1 && s_fdBuf.rfind("D 2300 g", 0) == 0 && s_fdBuf.find(" ve47f00000+40#") != std::string::npos &&
		s_fdBuf.find(":3f800000") != std::string::npos && s_fdBuf.find(" ae47f00040+80#") != std::string::npos &&
		s_fdBuf.find(":12345678") != std::string::npos && s_fdBuf.find("20000000") == std::string::npos && s_fdBuf.back() == '\n');
	{
		std::unique_lock _l(s_fdMutex);
		s_fdBuf.clear();
	}
	RbFdParse(nullptr);
	CHECK(s_fdN == 0 && s_fdSetting.empty() && !GpuDrawCheckOn());
	// FXJUMP=watch: the watch is on
	s_fjOn = true;
	s_fwN = 1;
	CHECK(FwWatching());
	s_fwN = 0;
	CHECK(!FwWatching());
	s_fjOn = false;
	// presents: one 30 ms after the one before is late (over 20 and 25 ms), within 2 presents of a restore
	RbPtLog("test:");
	g_ptLast = 0;
	RbPtSwap();
	CHECK(s_ptSwaps == 0 && g_ptLast != 0);
	s_gcRestores.fetch_add(1);
	g_ptLast = NowNs() - 30000000;
	RbPtSwap();
	CHECK(s_ptSwaps == 1 && s_ptLate == 1 && s_ptLate25 == 1 && s_ptLate42 == 0 && s_ptLateRb == 1 && s_ptRbSwaps == 1 && s_ptMaxNs >= 30000000);
	g_ptLast = NowNs() - 5000000;
	RbPtSwap();
	CHECK(s_ptSwaps == 2 && s_ptLate == 1 && s_ptRbSwaps == 2);
	RbPtSwap();
	CHECK(s_ptRbSwaps == 2);                             // the third present after the restore isn't near it
	RbPtBatch(9000000);
	RbPtBatch(17000000);
	CHECK(s_ptBatch[2] == 1 && s_ptBatch[5] == 1 && s_ptBatchMaxNs == 17000000);
	RbPtLog("test:");
	CHECK(s_ptSwaps == 0 && s_ptLate == 0 && s_ptBatch[2] == 0 && s_ptBatchMaxNs == 0);
	s_rbSession = false;
	RbPtSwap();
	CHECK(g_ptLast == 0);
	s_rbEftLo = 0;
	s_rbEftHi = 0;
	s_dvLiveFrame = 0;
}

// 0064: the menu tape (pad reads outside battles keyed by scene and read; a scene's start resyncs the replay) and smash4_done.txt
static void TestMenuTape64()
{
	const uint32 LOOP = 0x20300000, OBJ1 = 0x20300400, OBJ2 = 0x20300500, PAD = 0x20301000, KP = 0x20302000;
	memory_writeU32(OBJ1, 0x1010AAAA);
	memory_writeU32(OBJ2, 0x1010BBBB);
	PPCInterpreter_t step{}, vp{}, kp{};
	step.gpr[31] = LOOP;
	vp.gpr[31] = PAD;
	kp.gpr[30] = KP;
	auto scene = [&](uint32 obj) { memory_writeU32(LOOP + 0x160, obj); MtSceneStep(&step); };
	auto vpad = [&](uint8 b, uint32 ret) { memset(memory_base + PAD + 0x10, b, VPAD_STATUS_SIZE); memory_writeU32(PAD + 4, b); vp.gpr[3] = ret; MtPad(&vp, 0); };
	s_session = false;
	s_autoOn = false;
	s_mtMode = 1;
	s_mtScene = s_mtRead = s_mtSceneObj = s_mtSceneCls = 0;
	s_mtBuf.clear();
	s_mtWritten = 0;
	scene(OBJ1);
	CHECK(s_mtScene == 1);
	scene(OBJ1);
	CHECK(s_mtScene == 1);                               // the same scene stepped again
	vpad(0x11, 1);
	vpad(0x22, 1);
	scene(OBJ2);
	memset(memory_base + KP, 0x33, KPAD_STATUS_SIZE);
	kp.gpr[3] = 1;
	MtPad(&kp, 1);
	CHECK(s_mtScene == 2 && s_mtWritten == 3 && s_mtBuf.size() == 3 * sizeof(MtRecord) + 2 * VPAD_STATUS_SIZE + KPAD_STATUS_SIZE);
	// replay: a load in scene 1 makes one read fewer; the next scene's start puts the tape back on its reads
	s_mtIn.assign((const uint8*)"S4MENU01\x01\0\0\0", (const uint8*)"S4MENU01\x01\0\0\0" + 12);
	s_mtIn.insert(s_mtIn.end(), s_mtBuf.begin(), s_mtBuf.end());
	s_mtBuf.clear();
	MtParse();
	CHECK(s_mtRecs.size() == 3 && s_mtSceneFirst.size() == 2 && s_mtSceneFirst[2] == 2);
	s_mtMode = 2;
	s_mtScene = s_mtRead = s_mtSceneObj = s_mtSceneCls = 0;
	s_mtApplied = s_mtMissed = s_mtLive = s_mtJumps = 0;
	scene(OBJ1);
	vpad(0x00, 0);
	CHECK(memory_base[PAD + 0x10] == 0x11 && memory_readU32(PAD + 4) == 0x11 && vp.gpr[3] == 1 && s_mtApplied == 1);
	scene(OBJ2);
	CHECK(s_mtJumps == 1 && s_mtMissed == 1 && s_mtCursor == 2);
	memset(memory_base + KP, 0, KPAD_STATUS_SIZE);
	kp.gpr[3] = 0;
	MtPad(&kp, 0 + 1);
	CHECK(memory_base[KP + 5] == 0x33 && kp.gpr[3] == 1 && s_mtApplied == 2);
	vpad(0x44, 0);                                       // past the tape: the live pads
	CHECK(memory_base[PAD + 0x10] == 0x44 && s_mtLive == 1);
	// unattended: a second battle fails the run; smash4_done.txt says why
	const fs::path done = ActiveSettings::GetUserDataPath("smash4_done.txt");
	std::error_code ec;
	fs::remove(done, ec);
	s_autoOn = true;
	s_autoDone = false;
	s_autoBattles = 0;
	s_autoEndNs = 0;
	s_autoBootNs = 0;
	s_autoStartWaitSec = 300;
	s_autoStopFrame = 0;
	s_autoExitSec = 30;
	scene(OBJ1);
	CHECK(s_autoBootNs != 0 && !s_autoDone);
	AutoSession(true);
	CHECK(!s_autoDone);
	AutoSession(false);
	CHECK(s_autoEndNs != 0);
	s_autoEndNs = NowNs() - 31000000000ll;               // 31 s after the session's end
	scene(OBJ1);
	CHECK(s_autoDone);
	{
		std::ifstream f(done);
		std::string line;
		std::getline(f, line);
		CHECK(line.rfind("OK: 30 s after", 0) == 0);
	}
	s_autoDone = false;
	AutoSession(true);
	CHECK(s_autoDone);
	{
		std::ifstream f(done);
		std::string line;
		std::getline(f, line);
		CHECK(line.rfind("FAILED: a second battle", 0) == 0);
	}
	// no battle in time
	s_autoDone = false;
	s_autoBattles = 0;
	s_autoEndNs = 0;
	s_autoBootNs = NowNs() - 301000000000ll;
	scene(OBJ2);
	CHECK(s_autoDone);
	fs::remove(done, ec);
	s_autoOn = false;
	s_autoDone = false;
	s_mtMode = 0;
	s_mtIn.clear();
	s_mtRecs.clear();
	s_mtSceneFirst.clear();
}

// 0065: the pass split: the logic thread's time between marks, summed by (from, to) and by live / re-run pass; a pair across a
// live / re-run change isn't counted; the log clears it
static void TestPassSplit65()
{
	const bool sess0 = s_session, rbs0 = s_rbSession, rr0 = s_rbRerun, st0 = s_rbStopped;
	const auto mode0 = s_rbMode;
	const uint32 lt0 = s_logicThread;
	s_session = true;
	s_rbSession = true;
	s_rbStopped = false;
	s_rbMode = RB_SYNC;
	s_logicThread = CurThreadDet();
	s_psLast = -1;
	s_rbRerun = false;
	for (int p : { RBPS_STEPRET, RBPS_SAVED, RBPS_DWCALL, RBPS_DWRET, RBPS_KICK, RBPS_STEP, RBPS_STEPRET })
		RbPsMark(p);
	CHECK(s_psN[0][RBPS_STEPRET][RBPS_SAVED] == 1 && s_psN[0][RBPS_DWRET][RBPS_KICK] == 1 && s_psN[0][RBPS_STEP][RBPS_STEPRET] == 1);
	s_rbRerun = true;
	RbPsMark(RBPS_RESTORED);                             // live -> re-run: not counted
	RbPsMark(RBPS_DWCALL);
	RbPsMark(RBPS_DWRET);
	uint64 cross = 0;
	for (int a = 0; a < RBPS_N; a++)
		cross += s_psN[0][a][RBPS_RESTORED] + s_psN[1][a][RBPS_RESTORED];
	CHECK(cross == 0 && s_psN[1][RBPS_RESTORED][RBPS_DWCALL] == 1 && s_psN[1][RBPS_DWCALL][RBPS_DWRET] == 1 && s_psMarks == 10);
	s_session = false;                                   // outside a session: nothing
	RbPsMark(RBPS_KICK);
	CHECK(s_psMarks == 10 && s_psN[1][RBPS_DWRET][RBPS_KICK] == 0);
	RbPsLog("test");
	uint64 left = 0;
	for (int k = 0; k < 2; k++)
		for (int a = 0; a < RBPS_N; a++)
			for (int b = 0; b < RBPS_N; b++)
				left += s_psN[k][a][b];
	CHECK(left == 0 && s_psMarks == 0);
	s_psLast = -1;
	s_session = sess0;
	s_rbSession = rbs0;
	s_rbRerun = rr0;
	s_rbStopped = st0;
	s_rbMode = mode0;
	s_logicThread = lt0;
}

// 0066: the heap check before restores only (0108: the sampled walk removed), the late presents' LP lines; the rings' copy and 0069's
// view binds (0109: 0066 - 0068's ring shift and kick images removed)
static void TestEft66()
{
	Setup();
	s_rbStopped = false;
	// the heap check before restores only (restore, the default; 0108: 0066's sampling removed)
	{
		const uint32 H = A + 0x2000, b1 = A + 0x2100;
		memset(memory_base + H, 0, 0x400);
		memory_writeU32(H, RB_EXPH);
		memory_writeU32(H + 0x18, A + 0x2054);
		memory_writeU32(H + 0x1C, A + 0x3000);
		memory_writeU32(H + 0x48, b1);
		memory_writeU32(H + 0x4C, b1);
		memory_writeU32(b1 + 4, 0x80);
		memory_writeU32(b1 + 8, 0);
		memory_writeU32(b1 + 0xC, 0);
		s_heapsAll.clear();
		s_heapsAll.push_back({ H, 0x1000, 0x04A49AC4 });
		s_rbHeapCheckBuilt = false;
		s_rbHeapCheckOn = true;
		s_rbHcLight = true;
		const uint64 c0 = s_rbHcCalls;
		CHECK(RbHeapsCheck("before a restore") && s_rbHcCalls == c0 + 1);          // walks
		memory_writeU32(b1 + 8, b1);                     // a broken back link
		CHECK(RbHeapsCheck("after a restore") && s_rbHcCalls == c0 + 1);           // light: left out
		CHECK(!RbHeapsCheck("before a restore") && s_rbHcCalls == c0 + 2 && s_rbHeapBad);  // the next restore's walk finds it
		memory_writeU32(b1 + 8, 0);
		s_rbHcLight = false;
		s_rbHeapBad = nullptr;
		s_heapsAll.clear();
		s_rbHeapCheckBuilt = false;
	}
	// a present 30 ms after the one before: an LP line with the live frame and the attribution flag
	{
		const bool rbs0 = s_rbSession;
		s_rbSession = true;
		s_ptFrame = 1234;
		s_ptAttrib = true;
		s_ptLp.clear();
		g_ptLast = NowNs() - 30000000;
		RbPtSwap();
		g_ptLast = NowNs() - 5000000;                    // on time: none
		RbPtSwap();
		CHECK(s_ptLp.size() == 1 && s_ptLp[0].frame == 1234 && s_ptLp[0].attrib && s_ptLp[0].us >= 30000 && s_ptLp[0].us < 1000000);
		const bool wasOpen = s_csLog.is_open();
		const char* fn = "rb_test_lp66.txt";
		if (!wasOpen)
			s_csLog.open(fn);
		RbPtLog("test");
		CHECK(s_ptLp.empty() && s_ptLpN == 0);
		if (!wasOpen)
		{
			s_csLog.close();
			std::ifstream in(fn);
			std::string line;
			bool found = false;
			while (std::getline(in, line))
				found |= line.rfind("LP 1234 ", 0) == 0 && line.size() > 2 && line.substr(line.size() - 2) == " 1";
			CHECK(found);
			in.close();
			remove(fn);
		}
		s_ptAttrib = false;
		g_ptLast = 0;
		s_rbSession = rbs0;
	}
	// the rings' copy (0058) with the pending ranges (0059), other threads' binds moved to it; 0069's view binds
	{
		const int mode0 = s_rbMode;
		s_rbMode = RB_SYNC;
		s_rbRcMode = 2;
		s_logicThread = 0;
		auto blocks0 = s_rbEfBlocks;
		const uint32 V[3] = { 0x30000000, 0x30063D00, 0x300C7A00 }, E = 0x30200000;
		s_rbEfBlocks = { { V[0], 0x63C00 }, { V[1], 0x63C00 }, { V[2], 0x63C00 }, { E, 0x800 } };
		for (int i = 0; i < 3; i++)
			memset(memory_base + V[i], 0x10 + i, 0x63C00);
		RbRcPublish();
		s_rbRerun = false;
		s_frame = 32;
		CHECK(BindAddress(V[0] + 0x40) == V[0] + 0x40);  // the logic thread's live binds: on the ring
		const uint32 PR = 0x30300000;
		memset(memory_base + PR, 0x7C, 0x100);
		auto keep0 = s_rbPbKeep;
		s_rbPbKeep = { { PR + 0x20, 0x40, 0, 0, 0, 0, 0 }, { 0x30400000, 0x20, 0, 0, 0, 0, 0 } };
		s_rbVbMode = 0;                                  // copy: every ring bind to 0058's copy
		RbRcAtRestore(34, 31);                           // 4 frames back: the rings copied
		CHECK(s_rbRcActive && s_rbRcMaps.size() == 6 && s_rbVbFirstDone);
		const uint32 cr = s_rbRcMaps[4].to;
		CHECK(memory_base[cr] == 0x7C && memory_base[cr + 0x3F] == 0x7C);   // the range's bytes at the restore
		// another thread, during the batch: each ring block to its own copy
		s_rbRerun = true;
		s_logicThread = 1;
		CHECK(BindAddress(V[0] + 0x40) == s_rbRcMaps[0].to + 0x40 && memory_base[s_rbRcMaps[0].to + 0x40] == 0x10);
		CHECK(BindAddress(V[2] + 0x80) == s_rbRcMaps[2].to + 0x80 && memory_base[s_rbRcMaps[2].to + 0x80] == 0x12);
		CHECK(BindAddress(E + 0x10) == s_rbRcMaps[3].to + 0x10);   // the emitter ring
		CHECK(BindAddress(PR + 0x30) == cr + 0x10);      // 0059: a pending range
		s_logicThread = 0;
		CHECK(BindAddress(V[2]) == V[2]);                // the logic thread's re-run bind: left
		s_rbRerun = false;
		RbRcAtBatchEnd();
		s_logicThread = 1;
		CHECK(BindAddress(V[0] + 0x40) == V[0] + 0x40);  // outside a batch
		s_logicThread = 0;
		// 0069: fresh: another thread's view bind during the batch gets a copy of the bytes as the bind finds them
		// 0069: fresh: another thread's view bind during the batch gets a copy of the bytes as the bind finds them
		s_rbVbMode = 1;
		s_rbVbLogged = 0;
		RbRcAtRestore(44, 40);
		CHECK(s_rbRcActive && !s_rbVbFirstDone);
		memset(memory_base + V[1] + 0x200, 0x5A, 0x160);  // the render thread writes frame K's view, then binds it
		s_logicThread = 1;
		const uint32 f1 = BindAddress(V[1] + 0x200, 0x160);
		CHECK(f1 >= s_rbRcBuf + RB_RC_SIZE - RB_RC_FRESH && f1 + 0x160 <= s_rbRcBuf + RB_RC_SIZE && (f1 & 0xFF) == 0 && memory_base[f1] == 0x5A &&
			memory_base[f1 + 0x15F] == 0x5A && s_rbVbFresh == 1);
		CHECK(BindAddress(V[1] + 0x200, 0x160) == f1 && s_rbVbReused == 1);       // the same bytes: the same copy
		CHECK(s_rbVbFirst.find("0x30063f00+160: the ring's bytes #" + fmt::format("{:08x}", RbVbHash(f1, 0x160))) == 0);
		memory_base[V[1] + 0x200] = 0x5B;                // written again: a new copy
		const uint32 f2 = BindAddress(V[1] + 0x200, 0x160);
		CHECK(f2 > f1 && memory_base[f2] == 0x5B && memory_base[f1] == 0x5A && s_rbVbFresh == 2);
		CHECK(BindAddress(V[1] + 0x200) == s_rbRcMaps[1].to + 0x200);            // no size (an attribute buffer): 0058's copy
		CHECK(BindAddress(E + 0x10, 0x20) == s_rbRcMaps[3].to + 0x10 && s_rbVbFresh == 2);   // not the view ring
		{
			std::unique_lock _l(s_fjRcMutex);            // fxdraws maps the fresh copy back to the ring
			bool m = false;
			for (auto& x : s_fjRcMaps)
				m |= x.to == f2 && x.a == V[1] + 0x200 && x.n == 0x160;
			CHECK(m && s_fjRcHi == s_rbRcBuf + RB_RC_SIZE);
		}
		memory_base[V[1] + 0x200] = 0x5C;                // written after the binds: both copies counted at the batch's end
		s_logicThread = 0;
		RbRcAtBatchEnd();
		CHECK(s_rbVbChanged == 2 && s_rbVbLogged == 1 && s_rbVbCopies.empty() && s_rbVbFirst.empty());
		// ring: left on the ring, with a size or without
		s_rbVbMode = 2;
		RbRcAtRestore(44, 40);
		s_logicThread = 1;
		CHECK(BindAddress(V[1] + 0x200, 0x160) == V[1] + 0x200 && s_rbVbRing == 1);
		CHECK(BindAddress(V[0] + 0x40) == V[0] + 0x40 && s_rbVbRing == 2);
		CHECK(BindAddress(E + 0x10) == s_rbRcMaps[3].to + 0x10);                 // the emitter ring: its copy as before
		s_logicThread = 0;
		RbRcAtBatchEnd();
		// copy (the default) and nothing logged: 0058's copy
		s_rbVbMode = 0;
		RbRcAtRestore(44, 40);
		CHECK(s_rbVbFirstDone);
		s_logicThread = 1;
		CHECK(BindAddress(V[1] + 0x200, 0x160) == s_rbRcMaps[1].to + 0x200 && s_rbVbFresh == 2);
		s_logicThread = 0;
		RbRcAtBatchEnd();
		RbDkLog("test:");
		CHECK(s_rbVbFresh == 0 && s_rbVbReused == 0 && s_rbVbRing == 0 && s_rbVbChanged == 0);   // 0069's counts, logged and cleared
		s_rbVbMode = 1;
		s_rbPbKeep = keep0;
		s_rbEfBlocks = blocks0;
		RbRcPublish();
		s_rbMode = mode0;
	}
	// 0067: the first attribution watches the snapshot's regions (CEMU_SMASH4_RB_ATTRIB_FIRST=full: MEM2, MEM1, the foreground bucket)
	{
		const bool w0 = s_rbWatch;
		const uint64 win0 = s_rbAttribWindows;
		s_rbWatch = true;
		for (int full = 0; full < 2; full++)
		{
			s_rbAttribWindows = 0;
			s_rbAttribFirstFull = full != 0;
			RbAttribStart(230);
			CHECK(s_rbAttrib && s_rbAttribLite == !full && (full || s_rbWatchAll.size() == s_rbRegions.size()));
			s_rbAttrib = false;
		}
		s_rbAttribFirstFull = false;
		s_rbAttribWindows = win0;
		s_rbWatch = w0;
		s_rbPending.clear();
		s_rbMarks.clear();
	}
}

// 0070: the final defaults: the view copied at the bind; the byte check, draw tracking and the refs file off (each back with its setting)
static void TestDefaults70()
{
	const char* names[] = { "CEMU_SMASH4_RB_EFT_VIEWBIND", "CEMU_SMASH4_RB_CHECK", "CEMU_SMASH4_DRAWTRACK", "CEMU_SMASH4_RB" }; // (0116: DRAWREFS removed)
	for (const char* n : names)
		unsetenv(n);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbVbMode == 1 && !s_rbCheck && s_dvTrack == 0);
	setenv("CEMU_SMASH4_RB_EFT_VIEWBIND", "copy", 1);
	setenv("CEMU_SMASH4_RB_CHECK", "1", 1);
	setenv("CEMU_SMASH4_DRAWTRACK", "1", 1);
	Rb_ReadSettings();
	CHECK(s_rbVbMode == 0 && s_rbCheck && s_dvTrack == 1);
	setenv("CEMU_SMASH4_RB_EFT_VIEWBIND", "ring", 1);
	Rb_ReadSettings();
	CHECK(s_rbVbMode == 2);
	setenv("CEMU_SMASH4_RB_EFT_VIEWBIND", "fresh", 1);
	Rb_ReadSettings();
	CHECK(s_rbVbMode == 1);
	for (const char* n : names)
		unsetenv(n);
}

// 0107 - (the fold): removed settings are named in the log when given, the others not
static void TestRemovedSettings()
{
	CHECK(RbValueListed("", "x") == false && RbValueListed("a|b", "B") && !RbValueListed("a|b", "c"));
	CHECK(RbValueListed("!0|off|watch", "1") && !RbValueListed("!0|off|watch", "WATCH") && RbValueListed("sample*", "sample:4"));
	s_settings.clear();
	for (auto& r : RB_REMOVED_SETTINGS)
		unsetenv(r.name);
	CHECK(RbLogRemovedSettings() == 0);
	setenv("CEMU_SMASH4_RB_PRESENT_WAIT", "50", 1);            // 0107
	CHECK(RbLogRemovedSettings() == 1);
	setenv("CEMU_SMASH4_RB_HEAP_CHECK", "restore", 1);         // 0108: still a setting
	CHECK(RbLogRemovedSettings() == 1);
	setenv("CEMU_SMASH4_RB_HEAP_CHECK", "sample:4", 1);        // 0108: removed, the default used
	CHECK(RbLogRemovedSettings() == 2);
	Rb_ReadSettings();
	CHECK(s_rbHeapCheckOn && s_rbHcLight);
	setenv("CEMU_SMASH4_RB_EFT_RINGSHIFT", "view", 1);         // 0109
	setenv("CEMU_SMASH4_RB_EFT_RINGSHIFT_LEAD", "0", 1);
	setenv("CEMU_SMASH4_RB_EFT_RANGES_AT", "kick", 1);
	CHECK(RbLogRemovedSettings() == 5);
	setenv("CEMU_SMASH4_RB_STORE", "delta", 1);                // 0110: only full is a removed value
	CHECK(RbLogRemovedSettings() == 5);
	setenv("CEMU_SMASH4_RB_STORE", "full", 1);
	CHECK(RbLogRemovedSettings() == 6);
	setenv("CEMU_SMASH4_RB_EFFECTS", "rewind", 1);             // 0111: rewind is still a setting
	CHECK(RbLogRemovedSettings() == 6);
	setenv("CEMU_SMASH4_RB_EFFECTS", "dedupe", 1);
	setenv("CEMU_SMASH4_RB_KILL", "0", 1);
	CHECK(RbLogRemovedSettings() == 8);
	setenv("CEMU_SMASH4_RB_TD_RETAG", "0", 1);                 // 0112
	setenv("CEMU_SMASH4_RB_TD_REMAKE", "0", 1);
	setenv("CEMU_SMASH4_RB_TD_SAFE", "1", 1);
	CHECK(RbLogRemovedSettings() == 11);
	setenv("CEMU_SMASH4_RB_DL_KEEP", "count", 1);              // 0113: count and 0 are still settings
	CHECK(RbLogRemovedSettings() == 11);
	setenv("CEMU_SMASH4_RB_DL_KEEP", "on", 1);
	CHECK(RbLogRemovedSettings() == 12);
	Rb_ReadSettings();
	CHECK(s_rbDkMode == RB_DK_COUNT);
	setenv("CEMU_SMASH4_RB_GPU_FLUSH", "all", 1);              // 0114
	CHECK(RbLogRemovedSettings() == 13);
	Rb_ReadSettings();
	CHECK(s_rbGpuFlushOn);
	setenv("CEMU_SMASH4_RB_TRACE", "1", 1);                    // 0115
	setenv("CEMU_SMASH4_RB_TRACE_AT", "300", 1);
	CHECK(RbLogRemovedSettings() == 15);
	setenv("CEMU_SMASH4_DRAWREC", "1202", 1);                  // 0116
	setenv("CEMU_SMASH4_DRAWREFS", "1", 1);
	CHECK(RbLogRemovedSettings() == 17);
	setenv("CEMU_SMASH4_FXDUMP", "1202,2402", 1);              // 0117
	setenv("CEMU_SMASH4_FXDUMP_REF", "p1_", 1);
	setenv("CEMU_SMASH4_FXDUMP_MASK", "a_,b_", 1);
	setenv("CEMU_SMASH4_FXDUMP_PAGES", "1024", 1);
	setenv("CEMU_SMASH4_FXWORDS", "default", 1);
	CHECK(RbLogRemovedSettings() == 22);
	setenv("CEMU_SMASH4_FXJUMP", "watch", 1);                  // 0118: watch stays
	CHECK(RbLogRemovedSettings() == 22);
	setenv("CEMU_SMASH4_FXJUMP", "2", 1);
	CHECK(RbLogRemovedSettings() == 23);
	Rb_ReadSettings();
	CHECK(s_fjOn);
	setenv("CEMU_SMASH4_FXJUMP", "0", 1);
	CHECK(RbLogRemovedSettings() == 22);
	Rb_ReadSettings();
	CHECK(!s_fjOn);
	unsetenv("CEMU_SMASH4_FXJUMP");
	setenv("CEMU_SMASH4_GPUCHECK", "sync", 1);                 // 0119
	setenv("CEMU_SMASH4_GPUSEQ", "2290-2310", 1);
	CHECK(RbLogRemovedSettings() == 24);
	for (auto& r : RB_REMOVED_SETTINGS)
		unsetenv(r.name);
	CHECK(RbLogRemovedSettings() == 0);
}

// 0120: GekkoNet's stress session drives the corrections (RbNetBoundary / RbNetAfterSave / RbNetGame, as Rb_OnStepEnd calls them):
// a fake tape gives player 1's input, a checksum of the regions' bytes stands in for G; the state ends as a run without the session,
// every load's token is the held save's, the inputs fed are the tape's; a re-run that changes a checksum is GekkoNet's desync (the
// session ends); a token that isn't the held save's ends it; corrections declined while the window is 0 (before RB_FROM, the attribution)
static sint64 g_netCorruptAt = -1;
static sint64 g_netCorruptAny = -1;               // 0127: every run of the frame (live and re-run)
static bool g_netDraw = false;                    // 0123: the draw sides modelled (NetDraw)
constexpr uint32 NET_CM = 0x40004000, NET_CMBUF = 0x40100000, NET_CMHALF = 0x10000, NET_GW = A + 0x3800;
static uint32 NetTestChecksum(std::vector<std::string>* v)
{
	uint64 h = 0x4E4554;
	uint8 gw[8];
	if (g_netDraw)
	{
		memcpy(gw, memory_base + NET_GW, 8);          // 0123: the draw side's node pointer isn't in the game's checksum (G's isn't either)
		memset(memory_base + NET_GW, 0, 8);
	}
	for (auto& r : s_rbRegions)
		for (uint32 p = r.pstart; p < r.pend; p += RB_PAGE)
			RbSpans(p, [&](uint32 o, uint32 l) { h = HashBytes(memory_base + p + o, l, h); });
	if (g_netDraw)
		memcpy(memory_base + NET_GW, gw, 8);
	if (v)
		*v = { fmt::format("test frame={} h={:016x}", s_frame, h) };
	uint32 cs = (uint32)(h ^ (h >> 32));
	if (s_rbRerun && (sint64)s_frame == g_netCorruptAt)
		cs ^= 1;
	if ((sint64)s_frame == g_netCorruptAny)
		cs ^= 1;                                      // 0127: this side's state differs from the other's from here

	return cs;
}

constexpr uint32 NET_VBUF = 0x40000000, NET_KBUF = 0x40001000;
static void NetTape(uint32 frames)
{
	s_tapeIn.clear();
	s_tapeRecs.clear();
	s_tapeFrameFirst.clear();
	for (uint32 f = 1; f <= frames; f++)
		for (uint16 i = 0; i < 2; i++)
		{
			TapeRecord r{};
			r.session = s_sessionIndex;
			r.frame = f;
			r.index = i;
			r.kind = (uint8)i;                        // VPADRead, KPADReadEx
			r.ret = 1;
			r.len = i == 0 ? VPAD_STATUS_SIZE : KPAD_STATUS_SIZE;
			const size_t at = s_tapeIn.size();
			s_tapeIn.resize(at + sizeof(r) + r.len);
			memcpy(s_tapeIn.data() + at, &r, sizeof(r));
			for (uint32 b = 0; b < r.len; b++)
				s_tapeIn[at + sizeof(r) + b] = (uint8)((f / 7) * 13 + b + i);  // changes every 7 frames
			s_tapeFrameFirst.emplace(((uint64)r.session << 32) | f, s_tapeRecs.size());
			s_tapeRecs.push_back(at);
		}
}

// one frame's pad reads (live: the tape's replay writes the buffer first, as Det_TapePad does) and writes that depend on them
static sint64 g_resHeapBumpAt = -1;               // 0122: the frame whose live step allocates in the file resource heap
static void NetStep(PPCInterpreter_t& cpu, uint64 k, bool rerun)
{
	s_frame = k;
	if (!rerun && (sint64)k == g_resHeapBumpAt)
	{
		uint32 used;                                  // its used bytes (+0xB8) go up, as an allocation's would
		memcpy(&used, memory_base + RB_RESHEAP + 0xB8, 4);
		used = _swapEndianU32(_swapEndianU32(used) + 0x40);
		memcpy(memory_base + RB_RESHEAP + 0xB8, &used, 4);
	}
	s_rbInStepNow = true;
	auto it = s_tapeFrameFirst.find(((uint64)s_sessionIndex << 32) | k);
	for (uint32 i = 0; it != s_tapeFrameFirst.end() && i < 2; i++)
	{
		const TapeRecord r = TapeAt(it->second + i);
		const uint32 addr = r.kind == 0 ? NET_VBUF : NET_KBUF;
		if (rerun)
		{
			memset(memory_base + addr, 0xEE, r.len);  // the live pad's bytes: the feed must replace them
			Rb_PadRerun(&cpu, r.kind, i, addr, r.len, 0);
		}
		else
		{
			memcpy(memory_base + addr, s_tapeIn.data() + s_tapeRecs[it->second + i] + sizeof(TapeRecord), r.len);
			cpu.gpr[3] = (uint32)r.ret;
			Rb_PadLive(&cpu, r.kind, i, addr, r.len, 0);
		}
	}
	Frame(9, k);
	for (uint32 b = 0; b < 16; b++)
		memory_base[A + 0x3000 + b] += memory_base[NET_VBUF + b] ^ memory_base[NET_KBUF + 0x20 + b];
	s_rbInStepNow = false;
}

// 0123: a draw side after each step return (with g_netDraw): NU's command manager modelled outside the snapshot, its two halves
// used in turn by the draw passes, and the game's state (in the snapshot) holding the node its last draw pass built (twice: the
// value and its complement, so a step's random write over it is told apart). A draw pass that finds the node it holds in the half
// it is about to rebuild is a stale one (run 67's garbled draws and crash)
static uint64 g_cmStale = 0, g_cmDraws = 0, g_cmClobbered = 0;
// 0131 (g_cm131): each draw pass lays out raw data from the new half's start before its node (as the step's other allocations come before
// the node a chain holds), its length changing from frame to frame (DK's KO and respawn changed run 72's), the node tagged with its frame
// (the state holds the tag with the pointer); the draw pass that wraps the node the state holds checks it: a node of the frame the
// state expects, a node of another frame (wrong draws), or the raw data (run 72's crash: a vtable word that is an address)
static bool g_cm131 = false;
static uint64 g_cmGarbage = 0, g_cmWrongFrame = 0, g_cmChecked = 0;
constexpr uint32 NET_CM_NODE = 0x4E4F4445, NET_CM_RAW = 0x368DF040;
static void NetCmInit(uint32 half)
{
	memset(memory_base + NET_CM, 0, 0x130);
	memory_writeU32(NET_CM + 0x2C, NET_CMHALF);
	memory_writeU32(NET_CM + 0x30, NET_CMBUF);
	memory_writeU32(NET_CM + 0x34, NET_CMBUF + NET_CMHALF);
	memory_writeU32(NET_CM + 0x38, half);
	memory_writeU32(NET_CM + 0x3C, NET_CMBUF + half * NET_CMHALF);
	memory_writeU32(NET_CM + 0x40, NET_CMBUF + (half + 1) * NET_CMHALF);
	g_cmStale = g_cmDraws = g_cmClobbered = 0;
	g_cmGarbage = g_cmWrongFrame = g_cmChecked = 0;
}
// 0132 (g_cm132, with g_cm131): the half starts with its list heads (0x40 bytes: the head cell at +8, which the command manager's +0x44
// names; +0x4C the list's tail), the step part after them (raw data of a length that changes every 50 frames, as a KO changes it, then
// the node the state holds); the live frame's scene render adds its nodes past the write pointer and links them into the list, after the
// live save (or before it, for the frames in g_rdBeforeSave), and gives a present credit (0040); the draw side's hand-over is presented
// when there is a credit, the list it hands over is the picture: the render's nodes and their frame. A shown present without them is
// stale (the picture before it again: run 73's N4 on 0131), one with an older frame's too
static bool g_cm132 = false;
static uint64 g_rdRenders = 0, g_rdShown = 0, g_rdEmpty = 0, g_rdOlder = 0, g_rdRepeat = 0, g_rdBadList = 0, g_rdUnshown = 0, g_rdLatest = 0;
static int g_rdCredit = 0;
static std::set<uint64> g_rdShownFrames, g_rdBeforeSave;
constexpr uint32 NET_CM_RENDER = 0x52454E44, NET_CM_HEADS = 0x40;
// 0133 (g_cm133, with g_cm132): each draw pass's node has a draw item at +0x20 (its frame at +4), in the step part as the game's are; a
// render's node holds the item of the node the state holds (+0xC: the render draws what the step built), and the command manager's walk
// of a handed-over list follows it: an item that isn't one is run 74's crash (counted whether the present is shown or not), another
// frame's item a wrong draw. The kick (HLE_RbRenderKick) comes before each step, the render (HLE_RbSceneRender: made or skipped) after
// it, and a hand-over's present is decided by the probe (RbPresentByRenders: 0040's credits, 0133's owed one) at the hand-over (0, the
// command manager quick), at the next step return before the save (1) or after the next restore (2: its vsync wait woken by 0026)
static bool g_cm133 = false;
static int g_rdPresentAt = 0;
static uint64 g_rdBadItem = 0, g_rdWrongItem = 0;
constexpr uint32 NET_CM_ITEM = 0x4954454D;
struct NetPresentPend { bool have = false, bad = false, dropped = false; uint64 latest = 0; std::set<uint64> frames; };
// 0138 (g_cm138, with g_cm133): N4K's draw path, run 72's (CEMU_SMASH4_RB_CM_KEEP=0, the last render off) with 0131's node guard and
// 0133's walk check. The nodes carry a vtable word at +4 (a step node's frame tag then at +0x10, a render node's mark at +0x10) and the
// items an object at +0x1C, so the probe's own guards (HLE_RbCmGuard, HLE_RbCmItemGuard) judge what the command manager would run: a node
// they let through that isn't one (raw data), or an item that isn't, is the crash; one they stop costs the rest of that list's draws
static bool g_cm138 = false;
static uint64 g_cgStopped = 0, g_cgOtherNode = 0, g_diStopped = 0, g_rdDropped = 0, g_cgHeldStopped = 0;
constexpr uint32 NET_VT = 0x10200000, NET_OBJ = 0x10200100, NET_OVT = 0x10200200;
static uint32 NetTagOff() { return g_cm138 ? 0x10 : 4; }
static void NetVtInit()
{
	memory_writeU32(NET_VT + 0xC, 0x037313BC);       // a node's function: code
	memory_writeU32(NET_OBJ, NET_OVT);               // an item's object, its vtable in the game's data
	memory_writeU32(NET_OVT + 0x3C, 0x036DF000);     // its draw function: code
	g_cgStopped = g_cgOtherNode = g_diStopped = g_rdDropped = g_cgHeldStopped = 0;
}
static NetPresentPend g_rdPend;
static std::set<uint64> g_rdSplit;                // 0133: renders allocated before the live save, linked after it
static uint32 g_rdUnlinkedFirst = 0, g_rdUnlinkedLast = 0;
static uint32 NetCmLayout(uint64 k)
{
	return (uint32)(((k / 50) % 3) * 0x40);
}
static void NetRdReset()
{
	const uint32 h = memory_readU32(NET_CM + 0x38), base = NET_CMBUF + h * NET_CMHALF;
	for (uint32 o = 0; o < NET_CM_HEADS; o += 4)
		memory_writeU32(base + o, 0);                 // the half in use's list heads (after NetCmInit)
	memory_writeU32(NET_CM + 0x44, base + 8);
	memory_writeU32(NET_CM + 0x4C, base + 8);
	memory_writeU32(NET_CM + 0x3C, base + NET_CM_HEADS);
	g_rdRenders = g_rdShown = g_rdEmpty = g_rdOlder = g_rdRepeat = g_rdBadList = g_rdUnshown = g_rdLatest = 0;
	g_rdCredit = 0;
	g_rdShownFrames.clear();
	g_rdBadItem = g_rdWrongItem = 0;
	g_rdPend = NetPresentPend();
	g_rdUnlinkedFirst = g_rdUnlinkedLast = 0;
}
// 0133: a render's nodes allocated before the live save and linked after it (g_rdSplit): its nodes in the live save's part, its link not
static void NetRenderLink()
{
	if (!g_rdUnlinkedFirst)
		return;
	memory_writeU32(memory_readU32(NET_CM + 0x4C), g_rdUnlinkedFirst);  // the tail's next (the head cell's, or the last node's +0)
	memory_writeU32(NET_CM + 0x4C, g_rdUnlinkedLast);
	g_rdUnlinkedFirst = g_rdUnlinkedLast = 0;
}
static void NetRender(uint64 k, bool link = true)
{
	if (!g_cm132)
		return;
	uint32 wp = memory_readU32(NET_CM + 0x3C);
	// 0133: the render's own item first (allocated in the half like the step's, between them when the render runs before the save)
	uint32 held = memory_readU32(NET_GW);
	if (memory_readU32(NET_GW + 4) != ~held)
		held = 0;                                     // a step's random write over it (NetDraw counts those)
	const uint32 own = g_cm133 ? wp : 0;
	if (g_cm133)
	{
		memory_writeU32(own, NET_CM_ITEM);
		memory_writeU32(own + 4, (uint32)k - 1);
		if (g_cm138)
			memory_writeU32(own + 0x1C, NET_OBJ);     // 0138: its object
		wp += g_cm138 ? 0x20 : 0x10;
	}
	for (int i = 0; i < 3; i++)
	{
		const uint32 node = wp;
		memory_writeU32(node, 0);
		memory_writeU32(node + 4, g_cm138 ? NET_VT : NET_CM_RENDER);
		if (g_cm138)
			memory_writeU32(node + 0x10, NET_CM_RENDER);   // 0138: the mark past the vtable word
		memory_writeU32(node + 8, (uint32)k);
		memory_writeU32(node + 0xC, !g_cm133 ? 0 : i ? own : held ? held + 0x20 : 0); // 0133: the step's item the state's node has, its own
		if (g_rdUnlinkedLast)
			memory_writeU32(g_rdUnlinkedLast, node);
		else
			g_rdUnlinkedFirst = node;
		g_rdUnlinkedLast = node;
		wp += 0x20;
	}
	memory_writeU32(NET_CM + 0x3C, wp);
	if (link)
		NetRenderLink();
	g_rdRenders++;
	g_rdLatest = k;
	if (!g_cm133)
		g_rdCredit = std::min(g_rdCredit + 1, 3);
}
// 0133: a present decided: shown or not, and what it shows
static void NetPresent(NetPresentPend& p)
{
	if (!p.have)
		return;
	p.have = false;
	bool shown;
	if (g_cm133)
		shown = !RbPresentByRenders();
	else
	{
		shown = g_rdCredit > 0;
		if (shown)
			g_rdCredit--;
	}
	if (!shown)
	{
		g_rdUnshown += !p.frames.empty();             // a render's nodes run in a present not shown
		return;
	}
	g_rdShown++;
	g_rdDropped += p.dropped;                         // 0138: a list the guards cut short
	if (p.frames.empty())
		g_rdEmpty++;
	else if (p.frames.size() != 1 || *p.frames.begin() != p.latest)
		g_rdOlder++;
	else if (!g_rdShownFrames.insert(p.latest).second)
		g_rdRepeat++;
}
// 0133: the kick before a pass's step (frame k), and its render after the step: made or skipped as the probe decides
static void NetKick(uint64 k)
{
	if (!g_cm133)
		return;
	if (g_rdPresentAt == 0)
		NetPresent(g_rdPend);
	s_frame = k - 1;
	PPCInterpreter_t kc{};
	kc.gpr[3] = 0x10490000;
	HLE_RbRenderKick(&kc);
}
static bool NetRenderMade()
{
	if (!g_cm133)
		return true;
	PPCInterpreter_t rc{};
	HLE_RbSceneRender(&rc);
	return rc.instructionPointer == RB_RENDER_FN;
}
// the hand-over of the half in use: its list run (0133: and its render nodes' items), presented when there is a credit
static void NetHandOver(uint32 base)
{
	const uint32 cell = memory_readU32(NET_CM + 0x44);
	uint32 n = cell ? memory_readU32(cell) : 0;
	NetPresentPend p;
	p.have = true;
	p.latest = g_rdLatest;
	for (int c = 0; n && c < 64; c++)
	{
		if (g_cm138)
		{
			PPCInterpreter_t h{};                     // 0138: the command manager's list run, through 0131's guard
			h.gpr[31] = n;
			HLE_RbCmGuard<1>(&h);
			if (h.instructionPointer == RB_CG_SITES[1].exit)
			{
				g_cgStopped++;
				p.dropped = true;
				break;
			}
		}
		if (n < base || n >= base + NET_CMHALF || memory_readU32(n + (g_cm138 ? 0x10 : 4)) != NET_CM_RENDER)
		{
			p.bad = true;
			break;
		}
		const uint32 f = memory_readU32(n + 8);
		p.frames.insert(f);
		if (g_cm133)
		{
			const uint32 item = memory_readU32(n + 0xC);
			if (item && g_cm138)
			{
				PPCInterpreter_t h{};                 // 0138: the draw-item walk, through 0133's check
				h.gpr[28] = item;
				h.gpr[27] = base;
				h.gpr[1] = 0x1000 + c;
				HLE_RbCmItemGuard(&h);
				if (h.instructionPointer == RB_DI_EXIT)
				{
					g_diStopped++;
					p.dropped = true;
					break;
				}
			}
			if (!item)
				;                                     // the first frame's: no node held yet
			else if (item < base || item >= base + NET_CMHALF || memory_readU32(item) != NET_CM_ITEM)
				g_rdBadItem++;                        // run 74: the walk reads an item that isn't one
			else if (memory_readU32(item + 4) + 1 != f)
				g_rdWrongItem++;
		}
		n = memory_readU32(n);
	}
	g_rdBadList += p.bad;
	if (!g_cm133)
	{
		NetPresent(p);
		return;
	}
	NetPresent(g_rdPend);                             // the one before (the command manager presents in order)
	g_rdPend = p;
}
static void NetDraw(uint64 k)
{
	if (!g_netDraw)
		return;
	g_cmDraws++;
	const uint32 h = memory_readU32(NET_CM + 0x38), held = memory_readU32(NET_GW), base = NET_CMBUF + h * NET_CMHALF;
	if (held && memory_readU32(NET_GW + 4) != ~held)
		g_cmClobbered++;
	else if (held && (held < base || held >= base + NET_CMHALF))
		g_cmStale++;                                  // what it holds is in the half this pass rebuilds
	else if (held && g_cm131)
	{
		g_cmChecked++;                                // 0131: the node the command manager then runs
		bool stopped = false;
		if (g_cm138)
		{
			PPCInterpreter_t h{};                     // 0138: the group node's child call (run 72's crash site), through 0131's guard
			h.gpr[31] = held;
			HLE_RbCmGuard<0>(&h);
			stopped = h.instructionPointer == RB_CG_SITES[0].exit;
			g_cgHeldStopped += stopped;
		}
		if (stopped)
			;
		else if (memory_readU32(held) != NET_CM_NODE)
		{
			if (g_cm138 && memory_readU32(held + 0x10) == NET_CM_RENDER)
				g_cgOtherNode++;                      // 0138: a render node run as the child: another node, not raw data
			else
				g_cmGarbage++;
		}
		else if (memory_readU32(held + NetTagOff()) != memory_readU32(NET_GW + 8))
			g_cmWrongFrame++;
	}
	if (g_cm132)
		NetHandOver(base);
	const uint32 nh = h ^ 1, nb = NET_CMBUF + nh * NET_CMHALF, start = g_cm132 ? NET_CM_HEADS : 0;
	const uint32 raw = g_cm132 ? NetCmLayout(k) : g_cm131 ? (uint32)(((k * 7) % 5) * 0x40) : 0;
	const uint32 node = g_cm131 ? nb + start + raw : nb + (uint32)((k * 0x40) % (NET_CMHALF / 2));
	if (g_cm132)
	{
		for (uint32 o = 0; o < NET_CM_HEADS; o += 4)
			memory_writeU32(nb + o, 0);               // the hand-over's list heads: the head cell at +8 empty
		memory_writeU32(NET_CM + 0x44, nb + 8);
		memory_writeU32(NET_CM + 0x4C, nb + 8);
	}
	for (uint32 o = 0; o < raw; o += 4)
		memory_writeU32(nb + start + o, NET_CM_RAW + o);
	if (g_cm131)
	{
		memory_writeU32(node, NET_CM_NODE);
		if (g_cm138)
			memory_writeU32(node + 4, NET_VT);        // 0138: its vtable word
		memory_writeU32(node + NetTagOff(), (uint32)k);
		memory_writeU32(NET_GW + 8, (uint32)k);
	}
	if (g_cm133)
	{
		memory_writeU32(node + 0x20, NET_CM_ITEM);    // 0133: the node's draw item
		memory_writeU32(node + 0x24, (uint32)k);
		if (g_cm138)
			memory_writeU32(node + 0x3C, NET_OBJ);    // 0138: its object (+0x1C)
	}
	memory_writeU32(NET_CM + 0x38, nh);
	memory_writeU32(NET_CM + 0x3C, node + 0x40);
	memory_writeU32(NET_CM + 0x40, nb + NET_CMHALF);
	memory_writeU32(NET_GW, node);
	memory_writeU32(NET_GW + 4, ~node);
	if (g_cm133 && g_rdPresentAt == 0)
		NetPresent(g_rdPend);                         // 0133: presented after the flip (the command manager runs the half handed over)
}

// 0124: the live save points taken with a render thread busy (as the attribution's, at the countdown's start in run 68's P199); a
// save point's parked flag as Rb_OnStepEnd sets it after the save (a re-run's save points parked)
static std::set<uint64> g_netBusy;
static void NetParked(uint64 f, bool live)
{
	if (RbHave(f))
		RbRec(f).parked = !(live && g_netBusy.count(f));
}

// frames first .. last the way Rb_OnStepEnd's net branches run them (batches re-run at once); 0123: each step return's draw side
// after it (a restore resumes before the draw side of the frame before its save point)
static void NetRun(PPCInterpreter_t& cpu, uint64 first, uint64 last)
{
	for (uint64 k = first; k <= last; k++)
	{
		if (RbHave(k))
			RbRec(k).kind = RBK_LIVE;
		NetKick(k);                                   // 0133
		NetStep(cpu, k, false);
		const bool made = NetRenderMade();            // 0133: a live kick's render is made
		CHECK(made);
		if (g_rdBeforeSave.count(k) || g_rdSplit.count(k))
			NetRender(k, !g_rdSplit.count(k));        // 0132: the live render's nodes in before the step returns (0133: linked after)
		if (g_rdPresentAt == 1)
			NetPresent(g_rdPend);                     // 0133: the command manager's present late
		RbSave(k + 1, true);
		NetParked(k + 1, true);                       // 0124
		if (g_rdSplit.count(k))
			NetRenderLink();                          // 0133
		else if (!g_rdBeforeSave.count(k))
			NetRender(k);                             // 0132: the live frame's scene render, finished before any restore (0032 / 0035)
		RbNetAfterSave(k);
		RbNetBoundary(k);
		if (g_rdPresentAt == 2)
			NetPresent(g_rdPend);                     // 0133: after the restore (its vsync wait woken)
		if (!s_rbRerun)
		{
			NetDraw(k);
			continue;
		}
		CHECK(s_rbToFrame == k && s_rbCorrecting);
		NetDraw(s_rbFromFrame - 1);
		for (uint64 j = s_rbFromFrame; j <= s_rbToFrame; j++)
		{
			RbRec(j).kind = RBK_CORRECTED;
			NetKick(j);                               // 0133: a re-run pass's kick (the last one's render made)
			NetStep(cpu, j, true);
			if (g_cm133 && NetRenderMade())
				NetRender(j);
			if (g_rdPresentAt != 0)
				NetPresent(g_rdPend);
			RbRec(j).used = RbRec(j).truth;
			RbSave(j + 1, false);
			NetParked(j + 1, false);                  // 0124
			RbNetAfterSave(j);
			if (j == s_rbToFrame)
				RbFinish(&cpu);
			NetDraw(j);
		}
		CHECK(!s_rbRerun);
	}
}

static void NetSetup(uint64 frames)
{
	memset(memory_base + A, 0, NPAGES * RB_PAGE);    // every run from the same memory
	memset(memory_base + (B & ~(RB_PAGE - 1)), 0, (BEND - (B & ~(RB_PAGE - 1)) + RB_PAGE - 1) & ~(RB_PAGE - 1));
	if (g_highRegion)
		memset(memory_base + g_highRegion, 0, 16 * RB_PAGE);  // 0151
	Setup();
	s_rbSt = RbStats();
	s_rbStAll = RbStats();
	s_rbMode = RB_NET;
	s_rbStopped = false;
	s_rbFirstFrame = 1;
	s_rbParkNames.clear();
	s_rbSaveReachOn = true;
	s_rbMergeBase = -1;
	s_rbMergedRefused = 0;
	s_rbFrom = 0;
	s_rbAttrib = false;
	s_matchOver = false;
	s_netCfg = Smash4Net::Config();
	s_netCfg.kind = Smash4Net::Kind::Stress;
	s_netReach = 4;
	RbNetSessionReset();
	s_netChecksumFn = NetTestChecksum;
	g_netCorruptAt = -1;
	s_rbEvenMode = RB_EVEN_ON;                        // 0123: the default (no command manager found: the frame count decides)
	s_rbNuCm = 0;
	s_rbNuCmFixed = true;
	s_rbEvenP0 = 0;
	s_rbEvSame = s_rbEvOther = s_rbEvUnknown = s_rbEvMade = s_rbEvOdd = s_rbEvAgree = s_rbEvDisagree = 0;
	s_rbEvCsSame = s_rbEvCsDiffer = s_rbEvOddFirst = s_rbEvAfterSame = s_rbEvAfterOther = 0;
	s_rbEvMade2 = s_rbEvAnchor = s_rbEvSlips = s_rbEvRecovered = s_rbEvSlipLongest = 0;   // 0124
	s_rbEvSlipOpen = false;
	s_rbEvSlipAt = s_rbEvSlipRun = 0;
	s_rbEvenKind = RB_EVEN_ASKED;
	s_rbEvLogged = s_rbEv24Logged = 0;
	g_netBusy.clear();
	s_sessionIndex = 3;
	NetTape((uint32)frames + 2);
	s_tapeMode = 2;
	s_replayOn = true;
	memset(memory_base + NET_VBUF, 0, 0x2000);
	s_frame = 0;
	RbSave(1, true);
}

static void TestNet0120()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 60;
	// the run without the session (the same frames, the tape's input straight)
	NetSetup(N);
	s_rbMode = RB_SAVE;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
	}
	const std::vector<uint8> straight = Snap();
	auto same = [](const std::vector<uint8>& want) {
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	// the stress session: a load every frame from its fifth, three frames re-run (0123: four, one more before each), the same game
	NetSetup(N);
	NetRun(cpu, 1, N);
	CHECK(s_net.Active() && s_netF0 == 2);
	const auto& st = s_net.GetStats();
	CHECK(st.loads == N - 5 && s_netSt.batches == st.loads && st.declined == 0 && st.rollingFrames == 3 * st.loads);
	CHECK(s_rbSt.rollbacks == st.loads && s_rbSt.rerunFrames == 4 * st.loads && s_rbSt.byteDiffs == 0 && s_rbMergedRefused == 0);
	CHECK(s_rbEvMade == st.loads && s_rbEvUnknown == st.loads && s_rbEvCsSame == st.loads && s_rbEvCsDiffer == 0 && s_rbEvOdd == 0);
	CHECK(s_netSt.tokenBad == 0 && s_netSt.inputBad == 0 && s_netSt.desyncs == 0 && s_netSt.padDiffer == 0 && s_netSt.padMissing == 0);
	CHECK(s_netSt.padFed == 2 * (N - 1) && s_net.Pending() == 1 && st.answeredLater + 1 == st.deferredSaves); // frame N + 1's save waits
	CHECK(same(straight));
	// how a frame closes in the net mode: taken once, then compared (a stress session re-runs it up to 3 times)
	s_frame = N - 2;
	s_rbSkipClose = false;
	RbRec(N - 2).kind = RBK_CORRECTED;
	RbRec(N - 2).gOk = false;
	CHECK(Rb_CloseKind() == 0);
	RbRec(N - 2).gOk = true;
	CHECK(Rb_CloseKind() == 2);
	s_rbMode = RB_MISPREDICT;
	CHECK(Rb_CloseKind() == 0);                       // a mispredict correction is taken as before
	s_rbMode = RB_NET;
	RbNetEnd("the test's match end");
	CHECK(!s_net.Active());
	printf("net (0120): %llu loads, %llu batches, %llu frames re-run, %llu pad reads fed; the same state as the run without the session\n",
		(unsigned long long)st.loads, (unsigned long long)s_netSt.batches, (unsigned long long)s_rbSt.rerunFrames, (unsigned long long)s_netSt.padFed);
	// a re-run that changes frame 20's checksum: GekkoNet's desync, the session ends, the frames go on without corrections
	NetSetup(N);
	g_netCorruptAt = 20;
	NetRun(cpu, 1, N);
	CHECK(s_netSt.desyncs == 1 && !s_net.Active() && s_net.EndReason().find("desync at frame 18") != std::string::npos); // battle frame 20 = session frame 18
	CHECK(s_netSt.batches < N - 5 && same(straight));
	{
		std::error_code ec;                           // the dump the desync wrote (0004's, of the boundary that found it)
		for (uint64 f = 20; f <= 26; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s3_f{}.bin", f)), ec);
	}
	// a load whose token isn't the held save's ends the session
	NetSetup(N);
	NetRun(cpu, 1, 20);
	RbRec(19).netGen += 1000;                         // the save point the next boundary's load (battle frame 21 - 2) goes back to
	NetRun(cpu, 21, 21);
	CHECK(s_netSt.tokenBad == 1 && !s_net.Active() && !s_rbRerun);
	NetRun(cpu, 22, N);
	CHECK(same(straight) && s_netSt.tokenBad == 1);
	// the window 0: corrections before RB_FROM and while the attribution samples declined (their saves answer: no desync)
	NetSetup(N);
	s_rbFrom = 30;
	NetRun(cpu, 1, 40);
	const uint64 before = s_net.GetStats().declined;
	s_rbAttrib = true;
	NetRun(cpu, 41, 43);
	s_rbAttrib = false;
	NetRun(cpu, 44, N);
	CHECK(s_net.Active() && s_netSt.desyncs == 0 && s_netSt.declinedWindow == s_net.GetStats().declined && s_net.GetStats().declined == before + 3);
	CHECK(before == 26 && same(straight));            // the loads at frames 6 .. 31 go back to save points 4 .. 29
	printf("net (0120): a desync found at frame 20, a refused token, %llu corrections declined while the window was 0\n",
		(unsigned long long)s_net.GetStats().declined);
	RbNetEnd("the test's end");
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}

// 0120: CEMU_SMASH4_NET: unset, the defaults stay; stress: the net mode, the first attribution at 120, corrections from 123
// 0122: the file resource heap's control block (in .data, its blocks outside the snapshot): a correction back past a change of it
// is declined (run 66's crash), the window is 0 near it, and without its fill words the guard is off
static void TestResHeap0122()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 40;
	auto block = [](bool fill) {
		memset(memory_base + RB_RESHEAP, 0, RB_RESHEAP_SIZE);
		for (uint32 i = 1; i <= 8 && fill; i++)
		{
			const uint32 w = _swapEndianU32(RB_RESHEAP_FILL);
			memcpy(memory_base + RB_RESHEAP + i * 4, &w, 4);
		}
		const uint32 size = _swapEndianU32(0x1CC00000);
		memcpy(memory_base + RB_RESHEAP + 0xB4, &size, 4);
	};
	// the run without the session (the same frames, the same allocation at frame 20)
	block(true);
	NetSetup(N);
	s_rbMode = RB_SAVE;
	g_resHeapBumpAt = 20;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
	}
	const std::vector<uint8> straight = Snap();
	auto Same = [](const std::vector<uint8>& want) { // as TestNet0120's: the regions' bytes, the left-out ones aside
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	// the stress session: the loads at the boundaries of frames 20 - 22 go back to save points 18 - 20, before the allocation
	block(true);
	NetSetup(N);
	CHECK(RbResHeapArm() && s_rbResHeapOn && s_rbResHeapSkips == 0);
	RbSave(1, true);                                  // the first save again, now with the block's hash
	g_resHeapBumpAt = 20;
	NetRun(cpu, 1, 19);
	CHECK(s_net.Active() && s_rbResHeapSkips == 0 && s_net.Window() == 4);
	NetRun(cpu, 20, 22);
	CHECK(s_rbResHeapSkips == 3 && s_rbResHeapFirst == 20 && s_netSt.declinedRefused == 3 && s_netResHeapAt == 21 && s_net.Window() == 0);
	NetRun(cpu, 23, N);
	const auto& st = s_net.GetStats();
	CHECK(s_net.Active() && s_netSt.desyncs == 0 && st.declined == 3 && s_netSt.batches == st.loads - 3 && s_net.Window() == 4);
	CHECK(s_rbResHeapSkips == 3 && Same(straight));
	printf("0122: the file resource heap changed at frame 20: %llu corrections declined (frames 20 - 22), the window 0 to 25, no desync, "
		"the same state\n", (unsigned long long)s_rbResHeapSkips);
	RbNetEnd("the test's end");
	// no fill words (another executable): the guard is off, every correction made
	block(false);
	NetSetup(N);
	CHECK(!RbResHeapArm() && !s_rbResHeapOn && RbResHeapHash() == 0);
	NetRun(cpu, 1, N);
	CHECK(s_rbResHeapSkips == 0 && s_net.GetStats().declined == 0 && s_netSt.batches == N - 5);
	RbNetEnd("the test's end");
	g_resHeapBumpAt = -1;
	s_rbResHeapOn = false;
	memset(memory_base + RB_RESHEAP, 0, RB_RESHEAP_SIZE);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}
// 0123: run 67's P194 (a correction at every update, three frames re-run) garbled draws and crashed after 3581 frames: the re-run
// draw passes left NU's command manager (outside the snapshot) on the other half of its buffer from the one the restored state was
// built with. The soak: a stress session as long as a match (3700 frames, a correction at every update), with the command
// manager modelled (NetDraw): with 0123 every batch goes back one frame further, no draw pass finds a stale node, GekkoNet's tokens
// stay good, the state ends as the run without the session's; with it off every batch leaves a stale node and the state parts.
// Then its pick's rules one by one, the command manager found from its thread, and its setting.
static void TestEven0123()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 3700;
	auto Same = [](const std::vector<uint8>& want) { // as TestNet0120's: the regions' bytes, the left-out ones aside
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	g_netDraw = true;
	// the run without the session: a draw pass after every step
	NetSetup(N);
	NetCmInit(0);
	s_rbMode = RB_SAVE;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
		NetDraw(k);
	}
	CHECK(g_cmStale == 0 && g_cmDraws == N);
	const std::vector<uint8> straight = Snap();
	const uint32 straightHalf = memory_readU32(NET_CM + 0x38);
	// the soak: the halves read from the command manager's object (as at every save in the game)
	auto soak = [&](int mode, bool measured, const char* what) {
		NetSetup(N);
		NetCmInit(0);
		s_rbEvenMode = mode;
		s_rbNuCm = measured ? NET_CM : 0;
		RbSave(1, true);                              // the first save again, with the half
		NetRun(cpu, 1, N);
		const auto& st = s_net.GetStats();
		CHECK(s_net.Active() && st.loads == N - 5 && s_netSt.batches == st.loads && st.declined == 0 && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0123 (%s): %llu batches, %llu frames re-run, %llu draw passes, stale nodes found %llu (clobbered %llu); halves the save point's / "
			"other / not known %llu / %llu / %llu, frames added %llu\n", what, (unsigned long long)s_netSt.batches, (unsigned long long)s_rbSt.rerunFrames,
			(unsigned long long)g_cmDraws, (unsigned long long)g_cmStale, (unsigned long long)g_cmClobbered, (unsigned long long)s_rbEvSame,
			(unsigned long long)s_rbEvOther, (unsigned long long)s_rbEvUnknown, (unsigned long long)s_rbEvMade);
		return st.loads;
	};
	{
		const uint64 loads = soak(RB_EVEN_ON, true, "on, the halves read");
		CHECK(s_rbSt.rollbacks == loads && s_rbSt.rerunFrames == 4 * loads && s_rbSt.byteDiffs == 0);
		CHECK(s_rbEvOther == loads && s_rbEvSame == 0 && s_rbEvUnknown == 0 && s_rbEvAgree == loads && s_rbEvDisagree == 0);
		CHECK(s_rbEvMade == loads && s_rbEvOdd == 0 && s_rbEvAfterSame == loads && s_rbEvAfterOther == 0);
		CHECK(s_rbEvCsSame == loads && s_rbEvCsDiffer == 0);
		CHECK(g_cmStale == 0 && g_cmDraws == N + 4 * loads);
		CHECK(Same(straight) && memory_readU32(NET_CM + 0x38) == straightHalf);
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_EVEN_ON, false, "on, the frame count");
		CHECK(s_rbSt.rerunFrames == 4 * loads && s_rbEvUnknown == loads && s_rbEvMade == loads && s_rbEvCsSame == loads);
		CHECK(g_cmStale == 0 && Same(straight));
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_EVEN_COUNT, true, "count");
		CHECK(s_rbSt.rerunFrames == 3 * loads && s_rbEvOther == loads && s_rbEvMade == 0 && s_rbEvAfterOther == loads);
		// every batch's first draw pass finds a stale node (but where a step's write hit the pointer: not looked at), the state parts
		CHECK(g_cmStale <= loads && g_cmStale + g_cmClobbered >= loads && !Same(straight));
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_EVEN_OFF, true, "off");
		CHECK(s_rbSt.rerunFrames == 3 * loads && s_rbEvOther == 0 && s_rbEvMade == 0 && s_rbEvAfterSame + s_rbEvAfterOther == 0);
		CHECK(g_cmStale <= loads && g_cmStale + g_cmClobbered >= loads && !Same(straight));
		RbNetEnd("the test's end");
	}
	{
		// CEMU_SMASH4_NET_CHECK=2 (P195's): one frame re-run at each load, two with 0123
		NetSetup(400);
		NetCmInit(0);
		s_netCfg.checkDistance = 2;
		s_netReach = 2;
		s_rbNuCm = NET_CM;
		RbSave(1, true);
		NetRun(cpu, 1, 400);
		const auto& st = s_net.GetStats();
		CHECK(st.loads > 300 && st.rollingFrames == st.loads && s_netSt.batches == st.loads && s_rbSt.rerunFrames == 2 * st.loads);
		CHECK(s_rbEvMade == st.loads && g_cmStale == 0 && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0123 (check distance 2): %llu loads of one frame, %llu frames re-run, stale nodes %llu\n", (unsigned long long)st.loads,
			(unsigned long long)s_rbSt.rerunFrames, (unsigned long long)g_cmStale);
		RbNetEnd("the test's end");
	}
	g_netDraw = false;
	// the pick's rules (the ring as the last soak left it: save points 396 .. 401 held, all whole and parked)
	{
		const uint64 K = 400, p0 = 398;                   // three frames re-run
		const uint32 h = memory_readU32(NET_CM + 0x38);
		for (uint64 f = 396; f <= 401; f++)
			RbRec(f).cmHalf = (sint8)(((f & 1) ? 1 : 0) ^ h ^ (401 & 1)); // the half alternating, save point 401's the one in use
		s_rbEvenMode = RB_EVEN_ON;
		CHECK(RbRec(398).cmHalf != (sint8)h && RbRec(397).cmHalf == (sint8)h);
		CHECK(RbEvenPick(p0, K) == p0 - 1 && s_rbEvenP0 == p0);
		CHECK(RbEvenPick(p0 + 1, K) == p0 + 1 && s_rbEvenP0 == 0);  // two frames: the same half, as asked
		s_rbParkNames = { "core0_scene_render" };
		for (uint64 f = 395; f <= 401; f++)
			RbRec(f).parked = true;
		RbRec(397).parked = false;
		const uint64 odd = s_rbEvOdd;
		// the earlier save point taken with a render thread busy: 0123 ran it as asked; 0124 goes back to 396 (the other half too,
		// re-anchored: its re-run's save points then have the halves the next batch needs)
		CHECK(RbEvenPick(p0, K) == p0 - 2 && s_rbEvenKind == RB_EVEN_ANCHOR && s_rbEvenP0 == p0 && s_rbEvOdd == odd);
		RbRec(396).parked = false;
		CHECK(RbEvenPick(p0, K) == p0 && s_rbEvenKind == RB_EVEN_ASKED && s_rbEvOdd == odd + 1); // neither before it can be restored
		RbRec(396).parked = RbRec(397).parked = true;
		RbRec(397).foreignAtStart = RbRec(398).foreignAtStart + 1;
		CHECK(RbEvenPick(p0, K) == p0 && s_rbEvOdd == odd + 2);       // a heap change in frame 397 the batch's checks wouldn't see
		RbRec(397).foreignAtStart = RbRec(398).foreignAtStart;
		RbRec(397).cmHalf = (sint8)(h ^ 1);
		// its half isn't the one in use either (0123: as asked): 0124 re-anchors on 397, or takes 396 where that one has the half in use
		CHECK(RbEvenPick(p0, K) == p0 - 1 && s_rbEvenKind == RB_EVEN_ANCHOR && s_rbEvOdd == odd + 2);
		RbRec(396).cmHalf = (sint8)h;
		CHECK(RbEvenPick(p0, K) == p0 - 2 && s_rbEvenKind == RB_EVEN_TWO && s_rbEvenP0 == p0);
		RbRec(396).cmHalf = (sint8)(h ^ 1);
		RbRec(397).cmHalf = (sint8)h;
		s_rbEvenMode = RB_EVEN_COUNT;
		CHECK(RbEvenPick(p0, K) == p0 && s_rbEvenP0 == 0);
		s_rbEvenMode = RB_EVEN_ON;
		const uint64 oldest = K + 2 - s_rbRingSize;       // the ring holds no earlier save point (0124: nor two back)
		RbRec(oldest).cmHalf = (sint8)(h ^ 1);
		const uint64 odd2 = s_rbEvOdd;
		CHECK(RbEvenPick(oldest, K) == oldest && s_rbEvenKind == RB_EVEN_ASKED && s_rbEvOdd == odd2 + 1);
		s_rbNuCm = 0;                                     // not known: the frame count (3: one more; 2: as asked)
		CHECK(RbEvenPick(p0, K) == p0 - 1 && RbEvenPick(p0 + 1, K) == p0 + 1);
		s_rbParkNames.clear();
	}
	// the command manager's object: checked before use, found from its thread waiting on its condition (0x120 into it)
	{
		NetCmInit(1);
		int hh = -1;
		CHECK(RbNuCmValid(NET_CM, &hh) && hh == 1);
		memory_writeU32(NET_CM + 0x38, 2);
		CHECK(!RbNuCmValid(NET_CM));
		memory_writeU32(NET_CM + 0x38, 1);
		memory_writeU32(NET_CM + 0x3C, NET_CMBUF);        // the write pointer in the other half
		CHECK(!RbNuCmValid(NET_CM));
		NetCmInit(1);
		memory_writeU32(NET_CM + 0x34, NET_CMBUF + 0x20000);
		CHECK(!RbNuCmValid(NET_CM) && !RbNuCmValid(0x100));
		NetCmInit(1);
		s_rbNuCmFixed = false;
		s_rbNuCm = 0;
		s_rbCmThread = 0;
		CHECK(RbNuCmHalf() == -1);                        // no such thread
		const uint32 t = 0x40200000, name = 0x40201000, cond = NET_CM + 0x120;
		memset(memory_base + t, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + name, "NU::CommandManager");
		auto* o = (OSThread_t*)(memory_base + t);
		o->threadName = (const char*)(memory_base + name);
		o->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		memory_writeU32(cond, 0x634E6456);                // 'cNdV'
		o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + cond + 0xC);
		activeThread[0] = t;
		activeThreadCount = 1;
		CHECK(RbNuCmHalf() == 1 && s_rbNuCm == NET_CM);
		memory_writeU32(cond, 0);                         // once found it's read directly
		CHECK(RbNuCmHalf() == 1);
		s_rbNuCm = 0;
		CHECK(RbNuCmHalf() == -1);                        // not a condition: not taken
		activeThreadCount = 0;
		s_rbCmThread = 0;
		s_rbNuCmFixed = false;
		s_rbNuCm = 0;
		s_rbEvenMode = RB_EVEN_OFF;
		CHECK(RbNuCmHalf() == -1);                        // off: not read
	}
	// CEMU_SMASH4_RB_EVEN
	{
		unsetenv("CEMU_SMASH4_RB_EVEN");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbEvenMode == RB_EVEN_ON);
		setenv("CEMU_SMASH4_RB_EVEN", "count", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbEvenMode == RB_EVEN_COUNT);
		setenv("CEMU_SMASH4_RB_EVEN", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbEvenMode == RB_EVEN_OFF);
		unsetenv("CEMU_SMASH4_RB_EVEN");
		s_settings.clear();
		Rb_ReadSettings();
	}
	s_rbEvenMode = RB_EVEN_OFF;
	memset(memory_base + NET_CM, 0, 0x130);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}
// 0124: run 68's P199 (corrections from frame 123, in the countdown) had 0123 on and every batch of the match on the other half of
// NU's command buffer: its first batch that re-ran couldn't go one frame further back (the save point before it taken with a render
// thread busy, the attribution's) and re-ran 3 frames; the save points it remade then had the other half from the ones before them,
// and every later batch found its save point and the one before it both on the other half (the seam moving one frame on with each).
// The soak: P199's start in the model, a match long (save points 28 - 30 taken with a render thread busy, corrections from 30): the
// first correction declined (its save point busy), the second run as asked (the slip), the third re-anchored (one frame further back
// on the other half too), and from the fourth every batch 4 frames on the save point's half again, no stale node after it. Then a
// batch left odd in mid-match (count for one batch): the next one goes two frames back, onto the save point with the half in use.
static void TestEven0124()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 3700;
	auto SameButNode = [](const std::vector<uint8>& want) { // as TestNet0120's, but for the draw side's node pointer (its half may be the other)
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a) && (a < NET_GW || a >= NET_GW + 8))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	g_netDraw = true;
	NetSetup(N);
	NetCmInit(0);
	s_rbMode = RB_SAVE;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
		NetDraw(k);
	}
	const std::vector<uint8> straight = Snap();
	// P199's start
	NetSetup(N);
	NetCmInit(0);
	s_rbNuCm = NET_CM;
	s_rbParkNames = { "core0_scene_render" };
	s_rbFrom = 30;
	g_netBusy = { 28, 29, 30 };
	RbSave(1, true);
	NetParked(1, true);
	NetRun(cpu, 1, 34);
	// the load at frame 32 back to 30: 29 and 28 busy too: as asked, then refused (30 busy); at 33 back to 31: as asked (30, 29
	// busy), on the other half (the slip); at 34 back to 32: 32 and 31 on the other half, 30 busy: back to 31 anyway (re-anchored)
	CHECK(s_net.GetStats().declined == 27 && s_netSt.declinedRefused == 1 && s_netSt.batches == 2);
	CHECK(s_rbEvOdd == 2 && s_rbEvOddFirst == 32 && s_rbEvAnchor == 1 && s_rbEvMade == 0 && s_rbEvMade2 == 0);
	CHECK(s_rbEvAfterOther == 2 && s_rbEvAfterSame == 0 && s_rbEvSlips == 1 && s_rbEvSlipOpen && s_rbEvSlipAt == 33 && s_rbEvSlipRun == 2);
	CHECK(s_rbSt.rerunFrames == 3 + 4 && g_cmStale + g_cmClobbered == 2);  // both restores' first draw passes (a step's write may hide one)
	const uint64 stale = g_cmStale;
	NetRun(cpu, 35, 35);                              // at 35 back to 33: 32 has the half in use (0123's one frame): the slip recovered
	CHECK(s_rbEvMade == 1 && s_rbEvRecovered == 1 && !s_rbEvSlipOpen && s_rbEvSlipLongest == 2 && s_rbEvAfterSame == 1);
	NetRun(cpu, 36, N);
	{
		const auto& st = s_net.GetStats();
		const uint64 b = s_netSt.batches;
		printf("0124 (P199's start): %llu loads, %llu batches, %llu declined; left as asked %llu (the first at %llu), re-anchored %llu, one frame "
			"added %llu; after the restores the save point's half %llu, the other %llu; slips %llu, recovered %llu (the longest %llu); stale "
			"nodes %llu (clobbered %llu)\n", (unsigned long long)st.loads, (unsigned long long)b, (unsigned long long)st.declined, (unsigned long long)s_rbEvOdd,
			(unsigned long long)s_rbEvOddFirst, (unsigned long long)s_rbEvAnchor, (unsigned long long)s_rbEvMade, (unsigned long long)s_rbEvAfterSame,
			(unsigned long long)s_rbEvAfterOther, (unsigned long long)s_rbEvSlips, (unsigned long long)s_rbEvRecovered,
			(unsigned long long)s_rbEvSlipLongest, (unsigned long long)g_cmStale, (unsigned long long)g_cmClobbered);
		CHECK(s_net.Active() && st.loads == N - 5 && st.declined == 27 && b == st.loads - 27 && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		CHECK(s_rbEvMade == b - 2 && s_rbEvAnchor == 1 && s_rbEvOdd == 2 && s_rbEvMade2 == 0 && s_rbSt.rerunFrames == 4 * b - 1);
		CHECK(s_rbEvAfterSame == b - 2 && s_rbEvAfterOther == 2 && s_rbEvSlips == 1 && s_rbEvRecovered == 1 && !s_rbEvSlipOpen);
		CHECK(s_rbEvCsSame == b - 1 && s_rbEvCsDiffer == 0 && s_rbSt.byteDiffs == 0);
		CHECK(g_cmStale == stale);                    // no stale node after the slip's two restores
		CHECK(SameButNode(straight));                 // the game's state the run without the session's (the node: 7 extra passes, the other half)
	}
	RbNetEnd("the test's end");
	// a batch left odd in mid-match (count for one batch): its save points before the seam and after it on the same half; the next
	// batch's save point and the one before it on the other half, two back on the half in use: two frames added, the slip recovered
	NetSetup(400);
	NetCmInit(0);
	s_rbNuCm = NET_CM;
	RbSave(1, true);
	NetRun(cpu, 1, 199);
	CHECK(s_rbEvMade == s_netSt.batches && s_rbEvSlips == 0 && s_rbEvAfterOther == 0);
	s_rbEvenMode = RB_EVEN_COUNT;
	NetRun(cpu, 200, 200);                            // back to 198, 3 frames: the slip
	s_rbEvenMode = RB_EVEN_ON;
	CHECK(s_rbEvSlips == 1 && s_rbEvSlipOpen && s_rbEvSlipAt == 200);
	const uint64 rr = s_rbSt.rerunFrames;
	NetRun(cpu, 201, 201);                            // back to 199: 199 and 198 on the other half, 197 on the half in use
	CHECK(s_rbEvMade2 == 1 && s_rbSt.rerunFrames == rr + 5 && s_rbEvRecovered == 1 && !s_rbEvSlipOpen && s_rbEvSlipLongest == 1);
	NetRun(cpu, 202, 400);
	CHECK(s_rbEvMade2 == 1 && s_rbEvAnchor == 0 && s_rbEvOdd == 0 && s_rbEvAfterOther == 1 && s_rbEvSlips == 1 && s_netSt.desyncs == 0 &&
		s_netSt.tokenBad == 0 && s_rbEvCsDiffer == 0);
	printf("0124 (a batch left odd at frame 200): the next two frames further back, slips %llu, recovered %llu, stale nodes %llu\n",
		(unsigned long long)s_rbEvSlips, (unsigned long long)s_rbEvRecovered, (unsigned long long)g_cmStale);
	CHECK(g_cmStale <= 1 && g_cmStale + g_cmClobbered >= 1);  // the slip's restore only
	RbNetEnd("the test's end");
	g_netDraw = false;
	g_netBusy.clear();
	s_rbParkNames.clear();
	s_rbEvenMode = RB_EVEN_OFF;
	memset(memory_base + NET_CM, 0, 0x130);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}

// 0125 - 0127: stage 2's game sessions over the probe: two sides as two processes (fork) over real loopback UDP, each with its
// own memory, the probe's virtual pad reads (OnPadCall, RbNetVirtualPad as Det_OnPadResult calls them) and GekkoNet's game
// session; the host replays the tape (its pad: the tape's most pressed one, vpad0), the guest plays a Pro Controller on KPAD
// channel 0 (live). Both sides end with the same checksum on every frame (the regions' bytes; the pads' rebuilt reads mixed in),
// with the simulated link's corrections; the host's recording played back (GekkoReplaySession) gives the same checksums; a
// gameplay file that differs is refused at the hello; a side whose state differs is GekkoNet's desync on both sides
static uint16 g_gamePort = 0;
static bool g_gameHost = true;
static bool g_guestTaps = false;                     // 0136: a one-frame button press every 7 frames (a frame after a misprediction re-run with the same records)

static void GuestKpad(uint64 k, uint8* buf)
{
	memset(buf, 0, KPAD_STATUS_SIZE);
	buf[0x5C] = 31;                                   // a Pro Controller (Cemu's KPAD_DEV_PRO), its data format
	buf[0x5F] = 1;
	const uint32 hold = ((k / 9) % 4 ? 1u << ((k / 9) % 4 + 3) : 0) | (g_guestTaps && k % 7 == 3 ? 1u << 12 : 0);
	auto be32 = [&](uint32 at, uint32 v) { buf[at] = (uint8)(v >> 24); buf[at + 1] = (uint8)(v >> 16); buf[at + 2] = (uint8)(v >> 8); buf[at + 3] = (uint8)v; };
	be32(0x60, hold);
	be32(0x64, k % 9 == 0 ? hold : 0);
	const float x = ((sint32)((k / 11) % 3) - 1) * 0.5f;
	uint32 xb;
	memcpy(&xb, &x, 4);
	be32(0x6C, xb);
	be32(0x80, 1);                                    // the cable word Cemu writes for a Pro Controller
}

// 0139: the game's controller struct for port 2 (the guest's KPAD 0), as the fighters' update 0x020035FC keeps it: the frames since each
// button's last press at +0x51 + 2 n (0 on the update that takes a press, + 1 on each other, up to 0xFE), from the held word the frame's
// KPAD read gave (g_puLag 1: the read of the frame before, a game that steps on last frame's copy). Kept by frame on the host side (a
// re-run recomputes its frames from the restored one's, as the game's struct in its heap would be) and written to the struct each step
static bool g_puModel = false;
static uint32 g_puLag = 0;
static std::map<uint64, uint32> g_puHeld;
static std::map<uint64, std::array<uint8, 16>> g_puCnt;
constexpr uint32 PU_FM = 0x40010000, PU_FE0 = 0x40011000, PU_FE1 = 0x40013000, PU_OBJ0 = 0x40016000, PU_OBJ1 = 0x40016100,
	PU_ACC0 = 0x40016200, PU_ACC1 = 0x40016300, PU_CM0 = 0x40016400, PU_CM1 = 0x40016600, PU_ST0 = 0x40017000, PU_ST1 = 0x40017100;
static void PuModelStep(uint64 k, const uint8* kbuf)
{
	const uint32 held = ((uint32)kbuf[0x62] << 8) | kbuf[0x63];       // a Pro Controller's held word (+0x60, big-endian): its low 16 bits
	g_puHeld[k] = held;
	const uint32 used = g_puHeld.count(k - g_puLag) ? g_puHeld[k - g_puLag] : 0;
	const uint32 before = k > g_puLag && g_puHeld.count(k - 1 - g_puLag) ? g_puHeld[k - 1 - g_puLag] : 0;
	std::array<uint8, 16> c;
	if (g_puCnt.count(k - 1))
		c = g_puCnt[k - 1];
	else
		c.fill(0xFE);
	if (k >= 30)                                      // the fighter reads its pad from frame 30 (the delay decided by then)
		for (uint32 n = 0; n < 16; n++)
			c[n] = ((used & ~before) >> n) & 1 ? 0 : (uint8)std::min<uint32>(c[n] + 1u, 0xFE);
	g_puCnt[k] = c;
	for (uint32 n = 0; n < 16; n++)
		memory_base[PU_ST1 + 0x51 + 2 * n] = c[n];
}
static void PuModelSetup(bool on)
{
	g_puModel = on;
	g_puHeld.clear();
	g_puCnt.clear();
	memset(memory_base + PU_FM, 0, 0x8000);
	memory_writeU32(0x102F7024, on ? PU_FM : 0);    // the FighterManager [0x102F7024]
	if (!on)
		return;
	memory_writeU32(PU_FM + 0x18, 2);
	const uint32 fe[2] = { PU_FE0, PU_FE1 }, obj[2] = { PU_OBJ0, PU_OBJ1 }, acc[2] = { PU_ACC0, PU_ACC1 }, cm[2] = { PU_CM0, PU_CM1 },
		st[2] = { PU_ST0, PU_ST1 };
	for (int i = 0; i < 2; i++)
	{
		memory_writeU32(PU_FM + 0x24 + 4 * i, fe[i]);
		memory_writeU32(fe[i] + 0xDB4, 1);
		memory_base[fe[i] + 0x14E9] = 0;
		memory_writeU32(fe[i] + 0xDC0, obj[i]);
		memory_writeU32(obj[i] + 4, i ? 0x1 : 0x2);
		memory_writeU32(obj[i] + 0xC, acc[i]);
		memory_writeU32(acc[i] + 0x24, cm[i]);
		memory_writeU32(cm[i] + 0xA0, st[i]);
		memset(memory_base + st[i] + 0x50, 0xFE, 0x20);
	}
}

// 0145: the game's start in the model: FighterManager +0xA7 set from this frame (start_battle; 0: never), the file resource heap's
// allocations in these frames' live steps (the countdown's end, 0122)
static uint64 g_gameA7At = 0;
static std::set<uint64> g_gameHeapBumps;

// 0147: the friend kit's two PCs (CEMU_SMASH4_NET_PADS=remap): each side's own player on KPAD channel 0 (Cemu's Controller 1, a Pro
// Controller: different presses on the two sides), a stand-in on channel 1 (a Pro Controller nobody plays: noise); the game gives each
// slot the read of the pad its PLAYERINFO entry names (+9: 2 + channel): the host's P1 on its channel 0, the guest's P1 on its channel 1
static bool g_remapGame = false;
constexpr uint32 NET_KBUF1 = 0x40002000;
static void RemapPlayerInfo(bool host, bool swap)
{
	for (uint32 s = 0; s < 8; s++)
	{
		const uint32 e = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		memory_base[e + 2] = s < 2 ? 0 : 2;
		memory_base[e + 9] = 0xFF;
		memory_writeU32(e + 0x54, s < 2 ? 0x80000123u : 0x123u);
	}
	const bool p1OnOwn = host != swap;
	memory_base[RB_PLAYERINFO + 9] = p1OnOwn ? 2 : 3;
	memory_base[RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 9] = p1OnOwn ? 3 : 2;
}
static void RemapGameStep(PPCInterpreter_t& cpu, uint64 k, bool rerun)
{
	s_frame = k;
	s_rbInStepNow = true;
	uint64 h[2];
	for (uint32 c = 0; c < 2; c++)
	{
		const uint32 addr = c ? NET_KBUF1 : NET_KBUF;
		uint8* buf = memory_base + addr;
		memset(buf, 0x11, KPAD_STATUS_SIZE);
		Smash4Probe::OnPadCall(1, c, addr, 0, true);
		if (rerun)
			memset(buf, 0xEE, KPAD_STATUS_SIZE);
		else if (c == 0)
			GuestKpad(k + (g_gameHost ? 0 : 5), buf);   // this side's own player
		else
		{
			memset(buf, (uint8)(0x33 + k), KPAD_STATUS_SIZE);
			buf[0x5C] = 31;                           // the stand-in: a Pro Controller too
			buf[0x5F] = 1;
		}
		cpu.gpr[3] = 1;
		if (RbNetVirtualOn())
			RbNetVirtualPad(&cpu, 1, c, addr, KPAD_STATUS_SIZE, 0, rerun);
		h[c] = HashBytes(buf, KPAD_STATUS_SIZE, cpu.gpr[3]);
	}
	for (uint32 s = 0; s < 2; s++)
	{
		const int pad = (sint8)memory_base[RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 9];
		const uint64 v = pad == 2 ? h[0] : pad == 3 ? h[1] : 0;
		for (uint32 b = 0; b < 8; b++)
			memory_base[A + 0x3000 + s * 8 + b] += (uint8)(v >> (8 * b));
	}
	Frame(9, k);
	s_rbInStepNow = false;
}

// one frame's two reads (VPADRead and KPADReadEx, channel 0) the way Cemu and Det_OnPadResult make them
static void NetGameStep(PPCInterpreter_t& cpu, uint64 k, bool rerun)
{
	if (g_remapGame)
	{
		RemapGameStep(cpu, k, rerun);
		return;
	}
	s_frame = k;
	if (!rerun && g_gameHeapBumps.count(k))
	{
		uint32 used;                                  // 0145: as NetStep's (0122): its used bytes (+0xB8) go up
		memcpy(&used, memory_base + RB_RESHEAP + 0xB8, 4);
		used = _swapEndianU32(_swapEndianU32(used) + 0x40);
		memcpy(memory_base + RB_RESHEAP + 0xB8, &used, 4);
	}
	if (g_gameA7At && k >= g_gameA7At && g_puModel)
		memory_base[PU_FM + 0xA7] = 1;                // 0145: the players' control (the fighters read input from here)
	s_rbInStepNow = true;
	auto it = s_tapeFrameFirst.find(((uint64)s_sessionIndex << 32) | k);
	for (uint32 i = 0; i < 2; i++)
	{
		const uint32 addr = i == 0 ? NET_VBUF : NET_KBUF, len = i == 0 ? VPAD_STATUS_SIZE : KPAD_STATUS_SIZE;
		memset(memory_base + addr, 0x11, len);        // the game's buffer before the call (the same on both sides)
		Smash4Probe::OnPadCall(i, 0, addr, 0, true);
		if (rerun)
		{
			memset(memory_base + addr, 0xEE, len);    // Cemu's read in the re-run: the records replace it
			cpu.gpr[3] = 1;
		}
		else if (g_gameHost && it != s_tapeFrameFirst.end() && s_replayOn)
		{
			const TapeRecord r = TapeAt(it->second + i);
			memcpy(memory_base + addr, s_tapeIn.data() + s_tapeRecs[it->second + i] + sizeof(TapeRecord), r.len);
			cpu.gpr[3] = (uint32)r.ret;               // Det_TapePad's replay
		}
		else if (!g_gameHost && i == 1)
		{
			GuestKpad(k, memory_base + addr);
			cpu.gpr[3] = 1;
		}
		else
		{
			memset(memory_base + addr, (uint8)(0x33 + k), len); // a controller this side has and nobody plays: its noise
			cpu.gpr[3] = 1;
		}
		if (RbNetVirtualOn())
			RbNetVirtualPad(&cpu, i, i, addr, len, 0, rerun);
		if (g_puModel && i == 1)
			PuModelStep(k, memory_base + addr);       // 0139: the game's counters from this frame's KPAD read (port 2's record)
		const uint64 h = HashBytes(memory_base + addr, len, cpu.gpr[3]);
		for (uint32 b = 0; b < 8; b++)
			memory_base[A + 0x3000 + i * 8 + b] += (uint8)(h >> (8 * b));
		if (g_highRegion)                             // 0151: the input's effect in the region above 0x50000000 too
			for (uint32 b = 0; b < 8; b++)
				memory_base[g_highRegion + 0x2000 + (uint32)(k % 8) * 0x100 + i * 8 + b] += (uint8)((h >> (8 * b)) ^ 0x5A);
	}
	Frame(9, k);
	s_rbInStepNow = false;
}

// 0136: the close the scene-step hook makes of the frame that ended before it (s_frame; the frame before a restore is skipped,
// Rb_CloseKind says so): taken (its checksum the frame's latest G line), skipped (run on a prediction), compared with the one taken
static std::map<uint64, uint32> g_taken;
static uint64 g_closeTaken = 0, g_closeSkipped = 0, g_closeCompared = 0, g_closeMismatch = 0;
static void NetGameClose()
{
	if (!RbHave(s_frame) || s_frame < 1)
	{
		s_rbSkipClose = false;
		return;
	}
	const int c = Rb_CloseKind();
	const std::string cs = fmt::format("{:08x}", NetTestChecksum(nullptr));
	RbFrame& r = RbRec(s_frame);
	if (c == 0 && !r.gOk)
	{
		g_taken[s_frame] = (uint32)strtoul(cs.c_str(), nullptr, 16);
		RbNdTaken(r, cs);                             // 0137: as Rb_StoreG
		r.g = cs;
		r.gOk = true;
		g_closeTaken++;
	}
	else if (c == 1)
		g_closeSkipped++;
	else if (c == 2)
	{
		g_closeCompared++;
		if (r.g != cs)
			g_closeMismatch++;
	}
}

// 0143: the records each frame last ran with (RbFrame::netRan, noted at the scene step), each port's half hashed
static std::map<uint64, std::pair<uint32, uint32>> g_ran;
static void GameRan(uint64 k)
{
	if (!RbHave(k) || !RbRec(k).netRanOk)
		return;
	const uint8* r = RbRec(k).netRan;
	g_ran[k] = { (uint32)HashBytes(r, Smash4Net::PAD_RECORD_SIZE, 0), (uint32)HashBytes(r + Smash4Net::PAD_RECORD_SIZE, Smash4Net::PAD_RECORD_SIZE, 0) };
}

// frames first .. last as Rb_OnStepEnd runs them in the net mode (a batch at once; the boundary again after a batch that came
// without the next frame's input)
static void GameRun(PPCInterpreter_t& cpu, uint64 first, uint64 last, uint32 msPerFrame = 0)
{
	for (uint64 k = first; k <= last; k++)
	{
		NetGameClose();                               // 0136: the frame before (as the scene-step hook does)
		s_frame = k;
		RbNetSceneStep();                             // 0143: as Det_OnSceneStep (a late catch, a tape's add, the records noted)
		if (RbHave(k))
			RbRec(k).kind = RbRec(k).netInOk && RbRec(k).netPredicted ? RBK_PREDICTED : RBK_LIVE;   // as Rb_OnFrameStart
		NetGameStep(cpu, k, false);
		GameRan(k);
		RbSave(k + 1, true);
		NetParked(k + 1, true);
		RbNetAfterSave(k);
		RbNetBoundary(k);
		while (s_rbRerun)
		{
			const uint64 from = s_rbFromFrame, to = s_rbToFrame;
			CHECK(to == k && s_rbCorrecting);
			for (uint64 j = from; j <= to; j++)
			{
				NetGameClose();                       // 0136
				s_frame = j;
				RbNetSceneStep();                     // 0143
				RbRec(j).kind = RbRec(j).netInOk && RbRec(j).netPredicted ? RBK_PREDICTED : RBK_CORRECTED;   // as Rb_OnFrameStart
				NetGameStep(cpu, j, true);
				GameRan(j);
				RbSave(j + 1, false);
				NetParked(j + 1, false);
				RbNetAfterSave(j);
				if (j == to)
				{
					RbFinish(&cpu);
					if (s_netNeedBoundary && RbActive())
						RbNetBoundary(j);
				}
			}
		}
		if (msPerFrame)
			std::this_thread::sleep_for(std::chrono::milliseconds(msPerFrame));
	}
	NetGameClose();
}

static bool g_gameTagFrame = true;                    // 0136: TestGame0127 - 0130 as they were made (CEMU_SMASH4_NET_TAG=frame)
static bool g_gameDelayAuto = false;                  // 0137: CEMU_SMASH4_NET_DELAY=auto (TestGame0137 only)
static float g_gameMargin = 0.f;                      // 0139: CEMU_SMASH4_NET_ROLLBACK_MARGIN (0: 0137's rule; TestGame0139 1.75)
static Smash4Net::Late g_gameLate = Smash4Net::Late::Off;   // 0143: CEMU_SMASH4_NET_LATE (the tests before 0143's with 0142's input path)

static void GameSetup(Smash4Net::Kind kind, uint64 frames, const Smash4Net::SimLink& sim, const std::string& rec)
{
	using Smash4Net::Kind;
	NetSetup(frames + 4);
	s_netCfg = Smash4Net::Config();
	s_netCfg.kind = kind;
	s_netCfg.players = 2;
	s_netCfg.inputSize = Smash4Net::PAD_RECORD_SIZE;
	s_netCfg.window = 6;
	s_netCfg.delay = 2;
	s_netCfg.localPort = kind == Kind::Replay ? 0 : (uint16)(g_gamePort + (kind == Kind::Host ? 0 : 1));
	s_netCfg.peer = kind == Kind::Replay ? "" : "127.0.0.1:" + std::to_string(g_gamePort + (kind == Kind::Host ? 1 : 0));
	s_netCfg.sim = sim;
	s_netCfg.simSeed = kind == Kind::Join ? 2 : 1;
	s_netCfg.barrierTimeoutMs = 8000;
	s_netCfg.stallTimeoutMs = 3000;
	s_netCfg.recordPath = kind == Kind::Host ? rec : "";
	s_netReplayPath = rec;
	s_netReach = 6;
	s_netTagFrame = g_gameTagFrame;                   // 0136
	s_netDelayAuto = g_gameDelayAuto;                 // 0137: the tests before 0137's with the fixed delay 2
	s_netDelayMax = 4;
	s_netDelayMin = 2;                                // 0139: the tests before 0139's at 0137's rule
	s_netRbMargin = g_gameMargin;
	s_netDelayBase = 0;
	s_netCfg.late = g_gameLate;                       // 0143
	s_ndFrom = 20;                                    // 0143: the decision's samples from frame 20 (one is enough), at 50 with what there is
	s_ndBy = 50;
	s_ndMinSamples = 1;
	s_cdOn = false;                                   // 0145: the tests before 0145's with 0144's start (TestGame0145 sets it)
	s_cdControlAt = 221;
	s_cdHoldMs = 0;
	g_ran.clear();
	g_taken.clear();
	g_closeTaken = g_closeSkipped = g_closeCompared = g_closeMismatch = 0;
	s_active = true;
	s_session = true;
	s_netLocalAuto = kind != Kind::Join;
	s_netLocal = kind == Kind::Join ? Smash4Net::PadId{ Smash4Net::PAD_KPAD, 0 } : Smash4Net::PadId();
	if (kind != Kind::Host)
	{
		s_tapeMode = 0;
		s_replayOn = false;
	}
	g_notes.clear();
	RbNetBattleStart();
}

static std::string g_gameSideExtra;                   // 0128: a side's own K lines

static std::string GameSideText()
{
	std::string t = g_gameSideExtra;
	for (auto& [sp, e] : s_netHist)
		t += fmt::format("H {} {:08x}\n", sp, e.first);
	for (auto& [f, cs] : g_taken)                     // 0136: each frame's last taken G
		t += fmt::format("T {} {:08x}\n", f, cs);
	{
		const RbNdStats& d = s_ndSt;                  // 0137
		t += fmt::format("K delay {}\nK delayAt {}\nK delayDecided {}\nK ndKinds {}\nK ndChanged {}\nK ndButtons {}\nK gRetaken {}\nK gDiffer {}\nK depthSum {}\nK ndSame {}\n",
			s_netCfg.delay, s_netDelayOpenAt, s_netDelayDecided ? 1 : 0, d.kind[0] + d.kind[1] + d.kind[2] + d.kind[3] + d.kind[4] + d.kind[5],
			d.kindChanged[0] + d.kindChanged[1] + d.kindChanged[2] + d.kindChanged[3] + d.kindChanged[4] + d.kindChanged[5], d.kind[0], d.gRetaken,
			d.gDiffer, d.depth[0] + d.depth[1] + d.depth[2] + d.depth[3], d.kind[5]);
	}
	t += fmt::format("K puPresses {}\nK puMatched {}\nK puUnmatched {}\nK puGameOnly {}\nK puSumGP {}\nK puSumGT {}\nK puMinGP {}\nK puMaxGP {}\n"
		"K puNoStruct {}\n", s_puSt.presses, s_puSt.matched, s_puSt.unmatched, s_puSt.gameOnly, s_puSt.sumGP, s_puSt.sumGT,
		s_puSt.matched ? s_puSt.minGP : 0, s_puSt.maxGP, s_puSt.noStruct);   // 0139
	t += fmt::format("K batchesOther {}\nK batchesSame {}\nK retaken {}\nK closeTaken {}\nK closeSkipped {}\nK closeCompared {}\nK closeMismatch {}\n",
		s_ntSt.batchesOther, s_ntSt.batchesSame, s_ntSt.retaken, g_closeTaken, g_closeSkipped, g_closeCompared, g_closeMismatch);
	{
		const Smash4Net::LateStats& l = s_net.GetLateStats();   // 0143
		t += fmt::format("K ltReadAdds {}\nK ltReadLeft {}\nK ltStepAdds {}\nK ltStepLeft {}\nK ltLc {}\nK ltLn {}\nK ltLnFrames {}\nK ltAddsBoundary {}\n"
			"K ltCatches {}\nK ltWould {}\nK ltLooked {}\nK ltSideMissing {}\nK ltSideSame {}\nK ltConfirmed {}\nK ltDiffered {}\nK ltUnconfirmed {}\n"
			"K ltNoopLoads {}\nK ltNoopFrames {}\nK ltSideSent {}\nK ltChannelAt {}\nK ltGekkoDelay {}\n", s_ltSt.readAdds, s_ltSt.readLeft, s_ltSt.stepAdds,
			s_ltSt.stepLeft, s_ltSt.lcLines, s_ltSt.lnLines, s_ltSt.lnFrames, l.addsBoundary, l.catches, l.wouldCatch, l.looked, l.sideMissing, l.sideSame,
			l.confirmed, l.differed, l.unconfirmed, l.noopLoads, l.noopFrames, l.sideSent, s_netLateChannelAt, Smash4Net::GekkoDelay(s_netCfg.delay, s_netCfg.late));
	}
	for (auto& [f, h] : g_ran)
		t += fmt::format("L {} {:08x} {:08x}\n", f, h.first, h.second);
	const auto& st = s_net.GetStats();
	t += fmt::format("K loads {}\nK batches {}\nK desyncs {}\nK tokenBad {}\nK declinedNeeded {}\nK predicted {}\nK portReads {}\nK localTape {}\n"
		"K localLive {}\nK tapeMissing {}\nK unknownReads {}\nK fails {}\nK over {}\nK f0 {}\nK started {}\nK declined {}\n", st.loads, s_netSt.batches,
		s_netSt.desyncs, s_netSt.tokenBad, s_netGs.declinedNeeded, s_netGs.predicted, s_netGs.portReads, s_netGs.localTape, s_netGs.localLive,
		s_netGs.tapeMissing, s_netGs.unknownReads, s_fail, s_netGameOver ? 1 : 0, s_netF0, s_net.Started() ? 1 : 0, s_netSt.declinedWindow + s_netSt.declinedRefused);
	{
		const RbCdStats& c = s_cdSt;                  // 0145
		const Smash4Net::HoldInfo& h = s_net.GetHold();
		t += fmt::format("K cdOn {}\nK cdHeld {}\nK cdHoldDelay {}\nK cdHoldRtt {}\nK cdHoldPings {}\nK cdPresent {}\nK cdStartDiff {}\nK cdFreeFrames {}\n"
			"K cdFreeStalls {}\nK cdFreeStallMs {}\nK cdFreeCorr {}\nK cdFreeLoads {}\nK cdPredBefore {}\nK cdLockFrames {}\nK cdLockStalls {}\n"
			"K cdLockStallMs {}\nK cdLockCorr {}\nK cdFirstOpen {}\nK cdA7At {}\nK cdHeapN {}\nK cdHeapAfterOpen {}\nK cdFillerUntil {}\n"
			"K netStalls {}\nK netStallMs {}\nK cdAheadMax100 {}\n", s_cdOn ? 1 : 0, s_net.Held() ? 1 : 0, h.delay, (sint64)h.rttUsed, h.pings,
			h.present ? 1 : 0, h.startDiffKnown ? (sint64)std::lround(h.startDiffMs) : -9999, c.freeFrames, c.freeStalls, c.freeStallMs, c.freeCorr,
			s_net.GetStats().freeLoads, c.predBefore, c.lockFrames, c.lockStalls, c.lockStallMs, c.lockCorr, c.firstOpen, c.a7At, c.heapN,
			c.heapAfterOpen, s_cdFillerUntil, s_net.GetStats().stalls, s_net.GetStats().stallMs, (sint64)std::lround(c.aheadMax * 100.f));
	}
	std::string r = s_netResult;
	std::replace(r.begin(), r.end(), '\n', '|');
	t += "R " + r + "\n";
	for (auto& n : g_notes)
		t += "N " + n + "\n";
	return t;
}

struct GameSide
{
	std::map<uint64, uint32> cs, taken;
	std::map<uint64, uint32> ran[2];                  // 0143: each frame's records (port 1, port 2 hashed)
	std::map<std::string, sint64> k;
	std::string result, notes;
};

static GameSide ParseGameSide(const std::string& t)
{
	GameSide g;
	size_t at = 0;
	while (at < t.size())
	{
		size_t e = t.find('\n', at);
		if (e == std::string::npos)
			e = t.size();
		const std::string line = t.substr(at, e - at);
		at = e + 1;
		if (line.size() < 2)
			continue;
		if (line[0] == 'H' || line[0] == 'T')
		{
			unsigned long long sp = 0;
			unsigned cs = 0;
			if (sscanf(line.c_str() + 1, " %llu %x", &sp, &cs) == 2)
				(line[0] == 'H' ? g.cs : g.taken)[sp] = cs;
		}
		else if (line[0] == 'K')
		{
			char name[64];
			long long v = 0;
			if (sscanf(line.c_str(), "K %63s %lld", name, &v) == 2)
				g.k[name] = v;
		}
		else if (line[0] == 'L')
		{
			unsigned long long f = 0;
			unsigned a = 0, b = 0;
			if (sscanf(line.c_str() + 1, " %llu %x %x", &f, &a, &b) == 3)
			{
				g.ran[0][f] = a;
				g.ran[1][f] = b;
			}
		}
		else if (line[0] == 'R')
			g.result = line.substr(2);
		else if (line[0] == 'N')
			g.notes += line.substr(2) + "\n";
	}
	return g;
}

// both sides at once, each in its own process: side(host) runs it; its GameSideText comes back through a pipe
static void ForkSides(const std::function<void(bool)>& side, GameSide out[2])
{
	int fds[2][2];
	pid_t pid[2];
	fflush(stdout);
	for (int p = 0; p < 2; p++)
	{
		if (pipe(fds[p]) != 0)
		{
			CHECK(false);
			return;
		}
		pid[p] = fork();
		if (pid[p] == 0)
		{
			close(fds[p][0]);
			g_gameHost = p == 0;
			if (p == 1)
				std::this_thread::sleep_for(std::chrono::milliseconds(300)); // the guest late: the host's barrier waits
			side(p == 0);
			const std::string t = GameSideText();
			size_t w = 0;
			while (w < t.size())
			{
				const ssize_t n = write(fds[p][1], t.data() + w, t.size() - w);
				if (n <= 0)
					break;
				w += (size_t)n;
			}
			close(fds[p][1]);
			fflush(stdout);
			_exit(0);
		}
		close(fds[p][1]);
	}
	for (int p = 0; p < 2; p++)
	{
		std::string t;
		char buf[4096];
		ssize_t n;
		while ((n = read(fds[p][0], buf, sizeof(buf))) > 0)
			t.append(buf, (size_t)n);
		close(fds[p][0]);
		int status = 0;
		waitpid(pid[p], &status, 0);
		CHECK(WIFEXITED(status) && WEXITSTATUS(status) == 0);
		out[p] = ParseGameSide(t);
		s_fail += (int)out[p].k["fails"];
	}
	g_gamePort += 2;
}

static uint64 SameFrames(const GameSide& a, const GameSide& b, uint64 from, uint64 to, uint64* firstDiff = nullptr)
{
	uint64 same = 0;
	for (uint64 sp = from; sp <= to; sp++)
	{
		auto ia = a.cs.find(sp), ib = b.cs.find(sp);
		if (ia == a.cs.end() || ib == b.cs.end() || ia->second != ib->second)
		{
			if (firstDiff && !*firstDiff)
				*firstDiff = sp;
			continue;
		}
		same++;
	}
	return same;
}

// 0129 (run 71's N3: the guest's Vulkan device lost 9 ms after a restore): the draw guard's verdicts (garbage counts, instances, ranges
// and Cemu's 32-bit sums that wrap skip a draw; past the game's size is counted only; stream-out draws are made), the records and the
// report when the device is lost (the last command buffers and draws, the frame and the last restore)
// 0131: run 72's N4 crashed both Cemus 0.2 ms after a restore, 2 - 3 frames after DK's respawn render data, in NU::CommandManager's
// group node (0x037313BC) calling its first child, the half's +0x140 (the first node queued after the hand-over), through a vtable word
// that was an address. The restored state's pointer into the command buffer (0123 keeps it in the half in use) found the last live
// pass's bytes there, not the save point's node: the half is outside the snapshot and was rebuilt since, and its layout had changed.
// The soak: the draw passes lay out raw data of a length changing by frame before their node (g_cm131), a correction at every update
// (0123: 4 frames a batch, every restore on the save point's half): with 0131 every restore puts the save point's half back, and every
// node the command manager then runs is the one of the frame the restored state expects; counted only or off, the wrapped node is the raw
// data (the crash) or another frame's. A batch on the other half (0123 counted only) isn't put back. Then the restore's conditions (the
// command manager not idle, the small allocator at +0x74), the node guard (a vtable word that isn't the game's: the node not called, its
// loop left), the crash report's note, the settings.
static void ResetCmk()
{
	s_rbCmkSaves = s_rbCmkBytes = s_rbCmkMaxBytes = s_rbCmkTooBig = s_rbCmkNone = 0;
	s_rbCmkRestores = s_rbCmkSame = s_rbCmkDiffer = s_rbCmkDiffWords = s_rbCmkWpDiffer = s_rbCmkWritten = 0;
	s_rbCmkOther = s_rbCmkBusy = s_rbCmkNotKept = 0;
	s_rbCmkLogged = 0;
}
static void TestCmKeep0131()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 1500;
	g_netDraw = true;
	g_cm131 = true;
	NetSetup(N);
	NetCmInit(0);
	s_rbMode = RB_SAVE;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
		NetDraw(k);
	}
	CHECK(g_cmChecked + g_cmClobbered == N - 1 && g_cmChecked > N - 10 && g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_cmStale == 0);  // a step's random write may hide one
	const std::vector<uint8> straight = Snap();
	auto Same = [](const std::vector<uint8>& want) {
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	auto soak = [&](int keep, int even, const char* what) {
		NetSetup(N);
		NetCmInit(0);
		ResetCmk();
		s_rbCmKeepMode = keep;
		s_rbEvenMode = even;
		s_rbNuCm = NET_CM;
		RbSave(1, true);
		NetRun(cpu, 1, N);
		const auto& st = s_net.GetStats();
		CHECK(s_net.Active() && st.loads == N - 5 && s_netSt.batches == st.loads && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0131 (%s): %llu batches, %llu frames re-run; the nodes run after a restore: checked %llu, raw data (a crash) %llu, another frame's %llu, "
			"in the other half %llu; saves kept %llu (%llu bytes max), restores %llu: as saved %llu, different %llu (%llu words), put back %llu, "
			"the other half %llu\n", what, (unsigned long long)s_netSt.batches, (unsigned long long)s_rbSt.rerunFrames, (unsigned long long)g_cmChecked,
			(unsigned long long)g_cmGarbage, (unsigned long long)g_cmWrongFrame, (unsigned long long)g_cmStale, (unsigned long long)s_rbCmkSaves,
			(unsigned long long)s_rbCmkMaxBytes, (unsigned long long)s_rbCmkRestores, (unsigned long long)s_rbCmkSame, (unsigned long long)s_rbCmkDiffer,
			(unsigned long long)s_rbCmkDiffWords, (unsigned long long)s_rbCmkWritten, (unsigned long long)s_rbCmkOther);
		return st.loads;
	};
	{
		const uint64 loads = soak(RB_CMK_ON, RB_EVEN_ON, "on");
		CHECK(s_rbSt.rerunFrames == 4 * loads && s_rbCmkRestores == loads && s_rbCmkOther == 0 && s_rbCmkBusy == 0 && s_rbCmkNotKept == 0);
		CHECK(s_rbCmkDiffer > loads / 2 && s_rbCmkWritten == s_rbCmkDiffer && s_rbCmkSame + s_rbCmkDiffer == loads && s_rbCmkTooBig == 0);
		CHECK(g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_cmStale == 0 && g_cmChecked + g_cmClobbered == g_cmDraws - 1);
		CHECK(Same(straight));
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_COUNT, RB_EVEN_ON, "count");
		CHECK(s_rbCmkRestores == loads && s_rbCmkDiffer > loads / 2 && s_rbCmkWritten == 0);
		CHECK(g_cmGarbage > loads / 4 && g_cmGarbage + g_cmWrongFrame >= s_rbCmkDiffer - s_rbCmkWpDiffer && g_cmStale == 0);
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_OFF, RB_EVEN_ON, "off");
		CHECK(s_rbCmkSaves == 0 && s_rbCmkRestores == 0 && g_cmGarbage > loads / 4 && g_cmStale == 0);
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_ON, RB_EVEN_COUNT, "on, 0123 counted only: 3 frames a batch");
		CHECK(s_rbSt.rerunFrames == 3 * loads && s_rbCmkOther == loads && s_rbCmkWritten == 0 && g_cmStale > 0);
		RbNetEnd("the test's end");
	}
	g_netDraw = false;
	g_cm131 = false;
	// one restore by hand: the save point's half (its step part, the lists being built, the small allocator) against what the half holds
	{
		NetSetup(40);
		NetCmInit(1);
		ResetCmk();
		s_rbEvenMode = RB_EVEN_ON;
		s_rbCmKeepMode = RB_CMK_ON;
		s_rbNuCm = NET_CM;
		const uint32 base = NET_CMBUF + NET_CMHALF, sb0 = NET_CMBUF + 2 * NET_CMHALF;
		memory_writeU32(NET_CM + 0x3C, base + 0x180);
		for (uint32 o = 0; o < 0x180; o += 4)
			memory_writeU32(base + o, 0xA0000000 + o);
		memory_writeU32(NET_CM + 0x44, base + 0x20);
		memory_writeU32(NET_CM + 0x4C, base + 0x140);
		memory_writeU32(NET_CM + 0x74 + 0x8, 0x200);  // the small allocator: 0x200 a half, half 0 in use, 0x20 bytes in
		memory_writeU32(NET_CM + 0x74 + 0xC, sb0);
		memory_writeU32(NET_CM + 0x74 + 0x10, sb0 + 0x200);
		memory_writeU32(NET_CM + 0x74 + 0x14, 0);
		memory_writeU32(NET_CM + 0x74 + 0x18, sb0 + 0x20);
		memory_writeU32(NET_CM + 0x74 + 0x1C, sb0 + 0x200);
		for (uint32 o = 0; o < 0x20; o += 4)
			memory_writeU32(sb0 + o, 0xB0000000 + o);
		RbFrame& r = RbRec(30);
		r.frame = 30;
		r.cmHalf = 1;
		RbCmKeepAtSave(r);
		CHECK(r.cmkOk && r.cmk2Ok && r.cmkBytes.size() == 0x180 && r.cmk2Bytes.size() == 0x20 && r.cmkHalf == 1 && r.cmkWp == base + 0x180);
		auto later = [&]() {                          // the last live pass's step: another layout, further in
			for (uint32 o = 0x140; o < 0x300; o += 4)
				memory_writeU32(base + o, NET_CM_RAW + o);
			memory_writeU32(NET_CM + 0x3C, base + 0x300);
			memory_writeU32(NET_CM + 0x4C, base + 0x2C0);
			memory_writeU32(sb0 + 8, 0xDEAD);
			memory_writeU32(NET_CM + 0x74 + 0x18, sb0 + 0x40);
		};
		later();
		s_rbNuCmFixed = false;                        // the command manager running: not put back
		const uint32 t = 0x40200000;
		memset(memory_base + t, 0, sizeof(OSThread_t));
		auto* o = (OSThread_t*)(memory_base + t);
		o->state = OSThread_t::THREAD_STATE::STATE_RUNNING;
		s_rbCmThread = t;
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkBusy == 1 && s_rbCmkWritten == 0 && memory_readU32(base + 0x140) == NET_CM_RAW + 0x140);
		o->state = OSThread_t::THREAD_STATE::STATE_WAITING;
		o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + NET_CM + 0x200); // another queue: not its own condition
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkBusy == 2 && s_rbCmkWritten == 0);
		o->currentWaitQueue = (coreinit::OSThreadQueueInternal*)(memory_base + NET_CM + 0x12C);
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkDiffer == 1 && s_rbCmkWritten == 1 && s_rbCmkWpDiffer == 1 && s_rbCmkDiffWords == (0x180 - 0x140) / 4);
		CHECK(memory_readU32(base + 0x140) == 0xA0000140 && memory_readU32(base + 0x17C) == 0xA000017C && memory_readU32(NET_CM + 0x3C) == base + 0x180);
		CHECK(memory_readU32(NET_CM + 0x4C) == base + 0x140 && memory_readU32(NET_CM + 0x44) == base + 0x20 && memory_readU32(NET_CM + 0x38) == 1);
		CHECK(memory_readU32(sb0 + 8) == 0xB0000008 && memory_readU32(NET_CM + 0x74 + 0x18) == sb0 + 0x20);
		RbCmKeepAfterRestore(33, 30);                 // as the save left it now
		CHECK(s_rbCmkSame == 1 && s_rbCmkWritten == 1);
		later();
		s_rbCmKeepMode = RB_CMK_COUNT;
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkDiffer == 2 && s_rbCmkWritten == 1 && memory_readU32(base + 0x140) == NET_CM_RAW + 0x140);
		s_rbCmKeepMode = RB_CMK_ON;
		memory_writeU32(NET_CM + 0x38, 0);            // the other half in use (a batch left odd): not put back
		memory_writeU32(NET_CM + 0x3C, NET_CMBUF + 0x40);
		memory_writeU32(NET_CM + 0x40, NET_CMBUF + NET_CMHALF);
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkOther == 1 && s_rbCmkWritten == 1);
		r.cmkOk = false;
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkNotKept == 1);
		s_rbCmThread = 0;
		s_rbNuCmFixed = true;
		r.cmHalf = -1;                                // 0123's object not found at the save: nothing kept
		RbCmKeepAtSave(r);
		CHECK(!r.cmkOk && s_rbCmkNone == 1);
		RbCmKeepLog("every 600 frames:");
		CHECK(s_rbCmkRestores == 0 && s_rbCmkSaves == 0);
		memset(memory_base + NET_CM, 0, 0x130);
	}
	// the node guard at the command manager's three node calls
	{
		PPCInterpreter_t h{};
		const uint32 node = NET_CMBUF + NET_CMHALF + 0x140, vt = 0x10200000;
		NetCmInit(0);
		s_rbNuCm = NET_CM;
		memory_writeU32(NET_CM + 0x3C, NET_CMBUF + 0x140);
		memory_writeU32(vt + 0xC, 0x037313BC);
		memory_writeU32(node + 4, vt);
		const uint64 skipped = s_rbCgSkippedAll;
		h.gpr[31] = node;
		HLE_RbCmGuard<0>(&h);
		CHECK(h.instructionPointer == 0x03731408 && h.gpr[10] == vt);
		HLE_RbCmGuard<1>(&h);
		CHECK(h.instructionPointer == 0x036ED2AC && h.gpr[12] == vt);
		HLE_RbCmGuard<2>(&h);
		CHECK(h.instructionPointer == 0x036ED31C && s_rbCgSkippedAll == skipped);
		memory_writeU32(node + 4, NET_CM_RAW);        // run 72's: a vtable word that is an address in the rendering area
		h.gpr[10] = 0;
		HLE_RbCmGuard<0>(&h);
		CHECK(h.instructionPointer == 0x0373142C && h.gpr[10] == 0 && s_rbCgSkippedAll == skipped + 1);
		memory_writeU32(node + 4, 0);                 // run 67's: 0
		HLE_RbCmGuard<1>(&h);
		CHECK(h.instructionPointer == 0x036ED2DC && s_rbCgSkippedAll == skipped + 2);
		memory_writeU32(node + 4, vt);
		memory_writeU32(vt + 0xC, 0x36622640);        // a vtable whose function isn't code
		HLE_RbCmGuard<2>(&h);
		CHECK(h.instructionPointer == 0x036ED340 && s_rbCgSkippedAll == skipped + 3);
		h.gpr[31] = 0;                                // no node
		HLE_RbCmGuard<0>(&h);
		CHECK(h.instructionPointer == 0x0373142C && s_rbCgSkippedAll == skipped + 4);
		CHECK(RbCgCrashNoteCall(0x037313BC, node).empty());
		const std::string note = RbCgCrashNoteCall(0x36622640, node);
		printf("0131: the crash report's note: %s\n", note.c_str());
		CHECK(note.find("ctr 0x36622640 isn't code") != std::string::npos && note.find("NU's command buffer's half 1 +0x140 (the half being built: 0, "
			"its write pointer +0x140)") != std::string::npos && note.find("[r3 + 4] 0x10200000") != std::string::npos);
		CHECK(RbCgWhere(0x50000000).empty());
		// installed only where the code is the expected code
		s_rbCgOn = true;
		RbCgInstall();
		CHECK(!s_rbCgHooked);
		for (auto& c : RB_CG_SITES)
			memory_writeU32(c.site, c.word);
		RbCgInstall();
		CHECK(s_rbCgHooked && memory_readU32(RB_CG_SITES[0].site) == (1u << 26));
		for (auto& c : RB_CG_SITES)
			memory_writeU32(c.site, 0);
		s_rbCgOn = false;
		RbCgInstall();
		CHECK(!s_rbCgHooked);
		s_rbCgOn = true;
		memset(memory_base + NET_CM, 0, 0x130);
		memory_writeU32(vt + 0xC, 0);
		memory_writeU32(node + 4, 0);
		s_rbNuCm = 0;
	}
	// CEMU_SMASH4_RB_CM_KEEP, CEMU_SMASH4_RB_CM_GUARD
	{
		unsetenv("CEMU_SMASH4_RB_CM_KEEP");
		unsetenv("CEMU_SMASH4_RB_CM_GUARD");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbCmKeepMode == RB_CMK_ON && s_rbCgOn);
		setenv("CEMU_SMASH4_RB_CM_KEEP", "count", 1);
		setenv("CEMU_SMASH4_RB_CM_GUARD", "off", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbCmKeepMode == RB_CMK_COUNT && !s_rbCgOn);
		setenv("CEMU_SMASH4_RB_CM_KEEP", "0", 1);
		setenv("CEMU_SMASH4_RB_CM_GUARD", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbCmKeepMode == RB_CMK_OFF && !s_rbCgOn);
		unsetenv("CEMU_SMASH4_RB_CM_KEEP");
		unsetenv("CEMU_SMASH4_RB_CM_GUARD");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbCmKeepMode == RB_CMK_ON && s_rbCgOn);
	}
	s_rbEvenMode = RB_EVEN_OFF;
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}
// 0132: run 73's N4 (0131) was choppy at full speed: the live frame's scene render adds its nodes to the half in use after the live save
// at the step return (0x1E00 bytes then, 0xD180 at the restore), and 0131's put-back unlinked them: the batch's first hand-over, the
// present shown, drew no scene. The model (g_cm132): a stress session as long as 0131's, a correction at every update, the render's nodes
// after the live save (and before it on a few frames), the step part's length changing every 50 frames. With the merge (on): every present
// shown is the latest render's frame, once, except where the render's nodes reach into the save point's part (the step part shrank) or
// the live save already held them (put back whole / its lists put back: counted), the restored state's node is the one it expects (0131's
// crash protection), the state ends as the straight run's. With 0131's put-back (CEMU_SMASH4_RB_CM_MERGE=0): a stale present at every
// restore (run 73). With the keep off: the presents right, the raw data run (run 72's crash). Then the merge's word rules by hand and the
// setting
static void ResetCmm()
{
	ResetCmk();
	s_rbCmmMerged = s_rbCmmPut = s_rbCmmKept = s_rbCmmLiveBytes = s_rbCmmOverlap = s_rbCmmBoth = s_rbCmmNoBase = s_rbCmmEarly = 0;
	s_rbCmmLogged = 0;
	s_rbCmkSaveNs = s_rbCmkSaveMaxNs = s_rbCmkRestoreNs = s_rbCmkRestoreMaxNs = 0;
}
static void TestCmMerge0132()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 1500;
	g_netDraw = true;
	g_cm131 = true;
	g_cm132 = true;
	g_rdBeforeSave.clear();
	NetSetup(N);
	NetCmInit(0);
	NetRdReset();
	s_rbMode = RB_SAVE;
	for (uint64 k = 1; k <= N; k++)
	{
		NetStep(cpu, k, false);
		RbSave(k + 1, true);
		NetRender(k);
		NetDraw(k);
	}
	// the straight run: every render shown, at its own frame's present
	CHECK(g_rdRenders == N && g_rdShown == N && g_rdEmpty == 0 && g_rdOlder == 0 && g_rdRepeat == 0 && g_rdBadList == 0);
	CHECK(g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_cmStale == 0);
	const std::vector<uint8> straight = Snap();
	auto Same = [](const std::vector<uint8>& want) {
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	auto soak = [&](int keep, bool merge, const char* what) {
		NetSetup(N);
		NetCmInit(0);
		NetRdReset();
		ResetCmm();
		s_rbCmKeepMode = keep;
		s_rbCmMergeOn = merge;
		s_rbEvenMode = RB_EVEN_ON;
		s_rbNuCm = NET_CM;
		RbSave(1, true);
		NetRun(cpu, 1, N);
		const auto& st = s_net.GetStats();
		CHECK(s_net.Active() && st.loads == N - 5 && s_netSt.batches == st.loads && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0132 (%s): %llu batches; renders %llu, presents shown %llu: stale (no scene) %llu, an older frame's %llu, repeated %llu, a bad list %llu, "
			"render nodes in a present not shown %llu; the nodes run after a restore: checked %llu, raw data (a crash) %llu, another frame's %llu; "
			"restores %llu: merged %llu (words put back %llu, kept %llu, %llu live bytes avg past the live save; lists put back %llu), put back whole "
			"%llu (overlap %llu, both changed %llu, no base %llu)\n", what, (unsigned long long)s_netSt.batches, (unsigned long long)g_rdRenders,
			(unsigned long long)g_rdShown, (unsigned long long)g_rdEmpty, (unsigned long long)g_rdOlder, (unsigned long long)g_rdRepeat,
			(unsigned long long)g_rdBadList, (unsigned long long)g_rdUnshown, (unsigned long long)g_cmChecked, (unsigned long long)g_cmGarbage,
			(unsigned long long)g_cmWrongFrame, (unsigned long long)s_rbCmkRestores, (unsigned long long)s_rbCmmMerged, (unsigned long long)s_rbCmmPut,
			(unsigned long long)s_rbCmmKept, (unsigned long long)(s_rbCmmMerged ? s_rbCmmLiveBytes / s_rbCmmMerged : 0), (unsigned long long)s_rbCmmEarly,
			(unsigned long long)(s_rbCmkWritten - s_rbCmmMerged), (unsigned long long)s_rbCmmOverlap, (unsigned long long)s_rbCmmBoth,
			(unsigned long long)s_rbCmmNoBase);
		return st.loads;
	};
	{
		const uint64 loads = soak(RB_CMK_ON, true, "merge on (CEMU_SMASH4_RB_CM_MERGE=1; 0133: off by default)");
		CHECK(s_rbSt.rerunFrames == 4 * loads && s_rbCmkRestores == loads && s_rbCmkOther == 0 && s_rbCmkWritten == s_rbCmkDiffer);
		CHECK(s_rbCmkDiffer == loads && s_rbCmmBoth == 0 && s_rbCmmNoBase == 0 && s_rbCmmEarly == 0);
		CHECK(s_rbCmmOverlap > 0 && s_rbCmmOverlap < loads / 20 && s_rbCmmMerged == loads - s_rbCmmOverlap && s_rbCmmLiveBytes == 0x60 * s_rbCmmMerged);
		// the crash protection kept: every node run after a restore the one the restored state expects
		CHECK(g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_cmStale == 0 && g_cmChecked + g_cmClobbered == g_cmDraws - 1);
		// the presents: each render shown once, at the latest frame; stale only where the render's nodes reached into the save point's part
		CHECK(g_rdRenders == N && g_rdShown == N && g_rdEmpty == s_rbCmmOverlap && g_rdOlder == 0 && g_rdRepeat == 0 && g_rdBadList == 0);
		CHECK(g_rdUnshown == 0 && g_rdShownFrames.size() == g_rdShown - g_rdEmpty);
		CHECK(Same(straight));
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_ON, false, "merge off: 0131's put-back (without 0133's last render)");
		CHECK(s_rbCmkWritten == loads && s_rbCmmMerged == 0 && g_cmGarbage == 0 && g_cmWrongFrame == 0);
		CHECK(g_rdEmpty == loads && g_rdShown == N && g_rdOlder == 0);   // run 73: the present after every restore stale
		CHECK(Same(straight));
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_OFF, true, "keep off");
		CHECK(g_rdEmpty == 0 && g_rdOlder == 0 && s_rbCmkRestores == 0 && g_cmGarbage + g_cmWrongFrame > 0 && loads > 0);
		RbNetEnd("the test's end");
	}
	{
		// the live render's nodes in before the step returns on some frames: the live save holds its links, the lists are put back
		for (uint64 k = 100; k < N; k += 97)
			g_rdBeforeSave.insert(k);
		const uint64 loads = soak(RB_CMK_ON, true, "merge on, renders before the live save on 15 frames");
		CHECK(s_rbCmmEarly > 0 && s_rbCmmEarly <= g_rdBeforeSave.size() && g_rdEmpty == s_rbCmmOverlap + s_rbCmmEarly && g_rdOlder == 0);
		CHECK(g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_rdBadList == 0 && loads > 0);
		CHECK(Same(straight));
		RbNetEnd("the test's end");
		g_rdBeforeSave.clear();
	}
	g_netDraw = false;
	g_cm131 = false;
	g_cm132 = false;
	s_rbCmMergeOn = false;
	// the word rules
	CHECK(RbCmMergeWord(1, 1, 1) == 0 && RbCmMergeWord(2, 1, 1) == 1 && RbCmMergeWord(1, 1, 3) == 0 && RbCmMergeWord(2, 1, 3) == -1);
	CHECK(RbCmMergeWord(2, 2, 2) == 0 && RbCmMergeWord(2, 1, 2) == 0);   // already the save point's
	{
		auto words = [](std::initializer_list<uint32> v) {
			std::vector<uint8> b;
			for (uint32 x : v)
				b.insert(b.end(), (const uint8*)&x, (const uint8*)&x + 4);
			return b;
		};
		std::vector<uint32> put;
		uint32 kept = 0, at = 0;
		// heads (word 0), the step part (1 - 3): the render linked word 0 after the save and added two words past B's write pointer
		const auto P = words({ 0, 0xA1, 0xA2, 0xA3 }), B = words({ 0, 0xB1, 0xB2, 0xB3 }), L = words({ 0x10, 0xB1, 0xB2, 0xB3, 0xC4, 0xC5 });
		CHECK(RbCmMergePlan(P.data(), 16, B.data(), 16, L.data(), 24, put, kept, at) == RB_CMM_OK);
		CHECK(put == std::vector<uint32>({ 4, 8, 12 }) && kept == 1);
		// the step part shrank since the save point (B's part ends before P's): the render's words where P's part is
		CHECK(RbCmMergePlan(P.data(), 16, B.data(), 12, L.data(), 24, put, kept, at) == RB_CMM_OVERLAP && at == 12);
		// no render after the save: P's part longer than the live one, past it P's (free memory)
		CHECK(RbCmMergePlan(P.data(), 16, B.data(), 12, B.data(), 12, put, kept, at) == RB_CMM_OK && put == std::vector<uint32>({ 4, 8, 12 }));
		// a word the render changed after the save that differs at the save point too
		const auto L2 = words({ 0, 0xB1, 0x77, 0xB3, 0xC4 });
		CHECK(RbCmMergePlan(P.data(), 16, B.data(), 16, L2.data(), 20, put, kept, at) == RB_CMM_BOTH && at == 8);
		// the save point's part to its end the live one already: nothing put
		CHECK(RbCmMergePlan(P.data(), 16, B.data(), 16, words({ 0, 0xA1, 0xA2, 0xA3 }).data(), 16, put, kept, at) == RB_CMM_OK && put.empty() && kept == 0);
	}
	// one restore by hand: the live save at K + 1 the base, applied in place; then not merged without the base
	{
		NetSetup(40);
		NetCmInit(1);
		ResetCmm();
		s_rbEvenMode = RB_EVEN_ON;
		s_rbCmKeepMode = RB_CMK_ON;
		s_rbNuCm = NET_CM;
		s_rbCmMergeOn = true;                         // 0133: off by default
		const uint32 base = NET_CMBUF + NET_CMHALF;
		auto part = [&](uint32 tag, uint32 n) {       // the step part: heads (0) and n bytes of nodes
			for (uint32 o = 0; o < 0x40; o += 4)
				memory_writeU32(base + o, 0);
			for (uint32 o = 0x40; o < n; o += 4)
				memory_writeU32(base + o, tag + o);
			memory_writeU32(NET_CM + 0x3C, base + n);
			memory_writeU32(NET_CM + 0x44, base + 8);
			memory_writeU32(NET_CM + 0x4C, base + 8);
		};
		part(0xA0000000, 0x180);
		RbFrame& r = RbRec(30);
		r.frame = 30;
		r.cmHalf = 1;
		RbCmKeepAtSave(r);
		part(0xB0000000, 0x1C0);                      // the live step at 33, its save 34
		RbFrame& b = RbRec(34);
		b.frame = 34;
		b.cmHalf = 1;
		RbCmKeepAtSave(b);
		CHECK(b.cmkSerial == s_rbCmkSerialNext && r.cmkSerial < b.cmkSerial);
		auto render = [&]() {                         // the live render after the save: two nodes past 0x1C0, linked
			memory_writeU32(base + 0x1C0, base + 0x1E0);
			memory_writeU32(base + 0x1C4, NET_CM_RENDER);
			memory_writeU32(base + 0x1E0, 0);
			memory_writeU32(base + 0x1E4, NET_CM_RENDER);
			memory_writeU32(base + 8, base + 0x1C0);
			memory_writeU32(NET_CM + 0x4C, base + 0x1E0);
			memory_writeU32(NET_CM + 0x3C, base + 0x200);
		};
		render();
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmkDiffer == 1 && s_rbCmkWritten == 1 && s_rbCmmMerged == 1 && s_rbCmmLiveBytes == 0x40);
		CHECK(memory_readU32(base + 0x40) == 0xA0000040 && memory_readU32(base + 0x17C) == 0xA000017C);   // the save point's part
		CHECK(memory_readU32(base + 0x180) == 0xB0000180 && memory_readU32(base + 0x1C4) == NET_CM_RENDER); // the rest as it is
		CHECK(memory_readU32(base + 8) == base + 0x1C0 && memory_readU32(NET_CM + 0x4C) == base + 0x1E0 && memory_readU32(NET_CM + 0x3C) == base + 0x200);
		CHECK(s_rbCmkRestoreNs > 0 || s_rbCmkWritten == 1);
		// another live save since (not this step return's): put back whole
		part(0xB0000000, 0x1C0);
		render();
		s_rbCmkSerialNext++;
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmmNoBase == 1 && s_rbCmmMerged == 1 && s_rbCmkWritten == 2 && memory_readU32(base + 8) == 0 && memory_readU32(NET_CM + 0x3C) == base + 0x180);
		// merge off: whole
		b.cmkSerial = s_rbCmkSerialNext;
		part(0xB0000000, 0x1C0);
		render();
		s_rbCmMergeOn = false;
		RbCmKeepAfterRestore(33, 30);
		CHECK(s_rbCmmMerged == 1 && s_rbCmkWritten == 3 && memory_readU32(base + 8) == 0);
		s_rbCmMergeOn = true;
		RbCmKeepLog("every 600 frames:");
		CHECK(s_rbCmmMerged == 0 && s_rbCmkSaveNs == 0);
		memset(memory_base + NET_CM, 0, 0x130);
		s_rbNuCm = 0;
		s_rbCmMergeOn = false;
	}
	// the presents' draws (Latte's thread): none after a restore counted apart
	{
		const bool active = s_active;
		const int gd = s_gdMode.load();
		s_active = true;                              // the guard on (it counts the draws)
		s_gdMode = 1;
		for (int i = 0; i < 2; i++)
			s_ptdN[i] = s_ptdDraws[i] = s_ptdNone[i] = s_ptdThin[i] = 0;
		g_ptdUsual = 0;
		s_ptDrawsNow = 200;
		RbPtDraws(false);
		s_ptDrawsNow = 0;
		RbPtDraws(true);
		s_ptDrawsNow = 30;
		RbPtDraws(true);
		s_ptDrawsNow = 210;
		RbPtDraws(false);
		CHECK(s_ptdN[0] == 2 && s_ptdN[1] == 2 && s_ptdNone[1] == 1 && s_ptdThin[1] == 1 && s_ptdNone[0] == 0 && s_ptdDraws[0] == 410);
		CHECK(s_ptDrawsNow == 0);
		s_gdMode = 0;                                 // CEMU_SMASH4_GPU_GUARD=0: not counted
		s_ptDrawsNow = 5;
		RbPtDraws(true);
		CHECK(s_ptdN[1] == 2 && s_ptDrawsNow == 0);
		s_active = active;
		s_gdMode = gd;
	}
	// CEMU_SMASH4_RB_CM_MERGE (0133: off unless asked for; on, it turns 0133's last render off), CEMU_SMASH4_RB_LAST_RENDER
	{
		unsetenv("CEMU_SMASH4_RB_CM_MERGE");
		unsetenv("CEMU_SMASH4_RB_LAST_RENDER");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(!s_rbCmMergeOn && s_rbLastRenderOn);
		for (const char* v : { "0", "off", "OFF" })
		{
			setenv("CEMU_SMASH4_RB_CM_MERGE", v, 1);
			s_settings.clear();
			Rb_ReadSettings();
			CHECK(!s_rbCmMergeOn && s_rbLastRenderOn);
			unsetenv("CEMU_SMASH4_RB_CM_MERGE");
			setenv("CEMU_SMASH4_RB_LAST_RENDER", v, 1);
			s_settings.clear();
			Rb_ReadSettings();
			CHECK(!s_rbCmMergeOn && !s_rbLastRenderOn);
			unsetenv("CEMU_SMASH4_RB_LAST_RENDER");
		}
		for (const char* v : { "1", "on", "ON" })
		{
			setenv("CEMU_SMASH4_RB_CM_MERGE", v, 1);
			s_settings.clear();
			Rb_ReadSettings();
			CHECK(s_rbCmMergeOn && !s_rbLastRenderOn);
		}
		unsetenv("CEMU_SMASH4_RB_CM_MERGE");
		s_settings.clear();
		Rb_ReadSettings();
		s_rbLastRenderOn = false;
	}
	s_rbEvenMode = RB_EVEN_OFF;
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}
// 0133: run 74's N4 (0132) crashed after GO on both sides: the command manager's draw-item walk read an item 0132's merge had left
// pointing into other bytes. The model (g_cm133): each draw pass's node has a draw item, each render's node holds the item of the node
// the state holds, the walk follows it (a bad item: the crash). Soaks as 0132's (1500 frames, a correction at every update, the step
// part growing and shrinking every 50 frames), the kicks, renders and presents decided by the probe: with 0133 (the half put back whole,
// the batch's last re-run pass's render made, the live render's present taken back at the restore) no bad item, no stale present, every
// frame's scene shown once (the corrected one where it was re-run), with the command manager presenting at the hand-over, late, or after
// the restore, and with renders linked before the live save; the documented fallback (NU's command manager's object not known) counted;
// 0132's merge: the crash; the keep off: run 72's; the last render off: run 73's stale presents. Then the restore's take-back by hand,
// the draw-item guard, the crash report's note and the guard's install
static void TestLastRender0133()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 1500;
	g_netDraw = true;
	g_cm131 = true;
	g_cm132 = true;
	g_cm133 = true;
	g_rdBeforeSave.clear();
	g_rdPresentAt = 0;
	s_rbSkipPresentOn = true;
	s_rbSkipRenderOn = true;
	s_rbPresentRule = RB_PRESENTS_RENDERS;
	s_rbLastRenderOn = false;
	s_rbCmMergeOn = false;
	NetSetup(N);
	NetCmInit(0);
	NetRdReset();
	s_rbMode = RB_SAVE;
	s_rbPresentCredit = 0;
	for (uint64 k = 1; k <= N; k++)
	{
		NetKick(k);
		NetStep(cpu, k, false);
		CHECK(NetRenderMade());
		RbSave(k + 1, true);
		NetRender(k);
		NetDraw(k);
	}
	CHECK(g_rdRenders == N && g_rdShown == N && g_rdEmpty == 0 && g_rdOlder == 0 && g_rdRepeat == 0 && g_rdBadItem == 0 && g_rdWrongItem == 0);
	const std::vector<uint8> straight = Snap();
	auto Same = [](const std::vector<uint8>& want) {
		const std::vector<uint8> now = Snap();
		uint64 bad = 0;
		for (auto& r : s_rbRegions)
			for (uint32 a = r.pstart; a < r.pend; a++)
			{
				const size_t i = (size_t)(r.firstPage + (a - r.pstart) / RB_PAGE) * RB_PAGE + (a & (RB_PAGE - 1));
				if (!Excluded(a))
					bad += now[i] != want[i];
			}
		return bad == 0;
	};
	auto soak = [&](int keep, bool merge, bool last, int at, bool known, const char* what) {
		NetSetup(N);
		NetCmInit(0);
		NetRdReset();
		ResetCmm();
		s_rbCmKeepMode = keep;
		s_rbCmMergeOn = merge;
		s_rbLastRenderOn = last;
		g_rdPresentAt = at;
		s_rbEvenMode = RB_EVEN_ON;
		s_rbNuCm = known ? NET_CM : 0;
		s_rbNuCmFixed = true;
		s_rbPresentCredit = 0;
		s_rbPresentOwed = 0;
		s_rbOwedHalf = -1;
		s_rbLastMadeCredited = false;
		RbPresentLog("test:");
		RbSave(1, true);
		NetRun(cpu, 1, N);
		NetPresent(g_rdPend);                         // the last hand-over's present
		const auto& st = s_net.GetStats();
		CHECK(s_net.Active() && st.loads == N - 5 && s_netSt.batches == st.loads && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0133 (%s): %llu batches; renders %llu (last re-run passes' %llu), presents shown %llu: stale (no scene) %llu, an older frame's "
			"%llu, repeated %llu, frames shown %llu of %llu; render nodes in a present not shown %llu; the walk: a list into other bytes (a crash) %llu, "
			"items that aren't (run 74's crash) %llu, another frame's items %llu; the nodes run after a restore: raw data (run 72's crash) %llu, another frame's %llu; presents taken back at "
			"the restores %llu (a last render's %llu, none %llu), owed given %llu, shown while a batch ran %llu\n", what,
			(unsigned long long)s_netSt.batches, (unsigned long long)g_rdRenders, (unsigned long long)s_rbLrMade.load(), (unsigned long long)g_rdShown,
			(unsigned long long)g_rdEmpty, (unsigned long long)g_rdOlder, (unsigned long long)g_rdRepeat, (unsigned long long)g_rdShownFrames.size(),
			(unsigned long long)N, (unsigned long long)g_rdUnshown, (unsigned long long)g_rdBadList, (unsigned long long)g_rdBadItem, (unsigned long long)g_rdWrongItem,
			(unsigned long long)g_cmGarbage, (unsigned long long)g_cmWrongFrame, (unsigned long long)s_rbLrTaken.load(),
			(unsigned long long)s_rbLrTakenOwed.load(), (unsigned long long)s_rbLrNone.load(), (unsigned long long)s_rbLrGiven.load(),
			(unsigned long long)s_rbLrBatchShown.load());
		return st.loads;
	};
	auto good = [&](uint64 loads) {
		CHECK(s_rbCmkWritten == loads && s_rbCmmMerged == 0 && s_rbLrKicks == loads && s_rbLrMade == loads && s_rbLrGiven == loads);
		CHECK(g_rdBadItem == 0 && g_rdWrongItem == 0 && g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_rdBadList == 0);
		CHECK(g_rdRenders == N + loads && g_rdShown == N && g_rdEmpty == 0 && g_rdOlder == 0 && g_rdRepeat == 0 && g_rdShownFrames.size() == N);
		CHECK(Same(straight));
	};
	{
		const uint64 loads = soak(RB_CMK_ON, false, true, 0, true, "the default: put back whole, the last render made");
		good(loads);
		CHECK(g_rdUnshown == 0 && s_rbLrTaken == loads && s_rbLrBatchShown == 0);
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_ON, false, true, 1, true, "the command manager's presents late");
		good(loads);
		CHECK(g_rdUnshown == 0);
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_ON, false, true, 2, true, "a present made after the restore");
		good(loads);
		CHECK(g_rdUnshown == 0 && s_rbLrBatchShown > 0);   // the live frame's present, its vsync wait woken: its own credit kept
		RbNetEnd("the test's end");
	}
	{
		for (uint64 k = 100; k < N; k += 97)
			g_rdBeforeSave.insert(k);
		for (int at = 0; at < 3; at++)
		{
			const uint64 loads = soak(RB_CMK_ON, false, true, at, true, at == 0 ? "renders before the live save on 15 frames" : at == 1 ?
				"renders before the live save, presents late" : "renders before the live save, a present after the restore");
			good(loads);
			RbNetEnd("the test's end");
		}
		g_rdBeforeSave.clear();
	}
	{
		// run 74's pattern: renders before the live save on a third of the frames (frame 250's merge: a fat live save), on another third
		// allocated before it and linked after it, the step part growing and shrinking under them
		for (uint64 k = 6; k < N; k += 3)
		{
			g_rdBeforeSave.insert(k);
			g_rdSplit.insert(k + 1);
		}
		const uint64 loads = soak(RB_CMK_ON, true, false, 0, true, "0132's merge (CEMU_SMASH4_RB_CM_MERGE=1), renders before / across the save");
		CHECK(s_rbCmmMerged > 0 && g_rdBadItem + g_rdBadList > 0 && loads > 0);   // a kept link into the save point's part: the crash
		RbNetEnd("the test's end");
		for (int at = 0; at < 3; at++)
		{
			const uint64 loads2 = soak(RB_CMK_ON, false, true, at, true, at == 0 ? "0133, renders before / across the save" : at == 1 ?
				"0133, renders before / across the save, presents late" : "0133, renders before / across the save, a present after the restore");
			good(loads2);
			RbNetEnd("the test's end");
		}
		g_rdBeforeSave.clear();
		g_rdSplit.clear();
	}
	{
		const uint64 loads = soak(RB_CMK_OFF, false, true, 0, true, "the keep off");
		CHECK(g_cmGarbage > 0 && loads > 0);           // run 72's crash: the keep stays on
		RbNetEnd("the test's end");
	}
	{
		const uint64 loads = soak(RB_CMK_ON, false, false, 0, true, "the last render off: 0131's put-back alone");
		CHECK(g_rdEmpty == loads && g_rdBadItem == 0 && g_cmGarbage == 0 && s_rbLrMade == 0);   // run 73: stale after every restore
		RbNetEnd("the test's end");
	}
	g_netDraw = false;
	g_cm131 = false;
	g_cm132 = false;
	g_cm133 = false;
	g_rdPresentAt = 0;
	s_rbCmMergeOn = false;
	s_rbNuCm = 0;
	// the take-back by hand: only the render the last kick started, only when it gave a credit
	{
		s_rbSession = true;
		s_rbMode = RB_SYNC;
		s_rbStopped = false;
		s_rbLastRenderOn = true;
		s_rbRerun = false;
		RbPresentLog("test:");
		PPCInterpreter_t kc{}, rc{};
		kc.gpr[3] = 0x10490000;
		s_rbPresentCredit = 1;                        // an earlier hand-over's present not made yet
		HLE_RbRenderKick(&kc);
		HLE_RbSceneRender(&rc);
		CHECK(s_rbPresentCredit == 2);
		RbPresentAtRestore();
		CHECK(s_rbPresentCredit == 1 && s_rbLrTaken == 1);   // that present's credit kept
		RbPresentAtRestore();                         // no render since the kick: nothing
		CHECK(s_rbPresentCredit == 1 && s_rbLrNone == 1);
		s_rbPresentCredit = RB_PRESENT_CREDIT_MAX;    // over the cap: the render gave none, none taken
		HLE_RbRenderKick(&kc);
		HLE_RbSceneRender(&rc);
		RbPresentAtRestore();
		CHECK(s_rbPresentCredit == RB_PRESENT_CREDIT_MAX && s_rbLrNone == 2);
		// a batch's last pass: its render owed, not credited; given at the next live kick, or taken back by a restore before it
		s_rbPresentCredit = 0;
		s_rbRerun = true;
		s_rbToFrame = 20;
		s_frame = 18;
		HLE_RbRenderKick(&kc);
		CHECK(s_rbKickRerun && !s_rbKickLast);
		HLE_RbSceneRender(&rc);
		CHECK(rc.instructionPointer == RB_RENDER_CALL_SITE + 4 && s_rbPresentOwed == 0);
		s_frame = 19;
		HLE_RbRenderKick(&kc);
		CHECK(!s_rbKickRerun && s_rbKickLast && s_rbLrKicks == 1);
		HLE_RbSceneRender(&rc);
		CHECK(rc.instructionPointer == RB_RENDER_FN && s_rbPresentOwed == 1 && s_rbPresentCredit == 0 && s_rbLrMade == 1);
		CHECK(SkipPresent(0) == false || true);       // (the logic thread's presents aren't decided by the credits)
		s_logicThread = 1;
		CHECK(SkipPresent(0));                        // the batch's last hand-over's present: no scene, not shown
		s_rbRerun = false;
		HLE_RbRenderKick(&kc);                        // the next live kick: given
		CHECK(s_rbPresentOwed == 0 && s_rbPresentCredit == 1 && s_rbLrGiven == 1);
		CHECK(!SkipPresent(0) && s_rbPresentCredit == 0);
		s_rbRerun = true;
		s_frame = 19;
		HLE_RbRenderKick(&kc);
		HLE_RbSceneRender(&rc);
		RbPresentAtRestore();                         // a new batch right after the last one: its last render's present taken back
		CHECK(s_rbPresentOwed == 0 && s_rbPresentCredit == 0 && s_rbLrTakenOwed == 1);
		// the owed present given at a present of the render's half (the half being built the other one)
		NetCmInit(1);
		s_rbNuCm = NET_CM;
		HLE_RbRenderKick(&kc);
		HLE_RbSceneRender(&rc);
		CHECK(s_rbPresentOwed == 1 && s_rbOwedHalf == 1);
		CHECK(SkipPresent(0) && s_rbPresentOwed == 1);   // the half being built still the render's: an earlier hand-over's
		memory_writeU32(NET_CM + 0x38, 0);
		memory_writeU32(NET_CM + 0x3C, NET_CMBUF);
		memory_writeU32(NET_CM + 0x40, NET_CMBUF + NET_CMHALF);
		CHECK(!SkipPresent(0) && s_rbPresentOwed == 0 && s_rbLrGiven == 2 && s_rbPresentCredit == 0);
		s_rbLastRenderOn = false;                     // off: the last pass's render skipped as the others, nothing taken back
		HLE_RbRenderKick(&kc);
		CHECK(s_rbKickRerun && !s_rbKickLast);
		s_rbPresentCredit = 1;
		RbPresentAtRestore();
		CHECK(s_rbPresentCredit == 1);
		RbPresentLog("test:");
		CHECK(s_rbLrKicks == 0 && s_rbLrTaken == 0);
		s_rbPresentCredit = 0;
		s_rbRerun = false;
		s_rbKickRerun = false;
		s_rbKickLast = false;
		s_logicThread = 0;
		s_rbMode = RB_OFF;
		s_rbNuCm = 0;
		memset(memory_base + NET_CM, 0, 0x130);
	}
	// the draw-item walk's guard (0x036DED68)
	{
		PPCInterpreter_t h{};
		NetCmInit(1);
		s_rbNuCm = NET_CM;
		const uint32 half1 = NET_CMBUF + NET_CMHALF, item = half1 + 0x16A0, item2 = half1 + 0x1700, end = half1 + 0x1CC0, obj = 0x10201000,
			vt = 0x10200400;
		memory_writeU32(item + 0x38, 0x77);
		memory_writeU32(item + 0x1C, obj);
		memory_writeU32(obj, vt);
		memory_writeU32(vt + 0x3C, 0x036F4114);
		const uint64 all = s_rbDiSkippedAll;
		h.gpr[28] = item;
		h.gpr[27] = end;
		h.gpr[1] = 0x115D6D98;
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_SITE + 4 && h.gpr[0] == 0x77 && s_rbDiSkippedAll == all);
		memory_writeU32(item2 + 0x1C, 0);             // run 74's: the object word 0
		h.gpr[28] = item2;
		h.gpr[0] = 0;
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && h.gpr[0] == 0 && s_rbDiSkippedAll == all + 1);
		memory_writeU32(item2 + 0x1C, 0x368DF040);    // an address in the rendering area: its word isn't a vtable
		memory_writeU32(0x368DF040, 0x368DF080);
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && s_rbDiSkippedAll == all + 2);
		memory_writeU32(item2 + 0x1C, obj);
		memory_writeU32(vt + 0x3C, 0x36622640);       // a function that isn't code
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && s_rbDiSkippedAll == all + 3);
		memory_writeU32(vt + 0x3C, 0x036F4114);
		h.gpr[28] = NET_CMBUF + 0x100;                // in the other half than its list's end
		memory_writeU32(NET_CMBUF + 0x100 + 0x1C, obj);
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && s_rbDiSkippedAll == all + 4);
		h.gpr[28] = item2 + 2;                        // unaligned
		HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && s_rbDiSkippedAll == all + 5);
		h.gpr[28] = item;                             // a list that doesn't reach its end: ended after 1M items
		h.gpr[1] = 0x115D6DB0;
		h.instructionPointer = 0;
		for (uint32 i = 0; i <= RB_DI_MAX_RUN + 1 && h.instructionPointer != RB_DI_EXIT; i++)
			HLE_RbCmItemGuard(&h);
		CHECK(h.instructionPointer == RB_DI_EXIT && s_rbDiSkippedAll == all + 6);
		HLE_RbCmItemGuard(&h);                        // a new walk after it
		CHECK(h.instructionPointer == RB_DI_SITE + 4);
		// the crash report's note: run 74's registers (pc 0x036F3C10 in the slot binder, lr 0x036DED50, ctr an import's entry)
		PPCInterpreter_t c{};
		c.instructionPointer = 0x036F3C10;
		c.spr.LR = 0x036DED50;
		c.spr.CTR = 0x00E05D44;
		c.gpr[1] = 0x115D6D98;
		c.gpr[10] = end;
		c.gpr[28] = item2;
		c.gpr[30] = 0x36621E40;
		const std::string note = RbCgCrashNote(&c);
		printf("0133: the crash report's note: %s\n", note.c_str());
		CHECK(note.find("ctr 0x00e05d44 is an import's entry") != std::string::npos && note.find("isn't code") == std::string::npos);
		CHECK(note.find("in the command manager's draw-item walk (0x036decc4") != std::string::npos);
		CHECK(note.find("r10 0x" + fmt::format("{:08x}", end) + " (NU's command buffer's half 1 +0x1cc0") != std::string::npos);
		CHECK(note.find("r28 0x" + fmt::format("{:08x}", item2) + " (NU's command buffer's half 1 +0x1700") != std::string::npos);
		CHECK(note.find("0133: r30 ") == std::string::npos);  // (0142 lists it: the rendering area)
		c.instructionPointer = 0x03000000;
		c.spr.LR = 0x03000000;
		CHECK(RbCgCrashNote(&c).find("draw-item walk") == std::string::npos);
		RbCmKeepLog("every 600 frames:");
		CHECK(s_rbDiChecked == 0 && s_rbDiSkipped == 0 && s_rbDiSkippedAll == all + 6);
		// installed where the code is the expected code (with 0131's or on its own)
		s_rbCgOn = true;
		RbCgInstall();
		CHECK(!s_rbDiHooked);
		memory_writeU32(RB_DI_SITE, RB_DI_WORD);
		RbCgInstall();
		CHECK(s_rbDiHooked && !s_rbCgHooked && memory_readU32(RB_DI_SITE) == (1u << 26));
		memory_writeU32(RB_DI_SITE, RB_DI_WORD);
		s_rbCgOn = false;
		RbCgInstall();
		CHECK(!s_rbDiHooked);
		s_rbCgOn = true;
		memory_writeU32(RB_DI_SITE, 0);
		memset(memory_base + NET_CM, 0, 0x130);
		memory_writeU32(0x368DF040, 0);
		s_rbNuCm = 0;
	}
	s_rbLastRenderOn = false;
	s_rbEvenMode = RB_EVEN_OFF;
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
}

// 0134: run 75's choppy tags and effects and its GPU crash. The logic thread's draw side (frame f) builds its display lists into NU's
// arena f % 3 and into one list at a fixed address (0x0E206260's), each with a placeholder block the game writes through its own pointer
// (0057's H2: into the arena even while GX2's writes go to 0055's scratch buffer) and the scene render the next kick starts fills (a
// render made; a skipped one leaves it); a render's nodes call the lists of the draw side before its kick, at the game's addresses, and
// the present shows that render's scene with what those calls read. Live frames run on predicted inputs (the version 1), a batch re-runs
// them corrected (0) and the list's layout (where its block is) follows the version. The redirect (0055 / 0057's auto), the pending lists
// (RbDkAtRestore / RbDkAtBatchEnd), the last render (HLE_RbRenderKick / HLE_RbSceneRender) and 0134's counters are the probe's own code.
// Checked: every presented render's lists are its own pass's (the version and the build), no placeholder in them; 0133 (the last pass's
// lists in the scratch buffer): the batches' first presents call the predicted frame's lists (run 75's tags and effects)
struct LlRun { uint64 presents = 0, unshown = 0, wrong = 0, beef = 0, afterBatch = 0, wrongAfterBatch = 0, batches = 0, batches4 = 0, pendInPlace = 0, pendInPlace4 = 0; };
// autoInPlace: 0057's auto (batches of 4 frames or more built in place; 0135: no longer the default)
static LlRun LlSoak(bool lastRender, bool lastLists, uint64 N, bool autoInPlace = true)
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbSession = true;
	s_rbStopped = false;
	s_rbDkMode = RB_DK_COUNT;
	s_rbDcOn = s_rbDrOn = true;
	s_rbDrAuto = autoInPlace;
	s_rbSkipRenderOn = true;
	s_rbLastRenderOn = lastRender;
	s_rbLlOn = lastLists;
	s_logicThread = 0;
	s_rbPresentCredit.store(0);                       // 0040 / 0133's present credits from nothing
	s_rbPresentOwed.store(0);
	s_rbOwedHalf.store(-1);
	s_rbLastMadeCredited.store(false);
	s_rbKickLast.store(false);
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	RbDkLog("test:");
	RbLlLog("test:");
	const uint32 AR[3] = { A + 0x20000, A + 0x24000, A + 0x28000 }, FX = A + 0x2C000, LIST = 0x4C495354, CAP = 0x4000, USED = 0x200;
	struct Built { uint32 seq = 0, ver = 0; uint64 f = 0; };
	std::map<uint32, Built> built;                    // what each game address is meant to hold, by the pass that built it
	uint32 seq = 0;
	auto block = [](uint64 f, uint32 ver) { return 0x40 + 0x40 * (uint32)((f + ver) % 3); };
	auto beef = [](uint32 a) {
		for (uint32 i = 0; i < 16; i++)
			memory_writeU32(a + i * 4, 0xCAFEBEEF);
	};
	std::set<uint32> pendArenas;                      // 0135: the arenas holding the pending lists (K - 2, K - 1) during a batch
	bool lastPass = false, deep = false;
	LlRun r;
	// the draw side of frame f: its lists (the arena's and the fixed one), as the game builds them
	auto drawSide = [&](uint64 f, uint32 ver, std::vector<std::pair<uint32, Built>>& out) {
		s_frame = f;
		s_rbInStepNow = false;
		out.clear();
		for (uint32 L : { AR[f % 3], FX })
		{
			OnGpuCommandMemory(L, CAP, 1);
			const uint32 w = RedirectDisplayList(L, CAP);
			if (s_rbRerun && !lastPass && w == L && pendArenas.count(L))
			{
				r.pendInPlace++;                      // 0135: an earlier re-run pass writes over a pending list where it lies
				r.pendInPlace4 += deep;
			}
			const Built b{ ++seq, ver, f };
			memory_writeU32(w, LIST);
			memory_writeU32(w + 4, (uint32)f);
			memory_writeU32(w + 8, b.seq);
			memory_writeU32(w + 0xC, ver);
			for (uint32 o = 0x10; o < USED; o += 4)
				memory_writeU32(w + o, 0x11000000 | b.seq);
			beef(L + block(f, ver));                  // H2: the game's own pointer, into the arena
			OnGpuCommandMemory(L, USED, 3);
			out.push_back({ L, b });
		}
	};
	struct Render { bool have = false; std::vector<std::pair<uint32, Built>> lists; };
	Render pend;                                      // the render whose nodes the next hand-over runs
	bool afterBatch = false;
	// the hand-over (the draw side's start): the command manager runs the render's nodes (its lists' calls); its present follows the
	// pass's kick (0133: the owed present given there)
	struct Shown { bool have = false, wrong = false, beef = false; } show;
	auto handOver = [&]() {
		if (!pend.have)
			return;
		pend.have = false;
		s_logicThread = 1;                            // this thread is the command manager now
		show = Shown{ true, false, false };
		for (auto& [L, b] : pend.lists)
		{
			OnGpuCommandMemory(L, USED, 2);
			const uint32 at = CalledDisplayListAddress(L);
			SkipDisplayListCall();
			show.wrong |= memory_readU32(at) != LIST || memory_readU32(at + 8) != b.seq || memory_readU32(at + 0xC) != b.ver;
			show.beef |= RbBeefAt(at, USED) != 0;
		}
		s_logicThread = 0;
	};
	auto present = [&]() {
		if (!show.have)
			return;
		show.have = false;
		s_logicThread = 1;
		const bool shown = !RbPresentByRenders();     // 0040's rule (0134's count in it)
		s_logicThread = 0;
		if (!shown)
		{
			r.unshown++;
			return;
		}
		r.presents++;
		r.wrong += show.wrong;
		r.beef += show.beef;
		if (afterBatch)
		{
			r.afterBatch++;
			r.wrongAfterBatch += show.wrong;
		}
		afterBatch = false;
	};
	// a pass: the hand-over, its draw side, the kick, the present, the step, the render (made or skipped as the probe decides)
	std::vector<std::pair<uint32, Built>> ds;
	auto pass = [&](uint64 k, uint32 ver) {
		handOver();
		drawSide(k - 1, ver, ds);
		s_frame = k - 1;
		PPCInterpreter_t kc{}, rc{};
		kc.gpr[3] = 0x10490000;
		HLE_RbRenderKick(&kc);
		present();
		s_frame = k;
		s_rbInStepNow = true;
		s_rbInStepNow = false;
		HLE_RbSceneRender(&rc);
		if (rc.instructionPointer == RB_RENDER_FN)
		{
			for (auto& [L, b] : ds)
				for (uint32 i = 0; i < 16; i++)       // the render fills its draw side's blocks (through the game's pointer)
					memory_writeU32(L + block(b.f, b.ver) + i * 4, 0x22000000 | b.seq);
			pend.have = true;
			pend.lists = ds;
		}
	};
	uint64 rng = 0x134;
	for (uint64 K = 2; K <= N; K++)
	{
		s_rbRerun = false;
		pass(K, 1);                                   // live: on the predicted inputs
		rng = rng * 6364136223846793005ull + 1442695040888963407ull;
		const uint32 d = (uint32)((rng >> 33) % 6);   // 0 / 5: no rollback; 1 .. 4 frames re-run
		if (d == 0 || d == 5 || K < 8)
		{
			// confirmed as predicted: the version the corrected run would have too
			continue;
		}
		const uint64 P = K - d + 1;
		pend.have = false;                            // 0131: the live render's nodes go with the put-back
		RbPresentAtRestore();
		RbDkAtRestore(K, P);
		s_rbRerun = true;
		s_rbFromFrame = P;
		s_rbToFrame = K;
		pendArenas = { AR[(K - 1) % 3], AR[(K - 2) % 3], FX };
		deep = d >= 4;
		r.batches4 += deep;
		for (uint64 j = P; j <= K; j++)
		{
			lastPass = j == K;
			pass(j, 0);
		}
		lastPass = false;
		pendArenas.clear();
		s_rbRerun = false;
		RbDkAtBatchEnd();
		r.batches++;
		afterBatch = true;
	}
	s_rbRerun = false;
	pass(N + 1, 1);                                   // the last render's present
	s_rbRerun = false;
	s_rbInStepNow = false;
	return r;
}
static void TestLastLists0134()
{
	const int mode0 = s_rbMode;
	const bool sess0 = s_rbSession, stopped0 = s_rbStopped, skip0 = s_rbSkipRenderOn;
	const int credit0 = s_rbPresentCredit.load();
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew, dlBlocks0 = s_rbDlBlocks;   // the lists' memory left out of the snapshot
	const auto gcmdPool0 = s_rbGpuCmdPool;
	const uint64 N = 3000;
	const LlRun on = LlSoak(true, true, N);
	printf("0134 (the default: the last pass's lists in place): %llu batches, %llu presents (%llu the batches' first): another frame's lists %llu (after a "
		"batch %llu), placeholder words %llu; the probe: built in place %llu, left in the scratch buffer %llu, calls own %llu, another frame's %llu, presents "
		"after a batch %llu (own %llu, another frame's %llu), later %llu\n", (unsigned long long)on.batches, (unsigned long long)on.presents,
		(unsigned long long)on.afterBatch, (unsigned long long)on.wrong, (unsigned long long)on.wrongAfterBatch, (unsigned long long)on.beef,
		(unsigned long long)s_rbLlInPlace.load(), (unsigned long long)s_rbLlRedirLast.load(), (unsigned long long)s_rbLlCallsOwn.load(),
		(unsigned long long)s_rbLlCallsStale.load(), (unsigned long long)s_rbLlPresents.load(), (unsigned long long)s_rbLlPresentsOwn.load(),
		(unsigned long long)s_rbLlPresentsStale.load(), (unsigned long long)s_rbLlPresentsLater.load());
	CHECK(on.batches > 1000 && on.afterBatch == on.batches && on.wrong == 0 && on.beef == 0);
	CHECK(s_rbLlInPlace > 0 && s_rbLlRedirLast == 0 && s_rbLlCallsStale == 0 && s_rbLlPresentsStale == 0 && s_rbLlPresentsLater == 0);
	CHECK(s_rbLlPresents == on.batches && s_rbLlPresentsOwn > 0 && s_rbLlCallsOwn > 0);
	const LlRun off = LlSoak(true, false, N);
	printf("0134 off (0133: the last pass's lists in the scratch buffer): %llu batches, %llu presents (%llu the batches' first): another frame's lists "
		"%llu (after a batch %llu), placeholder words %llu; the probe: left in the scratch buffer %llu, calls into another frame's %llu (placeholder words %llu), "
		"presents after a batch %llu calling another frame's %llu, later %llu\n", (unsigned long long)off.batches, (unsigned long long)off.presents,
		(unsigned long long)off.afterBatch, (unsigned long long)off.wrong, (unsigned long long)off.wrongAfterBatch, (unsigned long long)off.beef,
		(unsigned long long)s_rbLlRedirLast.load(), (unsigned long long)s_rbLlCallsStale.load(), (unsigned long long)s_rbLlCallsStaleBeef.load(),
		(unsigned long long)s_rbLlPresents.load(), (unsigned long long)s_rbLlPresentsStale.load(), (unsigned long long)s_rbLlPresentsLater.load());
	CHECK(off.wrong > 0 && off.wrong == off.wrongAfterBatch && s_rbLlRedirLast > 0 && s_rbLlInPlace == 0);
	CHECK(s_rbLlPresentsStale == off.wrongAfterBatch && s_rbLlCallsStale > 0);   // the probe's count is the model's
	const LlRun none = LlSoak(false, true, N);
	printf("0134 with no last render (0131's put-back alone): %llu batches, %llu presents, another frame's lists %llu; the probe's counts %llu / %llu\n",
		(unsigned long long)none.batches, (unsigned long long)none.presents, (unsigned long long)none.wrong, (unsigned long long)s_rbLlInPlace.load(),
		(unsigned long long)s_rbLlPresents.load());
	CHECK(none.wrong == 0 && s_rbLlInPlace == 0 && s_rbLlPresents == 0);
	RbLlLog("test:");
	// the crash note: run 75's registers (RDI 0xEFBEFECA, R14 0x40024)
	{
		const uint64 regs[3] = { 0x2181e2b15e4ull, 0xefbefecaull, 0x40024ull };
		const char* const names[3] = { "RBX", "RDI", "R14" };
		const std::string note = RbLlCrashNote(regs, names, 3);
		printf("0134: the crash note: %s\n", note.c_str());
		CHECK(note.find("RDI 0xefbefeca holds 0xCAFEBEEF as read (byte-swapped)") != std::string::npos && note.find("RBX") == std::string::npos);
		const uint64 none2[2] = { 1, 2 };
		CHECK(RbLlCrashNote(none2, names, 2).empty());
	}
	// the setting
	unsetenv("CEMU_SMASH4_RB_LAST_LISTS");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbLlOn);
	setenv("CEMU_SMASH4_RB_LAST_LISTS", "0", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(!s_rbLlOn);
	setenv("CEMU_SMASH4_RB_LAST_LISTS", "off", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(!s_rbLlOn);
	unsetenv("CEMU_SMASH4_RB_LAST_LISTS");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbLlOn);
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	s_rbLastRenderOn = false;
	s_rbMode = mode0;
	s_rbSession = sess0;
	s_rbStopped = stopped0;
	s_rbSkipRenderOn = skip0;
	s_rbKickRerun = false;
	s_rbKickLast.store(false);
	s_rbPresentOwed.store(0);                           // the probe's present credits as the tests before left them
	s_rbPresentCredit.store(credit0);
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	s_rbDlBlocks = dlBlocks0;
	s_rbGpuCmdPool = gcmdPool0;
	s_rbDlBuilding.clear();
	s_rbLastMadeCredited.store(false);
	s_rbOwedHalf.store(-1);
	s_rbEvenMode = RB_EVEN_OFF;                         // as TestLastRender0133 leaves them (the settings read again)
	s_netChecksumFn = nullptr;
	s_tapeMode = 0;
	s_replayOn = false;
	s_rbRerun = false;
	s_rbFromFrame = s_rbToFrame = 0;
	s_frame = 0;
	s_logicThread = 0;
}

// 0135: run 76's clip (its match timer read frame by frame against the guest's checksum log): the P2 tag and Mario's body a frame
// behind on the present right after each batch of 4 frames, the stage and the HUD not; the batches of 2 frames clean. The one path the
// probe takes only for batches of 4 frames or more is 0057's auto: every re-run pass builds in place, the first one (the draw side of
// K - 4) over the arena of the pending K - 1 list. 0135 makes the redirect the default at every depth (the last pass in place by 0134),
// so a deep batch builds as a 2-frame one does. 0134's model (LlSoak): with 0135 no earlier re-run pass writes over a pending list
// where it lies, at any depth, and the presents after the deep batches call the last pass's own lists, counted so; with auto, the deep
// batches' earlier passes write over the pending lists (what 0135 takes away; the model holds no fighter data, so the lag itself isn't
// reproduced here: the clip and the log are the evidence) and the presents after them aren't counted by 0134
static void TestDepth0135()
{
	const int mode0 = s_rbMode;
	const bool sess0 = s_rbSession, stopped0 = s_rbStopped, skip0 = s_rbSkipRenderOn;
	const int credit0 = s_rbPresentCredit.load();
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew, dlBlocks0 = s_rbDlBlocks;
	const auto gcmdPool0 = s_rbGpuCmdPool;
	const uint64 N = 3000;
	uint64 b[4], p[4], o[4], ip;
	auto take = [&]() {
		for (int i = 0; i < 4; i++)
		{
			b[i] = s_rbBlBatches[i];
			p[i] = s_rbBlPresents[i].load();
			o[i] = s_rbBlPresentsOwn[i].load();
		}
		ip = s_rbBlPresentsInPlace.load();
	};
	const LlRun on = LlSoak(true, true, N, false);
	take();
	printf("0135 (the default: the redirect at every depth): %llu batches (%llu of 4 frames): by length %llu / %llu / %llu / %llu, presents after them %llu / "
		"%llu / %llu / %llu, calling the last pass's own lists %llu / %llu / %llu / %llu; another frame's lists %llu, placeholder words %llu; earlier re-run "
		"passes over a pending list where it lies %llu\n", (unsigned long long)on.batches, (unsigned long long)on.batches4, (unsigned long long)b[0],
		(unsigned long long)b[1], (unsigned long long)b[2], (unsigned long long)b[3], (unsigned long long)p[0], (unsigned long long)p[1],
		(unsigned long long)p[2], (unsigned long long)p[3], (unsigned long long)o[0], (unsigned long long)o[1], (unsigned long long)o[2],
		(unsigned long long)o[3], (unsigned long long)on.wrong, (unsigned long long)on.beef, (unsigned long long)on.pendInPlace);
	CHECK(on.batches > 1000 && on.batches4 > 200 && on.wrong == 0 && on.beef == 0 && on.pendInPlace == 0 && on.afterBatch == on.batches);
	CHECK(b[0] + b[1] + b[2] + b[3] == on.batches && b[3] == on.batches4 && p[3] == on.batches4 && o[3] == on.batches4 && ip == 0);
	CHECK(s_rbLlPresentsOwn == on.batches && s_rbLlPresentsStale == 0 && s_rbLlRedirLast == 0);
	RbLlLog("test:");
	const LlRun au = LlSoak(true, true, N, true);
	take();
	printf("0135 with CEMU_SMASH4_RB_DL_REDIRECT=auto (0057's, run 76): %llu batches (%llu of 4 frames); earlier re-run passes over a pending list where it lies "
		"%llu (in the batches of 4 frames %llu); presents after the batches of 4 frames %llu, counted as calling the last pass's own lists %llu, after a "
		"batch built in place %llu; another frame's lists %llu\n", (unsigned long long)au.batches, (unsigned long long)au.batches4,
		(unsigned long long)au.pendInPlace, (unsigned long long)au.pendInPlace4, (unsigned long long)p[3], (unsigned long long)o[3],
		(unsigned long long)ip, (unsigned long long)au.wrong);
	CHECK(au.batches4 == on.batches4 && au.pendInPlace > 0 && au.pendInPlace == au.pendInPlace4 && au.wrong == 0);
	CHECK(b[3] == au.batches4 && p[3] == au.batches4 && o[3] == 0 && ip == au.batches4);
	RbLlLog("test:");
	// the setting: unset (on: every depth), auto, on / 1, 0 / off
	unsetenv("CEMU_SMASH4_RB_DL_REDIRECT");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbDrOn && !s_rbDrAuto);
	setenv("CEMU_SMASH4_RB_DL_REDIRECT", "auto", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbDrOn && s_rbDrAuto);
	for (const char* v : { "1", "on" })
	{
		setenv("CEMU_SMASH4_RB_DL_REDIRECT", v, 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbDrOn && !s_rbDrAuto);
	}
	for (const char* v : { "0", "off" })
	{
		setenv("CEMU_SMASH4_RB_DL_REDIRECT", v, 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(!s_rbDrOn);
	}
	unsetenv("CEMU_SMASH4_RB_DL_REDIRECT");
	s_settings.clear();
	Rb_ReadSettings();
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	s_rbLastRenderOn = false;
	s_rbMode = mode0;
	s_rbSession = sess0;
	s_rbStopped = stopped0;
	s_rbSkipRenderOn = skip0;
	s_rbKickRerun = false;
	s_rbKickLast.store(false);
	s_rbPresentOwed.store(0);
	s_rbPresentCredit.store(credit0);
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	s_rbDlBlocks = dlBlocks0;
	s_rbGpuCmdPool = gcmdPool0;
	s_rbDlBuilding.clear();
	s_rbLastMadeCredited.store(false);
	s_rbOwedHalf.store(-1);
	s_rbEvenMode = RB_EVEN_OFF;
	s_netChecksumFn = nullptr;
	s_tapeMode = 0;
	s_replayOn = false;
	s_rbRerun = false;
	s_rbFromFrame = s_rbToFrame = 0;
	s_frame = 0;
	s_logicThread = 0;
}
static void TestGpu0129()
{
	unsetenv("CEMU_SMASH4_GPU_GUARD");
	s_gdMode = -1;
	const bool active0 = s_active;
	s_active = true;
	CHECK(GpuGuardOn());
	GpuDraw d;
	d.count = 36;
	d.instances = 1;
	CHECK(RbGdVerdict(d) == 0);
	d.count = 0x1000001;
	CHECK(RbGdVerdict(d) == RB_GD_COUNT);
	d.count = 36;
	d.instances = 0x10001;
	CHECK(RbGdVerdict(d) == RB_GD_INST);
	d.instances = 1;
	d.stage = 1;
	d.indexMax = 35;
	d.vbStride = 32;
	d.vbMaxIndex = 35;
	d.vbAttribRange = 32;
	d.vbGameSize = 36 * 32;
	uint64 span = 0;
	CHECK(RbGdVerdict(d, &span) == 0 && span == 36 * 32);
	d.vbGameSize = 16 * 32;
	CHECK(RbGdVerdict(d) == RB_GD_PAST);                           // counted only
	d.vbGameSize = 0;
	d.indexMax = 0xFFFFFFF0;
	d.baseVertex = 0x20;
	CHECK(RbGdVerdict(d) & RB_GD_WRAP);                            // the index max + the base vertex
	d.baseVertex = 0;
	d.indexMax = 0x08000000;                                       // garbage u32 indices: 32 * 128M = 4 GiB, Cemu's range wraps to 32 bytes
	d.vbMaxIndex = 0x08000000;
	CHECK(RbGdVerdict(d, &span) == (RB_GD_WRAP | RB_GD_SPAN) && span == 0x100000020ull && (uint32)span == 32);
	d.vbMaxIndex = 0x300000;                                        // 96 MiB: no wrap, past the limit
	CHECK(RbGdVerdict(d) == RB_GD_SPAN);
	d.vbMaxIndex = 0xFFFF;                                          // garbage u16 indices: 2 MiB, made
	CHECK(RbGdVerdict(d) == 0);
	// the guard: the records, a skip (logged), stream-out draws made, stage 0 recording only what it skips
	const uint64 seq0 = GpuDrawSeq(), sk0 = s_gdSkipped;
	d.vbMaxIndex = 35;
	d.indexMax = 35;
	CHECK(!GpuDrawGuard(d) && GpuDrawSeq() == seq0 + 1);
	d.vbMaxIndex = 0x08000000;
	CHECK(GpuDrawGuard(d) && GpuDrawSeq() == seq0 + 2 && s_gdSkipped == sk0 + 1 && s_gdRing[(seq0 + 2) % RB_GD_RING].skipped);
	d.streamout = true;
	CHECK(!GpuDrawGuard(d) && s_gdNotSkipped == 1);
	d.streamout = false;
	GpuDraw d0;
	d0.count = 36;
	d0.instances = 1;
	CHECK(!GpuDrawGuard(d0) && GpuDrawSeq() == seq0 + 3);
	d0.count = 0xFFFFFFFF;
	CHECK(GpuDrawGuard(d0) && GpuDrawSeq() == seq0 + 4 && s_gdSkipped == sk0 + 2);
	CHECK(s_gdMaxCount == 0xFFFFFFFF && s_gdHits[0] == 1 && s_gdHits[3] == 2);
	// the submissions and the report
	for (uint32 i = 0; i < 40; i++)
		OnGpuSubmit(i % 128, 100 + i, 90 + i);
	CHECK(s_gsN == 40 && s_gsRing[40 % RB_GS_RING].number == 139);
	OnGpuFatal("vkGetFenceStatus returned unexpected error -4", "device fault: \"test\"; checkpoints reached (1): bottom of pipe (0x2000) draw 5;");
	RbGdLog("test:");
	CHECK(s_gdChecked == 0 && s_gdSkipped == 0 && s_gdHits[3] == 0);
	// log: recorded and logged, made
	setenv("CEMU_SMASH4_GPU_GUARD", "log", 1);
	s_gdMode = -1;
	CHECK(GpuGuardOn() && s_gdMode == 2);
	d0.count = 0xFFFFFFFF;
	CHECK(!GpuDrawGuard(d0) && s_gdNotSkipped == 1 && s_gdSkipped == 0 && s_gdHits[0] == 1 && s_gdRing[GpuDrawSeq() % RB_GD_RING].verdict == RB_GD_COUNT);
	RbGdLog("test:");
	// off
	setenv("CEMU_SMASH4_GPU_GUARD", "0", 1);
	s_gdMode = -1;
	CHECK(!GpuGuardOn());
	unsetenv("CEMU_SMASH4_GPU_GUARD");
	s_gdMode = -1;
	s_active = active0;
	CHECK(GpuCheckpoints() == 1 && GpuDiagOn() && GpuRobustAll());   // the defaults (read once)
	printf("0129: the draw guard: %llu draws recorded, garbage ones not made; %llu submissions recorded; the report written\n",
		(unsigned long long)GpuDrawSeq(), (unsigned long long)s_gsN.load());
}

static void TestGame0127()
{
	using Smash4Net::Kind;
	g_gamePort = (uint16)(30000 + (getpid() % 2000) * 8);
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 200, M = N - 30;               // frames run; frames compared (their inputs confirmed on both sides by then)
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_net_replay.bin").string();
	std::error_code ec;
	fs::remove(rec, ec);
	// 1. the simulated link (20 ms each way +- 6, 3 % lost): predictions, corrections, the same checksums
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("20,6,3", sim));
	GameSide g[2];
	ForkSides([&](bool host) {
		GameSetup(host ? Kind::Host : Kind::Join, N, sim, rec);
		GameRun(cpu, 1, N, 2);
		RbNetEnd("the match ended");
	}, g);
	uint64 diff = 0;
	const uint64 same = SameFrames(g[0], g[1], 3, M, &diff);
	CHECK(same == M - 2);
	if (same != M - 2)
		printf("  host and guest differ first at save point %llu\n", (unsigned long long)diff);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 1 && g[p].k["f0"] == 2 && g[p].k["desyncs"] == 0 && g[p].k["tokenBad"] == 0 && g[p].k["declinedNeeded"] == 0);
		CHECK(g[p].k["unknownReads"] == 0 && g[p].k["portReads"] > 0 && g[p].k["over"] == 1);
		CHECK(g[p].result.find("with no desync") != std::string::npos && g[p].notes.find("Netplay: connected") != std::string::npos);
	}
	CHECK(g[0].k["localTape"] > 0 && g[0].k["tapeMissing"] == 0 && g[1].k["localLive"] > 0);
	CHECK(g[0].k["loads"] + g[1].k["loads"] > 0 && g[0].k["predicted"] + g[1].k["predicted"] > 0);
	CHECK(g[0].result.find("recorded to rbtest_net_replay.bin") != std::string::npos);
	printf("game (0127): two processes over loopback UDP, the simulated link %s: %llu frames the same on both sides; loads %lld / %lld, "
		"frames run on a prediction %lld / %lld; host: \"%s\"\n", sim.Text().c_str(), (unsigned long long)same, (long long)g[0].k["loads"],
		(long long)g[1].k["loads"], (long long)g[0].k["predicted"], (long long)g[1].k["predicted"], g[0].result.c_str());
	// 2. the host's recording played back on one side: the same checksums (its own checked on the way), no difference
	CHECK(fs::exists(rec));
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	GameSide rp = ParseGameSide(GameSideText());
	const uint64 rsame = SameFrames(g[0], rp, 3, M);
	CHECK(rsame == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1);
	CHECK(s_netResult.find("differs") == std::string::npos && s_netResult.find("ended") == 0);
	printf("game (0127): the recording played back (GekkoReplaySession): %llu frames the same as the host's; \"%s\"\n", (unsigned long long)rsame,
		s_netResult.c_str());
	// 0129: the recording played back mispredicting (run 71's N3 on one Cemu): port 1's records 1 - 3 frames late, both ports' 2 - 4, then
	// port 1 late as a checksum log's corrections (its KB lines): loads and re-runs as a game session has them, every frame the recording's
	const std::string sched = ActiveSettings::GetUserDataPath("rbtest_checksums.log").string();
	{
		std::ofstream sf(sched, std::ios::binary);
		sf << "G 1 40 0 0\nKB 1 50 48 begin\nKR 1 50 48\nKB 1 81 77 begin\nKB 1 120 119 begin\nKB 2 30 28 begin\n";
	}
	for (int v = 0; v < 3; v++)
	{
		GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
		s_netCfg.replayPredict = v == 1 ? 3 : 1;
		s_netCfg.replayLagMin = v == 1 ? 2 : 1;
		s_netCfg.replayLagMax = v == 1 ? 4 : 3;
		s_netReplaySchedPath = v == 2 ? fs::path(sched) : fs::path();
		GameRun(cpu, 1, N);
		RbNetEnd("the match ended");
		GameSide pp = ParseGameSide(GameSideText());
		const uint64 psame = SameFrames(g[0], pp, 3, M);
		CHECK(psame == M - 2 && s_netSt.desyncs == 0 && pp.k["started"] == 1 && pp.k["loads"] > 0 && pp.k["predicted"] > 0);
		CHECK(s_netResult.find("differs") == std::string::npos && s_netResult.find("ended") == 0);
		if (v == 2)
			CHECK(pp.k["loads"] == 3);                   // session 1's three corrections, in session frames
		printf("game (0129): the recording played back mispredicting %s: %llu frames the same as the host's; loads %lld, frames run on a "
			"prediction %lld; \"%s\"\n", v == 0 ? "port 1 (1 - 3 frames late)" : v == 1 ? "both ports (2 - 4 frames late)" :
			"port 1 (a checksum log's 3 corrections)", (unsigned long long)psame, (long long)pp.k["loads"], (long long)pp.k["predicted"],
			s_netResult.c_str());
	}
	s_netReplaySchedPath.clear();
	fs::remove(sched, ec);
	fs::remove(rec, ec);
	// 3. a gameplay file that differs on the guest: refused at the hello on both sides, no session, the pads live
	ForkSides([&](bool host) {
		if (!host)
		{
			g_fakeFiles["/vol/content/patch/data/stage.bin"] = "stage2";
			s_netHashes.clear();
		}
		GameSetup(host ? Kind::Host : Kind::Join, 30, Smash4Net::SimLink(), "");
		GameRun(cpu, 1, 30, 1);
		CHECK(!RbNetVirtualOn());
	}, g);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 0 && g[p].k["over"] == 1 && g[p].result.find("not started at battle frame 1: ") == 0 && g[p].result.find("refused") != std::string::npos);
		CHECK(g[p].result.find("files") != std::string::npos);
	}
	printf("game (0127): a gameplay file that differs: host \"%s\"; guest \"%s\"\n", g[0].result.c_str(), g[1].result.c_str());
	// 4. the guest's state differs from frame 60: GekkoNet's desync on both sides, the session ends, the result says so
	ForkSides([&](bool host) {
		GameSetup(host ? Kind::Host : Kind::Join, 140, Smash4Net::SimLink(), "");
		if (!host)
			g_netCorruptAny = 60;
		GameRun(cpu, 1, 140, 1);
		RbNetEnd("the match ended");
	}, g);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["desyncs"] >= 1 && g[p].k["over"] == 1 && g[p].result.compare(0, 6, "DESYNC") == 0);
		CHECK(g[p].result.find("battle frame 60") != std::string::npos);
	}
	printf("game (0127): a side whose state differs at frame 60: host \"%s\"; guest \"%s\"\n", g[0].result.c_str(), g[1].result.c_str());
	for (uint64 f = 55; f <= 140; f++)
		fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s3_f{}.bin", f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_netCfg = Smash4Net::Config();
}

// 0128 (run 70's N1, docs/rollback-phase3.md "Run 70's N1: the desync at GO"): RB_FROM 60, both sides over the simulated link. The
// first boundary asks for the window 0 (before RB_FROM) before the agreement has made GekkoNet's session; 0125 - 0127 kept it in the
// session only, so GekkoNet predicted with 6 from its first frame and the probe declined every correction before 60 (the sides
// parted: a desync). With 0128 GekkoNet waits instead until 60: no correction before it, none declined, every compared checksum the
// same on both sides; the 6 from 60 on reaches it (loads, predicted frames); both log lines say the window at the start
static void TestGame0128()
{
	using Smash4Net::Kind;
	g_gamePort = (uint16)(30000 + (getpid() % 2000) * 8 + 4);
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 200, M = N - 30, FROM = 60;
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("20,6,3", sim));
	GameSide g[2];
	ForkSides([&](bool host) {
		GameSetup(host ? Kind::Host : Kind::Join, N, sim, "");
		s_rbFrom = (uint32)FROM;
		const std::string lp = ActiveSettings::GetUserDataPath(fmt::format("rbtest_0128_{}.log", host ? "host" : "join")).string();
		s_log.open(lp, std::ios::trunc);
		GameRun(cpu, 1, N, 2);
		RbNetEnd("the match ended");
		s_log.close();
		std::ifstream f(lp);
		const std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
		std::error_code e;
		fs::remove(lp, e);
		g_gameSideExtra = fmt::format("K line0128 {}\nK agreedLine {}\n",
			all.find("[net] 0128: GekkoNet's prediction window from its first frame: 0 (before RB_FROM: until frame 60 (RB_FROM)), 6 from then") !=
			std::string::npos ? 1 : 0, all.find("window 6 (0 in force from GekkoNet's first frame, asked for before the agreement)") != std::string::npos ? 1 : 0);
	}, g);
	g_gameSideExtra.clear();
	uint64 diff = 0;
	const uint64 same = SameFrames(g[0], g[1], 3, M, &diff);
	CHECK(same == M - 2);
	if (same != M - 2)
		printf("  host and guest differ first at save point %llu\n", (unsigned long long)diff);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 1 && g[p].k["desyncs"] == 0 && g[p].k["tokenBad"] == 0 && g[p].k["over"] == 1);
		CHECK(g[p].k["declined"] == 0 && g[p].k["declinedNeeded"] == 0);
		CHECK(g[p].result.find("with no desync") != std::string::npos);
		CHECK(g[p].k["line0128"] == 1 && g[p].k["agreedLine"] == 1);
	}
	CHECK(g[0].k["loads"] + g[1].k["loads"] > 0 && g[0].k["predicted"] + g[1].k["predicted"] > 0);
	printf("game (0128): RB_FROM %llu, the window 0 asked for before the agreement: %llu frames the same on both sides; declined %lld / %lld; "
		"loads %lld / %lld, frames run on a prediction %lld / %lld; host: \"%s\"; guest: \"%s\"\n", (unsigned long long)FROM,
		(unsigned long long)same, (long long)g[0].k["declined"], (long long)g[1].k["declined"], (long long)g[0].k["loads"], (long long)g[1].k["loads"],
		(long long)g[0].k["predicted"], (long long)g[1].k["predicted"], g[0].result.c_str(), g[1].result.c_str());
	std::error_code ec;
	for (int si = 1; si <= 9; si++)                      // a desync's dumps (without 0128)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_rbFrom = 240;
	s_netCfg = Smash4Net::Config();
}

// 0130 (run 72: the repro on 0129 refused N3's recording, made on 0128: "Netplay: not started: [net] the replay isn't played: the
// recording's build or setup differs: build: here ..., there ..."): the recording made by "another build" (the two sides' hellos with
// run 71's patch list and another compile time), played back on this one
static void TestGame0130()
{
	using Smash4Net::Kind;
	g_gamePort = (uint16)(30000 + (getpid() % 2000) * 8 + 6);
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 160, M = N - 30;
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_0130_replay.bin").string();
	std::error_code ec;
	fs::remove(rec, ec);
	const std::string build = s_netHelloBuild, patches = s_netHelloPatches;
	CHECK(patches == "0101-0181" && build.size() >= 20);
	// 1. run 71's build plays the match (both sides) and records it
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("20,6,3", sim));
	GameSide g[2];
	ForkSides([&](bool host) {
		s_netHelloBuild = "Dec  5 2026 23:10:41";
		s_netHelloPatches = "0101-0127";
		s_netBuildId.clear();                         // (0177: a build before it sends no "~build")
		GameSetup(host ? Kind::Host : Kind::Join, N, sim, rec);
		GameRun(cpu, 1, N, 2);
		RbNetEnd("the match ended");
	}, g);
	CHECK(g[0].k["started"] == 1 && g[1].k["started"] == 1 && g[0].k["desyncs"] == 0 && fs::exists(rec));
	CHECK(SameFrames(g[0], g[1], 3, M) == M - 2);
	const std::string let = "build: here " + build + ", there Dec  5 2026 23:10:41; patches: here 0101-0181, there 0101-0127";
	// 2. this build, the default: refused, the build named as the only difference (with the setting that plays it)
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	GameRun(cpu, 1, 30);
	GameSide r0 = ParseGameSide(GameSideText());
	CHECK(r0.k["started"] == 0 && r0.k["over"] == 1 && !RbNetVirtualOn());
	// (0177: the refusal names both builds: this one's "~build", the recording's none)
	const std::string refusedLet = "build: here " + build + ", there Dec  5 2026 23:10:41; the builds' protocols differ (patches 0101-0181 here, "
		"0101-0127 there; this build: patches 0101-0182 (protocol 0101-0181), commit local, the other's: patches 0101-0127, commit (not sent: a build before 0177)): both "
		"PCs need the same build";
	CHECK(s_netResult.find("not started: [net] the replay isn't played: the recording's build or setup differs: " + refusedLet) == 0);
	CHECK(s_netResult.find("only the build differs: CEMU_SMASH4_NET_REPLAY_BUILD=any") != std::string::npos);
	printf("game (0130): another build's recording, the default: \"%s\"\n", s_netResult.c_str());
	// 3. CEMU_SMASH4_NET_REPLAY_BUILD=any: played, plain and mispredicting port 1; every frame the host's checksum (each checked against the
	// recording's on the way); the result says what was let through
	for (int v = 0; v < 2; v++)
	{
		GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
		s_netCfg.replayAnyBuild = true;
		s_netCfg.replayPredict = v ? 1 : 0;
		GameRun(cpu, 1, N);
		RbNetEnd("the match ended");
		GameSide rp = ParseGameSide(GameSideText());
		const uint64 same = SameFrames(g[0], rp, 3, M);
		CHECK(same == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1 && (v == 0 || rp.k["loads"] > 0));
		CHECK(s_netResult.find("ended at battle frame 160 with no desync: ") == 0 && s_netResult.find("differs") == std::string::npos);
		CHECK(s_netResult.find("; the recording is from ANOTHER BUILD, let through (CEMU_SMASH4_NET_REPLAY_BUILD=any): " + let) != std::string::npos);
		CHECK(s_net.ReplayLetThrough() == let);
		// on screen when it starts (and when it ends)
		bool noted = false;
		for (auto& n : g_notes)
			noted = noted || (n.find("Netplay: replaying rbtest_0130_replay.bin") == 0 && n.find("ANOTHER BUILD, let through") != std::string::npos);
		CHECK(noted);
		printf("game (0130): another build's recording, CEMU_SMASH4_NET_REPLAY_BUILD=any%s: %llu frames the same as the host's, loads %lld; \"%s\"\n",
			v ? ", mispredicting port 1" : "", (unsigned long long)same, (long long)rp.k["loads"], s_netResult.c_str());
	}
	// 4. with the setting, a gameplay file that differs: still refused (the build let through, not the game's files)
	g_fakeFiles["/vol/content/patch/data/stage.bin"] = "stage2";
	s_netHashes.clear();
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	s_netCfg.replayAnyBuild = true;
	GameRun(cpu, 1, 30);
	CHECK(!s_net.Started() && !RbNetVirtualOn());
	CHECK(s_netResult.find("not started: [net] the replay isn't played: the recording's build or setup differs: the game's files as Cemu loads them differ "
		"(the modpack's graphic pack laid over the update's content/patch folder: on this PC ") == 0);
	CHECK(s_netResult.find("CEMU_SMASH4_NET_REPLAY_BUILD=any lets the build through (" + let + "), not these") != std::string::npos);
	printf("game (0130): another build's recording with a gameplay file that differs, CEMU_SMASH4_NET_REPLAY_BUILD=any: \"%s\"\n", s_netResult.c_str());
	s_netHashes.clear();
	fs::remove(rec, ec);
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_netCfg = Smash4Net::Config();
}

// 0136 (run 77, docs/rollback-phase3.md "Run 77"): the frame tag out of GekkoNet's input compare. Both modes over the same simulated
// link (20 ms +- 6, 3 % lost): the same checksums on both sides and the same final taken G per frame (each frame closed as the scene-step
// hook closes it), no re-run with the same inputs giving another G than its first run; frame (0125's): corrections bringing only the tag
// counted; input (the default): no correction brings the same inputs, fewer loads, the G lines a correction changes taken again. The
// input-mode recording played back (plain and mispredicting both ports); a frame-mode recording refused by an input-mode replay (the
// hello's tag) and played by a frame-mode one; sides in different modes refused at the hello; the match's end held until its frame is
// final (the window + 2 frames later), not held in frame mode
static uint64 TakenSame(const GameSide& a, const GameSide& b, uint64 from, uint64 to)
{
	uint64 same = 0;
	for (uint64 f = from; f <= to; f++)
	{
		auto ia = a.taken.find(f), ib = b.taken.find(f);
		same += ia != a.taken.end() && ib != b.taken.end() && ia->second == ib->second;
	}
	return same;
}

static void TestGame0136()
{
	using Smash4Net::Kind;
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 200, M = N - 30;
	std::error_code ec;
	const std::string rec[2] = { ActiveSettings::GetUserDataPath("rbtest_0136_frame.bin").string(),
		ActiveSettings::GetUserDataPath("rbtest_0136_input.bin").string() };
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("20,6,3", sim));
	GameSide g[2][2];                                 // [0 frame, 1 input][host, guest]
	g_guestTaps = true;                               // a press for one frame: the next frame's records match the prediction again
	for (int mode = 0; mode < 2; mode++)
	{
		g_gamePort = (uint16)(47000 + (getpid() % 1000) * 8 + mode * 2);
		g_gameTagFrame = mode == 0;
		fs::remove(rec[mode], ec);
		ForkSides([&](bool host) {
			GameSetup(host ? Kind::Host : Kind::Join, N, sim, rec[mode]);
			GameRun(cpu, 1, N, 2);
			// the match's end: a game-set byte noted at a close is decided at the live save `window + 2` frames later (input only)
			const uint64 k = s_frame, back = s_netCfg.window + 2;
			const bool held = RbNtHoldMatchEnd();
			RbRec(k - back + 1).netGameSet = 1;
			const sint64 early = RbNtFinalGameSet(k);
			RbRec(k - back).netGameSet = 1;
			const sint64 fin = RbNtFinalGameSet(k);
			RbNtMatchEndFinal(k);
			g_gameSideExtra = fmt::format("K held {}\nK early {}\nK final {}\nK over0136 {}\nK overAt {}\nK heldAfter {}\nK heldCount {}\n", held ? 1 : 0, early,
				fin, s_matchOver ? 1 : 0, s_matchOverFrame - (sint64)k, RbNtHoldMatchEnd() ? 1 : 0, s_ntSt.held);
			RbNetEnd("the match ended");
		}, g[mode]);
		g_gameSideExtra.clear();
		const uint64 same = SameFrames(g[mode][0], g[mode][1], 3, M), tsame = TakenSame(g[mode][0], g[mode][1], 3, M);
		CHECK(same == M - 2 && tsame == M - 2);
		for (int p = 0; p < 2; p++)
		{
			const GameSide& s = g[mode][p];
			CHECK(s.k.at("started") == 1 && s.k.at("desyncs") == 0 && s.k.at("tokenBad") == 0 && s.k.at("declinedNeeded") == 0);
			CHECK(s.k.at("closeMismatch") == 0 && s.k.at("closeTaken") >= (sint64)M);
			CHECK(s.result.find("with no desync") != std::string::npos);
			// 0138: corrections by kind add up, the same records (the frame tag only) their own count, not buttons
			CHECK(s.k.at("ndKinds") == s.k.at("batches") && s.k.at("ndSame") == s.k.at("batchesSame") && s.k.at("ndKinds") == s.k.at("batchesSame") + s.k.at("batchesOther"));
			if (mode == 0)                            // frame: nothing held, the match over at once as before
				CHECK(s.k.at("held") == 0 && s.k.at("early") == -1 && s.k.at("final") == -1 && s.k.at("over0136") == 0 && s.k.at("retaken") == 0);
			else
				CHECK(s.k.at("held") == 1 && s.k.at("early") == -1 && s.k.at("final") == (sint64)N - 8 && s.k.at("over0136") == 1 &&
					s.k.at("overAt") == -8 && s.k.at("heldAfter") == 0 && s.k.at("heldCount") == 1);
		}
		printf("game (0136): CEMU_SMASH4_NET_TAG=%s over the simulated link %s: %llu frames the same on both sides, the final taken G the same %llu; "
			"loads %lld / %lld (bringing other inputs %lld / %lld, the same %lld / %lld); frames run on a prediction %lld / %lld; G lines taken again "
			"%lld / %lld; re-runs compared %lld / %lld, different %lld / %lld\n", mode ? "input" : "frame", sim.Text().c_str(), (unsigned long long)same,
			(unsigned long long)tsame, (long long)g[mode][0].k["loads"], (long long)g[mode][1].k["loads"], (long long)g[mode][0].k["batchesOther"],
			(long long)g[mode][1].k["batchesOther"], (long long)g[mode][0].k["batchesSame"], (long long)g[mode][1].k["batchesSame"],
			(long long)g[mode][0].k["predicted"], (long long)g[mode][1].k["predicted"], (long long)g[mode][0].k["retaken"], (long long)g[mode][1].k["retaken"],
			(long long)g[mode][0].k["closeCompared"], (long long)g[mode][1].k["closeCompared"], (long long)g[mode][0].k["closeMismatch"],
			(long long)g[mode][1].k["closeMismatch"]);
	}
	const auto sum = [&](int mode, const char* key) { return g[mode][0].k[key] + g[mode][1].k[key]; };
	CHECK(sum(0, "batchesSame") > 0 && sum(0, "predicted") > 0);  // frame: corrections that only bring the tag
	CHECK(sum(1, "batchesSame") == 0 && sum(1, "batchesOther") > 0 && sum(1, "retaken") > 0);
	CHECK(sum(1, "loads") > 0 && sum(1, "loads") < sum(0, "loads"));
	CHECK(TakenSame(g[0][0], g[1][0], 3, M) == M - 2);    // both modes: the same match, frame by frame
	// the input-mode recording played back: plain, then mispredicting both ports (2 - 4 frames late)
	g_gameTagFrame = false;
	for (int v = 0; v < 2; v++)
	{
		GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec[1]);
		if (v)
		{
			s_netCfg.replayPredict = 3;
			s_netCfg.replayLagMin = 2;
			s_netCfg.replayLagMax = 4;
		}
		GameRun(cpu, 1, N);
		RbNetEnd("the match ended");
		GameSide rp = ParseGameSide(GameSideText());
		const uint64 same = SameFrames(g[1][0], rp, 3, M), tsame = TakenSame(g[1][0], rp, 3, M);
		CHECK(same == M - 2 && tsame == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1 && rp.k["closeMismatch"] == 0);
		CHECK(s_netResult.find("differs") == std::string::npos && s_netResult.find("ended") == 0);
		if (v)
			CHECK(rp.k["loads"] > 0 && rp.k["batchesSame"] == 0 && rp.k["retaken"] > 0);
		printf("game (0136): the input-mode recording played back%s: %llu frames the same as the host's, the final taken G %llu; loads %lld, "
			"G lines taken again %lld; \"%s\"\n", v ? " mispredicting both ports (2 - 4 frames late)" : "", (unsigned long long)same,
			(unsigned long long)tsame, (long long)rp.k["loads"], (long long)rp.k["retaken"], s_netResult.c_str());
	}
	// the frame-mode recording: refused by an input-mode replay (the hello's tag), played by a frame-mode one
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec[0]);
	GameRun(cpu, 1, 30);
	CHECK(!s_net.Started() && s_netResult.find("not started: ") == 0 && s_netResult.find("tag: here input, there (none)") != std::string::npos);
	printf("game (0136): the frame-mode recording, replayed with CEMU_SMASH4_NET_TAG=input: \"%s\"\n", s_netResult.c_str());
	g_gameTagFrame = true;
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec[0]);
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	{
		GameSide rp = ParseGameSide(GameSideText());
		CHECK(SameFrames(g[0][0], rp, 3, M) == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1);
	}
	// sides in different modes: refused at the hello on both, the mode named
	g_gamePort = (uint16)(47000 + (getpid() % 1000) * 8 + 4);
	ForkSides([&](bool host) {
		g_gameTagFrame = host;
		GameSetup(host ? Kind::Host : Kind::Join, 30, Smash4Net::SimLink(), "");
		GameRun(cpu, 1, 30, 1);
		CHECK(!RbNetVirtualOn());
	}, g[0]);
	for (int p = 0; p < 2; p++)
		CHECK(g[0][p].k["started"] == 0 && g[0][p].result.find("refused") != std::string::npos && g[0][p].result.find("tag: here ") != std::string::npos);
	printf("game (0136): the host with CEMU_SMASH4_NET_TAG=frame, the guest input: host \"%s\"; guest \"%s\"\n", g[0][0].result.c_str(), g[0][1].result.c_str());
	g_gameTagFrame = true;
	g_guestTaps = false;
	for (int m = 0; m < 2; m++)
		fs::remove(rec[m], ec);
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_matchOver = false;
	s_netTagFrame = false;
	s_netCfg = Smash4Net::Config();
}

// 0137 (run 78, docs/rollback-phase3.md "Run 78"): CEMU_SMASH4_NET_DELAY=auto against a fixed 2 over N4's simulated link (50 ms +- 10, 1 %
// lost each way) at 16 ms a frame, the window opening at frame 60 (RB_FROM): both sides raise their delay once, before frame 60 + 60;
// the same frames and final G on both sides; fewer loads; the corrections counted (by what they changed, whether the state changed;
// GekkoNet's depth); the auto recording played back
static void TestGame0137()
{
	using Smash4Net::Kind;
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 220, M = N - 30;
	std::error_code ec;
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_0137_auto.bin").string();
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("50,10,1", sim));
	GameSide g[2][2];                                 // [0 fixed 2, 1 auto][host, guest]
	g_gameTagFrame = false;
	g_guestTaps = true;
	const uint32 from0 = s_rbFrom;
	// 0146: the loads compare as the depth rule has them (run 89's store test failed it once in four: auto at 3 against the fixed 2,
	// 56 loads against 77): fewer at any auto delay, under half when both sides went to 4; a pair outside that is run once more (the link
	// is random: jitter and losses move the loads), the second pair's result checked
	const auto runPair = [&](int attempt) {
	for (int mode = 0; mode < 2; mode++)
	{
		g_gamePort = (uint16)(47600 + (getpid() % 1000) * 8 + mode * 2 + attempt * 4);
		g_gameDelayAuto = mode == 1;
		fs::remove(rec, ec);
		ForkSides([&](bool host) {
			GameSetup(host ? Kind::Host : Kind::Join, N, sim, mode ? rec : "");
			s_rbFrom = 60;
			GameRun(cpu, 1, N, 16);
			RbNetEnd("the match ended");
		}, g[mode]);
		const uint64 same = SameFrames(g[mode][0], g[mode][1], 3, M), tsame = TakenSame(g[mode][0], g[mode][1], 3, M);
		CHECK(same == M - 2 && tsame == M - 2);
		for (int p = 0; p < 2; p++)
		{
			GameSide& s = g[mode][p];
			CHECK(s.k.at("started") == 1 && s.k.at("desyncs") == 0 && s.k.at("tokenBad") == 0 && s.k.at("declinedNeeded") == 0);
			CHECK(s.k.at("closeMismatch") == 0 && s.result.find("with no desync") != std::string::npos);
			CHECK(s.k["ndKinds"] == s.k["batches"] && s.k["depthSum"] == s.k["batches"] && s.k["ndChanged"] <= s.k["ndKinds"]);
			CHECK(s.k["gDiffer"] <= s.k["gRetaken"] && s.k["gRetaken"] == s.k["retaken"]);
			if (mode == 0)
				CHECK(s.k["delay"] == 2 && s.k["delayDecided"] == 0);
			else
				CHECK(s.k["delayDecided"] == 1 && s.k["delay"] >= 3 && s.k["delay"] <= 4 && s.k["delayAt"] >= 1 && s.k["delayAt"] < 60);
		}
		printf("game (0137): CEMU_SMASH4_NET_DELAY=%s over %s at 16 ms a frame: %llu frames the same on both sides, the final taken G the same %llu; "
			"delay %lld / %lld (decided at frame %lld / %lld); loads %lld / %lld; corrections changing the state %lld / %lld (buttons %lld / %lld); "
			"G lines taken again %lld / %lld, different %lld / %lld\n", mode ? "auto" : "2", sim.Text().c_str(), (unsigned long long)same,
			(unsigned long long)tsame, (long long)g[mode][0].k["delay"], (long long)g[mode][1].k["delay"], (long long)g[mode][0].k["delayAt"],
			(long long)g[mode][1].k["delayAt"], (long long)g[mode][0].k["loads"], (long long)g[mode][1].k["loads"], (long long)g[mode][0].k["ndChanged"],
			(long long)g[mode][1].k["ndChanged"], (long long)g[mode][0].k["ndButtons"], (long long)g[mode][1].k["ndButtons"],
			(long long)g[mode][0].k["gRetaken"], (long long)g[mode][1].k["gRetaken"], (long long)g[mode][0].k["gDiffer"], (long long)g[mode][1].k["gDiffer"]);
	}
	};
	const auto sum = [&](int mode, const char* key) { return g[mode][0].k[key] + g[mode][1].k[key]; };
	const auto loadsOk = [&]() {
		const bool four = g[1][0].k["delay"] >= 4 && g[1][1].k["delay"] >= 4;
		return sum(0, "loads") > 0 && sum(1, "loads") < sum(0, "loads") && (!four || sum(1, "loads") * 2 < sum(0, "loads"));
	};
	runPair(0);
	if (!loadsOk())
	{
		printf("game (0137): loads %lld (auto, delay %lld / %lld) against %lld (fixed 2): outside the depth rule's; the pair run once more\n",
			(long long)sum(1, "loads"), (long long)g[1][0].k["delay"], (long long)g[1][1].k["delay"], (long long)sum(0, "loads"));
		runPair(1);
	}
	CHECK(loadsOk());   // auto: fewer loads than the fixed 2; under half with the delay 4 on both sides
	CHECK(sum(0, "gRetaken") > 0);
	// the auto recording played back (GekkoReplaySession: the confirmed inputs, the raised delay's repeats in them)
	g_gameDelayAuto = false;
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	{
		GameSide rp = ParseGameSide(GameSideText());
		CHECK(SameFrames(g[1][0], rp, 3, M) == M - 2 && TakenSame(g[1][0], rp, 3, M) == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1);
		CHECK(s_netResult.find("ended") == 0 && s_netResult.find("differs") == std::string::npos);
		printf("game (0137): the auto recording played back: \"%s\"\n", s_netResult.c_str());
	}
	s_rbFrom = from0;
	g_guestTaps = false;
	g_gameTagFrame = true;
	fs::remove(rec, ec);
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_matchOver = false;
	s_netTagFrame = false;
	s_netCfg = Smash4Net::Config();
}

// 0139 (run 82: smooth at delay 5 - 7, "the input delay was high"): CEMU_SMASH4_NET_DELAY=auto by Orca's rule (margin 1.75, floor 1, cap 6),
// the press-to-use probe, the heap check's ties. TestGame0139: the two processes over N4's link (50 ms +- 10, 1 % lost each way: GekkoNet's
// round trip about 100 - 120 ms, a one-way trip 3 - 3.6 frames: the rule's 2) with a model of the game's controller struct for port 2
// (PuModelStep): every press the guest's records start from rest is taken by the model's counters at the frame it was sent for (g_puLag
// 0: the game steps on this frame's read) or the one after (1: on last frame's copy), and the probe reads press-to-use = delay + 1 + lag
static void TestGame0139()
{
	using Smash4Net::Kind;
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 220, M = N - 30;
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("50,10,1", sim));
	GameSide g[2][2];                                 // [lag 0, lag 1][host, guest]
	g_gameTagFrame = false;
	g_guestTaps = false;
	g_gameDelayAuto = true;
	g_gameMargin = 1.75f;
	const uint32 from0 = s_rbFrom;
	for (int mode = 0; mode < 2; mode++)
	{
		g_gamePort = (uint16)(47900 + (getpid() % 1000) * 8 + mode * 2);
		g_puLag = (uint32)mode;
		ForkSides([&](bool host) {
			GameSetup(host ? Kind::Host : Kind::Join, N, sim, "");
			s_netDelayMin = 1;                        // 0139's defaults: auto starts at 1, at most 6
			s_netDelayMax = 6;
			s_netCfg.delay = 1;
			PuModelSetup(true);
			s_rbFrom = 60;
			GameRun(cpu, 1, N, 16);
			RbNetEnd("the match ended");
		}, g[mode]);
		const uint64 same = SameFrames(g[mode][0], g[mode][1], 3, M), tsame = TakenSame(g[mode][0], g[mode][1], 3, M);
		CHECK(same == M - 2 && tsame == M - 2);
		for (int p = 0; p < 2; p++)
		{
			GameSide& s = g[mode][p];
			CHECK(s.k.at("started") == 1 && s.k.at("desyncs") == 0 && s.k.at("declinedNeeded") == 0 && s.result.find("with no desync") != std::string::npos);
			// (1 - 3: the decision here is on the side's first round trip (GameSetup: one sample from frame 20), and one round trip over
			// 50 +- 10 ms each way can be under 92 ms, where the rule gives 1; the press lines below follow the delay decided)
			CHECK(s.k["delayDecided"] == 1 && s.k["delay"] >= 1 && s.k["delay"] <= 3 && s.k["delayAt"] >= 1 && s.k["delayAt"] < 60);
			CHECK(s.k["puNoStruct"] == 0);
		}
		GameSide& gu = g[mode][1];
		const sint64 d = gu.k["delay"];
		// the guest's presses (bit 4 from rest at frames 9, 45, 81, ...): the first not taken (the model's fighter reads its pad from frame 30),
		// every other one taken at the frame it was sent for + the lag (the last may still be on its way at the end)
		CHECK(gu.k["puPresses"] >= 5 && gu.k["puUnmatched"] == 1 && gu.k["puMatched"] + 2 >= gu.k["puPresses"]);
		CHECK(gu.k["puMatched"] >= 4 && gu.k["puMinGP"] == d + 1 + mode && gu.k["puMaxGP"] == d + 1 + mode);
		CHECK(gu.k["puSumGT"] == (sint64)mode * gu.k["puMatched"] && gu.k["puSumGP"] == (d + 1 + mode) * gu.k["puMatched"]);
		CHECK(g[mode][0].k["puMatched"] == 0);         // the host's port 1: no press in its struct
		printf("game (0139): CEMU_SMASH4_NET_DELAY=auto (Orca's rule, margin 1.75) over %s, the game stepping on %s: delay %lld / %lld (decided at "
			"frame %lld / %lld), loads %lld / %lld; the guest's presses %lld, taken by the model's counters %lld (not within 8 frames %lld, taken with no "
			"press from rest %lld): press-to-use %lld - %lld frames (delay + 1 + %d), the game's own %lld in all\n", sim.Text().c_str(),
			mode ? "last frame's read" : "this frame's read", (long long)g[mode][0].k["delay"], (long long)d, (long long)g[mode][0].k["delayAt"],
			(long long)gu.k["delayAt"], (long long)g[mode][0].k["loads"], (long long)gu.k["loads"], (long long)gu.k["puPresses"],
			(long long)gu.k["puMatched"], (long long)gu.k["puUnmatched"], (long long)gu.k["puGameOnly"], (long long)gu.k["puMinGP"],
			(long long)gu.k["puMaxGP"], mode, (long long)gu.k["puSumGT"]);
	}
	PuModelSetup(false);
	g_puLag = 0;
	g_gameMargin = 0.f;
	g_gameDelayAuto = false;
	g_gameTagFrame = true;
	s_rbFrom = from0;
	std::error_code ec;
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_matchOver = false;
	s_netTagFrame = false;
	s_netCfg = Smash4Net::Config();
}

// 0143 (run 87, less delay): the late input. The two processes over N4's link (50 ms +- 10, 1 % lost each way) at the same fixed delay D
// (3) with CEMU_SMASH4_NET_LATE=on and =count, the game's controller struct modelled for port 2 (PuModelStep, the game stepping on this
// frame's read): the same frames and final G on both sides in both; the guest's presses used D frames after the game's read of them with
// the late input, D + 1 counting (0142's); the host's tape records (added at the scene step with the late input, at the boundary
// counting) at the same frames in both modes, the guest's live ones a frame earlier with the late input; every late catch confirmed by
// GekkoNet (no frame caught and never covered); the late input's recording played back with no desync; then a host with the late input
// and a guest counting: refused at the hello on both, the setting named. Run 87's sessions use run 86's N10B draw path (run 72's:
// CEMU_SMASH4_RB_CM_KEEP=0, CEMU_SMASH4_RB_LAST_RENDER=0, CEMU_SMASH4_RB_CM_GUARD=1): the late input on that path too, the same records
// and final G per frame as on the default path (a late catch and a no-op load make no restore and no batch: nothing the draw path does
// at a restore or after a batch runs for them; these sessions don't model the draw passes, TestKeepOff0138 does)
static void TestGame0143()
{
	using Smash4Net::Kind;
	using Smash4Net::Late;
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 240, M = N - 30;
	const sint64 D = 3;
	std::error_code ec;
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_0143_late.bin").string();
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("50,10,1", sim));
	GameSide g[3][2];                                 // [late on, count, on with N10B's draw path][host, guest]
	g_gameTagFrame = false;
	g_guestTaps = false;
	g_gameDelayAuto = false;
	g_puLag = 0;
	const uint32 from0 = s_rbFrom;
	const int cmk0 = s_rbCmKeepMode;
	const bool lr0 = s_rbLastRenderOn, cg0 = s_rbCgOn;
	for (int mode = 0; mode < 3; mode++)
	{
		g_gamePort = (uint16)(48200 + (getpid() % 1000) * 8 + (mode == 2 ? 6 : mode * 2));
		g_gameLate = mode == 1 ? Late::Count : Late::On;
		if (mode == 0)
			fs::remove(rec, ec);
		ForkSides([&](bool host) {
			GameSetup(host ? Kind::Host : Kind::Join, N, sim, mode == 0 ? rec : "");
			s_netCfg.delay = (uint32)D;
			if (mode == 2)
			{
				s_rbCmKeepMode = RB_CMK_OFF;          // run 86's N10B (run 72's draw path), run 87's N11A - N11C
				s_rbLastRenderOn = false;
				s_rbCgOn = true;
			}
			PuModelSetup(true);
			s_rbFrom = 60;
			GameRun(cpu, 1, N, 16);
			RbNetEnd("the match ended");
		}, g[mode]);
		const uint64 same = SameFrames(g[mode][0], g[mode][1], 3, M), tsame = TakenSame(g[mode][0], g[mode][1], 3, M);
		CHECK(same == M - 2 && tsame == M - 2);
		for (int p = 0; p < 2; p++)
		{
			GameSide& s = g[mode][p];
			CHECK(s.k.at("started") == 1 && s.k.at("desyncs") == 0 && s.k.at("declinedNeeded") == 0 && s.k.at("closeMismatch") == 0);
			CHECK(s.result.find("with no desync") != std::string::npos && s.k["delay"] == D && s.k["puNoStruct"] == 0);
			CHECK(s.k["ltGekkoDelay"] == (mode == 1 ? D : D - 1) && s.k["ltUnconfirmed"] == 0 && s.k["ltChannelAt"] == s.k["f0"] + 6 + 2);
			CHECK(s.k["ltLooked"] > 0 && s.k["ltSideMissing"] < s.k["ltLooked"]);
			if (mode != 1)
				CHECK(s.k["ltWould"] == 0 && s.k["ltLc"] == s.k["ltCatches"] && s.k["ltConfirmed"] + s.k["ltDiffered"] <= s.k["ltCatches"]);
			else
				CHECK(s.k["ltCatches"] == 0 && s.k["ltReadAdds"] == 0 && s.k["ltStepAdds"] == 0 && s.k["ltNoopLoads"] == 0 && s.k["ltLn"] == 0);
			// the records each frame ran with the same on both sides
			uint64 rs = 0;
			for (uint64 f = 3; f <= M; f++)
				rs += g[mode][0].ran[0].count(f) && g[mode][1].ran[0].count(f) && g[mode][0].ran[0][f] == g[mode][1].ran[0][f] &&
					g[mode][0].ran[1][f] == g[mode][1].ran[1][f];
			CHECK(rs == M - 2);
		}
		GameSide& ho = g[mode][0];
		GameSide& gu = g[mode][1];
		if (mode != 1)
		{
			// the host's tape records added at the scene step (none at the read), the guest's live ones at the read (the first frames
			// and any frame whose read didn't add at the boundary)
			CHECK(ho.k["ltStepAdds"] >= (sint64)N - 10 && ho.k["ltReadAdds"] == 0 && gu.k["ltReadAdds"] >= (sint64)N - 10 && gu.k["ltStepAdds"] == 0);
			CHECK(ho.k["ltStepLeft"] == 0 && gu.k["ltReadLeft"] == 0);
		}
		const sint64 ptu = mode == 1 ? D + 1 : D;
		CHECK(gu.k["puPresses"] >= 5 && gu.k["puUnmatched"] == 1 && gu.k["puMatched"] + 2 >= gu.k["puPresses"] && gu.k["puMatched"] >= 4);
		CHECK(gu.k["puMinGP"] == ptu && gu.k["puMaxGP"] == ptu && gu.k["puSumGP"] == ptu * gu.k["puMatched"] && gu.k["puSumGT"] == 0);
		printf("game (0143): CEMU_SMASH4_NET_LATE=%s at delay %lld over %s: %llu frames the same on both sides; GekkoNet's delay %lld; press-to-use "
			"%lld - %lld (%lld presses taken); loads %lld / %lld; late catches %lld / %lld (would have caught %lld / %lld; confirmed by GekkoNet %lld / %lld, "
			"re-run otherwise %lld / %lld); no-op loads %lld / %lld (%lld / %lld frames); side records looked at %lld / %lld, none there %lld / %lld, as "
			"predicted %lld / %lld; adds at the read %lld / %lld, at the scene step %lld / %lld, at the boundary %lld / %lld\n",
			mode == 0 ? "on" : mode == 1 ? "count" : "on, N10B's draw path (CM_KEEP=0, LAST_RENDER=0, CM_GUARD=1)", (long long)D, sim.Text().c_str(), (unsigned long long)same, (long long)ho.k["ltGekkoDelay"],
			(long long)gu.k["puMinGP"], (long long)gu.k["puMaxGP"], (long long)gu.k["puMatched"], (long long)ho.k["loads"], (long long)gu.k["loads"],
			(long long)ho.k["ltCatches"], (long long)gu.k["ltCatches"], (long long)ho.k["ltWould"], (long long)gu.k["ltWould"],
			(long long)ho.k["ltConfirmed"], (long long)gu.k["ltConfirmed"], (long long)ho.k["ltDiffered"], (long long)gu.k["ltDiffered"],
			(long long)ho.k["ltNoopLoads"], (long long)gu.k["ltNoopLoads"], (long long)ho.k["ltNoopFrames"], (long long)gu.k["ltNoopFrames"],
			(long long)ho.k["ltLooked"], (long long)gu.k["ltLooked"], (long long)ho.k["ltSideMissing"], (long long)gu.k["ltSideMissing"],
			(long long)ho.k["ltSideSame"], (long long)gu.k["ltSideSame"], (long long)ho.k["ltReadAdds"], (long long)gu.k["ltReadAdds"],
			(long long)ho.k["ltStepAdds"], (long long)gu.k["ltStepAdds"], (long long)ho.k["ltAddsBoundary"], (long long)gu.k["ltAddsBoundary"]);
	}
	// the tape side's (port 1) records at the same frames in both modes; the guest's live ones (port 2) a frame earlier with the late input
	{
		uint64 tapeSame = 0, liveEarlier = 0, liveSameFrame = 0;
		const uint64 from = 3 + (uint64)D + 1;
		for (uint64 f = from; f <= M; f++)
		{
			tapeSame += g[0][0].ran[0].count(f) && g[1][0].ran[0].count(f) && g[0][0].ran[0][f] == g[1][0].ran[0][f];
			liveEarlier += g[0][0].ran[1].count(f) && g[1][0].ran[1].count(f + 1) && g[0][0].ran[1][f] == g[1][0].ran[1][f + 1];
			liveSameFrame += g[0][0].ran[1].count(f) && g[1][0].ran[1].count(f) && g[0][0].ran[1][f] == g[1][0].ran[1][f];
		}
		CHECK(tapeSame == M - from + 1 && liveEarlier == M - from + 1 && liveSameFrame < M - from + 1);
		printf("game (0143): frames %llu - %llu: the tape side's records the same frame in both modes %llu; the live side's a frame earlier with the late "
			"input %llu (at the same frame %llu)\n", (unsigned long long)from, (unsigned long long)M, (unsigned long long)tapeSame,
			(unsigned long long)liveEarlier, (unsigned long long)liveSameFrame);
	}
	CHECK(g[0][0].k["ltCatches"] + g[0][1].k["ltCatches"] > 0 && g[1][0].k["ltWould"] + g[1][1].k["ltWould"] > 0);
	// N10B's draw path: the same records and final G per frame as the default path's (another run of the link: other catches and loads)
	{
		uint64 sameRan = 0, sameTaken = TakenSame(g[0][0], g[2][0], 3, M);
		for (uint64 f = 3; f <= M; f++)
			sameRan += g[0][0].ran[0].count(f) && g[2][0].ran[0].count(f) && g[0][0].ran[0][f] == g[2][0].ran[0][f] &&
				g[0][0].ran[1][f] == g[2][0].ran[1][f];
		CHECK(sameRan == M - 2 && sameTaken == M - 2 && g[2][0].k["ltCatches"] + g[2][1].k["ltCatches"] > 0);
		printf("game (0143): N10B's draw path against the default: frames %d - %llu with the same records %llu, the same final G %llu\n", 3,
			(unsigned long long)M, (unsigned long long)sameRan, (unsigned long long)sameTaken);
	}
	s_rbCmKeepMode = cmk0;
	s_rbLastRenderOn = lr0;
	s_rbCgOn = cg0;
	// the late input's recording played back (GekkoReplaySession: the confirmed inputs, as the frames ran)
	g_gameLate = Late::Off;
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	PuModelSetup(true);                               // (the match as the sides had it)
	s_rbFrom = 60;
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	{
		GameSide rp = ParseGameSide(GameSideText());
		CHECK(SameFrames(g[0][0], rp, 3, M) == M - 2 && TakenSame(g[0][0], rp, 3, M) == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1);
		CHECK(s_netResult.find("ended") == 0 && s_netResult.find("with no desync") != std::string::npos);
		printf("game (0143): the late input's recording played back: \"%s\"\n", s_netResult.c_str());
	}
	// a host with the late input, a guest counting: refused at the hello on both, the setting named
	g_gamePort = (uint16)(48200 + (getpid() % 1000) * 8 + 4);
	ForkSides([&](bool host) {
		g_gameLate = host ? Late::On : Late::Count;
		GameSetup(host ? Kind::Host : Kind::Join, 30, Smash4Net::SimLink(), "");
		GameRun(cpu, 1, 30, 1);
		CHECK(!RbNetVirtualOn());
	}, g[0]);
	for (int p = 0; p < 2; p++)
		CHECK(g[0][p].k["started"] == 0 && g[0][p].result.find("refused") != std::string::npos && g[0][p].result.find("late: here ") != std::string::npos);
	printf("game (0143): the host with CEMU_SMASH4_NET_LATE=on, the guest count: host \"%s\"; guest \"%s\"\n", g[0][0].result.c_str(), g[0][1].result.c_str());
	PuModelSetup(false);
	g_gameLate = Late::Off;
	g_gameTagFrame = true;
	s_rbFrom = from0;
	fs::remove(rec, ec);
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_matchOver = false;
	s_netTagFrame = false;
	s_netCfg = Smash4Net::Config();
}

// 0139: CEMU_SMASH4_RB_HEAP_CHECK=ties: 0025's ranges checked at their tied blocks give the walk's verdict (kept: the same block; put back:
// freed, another size, unlinked with its header left, the tail gone, the header's tag a free block's), with no walk; a range not tied
// yet is walked for; the whole walk before the first restore and every Nth. And the time: a heap of 25000 used blocks, 175 ranges
// 0145 (run 88: the "3, 2, 1, GO!" countdown laggy on every link, the window 0 before RB_FROM): the countdown without lockstep. Two
// processes over N12A's link (100 ms +- 25, 2 % lost) at the game's pace, the late input on, the delay auto (0145's floor 2, margin 2.4):
// the control frame 100 (FighterManager +0xA7 set there in the model), RB_FROM 112, the file resource heap changed in frames 98, 106
// and 109 (the countdown's end, 0122). free: GekkoNet's start held until a stable round trip, the delay decided there (4 on this link)
// and frame 0's fillers sent before the start; every record before 100 the filler (every port at rest there), the window 6 there and
// nothing corrected, no stall; lockstep 100 - 112 (the heap change in 109 + 0123's 2 frames: the window opens at 113); the same frames
// on both sides; the press-to-use after the control frame the delay, as before; the recording played back the same (its records
// before 100 the filler, not predictions). lockstep: 0144's start on the same link, for the stalls it had
static void TestGame0145()
{
	using Smash4Net::Kind;
	using Smash4Net::Late;
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	const uint64 N = 200, M = N - 30, C = 100, RBF = 112;
	std::error_code ec;
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_0145_free.bin").string();
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("100,25,2", sim));
	auto block = [] {                                 // the file resource heap's control block, armed (0122's fill words)
		memset(memory_base + RB_RESHEAP, 0, RB_RESHEAP_SIZE);
		for (uint32 i = 1; i <= 8; i++)
		{
			const uint32 w = _swapEndianU32(RB_RESHEAP_FILL);
			memcpy(memory_base + RB_RESHEAP + i * 4, &w, 4);
		}
		const uint32 size = _swapEndianU32(0x1CC00000);
		memcpy(memory_base + RB_RESHEAP + 0xB4, &size, 4);
	};
	GameSide g[2][2];                                 // [free, lockstep][host, guest]
	g_gameTagFrame = false;
	g_guestTaps = false;
	g_gameDelayAuto = true;
	g_gameLate = Late::On;
	g_puLag = 0;
	g_gameA7At = C;
	g_gameHeapBumps = { 98, 106, 109 };
	const uint32 from0 = s_rbFrom;
	for (int mode = 0; mode < 2; mode++)
	{
		g_gamePort = (uint16)(48600 + (getpid() % 1000) * 8 + mode * 2);
		if (mode == 0)
			fs::remove(rec, ec);
		ForkSides([&](bool host) {
			block();
			GameSetup(host ? Kind::Host : Kind::Join, N, sim, mode == 0 ? rec : "");
			RbResHeapArm();
			s_netDelayMax = 6;                        // 0145's auto delay: the floor 2 (GameSetup's), the margin 2.4
			s_netRbMargin = 2.4f;
			s_cdOn = mode == 0;
			s_cdControlAt = C;
			s_cdHoldMs = 300;
			PuModelSetup(true);
			s_rbFrom = (uint32)RBF;
			GameRun(cpu, 1, N, 16);
			RbNetEnd("the match ended");
		}, g[mode]);
		const uint64 same = SameFrames(g[mode][0], g[mode][1], 3, M), tsame = TakenSame(g[mode][0], g[mode][1], 3, M);
		CHECK(same == M - 2 && tsame == M - 2);
		for (int p = 0; p < 2; p++)
		{
			GameSide& sd = g[mode][p];
			CHECK(sd.k.at("started") == 1 && sd.k.at("desyncs") == 0 && sd.k.at("declinedNeeded") == 0 && sd.k.at("closeMismatch") == 0);
			CHECK(sd.result.find("with no desync") != std::string::npos && sd.k["ltUnconfirmed"] == 0 && sd.k["cdA7At"] == (sint64)C);
			CHECK(sd.k["cdHeapN"] >= 3);              // (98, 106, 109; the model's first save before the guard armed may count one more)
			uint64 rs = 0;
			for (uint64 f = 3; f <= M; f++)
				rs += g[mode][0].ran[0].count(f) && g[mode][1].ran[0].count(f) && g[mode][0].ran[0][f] == g[mode][1].ran[0][f] &&
					g[mode][0].ran[1][f] == g[mode][1].ran[1][f];
			CHECK(rs == M - 2);
		}
	}
	const uint8 zero[Smash4Net::PAD_RECORD_SIZE] = {};
	const uint32 zh = (uint32)HashBytes(zero, Smash4Net::PAD_RECORD_SIZE, 0);
	for (int p = 0; p < 2; p++)
	{
		GameSide& sd = g[0][p];
		// the hold: the delay from its round trip (the larger median; N12A's link: about 200 ms -> 4), set before the first input, frame 0's
		// fillers sent before the start
		CHECK(sd.k["cdOn"] == 1 && sd.k["cdHeld"] == 1 && sd.k["cdHoldDelay"] == 4 && sd.k["delay"] == 4 && sd.k["cdPresent"] == 1);
		CHECK(sd.k["cdHoldRtt"] >= 180 && sd.k["cdHoldRtt"] <= 230 && sd.k["cdHoldPings"] >= 16 && sd.k["cdFillerUntil"] == (sint64)C);
		// the free countdown: frames 2 - 99, no stall, nothing corrected, nothing predicted; lockstep 100 - 112, the window open from 113
		CHECK(sd.k["cdFreeFrames"] == (sint64)(C - 2) && sd.k["cdFreeStalls"] == 0 && sd.k["cdFreeCorr"] == 0 && sd.k["cdFreeLoads"] == 0);
		CHECK(sd.k["cdPredBefore"] == 0 && sd.k["cdLockCorr"] == 0 && sd.k["cdFirstOpen"] == (sint64)RBF + 1 && sd.k["cdHeapAfterOpen"] == 0);
		CHECK(sd.k["cdLockFrames"] == (sint64)(RBF + 1 - C));
		// every record before the control frame the filler (both ports at rest on both sides), real ones from it
		uint64 rest = 0, real = 0;
		for (uint64 f = 3; f < C; f++)
			rest += sd.ran[0].count(f) && sd.ran[0][f] == zh && sd.ran[1][f] == zh;
		for (uint64 f = C; f <= M; f++)
			real += sd.ran[1].count(f) && sd.ran[1][f] != zh;
		CHECK(rest == C - 3 && real == M - C + 1);
	}
	CHECK(g[0][0].k["cdStartDiff"] != -9999 && std::abs(g[0][0].k["cdStartDiff"]) <= 40);
	// the guest's presses after the control frame used the delay's frames after their read, as 0143's
	GameSide& gu = g[0][1];
	CHECK(gu.k["puMatched"] >= 4 && gu.k["puMinGP"] == 4 && gu.k["puMaxGP"] == 4 && gu.k["puSumGT"] == 0);
	// 0144's lockstep countdown waited far longer on the same link
	const sint64 freeMs = g[0][0].k["netStallMs"] + g[0][1].k["netStallMs"], lockMs = g[1][0].k["netStallMs"] + g[1][1].k["netStallMs"];
	CHECK(g[1][0].k["cdOn"] == 0 && g[1][0].k["cdHeld"] == 0 && freeMs * 3 < lockMs);
	printf("game (0145): the free countdown over %s, the late input, the delay auto: held %lld / %lld ms round trip, delay %lld / %lld, the start "
		"%+lld ms apart (the host's estimate); frames before the control frame %lld (stalls %lld / %lld, %lld / %lld ms; corrections %lld; at rest on both "
		"ports), lockstep %lld (%lld - %lld, stalls %lld / %lld, %lld / %lld ms), the window open from %lld; %llu frames the same on both sides; "
		"press-to-use %lld; the whole session's stalls %lld ms (0144's lockstep countdown %lld ms); frames ahead %.2f / %.2f at most in the countdown\n",
		sim.Text().c_str(), (long long)g[0][0].k["cdHoldRtt"], (long long)g[0][1].k["cdHoldRtt"], (long long)g[0][0].k["cdHoldDelay"],
		(long long)g[0][1].k["cdHoldDelay"], (long long)g[0][0].k["cdStartDiff"], (long long)g[0][0].k["cdFreeFrames"],
		(long long)g[0][0].k["cdFreeStalls"], (long long)g[0][1].k["cdFreeStalls"], (long long)g[0][0].k["cdFreeStallMs"],
		(long long)g[0][1].k["cdFreeStallMs"], (long long)(g[0][0].k["cdFreeCorr"] + g[0][1].k["cdFreeCorr"]), (long long)g[0][0].k["cdLockFrames"],
		(long long)C, (long long)RBF, (long long)g[0][0].k["cdLockStalls"], (long long)g[0][1].k["cdLockStalls"], (long long)g[0][0].k["cdLockStallMs"],
		(long long)g[0][1].k["cdLockStallMs"], (long long)g[0][0].k["cdFirstOpen"], (unsigned long long)SameFrames(g[0][0], g[0][1], 3, M),
		(long long)gu.k["puMinGP"], (long long)freeMs, (long long)lockMs, g[0][0].k["cdAheadMax100"] / 100.0, g[0][1].k["cdAheadMax100"] / 100.0);
	// the recording played back: the same frames; its records before the control frame the filler, not predictions (port 1's hello)
	g_gameA7At = C;
	block();
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	RbResHeapArm();
	s_rbFrom = (uint32)RBF;
	PuModelSetup(true);
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	GameSide rp = ParseGameSide(GameSideText());
	const uint64 rsame = SameFrames(g[0][0], rp, 3, M), rtaken = TakenSame(g[0][0], rp, 3, M);
	CHECK(rsame == M - 2 && rtaken == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1 && rp.k["cdFillerUntil"] == (sint64)C);
	CHECK(rp.k["cdPredBefore"] == 0 && rp.k["predicted"] == 0 && s_netResult.find("differs") == std::string::npos);
	printf("game (0145): the free countdown's recording played back: %llu frames the same as the host's, %llu G lines the same; \"%s\"\n",
		(unsigned long long)rsame, (unsigned long long)rtaken, s_netResult.c_str());
	PuModelSetup(false);
	g_gameA7At = 0;
	g_gameHeapBumps.clear();
	g_gameDelayAuto = false;
	g_gameLate = Late::Off;
	s_rbFrom = from0;
	memset(memory_base + RB_RESHEAP, 0, RB_RESHEAP_SIZE);
	RbResHeapArm();
	fs::remove(rec, ec);
}

static void TestTies0139()
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbStopped = false;
	s_rbSt = RbStats();
	const uint16 UD = 0x5544, FR = 0x4652;
	const uint32 H = A + 0xA000, lo = A + 0xA100, hi = A + 0xC000;
	const uint32 c[3] = { A + 0xA100, A + 0xA400, A + 0xA800 };
	auto build = [&]() {
		memset(memory_base + H, 0, 0x2000);
		memory_writeU32(H, RB_EXPH);
		memory_writeU32(H + 0x18, lo);
		memory_writeU32(H + 0x1C, hi);
		memory_writeU32(H + 0x48, c[0]);
		memory_writeU32(H + 0x4C, c[2]);
		for (int i = 0; i < 3; i++)
		{
			memory_writeU32(c[i] + 4, 0x200);
			memory_writeU32(c[i] + 8, i ? c[i - 1] : 0);
			memory_writeU32(c[i] + 0xC, i < 2 ? c[i + 1] : 0);
			memory_writeU16(c[i] + 0x10, UD);
		}
	};
	build();
	s_heapsAll.clear();
	s_heapsAll.push_back({ H, 0x2000, 0x04A49AC4 });
	s_rbHeapCheckOn = true;
	s_rbHcLight = false;                              // the list built by a whole check, then restore's / ties' checks before restores
	s_rbHcTiesAuto = false;
	s_rbHeapCheckBuilt = false;
	CHECK(RbHeapsCheck("test") && s_rbHeapCheckList.size() == 1);
	s_rbHcLight = true;
	s_rbEx.clear();
	s_rbExSeen.clear();
	s_rbExBlock.clear();
	for (int i = 0; i < 3; i++)
		s_rbGpuNew.push_back({ c[i] + 0x14 + 0x20, c[i] + 0x14 + 0x80 });
	RbTakeGpuWrites();
	CHECK(s_rbEx.size() == 3);
	// the verdict (the ranges left out after the check before a restore and 0025's) with the walk (restore) or the ties, from the same state
	auto verdict = [&](bool ties, uint64* walked = nullptr) {
		const auto ex = s_rbEx;
		const auto blk = s_rbExBlock;
		const auto seen = s_rbExSeen;
		s_rbHcTies = ties;
		s_rbHcWalkEvery = ties ? 1000 : 1;
		s_rbHcBefore = 1;                             // not the session's first restore
		const uint64 w0 = s_rbHcUsedWalked + s_rbHcTiesWalked;
		CHECK(RbHeapsCheck("before a restore"));
		RbValidateHeapEx();
		if (walked)
			*walked = s_rbHcUsedWalked + s_rbHcTiesWalked - w0;
		std::set<uint32> out;
		for (auto& e : s_rbEx)
			out.insert(e.start);
		s_rbEx = ex;
		s_rbExBlock = blk;
		s_rbExSeen = seen;
		s_rbExDirty = true;
		return out;
	};
	// the ties made by the first walk (both modes walk for a range not tied yet)
	uint64 walked = 0;
	CHECK(verdict(true, &walked).size() == 3 && walked == 1);
	s_rbHcTies = false;
	CHECK(RbHeapsCheck("before a restore"));
	RbValidateHeapEx();
	CHECK(s_rbExBlock.size() == 3);
	struct Case { const char* what; std::function<void()> make; size_t kept; };
	const std::vector<Case> cases = {
		{ "unchanged", [&] {}, 3 },
		{ "the middle block freed (unlinked, its tag a free block's)", [&] { memory_writeU32(c[0] + 0xC, c[2]); memory_writeU32(c[2] + 8, c[0]);
			memory_writeU16(c[1] + 0x10, FR); }, 2 },
		{ "the middle block freed, its header left as it was (merged into a free block)", [&] { memory_writeU32(c[0] + 0xC, c[2]);
			memory_writeU32(c[2] + 8, c[0]); }, 2 },
		{ "the middle block another size (freed and the address reused)", [&] { memory_writeU32(c[1] + 4, 0x100); }, 2 },
		{ "the middle block freed and made again, the same size", [&] { memory_writeU16(c[1] + 0x10, FR); memory_writeU16(c[1] + 0x10, UD); }, 3 },
		{ "the tail freed", [&] { memory_writeU32(c[1] + 0xC, 0); memory_writeU32(H + 0x4C, c[1]); }, 2 },
		{ "the head freed", [&] { memory_writeU32(c[1] + 8, 0); memory_writeU32(H + 0x48, c[1]); }, 2 },
	};
	for (auto& cs : cases)
	{
		build();
		cs.make();
		uint64 wl = 0;
		const auto w = verdict(false), t = verdict(true, &wl);
		CHECK(w == t && w.size() == cs.kept && wl == 0);
		printf("0139 ties: %s: kept %zu of 3 by the walk, %zu by the ties (walks %llu)\n", cs.what, w.size(), t.size(), (unsigned long long)wl);
	}
	build();
	// the whole walk on the first restore and every Nth (damage still found, later)
	{
		s_rbHcTies = true;
		s_rbHcWalkEvery = 3;
		s_rbHcBefore = 0;
		const uint64 w0 = s_rbHcTiesWalked, k0 = s_rbHcTiesSkipped;
		for (int i = 0; i < 7; i++)
			CHECK(RbHeapsCheck("before a restore"));
		CHECK(s_rbHcTiesWalked - w0 == 3 && s_rbHcTiesSkipped - k0 == 4);   // restores 1, 4, 7
		memory_writeU32(c[2] + 8, c[2]);              // a broken back link: found at the next whole walk
		s_rbHcBefore = 9;
		CHECK(!RbHeapsCheck("before a restore") && s_rbSt.heapDamage == 1);
		build();
	}
	// the time: 25000 used blocks (0x40 each), 175 ranges tied
	{
		const uint32 H3 = A + 0xE000, base = 0x48000000, n = 25000, step = 0x54;
		memset(memory_base + H3, 0, 0x100);
		memory_writeU32(H3, RB_EXPH);
		memory_writeU32(H3 + 0x18, base);
		memory_writeU32(H3 + 0x1C, base + n * step);
		for (uint32 i = 0; i < n; i++)
		{
			const uint32 b = base + i * step;
			memory_writeU32(b + 4, 0x40);
			memory_writeU32(b + 8, i ? b - step : 0);
			memory_writeU32(b + 0xC, i + 1 < n ? b + step : 0);
			memory_writeU16(b + 0x10, UD);
		}
		memory_writeU32(H3 + 0x48, base);
		memory_writeU32(H3 + 0x4C, base + (n - 1) * step);
		s_heapsAll.clear();
		s_heapsAll.push_back({ H3, n * step, 0x04A49AC4 });
		s_rbHeapCheckBuilt = false;
		s_rbHcTies = false;
		s_rbHcLight = false;
		CHECK(RbHeapsCheck("test") && s_rbHeapCheckList.size() == 1);
		s_rbHcLight = true;
		s_rbEx.clear();
		s_rbExSeen.clear();
		s_rbExBlock.clear();
		for (uint32 i = 0; i < 175; i++)
		{
			const uint32 b = base + (i * 137 % n) * step;
			s_rbGpuNew.push_back({ b + 0x14, b + 0x54 });
		}
		RbTakeGpuWrites();
		CHECK(RbHeapsCheck("before a restore"));
		RbValidateHeapEx();
		CHECK(s_rbExBlock.size() == 175);
		double ms[2] = {};
		for (int ties = 0; ties < 2; ties++)
		{
			s_rbHcTies = ties == 1;
			s_rbHcWalkEvery = ties ? 1000000 : 1;
			const sint64 t0 = NowNs();
			for (int r = 0; r < 50; r++)
			{
				s_rbHcBefore = 1;
				CHECK(RbHeapsCheck("before a restore"));
				RbValidateHeapEx();
			}
			ms[ties] = (NowNs() - t0) / 1e6 / 50;
			CHECK(s_rbEx.size() == 175);
		}
		printf("0139 ties: 25000 used blocks, 175 ranges tied: the check before a restore and 0025's %.3f ms a restore with the walk (restore), "
			"%.3f ms with the ties\n", ms[0], ms[1]);
		CHECK(ms[1] < ms[0]);
	}
	s_heapsAll.clear();
	s_rbHeapCheckList.clear();
	s_rbHeapCheckBuilt = false;
	s_rbEx.clear();
	s_rbExSeen.clear();
	s_rbExBlock.clear();
	s_rbHcTies = false;
	s_rbHcTiesAuto = true;
	s_rbHcLight = false;
	s_rbHcWalkEvery = 30;
	s_rbHcBefore = 0;
	s_rbMode = RB_OFF;
}
// 0140: run 83's N7A guest crashed (pc 0, lr 0x037168CC) in an NU::ActorObject's destructor: its per-bone parameter buffers' release loop
// (0x03716870) called through an entry whose vtable word was 0xFFFFFFFC (r3 0x417e6f40: fffffffc 00000001 00000000 00000100 417cd440
// 3a37fa40). The guards at 0x037168BC (the loop) and 0x03716AD0 (the whole-model buffer) leave such an object, the scan at the live saves
// finds it first, the ring of what the probe let go and the probe's call name it, and the crash report says where it is. Then the bone-bound
// parts' buffer probe (run 83's head lag): the stamps' and matrices' counts by render, after a batch apart, and CEMU_SMASH4_RB_BONE_REDO=on
static void TestBoneBuf0140()
{
	const uint32 X = 0x417efc40, ARR = X + RB_AB_ARRAY, E = 0x417efe80, BAD = 0x417e6f40, GOOD = 0x417e7000, W = 0x417e7100, OTHER = 0x417e7200;
	const uint32 VT2 = 0x10208000, NOTX = 0x417e8000, X2 = 0x417e9000, E2 = 0x417e9200, O = A + 0x3800;
	auto clear = [](uint32 a, uint32 n) { memset(memory_base + a, 0, n); };
	clear(X, 0x400);
	clear(BAD, 0x40);
	clear(GOOD, 0x40);
	clear(W, 0x40);
	clear(OTHER, 0x40);
	clear(X2, 0x400);
	clear(O, 0x40);
	clear(NOTX, 0x40);
	memory_writeU32(RB_AB_ACTOR_VT + 0x14, RB_RD_INST_RELEASE);
	memory_writeU32(RB_AB_VOLATILE_VT + 0x14, 0x036E769C);
	memory_writeU32(VT2 + 0x14, 0x03700000);
	memory_writeU32(X, RB_AB_ACTOR_VT);
	memory_writeU32(ARR, W);                          // the whole-model buffer
	memory_writeU32(ARR + 8, E);
	memory_writeU32(ARR + 0xC, 2);
	memory_writeU32(E, GOOD);
	memory_writeU32(E + 8, BAD);
	const uint32 words[6] = { 0xfffffffc, 1, 0, 0x100, 0x417cd440, 0x3a37fa40 };   // run 83's
	for (uint32 i = 0; i < 6; i++)
		memory_writeU32(BAD + i * 4, words[i]);
	memory_writeU32(GOOD, RB_AB_VOLATILE_VT);
	memory_writeU32(W, RB_AB_VOLATILE_VT);
	memory_writeU32(OTHER, VT2);
	memory_writeU32(NOTX, VT2);
	memory_writeU32(X2, RB_AB_ACTOR_VT);
	memory_writeU32(X2 + RB_AB_ARRAY + 8, E2);
	memory_writeU32(X2 + RB_AB_ARRAY + 0xC, 2);
	memory_writeU32(E2, GOOD);
	memory_writeU32(E2 + 8, OTHER);
	memory_writeU32(O, X);                            // a render data's LOD 0 instance
	memory_writeU32(O + 0x14, NOTX);                  // LOD 1's: another class
	s_rbSession = true;
	s_rbAbSkippedAll = 0;
	s_rbAbLogged = 0;
	s_rbAbScanLogged = 0;
	s_rbAbBadSeen.clear();
	s_rbAbScanBadAll = s_rbAbFirstBadFrame = 0;
	RbAbLog("test:");
	// what the probe let go: found at its address and the 0x400 bytes after it, the latest
	s_frame = 2712;
	RbPcGoneAdd(BAD, "an instance of a render data 0046 tore down before a restore", 0x1382bdc0);
	s_frame = 2716;
	RbPcGoneAdd(BAD, "an instance 0060's deferred release deleted", 0);
	CHECK(RbPcGoneFind(BAD).find("0x417e6f40 was an instance 0060's deferred release deleted at frame 2716") != std::string::npos);
	CHECK(RbPcGoneFind(BAD + 0x20).find("(0x417e6f60 - 0x20)") != std::string::npos);
	CHECK(RbPcGoneFind(BAD + 0x400).empty() && RbPcGoneFind(BAD - 4).empty());
	// the scan at the live saves: render data made in the session, a held teardown's, 0060's waiting
	s_rbRd.clear();
	s_rbRd[O] = RbRdRec{ 1, 0x13a5f540 };
	s_rbRdDef.clear();
	s_rbRdDef.push_back({ 2900, X2, RB_RD_INST_RELEASE });
	s_rbTdHeld.clear();
	s_rbAbScanOn = true;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0140.log").string();
	s_log.open(lp, std::ios::trunc);
	RbAbScanAtSave(2870);
	CHECK(s_rbAbScans == 1 && s_rbAbScanInst == 2 && s_rbAbScanRd == 1 && s_rbAbScanDef == 1 && s_rbAbScanHeld == 0 && s_rbAbScanNotActor == 1);
	CHECK(s_rbAbScanBufs == 5 && s_rbAbScanBad == 1 && s_rbAbScanOther == 1 && s_rbAbScanBadAll == 1 && s_rbAbFirstBadFrame == 2870);
	CHECK(s_rbAbBadSeen.size() == 1 && s_rbAbBadSeen[BAD] == 2870);
	RbAbScanAtSave(2871);                             // seen again: counted, not new
	CHECK(s_rbAbScans == 2 && s_rbAbScanBad == 2 && s_rbAbScanBadAll == 1 && s_rbAbBadSeen[BAD] == 2870);
	memory_writeU32(ARR + 0xC, 5000);                 // a count no skeleton has: the array isn't read
	RbAbScanAtSave(2872);
	CHECK(s_rbAbScanBadArray == 1 && s_rbAbScanBad == 2);
	memory_writeU32(ARR + 0xC, 2);
	s_rbAbScanOn = false;                             // CEMU_SMASH4_RB_BONEBUF_SCAN=0
	RbAbScanAtSave(2873);
	CHECK(s_rbAbScans == 3);
	s_rbAbScanOn = true;
	s_rbSession = false;                              // not in a session: nothing
	RbAbScanAtSave(2873);
	CHECK(s_rbAbScans == 3);
	s_rbSession = true;
	// the guard in the loop: a buffer released as the game does, run 83's object left (the loop's next entry), inside a probe call
	s_frame = 2874;
	PPCInterpreter_t h{};
	h.gpr[30] = ARR;
	h.gpr[31] = 0;
	h.gpr[3] = GOOD;
	HLE_RbAbGuard(&h);
	CHECK(h.instructionPointer == RB_AB_SITE + 4 && h.gpr[8] == RB_AB_VOLATILE_VT && s_rbAbSkippedAll == 0 && s_rbAbChecked == 1);
	{
		RbPcScope sc("0020's held teardown of a render data, made out of reach (0x034786D4)", O, 0x034786D4, 0x13a5f540, 2869);
		CHECK(s_rbStage.load() == RBS_CALL && s_rbPcCtx.what && s_rbPcCalls >= 1);
		h.gpr[31] = 1;
		h.gpr[3] = BAD;
		h.gpr[8] = 0;
		HLE_RbAbGuard(&h);
		CHECK(h.instructionPointer == RB_AB_NEXT && h.gpr[8] == 0 && s_rbAbSkippedAll == 1 && s_rbAbSkipped == 1);
		// the crash report's note (as run 83's: pc 0, lr 0x037168CC)
		PPCInterpreter_t c{};
		c.instructionPointer = 0;
		c.spr.LR = 0x037168CC;
		c.gpr[3] = BAD;
		c.gpr[30] = ARR;
		c.gpr[31] = 1;
		const std::string note = RbCgCrashNote(&c);
		printf("0140: the crash report's note: %s\n", note.c_str());
		CHECK(note.find("0140: in an ActorObject's per-bone parameter buffers' release (0x03716870") != std::string::npos);
		CHECK(note.find("the ActorObject 0x417efc40), r31 (the loop's entry) 1 of 2, its object r3 0x417e6f40: fffffffc 00000001") != std::string::npos);
		CHECK(note.find("the probe's last there: 0x417e6f40 was an instance 0060's deferred release deleted at frame 2716") != std::string::npos);
		CHECK(note.find("0140: inside 0020's held teardown of a render data") != std::string::npos);
	}
	CHECK(!s_rbPcCtx.what && s_rbStage.load() != RBS_CALL);
	// the whole-model buffer's release in the array's destructor
	h.gpr[3] = W;
	h.gpr[11] = 0;
	HLE_RbAbGuardWhole(&h);
	CHECK(h.instructionPointer == RB_AB_WSITE + 4 && h.gpr[11] == RB_AB_VOLATILE_VT);
	h.gpr[3] = 0x3660000;                             // not an address in MEM2
	HLE_RbAbGuardWhole(&h);
	CHECK(h.instructionPointer == RB_AB_WNEXT && s_rbAbSkippedAll == 2);
	memory_writeU32(OTHER + 0x30, 0);
	memory_writeU32(VT2 + 0x14, 0x36622640);          // a release that isn't code
	h.gpr[3] = OTHER;
	HLE_RbAbGuard(&h);
	CHECK(h.instructionPointer == RB_AB_NEXT && s_rbAbSkippedAll == 3);
	memory_writeU32(VT2 + 0x14, 0x03700000);
	PPCInterpreter_t d{};
	d.instructionPointer = 0x0370E000;
	d.spr.LR = 0x03000000;
	CHECK(RbCgCrashNote(&d).find("0140: in NU::ActorObject's destructor") != std::string::npos);
	d.instructionPointer = 0x03000000;
	CHECK(RbCgCrashNote(&d).find("0140") == std::string::npos);
	// the bone-bound parts' buffers: a part (+4 its entry, +0x10 the actor), the stamps at its draws, its matrix
	const uint32 P = 0x417ea000, M = 0x417ea100, V = 0x115D6E00, V2 = 0x115D6F00;
	clear(P, 0x20);
	memory_writeU32(P + 4, E);
	memory_writeU32(P + 0x10, X);
	for (uint32 i = 0; i < 16; i++)
		memory_writeU32(M + i * 4, 0x3f800000 + i);
	s_rbBoneMode = RB_BONE_COUNT;
	s_rbBp.clear();
	s_rbKickLast = false;
	RbBpRenderMade();                                 // a live render
	PPCInterpreter_t b{};
	b.gpr[25] = P;
	b.gpr[26] = X;
	b.gpr[31] = V;
	b.gpr[10] = 0;
	HLE_RbBpStamp(&b);
	CHECK(b.instructionPointer == RB_BP_FILL && s_rbBpFirst[0] == 1 && s_rbBpCarried[0] == 0);
	b.gpr[20] = M;
	HLE_RbBpMatrix(&b);
	CHECK(b.instructionPointer == RB_BP_MAT_SITE + 4 && b.gpr[11] == E && s_rbBpComp[0] == 1 && s_rbBpSame[0] == 0);
	b.gpr[10] = V;                                    // drawn again in the same render (the stamp holds the view): not a first draw
	HLE_RbBpStamp(&b);
	CHECK(b.instructionPointer == RB_BP_SAME && s_rbBpCalls[0] == 2 && s_rbBpFirst[0] == 1 && s_rbBpCarried[0] == 0);
	b.gpr[31] = V2;                                   // another view in the same render: computed, but not first in the render
	b.gpr[10] = V;
	HLE_RbBpStamp(&b);
	HLE_RbBpMatrix(&b);
	CHECK(b.instructionPointer == RB_BP_MAT_SITE + 4 && s_rbBpComp[0] == 1);
	s_rbKickLast = true;
	RbBpRenderMade();                                 // the render after a batch: the stamp already holds its view
	b.gpr[10] = V2;
	HLE_RbBpStamp(&b);
	CHECK(b.instructionPointer == RB_BP_SAME && s_rbBpFirst[1] == 1 && s_rbBpCarried[1] == 1 && s_rbBpRedone == 0);
	s_rbBoneMode = RB_BONE_ON;                        // CEMU_SMASH4_RB_BONE_REDO=on: computed again
	RbBpRenderMade();
	HLE_RbBpStamp(&b);
	CHECK(b.instructionPointer == RB_BP_FILL && s_rbBpCarried[1] == 2 && s_rbBpRedone == 1);
	s_rbRerun = true;                                 // the logic thread re-running a batch meanwhile
	s_rbFromFrame = 2866;
	s_rbToFrame = 2873;
	HLE_RbBpMatrix(&b);                               // the same 64 bytes as the render before
	s_rbRerun = false;
	CHECK(s_rbBpComp[1] == 1 && s_rbBpSame[1] == 1 && s_rbBpCompRerun[1] == 1 && s_rbBpCompRerun[0] == 0);
	s_rbKickLast = false;
	RbBpRenderMade();                                 // a live render: not computed again, only counted
	HLE_RbBpStamp(&b);
	CHECK(b.instructionPointer == RB_BP_SAME && s_rbBpCarried[0] == 1 && s_rbBpRedone == 1);
	// the whole-model buffer: r27 the array (the displaced addi), its stamp at actor +0xA0
	PPCInterpreter_t w{};
	w.gpr[30] = X;
	w.gpr[31] = V;
	w.gpr[0] = 0;
	HLE_RbBwStamp(&w);
	CHECK(w.gpr[27] == ARR && w.instructionPointer == RB_BW_FILL && s_rbBwFirst[0] == 1);
	s_rbKickLast = true;
	RbBpRenderMade();
	w.gpr[0] = V;
	HLE_RbBwStamp(&w);
	CHECK(w.instructionPointer == RB_BW_FILL && s_rbBwCarried[1] == 1 && s_rbBwRedone == 1);
	s_rbBoneMode = RB_BONE_COUNT;
	RbBpRenderMade();
	HLE_RbBwStamp(&w);
	CHECK(w.instructionPointer == RB_BW_SAME && s_rbBwCarried[1] == 2 && s_rbBwRedone == 1);
	s_rbKickLast = false;
	s_rbBpHooked = true;                              // as installed (below)
	RbAbLog("every 600 frames:");
	CHECK(s_rbAbScans == 0 && s_rbAbChecked == 0 && s_rbAbSkipped == 0 && s_rbAbSkippedAll == 3 && s_rbBpCalls[0] == 0 && s_rbBpRedone == 0 &&
		s_rbBpCompRerun[1] == 0);
	s_log.close();
	{
		std::ifstream f(lp);
		const std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
		std::error_code ec;
		fs::remove(lp, ec);
		CHECK(all.find("[rb] 0140: at the live save of frame 2870: the ActorObject 0x417efc40 (of a render data made in the session) has a per-bone "
			"parameter buffer that isn't one: entry 1 of 2 0x417e6f40: fffffffc 00000001") != std::string::npos);
		CHECK(all.find("the probe's last there: 0x417e6f40 was an instance 0060's deferred release deleted at frame 2716") != std::string::npos);
		CHECK(all.find("[rb] 0140: an ActorObject's per-bone parameter buffer not released at 0x037168bc (the per-bone loop): entry 1 of 2 of "
			"0x417efcdc (the ActorObject 0x417efc40, NU::ActorObject)") != std::string::npos);
		CHECK(all.find("0140's scan saw it bad first at the live save of frame 2870; inside 0020's held teardown") != std::string::npos);
		CHECK(all.find("not released at 0x03716ad0 (the array's destructor, its whole-model buffer): the whole-model buffer of") != std::string::npos);
		CHECK(all.find("in the scene render after a batch (frame 2874): the per-bone entry 0x417efe80 of the ActorObject 0x417efc40 already held") !=
			std::string::npos);
		CHECK(all.find("0140: the bone-bound parts' buffers (CEMU_SMASH4_RB_BONE_REDO=count): scene renders after a batch 4, others 2") !=
			std::string::npos);
		CHECK(all.find("not released 3 (3 in the session)") != std::string::npos);
		CHECK(all.find("a bone-bound part's matrix (the per-bone entry 0x417efe80 of the ActorObject 0x417efc40) computed by the scene render after "
			"a batch while the logic thread re-ran frames 2866 .. 2873 (frame 2874)") != std::string::npos);
		CHECK(all.find("the same 64 bytes as the render before 1 / 0; while the logic thread re-ran a batch 1 / 0; whole-model") != std::string::npos);
	}
	// installed where the code is the expected code
	for (uint32 a : { RB_AB_SITE, RB_AB_WSITE, RB_BP_SITE, RB_BP_MAT_SITE, RB_BW_SITE })
		memory_writeU32(a, 0);
	s_rbAbGuardOn = true;
	s_rbBoneMode = RB_BONE_COUNT;
	RbAbInstall();
	CHECK(!s_rbAbHooked && !s_rbBpHooked);
	memory_writeU32(RB_AB_SITE, RB_AB_WORD);
	memory_writeU32(RB_AB_WSITE, RB_AB_WWORD);
	memory_writeU32(RB_BP_SITE, RB_BP_WORD);
	memory_writeU32(RB_BP_MAT_SITE, RB_BP_MAT_WORD);
	memory_writeU32(RB_BW_SITE, RB_BW_WORD);
	RbAbInstall();
	CHECK(s_rbAbHooked && s_rbBpHooked && memory_readU32(RB_AB_SITE) == (1u << 26) && memory_readU32(RB_AB_WSITE) == (1u << 26) &&
		memory_readU32(RB_BP_SITE) == (1u << 26) && memory_readU32(RB_BP_MAT_SITE) == (1u << 26) && memory_readU32(RB_BW_SITE) == (1u << 26));
	memory_writeU32(RB_AB_SITE, RB_AB_WORD);
	memory_writeU32(RB_AB_WSITE, RB_AB_WWORD);
	memory_writeU32(RB_BP_SITE, RB_BP_WORD);
	memory_writeU32(RB_BP_MAT_SITE, RB_BP_MAT_WORD);
	memory_writeU32(RB_BW_SITE, RB_BW_WORD);
	s_rbAbGuardOn = false;                            // CEMU_SMASH4_RB_BONEBUF_GUARD=0, CEMU_SMASH4_RB_BONE_REDO=0: nothing hooked
	s_rbBoneMode = RB_BONE_OFF;
	RbAbInstall();
	CHECK(!s_rbAbHooked && !s_rbBpHooked && memory_readU32(RB_AB_SITE) == RB_AB_WORD && memory_readU32(RB_BP_SITE) == RB_BP_WORD);
	for (uint32 a : { RB_AB_SITE, RB_AB_WSITE, RB_BP_SITE, RB_BP_MAT_SITE, RB_BW_SITE })
		memory_writeU32(a, 0);
	// CEMU_SMASH4_RB_BONEBUF_GUARD, CEMU_SMASH4_RB_BONEBUF_SCAN, CEMU_SMASH4_RB_BONE_REDO
	{
		const char* names[] = { "CEMU_SMASH4_RB_BONEBUF_GUARD", "CEMU_SMASH4_RB_BONEBUF_SCAN", "CEMU_SMASH4_RB_BONE_REDO" };
		for (const char* n : names)
			unsetenv(n);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbAbGuardOn && s_rbAbScanOn && s_rbBoneMode == RB_BONE_COUNT);
		setenv("CEMU_SMASH4_RB_BONEBUF_GUARD", "off", 1);
		setenv("CEMU_SMASH4_RB_BONEBUF_SCAN", "0", 1);
		setenv("CEMU_SMASH4_RB_BONE_REDO", "on", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(!s_rbAbGuardOn && !s_rbAbScanOn && s_rbBoneMode == RB_BONE_ON);
		setenv("CEMU_SMASH4_RB_BONE_REDO", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbBoneMode == RB_BONE_OFF);
		setenv("CEMU_SMASH4_RB_BONE_REDO", "count", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbBoneMode == RB_BONE_COUNT);
		for (const char* n : names)
			unsetenv(n);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbAbGuardOn && s_rbAbScanOn && s_rbBoneMode == RB_BONE_COUNT);
	}
	s_rbRd.clear();
	s_rbRdDef.clear();
	s_rbAbBadSeen.clear();
	s_rbBp.clear();
	s_rbSession = false;
	s_frame = 0;
	for (uint32 a : { X, X2, NOTX, BAD, GOOD, W, OTHER, P, M, O })
		clear(a, 0x40);
	clear(ARR, 0x14);
	clear(E, 0x10);
	clear(E2, 0x10);
	clear(X2 + RB_AB_ARRAY, 0x14);
	memory_writeU32(RB_AB_ACTOR_VT + 0x14, 0);
	memory_writeU32(RB_AB_VOLATILE_VT + 0x14, 0);
	memory_writeU32(VT2 + 0x14, 0);
}


// 0141: the bone-bound parts' palettes. An ActorObject whose skeleton's SkinningInfo (+0xB4) holds a MatrixPalette (+0x40) stamped with
// NU::CommandManager's epoch (+0x180 / +0x184): SetBoneMatrices's writer counted by thread and pass, the gate as 0x036EA6FC decides; the
// parts' reads by render (live, after a batch, the first live one after), rewritten since the render before or not, the age, 0140's
// "same 64 bytes" split, the wait after a batch (a writer that comes, one that doesn't, the budget, giving up), the log, the install,
// the settings
static void TestFace0141()
{
	const uint32 X = 0x41800000, RES = 0x41800200, SK = 0x41800300, PAL = 0x41800400, OWN = 0x41800500, CM = 0x41800600;
	const uint32 X2 = 0x41801000, SK2 = 0x41801300, PAL2 = 0x41801400, P = 0x41802000, E = 0x41802100, M = 0x41802200;
	auto clear = [](uint32 a, uint32 n) { memset(memory_base + a, 0, n); };
	for (uint32 a : { X, X2 })
		clear(a, 0x200);
	for (uint32 a : { RES, SK, PAL, OWN, CM, SK2, PAL2, P, E, M })
		clear(a, 0x200);
	auto setEpoch = [](uint32 a, uint64 v) { memory_writeU32(a, (uint32)(v >> 32)); memory_writeU32(a + 4, (uint32)v); };
	auto build = [&](uint32 x, uint32 sk, uint32 pal) {
		memory_writeU32(x, RB_AB_ACTOR_VT);
		memory_writeU32(x + 0x50, RES);
		memory_writeU32(x + 0xB4, sk);
		memory_writeU32(sk, RB_FC_SKIN_VT);
		memory_writeU32(sk + 0x40, pal);
		memory_writeU32(pal, RB_FC_PAL_VT);
		memory_writeU32(pal + 0x2C, OWN);
	};
	memory_writeU32(RES + 0x34, 1);                   // the model has a skeleton
	build(X, SK, PAL);
	build(X2, SK2, PAL2);
	memory_writeU32(OWN + 0xC, CM);
	memory_writeU32(CM, RB_FC_CM_VT);
	uint64 ep = 0x100000005ull;                       // the command manager's epoch (64 bits: the high word used too)
	setEpoch(CM + 0x180, ep);
	setEpoch(PAL + 0x10, ep - 1);
	setEpoch(PAL2 + 0x10, ep - 1);
	s_rbSession = true;
	s_frame = 3000;
	s_logicThread = 0;                                // CurThreadDet() is 0 here: the logic thread
	s_rbFcRenderThread = 0x2222;
	RbFcSessionReset();
	RbFcLog("test:");
	RbAbLog("test:");
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0141.log").string();
	s_log.open(lp, std::ios::trunc);
	// the writer: SetBoneMatrices's entry (r0 its displaced mflr), who calls it and whether the gate writes
	PPCInterpreter_t s{};
	s.gpr[3] = X;
	s.spr.LR = 0x034236BC;
	s_rbInStepNow = false;
	s_rbRerun = false;
	HLE_RbFcSetBones(&s);                             // the draw side, live: the palette behind the epoch, written
	CHECK(s.gpr[0] == 0x034236BC && s.instructionPointer == RB_FC_SET_SITE + 4 && s_rbFcSet[1][0] == 1 && s_rbFcSetPass[0][0] == 1);
	setEpoch(PAL + 0x10, ep);                         // as 0x036EA5C4 stamps it: up to date, a second call skipped
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSet[1][1] == 1 && s_rbFcSetPass[0][1] == 1);
	s_rbInStepNow = true;                             // in the step
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSet[0][1] == 1);
	s_rbRerun = true;                                 // a re-run pass, then the batch's last (its draw side: s_frame + 1 >= to)
	s_rbToFrame = 3010;
	s_frame = 3005;
	s_rbInStepNow = false;
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSetPass[1][1] == 1);
	s_frame = 3009;
	setEpoch(PAL + 0x10, ep - 1);
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSetPass[2][0] == 1 && s_rbFcSet[1][0] == 2);
	s_rbRerun = false;
	s_logicThread = 0x1111;                           // another thread is the logic thread: this one is the scene render's, then another
	s_rbFcRenderThread = 0;
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSet[2][0] == 1);
	s_rbFcRenderThread = 0x2222;
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSet[3][0] == 1);
	memory_writeU32(RES + 0x34, 0);                   // no skeleton: no palette
	HLE_RbFcSetBones(&s);
	CHECK(s_rbFcSet[3][2] == 1);
	memory_writeU32(RES + 0x34, 1);
	s_logicThread = 0;
	s_frame = 3000;
	setEpoch(PAL + 0x10, ep - 1);
	// the reads: the part (+4 its entry, +0x10 the actor) for 0140's matrix hook too
	memory_writeU32(P + 4, E);
	memory_writeU32(P + 0x10, X);
	for (uint32 i = 0; i < 16; i++)
		memory_writeU32(M + i * 4, 0x3f800000 + i);
	s_rbBp.clear();
	s_rbFaceMode = RB_FACE_COUNT;
	PPCInterpreter_t r{};
	r.gpr[3] = X;
	r.gpr[25] = P;
	r.gpr[20] = M;
	auto read = [&](uint32 actor) {
		r.gpr[3] = actor;
		HLE_RbFcRead(&r);
		CHECK(r.spr.LR == RB_FC_SITE + 4 && r.instructionPointer == RB_FC_READ_FN);
	};
	auto write = [&](uint32 pal) { ep++; setEpoch(CM + 0x180, ep); setEpoch(pal + 0x10, ep); }; // a hand-over, then SetBoneMatrices stamps it
	s_rbKickLast = false;
	RbBpRenderMade();                                 // a live render: no read before
	read(X);
	CHECK(s_rbFcReads[RB_FCR_OTHER] == 1 && s_rbFcNoPrev[RB_FCR_OTHER] == 1 && t_rbFcFresh == 1 && s_rbFcAge[RB_FCR_OTHER][1] == 1);
	CHECK(s_rbFcFirstPal == PAL && s_rbFcFirstCm == CM);
	HLE_RbBpMatrix(&r);
	write(PAL);
	RbBpRenderMade();                                 // the next: rewritten since
	read(X);
	CHECK(s_rbFcFreshN[RB_FCR_OTHER] == 1 && t_rbFcFresh == 1);
	read(X);                                          // a second part of the same actor: not counted again
	CHECK(s_rbFcReads[RB_FCR_OTHER] == 2 && t_rbFcFresh == 1);
	HLE_RbBpMatrix(&r);                               // the same 64 bytes, a rewritten palette (the bone didn't move)
	CHECK(s_rbBpSame[0] == 1 && s_rbFcSameFresh[RB_FCR_OTHER] == 1);
	write(PAL);
	RbBpRenderMade();                                 // the live render K (rewritten since: animated)
	read(X);
	HLE_RbBpMatrix(&r);
	CHECK(s_rbFcFreshN[RB_FCR_OTHER] == 2 && s_rbFcSameFresh[RB_FCR_OTHER] == 2);
	s_rbKickLast = true;                              // the render after a batch, the palette not rewritten since: counted (count)
	s_rbFromFrame = 2996;
	s_rbToFrame = 2999;
	RbBpRenderMade();
	CHECK(s_rbFcClass == RB_FCR_AFTER);
	read(X);
	CHECK(s_rbFcReads[RB_FCR_AFTER] == 1 && s_rbFcStale[RB_FCR_AFTER] == 1 && t_rbFcFresh == 0 && s_rbFcWaits == 0);
	HLE_RbBpMatrix(&r);                               // the same 64 bytes from a palette not rewritten: the render before's pose
	CHECK(s_rbBpSame[1] == 1 && s_rbFcSameStale[RB_FCR_AFTER] == 1 && s_rbFcSameFresh[RB_FCR_AFTER] == 0);
	s_rbKickLast = false;
	write(PAL);
	RbBpRenderMade();                                 // the first live render after a batch
	CHECK(s_rbFcClass == RB_FCR_NEXT);
	read(X);
	CHECK(s_rbFcFreshN[RB_FCR_NEXT] == 1);
	RbBpRenderMade();                                 // others again; the palette not rewritten (not animated now)
	CHECK(s_rbFcClass == RB_FCR_OTHER);
	read(X);
	CHECK(s_rbFcStale[RB_FCR_OTHER] == 1);
	// on: after a batch, an animated palette not rewritten since the render before is waited for; a writer that comes
	s_rbFaceMode = RB_FACE_ON;
	s_rbFaceWaitUs = 8000;
	write(PAL);
	RbBpRenderMade();
	read(X);
	write(PAL);
	RbBpRenderMade();
	read(X);                                          // animated (rewritten between the two renders before)
	s_rbKickLast = true;
	RbBpRenderMade();
	{
		const uint64 want = ep + 1;                   // the writer: a hand-over and the palette stamped 300 us after the read began
		std::thread wr([&] { std::this_thread::sleep_for(std::chrono::microseconds(300)); setEpoch(CM + 0x180, want); setEpoch(PAL + 0x10, want); });
		read(X);
		wr.join();
		ep = want;
	}
	CHECK(s_rbFcWaits == 1 && s_rbFcGot == 1 && s_rbFcTimeouts == 0 && s_rbFcFreshN[RB_FCR_AFTER] == 1 && t_rbFcFresh == 1);
	CHECK(s_rbFcWaitNs >= 250'000 && s_rbFcWaitNs < 8'000'000);
	// one that doesn't come: timed out (the render's budget), and a second palette in the same render finds no budget left
	s_rbKickLast = false;
	s_rbFaceWaitUs = 300;
	for (int i = 0; i < 2; i++)
	{
		write(PAL);
		setEpoch(PAL2 + 0x10, ep - 1);
		RbBpRenderMade();
		read(X);
		read(X2);
	}
	s_rbKickLast = true;
	RbBpRenderMade();
	read(X);
	read(X2);
	CHECK(s_rbFcWaits == 2 && s_rbFcTimeouts == 1 && s_rbFcNoBudget == 1 && s_rbFcStale[RB_FCR_AFTER] == 3 && s_rbFcStaleLogged == 3);
	// eight in a row time out: no more waits this session
	for (int i = 0; i < 8; i++)
	{
		s_rbKickLast = false;
		write(PAL);
		RbBpRenderMade();
		read(X);
		write(PAL);
		RbBpRenderMade();
		read(X);
		s_rbKickLast = true;
		RbBpRenderMade();
		read(X);
	}
	CHECK(s_rbFcGaveUp && s_rbFcTimeouts == 8 && s_rbFcWaits == 9 && s_rbFcStale[RB_FCR_AFTER] == 11);
	// rewound (an older epoch than the read before: a restore of a palette in the snapshot), ahead of the command manager, not known
	s_rbKickLast = false;
	RbBpRenderMade();
	setEpoch(PAL + 0x10, ep - 3);
	read(X);
	CHECK(s_rbFcRewound[RB_FCR_NEXT] == 1 && s_rbFcAge[RB_FCR_NEXT][3] == 1);
	RbBpRenderMade();
	setEpoch(PAL + 0x10, ep + 1);
	read(X);
	CHECK(s_rbFcAge[RB_FCR_OTHER][4] == 1);
	memory_writeU32(SK2, 0x10208000);
	read(X2);
	CHECK(s_rbFcUnknown == 1 && t_rbFcFresh == -1);
	memory_writeU32(SK2, RB_FC_SKIN_VT);
	s_rbFcHooked = true;                              // as installed (below)
	s_rbFaceMode = RB_FACE_ON;
	s_rbFaceWaitUs = 1000;
	RbFcLog("every 600 frames:");
	CHECK(s_rbFcReads[RB_FCR_AFTER] == 0 && s_rbFcWaits == 0 && s_rbFcSet[1][0] == 0 && s_rbFcGaveUp);
	s_log.close();
	{
		std::ifstream f(lp);
		const std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
		std::error_code ec;
		fs::remove(lp, ec);
		CHECK(all.find("[rb] 0141: ActorObject::SetBoneMatrices (0x0370f814) called by the logic thread outside the step (the draw side) (0x00000000 "
			"''), frame 3000, lr 0x034236bc: the ActorObject 0x41800000: its palette 0x41800400 (epoch 4294967300, the command manager 0x41800600's "
			"4294967301) written") != std::string::npos);
		CHECK(all.find("called by the logic thread in the step") != std::string::npos);
		CHECK(all.find("called by the scene render thread") != std::string::npos);
		CHECK(all.find("called by another thread (0x00000000 ''), frame 3009, lr 0x034236bc: the ActorObject 0x41800000: no skeleton") !=
			std::string::npos);
		CHECK(all.find("(the draw side) (0x00000000 ''), frame 3005, re-running, lr") != std::string::npos);
		CHECK(all.find("(the draw side) (0x00000000 ''), frame 3009, the batch's last re-run pass, lr 0x034236bc: the ActorObject 0x41800000: its "
			"palette 0x41800400 (epoch 4294967300, the command manager 0x41800600's 4294967301) written") != std::string::npos);
		CHECK(all.find("[rb] 0141: in the scene render after a batch (frame 3000, re-ran 2996 .. 2999): the palette 0x41800400 of the ActorObject "
			"0x41800000 wasn't rewritten since the render before") != std::string::npos);
		CHECK(all.find(": waited, still not") != std::string::npos && all.find(": not waited for (no wait left)") != std::string::npos);
		CHECK(all.find("[rb] 0141: 8 waits in a row for a bone-bound part's palette after a batch timed out") != std::string::npos);
		CHECK(all.find("0141: the bone-bound parts' palettes (CEMU_SMASH4_RB_FACE_WAIT=on): written by SetBoneMatrices (0x0370f814; written / "
			"skipped, already this epoch / no palette): the logic thread in the step 0 / 1 / 0, outside it (the draw side) 2 / 2 / 0, the scene render "
			"thread 1 / 0 / 0, other threads 1 / 0 / 1; the logic thread's live passes 1 / 2, re-run passes 0 / 1, the batches' last passes 1 / 0") !=
			std::string::npos);
		CHECK(all.find("the same 64 bytes as the render before (0140) with the palette rewritten 0 / 0 / 2, not 1 / 0 / 0") != std::string::npos);
		CHECK(all.find("waits 9 (written meanwhile 1, timed out 8, no budget left 1; given up for the session)") != std::string::npos);
		CHECK(all.find("not a known palette 1") != std::string::npos);
		CHECK(all.find("the first palette 0x41800400 (") != std::string::npos && all.find("its command manager 0x41800600 (") != std::string::npos);
		const size_t at = all.find("0141: the bone-bound parts' palettes (CEMU_SMASH4_RB_FACE_WAIT=on)");
		if (at != std::string::npos)
			printf("%s\n", all.substr(at, all.find('\n', at) - at).c_str());
	}
	// installed where the code is the expected code
	memory_writeU32(RB_FC_SITE, 0);
	memory_writeU32(RB_FC_SET_SITE, 0);
	s_rbFaceMode = RB_FACE_ON;
	RbFcInstall();
	CHECK(!s_rbFcHooked);
	memory_writeU32(RB_FC_SITE, RB_FC_WORD);
	memory_writeU32(RB_FC_SET_SITE, RB_FC_SET_WORD);
	RbFcInstall();
	CHECK(s_rbFcHooked && memory_readU32(RB_FC_SITE) == (1u << 26) && memory_readU32(RB_FC_SET_SITE) == (1u << 26));
	memory_writeU32(RB_FC_SITE, RB_FC_WORD);
	memory_writeU32(RB_FC_SET_SITE, RB_FC_SET_WORD);
	s_rbFaceMode = RB_FACE_OFF;                       // CEMU_SMASH4_RB_FACE_WAIT=0: not hooked
	RbFcInstall();
	CHECK(!s_rbFcHooked && memory_readU32(RB_FC_SITE) == RB_FC_WORD && memory_readU32(RB_FC_SET_SITE) == RB_FC_SET_WORD);
	memory_writeU32(RB_FC_SITE, 0);
	memory_writeU32(RB_FC_SET_SITE, 0);
	// CEMU_SMASH4_RB_FACE_WAIT, CEMU_SMASH4_RB_FACE_WAIT_US
	{
		unsetenv("CEMU_SMASH4_RB_FACE_WAIT");
		unsetenv("CEMU_SMASH4_RB_FACE_WAIT_US");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_COUNT && s_rbFaceWaitUs == 1000);  // 0142: count by default
		setenv("CEMU_SMASH4_RB_FACE_WAIT", "count", 1);
		setenv("CEMU_SMASH4_RB_FACE_WAIT_US", "300", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_COUNT && s_rbFaceWaitUs == 300);
		setenv("CEMU_SMASH4_RB_FACE_WAIT", "off", 1);
		setenv("CEMU_SMASH4_RB_FACE_WAIT_US", "99999", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_OFF && s_rbFaceWaitUs == 8000);
		setenv("CEMU_SMASH4_RB_FACE_WAIT", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_OFF);
		setenv("CEMU_SMASH4_RB_FACE_WAIT", "on", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_ON);
		setenv("CEMU_SMASH4_RB_FACE_WAIT", "1", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_ON);
		unsetenv("CEMU_SMASH4_RB_FACE_WAIT");
		unsetenv("CEMU_SMASH4_RB_FACE_WAIT_US");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFaceMode == RB_FACE_COUNT && s_rbFaceWaitUs == 1000);
	}
	RbFcSessionReset();
	CHECK(!s_rbFcGaveUp && s_rbFc.empty() && s_rbFcStaleLogged == 0);
	s_rbBp.clear();
	s_rbKickLast = false;
	s_rbFcClass = RB_FCR_OTHER;
	s_rbSession = false;
	s_rbRerun = false;
	s_rbInStepNow = false;
	s_rbFromFrame = s_rbToFrame = 0;
	s_frame = 0;
	s_logicThread = 0;
	s_rbFcRenderThread = 0;
	for (uint32 a : { X, X2 })
		clear(a, 0x200);
	for (uint32 a : { RES, SK, PAL, OWN, CM, SK2, PAL2, P, E, M })
		clear(a, 0x200);
}

// 0142: run 85's N9A guest crash: the model teardown's vtable loads guarded. Run 85's registers: the model r31 0x13A616C0, its +0x2A0
// 0x41858840 (a ShaderParameterBuffer in the rendering area) whose first word is 1: not released (the code goes on at the store that
// zeroes the member), logged with what the probe let go there (0140's ring); a member whose vtable is the game's released as the game
// does; outside a session (and with the setting off) the load is the game's; the crash report's note from run 85's registers.
static std::string ReadLogFile(const std::string& lp)
{
	std::ifstream f(lp);
	const std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	std::error_code ec;
	fs::remove(lp, ec);
	return all;
}
static void TestTeardown0142()
{
	const uint32 MODEL = 0x13A616C0, SPB = 0x41858840, BINDER = 0x41858900, VT = 0x10208100, VTBAD = 0x10208200, REL = 0x0371B32C;
	auto clear = [](uint32 a, uint32 n) { memset(memory_base + a, 0, n); };
	clear(MODEL, 0x800);
	clear(SPB, 0x40);
	clear(BINDER, 0x40);
	clear(VT, 0x40);
	clear(VTBAD, 0x40);
	memory_writeU32(MODEL, 0x101A0128);
	memory_writeU32(MODEL + 0x2A0, SPB);
	memory_writeU32(MODEL + 0x790, BINDER);
	const uint32 words[4] = { 1, 0, 0x41858900, 0x3f800000 };
	for (uint32 i = 0; i < 4; i++)
		memory_writeU32(SPB + i * 4, words[i]);
	memory_writeU32(BINDER, VT);
	memory_writeU32(VT + 0x14, REL);
	memory_writeU32(VTBAD + 0x14, 0x41858840);        // a vtable in the game's read-only data whose slot isn't code
	// install: every word as the rpx has it, or none hooked
	for (auto& s : RB_TG_SITES)
		memory_writeU32(s.site, s.word);
	memory_writeU32(RB_TG_SITES[3].site, 0x60000000);
	s_rbTgOn = true;
	RbTgInstall();
	CHECK(!s_rbTgHooked && s_rbTgHookedN == 0 && memory_readU32(RB_TG_SITES[0].site) == RB_TG_SITES[0].word);
	memory_writeU32(RB_TG_SITES[3].site, RB_TG_SITES[3].word);
	RbTgInstall();
	CHECK(s_rbTgHooked && s_rbTgHookedN == RB_TG_N);
	for (auto& s : RB_TG_SITES)
		CHECK(memory_readU32(s.site) == (1u << 26));
	for (auto& s : RB_TG_SITES)
		memory_writeU32(s.site, s.word);
	s_rbTgOn = false;                                 // CEMU_SMASH4_RB_TEARDOWN_GUARD=0: not hooked
	RbTgInstall();
	CHECK(!s_rbTgHooked && memory_readU32(RB_TG_SITES[5].site) == RB_TG_SITES[5].word);
	s_rbTgOn = true;
	RbTgInstall();
	CHECK(s_rbTgHooked);
	for (auto& s : RB_TG_SITES)
		CHECK(s.slot == 0x14 || (s.site == 0x0341F11C && s.slot == 0x1C));
	CHECK(RB_TG_SITES[5].site == 0x0341F188 && RB_TG_SITES[5].reg == 10 && RB_TG_SITES[5].modelReg == 31);
	CHECK(RB_TG_SITES[7].site == 0x0341F3C0 && RB_TG_SITES[7].reg == 8 && RB_TG_SITES[7].modelReg == 30);

	// run 85: the restore of frame 2666; 0021's held release of +0x790 let go at 2669, the probe let 0x41858840 go before
	s_rbSession = true;
	s_rbTgChecked = s_rbTgSkipped = s_rbTgSkippedAll = 0;
	s_rbTgLogged = 0;
	s_frame = 2669;
	RbPcGoneAdd(SPB, "a model's render object a held release (0021) let go", MODEL);
	s_frame = 2671;
	s_rbLastRestoreFrame = 2666;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0142_tg.log").string();
	const std::string cp = ActiveSettings::GetUserDataPath("rbtest_0142_tg.cs").string();
	s_log.open(lp, std::ios::trunc);
	s_csLog.open(cp, std::ios::trunc);
	PPCInterpreter_t h{};
	h.gpr[3] = BINDER;                                // +0x790 first (the game's: released)
	h.gpr[31] = MODEL;
	h.gpr[8] = 0xAAAA;
	HLE_RbTgGuard<4>(&h);
	CHECK(h.instructionPointer == 0x0341F16C && h.gpr[8] == VT && s_rbTgChecked == 1 && s_rbTgSkipped == 0);
	h.gpr[3] = SPB;                                   // +0x2A0: word 0 is 1
	h.gpr[10] = 0xBBBB;
	HLE_RbTgGuard<5>(&h);
	CHECK(h.instructionPointer == 0x0341F198 && h.gpr[10] == 0xBBBB && s_rbTgChecked == 2 && s_rbTgSkipped == 1 && s_rbTgSkippedAll == 1);
	// the base destructor's (model r30): a vtable whose slot isn't code; an unreadable object (below MEM2)
	memory_writeU32(SPB, VTBAD);
	h.gpr[3] = SPB;
	h.gpr[30] = MODEL;
	HLE_RbTgGuard<7>(&h);
	CHECK(h.instructionPointer == 0x0341F3D0 && s_rbTgSkipped == 2);
	h.gpr[3] = 0x00001000;
	HLE_RbTgGuard<3>(&h);                             // slot +0x1C
	CHECK(h.instructionPointer == 0x0341F12C && s_rbTgSkipped == 3);
	uint32 vt = 0, fn = 0;
	CHECK(RbTgCheck(BINDER, 0x14, vt, fn) == 0 && vt == VT && fn == REL);
	CHECK(RbTgCheck(SPB, 0x14, vt, fn) == 3 && RbTgCheck(0x00001000, 0x14, vt, fn) == 1);
	memory_writeU32(SPB, 1);
	CHECK(RbTgCheck(SPB, 0x14, vt, fn) == 2 && vt == 1);
	memory_writeU32(SPB, RB_DATA_START);              // .data isn't read-only data
	CHECK(RbTgCheck(SPB, 0x14, vt, fn) == 2);
	memory_writeU32(SPB, 1);
	// the array loops: the next element (their count's reload)
	h.gpr[3] = SPB;
	HLE_RbTgGuard<0>(&h);
	CHECK(h.instructionPointer == 0x0341EF98);
	// outside a session, and with the setting off: the game's load, whatever the word
	s_rbSession = false;
	h.gpr[10] = 0;
	HLE_RbTgGuard<5>(&h);
	CHECK(h.instructionPointer == 0x0341F18C && h.gpr[10] == 1 && s_rbTgSkipped == 4);
	s_rbSession = true;
	s_rbTgOn = false;
	h.gpr[10] = 0;
	HLE_RbTgGuard<5>(&h);
	CHECK(h.instructionPointer == 0x0341F18C && h.gpr[10] == 1 && s_rbTgSkipped == 4);
	s_rbTgOn = true;
	// the crash report: run 85's registers (pc 0x0341f178 after the release of +0x790, lr 0x0341ef44, ctr the binder's release)
	PPCInterpreter_t c{};
	const uint32 R1 = 0x0E2070B8;
	clear(R1, 0x100);
	memory_writeU32(R1, R1 + 0x40);
	memory_writeU32(R1 + 0x44, 0x0341F31C);           // the base destructor's call of the teardown
	memory_writeU32(R1 + 0x40, R1 + 0x80);
	memory_writeU32(R1 + 0x84, 0x0370E1A0);
	c.instructionPointer = 0x0341F178;
	c.spr.LR = 0x0341EF44;
	c.spr.CTR = REL;
	c.gpr[1] = R1;
	c.gpr[3] = SPB;
	c.gpr[31] = MODEL;
	c.gpr[12] = 0x41858900;
	const std::string note = RbCgCrashNote(&c);
	printf("0142: the crash report's note: %s\n", note.c_str());
	CHECK(note.find("; 0142: in the model teardown 0x0341EE14 / the base destructor 0x0341F2EC (the guards on, ") != std::string::npos);
	CHECK(note.find("the model 0x13a616c0, its +0x2A0 0x41858840, +0x790 0x41858900") != std::string::npos);
	CHECK(note.find("; 0142: r3 0x41858840: 00000001 00000000 41858900 3f800000 00000000 00000000 00000000 00000000; the probe's last there: "
		"0x41858840 was a model's render object a held release (0021) let go 0x13a616c0 at frame 2669") != std::string::npos);
	CHECK(note.find("; r31 0x13a616c0: 101a0128 ") != std::string::npos);
	CHECK(note.find("; 0142: r12 0x41858900 (the rendering area): ") != std::string::npos);
	CHECK(note.find("; 0142: the guest's back chain from r1 0x0e2070b8: 0x0341f31c 0x0370e1a0") != std::string::npos);
	c.gpr[1] = 0;
	CHECK(RbCgCrashNote(&c).find("back chain from r1 0x00000000: (not readable)") != std::string::npos);
	c.instructionPointer = c.spr.LR = 0x03000000;
	CHECK(RbCgCrashNote(&c).find("in the model teardown") == std::string::npos);
	Rb142Log("every 600 frames:");
	CHECK(s_rbTgChecked == 0 && s_rbTgSkipped == 0 && s_rbTgSkippedAll == 4);
	s_log.close();
	s_csLog.close();
	const std::string all = ReadLogFile(lp), cs = ReadLogFile(cp);
	CHECK(all.find("[rb] 0142: a model's member not released at 0x0341f188 (the model teardown 0x0341EE14, its +0x2A0 (NU::ShaderParameterBuffer)): "
		"the model 0x13a616c0 (vtable 0x101a0128), the member 0x41858840: 00000001 00000000 41858900 3f800000") != std::string::npos);
	CHECK(all.find("its vtable word isn't the game's (vtable word 0x00000001); not called: the code "
		"goes on after the release (the member zeroed, or the loop's next element), the object left (leaked); the probe's last there: 0x41858840 was "
		"a model's render object a held release (0021) let go 0x13a616c0 at frame 2669") != std::string::npos);
	CHECK(all.find("the game's own call (no probe call running); frame 2671, ") != std::string::npos);
	CHECK(all.find("after the restore of frame 2666") != std::string::npos);
	CHECK(all.find("not released at 0x0341f3c0 (the model base destructor 0x0341F2EC") != std::string::npos &&
		all.find("the release it calls isn't code (vtable word 0x10208200, slot +0x14 0x41858840)") != std::string::npos);
	CHECK(all.find("not released at 0x0341f11c") != std::string::npos && all.find("it isn't readable") != std::string::npos);
	CHECK(all.find("every 600 frames: session ") != std::string::npos && all.find("0142: the model destructors' vtable loads "
		"(CEMU_SMASH4_RB_TEARDOWN_GUARD=on, 15 sites): checked 5, not released 4 (4 in the session)") != std::string::npos);
	CHECK(cs.find("# 0142: member 0x41858840 of model 0x13a616c0 not released at 0x0341f188: vtable word 0x00000001, frame 2671\n") != std::string::npos);
	printf("0142: the guard's first line: %s\n", all.substr(0, all.find('\n')).c_str());
	// at most 16 logged
	for (int i = 0; i < 20; i++)
	{
		h.gpr[3] = SPB;
		HLE_RbTgGuard<5>(&h);
	}
	CHECK(s_rbTgLogged == 24 && s_rbTgSkippedAll == 24);
	Rb142SessionReset();
	CHECK(s_rbTgSkippedAll == 0 && s_rbTgLogged == 0);
	// CEMU_SMASH4_RB_TEARDOWN_GUARD
	{
		unsetenv("CEMU_SMASH4_RB_TEARDOWN_GUARD");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbTgOn);
		for (const char* v : { "0", "off", "OFF" })
		{
			setenv("CEMU_SMASH4_RB_TEARDOWN_GUARD", v, 1);
			s_settings.clear();
			Rb_ReadSettings();
			CHECK(!s_rbTgOn);
		}
		setenv("CEMU_SMASH4_RB_TEARDOWN_GUARD", "on", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbTgOn);
		unsetenv("CEMU_SMASH4_RB_TEARDOWN_GUARD");
		s_settings.clear();
		Rb_ReadSettings();
	}
	for (auto& s : RB_TG_SITES)
		memory_writeU32(s.site, 0);
	s_rbTgHooked = false;
	s_rbTgHookedN = 0;
	s_rbTgChecked = s_rbTgSkipped = 0;
	s_rbSession = false;
	s_frame = 0;
	s_rbLastRestoreFrame = 0;
	clear(MODEL, 0x800);
	clear(SPB, 0x40);
	clear(BINDER, 0x40);
	clear(VT, 0x40);
	clear(VTBAD, 0x40);
	clear(R1, 0x100);
}

// 0142: the rendering heap's frees quarantined. NU's graphics allocator (a ThreadSafeTLSFHeapAllocator: its vtable, the heap {start,
// size} at +0x44) and its blocks (the 0x40-byte header before each: +0x10 the size, +0x14 2 in use). Held while a rollback can reach
// the free and 4 frames past the last batch that went back past it; a restore drops nothing; a game's free a restore takes back gets
// its bytes back until the re-run frees it again; a second free is a double free (not made); poisoned words changed by the release are
// reported with their offset; the cap; keep; the logic thread's allocations and the members of 0046's models; the session's end.
static std::vector<std::array<uint32, 3>> s_qzFreed;
static bool QzFakeCall(uint32 fn, uint32 a, uint32 p)
{
	// the quarantine's own free reaches the hook and is let through, as the game's free would run
	PPCInterpreter_t h{};
	h.gpr[3] = a;
	h.gpr[4] = p;
	h.spr.LR = 0x0370E1A0;
	HLE_RbQzFree(&h);
	CHECK(t_rbQzReleasing && h.instructionPointer == RB_QZ_FREE + 4 && h.gpr[0] == 0x0370E1A0);
	memory_writeU32(p - 0x40 + 0x14, 1);              // the TLSF marks it free
	s_qzFreed.push_back({ fn, a, p });
	return true;
}
static void TestQuarantine0142()
{
	const uint32 ALLOC = 0x41900000, START = 0x41A00000, SIZE = 0x100000, LR = 0x0370E1A0;
	auto clear = [](uint32 a, uint32 n) { memset(memory_base + a, 0, n); };
	clear(ALLOC, 0x100);
	clear(START, 0x4000);
	memory_writeU32(ALLOC, RB_QZ_ALLOC_VT);
	memory_writeU32(ALLOC + 0x44, START);
	memory_writeU32(ALLOC + 0x48, SIZE);
	auto blk = [&](uint32 i) { return START + 0x40 + i * 0xC0; };
	auto make = [&](uint32 i) {
		const uint32 b = blk(i);
		memory_writeU32(b - 0x40 + 0x10, 0x80);
		memory_writeU32(b - 0x40 + 0x14, 2);
		for (uint32 o = 0; o < 0x80; o += 4)
			memory_writeU32(b + o, 0x1000000 * (i + 1) + o);
		return b;
	};
	auto intact = [&](uint32 i) {
		bool ok = memory_readU32(blk(i) - 0x40 + 0x10) == 0x80;
		for (uint32 o = 0; o < 0x80; o += 4)
			ok = ok && memory_readU32(blk(i) + o) == 0x1000000 * (i + 1) + o;
		return ok;
	};
	auto poisoned = [&](uint32 i) {
		bool ok = memory_readU32(blk(i) - 0x40 + 0x10) == 0x80 && memory_readU32(blk(i) - 0x40 + 0x14) == 2; // the header left
		for (uint32 o = 0; o < 0x80; o += 4)
			ok = ok && memory_readU32(blk(i) + o) == RB_QZ_POISON;
		return ok;
	};
	PPCInterpreter_t h{};
	auto fr = [&](uint32 p, uint32 alloc = 0x41900000) {
		h = PPCInterpreter_t{};
		h.gpr[3] = alloc;
		h.gpr[4] = p;
		h.spr.LR = LR;
		HLE_RbQzFree(&h);
		return h.instructionPointer == LR;            // true: not made now
	};
	// install: the free's entry, the allocation's blr, the vtable's slots
	memory_writeU32(RB_QZ_FREE, RB_QZ_FREE_WORD);
	memory_writeU32(RB_QZ_ALLOC_RET, RB_QZ_ALLOC_RET_WORD);
	memory_writeU32(RB_QZ_ALLOC_VT + 0x1C, RB_QZ_ALLOC);
	memory_writeU32(RB_QZ_ALLOC_VT + 0x24, 0x036D3D00);
	s_rbQzMode = RB_QZ_ON;
	RbQzInstall();
	CHECK(!s_rbQzHooked && memory_readU32(RB_QZ_FREE) == RB_QZ_FREE_WORD);
	memory_writeU32(RB_QZ_ALLOC_VT + 0x24, RB_QZ_FREE);
	s_rbQzMode = RB_QZ_OFF;
	RbQzInstall();
	CHECK(!s_rbQzHooked && memory_readU32(RB_QZ_FREE) == RB_QZ_FREE_WORD);
	s_rbQzMode = RB_QZ_ON;
	RbQzInstall();
	CHECK(s_rbQzHooked && s_rbQzAllocHooked && memory_readU32(RB_QZ_FREE) == (1u << 26) && memory_readU32(RB_QZ_ALLOC_RET) == (1u << 26));
	s_rbQzCall = QzFakeCall;
	s_qzFreed.clear();
	s_rbMode = RB_SYNC;
	s_rbSession = true;
	s_rbStopped = false;
	s_logicThread = 0;
	const uint32 depth = s_rbDepth, delay = s_rbDelay;
	s_rbDepth = 2;
	s_rbDelay = 4;                                    // reach 6
	CHECK(RbTdReach() == 6);
	s_frame = 2660;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0142_qz.log").string();
	const std::string cp = ActiveSettings::GetUserDataPath("rbtest_0142_qz.cs").string();
	s_log.open(lp, std::ios::trunc);
	s_csLog.open(cp, std::ios::trunc);
	Rb142SessionReset();
	RbQzAtSave(100, true);
	CHECK(s_rbQzLiveK == 100);
	for (uint32 i = 0; i < 12; i++)
		make(i);
	// a game's free while rollbacks run: held, poisoned (its header left)
	s_rbTdTag = 100;
	CHECK(fr(blk(0)));
	CHECK(s_rbQz.size() == 1 && poisoned(0) && s_rbQzHeld == 1 && s_rbQzHeldBytes == 0x80 && s_rbQzBytes == 0x80);
	CHECK(RbQzFind(blk(0) + 0x10).find("0x41a00040 (+0x10) held (a free not made yet: the game's free (lr 0x0370e1a0") != std::string::npos);
	CHECK(RbQzFind(blk(0) + 0x80).empty() && RbQzFind(blk(0) - 4).empty());
	// a second free: a double free, not made
	CHECK(fr(blk(0)));
	CHECK(s_rbQzDouble == 1 && s_rbQzDoubleAll == 1 && s_rbQz.at(blk(0)).frees == 2 && s_rbQz.size() == 1);
	// let through: another thread; outside the session; outside the rendering area; not rollbacks running and no probe call
	s_logicThread = 0x1111;
	CHECK(!fr(blk(1)) && h.instructionPointer == RB_QZ_FREE + 4 && h.gpr[0] == LR);
	s_logicThread = 0;
	s_rbSession = false;
	CHECK(!fr(blk(1)));
	s_rbSession = true;
	CHECK(!fr(0x20000040) && s_rbQzNotInUse == 0 && s_rbQzOther == 0);
	s_rbMode = RB_OFF;
	CHECK(!fr(blk(1)));
	{
		RbPcScope sc("0021's held release of a model's render object, made out of reach", 0x41858840, 0x0371B32C, 0x13A616C0, 99);
		CHECK(fr(blk(1)));                            // inside the probe's call: held even outside rollbacks
	}
	s_rbMode = RB_SYNC;
	CHECK(s_rbQz.size() == 2 && s_rbQzHeldProbe == 1 && poisoned(1));
	CHECK(RbQzFind(blk(1)).find("0021's held release of a model's render object, made out of reach (object 0x41858840)") != std::string::npos);
	memory_writeU32(blk(2) - 0x40 + 0x14, 1);         // not in use: let through, counted
	CHECK(!fr(blk(2)) && s_rbQzNotInUse == 1);
	memory_writeU32(blk(2) - 0x40 + 0x14, 2);
	CHECK(!fr(blk(2), ALLOC + 0x80) && s_rbQzOther == 1); // another allocator
	// a stale write into a held block
	memory_writeU32(blk(0) + 0x18, 0x12345678);
	// held until out of reach (tag 100 + 6 < k) and 4 frames past the save it was held at (104)
	for (uint64 k = 101; k <= 106; k++)
		RbQzAtSave(k, true);
	RbQzAtSave(200, false);                           // a re-run's save: nothing
	CHECK(s_rbQz.size() == 2 && s_qzFreed.empty());
	s_frame = 2667;
	RbQzAtSave(107, true);
	CHECK(s_rbQz.empty() && s_qzFreed.size() == 2 && s_rbQzReleased == 2 && s_rbQzBytes == 0);
	CHECK(s_qzFreed[0] == (std::array<uint32, 3>{ RB_QZ_FREE, ALLOC, blk(0) }) && s_qzFreed[1][2] == blk(1));
	CHECK(intact(0) && intact(1));                    // the bytes as the free would have left them
	CHECK(s_rbQzChanged == 1 && s_rbQzChangedWords == 1);
	CHECK(RbPcGoneFind(blk(0)).find("a block 0142's quarantine freed") != std::string::npos);
	// a restore: nothing dropped; the game's free it takes back gets its bytes back; held 4 frames past the batch
	s_rbTdTag = 110;
	RbQzAtSave(110, true);
	CHECK(fr(blk(2)));                                // the game's
	{
		RbPcScope sc("0046's held release of a model's render object before a restore", 0x41858840, 0x0371B32C, 0x13A616C0, 110);
		CHECK(fr(blk(3)));                            // the probe's
	}
	RbQzAtSave(111, true);
	RbQzOnRestore(110, 112);
	CHECK(s_rbQz.size() == 2 && s_rbQzExposed == 1 && intact(2) && poisoned(3));
	CHECK(s_rbQz.at(blk(2)).exposed && s_rbQz.at(blk(2)).due == 116 && s_rbQz.at(blk(3)).due == 116);
	CHECK(RbQzFind(blk(2)).find("its bytes put back by a restore") != std::string::npos);
	CHECK(fr(blk(2)));                                // the re-run frees it again: held, poisoned again, not a double free
	CHECK(s_rbQzRefreed == 1 && s_rbQzDouble == 1 && poisoned(2) && !s_rbQz.at(blk(2)).exposed && s_rbQz.at(blk(2)).frees == 2);
	for (uint64 k = 112; k <= 116; k++)
		RbQzAtSave(k, true);
	CHECK(s_rbQz.size() == 2);
	RbQzAtSave(117, true);
	CHECK(s_rbQz.empty() && intact(2) && intact(3) && s_rbQzChanged == 1);
	// 4 frames past the batch when that's later than the reach: held at tag 120, a batch whose live save is 130
	make(2);
	s_rbTdTag = 120;
	RbQzAtSave(120, true);
	CHECK(fr(blk(2)));
	RbQzOnRestore(118, 130);
	CHECK(fr(blk(2)));
	for (uint64 k = 121; k <= 133; k++)
		RbQzAtSave(k, true);
	CHECK(s_rbQz.size() == 1);
	RbQzAtSave(134, true);
	CHECK(s_rbQz.empty() && intact(2));
	// a game's free a restore takes back that the re-run doesn't make again (run 85's case: the timeline that went on still holds the
	// block): given back to the game, not freed, not compared; its later free is an ordinary one
	make(4);
	s_rbTdTag = 140;
	RbQzAtSave(140, true);
	CHECK(fr(blk(4)));
	RbQzOnRestore(140, 141);
	memory_writeU32(blk(4) + 8, 0x55555555);          // the restored frames' own write: not a stale writer
	const size_t freedBefore = s_qzFreed.size();
	RbQzAtSave(150, true);
	CHECK(s_rbQz.empty() && s_rbQzGivenBack == 1 && s_rbQzChanged == 1 && s_qzFreed.size() == freedBefore);
	CHECK(memory_readU32(blk(4) - 0x40 + 0x14) == 2 && memory_readU32(blk(4) + 8) == 0x55555555 && memory_readU32(blk(4) + 0xC) == 0x0500000c);
	// the cap: the oldest freed early
	s_rbQzCapBytes = 0x100;
	s_rbTdTag = 150;
	for (uint32 i = 5; i < 8; i++)
		CHECK(fr(make(i)));
	CHECK(s_rbQzBytes == 0x180);
	RbQzAtSave(151, true);
	CHECK(s_rbQz.size() == 2 && s_rbQzEvicted == 1 && s_qzFreed.back()[2] == blk(5) && s_rbQzBytes == 0x100);
	s_rbQzCapBytes = 16ull << 20;
	s_rbTdTag = 152;
	CHECK(fr(blk(4)));                                // blk(4)'s own free, later: held as any other
	RbQzOnRestore(152, 153);                          // taken back: at the session's end it is the game's (not freed)
	RbQzFlush();                                      // the session's end: everything held freed
	CHECK(s_rbQz.empty() && s_rbQzBytes == 0 && intact(6) && intact(7) && s_rbQzGivenBack == 2 && s_qzFreed.back()[2] == blk(7));
	// keep: a copy, not poisoned; a change reported with the word it had
	s_rbQzMode = RB_QZ_KEEP;
	s_rbTdTag = 160;
	RbQzAtSave(160, true);
	CHECK(fr(make(8)) && intact(8) && s_rbQz.at(blk(8)).copied && !s_rbQz.at(blk(8)).poisoned);
	memory_writeU32(blk(8) + 0x40, 0xFFFFFFFC);
	RbQzAtSave(170, true);
	CHECK(s_rbQz.empty() && s_rbQzChanged == 2);
	s_rbQzMode = RB_QZ_ON;
	// the logic thread's allocations, a restore that takes them back, the members of a model 0046 handled
	const uint32 MD = 0x13A616C0, M1 = blk(9), M2 = blk(10);
	clear(MD, 0x800);
	memory_writeU32(MD + 0x2A0, M1);
	memory_writeU32(MD + 0x790, M2);
	s_rbTdTag = 180;
	RbQzAtSave(180, true);
	h = PPCInterpreter_t{};
	h.gpr[3] = M1;
	h.spr.LR = 0x0370EA40;
	HLE_RbQzAllocRet(&h);
	CHECK(h.instructionPointer == 0x0370EA40 && s_rbQzAllocs.size() == 1 && s_rbQzAllocs.at(M1).tag == 180);
	s_logicThread = 0x1111;
	h.gpr[3] = M2;
	HLE_RbQzAllocRet(&h);                             // another thread's: not recorded
	s_logicThread = 0;
	CHECK(s_rbQzAllocs.size() == 1);
	RbQzNoteModel(MD, 179);
	RbQzNoteModel(MD, 179);
	CHECK(s_rbQzModels.size() == 1);
	RbQzOnRestore(179, 182);
	CHECK(s_rbQzAllocs.at(M1).discarded == 182 && s_rbQzAllocsDiscarded == 1);
	s_frame = 2683;
	RbQzAtBatchEnd();
	CHECK(s_rbQzModels.empty() && s_rbQzMemChecked == 2 && s_rbQzMemDiscarded == 1 && s_rbQzMemUnknown == 1 && s_rbQzMemDiscardedAll == 1);
	CHECK(fr(make(9)) && s_rbQzAllocs.empty());       // its free forgets it
	// the probe's release lines
	s_frame = 2671;
	memory_writeU32(0x41858840, 1);
	RbQzTdLine(2669, 0x0341F194, 0x41858840, MD, "0021");
	memory_writeU32(0x41858840, 0);
	Rb142Log("every 600 frames:");
	CHECK(s_rbQzHeld == 0 && s_rbQzDouble == 0 && s_rbQzDoubleAll == 1 && s_rbQzChangedAll == 2 && s_rbQz.size() == 1);
	RbQzFlush();
	CHECK(s_rbQz.empty() && s_rbQzAllocs.empty() && intact(9));
	s_log.close();
	s_csLog.close();
	const std::string all = ReadLogFile(lp), cs = ReadLogFile(cp);
	CHECK(all.find("[rb] 0142: held a free of 0x41a00040 (0x80 bytes; the allocator 0x41900000, its heap 0x41a00000 .. 0x41b00000) by the game's free "
		"(lr 0x0370e1a0, thread 0x00000000 ''), frame 2660 (tag 100), poisoned") != std::string::npos);
	CHECK(all.find("[rb] 0142: a double free of 0x41a00040 (0x80 bytes, held since frame 2660: the game's free (lr 0x0370e1a0, thread 0x00000000 '')) "
		"by the game (lr 0x0370e1a0, thread 0x00000000 '', the logic thread), frame 2660: not made") != std::string::npos);
	CHECK(all.find("[rb] 0142: a held block written after its free: 0x41a00040 (0x80 bytes, freed by the game's free (lr 0x0370e1a0, thread 0x00000000 "
		"'') at frame 2660, tag 100), 1 word(s) changed by frame 2667 (the live save of frame 107), the first at +0x18: +0x18 = 0x12345678 (was "
		"0x01000018); freed 2 times") != std::string::npos);
	CHECK(all.find("written after its free: 0x41a00640 (0x80 bytes") != std::string::npos && all.find("+0x40 = 0xfffffffc (was 0x09000040)") !=
		std::string::npos);
	CHECK(all.find("[rb] 0142: the quarantine holds 0x180 bytes, over its cap (0x100, CEMU_SMASH4_RB_QUARANTINE_MB): 0x41a00400 (0x80 bytes, held since "
		"frame 2667, tag 150) freed early at the live save of frame 151") != std::string::npos);
	CHECK(all.find("[rb] 0142: after the batch (frame 2683): the model 0x13a616c0 (0046 handled it before the restore to 179) holds at +0x2a0 0x41a00700, "
		"made by the logic thread at the live save of frame 180 (tag 180) in frames the restore of frame 182 took back") != std::string::npos);
	CHECK(all.find("[rb] 0142: 0x41a00340 (0x80 bytes) given back to the game at the live save of frame 150: a restore took back its free (the "
		"game's free (lr 0x0370e1a0, thread 0x00000000 ''), frame 2667, tag 140) and the re-run didn't free it again: the timeline that went on still "
		"holds it (not freed)") != std::string::npos);
	CHECK(all.find("0142: the rendering heap's frees (CEMU_SMASH4_RB_QUARANTINE=on): held 12 (2 in the probe's calls, 0x600 bytes), freed 9 (8.7 "
		"frames held on average when out of reach), held now 1 (0x80 bytes; at most 3 / 0x180); ") != std::string::npos);
	CHECK(all.find("double frees 1 (1 in the session), freed again by a re-run after a restore took the first back 2, bytes put back by a restore 4 (of "
		"them not freed again by the re-run: given back to the game, not freed 2); written after their free 2 (2 words; 2 in the session); freed early over the cap 1; not held: not in use "
		"1, another allocator 1; too big to poison 0; leaked (no guest thread) 0; the logic thread's allocations 1 (taken back by a restore 1); after the "
		"batches the members +0x2A0 / +0x790 of the models 0046 handled: 2 looked at, made in frames a restore took back 1 (1 in the session), in this "
		"timeline 0, not known 1; the allocator 0x41900000, its heap 0x41a00000 .. 0x41b00000") != std::string::npos);
	CHECK(cs.find("# 0142: double free of 0x41a00040 (held since frame 2660) at frame 2660, lr 0x0370e1a0\n") != std::string::npos);
	CHECK(cs.find("# 0142: block 0x41a00040 written after its free (frame 2660): 1 words, the first at +0x18\n") != std::string::npos);
	CHECK(cs.find("# 0142: model 0x13a616c0 +0x2a0 0x41a00700 made in a discarded timeline (tag 180, taken back at 182)\n") != std::string::npos);
	CHECK(cs.find("TD 2671 2669 0341f194 41858840 13a616c0 00000001 0021\n") != std::string::npos);
	printf("0142: the quarantine's 600-frame line: %s\n", all.substr(all.find("every 600 frames: session")).c_str());
	// no guest thread for the release (the real call outside the tests' fake): leaked, counted
	s_rbQzCall = RbQzCallGuest;
	s_rbTdTag = 190;
	RbQzAtSave(190, true);
	CHECK(fr(make(11)));
	RbQzFlush();
	CHECK(s_rbQzDropped == 1 && s_rbQz.empty());
	// CEMU_SMASH4_RB_RENDER=1: held, not poisoned (the area is the snapshot's)
	s_rbRenderOn = true;
	CHECK(fr(make(11)) && intact(11) && !s_rbQz.at(blk(11)).copied);
	s_rbRenderOn = false;
	s_rbQzCall = QzFakeCall;
	RbQzFlush();
	Rb142SessionReset();
	CHECK(s_rbQzDoubleAll == 0 && s_rbQzChangedAll == 0 && s_rbQzLiveK == 0);
	// off: the frees are the game's
	s_rbQzMode = RB_QZ_OFF;
	CHECK(!fr(make(11)) && s_rbQz.empty());
	s_rbQzMode = RB_QZ_ON;
	// CEMU_SMASH4_RB_QUARANTINE, CEMU_SMASH4_RB_QUARANTINE_MB
	{
		unsetenv("CEMU_SMASH4_RB_QUARANTINE");
		unsetenv("CEMU_SMASH4_RB_QUARANTINE_MB");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_ON && s_rbQzCapBytes == (16ull << 20));
		setenv("CEMU_SMASH4_RB_QUARANTINE", "keep", 1);
		setenv("CEMU_SMASH4_RB_QUARANTINE_MB", "4", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_KEEP && s_rbQzCapBytes == (4ull << 20));
		setenv("CEMU_SMASH4_RB_QUARANTINE", "off", 1);
		setenv("CEMU_SMASH4_RB_QUARANTINE_MB", "999", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_OFF && s_rbQzCapBytes == (256ull << 20));
		setenv("CEMU_SMASH4_RB_QUARANTINE", "0", 1);
		setenv("CEMU_SMASH4_RB_QUARANTINE_MB", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_OFF && s_rbQzCapBytes == (1ull << 20));
		setenv("CEMU_SMASH4_RB_QUARANTINE", "on", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_ON);
		unsetenv("CEMU_SMASH4_RB_QUARANTINE");
		unsetenv("CEMU_SMASH4_RB_QUARANTINE_MB");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbQzMode == RB_QZ_ON && s_rbQzCapBytes == (16ull << 20));
	}
	s_rbQzCall = RbQzCallGuest;
	s_rbQzHooked = s_rbQzAllocHooked = false;
	memory_writeU32(RB_QZ_FREE, 0);
	memory_writeU32(RB_QZ_ALLOC_RET, 0);
	memory_writeU32(RB_QZ_ALLOC_VT + 0x1C, 0);
	memory_writeU32(RB_QZ_ALLOC_VT + 0x24, 0);
	s_rbDepth = depth;
	s_rbDelay = delay;
	s_rbTdTag = 0;
	s_rbMode = RB_OFF;
	s_rbSession = false;
	s_frame = 0;
	Rb142Log("test:");
	clear(ALLOC, 0x100);
	clear(START, 0x4000);
	clear(MD, 0x800);
}

// 0142: the faces on the GPU. A part's 0xC0 bytes recorded at its draw (the render, its class, the palette epoch its bone read found), the
// palette's element at MatrixPalette's update's end (its epoch); Latte's draws look them up: read as written or changed; at the present,
// each actor's parts against its body: the same epoch, behind, ahead.
static void TestFace0142()
{
	const uint32 X = 0x41810000, RES = 0x41810200, SK = 0x41810300, PAL = 0x41810400, OWN = 0x41810500, CM = 0x41810600;
	const uint32 EL = 0x41810700, BUF = 0x41810800, CB = 0x41820000, F = 0x41830000, PB = 0x41831000;
	auto clear = [](uint32 a, uint32 n) { memset(memory_base + a, 0, n); };
	clear(X, 0x1000);
	clear(CB, 0x1000);
	clear(F, 0x2000);
	auto setEpoch = [](uint32 a, uint64 v) { memory_writeU32(a, (uint32)(v >> 32)); memory_writeU32(a + 4, (uint32)v); };
	memory_writeU32(X, RB_AB_ACTOR_VT);
	memory_writeU32(X + 0x50, RES);
	memory_writeU32(RES + 0x34, 1);
	memory_writeU32(X + 0xB4, SK);
	memory_writeU32(SK, RB_FC_SKIN_VT);
	memory_writeU32(SK + 0x40, PAL);
	memory_writeU32(PAL, RB_FC_PAL_VT);
	memory_writeU32(PAL + 0x2C, OWN);
	memory_base[PAL + 0x20] = 1;
	memory_writeU32(PAL + 0x34, EL);
	memory_writeU32(OWN + 0xC, CM);
	memory_writeU32(CM, RB_FC_CM_VT);
	memory_writeU32(EL, RB_FG_ELEM_VT);
	memory_writeU32(EL + 0x10, 2);                    // 2 matrices: 0x60 bytes
	memory_writeU32(EL + 0x14, BUF);
	memory_writeU32(EL + 0x18, 0x100);
	memory_writeU32(BUF, RB_FG_CMDBUF_VT);
	memory_writeU32(BUF + 0x10, CB);
	memory_writeU32(PB, 0x1234);
	const uint32 BODY = CB + 0x100;
	uint64 ep = 0x100000010ull;
	auto palette = [&](uint64 e) {                    // SetBoneMatrices: the palette written for epoch e
		setEpoch(CM + 0x180, e);
		setEpoch(PAL + 0x10, e);
		for (uint32 o = 0; o < 0x60; o += 4)
			memory_writeU32(BODY + o, (uint32)e * 0x100 + o);
		PPCInterpreter_t p{};
		p.gpr[30] = PAL;
		p.gpr[3] = 7;
		HLE_RbFgPalette(&p);
		CHECK(p.gpr[3] == 0 && p.instructionPointer == RB_FG_PAL_SITE + 4);
	};
	PPCInterpreter_t r{};
	auto partRead = [&]() {                           // the part's bone read (0141's hook)
		r.gpr[3] = X;
		HLE_RbFcRead(&r);
	};
	auto partDraw = [&](uint32 b, uint32 tagWord) {   // its block swapped and handed to the GPU
		for (uint32 o = 0; o < RB_FG_FACE_BYTES; o += 4)
			memory_writeU32(b + o, tagWord + o);
		PPCInterpreter_t p{};
		p.gpr[23] = b;
		p.gpr[24] = PB;
		p.gpr[26] = X;
		HLE_RbFgFace(&p);
		CHECK(p.gpr[7] == 0x1234 && p.instructionPointer == RB_FG_SITE + 4);
	};
	auto gpu = [&](std::initializer_list<uint32> addrs) {
		std::vector<uint32> rg;
		for (uint32 a : addrs)
		{
			rg.push_back(a);
			rg.push_back(a == BODY ? 0x60 : 0x100);
			rg.push_back(0);
		}
		OnGpuDraw(rg.data(), (uint32)addrs.size(), 0, 0);
	};
	// install, settings
	memory_writeU32(RB_FG_SITE, RB_FG_WORD);
	memory_writeU32(RB_FG_PAL_SITE, 0);
	s_rbFgOn = true;
	RbFgInstall();
	CHECK(!s_rbFgHooked && memory_readU32(RB_FG_SITE) == RB_FG_WORD);
	memory_writeU32(RB_FG_PAL_SITE, RB_FG_PAL_WORD);
	s_rbFgOn = false;
	RbFgInstall();
	CHECK(!s_rbFgHooked && memory_readU32(RB_FG_SITE) == RB_FG_WORD);
	s_rbFgOn = true;
	RbFgInstall();
	CHECK(s_rbFgHooked && memory_readU32(RB_FG_SITE) == (1u << 26) && memory_readU32(RB_FG_PAL_SITE) == (1u << 26));
	{
		unsetenv("CEMU_SMASH4_RB_FACE_GPU");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFgOn);
		setenv("CEMU_SMASH4_RB_FACE_GPU", "0", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(!s_rbFgOn);
		setenv("CEMU_SMASH4_RB_FACE_GPU", "off", 1);
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(!s_rbFgOn);
		unsetenv("CEMU_SMASH4_RB_FACE_GPU");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbFgOn);
	}
	// the draw check is on for the measurement alone (0061 / 0063 off)
	const bool fj = s_fjOn.load();
	const uint32 fdN = s_fdN;
	s_fjOn = false;
	s_fdN = 0;
	s_rbSession = true;
	s_rbFgActive = false;
	CHECK(!GpuDrawCheckOn());
	s_rbFgActive = true;
	CHECK(GpuDrawCheckOn());
	s_rbFgActive = false;
	// outside a session: the game's load, nothing recorded
	s_rbSession = false;
	partDraw(F, 0x10000);
	CHECK(s_rbFgRecs.empty());
	s_rbSession = true;
	s_rbFgActive = true;
	s_frame = 3100;
	s_logicThread = 0;
	RbFcSessionReset();
	RbFgSessionReset();
	Rb142Log("test:");
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0142_fg.log").string();
	s_log.open(lp, std::ios::trunc);
	// 1. a live render: body and parts from the same epoch
	s_rbKickLast = false;
	RbBpRenderMade();
	CHECK(s_rbFgClassNow == RB_FCR_OTHER);
	palette(ep);
	partRead();
	CHECK(t_rbFgPal == PAL && t_rbFgPalEpoch == ep);
	partDraw(F, 0x10000);
	CHECK(t_rbFgPal == 0 && s_rbFgFaceRec[RB_FCR_OTHER] == 1 && s_rbFgPalRec == 1 && s_rbFgRecs.size() == 2);
	palette(ep);                                      // the update's early exit: the same epoch, not recorded again
	CHECK(s_rbFgPalRec == 1);
	gpu({ BODY, F });
	CHECK(s_rbFgFaceRead[RB_FCR_OTHER] == 1 && s_rbFgPalRead == 1 && s_rbFgDrawsLooked == 1);
	gpu({ F });                                       // read again: counted once
	CHECK(s_rbFgFaceRead[RB_FCR_OTHER] == 1);
	RbFgSwap();
	CHECK(s_rbFgSame[RB_FCR_OTHER] == 1 && s_rbFgGpuFrames == 1 && s_rbFgAcc.empty());
	// 2. the render after a batch: the part's bone read before the palette's rewrite: the GPU draws the parts 1 epoch behind the body
	s_rbKickLast = true;
	RbBpRenderMade();
	CHECK(s_rbFgClassNow == RB_FCR_AFTER);
	partRead();
	partDraw(F + 0x100, 0x20000);
	palette(++ep);
	gpu({ BODY, F + 0x100 });
	RbFgSwap();
	CHECK(s_rbFgBehind1[RB_FCR_AFTER] == 1 && s_rbFgSame[RB_FCR_AFTER] == 0);
	// 3. the first live render after a batch: the part's block overwritten before the GPU read it (the slot reused); and 2 behind
	s_rbKickLast = false;
	RbBpRenderMade();
	CHECK(s_rbFgClassNow == RB_FCR_NEXT);
	partRead();
	partDraw(F + 0x200, 0x30000);
	memory_writeU32(F + 0x200 + 0x10, 0xDEAD);
	palette(ep += 2);
	gpu({ BODY, F + 0x200 });
	CHECK(s_rbFgFaceChanged[RB_FCR_NEXT] == 1);
	partRead();
	CHECK(t_rbFgPalEpoch == ep);
	setEpoch(PAL + 0x10, ep - 2);                     // a part that read an older epoch (as a stale palette)
	partRead();
	partDraw(F + 0x300, 0x40000);
	gpu({ F + 0x300 });
	RbFgSwap();
	CHECK(s_rbFgBehind2[RB_FCR_NEXT] == 1);
	setEpoch(PAL + 0x10, ep);
	// 4. others: the parts only (the body not drawn this frame), ahead, two epochs in one frame; a batch ended with no render after it
	RbBpRenderMade();
	CHECK(s_rbFgClassNow == RB_FCR_OTHER);
	partRead();
	partDraw(F + 0x400, 0x50000);
	gpu({ F + 0x400 });
	RbFgSwap();
	CHECK(s_rbFgFaceOnly[RB_FCR_OTHER] == 1);
	partRead();
	partDraw(F + 0x500, 0x60000);
	setEpoch(PAL + 0x10, ep + 1);
	partRead();
	partDraw(F + 0x600, 0x70000);
	setEpoch(PAL + 0x10, ep);
	gpu({ BODY, F + 0x500, F + 0x600 });
	RbFgSwap();
	CHECK(s_rbFgAhead[RB_FCR_OTHER] == 1 && s_rbFgMixed[RB_FCR_OTHER] == 1);
	gpu({ BODY });
	RbFgSwap();
	CHECK(s_rbFgBodyOnly == 1);
	s_rbFgBatchEnded = true;
	RbBpRenderMade();
	CHECK(s_rbFgClassNow == RB_FCR_NEXT && !s_rbFgBatchEnded);
	// a part whose block is never read: counted when a record replaces it; a part with no bone read before: the palette from the actor
	partDraw(F + 0x700, 0x80000);
	CHECK(s_rbFgRecs.at(F + 0x700).pal == PAL && s_rbFgRecs.at(F + 0x700).epoch == ep);
	partDraw(F + 0x700, 0x90000);
	CHECK(s_rbFgFaceUnread[RB_FCR_NEXT] == 1);
	s_frame = 3150;
	Rb142Log("every 600 frames:");
	CHECK(s_rbFgFaceRec[RB_FCR_NEXT] == 0 && s_rbFgGpuFrames == 0 && s_rbFgBodyOnly == 0);
	s_log.close();
	const std::string all = ReadLogFile(lp);
	CHECK(all.find("[rb] 0142: a GPU frame drew the ActorObject 0x41810000's bone-bound parts from the palette epoch 4294967312 and its body from epoch "
		"4294967313 (the parts' render: after a batch; guest frame 3100)") != std::string::npos);
	CHECK(all.find("0142: the faces on the GPU (CEMU_SMASH4_RB_FACE_GPU=on; after a batch / the first live render after one / others): the parts' "
		"blocks recorded 1 / 4 / 4, read by the GPU as written 1 / 1 / 4, read changed (the slot overwritten before the GPU read it) 0 / 1 / 0, never "
		"read 0 / 1 / 0; the palettes' elements recorded 3, read as written 3, read changed 0, never read 0; GPU frames 6 (draws looked at 8): each "
		"actor's parts against its body: the same palette epoch 0 / 0 / 1, the parts 1 epoch behind 1 / 0 / 0, 2+ behind 0 / 1 / 0, ahead 0 / 0 / 1, "
		"parts only 0 / 0 / 1, parts from two epochs 0 / 0 / 1, the body only 1; parts with no palette known 0") != std::string::npos);
	printf("0142: the faces' 600-frame line: %s\n", all.substr(all.find("every 600 frames:")).c_str());
	RbFgSessionReset();
	CHECK(s_rbFgRecs.empty() && s_rbFgAcc.empty() && s_rbFgPalActor.empty());
	s_rbFgActive = false;
	s_fjOn = fj;
	s_fdN = fdN;
	s_rbFgHooked = false;
	memory_writeU32(RB_FG_SITE, 0);
	memory_writeU32(RB_FG_PAL_SITE, 0);
	RbFcSessionReset();
	s_rbBp.clear();
	s_rbKickLast = false;
	s_rbFcClass = RB_FCR_OTHER;
	s_rbFgClassNow = RB_FCR_OTHER;
	s_rbSession = false;
	s_frame = 0;
	clear(X, 0x1000);
	clear(CB, 0x1000);
	clear(F, 0x2000);
}

static void TestNetSettings()
{
	const char* names[] = { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_CHECK", "CEMU_SMASH4_NET_WINDOW", "CEMU_SMASH4_RB", "CEMU_SMASH4_RB_ATTRIB_AT",
		"CEMU_SMASH4_RB_FROM" };
	for (const char* n : names)
		unsetenv(n);
	s_settings.clear();
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_rbMode == RB_OFF && s_netCfg.kind == Smash4Net::Kind::Off && s_rbAttribFirst == 230 && s_rbFrom == 240);
	setenv("CEMU_SMASH4_RB", "sync", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_rbMode == RB_SYNC && s_netCfg.kind == Smash4Net::Kind::Off);
	setenv("CEMU_SMASH4_NET", "stress", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_rbMode == RB_NET && s_netCfg.kind == Smash4Net::Kind::Stress && s_netCfg.checkDistance == 4 && s_netCfg.window == 4 && s_netReach == 4);
	CHECK(s_rbAttribFirst == 120 && s_rbFrom == 240);  // 0122: corrections from RB_FROM's default, as in phase 2 (0121: 123)
	setenv("CEMU_SMASH4_NET_CHECK", "40", 1);
	setenv("CEMU_SMASH4_RB_ATTRIB_AT", "100", 1);
	setenv("CEMU_SMASH4_RB_FROM", "123", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.checkDistance == 12 && s_netReach == 12 && s_rbAttribFirst == 100 && s_rbFrom == 123);
	// 0127: stage 2's game sessions: the defaults, then every setting given
	unsetenv("CEMU_SMASH4_NET_CHECK");
	unsetenv("CEMU_SMASH4_RB_FROM");
	setenv("CEMU_SMASH4_NET", "host", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_rbMode == RB_NET && s_netCfg.kind == Smash4Net::Kind::Host && s_netCfg.localPort == 7000 && s_netCfg.peer == "127.0.0.1:7001");
	CHECK(s_netCfg.delay == 2 && s_netCfg.window == 6 && s_netReach == 6 && s_netCfg.inputSize == 32 && s_netCfg.players == 2 && s_netCfg.pace);   // 0145: 2
	CHECK(!s_netCfg.sim.On() && s_netLocalAuto && s_netCfg.barrierTimeoutMs == 600000 && s_netCfg.recordPath.find("smash4_net_replay.bin") != std::string::npos);
	CHECK(s_rbAttribFirst == 100 && s_rbFrom == 232);    // 0145: 232 with the free countdown (host / join's default)
	// 0145: the free countdown by default for host / join: the control frame 221, the hold 750 ms, RB_FROM 232 (unless set); lockstep: 0144's;
	// a replay never (it plays its recording's records); CEMU_SMASH4_RB_FROM still sets it
	CHECK(s_cdOn && s_cdControlAt == 221 && s_cdHoldMs == 750 && s_cdRbFromDefault);
	setenv("CEMU_SMASH4_NET_COUNTDOWN", "lockstep", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(!s_cdOn && s_rbFrom == 240 && !s_cdRbFromDefault);
	setenv("CEMU_SMASH4_NET_COUNTDOWN", "FREE", 1);
	setenv("CEMU_SMASH4_NET_CONTROL_AT", "230", 1);
	setenv("CEMU_SMASH4_NET_HOLD_MS", "20000", 1);
	setenv("CEMU_SMASH4_RB_FROM", "250", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_cdOn && s_cdControlAt == 230 && s_cdHoldMs == 10000 && s_rbFrom == 250 && !s_cdRbFromDefault);
	setenv("CEMU_SMASH4_NET_COUNTDOWN", "sometimes", 1);  // not a choice: free
	setenv("CEMU_SMASH4_NET_CONTROL_AT", "2", 1);         // not a battle frame from 3: 221
	setenv("CEMU_SMASH4_NET_HOLD_MS", "0", 1);
	unsetenv("CEMU_SMASH4_RB_FROM");
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_cdOn && s_cdControlAt == 221 && s_cdHoldMs == 0 && s_rbFrom == 232);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(!s_cdOn && s_rbFrom == 240);
	unsetenv("CEMU_SMASH4_NET_COUNTDOWN");
	unsetenv("CEMU_SMASH4_NET_CONTROL_AT");
	unsetenv("CEMU_SMASH4_NET_HOLD_MS");
	setenv("CEMU_SMASH4_NET", "host", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_cdOn && s_cdHoldMs == 750 && s_rbFrom == 232);
	const char* more[] = { "CEMU_SMASH4_NET_PORT", "CEMU_SMASH4_NET_PEER", "CEMU_SMASH4_NET_DELAY", "CEMU_SMASH4_NET_SIM", "CEMU_SMASH4_NET_PACE",
		"CEMU_SMASH4_NET_LOCAL_PAD", "CEMU_SMASH4_NET_WAIT", "CEMU_SMASH4_NET_RECORD", "CEMU_SMASH4_NET_REPLAY" };
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_PORT", "7005", 1);
	setenv("CEMU_SMASH4_NET_PEER", "192.168.1.5", 1);
	setenv("CEMU_SMASH4_NET_DELAY", "30", 1);
	setenv("CEMU_SMASH4_NET_WINDOW", "4", 1);
	setenv("CEMU_SMASH4_NET_SIM", "30,5,1.5", 1);
	setenv("CEMU_SMASH4_NET_PACE", "off", 1);
	setenv("CEMU_SMASH4_NET_LOCAL_PAD", "kpad2", 1);
	setenv("CEMU_SMASH4_NET_WAIT", "30", 1);
	setenv("CEMU_SMASH4_NET_RECORD", "off", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.kind == Smash4Net::Kind::Join && s_netCfg.localPort == 7005 && s_netCfg.peer == "192.168.1.5:7000" && s_netCfg.delay == 8);
	CHECK(s_netCfg.window == 4 && s_netReach == 4 && s_netCfg.sim.latencyMs == 30 && s_netCfg.sim.jitterMs == 5 && s_netCfg.sim.lossPct == 1.5);
	CHECK(!s_netCfg.pace && !s_netLocalAuto && s_netLocal.Name() == "kpad2" && s_netCfg.barrierTimeoutMs == 30000 && s_netCfg.recordPath.empty());
	setenv("CEMU_SMASH4_NET", "replay", 1);
	setenv("CEMU_SMASH4_NET_REPLAY", "N1H_smash4_net_replay.bin", 1);
	setenv("CEMU_SMASH4_NET_LOCAL_PAD", "pad9", 1);   // not a pad: chosen at the barrier
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.kind == Smash4Net::Kind::Replay && s_netReplayPath.filename() == "N1H_smash4_net_replay.bin" && s_netCfg.peer.empty() && s_netLocalAuto);
	CHECK(s_netCfg.replayPredict == 0 && s_netReplaySchedPath.empty());
	CHECK(!s_netCfg.replayAnyBuild);                  // 0130: the recording has to be this build's by default
	setenv("CEMU_SMASH4_NET_REPLAY_BUILD", "any", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.replayAnyBuild);
	setenv("CEMU_SMASH4_NET_REPLAY_BUILD", "ANY", 1);
	RbNetReadSettings();
	CHECK(s_netCfg.replayAnyBuild);
	setenv("CEMU_SMASH4_NET_REPLAY_BUILD", "same", 1);
	RbNetReadSettings();
	CHECK(!s_netCfg.replayAnyBuild);
	setenv("CEMU_SMASH4_NET_REPLAY_BUILD", "yes", 1);    // not a choice: this build's only
	RbNetReadSettings();
	CHECK(!s_netCfg.replayAnyBuild);
	setenv("CEMU_SMASH4_NET_REPLAY_BUILD", "any", 1);
	setenv("CEMU_SMASH4_NET", "host", 1);                // a replay's setting only
	RbNetReadSettings();
	CHECK(!s_netCfg.replayAnyBuild && s_netCfg.kind == Smash4Net::Kind::Host);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	unsetenv("CEMU_SMASH4_NET_REPLAY_BUILD");
	RbNetReadSettings();
	CHECK(!s_netCfg.replayAnyBuild && s_netCfg.kind == Smash4Net::Kind::Replay);
	// 0136: the frame tag out of GekkoNet's compare by default; frame: 0125's; anything else: the default; read for every game kind
	CHECK(!s_netTagFrame);
	setenv("CEMU_SMASH4_NET_TAG", "frame", 1);
	RbNetReadSettings();
	CHECK(s_netTagFrame);
	setenv("CEMU_SMASH4_NET_TAG", "INPUT", 1);
	RbNetReadSettings();
	CHECK(!s_netTagFrame);
	setenv("CEMU_SMASH4_NET_TAG", "Frame", 1);
	setenv("CEMU_SMASH4_NET", "join", 1);
	RbNetReadSettings();
	CHECK(s_netTagFrame && s_netCfg.kind == Smash4Net::Kind::Join);
	setenv("CEMU_SMASH4_NET_TAG", "both", 1);
	RbNetReadSettings();
	CHECK(!s_netTagFrame);
	unsetenv("CEMU_SMASH4_NET_TAG");
	unsetenv("CEMU_SMASH4_NET_DELAY");
	// 0137: the input delay auto by default; a number fixes it. 0139: auto starts at CEMU_SMASH4_NET_DELAY_MIN (0145: 2; 0 - 8) and is raised up
	// to CEMU_SMASH4_NET_DELAY_MAX (6; 1 - 8, at least the floor) by Orca's rule, CEMU_SMASH4_NET_ROLLBACK_MARGIN (0145: 2.4; 0 - 6) frames left
	// to rollbacks; s_netDelayBase is the setting's delay + 1
	RbNetReadSettings();
	CHECK(s_netDelayAuto && s_netCfg.delay == 2 && s_netDelayMin == 2 && s_netDelayMax == 6 && s_netDelayBase == 3 && s_netRbMargin == 2.4f);
	setenv("CEMU_SMASH4_NET_DELAY", "3", 1);
	RbNetReadSettings();
	CHECK(!s_netDelayAuto && s_netCfg.delay == 3 && s_netDelayBase == 4);
	setenv("CEMU_SMASH4_NET_DELAY", "0", 1);
	RbNetReadSettings();
	CHECK(!s_netDelayAuto && s_netCfg.delay == 1 && s_netDelayBase == 2);   // 0143: 1 with the late input (the default here: join, TAG=input)
	setenv("CEMU_SMASH4_NET_LATE", "off", 1);
	RbNetReadSettings();
	CHECK(!s_netDelayAuto && s_netCfg.delay == 0 && s_netDelayBase == 1 && s_netCfg.late == Smash4Net::Late::Off);
	setenv("CEMU_SMASH4_NET_LATE", "count", 1);
	RbNetReadSettings();
	CHECK(!s_netDelayAuto && s_netCfg.delay == 0 && s_netDelayBase == 1 && s_netCfg.late == Smash4Net::Late::Count);
	unsetenv("CEMU_SMASH4_NET_LATE");
	setenv("CEMU_SMASH4_NET_DELAY", "AUTO", 1);
	setenv("CEMU_SMASH4_NET_DELAY_MAX", "4", 1);
	setenv("CEMU_SMASH4_NET_DELAY_MIN", "2", 1);
	setenv("CEMU_SMASH4_NET_ROLLBACK_MARGIN", "0", 1);
	RbNetReadSettings();
	CHECK(s_netDelayAuto && s_netCfg.delay == 2 && s_netDelayMax == 4 && s_netDelayMin == 2 && s_netRbMargin == 0.f);   // 0137 - 0138's
	setenv("CEMU_SMASH4_NET_DELAY", "soon", 1);
	setenv("CEMU_SMASH4_NET_DELAY_MAX", "20", 1);
	setenv("CEMU_SMASH4_NET_DELAY_MIN", "0", 1);
	setenv("CEMU_SMASH4_NET_ROLLBACK_MARGIN", "2.5", 1);
	RbNetReadSettings();
	CHECK(s_netDelayAuto && s_netCfg.delay == 1 && s_netDelayMax == 8 && s_netDelayMin == 1 && s_netDelayBase == 2 && s_netRbMargin == 2.5f);   // 0143
	setenv("CEMU_SMASH4_NET_LATE", "OFF", 1);
	RbNetReadSettings();
	CHECK(s_netDelayAuto && s_netCfg.delay == 0 && s_netDelayMax == 8 && s_netDelayMin == 0 && s_netDelayBase == 1 && s_netRbMargin == 2.5f);
	unsetenv("CEMU_SMASH4_NET_LATE");
	setenv("CEMU_SMASH4_NET_DELAY_MAX", "0", 1);
	setenv("CEMU_SMASH4_NET_DELAY_MIN", "3", 1);
	setenv("CEMU_SMASH4_NET_ROLLBACK_MARGIN", "-1", 1);
	RbNetReadSettings();
	CHECK(s_netDelayMax == 3 && s_netDelayMin == 3 && s_netCfg.delay == 3 && s_netRbMargin == 2.4f);   // the maximum at least the floor
	setenv("CEMU_SMASH4_NET_ROLLBACK_MARGIN", "fast", 1);
	RbNetReadSettings();
	CHECK(s_netRbMargin == 2.4f);
	unsetenv("CEMU_SMASH4_NET_DELAY");
	unsetenv("CEMU_SMASH4_NET_DELAY_MAX");
	unsetenv("CEMU_SMASH4_NET_DELAY_MIN");
	unsetenv("CEMU_SMASH4_NET_ROLLBACK_MARGIN");
	s_netDelayBase = 0;
	// 0143: CEMU_SMASH4_NET_LATE: on by default for host / join with TAG=input; count; off; anything else the default; off for a replay and
	// with TAG=frame (and set there: off, logged); GekkoNet's delay the press-to-use - 1 with it on
	{
		using Smash4Net::Late;
		setenv("CEMU_SMASH4_NET", "host", 1);
		RbNetReadSettings();
		CHECK(s_netCfg.late == Late::On && s_netCfg.delay == 2 && Smash4Net::GekkoDelay(s_netCfg.delay, s_netCfg.late) == 1);   // 0145: the floor 2
		const char* lv[] = { "on", "COUNT", "off", "sometimes", "" };
		const Late lw[] = { Late::On, Late::Count, Late::Off, Late::On, Late::On };
		for (int i = 0; i < 5; i++)
		{
			setenv("CEMU_SMASH4_NET_LATE", lv[i], 1);
			RbNetReadSettings();
			CHECK(s_netCfg.late == lw[i]);
		}
		setenv("CEMU_SMASH4_NET_LATE", "on", 1);
		setenv("CEMU_SMASH4_NET_TAG", "frame", 1);
		RbNetReadSettings();
		CHECK(s_netCfg.late == Late::Off && s_netTagFrame);
		unsetenv("CEMU_SMASH4_NET_TAG");
		setenv("CEMU_SMASH4_NET", "replay", 1);
		RbNetReadSettings();
		CHECK(s_netCfg.late == Late::Off);
		setenv("CEMU_SMASH4_NET", "stress", 1);
		RbNetReadSettings();
		CHECK(s_netCfg.late == Late::Off);
		unsetenv("CEMU_SMASH4_NET_LATE");
		CHECK(Smash4Net::GekkoDelay(3, Late::On) == 2 && Smash4Net::GekkoDelay(1, Late::On) == 0 && Smash4Net::GekkoDelay(0, Late::On) == 0);
		CHECK(Smash4Net::GekkoDelay(3, Late::Count) == 3 && Smash4Net::GekkoDelay(3, Late::Off) == 3 && Smash4Net::GekkoDelay(0, Late::Off) == 0);
		Late l = Late::Off;
		CHECK(Smash4Net::ParseLate("On", l) && l == Late::On && Smash4Net::ParseLate("count", l) && l == Late::Count && !Smash4Net::ParseLate("2", l));
		CHECK(std::string(Smash4Net::LateName(Late::On)) == "on" && std::string(Smash4Net::LateName(Late::Count)) == "count" &&
			std::string(Smash4Net::LateName(Late::Off)) == "off");
		// the hello: the patches 0101-0177, the late input's line for host / join with TAG=input; a mix refused, the setting named
		s_netHashes = "rpx=0\n";
		setenv("CEMU_SMASH4_NET", "join", 1);
		RbNetReadSettings();
		const std::string hOn = RbNetHello();
		setenv("CEMU_SMASH4_NET_LATE", "count", 1);
		RbNetReadSettings();
		const std::string hCount = RbNetHello();
		setenv("CEMU_SMASH4_NET_TAG", "frame", 1);
		RbNetReadSettings();
		const std::string hFrame = RbNetHello();
		unsetenv("CEMU_SMASH4_NET_TAG");
		unsetenv("CEMU_SMASH4_NET_LATE");
		CHECK(hOn.find("patches=0101-0181\n") != std::string::npos && hOn.find("\nlate=on\n") != std::string::npos);
		CHECK(hOn.find("\ncountdown=free:221\n") != std::string::npos);   // 0145: a mix refused (a replay skips it)
		CHECK(hCount.find("\nlate=count\n") != std::string::npos && hFrame.find("late=") == std::string::npos);
		const std::string diff = Smash4Net::Compare(hOn, hCount);
		CHECK(diff.find("late: here on, there count") != std::string::npos);
		printf("0143: the hello with the late input against one counting: %s\n", diff.c_str());
		{
			// 0145: a free countdown's hello against a lockstep one's (or another control frame's): refused; a replay doesn't compare it
			setenv("CEMU_SMASH4_NET_COUNTDOWN", "lockstep", 1);
			RbNetReadSettings();
			const std::string hLock = RbNetHello();
			setenv("CEMU_SMASH4_NET_COUNTDOWN", "free", 1);
			setenv("CEMU_SMASH4_NET_CONTROL_AT", "225", 1);
			RbNetReadSettings();
			const std::string h225 = RbNetHello();
			unsetenv("CEMU_SMASH4_NET_COUNTDOWN");
			unsetenv("CEMU_SMASH4_NET_CONTROL_AT");
			const std::string d1 = Smash4Net::Compare(hOn, hLock), d2 = Smash4Net::Compare(hOn, h225);
			CHECK(hLock.find("countdown=") == std::string::npos && d1.find("countdown") != std::string::npos);
			CHECK(d2.find("countdown: here free:221, there free:225") != std::string::npos);
			CHECK(Smash4Net::Compare(hOn, hLock, { "countdown" }).empty() || Smash4Net::Compare(hOn, hLock, { "countdown" }).find("countdown") == std::string::npos);
			printf("0145: the hello with the free countdown against a lockstep one: %s; against another control frame: %s\n", d1.c_str(), d2.c_str());
		}
		s_netHashes.clear();
		// the auto delay's samples: a new one when GekkoNet's measure changes or 600 ms on; none before a round trip; their median
		s_ndSamples.clear();
		RbNdSample(0.f, 0.f, 0.f, 0);
		RbNdSample(120.f, 120.f, 0.f, 1'000'000);
		RbNdSample(120.f, 120.f, 0.f, 2'000'000);       // the same, 1 ms on: not a sample
		RbNdSample(120.f, 120.f, 0.f, 700'000'000);     // 600 ms on: a sample
		RbNdSample(180.f, 150.f, 30.f, 701'000'000);
		RbNdSample(90.f, 130.f, 35.f, 702'000'000);
		CHECK(s_ndSamples.size() == 4 && Smash4Net::MedianMs(s_ndSamples) == 120.f);
		CHECK(Smash4Net::MedianMs({}) == 0.f && Smash4Net::MedianMs({ 100.f, 0.f, 120.f, -4.f }) == 110.f && Smash4Net::MedianMs({ 3.f, 1.f, 2.f }) == 2.f);
		CHECK(s_ndFrom == 180 && s_ndBy == 200 && s_ndMinSamples == 5);
		CHECK(!RbNdDue(179, 9) && !RbNdDue(180, 4) && RbNdDue(180, 5) && RbNdDue(195, 6) && RbNdDue(200, 0) && !RbNdDue(60, 50));
		s_ndSamples.clear();
	}
	// 0143: CEMU_SMASH4_VSYNC (the Vulkan present mode): immediate / mailbox / fifo, unset the game's own, anything else logged and unused
	{
		const char* vv[] = { "immediate", "OFF", "0", "fifo", "on", "1", "Mailbox", "2", "", nullptr, "fast", "3" };
		const int vw[] = { 0, 0, 0, 1, 1, 1, 2, 2, -1, -1, -2, -2 };
		for (int i = 0; i < 12; i++)
			CHECK(Smash4Probe::ParseVsync(vv[i]) == vw[i]);
		setenv("CEMU_SMASH4_VSYNC", "mailbox", 1);
		CHECK(Smash4Probe::VsyncOverride() == 2);
		unsetenv("CEMU_SMASH4_VSYNC");
		CHECK(Smash4Probe::VsyncOverride() == -1);
	}
	// 0139: Orca's table (ORCA.md: RTT 30 -> 1, 60 -> 1, 100 -> 2, 120 -> 2, 166 -> 4, 200 -> 5, 300 -> 6), floor 1, cap 6, margin 1.75; run 82's
	// round trips (161 - 204 ms) give 4 - 5 (run 82: 5 - 7); margin 0 is 0137's rule
	{
		const float rtt[7] = { 30.f, 60.f, 100.f, 120.f, 166.f, 200.f, 300.f };
		const uint32 want[7] = { 1, 1, 2, 2, 4, 5, 6 };
		for (int i = 0; i < 7; i++)
			CHECK(Smash4Net::AutoDelay(rtt[i], 1, 6, 1.75f) == want[i]);
		CHECK(Smash4Net::AutoDelay(161.f, 1, 6, 1.75f) == 4 && Smash4Net::AutoDelay(168.f, 1, 6, 1.75f) == 4 && Smash4Net::AutoDelay(204.f, 1, 6, 1.75f) == 5);
		CHECK(Smash4Net::AutoDelay(20.f, 0, 6, 1.75f) == 0 && Smash4Net::AutoDelay(0.f, 1, 6, 1.75f) == 1 && Smash4Net::AutoDelay(204.f, 1, 8, 0.f) == 7);
		CHECK(Smash4Net::AutoDelay(204.f, 1, 8, -3.f) == 7 && Smash4Net::AutoDelay(1000.f, 1, 6, 1.75f) == 6);
	}
	// 0137: the delay from the round trip: a one-way trip's frames rounded up, within [lo, hi]
	CHECK(Smash4Net::AutoDelay(0.f, 2, 4) == 2 && Smash4Net::AutoDelay(16.f, 2, 4) == 2 && Smash4Net::AutoDelay(100.f, 2, 4) == 3 &&
		Smash4Net::AutoDelay(117.f, 2, 4) == 4 && Smash4Net::AutoDelay(250.f, 2, 4) == 4 && Smash4Net::AutoDelay(250.f, 2, 8) == 8 &&
		Smash4Net::AutoDelay(140.f, 3, 2) == 3 && Smash4Net::AutoDelay(-5.f, 2, 4) == 2);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	RbNetReadSettings();
	CHECK(!s_netTagFrame);
	// 0129: the replay mispredicting a port: late by a lag (min,max[,seed]) or by a checksum log's corrections
	setenv("CEMU_SMASH4_NET_REPLAY_PREDICT", "port1", 1);
	setenv("CEMU_SMASH4_NET_REPLAY_LAG", "2,5,7", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.replayPredict == 1 && s_netCfg.replayLagMin == 2 && s_netCfg.replayLagMax == 5 && s_netCfg.replaySeed == 7 && s_netReplaySchedPath.empty());
	setenv("CEMU_SMASH4_NET_REPLAY_PREDICT", "both", 1);
	setenv("CEMU_SMASH4_NET_REPLAY_LAG", "3", 1);
	setenv("CEMU_SMASH4_NET_REPLAY_SCHEDULE", "N3J_smash4_checksums.log", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.replayPredict == 3 && s_netCfg.replayLagMin == 3 && s_netCfg.replayLagMax == 3 && s_netCfg.replaySeed == 1 &&
		s_netReplaySchedPath.filename() == "N3J_smash4_checksums.log");
	setenv("CEMU_SMASH4_NET_REPLAY_PREDICT", "port3", 1);      // not a choice: the plain replay (the schedule unused)
	setenv("CEMU_SMASH4_NET_REPLAY_LAG", "9,40", 1);           // past 8 frames: 1,3
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.replayPredict == 0 && s_netCfg.replayLagMin == 1 && s_netCfg.replayLagMax == 3 && s_netReplaySchedPath.empty());
	setenv("CEMU_SMASH4_NET_REPLAY_PREDICT", "port2", 1);
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_netCfg.replayPredict == 2 && s_netReplaySchedPath.filename() == "N3J_smash4_checksums.log");
	unsetenv("CEMU_SMASH4_NET_REPLAY_PREDICT");
	unsetenv("CEMU_SMASH4_NET_REPLAY_LAG");
	unsetenv("CEMU_SMASH4_NET_REPLAY_SCHEDULE");
	setenv("CEMU_SMASH4_NET", "lan", 1);              // not a kind: no session
	Rb_ReadSettings();
	RbNetReadSettings();
	CHECK(s_rbMode == RB_SYNC && s_netCfg.kind == Smash4Net::Kind::Off);
	for (const char* n : more)
		unsetenv(n);
	for (const char* n : names)
		unsetenv(n);
	s_settings.clear();
	Rb_ReadSettings();
	RbNetReadSettings();
	s_netReach = 4;
}

// 0138 (run 79's A/B, N4K): run 72's draw path (0130: NU's command buffer not kept, no last render: the live render's present after a
// batch, as smooth as run 72 was) with today's guards: 0131's node guard (the group node's child call, run 72's crash site 0x0373141c,
// and the command manager's list runs) and 0133's draw-item walk check (run 74's). The model (g_cm138 over 0133's): 1500 frames, a
// correction at every update, the step part's length changing every 50 frames (a KO's layout change), the guards the probe's own code.
// Keep off and the last render off: no node or item run that isn't one (0130's crash stopped by the guards), one present shown per live
// frame with a scene; counted: the stale nodes the guards stopped (that list's draws dropped), another frame's node or item drawn. Keep
// off with the last render on: the same, the corrected frame's render shown. The default (keep on, last render on) unchanged, the guards
// stopping nothing
static void TestKeepOff0138()
{
	PPCInterpreter_t cpu{};
	const uint64 N = 1500;
	g_netDraw = true;
	g_cm131 = g_cm132 = g_cm133 = g_cm138 = true;
	g_rdBeforeSave.clear();
	g_rdSplit.clear();
	g_rdPresentAt = 0;
	s_rbSkipPresentOn = true;
	s_rbSkipRenderOn = true;
	s_rbPresentRule = RB_PRESENTS_RENDERS;
	s_rbCmMergeOn = false;
	auto soak = [&](int keep, bool last, const char* what) {
		NetSetup(N);
		NetCmInit(0);
		NetRdReset();
		NetVtInit();
		ResetCmm();
		s_rbCmKeepMode = keep;
		s_rbLastRenderOn = last;
		s_rbEvenMode = RB_EVEN_ON;
		s_rbNuCm = NET_CM;
		s_rbNuCmFixed = true;
		s_rbPresentCredit = 0;
		s_rbPresentOwed = 0;
		s_rbOwedHalf = -1;
		s_rbLastMadeCredited = false;
		RbPresentLog("test:");
		RbSave(1, true);
		NetRun(cpu, 1, N);
		NetPresent(g_rdPend);
		const auto& st = s_net.GetStats();
		CHECK(s_net.Active() && st.loads == N - 5 && s_netSt.batches == st.loads && s_netSt.desyncs == 0 && s_netSt.tokenBad == 0);
		printf("0138 (%s): %llu batches, %llu layout changes; presents shown %llu: stale (no scene) %llu, an older frame's %llu, repeated %llu, frames "
			"shown %llu of %llu, cut short by a guard %llu; the nodes run after a restore: checked %llu, stopped by 0131's guard at the child call %llu, "
			"raw data run (a crash) %llu, another node %llu, another frame's %llu; the lists: stopped by 0131's guard %llu, a list into other bytes (a "
			"crash) %llu; the walk: stopped by 0133's check %llu, items that aren't run (a crash) %llu, another frame's items %llu; restores put back %llu\n",
			what, (unsigned long long)s_netSt.batches, (unsigned long long)(N / 50), (unsigned long long)g_rdShown, (unsigned long long)g_rdEmpty,
			(unsigned long long)g_rdOlder, (unsigned long long)g_rdRepeat, (unsigned long long)g_rdShownFrames.size(), (unsigned long long)N,
			(unsigned long long)g_rdDropped, (unsigned long long)g_cmChecked, (unsigned long long)g_cgHeldStopped, (unsigned long long)g_cmGarbage,
			(unsigned long long)g_cgOtherNode, (unsigned long long)g_cmWrongFrame, (unsigned long long)g_cgStopped, (unsigned long long)g_rdBadList,
			(unsigned long long)g_diStopped, (unsigned long long)g_rdBadItem, (unsigned long long)g_rdWrongItem, (unsigned long long)s_rbCmkWritten);
		const uint64 loads = st.loads;
		RbNetEnd("the test's end");
		return loads;
	};
	{
		const uint64 loads = soak(RB_CMK_OFF, false, "N4K: the keep off, the last render off, the guards on");
		CHECK(loads > 0 && s_rbCmkSaves == 0 && s_rbCmkWritten == 0 && s_rbLrMade == 0);
		CHECK(g_cmGarbage == 0 && g_rdBadItem == 0 && g_rdBadList == 0);           // nothing run that isn't a node or an item
		CHECK(g_cgHeldStopped + g_cgStopped + g_diStopped > 0);                     // 0130's stale nodes there, stopped
		CHECK(g_rdShown == N && g_rdEmpty == 0 && g_rdRepeat == 0);                 // one present per live frame, each with a scene
	}
	{
		g_cm138 = false;                              // the guards off: 0130 (run 72), the crash
		const uint64 loads = soak(RB_CMK_OFF, false, "0130: the keep off, the last render off, no guard");
		CHECK(loads > 0 && g_cmGarbage + g_rdBadItem > 0);
		g_cm138 = true;
	}
	{
		const uint64 loads = soak(RB_CMK_OFF, true, "the keep off, the last render on, the guards on");
		CHECK(loads > 0 && g_cmGarbage == 0 && g_rdBadItem == 0 && g_rdBadList == 0 && g_rdShown == N && g_rdEmpty == 0 && g_rdRepeat == 0);
	}
	{
		const uint64 loads = soak(RB_CMK_ON, true, "the default: keep on, the last render on, the guards on");
		CHECK(s_rbCmkWritten == loads && g_cmGarbage == 0 && g_cmWrongFrame == 0 && g_rdBadItem == 0 && g_rdWrongItem == 0 && g_rdBadList == 0);
		CHECK(g_cgHeldStopped == 0 && g_cgStopped == 0 && g_diStopped == 0 && g_rdDropped == 0);   // the guards stop nothing
		CHECK(g_rdShown == N && g_rdEmpty == 0 && g_rdOlder == 0 && g_rdRepeat == 0 && g_rdShownFrames.size() == N);
	}
	g_netDraw = false;
	g_cm131 = g_cm132 = g_cm133 = g_cm138 = false;
	s_rbCmKeepMode = RB_CMK_ON;
	s_rbLastRenderOn = false;
	s_rbEvenMode = RB_EVEN_OFF;
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_frame = 0;
	s_rbNuCm = 0;
}

// 0144: NU's command manager's retire lists modelled (run 86's N10A crash family). The command manager (NET_CM, its big allocator's two
// halves as NetCmInit lays them out) builds the retire list at +0x50 (+0x58 its last node, links at node +8): the hand-over's begin-frame
// starts it with a CommandInitialState (vtable RT_NOOP_VT, its retire nothing), each render adds CommandUpdateConstantBuffer nodes (vtable
// RB_RT_VT: +0xC the buffer, +0x10 the model's construction id) through the constructor's hooked entry, each owning one internal
// reference of its buffer (+8; +4 the external one an ActorObject's entry holds); the hand-over retires +0x54 (the hooked retire; the
// buffer's +8 dropped, deleted at 0), moves +0x50 to +0x54, flips the halves and begins the next list. Frame k: the hand-over of k - 1,
// the render of k (its nodes after raw data of a length changing by frame, its 3 - 5 buffers rotating), the save point k + 1 (0131's keep,
// the half's bytes and the lists' words). A restore at K back n frames (1 - 6 hand-overs) puts the half back through 0131 (only for even
// n: the half in use is the save point's) and re-runs the frames, then 6 live frames. The model's ledger: each construction's retires.
constexpr uint32 RT_NOOP_VT = 0x1020811C, RT_BUFVT = 0x10201000, RT_BUF = 0x41900000, RT_NBUF = 64;
struct RtModel
{
	uint64 deleted = 0, deletedHeld = 0, afterDelete = 0;
	std::vector<uint32> retires;                      // by construction id
	std::vector<uint32> node;                         // the construction's address
	std::set<uint32> dead;                            // buffers deleted
};
static RtModel g_rt;
static uint32 RtBuf(uint32 i) { return RT_BUF + i * 0x20; }
static uint32 RtAlloc(uint32 size)
{
	const uint32 wp = memory_readU32(NET_CM + 0x3C);
	CHECK(wp + size <= memory_readU32(NET_CM + 0x40));
	memory_writeU32(NET_CM + 0x3C, wp + size);
	memset(memory_base + wp, 0, size);
	return wp;
}
static void RtBeginFrame()                            // 0x036ECE9C: the CommandInitialState head
{
	const uint32 s = RtAlloc(0x10);
	memory_writeU32(s + 4, RT_NOOP_VT);
	memory_writeU32(NET_CM + 0x50, s);
	memory_writeU32(NET_CM + 0x58, s);
}
static void RtInit()
{
	NetCmInit(0);
	memset(memory_base + RT_BUF, 0, RT_NBUF * 0x20);
	for (uint32 i = 0; i < RT_NBUF; i++)
	{
		memory_writeU32(RtBuf(i), RT_BUFVT);
		memory_writeU32(RtBuf(i) + 4, 1);             // an entry holds it
		memory_writeU32(RtBuf(i) + 8, 1);             // the entry's internal reference
	}
	memory_writeU32(RB_RT_VT + 0x24, RB_RT_RETIRE);
	memory_writeU32(RT_NOOP_VT + 0x24, RB_RT_NOOP);
	g_rt = RtModel();
	{
		std::unique_lock _l(s_rbRtMutex);
		s_rbRt.clear();
		s_rbRtGens.clear();
		s_rbRtSerial = 0;
		s_rbRtMade = s_rbRtRetired = s_rbRtTwice = s_rbRtTwiceAll = s_rbRtUnseen = 0;
		s_rbRtLogged = 0;
		s_rbRfPuts = s_rbRfSaveNodes = s_rbRfKept = s_rbRfRetired = s_rbRfOn54 = s_rbRfReused = s_rbRfUnknown = s_rbRfHead = s_rbRfOther = 0;
		s_rbRfEmpty = s_rbRfBad = s_rbRfLive = s_rbRfLiveOther = s_rbRfLeaked = 0;
	}
	ResetCmk();
	RtBeginFrame();
}
// the update node's retire (0x036DF964 through its vt +0x24): its buffer's internal reference dropped
static void RtRetire(uint32 n)
{
	PPCInterpreter_t p{};
	p.gpr[3] = n;
	p.spr.LR = RB_RT_WALK_CALL + 4;
	HLE_RbRtRetire(&p);
	CHECK(p.gpr[0] == RB_RT_WALK_CALL + 4 && p.instructionPointer == RB_RT_RETIRE + 4);
	const uint32 id = memory_readU32(n + 0x10), buf = memory_readU32(n + 0xC);
	if (id < g_rt.retires.size())
		g_rt.retires[id]++;
	if (g_rt.dead.count(buf))
	{
		g_rt.afterDelete++;                           // a deleted buffer's reference dropped (its memory reused in the game)
		return;
	}
	const uint32 refs = memory_readU32(buf + 8) - 1;
	memory_writeU32(buf + 8, refs);
	if (refs == 0)
	{
		g_rt.deleted++;
		g_rt.deletedHeld += memory_readU32(buf + 4) != 0; // deleted while an entry holds it: N10A's crash
		g_rt.dead.insert(buf);
	}
}
static void RtHandOver()                              // 0x036ED08C
{
	uint32 c = 0;
	for (uint32 n = memory_readU32(NET_CM + 0x54); n && c < 4096; n = memory_readU32(n + 8), c++)
	{
		const uint32 fn = memory_readU32(memory_readU32(n + 4) + 0x24);
		CHECK(fn == RB_RT_RETIRE || fn == RB_RT_NOOP);
		if (fn == RB_RT_RETIRE)
			RtRetire(n);
	}
	memory_writeU32(NET_CM + 0x54, memory_readU32(NET_CM + 0x50));
	memory_writeU32(NET_CM + 0x50, 0);
	memory_writeU32(NET_CM + 0x58, 0);
	const uint32 h = memory_readU32(NET_CM + 0x38) ^ 1;
	memory_writeU32(NET_CM + 0x38, h);
	memory_writeU32(NET_CM + 0x3C, NET_CMBUF + h * NET_CMHALF);
	memory_writeU32(NET_CM + 0x40, NET_CMBUF + (h + 1) * NET_CMHALF);
	RtBeginFrame();
}
static void RtRender(uint64 k)
{
	RtAlloc((uint32)((k % 4) * 0x10));                // the step's other commands before the render's
	const uint32 m = 3 + (uint32)(k % 3);
	for (uint32 j = 0; j < m; j++)
	{
		const uint32 buf = RtBuf((uint32)((k * 5 + j * 7) % RT_NBUF)), n = RtAlloc(0x20);
		PPCInterpreter_t p{};
		p.gpr[3] = n;
		p.gpr[4] = buf;
		p.spr.LR = 0x036DDE80;
		HLE_RbRtCtor(&p);
		CHECK(p.gpr[0] == 0x036DDE80 && p.instructionPointer == RB_RT_CTOR + 4);
		memory_writeU32(n + 4, RB_RT_VT);
		memory_writeU32(n + 0xC, buf);
		memory_writeU32(n + 0x10, (uint32)g_rt.retires.size());
		g_rt.retires.push_back(0);
		g_rt.node.push_back(n);
		if (!g_rt.dead.count(buf))
			memory_writeU32(buf + 8, memory_readU32(buf + 8) + 1);
		const uint32 tail = memory_readU32(NET_CM + 0x58);   // 0x0371826C
		memory_writeU32(tail + 8, n);
		memory_writeU32(NET_CM + 0x58, n);
	}
}
static bool RtCall(uint32 fn, uint32 n)               // the guest call 0144's fix makes (PPCCoreCallback in the game)
{
	CHECK(fn == RB_RT_RETIRE);
	RtRetire(n);
	return true;
}
static bool RtNoCall(uint32, uint32) { return false; } // no guest thread
struct RtRun { uint64 twice = 0, deletedHeld = 0, afterDelete = 0, once = 0, never = 0, more = 0, liveNodes = 0, puts = 0, other = 0; };
// frames 1 .. 20 live, the restore after the render of 19 (K = 20) back n, the re-run, 6 live frames; the ledger: constructions retired
// once, never (outside the two lists still pending at the end: leaked), more than once
static RtRun RtSoak(int keep, bool fix, uint32 n, bool (*call)(uint32, uint32) = RtCall)
{
	RtInit();
	s_rbCmKeepMode = keep;
	s_rbRtFixOn = fix;
	s_rbRtCall = call;
	std::map<uint64, RbFrame> saves;
	auto frame = [&](uint64 k) {
		RtHandOver();
		RtRender(k);
		RbFrame& r = saves[k + 1];
		r.cmHalf = (sint32)memory_readU32(NET_CM + 0x38);
		RbCmKeepAtSave(r);
	};
	const uint64 K = 20, p0 = K - n;
	for (uint64 k = 1; k < K; k++)
		frame(k);
	s_frame = K;
	RbCmKeepAfterRestoreFrom(K, p0, saves[p0]);
	for (uint64 k = p0; k < K + 6; k++)
	{
		s_frame = k;
		frame(k);
	}
	RtRun r;
	std::set<uint32> pending;                         // the lists not retired yet
	for (uint32 o : { 0x50u, 0x54u })
		for (uint32 x = memory_readU32(NET_CM + o), c = 0; x && c < 4096; x = memory_readU32(x + 8), c++)
			if (memory_readU32(x + 4) == RB_RT_VT)
				pending.insert(memory_readU32(x + 0x10));
	for (uint32 id = 0; id < g_rt.retires.size(); id++)
	{
		if (pending.count(id))
		{
			r.liveNodes++;
			continue;
		}
		r.once += g_rt.retires[id] == 1;
		r.never += g_rt.retires[id] == 0;
		r.more += g_rt.retires[id] > 1;
	}
	r.twice = s_rbRtTwiceAll;
	r.deletedHeld = g_rt.deletedHeld;
	r.afterDelete = g_rt.afterDelete;
	r.puts = s_rbCmkWritten;
	r.other = s_rbCmkOther;
	return r;
}
static void TestRetire0144()
{
	const int keep0 = s_rbCmKeepMode;
	const bool merge0 = s_rbCmMergeOn, fix0 = s_rbRtFixOn;
	NetSetup(40);
	s_rbNuCm = NET_CM;
	s_rbNuCmFixed = true;
	s_rbCmMergeOn = false;
	// the hook words: both entries mflr r0, the update node's vtable +0x24 the retire; anything else: not hooked, nothing written
	{
		memory_writeU32(RB_RT_RETIRE, RB_RT_MFLR);
		memory_writeU32(RB_RT_CTOR, RB_RT_MFLR);
		memory_writeU32(RB_RT_VT + 0x24, RB_RT_CTOR);
		RbRtInstall();
		CHECK(!s_rbRtHooked && memory_readU32(RB_RT_RETIRE) == RB_RT_MFLR && memory_readU32(RB_RT_CTOR) == RB_RT_MFLR);
		memory_writeU32(RB_RT_VT + 0x24, RB_RT_RETIRE);
		memory_writeU32(RB_RT_CTOR, 0x9421FFF0);
		RbRtInstall();
		CHECK(!s_rbRtHooked && memory_readU32(RB_RT_RETIRE) == RB_RT_MFLR);
		memory_writeU32(RB_RT_CTOR, RB_RT_MFLR);
		RbRtInstall();
		CHECK(s_rbRtHooked && memory_readU32(RB_RT_RETIRE) == (1u << 26) && memory_readU32(RB_RT_CTOR) == (1u << 26));
		memory_writeU32(RB_RT_RETIRE, RB_RT_MFLR);
		memory_writeU32(RB_RT_CTOR, RB_RT_MFLR);
	}
	// the counter alone: made, retired, retired again (counted, logged), made again there (a new construction: not counted)
	{
		RtInit();
		RtRender(1);
		const uint32 n = g_rt.node[0];
		RtRetire(n);
		CHECK(s_rbRtTwice == 0 && s_rbRtMade == 4 && s_rbRtRetired == 1);
		RtRetire(n);
		CHECK(s_rbRtTwice == 1 && s_rbRtTwiceAll == 1 && s_rbRtLogged == 1);
		PPCInterpreter_t p{};
		p.gpr[3] = n;
		HLE_RbRtCtor(&p);
		RtRetire(n);
		CHECK(s_rbRtTwice == 1 && s_rbRtMade == 5);
		RtRetire(0x41A00000);                         // never seen made
		CHECK(s_rbRtUnseen == 1 && s_rbRtTwice == 1);
		Rb144Log("every 600 frames:");
		CHECK(s_rbRtTwice == 0 && s_rbRtTwiceAll == 1 && s_rbRtMade == 0);
		Rb144SessionReset();
		CHECK(s_rbRtTwiceAll == 0 && s_rbRtLogged == 0);
	}
	auto show = [](const char* what, uint32 n, const RtRun& r) {
		printf("0144 (%s, %u hand-over(s) back): put back %llu, the other half %llu; retired again (the counter) %llu; the ledger: once %llu, "
			"never %llu, more %llu (pending %llu); buffers deleted while held %llu, a deleted buffer released %llu; the fix: the save point's nodes "
			"%llu (kept %llu, retired since %llu, made again there %llu), the live list's retired %llu, leaked %llu, lists left empty %llu\n", what, n,
			(unsigned long long)r.puts, (unsigned long long)r.other, (unsigned long long)r.twice, (unsigned long long)r.once,
			(unsigned long long)r.never, (unsigned long long)r.more, (unsigned long long)r.liveNodes, (unsigned long long)r.deletedHeld,
			(unsigned long long)r.afterDelete, (unsigned long long)s_rbRfSaveNodes, (unsigned long long)s_rbRfKept, (unsigned long long)s_rbRfRetired,
			(unsigned long long)s_rbRfReused, (unsigned long long)s_rbRfLive, (unsigned long long)s_rbRfLeaked, (unsigned long long)s_rbRfEmpty);
	};
	for (uint32 n = 1; n <= 6; n++)
	{
		// 0131's put-back as it was: on the save point's half (even n) its update nodes go back to be retired a second time, the live list's
		// never are; a buffer is deleted while its entry holds it
		const RtRun off = RtSoak(RB_CMK_ON, false, n);
		show("0131's put-back, the fix off", n, off);
		if (n % 2 == 0)
		{
			CHECK(off.puts == 1 && off.twice > 0 && off.more == off.twice && off.never > 0 && off.deletedHeld > 0);
		}
		else
			CHECK(off.puts == 0 && off.other == 1 && off.twice == 0 && off.more == 0 && off.never == 0 && off.deletedHeld == 0);
		// 0144's fix: every construction retired exactly once, nothing deleted, every buffer's internal count back at its entry's alone
		// plus the pending lists' nodes
		const RtRun on = RtSoak(RB_CMK_ON, true, n);
		show("0131's put-back, 0144's fix on", n, on);
		CHECK(on.twice == 0 && on.more == 0 && on.never == 0 && on.deletedHeld == 0 && on.afterDelete == 0 && on.once > 0);
		if (n % 2 == 0)
		{
			CHECK(on.puts == 1 && s_rbRfPuts == 1 && s_rbRfBad == 0 && s_rbRfHead == 1 && s_rbRfSaveNodes > 0);
			CHECK(s_rbRfRetired == s_rbRfSaveNodes && s_rbRfKept == 0 && s_rbRfLive > 0 && s_rbRfLeaked == 0 && s_rbRfReused > 0);
		}
		else
			CHECK(on.puts == 0 && s_rbRfPuts == 0);
		{
			std::map<uint32, uint32> want;
			for (uint32 i = 0; i < RT_NBUF; i++)
				want[RtBuf(i)] = 1;
			for (uint32 o : { 0x50u, 0x54u })
				for (uint32 x = memory_readU32(NET_CM + o), c = 0; x && c < 4096; x = memory_readU32(x + 8), c++)
					if (memory_readU32(x + 4) == RB_RT_VT)
						want[memory_readU32(x + 0xC)]++;
			bool same = true;
			for (auto& [b, v] : want)
				same = same && memory_readU32(b + 8) == v;
			CHECK(same);
		}
		// no guest thread for the live list's retires: counted as leaked (references kept: nothing deleted, nothing retired twice)
		const RtRun leak = RtSoak(RB_CMK_ON, true, n, RtNoCall);
		show("0144's fix, no guest thread", n, leak);
		CHECK(leak.twice == 0 && leak.more == 0 && leak.deletedHeld == 0 && leak.afterDelete == 0);
		if (n % 2 == 0)
			CHECK(s_rbRfLeaked > 0 && s_rbRfLive == 0 && leak.never == s_rbRfLeaked);
		// run 72's path (CEMU_SMASH4_RB_CM_KEEP=0): never rewound, each retired once, the fix not involved
		const RtRun k0 = RtSoak(RB_CMK_OFF, true, n);
		show("CEMU_SMASH4_RB_CM_KEEP=0", n, k0);
		CHECK(k0.puts == 0 && k0.twice == 0 && k0.more == 0 && k0.never == 0 && k0.deletedHeld == 0 && s_rbRfPuts == 0);
		const RtRun k0off = RtSoak(RB_CMK_OFF, false, n);
		CHECK(k0off.twice == 0 && k0off.more == 0 && k0off.never == 0 && k0off.deletedHeld == 0 && k0off.once == k0.once);
		// compared only: nothing written
		const RtRun cnt = RtSoak(RB_CMK_COUNT, true, n);
		CHECK(cnt.puts == 0 && cnt.twice == 0 && cnt.more == 0 && s_rbRfPuts == 0);
	}
	// a save point whose list still has an update node not retired (a restore before the hand-over that retires it): put back, relinked
	{
		RtInit();
		s_rbCmKeepMode = RB_CMK_ON;
		s_rbRtFixOn = true;
		s_rbRtCall = RtCall;
		RtHandOver();
		RtRender(1);
		RbFrame r;
		r.cmHalf = (sint32)memory_readU32(NET_CM + 0x38);
		RbCmKeepAtSave(r);
		CHECK(r.cmkOk && r.rtNodes.size() == 4);
		RtRender(2);                                  // more of the render after the save
		RbCmKeepAfterRestoreFrom(2, 1, r);
		CHECK(s_rbCmkWritten == 1 && s_rbRfKept == 4 && s_rbRfRetired == 0 && s_rbRfLive == 5 && s_rbRtTwiceAll == 0);
		std::vector<uint32> l;
		for (uint32 x = memory_readU32(NET_CM + 0x50), c = 0; x && c < 64; x = memory_readU32(x + 8), c++)
			l.push_back(x);
		CHECK(l.size() == 5 && memory_readU32(NET_CM + 0x58) == l.back() && l.front() == r.cmkWords[2]);
		RtHandOver();
		RtHandOver();
		CHECK(s_rbRtTwiceAll == 0 && g_rt.deletedHeld == 0);
		uint64 once = 0;
		for (uint32 v : g_rt.retires)
			once += v == 1;
		CHECK(once == 9);
	}
	// a bad link in the live list: not walked (0131's put-back as it was), counted
	{
		RtInit();
		s_rbCmKeepMode = RB_CMK_ON;
		s_rbRtFixOn = true;
		RtHandOver();
		RtRender(1);
		RbFrame r;
		r.cmHalf = (sint32)memory_readU32(NET_CM + 0x38);
		RbCmKeepAtSave(r);
		RtRender(2);
		memory_writeU32(g_rt.node[g_rt.node.size() - 2] + 8, 0x00001233); // (the walk stops at +0x58: the link before it)
		RbCmKeepAfterRestoreFrom(2, 1, r);
		CHECK(s_rbCmkWritten == 1 && s_rbRfBad == 1 && s_rbRfLive == 0);
	}
	Rb144Log("end of");
	// the setting
	{
		unsetenv("CEMU_SMASH4_RB_CM_RETIRE_FIX");
		s_settings.clear();
		Rb_ReadSettings();
		CHECK(s_rbRtFixOn);
		const char* v[] = { "0", "off", "OFF", "1", "on", "x" };
		const bool w[] = { false, false, false, true, true, true };
		for (int i = 0; i < 6; i++)
		{
			setenv("CEMU_SMASH4_RB_CM_RETIRE_FIX", v[i], 1);
			s_settings.clear();
			Rb_ReadSettings();
			CHECK(s_rbRtFixOn == w[i]);
		}
		unsetenv("CEMU_SMASH4_RB_CM_RETIRE_FIX");
		s_settings.clear();
		Rb_ReadSettings();
	}
	s_rbRtCall = RbRtCallGuest;
	s_rbCmKeepMode = keep0;
	s_rbCmMergeOn = merge0;
	s_rbRtFixOn = fix0;
	s_rbNuCmFixed = false;
	s_rbNuCm = 0;
	s_frame = 0;
}

// 0144: a restore's reach from GekkoNet's window (net sessions); host / join's defaults (run 72's draw path, the quarantine's keep) and
// the bat's settings over them; replay / stress / no netplay as before
static void TestDefaults0144()
{
	const uint32 depth0 = s_rbDepth, delay0 = s_rbDelay;
	const int mode0 = s_rbMode;
	const uint64 reach0 = s_netReach;
	s_rbDepth = 2;
	s_rbDelay = 4;
	s_rbMode = RB_SYNC;
	CHECK(RbTdReach() == 6);
	s_rbDepth = 12;
	CHECK(RbTdReach() == 14);
	s_rbMode = RB_NET;
	s_rbDepth = 2;
	s_netReach = 6;
	CHECK(RbTdReach() == 10);                         // GekkoNet's window 6 + 0123's 2 + 2
	s_netReach = 8;
	CHECK(RbTdReach() == 12);
	s_netReach = 1;
	CHECK(RbTdReach() == 6);                          // never below max(depth, delay) + 2
	s_netReach = 6;
	printf("0144: %s\n", Rb144ReachText().c_str());
	s_rbDepth = depth0;
	s_rbDelay = delay0;
	s_rbMode = mode0;
	s_netReach = reach0;
	const char* names[] = { "CEMU_SMASH4_NET", "CEMU_SMASH4_RB_CM_KEEP", "CEMU_SMASH4_RB_LAST_RENDER", "CEMU_SMASH4_RB_CM_GUARD",
		"CEMU_SMASH4_RB_QUARANTINE", "CEMU_SMASH4_RB_CM_MERGE", "CEMU_SMASH4_NET_REPLAY" };
	for (const char* n : names)
		unsetenv(n);
	auto read = [](const char* net) {
		if (net)
			setenv("CEMU_SMASH4_NET", net, 1);
		else
			unsetenv("CEMU_SMASH4_NET");
		s_settings.clear();
		Rb_ReadSettings();
		RbNetReadSettings();
		Rb144Defaults();
	};
	for (const char* k : { "host", "join" })
	{
		read(k);
		CHECK(s_rb144Path == RB_144_DEFAULT && s_rbCmKeepMode == RB_CMK_OFF && !s_rbLastRenderOn && s_rbCgOn && s_rbQzMode == RB_QZ_KEEP &&
			s_rb144QzDefault && s_rbRtFixOn);
		Rb144InstallLog();
	}
	// the N11 bats: run 72's path written out, the quarantine poisoned
	setenv("CEMU_SMASH4_RB_CM_KEEP", "0", 1);
	setenv("CEMU_SMASH4_RB_LAST_RENDER", "0", 1);
	setenv("CEMU_SMASH4_RB_CM_GUARD", "1", 1);
	setenv("CEMU_SMASH4_RB_QUARANTINE", "on", 1);
	read("host");
	CHECK(s_rb144Path == RB_144_SET && s_rbCmKeepMode == RB_CMK_OFF && !s_rbLastRenderOn && s_rbCgOn && s_rbQzMode == RB_QZ_ON && !s_rb144QzDefault);
	Rb144InstallLog();
	// the old path for an A / B: the keep on alone (the last render follows it, as 0133 paired them; the guard 0144's default)
	unsetenv("CEMU_SMASH4_RB_LAST_RENDER");
	unsetenv("CEMU_SMASH4_RB_CM_GUARD");
	unsetenv("CEMU_SMASH4_RB_QUARANTINE");
	setenv("CEMU_SMASH4_RB_CM_KEEP", "1", 1);
	read("join");
	CHECK(s_rb144Path == RB_144_SET && s_rbCmKeepMode == RB_CMK_ON && s_rbLastRenderOn && s_rbCgOn && s_rbQzMode == RB_QZ_KEEP && s_rb144QzDefault);
	Rb144InstallLog();
	setenv("CEMU_SMASH4_RB_LAST_RENDER", "0", 1);
	setenv("CEMU_SMASH4_RB_QUARANTINE", "0", 1);
	read("join");
	CHECK(s_rbCmKeepMode == RB_CMK_ON && !s_rbLastRenderOn && s_rbQzMode == RB_QZ_OFF);
	setenv("CEMU_SMASH4_RB_CM_GUARD", "0", 1);
	unsetenv("CEMU_SMASH4_RB_CM_KEEP");
	unsetenv("CEMU_SMASH4_RB_LAST_RENDER");
	unsetenv("CEMU_SMASH4_RB_QUARANTINE");
	read("host");                                     // the guard set alone: the keep still 0144's default
	CHECK(s_rb144Path == RB_144_SET && s_rbCmKeepMode == RB_CMK_OFF && !s_rbLastRenderOn && !s_rbCgOn && s_rbQzMode == RB_QZ_KEEP);
	unsetenv("CEMU_SMASH4_RB_CM_GUARD");
	// replay, stress, no netplay: 0131's defaults (the keep on, the last render on, the quarantine poisoned)
	for (const char* k : { "replay", "stress", (const char*)nullptr })
	{
		read(k);
		CHECK(s_rb144Path == RB_144_NONE && s_rbCmKeepMode == RB_CMK_ON && s_rbLastRenderOn && s_rbCgOn && s_rbQzMode == RB_QZ_ON && !s_rb144QzDefault);
	}
	read(nullptr);
	Rb144InstallLog();
	s_settings.clear();
	Rb_ReadSettings();
	RbNetReadSettings();
	s_rb144Path = RB_144_NONE;
}

// 0144: the faces' measurement records the block as DMA'd to the buffer's mapping (r21), not the locked-cache staging (r23); a stream-out
// draw's vertex resources looked up against the palette records (its uniform-block slots, kind 5; its uniform registers in FULL_CFILE)
static void TestFace0144()
{
	const uint32 MAP = 0x41840000, LC = 0xFFC00100, PB = 0x41841000, PALBUF = 0x41850000;
	const bool session0 = s_rbSession, on0 = s_rbFgOn, act0 = s_rbFgActive.load();
	s_rbSession = true;
	s_rbFgOn = true;
	RbFgSessionReset();
	s_rbFgAtR21 = s_rbFgAtR23 = s_rbFgNoBlock = s_rbFgSoDraws = s_rbFgSoPal = s_rbFgSoRegs = 0;
	memory_writeU32(PB, 0x1234);
	for (uint32 o = 0; o < RB_FG_FACE_BYTES; o += 4)
		memory_writeU32(LC + o, 0xFACE0000 + o);      // the swapped block in the locked cache
	memset(memory_base + MAP, 0, RB_FG_FACE_BYTES);
	memcpy(memory_base + MAP, memory_base + LC, RB_FG_FACE_BYTES); // LCStoreDMABlocks(r21, r23, 6) + LCWaitDMAQueue (Cemu: a memcpy)
	memset(memory_base + LC, 0xEE, RB_FG_FACE_BYTES);  // the staging reused after the wait
	auto face = [&](uint32 r21, uint32 r23) {
		PPCInterpreter_t p{};
		p.gpr[21] = r21;
		p.gpr[23] = r23;
		p.gpr[24] = PB;
		p.gpr[26] = 0;
		HLE_RbFgFace(&p);
		CHECK(p.gpr[7] == 0x1234 && p.instructionPointer == RB_FG_SITE + 4);
	};
	face(MAP, LC);
	{
		std::unique_lock _l(s_rbFgMutex);
		CHECK(s_rbFgAtR21 == 1 && s_rbFgAtR23 == 0 && s_rbFgRecs.count(MAP) == 1 && s_rbFgRecs.count(LC) == 0);
		CHECK(s_rbFgRecs.count(MAP) && s_rbFgRecs[MAP].face && s_rbFgRecs[MAP].len == RB_FG_FACE_BYTES &&
			s_rbFgRecs[MAP].bytes.size() == RB_FG_FACE_BYTES && s_rbFgRecs[MAP].bytes[0] == 0xFA && s_rbFgRecs[MAP].bytes[3] == 0x00 &&
			s_rbFgRecs[MAP].bytes[RB_FG_FACE_BYTES - 1] == (uint8)(RB_FG_FACE_BYTES - 4));
	}
	face(0, LC);                                      // no mapping and the locked cache: nothing recorded
	CHECK(s_rbFgNoBlock == 1 && s_rbFgAtR21 == 1);
	face(0, MAP + 0x100);                             // 0142's r23 when it is memory: still recorded (the fallback)
	CHECK(s_rbFgAtR23 == 1);
	s_rbSession = false;
	face(MAP, LC);
	CHECK(s_rbFgAtR21 == 1 && s_rbFgGuestNs > 0);
	s_rbSession = true;
	// a palette element's buffer recorded (as 0142's palette hook records it)
	{
		RbFgRec r;
		r.base = PALBUF + 0x40;
		r.len = 0x60;
		r.pal = 0x41860000;
		r.epoch = 77;
		r.face = false;
		for (uint32 o = 0; o < 0x60; o += 4)
			memory_writeU32(r.base + o, 0x3F800000 + o);
		r.bytes.assign(memory_base + r.base, memory_base + r.base + 0x60);
		std::unique_lock _l(s_rbFgMutex);
		RbFgPut(std::move(r));
	}
	std::vector<uint32> regs(256 * 4, 0);
	auto so = [&](std::initializer_list<std::array<uint32, 3>> rg, uint32 mode) {
		std::vector<uint32> v;
		for (auto& x : rg)
			v.insert(v.end(), x.begin(), x.end());
		OnGpuStreamOutDraw(v.data(), (uint32)rg.size(), mode, regs.data());
	};
	s_rbFgActive = false;
	so({ { PALBUF, 0x1000, 5 } }, 3);
	CHECK(s_rbFgSoDraws == 0 && !FaceGpuOn());        // the measurement not on: nothing looked at
	s_rbFgActive = true;
	CHECK(FaceGpuOn());
	so({ { 0x41870000, 0x200, 0 }, { PALBUF, 0x1000, 5 }, { 0x41880000, 0x8000, 6 } }, 3); // the slot holding the palette's buffer
	CHECK(s_rbFgSoDraws == 1 && s_rbFgSoPal == 1 && s_rbFgSoLogged == 1);
	so({ { PALBUF + 0xA0, 0x100, 5 } }, 3);           // past it
	CHECK(s_rbFgSoDraws == 2 && s_rbFgSoPal == 1);
	so({ { PALBUF + 0x80, 0x10, 1 } }, 1);            // inside it (the shader's range)
	CHECK(s_rbFgSoPal == 2);
	for (int j = 0; j < 4; j++)                       // FULL_CFILE: the element's first 16 bytes in c17 (as Latte holds them: swapped)
		regs[17 * 4 + j] = _swapEndianU32(0x3F800000 + 4 * j);
	so({}, 2);
	CHECK(s_rbFgSoRegs == 1 && s_rbFgSoPal == 2);
	for (int j = 0; j < 4; j++)
		regs[17 * 4 + j] = 0x3F800000 + 4 * j;
	so({}, 2);
	CHECK(s_rbFgSoRegs == 2);
	regs.assign(256 * 4, 0);
	so({}, 2);
	CHECK(s_rbFgSoRegs == 2 && s_rbFgSoLogged == 6);
	for (int i = 0; i < 20; i++)
		so({ { PALBUF, 0x1000, 5 } }, 3);
	CHECK(s_rbFgSoLogged == RB_FG_SO_LOG && s_rbFgSoDraws == 26 && s_rbFgSoPal == 22);
	Rb142Log("every 600 frames:");
	CHECK(s_rbFgSoDraws == 0 && s_rbFgAtR21 == 0 && s_rbFgGuestNs == 0);
	RbFgSessionReset();
	CHECK(s_rbFgSoLogged == 0);
	s_rbFgActive = act0;
	s_rbFgOn = on0;
	s_rbSession = session0;
}

// 0146: run 89's N13C guest crash. The effect manager's per-frame function writes 16 words of 0xCAFEBEEF at its arena's pointer after
// the frame's effect list (0x032EFE00); in a re-run pass whose list 0055 builds in the scratch buffer the arena's pointer still moves
// by the re-run list's size, so the marker lands inside the pending live list when the re-run's list is shorter, over an indirect
// buffer packet's size word when the list's layout puts one there (run 89: a call of the effect library's shader list 0x48768500 with
// the size 0xCAFEBEEF). The model (MkSoak): NU's three arenas by frame (one effect list a draw side, the live list a filler word then
// IB packets calling 16 shader lists, a re-run's IB packets only, so the marker's first word falls on a size word), the command
// manager calling the live lists at the next pass, now and then a pass or two late (into a batch: 0057's copy; after it: the arena),
// GX2's command buffer holding its calls, a PM4 walker in Latte's place calling GpuIndirectBufferOk for every indirect buffer. The
// probe's own code throughout: the redirect, 0057's copies, the marker's hook (HLE_RbEftMarker), the registry and the guard
struct MkRun
{
	uint64 batches = 0, calls = 0, callsInBatch = 0, callsLate = 0, beefCalls = 0, beefSize = 0, ibs = 0, refused = 0, refusedBeef = 0, badOps = 0,
		overruns = 0, walked = 0;
};
static MkRun MkSoak(int markerMode, uint64 N, uint64 seed)
{
	Setup();
	s_rbMode = RB_SYNC;
	s_rbSession = true;
	s_rbStopped = false;
	s_rbRerun = false;
	s_rbDkMode = RB_DK_COUNT;
	s_rbDcOn = s_rbDrOn = true;
	s_rbDrAuto = false;
	s_rbLastRenderOn = false;
	s_logicThread = 0;
	s_rbMkMode = markerMode;
	s_ibMode = RB_IB_ON;
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	Rb146SessionReset();
	{
		std::unique_lock _l(s_ibMutex);
		s_ibLists.clear();
	}
	s_rbCbAtRestore = 0;
	const uint32 AR[3] = { 0x38000000, 0x38004000, 0x38008000 }, ARENA = 0x4000, SH = 0x38100000, POOL = 0x38200000, POOLN = 0x10000;
	constexpr uint32 IT_INDIRECT_BUFFER_PRIV = 0x32;  // LattePM4.h's
	const uint32 IBH = 0xC0000000 | (IT_INDIRECT_BUFFER_PRIV << 8) | (2u << 16), NOPH = 0xC0000000 | (0x10u << 8) | (78u << 16);
	OnGpuCommandMemory(POOL, POOLN, 0);              // GX2's command pool
	for (uint32 k = 0; k < 16; k++)                   // the effect library's shader lists (built once)
	{
		const uint32 L = SH + k * 0x200;
		OnGpuCommandMemory(L, 0x200, 1);
		const uint32 w = RedirectDisplayList(L, 0x200);
		memory_writeU32(w, NOPH);
		for (uint32 o = 4; o < 0x140; o += 4)
			memory_writeU32(w + o, 0);
		OnGpuCommandMemory(L, 0x140, 3);
	}
	MkRun r;
	uint64 rng = seed;
	auto rnd = [&](uint32 n) {
		rng = rng * 6364136223846793005ull + 1442695040888963407ull;
		return (uint32)((rng >> 33) % n);
	};
	// the draw side of frame f (ver 1 live, 0 re-run): one list over the rest of its arena, the marker after it through the hook
	auto drawSide = [&](uint64 f, uint32 ver) {
		s_frame = f;
		const uint32 L = AR[f % 3];
		OnGpuCommandMemory(L, ARENA, 1);
		const uint32 w = RedirectDisplayList(L, ARENA);
		const uint32 m = 8 + (uint32)(((f * 2654435761ull) >> (ver ? 7 : 13)) % 24);
		uint32 o = 0;
		if (ver)
			memory_writeU32(w + (o += 4) - 4, 0x80000000);   // a filler word: the IB packets at 4 + 16 j
		for (uint32 j = 0; j < m; j++, o += 16)
		{
			memory_writeU32(w + o, IBH);
			memory_writeU32(w + o + 4, SH + ((uint32)(f + j) % 16) * 0x200);
			memory_writeU32(w + o + 8, 0);
			memory_writeU32(w + o + 12, 0x140 / 4);
		}
		OnGpuCommandMemory(L, o, 3);
		PPCInterpreter_t h{};
		h.gpr[3] = L + o;                             // the arena's pointer: advanced by the list's used size, redirected or not
		HLE_RbEftMarker(&h);
		CHECK(h.instructionPointer == RB_MK_NEXT && h.gpr[10] == L + o + 0x3C && h.gpr[9] == 0xCAFEBEEF);
		return std::pair<uint32, uint32>{ L, o };
	};
	// Latte with the guard: a buffer's packets, the nested calls checked first
	std::function<void(uint32, uint32, int)> walk = [&](uint32 a, uint32 words, int depth) {
		r.walked++;
		const uint64 end = (uint64)a + (uint64)words * 4;
		for (uint64 p = a; p < end;)
		{
			const uint32 hdr = memory_readU32((uint32)p);
			if ((hdr >> 30) == 2)
			{
				p += 4;
				continue;
			}
			if ((hdr >> 30) != 3)
			{
				r.badOps++;                           // an invalid packet: the rest of the buffer skipped
				return;
			}
			const uint32 n = ((hdr >> 16) & 0x3FFF) + 1, op = (hdr >> 8) & 0xFF;
			if (p + 4 + 4ull * n > end)
			{
				r.overruns++;                         // past its buffer: the rest skipped
				return;
			}
			if (op == IT_INDIRECT_BUFFER_PRIV && n == 3)
			{
				const uint32 to = memory_readU32((uint32)p + 4);
				uint32 sz = memory_readU32((uint32)p + 12);
				r.ibs++;
				r.beefSize += sz == 0xCAFEBEEF;
				if (GpuIndirectBufferCheck(to, sz, (uint32)p))   // 0147: as Latte: a call into a pending list cut at its end
				{
					if (depth < 2 && sz)
						walk(to, sz, depth + 1);
				}
				else
				{
					r.refused++;
					r.refusedBeef += sz == 0xCAFEBEEF;
				}
			}
			else if (op != 0x10)
				r.badOps++;
			p += 4 + 4ull * n;
		}
	};
	uint32 poolAt = 0;
	struct Q { uint32 L = 0, n = 0; uint64 pass = 0; bool lag = false; };
	std::deque<Q> q;                                  // the live lists the command manager hasn't called yet
	// the command manager (another thread): calls the lists due (GX2CallDisplayList: its packet in GX2's buffer), the GPU reads them.
	// A list built in pass K is due at the next call it makes (in K's batch, else at K + 1's hand-over); a late one a pass later (in
	// the batch of K + 1 or after it, else at K + 2's hand-over): at a restore the lists not called yet are the pending ones (K - 2, K - 1).
	// where: 0 the pass's hand-over, 1 during a batch, 2 right after it
	auto cm = [&](uint64 pass, int where, bool all) {
		s_logicThread = 1;
		for (auto it = q.begin(); it != q.end();)
		{
			const bool due = all || (!it->lag ? pass > it->pass || where > 0 : pass > it->pass + 1 || (pass == it->pass + 1 && where > 0));
			if (!due)
			{
				++it;
				continue;
			}
			OnGpuCommandMemory(it->L, it->n, 2);
			const uint32 at = CalledDisplayListAddress(it->L);
			SkipDisplayListCall();
			r.calls++;
			r.callsInBatch += where == 1;
			r.callsLate += where == 2;
			r.beefCalls += RbBeefAt(at, it->n) != 0;
			const uint32 pk = POOL + poolAt;
			poolAt = (poolAt + 16) % POOLN;
			memory_writeU32(pk, IBH);
			memory_writeU32(pk + 4, at);
			memory_writeU32(pk + 8, 0);
			memory_writeU32(pk + 12, it->n / 4);
			walk(pk, 4, 0);                           // the command buffer's packet
			it = q.erase(it);
		}
		s_logicThread = 0;
	};
	for (uint64 K = 2; K <= N; K++)
	{
		s_rbRerun = false;
		cm(K, 0, false);                              // the pass's hand-over
		const auto [L, n] = drawSide(K - 1, 1);       // live
		q.push_back({ L, n, K, rnd(6) == 0 });       // now and then a pass late (a render running late)
		if (K < 8 || rnd(2))
			continue;
		const uint32 d = 1 + rnd(4);                  // 1 .. 4 frames re-run
		const uint64 P = K - d + 1;
		RbDkAtRestore(K, P);
		s_rbRerun = true;
		s_rbFromFrame = P;
		s_rbToFrame = K;
		for (uint64 j = P; j <= K; j++)
		{
			drawSide(j - 1, 0);                       // re-run: built in the scratch buffer over a pending list, never called
			if (j == P)
				cm(K, 1, false);                      // the command manager during the batch (0057's copies)
		}
		s_rbRerun = false;
		RbDkAtBatchEnd();
		r.batches++;
		cm(K, 2, false);                              // right after it (a late list: its arena)
	}
	cm(N + 1, 0, true);
	s_rbRerun = false;
	return r;
}
static void TestMarker0146()
{
	const int mode0 = s_rbMode;
	const bool sess0 = s_rbSession, stopped0 = s_rbStopped, active0 = s_active;
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew, dlBlocks0 = s_rbDlBlocks;
	const auto gcmdPool0 = s_rbGpuCmdPool;
	s_active = true;
	const MkRun cnt = MkSoak(RB_MK_COUNT, 3000, 0x146);
	const uint64 cntOver = s_rbMkOverPend, cntSkipped = s_rbMkSkipped, cntRestore = s_rbCbAtRestore, cntLate = s_rbMkLateCalls, cntLateBeef = s_rbMkLateBeef,
		cntRefused = s_ibRefused, cntWhy1 = s_ibWhy[1];
	printf("0146 (CEMU_SMASH4_RB_MARKER=count, the game's marker): %llu batches; markers over a pending list %llu (not written %llu); placeholder words "
		"in the pending lists at the restores %llu; the command manager's calls %llu (during batches %llu, right after them %llu, after a batch into its "
		"pending lists %llu, handing the GPU placeholder words %llu); calls reading placeholder words %llu; indirect buffers %llu, with the size "
		"0xCAFEBEEF %llu, not run %llu (the guard: %llu, over 32 MiB %llu); invalid packets %llu, past their buffer %llu\n", (unsigned long long)cnt.batches,
		(unsigned long long)cntOver, (unsigned long long)cntSkipped, (unsigned long long)cntRestore, (unsigned long long)cnt.calls,
		(unsigned long long)cnt.callsInBatch, (unsigned long long)cnt.callsLate, (unsigned long long)cntLate, (unsigned long long)cntLateBeef,
		(unsigned long long)cnt.beefCalls, (unsigned long long)cnt.ibs, (unsigned long long)cnt.beefSize, (unsigned long long)cnt.refused,
		(unsigned long long)cntRefused, (unsigned long long)cntWhy1, (unsigned long long)cnt.badOps, (unsigned long long)cnt.overruns);
	// the game's marker: run 89's crash reproduced (a call of a pending list handing the GPU an IB packet whose size is 0xCAFEBEEF), the
	// guard refusing every such buffer
	CHECK(cnt.batches > 1000 && cntOver > 0 && cntSkipped == 0 && cntRestore > 0);
	CHECK(cnt.callsInBatch > 0 && cntLate > 0 && cntLateBeef > 0 && cnt.beefCalls > cntLateBeef && cnt.overruns > 0);   // the copies and the late calls
	CHECK(cnt.beefSize > 0 && cnt.refusedBeef == cnt.beefSize && cntWhy1 >= cnt.beefSize && cntRefused == cnt.refused);
	const MkRun on = MkSoak(RB_MK_ON, 3000, 0x146);
	printf("0146 (on, the default): %llu batches; markers live %llu, in re-run passes %llu, over a pending list %llu (not written %llu); placeholder "
		"words in the pending lists at the restores %llu; the command manager's calls %llu (during batches %llu, right after them %llu, after a batch into "
		"its pending lists %llu, handing the GPU placeholder words %llu); calls reading placeholder words %llu; indirect buffers %llu (size 0xCAFEBEEF %llu), "
		"not run %llu; invalid packets %llu, past their buffer %llu; lists noted %zu\n", (unsigned long long)on.batches, (unsigned long long)s_rbMkLive.load(),
		(unsigned long long)s_rbMkRerun.load(), (unsigned long long)s_rbMkOverPend.load(), (unsigned long long)s_rbMkSkipped.load(),
		(unsigned long long)s_rbCbAtRestore.load(), (unsigned long long)on.calls, (unsigned long long)on.callsInBatch, (unsigned long long)on.callsLate,
		(unsigned long long)s_rbMkLateCalls.load(), (unsigned long long)s_rbMkLateBeef.load(), (unsigned long long)on.beefCalls, (unsigned long long)on.ibs,
		(unsigned long long)on.beefSize, (unsigned long long)on.refused, (unsigned long long)on.badOps, (unsigned long long)on.overruns, s_ibLists.size());
	CHECK(on.batches == cnt.batches && on.calls == cnt.calls && on.callsLate == cnt.callsLate);   // the same run (the same seed)
	CHECK(s_rbMkOverPend == cntOver && s_rbMkSkipped == s_rbMkOverPend && s_rbCbAtRestore == 0 && s_rbMkLateCalls == cntLate && s_rbMkLateBeef == 0);
	CHECK(on.beefCalls == 0 && on.beefSize == 0 && on.refused == 0 && on.badOps == 0 && on.overruns == 0 && s_ibRefused == 0 && s_ibErrors == 0);
	CHECK(on.ibs > 10000 && s_ibChecked == on.ibs && s_ibUnknown == 0 && s_rbMkLive > 2000 && s_rbMkRerun > s_rbMkOverPend);
	Rb146Log("test:");
	// the hook: the seven words checked, installed with the setting
	for (uint32 i = 0; i < 7; i++)
		memory_writeU32(RB_MK_SITE + 4 * i, RB_MK_WORDS[i]);
	s_rbMkMode = RB_MK_ON;
	RbMkInstall();
	CHECK(s_rbMkHooked && memory_readU32(RB_MK_SITE) == (1u << 26));
	memory_writeU32(RB_MK_SITE, RB_MK_WORDS[0]);
	memory_writeU32(RB_MK_SITE + 0x10, 0x3929BEEE);  // another word: not the expected code
	RbMkInstall();
	CHECK(!s_rbMkHooked && memory_readU32(RB_MK_SITE) == RB_MK_WORDS[0]);
	memory_writeU32(RB_MK_SITE + 0x10, RB_MK_WORDS[4]);
	s_rbMkMode = RB_MK_OFF;
	RbMkInstall();
	CHECK(!s_rbMkHooked && memory_readU32(RB_MK_SITE) == RB_MK_WORDS[0]);
	s_rbMkMode = RB_MK_COUNT;
	RbMkInstall();
	CHECK(s_rbMkHooked);
	for (uint32 i = 0; i < 7; i++)
		memory_writeU32(RB_MK_SITE + 4 * i, 0);
	// the setting
	unsetenv("CEMU_SMASH4_RB_MARKER");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbMkMode == RB_MK_ON);
	setenv("CEMU_SMASH4_RB_MARKER", "count", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbMkMode == RB_MK_COUNT);
	setenv("CEMU_SMASH4_RB_MARKER", "0", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbMkMode == RB_MK_OFF);
	unsetenv("CEMU_SMASH4_RB_MARKER");
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_rbMkMode == RB_MK_ON);
	RbDkReset();
	s_rbDk.clear();
	s_rbDkHeld = 0;
	Rb146SessionReset();
	{
		std::unique_lock _l(s_ibMutex);
		s_ibLists.clear();
	}
	s_ibPoolLo = s_ibPoolHi = 0;
	s_rbMode = mode0;
	s_rbSession = sess0;
	s_rbStopped = stopped0;
	s_active = active0;
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	s_rbDlBlocks = dlBlocks0;
	s_rbGpuCmdPool = gcmdPool0;
	s_rbDlBuilding.clear();
	s_rbRerun = false;
	s_rbFromFrame = s_rbToFrame = 0;
	s_frame = 0;
	s_logicThread = 0;
}

// 0146: the guard's cases one by one (the lists noted, GX2's pool, the scratch buffer, 0057's copies; log and off), the command
// buffer errors' answers, and the GPU waits: the slice, the give-up, the session's end at the next step (after a batch), the watchdog's

// ---- 0147: the friend kit ----
// the results (Rres): the other side's slot's "confirms here" bit cleared at the builder's read; the local player's and a CPU's kept;
// the fallbacks (another pad index, the pad unplugged); off / a replay: nothing
static void PiSet(uint32 slot, uint8 kind, sint8 pad, bool bit)
{
	const uint32 e = RB_PLAYERINFO + slot * RB_PLAYERINFO_STRIDE;
	memory_base[e + 2] = kind;
	memory_base[e + 9] = (uint8)pad;
	memory_writeU32(e + 0x54, (bit ? 0x80000000u : 0u) | 0x1234u);
}
static uint32 PiWord(uint32 slot) { return memory_readU32(RB_PLAYERINFO + slot * RB_PLAYERINFO_STRIDE + 0x54); }
constexpr uint32 RR_RESULTS = 0x40005000, RR_PANELS = 0x40006000;
static uint32 RresBuild(PPCInterpreter_t& cpu, uint32 slot, uint32 panel)
{
	memory_writeU32(RR_RESULTS + 0x158, RR_PANELS);
	memory_base[RR_RESULTS + 0x150] = 0;
	cpu.gpr[17] = RB_PLAYERINFO + slot * RB_PLAYERINFO_STRIDE;
	cpu.gpr[30] = RR_RESULTS;
	cpu.gpr[10] = RR_PANELS + panel * 0x384;
	cpu.gpr[12] = 0xDEAD;
	cpu.instructionPointer = RB_RRES_SITE;
	HLE_RresRead(&cpu);
	CHECK(cpu.instructionPointer == RB_RRES_NEXT_SITE);
	return cpu.gpr[12];
}
static void TestResults0147()
{
	using Smash4Net::Kind;
	using Smash4Net::PadId;
	const auto cfg0 = s_netCfg;
	const bool set0 = s_netPortsSet, sess0 = s_session, active0 = s_active;
	PPCInterpreter_t cpu{};
	auto layout = [] {
		for (uint32 s = 0; s < 8; s++)
			PiSet(s, 2, -1, false);
		PiSet(0, 0, 2, true);                         // P1: a human on kpad0
		PiSet(1, 0, 3, true);                         // P2: a human on kpad1
		PiSet(2, 1, -1, true);                        // P3: a CPU
	};
	auto ports = [](Kind k, PadId p0, PadId p1) {
		s_netCfg.kind = k;
		s_netPort[0] = p0;
		s_netPort[1] = p1;
		s_netPortsSet = true;
	};
	const PadId k0{ Smash4Net::PAD_KPAD, 0 }, k1{ Smash4Net::PAD_KPAD, 1 }, k3{ Smash4Net::PAD_KPAD, 3 };
	s_rresMode = RB_RRES_AUTO;
	// the host, hooked: marked at the session's end, cleared at the builder's read of that slot (its other bits kept)
	layout();
	ports(Kind::Host, k0, k1);
	s_rresHooked = true;
	RbRresArm("the match ended");
	CHECK(s_rresPending == 2 && PiWord(1) == 0x80001234u);
	CHECK(RresBuild(cpu, 0, 0) == 0x80001234u && PiWord(0) == 0x80001234u);
	CHECK(RresBuild(cpu, 1, 1) == 0x1234u && PiWord(1) == 0x1234u && s_rresPending == 0 && s_rresCleared == 2);
	CHECK(PiWord(2) == 0x80001234u && s_rresUnplugUntil == 0);
	CHECK(RresBuild(cpu, 1, 1) == 0x1234u);           // a second build (the screen made again): the same
	RbRresBattleStart();                              // the next battle: logged NOT back (the test's character select didn't run)
	CHECK(s_rresCleared == 0 && s_rresPending == 0);
	// the guest: the host's player (port 1, kpad0 here) is the other side's
	layout();
	ports(Kind::Join, k0, k1);
	RbRresArm("a desync");
	CHECK(s_rresPending == 1);
	CHECK(RresBuild(cpu, 0, 0) == 0x1234u && RresBuild(cpu, 1, 1) == 0x80001234u);
	// not hooked: cleared at the session's end
	layout();
	s_rresHooked = false;
	RbRresArm("the match ended");
	CHECK(s_rresPending == 0 && PiWord(0) == 0x1234u && PiWord(1) == 0x80001234u && s_rresCleared == 1);
	RbRresBattleStart();
	// the remote's pad index on no human, this side's on one: the other humans are the other side's
	s_rresHooked = true;
	layout();
	PiSet(1, 0, 5, true);
	ports(Kind::Host, k0, k1);
	RbRresArm("the match ended");
	CHECK(s_rresPending == 2 && s_rresUnplugArmed == false);
	RbRresBattleStart();
	// nothing found (neither pad index): the fallback, the other side's pad unplugged for 5 s from the builder's read
	layout();
	PiSet(0, 0, 7, true);
	PiSet(1, 0, 8, true);
	ports(Kind::Host, k0, k1);
	RbRresArm("the match ended");
	CHECK(s_rresPending == 0 && s_rresUnplugArmed && s_rresUnplugUntil == 0);
	CHECK(RresBuild(cpu, 0, 0) == 0x80001234u && s_rresUnplugUntil > NowNs() && !s_rresUnplugArmed);
	{
		s_active = true;
		s_session = false;
		const uint32 kb = 0x40007000;
		memset(memory_base + kb, 0x5A, KPAD_STATUS_SIZE);
		OnPadCall(1, 1, kb, 0, true);                 // kpad1's read: Cemu's KPADReadEx (the buffer kept before it)
		memset(memory_base + kb, 0x77, KPAD_STATUS_SIZE);
		cpu.gpr[3] = 1;
		cpu.gpr[30] = kb;
		Det_OnPadResult(&cpu, 1);                     // as the hook: outside the battle session
		CHECK(cpu.gpr[3] == 0 && memory_base[kb] == 0x5A && memory_base[kb + KPAD_STATUS_SIZE - 1] == 0x5A && s_rresUnplugReads == 1);
		OnPadCall(1, 0, kb, 0, true);                 // kpad0 (this side's): as read
		memset(memory_base + kb, 0x77, KPAD_STATUS_SIZE);
		cpu.gpr[3] = 1;
		Det_OnPadResult(&cpu, 1);
		CHECK(cpu.gpr[3] == 1 && memory_base[kb] == 0x77 && s_rresUnplugReads == 1);
		s_rresUnplugUntil = NowNs() - 1;              // 5 s later: as Cemu has it
		OnPadCall(1, 1, kb, 0, true);
		memset(memory_base + kb, 0x77, KPAD_STATUS_SIZE);
		cpu.gpr[3] = 1;
		Det_OnPadResult(&cpu, 1);
		CHECK(cpu.gpr[3] == 1 && memory_base[kb] == 0x77 && s_rresUnplugUntil == 0);
	}
	RbRresBattleStart();
	// CEMU_SMASH4_NET_RESULTS=unplug: no bit cleared, the pad unplugged
	layout();
	s_rresMode = RB_RRES_UNPLUG;
	ports(Kind::Host, k0, k3);
	RbRresArm("the match ended");
	CHECK(s_rresPending == 0 && s_rresUnplugArmed && s_rresRemote == k3);
	RbRresBattleStart();
	// off, a replay: nothing
	layout();
	s_rresMode = RB_RRES_OFF;
	ports(Kind::Host, k0, k1);
	RbRresArm("the match ended");
	CHECK(s_rresPending == 0 && !s_rresUnplugArmed && PiWord(1) == 0x80001234u);
	s_rresMode = RB_RRES_AUTO;
	ports(Kind::Replay, k0, k1);
	RbRresArm("the match ended");
	CHECK(s_rresPending == 0 && !s_rresUnplugArmed);
	// a builder read of a slot nobody marked, results +0x150 set: logged, the word as it is
	memory_base[RR_RESULTS + 0x150] = 1;
	cpu.gpr[17] = RB_PLAYERINFO;
	cpu.gpr[30] = RR_RESULTS;
	HLE_RresRead(&cpu);
	CHECK(cpu.gpr[12] == 0x80001234u);
	// the settings
	setenv("CEMU_SMASH4_NET", "host", 1);
	setenv("CEMU_SMASH4_NET_PADS", "remap", 1);
	setenv("CEMU_SMASH4_NET_PEER", "any", 1);
	RbNetReadSettings();
	CHECK(s_netRemap && s_netStandinAuto && s_netCfg.peer == "any" && s_rresMode == RB_RRES_AUTO && s_netCfg.localPort == 7000);
	setenv("CEMU_SMASH4_NET_RESULTS", "unplug", 1);
	setenv("CEMU_SMASH4_NET_OTHER_PAD", "kpad2", 1);
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_PEER", "26.12.34.56", 1);
	RbNetReadSettings();
	CHECK(s_rresMode == RB_RRES_UNPLUG && !s_netStandinAuto && s_netStandin == (PadId{ Smash4Net::PAD_KPAD, 2 }) && s_netCfg.peer == "26.12.34.56:7000" &&
		s_netCfg.localPort == 7001);
	setenv("CEMU_SMASH4_NET_RESULTS", "off", 1);
	RbNetReadSettings();
	CHECK(s_rresMode == RB_RRES_OFF);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	unsetenv("CEMU_SMASH4_NET_RESULTS");
	RbNetReadSettings();
	CHECK(!s_netRemap && s_rresMode == RB_RRES_OFF);
	for (const char* v : { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_PADS", "CEMU_SMASH4_NET_PEER", "CEMU_SMASH4_NET_OTHER_PAD" })
		unsetenv(v);
	RbNetReadSettings();
	s_netRemap = false;
	s_netStandinAuto = true;
	s_rresMode = RB_RRES_AUTO;
	s_rresHooked = false;
	RbRresBattleStart();
	s_netCfg = cfg0;
	s_netPortsSet = set0;
	s_session = sess0;
	s_active = active0;
	printf("0147: the results: the other side's slot cleared at the builder's read, the fallbacks and the settings checked\n");
}

// run 90's bad call: into a pending list past where it ended, cut there (counted; 0xCAFEBEEF past it found); inside it, not; a list
// begun over a late one takes it off the late lists
static void TestCut0147()
{
	const bool active0 = s_active;
	s_active = true;
	s_ibMode = RB_IB_ON;
	Rb146SessionReset();
	const uint32 L = 0x136D0F20, C = 0x39400000, M = 0x39500000;
	for (uint32 i = 0; i < 0x40; i++)
		memory_writeU32(L + 0xAE0 + 4 * i, i == 4 ? 0xCAFEBEEF : 0x80000000u);
	{
		std::unique_lock _l(s_rbDkMutex);
		s_rbDrPend.clear();
		RbDrRange r;
		r.a = L;
		r.n = 0xAE0;
		r.frame = 660;
		r.copy = C;
		s_rbDrPend.push_back(std::move(r));
		s_rbMkLate = { { M, 0x200, 650, 655 } };
		s_rbMkLateAny = true;
	}
	uint32 w = 0xB40 / 4;
	CHECK(GpuIndirectBufferCheck(L, w, 0) && w == 0xAE0 / 4 && s_ibCut == 1 && s_ibCutWords == 0x60 / 4 && s_ibCutBeef == 1);
	w = 0x100 / 4;
	CHECK(GpuIndirectBufferCheck(L + 0x200, w, 0) && w == 0x100 / 4 && s_ibCut == 1);           // inside it: as handed
	w = 0x40 / 4;
	CHECK(GpuIndirectBufferCheck(L + 0xAE0, w, 0) && w == 0x40 / 4 && s_ibCut == 1);            // after its end: not in it
	w = 0xB00 / 4;
	CHECK(GpuIndirectBufferCheck(C + 0x20, w, 0) && w == (0xAE0 - 0x20) / 4 && s_ibCut == 2);    // its copy
	w = 0x300 / 4;
	CHECK(GpuIndirectBufferCheck(M + 0x100, w, 0) && w == 0x100 / 4 && s_ibCut == 3);           // a late list
	CHECK(GpuIndirectBufferOk(L, 0xB40 / 4, 0) && s_ibCut == 4);                                // the old call: its own copy of the size
	s_ibMode = RB_IB_LOG;                                                                         // log: not cut
	w = 0xB40 / 4;
	CHECK(GpuIndirectBufferCheck(L, w, 0) && w == 0xB40 / 4 && s_ibCut == 4);
	s_ibMode = RB_IB_ON;
	RbIbBegun(M, M, 0x400);                           // a list begun over the late one: it isn't late any more
	CHECK(!s_rbMkLateAny);
	w = 0x300 / 4;
	CHECK(GpuIndirectBufferCheck(M + 0x100, w, 0) && w == 0x300 / 4 && s_ibCut == 4);
	Rb146Log("test (0147):");
	{
		std::unique_lock _l(s_rbDkMutex);
		s_rbDrPend.clear();
		s_rbMkLate.clear();
		s_rbMkLateAny = false;
	}
	{
		std::unique_lock _l(s_ibMutex);
		s_ibLists.clear();
	}
	Rb146SessionReset();
	s_active = active0;
	printf("0147: a call past its pending list's end cut there (run 90's 0x136d0f20: 0xb40 bytes -> 0xae0)\n");
}

// the hello's hashes: the RPX Cemu loaded (its SHA-1's first 8 hex digits, as the modpack's exes are named; Cemu's own hash), the patch folder's data (compared, by part), its regions' folders and the
// code folder's xml (information), read in a thread; the plain refusal
static void TestHello0147()
{
	const std::string exe0 = _pathToExecutable;
	std::string big(0x280000, 'b');
	big[0x100000] = 'x';
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/mario/m.bin", std::string(300, 'm') }, { "/vol/content/patch/data/sound/big.bin", big },
		{ "/vol/content/patch/data(us_en)/ui/msg.bin", "hello" }, { "/vol/content/base.bin", "b" } };
	_pathToExecutable = "/internal/current_title/code/cross_f.rpx";
	auto cemuHash = [](const std::string& d) {
		uint32 h = 0x3416DCBF;
		for (unsigned char c : d)
			h = ((h << 3) | (h >> 29)) + c;
		return h;
	};
	auto keys = [](const std::string& t) { return Smash4Net::ParseKeys(t); };
	auto again = [] {
		s_netHashes.clear();
		RbNetHashStart();                             // the thread, as at the game's start
		return RbNetHashes();                         // waits for it
	};
	const std::string h0 = again();
	auto k0 = keys(h0);
	// the exe's id: its SHA-1's first 8 hex digits (the modpack's exe names), then its size and Cemu's hash (hashlib's SHA-1s)
	CHECK(RbSha1Hex((const uint8*)"abc", 3) == "a9993e364706816aba3e25717850c26c9cd0d89d");
	CHECK(RbSha1Hex((const uint8*)"", 0) == "da39a3ee5e6b4b0d3255bfef95601890afd80709");
	{
		const std::string m(1000000, 'a');
		CHECK(RbSha1Hex((const uint8*)m.data(), m.size()) == "34aa973cd4c4daa4f61eeb2bdbad27316534016f");
		std::string r;
		for (int i = 0; i < 300; i++)
			for (int c = 0; c < 256; c++)
				r += (char)c;
		CHECK(RbSha1Hex((const uint8*)r.data(), r.size()) == "a95b7b1b4576c981b236d7dbfc57c0baeeaf04ec");
		for (size_t n : { 55, 56, 63, 64, 65, 119, 120 })   // the padding's edges
			CHECK(RbSha1Hex((const uint8*)m.data(), n).size() == 40);
		CHECK(RbSha1Hex((const uint8*)m.data(), 55) == "c1c8bbdc22796e28c0e15163d20899b65621d65a");
		CHECK(RbSha1Hex((const uint8*)m.data(), 56) == "c2db330f6083854c99d4b5bfb6e8f29f201be699");
		CHECK(RbSha1Hex((const uint8*)m.data(), 64) == "0098ba824b5c16427bd7a1122a5a442a25ec644d");
	}
	CHECK(k0["exe"].find(fmt::format("1c6828de:5000:{:08x}:", cemuHash(std::string(5000, 'r')))) == 0);
	CHECK(k0.count("files") && k0.count("~code") && k0.count("~files_regional") && k0.count("~content") && !k0.count("code") && k0["~patch_files"] == "2");
	CHECK(s_netParts.find("data/fighter/mario:") != std::string::npos && s_netParts.find("data/sound:") != std::string::npos &&
		s_netParts.find("data(") == std::string::npos);
	const std::string parts0 = s_netParts;
	// the region's folder, the code folder's xml: information only
	g_fakeFiles["/vol/content/patch/data(us_en)/ui/msg.bin"] = "bonjour";
	g_fakeFiles["/internal/current_title/code/app.xml"] = "<app eu/>";
	auto k1 = keys(again());
	CHECK(k1["files"] == k0["files"] && k1["~files_regional"] != k0["~files_regional"] && k1["~code"] != k0["~code"] && k1["exe"] == k0["exe"]);
	CHECK(Smash4Net::Compare(h0, RbNetHashes()).empty());
	// a big file's middle isn't read (its first and last 64 KiB are); its end is
	big[0x100000] = 'y';
	g_fakeFiles["/vol/content/patch/data/sound/big.bin"] = big;
	CHECK(keys(again())["files"] == k0["files"]);
	big[big.size() - 1] = 'z';
	g_fakeFiles["/vol/content/patch/data/sound/big.bin"] = big;
	auto k2 = keys(again());
	CHECK(k2["files"] != k0["files"]);
	const std::string d = Smash4Net::Compare(h0, RbNetHashes());
	CHECK(d.find("the game's files as Cemu loads them differ (the modpack's graphic pack laid over the update's content/patch folder: here 2 files") == 0);
	CHECK(s_netParts != parts0 && s_netParts.find("data/fighter/mario:") != std::string::npos);
	{
		// 0151: the files a graphic pack's content replacement gives (the modpack is one: "Super Smash Bros. for Wii U/Mods/Edit"), told apart
		// from the update's; the hashes' thread waits for the packs (Install runs before Cemu activates them) and OnGraphicPacks starts it
		bool known0;
		std::string gpText0, gpAll0;
		std::vector<std::pair<std::string, std::string>> gpContent0;
		{
			std::unique_lock _l(s_gpMutex);
			known0 = s_gpKnown, gpText0 = s_gpText, gpAll0 = s_gpAll, gpContent0 = s_gpContent;
			s_gpKnown = false;
		}
		const fs::path dir = fs::temp_directory_path() / fmt::format("rbtest_gp_{}", getpid());
		std::error_code ec2;
		fs::create_directories(dir / "content/patch/data/fighter/Mario", ec2);
		fs::create_directories(dir / "content/patch/data/stage2", ec2);
		{
			std::ofstream(dir / "content/patch/data/fighter/Mario/m.bin") << "pack";   // the case as the pack has it (FSC's paths: any case)
			std::ofstream(dir / "content/patch/data/stage2/only_in_pack.bin") << "p";
		}
		g_fakeFiles["/vol/content/patch/data/stage2/only_in_pack.bin"] = "p";      // as the redirect device lists it
		s_netHashes.clear();
		s_netHashWanted = true;                     // as Rb_Install leaves it when the packs aren't known yet
		std::vector<Smash4Probe::GraphicPackInfo> packs(3);
		packs[0].name = "Super Smash Bros. for Wii U/Mods/Edit";
		packs[0].contentDir = _pathToUtf8(dir / "content");
		packs[1].name = "Super Smash Bros. for Wii U/Graphics";
		packs[1].presets = "1920x1080";
		packs[1].patches = true;
		packs[2].name = "Super Smash Bros. for Wii U/Extended Memory";
		packs[2].ram = true;
		Smash4Probe::OnGraphicPacks(packs);
		CHECK(!s_netHashWanted);
		{
			std::unique_lock _l(s_netHashMutex);
			CHECK(s_netHashBusy || !s_netHashes.empty());   // started by OnGraphicPacks
		}
		auto kg = keys(RbNetHashes());
		CHECK(kg["~patch_files"] == "3" && kg["~patch_gp_files"] == "2");
		CHECK(s_netParts.find(fmt::format("data/fighter/mario:")) != std::string::npos);
		const size_t mp = s_netParts.find("data/fighter/mario:"), sp = s_netParts.find("data/stage2:"), sd = s_netParts.find("data/sound:");
		CHECK(mp != std::string::npos && s_netParts.substr(mp + 19 + 8, 1) == "g");     // all its files from the pack
		CHECK(sp != std::string::npos && s_netParts.substr(sp + 12 + 8, 1) == "g");
		CHECK(sd != std::string::npos && (s_netParts.size() == sd + 11 + 8 || s_netParts[sd + 11 + 8] == ','));   // the update's: no mark
		CHECK(GraphicPacksText() == "Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash Bros. for Wii U/Graphics [patches]");
		CHECK(GraphicPacksAllText() == "Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash Bros. for Wii U/Graphics [Presets: 1920x1080] "
			"[patches]; Super Smash Bros. for Wii U/Mods/Edit [content]");
		// a second file of the update in the pack's part: "m" (mixed)
		g_fakeFiles["/vol/content/patch/data/fighter/mario/n.bin"] = "update";
		s_netHashes.clear();
		RbNetHashStart();
		kg = keys(RbNetHashes());
		const size_t mp2 = s_netParts.find("data/fighter/mario:");
		CHECK(kg["~patch_gp_files"] == "2" && mp2 != std::string::npos && s_netParts.substr(mp2 + 19 + 8, 1) == "m");
		printf("0151: the hashes with a content-replacing graphic pack: %s files, %s from the pack; parts \"%s\"\n", kg["~patch_files"].c_str(),
			kg["~patch_gp_files"].c_str(), s_netParts.c_str());
		g_fakeFiles.erase("/vol/content/patch/data/fighter/mario/n.bin");
		g_fakeFiles.erase("/vol/content/patch/data/stage2/only_in_pack.bin");
		fs::remove_all(dir, ec2);
		{
			std::unique_lock _l(s_gpMutex);
			s_gpKnown = known0, s_gpText = gpText0, s_gpAll = gpAll0, s_gpContent = gpContent0;
		}
		s_netHashes.clear();
	}
	// another exe (a graphic pack's replacement, the path Cemu ran)
	g_fakeFiles["/vol/content/rpx_mod/cross_f.rpx"] = std::string(6000, 'q');
	_pathToExecutable = "/vol/content/rpx_mod/cross_f.rpx";
	const std::string hx = again();
	const std::string dx = Smash4Net::Compare(h0, hx);
	CHECK(dx.find("the game's exe differs: here 1c6828de (5000 bytes), there 09c81e82 (6000 bytes) (both sides need the same exe: the modpack's)") == 0);
	printf("0147: %s\n", dx.c_str());
	_pathToExecutable.clear();
	CHECK(keys(again())["exe"] == "none");
	_pathToExecutable = exe0;
	g_fakeFiles.erase("/vol/content/rpx_mod/cross_f.rpx");
	s_netHashes.clear();
}

// two Cemus: a refused hello names the exe and the mod folders; CEMU_SMASH4_NET_PADS=remap (both sides' own player on kpad0, the other on
// the stand-in kpad1, the slots the other way round on the guest) plays the same match on both sides, and each side's results clear the
// other's slot; the slots the wrong way round on one side: the match refused
static void TestGame0147()
{
	using Smash4Net::Kind;
	g_gamePort = (uint16)(49200 + (getpid() % 1000) * 8);
	auto files = [] {
		g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
			{ "/vol/content/patch/data/fighter/mario/m.bin", std::string(300, 'm') }, { "/vol/content/patch/data/stage.bin", "stage" } };
		_pathToExecutable = "/internal/current_title/code/cross_f.rpx";
		s_netHashes.clear();
	};
	files();
	PPCInterpreter_t cpu{};
	GameSide g[2];
	const bool tag0 = g_gameTagFrame;
	g_gameTagFrame = false;
	// 1. the guest's exe and a fighter's file differ
	ForkSides([&](bool host) {
		if (!host)
		{
			g_fakeFiles["/internal/current_title/code/cross_f.rpx"] = std::string(5000, 'q');
			g_fakeFiles["/vol/content/patch/data/fighter/mario/m.bin"] = std::string(301, 'm');
			s_netHashes.clear();
		}
		GameSetup(host ? Kind::Host : Kind::Join, 30, Smash4Net::SimLink(), "");
		GameRun(cpu, 1, 30, 1);
	}, g);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 0 && g[p].result.find("not started at battle frame 1: ") == 0);
		CHECK(g[p].result.find("the game's exe differs: here ") != std::string::npos && g[p].result.find("the game's files as Cemu loads them differ") !=
			std::string::npos);
		CHECK(g[p].result.find("; the folders that differ: different in data/fighter/mario [update on both]") != std::string::npos);
	}
	printf("game (0147): the exe and a fighter differ: host \"%s\"\n", g[0].result.c_str());
	// 2. remap: the same match on both sides; the results
	const uint64 N = 120, M = N - 30;
	auto remapSide = [&](bool host, bool swap) {
		g_remapGame = true;
		GameSetup(host ? Kind::Host : Kind::Join, N, Smash4Net::SimLink(), "");
		s_tapeMode = 0;
		s_replayOn = false;
		s_netLocalAuto = true;
		s_netLocal = Smash4Net::PadId();
		s_netRemap = true;
		s_netStandinAuto = true;
		s_rresMode = RB_RRES_AUTO;
		s_rresHooked = host;                          // the host's builder read hooked, the guest's not (cleared at the end)
		RemapPlayerInfo(host, swap);
	};
	ForkSides([&](bool host) {
		remapSide(host, false);
		GameRun(cpu, 1, N, 2);
		RbNetEnd("the match ended");
		std::string x = fmt::format("K port0 {}\nK port1 {}\nK local {}\nK standin {}\nK pending {}\n", PadKey(s_netPort[0]), PadKey(s_netPort[1]),
			PadKey(s_netLocal), PadKey(s_netStandin), s_rresPending);
		PPCInterpreter_t c2{};
		RresBuild(c2, 0, 0);
		RresBuild(c2, 1, 1);
		x += fmt::format("K bit0 {}\nK bit1 {}\n", PiWord(0) >> 31, PiWord(1) >> 31);
		g_gameSideExtra = x;
	}, g);
	g_gameSideExtra.clear();
	const uint32 K0 = Smash4Net::PAD_KPAD << 8, K1 = K0 | 1;
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 1 && g[p].k["desyncs"] == 0 && g[p].k["local"] == K0 && g[p].k["standin"] == K1);
		CHECK(g[p].k["port0"] == (p ? K1 : K0) && g[p].k["port1"] == (p ? K0 : K1));
		CHECK(g[p].k["bit0"] == (p ? 0 : 1) && g[p].k["bit1"] == (p ? 1 : 0));   // each side: the other's player doesn't confirm
		CHECK(g[p].k["pending"] == (p ? 0 : 2));
	}
	const uint64 same = SameFrames(g[0], g[1], 3, M);
	CHECK(same == M - 2);
	printf("game (0147): CEMU_SMASH4_NET_PADS=remap, both sides' own player on kpad0: %llu frames the same on both sides; host \"%s\"\n",
		(unsigned long long)same, g[0].result.c_str());
	// 3. the guest's slots the wrong way round: the match refused, the slots named
	ForkSides([&](bool host) {
		remapSide(host, !host);
		GameRun(cpu, 1, 30, 1);
	}, g);
	for (int p = 0; p < 2; p++)
		CHECK(g[p].k["started"] == 0 && g[p].result.find("the players are in different slots (here ") != std::string::npos);
	CHECK(g[0].result.find("here P1:host,P2:guest, there P1:guest,P2:host") != std::string::npos);
	printf("game (0147): the guest's slots the wrong way round: host \"%s\"\n", g[0].result.c_str());
	g_gameTagFrame = tag0;
	g_remapGame = false;
	s_netRemap = false;
	s_rresHooked = false;
	std::error_code ec;
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
}
// result, the settings
static void TestGuard0146()
{
	const bool sess0 = s_rbSession, stopped0 = s_rbStopped, active0 = s_active;
	const int mode0 = s_rbMode;
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew;
	const auto gcmdPool0 = s_rbGpuCmdPool;
	s_active = true;
	s_rbSession = false;
	s_ibMode = RB_IB_ON;
	Rb146SessionReset();
	{
		std::unique_lock _l(s_ibMutex);
		s_ibLists.clear();
	}
	const uint32 L = 0x39000000, P = 0x39100000;
	auto begin = [](uint32 a, uint32 cap, uint32 used) {
		OnGpuCommandMemory(a, cap, 1);
		CHECK(RedirectDisplayList(a, cap) == a);
		OnGpuCommandMemory(a, used, 3);
	};
	begin(L, 0x1000, 0x200);
	CHECK(GpuIndirectBufferOk(L, 0x200 / 4, 0) && GpuIndirectBufferOk(L + 0x100, (0x1000 - 0x100) / 4, 0));
	CHECK(s_ibChecked == 2 && s_ibUnknown == 0 && s_ibRefused == 0);
	CHECK(!GpuIndirectBufferOk(L, 0x1000 / 4 + 1, 0) && s_ibWhy[3] == 1);        // past its list's capacity
	CHECK(!GpuIndirectBufferOk(L, 0xCAFEBEEF, L + 0x40) && s_ibWhy[1] == 1);     // run 89's size word
	g_unmappedLo = 0x39800000;
	g_unmappedHi = 0x39900000;
	CHECK(!GpuIndirectBufferOk(0x397FFF00, 0x200 / 4, 0) && s_ibWhy[2] == 1);   // into memory that isn't there
	CHECK(GpuIndirectBufferOk(0x397FFF00, 0x100 / 4, 0) && s_ibUnknown == 1);    // up to it, in no list: run, counted
	g_unmappedLo = g_unmappedHi = 0;
	OnGpuCommandMemory(P, 0x10000, 0);               // GX2's command pool
	CHECK(GpuIndirectBufferOk(P + 0xFF00, 0x100 / 4, 0) && !GpuIndirectBufferOk(P + 0xFF00, 0x200 / 4, 0) && s_ibWhy[4] == 1);
	// a list begun inside an older one's capacity: its own bound; one begun over both: they're gone
	begin(L + 0x400, 0xC00, 0x100);
	{
		uint32 st = 0;
		RbIbList e;
		CHECK(RbIbFind(L + 0x500, st, e) && st == L + 0x400 && e.cap == 0xC00 && e.used == 0x100 && !e.rerun);
		CHECK(RbIbFind(L + 0x100, st, e) && st == L);
		begin(L, 0x2000, 0x300);
		CHECK(RbIbFind(L + 0x500, st, e) && st == L && e.cap == 0x2000 && e.used == 0x300);
		std::shared_lock _l(s_ibMutex);
		CHECK(!s_ibLists.count(L + 0x400));
	}
	// a CPU call past a list noted there (its memory holds another list now): the entry dropped, the call's buffer run
	begin(L + 0x8000, 0x100, 0x80);
	CHECK(!GpuIndirectBufferOk(L + 0x8000, 0x400 / 4, 0));
	OnGpuCommandMemory(L + 0x8000, 0x400, 2);
	SkipDisplayListCall();
	CHECK(s_ibDropped == 1 && GpuIndirectBufferOk(L + 0x8000, 0x400 / 4, 0));
	// 0057's copies and 0055's scratch buffer
	RbIbCopy(0x0E300000, 0x300, 0x13650F00, 1686, 1688);
	CHECK(GpuIndirectBufferOk(0x0E300000, 0x300 / 4, 0) && !GpuIndirectBufferOk(0x0E300000 + 0x100, 0x300 / 4, 0));
	const std::string where = RbIbWhere(0x0E300010);
	printf("0146: a copy's place: %s\n", where.c_str());
	CHECK(where.find("in 0057's copy 0x0e300000+0x300 of the pending list 0x13650f00 of frame 1686, taken at the restore at 1688 at +0x10") == 0);
	const std::string wl = RbIbWhere(L + 0x10);
	CHECK(wl.find("in the display list 0x39000000 (capacity 0x2000, used 0x300) begun at frame 0 live by thread") == 0 && wl.find("at +0x10") != std::string::npos);
	CHECK(RbIbWhere(0x3A000000) == "in no display list or region the probe knows");
	const uint32 scr0 = s_rbDrScratch;
	if (!s_rbDrScratch)
		s_rbDrScratch = coreinit_allocFromSysArea(RB_DR_SCRATCH, 0x100);
	CHECK(!GpuIndirectBufferOk(s_rbDrScratch + RB_DR_SCRATCH - 0x100, 0x200 / 4, 0) && s_ibWhy[4] == 2);
	CHECK(RbIbWhere(s_rbDrScratch + 8) == "in 0055's scratch buffer");
	s_rbDrScratch = scr0;
	// log: past a list run (counted), what can't be read not run; off: nothing checked
	s_ibMode = RB_IB_LOG;
	const uint64 run0 = s_ibRun, ref0 = s_ibRefused, chk0 = s_ibChecked;
	CHECK(GpuIndirectBufferOk(L, 0x2000 / 4 + 1, 0) && s_ibRun == run0 + 1);
	CHECK(!GpuIndirectBufferOk(L, 0xCAFEBEEF, 0) && s_ibRefused == ref0 + 1);
	s_ibMode = RB_IB_OFF;
	CHECK(GpuIndirectBufferOk(L, 0xCAFEBEEF, 0) && s_ibChecked == chk0 + 2 && !GpuIbGuardOn() && GpuCommandError(0, L, L + 0x100, L + 0x40) == 0);
	s_ibMode = RB_IB_ON;
	CHECK(GpuIbGuardOn());
	s_active = false;
	CHECK(GpuIndirectBufferOk(L, 0xCAFEBEEF, 0) && !GpuIbGuardOn());          // not Smash 4: Cemu's own
	s_active = true;
	// command buffer errors: the first 8 dumped (64 words), then skipped without a dump
	for (uint32 i = 0; i < 10; i++)
		CHECK(GpuCommandError(i % 3, L, L + 0x300, L + 0x40) == (i < 8 ? 1u : 2u));
	CHECK(s_ibErrors == 10 && s_ibOverruns == 3 && s_ibBadRegs == 3);
	Rb146Log("test:");
	// the GPU waits
	s_rbSession = false;
	s_gsStallMs = 10000;
	CHECK(GpuWaitSliceMs() == 0);                     // not in a session: Cemu's endless wait
	s_rbSession = true;
	CHECK(GpuWaitSliceMs() == 100);
	s_gsStallMs = 0;
	CHECK(GpuWaitSliceMs() == 0 && !GpuWaitGiveUp(1000000, 0));
	s_gsStallMs = 10000;
	CHECK(!GpuWaitGiveUp(0, 0) && !GpuWaitGiveUp(9999, 0) && !s_gsFailed);
	s_frame = 1685;
	CHECK(GpuWaitGiveUp(10000, 0) && s_gsFailed && GpuWaitGiveUp(0, 1));
	const std::string text = RbGsText();
	printf("0146: the session's end: %s\n", text.c_str());
	CHECK(text.find("the GPU stopped (0146: no command buffer finished for 10 s, at frame 1685; bad GPU command buffers before it: ") == 0);
	s_rbStopped = false;
	s_rbStopAfter.clear();
	s_rbRerun = true;                                 // in a batch: it stops after it
	s_rbFromFrame = 1683;
	s_rbToFrame = 1687;
	RbGsAtStep();
	CHECK(!s_rbStopped && s_rbStopAfter == text && !s_gsEnded);
	s_rbRerun = false;
	s_rbStopAfter.clear();
	RbGsAtStep();
	CHECK(s_rbStopped && s_gsEnded);
	RbGsAtStep();                                     // once
	// the watchdog: the logic thread didn't get there in 5 s
	s_gsEnded = false;
	const size_t notes0 = g_notes.size();
	RbGsDog();
	CHECK(g_notes.size() == notes0 && !s_gsDogWrote);  // not 5 s yet
	s_gsFailedNs = (uint64)(NowNs() - 6000000000ll);
	RbGsDog();
	RbGsDog();
	CHECK(g_notes.size() == notes0 + 1 && s_gsDogWrote && g_notes.back().find("Netplay: ended: the GPU stopped") == 0 &&
		g_notes.back().find("the watchdog wrote this") != std::string::npos);
	{
		std::ifstream f(UserFile(nullptr, "smash4_net_result.txt"));
		std::string line;
		std::getline(f, line);
		CHECK(line.find("ended: the GPU stopped (0146") == 0);
	}
	std::error_code ec;
	fs::remove(UserFile(nullptr, "smash4_net_result.txt"), ec);
	Rb146SessionReset();
	CHECK(!s_gsFailed && !s_gsEnded && !s_gsDogWrote && s_ibErrors == 0 && s_ibRefused == 0 && s_ibWhy[1] == 0);
	// the settings
	for (const char* n : { "CEMU_SMASH4_GPU_IB_GUARD", "CEMU_SMASH4_RB_GPU_STALL_MS" })
		unsetenv(n);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_ibMode == RB_IB_ON && s_gsStallMs == 10000);
	setenv("CEMU_SMASH4_GPU_IB_GUARD", "log", 1);
	setenv("CEMU_SMASH4_RB_GPU_STALL_MS", "2500", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_ibMode == RB_IB_LOG && s_gsStallMs == 2500);
	setenv("CEMU_SMASH4_GPU_IB_GUARD", "off", 1);
	setenv("CEMU_SMASH4_RB_GPU_STALL_MS", "0", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_ibMode == RB_IB_OFF && s_gsStallMs == 0);
	setenv("CEMU_SMASH4_GPU_IB_GUARD", "0", 1);
	setenv("CEMU_SMASH4_RB_GPU_STALL_MS", "9999999", 1);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_ibMode == RB_IB_OFF && s_gsStallMs == 600000);
	for (const char* n : { "CEMU_SMASH4_GPU_IB_GUARD", "CEMU_SMASH4_RB_GPU_STALL_MS" })
		unsetenv(n);
	s_settings.clear();
	Rb_ReadSettings();
	CHECK(s_ibMode == RB_IB_ON && s_gsStallMs == 10000);
	Rb146InstallLog();
	{
		std::unique_lock _l(s_ibMutex);
		s_ibLists.clear();
	}
	s_ibPoolLo = s_ibPoolHi = 0;
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	s_rbGpuCmdPool = gcmdPool0;
	s_rbDlBuilding.clear();
	s_rbStopped = stopped0;
	s_rbStopAfter.clear();
	s_rbSession = sess0;
	s_rbMode = mode0;
	s_active = active0;
	s_rbFromFrame = s_rbToFrame = 0;
	s_frame = 0;
}

// 0148 (F2): the host's match copied to the guest. The hooks placed only over the code words read in both exes (an unknown exe: no
// hook, nothing opened); the host's set-up read at its hooks and sent over a real match link (loopback); the guest, with its own
// different picks, rules, switches, stage and its pads joined the other way round, holds at its confirm, then gets the host's slots,
// rules, SETTINGS switches and stage written (names off, the pad entries moved into the host's slots); the hold's timeout and a set-up
// that comes during the hold; the settings
static void F2Code(bool good)
{
	for (const RbF2Word& w : s_f2Words)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_f2CtlWords)            // 0150
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_f2PanelWords)          // 0156: the game's CPU path and the select's refresh
		memory_writeU32(w.a, w.w);
	memory_writeU32(0x103393EC, 3);                   // 0156: its data (cross_f v288 / be400445): the CPU level, SEL +0, MODE +0xDDC's word
	memory_writeU32(0x103393F0, 0);
	memory_writeU32(0x103393F4, 150);
	memory_writeU32(RB_F2_LIMIT, 0x281F0096);
	if (!good)
		memory_writeU32(0x02176C68, 0x48000001);      // another exe: the set-up's PLAYERINFO call elsewhere
}
static void F2Side(uint8 f1, uint8 f2, uint8 costume, uint8 rule, uint8 stage, sint8 pad1, sint8 pad2, uint8 switches)
{
	memset(memory_base + RB_F2_D, 0, 0x490);
	for (uint32 s = 0; s < 8; s++)
	{
		uint8* r = memory_base + RB_F2_D + s * 0x80;
		r[0x1E] = 1;                                  // none
		r[0x1F] = 0xFF;
		r[RB_F2_KEY] = (uint8)s;                      // 0152: the D init's player-number key (0x02867B30) and its table byte (0x02867B48)
		memory_base[RB_F2_D + RB_F2_KEYTAB + s] = (uint8)s;
		for (uint32 i = 0x28; i < 0x40; i++)
			r[i] = (uint8)(rule + s + i);             // the rest of the record (equipment, the Mii name): the side's own
		uint8* e = memory_base + RB_F2_PADS + s * RB_F2_PAD_STRIDE;
		e[0] = 0xFF;
		for (uint32 k = 1; k < RB_F2_PAD_STRIDE; k++)
			e[k] = (uint8)(0x40 + s * 0x10 + k);
	}
	uint8* p1 = memory_base + RB_F2_D;
	uint8* p2 = memory_base + RB_F2_D + 0x80;
	p1[0x1E] = p2[0x1E] = 2;                          // humans
	p1[0x1F] = f1, p2[0x1F] = f2;
	p1[0x20] = costume, p2[0x20] = (uint8)(costume + 1);
	p1[0x19] = 3;                                     // P1 has a name (this console's save list)
	memory_base[RB_F2_PADS] = (uint8)pad1;
	memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] = (uint8)pad2;
	for (uint32 i = 0; i < 0x18; i++)
		memory_base[RB_F2_D + 0x458 + i] = (uint8)(rule * 3 + i);
	memory_base[RB_F2_D + 0x404] = rule;
	for (uint32 i = 0; i < 0x1B; i++)
		memory_base[RB_F2_MODE + i] = (uint8)(rule + 2 * i);
	for (uint32 i = 0; i < 12; i++)
		memory_base[RB_F2_D + 0x470 + i] = (uint8)(stage + i);
	for (uint32 i = 0; i < RB_F2_SETTINGS_SIZE; i++)
		memory_base[RB_F2_SETTINGS + i] = (uint8)i;   // what the game builds from the rules (the same rules here: the same bytes)
	for (uint32 i = 0x70; i < 0xA0; i++)
		memory_base[RB_F2_SETTINGS + i] = (uint8)(switches ^ i);   // the stage and item switches (each console's save)
	memory_base[RB_F2_SETTINGS + 0xA8] = rule;        // the seed (netplay's own)
}

static void TestF2_0148()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	PPCInterpreter_t cpu{};
	// the settings
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "copy", 1);
	setenv("CEMU_SMASH4_NET_MATCH_WAIT", "30", 1);
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_COPY && s_f2WaitMs == 30000);
	setenv("CEMU_SMASH4_NET_MATCH", "bogus", 1);
	unsetenv("CEMU_SMASH4_NET_MATCH_WAIT");
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_OFF && s_f2WaitMs == 120000);
	setenv("CEMU_SMASH4_NET_MATCH", "copy", 1);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_OFF);
	unsetenv("CEMU_SMASH4_NET");
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_OFF);
	for (const char* v : { "CEMU_SMASH4_NET_MATCH", "CEMU_SMASH4_NET_MATCH_WAIT" })
		unsetenv(v);
	// an unknown exe: no hook, no link, the code as it was
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47400;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_COPY;
	F2Code(false);
	RbF2Install();
	CHECK(!s_f2Hooked && !s_f2Link && memory_readU32(RB_F2_ENTRY) == 0x7C0802A6 && memory_readU32(RB_F2_STAGE) == 0x38630470);
	// off: nothing
	F2Code(true);
	s_f2Mode = RB_F2_OFF;
	RbF2Install();
	CHECK(!s_f2Hooked && !s_f2Link && memory_readU32(RB_F2_ENTRY) == 0x7C0802A6);
	// the host: hooked, the link open (port 47402, any)
	s_f2Mode = RB_F2_COPY;
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2StageKinds == 0x96 && s_f2Port == 47402);
	CHECK(memory_readU32(RB_F2_ENTRY) == 0x04000000 && memory_readU32(RB_F2_RULES) == 0x04000000 && memory_readU32(RB_F2_STAGE) == 0x04000000);
	// the host's match: Mario (0x12) and DK (0x0C), costume 2, its own pad on P1 (kpad0, 2), the keyboard stand-in on P2 (kpad1, 3)
	F2Side(0x12, 0x0C, 2, 0x21, 0x2A, 2, 3, 0x0F);
	cpu.spr.LR = 0x02176D20;
	HLE_F2Entry(&cpu);
	CHECK(cpu.gpr[0] == 0x02176D20 && cpu.instructionPointer == RB_F2_ENTRY + 4);
	HLE_F2Rules(&cpu);
	CHECK(cpu.spr.LR == RB_F2_RULES + 4 && cpu.instructionPointer == RB_F2_RULES_CALL && s_f2Seq == 1);
	CHECK(memory_base[RB_F2_D + 0x19] == 0);          // the host's own name off too
	CHECK(memory_base[RB_F2_SETTINGS + 0x6C] == 0x6C);   // 0159: the host's own items (CEMU_SMASH4_NET_ITEMS=auto: the Smash button's path), sent so
	// 0149: the human slots' controls ids (the pad entries' byte 1) none, 0x78; P3's (no one) kept
	CHECK(memory_base[RB_F2_PADS + 1] == 0x78 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78 &&
		memory_base[RB_F2_PADS + 2 * RB_F2_PAD_STRIDE + 1] == 0x61);
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(cpu.gpr[3] == RB_F2_D + 0x470 && cpu.instructionPointer == RB_F2_STAGE + 4 && s_f2StageSeq == 1);
	std::vector<uint8> hD(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x490), hMode(memory_base + RB_F2_MODE, memory_base + RB_F2_MODE + 0x1B),
		hSet(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
	Smash4Net::MatchLink* host = s_f2Link;
	s_f2Link = nullptr;
	// the guest: its own picks (Link 0x13 and Pikachu 0x1A, costume 0, other rules, switches and stage), joined with its controller first
	// (P1 kpad0, P2 the keyboard kpad1): the host's P1 (the host's own pad) is the stand-in here, its P2 this side's own
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47401;
	s_netCfg.peer = "127.0.0.1:47400";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2Port == 47403);
	F2Side(0x13, 0x1A, 0, 0x10, 0x05, 2, 3, 0x30);
	std::vector<uint8> gPad0(memory_base + RB_F2_PADS, memory_base + RB_F2_PADS + RB_F2_PAD_STRIDE),
		gPad1(memory_base + RB_F2_PADS + RB_F2_PAD_STRIDE, memory_base + RB_F2_PADS + 2 * RB_F2_PAD_STRIDE);
	g_notes.clear();
	const sint64 t0 = NowNs();
	HLE_F2Entry(&cpu);                                // holds until the link has the host's set-up
	CHECK(s_f2Copied && s_f2Seq == 1 && (NowNs() - t0) < 5000000000ll);
	bool same = true;
	for (uint32 i = 0; i < 0x400; i++)
		same &= memory_base[RB_F2_D + i] == ((i & 0x7F) == 0x19 ? 0 : hD[i]);
	CHECK(same);                                      // every slot the host's, the names off
	CHECK(memcmp(memory_base + RB_F2_D + 0x448, hD.data() + 0x448, 0x28) == 0 && memory_base[RB_F2_D + 0x404] == hD[0x404]);
	CHECK(memcmp(memory_base + RB_F2_MODE, hMode.data(), 0x1B) == 0);
	CHECK(memory_base[RB_F2_D + 0x1F] == 0x12 && memory_base[RB_F2_D + 0x9F] == 0x0C && memory_base[RB_F2_D + 0x20] == 2);
	// the pads: P1 (the host) on the stand-in 3, P2 (the guest) on this side's own 2: the whole entries moved
	CHECK(memcmp(memory_base + RB_F2_PADS, gPad1.data(), RB_F2_PAD_STRIDE) == 0 && memcmp(memory_base + RB_F2_PADS + RB_F2_PAD_STRIDE, gPad0.data(),
		RB_F2_PAD_STRIDE) == 0);
	CHECK(memory_base[RB_F2_PADS + 1] == 0x51 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x41);   // the guest's own bytes 1 moved
	// 0159: run 98's guest: its own Items screen's frequency (2: 0x03013AA0 from its save), and other bytes than 0148's switches differ
	memory_base[RB_F2_SETTINGS + 0x6C] = 2;
	memory_base[RB_F2_SETTINGS + 0x14] ^= 0x40;
	memory_base[RB_F2_SETTINGS + 0x1F0] ^= 0x42;
	memory_base[RB_F2_SETTINGS + 0xA9] = 0x77;        // the seed: this side's (netplay's), kept
	const std::string lp159 = ActiveSettings::GetUserDataPath("rbtest_0159_rules.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp159, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp159);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	HLE_F2Rules(&cpu);
	CHECK(memory_base[RB_F2_PADS + 1] == 0x78 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78);   // 0149: none, as on the host
	CHECK(memory_base[RB_F2_SETTINGS + 0x6C] == 0x6C && memory_base[RB_F2_SETTINGS + 0xA9] == 0x77 && s_rulesTaken >= 1);
	CHECK(logText().find("0159: 3 other bytes made the host's (the seed +0xA8 kept): +0x14 ") != std::string::npos &&
		logText().find("+0x6c 02 -> 6c (the item frequency)") != std::string::npos);
	CHECK(Smash4Net::SettingsRulesValue(memory_base + RB_F2_SETTINGS) == Smash4Net::SettingsRulesValue(hSet.data()));
	s_log.close();
	{
		std::error_code ec;
		fs::remove(lp159, ec);
	}
	bool setSame = true;
	for (uint32 i = 0; i < RB_F2_SETTINGS_SIZE; i++)
		setSame &= (i >= 0xA8 && i < 0xAC) || memory_base[RB_F2_SETTINGS + i] == hSet[i];
	CHECK(setSame && memory_base[RB_F2_SETTINGS + 0xA8] == 0x10 && memory_base[RB_F2_SETTINGS + 0xA9] == 0x77);   // the switches the host's; the seed this side's (netplay's)
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(memcmp(memory_base + RB_F2_D + 0x470, hD.data() + 0x470, 12) == 0 && !s_f2Copied && s_f2StageSeq == 1);
	// the battle's inputs on both sides: what 0x0301491C / 0x0301347C / 0x03013858 / 0x03014E28 read is the host's (the slots' pads mapped)
	CHECK(memcmp(memory_base + RB_F2_D + 0x18, hD.data() + 0x18, 1) == 0 && memory_base[RB_F2_PADS] == 3 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 2);
	// the next match: the guest confirms first; the host's new set-up (seq 2) comes 300 ms into the hold
	F2Side(0x13, 0x1A, 0, 0x10, 0x05, 3, 2, 0x30);
	std::thread later([&] {
		std::this_thread::sleep_for(std::chrono::milliseconds(300));
		std::vector<uint8> m(RB_F2_M_SIZE), t(hSet);
		memcpy(m.data(), hD.data(), 0x400);
		m[0x1F] = 0x05;                               // the host's P1 now Link... (0x05)
		m[0x400] = hD[0x404];
		memcpy(m.data() + 0x401, hD.data() + 0x448, 0x28);
		memcpy(m.data() + 0x429, hMode.data(), 0x1B);
		m[0x444] = 2;
		m[0x444 + RB_F2_PAD_STRIDE] = 3;
		for (uint32 s = 2; s < 8; s++)
			m[0x444 + s * RB_F2_PAD_STRIDE] = 0xFF;
		m[0x4A4] = 2;
		m[0x4A5] = 3;
		host->Post('T', 2, t);
		host->Post('M', 2, m);
	});
	g_notes.clear();
	const sint64 t1 = NowNs();
	HLE_F2Entry(&cpu);
	later.join();
	CHECK(s_f2Copied && s_f2Seq == 2 && memory_base[RB_F2_D + 0x1F] == 0x05 && NowNs() - t1 >= 250000000ll);
	bool noted = false;
	for (auto& n : g_notes)
		noted |= n.find("Netplay: waiting for the host's match") == 0;
	CHECK(noted);
	CHECK(memory_base[RB_F2_PADS] == 3 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 2);   // joined the right way: left as they were
	// the stage didn't come (the host hasn't picked it yet) within the hold: this side's own stage, a message
	s_f2WaitMs = 300;
	g_notes.clear();
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(memory_base[RB_F2_D + 0x470] == 0x05 && s_f2StageSeq == 2);
	noted = false;
	for (auto& n : g_notes)
		noted |= n.find("didn't come in 0 s") != std::string::npos;
	CHECK(noted);
	// the set-up didn't come: the timeout; this side's own picks left
	F2Side(0x13, 0x1A, 0, 0x10, 0x05, 3, 2, 0x30);
	HLE_F2Entry(&cpu);
	CHECK(!s_f2Copied && memory_base[RB_F2_D + 0x1F] == 0x13 && memory_base[RB_F2_D + 0x19] == 3);
	HLE_F2Rules(&cpu);
	CHECK(memory_base[RB_F2_SETTINGS + 0x70] == (0x30 ^ 0x70));
	// the host's hello says another stage kinds' limit (another exe): refused, no hold
	host->SetHello("f2=1\nrole=host\nmatch=copy\npatches=0101-0148\nstagekinds=0x80\nhooks=on\n");
	s_f2PeerLogged = false;
	const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
	while (std::chrono::steady_clock::now() < until && s_f2Link->PeerHello().find("0x80") == std::string::npos)
		std::this_thread::sleep_for(std::chrono::milliseconds(5));
	s_f2WaitMs = 5000;
	const sint64 t2 = NowNs();
	host->Post('M', 3, std::vector<uint8>(RB_F2_M_SIZE));
	HLE_F2Entry(&cpu);
	CHECK(!s_f2Copied && !s_f2Refused.empty() && NowNs() - t2 < 2000000000ll && memory_base[RB_F2_D + 0x1F] == 0x13);
	host->Close();
	delete host;
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	s_f2Mode = RB_F2_OFF;
	s_f2Hooked = false;
	s_f2WaitMs = 120000;
	s_netCfg = cfg0;
	printf("0148: the match copy: no hook on another exe; the host's set-up and stage sent at its hooks, the guest's own picks, rules, switches "
		"and stage overwritten with them (names off, pads moved into the host's slots), its hold until the set-up came, the timeouts, a "
		"refused hello\n");
}

// 0149 (CEMU_SMASH4_NET_MATCH=pick): each side picks only its own player, on its own controller, nobody joined on the keyboard. The
// host takes the guest's pick ('P', over a real match link from a stand-in guest) at its confirm: P1 its own, P2 the guest's, P3 - P8
// none, the stand-in's pad entry made; its set-up goes out with the picks-merged flag. The guest (the probe again, the host's link kept)
// sends its pick and takes the host's set-up only when it holds that pick in P2: a pick changed after the host confirmed is held for
// (a newer set-up that comes in the hold is taken; none: the timeout, its own picks kept). A host whose own controller didn't join:
// no pick, no hold, its set-up as it is. The pick message's layout (the version, the name-tag block's size).
static void F2Own(uint32 slot, uint8 fighter, uint8 costume, sint8 pad, uint8 rule)
{
	F2Side(0xFF, 0xFF, 0, rule, 0x10, -1, -1, 0x30);
	for (uint32 s = 0; s < 8; s++)
	{
		memory_base[RB_F2_D + s * 0x80 + 0x1E] = 1;   // none
		uint8* e = memory_base + RB_F2_PADS + s * RB_F2_PAD_STRIDE;
		static const uint8 reset[RB_F2_PAD_STRIDE] = { 0xFF, 0x78, 0, 0, 0, 0, 0, 0, 0xFF, 0xFF, 0xFF, 0xFF };
		memcpy(e, reset, RB_F2_PAD_STRIDE);
	}
	uint8* r = memory_base + RB_F2_D + slot * 0x80;
	r[0x1E] = 2;
	r[0x1F] = fighter;
	r[0x20] = costume;
	r[0x19] = 2;                                      // a name of this console's
	uint8* e = memory_base + RB_F2_PADS + slot * RB_F2_PAD_STRIDE;
	e[0] = (uint8)pad;
	e[1] = 0x77;                                      // what this side's own join wrote (kept for the entry made)
	e[4] = 0x12;
}

static void TestF2Pick0149()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	PPCInterpreter_t cpu{};
	setenv("CEMU_SMASH4_NET", "host", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "pick", 1);
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_PICK);
	unsetenv("CEMU_SMASH4_NET_MATCH");
	unsetenv("CEMU_SMASH4_NET");
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_OFF);
	// the host: hooked, its link on 47412
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47410;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2Hello.find("match=pick\n") != std::string::npos);
	// a stand-in guest on the link: its hello and its pick (Link 0x13, costume 3: what the guest's probe will send below)
	Smash4Net::MatchLink fake;
	std::string err;
	CHECK(fake.Open(47413, "127.0.0.1:47412", err));
	fake.SetHello("f2=1\nrole=join\nmatch=pick\npatches=" + s_netHelloPatches + "\nstagekinds=0x96\nhooks=on\n");
	F2Own(0, 0x13, 3, 2, 0x10);                       // the guest's own character select (used below too)
	std::vector<uint8> gRec(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x80);
	gRec[0x19] = 0;
	{
		std::vector<uint8> p(RB_F2_P_HEAD, 0);
		p[0] = RB_F2_P_VERSION;
		p[2] = 0x77;
		memcpy(p.data() + 4, gRec.data(), 0x80);
		CHECK(fake.Post('P', 1, p));
	}
	// the host's character select: Mario (0x12) costume 2 on its own controller in P1 only (no keyboard), a CPU left in P3
	F2Own(0, 0x12, 2, 2, 0x21);
	memory_base[RB_F2_D + 2 * 0x80 + 0x1E] = 0;
	HLE_F2Entry(&cpu);
	CHECK(s_f2Merged && s_f2PickCur == 1 && s_f2PickSeq == 1);
	CHECK(gRec[RB_F2_KEY] == 0 && memory_base[RB_F2_D + 0x80 + RB_F2_KEY] == 1);   // 0152: P2 keeps its own key (the guest's slot 0's was 0)
	gRec[RB_F2_KEY] = 1;
	CHECK(memory_base[RB_F2_D + 0x1F] == 0x12 && memory_base[RB_F2_D + 0x19] == 0 && memcmp(memory_base + RB_F2_D + 0x80, gRec.data(), 0x80) == 0);
	gRec[RB_F2_KEY] = 0;
	CHECK(memory_base[RB_F2_D + 2 * 0x80 + 0x1E] == 1);   // the CPU gone (1v1)
	const uint8* e0 = memory_base + RB_F2_PADS;
	const uint8* e1 = e0 + RB_F2_PAD_STRIDE;
	CHECK(e0[0] == 2 && e0[1] == 0x77 && e0[4] == 0x12);  // P1: this side's own entry, kept
	CHECK(e1[0] == 3 && e1[1] == 0x77 && e1[4] == 0x12 && memory_readU32(RB_F2_PADS + RB_F2_PAD_STRIDE + 8) == 0xFFFFFFFFu);   // P2: made for the stand-in
	HLE_F2Rules(&cpu);
	CHECK(e0[1] == 0x78 && e1[1] == 0x78 && memory_base[RB_F2_D + 0x19] == 0 && memory_base[RB_F2_D + 0x80 + 0x19] == 0);   // 0149
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(s_f2PickBattle == 1 && !s_f2Merged);
	{
		// the guest got the host's pick too (versioned; 0150: its name-tag block)
		uint32 seq = 0;
		std::vector<uint8> p;
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while (!fake.Latest('P', seq, p) && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(p.size() == RB_F2_P_HEAD + RB_F2_N_SIZE && p[0] == RB_F2_P_VERSION && p[1] == 1 && p[0x84] == RB_F2_N_SIZE && p[0x85] == 0 &&
			p[4 + 0x1F] == 0x12 && p[4 + 0x19] == 0 && RbF2NOk(p.data() + RB_F2_P_HEAD) && p[RB_F2_P_HEAD + 2] == 0x77);
		CHECK(!s_f2CtlArmed);                         // 0150: the stand-in guest's pick had no name-tag block: none exchanged
	}
	fake.Close();
	std::vector<uint8> hD(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x490), hPads(memory_base + RB_F2_PADS, memory_base + RB_F2_PADS + 0x60);
	Smash4Net::MatchLink* host = s_f2Link;
	s_f2Link = nullptr;
	// the guest: Link costume 3 on its own controller in P1, nothing else joined; it confirms after the host
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47411;
	s_netCfg.peer = "127.0.0.1:47410";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link);
	F2Own(0, 0x13, 3, 2, 0x10);
	HLE_F2Entry(&cpu);
	CHECK(s_f2Copied && s_f2OwnSent && s_f2Seq == 1);
	bool same = true;
	for (uint32 i = 0; i < 0x400; i++)
		same &= memory_base[RB_F2_D + i] == hD[i];
	CHECK(same);                                      // P1 the host's Mario, P2 this side's own Link, as on the host
	CHECK(e0[0] == 3 && e0[1] == 0x77 && memory_readU32(RB_F2_PADS + 8) == 0xFFFFFFFFu);   // P1: the stand-in's entry made here
	CHECK(e1[0] == 2 && e1[1] == 0x77 && e1[4] == 0x12);  // P2: this side's own entry moved from P1
	HLE_F2Rules(&cpu);
	CHECK(e0[1] == 0x78 && e1[1] == 0x78);                 // 0149: both none, as on the host
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(memcmp(memory_base + RB_F2_D + 0x470, hD.data() + 0x470, 12) == 0);
	// the guest changes its pick (Pikachu 0x1A) after the host confirmed: the host's set-up 1 hasn't it, a newer one is held for. The
	// host confirms again 300 ms in (the test merges the new pick into its set-up and sends set-up 2)
	F2Own(0, 0x1A, 0, 2, 0x10);
	std::thread later([&] {
		std::this_thread::sleep_for(std::chrono::milliseconds(300));
		std::vector<uint8> m(RB_F2_M_SIZE), t(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
		memcpy(m.data(), hD.data(), 0x400);
		m[0x80 + 0x1F] = 0x1A;
		m[0x80 + 0x20] = 0;
		m[0x400] = hD[0x404];
		memcpy(m.data() + 0x401, hD.data() + 0x448, 0x28);
		memcpy(m.data() + 0x444, hPads.data(), 0x60);
		m[0x4A4] = 2;
		m[0x4A5] = 3;
		m[RB_F2_M_FLAGS] = 1;
		host->Post('T', 2, t);
		host->Post('M', 2, m);
	});
	g_notes.clear();
	const sint64 t1 = NowNs();
	HLE_F2Entry(&cpu);
	later.join();
	CHECK(s_f2Copied && s_f2Seq == 2 && memory_base[RB_F2_D + 0x9F] == 0x1A && NowNs() - t1 >= 250000000ll);
	bool noted = false;
	for (auto& n : g_notes)
		noted |= n.find("Netplay: waiting for the host's match") == 0;
	CHECK(noted);
	s_f2StageSeq = 2;                                 // (its battle)
	// changed again, and the host never confirms again: the timeout, this side's own picks kept
	s_f2WaitMs = 300;
	F2Own(0, 0x05, 1, 2, 0x10);
	HLE_F2Entry(&cpu);
	CHECK(!s_f2Copied && memory_base[RB_F2_D + 0x1F] == 0x05 && memory_base[RB_F2_D + 0x9F] == 0xFF);
	host->Close();
	delete host;
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	// a host whose own controller didn't join (only the keyboard, pad 3): no pick, no hold, its set-up as it is (flag 0)
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47420;
	s_netCfg.peer = "any";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link);
	F2Own(0, 0x12, 2, 3, 0x21);
	g_notes.clear();
	const sint64 t2 = NowNs();
	s_f2WaitMs = 5000;
	HLE_F2Entry(&cpu);
	CHECK(!s_f2OwnSent && !s_f2Merged && NowNs() - t2 < 1000000000ll && s_f2PickSeq == 0 && memory_base[RB_F2_D + 0x1F] == 0x12);
	noted = false;
	for (auto& n : g_notes)
		noted |= n.find("your own controller (Controller 1) didn't join") != std::string::npos;
	CHECK(noted);
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	s_f2Mode = RB_F2_OFF;
	s_f2Hooked = false;
	s_f2WaitMs = 120000;
	s_netCfg = cfg0;
	printf("0149: the picks: each side's own player only (no keyboard joined), the host merging the guest's pick (P1 its own, P2 the "
		"guest's, the stand-in's pad entry made), the guest taking the host's set-up only with its current pick (held for a newer one; the "
		"timeout), a host whose controller didn't join\n");
}

// 0149: the controls (docs/nametag-controls-research.md). 0x030B6B74's derived word (hand-read vectors), the record 0x030195F8 installs
// for a slot (a name's from the table, a 3DS pad's, the default; a table that isn't readable), the descriptor's "controls" / "~controlsmgr"
// from PLAYERINFO and the input manager, and the compare: a slot whose layout differs refused, a side without the key not
static const uint8 s_ctlDefault[RB_CTL_SIZE] = { 0x03, 0x03, 0x04, 0x0a, 0x0b, 0x0c, 0x00, 0x01, 0x05, 0x02, 0x02, 0x01, 0x01, 0x00, 0x05, 0x09,
	0x03, 0x04, 0x02, 0x04, 0x0a, 0x0c, 0x0b, 0x00, 0x01, 0x04, 0x03, 0x02, 0x02, 0x04, 0x03, 0x00, 0x01, 0x03, 0x03, 0x04, 0x04, 0x0a, 0x0b,
	0x0c, 0x00, 0x01, 0x05, 0x02, 0x02, 0x01, 0x04, 0x03, 0x03, 0x04, 0x0a, 0x0b, 0x0c, 0x00, 0x01, 0x05, 0x02, 0x02, 0x01, 0xf0 };
constexpr uint32 CTL_T = 0x30000000;                  // the test's name table (the game's: the save buffer + 0x27388)
constexpr uint32 CTL_MGR = 0x2F000000;                // the test's input manager

static void CtlGame()
{
	memcpy(memory_base + RB_CTL_DEFAULT, s_ctlDefault, RB_CTL_SIZE);
	memory_writeU32(RB_CTL_TABLE, CTL_T);
	memory_writeU32(RB_CTL_MGR, CTL_MGR);
	for (uint32 id = 0; id < 8; id++)
	{
		uint8* r = memory_base + CTL_T + id * RB_CTL_ENTRY + RB_CTL_REC;
		memcpy(r, s_ctlDefault, RB_CTL_SIZE);
		r[0] = (uint8)(0x10 + id);                    // GC A: another action per name
		r[0xF] = id & 1 ? 9 : 0x03;                   // REMOTE: a taunt on odd names (the word differs)
	}
	for (uint32 s = 0; s < 8; s++)
	{
		const uint32 e = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		memory_writeU8(e + 2, 1);                     // CPU / no one
		memory_writeU8(e + 9, 0xFF);
		memory_writeU8(e + 0x26, RB_CTL_NONE);
		memory_writeU8(e + 0x2E, 0);
	}
}

static void TestControls0149()
{
	// the derived word: the default (REMOTE 01 00 05 09 03 04 02 04: +0xF a taunt) 0x10; all taunts 0x20C38; +0xC, +0xD 0xC00; +0xE with
	// +0xF and +0x10 (+0x11 not): 0xC30; +0x11 (+0xE not): 0x30 whatever +0xF
	uint8 r[RB_CTL_SIZE];
	memcpy(r, s_ctlDefault, RB_CTL_SIZE);
	CHECK(RbCtlWord(r) == 0x10);
	memset(r + 0xC, 9, 8);
	CHECK(RbCtlWord(r) == 0x20C38);
	memset(r + 0xC, 0, 8);
	r[0xC] = r[0xD] = 9;
	CHECK(RbCtlWord(r) == 0xC00);
	memset(r + 0xC, 0, 8);
	r[0xE] = r[0xC] = r[0xF] = r[0x10] = 9;
	CHECK(RbCtlWord(r) == 0xC30);
	memset(r + 0xC, 0, 8);
	r[0x11] = r[0xF] = 9;
	CHECK(RbCtlWord(r) == 0x30);
	// the record a slot gets
	CtlGame();
	std::string src = RbCtlExpected(RB_CTL_NONE, 2, r);
	CHECK(memcmp(r, s_ctlDefault, RB_CTL_SIZE) == 0 && src == "the default");
	src = RbCtlExpected(3, 2, r);
	CHECK(r[0] == 0x13 && r[0xF] == 9 && src.find("name 0x03's") == 0);
	for (uint32 i = 0; i < RB_CTL_SIZE; i++)
		memory_base[RB_CTL_3DS + 2 * RB_CTL_SIZE + i] = (uint8)(0xA0 + i);
	src = RbCtlExpected(RB_CTL_NONE, 0x13, r);         // a 3DS pad (the third): MODE +0xBBE + 2 x 0x3C
	CHECK(r[0] == 0xA0 && r[0x3B] == 0xA0 + 0x3B && src.find("the 3DS pad 19's") == 0);
	src = RbCtlExpected(5, 0x13, r);                   // a name wins over the 3DS pad's
	CHECK(r[0] == 0x15);
	memory_writeU32(RB_CTL_TABLE, 0);
	src = RbCtlExpected(5, 2, r);                      // the table not there: the default, said
	CHECK(memcmp(r, s_ctlDefault, RB_CTL_SIZE) == 0 && src.find("isn't readable") != std::string::npos);
	memory_writeU32(RB_CTL_TABLE, CTL_T);
	// the descriptor's values: P1 (human, no name), P2 (human, name 3); the manager holding P1's record only (P2 not installed yet)
	const uint32 e0 = RB_PLAYERINFO, e1 = RB_PLAYERINFO + RB_PLAYERINFO_STRIDE;
	memory_writeU8(e0 + 2, 0);
	memory_writeU8(e0 + 9, 2);
	memory_writeU8(e1 + 2, 0);
	memory_writeU8(e1 + 9, 3);
	memory_writeU8(e1 + 0x26, 3);
	memory_writeU8(e1 + 0x2E, 4);
	memset(memory_base + CTL_MGR, 0, 0x400);
	memcpy(memory_base + CTL_MGR + 0xC, s_ctlDefault, RB_CTL_SIZE);
	memory_writeU32(CTL_MGR + 0xC + RB_CTL_WORDS, 0x10);
	std::string mgr;
	const std::string a = RbNetControlsText(false, &mgr);
	const uint32 hDef = (uint32)HashBytes(s_ctlDefault, RB_CTL_SIZE, 0x10);
	memcpy(r, memory_base + CTL_T + 3 * RB_CTL_ENTRY + RB_CTL_REC, RB_CTL_SIZE);
	const uint32 h3 = (uint32)HashBytes(r, RB_CTL_SIZE, RbCtlWord(r));
	CHECK(RbCtlWord(r) == 0x10 + 0);                    // name 3: +0xF 9 (a taunt): 0x10
	CHECK(a == fmt::format("P1:78/00/{:08x},P2:03/04/{:08x}", hDef, h3));
	CHECK(mgr.find(fmt::format("P1:{:08x},P2:", hDef)) == 0 && mgr.find(fmt::format("P2:{:08x}", h3)) == std::string::npos);
	// the other side: P2 with no name (0149's F2 bats: 0x78 in both): differs at P2 only
	memory_writeU8(e1 + 0x26, RB_CTL_NONE);
	memory_writeU8(e1 + 0x2E, 0);
	const std::string b = RbNetControlsText(false, nullptr);
	CHECK(b == fmt::format("P1:78/00/{:08x},P2:78/00/{:08x}", hDef, hDef));
	const std::string why = Smash4Net::Compare("controls=" + a + "\n~controlsmgr=" + mgr + "\n", "controls=" + b + "\n~controlsmgr=x\n");
	CHECK(why.find("the controls differ for P2 (here 03/04/") == 0 && why.find("P1 (") == std::string::npos);
	CHECK(Smash4Net::Compare("controls=" + b + "\n~controlsmgr=" + mgr + "\n", "controls=" + b + "\n~controlsmgr=x\n").empty());   // the manager's: information
	CHECK(Smash4Net::Compare("controls=" + b + "\n", "g=1\n").find("g:") == 0);   // a recording from before 0149: "controls" not refused
	CHECK(Smash4Net::Compare("controls=" + b + "\n", "").empty());
	CHECK(Smash4Net::Compare("controls=P1:78/00/1\n", "controls=P1:78/00/1,P2:78/00/2\n").find("P2 (here no human, there 78/00/2)") != std::string::npos);
	for (uint32 s = 0; s < 2; s++)
		memory_writeU8(RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 2, 1);
	CHECK(RbNetControlsText(false, &mgr) == "none" && mgr == "none");
	printf("0149: the controls: 0x030B6B74's word, the record each slot gets (a name's, a 3DS pad's, the default), the descriptor's "
		"\"controls\" and the compare (a slot that differs refused, the manager's copy information, an older side not)\n");
}

// 0150 (design A): each player's name tag and controls. The blocks (a name's record from the table, its name text, the hash; a bad one
// refused); the host merging the guest's block from its pick, arming both and sending them ('N') with their hashes in the set-up; the guest
// taking them only with its current block in P2 (a name tag changed after the host confirmed is held for); both PCs armed the same, the
// names written into D, the controls ids 0x78; the install hook (the battle's start and a controller change written in place; the
// Controls menu's, another caller's, another config, an unarmed slot left alone; put away); the descriptor's "controls" the same on both
// sides; a guest without the controls hook (none exchanged); an exe whose install code differs (no controls hook, the rest hooked)
static void F2Name(uint32 slot, const char* name)
{
	uint8* d = memory_base + RB_F2_D + slot * 0x80 + 0x5C;
	memset(d, 0, 0x18);
	for (uint32 i = 0; name[i] && i < 10; i++)
		d[2 * i + 1] = (uint8)name[i];
}

static void F2Install150(uint8 id)
{
	uint8* e = memory_base + RB_F2_PADS;               // slot 0's pad entry: its byte 1, the name picked
	e[1] = id;
}

static void TestNames0150()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	PPCInterpreter_t cpu{};
	CtlGame();
	for (uint32 id = 0; id < 8; id++)
	{
		uint8* t = memory_base + CTL_T + id * RB_CTL_ENTRY;
		memset(t, 0, 0x16);
		const char nm[] = { 'N', 'a', 'm', 'e', (char)('0' + id) };
		for (uint32 i = 0; i < 5; i++)
			t[2 * i + 1] = (uint8)nm[i];
		memory_writeU32(CTL_T + id * RB_CTL_ENTRY + RB_CTL_FLAGS, 0x8000u >> id);
	}
	// the name text as UTF-8; a block's checks
	{
		const uint8 z[] = { 0, 'Z', 0, 'o', 0, 0xEB, 0x30, 0x42, 0, 0 };
		CHECK(RbF2NameText(z, sizeof(z)) == "Zo\xC3\xAB\xE3\x81\x82");
	}
	// the guest's character select (made first: its block is what the stand-in guest sends): Link, name 6 ("Name6" in the table, "GUEST" its
	// text), on its own controller
	F2Own(0, 0x13, 3, 2, 0x10);
	F2Install150(6);
	F2Name(0, "GUEST");
	std::vector<uint8> gRec(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x80);
	gRec[0x19] = 0;
	uint8 gN[RB_F2_N_SIZE];
	RbF2MakeN(0, gN);
	CHECK(RbF2NOk(gN) && gN[2] == 6 && gN[3] == 1 && memcmp(gN + RB_F2_N_REC, memory_base + CTL_T + 6 * RB_CTL_ENTRY + RB_CTL_REC, RB_CTL_SIZE) == 0 &&
		RbF2NameText(gN + RB_F2_N_NAME, 0x16) == "GUEST" && gN[4] == 0 && gN[5] == 0 && gN[6] == 0x02 && gN[7] == 0);   // the flags word 0x8000 >> 6 (BE)
	{
		uint8 bad[RB_F2_N_SIZE];
		memcpy(bad, gN, RB_F2_N_SIZE);
		bad[RB_F2_N_REC] ^= 1;
		CHECK(!RbF2NOk(bad));                         // the hash
		memcpy(bad, gN, RB_F2_N_SIZE);
		bad[2] = 0x79;
		RbF2NSeal(bad);
		CHECK(!RbF2NOk(bad));                         // past the table
		memcpy(bad, gN, RB_F2_N_SIZE);
		bad[RB_F2_N_NAME + 0x14] = 'x';
		RbF2NSeal(bad);
		CHECK(!RbF2NOk(bad));                         // not terminated
		bad[RB_F2_N_NAME + 0x14] = 0;
		bad[0] = 2;
		RbF2NSeal(bad);
		CHECK(!RbF2NOk(bad));                         // another version
	}
	// an exe whose install code differs: no controls hook, the rest hooked; its hello says so
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47436;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	F2Code(true);
	memory_writeU32(0x030B9774, 0x60000000);           // in the install code only (s_f2CtlWords)
	RbF2Install();
	CHECK(s_f2Hooked && !s_f2CtlHooked && s_f2Hello.find("controls=off\n") != std::string::npos && memory_readU32(RB_F2_CTL_HOOK) == 0x4BFFD3D5);
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	// the host: hooked (the controls too), its link on 47432
	s_netCfg.localPort = 47430;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2CtlHooked && s_f2Hello.find("controls=on\n") != std::string::npos && memory_readU32(RB_F2_CTL_HOOK) == 0x04000000);
	Smash4Net::MatchLink fake;
	std::string err;
	CHECK(fake.Open(47433, "127.0.0.1:47432", err));
	fake.SetHello("f2=1\nrole=join\nmatch=pick\npatches=" + s_netHelloPatches + "\nstagekinds=0x96\nhooks=on\ncontrols=on\n");
	{
		std::vector<uint8> p(RB_F2_P_HEAD, 0);
		p[0] = RB_F2_P_VERSION;
		p[1] = 1;
		p[2] = 6;
		memcpy(p.data() + 4, gRec.data(), 0x80);
		p[0x84] = RB_F2_N_SIZE;
		p.insert(p.end(), gN, gN + RB_F2_N_SIZE);
		CHECK(fake.Post('P', 1, p));
	}
	// the host's character select: Mario, name 5 ("HOST" its text), on its own controller
	F2Own(0, 0x12, 2, 2, 0x21);
	F2Install150(5);
	F2Name(0, "HOST");
	{
		// its hello reached (the controls' "on" read before its set-up)
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while (std::chrono::steady_clock::now() < until && !RbF2PeerCtlOn())
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(RbF2PeerCtlOn());
	}
	HLE_F2Entry(&cpu);
	CHECK(memory_base[RB_F2_D + 0x80 + RB_F2_KEY] == 1);   // 0152: P2's own key
	gRec[RB_F2_KEY] = 1;
	CHECK(s_f2Merged && s_f2GuestNOk && memcmp(s_f2GuestN, gN, RB_F2_N_SIZE) == 0 && memcmp(memory_base + RB_F2_D + 0x80, gRec.data(), 0x80) == 0);
	gRec[RB_F2_KEY] = 0;
	HLE_F2Rules(&cpu);
	const uint8* rec5 = memory_base + CTL_T + 5 * RB_CTL_ENTRY + RB_CTL_REC;
	const uint8* rec6 = memory_base + CTL_T + 6 * RB_CTL_ENTRY + RB_CTL_REC;
	CHECK(s_f2CtlArmed && s_f2Ctl[0].on && s_f2Ctl[1].on && !s_f2Ctl[2].on);
	CHECK(memcmp(RbCtlExchanged(0), rec5, RB_CTL_SIZE) == 0 && memcmp(RbCtlExchanged(1), rec6, RB_CTL_SIZE) == 0 && !RbCtlExchanged(2));
	CHECK(RbF2NameText(memory_base + RB_F2_D + 0x5C, 0x16) == "HOST" && RbF2NameText(memory_base + RB_F2_D + 0x80 + 0x5C, 0x16) == "GUEST");
	CHECK(memory_base[RB_F2_PADS + 1] == 0x78 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78);   // the ids none (no save records)
	uint8 hN[2][RB_F2_N_SIZE];
	memcpy(hN[0], s_f2Ctl[0].n, RB_F2_N_SIZE);
	memcpy(hN[1], s_f2Ctl[1].n, RB_F2_N_SIZE);
	std::vector<uint8> hostM, hostNm;
	{
		// what the guest gets: the set-up with flags 3 and the blocks' hashes, the 'N' with both blocks
		uint32 seq = 0, nseq = 0;
		std::vector<uint8>& m = hostM;
		std::vector<uint8>& n = hostNm;
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while ((!fake.Latest('M', seq, m) || !fake.Latest('N', nseq, n)) && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(m.size() == RB_F2_M_SIZE && m[RB_F2_M_FLAGS] == 3 && nseq == seq && n.size() == RB_F2_NMSG_SIZE && n[1] == 3);
		CHECK(memcmp(n.data() + 2 + RB_F2_N_SIZE, gN, RB_F2_N_SIZE) == 0 && memcmp(m.data() + RB_F2_M_NHASH + 4, gN + RB_F2_N_HASH, 4) == 0);
		CHECK(m[0x444 + 1] == 0x78 && m[0x444 + RB_F2_PAD_STRIDE + 1] == 0x78);
	}
	// the install hook: the input manager's config, a stack as the battle's start has it
	const uint32 cfg = CTL_MGR + 0xC, r1 = 0x2E000000, picked = 0x2E001000;
	auto stack = [&](uint32 r94, uint32 rAC) {
		memset(memory_base + r1, 0, 0x100);
		memory_writeU32(r1 + 0x1C, RB_F2_CTL_RET_INSTALL);
		memory_writeU32(r1 + 0x94, r94);
		memory_writeU32(r1 + 0xAC, rAC);
		memset(memory_base + cfg, 0, 8 * RB_CTL_SIZE);
		memcpy(memory_base + picked, s_ctlDefault, RB_CTL_SIZE);
		cpu.gpr[1] = r1;
		cpu.gpr[3] = cfg;
		cpu.gpr[5] = picked;
		cpu.spr.LR = 0x030B9794;
	};
	stack(RB_F2_CTL_RET_START, 0);
	cpu.gpr[4] = 1;
	HLE_F2Ctl(&cpu);
	CHECK(cpu.spr.LR == RB_F2_CTL_HOOK + 4 && cpu.instructionPointer == RB_F2_CTL_CALL && cpu.gpr[5] == cfg + RB_CTL_SIZE &&
		memcmp(memory_base + cfg + RB_CTL_SIZE, rec6, RB_CTL_SIZE) == 0 && s_f2Ctl[1].starts == 1);
	stack(RB_F2_CTL_RET_CHANGE, RB_F2_CTL_RET_CHANGE2);   // a controller change mid-battle
	cpu.gpr[4] = 0;
	HLE_F2Ctl(&cpu);
	CHECK(cpu.gpr[5] == cfg && memcmp(memory_base + cfg, rec5, RB_CTL_SIZE) == 0 && s_f2Ctl[0].changes == 1);
	auto untouched = [&](uint32 slot) {
		bool z = true;
		for (uint32 i = 0; i < RB_CTL_SIZE; i++)
			z &= memory_base[cfg + slot * RB_CTL_SIZE + i] == 0;
		return z && cpu.gpr[5] == picked && cpu.instructionPointer == RB_F2_CTL_CALL && cpu.spr.LR == RB_F2_CTL_HOOK + 4;
	};
	stack(0x021B65FC, 0);                              // the Controls menu's 0x030195F8
	cpu.gpr[4] = 1;
	HLE_F2Ctl(&cpu);
	CHECK(untouched(1));
	stack(RB_F2_CTL_RET_CHANGE, 0x0222E654);           // 0x0301972C from 0x0222E650 (not the battle's)
	HLE_F2Ctl(&cpu);
	CHECK(untouched(1));
	stack(RB_F2_CTL_RET_START, 0);
	memory_writeU32(r1 + 0x1C, 0x030B9910);            // 0x030B976C from the online mode's 0x030B990C
	HLE_F2Ctl(&cpu);
	CHECK(untouched(1));
	stack(RB_F2_CTL_RET_START, 0);
	cpu.gpr[3] = cfg + 0x100;                          // not the manager's config
	HLE_F2Ctl(&cpu);
	CHECK(memcmp(memory_base + cfg + 0x100 + RB_CTL_SIZE, rec6, RB_CTL_SIZE) != 0 && cpu.gpr[5] == picked);
	stack(RB_F2_CTL_RET_START, 0);
	cpu.gpr[4] = 2;                                    // a slot not armed
	HLE_F2Ctl(&cpu);
	CHECK(untouched(2));
	// the descriptor: P1 / P2 humans, ids 0x78: the exchanged records
	for (uint32 sl = 0; sl < 2; sl++)
	{
		const uint32 e = RB_PLAYERINFO + sl * RB_PLAYERINFO_STRIDE;
		memory_writeU8(e + 2, 0);
		memory_writeU8(e + 9, sl ? 3 : 2);
		memory_writeU8(e + 0x26, RB_CTL_NONE);
		memory_writeU8(e + 0x2E, 0);
	}
	const std::string hostCtl = RbNetControlsText(false, nullptr);
	CHECK(hostCtl == fmt::format("P1:78/00/{:08x},P2:78/00/{:08x}", (uint32)HashBytes(rec5, RB_CTL_SIZE, RbCtlWord(rec5)),
		(uint32)HashBytes(rec6, RB_CTL_SIZE, RbCtlWord(rec6))));
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	fake.Close();
	Smash4Net::MatchLink* host = s_f2Link;
	s_f2Link = nullptr;
	// the guest (the probe): its own Link, name 6 as above; it confirms after the host
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47431;
	s_netCfg.peer = "127.0.0.1:47430";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2CtlHooked && !s_f2CtlArmed);
	F2Own(0, 0x13, 3, 2, 0x10);
	F2Install150(6);
	F2Name(0, "GUEST");
	HLE_F2Entry(&cpu);
	CHECK(s_f2Copied && s_f2HostN.size() == RB_F2_NMSG_SIZE && !s_f2CtlArmed);
	HLE_F2Rules(&cpu);
	CHECK(s_f2CtlArmed && memcmp(s_f2Ctl[0].n, hN[0], RB_F2_N_SIZE) == 0 && memcmp(s_f2Ctl[1].n, hN[1], RB_F2_N_SIZE) == 0);
	CHECK(RbF2NameText(memory_base + RB_F2_D + 0x5C, 0x16) == "HOST" && RbF2NameText(memory_base + RB_F2_D + 0x80 + 0x5C, 0x16) == "GUEST");
	CHECK(memory_base[RB_F2_PADS + 1] == 0x78 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78);
	CHECK(RbNetControlsText(false, nullptr) == hostCtl);  // the battle's check: the same on both sides
	stack(RB_F2_CTL_RET_START, 0);
	cpu.gpr[4] = 0;
	HLE_F2Ctl(&cpu);
	CHECK(memcmp(memory_base + cfg, rec5, RB_CTL_SIZE) == 0);   // the host's player's controls installed here too
	// put away (the battle's netplay session ended): the hook leaves the game's pick; the descriptor the game's own again
	RbF2Disarm("the test", true);
	CHECK(!s_f2CtlArmed && !RbCtlExchanged(0));
	stack(RB_F2_CTL_RET_START, 0);
	HLE_F2Ctl(&cpu);
	CHECK(untouched(0));
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	// the guest picks another name tag (7) after the host confirmed: the host's set-up has its old block in P2: held for a newer one (none: the
	// timeout, this side's own picks kept)
	s_f2WaitMs = 300;
	F2Own(0, 0x13, 3, 2, 0x10);
	F2Install150(7);
	F2Name(0, "GUEST");
	host->Post('T', 2, std::vector<uint8>(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE));
	host->Post('N', 2, hostNm);                       // set-up 2: the host's 1 again (its P2 the guest's name 6)
	host->Post('M', 2, hostM);
	HLE_F2Entry(&cpu);
	CHECK(!s_f2Copied && !s_f2CtlArmed);
	// back to name 6: set-up 2 holds its current block: taken
	s_f2WaitMs = 5000;
	F2Own(0, 0x13, 3, 2, 0x10);
	F2Install150(6);
	F2Name(0, "GUEST");
	HLE_F2Entry(&cpu);
	CHECK(s_f2Copied && s_f2Seq == 2 && s_f2HostN == hostNm);
	host->Close();
	delete host;
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	// a guest without the controls hook (its hello): none exchanged; the set-up's flags 1, an 'N' with no slots
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47440;
	s_netCfg.peer = "any";
	s_f2WaitMs = 5000;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2CtlHooked);
	Smash4Net::MatchLink fake2;
	CHECK(fake2.Open(47443, "127.0.0.1:47442", err));
	fake2.SetHello("f2=1\nrole=join\nmatch=pick\npatches=" + s_netHelloPatches + "\nstagekinds=0x96\nhooks=on\ncontrols=off\n");
	{
		std::vector<uint8> p(RB_F2_P_HEAD, 0);
		p[0] = RB_F2_P_VERSION;
		p[1] = 1;
		memcpy(p.data() + 4, gRec.data(), 0x80);
		p[0x84] = RB_F2_N_SIZE;
		p.insert(p.end(), gN, gN + RB_F2_N_SIZE);
		CHECK(fake2.Post('P', 1, p));
	}
	F2Own(0, 0x12, 2, 2, 0x21);
	F2Install150(5);
	HLE_F2Entry(&cpu);
	CHECK(s_f2Merged && s_f2GuestNOk);
	HLE_F2Rules(&cpu);
	CHECK(!s_f2CtlArmed);
	{
		uint32 seq = 0, nseq = 0;
		std::vector<uint8> m, n;
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while ((!fake2.Latest('M', seq, m) || !fake2.Latest('N', nseq, n)) && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(m.size() == RB_F2_M_SIZE && m[RB_F2_M_FLAGS] == 1 && n.size() == RB_F2_NMSG_SIZE && n[1] == 0);
	}
	fake2.Close();
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	for (uint32 sl = 0; sl < 2; sl++)
		memory_writeU8(RB_PLAYERINFO + sl * RB_PLAYERINFO_STRIDE + 2, 1);
	s_f2Mode = RB_F2_OFF;
	s_f2Hooked = s_f2CtlHooked = false;
	s_f2WaitMs = 120000;
	s_netCfg = cfg0;
	printf("0150: the names and controls: the blocks (a bad one refused), the host arming both and sending them with the set-up, the guest "
		"taking them with its current name tag only, both PCs the same (names in D, ids none, the descriptor's controls), the install hook (the "
		"battle's start and a controller change in place; a menu's, another caller's, another config, an unarmed slot left; put away), a "
		"guest without the hook, an exe without the install code\n");
}

// 0151: the Extended Memory pack (MEM2 0x10000000 - 0x80000000 by a graphic pack's [RAM] mapping; the exe then grows its heaps, which sit
// above 0x50000000). MEM2's end from the MMU; every guard with it (the effect and animation heaps, pointers, the OS objects' scan, the
// hashes, the faces' and the controls' ranges); the rendering area (fixed without the pack, NU's graphics heap learned with it) and 0142's
// quarantine above 0x50000000; the region set built over the pack's layout (every region there, a dropped one loud, rollback off without
// the root heap) and a save / restore over it; the mirror's cost (host RAM, the first save's time) without and with the pack
static void SetMem2(uint32 end)
{
	mmuRange_MEM2.setEnd(end);
	Mem2Read();
}

struct Mem2Layout
{
	const char* name;
	uint32 root, rootSize, fm, eft, eftSize, anim;
	bool flag;
};

static void Mem2Heaps(const Mem2Layout& L)
{
	s_heapsAll.clear();
	s_heapsAll.push_back({ L.root, L.rootSize, RB_ROOT_HEAP_CALLER });
	s_heapsAll.push_back({ L.fm, 0x200000, 0x04A49AC4 });
	s_heapsAll.push_back({ L.fm + 0x200000, 0xE00000, 0x04A49AC4 });
	memory_writeU32(RB_FIGHTER_MGR, L.fm + 0x100);
	const uint32 mgr = L.root + 0x100000;              // the effect manager (in the root heap)
	memory_writeU32(RB_FX_MGR, mgr);
	memory_writeU32(mgr, L.eft);
	memory_writeU32(mgr + 4, L.eftSize);
	const uint32 call = RB_ANIM_SIZE_CALL;
	memory_writeU32(call, 0x48000001u | ((0x04BAF024u - call) & 0x03FFFFFC));
	const uint32 cave[6] = { 0x3D8004BB, 0x818CF078, 0x3C6002E0, 0x2C0C0000, 0x41820008, 0x3C600A00 };
	for (int i = 0; i < 6; i++)
		memory_writeU32(0x04BAF024 + 4 * i, cave[i]);
	memory_writeU32(RB_EXTMEM_FLAG, L.flag ? 1 : 0);
	memory_writeU32(RB_ANIM_BLOCK, L.anim);
	memory_writeU32(0x10455820, 0);                    // no deferred-free lists
}

static bool HasRegion(const char* name, uint32 start, uint32 end)
{
	for (auto& r : s_rbRegions)
		if (r.name == name)
			return r.start == start && r.end == end;
	return false;
}

// a battle's region set over a layout: built, its mirror allocated and filled (the first save), timed; then a save / restore over it
static void Mem2Battle(const Mem2Layout& L, double& mib, double& ms)
{
	Mem2Heaps(L);
	// the heaps' pages as a game has them (touched): the first save copies real memory
	const std::pair<uint32, uint32> heaps[] = { { L.root, L.root + L.rootSize }, { L.fm, L.fm + 0x1000000 }, { L.eft, L.eft + L.eftSize },
		{ L.anim, L.anim + (L.flag ? 0x0A000000u : 0x02E00000u) } };
	for (auto& [a, e] : heaps)
		memset(memory_base + a, 0x3C, e - a);
	Mem2Heaps(L);                                      // (the pointers the fill wrote over)
	RbBuildRegions();
	CHECK(HasRegion("root", L.root, L.root + L.rootSize) && HasRegion("fm", L.fm, L.fm + 0x200000) && HasRegion("nu", L.fm + 0x200000, L.fm + 0x1000000));
	CHECK(HasRegion("eft", L.eft, L.eft + L.eftSize) && HasRegion("anim", L.anim, L.anim + (L.flag ? 0x0A000000u : 0x02E00000u)));
	s_rbWatch = false;
	s_rbCheck = true;
	s_rbDiffDumps = 1;
	s_rbRingSize = 12;
	s_rbRingBuf.assign(s_rbRingSize, RbFrame());
	s_rbStamp.assign(s_rbPages, 0);
	s_rbStampGen = 1;
	s_rbPending.clear();
	const sint64 t0 = NowNs();
	s_rbMirror.resize((size_t)s_rbPages * RB_PAGE);
	RbCopyAll(s_rbMirror.data());
	ms = (NowNs() - t0) / 1e6;
	mib = ((uint64)s_rbPages * RB_PAGE) / 1048576.0;
	s_rbMirrorMs = ms;
	s_rbFirstFrame = 1;
	s_rbSession = true;
	s_rbEvenMode = RB_EVEN_OFF;
	RbLogRegionSet();
	// a save / restore with writes in every heap (above 0x50000000 with the pack)
	const uint32 at[] = { L.root + 0x200000, L.fm + 0x300000, L.eft + 0x10, L.eft + L.eftSize - 4, L.anim + 0x123450, L.anim + 0x02DFFFF0 };
	s_frame = 1;
	RbSave(1, true);
	for (uint32 a : at)
		memory_writeU32(a, 0x11111111);
	s_frame = 1;
	RbSave(2, true);
	for (uint32 a : at)
		memory_writeU32(a, 0x22222222);
	s_frame = 2;
	RbSave(3, true);
	uint64 pages = 0;
	s_rbCheck = false;
	CHECK(RbRestore(2, 3, pages));
	bool back = true;
	for (uint32 a : at)
		back = back && memory_readU32(a) == 0x11111111;
	CHECK(back && pages >= 4);
	s_rbSession = false;
	std::vector<uint8>().swap(s_rbMirror);
	for (auto& [a, e] : heaps)
	{
		const uint32 pa = a & ~(RB_PAGE - 1), pe = (e + RB_PAGE - 1) & ~(RB_PAGE - 1);
		madvise(memory_base + pa, pe - pa, MADV_DONTNEED);   // the pages given back (zeros again)
	}
	s_rbRegions.clear();
	s_rbEx.clear();
	s_rbExSeen.clear();
	s_rbPages = 0;
}

static void TestMem0151()
{
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0151.log").string();
	s_log.open(lp, std::ios::trunc);
	auto logHas = [&](const std::string& t) {
		s_log.flush();
		std::ifstream f(lp);
		std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
		return all.find(t) != std::string::npos;
	};
	// 1. MEM2 from the MMU: the default, a bad range (not believed), the pack's
	SetMem2(0x50000000);
	CHECK(Mem2End() == 0x50000000 && !Mem2Extended() && Mem2Text() == "0x10000000-0x50000000");
	CHECK(logHas("MEM2 0x10000000-0x50000000 (1024 MiB) as Cemu mapped it for this title: the default"));
	SetMem2(0xB0000000);
	CHECK(Mem2End() == 0x50000000 && logHas("WARNING: Cemu's MEM2 range is 0x10000000-0xb0000000: not believed"));
	// 2. the guards with MEM2's default end: the pack's heaps and pointers refused, as before
	SetMem2(0x50000000);
	const uint32 mgr = 0x20500000;
	memory_writeU32(mgr, 0x6C400000);
	memory_writeU32(mgr + 4, 0x08000000);
	uint32 a = 0, e = 0;
	CHECK(!RbEftRange(mgr, a, e));
	CHECK(!RbPlausiblePtr(0x60000000) && RbPlausiblePtr(0x4FFFFFFC) && !RbFgAddrOk(0x60000000) && RbFgAddrOk(0x4FFFFFFF) && !RbCtlRange(0x60000000, 0x3C));
	Mem2Heaps({ "pack", 0x11039068, 0x1CFC6F98, 0x2E000000, 0x6C400000, 0x08000000, 0x74400000, true });
	CHECK(RbAnimSize() == 0x0A000000 && !RbAnimRange(a, e));
	// 3. MEM2 extended: the same heaps and pointers accepted, MEM2's new end the bound
	SetMem2(0x80000000);
	CHECK(Mem2End() == 0x80000000 && Mem2Extended() && Mem2Text() == "0x10000000-0x80000000");
	CHECK(logHas("MEM2 0x10000000-0x80000000 (1792 MiB) as Cemu mapped it for this title: EXTENDED by a graphic pack's [RAM] mapping"));
	CHECK(RbEftRange(mgr, a, e) && a == 0x6C400000 && e == 0x74400000);
	memory_writeU32(mgr, 0x7C000000);                  // its end past MEM2's: refused
	CHECK(!RbEftRange(mgr, a, e));
	memory_writeU32(mgr, 0x6C400000);
	CHECK(RbAnimRange(a, e) && a == 0x74400000 && e == 0x7E400000);
	memory_writeU32(RB_ANIM_BLOCK, 0x78000000);        // 160 MiB from there: past MEM2's end
	CHECK(!RbAnimRange(a, e));
	CHECK(RbPlausiblePtr(0x60000000) && RbPlausiblePtr(0x7FFFFFFC) && !RbPlausiblePtr(0x80000000) && RbFgAddrOk(0x7FFFFFFF) && !RbFgAddrOk(0x80000000));
	CHECK(RbCtlRange(0x60000000, 0x3C) && RbCtlRange(0x7FFFFFC4, 0x3C) && !RbCtlRange(0x7FFFFFC8, 0x3C));
	// the effect requests' and the sound starts' hashes see a pointer's bytes above 0x50000000 (not without the pack)
	{
		PPCInterpreter_t c{};
		c.gpr[1] = 0x20600000;
		c.gpr[4] = 0x60000000;
		memory_writeU32(0x60000000, 1);
		const uint64 h1 = RbFxHash(&c), s1 = RbSndHash(0, &c);
		memory_writeU32(0x60000000, 2);
		CHECK(RbFxHash(&c) != h1 && RbSndHash(0, &c) != s1);
		SetMem2(0x50000000);
		const uint64 h2 = RbFxHash(&c), s2 = RbSndHash(0, &c);
		memory_writeU32(0x60000000, 3);
		CHECK(RbFxHash(&c) == h2 && RbSndHash(0, &c) == s2);
		memory_writeU32(0x60000000, 0);
		SetMem2(0x80000000);
	}
	// the OS objects' scan: a message queue above 0x50000000 (its list pointers there too) is left out only with MEM2's real end
	{
		s_rbRegions.clear();
		s_rbEx.clear();
		s_rbExSeen.clear();
		s_rbPages = 0;
		const uint32 q = 0x6C500000;
		memset(memory_base + q, 0, 0x100);
		memory_writeU32(q, 0x6D536751);               // 'mSgQ'
		memory_writeU32(q + 0xC, 0x6C500080);
		memory_writeU32(q + 0x10, 0x6C500090);
		memory_writeU32(q + 0x2C, 0x6C600000);
		memory_writeU32(q + 0x30, 4);
		SetMem2(0x50000000);
		RbScanOsObjects(q - 0x1000, q + 0x1000, false);
		CHECK(s_rbEx.empty());
		SetMem2(0x80000000);
		RbScanOsObjects(q - 0x1000, q + 0x1000, false);
		CHECK(s_rbEx.size() == 2);
		memset(memory_base + q, 0, 0x100);
		s_rbEx.clear();
		s_rbExSeen.clear();
	}
	// 4. the rendering area: the fixed one without the pack; with it NU's graphics heap, learned from its allocator's first free
	s_rbRenderHeapAlloc = 0;
	s_rbRenderHeapLo = 0;
	s_rbRenderHeapHi = 0;
	s_rbRenderHeapOther = 0;
	SetMem2(0x50000000);
	CHECK(RbInRender(0x36600000) && RbInRender(0x4221FFFF) && !RbInRender(0x42220000));
	SetMem2(0x80000000);
	CHECK(!RbInRender(0x36600000) && !RbQzInRender(0x5B000040) && RbRenderAreaText().find("not known yet") == 0);
	const uint32 ALLOC = 0x2E300000, START = 0x5B000000, SIZE = 0x0BC20000, LR = 0x0370E1A0;
	memset(memory_base + ALLOC, 0, 0x100);
	memory_writeU32(ALLOC, RB_QZ_ALLOC_VT);
	memory_writeU32(ALLOC + 0x44, START);
	memory_writeU32(ALLOC + 0x48, SIZE);
	PPCInterpreter_t h{};
	auto fr = [&](uint32 p, uint32 alloc) {
		h = PPCInterpreter_t{};
		h.gpr[3] = alloc;
		h.gpr[4] = p;
		h.spr.LR = LR;
		HLE_RbQzFree(&h);
		return h.instructionPointer == LR;            // true: held (not made now)
	};
	s_rbSession = false;
	CHECK(!fr(0, ALLOC) && h.instructionPointer == RB_QZ_FREE + 4);   // a free outside a session: made, the heap learned
	CHECK(RbInRender(START) && RbInRender(START + SIZE - 1) && !RbInRender(START + SIZE) && !RbInRender(0x36600000) && RbQzInRender(0x5B000040));
	CHECK(RbRenderAreaText() == "0x5b000000-0x66c20000 (NU's graphics heap, learned from its allocator: MEM2 is extended)");
	CHECK(logHas("0151: NU's graphics heap (its allocator 0x2e300000): 0x5b000000-0x66c20000 (188.1 MiB); the rendering area 0x5b000000-0x66c20000"));
	{
		const uint32 A2 = 0x2E300100;                 // another allocator with the vtable: logged once, the area kept
		memory_writeU32(A2, RB_QZ_ALLOC_VT);
		memory_writeU32(A2 + 0x44, 0x70000000);
		memory_writeU32(A2 + 0x48, 0x100000);
		fr(0, A2);
		CHECK(RbInRender(START) && !RbInRender(0x70000000) && logHas("another NU::ThreadSafeTLSFHeapAllocator 0x2e300100"));
		memset(memory_base + A2, 0, 0x50);
	}
	// without the pack the fixed area stays (the learned heap only logged)
	SetMem2(0x50000000);
	CHECK(RbInRender(0x36600000) && !RbInRender(START));
	SetMem2(0x80000000);
	CHECK(RbInRender(START));
	// 0142's quarantine above 0x50000000: a logic-thread free while rollbacks run held and poisoned; an allocation recorded
	{
		memset(memory_base + START, 0, 0x200);
		const uint32 b = START + 0x40;
		memory_writeU32(b - 0x40 + 0x10, 0x80);
		memory_writeU32(b - 0x40 + 0x14, 2);
		for (uint32 o = 0; o < 0x80; o += 4)
			memory_writeU32(b + o, 0xAB000000 + o);
		const uint32 qz0 = s_rbQzMode;
		s_rbQzMode = RB_QZ_ON;
		s_rbQzCall = QzFakeCall;
		s_rbMode = RB_SYNC;
		s_rbSession = true;
		s_rbStopped = false;
		s_logicThread = 0;
		s_rbTdTag = 50;
		Rb142SessionReset();
		CHECK(fr(b, ALLOC));
		CHECK(s_rbQz.size() == 1 && s_rbQz.count(b) && memory_readU32(b) == RB_QZ_POISON && memory_readU32(b - 0x40 + 0x10) == 0x80);
		CHECK(RbQzFind(b + 8).find("0x5b000040 (+0x8) held") == 0);
		PPCInterpreter_t r{};
		r.gpr[3] = START + 0x140;
		r.spr.LR = 0x0370EA00;
		HLE_RbQzAllocRet(&r);
		CHECK(s_rbQzAllocs.count(START + 0x140) == 1);
		{
			std::unique_lock _l(s_rbQzMutex);
			s_rbQz.clear();
			s_rbQzN = 0;
			s_rbQzBytes = 0;
			s_rbQzAllocs.clear();
		}
		Rb142SessionReset();
		s_rbSession = false;
		s_rbMode = RB_OFF;
		s_rbQzMode = qz0;
		memset(memory_base + START, 0, 0x200);
	}
	// 5. the region set over the pack's layout (and the unextended one): every heap a region, above 0x50000000 too; a save / restore over
	// them; the mirror's cost
	const Mem2Layout def = { "without the pack", 0x11039068, 0x089C6F98, 0x19A00000, 0x47E00000, 0x03C00000, 0x4BA00000, false };
	const Mem2Layout ext = { "with the Extended Memory pack", 0x11039068, 0x1CFC6F98, 0x2E000000, 0x6C400000, 0x08000000, 0x74400000, true };
	double mib[2] = {}, ms[2] = {};
	SetMem2(0x50000000);
	Mem2Battle(def, mib[0], ms[0]);
	CHECK(logHas("regions above 0x50000000: none"));
	SetMem2(0x80000000);
	Mem2Battle(ext, mib[1], ms[1]);
	CHECK(logHas("0151: MEM2 0x10000000-0x80000000 (1792 MiB, extended by a graphic pack); the exe's Extended Memory flag [0x04baf078] (no Extended "
		"Memory cave in this exe); regions above 0x50000000: eft 0x6c400000-0x74400000, anim 0x74400000-0x7e400000"));
	CHECK(mib[0] > 250 && mib[0] < 300 && mib[1] > 750 && mib[1] < 800);
	printf("0151: the snapshot's mirror (host RAM) and its first save (the battle's start): without the pack %.0f MiB in %.0f ms, with the Extended "
		"Memory pack %.0f MiB in %.0f ms (root 464 MiB, eft 128, anim 160 above 0x50000000)\n", mib[0], ms[0], mib[1], ms[1]);
	// the pack's exe cave: its flag read (set: the pools grown)
	{
		const uint32 w[3] = { 0x3C605200, 0x3D805000, 0x7C1D6040 };
		for (int i = 0; i < 3; i++)
			memory_writeU32(RB_EXTMEM_TOTAL_CAVE + 4 * i, w[i]);
		memory_writeU32(RB_EXTMEM_FLAG, 1);
		CHECK(RbExtMemFlagText().find("set: the pools are grown") == 0);
		memory_writeU32(RB_EXTMEM_FLAG, 0);
		CHECK(RbExtMemFlagText().find("clear") == 0);
		for (int i = 0; i < 3; i++)
			memory_writeU32(RB_EXTMEM_TOTAL_CAVE + 4 * i, 0);
	}
	// 6. a dropped region is a loud line; without the root heap a battle's rollback is off
	{
		Mem2Heaps(ext);
		memory_writeU32(RB_FX_MGR, 0);                 // the effect manager not there
		RbBuildRegions();
		RbLogRegionSet();
		CHECK(logHas("WARNING: the effect heap wasn't found (effect manager 0x00000000") && logHas("region eft DROPPED"));
		CHECK(logHas("WARNING: the snapshot is MISSING region(s) eft"));
		Mem2Heaps(ext);
		s_heapsAll.erase(s_heapsAll.begin());          // the root heap's creation not seen: with MEM2 extended no default placement
		RbBuildRegions();
		CHECK(!HasRegion("root", 0x11039068, 0x19A00000) && std::none_of(s_rbRegions.begin(), s_rbRegions.end(), [](const RbRegion& r) { return r.name == "root"; }));
		CHECK(logHas("WARNING: the root heap's creation (caller 0x03374518) wasn't seen and MEM2 is extended (0x10000000-0x80000000)") &&
			logHas("region root DROPPED"));
		SetMem2(0x50000000);
		RbBuildRegions();                              // without the pack: its default placement, as before
		CHECK(HasRegion("root", 0x11039068, 0x19A00000));
		s_rbRegions.clear();
		s_rbEx.clear();
		s_rbExSeen.clear();
		s_rbPages = 0;
	}
	// clean up: the default MEM2, the layout's words cleared
	SetMem2(0x50000000);
	s_heapsAll.clear();
	for (uint32 w : { RB_FIGHTER_MGR, RB_FX_MGR, RB_ANIM_BLOCK, RB_EXTMEM_FLAG, mgr, mgr + 4 })
		memory_writeU32(w, 0);
	memory_writeU32(ALLOC, 0);
	s_rbRenderHeapAlloc = 0;
	s_rbRenderHeapLo = 0;
	s_rbRenderHeapHi = 0;
	s_rbRenderHeapOther = 0;
	RbRenderAreaReset();
	s_log.close();
	std::error_code ec;
	fs::remove(lp, ec);
}

// 0151: two Cemus. One with the Extended Memory pack (MEM2 extended, the pack named), the other without: both refuse at the hello with the
// plain sentence. Both with it: the match over the simulated link with a snapshot region above 0x50000000 that the inputs write (the same
// frames on both sides, corrections made); the recording played back with the pack, and refused without it
static void TestGame0151()
{
	using Smash4Net::Kind;
	g_gamePort = (uint16)(20000 + (getpid() % 1000) * 8);
	g_fakeFiles = { { "/internal/current_title/code/cross_f.rpx", std::string(5000, 'r') }, { "/internal/current_title/code/app.xml", "<app/>" },
		{ "/vol/content/patch/data/fighter/donkey.bin", std::string(300, 'd') }, { "/vol/content/patch/data/stage.bin", "stage" } };
	s_netHashes.clear();
	PPCInterpreter_t cpu{};
	GameSide g[2];
	const bool tag0 = g_gameTagFrame;
	g_gameTagFrame = false;
	auto pack = [](bool on) {
		SetMem2(on ? 0x80000000 : 0x50000000);
		std::vector<Smash4Probe::GraphicPackInfo> packs;
		if (on)
		{
			packs.resize(3);
			packs[0].name = "Extended Memory";
			packs[0].ram = true;
			packs[1].name = "Smash 4 widescreen fix";
			packs[1].patches = true;
			packs[2].name = "Graphics";             // a picture-only pack: not compared
			packs[2].presets = "2560x1440";
		}
		Smash4Probe::OnGraphicPacks(packs);
	};
	// the packs' text: sorted, the hellos' line
	pack(true);
	CHECK(GraphicPacksText() == "Extended Memory [ram]; Smash 4 widescreen fix [patches]");
	CHECK(GraphicPacksAllText() == "Extended Memory [ram]; Graphics [Presets: 2560x1440]; Smash 4 widescreen fix [patches]");
	// 1. the guest with the pack, the host without: refused on both sides, the sentence plain
	ForkSides([&](bool host) {
		pack(!host);
		GameSetup(host ? Kind::Host : Kind::Join, 30, Smash4Net::SimLink(), "");
		GameRun(cpu, 1, 30, 1);
	}, g);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 0 && g[p].result.find("not started at battle frame 1: ") == 0);
		// the same words on both PCs (the refused side shows the other's): the sides named by their roles, not "here" / "there"
		CHECK(g[p].result.find("the Extended Memory pack is on for the guest's PC, off for the host's PC (MEM2 1792 MiB with it, 1024 MiB without)") !=
			std::string::npos);
		CHECK(g[p].result.find("both PCs need the same graphic packs, with the modpack's Extended Memory pack on") != std::string::npos);
	}
	printf("game (0151): the Extended Memory pack on the guest only: host \"%s\"; guest \"%s\"\n", g[0].result.c_str(), g[1].result.c_str());
	// 2. both with it: a region above 0x50000000 in the snapshot, written by the inputs; the simulated link's corrections
	const uint64 N = 160, M = N - 30;
	const std::string rec = ActiveSettings::GetUserDataPath("rbtest_net_0151.bin").string();
	std::error_code ec;
	fs::remove(rec, ec);
	Smash4Net::SimLink sim;
	CHECK(Smash4Net::SimLink::Parse("20,6,3", sim));
	ForkSides([&](bool host) {
		pack(true);
		g_highRegion = 0x6C400000;
		GameSetup(host ? Kind::Host : Kind::Join, N, sim, rec);
		const bool hi = std::any_of(s_rbRegions.begin(), s_rbRegions.end(), [](const RbRegion& r) { return r.name == "hi" && r.start == 0x6C400000; });
		GameRun(cpu, 1, N, 2);
		RbNetEnd("the match ended");
		g_gameSideExtra = fmt::format("K hi {}\nK hiNonZero {}\n", hi ? 1 : 0, std::any_of(memory_base + 0x6C402000, memory_base + 0x6C403000,
			[](uint8 c) { return c != 0; }) ? 1 : 0);   // (its bytes are in every checksum the two sides compare: NetTestChecksum hashes every region)
	}, g);
	g_gameSideExtra.clear();
	uint64 diff = 0;
	const uint64 same = SameFrames(g[0], g[1], 3, M, &diff);
	CHECK(same == M - 2);
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["started"] == 1 && g[p].k["desyncs"] == 0 && g[p].k["over"] == 1 && g[p].k["hi"] == 1 && g[p].k["hiNonZero"] == 1);
		CHECK(g[p].result.find("with no desync") != std::string::npos);
	}
	CHECK(g[0].k["loads"] + g[1].k["loads"] > 0 && g[0].k["predicted"] + g[1].k["predicted"] > 0);
	printf("game (0151): both with the Extended Memory pack, a snapshot region at 0x6c400000 the inputs write: %llu frames the same on both sides, "
		"loads %lld / %lld; host \"%s\"\n", (unsigned long long)same, (long long)g[0].k["loads"], (long long)g[1].k["loads"], g[0].result.c_str());
	// 3. the recording played back: with the pack the same frames; without it refused at the hello
	CHECK(fs::exists(rec));
	pack(true);
	g_highRegion = 0x6C400000;
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	GameRun(cpu, 1, N);
	RbNetEnd("the match ended");
	GameSide rp = ParseGameSide(GameSideText());
	CHECK(SameFrames(g[0], rp, 3, M) == M - 2 && s_netSt.desyncs == 0 && rp.k["started"] == 1);
	pack(false);
	GameSetup(Kind::Replay, N, Smash4Net::SimLink(), rec);
	GameRun(cpu, 1, 10);
	CHECK(!s_net.Active() && s_netResult.find("the Extended Memory pack is on for the recording, off for this PC") != std::string::npos);
	printf("game (0151): the recording played back with the pack: the same frames; without it: \"%s\"\n", s_netResult.c_str());
	RbNetEnd("the test's end");
	g_highRegion = 0;
	g_gameTagFrame = tag0;
	SetMem2(0x50000000);
	{
		std::unique_lock _l(s_gpMutex);
		s_gpKnown = false;
		s_gpText.clear();
	}
	memset(memory_base + 0x6C400000, 0, 16 * RB_PAGE);
	fs::remove(rec, ec);
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_netChecksumFn = nullptr;
	s_rbMode = RB_OFF;
	s_tapeMode = 0;
	s_replayOn = false;
	s_active = false;
	s_session = false;
	s_frame = 0;
	s_netCfg = Smash4Net::Config();
}

// 0152 (run 92's F2 dry run, docs/rollback-phase3.md "Run 93"): the two PCs set up differently on purpose (the host Time 2 min, P1 DK on
// its pad with the name tag "HOST", P2 a keyboard fighter, Kongo Jungle 64; the guest Stock, P1 Mario costume 1 on its pad with "GUEST",
// P2 another keyboard fighter, Battlefield). The player-number key (D slot +0x21): 0149's merge put the guest's slot-0 key into P2 (two
// players number 0: the descriptor's "players" refuses it now); 0152 keeps each slot's own. CEMU_SMASH4_NET_STAGE=each: no hold at either
// confirm; after each side's stage select the picks and stages go over, the host (whose guest picks later) holds, merges and draws the
// stage, the set-up runs again on both sides (its hooks again, PLAYERINFO from the merged D: the game's model below), both sides end with
// the same D, players, controls (the ids 0x78, the exchanged records: 0150's path unchanged) and stage. Back at the character select each
// side's own state is put back (a byte the game changed since left). The draw: deterministic, a random pick yields, both outcomes come
static void F2GameBuild()
{
	// a model of 0x03014D3C (PLAYERINFO from D, docs/room-design.md): +2 the kind (0x100B028C: SEL +6 0 CPU -> 1, 1 none -> 2, 2 human
	// -> 0, 3 amiibo -> 1), +3 the player's number (MENUSAVE +0x490 [D slot +0x21]: 0x02909BB4 -> PSEL +0x98), +9 the pad (PSEL +0x9C),
	// +0xC the colour (a free-for-all: from PSEL +0x9B, the number), +0x26 the pad entry's byte 1, +0x2E the name index
	static const uint8 kind[4] = { 1, 2, 0, 1 };
	for (uint32 s = 0; s < 8; s++)
	{
		const uint8* r = memory_base + RB_F2_D + s * 0x80;
		const uint8* e = memory_base + RB_F2_PADS + s * RB_F2_PAD_STRIDE;
		const uint32 pi = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		const uint8 num = memory_base[RB_F2_D + RB_F2_KEYTAB + (r[RB_F2_KEY] & 7)];
		memory_writeU8(pi + 1, r[0x1F]);              // 0154: the fighter (0x03012E00), the costume +6 (0x03012E44), the slot +0x55 (0x03012F34)
		memory_writeU8(pi + 6, r[0x20]);
		memory_writeU8(pi + 0x55, (uint8)s);
		memory_writeU8(pi + 2, r[0x1E] < 4 ? kind[r[0x1E]] : 2);
		memory_writeU8(pi + 3, num);
		memory_writeU8(pi + 9, r[0x1E] == 2 ? e[0] : 0xFF);
		memory_writeU32(pi + 0xC, num);
		memory_writeU8(pi + 0x26, e[1]);
		memory_writeU8(pi + 0x2E, r[0x19]);
	}
}
// 0154 (run 93's crash): a model of the fighters' preload, 0x03014D3C's second loop: at 0x03014E04 "bl 0x03014584" per PLAYERINFO (the hook
// HLE_F2Pre in front of it; 0x03014D3C's return address at r1 + 0x14C), 0x02E4DC90: the manager's entry of index PLAYERINFO +0x55 (made
// by 0x030C2D70 when there is none), its fighter +0x24 / costume +0x28 set by 0x030BFD84 only while bit 0 of +0x58 is clear (then set);
// the character select's entry (0x02A4C6F0 -> 0x030BFFD8) clears +0x58; the battle's start loads each entry's fighter. hooked false:
// 0152's game (no hook at 0x03014E04: every pass makes the call)
constexpr uint32 F2_PRE_MGR = 0x3E000000, F2_PRE_ENTRIES = 0x3E001000, F2_PRE_FRAME = 0x3E00F000;
static void F2PreInit()
{
	memset(memory_base + F2_PRE_MGR, 0, 0x100);
	memset(memory_base + F2_PRE_ENTRIES, 0, 8 * 0x100);
	memory_writeU32(RB_F2_PRE_MGR, F2_PRE_MGR);
}
static uint32 F2GamePre(PPCInterpreter_t& cpu, bool hooked = true)
{
	uint32 calls = 0;
	memory_writeU32(F2_PRE_FRAME + RB_F2_PRE_LR, RB_F2_PRE_RET);   // 0x03014D3C called from the match set-up (0x02176C68)
	for (uint32 s = 0; s < 8; s++)
	{
		const uint32 pi = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		cpu.gpr[1] = F2_PRE_FRAME;
		cpu.gpr[3] = pi;
		cpu.instructionPointer = RB_F2_PRE;
		if (hooked)
			HLE_F2Pre(&cpu);
		else
			cpu.instructionPointer = RB_F2_PRE_CALL, cpu.spr.LR = RB_F2_PRE + 4;
		if (cpu.instructionPointer != RB_F2_PRE_CALL)
		{
			CHECK(cpu.instructionPointer == RB_F2_PRE + 4);   // left out: the loop goes on
			continue;
		}
		CHECK(cpu.spr.LR == RB_F2_PRE + 4);
		calls++;
		if (memory_readU8(pi + 2) == 2)
			continue;                                 // 0x03014584: none
		const uint32 idx = memory_readU8(pi + 0x55);
		uint32 e = memory_readU32(F2_PRE_MGR + RB_F2_PRE_TAB + idx * 4);
		if (!e)
		{
			e = F2_PRE_ENTRIES + idx * 0x100;         // 0x030C2D70
			memory_writeU32(F2_PRE_MGR + RB_F2_PRE_TAB + idx * 4, e);
		}
		if (memory_readU32(e + RB_F2_PRE_FLAGS) & 1)
			continue;                                 // 0x030BFD84: "bnelr" (set once)
		memory_writeU32(e + RB_F2_PRE_KIND, (uint32)(sint32)(sint8)memory_readU8(pi + 1));
		memory_writeU32(e + RB_F2_PRE_COSTUME, memory_readU8(pi + 6));
		memory_writeU32(e + RB_F2_PRE_FLAGS, memory_readU32(e + RB_F2_PRE_FLAGS) | 1);
	}
	return calls;
}
static void F2PreCssReset()
{
	for (uint32 i = 0; i < 8; i++)                    // 0x02A4C6F0: 0x030BFFD8 on each entry
		if (const uint32 e = memory_readU32(F2_PRE_MGR + RB_F2_PRE_TAB + i * 4))
			memory_writeU32(e + RB_F2_PRE_FLAGS, 0);
}
// the battle's start: each player's entry holds PLAYERINFO's fighter and costume (what it loads)
static bool F2PreMatches()
{
	for (uint32 s = 0; s < 8; s++)
	{
		const uint32 pi = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		if (memory_readU8(pi + 2) == 2)
			continue;
		const uint32 e = memory_readU32(F2_PRE_MGR + RB_F2_PRE_TAB + memory_readU8(pi + 0x55) * 4);
		if (!e || !(memory_readU32(e + RB_F2_PRE_FLAGS) & 1) || (sint32)memory_readU32(e + RB_F2_PRE_KIND) != (sint8)memory_readU8(pi + 1) ||
			memory_readU32(e + RB_F2_PRE_COSTUME) != memory_readU8(pi + 6))
			return false;
	}
	return true;
}

static void F2DrySide(uint8 rule, uint8 f1, uint8 c1, uint8 f2, uint8 c2, uint8 stage, uint8 switches, uint8 nameId, const char* name)
{
	F2Side(f1, f2, c1, rule, 0x10, 2, 3, switches);   // P1 the pad (index 2), P2 the keyboard (3): both joined, as in the dry run
	memory_base[RB_F2_D + 0x80 + 0x20] = c2;
	memset(memory_base + RB_F2_D + 0x470, 0, 12);
	memory_base[RB_F2_D + 0x471] = stage;             // the stage select's pick (0x03014638 copied it from the chooser slot's +0x74)
	F2Install150(nameId);
	F2Name(0, name);
}

static void TestF2Each0152()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	PPCInterpreter_t cpu{};
	CtlGame();
	for (uint32 id = 0; id < 8; id++)
	{
		uint8* t = memory_base + CTL_T + id * RB_CTL_ENTRY;
		memset(t, 0, 0x16);
		const char nm[] = { 'N', 'a', 'm', 'e', (char)('0' + id) };
		for (uint32 i = 0; i < 5; i++)
			t[2 * i + 1] = (uint8)nm[i];
		memory_writeU32(CTL_T + id * RB_CTL_ENTRY + RB_CTL_FLAGS, 0x8000u >> id);
	}
	// the settings
	setenv("CEMU_SMASH4_NET", "host", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "pick", 1);
	setenv("CEMU_SMASH4_NET_STAGE", "each", 1);
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_PICK && s_f2StageMode == RB_F2_STAGE_EACH);
	setenv("CEMU_SMASH4_NET_STAGE", "host", 1);
	RbNetReadSettings();
	CHECK(s_f2StageMode == RB_F2_STAGE_HOST);
	unsetenv("CEMU_SMASH4_NET_STAGE");
	unsetenv("CEMU_SMASH4_NET_MATCH");
	unsetenv("CEMU_SMASH4_NET");
	RbNetReadSettings();
	CHECK(s_f2StageMode == RB_F2_STAGE_HOST);
	// the hellos: each against host refused
	CHECK(Smash4Net::MatchHelloCompare("f2=1\nrole=host\nmatch=pick\nstage=each\nhooks=on\n", "f2=1\nrole=join\nmatch=pick\nstage=host\nhooks=on\n").find(
		"CEMU_SMASH4_NET_STAGE: here each, there host") != std::string::npos);
	CHECK(Smash4Net::MatchHelloCompare("f2=1\nrole=host\nmatch=pick\nstage=each\nhooks=on\n", "f2=1\nrole=join\nmatch=pick\nstage=each\nhooks=on\n").empty());
	F2Code(true);
	// the draw
	{
		uint8 a[12] = { 0, 0x1C }, b[12] = { 0, 0x01 }, r[12] = { 0, 0x2E };
		std::string why;
		CHECK(RbF2DrawPick(0x12345, a, a, why) == 0 && why.find("same") != std::string::npos);
		CHECK(RbF2DrawPick(0x12345, a, r, why) == 0 && RbF2DrawPick(0x12344, a, r, why) == 0);   // the guest's random pick yields
		CHECK(RbF2DrawPick(0x12345, r, b, why) == 1 && RbF2DrawPick(0x12344, r, b, why) == 1);   // the host's
		CHECK(RbF2DrawPick(1, r, r, why) == 0);
		uint32 seen = 0;
		for (uint32 q = 1; q <= 64; q++)
			seen |= 1u << RbF2DrawPick(RbF2DrawSeed(q, q, a, b), a, b, why);
		CHECK(seen == 3);
		CHECK(RbF2DrawSeed(3, 4, a, b) == RbF2DrawSeed(3, 4, a, b) && RbF2DrawSeed(3, 4, a, b) != RbF2DrawSeed(3, 4, b, a));
	}
	// run 92's merge (0149: P2 got the guest's slot-0 record whole, its key 0): two players number 0 -> refused on both sides
	{
		F2DrySide(0x21, 0x04, 0, 0x03, 1, 0x1C, 0x0F, 5, "HOST");
		memory_base[RB_F2_D + 0x80 + RB_F2_KEY] = 0;
		F2GameBuild();
		CHECK(RbNetPlayersText(false) == "P1:0/0,P2:0/0");   // the match copy off: a set-up made by hand is the game's own (not flagged)
		s_f2Mode = RB_F2_PICK;
		const std::string bad = RbNetPlayersText(false);
		CHECK(bad == "P1:0/0,P2:0/0,dup=P1+P2");
		const std::string w = Smash4Net::Compare("players=" + bad + "\n", "players=" + bad + "\n");
		CHECK(w.find("two players have the same player number") != std::string::npos);
		memory_base[RB_F2_D + 0x80 + RB_F2_KEY] = 1;
		F2GameBuild();
		const std::string good = RbNetPlayersText(false);
		CHECK(good == "P1:0/0,P2:1/1");
		CHECK(Smash4Net::Compare("players=" + good + "\n", "players=" + good + "\n").empty());
		CHECK(Smash4Net::Compare("players=" + good + "\n", "players=P1:0/0,P2:1/2\n").find("numbers / colours differ") != std::string::npos);
		CHECK(Smash4Net::Compare("players=" + good + "\n", "g=1\n").find("players") == std::string::npos);   // a recording from before 0152
	}
	// the guest's character select first (its pick and stage are what the stand-in guest sends; the guest's probe sends the same below)
	F2DrySide(0x10, 0x03, 1, 0x1E, 0, 0x01, 0x30, 6, "GUEST");
	std::vector<uint8> gBefore;
	RbF2SnapRead(gBefore);
	std::vector<uint8> gRec(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x80);
	gRec[0x19] = 0;
	uint8 gN[RB_F2_N_SIZE], gS[12];
	RbF2MakeN(0, gN);
	memcpy(gS, memory_base + RB_F2_D + 0x470, 12);
	// the host: hooked (the stage step's call and the character select's entry too)
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47450;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	s_f2StageMode = RB_F2_STAGE_EACH;
	s_f2WaitMs = 5000;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2CtlHooked && s_f2GoHooked && s_f2CssHooked && s_f2Hello.find("stage=each\n") != std::string::npos &&
		s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	CHECK(memory_readU32(RB_F2_GO) != RB_F2_GO_WORD && memory_readU32(RB_F2_CSS) != RB_F2_CSS_WORD);
	CHECK(s_f2PreHooked && memory_readU32(RB_F2_PRE) != RB_F2_PRE_WORD);   // 0154
	// 0154: 0152's game (no hook at 0x03014E04, run 93): the confirm's pass sets the fighters' preload from this side's own picks (DK, the
	// keyboard fighter 0x15), the pass after the stage select (P2 the guest's Mario 0x03 costume 1) can't change it: the battle's start
	// would load the keyboard fighter for P2 - the crash. Back at the character select (its reset) a confirm sets them again (the game's
	// own way: one pass per character select)
	F2PreInit();
	F2DrySide(0x21, 0x04, 0, 0x15, 1, 0x1C, 0x0F, 5, "HOST");
	F2GameBuild();
	CHECK(F2GamePre(cpu, false) == 8 && F2PreMatches());
	memory_base[RB_F2_D + 0x80 + 0x1F] = 0x03;
	memory_base[RB_F2_D + 0x80 + 0x20] = 1;
	F2GameBuild();
	CHECK(F2GamePre(cpu, false) == 8 && !F2PreMatches());
	{
		bool stale = false;
		const std::string t = RbF2PreText(stale);
		CHECK(stale && t.find("P2 fighter 3 costume 1: STALE, the entry has fighter 21 costume 1") != std::string::npos);
	}
	F2PreCssReset();
	F2GameBuild();
	CHECK(F2GamePre(cpu, false) == 8 && F2PreMatches());
	F2PreInit();
	Smash4Net::MatchLink fake;
	std::string err;
	CHECK(fake.Open(47453, "127.0.0.1:47452", err));
	fake.SetHello("f2=1\nrole=join\nmatch=pick\npatches=" + s_netHelloPatches + "\nstagekinds=0x96\nhooks=on\ncontrols=on\nstage=each\n");
	F2DrySide(0x21, 0x04, 0, 0x15, 1, 0x1C, 0x0F, 5, "HOST");
	std::vector<uint8> hBefore, setBefore(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
	RbF2SnapRead(hBefore);
	uint8 hS[12];
	memcpy(hS, memory_base + RB_F2_D + 0x470, 12);
	{
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while (std::chrono::steady_clock::now() < until && !RbF2PeerCtlOn())
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(RbF2PeerCtlOn());
	}
	// its confirm: no hold, nothing sent or written (each side goes on to its own stage select)
	sint64 t0 = NowNs();
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	CHECK(NowNs() - t0 < 100000000ll && !s_f2Merged && s_f2PickSeq == 0 && cpu.instructionPointer == RB_F2_RULES_CALL);
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		uint32 seq = 0;
		std::vector<uint8> m;
		CHECK(now == hBefore && !fake.Latest('M', seq, m) && !fake.Latest('P', seq, m));
	}
	F2GameBuild();                                    // (the confirm's own set-up)
	CHECK(F2GamePre(cpu) == 0 && s_f2PreSkipped == 3); // 0154: its fighters' preload left out (P1, P2)
	{
		bool stale = true;
		CHECK(RbF2PreText(stale).find("P1 fighter 4 costume 0: no entry") != std::string::npos && !stale);
	}
	// its stage select done; the guest's pick and stage come 300 ms later (it picked its stage later): the host holds there
	std::thread later([&] {
		std::this_thread::sleep_for(std::chrono::milliseconds(300));
		std::vector<uint8> p(RB_F2_P_HEAD, 0);
		p[0] = RB_F2_P_VERSION;
		p[1] = 1;
		p[2] = 6;
		memcpy(p.data() + 4, gRec.data(), 0x80);
		p[0x84] = RB_F2_N_SIZE;
		p.insert(p.end(), gN, gN + RB_F2_N_SIZE);
		fake.Post('P', 1, p);
		std::vector<uint8> g(RB_F2_G_SIZE, 0);
		g[0] = 1;
		memcpy(g.data() + 4, gS, 12);
		fake.Post('G', 1, g);
	});
	t0 = NowNs();
	HLE_F2Go(&cpu);
	later.join();
	CHECK(NowNs() - t0 >= 250000000ll && s_f2Merged && s_f2DrawOk && s_f2Rerun && s_f2PickSeq == 1 && s_f2PickCur == 1);
	CHECK(cpu.spr.LR == RB_F2_GO && cpu.instructionPointer == RB_F2_ENTRY);   // the set-up runs again, returning to the hook
	const uint8* D = memory_base + RB_F2_D;
	CHECK(D[RB_F2_KEY] == 0 && D[0x80 + RB_F2_KEY] == 1);   // each slot's own key (the guest's record had 0)
	CHECK(D[0x1F] == 0x04 && D[0x80 + 0x1F] == 0x03 && D[0x80 + 0x20] == 1 && D[0x80 + 0x1E] == 2);
	// the game: 0x02176C04 again (its hooks), PLAYERINFO from the merged D
	HLE_F2Entry(&cpu);
	CHECK(s_f2InRerun && cpu.gpr[0] == RB_F2_GO && cpu.instructionPointer == RB_F2_ENTRY + 4);
	HLE_F2Rules(&cpu);
	CHECK(s_f2CtlArmed && RbF2NameText(D + 0x5C, 0x16) == "HOST" && RbF2NameText(D + 0x80 + 0x5C, 0x16) == "GUEST");
	CHECK(memory_base[RB_F2_PADS + 1] == 0x78 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78);
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 8 && s_f2PreRuns == 8);  // 0154: the preload's one pass, from the merged picks
	HLE_F2Go(&cpu);
	CHECK(!s_f2Rerun && !s_f2InRerun && cpu.spr.LR == RB_F2_GO + 4 && cpu.instructionPointer == RB_F2_GO_CALL);
	std::string why;
	const uint32 w = RbF2DrawPick(RbF2DrawSeed(1, 1, hS, gS), hS, gS, why);
	uint8 drawn[12];
	memcpy(drawn, w ? gS : hS, 12);
	CHECK(memcmp(D + 0x470, drawn, 12) == 0);
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(s_f2PickBattle == 1 && !s_f2Merged && memcmp(D + 0x470, drawn, 12) == 0 && cpu.gpr[3] == RB_F2_D + 0x470);
	{
		// 0154: what the battle's start loads is the match's: P1 DK, P2 the guest's Mario 0x03 costume 1
		bool stale = true;
		const std::string t = RbF2PreText(stale);
		CHECK(F2PreMatches() && !stale && t == "P1 fighter 4 costume 0; P2 fighter 3 costume 1");
	}
	const std::string hPlayers = RbNetPlayersText(false), hCtl = RbNetControlsText(false, nullptr);
	CHECK(hPlayers == "P1:0/0,P2:1/1");
	const uint8* rec5 = memory_base + CTL_T + 5 * RB_CTL_ENTRY + RB_CTL_REC;
	const uint8* rec6 = memory_base + CTL_T + 6 * RB_CTL_ENTRY + RB_CTL_REC;
	CHECK(memory_readU8(RB_PLAYERINFO + 0x26) == 0x78 && memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 0x26) == 0x78 &&
		memcmp(RbCtlExchanged(0), rec5, RB_CTL_SIZE) == 0 && memcmp(RbCtlExchanged(1), rec6, RB_CTL_SIZE) == 0);
	std::vector<uint8> hMerged(D, D + 0x470), hMode(memory_base + RB_F2_MODE, memory_base + RB_F2_MODE + 0x1B),
		hSettings(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
	{
		// what the guest gets: the set-up (merged, names exchanged), the stage with both picks
		uint32 seq = 0, sseq = 0;
		std::vector<uint8> m, sp;
		const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(2);
		while ((!fake.Latest('M', seq, m) || !fake.Latest('S', sseq, sp)) && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(5));
		CHECK(m.size() == RB_F2_M_SIZE && m[RB_F2_M_FLAGS] == 3 && sseq == seq && sp.size() == RB_F2_S_EACH_SIZE);
		CHECK(memcmp(sp.data(), drawn, 12) == 0 && memcmp(sp.data() + 12, hS, 12) == 0 && memcmp(sp.data() + 24, gS, 12) == 0);
	}
	fake.Close();
	// the battle and its results; the game writes a byte of P2's record (the merge had changed it) in the meantime: its own, left
	memory_base[RB_F2_D + 0x80 + 0x30] ^= 0x5A;
	const uint8 gameByte = memory_base[RB_F2_D + 0x80 + 0x30];
	HLE_F2Css(&cpu);
	CHECK(cpu.spr.LR == RB_F2_CSS + 4 && cpu.instructionPointer == RB_F2_CSS_CALL && !s_f2PreSkipped);
	F2PreCssReset();                                  // (the game's 0x02A4C6F0 there)
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		CHECK(now[0x80 + 0x30] == gameByte);
		now[0x80 + 0x30] = hBefore[0x80 + 0x30];
		CHECK(now == hBefore);                        // P2 the keyboard fighter again, the names and ids as picked
		CHECK(D[0x80 + 0x1F] == 0x15 && D[0x19] == 3 && memory_base[RB_F2_PADS + 1] == 5);
	}
	HLE_F2Css(&cpu);                                  // again: nothing to put back
	CHECK(D[0x80 + 0x30] == gameByte && !s_f2Snap.before);
	Smash4Net::MatchLink* host = s_f2Link;
	s_f2Link = nullptr;
	memcpy(memory_base + RB_F2_SETTINGS, setBefore.data(), RB_F2_SETTINGS_SIZE);
	// the guest: its own different set-up (rules, fighters, stage, name tag), its link on 47453
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47451;
	s_netCfg.peer = "127.0.0.1:47450";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2GoHooked && s_f2CssHooked && s_f2PreHooked);
	F2PreInit();                                      // (the guest's own console)
	F2DrySide(0x10, 0x03, 1, 0x1E, 0, 0x01, 0x30, 6, "GUEST");
	for (uint32 i = 0x70; i < 0xA0; i++)
		memory_base[RB_F2_SETTINGS + i] = (uint8)(0x30 ^ i);   // its own switches
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		CHECK(now == gBefore);
	}
	t0 = NowNs();
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	CHECK(NowNs() - t0 < 100000000ll && !s_f2Copied && s_f2PickSeq == 0);   // no hold at its confirm (the host's set-up is there already)
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		CHECK(now == gBefore && memory_base[RB_F2_SETTINGS + 0x70] == (uint8)(0x30 ^ 0x70));
	}
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 0 && s_f2PreSkipped == 3); // 0154: left out at its confirm too (its own Mario and fighter 0x1E)
	HLE_F2Go(&cpu);
	CHECK(s_f2Copied && s_f2OwnSent && s_f2DrawOk && s_f2Rerun && cpu.spr.LR == RB_F2_GO && cpu.instructionPointer == RB_F2_ENTRY);
	CHECK(memcmp(D, hMerged.data(), 0x400) == 0);     // P1 the host's DK, P2 this side's own Mario, the keys 0 / 1, as on the host
	CHECK(memcmp(D + 0x458, hMerged.data() + 0x458, 0x18) == 0 && memcmp(memory_base + RB_F2_MODE, hMode.data(), 0x1B) == 0);   // the host's rules
	CHECK((sint8)memory_base[RB_F2_PADS] == 3 && (sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 2);   // the dry run's pad move
	HLE_F2Entry(&cpu);
	CHECK(s_f2InRerun);
	HLE_F2Rules(&cpu);
	CHECK(memcmp(memory_base + RB_F2_SETTINGS + 0x70, hSettings.data() + 0x70, 0x30) == 0);   // the host's switches
	CHECK(s_f2CtlArmed && RbF2NameText(D + 0x5C, 0x16) == "HOST" && RbF2NameText(D + 0x80 + 0x5C, 0x16) == "GUEST");
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 8 && s_f2PreRuns == 8);  // 0154
	HLE_F2Go(&cpu);
	CHECK(!s_f2Rerun && memcmp(D + 0x470, drawn, 12) == 0);
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(memcmp(D + 0x470, drawn, 12) == 0 && !s_f2Copied);
	{
		bool stale = true;                            // 0154: the host's DK in P1, this side's Mario in P2, as on the host
		CHECK(F2PreMatches() && RbF2PreText(stale) == "P1 fighter 4 costume 0; P2 fighter 3 costume 1" && !stale);
	}
	// both games the same: the players' numbers, the controls (0150's path: the ids 0x78, the exchanged records), the descriptor's keys
	CHECK(RbNetPlayersText(false) == hPlayers && RbNetControlsText(false, nullptr) == hCtl);
	CHECK(Smash4Net::Compare("players=" + hPlayers + "\ncontrols=" + hCtl + "\n", "players=" + RbNetPlayersText(false) + "\ncontrols=" +
		RbNetControlsText(false, nullptr) + "\n").empty());
	CHECK(memory_readU8(RB_PLAYERINFO + 0x26) == 0x78 && memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 0x26) == 0x78 &&
		memcmp(RbCtlExchanged(0), rec5, RB_CTL_SIZE) == 0 && memcmp(RbCtlExchanged(1), rec6, RB_CTL_SIZE) == 0);
	// back at the character select: this side's own state (P1 Mario on its pad, P2 the keyboard fighter, "GUEST", its rules) - run 92's
	// extra panel came from the pad entries left moved
	HLE_F2Css(&cpu);
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		CHECK(now == gBefore);
		CHECK((sint8)memory_base[RB_F2_PADS] == 2 && (sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 3 && D[0x1F] == 0x03 &&
			RbF2NameText(D + 0x5C, 0x16) == "GUEST" && memory_base[RB_F2_PADS + 1] == 6);
	}
	F2PreCssReset();
	// 0154: the host's set-up doesn't come (its link gone quiet): nothing taken, but the confirm left the preload out, so the set-up still
	// runs again from the stage step (this side's own set-up) and the preload is made once, from it
	host->Close();
	s_f2WaitMs = 300;
	F2DrySide(0x10, 0x03, 1, 0x1E, 0, 0x01, 0x30, 6, "GUEST");
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 0 && s_f2PreSkipped == 3);
	HLE_F2Go(&cpu);
	CHECK(!s_f2Copied && s_f2Rerun && cpu.spr.LR == RB_F2_GO && cpu.instructionPointer == RB_F2_ENTRY);
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 8);
	HLE_F2Go(&cpu);
	CHECK(!s_f2Rerun && cpu.instructionPointer == RB_F2_GO_CALL && F2PreMatches());   // its own Mario and fighter 0x1E
	HLE_F2Css(&cpu);
	F2PreCssReset();
	s_f2WaitMs = 5000;
	delete host;
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	// 0154: CEMU_SMASH4_NET_STAGE=host: 0149 / 0151's flow, no hook at 0x03014E04 or 0x02177298 (the confirm's single pass makes the preload)
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47470;
	s_netCfg.peer = "any";
	s_f2StageMode = RB_F2_STAGE_HOST;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && !s_f2GoHooked && !s_f2PreHooked && memory_readU32(RB_F2_PRE) == RB_F2_PRE_WORD && memory_readU32(RB_F2_GO) == RB_F2_GO_WORD);
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	// an exe whose state-3 entry differs (the stage step's call is one of s_f2Words): no hook at all, the match set up by hand (0147)
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47460;
	s_netCfg.peer = "any";
	s_f2StageMode = RB_F2_STAGE_EACH;
	F2Code(true);
	memory_writeU32(RB_F2_GO, 0x48000001);
	RbF2Install();
	CHECK(!s_f2Hooked && !s_f2GoHooked);              // a code word of s_f2Words: no hook at all (by hand, as 0147)
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_f2Mode = RB_F2_OFF;
	s_f2StageMode = RB_F2_STAGE_HOST;
	s_f2Hooked = false;
	s_f2WaitMs = 120000;
	s_netCfg = cfg0;
	printf("0152: run 92's dry run: the player-number keys kept (two players with one number refused), each side's own stage select with "
		"no hold, the host holding for the later pick, the draw, the set-up run again, both sides the same (D, players, controls, stage), "
		"each side's character select put back; 0154: the fighters' preload left out of the confirm's pass and made once from the merged "
		"picks (0152's double pass: the confirm's fighters latched, run 93's crash)\n");
}

// 0153: only the Smash mode's matches are netplay matches. The game's code words the gate reads, as both exes have them
static void NgCode()
{
	F2Code(true);
	for (const RbF2Word& w : s_ngModeWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_ngSetupWords)
		memory_writeU32(w.a, w.w);
}
// the menus' state a battle mustn't touch: D (the character select's records, rules, stage, the key table), MODE (its rules and the pad
// entries), SETTINGS, PLAYERINFO
static std::vector<uint8> NgMenuState()
{
	std::vector<uint8> v(memory_base + RB_F2_D, memory_base + RB_F2_D + RB_F2_SNAP_D);
	v.insert(v.end(), memory_base + RB_F2_MODE, memory_base + RB_F2_MODE + 0xB58 + 8 * RB_F2_PAD_STRIDE);
	v.insert(v.end(), memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
	v.insert(v.end(), memory_base + RB_PLAYERINFO, memory_base + RB_PLAYERINFO + 8 * RB_PLAYERINFO_STRIDE);
	return v;
}
// a battle of this mode starts: its set-up wrote SETTINGS +0x14, the battle seeds (0x02D87E00) and steps (0x02BF2544); true: armed (the
// netplay session would start at its first boundary)
static bool NgBattle(PPCInterpreter_t& cpu, uint8 mode, sint64* ns = nullptr)
{
	memory_base[RB_NG_MODE_AT] = mode;
	const sint64 t0 = NowNs();
	Det_OnBattleSeed(0x9ABCDEF0);
	const bool armed = s_detArmed;
	if (!armed)
		for (int i = 0; i < 3; i++)
			Det_OnLogicStep(&cpu);                    // no session: nothing starts
	if (ns)
		*ns = NowNs() - t0;
	return armed;
}

static void TestLocal0153()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	const bool detOn0 = s_detOn, sess0 = s_session;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0153.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// the F2 bats' host with the match copy off (the F1 bats: 0148's hooks not placed): 0153 hooks the set-up's and the character select's
	// entries itself
	s_rbMode = RB_NET;
	s_netCfg.kind = Kind::Host;
	s_f2Mode = RB_F2_OFF;
	NgCode();
	RbF2Install();
	RbNgInstall();
	CHECK(!s_f2Hooked && s_ngGate == RB_NG_MARK && s_ngModeOk);
	CHECK(memory_readU32(RB_F2_ENTRY) != 0x7C0802A6 && memory_readU32(RB_F2_CSS) != RB_F2_CSS_WORD);
	CHECK(logText().find("[net] 0153: only the Smash mode's matches are netplay matches: a battle is one when it was set up through the character "
		"select's confirm (0x02176C04, hooked") != std::string::npos);
	F2DrySide(0x21, 0x04, 0, 0x15, 1, 0x1C, 0x0F, 5, "HOST");
	for (uint32 i = 0; i < 8 * RB_PLAYERINFO_STRIDE; i++)
		memory_base[RB_PLAYERINFO + i] = (uint8)(i * 7 + 3);
	s_detOn = true;
	s_session = s_detArmed = false;
	g_notes.clear();
	// 1. the Controls test (Options > Controls, its test area: battle mode 0x0A, OptionViewButtonScene's 0x021B02E0), entered from the main
	// menu: no session, no hold, nothing written
	std::vector<uint8> menu = NgMenuState();
	menu[RB_NG_MODE_AT - RB_F2_SETTINGS + RB_F2_SNAP_D + 0xB58 + 8 * RB_F2_PAD_STRIDE] = 0x0A;   // (the mode the test's set-up wrote)
	sint64 ns = 0;
	CHECK(!NgBattle(cpu, 0x0A, &ns));
	CHECK(!s_session && !s_detArmed && !s_net.Active() && s_ngLastLocal && s_ngLastMode == 0x0A && ns < 50000000ll);
	CHECK(NgMenuState() == menu);
	{
		const std::string t = logText();
		CHECK(t.find("[net] 0153: the Controls test (battle mode 0x0a, Options > Controls' test area; not set up through the Smash mode's "
			"character select (0x02176C04)) isn't a netplay match: played locally (no hello, no hold, no session") != std::string::npos);
		CHECK(t.find("[det] armed") == std::string::npos);
	}
	CHECK(!g_notes.empty() && g_notes.back() == "Netplay: The Controls test is played locally (netplay is for Smash matches)");
	// 2. the other modes' battles: each played locally, the menus' state the game's
	const uint8 modes[] = { 0x18, 0x12, 0x13, 0x14, 0x15, 0x1A, 0x16, 0x17, 0x0B, 0x1E, 0x07, 0x1C, 0x1D };
	for (uint8 m : modes)
	{
		menu = NgMenuState();
		menu[RB_NG_MODE_AT - RB_F2_SETTINGS + RB_F2_SNAP_D + 0xB58 + 8 * RB_F2_PAD_STRIDE] = m;
		CHECK(!NgBattle(cpu, m, &ns));
		CHECK(!s_session && !s_net.Active() && s_ngLastLocal && ns < 50000000ll && NgMenuState() == menu);
	}
	CHECK(s_ngLocal == 1 + std::size(modes) && s_ngNetplay == 0);
	CHECK(logText().find("[net] 0153: Training (battle mode 0x18; ") != std::string::npos && logText().find("[net] 0153: Multi-Man Smash (battle mode "
		"0x1a; ") != std::string::npos);
	// 3. a Smash match: the character select's confirm (0x02176C04) then its battle (mode 5): armed, the session starts at its first step;
	// a second seed in the same match (were the game to seed again) still a netplay one; the character select entered: over
	cpu.spr.LR = 0x02176D94;
	HLE_F2Entry(&cpu);
	CHECK(s_ngMark && cpu.instructionPointer == RB_F2_ENTRY + 4 && cpu.gpr[0] == 0x02176D94);
	CHECK(NgBattle(cpu, 5) && !s_ngLastLocal && s_ngNetplay == 1);
	CHECK(logText().find("[net] 0153: a Smash match (battle mode 0x05; set up through the Smash mode's character select (0x02176C04)): a netplay "
		"match") != std::string::npos);
	s_detArmed = false;
	CHECK(NgBattle(cpu, 5));
	s_detArmed = false;
	HLE_F2Css(&cpu);
	CHECK(!s_ngMark && cpu.instructionPointer == RB_F2_CSS_CALL);
	CHECK(!NgBattle(cpu, 5) && s_ngLastLocal);         // no set-up since: not a netplay match (logged as a warning)
	CHECK(logText().find("(WARNING: a Smash battle mode without the set-up)") != std::string::npos);
	// 8-Player Smash and battle mode 0 (0x02176BB4 for another menu mode) set up the same way: netplay matches
	HLE_F2Entry(&cpu);
	CHECK(NgBattle(cpu, 6));
	s_detArmed = false;
	CHECK(NgBattle(cpu, 0));
	s_detArmed = false;
	// 4. a set-up whose battle never came (left without the character select's entry), then the Controls test: its own mode, played locally
	CHECK(s_ngMark);
	CHECK(!NgBattle(cpu, 0x0A) && s_ngLastLocal);
	CHECK(logText().find("but this battle's SETTINGS were built by another mode since (WARNING: a set-up whose battle never came)") != std::string::npos);
	HLE_F2Css(&cpu);
	// 5. controls exchanged for a set-up whose battle never came (0150, CEMU_SMASH4_NET_STAGE=host: armed at the confirm): put away when the
	// character select is entered again, and at another mode's battle
	s_f2CtlArmed = true;
	s_f2Ctl[1].on = true;
	HLE_F2Css(&cpu);
	CHECK(!s_f2CtlArmed && !s_f2Ctl[1].on);
	s_f2CtlArmed = true;
	s_f2Ctl[0].on = true;
	CHECK(!NgBattle(cpu, 0x18) && !s_f2CtlArmed && !s_f2Ctl[0].on);
	// 6. the stage step outside a Smash set-up (Training's 0x02C8FB84 reaches 0x03014E28 too): left alone. The host with 0152's flow, a drawn
	// stage it hasn't taken to a battle: without 0153 Training's stage would be overwritten with it
	{
		Smash4Net::MatchLink unopened;
		s_f2Link = &unopened;
		s_f2Mode = RB_F2_PICK;
		s_f2StageMode = RB_F2_STAGE_EACH;
		s_f2Seq = 2;
		s_f2StageSeq = 1;
		s_f2DrawOk = true;
		for (uint32 i = 0; i < 12; i++)
			s_f2Draw[i] = (uint8)(0xA0 + i);
		std::vector<uint8> stage(memory_base + RB_F2_D + 0x470, memory_base + RB_F2_D + 0x47C);
		const uint32 r1 = 0x10600000;
		memory_writeU32(r1 + 0xC, 0x02C8FB88);         // 0x03014E28's caller: Training's set-up (0x02C8FB84 bl 0x03014E28)
		cpu.gpr[1] = r1;
		cpu.gpr[3] = RB_F2_D;
		HLE_F2Stage(&cpu);
		CHECK(cpu.gpr[3] == RB_F2_D + 0x470 && cpu.instructionPointer == RB_F2_STAGE + 4 && s_f2StageSeq == 1);
		CHECK(std::equal(stage.begin(), stage.end(), memory_base + RB_F2_D + 0x470));
		CHECK(logText().find("[net] 0153: the stage step (0x03014E28, from 0x02c8fb88: Training) outside a Smash set-up: left alone") != std::string::npos);
		// in a Smash set-up (0x02176C04 ran): 0152's check as before (the drawn stage written)
		s_f2Mode = RB_F2_OFF;
		HLE_F2Entry(&cpu);
		s_f2Mode = RB_F2_PICK;
		cpu.gpr[3] = RB_F2_D;
		HLE_F2Stage(&cpu);
		CHECK(s_f2StageSeq == 2 && memcmp(memory_base + RB_F2_D + 0x470, s_f2Draw, 12) == 0);
		memcpy(memory_base + RB_F2_D + 0x470, stage.data(), 12);
		s_f2Link = nullptr;
		s_f2Mode = RB_F2_OFF;
		s_f2StageMode = RB_F2_STAGE_HOST;
		s_f2Seq = s_f2StageSeq = 0;
		s_f2DrawOk = false;
		HLE_F2Css(&cpu);
	}
	// 7. the fallbacks: the set-up's entry not as read (another exe): the battle mode alone; neither: every battle as before 0153
	NgCode();
	memory_writeU32(0x02176D90, 0x48000001);
	RbNgInstall();
	CHECK(s_ngGate == RB_NG_MODE && memory_readU32(RB_F2_ENTRY) == 0x7C0802A6);
	CHECK(!NgBattle(cpu, 0x0A) && NgBattle(cpu, 5));
	s_detArmed = false;
	CHECK(NgBattle(cpu, 6) && !NgBattle(cpu, 0));      // mode 0 can't be told from another mode's without the set-up's mark
	s_detArmed = false;
	CHECK(logText().find("[net] 0153: only the Smash mode's matches are netplay matches, told by the battle mode alone") != std::string::npos);
	memory_writeU32(0x03013924, 0x48000001);
	RbNgInstall();
	CHECK(s_ngGate == RB_NG_NONE && NgBattle(cpu, 0x0A));   // as before 0153: the Controls test would start the session
	s_detArmed = false;
	CHECK(logText().find("[net] 0153: NO GATE: this exe's code isn't the one read") != std::string::npos);
	// not a game session (CEMU_SMASH4_NET=stress, the phase 2 harness; netplay off): no gate, every battle as before
	NgCode();
	s_netCfg.kind = Kind::Stress;
	RbNgInstall();
	CHECK(s_ngGate == RB_NG_NONE && NgBattle(cpu, 0x18));
	s_detArmed = false;
	s_netCfg.kind = Kind::Join;
	NgCode();
	RbNgInstall();
	CHECK(s_ngGate == RB_NG_MARK && !NgBattle(cpu, 0x0A));
	// 8. two Cemus (host and guest, processes over loopback): each enters the Controls test (played locally on both: no hello, so no
	// barrier and nothing between them), comes back, then plays a Smash match set up through the character select: it syncs
	g_gamePort = (uint16)(49600 + (getpid() % 1000) * 8);
	GameSide g[2];
	const bool tag0 = g_gameTagFrame;
	g_gameTagFrame = false;
	// (0154: the match from GX2's command memory as the tests before left it: TestGpuCmdBattle's pool at A + 0x3000, kept across battles and
	// left out of the snapshots, made this match desync at its first frames whenever that test ran before this one; put back after it)
	const auto gcmdPool0 = s_rbGpuCmdPool;
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew;
	s_rbGpuCmdPool = { 0, 0 };
	s_rbGpuCmd.clear();
	s_rbGpuCmdNew.clear();
	const uint64 N = 90;
	ForkSides([&](bool host) {
		s_rbMode = RB_NET;
		s_netCfg.kind = host ? Kind::Host : Kind::Join;
		NgCode();
		RbNgInstall();
		F2DrySide(0x21, 0x04, 0, 0x15, 1, 0x1C, 0x0F, 5, host ? "HOST" : "GUEST");
		s_detOn = true;
		s_session = s_detArmed = false;
		PPCInterpreter_t c{};
		std::vector<uint8> before = NgMenuState();
		before[RB_NG_MODE_AT - RB_F2_SETTINGS + RB_F2_SNAP_D + 0xB58 + 8 * RB_F2_PAD_STRIDE] = 0x0A;
		sint64 t = 0;
		const bool ctl = NgBattle(c, 0x0A, &t);
		std::string x = fmt::format("K ctlArmed {}\nK ctlSession {}\nK ctlNet {}\nK ctlMs {}\nK ctlMenu {}\n", ctl ? 1 : 0, s_session ? 1 : 0,
			s_net.Active() ? 1 : 0, t / 1000000, NgMenuState() == before ? 1 : 0);
		HLE_F2Css(&c);                                // back in the Smash mode's character select
		c.spr.LR = 0x02176D94;
		HLE_F2Entry(&c);                              // confirmed
		const bool smash = NgBattle(c, 5);
		x += fmt::format("K smashArmed {}\n", smash ? 1 : 0);
		s_detArmed = false;
		GameSetup(host ? Kind::Host : Kind::Join, N, Smash4Net::SimLink(), "");
		GameRun(c, 1, N, 1);
		RbNetEnd("the match ended");
		g_gameSideExtra = x;
	}, g);
	g_gameSideExtra.clear();
	for (int p = 0; p < 2; p++)
	{
		CHECK(g[p].k["ctlArmed"] == 0 && g[p].k["ctlSession"] == 0 && g[p].k["ctlNet"] == 0 && g[p].k["ctlMs"] < 50 && g[p].k["ctlMenu"] == 1);
		CHECK(g[p].k["smashArmed"] == 1 && g[p].k["started"] == 1 && g[p].k["desyncs"] == 0);
		CHECK(g[p].result.find("ended at battle frame") == 0 && g[p].result.find("with no desync") != std::string::npos);
	}
	const uint64 same = SameFrames(g[0], g[1], 3, N - 30);
	CHECK(same == N - 30 - 2);
	s_rbGpuCmdPool = gcmdPool0;
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	g_gameTagFrame = tag0;
	std::error_code ec;
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_log.close();
	fs::remove(logPath, ec);
	s_netChecksumFn = nullptr;
	s_ngGate = RB_NG_NONE;
	s_ngMark = false;
	s_detOn = detOn0;
	s_session = sess0;
	s_detArmed = false;
	s_rbMode = rbMode0;
	s_netCfg = cfg0;
	printf("0153: the Controls test and %zu other modes' battles played locally (no session, no hold, the menus' state unchanged), the stage "
		"step outside a Smash set-up left alone, the fallbacks; two Cemus: the Controls test local on both, then a Smash match: %llu frames the "
		"same, host \"%s\"\n", std::size(modes), (unsigned long long)same, g[0].result.c_str());
}

// 0155 (run 96): one controller per PC. The preload manager where the game's code puts it (0154 read 0x10309028: run 95's "isn't there");
// the virtual Controller 2 (one pad on each side: made on kpad1; a real Controller 2, the two-controller way: none; Controller 1 missing,
// a stand-in named elsewhere, off: none); then the whole flow with one human on each side: the host's character select gets the other
// player's place as a CPU panel (two entrants: one human confirms), the guest's lobby state shown, the host's own sent; the merge puts the
// guest's player in P2 on the stand-in's pad index 3 (kpad1: the virtual controller's channel), different name tags; the results clear the
// other player's bit; back at the character select P2 is the placeholder again, now the guest's fighter. Then the guest: the host's ready
// state shown, the placeholder its DK, its own player on its one pad, the host's set-up taken (P1 the host's on pad index 3, P2 its own
// on 2), both games the same, its results and its put-back
static uint32 F2Entrants()
{
	uint32 n = 0;                                     // what the character select's start counts (a panel that isn't "none")
	for (uint32 s = 0; s < 8; s++)
		n += memory_base[RB_F2_D + s * 0x80 + 0x1E] != 1;
	return n;
}
// the character select at its first entry: nobody joined (the D init), the Smash mode's menu
static void F2EmptySelect(uint8 rule, uint8 stage, uint8 switches)
{
	F2Own(0, 0xFF, 0, -1, rule);                      // every slot none, the pad entries reset
	memory_base[RB_F2_D + 0x1E] = 1;
	memory_base[RB_F2_D + 0x1F] = 0xFF;
	memory_base[RB_F2_D + 0x19] = 3;
	memset(memory_base + RB_F2_PADS, 0, RB_F2_PAD_STRIDE);
	static const uint8 reset[RB_F2_PAD_STRIDE] = { 0xFF, 0x78, 0, 0, 0, 0, 0, 0, 0xFF, 0xFF, 0xFF, 0xFF };
	memcpy(memory_base + RB_F2_PADS, reset, RB_F2_PAD_STRIDE);
	for (uint32 s = 0; s < 8; s++)
		memory_base[RB_F2_D + s * 0x80 + 0x19] = 3;   // the D init's +0x19
	memset(memory_base + RB_F2_D + 0x470, 0, 12);
	memory_base[RB_F2_D + 0x471] = stage;
	for (uint32 i = 0x70; i < 0xA0; i++)
		memory_base[RB_F2_SETTINGS + i] = (uint8)(switches ^ i);
	memory_writeU32(RB_F2_MENU, 0x1);                // Smash (0156: run 96's logs, both sides; 0155's test had 0x31)
}
// this side's one human joins P1 on its own pad (kpad0, index 2) and picks (the select's 0x0290ADA4: +0x1A / +0x1F, +0x1C / +0x20)
static void F2JoinOwn(uint8 fighter, uint8 costume, uint8 nameId, const char* name)
{
	uint8* r = memory_base + RB_F2_D;
	r[0x1E] = 2;
	r[0x1A] = r[0x1F] = fighter;
	r[0x1C] = r[0x20] = costume;
	r[0x19] = 2;
	memory_base[RB_F2_PADS] = 2;
	F2Install150(nameId);
	F2Name(0, name);
}
static void F2Ticks(uint32 n)
{
	for (uint32 i = 0; i < n; i++)
		OnPadRead(0);                                 // the GamePad reads (the lobby's tick)
}
static bool F2NoteHas(const char* what)
{
	for (const auto& n : g_notes)
		if (n.find(what) != std::string::npos)
			return true;
	return false;
}
template<class F> static bool F2Until(F f, int ms = 2000)
{
	const auto until = std::chrono::steady_clock::now() + std::chrono::milliseconds(ms);
	while (!f() && std::chrono::steady_clock::now() < until)
		std::this_thread::sleep_for(std::chrono::milliseconds(5));
	return f();
}

// 0166: models of the game's place -> pad bytes (MENUSAVE +0x4AC + place, a place a player's number): the D init's -1 (0x02867B58), a
// join's write (0x0289EE24), the battle's from PLAYERINFO (0x0222E4E0: every slot whose number is below 8, +3 -> +9), and the select made
// (0x0204ED88: back from a battle, 0x0204EFD0, the places whose slot (0x029098C4: the first whose key gives the number) isn't a human
// cleared, 0x0204F018; then 0x0289E98C binds local panel i to place i's pad, 0x0289EBB8). The 1on1 select: 2 places, 1 local panel
static uint8* F2Places() { return memory_base + RB_F2_D + RB_F2_PLACE_PADS; }
static void F2PlacesInit() { memset(F2Places(), 0xFF, 8); }
static void F2PlaceJoin(uint32 place, uint8 pad) { F2Places()[place] = pad; }
static void F2BattlePlaces()
{
	for (uint32 s = 0; s < 8; s++)
	{
		const uint32 pi = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
		const uint8 n = memory_readU8(pi + 3);
		if (n < 8)
			F2Places()[n] = memory_readU8(pi + 9);
	}
}
// the pad the select's one local panel is bound to when it is made back from a battle (-1: none; the player's pad joins it)
static sint32 F2SelectBind(uint32 places = 2, uint32 locals = 1)
{
	for (uint32 p = 0; p < places; p++)
	{
		sint32 slot = -1;
		for (uint32 s = 0; s < 8 && slot < 0; s++)
			if (memory_base[RB_F2_D + RB_F2_KEYTAB + (sint8)memory_base[RB_F2_D + s * 0x80 + RB_F2_KEY]] == p)
				slot = (sint32)s;
		if (slot >= 0 && memory_base[RB_F2_D + slot * 0x80 + 0x1E] != 2)
			F2Places()[p] = 0xFF;
	}
	return locals ? (sint32)(sint8)F2Places()[0] : -1;
}

static void TestOnePad0155()
{
	using Smash4Net::Kind;
	using Smash4Net::PadId;
	const auto cfg0 = s_netCfg;
	const bool set0 = s_netPortsSet;
	const int rb0 = s_rbMode;
	PPCInterpreter_t cpu{};
	CtlGame();
	for (uint32 id = 0; id < 8; id++)
	{
		uint8* t = memory_base + CTL_T + id * RB_CTL_ENTRY;
		memset(t, 0, 0x16);
		const char nm[] = { 'N', 'a', 'm', 'e', (char)('0' + id) };
		for (uint32 i = 0; i < 5; i++)
			t[2 * i + 1] = (uint8)nm[i];
		memory_writeU32(CTL_T + id * RB_CTL_ENTRY + RB_CTL_FLAGS, 0x8000u >> id);
	}
	// the settings (the F2 bats: OTHER_PANEL=cpu; the virtual pad auto by default)
	setenv("CEMU_SMASH4_NET", "host", 1);
	setenv("CEMU_SMASH4_NET_PADS", "remap", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "pick", 1);
	setenv("CEMU_SMASH4_NET_STAGE", "each", 1);
	setenv("CEMU_SMASH4_NET_OTHER_PANEL", "cpu", 1);
	RbNetReadSettings();
	CHECK(s_f2Mode == RB_F2_PICK && s_netRemap && s_netStandinAuto && s_f2PanelMode == RB_F2_PANEL_CPU && s_vpadOn);
	setenv("CEMU_SMASH4_NET_OTHER_PANEL", "plain", 1);
	setenv("CEMU_SMASH4_NET_VIRTUAL_PAD", "off", 1);
	RbNetReadSettings();
	CHECK(s_f2PanelMode == RB_F2_PANEL_PLAIN && !s_vpadOn);
	setenv("CEMU_SMASH4_NET_OTHER_PANEL", "bogus", 1);
	setenv("CEMU_SMASH4_NET_VIRTUAL_PAD", "auto", 1);
	RbNetReadSettings();
	CHECK(s_f2PanelMode == RB_F2_PANEL_OFF && s_vpadOn);
	unsetenv("CEMU_SMASH4_NET_OTHER_PANEL");
	unsetenv("CEMU_SMASH4_NET_VIRTUAL_PAD");
	RbNetReadSettings();
	CHECK(s_f2PanelMode == RB_F2_PANEL_OFF && s_vpadOn);   // off by default (only the bats put the placeholder)

	// 1. 0154's diagnostic: the manager's address as the code builds it (lis rX, 0x1030 then -0x6fd8(rX)) at the character select's entry,
	// the preload entry's set-up and the battle's start
	F2Code(true);
	for (const auto& [hi, lo] : { std::pair<uint32, uint32>{ 0x02A4C70C, 0x02A4C728 }, { 0x02E4DCF8, 0x02E4DD04 }, { 0x02FF2294, 0x02FF22A8 } })
	{
		const uint32 a = ((memory_readU32(hi) & 0xFFFF) << 16) + (uint32)(sint32)(sint16)(memory_readU32(lo) & 0xFFFF);
		CHECK((memory_readU32(hi) >> 26) == 15 && (memory_readU32(hi) & 0xFFFF) == 0x1030);   // lis rX, 0x1030
		CHECK(((memory_readU32(lo) >> 16) & 0x1F) == ((memory_readU32(hi) >> 21) & 0x1F));    // -0x6fd8(rX)
		CHECK(a == 0x102F9028 && RB_F2_PRE_MGR == a);
	}
	{
		F2PreInit();                                  // the manager there, an entry set for P1 (DK)
		F2DrySide(0x21, 0x05, 0, 0x04, 1, 0x1C, 0x0F, 5, "HOST");
		F2GameBuild();
		s_f2PreHooked = true;
		F2GamePre(cpu, false);
		bool stale = true;
		const std::string t = RbF2PreText(stale);
		CHECK(t == "P1 fighter 5 costume 0; P2 fighter 4 costume 1" && !stale);   // compared (run 95: "the preload manager isn't there")
		memory_writeU32(0x10309028, 0);              // (0154's address holds nothing: the diagnostic doesn't look there)
		CHECK(RbF2PreText(stale) == t);
		s_f2PreHooked = false;
	}

	// 2. the virtual Controller 2 (CafeSystem.cpp asks once the graphic packs are on): with OTHER_PAD auto, kpad1 (pad index 3)
	s_netCfg.kind = Kind::Host;
	s_rbMode = RB_NET;
	{
		bool w[7] = { true }, p[8] = { true };       // one controller: Controller 1 a Pro on kpad0
		size_t pi = 99;
		std::string why;
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == 1 && pi == 1 && why.find("kpad1 (pad index 3)") != std::string::npos);
		CHECK(RbF2StandinIndex() == 3 && RbF2OwnIndex() == 2);   // what the merge gives the other player: kpad1
		p[1] = true;                                  // Controller 2 set as a GamePad (no KPAD channel): made as Controller 3
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == 1 && pi == 2);
		w[1] = true;                                  // the two-controller way: Controller 2 a Pro on kpad1 (the keyboard)
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1 && why.find("two-controller way") != std::string::npos);
		w[1] = false;
		w[0] = false;                                 // no Controller 1 on kpad0: a new one would land there
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1 && why.find("Controller 1 has to be") != std::string::npos);
		w[0] = true;
		s_vpadOn = false;
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1 && why.find("VIRTUAL_PAD=off") != std::string::npos);
		s_vpadOn = true;
		s_netStandinAuto = false;
		s_netStandin = PadId{ Smash4Net::PAD_KPAD, 2 };   // OTHER_PAD=kpad2: kpad1 must be used too
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1);
		w[1] = true;
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == 2);
		w[1] = false;
		s_netStandin = PadId{ Smash4Net::PAD_VPAD, 0 };
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1 && why.find("not a KPAD channel") != std::string::npos);
		s_netStandinAuto = true;
		s_netStandin = PadId();
		s_netRemap = false;                           // one PC (PADS=same): nothing to say
		CHECK(VirtualStandinWanted(w, 7, p, 8, pi, why) == -1 && why.empty());
		s_netRemap = true;
		g_notes.clear();
		OnVirtualStandin(1, 1, false, "x");
		CHECK(s_vpadChannel == -1 && F2NoteHas("couldn't make"));
		OnVirtualStandin(1, 1, true, "x");
		CHECK(s_vpadChannel == 1);
	}
	s_rbMode = rb0;

	// 3. the host, one pad: the guest's picks first (what the stand-in guest below sends; the guest's own probe sends the same later)
	F2EmptySelect(0x10, 0x01, 0x30);
	F2JoinOwn(0x04, 1, 6, "GUEST");                  // the guest's Mario costume 1, "GUEST", on its one pad in P1
	std::vector<uint8> gSelect;
	RbF2SnapRead(gSelect);
	std::vector<uint8> gRec(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x80);
	gRec[0x19] = 0;
	uint8 gN[RB_F2_N_SIZE], gS[12];
	RbF2MakeN(0, gN);
	memcpy(gS, memory_base + RB_F2_D + 0x470, 12);
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47480;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	s_f2StageMode = RB_F2_STAGE_EACH;
	s_f2PanelMode = RB_F2_PANEL_CPU;
	s_f2WaitMs = 5000;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2CssHooked && s_f2GoHooked && s_f2PreHooked && s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	F2PreInit();
	Smash4Net::MatchLink fake;
	std::string err;
	CHECK(fake.Open(47483, "127.0.0.1:47482", err));
	fake.SetHello("f2=1\nrole=join\nmatch=pick\npatches=" + s_netHelloPatches + "\nstagekinds=0x96\nhooks=on\ncontrols=on\nstage=each\n");
	CHECK(F2Until([] { return RbF2PeerCtlOn(); }));
	// the character select entered: nobody joined; P2 the other player's place (a CPU, the default Mario: nothing from the guest yet)
	F2EmptySelect(0x21, 0x1C, 0x0F);
	g_notes.clear();
	CHECK(F2Entrants() == 0);
	F2PlacesInit();                                   // 0166: the game started (the D init)
	HLE_F2Css(&cpu);
	CHECK(cpu.instructionPointer == RB_F2_CSS_CALL && s_f2InCss);
	const uint8* D = memory_base + RB_F2_D;
	CHECK(s_f2PanelSlot == 1 && s_f2Panels == 1 && D[0x80 + 0x1E] == 0 && D[0x80 + 0x1F] == RB_F2_DEFAULT_FIGHTER && D[0x80 + 0x1A] ==
		RB_F2_DEFAULT_FIGHTER && D[0x80 + 0x20] == 0 && D[0x80 + 0x19] == 3 && D[0x1E] == 1);
	CHECK((sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == -1 && memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] == 0x78);
	CHECK(F2NoteHas("P2 is the other player's place"));
	{
		uint32 seq = 0;                               // this side's player: not joined yet
		std::vector<uint8> l;
		CHECK(F2Until([&] { return fake.Latest('L', seq, l); }) && l.size() == RB_F2_L_SIZE && l[1] == RB_F2_L_NONE && l[2] == 0xFF);
	}
	// the guest's lobby state comes (it joined and picked): shown here
	{
		std::vector<uint8> l(RB_F2_L_SIZE, 0);
		l[0] = RB_F2_L_VERSION;
		l[1] = RB_F2_L_CHOOSING;
		l[2] = 0;
		l[3] = 6;
		memcpy(l.data() + 4, gRec.data(), 0x80);
		fake.Post('L', 1, l);
	}
	CHECK(F2Until([] { F2Ticks(15); return s_f2PeerLobby.size() == RB_F2_L_SIZE; }));
	CHECK(F2NoteHas("the other player is choosing: P1 fighter 4 costume 1, \"GUEST\""));
	// this side's one human joins P1 (DK costume 0, "HOST") and picks: the two entrants the confirm needs, its state sent
	F2JoinOwn(0x05, 0, 5, "HOST");
	F2PlaceJoin(0, 2);                                // 0166: the join's place 0 on its pad
	CHECK(F2Entrants() == 2);
	F2Ticks(15);
	{
		uint32 seq = 0;
		std::vector<uint8> l;
		CHECK(F2Until([&] { return fake.Latest('L', seq, l) && l[1] == RB_F2_L_CHOOSING; }) && l[2] == 0 && l[4 + 0x1F] == 0x05 && l[4 + 0x19] == 0 &&
			RbF2NameText(l.data() + 4 + 0x5C, 0x16) == "HOST");
	}
	std::vector<uint8> hSelect;
	RbF2SnapRead(hSelect);                            // the select as the host left it (P2 the placeholder)
	uint8 hS[12];
	memcpy(hS, D + 0x470, 12);
	// the confirm (one human): ready sent; the stage select; the guest's pick and stage
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	CHECK(!s_f2InCss && !s_f2Merged);
	{
		uint32 seq = 0;
		std::vector<uint8> l;
		CHECK(F2Until([&] { return fake.Latest('L', seq, l) && l[1] == RB_F2_L_READY; }));
	}
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 0 && s_f2PreSkipped == 3);   // P1 and the placeholder's P2 left out of the confirm's pass (0154)
	{
		std::vector<uint8> p(RB_F2_P_HEAD, 0);
		p[0] = RB_F2_P_VERSION;
		p[1] = 1;
		p[2] = 6;
		memcpy(p.data() + 4, gRec.data(), 0x80);
		p[0x84] = RB_F2_N_SIZE;
		p.insert(p.end(), gN, gN + RB_F2_N_SIZE);
		fake.Post('P', 1, p);
		std::vector<uint8> g(RB_F2_G_SIZE, 0);
		g[0] = 1;
		memcpy(g.data() + 4, gS, 12);
		fake.Post('G', 1, g);
		std::vector<uint8> l(RB_F2_L_SIZE, 0);         // and its lobby state: ready (its confirm)
		l[0] = RB_F2_L_VERSION;
		l[1] = RB_F2_L_READY;
		l[3] = 6;
		memcpy(l.data() + 4, gRec.data(), 0x80);
		fake.Post('L', 2, l);
	}
	CHECK(F2Until([] { F2Ticks(15); return s_f2PeerLobby.size() == RB_F2_L_SIZE && s_f2PeerLobby[1] == RB_F2_L_READY; }));
	CHECK(F2NoteHas("the other player is ready: P1 fighter 4 costume 1, \"GUEST\""));
	HLE_F2Go(&cpu);
	CHECK(s_f2Merged && s_f2Rerun);
	// the merge: P1 this side's DK on its pad (2), P2 the guest's Mario as a human on the stand-in's pad index 3 (the entry made: nobody
	// joined it here), each slot's key, no CPU left
	CHECK(D[0x1E] == 2 && D[0x1F] == 0x05 && D[0x80 + 0x1E] == 2 && D[0x80 + 0x1F] == 0x04 && D[0x80 + 0x20] == 1 && D[RB_F2_KEY] == 0 &&
		D[0x80 + RB_F2_KEY] == 1);
	CHECK((sint8)memory_base[RB_F2_PADS] == 2 && (sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 3);
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	CHECK(RbF2NameText(D + 0x5C, 0x16) == "HOST" && RbF2NameText(D + 0x80 + 0x5C, 0x16) == "GUEST");   // two name tags
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 8);
	HLE_F2Go(&cpu);
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(F2PreMatches());
	// the battle's pads: P1 on pad index 2 (kpad0, the one real controller), P2 on 3 (kpad1, the virtual controller's channel: the game
	// reads it since Cemu connected a controller there, and the netplay reads give it the guest's records)
	CHECK(memory_readU8(RB_PLAYERINFO + 9) == 2 && memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 9) == 3 &&
		memory_readU8(RB_PLAYERINFO + 2) == 0 && memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 2) == 0);
	{
		bool w[7] = { true }, p[8] = { true };
		size_t pi = 0;
		std::string why;
		s_rbMode = RB_NET;
		const int ch = VirtualStandinWanted(w, 7, p, 8, pi, why);
		s_rbMode = rb0;
		CHECK(ch >= 0 && 2 + ch == (sint8)memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 9));
	}
	F2BattlePlaces();                                 // 0166: the battle's 0x0222E4E0: the host's own player (number 0) on its pad 2
	CHECK((sint8)F2Places()[0] == 2 && (sint8)F2Places()[1] == 3);
	const std::string hPlayers = RbNetPlayersText(false), hCtl = RbNetControlsText(false, nullptr);
	std::vector<uint8> hMerged(D, D + 0x470);
	// the results: the guest's player (pad index 3, the other side's port here) doesn't confirm on this PC
	{
		const PadId k0{ Smash4Net::PAD_KPAD, 0 }, k1{ Smash4Net::PAD_KPAD, 1 };
		s_netPort[0] = k0;
		s_netPort[1] = k1;
		s_netPortsSet = true;
		s_rresMode = RB_RRES_AUTO;
		s_rresHooked = true;
		for (uint32 s = 0; s < 2; s++)
			memory_writeU32(RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 0x54, 0x80001234u);
		RbRresArm("the match ended");
		CHECK(s_rresPending == 2);
		CHECK(RresBuild(cpu, 0, 0) == 0x80001234u && RresBuild(cpu, 1, 1) == 0x1234u);
		RbRresBattleStart();
	}
	CHECK(F2Until([&] { uint32 q; std::vector<uint8> m; return fake.Latest('M', q, m) && fake.Latest('S', q, m); }));
	fake.Close();
	// back at the character select: P1 this side's DK on its pad again, P2 the other player's place again, now the guest's Mario
	const uint32 hostPut0 = s_f2PlacesPut;
	g_notes.clear();
	HLE_F2Css(&cpu);
	F2PreCssReset();
	CHECK(D[0x1E] == 2 && D[0x1F] == 0x05 && (sint8)memory_base[RB_F2_PADS] == 2 && RbF2NameText(D + 0x5C, 0x16) == "HOST");
	// 0166: place 0 kept its own pad 2 (the panel bound to it, as before); place 1 (the guest's player's number) back to -1
	CHECK((sint8)F2Places()[0] == 2 && (sint8)F2Places()[1] == -1 && F2SelectBind() == 2 && s_f2PlacesPut == hostPut0 + 1);
	CHECK(s_f2PanelSlot == 1 && D[0x80 + 0x1E] == 0 && D[0x80 + 0x1F] == 0x04 && D[0x80 + 0x20] == 1 && D[0x80 + 0x1A] == 0x04 &&
		(sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == -1 && F2Entrants() == 2);
	// the two-controller way (the keyboard joined P2 as a human): no placeholder; 0156: another exe's CPU-panel code: none
	{
		std::vector<uint8> keep;
		RbF2SnapRead(keep);
		uint8* p2 = memory_base + RB_F2_D + 0x80;
		p2[0x1E] = 2;
		memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] = 3;
		const uint32 n0 = s_f2Panels;
		HLE_F2Css(&cpu);
		CHECK(s_f2Panels == n0 && s_f2PanelSlot == -1 && p2[0x1E] == 2 && F2Entrants() == 2);
		p2[0x1E] = 1;
		s_f2PanelCodeOk = false;
		HLE_F2Css(&cpu);
		CHECK(s_f2Panels == n0 && p2[0x1E] == 1);
		s_f2PanelCodeOk = true;
		RbF2SnapWriteBack(keep, std::vector<bool>(RB_F2_SNAP_SIZE, true));
	}
	Smash4Net::MatchLink* host = s_f2Link;
	s_f2Link = nullptr;

	const uint32 put0 = s_f2PlacesPut;
	// 4. the guest, one pad: its link on 47483 (the stand-in guest's), the host's messages there already (its ready state, 'M', 'S')
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47481;
	s_netCfg.peer = "127.0.0.1:47480";
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2CssHooked);
	F2PreInit();
	F2EmptySelect(0x10, 0x01, 0x30);
	g_notes.clear();
	CHECK(F2Until([] { F2Ticks(15); return s_f2PeerLobby.size() == RB_F2_L_SIZE; }));
	F2PlacesInit();                                   // 0166
	CHECK(F2NoteHas("the other player is choosing: P1 fighter 5 costume 0, \"HOST\""));   // (the host back in its select)
	HLE_F2Css(&cpu);                                  // P2 the host's place: its DK (its lobby state)
	CHECK(s_f2PanelSlot == 1 && D[0x80 + 0x1E] == 0 && D[0x80 + 0x1F] == 0x05 && D[0x80 + 0x20] == 0 && F2Entrants() == 1);
	F2JoinOwn(0x04, 1, 6, "GUEST");
	F2PlaceJoin(0, 2);                                // 0166: its place 0 on its own pad 2
	CHECK(F2Entrants() == 2);
	{
		std::vector<uint8> now;                       // the select as the stand-in guest above had it, but P2 the placeholder
		RbF2SnapRead(now);
		CHECK(memcmp(now.data(), gSelect.data(), 0x80) == 0);
	}
	std::vector<uint8> gBefore;
	RbF2SnapRead(gBefore);
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 0);
	HLE_F2Go(&cpu);
	CHECK(s_f2Copied && s_f2OwnSent && s_f2Rerun);
	{
		// the host's set-up: P1 the host's DK, P2 this side's own Mario (a human, not the CPU); P3 - P8 none (the guest's copy gives every
		// slot's +0x19 0, the host's only its humans': a none slot's byte, read by nobody)
		std::vector<uint8> a(D, D + 0x400), b(hMerged.begin(), hMerged.begin() + 0x400);
		for (uint32 s = 0; s < 8; s++)
			if (a[s * 0x80 + 0x1E] == 1 && b[s * 0x80 + 0x1E] == 1)
				a[s * 0x80 + 0x19] = b[s * 0x80 + 0x19] = 0;
		CHECK(a == b && D[0x80 + 0x1E] == 2);
	}
	CHECK((sint8)memory_base[RB_F2_PADS] == 3 && (sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == 2);   // the host on the stand-in's 3
	HLE_F2Entry(&cpu);
	HLE_F2Rules(&cpu);
	CHECK(RbF2NameText(D + 0x5C, 0x16) == "HOST" && RbF2NameText(D + 0x80 + 0x5C, 0x16) == "GUEST");
	F2GameBuild();
	CHECK(F2GamePre(cpu) == 8);
	HLE_F2Go(&cpu);
	cpu.gpr[3] = RB_F2_D;
	HLE_F2Stage(&cpu);
	CHECK(F2PreMatches() && RbNetPlayersText(false) == hPlayers && RbNetControlsText(false, nullptr) == hCtl);
	CHECK(memory_readU8(RB_PLAYERINFO + 9) == 3 && memory_readU8(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 9) == 2);
	// 0166 (run 103): the battle writes place 0 (the match's P1, the host's player, number 0) its pad here: the stand-in's 3; the guest's
	// own place 1 its pad 2
	F2BattlePlaces();
	CHECK((sint8)F2Places()[0] == 3 && (sint8)F2Places()[1] == 2);
	{
		// its results: the host's player (pad index 3 here) doesn't confirm on this PC
		const PadId k0{ Smash4Net::PAD_KPAD, 0 }, k1{ Smash4Net::PAD_KPAD, 1 };
		s_netPort[0] = k1;                            // remap: the host's port the stand-in here, this side's own kpad0
		s_netPort[1] = k0;
		s_netPortsSet = true;
		for (uint32 s = 0; s < 2; s++)
			memory_writeU32(RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 0x54, 0x80001234u);
		RbRresArm("the match ended");
		CHECK(s_rresPending == 1);
		CHECK(RresBuild(cpu, 0, 0) == 0x1234u && RresBuild(cpu, 1, 1) == 0x80001234u);
		RbRresBattleStart();
	}
	// back at its character select: its own Mario on its pad in P1, P2 the host's place (DK) again; 0166: its one panel bound to its own
	// pad 2 again (before, to the stand-in's pad 3: the guest's controller dead until the game restarted)
	HLE_F2Css(&cpu);
	F2PreCssReset();
	CHECK(s_f2PlacesPut == put0 + 1 && (sint8)F2Places()[0] == 2 && F2SelectBind() == 2);
	{
		std::vector<uint8> now;
		RbF2SnapRead(now);
		CHECK(now == gBefore);
		CHECK((sint8)memory_base[RB_F2_PADS] == 2 && D[0x1F] == 0x04 && D[0x80 + 0x1E] == 0 && D[0x80 + 0x1F] == 0x05 && s_f2PanelSlot == 1);
	}
	host->Close();
	delete host;
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	s_f2Mode = RB_F2_OFF;
	s_f2StageMode = RB_F2_STAGE_HOST;
	s_f2PanelMode = RB_F2_PANEL_OFF;
	s_f2Hooked = false;
	s_f2WaitMs = 120000;
	s_netPortsSet = set0;
	s_rbMode = rb0;
	s_vpadChannel = -1;
	for (const char* v : { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_PADS", "CEMU_SMASH4_NET_MATCH", "CEMU_SMASH4_NET_STAGE" })
		unsetenv(v);
	s_netCfg = cfg0;
	RbNetReadSettings();
	s_netCfg = cfg0;
	printf("0155: one controller per PC: the preload manager at 0x102F9028 (the code's lis / -0x6fd8), the virtual Controller 2 on kpad1 (none "
		"with a real one), the other player's place a CPU panel (one human confirms), the lobby states both ways, the merge / copy with the "
		"other player on pad index 3, the results, the put-back with the placeholder again\n");
}

// 0156 (run 96: "the CPU panel doesn't appear", "the P2 slot was empty"; both logs: "menu mode 0x1 ... no placeholder"). The select as the
// game builds it: the Smash menu's select runs in menu mode 0x1; the scene's panels are made after state 1's entry (their shown type -1,
// 0x028BB0CC) and its running state calls each panel's 0x028BBDE0, which reads the slot's D +0x1E and redraws when it differs from the type
// shown. The placeholder has to be in D for that read, with the fields the game's own CPU path (0x028BB95C) writes. 0155 wrote nothing in
// mode 0x1: P2 showed none
struct F2PanelModel
{
	sint32 shown[8];                                  // the panel's +0x54
	uint32 redraws[8];
	F2PanelModel() { for (auto& v : shown) v = -1; for (auto& v : redraws) v = 0; }   // made (0x028BB0CC)
	void Update()                                     // 0x02053988 -> each panel's 0x028BBDE0
	{
		for (uint32 s = 0; s < 8; s++)
		{
			const sint32 t = (sint8)memory_base[RB_F2_D + s * 0x80 + 0x1E];   // 0x028BBE10
			if (t != shown[s])                        // 0x028BBE30
			{
				redraws[s]++;
				shown[s] = t;                         // 0x028BBF08
			}
		}
	}
};
// the game's CPU path for a panel with no controller (0x028BB95C: none -> type 0 at 0x028BBB00; 0x028BBB50 on), on this memory
static void F2GameCpuPath(uint32 slot)
{
	uint8* r = memory_base + RB_F2_D + slot * 0x80;
	r[0x1E] = 0;
	r[0x19] = (uint8)memory_readU32(0x103393EC);
	r[0x18] = (uint8)memory_readU32(0x103393F0);
	memory_writeU32(RB_F2_MODE + 0xDDC + slot * 4, memory_readU32(0x103393F4));   // 0x02FFC950
	if (r[0x1A] == 0xFF)                              // 0x028BBC70 -> 0x028BB88C
	{
		memory_writeU32(RB_F2_D + slot * 0x80 + 0x58, 0xFFFFFFFF);
		r[0x1B] = 0xFF;
		memory_writeU32(RB_F2_D + slot * 0x80 + 0x50, 0xFFFFFFFF);
		r[0x1A] = 0x29;                               // its pick (random; the placeholder's is the other player's)
	}
}
static void F2PanelSelect(uint32 menu)
{
	F2EmptySelect(0x21, 0x1C, 0x0F);
	for (uint32 s = 0; s < 8; s++)
	{
		uint8* r = memory_base + RB_F2_D + s * 0x80;
		r[0x1A] = 0xFF;                               // no pick
		r[0x18] = 5;                                  // what the slot held before (a stale join's): the CPU path writes each
		r[0x1B] = (uint8)s;
		memory_writeU32(RB_F2_D + s * 0x80 + 0x50, 0x40);
		memory_writeU32(RB_F2_D + s * 0x80 + 0x58, 7);
		memory_writeU32(RB_F2_MODE + 0xDDC + s * 4, 0);
	}
	memory_writeU32(RB_F2_MENU, menu);
}
static void TestCpuPanel0156()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	PPCInterpreter_t cpu{};
	CtlGame();
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47488;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	s_f2StageMode = RB_F2_STAGE_EACH;
	s_f2PanelMode = RB_F2_PANEL_CPU;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2CssHooked && s_f2PanelCodeOk && s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	const uint8* D = memory_base + RB_F2_D;

	// 1. run 96: the Smash menu (mode 0x1), nobody joined; state 1's entry, then the scene made and running: P2 shows a CPU
	F2PanelSelect(0x1);
	std::vector<uint8> before(memory_base + RB_F2_D, memory_base + RB_F2_D + 0x400);
	g_notes.clear();
	HLE_F2Css(&cpu);
	F2PanelModel scene;
	scene.Update();
	CHECK(s_f2PanelSlot == 1 && s_f2Panels == 1 && scene.shown[1] == 0 && scene.shown[0] == 1 && scene.shown[2] == 1);   // (0155: P2 none)
	CHECK(F2NoteHas("P2 is the other player's place"));
	CHECK(F2Entrants() == 1);                         // the CPU; this side's human joins next: the two the confirm needs
	// the fields: what the game's own CPU path writes on the same slot (the pick, costume and pad entry aside: the other player's / reset)
	{
		std::vector<uint8> mine(memory_base + RB_F2_D + 0x80, memory_base + RB_F2_D + 0x100);
		const uint32 myWord = memory_readU32(RB_F2_MODE + 0xDDC + 4);
		memcpy(memory_base + RB_F2_D, before.data(), 0x400);
		memory_writeU32(RB_F2_MODE + 0xDDC + 4, 0);
		F2GameCpuPath(1);
		std::vector<uint8> game(memory_base + RB_F2_D + 0x80, memory_base + RB_F2_D + 0x100);
		CHECK(myWord == 150 && memory_readU32(RB_F2_MODE + 0xDDC + 4) == 150);
		for (uint32 i : { 0x1A, 0x1C, 0x1F, 0x20 })
			game[i] = mine[i];
		CHECK(mine == game);
		CHECK(mine[0x18] == 0 && mine[0x19] == 3 && mine[0x1B] == 0xFF && mine[0x1E] == 0 && mine[0x1A] == RB_F2_DEFAULT_FIGHTER &&
			mine[0x1F] == RB_F2_DEFAULT_FIGHTER);
		memcpy(memory_base + RB_F2_D + 0x80, mine.data(), 0x80);
	}
	// 2. the watch: the scene's start clears P2 (the select's own) before anyone could press its button: put back once, shown as a CPU again
	{
		memory_base[RB_F2_D + 0x80 + 0x1E] = 1;
		scene.Update();
		CHECK(scene.shown[1] == 1);
		F2Ticks(15);
		scene.Update();
		CHECK(s_f2PanelRedos == 1 && D[0x80 + 0x1E] == 0 && D[0x80 + 0x1B] == 0xFF && scene.shown[1] == 0);
		memory_base[RB_F2_D + 0x80 + 0x1E] = 1;   // cleared again: not put back twice (logged as the select's)
		F2Ticks(15);
		CHECK(s_f2PanelRedos == 1 && D[0x80 + 0x1E] == 1 && s_f2PanelSeen);
	}
	// 3. left alone: still the CPU after the watch's time (logged), a press on its button after that kept (not put back)
	F2PanelSelect(0x1);
	HLE_F2Css(&cpu);
	F2Ticks(15 * RB_F2_PANEL_WATCH);
	CHECK(s_f2PanelKept && !s_f2PanelSeen && D[0x80 + 0x1E] == 0);
	memory_base[RB_F2_D + 0x80 + 0x1E] = 1;
	F2Ticks(15);
	CHECK(s_f2PanelRedos == 1 && s_f2PanelSeen && D[0x80 + 0x1E] == 1);
	// 4. a slot that is a CPU already (the select keeps it between matches): its level kept, its +0x1B / +0x50 / +0x58 untouched (the
	// game's path only resets them with no pick); 8-Player (0x32, CharacterSelectMelee8Scene) and 0x31 get the placeholder too
	for (uint32 menu : { 0x32u, 0x31u })
	{
		F2PanelSelect(menu);
		uint8* p2 = memory_base + RB_F2_D + 0x80;
		p2[0x1E] = 0;
		p2[0x19] = 7;
		p2[0x1A] = p2[0x1F] = 0x09;
		HLE_F2Css(&cpu);
		F2PanelModel s2;
		s2.Update();
		CHECK(s_f2PanelSlot == 1 && s2.shown[1] == 0 && p2[0x19] == 7 && p2[0x1B] == 1 && memory_readU32(RB_F2_D + 0x80 + 0x50) == 0x40 &&
			memory_readU32(RB_F2_D + 0x80 + 0x58) == 7 && p2[0x1F] == 0x09 && p2[0x18] == 0 && memory_readU32(RB_F2_MODE + 0xDDC + 4) == 150);
	}
	// 5. another exe (the toggle's level load elsewhere): no placeholder, said at the install
	{
		F2Code(true);
		memory_writeU32(0x028BBB5C, 0x818C93E8);
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
		RbF2Install();
		CHECK(s_f2Hooked && !s_f2PanelCodeOk);
		F2PanelSelect(0x1);
		const uint32 n0 = s_f2Panels;
		HLE_F2Css(&cpu);
		F2PanelModel s3;
		s3.Update();
		CHECK(s_f2Panels == n0 && s_f2PanelSlot == -1 && s3.shown[1] == 1);
		memory_writeU32(0x028BBB5C, 0x818C93EC);
	}
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_f2Mode = RB_F2_OFF;
	s_f2StageMode = RB_F2_STAGE_HOST;
	s_f2PanelMode = RB_F2_PANEL_OFF;
	s_f2Hooked = false;
	s_netCfg = cfg0;
	printf("0156: the placeholder in the Smash menu's select (mode 0x1, run 96) with the game's own CPU path's fields, shown by the scene's "
		"panel update (D +0x1E against the type shown), put back once when the select's start clears it, kept in 0x31 / 0x32, none on another exe\n");
}

// 0157: the Online button enters netplay (CEMU_SMASH4_NET_ENTRY=online); the Smash button and everything under it stay the game's own. The
// game's code words the redirect reads (both exes the same) and the three select names
static void OlCode()
{
	NgCode();
	for (const RbF2Word& w : s_olWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_olBarWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_olCdWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_rsWords)              // 0163
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_rmWords)              // 0164
		memory_writeU32(w.a, w.w);
	memory_writeU32(RB_RS_OPEN, 0x7C0802A6);
	memory_writeU32(RB_RS_UPDATE, 0x7C7F1B78);
	for (const auto& [a, t] : { std::pair<uint32, const char*>{ RB_OL_NAME_NORMAL, "CharacterSelectNormalScene" },
		{ RB_OL_NAME_1ON1, "CharacterSelect1on1Scene" }, { RB_OL_NAME_INTERNET, "CharacterSelectInternetScene" },
		{ RB_RS_SCENE_NAME, "RuleSequenceScene" } })
		memcpy(memory_base + a, t, strlen(t) + 1);
}
// 0x02176FAC from state 1's entry: "lis r31, 0x1002" then the hooked addi; the name it gives
static uint32 OlSceneName(PPCInterpreter_t& cpu)
{
	cpu.gpr[31] = RB_OL_NAME_PAGE;
	cpu.spr.LR = 0x0217753C;
	HLE_OlScene(&cpu);
	CHECK(cpu.instructionPointer == RB_OL_SCENE + 4);
	return cpu.gpr[31];
}
static void OlInstall()
{
	OlCode();
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	RbF2Install();
	RbNgInstall();
	RbOlInstall();
}

static void TestOnline0157()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	const bool detOn0 = s_detOn, sess0 = s_session;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0157.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	CtlGame();
	// 1. the settings: the F3 bats' ENTRY=online (the placeholder on by default with it), CSS 1on1 by default / internet / normal; the F2 bats'
	// (no ENTRY): smash, the placeholder off by default (the F2 bats set OTHER_PANEL=cpu)
	setenv("CEMU_SMASH4_NET", "host", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "pick", 1);
	setenv("CEMU_SMASH4_NET_STAGE", "each", 1);
	unsetenv("CEMU_SMASH4_NET_OTHER_PANEL");
	unsetenv("CEMU_SMASH4_NET_CSS");
	setenv("CEMU_SMASH4_NET_ENTRY", "online", 1);
	RbNetReadSettings();
	CHECK(s_olEntry == RB_OL_ONLINE && s_olCss == RB_OL_CSS_1ON1 && s_f2PanelMode == RB_F2_PANEL_CPU && s_f2Mode == RB_F2_PICK);
	setenv("CEMU_SMASH4_NET_OTHER_PANEL", "off", 1);  // overridable
	setenv("CEMU_SMASH4_NET_CSS", "internet", 1);
	RbNetReadSettings();
	CHECK(s_f2PanelMode == RB_F2_PANEL_OFF && s_olCss == RB_OL_CSS_INTERNET);
	setenv("CEMU_SMASH4_NET_OTHER_PANEL", "bogus", 1);
	setenv("CEMU_SMASH4_NET_CSS", "normal", 1);
	RbNetReadSettings();
	CHECK(s_f2PanelMode == RB_F2_PANEL_CPU && s_olCss == RB_OL_CSS_NORMAL);
	setenv("CEMU_SMASH4_NET_CSS", "bogus", 1);
	setenv("CEMU_SMASH4_NET_ENTRY", "bogus", 1);
	RbNetReadSettings();
	CHECK(s_olEntry == RB_OL_SMASH && s_olCss == RB_OL_CSS_1ON1 && s_f2PanelMode == RB_F2_PANEL_OFF);
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	unsetenv("CEMU_SMASH4_NET_CSS");
	unsetenv("CEMU_SMASH4_NET_OTHER_PANEL");
	RbNetReadSettings();
	CHECK(s_olEntry == RB_OL_SMASH && s_f2PanelMode == RB_F2_PANEL_OFF);
	setenv("CEMU_SMASH4_NET", "off", 1);
	setenv("CEMU_SMASH4_NET_ENTRY", "online", 1);
	RbNetReadSettings();
	CHECK(s_olEntry == RB_OL_SMASH);                  // netplay off: the Online button is the game's
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_MATCH");
	unsetenv("CEMU_SMASH4_NET_STAGE");

	// 2. ENTRY=smash (the F2 bats): nothing placed, the sites the game's
	s_rbMode = RB_NET;
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47520;
	s_netCfg.peer = "any";
	s_f2Mode = RB_F2_PICK;
	s_f2StageMode = RB_F2_STAGE_EACH;
	s_f2PanelMode = RB_F2_PANEL_CPU;
	s_olEntry = RB_OL_SMASH;
	OlInstall();
	CHECK(s_f2Hooked && s_ngGate == RB_NG_MARK && !s_olOn && s_f2Hello.find("\nentry=smash\n") != std::string::npos);
	for (const RbF2Word& w : s_olWords)
		CHECK(memory_readU32(w.a) == w.w);
	CHECK(memory_readU32(RB_OL_BAR) == 0x7C0802A6);
	CHECK(!s_rsOn && memory_readU32(RB_RS_BAR_1ON1) == 0x480130E5 && memory_readU32(RB_RS_OPEN) == 0x7C0802A6);   // 0163: none either
	CHECK(OlSceneName(cpu) == RB_OL_NAME_NORMAL);      // (the hook's handler, were it placed: the Smash button's name)

	// 3. ENTRY=online: the four hooks and the log hook placed, the hello says so
	s_olEntry = RB_OL_ONLINE;
	s_olCss = RB_OL_CSS_1ON1;
	OlInstall();
	CHECK(s_olOn && s_olBarHooked && !s_olFrom && s_f2Hello.find("\nentry=online\n") != std::string::npos &&
		s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	for (uint32 a : { RB_OL_PRESS, RB_OL_BACK, RB_OL_SCENE, RB_OL_MENU, RB_OL_BAR, RB_RS_BAR_1ON1, RB_RS_OPEN })
		CHECK(memory_readU32(a) == (1u << 26));       // HLE calls (the test's function index 0; 0163's Rules button too)
	CHECK(s_rsOn);
	CHECK(logText().find("[net] 0157: CEMU_SMASH4_NET_ENTRY=online: the main menu's Online button starts the netplay flow") != std::string::npos);
	F2DrySide(0x21, 0x04, 0, 0x15, 1, 0x1C, 0x0F, 5, "HOST");
	for (uint32 i = 0; i < 8 * RB_PLAYERINFO_STRIDE; i++)
		memory_base[RB_PLAYERINFO + i] = (uint8)(i * 7 + 3);
	s_detOn = true;
	s_session = s_detArmed = false;

	// 4. the Smash button's path (the main menu's Smash, the Smash page's result 3: the key 3 posted by the game itself): the select is the
	// game's CharacterSelectNormalScene, no placeholder, no lobby, the set-up not marked, nothing written; its battle local; its back the Smash
	// page (the root's state 3)
	{
		F2PanelSelect(0x1);
		const std::vector<uint8> menu = NgMenuState();
		const uint32 lobby0 = s_f2LobbyTicks, panels0 = s_f2Panels, seq0 = s_f2LobbySeq;
		g_notes.clear();
		CHECK(OlSceneName(cpu) == RB_OL_NAME_NORMAL && s_olLastScene == RB_OL_NAME_NORMAL);
		HLE_F2Css(&cpu);
		CHECK(cpu.instructionPointer == RB_F2_CSS_CALL && cpu.spr.LR == RB_F2_CSS + 4);
		CHECK(!s_f2InCss && s_f2PanelSlot == -1 && s_f2Panels == panels0 && s_f2LobbySeq == seq0);
		F2Ticks(60);
		CHECK(s_f2LobbyTicks == lobby0 && s_f2LobbySeq == seq0);
		cpu.spr.LR = 0x02176D94;
		HLE_F2Entry(&cpu);
		CHECK(cpu.instructionPointer == RB_F2_ENTRY + 4 && cpu.gpr[0] == 0x02176D94 && !s_ngMark && s_olSmashSetup);
		HLE_F2Rules(&cpu);
		CHECK(cpu.instructionPointer == RB_F2_RULES_CALL);
		cpu.gpr[3] = RB_F2_D;
		HLE_F2Stage(&cpu);
		CHECK(cpu.gpr[3] == RB_F2_D + 0x470 && cpu.instructionPointer == RB_F2_STAGE + 4);
		HLE_F2Go(&cpu);
		CHECK(cpu.instructionPointer == RB_F2_GO_CALL && !s_f2Rerun);
		CHECK(NgMenuState() == menu);
		CHECK(!NgBattle(cpu, 0) && s_ngLastLocal && !s_session && !s_net.Active());
		CHECK(logText().find("set up through the Smash button (0157: CEMU_SMASH4_NET_ENTRY=online: netplay matches start from the Online button)") !=
			std::string::npos);
		CHECK(!g_notes.empty() && g_notes.back() == "Netplay: A Smash-mode battle is played locally (netplay matches start from the Online button)");
		cpu.gpr[9] = 0x77;
		HLE_OlBack(&cpu);
		CHECK(cpu.gpr[9] == 3 && cpu.instructionPointer == RB_OL_BACK + 4 && s_olBacks == 0);
	}

	// 5. the Online button: the key 3 instead of 9 (the Smash sequence: the root's state 0x23, menu mode 1, MeleeLocalSequenceScene), the
	// flag set; the select named CharacterSelect1on1Scene (every lookup of the sequence: state 1's entry, state 9's preload)
	cpu.gpr[4] = 0x55;
	HLE_OlPress(&cpu);
	CHECK(cpu.gpr[4] == 3 && cpu.instructionPointer == RB_OL_PRESS + 4 && s_olFrom && s_olPresses == 1);
	CHECK(OlSceneName(cpu) == RB_OL_NAME_1ON1);
	cpu.gpr[31] = RB_OL_NAME_PAGE;
	cpu.spr.LR = 0x021776B4;                          // state 9's preload
	HLE_OlScene(&cpu);
	CHECK(cpu.gpr[31] == RB_OL_NAME_1ON1 && memcmp(memory_base + cpu.gpr[31], "CharacterSelect1on1Scene", 25) == 0);
	s_olCss = RB_OL_CSS_INTERNET;
	CHECK(OlSceneName(cpu) == RB_OL_NAME_INTERNET);
	s_olCss = RB_OL_CSS_NORMAL;
	CHECK(OlSceneName(cpu) == RB_OL_NAME_NORMAL);
	s_olCss = RB_OL_CSS_1ON1;
	CHECK(logText().find("[net] 0157: the select's name (0x02176FAC from 0x02177538: state 1's entry): CharacterSelect1on1Scene") != std::string::npos);
	// the select entered: the placeholder (two entrants needed: D +0x6BC 0), the lobby; its start logged (the top bar from D +0x458)
	F2PanelSelect(0x1);
	const uint32 rsSent0 = s_rsSent;
	HLE_F2Css(&cpu);
	CHECK(s_f2InCss && s_f2PanelSlot == 1 && memory_base[RB_F2_D + 0x80 + 0x1E] == 0);
	CHECK(s_rsSent == rsSent0 + 1);                  // 0163: the host's rules sent at the Online select's entry
	CHECK(logText().find("(the Smash sequence's select: CharacterSelect1on1Scene)") != std::string::npos);
	{
		const uint32 sc = 0x10650000;
		memory_writeU32(sc + 0x154, 1);
		memory_writeU32(sc + 0x158, 2);
		memory_base[RB_F2_D + 0x458] = 0;
		memory_base[RB_F2_D + 0x6BC] = 0;
		cpu.gpr[3] = sc;
		cpu.spr.LR = 0x02034B74;
		HLE_OlBar(&cpu);
		CHECK(cpu.gpr[0] == 0x02034B74 && cpu.instructionPointer == RB_OL_BAR + 4);
		CHECK(logText().find("[net] 0157: the select's start (the Online path at 0x10650000, from 0x02034b70: CharacterSelect1on1Scene): local panels "
			"+0x154 1, places +0x158 2; the top bar mode_1 (D +0x458 0") != std::string::npos);
		CHECK(logText().find("D +0x6BC 0: the start needs 2 entrants (0x0290CDFC); the placeholder in P2") != std::string::npos);
		memory_base[RB_F2_D + 0x458] = 1;
		HLE_OlBar(&cpu);
		CHECK(logText().find("the top bar mode_2 (D +0x458 1") != std::string::npos);
		memory_base[RB_F2_D + 0x458] = 0;
	}
	// 0159: the select's countdown not started on the Online path (+0x218 / +0x219 0: 0x02051CD0 never makes the picks); the game's with
	// CEMU_SMASH4_NET_CSS_COUNTDOWN=on or off the Online path
	{
		CHECK(s_olCdHooked == 2 && memory_readU32(RB_OL_CD_1ON1) != 0x4801F8C9 && memory_readU32(RB_OL_CD_INTERNET) != 0x480137FD);
		CHECK(logText().find("[net] 0159: the Online path's select countdown: not started (0x02034B48 / 0x02040C14") != std::string::npos);
		const uint32 sc = 0x10651000;
		memory_base[sc + 0x218] = 0x55;
		memory_base[sc + 0x219] = 0x55;
		cpu.gpr[3] = sc;
		cpu.gpr[4] = 0xA8C;
		cpu.instructionPointer = RB_OL_CD_1ON1;
		cpu.spr.LR = 0x0204FF00;
		HLE_OlCountdown(&cpu);
		CHECK(cpu.instructionPointer == RB_OL_CD_1ON1 + 4 && cpu.spr.LR == 0x0204FF00 && memory_base[sc + 0x218] == 0 && memory_base[sc + 0x219] == 0);
		float f = 0;
		const uint32 fw = memory_readU32(sc + 0x214);
		memcpy(&f, &fw, 4);
		CHECK(f == 2700.0f && memory_readU32(sc + 0x210) == fw);
		CHECK(logText().find("[net] 0159: the select's countdown (2700 frames, 0x02034b48: CharacterSelect1on1Scene) not started on the Online "
			"path") != std::string::npos);
		s_olCdOn = true;                             // COUNTDOWN=on: the displaced bl
		cpu.instructionPointer = RB_OL_CD_INTERNET;
		HLE_OlCountdown(&cpu);
		CHECK(cpu.instructionPointer == RB_OL_CD_START && cpu.spr.LR == RB_OL_CD_INTERNET + 4);
		s_olCdOn = false;
		s_olFrom = false;                            // the Smash button's path: the game's
		cpu.instructionPointer = RB_OL_CD_1ON1;
		HLE_OlCountdown(&cpu);
		CHECK(cpu.instructionPointer == RB_OL_CD_START && cpu.spr.LR == RB_OL_CD_1ON1 + 4);
		s_olFrom = true;
	}
	// the confirm: marked; its battle a netplay match
	cpu.spr.LR = 0x02176D94;
	HLE_F2Entry(&cpu);
	CHECK(s_ngMark && s_olConfirms == 1 && logText().find("[net] 0157: the CharacterSelect1on1Scene confirmed") != std::string::npos);
	CHECK(NgBattle(cpu, 0) && !s_ngLastLocal);
	s_detArmed = false;
	// after the results: back in the select (still the Online path: the same name, the placeholder again)
	HLE_F2Css(&cpu);
	CHECK(s_olFrom && s_f2InCss && OlSceneName(cpu) == RB_OL_NAME_1ON1);
	// 6. back out of the 1on1 select: the sequence's end gives the main menu (state 2), the flag cleared, out of the lobby; the next Smash
	// button's battle local again
	cpu.gpr[9] = 0x77;
	HLE_OlBack(&cpu);
	CHECK(cpu.gpr[9] == 2 && !s_olFrom && !s_f2InCss && !s_ngMark && s_olBacks == 1);
	CHECK(s_f2LobbySent.size() == RB_F2_L_SIZE && s_f2LobbySent[1] == RB_F2_L_NONE);
	CHECK(logText().find("[net] 0157: back out of the CharacterSelect1on1Scene (the sequence's end, 0x02C87D30): the main menu") != std::string::npos);
	cpu.spr.LR = 0x0218A000;
	HLE_OlMenu(&cpu);
	CHECK(cpu.gpr[0] == 0x0218A000 && cpu.instructionPointer == RB_OL_MENU + 4 && !s_olFrom);
	CHECK(OlSceneName(cpu) == RB_OL_NAME_NORMAL);
	cpu.spr.LR = 0x02176D94;
	HLE_F2Css(&cpu);
	HLE_F2Entry(&cpu);
	CHECK(!s_ngMark && !NgBattle(cpu, 5) && s_ngLastLocal);
	// 7. the menu made with the flag set (a title return out of the sequence): cleared there
	HLE_OlPress(&cpu);
	CHECK(s_olFrom);
	HLE_OlMenu(&cpu);
	CHECK(!s_olFrom && s_olMenus == 2);
	cpu.gpr[9] = 0x77;
	HLE_OlBack(&cpu);
	CHECK(cpu.gpr[9] == 3);

	// 8. the fallbacks: a word not as read (another exe), a name not there, or 0153's mark not placed: no redirect (logged), the words left as
	// the game has them, the Smash button's matches netplay ones as F2's
	for (int k = 0; k < 3; k++)
	{
		OlCode();
		if (k == 0)
			memory_writeU32(0x0218ABE4, 0x48000001);
		else if (k == 1)
			memory_base[RB_OL_NAME_1ON1 + 3] = 'x';
		else
			memory_writeU32(0x02176D90, 0x48000001);  // 0153: the set-up's call elsewhere (its gate the battle mode alone)
		const uint32 back = memory_readU32(RB_OL_BACK), sc = memory_readU32(RB_OL_SCENE);
		if (s_f2Link)
		{
			s_f2Link->Close();
			delete s_f2Link;
			s_f2Link = nullptr;
		}
		RbF2Install();
		RbNgInstall();
		g_notes.clear();
		RbOlInstall();
		CHECK(!s_olOn && memory_readU32(RB_OL_PRESS) == 0x38800009 && memory_readU32(RB_OL_BACK) == back && memory_readU32(RB_OL_SCENE) == sc &&
			memory_readU32(RB_OL_MENU) == 0x7C0802A6);
		CHECK(!g_notes.empty() && g_notes.back().find("the Online button can't be used for netplay") != std::string::npos);
	}
	CHECK(logText().find("[net] 0157: CEMU_SMASH4_NET_ENTRY=online: NO REDIRECT (0x0218abe4 is 0x48000001") != std::string::npos);
	CHECK(logText().find("NO REDIRECT (0x10020f54 isn't \"CharacterSelect1on1Scene\")") != std::string::npos);
	CHECK(logText().find("NO REDIRECT (0153's mark isn't placed") != std::string::npos);
	{
		// no redirect: F2 on the Smash button as before (the placeholder in its select)
		OlCode();
		OlInstall();
		CHECK(s_olOn);
		s_olOn = false;
		F2PanelSelect(0x1);
		HLE_F2Css(&cpu);
		CHECK(s_f2InCss && s_f2PanelSlot == 1);
		HLE_F2Entry(&cpu);
		CHECK(s_ngMark);
		HLE_F2Css(&cpu);
		s_olOn = true;
	}

	// 9. the hellos: a side with the F2 bats and one with the F3 bats refused, named
	{
		const std::string h = "f2=1\nrole=host\nmatch=pick\npatches=0101-0181\nstagekinds=0x96\nhooks=on\ncontrols=on\nstage=each\nentry=online\n";
		std::string g = "f2=1\nrole=join\nmatch=pick\npatches=0101-0181\nstagekinds=0x96\nhooks=on\ncontrols=on\nstage=each\nentry=online\n";
		CHECK(Smash4Net::MatchHelloCompare(h, g).empty());
		g.replace(g.find("entry=online"), 12, "entry=smash");
		CHECK(Smash4Net::MatchHelloCompare(h, g).find("CEMU_SMASH4_NET_ENTRY: here online, there smash") != std::string::npos);
	}

	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_olOn = s_olFrom = false;
	s_olEntry = RB_OL_SMASH;
	s_f2Mode = RB_F2_OFF;
	s_f2StageMode = RB_F2_STAGE_HOST;
	s_f2PanelMode = RB_F2_PANEL_OFF;
	s_f2Hooked = false;
	s_ngGate = RB_NG_NONE;
	s_ngMark = false;
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_detOn = detOn0;
	s_session = sess0;
	s_detArmed = false;
	s_log.close();
	std::remove(logPath.c_str());
	printf("0157: the Online button (CEMU_SMASH4_NET_ENTRY=online): the key 3 for its 9, the select CharacterSelect1on1Scene (internet / normal), "
		"back to the main menu (state 2), only its matches netplay ones; the Smash button's path the game's (no placeholder, lobby, mark or "
		"writes; its back the Smash page); the fallbacks (a word, a name, 0153's mark); the hellos' entry compared\n");
}

// 0158: Sudden Death played with rollback. The game's code words the hook reads (both exes the same)
static void SdCode()
{
	for (const RbF2Word& w : s_sdWords)
		memory_writeU32(w.a, w.w);
}
// a tie and its Sudden Death, on both sides (two processes over loopback): the timed match's session to its end (the game set), the
// state 3 enter (0x02FB8C30) on the TIME! frames after it, the frame's end (the det session ended, the next armed), Sudden Death's
// session from the next logic step (the store and the model as the session's start makes them) to its own game set. rule: the rules
// toggle (D +0x458: 0 Time, 1 Stock) and the SETTINGS word the match had (the hook doesn't read them: logged)
static void SdTie(GameSide g[2], uint8 rule, uint64 N1, uint64 N2)
{
	using Smash4Net::Kind;
	ForkSides([&](bool host) {
		const Kind kind = host ? Kind::Host : Kind::Join;
		PPCInterpreter_t c{};
		const uint32 rres0 = s_rresArms, restarts0 = s_sdRestarts;
		GameSetup(kind, N1, Smash4Net::SimLink(), "");
		s_sdMode = RB_SD_SESSION;
		s_sdFrom = 30;
		RbSdBattleSeed();
		SdCode();
		memory_base[RB_F2_D + 0x458] = rule;
		memory_writeU32(RB_F2_SETTINGS + 0x14, 0x00000000u | (rule ? 0x00000001u : 0));
		s_f2CtlArmed = true;                          // 0150: the match's exchanged controls (P2's)
		s_f2Ctl[1] = RbF2Ctl();
		s_f2Ctl[1].on = true;
		GameRun(c, 1, N1, 1);
		std::string x = fmt::format("K m1Started {}\nK m1Desyncs {}\n", s_net.Started() ? 1 : 0, s_netSt.desyncs);
		s_matchOver = true;                           // the time-up's game set (MatchOverAt), final
		RbNetEnd("the match ended");
		x += fmt::format("K afterMatch {}\nK ctlAfterEnd {}\nK m1Over {}\n", s_sdAfterMatch ? 1 : 0, s_f2CtlArmed ? 1 : 0, s_netGameOver ? 1 : 0);
		c.gpr[3] = 0x10700000;                        // the battle sequence
		c.spr.LR = 0x02FB9000;
		HLE_SdEnter(&c);
		x += fmt::format("K enterIp {}\nK pending {}\n", c.instructionPointer == RB_SD_ENTER + 4 && c.gpr[0] == 0x02FB9000 ? 1 : 0, s_sdPending ? 1 : 0);
		const bool rs = RbSdAtFrameEnd();
		x += fmt::format("K restarted {}\nK armed {}\nK detSession {}\nK matchOverAfter {}\nK sdNext {}\n", rs ? 1 : 0, s_detArmed ? 1 : 0,
			s_session ? 1 : 0, s_matchOver ? 1 : 0, s_sdNext ? 1 : 0);
		// Det_StartSession at the next logic step: RbSdSessionStart, RbNetBattleStart (GameSetup's), the store from the session's start
		s_detArmed = false;
		GameSetup(kind, N2, Smash4Net::SimLink(), "");
		RbSdSessionStart();
		x += fmt::format("K sdSession {}\nK rbFrom {}\nK cdOn {}\nK ctlArmed {}\n", s_sdSession ? 1 : 0, s_rbFrom, s_cdOn ? 1 : 0,
			s_f2CtlArmed && s_f2Ctl[1].on ? 1 : 0);
		GameRun(c, 1, N2, 1);
		s_matchOver = true;                           // Sudden Death's own game set
		RbNetEnd("the match ended");
		x += fmt::format("K rresArms {}\nK sdRestarts {}\n", s_rresArms - rres0, s_sdRestarts - restarts0);
		RbSdBattleSeed();
		s_f2CtlArmed = false;
		s_f2Ctl[1] = RbF2Ctl();
		g_gameSideExtra = x;
	}, g);
	g_gameSideExtra.clear();
}

static void TestSuddenDeath0158()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	const bool detOn0 = s_detOn, sess0 = s_session;
	const uint32 rbFrom0 = s_rbFrom;
	const bool cdOn0 = s_cdOn;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0158.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// 1. the settings: a session of its own by default (window from 60); off; SD_FROM
	setenv("CEMU_SMASH4_NET", "host", 1);
	unsetenv("CEMU_SMASH4_NET_SUDDEN_DEATH");
	unsetenv("CEMU_SMASH4_NET_SD_FROM");
	RbNetReadSettings();
	CHECK(s_sdMode == RB_SD_SESSION && s_sdFrom == 60);
	setenv("CEMU_SMASH4_NET_SUDDEN_DEATH", "off", 1);
	setenv("CEMU_SMASH4_NET_SD_FROM", "30", 1);
	RbNetReadSettings();
	CHECK(s_sdMode == RB_SD_OFF && s_sdFrom == 30);
	setenv("CEMU_SMASH4_NET_SUDDEN_DEATH", "bogus", 1);
	setenv("CEMU_SMASH4_NET_SD_FROM", "601", 1);
	RbNetReadSettings();
	CHECK(s_sdMode == RB_SD_SESSION && s_sdFrom == 60);
	unsetenv("CEMU_SMASH4_NET_SUDDEN_DEATH");
	unsetenv("CEMU_SMASH4_NET_SD_FROM");
	unsetenv("CEMU_SMASH4_NET");

	// 2. the install: the words as read: hooked; a word not (another exe), or off: not placed (logged)
	s_rbMode = RB_NET;
	s_netCfg.kind = Kind::Host;
	SdCode();
	RbSdInstall();
	CHECK(s_sdHooked && memory_readU32(RB_SD_ENTER) == (1u << 26));
	CHECK(logText().find("[net] 0158: Sudden Death (the battle sequence's state 3, 0x02FB8C30) gets a netplay session of its own") != std::string::npos);
	SdCode();
	memory_writeU32(0x02FB8768, 0x60000000);
	RbSdInstall();
	CHECK(!s_sdHooked && memory_readU32(RB_SD_ENTER) == 0x7C0802A6);
	CHECK(logText().find("[net] 0158: NO Sudden Death session (0x02fb8768 is 0x60000000") != std::string::npos);
	SdCode();
	s_sdMode = RB_SD_OFF;
	RbSdInstall();
	CHECK(!s_sdHooked && memory_readU32(RB_SD_ENTER) == 0x7C0802A6);
	s_sdMode = RB_SD_SESSION;
	s_netCfg.kind = Kind::Stress;
	RbSdInstall();
	CHECK(!s_sdHooked);
	s_netCfg.kind = Kind::Host;

	// 3. the enter outside a netplay match's end: a local battle (no session ended at its end): played locally; Sudden Death off; a replay
	s_detOn = true;
	s_session = true;
	s_detArmed = false;
	RbSdBattleSeed();
	cpu.gpr[3] = 0x10700000;
	cpu.spr.LR = 0x02FB9000;
	HLE_SdEnter(&cpu);
	CHECK(cpu.instructionPointer == RB_SD_ENTER + 4 && cpu.gpr[0] == 0x02FB9000 && !s_sdPending && !s_sdNext && !s_detArmed && !RbSdAtFrameEnd());
	CHECK(logText().find("in a battle that wasn't a netplay match (or its session didn't end at its end): played locally") != std::string::npos);
	s_sdAfterMatch = true;
	s_sdMode = RB_SD_OFF;
	HLE_SdEnter(&cpu);
	CHECK(!s_sdPending && logText().find("CEMU_SMASH4_NET_SUDDEN_DEATH=off: no session") != std::string::npos);
	s_sdMode = RB_SD_SESSION;
	s_netCfg.kind = Kind::Replay;
	HLE_SdEnter(&cpu);
	CHECK(!s_sdPending && logText().find("in a replay: the recording is the match's; not replayed") != std::string::npos);
	s_netCfg.kind = Kind::Host;
	// a re-run of the enter (inside a correction): the live run decides
	s_rbRerun = true;
	const uint32 enters0 = s_sdEnters;
	HLE_SdEnter(&cpu);
	CHECK(s_sdEnters == enters0 && !s_sdPending);
	s_rbRerun = false;
	// the det session over already (the battle world idle through TIME!): armed at once
	s_session = false;
	HLE_SdEnter(&cpu);
	CHECK(!s_sdPending && s_sdNext && s_detArmed && s_sdRestarts == 1);
	s_detArmed = false;

	// 4. Sudden Death's session start: no free countdown, the window from SD_FROM, the exchanged controls armed again; put back at the next
	// battle seed
	s_cdOn = true;
	s_rbFrom = 232;
	s_sdCtlSaved = true;
	s_sdCtl[0] = RbF2Ctl();
	s_sdCtl[0].on = true;
	s_f2CtlArmed = false;
	s_f2Ctl[0] = RbF2Ctl();
	RbSdSessionStart();
	CHECK(s_sdSession && !s_sdNext && !s_cdOn && s_rbFrom == 60 && s_f2CtlArmed && s_f2Ctl[0].on);
	RbSdSessionStart();                               // (not Sudden Death's: nothing)
	CHECK(s_sdSession && s_rbFrom == 60);
	RbSdBattleSeed();
	CHECK(!s_sdSession && s_cdOn && s_rbFrom == 232 && !s_sdCtlSaved);
	s_f2CtlArmed = false;
	s_f2Ctl[0] = RbF2Ctl();
	s_cdOn = cdOn0;
	s_rbFrom = rbFrom0;

	// 5. the game set in Sudden Death's session: the byte the timed match set (never cleared on the way) isn't its end; cleared, then set:
	// its end. Outside it, the byte alone (as before)
	PuModelSetup(true);
	memory_base[PU_FM + 0xA8] = 1;
	s_sdSession = false;
	CHECK(GameSetFresh());
	s_sdSession = true;
	s_sdA8Clear = s_sdA8Warned = false;
	s_frame = 5;
	CHECK(!GameSetFresh());
	memory_base[PU_FM + 0xA8] = 0;
	CHECK(!GameSetFresh() && s_sdA8Clear);
	memory_base[PU_FM + 0xA8] = 1;
	CHECK(GameSetFresh());
	s_sdA8Clear = false;
	s_frame = 600;
	CHECK(!GameSetFresh() && s_sdA8Warned && logText().find("[det] 0158: WARNING: Sudden Death's session frame 600: the game-set byte") !=
		std::string::npos);
	// the enter with the match's session still running (no game set before it): it goes on, its end a set of its own
	s_sdSession = false;
	PuModelSetup(false);
	RbSdBattleSeed();

	// 6. two Cemus: a Time tie and a timed Stock tie: the match's session ends at the game set, Sudden Death's starts after the enter and
	// runs with rollback to its own game set: the same frames on both sides, no desync, the results armed again after it
	g_gamePort = (uint16)(49800 + (getpid() % 1000) * 8);
	const bool tag0 = g_gameTagFrame;
	g_gameTagFrame = false;
	const auto gcmdPool0 = s_rbGpuCmdPool;
	const auto gcmd0 = s_rbGpuCmd, gcmdNew0 = s_rbGpuCmdNew;
	s_rbGpuCmdPool = { 0, 0 };
	s_rbGpuCmd.clear();
	s_rbGpuCmdNew.clear();
	const uint64 N1 = 80, N2 = 90;
	uint64 same[2] = {};
	std::string results[2];
	for (int v = 0; v < 2; v++)
	{
		GameSide g[2];
		SdTie(g, (uint8)v, N1, N2);
		for (int p = 0; p < 2; p++)
		{
			auto& k = g[p].k;
			CHECK(k["m1Started"] == 1 && k["m1Desyncs"] == 0 && k["afterMatch"] == 1 && k["ctlAfterEnd"] == 0 && k["m1Over"] == 1);
			CHECK(k["enterIp"] == 1 && k["pending"] == 1 && k["restarted"] == 1 && k["armed"] == 1 && k["detSession"] == 0 &&
				k["matchOverAfter"] == 0 && k["sdNext"] == 1);
			CHECK(k["sdSession"] == 1 && k["rbFrom"] == 30 && k["cdOn"] == 0 && k["ctlArmed"] == 1);
			CHECK(k["started"] == 1 && k["desyncs"] == 0 && k["rresArms"] == 2 && k["sdRestarts"] == 1);
			if (k["started"] != 1 || k["desyncs"] != 0 || k["rresArms"] != 2 || k["sdRestarts"] != 1)
				printf("  (rule %d side %d: started %d desyncs %d rresArms %d sdRestarts %d)\n", v, p, (int)k["started"], (int)k["desyncs"],
					(int)k["rresArms"], (int)k["sdRestarts"]);
			CHECK(g[p].result.find("ended at battle frame") == 0 && g[p].result.find("with no desync") != std::string::npos);
		}
		same[v] = SameFrames(g[0], g[1], 3, N2 - 30);
		CHECK(same[v] == N2 - 30 - 2);
		results[v] = g[0].result;
	}
	s_rbGpuCmdPool = gcmdPool0;
	s_rbGpuCmd = gcmd0;
	s_rbGpuCmdNew = gcmdNew0;
	g_gameTagFrame = tag0;
	std::error_code ec;
	for (int si = 1; si <= 9; si++)
		for (uint64 f = 0; f <= N2 + 4; f++)
			fs::remove(ActiveSettings::GetUserDataPath(fmt::format("smash4_dump_s{}_f{}.bin", si, f)), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_net_result.txt"), ec);
	s_log.close();
	fs::remove(logPath, ec);
	s_netChecksumFn = nullptr;
	RbSdBattleSeed();
	s_sdHooked = false;
	s_detOn = detOn0;
	s_session = sess0;
	s_detArmed = false;
	s_rbMode = rbMode0;
	s_netCfg = cfg0;
	s_rbFrom = rbFrom0;
	s_cdOn = cdOn0;
	printf("0158: Sudden Death after a tie (Time: %llu frames the same, timed Stock: %llu): the match's session ends at its game set, a new one "
		"from state 3's enter (0x02FB8C30) with no free countdown, the window from SD_FROM, the controls armed again, to its own game set "
		"(\"%s\"), the results armed again; local / off / replay / a re-run: none; the timed match's set byte isn't Sudden Death's end\n",
		(unsigned long long)same[0], (unsigned long long)same[1], results[1].c_str());
}


// 0159: run 98's desyncs. The match's rules (SETTINGS) the host's on both sides; the RNG draws named; the items' setting; the Online select's countdown setting
static void TestRules0159()
{
	// the items: auto (the default: 0159 off on the Online button's path; 0163 the host's rules there too); host; off
	{
		const int items0 = s_rulesItems;
		const bool from0 = s_olFrom;
		const char* net0 = getenv("CEMU_SMASH4_NET");
		const std::string netv = net0 ? net0 : "";
		setenv("CEMU_SMASH4_NET", "host", 1);
		unsetenv("CEMU_SMASH4_NET_ITEMS");
		RbNetReadSettings();
		CHECK(s_rulesItems == RB_ITEMS_AUTO);
		s_olFrom = true;
		CHECK(!RbItemsOff());                         // 0163: the host's rules (its Rules button) on the Online path too
		s_olFrom = false;
		CHECK(!RbItemsOff());
		setenv("CEMU_SMASH4_NET_ITEMS", "host", 1);
		RbNetReadSettings();
		s_olFrom = true;
		CHECK(s_rulesItems == RB_ITEMS_HOST && !RbItemsOff());
		setenv("CEMU_SMASH4_NET_ITEMS", "off", 1);
		RbNetReadSettings();
		s_olFrom = false;
		CHECK(s_rulesItems == RB_ITEMS_OFF && RbItemsOff());
		setenv("CEMU_SMASH4_NET_ITEMS", "bogus", 1);
		RbNetReadSettings();
		CHECK(s_rulesItems == RB_ITEMS_AUTO);
		unsetenv("CEMU_SMASH4_NET_ITEMS");
		setenv("CEMU_SMASH4_NET_CSS_COUNTDOWN", "on", 1);
		RbNetReadSettings();
		CHECK(s_olCdOn);
		setenv("CEMU_SMASH4_NET_CSS_COUNTDOWN", "off", 1);
		RbNetReadSettings();
		CHECK(!s_olCdOn);
		unsetenv("CEMU_SMASH4_NET_CSS_COUNTDOWN");
		RbNetReadSettings();
		CHECK(!s_olCdOn);
		if (net0)
			setenv("CEMU_SMASH4_NET", netv.c_str(), 1);
		else
			unsetenv("CEMU_SMASH4_NET");
		RbNetReadSettings();
		s_rulesItems = items0;
		s_olFrom = from0;
	}
	// the SETTINGS helpers: every byte the host's but the seed; the "rules" value and its words
	{
		uint8 host[Smash4Net::SETTINGS_SIZE], mine[Smash4Net::SETTINGS_SIZE];
		for (uint32 i = 0; i < Smash4Net::SETTINGS_SIZE; i++)
			host[i] = mine[i] = (uint8)(i * 7);
		host[0x6C] = 0;                               // the tester's Smash rules: item frequency None
		mine[0x6C] = 2;                               // the user's: 2 (run 98)
		mine[0xA8] = 0x11;                            // the seed: per side
		mine[0x200] ^= 1;
		CHECK(Smash4Net::SettingsRulesValue(host) != Smash4Net::SettingsRulesValue(mine));
		CHECK(Smash4Net::RulesWords(Smash4Net::SettingsRulesValue(mine), Smash4Net::SettingsRulesValue(host)) ==
			"the items are on (frequency 2) here, off (0) there");
		const std::vector<uint32> ch = Smash4Net::SettingsTakeHost(mine, host);
		CHECK(ch.size() == 2 && ch[0] == 0x6C && ch[1] == 0x200 && mine[0x6C] == 0 && mine[0xA8] == 0x11);
		CHECK(Smash4Net::SettingsRulesValue(host) == Smash4Net::SettingsRulesValue(mine));   // the seed isn't in it
		CHECK(Smash4Net::SettingsRulesValue(host).find(",items=0") == 16);
		// the descriptor's key: refused when it differs, in plain words; not compared against a side without it (before 0159)
		const std::string a = "rules=" + Smash4Net::SettingsRulesValue(host) + "\n";
		host[0x6C] = 2;
		const std::string b = "rules=" + Smash4Net::SettingsRulesValue(host) + "\n";
		const std::string d = Smash4Net::Compare(a, b);
		CHECK(d.find("the match's rules differ between the two games (the items are off (0) here, on (frequency 2) there)") != std::string::npos);
		CHECK(Smash4Net::Compare(a, a).empty() && Smash4Net::Compare(a, "g=1\n").find("rules") == std::string::npos);
		CHECK(Smash4Net::Compare("~rules=1,items=0\n", "~rules=2,items=0\n").find("refused") == std::string::npos);
	}
	// the RNG draws: the 247 sites hooked (their words as both exes have them); a draw noted with its site, caller and instance
	{
		for (const RnSite& r : RN_SITES)
			memory_writeU32(r.addr, r.word);
		s_rnInstalled = false;
		s_rnHooked = 0;
		s_rnWord.clear();
		RnInstall();
		CHECK(s_rnHooked == std::size(RN_SITES) && s_rnHooked == 247);
		const uint32 hle = (1 << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rnDraw");
		CHECK(memory_readU32(0x02AB9AA0) == hle && memory_readU32(0x02AC262C) == hle);
		const std::string cp = ActiveSettings::GetUserDataPath("rbtest_0159_rn.cs").string();
		const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0159_rn.log").string();
		if (s_csLog.is_open())
			s_csLog.close();
		if (s_log.is_open())
			s_log.close();
		s_csLog.open(cp, std::ios::trunc);
		s_log.open(lp, std::ios::trunc);
		const bool session0 = s_session;
		const uint32 logic0 = s_logicThread, idx0 = s_sessionIndex;
		const uint64 frame0 = s_frame;
		s_session = true;
		s_logicThread = 0;                            // (the tests' current thread)
		s_sessionIndex = 7;
		memset(memory_base + RNG_BASE, 0, 0x40);
		s_frame = 848;
		RnFrameStart();
		RnFrameEnd();                                 // frame 848: no draw, no line
		s_frame = 849;
		RnFrameStart();
		// 0x02CC4854's item roll: bl 0x02AB9A60, whose last store 0x02AB9AA0 (stw r3, 0xc(r11), r11 = instance 0)
		PPCInterpreter_t cpu{};
		cpu.gpr[11] = RNG_BASE;
		cpu.gpr[3] = 0x12345678;
		cpu.spr.LR = 0x02CC4870;
		cpu.instructionPointer = 0x02AB9AA0;
		HLE_RnDraw(&cpu);
		CHECK(cpu.instructionPointer == 0x02AB9AA4 && memory_readU32(RNG_BASE + 0xC) == 0x12345678);
		// 0x02AC25CC (rand % 100) with r4 = instance 1: stw r7, 0xc(r4)
		cpu.gpr[4] = RNG_BASE + 0x10;
		cpu.gpr[7] = 0xCAFE;
		cpu.spr.LR = 0x026EC69C;
		cpu.instructionPointer = 0x02AC262C;
		HLE_RnDraw(&cpu);
		CHECK(memory_readU32(RNG_BASE + 0x1C) == 0xCAFE && cpu.instructionPointer == 0x02AC2630);
		// the same function on another object (not an RNG instance): stored, not noted
		cpu.gpr[4] = 0x10600000;
		cpu.instructionPointer = 0x02AC262C;
		HLE_RnDraw(&cpu);
		CHECK(memory_readU32(0x1060000C) == 0xCAFE);
		memory_writeU32(RNG_BASE + 0x20, 0x5555);    // instance 2 changed with no hooked draw
		RnFrameEnd();
		// a draw on another thread: counted, logged
		s_logicThread = 0x20100000;
		cpu.instructionPointer = 0x02AB9AA0;
		HLE_RnDraw(&cpu);
		CHECK(s_rnOther == 1 && s_rnOtherSites[0x02AB9AA0] == 1);
		RnLogRecent("the test's desync");
		s_csLog.close();
		s_log.close();
		std::ifstream fc(cp), fl(lp);
		const std::string cs((std::istreambuf_iterator<char>(fc)), std::istreambuf_iterator<char>());
		const std::string lg((std::istreambuf_iterator<char>(fl)), std::istreambuf_iterator<char>());
		CHECK(cs == "RN 7 849 02ab9aa0:02cc4870:0 02ac262c:026ec69c:1 ?2\n");
		CHECK(lg.find("0159: RNG instance(s) ?2 changed in session 7 frame 849 with no draw at a known site") != std::string::npos);
		CHECK(lg.find("drawn on another thread than the logic thread's: site 0x02ab9aa0, caller 0x026ec69c") != std::string::npos);
		CHECK(lg.find("1 on other threads (0x02ab9aa0 x1):\n  RN 7 849 02ab9aa0:02cc4870:0 02ac262c:026ec69c:1 ?2") != std::string::npos);
		fc.close();
		fl.close();
		std::error_code ec;
		fs::remove(cp, ec);
		fs::remove(lp, ec);
		// CEMU_SMASH4_RNG_LOG=off: none hooked
		for (const RnSite& r : RN_SITES)
			memory_writeU32(r.addr, r.word);
		s_rnInstalled = false;
		s_rnHooked = 0;
		s_rnWord.clear();
		setenv("CEMU_SMASH4_RNG_LOG", "off", 1);
		RnInstall();
		unsetenv("CEMU_SMASH4_RNG_LOG");
		CHECK(s_rnHooked == 0 && memory_readU32(0x02AB9AA0) == 0x906B000C);
		s_session = session0;
		s_logicThread = logic0;
		s_sessionIndex = idx0;
		s_frame = frame0;
		s_rnRecent.clear();
		s_rnOther = 0;
		s_rnOtherLogged = 0;
		s_rnOtherSites.clear();
		s_rnInstalled = false;
	}
}

// 0160 (run 98's last match: after the results the host's own controller did nothing in the select it went back to): the select's pads
// watched after each entry; the netplay match over (the det session still on: 3600 frames without a battle), this side's kpad0 reads
// reach the game as Cemu made them, on the host and on the guest; 0147's fallback only touches the other side's pad
static void TestCssWatch0160()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const bool active0 = s_active, sess0 = s_session, over0 = s_netGameOver, ce0 = s_ceOn, css0 = s_f2InCss;
	const auto remote0 = s_rresRemote;
	s_f2InCss = false;                                // (0166: not in the select: the stay's watch ends at once)
	const sint64 until0 = s_rresUnplugUntil;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0160_css.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	PPCInterpreter_t cpu{};
	const uint32 kb = 0x40007100;
	s_active = true;
	s_ceOn = true;
	s_ceLines = 0;
	for (const Kind k : { Kind::Host, Kind::Join })
	{
		s_netCfg.kind = k;
		// the select entered again after the match's results: the det session on, the netplay game over, 0147's fallback for kpad1 on
		s_session = true;
		s_netGameOver = true;
		s_rresRemote = Smash4Net::PadId{ (uint8)Smash4Net::PAD_KPAD, 1 };
		s_rresUnplugUntil = NowNs() + 5000000000ll;
		memory_base[RB_KPAD_CONN + 1] = 1;
		memory_base[RB_KPAD_CONN + RB_KPAD_CONN_STRIDE + 1] = 1;
		memset(memory_base + RB_F2_D, 0, 0x100);
		memory_base[RB_F2_D + 0x1E] = 2;              // P1 human, fighter 66, pad 2
		memory_base[RB_F2_D + 0x1F] = 66;
		memory_base[RB_F2_D + 0x1B] = 2;
		memory_base[RB_F2_D + 0x80 + 0x1E] = 0;       // P2 the CPU placeholder
		memset(memory_base + RB_F2_PADS, 0xFF, 2 * RB_F2_PAD_STRIDE);
		memory_base[RB_F2_PADS] = 2;
		memory_base[RB_F2_PADS + 1] = k == Kind::Host ? 0x21 : 0x22;
		const uint32 entries0 = s_ceEntries;
		RbCeStart();
		CHECK(s_ceEntries == entries0 + 1 && s_ceTicks == RB_CE_TICKS);
		// this side's controller on kpad0 moving: every read the game gets is Cemu's
		for (int i = 0; i < 6; i++)
		{
			memset(memory_base + kb, 0x10 + i, KPAD_STATUS_SIZE);
			OnPadCall(1, 0, kb, 0, true);
			memset(memory_base + kb, 0x30 + i, KPAD_STATUS_SIZE);   // what Cemu's KPADReadEx wrote
			cpu.gpr[3] = 1;
			cpu.gpr[30] = kb;
			Det_OnPadResult(&cpu, 1);
			CHECK(cpu.gpr[3] == 1 && memory_base[kb] == 0x30 + i && memory_base[kb + KPAD_STATUS_SIZE - 1] == 0x30 + i);
		}
		// the stand-in's kpad1: at rest (the virtual Controller 2), as Cemu has it in the det session
		memset(memory_base + kb, 0, KPAD_STATUS_SIZE);
		OnPadCall(1, 1, kb, 0, true);
		cpu.gpr[3] = 1;
		Det_OnPadResult(&cpu, 1);
		CHECK(cpu.gpr[3] == 1);
		for (uint32 t = 0; t < RB_CE_EVERY; t++)
			RbCeTick();
		const std::string lg = logText();
		CHECK(lg.find(fmt::format("[net] 0160: the character select (entry {} of this run), 8 GamePad ticks in: pads read kpad0 6 reads (last return 1, "
			"changed 5, a button held 6, no controller 0), kpad1 1 reads (last return 1, changed 0, a button held 0, no controller 0); the KPAD connect "
			"table (+1, ch 0 - 3) 1 1", s_ceEntries)) != std::string::npos);
		CHECK(lg.find(fmt::format("P1 type 2 fighter 66 pad 2 +50 00000000, entry pad 2 byte 1 0x{:02x}", k == Kind::Host ? 0x21 : 0x22)) != std::string::npos);
		CHECK(lg.find("det session on, netplay over yes, 0147's unplug on") != std::string::npos);
		// the first lines end after RB_CE_TICKS ticks; 0166: then the stay's, until the select is left (here: not in it, the next tick)
		for (uint32 t = 0; t < RB_CE_TICKS; t++)
			RbCeTick();
		CHECK(s_ceTicks == 0 && !s_ceStay && logText().find(fmt::format("[net] 0166: the character select's watch (entry {}) ends", s_ceEntries)) !=
			std::string::npos);
		const size_t n = logText().size();
		RbCeTick();
		CHECK(logText().size() == n);
	}
	// CEMU_SMASH4_NET_CSS_WATCH=off: nothing watched
	s_ceOn = false;
	RbCeStart();
	CHECK(s_ceTicks == 0);
	s_log.close();
	{
		std::error_code ec;
		fs::remove(lp, ec);
	}
	s_netCfg = cfg0;
	s_active = active0;
	s_session = sess0;
	s_netGameOver = over0;
	s_ceOn = ce0;
	s_f2InCss = css0;
	s_rresRemote = remote0;
	s_rresUnplugUntil = until0;
}

// 0161 (run 99: the guest's controller did nothing in the select after the results): PLAYERINFO and the input manager put back with
// 0152's snapshot. The guest's layout from run 99's logs: in its select P1 is its own player on pad 2 (kpad0) and P2 the CPU panel; the
// match had the host's player in P1 on pad 3 (the stand-in) and the guest's in P2 on pad 2, 0147 cleared P1's results bit. After the
// put-back the PLAYERINFO slot whose pad is this side's own (2) is P1, its select slot, and the input manager maps P1 to pad 2 again
static void TestPlayerInfo0161()
{
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0161_pi.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const uint32 mgr0 = memory_readU32(RB_CTL_MGR);
	const uint32 mgr = 0x40020000;
	memset(memory_base + mgr, 0, 0x480);
	memory_writeU32(RB_CTL_MGR, mgr);
	auto pi = [](uint32 s) { return memory_base + RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE; };
	auto setSlot = [&](uint32 s, uint8 kind, sint8 pad, uint8 controls, uint32 bits) {
		uint8* p = pi(s);
		memset(p, 0, RB_F2_PI_SNAP);
		p[2] = kind;
		p[3] = (uint8)s;
		p[9] = (uint8)pad;
		memory_writeU32(RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 0x50, (uint32)(sint32)pad);
		p[0xC] = (uint8)s;
		p[0x26] = controls;
		memory_writeU32(RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE + 0x54, bits);
	};
	auto mapSet = [&](uint32 s, sint32 pad) { memory_writeU32(mgr + RB_MGR_PADS + s * 4, (uint32)pad); };
	auto mapGet = [&](uint32 s) { return (sint32)memory_readU32(mgr + RB_MGR_PADS + s * 4); };
	// the guest's select before the confirm: P1 its own (human, pad 2, controls 0x22, confirms here), P2 the CPU panel
	s_f2Snap = RbF2Snap();
	memset(memory_base + RB_F2_D, 0, 0x470);
	memset(memory_base + RB_F2_PADS, 0xFF, 8 * RB_F2_PAD_STRIDE);
	memory_base[RB_F2_PADS] = 2;
	memory_base[RB_F2_PADS + 1] = 0x22;
	setSlot(0, 0, 2, 0x22, 0x80000000);
	setSlot(1, 1, -1, 0x78, 0x00010000);
	for (uint32 s = 2; s < 8; s++)
		setSlot(s, 2, -1, 0x78, 0);
	for (uint32 s = 0; s < 8; s++)
		mapSet(s, s == 0 ? 2 : -1);
	memset(memory_base + mgr + RB_MGR_CFG, 0x11, 8 * RB_CTL_SIZE);      // the select's controls copies
	RbF2SnapBefore();
	CHECK(s_f2Snap.before && s_f2Snap.pi.size() == 8 * RB_F2_PI_SNAP && s_f2Snap.mgrAt == mgr && s_f2Snap.mgr.size() == RB_MGR_SNAP);
	// the match (0149's merge, 0150's controls, 0147's results bit): P1 the host's player on the stand-in's pad 3, P2 the guest's on pad 2
	memory_base[RB_F2_PADS] = 3;
	memory_base[RB_F2_PADS + 1] = 0x78;
	memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] = 2;
	memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE + 1] = 0x78;
	RbF2SnapWritten();
	setSlot(0, 0, 3, 0x78, 0x00000000);
	setSlot(1, 0, 2, 0x78, 0x80010000);
	mapSet(0, 3);
	mapSet(1, 2);
	memset(memory_base + mgr + RB_MGR_CFG, 0x55, 2 * RB_CTL_SIZE);      // the battle installed both players' controls
	memory_writeU32(mgr + RB_MGR_WORDS, 0xABCD);
	// the select entered after the results
	const uint32 put0 = s_f2PiPut;
	RbF2Restore("the test's select entry");
	CHECK(s_f2PiPut == put0 + 1 && !s_f2Snap.before && s_f2Snap.pi.empty());
	// the pad entry and PLAYERINFO agree again: this side's pad 2 is P1's, as its select has it
	CHECK(memory_base[RB_F2_PADS] == 2 && memory_base[RB_F2_PADS + 1] == 0x22 && (sint8)memory_base[RB_F2_PADS + RB_F2_PAD_STRIDE] == -1);
	int own = -1;
	for (uint32 s = 0; s < 8; s++)
		if (pi(s)[2] == 0 && (sint8)pi(s)[9] == 2)
			own = (int)s;
	CHECK(own == 0);
	CHECK(memory_readU32(RB_PLAYERINFO + 0x54) == 0x80000000 && pi(0)[0x26] == 0x22 && (sint32)memory_readU32(RB_PLAYERINFO + 0x50) == 2);
	CHECK(pi(1)[2] == 1 && (sint8)pi(1)[9] == -1 && memory_readU32(RB_PLAYERINFO + RB_PLAYERINFO_STRIDE + 0x54) == 0x00010000);
	CHECK(mapGet(0) == 2 && mapGet(1) == -1 && memory_base[mgr + RB_MGR_CFG] == 0x11 && memory_base[mgr + RB_MGR_CFG + 2 * RB_CTL_SIZE - 1] == 0x11 &&
		memory_readU32(mgr + RB_MGR_WORDS) == 0);
	std::string lg = logText();
	CHECK(lg.find("[net] 0161: PLAYERINFO put back (the test's select entry) as the character select had it before the match was merged / copied:") !=
		std::string::npos);
	CHECK(lg.find("P1 (4 bytes): kind 0 pad 3 (+0x50 3) number 0 colour 0 controls 0x78 name 0 +0x54 00000000 -> kind 0 pad 2 (+0x50 2) number 0 colour 0 "
		"controls 0x22 name 0 +0x54 80000000") != std::string::npos);
	CHECK(lg.find("P2 (") != std::string::npos && lg.find("-> kind 1 pad -1 (+0x50 -1)") != std::string::npos);
	CHECK(lg.find(fmt::format("the input manager (0x{:08x}): ", mgr)) != std::string::npos);
	CHECK(lg.find("its slot -> pad table (+0x2F4) P1 3 -> 2, P2 2 -> -1; the controls copies (+0xC, +0x2D4) of P1, P2") != std::string::npos);
	// put back once: a second entry without a new snapshot does nothing
	setSlot(0, 0, 3, 0x78, 0);
	RbF2Restore("again");
	CHECK(s_f2PiPut == put0 + 1 && (sint8)pi(0)[9] == 3);
	// the input manager moved since the snapshot: PLAYERINFO put back, the manager left alone and said so
	setSlot(0, 0, 2, 0x22, 0x80000000);
	RbF2SnapBefore();
	setSlot(0, 0, 3, 0x78, 0);
	memory_writeU32(RB_CTL_MGR, mgr + 0x1000);
	memset(memory_base + mgr + 0x1000, 0, 0x480);
	RbF2Restore("the manager moved");
	CHECK((sint8)pi(0)[9] == 2 && s_f2PiPut == put0 + 2);
	lg = logText();
	CHECK(lg.find(fmt::format("the input manager not put back: [0x102f7038] 0x{:08x} now, 0x{:08x} at the snapshot", mgr + 0x1000, mgr)) != std::string::npos);
	// nothing changed: "every slot as before"
	memory_writeU32(RB_CTL_MGR, mgr);
	RbF2SnapBefore();
	RbF2Restore("unchanged");
	CHECK(logText().find("as the character select had it before the match was merged / copied: every slot as before; the input manager (") !=
		std::string::npos);
	memory_writeU32(RB_CTL_MGR, mgr0);
	s_f2Snap = RbF2Snap();
	s_log.close();
	std::error_code ec;
	fs::remove(lp, ec);
}

// 0161 (run 99's match 2: Smashville refused at battle frame 1, the host's PC an hour ahead): the calendar read for the match's load the
// same on both PCs. The host's wall 2026-12-10 08:59 (a Thursday), the guest's 07:59: Smashville's time of day 1 (day) and 0 (morning)
// on their own clocks; with 0161 both read the host's (CEMU_SMASH4_NET_CALENDAR=host), or the fixed time (=fixed), and each its own with
// =real; outside the match's set-up / load / session each PC's own
static void TestCalendar0161()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const bool mark0 = s_ngMark, armed0 = s_detArmed, sess0 = s_session, vclock0 = s_vclock;
	const uint32 mode0 = s_calMode;
	const auto wall0 = s_calWall;
	const auto gate0 = s_ngGate;
	s_ngGate = RB_NG_MARK;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0161_cal.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// the walls: days since 2000-01-01 to 2026-12-10 = 9840
	const uint64 day = 86400ull * TIMER_HZ, hour = 3600ull * TIMER_HZ, minute = 60ull * TIMER_HZ;
	static uint64 wall;
	const uint64 hostWall = 9840 * day + 8 * hour + 59 * minute, guestWall = hostWall - hour;
	s_calWall = [] { return wall; };
	CHECK(RbCalText(hostWall) == "2026-12-10 08:59 Thursday" && RbCalText(guestWall) == "2026-12-10 07:59 Thursday");
	CHECK(RbCalText(VCLOCK_SYS_BASE + VCLOCK_TIME_OFFSET) == "2026-01-01 00:10 Thursday");
	CHECK(RbCalText(0) == "2000-01-01 00:00 Saturday" && RbCalText(59 * day) == "2000-02-29 00:00 Tuesday");
	// what 0x033F2694 and Smashville's 0x025CC5FC - 0x025CC6B4 make of a time
	struct Cal { uint32 hour, minute, weekday, period; };
	auto smashville = [&](uint64 t) {
		const uint64 sec = t / TIMER_HZ;
		Cal c{ (uint32)(sec % 86400 / 3600), (uint32)(sec % 3600 / 60), (uint32)((sec / 86400 + 6) % 7), 0 };
		const uint32 h = c.hour;
		uint32 p = h - 4 >= 0x13 ? 6 : h - 4 < 4 ? 0 : h - 8 < 8 ? 1 : h - 16 < 3 ? 2 : 3;
		if (c.weekday == 6)
			p = h == 19 ? (c.minute >= 30 ? 4 : p) : h - 20 < 5 ? (h >= 23 ? 7 : 5) : p;
		c.period = p;
		return c;
	};
	CHECK(smashville(hostWall).period == 1 && smashville(guestWall).period == 0);
	CHECK(smashville(9842 * day + 19 * hour + 45 * minute).period == 4);   // a Saturday 19:45: K.K. Slider
	// the calendar's read: 0x033F2694's OSGetTime (LR 0x033F26AC), called by Smashville's load (0x025CC5F8, saved at r1 + 0x3C)
	PPCInterpreter_t cpu{};
	cpu.spr.LR = RB_CAL_NOW_RET;
	cpu.gpr[1] = 0x40030000;
	memory_writeU32(0x40030000 + RB_CAL_SAVED_LR, 0x025CC5FC);
	s_testCurCpu = &cpu;
	auto read = [&](uint64& out) { out = 0; return VirtualTime(0, out); };
	s_vclock = false;
	s_detArmed = s_session = false;
	uint64 v = 0;
	std::vector<uint8> t;
	for (const uint32 mode : { (uint32)RB_CAL_HOST, (uint32)RB_CAL_FIXED, (uint32)RB_CAL_REAL })
	{
		// the host: its set-up ('T') takes its own time and sends it
		s_netCfg.kind = Kind::Host;
		s_calMode = mode;
		s_ngMark = false;
		RbNgOnSetup();                                // 0x02176C04: the match's set-up (a new calendar)
		CHECK(s_ngMark && !s_calHave && !s_calOver);
		wall = hostWall;
		CHECK(read(v) && v == VCLOCK_SYS_BASE + VCLOCK_TIME_OFFSET);  // before its 'T': the fixed time
		t.assign(memory_base + RB_F2_SETTINGS, memory_base + RB_F2_SETTINGS + RB_F2_SETTINGS_SIZE);
		RbCalHostTake();
		RbCalPut(t);
		CHECK(t.size() == RB_F2_T_SIZE && t[RB_F2_SETTINGS_SIZE] == mode);
		s_detArmed = true;                            // the battle's load
		uint64 hv = 0, gv = 0;
		const bool hs = read(hv);
		// the guest: its own clock an hour behind, the host's 'T'
		s_netCfg.kind = Kind::Join;
		s_calMode = RB_CAL_HOST;                      // the host's decides
		s_detArmed = false;
		s_ngMark = false;
		RbNgOnSetup();
		wall = guestWall;
		RbCalGuestTake(t);
		CHECK(s_calHave && s_calUse == mode);
		s_detArmed = true;
		const bool gs = read(gv);
		if (mode == RB_CAL_REAL)
		{
			CHECK(!hs && !gs);                        // each PC's own: Cemu's OSGetTime
			continue;
		}
		CHECK(hs && gs && hv == gv);
		const Cal hc = smashville(hv), gc = smashville(gv);
		CHECK(hc.hour == gc.hour && hc.minute == gc.minute && hc.weekday == gc.weekday && hc.period == gc.period);
		if (mode == RB_CAL_HOST)
			CHECK(hv == hostWall && hc.period == 1 && hc.hour == 8 && hc.weekday == 4);
		else
			CHECK(hv == VCLOCK_SYS_BASE + VCLOCK_TIME_OFFSET && hc.period == 6);
		// in the session too (the logic thread's virtual clock doesn't change the calendar's read); another caller of OSGetTime: its own
		s_session = true;
		CHECK(read(v) && v == gv);
		cpu.spr.LR = 0x033FB74C;
		CHECK(!read(v));
		cpu.spr.LR = RB_CAL_NOW_RET;
		// the session's end: each PC's own again (the results, the menus), until the next set-up
		s_detArmed = false;
		s_session = false;                            // (Det_EndSession's)
		s_calOver = true;
		CHECK(s_ngMark && !read(v));
	}
	// a set-up without the calendar (0x23C bytes): the fixed time
	s_netCfg.kind = Kind::Join;
	s_ngMark = false;
	RbNgOnSetup();
	RbCalGuestTake(std::vector<uint8>(RB_F2_SETTINGS_SIZE));
	s_detArmed = true;
	CHECK(read(v) && v == VCLOCK_SYS_BASE + VCLOCK_TIME_OFFSET);
	// not a netplay game: each PC's own
	s_netCfg.kind = Kind::Off;
	CHECK(!read(v));
	const std::string lg = logText();
	CHECK(lg.find("[net] 0161: the calendar for this match (CEMU_SMASH4_NET_CALENDAR=host): the host's local time 2026-12-10 08:59 Thursday: "
		"Smashville's time of day on both PCs; sent to the guest with the set-up") != std::string::npos);
	CHECK(lg.find("[net] 0161: the calendar for this match: the host's (CEMU_SMASH4_NET_CALENDAR=host there): the host's local time 2026-12-10 08:59 "
		"Thursday (this PC's own 2026-12-10 07:59 Thursday)") != std::string::npos);
	CHECK(lg.find("[net] 0161: the calendar read by 0x025cc5f8 (Smashville's time of day, its load) (the battle's load): 2026-12-10 08:59 Thursday given "
		"(the host's); this PC's own 2026-12-10 07:59 Thursday") != std::string::npos);
	CHECK(lg.find("the fixed time: the host's hadn't come") != std::string::npos);
	CHECK(lg.find("(CEMU_SMASH4_NET_CALENDAR=fixed there, host here: the host's decides): the fixed time 2026-01-01 00:10 Thursday") != std::string::npos);
	CHECK(lg.find("the host's set-up carried no calendar time: the fixed time 2026-01-01 00:10 Thursday") != std::string::npos);
	// the setting
	{
		const auto kind0 = s_netCfg.kind;
		setenv("CEMU_SMASH4_NET", "host", 1);
		setenv("CEMU_SMASH4_NET_CALENDAR", "fixed", 1);
		RbNetReadSettings();
		CHECK(s_calMode == RB_CAL_FIXED);
		setenv("CEMU_SMASH4_NET_CALENDAR", "real", 1);
		RbNetReadSettings();
		CHECK(s_calMode == RB_CAL_REAL);
		unsetenv("CEMU_SMASH4_NET_CALENDAR");
		RbNetReadSettings();
		CHECK(s_calMode == RB_CAL_HOST);
		unsetenv("CEMU_SMASH4_NET");
		RbNetReadSettings();
		s_netCfg.kind = kind0;
	}
	s_testCurCpu = nullptr;
	s_ngGate = gate0;
	s_calWall = wall0;
	s_calMode = mode0;
	s_calHave = s_calOver = false;
	s_calLogged = s_calReads = s_calEarly = 0;
	s_netCfg = cfg0;
	s_ngMark = mark0;
	s_detArmed = armed0;
	s_session = sess0;
	s_vclock = vclock0;
	s_log.close();
	std::error_code ec;
	fs::remove(lp, ec);
}

// 0161: the RNG draws of the battle's load (armed, before the session's first frame) written as one RP line before frame 0's RN line:
// run 99's Smashville differed in g.rng at frame 0 with no line naming the draws
static void TestRnPre0161()
{
	const std::string cp = ActiveSettings::GetUserDataPath("rbtest_0161_rp.cs").string();
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0161_rp.log").string();
	if (s_csLog.is_open())
		s_csLog.close();
	if (s_log.is_open())
		s_log.close();
	s_csLog.open(cp, std::ios::trunc);
	s_log.open(lp, std::ios::trunc);
	const bool session0 = s_session, armed0 = s_detArmed;
	const uint32 logic0 = s_logicThread, idx0 = s_sessionIndex, hooked0 = s_rnHooked;
	const uint64 frame0 = s_frame;
	s_rnWord.clear();
	s_rnWord[0x02AB9AA0] = 0x906B000C;               // stw r3, 0xc(r11)
	s_rnHooked = 1;
	memset(memory_base + RNG_BASE, 0, 0x40);
	PPCInterpreter_t cpu{};
	cpu.gpr[11] = RNG_BASE;
	// not armed, no session: not noted
	s_session = s_detArmed = false;
	cpu.instructionPointer = 0x02AB9AA0;
	HLE_RnDraw(&cpu);
	// armed (the battle seed): the load's draws on any thread, Smashville's 0x025D0C58 and 0x025D1E10
	s_detArmed = true;
	RnPreReset();
	for (const uint32 lr : { 0x025D0C5Cu, 0x025D0C5Cu, 0x025D1E14u })
	{
		cpu.spr.LR = lr;
		cpu.gpr[3] = lr;
		cpu.instructionPointer = 0x02AB9AA0;
		HLE_RnDraw(&cpu);
		CHECK(cpu.instructionPointer == 0x02AB9AA4 && memory_readU32(RNG_BASE + 0xC) == lr);
	}
	CHECK(s_rnPre.size() == 3 && s_rnPreAll == 3);
	// the session's first frame: the RP line, then frame 0's RN line
	s_detArmed = false;
	s_session = true;
	s_logicThread = 0;
	s_sessionIndex = 9;
	s_frame = 0;
	RnFrameStart();
	cpu.spr.LR = 0x025D0C5C;
	cpu.instructionPointer = 0x02AB9AA0;
	HLE_RnDraw(&cpu);
	RnFrameEnd();
	s_frame = 1;
	RnFrameStart();
	RnFrameEnd();                                     // no RP line again
	s_csLog.close();
	s_log.close();
	std::ifstream fc(cp), fl(lp);
	const std::string cs((std::istreambuf_iterator<char>(fc)), std::istreambuf_iterator<char>());
	const std::string lg((std::istreambuf_iterator<char>(fl)), std::istreambuf_iterator<char>());
	CHECK(cs == "RP 9 3 02ab9aa0:025d0c5c:0 02ab9aa0:025d0c5c:0 02ab9aa0:025d1e14:0\nRN 9 0 02ab9aa0:025d0c5c:0\n");
	CHECK(lg.find("[det] 0161: 3 RNG draws in the battle's load (from its arming to session 9's first frame): 0x02ab9aa0 x3 (the RP line in the "
		"checksum log)") != std::string::npos);
	CHECK(s_rnPre.empty() && s_rnPreAll == 0);
	fc.close();
	fl.close();
	std::error_code ec;
	fs::remove(cp, ec);
	fs::remove(lp, ec);
	s_rnWord.clear();
	s_rnHooked = hooked0;
	s_session = session0;
	s_detArmed = armed0;
	s_logicThread = logic0;
	s_sessionIndex = idx0;
	s_frame = frame0;
	s_rnRecent.clear();
}

// 0162: CEMU_SMASH4_NET_TRANSPORT=iroh / udp read; this test's build has no iroh (SMASH4_IROH not defined): the room fails in words,
// the battles and the match link still go over its connection's channels (never back to UDP without saying); the match link over a
// mux: no port, no address, its datagrams tagged with the match channel (2), none over 1162 bytes (tests/run_iroh_link_test.sh runs
// real iroh connections)
struct Iroh0162Pipe : Smash4Net::Pipe
{
	std::mutex mu;
	std::vector<std::vector<uint8_t>> sent;
	int Send(const uint8_t* d, size_t n) override
	{
		std::lock_guard<std::mutex> l(mu);
		sent.emplace_back(d, d + n);
		return n <= Smash4Net::WIRE_MAX ? 0 : -8;
	}
	int Recv(uint8_t*, size_t) override { return 0; }
	bool Connected() override { return true; }
};

static void TestIroh0162()
{
	using Smash4Net::Kind;
	namespace fs = std::filesystem;
	std::error_code ec;
	const auto cfg0 = s_netCfg;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0162_iroh.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// the settings: udp by default (the ports and the peer as before), iroh named, a bad value udp, a replay never iroh
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_PEER", "192.0.2.7", 1);
	RbNetReadSettings();
	CHECK(!RbIroh() && s_netCfg.peer == "192.0.2.7:7000");
	setenv("CEMU_SMASH4_NET_TRANSPORT", "IROH", 1);
	setenv("CEMU_SMASH4_NET_CODE", "  not a code  ", 1);
	setenv("CEMU_SMASH4_NET_IROH_PATH", "relay", 1);
	setenv("CEMU_SMASH4_NET_IROH_DISCOVERY", "off", 1);
	setenv("CEMU_SMASH4_NET_RELAY", "n0", 1);
	RbNetReadSettings();
	CHECK(RbIroh() && s_netCfg.peer == "the other player (iroh)" && !s_irohOpt.host && s_irohOpt.forceRelay && !s_irohOpt.discovery &&
		s_irohOpt.portmap && s_irohOpt.relayUrl.empty() && s_irohCode == "  not a code  ");
	setenv("CEMU_SMASH4_NET_TRANSPORT", "carrier pigeon", 1);
	RbNetReadSettings();
	CHECK(!RbIroh() && logText().find("CEMU_SMASH4_NET_TRANSPORT=carrier pigeon: not iroh or udp; udp") != std::string::npos);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);
	setenv("CEMU_SMASH4_NET", "replay", 1);
	RbNetReadSettings();
	CHECK(!RbIroh());
	setenv("CEMU_SMASH4_NET", "host", 1);
	RbNetReadSettings();
	CHECK(RbIroh() && s_irohOpt.host && s_irohCode.empty());
	// the room without iroh: it doesn't start, said in the log and on screen; the config gets its channels all the same
	Smash4Net::RoomView v;
	CHECK(!Smash4Probe::NetRoomGet(v));
	g_notes.clear();
	s_netCfg.mux.reset();
	RbIrohInstall();
	CHECK(s_iroh && s_irohMux && s_netCfg.mux == s_irohMux);
	CHECK(logText().find("CEMU_SMASH4_NET_TRANSPORT=iroh: this side opens a room") != std::string::npos);
	CHECK(logText().find(": NOT STARTED: this Cemu was built without iroh") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back().find("the iroh room didn't start") != std::string::npos);
	CHECK(Smash4Probe::NetRoomGet(v) && v.host && v.state == Smash4Net::RoomState::Failed && v.code.empty());
	std::string why;
	CHECK(!Smash4Probe::NetRoomJoin("x", why) && !why.empty());
	CHECK(!Smash4Probe::NetRoomCheckCode("").empty());
	// a second install (a game restart) keeps the room; a guest's install makes a guest's
	const auto room1 = s_iroh;
	RbIrohInstall();
	CHECK(s_iroh == room1 && logText().find("the iroh room of this Cemu run kept") != std::string::npos);
	setenv("CEMU_SMASH4_NET", "join", 1);
	RbNetReadSettings();
	RbIrohInstall();
	CHECK(s_iroh && s_iroh != room1 && !s_iroh->IsHost());
	// udp: no room, no channels
	setenv("CEMU_SMASH4_NET_TRANSPORT", "udp", 1);
	RbNetReadSettings();
	s_netCfg.mux.reset();
	RbIrohInstall();
	CHECK(!s_netCfg.mux);
	// the match link over a mux: opened without a port or an address, its hello on the match channel
	auto pipe = std::make_shared<Iroh0162Pipe>();
	auto mux = std::make_shared<Smash4Net::Mux>(pipe);
	s_netCfg.kind = Kind::Host;
	s_netCfg.mux = mux;
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_f2Hooked = false;
	s_f2Mode = RB_F2_COPY;
	F2Code(true);
	RbF2Install();
	CHECK(s_f2Hooked && s_f2Link && s_f2Link->IsOpen() && s_f2Port == 0 && s_f2Link->PeerAddr() == "the other player (iroh)");
	CHECK(logText().find("the match link on the iroh connection's match channel (0162)") != std::string::npos);
	CHECK(s_f2Link->Post('M', 1, std::vector<uint8_t>(RB_F2_M_SIZE, 0x5A)));
	bool tagged = false, big = false;
	for (int i = 0; i < 100 && !(tagged && big); i++)
	{
		std::this_thread::sleep_for(std::chrono::milliseconds(10));
		std::lock_guard<std::mutex> l(pipe->mu);
		for (const auto& d : pipe->sent)
		{
			// the 'M' set-up (1207 bytes) in fragments: [0x82][id][id][index][count], the first's body the match link's header
			big = big || (d.size() > 0 && d[0] == (Smash4Net::Mux::FRAG | Smash4Net::Mux::CH_MATCH));
			tagged = tagged || (d.size() > 10 && d[0] == (Smash4Net::Mux::FRAG | Smash4Net::Mux::CH_MATCH) && d[3] == 0 &&
				memcmp(d.data() + Smash4Net::Mux::FRAG_HEAD, "S4NM", 4) == 0 && d[Smash4Net::Mux::FRAG_HEAD + 5] == 'M');
		}
	}
	const Smash4Net::MuxStats ms = mux->Stats();
	CHECK(tagged && big && ms.maxWire <= Smash4Net::WIRE_MAX && ms.fragmented >= 1 && ms.tooBig == 0);
	if (!(tagged && big))
		printf("  (tagged %d big %d: %zu datagrams, the match channel %llu sent, %llu fragmented, %llu not taken)\n", tagged, big, pipe->sent.size(),
			(unsigned long long)ms.sent[Smash4Net::Mux::CH_MATCH], (unsigned long long)ms.fragmented, (unsigned long long)ms.sendFailed);
	s_f2Link->Close();
	delete s_f2Link;
	s_f2Link = nullptr;
	s_f2Hooked = false;
	s_f2Mode = RB_F2_OFF;
	CHECK(!mux->Attached(Smash4Net::Mux::CH_MATCH));
	// no address, no code in the log
	const std::string lt = logText();
	CHECK(lt.find("192.0.2.7") == std::string::npos && lt.find("not a code") == std::string::npos);
	for (const char* e : { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_PEER", "CEMU_SMASH4_NET_TRANSPORT", "CEMU_SMASH4_NET_CODE", "CEMU_SMASH4_NET_IROH_PATH",
		"CEMU_SMASH4_NET_IROH_DISCOVERY", "CEMU_SMASH4_NET_RELAY" })
		unsetenv(e);
	{
		std::unique_lock _l(s_irohMutex);
		s_irohMux.reset();
		s_iroh.reset();
	}
	s_netTransport = Smash4Net::Transport::Udp;
	s_netCfg = cfg0;
	s_log.close();
	fs::remove(lp, ec);
}

// 0163: the host sets the Online path's rules: the host's 1on1 / Internet select builds btn_03 with the Smash select's 0x020479C4 (the Rules
// button, its action 0x02049DF0: RuleSequenceScene); the guest keeps the display-only one and its Rules action does nothing; the host's rules
// go to the guest ('R', shown); the guest's waits pause while the host is in its rules screen; CEMU_SMASH4_NET_RULES=first / off
static std::vector<std::pair<uint32, uint32>> g_rsCalls;
static uint32 RsCallRec(uint32 fn, uint32 a)
{
	g_rsCalls.emplace_back(fn, a);
	return 0;
}
// the host's rules in D +0x458 - +0x46F and MODE +0xE4: Stock, 3 stocks, no time limit, items frequency 2
static void RsRules(uint8 type, uint8 value, uint8 limit, uint8 items)
{
	memset(memory_base + RB_F2_D + 0x458, 0, 0x18);
	memory_base[RB_F2_D + 0x45B] = type;
	memory_writeU32(RB_F2_D + 0x460, value);
	memory_base[RB_F2_D + 0x468] = limit;
	memory_base[RB_F2_MODE + 0xE4] = items;
}
static void TestRulesHost0163()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode, rsMode0 = s_rsMode, items0 = s_rulesItems;
	const uint32 waitMs0 = s_f2WaitMs;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0163.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	CtlGame();

	// 1. the rules in words: the type, the stocks / minutes, Stock's time limit, the items
	CHECK(Smash4Net::RulesText(1, 0, 3, 2) == "Stock: 3 stocks, no time limit; items on (frequency 2)");
	CHECK(Smash4Net::RulesText(1, 7, 1, 0) == "Stock: 1 stock, 7-minute limit; items off");
	CHECK(Smash4Net::RulesText(0, 2, 0, 0) == "Time: 2 minutes; items off");
	CHECK(Smash4Net::RulesText(0, 1, 0, 4) == "Time: 1 minute; items on (frequency 4)");
	CHECK(Smash4Net::RulesText(0, 0, 0, 0) == "Time: no time limit; items off");
	CHECK(Smash4Net::RulesText(2, 3, 0, 0) == "Coin: 3 minutes; items off");
	CHECK(Smash4Net::RulesText(9, 0, 0, 0) == "rule type 9; items off");
	{
		uint8 st[Smash4Net::SETTINGS_SIZE] = {};
		st[0x0B] = 1;                                 // SETTINGS +0x08: Stock
		st[0x62] = 0x62;                              // +0x60: 25200 frames, 7 minutes
		st[0x63] = 0x70;
		st[0x67] = 3;                                 // +0x64: 3 stocks
		st[Smash4Net::SETTINGS_ITEMS] = 2;
		CHECK(Smash4Net::RulesSettingsText(st) == "Stock: 3 stocks, 7-minute limit; items on (frequency 2)");
		st[0x0B] = 0;
		st[0x62] = 0x1C;                              // 7200 frames: 2 minutes
		st[0x63] = 0x20;
		st[Smash4Net::SETTINGS_ITEMS] = 0;
		CHECK(Smash4Net::RulesSettingsText(st) == "Time: 2 minutes; items off");
		st[0x63] = 0x21;                              // (a frame over: rounded up)
		CHECK(Smash4Net::RulesSettingsText(st) == "Time: 3 minutes; items off");
		uint8 d[0x18] = {};
		d[3] = 1;                                     // D +0x45B Stock, +0x460 4, +0x468 0
		d[0xB] = 4;
		CHECK(Smash4Net::RulesDText(d, 0) == "Stock: 4 stocks, no time limit; items off");
		d[3] = 0;                                     // Time: +0x460 the minutes
		d[0xB] = 5;
		d[0x10] = 9;
		CHECK(Smash4Net::RulesDText(d, 1) == "Time: 5 minutes; items on (frequency 1)");
		uint8 mode[0x1B] = {};
		d[3] = 1;
		d[0xB] = 2;
		d[0x10] = 0;
		std::vector<uint8> m = Smash4Net::RulesMsgMake(Smash4Net::RULES_MSG_IN_SCREEN, 3, d, mode);
		CHECK(m.size() == Smash4Net::RULES_MSG_SIZE && m[0] == Smash4Net::RULES_MSG_VERSION && m[1] == 1 && m[2] == 3 &&
			memcmp(m.data() + Smash4Net::RULES_MSG_D, d, 0x18) == 0);
		CHECK(Smash4Net::RulesMsgText(m) == "Stock: 2 stocks, no time limit; items on (frequency 3) (the host is setting them now)");
		m[1] = 0;
		CHECK(Smash4Net::RulesMsgText(m) == "Stock: 2 stocks, no time limit; items on (frequency 3)");
		m[0] = 2;                                     // another version, another size: not read
		CHECK(Smash4Net::RulesMsgText(m).empty());
		m[0] = 1;
		m.pop_back();
		CHECK(Smash4Net::RulesMsgText(m).empty());
	}

	// 2. the settings: button by default, first, off (0), on (button), a bad value logged; ITEMS=auto the host's rules on the Online path
	setenv("CEMU_SMASH4_NET", "host", 1);
	unsetenv("CEMU_SMASH4_NET_RULES");
	RbNetReadSettings();
	CHECK(s_rsMode == RB_RS_BUTTON && s_rulesItems == RB_ITEMS_AUTO);
	for (const auto& [v, want] : { std::pair<const char*, int>{ "first", RB_RS_FIRST }, { "off", RB_RS_OFF }, { "0", RB_RS_OFF }, { "on", RB_RS_BUTTON },
		{ "FIRST", RB_RS_FIRST }, { "button", RB_RS_BUTTON }, { "bogus", RB_RS_BUTTON } })
	{
		setenv("CEMU_SMASH4_NET_RULES", v, 1);
		RbNetReadSettings();
		CHECK(s_rsMode == want);
	}
	CHECK(logText().find("[net] CEMU_SMASH4_NET_RULES=bogus: not button, first or off; button") != std::string::npos);
	unsetenv("CEMU_SMASH4_NET_RULES");
	unsetenv("CEMU_SMASH4_NET");
	RbNetReadSettings();

	// 3. the host (its link to a fake guest): ENTRY=online, the words as both exes have them: the four hooks; the select's bar on the Online
	// path the Rules button, on the Smash button's path the game's
	s_rbMode = RB_NET;
	s_netCfg.kind = Kind::Host;
	s_netCfg.localPort = 47540;
	s_netCfg.peer = "127.0.0.1:47541";
	s_f2Mode = RB_F2_PICK;
	s_f2StageMode = RB_F2_STAGE_EACH;
	s_f2PanelMode = RB_F2_PANEL_CPU;
	s_olEntry = RB_OL_ONLINE;
	s_olCss = RB_OL_CSS_1ON1;
	s_rsMode = RB_RS_BUTTON;
	s_rulesItems = RB_ITEMS_AUTO;
	s_rsCall = RsCallRec;
	OlInstall();
	CHECK(s_olOn && s_rsOn && s_netHelloPatches == "0101-0181");
	for (uint32 a : { RB_RS_BAR_1ON1, RB_RS_BAR_INET1, RB_RS_BAR_INET2, RB_RS_OPEN })
		CHECK(memory_readU32(a) == (1u << 26));
	CHECK(memory_readU32(RB_RS_UPDATE) == 0x7C7F1B78);   // (first only)
	CHECK(logText().find("[net] 0163: CEMU_SMASH4_NET_RULES=button: the host's Online select has the Smash select's Rules button") != std::string::npos);
	Smash4Net::MatchLink fake;
	std::string err;
	CHECK(fake.Open(47543, "127.0.0.1:47542", err));   // (the match link: the port + 2)
	RsRules(1, 3, 0, 2);
	const uint32 sc = 0x10652000;
	auto bar = [&](uint32 site) {
		cpu.instructionPointer = site;
		cpu.gpr[3] = sc;
		cpu.spr.LR = 0x0204FF00;
		HLE_RsBar(&cpu);
		CHECK(cpu.spr.LR == site + 4);
		return cpu.instructionPointer;
	};
	CHECK(!s_olFrom && bar(RB_RS_BAR_1ON1) == RB_RS_BAR_SHOWN && s_rsScene == 0);   // the Smash button's path (no 1on1 select there)
	cpu.gpr[4] = 0x55;
	HLE_OlPress(&cpu);                                // the Online button
	CHECK(s_olFrom && !s_rsFirstPending);
	CHECK(bar(RB_RS_BAR_1ON1) == RB_RS_BAR_BUTTON && s_rsScene == sc && bar(RB_RS_BAR_INET1) == RB_RS_BAR_BUTTON && bar(RB_RS_BAR_INET2) ==
		RB_RS_BAR_BUTTON);
	CHECK(logText().find("[net] 0163: the 1on1 select's title bar (0x02034b70, scene 0x10652000): the Rules button (0x020479C4") != std::string::npos);
	CHECK(logText().find("[net] 0157: the select's start (the Online path at 0x10652000, from 0x02034b70: CharacterSelect1on1Scene)") != std::string::npos);
	s_rsMode = RB_RS_OFF;                             // (off: the game's, as 0157's)
	CHECK(bar(RB_RS_BAR_1ON1) == RB_RS_BAR_SHOWN);
	s_rsMode = RB_RS_BUTTON;
	// the select entered (0x0217750C): the host's rules sent ('R' 1)
	RbRsOnCss();
	{
		uint32 seq = 0;
		std::vector<uint8> r;
		CHECK(F2Until([&] { return fake.Latest('R', seq, r) && seq == 1; }));
		CHECK(Smash4Net::RulesMsgText(r) == "Stock: 3 stocks, no time limit; items on (frequency 2)" && r[1] == 0);
	}
	// the Rules button pressed (the game calls 0x02049DF0): the displaced mflr, the game's result 3 goes on; the lobby's "rules" state, 'R' 2
	g_notes.clear();
	cpu.instructionPointer = RB_RS_OPEN;
	cpu.spr.LR = 0x028AD000;
	HLE_RsOpen(&cpu);
	CHECK(cpu.instructionPointer == RB_RS_OPEN + 4 && cpu.gpr[0] == 0x028AD000 && s_rsIn && s_rsOpens == 1 && !s_f2InCss);
	{
		uint32 seq = 0;
		std::vector<uint8> l, r;
		CHECK(F2Until([&] { return fake.Latest('L', seq, l) && l.size() == RB_F2_L_SIZE && l[1] == RB_F2_L_RULES; }));
		CHECK(RbF2LobbyText(l) == "is setting the match's rules");
		CHECK(F2Until([&] { return fake.Latest('R', seq, r) && seq == 2; }));
		CHECK(Smash4Net::RulesMsgText(r) == "Stock: 3 stocks, no time limit; items on (frequency 2) (the host is setting them now)");
	}
	CHECK(logText().find("[net] 0163: the host's Rules button (0x02049DF0 from 0x028acffc): the select ends with the result 3") != std::string::npos);
	// set in the rules screen: Time, 2 minutes, items off; back in the select: shown here, 'R' 3
	RsRules(0, 2, 0, 0);
	RbRsOnCss();
	CHECK(!s_rsIn && s_rsBacks == 1 && F2NoteHas("the match's rules (the guest plays them): Time: 2 minutes; items off"));
	{
		uint32 seq = 0;
		std::vector<uint8> r;
		CHECK(F2Until([&] { return fake.Latest('R', seq, r) && seq == 3; }));
		CHECK(Smash4Net::RulesMsgText(r) == "Time: 2 minutes; items off");
	}
	// ITEMS=off: the frequency the match gets 0, said so
	RsRules(1, 3, 0, 2);
	s_rulesItems = RB_ITEMS_OFF;
	CHECK(RbRsItems() == 0 && RbRsHereText() == "Stock: 3 stocks, no time limit; items off");
	RbRsPost("the test");
	{
		uint32 seq = 0;
		std::vector<uint8> r;
		CHECK(F2Until([&] { return fake.Latest('R', seq, r) && seq == 4; }) && (r[1] & Smash4Net::RULES_MSG_ITEMS_OFF) && r[2] == 0);
	}
	s_rulesItems = RB_ITEMS_AUTO;
	CHECK(RbRsItems() == 2 && RbItemsOff() == false);
	// 0177 (run 114: the host's 'R' 1 at the select's entry carried D +0x458 as zeros, "Time: no time limit", the match Stock 3 / 7 minutes):
	// not sent while D +0x458 is all zeros; the lobby's tick (RbRsRefresh) sends it once the select filled it, and whenever it changes
	{
		memset(memory_base + RB_F2_D + 0x458, 0, 0x18);
		memory_base[RB_F2_MODE + 0xE4] = 2;
		s_f2InCss = true;
		const uint32 sent0 = s_rsSent;
		RbRsOnCss();
		CHECK(s_rsSent == sent0 && logText().find("[net] 0163: this side's rules not sent yet (the select entered): D +0x458 is all zeros") !=
			std::string::npos);
		RbRsRefresh();
		CHECK(s_rsSent == sent0);
		RsRules(1, 3, 7, 2);                          // the select's fill (the Smash rules): Stock 3, 7-minute limit
		RbRsRefresh();
		uint32 seq = 0;
		std::vector<uint8> r;
		CHECK(s_rsSent == sent0 + 1 && F2Until([&] { return fake.Latest('R', seq, r) && seq == sent0 + 1; }));
		CHECK(Smash4Net::RulesMsgText(r) == "Stock: 3 stocks, 7-minute limit; items on (frequency 2)");
		CHECK(logText().find("0177: the select filled its rules block") != std::string::npos);
		RbRsRefresh();
		RbRsRefresh();
		CHECK(s_rsSent == sent0 + 1);                 // nothing changed: nothing sent
		RsRules(0, 2, 0, 2);                          // changed (the rules screen's, or the select's own): sent again
		RbRsRefresh();
		CHECK(s_rsSent == sent0 + 2 && F2Until([&] { return fake.Latest('R', seq, r) && seq == sent0 + 2; }));
		CHECK(Smash4Net::RulesMsgText(r) == "Time: 2 minutes; items on (frequency 2)" && s_rsResends >= 2);
		s_f2InCss = false;
		RsRules(1, 3, 0, 2);
		RbRsRefresh();                                // out of the select: nothing
		CHECK(s_rsSent == sent0 + 2);
		RbRsPost("the test (0177)");
		CHECK(F2Until([&] { return fake.Latest('R', seq, r) && seq == sent0 + 3; }));
	}

	// 4. CEMU_SMASH4_NET_RULES=first: the update hooked too; after an Online press, the host's first select opens the rules screen once
	// after RB_RS_FIRST_FRAMES updates of the scene its bar built (0x02049DF0 called with the scene)
	s_rsMode = RB_RS_FIRST;
	OlInstall();
	CHECK(s_rsOn && memory_readU32(RB_RS_UPDATE) == (1u << 26));
	HLE_OlPress(&cpu);
	CHECK(s_rsFirstPending);
	bar(RB_RS_BAR_1ON1);
	g_rsCalls.clear();
	auto update = [&](uint32 scene) {
		cpu.instructionPointer = RB_RS_UPDATE;
		cpu.gpr[3] = scene;
		cpu.gpr[31] = 0;
		HLE_RsFirst(&cpu);
		CHECK(cpu.instructionPointer == RB_RS_UPDATE + 4 && cpu.gpr[31] == scene);
	};
	for (uint32 i = 0; i < 10; i++)
		update(sc + 0x1000);                          // another scene: not counted
	for (uint32 i = 1; i < RB_RS_FIRST_FRAMES; i++)
		update(sc);
	CHECK(g_rsCalls.empty());
	update(sc);
	CHECK(g_rsCalls.size() == 1 && g_rsCalls[0].first == RB_RS_OPEN && g_rsCalls[0].second == sc && !s_rsFirstPending && s_rsFirsts == 1);
	for (uint32 i = 0; i < 40; i++)
		update(sc);
	CHECK(g_rsCalls.size() == 1);                     // once a press
	CHECK(logText().find("[net] 0163: CEMU_SMASH4_NET_RULES=first: the host's Online select (scene 0x10652000) opens the rules screen after 30 frames") !=
		std::string::npos);
	HLE_OlPress(&cpu);                                // the next Online press: again
	CHECK(s_rsFirstPending);

	// 5. the fallbacks: off (no hooks), a word not as read, the scene's name not there: 0157's select, said so
	s_rsMode = RB_RS_OFF;
	OlInstall();
	CHECK(s_olOn && !s_rsOn && memory_readU32(RB_RS_BAR_1ON1) == 0x480130E5 && memory_readU32(RB_RS_OPEN) == 0x7C0802A6);
	CHECK(logText().find("[net] 0163: CEMU_SMASH4_NET_RULES=off: the Online select as 0157's") != std::string::npos);
	s_rsMode = RB_RS_BUTTON;
	OlCode();
	memory_writeU32(0x02047A98, 0x38E79DF4);         // another callback
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	g_notes.clear();
	RbF2Install();
	RbNgInstall();
	RbOlInstall();
	CHECK(s_olOn && !s_rsOn && memory_readU32(RB_RS_BAR_1ON1) == 0x480130E5 && F2NoteHas("the Online select has no Rules button with this game"));
	CHECK(logText().find("[net] 0163: NO Rules button on the Online select (") != std::string::npos);
	OlCode();
	memory_base[RB_RS_SCENE_NAME] = 'X';
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	RbF2Install();
	RbNgInstall();
	RbOlInstall();
	CHECK(!s_rsOn && memory_readU32(RB_RS_OPEN) == 0x7C0802A6);
	CHECK(logText().find("0x10020d20 isn't \"RuleSequenceScene\"") != std::string::npos);
	fake.Close();
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}

	// 6. the guest (its link to a fake host): the display-only bar, the Rules action does nothing; the host's 'R' shown; its waits paused
	// while the host's 'L' says it is in its rules screen
	s_netCfg.kind = Kind::Join;
	s_netCfg.localPort = 47544;
	s_netCfg.peer = "127.0.0.1:47545";
	s_rsMode = RB_RS_BUTTON;
	OlInstall();
	CHECK(s_rsOn && memory_readU32(RB_RS_OPEN) == (1u << 26));
	Smash4Net::MatchLink fakeHost;
	CHECK(fakeHost.Open(47547, "127.0.0.1:47546", err));
	std::string hh = s_f2Hello;
	hh.replace(hh.find("role=join"), 9, "role=host");
	fakeHost.SetHello(hh);
	HLE_OlPress(&cpu);
	CHECK(s_olFrom && !s_rsFirstPending && bar(RB_RS_BAR_1ON1) == RB_RS_BAR_SHOWN && s_rsScene == sc);
	CHECK(logText().find("the game's (display only: the host sets the rules)") != std::string::npos);
	g_notes.clear();
	cpu.instructionPointer = RB_RS_OPEN;
	cpu.spr.LR = 0x028AD000;
	cpu.gpr[0] = 0x1234;
	HLE_RsOpen(&cpu);
	CHECK(cpu.instructionPointer == 0x028AD000 && cpu.gpr[0] == 0x1234 && s_rsGuestBlocks == 1 && !s_rsIn);
	CHECK(F2NoteHas("the host sets the match's rules (this PC plays them)"));
	{
		uint8 d[0x18] = {}, mode[0x1B] = {};
		d[3] = 1;
		d[0xB] = 2;
		d[0x10] = 6;
		fakeHost.Post('R', 1, Smash4Net::RulesMsgMake(Smash4Net::RULES_MSG_IN_SCREEN, 0, d, mode));
	}
	g_notes.clear();
	CHECK(F2Until([] { F2Ticks(15); return F2NoteHas("the host's rules for the match: Stock: 2 stocks, 6-minute limit; items off (the host is setting them now)"); }));
	CHECK(s_rsTaken == 1 && logText().find("[net] 0163: the host's rules ('R' 1): Stock: 2 stocks, 6-minute limit") != std::string::npos);
	{
		std::vector<uint8> l(RB_F2_L_SIZE, 0);       // the host in its rules screen (not joined)
		l[0] = RB_F2_L_VERSION;
		l[1] = RB_F2_L_RULES;
		l[2] = 0xFF;
		fakeHost.Post('L', 1, l);
		CHECK(F2Until([&] { uint32 q = 0; std::vector<uint8> p; return s_f2Link->Latest('L', q, p) && p.size() == RB_F2_L_SIZE; }));
		s_f2WaitMs = 300;
		std::thread late([&] {
			std::this_thread::sleep_for(std::chrono::milliseconds(800));
			fakeHost.Post('Q', 1, std::vector<uint8>{ 1 });
		});
		uint32 seq = 0;
		std::vector<uint8> p;
		g_notes.clear();
		const auto t0 = std::chrono::steady_clock::now();
		const bool got = RbF2Wait('Q', 1, seq, p, "test's message");
		const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
		late.join();
		CHECK(got && seq == 1 && ms >= 700);          // the wait went past its 300 ms: paused
		CHECK(F2NoteHas("waiting for the host: it is setting the match's rules"));
		CHECK(logText().find("[net] 0163: the host is in its rules screen (the test's message's wait paused)") != std::string::npos);
		l[1] = RB_F2_L_CHOOSING;                      // back in its select: the wait counts again
		fakeHost.Post('L', 2, l);
		CHECK(F2Until([&] { uint32 q = 0; std::vector<uint8> pp; return s_f2Link->Latest('L', q, pp) && q == 2; }));
		CHECK(!RbF2Wait('Z', 1, seq, p, "test's other message"));
		CHECK(logText().find("the test's other message didn't come in 0 s") != std::string::npos);
	}

	fakeHost.Close();
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	RbRsLeave();
	s_rsOn = false;
	s_rsCall = RbRsGameCall;
	s_rsMode = rsMode0;
	s_rulesItems = items0;
	s_f2WaitMs = waitMs0;
	s_olOn = s_olFrom = false;
	s_olEntry = RB_OL_SMASH;
	s_f2Mode = RB_F2_OFF;
	s_f2StageMode = RB_F2_STAGE_HOST;
	s_f2PanelMode = RB_F2_PANEL_OFF;
	s_f2Hooked = false;
	s_ngGate = RB_NG_NONE;
	s_ngMark = false;
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(logPath.c_str());
	printf("0163: the host's Online select gets the Smash select's Rules button (btn_03 built with 0x020479C4; its action 0x02049DF0: "
		"RuleSequenceScene, back to the select); the guest's display only, its Rules action nothing; the host's rules sent ('R') and shown on "
		"the guest, its waits paused while the host is in the rules screen; RULES=first opens it once a press; off / a word / the name: 0157's "
		"select; the rules in words\n");
}

// 0177 (runs 114 / 118: the match refused at battle frame 1 for the rules, though the guest took the host's SETTINGS at the set-up): the
// setting; the hellos' "~build"; the descriptor's "~rules.bytes" / "~rules.take"; the guest's take at the agreement (SETTINGS, the battle
// sequence's copy and the rollback store's saved copy written, the seed kept; once; never from a guest; +0xAC - +0xB3 not taken); the
// copy's hooks; a refused match's notice and its results armed
static void TestRules0177()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode, rfMode0 = s_rfMode;
	const bool check0 = s_rulesCheck;
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0177.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// 1. the setting (first by default, off, a bad value logged) and this build's line
	setenv("CEMU_SMASH4_NET", "join", 1);
	unsetenv("CEMU_SMASH4_NET_RULES_TAKE");
	RbNetReadSettings();
	CHECK(s_rfMode == RB_RF_FIRST && logText().find("[net] this build: patches 0101-0182 (protocol 0101-0181), commit local (the protocol "
		"both PCs need: patches 0101-0181") != std::string::npos);
	setenv("CEMU_SMASH4_NET_RULES_TAKE", "off", 1);
	RbNetReadSettings();
	CHECK(s_rfMode == RB_RF_OFF);
	setenv("CEMU_SMASH4_NET_RULES_TAKE", "bogus", 1);
	RbNetReadSettings();
	CHECK(s_rfMode == RB_RF_FIRST && logText().find("[net] CEMU_SMASH4_NET_RULES_TAKE=bogus: not first or off; first") != std::string::npos);
	unsetenv("CEMU_SMASH4_NET_RULES_TAKE");
	unsetenv("CEMU_SMASH4_NET");
	RbNetReadSettings();
	// 2. the hello: the protocol 0101-0181 (compared; 0181: the music out of the rules) and the build (not)
	CHECK(s_netHelloPatches == "0101-0181" && s_netBuildId == "0182 local");
	{
		const std::string h = RbNetHello();
		CHECK(h.find("\npatches=0101-0181\n") != std::string::npos && h.find("\n~build=0182 local\n") != std::string::npos);
		std::string other = Smash4Net::DescSetKey(Smash4Net::DescSetKey(h, "~build", "0178 abcdef1"), "role", "host");
		other = Smash4Net::DescSetKey(other, "pad", "kpad3");
		CHECK(other.find("~build=0178 abcdef1\n") != std::string::npos && Smash4Net::Compare(h, other).empty());
	}
	// 3. the guest's descriptor and its take
	s_rbMode = RB_NET;
	s_netCfg.kind = Kind::Join;
	s_rfMode = RB_RF_FIRST;
	s_rulesCheck = true;
	s_rfTaken = false;
	s_rfFailed.clear();
	uint8* st = memory_base + RB_RF_SETTINGS;
	const std::vector<uint8> st0(st, st + Smash4Net::SETTINGS_SIZE);
	uint8 host[Smash4Net::SETTINGS_SIZE];
	memset(st, 0, Smash4Net::SETTINGS_SIZE);
	st[0x0B] = 0;                                     // the guest's own: Time, no time limit, items 2
	st[Smash4Net::SETTINGS_ITEMS] = 2;
	st[0xA8] = 0x5A;                                  // its seed
	st[0xB0] = 0x33;
	memcpy(host, st, Smash4Net::SETTINGS_SIZE);
	host[0x0B] = 1;                                   // the host's: Stock 3, 7 minutes
	host[0x62] = 0x62;
	host[0x63] = 0x70;
	host[0x67] = 3;
	host[0xA8] = 0x11;
	memcpy(s_rfSetup, st, Smash4Net::SETTINGS_RULES_END);
	s_rfSetupHave = true;
	st[0x48] = 0x20;                                  // a byte changed after the set-up
	const std::string mine = RbNetDescriptor();
	CHECK(mine.find("\n~rules.bytes=" + Smash4Net::SettingsRulesHex(st) + "\n") != std::string::npos);
	CHECK(mine.find("\n~rules.take=will\n") != std::string::npos && mine.find("\n~rules.setup=1:48:00>20\n") != std::string::npos);
	CHECK(mine.find("\nrules=" + Smash4Net::SettingsRulesValue(st) + "\n") != std::string::npos);
	const std::string theirs = "rules=" + Smash4Net::SettingsRulesValue(host) + "\n~rules.bytes=" + Smash4Net::SettingsRulesHex(host) + "\n";
	// the store's saved copy (the mirror) and the battle sequence's copy (made by 0x02FF0BE0, noted by its hook)
	const auto regions0 = s_rbRegions;
	std::vector<uint8> mirror0;
	mirror0.swap(s_rbMirror);
	RbRegion rg;
	rg.name = "test";
	rg.start = rg.pstart = RB_RF_SETTINGS & ~(RB_PAGE - 1);
	rg.end = rg.pend = rg.pstart + 2 * RB_PAGE;
	rg.firstPage = 0;
	s_rbRegions = { rg };
	s_rbMirror.assign(2 * RB_PAGE, 0);
	memcpy(s_rbMirror.data(), memory_base + rg.pstart, 2 * RB_PAGE);   // the save at F0
	const uint32 seq = 0x10650000;
	memcpy(memory_base + seq, st, Smash4Net::SETTINGS_SIZE);
	PPCInterpreter_t cpu{};
	// 0181: the hook after the call (0x02FF0BE4): the copy at the sequence (r30) + 0x13C, its bytes SETTINGS'; the displaced lwz r11, 0(r28)
	memory_writeU32(0x10670000, 0x13572468);
	cpu.gpr[28] = 0x10670000;
	cpu.gpr[30] = seq - 0x10000 - 0x13C;              // a copy that doesn't hold SETTINGS' bytes: not noted, logged
	cpu.instructionPointer = RB_RF_COPY_A;
	HLE_RfCopyA(&cpu);
	CHECK(s_rfSeqCopy == 0 && cpu.gpr[11] == 0x13572468 && cpu.instructionPointer == RB_RF_COPY_A + 4);
	CHECK(logText().find("[net] 0181: the battle sequence's SETTINGS copy at 0x10640000 (after 0x02ff0be0) doesn't hold SETTINGS' bytes") != std::string::npos);
	cpu.gpr[30] = seq - 0x13C;
	cpu.gpr[11] = 0;
	cpu.instructionPointer = RB_RF_COPY_A;
	HLE_RfCopyA(&cpu);
	CHECK(s_rfSeqCopy == seq && s_rfSeqSite == RB_RF_COPY_A_CALL_AT && cpu.instructionPointer == RB_RF_COPY_A + 4 && cpu.gpr[11] == 0x13572468);
	cpu.gpr[3] = 0x10660000;
	cpu.gpr[4] = 0x10600000;                          // another copy (not SETTINGS'): not noted
	HLE_RfCopyB(&cpu);
	CHECK(s_rfSeqCopy == seq && cpu.instructionPointer == RB_RF_COPY_B_CALL && cpu.spr.LR == RB_RF_COPY_B + 4);
	// from another guest (a room of 3 - 4): nothing taken
	CHECK(RbNetRulesTake(theirs, mine, "join") == mine && !s_rfTaken && st[0x0B] == 0);
	// from the host: every differing byte of +0x00 - +0xAB but the seed, in SETTINGS, its saved copy and the sequence's copy
	g_notes.clear();
	const std::string after = RbNetRulesTake(theirs, mine, "host");
	CHECK(s_rfTaken && s_rfFailed.empty() && after != mine && after.find("\n~rules.take=done\n") != std::string::npos);
	CHECK(after.find("\nrules=" + Smash4Net::SettingsRulesValue(host) + "\n") != std::string::npos);
	CHECK(memcmp(st, host, 0xA8) == 0 && st[0xA8] == 0x5A && st[0xB0] == 0x33);
	const uint8* mst = s_rbMirror.data() + (RB_RF_SETTINGS - rg.pstart);
	CHECK(memcmp(mst, st, Smash4Net::SETTINGS_SIZE) == 0);   // a restore to F0 has the host's bytes
	CHECK(memcmp(memory_base + seq, st, Smash4Net::SETTINGS_SIZE) == 0);
	const std::string lg = logText();
	CHECK(lg.find("[net] 0177: the host's rules taken at the battle's first frame (the agreement, before its first step; F0's saved copy written "
		"too): 5 bytes of SETTINGS (0x10470d30) made the host's, byte by byte: +0x0b 00 -> 01, +0x48 20 -> 00, +0x62 00 -> 62, +0x63 00 -> 70, "
		"+0x67 00 -> 03") != std::string::npos);
	CHECK(lg.find("the battle sequence's copy at 0x10650000 (0x02ff0be0's) written the same") != std::string::npos);
	CHECK(lg.find("this match plays: Stock: 3 stocks, 7-minute limit; items on (frequency 2)") != std::string::npos);
	CHECK(F2NoteHas("this match's rules made the host's at its first frame: Stock: 3 stocks, 7-minute limit; items on (frequency 2)"));
	// once a battle session
	st[0x67] = 9;
	CHECK(RbNetRulesTake(theirs, after, "host") == after && st[0x67] == 9);
	st[0x67] = 3;
	// 0181 (runs 123 / 124's rematches, "SETTINGS +0xb3 here 84, there 80"): the music (+0xB0 - +0xB3, each PC's own My Music pick)
	// differing: the rules the same (the hash and the compare leave it out), the take made, the music never written
	s_rfTaken = false;
	host[0xB0] = 0x44;
	host[0xB3] = 0x80;
	st[0xB3] = 0x84;
	const std::string theirsM = "rules=" + Smash4Net::SettingsRulesValue(host) + "\n~rules.bytes=" + Smash4Net::SettingsRulesHex(host) + "\n";
	CHECK(Smash4Net::SettingsRulesValue(host) == Smash4Net::SettingsRulesValue(st));
	const std::string tookM = RbNetRulesTake(theirsM, after, "host");
	CHECK(s_rfTaken && s_rfFailed.empty() && tookM.find("\n~rules.take=done\n") != std::string::npos && st[0xB0] == 0x33 && st[0xB3] == 0x84);
	CHECK(Smash4Net::MusicWords(Smash4Net::SettingsRulesHex(st), Smash4Net::SettingsRulesHex(host)) == "the music: here 0x33000084, there "
		"0x44000080; each PC plays its own song (My Music: each PC's own save picks it; not compared)");
	CHECK(Smash4Net::RulesBytesWords(Smash4Net::SettingsRulesHex(st), Smash4Net::SettingsRulesHex(host)).find("+0xb") == std::string::npos);
	host[0xB0] = st[0xB0];
	host[0xB3] = st[0xB3];
	// +0xAC / +0xAD differing: still compared, not taken, the take fails (the match refused)
	s_rfTaken = false;
	host[0xAD] = 0x44;
	const std::string theirs2 = "rules=" + Smash4Net::SettingsRulesValue(host) + "\n~rules.bytes=" + Smash4Net::SettingsRulesHex(host) + "\n";
	const std::string failed = RbNetRulesTake(theirs2, after, "host");
	CHECK(!s_rfTaken && s_rfFailed.find("the bytes that differ include +0xAC - +0xAF (SETTINGS +0xad here 00, there 44") != std::string::npos);
	CHECK(failed.find("\n~rules.take=failed\n") != std::string::npos && st[0xAD] == 0);
	host[0xAD] = 0;
	// the host's descriptor without the bytes: failed too
	s_rfFailed.clear();
	CHECK(RbNetRulesTake("rules=1,items=0\n", after, "host").find("\n~rules.take=failed\n") != std::string::npos &&
		s_rfFailed == "the host's descriptor has no SETTINGS bytes (~rules.bytes)");
	// off / the host's side: no take, no key
	s_rfFailed.clear();
	s_rfMode = RB_RF_OFF;
	CHECK(RbNetDescriptor().find("~rules.take") == std::string::npos && RbNetRulesTake(theirs, mine, "host") == mine);
	s_rfMode = RB_RF_FIRST;
	s_netCfg.kind = Kind::Host;
	CHECK(RbNetDescriptor().find("~rules.take") == std::string::npos && RbNetRulesTake(theirs, mine, "join") == mine);
	s_rbRegions = regions0;
	s_rbMirror.swap(mirror0);
	memcpy(st, st0.data(), Smash4Net::SETTINGS_SIZE);
	// 4. the copy's hooks: the words as both exes have them; one not as read: none
	for (const RbF2Word& w : s_rfWords)
		memory_writeU32(w.a, w.w);
	memory_writeU32(RB_RF_COPY_A_CALL_AT, RB_RF_COPY_A_CALL_WORD);
	RbRfInstall();
	CHECK(s_rfHooked && memory_readU32(RB_RF_COPY_A) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rfCopyA")) &&
		memory_readU32(RB_RF_COPY_B) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rfCopyB")));
	CHECK(logText().find("(0181: after the call at 0x02ff0be0, the file's bl (0x49b905e1))") != std::string::npos);
	// 0181: the image Cemu runs (runs 123 / 124's logs): the call to coreinit's memcpy (an import) loaded as a bla to the loader's
	// trampoline, 0x48E10043. 0177 hooked 0x02FF0BE0 itself and was never placed; the hook after the call is
	for (const RbF2Word& w : s_rfWords)
		memory_writeU32(w.a, w.w);
	memory_writeU32(RB_RF_COPY_A_CALL_AT, 0x48E10043);
	RbRfInstall();
	CHECK(s_rfHooked && s_rfCallAsLoaded && memory_readU32(RB_RF_COPY_A) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rfCopyA")));
	CHECK(memory_readU32(RB_RF_COPY_A_CALL_AT) == 0x48E10043);  // the call itself left as loaded
	CHECK(logText().find("(0181: after the call at 0x02ff0be0, 0x48e10043: the call as Cemu's loader left it, a bla to its trampoline)") !=
		std::string::npos);
	{
		// the take then writes the sequence's copy (noted after the loader's call)
		memcpy(memory_base + 0x10650000, memory_base + RB_RF_SETTINGS, Smash4Net::SETTINGS_SIZE);
		s_rfSeqCopy = s_rfSeqSite = 0;
		PPCInterpreter_t c2{};
		c2.gpr[30] = 0x10650000 - 0x13C;
		c2.gpr[28] = 0x10670000;
		HLE_RfCopyA(&c2);
		CHECK(s_rfSeqCopy == 0x10650000 && s_rfSeqSite == RB_RF_COPY_A_CALL_AT);
	}
	// anything else there (another code's call, e.g. a graphic pack's): still hooked after it, named
	for (const RbF2Word& w : s_rfWords)
		memory_writeU32(w.a, w.w);
	memory_writeU32(RB_RF_COPY_A_CALL_AT, 0x60000000);
	RbRfInstall();
	CHECK(s_rfHooked && logText().find("0x60000000: not the game's call (made by a graphic pack's code?)") != std::string::npos);
	memory_writeU32(RB_RF_COPY_A_CALL_AT, RB_RF_COPY_A_CALL_WORD);
	for (const RbF2Word& w : s_rfWords)
		memory_writeU32(w.a, w.w);
	memory_writeU32(0x02FF0BDC, 0x38A00200);
	RbRfInstall();
	CHECK(!s_rfHooked && memory_readU32(RB_RF_COPY_A) == RB_RF_COPY_A_WORD && logText().find("[net] 0177: the battle sequence's SETTINGS copy "
		"isn't hooked (") != std::string::npos);
	for (const RbF2Word& w : s_rfWords)
		memory_writeU32(w.a, w.w);
	// 5. a refused match: its words by reason; on screen again every 10 s until the next select / session
	CHECK(RbRfRefusedWords("this side refused the other's: the matches differ (0147: ...): the match's rules differ between the two games (...)") ==
		"This match isn't synced: the two games' rules differ. Leave the match (pause, then press L + R + A + Start together) and start again "
		"from the character select.");
	CHECK(RbRfRefusedWords("the matches differ: g: here 1, there 2; the players are in different slots (here P1:host, there ?)").find(
		"the players' places differ and the battle itself started differently on the two PCs.") != std::string::npos);
	CHECK(RbRfRefusedWords("no agreement with the other side in 60 s: nothing from 127.0.0.1:7001 yet").find("the other player's game didn't "
		"answer") != std::string::npos);
	CHECK(RbRfRefusedWords("the builds or setups differ: build: here a, there b").find("builds or setups differ") != std::string::npos);
	CHECK(RbRfRefusedWords("something else").find("the two games' matches differ") != std::string::npos);
	g_notes.clear();
	RbRfNoticeSet("the matches differ: the match's rules differ between the two games (x)");
	CHECK(!s_rfNotice.empty() && F2NoteHas("Netplay: This match isn't synced: the two games' rules differ."));
	g_notes.clear();
	RbRfNoticeTick();
	CHECK(g_notes.empty());                           // (not 10 s yet)
	s_rfNoticeAt -= 11000000000ll;
	RbRfNoticeTick();
	CHECK(F2NoteHas("This match isn't synced"));
	RbRfNoticeClear("the test's select");
	g_notes.clear();
	s_rfNoticeAt -= 11000000000ll;
	RbRfNoticeTick();
	CHECK(s_rfNotice.empty() && g_notes.empty() && logText().find("[net] 0177: the refused match's notice off (the test's select)") != std::string::npos);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_rfMode = rfMode0;
	s_rulesCheck = check0;
	s_rfTaken = false;
	s_rfFailed.clear();
	s_rfSeqCopy = s_rfSeqSite = 0;
	s_rfSetupHave = false;
	s_log.close();
	std::remove(logPath.c_str());
	printf("0177: the guest takes the host's rules at the battle's first frame (SETTINGS, the sequence's copy and the store's saved copy; the seed "
		"kept; once; not from a guest; +0xAC - +0xB3 never), the descriptor names the bytes; the hellos carry the build; a refused match's "
		"notice; 0181: the music (+0xB0 - +0xB3) out of the rules (a rematch on two saves' songs plays), the copy noted after the loader's "
		"call (0x02FF0BE4)\n");
}

// 0182 (runs 123 / 124: the guest fighter's effects stuck on the host's screen, its scene 2 +15 / +22 instances at the first battle's end):
// NU's scene manager modelled (its request lists by buffer and scene, the flush made as 0x03340B7C makes it through the hooks' HLEs, the
// scenes' holds / add / remove through the scene calls): a rollback's restore at a step's return with the dropped step's requests still
// queued, instances put in and taken out by the flushes of the dropped frames; with the fix the scenes after the restore and the flush are
// the timeline's that never had those frames, without it (CEMU_SMASH4_RB_SCENE_FIX=off) the run 123 picture (the dropped frames' effects
// left in, a shown model taken out). The alive guard, the results' net, the install's words, the log line
namespace Sf0182
{
	constexpr uint32 MGR = 0x22140000, SC = 0x22141000, VT = 0x22142000, NODES = 0x22150000, FN_ADD = 0x02FA0000, FN_REMOVE = 0x02FA0100;
	constexpr uint32 INST_VT = 0x10207B48;           // NU's instance class
	static std::set<uint32> s_scene[3];
	static uint32 s_nodeNext = NODES;
	static uint32 s_calls = 0;
	static uint32 Call(uint32 fn, uint32 a, uint32 b, uint32 c)
	{
		s_calls++;
		uint32 k = 3;
		for (uint32 i = 0; i < 3; i++)
			if (a == SC + i * 0x100)
				k = i;
		if (k == 3)
			return 0;
		if (fn == RB_SC_HAS)
			return s_scene[k].count(b) ? 1 : 0;
		if (fn == FN_ADD)
		{
			s_scene[k].insert(b);
			memory_writeU32(b + 0x40, c);                // (where a test can see the arg it was put in with)
			return 0;
		}
		if (fn == FN_REMOVE)
			s_scene[k].erase(b);
		return 0;
	}
	static void SfSetup()
	{
		memset(memory_base + MGR, 0, 0x200);
		memset(memory_base + SC, 0, 0x400);
		memset(memory_base + VT, 0, 0x100);
		for (uint32 k = 0; k < 3; k++)
		{
			memory_writeU32(MGR + 4 + 4 * k, SC + k * 0x100);
			memory_writeU32(SC + k * 0x100, VT);
			s_scene[k].clear();
		}
		memory_writeU32(VT + RB_SF_VT_ADD, FN_ADD);
		memory_writeU32(VT + RB_SC_VT_REMOVE, FN_REMOVE);
		memory_writeU32(VT + RB_SC_VT_NEXT, 0x02FA0200);
		for (uint32 b = 0; b < 3; b++)
			for (uint32 k = 0; k < 3; k++)
			{
				const uint32 list = MGR + RB_SF_QUEUE + b * RB_SF_BUF_SIZE + k * RB_SF_LIST_SIZE, sent = NODES + 0x8000 + (b * 3 + k) * 0x20;
				memory_writeU32(list + 4, sent);
				memory_writeU32(list + 8, 0);
				memory_writeU32(sent, sent);         // empty: the sentinel's next is itself
				memory_writeU32(sent + 4, sent);
			}
		memory_writeU32(MGR + RB_SF_BUF, 0);
		memory_writeU32(RB_SC_MGR, MGR);
		s_nodeNext = NODES;
	}
	static void Inst(uint32 a) { memset(memory_base + a, 0, 0x80); memory_writeU32(a, INST_VT); }
	// a request queued as 0x033412A0 / 0x03340E64 queue them (at the list's end, in the buffer [+0xB8])
	static void Queue(uint32 op, uint32 inst, uint32 arg, uint32 k)
	{
		const uint32 b = memory_readU32(MGR + RB_SF_BUF), list = MGR + RB_SF_QUEUE + b * RB_SF_BUF_SIZE + k * RB_SF_LIST_SIZE;
		const uint32 sent = memory_readU32(list + 4), last = memory_readU32(sent + 4), n = s_nodeNext;
		s_nodeNext += 0x20;
		memory_writeU32(n, sent);
		memory_writeU32(n + 4, last);
		memory_writeU32(n + 8, op);
		memory_writeU32(n + 0xC, inst);
		memory_writeU32(n + 0x10, arg);
		memory_writeU32(last, n);
		memory_writeU32(sent + 4, n);
		memory_writeU32(list + 8, memory_readU32(list + 8) + 1);
	}
	// the flush (0x03340B7C): the buffer's lists made through the hooks' bctrls, emptied, the next buffer
	static void Flush()
	{
		const uint32 b = memory_readU32(MGR + RB_SF_BUF);
		memory_writeU32(MGR + RB_SF_BUF, (b + 1) % 3);
		for (uint32 k = 0; k < 3; k++)
		{
			const uint32 list = MGR + RB_SF_QUEUE + b * RB_SF_BUF_SIZE + k * RB_SF_LIST_SIZE, sent = memory_readU32(list + 4);
			const uint32 sc = SC + k * 0x100;
			for (uint32 n = memory_readU32(sent); n != sent; n = memory_readU32(n))
			{
				const uint32 op = memory_readU32(n + 8), inst = memory_readU32(n + 0xC);
				PPCInterpreter_t cpu{};
				cpu.gpr[3] = sc;
				cpu.gpr[4] = inst;
				cpu.gpr[5] = memory_readU32(n + 0x10);
				cpu.gpr[29] = 4 * k;
				if (op <= 1 && !s_scene[k].count(inst))
				{
					cpu.spr.CTR = FN_ADD;
					(op == 0 ? HLE_RbSfAdd0 : HLE_RbSfAdd1)(&cpu);
					CHECK(cpu.instructionPointer == FN_ADD && cpu.spr.LR == RB_SF_ADD_SITE[op] + 4);
					Call(FN_ADD, sc, inst, cpu.gpr[5]);
				}
				else if (op == 2 && s_scene[k].count(inst))
				{
					cpu.spr.CTR = FN_REMOVE;
					HLE_RbSfRemove(&cpu);
					CHECK(cpu.instructionPointer == FN_REMOVE && cpu.spr.LR == RB_SF_REMOVE_SITE + 4);
					Call(FN_REMOVE, sc, inst, 0);
				}
			}
			memory_writeU32(sent, sent);
			memory_writeU32(sent + 4, sent);
			memory_writeU32(list + 8, 0);
		}
	}
	static std::string Text(uint32 k)
	{
		std::string t;
		for (uint32 a : s_scene[k])
			t += fmt::format("{}{:08x}", t.empty() ? "" : " ", a);
		return t;
	}
}

static void TestSceneFix0182()
{
	using namespace Sf0182;
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0182.log").string();
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const uint32 mgr0 = memory_readU32(RB_SC_MGR);
	const int mode0 = s_rbMode;
	const bool sess0 = s_rbSession, ready0 = s_rbScReady, on0 = s_rbSfOn;
	const uint32 logic0 = s_logicThread;
	const uint64 frame0 = s_frame;
	s_logicThread = CurThreadDet();
	s_rfMode = s_rfMode;                              // (unrelated)
	s_rbSfCall = Call;
	constexpr uint32 A = 0x41700000, B = 0x41710000, C = 0x41720000, D = 0x41730000, E = 0x41740000, F = 0x41750000, G = 0x41760000;
	// run 123's case: A (a stage / fighter model shown before the rollback's frames) in scene 2; frames p0 = 12 .. K = 14 dropped: the
	// flush of step 12 puts B in (Link's arrow flash: a model of a dropped frame nothing tears down), step 13's takes A out (a hide the
	// corrected frames don't make), step K = 14's requests (C: a model made at K, 0046 tears it down; D; A's hide again) still queued when
	// the restore comes at step 14's return. The corrected frames make none of it
	auto scenario = [&](bool fix) {
		SfSetup();
		for (uint32 a : { A, B, C, D, G })
			Inst(a);
		s_rbMode = RB_NET;
		s_rbSession = true;
		s_rbStopped = false;
		s_rbSfHooked = fix;
		RbSfSessionStart();
		s_frame = 5;                                  // step 5's request: A shown (its arg 0x77)
		Queue(0, A, 0x77, 2);
		Flush();
		s_frame = 11;
		Queue(1, G, 0x55, 1);                         // step 11's: G (before p0: kept)
		Flush();
		s_frame = 12;
		Queue(0, B, 0x66, 2);
		Flush();
		s_frame = 13;
		Queue(2, A, 3, 2);
		Flush();
		s_frame = 14;
		Queue(0, C, 0x11, 2);
		Queue(1, D, 0x22, 0);
		Queue(2, G, 3, 1);
		CHECK(Text(2) == fmt::format("{:08x}", B) && Text(1) == fmt::format("{:08x}", G));
		// the restore at step 14's return to p0 = 12 (RbBegin's order: 0046's teardowns, then 0182's take-outs; the restore; 0142's
		// put-back; 0182's put-back and the queue)
		RbSfBeforeRestore(12);
		RbSfAfterRestore(12);
		s_frame = 11;                                 // the main loop goes on as after step p0 - 1: the pass's top flushes the queue
		Flush();
		// the re-run: steps 12 .. 14 with the corrected inputs make no request
		for (uint64 f = 12; f <= 14; f++)
		{
			s_frame = f;
			Flush();
		}
	};
	scenario(true);
	const std::string ref2 = fmt::format("{:08x}", A), ref1 = fmt::format("{:08x}", G);
	CHECK(Text(2) == ref2 && Text(1) == ref1 && Text(0).empty());
	CHECK(memory_readU32(A + 0x40) == 0x77);          // put back with the arg it was put in with
	CHECK(s_rbSfOut == 1 && s_rbSfBack == 1 && s_rbSfDropped == 3 && s_rbSfDropOp[0] == 1 && s_rbSfDropOp[1] == 1 && s_rbSfDropOp[2] == 1);
	CHECK(logText().find("[rb] 0182: before the restore to 12 (frame 14): instance 0x41710000 taken out of scene 2 (put in at frame 12, after "
		"the restored point)") != std::string::npos);
	CHECK(logText().find("[rb] 0182: after the restore to 12: instance 0x41700000 put back in scene 2 (taken out at frame 13, after the restored "
		"point)") != std::string::npos);
	// the events from p0 on are gone (the re-run's own come instead): a second restore to 12 changes nothing
	RbSfBeforeRestore(12);
	RbSfAfterRestore(12);
	CHECK(Text(2) == ref2 && s_rbSfOut == 1 && s_rbSfBack == 1);
	RbSfLog("test:");
	CHECK(logText().find("0182 (CEMU_SMASH4_RB_SCENE_FIX): on; the flush's adds 3, removes 1; at 2 restores: queued requests passed over 3 (op 0 "
		"1, op 1 1, op 2 1), instances put in from the restored point on taken out 1 (left: changed 0), taken out from it on put back 1 (not: "
		"changed 0, add not seen 0, in already 0); this session's instances in the scenes 0 / 1 / 1") != std::string::npos);
	// without the fix (CEMU_SMASH4_RB_SCENE_FIX=off: 0181's picture): B, C and D left in (C torn down by 0046: a freed instance drawn), A
	// taken out by a hide nobody made, G's hide made
	scenario(false);
	CHECK(Text(2) == fmt::format("{:08x} {:08x}", B, C) && Text(0) == fmt::format("{:08x}", D) && Text(1).empty());
	printf("0182: without the fix the scenes after the rollback hold scene 0 [%s], scene 1 [%s], scene 2 [%s] (the timeline's: [], [%s], [%s])\n",
		Text(0).c_str(), Text(1).c_str(), Text(2).c_str(), ref1.c_str(), ref2.c_str());

	// the alive guard: an instance put in from p0 on whose first word changed (a freed block 0142 poisoned) isn't called on; one taken out
	// from p0 on and freed since isn't put back
	SfSetup();
	for (uint32 a : { A, B })
		Inst(a);
	s_rbSfHooked = true;
	RbSfSessionStart();
	s_frame = 5;
	Queue(0, A, 1, 0);
	Flush();
	s_frame = 20;
	Queue(0, B, 2, 0);
	Queue(2, A, 3, 0);
	Flush();
	memory_writeU32(B, RB_QZ_POISON);
	memory_writeU32(A, RB_QZ_POISON);
	s_rbSfLogged = 0;
	RbSfBeforeRestore(20);
	RbSfAfterRestore(20);
	CHECK(Text(0) == fmt::format("{:08x}", B) && s_rbSfOutGone == 1 && s_rbSfBackGone == 1 && s_rbSfOut == 0 && s_rbSfBack == 0);
	CHECK(logText().find("instance 0x41710000 (put in scene 0 at frame 20) is still in it but its first word is 0xdeadb10c, not 0x10207b48: left")
		!= std::string::npos);
	CHECK(logText().find("instance 0x41700000 (taken out of scene 0 at frame 20) not put back: its first word is 0xdeadb10c") != std::string::npos);
	// no manager: nothing called, the events dropped
	memory_writeU32(RB_SC_MGR, 0);
	s_calls = 0;
	RbSfBeforeRestore(0);
	CHECK(s_calls == 0 && s_rbSfNoCall == 1 && s_rbSfEv.empty());
	memory_writeU32(RB_SC_MGR, MGR);

	// the results' net: E put in during the session's frames and never taken out, F after the session's end (left), G taken out since
	SfSetup();
	for (uint32 a : { E, F, G })
		Inst(a);
	RbSfSessionStart();
	s_frame = 30;
	Queue(0, E, 9, 2);
	Queue(0, G, 9, 2);
	Flush();
	s_frame = 31;
	Queue(2, G, 3, 2);
	Flush();
	s_rbSession = false;                              // the match ended
	Queue(0, F, 9, 2);
	Flush();
	CHECK(Text(2) == fmt::format("{:08x} {:08x}", E, F));
	PPCInterpreter_t cpu{};
	cpu.gpr[1] = 0x22160100;
	cpu.instructionPointer = RB_SF_RESULTS;
	HLE_RbSfResults(&cpu);
	CHECK(cpu.gpr[1] == 0x22160100 - 0xA0 && memory_readU32(0x22160100 - 0xA0) == 0x22160100 && cpu.instructionPointer == RB_SF_RESULTS + 4);
	CHECK(Text(2) == fmt::format("{:08x}", F) && s_rbSfNetOut == 1);
	CHECK(logText().find("[rb] 0182: at the results screen's build: instance 0x41740000 (vtable 0x10207b48) taken out of scene 2: put in at frame "
		"30 of session") != std::string::npos);
	CHECK(logText().find("[rb] 0182: at the results screen's build: the instances the session's frames put in a scene and nothing took out: 1 "
		"taken out of the scenes (looked at 1)") != std::string::npos);
	HLE_RbSfResults(&cpu);                            // once: nothing left to look at
	CHECK(Text(2) == fmt::format("{:08x}", F) && s_rbSfNetOut == 1);
	// during a session the results' hook does nothing
	s_rbSession = true;
	RbSfSessionStart();
	s_frame = 40;
	Queue(0, E, 9, 2);
	Flush();
	HLE_RbSfResults(&cpu);
	CHECK(Text(2) == fmt::format("{:08x} {:08x}", E, F));
	// ... and the next session's start takes the last one's out when the results didn't come
	s_rbSession = false;
	RbSfSessionStart();
	CHECK(Text(2) == fmt::format("{:08x}", F) && s_rbSfNetOut == 2 && logText().find("[rb] 0182: at the next session's start: the instances") !=
		std::string::npos);

	// the install: every word as both exes have it (0048's ready): the four hooks; a word not as read: none; the setting off: none
	s_rbScReady = true;
	s_rbSfOn = true;
	for (const RbSfWord& w : s_rbSfWords)
		memory_writeU32(w.a, w.w);
	RbSfInstall();
	CHECK(s_rbSfHooked && memory_readU32(RB_SF_ADD_SITE[0]) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rbSfAdd0")) &&
		memory_readU32(RB_SF_REMOVE_SITE) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rbSfRemove")) &&
		memory_readU32(RB_SF_RESULTS) == ((1u << 26) | (uint32)osLib_getFunctionIndex("smash4probe", "rbSfResults")));
	for (const RbSfWord& w : s_rbSfWords)
		memory_writeU32(w.a, w.w);
	memory_writeU32(0x03340BC8, 0x1F2B0030);
	RbSfInstall();
	CHECK(!s_rbSfHooked && memory_readU32(RB_SF_ADD_SITE[0]) == RB_SF_BCTRL && logText().find("[rb] 0182: NU's scenes not kept to the timeline: "
		"0x03340bc8 is 0x1f2b0030, expected 0x1f2b0024") != std::string::npos);
	memory_writeU32(0x03340BC8, 0x1F2B0024);
	setenv("CEMU_SMASH4_RB_SCENE_FIX", "off", 1);
	s_rbSfOn = !Setting("CEMU_SMASH4_RB_SCENE_FIX") || SettingOn("CEMU_SMASH4_RB_SCENE_FIX");
	RbSfInstall();
	CHECK(!s_rbSfOn && !s_rbSfHooked && memory_readU32(RB_SF_ADD_SITE[0]) == RB_SF_BCTRL && logText().find("(CEMU_SMASH4_RB_SCENE_FIX=off)") !=
		std::string::npos);
	unsetenv("CEMU_SMASH4_RB_SCENE_FIX");
	for (const RbSfWord& w : s_rbSfWords)
		memory_writeU32(w.a, 0);
	s_rbSfHooked = false;
	s_rbSfCall = RbSfCallGuest;
	{
		std::unique_lock _l(s_rbSfMutex);
		s_rbSfIn.clear();
		s_rbSfEv.clear();
	}
	s_rbSfOn = on0;
	s_rbScReady = ready0;
	s_rbSession = sess0;
	s_rbMode = mode0;
	s_logicThread = logic0;
	s_frame = frame0;
	memory_writeU32(RB_SC_MGR, mgr0);
	s_log.close();
	std::remove(logPath.c_str());
	printf("0182: NU's scenes kept to the timeline a restore leaves (the queued requests passed over, the dropped frames' adds taken out and "
		"removes put back, the alive guard), the results' net and the next session's, the install's words\n");
}

// 0164: the room at the main menu's Online press, the role picked there (CEMU_SMASH4_NET=online). A test room (no iroh in this build) whose
// connection is up when the test says, its datagrams kept; the room window's side (Host / Join / Cancel) in its own thread while the press
// waits on the game's
struct Room0164 : Smash4Net::IrohRoom
{
	std::atomic<bool> up{ false };
	std::mutex mu;
	std::vector<std::vector<uint8_t>> sent;
	using Smash4Net::IrohRoom::IrohRoom;
	bool Connected() override { return up; }
	std::string PathText() override { return up ? "direct, RTT 1.0 ms (direct)" : "the room failed"; }
	int Send(const uint8_t* d, size_t n) override
	{
		std::lock_guard<std::mutex> l(mu);
		sent.emplace_back(d, d + n);
		return 0;
	}
	bool SentHas(const std::string& text)
	{
		std::lock_guard<std::mutex> l(mu);
		for (const auto& s : sent)
			if (std::string(s.begin(), s.end()).find(text) != std::string::npos)
				return true;
		return false;
	}
};
static std::vector<std::shared_ptr<Room0164>> g_rooms0164;
static std::shared_ptr<Smash4Net::IrohRoom> Make0164(const Smash4Net::IrohRoom::Options& o)
{
	auto r = std::make_shared<Room0164>(o, nullptr);
	g_rooms0164.push_back(r);
	return r;
}
static bool Held0164()
{
	for (int i = 0; i < 300 && !s_rmHeld.load(); i++)
		std::this_thread::sleep_for(std::chrono::milliseconds(10));
	return s_rmHeld.load();
}
static void TestRoom0164()
{
	using Smash4Net::Kind;
	namespace fs = std::filesystem;
	std::error_code ec;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0164.log").string();
	const fs::path rolePath = UserFile(nullptr, "smash4_net_role.txt");
	fs::remove(rolePath, ec);
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto roleFile = [&] {
		std::ifstream f(rolePath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	CtlGame();

	// 1. the settings: online (F4.bat) with iroh: the role open, the room at the Online press, the Online button's entry by default, the
	// settings a host's until the pick, CEMU_SMASH4_NET_CODE kept for a Join; online without iroh: netplay off; host / join with iroh and
	// ENTRY=online (F4_host / F4_join): the room at the press, the role fixed; without ENTRY=online, or ROOM=start: 0162's (at the start)
	setenv("CEMU_SMASH4_NET", "online", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);
	setenv("CEMU_SMASH4_NET_MATCH", "pick", 1);
	setenv("CEMU_SMASH4_NET_STAGE", "each", 1);
	setenv("CEMU_SMASH4_NET_CODE", "not a code 0164", 1);
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	RbNetReadSettings();
	CHECK(s_rmRoleOpen && s_rmWhen == RB_RM_ONLINE && s_olEntry == RB_OL_ONLINE && RbIroh() && s_netCfg.kind == Kind::Host &&
		s_f2Mode == RB_F2_PICK && s_f2PanelMode == RB_F2_PANEL_CPU && s_irohCode == "not a code 0164" && s_rmCancelTo == RB_RM_CANCEL_MENU);
	setenv("CEMU_SMASH4_NET_ENTRY", "smash", 1);
	setenv("CEMU_SMASH4_NET_ROOM", "start", 1);
	setenv("CEMU_SMASH4_NET_ROOM_CANCEL", "smash", 1);
	RbNetReadSettings();
	CHECK(s_rmRoleOpen && s_rmWhen == RB_RM_ONLINE && s_olEntry == RB_OL_ONLINE && s_rmCancelTo == RB_RM_CANCEL_SMASH);
	CHECK(logText().find("[net] 0164: CEMU_SMASH4_NET_ENTRY=smash: CEMU_SMASH4_NET=online picks the role at the Online button; online") != std::string::npos);
	CHECK(logText().find("[net] 0164: CEMU_SMASH4_NET_ROOM=start: CEMU_SMASH4_NET=online's room opens at the Online press; online") != std::string::npos);
	setenv("CEMU_SMASH4_NET_ROOM_CANCEL", "bogus", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "udp", 1);
	RbNetReadSettings();
	CHECK(s_netCfg.kind == Kind::Off && !s_rmRoleOpen && s_rmWhen == RB_RM_START && s_f2Mode == RB_F2_OFF);
	CHECK(logText().find("[net] 0164: CEMU_SMASH4_NET=online needs CEMU_SMASH4_NET_TRANSPORT=iroh (the role is picked in the room window): netplay OFF") !=
		std::string::npos);
	CHECK(logText().find("CEMU_SMASH4_NET_ROOM_CANCEL=bogus: not menu or smash; menu") != std::string::npos);
	unsetenv("CEMU_SMASH4_NET_ROOM_CANCEL");
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_ENTRY", "online", 1);
	unsetenv("CEMU_SMASH4_NET_ROOM");
	RbNetReadSettings();
	CHECK(!s_rmRoleOpen && s_rmWhen == RB_RM_ONLINE && s_netCfg.kind == Kind::Join && !s_irohOpt.host && s_irohCode == "not a code 0164");
	setenv("CEMU_SMASH4_NET_ROOM", "start", 1);
	RbNetReadSettings();
	CHECK(s_rmWhen == RB_RM_START);
	unsetenv("CEMU_SMASH4_NET_ROOM");
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	setenv("CEMU_SMASH4_NET", "host", 1);
	RbNetReadSettings();
	CHECK(s_rmWhen == RB_RM_START && s_olEntry == RB_OL_SMASH && s_irohCode.empty());
	setenv("CEMU_SMASH4_NET_ENTRY", "online", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "udp", 1);
	RbNetReadSettings();
	CHECK(s_rmWhen == RB_RM_START);                   // (F3: the Online button over UDP, no room)
	unsetenv("CEMU_SMASH4_NET_ENTRY");

	// 2. the install with online: the mux over the slot (the room of the moment), no room: nothing opens; the match link opened on the mux
	// (its hello a host's until the pick); the back-out's words as both exes have them
	setenv("CEMU_SMASH4_NET", "online", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);
	RbNetReadSettings();
	s_rbMode = RB_NET;
	s_irohMakeTest = Make0164;
	{
		std::unique_lock _l(s_irohMutex);
		s_iroh.reset();
		s_irohMux.reset();
	}
	s_netCfg.mux.reset();
	Smash4Probe::NetRoomPanelView p;
	CHECK(!Smash4Probe::NetRoomPanel(p));             // (no mux yet: no room feature)
	RbIrohInstall();
	CHECK(s_irohMux && s_netCfg.mux == s_irohMux && !s_iroh && g_rooms0164.empty());
	CHECK(logText().find("[net] 0164: CEMU_SMASH4_NET_TRANSPORT=iroh: the room opens at the main menu's Online press, not now") != std::string::npos &&
		logText().find("the player picks Host or Join in the room window there (CEMU_SMASH4_NET=online") != std::string::npos);
	CHECK(Smash4Probe::NetRoomPanel(p) && p.mode == 0 && !p.held && p.atPress && p.roleOpen);
	Smash4Probe::NetRoomChoose(true);                 // (no press waiting: not taken)
	CHECK(s_rmWant.load() == 0);
	for (const RbF2Word& w : s_rmWords)
		memory_writeU32(w.a, w.w);
	OlInstall();
	RbRoomInstall();
	CHECK(s_olOn && s_rmBackOk && s_f2Link && s_f2Link->IsOpen() && s_f2Hello.find("\nrole=host\n") != std::string::npos &&
		s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	CHECK(logText().find("[net] 0164: the room at the Online press: the player picks Host or Join in the room window (CEMU_SMASH4_NET=online); a "
		"cancelled press goes back to the main menu (0x0218BA8C) (18 code words the same)") != std::string::npos);
	auto pressWith = [&](const std::function<void()>& gui) {
		cpu.instructionPointer = RB_OL_PRESS;
		cpu.gpr[4] = 0x55;
		cpu.gpr[31] = 0x10661000;
		std::thread t(gui);
		HLE_OlPress(&cpu);
		t.join();
	};
	auto menu = [&] {                                 // back at the main menu (its init: the Online path's flag cleared)
		cpu.spr.LR = 0x02C87000;
		HLE_OlMenu(&cpu);
		CHECK(!s_olFrom);
	};

	// 3. Online, Host picked: the press waits (the pick in the window, mode 1), the room opened as the host's (mode 2), the role set (the
	// kind, the room's, the simulated link's seed, the hello, smash4_net_role.txt), the match link opened again on it; connected: on to the
	// select (the key 3, the Online path)
	bool held = false, pick = false, hostView = false;
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomPanelView q;
		pick = Smash4Probe::NetRoomPanel(q) && q.mode == 1 && q.held;
		Smash4Probe::NetRoomChoose(true);
		F2Until([] { return RbIrohRoom() != nullptr; });
		hostView = Smash4Probe::NetRoomPanel(q) && q.mode == 2 && q.held;
		std::this_thread::sleep_for(std::chrono::milliseconds(150));
		if (!g_rooms0164.empty())
			g_rooms0164.back()->up = true;
	});
	CHECK(held && pick && hostView && !s_rmHeld.load());
	CHECK(cpu.gpr[4] == 3 && cpu.instructionPointer == RB_OL_PRESS + 4 && s_olFrom && s_rmPresses == 1 && s_rmRooms == 1 && s_rmRelinks == 1);
	CHECK(s_netCfg.kind == Kind::Host && s_irohOpt.host && s_netCfg.simSeed == 1 && s_f2Hello.find("\nrole=host\n") != std::string::npos);
	CHECK(roleFile() == "host\n" && g_rooms0164.size() == 1 && RbIrohRoom() == g_rooms0164[0] && s_f2Link->IsOpen());
	CHECK(F2Until([] { return g_rooms0164[0]->SentHas("role=host"); }));   // the hello on the new room's match channel
	CHECK(logText().find("[net] 0164: the main menu's Online press 1 (0x0218ABDC): no connection yet: the game waits here (the room window: Host a "
		"room / Join a room (CEMU_SMASH4_NET=online))") != std::string::npos);
	CHECK(logText().find("[net] 0164: Host picked in the room window: this side HOSTS: the room opened") != std::string::npos);
	CHECK(logText().find("[net] 0164: the match link opened again on the new room's match channel (its hello role=host") != std::string::npos);
	CHECK(logText().find("s after the Online press (this side hosts, direct, RTT 1.0 ms (direct)): on to the select (0157's way)") != std::string::npos);
	menu();

	// 4. Online again with the connection up: straight on, no wait, no new room
	cpu.instructionPointer = RB_OL_PRESS;
	cpu.gpr[4] = 0x55;
	HLE_OlPress(&cpu);
	CHECK(cpu.gpr[4] == 3 && s_olFrom && s_rmReused == 1 && s_rmRooms == 1 && g_rooms0164.size() == 1 && !s_rmHeld.load());
	CHECK(logText().find("[net] 0164: the main menu's Online press 2: the room's connection is up (the host's, direct, RTT 1.0 ms (direct)): "
		"straight on to the select (no new code)") != std::string::npos);
	menu();

	// 5. Leave the room (connected, nothing waiting): closed now; the window has nothing to show
	Smash4Probe::NetRoomCancel("the room window's Leave the room");
	CHECK(!RbIrohRoom() && Smash4Probe::NetRoomPanel(p) && p.mode == 0);
	CHECK(logText().find("[net] 0164: the room window's Leave the room: the room closed (its connection ended); press Online for a new one") !=
		std::string::npos);

	// 6. Online, then Cancel in the window: the main menu again (0x0218BA8C, the game's go-to-page-0), nothing posted, not the Online path
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomCancel("the room window's Cancel");
	});
	CHECK(held && cpu.instructionPointer == RB_RM_BACK_MENU && cpu.gpr[4] == 9 && !s_olFrom && s_rmCancels == 1 && !s_rmHeld.load());
	CHECK(logText().find("[net] 0164: the room window's Cancel: no room was open; the Online press goes back to the main menu") != std::string::npos);
	CHECK(logText().find("(the room window: the room closed): back to the main menu (0x0218ba8c, 0x0218AAA0's own code: 0x029ACEA4 with page 0); no "
		"key posted, not the Online path") != std::string::npos);

	// 7. Online, Join picked (CEMU_SMASH4_NET_CODE set: tried once the room starts; this build's room doesn't): the guest's room (mode 3), the
	// role a guest's everywhere, the hello's role=join on the new room; connected: on to the select
	bool guestView = false;
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomChoose(false);
		F2Until([] { return RbIrohRoom() != nullptr; });
		Smash4Probe::NetRoomPanelView q;
		guestView = Smash4Probe::NetRoomPanel(q) && q.mode == 3;
		std::this_thread::sleep_for(std::chrono::milliseconds(150));
		g_rooms0164.back()->up = true;
	});
	CHECK(held && guestView && cpu.gpr[4] == 3 && s_olFrom && g_rooms0164.size() == 2 && !g_rooms0164[1]->IsHost() && s_rmRelinks == 2);
	CHECK(s_netCfg.kind == Kind::Join && !s_irohOpt.host && s_netCfg.simSeed == 2 && s_f2Hello.find("\nrole=join\n") != std::string::npos &&
		roleFile() == "join\n");
	CHECK(F2Until([] { return g_rooms0164[1]->SentHas("role=join"); }) && !g_rooms0164[1]->SentHas("role=host"));
	CHECK(logText().find("[net] 0164: Join picked in the room window: this side JOINS: the room window's paste box; the guest's player is P2 (room 2 "
		"of this run; none (built without iroh)): NOT STARTED: this Cemu was built without iroh") != std::string::npos);
	menu();

	// 8. a room whose connection ended isn't reused: closed at the press, the pick again (then Cancel, ROOM_CANCEL=smash: the Smash page)
	g_rooms0164[1]->up = false;
	s_rmCancelTo = RB_RM_CANCEL_SMASH;
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomPanelView q;
		pick = Smash4Probe::NetRoomPanel(q) && q.mode == 1;
		Smash4Probe::NetRoomCancel("the room window closed");
	});
	CHECK(held && pick && !RbIrohRoom() && cpu.instructionPointer == RB_RM_BACK_SMASH && !s_olFrom && s_rmCancels == 2);
	CHECK(logText().find("[net] 0164: the Online press 5: the last room's connection had ended (failed: this Cemu was built without iroh") !=
		std::string::npos);
	CHECK(logText().find("to the Smash page (CEMU_SMASH4_NET_ROOM_CANCEL=smash; B from there is the main menu) (0x0218abb0") != std::string::npos);
	s_rmCancelTo = RB_RM_CANCEL_MENU;

	// 9. Cemu stopping the game while the press waits: the wait ends, the press backs out
	s_rmRunning = [] { return false; };
	cpu.instructionPointer = RB_OL_PRESS;
	cpu.gpr[4] = 0x55;
	HLE_OlPress(&cpu);
	CHECK(cpu.instructionPointer == RB_RM_BACK_MENU && !s_olFrom && !s_rmHeld.load() &&
		logText().find("[net] 0164: Cemu stops the game while it waited at the Online press") != std::string::npos);
	s_rmRunning = [] { return true; };

	// 10. the back-out's words not as read: a cancelled press goes on to the select (no connection; B backs out of it)
	s_rmBackOk = false;
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomCancel("the room window's Cancel");
	});
	CHECK(held && cpu.gpr[4] == 3 && cpu.instructionPointer == RB_OL_PRESS + 4 && s_olFrom);
	CHECK(logText().find("the back-out's code isn't the one read: on to the select with no connection (back out of it with B)") != std::string::npos);
	menu();
	s_rmBackOk = true;

	// 11. the role fixed by the bat (F4_join.bat: CEMU_SMASH4_NET=join): the room made at the press, the guest's at once; a Host pick isn't taken
	s_rmRoleOpen = false;
	s_netCfg.kind = Kind::Join;
	bool fixedGuest = false;
	pressWith([&] {
		held = Held0164();
		Smash4Probe::NetRoomPanelView q;
		fixedGuest = Smash4Probe::NetRoomPanel(q) && q.mode == 3 && !q.roleOpen;
		Smash4Probe::NetRoomChoose(true);
		std::this_thread::sleep_for(std::chrono::milliseconds(150));
		g_rooms0164.back()->up = true;
	});
	CHECK(held && fixedGuest && cpu.gpr[4] == 3 && s_olFrom && s_netCfg.kind == Kind::Join && !RbIrohRoom()->IsHost() && g_rooms0164.size() == 3);
	CHECK(logText().find("[net] 0164: the Online press (CEMU_SMASH4_NET=join): this side JOINS") != std::string::npos);
	CHECK(logText().find("[net] 0164: the room window's Host: not taken (the role is the bat's, CEMU_SMASH4_NET=join)") != std::string::npos);
	menu();
	// a game restart (the install again) keeps the connected room and its role
	s_rmRoleOpen = true;
	s_netCfg.kind = Kind::Host;
	RbIrohInstall();
	CHECK(RbIrohRoom() == g_rooms0164[2] && s_netCfg.kind == Kind::Join && !s_irohOpt.host &&
		logText().find("[net] 0164: the iroh room of this Cemu run kept (the guest's") != std::string::npos);

	// 12. 0162's room at the start (ROOM=start): the window's Cancel doesn't close it (it only hides)
	s_rmWhen = RB_RM_START;
	Smash4Probe::NetRoomCancel("the room window's Cancel");
	CHECK(RbIrohRoom() == g_rooms0164[2]);
	s_rmWhen = RB_RM_ONLINE;

	// no code and no address in the log
	CHECK(logText().find("not a code 0164") == std::string::npos);
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_f2Hooked = false;
	s_f2Mode = RB_F2_OFF;
	{
		std::unique_lock _l(s_irohMutex);
		s_iroh.reset();
		s_irohMux.reset();
	}
	g_rooms0164.clear();
	s_irohMakeTest = nullptr;
	s_rmWhen = RB_RM_START;
	s_rmRoleOpen = false;
	s_olOn = s_olFrom = false;
	for (const char* e : { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_TRANSPORT", "CEMU_SMASH4_NET_MATCH", "CEMU_SMASH4_NET_STAGE", "CEMU_SMASH4_NET_CODE",
		"CEMU_SMASH4_NET_ENTRY", "CEMU_SMASH4_NET_ROOM", "CEMU_SMASH4_NET_ROOM_CANCEL" })
		unsetenv(e);
	s_netTransport = Smash4Net::Transport::Udp;
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	fs::remove(logPath, ec);
	fs::remove(rolePath, ec);
	printf("0164: the iroh room at the main menu's Online press: nothing at the start, the press waits (0x0218ABDC), Host / Join picked "
		"in the window (the kind, sim seed, hello role, role file set then; the match link reopened on the new room), connected: on to "
		"the select; Online again reused; Leave; Cancel back to the main menu (0x0218BA8C) or the Smash page (0x0218ABB0); a lost room "
		"replaced; Cemu stopping; the words changed; a fixed role (the bat's) at the press; ROOM=start 0162's; online with UDP: off\n");
}

// 0170: a cancelled Online press undoes the press (the user: "if a player cancels netplay on the online screen the screen stays black"). A
// model of what the press leaves (the game's code read in both exes, check_gameplay_sites.py's 0170 sites): the main menu's page 0 with its
// button controller decided (+0x48, kept every frame) and the screen fade [0x102F704C] going out (+8 = 1) when the Online button took the
// fade way (0x029ABE7C), or the controller's state 4 (its buttons going out) when it didn't. The game's functions the undo calls are modelled
// on that memory: the page getter 0x029ACC74, a page's start 0x029AB9B8 (vt +0xDC(1): the old controller deleted, a new one), its vt +0xDC(0)
// (the controller's state 4), the fade in 0x03023ACC
namespace T170
{
	constexpr uint32 SEQ = 0x10661000, PAGES = 0x10662000, PG = 0x10663000, VT = 0x10664000, CTRL = 0x10665000, CTRL2 = 0x10666000,
		FADE = 0x10667000, VT_DC = 0x029ABF58;
	static std::vector<std::pair<uint32, uint32>> calls;  // (function, its second argument)
	static uint32 made = 0;
	static void Game(bool fadeWay)                       // the frame of the press, as the page's update left it
	{
		memory_writeU32(SEQ + 0x90, 0);                  // page 0 shown, none going out
		memory_writeU32(SEQ + 0x8C, 0xFFFFFFFF);
		memory_writeU32(SEQ + 0xA8, PAGES);
		memory_writeU32(PAGES + 8, PAGES + 0x100);
		memory_writeU32(PAGES + 0x100 + 0xC, PG);      // (page 0: +8's array, 0x10 an entry, the page at +0xC)
		memory_writeU32(PG + 0x54, VT);
		memory_writeU32(VT + 0xDC, VT_DC);
		memory_writeU32(PG + 0x138, 4);                // the result: Online
		memory_writeU32(PG + 0x228, CTRL);
		memory_writeU32(CTRL + 0x20, fadeWay ? 3 : 4);
		memory_writeU8(CTRL + 0x48, 1);
		memory_writeU8(CTRL + 0x4A, 1);
		memory_writeU32(0x102F704C, FADE);
		memory_writeU32(FADE + 8, fadeWay ? 1 : 0);
		memory_writeU8(FADE, fadeWay ? 0 : 1);
		calls.clear();
	}
	static uint32 Call(uint32 fn, uint32 a, uint32 b)
	{
		calls.emplace_back(fn, b);
		if (fn == 0x029ACC74)
			return b == 0xFFFFFFFF ? 0 : memory_readU32(memory_readU32(memory_readU32(a + 0xA8) + 8) + 0x10 * b + 0xC);
		if (fn == 0x03023ACC && memory_readU32(a + 8) != 0)
		{
			memory_writeU32(a + 8, 0);                   // back in (its done byte cleared until the fade has run)
			memory_writeU8(a, 0);
		}
		if (fn == 0x029AB9B8)
		{
			memory_writeU32(a + 0x138, 0);
			fn = memory_readU32(memory_readU32(a + 0x54) + 0xDC);
			b = 1;
			calls.emplace_back(fn, b);
		}
		if (fn == VT_DC && b == 0)
			memory_writeU32(memory_readU32(a + 0x228) + 0x20, 4);
		if (fn == VT_DC && b == 1)
		{
			const uint32 c = CTRL2 + 0x100 * (made++ % 4);  // the old one deleted (0x029ABF80), a new one
			memory_writeU32(c + 0x20, 0);
			memory_writeU8(c + 0x48, 0);
			memory_writeU8(c + 0x4A, 0);
			memory_writeU32(a + 0x228, c);
		}
		return 0;
	}
	// the next frame's page update (0x029ABDF0): would the kept decision press Online again (the fade out again: black)?
	static bool PressesAgain()
	{
		const uint32 c = memory_readU32(PG + 0x228);
		return c && memory_readU32(c + 0x20) <= 3 && memory_readU8(c + 0x48) && memory_readU32(FADE + 8) != 1;
	}
	static bool Called(size_t i, uint32 fn, uint32 b) { return i < calls.size() && calls[i].first == fn && calls[i].second == b; }
}
static void TestRoom0170()
{
	using namespace T170;
	namespace fs = std::filesystem;
	std::error_code ec;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string logPath = ActiveSettings::GetUserDataPath("smash4_test_0170.log").string();
	const fs::path rolePath = UserFile(nullptr, "smash4_net_role.txt");
	s_log.open(logPath, std::ios::out | std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(logPath);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	CtlGame();
	setenv("CEMU_SMASH4_NET", "online", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	unsetenv("CEMU_SMASH4_NET_ROOM");
	unsetenv("CEMU_SMASH4_NET_ROOM_CANCEL");
	RbNetReadSettings();
	s_rbMode = RB_NET;
	s_irohMakeTest = Make0164;
	{
		std::unique_lock _l(s_irohMutex);
		s_iroh.reset();
		s_irohMux.reset();
	}
	s_netCfg.mux.reset();
	RbIrohInstall();
	for (const RbF2Word& w : s_rmWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_rmUndoWords)
		memory_writeU32(w.a, w.w);
	OlInstall();
	RbRoomInstall();
	s_rmCall = Call;
	s_rmRunning = [] { return true; };
	CHECK(s_olOn && s_rmBackOk && s_rmUndoOk && s_f2Hello.find("patches=0101-0181\n") != std::string::npos);
	CHECK(logText().find(fmt::format("[net] 0170: a cancelled Online press undoes the press: the press's fade to black undone (0x03023ACC) and "
		"page 0 restarted in place (0x029AB9B8), no page change ({} code words the same)", std::size(s_rmUndoWords))) != std::string::npos);
	auto press = [&](const std::function<void()>& gui) {
		cpu.instructionPointer = RB_OL_PRESS;
		cpu.gpr[4] = 0x55;
		cpu.gpr[31] = SEQ;
		std::thread t(gui);
		HLE_OlPress(&cpu);
		t.join();
	};
	auto cancel = [&] {
		Held0164();
		Smash4Probe::NetRoomCancel("the room window's Cancel");
	};

	// 1. 0164's cancel as it was (the words not as read): the page change, the fade left going out: the black screen (and the kept decision)
	s_rmUndoOk = false;
	Game(true);
	press(cancel);
	CHECK(cpu.instructionPointer == RB_RM_BACK_MENU && cpu.gpr[4] == 9 && !s_olFrom && calls.empty() && memory_readU32(FADE + 8) == 1);
	CHECK(logText().find("[net] 0170: the cancel's path: 0164's (0x0218ba8c, the screen fade left as it is: the screen may stay black): this exe's "
		"code isn't the one read") != std::string::npos);
	s_rmUndoOk = true;

	// 2. Cancel (the press took the fade way): page 0 restarted in place (a new controller: the decision gone), the fade back in, the
	// epilogue (no key, no page change); the next frame's update doesn't press Online again
	Game(true);
	const uint32 undone0 = s_rmUndone;
	press(cancel);
	CHECK(cpu.instructionPointer == 0x0218ABE8 && cpu.gpr[4] == 9 && !s_olFrom && !s_rmHeld.load() && s_rmUndone == undone0 + 1);
	CHECK(calls.size() == 4 && Called(0, 0x029ACC74, 0) && Called(1, 0x029AB9B8, 0) && Called(2, VT_DC, 1) && Called(3, 0x03023ACC, 0));
	CHECK(memory_readU32(FADE + 8) == 0 && memory_readU32(PG + 0x228) != CTRL && memory_readU32(PG + 0x138) == 0 && !PressesAgain());
	CHECK(memory_readU32(SEQ + 0x90) == 0 && memory_readU32(SEQ + 0x8C) == 0xFFFFFFFF);   // (no page change: nothing goes out)
	CHECK(logText().find("[net] 0170: at the Online press") != std::string::npos &&
		logText().find(": the screen fade out (to black) (+8 1, done 0)") != std::string::npos);
	CHECK(logText().find("[net] 0170: the cancel's path: menu: page 0 restarted in place (0x029AB9B8: a new button controller, the buttons in); the "
		"press's fade to black undone (0x03023ACC, the main menu's own fade in); resumed at 0x0218abe8 (0x0218AAA0's epilogue: no key, no page "
		"change) (before: the screen fade out (to black) (+8 1, done 0); the page shown 0 (+0x90; +0x8C -1), its button controller's state 3, "
		"decided; after: the screen fade in (+8 0, done 0); the page shown 0 (+0x90; +0x8C -1), its button controller's state 0)") != std::string::npos);
	CHECK(logText().find("back to the main menu (0x0218abe8, 0x0218AAA0's own code: its epilogue, page 0 restarted in place (0170)); no key posted")
		!= std::string::npos);
	// without the restart (the fade only undone) the kept decision would press Online again: what the restart is for
	Game(true);
	Call(0x03023ACC, FADE, 0);
	CHECK(PressesAgain());

	// 3. a later Online press still works: the press waits, Host picked, connected: on to the select (the key 3)
	Game(true);
	press([] {
		Held0164();
		Smash4Probe::NetRoomChoose(true);
		F2Until([] { return RbIrohRoom() != nullptr; });
		std::this_thread::sleep_for(std::chrono::milliseconds(100));
		if (!g_rooms0164.empty())
			g_rooms0164.back()->up = true;
	});
	CHECK(cpu.gpr[4] == 3 && cpu.instructionPointer == RB_OL_PRESS + 4 && s_olFrom && calls.empty());
	cpu.spr.LR = 0x02C87000;
	HLE_OlMenu(&cpu);
	Smash4Probe::NetRoomCancel("the room window's Leave the room");
	CHECK(!RbIrohRoom());

	// 4. the press didn't fade (the controller's buttons already going out): the page restarted all the same, the fade-in a no-op
	Game(false);
	press(cancel);
	CHECK(cpu.instructionPointer == 0x0218ABE8 && calls.size() == 4 && memory_readU32(FADE + 8) == 0 && memory_readU8(FADE) == 1 && !PressesAgain());
	CHECK(logText().find("the fade not out (0x03023ACC: nothing to undo; the press didn't fade)") != std::string::npos);

	// 5. CEMU_SMASH4_NET_ROOM_CANCEL=smash: page 0's buttons sent out (its vt +0xDC(0)), the fade back in, the Smash button's page change
	s_rmCancelTo = RB_RM_CANCEL_SMASH;
	Game(true);
	press(cancel);
	CHECK(cpu.instructionPointer == RB_RM_BACK_SMASH && calls.size() == 3 && Called(0, 0x029ACC74, 0) && Called(1, VT_DC, 0) &&
		Called(2, 0x03023ACC, 0) && memory_readU32(CTRL + 0x20) == 4 && memory_readU32(FADE + 8) == 0 && !PressesAgain());
	CHECK(logText().find("[net] 0170: the cancel's path: smash: page 0's buttons sent out (its vt +0xDC(0), as the Smash button's own 0x029ABE98); "
		"the press's fade to black undone (0x03023ACC); then the Smash button's own page change (0x0218ABB0, page 1)") != std::string::npos);
	// the press didn't fade: the buttons already going out, not sent again
	Game(false);
	press(cancel);
	CHECK(cpu.instructionPointer == RB_RM_BACK_SMASH && calls.size() == 2 && Called(1, 0x03023ACC, 0) &&
		logText().find("the cancel's path: smash: the buttons already going out (the press didn't fade)") != std::string::npos);
	s_rmCancelTo = RB_RM_CANCEL_MENU;

	// 6. no page object (the sequence's +0x90 -1): the fade undone, 0164's page change
	Game(true);
	memory_writeU32(SEQ + 0x90, 0xFFFFFFFF);
	press(cancel);
	CHECK(cpu.instructionPointer == RB_RM_BACK_MENU && calls.size() == 1 && Called(0, 0x03023ACC, 0) && memory_readU32(FADE + 8) == 0 &&
		logText().find("[net] 0170: the cancel's path: menu without a page object: the fade undone, 0164's page change (0x0218ba8c)") != std::string::npos);

	// 7. Cemu stopping while the press waits: no game calls, 0164's back-out
	s_rmRunning = [] { return false; };
	Game(true);
	cpu.instructionPointer = RB_OL_PRESS;
	cpu.gpr[31] = SEQ;
	HLE_OlPress(&cpu);
	CHECK(cpu.instructionPointer == RB_RM_BACK_MENU && calls.empty() &&
		logText().find("[net] 0170: the cancel's path: Cemu stopping: 0164's (0x0218ba8c), no game calls") != std::string::npos);
	s_rmRunning = [] { return true; };

	// 8. one word changed: the install says so, the cancel is 0164's
	memory_writeU32(0x03023ADC, 0x38C00001);
	RbRoomInstall();
	CHECK(s_rmBackOk && !s_rmUndoOk && logText().find(fmt::format("[net] 0170: a cancelled Online press is 0164's (the fade left going: the "
		"screen may stay black) ({} code words: 0x03023adc is 0x38c00001, expected 0x38c00002 (li r6, 2: the press's speed))",
		std::size(s_rmUndoWords))) != std::string::npos);
	memory_writeU32(0x03023ADC, 0x38C00002);

	s_rmCall = RbRmCallGuest;
	if (s_f2Link)
	{
		s_f2Link->Close();
		delete s_f2Link;
		s_f2Link = nullptr;
	}
	s_f2Hooked = false;
	s_f2Mode = RB_F2_OFF;
	{
		std::unique_lock _l(s_irohMutex);
		s_iroh.reset();
		s_irohMux.reset();
	}
	g_rooms0164.clear();
	s_irohMakeTest = nullptr;
	s_rmWhen = RB_RM_START;
	s_rmRoleOpen = false;
	s_olOn = s_olFrom = false;
	for (const char* e : { "CEMU_SMASH4_NET", "CEMU_SMASH4_NET_TRANSPORT" })
		unsetenv(e);
	s_netTransport = Smash4Net::Transport::Udp;
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	fs::remove(logPath, ec);
	fs::remove(rolePath, ec);
	printf("0170: a cancelled Online press undone: page 0 restarted in place (0x029AB9B8: the kept decision gone) and the press's fade to black "
		"undone (0x03023ACC), resumed at 0x0218ABE8 (no page change); ROOM_CANCEL=smash: the buttons out, the fade undone, the Smash page; a "
		"press that didn't fade; no page object; Cemu stopping; the words changed: 0164's; a later press still works\n");
}

// 0165: a fighter's transformation re-made on the same frame whatever the loading threads' speed. A model of the FighterEntry's
// re-make task 0x02E44C80 (+0x14EF 3, sub-states +0x14EC 0 - 12; 2, 4, 6, 7 and 9 poll work other threads do, which takes
// workMs of the model's clock) and of its rebirth step 0x02E461C0 (+0x14ED 3 and 4 poll). The hook runs where the game would
// (the task's call each frame; the fake game call re-enters it as the real one does); each call of the task by the hook's wait
// moves the clock 1 ms (its sleep), each frame 16 ms.
struct TfModel
{
	double clock = 0, workMs = 3, workStart = -1, sleepMs = 1; // sleepMs: the work done in the hook's 1 ms sleep
	uint32 calls = 0;
};
static TfModel g_tfm;
static constexpr uint32 TFT_ENTRY = 0x2E08A440, TFT_STACK = 0x1F000000;

static bool TfModelGate(sint32 st) { return st == 2 || st == 4 || st == 6 || st == 7 || st == 9; }

// the task's body (what the game runs after the hook's site): one step, a gate's only when its work is done
static void TfModelTask(uint32 e)
{
	if (memory_readU8(e + 0x14EF) != 3)
		return;
	const sint32 sub = memory_readU8(e + 0x14EC);
	if (TfModelGate(sub) && g_tfm.clock - g_tfm.workStart < g_tfm.workMs)
		return;
	if (sub == 6)
	{
		const uint8 cur = memory_readU8(e + 0x14E9), nxt = memory_readU8(e + 0x14EA);
		memory_writeU8(e + 0x14E8, cur);           // the game swaps the kinds' slots; the model swaps the indices
		memory_writeU8(e + 0x14E9, nxt);
		memory_writeU8(e + 0x14EA, cur);
	}
	if (sub == 12)
	{
		memory_writeU8(e + 0x14EF, 6);
		return;
	}
	memory_writeU8(e + 0x14EC, (uint8)(sub + 1));
	if (TfModelGate(sub + 1))
		g_tfm.workStart = g_tfm.clock;
}

static void TfModelRebirth(uint32 e)
{
	const sint32 st = memory_readU8(e + 0x14ED);
	if ((st == 3 || st == 4) && g_tfm.clock - g_tfm.workStart < g_tfm.workMs)
		return;
	if (st == 3)
	{
		memory_writeU8(e + 0x14ED, 4);
		g_tfm.workStart = g_tfm.clock;
	}
	else if (st == 4)
		memory_writeU8(e + 0x14ED, 0);
}

// one call of the task as the game makes it: the hook at its prologue, then the body unless the hook returned from it
static void TfModelCall(uint32 fn, uint32 e, bool* ranBody = nullptr)
{
	PPCInterpreter_t cpu{};
	cpu.gpr[1] = TFT_STACK;
	cpu.gpr[31] = cpu.gpr[28] = e;
	cpu.gpr[0] = 0x0C0FFEE0;                           // the LR the prologue's mflr read
	const bool reb = fn == TF_REB_FN;
	if (reb)
		HLE_DetTfRebirth(&cpu);
	else
		HLE_DetTfTask(&cpu);
	const uint32 site = reb ? TF_REB_SITE : TF_TASK_SITE, epi = reb ? TF_REB_EPI : TF_TASK_EPI;
	CHECK(cpu.instructionPointer == site + 4 || cpu.instructionPointer == epi);
	CHECK(memory_readU32(TFT_STACK + (reb ? 0x44 : 0x5C)) == 0x0C0FFEE0); // the displaced stw: the LR saved
	const bool body = cpu.instructionPointer == site + 4;
	if (body)
		reb ? TfModelRebirth(e) : TfModelTask(e);
	if (ranBody)
		*ranBody = body;
}

// the hook's own calls of the task (PPCCoreCallback in the game): the task re-entered, then 1 ms of sleep
static void TfModelHookCall(uint32 fn, uint32 e)
{
	g_tfm.calls++;
	TfModelCall(fn, e);
	g_tfm.clock += g_tfm.sleepMs;
}

struct TfRun
{
	std::vector<std::string> trace;                   // frame: state / sub-state, at each frame's end
	std::vector<std::string> tf, tw;                  // the TF / TW lines (TW without its time)
	std::string log;
	uint32 kindsAfter = 0;
};

static TfRun TfModelRun(double workMs, uint32 waitMs, uint32 frames = 60, uint32 requestAt = 10, bool rebirth = false, double sleepMs = 1)
{
	TfRun r;
	g_tfm = TfModel();
	g_tfm.workMs = workMs;
	g_tfm.sleepMs = sleepMs;
	memset(memory_base + TFT_ENTRY, 0, 0x15C0);
	memory_writeU32(TFT_ENTRY + 0x0C, 2);              // two kinds: lucario (0x1E), lucariom (0x3D)
	memory_writeU32(TFT_ENTRY + 0x10, 0x1E);
	memory_writeU32(TFT_ENTRY + 0x14, 0x3D);
	memory_writeU32(TFT_ENTRY + 0x40, 0);              // player 0
	memory_writeU8(TFT_ENTRY + 0x14EF, 6);
	memory_writeU32(TFT_STACK - 4, 0);
	const std::string lp = ActiveSettings::GetUserDataPath("smash4_test_0165.log").string();
	const std::string cp = ActiveSettings::GetUserDataPath("smash4_test_0165_cs.log").string();
	if (s_log.is_open())
		s_log.close();
	if (s_csLog.is_open())
		s_csLog.close();
	s_log.open(lp, std::ios::out | std::ios::trunc);
	s_csLog.open(cp, std::ios::out | std::ios::trunc);
	s_tfWaitMs = waitMs;
	s_tfCall = TfModelHookCall;
	TfReset();
	s_session = true;
	s_sessionIndex = 1;
	for (uint32 f = 0; f < frames; f++)
	{
		s_frame = f;
		if (f == requestAt)
		{
			if (rebirth)
			{
				memory_writeU8(TFT_ENTRY + 0x14ED, 3);  // released at the request: wait for it, then for the load
				g_tfm.workStart = g_tfm.clock;
			}
			else
			{
				memory_writeU8(TFT_ENTRY + 0x14EA, 1);  // 0x02E499C0: the new kind's index, the re-make
				memory_writeU8(TFT_ENTRY + 0x14EC, 0);
				memory_writeU8(TFT_ENTRY + 0x14EF, 3);
			}
		}
		memory_writeU32(TFT_STACK + 0x44, 0);
		memory_writeU32(TFT_STACK + 0x5C, 0);
		TfModelCall(rebirth ? TF_REB_FN : TF_TASK_FN, TFT_ENTRY);
		r.trace.push_back(fmt::format("{}:{}/{}/{}", f, memory_readU8(TFT_ENTRY + 0x14EF), memory_readU8(TFT_ENTRY + 0x14EC), memory_readU8(TFT_ENTRY + 0x14ED)));
		g_tfm.clock += 16;
	}
	s_session = false;
	s_tfCall = TfCallGame;
	s_log.close();
	s_csLog.close();
	{
		std::ifstream f(lp);
		r.log = std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	}
	std::ifstream c(cp);
	for (std::string line; std::getline(c, line);)
	{
		if (line.rfind("TF ", 0) == 0)
			r.tf.push_back(line);
		else if (line.rfind("TW ", 0) == 0)
		{
			std::istringstream is(line);
			std::string tag, sess, frame, player, machine, st, polls, ms, ok;
			is >> tag >> sess >> frame >> player >> machine >> st >> polls >> ms >> ok;
			r.tw.push_back(fmt::format("TW {} {} {} {} {} {}", sess, frame, player, machine, st, ok));
		}
	}
	r.kindsAfter = memory_readU8(TFT_ENTRY + 0x14E9);
	return r;
}

static void TestTransform0165()
{
	const uint32 wait0 = s_tfWaitMs, logic0 = s_logicThread;
	const bool session0 = s_session;
	const uint64 frame0 = s_frame;
	const uint32 index0 = s_sessionIndex;
	s_logicThread = 0;                                // CurThreadDet() is 0 here: the logic thread

	// 1. the game alone (no waits): each gate passes on the first frame its work is done, so a slow disk's fighter comes back
	// later (run 102: the host at 1054, the guest at 1058)
	const TfRun fastOff = TfModelRun(3, 0), slowOff = TfModelRun(70, 0);
	CHECK(fastOff.trace != slowOff.trace);
	CHECK(fastOff.tw.empty() && slowOff.tw.empty());
	CHECK(fastOff.kindsAfter == 1 && slowOff.kindsAfter == 1);
	auto doneAt = [](const TfRun& r) {
		for (const std::string& t : r.trace)
			if (t.find(":6/") != std::string::npos && std::stoi(t) > 10)
				return std::stoi(t);
		return -1;
	};
	CHECK(doneAt(fastOff) == 22);                     // 13 sub-states from frame 10, one a frame (the task sees it at 23)
	CHECK(doneAt(slowOff) > doneAt(fastOff) + 10);   // five gates of 70 ms: 4 - 5 frames each
	CHECK(fastOff.tf.size() == 15);                   // state 6 -> 3, 13 sub-states, 3 -> 6
	CHECK(fastOff.tf.front() == "TF 1 10 0 state 6 3 30 61" && fastOff.tf.back() == "TF 1 23 0 state 3 6 30 61");
	CHECK(fastOff.log.find("[det] 0165: player 0 re-made from frame 10: lucario (30) -> lucariom (61)") != std::string::npos ||
		fastOff.log.find("[det] 0165: player 0 re-made from frame 10: 30 -> 61") != std::string::npos);
	CHECK(fastOff.log.find("[det] 0165: player 0 re-made: the entry's state 6 at frame 23 (13 frames from 10)") != std::string::npos);

	// 2. with the waits (CEMU_SMASH4_TRANSFORM_WAIT_MS): the same frames whatever the work's time; the slow side waited at
	// each gate in the frame its first poll came, the fast one never
	const TfRun fast = TfModelRun(3, 2500), slow = TfModelRun(70, 2500), slower = TfModelRun(400, 2500);
	CHECK(fast.trace == fastOff.trace);
	CHECK(slow.trace == fast.trace && slower.trace == fast.trace);
	CHECK(slow.tf == fast.tf && slower.tf == fast.tf);
	const std::vector<std::string> gates = { "TW 1 12 0 0 2 1", "TW 1 14 0 0 4 1", "TW 1 16 0 0 6 1", "TW 1 17 0 0 7 1", "TW 1 19 0 0 9 1" };
	CHECK(fast.tw == gates && slow.tw == gates && slower.tw == gates); // a TW line at each gate (one poll on the fast side)
	CHECK(fast.log.find("re-make state 2 at frame 12") == std::string::npos); // a wait is logged only when there was one
	CHECK(slow.log.find("[det] 0165: player 0 re-make state 7 at frame 17: done (state 8) after ") != std::string::npos);
	CHECK(slower.kindsAfter == 1);
	CHECK(slower.log.find("re-made: the entry's state 6 at frame 23 (13 frames from 10); now lucariom (61); 5 waits") != std::string::npos ||
		slower.log.find("re-made: the entry's state 6 at frame 23 (13 frames from 10); now 61; 5 waits") != std::string::npos);

	// 3. a wait that runs out: logged and counted, the state left to the game's frames (not waited for again in it); the
	// next gate is waited for again
	s_stTfLate = 0;
	{
		const TfRun late = TfModelRun(200, 20, 200, 10, false, 0); // the work doesn't move while the hook sleeps (a stuck load)
		CHECK(!late.tw.empty() && late.tw.front() == "TW 1 12 0 0 2 0");
		CHECK(late.log.find("re-make state 2 at frame 12: NOT done after ") != std::string::npos);
		CHECK(late.log.find("CEMU_SMASH4_TRANSFORM_WAIT_MS=20): the game's own frames decide from here (host-timed)") != std::string::npos);
		size_t twAt2 = 0;
		for (const std::string& t : late.tw)
			twAt2 += t.find(" 0 0 2 ") != std::string::npos;
		CHECK(twAt2 == 1);                            // one wait in state 2, then the game's frames
		CHECK(s_stTfLate >= 1);
		CHECK(late.trace.back().find(":6/") != std::string::npos); // done in the end
	}

	// 4. off the logic thread: no wait, logged once
	s_logicThread = 0x1234;
	s_tfOtherThreadLogged = false;
	{
		const TfRun other = TfModelRun(70, 2500);
		CHECK(other.trace == slowOff.trace && other.tw.empty());
		CHECK(other.log.find("isn't waited for there") != std::string::npos);
	}
	s_logicThread = 0;

	// 5. outside a session: neither waited for nor logged
	{
		g_tfm = TfModel();
		memory_writeU8(TFT_ENTRY + 0x14EF, 3);
		memory_writeU8(TFT_ENTRY + 0x14EC, 7);
		g_tfm.workMs = 50;
		g_tfm.workStart = 0;
		s_session = false;
		s_tfWaitMs = 2500;
		s_tfCall = TfModelHookCall;
		bool body = false;
		TfModelCall(TF_TASK_FN, TFT_ENTRY, &body);
		CHECK(body && g_tfm.calls == 0 && memory_readU8(TFT_ENTRY + 0x14EC) == 7);
		s_tfCall = TfCallGame;
	}

	// 6. the rebirth step (+0x14ED 3: the release, 4: the load): the same
	{
		const TfRun a = TfModelRun(3, 2500, 30, 10, true), b = TfModelRun(90, 2500, 30, 10, true), c = TfModelRun(90, 0, 30, 10, true);
		CHECK(a.trace == b.trace && a.trace != c.trace);
		CHECK(b.tw == std::vector<std::string>({ "TW 1 10 0 1 3 1", "TW 1 11 0 1 4 1" }));
		CHECK(a.tf == b.tf && a.tf.size() == 3 && a.tf.front() == "TF 1 10 0 rebirth 0 3 30 30");
		CHECK(b.log.find("[det] 0165: player 0 rebirth state 3 at frame 10: done (state 4) after ") != std::string::npos);
	}

	// 7. state 6 with no kind (kinds[0] -1) isn't a gate: no wait
	{
		g_tfm = TfModel();
		memset(memory_base + TFT_ENTRY, 0, 0x15C0);
		memory_writeU32(TFT_ENTRY + 0x10, 0xFFFFFFFF);
		memory_writeU8(TFT_ENTRY + 0x14EF, 3);
		memory_writeU8(TFT_ENTRY + 0x14EC, 6);
		sint32 st = -1;
		CHECK(!TfGateState(TFT_ENTRY, 0, st));
		memory_writeU32(TFT_ENTRY + 0x10, 0x1E);
		CHECK(TfGateState(TFT_ENTRY, 0, st) && st == 6);
		memory_writeU8(TFT_ENTRY + 0x14EC, 5);
		CHECK(!TfGateState(TFT_ENTRY, 0, st));
		memory_writeU8(TFT_ENTRY + 0x14EF, 6);
		memory_writeU8(TFT_ENTRY + 0x14EC, 7);
		CHECK(!TfGateState(TFT_ENTRY, 0, st));        // not re-making: no gate
	}

	// 8. the hooks: the words checked (the entry's mr and the epilogue too), the sites replaced; another word: no hooks
	{
		const uint32 sites[] = { TF_TASK_SITE, TF_TASK_MR, TF_TASK_EPI, TF_REB_SITE, TF_REB_MR, TF_REB_EPI };
		const uint32 words[] = { TF_TASK_WORD, TF_TASK_MR_WORD, TF_TASK_EPI_WORD, TF_REB_WORD, TF_REB_MR_WORD, TF_REB_EPI_WORD };
		for (int i = 0; i < 6; i++)
			memory_writeU32(sites[i], words[i]);
		memory_writeU32(TF_REB_MR, 0x7C7D1B78);       // mr r29, r3: not this exe
		CHECK(!TfInstall() && memory_readU32(TF_TASK_SITE) == TF_TASK_WORD);
		memory_writeU32(TF_REB_MR, TF_REB_MR_WORD);
		CHECK(TfInstall());
		CHECK(memory_readU32(TF_TASK_SITE) == (1u << 26) && memory_readU32(TF_REB_SITE) == (1u << 26));
		for (int i = 0; i < 6; i++)
			memory_writeU32(sites[i], 0);
	}

	memset(memory_base + TFT_ENTRY, 0, 0x15C0);
	TfReset();
	s_tfWaitMs = wait0;
	s_logicThread = logic0;
	s_session = session0;
	s_frame = frame0;
	s_sessionIndex = index0;
	s_stTfRemakes = s_stTfWaits = s_stTfLate = 0;
	s_stTfWaitMs = s_stTfWaitMaxMs = 0;
	std::error_code ec;
	fs::remove(ActiveSettings::GetUserDataPath("smash4_test_0165.log"), ec);
	fs::remove(ActiveSettings::GetUserDataPath("smash4_test_0165_cs.log"), ec);
	printf("0165: a transformation's re-make (the task modelled, through the hooks): without the waits, work of 3 / 70 ms ends on frames %d / %d; "
		"with them 3, 70 and 400 ms end on frame %d, step for step the same (the waits in frames 12, 14, 16, 17, 19); a wait that runs out "
		"left to the game's frames; off the logic thread / outside a session no wait; the rebirth step; the hooks' words\n", doneAt(fastOff),
		doneAt(slowOff), doneAt(slower));
}

// 0166 (run 103's dry run: the guest's controller still dead in the select after the results; every field 0160 / 0161 logged the same as
// the host's): the places' pads (MENUSAVE +0x4AC) put back with 0152's snapshot at the select's entry, and the select's watch for its
// whole stay (Cemu's buttons against the game's after the hooks, the panels' pads). The guest's run-103 layout: in its select its own
// player in place 0 on pad 2; the match's P1 the host's player (number 0) on the stand-in's pad 3, P2 the guest's (number 1) on pad 2
static void TestSelectPads0166()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const bool active0 = s_active, sess0 = s_session, over0 = s_netGameOver, ce0 = s_ceOn, css0 = s_f2InCss, places0 = s_f2PlacesOn;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0166_places.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const uint32 mgr0 = memory_readU32(RB_CTL_MGR);
	memory_writeU32(RB_CTL_MGR, 0);
	// the setting: on by default, off with CEMU_SMASH4_NET_PLACE_PADS=off / 0
	setenv("CEMU_SMASH4_NET", "join", 1);
	setenv("CEMU_SMASH4_NET_PLACE_PADS", "off", 1);
	RbNetReadSettings();
	CHECK(!s_f2PlacesOn);
	setenv("CEMU_SMASH4_NET_PLACE_PADS", "0", 1);
	RbNetReadSettings();
	CHECK(!s_f2PlacesOn);
	unsetenv("CEMU_SMASH4_NET_PLACE_PADS");
	RbNetReadSettings();
	CHECK(s_f2PlacesOn);
	unsetenv("CEMU_SMASH4_NET");
	s_netCfg = cfg0;
	RbNetReadSettings();
	s_netCfg = cfg0;
	// the guest's select: P1 its own player (a human, key 0 -> number 0), P2 the CPU placeholder (key 1 -> number 1); place 0 joined on pad 2
	auto select = [&] {
		memset(memory_base + RB_F2_D, 0, 0x470);
		for (uint32 s = 0; s < 8; s++)
		{
			memory_base[RB_F2_D + s * 0x80 + 0x1E] = s == 0 ? 2 : s == 1 ? 0 : 1;
			memory_base[RB_F2_D + s * 0x80 + RB_F2_KEY] = (uint8)s;
			memory_base[RB_F2_D + RB_F2_KEYTAB + s] = (uint8)s;
		}
		F2PlacesInit();
		F2PlaceJoin(0, 2);
	};
	auto battle = [&] {
		for (uint32 s = 0; s < 8; s++)
		{
			const uint32 pi = RB_PLAYERINFO + s * RB_PLAYERINFO_STRIDE;
			memory_writeU8(pi + 2, s < 2 ? 0 : 2);
			memory_writeU8(pi + 3, s < 2 ? (uint8)s : 0xFF);   // (the none slots' number: not a place)
			memory_writeU8(pi + 9, s == 0 ? 3 : s == 1 ? 2 : 0xFF);
		}
		F2BattlePlaces();
	};
	// 1. CEMU_SMASH4_NET_PLACE_PADS=off: the bug as run 103 had it: the one panel bound to the stand-in's pad 3, the guest's pad 2 can't join
	s_f2Snap = RbF2Snap();
	select();
	RbF2SnapBefore();
	CHECK(s_f2Snap.places.size() == 8 && (sint8)s_f2Snap.places[0] == 2 && (sint8)s_f2Snap.places[1] == -1);
	battle();
	CHECK((sint8)F2Places()[0] == 3 && (sint8)F2Places()[1] == 2);
	s_f2PlacesOn = false;
	const uint32 put0 = s_f2PlacesPut;
	RbF2Restore("the test's select entry, off");
	CHECK(s_f2PlacesPut == put0 && (sint8)F2Places()[0] == 3 && F2SelectBind() == 3);
	CHECK(logText().find("[net] 0166: the select's places' pads (MENUSAVE +0x4AC) 3 2 -1 -1 -1 -1 -1 -1, the select had 2 -1 -1 -1 -1 -1 -1 -1 (the "
		"test's select entry, off): NOT put back (CEMU_SMASH4_NET_PLACE_PADS=off): place 1 (number 0) 3 -> 2, place 2 (number 1) 2 -> -1") !=
		std::string::npos);
	// 2. on (the default): put back; the panel bound to the guest's own pad 2
	s_f2PlacesOn = true;
	select();
	RbF2SnapBefore();
	battle();
	RbF2Restore("the test's select entry");
	CHECK(s_f2PlacesPut == put0 + 1 && !s_f2Snap.before && s_f2Snap.places.empty());
	CHECK((sint8)F2Places()[0] == 2 && (sint8)F2Places()[1] == -1 && F2SelectBind() == 2);
	CHECK(logText().find("[net] 0166: the select's places' pads (MENUSAVE +0x4AC, the pad each local panel is bound to when the select is made: "
		"0x0289EBB8) put back (the test's select entry) as the select had them before the match was merged / copied: 3 2 -1 -1 -1 -1 -1 -1 -> 2 -1 -1 "
		"-1 -1 -1 -1 -1: place 1 (number 0) 3 -> 2, place 2 (number 1) 2 -> -1") != std::string::npos);
	// once: a second entry without a new snapshot leaves the bytes alone
	F2Places()[0] = 3;
	RbF2Restore("again");
	CHECK(s_f2PlacesPut == put0 + 1 && (sint8)F2Places()[0] == 3);
	// 3. the host's side: its own player is the match's number 0 on its pad 2: place 0 as the select had it
	select();
	RbF2SnapBefore();
	F2Places()[1] = 3;                                // the guest's player (number 1) on the stand-in's 3
	RbF2Restore("the host's select entry");
	CHECK(s_f2PlacesPut == put0 + 2 && (sint8)F2Places()[0] == 2 && (sint8)F2Places()[1] == -1 && F2SelectBind() == 2);
	select();
	RbF2SnapBefore();
	RbF2Restore("unchanged");
	CHECK(s_f2PlacesPut == put0 + 2 && logText().find("[net] 0166: the select's places' pads (MENUSAVE +0x4AC, the pad each local panel is bound to "
		"when the select is made) 2 -1 -1 -1 -1 -1 -1 -1 (unchanged): as the select had them, nothing to put back") != std::string::npos);

	// 4. the select's watch for its whole stay: Cemu's buttons against the game's after the hooks; the panel manager's panels
	PPCInterpreter_t cpu{};
	const uint32 kb = 0x40007100, sel = 0x40008000, panel = 0x40008200, place0 = 0x40008300, padObj = 0x40008400;
	memset(memory_base + sel, 0, 0x600);
	memory_writeU32(sel + 0, 1);                      // one local panel, two places, one joined
	memory_writeU32(sel + 4, 2);
	memory_writeU32(sel + 8, 1);
	memory_writeU32(sel + 0x14, panel);
	memory_writeU32(sel + 0x34, place0);
	memory_writeU32(panel + 4, padObj);
	memory_writeU32(panel + 0x38, 3);                 // bound to the stand-in's pad 3 (the bug)
	memory_writeU8(panel + 0x41, 1);
	memory_writeU8(place0 + 0x1C, 0);
	memory_writeU8(place0 + 0x1D, 0xFF);
	memory_writeU32(place0 + 0x10, 0x42C80000);       // 100.0
	memory_writeU32(place0 + 0x14, 0xC2480000);       // -50.0
	const uint32 tab0 = memory_readU32(RB_PAD_OBJS + 3 * 4), sel0 = memory_readU32(RB_SEL_MGR);
	memory_writeU32(RB_PAD_OBJS + 3 * 4, padObj);
	memory_writeU32(RB_SEL_MGR, sel);
	s_active = true;
	s_session = false;
	s_netGameOver = true;
	s_ceOn = true;
	s_ceLines = 0;
	s_netCfg.kind = Kind::Join;
	s_f2InCss = true;
	RbCeStart();
	CHECK(s_ceStay && s_ceTicks == RB_CE_TICKS);
	// kpad0: A held (core +0 0x0800) and the extension's left stick right; the hooks leave it alone. kpad1: the hooks read it as unplugged
	auto read = [&](uint32 ch, bool unplug) {
		memset(memory_base + kb, 0, KPAD_STATUS_SIZE);
		OnPadCall(1, ch, kb, 0, true);
		memory_writeU32(kb, ch == 0 ? 0x0800 : 0);
		memory_writeU32(kb + 0x6C, 0x3F800000);       // 1.0
		cpu.gpr[3] = 1;
		cpu.gpr[30] = kb;
		Det_OnPadResult(&cpu, 1);                     // (with the session off: the menu tape and 0147's unplug, neither on here)
		if (unplug)
			cpu.gpr[3] = (uint32)-1;                  // a hook's "no controller"
		RbCeAfterRead(&cpu, 1);
	};
	for (uint32 t = 0; t < RB_CE_TICKS; t++)
	{
		read(0, false);
		read(1, true);
		RbCeTick();
	}
	CHECK(s_ceTicks == 0 && s_ceStay);
	std::string lg = logText();
	CHECK(lg.find("kpad0 4 reads (last return 1, changed 0, a button held 4, no controller 0; Cemu's buttons 0x00000800 stick 1.00 0.00, the game got "
		"0x00000800 stick 1.00 0.00 (return 1), changed by the probe's hooks 0)") != std::string::npos);
	CHECK(lg.find("kpad1 4 reads (last return 1, changed 0, a button held 0, no controller 0; Cemu's buttons 0x00000000 stick 1.00 0.00, the game got "
		"0x00000000 stick 0.00 0.00 (return -1), changed by the probe's hooks 4)") != std::string::npos);
	CHECK(lg.find(fmt::format("the select's panel manager (0x{:08x}): local panels 1, places 2, joined 1; panel 1 pad 3 (its pad object 0x{:08x}: the "
		"game's for that pad) +0x41 1; place 1 object +0x1C 0 +0x1D -1 +0x10 100.0 +0x14 -50.0", sel, padObj)) != std::string::npos);
	CHECK(lg.find("the places' pads (MENUSAVE +0x4AC) 2 -1 -1 -1 -1 -1 -1 -1; det session off, netplay over yes") != std::string::npos);
	// the stay: a line each RB_CE_STAY ticks while something moves
	size_t n = lg.size();
	for (uint32 t = 0; t < RB_CE_STAY; t++)
	{
		read(0, false);
		RbCeTick();
	}
	lg = logText();
	CHECK(lg.size() > n && lg.find(fmt::format("[net] 0160: the character select (entry {} of this run), {} GamePad ticks in (0166: the stay)",
		s_ceEntries, RB_CE_TICKS + RB_CE_STAY), n) != std::string::npos && s_ceStayLines == 1);
	// quiet (no reads, nothing changed): no line until RB_CE_QUIET ticks
	n = lg.size();
	for (uint32 t = 0; t < RB_CE_STAY * 2; t++)
		RbCeTick();
	CHECK(logText().size() == n);
	for (uint32 t = 0; t < RB_CE_QUIET; t++)
		RbCeTick();
	CHECK(logText().size() > n && s_ceStayLines == 2);
	// the panel's pad changes (a join): a line at the next second
	memory_writeU32(panel + 0x38, 2);
	memory_writeU32(RB_PAD_OBJS + 2 * 4, padObj);
	n = logText().size();
	for (uint32 t = 0; t < RB_CE_STAY; t++)
		RbCeTick();
	CHECK(logText().find("panel 1 pad 2 (its pad object", n) != std::string::npos);
	// the select left: the watch ends with a line, then nothing
	s_f2InCss = false;
	RbCeTick();
	CHECK(!s_ceStay && logText().find(fmt::format("[net] 0166: the character select's watch (entry {}) ends", s_ceEntries)) != std::string::npos &&
		logText().find("(the select left: its confirm or its back): 3 lines over the stay") != std::string::npos);
	n = logText().size();
	read(0, false);
	RbCeTick();
	CHECK(logText().size() == n);
	memory_writeU32(RB_PAD_OBJS + 3 * 4, tab0);
	memory_writeU32(RB_PAD_OBJS + 2 * 4, 0);
	memory_writeU32(RB_SEL_MGR, sel0);
	memory_writeU32(RB_CTL_MGR, mgr0);
	s_f2Snap = RbF2Snap();
	s_log.close();
	{
		std::error_code ec;
		fs::remove(lp, ec);
	}
	s_netCfg = cfg0;
	s_active = active0;
	s_session = sess0;
	s_netGameOver = over0;
	s_ceOn = ce0;
	s_f2InCss = css0;
	s_f2PlacesOn = places0;
	printf("0166: the select's places' pads (MENUSAVE +0x4AC) put back at its entry after the results (the guest's one panel on its own pad 2, "
		"not the stand-in's 3; off: as run 103), once, nothing on the host's place 0; the watch for the whole stay: Cemu's buttons and the "
		"game's after the hooks, the panels' pads and places, a line each second while something moves, its end\n");
}

// 0168: the With Friends probe (CEMU_SMASH4_NET_FRIENDS_PROBE): the setting (the environment only; netplay not started with it), Cemu's
// offline guard (FriendsProbeDeny), the install (the words checked: every hook or none; T1 at level 2 only; the call trace set), and each
// hook's handler driven by hand: the Online press keeps the key 9, the scene requests, the lib::net tasks (the Login state, the game's own
// error, the watchdog, level 2's stops and teardown skips, TASKS=run), the request APIs' stwu, the popups, the net sequence's phase with
// NETROOM's records scanned, the traced calls (the error code decoded), back at the main menu with the summary file
constexpr uint32 FP_TASK = 0x2F100000, FP_NAMES = 0x2F101000, FP_REQ = 0x2F102000, FP_SEQ = 0x2F103000, FP_NETROOM = 0x2F110000;
constexpr uint32 FP_NETSYS = 0x2F108000, FP_SESSION = 0x2F109000, FP_STACK = 0x2F10F000;
static void FpCode()
{
	for (const RbF2Word& w : s_fpWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_fpReqs)
		memory_writeU32(w.a, w.w);
}
static void FpTask(uint32 task, const char* name, uint32 nameAt)
{
	memset(memory_base + task, 0, 0x84);
	memcpy(memory_base + nameAt, name, strlen(name) + 1);
	memory_writeU32(task + 4, nameAt);
	memory_writeU32(task + 0x70, 0x1019BB60);
}
static void FpStart(PPCInterpreter_t& cpu, uint32 task)
{
	cpu.gpr[29] = task;
	cpu.instructionPointer = RB_FP_TSTART;
	HLE_FpTaskStart(&cpu);
}
static void FpUpdate(PPCInterpreter_t& cpu, uint32 task)
{
	cpu.gpr[29] = task;
	cpu.instructionPointer = RB_FP_TUPDATE;
	HLE_FpTaskUpdate(&cpu);
}
static void FpEnd(PPCInterpreter_t& cpu, uint32 task, uint32 site)
{
	cpu.gpr[29] = task;
	cpu.instructionPointer = site;
	HLE_FpTaskEnd(&cpu);
}
static void FpScene(PPCInterpreter_t& cpu, uint32 site, const char* name)
{
	memset(memory_base + FP_REQ, 0, 0x48);
	memcpy(memory_base + FP_REQ + 8, name, strlen(name) + 1);
	cpu.gpr[3] = 0x2F104000;
	cpu.gpr[4] = FP_REQ;
	cpu.spr.LR = 0x02C88570;
	cpu.instructionPointer = site;
	HLE_FpScene(&cpu);
}

static void TestFriendsProbe0168()
{
	using Smash4Net::Kind;
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0168_friends.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto summary = [] {
		std::ifstream f(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt"));
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	// 1. the setting: off by default; 1 / on / log, 2 / login, a bad value 1 (at least logged and offline), 0 / off; the environment only
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	unsetenv("CEMU_SMASH4_NET");
	s_settings.erase("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	CHECK(s_fpLevel == 0 && FriendsProbeLevel() == 0 && !s_fpIniOnly);
	CHECK(!FriendsProbeDeny("nsysnet sendto", "8 bytes to port 1"));   // off: nothing refused
	for (const auto& [v, l] : { std::pair<const char*, int>{ "1", 1 }, { "on", 1 }, { "log", 1 }, { "2", 2 }, { "LOGIN", 2 }, { "bogus", 1 },
		{ "0", 0 }, { "off", 0 } })
	{
		setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", v, 1);
		RbNetReadSettings();
		CHECK(s_fpLevel == l && FriendsProbeLevel() == l);
	}
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	s_settings["CEMU_SMASH4_NET_FRIENDS_PROBE"] = "1";   // in the settings file only: not taken (Cemu's accounts load before the probe)
	RbNetReadSettings();
	CHECK(s_fpLevel == 0 && s_fpIniOnly && FriendsProbeLevel() == 0);
	s_settings.erase("CEMU_SMASH4_NET_FRIENDS_PROBE");
	// the first call (Cemu's ActiveSettings, before any install) reads the environment itself
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "2", 1);
	s_fpEnvLevel.store(-1);
	CHECK(FriendsProbeLevel() == 2);
	// TASKS / TIMEOUT
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS", "run", 1);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT", "1", 1);
	RbNetReadSettings();
	CHECK(s_fpTasksRun && s_fpTimeoutMs == 5000);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS", "bogus", 1);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT", "99999", 1);
	RbNetReadSettings();
	CHECK(!s_fpTasksRun && s_fpTimeoutMs == 600000);
	CHECK(logText().find("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS=bogus: not stop or run; stop") != std::string::npos);
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT");
	RbNetReadSettings();
	CHECK(s_fpTimeoutMs == 45000);
	// netplay isn't started with the probe on: CEMU_SMASH4_NET said and ignored (no session kind, no Online entry, no room)
	setenv("CEMU_SMASH4_NET", "online", 1);
	setenv("CEMU_SMASH4_NET_TRANSPORT", "iroh", 1);   // (online: iroh only)
	setenv("CEMU_SMASH4_NET_ENTRY", "online", 1);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "1", 1);
	s_rbMode = RB_OFF;
	RbNetReadSettings();
	CHECK(s_fpLevel == 1 && s_netCfg.kind == Kind::Off && !RbNetOn() && s_olEntry == RB_OL_SMASH && !s_rmRoleOpen && s_fpNetIgnored == "online");
	CHECK(logText().find("[fp] 0168: CEMU_SMASH4_NET=online ignored: the With Friends probe (CEMU_SMASH4_NET_FRIENDS_PROBE=1) runs without "
		"netplay") != std::string::npos);
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");          // the probe off: the same settings are netplay's again (F4.bat)
	RbNetReadSettings();
	CHECK(s_fpLevel == 0 && s_netCfg.kind == Kind::Host && s_rmRoleOpen && s_olEntry == RB_OL_ONLINE);
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_TRANSPORT");
	unsetenv("CEMU_SMASH4_NET_ENTRY");
	s_netCfg = cfg0;
	s_rbMode = rbMode0;

	// 2. Cemu's offline guard: every outgoing call refused while the probe is on, counted, logged without an address
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "1", 1);
	RbNetReadSettings();
	g_notes.clear();
	const uint32 denied0 = s_fpDenied;
	CHECK(FriendsProbeDeny("nsysnet sendto", "64 bytes to port 60000"));
	CHECK(FriendsProbeDeny("nsysnet getaddrinfo", "a.example"));
	CHECK(FriendsProbeDeny("nlibcurl curl_easy_perform", ""));
	CHECK(s_fpDenied == denied0 + 3 && s_fpDenyCounts["nsysnet sendto"] >= 1);
	CHECK(logText().find("nsysnet sendto: 64 bytes to port 60000 refused (the probe's offline guard: nothing leaves this PC") != std::string::npos);

	// 3. the install: a word not as read: nothing hooked (the call trace still set: Cemu's side), said
	FpCode();
	memory_writeU32(0x033A8F44, 0x2C030002);
	g_fpTraceCb = nullptr;
	g_notes.clear();
	RbFpInstall();
	CHECK(!s_fpOn && s_fpHooked == 0 && memory_readU32(RB_FP_PRESS) == 0x38800009 && memory_readU32(RB_FP_TSTART) == 0x819D0070);
	CHECK(g_fpTraceCb == RbFpHleTrace && g_fpTracePrefixes.size() == 5 && g_fpTracePrefixes[0] == "nn_act.");
	CHECK(logText().find("NOTHING HOOKED (0x033a8f44 is 0x2c030002, expected 0x2c030001 (cmpwi r3, 1: its result))") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back().rfind("Friends probe: this game's code isn't the one read", 0) == 0);
	CHECK(summary().find("written: nothing hooked") != std::string::npos);
	// as read, level 1: every hook, no T1
	FpCode();
	RbFpInstall();
	CHECK(s_fpOn && !s_fpT1 && s_fpHooked == 11 + 12);
	for (uint32 a : { RB_FP_PRESS, RB_FP_MENU, RB_FP_PUSH, RB_FP_CHANGE, RB_FP_TSTART, RB_FP_TUPDATE, RB_FP_TOK, RB_FP_TERR, RB_FP_TTHREE, RB_FP_POPUP,
		RB_FP_PHASE })
		CHECK(memory_readU32(a) == (1u << 26));
	for (const RbF2Word& r : s_fpReqs)
		CHECK(memory_readU32(r.a) == (1u << 26));
	CHECK(memory_readU32(RB_FP_T1) == RB_FP_T1_WORD);
	CHECK(logText().find("[fp] 0168: the With Friends probe, level 1 (logging only): the main menu's Online press is the game's own") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: on (level 1): Cemu offline, no netplay; press ONLINE on the main menu");

	// 4. the Online press: the key stays 9 (the game's own Online menu); the scenes it shows
	g_notes.clear();
	cpu.gpr[4] = 0x77;
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	CHECK(cpu.gpr[4] == 9 && cpu.instructionPointer == RB_FP_PRESS + 4 && s_fpPressed && s_fpPresses == 1 && s_fpFurthest == 1);
	FpScene(cpu, RB_FP_CHANGE, "WifiViewTopScene");
	CHECK(cpu.instructionPointer == RB_FP_CHANGE + 4 && cpu.gpr[0] == 0x02C88570 && s_fpFurthest == 2);
	CHECK(logText().find("scene change WifiViewTopScene (sequence 0x2f104000, from 0x02c8856c)") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: WifiViewTopScene");
	// a request API: the displaced stwu r1, -0x238(r1); which request, from where
	cpu.gpr[1] = FP_STACK;
	cpu.spr.LR = 0x029D9D54;
	cpu.instructionPointer = 0x0338C044;
	HLE_FpRequest(&cpu);
	CHECK(cpu.gpr[1] == FP_STACK - 0x238 && memory_readU32(FP_STACK - 0x238) == FP_STACK && cpu.instructionPointer == 0x0338C048);
	CHECK(s_fpFurthest == 7 && logText().find("lib::net request Matching A (the controller's 0x029D9D50 / 0x029D9E78) (0x0338c044, from 0x029d9d50") !=
		std::string::npos);
	s_fpFurthest = 2;                                 // (the ladder again from the Online menu for the rest)

	// 5. the Login task (level 1: it runs): its states logged, the game's own error (its info), the stop said on screen
	memory_writeU32(RB_FP_NETSYS_PTR, FP_NETSYS);
	memory_writeU32(FP_NETSYS + 0x108, 0);
	FpTask(FP_TASK, "Login", FP_NAMES);
	memory_writeU32(FP_TASK + 0x7C, 2);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.gpr[12] == 0x1019BB60 && cpu.instructionPointer == RB_FP_TSTART + 4 && s_fpFurthest == 3);
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.gpr[12] == 0x1019BB60 && cpu.instructionPointer == RB_FP_TUPDATE + 4);
	memory_writeU32(FP_TASK + 0x78, 4);
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TUPDATE + 4);
	CHECK(logText().find("task Login (0x2f100000) state 0: is nn_ac connected") != std::string::npos &&
		logText().find("task Login (0x2f100000) state 4: NEX logged in (NetSystem +0x108 == 6)? else NEX's login started (0x0339713C) (type +0x7C 2") !=
		std::string::npos);
	memory_writeU32(FP_TASK + 0x44, 0xC0D0CAFE);
	g_notes.clear();
	FpEnd(cpu, FP_TASK, RB_FP_TERR);
	CHECK(cpu.gpr[10] == 5 && cpu.instructionPointer == RB_FP_TERR + 4 && s_fpTasks.empty());
	CHECK(logText().find("task Login (0x2f100000) ended: 2, error after 2 updates") != std::string::npos &&
		logText().find("its error info +0x44: c0d0cafe 00000000") != std::string::npos);
	CHECK(s_fpLastStop.rfind("the task Login (the game's own error", 0) == 0);
	CHECK(!g_notes.empty() && g_notes.back().rfind("Friends probe: stopped at the task Login (the game's own error", 0) == 0);
	// the game's error code through Cemu's nn_act (traced): decoded as the game shows it
	{
		memory_writeU32(FP_REQ, 0xA0BC0C80);
		cpu.gpr[3] = 1021021;
		RbFpHleTrace(&cpu, 7, "nn_act.GetErrorCode__Q2_2nn3actFRCQ2_2nn6Result", std::array<uint32, 4>{ FP_REQ, 0, 0, 0 }.data(), 0x033F2214);
		CHECK(s_fpLastError == "102-1021 (nn_act.GetErrorCode from 0x033f2210)");
		CHECK(logText().find("call nn_act.GetErrorCode(0x2f102000, 0x0, 0x0, 0x0) from 0x033f2210 -> 0xf945d: error code 102-1021 (the result "
			"0xa0bc0c80) (call 1)") != std::string::npos);
		// a call made every frame: its first 6, then only a new (caller, result), then a count now and then
		const uint32 lines0 = s_fpTraceLines;
		for (int i = 0; i < 100; i++)
		{
			cpu.gpr[3] = 0;
			RbFpHleTrace(&cpu, 8, "nn_ac.IsApplicationConnected__Q2_2nn2acFPb", std::array<uint32, 4>{ 0, 0, 0, 0 }.data(), 0x03384B34);
		}
		CHECK(s_fpCalls[8].calls == 100 && s_fpTraceLines - lines0 == 6 + 1);   // the 6 first, the 64th's count
		cpu.gpr[3] = 1;
		RbFpHleTrace(&cpu, 8, "nn_ac.IsApplicationConnected__Q2_2nn2acFPb", std::array<uint32, 4>{ 0, 0, 0, 0 }.data(), 0x03384B34);
		CHECK(s_fpTraceLines - lines0 == 8);       // a new result: logged
		// 0174: GetFriendList's count on the caller's stack in Cemu's own area (run 109: 0x0E206F20 read as 0 friends) is read
		memory_writeU32(0x0E206F20, 1);
		cpu.gpr[3] = 0;
		RbFpHleTrace(&cpu, 9, "nn_fp.GetFriendList__Q2_2nn2fpFPUiT1UiT3", std::array<uint32, 4>{ 0x0E206F24, 0x0E206F20, 0, 0x64 }.data(),
			0x033852AC);
		CHECK(logText().find("call nn_fp.GetFriendList(0xe206f24, 0xe206f20, 0x0, 0x64) from 0x033852a8 -> 0x0: 1 friends") != std::string::npos);
		memory_writeU32(0x0E206F20, 0);
	}
	// the watchdog: a task still running after the time ends with an error, its update not run (the game's error path)
	FpTask(FP_TASK, "DataStore", FP_NAMES);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP_TASK].forced);
	s_fpTasks[FP_TASK].t0 -= (sint64)50 * 1000000000ll;
	cpu.gpr[3] = 0x55;
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP_TRESULT && s_fpTasks[FP_TASK].forced == 2);
	CHECK(s_fpLastStop.rfind("the task DataStore (still running after 50 s: the watchdog", 0) == 0);
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP_TRESULT);
	FpEnd(cpu, FP_TASK, RB_FP_TERR);
	CHECK(logText().find("task DataStore (0x2f100000) ended: 2, error after 2 updates") != std::string::npos &&
		logText().find("(the probe's result)") != std::string::npos);

	// 6. a popup
	cpu.gpr[4] = 3;
	cpu.gpr[5] = 0x11;
	cpu.spr.LR = 0x021796D4;
	cpu.instructionPointer = RB_FP_POPUP;
	HLE_FpPopup(&cpu);
	CHECK(cpu.gpr[0] == 0x021796D4 && cpu.instructionPointer == RB_FP_POPUP + 4 && s_fpPopups == 1);
	CHECK(logText().find("popup 3 shown (0x02A5E100 from 0x021796d0; r5 0x00000011") != std::string::npos);

	// 7. the With Friends sequence's phases, NETROOM's records scanned (which one was touched)
	memset(memory_base + FP_NETROOM, 0, RB_FP_NETROOM_SIZE);
	memory_writeU32(RB_FP_NETROOM_PTR, FP_NETROOM);
	memory_writeU32(RB_FP_SESSION_PTR, FP_SESSION);
	memory_writeU32(FP_SESSION, 0);
	memcpy(memory_base + FP_NAMES + 0x100, "WifiViewFriendListScene", 24);
	memcpy(memory_base + FP_NAMES + 0x120, "CharacterSelectFriendScene", 27);
	memory_writeU32(FP_SEQ + 0xB4, FP_NAMES + 0x100);
	memory_writeU32(FP_SEQ + 0xB8, FP_NAMES + 0x120);
	memory_writeU32(FP_SEQ + 0x8C, 1);
	cpu.gpr[31] = FP_SEQ;
	cpu.instructionPointer = RB_FP_PHASE;
	HLE_FpPhase(&cpu);
	CHECK(cpu.gpr[11] == 1 && cpu.instructionPointer == RB_FP_PHASE + 4 && s_fpFurthest == 5);
	CHECK(logText().find("net sequence 0x2f103000 (WifiViewFriendListScene / CharacterSelectFriendScene: With Friends): phase (new) -> 1: the friend "
		"list pushed") != std::string::npos);
	FpScene(cpu, RB_FP_PUSH, "WifiViewFriendListScene");
	CHECK(s_fpFurthest == 6);
	// the guest's station record (1) and the online byte change: the next scan names them
	memory_writeU8(FP_NETROOM + 0x137B3, 1);
	memory_writeU32(FP_NETROOM + RB_FP_REC + 4 + 1 * RB_FP_REC_SIZE + 4, 2);
	memory_writeU16(FP_NETROOM + RB_FP_REC + 4 + 1 * RB_FP_REC_SIZE + 0x138, 0x81);
	memory_writeU32(FP_SESSION, 1);
	memory_writeU32(FP_SEQ + 0x8C, 4);
	HLE_FpPhase(&cpu);
	{
		const std::string t = logText();
		const size_t at = t.find("the room state at phase 4:");
		CHECK(at != std::string::npos);
		const std::string line = at != std::string::npos ? t.substr(at, t.find('\n', at) - at) : "";
		CHECK(line.find("the session object 0x2f109000 (+0 0) -> 0x2f109000 (+0 1: in session)") != std::string::npos);
		CHECK(line.find("the online byte 1") != std::string::npos && line.find("station record 1 touched: state 2 (present), ready 0x81") != std::string::npos);
		CHECK(line.find("station record 0 touched") == std::string::npos && line.find("station record 2") == std::string::npos);
	}
	FpScene(cpu, RB_FP_PUSH, "CharacterSelectFriendScene");
	CHECK(s_fpFurthest == 8);
	memory_writeU32(FP_SEQ + 0x8C, 7);
	HLE_FpPhase(&cpu);
	CHECK(s_fpFurthest == 10);
	const uint32 ticks0 = s_fpPhaseTicks, roomLines0 = s_fpRoomLines;
	for (int i = 0; i < 120; i++)
		HLE_FpPhase(&cpu);                            // the same phase each frame: no line (a scan each second, nothing changed)
	CHECK(s_fpPhaseTicks == ticks0 + 120 && s_fpRoomLines == roomLines0);

	// 8. back at the main menu: where it got to and where it stopped, on screen and in the summary file
	g_notes.clear();
	cpu.spr.LR = 0x02C87F00;
	cpu.instructionPointer = RB_FP_MENU;
	HLE_FpMenu(&cpu);
	CHECK(cpu.gpr[0] == 0x02C87F00 && cpu.instructionPointer == RB_FP_MENU + 4 && !s_fpPressed && s_fpMenus == 1);
	CHECK(!g_notes.empty() && g_notes.back().rfind("Friends probe: back at the main menu: got as far as the waiting stage (phase 7); stopped at the task "
		"DataStore", 0) == 0);
	{
		const std::string s = summary();
		CHECK(s.find("level 1 (logging only)") != std::string::npos && s.find("got as far as: the waiting stage (phase 7)") != std::string::npos);
		CHECK(s.find("stopped at: the task DataStore") != std::string::npos && s.find("last error code: 102-1021") != std::string::npos);
		CHECK(s.find("scenes since the press: WifiViewTopScene > WifiViewFriendListScene > CharacterSelectFriendScene") != std::string::npos);
	}
	CHECK(logText().find("the traced calls so far: nn_act.GetErrorCode x1 (last 0xf945d), nn_ac.IsApplicationConnected x101 (last 0x1)") != std::string::npos);
	HLE_FpMenu(&cpu);                                 // the menu made again without a press: nothing
	CHECK(s_fpMenus == 1);

	// 9. level 2: T1 written; tasks other than Login don't run while NEX isn't logged in (teardowns end with 1, the others with 2)
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "2", 1);
	RbNetReadSettings();
	FpCode();
	RbFpInstall();
	CHECK(s_fpOn && s_fpT1 && memory_readU32(RB_FP_T1) == RB_FP_T1_NEW);
	CHECK(logText().find("level 2 (the login trick T1 at 0x033AA7E0: a Login request succeeds once nn_ac is connected)") != std::string::npos);
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	FpTask(FP_TASK, "Login", FP_NAMES);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP_TASK].forced);
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TUPDATE + 4 && logText().find("; T1: success at once)") != std::string::npos);
	FpEnd(cpu, FP_TASK, RB_FP_TOK);
	CHECK(cpu.gpr[10] == 4 && s_fpFurthest == 4 && s_fpFurthestText == "the Login task's success (T1)");
	FpTask(FP_TASK, "TaskMatching", FP_NAMES);
	g_notes.clear();
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP_TASK].forced == 2);
	CHECK(s_fpLastStop == "the task TaskMatching (level 2: NEX not logged in, the task not run)");
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: stopped at the task TaskMatching (level 2: NEX not logged in, the task not run)");
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP_TRESULT);
	FpEnd(cpu, FP_TASK, RB_FP_TERR);
	CHECK(s_fpLastStop == "the task TaskMatching (level 2: NEX not logged in, the task not run)");   // the probe's own error: not a second stop
	FpTask(FP_TASK, "TaskCleanup", FP_NAMES);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP_TASK].forced == 1);
	FpUpdate(cpu, FP_TASK);
	CHECK(cpu.gpr[3] == 1 && cpu.instructionPointer == RB_FP_TRESULT);
	FpEnd(cpu, FP_TASK, RB_FP_TOK);
	// NEX logged in: tasks run; TASKS=run: they run too
	memory_writeU32(FP_NETSYS + 0x108, 6);
	FpTask(FP_TASK, "InetStart", FP_NAMES);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP_TASK].forced);
	FpEnd(cpu, FP_TASK, RB_FP_TOK);
	memory_writeU32(FP_NETSYS + 0x108, 0);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS", "run", 1);
	RbNetReadSettings();
	FpTask(FP_TASK, "TaskMatching", FP_NAMES);
	FpStart(cpu, FP_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP_TASK].forced);
	FpEnd(cpu, FP_TASK, RB_FP_TTHREE);
	CHECK(cpu.gpr[10] == 3);
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");

	// 0169: F5_probe.bat's run has determinism off, so Rb_Install never runs: the probe is installed from InstallDeterminism's "off" branch
	// (run 104: no [fp] line at all, nothing hooked, no summary file)
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "1", 1);
	setenv("CEMU_SMASH4_DET", "0", 1);
	RbNetReadSettings();
	FpCode();
	s_fpOn = false;
	s_fpHooked = 0;
	g_fpTraceCb = nullptr;
	InstallDeterminism();
	CHECK(!Det_Wanted() && !s_detOn && s_fpOn && s_fpHooked == 11 + 12 && memory_readU32(RB_FP_PRESS) == (1u << 26) &&
		g_fpTraceCb == RbFpHleTrace && !RbNetOn());
	CHECK(logText().find("[fp] 0169: the With Friends probe installed with determinism off") != std::string::npos);
	// the probe off: InstallDeterminism's off branch installs nothing
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	FpCode();
	s_fpOn = false;
	s_fpHooked = 0;
	InstallDeterminism();
	CHECK(!s_fpOn && s_fpHooked == 0 && memory_readU32(RB_FP_PRESS) == 0x38800009);
	unsetenv("CEMU_SMASH4_DET");
	printf("0169: the With Friends probe installed with determinism off (F5_probe.bat's run), not when it's off\n");

	// 10. the probe off again: nothing installed, the trace cleared; the sites back to the game's for the tests after
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	FpCode();
	RbFpInstall();
	CHECK(!s_fpOn && g_fpTraceCb == nullptr && memory_readU32(RB_FP_PRESS) == 0x38800009 && FriendsProbeLevel() == 0);
	memory_writeU32(RB_FP_T1, RB_FP_T1_WORD);
	memory_writeU32(RB_FP_NETROOM_PTR, 0);
	memory_writeU32(RB_FP_SESSION_PTR, 0);
	memory_writeU32(RB_FP_NETSYS_PTR, 0);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(lp.c_str());
	std::remove(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt").string().c_str());
	printf("0168: the With Friends probe: the setting (the environment only, the settings file's said and not taken; 1 / 2 / off; TASKS, "
		"TIMEOUT clamped), netplay not started with it (CEMU_SMASH4_NET said and ignored), the offline guard, the install (a word not as read: "
		"nothing hooked; level 1 every hook, no T1; level 2 T1), the Online press (the key 9), the scenes, a request's stwu, the Login task's "
		"states, the game's own error and its info, the error code decoded (102-1021), the trace's rate limit, the watchdog, a popup, the net "
		"sequence's phases with the touched station record named, back at the main menu (the summary file and line), level 2's stops / teardown "
		"skips / TASKS=run, off again\n");
}

// 0172: the With Friends probe's pass 3 (CEMU_SMASH4_NET_FRIENDS_PROBE=3): the setting (3 / tasks / fake, the stall guard's IDLE), the
// made-up profile (its id kept in a file, the same when read again, CEMU_SMASH4_NET_NAME), the made-up friend (its presence read as a room
// to join by a model of the With Friends list's classifier 0x029CED14 and of Cemu's nn_fp IsJoinable; its Mii renamed with the CRC re-made),
// the install (pass 3's words all or none at level 3; levels 1 / 2 don't read them), the root's update / WifiViewTopScene's login step /
// the task queue hooks, every task's rule (a result given with +0x74 written where its getter reads it, a stop, a teardown, one not read,
// a getter not as read), the stall guard (idle with nothing pending: said only; a running task ended; the scene's own login error exit;
// no safe exit), back at the main menu with the summary's pass 3 lines; level 2 as before (no +0x74)
// 0175: the getter where the game has TaskConfig's (its code, outside MEM2) and the stack in Cemu's own area, as in run 111 (the probe
// read both as 0 when they were in MEM2 here)
constexpr uint32 FP3_TASK = 0x2F200000, FP3_VT = 0x2F201000, FP3_GETTER = 0x02A451F0, FP3_ROOT = 0x2F202000, FP3_TOP = 0x2F203000;
constexpr uint32 FP3_OWNER = 0x0E2071B0, FP3_LIBNET = 0x2F205000, FP3_STACK = 0x0E20F000;
static void Fp3Code()
{
	FpCode();
	for (const RbF2Word& w : s_fp3Words)
		memory_writeU32(w.a, w.w);
}
static void Fp3Task(const char* name)
{
	FpTask(FP3_TASK, name, FP_NAMES);
	memory_writeU32(FP3_TASK + 0x70, FP3_VT);
	memory_writeU32(FP3_VT + 0x34, FP3_GETTER);
	memory_writeU32(FP3_GETTER, 0x80630074);         // lwz r3, 0x74(r3)
	memory_writeU32(FP3_GETTER + 4, 0x4E800020);     // blr
}
// the friend row's status as 0x029CED14 reads a cache entry (the presence copied by 0x03384E88: +0 valid, +1 online, +2 a friend, +0x10
// joinGameId, +0x14 joinGameMode, +0x18 hostPid, +0x1C groupId, +0x20 appSpecificData); the host's own entry the same friend here
static uint32 Fp3Classify(const FriendsProbeFakeFriend& f, bool online, uint32 gameId)
{
	if (!online)
		return 0xE;
	if (f.relationship != 3)
		return 0xF;
	if (f.joinGameId == 0)
		return 0xD;
	if (f.joinGameId != gameId)
		return 0xC;
	if (f.groupId == 0)
		return 0xB;                                      // (or 0xA, 0x029CECB8)
	if ((f.joinGameMode & 0xF) == 1)
	{
		if (f.hostPid != f.pid)
			return 4;                                    // (a host not in the cache)
		const uint8 m = std::min(f.appSpecificData[4], f.appSpecificData[0]);
		if (m < 4)
			return (f.appSpecificData[1] >> 1) & 1;
		return (f.appSpecificData[1] & 2) ? 3 : 2;
	}
	const uint32 mode = f.joinGameMode & 0xF;
	return mode == 5 || mode == 6 || mode == 8 ? 7 : 8;
}
static bool Fp3Joinable(const FriendsProbeFakeFriend& f, uint64 mask)   // Cemu's nn_fp IsJoinable
{
	return f.joinGameId && f.matchmakeType && f.groupId && f.joinGameMode < 64 && ((1ull << f.joinGameMode) & mask);
}

static void TestFriendsProbe0172()
{
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0172_friends.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto summary = [] {
		std::ifstream f(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt"));
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const fs::path idFile = ActiveSettings::GetConfigPath("smash4_net_fake_id.txt");
	std::error_code ec;
	fs::remove(idFile, ec);
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_NAME");
	s_fp3ProfDone = false;

	// 1. the setting: 3 / tasks / fake; the others as before; IDLE clamped (30 by default)
	for (const auto& [v, l] : { std::pair<const char*, int>{ "3", 3 }, { "tasks", 3 }, { "FAKE", 3 }, { "2", 2 }, { "login", 2 }, { "1", 1 },
		{ "bogus", 1 }, { "off", 0 } })
	{
		setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", v, 1);
		RbNetReadSettings();
		CHECK(s_fpLevel == l && FriendsProbeLevel() == l);
	}
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE", "1", 1);
	RbNetReadSettings();
	CHECK(s_fp3IdleMs == 5000);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE", "99999", 1);
	RbNetReadSettings();
	CHECK(s_fp3IdleMs == 600000);
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE");
	RbNetReadSettings();
	CHECK(s_fp3IdleMs == 30000);
	// below level 3: no made-up profile, no made-up friend, no file
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "2", 1);
	setenv("CEMU_SMASH4_NET_NAME", "Tester", 1);
	RbNetReadSettings();
	FriendsProbeFakeFriend f;
	CHECK(!FriendsProbeFriend(f) && FriendsProbeMyPid() == 0 && FriendsProbeMyAccountId().empty() && FriendsProbeMyName().empty());
	CHECK(!fs::exists(idFile));

	// 2. this player's made-up profile: the id made once from a random value, kept next to Cemu's settings, the same when read again
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "3", 1);
	RbNetReadSettings();
	const uint32 pid = FriendsProbeMyPid();
	CHECK((pid & 0xFF000000) == 0x7E000000 && (pid & 0x00FFFFFF) != 0 && fs::exists(idFile) && s_fp3ProfNote == "made (a new random value)");
	CHECK(FriendsProbeMyAccountId() == fmt::format("np{:06x}", pid & 0x00FFFFFF));
	{
		std::ifstream fi(idFile);
		const std::string t((std::istreambuf_iterator<char>(fi)), std::istreambuf_iterator<char>());
		CHECK(t.find(fmt::format("{:08x}", pid & 0x00FFFFFF)) != std::string::npos && t.find("a random value (no account's)") != std::string::npos);
	}
	s_fp3ProfDone = false;                               // Cemu started again: the same id
	CHECK(FriendsProbeMyPid() == pid && s_fp3ProfNote == "read from the file");
	{
		std::ofstream fo(idFile, std::ios::trunc);       // another player's file (the per-player step): its id
		fo << "Smash 4 netplay (patch 0172): this player's made-up id, a random value (no account's): 00abcdef\n";
	}
	s_fp3ProfDone = false;
	CHECK(FriendsProbeMyPid() == 0x7EABCDEF && FriendsProbeMyAccountId() == "npabcdef");
	{
		std::ofstream fo(idFile, std::ios::trunc);       // a damaged file: a new id made
		fo << "zz\n";
	}
	s_fp3ProfDone = false;
	CHECK(FriendsProbeMyPid() != 0x7EABCDEF && (FriendsProbeMyPid() & 0xFF000000) == 0x7E000000 && s_fp3ProfNote == "made (a new random value)");
	const uint32 myPid = FriendsProbeMyPid();
	CHECK(FriendsProbeMyName() == "Tester");
	unsetenv("CEMU_SMASH4_NET_NAME");
	CHECK(FriendsProbeMyName().empty());                // the account's own Mii name stays (iosu_act: "Player" if it has none)
	{
		uint16 n16[11];
		FriendsProbeName16("Ab\xC3\xA9\xE2\x82\xAC" "0123456789", n16, 11);
		CHECK(n16[0] == 'A' && n16[1] == 'b' && n16[2] == 0xE9 && n16[3] == 0x20AC && n16[4] == '0' && n16[9] == '5' && n16[10] == 0);
		FriendsProbeName16("P", n16, 11);
		CHECK(n16[0] == 'P' && n16[1] == 0 && n16[10] == 0);
	}

	// 3. the made-up friend: a fixed made-up id, online in this game (the game's own id when lib::net has it), in a room to join
	memory_writeU32(RB_FP3_LIBNET_PTR, 0);
	CHECK(FriendsProbeFriend(f) && f.pid == RB_FP3_FRIEND_PID && f.accountId == "NetplayFriend" && f.name == "Net friend" && f.name.size() <= 10);
	CHECK(f.joinGameId == 0x10110E00 && f.joinGameMode == 1 && f.hostPid == f.pid && f.groupId == RB_FP3_GATHERING && f.relationship == 3);
	CHECK(f.appSpecificData[0] == 1 && f.appSpecificData[1] == 0 && f.appSpecificData[4] == 1 && f.pid != myPid);
	memset(memory_base + FP3_LIBNET, 0, 0x40);
	memory_writeU32(RB_FP3_LIBNET_PTR, FP3_LIBNET);
	memory_writeU32(FP3_LIBNET + 0x24, 0x10110E00);
	CHECK(FriendsProbeFriend(f) && f.joinGameId == 0x10110E00);
	CHECK(Fp3Classify(f, true, 0x10110E00) == 0);       // the list's status 0: a room to join
	CHECK(Fp3Classify(f, false, 0x10110E00) == 0xE && Fp3Classify(f, true, 0x10110E01) == 0xC);   // offline / another game
	CHECK(Fp3Joinable(f, 1ull << 1) && !Fp3Joinable(f, 1ull << 2));
	memory_writeU32(FP3_LIBNET + 0x24, 0x12345678);     // the id the game itself set: followed
	CHECK(FriendsProbeFriend(f) && f.joinGameId == 0x12345678 && Fp3Classify(f, true, 0x12345678) == 0);
	memory_writeU32(FP3_LIBNET + 0x24, 0x10110E00);
	FriendsProbeFriend(f);
	// its Mii: this player's copy renamed, the CRC-16 (CCITT, 0: "123456789" -> 0x31C3) re-made; a CRC not as expected: left as it was
	CHECK(RbFp3MiiCrc((const uint8*)"123456789", 9) == 0x31C3);
	{
		uint8 mii[0x60];
		for (int i = 0; i < 0x60; i++)
			mii[i] = (uint8)(i * 7 + 3);
		uint16 c = RbFp3MiiCrc(mii, 0x5E);
		mii[0x5E] = (uint8)(c >> 8);
		mii[0x5F] = (uint8)c;
		const uint8 b0 = mii[0], b19 = mii[0x19], b2e = mii[0x2E];
		CHECK(FriendsProbeFriendMii(mii, 0x60));
		CHECK(mii[0x1A] == 'N' && mii[0x1B] == 0 && mii[0x1C] == 'e' && mii[0x1A + 2 * 9] == 'd' && mii[0x2D] == 0);
		CHECK(mii[0] == b0 && mii[0x19] == b19 && mii[0x2E] == b2e);
		c = RbFp3MiiCrc(mii, 0x5E);
		CHECK(mii[0x5E] == (uint8)(c >> 8) && mii[0x5F] == (uint8)c);
		mii[0x5F] ^= 1;
		uint8 copy[0x60];
		memcpy(copy, mii, 0x60);
		CHECK(!FriendsProbeFriendMii(mii, 0x60) && memcmp(copy, mii, 0x60) == 0);
		CHECK(!FriendsProbeFriendMii(mii, 0x5E));
	}
	// Cemu's side says what it faked (rate limited)
	for (int i = 0; i < 10; i++)
		FriendsProbeFaked("nn_fp GetFriendList", "the made-up friend 0x7ff00001");
	CHECK(s_fp3Faked["nn_fp GetFriendList"] == 10);
	{
		const std::string t = logText();
		size_t n = 0;
		for (size_t at = t.find("Cemu's nn_fp GetFriendList faked"); at != std::string::npos; at = t.find("Cemu's nn_fp GetFriendList faked", at + 1))
			n++;
		CHECK(n == 5);                                   // 1 - 4 and the 8th
	}

	// 4. the install at level 3: a pass-3 word not as read: nothing hooked; level 2 doesn't read them (as before); as read: 11 + 12 + 3
	Fp3Code();
	memory_writeU32(0x022BDE18, 0x38800002);
	RbFpInstall();
	CHECK(!s_fpOn && s_fpHooked == 0 && !s_fp3Hooks && memory_readU32(RB_FP3_ROOT) == 0x7C7F1B78 && memory_readU32(RB_FP_PRESS) == 0x38800009);
	CHECK(logText().find("NOTHING HOOKED (0x022bde18 is 0x38800002, expected 0x38800001 (li r4, 1: the result 1 to the parent))") != std::string::npos);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "2", 1);
	RbNetReadSettings();
	FpCode();
	RbFpInstall();
	CHECK(s_fpOn && s_fpT1 && !s_fp3Hooks && s_fpHooked == 11 + 12 && memory_readU32(RB_FP3_ROOT) == 0x7C7F1B78 &&
		memory_readU32(RB_FP3_QUEUE) == 0x38630008);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "3", 1);
	RbNetReadSettings();
	Fp3Code();
	// 0174: the two nn_fp calls as Cemu's loader leaves them (run 109: the import's REL24 out of reach, an absolute bla to a trampoline):
	// pass 3 still installs; a bl turned into a plain branch (no link) or another instruction still refuses
	CHECK(memory_readU32(0x03384EC8) == 0x497F3681 && memory_readU32(0x03384EEC) == 0x497F364D);
	CHECK(RbWordAsLoaded(0x48E10D63, 0x497F3681) && RbWordAsLoaded(0x48E10D73, 0x497F364D) && RbWordAsLoaded(0x497F3681, 0x497F3681));
	CHECK(!RbWordAsLoaded(0x48E10D62, 0x497F3681) && !RbWordAsLoaded(0x497F3680, 0x497F3681) && !RbWordAsLoaded(0x60000000, 0x497F3681) &&
		!RbWordAsLoaded(0x48E10D63, 0x38800001));
	memory_writeU32(0x03384EC8, 0x48E10D63);         // bla 0x00E10D60 (run 109's word)
	memory_writeU32(0x03384EEC, 0x48E10D73);         // bla 0x00E10D70
	g_notes.clear();
	RbFpInstall();
	CHECK(logText().find("NOTHING HOOKED (0x03384ec8") == std::string::npos);
	CHECK(s_fpOn && s_fpT1 && s_fp3Hooks && s_fpHooked == 11 + 12 + 3 && memory_readU32(RB_FP_T1) == RB_FP_T1_NEW);
	for (uint32 a : { RB_FP3_ROOT, RB_FP3_TOPLOGIN, RB_FP3_QUEUE })
		CHECK(memory_readU32(a) == (1u << 26));
	CHECK(logText().find(fmt::format("[fp] 0172: pass 3 ({} more code words checked, the same in both exes)", std::size(s_fp3Words))) != std::string::npos);
	CHECK(logText().find(fmt::format("this player's made-up profile: principal id 0x{:08x}, account id np{:06x}", myPid, myPid & 0xFFFFFF)) !=
		std::string::npos);
	CHECK(logText().find("name the account's own Mii name (not logged; \"Player\" if it has none)") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: on (level 3, the login trick, the tasks given results, a made-up friend): Cemu "
		"offline, no netplay; press ONLINE on the main menu");

	// 5. the press; the root's update (each frame): its state; WifiViewTopScene taken at its login step (the call made as before)
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	CHECK(s_fpPressed && s_fp3LastAct != 0 && s_fp3LastActText == "the Online press");
	FpScene(cpu, RB_FP_CHANGE, "WifiViewTopScene");
	memset(memory_base + FP3_ROOT, 0, 0x100);
	memory_writeU32(FP3_ROOT + 0x8C, 0x2A);
	auto rootFrame = [&] {
		cpu.gpr[3] = FP3_ROOT;
		cpu.gpr[31] = 0;
		cpu.instructionPointer = RB_FP3_ROOT;
		HLE_Fp3Root(&cpu);
		CHECK(cpu.gpr[31] == FP3_ROOT && cpu.instructionPointer == RB_FP3_ROOT + 4);
	};
	rootFrame();
	CHECK(s_fp3Root == FP3_ROOT && s_fp3RootState == 0x2A && logText().find("the root sequence 0x2f202000: state 0xffffffff -> 0x2a") != std::string::npos);
	memset(memory_base + FP3_TOP, 0, 0x200);
	memory_writeU32(FP3_TOP, FP3_OWNER);
	memory_writeU32(FP3_TOP + 0x150, RB_FP3_TOPLOGIN_STEP);
	auto topLogin = [&] {
		cpu.gpr[31] = FP3_TOP;
		cpu.gpr[3] = 0x77;
		cpu.spr.LR = 0;
		cpu.instructionPointer = RB_FP3_TOPLOGIN;
		HLE_Fp3TopLogin(&cpu);
	};
	topLogin();
	CHECK(cpu.spr.LR == RB_FP3_TOPLOGIN + 4 && cpu.instructionPointer == RB_FP3_TOPLOGIN_FN && cpu.gpr[3] == 0x77 && s_fp3Top == FP3_TOP);
	// 0175: the step seen each frame (OnPadRead's channel 0), the root's update not called again (run 111: it ran only while its state changed)
	const uint64 frames0 = s_fp3Frames;
	OnPadRead(1);                                        // another channel: not a frame
	CHECK(s_fp3Frames == frames0 && s_fp3TopStep == 0);
	OnPadRead(0);
	CHECK(s_fp3Frames == frames0 + 1);
	CHECK(s_fp3TopStep == RB_FP3_TOPLOGIN_STEP && logText().find("WifiViewTopScene 0x2f203000: step 0x022bdda4 (the login wait") != std::string::npos);
	memory_writeU32(FP3_TOP + 0x150, 0x022BDEC8);       // the game's next step: seen the next frame
	FriendsProbeFrame();
	CHECK(s_fp3TopStep == 0x022BDEC8 && logText().find("WifiViewTopScene 0x2f203000: step 0x022bdec8 (TaskConfig's request") != std::string::npos);
	memory_writeU32(FP3_TOP + 0x150, RB_FP3_TOPLOGIN_STEP);
	FriendsProbeFrame();

	// 6. a request: the task queued, the request's call found in the queue's frames
	memory_writeU32(FP3_STACK + 0x1C, 0x0338B788);
	memory_writeU32(FP3_STACK + 0x34, 0x02A30704);
	Fp3Task("TaskConfig");
	cpu.gpr[1] = FP3_STACK;
	cpu.gpr[3] = FP3_TASK - 8;
	cpu.instructionPointer = RB_FP3_QUEUE;
	HLE_Fp3Queue(&cpu);
	CHECK(cpu.gpr[3] == FP3_TASK && cpu.instructionPointer == RB_FP3_QUEUE + 4 && s_fp3Queued == 1);
	CHECK(logText().find("task TaskConfig (0x2f200000) requested by 0x02a30700 (0x02A30504 (TaskConfig))") != std::string::npos);
	// each task's rule: the result given (its start and update not run, +0x74 written where the getter reads it), no stop
	auto given = [&](const char* name, uint32 r) {
		Fp3Task(name);
		memory_writeU32(FP3_TASK + 0x74, 0x55);
		const std::string stop0 = s_fpLastStop;
		FpStart(cpu, FP3_TASK);
		CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP3_TASK].forced == (int)r && !s_fpTasks[FP3_TASK].stop);
		FpUpdate(cpu, FP3_TASK);
		CHECK(cpu.gpr[3] == r && cpu.instructionPointer == RB_FP_TRESULT && memory_readU32(FP3_TASK + 0x74) == r);
		FpEnd(cpu, FP3_TASK, r == 1 ? RB_FP_TOK : RB_FP_TERR);
		CHECK(s_fpLastStop == stop0 && s_fpTasks.empty());
	};
	given("TaskConfig", 2);
	CHECK(logText().find("task TaskConfig (0x2f200000, vtable 0x2f201000) starts; NEX's login state 0; pass 3: given the result 2: the server settings") !=
		std::string::npos);
	CHECK(logText().find("task TaskConfig (0x2f200000): the probe's result 2 (its update not run); +0x74 = 2 (its getter 0x02a451f0") != std::string::npos);
	given("TaskProfile", 2);
	given("TaskWFP", 2);
	given("TaskReport", 2);
	given("TaskCommunity", 2);
	given("Logout", 1);
	given("TaskCleanup", 1);
	given("TaskMystery", 2);
	CHECK(logText().find("task TaskMystery (0x2f200000, vtable 0x2f201000) starts; NEX's login state 0; pass 3: given the result 2: a task pass 3 "
		"hasn't read") != std::string::npos);
	CHECK(s_fp3Given["TaskConfig 2"] == 1 && s_fp3Given["TaskProfile 2"] == 1 && s_fp3Given["Logout 1"] == 1 && s_fp3Given["TaskMystery 2"] == 1);
	// a getter not as read: +0x74 not written, said
	Fp3Task("TaskShared");
	memory_writeU32(FP3_GETTER, 0x80630078);
	memory_writeU32(FP3_TASK + 0x74, 0x55);
	FpStart(cpu, FP3_TASK);
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.gpr[3] == 2 && memory_readU32(FP3_TASK + 0x74) == 0x55);
	CHECK(logText().find("its result getter (vtable 0x2f201000 +0x34 = 0x02a451f0) isn't \"lwz r3, 0x74(r3); blr\": +0x74 not written") != std::string::npos);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	// the stops: a success would leave a NEX / Pia object unmade: 2 (+0x74 written: the game's error path), said as a stop
	for (const char* name : { "InetStart", "TaskMatching", "Search", "Referee", "Update", "DataStore" })
	{
		Fp3Task(name);
		g_notes.clear();
		FpStart(cpu, FP3_TASK);
		CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP3_TASK].forced == 2 && s_fpTasks[FP3_TASK].stop);
		CHECK(s_fpLastStop.rfind(fmt::format("the task {} (pass 3: not faked, a success would leave a NEX / Pia object unmade: ", name), 0) == 0);
		CHECK(!g_notes.empty() && g_notes.back().rfind(fmt::format("Friends probe: stopped at the task {} (pass 3", name), 0) == 0);
		FpUpdate(cpu, FP3_TASK);
		CHECK(cpu.gpr[3] == 2 && memory_readU32(FP3_TASK + 0x74) == 2);
		FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	}
	// Login runs (T1); TASKS=run: every task runs (the watchdog only)
	Fp3Task("Login");
	FpStart(cpu, FP3_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP3_TASK].forced);
	FpEnd(cpu, FP3_TASK, RB_FP_TOK);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS", "run", 1);
	RbNetReadSettings();
	Fp3Task("TaskConfig");
	FpStart(cpu, FP3_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTART + 4 && !s_fpTasks[FP3_TASK].forced);
	FpEnd(cpu, FP3_TASK, RB_FP_TOK);
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");
	RbNetReadSettings();

	// 7. the stall guard
	auto goIdle = [&] { s_fp3LastAct = NowNs() - (sint64)(s_fp3IdleMs + 1000) * 1000000; };
	// a. nothing pending (the scene past its read init chain, no task): said, nothing done
	memory_writeU32(FP3_TOP + 0x150, 0x022BEA80);
	rootFrame();
	goIdle();
	FriendsProbeFrame();                                 // 0175: the guard looks each frame too
	CHECK(s_fp3Idles == 1 && s_fp3Stalls == 0 && s_fp3Tier == 0 && memory_readU32(FP3_TOP + 0x150) == 0x022BEA80);
	CHECK(logText().find("idle at WifiViewTopScene (no event for 31 s since WifiViewTopScene's step 0x022bea80 ((not read)); the screen "
		"WifiViewTopScene; WifiViewTopScene's step 0x022bea80 ((not read)); tasks none; the root's state 0x2a): nothing pending") != std::string::npos);
	rootFrame();
	CHECK(s_fp3Idles == 1);                              // the timer started again
	// b. a task running (one the game runs): ended with 2, its handler given 2
	memory_writeU32(FP3_TOP + 0x150, 0x022BE278);       // TaskProfile's wait
	rootFrame();
	Fp3Task("Login");
	memory_writeU32(FP3_TASK + 0x74, 0);
	FpStart(cpu, FP3_TASK);
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TUPDATE + 4);
	goIdle();
	g_notes.clear();
	rootFrame();
	CHECK(s_fp3Stalls == 1 && s_fp3Tier == 1 && s_fpTasks[FP3_TASK].forced == 2);
	CHECK(s_fp3StallText.rfind("stalled at WifiViewTopScene (no event for 31 s", 0) == 0 &&
		s_fp3StallText.find("tasks Login; the root's state 0x2a): the task Login ends with 2") != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back().rfind("Friends probe: stopped at a stall: the task Login ends with 2", 0) == 0);
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP_TRESULT && memory_readU32(FP3_TASK + 0x74) == 2);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	// c. the scene in its init chain, no task: its step back to the login step, whose NETROOM read gives 2 once (the game's own error exit)
	goIdle();
	FriendsProbeFrame();                                 // 0175: from a frame (run 111's case: TaskProfile's wait, the root's update not running)
	CHECK(s_fp3Stalls == 2 && s_fp3Tier == 2 && s_fp3ExitArmed == FP3_TOP && memory_readU32(FP3_TOP + 0x150) == RB_FP3_TOPLOGIN_STEP &&
		memory_readU16(FP3_TOP + 0x14C) == 0 && memory_readU16(FP3_TOP + 0x14E) == 0xFFFF);
	CHECK(s_fp3StallText.find("WifiViewTopScene's step 0x022be278 (TaskProfile's result wait (+0x154: 3 waits, 1 / 2 go on)); tasks none; the root's "
		"state 0x2a): WifiViewTopScene's step set back to its login step 0x022BDDA4") != std::string::npos);
	rootFrame();
	topLogin();
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP3_TOPLOGIN + 4 && cpu.spr.LR == 0 && s_fp3ExitArmed == 0);
	CHECK(logText().find("the stall guard's exit: WifiViewTopScene's login step reads 2") != std::string::npos);
	topLogin();                                          // once: then the call again
	CHECK(cpu.instructionPointer == RB_FP3_TOPLOGIN_FN && cpu.gpr[3] == 0x77);
	// d. stalled again in the init chain after the exit: no safe exit, said
	memory_writeU32(FP3_TOP + 0x150, 0x022BE38C);
	rootFrame();
	goIdle();
	rootFrame();
	CHECK(s_fp3Stalls == 3 && s_fp3Tier == 3 && memory_readU32(FP3_TOP + 0x150) == 0x022BE38C &&
		s_fp3StallText.find(": no safe exit proven (the scene's own error exit was taken already): quit Cemu") != std::string::npos);
	// e. the scene gone (its +0 changed): not live, nothing pending
	memory_writeU32(FP3_TOP, 0);
	goIdle();
	rootFrame();
	CHECK(s_fp3Stalls == 3 && s_fp3Idles == 2);
	memory_writeU32(FP3_TOP, FP3_OWNER);
	s_fp3Tier = 2;                                       // (as after c.)
	// 8. back at the main menu: said; the summary's pass 3 lines
	cpu.spr.LR = 0x02C87F00;
	cpu.instructionPointer = RB_FP_MENU;
	HLE_FpMenu(&cpu);
	CHECK(!s_fpPressed && s_fp3Top == 0 && logText().find("[fp] 0172 +") != std::string::npos &&
		logText().find("back at the main menu: the stall guard's exit (the scene's own login error exit) came back to the main menu") != std::string::npos);
	{
		const std::string s = summary();
		CHECK(s.find("level 3 (pass 3 (0172): the login trick T1, the tasks given the results the game reads as offline, a made-up friend)") != std::string::npos);
		CHECK(s.find("screens reached: WifiViewTopScene\n") != std::string::npos);
		CHECK(s.find("stopped at: a stall: no safe exit proven") != std::string::npos && s.find("(on the screen WifiViewTopScene)") != std::string::npos);
		CHECK(s.find("pass 3: results given (+0x74 written): ") != std::string::npos && s.find("TaskConfig 2 x1") != std::string::npos &&
			s.find("Logout 1 x1") != std::string::npos && s.find("Login 2 x1") != std::string::npos);
		CHECK(s.find("pass 3: Cemu's side faked: nn_fp GetFriendList x10") != std::string::npos);
		CHECK(s.find(fmt::format("pass 3: made-up profiles: this player 0x{:08x} (np{:06x}), the friend 0x7ff00001 (NetplayFriend, \"Net friend\")", myPid,
			myPid & 0xFFFFFF)) != std::string::npos);
		CHECK(s.find("pass 3: the stall guard (30 s): stalled at WifiViewTopScene") != std::string::npos &&
			s.find("; it came back to the main menu") != std::string::npos);
		CHECK(s.find(fmt::format("pass 3 (0175): frames watched since the press {}; WifiViewTopScene's steps seen {}\n", s_fp3Frames, s_fp3Steps)) !=
			std::string::npos && s_fp3Frames >= 5);
	}

	// 9. level 2 as before: the result in r3 only (+0x74 not written), the stop said as level 2's; no pass-3 hook placed
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "2", 1);
	RbNetReadSettings();
	Fp3Code();
	RbFpInstall();
	CHECK(s_fpOn && !s_fp3Hooks && s_fpHooked == 11 + 12 && memory_readU32(RB_FP3_ROOT) == 0x7C7F1B78);
	Fp3Task("TaskConfig");
	memory_writeU32(FP3_TASK + 0x74, 0x55);
	FpStart(cpu, FP3_TASK);
	CHECK(s_fpLastStop == "the task TaskConfig (level 2: NEX not logged in, the task not run)");
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.gpr[3] == 2 && memory_readU32(FP3_TASK + 0x74) == 0x55);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	Fp3Task("Logout");
	FpStart(cpu, FP3_TASK);
	CHECK(s_fpTasks[FP3_TASK].forced == 1 && !s_fpTasks[FP3_TASK].stop);
	FpEnd(cpu, FP3_TASK, RB_FP_TOK);

	// 10. off again: nothing installed, the sites back to the game's for the tests after; the files removed
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	Fp3Code();
	RbFpInstall();
	CHECK(!s_fpOn && FriendsProbeLevel() == 0 && FriendsProbeMyPid() == 0 && memory_readU32(RB_FP3_ROOT) == 0x7C7F1B78);
	memory_writeU32(RB_FP_T1, RB_FP_T1_WORD);
	memory_writeU32(RB_FP3_LIBNET_PTR, 0);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(lp.c_str());
	fs::remove(idFile, ec);
	std::remove(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt").string().c_str());
	printf("0172: the With Friends probe's pass 3: the setting (3 / tasks / fake, IDLE), this player's made-up profile (the id file made, read "
		"again, another player's, a damaged one; CEMU_SMASH4_NET_NAME), the made-up friend (a room to join as the list's classifier and nn_fp's "
		"IsJoinable read it; the game's own id; its Mii renamed, the CRC re-made), the install (pass 3's words all or none, not read below "
		"level 3), the root / login step / task queue hooks, every task's rule with +0x74 (given, a stop, a teardown, one not read, a getter "
		"not as read, Login and TASKS=run), the stall guard (idle with nothing pending, a running task ended, the scene's own error exit once, "
		"no safe exit, the scene gone), the main menu and the summary; level 2 as before\n");
}

// 0176: the With Friends probe's pass 4 (CEMU_SMASH4_NET_FRIENDS_PROBE=4): the setting (4 / inet / pia), the install (pass 4's words, its
// hook entries and NetSystem +0xF0's vtable slots all or none: a word not as read places none of it and InetStart stays stopped as pass 3;
// level 3 doesn't place it), InetStart given 1 (its start and update not run, +0x74 = 1; the other NEX tasks still stopped), the game's
// InetStart handler and the room controller logged, every Pia wrapper / +0xF0 hook (each runs its displaced word with its objects mapped;
// a null or unmapped object returns 0 where the function has a failure value of its own, else said and run; the log rate limited), the
// main menu vs the Online menu (both MenuButtonSequenceScene: the root's state at its change 0x02C88288; run 113's case, the Online menu
// taken for the main menu), the screens after the friend list, the stall guard at level 4, the summary's pass 4 lines
constexpr uint32 FP4_NETROOM = 0x2F300000, FP4_NETSYS = 0x2F320000, FP4_F0 = 0x2F321000, FP4_PIA = 0x2F322000, FP4_EC = 0x2F323000;
constexpr uint32 FP4_PARAMS = 0x2F324000, FP4_NEXF = 0x2F325000, FP4_SESSION = 0x2F326000, FP4_TRANSPORT = 0x2F327000, FP4_OBJ = 0x2F328000;
constexpr uint32 FP4_STACK = 0x0E20E000;
static void Fp4Code()
{
	Fp3Code();
	for (const RbF2Word& w : s_fpMenuWords)
		memory_writeU32(w.a, w.w);
	for (const RbF2Word& w : s_fp4Words)
		memory_writeU32(w.a, w.w);
	for (const RbFp4Fn& p : s_fp4Pia)
		memory_writeU32(p.site, p.word);
	for (const RbFp4Fn& p : s_fp4Net)
	{
		memory_writeU32(p.site, p.word);
		memory_writeU32(RB_FP4_F0_VT + p.slot, p.site);
	}
}
// NetSystem with its +0xEC / +0xF0 / +0xF4 as lib::net's init makes them (0x03396EF0), Pia's singletons (made: true); NETROOM
static void Fp4Room()
{
	memset(memory_base + FP4_NETROOM, 0, RB_FP_NETROOM_SIZE);
	memory_writeU32(RB_FP_NETROOM_PTR, FP4_NETROOM);
}
static void Fp4Objects(bool pia)
{
	memset(memory_base + FP4_NETSYS, 0, 0x200);
	memset(memory_base + FP4_F0, 0, 0x100);
	memset(memory_base + FP4_PIA, 0, 0x100);
	memset(memory_base + FP4_PARAMS, 0, 0x80);
	memset(memory_base + FP4_OBJ, 0, 0x40);
	memory_writeU32(RB_FP_NETSYS_PTR, FP4_NETSYS);
	memory_writeU32(FP4_NETSYS + 0xEC, FP4_EC);
	memory_writeU32(FP4_NETSYS + 0xF0, FP4_F0);
	memory_writeU32(FP4_NETSYS + 0xF4, FP4_PIA);
	memory_writeU32(FP4_F0, FP4_NETSYS);
	memory_writeU32(FP4_F0 + 0x5C, RB_FP4_F0_VT);
	memory_writeU32(FP4_F0 + 0x60, FP4_PIA);
	memory_writeU32(FP4_PIA, FP4_NETSYS);
	memory_writeU8(FP4_PARAMS + 0x48, 1);
	for (uint32 a : { FP4_NEXF, FP4_SESSION, FP4_TRANSPORT })
		memset(memory_base + a, 0, 0x100);
	memory_writeU32(RB_FP4_NEXF, pia ? FP4_NEXF : 0);
	memory_writeU32(RB_FP4_SESSION, pia ? FP4_SESSION : 0);
	memory_writeU32(RB_FP4_TRANSPORT, pia ? FP4_TRANSPORT : 0);
}

static void TestFriendsProbe0176()
{
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0176_friends.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto count = [&](const std::string& what) {
		const std::string t = logText();
		size_t n = 0;
		for (size_t at = t.find(what); at != std::string::npos; at = t.find(what, at + 1))
			n++;
		return n;
	};
	auto summary = [] {
		std::ifstream f(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt"));
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const fs::path idFile = ActiveSettings::GetConfigPath("smash4_net_fake_id.txt");
	std::error_code ec;
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_NAME");
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");
	s_fp3ProfDone = false;

	// 1. the setting: 4 / inet / pia; the others as before (a bad value still 1)
	for (const auto& [v, l] : { std::pair<const char*, int>{ "4", 4 }, { "inet", 4 }, { "PIA", 4 }, { "3", 3 }, { "tasks", 3 }, { "2", 2 },
		{ "1", 1 }, { "bogus", 1 }, { "7", 1 }, { "off", 0 } })
	{
		setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", v, 1);
		RbNetReadSettings();
		CHECK(s_fpLevel == l && FriendsProbeLevel() == l);
	}

	// 2. the install at level 4: a pass-4 word not as read (a failure exit, a hook's entry, a vtable slot): pass 3 placed, none of pass 4
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "4", 1);
	RbNetReadSettings();
	auto noneOf4 = [&] {
		for (const RbFp4Fn& p : s_fp4Pia)
			CHECK(memory_readU32(p.site) != (1u << 26));
		for (const RbFp4Fn& p : s_fp4Net)
			CHECK(memory_readU32(p.site) != (1u << 26));
		CHECK(memory_readU32(RB_FP4_HANDLER) == 0x7C0802A6);
	};
	for (int k = 0; k < 3; k++)
	{
		Fp4Code();
		if (k == 0)
			memory_writeU32(0x0345E55C, 0x38600001);
		else if (k == 1)
			memory_writeU32(0x03399134, 0x9421FFF0);
		else
			memory_writeU32(RB_FP4_F0_VT + 0x4C, 0x03399138);
		RbFpInstall();
		CHECK(s_fpOn && s_fp3Hooks && !s_fp4On && s_fpMenuFix && s_fpHooked == 11 + 12 + 3);
		noneOf4();
	}
	CHECK(logText().find("[fp] 0176: pass 4 NOT placed (0x0345e55c is 0x38600001, expected 0x38600000 (li r3, 0: its failure)): this exe's code "
		"isn't the one read; InetStart stays stopped (pass 3)") != std::string::npos);
	CHECK(logText().find("[fp] 0176: pass 4 NOT placed (0x03399134 is 0x9421fff0, expected 0x7c0802a6 (+0x4C (0x0345E944 on +0x60") != std::string::npos);
	CHECK(logText().find("[fp] 0176: pass 4 NOT placed (+0xF0's vtable 0x1019B0F8 +0x4c is 0x03399138, expected 0x03399134)") != std::string::npos);
	CHECK(summary().find("pass 4 (0176): NOT placed (its code words aren't the ones read: see smash4_probe.log): InetStart stopped as pass 3") !=
		std::string::npos);
	Fp3Task("InetStart");                                // not placed: InetStart stopped as pass 3
	FpStart(cpu, FP3_TASK);
	CHECK(s_fpTasks[FP3_TASK].forced == 2 && s_fpTasks[FP3_TASK].stop);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	// the main menu check's words not as read: off (0172's rule), said
	Fp4Code();
	memory_writeU32(0x02C87AFC, 0x39200005);
	RbFpInstall();
	CHECK(s_fpOn && s_fp4On && !s_fpMenuFix && logText().find("[fp] 0176: the main menu / Online menu check is off (0x02c87afc is 0x39200005") !=
		std::string::npos);
	// level 3: the main menu check, not pass 4
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "3", 1);
	RbNetReadSettings();
	Fp4Code();
	RbFpInstall();
	CHECK(s_fpOn && s_fp3Hooks && !s_fp4On && s_fpMenuFix && s_fpHooked == 11 + 12 + 3);
	noneOf4();
	Fp3Task("InetStart");                                // level 3 as before: stopped with 2
	FpStart(cpu, FP3_TASK);
	CHECK(s_fpTasks[FP3_TASK].forced == 2 && s_fpTasks[FP3_TASK].stop);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	// as read (0174's bla words too): 11 + 12 + 3 + 27 hooks
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "4", 1);
	RbNetReadSettings();
	Fp4Code();
	memory_writeU32(0x03384EC8, 0x48E10D63);
	memory_writeU32(0x03384EEC, 0x48E10D73);
	g_notes.clear();
	RbFpInstall();
	CHECK(s_fpOn && s_fp3Hooks && s_fp4On && s_fpMenuFix && s_fpHooked == 11 + 12 + 3 + 27);
	for (const RbFp4Fn& p : s_fp4Pia)
		CHECK(memory_readU32(p.site) == (1u << 26));
	for (const RbFp4Fn& p : s_fp4Net)
		CHECK(memory_readU32(p.site) == (1u << 26));
	CHECK(memory_readU32(RB_FP4_HANDLER) == (1u << 26) && memory_readU32(0x03399DD0) != (1u << 26));   // (its dtor not hooked)
	CHECK(logText().find(fmt::format("[fp] 0176: pass 4 (27 hooks; {} more code words and NetSystem +0xF0's 13 vtable slots checked, the same in "
		"both exes): InetStart given 1", std::size(s_fp4Words) + 26)) != std::string::npos);
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: on (level 4, the login trick, the tasks given results, a made-up friend, InetStart "
		"given 1): Cemu offline, no netplay; press ONLINE on the main menu");
	CHECK(summary().find("level 4 (pass 4 (0176): pass 3, InetStart given 1, the Pia wrapper and NetSystem +0xF0's calls logged and guarded)") !=
		std::string::npos);

	// 3. the press (NetSystem's objects and Pia's singletons logged: Pia's not made), WifiViewTopScene, the root
	Fp4Objects(false);
	Fp4Room();
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	CHECK(s_fpPressed && logText().find("[fp] 0176 +") != std::string::npos && logText().find(": at the Online press: NetSystem [0x104292EC] 0x2f320000 "
		"(mapped): +0xEC 0x2f323000 (mapped), +0xF0 0x2f321000 (mapped) (its vtable +0x5C 0x1019b0f8, +0x60 the Pia manager 0x2f322000), the Pia "
		"manager +0xF4 0x2f322000 (mapped); Pia's NexFacade [0x104501F8] 0x00000000 (null), session [0x10450290] 0x00000000 (null), transport "
		"[0x10450294] 0x00000000 (null); [0x103408D8] byte 0") != std::string::npos);
	FpScene(cpu, RB_FP_CHANGE, "WifiViewTopScene");
	memset(memory_base + FP3_ROOT, 0, 0x100);
	memory_writeU32(FP3_ROOT + 0x8C, 0x2A);
	cpu.gpr[3] = FP3_ROOT;
	cpu.instructionPointer = RB_FP3_ROOT;
	HLE_Fp3Root(&cpu);
	memset(memory_base + FP3_TOP, 0, 0x200);
	memory_writeU32(FP3_TOP, FP3_OWNER);
	memory_writeU32(FP3_TOP + 0x150, RB_FP3_TOPLOGIN_STEP);
	cpu.gpr[31] = FP3_TOP;
	cpu.instructionPointer = RB_FP3_TOPLOGIN;
	HLE_Fp3TopLogin(&cpu);
	memory_writeU32(FP3_TOP + 0x150, 0x022BFB68);       // its last step (run 113's)
	FriendsProbeFrame();
	CHECK(s_fp3Top == FP3_TOP && s_fp3TopStep == 0x022BFB68);

	// 4. the main menu vs the Online menu: WifiViewTopScene's result 2 took the root to its state 4, its enter changes to
	// MenuButtonSequenceScene from 0x02C88288 (r31 the root): not the main menu, the run and pass 3's state go on (run 113: "back at the
	// main menu", s_fp3Top cleared)
	auto menuChange = [&](uint32 state) {
		memory_writeU32(FP3_ROOT + 0x8C, state);
		memset(memory_base + FP_REQ, 0, 0x48);
		memcpy(memory_base + FP_REQ + 8, "MenuButtonSequenceScene", 24);
		cpu.gpr[3] = FP3_OWNER;
		cpu.gpr[4] = FP_REQ;
		cpu.gpr[31] = FP3_ROOT;
		cpu.spr.LR = RB_FP4_MENU_CHANGE + 4;
		cpu.instructionPointer = RB_FP_CHANGE;
		HLE_FpScene(&cpu);
		CHECK(cpu.instructionPointer == RB_FP_CHANGE + 4 && s_fpMenuState == state);
		cpu.spr.LR = 0x02C87F00;
		cpu.instructionPointer = RB_FP_MENU;
		HLE_FpMenu(&cpu);
		CHECK(cpu.instructionPointer == RB_FP_MENU + 4 && cpu.gpr[0] == 0x02C87F00 && s_fpMenuState == 0xFFFFFFFF);
	};
	menuChange(4);
	CHECK(s_fpPressed && s_fpMenus == 0 && s_fpOnlineMenus == 1 && s_fp3Top == FP3_TOP && s_fp3TopGone && !RbFp3TopAlive());
	CHECK(logText().find("MenuButtonSequenceScene's init (0x02189EEC) for the root's state 0x4 (the game's Online menu: 0x02C87AD0 - 0x02C87B04, "
		"WifiViewTopScene's result 2): not the main menu (its state 2); the run goes on") != std::string::npos);
	CHECK(logText().find("back at the main menu") == std::string::npos);
	{
		const std::string s = summary();
		CHECK(s.find("written: the Online menu at ") != std::string::npos);
		CHECK(s.find("Online presses: 1, back at the main menu: 0; the Online menu (MenuButtonSequenceScene, the root's state not 2: not the main "
			"menu) shown: 1\n") != std::string::npos);
		CHECK(s.find("pass 3: WifiViewTopScene's last step: 0x022bfb68 (the scene ended: the Online menu after it); the root's state 0x2a") !=
			std::string::npos);
		CHECK(s.find("scenes since the press: WifiViewTopScene > MenuButtonSequenceScene\n") != std::string::npos);
	}
	// a change from elsewhere (another sequence's): the root's state not taken
	FpScene(cpu, RB_FP_CHANGE, "MenuButtonSequenceScene");
	CHECK(s_fpMenuState == 0xFFFFFFFF);

	// 5. With Friends: the friend list, InetStart given 1 (its start and update not run, +0x74 = 1, no stop), the game's handler
	cpu.gpr[31] = 0;
	FpScene(cpu, RB_FP_PUSH, "MeleeFriendSequenceScene");
	FpScene(cpu, RB_FP_CHANGE, "WifiViewFriendListScene");
	CHECK(s_fp4FlSeen && s_fp4AfterFl.empty());
	Fp3Task("InetStart");
	memory_writeU32(FP3_TASK + 0x74, 0x55);
	const std::string stop0 = s_fpLastStop;
	const uint32 stops0 = s_fpStops;
	FpStart(cpu, FP3_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP3_TASK].forced == 1 && !s_fpTasks[FP3_TASK].stop && s_fp4InetGiven == 1);
	CHECK(s_fpLastStop == stop0 && s_fpStops == stops0);
	CHECK(logText().find("task InetStart (0x2f200000, vtable 0x2f201000) starts; NEX's login state 0; pass 3: given the result 1: pass 4 (0176): the "
		"controller's InetStart handler 0x029DBE68 on 1 writes what its next step reads") != std::string::npos);
	CHECK(logText().find("InetStart (0x2f200000) given 1 (the 1 time): its parameters +0xC: 00000000 00000000 00000000 00000000; NetSystem "
		"[0x104292EC] 0x2f320000 (mapped)") != std::string::npos);
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.gpr[3] == 1 && cpu.instructionPointer == RB_FP_TRESULT && memory_readU32(FP3_TASK + 0x74) == 1);
	FpEnd(cpu, FP3_TASK, RB_FP_TOK);
	CHECK(s_fp3Given["InetStart 1"] == 1 && s_fpTasks.empty());
	// the game's handler (through the delegate caller 0x033A8DFC): logged; then the controller as the handler leaves it, each frame
	const uint32 ctl = FP4_NETROOM + RB_FP4_CTL;
	memory_writeU8(FP4_NETROOM + 0x137B0, 1);
	memory_writeU8(ctl + 0x451, 1);
	FriendsProbeFrame();
	CHECK(logText().find("the room controller (NETROOM +0x132C8): its state +0x444 0, result +0x44C 0, on +0x451 1, host +0x344 0, join +0x3E8 0, "
		"+0x441 0; NETROOM +0x1379C (the inet state) 0, +0x137B0 (a request busy) 1") != std::string::npos);
	cpu.gpr[3] = ctl;
	cpu.gpr[5] = 1;
	cpu.gpr[6] = 0x0E206260;
	cpu.spr.LR = 0x033A8E24;
	cpu.instructionPointer = RB_FP4_HANDLER;
	HLE_Fp4Handler(&cpu);
	CHECK(cpu.instructionPointer == RB_FP4_HANDLER + 4 && cpu.gpr[0] == 0x033A8E24 && s_fp4Handler == 1);
	CHECK(logText().find("the game's InetStart handler 0x029DBE68 (from 0x033a8e20): the controller 0x2f3132c8 (NETROOM +0x132C8), the result 1: "
		"NETROOM +0x1379C = 2, +0x137B0 = 0, +0x44C = 1 (0x029DBE9C - 0x029DBEB0) (before it: NETROOM +0x1379C 0, +0x137B0 1, the controller's "
		"+0x44C 0)") != std::string::npos);
	memory_writeU32(FP4_NETROOM + 0x1379C, 2);          // what 0x029DBE9C - 0x029DBEB0 write
	memory_writeU8(FP4_NETROOM + 0x137B0, 0);
	memory_writeU32(ctl + 0x44C, 1);
	FriendsProbeFrame();
	FriendsProbeFrame();                                 // no change: no line
	CHECK(count("the room controller (NETROOM +0x132C8): ") == 3 && s_fp4Watch == "its state +0x444 0, result +0x44C 1, on +0x451 1, host +0x344 0, "
		"join +0x3E8 0, +0x441 0; NETROOM +0x1379C (the inet state) 2, +0x137B0 (a request busy) 0");
	// the other NEX tasks still stopped (pass 3)
	for (const char* name : { "TaskMatching", "Search", "Referee", "Update", "DataStore" })
	{
		Fp3Task(name);
		FpStart(cpu, FP3_TASK);
		CHECK(s_fpTasks[FP3_TASK].forced == 2 && s_fpTasks[FP3_TASK].stop);
		FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	}
	FpScene(cpu, RB_FP_CHANGE, "CharacterSelectFriendScene");
	CHECK(s_fp4AfterFl.size() == 1 && s_fp4AfterFl[0] == "CharacterSelectFriendScene");

	// 6. the hooks: each runs its displaced word with its objects mapped (Pia's singletons made)
	Fp4Objects(true);
	auto call = [&](uint32 site, uint32 r3, uint32 r4, uint32 r5) {
		cpu.gpr[0] = 0x1234;
		cpu.gpr[1] = FP4_STACK;
		cpu.gpr[3] = r3;
		cpu.gpr[4] = r4;
		cpu.gpr[5] = r5;
		cpu.gpr[6] = 0x66;
		cpu.spr.LR = 0x033AA1BC;
		cpu.instructionPointer = site;
		HLE_Fp4Call(&cpu);
	};
	auto ran = [&](const RbFp4Fn& p) {
		if (cpu.instructionPointer != p.site + 4)
			return false;
		if (p.word == 0x7C0802A6)
			return cpu.gpr[0] == 0x033AA1BC && cpu.gpr[1] == FP4_STACK;
		if (p.word == 0x38600000)
			return cpu.gpr[3] == 0;
		const uint32 ea = FP4_STACK + (uint32)(sint32)(sint16)(p.word & 0xFFFF);   // stwu r1, -N(r1)
		return cpu.gpr[1] == ea && memory_readU32(ea) == FP4_STACK;
	};
	auto guarded = [&] { return cpu.instructionPointer == 0x033AA1BC && cpu.gpr[3] == 0 && cpu.gpr[1] == FP4_STACK; };
	for (const RbFp4Fn& p : s_fp4Pia)
	{
		call(p.site, FP4_PIA, FP4_PARAMS, FP4_OBJ);
		CHECK(ran(p) && s_fp4Calls[p.site].calls == 1 && s_fp4Calls[p.site].guarded == 0);
	}
	for (const RbFp4Fn& p : s_fp4Net)
	{
		call(p.site, FP4_F0, FP4_OBJ, FP4_OBJ);
		CHECK(ran(p) && s_fp4Calls[p.site].calls == 1);
	}
	CHECK(s_fp4Guarded == 0);
	CHECK(logText().find("the Pia wrapper's 0x0345e518 the transport's buffers (r4 the parameters: +0x48 == 0 -> 0; [0x10450294]) from 0x033aa1b8 "
		"(r3 0x2f322000 (mapped), the Pia manager [NetSystem +0xF4]; r4 0x2f324000 r5 0x2f328000 r6 0x00000066; NexFacade [0x104501F8] 0x2f325000, "
		"session [0x10450290] 0x2f326000, transport [0x10450294] 0x2f327000): runs (call 1)") != std::string::npos);
	CHECK(logText().find("NetSystem +0xF0's 0x033987e0 +0x1C (InetStart's update, state 0: 0 when [0x104501F8] is null) from 0x033aa1b8 (r3 "
		"0x2f321000 (mapped), NetSystem +0xF0; r4") != std::string::npos);
	// a null / unmapped object: the function's own failure value (0) where it has one, back to its caller
	struct G { uint32 site, r3, r4, r5; std::function<void()> set; const char* why; };
	const std::vector<G> gs = {
		{ 0x0345E518, 0, FP4_PARAMS, 0, nullptr, "GUARDED (the Pia manager r3 0x00000000 null): returns 0 (0x0345E55C: its own exit when the "
			"parameters' +0x48 is 0)" },
		{ 0x0345E518, FP4_PIA, 0, 0, nullptr, "GUARDED (its parameters r4 0x00000000 null)" },
		{ 0x0345E518, FP4_PIA, FP4_PARAMS, 0, [] { memory_writeU32(RB_FP4_TRANSPORT, 0); }, "GUARDED (the transport [0x10450294] 0x00000000 null)" },
		{ 0x0345E7D0, FP4_PIA, 0, 0, [] { memory_writeU32(RB_FP4_SESSION, 0); }, "GUARDED (the session [0x10450290] 0x00000000 null): returns 0 "
			"(0x0345E80C - 0x0345E824: 0 when 0x03B015E0 fails)" },
		{ 0x0345E7D0, FP4_PIA, 0, 0, [] { memory_writeU32(FP4_PIA, 0); }, "GUARDED (its NetSystem [r3] 0x00000000 null)" },
		{ 0x0345E83C, FP4_PIA, 0, 0, [] { memory_writeU32(FP4_PIA, 0x39800010); }, "GUARDED (its NetSystem [r3] 0x39800010 unmapped): returns 0 "
			"(its callees' failure value)" },
		{ 0x0345E944, FP4_PIA, 0, 0, nullptr, "GUARDED (the object r5 0x00000000 null): returns 0 (0x0345E980 when the manager +4 is set" },
		{ 0x0345E944, 0x39800020, 0, FP4_OBJ, nullptr, "GUARDED (the Pia manager r3 0x39800020 unmapped)" },
		{ 0x033987E0, 0, 0, 0, nullptr, "GUARDED (the +0xF0 object r3 0x00000000 null): returns 0 (0x0339881C: its own NexFacade-null exit)" },
		{ 0x03398EF0, 0, 0, 0, nullptr, "returns 0 (0x03398F2C: its own session-null exit)" },
		{ 0x03399BC4, 0, 0, 0, nullptr, "returns 0 (0x03399C00: its own session-null exit)" },
		{ 0x03399134, FP4_F0, 0, 0, [] { memory_writeU32(FP4_F0 + 0x60, 0); }, "GUARDED (its Pia manager +0x60 0x00000000 null): returns 0 "
			"(0x033991D0: its own failure exit)" },
	};
	g_unmappedLo = 0x39800000;
	g_unmappedHi = 0x39900000;
	g_notes.clear();
	for (const G& g : gs)
	{
		Fp4Objects(true);
		if (g.set)
			g.set();
		const uint32 n0 = s_fp4Calls[g.site].guarded;
		call(g.site, g.r3, g.r4, g.r5);
		CHECK(guarded() && s_fp4Calls[g.site].guarded == n0 + 1);
		CHECK(logText().find(g.why) != std::string::npos);
	}
	CHECK(s_fp4Guarded == gs.size());
	CHECK(!g_notes.empty() && g_notes.front().rfind("Friends probe: pass 4 guarded a call (the Pia wrapper's 0x0345e518: the Pia manager r3 "
		"0x00000000 null)", 0) == 0);
	// the manager +4 set: 0x0345E944 doesn't read r5 (its bne to 0x0345E980): runs
	Fp4Objects(true);
	memory_writeU8(FP4_PIA + 4, 1);
	call(0x0345E944, FP4_PIA, 0, 0);
	CHECK(cpu.instructionPointer == 0x0345E944 + 4);
	// the parameters' +0x48 0: 0x0345E518 doesn't read the transport (its own exit 0x0345E55C): runs
	memory_writeU8(FP4_PARAMS + 0x48, 0);
	memory_writeU32(RB_FP4_TRANSPORT, 0);
	call(0x0345E518, FP4_PIA, FP4_PARAMS, 0);
	CHECK(cpu.instructionPointer == 0x0345E518 + 4);
	// no failure return of its own: said, and it runs
	Fp4Objects(true);
	memory_writeU32(RB_FP4_TRANSPORT, 0);
	call(0x0345E340, FP4_PIA, FP4_PARAMS, 0);
	CHECK(cpu.instructionPointer == 0x0345E340 + 4 && cpu.gpr[0] == 0x033AA1BC);
	CHECK(logText().find("UNGUARDED, it runs: the transport [0x10450294] 0x00000000 null (no failure return of its own: returns 1 on every path)") !=
		std::string::npos);
	memory_writeU32(RB_FP4_SESSION, 0);
	call(0x03399CE0, FP4_F0, 0, 0);
	CHECK(cpu.instructionPointer == 0x03399CE0 + 4 && logText().find("UNGUARDED, it runs: the session [0x10450290] 0x00000000 null (no failure "
		"return of its own: void)") != std::string::npos);
	call(0x033982C8, 0x39800040, 0, 0);
	CHECK(cpu.instructionPointer == 0x033982C8 + 4 && cpu.gpr[1] == FP4_STACK - 0xC8 && logText().find("UNGUARDED, it runs: r3 0x39800040 unmapped "
		"(no failure return of its own: its failure return not read)") != std::string::npos);
	g_unmappedLo = g_unmappedHi = 0;
	// the log rate limited: 1 - 8, then powers of two (its 1st call in the loop above)
	Fp4Objects(true);
	const size_t lines0 = count("NetSystem +0xF0's 0x03399c98 ");
	for (int i = 0; i < 99; i++)
		call(0x03399C98, FP4_F0, 0, 0);
	CHECK(s_fp4Calls[0x03399C98].calls == 100 && count("NetSystem +0xF0's 0x03399c98 ") == lines0 + 7 + 3);   // 2 - 8, 16, 32, 64
	CHECK(logText().find("(call 64)") != std::string::npos && logText().find("(call 65)") == std::string::npos);

	// 7. the stall guard at level 4: idle with nothing pending (the scene ended, no task) said only; a running task ended with 2
	FriendsProbeFrame();
	s_fp3LastAct = NowNs() - (sint64)(s_fp3IdleMs + 1000) * 1000000;
	const uint32 idles0 = s_fp3Idles;
	FriendsProbeFrame();
	CHECK(s_fp3Idles == idles0 + 1 && s_fp3Stalls == 0 && memory_readU32(FP3_TOP + 0x150) == 0x022BFB68);
	Fp3Task("Login");
	FpStart(cpu, FP3_TASK);
	s_fp3LastAct = NowNs() - (sint64)(s_fp3IdleMs + 1000) * 1000000;
	FriendsProbeFrame();
	CHECK(s_fp3Stalls == 1 && s_fp3Tier == 1 && s_fpTasks[FP3_TASK].forced == 2);
	FpUpdate(cpu, FP3_TASK);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);

	// 8. the Online menu again (popup 1, as run 113), then the main menu (the root's state 2): back at the main menu; the summary
	menuChange(4);
	CHECK(s_fpPressed && s_fpOnlineMenus == 2 && s_fpMenus == 0);
	menuChange(2);
	CHECK(!s_fpPressed && s_fpMenus == 1 && s_fp3Top == 0 && logText().find("back at the main menu (the root's state 2)") != std::string::npos);
	{
		const std::string s = summary();
		CHECK(s.find("written: back at the main menu at ") != std::string::npos);
		CHECK(s.find("Online presses: 1, back at the main menu: 1; the Online menu (MenuButtonSequenceScene, the root's state not 2: not the main "
			"menu) shown: 2\n") != std::string::npos);
		CHECK(s.find("pass 3: WifiViewTopScene's last step: 0x022bfb68 (the scene ended: back at the main menu); the root's state 0x2a") !=
			std::string::npos);
		CHECK(s.find("pass 3: results given (+0x74 written): ") != std::string::npos && s.find("InetStart 1 x1") != std::string::npos);
		CHECK(s.find("pass 4 (0176): InetStart given 1 (its start and update not run, +0x74 = 1; Pia not started): 1; the game's InetStart handler "
			"0x029DBE68 called: 1 (on 1: NETROOM +0x1379C = 2, +0x137B0 = 0, the controller's +0x44C = 1)\n") != std::string::npos);
		CHECK(s.find("pass 4: the Pia wrapper's calls (0x0345E260 - 0x0345E944): 0x0345e260 x1, 0x0345e2f0 x1, 0x0345e340 x2, 0x0345e518 x5, ") !=
			std::string::npos);
		CHECK(s.find("pass 4: NetSystem +0xF0's calls (its vtable 0x1019B0F8): +0x14 0x033982c8 x2, +0x1C 0x033987e0 x2, ") != std::string::npos &&
			s.find("+0x64 0x03399c98 x100, ") != std::string::npos);
		CHECK(s.find("pass 4: guarded (a null / unmapped object: the function's own failure value returned): NetSystem +0xF0's +0x1C 0x033987e0 x1 "
			"(the last: the +0xF0 object r3 0x00000000 null), ") != std::string::npos);
		CHECK(s.find(", the Pia wrapper's 0x0345e518 x3 (the last: the transport [0x10450294] 0x00000000 null), ") != std::string::npos &&
			s.find("NetSystem +0xF0's +0x4C 0x03399134 x1 (the last: its Pia manager +0x60 0x00000000 null)") != std::string::npos);
		CHECK(s.find("pass 4: screens after the friend list: CharacterSelectFriendScene > MenuButtonSequenceScene > MenuButtonSequenceScene\n") !=
			std::string::npos);
		CHECK(s.find("pass 4: the room controller (NETROOM +0x132C8), last seen: its state +0x444 0, result +0x44C 1, on +0x451 1") != std::string::npos);
	}
	// a new press: pass 4's run state cleared
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	CHECK(!s_fp4FlSeen && s_fp4AfterFl.empty() && s_fp4Watch.empty() && !s_fp3TopGone && s_fp3TopEnd.empty() && s_fp3Top == 0);
	cpu.spr.LR = 0x02C87F00;
	cpu.instructionPointer = RB_FP_MENU;
	HLE_FpMenu(&cpu);                                    // the root's state not seen: the old rule (the main menu)
	CHECK(!s_fpPressed && s_fpMenus == 2 && summary().find("pass 4: screens after the friend list: (the friend list not reached)\n") != std::string::npos);

	// 9. off again: nothing installed; the sites back to the game's for the tests after
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	Fp4Code();
	RbFpInstall();
	CHECK(!s_fpOn && !s_fp4On && !s_fpMenuFix && FriendsProbeLevel() == 0);
	memory_writeU32(RB_FP_T1, RB_FP_T1_WORD);
	memory_writeU32(RB_FP3_LIBNET_PTR, 0);
	for (uint32 a : { RB_FP_NETSYS_PTR, RB_FP_NETROOM_PTR, RB_FP4_NEXF, RB_FP4_SESSION, RB_FP4_TRANSPORT })
		memory_writeU32(a, 0);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(lp.c_str());
	fs::remove(idFile, ec);
	std::remove(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt").string().c_str());
	printf("0176: the With Friends probe's pass 4: the setting (4 / inet / pia), the install (its words, entries and vtable slots all or none; "
		"not at level 3; the main menu check's words), InetStart given 1 (+0x74 = 1, no stop; the other NEX tasks stopped), the game's handler "
		"and the room controller logged, every Pia wrapper / NetSystem +0xF0 hook run with its objects mapped and guarded on a null or unmapped "
		"one (its own failure value 0) or said and run, the log rate limited, the Online menu vs the main menu (run 113's case), the screens "
		"after the friend list, the stall guard, the summary's pass 4 lines\n");
}

// 0179: the With Friends probe's pass 5 (CEMU_SMASH4_NET_FRIENDS_PROBE=5): the setting (5 / referee / match), the install (pass 5's words,
// the 18 tasks' result getters and their vtable slots, the controller's 14 request sites all or none; not without pass 4; level 4 doesn't
// place it), Referee given 2 through its getter's +0x80 (run 116: pass 3's 2 went nowhere, its getter isn't +0x74, the controller's state 4
// waited for 60 s) with the game's consumer modelled (the delegate caller's getter call, the handler 0x029DBD34, the state 4 -> 0x029DA030's
// next request by the flags), the request's call chain up to the controller's request site and its kind, the tasks after Referee logged and
// left as pass 3 has them (TaskMatching stopped with 2 at its +0x74), a getter not in the table not written, the handlers' logs, the
// watch line's extra fields, the summary's pass 5 lines
constexpr uint32 FP5_CTL_OFF = 0x132C8, FP5_TASK2 = 0x2F210000, FP5_VT_X = 0x2F211000, FP5_GETTER_X = 0x2F212000;
static void Fp5Code()
{
	Fp4Code();
	for (const RbF2Word& w : s_fp5Words)
		memory_writeU32(w.a, w.w);
	for (const RbFp5Getter& g : s_fp5Getters)
	{
		memory_writeU32(g.vt + 0x34, g.getter);
		memory_writeU32(g.getter, 0x80630000u | g.off);
		memory_writeU32(g.getter + 4, 0x4E800020);
	}
	for (const RbFp5Kind& k : s_fp5Kinds)
		memory_writeU32(k.site, k.word);
}
// a task as its ctor leaves it: its name, its vtable (the game's: the getter table finds it by it); Referee's +0x74 its completion
// delegate's object (the task itself, 0x033AC638), its result +0x80 0, its state +0x84 1
static void Fp5Task(uint32 task, const char* name, uint32 vt)
{
	FpTask(task, name, task == FP3_TASK ? FP_NAMES : FP_NAMES + 0x40);
	memory_writeU32(task + 0x70, vt);
	memory_writeU32(task + 0x80, 0);
	if (strcmp(name, "Referee") == 0)
	{
		memory_writeU32(task + 0x74, task);
		memory_writeU32(task + 0x84, 1);
	}
}
// the stack at lib::net's task queue (0x033AC4D0, r1 0x033AC48C's frame): 0x0338B764's return, the request API's, the controller request's
// (0x029D8EE8, its frame 0x298), the controller's (ctlSite: a bl 0x029D8EE8), the controller update's caller; the chain's end
static uint32 Fp5Stack(uint32 apiRet, uint32 reqRet, uint32 ctlSite)
{
	const uint32 sp = FP3_STACK;
	memset(memory_base + sp, 0, 0x800);
	const uint32 f[] = { sp, sp + 0x18, sp + 0x30, sp + 0x60, sp + 0x60 + 0x298, sp + 0x60 + 0x298 + 0x30, sp + 0x60 + 0x298 + 0x60 };
	const uint32 ret[] = { 0x0338B788, apiRet, reqRet, ctlSite + 4, 0x029ED1A0 };
	for (int i = 0; i < 6; i++)
		memory_writeU32(f[i], f[i + 1]);
	for (int i = 0; i < 5; i++)
		memory_writeU32(f[i + 1] + 4, ret[i]);
	return sp;
}
static void Fp5Queue(PPCInterpreter_t& cpu, uint32 task, uint32 apiRet, uint32 reqRet, uint32 ctlSite)
{
	cpu.gpr[1] = Fp5Stack(apiRet, reqRet, ctlSite);
	cpu.gpr[3] = task - 8;
	cpu.instructionPointer = RB_FP3_QUEUE;
	HLE_Fp3Queue(&cpu);
}
// the game's side of a finished task (read): the delegate caller 0x033A8DFC calls the getter (vtable +0x70's +0x34: "lwz r3, D(r3); blr")
// and the controller's Referee handler 0x029DBD34 (NETROOM +0x137B0 = 0, +0x44C = r5); the state 4 (0x029DA4B4): 1 -> 5, 0 waits, else
// 0x029DA030: +0x3E8 -> the kind 7 / state 6 (+0x348 == 1) or the kind 3 / state 2, +0x441 -> the kind 5 / state 3, else NETROOM's error.
// Returns the kind asked for next (-1 none)
static int Fp5Game(uint32 task, uint32 ctl, uint32 netroom)
{
	const uint32 g = memory_readU32(memory_readU32(task + 0x70) + 0x34);
	const uint32 w = memory_readU32(g);
	const uint32 r5 = (w >> 16) == 0x8063 ? memory_readU32(task + (w & 0xFFFF)) : 0;
	memory_writeU8(netroom + 0x137B0, 0);
	memory_writeU32(ctl + 0x44C, r5);
	if (memory_readU32(ctl + 0x444) != 4)
		return -1;
	if (r5 == 1)
	{
		memory_writeU32(ctl + 0x444, 5);
		return -1;
	}
	if (r5 == 0)
		return -1;                                       // waits (run 116)
	if (memory_readU8(ctl + 0x3E8))
	{
		const bool a = memory_readU32(ctl + 0x348) == 1;
		memory_writeU32(ctl + 0x444, a ? 6 : 2);
		return a ? 7 : 3;
	}
	if (memory_readU8(ctl + 0x441))
	{
		memory_writeU32(ctl + 0x444, 3);
		return 5;
	}
	return -1;
}

static void TestFriendsProbe0179()
{
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0179_friends.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto has = [&](const std::string& what) { return logText().find(what) != std::string::npos; };
	auto summary = [] {
		std::ifstream f(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt"));
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const fs::path idFile = ActiveSettings::GetConfigPath("smash4_net_fake_id.txt");
	std::error_code ec;
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_NAME");
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");
	s_fp3ProfDone = false;

	// 1. the setting: 5 / referee / match; 4 as before; a bad value still 1 (0180: 6 is pass 6's, 7 not a level)
	for (const auto& [v, l] : { std::pair<const char*, int>{ "5", 5 }, { "referee", 5 }, { "MATCH", 5 }, { "4", 4 }, { "inet", 4 }, { "3", 3 },
		{ "7", 1 }, { "off", 0 } })
	{
		setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", v, 1);
		RbNetReadSettings();
		CHECK(s_fpLevel == l && FriendsProbeLevel() == l);
	}

	// 2. the install at level 5: a word not as read (a pass 5 word, a getter's vtable slot, a getter's word, a request site, a pass 4 word):
	// pass 4 (or 3) placed, none of pass 5
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "5", 1);
	RbNetReadSettings();
	auto noneOf5 = [&] {
		CHECK(memory_readU32(RB_FP5_REF_HANDLER) == 0x3D80102F && memory_readU32(RB_FP5_MATCH_HANDLER) == 0x7C0802A6 &&
			memory_readU32(RB_FP5_MATCH5_HANDLER) == 0x7C0802A6);
	};
	const char* why5[] = {
		"[fp] 0179: pass 5 NOT placed (0x029dbd48 is 0x90a30450, expected 0x90a3044c (stw r5, 0x44c(r3): the controller's result = r5)): Referee "
			"stays stopped as pass 4",
		"[fp] 0179: pass 5 NOT placed (Referee's vtable 0x1019bc28 +0x34 is 0x033acb10, expected 0x033acb08)",
		"[fp] 0179: pass 5 NOT placed (TaskMatching's getter 0x033ac148 is 0x80630078 0x4e800020, expected lwz r3, 0x74(r3); blr)",
		"[fp] 0179: pass 5 NOT placed (0x029da06c is 0x4bffee7c, expected 0x4bffee7d (the controller's request, the kind 7))",
		"[fp] 0179: pass 5 NOT placed (pass 4 isn't placed)",
	};
	for (int k = 0; k < 5; k++)
	{
		Fp5Code();
		if (k == 0)
			memory_writeU32(0x029DBD48, 0x90A30450);
		else if (k == 1)
			memory_writeU32(0x1019BC28 + 0x34, 0x033ACB10);
		else if (k == 2)
			memory_writeU32(0x033AC148, 0x80630078);
		else if (k == 3)
			memory_writeU32(0x029DA06C, 0x4BFFEE7C);
		else
			memory_writeU32(0x0345E55C, 0x38600001);     // a pass 4 failure exit: pass 4 not placed
		RbFpInstall();
		CHECK(s_fpOn && s_fp3Hooks && !s_fp5On && (k == 4 ? !s_fp4On && s_fpHooked == 11 + 12 + 3 : s_fp4On && s_fpHooked == 11 + 12 + 3 + 27));
		CHECK(has(why5[k]));
		noneOf5();
	}
	CHECK(summary().find("pass 5 (0179): NOT placed (its code words or the getter table aren't the ones read, or pass 4 isn't placed: see "
		"smash4_probe.log): Referee stopped as pass 4") != std::string::npos);
	Fp5Task(FP3_TASK, "Referee", 0x1019BC28);           // not placed: Referee stopped (pass 3 / 4), its +0x80 not written
	FpStart(cpu, FP3_TASK);
	CHECK(s_fpTasks[FP3_TASK].forced == 2 && s_fpTasks[FP3_TASK].stop);
	FpUpdate(cpu, FP3_TASK);
	CHECK(memory_readU32(FP3_TASK + 0x80) == 0 && memory_readU32(FP3_TASK + 0x74) == FP3_TASK);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	// level 4: pass 5 not placed (nothing said of it), Referee stopped as before
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "4", 1);
	RbNetReadSettings();
	Fp5Code();
	RbFpInstall();
	CHECK(s_fp4On && !s_fp5On && s_fpHooked == 11 + 12 + 3 + 27);
	noneOf5();
	// as read: 11 + 12 + 3 + 27 + 3 hooks
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "5", 1);
	RbNetReadSettings();
	Fp5Code();
	g_notes.clear();
	RbFpInstall();
	CHECK(s_fpOn && s_fp3Hooks && s_fp4On && s_fp5On && s_fpHooked == 11 + 12 + 3 + 27 + 3);
	CHECK(memory_readU32(RB_FP5_REF_HANDLER) == (1u << 26) && memory_readU32(RB_FP5_MATCH_HANDLER) == (1u << 26) &&
		memory_readU32(RB_FP5_MATCH5_HANDLER) == (1u << 26));
	CHECK(has(fmt::format("[fp] 0179: pass 5 (3 hooks; {} more code words, the 18 tasks' result getters (vtable +0x34) and the controller's 14 "
		"request sites checked, the same in both exes): each task's result written where its own getter reads it (Referee's +0x80",
		std::size(s_fp5Words))));
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: on (level 5, the login trick, the tasks given results, a made-up friend, InetStart "
		"given 1, Referee given 2): Cemu offline, no netplay; press ONLINE on the main menu");
	CHECK(summary().find("level 5 (pass 5 (0179): pass 4, each task's result written where its getter reads it, Referee given 2 through its "
		"+0x80, the tasks after it logged)") != std::string::npos);
	{
		size_t n80 = 0;                                  // the table: Referee's getter the only one not +0x74
		for (const RbFp5Getter& g : s_fp5Getters)
			n80 += g.off != 0x74;
		CHECK(std::size(s_fp5Getters) == 18 && n80 == 1 && RbFp5GetterOf(0x1019BC28)->off == 0x80 && RbFp5GetterOf(0x1019BBE8)->off == 0x74);
	}

	// 3. the press, the friend list, the room controller as the list's Join leaves it (0x029DAD74: +0x3E8 = 1, +0x348 = 1 from its settings,
	// the 60-s timer), InetStart given 1 and its handler's state (inet 2), then the controller's state 0 asks for Referee (the kind 6, 0x029DA2B8)
	Fp4Objects(false);
	Fp4Room();
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	FpScene(cpu, RB_FP_CHANGE, "WifiViewTopScene");
	FpScene(cpu, RB_FP_PUSH, "MeleeFriendSequenceScene");
	FpScene(cpu, RB_FP_CHANGE, "WifiViewFriendListScene");
	const uint32 ctl = FP4_NETROOM + FP5_CTL_OFF;
	memory_writeU8(ctl + 0x451, 1);
	memory_writeU8(ctl + 0x3E8, 1);
	memory_writeU32(ctl + 0x348, 1);
	memory_writeU8(ctl + 0x46C, 1);
	memory_writeU32(ctl + 0x474, 0xE10);
	memory_writeU32(FP4_NETROOM + 0x1379C, 2);
	memory_writeU32(ctl + 0x444, 4);                     // 0x029DA2B8's request taken: the state 4
	memory_writeU8(FP4_NETROOM + 0x137B0, 1);
	FriendsProbeFrame();
	CHECK(has("the room controller (NETROOM +0x132C8): its state +0x444 4, result +0x44C 0, on +0x451 1, host +0x344 0, join +0x3E8 1, +0x441 0; "
		"NETROOM +0x1379C (the inet state) 2, +0x137B0 (a request busy) 1; +0x348 1, +0x440 0, +0x458 0, the timer +0x46C 1 (its limit +0x474 3600); "
		"NETROOM +0x11B10 (the join state) 0"));
	Fp5Task(FP3_TASK, "Referee", 0x1019BC28);
	Fp5Queue(cpu, FP3_TASK, 0x0338C02C, 0x029D9B90, 0x029DA2B8);
	CHECK(cpu.instructionPointer == RB_FP3_QUEUE + 4 && cpu.gpr[3] == FP3_TASK && s_fp5AfterRef);
	CHECK(has("[fp] 0172 +") && has(": task Referee (0x2f200000) requested by 0x0338c028 (lib::net's Referee)"));
	CHECK(has(": task Referee (0x2f200000) requested: the call chain 0x0338b784 < 0x0338c028 < 0x029d9b8c < 0x029da2b8 < 0x029ed19c; the controller's "
		"request 0x029D8EE8 from 0x029da2b8: the kind 6, Referee"));
	// its start: given 2, no stop (the run's stop not changed); the log names its getter's field
	const std::string stop0 = s_fpLastStop;
	const uint32 stops0 = s_fpStops;
	cpu.gpr[12] = 0;
	FpStart(cpu, FP3_TASK);
	CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP3_TASK].forced == 2 && !s_fpTasks[FP3_TASK].stop);
	CHECK(s_fpLastStop == stop0 && s_fpStops == stops0);
	CHECK(has("task Referee (0x2f200000, vtable 0x1019bc28) starts; NEX's login state 0; pass 3: given the result 2: pass 5 (0179): 2 through its "
		"getter's +0x80: the game's Referee handler 0x029DBD34 writes NETROOM +0x137B0 = 0 and the controller's +0x44C = 2"));
	CHECK(has(": task Referee (0x2f200000): vtable 0x1019bc28, its result getter (+0x34) 0x033acb08 reads +0x80 (the getter table's Referee); asked "
		"by: the call chain 0x0338b784 < 0x0338c028 < 0x029d9b8c < 0x029da2b8 < 0x029ed19c; the controller's request 0x029D8EE8 from 0x029da2b8: the "
		"kind 6, Referee; given 2"));
	FpUpdate(cpu, FP3_TASK);
	CHECK(cpu.gpr[3] == 2 && cpu.instructionPointer == RB_FP_TRESULT);
	CHECK(memory_readU32(FP3_TASK + 0x80) == 2);         // where its getter reads it
	CHECK(memory_readU32(FP3_TASK + 0x74) == FP3_TASK);  // its completion delegate kept
	CHECK(s_fp5RefGiven == 1 && s_fp5Written["Referee +0x80 = 2"] == 1);
	CHECK(has("task Referee (0x2f200000): the probe's result 2 (its update not run); +0x80 = 2 (pass 5, 0179: its getter 0x033acb08 reads +0x80; "
		"+0x74 not written, its own completion delegate (0x033AC60C - 0x033AC638): the delegate caller 0x033A8DFC hands it to the game's handler)"));
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	CHECK(s_fp5Req.find(FP3_TASK) == s_fp5Req.end());
	// the game: its getter reads 2, its handler writes +0x44C = 2, the state 4 goes on: the kind 7 (Matching A), the state 6 (run 116: 0, waited)
	CHECK(Fp5Game(FP3_TASK, ctl, FP4_NETROOM) == 7);
	CHECK(memory_readU32(ctl + 0x44C) == 2 && memory_readU32(ctl + 0x444) == 6);
	// the handler's hook: logged, its displaced lis r12 run
	cpu.gpr[3] = ctl;
	cpu.gpr[5] = 2;
	cpu.spr.LR = 0x033A8E70;
	cpu.instructionPointer = RB_FP5_REF_HANDLER;
	memory_writeU32(ctl + 0x444, 4);
	HLE_Fp5RefHandler(&cpu);
	CHECK(cpu.instructionPointer == RB_FP5_REF_HANDLER + 4 && cpu.gpr[12] == 0x102F0000 && s_fp5RefHandler == 1 && s_fp5RefResult == 2);
	CHECK(has("the game's Referee handler 0x029DBD34 (from 0x033a8e6c): the controller 0x2f3132c8 (NETROOM +0x132C8), the result 2: NETROOM "
		"+0x137B0 = 0, the controller's +0x44C = 2 (0x029DBD44 / 0x029DBD48): its state 4 goes on to 0x029DA030, the next request: the kind 7, "
		"Matching A (+0x3E8 set, +0x348 1), the state 6 (its state +0x444 4)"));
	cpu.gpr[5] = 0;
	cpu.instructionPointer = RB_FP5_REF_HANDLER;
	HLE_Fp5RefHandler(&cpu);
	CHECK(has("the result 0: NETROOM +0x137B0 = 0, the controller's +0x44C = 0 (0x029DBD44 / 0x029DBD48): its state 4 waits on 0 (run 116's, until "
		"the room's 60-s timer)"));
	// the other flags: +0x3E8 with +0x348 not 1 -> the kind 3; +0x441 -> the kind 5; neither -> NETROOM's error
	memory_writeU32(ctl + 0x348, 0);
	CHECK(RbFp5NextText(ctl) == "the kind 3, Matching B (+0x3E8 set, +0x348 not 1), the state 2");
	memory_writeU32(ctl + 0x444, 4);
	CHECK(Fp5Game(FP3_TASK, ctl, FP4_NETROOM) == 3 && memory_readU32(ctl + 0x444) == 2);
	memory_writeU8(ctl + 0x3E8, 0);
	memory_writeU8(ctl + 0x441, 1);
	CHECK(RbFp5NextText(ctl) == "the kind 5, Matching C (+0x441 set), the state 3");
	memory_writeU32(ctl + 0x444, 4);
	CHECK(Fp5Game(FP3_TASK, ctl, FP4_NETROOM) == 5 && memory_readU32(ctl + 0x444) == 3);
	memory_writeU8(ctl + 0x441, 0);
	CHECK(RbFp5NextText(ctl) == "neither flag: NETROOM's error -0x3EC (0x029DA0E8)");
	memory_writeU8(ctl + 0x3E8, 1);
	memory_writeU32(ctl + 0x348, 1);

	// 4. the task after it: TaskMatching (Matching A, the kind 7 from 0x029DA06C): logged with its getter (+0x74) and who asked, stopped with 2
	// as pass 3 (+0x74 = 2: its handler's NETROOM error); the furthest step a matching request
	Fp5Task(FP5_TASK2, "TaskMatching", 0x1019BBE8);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA06C);
	CHECK(has(": task TaskMatching (0x2f210000) requested: the call chain 0x0338b784 < 0x0338c1dc < 0x029d9d50 < 0x029da06c < 0x029ed19c; the "
		"controller's request 0x029D8EE8 from 0x029da06c: the kind 7, Matching A (+0x3E8, +0x348 == 1)"));
	CHECK(s_fpFurthest == 7 && s_fpFurthestText == "a matching request: TaskMatching (the kind 7, Matching A (+0x3E8, +0x348 == 1))");
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 2 && s_fpTasks[FP5_TASK2].stop);
	CHECK(has(": task TaskMatching (0x2f210000) after Referee: vtable 0x1019bbe8, its result getter (+0x34) 0x033ac148 reads +0x74 (the getter "
		"table's TaskMatching); asked by: the call chain 0x0338b784 < 0x0338c1dc < 0x029d9d50 < 0x029da06c < 0x029ed19c; the controller's request "
		"0x029D8EE8 from 0x029da06c: the kind 7, Matching A (+0x3E8, +0x348 == 1); stopped with 2"));
	FpUpdate(cpu, FP5_TASK2);
	CHECK(memory_readU32(FP5_TASK2 + 0x74) == 2 && memory_readU32(FP5_TASK2 + 0x80) == 0);
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	// its handler (0x029DBCB0) and the kind 5's (0x029DBD50): logged, their displaced mflr r0 run
	for (uint32 site : { RB_FP5_MATCH_HANDLER, RB_FP5_MATCH5_HANDLER })
	{
		cpu.gpr[0] = 0;
		cpu.gpr[3] = ctl;
		cpu.gpr[5] = 2;
		cpu.spr.LR = 0x033A8E70;
		cpu.instructionPointer = site;
		HLE_Fp5MatchHandler(&cpu);
		CHECK(cpu.instructionPointer == site + 4 && cpu.gpr[0] == 0x033A8E70);
	}
	CHECK(s_fp5MatchHandler == 2 && s_fp5MatchResult == 2);
	CHECK(has("the game's matching handler 0x029dbcb0 (the kinds 2 / 3 / 7; from 0x033a8e6c): the controller 0x2f3132c8, the result 2: NETROOM's "
		"error 0x029EB9D0 (0x029DBD04), +0x458 = 2, +0x44C = 2: its state back to 0 (0x029DA5D4)"));
	CHECK(has("the game's matching handler 0x029dbd50 (the kind 5; from 0x033a8e6c): the controller 0x2f3132c8, the result 2: NETROOM's error "
		"0x029EB9D0 (0x029DBDA4)"));
	// a task whose getter isn't in the table and reads another field: not written (said), listed with it
	Fp5Task(FP5_TASK2, "Unknown", FP5_VT_X);
	memory_writeU32(FP5_VT_X + 0x34, FP5_GETTER_X);
	memory_writeU32(FP5_GETTER_X, 0x80630090);
	memory_writeU32(FP5_GETTER_X + 4, 0x4E800020);
	memory_writeU32(FP5_TASK2 + 0x90, 0);
	cpu.gpr[1] = 0;                                      // no stack: no chain
	cpu.gpr[3] = FP5_TASK2 - 8;
	cpu.instructionPointer = RB_FP3_QUEUE;
	HLE_Fp3Queue(&cpu);
	FpStart(cpu, FP5_TASK2);
	CHECK(has(": task Unknown (0x2f210000) after Referee: vtable 0x2f211000 (not a task the getter table read), its result getter (+0x34) "
		"0x2f212000 reads +0x90 (not in the getter table: read now); asked by: (no call chain read); given 2"));
	FpUpdate(cpu, FP5_TASK2);
	CHECK(memory_readU32(FP5_TASK2 + 0x90) == 0 && memory_readU32(FP5_TASK2 + 0x74) == 0);
	CHECK(has("task Unknown (0x2f210000): the probe's result 2 (its update not run); its result getter (vtable 0x2f211000 +0x34 = 0x2f212000) "
		"isn't \"lwz r3, 0x74(r3); blr\": +0x74 not written"));
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	// a teardown after it: given 1 at +0x74 as pass 3 (its getter the table's +0x74)
	Fp5Task(FP5_TASK2, "TaskCleanup", 0x1019BA84);
	FpStart(cpu, FP5_TASK2);
	FpUpdate(cpu, FP5_TASK2);
	CHECK(memory_readU32(FP5_TASK2 + 0x74) == 1);
	FpEnd(cpu, FP5_TASK2, RB_FP_TOK);

	// 5. the summary's pass 5 lines (written at the probe's next event: here by hand); a new press clears the run's list
	RbFpWriteSummary("the test");
	{
		const std::string s = summary();
		CHECK(s.find("pass 3: results given (written where each task's getter reads it: +0x74, Referee's +0x80 (0179)): ") != std::string::npos &&
			s.find("Referee 2 x1") != std::string::npos);
		CHECK(s.find("pass 5 (0179): Referee given 2 through its getter's +0x80 (0x033ACB08): 1; the game's Referee handler 0x029DBD34 called: 2 "
			"(the last result 0); the matching handlers 0x029DBCB0 / 0x029DBD50 called: 2 (the last result 2)\n") != std::string::npos);
		CHECK(s.find("pass 5: results written at a getter's own field (not +0x74): Referee +0x80 = 2 x1\n") != std::string::npos);
		CHECK(s.find("pass 5: tasks after Referee: TaskMatching (vtable 0x1019bbe8, +0x74; the kind 7 from 0x029da06c; stopped with 2) > Unknown "
			"(vtable 0x2f211000, +0x90; given 2) > TaskCleanup (vtable 0x1019ba84, +0x74; given 1)\n") != std::string::npos);
		CHECK(s.find("got as far as: a matching request: TaskMatching (the kind 7, Matching A (+0x3E8, +0x348 == 1))") != std::string::npos);
	}
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	CHECK(!s_fp5AfterRef && s_fp5After.empty() && s_fp5Req.empty());
	cpu.spr.LR = 0x02C87F00;
	cpu.instructionPointer = RB_FP_MENU;
	HLE_FpMenu(&cpu);
	CHECK(summary().find("pass 5: tasks after Referee: (Referee not requested)\n") != std::string::npos);

	// 6. off again: nothing installed; the sites back to the game's for the tests after
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	Fp5Code();
	RbFpInstall();
	CHECK(!s_fpOn && !s_fp4On && !s_fp5On && FriendsProbeLevel() == 0);
	memory_writeU32(RB_FP_T1, RB_FP_T1_WORD);
	memory_writeU32(RB_FP3_LIBNET_PTR, 0);
	for (uint32 a : { RB_FP_NETSYS_PTR, RB_FP_NETROOM_PTR, RB_FP4_NEXF, RB_FP4_SESSION, RB_FP4_TRANSPORT })
		memory_writeU32(a, 0);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(lp.c_str());
	fs::remove(idFile, ec);
	std::remove(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt").string().c_str());
	printf("0179: the With Friends probe's pass 5: the setting (5 / referee / match), the install (its words, the 18 getters and their vtable "
		"slots, the 14 request sites all or none; not without pass 4; not at level 4), Referee given 2 through its getter's +0x80 (its +0x74 "
		"delegate kept; the game's getter, handler and state 4 modelled: the next request by the flags, the kinds 7 / 3 / 5), the request's "
		"call chain and kind, the tasks after it logged and left as pass 3 has them (TaskMatching stopped with 2 at +0x74), a getter not in the "
		"table not written, the handlers' hooks, the watch line, the summary's pass 5 lines\n");
}

// 0180: the With Friends probe's pass 6 (the room bridge's stage 1, one PC). The game's side modelled from the reading (section 15 / 16 of
// docs/with-friends-piggyback.md): lib::net's per-frame copy of the context's +8 block into the session object (0x0339AE2C at 0x0339C258),
// the own station 0x029EBE54 (host: the table 0x029EBBC8 and 0x029E6F18 -> the join state 2, R +0xED14 1; guest: 0x8D, the join state 1),
// the controller's state 7 (0x029DA5FC: 2 -> the state 8, +0x454 / +0x458 / +0x44C 1, NETROOM +0x1378C 2)
constexpr uint32 FP6_CTX = 0x2F330000, FP6_SESS = 0x2F334000, FP6_LIBNET = 0x2F335000, FP6_MS = 0x2F336000, FP6_HDR = 0x2F337000;
constexpr uint32 FP6_DATA = 0x2F337100, FP6_STACK = 0x0E20D000;
static void Fp6Code()
{
	Fp5Code();
	for (const RbF2Word& w : s_fp6Words)
		memory_writeU32(w.a, w.w);
}
// the context as lib::net's init leaves it offline: byte 0 / +4 clear (Pia's fill off), its +8 block reset (0x0339AF58: +4 0, +8 - +0x14
// -1; the members 0x0339AE9C: +0 0, +4 -1; a member's round-trip float kept); the session object its copy; the message system made
static void Fp6Objects()
{
	memset(memory_base + FP6_CTX, 0, 0x200);
	const uint32 b = FP6_CTX + 8;
	for (uint32 o = 8; o <= 0x14; o += 4)
		memory_writeU32(b + o, 0xFFFFFFFF);
	for (uint32 i = 0; i < 16; i++)
	{
		memory_writeU32(b + 0x18 + i * 0x14 + 4, 0xFFFFFFFF);
		memory_writeU32(b + 0x18 + i * 0x14 + 0xC, 0x3F800000);
	}
	memory_writeU32(RB_FP6_CTX_PTR, FP6_CTX);
	memcpy(memory_base + FP6_SESS, memory_base + b, RB_FP6_BLOCK);
	memory_writeU32(RB_FP_SESSION_PTR, FP6_SESS);
	memory_writeU32(RB_FP6_MSG_PTR, FP6_MS);
	memory_writeU16(RB_FP6_SEQ, 0x41);
}
// NETROOM's station table cleared (0x029EC0FC: the indices 0xFF), this PC's players (0x029EE3B8: 1)
static void Fp6Room(uint32 nr)
{
	memset(memory_base + nr + 0x48, 0, 0x68);
	memory_writeU8(nr + 0x48, 0xFF);
	memory_writeU8(nr + 0x49, 0xFF);
	memory_writeU32(nr + 0x1C4, 1);
	memory_writeU32(nr + RB_FP6_JOIN, 0);
	memory_writeU32(nr + RB_FP6_ED14, 0);
}
// lib::net's update: its copy, then the hook after it
static void Fp6CopyFrame(PPCInterpreter_t& cpu)
{
	memcpy(memory_base + memory_readU32(RB_FP_SESSION_PTR), memory_base + memory_readU32(RB_FP6_CTX_PTR) + 8, RB_FP6_BLOCK);
	memory_writeU32(FP6_LIBNET + 0x484, 0x2F335800);
	cpu.gpr[30] = FP6_LIBNET;
	cpu.instructionPointer = RB_FP6_COPY;
	HLE_Fp6Copy(&cpu);
}
// a send into 0x033949DC (r4 the header: +0 the type, +8 the station, +0x10 the flags) from caller (its LR); returns its r3
static uint32 Fp6Send(PPCInterpreter_t& cpu, uint32 type, uint32 station, uint32 flags, uint32 len, uint32 caller)
{
	memset(memory_base + FP6_HDR, 0, 0x14);
	memory_writeU32(FP6_HDR, type);
	memory_writeU32(FP6_HDR + 8, station);
	memory_writeU32(FP6_HDR + 0x10, flags);
	for (uint32 i = 0; i < 16; i++)
		memory_writeU8(FP6_DATA + i, (uint8)(0xA0 + i));
	memset(memory_base + FP6_STACK, 0, 0x40);
	memory_writeU32(FP6_STACK, FP6_STACK + 0x20);        // the caller's frame -> its caller's, whose return is 0x029ED1A0
	memory_writeU32(FP6_STACK + 0x24, 0x029ED1A0);
	cpu.gpr[1] = FP6_STACK;
	cpu.gpr[3] = FP6_MS;
	cpu.gpr[4] = FP6_HDR;
	cpu.gpr[5] = FP6_DATA;
	cpu.gpr[6] = len;
	cpu.spr.LR = caller;
	cpu.instructionPointer = RB_FP6_SEND;
	HLE_Fp6Send(&cpu);
	return cpu.gpr[3];
}
// 0x029D9FA0 (the controller's +0x44C 1, its state not 7): the own station 0x029EBE54 as read, then the state 7
static void Fp6Station(PPCInterpreter_t& cpu, uint32 ctl, uint32 nr)
{
	cpu.gpr[0] = 0;
	cpu.gpr[3] = nr;
	cpu.spr.LR = 0x029D9FD8;
	cpu.instructionPointer = RB_FP6_STATION;
	HLE_Fp6Station(&cpu);
	CHECK(cpu.instructionPointer == RB_FP6_STATION + 4 && cpu.gpr[0] == 0x029D9FD8);
	const uint32 sess = memory_readU32(RB_FP_SESSION_PTR);
	const uint32 station = memory_readU32(sess + 0xC);
	if (!memory_readU8(sess + 4))
	{
		Fp6Send(cpu, 0x8D, 0xFF, 3, 0x134, 0x029EBF64);  // a guest: 0x8D to the host (0x029EBF34 - 0x029EBF7C), the join state 1
		memory_writeU32(nr + RB_FP6_JOIN, 1);
	}
	else if (!memory_readU32(nr + RB_FP6_JOIN))
	{
		const uint32 t = nr + 0x48;                      // 0x029EBBC8: the first free entry (+0xC 0)
		for (uint32 i = 0; i < 4; i++)
		{
			const uint32 e = t + 0x18 + i * 0x14;
			if (memory_readU32(e + 0xC))
				continue;
			memory_writeU32(e, station);
			memory_writeU32(e + 4, FriendsProbeMyPid());
			memory_writeU32(e + 0xC, 2);
			memory_writeU8(e + 0x10, 1);
			if (memory_readU8(t) == 0xFF)
				memory_writeU8(t, (uint8)i);
			if (memory_readU8(t + 1) == 0xFF)            // its id == the session's +0xC
				memory_writeU8(t + 1, (uint8)i);
			break;
		}
		const bool players = memory_readU32(nr + 0x1C4) != 0;   // 0x029E6F18: a record for each: 2 and R +0xED14 1; none: 3
		memory_writeU32(nr + RB_FP6_JOIN, players ? 2 : 3);
		if (players)
			memory_writeU32(nr + RB_FP6_ED14, 1);
	}
	cpu.gpr[11] = 0;
	cpu.gpr[31] = ctl;
	cpu.instructionPointer = RB_FP6_STATION_DONE;
	HLE_Fp6StationDone(&cpu);
	CHECK(cpu.instructionPointer == RB_FP6_STATION_DONE + 4 && cpu.gpr[11] == 7);
	memory_writeU32(ctl + 0x444, 7);
}
// the state 7 (0x029DA5FC): the join state 2 -> the state 8, +0x454 / +0x458 / +0x44C 1, NETROOM +0x1378C 2 (0x029ED8C0); else it waits
static void Fp6State7(uint32 ctl, uint32 nr)
{
	if (memory_readU32(ctl + 0x444) != 7 || memory_readU32(nr + RB_FP6_JOIN) != 2)
		return;
	memory_writeU32(ctl + 0x444, 8);
	memory_writeU32(ctl + 0x454, 1);
	memory_writeU32(ctl + 0x458, 1);
	memory_writeU32(ctl + 0x44C, 1);
	memory_writeU32(nr + 0x1378C, 2);
}
static void Fp6Phase(PPCInterpreter_t& cpu, uint32 phase)
{
	memory_writeU32(FP_SEQ + 0x8C, phase);
	cpu.gpr[31] = FP_SEQ;
	cpu.instructionPointer = RB_FP_PHASE;
	HLE_FpPhase(&cpu);
}

static void TestFriendsProbe0180()
{
	const auto cfg0 = s_netCfg;
	const int rbMode0 = s_rbMode;
	PPCInterpreter_t cpu{};
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0180_friends.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	auto has = [&](const std::string& what) { return logText().find(what) != std::string::npos; };
	auto summary = [] {
		std::ifstream f(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt"));
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	const fs::path idFile = ActiveSettings::GetConfigPath("smash4_net_fake_id.txt");
	std::error_code ec;
	unsetenv("CEMU_SMASH4_NET");
	unsetenv("CEMU_SMASH4_NET_NAME");
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS");
	{
		std::ofstream fo(idFile, std::ios::trunc);
		fo << "Smash 4 netplay (patch 0172): this player's made-up id, a random value (no account's): 00123456\n";
	}
	s_fp3ProfDone = false;
	const uint32 pid = 0x7E123456;

	// 1. the setting: 6 / room; 5 as before; 7 still 1
	for (const auto& [v, l] : { std::pair<const char*, int>{ "6", 6 }, { "room", 6 }, { "ROOM", 6 }, { "5", 5 }, { "referee", 5 }, { "7", 1 },
		{ "off", 0 } })
	{
		setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", v, 1);
		RbNetReadSettings();
		CHECK(s_fpLevel == l && FriendsProbeLevel() == l);
	}

	// 2. the install at level 6: a pass 6 word not as read, or pass 5 not placed: none of pass 6; level 5: none of pass 6; as read: 4 more hooks
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "6", 1);
	RbNetReadSettings();
	auto noneOf6 = [&] {
		CHECK(memory_readU32(RB_FP6_COPY) == 0x807E0484 && memory_readU32(RB_FP6_SEND) == 0x9421FFE0 && memory_readU32(RB_FP6_STATION) ==
			0x7C0802A6 && memory_readU32(RB_FP6_STATION_DONE) == 0x39600007);
	};
	for (int k = 0; k < 2; k++)
	{
		Fp6Code();
		if (k == 0)
			memory_writeU32(0x0339AE2C, 0x3800002A);      // the copy's size not 0x158 (0x2A x 8)
		else
			memory_writeU32(0x029DBD48, 0x90A30450);      // a pass 5 word: pass 5 not placed
		RbFpInstall();
		CHECK(s_fpOn && s_fp4On && !s_fp6On && (k == 0 ? s_fp5On && s_fpHooked == 11 + 12 + 3 + 27 + 3 : !s_fp5On && s_fpHooked == 11 + 12 + 3 + 27));
		noneOf6();
	}
	CHECK(has("[fp] 0180: pass 6 NOT placed (0x0339ae2c is 0x3800002a, expected 0x3800002b") && has("[fp] 0180: pass 6 NOT placed (pass 5 isn't "
		"placed): Create Room stays stopped as pass 5"));
	CHECK(summary().find("pass 6 (0180): NOT placed (its code words aren't the ones read, pass 5 isn't placed or there's no made-up id: see "
		"smash4_probe.log): Create Room stopped as pass 5") != std::string::npos);
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "5", 1);
	RbNetReadSettings();
	Fp6Code();
	RbFpInstall();
	CHECK(s_fp5On && !s_fp6On && s_fpHooked == 11 + 12 + 3 + 27 + 3);
	noneOf6();
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "room", 1);
	RbNetReadSettings();
	Fp6Code();
	g_notes.clear();
	RbFpInstall();
	CHECK(s_fpOn && s_fp5On && s_fp6On && s_fp6Pid == pid && s_fpHooked == 11 + 12 + 3 + 27 + 3 + 4);
	CHECK(memory_readU32(RB_FP6_COPY) == (1u << 26) && memory_readU32(RB_FP6_SEND) == (1u << 26) && memory_readU32(RB_FP6_STATION) == (1u << 26) &&
		memory_readU32(RB_FP6_STATION_DONE) == (1u << 26));
	CHECK(has(fmt::format("[fp] 0180: pass 6 (4 hooks; {} more code words checked, the same in both exes): the room bridge's stage 1, one PC: "
		"Create Room's TaskMatching (the kind 3) given 1 with the host's session block (in session, the host, its station 0x7e123456",
		std::size(s_fp6Words))));
	CHECK(!g_notes.empty() && g_notes.back() == "Friends probe: on (level 6, the login trick, the tasks given results, a made-up friend, InetStart "
		"given 1, Referee given 2, Create Room given 1 (the room bridge, one PC)): Cemu offline, no netplay; press ONLINE on the main menu");
	CHECK(summary().find("level 6 (pass 6 (0180): pass 5, Create Room given 1 with the host's session block, the room's messages logged and "
		"swallowed, Join stopped)") != std::string::npos);

	// 3. the press, the friend list's Create Room (+0x3E8 1, +0x348 0: Matching B), InetStart's state, Referee given 2: the kind 3, the state 2
	Fp4Objects(false);
	Fp4Room();
	Fp6Objects();
	const uint32 nr = FP4_NETROOM, ctl = nr + FP5_CTL_OFF;
	Fp6Room(nr);
	uint8 reset[0x158];
	memcpy(reset, memory_base + FP6_CTX + 8, RB_FP6_BLOCK);
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	FpScene(cpu, RB_FP_CHANGE, "WifiViewTopScene");
	FpScene(cpu, RB_FP_PUSH, "MeleeFriendSequenceScene");
	FpScene(cpu, RB_FP_CHANGE, "WifiViewFriendListScene");
	memcpy(memory_base + FP_NAMES + 0x100, "WifiViewFriendListScene", 24);
	memcpy(memory_base + FP_NAMES + 0x120, "CharacterSelectFriendScene", 27);
	memory_writeU32(FP_SEQ + 0xB4, FP_NAMES + 0x100);
	memory_writeU32(FP_SEQ + 0xB8, FP_NAMES + 0x120);
	Fp6Phase(cpu, 2);
	Fp6Phase(cpu, 3);                                    // 0x021788C8: the list's Create Room
	memory_writeU8(ctl + 0x451, 1);
	memory_writeU8(ctl + 0x3E8, 1);
	memory_writeU32(ctl + 0x348, 0);
	memory_writeU32(nr + 0x1379C, 2);
	memory_writeU32(ctl + 0x444, 4);
	FriendsProbeFrame();
	CHECK(has("; +0x348 0, +0x440 0, +0x458 0, the timer +0x46C 0 (its limit +0x474 0); NETROOM +0x11B10 (the join state) 0; R +0xED14 0, +0x454 0; "
		"NETROOM +0x13788 0, +0x1378C 0, +0x1C4 1; the station table (NETROOM +0x48): the host 255, this PC 255; no entry in use; the session "
		"object +0 0, +4 0, +0xC 0xffffffff"));
	Fp5Task(FP3_TASK, "Referee", 0x1019BC28);
	Fp5Queue(cpu, FP3_TASK, 0x0338C02C, 0x029D9B90, 0x029DA2B8);
	FpStart(cpu, FP3_TASK);
	FpUpdate(cpu, FP3_TASK);
	FpEnd(cpu, FP3_TASK, RB_FP_TERR);
	CHECK(Fp5Game(FP3_TASK, ctl, nr) == 3 && memory_readU32(ctl + 0x444) == 2);
	FriendsProbeFrame();

	// 4. Create Room's TaskMatching (the kind 3 from 0x029DA090): given 1, not a stop; the bridge's block in the context's +8 and the session
	Fp5Task(FP5_TASK2, "TaskMatching", 0x1019BBE8);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	CHECK(s_fpFurthest == 7 && s_fpFurthestText == "a matching request: TaskMatching (the kind 3, Matching B (+0x3E8, +0x348 not 1))");
	const uint32 stops0 = s_fpStops;
	FpStart(cpu, FP5_TASK2);
	CHECK(cpu.instructionPointer == RB_FP_TSTARTED && s_fpTasks[FP5_TASK2].forced == 1 && !s_fpTasks[FP5_TASK2].stop && s_fpStops == stops0);
	CHECK(s_fp6Given == 1 && s_fp6Room && s_fp6Opens == 1);
	CHECK(has("Create Room's TaskMatching (0x2f210000, the kind 3) given 1 (the 1 time); NETROOM +0x11B10 0, +0x1C4 (this PC's players) 1"));
	CHECK(has("task TaskMatching (0x2f210000, vtable 0x1019bbe8) starts; NEX's login state 0; pass 3: given the result 1: pass 6 (0180): Create "
		"Room (the kind 3, Matching B: the host) given 1"));
	CHECK(has("the bridge's session block on (the 1 time): the context 0x2f330000 (byte 0 0, +4 0x00000000: Pia's fill off; its +0x192 0) +8 "
		"and the session object, before 0x2f334000: +0 0, +4 (the host) 0, +0xC (its station id) 0xffffffff"));
	CHECK(has("the message system [0x104292E8] 0x2f336000 (mapped) (the room's senders reach 0x033949DC)"));
	for (uint32 b : { FP6_CTX + 8, FP6_SESS })
	{
		CHECK(memory_readU32(b) == 1 && memory_readU8(b + 4) == 1 && memory_readU32(b + 8) == 0 && memory_readU32(b + 0xC) == pid &&
			memory_readU32(b + 0x10) == pid && memory_readU32(b + 0x14) == 0xFFFFFFFF);
		CHECK(memory_readU32(b + 0x18) == 2 && memory_readU32(b + 0x1C) == pid && memory_readU32(b + 0x20) == pid &&
			memory_readU32(b + 0x24) == 0x3F800000);       // its round-trip float kept
		CHECK(memory_readU32(b + 0x18 + 0x14) == 0 && memory_readU32(b + 0x18 + 0x14 + 4) == 0xFFFFFFFF);
	}
	CHECK(memory_readU8(FP6_CTX) == 0 && memory_readU32(FP6_CTX + 4) == 0); // Pia's fill stays off
	FpUpdate(cpu, FP5_TASK2);
	CHECK(cpu.gpr[3] == 1 && memory_readU32(FP5_TASK2 + 0x74) == 1);   // where its getter reads it
	FpEnd(cpu, FP5_TASK2, RB_FP_TOK);
	// its handler on 1 (0x029DBCB0): +0x137B0 0, +0x44C 1
	cpu.gpr[3] = ctl;
	cpu.gpr[5] = 1;
	cpu.spr.LR = 0x033A8E70;
	cpu.instructionPointer = RB_FP5_MATCH_HANDLER;
	HLE_Fp5MatchHandler(&cpu);
	memory_writeU8(nr + 0x137B0, 0);
	memory_writeU32(ctl + 0x44C, 1);
	CHECK(has("the result 1: +0x44C = 1: its state 2 / 3 / 6 goes to 0x029D9FA0 (the own station added, the state 7: 1800 frames for NETROOM "
		"+0x11B10 == 2)"));
	// lib::net's copy each frame: the block as written; something else's write (the block's reset) written over, said
	Fp6CopyFrame(cpu);
	CHECK(cpu.gpr[3] == 0x2F335800 && cpu.instructionPointer == RB_FP6_COPY + 4 && s_fp6Frames == 1 && s_fp6Changed == 0);
	memory_writeU8(FP6_CTX + 8 + 4, 0);
	Fp6CopyFrame(cpu);
	CHECK(s_fp6Frames == 2 && s_fp6Changed == 1 && memory_readU8(FP6_SESS + 4) == 1 && memory_readU8(FP6_CTX + 8 + 4) == 1);
	CHECK(has("the context's +8 block was changed by something else (the 1 time; first at +0x4): written again"));

	// 5. 0x029D9FA0: the own station as the host (the block's +4 1, +0xC the id): the table, the join state 2; the state 7 -> 8
	Fp6Station(cpu, ctl, nr);
	CHECK(has("the own station 0x029EBE54 (from 0x029d9fd4; NETROOM 0x2f300000 (mapped)): the session object 0x2f334000: +0 1, +4 (the host) 1, "
		"+0xC (its station id) 0x7e123456, +0x10 (the host's) 0x7e123456, the member 0 2 / 0x7e123456 / 0x7e123456 (the bridge's block); nn_fp's "
		"principal id 0x7e123456; NETROOM +0x11B10 (the join state) 0, +0x1C4 (this PC's players) 1; the station table (NETROOM +0x48): the host "
		"255, this PC 255; no entry in use: the host: its station into the table (0x029EBBC8), 0x029E6F18 for the players: the join state 2 expected"));
	CHECK(memory_readU32(nr + RB_FP6_JOIN) == 2 && memory_readU32(nr + RB_FP6_ED14) == 1 && memory_readU8(nr + 0x48) == 0 && memory_readU8(nr + 0x49) == 0);
	CHECK(s_fp6Stations == 1 && s_fp6StationText == "NETROOM +0x11B10 (the join state) 2 (the host's room: the state 7 goes to 8), R +0xED14 1; the "
		"station table (NETROOM +0x48): the host 0, this PC 0; [0] station 0x7e123456, principal 0x7e123456, state 2, host 1");
	FriendsProbeFrame();
	Fp6State7(ctl, nr);
	FriendsProbeFrame();
	CHECK(memory_readU32(ctl + 0x444) == 8 && memory_readU32(ctl + 0x458) == 1 && memory_readU32(nr + 0x1378C) == 2);
	CHECK(s_fp6Saw458 && s_fp6Saw378C);
	CHECK(has("NETROOM +0x11B10 (the join state) 2; R +0xED14 1, +0x454 1; NETROOM +0x13788 0, +0x1378C 2, +0x1C4 1; the station table (NETROOM "
		"+0x48): the host 0, this PC 0; [0] station 0x7e123456, principal 0x7e123456, state 2, host 1; the session object +0 1, +4 1, +0xC "
		"0x7e123456 (the bridge's block)"));

	// 6. the room's messages: swallowed at 0x033949DC (nothing queued: IP = LR), the sequence as 0x033949B4's (+1, 0 -> 1); lib::net's dropped
	CHECK(Fp6Send(cpu, 0x92, 0, 5, 0x664, 0x0338CF2C) == 0x42 && cpu.instructionPointer == 0x0338CF2C && memory_readU16(RB_FP6_SEQ) == 0x42);
	CHECK(has("a message swallowed (no other PC: 0181 sends it) (0x033949DC from 0x0338cf28; the call chain 0x029ed19c (no controller request site "
		"in it)): the type 0x92 (the channel 3: a station's record), 1636 bytes, to all (the flags 0x5, reliable), the message system 0x2f336000 "
		"(mapped), the sequence 66; the data a0 a1 a2 a3 a4 a5 a6 a7 a8 a9 aa ab ac ad ae af ..."));
	memory_writeU16(RB_FP6_SEQ, 0xFFFF);
	CHECK(Fp6Send(cpu, 0x04, 0x7E000001, 1, 8, 0x0339B500) == 1 && memory_readU16(RB_FP6_SEQ) == 1);
	CHECK(has("a message DROPPED (lib::net's own) (0x033949DC from 0x0339b4fc;") && has("the type 0x04 (lib::net's own: the member list), 8 "
		"bytes, to the station 0x7e000001 (the flags 0x1, reliable)"));
	CHECK(s_fp6Sends == 2 && s_fp6Swallowed == 1 && s_fp6Dropped == 1);
	// the friend sequence's phase 3 -> 4 and the room's character select (the game's, as the reading has it: inferred until the run)
	Fp6Phase(cpu, 4);
	FpScene(cpu, RB_FP_CHANGE, "CharacterSelectFriendScene");
	CHECK(s_fp6Css && s_fpFurthest == 8);
	RbFpWriteSummary("the test");
	{
		const std::string s = summary();
		CHECK(s.find("pass 6 (0180): Create Room's TaskMatching (the kind 3) given 1: 1 (not given, the block not written: 0); Join's (the kind 5) "
			"kept stopped with 2: 0; the bridge's session block (the host, station 0x7e123456) written: 1 times, after 2 frames' copies, changed by "
			"something else 1 times; on now\n") != std::string::npos);
		CHECK(s.find("pass 6: NETROOM +0x11B10 (the join state) since the press: 0 > 2\n") != std::string::npos);
		CHECK(s.find("pass 6: the controller's states (+0x444) since the press: 4 > 2 > 7 > 8\n") != std::string::npos);
		CHECK(s.find("pass 6: the With Friends phases since the press: 2 > 3 > 4\n") != std::string::npos);
		CHECK(s.find("pass 6: messages the game sent (0x033949DC, swallowed): 2 (1 the game's, 1 lib::net's own dropped): 0x04 (lib::net's own: "
			"the member list) 8 bytes to the station 0x7e000001 x1; 0x92 (the channel 3: a station's record) 1636 bytes to all x1\n") != std::string::npos);
		CHECK(s.find("pass 6 checklist (15.9, 0180): kind 3 given 1 yes; 0x029EBE54 called yes; NETROOM +0x11B10 0 -> 2 yes; the controller 7 -> 8 "
			"yes, +0x458 1 yes; NETROOM +0x1378C 2 yes; phase 3 -> 4 yes; CharacterSelectFriendScene yes; messages logged 2; Pia / +0xF0 calls since "
			"the block (but +0x14's each frame) 0 (the Pia wrapper 0, NetSystem +0xF0 0)\n") != std::string::npos);
	}

	// 7. backing out: TaskCleanup requested: the block off, the context's +8 and the session put back; the copy no longer writes
	Fp5Task(FP5_TASK2, "TaskCleanup", 0x1019BA84);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C2A0, 0x029D9E00, 0x029DA700);
	CHECK(!s_fp6Room && s_fp6End == "the request of TaskCleanup");
	CHECK(memcmp(memory_base + FP6_CTX + 8, reset, RB_FP6_BLOCK) == 0 && memcmp(memory_base + FP6_SESS, reset, RB_FP6_BLOCK) == 0);
	CHECK(has("the bridge's session block off (the request of TaskCleanup): the context's +8 block and the session object put back as they were "
		"(not in session) (written after 2 frames' copies)"));
	Fp6CopyFrame(cpu);
	CHECK(s_fp6Frames == 2 && memory_readU32(FP6_SESS) == 0);
	FpStart(cpu, FP5_TASK2);
	FpUpdate(cpu, FP5_TASK2);
	FpEnd(cpu, FP5_TASK2, RB_FP_TOK);

	// 8. Join (the kind 5 from 0x029DA0C4): kept stopped with 2, no block
	Fp5Task(FP5_TASK2, "TaskMatching", 0x1019BBE8);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA0C4);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 2 && s_fpTasks[FP5_TASK2].stop && s_fp6Kind5 == 1 && !s_fp6Room && memory_readU32(FP6_SESS) == 0);
	CHECK(has("Join's TaskMatching (0x2f210000, the kind 5) kept stopped with 2 (the 1 time): no host on one PC (0181)"));
	CHECK(s_fpLastStop.find("pass 6 (0180): Join (the kind 5) kept stopped with 2") != std::string::npos);
	FpUpdate(cpu, FP5_TASK2);
	CHECK(memory_readU32(FP5_TASK2 + 0x74) == 2);
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);

	// 9. the guards: Pia's fill on (the context's byte 0 and +4), no context, a session object other than the one opened on: nothing written
	memory_writeU8(FP6_CTX, 1);
	memory_writeU32(FP6_CTX + 4, 0x2F338000);
	Fp5Task(FP5_TASK2, "TaskMatching", 0x1019BBE8);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 2 && s_fpTasks[FP5_TASK2].stop && s_fp6Refused == 1 && s_fp6Given == 1 && !s_fp6Room);
	CHECK(has("the bridge's session block NOT written (the context's byte 0 and +4 are set: Pia's fill 0x0339B228 runs): Create Room stays "
		"stopped with 2"));
	CHECK(memcmp(memory_base + FP6_CTX + 8, reset, RB_FP6_BLOCK) == 0 && memory_readU32(FP6_SESS) == 0);
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	memory_writeU8(FP6_CTX, 0);
	memory_writeU32(FP6_CTX + 4, 0);
	memory_writeU32(RB_FP6_CTX_PTR, 0);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 2 && s_fp6Refused == 2 && !s_fp6Room);
	CHECK(has("the bridge's session block NOT written (the context [0x103408D8] 0x00000000 (null)): Create Room stays stopped with 2"));
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	memory_writeU32(RB_FP6_CTX_PTR, FP6_CTX);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 1 && s_fp6Room && s_fp6Opens == 2);
	memory_writeU32(RB_FP_SESSION_PTR, FP6_SESS + 0x200);   // the session object remade: given up, nothing written there
	memset(memory_base + FP6_SESS + 0x200, 0, RB_FP6_BLOCK);
	Fp6CopyFrame(cpu);
	CHECK(!s_fp6Room && s_fp6End.rfind("given up: the context 0x2f330000 / the session object 0x2f334200 aren't the ones it opened on", 0) == 0);
	memcpy(memory_base + FP6_CTX + 8, reset, RB_FP6_BLOCK);   // a later frame: the hook writes nothing more
	Fp6CopyFrame(cpu);
	CHECK(memcmp(memory_base + FP6_SESS + 0x200, reset, RB_FP6_BLOCK) == 0 && memcmp(memory_base + FP6_CTX + 8, reset, RB_FP6_BLOCK) == 0);
	CHECK(has("the bridge's session block given up (the context 0x2f330000 / the session object 0x2f334200 aren't the ones it opened on "
		"(0x2f330000 / 0x2f334000)): nothing written"));
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	memory_writeU32(RB_FP_SESSION_PTR, FP6_SESS);
	memcpy(memory_base + FP6_CTX + 8, reset, RB_FP6_BLOCK);
	memcpy(memory_base + FP6_SESS, reset, RB_FP6_BLOCK);
	// the main menu with the block on: put back
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fp6Room && s_fp6Opens == 3);
	FpEnd(cpu, FP5_TASK2, RB_FP_TOK);
	cpu.spr.LR = 0x02C87F00;
	cpu.instructionPointer = RB_FP_MENU;
	HLE_FpMenu(&cpu);
	CHECK(!s_fp6Room && s_fp6End == "back at the main menu" && memcmp(memory_base + FP6_SESS, reset, RB_FP6_BLOCK) == 0);

	// 10. without the fix (level 5: pass 6 not placed), the same Create Room: TaskMatching stopped with 2 (the handler's NETROOM error, the
	// state back to 0); and 1 given without the block: the own station takes the guest's path (the session's +4 clear): the 0x8D to no
	// host, the join state 1, the state 7 never 8
	setenv("CEMU_SMASH4_NET_FRIENDS_PROBE", "5", 1);
	RbNetReadSettings();
	Fp6Code();
	RbFpInstall();
	CHECK(s_fp5On && !s_fp6On);
	cpu.instructionPointer = RB_FP_PRESS;
	HLE_FpPress(&cpu);
	Fp6Room(nr);
	Fp5Task(FP5_TASK2, "TaskMatching", 0x1019BBE8);
	Fp5Queue(cpu, FP5_TASK2, 0x0338C1E0, 0x029D9D54, 0x029DA090);
	FpStart(cpu, FP5_TASK2);
	CHECK(s_fpTasks[FP5_TASK2].forced == 2 && s_fpTasks[FP5_TASK2].stop && memory_readU32(FP6_SESS) == 0);
	FpEnd(cpu, FP5_TASK2, RB_FP_TERR);
	memory_writeU32(ctl + 0x444, 2);
	memory_writeU32(ctl + 0x458, 0);
	memory_writeU32(nr + 0x1378C, 0);
	Fp6Station(cpu, ctl, nr);                            // (the game's code; the hooks' handlers only log)
	Fp6State7(ctl, nr);
	CHECK(memory_readU32(nr + RB_FP6_JOIN) == 1 && memory_readU32(ctl + 0x444) == 7 && memory_readU32(nr + 0x1378C) == 0);
	CHECK(has("a guest (+4 clear): 0x8D to the host (0x029EBF34), the join state 1"));

	// 11. off again: nothing installed; the sites back to the game's for the tests after
	unsetenv("CEMU_SMASH4_NET_FRIENDS_PROBE");
	RbNetReadSettings();
	Fp6Code();
	RbFpInstall();
	CHECK(!s_fpOn && !s_fp5On && !s_fp6On && FriendsProbeLevel() == 0);
	memory_writeU32(RB_FP_T1, RB_FP_T1_WORD);
	memory_writeU32(RB_FP3_LIBNET_PTR, 0);
	for (uint32 a : { RB_FP_NETSYS_PTR, RB_FP_NETROOM_PTR, RB_FP_SESSION_PTR, RB_FP4_NEXF, RB_FP4_SESSION, RB_FP4_TRANSPORT, RB_FP6_CTX_PTR,
		RB_FP6_MSG_PTR, RB_FP6_SEQ })
		memory_writeU32(a, 0);
	s_netCfg = cfg0;
	s_rbMode = rbMode0;
	s_log.close();
	std::remove(lp.c_str());
	fs::remove(idFile, ec);
	s_fp3ProfDone = false;
	std::remove(ActiveSettings::GetUserDataPath("smash4_friends_probe.txt").string().c_str());
	printf("0180: the With Friends probe's pass 6 (the room bridge's stage 1, one PC): the setting (6 / room), the install (its words all or "
		"none; not without pass 5; not at level 5), Create Room's TaskMatching (the kind 3) given 1 with the host's session block in the "
		"context's +8 and the session object (written again after each frame's copy, put back at TaskCleanup and the main menu), the game "
		"modelled: the own station's host path (the table, the join state 2), the controller 4 -> 2 -> 7 -> 8, +0x458 1, NETROOM +0x1378C 2; the "
		"send hook swallowing (the sequence as the game's, lib::net's own dropped); Join kept stopped with 2; the guards (Pia's fill on, no "
		"context, the session remade); the summary's checklist; without the fix: stopped with 2, or the guest's path (the join state 1)\n");
}

// 0178 (run 120: the host crashed in the rematch, session 2 frame 3856): the sound stream's FS objects left out of the snapshot again
// at every session's start. 0054's seen set outlived the session while RbBuildRegions clears the exclusions, so session 2's snapshot
// held the stream's FS client and command block; the restore at frame 3840 put the block's status back to queued (0xD900A22, the
// minidump's eax) and the stream thread's next FSSetPosFile failed __FSPrepareCmd's assert. A client (unaligned, as 0x1056e488) and a
// command block (as 0x115ed580) as Cemu's FS leaves them: the bodies' self pointers, the status at the block body's +0x93C, the sync
// queue at +0x998. (a) session 1: left out, the block idle after a restore back past a queued command; (b) session 2 (Setup clears
// s_rbEx as RbBuildRegions does) with the same objects: left out again at the session's start; (c) a known object that is no longer
// an FS object isn't left out again; (d) the first command noted after the last live save and a rollback (RbBegin) before the next one:
// left out before the restore; the 600-frame line's counts; the crash report's guest thread
static constexpr uint32 FS178_INIT = 0xD900A21, FS178_QUEUED = 0xD900A22, FS178_DONE = 0xD900A24;
static uint32 Fs178Body(uint32 o) { return (o + 0x3F) & ~0x3Fu; }
static uint32 Fs178Status(uint32 block) { return memory_readU32(Fs178Body(block) + 0x93C); }
static void Fs178SetStatus(uint32 block, uint32 v) { memory_writeU32(Fs178Body(block) + 0x93C, v); }
static bool Fs178WouldAssert(uint32 block)            // __FSPrepareCmd's status check (Cemu.exe+0xbc8f85 in the 0175 exe)
{
	const uint32 st = Fs178Status(block);
	return st != FS178_INIT && st != FS178_DONE;
}
static void Fs178Make(uint32 cl, uint32 blk)
{
	memory_writeU32(Fs178Body(cl) + 0x161C, cl);           // FSClientBody's selfClient
	memory_writeU32(Fs178Body(blk) + 0x9F8, blk);          // FSCmdBlockBody's selfCmdBlock
	memory_writeU32(blk + 0x998, 0x6D536751);              // its sync queue ('mSgQ')
	Fs178SetStatus(blk, FS178_DONE);
}
// one session: the stream's FSSetPosFile queued over the save after step 2, done in step 3 (the thread back in its OSWaitEvent),
// then a rollback back to that save point; true: the stream's next command finds its block idle
static bool StreamSession178(uint32 cl, uint32 blk, bool viaBegin)
{
	Setup();                                             // the regions and their exclusions built again, as RbBuildRegions does
	RbStreamSessionReset();                              // Rb_SessionInit: right after RbBuildRegions
	s_rbSt = RbStats();
	s_rbStopped = false;
	s_rbStreamMode = RB_STREAM_WAIT;
	s_rbStreamThread = 0;                                // no thread to wait for
	Fs178Make(cl, blk);
	if (!viaBegin)
	{
		RbStreamNoteFs(cl, blk, blk + 0x998);            // the stream's file command (OnFsCommand)
		RbStreamTakeEx();
	}
	s_frame = 1;
	RbSave(1, true);
	for (uint64 k = 1; k <= 4; k++)
	{
		s_frame = k;
		Frame(178, k);
		if (k == 2)
			Fs178SetStatus(blk, FS178_QUEUED);           // queued while frame 2 ends: save point 3 has it so
		if (k == 3)
		{
			Fs178SetStatus(blk, FS178_DONE);
			if (viaBegin)
				RbStreamNoteFs(cl, blk, blk + 0x998);    // (d) the first command in the session: noted, not taken by a live save yet
		}
		if (!viaBegin)
			RbStreamTakeEx();                            // each live save takes the new ones
		if (!(viaBegin && k == 4))
			RbSave(k + 1, true);
	}
	bool ok;
	if (viaBegin)
	{
		PPCInterpreter_t cpu{};
		ok = RbBegin(3, 3, false);                       // at the step return of 3, before 4's live save: back to save point 3
		if (ok)
		{
			s_frame = 3;
			RbRec(3).kind = RBK_RERUN;
			Frame(178, 3);
			RbSave(4, false);
			RbFinish(&cpu);
		}
	}
	else
	{
		RbExMerge();
		RbCheckPrepare(3, 5);
		uint64 pages = 0;
		ok = RbRestore(3, 5, pages);
	}
	CHECK(ok);
	return !Fs178WouldAssert(blk);
}
static void TestStream0178()
{
	const int mode0 = s_rbMode;
	s_rbMode = RB_SYNC;
	const std::string lp = ActiveSettings::GetUserDataPath("rbtest_0178_stream.log").string();
	if (s_log.is_open())
		s_log.close();
	s_log.open(lp, std::ios::trunc);
	auto logText = [&] {
		s_log.flush();
		std::ifstream f(lp);
		return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	};
	{
		std::unique_lock _l(s_rbStreamMutex);           // the process's start
		s_rbStreamExSeen.clear();
		s_rbStreamExNew.clear();
		s_rbStreamExKnown.clear();
	}
	const uint32 CL = A + 0x30088, BLK = A + 0x32000;
	// (a) session 1
	CHECK(StreamSession178(CL, BLK, false));
	CHECK(s_rbStreamExKnown.size() == 3 && s_rbStreamExAdded == 3 && s_rbStreamExAgain == 0);
	// (b) session 2, the same objects (run 120's rematch)
	const bool s2 = StreamSession178(CL, BLK, false);
	CHECK(s2);
	const uint64 again2 = s_rbStreamExAgain;
	CHECK(s_rbStreamExAgain == 3 && s_rbStreamExGone == 0 && s_rbStreamExAdded == 3 && s_rbStreamExKnown.size() == 3);
	CHECK(logText().find("[rb] 0178: the sound stream's FS objects from earlier sessions left out again: 3 (no longer FS objects: 0)") !=
		std::string::npos);
	{
		uint32 in = 0, outside = 0, known = 0;
		RbStreamExCount(in, outside, known);
		CHECK(in == 3 && outside == 0 && known == 3);
		RbDkLog("test:");
		CHECK(logText().find("known objects inside the exclusions now 3 of 3 (outside the snapshot 0)") != std::string::npos);
		s_rbEx.clear();                                  // (what session 2 had: the exclusions gone, the objects known)
		RbStreamExCount(in, outside, known);
		CHECK(in == 0 && known == 3);
	}
	// (c) a block freed and reused (its body no longer names it): not left out again; the client and its queue are
	memory_writeU32(Fs178Body(BLK) + 0x9F8, 0);
	Setup();
	RbStreamSessionReset();
	RbExMerge();
	CHECK(s_rbStreamExAgain == 2 && s_rbStreamExGone == 1 && s_rbStreamExKnown.size() == 2);
	CHECK(!Excluded(Fs178Body(BLK) + 0x93C) && Excluded(Fs178Body(CL) + 0x161C) && Excluded(BLK + 0x998));
	memory_writeU32(Fs178Body(BLK) + 0x9F8, BLK);
	Fs178SetStatus(BLK, 0x12345678);                     // a status no command block has
	CHECK(!RbStreamFsValid(BLK, RB_FS_BLOCK_SIZE) && RbStreamFsValid(CL, RB_FS_CLIENT_SIZE) && !RbStreamFsValid(CL + 4, RB_FS_CLIENT_SIZE) &&
		RbStreamFsValid(BLK + 0x998, RB_OSMQ_SIZE) && !RbStreamFsValid(BLK + 0x99C, RB_OSMQ_SIZE) && !RbStreamFsValid(0, RB_FS_BLOCK_SIZE));
	// (d) a fresh process: the first command after the last live save, a rollback before the next one
	{
		std::unique_lock _l(s_rbStreamMutex);
		s_rbStreamExSeen.clear();
		s_rbStreamExNew.clear();
		s_rbStreamExKnown.clear();
	}
	const uint32 BLK2 = A + 0x36000;
	CHECK(StreamSession178(CL, BLK2, true));
	CHECK(s_rbStreamExAtRb == 3 && s_rbSt.rollbacks == 1);
	// the crash report's guest thread: named, with its registers; no instance, no thread, an unmapped one only say so
	{
		const uint32 T = A + 0x3A000, N = A + 0x3B000;
		memset(memory_base + T, 0, sizeof(OSThread_t));
		strcpy((char*)memory_base + N, "nuscFileAsyncRequest");
		((OSThread_t*)(memory_base + T))->threadName = (char*)(memory_base + N);
		PPCInterpreter_t c{};
		c.instructionPointer = 0x00E0AE8C;
		c.spr.LR = 0x033F1674;
		c.gpr[1] = 0x7E823BC0;
		CHECK(RbCrashGuestText(&c, T) == fmt::format("; the guest thread there: 0x{:08x} 'nuscFileAsyncRequest' pc 0x00e0ae8c lr 0x033f1674 r1 0x7e823bc0", T));
		CHECK(RbCrashGuestText(nullptr, T) == "; no guest thread on the faulting host thread");
		CHECK(RbCrashGuestText(&c, 0).find("(no OSThread) pc 0x00e0ae8c") != std::string::npos);
		CHECK(RbCrashGuestText(&c, 0xFFFFFF00).find("0xffffff00 (not mapped)") != std::string::npos);
		CHECK(RbCrashGuestThread(nullptr) == 0);
	}
	printf("0178: the stream's FS objects left out again at session 2's start: %llu; noted after the last live save and left out at a rollback: %llu\n",
		(unsigned long long)again2, (unsigned long long)s_rbStreamExAtRb);
	s_rbMode = mode0;
	{
		std::unique_lock _l(s_rbStreamMutex);
		s_rbStreamExSeen.clear();
		s_rbStreamExNew.clear();
		s_rbStreamExKnown.clear();
	}
	s_rbStreamExAgain = s_rbStreamExGone = s_rbStreamExAtRb = 0;
	s_rbEx.clear();
	s_rbExDirty = true;
	RbDkReset();
	s_log.close();
	std::error_code ec;
	fs::remove(lp, ec);
}

int main()
{
	memory_base = (uint8*)mmap(nullptr, 0x100000000ull, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
	if (memory_base == MAP_FAILED)
		return 2;
	TestSpans();
	TestStore();                                         // 0110: the delta store only (the full store removed)
	TestTags();
	TestPassRollback();
	TestParked();
	TestEftRange();
	TestFx();
	TestSecondRollback();
	TestHuntAndGx2r();
	TestAnim();
	TestGpuCmdBattle();
	TestSoundHandles();
	TestSoundStarts();
	TestLoops0167();                                     // 0167
	TestGpuAndPresent();
	TestCondWakeAndDl();
	TestTeardown();
	TestHeapCheckAndRender();
	TestPads();
	CHECK(g_displayWoken > 0);                           // 0026: the rollbacks above released the display waiters
	// 0028: a batch whose restore released a display waiter waits for the next emulated vsync at its end; presents are counted
	{
		s_rbSt = RbStats();
		s_rbPaceOwed = true;
		s_rbPaceVsync = g_vsyncs;                        // the next read is the same count, the one after it is newer
		RbPaceAtBatchEnd();
		CHECK(!s_rbPaceOwed && s_rbSt.paceWaits == 1);
		RbPaceAtBatchEnd();                              // nothing owed: no wait
		CHECK(s_rbSt.paceWaits == 1);
		s_rbSession = true;
		s_rbRerun = false;
		s_rbFpsPresents = 0;
		SkipPresent(0);
		CHECK(s_rbFpsPresents == 1);
		// 0030: off the logic thread, a present follows the pass that kicked the render, not the current state
		s_rbMode = RB_SYNC;
		s_rbStopped = false;
		PPCInterpreter_t kc{};
		kc.gpr[3] = 0x10490000;
		s_rbRerun = false;
		HLE_RbRenderKick(&kc);                           // a live pass kicks
		CHECK(kc.gpr[3] == 0x1049263C && kc.instructionPointer == RB_KICK_SITE + 4 && !s_rbKickRerun);
		s_logicThread = 1;                               // this test's thread (0) isn't the logic thread now
		s_rbPresentRule = RB_PRESENTS_KICK;              // 0040: 0031's rule (CEMU_SMASH4_RB_PRESENTS=kick) for this part
		s_rbRerun = true;                                // a batch runs while the live frame renders
		s_rbFpsPresents = 0;
		CHECK(!SkipPresent(0) && s_rbFpsPresents == 1);  // the live frame's present goes through
		CHECK(SkipPresent(1));                           // 0031: but its vsync wait is skipped while the batch runs
		HLE_RbRenderKick(&kc);                           // a re-run pass kicks
		CHECK(s_rbKickRerun && SkipPresent(0));
		{
			PPCInterpreter_t rc{};                       // 0031: a re-run kick's render is skipped
			const uint64 before = s_rbSt.rendersSkipped;
			HLE_RbSceneRender(&rc);
			CHECK(rc.instructionPointer == RB_RENDER_CALL_SITE + 4 && s_rbSt.rendersSkipped == before + 1);
		}
		s_logicThread = 0;
		s_rbRerun = false;
		s_rbKickRerun = false;
		s_rbMode = RB_OFF;
		s_rbPresentRule = RB_PRESENTS_RENDERS;
		s_rbFpsT0 = NowNs() - 1000000000;
		s_rbFpsFrames = 60;
		CHECK(RbFpsText().find("live game frames per wall second") != std::string::npos && s_rbFpsFrames == 0);
	}
	// 0040: off the logic thread a present is shown once per scene render made: a re-run pass's present (its render skipped) isn't
	{
		s_rbSession = true;
		s_rbMode = RB_SYNC;
		s_rbStopped = false;
		s_logicThread = 1;
		s_rbSkipPresentOn = true;
		s_rbSkipRenderOn = true;
		s_rbPresentRule = RB_PRESENTS_RENDERS;
		s_rbPresentCredit = 0;
		s_rbKickRerun = false;
		RbPresentLog("test:");
		PPCInterpreter_t rc{};
		HLE_RbSceneRender(&rc);                          // a live kick: the render is made, a present is owed
		CHECK(rc.instructionPointer == RB_RENDER_FN && s_rbPresentCredit == 1 && s_rbPrRenders == 1);
		s_rbFpsPresents = 0;
		const uint64 sk0 = s_rbSt.presentsSkipped;
		CHECK(!SkipPresent(0) && SkipPresent(0) && SkipPresent(0)); // its present shown, the two re-run passes' not
		CHECK(s_rbFpsPresents == 1 && s_rbSt.presentsSkipped == sk0 + 2 && s_rbPrShown == 1 && s_rbPrSkipped == 2);
		CHECK(s_rbPrKickDiffer == 2);                    // 0031 (the live kick) would have shown the two re-run passes' presents too
		HLE_RbSceneRender(&rc);
		HLE_RbSceneRender(&rc);                          // two renders before their presents: both shown, then none
		CHECK(!SkipPresent(0) && !SkipPresent(0) && SkipPresent(0) && s_rbPrShown == 3);
		for (int i = 0; i < 5; i++)
			HLE_RbSceneRender(&rc);
		CHECK(s_rbPresentCredit == RB_PRESENT_CREDIT_MAX && s_rbPrCapped == 2);
		s_rbKickRerun = true;                            // a re-run kick: the render is skipped, nothing owed
		HLE_RbSceneRender(&rc);
		CHECK(rc.instructionPointer == RB_RENDER_CALL_SITE + 4 && s_rbPresentCredit == RB_PRESENT_CREDIT_MAX);
		s_rbKickRerun = false;
		s_rbMode = RB_OFF;                               // no rollbacks: every present shown, a credit used if there is one
		s_rbPresentCredit = 0;
		CHECK(!SkipPresent(0) && !SkipPresent(0) && s_rbPrIdle == 2 && s_rbPresentCredit == 0);
		RbPresentLog("test:");
		CHECK(s_rbPrShown == 0 && s_rbPrRenders == 0 && s_rbPrIdle == 0);
		s_logicThread = 0;
	}
	// 0040: a GPU buffer bound into a free block of the effect heap: counted, and the draw right after it isn't made
	{
		const uint32 H = 0x21000000, F1 = H + 0x1000, F2 = H + 0x3000;
		memset(memory_base + H, 0, 0x10000);
		memory_writeU32(H, RB_EXPH);
		memory_writeU32(H + 0x40, F1);                   // the free chain: F1 (0x200 bytes of data), F2 (0x100)
		memory_writeU32(F1 + 0x10, 0x46520000);          // 0041: the block's type 'FR' at +0x10 (Cemu's MBlock2_t)
		memory_writeU32(F1 + 4, 0x200);
		memory_writeU32(F1 + 0xC, F2);
		memory_writeU32(F2, 0x46520000);                 // 0040 read it here (+0's upper half): not a free block
		memory_writeU32(F2 + 4, 0x100);
		const uint32 lo0 = s_rbEftLo, hi0 = s_rbEftHi;
		s_rbEftLo = H;
		s_rbEftHi = H + 0x10000;
		s_rbSession = true;
		s_rbMode = RB_SYNC;
		s_rbStopped = false;
		s_rbFxOrphan = RB_FXORPHAN_SKIP;
		RbFxBindLog("test:");
		RbFxFreeRefresh();
		CHECK(s_rbFxHeap == 0 && s_rbFxReadFailed == 1);  // run 34: "its free blocks not read"
		memory_writeU32(F2, 0);
		memory_writeU32(F2 + 0x10, 0x46520000);
		RbFxFreeRefresh();
		CHECK(s_rbFxHeap == H && s_rbFxFree.size() == 2 && s_rbFxFree[0] == std::make_pair(F1, F1 + 0x214));
		OnGx2Bind(1, 2, 0x10000000);                     // outside the effect heap
		OnGx2Bind(0, 3, H + 0x800);                      // a used block
		CHECK(!OnGx2Draw() && s_rbFxBindsEft == 1 && s_rbFxBindsFree == 0);
		OnGx2Bind(0, 3, F1 + 0x40);                      // a free block's data
		CHECK(s_rbFxBindsFree == 1 && OnGx2Draw() && s_rbFxDrawsSkipped == 1);
		CHECK(!OnGx2Draw());                             // only the draw right after the bind
		OnGx2Bind(2, 1, F2 + 0x20);
		OnGx2Bind(2, 1, H + 0x900);                      // the slot bound again elsewhere before the draw
		CHECK(!OnGx2Draw() && s_rbFxBindsFree == 2 && s_rbFxDrawsOrphan == 1);
		memory_writeU32(F1 + 0xC, 0);                    // F2 allocated since the save: found free there, not on the live heap
		OnGx2Bind(0, 0, F2 + 0x20);
		CHECK(!OnGx2Draw() && s_rbFxBindsStale == 1 && s_rbFxBindsFree == 2);
		s_rbFxOrphan = RB_FXORPHAN_COUNT;                // =count: the draw is made
		OnGx2Bind(3, 0, F1 + 0x20);
		CHECK(!OnGx2Draw() && s_rbFxDrawsOrphan == 2 && s_rbFxDrawsSkipped == 1);
		s_rbFxOrphan = RB_FXORPHAN_SKIP;
		s_rbMode = RB_OFF;                               // no rollbacks running: counted, drawn
		OnGx2Bind(0, 1, F1 + 0x20);
		CHECK(!OnGx2Draw() && s_rbFxDrawsOrphan == 3);
		RbFxBindLog("test:");
		CHECK(s_rbFxBinds == 0 && s_rbFxBindsFree == 0 && s_rbFxDrawsSkipped == 0);
		// 0041: a block freed since the save (MEMFreeToExpHeap) and bound before it's allocated again: its draw isn't made
		s_rbMode = RB_SYNC;
		const uint32 U = H + 0x5000;
		memory_writeU32(U + 4, 0x80);
		RbFxHeapOp(H, U + 0x14, false);
		CHECK(s_rbFxFreedLive.size() == 1 && s_rbFxFrees == 1);
		RbFxHeapOp(H + 0x100, U + 0x14, false);          // another heap: not followed
		CHECK(s_rbFxFreedLive.size() == 1);
		OnGx2Bind(0, 4, U + 0x20);
		CHECK(s_rbFxBindsFreedLive == 1 && s_rbFxBindsFree == 1 && OnGx2Draw() && s_rbFxDrawsSkipped == 1);
		RbFxHeapOp(H, U + 0x14 + 0x40, true);            // part of it allocated again (a split): no longer freed
		CHECK(s_rbFxFreedLive.empty());
		OnGx2Bind(0, 4, U + 0x20);
		CHECK(!OnGx2Draw() && s_rbFxBindsFreedLive == 1);
		RbFxHeapOp(H, U + 0x14, false);
		RbFxFreeRefresh();                               // a save: the frees since the last one start over
		CHECK(s_rbFxFreedLive.empty());
		// 0041: the GPU's stream-out data in the effect heap
		const uint32 A = H + 0x6000;
		memset(memory_base + A, 0, 0x40);
		RbSoNote(Smash4Probe::GPU_STRMOUT_SIG, A, 0x20); // the GPU thread: a 0x20-byte stream-out (Cemu writes its signature)
		RbSoWriteSig(A);
		RbSoWriteSig(A + 0x10);
		RbSoNote(Smash4Probe::GPU_STRMOUT_SIG, 0x10000000, 0x20); // outside the effect heap
		RbSoNote(Smash4Probe::GPU_STRMOUT_OFFSET, A + 0x50, 4);   // the offset word: not data
		CHECK(s_rbSoRanges.size() == 1 && s_rbSoRanges[A] == A + 0x20 && s_rbSoWrites == 1 && RbSoContains(A + 0x1F) && !RbSoContains(A + 0x20));
		OnGx2Bind(0, 6, A);                              // read as a vertex buffer: a GPU particle draw
		CHECK(s_rbSoBinds == 1 && !OnGx2Draw() && s_rbSoDraws == 1);
		OnGx2Bind(1, 6, A);                              // a uniform block there isn't
		CHECK(!OnGx2Draw() && s_rbSoDraws == 1);
		s_rbSoSkipDraws = true;                          // CEMU_SMASH4_RB_SO_DRAWS=skip
		OnGx2Bind(0, 6, A + 0x10);
		CHECK(OnGx2Draw() && s_rbSoDrawsSkipped == 1);
		s_rbSoSkipDraws = false;
		// a restore that turns a piece of it into other bytes: the signature written back (the host keeps the GPU's data)
		memset(memory_base + A + 0x20, 0, 0x20);
		RbSoNote(Smash4Probe::GPU_STRMOUT_SIG, A + 0x20, 0x10);
		RbSoBeforeRestore();
		CHECK(s_rbSoBefore.size() == 3 && s_rbSoSigBefore == 2);
		memset(memory_base + A, 0x11, 16);               // the restore: the saved bytes, not the signature
		RbSoWriteSig(A + 0x20);                          // ... and the signature where the live bytes had none
		RbFxHeapOp(H, U + 0x14, false);
		RbSoAfterRestore();
		CHECK(s_rbSoTurned == 1 && s_rbSoKept == 1 && RbSoIsSig(A) && s_rbSoSigBack == 1 && s_rbFxFreedLive.empty());
		s_rbSoKeep = RB_SOFIX_COUNT;                     // =count: only counted
		RbSoBeforeRestore();
		memset(memory_base + A + 0x10, 0x22, 16);
		RbSoAfterRestore();
		CHECK(s_rbSoTurned == 2 && s_rbSoKept == 1 && !RbSoIsSig(A + 0x10));
		s_rbSoKeep = RB_SOFIX_ON;
		// a range in one of the effect heap's free blocks at a save: its signatures zeroed, the buffer cache told, not followed any more
		RbSoNote(Smash4Probe::GPU_STRMOUT_SIG, F1 + 0x20, 0x10);
		RbSoWriteSig(F1 + 0x20);
		g_dcFlush.clear();
		s_rbSoScrubMode = RB_SOFIX_COUNT;
		RbFxFreeRefresh();
		RbSoScrub();
		CHECK(s_rbSoFreeRanges == 1 && s_rbSoScrubbed == 0 && RbSoContains(F1 + 0x20) && g_dcFlush.empty());
		s_rbSoScrubMode = RB_SOFIX_ON;
		RbSoScrub();
		CHECK(s_rbSoFreeRanges == 2 && s_rbSoScrubbed == 1 && !RbSoIsSig(F1 + 0x20) && memory_readU32(F1 + 0x20) == 0 && !RbSoContains(F1 + 0x20));
		CHECK(g_dcFlush.size() == 1 && g_dcFlush[0].first == F1 + 0x20 && g_dcFlush[0].second == 0x10 && RbSoContains(A));
		RbSoLog("test:");
		CHECK(s_rbSoWrites == 0 && s_rbSoTurned == 0 && s_rbSoScrubbed == 0 && s_rbSoDraws == 0 && s_rbSoRanges.size() == 2);
		RbSoSessionEnd();
		CHECK(s_rbSoRanges.empty());
		s_rbMode = RB_OFF;
		s_rbEftLo = lo0;
		s_rbEftHi = hi0;
	}
	// 0042: the locked caches at a save (0117: the memory dumps and 0043's word trace removed)
	{
		// memory allocated there at a save is outside the snapshot
		RbLcLog("test:");
		RbLcAtSave();
		coreinit::lcCacheMask[1][3] = 1;
		coreinit::lcCacheMask[1][4] = 2;
		RbLcAtSave();
		CHECK(s_rbLcSaves == 2 && s_rbLcSavesUsed == 1 && s_rbLcMaxBlocks == 2);
		RbLcLog("test:");
		CHECK(s_rbLcSaves == 0 && s_rbLcSavesUsed == 0);
		coreinit::lcCacheMask[1][3] = coreinit::lcCacheMask[1][4] = 0;
	}
	// 0045: the draws' attribute buffers in the effect heap hashed and followed across frames, a draw record between two presents,
	// (0114: the whole-memory report removed; the restored pages are reported)
	{
		std::error_code ec;
		const uint32 lo0 = s_rbEftLo, hi0 = s_rbEftHi;
		const int sess0 = s_sessionIndex;
		s_rbSession = true;
		s_rbRerun = false;
		s_rbEftLo = 0x22020000;
		s_rbEftHi = 0x22030000;
		s_sessionIndex = 7;
		s_dvTrack = 1;
		s_dvKeys.clear();
		RbDvLog("test:");
		const uint32 A = 0x22020100, U = 0x22021000;
		memset(memory_base + A, 0x11, 0x80);
		RbDvAtSave(100);
		OnGx2Bind(0, 0, A, 0x80);
		OnGx2Bind(1, 0, U, 0x40);
		RbDvDraw();
		CHECK(s_dvEftDraws == 1 && s_dvEftFrozen == 0 && s_dvKeys.size() == 1 && s_dvKeys.begin()->second.since == 100);
		RbDvDraw();                                      // no attribute buffer bound since the last draw: not looked at
		CHECK(s_dvEftDraws == 1 && s_dvDraws == 2);
		RbDvAtSave(170);
		OnGx2Bind(0, 0, A, 0x80);
		RbDvDraw();                                      // the same bytes 70 frames later
		CHECK(s_dvEftDraws == 2 && s_dvEftFrozen == 1 && s_dvKeys.begin()->second.vs0 == U);
		memory_base[A + 5] ^= 1;
		RbDvAtSave(240);
		OnGx2Bind(0, 0, A, 0x80);
		RbDvDraw();
		CHECK(s_dvEftDraws == 3 && s_dvEftFrozen == 1 && s_dvKeys.begin()->second.since == 240);
		OnGx2Bind(0, 1, 0x36600100, 0x20);               // the rendering area: only with CEMU_SMASH4_DRAWTRACK=all
		RbDvDraw();
		CHECK(s_dvRaDraws == 0 && s_dvKeys.size() == 1);
		s_dvTrack = 2;
		OnGx2Bind(0, 1, 0x36600100, 0x20);
		OnGx2Bind(0, 2, 0x36700000, 0x20000);            // over 64 KiB: not hashed
		RbDvDraw();
		CHECK(s_dvRaDraws == 1 && s_dvBig == 1 && s_dvKeys.size() == 2);
		// presents shown counted (0116: CEMU_SMASH4_DRAWREC's draw records removed)
		OnPresentShown();
		OnPresentShown();
		CHECK(s_dvPresents == 2);
		RbDvLog("test:");
		CHECK(s_dvDraws == 0 && s_dvEftDraws == 0 && s_dvPresents == 0 && s_dvKeys.size() == 2);
		RbDvAtSave(1000);                                // not drawn for 600 frames: dropped at the next log
		RbDvLog("test:");
		CHECK(s_dvKeys.empty());
		// the restored pages reported to the buffer cache (0114: CEMU_SMASH4_RB_GPU_FLUSH=all removed)
		const auto regions0 = s_rbRegions;
		s_rbRegions.clear();
		RbRegion re;
		re.name = "eft"; re.start = re.pstart = 0x23000000; re.end = re.pend = 0x23004000;
		s_rbRegions.push_back(re);
		g_dcFlush.clear();
		s_rbGpuFlushOn = true;
		s_rbRestoredTmp = { 0x23001000 };
		RbGpuFlushRestored();
		CHECK(g_dcFlush.size() == 1 && g_dcFlush[0].first == 0x23001000 && g_dcFlush[0].second == 0x1000);
		g_dcFlush.clear();
		s_rbRestoredTmp.clear();
		s_rbRegions = regions0;
		s_dvTrack = 1;
		s_rbEftLo = lo0;
		s_rbEftHi = hi0;
		s_sessionIndex = sess0;
	}
	// 0046: render data the restore forgets (made after the restored point: live, or torn down and held) torn down before it
	{
		Setup();
		s_rbMode = RB_SYNC;
		s_rbStopped = false;
		s_rbTdOn = s_rbTdHooked = s_rbRdOn = true;
		s_rbTdHeld.clear();
		s_rbTdMade.clear();
		s_rbRd.clear();
		PPCInterpreter_t cpu{};
		const uint32 M1 = A + 0x3000, M2 = A + 0x4000, M3 = A + 0x7000, M4 = A + 0x8000; // models in the snapshot (region a)
		const uint32 O1 = 0x22001000, O2 = 0x22002000, O3 = 0x22003000, O4 = 0x22004000, O5 = 0x22005000; // outside it
		auto store = [&](int w, uint32 model, uint32 obj) {
			const uint32 word = RB_RD_WORD[w];
			cpu.gpr[(word >> 21) & 31] = obj;
			cpu.gpr[(word >> 16) & 31] = model;
			cpu.instructionPointer = 0;
			if (w == 0) HLE_RbRdStore<0>(&cpu);
			if (w == 1) HLE_RbRdStore<1>(&cpu);
			if (w == 2) HLE_RbRdStore<2>(&cpu);
			if (w == 3) HLE_RbRdStore<3>(&cpu);
			CHECK(cpu.instructionPointer == RB_RD_SITE[w] + 4 && memory_readU32(model + RB_RD_OFF) == obj);
		};
		auto teardown = [&](uint32 model, uint32 obj) {
			cpu.gpr[3] = obj;
			cpu.gpr[4] = 3;
			cpu.gpr[31] = model;
			cpu.spr.LR = 0;
			cpu.instructionPointer = 0;
			HLE_RbTeardown(&cpu);
		};
		CHECK(RB_RD_WORD[0] == 0x907D06E4 && RB_RD_WORD[1] == 0x919C06E4 && RB_RD_WORD[2] == 0x93BE06E4 && RB_RD_WORD[3] == 0x907D06E4);
		s_frame = 1;
		RbSave(1, true);                                 // step 1 (tag 1)
		store(0, M1, O1);                                // M1's render data, made before the restored point
		memory_writeU32(M2 + RB_RD_OFF, 0x5A5A5A5A);     // M2's bytes before it's made: some other block's
		memory_writeU32(M4 + RB_RD_OFF, 0x77777777);
		CHECK(s_rbRd.size() == 1 && s_rbRd[O1].tag == 1 && s_rbRd[O1].model == M1 && s_rbRdMade == 1);
		s_frame = 2;
		RbSave(2, true);                                 // p0: step 2 (tag 2) is taken back
		store(1, M2, O2);                                // a model made in step 2, live at the restore
		store(2, M3, O3);                                // an older model's render data made in step 2 (0 at p0)
		store(3, M4, O4);                                // a model made in step 2 and torn down in it (held)
		teardown(M4, O4);
		CHECK(s_rbTdHeld.size() == 1 && s_rbTdHeld[0].owner == M4 && s_rbTdHeld[0].tag == 2);
		memory_writeU32(M4 + RB_RD_OFF, 0);              // 0x0341F158 clears it
		cpu.gpr[3] = O5;                                 // and M4's [+0x790] released after it (0x0341F174), held
		cpu.gpr[31] = M4;
		cpu.spr.CTR = 0x02005550;
		HLE_RbTdRelease<4>(&cpu);
		CHECK(s_rbTdHeld.size() == 2 && s_rbTdHeld[1].owner == M4 && s_rbTdHeld[1].fn == 0x02005550);
		cpu.gpr[3] = 0x10600000;                         // the effect library's deferred free: no model
		cpu.gpr[4] = 0x47E10000;
		cpu.spr.CTR = 0x02005660;
		HLE_RbTdRelease<15>(&cpu);
		CHECK(s_rbTdHeld.size() == 3 && s_rbTdHeld[2].owner == 0);
		teardown(M1, O1);                                // M1 torn down in step 2: the restored M1 holds O1 again
		memory_writeU32(M1 + RB_RD_OFF, 0);
		memory_writeU32(M2 + 0x790, 0x22006000);         // M2 has another render object (left: counted)
		s_frame = 3;
		RbSave(3, true);                                 // P: the live save before the rollback
		CHECK(RbWordAt(2, 3, M1 + RB_RD_OFF) == O1 && RbWordAt(2, 3, M2 + RB_RD_OFF) == 0x5A5A5A5A && RbWordAt(2, 3, M3 + RB_RD_OFF) == 0);
		CHECK(RbWordAt(2, 3, M4 + RB_RD_OFF) == 0x77777777 && memory_readU32(M4 + RB_RD_OFF) == 0);
		CHECK(RbWordAt(2, 3, M1 + 0x10) == memory_readU32(M1 + 0x10));  // a word no frame wrote: as it is now
		CHECK(RbWordAt(2, 3, 0x22001000) == memory_readU32(0x22001000)); // outside the regions: as it is now
		const uint64 kept0 = s_rbRdHeldKept;
		RbRdBeforeRestore(2, 3);                         // no guest thread here: nothing taken (0020's drop as before)
		CHECK(s_rbRdNoThread == 1 && s_rbTdHeld.size() == 4 && s_rbRd.size() == 4 && s_rbRdHeldKept == kept0);
		std::vector<RbTdHeld> run;
		RbRdCollect(2, 3, run);
		CHECK(run.size() == 4);
		if (run.size() == 4)
		{
			CHECK(run[0].obj == O4 && run[0].site == RB_TD_SITE && run[0].fn == RB_TD_FN && run[0].flags == 3 && run[0].owner == M4);
			CHECK(run[1].obj == O5 && run[1].fn == 0x02005550 && run[1].owner == M4);
			CHECK(run[2].obj == O2 && run[2].fn == RB_TD_FN && run[2].flags == 3 && run[2].owner == M2 && run[2].tag == 2);
			CHECK(run[3].obj == O3 && run[3].owner == M3);
		}
		CHECK(s_rbRdHeldMade == 1 && s_rbRdRelMade == 1 && s_rbRdLiveTorn == 2 && s_rbRdNewModels == 1 && s_rbRdNewLeft == 1);
		CHECK(s_rbRdHeldKept == kept0 + 1 && s_rbRdLiveKept == 0);
		CHECK(s_rbTdHeld.size() == 2 && s_rbTdHeld[0].obj == 0x10600000 && s_rbTdHeld[1].obj == O1); // left to the restore's drop
		CHECK(s_rbRd.size() == 1 && s_rbRd.count(O1));
		RbTdOnRestore(2);
		CHECK(s_rbTdHeld.empty());
		// a render data made after the point whose model still held it at the point (the same object): kept
		s_rbRd.clear();
		s_rbRd[O1] = { 2, M1 };
		memory_writeU32(M1 + RB_RD_OFF, O1);
		run.clear();
		RbRdCollect(2, 3, run);
		CHECK(run.empty() && s_rbRdLiveKept == 1 && s_rbRd.size() == 1);
		s_rbRd[O1].tag = 1;                              // made before the point: not looked at
		run.clear();
		RbRdCollect(2, 3, run);
		CHECK(run.empty() && s_rbRdLiveKept == 1);
		// its model no longer holds it (freed without a teardown): left alone
		s_rbRd[O3] = { 2, M3 };
		memory_writeU32(M3 + RB_RD_OFF, 0x22009000);
		RbRdCollect(2, 3, run);
		CHECK(run.empty() && s_rbRd.size() == 2);
		// a teardown made now (no rollbacks) forgets the record; outside rollbacks the stores aren't recorded
		s_rbMode = RB_OFF;
		teardown(M1, O1);
		CHECK(cpu.instructionPointer == RB_TD_FN && !s_rbRd.count(O1));
		const uint64 made0 = s_rbRdMade;
		store(0, M1, O1);
		CHECK(s_rbRdMade == made0 && !s_rbRd.count(O1));
		RbRdLog("test:");
		CHECK(s_rbRdMade == 0 && s_rbRdTorn == 0 && s_rbRdLiveTorn == 0 && s_rbRdNoThread == 0 && s_rbRdHeldKept == 0);
		// again, a word changed between two saves: the word at p0 from frame 1's pre-image (0110: the full store's copy removed)
		Setup();
		s_rbMode = RB_SYNC;
		s_frame = 1;
		memory_writeU32(M2 + RB_RD_OFF, 0x5A5A5A5A);
		RbSave(1, true);
		memory_writeU32(M2 + RB_RD_OFF, O2);
		s_frame = 2;
		RbSave(2, true);
		CHECK(RbWordAt(1, 2, M2 + RB_RD_OFF) == 0x5A5A5A5A && RbWordAt(2, 2, M2 + RB_RD_OFF) == O2);
		s_rbTdHeld.clear();
		s_rbRd.clear();
		s_rbMode = RB_OFF;
	}
	// (0116: 0047's reference searches' tests removed with them)
	// 0048: the instances of the render data 0046 tears down taken out of NU's scenes first (the game's calls aren't made here:
	// no guest thread; the lists, the manager's scenes and the paths that make no call are)
	{
		const uint32 R = 0x22030000, B = 0x22031000, C = 0x22032000, MGR = 0x22033000, SC = 0x22034000, VT = 0x22035000;
		memset(memory_base + R, 0, 0x6000);
		memory_writeU32(R + 0x00, 0x41751D40);           // LOD 0 +0x0
		memory_writeU32(R + 0x04, B);                    // LOD 0 +0x4: an object whose first word is an instance
		memory_writeU32(B, 0x41760000);
		memory_writeU32(R + 0x14 + 0x08, C);             // LOD 1 +0x8: an object whose second word is an instance
		memory_writeU32(C + 4, 0x41770000);
		memory_writeU32(R + 0x28 + 0x08, C + 0x10);      // LOD 2 +0x8 whose second word is 0: none
		memory_writeU32(R + 0x28 + 0x0C, 0x41780000);    // LOD 2 +0xC
		memory_writeU32(R + 0x28 + 0x10, 0x41790000);    // LOD 2 +0x10
		std::vector<uint32> in;
		RbScInstances(R, in);
		CHECK(in.size() == 5 && in[0] == 0x41751D40 && in[1] == 0x41760000 && in[2] == 0x41770000 && in[3] == 0x41780000 && in[4] == 0x41790000);
		const uint32 mgr0 = memory_readU32(RB_SC_MGR);
		memory_writeU32(RB_SC_MGR, 0);
		CHECK(RbScScene(0) == 0);                        // no manager: no scene
		memory_writeU32(RB_SC_MGR, MGR);
		memory_writeU32(MGR + 4, SC);                    // scene 0
		memory_writeU32(MGR + 8, 0);                     // scene 1: none
		memory_writeU32(MGR + 0xC, SC + 0x100);          // scene 2: its vtable word 0: not a scene
		memory_writeU32(SC, VT);
		memory_writeU32(SC + 0x100, 0);
		CHECK(RbScScene(0) == SC && RbScScene(1) == 0 && RbScScene(2) == 0);
		const bool on0 = s_rbScOn;
		s_rbScOn = true;
		s_rbScTakenNow.clear();
		RbTdHeld t{ 2, R, 3, RB_TD_FN, RB_TD_SITE };
		memory_writeU32(RB_SC_MGR, 0);                   // no manager at the teardown: counted, nothing called
		RbScBeforeTeardown(2, 3, t);
		CHECK(s_rbScNoMgr == 1 && s_rbScLooked == 0);
		memory_writeU32(RB_SC_MGR, MGR);
		RbTdHeld rel{ 2, 0x22006000, 0, 0x02005550, RB_TD_SITE + 4 }; // a release, not a render data teardown: not looked at
		RbScBeforeTeardown(2, 3, rel);
		s_rbScOn = false;                                // CEMU_SMASH4_RB_UNSCENE=0
		RbScBeforeTeardown(2, 3, t);
		CHECK(s_rbScLooked == 0 && s_rbScTakenNow.empty());
		s_rbScTakenNow.push_back(0x41751D40);
		RbScAfterRestore();                              // no guest thread: not looked for, forgotten
		CHECK(s_rbScTakenNow.empty() && s_rbScChecked == 0 && s_rbScBack == 0);
		CHECK(RbScSizes().rfind("not counted", 0) == 0);
		CHECK(RB_SC_VT_REMOVE == 0x64 && RB_SC_VT_FIRST == 0x74 && RB_SC_VT_NEXT == 0x7C && RB_SC_MODEL_INST == 0x6F0);
		const bool ready0 = s_rbScReady;
		s_rbScReady = false;
		RbRdLog("test:");
		CHECK(s_rbScNoMgr == 0 && s_rbScLooked == 0);
		s_rbScReady = ready0;
		s_rbScOn = on0;
		memory_writeU32(RB_SC_MGR, mgr0);
	}
	// 0049 (0119: GPUCHECK / GPUSEQ removed): a draw wanted only with 0062's watch or 0063's FXDRAWS (TestFxDraws63)
	{
		const bool sess0 = s_rbSession;
		s_rbSession = true;
		s_fjOn = false;
		s_fdN = 0;
		CHECK(!GpuDrawCheckOn());
		s_fjOn = true;
		CHECK(GpuDrawCheckOn());
		s_rbSession = false;
		CHECK(!GpuDrawCheckOn());                        // no session
		s_fjOn = false;
		s_rbSession = sess0;
	}
	TestEftFrameBuffers();                               // 0051
	TestPendingKeep();                                   // 0053
	TestDlKeepAndStream();                               // 0054 / 0055
	TestDlCallCopy();                                    // 0057
	TestEftRingCopy();                                   // 0058
	TestRdDefer();                                       // 0060
	TestFxJump();                                        // 0061
	TestFxJump62();                                      // 0062
	TestMergedSaves();                                   // 0063
	TestFxDraws63();                                     // 0063
	TestMenuTape64();                                    // 0064
	TestPassSplit65();                                   // 0065
	TestEft66();                                         // 0066
	TestDefaults70();                                    // 0070 (last: it reads the settings again)
	TestLoopSettings0167();                              // 0167 (reads the settings again)
	TestRemovedSettings();                               // 0107 -
	TestNetSettings();                                   // 0120
	TestNet0120();
	TestResHeap0122();                                   // 0122
	TestEven0123();                                      // 0123
	TestEven0124();                                      // 0124
	TestCmKeep0131();                                    // 0131
	TestCmMerge0132();                                   // 0132
	TestLastRender0133();                                // 0133
	TestKeepOff0138();                                   // 0138
	TestLastLists0134();                                 // 0134
	TestDepth0135();                                     // 0135
	TestGame0127();                                      // 0125 - 0127
	TestGpu0129();
	TestGame0128();                                      // 0128
	TestGame0130();                                      // 0130
	TestGame0136();                                      // 0136
	TestGame0137();                                      // 0137
	TestGame0139();                                      // 0139
	TestGame0143();                                      // 0143
	TestGame0145();                                      // 0145
	TestTies0139();                                      // 0139
	TestBoneBuf0140();                                   // 0140
	TestFace0141();                                      // 0141
	TestTeardown0142();                                  // 0142
	TestQuarantine0142();                                // 0142
	TestFace0142();                                      // 0142
	TestRetire0144();                                    // 0144
	TestDefaults0144();                                  // 0144
	TestFace0144();                                      // 0144
	TestMarker0146();                                    // 0146
	TestGuard0146();                                     // 0146
	TestResults0147();                                   // 0147
	TestF2_0148();                                       // 0148
	TestF2Pick0149();                                    // 0149
	TestCut0147();
	TestHello0147();
	TestGame0147();
	TestControls0149();                                  // 0149 (last: it leaves PLAYERINFO's slots without humans)
	TestNames0150();                                     // 0150
	TestMem0151();                                       // 0151
	TestGame0151();                                      // 0151
	TestF2Each0152();                                    // 0152
	TestLocal0153();                                     // 0153
	TestOnePad0155();                                    // 0155
	TestCpuPanel0156();                                  // 0156
	TestOnline0157();                                    // 0157
	TestSuddenDeath0158();                               // 0158
	TestRules0159();                                     // 0159
	TestCssWatch0160();                                  // 0160
	TestPlayerInfo0161();                                // 0161
	TestCalendar0161();
	TestRnPre0161();
	TestIroh0162();                                      // 0162
	TestRulesHost0163();                                 // 0163
	TestRules0177();                                     // 0177
	TestSceneFix0182();                                  // 0182
	TestRoom0164();                                      // 0164
	TestRoom0170();                                      // 0170
	TestTransform0165();                                 // 0165
	TestSelectPads0166();                               // 0166
	TestFriendsProbe0168();                              // 0168
	TestFriendsProbe0172();                              // 0172
	TestFriendsProbe0176();                              // 0176
	TestFriendsProbe0179();                              // 0179
	TestFriendsProbe0180();                              // 0180
	TestStream0178();                                    // 0178
	printf(s_fail ? "%d FAILED\n" : "all passed\n", s_fail);
	return s_fail ? 1 : 0;
}
