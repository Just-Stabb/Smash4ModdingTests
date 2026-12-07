#!/usr/bin/env python3
"""GigaMac v3's data: Giga Mac as his own fighter (fighter/gigamac, kind 0x49, base Little Mac). The executable is
tools/gigamac_exe_build.py, the select screen's databases / names / portraits tools/gigamac_css_data.py; this builds
the rest from the vanilla littlemac / littlemacg folders and GigaMac_playable_v2's littlemacg files.

  python3 -I tools/gigamac_build.py folder V2_LITTLEMACG VAN_LITTLEMACG VAN_LITTLEMAC RPX OUT
      OUT/fighter/gigamac/: model (vanilla littlemacg c00, and its copy as the low model l00; v24: the face pacs from
      tools/gigamac_face.py, for the motions built here), motion (v2's body /
      bodyentry / bodyresult packs and the vanilla littlemacg bodyroutemap, their animations renamed
      FitLittlemacGBody* -> FitLittlemacBody*: kind 0x49 plays Little Mac's motion table), script/animcmd/body
      (below), script/ai (Little Mac's: kind 0x49 runs Little Mac's AI code on his motion numbers)
  python3 -I tools/gigamac_build.py vl VAN_PARAM_FIGHTER VAN_LITTLEMACG VAN_LITTLEMAC RPX OUT
      OUT/param/fighter/fighter_param_vl_gigamac.bin (below)
  python3 -I tools/gigamac_build.py sound VAN_LITTLEMACG VAN_LITTLEMAC OUT
      OUT/fighter/gigamac/sound/: Giga Mac's se / vc banks and soundseq, Little Mac's cheer bank, renamed to
      Gigamac and given their own bank ids (tools/sound_bank_ids.py renumber; reference/port_sound_ids.json
      "gigamac"), and Little Mac's Kirby-copy voices as snd_se_vc_Kirby_copy_Gigamac
  python3 -I tools/gigamac_build.py portraits LM_CHR GM_CHR OUT
      (v4) OUT/ui/replace/chr/<set>/<set>_Gigamac_01.nut = Little Mac's own <set>_Littlemac_01.nut (LM_CHR: the
      ui/replace/chr folder the game shows, the user's) for every set GM_CHR (the shipped Giga Mac portraits, v3's)
      has, each texture given the id of GM_CHR's file at the same place (Giga Mac's own ids, so Little Mac's and his
      never share one on a screen showing both); the picture, format, size and mips byte for byte Little Mac's
  python3 -I tools/gigamac_build.py css-preview CHARA_LM CHR_DIRS DB RPX OUT.png [COUNT]
      the select screen as the layout's num_<COUNT> frame places it (its keyframe), each face the chr_10 icon of the
      database's list entry bound to it (CHR_DIRS: ui/replace/chr folders, ":"-separated, the first that has it)

ACMD (script/animcmd/body): v2's littlemacg game / effect / sound / expression (Giga Mac's own scripts, v1's
added ones and the roll-off) with Little Mac's motion.mtable, plus every script Little Mac's motion.mtable names
that Giga Mac's files lack (his custom-move variants, the KO Uppercut, the appeal / Ottotto / StopWall / Swing4
pieces; not the J02 victory scripts, 0x1AD-0x1B2 and 0x211-0x228: Little Mac's spar with Doc Louis, an article
Giga Mac's results don't load), converted as tools/gigamac_acmd.py converts (hitbox X / Y / Z / size x k = 1.2782,
Little Mac's voice bank and voice clips Giga Mac's soundseq doesn't play left out). The Final Smash (motion slots
0x295 / 0x297 play the KO Uppercut's animations, tools/extra_kinds.json): Final / FinalAir game, effect, sound and
expression replaced by the Giga KO Uppercut: Little Mac's KO Uppercut (SpecialN2) with damage and knockback x 1.3
(35 -> 45.5, BKB 25 -> 33, KBG 100 -> 130), the hitboxes x k, a short camera close-up (Little Mac's Final's
Camera_Closeup) from the start to just after the hit, his own voice and Little Mac's punch sounds (the shared
bank), the KO Uppercut's effects and rumble.

vl (fighter_param_vl_gigamac.bin): kind 0x49's vl is parsed with Little Mac's parser and read by Little Mac's MSC,
so it has Little Mac's layout, with Giga Mac's values wherever he has them (vanilla files):
- group 1 (motion attributes, 6 bytes a motion: blend, cancel frame, intangibility...): each motion slot of kind
  0x49's table (Little Mac's, slots 0x295 / 0x297 the KO Uppercut's) takes Giga Mac's entry for the same animation,
  Little Mac's where Giga Mac has none;
- groups 2-4, 6, 7, 9 (same shape in both): Giga Mac's; groups 5 (hurtboxes), 8, 10 (hurtbox hit points), 11 (the
  shapes of his own, bigger model, counts free): Giga Mac's;
- group 12 (initial float work values Little Mac's MSC reads, e.g. 0x5000016 his lunge's motion rate; Giga Mac's
  has a single unrelated row): Little Mac's;
- groups 13-16 (the specials, 4 rows: the default and the custom variants): row 0 Giga Mac's (group 13: his 15
  values, Little Mac's 9 more kept; group 16: his 20 of Little Mac's 24, matched by order and type), rows 1-3
  Little Mac's (the custom moves: Giga Mac has none of his own; base_customs gives id 67 Little Mac's).
"""
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import mtable  # noqa: E402
import omo  # noqa: E402
import s4param  # noqa: E402
from gigamac_acmd import FILES, banks, convert, param  # noqa: E402
from gigamac_motions import PARTS, skeleton  # noqa: E402

