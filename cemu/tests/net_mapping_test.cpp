// Stand-alone test of patch 0120's GekkoNet mapping (src/Cafe/Smash4/Smash4Net.cpp, docs/rollback-phase3.md "Stage 1"): a real
// GekkoStressSession (GekkoNet built from source on Linux) drives a fake game whose state is a counter folded with its inputs and
// whose checksum is that counter's, the way the probe's frame boundary does (Smash4Probe.cpp: RbNetBoundary / RbNetAfterSave):
// - Save / Load / Advance in GekkoNet's order: each update's Load and rolling Advances are one correction ending at the frame that
//   ran last, its live Advance is the next frame; every Save is answered (at once or at its frame's save), none left waiting
// - the token round trip: every Load hands back the token of the save held for its frame (the save point F0 + f + 1, its generation)
// - the inputs round trip: each rolling / live Advance carries the input given for its frame; the final state equals a run without
//   the session
// - the desync path: re-runs of one frame that change its checksum make GekkoNet report a desync at that frame (Game::Desync), and
//   the session ends
// - declined corrections answered from the held saves (no desync); a local game session's first save (frame -1, held)
// - a scripted event source: stalls (waited, timed out), a correction without the live input (AfterBatch), the order errors the
//   mapping refuses, the window
// 0125 (stage 2): two real GekkoGameSessions over loopback UDP (two threads, Smash4Net's Link), with and without the simulated
// link: every frame last run with its real inputs in the straight run's state (the pad records' frame tags tell the predictions);
// the recording played back (and a corrupted one caught); the hello / descriptor refusals, the barrier's timeout, a port taken; a
// desync found on both sides; a side that leaves; the pad record's codec
// 0128: a window of 0 asked for before the agreement (the probe's first boundary, before RB_FROM) is GekkoNet's from its first
// frame: no frame before "RB_FROM" runs on a prediction, no correction before it, none declined, the same states; the window back
// to 6 at "RB_FROM" reaches GekkoNet (frames run on a prediction after it)
// 0129: the replay mispredicting (a port's records late: corrections as a game session makes them, every frame still compared)
// 0130 (run 72): a recording of another build (its hello's patches / build differ) refused by default, played with
// replayAnyBuild (the keys let through logged, every frame still checked against the recording's checksums), still refused when
// the game's hashes, GekkoNet's commit, the protocol, the window, the input size, the seeds or the match differ
// 0145 (run 89): the delay rule's values (TestDelayRule0145: CEMU_SMASH4_NET_DELAY_MIN 2, the margin 2.4); the countdown (TestCountdown):
// two game sessions over loopback with no link, 40 ms and N12A's link, the hold (a stable round trip, the delay decided on both sides,
// the start agreed: the sides' first frames ms apart), the free countdown (every record before the control frame the filler, every
// port at rest, no stall, no correction), the lockstep span from the control frame (its stalls), against 0144's lockstep countdown
// 0173 (TestMesh0173): the hellos of a room of 3 - 4 PCs, the roster, the guests' reports and the mesh hello on the wire
// 0177 / 0181 (TestRulesTake0177): the rules' bytes, the guest's take; 0181: the music (+0xB0 - +0xB3) out of the compare (run 124's
// match 2, refused before: both play, the music named)
// 0186 (TestClock0186, TestPeersClock0186; run 129: the host choppier than the guest): the emulated vsync's timing modelled (Cemu's
// "match emulated display" ladder copied, on 60 / 120 / 144 / 165 / 240 Hz displays, against the even clock), a pass that runs late
// against its vsync (the repeats), auto's choice, the pacing on the clock (Smash4Net::ClockPacer with GekkoNet's advantage history: level,
// no hold, every frame even; 0125's holds); two real sessions paced through Game::PaceClock
// 0212 (TestOwnPacer0212, TestOwnModel0212, TestPeersOwn0212; logs0209: the host under 60 for the guest's lost frames): each PC its own
// 60 (CEMU_SMASH4_NET_PACE=own): OwnPacer's choices, the extra vsync's place, the lag meter; two PCs' main loops modelled (vsyncs, passes,
// lost vsyncs, GekkoNet's window and advantage, rollback batches at logs0209's costs): the PC at 60 never slowed whichever loses frames,
// the other catching up, 0186's even pacing slowing it, a PC that can't keep 60 (the window's waits spread by the stretch); two real
// sessions paced own and off
// 0231 (TestLingerOnFrames0231): the match's end lingering on the caller's passes (Config::lingerOnFrames, Session::Tick): End at once,
// the linger's 300 ms and 19 polls, the same match and recording as End's own linger; a Start, CutLinger, FinishLinger and the destructor
// during a linger
// Build and run: cemu/tests/run_net_mapping_test.sh CEMU_TREE GEKKONET_DIR (RB_TEST_ASAN=1: AddressSanitizer and UBSan)
#include "Cafe/Smash4/Smash4Net.h"
#include "gekkonet.h"
#include "input.h"                               // 0143: GekkoNet's InputBuffer (include/private), the mirror's reference

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <deque>
#include <fstream>
#include <memory>
#include <map>
#include <set>
#include <mutex>
#include <string>
#include <thread>
#include <unistd.h>
#include <vector>

using namespace Smash4Net;

static int s_fail = 0;
static std::string Fmt0(const char* f, int v)
{
	char b[256];
	snprintf(b, sizeof(b), f, v);
	return b;
}
#define CHECK(c) do { if (!(c)) { printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); s_fail++; } } while (0)

static uint64_t Mix(uint64_t x)
{
	x ^= x >> 33;
	x *= 0xff51afd7ed558ccdull;
	x ^= x >> 33;
	x *= 0xc4ceb9fe1a85ec53ull;
	return x ^ (x >> 33);
}

static std::vector<uint8_t> InputOf(int f)
{
	std::vector<uint8_t> in(8);
	const uint64_t v = Mix(0x494E505554ull + (uint64_t)f * 7919) % 5 == 0 ? Mix((uint64_t)f) : 0x11; // mostly the same input, some changes
	for (int i = 0; i < 8; i++)
		in[i] = (uint8_t)(v >> (8 * i));
	return in;
}

static uint64_t Step(uint64_t st, const std::vector<uint8_t>& in)
{
	uint64_t v = 0;
	for (int i = 0; i < 8 && i < (int)in.size(); i++)
		v |= (uint64_t)in[i] << (8 * i);
	return Mix(st * 6364136223846793005ull + v + 1);
}

// the fake game: frames run at the boundary's pace (like the probe's step returns), corrections re-run at once
struct FakeGame : Game
{
	static constexpr int F0 = 240;                   // battle frame of session frame 0
	struct Save
	{
		uint64_t state;
		uint32_t gen, cs;
	};
	Session* s = nullptr;
	uint64_t state = 0x5EED;
	std::map<uint32_t, Save> saves;                  // save point -> the latest save
	uint32_t genNext = 1;
	bool haveLive = false;
	FrameInput live;
	int corruptFrame = -1;                           // re-runs of this session frame save another checksum
	int declineFrom = -1, declineTo = -1;            // corrections loading a frame in this range are declined
	uint64_t corrections = 0, declined = 0, rerunFrames = 0, tokensOk = 0, tokensBad = 0, inputsOk = 0, inputsBad = 0, held = 0;
	int desyncFrame = -99;
	uint32_t desyncLocal = 0, desyncRemote = 0;
	std::vector<std::string> logs;

	static uint32_t Cs(uint64_t st) { return (uint32_t)(st ^ (st >> 32)); }

	void SaveNow(int f, bool rerun)
	{
		const uint32_t sp = (uint32_t)(F0 + f + 1);
		Save r{ state, genNext++, Cs(state) };
		if (rerun && f == corruptFrame)
			r.cs ^= 1;
		saves[sp] = r;
		s->FrameSaved(f, Token{ sp, r.gen }, r.cs);
	}

	bool HeldSave(int f, Token& token, uint32_t& checksum) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end())
			return false;
		held++;
		token = Token{ it->first, it->second.gen };
		checksum = it->second.cs;
		return true;
	}

	bool Correct(int f, const Token& token, const std::vector<FrameInput>& rolling) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end() || !(Token{ it->first, it->second.gen } == token))
		{
			tokensBad++;
			return false;
		}
		tokensOk++;
		for (auto& in : rolling)
			(in.bytes == InputOf(in.frame) ? inputsOk : inputsBad)++;
		if (f >= declineFrom && f <= declineTo)
		{
			declined++;
			return false;
		}
		corrections++;
		state = it->second.state;
		for (auto& in : rolling)
		{
			state = Step(state, in.bytes);
			rerunFrames++;
			SaveNow(in.frame, true);
		}
		return true;
	}

	void Live(const FrameInput& in) override
	{
		haveLive = true;
		live = in;
		(in.bytes == InputOf(in.frame) ? inputsOk : inputsBad)++;
	}

	void Desync(int f, uint32_t local, uint32_t remote) override
	{
		desyncFrame = f;
		desyncLocal = local;
		desyncRemote = remote;
	}

	void Log(const std::string& line) override { logs.push_back(line); }

	// n frames through the session the way the probe's boundaries go: returns the frames run
	int Run(int n)
	{
		SaveNow(-1, false);                          // the save made before frame 0 (the first boundary's)
		int k = -1;
		for (; k < n - 1; k++)
		{
			const std::vector<uint8_t> in = InputOf(k + 1);
			haveLive = false;
			const Session::Result r = s->AtBoundary(k, in.data());
			if (r == Session::Result::Ended)
				break;
			CHECK(r == Session::Result::Live && haveLive && live.frame == k + 1);
			state = Step(state, live.bytes);
			SaveNow(k + 1, false);
		}
		return k + 1;
	}
};

static Config StressConfig(uint32_t d)
{
	Config c;
	c.kind = Kind::Stress;
	c.checkDistance = d;
	c.window = 4;
	c.inputSize = 8;
	return c;
}

static void TestStress(uint32_t d, int n)
{
	FakeGame g;
	Session s;
	g.s = &s;
	CHECK(s.Start(StressConfig(d), &g));
	const int ran = g.Run(n);
	CHECK(ran == n && s.Active());
	uint64_t straight = 0x5EED;
	for (int f = 0; f < n; f++)
		straight = Step(straight, InputOf(f));
	CHECK(g.state == straight);                       // the corrections re-ran the same inputs: the same game
	const Stats& st = s.GetStats();
	const uint64_t loads = n > (int)d + 1 ? (uint64_t)(n - d - 1) : 0; // the first rollback at the update whose frame passed d
	CHECK(st.loads == loads && g.corrections == loads && g.tokensOk == loads && g.tokensBad == 0);
	CHECK(st.rollingFrames == loads * (d - 1) && g.rerunFrames == loads * (d - 1) && st.maxRolling == (loads ? d - 1 : 0));
	CHECK(g.inputsBad == 0 && g.inputsOk == (uint64_t)n + loads * (d - 1));
	CHECK(st.liveFrames == (uint64_t)n && st.stalls == 0 && st.declined == 0);
	CHECK(st.deferredSaves == (uint64_t)n + loads * (d - 1) && st.answeredLater == st.deferredSaves && s.Pending() == 0);
	CHECK(g.desyncFrame == -99);
	printf("stress d %u: %d frames, %llu loads re-running %llu frames, %llu saves answered at their frame's save; %s\n", d, n,
		(unsigned long long)st.loads, (unsigned long long)st.rollingFrames, (unsigned long long)st.answeredLater, s.StatsText().c_str());
	s.End("the test's end");
	CHECK(!s.Active() && s.EndReason() == "the test's end" && !g.logs.empty() && g.logs.back().find("[net] the GekkoNet session ends") == 0);
}

// a re-run that changes a frame's checksum: GekkoNet reports the desync at that frame, the session ends
static void TestDesync()
{
	FakeGame g;
	Session s;
	g.s = &s;
	g.corruptFrame = 10;
	CHECK(s.Start(StressConfig(4), &g));
	const int ran = g.Run(60);
	CHECK(ran < 60 && !s.Active());
	CHECK(g.desyncFrame == 10 && g.desyncLocal == (g.desyncRemote ^ 1u));
	CHECK(s.EndReason().find("desync at frame 10") != std::string::npos);
	CHECK(s.AtBoundary(ran, InputOf(ran + 1).data()) == Session::Result::Ended);
	printf("desync: found at frame %d after %d frames (%08x against %08x): %s\n", g.desyncFrame, ran, g.desyncLocal, g.desyncRemote, s.EndReason().c_str());
}

// declined corrections: the rolling frames' saves answered from the held ones, GekkoNet sees the same checksums
static void TestDeclined()
{
	FakeGame g;
	Session s;
	g.s = &s;
	g.declineFrom = 3;
	g.declineTo = 20;
	CHECK(s.Start(StressConfig(4), &g));
	CHECK(g.Run(50) == 50 && s.Active());
	const Stats& st = s.GetStats();
	CHECK(g.declined == 18 && st.declined == 18 && st.declinedFrames == 18 * 3 && g.desyncFrame == -99 && s.Pending() == 0);
	CHECK(g.corrections == st.loads - 18 && g.tokensBad == 0);
	printf("declined: %llu of %llu corrections declined, no desync\n", (unsigned long long)st.declined, (unsigned long long)st.loads);
}

// a local game session: its first save is frame -1 (the state before frame 0), held (answered at once)
class GameSessionSource : public Source
{
public:
	GameSessionSource()
	{
		gekko_create(&m_s, GekkoGameSession);
		GekkoConfig c{};
		c.num_players = 1;
		c.max_input_prediction_window = 4;
		c.input_size = 8;
		c.state_size = TOKEN_SIZE;
		gekko_start(m_s, &c);
		m_h = gekko_add_actor(m_s, GekkoLocalPlayer, nullptr);
	}
	~GameSessionSource() override { gekko_destroy(&m_s); }
	void AddLocalInput(const uint8_t* in) override { gekko_add_local_input(m_s, m_h, (void*)in); }
	std::vector<Event> Update() override
	{
		int n = 0;
		GekkoGameEvent** ev = gekko_update_session(m_s, &n);
		std::vector<Event> out;
		for (int i = 0; i < n; i++)
		{
			Event e;
			if (ev[i]->type == GekkoAdvanceEvent)
			{
				e.type = Event::Advance;
				e.frame = ev[i]->data.adv.frame;
				e.rolling = ev[i]->data.adv.rolling_back;
				e.input = ev[i]->data.adv.inputs;
				e.inputLen = ev[i]->data.adv.input_len;
			}
			else if (ev[i]->type == GekkoSaveEvent)
			{
				e.type = Event::Save;
				e.frame = ev[i]->data.save.frame;
				e.checksum = ev[i]->data.save.checksum;
				e.stateLen = ev[i]->data.save.state_len;
				e.state = ev[i]->data.save.state;
				saves.push_back(e);
			}
			else
				continue;
			out.push_back(e);
		}
		return out;
	}
	std::vector<SessionEvent> SessionEvents() override { return {}; }
	std::vector<Event> saves;

private:
	GekkoSession* m_s = nullptr;
	int m_h = -1;
};

static void TestGameSessionFirstSave()
{
	FakeGame g;
	Session s;
	g.s = &s;
	auto src = std::make_unique<GameSessionSource>();
	GameSessionSource* raw = src.get();
	Config c = StressConfig(4);
	CHECK(s.Start(c, &g, std::move(src)));
	g.SaveNow(-1, false);
	const auto i0 = InputOf(0);
	CHECK(s.AtBoundary(-1, i0.data()) == Session::Result::Live && g.live.frame == 0);
	CHECK(!raw->saves.empty() && raw->saves[0].frame == -1);
	const Token t = Token::Read(raw->saves[0].state);         // answered at once (GekkoNet's storage is reused later)
	CHECK(t.savePoint == (uint32_t)FakeGame::F0 && t.gen == 1 && *raw->saves[0].stateLen == TOKEN_SIZE &&
		*raw->saves[0].checksum == FakeGame::Cs(0x5EED));
	CHECK(s.GetStats().heldSaves == 1 && g.held == 1 && s.Pending() == 1);
	g.state = Step(g.state, g.live.bytes);
	g.SaveNow(0, false);
	CHECK(s.Pending() == 0 && s.GetStats().loads == 0);
	printf("game session: the first save (frame -1) held: save point %u, generation %u\n", t.savePoint, t.gen);
}

// ---- a scripted source ----
struct Scripted : Source
{
	std::deque<std::vector<Event>> script;           // one entry per update (none left: empty updates)
	std::vector<uint32_t> windows;
	int polls = 0, updates = 0;
	void AddLocalInput(const uint8_t*) override {}
	std::vector<Event> Update() override
	{
		updates++;
		if (script.empty())
			return {};
		auto e = script.front();
		script.pop_front();
		return e;
	}
	std::vector<SessionEvent> SessionEvents() override { return {}; }
	void Poll() override { polls++; }
	void SetWindow(uint32_t w) override { windows.push_back(w); }
};

struct Slot
{
	uint32_t cs = 0, len = 0;
	uint8_t state[8] = {};
};

static Event Adv(int f, bool rolling, const std::vector<uint8_t>& in)
{
	Event e;
	e.type = Event::Advance;
	e.frame = f;
	e.rolling = rolling;
	e.input = in.data();
	e.inputLen = (uint32_t)in.size();
	return e;
}

static Event Sav(int f, Slot& s)
{
	Event e;
	e.type = Event::Save;
	e.frame = f;
	e.checksum = &s.cs;
	e.stateLen = &s.len;
	e.state = s.state;
	return e;
}

static Event Lod(int f, const uint8_t* token)
{
	Event e;
	e.type = Event::Load;
	e.frame = f;
	e.loadState = token;
	e.loadLen = token ? 8 : 0;
	return e;
}

static void TestPlans()
{
	const auto i5 = InputOf(5), i6 = InputOf(6), i7 = InputOf(7), i8 = InputOf(8);
	Slot a, b, c, d;
	uint8_t tok[8];
	Token{ 245, 9 }.Write(tok);
	CHECK(Token::Read(tok) == (Token{ 245, 9 }));
	// the stress session's order: load, rolling advances with their saves, the live advance and its save
	Plan p = MakePlan(7, { Lod(4, tok), Adv(5, true, i5), Sav(5, a), Adv(6, true, i6), Sav(6, b), Adv(7, true, i7), Sav(7, c), Adv(8, false, i8), Sav(8, d) });
	CHECK(p.error.empty() && p.load && p.loadFrame == 4 && p.tokenOk && p.loadToken == (Token{ 245, 9 }) && p.rolling.size() == 3);
	CHECK(p.rolling[0].frame == 5 && p.rolling[2].frame == 7 && p.rolling[1].bytes == i6 && p.live && p.liveIn.frame == 8 && p.liveIn.bytes == i8);
	CHECK(p.deferred.size() == 4 && p.held.empty());
	// a held save (a frame already run, not advanced in this update)
	p = MakePlan(7, { Sav(6, a), Adv(8, false, i8), Sav(8, b) });
	CHECK(p.error.empty() && p.held.size() == 1 && p.held[0] == 0 && p.deferred.size() == 1 && !p.load);
	// errors
	CHECK(!MakePlan(7, { Adv(9, false, i8) }).error.empty());                                   // the live frame must be k + 1
	CHECK(!MakePlan(7, { Lod(4, tok), Adv(5, true, i5), Adv(7, true, i7), Adv(8, false, i8) }).error.empty()); // a gap
	CHECK(!MakePlan(7, { Lod(4, tok), Adv(5, true, i5), Adv(8, false, i8) }).error.empty());   // the correction stops short of k
	CHECK(!MakePlan(7, { Adv(5, true, i5) }).error.empty());                                   // rolling without a load
	CHECK(!MakePlan(7, { Lod(8, tok) }).error.empty());                                        // a load of a frame not run
	CHECK(!MakePlan(7, { Sav(8, a) }).error.empty());                                          // a save of a frame not run nor advanced
	CHECK(!MakePlan(7, { Adv(8, false, i8), Adv(8, false, i8) }).error.empty());
	CHECK(!MakePlan(7, { Lod(4, tok), Lod(4, tok) }).error.empty());
	CHECK(MakePlan(7, { Lod(7, tok), Adv(8, false, i8) }).error.empty());                      // a load of the frame run last: nothing to re-run
	CHECK(!MakePlan(7, { Lod(4, nullptr), Adv(5, true, i5), Adv(6, true, i6), Adv(7, true, i7) }).tokenOk);
	printf("plans: the mapping's order checks pass\n");
}

static void TestScripted()
{
	const auto i0 = InputOf(0), i1 = InputOf(1), i2 = InputOf(2), i3 = InputOf(3);
	// a stall: two updates without the live advance, then it comes
	{
		FakeGame g;
		Session s;
		g.s = &s;
		auto src = std::make_unique<Scripted>();
		Scripted* sc = src.get();
		Slot a;
		sc->script = { {}, {}, { Adv(0, false, i0), Sav(0, a) } };
		CHECK(s.Start(StressConfig(4), &g, std::move(src)));
		g.SaveNow(-1, false);
		CHECK(s.AtBoundary(-1, i0.data()) == Session::Result::Live && g.live.frame == 0 && sc->polls == 2 && sc->updates == 3);
		CHECK(s.GetStats().stalls == 1 && s.Pending() == 1);
		g.state = Step(g.state, i0);
		g.SaveNow(0, false);
		CHECK(s.Pending() == 0 && a.len == 8 && Token::Read(a.state).savePoint == (uint32_t)FakeGame::F0 + 1 && a.cs == FakeGame::Cs(g.state));
		// the window: clamped to the config's, changes only counted
		s.SetWindow(0);
		s.SetWindow(0);
		s.SetWindow(9);
		CHECK(sc->windows.size() == 2 && sc->windows[0] == 0 && sc->windows[1] == 4 && s.GetStats().windowChanges == 2 && s.Window() == 4);
	}
	// a stall past the timeout ends the session
	{
		FakeGame g;
		Session s;
		g.s = &s;
		Config c = StressConfig(4);
		c.stallTimeoutMs = 20;
		CHECK(s.Start(c, &g, std::make_unique<Scripted>()));
		CHECK(s.AtBoundary(-1, i0.data()) == Session::Result::Ended && !s.Active() && s.EndReason().find("no input for frame 0") == 0);
	}
	// a correction without the live input: AfterBatch, then the boundary again gets it
	{
		FakeGame g;
		Session s;
		g.s = &s;
		auto src = std::make_unique<Scripted>();
		Scripted* sc = src.get();
		CHECK(s.Start(StressConfig(4), &g, std::move(src)));
		g.SaveNow(-1, false);
		for (int f = 0; f < 3; f++)
		{
			g.state = Step(g.state, InputOf(f));
			g.SaveNow(f, false);
		}
		uint8_t tok[8];
		Token{ (uint32_t)FakeGame::F0 + 1, g.saves[FakeGame::F0 + 1].gen }.Write(tok);
		Slot a, b, c;
		sc->script = { { Lod(0, tok), Adv(1, true, i1), Sav(1, a), Adv(2, true, i2), Sav(2, b) }, { Adv(3, false, i3), Sav(3, c) } };
		CHECK(s.AtBoundary(2, i3.data()) == Session::Result::AfterBatch && g.corrections == 1 && a.len == 8 && b.len == 8 && !g.haveLive);
		CHECK(s.AtBoundary(2, i3.data()) == Session::Result::Live && g.haveLive && g.live.frame == 3);
	}
	// a load whose token isn't the held save's: the game refuses it (the probe ends the session)
	{
		FakeGame g;
		Session s;
		g.s = &s;
		auto src = std::make_unique<Scripted>();
		Scripted* sc = src.get();
		CHECK(s.Start(StressConfig(4), &g, std::move(src)));
		g.SaveNow(-1, false);
		for (int f = 0; f < 3; f++)
		{
			g.state = Step(g.state, InputOf(f));
			g.SaveNow(f, false);
		}
		uint8_t tok[8];
		Token{ (uint32_t)FakeGame::F0 + 1, 999 }.Write(tok);
		Slot a, b, d;
		sc->script = { { Lod(0, tok), Adv(1, true, i1), Sav(1, a), Adv(2, true, i2), Sav(2, b), Adv(3, false, i3), Sav(3, d) } };
		const Session::Result r = s.AtBoundary(2, i3.data());
		CHECK(g.tokensBad == 1 && g.corrections == 0);
		// the fake game declines a bad token: answered from the held saves (the probe ends the session instead: RbNetGame::Correct)
		CHECK(r == Session::Result::Live && s.GetStats().declined == 1 && a.len == 8 && Token::Read(a.state).gen == g.saves[FakeGame::F0 + 2].gen);
	}
	// a mapping error ends the session
	{
		FakeGame g;
		Session s;
		g.s = &s;
		auto src = std::make_unique<Scripted>();
		src->script = { { Adv(5, false, i0) } };
		CHECK(s.Start(StressConfig(4), &g, std::move(src)));
		CHECK(s.AtBoundary(-1, i0.data()) == Session::Result::Ended && s.EndReason().find("don't follow the mapping") != std::string::npos);
	}
	printf("scripted: stall, timeout, a correction without the live input, a refused token, a mapping error\n");
}

// ---- 0125 (stage 2): two sides over a real loopback UDP socket ----
// Each side a PeerGame in its own thread: its state folds both players' 32-byte records frame by frame, its checksum the state's;
// its local input at the boundary after frame k is its player's record for frame k + 1 + delay (the probe looks ahead in its tape
// the same way). Both sides must end in the same state as a straight run of both players' records (GekkoNet's delay frames:
// zeros), through the simulated link's latency, jitter and losses (corrections), with no desync.
static std::vector<uint8_t> RecordOf(int port, int f)
{
	std::vector<uint8_t> r(PAD_RECORD_SIZE, 0);
	if (f < 0)
		return r;
	const uint64_t v = Mix(0x504F5254ull * (uint64_t)(port + 1) + (uint64_t)(f / 3) * 104729);  // changes every 3 frames
	r[0] = PAD_VPAD + (uint8_t)port;
	r[1] = PADF_SAMPLE;
	for (int i = 0; i < 8; i++)
		r[4 + i] = (uint8_t)(v >> (8 * i));
	TagRecord(r.data(), f);
	return r;
}

static bool Predicted(const FrameInput& in)
{
	return InputPredicted(in.bytes.data(), in.frame, 2) || InputPredicted(in.bytes.data() + PAD_RECORD_SIZE, in.frame, 2);
}

static uint64_t StepBoth(uint64_t st, const uint8_t* both)
{
	for (uint32_t i = 0; i < 2 * PAD_RECORD_SIZE; i++)
		st = st * 1099511628211ull ^ both[i];
	return Mix(st + 1);
}

static std::vector<uint8_t> BothOf(int f, uint32_t delay)
{
	std::vector<uint8_t> b(2 * PAD_RECORD_SIZE, 0);
	if (f >= (int)delay)
		for (int p = 0; p < 2; p++)
		{
			const auto r = RecordOf(p, f);
			memcpy(b.data() + p * PAD_RECORD_SIZE, r.data(), PAD_RECORD_SIZE);
		}
	return b;
}

struct PeerGame : Game
{
	static constexpr int F0 = 3;
	struct Save
	{
		uint64_t state;
		uint32_t gen, cs;
	};
	Session* s = nullptr;
	int port = 0;                                    // 0 host, 1 guest
	uint32_t delay = 2;
	uint64_t state = 0x5EED;
	std::map<uint32_t, Save> saves;
	uint32_t genNext = 1;
	bool haveLive = false;
	FrameInput live;
	int corruptFrame = -1;                           // this side's checksum of this frame differs (a desync)
	uint64_t corrections = 0, rerunFrames = 0, tokensBad = 0, inputsOk = 0, inputsBad = 0, waits = 0, predicted = 0;
	std::map<int, std::pair<uint64_t, bool>> runs;   // frame -> the state after its latest run, and whether its inputs were real
	int desyncFrame = -99;
	std::string hello1, hello2;
	std::mutex logMu;
	std::vector<std::string> logs;
	int msPerFrame = 2;
	int windowZeroUntil = -1;                        // 0128: the window 0 at the boundaries before this frame, 6 from it (the probe's RB_FROM)
	int firstPredicted = -1, lastPredicted = -1;     // the first and last frames run on a prediction
	uint64_t declinedEarly = 0;                      // corrections before windowZeroUntil (declined, as the probe declines them)
	// 0145: the free countdown: records before realFrom the filler (both ports at rest), the window 6 before lockFrom, 0 from it to
	// windowZeroUntil, 6 after; the stalls by zone (free, lockstep, after); the hold's delay rule and result; the first frame's time
	int realFrom = 0, lockFrom = -1;
	uint64_t restBad = 0, zoneFrames[3] = {}, zoneStalls[3] = {}, zoneStallMs[3] = {};
	// 0231: the match's end: End's own time; with cfg.lingerOnFrames the linger ticked every tickMs (the main loop's passes) until it ended
	int tickMs = 16;
	double endMs = 0, lingerMs = 0;
	int lingerTicks = 0;
	bool holdAuto = false, held = false;
	HoldInfo hold;
	float aheadMax = 0;
	std::chrono::steady_clock::time_point firstLive{};

