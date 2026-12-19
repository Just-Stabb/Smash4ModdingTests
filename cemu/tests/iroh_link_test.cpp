// Stand-alone test of the iroh connection (patch 0162, CEMU_SMASH4_NET_TRANSPORT=iroh; src/Cafe/Smash4/Smash4Net.cpp: Mux, IrohRoom, Link and
// MatchLink over the mux) without two PCs:
// - the channels (Mux): a message's datagrams (one, or fragments: none over WIRE_MAX = 1162 bytes, iroh's smallest datagram), a round trip
//   through an in-memory pipe that reorders, repeats and loses datagrams (a message lost with a fragment, never a broken one), the channels
//   apart, a detached channel's datagrams dropped, attaching starting empty, a message too big for 255 fragments refused
// - two GekkoNet game sessions (two threads, each a fake game whose state folds both players' pad records) over the battle channel of two
//   muxes joined by the in-memory pipe, and the match link's messages (a hello, a 1207-byte set-up in two fragments, more) over the match
//   channel at the same time
// - the same through two real iroh connections (tools/iroh_spike's library, two IrohRoom objects in this process) through a local relay
//   (no discovery, no port mapping: run_iroh_link_test.sh starts examples/local_relay and passes its URL in S4I_RELAY_URL): the host's
//   room, its code (checked offline; a typo refused), the guest's join, connected (direct or relay), the rollbacks (the simulated link on
//   top), the match link over the same connection, no datagram over 1162 bytes handed to iroh and none refused by it, no IPv4 address and
//   never the invite code in any log line; then a guest forced onto the relay (CEMU_SMASH4_NET_IROH_PATH=relay)
// - 0173 (docs/rollback-4p.md, stage 1): rooms of 3 and 4 PCs over an in-memory net with loss and reordering (the host's mesh giving slots
//   in join order, the guests dialing each other with the codes the host hands out, a fourth PC refused by a room of three), the match link
//   host -> every guest (each guest's hello and pick at the host, one set-up acknowledged by all), GekkoNet battles of 3 and 4 players (the
//   same states on every PC, every player's inputs, with and without the simulated link), a player leaving mid-match (the others play on),
//   a desync naming the player; then three real iroh rooms in mesh mode through the local relay and a battle of three over them
// Build and run: cemu/tests/run_iroh_link_test.sh CEMU_TREE GEKKONET_DIR [IROH_CRATE_DIR]
#include "Cafe/Smash4/Smash4Net.h"
#include "gekkonet.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <unistd.h>
#include <fstream>
#include <mutex>
#include <random>
#include <regex>
#include <string>
#include <thread>
#include <vector>

using namespace Smash4Net;

static int s_fail = 0;
#define CHECK(c) do { if (!(c)) { printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); s_fail++; } } while (0)

template<typename F>
static bool WaitFor(F cond, int ms)
{
	const auto until = std::chrono::steady_clock::now() + std::chrono::milliseconds(ms);
	while (!cond() && std::chrono::steady_clock::now() < until)
		std::this_thread::sleep_for(std::chrono::milliseconds(2));
	return cond();
}

// ---- an in-memory pipe pair: what one end sends the other receives (reordered, repeated, lost as asked); larger than iroh takes: refused ----
struct MemWire
{
	std::mutex mu;
	std::deque<std::vector<uint8_t>> q[2];
	double lossPct = 0, dupPct = 0, swapPct = 0;
	std::mt19937 rng{ 7 };
	uint64_t tooBig = 0, sent = 0;
	size_t maxSeen = 0;
	bool closed = false;                             // 0173: one end closed the connection (both ends down)
	int64_t cutAfter[2] = { -1, -1 };              // 0232: a side's datagrams lost after this many (a crashed Cemu: no goodbye)
	uint64_t sentBy[2] = { 0, 0 };
};
struct MemPipe : Pipe
{
	std::shared_ptr<MemWire> w;
	int side;
	bool up = true;
	MemPipe(std::shared_ptr<MemWire> wire, int s) : w(std::move(wire)), side(s) {}
	int Send(const uint8_t* d, size_t n) override
	{
		std::lock_guard<std::mutex> l(w->mu);
		if (!up || w->closed)
			return -7;
		w->maxSeen = std::max(w->maxSeen, n);
		if (n > WIRE_MAX)
		{
			w->tooBig++;
			return -8;                               // iroh's S4I_ERR_TOO_BIG on a fresh path
		}
		w->sent++;
		if (w->cutAfter[side] >= 0 && (int64_t)w->sentBy[side] >= w->cutAfter[side])
			return 0;                                // 0232
		w->sentBy[side]++;
		std::uniform_real_distribution<double> u(0, 100);
		if (u(w->rng) < w->lossPct)
			return 0;
		auto& q = w->q[1 - side];
		q.emplace_back(d, d + n);
		if (u(w->rng) < w->dupPct)
			q.emplace_back(d, d + n);
		if (q.size() >= 2 && u(w->rng) < w->swapPct)
			std::swap(q[q.size() - 1], q[q.size() - 2]);
		return 0;
	}
	int Recv(uint8_t* buf, size_t cap) override
	{
		std::lock_guard<std::mutex> l(w->mu);
		auto& q = w->q[side];
		if (q.empty())
			return 0;
		const size_t n = std::min(cap, q.front().size());
		memcpy(buf, q.front().data(), n);
		q.pop_front();
		return (int)n;
	}
	bool Connected() override
	{
		std::lock_guard<std::mutex> l(w->mu);
		return up && !w->closed;
	}
	std::string PathText() override { return "in memory"; }
};

static std::vector<uint8_t> Pattern(size_t n, uint32_t seed)
{
	std::vector<uint8_t> v(n);
	for (size_t i = 0; i < n; i++)
		v[i] = (uint8_t)((i * 131 + seed * 7 + (i >> 8)) ^ seed);
	return v;
}

static void TestMuxEncode()
{
	// a message fits with its tag up to 1161 bytes; from 1162 it goes in fragments of at most 1157 bytes (+ 5), none over 1162
	for (size_t n : { (size_t)0, (size_t)1, (size_t)1161, (size_t)1162, (size_t)1207, (size_t)2314, (size_t)2315, (size_t)60000 })
	{
		const auto v = Pattern(n, (uint32_t)n);
		const auto d = Mux::Encode(Mux::CH_MATCH, 0x1234, v.data(), v.size());
		const size_t per = WIRE_MAX - Mux::FRAG_HEAD, want = n + 1 <= WIRE_MAX ? 1 : (n + per - 1) / per;
		CHECK(d.size() == want);
		std::vector<uint8_t> joined;
		for (size_t i = 0; i < d.size(); i++)
		{
			CHECK(d[i].size() <= WIRE_MAX);
			if (d.size() == 1)
			{
				CHECK(d[i][0] == Mux::CH_MATCH);
				joined.insert(joined.end(), d[i].begin() + 1, d[i].end());
			}
			else
			{
				CHECK(d[i][0] == (Mux::FRAG | Mux::CH_MATCH) && d[i][1] == 0x34 && d[i][2] == 0x12 && d[i][3] == i && d[i][4] == d.size());
				joined.insert(joined.end(), d[i].begin() + Mux::FRAG_HEAD, d[i].end());
			}
		}
		CHECK(joined == v);
	}
	CHECK(Mux::Encode(Mux::CH_BATTLE, 1, nullptr, 0).size() == 1);
	CHECK(Mux::Encode(Mux::CH_BATTLE, 1, Pattern(255 * 1157, 1).data(), 255 * 1157).size() == 255);
	CHECK(Mux::Encode(Mux::CH_BATTLE, 1, Pattern(255 * 1157 + 1, 1).data(), 255 * 1157 + 1).empty());   // over 255 fragments
	CHECK(Mux::Encode(0, 1, nullptr, 0).empty() && Mux::Encode(Mux::CH_COUNT, 1, nullptr, 0).empty());
	printf("mux: messages of 0 - 60000 bytes in one datagram or fragments, none over %u bytes; over 255 fragments refused\n", (unsigned)WIRE_MAX);
}

static void TestMuxMemory()
{
	auto w = std::make_shared<MemWire>();
	Mux a(std::make_shared<MemPipe>(w, 0)), b(std::make_shared<MemPipe>(w, 1));
	std::vector<uint8_t> got;
	// nobody listens on b's channels yet: dropped (counted), not queued
	CHECK(a.Send(Mux::CH_MATCH, Pattern(10, 1).data(), 10));
	CHECK(!b.Recv(Mux::CH_MATCH, got));
	CHECK(b.Stats().detached == 1);
	b.Attach(Mux::CH_MATCH, true);
	b.Attach(Mux::CH_BATTLE, true);
	// the two channels apart, in order, fragments put together
	std::vector<std::vector<uint8_t>> sentM, sentB;
	for (uint32_t i = 0; i < 40; i++)
	{
		sentM.push_back(Pattern(i % 4 == 0 ? 1207 + i * 50 : 20 + i, i));
		sentB.push_back(Pattern(30 + i, 1000 + i));
		CHECK(a.Send(Mux::CH_MATCH, sentM.back().data(), sentM.back().size()));
		CHECK(a.Send(Mux::CH_BATTLE, sentB.back().data(), sentB.back().size()));
	}
	for (uint32_t i = 0; i < 40; i++)
	{
		CHECK(b.Recv(Mux::CH_MATCH, got) && got == sentM[i]);
		CHECK(b.Recv(Mux::CH_BATTLE, got) && got == sentB[i]);
	}
	CHECK(!b.Recv(Mux::CH_MATCH, got) && !b.Recv(Mux::CH_BATTLE, got));
	MuxStats s = a.Stats();
	CHECK(s.sent[Mux::CH_MATCH] == 41 && s.sent[Mux::CH_BATTLE] == 40 && s.fragmented == 10 && s.maxWire <= WIRE_MAX && s.sendFailed == 0);
	CHECK(b.Stats().reassembled == 10 && b.Stats().received[Mux::CH_MATCH] == 40);
	// reordered, repeated and lost datagrams: every message that comes is whole and one of those sent (fragments of a lost one given up)
	w->lossPct = 10;
	w->dupPct = 10;
	w->swapPct = 30;
	std::map<std::vector<uint8_t>, int> sent;
	for (uint32_t i = 0; i < 400; i++)
	{
		const auto v = Pattern(i % 3 == 0 ? 3000 + i : 100 + i, 5000 + i);
		sent[v]++;
		CHECK(a.Send(Mux::CH_MATCH, v.data(), v.size()));
	}
	uint32_t whole = 0, strange = 0;
	while (b.Recv(Mux::CH_MATCH, got))
		(sent.count(got) ? whole : strange)++;
	CHECK(strange == 0 && whole > 250);
	// detached: dropped; attached again: nothing of before (as a new socket)
	w->lossPct = w->dupPct = w->swapPct = 0;
	b.Attach(Mux::CH_BATTLE, false);
	CHECK(a.Send(Mux::CH_BATTLE, Pattern(5, 2).data(), 5));
	CHECK(!b.Recv(Mux::CH_BATTLE, got));
	CHECK(a.Send(Mux::CH_BATTLE, Pattern(6, 3).data(), 6));
	b.Attach(Mux::CH_BATTLE, true);
	CHECK(!b.Recv(Mux::CH_BATTLE, got));
	CHECK(a.Send(Mux::CH_BATTLE, Pattern(7, 4).data(), 7));
	CHECK(b.Recv(Mux::CH_BATTLE, got) && got == Pattern(7, 4));
	// a pipe that isn't up: the send fails (counted), nothing breaks
	auto down = std::make_shared<MemPipe>(w, 0);
	down->up = false;
	Mux c(down);
	CHECK(!c.Send(Mux::CH_BATTLE, Pattern(8, 1).data(), 8) && c.Stats().sendFailed == 1);
	CHECK(w->tooBig == 0 && w->maxSeen <= WIRE_MAX);
	printf("mux: two channels apart over an in-memory pipe, %u of 400 messages whole through 10 %% loss, 10 %% repeats and reordering (%llu "
		"given up for a lost fragment, none broken), detached / attached channels, a pipe that's down\n", whole,
		(unsigned long long)b.Stats().fragLost);
}

// ---- two GekkoNet game sessions (the probe's mapping) over two muxes ----
static uint64_t Mix(uint64_t x)
{
	x ^= x >> 33;
	x *= 0xff51afd7ed558ccdull;
	x ^= x >> 33;
	x *= 0xc4ceb9fe1a85ec53ull;
	return x ^ (x >> 33);
}