NAME, CAP, KIND, BASE_KIND, GM_KIND = 'gigamac', 'Gigamac', 0x49, 0x29, 0x3C
GM_PREFIX, LM_PREFIX = 'FitLittlemacGBody', 'FitLittlemacBody'
WIN_SLOTS = set(range(0x1AD, 0x1B3)) | set(range(0x211, 0x229))      # J02 victory: Doc Louis's spar
FINAL, FINAL_AIR = 0xECD55CC6, 0xC9F566E6                             # crc32 'final' / 'finalair'
KO_UPPERCUT, KO_UPPERCUT_AIR = 0xB145C42F, 0x9FF0CBCE                 # Little Mac's SpecialN2 / SpecialAirN2
FS_DAMAGE, FS_KB = 1.3, 1.3
FS_ZOOM = dict(ZoomTime=8, Arg1=0, Distance=2, XRot=0, YRot=0)       # Little Mac's Final: ZoomTime 0x14, Distance 2
FS_ZOOM_END = 13                                                      # the hit is frames 9-11
OVERRIDES = {0x295: 'FitLittlemacBodyMainD00SpecialN2', 0x297: 'FitLittlemacBodyMainD00SpecialAirN2'}


def k_ratio(lm_dir, gm_dir):
    """RotN's bind height, Giga Mac / Little Mac (tools/gigamac_motions.py's k)"""
    L, _ = skeleton(os.path.join(lm_dir, 'model/body/c00/model.vbn'))
    G, _ = skeleton(os.path.join(gm_dir, 'model/body/c00/model.vbn'))
    rot = {n: h for h, (n, _p, _r) in L.items()}['RotN']
    return G[rot][1][1] / L[rot][1][1]