	static uint32_t Cs(uint64_t st) { return (uint32_t)(st ^ (st >> 32)); }
	// 0186: the even clock in force (the probe's NcPace): every live frame's pacing choice taken here, nothing slept
	bool clockPaced = false;
	uint64_t clockCalls = 0, clockStretched = 0;
	bool PaceClock(float stretch) override
	{
		if (!clockPaced)
			return false;
		clockCalls++;
		if (stretch > 0)
			clockStretched++;
		return true;
	}
	// 0212: PaceMode::Own's hooks (own0212 on): a meter that shows a frame behind for 8 paced frames from lagFrom (counted in ClockLag
	// calls), every catch-up made, each paced frame counted
	bool own0212 = false;
	uint64_t lagCalls = 0, lagFrom = 1000000, catchLocal = 0, catchNet = 0, rebases = 0, ownPaced = 0, ownStretched = 0;
	bool ClockLag(double& lag) override
	{
		if (!own0212)
			return false;
		lagCalls++;
		lag = lagCalls >= lagFrom && lagCalls < lagFrom + 8 ? 1.0 : 0.0;
		return true;
	}
	bool ClockCatchUp(bool local) override
	{
		if (!own0212)
			return false;
		(local ? catchLocal : catchNet)++;
		return true;
	}
	void ClockRebase() override { rebases++; }
	void OwnPaced(float, bool, double, float stretch, double, int, bool) override
	{
		ownPaced++;
		if (stretch > 0)
			ownStretched++;
	}

	void SaveNow(int f)
	{
		const uint32_t sp = (uint32_t)(F0 + f + 1);
		Save r{ state, genNext++, Cs(state) };
		if (f == corruptFrame)
			r.cs ^= 0x100;
		saves[sp] = r;
		s->FrameSaved(f, Token{ sp, r.gen }, r.cs);
	}
	bool HeldSave(int f, Token& token, uint32_t& checksum) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end())
			return false;
		token = Token{ it->first, it->second.gen };
		checksum = it->second.cs;
		return true;
	}
	bool Correct(int f, const Token& token, const std::vector<FrameInput>& rolling) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end() || !(Token{ it->first, it->second.gen } == token))
		{
			tokensBad++;
			return false;
		}
		if (windowZeroUntil >= 0 && f + 1 < windowZeroUntil)
		{
			declinedEarly++;                         // the probe's "declined: before RB_FROM" (the sides part)
			return false;
		}
		corrections++;
		state = it->second.state;
		for (auto& in : rolling)
		{
			Ran(in);
			rerunFrames++;
			SaveNow(in.frame);
		}
		return true;
	}
	// a frame run: its inputs are the real ones unless its records are predictions (their frame tags)
	std::vector<uint8_t> Expected(int f) const
	{
		return f < realFrom ? std::vector<uint8_t>(2 * PAD_RECORD_SIZE, 0) : BothOf(f, delay);
	}
	void Ran(const FrameInput& in)
	{
		const bool filler = in.frame < realFrom;       // 0145: every record there the filler: a real input, not a prediction
		if (filler && in.bytes != std::vector<uint8_t>(2 * PAD_RECORD_SIZE, 0))
			restBad++;
		const bool pred = !filler && Predicted(in);
		if (pred)
		{
			predicted++;
			if (firstPredicted < 0 || in.frame < firstPredicted)
				firstPredicted = in.frame;
			lastPredicted = std::max(lastPredicted, in.frame);
		}
		else
			(in.bytes == Expected(in.frame) ? inputsOk : inputsBad)++;
		state = StepBoth(state, in.bytes.data());
		runs[in.frame] = { state, !pred };
	}
	// every frame up to `last`: run last with its real inputs, in the straight run's state
	bool Final(int last)
	{
		uint64_t st = 0x5EED;
		for (int f = 0; f <= last; f++)
		{
			st = StepBoth(st, Expected(f).data());
			auto it = runs.find(f);
			if (it == runs.end() || !it->second.second || it->second.first != st)
			{
				printf("port %d: frame %d %s\n", port, f, it == runs.end() ? "not run" : !it->second.second ? "predicted" : "in another state");
				return false;
			}
		}
		return true;
	}
	void Live(const FrameInput& in) override
	{
		haveLive = true;
		live = in;
	}
	void Desync(int f, uint32_t, uint32_t) override { desyncFrame = f; }
	void Log(const std::string& line) override
	{
		std::lock_guard<std::mutex> l(logMu);
		logs.push_back(line);
	}
	void Agreed(const std::string& h1, const std::string& h2) override
	{
		hello1 = h1;
		hello2 = h2;
	}
	void Waiting(uint32_t) override { waits++; }
	uint32_t HoldDelay(float rttMs) override { return holdAuto ? AutoDelay(rttMs, 2, 6, 2.4f) : 0; }
	void Held(const HoldInfo& h) override
	{
		held = true;
		hold = h;
		delay = h.delay;
	}
	bool Logged(const std::string& part)
	{
		std::lock_guard<std::mutex> l(logMu);
		for (auto& s : logs)
			if (s.find(part) != std::string::npos)
				return true;
		return false;
	}

	// n frames the way the probe's boundaries go; the match's end: End with the linger
	int Run(int n)
	{
		SaveNow(-1);
		int k = -1;
		for (; k < n - 1; k++)
		{
			const std::vector<uint8_t> in = RecordOf(port, k + 1 + (int)delay);
			if (windowZeroUntil >= 0)
				s->SetWindow(k + 1 < lockFrom || k + 1 >= windowZeroUntil ? 6 : 0);   // the probe's order: the window, then the boundary (the first: the barrier)
			haveLive = false;
			const uint64_t st0 = s->GetStats().stalls, ms0 = s->GetStats().stallMs;
			const Session::Result r = s->AtBoundary(k, in.data());
			const int zone = k + 1 < lockFrom ? 0 : k + 1 < windowZeroUntil ? 1 : 2;
			zoneFrames[zone]++;
			zoneStalls[zone] += s->GetStats().stalls - st0;
			zoneStallMs[zone] += s->GetStats().stallMs - ms0;
			if (r == Session::Result::Live && k == -1)
				firstLive = std::chrono::steady_clock::now();
			if (r == Session::Result::Live && zone < 2)
				aheadMax = std::max(aheadMax, s->FramesAhead());
			if (r == Session::Result::Ended)
				break;
			if (r != Session::Result::Live || !haveLive || live.frame != k + 1)
			{
				CHECK(false);
				break;
			}
			Ran(live);
			SaveNow(k + 1);
			if (msPerFrame)
				std::this_thread::sleep_for(std::chrono::milliseconds(msPerFrame));
		}
		if (s->Active())
		{
			const auto e0 = std::chrono::steady_clock::now();
			s->End("the test's match end", 300);
			const auto e1 = std::chrono::steady_clock::now();
			endMs = std::chrono::duration<double, std::milli>(e1 - e0).count();
			while (s->Lingering())                   // 0231: the probe's passes
			{
				std::this_thread::sleep_for(std::chrono::milliseconds(tickMs));
				s->Tick();
				lingerTicks++;
			}
			lingerMs = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - e0).count();
		}
		return k + 1;
	}
};

static uint16_t s_portBase = 0;

static Config PeerConfig(Kind kind, const std::string& hello, const std::string& desc, const SimLink& sim, const std::string& rec)
{
	Config c;
	c.kind = kind;
	c.window = 6;
	c.inputSize = PAD_RECORD_SIZE;
	c.delay = 2;
	c.localPort = (uint16_t)(s_portBase + (kind == Kind::Host ? 0 : 1));
	c.peer = "127.0.0.1:" + std::to_string(s_portBase + (kind == Kind::Host ? 1 : 0));
	c.sim = sim;
	c.simSeed = kind == Kind::Host ? 11 : 22;
	c.barrierTimeoutMs = 5000;
	c.stallTimeoutMs = 3000;
	c.pace = true;
	c.paceMode = PaceMode::Even;                     // 0212: the fake games have no clock to catch up on: 0186's pacing (TestPeersOwn0212: own)
	c.hello = hello;
	c.descriptor = desc;
	c.recordPath = rec;
	return c;
}

static std::string Hello(const char* role, const char* pad, const char* build = "b1")
{
	return std::string("proto=s4net2\nbuild=") + build + "\nrpx=1234\nfiles=abcd\nrole=" + role + "\npad=" + pad + "\n~delay=2\n";
}

struct PeerRun
{
	PeerGame g[2];
	Session s[2];
	int ran[2] = { 0, 0 };
	bool started[2] = { false, false };
};

// both sides at once: the host starts first, the guest `guestLateMs` later (the barrier waits for it)
static void RunPeers(PeerRun& r, int n, const Config& c0, const Config& c1, int guestLateMs = 0)
{
	for (int p = 0; p < 2; p++)
	{
		r.g[p].s = &r.s[p];
		r.g[p].port = p;
		r.g[p].delay = (p ? c1 : c0).delay;
	}
	std::thread t[2];
	for (int p = 0; p < 2; p++)
		t[p] = std::thread([&r, p, n, &c0, &c1, guestLateMs] {
			if (p == 1 && guestLateMs)
				std::this_thread::sleep_for(std::chrono::milliseconds(guestLateMs));
			r.started[p] = r.s[p].Start(p ? c1 : c0, &r.g[p]);
			if (r.started[p])
				r.ran[p] = r.g[p].Run(n);
		});
	for (auto& x : t)
		x.join();
	s_portBase += 2;
}

static void TestPeers(const SimLink& sim, int n, const char* what)
{
	PeerRun r;
	const std::string desc = "g=00112233\nf0=aa\nf1=bb\n~v0=f0 kind=1\n";
	const std::string rec0 = "net_test_host.rec", rec1 = "net_test_join.rec";
	RunPeers(r, n, PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, sim, rec0), PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, sim, rec1), 600);
	for (int p = 0; p < 2; p++)
	{
		CHECK(r.started[p] && r.ran[p] == n && !r.s[p].Active());
		// both sides: every frame (but the last few, whose real inputs may come after the end) last run with its real inputs, in the
		// straight run's state
		CHECK(r.g[p].Final(n - 10));
		CHECK(r.g[p].inputsBad == 0 && r.g[p].tokensBad == 0 && r.g[p].desyncFrame == -99);
		CHECK(r.s[p].EndReason() == "the test's match end");
		CHECK(r.g[p].hello1.find("role=host") != std::string::npos && r.g[p].hello2.find("role=join") != std::string::npos);
		CHECK(r.s[p].RecordingPath() == (p ? rec1 : rec0));
		CHECK(r.g[p].waits > 0 || p == 1);           // the host waited at the barrier
	}
	const Stats& a = r.s[0].GetStats();
	const Stats& b = r.s[1].GetStats();
	if (sim.On())
		CHECK(a.loads + b.loads > 0 && r.g[0].corrections + r.g[1].corrections == a.loads + b.loads && r.g[0].predicted + r.g[1].predicted > 0);
	printf("peers (%s): %d frames on both sides, the same states; host: %llu loads re-running %llu frames, %llu frames run on a prediction, %llu stalls; "
		"guest: %llu loads re-running %llu frames, %llu on a prediction, %llu stalls; agreed in %llu ms\n  host: %s\n", what, n, (unsigned long long)a.loads,
		(unsigned long long)a.rollingFrames, (unsigned long long)r.g[0].predicted, (unsigned long long)a.stalls, (unsigned long long)b.loads,
		(unsigned long long)b.rollingFrames, (unsigned long long)r.g[1].predicted, (unsigned long long)b.stalls, (unsigned long long)a.agreeMs,
		r.s[0].StatsText().c_str());
}

// 0128 (run 70's N1): both sides ask for the window 0 at every boundary before frame `from` (the probe's RB_FROM), the first of them
// before the agreement made GekkoNet's session, and for 6 from `from` on. 0125 - 0127 dropped the first (no source yet) and skipped
// the rest (the same window): GekkoNet kept 6, predicted through the countdown, and the corrections before `from` were declined
static void TestWindowBeforeAgreement(int n, int from)
{
	PeerRun r;
	const std::string desc = "g=1\n";
	SimLink sim;
	sim.latencyMs = 20;
	sim.jitterMs = 8;
	sim.lossPct = 3;
	for (int p = 0; p < 2; p++)
		r.g[p].windowZeroUntil = from;
	RunPeers(r, n, PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, sim, ""), PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, sim, ""));
	for (int p = 0; p < 2; p++)
	{
		const PeerGame& g = r.g[p];
		CHECK(r.started[p] && r.ran[p] == n && r.s[p].EndReason() == "the test's match end" && g.desyncFrame == -99);
		CHECK(r.g[p].Logged("window 6 (0 in force from GekkoNet's first frame, asked for before the agreement)"));
		// GekkoNet's window 0 from its first frame: no frame before `from` run on a prediction, no correction to decline there
		CHECK(g.firstPredicted == -1 || g.firstPredicted >= from);
		CHECK(g.declinedEarly == 0);
		CHECK(r.s[p].GetStats().declined == 0);
		CHECK(r.g[p].Final(n - 10));
		CHECK(g.inputsBad == 0 && g.tokensBad == 0);
		CHECK(r.s[p].Window() == 6 && r.s[p].GetStats().windowChanges == 2);
	}
	// the window back to 6 at `from` reached GekkoNet: frames after it run on a prediction (and corrected)
	CHECK(r.g[0].predicted + r.g[1].predicted > 0 && r.s[0].GetStats().loads + r.s[1].GetStats().loads > 0);
	CHECK(r.s[0].GetStats().stalls + r.s[1].GetStats().stalls > 0);   // before `from` GekkoNet waited instead
	printf("window 0 before the agreement (to frame %d), 6 from it: host %llu / guest %llu frames run on a prediction (the first %d / %d), "
		"%llu / %llu loads, %llu / %llu declined, %llu / %llu stalls; ended: %s | %s\n", from, (unsigned long long)r.g[0].predicted,
		(unsigned long long)r.g[1].predicted, r.g[0].firstPredicted, r.g[1].firstPredicted, (unsigned long long)r.s[0].GetStats().loads,
		(unsigned long long)r.s[1].GetStats().loads, (unsigned long long)r.s[0].GetStats().declined,
		(unsigned long long)r.s[1].GetStats().declined, (unsigned long long)r.s[0].GetStats().stalls,
		(unsigned long long)r.s[1].GetStats().stalls, r.s[0].EndReason().c_str(), r.s[1].EndReason().c_str());
}

// 0145 (run 88: the countdown laggy on every link, the window 0 before RB_FROM): the countdown without lockstep. Both sides run at the
// game's pace (frameMs a frame); every record before `realFrom` is the filler (Config::realFrom), the window 6 there, 0 from it to
// `lockTo` (the control frame to RB_FROM), 6 after. free: GekkoNet's start held (Config::holdMs) until a stable round trip from the
// link's pings, the delay decided there (Game::HoldDelay: 0145's rule when autoDelay), the start agreed; lockstep: 0144's start (no
// filler, no hold, the window 0 to lockTo)
struct CdResult
{
	uint64_t stalls[3] = {}, stallMs[3] = {}, frames[3] = {};
	double startApartMs = 0;
	float aheadMax = 0;
};
static CdResult TestCountdown(const SimLink& sim, int n, int realFrom, int lockTo, bool free, bool autoDelay, uint32_t wantDelay, int frameMs,
	const char* what, bool noFreeStall = true)
{
	PeerRun r;
	const std::string desc = "g=1\n";
	Config c[2];
	for (int p = 0; p < 2; p++)
	{
		c[p] = PeerConfig(p ? Kind::Join : Kind::Host, Hello(p ? "join" : "host", p ? "kpad0" : "vpad0"), desc, sim, "");
		c[p].barrierTimeoutMs = 8000;
		if (free)
		{
			c[p].realFrom = realFrom;
			c[p].holdMs = 300;
			c[p].holdPings = 12;
			c[p].pingEveryMs = 10;
			c[p].holdMaxMs = 4000;
		}
		r.g[p].realFrom = free ? realFrom : 0;
		r.g[p].lockFrom = free ? realFrom : -1;
		r.g[p].windowZeroUntil = lockTo;
		r.g[p].holdAuto = autoDelay;
		r.g[p].msPerFrame = frameMs;
	}
	RunPeers(r, n, c[0], c[1], 400);
	CdResult out;
	for (int p = 0; p < 2; p++)
	{
		const PeerGame& g = r.g[p];
		CHECK(r.started[p] && r.ran[p] == n && r.s[p].EndReason() == "the test's match end" && g.desyncFrame == -99);
		CHECK(r.g[p].Final(n - 10));
		CHECK(g.inputsBad == 0 && g.tokensBad == 0 && g.restBad == 0);
		CHECK(g.declinedEarly == 0 && r.s[p].GetStats().declined == 0 && r.s[p].GetStats().freeLoads == 0);
		// no frame before lockTo run on a prediction (before realFrom every record is the filler; from it the window is 0)
		CHECK(g.firstPredicted == -1 || g.firstPredicted >= lockTo);
		CHECK(g.held == free && r.s[p].Held() == free);
		if (free)
		{
			CHECK(g.hold.delay == wantDelay && r.s[p].GetConfig().delay == wantDelay && g.delay == wantDelay);
			CHECK(g.hold.pings >= 12 && !g.hold.timedOut);
			const float lo = 2.f * (sim.latencyMs - sim.jitterMs) - 2.f, hi = 2.f * (sim.latencyMs + sim.jitterMs) + 12.f;
			CHECK(g.hold.rttMedian >= lo && g.hold.rttMedian <= hi && g.hold.rttUsed >= g.hold.rttMedian);
			CHECK(g.hold.peerDelay == wantDelay);
			// the free countdown: neither side waits for the other (a one-way trip more than the window + GekkoNet's delay frames can: the
			// delay 2 on N12A's link, 6 +- 1.5 frames)
			CHECK(g.zoneStalls[0] == 0 || !noFreeStall);
		}
		for (int z = 0; z < 3; z++)
		{
			out.stalls[z] += g.zoneStalls[z];
			out.stallMs[z] += g.zoneStallMs[z];
			out.frames[z] += g.zoneFrames[z];
		}
		out.aheadMax = std::max(out.aheadMax, g.aheadMax);
	}
	out.startApartMs = std::chrono::duration<double, std::milli>(r.g[0].firstLive - r.g[1].firstLive).count();
	if (free)
	{
		// the two sides' first frames about together: the host's plan, the guest's estimate (the simulated jitter is the error)
		CHECK(std::fabs(out.startApartMs) <= 2.0 * sim.jitterMs + 15.0);
		CHECK(r.g[0].hold.startDiffKnown && std::fabs(r.g[0].hold.startDiffMs) <= 2.f * sim.jitterMs + 15.f);
	}
	const HoldInfo& h = r.g[0].hold;
	printf("countdown %s (%s, %d frames at %d ms, records real from %d, lockstep to %d): before the control frame %llu frames, %llu stalls (%llu ms); "
		"lockstep %llu frames, %llu stalls (%llu ms); after %llu frames, %llu stalls (%llu ms) (both sides); frames ahead %.2f at most in the "
		"countdown; the first frames %.1f ms apart%s\n", free ? "free" : "in lockstep (0144)", what, n, frameMs, free ? realFrom : 0, lockTo,
		(unsigned long long)out.frames[0], (unsigned long long)out.stalls[0], (unsigned long long)out.stallMs[0], (unsigned long long)out.frames[1],
		(unsigned long long)out.stalls[1], (unsigned long long)out.stallMs[1], (unsigned long long)out.frames[2], (unsigned long long)out.stalls[2],
		(unsigned long long)out.stallMs[2], out.aheadMax, out.startApartMs, !free ? "" : Fmt0("; host: held %d ms", (int)h.heldMs).c_str());
	if (free)
		printf("  hold: GekkoNet started after %u ms, ready after %u ms, %u pings, round trip %.1f ms (%.1f - %.1f; the guest's %.1f; GekkoNet's %.1f), "
			"delay %u (the guest's %u), the lead %u ms in %u plan(s), the guest's start %+.1f ms from the host's (estimated)\n", h.startedMs, h.readyMs,
			h.pings, h.rttMedian, h.rttMin, h.rttMax, h.peerMedian, h.gekkoAvg, h.delay, h.peerDelay, h.leadMs, h.plans, h.startDiffMs);
	return out;
}

// 0145: the auto delay's rule on the hold's round trip (CEMU_SMASH4_NET_DELAY_MIN 2, the margin 2.4, the max 6): runs 87 / 88's links
static void TestDelayRule0145()
{
	struct { float rtt; uint32_t want; const char* what; } t[] = {
		{ 0.f, 2, "none measured: the floor" }, { 0.2f, 2, "loopback" }, { 102.f, 2, "N12C's link (50,10,1) in the hold" },
		{ 115.f, 2, "N12C's GekkoNet average" }, { 120.f, 2, "120 ms" }, { 146.f, 2, "146 ms" }, { 147.f, 3, "147 ms" }, { 180.f, 3, "180 ms" },
		{ 181.f, 4, "181 ms" }, { 200.f, 4, "200 ms" }, { 202.f, 4, "N12A's link (100,25,2) in the hold" }, { 213.f, 4, "213 ms" },
		{ 214.f, 5, "214 ms" }, { 217.f, 5, "N12B's GekkoNet average (its frame polling on top)" }, { 246.f, 5, "246 ms" }, { 247.f, 6, "247 ms" },
		{ 400.f, 6, "400 ms: the max" } };
	std::string line;
	for (auto& x : t)
	{
		const uint32_t d = AutoDelay(x.rtt, 2, 6, 2.4f);
		if (d != x.want)
			printf("  the rule at %.1f ms (%s): %u, not %u\n", x.rtt, x.what, d, x.want);
		CHECK(d == x.want);
	}
	// 0139 - 0144's rule (min 1, margin 1.75) is still what those settings give
	CHECK(AutoDelay(115.f, 1, 6, 1.75f) == 2 && AutoDelay(202.f, 1, 6, 1.75f) == 5 && AutoDelay(30.f, 1, 6, 1.75f) == 1);
	printf("0145's delay rule: 2 up to 146.7 ms (N12C's link: 102 ms in the hold, 115 GekkoNet's), 3 to 180, 4 to 213.3 (N12A's: 202 in the hold), "
		"5 to 246.7, 6 above\n");
}

// the recording played back (GekkoReplaySession): the same frames, no difference; a game that parts at a frame is stopped there
struct ReplayGame : PeerGame
{
	int liveFrames = 0;
	int Play(int max)
	{
		SaveNow(-1);
		std::vector<uint8_t> none(PAD_RECORD_SIZE, 0);
		int k = -1;
		for (; k < max; k++)
		{
			haveLive = false;
			const Session::Result r = s->AtBoundary(k, none.data());
			if (r == Session::Result::Ended)
				break;
			CHECK(r == Session::Result::Live && haveLive && live.frame == k + 1 && !Predicted(live));
			Ran(live);
			liveFrames++;
			SaveNow(k + 1);
		}
		return k;
	}
};

static std::vector<uint8_t> ReadFile(const std::string& p)
{
	FILE* f = fopen(p.c_str(), "rb");
	std::vector<uint8_t> d;
	if (!f)
		return d;
	uint8_t buf[4096];
	size_t n;
	while ((n = fread(buf, 1, sizeof(buf), f)) > 0)
		d.insert(d.end(), buf, buf + n);
	fclose(f);
	return d;
}

static void TestReplay(int n)
{
	const std::string desc = "g=00112233\nf0=aa\nf1=bb\n~v0=f0 kind=1\n";
	for (int side = 0; side < 2; side++)
		for (int corrupt = 0; corrupt < 2; corrupt++)
		{
			ReplayGame g;
			Session s;
			g.s = &s;
			Config c;
			c.kind = Kind::Replay;
			c.hello = Hello("replay", "none");
			c.descriptor = desc;
			c.replay = ReadFile(side ? "net_test_join.rec" : "net_test_host.rec");
			CHECK(!c.replay.empty());
			if (corrupt)
				g.corruptFrame = 77;
			CHECK(s.Start(c, &g));
			CHECK(g.hello1.find("role=host") != std::string::npos && g.hello2.find("pad=kpad0") != std::string::npos);
			g.Play(n + 50);
			CHECK(!s.Active() && g.inputsBad == 0);
			if (!corrupt)
			{
				// every confirmed frame played back, the same state as the run (the last frames may not be confirmed yet at the end)
				CHECK(s.EndReason().find("the replay finished") == 0 && g.desyncFrame == -99);
				CHECK(g.liveFrames >= n - 8 && g.liveFrames <= n + 2 && g.Final(g.liveFrames - 1));
				printf("replay of the %s's recording: %d frames played back, no difference; %s\n", side ? "guest" : "host", g.liveFrames, s.EndReason().c_str());
			}
			else
			{
				CHECK(g.desyncFrame == 77 && s.EndReason().find("differs from its recording at frame 77") != std::string::npos);
				CHECK(g.liveFrames <= 80);
				printf("replay with frame 77 parting: stopped at it (%s)\n", s.EndReason().c_str());
			}
		}
	// another match: refused before it plays
	ReplayGame g;
	Session s;
	g.s = &s;
	Config c;
	c.kind = Kind::Replay;
	c.hello = Hello("replay", "none");
	c.descriptor = "g=99999999\nf0=aa\nf1=bb\n";
	c.replay = ReadFile("net_test_host.rec");
	CHECK(!s.Start(c, &g) && g.Logged("the recording's match differs from this one: g: here 99999999, there 00112233"));
	c.replay.resize(c.replay.size() / 2);
	ReplayGame g2;
	Session s2;
	g2.s = &s2;
	CHECK(!s2.Start(c, &g2) && g2.Logged("the replay isn't played"));
}

// 0129 (run 71's N3): the recording played back with the named ports' records coming late (frames run on GekkoNet's prediction, then
// corrected), as on a game session's side: every frame last run with its real inputs ends in the recorded state (the checksums the
// recording's), the window 0 before `from` predicts nothing; a session's own corrections (a checksum log's KB lines) followed;
// a frame that comes out differently once its real inputs ran is caught at it
struct PredictGame : PeerGame
{
	int liveFrames = 0;
	int Play(int max)
	{
		SaveNow(-1);
		std::vector<uint8_t> none(PAD_RECORD_SIZE, 0);
		int k = -1;
		for (; k < max; k++)
		{
			if (windowZeroUntil >= 0)
				s->SetWindow(k + 1 < windowZeroUntil ? 0 : 6);
			haveLive = false;
			const Session::Result r = s->AtBoundary(k, none.data());
			if (r == Session::Result::Ended)
				break;
			if (r != Session::Result::Live || !haveLive || live.frame != k + 1)
			{
				CHECK(false);
				break;
			}
			Ran(live);
			liveFrames++;
			SaveNow(k + 1);
		}
		return k;
	}
};