static std::vector<uint8_t> RecordOf(int port, int f)
{
	std::vector<uint8_t> r(PAD_RECORD_SIZE, 0);
	if (f < 0)
		return r;
	const uint64_t v = Mix(0x504F5254ull * (uint64_t)(port + 1) + (uint64_t)(f / 3) * 104729);
	r[0] = PAD_VPAD + (uint8_t)port;
	r[1] = PADF_SAMPLE;
	for (int i = 0; i < 8; i++)
		r[4 + i] = (uint8_t)(v >> (8 * i));
	TagRecord(r.data(), f);
	return r;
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
	struct Save { uint64_t state; uint32_t gen, cs; };
	Session* s = nullptr;
	int port = 0;
	uint32_t delay = 2;
	uint64_t state = 0x5EED;
	std::map<uint32_t, Save> saves;
	uint32_t genNext = 1;
	bool haveLive = false;
	bool endAtRunEnd = true;                           // 0190: false - the run stops as a closed Cemu's (no End, nothing more sent)
	FrameInput live;
	uint64_t corrections = 0, rerunFrames = 0, tokensBad = 0, inputsOk = 0, inputsBad = 0, predicted = 0;
	std::map<int, std::pair<uint64_t, bool>> runs;
	int desyncFrame = -99;
	std::mutex logMu;
	std::vector<std::string> logs;

	static uint32_t Cs(uint64_t st) { return (uint32_t)(st ^ (st >> 32)); }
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
			rerunFrames++;
			SaveNow(in.frame);
		}
		return true;
	}
	void Ran(const FrameInput& in)
	{
		const bool pred = InputPredicted(in.bytes.data(), in.frame, 2) || InputPredicted(in.bytes.data() + PAD_RECORD_SIZE, in.frame, 2);
		if (pred)
			predicted++;
		else
			(in.bytes == BothOf(in.frame, delay) ? inputsOk : inputsBad)++;
		state = StepBoth(state, in.bytes.data());
		runs[in.frame] = { state, !pred };
	}
	bool Final(int last)
	{
		uint64_t st = 0x5EED;
		for (int f = 0; f <= last; f++)
		{
			st = StepBoth(st, BothOf(f, delay).data());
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
	int Run(int n)
	{
		SaveNow(-1);
		int k = -1;
		for (; k < n - 1; k++)
		{
			const std::vector<uint8_t> in = RecordOf(port, k + 1 + (int)delay);
			haveLive = false;
			const Session::Result r = s->AtBoundary(k, in.data());
			if (r == Session::Result::Ended)
				break;
			if (r != Session::Result::Live || !haveLive || live.frame != k + 1)
			{
				CHECK(false);
				break;
			}
			Ran(live);
			SaveNow(k + 1);
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		}
		if (endAtRunEnd && s->Active())
			s->End("the test's match end", 300);
		return k + 1;
	}
};

static Config PeerConfig(Kind kind, std::shared_ptr<Mux> mux, const SimLink& sim)
{
	Config c;
	c.kind = kind;
	c.window = 6;
	c.inputSize = PAD_RECORD_SIZE;
	c.delay = 2;
	c.localPort = 1;                                   // never bound: the link goes over the mux
	c.peer = "the other player (iroh)";
	c.mux = std::move(mux);
	c.sim = sim;
	c.simSeed = kind == Kind::Host ? 11 : 22;
	c.barrierTimeoutMs = 20000;
	c.stallTimeoutMs = 5000;
	c.hello = std::string("proto=s4net2\nbuild=b1\nrpx=1234\nfiles=abcd\nrole=") + (kind == Kind::Host ? "host" : "join") + "\npad=" +
		(kind == Kind::Host ? "vpad0" : "kpad0") + "\n~delay=2\n" + std::string(1500, 'h').insert(0, "~pad1500=") + "\n";   // a hello in two fragments
	c.descriptor = "g=00112233\nf0=aa\nf1=bb\n";
	return c;
}

struct MatchSide
{
	MatchLink link;
	std::string hello;
};

// the match link's traffic while the battle runs: hellos, a set-up of 0x4B7 bytes (RB_F2_M_SIZE: two fragments), the stage, 50 more set-ups
static void MatchTraffic(MatchSide& h, MatchSide& g, std::atomic<bool>& ok)
{
	bool good = WaitFor([&] { return h.link.HelloAcked() && g.link.HelloAcked() && !h.link.PeerHello().empty() && !g.link.PeerHello().empty(); }, 15000);
	good = good && h.link.PeerHello() == g.hello && g.link.PeerHello() == h.hello;
	const uint32_t M = 0x400 + 1 + 0x28 + 0x1B + 8 * 0xC + 2 + 8 + 1 + 8;     // the probe's RB_F2_M_SIZE
	uint32_t seq = 0;
	std::vector<uint8_t> got;
	for (uint32_t i = 1; i <= 50 && good; i++)
	{
		const auto m = Pattern(M, i);
		good = h.link.Post('M', i, m) && h.link.Post('S', i, Pattern(12, 100 + i)) && g.link.Post('P', i, Pattern(0x86 + 0x60, 200 + i));
		good = good && WaitFor([&] { return h.link.Acked('M', i) && h.link.Acked('S', i) && g.link.Acked('P', i); }, 15000);
		good = good && g.link.Latest('M', seq, got) && seq == i && got == m && h.link.Latest('P', seq, got) && seq == i && got == Pattern(0x86 + 0x60, 200 + i);
	}
	ok = good;
}

struct PairResult
{
	bool started[2] = { false, false };
	int ran[2] = { 0, 0 };
	bool matchOk = false;
};

// a battle of n frames on both sides over the two muxes, the match link's traffic at the same time
static PairResult RunPair(std::shared_ptr<Mux> mh, std::shared_ptr<Mux> mg, const SimLink& sim, int n, PeerGame* g, Session* s, const char* what)
{
	PairResult r;
	MatchSide h, gs;
	h.hello = "f2=1\nrole=host\nmatch=pick\npatches=0101-x\n";
	gs.hello = "f2=1\nrole=join\nmatch=pick\npatches=0101-x\n";
	std::string err;
	CHECK(h.link.Open(mh, err) && gs.link.Open(mg, err));
	CHECK(h.link.IsOpen() && h.link.PeerAddr() == "the other player (iroh)" && h.link.PeerKnown());
	h.link.SetHello(h.hello);
	gs.link.SetHello(gs.hello);
	std::atomic<bool> mok{ false };
	std::thread mt([&] { MatchTraffic(h, gs, mok); });
	const Config c[2] = { PeerConfig(Kind::Host, mh, sim), PeerConfig(Kind::Join, mg, sim) };
	std::thread t[2];
	for (int p = 0; p < 2; p++)
	{
		g[p].s = &s[p];
		g[p].port = p;
		t[p] = std::thread([&, p] {
			if (p == 1)
				std::this_thread::sleep_for(std::chrono::milliseconds(300));
			r.started[p] = s[p].Start(c[p], &g[p]);
			if (r.started[p])
				r.ran[p] = g[p].Run(n);
		});
	}
	for (auto& x : t)
		x.join();
	mt.join();
	r.matchOk = mok;
	for (int p = 0; p < 2; p++)
	{
		CHECK(r.started[p] && r.ran[p] == n && !s[p].Active());
		CHECK(g[p].Final(n - 10));
		CHECK(g[p].inputsBad == 0 && g[p].tokensBad == 0 && g[p].desyncFrame == -99);
		CHECK(s[p].EndReason() == "the test's match end");
	}
	CHECK(r.matchOk);
	const Stats& a = s[0].GetStats();
	const Stats& b = s[1].GetStats();
	if (sim.On())
		CHECK(a.loads + b.loads > 0 && g[0].predicted + g[1].predicted > 0);
	printf("%s: %d frames on both sides, the same states, no desync; host: %llu loads re-running %llu frames, %llu frames on a prediction; guest: "
		"%llu loads re-running %llu frames, %llu on a prediction; agreed in %llu ms; the match link's 50 set-ups (0x4B7 bytes each, in two "
		"fragments), stages and picks all through at the same time\n", what, n, (unsigned long long)a.loads, (unsigned long long)a.rollingFrames,
		(unsigned long long)g[0].predicted, (unsigned long long)b.loads, (unsigned long long)b.rollingFrames, (unsigned long long)g[1].predicted,
		(unsigned long long)a.agreeMs);
	return r;
}

// 0171: a match link opened again on the mux (0164's RbRoomRelink at each Online press) with the SAME hello text gets it to the other side
// again (run 105: Open emptied the queue but kept the text, SetHello saw no change and queued nothing; the match never started)
// 0183: the With Friends room link (RoomLink on the mux's room channel 4) in memory: every message once, in order, through 20 % loss,
// 10 % repeats and 30 % reordering (fragmented ones too); the acknowledgements empty the queue; the other channels untouched; the link
// taken as dropped after 8 s of nothing, alive again when the other side answers; the other side's restart (a new epoch): said once,
// its earlier run's messages not delivered again, both directions from 1; a datagram of another kind or version counted as bad;
// 0185: the grown hello's largest size through loss
static void TestRoomLink()
{
	auto w = std::make_shared<MemWire>();
	auto ma = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mb = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
	auto a = std::make_unique<RoomLink>(ma, Mux::CH_ROOM, 0xA1), b = std::make_unique<RoomLink>(mb, Mux::CH_ROOM, 0xB1);
	CHECK(ma->Attached(Mux::CH_ROOM) && mb->Attached(Mux::CH_ROOM) && !ma->Attached(Mux::CH_MATCH));
	w->lossPct = 20;
	w->dupPct = 10;
	w->swapPct = 30;
	std::vector<std::vector<uint8_t>> sentA, sentB, gotA, gotB;
	uint64_t now = 1000;
	for (uint32_t i = 0; i < 300; i++)
	{
		sentA.push_back(Pattern(i % 25 == 0 ? 3000 + i : 10 + i % 200, i));
		sentB.push_back(Pattern(20 + i % 50, 9000 + i));
		CHECK(a->Send(sentA.back().data(), sentA.back().size()) && b->Send(sentB.back().data(), sentB.back().size()));
	}
	std::vector<uint8_t> d;
	for (int t = 0; t < 4000 && (gotA.size() < 300 || gotB.size() < 300 || a->Pending() || b->Pending()); t++)
	{
		now += 10;
		a->Tick(now);
		b->Tick(now);
		while (a->Recv(d))
			gotA.push_back(d);
		while (b->Recv(d))
			gotB.push_back(d);
	}
	CHECK(gotB == sentA && gotA == sentB && a->Pending() == 0 && b->Pending() == 0);
	const RoomLink::Stats sa = a->GetStats();
	CHECK(sa.sent == 300 && sa.resent > 0 && sa.acked == 300 && sa.received == 300 && b->GetStats().dups + b->GetStats().ahead > 0);
	CHECK(a->PeerSeen() && a->PeerAlive(now) && a->PeerEpoch() == 0xB1 && b->PeerEpoch() == 0xA1 && !a->PeerRestarted());
	CHECK(ma->Stats().received[Mux::CH_ROOM] > 0 && ma->Stats().received[Mux::CH_MATCH] == 0);
	// nothing for 8 s: not alive; the keep-alive back: alive
	w->lossPct = w->dupPct = w->swapPct = 0;
	CHECK(!a->PeerAlive(now + RoomLink::TIMEOUT_MS + 1));
	now += RoomLink::TIMEOUT_MS + 1;
	a->Tick(now);
	CHECK(!a->PeerAlive(now));
	b->Tick(now);
	a->Tick(now + 10);
	CHECK(a->PeerAlive(now + 10));
	now += 10;
	// the other side's restart: a's message to b's earlier run dropped, not delivered to the new run; the restart said once; both from 1
	CHECK(a->Send(Pattern(30, 1).data(), 30));
	b.reset();
	w->q[1].clear();
	b = std::make_unique<RoomLink>(mb, Mux::CH_ROOM, 0xB2);
	CHECK(b->Send(Pattern(31, 2).data(), 31));
	for (int t = 0; t < 50; t++)
	{
		now += 10;
		b->Tick(now);
		a->Tick(now);
	}
	CHECK(a->PeerRestarted() && !a->PeerRestarted() && a->PeerEpoch() == 0xB2 && a->GetStats().restarts == 1 && a->GetStats().dropped == 1);
	CHECK(a->Recv(d) && d == Pattern(31, 2) && !a->Recv(d) && !b->Recv(d));
	CHECK(a->Send(Pattern(32, 3).data(), 32));
	for (int t = 0; t < 20; t++)
	{
		now += 10;
		a->Tick(now);
		b->Tick(now);
	}
	CHECK(b->Recv(d) && d == Pattern(32, 3) && a->Pending() == 0);
	// 0185: the With Friends hello grew (its tail: the game's presence, 0x2C bytes, and the greeting, 40 UTF-16 units): its largest,
	// 237 + 133 = 370 bytes, one datagram's worth, whole and in order through loss, one after the other as the hello is sent again
	w->lossPct = 30;
	const size_t hello185 = (1 + 4 + 1 + 4 + 1 + 64 + 1 + 0x60 + 1 + 64) + (1 + 1 + 0x2C + 1 + 1 + 4 + 1 + 2 * 40);
	CHECK(hello185 == 370);
	for (uint32_t i = 0; i < 5; i++)
		CHECK(a->Send(Pattern(hello185, 0x185 + i).data(), hello185));
	std::vector<std::vector<uint8_t>> hellos;
	for (int t = 0; t < 2000 && (hellos.size() < 5 || a->Pending()); t++)
	{
		now += 10;
		a->Tick(now);
		b->Tick(now);
		while (b->Recv(d))
			hellos.push_back(d);
	}
	CHECK(hellos.size() == 5 && a->Pending() == 0);
	for (uint32_t i = 0; i < hellos.size(); i++)
		CHECK(hellos[i] == Pattern(hello185, 0x185 + i));
	w->lossPct = 0;
	// not the link's: counted as bad, nothing delivered
	const uint8_t junk[] = { 'S', '4', 'R', 'L', 9, 'D', 1, 0, 0, 0, 1, 0, 0, 0, 7 };
	CHECK(ma->Send(Mux::CH_ROOM, junk, sizeof(junk)));
	b->Tick(now + 10);
	CHECK(b->GetStats().bad == 1 && !b->Recv(d));
	// 0189: the unreliable datagrams (the room's timed pings): sent at once (no queue, no resend), the other side's kept in arrival order
	// with the time each was taken, the reliable messages beside them untouched; at most DATAGRAMS_MAX kept (the oldest dropped); too big
	// refused
	{
		const uint64_t sent0 = a->GetStats().sent;
		const uint64_t t0 = (uint64_t)std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
		for (uint32_t i = 0; i < 3; i++)
			CHECK(a->SendDatagram(Pattern(13 + i, 0x189 + i).data(), 13 + i));
		CHECK(a->Send(Pattern(40, 0x1890).data(), 40));
		CHECK(a->GetStats().uSent == 3 && a->GetStats().sent == sent0 && a->Pending() == 1);   // (the datagrams out at once; the message at the tick)
		uint64_t taken = 0;
		CHECK(!b->RecvDatagram(d, taken));
		now += 10;
		a->Tick(now);
		CHECK(a->GetStats().sent == sent0 + 1);
		b->Tick(now);
		for (uint32_t i = 0; i < 3; i++)
			CHECK(b->RecvDatagram(d, taken) && d == Pattern(13 + i, 0x189 + i) && taken >= t0);
		CHECK(!b->RecvDatagram(d, taken) && b->Recv(d) && d == Pattern(40, 0x1890) && !b->Recv(d) && b->GetStats().uReceived == 3);
		now += 10;
		b->Tick(now);
		a->Tick(now);
		CHECK(a->Pending() == 0 && !a->RecvDatagram(d, taken));
		for (uint32_t i = 0; i < RoomLink::DATAGRAMS_MAX + 5; i++)
			CHECK(a->SendDatagram(Pattern(8, i).data(), 8));
		now += 20;
		b->Tick(now);
		size_t n = 0;
		bool firstIs5 = false;
		while (b->RecvDatagram(d, taken))
		{
			if (n == 0)
				firstIs5 = d == Pattern(8, 5);
			n++;
		}
		CHECK(n == RoomLink::DATAGRAMS_MAX && firstIs5 && b->GetStats().uDropped == 5);
		const std::vector<uint8_t> big(70000, 1);
		CHECK(!a->SendDatagram(big.data(), big.size()) && a->GetStats().uDropped == 1);
		CHECK(b->PeerAlive(now) && !b->PeerRestarted());
	}
	// the link gone: its channel detached
	b.reset();
	CHECK(!mb->Attached(Mux::CH_ROOM));
	printf("0183: the room link: 300 messages each way whole and in order through loss, repeats and reordering (%llu sent again), the "
		"queue emptied by the acknowledgements; dropped after 8 s, alive again; the other side's restart said once (its earlier run's "
		"message dropped, both from 1); a datagram of another version bad; 0185: the largest hello (370 bytes) whole through 30 %% loss; 0189: "
		"its unreliable datagrams at once, in order beside the reliable messages, with their times, at most 256 kept\n",
		(unsigned long long)sa.resent);
}

static void TestRelinkHello()
{
	auto w = std::make_shared<MemWire>();
	auto ma = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mb = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
	const std::string ha = "f2=1\nrole=host\nmatch=pick\npatches=0101-x\n", hb = "f2=1\nrole=join\nmatch=pick\npatches=0101-x\n";
	MatchLink a, b;
	std::string err;
	for (int round = 0; round < 3; round++)
	{
		CHECK(a.Open(ma, err) && b.Open(mb, err));
		CHECK(a.PeerHello().empty() && b.PeerHello().empty() && !a.HelloAcked() && !b.HelloAcked());
		a.SetHello(ha);
		b.SetHello(hb);
		const bool ok = WaitFor([&] { return a.HelloAcked() && b.HelloAcked() && a.PeerHello() == hb && b.PeerHello() == ha; }, 10000);
		CHECK(ok);
		// and the link's other messages after it, as the select's picks
		CHECK(a.Post('P', 1, Pattern(40, 7 + round)));
		std::vector<uint8_t> got;
		uint32_t seq = 0;
		CHECK(WaitFor([&] { return b.Latest('P', seq, got) && seq == 1 && got == Pattern(40, 7 + round); }, 10000));
	}
	a.Close();
	b.Close();
	printf("0171: the match link opened again three times with the same hellos: each time both hellos through and acknowledged, a pick after\n");
}

static void TestPairMemory()
{
	auto w = std::make_shared<MemWire>();
	w->lossPct = 2;
	w->swapPct = 5;
	auto mh = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mg = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
	PeerGame g[2];
	Session s[2];
	SimLink none;
	RunPair(mh, mg, none, 500, g, s, "in-memory pipe (2 % lost, 5 % reordered)");
	for (int p = 0; p < 2; p++)
	{
		bool agreed = false, transport = false;
		for (auto& l : g[p].logs)
		{
			agreed = agreed || l.find("agreed with the other side (the other player (iroh))") != std::string::npos;
			transport = transport || l.find("0162: the link: iroh, in memory") != std::string::npos;
		}
		CHECK(agreed && transport);
	}
	CHECK(w->tooBig == 0 && w->maxSeen <= WIRE_MAX && mh->Stats().fragmented > 0 && mg->Stats().fragmented > 0);
	CHECK(!mh->Attached(Mux::CH_BATTLE) && !mh->Attached(Mux::CH_MATCH));    // the links closed: their channels detached
}

// 0190: the room's rematch on one link: three matches in a row on the same two muxes (the room link up all through: its messages in order
// between the matches, alive after them), each a new session on CH_BATTLE (none left attached after its end); then a match whose guest
// stops mid-match as a closed Cemu (no End, nothing more sent): the host stalls for its inputs, and its session asked to end
// (Session::Abort, as the room link's loss asks it) ends at once instead of after its 5 s stall
static void TestRematch0190()
{
	auto w = std::make_shared<MemWire>();
	w->lossPct = 2;
	w->swapPct = 5;
	auto mh = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mg = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
	auto ra = std::make_unique<RoomLink>(mh, Mux::CH_ROOM, 0xA190), rb = std::make_unique<RoomLink>(mg, Mux::CH_ROOM, 0xB190);
	uint64_t now = 1000;
	auto roomSay = [&](uint32_t i) {
		const std::vector<uint8_t> m = Pattern(40, 0x190 + i);
		if (!ra->Send(m.data(), m.size()))
			return false;
		std::vector<uint8_t> d;
		for (int t = 0; t < 400; t++)
		{
			now += 10;
			ra->Tick(now);
			rb->Tick(now);
			while (rb->Recv(d))
				if (d == m)
					return true;
		}
		return false;
	};
	for (int m = 0; m < 3; m++)
	{
		CHECK(roomSay((uint32_t)m));
		PeerGame g[2];
		Session s[2];
		SimLink none;
		char what[96];
		snprintf(what, sizeof what, "0190: the room's match %d on one link (in memory, 2 %% lost, 5 %% reordered)", m + 1);
		RunPair(mh, mg, none, 300, g, s, what);
		CHECK(!mh->Attached(Mux::CH_BATTLE) && !mg->Attached(Mux::CH_BATTLE) && mh->Attached(Mux::CH_ROOM) && mg->Attached(Mux::CH_ROOM));
	}
	CHECK(roomSay(3) && rb->PeerAlive(now) && ra->PeerAlive(now) && ra->PeerEpoch() == 0xB190 && !ra->PeerRestarted());
	// the leave mid-match
	{
		w->lossPct = w->swapPct = 0;
		PeerGame g[2];
		Session s[2];
		SimLink none;
		const Config c[2] = { PeerConfig(Kind::Host, mh, none), PeerConfig(Kind::Join, mg, none) };
		g[1].endAtRunEnd = false;
		bool started[2] = { false, false };
		int ran[2] = { 0, 0 };
		std::thread t[2];
		const int frames[2] = { 3000, 100 };
		for (int p = 0; p < 2; p++)
		{
			g[p].s = &s[p];
			g[p].port = p;
			t[p] = std::thread([&, p] {
				started[p] = s[p].Start(c[p], &g[p]);
				if (started[p])
					ran[p] = g[p].Run(frames[p]);
			});
		}
		t[1].join();
		std::this_thread::sleep_for(std::chrono::milliseconds(300));   // (the host stalls for the guest's inputs)
		const auto t0 = std::chrono::steady_clock::now();
		s[0].Abort("the other PC left the room mid-match (the test)");
		CHECK(s[0].AbortAsked());
		t[0].join();
		const long long ms = (long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
		CHECK(started[0] && started[1] && ran[1] == 100 && ran[0] > 90 && ran[0] < 200 && !s[0].Active());
		CHECK(ms < 1000 && s[0].EndReason() == "the other PC left the room mid-match (the test)");
		CHECK(g[0].desyncFrame == -99 && g[0].inputsBad == 0 && g[0].tokensBad == 0);
		printf("0190: the guest stopped at frame %d as a closed Cemu: the host's session ended %lld ms after its Abort (its stall timeout %u ms), "
			"at frame %d, no desync\n", ran[1], ms, (unsigned)c[0].stallTimeoutMs, ran[0]);
		s[1].End("the test's clean-up");
		Session s2;                                    // (a new session: no Abort asked)
		CHECK(!s2.AbortAsked());
	}
	CHECK(!mh->Attached(Mux::CH_BATTLE) && !mg->Attached(Mux::CH_BATTLE));
}

// 0232 (the user, 2026-12-18: "When a player disconnects from a lobby or closes the game when connected to a host, the host's game freezes
// indefinitely until closed with Task Manager"): the other side gone while this side waits for it. Two sessions over the in-memory pipe;
// one side stops as a crashed / closed Cemu (its datagrams no longer arrive: no goodbye) or its connection closes (iroh's own word):
// - mid-handshake (the agreement): heard, then silent: the host's Start ends after peerGoneMs (not the barrier's); closed: at once; the
//   guest whose host is gone (the host's link closed: silent) ends the same way (symmetric); without the fix (peerGoneMs 0) the host
//   still waits at the test's timeout (the barrier's 60 s here, 600 s in Cemu): the hang
// - after the agreement, at GekkoNet's start (the frame-0 barrier): the guest agreed and never came to its first frame: the host ends
// - mid-match: the guest's connection closes: the host ends at once (not after GekkoNet's 5 s); silent (no close): GekkoNet's 5 s as before
// - a guest that starts late (longer than peerGoneMs: nothing heard from it yet): no false end, the battle as always
// - 0231's linger on the frames: the PC that ended closes during it: its linger ends on time, the other side at once
// - the match link (the results' and the copy's waits, the probe's RbF2Wait): PeerClosed when the pipe closes, never before
static void PgCut(MemWire& w, int side, int64_t after)
{
	std::lock_guard<std::mutex> l(w.mu);
	w.cutAfter[side] = after;
}
static bool PgLogged(PeerGame& g, const std::string& what)
{
	std::lock_guard<std::mutex> l(g.logMu);
	for (auto& x : g.logs)
		if (x.find(what) != std::string::npos)
			return true;
	return false;
}
static std::string PgLine(PeerGame& g, const char* what)
{
	std::lock_guard<std::mutex> l(g.logMu);
	for (auto& x : g.logs)
		if (x.find(what) != std::string::npos)
			return x;
	return "(none)";
}
static long long PgMs(std::chrono::steady_clock::time_point t0)
{
	return (long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
}
struct PgPair
{
	std::shared_ptr<MemWire> w = std::make_shared<MemWire>();
	std::shared_ptr<Mux> mh = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mg = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
	PeerGame g[2];
	Session s[2];
	Config c[2];
	std::thread t[2];
	std::atomic<bool> done[2] = { false, false };
	std::atomic<int> ran[2] = { -1, -1 };              // -1: not started (Start false)
	std::atomic<long long> endMs[2] = { -1, -1 };      // from t0
	std::chrono::steady_clock::time_point t0 = std::chrono::steady_clock::now();
	PgPair(uint32_t goneMs, uint32_t barrierMs = 60000, const SimLink& sim = SimLink())
	{
		c[0] = PeerConfig(Kind::Host, mh, sim);
		c[1] = PeerConfig(Kind::Join, mg, sim);
		for (int p = 0; p < 2; p++)
		{
			c[p].peerGoneMs = goneMs;
			c[p].barrierTimeoutMs = barrierMs;
			g[p].s = &s[p];
			g[p].port = p;
		}
	}
	// side p: Start after startDelayMs, then frames (0: Start only, the game never at its first frame: its thread stops there)
	void Go(int p, int frames, int startDelayMs = 0)
	{
		t[p] = std::thread([this, p, frames, startDelayMs] {
			if (startDelayMs)
				std::this_thread::sleep_for(std::chrono::milliseconds(startDelayMs));
			const bool st = s[p].Start(c[p], &g[p]);
			if (st && frames)
				ran[p] = g[p].Run(frames);
			else if (st)
				ran[p] = 0;
			endMs[p] = PgMs(t0);
			done[p] = true;
		});
	}
	bool Wait(int p, int ms) { return WaitFor([&] { return done[p].load(); }, ms); }
	void Finish()
	{
		for (int p = 0; p < 2; p++)
		{
			if (!done[p])
				s[p].Abort("the test's clean-up");
			if (t[p].joinable())
				t[p].join();
			if (s[p].Active())
				s[p].End("the test's clean-up");
		}
	}
	~PgPair() { Finish(); }
};
static void TestPeerGone0232()
{
	const uint32_t G = 3000;                           // (the tests' peerGoneMs; Cemu's default 8000)
	std::vector<std::string> fails;
	// A. mid-handshake: the host's datagrams lost (no agreement can come), the guest's arrive (its hellos resent: alive); then the guest
	// stops (a crash: nothing more from it): the host's wait ends G after its last datagram, not at the barrier's 60 s. A2: the same the
	// other way round (the host stops): the guest's wait ends
	for (int side = 0; side < 2; side++)
	{
		PgPair p(G);
		PgCut(*p.w, side, 0);
		p.Go(0, 100);
		p.Go(1, 100, 200);
		std::this_thread::sleep_for(std::chrono::milliseconds(1000));
		CHECK(!p.done[0] && !p.done[1]);
		const auto tc = std::chrono::steady_clock::now();
		PgCut(*p.w, 1 - side, 0);
		const int w = side;                            // (the side whose wait ends: the one whose own datagrams were lost first)
		CHECK(p.Wait(w, (int)G + 3000));
		const long long ms = PgMs(tc);
		CHECK(p.ran[w] == 0 && !p.s[w].Active() && !p.s[w].Started() && p.s[w].GetStats().peerGone == 1);
		CHECK(ms >= (long long)G - 400 && ms < (long long)G + 1500);   // (its hellos resent every 100 ms: the last one up to then before the cut)
		CHECK(p.s[w].EndReason().find("0232: the other side is gone (nothing at all from it for ") != std::string::npos &&
			p.s[w].EndReason().find(" ms (CEMU_SMASH4_NET_PEER_GONE_MS 3000), while this side waited for the agreement (the hellos and the match))") !=
			std::string::npos);
		CHECK(PgLogged(p.g[w], "[net] 0232: the other side is GONE: nothing at all from it for ") && PgLogged(p.g[w], ", while this side waited "
			"for the agreement (the hellos and the match) (") && PgLogged(p.g[w], " ms into the wait): the session ends now (not after the barrier's "
			"60 s); this PC carries on as after any session's end"));
		if (!p.s[w].EndReason().empty() && p.s[w].GetStats().peerGone != 1)
			printf("  ended: %s\n", p.s[w].EndReason().c_str());
		printf("0232 A%s: the %s stopped mid-handshake: the %s's session ended %lld ms after its last datagram: %s\n", side ? "2" : "",
			side ? "host" : "guest", side ? "guest" : "host", ms, PgLine(p.g[w], "[net] 0232").c_str());
	}
	// A without the fix (CEMU_SMASH4_NET_PEER_GONE_MS=off: 0101 - 0231's): the host still waits at the test's timeout (G + 3 s)
	{
		PgPair p(0);
		PgCut(*p.w, 0, 0);
		p.Go(0, 100);
		p.Go(1, 100, 200);
		std::this_thread::sleep_for(std::chrono::milliseconds(1000));
		PgCut(*p.w, 1, 0);
		if (!p.Wait(0, (int)G + 3000))
		{
			char t[200];
			snprintf(t, sizeof t, "the host's wait for a guest gone mid-handshake ends (still waiting %u ms after its last datagram: the "
				"barrier's 60 s here, CEMU_SMASH4_NET_WAIT's 600 s in Cemu)", G + 3000);
			fails.push_back(t);
		}
		CHECK(!p.done[0] && p.s[0].GetStats().peerGone == 0);
		const auto ta = std::chrono::steady_clock::now();
		p.s[0].Abort("the test's timeout");
		p.s[1].Abort("the test's timeout");
		CHECK(p.Wait(0, 2000) && p.Wait(1, 2000) && PgMs(ta) < 2000);
	}
	// B. mid-handshake, the connection closes (iroh's word): both sides at once
	{
		PgPair p(G);
		PgCut(*p.w, 0, 0);
		p.Go(0, 100);
		p.Go(1, 100, 200);
		std::this_thread::sleep_for(std::chrono::milliseconds(700));
		const auto tc = std::chrono::steady_clock::now();
		{
			std::lock_guard<std::mutex> l(p.w->mu);
			p.w->closed = true;
		}
		CHECK(p.Wait(0, 2000) && p.Wait(1, 2000) && PgMs(tc) < 1000);
		for (int q = 0; q < 2; q++)
		{
			CHECK(p.ran[q] == 0 && p.s[q].EndReason() == "0232: the other side is gone (its connection closed, while this side waited for the "
				"agreement (the hellos and the match))");
			if (p.s[q].GetStats().peerGone != 1)
				printf("  side %d ended: %s\n", q, p.s[q].EndReason().c_str());
		}
		printf("0232 B: the connection closed mid-handshake: both sessions ended within %lld ms: %s\n", PgMs(tc), PgLine(p.g[0], "[net] 0232").c_str());
	}
	// C. agreed, then the guest stops before GekkoNet's start (a crash at the battle's load; 150 ms of simulated latency each way keeps
	// GekkoNet's start well after the agreement): the host ends in its wait for the start
	{
		SimLink slow;
		slow.latencyMs = 150;
		PgPair p(G, 60000, slow);
		p.Go(0, 100);
		p.Go(1, 100, 200);
		CHECK(WaitFor([&] { return p.s[0].GetStats().agreeMs > 0 || p.done[0]; }, 5000));
		PgCut(*p.w, 1, 0);
		const auto tc = std::chrono::steady_clock::now();
		const bool startedThen = p.s[0].Started();
		CHECK(p.Wait(0, (int)G + 3000));
		const long long ms = PgMs(tc);
		CHECK(!startedThen && p.ran[0] == 0 && p.s[0].GetStats().peerGone == 1 && !p.s[0].Started() && ms < (long long)G + 1500);
		CHECK(p.s[0].EndReason().find("0232: the other side is gone (nothing at all from it for ") != std::string::npos &&
			(p.s[0].EndReason().find("while this side waited for GekkoNet's start (the frame-0 barrier))") != std::string::npos ||
			p.s[0].EndReason().find("while this side held the start (0145) for GekkoNet's start)") != std::string::npos));
		if (p.s[0].GetStats().peerGone != 1)
			printf("  ended: %s (started then %d)\n", p.s[0].EndReason().c_str(), (int)startedThen);
		printf("0232 C: agreed, then nothing from the guest: the host ended %lld ms after: %s\n", ms, PgLine(p.g[0], "[net] 0232").c_str());
	}
	// D. mid-match, the guest's connection closes: the host ends at once (GekkoNet's 5 s not waited for); E. silent, no close: GekkoNet's
	{
		for (int closeIt = 1; closeIt >= 0; closeIt--)
		{
			PgPair p(G);
			p.g[1].endAtRunEnd = false;
			p.Go(0, 3000);
			p.Go(1, 150, 200);
			CHECK(p.Wait(1, 10000) && p.ran[1] == 150);
			std::this_thread::sleep_for(std::chrono::milliseconds(200));
			const auto tc = std::chrono::steady_clock::now();
			{
				std::lock_guard<std::mutex> l(p.w->mu);
				if (closeIt)
					p.w->closed = true;
				else
					p.w->cutAfter[1] = 0;
			}
			CHECK(p.Wait(0, 8000));
			const long long ms = PgMs(tc);
			CHECK(p.ran[0] > 140 && p.ran[0] < 400 && p.g[0].desyncFrame == -99 && p.g[0].inputsBad == 0 && p.g[0].tokensBad == 0);
			if (closeIt)
			{
				CHECK(ms < 1000 && p.s[0].GetStats().peerGone == 1 && p.s[0].EndReason() == "0232: the other side is gone (its connection closed, "
					"while this side waited for the other side's input (a stall))");
				printf("0232 D: the guest's connection closed at frame %d: the host's session ended %lld ms after (GekkoNet's %u ms not waited "
					"for): %s\n", p.ran[1].load(), ms, (unsigned)p.c[0].stallTimeoutMs, PgLine(p.g[0], "[net] 0232").c_str());
			}
			else
			{
				CHECK(ms >= 4000 && ms < 7500 && p.s[0].GetStats().peerGone == 0);
				printf("0232 E: the guest silent at frame %d (no close): GekkoNet's own disconnect after %lld ms, as before: %s\n", p.ran[1].load(), ms,
					p.s[0].EndReason().c_str());
			}
		}
	}
	// F. a guest that starts 4 s after the host (longer than G: nothing heard from it yet, no end; the host's pings meanwhile): the battle as
	// always
	{
		PgPair p(G);
		p.Go(0, 300);
		p.Go(1, 300, 4000);
		CHECK(p.Wait(0, 30000) && p.Wait(1, 30000));
		CHECK(p.ran[0] == 300 && p.ran[1] == 300 && p.s[0].GetStats().peerGone == 0 && p.s[1].GetStats().peerGone == 0);
		CHECK(p.s[0].EndReason() == "the test's match end" && p.g[0].Final(290) && p.g[1].Final(290));
		CHECK(!PgLogged(p.g[0], "[net] 0232") && !PgLogged(p.g[1], "[net] 0232"));
		printf("0232 F: a guest 4 s late (the host's wait %lld ms): no end, 300 frames on both sides, the same states\n", p.endMs[0].load());
	}
	// H. (0231's linger on the frames) the host's match ends (its End lingers on its passes: Tick) and its PC closes right after: its linger
	// ends on time (its polls of a closed connection never wait), the guest (still playing) ends at once on the closed connection
	{
		PgPair p(G);
		p.c[0].lingerOnFrames = true;
		p.Go(0, 150);
		p.Go(1, 3000, 200);
		CHECK(p.Wait(0, 10000) && p.ran[0] == 150 && !p.s[0].Active());
		const auto tc = std::chrono::steady_clock::now();
		{
			std::lock_guard<std::mutex> l(p.w->mu);
			p.w->closed = true;
		}
		bool lingerDone = false;
		while (!lingerDone && PgMs(tc) < 3000)
		{
			lingerDone = p.s[0].Tick();
			std::this_thread::sleep_for(std::chrono::milliseconds(16));
		}
		const long long lingerMs = PgMs(tc);
		CHECK(lingerDone && lingerMs < 1000 && p.s[0].EndReason() == "the test's match end");
		CHECK(p.Wait(1, 2000) && PgMs(tc) < 1500 && p.ran[1] > 140 && p.ran[1] < 400 && p.s[1].GetStats().peerGone == 1);
		CHECK(p.s[1].EndReason() == "0232: the other side is gone (its connection closed, while this side waited for the other side's input (a stall))");
		printf("0232 H: the host's PC closed in its match end's linger (0231): its linger done %lld ms after, the guest's session ended at frame "
			"%d: %s\n", lingerMs, p.ran[1].load(), PgLine(p.g[1], "[net] 0232").c_str());
	}
	// G. the match link (the copy's and the results' waits): PeerClosed only once its pipe closed
	{
		auto w = std::make_shared<MemWire>();
		auto mh = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 0)), mg = std::make_shared<Mux>(std::make_shared<MemPipe>(w, 1));
		MatchLink a, b;
		std::string err;
		CHECK(a.Open(mh, err) && b.Open(mg, err));
		a.SetHello("f2=1\nrole=host\n");
		b.SetHello("f2=1\nrole=join\n");
		CHECK(WaitFor([&] { return a.HelloAcked() && b.HelloAcked(); }, 5000));
		CHECK(!a.PeerClosed() && !b.PeerClosed());
		{
			std::lock_guard<std::mutex> l(w->mu);
			w->closed = true;
		}
		CHECK(a.PeerClosed() && b.PeerClosed());
		MatchLink u;                                   // (over UDP: never)
		CHECK(!u.PeerClosed());
	}
	CHECK(fails.size() == 1);
	std::string failText;
	for (const std::string& f : fails)
		failText += (failText.empty() ? "" : "; ") + f;
	printf("0232: the other side gone while this side waits: mid-handshake (silent: after %u ms; closed: at once; the other side too), at "
		"GekkoNet's start, mid-match (closed: at once; silent: GekkoNet's 5 s), a PC closed in 0231's linger (both sides end on time), a late side never taken as gone, the match link's "
		"closed pipe; without the fix these fail: %s\n", G, failText.c_str());
}

// ---- real iroh: two rooms in this process through the local relay ----
static std::mutex s_noteMu;
static std::vector<std::string> s_notes;

static std::shared_ptr<IrohRoom> MakeRoom(bool host, const std::string& relay, bool forceRelay, const char* who)
{
	IrohRoom::Options o;
	o.host = host;
	o.relayUrl = relay;
	o.discovery = false;
	o.portmap = false;
	o.forceRelay = forceRelay;
	const std::string tag = who;
	return std::make_shared<IrohRoom>(o, [tag](const std::string& line, const std::string& screen) {
		std::lock_guard<std::mutex> l(s_noteMu);
		s_notes.push_back(tag + ": " + line + (screen.empty() ? std::string() : " | on screen: " + screen));
	});
}

static bool Connect(std::shared_ptr<IrohRoom>& host, std::shared_ptr<IrohRoom>& guest, std::string& code)
{
	std::string err;
	CHECK(host->Start(err) && err.empty());
	CHECK(guest->Start(err) && err.empty());
	CHECK(guest->View().state == RoomState::NeedCode && guest->View().showSeq == 1 && guest->View().canRestart);
	CHECK(host->View().showSeq == 1);
	const bool open = WaitFor([&] { return host->View().state == RoomState::Waiting && !host->View().code.empty(); }, 30000);
	CHECK(open);
	if (!open)
		return false;
	code = host->View().code;
	CHECK(code.size() == 71 && IrohRoom::CheckCode(code).empty());
	std::string typo = code;
	typo[3] = typo[3] == 'X' ? 'Y' : 'X';
	CHECK(!IrohRoom::CheckCode(typo).empty());
	std::string why;
	CHECK(!guest->Join(typo, why) && !why.empty());
	CHECK(!host->Join(code, why));                     // the host doesn't join
	CHECK(guest->Join(code, why));
	const bool up = WaitFor([&] { return host->View().state == RoomState::Connected && guest->View().state == RoomState::Connected; }, 30000);
	CHECK(up);
	return up;
}

static void CheckNotes(const std::vector<std::string>& codes)
{
	std::lock_guard<std::mutex> l(s_noteMu);
	const std::regex ipv4("([0-9]{1,3}\\.){3}[0-9]{1,3}");
	uint32_t ip = 0, code = 0;
	for (auto& n : s_notes)
	{
		if (std::regex_search(n, ipv4))
		{
			ip++;
			printf("  an IPv4 address in: %s\n", n.c_str());
		}
		for (auto& c : codes)
		{
			std::string bare;
			for (char ch : c)
				if (ch != '-')
					bare += ch;
			if (n.find(c) != std::string::npos || n.find(bare) != std::string::npos || n.find(c.substr(0, 11)) != std::string::npos)
				code++;
		}
	}
	CHECK(ip == 0 && code == 0);
}

static void TestIroh(const std::string& relay)
{
	if (!IrohRoom::Available())
	{
		printf("FAIL: built without SMASH4_IROH\n");
		s_fail++;
		return;
	}
	printf("iroh: %s, the local relay\n", IrohRoom::Version().c_str());
	std::vector<std::string> codes;
	{
		auto host = MakeRoom(true, relay, false, "host");
		auto guest = MakeRoom(false, relay, false, "guest");
		std::string code;
		if (!Connect(host, guest, code))
			return;
		codes.push_back(code);
		auto mh = std::make_shared<Mux>(host), mg = std::make_shared<Mux>(guest);
		CHECK(host->Connected() && guest->Connected());
		const std::string path = host->PathText();
		printf("iroh: connected; the host's path: %s; the guest's: %s\n", path.c_str(), guest->PathText().c_str());
		CHECK(path.find("direct") != std::string::npos || path.find("relay") != std::string::npos);
		{
			PeerGame g[2];
			Session s[2];
			RunPair(mh, mg, SimLink(), 600, g, s, "iroh (local relay, no simulated link)");
		}
		{
			PeerGame g[2];
			Session s[2];
			SimLink sim;
			sim.latencyMs = 20;
			sim.jitterMs = 8;
			sim.lossPct = 3;
			RunPair(mh, mg, sim, 600, g, s, "iroh + the simulated link 20 ms +- 8, 3 % lost");
			for (int p = 0; p < 2; p++)
			{
				bool end = false;
				for (auto& l : g[p].logs)
					end = end || (l.find("0162: the link at the session's end: iroh, ") != std::string::npos && l.find("RTT") != std::string::npos);
				CHECK(end);
			}
		}
		for (auto* m : { mh.get(), mg.get() })
		{
			const MuxStats st = m->Stats();
			CHECK(st.maxWire <= WIRE_MAX && st.sendFailed == 0 && st.tooBig == 0 && st.fragmented > 0 && st.bad == 0);
			printf("  mux: battle %llu sent / %llu received, match %llu / %llu, %llu in fragments, the largest datagram %u bytes, refused by "
				"iroh %llu\n", (unsigned long long)st.sent[1], (unsigned long long)st.received[1], (unsigned long long)st.sent[2],
				(unsigned long long)st.received[2], (unsigned long long)st.fragmented, (unsigned)st.maxWire, (unsigned long long)st.sendFailed);
		}
		// the host closes: the guest's room says the connection ended, its window again, a new code possible
		const uint32_t seq = guest->View().showSeq;
		mh.reset();
		host.reset();
		CHECK(WaitFor([&] { return guest->View().state == RoomState::Lost || guest->View().state == RoomState::Failed; }, 15000));
		CHECK(guest->View().showSeq == seq + 1 && guest->View().canRestart);
		std::string why;
		CHECK(guest->Restart(why) && guest->View().state == RoomState::NeedCode);
	}
	{
		// the guest always on the relay (CEMU_SMASH4_NET_IROH_PATH=relay): the match link through it
		auto host = MakeRoom(true, relay, false, "host2");
		auto guest = MakeRoom(false, relay, true, "guest2");
		std::string code;
		if (!Connect(host, guest, code))
			return;
		codes.push_back(code);
		CHECK(guest->View().path == 1 && guest->PathText().find("relay") == 0);
		auto mh = std::make_shared<Mux>(host), mg = std::make_shared<Mux>(guest);
		MatchSide h, g;
		h.hello = "f2=1\nrole=host\n";
		g.hello = "f2=1\nrole=join\n";
		std::string err;
		CHECK(h.link.Open(mh, err) && g.link.Open(mg, err));
		h.link.SetHello(h.hello);
		g.link.SetHello(g.hello);
		std::atomic<bool> ok{ false };
		MatchTraffic(h, g, ok);
		CHECK(ok);
		printf("iroh, the guest relay only: %s; the match link's 50 set-ups through the relay\n", guest->PathText().c_str());
		// the host's new room: a new code; the old one no longer names it
		std::string why;
		CHECK(!host->Restart(why));                    // not while connected
		h.link.Close();
		g.link.Close();
	}
	CheckNotes(codes);
	{
		std::lock_guard<std::mutex> l(s_noteMu);
		bool open = false, conn = false, connecting = false;
		for (auto& n : s_notes)
		{
			open = open || n.find("host: [net] 0162: the room is open after") != std::string::npos;
			conn = conn || (n.find("guest: [net] 0162: connected to the other player") != std::string::npos && n.find("after the join") != std::string::npos &&
				n.find("RTT") != std::string::npos);
			connecting = connecting || n.find("guest2: [net] 0162: connecting to the host (the code names the relay set") != std::string::npos;
		}
		CHECK(open && conn && connecting);
		printf("iroh: the rooms' log lines (no IPv4 address, never the code):\n");
		for (auto& n : s_notes)
			printf("  %s\n", n.c_str());
	}
}

// ---- 0173: 3 - 4 players (docs/rollback-4p.md, stage 1) ----
// an in-memory net of PCs (PeerNet): each node's own code; a dial of another node's code makes a connection (a MemWire, lossy as the net
// says) on both nodes at once; a node closed takes its connections down
struct MemNet;
struct MemNode : PeerNet
{
	MemNet* net = nullptr;
	std::string code;
	int maxPeers = 3, hostPeer = -1;
	bool closed = false;
	std::vector<std::shared_ptr<MemPipe>> conns;
	int PeerCount() override;
	std::shared_ptr<Pipe> PeerPipe(int i) override;
	int Dial(const std::string& c, std::string& why) override;
	std::string OwnCode() override { return closed ? std::string() : code; }
	int HostPeer() override;
	bool PeerUp(int i) override
	{
		auto p = PeerPipe(i);
		return p && p->Connected();
	}
	void Close();
};
struct MemNet
{
	std::mutex mu;
	double lossPct = 0, swapPct = 0;
	uint32_t seed = 100;
	std::vector<std::unique_ptr<MemNode>> nodes;
	MemNode* Add(int maxPeers)
	{
		auto n = std::make_unique<MemNode>();
		n->net = this;
		n->maxPeers = maxPeers;
		n->code = "MEMCODE-" + std::to_string(nodes.size()) + "-QWERTY";
		nodes.push_back(std::move(n));
		return nodes.back().get();
	}
};
int MemNode::PeerCount()
{
	std::lock_guard<std::mutex> l(net->mu);
	return (int)conns.size();
}
std::shared_ptr<Pipe> MemNode::PeerPipe(int i)
{
	std::lock_guard<std::mutex> l(net->mu);
	return i >= 0 && i < (int)conns.size() ? conns[i] : nullptr;
}
int MemNode::HostPeer()
{
	std::lock_guard<std::mutex> l(net->mu);
	return hostPeer;
}
int MemNode::Dial(const std::string& c, std::string& why)
{
	std::lock_guard<std::mutex> l(net->mu);
	MemNode* other = nullptr;
	for (auto& n : net->nodes)
		if (n->code == c && !n->closed && n.get() != this)
			other = n.get();
	if (!other || closed)
	{
		why = "no room with that code";
		return -1;
	}
	if ((int)conns.size() >= maxPeers || (int)other->conns.size() >= other->maxPeers)
	{
		why = "every connection taken";
		return -1;
	}
	auto w = std::make_shared<MemWire>();
	w->lossPct = net->lossPct;
	w->swapPct = net->swapPct;
	w->rng.seed(net->seed++);
	conns.push_back(std::make_shared<MemPipe>(w, 0));
	other->conns.push_back(std::make_shared<MemPipe>(w, 1));
	return (int)conns.size() - 1;
}
void MemNode::Close()
{
	std::lock_guard<std::mutex> l(net->mu);
	closed = true;
	for (auto& p : conns)
	{
		std::lock_guard<std::mutex> lw(p->w->mu);
		p->w->closed = true;
	}
}

static std::vector<uint8_t> AllOf(int f, uint32_t delay, int n)
{
	std::vector<uint8_t> b((size_t)n * PAD_RECORD_SIZE, 0);
	if (f >= (int)delay)
		for (int p = 0; p < n; p++)
		{
			const auto r = RecordOf(p, f);
			memcpy(b.data() + p * PAD_RECORD_SIZE, r.data(), PAD_RECORD_SIZE);
		}
	return b;
}

// 0220: each player's own input delay (its records before it fillers)
static std::vector<uint8_t> AllOfD(int f, const std::vector<uint32_t>& delays, int n)
{
	std::vector<uint8_t> b((size_t)n * PAD_RECORD_SIZE, 0);
	for (int p = 0; p < n; p++)
		if (f >= (int)delays[p])
		{
			const auto r = RecordOf(p, f);
			memcpy(b.data() + p * PAD_RECORD_SIZE, r.data(), PAD_RECORD_SIZE);
		}
	return b;
}

static uint64_t StepAll(uint64_t st, const std::vector<uint8_t>& all)
{
	for (uint8_t b : all)
		st = st * 1099511628211ull ^ b;
	return Mix(st + 1);
}

// one PC's fake game of N players: its state folds every player's record each frame (PeerGame's, N ports)
struct MeshGame : Game
{
	static constexpr int F0 = 3;
	struct Save { uint64_t state; uint32_t gen, cs; };
	Session* s = nullptr;
	int port = 0, players = 3;
	uint32_t delay = 2;
	uint64_t state = 0x5EED;
	std::map<uint32_t, Save> saves;
	uint32_t genNext = 1;
	bool haveLive = false;
	FrameInput live;
	uint64_t corrections = 0, rerunFrames = 0, tokensBad = 0, inputsOk = 0, inputsBad = 0, predicted = 0;
	std::map<int, std::pair<uint64_t, bool>> runs;
	int desyncFrame = -99, desyncSlot = -1, leftSlot = -1, corruptFrom = -1;
	// 0220: each player's own delay (empty: `delay` for all), the delay this PC's hold picks (0: the configured one), the PC whose 'Z'
	// ended the match here, every frame's inputs as they last ran
	std::vector<uint32_t> delays;
	uint32_t holdDelay = 0;
	int endedBy = -1;
	std::map<int, std::vector<uint8_t>> ins;
	std::vector<uint32_t> Delays() const { return delays.empty() ? std::vector<uint32_t>((size_t)players, delay) : delays; }
	std::vector<std::string> hellos;
	std::mutex logMu;
	std::vector<std::string> logs;

	static uint32_t Cs(uint64_t st) { return (uint32_t)(st ^ (st >> 32)); }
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
			rerunFrames++;
			SaveNow(in.frame);
		}
		return true;
	}
	void Ran(const FrameInput& in)
	{
		const std::vector<uint32_t> d = Delays();
		bool pred = in.bytes.size() != (size_t)players * PAD_RECORD_SIZE;
		for (int p = 0; p < players && !pred; p++)
			if (p != leftSlot)
				pred = InputPredicted(in.bytes.data() + p * PAD_RECORD_SIZE, in.frame, d[p]);
		if (pred)
			predicted++;
		else if (leftSlot < 0)
			(in.bytes == AllOfD(in.frame, d, players) ? inputsOk : inputsBad)++;
		ins[in.frame] = in.bytes;
		state = StepAll(state, in.bytes);
		if (corruptFrom >= 0 && in.frame >= corruptFrom)
			state ^= 0x10000;                          // (a deliberate desync)
		runs[in.frame] = { state, !pred };
	}
	bool Final(int last)
	{
		uint64_t st = 0x5EED;
		const std::vector<uint32_t> d = Delays();
		for (int f = 0; f <= last; f++)
		{
			st = StepAll(st, AllOfD(f, d, players));
			auto it = runs.find(f);
			if (it == runs.end() || !it->second.second || it->second.first != st)
			{
				printf("player %d: frame %d %s\n", port + 1, f, it == runs.end() ? "not run" : !it->second.second ? "predicted" : "in another state");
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
	void DesyncWith(int f, uint32_t, uint32_t, int slot) override
	{
		desyncFrame = f;
		desyncSlot = slot;
	}
	void PlayerLeft(int slot, const std::string&) override { leftSlot = slot; }
	void MatchEnded(int slot, const std::string&) override { endedBy = slot; }
	uint32_t HoldDelay(float) override { return holdDelay; }
	void AgreedAll(const std::vector<std::string>& h) override { hellos = h; }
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
	// n frames, or until leaveAt (this player leaves: its session ends there)
	int Run(int n, int leaveAt = -1)
	{
		SaveNow(-1);
		int k = -1;
		for (; k < n - 1; k++)
		{
			if (k + 1 == leaveAt)
			{
				s->End("this player leaves the match");
				return k + 1;
			}
			const std::vector<uint8_t> in = RecordOf(port, k + 1 + (int)(delays.empty() ? delay : delays[port]));
			haveLive = false;
			Session::Result r = s->AtBoundary(k, in.data());
			// a correction without a live frame (one player's inputs came while another's are still awaited): its frames re-ran in Correct;
			// the boundary again (the probe's way after the batch)
			for (int again = 0; r == Session::Result::AfterBatch && again < 1000; again++)
			{
				batches++;
				r = s->AtBoundary(k, in.data());
			}
			if (r == Session::Result::Ended)
				break;
			if (r != Session::Result::Live || !haveLive || live.frame != k + 1)
			{
				CHECK(false);
				break;
			}
			Ran(live);
			SaveNow(k + 1);
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		}
		if (s->Active())
			s->End("the test's match end", 300);
		return k + 1;
	}
	uint64_t batches = 0;
};

static Config MeshConfig(int slot, const std::vector<std::shared_ptr<Mux>>& muxes, const SimLink& sim)
{
	Config c;
	c.kind = slot == 0 ? Kind::Host : Kind::Join;
	c.window = 6;
	c.inputSize = PAD_RECORD_SIZE;
	c.delay = 2;
	c.peerMuxes = muxes;
	c.localSlot = slot;
	c.sim = sim;
	c.simSeed = 11 + (uint32_t)slot * 11;
	c.barrierTimeoutMs = 20000;
	c.stallTimeoutMs = 3000;
	c.hello = "proto=s4net2\nbuild=b1\nrpx=1234\nfiles=abcd\nmesh=" + std::to_string(muxes.size()) + "\nslot=" + std::to_string(slot) +
		"\nrole=" + (slot == 0 ? "host" : "join") + "\npad=vpad" + std::to_string(slot) + "\n~delay=2\n" + std::string(1500, 'h').insert(0, "~pad1500=") + "\n";
	c.descriptor = "g=00112233\nf0=aa\nf1=bb\n";
	return c;
}

static std::mutex s_meshLogMu;
static std::vector<std::string> s_meshLog;

// a room of n PCs: the host's mesh, each guest joining in turn (its slot given before the next joins); the pumps' threads run until `stop`
struct MeshRoom
{
	std::vector<std::unique_ptr<Mesh>> meshes;
	std::vector<std::thread> pumps;
	std::atomic<bool> stop{ false };
	~MeshRoom()
	{
		stop = true;
		for (auto& t : pumps)
			t.join();
	}
	// muxOfFor (0237): PC i's Mesh::Options::muxOf (the run's own mux for a connection: remote 0's room link)
	void Open(const std::vector<PeerNet*>& nets, uint32_t players, const std::function<void(int)>& join,
		const std::function<std::function<std::shared_ptr<Mux>(int)>(int)>& muxOfFor = nullptr)
	{
		for (size_t i = 0; i < nets.size(); i++)
		{
			Mesh::Options o;
			o.host = i == 0;
			o.players = players;
			if (muxOfFor)
				o.muxOf = muxOfFor((int)i);
			const std::string tag = "pc" + std::to_string(i);
			meshes.push_back(std::make_unique<Mesh>(nets[i], o, [tag](const std::string& line) {
				std::lock_guard<std::mutex> l(s_meshLogMu);
				s_meshLog.push_back(tag + ": " + line);
			}));
		}
		for (size_t i = 0; i < nets.size(); i++)
			pumps.emplace_back([this, i] {
				while (!stop)
				{
					meshes[i]->Pump();
					std::this_thread::sleep_for(std::chrono::milliseconds(2));
				}
			});
		for (size_t i = 1; i < nets.size(); i++)
		{
			join((int)i);
			CHECK(WaitFor([&] { return meshes[i]->LocalSlot() == (int)i; }, 30000));
		}
	}
	bool Ready(int ms)
	{
		return WaitFor([&] {
			for (auto& m : meshes)
				if (!m->Ready())
					return false;
			return true;
		}, ms);
	}
};

// the match link of a room: every guest's hello and pick reach the host, the host's one set-up reaches every guest
static bool MeshMatch(MeshRoom& room, const char* what)
{
	const int n = (int)room.meshes.size();
	const std::string hh = "f2=1\nrole=host\nmatch=pick\npatches=0101-x\nstagekinds=0x96\nhooks=on\ncontrols=on\nslot=0\n";
	room.meshes[0]->Hub().SetHello(hh);
	std::vector<std::string> gh((size_t)n);
	bool ok = true;
	for (int i = 1; i < n; i++)
	{
		gh[i] = "f2=1\nrole=join\nmatch=pick\npatches=0101-x\nstagekinds=0x96\nhooks=on\ncontrols=on\nslot=" + std::to_string(i) + "\n";
		MatchLink* l = room.meshes[i]->ToHost();
		ok = ok && l;
		if (l)
			l->SetHello(gh[i]);
	}
	CHECK(ok);
	if (!ok)
		return false;
	MatchHub& hub = room.meshes[0]->Hub();
	ok = WaitFor([&] {
		for (int i = 1; i < n; i++)
		{
			MatchLink* g = hub.Of(i);
			if (!g || g->PeerHello() != gh[i] || room.meshes[i]->ToHost()->PeerHello() != hh)
				return false;
		}
		return true;
	}, 15000);
	CHECK(ok);
	CHECK(hub.HelloProblems(hh).empty() && hub.Slots().size() == (size_t)n - 1);
	// two guests both join (their slots differ): no refusal; the same slot twice: refused
	CHECK(MatchHelloCompare(gh[1], gh[2]).empty());
	if (!hub.HelloProblems(hh).empty() || !MatchHelloCompare(gh[1], gh[2]).empty())
		printf("  hellos: %s | %s\n", hub.HelloProblems(hh).c_str(), MatchHelloCompare(gh[1], gh[2]).c_str());
	CHECK(MatchHelloCompare(gh[1], gh[1]).find("both PCs are slot 1") != std::string::npos);
	// every guest's pick (0x86 + 0x60 bytes, as the probe's 'P'), then the host's one set-up to all (0x4B7 bytes: two fragments)
	for (int i = 1; i < n; i++)
		CHECK(room.meshes[i]->ToHost()->Post('P', 1, Pattern(0x86 + 0x60, 300 + i)));
	std::map<int, std::vector<uint8_t>> picks;
	ok = ok && WaitFor([&] { return hub.LatestAll('P', 1, picks); }, 15000);
	for (int i = 1; i < n; i++)
		ok = ok && picks.count(i) && picks[i] == Pattern(0x86 + 0x60, 300 + i);
	CHECK(ok);
	const uint32_t M = 0x400 + 1 + 0x28 + 0x1B + 8 * 0xC + 2 + 8 + 1 + 8;
	CHECK(hub.PostAll('M', 1, Pattern(M, 77)));
	ok = ok && WaitFor([&] { return hub.AllAcked('M', 1); }, 15000);
	for (int i = 1; i < n; i++)
	{
		uint32_t seq = 0;
		std::vector<uint8_t> got;
		ok = ok && room.meshes[i]->ToHost()->Latest('M', seq, got) && seq == 1 && got == Pattern(M, 77);
	}
	CHECK(ok);
	printf("%s: the match link: %d guests' hellos and picks at the host, its set-up (0x%X bytes) acknowledged by every guest\n", what, n - 1, M);
	return ok;
}

struct MeshResult
{
	std::vector<int> ran;
	std::vector<uint64_t> loads;
};

// a battle of `frames` frames on every PC of the room (each its own thread); leaveSlot leaves at leaveAt; corruptSlot desyncs from corruptFrom
static MeshResult RunMesh(MeshRoom& room, int frames, const SimLink& sim, std::vector<MeshGame>& g, std::vector<Session>& s, int leaveSlot = -1,
	int leaveAt = -1, int corruptSlot = -1, int corruptFrom = -1, LeaveMode leave = LeaveMode::Play, const std::function<void(int, Config&)>& tweak = nullptr)
{
	const int n = (int)room.meshes.size();
	MeshResult r;
	r.ran.assign((size_t)n, 0);
	r.loads.assign((size_t)n, 0);
	std::vector<std::thread> t;
	for (int p = 0; p < n; p++)
	{
		g[p].s = &s[p];
		g[p].port = p;
		g[p].players = n;
		g[p].corruptFrom = p == corruptSlot ? corruptFrom : -1;
		t.emplace_back([&, p] {
			std::this_thread::sleep_for(std::chrono::milliseconds(150 * p));
			Config c = MeshConfig(p, room.meshes[p]->Muxes(), sim);
			c.leave = leave;
			if (tweak)
				tweak(p, c);
			const bool started = s[p].Start(c, &g[p]);
			CHECK(started);
			if (started)
				r.ran[p] = g[p].Run(frames, p == leaveSlot ? leaveAt : -1);
		});
	}
	for (auto& x : t)
		x.join();
	for (int p = 0; p < n; p++)
		r.loads[p] = s[p].GetStats().loads;
	return r;
}

static void CheckMeshBattle(MeshRoom& room, std::vector<MeshGame>& g, std::vector<Session>& s, const MeshResult& r, int frames, const SimLink& sim,
	const char* what)
{
	const int n = (int)room.meshes.size();
	uint64_t loads = 0, pred = 0;
	for (int p = 0; p < n; p++)
	{
		CHECK(r.ran[p] == frames && !s[p].Active());
		CHECK(g[p].Final(frames - 10));
		CHECK(g[p].inputsBad == 0 && g[p].tokensBad == 0 && g[p].desyncFrame == -99 && g[p].inputsOk > 0);
		CHECK(s[p].EndReason() == "the test's match end");
		if (s[p].EndReason() != "the test's match end")
			printf("  player %d's session ended: %s\n", p + 1, s[p].EndReason().c_str());
		CHECK(g[p].hellos.size() == (size_t)n && s[p].Players() == (uint32_t)n && s[p].LocalSlot() == p);
		for (int q = 0; q < n && g[p].hellos.size() == (size_t)n; q++)
			CHECK(g[p].hellos[q].find("\nslot=" + std::to_string(q) + "\n") != std::string::npos);
		CHECK(g[p].Logged("0173: agreed with every other player"));
		loads += r.loads[p];
		pred += g[p].predicted;
		if (p > 0)
			CHECK(g[p].runs.size() >= (size_t)frames - 10 && g[p].runs.at(frames - 10).first == g[0].runs.at(frames - 10).first);
		// 0220: every frame's state (its checksum) the same on every PC; the frame advantage measured over every other player
		int same = 0;
		for (int f = 0; f <= frames - 10; f++)
			same += g[p].runs.count(f) && g[0].runs.count(f) && g[p].runs.at(f).first == g[0].runs.at(f).first;
		CHECK(same == frames - 9);
		float least = 0;
		int who = -1;
		const Stats& st = s[p].GetStats();
		CHECK(st.advSent > 0 && st.meshAheadSlot >= 0 && s[p].GetAdvantage().MinAhead(1u << p, least, &who) && who != p && std::fabs(least) < 8.f);
		for (int q = 0; q < n; q++)
			CHECK(q == p || s[p].GetAdvantage().r[q].samples > 0);
	}
	if (sim.On())
		CHECK(loads > 0 && pred > 0);
	printf("%s: %d players, %d frames on every PC, the same states, every player's inputs, no desync; %llu loads in all, %llu frames run on a "
		"prediction\n", what, n, frames, (unsigned long long)loads, (unsigned long long)pred);
}


static std::string MeshFmt(const char* f, int n)
{
	char b[200];
	snprintf(b, sizeof(b), f, n);
	return b;
}
static void MemJoin(MemNet& net, int i)
{
	std::string why;
	MemNode* nd = net.nodes[i].get();
	const int p = nd->Dial(net.nodes[0]->code, why);
	CHECK(p >= 0);
	std::lock_guard<std::mutex> l(net.mu);
	nd->hostPeer = p;
}

static void TestMeshMemory(int n)
{
	MemNet net;
	net.lossPct = 2;
	net.swapPct = 5;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < n; i++)
		nets.push_back(net.Add(3));
	const std::string what = MeshFmt("in memory, %d players (2 %% lost, 5 %% reordered)", n);
	MeshRoom room;
	room.Open(nets, (uint32_t)n, [&](int i) { MemJoin(net, i); });
	const bool ready = room.Ready(20000);
	CHECK(ready);
	if (!ready)
		return;
	for (int i = 0; i < n; i++)
	{
		CHECK(room.meshes[i]->LocalSlot() == i && room.meshes[i]->Players() == (uint32_t)n && room.meshes[i]->RoomId() == room.meshes[0]->RoomId());
		const auto mx = room.meshes[i]->Muxes();
		CHECK(mx.size() == (size_t)n);
		for (int j = 0; j < n && mx.size() == (size_t)n; j++)
			CHECK((j == i) == (mx[j] == nullptr));
	}
	if (n == 3)
	{
		// a fourth PC with the code: connected, but the room is full: no slot, no roster
		MemNode* extra = net.Add(3);
		Mesh::Options o;
		o.host = false;
		Mesh m(extra, o, nullptr);
		std::string why;
		const int p = extra->Dial(net.nodes[0]->code, why);
		CHECK(p >= 0);
		{
			std::lock_guard<std::mutex> l(net.mu);
			extra->hostPeer = p;
		}
		for (int i = 0; i < 150; i++)
		{
			m.Pump();
			std::this_thread::sleep_for(std::chrono::milliseconds(2));
		}
		CHECK(m.LocalSlot() == -1 && !m.Ready() && room.meshes[0]->Ready() && room.meshes[0]->Hub().Slots().size() == 2);
		extra->Close();
	}
	MeshMatch(room, what.c_str());
	{
		std::vector<MeshGame> g((size_t)n);
		std::vector<Session> s((size_t)n);
		const SimLink none;
		const MeshResult r = RunMesh(room, 500, none, g, s);
		CheckMeshBattle(room, g, s, r, 500, none, what.c_str());
		for (int p = 0; p < n; p++)
			CHECK(s[p].LinkOf(p) == nullptr && (n < 2 || s[p].LinkOf((p + 1) % n) == nullptr));   // (the links closed at the end)
	}
	{
		std::vector<MeshGame> g((size_t)n);
		std::vector<Session> s((size_t)n);
		SimLink sim;
		sim.latencyMs = 20;
		sim.jitterMs = 8;
		sim.lossPct = 3;
		const MeshResult r = RunMesh(room, 500, sim, g, s);
		CheckMeshBattle(room, g, s, r, 500, sim, (what + " + the simulated link 20 ms +- 8, 3 % lost").c_str());
	}
	for (int i = 0; i < n; i++)
		for (auto& m : room.meshes[i]->Muxes())
			if (m)
				CHECK(m->Stats().maxWire <= WIRE_MAX && m->Stats().tooBig == 0 && m->Stats().bad == 0);
}

// 0237: the With Friends room for 3 - 4 (Smash4RoomN.inl's shape, in memory): each PC's run's own mux (the room link's, "remote 0") is
// the mesh's for one connection (a guest's to the host; the host's first guest's), handed in by Mesh::Options::muxOf; every other
// connection the mesh's own mux. On every pair: a RoomLink on CH_ROOM both ways (the room's messages, in order through loss), the mesh's
// slots and links (LinkedSlots, PeerOfSlot, SlotMux) as the probe reads them, then a battle of n on Muxes() (the run's muxes in it)
static void TestMeshMuxOf0237(int n)
{
	MemNet net;
	net.lossPct = 2;
	net.swapPct = 5;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < n; i++)
		nets.push_back(net.Add(3));
	std::vector<std::shared_ptr<Mux>> run((size_t)n);   // each PC's run's mux (the room link's), made on its first connection
	std::vector<int> runPeer((size_t)n, -1);
	std::mutex runMu;
	auto muxOfFor = [&](int i) -> std::function<std::shared_ptr<Mux>(int)> {
		return [&, i](int peer) -> std::shared_ptr<Mux> {
			std::lock_guard<std::mutex> l(runMu);
			const bool host = i == 0;
			if (host ? runPeer[i] >= 0 : peer != nets[i]->HostPeer())
				return nullptr;                        // (the host's later guests, a guest's other guests: the mesh's own)
			runPeer[i] = peer;
			run[i] = std::make_shared<Mux>(nets[i]->PeerPipe(peer));
			return run[i];
		};
	};
	const std::string what = MeshFmt("0237: the room link's mux in the mesh, in memory, %d PCs (2 %% lost, 5 %% reordered)", n);
	MeshRoom room;
	room.Open(nets, (uint32_t)n, [&](int i) { MemJoin(net, i); }, muxOfFor);
	const bool ready = room.Ready(20000);
	CHECK(ready);
	if (!ready)
		return;
	// the slots as the probe reads them: every other slot linked; remote 0's the run's mux (the host: slot 1, its first guest)
	for (int i = 0; i < n; i++)
	{
		const auto ls = room.meshes[i]->LinkedSlots();
		CHECK(ls.size() == (size_t)n - 1);
		const auto mx = room.meshes[i]->Muxes();
		int runs = 0;
		for (int j : ls)
		{
			CHECK(j != i && room.meshes[i]->PeerOfSlot(j) >= 0 && room.meshes[i]->SlotMux(j) && room.meshes[i]->SlotMux(j) == mx[j]);
			runs += room.meshes[i]->SlotMux(j) == run[i];
		}
		CHECK(runs == 1 && run[i] && room.meshes[i]->SlotMux(i == 0 ? 1 : 0) == run[i]);
	}
	// a room link on every pair (each side's mux for the other's slot): the room's messages both ways, in order
	struct Pair { int a, b; std::unique_ptr<RoomLink> la, lb; };
	std::vector<Pair> pairs;
	for (int a = 0; a < n; a++)
		for (int b = a + 1; b < n; b++)
			pairs.push_back(Pair{ a, b, std::make_unique<RoomLink>(room.meshes[a]->SlotMux(b), Mux::CH_ROOM, 0x100 + a),
				std::make_unique<RoomLink>(room.meshes[b]->SlotMux(a), Mux::CH_ROOM, 0x200 + b) });
	const int msgs = 40;
	for (auto& pr : pairs)
		for (int k = 0; k < msgs; k++)
		{
			const auto da = Pattern(20 + k, 1000 * pr.a + 10 * pr.b + k), db = Pattern(30 + k, 2000 * pr.b + 10 * pr.a + k);
			CHECK(pr.la->Send(da.data(), da.size()) && pr.lb->Send(db.data(), db.size()));
		}
	std::vector<std::vector<int>> got(pairs.size(), std::vector<int>(2, 0));
	bool order = true;
	uint64_t now = 1000;
	const bool all = WaitFor([&] {
		now += 20;
		bool done = true;
		for (size_t q = 0; q < pairs.size(); q++)
		{
			auto& pr = pairs[q];
			pr.la->Tick(now);
			pr.lb->Tick(now);
			std::vector<uint8_t> d;
			while (pr.lb->Recv(d))
				order = order && d == Pattern(20 + got[q][1], 1000 * pr.a + 10 * pr.b + got[q][1]) && ++got[q][1];
			while (pr.la->Recv(d))
				order = order && d == Pattern(30 + got[q][0], 2000 * pr.b + 10 * pr.a + got[q][0]) && ++got[q][0];
			done = done && got[q][0] == msgs && got[q][1] == msgs;
		}
		return done;
	}, 20000);
	CHECK(all && order);
	for (auto& pr : pairs)
		CHECK(pr.la->PeerEpoch() == 0x200u + pr.b && pr.lb->PeerEpoch() == 0x100u + pr.a);
	printf("%s: %zu room links (one per pair of PCs, the run's mux on remote 0's), %d messages each way in order\n", what.c_str(), pairs.size(), msgs);
	{
		std::vector<MeshGame> g((size_t)n);
		std::vector<Session> s((size_t)n);
		const SimLink none;
		const MeshResult r = RunMesh(room, 400, none, g, s);
		CheckMeshBattle(room, g, s, r, 400, none, what.c_str());
	}
	pairs.clear();
	for (int i = 0; i < n; i++)
		for (auto& m : room.meshes[i]->Muxes())
			if (m)
				CHECK(m->Stats().maxWire <= WIRE_MAX && m->Stats().tooBig == 0 && m->Stats().bad == 0);
	room.stop = true;
}