# ---------------------------------------------------------------- motions / model / ai
def motions(v2, van_gm, out, log):
    for pack in ('body', 'bodyentry', 'bodyresult', 'bodyroutemap'):
        src_dir = os.path.join(v2 if pack != 'bodyroutemap' else van_gm, 'motion', pack)
        for part in PARTS:
            src = os.path.join(src_dir, part + '.pac')
            ents = omo.pac_read(src)
            assert all(n.startswith(GM_PREFIX) for n, _ in ents), src
            new = [(LM_PREFIX + n[len(GM_PREFIX):], d) for n, d in ents]
            dst = os.path.join(out, 'motion', pack, part + '.pac')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            omo.pac_write(dst, new)
            back = omo.pac_read(dst)
            assert sorted(back) == sorted(new), dst
        log.append('motion/%s: %d / %d / %d animations from %s, renamed %s* -> %s*' % (
            pack, *[len(omo.pac_read(os.path.join(src_dir, p + '.pac'))) for p in PARTS], src_dir, GM_PREFIX, LM_PREFIX))


def copy_tree(src, dst, log, what):
    shutil.copytree(src, dst, dirs_exist_ok=True)
    n = sum(len(f) for _r, _d, f in os.walk(dst))
    log.append('%s: %d files from %s' % (what, n, src))


# ---------------------------------------------------------------- ACMD
def cmd(name, **kw):
    """a command by name, its parameters by syntax name (the rest 0)"""
    ident = next(i for i, v in acmd.INFO.items() if v['name'] == name)
    syn = acmd.INFO[ident].get('syntax', [])
    c = acmd.Command(ident, [0] * len(syn))
    for p, v in kw.items():
        c.params[syn.index(p)] = v
    return c


def fs_game(lm_game, k):
    """the Giga KO Uppercut: Little Mac's KO Uppercut's game script, x 1.3 damage / knockback, x k shapes, the zoom"""
    out = [cmd('Camera_Closeup', **FS_ZOOM)]
    frame = 0
    for c in lm_game[KO_UPPERCUT]:
        c = acmd.Command(c.ident, list(c.params))
        if c.name in ('Special_Hitbox', 'Hitbox'):
            for p in ('X', 'Y', 'Z', 'Size'):
                c.params[param(c, p)] = round(c.params[param(c, p)] * k, 2)
            if c.params[param(c, 'Damage')]:
                c.params[param(c, 'Damage')] = round(c.params[param(c, 'Damage')] * FS_DAMAGE, 1)
                for p in ('KBG', 'BKB'):
                    c.params[param(c, p)] = int(c.params[param(c, p)] * FS_KB + 0.5)
        if c.ident == acmd.END:
            out += [cmd('FRAME', Frames=FS_ZOOM_END), cmd('Normal_Camera'), cmd('CAM_RESET')]
        if c.name == 'FRAME':
            frame = c.params[0]
        out.append(c)
    assert frame < FS_ZOOM_END
    return out


def fs_sound(gm_sound):
    """his full-charge lunge's voice and swing (SpecialNMaxDash), Little Mac's KO Uppercut's punch sounds (0x763: the
    bank both use)"""
    return [cmd('FRAME', Frames=1), cmd('Low_Voice_Clip', Sequence=0x803A0002), cmd('Sound_Effect', SFX=0x82B001E),
            cmd('Sound_Effect', SFX=0x7630024), cmd('WAIT', Frames=8), cmd('Sound_Effect', SFX=0x763000C),
            acmd.Command(acmd.END, [])]


def voice_clips(f):
    return {c.params[0] for cmds in f.scripts.values() for c in cmds if c.name == 'Low_Voice_Clip'}


