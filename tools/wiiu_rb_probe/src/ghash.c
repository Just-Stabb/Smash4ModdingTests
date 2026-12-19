/* The G line, host-independent (see ghash.h). Every constant and offset is 0105's (cemu/patches/0105-...: GFrame and its
 * helpers); the order of the fields is GFrame's. */
#include "ghash.h"

#include <stdio.h>
#include <string.h>

#define G_NONE 0xFFFFFFFFu
#define G_MAX_ENTRIES 4096u
#define G_MAX_ENERGIES 16u
#define G_FM_WORDS 0x70u
#define G_FM_WORDS_END 0xC0u
#define G_FE_RECORD 0x80u
#define G_FE_RECORD_END 0x9ECu
#define G_FE_SIZE 0x1600u

static const struct {
    const char *field;
    uint32_t stride;
} G_CAT[5] = {{"f", 0x76B0}, {"wp", 0x1E20}, {"c2", 0x34D8}, {"c3", 0x170}, {"it", 0x3B88}};

static uint64_t rotl64(uint64_t x, unsigned r) {
    return (x << r) | (x >> (64u - r));
}

static uint64_t load_le64(const uint8_t *p) {
    uint64_t v = 0;
    for (int i = 7; i >= 0; i--)
        v = (v << 8) | p[i];
    return v;
}

uint64_t rbp_mix64(uint64_t h) {
    h ^= h >> 33;
    h *= 0xFF51AFD7ED558CCDull;
    h ^= h >> 33;
    h *= 0xC4CEB9FE1A85EC53ull;
    h ^= h >> 33;
    return h;
}

/* 0105's HashBytes: four lanes over 32-byte blocks loaded as little-endian 64-bit words (a memcpy on an x86 host) */
uint64_t rbp_hash_bytes(const uint8_t *p, size_t n, uint64_t seed) {
    const uint64_t P1 = 0x9E3779B185EBCA87ull, P2 = 0xC2B2AE3D27D4EB4Full, P3 = 0x165667B19E3779F9ull,
                   P4 = 0x85EBCA77C2B2AE63ull;
    uint64_t a = seed ^ P1, b = seed ^ P2, c = seed ^ P3, d = seed ^ P4;
    size_t i = 0;
    for (; i + 32 <= n; i += 32) {
        a = rotl64(a ^ load_le64(p + i), 31) * P1;
        b = rotl64(b ^ load_le64(p + i + 8), 27) * P2;
        c = rotl64(c ^ load_le64(p + i + 16), 33) * P3;
        d = rotl64(d ^ load_le64(p + i + 24), 29) * P4;
    }
    if (i < n) {
        uint8_t t[32];
        memset(t, 0, sizeof(t));
        memcpy(t, p + i, n - i);
        a = rotl64(a ^ load_le64(t), 31) * P1;
        b = rotl64(b ^ load_le64(t + 8), 27) * P2;
        c = rotl64(c ^ load_le64(t + 16), 33) * P3;
        d = rotl64(d ^ load_le64(t + 24), 29) * P4;
    }
    return rbp_mix64(a ^ rotl64(b, 17) ^ rotl64(c, 31) ^ rotl64(d, 47) ^ (uint64_t) n);
}

static int gok(const rbp_mem *m, uint32_t a, uint32_t n) {
    return a >= 0x10000000u && (a & 3u) == 0 && a + n > a && m->ok(m->ctx, a, n);
}

static uint32_t be32(const uint8_t *p) {
    return ((uint32_t) p[0] << 24) | ((uint32_t) p[1] << 16) | ((uint32_t) p[2] << 8) | p[3];
}

uint32_t rbp_gu32(const rbp_mem *m, uint32_t a) {
    return gok(m, a, 4) ? be32(m->bytes(m->ctx, a)) : 0;
}

static uint8_t gu8(const rbp_mem *m, uint32_t a) {
    /* 0105 reads the byte with memory_readU8 after the entry's range was checked */
    return m->ok(m->ctx, a & ~3u, 4) ? m->bytes(m->ctx, a)[0] : 0;
}

typedef struct {
    uint32_t cat, index, id, kind;
    uint32_t status, motion, frame;
    uint32_t pos[3], lr;
    int posture;
    uint32_t damage, shield;
    uint32_t nEnergy;
    uint32_t energy[G_MAX_ENERGIES][3];
} gobj;

static int gmanager(const rbp_mem *m, uint32_t cat, uint32_t *entries, uint32_t *count) {
    *entries = *count = 0;
    const uint32_t holder = rbp_gu32(m, m->obj_holder);
    const uint32_t mgr = gok(m, holder, 0x14) ? rbp_gu32(m, holder + 4 * cat) : 0;
    if (!gok(m, mgr, 0xC))
        return 0;
    *entries = rbp_gu32(m, mgr);
    uint32_t c = rbp_gu32(m, mgr + 8);
    *count = c < G_MAX_ENTRIES ? c : G_MAX_ENTRIES;
    if (!*count || !gok(m, *entries, *count * G_CAT[cat].stride)) {
        *count = 0;
        return 0;
    }
    return 1;
}

