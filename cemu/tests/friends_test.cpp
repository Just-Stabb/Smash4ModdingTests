// Patch 0213: Friend Codes, stage 1 (docs/friend-codes.md): two players' Smash4Friends::Service (the core Cemu's Friends
// window drives) in two folders, over the iroh library and a local relay (run_friends_test.sh starts it: no internet).
// Checked: the key file and the code (the same code after a restart), codes checked before any network (a typo, a room
// invite code, one's own), one-sided adding (pending, nothing of the other's profile), both added (online: the name,
// greeting, Mii and presence each way), a presence change, the friends file (codes and the names last seen), removal
// (the other sees pending), and the profile / presence blobs' own round trips and refusals. Also the logs of normal play
// (Smash4Logs): a session's files moved at the next start, old sessions pruned by count and size, Save logs' scrubbing.
// Patch 0216 (stage 2): the presence's room invite code (v2 blobs; v1 still read), reaching a mutual friend and never a player who
// only added the code (a third service); the made-up id of a code (PidOfCode); the incoming count (a count only); the key made by the
// poll with Friends on (makeKey) and nothing with Friends off.
// Patch 0223: the room this player hosts is a room in its presence whatever the game's join flags (offline they stay 0): its code while it
// waits, full once its guest is in, no room out of it (MakeOwnPresence, and a mutual friend seeing each over the relay).
// Patch 0225: the profile picture on its own stream (SetOwnPicture / FriendView::picture): a mutual friend gets it (a 52 KB one too, the
// largest 0196 sends), a change and a removal reach it, a player who only added the code never gets it, one over the limit is never sent.
#include "Cafe/Smash4/Smash4Friends.h"
#include "Cafe/Smash4/Smash4Logs.h"

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <sstream>
#include <thread>

#include "smash4_iroh.h"

namespace fs = std::filesystem;
using namespace Smash4Friends;

static int s_fail = 0;
#define CHECK(c)                                                                 \
	do                                                                           \
	{                                                                            \
		if (!(c))                                                                \
		{                                                                        \
			std::printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c);             \
			s_fail++;                                                            \
		}                                                                        \
	} while (0)

static bool WaitFor(const char* what, int secs, const std::function<bool()>& f)
{
	const auto t0 = std::chrono::steady_clock::now();
	while (!f())
	{
		if (std::chrono::steady_clock::now() - t0 > std::chrono::seconds(secs))
		{
			std::printf("FAIL: timed out waiting for %s\n", what);
			s_fail++;
			return false;
		}
		std::this_thread::sleep_for(std::chrono::milliseconds(50));
	}
	return true;
}

static const FriendView* Find(const ServiceView& v, const std::string& code)
{
	for (auto& f : v.friends)
		if (f.code == code)
			return &f;
	return nullptr;
}

static Options Opts(const char* relay)
{
	Options o;
	o.relay = relay;
	o.flags = S4I_FLAG_NO_DISCOVERY;
	o.retryMinMs = 300;
	o.retryMaxMs = 1500;
	o.pendingMs = 700;
	return o;
}

static Profile Prof(const char* name, const char* greeting, uint8_t miiByte)
{
	Profile p;
	p.name = FromUtf8(name);
	p.greeting = FromUtf8(greeting);
	p.miiOk = true;
	memset(p.mii, miiByte, MII_SIZE);
	const uint16_t crc = MiiCrc(p.mii);
	p.mii[0x5E] = (uint8_t)(crc >> 8);
	p.mii[0x5F] = (uint8_t)crc;
	return p;
}

static Presence Pres(uint8_t state)
{
	Presence p;
	p.state = state;
	if (state == PRESENCE_ROOM)
		p.gameMode.assign(0x2C, 0x5A);
	return p;
}