def scripts(v2_acmd, van_lm, van_gm, rpx, out, log):
    k = k_ratio(van_lm, van_gm)
    lm_dir = os.path.join(van_lm, 'script/animcmd/body')
    lmt = mtable.read(os.path.join(lm_dir, 'motion.mtable'))
    lm = {f: acmd.ACMDFile.load(os.path.join(lm_dir, '%s.bin' % f)) for f in FILES}
    gm = {f: acmd.ACMDFile.load(os.path.join(v2_acmd, '%s.bin' % f)) for f in FILES}
    gm_banks, clips = banks(gm['sound']), voice_clips(gm['sound'])
    table = mtable.motion_table(rpx, BASE_KIND)['main']
    names = {mtable.anim_hash(n[:-4]): n[:-4] for pack in ('body', 'bodyentry', 'bodyresult')
             for n, _ in omo.pac_read(os.path.join(van_lm, 'motion', pack, 'main.pac'))}
    added, done = [], set()
    for slot, h in enumerate(lmt):
        if not h or slot in WIN_SLOTS or h in (FINAL, FINAL_AIR):
            continue
        anim = names.get(table[slot][0], '?')[len(LM_PREFIX) + 4:] if slot < len(table) else '?'
        for f in FILES:
            if (f, h) in done or h in gm[f].scripts or h not in lm[f].scripts:
                continue
            cmds, notes = convert(f, lm[f].scripts[h], k, gm_banks, 'Entry' in anim)
            if f == 'sound':
                keep = [c for c in cmds if not (c.name == 'Low_Voice_Clip' and c.params[0] not in clips)]
                if len(keep) != len(cmds):
                    notes.append('left out a voice clip his soundseq lacks')
                cmds = keep
            gm[f].scripts[h] = cmds
            done.add((f, h))
            added.append('0x%03X %-26s %-10s 0x%08X %s' % (slot, anim, f, h, '; '.join(dict.fromkeys(notes))))
    # the Giga KO Uppercut
    game = fs_game(lm['game'].scripts, k)
    for h, eff, exp in ((FINAL, KO_UPPERCUT, KO_UPPERCUT), (FINAL_AIR, KO_UPPERCUT_AIR, KO_UPPERCUT)):
        gm['game'].scripts[h] = [acmd.Command(c.ident, list(c.params)) for c in game]
        gm['effect'].scripts[h] = [acmd.Command(c.ident, list(c.params)) for c in lm['effect'].scripts[eff]]
        gm['sound'].scripts[h] = fs_sound(gm['sound'])
        gm['expression'].scripts[h] = [acmd.Command(c.ident, list(c.params)) for c in lm['expression'].scripts[exp]]
    os.makedirs(out, exist_ok=True)
    for f in FILES:
        p = os.path.join(out, '%s.bin' % f)
        gm[f].save(p)
        back = acmd.ACMDFile.load(p)
        assert back.encode() == open(p, 'rb').read(), p + ': round trip'
    shutil.copy(os.path.join(lm_dir, 'motion.mtable'), os.path.join(out, 'motion.mtable'))
    log.append('script/animcmd/body: v2\'s littlemacg scripts + %d of Little Mac\'s (k = %.4f), Little Mac\'s '
               'motion.mtable (%d slots); Final / FinalAir = the Giga KO Uppercut:' % (len(added), k, len(lmt)))
    log += ['  ' + str(c) for c in game]
    log += ['  added ' + a for a in added]


def folder(v2, van_gm, van_lm, rpx, out):
    log = []
    root = os.path.join(out, 'fighter', NAME)
    copy_tree(os.path.join(van_gm, 'model/body/c00'), os.path.join(root, 'model/body/c00'), log, 'model/body/c00')
    # the low model (the magnifier / 8-player Smash draw lXX; port_check M6): a copy of c00, as ultimate_port.py
    # low-models makes for a port without Ultimate's LOD
    copy_tree(os.path.join(van_gm, 'model/body/c00'), os.path.join(root, 'model/body/l00'), log, 'model/body/l00 (c00)')
    motions(v2, van_gm, os.path.join(root), log)
    # v24: the face pacs for his motion names (vanilla littlemacg's are FitLittlemacGBody*: the face never animated in
    # v3 - v23), over the copies above (tools/gigamac_face.py)
    import gigamac_face
    res = gigamac_face.build(van_gm, van_lm, gigamac_face.fighter_motion_pacs(root))
    gigamac_face.write(res, os.path.join(root, 'model/body'))
    log += ['model/body/c00, l00 %s: %d entries (tools/gigamac_face.py)' % (pac, len(e)) for pac, (e, _l) in res.items()]
    scripts(os.path.join(v2, 'script/animcmd/body'), van_lm, van_gm, rpx, os.path.join(root, 'script/animcmd/body'),
            log)
    copy_tree(os.path.join(van_lm, 'script/ai'), os.path.join(root, 'script/ai'), log, 'script/ai (Little Mac\'s)')
    print('\n'.join(log))