// one player of three leaves mid-match: the other two play on (its input neutral), the same states, no desync
static void TestMeshLeave()
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < 3; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, 3, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g(3);
	std::vector<Session> s(3);
	const SimLink none;
	const MeshResult r = RunMesh(room, 700, none, g, s, 2, 200);
	CHECK(r.ran[2] == 200 && r.ran[0] == 700 && r.ran[1] == 700);
	if (!(r.ran[0] == 700 && r.ran[1] == 700))
		printf("  ran %d / %d / %d; ended: %s | %s; left %d %d\n", r.ran[0], r.ran[1], r.ran[2], s[0].EndReason().c_str(), s[1].EndReason().c_str(),
			g[0].leftSlot, g[1].leftSlot);
	if (!(r.ran[0] == 700 && r.ran[1] == 700))
		for (int p = 0; p < 2; p++)
			for (auto& l : g[p].logs)
				if (l.find("isconnect") != std::string::npos || l.find("claim") != std::string::npos || l.find("left") != std::string::npos ||
					l.find("missing") != std::string::npos || l.find("gap") != std::string::npos)
					printf("  player %d: %s\n", p + 1, l.substr(0, 300).c_str());
	for (int p = 0; p < 2; p++)
	{
		CHECK(s[p].EndReason() == "the test's match end" && g[p].leftSlot == 2 && s[p].LeftMask() == 4u && g[p].desyncFrame == -99);
		CHECK(g[p].Logged("0173: player 3 left") && g[p].inputsBad == 0 && g[p].tokensBad == 0);
	}
	// the two who stayed: the same state at every frame; before the leave, every player's inputs
	int same = 0;
	for (int f = 0; f <= 690; f++)
	{
		auto a = g[0].runs.find(f), b = g[1].runs.find(f);
		if (a != g[0].runs.end() && b != g[1].runs.end() && a->second.first == b->second.first)
			same++;
	}
	CHECK(same == 691);
	uint64_t st = 0x5EED;
	bool before = true;
	for (int f = 0; f < 150; f++)
	{
		st = StepAll(st, AllOf(f, 2, 3));
		before = before && g[0].runs.count(f) && g[0].runs[f].first == st;
	}
	CHECK(before);
	printf("0173: one of three players left at frame 200: the other two played on to frame 700 (its input neutral), the same states at every "
		"frame, no desync\n");
}

