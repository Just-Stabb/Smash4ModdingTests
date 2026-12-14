// patch 0221: Smash4AddFriendData.h's edits (the Online menu's Add Friend button made on the menu files the game loads).
//  - Made here (no game data): ui_button_sequence.bin, menu.msbt and wifi.lm in the layouts the edits know (add_friend_synth.h): the
//    edit's result read back; the result again is AlreadyThere; layouts they don't know are Unexpected (the file kept).
//  - Real files, when given (they are never in the repository: run_add_friend_data_test.sh passes them, the cases are skipped without them):
//    --user DIR (wifi.lm, menu.msbt, ui_button_sequence.bin: the files tools/add_friend_button.py was laid out on) and --py DIR (that
//    script's output on them): byte for byte the same; the script's output given back: AlreadyThere. --vanilla-bin FILE (the game's own
//    ui_button_sequence.bin): entry 116 added after id 114, the Online page's 9th. --msbt IN REF (any language's menu.msbt and
//    tools/msbt.py's result of the same two labels on it): the same bytes.
//  - 0222: the new title text field's own box (TEXT_BOX, the row after the "+"'s, left-aligned); a movie with the button's text field
//    on a box past the bounds table (0214's package, 0221's edit; AfSynth::Unrepair makes it from this edit's output) repaired into
//    this edit's bytes; a broken box other fields share kept. --old-lm FILE (the wifi.lm 0214 / 0221 made on the user's files):
//    AfSynth::Unrepair of the script's output is that file, and that file repaired is the script's output.
//  - 0224: the new title text field black (word 4: the first colour row whose red, green and blue are 0, else a new (0, 0, 0, 255)); a
//    movie whose title isn't black (0214 / 0221 / 0222's: AfSynth::Unrepair) made black into this edit's bytes, with a black row or
//    without one; --old-lm FILE (any number: 0214 / 0221's and 0222's wifi.lm on the user's files): the file is one of the Unrepairs of
//    the script's output and repairs into it.
// Build and run: cemu/tests/run_add_friend_data_test.sh CEMU_TREE (a tree with patches 0101-0224 applied)
#include "Cafe/Smash4/Smash4AddFriendData.h"
#include "add_friend_synth.h"
#include <cstdio>
#include <fstream>
#include <iterator>

using namespace Smash4AddFriendData;
static int s_fail = 0, s_checks = 0, s_skipped = 0;
#define CHECK(c) do { s_checks++; if (!(c)) { s_fail++; printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); } } while (0)

static bool ReadFile(const std::string& p, std::vector<uint8_t>& out)
{
	std::ifstream f(p, std::ios::binary);
	if (!f)
		return false;
	out.assign(std::istreambuf_iterator<char>(f), {});
	return true;
}
static uint32_t R32(const std::vector<uint8_t>& d, size_t o) { return (uint32_t)d[o] << 24 | (uint32_t)d[o + 1] << 16 | (uint32_t)d[o + 2] << 8 | d[o + 3]; }

static uint32_t Colours(const lm::Movie& m) { return R32(m.T[(size_t)m.First(lm::T_COLOURS)].b, 0); }
static float BoundsF(const lm::Movie& m, uint32_t row, int k)
{
	const auto& b = m.T[(size_t)m.First(lm::T_BOUNDS)].b;
	const uint32_t w = R32(b, 4 + 16 * (size_t)row + 4 * (size_t)k);
	float f;
	memcpy(&f, &w, 4);
	return f;
}

// a parsed button table: (type, offset) per value
struct Vals
{
	std::vector<std::pair<uint8_t, size_t>> v;
	explicit Vals(const std::vector<uint8_t>& d)
	{
		for (size_t i = 8; i < d.size();)
		{
			const uint8_t t = d[i];
			v.emplace_back(t, i);
			i += t == 0x20 ? 5 : t == 8 ? 5 + R32(d, i + 1) : (t <= 2 ? 2 : t <= 4 ? 3 : 5);
		}
	}
};
static int64_t IntAt(const std::vector<uint8_t>& d, const std::pair<uint8_t, size_t>& x)
{
	const uint8_t t = x.first;
	const size_t b = t <= 2 ? 1 : t <= 4 ? 2 : 4;
	uint64_t v = 0;
	for (size_t k = 0; k < b; k++)
		v = v << 8 | d[x.second + 1 + k];
	if ((t == 1 || t == 3 || t == 5) && (v >> (8 * b - 1)) & 1)
		return (int64_t)v - ((int64_t)1 << (8 * b));
	return (int64_t)v;
}

