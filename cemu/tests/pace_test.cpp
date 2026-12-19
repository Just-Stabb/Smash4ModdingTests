// Patch 0233's pacing logic (src/Cafe/Smash4/Smash4Pace.h), alone: the clock's absolute deadlines (no drift over a long run, a late wake
// caught up without a burst), the display's refresh from its vblank events (missed events, jitter), the source rule from measured
// refreshes (59.94 / 60 / 75 / 119.88 / 120 / 144 / 160 / 165 / 180 / 239.76 / 240 Hz, none, uneven, a variable refresh that follows the
// presents), a change of monitor, the phase lock on a simulated display, the present choice, and Cemu's own ladder (LatteTiming.cpp's
// LatteTiming_NotifyHostVSync, copied) against 0233's clock on the same displays.
//   run_pace_test.sh CEMU_TREE
#include "Cafe/Smash4/Smash4Pace.h"

#include <cstdio>
#include <random>
#include <vector>

using namespace Smash4Pace;

bool ParseModeOk();

static int g_fail = 0, g_checks = 0;
#define CHECK(c)                                                                                  \
	do                                                                                            \
	{                                                                                             \
		g_checks++;                                                                               \
		if (!(c))                                                                                 \
		{                                                                                         \
			g_fail++;                                                                             \
			printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c);                                   \
		}                                                                                         \
	} while (0)

// a fixed-refresh display's vblank events: period 1e9 / hz, each event `jitterNs` late at most (the vblank thread's wake), one in
// `missEvery` not seen (0: none)
static std::vector<double> Vblanks(double hz, double t0, int count, double jitterNs, int missEvery, std::mt19937& rng)
{
	std::uniform_real_distribution<double> j(0, jitterNs);
	std::vector<double> t;
	const double p = 1e9 / hz;
	for (int i = 0; i < count; i++)
	{
		if (missEvery && i % missEvery == missEvery - 1)
			continue;
		t.push_back(t0 + i * p + j(rng));
	}
	return t;
}
static std::vector<double> Intervals(const std::vector<double>& t)
{
	std::vector<double> d;
	for (size_t i = 1; i < t.size(); i++)
		d.push_back(t[i] - t[i - 1]);
	return d;
}

