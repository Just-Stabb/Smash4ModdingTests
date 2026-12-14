// patch 0221's tests: small menu files made here (no game data), in the layouts Smash4AddFriendData.h edits. Used by
// add_friend_data_test.cpp (the edits) and rollback_store_test.cpp (TestAddFriendAuto0221: the load hooks).
//  - SynthButtonSeq: a ui_button_sequence.bin of 3 groups: group 1 `entries` entries of 14 values (id, msbt n, ..., lm button at 6),
//    group 2 two records of 4, group 3 three pages of 24 (page 2 "MmenWifi_": ids 13 - 20 on the game's lm buttons, its count at +12, -1
//    after).
//  - SynthMsbt: a big-endian MSBT (LBL1 / ATR1 / TXT2) of `n` labels.
//  - SynthMovie: a lumen movie whose root places btn_04 (100, 300), btn_06 (100, 500) and btn_07 (off screen); btn_06's sprite holds an
//    anim -> base (plate, icon) and txt_mc -> btn_text_n (the title: a baked shape, or with textTitle a text field MmenWifi_6$3); btn_04
//    holds a btn_text_n with the text field MmenMain_4$3 (the font to copy). Its colour table (F002): row 0 (256, 256, 256, 256), row 1
//    black (with noBlack (29, 29, 29, 0): no black row), row 2 white, the text characters' colour.
//  - Unrepair (0222's and 0224's tests): Smash4AddFriendData.h's movie made as an earlier patch made it: UNDO_BOX the title back on its
//    source's text box (0214 / 0221), UNDO_COLOUR its source's colour (0214 / 0221 / 0222).
#pragma once
#include "Cafe/Smash4/Smash4AddFriendData.h"
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>

namespace AfSynth
{
	inline void P32(std::vector<uint8_t>& o, uint32_t v) { for (int s = 24; s >= 0; s -= 8) o.push_back((uint8_t)(v >> s)); }
	inline void P16(std::vector<uint8_t>& o, uint32_t v) { o.push_back((uint8_t)(v >> 8)); o.push_back((uint8_t)v); }
	inline uint32_t F(float f) { uint32_t w; std::memcpy(&w, &f, 4); return w; }

	// ---------------------------------------------------------------- ui_button_sequence.bin
	struct BseqOpts
	{
		uint32_t entries = 115;           // ids 0 .. entries - 1
		uint32_t pageCount = 8;           // the Online page's count
		int64_t lmOf17 = 3;               // id 17's lm button
		bool extraGroup = false;          // a 4th group
		int64_t entry116Msbt = -1;        // >= 0: an entry 116 (msbt this, lm button 7) appended
		bool list116 = false;             // the page lists 116 9th
	};
	inline std::vector<uint8_t> SynthButtonSeq(const BseqOpts& op = {})
	{
		std::vector<uint8_t> o{ 0xFF, 0xFF, 0, 0, 0, 0, 0, 0 };
		auto grp = [&](uint32_t n) { o.push_back(0x20); P32(o, n); };
		auto i32 = [&](int64_t v) { o.push_back(5); P32(o, (uint32_t)v); };
		auto s8 = [&](int64_t v) { o.push_back(1); o.push_back((uint8_t)v); };
		auto u8 = [&](int64_t v) { o.push_back(2); o.push_back((uint8_t)v); };
		auto str = [&](const char* s) { o.push_back(8); P32(o, (uint32_t)strlen(s) + 1); o.insert(o.end(), s, s + strlen(s) + 1); };
		const uint32_t n1 = op.entries + (op.entry116Msbt >= 0 ? 1 : 0);
		grp(n1);
		auto entry = [&](int64_t id, int64_t msbt, int64_t lm) {
			i32(id); s8(msbt); i32(1); s8(1); i32(0); s8(0); s8(lm); i32(-1);
			for (int k = 0; k < 6; k++)
				u8(0);
		};
		const int64_t online[8] = { 1, 2, 5, 5, 3, 6, 6, 4 };     // the game's ids 13 - 20's lm buttons
		for (uint32_t id = 0; id < op.entries; id++)
			entry(id, id % 9, id == 17 ? op.lmOf17 : (id >= 13 && id <= 20 ? online[id - 13] : 1));
		if (op.entry116Msbt >= 0)
			entry(116, op.entry116Msbt, 7);
		grp(2);
		for (int k = 0; k < 8; k++)
			i32(k);
		grp(3);
		const char* names[] = { "MmenMain_", "MmenMelee_", "MmenWifi_" };
		for (int p = 0; p < 3; p++)
		{
			i32(p);
			str(names[p]);
			s8(0);
			str("0.0");
			str("menu");
			i32(1);
			u8(0);
			u8(0);
			for (int k = 0; k < 4; k++)
				i32(-1);
			const uint32_t cnt = p == 2 ? op.pageCount + (op.list116 ? 1 : 0) : 3;
			s8(cnt);
			for (uint32_t k = 0; k < 11; k++)
			{
				if (p == 2 && k < op.pageCount)
					i32(13 + k);
				else if (p == 2 && op.list116 && k == op.pageCount)
					i32(116);
				else if (p != 2 && k < 3)
					i32(k);
				else
					i32(-1);
			}
		}
		if (op.extraGroup)
			grp(0);
		return o;
	}

