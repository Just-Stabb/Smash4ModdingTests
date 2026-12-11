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
// Build and run: cemu/tests/run_iroh_link_test.sh CEMU_TREE GEKKONET_DIR [IROH_CRATE_DIR]
#include "Cafe/Smash4/Smash4Net.h"
#include "gekkonet.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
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
		if (!up)
			return -7;
		w->maxSeen = std::max(w->maxSeen, n);
		if (n > WIRE_MAX)
		{
			w->tooBig++;
			return -8;                               // iroh's S4I_ERR_TOO_BIG on a fresh path
		}
		w->sent++;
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
	bool Connected() override { return up; }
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
		if (s->Active())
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

int main()
{
	TestMuxEncode();
	TestMuxMemory();
	TestRelinkHello();
	TestPairMemory();
	const char* relay = getenv("S4I_RELAY_URL");
	if (relay && *relay)
		TestIroh(relay);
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
