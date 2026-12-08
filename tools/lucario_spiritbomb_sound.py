#!/usr/bin/env python3
"""Spirit Bomb / Super Spirit Bomb sounds (fighters/lucario/README.md "Spirit Bomb", fighters/lucariom/README.md "Super
Spirit Bomb"): Dragon Ball Xenoverse 2's own skill SEs put into tones Lucario's and Mega Lucario's banks already have
and nothing plays, in place: the same tones, labels and sound IDs, so sound/config/soundlabeltable.bin is not changed.

  python3 -I tools/lucario_spiritbomb_sound.py WAV_DIR LUCARIO_DIR LUCARIOM_DIR OUT_DIR

WAV_DIR: the skills' cues decoded (tools/xv2acb.py extract, then tools/xv2acb_decode.mjs), named as the ACBs name them:
  python3 -I tools/xv2acb.py extract CAR_BTL_S004_GKD_SE.acb HCA 0 1 2        (Spirit Bomb: Shot_Short, Charge, Shot_L)
  python3 -I tools/xv2acb.py extract CAR_BTL_U040_GKD_SE.acb HCA 0 1 2 3 4 5  (Super Spirit Bomb)
  node tools/xv2acb_decode.mjs HCA_JS_DIR HCA WAV_DIR
LUCARIO_DIR / LUCARIOM_DIR: fighter/lucario and fighter/lucariom as installed (their sound/snd_se_*.nus3bank). Writes
OUT_DIR/fighter/lucario/sound/snd_se_Lucario.nus3bank and OUT_DIR/fighter/lucariom/sound/snd_se_LucarioM.nus3bank.

The tones (TONES): Special_N02 / N03 / N05 / N06 / N07 / L03 are 0.02 s silent placeholders in both banks (the 3DS
version's leftovers); no ACMD (Lucario's, Mega Lucario's, Kirby's: his copy plays Lucario's Aura Sphere tones
Special_N01 / N01_S / M / L and the auraball's N04-N07 _S / _M / _L, which are kept), MSC or sound sequence plays their
labels (tools/lucario_spiritbomb_test.py checks it). Each sound: 48 kHz mono, peak -0.5 dBFS (fighter_own_bank
load_audio), its tone volume (dB) = TARGET - its loudness (the RMS of its 50 ms windows over a tenth of the loudest),
the targets matched to the Aura Sphere tones they stand in for (loudness + volume: the charge loops Special_N01_M / L
-13.8 / -12.6 dB, the releases N05_L / N07_L -7.8 / -7.9, the small shots N05_S / M -11.5 / -10.5, the biggest N06_L
-6.1). The tone volume is kept at +1.5 dB at most (as Lucario's own): XV2's mixes are less dense than Smash's, so
a sound that needs more is raised in its samples, its peaks limited to -0.5 dBFS (limit()).
"""
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)

RATE = 48000

# sound IDs (row << 16 | label): Lucario's snd_se_Lucario = row 0x23, Mega Lucario's snd_se_LucarioM = row 0x867
SB_SE_CHARGE = 0x230060         # Special_N02 (tone 96) <- BRD_S590_ENS_Charge (004's BAC: skill SE cue 2, frame 100)
SB_SE_SHOT = 0x230061           # Special_N03 (tone 97) <- BRD_S590_ENS_Shot_L (BSA entry 0, the ball: cue 3 at its start)
SB_SE_HIT = 0x230063            # Special_N05 (tone 8)  <- BRD_FR4_SP1_DBM_Shot_Short (cue 1: in no BAC / BSA entry)
SSB_SE_KIDAME = 0x8670035       # Special_N02 (tone 96) <- CAR_BTL_U040_GKD_Kidame (040's BAC: cue 0 at 0)
SSB_SE_JUMP = 0x8670036         # Special_N03 (tone 97) <- Jump (cue 1 at 80)
SSB_SE_ACT = 0x8670008          # Special_N05 (tone 8)  <- Act (cue 2 at 150)
SSB_SE_BORN = 0x8670009         # Special_N06 (tone 9)  <- Born (cue 3 at 166)
SSB_SE_FIRE = 0x867000A         # Special_N07 (tone 10) <- Fire (BSA entry 0, the bomb: cue 4 at its start)
SSB_SE_END = 0x867000D          # Special_L03 (tone 13) <- End (BSA entry 10, the explosion: Fire stopped, then cue 5)

SB_QUIETER = 6.0                # v1.3: (Super) Spirit Bomb's startup and flight tones this much quieter (about half as loud)
# v1.4 (the user: "please make the sounds from spirit bomb and super spirit bomb more quiet. They're still loud by
# comparison to other sounds"): every tone of both moves V14_QUIETER dB further down. v1.3's loudness + volume was
# already at or under Aura Sphere's tones it stands in for, but its peaks were up to +1.3 dB (the samples limited to
# -0.5 dBFS and the tone volume +1.5: as loud as Aura Sphere's loudest, N06_L / N07_L), the XV2 mixes are denser (peak-
# limited) and longer (Born 4.5 s, End 3 s, Fire 7.5 s against Aura Sphere's ~1 s). Now every peak is under every
# Aura Sphere tone's and each loudness 4 - 6 dB under its counterpart (README "Sounds")
V14_QUIETER = 5.0
FIRE_KEEP = 7.5                 # s of Fire kept (its 12.6 s, faded over the last 0.5 s): the bomb's flight is at most
FIRE_FADE = 0.5                 # 320 frames and its contact 80 (6.7 s), and a leftover stops by itself