static void TestReplayPredict(int n)
{
	const std::string desc = "g=00112233\nf0=aa\nf1=bb\n~v0=f0 kind=1\n";
	const int from = 100;
	struct Case { uint32_t ports, lo, hi; bool sched; int corrupt; const char* what; };
	const Case cases[] = {
		{ 1, 1, 3, false, -1, "port 1, 1 - 3 frames late" },
		{ 2, 1, 4, false, -1, "port 2, 1 - 4 frames late" },
		{ 3, 2, 2, false, -1, "both ports, 2 frames late" },
		{ 1, 0, 0, true, -1, "port 1, a session's corrections" },
		{ 1, 1, 3, false, 150, "port 1, frame 150 parting" },
	};
	// a checksum log's corrections: every 3rd frame from 120 back 2 (session 1), with lines of another session and other kinds around
	const long long f0 = 2;
	std::string log = "# smash4 checksums v1\nKB 2 50 48 begin\nG 1 5 0\n";
	for (int L = 120; L < 300; L += 3)
		log += "KB 1 " + std::to_string(L + f0) + " " + std::to_string(L - 2 + f0) + " begin\nKR 1 " + std::to_string(L + f0) + " x\n";
	int sess = 0;
	const auto sched = ScheduleFromChecksumLog(log, f0, &sess);
	CHECK(sess == 2 && sched.size() == 1 && sched[0] == std::make_pair(48, 46));   // the first session the log has KB lines of
	const auto sched1 = ScheduleFromChecksumLog(log.substr(log.find("G 1 5")), f0, &sess);
	CHECK(sess == 1 && sched1.size() == 60 && sched1[0] == std::make_pair(120, 118) && sched1.back() == std::make_pair(297, 295));
	for (const Case& cs : cases)
	{
		PredictGame g;
		Session s;
		g.s = &s;
		g.windowZeroUntil = from;
		g.corruptFrame = cs.corrupt;
		Config c;
		c.kind = Kind::Replay;
		c.window = 6;
		c.hello = Hello("replay", "none");
		c.descriptor = desc;
		c.replay = ReadFile("net_test_host.rec");
		c.replayPredict = cs.ports;
		c.replayLagMin = cs.lo;
		c.replayLagMax = cs.hi;
		c.replaySeed = 7;
		if (cs.sched)
			c.replaySchedule = sched1;
		CHECK(!c.replay.empty() && s.Start(c, &g));
		g.Play(n + 50);
		CHECK(!s.Active() && g.inputsBad == 0 && g.tokensBad == 0 && g.declinedEarly == 0);
		const Stats& st = s.GetStats();
		if (cs.corrupt < 0)
		{
			CHECK(s.EndReason().find("the replay finished") == 0 && g.desyncFrame == -99);
			CHECK(g.liveFrames >= n - 8 && g.Final(g.liveFrames - 8));
			CHECK(st.loads > 0 && g.predicted > 0 && g.corrections == st.loads && st.declined == 0);
			CHECK(g.firstPredicted >= from);                // the window 0: no prediction before it
			CHECK(st.maxRolling <= 6);
			if (cs.sched)
				CHECK(st.loads == sched1.size() && st.rollingFrames == 2 * sched1.size() && g.firstPredicted == 118);
		}
		else
			CHECK(g.desyncFrame == cs.corrupt && s.EndReason().find(Fmt0("differs from its recording at frame %d", cs.corrupt)) != std::string::npos &&
				g.liveFrames <= cs.corrupt + 12);
		printf("replay mispredicting (%s): %d frames, %llu loads re-running %llu frames (%u at most), %llu frames run on a prediction (the first %d); "
			"%s\n", cs.what, g.liveFrames, (unsigned long long)st.loads, (unsigned long long)st.rollingFrames, st.maxRolling,
			(unsigned long long)g.predicted, g.firstPredicted, s.EndReason().c_str());
	}
	remove("net_test_host.rec");
	remove("net_test_join.rec");
}

// 0130 (run 72: the repro on 0129 refused N3's recording, made on 0128: "the recording's build or setup differs: build: here ..., there
// ..."): a hello as the probe writes it (RbNetHello), with keys replaced
static std::string ProbeHello(const char* role, const char* pad, const std::map<std::string, std::string>& over = {})
{
	const std::pair<const char*, const char*> keys[] = { { "proto", "s4net2" }, { "patches", "0101-0127" }, { "build", "Dec  5 2026 23:10:41" },
		{ "gekkonet", "5d7b05cd8cc0" }, { "rpx", "8a1f00c3d2e4b597" }, { "files", "41c0ffee12345678" }, { "~code_files", "3" },
		{ "~patch_files", "2051" }, { "window", "6" }, { "input", "32" }, { "seed", "0x12345678" }, { "clockseed", "0x9abcdef0" },
		{ "role", role }, { "pad", pad }, { "~padtype", "0,0" }, { "~delay", "2" }, { "~local", "tape" }, { "~sim", "off" } };
	std::string h;
	for (auto& [k, v] : keys)
	{
		const auto o = over.find(k);
		h += std::string(k) + "=" + (o == over.end() ? std::string(v) : o->second) + "\n";
	}
	return h;
}

static void TestReplayOtherBuild(int n)
{
	const std::string desc = "g=00112233\ng.rng=5a5a\ng.f0=aa\ng.f1=bb\n~f0=kind=1\n~f1=kind=0\n";
	const std::string rec = "net_test_oldbuild.rec";
	{
		// N3 as run 71 made it: both sides on the old build (0101 - 0128's: patches=0101-0127, its compile time)
		PeerRun r;
		SimLink sim;
		sim.latencyMs = 20;
		sim.jitterMs = 6;
		sim.lossPct = 1;
		RunPeers(r, n, PeerConfig(Kind::Host, ProbeHello("host", "vpad0"), desc, sim, rec),
			PeerConfig(Kind::Join, ProbeHello("join", "kpad0", { { "~local", "tape" } }), desc, sim, ""));
		CHECK(r.started[0] && r.started[1] && r.ran[0] == n && r.g[0].desyncFrame == -99);
	}
	// this build: another compile time, the patch list 0101-0130
	const std::map<std::string, std::string> now = { { "patches", "0101-0130" }, { "build", "Dec  6 2026 07:31:02" } };
	struct Case { const char* what; bool any; std::map<std::string, std::string> over; std::string descr; uint32_t predict; int corrupt; const char* want; };
	auto with = [&](std::map<std::string, std::string> m, const char* k, const char* v) { m[k] = v; return m; };
	const std::string desc2 = "g=00112299\ng.rng=5a5a\ng.f0=aa\ng.f1=bb\n~f0=kind=1\n~f1=kind=0\n";
	const Case cases[] = {
		{ "the default (strict)", false, now, desc, 0, -1, "only the build differs: CEMU_SMASH4_NET_REPLAY_BUILD=any" },
		{ "any build", true, now, desc, 0, -1, nullptr },
		{ "any build, mispredicting port 1", true, now, desc, 1, -1, nullptr },
		{ "any build, frame 120 parting", true, now, desc, 0, 120, nullptr },
		{ "any build, the same build", true, {}, desc, 0, -1, nullptr },
		{ "any build, /vol/code differs", true, with(now, "rpx", "8a1f00c3d2e4b598"), desc, 0, -1, "rpx: here 8a1f00c3d2e4b598, there 8a1f00c3d2e4b597" },
		{ "any build, /vol/content/patch differs", true, with(now, "files", "41c0ffee00000000"), desc, 0, -1, "the game's files as Cemu loads them differ (the modpack's graphic pack laid over the update's content/patch folder: " },
		{ "any build, GekkoNet's commit differs", true, with(now, "gekkonet", "0123456789ab"), desc, 0, -1, "gekkonet: here 0123456789ab, there 5d7b05cd8cc0" },
		{ "any build, the protocol differs", true, with(now, "proto", "s4net3"), desc, 0, -1, "proto: here s4net3" },
		{ "any build, the window differs", true, with(now, "window", "4"), desc, 0, -1, "window: here 4, there 6" },
		{ "any build, the input size differs", true, with(now, "input", "16"), desc, 0, -1, "input: here 16, there 32" },
		{ "any build, the seed differs", true, with(now, "seed", "none"), desc, 0, -1, "seed: here none, there 0x12345678" },
		{ "any build, the clock seed differs", true, with(now, "clockseed", "0x00000001"), desc, 0, -1, "clockseed: here 0x00000001" },
		{ "any build, the match differs", true, now, desc2, 0, -1, "the recording's match differs from this one: g: here 00112299, there 00112233" },
		{ "the default, the same build", false, {}, desc, 0, -1, nullptr },
	};
	for (const Case& cs : cases)
	{
		PredictGame g;
		Session s;
		g.s = &s;
		g.corruptFrame = cs.corrupt;
		Config c;
		c.kind = Kind::Replay;
		c.window = 6;
		c.hello = ProbeHello("replay", "none", cs.over);
		c.descriptor = cs.descr;
		c.replay = ReadFile(rec);
		c.replayAnyBuild = cs.any;
		c.replayPredict = cs.predict;
		c.replaySeed = 3;
		CHECK(!c.replay.empty());
		const bool started = s.Start(c, &g);
		const bool otherBuild = !cs.over.empty();
		if (cs.want)
		{
			// refused before it plays, with the keys that differ; the build's keys named as let through (any) or as the only difference
			CHECK(!started && !s.Active() && g.Logged("[net] the replay isn't played: ") && g.Logged(cs.want));
			if (cs.any)
				CHECK(g.Logged("CEMU_SMASH4_NET_REPLAY_BUILD=any lets the build through (build: here Dec  6 2026 07:31:02, there Dec  5 2026 23:10:41; "
					"patches: here 0101-0130, there 0101-0127), not these") && !g.Logged("0130: WARNING"));
			else
				CHECK(g.Logged("build: here Dec  6 2026 07:31:02, there Dec  5 2026 23:10:41; patches: here 0101-0130, there 0101-0127"));
			printf("replay of another build's recording (%s): refused: %s\n", cs.what, g.logs.empty() ? "" : g.logs.back().c_str());
			continue;
		}
		CHECK(started && s.Active());
		CHECK(s.ReplayLetThrough() == (otherBuild ? "build: here Dec  6 2026 07:31:02, there Dec  5 2026 23:10:41; patches: here 0101-0130, there 0101-0127" : ""));
		CHECK(g.Logged("0130: WARNING: the recording is from ANOTHER BUILD") == otherBuild);
		CHECK(g.Logged("nothing let through") == (cs.any && !otherBuild));
		CHECK(g.hello1.find("role=host") != std::string::npos && g.hello1.find("build=Dec  5 2026 23:10:41") != std::string::npos);
		g.Play(n + 50);
		const Stats& st = s.GetStats();
		CHECK(!s.Active() && g.inputsBad == 0 && g.tokensBad == 0);
		if (cs.corrupt < 0)
		{
			// every frame checked against the recording's checksum: the same states
			CHECK(s.EndReason().find("the replay finished") == 0 && g.desyncFrame == -99);
			CHECK(g.liveFrames >= n - 8 && g.Final(g.liveFrames - 8));
			if (cs.predict)
				CHECK(st.loads > 0 && g.predicted > 0 && g.corrections == st.loads);
		}
		else
			// a gameplay difference still caught at its frame
			CHECK(g.desyncFrame == cs.corrupt && s.EndReason().find(Fmt0("differs from its recording at frame %d", cs.corrupt)) != std::string::npos);
		printf("replay of another build's recording (%s): %d frames, %llu loads; %s%s\n", cs.what, g.liveFrames, (unsigned long long)st.loads,
			s.EndReason().c_str(), s.ReplayLetThrough().empty() ? "" : (" [let through: " + s.ReplayLetThrough() + "]").c_str());
	}
	// OnlyKeys: the build's keys alone
	CHECK(OnlyKeys(ProbeHello("host", "vpad0"), ReplayBuildKeys()) == "build=Dec  5 2026 23:10:41\npatches=0101-0127\n");
	remove(rec.c_str());
}

// the agreement refuses: another build, another match, two hosts, the same pad on both sides; nobody there (the barrier's timeout)
static void TestRefusals()
{
	const std::string desc = "g=00112233\nf0=aa\n", desc2 = "g=00112299\nf0=aa\n";
	SimLink none;
	struct Case { std::string h0, h1, d0, d1, want; };
	const Case cases[] = {
		{ Hello("host", "vpad0", "b1"), Hello("join", "kpad0", "b2"), desc, desc, "build: here b" },
		{ Hello("host", "vpad0"), Hello("join", "kpad0"), desc, desc2, "the guest's in P2, the same fighters and colours): g: here 001122" },
		{ Hello("host", "vpad0"), Hello("host", "kpad0"), desc, desc, "role: both sides are host" },
		{ Hello("host", "kpad1"), Hello("join", "kpad1"), desc, desc, "pad: both sides play on kpad1" },
	};
	for (const Case& cs : cases)
	{
		PeerRun r;
		RunPeers(r, 50, PeerConfig(Kind::Host, cs.h0, cs.d0, none, ""), PeerConfig(Kind::Join, cs.h1, cs.d1, none, ""));
		for (int p = 0; p < 2; p++)
		{
			CHECK(r.started[p] && r.ran[p] == 0 && !r.s[p].Active());
			CHECK(r.s[p].EndReason().find("refused") != std::string::npos);
		}
		const bool here = r.s[0].EndReason().find(cs.want) != std::string::npos || r.s[1].EndReason().find(cs.want) != std::string::npos;
		CHECK(here);
		printf("refused: %s | %s\n", r.s[0].EndReason().c_str(), r.s[1].EndReason().c_str());
	}
	// nobody on the other side: the barrier's timeout
	PeerGame g;
	Session s;
	g.s = &s;
	Config c = PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, none, "");
	c.barrierTimeoutMs = 400;
	s_portBase += 2;
	CHECK(s.Start(c, &g) && g.Run(10) == 0 && s.EndReason().find("no agreement with the other side in 0 s: nothing from 127.0.0.1:") == 0);
	// the port taken: not started
	Session s2;
	PeerGame g2;
	g2.s = &s2;
	Config c2 = c;
	Link hold;
	std::string err;
	CHECK(hold.Open(c.localPort, c.peer, none, 1, err));
	CHECK(!s2.Start(c2, &g2) && g2.Logged("is taken"));
	printf("barrier: %s\n", s.EndReason().c_str());
}

// 0147 (the friend kit): the plain refusals (the exe, the mod files and their folders, the controllers' mapping, the slots), the
// host that learns its peer from the first hello (CEMU_SMASH4_NET_PEER=any: two PCs), a remapped pair agreeing on the same pad
static std::string Hello147(const char* role, const char* exe, const char* files, const char* pad, const char* stand, const char* standType = "31,1")
{
	return std::string("proto=s4net2\nbuild=b1\nexe=") + exe + "\nfiles=" + files + "\n~code=c0\nrole=" + role + "\npad=" + pad +
		"\n~padtype=31,1\n~delay=2\npads=remap\nstandin=" + stand + "\n~standintype=" + standType + "\n";
}
static void TestFriend0147()
{
	const std::string ex1 = "be400445:22210721:00112233aabbccdd", ex2 = "0dd953f0:22200000:99887766aabbccdd";
	// the plain sentences
	const std::string dExe = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), Hello147("join", ex2.c_str(), "f1", "kpad0", "kpad1"));
	CHECK(dExe == "the game's exe differs: here be400445 (22210721 bytes), there 0dd953f0 (22200000 bytes) (both sides need the same exe: the modpack's)");
	const std::string dFiles = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), Hello147("join", ex1.c_str(), "f2", "kpad0", "kpad1"));
	// 0151: the game's files as Cemu loads them (the modpack's graphic pack over the update): without the counts / packs (a 0147 hello) the
	// hashes; the sides named by their roles (the refused side shows the same words)
	CHECK(dFiles == "the game's files as Cemu loads them differ (the modpack's graphic pack laid over the update's content/patch folder: on the "
		"host's PC the hash f1, on the guest's PC the hash f2; the graphic packs active on the host's PC: not sent; on the guest's PC: not sent): both "
		"players need an exact copy of the same modpack graphic pack folder (copy the host's to the other PC, deleting the old copy first) and the "
		"same graphic packs ticked");
	{
		// the user's dry run: the modpack's graphic pack ("Super Smash Bros. for Wii U/Mods/Edit") older on the guest's portable Cemu
		const std::string ph = "~patch_files=4282\n~patch_gp_files=4244\n~gpacks_all=Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash "
			"Bros. for Wii U/Graphics [Presets: 1920x1080] [patches]; Super Smash Bros. for Wii U/Mods/Edit [content]\n";
		const std::string pg = "~patch_files=4138\n~patch_gp_files=4100\n~gpacks_all=Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash "
			"Bros. for Wii U/Mods/Edit [content]\n";
		const std::string d = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1") + ph, Hello147("join", ex1.c_str(), "f2", "kpad0", "kpad1") + pg);
		CHECK(d.find("the game's files as Cemu loads them differ (the modpack's graphic pack laid over the update's content/patch folder: on the "
			"host's PC 4282 files, 4244 from graphic packs, on the guest's PC 4138 files, 4100 from graphic packs; the graphic packs active on the "
			"host's PC: Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash Bros. for Wii U/Graphics [Presets: 1920x1080] [patches]; "
			"Super Smash Bros. for Wii U/Mods/Edit [content]; on the guest's PC: Super Smash Bros. for Wii U/Extended Memory [ram]; Super Smash "
			"Bros. for Wii U/Mods/Edit [content]): both players need an exact copy") == 0);
		CHECK(d.find("patch_files") == std::string::npos && d.find("gpacks_all") == std::string::npos);   // not again as information
		// the same words from the guest's side (the refused side shows the other's)
		const std::string d2 = Compare(Hello147("join", ex1.c_str(), "f2", "kpad0", "kpad1") + pg, Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1") + ph);
		CHECK(d2.find("on the guest's PC 4138 files, 4100 from graphic packs, on the host's PC 4282 files") != std::string::npos);
		CHECK(Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1") + ph, Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1") + pg).empty());
		printf("0151: the game's files refused: \"%s\"\n", d.c_str());
	}
	// remap: both sides on kpad0 agree; the region's folders / the code folder's xml are information only
	CHECK(Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1")).empty());
	CHECK(Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1") + "~files_regional=1\n",
		Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1") + "~files_regional=2\n") == "");
	// a stand-in that isn't the other side's kind of controller: the GamePad standing in for a Pro Controller; a Wii Remote for one
	const std::string dKind = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "vpad0"), Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1"));
	CHECK(dKind.find("the controllers don't match (this side's stand-in for the other side's player is a Wii U GamePad (vpad0) but the other "
		"side's own controller is a Wii U Pro Controller (kpad0))") == 0);
	CHECK(dKind.find("the controllers don't match (") == 0 && dKind.find("a Wii U GamePad (vpad0)") != std::string::npos &&
		dKind.find("must both be \"Wii U Pro Controller\" in Cemu's input settings") != std::string::npos);
	const std::string dDev = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1", "0,0"), Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1"));
	CHECK(dDev.empty());                              // a stand-in that read no sample yet: its type unknown, not refused
	const std::string dDev2 = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1", "0,2"), Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1"));
	CHECK(dDev2.find("a Wii Remote (kpad1)") != std::string::npos && dDev2.find("a Wii U Pro Controller (kpad0)") != std::string::npos);
	const std::string dNone = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "none"), Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1"));
	CHECK(dNone.find("no controller (none)") != std::string::npos);
	// one side remapping, the other not
	std::string same = Hello147("join", ex1.c_str(), "f1", "kpad1", "kpad1");
	same = same.substr(0, same.find("pads=remap"));
	const std::string dMix = Compare(Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), same);
	CHECK(dMix.find("the two sides map their controllers differently (CEMU_SMASH4_NET_PADS: here remap, there (none)): use the same bats on both PCs") != std::string::npos);
	// the slots (the descriptor): the same, different, '?' not refused
	CHECK(Compare("g=1\nslots=P1:host,P2:guest\n", "g=1\nslots=P1:host,P2:guest\n").empty());
	CHECK(Compare("g=1\nslots=P1:host,P2:guest\n", "g=1\nslots=P1:guest,P2:host\n") == "the players are in different slots (here P1:host,P2:guest, there "
		"P1:guest,P2:host): on both PCs the host's fighter goes in P1 and the guest's in P2");
	CHECK(Compare("g=1\nslots=P1:host,P2:?\n", "g=1\nslots=P1:guest,P2:host\n").empty());
	printf("0147: %s\n  %s\n  %s\n  %s\n", dExe.c_str(), dFiles.c_str(), dKind.c_str(), dMix.c_str());
	// two "PCs": the host learns the guest from its first hello (peer any), both on kpad0, the session runs
	{
		PeerRun r;
		const std::string desc = "g=00112233\nf0=aa\nslots=P1:host,P2:guest\n";
		Config c0 = PeerConfig(Kind::Host, Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), desc, SimLink(), "");
		Config c1 = PeerConfig(Kind::Join, Hello147("join", ex1.c_str(), "f1", "kpad0", "kpad1"), desc, SimLink(), "");
		const uint16_t joinPort = c1.localPort;
		c0.peer = "any";
		RunPeers(r, 120, c0, c1, 300);
		for (int p = 0; p < 2; p++)
			CHECK(r.started[p] && r.ran[p] == 120 && r.g[p].inputsBad == 0 && r.g[p].desyncFrame == -99);
		CHECK(r.g[0].Logged("[net] 0147: the other side's hello came from 127.0.0.1:" + std::to_string(joinPort)));
		printf("0147: the host on any address: %d frames on both sides; the guest at 127.0.0.1:%u\n", r.ran[0], (unsigned)joinPort);
	}
	// the host learning: a refusal for the mod files names the folders (each side's parts)
	{
		PeerRun r;
		const std::string desc = "g=00112233\nf0=aa\n";
		Config c0 = PeerConfig(Kind::Host, Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), desc, SimLink(), "");
		Config c1 = PeerConfig(Kind::Join, Hello147("join", ex1.c_str(), "f2", "kpad0", "kpad1"), desc, SimLink(), "");
		c0.peer = "any";
		std::string many;
		for (int i = 0; i < 120; i++)
			many += ",data/fighter/f" + std::to_string(i) + ":0000" + std::to_string(1000 + i);   // several chunks
		// 0151: a part's source after its hash ("g" a graphic pack's content replacement, "m" some of its files, none the update's)
		c0.parts = "(top):11111111,data/fighter/mario:22222222g,data/stage/s1:33333333m,data/sound/x:55555555g" + many;
		c1.parts = "(top):11111111,data/fighter/mario:2222aaaa,data/param/p:44444444g,data/sound/x:55555555" + many;
		RunPeers(r, 50, c0, c1, 200);
		for (int p = 0; p < 2; p++)
		{
			CHECK(r.started[p] && r.ran[p] == 0 && !r.s[p].Active());
			CHECK(r.s[p].EndReason().find("the game's files as Cemu loads them differ") != std::string::npos);
			CHECK(r.s[p].EndReason().find("; the folders that differ: different in data/fighter/mario [here ") != std::string::npos);
			CHECK(r.s[p].EndReason().find("data/sound") == std::string::npos);   // the same bytes from another source: not named
		}
		CHECK(r.s[0].EndReason().find("different in data/fighter/mario [here graphic pack, there update]; only here: data/stage/s1 [graphic pack + "
			"update]; only there: data/param/p [graphic pack]") != std::string::npos);
		CHECK(r.s[1].EndReason().find("different in data/fighter/mario [here update, there graphic pack]; only here: data/param/p [graphic pack]; "
			"only there: data/stage/s1 [graphic pack + update]") != std::string::npos);
		printf("0147: the mod files refused: host \"%s\"\n", r.s[0].EndReason().c_str());
	}
	// IsAnyPeer
	CHECK(IsAnyPeer("any") && IsAnyPeer("0.0.0.0:7001") && IsAnyPeer("") && !IsAnyPeer("26.1.2.3:7000") && !IsAnyPeer("127.0.0.1"));
}

// 0225: a refusal for the mod files with 20 folders different (the user's "and 7 more"): the refusal (the popup, net_result) names 12
// and "and 8 more"; the probe log's line names all 20, each with its tag
static void TestPartsAll0225()
{
	std::string mine = "(top):11111111", theirs = "(top):11111111";
	for (int i = 0; i < 20; i++)
	{
		const std::string name = Fmt0(",data/fighter/f%02d:", i);
		mine += name + Fmt0("%08x", 0x10000000 + i) + (i % 3 == 0 ? "g" : "");
		theirs += name + Fmt0("%08x", 0x20000000 + i) + (i % 5 == 0 ? "m" : "");
	}
	auto tagOf = [](int i, bool host) {
		const char* a = i % 3 == 0 ? "graphic pack" : "update";
		const char* b = i % 5 == 0 ? "graphic pack + update" : "update";
		if (!host)
			std::swap(a, b);
		return std::string(a) == b ? std::string(a) + " on both" : std::string("here ") + a + ", there " + b;
	};
	// the text itself: 12 then "and 8 more"; 0: all 20
	const std::string shortText = PartsDiffText(mine, theirs), all = PartsDiffText(mine, theirs, 0);
	CHECK(shortText.find("and 8 more") != std::string::npos && shortText.find("data/fighter/f11 [") != std::string::npos &&
		shortText.find("data/fighter/f12") == std::string::npos);
	CHECK(all.find("more") == std::string::npos && PartsDiffText(mine, mine, 0).empty());
	for (int i = 0; i < 20; i++)
		CHECK(all.find(Fmt0("data/fighter/f%02d [", i) + tagOf(i, true) + "]") != std::string::npos);
	// two "PCs" refused for them: each side's refusal short, its log line whole
	PeerRun r;
	const std::string desc = "g=00112233\nf0=aa\n";
	const std::string ex1 = "be400445:22210721:00112233aabbccdd";
	Config c0 = PeerConfig(Kind::Host, Hello147("host", ex1.c_str(), "f1", "kpad0", "kpad1"), desc, SimLink(), "");
	Config c1 = PeerConfig(Kind::Join, Hello147("join", ex1.c_str(), "f2", "kpad0", "kpad1"), desc, SimLink(), "");
	c0.peer = "any";
	c0.parts = mine;
	c1.parts = theirs;
	RunPeers(r, 50, c0, c1, 200);
	for (int p = 0; p < 2; p++)
	{
		CHECK(r.started[p] && r.ran[p] == 0 && !r.s[p].Active());
		CHECK(r.s[p].EndReason().find("; the folders that differ: different in data/fighter/f00 [") != std::string::npos &&
			r.s[p].EndReason().find("and 8 more") != std::string::npos && r.s[p].EndReason().find("data/fighter/f19") == std::string::npos);
		CHECK(r.g[p].Logged("[net] 0225: every folder that differs, each with its tag (the refusal below names the first 12 of each list): "
			"different in data/fighter/f00 ["));
		for (int i = 0; i < 20; i++)
			CHECK(r.g[p].Logged(Fmt0("data/fighter/f%02d [", i) + tagOf(i, p == 0) + "]"));
	}
	printf("0225: 20 folders refused: the refusal \"%s\"\n", r.s[0].EndReason().c_str());
}

// a side whose checksum parts at frame 60: GekkoNet's desync check finds it on both sides, both sessions end
// 0231: the match's end lingers on the caller's passes (cfg.lingerOnFrames, the probe's CEMU_SMASH4_NET_LINGER=frames): End returns at once,
// Tick polls once a pass and ends it once 300 ms went by and 19 polls were made (a pass every 16 ms; every 60 ms: 19 passes); the same
// match on both sides as with End's own linger (block): every frame's real inputs run, the recording written, the end's log line. A Start
// during a linger finishes it first; CutLinger ends it at the next Tick; FinishLinger(false) (a session destroyed while lingering) at once
static int PlayByHand(PeerGame& g, Session& s, int n)
{
	g.SaveNow(-1);
	int k = -1;
	for (; k < n - 1; k++)
	{
		const std::vector<uint8_t> in = RecordOf(g.port, k + 1 + (int)g.delay);
		g.haveLive = false;
		if (s.AtBoundary(k, in.data()) != Session::Result::Live || !g.haveLive)
			break;
		g.Ran(g.live);
		g.SaveNow(k + 1);
		std::this_thread::sleep_for(std::chrono::milliseconds(2));
	}
	return k + 1;
}