static void Blobs()
{
	Profile p = Prof("Zoë", "Hi, let's play!", 7), q;
	auto d = EncodeProfile(p);
	CHECK(DecodeProfile(d.data(), d.size(), q));
	CHECK(q.name == p.name && q.greeting == p.greeting && q.miiOk && q.mii[0] == 7 && q.mii[0x5C] == 7);
	// the Mii renamed as the profile ("Zoë"), the creator's name blanked, its CRC good again
	CHECK(q.mii[0x1A] == 'Z' && q.mii[0x1B] == 0 && q.mii[0x1E] == 0xEB && q.mii[0x20] == 0 && q.mii[0x2D] == 0 && q.mii[0x48] == 0 && q.mii[0x5B] == 0);
	CHECK(MiiCrc(q.mii) == (uint16_t)((q.mii[0x5E] << 8) | q.mii[0x5F]));
	{
		Profile bad = p;
		bad.mii[0x5F] ^= 1;   // a Mii whose CRC is wrong isn't sent
		auto bd = EncodeProfile(bad);
		CHECK(DecodeProfile(bd.data(), bd.size(), q) && !q.miiOk && q.name == p.name);
	}
	CHECK(ToUtf8(q.name) == "Zoë");
	CHECK(!DecodeProfile(d.data(), d.size() - 1, q));
	d[0] = 'X';
	CHECK(!DecodeProfile(d.data(), d.size(), q));
	Profile noMii;
	noMii.name = FromUtf8("A");
	d = EncodeProfile(noMii);
	CHECK(DecodeProfile(d.data(), d.size(), q) && !q.miiOk && q.greeting.empty());
	Profile longOne;
	longOne.name = std::u16string(50, u'x');
	longOne.greeting = std::u16string(90, u'y');
	d = EncodeProfile(longOne);
	CHECK(DecodeProfile(d.data(), d.size(), q) && q.name.size() == NAME_MAX_UNITS && q.greeting.size() == GREETING_MAX_UNITS);
	CHECK(d.size() <= S4F_MAX_PROFILE);
	Presence r = Pres(PRESENCE_ROOM), s;
	auto e = EncodePresence(r);
	CHECK(DecodePresence(e.data(), e.size(), s) && s.state == PRESENCE_ROOM && s.gameMode == r.gameMode);
	CHECK(e.size() <= S4F_MAX_PRESENCE);
	e[4] = 9;
	CHECK(!DecodePresence(e.data(), e.size(), s));
	CHECK(FromUtf8(ToUtf8(u"\U0001F600 ok")) == u"\U0001F600 ok");
}

static void Touch(const fs::path& p, size_t bytes, int ageSeconds)
{
	std::ofstream(p, std::ios::binary) << std::string(bytes, 'x');
	fs::last_write_time(p, fs::file_time_type::clock::now() - std::chrono::seconds(ageSeconds));
}

static void Logs(const fs::path& root)
{
	const fs::path d = root / "logs";
	fs::create_directories(d);
	std::string report;
	// nothing there: nothing made
	CHECK(Smash4Logs::Rotate(d, {}, report).empty() && report.empty());
	// six sessions, one a "day" apart: each start moves the last one's files; 5 kept (the newest)
	for (int k = 0; k < 6; k++)
	{
		const int age = (6 - k) * 86400;
		Touch(d / "smash4_probe.log", 100, age);
		Touch(d / "smash4_checksums.log", 1000, age);
		Touch(d / "smash4_net_result.txt", 10, age);
		Touch(d / ("smash4_rbdiff_" + std::to_string(k) + ".bin"), 10, age);
		Touch(d / "settings.xml", 10, age);          // not a session file
		Touch(d / "smash4_friends.txt", 10, age);    // the friends list: never moved
		const fs::path made = Smash4Logs::Rotate(d, {}, report);
		CHECK(!made.empty() && fs::exists(made / "smash4_checksums.log") && fs::exists(made / ("smash4_rbdiff_" + std::to_string(k) + ".bin")));
		CHECK(!fs::exists(d / "smash4_probe.log") && fs::exists(d / "settings.xml") && fs::exists(d / "smash4_friends.txt"));
	}
	auto s = Smash4Logs::Sessions(d);
	CHECK(s.size() == 5);
	CHECK(s.size() == 5 && fs::exists(s[0] / "smash4_rbdiff_5.bin") && fs::exists(s[4] / "smash4_rbdiff_1.bin"));
	// the size cap: 2500 bytes keeps the newest two (1120 each)
	Smash4Logs::Limits lim;
	lim.keepBytes = 2500;
	Smash4Logs::Rotate(d, lim, report);
	s = Smash4Logs::Sessions(d);
	CHECK(s.size() == 2 && report.find("3 older sessions deleted") != std::string::npos);
	// one session bigger than the cap is kept all the same (the newest always is)
	lim.keepBytes = 10;
	Smash4Logs::Rotate(d, lim, report);
	CHECK(Smash4Logs::Sessions(d).size() == 1);
	// 0 sessions: nothing moved
	Touch(d / "smash4_probe.log", 5, 0);
	lim.sessions = 0;
	CHECK(Smash4Logs::Rotate(d, lim, report).empty() && fs::exists(d / "smash4_probe.log"));
	CHECK(Smash4Logs::SessionFiles(d).size() == 1);

	// Save logs' scrubbing: the home folder (either slash, any case) and the user name (paths, whole words)
	const std::string t = "C:\\Users\\Jane.Doe\\AppData\\Roaming\\Cemu\\log.txt c:/users/jane.doe/x /home/jane.doe/y account Jane.Doe; janedoe2 Jane.Doex";
	const std::string u = Smash4Logs::Scrub(t, "C:\\Users\\Jane.Doe", "Jane.Doe");
	CHECK(u.find("Jane") == std::string::npos || u.find("Jane.Doex") != std::string::npos);
	CHECK(u.find("<home>\\AppData\\Roaming\\Cemu\\log.txt") != std::string::npos && u.find("<home>/x") != std::string::npos);
	CHECK(u.find("/home/<user>/y") != std::string::npos && u.find("account <user>;") != std::string::npos);
	CHECK(u.find("janedoe2") != std::string::npos && u.find("Jane.Doex") != std::string::npos);   // other words left alone
	CHECK(Smash4Logs::Scrub("x", "", "") == "x");
}