// the button table's edit: entry 116 after the last, the Online page's 9th; the old values kept
static void CheckBseqEdit(const std::vector<uint8_t>& in, const Outcome& o, uint32_t entries, const char* what)
{
	CHECK(o.result == Result::Changed);
	if (o.result != Result::Changed)
	{
		printf("  %s: %s\n", what, o.why.c_str());
		return;
	}
	const std::vector<uint8_t>& d = o.data;
	Vals v(d);
	std::vector<size_t> g;
	for (size_t k = 0; k < v.v.size(); k++)
		if (v.v[k].first == 0x20)
			g.push_back(k);
	CHECK(g.size() == 3 && R32(d, v.v[g[0]].second + 1) == entries + 1 && g[1] - g[0] - 1 == 14 * (entries + 1));
	const size_t e = g[1] - 14;
	const size_t grow = v.v[g[1]].second - v.v[e].second;    // the new entry's bytes, typed as the one before it
	CHECK(d.size() == in.size() + grow && grow == v.v[e].second - v.v[e - 14].second);
	const int64_t want[14] = { 116, 8, 1, 1, 0, 0, 7, -1, 0, 0, 0, 0, 0, 0 };
	for (size_t k = 0; k < 14; k++)
		CHECK(IntAt(d, v.v[e + k]) == want[k] && v.v[e + k].first == v.v[e - 14 + k].first);
	// the Online page: 9 ids, 116 9th
	size_t pg = 0;
	for (size_t k = g[2] + 1; k + 24 <= v.v.size(); k += 24)
		if (v.v[k + 1].first == 8 && (R32(d, v.v[k + 1].second + 1) == 9 || (R32(d, v.v[k + 1].second + 1) == 10 && !d[v.v[k + 1].second + 14])) &&
			!memcmp(d.data() + v.v[k + 1].second + 5, "MmenWifi_", 9))
			pg = k;
	CHECK(pg && d[v.v[pg + 12].second + 1] == 9 && IntAt(d, v.v[pg + 13 + 8]) == 116 && IntAt(d, v.v[pg + 13 + 9]) == -1);
	for (int k = 0; k < 8; k++)
		CHECK(IntAt(d, v.v[pg + 13 + k]) == 13 + k);
	// everything else as it was: the bytes before the new entry (but the two counts and the slot) and after it
	const size_t at = v.v[e].second;
	std::vector<uint8_t> back(d.begin(), d.begin() + (ptrdiff_t)at);
	back.insert(back.end(), d.begin() + (ptrdiff_t)(at + grow), d.end());
	size_t diff = 0;
	for (size_t k = 0; k < in.size() && k < back.size(); k++)
		diff += in[k] != back[k];
	CHECK(back.size() == in.size() && diff == 6);      // the group count's low byte, the page's count, the slot (-1 -> 116: 4 bytes)
	(void)what;
}