// 0237: a friend that comes with every slot taken waits and takes the first one free (the friends' room's spare iroh connection); one that
// comes in the same pump as a leaver's connection ends takes the leaver's slot (before: left alone for good, "came with the room full")
static void TestMeshSlotWait0237()
{
	MemNet net;
	std::vector<PeerNet*> nets;
	nets.push_back(net.Add(4));                        // the host: its players' connections and one spare (RrIrohPeers)
	for (int i = 1; i < 5; i++)
		nets.push_back(net.Add(5));                    // (the in-memory net counts closed connections too)
	size_t from;
	{
		std::lock_guard<std::mutex> l(s_meshLogMu);
		from = s_meshLog.size();                       // (this test's lines from here)
	}
	std::vector<std::unique_ptr<Mesh>> m;
	for (size_t i = 0; i < 4; i++)
	{
		Mesh::Options o;
		o.host = i == 0;
		o.players = 3;
		const std::string tag = "w" + std::to_string(i);
		m.push_back(std::make_unique<Mesh>(nets[i], o, [tag](const std::string& line) {
			std::lock_guard<std::mutex> l(s_meshLogMu);
			s_meshLog.push_back(tag + ": " + line);
		}));
	}
	std::vector<bool> pumped = { true, true, true, true };
	auto pumpUntil = [&](const std::function<bool()>& cond, int ms) {
		return WaitFor([&] {
			for (size_t i = 0; i < m.size(); i++)
				if (pumped[i])
					m[i]->Pump();
			return cond();
		}, ms);
	};
	auto logged = [&](const std::string& what) {
		std::lock_guard<std::mutex> l(s_meshLogMu);
		return (int)std::count_if(s_meshLog.begin() + (std::ptrdiff_t)from, s_meshLog.end(), [&](const std::string& x) {
			return x.find(what) != std::string::npos;
		});
	};
	// a room of three: the host, A (slot 1), B (slot 2)
	MemJoin(net, 1);
	CHECK(pumpUntil([&] { return m[1]->LocalSlot() == 1; }, 15000));
	MemJoin(net, 2);
	CHECK(pumpUntil([&] { return m[2]->LocalSlot() == 2; }, 15000));
	// C comes with the room full: it waits (said once), no slot
	MemJoin(net, 3);
	pumpUntil([] { return false; }, 300);
	CHECK(m[3]->LocalSlot() == -1 && m[0]->PeerOfSlot(1) == 0 && m[0]->PeerOfSlot(2) == 1);
	CHECK(logged("w0: [net] 0173: connection 2 came with the room full (3 players): it waits for a free slot") == 1);
	// B leaves: C takes its slot
	net.nodes[2]->Close();
	pumped[2] = false;
	CHECK(pumpUntil([&] { return m[3]->LocalSlot() == 2 && m[0]->PeerOfSlot(2) == 2; }, 15000));
	CHECK(logged("w0: [net] 0173: player 3's connection ended") == 1 && logged("w0: [net] 0173: player 3 joined (connection 2)") == 1);
	// C's connection ends and D's comes before the host's next pump: D takes the slot in that one pump
	m.push_back(nullptr);
	pumped.push_back(false);
	{
		Mesh::Options o;
		o.host = false;
		o.players = 3;
		m[4] = std::make_unique<Mesh>(nets[4], o, [](const std::string& line) {
			std::lock_guard<std::mutex> l(s_meshLogMu);
			s_meshLog.push_back("w4: " + line);
		});
	}
	net.nodes[3]->Close();
	pumped[3] = false;
	MemJoin(net, 4);
	m[0]->Pump();
	CHECK(m[0]->PeerOfSlot(2) == 3 && logged("w0: [net] 0173: player 3 joined (connection 3)") == 1);
	pumped[4] = true;
	CHECK(pumpUntil([&] { return m[4]->LocalSlot() == 2 && m[1]->LocalSlot() == 1 && m[0]->Ready() && m[1]->Ready() && m[4]->Ready(); },
		15000));                                       // (its roster sent although the slot's last one had the same bytes)
	CHECK(logged("came with the room full") == 1);
	printf("0237: a friend that came with the room full waited and took the slot its leaver freed; one that came in the leaver's own pump "
		"took its slot at once, its roster sent though its slot's last one had the same bytes\n");
}