// 0216: the presence's v2 blob (the invite code, the profile extras), a v1 blob still read, the own presence made from Cemu's state, the
// ids of codes, the incoming line
static void Blobs2()
{
	Presence r = Pres(PRESENCE_ROOM), s;
	r.invite = "ABCDE-FGHJK-MNPQR-STVWX-YZ012-34567-89ABC-DEFGH-JKMNP-QRSTV-WXYZ0-12345";
	r.profOk = true;
	r.profByte = 3;
	r.profWord = 0x01020304;
	auto e = EncodePresence(r);
	CHECK(e.size() <= S4F_MAX_PRESENCE && e[3] == 2);
	CHECK(DecodePresence(e.data(), e.size(), s) && s.state == PRESENCE_ROOM && s.invite == r.invite && s.profOk && s.profByte == 3 &&
		s.profWord == 0x01020304 && s.gameMode == r.gameMode);
	CHECK(!DecodePresence(e.data(), e.size() - 1, s));
	// an invite code with a character no code has: refused; a game presence's code: dropped (only a room has one)
	{
		Presence bad = r;
		bad.invite = "ABC<script>";
		auto be = EncodePresence(bad);
		CHECK(!DecodePresence(be.data(), be.size(), s));
		Presence game = Pres(PRESENCE_GAME);
		game.invite = "ABCDE";
		auto ge = EncodePresence(game);
		CHECK(DecodePresence(ge.data(), ge.size(), s) && s.state == PRESENCE_GAME && s.invite.empty());
	}
	// a v1 blob (a 0213 - 0215 build): "S4R", 1, the state, the game mode's length and bytes
	{
		std::vector<uint8_t> v1 = { 'S', '4', 'R', 1, PRESENCE_ROOM, 3, 9, 8, 7 };
		CHECK(DecodePresence(v1.data(), v1.size(), s) && s.state == PRESENCE_ROOM && s.gameMode.size() == 3 && s.invite.empty() && !s.profOk);
	}
	// the own presence: in a room (the join flags) with the code; in Smash 4 without one; Cemu only (no extras)
	std::vector<uint8_t> gm(0x2C, 0);
	gm[3] = 1;
	Presence p = MakeOwnPresence(true, gm, "CODE-1", true, 2, 5);
	CHECK(p.state == PRESENCE_ROOM && p.invite == "CODE-1" && p.gameMode == gm && p.profOk && p.profWord == 5);
	gm[3] = 0;
	// 0223: offline the game's join flags stay 0 while it hosts (the user's host: Create Room, its code made, the presence "in Smash 4"):
	// the room this PC hosts is a room whatever they say: with its code while it waits, full (no code) once its guest is in
	gm[0x18 + 4] = 1;                                    // (the app data's [4]: the room's players, as the user's host's game set it)
	p = MakeOwnPresence(true, gm, "CODE-1", true, 2, 5);
	CHECK(p.state == PRESENCE_ROOM && p.invite == "CODE-1" && p.gameMode == gm && p.profOk);
	p = MakeOwnPresence(true, gm, "", true, 2, 5, true);
	CHECK(p.state == PRESENCE_ROOM && p.invite.empty() && p.gameMode == gm && p.profOk);
	p = MakeOwnPresence(true, gm, "", true, 2, 5);
	CHECK(p.state == PRESENCE_GAME && p.invite.empty() && p.gameMode.empty() && p.profOk);
	p = MakeOwnPresence(false, gm, "CODE-1", true, 2, 5, true);
	CHECK(p.state == PRESENCE_CEMU && p.invite.empty() && !p.profOk);
	// the ids: 0x7E + 24 bits, the same for the same code, not 0x7E000000
	const uint32_t a = PidOfCode("AAAAA-BBBBB"), b = PidOfCode("AAAAA-BBBBC");
	CHECK((a >> 24) == 0x7E && (b >> 24) == 0x7E && a != b && a == PidOfCode("AAAAA-BBBBB") && (a & 0xFFFFFF) != 0);
	ServiceView v;
	CHECK(v.IncomingLine().empty());
	v.incoming = 1;
	CHECK(v.IncomingLine() == "1 player added your Friend Code: add theirs to see each other");
	v.incoming = 3;
	CHECK(v.IncomingLine() == "3 players added your Friend Code: add theirs to see each other");
}

