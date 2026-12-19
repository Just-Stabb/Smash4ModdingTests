// The console G line (src/ghash.c) against the Cemu probe's own code (0105's Mix64 / HashBytes / GManager / GReadObj /
// GHashObj / GFrame, copied here as they are in cemu/patches/0105-smash4-probe-rollback.patch, with Cemu's guest-memory
// calls given a big-endian image as Cemu's MMU does on a little-endian PC). Built and run on a PC by run_tests.sh.
// The reference leaves out "ground" exactly where src/ghash.c does, so both lines must be equal byte for byte.
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <random>
#include <string>
#include <vector>
#include <algorithm>

extern "C" {
#include "../src/ghash.h"
}

typedef uint8_t uint8;
typedef uint32_t uint32;
typedef uint64_t uint64;

// ---- a guest memory image (big-endian), as Cemu's memory_* calls see it
static const uint32 BASE = 0x10000000, SIZE = 0x01000000;
static std::vector<uint8> img(SIZE);
static uint8* memory_base = nullptr;   // memory_base + guest address = the byte (as in Cemu)
static bool memory_isAddressRangeAccessible(uint32 a, uint32 n) { return a >= BASE && (uint64)a + n <= (uint64)BASE + SIZE; }
static uint32 memory_readU32(uint32 a) { const uint8* p = &img[a - BASE]; return (uint32)p[0] << 24 | (uint32)p[1] << 16 | (uint32)p[2] << 8 | p[3]; }
static uint8 memory_readU8(uint32 a) { return img[a - BASE]; }
static void W32(uint32 a, uint32 v) { uint8* p = &img[a - BASE]; p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }

// ---- 0105's code (cemu/patches/0105-smash4-probe-rollback.patch), unchanged but for "ground"
namespace ref {
	constexpr uint32 RNG_BASE = 0x105759C0;
	constexpr uint32 G_OBJ_HOLDER = 0x1035184C;
	constexpr uint32 G_FIGHTER_MGR = 0x102F7024;
	constexpr uint32 G_BATTLE = 0x10470D00;
	constexpr uint32 G_MATCH_CLOCK = 0x104881F0;
	constexpr uint32 G_FM_WORDS = 0x70, G_FM_WORDS_END = 0xC0;
	constexpr uint32 G_FE_RECORD = 0x80, G_FE_RECORD_END = 0x9EC;
	constexpr uint32 G_FE_SIZE = 0x1600;
	struct GCat { const char* name; const char* field; uint32 stride; };
	static const GCat G_CAT[5] = { { "fighter", "f", 0x76B0 }, { "weapon", "wp", 0x1E20 }, { "category 2", "c2", 0x34D8 }, { "category 3", "c3", 0x170 },
		{ "item", "it", 0x3B88 } };
	constexpr uint32 G_MAX_ENTRIES = 4096;
	constexpr uint32 G_MAX_ENERGIES = 16;
	constexpr uint32 G_NONE = 0xFFFFFFFF;