# ---------------------------------------------------------------- vl
def flat(group):
    return [v for e in group[2] for v in e]


def regroup(group, values):
    n = group[1]
    assert len(values) % n == 0
    k = len(values) // n
    return ['group', n, [values[j * k:(j + 1) * k] for j in range(n)]]


def align16(lm_row, gm_row):
    """group 16's row: Little Mac's 24 values, Giga Mac's 20 placed by order and type (Little Mac's 13-14 (two
    floats), 17 (an int) and 23 (a float) are his alone)"""
    lm_only = (13, 14, 17, 23)
    pos = [i for i in range(len(lm_row)) if i not in lm_only]
    assert len(pos) == len(gm_row) == 20, (len(lm_row), len(gm_row))
    out = list(lm_row)
    for i, v in zip(pos, gm_row):
        assert out[i][0] == v[0], ('type', i, out[i], v)
        out[i] = v
    return out


def vl_build(lm_path, gm_path, rpx):
    lm_data, gm_data = open(lm_path, 'rb').read(), open(gm_path, 'rb').read()
    L, G = s4param.parse(lm_data), s4param.parse(gm_data)
    assert len(L) == len(G) == 16 and all(x[0] == 'group' for x in L + G)
    out, notes = [], []
    # group 1: by animation
    lt = mtable.motion_table(rpx, BASE_KIND)['main']
    gt = mtable.motion_table(rpx, GM_KIND)['main']
    gnames = {}
    for i, (h, _f) in enumerate(gt):
        gnames.setdefault(h, i)
    lm_anim = [h for h, _f in lt]
    for slot, name in OVERRIDES.items():
        lm_anim[slot] = mtable.anim_hash(name)
    g1 = [list(e) for e in L[0][2]]
    took = 0
    for slot, h in enumerate(lm_anim):
        gname = GM_ANIM.get(h)
        if gname is None or slot >= len(g1):
            continue
        gi = gnames.get(mtable.anim_hash(gname))
        if gi is not None and gi < len(G[0][2]):
            g1[slot] = list(G[0][2][gi])
            took += 1
    out.append(['group', L[0][1], g1])
    notes.append('group 1: %d of %d motion slots Giga Mac\'s (by animation)' % (took, len(g1)))
    for gi in range(1, 16):
        lg, gg = L[gi], G[gi]
        same = lg[1] == gg[1] and len(lg[2][0]) == len(gg[2][0])
        if gi == 11:
            out.append(lg)
            notes.append('group 12: Little Mac\'s (%d rows)' % lg[1])
        elif gi in (12, 13, 14):
            rows = [list(e) for e in lg[2]]
            g0 = gg[2][0]
            assert len(g0) <= len(rows[0]) and all(a[0] == b[0] for a, b in zip(g0, rows[0])), gi
            rows[0][:len(g0)] = g0
            out.append(['group', lg[1], rows])
            notes.append('group %d: row 0 Giga Mac\'s (%d of %d values), rows 1-3 Little Mac\'s' % (gi + 1, len(g0),
                                                                                                    len(rows[0])))
        elif gi == 15:
            lf, gf = flat(lg), flat(gg)
            lrow, grow = 24, 20
            assert len(lf) == 4 * lrow + 4 and len(gf) == 4 * grow + 4 and lf[-4:] == gf[-4:]
            vals = align16(lf[:lrow], gf[:grow]) + lf[lrow:]
            out.append(regroup(lg, vals))
            notes.append('group 16: row 0 Giga Mac\'s (20 of 24 values), rows 1-3 and the last 4 Little Mac\'s')
        else:
            out.append(gg)
            notes.append('group %d: Giga Mac\'s (%d rows%s)' % (gi + 1, gg[1], '' if same else
                                                                  ', Little Mac %d' % lg[1]))
    data = s4param.build(out, lm_data[:8])
    assert s4param.build(s4param.parse(data), data[:8]) == data
    return data, notes


