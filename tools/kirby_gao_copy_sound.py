#!/usr/bin/env python3
"""Kirby's Incineroar copy sounds (fighters/kirby/specials.md "Incineroar copy"): Ultimate's vc_kirby_copy_gaogaen_01
and Darkest Lariat's five se_gaogaen_special_N01 - N05 in Incineroar's Kirby-copy voice bank,
fighter/gaogaen/sound/snd_se_vc_Kirby_copy_Gaogaen.nus3bank, and its label row grown in soundlabeltable.bin.

  python3 tools/kirby_gao_copy_sound.py BASE_BANK ULT_VOICE ULT_SE SOUNDLABELTABLE OUT_DIR [--check]

BASE_BANK: the installed snd_se_vc_Kirby_copy_Gaogaen.nus3bank (the Incineroar port ships Bowser's Kirby-copy bank under
that name: BINF snd_se_vc_Kirby_copy_Koopa, id 2088, soundlabeltable row 0x6E; tones snd_vc_kirby_copy_Koopa_01 / 02,
snd_se_kirby_copy_Koopa_01 / 02). ULT_VOICE: Ultimate's sound/bank/fighter_voice/vc_kirby_copy_gaogaen (.nus3audio /
.nus3bank: one tone, vc_kirby_copy_gaogaen_01, -1 dB). ULT_SE: Ultimate's sound/bank/fighter/se_gaogaen.
SOUNDLABELTABLE: the install's sound/config/soundlabeltable.bin (Incineroar v2's is the newest any package ships).
Writes OUT_DIR/fighter/gaogaen/sound/snd_se_vc_Kirby_copy_Gaogaen.nus3bank and OUT_DIR/sound/config/soundlabeltable.bin.

The game loads the bank for an Incineroar player because his copy-list row has COPY_VOICE (tools/kirby_copy_more_cave.py,
kind x 0x11 + 0xF -> his Cap name "Gaogaen"). Tone 0 (id 0x6E0000) gets Ultimate's voice (its IDSP as it is, its
volume); the other tones and the bank id stay. Darkest Lariat's sounds are added as tones 4 - 8 (Ultimate's
se_gaogaen_special_N01 - N05, as Incineroar's own snd_se_Gaogaen tones 176 - 180, ids 0x1000DC - 0x1000E0): a sound id
is matched against the banks of the fighter playing it (docs/ultimate-fighter-port.md "Sounds"), and Kirby's are his
own and this Kirby-copy bank, not Incineroar's se bank (row 0x10, id 2016), so his 0x1000DC... would be silent. Row 0x6E
of soundlabeltable grows by their labels (4 - 8; every other row as it was): ids 0x6E0004 - 0x6E0008. Kirby's MSC plays
0x6E0000 at the lariat's frame 1 and 0x6E0004 - 8 at 1 / 19 / 33 / 45 / 58 (Ultimate's Kirby copy sound script:
vc_kirby_copy_gaogaen_01 and se_gaogaen_special_n01 at 1, n02 19, n03 33, n04 45, n05 58). Bowser's own
Kirby-copy bank has the same id (2088): with a Bowser and an Incineroar in one match, as before this change, the game
has two banks of that id.

--check: the written bank's tone 0 and tones 4 - 8 hold Ultimate's data, tones 1 - 3 and the BINF as the base's; the
table's row 0x6E is [0 .. 8] and every other row as it was.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fighter_own_bank as fb  # noqa: E402
import minecraft_sound as ms  # noqa: E402
import ultimate_sound as us  # noqa: E402

VOICE = 'vc_kirby_copy_gaogaen_01'
TONE = 0                    # snd_vc_kirby_copy_Koopa_01
SOUND_ID = 0x6E0000         # row 0x6E (bank 2088), label 0
ROW, BANK_ID = 0x6E, 2088
SES = ['se_gaogaen_special_N0%d' % i for i in range(1, 6)]
FIRST_SE = 4                # tones / labels 4 - 8


def build(base, ult, ult_se, table):
    data = open(base, 'rb').read()
    name, bid = fb.binf(data)
    assert bid == BANK_ID, (name, bid)
    tones, _first = us.ult_tones(ult)
    blob, vol = next((b, v) for n, b, v in tones if n == VOICE)
    se, _f = us.ult_tones(ult_se)
    news = [('snd_se_kirby_copy_Gaogaen_' + n[len('se_gaogaen_'):], b, v) for want in SES
            for n, b, v in se if n == want]
    assert len(news) == len(SES) and all(b for _n, b, _v in news), 'Ultimate se missing'
    _s, have = ms.tones_of(data)
    assert len(have) == FIRST_SE, 'the base bank has %d tones (Bowser\'s Kirby-copy bank: 4)' % len(have)
    out, first = us.bank(data, '', name, bid, news, us.template_tone(data), replace={TONE: (blob, vol)})
    assert first == FIRST_SE
    t = fb.Table(open(table, 'rb').read())
    assert t.row_of(BANK_ID) == ROW and t.tones(ROW) == list(range(FIRST_SE)), t.tones(t.row_of(BANK_ID))
    t.set_row(ROW, list(range(FIRST_SE + len(SES))))
    return out, [blob] + [b for _n, b, _v in news], (name, bid), t.data()


def check(base, out, blobs, table, new_table):
    a, b = ms.tones_of(open(base, 'rb').read())[1], ms.tones_of(out)[1]
    assert len(b) == len(a) + len(SES), 'tone count'
    bad = 0
    t0, t1 = fb.Table(open(table, 'rb').read()), fb.Table(new_table)
    for r in range(len(t0.rows)):
        want = list(range(FIRST_SE + len(SES))) if r == ROW else t0.tones(r) if t0.rows[r][0] != 0xFFFFFFFF else None
        got = t1.tones(r) if t1.rows[r][0] != 0xFFFFFFFF else None
        if want != got or t0.rows[r][0] != t1.rows[r][0]:
            print('FAIL soundlabeltable row 0x%X' % r, file=sys.stderr)
            bad += 1
    for x in blobs:
        if x not in out:
            print('FAIL an Ultimate tone is not in the bank', file=sys.stderr)
            bad += 1
    for i, (x, y) in enumerate(zip(a, b)):
        hx, nx, _rx = ms.parse_entry(bytes(x))
        hy, ny, _ry = ms.parse_entry(bytes(y))
        if nx != ny or hx != hy:
            print('FAIL tone %d: %s -> %s' % (i, nx, ny), file=sys.stderr)
            bad += 1
    if fb.binf(out) != fb.binf(open(base, 'rb').read()):
        print('FAIL BINF changed', file=sys.stderr)
        bad += 1
    print('%s tones %d (tone %d = %s, %d - %d = %s), BINF %s, row 0x%X %s' % (
        'ok  ' if not bad else 'FAIL', len(b), TONE, VOICE, FIRST_SE, FIRST_SE + len(SES) - 1, ', '.join(SES),
        fb.binf(out), ROW, t1.tones(ROW)), file=sys.stderr)
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 5:
        sys.exit(__doc__)
    out, blobs, binf, table = build(*args[:4])
    bank = os.path.join(args[4], 'fighter/gaogaen/sound/snd_se_vc_Kirby_copy_Gaogaen.nus3bank')
    tab = os.path.join(args[4], 'sound/config/soundlabeltable.bin')
    for p, d in ((bank, out), (tab, table)):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(d)
    print('%s: %d bytes (BINF %s / %d), tone %d -> %s (0x%X), tones %d - %d -> lariat 0x%X - 0x%X; %s' % (
        bank, len(out), binf[0], binf[1], TONE, VOICE, SOUND_ID, FIRST_SE, FIRST_SE + len(SES) - 1,
        (ROW << 16) + FIRST_SE, (ROW << 16) + FIRST_SE + len(SES) - 1, tab), file=sys.stderr)
    if '--check' in sys.argv:
        sys.exit(1 if check(args[0], out, blobs, args[3], table) else 0)


if __name__ == '__main__':
    main()