static void TestLingerOnFrames0231()
{
	const std::string desc = "g=00112233\nf0=aa\n";
	SimLink sim;
	sim.latencyMs = 20;
	sim.jitterMs = 4;
	for (int mode = 0; mode < 3; mode++)            // 0: block (0127's), 1: frames, a pass every 16 ms, 2: frames, a pass every 60 ms
	{
		PeerRun r;
		const std::string rec0 = "net_test_linger_host.rec", rec1 = "net_test_linger_join.rec";
		std::remove(rec0.c_str());
		std::remove(rec1.c_str());
		Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, sim, rec0), c1 = PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, sim, rec1);
		c0.lingerOnFrames = c1.lingerOnFrames = mode != 0;
		for (int p = 0; p < 2; p++)
			r.g[p].tickMs = mode == 2 ? 60 : 16;
		RunPeers(r, 300, c0, c1, 300);
		for (int p = 0; p < 2; p++)
		{
			PeerGame& g = r.g[p];
			CHECK(r.started[p] && r.ran[p] == 300 && !r.s[p].Active() && !r.s[p].Lingering());
			CHECK(g.Final(290));
			CHECK(g.inputsBad == 0 && g.tokensBad == 0 && g.desyncFrame == -99);
			CHECK(r.s[p].EndReason() == "the test's match end");
			CHECK(r.s[p].RecordingPath() == (p ? rec1 : rec0));
			std::ifstream f(p ? rec1 : rec0, std::ios::binary | std::ios::ate);
			CHECK(f.is_open() && f.tellg() > 0);
			CHECK(g.Logged("[net] the GekkoNet session ends: the test's match end"));
			if (mode == 0)
				CHECK(g.endMs >= 295 && g.lingerTicks == 0);
			else
				CHECK(g.endMs < 50 && g.lingerMs >= 295 && g.lingerTicks >= 18);
			if (mode == 2)
				CHECK(g.lingerMs >= 18 * 60);
		}
		printf("0231: the match's end, %s: End %.1f / %.1f ms, the linger %.0f / %.0f ms in %d / %d ticks\n", mode == 0 ? "block" : mode == 1 ?
			"frames (a pass every 16 ms)" : "frames (a pass every 60 ms)", r.g[0].endMs, r.g[1].endMs, r.g[0].lingerMs, r.g[1].lingerMs,
			r.g[0].lingerTicks, r.g[1].lingerTicks);
	}
	// a Start while lingering (the next match's session), CutLinger, FinishLinger(false): the host played by hand, its linger not ticked
	for (int mode = 0; mode < 3; mode++)
	{
		PeerRun r;
		const std::string rec0 = "net_test_linger2_host.rec";
		std::remove(rec0.c_str());
		Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, sim, rec0), c1 = PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, sim, "");
		c0.lingerOnFrames = c1.lingerOnFrames = true;
		for (int p = 0; p < 2; p++)
		{
			r.g[p].s = &r.s[p];
			r.g[p].port = p;
		}
		std::thread guest([&] { r.started[1] = r.s[1].Start(c1, &r.g[1]); if (r.started[1]) r.ran[1] = r.g[1].Run(120); });
		r.started[0] = r.s[0].Start(c0, &r.g[0]);
		CHECK(r.started[0]);
		if (r.started[0])
		{
			r.ran[0] = PlayByHand(r.g[0], r.s[0], 120);
			CHECK(r.ran[0] == 120);
			r.s[0].End("the test's match end", 300);
			CHECK(!r.s[0].Active() && r.s[0].Lingering() && r.s[0].RecordingPath() == rec0);
			if (mode == 0)
			{
				// the next session's Start: the linger finished first (the rest of it polled out, as End would have)
				Config c2 = c0;
				c2.recordPath.clear();
				c2.barrierTimeoutMs = 200;
				const auto t0 = std::chrono::steady_clock::now();
				r.s[0].Start(c2, &r.g[0]);
				CHECK(!r.s[0].Lingering() && std::chrono::steady_clock::now() - t0 >= std::chrono::milliseconds(250));
				r.s[0].End("the second session's end");
			}
			else if (mode == 1)
			{
				r.s[0].CutLinger();                  // (the title's shutdown)
				CHECK(r.s[0].Tick() && !r.s[0].Lingering());
			}
			else
			{
				r.s[0].FinishLinger(false);          // (a lingering session destroyed, the next title's install)
				CHECK(!r.s[0].Lingering());
			}
			std::ifstream f(rec0, std::ios::binary | std::ios::ate);
			CHECK(f.is_open() && f.tellg() > 0);
			CHECK(r.g[0].Logged("[net] the GekkoNet session ends: the test's match end"));
		}
		guest.join();
		s_portBase += 2;
	}
	{
		// the destructor of a lingering session: its recording written
		const std::string rec0 = "net_test_linger3_host.rec";
		std::remove(rec0.c_str());
		PeerRun r;
		Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, sim, rec0), c1 = PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, sim, "");
		c0.lingerOnFrames = c1.lingerOnFrames = true;
		auto s0 = std::make_unique<Session>();
		r.g[0].s = s0.get();
		r.g[1].s = &r.s[1];
		r.g[1].port = 1;
		std::thread guest([&] { r.started[1] = r.s[1].Start(c1, &r.g[1]); if (r.started[1]) r.ran[1] = r.g[1].Run(60); });
		r.started[0] = s0->Start(c0, &r.g[0]);
		CHECK(r.started[0]);
		if (r.started[0])
		{
			CHECK(PlayByHand(r.g[0], *s0, 60) == 60);
			s0->End("the test's match end", 300);
			CHECK(s0->Lingering());
			s0.reset();
			std::ifstream f(rec0, std::ios::binary | std::ios::ate);
			CHECK(f.is_open() && f.tellg() > 0);
		}
		guest.join();
		s_portBase += 2;
	}
}

static void TestPeerDesync()
{
	PeerRun r;
	const std::string desc = "g=1\n";
	SimLink none;
	r.g[1].corruptFrame = 60;
	RunPeers(r, 200, PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, none, ""), PeerConfig(Kind::Join, Hello("join", "none"), desc, none, ""));
	for (int p = 0; p < 2; p++)
	{
		CHECK(r.g[p].desyncFrame == 60 && r.ran[p] < 200 && r.s[p].EndReason().find("desync at frame 60") != std::string::npos);
	}
	printf("peers desync: %s | %s\n", r.s[0].EndReason().c_str(), r.s[1].EndReason().c_str());
}

// the other side leaves mid-match: this one ends (GekkoNet's disconnect)
static void TestPeerLeaves()
{
	PeerRun r;
	const std::string desc = "g=1\n";
	SimLink none;
	Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, none, ""), c1 = PeerConfig(Kind::Join, Hello("join", "none"), desc, none, "");
	for (int p = 0; p < 2; p++)
	{
		r.g[p].s = &r.s[p];
		r.g[p].port = p;
	}
	std::thread t0([&] { r.started[0] = r.s[0].Start(c0, &r.g[0]); r.ran[0] = r.g[0].Run(300); });
	std::thread t1([&] { r.started[1] = r.s[1].Start(c1, &r.g[1]); r.ran[1] = r.g[1].Run(100); });
	t0.join();
	t1.join();
	s_portBase += 2;
	CHECK(r.ran[1] == 100 && r.ran[0] < 300 && r.ran[0] >= 100);
	CHECK(r.s[0].EndReason().find("the other side left") == 0);
	printf("the guest left at frame 100: the host's session ended at frame %d (%s)\n", r.ran[0], r.s[0].EndReason().c_str());
}

static void TestCodec()
{
	// Compare's rules
	CHECK(Compare("a=1\nb=2\n", "b=2\na=1\n").empty());
	CHECK(Compare("a=1\n~i=x\n", "a=1\n~i=y\n").empty());
	CHECK(Compare("a=1\n~i=x\n", "a=2\n~i=y\n") == "a: here 1, there 2 (also: i: here x, there y)");
	CHECK(Compare("a=1\n", "") == "a: here 1, there (none)");
	CHECK(Compare("pad=none\n", "pad=none\n").empty() && !Compare("pad=vpad0\n", "pad=vpad0\n").empty());
	CHECK(Compare("a=1\nrole=host\n", "a=2\nrole=host\n", { "a", "role" }).empty());
	SimLink l;
	CHECK(SimLink::Parse("50,10,1", l) && l.latencyMs == 50 && l.jitterMs == 10 && l.lossPct == 1 && l.On());
	CHECK(SimLink::Parse("30", l) && l.latencyMs == 30 && l.jitterMs == 0 && !SimLink::Parse("x", l) && !SimLink::Parse("1,2,200", l));
	PadId id;
	CHECK(PadId::Parse("kpad3", id) && id.kind == PAD_KPAD && id.channel == 3 && id.Name() == "kpad3");
	CHECK(PadId::Parse("vpad0", id) && id.kind == PAD_VPAD && PadId::Parse("none", id) && id.kind == 0 && !PadId::Parse("kpad7", id) && !PadId::Parse("vpad", id));
	// VPAD: a read's buffer as Cemu writes it, encoded and decoded: the same bytes (motion and touch at rest)
	uint8_t v[VPAD_SIZE] = {}, back[VPAD_SIZE] = {}, rec[PAD_RECORD_SIZE];
	v[0] = 0x80; v[3] = 0x10; v[7] = 0x10;                       // hold A | R, trig R
	const float sticks[4] = { 0.5f, -0.25f, 0.0f, 1.0f };
	for (int i = 0; i < 4; i++)
	{
		uint32_t b;
		memcpy(&b, &sticks[i], 4);
		for (int j = 0; j < 4; j++)
			v[0x0C + 4 * i + j] = (uint8_t)(b >> (24 - 8 * j));
	}
	v[0xA0] = v[0xA3] = 0xFF;
	v[0xA1] = 0xC0;
	v[0x59] = v[0x61] = v[0x69] = 3;
	v[0x30] = 0x3F; v[0x31] = 0x80;                              // accXY.x 1.0
	v[0x6C] = 0x3F; v[0x6D] = 0x80; v[0x7C] = 0x3F; v[0x7D] = 0x80; v[0x8C] = 0x3F; v[0x8D] = 0x80;
	EncodeVpad(v, 1, 0, rec);
	CHECK(rec[0] == PAD_VPAD && rec[1] == PADF_SAMPLE && RecordActive(rec));
	int32_t ret = 9;
	uint32_t err = 9;
	CHECK(DecodeVpad(rec, back, ret, err) && ret == 1 && err == 0 && FirstDiff(v, back, VPAD_SIZE) == -1);
	uint8_t restRec[PAD_RECORD_SIZE];
	RestRecord(PAD_VPAD, 0, 0, restRec);
	CHECK(!RecordActive(restRec) && DecodeVpad(restRec, back, ret, err) && ret == 1 && back[0] == 0 && back[0xA1] == 0xC0);
	// KPAD Pro: the same; no controller: no sample (the buffer left as it was)
	uint8_t k[KPAD_SIZE] = {}, kb[KPAD_SIZE];
	k[0x5C] = KPAD_DEV_PRO; k[0x5F] = 22;
	k[0x63] = 0x10; k[0x67] = 0x10;                              // hold A, trig A
	k[0x6C] = 0x3F; k[0x6D] = 0x40;                              // left stick x 0.75
	k[0x83] = 1;                                                 // cable
	EncodeKpad(k, 1, rec);
	bool sample = false;
	CHECK(rec[0] == PAD_KPAD && rec[2] == KPAD_DEV_PRO && rec[3] == 22 && DecodeKpad(rec, kb, sample) && sample && FirstDiff(k, kb, KPAD_SIZE) == -1);
	EncodeKpad(k, 0, rec);
	memset(kb, 0x77, sizeof(kb));
	CHECK(DecodeKpad(rec, kb, sample) && !sample && kb[0] == 0x77 && !RecordActive(rec));
	CHECK(!DecodeVpad(rec, back, ret, err));                     // a KPAD record on a VPAD read: refused
	// a Wii remote with a Nunchuk: the core buttons and the stick
	uint8_t w[KPAD_SIZE] = {};
	w[0x5C] = 1; w[0x5F] = 1; w[2] = 0x08; w[0x60] = 0xBF; w[0x61] = 0x80;  // hold 0x0800, stick x -1
	EncodeKpad(w, 1, rec);
	CHECK(DecodeKpad(rec, kb, sample) && sample && FirstDiff(w, kb, KPAD_SIZE) == -1 && RecordActive(rec));
	printf("pad records: VPAD, KPAD (Pro, no controller, Nunchuk) round trips; Compare's rules\n");
}

// ---- 0143: the late input ----
// LocalInputMirror against GekkoNet's own InputBuffer (input.cpp, built here): the same frames taken, left out and repeated, the
// same records, for local delays 0, 1 and 3, a raise 1 -> 4 and a lowering 4 -> 2, adds at frames that skip and repeat
static std::vector<uint8_t> Rec8(int v)
{
	std::vector<uint8_t> r(8);
	for (int i = 0; i < 8; i++)
		r[i] = (uint8_t)(Mix((uint64_t)v * 7919 + 1) >> (8 * i));
	return r;
}

static bool MirrorSame(Gekko::InputBuffer& g, const LocalInputMirror& m, const char* what)
{
	if (g.GetLastReceivedFrame() != m.Last())
	{
		printf("mirror (%s): GekkoNet's last frame %d, the mirror's %d\n", what, g.GetLastReceivedFrame(), m.Last());
		return false;
	}
	for (int f = std::max(0, m.Last() - 127); f <= m.Last(); f++)
	{
		auto gi = g.GetInput(f, false);
		uint8_t mine[8];
		const bool have = m.Get(f, mine);
		if (gi->frame != f || !have || memcmp(gi->input.get(), mine, 8) != 0)
		{
			printf("mirror (%s): frame %d differs (GekkoNet's frame %d, the mirror %s)\n", what, f, gi->frame, have ? "has another record" : "has none");
			return false;
		}
	}
	return true;
}

static void TestLocalMirror()
{
	int cases = 0, adds = 0, left = 0;
	auto run = [&](uint8_t delay, int raiseAt, uint8_t raiseTo, int n, const char* what) {
		Gekko::InputBuffer g;
		g.Init(0, 6, 8);
		g.SetDelay(delay);                           // (gekko_set_local_delay before the first add)
		LocalInputMirror m;
		m.Init(delay, 8);
		int current = 0;
		for (int i = 0; i < n; i++)
		{
			if (i == raiseAt)
			{
				g.SetDelay(raiseTo);
				std::vector<int> taken;
				m.SetDelay(raiseTo, &taken);
				CHECK(m.Delay() == raiseTo);
				if (raiseTo > delay)
					CHECK((int)taken.size() == raiseTo);   // GekkoNet repeats the new delay's frames, not the difference
				else
					CHECK(taken.empty());
			}
			// a boundary's add, sometimes the same frame again (a stall's), sometimes a late add a frame on (the read in the step)
			const std::vector<uint8_t> r = Rec8(i);
			const int would = m.WouldLand(current);
			const int before = g.GetLastReceivedFrame();
			g.AddLocalInput(current, (u8*)r.data());
			const int f = m.AddLocal(current, r.data());
			CHECK(would == f);
			CHECK((f >= 0) == (g.GetLastReceivedFrame() > before));
			(f >= 0 ? adds : left)++;
			if (!MirrorSame(g, m, what))
			{
				CHECK(false);
				return;
			}
			if (i % 7 != 3)                          // (every 7th: the same frame added again)
				current++;
		}
		cases++;
	};
	run(0, -1, 0, 300, "delay 0");
	run(1, -1, 0, 300, "delay 1");
	run(3, -1, 0, 300, "delay 3");
	run(1, 100, 4, 300, "a raise 1 -> 4");
	run(4, 100, 2, 300, "a lowering 4 -> 2");
	run(0, 50, 2, 300, "a raise 0 -> 2");
	// the first add at a frame other than 0: no fillers past the slot rule (GekkoNet's: the add's own slot unused)
	{
		Gekko::InputBuffer g;
		g.Init(0, 6, 8);
		g.SetDelay(2);
		LocalInputMirror m;
		m.Init(2, 8);
		const std::vector<uint8_t> r = Rec8(5);
		g.AddLocalInput(5, (u8*)r.data());
		CHECK(m.AddLocal(5, r.data()) == -1);
		CHECK(MirrorSame(g, m, "a first add at frame 5"));
		cases++;
	}
	// the side channel's datagram
	std::vector<SideRec> recs(3);
	for (int i = 0; i < 3; i++)
		for (int j = 0; j < 32; j++)
			recs[i][j] = (uint8_t)(i * 40 + j);
	const std::vector<uint8_t> d = SideEncode(1234, recs);
	int first = 0;
	std::vector<SideRec> back;
	CHECK(d.size() == 5 + 3 * 32 && SideDecode(d.data(), d.size(), first, back) && first == 1234 && back.size() == 3 && back[2] == recs[2]);
	CHECK(!SideDecode(d.data(), d.size() - 1, first, back) && back.empty());
	CHECK(!SideDecode(d.data(), 4, first, back));
	std::vector<uint8_t> bad = d;
	bad[4] = 5;
	CHECK(!SideDecode(bad.data(), bad.size(), first, back));
	CHECK(MedianMs({}) == 0.f && MedianMs({ 30.f, 10.f, 20.f }) == 20.f && MedianMs({ 10.f, 40.f, 20.f, 30.f }) == 25.f && MedianMs({ 0.f, 50.f }) == 50.f);
	CHECK(GekkoDelay(4, Late::On) == 3 && GekkoDelay(4, Late::Count) == 4 && GekkoDelay(4, Late::Off) == 4 && GekkoDelay(0, Late::On) == 0);
	Late l = Late::Off;
	CHECK(ParseLate("ON", l) && l == Late::On && ParseLate("count", l) && l == Late::Count && ParseLate("off", l) && l == Late::Off && !ParseLate("yes", l));
	printf("local input mirror: %d cases against GekkoNet's InputBuffer, %d adds taken, %d left out, every frame's record the same; the side "
		"channel's datagram; the median\n", cases, adds, left);
}

// two sides over loopback with the late input: each frame's step reads the pad (the record read in step P: Press(port, P)) after a
// dead window (the draw, the wait) that follows the boundary; the scene step before the step looks at the side channel (LateCatch)
struct LateGame : Game
{
	static constexpr int F0 = 3;
	struct Save { uint64_t state; uint32_t gen, cs; };
	Session* s = nullptr;
	int port = 0;
	uint32_t D = 3;                                  // the press-to-use (the session's delay)
	Late late = Late::On;
	uint64_t state = 0x5EED;
	std::map<uint32_t, Save> saves;
	uint32_t genNext = 1;
	bool haveLive = false;
	FrameInput live;
	std::map<int, std::vector<uint8_t>> ranWith;     // frame -> the inputs it last ran with
	std::map<int, uint64_t> stateAfter;
	std::map<int, std::vector<uint8_t>> own;         // frame -> this side's record GekkoNet took for it (the mirror's view)
	int lastOwn = -1;
	int channelAt = 20, raiseAt = -1, deadMs = 5, restMs = 3;
	uint32_t raiseTo = 0;
	int raisedAt = -1;
	uint64_t corrections = 0, tokensBad = 0, noop = 0, ranWithTrue = 0, caught = 0, lateAtD = 0, lateElse = 0, lateLeft = 0;
	int unconfirmedFrame = -1;
	std::string unconfirmedWhy;
	int desyncFrame = -99;
	std::mutex logMu;
	std::vector<std::string> logs;

	static uint32_t Cs(uint64_t st) { return (uint32_t)(st ^ (st >> 32)); }
	static std::vector<uint8_t> Press(int port, int p)
	{
		std::vector<uint8_t> r(PAD_RECORD_SIZE, 0);
		if (p < 0)
			return r;
		const uint64_t v = Mix(0x4C415445ull * (uint64_t)(port + 1) + (uint64_t)(p / 3) * 15485863);
		r[0] = PAD_VPAD + (uint8_t)port;
		r[1] = PADF_SAMPLE;
		for (int i = 0; i < 8; i++)
			r[4 + i] = (uint8_t)(v >> (8 * i));
		return r;
	}
	void Own(int f, const std::vector<uint8_t>& r)
	{
		if (own.empty())
			for (int i = 0; i < f; i++)
				own[i] = std::vector<uint8_t>(PAD_RECORD_SIZE, 0);   // GekkoNet's fillers
		own[f] = r;
		lastOwn = std::max(lastOwn, f);
	}
	void SaveNow(int f)
	{
		const uint32_t sp = (uint32_t)(F0 + f + 1);
		Save r{ state, genNext++, Cs(state) };
		saves[sp] = r;
		s->FrameSaved(f, Token{ sp, r.gen }, r.cs);
	}
	bool HeldSave(int f, Token& token, uint32_t& checksum) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end())
			return false;
		token = Token{ it->first, it->second.gen };
		checksum = it->second.cs;
		return true;
	}
	void Ran(const FrameInput& in)
	{
		state = StepBoth(state, in.bytes.data());
		ranWith[in.frame] = in.bytes;
		stateAfter[in.frame] = state;
	}
	bool Correct(int f, const Token& token, const std::vector<FrameInput>& rolling) override
	{
		auto it = saves.find((uint32_t)(F0 + f + 1));
		if (it == saves.end() || !(Token{ it->first, it->second.gen } == token))
		{
			tokensBad++;
			return false;
		}
		corrections++;
		state = it->second.state;
		for (auto& in : rolling)
		{
			Ran(in);
			SaveNow(in.frame);
		}
		return true;
	}
	bool RanWith(int, const std::vector<FrameInput>& rolling) override
	{
		for (auto& in : rolling)
		{
			auto it = ranWith.find(in.frame);
			if (it == ranWith.end() || it->second != in.bytes)
				return false;
		}
		ranWithTrue++;
		return true;
	}
	void AlreadyRan(int, const std::vector<FrameInput>&) override { noop++; }
	void LateUnconfirmed(int f, int, const std::string& why) override
	{
		unconfirmedFrame = f;
		unconfirmedWhy = why;
	}
	void Live(const FrameInput& in) override
	{
		haveLive = true;
		live = in;
	}
	void Desync(int f, uint32_t, uint32_t) override { desyncFrame = f; }
	void Log(const std::string& line) override
	{
		std::lock_guard<std::mutex> l(logMu);
		logs.push_back(line);
	}
	bool Logged(const std::string& part)
	{
		std::lock_guard<std::mutex> l(logMu);
		for (auto& x : logs)
			if (x.find(part) != std::string::npos)
				return true;
		return false;
	}
	int Run(int n)
	{
		SaveNow(-1);
		int k = -1;
		for (; k < n - 1; k++)
		{
			if (k + 1 == channelAt)
				s->SetLateChannel(true);
			if (k + 1 == raiseAt && s->RaiseLocalDelay(raiseTo))
			{
				// GekkoNet repeats the last record taken over the new local delay's frames
				const uint32_t g = GekkoDelay(raiseTo, late);
				const std::vector<uint8_t> last = own[lastOwn];
				const int from = lastOwn;
				for (uint32_t i = 1; i <= g; i++)
					Own(from + (int)i, last);
				D = raiseTo;
				raisedAt = k + 1;
			}
			const std::vector<uint8_t> bin = Press(port, k);   // the last step's read
			const int lands = s->LocalLandsAt(k);
			haveLive = false;
			Session::Result r = s->AtBoundary(k, bin.data());
			while (r == Session::Result::AfterBatch)
				r = s->AtBoundary(k, bin.data());      // (the batch ran inside Correct)
			if (r == Session::Result::Ended)
				break;
			if (r != Session::Result::Live || !haveLive || live.frame != k + 1)
			{
				CHECK(false);
				break;
			}
			if (lands >= 0)
				Own(lands, bin);
			std::this_thread::sleep_for(std::chrono::milliseconds(deadMs));   // the dead window
			if (s->LateCatch(k + 1, live.bytes.data()))
				caught++;
			if (!s->Active())
				break;
			if (late == Late::On)
			{
				const std::vector<uint8_t> rec = Press(port, k + 1);   // the read in step k + 1
				const int f = s->AddLocalLate(rec.data());
				if (f >= 0)
				{
					Own(f, rec);
					(f == k + 1 + (int)D ? lateAtD : lateElse)++;
				}
				else
					lateLeft++;
			}
			Ran(live);
			SaveNow(k + 1);
			std::this_thread::sleep_for(std::chrono::milliseconds(restMs));
		}
		if (s->Active())
			s->End("the test's match end", 300);
		return k + 1;
	}
};

struct LateRun
{
	LateGame g[2];
	Session s[2];
	int ran[2] = { 0, 0 };
	bool started[2] = { false, false };
};

static void RunLate(LateRun& r, int n, const Config& c0, const Config& c1)
{
	for (int p = 0; p < 2; p++)
	{
		r.g[p].s = &r.s[p];
		r.g[p].port = p;
		r.g[p].D = (p ? c1 : c0).delay;
		r.g[p].late = (p ? c1 : c0).late;
	}
	std::thread t[2];
	for (int p = 0; p < 2; p++)
		t[p] = std::thread([&r, p, n, &c0, &c1] {
			r.started[p] = r.s[p].Start(p ? c1 : c0, &r.g[p]);
			if (r.started[p])
				r.ran[p] = r.g[p].Run(n);
		});
	for (auto& x : t)
		x.join();
	s_portBase += 2;
}

// both sides ran every frame (but the last few) last with the same inputs, each side's half the record its GekkoNet took, in the
// straight run's state
static bool LateSame(LateRun& r, int last)
{
	uint64_t st = 0x5EED;
	for (int f = 0; f <= last; f++)
	{
		std::vector<uint8_t> both(2 * PAD_RECORD_SIZE, 0);
		for (int p = 0; p < 2; p++)
		{
			auto o = r.g[p].own.find(f);
			if (o == r.g[p].own.end())
			{
				printf("late: frame %d: port %d's record never taken\n", f, p + 1);
				return false;
			}
			memcpy(both.data() + p * PAD_RECORD_SIZE, o->second.data(), PAD_RECORD_SIZE);
		}
		st = StepBoth(st, both.data());
		for (int p = 0; p < 2; p++)
		{
			auto a = r.g[p].ranWith.find(f);
			auto b = r.g[p].stateAfter.find(f);
			if (a == r.g[p].ranWith.end() || a->second != both || b->second != st)
			{
				printf("late: port %d: frame %d %s\n", p + 1, f, a == r.g[p].ranWith.end() ? "not run" : a->second != both ? "ran with other inputs" : "in another state");
				return false;
			}
		}
	}
	return true;
}

static void TestLateInput(Late mode, int n)
{
	LateRun r;
	SimLink sim;
	sim.latencyMs = 22;
	sim.jitterMs = 5;
	sim.lossPct = 2;
	Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), "g=1\n", sim, "");
	Config c1 = PeerConfig(Kind::Join, Hello("join", "kpad0"), "g=1\n", sim, "");
	for (Config* c : { &c0, &c1 })
	{
		c->delay = 3;
		c->late = mode;
	}
	const int raiseAt = n / 2;
	for (int p = 0; p < 2; p++)
	{
		r.g[p].raiseAt = raiseAt;                    // the auto delay's raise (both sides decide the same)
		r.g[p].raiseTo = 4;
	}
	RunLate(r, n, c0, c1);
	uint64_t catches = 0, would = 0, noop = 0;
	for (int p = 0; p < 2; p++)
	{
		LateGame& g = r.g[p];
		const LateStats& l = r.s[p].GetLateStats();
		const LinkStats* ls = r.s[p].GetLinkStats();
		CHECK(r.started[p] && r.ran[p] == n && r.s[p].EndReason() == "the test's match end");
		CHECK(g.tokensBad == 0 && g.desyncFrame == -99 && g.unconfirmedFrame == -1);
		CHECK(g.raisedAt == raiseAt && r.s[p].GetConfig().delay == 4);
		CHECK(r.g[p].Logged(Fmt0("GekkoNet's local delay %d", mode == Late::On ? 2 : 3)));
		// the corrections the game made are GekkoNet's loads but the no-op ones (no batch for those)
		CHECK(g.corrections == r.s[p].GetStats().loads && g.noop == l.noopLoads && g.ranWithTrue == l.noopLoads);
		CHECK(l.unconfirmed == 0);
		CHECK(l.confirmed + l.differed <= l.catches + l.wouldCatch);
		CHECK(ls == nullptr);                        // (the link is gone once the session ended)
		if (mode == Late::On)
		{
			// press-to-use D: each read's record taken lands at P + D (but the raise's frames, left out until the frames catch up)
			CHECK(g.lateAtD > (uint64_t)(n - 20) && g.lateElse == 0 && g.lateLeft >= 1 && g.lateLeft <= 4);
			CHECK(l.addsRead == g.lateAtD && l.addsReadLeft == g.lateLeft && l.wouldCatch == 0);
			CHECK(l.catches == g.caught && l.polls >= (uint64_t)n);
		}
		else
			CHECK(l.addsRead == 0 && l.catches == 0 && l.noopLoads == 0 && g.caught == 0 && l.addsBoundary >= (uint64_t)(n - 10));
		catches += l.catches;
		would += l.wouldCatch;
		noop += l.noopLoads;
	}
	CHECK(LateSame(r, n - 12));
	if (mode == Late::On)
		CHECK(catches > 0 && noop > 0);
	else
		CHECK(would > 0);
	printf("late input %s (press-to-use 3, raised to 4 at frame %d; 22 ms +- 5, 2 %% lost): %d frames, the same inputs and states on both sides; "
		"caught %llu, would have caught %llu, no-op loads %llu; host: %s\n", LateName(mode), raiseAt, n, (unsigned long long)catches,
		(unsigned long long)would, (unsigned long long)noop, r.s[0].StatsText().c_str());
}