// a desync between three players: the others name the player whose checksum differs
static void TestMeshDesync()
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < 3; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, 3, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g(3);
	std::vector<Session> s(3);
	const SimLink none;
	const MeshResult r = RunMesh(room, 900, none, g, s, -1, -1, 1, 300);
	for (int p : { 0, 2 })
	{
		CHECK(g[p].desyncSlot == 1 && g[p].desyncFrame >= 300 && r.ran[p] < 900);
		CHECK(s[p].EndReason().find("desync with player 2 at frame") != std::string::npos);
	}
	CHECK(g[1].desyncFrame >= 300 && (g[1].desyncSlot == 0 || g[1].desyncSlot == 2));
	printf("0173: a desync of player 2 of 3 (its state changed from frame 300): players 1 and 3 found it at frames %d / %d and named player 2 (%s)\n",
		g[0].desyncFrame, g[2].desyncFrame, s[0].EndReason().c_str());
}

// 0220 (the user: "a player who leaves mid-match: their fighter stands still for the rest of the match"): one player of 3 - 4 (the probe's
// port layout: port p is slot p, N records of PAD_RECORD_SIZE a frame) leaves; on every PC that stays its port's record is its real one up
// to one frame, the same frame on every PC, and neutral (the filler: the probe plays its pad at rest, the fighter stands still) from there
// to the end; every frame's state the same on those PCs, no desync
static void TestMeshLeaveStill(int n, int leaver, int leaveAt, int frames, const SimLink& sim)
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < n; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, (uint32_t)n, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g((size_t)n);
	std::vector<Session> s((size_t)n);
	const MeshResult r = RunMesh(room, frames, sim, g, s, leaver, leaveAt);
	int still = -1;
	bool agree = true, real = true, neutral = true;
	for (int p = 0; p < n; p++)
	{
		if (p == leaver)
		{
			CHECK(r.ran[p] == leaveAt);
			continue;
		}
		CHECK(r.ran[p] == frames && s[p].EndReason() == "the test's match end" && g[p].leftSlot == leaver && s[p].LeftMask() == (1u << leaver));
		CHECK(g[p].desyncFrame == -99 && g[p].tokensBad == 0 && g[p].inputsBad == 0 && g[p].endedBy == -1);
		if (s[p].EndReason() != "the test's match end")
			printf("  player %d's session ended: %s\n", p + 1, s[p].EndReason().c_str());
		// the first frame from which the leaver's record is the filler to the end
		const int last = frames - 10;
		int from = last + 1;
		for (int f = last; f >= 0; f--)
		{
			auto it = g[p].ins.find(f);
			if (it == g[p].ins.end() || it->second.size() != (size_t)n * PAD_RECORD_SIZE)
				break;
			const uint8_t* rec = it->second.data() + leaver * PAD_RECORD_SIZE;
			bool zero = true;
			for (uint32_t b = 0; b < PAD_RECORD_SIZE; b++)
				zero = zero && rec[b] == 0;
			if (!zero)
				break;
			from = f;
		}
		neutral = neutral && from <= last && from > (int)g[p].delay;
		for (int f = (int)g[p].delay; f < from && f <= last; f++)
		{
			auto it = g[p].ins.find(f);
			real = real && it != g[p].ins.end() && memcmp(it->second.data() + leaver * PAD_RECORD_SIZE, RecordOf(leaver, f).data(), PAD_RECORD_SIZE) == 0;
		}
		if (still < 0)
			still = from;
		agree = agree && from == still;
		for (int f = 0; f <= last; f++)
			agree = agree && g[p].runs.count(f) && g[(leaver == 0 ? 1 : 0)].runs.count(f) && g[p].runs.at(f).first == g[leaver == 0 ? 1 : 0].runs.at(f).first;
	}
	CHECK(neutral && real && agree && still >= leaveAt - 30 && still <= leaveAt + 30);
	printf("0220: %d players%s, player %d left at frame %d: on the %d PCs that stayed its records real to frame %d and neutral from %d to the end "
		"(its fighter stands still), the same frame and the same states on every PC, no desync\n", n, sim.On() ? " (the simulated link)" : "", leaver + 1,
		leaveAt, n - 1, still - 1, still);
}