// 0216: three players: A hosts a room (its presence carries the invite code), B and A added each other, C added A (A didn't add C).
// B gets the code (and A's id, greeting, extras); C never does (nothing of A's reaches it); A counts one incoming add (C), and none
// once A adds C back. The key made by the poll (Friends on: no window first), none with Friends off
static void Stage2(const char* relay, const fs::path& root)
{
	const fs::path da = root / "s2a", db = root / "s2b", dc = root / "s2c", dd = root / "s2d";
	for (const auto& d : { da, db, dc, dd })
		fs::create_directories(d);
	// Friends off: the poll makes nothing, starts nothing
	{
		Service d(dd);
		Options o = Opts(relay);
		o.off = true;
		o.makeKey = false;
		d.Configure(o);
		d.Poll();
		CHECK(!fs::exists(d.KeyPath()) && !d.View().running);
	}
	Service a(da), b(db), c(dc);
	for (Service* x : { &a, &b, &c })
	{
		Options o = Opts(relay);
		o.makeKey = true;                                // (Friends on by default)
		x->Configure(o);
		x->Poll();
	}
	CHECK(fs::exists(a.KeyPath()) && fs::exists(b.KeyPath()) && fs::exists(c.KeyPath()));
	const ServiceView va0 = a.View(), vb0 = b.View(), vc0 = c.View();
	const std::string ca = va0.myCode, cb = vb0.myCode, cc = vc0.myCode;
	CHECK(va0.running && vb0.running && vc0.running && ca.size() == 71 && cb.size() == 71 && cc.size() == 71);
	std::string why;
	CHECK(CodeOfKey(da, true, false, why) == ca);       // (the game's start reads the same code from the key)
	const std::string invite = "R00MC-0DE16-ABCDE-FGHJK-MNPQR-STVWX-YZ012-34567-89ABC-DEFGH-JKMNP-QRSTV";
	std::vector<uint8_t> gm(0x2C, 0);
	gm[3] = 1;
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm, invite, true, 4, 0x0A0B0C0D));
	b.SetOwn(Prof("Bob", "Guest", 0x22), MakeOwnPresence(true, std::vector<uint8_t>(0x2C, 0), "", true, 1, 1));
	c.SetOwn(Prof("Carl", "Stranger", 0x33), MakeOwnPresence(true, std::vector<uint8_t>(0x2C, 0), "", true, 1, 1));
	// C adds A while A's list is still empty: A counts it (a count only, with no friend in the list)
	CHECK(c.Add(ca, why));
	c.Poll();
	WaitFor("A (no friend yet) counts C's add", 30, [&] { a.Poll(); return a.View().incoming == 1; });
	CHECK(a.View().friends.empty());
	CHECK(a.Add(cb, why) && b.Add(ca, why));
	a.Poll();
	b.Poll();
	WaitFor("B sees A's room and its code", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->state == FRIEND_ONLINE && f->presence == PRESENCE_ROOM && f->invite == invite;
	});
	{
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		CHECK(f && f->pid == PidOfCode(ca) && f->greeting16 == u"Host here" && f->profOk && f->profByte == 4 && f->profWord == 0x0A0B0C0D &&
			f->gameMode == gm);
		auto online = b.OnlineFriends();
		CHECK(online.size() == 1 && online[0].code == ca && online[0].invite == invite && online[0].pid == PidOfCode(ca));
	}
	// 0225: A's picture (an opaque blob to the service: Cemu sends 0196's PNG) reaches B, its mutual friend
	std::vector<uint8_t> picA(3000);
	for (size_t i = 0; i < picA.size(); i++)
		picA[i] = (uint8_t)(i * 7 + 1);
	a.SetOwnPicture(picA);
	uint32_t picUpd = 0;
	WaitFor("B gets A's picture", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		if (f && f->picture)
			picUpd = f->pictureUpdates;
		return f && f->picture && *f->picture == picA && f->pictureUpdates;
	});
	{
		auto online = b.OnlineFriends();
		CHECK(online.size() == 1 && online[0].picture && *online[0].picture == picA);
	}
	WaitFor("A counts C's add", 30, [&] { a.Poll(); return a.View().incoming == 1; });
	{
		// C added A, A didn't add C: C sees A waiting, never online, nothing of A's (no name, no presence, no code)
		std::this_thread::sleep_for(std::chrono::milliseconds(1500));
		c.Poll();
		auto v = c.View();
		auto f = Find(v, ca);
		CHECK(f && f->state != FRIEND_ONLINE && f->invite.empty() && f->presence == 0 && f->name.empty() && c.OnlineFriends().empty());
		CHECK(f && !f->picture && f->pictureUpdates == 0);   // 0225: nor A's picture
		auto va = a.View();
		CHECK(va.incoming == 1 && va.IncomingLine() == "1 player added your Friend Code: add theirs to see each other" && !Find(va, cc));
	}
	// A adds C back: C online with A's room and code; A's incoming count 0
	CHECK(a.Add(cc, why));
	WaitFor("C sees A's room", 30, [&] {
		c.Poll();
		auto v = c.View();
		auto f = Find(v, ca);
		return f && f->state == FRIEND_ONLINE && f->invite == invite;
	});
	WaitFor("A's incoming count back to 0", 30, [&] { a.Poll(); return a.View().incoming == 0; });
	WaitFor("C gets A's picture once mutual", 30, [&] {
		c.Poll();
		auto v = c.View();
		auto f = Find(v, ca);
		return f && f->picture && *f->picture == picA;
	});
	// 0225: a change (the largest 0196 sends: 48 chunks of 1100 bytes), then none, then one over the limit (never sent: B keeps none)
	std::vector<uint8_t> picBig(48 * 1100);
	for (size_t i = 0; i < picBig.size(); i++)
		picBig[i] = (uint8_t)(i * 13 + 5);
	a.SetOwnPicture(picBig);
	WaitFor("B gets A's new picture", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->picture && *f->picture == picBig && f->pictureUpdates != picUpd;
	});
	a.SetOwnPicture({});
	WaitFor("B sees A's picture removed", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && !f->picture && f->pictureUpdates;
	});
	CHECK(s4f_set_picture(nullptr, picA.data(), (int)picA.size()) == S4I_ERR_INVALID_ARG);
	a.SetOwnPicture(std::vector<uint8_t>(MAX_PICTURE + 1, 1));
	std::this_thread::sleep_for(std::chrono::milliseconds(1500));
	{
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		CHECK(f && !f->picture);
	}
	// A's guest in: its presence without the code (the room full to friends)
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm, "", true, 4, 0x0A0B0C0D));
	WaitFor("B sees A's room without a code", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->presence == PRESENCE_ROOM && f->invite.empty();
	});
	// 0223: the user's case: A hosts a Create Room room while its game's presence has join flags 0 (offline, the game never sets them):
	// B sees a room with A's code (0216 sent "in Smash 4" and no code: B's list showed no Join); A's guest in: full; A out of it: no room
	std::vector<uint8_t> gm0(0x2C, 0);
	gm0[0x18 + 4] = 1;
	const std::string invite2 = "R00MC-0DE23-ABCDE-FGHJK-MNPQR-STVWX-YZ012-34567-89ABC-DEFGH-JKMNP-QRSTV";
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm0, "", true, 4, 0x0A0B0C0D));
	WaitFor("B sees A in Smash 4 (no room)", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->presence == PRESENCE_GAME && f->invite.empty();
	});
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm0, invite2, true, 4, 0x0A0B0C0D));
	WaitFor("B sees A's room (join flags 0) with its code", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->state == FRIEND_ONLINE && f->presence == PRESENCE_ROOM && f->invite == invite2 && f->gameMode == gm0;
	});
	{
		auto online = b.OnlineFriends();
		CHECK(online.size() == 1 && online[0].presence == PRESENCE_ROOM && online[0].invite == invite2 && online[0].pid == PidOfCode(ca));
	}
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm0, "", true, 4, 0x0A0B0C0D, true));
	WaitFor("B sees A's room full (join flags 0, no code)", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->presence == PRESENCE_ROOM && f->invite.empty();
	});
	a.SetOwn(Prof("Alice", "Host here", 0x11), MakeOwnPresence(true, gm0, "", true, 4, 0x0A0B0C0D));
	WaitFor("B sees A out of its room", 30, [&] {
		b.Poll();
		auto v = b.View();
		auto f = Find(v, ca);
		return f && f->presence == PRESENCE_GAME && f->invite.empty();
	});
	a.Stop();
	b.Stop();
	c.Stop();
}