	static inline uint64 Mix64(uint64 h)
	{
		h ^= h >> 33; h *= 0xFF51AFD7ED558CCDull; h ^= h >> 33; h *= 0xC4CEB9FE1A85EC53ull; h ^= h >> 33; return h;
	}
	static uint64 HashBytes(const uint8* p, size_t n, uint64 seed)
	{
		constexpr uint64 P1 = 0x9E3779B185EBCA87ull, P2 = 0xC2B2AE3D27D4EB4Full, P3 = 0x165667B19E3779F9ull, P4 = 0x85EBCA77C2B2AE63ull;
		uint64 a = seed ^ P1, b = seed ^ P2, c = seed ^ P3, d = seed ^ P4;
		size_t i = 0;
		for (; i + 32 <= n; i += 32)
		{
			uint64 x[4];
			memcpy(x, p + i, 32);
			a = std::rotl(a ^ x[0], 31) * P1; b = std::rotl(b ^ x[1], 27) * P2; c = std::rotl(c ^ x[2], 33) * P3; d = std::rotl(d ^ x[3], 29) * P4;
		}
		if (i < n)
		{
			uint64 x[4] = {};
			memcpy(x, p + i, n - i);
			a = std::rotl(a ^ x[0], 31) * P1; b = std::rotl(b ^ x[1], 27) * P2; c = std::rotl(c ^ x[2], 33) * P3; d = std::rotl(d ^ x[3], 29) * P4;
		}
		return Mix64(a ^ std::rotl(b, 17) ^ std::rotl(c, 31) ^ std::rotl(d, 47) ^ (uint64)n);
	}
	struct GObj
	{
		uint32 cat = 0, index = 0, id = 0, kind = 0;
		uint32 status = G_NONE, motion = G_NONE, frame = 0;
		uint32 pos[3] = {}, lr = 0;
		bool posture = false;
		uint32 damage = 0, shield = 0;
		uint32 nEnergy = 0;
		uint32 energy[G_MAX_ENERGIES][3] = {};
	};
	static bool GOk(uint32 a, uint32 n = 4) { return a >= 0x10000000 && (a & 3) == 0 && a + n > a && memory_isAddressRangeAccessible(a, n); }
	static uint32 GU32(uint32 a) { return GOk(a) ? memory_readU32(a) : 0; }
	static bool GManager(uint32 cat, uint32& entries, uint32& count)
	{
		entries = count = 0;
		const uint32 holder = GU32(G_OBJ_HOLDER);
		const uint32 mgr = GOk(holder, 0x14) ? GU32(holder + 4 * cat) : 0;
		if (!GOk(mgr, 0xC)) return false;
		entries = GU32(mgr);
		count = std::min<uint32>(GU32(mgr + 8), G_MAX_ENTRIES);
		if (!count || !GOk(entries, count * G_CAT[cat].stride)) { count = 0; return false; }
		return true;
	}
	static void GReadObj(uint32 cat, uint32 index, uint32 e, GObj& o)
	{
		o = GObj(); o.cat = cat; o.index = index; o.id = GU32(e); o.kind = GU32(e + 4);
		const uint32 acc = GU32(e + 0xC);
		if (!GOk(acc, 0x58)) return;
		const uint32 po = GU32(acc + 0x18), st = GU32(acc + 0x20), wm = GU32(acc + 0x28), km = GU32(acc + 0x34), mo = GU32(acc + 0x44), dm = GU32(acc + 0x54);
		if (GOk(po, 0x64)) { o.posture = true; o.pos[0] = GU32(po + 0x10); o.pos[1] = GU32(po + 0x14); o.pos[2] = GU32(po + 0x18); o.lr = GU32(po + 0x60); }
		if (GOk(st, 0x4C)) o.status = GU32(st + 0x48);
		if (GOk(mo, 0x40)) { o.motion = GU32(mo + 0x38); o.frame = GU32(mo + 0x3C); }
		if (GOk(km, 0x18))
		{
			o.nEnergy = std::min<uint32>(GU32(km + 0xC), G_MAX_ENERGIES);
			if (!GOk(km + 0x18, o.nEnergy * 0x10)) o.nEnergy = 0;
			for (uint32 i = 0; i < o.nEnergy; i++)
			{
				const uint32 en = GU32(km + 0x18 + 0x10 * i);
				if (!GOk(en, 0x1C)) continue;
				o.energy[i][0] = GU32(en); o.energy[i][1] = GU32(en + 4); o.energy[i][2] = memory_readU8(en + 0x18);
			}
		}
		if (cat == 0)
		{
			if (GOk(dm, 0x10)) o.damage = GU32(GU32(dm + 0xC));
			if (GOk(wm, 0xC)) o.shield = GU32(GU32(GU32(GU32(wm + 8)) + 4) + 3 * 4);
		}
	}
	static uint64 GHashObj(const GObj& o)
	{
		uint32 w[16 + G_MAX_ENERGIES * 3];
		uint32 n = 0;
		w[n++] = o.cat; w[n++] = o.index; w[n++] = o.id >> 16; w[n++] = o.cat == 0 ? o.kind : 0; w[n++] = o.status; w[n++] = o.motion;
		w[n++] = o.frame; w[n++] = o.pos[0]; w[n++] = o.pos[1]; w[n++] = o.pos[2]; w[n++] = o.lr; w[n++] = o.posture ? 1 : 0;
		w[n++] = o.damage; w[n++] = o.shield; w[n++] = o.nEnergy;
		for (uint32 i = 0; i < o.nEnergy; i++) { w[n++] = o.energy[i][0]; w[n++] = o.energy[i][1]; w[n++] = o.energy[i][2]; }
		return HashBytes((const uint8*)w, n * 4, 0x47414D45ull);
	}
	static std::string GFrame(uint64& totalOut)
	{
		uint64 total = 0x47414D4553ull;
		std::string fields;
		char buf[64];
		auto add = [&](const std::string& name, uint64 h) {
			snprintf(buf, sizeof(buf), " %s=%016llx", name.c_str(), (unsigned long long)h);
			fields += buf;
			total = Mix64(total ^ h ^ HashBytes((const uint8*)name.data(), name.size(), 0));
		};
		add("rng", HashBytes(memory_base + RNG_BASE, 0x40, 0));
		add("speed", Mix64(GU32(G_BATTLE + 0x1C)));
		add("timer", Mix64(0x54494D4552ull ^ GU32(G_MATCH_CLOCK)));
		GObj o;
		for (uint32 cat = 0; cat < 5; cat++)
		{
			uint32 entries, count;
			const bool have = GManager(cat, entries, count);
			uint64 catHash = Mix64(0x4F424A00ull | cat);
			uint32 live = 0;
			for (uint32 i = 0; have && i < count; i++)
			{
				const uint32 e = entries + i * G_CAT[cat].stride;
				if (memory_readU8(e + 0x1E) < 4) continue;
				live++;
				GReadObj(cat, i, e, o);
				const uint64 h = GHashObj(o);
				if (cat == 0) add("f" + std::to_string(i), h);
				else catHash = Mix64(catHash ^ h) + i;
			}
			if (cat != 0) add(G_CAT[cat].field, Mix64(catHash ^ live));
			else add("fighters", Mix64(live));
		}
		// (GGround: left out, as on the console)
		const uint32 fm = GU32(G_FIGHTER_MGR);
		if (GOk(fm, 0x200))
		{
			add("fm", HashBytes(memory_base + fm + G_FM_WORDS, G_FM_WORDS_END - G_FM_WORDS, 0x464D));
			const uint32 n = std::min<uint32>(GU32(fm + 0x18), 8);
			for (uint32 i = 0; i < n; i++)
			{
				const uint32 e = GU32(fm + 0x24 + 4 * i);
				if (!GOk(e, G_FE_SIZE)) continue;
				add("e" + std::to_string(i), HashBytes(memory_base + e + G_FE_RECORD, G_FE_RECORD_END - G_FE_RECORD, 0x454E5452ull + i));
			}
		}
		totalOut = total;
		return fields;
	}
}