	// ---------------------------------------------------------------- menu.msbt
	inline std::vector<uint8_t> SynthMsbt(const std::vector<std::pair<std::string, std::string>>& labels, uint32_t groups = 7,
		bool extraSection = false)
	{
		auto hash = [&](const std::string& s) { uint32_t h = 0; for (unsigned char c : s) h = h * 0x492 + c; return h % groups; };
		std::vector<std::vector<size_t>> b(groups);
		for (size_t k = 0; k < labels.size(); k++)
			b[hash(labels[k].first)].push_back(k);
		std::vector<uint8_t> lbl, ent;
		P32(lbl, groups);
		for (const auto& g : b)
		{
			P32(lbl, (uint32_t)g.size());
			P32(lbl, 4 + 8 * groups + (uint32_t)ent.size());
			for (size_t k : g)
			{
				ent.push_back((uint8_t)labels[k].first.size());
				ent.insert(ent.end(), labels[k].first.begin(), labels[k].first.end());
				P32(ent, (uint32_t)k);
			}
		}
		lbl.insert(lbl.end(), ent.begin(), ent.end());
		std::vector<uint8_t> atr, txt, body;
		P32(atr, (uint32_t)labels.size());
		P32(atr, 0);
		P32(txt, (uint32_t)labels.size());
		for (const auto& l : labels)
		{
			P32(txt, 4 + 4 * (uint32_t)labels.size() + (uint32_t)body.size());
			for (char c : l.second)
				P16(body, (uint8_t)c);
			P16(body, 0);
		}
		txt.insert(txt.end(), body.begin(), body.end());
		std::vector<uint8_t> o{ 'M', 's', 'g', 'S', 't', 'd', 'B', 'n', 0xFE, 0xFF, 0, 0, 1, 3, 0, 3, 0, 0, 0, 0 };
		o.resize(0x20, 0);
		auto sec = [&](const char* m, const std::vector<uint8_t>& x) {
			const size_t st = o.size();
			o.insert(o.end(), m, m + 4);
			P32(o, (uint32_t)x.size());
			o.insert(o.end(), 8, 0);
			o.insert(o.end(), x.begin(), x.end());
			while ((o.size() - st) % 16)
				o.push_back(0xAB);
		};
		sec("LBL1", lbl);
		sec("ATR1", atr);
		sec("TXT2", txt);
		if (extraSection)
			sec("NLI1", { 0, 0, 0, 0 });
		o[0x12] = (uint8_t)(o.size() >> 24);
		o[0x13] = (uint8_t)(o.size() >> 16);
		o[0x14] = (uint8_t)(o.size() >> 8);
		o[0x15] = (uint8_t)o.size();
		return o;
	}
	inline std::vector<std::pair<std::string, std::string>> MenuLabels(uint32_t n = 40)
	{
		std::vector<std::pair<std::string, std::string>> l;
		for (uint32_t k = 0; k < n; k++)
			l.emplace_back((k % 3 ? "MmenMain_" : "MmenWifi_") + std::to_string(k), "Text " + std::to_string(k));
		return l;
	}