# bank -> [(sound ID, tone index, tone name, the .wav, target dB, seconds kept or None)]
TONES = {
    'lucario': ('snd_se_Lucario', [
        # v1.3 (the user: "the spirit bomb's traveling and startup sounds less loud"): the startup (Charge) and the
        # flight (Shot_L) SB_QUIETER dB under what v1.1 reached: -12.5 / -8.6 (Shot_L's -8.0 stopped at the limiter)
        (SB_SE_CHARGE, 96, 'snd_se_Lucario_Special_N02', 'BRD_S590_ENS_Charge.wav', -12.5 - SB_QUIETER - V14_QUIETER, None),
        (SB_SE_SHOT, 97, 'snd_se_Lucario_Special_N03', 'BRD_S590_ENS_Shot_L.wav', -8.6 - SB_QUIETER - V14_QUIETER, None),
        (SB_SE_HIT, 8, 'snd_se_Lucario_Special_N05', 'BRD_FR4_SP1_DBM_Shot_Short.wav', -10.5 - V14_QUIETER, None),
    ]),
    'lucariom': ('snd_se_LucarioM', [
        # v1.3 (the user: "Do the same to Super Spirit Bomb"): its startup (Kidame, the move's start) and its flight
        # (Fire, from the throw) SB_QUIETER dB under v1.1's -12.0 / -10.0; Jump, Act, Born and End as they were
        (SSB_SE_KIDAME, 96, 'snd_se_LucarioM_Special_N02', 'CAR_BTL_U040_GKD_Kidame.wav', -12.0 - SB_QUIETER - V14_QUIETER, None),
        (SSB_SE_JUMP, 97, 'snd_se_LucarioM_Special_N03', 'CAR_BTL_U040_GKD_Jump.wav', -11.0 - V14_QUIETER, None),
        (SSB_SE_ACT, 8, 'snd_se_LucarioM_Special_N05', 'CAR_BTL_U040_GKD_Act.wav', -11.0 - V14_QUIETER, None),
        (SSB_SE_BORN, 9, 'snd_se_LucarioM_Special_N06', 'CAR_BTL_U040_GKD_Born.wav', -10.0 - V14_QUIETER, None),
        (SSB_SE_FIRE, 10, 'snd_se_LucarioM_Special_N07', 'CAR_BTL_U040_GKD_Fire.wav', -10.0 - SB_QUIETER - V14_QUIETER, FIRE_KEEP),
        (SSB_SE_END, 13, 'snd_se_LucarioM_Special_L03', 'CAR_BTL_U040_GKD_End.wav', -8.2 - V14_QUIETER - 1.3, None),
        # (End: v1.4 from what v1.3 reached, -8.2: its -6.5 target was never met, held by the limiter; 1.3 dB more so its
        # peak is under every Aura Sphere release's, N07_S -1.5 the lowest)
    ]),
}
PLACEHOLDER_MAX = 0.05          # s: a tone replaced must be one of the silent placeholders (no longer than this)
VOL_MAX = 1.5                   # dB: the most any of Lucario's tones is raised (Special_N06_L / N07_L); a sound that
CEILING = 0.944                 # needs more is limited (peaks held at -0.5 dBFS) and raised in its samples instead
LIMIT_MAX = 9.0                 # dB: the most a sound is raised through the limiter


def loudness(pcm):
    """dB: the RMS of the 50 ms windows louder than a tenth of the loudest (the sound, not its silence)"""
    x = np.asarray(pcm, np.float64)
    x = x / 32768.0 if np.abs(x).max() > 2.0 else x
    step = RATE // 20
    w = np.array([np.sqrt((x[k:k + step] ** 2).mean()) for k in range(0, max(1, len(x) - step + 1), step)])
    act = w[w > w.max() * 0.1]
    return 20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-12)


def limit(pcm, gain_db):
    """pcm x gain_db, its peaks held under CEILING (a peak limiter: 2 ms look-ahead, 60 ms release)"""
    x = pcm.astype(np.float64) / 32768.0 * 10 ** (gain_db / 20)
    a = int(RATE * 0.002)
    pk = np.abs(x)
    win = np.lib.stride_tricks.sliding_window_view(np.pad(pk, (a, a)), 2 * a + 1).max(1)
    need = np.minimum(1.0, CEILING / np.maximum(win, 1e-9))
    rel = np.exp(-1.0 / (RATE * 0.06))
    g = np.empty_like(need)
    cur = 1.0
    for k, v in enumerate(need.tolist()):
        cur = v if v < cur else v + (cur - v) * rel
        g[k] = cur
    y = np.clip(x * g, -CEILING, CEILING)
    return np.round(y * 32767).astype(np.int16)