static void gread(const rbp_mem *m, uint32_t cat, uint32_t index, uint32_t e, gobj *o) {
    memset(o, 0, sizeof(*o));
    o->status = o->motion = G_NONE;
    o->cat = cat;
    o->index = index;
    o->id = rbp_gu32(m, e);
    o->kind = rbp_gu32(m, e + 4);
    const uint32_t acc = rbp_gu32(m, e + 0xC);
    if (!gok(m, acc, 0x58))
        return;
    const uint32_t po = rbp_gu32(m, acc + 0x18), st = rbp_gu32(m, acc + 0x20), wm = rbp_gu32(m, acc + 0x28),
                   km = rbp_gu32(m, acc + 0x34), mo = rbp_gu32(m, acc + 0x44), dm = rbp_gu32(m, acc + 0x54);
    if (gok(m, po, 0x64)) {
        o->posture = 1;
        o->pos[0] = rbp_gu32(m, po + 0x10);
        o->pos[1] = rbp_gu32(m, po + 0x14);
        o->pos[2] = rbp_gu32(m, po + 0x18);
        o->lr = rbp_gu32(m, po + 0x60);
    }
    if (gok(m, st, 0x4C))
        o->status = rbp_gu32(m, st + 0x48);
    if (gok(m, mo, 0x40)) {
        o->motion = rbp_gu32(m, mo + 0x38);
        o->frame = rbp_gu32(m, mo + 0x3C);
    }
    if (gok(m, km, 0x18)) {
        uint32_t n = rbp_gu32(m, km + 0xC);
        o->nEnergy = n < G_MAX_ENERGIES ? n : G_MAX_ENERGIES;
        if (!gok(m, km + 0x18, o->nEnergy * 0x10))
            o->nEnergy = 0;
        for (uint32_t i = 0; i < o->nEnergy; i++) {
            const uint32_t en = rbp_gu32(m, km + 0x18 + 0x10 * i);
            if (!gok(m, en, 0x1C))
                continue;
            o->energy[i][0] = rbp_gu32(m, en);
            o->energy[i][1] = rbp_gu32(m, en + 4);
            o->energy[i][2] = gu8(m, en + 0x18);
        }
    }
    if (cat == 0) {
        if (gok(m, dm, 0x10))
            o->damage = rbp_gu32(m, rbp_gu32(m, dm + 0xC));
        if (gok(m, wm, 0xC))
            o->shield = rbp_gu32(m, rbp_gu32(m, rbp_gu32(m, rbp_gu32(m, wm + 8)) + 4) + 3 * 4);
    }
}

static void put_le32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t) v;
    p[1] = (uint8_t) (v >> 8);
    p[2] = (uint8_t) (v >> 16);
    p[3] = (uint8_t) (v >> 24);
}

/* 0105's GHashObj: a host (little-endian) uint32 array, hashed as bytes */
static uint64_t ghash_obj(const gobj *o) {
    uint8_t w[(16 + G_MAX_ENERGIES * 3) * 4];
    uint32_t n = 0;
#define W(v) (put_le32(w + 4 * n, (uint32_t) (v)), n++)
    W(o->cat);
    W(o->index);
    W(o->id >> 16);
    W(o->cat == 0 ? o->kind : 0);
    W(o->status);
    W(o->motion);
    W(o->frame);
    W(o->pos[0]);
    W(o->pos[1]);
    W(o->pos[2]);
    W(o->lr);
    W(o->posture ? 1 : 0);
    W(o->damage);
    W(o->shield);
    W(o->nEnergy);
    for (uint32_t i = 0; i < o->nEnergy; i++) {
        W(o->energy[i][0]);
        W(o->energy[i][1]);
        W(o->energy[i][2]);
    }
#undef W
    return rbp_hash_bytes(w, n * 4, 0x47414D45ull); /* "GAME" */
}

typedef struct {
    char *s;
    size_t cap, len;
    uint64_t total;
} acc_t;

static void add(acc_t *a, const char *name, uint64_t h) {
    if (a->len < a->cap) {
        int k = snprintf(a->s + a->len, a->cap - a->len, " %s=%016llx", name, (unsigned long long) h);
        if (k > 0)
            a->len += (size_t) k;
        if (a->len >= a->cap)
            a->len = a->cap - 1;
    }
    a->total = rbp_mix64(a->total ^ h ^ rbp_hash_bytes((const uint8_t *) name, strlen(name), 0));
}