static void TestClock()
{
	// absolute deadlines: a million frames woken 0 - 0.5 ms late each, the last deadline exactly start + n periods (nothing accumulated)
	{
		std::mt19937 rng(1);
		std::uniform_real_distribution<double> late(0, 0.5e6);
		PaceClock c;
		const double t0 = 7.3e12;
		c.Start(t0);
		double prevDue = t0;
		bool evenAll = true;
		for (int i = 0; i < 1000000; i++)
		{
			const double now = c.NextNs() + late(rng);
			CHECK(c.Due(now) || false);
			if (std::fabs((c.lastDueNs - prevDue) - c.periodNs) > 0.05)   // (double rounding at 1e13 ns: a few thousandths of a ns)
				evenAll = false;
			prevDue = c.lastDueNs;
		}
		CHECK(evenAll);
		CHECK(c.fired == 1000000 && c.skipped == 0);
		CHECK(std::fabs(c.lastDueNs - (t0 + 1000000.0 * (1e9 / 60.0))) < 1.0);   // under a nanosecond after 4.6 hours of frames
		printf("clock: 1e6 frames, the last deadline %.3f ns off start + n periods\n", c.lastDueNs - (t0 + 1000000.0 * (1e9 / 60.0)));
	}
	// a wake 0.6 of a period late: one fire, the next deadline still on the grid
	{
		PaceClock c;
		c.Start(0);
		const double p = c.periodNs;
		CHECK(!c.Due(p - 1));
		CHECK(c.Due(p * 1.6));
		CHECK(std::fabs(c.NextNs() - 2 * p) < 1e-6 && c.skipped == 0);
		CHECK(!c.Due(p * 1.6));
	}
	// a wake 2.4 periods late (the PC stalled): one fire, the two missed deadlines skipped, no second fire at once (no burst)
	{
		PaceClock c;
		c.Start(0);
		const double p = c.periodNs;
		CHECK(c.Due(p));
		CHECK(c.Due(p * 4.4));                                // deadlines 2, 3, 4: due at 2; 3 and 4 passed
		CHECK(c.skipped == 2 && std::fabs(c.NextNs() - 5 * p) < 1e-6);
		CHECK(!c.Due(p * 4.4) && !c.Due(p * 4.99));
		// 4.7 late: deadline 5 only 0.3 of a period on: skipped too (the next at least half a period after the fire)
		PaceClock c2;
		c2.Start(0);
		CHECK(c2.Due(p) && c2.Due(p * 4.7) && c2.skipped == 3 && std::fabs(c2.NextNs() - 6 * p) < 1e-6);
		CHECK(c.Due(p * 5.0));
	}
	// a late frame caught up without a burst: a 40 ms stall in a 60 Hz run, every interval between fires at least a period, the grid kept
	{
		PaceClock c;
		c.Start(0);
		const double p = c.periodNs;
		std::vector<double> fires;
		double now = 0;
		for (int i = 0; i < 200; i++)
		{
			now = c.NextNs();
			if (i == 100)
				now += 40e6;                                  // the clock thread woke 40 ms late once
			if (c.Due(now))
				fires.push_back(now);
		}
		double minGap = 1e18;
		for (size_t i = 1; i < fires.size(); i++)
			minGap = (std::min)(minGap, fires[i] - fires[i - 1]);
		CHECK(minGap >= 0.5 * p);                             // the fire after the stall's: at least half a period on
		CHECK(c.skipped == 2);                                // 40 ms = 2.4 periods: two deadlines skipped
		CHECK(std::fabs(std::fmod(c.NextNs(), p)) < 1e-3 || std::fabs(std::fmod(c.NextNs(), p) - p) < 1e-3);
	}
	// a new period from the deadline just fired, the grid re-anchored there; a shift moves every later deadline
	{
		PaceClock c;
		c.Start(1000);
		const double p = c.periodNs;
		CHECK(c.Due(1000 + p));
		c.SetPeriod(p * 2);
		CHECK(std::fabs(c.NextNs() - (1000 + 3 * p)) < 1e-6 && c.rebases == 1);
		c.Shift(-500);
		CHECK(std::fabs(c.NextNs() - (1000 + 3 * p - 500)) < 1e-6);
		c.SetPeriod(p * 2);                                   // the same: nothing
		CHECK(c.rebases == 1);
	}
}

static void TestMeasure()
{
	std::mt19937 rng(2);
	const double rates[] = { 59.94, 60.0, 75.0, 119.88, 120.0, 144.0, 160.0, 165.0, 180.0, 239.76, 240.0 };
	for (double hz : rates)
	{
		// 0.2 ms of wake jitter, one event in 37 missed: the refresh within 0.02 %
		const RefreshStats r = MeasureRefresh(Intervals(Vblanks(hz, 5e12, kWindow + 4, 0.2e6, 37, rng)));
		CHECK(r.ok && std::fabs(r.hz - hz) / hz < 0.0002);
		CHECK(r.missed >= 2 && r.missed <= 4);
	}
	// none / too few
	CHECK(!MeasureRefresh({}).ok && MeasureRefresh({}).intervals == 0);
	CHECK(!MeasureRefresh(std::vector<double>(5, 16.6e6)).ok);
	// uneven (a variable refresh's vblanks at the presents' jitter, 10 - 25 ms): not steady
	{
		std::uniform_real_distribution<double> u(10e6, 25e6);
		std::vector<double> d;
		for (int i = 0; i < 120; i++)
			d.push_back(u(rng));
		CHECK(!MeasureRefresh(d).ok);
	}
}

static Decision DecideAt(double hz, Mode want = Mode::Auto, double measureHz = kClockHz * (1 + kMeasureFrac))
{
	static std::mt19937 rng(3);
	return Decide(want, MeasureRefresh(Intervals(Vblanks(hz, 1e12, kWindow + 1, 0.15e6, 0, rng))), kClockHz, measureHz);
}