GM_ANIM = {}


def gm_anim_names(van_gm, van_lm):
    """Little Mac's animation hash -> Giga Mac's name for it (the pack names, prefix swapped)"""
    for pack in ('body', 'bodyentry', 'bodyresult'):
        p = os.path.join(van_lm, 'motion', pack, 'main.pac')
        for n, _ in omo.pac_read(p):
            GM_ANIM[mtable.anim_hash(n[:-4])] = GM_PREFIX + n[len(LM_PREFIX):-4]


def vl(van_param_fighter, van_gm, van_lm, rpx, out):
    gm_anim_names(van_gm, van_lm)
    data, notes = vl_build(os.path.join(van_param_fighter, 'fighter_param_vl_littlemac.bin'),
                           os.path.join(van_param_fighter, 'fighter_param_vl_littlemacg.bin'), rpx)
    dst = os.path.join(out, 'param', 'fighter', 'fighter_param_vl_%s.bin' % NAME)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(data)
    print('\n'.join(notes))
    print('%s: %d bytes' % (dst, len(data)))


# ---------------------------------------------------------------- sound
def sound(van_gm, van_lm, out):
    tmp = os.path.join(out, '_sound_in')
    os.makedirs(tmp, exist_ok=True)
    pairs = [(os.path.join(van_gm, 'sound/snd_se_LittlemacG.nus3bank'), 'snd_se_%s.nus3bank' % CAP),
             (os.path.join(van_gm, 'sound/snd_vc_LittlemacG.nus3bank'), 'snd_vc_%s.nus3bank' % CAP),
             (os.path.join(van_lm, 'sound/snd_vc_Littlemac_ouen.nus3bank'), 'snd_vc_%s_ouen.nus3bank' % CAP)]
    for src, dst in pairs:
        shutil.copy(src, os.path.join(tmp, dst))
    snd = os.path.join(out, 'fighter', NAME, 'sound')
    os.makedirs(snd, exist_ok=True)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'sound_bank_ids.py'), 'renumber', tmp, '--name', NAME,
                    '--out', snd], check=True)
    shutil.rmtree(tmp)
    shutil.copy(os.path.join(van_gm, 'sound/soundseq_LittlemacG.sqb'), os.path.join(snd, 'soundseq_%s.sqb' % CAP))
    shutil.copy(os.path.join(van_lm, 'sound/snd_se_vc_Kirby_copy_Littlemac.nus3bank'),
                os.path.join(snd, 'snd_se_vc_Kirby_copy_%s.nus3bank' % CAP))
    for f in sorted(os.listdir(snd)):
        print('fighter/%s/sound/%s' % (NAME, f))