// a side channel that lies (the host's records from frame 100 sent with a byte flipped): the guest's catches never confirmed: it
// ends the session (no frame runs on for long with a record GekkoNet never had). GekkoNet's desync detection off here, so the safety
// net is what ends it (on, as the probe has it, whichever finds it first ends the session: checked after)
static void TestLateBadSideChannel()
{
	LateRun r;
	Config c0 = PeerConfig(Kind::Host, Hello("host", "vpad0"), "g=1\n", SimLink(), "");
	Config c1 = PeerConfig(Kind::Join, Hello("join", "kpad0"), "g=1\n", SimLink(), "");
	for (Config* c : { &c0, &c1 })
	{
		c->delay = 3;
		c->late = Late::On;
		c->stallTimeoutMs = 1500;
		c->desyncDetection = false;
	}
	c0.sideCorruptFrom = 100;
	RunLate(r, 400, c0, c1);
	const LateGame& g = r.g[1];
	const LateStats& l = r.s[1].GetLateStats();
	CHECK(r.started[0] && r.started[1]);
	CHECK(g.unconfirmedFrame >= 100 && g.unconfirmedFrame < 120 && !g.unconfirmedWhy.empty());
	CHECK(r.s[1].EndReason().find("0143: a late catch GekkoNet never confirmed") == 0);
	CHECK(l.unconfirmed >= 1 && l.catches >= 1);
	CHECK(r.ran[1] < 140 && r.ran[1] >= 100);
	CHECK(r.s[0].EndReason() != "the test's match end");    // the host: the other side left
	CHECK(r.g[0].unconfirmedFrame == -1);
	CHECK(LateSame(r, 95));
	printf("late input, a lying side channel: the guest caught frame %d's record, never confirmed: ended at frame %d (%s); the host: %s\n",
		g.unconfirmedFrame, r.ran[1], r.s[1].EndReason().c_str(), r.s[0].EndReason().c_str());
	// GekkoNet's desync detection on: the session still ends within a few frames of the lie, by one or the other
	LateRun r2;
	for (Config* c : { &c0, &c1 })
	{
		c->desyncDetection = true;
		c->localPort = (uint16_t)(s_portBase + (c == &c0 ? 0 : 1));
		c->peer = "127.0.0.1:" + std::to_string(s_portBase + (c == &c0 ? 1 : 0));
	}
	RunLate(r2, 400, c0, c1);
	const std::string why = r2.s[1].EndReason();
	CHECK(why.find("0143: a late catch GekkoNet never confirmed") == 0 || why.find("GekkoNet found a desync at frame 1") == 0);
	CHECK(r2.ran[1] >= 100 && r2.ran[1] < 140 && r2.ran[0] < 400);
	printf("  with GekkoNet's desync detection: the guest ended at frame %d (%s)\n", r2.ran[1], why.c_str());
}

// the side channel's datagram goes with GekkoNet's next one through the simulated link: dropped with it, delayed the same, and
// GekkoNet's datagrams see the same losses and delays as without the side channel (no draw of its own)
static void TestLateSimSameDelay()
{
	SimLink sim;
	sim.latencyMs = 30;
	sim.jitterMs = 10;
	sim.lossPct = 20;
	const uint16_t pa = s_portBase, pb = (uint16_t)(s_portBase + 1);
	const std::string toB = "127.0.0.1:" + std::to_string(pb), toA = "127.0.0.1:" + std::to_string(pa);
	std::vector<int> gotPlain, gotWith;
	uint64_t sideRecv = 0, pairsSameTime = 0, pairs = 0, sideAlone = 0;
	for (int withSide = 0; withSide < 2; withSide++)
	{
		Link a, b;
		std::string err;
		CHECK(a.Open(pa, toB, sim, 7, err));
		CHECK(b.Open(pb, toA, SimLink(), 8, err));
		std::map<int, std::chrono::steady_clock::time_point> gk, sd;
		const int N = 200;
		for (int i = 0; i < N; i++)
		{
			if (withSide)
			{
				std::vector<SideRec> recs(1);
				recs[0][0] = (uint8_t)i;
				recs[0][1] = (uint8_t)(i >> 8);
				const auto d = SideEncode(i, recs);
				a.SendSide(d.data(), d.size());
			}
			uint8_t pkt[8] = { 'g', 'k', (uint8_t)i, (uint8_t)(i >> 8), 0, 0, 0, 0 };
			a.Send(pkt, sizeof(pkt));
			std::this_thread::sleep_for(std::chrono::milliseconds(1));
			for (auto& p : b.Receive())
				if (p.data.size() == 8)
					gk.emplace(p.data[2] | (p.data[3] << 8), std::chrono::steady_clock::now());
			uint8_t rec[PAD_RECORD_SIZE];
			for (int j = std::max(0, i - 60); j <= i; j++)
				if (!sd.count(j) && b.SideRecord(j, rec))
					sd.emplace(j, std::chrono::steady_clock::now());
		}
		const auto end = std::chrono::steady_clock::now() + std::chrono::milliseconds(200);
		while (std::chrono::steady_clock::now() < end)
		{
			for (auto& p : b.Receive())
				if (p.data.size() == 8)
					gk.emplace(p.data[2] | (p.data[3] << 8), std::chrono::steady_clock::now());
			uint8_t rec[PAD_RECORD_SIZE];
			for (int j = std::max(0, N - 120); j < N; j++)
				if (!sd.count(j) && b.SideRecord(j, rec))
					sd.emplace(j, std::chrono::steady_clock::now());
			std::this_thread::sleep_for(std::chrono::milliseconds(1));
		}
		std::vector<int>& got = withSide ? gotWith : gotPlain;
		for (auto& [i, t] : gk)
			got.push_back(i);
		if (withSide)
		{
			const LinkStats& st = a.Stats();
			CHECK(st.sideSent == (uint64_t)N && st.sideWithGekko == (uint64_t)N && st.sideOwnDraw == 0);
			CHECK(st.sideDropped == st.simDropped && st.simDropped > 0);
			sideRecv = b.Stats().sideReceived;
			CHECK(sideRecv == (uint64_t)N - st.sideDropped);
			for (auto& [i, t] : sd)
			{
				auto it = gk.find(i);
				if (it == gk.end())
					sideAlone++;
				else
				{
					pairs++;
					const auto dt = it->second > t ? it->second - t : t - it->second;
					if (dt <= std::chrono::milliseconds(4))
						pairsSameTime++;
				}
			}
		}
		a.Close();
		b.Close();
	}
	CHECK(gotPlain == gotWith);                      // GekkoNet's datagrams: the same ones through
	CHECK(sideAlone == 0 && pairs == sideRecv && pairsSameTime >= pairs * 9 / 10);
	s_portBase += 2;
	printf("side channel on the simulated link (30 ms +- 10, 20 %% lost): %zu of 200 GekkoNet datagrams through, the same with the side channel; "
		"%llu side datagrams through, each with its GekkoNet datagram (%llu of them within 4 ms of it)\n", gotPlain.size(),
		(unsigned long long)sideRecv, (unsigned long long)pairsSameTime);
}