static void TestRule()
{
	struct Case { double hz; Source s; int n; };
	const Case cases[] = {
		{ 59.94, Source::Lock, 1 }, { 60.0, Source::Lock, 1 }, { 60.05, Source::Lock, 1 }, { 75.0, Source::Timer, 0 },
		{ 119.88, Source::Lock, 2 }, { 120.0, Source::Lock, 2 }, { 144.0, Source::Timer, 0 }, { 160.0, Source::Timer, 0 },
		{ 165.0, Source::Timer, 0 }, { 180.0, Source::Lock, 3 }, { 239.76, Source::Lock, 4 }, { 240.0, Source::Lock, 4 },
		{ 50.0, Source::Timer, 0 }, { 61.0, Source::Timer, 0 }, { 100.0, Source::Timer, 0 }, { 59.0, Source::Timer, 0 },
	};
	for (const Case& c : cases)
	{
		const Decision d = DecideAt(c.hz);
		CHECK(d.source == c.s && d.n == c.n && !d.follows);
		if (d.source == Source::Lock)
			CHECK(std::fabs(d.gameHz - c.hz / c.n) < 0.03 && std::fabs(d.lockPeriodNs - c.n * 1e9 / c.hz) < 0.0005 * c.n * 1e9 / c.hz);   // (one window; the lock corrects the rest)
		else
			CHECK(d.gameHz == kClockHz);
		printf("rule: %7.2f Hz -> %s%s: %s\n", c.hz, SourceName(d.source), d.n ? (" n=" + std::to_string(d.n)).c_str() : "", d.why.c_str());
	}
	// the settings
	CHECK(DecideAt(120.0, Mode::Timer).source == Source::Timer);
	CHECK(DecideAt(160.0, Mode::Display).source == Source::Cemu);
	CHECK(DecideAt(60.0, Mode::Display).source == Source::Cemu);
	// no vblanks: the timer
	CHECK(Decide(Mode::Auto, MeasureRefresh({}), kClockHz, 60.6).source == Source::Timer);
	// a variable refresh: vblanks that come at the measuring clock's 60.6 Hz (or LFC's double) are the presents': the timer, never locked
	{
		const Decision d = DecideAt(60.6);
		CHECK(d.source == Source::Timer && d.follows);
		const Decision d2 = DecideAt(121.2);
		CHECK(d2.source == Source::Timer && d2.follows);
		std::mt19937 rng4(4);
		CHECK(!RefreshMoved(d, MeasureRefresh(Intervals(Vblanks(60.0, 0, 121, 0.1e6, 0, rng4)))));   // following the 60 Hz timer: kept
	}
	// a change of monitor / refresh: 120 Hz locked, then 165 Hz measured: moved (measured again: the timer); 120.05: not moved
	{
		std::mt19937 rng(5);
		const Decision d = DecideAt(120.0);
		CHECK(d.source == Source::Lock && d.n == 2);
		CHECK(RefreshMoved(d, MeasureRefresh(Intervals(Vblanks(165.0, 0, 121, 0.1e6, 0, rng)))));
		CHECK(!RefreshMoved(d, MeasureRefresh(Intervals(Vblanks(120.05, 0, 121, 0.1e6, 0, rng)))));
		CHECK(RefreshMoved(d, MeasureRefresh(Intervals(Vblanks(60.0, 0, 121, 0.1e6, 0, rng)))));
		const Decision d2 = Decide(Mode::Auto, MeasureRefresh(Intervals(Vblanks(165.0, 0, 121, 0.1e6, 0, rng))), kClockHz, 60.6);
		CHECK(d2.source == Source::Timer);
		CHECK(RefreshMoved(d2, MeasureRefresh(Intervals(Vblanks(120.0, 0, 121, 0.1e6, 0, rng)))));   // and back to 120: measured again
		CHECK(!RefreshMoved(d2, MeasureRefresh(Intervals(Vblanks(165.0, 0, 121, 0.1e6, 0, rng)))));
		// none measured at first (the vblank thread late), then vblanks: measured
		const Decision d3 = Decide(Mode::Auto, MeasureRefresh({}), kClockHz, 60.6);
		CHECK(RefreshMoved(d3, MeasureRefresh(Intervals(Vblanks(144.0, 0, 121, 0.1e6, 0, rng)))));
	}
	CHECK(ParseModeOk());
}