def level(pcm, target):
    """(pcm, tone volume dB): the volume target - loudness, at most VOL_MAX (the rest put in the samples, limited)"""
    vol = target - loudness(pcm)
    if vol > VOL_MAX:
        gain, src = 0.0, pcm
        for _ in range(6):                  # the limiter takes some back: raised again by what is still missing
            gain = min(gain + vol - VOL_MAX, LIMIT_MAX)
            pcm = limit(src, gain)
            vol = target - loudness(pcm)
            if vol <= VOL_MAX + 0.1 or gain >= LIMIT_MAX:
                break
    return pcm, round(min(vol, VOL_MAX), 1)


def pcm_of(path, keep=None):
    import fighter_own_bank as FB
    pcm = FB.load_audio(path)
    if keep is not None and len(pcm) > keep * RATE:
        n = int(keep * RATE)
        f = int(FIRE_FADE * RATE)
        x = pcm[:n].astype(np.float64)
        x[n - f:] *= np.linspace(1.0, 0.0, f)
        pcm = np.round(x).astype(np.int16)
    return pcm


def decode_idsp(b):
    """Namco IDSP (DSP-ADPCM) -> float samples per channel (for the loudness checks)"""
    _m, _z, ch, _rate, n, _ls, _le, il, hs, dh, doff, _size = struct.unpack('>4sI10I', b[:0x30])
    data = np.frombuffer(b[doff:], np.uint8)
    blocks = data[:(len(data) // (il * ch)) * il * ch].reshape(-1, ch, il)
    out = []
    for c in range(ch):
        h = b[hs + dh * c:hs + dh * (c + 1)]
        coefs = struct.unpack('>16h', h[0x1C:0x3C])
        raw = blocks[:, c, :].reshape(-1).tolist()
        y1 = y2 = 0
        s = []
        for f in range(0, len(raw) - 7, 8):
            ps = raw[f]
            sc, ci = 1 << (ps & 15), ps >> 4
            c1, c2 = coefs[2 * ci], coefs[2 * ci + 1]
            for k in range(14):
                byte = raw[f + 1 + k // 2]
                nib = (byte >> 4) if k % 2 == 0 else (byte & 15)
                if nib >= 8:
                    nib -= 16
                v = max(-32768, min(32767, (((nib * sc) << 11) + 1024 + c1 * y1 + c2 * y2) >> 11))
                y2, y1 = y1, v
                s.append(v)
                if len(s) >= n:
                    break
            if len(s) >= n:
                break
        out.append(np.array(s, np.float64) / 32768.0)
    return np.stack(out, 1)


def tone_audio(bank, i):
    """(name, volume dB, IDSP bytes) of tone i"""
    import minecraft_sound as ms
    secs, tones = ms.tones_of(bank)
    pack = dict(secs)[b'PACK']
    _h, name, rest = ms.parse_entry(tones[i])
    off, size = struct.unpack('<II', rest[4:12])
    return name, struct.unpack('<f', rest[12:16])[0], pack[off:off + size]


def build(bank, entries, wav_dir, exe, log):
    """the bank with entries' tones' audio and volume replaced (cementoss_sound's in-place swap)"""
    import cementoss_sound as CS
    import fighter_own_bank as FB
    import minecraft_sound as ms
    import ultimate_sound as US
    name, bank_id = FB.binf(bank)
    _s, tones = ms.tones_of(bank)
    replace = {}
    for sid, ti, tname, wav, target, keep in entries:
        got, _vol, audio = tone_audio(bank, ti)
        assert got == tname, 'tone %d is %s, not %s: not the bank this was made for' % (ti, got, tname)
        n = struct.unpack('>I', audio[0x10:0x14])[0] if audio[:4] == b'IDSP' else 0
        assert n <= PLACEHOLDER_MAX * RATE, '%s is not a silent placeholder (%d samples)' % (tname, n)
        pcm, vol = level(pcm_of(os.path.join(wav_dir, wav), keep), target)
        replace[ti] = (FB.idsp_oneshot(exe, pcm), vol)
        log.append('%s 0x%X tone %d %s <- %s (%.2f s, volume %+.1f dB)' % (name, sid, ti, tname, wav,
                                                                         len(pcm) / RATE, vol))
    blob, _first = US.bank(bank, name + '_', name, bank_id, [], (b'', '', b''), replace)
    return CS.compact(blob)


def main():
    a = sys.argv[1:]
    if len(a) != 4:
        sys.exit(__doc__)
    wav_dir, ldir, mdir, out = a
    import minecraft_music as mm
    exe = mm.dspenc()
    log = []
    try:
        for form, src in (('lucario', ldir), ('lucariom', mdir)):
            bank_name, entries = TONES[form]
            path = os.path.join(src, 'sound', bank_name + '.nus3bank')
            data = build(open(path, 'rb').read(), entries, wav_dir, exe, log)
            dst = os.path.join(out, 'fighter', form, 'sound')
            os.makedirs(dst, exist_ok=True)
            open(os.path.join(dst, bank_name + '.nus3bank'), 'wb').write(data)
    finally:
        if os.path.exists(exe):
            os.remove(exe)
    print('\n'.join(log))
    print('written', out)


if __name__ == '__main__':
    main()