// 0148 (F2): the match link: the hellos (the host learning the guest), a message resent until acknowledged, a lost message and a
// lost ack, the latest of a type kept (an older or resent one dropped), the other side started again (a new nonce), the hellos compared
static void TestMatchLink0148()
{
	using Smash4Net::MatchLink;
	auto waitFor = [](auto cond, int ms) {
		const auto until = std::chrono::steady_clock::now() + std::chrono::milliseconds(ms);
		while (!cond() && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		return cond();
	};
	MatchLink host, guest;
	std::string err;
	CHECK(host.Open(47302, "any", err));
	CHECK(!host.PeerKnown());
	// the host posts its set-up before the guest is heard from: kept until the guest's hello
	std::vector<uint8_t> m(1198);
	for (size_t i = 0; i < m.size(); i++)
		m[i] = (uint8_t)(i * 7);
	CHECK(host.Post('M', 1, m));
	CHECK(!host.Post('M', 2, std::vector<uint8_t>(MatchLink::MAX_PAYLOAD + 1)));    // too big for one datagram
	host.SetHello("f2=1\nrole=host\nmatch=copy\npatches=0101-0148\nstagekinds=0x96\nhooks=on\n");
	// the guest's first two hellos lost: resent every 100 ms
	guest.SetDropFilter([](char t, uint32_t, uint32_t attempt) { return t == 'H' && attempt < 2; });
	CHECK(guest.Open(47303, "127.0.0.1:47302", err));
	guest.SetHello("f2=1\nrole=join\nmatch=copy\npatches=0101-0148\nstagekinds=0x96\nhooks=on\n");
	CHECK(waitFor([&] { return host.PeerKnown() && guest.HelloAcked() && host.HelloAcked(); }, 3000));
	CHECK(host.PeerAddr() == "127.0.0.1:47303");
	CHECK(guest.Stats().dropped >= 2 && guest.Stats().resent >= 2);
	CHECK(Smash4Net::MatchHelloCompare(host.PeerHello(), guest.PeerHello()).empty());
	uint32_t seq = 0;
	std::vector<uint8_t> got;
	CHECK(waitFor([&] { return guest.Latest('M', seq, got); }, 2000) && seq == 1 && got == m && host.Acked('M', 1));
	// a lost message ('S' dropped three times) and a lost ack (the guest's first ack of 'T' dropped): both still arrive, once each
	host.SetDropFilter([](char t, uint32_t, uint32_t attempt) { return t == 'S' && attempt < 3; });
	guest.SetDropFilter([](char t, uint32_t, uint32_t) { static int n = 0; return t == 'a' && n++ == 0; });
	const auto t0 = std::chrono::steady_clock::now();
	CHECK(host.Post('S', 1, { 1, 0x2A, 0, 0, 0, 0, 0, 0, 0xFF, 0, 0, 0 }));
	CHECK(host.Post('T', 1, std::vector<uint8_t>(0x23C, 0x11)));
	CHECK(waitFor([&] { return host.Acked('S', 1) && host.Acked('T', 1); }, 3000));
	CHECK(std::chrono::steady_clock::now() - t0 >= std::chrono::milliseconds(250));     // three resends at least 100 ms apart
	CHECK(guest.Latest('S', seq, got) && seq == 1 && got.size() == 12 && got[1] == 0x2A);
	CHECK(guest.Latest('T', seq, got) && got.size() == 0x23C);
	CHECK(guest.Stats().dupes >= 1);                   // the 'T' resent after its lost ack: acknowledged again, dropped
	// a newer set-up replaces it; an older one (late) is dropped
	host.SetDropFilter(nullptr);
	guest.SetDropFilter(nullptr);
	m[0] = 0x55;
	CHECK(host.Post('M', 2, m));
	CHECK(waitFor([&] { return guest.Latest('M', seq, got) && seq == 2; }, 2000) && got[0] == 0x55);
	CHECK(host.Post('M', 1, std::vector<uint8_t>(4, 9)));
	CHECK(waitFor([&] { return host.Acked('M', 1); }, 2000));
	CHECK(guest.Latest('M', seq, got) && seq == 2 && got[0] == 0x55);
	// 0149: the guest's pick, acknowledged by this host
	CHECK(guest.Post('P', 1, std::vector<uint8_t>(0x86, 5)));
	CHECK(waitFor([&] { return guest.Acked('P', 1); }, 2000));
	// the host started again (a new run: a new nonce): its numbers start over and are taken, and the guest sends it everything again
	host.Close();
	MatchLink host2;
	CHECK(host2.Open(47302, "any", err));
	host2.SetHello("f2=1\nrole=host\nmatch=copy\npatches=0101-0148\nstagekinds=0x96\nhooks=on\n");
	CHECK(host2.Post('M', 1, std::vector<uint8_t>(8, 3)));
	guest.SetHello("f2=1\nrole=join\nmatch=copy\npatches=0101-0148\nstagekinds=0x96\nhooks=on\n ");   // a new text: sent again (the new host learns it)
	CHECK(waitFor([&] { return guest.Latest('M', seq, got) && seq == 1 && got.size() == 8; }, 3000));
	CHECK(waitFor([&] { return host2.Latest('P', seq, got) && seq == 1 && got.size() == 0x86; }, 3000));
	// the hellos compared
	CHECK(Smash4Net::MatchHelloCompare("f2=1\nrole=host\nmatch=copy\npatches=0101-0148\nstagekinds=0x96\nhooks=on\n",
		"f2=1\nrole=host\nmatch=copy\npatches=0101-0147\nstagekinds=0x80\nhooks=off\n") == "both sides are host (one hosts, the other joins); the builds: "
		"here 0101-0148, there 0101-0147 (both PCs need the same build); the stage kinds' limit: here 0x96, there 0x80 (not the same exe); the match "
		"copy's hooks: here on, there off");
	const auto st = guest.Stats();
	printf("0148: the match link: hellos (two lost) and the host learning the guest, a set-up of %u bytes, a message lost three times and an "
		"ack lost, a newer set-up kept over a late older one, the host started again; the guest sent %llu (resent %llu, dropped %llu), received "
		"%llu (dupes %llu)\n", (unsigned)m.size(), (unsigned long long)st.sent, (unsigned long long)st.resent, (unsigned long long)st.dropped,
		(unsigned long long)st.received, (unsigned long long)st.dupes);
}

// 0151: the graphic packs in the hellos: MEM2's range ("mem2", the Extended Memory pack's [RAM] mapping) and the packs that change memory or code
// ("gpacks"): the plain sentences a refusal shows, a side without the keys (a recording from before 0151: MEM2's default, packs not compared)
static void TestPacks0151()
{
	const std::string ext = "0x10000000-0x80000000", def = "0x10000000-0x50000000";
	CHECK(Smash4Net::Mem2Words(ext, ext).empty() && Smash4Net::Mem2Words(def, def).empty());
	CHECK(Smash4Net::Mem2Words(ext, def) == "the Extended Memory pack is on here, off there (MEM2 1792 MiB here, 1024 MiB there): both PCs need the same "
		"graphic packs, with the modpack's Extended Memory pack on (Cemu: Options, Graphic packs)");
	CHECK(Smash4Net::Mem2Words(def, ext).find("the Extended Memory pack is off here, on there (MEM2 1024 MiB here, 1792 MiB there)") == 0);
	CHECK(Smash4Net::Mem2Words(ext, "0x10000000-0x60000000").find("MEM2 differs (MEM2 1792 MiB here, 1280 MiB there: the graphic packs' [RAM] mappings "
		"differ)") == 0);
	CHECK(Smash4Net::Mem2Words("", def).empty() && Smash4Net::Mem2Words("(none)", def).empty());   // no key: MEM2's default
	CHECK(Smash4Net::Mem2Words("", ext).find("off here, on there") != std::string::npos);
	CHECK(Smash4Net::Mem2Words("junk", ext).find("MEM2 isn't read the same way (here junk, there 0x10000000-0x80000000)") == 0);
	const std::string em = "Extended Memory [ram]", both = "60FPS [patches]; Extended Memory [ram]";
	CHECK(Smash4Net::GpacksWords(em, em).empty() && Smash4Net::GpacksWords("none", "none").empty());
	CHECK(Smash4Net::GpacksWords("(not read)", em).empty() && Smash4Net::GpacksWords("", em).empty() && Smash4Net::GpacksWords(em, "(none)").empty());
	CHECK(Smash4Net::GpacksWords(both, em) == "the graphic packs that change the game's memory or code differ (only here: 60FPS [patches]; only there: none): "
		"both PCs need the same graphic packs, with the modpack's Extended Memory pack on (packs that only change the picture don't matter)");
	CHECK(Smash4Net::GpacksWords("none", em).find("(only here: none; only there: Extended Memory [ram])") != std::string::npos);
	// the battle's hello compare: both keys refused with their sentences, the rest as before
	const std::string h = "proto=s4net2\npatches=0101-0151\nrole=host\n", g = "proto=s4net2\npatches=0101-0151\nrole=join\n";
	CHECK(Smash4Net::Compare(h + "mem2=" + ext + "\ngpacks=" + em + "\n", g + "mem2=" + ext + "\ngpacks=" + em + "\n").empty());
	const std::string d = Smash4Net::Compare(h + "mem2=" + ext + "\ngpacks=" + em + "\n", g + "mem2=" + def + "\ngpacks=none\n");
	// (the hellos' roles name the sides: the refused side shows these words too, so "here" / "there" would read backwards there)
	CHECK(d.find("the graphic packs that change the game's memory or code differ (only on the host's PC: Extended Memory [ram]; only on the guest's PC: "
		"none)") != std::string::npos);
	CHECK(d.find("the Extended Memory pack is on for the host's PC, off for the guest's PC (MEM2 1792 MiB with it, 1024 MiB without): both PCs need") ==
		0);
	CHECK(d.find("the Extended Memory pack is on for the host's PC") == Smash4Net::Compare(g + "mem2=" + def + "\ngpacks=none\n", h + "mem2=" + ext +
		"\ngpacks=" + em + "\n").find("the Extended Memory pack is on for the host's PC, off for the guest's PC (MEM2 1792 MiB with it, 1024 MiB without)"));
	CHECK(Smash4Net::Compare(h, g + "mem2=" + def + "\n").empty());   // an older hello (a recording) against the default: no refusal
	CHECK(Smash4Net::Compare(h, g + "mem2=" + ext + "\n").find("on for the guest's PC, off for the host's PC") != std::string::npos);
	CHECK(Smash4Net::Mem2Words(ext, "0x10000000-0x60000000", "host", "join").find("MEM2 differs (MEM2 1792 MiB on the host's PC, 1280 MiB on the "
		"guest's PC: ") == 0);
	// a replay: this PC against the recording
	const std::string rp = "proto=s4net2\npatches=0101-0151\nrole=replay\n";
	CHECK(Smash4Net::Compare(rp + "mem2=" + def + "\n", h + "mem2=" + ext + "\n").find("the Extended Memory pack is on for the recording, off for this PC "
		"(MEM2 1792 MiB with it, 1024 MiB without)") != std::string::npos);
	CHECK(Smash4Net::GpacksWords("none", em, "replay", "host").find("(only on this PC: none; only in the recording: Extended Memory [ram])") !=
		std::string::npos);
	CHECK(Smash4Net::GpacksWords("none", em, "host", "host").find("(only here: none; only there: Extended Memory [ram])") != std::string::npos);
	// the match link's hello
	const std::string mh = "f2=1\nrole=host\nmatch=pick\npatches=0101-0151\nstagekinds=0x96\nhooks=on\ncontrols=on\n";
	const std::string mg = "f2=1\nrole=join\nmatch=pick\npatches=0101-0151\nstagekinds=0x96\nhooks=on\ncontrols=on\n";
	CHECK(Smash4Net::MatchHelloCompare(mh + "mem2=" + ext + "\ngpacks=" + em + "\n", mg + "mem2=" + ext + "\ngpacks=" + em + "\n").empty());
	const std::string md = Smash4Net::MatchHelloCompare(mh + "mem2=" + def + "\ngpacks=none\n", mg + "mem2=" + ext + "\ngpacks=" + em + "\n");
	CHECK(md.find("the Extended Memory pack is on for the guest's PC, off for the host's PC") == 0 && md.find("; the graphic packs that change the game's "
		"memory or code differ (only on the host's PC: none; only on the guest's PC: Extended Memory [ram])") != std::string::npos);
	printf("0151: the graphic packs: \"%s\"\n", md.c_str());
}

// 0152 (run 92's dry run): the descriptor's "players" (each entrant's number / colour: two alike refused on either side, a difference refused,
// a side without the key not compared); the match link's hello with each side's stage ("stage": each against host refused, a side without
// it not compared); the each flow's messages over the link both ways: the pick and stage ('P', 'G'; the guest's 'G' lost twice) and the
// host's stage with both picks ('S', 48 bytes)
static void TestEach0152()
{
	using Smash4Net::MatchLink;
	const std::string ok = "players=P1:0/0,P2:1/1\n", dup = "players=P1:0/0,P2:0/0,dup=P1+P2\n";
	CHECK(Smash4Net::Compare(ok, ok).empty());
	const std::string d1 = Smash4Net::Compare(dup, dup), d2 = Smash4Net::Compare(ok, dup);
	CHECK(d1.find("two players have the same player number (here P1:0/0,P2:0/0,dup=P1+P2, there P1:0/0,P2:0/0,dup=P1+P2)") != std::string::npos &&
		d1.find("go back to the character select") != std::string::npos);
	CHECK(d2.find("two players have the same player number (there P1:0/0,P2:0/0,dup=P1+P2)") != std::string::npos);
	CHECK(Smash4Net::Compare(ok, "players=P1:1/1,P2:0/0\n").find("the players' numbers / colours differ (here P1:0/0,P2:1/1, there P1:1/1,P2:0/0)") !=
		std::string::npos);
	CHECK(Smash4Net::Compare(ok, "g=5\n").find("players") == std::string::npos);   // a recording from before 0152
	const std::string mh = "f2=1\nrole=host\nmatch=pick\npatches=0101-0152\nstagekinds=0x96\nhooks=on\ncontrols=on\n";
	const std::string mg = "f2=1\nrole=join\nmatch=pick\npatches=0101-0152\nstagekinds=0x96\nhooks=on\ncontrols=on\n";
	CHECK(Smash4Net::MatchHelloCompare(mh + "stage=each\n", mg + "stage=each\n").empty());
	CHECK(Smash4Net::MatchHelloCompare(mh + "stage=each\n", mg + "stage=host\n") == "CEMU_SMASH4_NET_STAGE: here each, there host (each player picks a "
		"stage on both PCs, or the host's stage on both: use the same F2 bats on both PCs)");
	CHECK(Smash4Net::MatchHelloCompare(mh + "stage=each\n", mg).empty());   // (another build: "patches" says so)
	auto waitFor = [](auto cond, int ms) {
		const auto until = std::chrono::steady_clock::now() + std::chrono::milliseconds(ms);
		while (!cond() && std::chrono::steady_clock::now() < until)
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		return cond();
	};
	MatchLink host, guest;
	std::string err;
	CHECK(host.Open(47312, "any", err));
	host.SetHello(mh + "stage=each\n");
	CHECK(guest.Open(47313, "127.0.0.1:47312", err));
	guest.SetHello(mg + "stage=each\n");
	CHECK(waitFor([&] { return host.PeerKnown() && guest.HelloAcked() && host.HelloAcked(); }, 3000));
	guest.SetDropFilter([](char t, uint32_t, uint32_t attempt) { return t == 'G' && attempt < 2; });
	std::vector<uint8_t> g(16, 0);
	g[0] = 1;
	g[5] = 0x01;                                       // Battlefield's pick at D +0x471
	CHECK(guest.Post('P', 1, std::vector<uint8_t>(0x86 + 0x60, 5)) && guest.Post('G', 1, g));
	uint32_t seq = 0;
	std::vector<uint8_t> got;
	CHECK(waitFor([&] { return host.Latest('G', seq, got); }, 3000) && seq == 1 && got == g && guest.Stats().dropped >= 2);
	CHECK(host.Latest('P', seq, got) && seq == 1 && got.size() == 0x86 + 0x60);
	std::vector<uint8_t> sp(48, 0);
	sp[1] = 0x1C;                                      // the drawn stage (the host's Kongo Jungle 64 here)
	sp[13] = 0x1C;
	sp[25] = 0x01;
	sp[44] = 1;                                        // the guest's pick sequence
	CHECK(host.Post('S', 1, sp));
	CHECK(waitFor([&] { return guest.Latest('S', seq, got); }, 3000) && seq == 1 && got == sp);
	host.Close();
	guest.Close();
	printf("0152: the players' numbers compared (\"%s\"), each side's stage in the match link's hello, the picks and stages over the link\n", d2.c_str());
}

// 0173 (docs/rollback-4p.md, stage 1): the hellos of a room of 3 - 4 (two guests both join, their slots differ; one slot twice refused),
// the roster, the guest's report and the mesh hello as the wire has them (round trips; short, long, wrong ones refused)
static void TestMesh0173()
{
	using namespace Smash4Net;
	const std::string base = "proto=s4net2\nmesh=3\n";
	CHECK(Compare(base + "role=join\nslot=1\n", base + "role=join\nslot=2\n").empty());
	CHECK(Compare(base + "role=host\nslot=0\n", base + "role=join\nslot=2\n").empty());
	CHECK(Compare(base + "role=join\nslot=1\n", base + "role=join\nslot=1\n").find("both PCs are player 2 of the room") != std::string::npos);
	CHECK(Compare(base + "role=host\nslot=0\n", base + "role=host\nslot=1\n").find("role: both sides are host") != std::string::npos);
	CHECK(Compare("role=join\n", "role=join\n").find("role: both sides are join") != std::string::npos);   // (two players: as before)
	CHECK(Compare(base + "role=join\nslot=1\n", "proto=s4net2\nmesh=4\nrole=join\nslot=2\n").find("mesh: here 3, there 4") !=
		std::string::npos);
	const std::string m = "f2=1\nmatch=pick\npatches=0101-0173\nstagekinds=0x96\nhooks=on\ncontrols=on\n";
	CHECK(MatchHelloCompare(m + "role=join\nslot=1\n", m + "role=join\nslot=3\n").empty());
	CHECK(MatchHelloCompare(m + "role=join\nslot=2\n", m + "role=join\nslot=2\n") == "both PCs are slot 2 of the room; both sides are join (one hosts, the "
		"other joins)");
	CHECK(MatchHelloCompare(m + "role=join\n", m + "role=join\n") == "both sides are join (one hosts, the other joins)");
	// the roster
	Roster r;
	r.players = 4;
	r.you = 2;
	r.roomId = 0xA1B2C3D4;
	r.present = { true, true, true, false };
	r.codes[1] = std::string(71, 'K');
	const std::vector<uint8_t> e = r.Encode();
	Roster back;
	CHECK(e.size() == 8 + 4 + 71 && e[0] == Roster::VERSION && Roster::Decode(e, back));
	CHECK(back.players == 4 && back.you == 2 && back.roomId == 0xA1B2C3D4 && back.present[2] && !back.present[3] && back.codes[1] == r.codes[1] &&
		back.codes[0].empty() && back.codes[2].empty());
	std::vector<uint8_t> bad = e;
	bad.pop_back();
	CHECK(!Roster::Decode(bad, back));
	bad = e;
	bad.push_back(0);
	CHECK(!Roster::Decode(bad, back));
	bad = e;
	bad[2] = 4;                                     // the receiver's slot out of the room
	CHECK(!Roster::Decode(bad, back));
	bad = e;
	bad[1] = 5;
	CHECK(!Roster::Decode(bad, back));
	// the report and the mesh hello
	std::string code;
	uint8_t mask = 0;
	CHECK(MeshReportRead(MeshReportMake("ABC", 0x0B), code, mask) && code == "ABC" && mask == 0x0B);
	CHECK(!MeshReportRead({ 1, 3, 4, 'A', 'B' }, code, mask) && !MeshReportRead({}, code, mask));
	char type = 0;
	uint8_t slot = 0;
	uint32_t room = 0;
	CHECK(MeshHelloRead(MeshHelloMake('H', 3, 77), type, slot, room) && type == 'H' && slot == 3 && room == 77);
	CHECK(MeshHelloRead(MeshHelloMake('A', 0, 0xFFFFFFFF), type, slot, room) && type == 'A' && slot == 0 && room == 0xFFFFFFFF);
	CHECK(!MeshHelloRead(MeshHelloMake('X', 1, 1), type, slot, room) && !MeshHelloRead(MeshHelloMake('H', 4, 1), type, slot, room));
	printf("0173: the hellos of a room of 3 - 4 (two guests both join; one slot twice refused), the roster, the report and the mesh hello\n");
}

// 0220: GekkoNet's frame advantage per remote (AdvantageMeter, the stamps Session::MeshAdvantage sends): a model of N PCs, each at its
// own frame (offsets), exchanging the stamps with a one-way trip of `trip` frames; the meter's answer for each pair is the frame gap plus
// the delays' difference (GekkoNet's arithmetic: the trip cancels), the least over the players picks the one furthest ahead, a slot left
// out (skipMask) isn't counted; GekkoNet's own answer (the largest) would leave a PC behind one player and ahead of another uncaught
static void TestAdvantage0220()
{
	using namespace Smash4Net;
	struct Pc { int offset; int delay; AdvantageMeter m; };
	auto model = [](std::vector<Pc>& pcs, int trip, int frames) {
		const int n = (int)pcs.size();
		struct Msg { int at, from, to, stamp, adv; };
		std::vector<Msg> wire;
		std::vector<std::vector<std::pair<int, int>>> heard(n, std::vector<std::pair<int, int>>(n, { 0, 0 }));
		std::vector<std::vector<bool>> have(n, std::vector<bool>(n, false));
		for (auto& p : pcs)
			p.m.Reset((size_t)n);
		for (int t = 0; t < frames; t++)
		{
			for (auto it = wire.begin(); it != wire.end();)
				if (it->at <= t)
				{
					heard[it->to][it->from] = { it->stamp, it->adv };
					have[it->to][it->from] = true;
					it = wire.erase(it);
				}
				else
					++it;
			for (int i = 0; i < n; i++)
			{
				const int f = t + pcs[i].offset;
				for (int j = 0; j < n; j++)
				{
					if (j == i)
						continue;
					int local = 0;
					if (have[i][j])
					{
						local = f - heard[i][j].first + pcs[i].delay;
						pcs[i].m.SetLocal(j, local);
						pcs[i].m.SetRemote(j, heard[i][j].second);
						pcs[i].m.Update(j, f);
					}
					wire.push_back({ t + trip, i, j, f + pcs[i].delay, local });
				}
			}
		}
	};
	{
		std::vector<Pc> two = { { 3, 2, {} }, { 0, 2, {} } };
		float a = 0, b = 0;
		CHECK(!two[0].m.Ahead(1, a));                 // (no sample yet)
		model(two, 2, 200);
		CHECK(two[0].m.Ahead(1, a) && two[1].m.Ahead(0, b));
		CHECK(std::fabs(a - 3.f) < 0.01f && std::fabs(b + 3.f) < 0.01f);
		printf("0220: two PCs 3 frames apart, a trip of 2 frames: frames ahead %.2f / %.2f\n", a, b);
		std::vector<Pc> d = { { 0, 4, {} }, { 0, 2, {} } };
		model(d, 3, 200);
		CHECK(d[0].m.Ahead(1, a) && std::fabs(a - 2.f) < 0.01f);   // (GekkoNet's: the delays' difference counts)
	}
	{
		// three PCs: player 1 two frames ahead of player 2, one behind player 3: GekkoNet's largest says +2 (no catch-up), the least -1
		std::vector<Pc> three = { { 2, 2, {} }, { 0, 2, {} }, { 3, 2, {} } };
		model(three, 4, 300);
		float lo = 0, a1 = 0, a2 = 0;
		int who = -1;
		CHECK(three[0].m.Ahead(1, a1) && three[0].m.Ahead(2, a2) && std::fabs(a1 - 2.f) < 0.01f && std::fabs(a2 + 1.f) < 0.01f);
		CHECK(three[0].m.MinAhead(1u << 0, lo, &who) && std::fabs(lo + 1.f) < 0.01f && who == 2);
		CHECK(three[0].m.MinAhead((1u << 0) | (1u << 2), lo, &who) && std::fabs(lo - 2.f) < 0.01f && who == 1);   // (player 3 left)
		CHECK(!three[0].m.MinAhead(7u, lo));
		CHECK(three[1].m.MinAhead(1u << 1, lo, &who) && std::fabs(lo + 3.f) < 0.01f && who == 2);
		printf("0220: three PCs (player 1 at +2 over player 2, -1 under player 3): its least %.2f (GekkoNet's largest +2: no catch-up)\n", a2);
	}
	AdvantageMeter m;
	m.Reset(2);
	m.SetLocal(1, 500);
	m.SetRemote(1, -500);
	m.Update(1, 0);
	CHECK(m.r[1].local[0] == 127 && m.r[1].remote[0] == -128);   // (GekkoNet's i8)
	// the port layout (the probe's): port p is slot p; this PC's own on its own pad, the others on KPAD 1 - 3 in slot order
	const PadId own{ PAD_VPAD, 0 };
	for (uint32_t n = 2; n <= MAX_PLAYERS; n++)
		for (int me = 0; me < (int)n; me++)
		{
			std::set<uint32_t> used;
			for (int s = 0; s < (int)n; s++)
			{
				const PadId p = PortPad(s, me, n, own);
				CHECK(s == me ? p == own : p.kind == PAD_KPAD && p.channel >= 1 && p.channel <= n - 1);
				used.insert((uint32_t)p.kind << 8 | p.channel);
			}
			CHECK(used.size() == n && StandinRank(me, me, n) == -1 && StandinRank((int)n, me, n) == -1);
		}
	CHECK(PortPad(1, 0, 2, own) == (PadId{ PAD_KPAD, 1 }) && PortPad(0, 1, 2, own) == (PadId{ PAD_KPAD, 1 }));   // (two: 0147's stand-in)
	CHECK(PortPad(3, 1, 4, own) == (PadId{ PAD_KPAD, 3 }) && PortPad(0, 1, 4, own) == (PadId{ PAD_KPAD, 1 }) && PortPad(2, 1, 4, own) == (PadId{ PAD_KPAD, 2 }));
	printf("0220: the frame advantage per remote, its least; the port layout of 2 - 4 players (every PC's own on its pad, the others on KPAD 1 - 3)\n");
}

// 0177 (runs 114 / 118: the first match refused at battle frame 1, "the match's rules differ", though the guest took the host's SETTINGS
// at the set-up): the descriptor's "~rules.bytes" names the offsets; a guest that takes the host's rules at the agreement
// ("~rules.take=will", Config::rulesTake) agrees and plays; without the take (as 0159 - 0176) the same descriptors are refused; the
// take never lets another difference (g) through
static std::string Desc177(const uint8_t* st, const char* take, const char* g = "00112233")
{
	using namespace Smash4Net;
	std::string d = std::string("g=") + g + "\nf0=aa\nrules=" + SettingsRulesValue(st) + "\n~rules.bytes=" + SettingsRulesHex(st) + "\n";
	if (take)
		d += std::string("~rules.take=") + take + "\n";
	return d;
}
static void TestRulesTake0177()
{
	using namespace Smash4Net;
	// the helpers
	uint8_t host[SETTINGS_SIZE] = {}, guest[SETTINGS_SIZE] = {};
	host[0x0B] = 1;                                  // Stock
	host[0x62] = 0x62; host[0x63] = 0x70;            // 7 minutes in frames (0x6270)
	host[0x67] = 3;                                  // 3 stocks
	host[SETTINGS_ITEMS] = 2;
	host[0xA8] = 0x11;                               // the seed: each side's own
	memcpy(guest, host, SETTINGS_SIZE);
	guest[0xA8] = 0x99;
	CHECK(SettingsRulesValue(host) == SettingsRulesValue(guest));
	CHECK(SettingsRulesHex(host) == SettingsRulesHex(guest) && SettingsRulesHex(host).size() == SETTINGS_RULES_END * 2);
	guest[0x0B] = 0;                                 // run 114's pair: the guest's own Time, no time limit
	guest[0x62] = guest[0x63] = 0;
	guest[0x67] = 0;
	guest[0x48] = 0x20;
	std::vector<uint8_t> back;
	CHECK(SettingsRulesParse(SettingsRulesHex(guest), back) && back.size() == SETTINGS_RULES_END && back[0xA8] == 0 && back[0x0B] == 0);
	CHECK(!SettingsRulesParse("00", back) && !SettingsRulesParse(std::string(SETTINGS_RULES_END * 2, 'z'), back));
	const std::string w = RulesBytesWords(SettingsRulesHex(guest), SettingsRulesHex(host));
	CHECK(w == "SETTINGS +0x0b here 00, there 01 (the rule type: 0 Time, 1 Stock, 2 Coin); SETTINGS +0x48 here 20, there 00 (flag bytes); SETTINGS "
		"+0x62 - +0x63 here 0000, there 6270 (the time in frames); SETTINGS +0x67 here 00, there 03 (the stocks)");
	const std::vector<uint32_t> offs = SettingsTakeOffsets(guest, host);
	CHECK(offs == std::vector<uint32_t>({ 0x0B, 0x48, 0x62, 0x63, 0x67 }));
	uint8_t tail[SETTINGS_SIZE];
	memcpy(tail, host, SETTINGS_SIZE);
	tail[0xAD] = 5;                                  // +0xAC / +0xAD: compared, never taken
	CHECK(SettingsTakeOffsets(tail, host).empty() && SettingsRulesValue(tail) != SettingsRulesValue(host));
	memcpy(tail, host, SETTINGS_SIZE);
	tail[0xB0] = 5;                                  // 0181: +0xB0 - +0xB3, the music: not compared, never taken
	CHECK(SettingsTakeOffsets(tail, host).empty() && SettingsRulesValue(tail) == SettingsRulesValue(host) &&
		RulesBytesWords(SettingsRulesHex(tail), SettingsRulesHex(host)).empty());
	CHECK(DescSetKey("a=1\nb=2\n", "b", "3") == "a=1\nb=3\n" && DescSetKey("a=1\n", "c", "x") == "a=1\nc=x\n" && DescSetKey("a=1", "c", "x") ==
		"a=1\nc=x\n");
	CHECK(BuildWords("0101-0177", "0177 abc1234") == "patches 0101-0177, commit abc1234");
	CHECK(BuildWords("0101-0177", "0179 abc1234") == "patches 0101-0179 (protocol 0101-0177), commit abc1234");
	CHECK(BuildWords("0101-0173", "") == "patches 0101-0173, commit (not sent: a build before 0177)");
	CHECK(BuildsCompared("0101-0177", "0177 abc1234", "0101-0177", "0177 abc1234") == "the other player's build: patches 0101-0177, commit "
		"abc1234; the same as this one");
	CHECK(BuildsCompared("0101-0177", "0177 abc1234", "0101-0177", "0178 def5678").find("the protocol the same, so you can play") != std::string::npos);
	CHECK(BuildsCompared("0101-0177", "0177 abc1234", "0101-0173", "").find("the protocols differ") != std::string::npos);
	// the hellos: "~build" isn't compared; the protocol's refusal names both builds
	CHECK(Compare("patches=0101-0177\n~build=0177 abc1234\n", "patches=0101-0177\n~build=0178 def5678\n").empty());
	CHECK(Compare("patches=0101-0177\n~build=0177 abc1234\n", "patches=0101-0173\n") == "the builds' protocols differ (patches 0101-0177 here, "
		"0101-0173 there; this build: patches 0101-0177, commit abc1234, the other's: patches 0101-0173, commit (not sent: a build before 0177)): "
		"both PCs need the same build");
	CHECK(MatchHelloCompare("f2=1\nrole=host\nmatch=pick\npatches=0101-0177\n~build=0177 abc1234\nstagekinds=0x96\nhooks=on\n",
		"f2=1\nrole=join\nmatch=pick\npatches=0101-0177\n~build=0177 fff0000\nstagekinds=0x96\nhooks=on\n").empty());
	CHECK(MatchHelloCompare("f2=1\nrole=host\nmatch=pick\npatches=0101-0177\n~build=0177 abc1234\nstagekinds=0x96\nhooks=on\n",
		"f2=1\nrole=join\nmatch=pick\npatches=0101-0173\nstagekinds=0x96\nhooks=on\n") == "the builds: here 0101-0177, there 0101-0173 (this "
		"build patches 0101-0177, commit abc1234, the other's patches 0101-0173, commit (not sent: a build before 0177); both PCs need the same build)");
	// the descriptors' comparison: the offsets named; "~rules.take" / "~rules.bytes" not compared on their own
	const std::string dh = Desc177(host, nullptr), dg = Desc177(guest, "will");
	const std::string why = Compare(dg, dh);
	CHECK(why.find("the match's rules differ between the two games (the time, stock, switches or other rules; SETTINGS +0x0b here 00, there 01") !=
		std::string::npos && why.find("rules.bytes") == std::string::npos && why.find("rules.take") == std::string::npos);
	CHECK(Compare(Desc177(host, "will"), Desc177(host, "done")).empty());
	// run 114's match 2 / run 118's match 1, as 0159 - 0176 had it: refused at the first frame
	SimLink none;
	{
		PeerRun r;
		RunPeers(r, 50, PeerConfig(Kind::Host, Hello("host", "vpad0"), dh, none, ""), PeerConfig(Kind::Join, Hello("join", "kpad0"), Desc177(guest,
			nullptr), none, ""));
		for (int p = 0; p < 2; p++)
			CHECK(r.started[p] && r.ran[p] == 0 && r.s[p].EndReason().find("the match's rules differ") != std::string::npos &&
				r.s[p].EndReason().find("SETTINGS +0x62 - +0x63 here") != std::string::npos);
		printf("0177: without the take (CEMU_SMASH4_NET_RULES_TAKE=off, as 0159 - 0176): refused: %s\n", r.s[1].EndReason().c_str());
	}
	// 0177: the guest takes the host's bytes at the agreement and both play the match
	{
		PeerRun r;
		Config hc = PeerConfig(Kind::Host, Hello("host", "vpad0"), dh, none, ""), gc = PeerConfig(Kind::Join, Hello("join", "kpad0"), dg, none, "");
		uint8_t mine[SETTINGS_SIZE];
		memcpy(mine, guest, SETTINGS_SIZE);
		int calls = 0, takes = 0;
		hc.rulesTake = [&](const std::string&, const std::string& ours, const std::string& role) {
			CHECK(role == "join");
			return ours;                             // the host takes nothing
		};
		gc.rulesTake = [&](const std::string& theirs, const std::string& ours, const std::string& role) {
			calls++;
			if (role != "host")
				return ours;
			std::vector<uint8_t> b;
			const auto k = ParseKeys(theirs);
			if (takes || !k.count("~rules.bytes") || !SettingsRulesParse(k.at("~rules.bytes"), b))
				return ours;
			for (uint32_t o : SettingsTakeOffsets(mine, b.data()))
				mine[o] = b[o];
			takes++;
			return Desc177(mine, "done");
		};
		RunPeers(r, 50, hc, gc, 300);
		for (int p = 0; p < 2; p++)
		{
			CHECK(r.started[p] && r.ran[p] == 50);
			CHECK(r.s[p].EndReason() == "the test's match end");
		}
		CHECK(takes == 1 && calls >= 1 && memcmp(mine, host, 0xA8) == 0 && mine[0xA8] == 0x99);   // the host's rules, the seed its own
		CHECK(SettingsRulesValue(mine) == SettingsRulesValue(host));
		printf("0177: the guest took the host's rules at the agreement (%d calls, %u bytes): both played 50 frames\n", calls, (unsigned)offs.size());
	}
	// the take never lets another difference through (the battle itself, g): refused as before
	{
		PeerRun r;
		Config hc = PeerConfig(Kind::Host, Hello("host", "vpad0"), dh, none, ""), gc = PeerConfig(Kind::Join, Hello("join", "kpad0"),
			Desc177(guest, "will", "00112299"), none, "");
		int calls = 0;
		gc.rulesTake = [&](const std::string&, const std::string& ours, const std::string&) { calls++; return ours; };
		RunPeers(r, 50, hc, gc);
		for (int p = 0; p < 2; p++)
			CHECK(r.started[p] && r.ran[p] == 0 && r.s[p].EndReason().find("refused") != std::string::npos);
		CHECK(calls == 0 && (r.s[0].EndReason().find("g: here") != std::string::npos || r.s[1].EndReason().find("g: here") != std::string::npos));
		printf("0177: the rules and the battle differ: refused (no take): %s\n", r.s[0].EndReason().c_str());
	}
	// a take that fails ("~rules.take=failed" in the descriptor it returns): refused, not held
	{
		PeerRun r;
		Config hc = PeerConfig(Kind::Host, Hello("host", "vpad0"), dh, none, ""), gc = PeerConfig(Kind::Join, Hello("join", "kpad0"), dg, none, "");
		gc.rulesTake = [&](const std::string&, const std::string&, const std::string&) { return Desc177(guest, "failed"); };
		RunPeers(r, 50, hc, gc);
		for (int p = 0; p < 2; p++)
			CHECK(r.started[p] && r.ran[p] == 0 && r.s[p].EndReason().find("the match's rules differ") != std::string::npos);
		printf("0177: a take that failed: refused\n");
	}
	// 0181: run 124's match 2 (and run 123's rematch): the same rules, each PC's own My Music pick (SETTINGS +0xB0 - +0xB3, the BGM id
	// 0x684 here, 0x680 there). 0177 - 0180 refused it ("SETTINGS +0xb3 here 84, there 80"); now it plays and the music is named
	{
		uint8_t mh[SETTINGS_SIZE], mg[SETTINGS_SIZE];
		memcpy(mh, host, SETTINGS_SIZE);
		memcpy(mg, host, SETTINGS_SIZE);
		mg[0xA8] = 0x99;                             // the seed: each side's own
		mh[0xB2] = 0x06; mh[0xB3] = 0x84;
		mg[0xB2] = 0x06; mg[0xB3] = 0x80;
		CHECK(SettingsRulesValue(mh) == SettingsRulesValue(mg) && RulesBytesWords(SettingsRulesHex(mg), SettingsRulesHex(mh)).empty());
		CHECK(SettingsMusicOf(SettingsRulesHex(mh)) == 0x684 && SettingsMusicOf("00") == -1);
		CHECK(MusicWords(SettingsRulesHex(mh), SettingsRulesHex(mg)) == "the music: here 0x684, there 0x680; each PC plays its own song (My Music: "
			"each PC's own save picks it; not compared)" && MusicWords(SettingsRulesHex(mh), SettingsRulesHex(mh)).empty());
		CHECK(SettingsFieldName(0xB3) == "the battle's music (the BGM id: each PC's own My Music pick, not compared)" &&
			SettingsFieldName(0xAD) == "words written at the battle's start on each PC (netplay's +0xAC / +0xAD)");
		CHECK(Compare(Desc177(mg, nullptr), Desc177(mh, nullptr)).empty());
		PeerRun r;
		Config hc = PeerConfig(Kind::Host, Hello("host", "vpad0"), Desc177(mh, nullptr), none, ""), gc = PeerConfig(Kind::Join, Hello("join",
			"kpad0"), Desc177(mg, nullptr), none, "");
		RunPeers(r, 50, hc, gc);
		for (int p = 0; p < 2; p++)
		{
			CHECK(r.started[p] && r.ran[p] == 50 && r.s[p].EndReason() == "the test's match end");
			std::lock_guard<std::mutex> l(r.g[p].logMu);
			const std::string want = p ? "[net] 0181: the music: here 0x680, there 0x684; each PC plays its own song" :
				"[net] 0181: the music: here 0x684, there 0x680; each PC plays its own song";
			bool found = false;
			for (const auto& line : r.g[p].logs)
				found |= line.find(want) == 0;
			CHECK(found);
		}
		printf("0181: the music differs (here 0x684, there 0x680), the rules the same: %d / %d frames played (%s; 0177 - 0180 refused it for "
			"\"SETTINGS +0xb3 here 84, there 80\")\n", r.ran[0], r.ran[1], r.s[1].EndReason().c_str());
		// the same music: said so
		PeerRun r2;
		RunPeers(r2, 20, PeerConfig(Kind::Host, Hello("host", "vpad0"), Desc177(mh, nullptr), none, ""), PeerConfig(Kind::Join, Hello("join",
			"kpad0"), Desc177(mh, nullptr), none, ""));
		bool same = false;
		{
			std::lock_guard<std::mutex> l(r2.g[0].logMu);
			for (const auto& line : r2.g[0].logs)
				same |= line == "[net] 0181: the music the same on both PCs (BGM 0x684)";
		}
		CHECK(r2.ran[0] == 20 && r2.ran[1] == 20 && same);
	}
}

// ---- 0186 (run 129): the emulated vsync's timing, modelled ----
// Cemu's "match emulated display" (LatteTiming_NotifyHostVSync, copied): a host vblank signals an emulated vsync when at least one
// 60.12 Hz period (Cemu's LatteTime_CalculateTimeBetweenVSync: 1 / (60 x 1.002)) has passed since its ladder's last point
struct LadderModel
{
	double period = 1000.0 / (60.0 * 1.002), last = 0;
	bool Vblank(double now)
	{
		const double dif = now - last;
		if (dif < period)
			return false;
		if (dif / period >= 10)
			last = now;
		else
			last += period;
		return true;
	}
};
// a small deterministic jitter (the vblank thread's wake, ms)
static double Jit(uint32_t& x, double amp)
{
	x = x * 1664525u + 1013904223u;
	return ((x >> 8) & 0xFFFF) / 65535.0 * amp;
}
// the emulated vsync intervals over `seconds` from a display at `hz` through the ladder, and from the even clock (its wakes `wakeMs` late at most)
static MsHisto LadderIntervals(double hz, double seconds, double jitMs)
{
	MsHisto h(IntervalBins());
	LadderModel m;
	uint32_t x = 7;
	double prev = -1;
	for (int i = 1; i < (int)(seconds * hz); i++)
	{
		const double t = i * 1000.0 / hz + Jit(x, jitMs);
		if (m.Vblank(t))
		{
			if (prev >= 0 && i > (int)hz)        // (the first second: the ladder settling)
				h.Add(t - prev);
			prev = t;
		}
	}
	return h;
}
static MsHisto ClockIntervals(double seconds, double wakeMs, double stretch = 0)
{
	MsHisto h(IntervalBins());
	FrameClock c;
	c.periodNs = 1e9 / 60.0;
	c.stretch = stretch;
	c.Start(0);
	uint32_t x = 11;
	double prev = -1;
	// the thread wakes 1.5 ms before the deadline and yields in 0.05 ms steps; each fire `wakeMs` late at most
	for (double t = 0; t < seconds * 1e9;)
	{
		const double until = c.UntilNs(t);
		if (until > 0)
		{
			t += until;
			continue;
		}
		const double fire = t + Jit(x, wakeMs) * 1e6;
		if (c.Due(fire))
		{
			if (prev >= 0)
				h.Add((fire - prev) / 1e6);
			prev = fire;
		}
		t = fire;
	}
	return h;
}
// a vsync-locked pipeline: each pass starts `phaseMs` after a vsync (the render's done), its work (logic, the netplay boundary, the
// save, the draw lists) takes `workMs`, and its frame is shown at the first vsync at or after the work's end; returns the vsyncs that
// showed no new frame (a repeat, the next one two steps at once: run 129's host clip)
static int RepeatsOn(const std::vector<double>& vsyncs, double phaseMs, double workMs)
{
	int repeats = 0;
	size_t shownAt = 0;
	double free = 0;                             // the logic thread busy until
	for (size_t i = 0; i + 1 < vsyncs.size(); i++)
	{
		const double start = std::max(vsyncs[i] + phaseMs, free), end = start + workMs;
		free = end;
		size_t j = i + 1;
		while (j < vsyncs.size() && vsyncs[j] < end)
			j++;
		if (j >= vsyncs.size())
			break;
		if (j > shownAt + 1 && shownAt)
			repeats += (int)(j - shownAt - 1);
		shownAt = std::max(shownAt, j);
	}
	return repeats;
}
static std::vector<double> LadderVsyncs(double hz, double seconds)
{
	std::vector<double> v;
	LadderModel m;
	uint32_t x = 3;
	for (int i = 1; i < (int)(seconds * hz); i++)
	{
		const double t = i * 1000.0 / hz + Jit(x, 0.3);
		if (m.Vblank(t))
			v.push_back(t);
	}
	return v;
}
static std::vector<double> ClockVsyncs(double seconds)
{
	std::vector<double> v;
	uint32_t x = 5;
	for (int i = 1; i < (int)(seconds * 60); i++)
		v.push_back(i * 1000.0 / 60.0 + Jit(x, 0.1));
	return v;
}
// two sides' frames on their clocks; GekkoNet's advantage (AdvantageHistory: the last 26 frames' local and remote advantages,
// (local - remote) / 2, each side's local one current - last received + delay, the remote one the other side's, a frame late)
struct PaceSide
{
	FrameClock clock;
	ClockPacer pacer;
	double next = 0;                             // the next emulated vsync (ms)
	int frame = 0;
	double adv[26] = {}, radv[26] = {};
	uint64_t holds = 0, slowed = 0, frames = 0;
	MsHisto iv{ IntervalBins() };
	double last = -1;
	bool locked = false;                         // 0125's scheme: vsync-locked, the 1.6 % sleep swallowed, holds only
	uint32_t aheadRun = 0;
};
struct PaceResult
{
	uint64_t holds = 0, slowed = 0;
	double gapEnd = 0, gapMax = 0;
	int convergedAt = -1;
	MsHisto iv{ IntervalBins() };
};
static PaceResult PaceModel(bool clock, double startGapFrames, double ppm, double rttMs, int frames)
{
	PaceSide a, b;
	const double P = 1000.0 / 60.0;
	a.locked = b.locked = !clock;
	a.next = P;
	b.next = P - startGapFrames * P;             // b (the guest) ahead by startGapFrames
	const double rate[2] = { 1.0, 1.0 + ppm * 1e-6 };
	PaceResult r;
	PaceSide* s[2] = { &a, &b };
	for (int step = 0; step < frames * 2; step++)
	{
		const int i = s[0]->next <= s[1]->next ? 0 : 1;
		PaceSide& me = *s[i];
		PaceSide& other = *s[1 - i];
		const double now = me.next;
		me.frame++;
		me.frames++;
		if (me.last >= 0 && step > 200)
			r.iv.Add(now - me.last);
		me.last = now;
		// the frame the other side had sent rttMs / 2 ago (its frame then)
		const double seenAt = now - rttMs / 2;
		const double otherFrameThen = other.frame - std::max(0.0, (other.next - P - seenAt) / P);
		const double local = me.frame - std::floor(otherFrameThen) + 2;
		me.adv[me.frame % 26] = local;
		me.radv[me.frame % 26] = other.adv[(other.frame + 25) % 26];
		double sl = 0, sr = 0;
		for (int k = 0; k < 26; k++)
			sl += me.adv[k], sr += me.radv[k];
		const float ahead = (float)((sl - sr) / 26 / 2);
		double len = P / rate[i];
		if (!me.locked)
		{
			const ClockPacer::Out o = me.pacer.Step(ahead);
			len *= 1.0 + o.stretch;
			if (o.stretch > 0)
				me.slowed++;
			if (o.hold)
			{
				me.holds++;
				len += P;
			}
		}
		else
		{
			// 0125: the 1.6 % sleep ends before the next vsync (the game waits for it anyway): nothing; 60 frames 1.5 ahead: a vsync skipped
			me.aheadRun = ahead >= 1.5f ? me.aheadRun + 1 : 0;
			if (me.aheadRun >= 60)
			{
				me.aheadRun = 0;
				me.holds++;
				len += P;
			}
		}
		me.next = now + len;
		const double gap = std::fabs(a.frame - b.frame + (b.next - a.next) / P);
		if (step > 200)
			r.gapMax = std::max(r.gapMax, gap);
		if (r.convergedAt < 0 && gap < 0.5)
			r.convergedAt = step / 2;
	}
	r.holds = a.holds + b.holds;
	r.slowed = a.slowed + b.slowed;
	r.gapEnd = std::fabs(a.frame - b.frame + (b.next - a.next) / P);
	return r;
}

static void TestClock0186()
{
	// the choice: a 60 Hz display keeps its vblanks; 120 / 144 / 165 / 240 Hz and none measured get the even clock
	CHECK(ChooseClock(ClockMode::Auto, 1000.0 / 60.0) == ClockMode::Display);
	CHECK(ChooseClock(ClockMode::Auto, 1000.0 / 59.94) == ClockMode::Display);
	CHECK(ChooseClock(ClockMode::Auto, 1000.0 / 165.0) == ClockMode::Timer);
	CHECK(ChooseClock(ClockMode::Auto, 1000.0 / 144.0) == ClockMode::Timer);
	CHECK(ChooseClock(ClockMode::Auto, 1000.0 / 120.0) == ClockMode::Timer);
	CHECK(ChooseClock(ClockMode::Auto, 0) == ClockMode::Timer);
	CHECK(ChooseClock(ClockMode::Off, 1000.0 / 165.0) == ClockMode::Off);
	ClockMode m;
	CHECK(ParseClockMode("Timer", m) && m == ClockMode::Timer && ParseClockMode("auto", m) && m == ClockMode::Auto);
	CHECK(ParseClockMode("off", m) && m == ClockMode::Off && ParseClockMode("display", m) && m == ClockMode::Display && !ParseClockMode("x", m));

	// Cemu's ladder on each display (0.3 ms wake jitter), and the even clock (0.3 ms late at most)
	const double hzs[] = { 60.0, 120.0, 144.0, 165.0, 240.0 };
	for (double hz : hzs)
	{
		const MsHisto h = LadderIntervals(hz, 60, 0.3);
		printf("0186 model: Cemu's \"match emulated display\" on a %.0f Hz display: emulated vsyncs %s (within 16.17 - 17.17 ms %.1f %%)\n",
			hz, h.Text().c_str(), h.Share(16.17, 17.17) * 100);
		if (hz == 60.0)
			CHECK(h.Share(16.17, 17.17) > 0.99);   // locked to a 60 Hz display: even
		if (hz == 165.0 || hz == 144.0)
			CHECK(h.Share(16.17, 17.17) < 0.05 && h.max > 18.0);   // two frame lengths, none even
		if (hz == 165.0)
			CHECK(h.Share(12.0, 14.0) > 0.15 && h.Share(17.67, 19.0) > 0.6);   // 12.1 and 18.2 ms
		if (hz == 120.0 || hz == 240.0)
			CHECK(h.Share(0, 15.67) > 0.0);         // a short frame every 250 / 125 frames (the ladder's 60.12 Hz slipping)
	}
	const MsHisto c = ClockIntervals(60, 0.3);
	printf("0186 model: the even clock: emulated vsyncs %s (within 16.17 - 17.17 ms %.1f %%)\n", c.Text().c_str(), c.Share(16.17, 17.17) * 100);
	CHECK(c.count > 3500 && c.Share(16.17, 17.17) == 1.0);
	CHECK(std::fabs(c.sum / c.count - 1000.0 / 60.0) < 0.01);   // absolute deadlines: no drift
	const MsHisto cs = ClockIntervals(10, 0.2, 0.015);
	CHECK(cs.Share(16.17, 17.17) == 1.0 && std::fabs(cs.sum / cs.count - 1000.0 / 60.0 * 1.015) < 0.02);   // slowing: still even
	// a resync after a stall: the next deadline from now, no burst of vsyncs
	{
		FrameClock k;
		k.Start(0);
		CHECK(!k.Due(1e6) && k.Due(17e6));
		CHECK(k.Due(200e6) && k.resyncs == 1 && !k.Due(201e6));
	}

	// the pipeline: a pass of 14 ms (run 82's one-PC batch frame, the logic's 7.7 ms and the boundary) starting 1 ms after its vsync:
	// on the 165 Hz ladder the 12.1 ms frames come too soon (repeats, then two steps at once); on the even clock never
	const std::vector<double> lad = LadderVsyncs(165, 60), clk = ClockVsyncs(60);
	const int rl = RepeatsOn(lad, 1.0, 13.0), rc = RepeatsOn(clk, 1.0, 13.0);
	const int rl0 = RepeatsOn(lad, 1.0, 8.0), rc0 = RepeatsOn(clk, 1.0, 8.0);
	printf("0186 model: a 14 ms pass: repeated frames in 60 s on the 165 Hz ladder %d, on the even clock %d; a 9 ms pass: %d / %d\n", rl, rc, rl0, rc0);
	CHECK(rl > 100 && rc == 0 && rc0 == 0);

	// the frame-advantage pacing: the guest 1.3 frames ahead, one PC (the same rate) and two PCs (+-50 ppm), round trips 0 and 60 ms
	const double gaps[] = { 1.3, 3.0 };
	const double ppms[] = { 0, 50, -50 };
	const double rtts[] = { 0, 60 };
	for (double g : gaps)
		for (double ppm : ppms)
			for (double rtt : rtts)
			{
				const PaceResult on = PaceModel(true, g, ppm, rtt, 20000), old = PaceModel(false, g, ppm, rtt, 20000);
				printf("0186 model: %.1f frames apart, %+g ppm, %g ms round trip: the clock's pacing: level after %d frames, %llu frames slowed, "
					"%llu held whole, the gap at the end %.2f; frames %s; 0125's: %llu held whole, the gap at the end %.2f\n", g, ppm, rtt,
					on.convergedAt, (unsigned long long)on.slowed, (unsigned long long)on.holds, on.gapEnd, on.iv.Text().c_str(),
					(unsigned long long)old.holds, old.gapEnd);
				CHECK(on.holds == 0);                // no frame held whole: no hitch
				CHECK(on.convergedAt >= 0 && on.convergedAt < 600);   // level within 10 s
				CHECK(on.gapEnd < 1.0);
				CHECK(on.iv.Share(16.17, 17.17) == 1.0);   // every frame 16.67 or 16.92 ms
				CHECK(old.holds > 0);                // 0125's only way back: whole frames held (run 129's guest: 55, a hitch each)
			}
	printf("0186: the clock's choice, its intervals, the pipeline and the pacing modelled\n");
}

// 0186: two game sessions with the even clock in force on both sides (the fake game's PaceClock): every live frame paced through it
// (no 0125 sleep), any whole frame held only by the clock path's safety, the same states as without
static void TestPeersClock0186()
{
	PeerRun r;
	const std::string desc = "g=00112233\nf0=aa\nf1=bb\n~v0=f0 kind=1\n";
	r.g[0].clockPaced = r.g[1].clockPaced = true;
	const int n = 300;
	RunPeers(r, n, PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, SimLink(), "net_test_host.rec"),
		PeerConfig(Kind::Join, Hello("join", "kpad0"), desc, SimLink(), "net_test_join.rec"), 600);
	for (int p = 0; p < 2; p++)
	{
		CHECK(r.started[p] && r.ran[p] == n);
		CHECK(r.g[p].Final(n - 10));
		CHECK(r.g[p].inputsBad == 0 && r.g[p].tokensBad == 0 && r.g[p].desyncFrame == -99);
		const Stats& st = r.s[p].GetStats();
		printf("0186: side %d: %llu live frames, %llu paced on the clock (%llu calls), %llu held\n", p, (unsigned long long)st.liveFrames,
			(unsigned long long)st.clockFrames, (unsigned long long)r.g[p].clockCalls, (unsigned long long)st.paceHolds);
		// (the fake's frames take 2 ms and have no clock to slow, so the safety's hold may come; the model above has the real timing)
		CHECK(r.g[p].clockCalls == st.clockFrames && st.clockFrames + 2 >= st.liveFrames && st.clockHolds == st.paceHolds);
		CHECK(r.s[p].StatsText().find("0186: on the even clock") != std::string::npos);
	}
	printf("0186: two sessions on the even clock: %llu / %llu live frames paced through it (%llu / %llu slowed), the same states\n",
		(unsigned long long)r.g[0].clockCalls, (unsigned long long)r.g[1].clockCalls, (unsigned long long)r.g[0].clockStretched,
		(unsigned long long)r.g[1].clockStretched);
}