// 0220: a desync found on one PC alone (Config::testDesyncAt: the others' checksums agree): its 'Z' ends the match on every PC (after the
// grace in which each could find it itself), each naming who found it, none taking that PC's leave for a player leaving (none plays on)
static void TestMeshDesyncAll(int n)
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < n; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, (uint32_t)n, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g((size_t)n);
	std::vector<Session> s((size_t)n);
	const SimLink none;
	const int at = 250, frames = 1500;
	const MeshResult r = RunMesh(room, frames, none, g, s, -1, -1, -1, -1, LeaveMode::Play, [&](int p, Config& c) { if (p == 1) c.testDesyncAt = at; });
	const std::string why = MeshFmt("player 2's PC found a desync with player 3 at frame %d: the match ends for everyone", at);
	int lo = frames, hi = 0;
	for (int p = 0; p < n; p++)
	{
		lo = (std::min)(lo, r.ran[p]);
		hi = (std::max)(hi, r.ran[p]);
		CHECK(r.ran[p] < frames && g[p].leftSlot == -1 && s[p].LeftMask() == 0);
		if (p == 1)
			CHECK(g[p].desyncSlot == 2 && s[p].EndReason().find("desync with player 3 at frame 250") != std::string::npos &&
				s[p].EndReason().find("the match ends for everyone") != std::string::npos);
		else
			CHECK(g[p].endedBy == 1 && s[p].EndReason() == why && s[p].EndedBy() == MeshFmt("1 %d 2", at) && g[p].desyncFrame == -99);
		if (p != 1 && s[p].EndReason() != why)
			printf("  player %d's session ended: %s\n", p + 1, s[p].EndReason().c_str());
	}
	CHECK(hi - lo < 400);                              // (500 ms of grace: the test's frames run at 2 ms and more)
	printf("0220: %d players, a desync found by player 2's PC alone at frame %d: the match ended on every PC (frames %d - %d), the others "
		"saying \"%s\"\n", n, at, lo, hi, why.c_str());
}