// the probe's clock thread on a simulated fixed-refresh display: the timer phase-locked to its vblanks (n of them a frame), the vblank
// events 0 - jitter late. After the lock settles, every emulated vsync within 0.3 ms of a vblank (+ the lead's phase), every frame
// n periods +- 0.15 ms, over a long run (no drift against the display)
static void LockRun(double hz, int n, double leadMs, double startPhaseFrac, int frames, double& worstPhaseMs, double& worstFrameDevMs)
{
	std::mt19937 rng(6 + (int)hz);
	std::uniform_real_distribution<double> jit(0, 0.25e6), wake(0, 0.05e6);
	const double vbP = 1e9 / hz;
	// the measure (the first window) gives the lock's period
	const RefreshStats r = MeasureRefresh(Intervals(Vblanks(hz, 0, kWindow + 1, 0.25e6, 0, rng)));
	const Decision d = Decide(Mode::Auto, r, kClockHz, kClockHz * (1 + kMeasureFrac));
	CHECK(d.source == Source::Lock && d.n == n);
	PaceClock c;
	c.Start(startPhaseFrac * vbP + 3e9);
	c.SetPeriod(d.lockPeriodNs);
	const double phase = PhaseForLead(leadMs * 1e6, r.periodNs);
	int64_t vbIndex = (int64_t)std::floor(c.NextNs() / vbP);
	worstPhaseMs = 0;
	worstFrameDevMs = 0;
	double prev = 0;
	for (int f = 0; f < frames; f++)
	{
		const double due = c.NextNs();
		// the vblank events up to the deadline (the thread's last seen)
		while ((vbIndex + 1) * vbP <= due)
			vbIndex++;
		const double lastVb = vbIndex * vbP + jit(rng);
		CHECK(c.Due(due + wake(rng)));
		c.SetPeriod(d.lockPeriodNs);
		c.Shift(LockCorrection(c.NextNs(), lastVb, r.periodNs, phase, d.lockPeriodNs));
		if (f > 400)
		{
			const double ph = Wrap(c.lastDueNs - phase, vbP) / 1e6;
			worstPhaseMs = (std::max)(worstPhaseMs, std::fabs(ph));
			worstFrameDevMs = (std::max)(worstFrameDevMs, std::fabs((c.lastDueNs - prev) - n * vbP) / 1e6);
		}
		prev = c.lastDueNs;
	}
}

static void TestLock()
{
	struct Case { double hz; int n; double lead; double startPhase; };
	const Case cases[] = { { 60.0, 1, 0, 0.5 }, { 59.94, 1, 0, 0.2 }, { 120.0, 2, 0, 0.45 }, { 119.98, 2, 0, 0.9 }, { 240.0, 4, 0, 0.3 },
		{ 60.0, 1, 4.0, 0.7 }, { 120.0, 2, 2.0, 0.1 } };
	for (const Case& c : cases)
	{
		double ph = 0, dev = 0;
		LockRun(c.hz, c.n, c.lead, c.startPhase, 60 * 60 * 10, ph, dev);   // ten minutes of frames
		printf("lock: %.2f Hz every %d vblank(s), lead %.1f ms, start %.0f %% off: after 400 frames the vsync within %.3f ms of its phase, "
			"frames within %.3f ms of %d refreshes\n", c.hz, c.n, c.lead, c.startPhase * 100, ph, dev, c.n);
		CHECK(ph < 0.3 && dev < 0.15);
	}
}