static void Synthetic()
{
	using namespace AfSynth;
	// ---- ui_button_sequence.bin
	{
		const auto in = SynthButtonSeq();
		const Outcome o = ButtonSeq(in.data(), in.size());
		CheckBseqEdit(in, o, 115, "synthetic");
		CHECK(o.why == "entry 116 added (116 entries), the Online page lists 9");
		const Outcome again = ButtonSeq(o.data.data(), o.data.size());
		CHECK(again.result == Result::AlreadyThere && again.why == "ui_button_sequence.bin: id 116 (msbt 8, lm button 7) is already on the Online page");
		// the user's: ids 0 - 115 (115 Smash Run's)
		BseqOpts u;
		u.entries = 116;
		const auto in2 = SynthButtonSeq(u);
		CheckBseqEdit(in2, ButtonSeq(in2.data(), in2.size()), 116, "116 entries");
	}
	struct { BseqOpts o; const char* why; } bad[] = {
		{ [] { BseqOpts o; o.pageCount = 9; return o; }(), "ui_button_sequence.bin: the Online page lists 9 ids, not the game's 8" },
		{ [] { BseqOpts o; o.lmOf17 = 7; return o; }(), "ui_button_sequence.bin: the Online page's id 17 already uses lm button 7" },
		{ [] { BseqOpts o; o.extraGroup = true; return o; }(), "ui_button_sequence.bin: 4 groups, not 3" },
		{ [] { BseqOpts o; o.entries = 117; return o; }(), "ui_button_sequence.bin: id 116 is another entry (msbt 8, lm button 1, not on the Online page)" },
		{ [] { BseqOpts o; o.entry116Msbt = 5; o.list116 = true; return o; }(), "ui_button_sequence.bin: id 116 is another entry (msbt 5, lm button 7, on the Online page)" },
		{ [] { BseqOpts o; o.list116 = true; return o; }(), "ui_button_sequence.bin: the Online page lists id 116 without its entry" },
	};
	for (const auto& b : bad)
	{
		const auto in = SynthButtonSeq(b.o);
		const Outcome o = ButtonSeq(in.data(), in.size());
		CHECK(o.result == Result::Unexpected && o.data.empty());
		if (o.why != b.why)
			printf("  got \"%s\", want \"%s\"\n", o.why.c_str(), b.why);
		CHECK(o.why == b.why);
	}
	{
		BseqOpts o;
		o.entry116Msbt = 8;
		o.list116 = true;
		const auto in = SynthButtonSeq(o);
		CHECK(ButtonSeq(in.data(), in.size()).result == Result::AlreadyThere);
		auto cut = SynthButtonSeq();
		cut.resize(cut.size() - 2);
		CHECK(ButtonSeq(cut.data(), cut.size()).why == "ui_button_sequence.bin: a value past the end");
		cut[0] = 0;
		CHECK(ButtonSeq(cut.data(), cut.size()).why == "ui_button_sequence.bin: not a param file (ff ff 00 00)");
	}
	// ---- menu.msbt
	{
		const auto labels = MenuLabels();
		const auto in = SynthMsbt(labels);
		const Outcome o = Msbt(in.data(), in.size());
		CHECK(o.result == Result::Changed && o.why == "MmenWifi_8 / MmenWifi_8h added (42 labels)");
		if (o.result != Result::Changed)
			printf("  synthetic menu.msbt: %s\n", o.why.c_str());
		auto all = labels;
		all.emplace_back("MmenWifi_8", TITLE);
		all.emplace_back("MmenWifi_8h", HELP);
		CHECK(o.data == SynthMsbt(all));                 // the file the game's layout would have with the two labels
		const Outcome again = Msbt(o.data.data(), o.data.size());
		CHECK(again.result == Result::AlreadyThere && again.why == "menu.msbt: MmenWifi_8 is already there");
		auto h = labels;
		h.emplace_back("MmenWifi_8h", "x");
		const auto inH = SynthMsbt(h);
		CHECK(Msbt(inH.data(), inH.size()).result == Result::AlreadyThere);
		const auto ex = SynthMsbt(labels, 7, true);
		CHECK(Msbt(ex.data(), ex.size()).why == "menu.msbt: sections other than LBL1, ATR1, TXT2");
		auto le = in;
		le[8] = 0xFF;
		le[9] = 0xFE;
		CHECK(Msbt(le.data(), le.size()).why == "menu.msbt: not big-endian");
		auto dup = labels;
		dup.push_back(dup[3]);
		const auto inD = SynthMsbt(dup);
		CHECK(Msbt(inD.data(), inD.size()).why == "menu.msbt: label MmenWifi_3 twice");
	}
	// ---- wifi.lm, the title baked (the user's UI mod's way) and a text field (the game's own way)
	for (int variant = 0; variant < 3; variant++)
	{
		const int textTitle = variant == 1;
		const bool noBlack = variant == 2;          // 0224: the baked title on a movie with no black colour row
		MovieOpts mo;
		mo.textTitle = textTitle != 0;
		mo.noBlack = noBlack;
		const auto in = SynthMovie(mo);
		const Outcome o = Movie(in.data(), in.size());
		CHECK(o.result == Result::Changed);
		if (o.result != Result::Changed)
		{
			printf("  movie (text title %d): %s\n", textTitle, o.why.c_str());
			continue;
		}
		CHECK(o.why == (textTitle ? "btn_07 made a copy of btn_06 (sprite 12, 6 sprites copied, icon 2 -> \"+\", title text field renamed MmenWifi_8) at (100, 700)" :
			"btn_07 made a copy of btn_06 (sprite 12, 6 sprites copied, icon 2 -> \"+\", title shape 4 -> text field MmenWifi_8$3) at (100, 700)"));
		lm::Movie m;
		CHECK(m.Parse(o.data.data(), o.data.size()).empty());
		CHECK(R32(o.data, 0x1C) == o.data.size());
		// copies 14 - 19 (6 sprites: icon, btn_text_n, txt_mc, base, anim, btn_06's), the "+" 20, the text 21, the root after
		const uint32_t root = textTitle ? 21 : 22;
		const auto cw = lm::Words(m.T[(size_t)m.First(lm::T_PROPS)].b);
		CHECK(cw[3] == root && cw[5] == root && m.IsSprite(root) && m.spriteAt.rbegin()->first == root);
		CHECK(m.IsShape(20) && (textTitle ? !m.IsText(21) : m.IsText(21)));
		for (uint32_t c = 14; c <= 19; c++)
			CHECK(m.IsSprite(c));
		const auto dw = lm::Words(m.T[(size_t)m.First(lm::T_COUNTS)].b);
		CHECK(dw[0] == (textTitle ? 4u : 5u) && dw[2] == 14 && dw[4] == (textTitle ? 2u : 2u));
		// the root places btn_07 as the copy of btn_06 (19), at (100, 700)
		const long s7 = m.Sym("btn_07");
		const auto pos = m.T[(size_t)m.First(lm::T_POSITIONS)].b;
		size_t n7 = 0;
		for (const auto& p : m.Places(root))
			if (p.second[3] == (uint32_t)s7)
			{
				n7++;
				const uint32_t i = p.second[7] & 0xFFFF;
				CHECK(p.second[0] == 19 && (p.second[7] & 0x80000000));
				float x, y;
				const uint32_t wx = R32(pos, 4 + 8 * i), wy = R32(pos, 8 + 8 * i);
				memcpy(&x, &wx, 4);
				memcpy(&y, &wy, 4);
				CHECK(x == 100 && y == 700);
			}
		CHECK(n7 == 2);
		// the copy of btn_06 places the copied anim; the copy's icon the "+"; its btn_text_n the text field MmenWifi_8...
		CHECK(m.Children(19) == std::vector<uint32_t>{ 18 } && m.Children(12) == std::vector<uint32_t>{ 11 });
		std::vector<uint32_t> icon = m.Children(14);
		CHECK((icon == std::vector<uint32_t>{ 3, 20 }));
		const auto title = m.Places(15);
		CHECK(title.size() == 1 && m.Name(title[0].second[3]) == (textTitle ? "MmenWifi_8$3" : "MmenWifi_8$3") &&
			title[0].second[0] == (textTitle ? 4u : 21u));
		std::vector<Smash4AddFriendData::lm::Movie::Graphic> g;
		CHECK(m.Graphics(20, g) && g.size() == 1 && g[0].v.size() == 32 && g[0].v[2] == 0.5f && g[0].v[3] == 0.5625f && g[0].atlas == 0);
		// the old pieces as they were: btn_06's own sprites, its title
		CHECK(m.Name(m.Places(8)[0].second[3]) == (textTitle ? "MmenWifi_6$3" : "") && m.Places(8)[0].second[0] == 4);
		// 0222: the new title's own box: the row after the "+"'s (the movie's one row, the "+" 1, the title 2), TEXT_BOX, left-aligned; a
		// renamed title field keeps its own text character
		const auto& bb = m.T[(size_t)m.First(lm::T_BOUNDS)].b;
		CHECK(R32(bb, 0) == (textTitle ? 2u : 3u));
		if (!textTitle)
		{
			const auto tw = lm::Words(m.T[m.textAt.at(21)].b);
			const auto sw = lm::Words(m.T[m.textAt.at(5)].b);
			CHECK(tw[5] == 2 && tw[8] == 0x0000FFFF && sw[5] == 96 && sw[8] == 0x0002FFFF);
			// 0224: black: the movie's row 1, or (no black row) a new row 3 (0, 0, 0, 255); its source white (row 2)
			CHECK(tw[4] == (noBlack ? 3u : 1u) && sw[4] == 2 && Colours(m) == (noBlack ? 4u : 3u) && lm::Black(m, tw[4]));
			if (noBlack)
				CHECK(R32(m.T[(size_t)m.First(lm::T_COLOURS)].b, 4 + 24) == 0 && R32(m.T[(size_t)m.First(lm::T_COLOURS)].b, 8 + 24) == 255);
			CHECK(BoundsF(m, 2, 0) == 0 && BoundsF(m, 2, 1) == 0 && BoundsF(m, 2, 2) == 480 && BoundsF(m, 2, 3) == 75);
			CHECK(BoundsF(m, 1, 0) == -42 && BoundsF(m, 1, 1) == -35 && BoundsF(m, 1, 2) == 42 && BoundsF(m, 1, 3) == 49);
		}
		const Outcome again = Movie(o.data.data(), o.data.size());
		// a renamed title field's text character, still btn_06's, on a box past the table (the synthetic movie's texts name row 96): kept
		CHECK(again.result == Result::AlreadyThere && again.why == (textTitle ? "wifi.lm: the text field MmenWifi_8$3 is already there (text 4's "
			"box, bounds row 96, is not one, but other fields use it: kept)" : "wifi.lm: the text field MmenWifi_8$3 is already there"));
		if (again.why.find("already there") == std::string::npos)
			printf("  again (text title %d): %s\n", textTitle, again.why.c_str());
		const std::string black = noBlack ? "made black (text 21: colour row 2 -> row 3)" : "made black (text 21: colour row 2 -> row 1)";
		if (!textTitle)
		{
			// 0214 / 0221's movie (the title on its source's box, past the table; centred; white): repaired into this edit's bytes
			const auto old = AfSynth::Unrepair(o.data);
			CHECK(!old.empty() && old.size() == o.data.size() - 16 - (noBlack ? 8 : 0));
			const Outcome rep = Movie(old.data(), old.size());
			CHECK(rep.result == Result::Changed && rep.data == o.data);
			CHECK(rep.why == "the text field MmenWifi_8$3's box repaired (text 21: bounds row 96, past the table's 2 rows -> row 2 (0, 0, 480, 75), "
				"left-aligned); " + black);
			if (rep.result != Result::Changed || rep.data != o.data)
				printf("  repair: %s\n", rep.why.c_str());
			// 0224: 0222's movie (its own box, white): made black into this edit's bytes
			const auto white = AfSynth::Unrepair(o.data, AfSynth::UNDO_COLOUR);
			CHECK(!white.empty() && white.size() == o.data.size() - (noBlack ? 8 : 0));
			const Outcome repW = Movie(white.data(), white.size());
			CHECK(repW.result == Result::Changed && repW.data == o.data && repW.why == "the text field MmenWifi_8$3 " + black);
			if (repW.result != Result::Changed || repW.data != o.data)
				printf("  repair (0222's): %s\n", repW.why.c_str());
			if (noBlack)
				continue;
			// an in-table row that isn't a box (x1 < x0): repaired too
			lm::Movie mo;
			CHECK(mo.Parse(old.data(), old.size()).empty());
			auto tw = lm::Words(mo.T[mo.textAt.at(21)].b);
			tw[5] = 0;
			mo.T[mo.textAt.at(21)].b = lm::Pack(tw);
			auto& b0 = mo.T[(size_t)mo.First(lm::T_BOUNDS)].b;
			std::swap_ranges(b0.begin() + 4, b0.begin() + 12, b0.begin() + 12);   // row 0: (1, 1, -1, -1)
			const auto bad = mo.Write();
			const Outcome rep2 = Movie(bad.data(), bad.size());
			CHECK(rep2.result == Result::Changed && rep2.why == "the text field MmenWifi_8$3's box repaired (text 21: bounds row 0, not a box -> row 2 "
				"(0, 0, 480, 75), left-aligned); " + black);
			// a broken box other fields share (the title's text character also placed as MmenMain_4$3): kept
			lm::Movie ms;
			CHECK(ms.Parse(old.data(), old.size()).empty());
			for (auto& t : ms.T)
				if (t.type == lm::T_PLACE && t.b.size() >= 32 && lm::Words(t.b)[0] == 5)
				{
					auto w = lm::Words(t.b);
					w[0] = 21;
					t.b = lm::Pack(w);
				}
			const auto shared = ms.Write();
			const Outcome keep = Movie(shared.data(), shared.size());
			CHECK(keep.result == Result::AlreadyThere && keep.why == "wifi.lm: the text field MmenWifi_8$3 is already there (text 21's box, bounds "
				"row 96, is not one, but other fields use it: kept)");
		}
	}
	{
		MovieOpts mo;
		mo.noBtn07 = true;
		const auto in = SynthMovie(mo);
		CHECK(Movie(in.data(), in.size()).why == "wifi.lm: btn_07 is not placed by the root");
		mo = {};
		mo.installed = true;
		const auto in2 = SynthMovie(mo);
		CHECK(Movie(in2.data(), in2.size()).result == Result::AlreadyThere);
		auto cut = SynthMovie();
		cut.resize(cut.size() - 4);
		CHECK(Movie(cut.data(), cut.size()).result == Result::Unexpected);
		std::vector<uint8_t> junk(300, 0x41);
		CHECK(Movie(junk.data(), junk.size()).why == "wifi.lm: not a lumen movie");
	}
	printf("0221 data: synthetic ui_button_sequence.bin / menu.msbt / wifi.lm (baked and text titles): edited, read back, AlreadyThere on their "
		"own output, the unknown layouts kept\n");
	printf("0222 data: the new title's own text box (the row after the \"+\"'s, left-aligned); 0214 / 0221's movie repaired into the same bytes, "
		"a row that isn't a box too; a shared broken box kept\n");
	printf("0224 data: the new title black (the movie's first black colour row, or a new one); 0214 / 0221's and 0222's movies made black "
		"into the same bytes, with and without a black row\n");
}