// 0220 (the user: "input delay is one per PC, the lowest for each"): the hold of 3 - 4 players, each PC's own delay (its HoldDelay: 2, 3,
// 4 ...): every PC plays with its own, every PC knows every PC's ('K' / 'A'), the same states on every PC
static void TestMeshDelays(int n)
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < n; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, (uint32_t)n, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g((size_t)n);
	std::vector<Session> s((size_t)n);
	std::vector<uint32_t> want;
	for (int p = 0; p < n; p++)
		want.push_back(2 + (uint32_t)p);
	for (int p = 0; p < n; p++)
	{
		g[p].holdDelay = want[p];
		g[p].delays = want;
	}
	SimLink sim;
	sim.latencyMs = 15;
	sim.jitterMs = 4;
	sim.lossPct = 1;
	const int frames = 400;
	const MeshResult r = RunMesh(room, frames, sim, g, s, -1, -1, -1, -1, LeaveMode::Play, [](int, Config& c) { c.holdMs = 150; c.holdPings = 8; });
	CheckMeshBattle(room, g, s, r, frames, sim, MeshFmt("0220: each PC its own input delay (2 - %d) from the hold", n + 1).c_str());
	for (int p = 0; p < n; p++)
	{
		CHECK(s[p].Held() && s[p].GekkoLocalDelay() == want[p] && s[p].PeerDelays() == want && s[p].GetHold().delay == want[p]);
		if (s[p].PeerDelays() != want)
			printf("  player %d knows the delays %s\n", p + 1, s[p].StatsText().substr(s[p].StatsText().find("0220:")).substr(0, 300).c_str());
	}
}