// 0189: the With Friends room's match: the round trip measured on the room's channel before the session (its 'R' / 'r' pings each 100 ms
// in the select and the waiting stage), carried in its 'S' as Config::presetRttMs: the hold ready as soon as GekkoNet started (no pings, no
// holdMs wait, no stability test), the delay (Game::HoldDelay, 0145's rule on the preset) and the start agreed as 0145's. Two sessions
// on `sim`, the F4 bats' holdMs 750 given (as the probe's config) and the preset: both sides the preset's delay, the same states; then
// the same link with 0145's own hold (the preset 0) for the time it costs
static std::string FmtF(const char* f, double v)
{
	char b[160];
	snprintf(b, sizeof b, f, v);
	return b;
}
struct PresetResult
{
	uint32_t readyAfterStartMs[2] = {}, heldMs[2] = {}, delay[2] = {};
};
static PresetResult RoomPresetRun(const SimLink& sim, float presetMs, uint32_t holdMs, uint32_t wantDelay, const char* what)
{
	PeerRun r;
	const std::string desc = "g=1\n";
	const int n = 160, realFrom = 80;
	Config c[2];
	for (int p = 0; p < 2; p++)
	{
		c[p] = PeerConfig(p ? Kind::Join : Kind::Host, Hello(p ? "join" : "host", p ? "kpad0" : "vpad0"), desc, sim, "");
		c[p].barrierTimeoutMs = 8000;
		c[p].realFrom = realFrom;
		c[p].holdMs = presetMs > 0.f ? 0 : holdMs;   // (the probe: 0 with a stable room round trip)
		c[p].holdPings = 12;
		c[p].pingEveryMs = 10;
		c[p].holdMaxMs = 4000;
		c[p].presetRttMs = presetMs;
		c[p].presetRttMinMs = presetMs * 0.9f;
		r.g[p].realFrom = realFrom;
		r.g[p].lockFrom = realFrom;
		r.g[p].windowZeroUntil = realFrom + 11;
		r.g[p].holdAuto = true;
		r.g[p].msPerFrame = 16;
	}
	RunPeers(r, n, c[0], c[1], 200);
	PresetResult out;
	for (int p = 0; p < 2; p++)
	{
		PeerGame& g = r.g[p];
		CHECK(r.started[p] && r.ran[p] == n && r.s[p].EndReason() == "the test's match end" && g.desyncFrame == -99);
		CHECK(g.Final(n - 10));
		CHECK(g.inputsBad == 0 && g.tokensBad == 0 && g.restBad == 0);
		CHECK(g.held && r.s[p].Held() && !g.hold.timedOut && g.hold.preset == (presetMs > 0.f));
		CHECK(g.hold.delay == wantDelay && r.s[p].GetConfig().delay == wantDelay && g.delay == wantDelay && g.hold.peerDelay == wantDelay);
		if (presetMs > 0.f)
			CHECK(g.hold.pings == 0 || g.hold.readyMs <= g.hold.startedMs + 5);
		out.readyAfterStartMs[p] = g.hold.readyMs > g.hold.startedMs ? g.hold.readyMs - g.hold.startedMs : 0;
		out.heldMs[p] = g.hold.heldMs;
		out.delay[p] = g.hold.delay;
	}
	printf("0189: %s: %s: the delay %u / %u; ready %u / %u ms after GekkoNet's start, held %u / %u ms (host / guest)\n", what, presetMs > 0.f ?
		FmtF("the room's round trip %.0f ms preset", presetMs).c_str() : Fmt0("0145's hold (%d ms)", (int)holdMs).c_str(), out.delay[0], out.delay[1],
		out.readyAfterStartMs[0], out.readyAfterStartMs[1], out.heldMs[0], out.heldMs[1]);
	return out;
}
static void TestRoomPreset0189()
{
	// the delay for 20 / 60 / 120 / 200 ms: before (0145: its hold's pings on the session's link) and after (0189: the room's pings on the
	// same connection's room channel, the link's thread pumping each 2 ms: about +1 - 2 ms polling on top): the same rule, the same delay
	struct { float rtt; uint32_t want; } t[] = { { 20.f, 2 }, { 60.f, 2 }, { 120.f, 2 }, { 200.f, 4 } };
	std::string line;
	for (auto& x : t)
	{
		const uint32_t before = AutoDelay(x.rtt, 2, 6, 2.4f), after = AutoDelay(x.rtt + 2.f, 2, 6, 2.4f);
		CHECK(before == x.want && after == x.want);
		line += (line.empty() ? "" : ", ") + FmtF("%.0f ms: ", x.rtt) + std::to_string(before) + " -> " + std::to_string(after);
	}
	printf("0189: the delay (0145's rule, DELAY_MIN 2, the margin 2.4) before -> after: %s (0 frames more; 0145's hold skipped)\n", line.c_str());
	SimLink none, near;
	near.latencyMs = 20;
	near.jitterMs = 3;
	near.lossPct = 1;
	const PresetResult a = RoomPresetRun(none, 1.5f, 750, 2, "no simulated link");
	const PresetResult b = RoomPresetRun(near, 42.f, 750, 2, "simulated link 20 ms +- 3, 1 % lost");
	RoomPresetRun(none, 200.f, 750, 4, "no simulated link, a 200 ms room round trip");   // (the delay is the preset's, not the link's)
	const PresetResult h = RoomPresetRun(near, 0.f, 750, 2, "simulated link 20 ms +- 3, 1 % lost");
	for (int p = 0; p < 2; p++)
	{
		CHECK(a.readyAfterStartMs[p] <= 5 && b.readyAfterStartMs[p] <= 5);
		CHECK(h.readyAfterStartMs[p] >= 750);
	}
	printf("0189: the hold's wait for a round trip: %u ms with 0145's (F4's 750 ms), %u ms with the room's\n", h.readyAfterStartMs[0],
		b.readyAfterStartMs[0]);
}

// ---- 0212 (logs0209: the host under 60 because the guest lost frames; the user: "The frame rate should stay at 60fps for the host, even
// if the guest can't keep 60fps", "The guest should also be able to stay at 60fps, even if the host can't") ----
// the policy's pieces: the setting, where the extra vsync goes, the lag meter, OwnPacer's choices (never slower for being ahead, a
// local catch-up for a missed vsync, a net one for GekkoNet's frames behind with what's unseen, the window's stretch, the backoff)
static void TestOwnPacer0212()
{
	PaceMode pm;
	CHECK(ParsePaceMode("own", pm) && pm == PaceMode::Own && ParsePaceMode("ON", pm) && pm == PaceMode::Own && ParsePaceMode("1", pm) && pm == PaceMode::Own);
	CHECK(ParsePaceMode("even", pm) && pm == PaceMode::Even && ParsePaceMode("Symmetric", pm) && pm == PaceMode::Even);
	CHECK(ParsePaceMode("off", pm) && pm == PaceMode::Off && ParsePaceMode("0", pm) && pm == PaceMode::Off && !ParsePaceMode("fast", pm) && !ParsePaceMode(nullptr, pm));
	CHECK(Config().pace && Config().paceMode == PaceMode::Own);
	// the extra vsync: half a period after the last regular one; past three quarters, half a period after the next one
	const double P = 1e9 / 60.0;
	CHECK(std::fabs(ExtraVsyncAt(0, P, 1e6) - P / 2) < 1 && std::fabs(ExtraVsyncAt(0, P, 0.6 * P) - 0.6 * P) < 1);
	CHECK(std::fabs(ExtraVsyncAt(0, P, 0.76 * P) - 1.5 * P) < 1);
	// the meter: the base from 8 samples, the lag the least of the last 3 less it; one late pass alone is none; a lost vsync is one
	{
		ClockLagMeter m;
		double lag = 0;
		for (int f = 0; f < 8; f++)
			m.Sample(100 + f + 0.1, f);
		CHECK(m.Lag(lag) && std::fabs(lag) < 1e-9);
		m.Sample(108 + 0.9, 8);                      // a late pass
		CHECK(m.Lag(lag) && std::fabs(lag) < 1e-9);
		for (int f = 9; f < 12; f++)
			m.Sample(100 + f + 1 + 0.1, f);          // a vsync lost: a tick more for every frame from here
		CHECK(m.Lag(lag) && std::fabs(lag - 1.0) < 1e-9);
		m.Rebase();
		CHECK(!m.Lag(lag) && m.rebases == 1);
	}
	// level: nothing; ahead (this PC the faster one): never slower, nothing
	{
		OwnPacer o;
		for (int i = 0; i < 1000; i++)
		{
			const OwnPacer::Out a = o.Step(i < 500 ? 0.3f : 4.0f, true, 0.1, 0, 4);
			CHECK(!a.catchUp && a.stretch == 0);
		}
		CHECK(o.catchLocal == 0 && o.catchNet == 0 && o.wallFrames == 0);
	}
	// a lost vsync (the own lag 1): a local catch-up at once, none again while the lag comes back; then none
	{
		OwnPacer o;
		OwnPacer::Out a = o.Step(0, true, 1.0, 0, 4);
		CHECK(a.catchUp && a.local);
		o.Took(a, true);
		for (int i = 0; i < 4; i++)
			CHECK(!o.Step(0, true, i < 2 ? 1.0 : 0.0, 0, 4).catchUp);   // (the meter still shows it for a pass or two)
		for (int i = 0; i < 100; i++)
			CHECK(!o.Step(-0.2f, true, 0.0, 0, 4).catchUp);
		CHECK(o.catchLocal == 1 && o.localMissed == 0 && o.backoff == 0);
	}
	// a lag that doesn't come back (this PC can't run faster): local catch-ups paused 30, then 60 frames
	{
		OwnPacer o;
		uint64_t asked = 0;
		for (int i = 0; i < 200; i++)
		{
			const OwnPacer::Out a = o.Step(0, true, 1.5, 0, 4);
			if (a.catchUp && a.local)
			{
				asked++;
				o.Took(a, true);
			}
		}
		CHECK(o.localMissed >= 2 && asked <= 6 && o.backoff >= 60);
	}
	// GekkoNet's frames behind (the slow drift): one net catch-up, no second while its effect isn't in GekkoNet's average yet
	{
		OwnPacer o;
		const float rtt = 4;
		uint64_t asked = 0;
		int catchAt = -1;
		for (int i = 0; i < 120; i++)
		{
			// GekkoNet's average, modelled: -1.2, back by the catch-up's effect (half over 26 frames, half over 26 frames a round trip later)
			float ahead = -1.2f;
			if (catchAt >= 0)
			{
				const double age = i - catchAt;
				ahead += (float)(0.5 * (std::min)(1.0, age / 26) + 0.5 * (std::min)(1.0, (std::max)(0.0, (age - rtt) / 26)));
			}
			const OwnPacer::Out a = o.Step(ahead, false, 0, 0, rtt);
			if (a.catchUp)
			{
				CHECK(!a.local);
				asked++;
				o.Took(a, true);
				if (catchAt < 0)
					catchAt = i;
			}
		}
		CHECK(asked == 1 && o.catchNet == 1 && catchAt == 0);
		// not made (no clock): counted, asked again later
		OwnPacer n;
		const OwnPacer::Out a = n.Step(-2.0f, false, 0, 0, 4);
		n.Took(a, false);
		CHECK(a.catchUp && n.catchRefused == 1 && n.Step(-2.0f, false, 0, 0, 4).catchUp);
	}
	// the window: each wait 2 % more (50 % at most), kept while 1.5 frames ahead or more and the last wait under 300 frames old, given
	// back 0.2 % a frame otherwise, 2 % once not ahead (0.25 or less); no catch-up while there; a wait in the first 26 frames: the start
	{
		OwnPacer o;
		OwnPacer::Out a = o.Step(2.0f, true, 0, 120.0, 4);
		CHECK(a.stretch == 0 && o.waits == 1);                          // the session's start
		for (int i = 0; i < 29; i++)
			o.Step(0, true, 0, 0, 4);
		for (int i = 0; i < 3; i++)
			a = o.Step(5.0f, true, 2.0, 3.0, 4);
		CHECK(std::fabs(a.stretch - 0.06f) < 1e-6 && !a.catchUp && o.waits == 4 && std::fabs(o.waitMs - 129.0) < 1e-9);
		for (int i = 0; i < 30; i++)
			a = o.Step(5.0f, true, 0, 3.0, 4);
		CHECK(std::fabs(a.stretch - 0.5f) < 1e-6);
		for (int i = 0; i < 300; i++)
			a = o.Step(2.0f, true, 0, 0, 4);
		CHECK(std::fabs(a.stretch - 0.5f) < 1e-6 && !a.catchUp);        // still well ahead, a wait 300 frames ago: kept
		a = o.Step(2.0f, true, 0, 0, 4);
		CHECK(std::fabs(a.stretch - 0.498f) < 1e-6 && !a.catchUp);      // no wait for longer: given back
		a = o.Step(1.0f, true, 0, 0, 4);
		CHECK(std::fabs(a.stretch - 0.496f) < 1e-6 && !a.catchUp);
		a = o.Step(0.1f, true, 0, 0, 4);
		CHECK(std::fabs(a.stretch - 0.476f) < 1e-6 && !a.catchUp);
		for (int i = 0; i < 100; i++)
			a = o.Step(0, true, 0, 0, 4);
		CHECK(a.stretch == 0 && o.wallFrames >= 33 + 303 + 22 && o.wallFrames <= 33 + 303 + 25);
	}
	printf("0212: the setting, the extra vsync's place, the lag meter, OwnPacer (never slower ahead, local / net catch-ups, the backoff, the window's stretch)\n");
}

// two PCs' main loops in 0.05 ms steps (OwnSim), each:
//  - its emulated vsyncs: regular ones every period (its clock's rate, lengthened by the pacing's stretch: the window's with Own, the side
//    ahead's with Even, which may also hold a whole one); with Own the extra one a catch-up asks for (Smash4Net::ExtraVsyncAt from the
//    last regular one, one per period, as the probe's thread);
//  - its passes: a pass starts at a vsync that finds the main loop waiting; one still busy loses that vsync (Cemu's: the frame a period
//    late for good). The pass runs liveMs (dropMs every dropEvery-th: a long pass), then its boundary: GekkoNet's window (the next frame
//    waits while the other PC's input for next - window hasn't come: sent at its pass's start, delay frames ahead, rttMs / 2 on the way),
//    the pacing (GekkoNet's advantage history as PaceModel: the last 26 frames' local (frame - last received + delay) and remote
//    advantages, the remote one as it came, rttMs / 2 old), then on one boundary in batchEvery a rollback batch: logs0209's cost, restore
//    + the frames predicted x the re-run's (the host 1.3 + 3.17 ms a frame, the guest 2.5 + 6.24), the loop busy meanwhile;
//  - its lag meter (ClockLagMeter) at each pass's start: the regular ticks and the period's share since the last, less the frame
struct OwnSimSide
{
	// the PC
	double liveMs = 4.0, restoreMs = 1.3, rerunMs = 3.17;
	uint32_t batchEvery = 10, dropEvery = 0;
	double dropMs = 22.0, rate = 1.0;               // rate: its clock's speed (1 + ppm)
	bool catchUpOn = true;
	uint32_t seed = 1;
	// its state
	double nextReg = 0, lastReg = -1, stretch = 0, extraAt = -1, firedAfter = -2;
	bool holdNext = false;
	int extraWanted = 0;
	uint64_t regTicks = 0;
	enum St { Idle, Pass, Window, Batch } st = Idle;
	double busyEnd = 0, windowFrom = 0;
	int frame = -1;
	std::vector<double> starts;                     // each frame's pass start
	std::vector<std::pair<double, double>> advs;    // (when, its local advantage): the other's remote one
	double adv[26] = {}, radv[26] = {};
	OwnPacer own;
	ClockPacer even;
	ClockLagMeter meter;
	// what it did (from frame `from` on)
	MsHisto iv{ IntervalBins() };                   // pass start to pass start (ms)
	uint64_t extras = 0, lost = 0, waits = 0, batches = 0, stretched = 0, holds = 0, depthMax = 0;
	double waitMs = 0, waitMaxMs = 0, batchMaxMs = 0;
};
struct OwnSimResult
{
	OwnSimSide s[2];
	double gapAvg = 0, gapMax = 0, endTime = 0;
};
static OwnSimResult OwnSim(PaceMode mode, const OwnSimSide& a, const OwnSimSide& b, double rttMs, int frames, double bLateMs = 0,
	int window = 6, int delay = 2, int from = 600)
{
	OwnSimResult r;
	r.s[0] = a;
	r.s[1] = b;
	const double dt = 0.05, P = 1000.0 / 60.0, o = rttMs / 2;
	for (int i = 0; i < 2; i++)
		r.s[i].nextReg = P + (i == 1 ? bLateMs : 0);
	double gapSum = 0;
	uint64_t gapN = 0;
	for (double t = 0;; t += dt)
	{
		if (r.s[0].frame >= frames && r.s[1].frame >= frames)
		{
			r.endTime = t;
			break;
		}
		if (t > frames * P * 3)
		{
			CHECK(false);                           // (stuck)
			break;
		}
		for (int i = 0; i < 2; i++)
		{
			OwnSimSide& me = r.s[i];
			OwnSimSide& other = r.s[1 - i];
			const bool counting = me.frame >= from && me.frame < frames;
			bool vsync = false;
			if (t >= me.nextReg)
			{
				me.lastReg = me.nextReg;
				me.nextReg += P / me.rate * (1.0 + me.stretch);
				if (me.holdNext)
					me.holdNext = false;            // (Even's whole frame held: this vsync passes)
				else
				{
					vsync = true;
					me.regTicks++;
				}
			}
			if (me.extraWanted > 0 && me.lastReg >= 0)
			{
				if (me.extraAt < 0 && me.lastReg != me.firedAfter)
					me.extraAt = ExtraVsyncAt(me.lastReg, P, t);
				if (me.extraAt >= 0 && t >= me.extraAt && t - me.lastReg >= 0.25 * P && t - me.lastReg <= 0.8 * P && me.lastReg != me.firedAfter)
				{
					vsync = true;
					me.extraWanted--;
					me.extraAt = -1;
					me.firedAfter = me.lastReg;
					if (counting)
						me.extras++;
				}
				else if (me.extraAt >= 0 && t - me.lastReg > 0.8 * P)
					me.extraAt = -1;            // (missed this period's: planned from the next regular one)
			}
			if (vsync && me.st != OwnSimSide::Idle && counting)
				me.lost++;
			if (vsync && me.st == OwnSimSide::Idle && me.frame < frames)
			{
				me.frame++;
				if (me.frame > from && me.frame <= frames)
					me.iv.Add(t - me.starts.back());
				me.starts.push_back(t);
				me.meter.Sample((double)me.regTicks + (std::min)(1.0, (t - me.lastReg) / (P / me.rate)), me.frame);
				me.seed = me.seed * 1664525u + 1013904223u;
				me.busyEnd = t + (me.dropEvery && me.frame % me.dropEvery == 0 ? me.dropMs : me.liveMs);
				me.st = OwnSimSide::Pass;
			}
			if (me.st == OwnSimSide::Batch && t >= me.busyEnd)
				me.st = OwnSimSide::Idle;
			if ((me.st == OwnSimSide::Pass && t >= me.busyEnd) || me.st == OwnSimSide::Window)
			{
				if (me.st == OwnSimSide::Pass)
					me.windowFrom = t;
				const int next = me.frame + 1;
				// the other PC's frames started by t - o, their inputs `delay` frames ahead: the last remote frame known
				const int otherStarted = (int)(std::upper_bound(other.starts.begin(), other.starts.end(), t - o) - other.starts.begin()) - 1;
				const int recv = otherStarted + delay;
				if (next - recv > window && other.frame < frames)
				{
					me.st = OwnSimSide::Window;
					continue;
				}
				const double waited = t - me.windowFrom;
				const int predicted = (std::max)(0, next - recv);
				if (counting)
					me.depthMax = (std::max)(me.depthMax, (uint64_t)predicted);
				const double local = next - recv + delay;
				me.advs.push_back({ t, local });
				double remote = 0;
				for (size_t k = other.advs.size(); k-- > 0;)
					if (other.advs[k].first <= t - o)
					{
						remote = other.advs[k].second;
						break;
					}
				me.adv[next % 26] = local;
				me.radv[next % 26] = remote;
				double sl = 0, sr = 0;
				for (int k = 0; k < 26; k++)
					sl += me.adv[k], sr += me.radv[k];
				const float ahead = (float)((sl - sr) / 26 / 2);
				if (waited > 0 && counting)
				{
					me.waits++;
					me.waitMs += waited;
					me.waitMaxMs = (std::max)(me.waitMaxMs, waited);
				}
				me.stretch = 0;
				if (mode == PaceMode::Own && me.frame >= 60)
				{
					if (me.own.frame == 0 || waited > 0)
						me.meter.Rebase();
					double lag = 0;
					const bool haveLag = me.meter.Lag(lag);
					const OwnPacer::Out po = me.own.Step(ahead, haveLag, lag, waited, (float)(rttMs / P));
					if (po.catchUp)
					{
						const bool made = me.catchUpOn && me.extraWanted < 2;
						if (made)
						{
							me.extraWanted++;
							if (!po.local)
								me.meter.Rebase();
						}
						me.own.Took(po, made);
					}
					me.stretch = po.stretch;
				}
				else if (mode == PaceMode::Even && me.frame >= 60)
				{
					const ClockPacer::Out po = me.even.Step(ahead);
					me.stretch = po.stretch;
					if (po.hold)
					{
						me.holdNext = true;
						if (counting)
							me.holds++;
					}
				}
				if (me.stretch > 0 && counting)
					me.stretched++;
				// a rollback batch: the frames predicted re-run
				me.seed = me.seed * 1664525u + 1013904223u;
				if (me.batchEvery && me.frame > 30 && (me.seed >> 8) % me.batchEvery == 0 && predicted > 0)
				{
					const double batch = me.restoreMs + predicted * me.rerunMs;
					me.busyEnd = t + batch;
					me.st = OwnSimSide::Batch;
					if (counting)
					{
						me.batches++;
						me.batchMaxMs = (std::max)(me.batchMaxMs, batch);
					}
				}
				else
					me.st = OwnSimSide::Idle;
			}
		}
		if (r.s[0].frame >= from && r.s[1].frame >= from && r.s[0].frame < frames && r.s[1].frame < frames)
		{
			const double g = std::fabs((double)r.s[0].frame - (double)r.s[1].frame);
			gapSum += g;
			gapN++;
			r.gapMax = (std::max)(r.gapMax, g);
		}
	}
	r.gapAvg = gapN ? gapSum / gapN : 0;
	return r;
}
static const char* PaceWord(PaceMode m)
{
	return m == PaceMode::Own ? "own" : m == PaceMode::Even ? "even" : "off";
}
static void PrintSim(const char* what, PaceMode m, const OwnSimResult& r)
{
	for (int i = 0; i < 2; i++)
	{
		const OwnSimSide& s = r.s[i];
		printf("0212 model: %s, pacing %s: PC %c: frames %s; stretched %llu, held %llu, extra vsyncs %llu, vsyncs lost %llu, waits at the window %llu "
			"(%.1f ms, longest %.1f), batches %llu (longest %.1f ms), predicted at most %llu\n", what, PaceWord(m), i ? 'B' : 'A', s.iv.Text().c_str(),
			(unsigned long long)s.stretched, (unsigned long long)s.holds, (unsigned long long)s.extras, (unsigned long long)s.lost,
			(unsigned long long)s.waits, s.waitMs, s.waitMaxMs, (unsigned long long)s.batches, s.batchMaxMs, (unsigned long long)s.depthMax);
	}
	printf("0212 model: %s, pacing %s: frames apart avg %.2f, most %.0f\n", what, PaceWord(m), r.gapAvg, r.gapMax);
}
// A PC that loses frames, the other at its even 60: with Own the other is never slowed and the one losing them catches up; with Even (0186)
// the other is slowed (logs0209's host); either PC (host or guest) the one losing them; then a PC that can't keep 60 at all: the other
// waits at the window, its clock's stretch spreading the waits
static void TestOwnModel0212()
{
	const double P = 1000.0 / 60.0;
	const int N = 4200;                             // 70 s
	OwnSimSide host, guest;
	host.seed = 7;
	guest.restoreMs = 2.5;
	guest.rerunMs = 6.24;
	guest.liveMs = 5.0;
	guest.seed = 11;
	struct Case
	{
		const char* what;
		bool guestLoses;
		double rtt, ppm, lateMs;
	} cases[] = {
		{ "the guest loses a frame in 40 (logs0209's batches), 20 ms round trip", true, 20, 0, 0 },
		{ "the guest loses a frame in 40, 60 ms round trip, its clock 50 ppm slow, started 2.4 frames late", true, 60, -50, 2.4 * P },
		{ "the host loses a frame in 40, 20 ms round trip", false, 20, 0, 0 },
		{ "the host loses a frame in 40, 60 ms round trip, started 1.3 frames late", false, 60, 0, 1.3 * P },
	};
	for (const Case& c : cases)
	{
		OwnSimSide fast = host, slow = guest;
		if (!c.guestLoses)
			std::swap(fast.seed, slow.seed), slow.restoreMs = host.restoreMs, slow.rerunMs = host.rerunMs, slow.liveMs = host.liveMs;
		slow.dropEvery = 40;
		slow.dropMs = 22.0;
		slow.rate = 1.0 + c.ppm * 1e-6;
		const OwnSimSide& A = c.guestLoses ? fast : slow;   // A: the host (side 0)
		const OwnSimSide& B = c.guestLoses ? slow : fast;
		const int ia = c.guestLoses ? 0 : 1, ib = 1 - ia;   // the PC at 60, the one losing frames
		const OwnSimResult own = OwnSim(PaceMode::Own, A, B, c.rtt, N, c.lateMs);
		const OwnSimResult even = OwnSim(PaceMode::Even, A, B, c.rtt, N, c.lateMs);
		const OwnSimResult off = OwnSim(PaceMode::Off, A, B, c.rtt, N, c.lateMs);
		PrintSim(c.what, PaceMode::Own, own);
		PrintSim(c.what, PaceMode::Even, even);
		PrintSim(c.what, PaceMode::Off, off);
		const OwnSimSide &keep = own.s[ia], &lose = own.s[ib];
		// the PC at 60: never slowed, no wait, every frame on its vsync (16.67 ms), no frame lost
		CHECK(keep.stretched == 0 && keep.holds == 0 && keep.waits == 0 && keep.lost == 0);
		CHECK(keep.iv.Share(16.17, 17.17) == 1.0 && keep.iv.max < 16.8 && std::fabs(keep.iv.sum / keep.iv.count - P) < 0.01);
		// the one losing frames: each lost vsync caught up (its frames as many as the other's over the time), a frame or two apart at most
		CHECK(lose.lost >= (N - 600) / 40 - 2 && lose.extras + 2 >= lose.lost - lose.lost / 10);
		CHECK(std::fabs(lose.iv.sum / lose.iv.count - P) < 0.15);
		CHECK(own.gapAvg < 2.0 && own.gapMax <= 4);
		CHECK(keep.depthMax <= 6 && lose.depthMax <= 6);
		// Even (0186): the PC at 60 slowed (logs0209's host: its frames longer)
		CHECK(even.s[ia].stretched > 300 && even.s[ia].iv.sum / even.s[ia].iv.count > P + 0.1);
		// none: the PC losing frames falls behind, the other's rollbacks grow (5 frames predicted, its batches longer than a frame) until
		// it loses frames too
		CHECK(off.s[ia].lost > 20 && off.s[ia].depthMax >= 4 && off.gapAvg > own.gapAvg + 1);
		CHECK(even.s[ia].lost + even.s[ia].holds > 10 && own.s[ia].depthMax < off.s[ia].depthMax);
	}
	// a PC that can't keep 60 (a long pass every 4th frame, its catch-ups not made: 48 frames a second): the other waits at the window;
	// each wait lengthens its clock 2 % (50 % at most), so it runs evenly at about the slow one's rate, with a wait now and then of a few
	// ms, not in bursts between whole frames waited (the stretch off: CEMU_SMASH4_NET_PACE=off's waits)
	{
		OwnSimSide slow = guest;
		slow.dropEvery = 4;
		slow.dropMs = 30;
		slow.catchUpOn = false;
		const OwnSimResult own = OwnSim(PaceMode::Own, host, slow, 20, N);
		const OwnSimResult off = OwnSim(PaceMode::Off, host, slow, 20, N);
		PrintSim("the guest at 48 frames a second", PaceMode::Own, own);
		PrintSim("the guest at 48 frames a second", PaceMode::Off, off);
		const OwnSimSide& h = own.s[0];
		CHECK(h.stretched > (N - 600) * 9 / 10 && h.waits > 0 && h.waits < (N - 600) / 20 && h.waitMaxMs < 2 * P);
		CHECK(h.depthMax <= 6 && own.gapMax <= 8);   // (the window and the delay)
		CHECK(std::fabs(h.iv.sum / h.iv.count - own.s[1].iv.sum / own.s[1].iv.count) < 0.2);   // the slow one's rate
		CHECK(h.iv.Share(17.67, 25.0) > 0.8);       // most frames at the stretched clock's even length (off: 16.67 and 33.33)
		CHECK(h.waitMs * 10 < off.s[0].waitMs && h.lost * 4 < off.s[0].lost);
	}
	printf("0212: the two PCs modelled: the PC at 60 never slowed (host or guest), the one losing frames caught up; Even (0186) slows the "
		"other; a PC that can't keep 60: the other's waits at the window spread by its clock's stretch\n");
}