int main(int argc, char** argv)
{
	std::string user, py, vanillaBin;
	std::vector<std::string> oldLms;
	std::vector<std::pair<std::string, std::string>> msbts;
	for (int i = 1; i < argc; i++)
	{
		const std::string a = argv[i];
		if (a == "--user" && i + 1 < argc)
			user = argv[++i];
		else if (a == "--py" && i + 1 < argc)
			py = argv[++i];
		else if (a == "--vanilla-bin" && i + 1 < argc)
			vanillaBin = argv[++i];
		else if (a == "--old-lm" && i + 1 < argc)
			oldLms.push_back(argv[++i]);
		else if (a == "--msbt" && i + 2 < argc)
		{
			msbts.emplace_back(argv[i + 1], argv[i + 2]);
			i += 2;
		}
	}
	Synthetic();
	// the user's files against tools/add_friend_button.py's output
	struct { const char* in; const char* out; int kind; } files[] = {
		{ "wifi.lm", "ui/lumen/wifi/wifi.lm", 0 }, { "menu.msbt", "ui/message/menu.msbt", 1 },
		{ "ui_button_sequence.bin", "param/ui/ui_button_sequence.bin", 2 } };
	auto run = [](int kind, const std::vector<uint8_t>& d) {
		return kind == 0 ? Movie(d.data(), d.size()) : kind == 1 ? Msbt(d.data(), d.size()) : ButtonSeq(d.data(), d.size());
	};
	for (const auto& f : files)
	{
		std::vector<uint8_t> in, ref;
		if (user.empty() || py.empty() || !ReadFile(user + "/" + f.in, in) || !ReadFile(py + "/" + f.out, ref))
		{
			printf("SKIP the user's %s against add_friend_button.py's (not given)\n", f.in);
			s_skipped++;
			continue;
		}
		const Outcome o = run(f.kind, in);
		CHECK(o.result == Result::Changed && o.data == ref);
		size_t at = 0;
		while (at < (std::min)(o.data.size(), ref.size()) && o.data[at] == ref[at])
			at++;
		printf("%s %s: %zu -> %zu bytes, add_friend_button.py's %zu%s (%s)\n", o.data == ref ? "SAME" : "DIFFERENT", f.in, in.size(), o.data.size(),
			ref.size(), o.data == ref ? "" : (", first difference at " + std::to_string(at)).c_str(), o.why.c_str());
		const Outcome again = run(f.kind, ref);
		CHECK(again.result == Result::AlreadyThere);
		printf("  add_friend_button.py's own %s (the package's): %s\n", f.in, again.why.c_str());
		if (f.kind == 0)
		{
			// 0222: 0214 / 0221's movie (Unrepair of the script's output; with --old-lm the file they made): repaired into the script's
			const auto old = AfSynth::Unrepair(ref);
			const Outcome rep = Movie(old.data(), old.size());
			CHECK(!old.empty() && rep.result == Result::Changed && rep.data == ref);
			printf("%s 0214 / 0221's wifi.lm (%zu bytes) repaired: %zu bytes, add_friend_button.py's %zu (%s)\n", rep.data == ref ? "SAME" : "DIFFERENT",
				old.size(), rep.data.size(), ref.size(), rep.why.c_str());
			// 0224: 0222's movie (Unrepair's colour only): made black into the script's
			const auto white = AfSynth::Unrepair(ref, AfSynth::UNDO_COLOUR);
			const Outcome repW = Movie(white.data(), white.size());
			CHECK(!white.empty() && repW.result == Result::Changed && repW.data == ref);
			printf("%s 0222's wifi.lm (%zu bytes) repaired: %zu bytes, add_friend_button.py's %zu (%s)\n", repW.data == ref ? "SAME" : "DIFFERENT",
				white.size(), repW.data.size(), ref.size(), repW.why.c_str());
			for (const auto& oldLm : oldLms)
			{
				std::vector<uint8_t> given;
				if (!ReadFile(oldLm, given))
				{
					CHECK(!"an --old-lm file reads");
					continue;
				}
				const Outcome rg = Movie(given.data(), given.size());
				const char* was = given == old ? "0214 / 0221's (Unrepair's)" : given == white ? "0222's (Unrepair's colour only)" : nullptr;
				CHECK(was && rg.result == Result::Changed && rg.data == ref);
				printf("%s the old package's wifi.lm (%s, %zu bytes): %s; repaired %s add_friend_button.py's\n", was && rg.data == ref ? "SAME" :
					"DIFFERENT", oldLm.c_str(), given.size(), was ? was : "NOT an Unrepair of the script's output",
					rg.data == ref ? "the same as" : "NOT");
			}
			if (oldLms.empty())
			{
				printf("SKIP the old packages' wifi.lm (not given)\n");
				s_skipped++;
			}
		}
	}
	if (std::vector<uint8_t> in; !vanillaBin.empty() && ReadFile(vanillaBin, in))
	{
		const Outcome o = ButtonSeq(in.data(), in.size());
		CheckBseqEdit(in, o, 115, "vanilla");
		printf("the game's ui_button_sequence.bin (%zu bytes): %s\n", in.size(), o.why.c_str());
	}
	else
	{
		printf("SKIP the game's ui_button_sequence.bin (not given)\n");
		s_skipped++;
	}
	for (const auto& m : msbts)
	{
		std::vector<uint8_t> in, ref;
		if (!ReadFile(m.first, in) || !ReadFile(m.second, ref))
		{
			printf("SKIP %s (unreadable)\n", m.first.c_str());
			s_skipped++;
			continue;
		}
		const Outcome o = Msbt(in.data(), in.size());
		CHECK(o.result == Result::Changed && o.data == ref);
		printf("%s %s: %s\n", o.data == ref ? "SAME" : "DIFFERENT", m.first.c_str(), o.why.c_str());
	}
	printf("add_friend_data_test: %d checks, %d failed, %d skipped\n", s_checks, s_fail, s_skipped);
	return s_fail ? 1 : 0;
}