// 0220: the replay carries N ports: a battle of 3 recorded by the host, played back (every port's hello, every frame checked against the
// recording's checksums to its end)
static void TestMeshReplay()
{
	MemNet net;
	std::vector<PeerNet*> nets;
	for (int i = 0; i < 3; i++)
		nets.push_back(net.Add(3));
	MeshRoom room;
	room.Open(nets, 3, [&](int i) { MemJoin(net, i); });
	CHECK(room.Ready(20000));
	std::vector<MeshGame> g(3);
	std::vector<Session> s(3);
	const SimLink none;
	char tmpl[] = "/tmp/s4meshrecXXXXXX";
	const int fd = mkstemp(tmpl);
	CHECK(fd >= 0);
	if (fd >= 0)
		close(fd);
	const std::string path = tmpl;
	const MeshResult r = RunMesh(room, 300, none, g, s, -1, -1, -1, -1, LeaveMode::Play, [&](int p, Config& c) { if (p == 0) c.recordPath = path; });
	CHECK(r.ran[0] == 300 && s[0].RecordingPath() == path);
	std::ifstream f(path, std::ios::binary);
	std::vector<uint8_t> rec((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
	remove(path.c_str());
	CHECK(!rec.empty());
	MeshGame rg;
	Session rs;
	Config c = MeshConfig(0, room.meshes[0]->Muxes(), none);
	c.kind = Kind::Replay;
	c.peerMuxes.clear();
	c.localSlot = -1;
	c.replay = rec;
	rg.s = &rs;
	rg.port = 0;
	rg.players = 3;
	const bool started = rs.Start(c, &rg);
	CHECK(started && rs.Players() == 3 && rg.hellos.size() == 3);
	for (int q = 0; q < 3 && rg.hellos.size() == 3; q++)
		CHECK(rg.hellos[q].find("\nslot=" + std::to_string(q) + "\n") != std::string::npos);
	int ran = 0;
	if (started)
		ran = rg.Run(1000);
	CHECK(rs.EndReason().find("the replay finished") != std::string::npos && ran >= 290 && rg.Final(280) && rg.desyncFrame == -99);
	printf("0220: a battle of 3 recorded and played back: every port's hello, %d frames, every one the recording's state (%s)\n", ran, rs.EndReason().c_str());
}

static void CheckMeshLog(const std::vector<std::string>& codes)
{
	std::lock_guard<std::mutex> l(s_meshLogMu);
	uint32_t bad = 0;
	for (auto& n : s_meshLog)
		for (auto& c : codes)
			if (!c.empty() && (n.find(c) != std::string::npos || n.find(c.substr(0, 11)) != std::string::npos))
				bad++;
	CHECK(bad == 0);
}

// three real iroh rooms in mesh mode through the local relay: the host's code, each guest's join, the guests connected to each other with
// the codes the host handed out, a battle of three
static void TestIrohMesh(const std::string& relay)
{
	auto mk = [&](bool host, const char* who) {
		IrohRoom::Options o;
		o.host = host;
		o.relayUrl = relay;
		o.discovery = false;
		o.portmap = false;
		o.maxPeers = 2;
		const std::string tag = who;
		return std::make_shared<IrohRoom>(o, [tag](const std::string& line, const std::string& screen) {
			std::lock_guard<std::mutex> l(s_noteMu);
			s_notes.push_back(tag + ": " + line + (screen.empty() ? std::string() : " | on screen: " + screen));
		});
	};
	std::shared_ptr<IrohRoom> r[3] = { mk(true, "mesh-host"), mk(false, "mesh-guest1"), mk(false, "mesh-guest2") };
	std::string err;
	for (auto& x : r)
		CHECK(x->Start(err) && err.empty() && x->IsMesh());
	CHECK(r[1]->View().state == RoomState::NeedCode);
	const bool open = WaitFor([&] { return r[0]->View().state == RoomState::Waiting && !r[0]->View().code.empty() && !r[1]->OwnCode().empty() &&
		!r[2]->OwnCode().empty(); }, 30000);
	CHECK(open);
	if (!open)
		return;
	const std::string code = r[0]->View().code;
	CHECK(r[1]->View().code.empty());                  // (a guest's own code is never shown)
	MeshRoom room;
	room.Open({ r[0].get(), r[1].get(), r[2].get() }, 3, [&](int i) {
		std::string why;
		CHECK(r[i]->Join(code, why));
	});
	const bool ready = room.Ready(60000);
	CHECK(ready);
	if (!ready)
	{
		printf("iroh mesh: %s / %s / %s\n", room.meshes[0]->Text().c_str(), room.meshes[1]->Text().c_str(), room.meshes[2]->Text().c_str());
		return;
	}
	CHECK(WaitFor([&] { return r[0]->View().peersUp == 2 && r[1]->View().peersUp == 2 && r[2]->View().peersUp == 2; }, 10000));
	CHECK(r[1]->View().state == RoomState::Connected && r[2]->View().state == RoomState::Connected && r[0]->View().state == RoomState::Connected);
	printf("iroh mesh: 3 rooms connected; the host's view: %s; guest 2's connection to the host: %s\n", r[0]->View().status.c_str(), r[2]->PathText().c_str());
	// 0237: the host's own Pipe reads no connection until SetPipePeer names one (the room link's); a guest's is its host's
	CHECK(r[0]->PipePeer() == -1 && !r[0]->Connected() && r[1]->PipePeer() == r[1]->HostPeer() && r[1]->Connected());
	r[0]->SetPipePeer(0);
	CHECK(r[0]->PipePeer() == 0 && r[0]->Connected() && !r[0]->PathText().empty());
	r[0]->SetPipePeer(-1);
	r[1]->SetPipePeer(5);                              // (a guest's: ignored)
	CHECK(!r[0]->Connected() && r[1]->PipePeer() == r[1]->HostPeer());
	MeshMatch(room, "iroh mesh (local relay)");
	{
		std::vector<MeshGame> g(3);
		std::vector<Session> s(3);
		const SimLink none;
		const MeshResult res = RunMesh(room, 400, none, g, s);
		CheckMeshBattle(room, g, s, res, 400, none, "iroh mesh (local relay)");
	}
	const std::vector<std::string> codes = { code, r[1]->OwnCode(), r[2]->OwnCode() };
	CheckNotes(codes);
	CheckMeshLog(codes);
	{
		std::lock_guard<std::mutex> l(s_noteMu);
		bool hostUp = false, opened = false;
		for (auto& n : s_notes)
		{
			hostUp = hostUp || (n.find("mesh-guest2: [net] 0173: the host connected on") != std::string::npos);
			opened = opened || n.find("mesh-host: [net] 0173: the room is open (mesh mode") != std::string::npos;
		}
		CHECK(hostUp && opened);
		printf("iroh mesh: the rooms' log lines (never a code):\n");
		for (auto& n : s_notes)
			if (n.rfind("mesh-", 0) == 0)
				printf("  %s\n", n.c_str());
	}
	{
		std::lock_guard<std::mutex> l(s_meshLogMu);
		printf("the meshes' log lines (all tests):\n");
		for (auto& n : s_meshLog)
			printf("  %s\n", n.c_str());
	}
	room.stop = true;
}

int main()
{
	TestMuxEncode();
	TestMuxMemory();
	TestRelinkHello();
	TestRoomLink();                                    // 0183
	TestPairMemory();
	TestRematch0190();                                 // 0190
	TestPeerGone0232();                                // 0232
	TestMeshMemory(3);                                 // 0173
	TestMeshMemory(4);
	TestMeshMuxOf0237(3);                              // 0237
	TestMeshMuxOf0237(4);
	TestMeshLeave();
	TestMeshSlotWait0237();                            // 0237
	TestMeshDesync();
	{
		SimLink sim;                                   // 0220
		sim.latencyMs = 20;
		sim.jitterMs = 6;
		sim.lossPct = 2;
		TestMeshLeaveStill(4, 3, 200, 600, SimLink());
		TestMeshLeaveStill(4, 1, 250, 650, sim);
		TestMeshLeaveStill(3, 0, 220, 600, sim);
	}
	TestMeshDesyncAll(3);
	TestMeshDesyncAll(4);
	TestMeshDelays(3);
	TestMeshDelays(4);
	TestMeshReplay();
	const char* relay = getenv("S4I_RELAY_URL");
	if (relay && *relay)
	{
		TestIroh(relay);
		TestIrohMesh(relay);                           // 0173
	}
	else
	{
		printf("FAIL: no S4I_RELAY_URL (run_iroh_link_test.sh starts the local relay)\n");
		s_fail++;
	}
	printf(s_fail ? "%d FAILED\n" : "iroh link test: all passed\n", s_fail);
	fflush(stdout);
	// (the rooms' threads are gone; exit at once: iroh's runtime threads of the closed objects needn't be waited for)
	_Exit(s_fail ? 1 : 0);
}