	// ---------------------------------------------------------------- wifi.lm
	struct MovieOpts
	{
		bool textTitle = false;           // btn_06's title a text field (MmenWifi_6$3), not a baked shape
		bool noBtn07 = false;             // the root doesn't place btn_07
		bool installed = false;           // a symbol MmenWifi_8$3 (the old package's)
		bool noBlack = false;             // 0224: no colour row whose red, green and blue are 0
	};
	inline std::vector<uint8_t> SynthMovie(const MovieOpts& op = {})
	{
		// ids: 1 plate, 2 icon picture, 3 degenerate, 4 title (shape or text), 5 the font's text, 6 btn_04's btn_text_n, 7 icon,
		// 8 btn_06's btn_text_n, 9 txt_mc, 10 base, 11 anim, 12 btn_06, 13 btn_04, 14 root
		std::vector<std::string> sy{ "", "btn_04", "btn_06", "btn_07", "anim", "base", "icon", "btn_text_n", "txt_mc", "MmenMain_4$3",
			"MmenWifi_6$3", "plate", "Hello" };
		if (op.installed)
			sy.push_back("MmenWifi_8$3");
		auto S = [&](const char* s) { for (uint32_t k = 0; k < sy.size(); k++) if (sy[k] == s) return k; return 0u; };
		struct Tg { uint32_t t; std::vector<uint8_t> b; };
		std::vector<Tg> T;
		auto words = [](std::initializer_list<uint32_t> w) { std::vector<uint8_t> b; for (uint32_t x : w) P32(b, x); return b; };
		{
			std::vector<uint8_t> b;
			P32(b, (uint32_t)sy.size());
			for (const auto& s : sy)
			{
				P32(b, (uint32_t)s.size());
				b.insert(b.end(), s.begin(), s.end());
				b.insert(b.end(), ((s.size() + 4) & ~(size_t)3) - s.size(), 0);
			}
			T.push_back({ 0xF001, b });
		}
		{
			std::vector<uint8_t> b;
			P32(b, 3);
			for (uint32_t v : { 256u, 256u, 256u, 256u })
				P16(b, v);
			for (uint32_t v : { op.noBlack ? 29u : 0u, op.noBlack ? 29u : 0u, op.noBlack ? 29u : 0u, op.noBlack ? 0u : 256u })
				P16(b, v);
			for (uint32_t v : { 255u, 255u, 255u, 255u })
				P16(b, v);
			T.push_back({ 0xF002, b });
		}
		T.push_back({ 0xF103, words({ 4, F(0), F(0), F(100), F(300), F(100), F(500), F(5000), F(900) }) });
		T.push_back({ 0xF004, words({ 1, F(-1), F(-1), F(1), F(1) }) });
		T.push_back({ 0xF00C, words({ 0, 1, 2, 14, 0xFFFFFFFF, 14, 0, 0, F(1920), F(1080), 0, 0 }) });
		T.push_back({ 0xF00D, words({ op.textTitle ? 3u : 4u, 0, 8, 0, op.textTitle ? 2u : 1u, 0, 0, 0 }) });
		auto shape = [&](uint32_t id, uint32_t atlas, float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1) {
			T.push_back({ 0xF022, words({ id, 0, 0, 0, 1 }) });
			std::vector<uint8_t> g;
			P32(g, atlas);
			P16(g, 65);
			P16(g, 4);
			P32(g, 6);
			const float vx[4][4] = { { x0, y1, u0, v1 }, { x0, y0, u0, v0 }, { x1, y0, u1, v0 }, { x1, y1, u1, v1 } };
			for (const auto& v : vx)
				for (float f : v)
					P32(g, F(f));
			for (uint32_t k : { 0, 1, 2, 0, 2, 3 })
				P16(g, k);
			T.push_back({ 0xF024, g });
		};
		shape(1, 0, -200, -40, 200, 40, 0.25f, 0.5f, 0.75f, 0.625f);   // the plate (the texel (0.5, 0.5625))
		shape(2, 1, -20, -20, 20, 20, 0, 0, 1, 1);                     // the icon's picture
		shape(3, 1, 0, 0, 0, 0, 0, 0, 0, 0);                           // a degenerate one
		if (!op.textTitle)
			shape(4, 3, -60, -10, 60, 14, 0, 0, 1, 1);                 // the baked title
		auto sprite = [&](uint32_t id) { T.push_back({ 0x27, words({ id, 0, 0, 0, 1, 0, 0 }) }); T.push_back({ 0x1, words({ 0, 1 }) }); };
		auto place = [&](uint32_t ch, uint32_t name, uint32_t xf) {
			T.push_back({ 0x4, words({ ch, 0, 0, name, 0, 0x10000, 0, xf, 0, 0, 0, 0 }) });
		};
		sprite(6);  place(5, S("MmenMain_4$3"), 0xFFFFFFFF);
		sprite(7);  place(3, 0, 0xFFFFFFFF); place(2, 0, 0xFFFFFFFF);
		sprite(8);  place(4, op.textTitle ? S("MmenWifi_6$3") : 0, 0xFFFFFFFF);
		sprite(9);  place(8, S("btn_text_n"), 0xFFFFFFFF);
		sprite(10); place(1, S("plate"), 0xFFFFFFFF); place(7, S("icon"), 0xFFFFFFFF);
		sprite(11); place(10, S("base"), 0xFFFFFFFF); place(9, S("txt_mc"), 0xFFFFFFFF);
		sprite(12); place(11, S("anim"), 0xFFFFFFFF);
		sprite(13); place(6, S("btn_text_n"), 0xFFFFFFFF);
		// the root: two frames placing the three buttons
		T.push_back({ 0x27, words({ 14, 0, 0, 0, 2, 0, 0 }) });
		for (int f = 0; f < 2; f++)
		{
			T.push_back({ 0x1, words({ (uint32_t)f, 3 }) });
			place(13, S("btn_04"), 0x80000001);
			place(12, S("btn_06"), 0x80000002);
			if (!op.noBtn07)
				place(13, S("btn_07"), 0x80000003);
		}
		// the text characters after the root, as the game's movies keep them
		auto text = [&](uint32_t id, uint32_t sym) {
			T.push_back({ 0x25, words({ id, 0, sym, 0, 2, 96, 0, 0, 196607, 16842753, 1, F(30), 0, 0, 0, 0x40000000 }) });
		};
		text(5, S("Hello"));
		if (op.textTitle)
			text(4, S("Hello"));
		T.push_back({ 0xFF00, {} });
		std::vector<uint8_t> o{ 'L', 'M', 'B', 0 };
		o.resize(0x40, 0);
		for (const auto& t : T)
		{
			P32(o, t.t);
			P32(o, (uint32_t)(t.b.size() / 4));
			o.insert(o.end(), t.b.begin(), t.b.end());
		}
		o[0x1C] = (uint8_t)(o.size() >> 24);
		o[0x1D] = (uint8_t)(o.size() >> 16);
		o[0x1E] = (uint8_t)(o.size() >> 8);
		o[0x1F] = (uint8_t)o.size();
		return o;
	}
	// 0222 / 0224: the movie as an earlier patch made it, from Smash4AddFriendData::Movie's output (or add_friend_button.py's): the new
	// title's text character (the text character after the one it was copied from, its placeholder the title) with UNDO_BOX back on its
	// source's box and alignment, the last bounds row (its own) dropped (0214's package, 0221's edit), with UNDO_COLOUR back on its source's
	// colour row, the last colour row dropped when it was added for it (the only black one: 0214, 0221, 0222). Empty when out isn't such a
	// movie.
	constexpr int UNDO_BOX = 1, UNDO_COLOUR = 2;
	inline std::vector<uint8_t> Unrepair(const std::vector<uint8_t>& out, int what = UNDO_BOX | UNDO_COLOUR)
	{
		namespace L = Smash4AddFriendData::lm;
		L::Movie m;
		if (!m.Parse(out.data(), out.size()).empty())
			return {};
		auto& b = m.T[(size_t)m.First(L::T_BOUNDS)].b;
		const uint32_t rows = (uint32_t)b[0] << 24 | (uint32_t)b[1] << 16 | (uint32_t)b[2] << 8 | b[3];
		for (size_t k = 1; k < m.T.size(); k++)
		{
			if (m.T[k].type != L::T_TEXT || m.T[k - 1].type != L::T_TEXT || m.Name(L::Words(m.T[k].b)[2]) != Smash4AddFriendData::TITLE)
				continue;
			auto tw = L::Words(m.T[k].b);
			const auto sw = L::Words(m.T[k - 1].b);
			if (rows == 0 || tw[5] != rows - 1 || b.size() != 4 + 16 * (size_t)rows)
				return {};
			if (what & UNDO_COLOUR)
			{
				auto& c = m.T[(size_t)m.First(L::T_COLOURS)].b;
				const uint32_t n = (uint32_t)c[0] << 24 | (uint32_t)c[1] << 16 | (uint32_t)c[2] << 8 | c[3];
				uint32_t blacks = 0;
				for (uint32_t r = 0; r < n; r++)
					blacks += L::Black(m, r) ? 1 : 0;
				if (n == 0 || !L::Black(m, tw[4]) || c.size() != 4 + 8 * (size_t)n)
					return {};
				if (tw[4] == n - 1 && blacks == 1)
				{
					c.resize(c.size() - 8);
					c[0] = (uint8_t)((n - 1) >> 24);
					c[1] = (uint8_t)((n - 1) >> 16);
					c[2] = (uint8_t)((n - 1) >> 8);
					c[3] = (uint8_t)(n - 1);
				}
				tw[4] = sw[4];
			}
			if (what & UNDO_BOX)
			{
				tw[5] = sw[5];
				tw[8] = sw[8];
				b.resize(b.size() - 16);
				b[0] = (uint8_t)((rows - 1) >> 24);
				b[1] = (uint8_t)((rows - 1) >> 16);
				b[2] = (uint8_t)((rows - 1) >> 8);
				b[3] = (uint8_t)(rows - 1);
			}
			m.T[k].b = L::Pack(tw);
			return m.Write();
		}
		return {};
	}
}