// Cemu's "match emulated display" (LatteTiming_NotifyHostVSync, copied): a vblank let through when 1 / 60.12 s passed since the ladder's
// point; against 0233's source on the same display. The share of emulated vsync intervals within 16.17 - 17.17 ms, and how many are
// shorter than 15 ms (a frame shown for fewer refreshes than its neighbours: a skip)
static void Ladder(double hz, int vsyncs, double& even, int& shortOnes)
{
	std::mt19937 rng(7);
	std::uniform_real_distribution<double> jit(0, 0.25e6);
	const double period = 1e9 * 1000.0 / 1002.0 / 60.0;     // LatteTime_CalculateTimeBetweenVSync
	double last = 0, prevEmit = -1;
	int n = 0, inside = 0;
	shortOnes = 0;
	for (int64_t i = 1; n < vsyncs; i++)
	{
		const double now = i * 1e9 / hz + jit(rng);
		const double dif = now - last;
		if (dif < period)
			continue;
		if (dif / period >= 10)
			last = now;
		else
			last += period;
		if (prevEmit >= 0)
		{
			const double d = (now - prevEmit) / 1e6;
			inside += d >= 16.17 && d <= 17.17;
			shortOnes += d < 15.0;
			n++;
		}
		prevEmit = now;
	}
	even = (double)inside / n;
}

static void TestAgainstCemu()
{
	const double rates[] = { 60.0, 120.0, 144.0, 160.0, 165.0, 240.0 };
	for (double hz : rates)
	{
		double even = 0;
		int shorts = 0;
		Ladder(hz, 6000, even, shorts);
		const Decision d = DecideAt(hz);
		printf("Cemu's ladder at %.0f Hz: %.1f %% of 6000 emulated vsyncs within 16.17 - 17.17 ms, %d under 15 ms; 0233: %s (%s)\n", hz, even * 100,
			shorts, SourceName(d.source), d.n ? ("every " + std::to_string(d.n) + " vblank(s)").c_str() : "60.000 Hz");
		if (hz == 160.0 || hz == 144.0 || hz == 165.0)
			CHECK(even < 0.05);                               // R229 run 3 at 160 Hz: 1.7 - 2.7 % of presents
		if (hz == 120.0 || hz == 240.0)
			CHECK(shorts > 0);                                // the 60.12 Hz ladder outruns 120 / 2: a short frame every ~250
	}
}

// what a restore's extra ms costs with the frame presented as soon as it's rendered (mailbox, or fifo with one in flight): the frame is
// shown at the first refresh after its present, so `extra` ms late costs at most one refresh more (160 Hz: 6.25 ms), never a frame
static void TestPresentCost()
{
	const double hz = 160.0, vbP = 1e9 / hz, T = 1e9 / 60.0;
	double worst = 0;
	for (int f = 0; f < 6000; f++)
	{
		const double vsync = 1e9 + f * T, work = 4.5e6, extra = (f % 4 == 0) ? 3.5e6 : 0;
		const double onTime = std::ceil((vsync + work) / vbP) * vbP, late = std::ceil((vsync + work + extra) / vbP) * vbP;
		worst = (std::max)(worst, late - onTime);
	}
	CHECK(worst <= vbP + 1);
	printf("present: a 3.5 ms restore at 160 Hz on the timer costs at most %.2f ms on screen (one refresh %.2f)\n", worst / 1e6, vbP / 1e6);
	// the choice
	CHECK(ChoosePresent(true, true, 3).mode == Present::Mailbox && ChoosePresent(true, false, 1).mode == Present::Mailbox);
	CHECK(ChoosePresent(false, true, 3).mode == Present::Fifo1 && ChoosePresent(false, true, 3).maxQueued == 1);
	CHECK(ChoosePresent(false, false, 2).mode == Present::Fifo);
	CHECK(ChoosePresent(true, true, 0).mode == Present::Cemu);   // VSync off: the user's immediate
}

bool ParseModeOk()
{
	Mode m = Mode::Timer;
	bool ok = ParseMode("auto", m) && m == Mode::Auto;
	ok = ok && ParseMode("TIMER", m) && m == Mode::Timer && ParseMode("display", m) && m == Mode::Display && ParseMode("cemu", m) && m == Mode::Display;
	ok = ok && !ParseMode("fast", m) && !ParseMode(nullptr, m) && m == Mode::Display;
	return ok;
}

int main()
{
	TestClock();
	TestMeasure();
	TestRule();
	TestLock();
	TestAgainstCemu();
	TestPresentCost();
	printf("%d checks, %d failed\n", g_checks, g_fail);
	if (g_fail)
		return 1;
	printf("all passed\n");
	return 0;
}