# ---------------------------------------------------------------- the select screen preview
def css_preview(lm_path, chr_dir, db, rpx, png, count=None):
    import numpy as np
    from PIL import Image, ImageDraw
    import chara_layout as C
    import nut
    from kind_expand_test import Emu
    E = Emu(rpx)

    def ui_name(i):
        p = E.call(0x0293DCCC, i)
        return E.cstr(p) if p else None
    order = C.css_entries(open(db, 'rb').read())
    count = count or len(order)
    faces = C.grid(C.Lm(open(lm_path, 'rb').read()), count)
    W, H, S = 1400, 440, 1.0
    img = Image.new('RGBA', (W, H), (24, 26, 34, 255))
    d = ImageDraw.Draw(img)
    for k in sorted(faces):
        m = faces[k]                                   # (x, y, scale)
        ent = order[k - 1] if k - 1 < len(order) else None
        name = {'mii': 'Miifighter', 'random': None}.get(ent, None) if isinstance(ent, str) else ui_name(ent)
        x, y, s = W / 2 + m[0] * S, H / 2 + m[1] * S, m[2]
        icon = None
        if name:
            p = [q for q in (os.path.join(c, 'chr_10', 'chr_10_%s_01.nut' % name) for c in chr_dir.split(os.pathsep))
                 if os.path.exists(q)]
            p = p[0] if p else ''
            if p:
                raw = open(p, 'rb').read()
                if raw[:4] == b'NTP3':                  # an untiled .nut (the user's Lucina icon)
                    icon = Image.fromarray(nut.read_ntp3(raw)[0][2])
                else:
                    dd, ts = nut.load_bytes(raw)
                    icon = Image.fromarray(nut.decode(dd, ts[0]))
        if icon is not None:
            icon = icon.resize((int(icon.width * s), int(icon.height * s)), Image.LANCZOS)
            img.alpha_composite(icon, (int(x - icon.width / 2), int(y - icon.height / 2)))
        else:
            r = 48 * s
            d.regular_polygon((x, y, r), 6, rotation=30, fill=(90, 90, 110, 255), outline=(20, 20, 20, 255))
            d.text((x - 18, y - 6), str(ent).upper()[:6], fill=(255, 255, 255, 255))
        d.text((x - 6, y + 34 * s), str(k), fill=(255, 220, 80, 255))
    d.text((8, 6), 'num_%03d (%d entries; keyframe placements), faces in list order' % (count, len(order)),
           fill=(255, 255, 255, 255))
    img.save(png)
    print('%s: num_%03d, %d faces; entries %s' % (png, count, len(faces), order[-14:]))


def portraits(lm_chr, gm_chr, out):
    """Little Mac's _01 portraits under Giga Mac's names, with Giga Mac's texture ids (see the usage)"""
    import zlib
    from add_stage import texture_ids
    done = []
    for st in sorted(os.listdir(gm_chr)):
        gm = os.path.join(gm_chr, st, '%s_Gigamac_01.nut' % st)
        lm = os.path.join(lm_chr, st, '%s_Littlemac_01.nut' % st)
        if not os.path.exists(gm):
            continue
        if not os.path.exists(lm):
            sys.exit('%s: no Little Mac _01 (%s)' % (st, lm))
        g = open(gm, 'rb').read()
        g = zlib.decompress(g) if g[:2] == b'\x78\x9c' else g
        d = open(lm, 'rb').read()
        packed = d[:2] == b'\x78\x9c'
        d = bytearray(zlib.decompress(d) if packed else d)
        gids = [struct.unpack_from('>I', g, off)[0] for off, _t in texture_ids(g)]
        lofs = texture_ids(bytes(d))
        if len(gids) != len(lofs):
            sys.exit('%s: Little Mac\'s has %d textures, Giga Mac\'s %d' % (st, len(lofs), len(gids)))
        old = [struct.unpack_from('>I', d, off)[0] for off, _t in lofs]
        for (off, _t), t in zip(lofs, gids):
            struct.pack_into('>I', d, off, t)
        dst = os.path.join(out, 'ui', 'replace', 'chr', st, '%s_Gigamac_01.nut' % st)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(zlib.compress(bytes(d)) if packed else bytes(d))
        done.append('%s (%s -> %s)' % (st, ' '.join('0x%08X' % x for x in old), ' '.join('0x%08X' % x for x in gids)))
    print('Little Mac\'s _01 portraits as Giga Mac\'s: %s' % '; '.join(done))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'folder' and len(a) == 6:
        gm_anim_names(a[2], a[3])
        folder(*a[1:])
    elif a[0] == 'vl' and len(a) == 6:
        vl(*a[1:])
    elif a[0] == 'sound' and len(a) == 4:
        sound(*a[1:])
    elif a[0] == 'portraits' and len(a) == 4:
        portraits(*a[1:])
    elif a[0] == 'css-preview' and len(a) in (6, 7):
        css_preview(*a[1:6], int(a[6]) if len(a) == 7 else None)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