static uint64_t hash_guest(const rbp_mem *m, uint32_t a, uint32_t n, uint64_t seed) {
    /* 0105 hashes memory_base + a (the guest's own bytes) */
    return rbp_hash_bytes(m->bytes(m->ctx, a), n, seed);
}

uint64_t rbp_gline(const rbp_mem *m, char *fields, size_t cap, rbp_gworld *world) {
    acc_t a = {fields, cap, 0, 0x47414D4553ull}; /* "GAMES" */
    if (cap)
        fields[0] = 0;
    char name[16];
    rbp_gworld wd;
    memset(&wd, 0, sizeof(wd));
    if (gok(m, m->rng_base, 0x40))
        add(&a, "rng", hash_guest(m, m->rng_base, 0x40, 0));
    else
        add(&a, "rng", 0);
    wd.speed_bits = rbp_gu32(m, m->battle + 0x1C);
    wd.battle_frames = rbp_gu32(m, m->battle + 0x14);
    wd.timer = rbp_gu32(m, m->match_clock);
    add(&a, "speed", rbp_mix64(wd.speed_bits));
    add(&a, "timer", rbp_mix64(0x54494D4552ull ^ wd.timer));
    for (uint32_t cat = 0; cat < 5; cat++) {
        uint32_t entries, count;
        const int have = gmanager(m, cat, &entries, &count);
        uint64_t catHash = rbp_mix64(0x4F424A00ull | cat);
        uint32_t live = 0;
        for (uint32_t i = 0; have && i < count; i++) {
            const uint32_t e = entries + i * G_CAT[cat].stride;
            if (gu8(m, e + 0x1E) < 4)
                continue;
            live++;
            gobj o;
            gread(m, cat, i, e, &o);
            const uint64_t h = ghash_obj(&o);
            if (cat == 0) {
                snprintf(name, sizeof(name), "f%u", (unsigned) i);
                add(&a, name, h);
            } else {
                catHash = rbp_mix64(catHash ^ h) + i;
            }
        }
        if (cat != 0) {
            add(&a, G_CAT[cat].field, rbp_mix64(catHash ^ live));
            wd.objects += live;
        } else {
            add(&a, "fighters", rbp_mix64(live));
            wd.fighters = live;
        }
    }
    /* "ground" (0105's GGround) is left out here */
    const uint32_t fm = rbp_gu32(m, m->fighter_mgr);
    if (gok(m, fm, 0x200)) {
        add(&a, "fm", hash_guest(m, fm + G_FM_WORDS, G_FM_WORDS_END - G_FM_WORDS, 0x464D));
        uint32_t n = rbp_gu32(m, fm + 0x18);
        if (n > 8)
            n = 8;
        for (uint32_t i = 0; i < n; i++) {
            const uint32_t e = rbp_gu32(m, fm + 0x24 + 4 * i);
            if (!gok(m, e, G_FE_SIZE))
                continue;
            snprintf(name, sizeof(name), "e%u", (unsigned) i);
            add(&a, name, hash_guest(m, e + G_FE_RECORD, G_FE_RECORD_END - G_FE_RECORD, 0x454E5452ull + i));
        }
    }
    if (world)
        *world = wd;
    return a.total;
}

uint32_t rbp_live_fighters(const rbp_mem *m) {
    uint32_t entries, count, live = 0;
    if (!gmanager(m, 0, &entries, &count))
        return 0;
    for (uint32_t i = 0; i < count; i++)
        live += gu8(m, entries + i * G_CAT[0].stride + 0x1E) >= 4;
    return live;
}

static float bits_f(uint32_t u) {
    float f;
    memcpy(&f, &u, 4);
    return f;
}

size_t rbp_vfighters(const rbp_mem *m, char *out, size_t cap) {
    size_t len = 0;
    if (cap)
        out[0] = 0;
    uint32_t entries, count;
    if (!gmanager(m, 0, &entries, &count))
        return 0;
    for (uint32_t i = 0; i < count && len + 1 < cap; i++) {
        const uint32_t e = entries + i * G_CAT[0].stride;
        if (gu8(m, e + 0x1E) < 4)
            continue;
        gobj o;
        gread(m, 0, i, e, &o);
        int k = snprintf(out + len, cap - len, "%sf%u kind=%u st=%d mo=0x%x fr=%.3f pos=%.4f,%.4f,%.4f lr=%.0f dmg=%.3f",
                         len ? "\n" : "", (unsigned) i, (unsigned) o.kind, (int) o.status, (unsigned) o.motion,
                         bits_f(o.frame), bits_f(o.pos[0]), bits_f(o.pos[1]), bits_f(o.pos[2]), bits_f(o.lr),
                         bits_f(o.damage));
        if (k <= 0)
            break;
        len += (size_t) k;
        if (len >= cap)
            len = cap - 1;
    }
    return len;
}