// ---- the console side's accessors over the same image
static int c_ok(void*, uint32_t a, uint32_t n) { return memory_isAddressRangeAccessible(a, n); }
static const uint8_t* c_bytes(void*, uint32_t a) { return &img[a - BASE]; }

static int fails = 0;
static void check(bool ok, const char* what) { printf("%s: %s\n", ok ? "ok  " : "FAIL", what); if (!ok) fails++; }

// a random battle: managers, live and dead entries, modules, energies, the FighterManager and its entries
static void make_world(std::mt19937& r, bool brokenPointers)
{
	for (auto& b : img) b = (uint8)r();
	uint32 next = 0x10D00000;   // the "heap", after .bss
	auto alloc = [&](uint32 n) { uint32 a = next; next += (n + 0x3F) & ~0x3Fu; return a; };
	const uint32 holder = alloc(0x20);
	W32(ref::G_OBJ_HOLDER, holder);
	for (uint32 cat = 0; cat < 5; cat++)
	{
		const uint32 mgr = alloc(0x10);
		W32(holder + 4 * cat, mgr);
		const uint32 count = cat == 0 ? 4 : 1 + r() % 6;
		const uint32 entries = alloc(count * ref::G_CAT[cat].stride);
		W32(mgr, entries);
		W32(mgr + 8, count);
		for (uint32 i = 0; i < count; i++)
		{
			const uint32 e = entries + i * ref::G_CAT[cat].stride;
			img[e + 0x1E - BASE] = (r() % 3) ? 4 + r() % 3 : r() % 4;
			W32(e, (cat << 24) | (i << 16) | (r() & 0xFFFF));
			const uint32 acc = alloc(0x60);
			W32(e + 0xC, (brokenPointers && r() % 4 == 0) ? 0x0C000000 + (r() & 0xFFFC) : acc);
			uint32 mods[6];
			for (auto& m : mods) m = alloc(0x80);
			const uint32 offs[6] = { 0x18, 0x20, 0x28, 0x34, 0x44, 0x54 };
			for (int k = 0; k < 6; k++) W32(acc + offs[k], (brokenPointers && r() % 5 == 0) ? 0 : mods[k]);
			const uint32 nE = r() % 20;   // above 16 too
			W32(mods[3] + 0xC, nE);
			const uint32 energies = alloc(0x10 * 16);
			for (uint32 k = 0; k < 16; k++) { W32(mods[3] + 0x18 + 0x10 * k, k % 3 == 2 && brokenPointers ? 3 : alloc(0x20)); }
			(void)energies;
			const uint32 dmgObj = alloc(0x10);
			W32(mods[5] + 0xC, dmgObj);
			const uint32 w1 = alloc(0x10), w2 = alloc(0x10), w3 = alloc(0x20);
			W32(mods[2] + 8, w1); W32(w1, w2); W32(w2 + 4, w3);
		}
	}
	const uint32 fm = alloc(0x200);
	W32(ref::G_FIGHTER_MGR, fm);
	const uint32 nfe = 1 + r() % 10;
	W32(fm + 0x18, nfe);
	for (uint32 i = 0; i < 8; i++) W32(fm + 0x24 + 4 * i, (r() % 4 == 0) ? 0 : alloc(0x1600));
}

