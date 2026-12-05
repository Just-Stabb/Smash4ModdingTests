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
// Build and run: cemu/tests/run_net_mapping_test.sh CEMU_TREE GEKKONET_DIR (RB_TEST_ASAN=1: AddressSanitizer and UBSan)
#include "Cafe/Smash4/Smash4Net.h"
#include "gekkonet.h"

#include <cstdio>
#include <cstring>
#include <deque>
#include <map>
#include <string>
#include <vector>

using namespace Smash4Net;

static int s_fail = 0;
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

int main()
{
	TestPlans();
	TestStress(4, 400);
	TestStress(2, 300);
	TestStress(8, 200);
	TestDesync();
	TestDeclined();
	TestGameSessionFirstSave();
	TestScripted();
	printf(s_fail ? "%d FAILED\n" : "net mapping test: all passed\n", s_fail);
	return s_fail ? 1 : 0;
}