int main()
{
	Blobs();
	Blobs2();
	const char* relay = std::getenv("S4I_RELAY_URL");
	if (!relay || !*relay)
	{
		std::printf("S4I_RELAY_URL isn't set (run_friends_test.sh starts the local relay)\n");
		return 1;
	}
	const fs::path root = fs::temp_directory_path() / ("s4f_test_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
	const fs::path da = root / "a", db = root / "b";
	fs::create_directories(da);
	fs::create_directories(db);
	std::string ca, cb;
	{
		Service a(da), b(db);
		a.Configure(Opts(relay));
		b.Configure(Opts(relay));
		// nothing runs without a key
		a.Poll();
		CHECK(!a.View().running && !a.View().hasKey);
		std::string why;
		ca = a.EnsureCode(why);
		cb = b.EnsureCode(why);
		CHECK(ca.size() == 71 && cb.size() == 71 && ca != cb);
		CHECK(fs::file_size(a.KeyPath()) == 40);
		a.Poll();
		b.Poll();
		CHECK(a.View().running && b.View().running);   // a key: online (no friend yet), so a friend who adds this code sees "waiting"

		// the codes, checked without network
		CHECK(!a.CheckCode(ca).empty());        // one's own
		CHECK(a.CheckCode(cb).empty());
		std::string typo = cb;
		typo[7] = typo[7] == 'A' ? 'B' : 'A';
		CHECK(!a.CheckCode(typo).empty());
		CHECK(!a.CheckCode(cb.substr(0, 30)).empty());
		char room[80];
		{
			S4iNet* h = s4i_create(relay, S4I_FLAG_NO_DISCOVERY);
			s4i_host(h);
			WaitFor("a room code", 20, [&] { return s4i_get_code(h, room, sizeof(room)) == S4I_OK; });
			s4i_close(h);
		}
		CHECK(a.CheckCode(room) == "that's a room invite code, not a Friend Code");
		CHECK(!a.Add(room, why));

		a.SetOwn(Prof("Alice", "Ready when you are", 0x11), Pres(PRESENCE_GAME));
		b.SetOwn(Prof("Bob", "Good luck!", 0x22), Pres(PRESENCE_CEMU));

		// one side: A adds B (spelled in lower case, no dashes); B hasn't: A sees B waiting, nothing of B's
		std::string lower = cb;
		for (auto& ch : lower)
			ch = (char)std::tolower((unsigned char)ch);
		CHECK(a.Add(lower, why));
		CHECK(!a.Add(cb, why) && why == "already in your list");
		a.Poll();
		CHECK(a.View().running);
		WaitFor("A sees B pending", 30, [&] { auto v = a.View(); auto f = Find(v, cb); return f && f->state == FRIEND_PENDING; });
		{
			auto v = a.View();
			auto f = Find(v, cb);
			CHECK(f && f->name.empty() && f->greeting.empty() && f->Status() == "Waiting for them to add your code");
		}

		// both: online, each with the other's name, greeting, Mii and presence
		CHECK(b.Add(ca, why));
		b.Poll();
		WaitFor("both online", 30, [&] {
			auto va = a.View(), vb = b.View();
			auto fa = Find(va, cb), fb = Find(vb, ca);
			return fa && fb && fa->state == FRIEND_ONLINE && fb->state == FRIEND_ONLINE && fa->name == "Bob" && fb->name == "Alice";
		});
		{
			auto va = a.View(), vb = b.View();
			auto fa = Find(va, cb), fb = Find(vb, ca);
			CHECK(fa && fa->greeting == "Good luck!" && fa->miiOk && fa->mii[5] == 0x22 && fa->presence == PRESENCE_CEMU);
			CHECK(fb && fb->greeting == "Ready when you are" && fb->mii[5] == 0x11 && fb->presence == PRESENCE_GAME);
			CHECK(fa && fa->Status() == "Online (Cemu)");
			CHECK(va.StatusLine() == "Friends: online - 1 of 1 friend online");
		}

		// B creates a room: A sees it (the game's presence along)
		b.SetOwn(Prof("Bob", "Good luck!", 0x22), Pres(PRESENCE_ROOM));
		WaitFor("B in a room", 10, [&] { auto v = a.View(); auto f = Find(v, cb); return f && f->presence == PRESENCE_ROOM && f->gameMode.size() == 0x2C; });

		// the file: the code and the name last seen
		{
			std::ifstream f(a.ListPath());
			std::stringstream ss;
			ss << f.rdbuf();
			CHECK(ss.str().find(cb + "\tBob\n") != std::string::npos);
		}

		// B removes A: A sees B waiting again; B's file no longer has A
		CHECK(b.Remove(ca));
		CHECK(!b.Remove(ca));
		WaitFor("A sees B pending again", 30, [&] { auto v = a.View(); auto f = Find(v, cb); return f && f->state == FRIEND_PENDING; });
		{
			auto v = a.View();
			auto f = Find(v, cb);
			CHECK(f && f->name == "Bob" && f->greeting.empty());   // the name stays (cached), nothing current
		}
		{
			std::ifstream f(b.ListPath());
			std::stringstream ss;
			ss << f.rdbuf();
			CHECK(ss.str().find(ca) == std::string::npos);
		}
		a.Stop();
		b.Stop();
	}
	// a restart: the same code from the same key file, the list read back
	{
		Service a(da);
		a.Configure(Opts(relay));
		std::string why;
		CHECK(a.EnsureCode(why) == ca);
		auto v = a.View();
		CHECK(v.friends.size() == 1 && v.friends[0].code == cb && v.friends[0].name == "Bob");
	}
	// a key file that isn't one is never replaced
	{
		const fs::path dc = root / "c";
		fs::create_directories(dc);
		std::ofstream(dc / "smash4_friend_key.bin") << "something else";
		Service c(dc);
		c.Configure(Opts(relay));
		std::string why;
		CHECK(c.EnsureCode(why).empty() && !why.empty());
		std::ifstream f(dc / "smash4_friend_key.bin");
		std::string s;
		std::getline(f, s);
		CHECK(s == "something else");
	}
	Stage2(relay, root);
	Logs(root);
	std::error_code ec;
	fs::remove_all(root, ec);
	std::printf("%s (%d failure%s)\n", s_fail ? "FRIENDS TEST FAILED" : "friends test passed", s_fail, s_fail == 1 ? "" : "s");
	return s_fail ? 1 : 0;
}