int main()
{
	memory_base = img.data() - BASE;
	std::mt19937 r(12345);
	// the primitives
	bool same = true;
	for (int t = 0; t < 2000 && same; t++)
	{
		const size_t n = r() % 300;
		std::vector<uint8> b(n);
		for (auto& x : b) x = (uint8)r();
		const uint64 seed = ((uint64)r() << 32) | r();
		same = ref::HashBytes(b.data(), n, seed) == rbp_hash_bytes(b.data(), n, seed) && ref::Mix64(seed) == rbp_mix64(seed);
	}
	check(same, "HashBytes / Mix64: 2000 random inputs (0 - 299 bytes) give 0105's values");
	rbp_mem m = { c_ok, c_bytes, nullptr, ref::RNG_BASE, ref::G_OBJ_HOLDER, ref::G_FIGHTER_MGR, ref::G_BATTLE, ref::G_MATCH_CLOCK };
	// whole G lines over random battles, with good and with broken pointers
	int equal = 0, total = 0, countSame = 0, withFighters = 0;
	for (int t = 0; t < 200; t++)
	{
		make_world(r, t % 2 == 1);
		uint64 rt = 0;
		const std::string rf = ref::GFrame(rt);
		char cf[2048];
		rbp_gworld w;
		const uint64 ct = rbp_gline(&m, cf, sizeof(cf), &w);
		countSame += rbp_live_fighters(&m) == w.fighters;
		withFighters += w.fighters > 0;
		total++;
		if (ct == rt && rf == cf) equal++;
		else if (total - equal == 1) printf("  first difference (world %d):\n  ref %016llx%s\n  c   %016llx%s\n", t, (unsigned long long)rt, rf.c_str(), (unsigned long long)ct, cf);
	}
	char msg[128];
	snprintf(msg, sizeof(msg), "G lines over %d random battles (every other with broken pointers): %d the same as 0105's", total, equal);
	check(equal == total, msg);
	snprintf(msg, sizeof(msg), "the quick fighter count (outside a battle) = the G line's in %d of %d battles (%d with fighters)",
		countSame, total, withFighters);
	check(countSame == total && withFighters > 0, msg);
	// the world values
	make_world(r, false);
	W32(ref::G_BATTLE + 0x14, 1234);
	W32(ref::G_MATCH_CLOCK, 99);
	char cf[2048];
	rbp_gworld w;
	rbp_gline(&m, cf, sizeof(cf), &w);
	check(w.battle_frames == 1234 && w.timer == 99 && w.fighters <= 4, "the world values (battle_frames, the match clock, live fighters)");
	// a small buffer is cut, not overrun, and the total is the same
	char small[40];
	memset(small, 'x', sizeof(small));
	uint64 t1 = rbp_gline(&m, small, 24, nullptr);
	uint64 t2 = rbp_gline(&m, cf, sizeof(cf), nullptr);
	check(t1 == t2 && small[23] == 0 && small[24] == 'x', "a short field buffer: cut at its size, the total unchanged");
	char v[4096];
	check(rbp_vfighters(&m, v, sizeof(v)) > 0 && strstr(v, "f") == v, "V lines of the fighters");
	printf("%s\n", fails ? "FAILED" : "all passed");
	return fails ? 1 : 0;
}