// 0212: two game sessions paced Own (the fake game's clock hooks: PeerGame's own0212): every live frame through Session::PaceOwn (the
// fake's PaceClock, nothing slept); a lag the fake's meter shows asked back locally; stretched only at the window; the same states. Then
// the same two with CEMU_SMASH4_NET_PACE=off (nothing paced) and even (0186's: TestPeersClock0186)
static void TestPeersOwn0212()
{
	for (int pass = 0; pass < 2; pass++)
	{
		const bool on = pass == 0;
		PeerRun r;
		const std::string desc = "g=00112233\nf0=aa\nf1=bb\n~v0=f0 kind=1\n";
		const int n = 300;
		Config c[2] = { PeerConfig(Kind::Host, Hello("host", "vpad0"), desc, SimLink(), ""), PeerConfig(Kind::Join, Hello("join", "kpad0"), desc,
			SimLink(), "") };
		for (int p = 0; p < 2; p++)
		{
			PaceMode m = PaceMode::Even;
			CHECK(ParsePaceMode(on ? "own" : "off", m));
			c[p].paceMode = m;
			c[p].pace = m != PaceMode::Off;
			r.g[p].clockPaced = true;
			r.g[p].own0212 = true;
			r.g[p].msPerFrame = 16;
			r.g[p].lagFrom = p == 1 ? 120 : 1000000;   // the guest's meter: a frame behind its clock from its 120th paced frame, for 8
		}
		RunPeers(r, n, c[0], c[1], 300);
		for (int p = 0; p < 2; p++)
		{
			PeerGame& g = r.g[p];
			CHECK(r.started[p] && r.ran[p] == n);
			CHECK(g.Final(n - 10));
			CHECK(g.inputsBad == 0 && g.tokensBad == 0 && g.desyncFrame == -99);
			const Stats& st = r.s[p].GetStats();
			if (!on)
			{
				CHECK(g.clockCalls == 0 && g.ownPaced == 0 && st.ownFrames == 0 && st.paced == 0);
				CHECK(r.s[p].StatsText().find("0212") == std::string::npos);
				continue;
			}
			printf("0212: two sessions paced own: side %d: %llu live frames, %llu paced (%llu on the clock), catch-ups %llu local / %llu net, "
				"stretched %llu (waits at the window %llu, %.1f ms)\n", p, (unsigned long long)st.liveFrames, (unsigned long long)st.ownFrames,
				(unsigned long long)g.clockCalls, (unsigned long long)st.ownCatchLocal, (unsigned long long)st.ownCatchNet,
				(unsigned long long)g.ownStretched, (unsigned long long)st.ownWaits, st.ownWaitMs);
			CHECK(g.ownPaced == st.ownFrames && g.clockCalls == st.ownFrames && st.clockFrames == st.ownFrames && st.ownFrames + 2 >= st.liveFrames);
			CHECK(g.catchLocal == st.ownCatchLocal && g.catchNet == st.ownCatchNet && st.ownRefused == 0);
			CHECK(g.ownStretched == st.ownWallFrames && (st.ownWaits > 0 || g.ownStretched == 0) && g.clockStretched == g.ownStretched);
			CHECK(st.paceHolds == 0 && g.rebases >= 1);
			if (p == 1)
				CHECK(st.ownCatchLocal >= 1);           // the lag asked back
			CHECK(r.s[p].StatsText().find("0212: own pacing on") != std::string::npos);
		}
	}
	printf("0212: two sessions paced own (each frame through it, the lag asked back, stretched only at the window, the same states) and off\n");
}

// 0236: a session's link that starts while the other PC's previous link is still open on its port (0158's Sudden Death session right
// after the match's, the other PC a few frames behind). The store test's two-process Sudden Death case failed about 1 run in 13 (on 0235
// too): the host's new link had its hello and descriptor answered by the guest's old one, so it stopped sending them, and the guest's
// new link waited for the host's hello for good ("no agreement ... the hello sent 1 times"). Now the side whose hello was acknowledged
// with none back sends it again, and the side that gets the same hello again sends its own again: both agree.
static void TestStaleLink0236()
{
	const uint16_t pa = s_portBase, pb = (uint16_t)(s_portBase + 1);
	const std::string toB = "127.0.0.1:" + std::to_string(pb), toA = "127.0.0.1:" + std::to_string(pa);
	const std::string hh = Hello("host", "vpad0"), hg = Hello("join", "kpad0"), desc = "g=1\n";
	auto pump = [](std::vector<Link*> ls, int ms, const std::function<bool()>& until) {
		const auto end = std::chrono::steady_clock::now() + std::chrono::milliseconds(ms);
		while (std::chrono::steady_clock::now() < end)
		{
			for (Link* l : ls)
			{
				l->Pump();
				l->Receive();
			}
			if (until && until())
				return true;
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		}
		return false;
	};
	std::string err;
	// the match's links: agreed
	Link hostOld, guestOld;
	CHECK(hostOld.Open(pa, toB, SimLink(), 1, err) && guestOld.Open(pb, toA, SimLink(), 2, err));
	hostOld.SetTexts(hh, desc);
	guestOld.SetTexts(hg, desc);
	CHECK(pump({ &hostOld, &guestOld }, 2000, [&] { return hostOld.Agreed() && guestOld.Agreed(); }));
	// the host's Sudden Death link on the same port while the guest's match link is still open (the guest a few frames behind): the old
	// link answers its hello and descriptor
	hostOld.Close();
	Link hostNew;
	CHECK(hostNew.Open(pa, toB, SimLink(), 1, err));
	hostNew.SetTexts(hh, desc);
	pump({ &hostNew, &guestOld }, 150, nullptr);
	// the guest's Sudden Death link: both agree (without the fix the guest never gets the host's hello)
	guestOld.Close();
	Link guestNew;
	CHECK(guestNew.Open(pb, toA, SimLink(), 2, err));
	guestNew.SetTexts(hg, desc);
	const bool both = pump({ &hostNew, &guestNew }, 3000, [&] { return hostNew.Agreed() && guestNew.Agreed(); });
	CHECK(both);
	if (!both)
		printf("  (0236's stale link: the guest's new link: %s)\n", guestNew.Progress().c_str());
	CHECK(guestNew.Stats().helloNudges + hostNew.Stats().helloNudges + hostNew.Stats().helloEchoes + guestNew.Stats().helloEchoes >= 1 &&
		guestNew.PeerHello() == hh && hostNew.PeerHello() == hg);
	// a normal agreement: nothing sent again
	Link a, b;
	CHECK(a.Open((uint16_t)(pa + 2), "127.0.0.1:" + std::to_string(pa + 3), SimLink(), 1, err) && b.Open((uint16_t)(pa + 3),
		"127.0.0.1:" + std::to_string(pa + 2), SimLink(), 2, err));
	a.SetTexts(hh, desc);
	b.SetTexts(hg, desc);
	CHECK(pump({ &a, &b }, 2000, [&] { return a.Agreed() && b.Agreed(); }));
	pump({ &a, &b }, 400, nullptr);
	CHECK(a.Stats().helloNudges == 0 && b.Stats().helloNudges == 0 && a.Stats().helloEchoes == 0 && b.Stats().helloEchoes == 0);
	s_portBase += 4;
	printf("0236: a session's link that starts while the other PC's previous link is still open on its port: the hello sent again, both agree "
		"(the hello sent again %llu / %llu, answered with this side's %llu / %llu: the host / the guest); a normal agreement sends nothing again\n",
		(unsigned long long)hostNew.Stats().helloNudges, (unsigned long long)guestNew.Stats().helloNudges, (unsigned long long)hostNew.Stats().helloEchoes,
		(unsigned long long)guestNew.Stats().helloEchoes);
}

// 0236: the room's check (Smash4Net::RoomCheckCompare: each PC's 'V' text compared on each PC, from its own side) and its words wrapped
static void TestRoomCheck0236()
{
	// a PC's 'V' as the probe makes it (RvOwnTextLocked): the field run's host (the RAM-only Extended Memory pack) and guest (its pack
	// with a content folder: 1410 files laid over /vol/content/patch; the code folder 7 files)
	auto v = [](const char* cpu, const char* rb, const char* rbwhy, const char* files, const char* nPatch, const char* nGp, const char* code,
		const char* nCode, const char* packsAll, bool hashes = true) {
		std::string t = std::string("v=1\ncpu=") + cpu + "\ncpuforced=1\ncpuoptout=0\nrb=" + rb + "\nrbwhy=" + rbwhy + "\nproto=s4net2\npatches=0101-0206\n"
			"build=Dec 19 2026 04:00:00\n~build=0236 abc1234\ngekkonet=5d7b05cd8cc0\n";
		if (hashes)
			t += std::string("exe=be400445:22210721:f3f8810d:0123456789abcdef\nfiles=") + files + "\n~code=" + code + "\n~files_regional=00000000000000aa\n"
				"~content=00000000000000bb\n~code_files=" + nCode + "\n~patch_files=" + nPatch + "\n~patch_gp_files=" + nGp + "\n";
		else
			t += "~hashes=pending\n";
		t += std::string("mem2=0x10000000-0x80000000\ngpacks=Super Smash Bros. for Wii U/Mods/Extended Memory [ram]\n~gpacks_all=") + packsAll +
			"\nwindow=6\ninput=16\ntag=input\nlate=on\ncountdown=free:221\nlooptop=on\npads=remap\n";
		return t;
	};
	const char* hostPacks = "Super Smash Bros. for Wii U/Graphics [Presets: 1920x1080]; Super Smash Bros. for Wii U/Mods/Extended Memory [ram]";
	const char* guestPacks = "Super Smash Bros. for Wii U/Graphics [Presets: 2560x1440]; Super Smash Bros. for Wii U/Mods/Extended Memory [ram, content]";
	const std::string host = v("Single-core recompiler", "ok", "", "b1815b1cfc9efa19", "10781", "0", "0b0e92113c61b829", "5", hostPacks);
	const std::string guest = v("Single-core recompiler", "ok", "", "1d4085edf59e70b8", "12181", "1410", "3f08f9d81259c460", "7", guestPacks);
	// the same set-up on both: nothing to show (the resolution presets don't matter)
	{
		const auto r = Smash4Net::RoomCheckCompare(host, v("Single-core recompiler", "ok", "", "b1815b1cfc9efa19", "10781", "0", "0b0e92113c61b829", "5",
			"Super Smash Bros. for Wii U/Graphics [Presets: 3840x2160]; Super Smash Bros. for Wii U/Mods/Extended Memory [ram]"));
		CHECK(r.screen.empty() && r.log.empty() && r.rbHere && r.rbThere);
	}
	// the field run's files, from the host's side and the guest's
	{
		const auto r = Smash4Net::RoomCheckCompare(host, guest);
		CHECK(r.screen == "Your game files differ from the other player's: the mod files (/vol/content/patch: here 10781 files, there 12181 files, 1410 "
			"of them from graphic packs); the graphic pack 'Extended Memory' differs (theirs replaces game files); also the code folder's other files "
			"(here 5 files, there 7). Install the same mod pack and the same graphic packs on both PCs (copy the host's modpack graphic pack folder to "
			"the other PC, deleting the old copy first).");
		CHECK(r.log.find("files: here b1815b1cfc9efa19 (10781 files, 0 from graphic packs), there 1d4085edf59e70b8 (12181, 1410)") != std::string::npos &&
			r.log.find("the code folder's other files (information: its xml names the region): here 0b0e92113c61b829 (5 files), there 3f08f9d81259c460 (7)")
			!= std::string::npos);
		const auto g = Smash4Net::RoomCheckCompare(guest, host);
		CHECK(g.screen.find("the mod files (/vol/content/patch: here 12181 files, 1410 of them from graphic packs, there 10781 files)") != std::string::npos &&
			g.screen.find("the graphic pack 'Extended Memory' differs (yours replaces game files)") != std::string::npos);
	}
	// the code folder alone differs (a US and an EU dump: not refused by a match): information only, nothing on screen
	{
		const auto r = Smash4Net::RoomCheckCompare(host, v("Single-core recompiler", "ok", "", "b1815b1cfc9efa19", "10781", "0", "3f08f9d81259c460", "7",
			hostPacks));
		CHECK(r.screen.empty() && r.log.find("the code folder's other files") != std::string::npos);
	}
	// a PC that can't run rollback (its own words), from both sides
	{
		const char* why = "the CPU mode is Multi-core recompiler (CEMU_SMASH4_CPU_MODE=profile keeps the game profile's): set CPU mode to Single-core "
			"recompiler (right-click the game in Cemu's list, Edit game profile), or remove CEMU_SMASH4_CPU_MODE=profile, and restart Cemu";
		const std::string bad = v("Multi-core recompiler", "no", why, "b1815b1cfc9efa19", "10781", "0", "0b0e92113c61b829", "5", hostPacks);
		const auto r = Smash4Net::RoomCheckCompare(host, bad);
		CHECK(!r.rbThere && r.rbHere && r.screen == std::string("The other player's Cemu can't run rollback: ") + why + ".");
		CHECK(r.log.find("the CPU mode: here Single-core recompiler, there Multi-core recompiler") != std::string::npos);
		const auto m = Smash4Net::RoomCheckCompare(bad, host);
		CHECK(!m.rbHere && m.screen == std::string("This PC's Cemu can't run rollback: ") + why + ".");
	}
	// an older 'V' or the hashes not done yet on one PC: those keys aren't compared (no false warning)
	{
		const std::string pending = v("Single-core recompiler", "ok", "", "", "", "", "", "", hostPacks, false);
		CHECK(Smash4Net::RoomCheckCompare(host, pending).screen.empty() && Smash4Net::RoomCheckCompare(pending, guest).screen.empty());
		CHECK(Smash4Net::RoomCheckCompare(host, "v=1\nrb=ok\n").screen.empty() && Smash4Net::RoomCheckCompare("", host).screen.empty());
	}
	// the exe, the build, the Extended Memory pack, a pack on one PC only, a setting a match's hello compares
	{
		std::string other = host;
		other.replace(other.find("exe=be400445:22210721"), 21, "exe=1c6828de:22210000");
		auto r = Smash4Net::RoomCheckCompare(host, other);
		CHECK(r.screen == "Your game's exe differs from the other player's (here be400445, 22210721 bytes; there 1c6828de, 22210000 bytes): both PCs "
			"need the modpack's same exe (cross_f.rpx).");
		other = host;
		other.replace(other.find("patches=0101-0206"), 17, "patches=0101-0207");
		r = Smash4Net::RoomCheckCompare(host, other);
		CHECK(r.screen.find("The two PCs run different builds of this Cemu (here patches 0101-0236 (protocol 0101-0206), commit abc1234, there patches "
			"0101-0236 (protocol 0101-0207), commit abc1234): install the same build on both PCs.") == 0);
		other = host;
		other.replace(other.find("mem2=0x10000000-0x80000000"), 26, "mem2=0x10000000-0x50000000");
		other.replace(other.find("gpacks=Super Smash Bros. for Wii U/Mods/Extended Memory [ram]"), 61, "gpacks=none");
		other.replace(other.find("~gpacks_all="), std::string("~gpacks_all=").size() + strlen(hostPacks), std::string("~gpacks_all=") +
			"Super Smash Bros. for Wii U/Graphics [Presets: 1920x1080]");
		r = Smash4Net::RoomCheckCompare(host, other);
		CHECK(r.screen.find("Your game files differ from the other player's: the Extended Memory pack is on here, off there (MEM2 1792 MiB here, 1024 MiB "
			"there); the graphic packs that change the game's memory or code differ (only here: 'Extended Memory'; only there: none)") == 0);
		other = host;
		other.replace(other.find("files=b1815b1cfc9efa19"), 22, "files=aaaaaaaaaaaaaaaa");
		other.replace(other.find("~gpacks_all="), std::string("~gpacks_all=").size() + strlen(hostPacks), std::string("~gpacks_all=") + hostPacks +
			"; Super Smash Bros. for Wii U/Mods/Edit [content]");
		r = Smash4Net::RoomCheckCompare(host, other);
		CHECK(r.screen.find("the graphic pack 'Edit' (it replaces game files) is only on the other PC") != std::string::npos);
		other = host;
		other.replace(other.find("looptop=on"), 10, "looptop=off");
		r = Smash4Net::RoomCheckCompare(host, other);
		CHECK(r.screen == "The two PCs' netplay settings differ (looptop: here on, there off): use the same settings on both PCs (the same "
			"smash4_rollback.ini, or none).");
	}
	// the words wrapped for the notification corner
	{
		const std::string w = Smash4Net::WrapText("Room: Before you play: aaaa bbbb cccc dddd\nnext", 16);
		CHECK(w == "Room: Before you\n  play: aaaa\n  bbbb cccc dddd\nnext");
		const std::string l = Smash4Net::WrapText(std::string(200, 'x') + " y", 50);   // (a word longer than the width: on its own line)
		CHECK(l == std::string(200, 'x') + "\n  y");
	}
	printf("0236: the room check compared (the field run's files and packs from both sides, a PC that can't run rollback, an older or partial 'V' "
		"not compared, the exe, the build, the Extended Memory pack, a pack on one PC only, a setting), its words wrapped\n");
}

int main()
{
	TestClock0186();                                     // 0186
	TestPlans();
	TestStress(4, 400);
	TestStress(2, 300);
	TestStress(8, 200);
	TestDesync();
	TestDeclined();
	TestGameSessionFirstSave();
	TestScripted();
	// 0125 (stage 2)
	s_portBase = (uint16_t)(42000 + (getpid() % 2000) * 8);
	TestCodec();
	TestPeers(SimLink(), 300, "no simulated link");
	TestPeersClock0186();                                // 0186
	TestOwnPacer0212();                                  // 0212
	TestOwnModel0212();                                  // 0212
	TestPeersOwn0212();                                  // 0212
	TestRoomPreset0189();                                // 0189
	SimLink sim;
	sim.latencyMs = 20;
	sim.jitterMs = 8;
	sim.lossPct = 3;
	TestPeers(sim, 400, "simulated link 20 ms +- 8, 3 % lost");
	TestReplay(400);
	TestReplayPredict(400);                          // 0129
	TestReplayOtherBuild(300);                       // 0130
	TestRefusals();
	TestFriend0147();                                // 0147
	TestMatchLink0148();                             // 0148
	TestPeerDesync();
	TestPeerLeaves();
	TestWindowBeforeAgreement(400, 150);             // 0128
	TestLocalMirror();                               // 0143
	TestLateSimSameDelay();
	TestLateInput(Late::On, 500);
	TestLateInput(Late::Count, 300);
	TestLateBadSideChannel();
	// 0145: the free countdown, the hold, the delay rule
	TestDelayRule0145();
	{
		SimLink none, near, far;
		near.latencyMs = 40;
		near.jitterMs = 5;
		near.lossPct = 2;
		far.latencyMs = 100;
		far.jitterMs = 25;
		far.lossPct = 2;
		TestCountdown(none, 160, 80, 91, true, true, 2, 16, "no simulated link");
		TestCountdown(near, 200, 100, 111, true, true, 2, 16, "simulated link 40 ms +- 5, 2 % lost");
		const CdResult f = TestCountdown(far, 220, 110, 121, true, true, 4, 16, "N12A's link: 100 ms +- 25, 2 % lost, auto delay");
		const CdResult f2 = TestCountdown(far, 220, 110, 121, true, false, 2, 16, "N12A's link, the delay fixed at 2", false);
		const CdResult l = TestCountdown(far, 220, 110, 121, false, false, 2, 16, "N12A's link, the delay fixed at 2");
		// 0144's lockstep countdown stalls at every few frames; 0145's not with the auto delay, rarely with 2
		CHECK(f.stalls[0] == 0 && l.stalls[1] > 20 && f2.stallMs[0] * 10 < l.stallMs[1]);
		printf("  N12A's link: the countdown before the control frame stalled %llu ms (auto delay) / %llu ms (delay 2) with 0145, %llu ms in 0144's "
			"lockstep; the lockstep span (11 frames) %llu / %llu ms\n", (unsigned long long)f.stallMs[0], (unsigned long long)f2.stallMs[0],
			(unsigned long long)l.stallMs[1], (unsigned long long)f.stallMs[1], (unsigned long long)f2.stallMs[1]);
	}
	TestPacks0151();                                 // 0151
	TestEach0152();                                  // 0152
	TestMesh0173();                                  // 0173
	TestAdvantage0220();                             // 0220
	TestRulesTake0177();                             // 0177
	TestPartsAll0225();                              // 0225
	TestLingerOnFrames0231();                        // 0231
	TestRoomCheck0236();                             // 0236
	TestStaleLink0236();                             // 0236
	printf(s_fail ? "%d FAILED\n" : "net mapping test: all passed\n", s_fail);
	return s_fail ? 1 : 0;
}
