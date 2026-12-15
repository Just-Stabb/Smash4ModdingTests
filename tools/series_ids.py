#!/usr/bin/env python3
"""Smash 4 series ("mark") ids by name, and the series each Ultimate port belongs to.

  python3 tools/series_ids.py [--rpx RPX]          the table (the executable's, with --rpx)

A fighter's series is ui_character_db.bin value [4] (+0x08). The game turns the id into a name through the id -> name
table at 0x1033CEE0 (vanilla: 204 {u32 id, char *name} pairs, read only through the stub 0x0293DD44; series_cave.py
moves it to a cave with names added), and the name picks everything else: the symbol textures
(ui/replace[/append]/mark/mark_00|30|60/mark_NN_<name>.nut: the select screen's panel (mark_30, preloaded), the
pre-battle strip, the stage select (mark_60)), the results screen's 3D emblem (ui/result/mark/model/<name>/), the
series' name (Mmen_MarkN_<name>, menu.msbt) and its ui_mark_db.bin row ({id, DLC flag (append/ first), order, ?}).
An id the table doesn't name has no symbol: a new series needs the executable (tools/series_cave.py --add ID:NAME).

port.json "series" / extra_kinds.json ui.series take a name (or a number): a port is Ultimate's series
(ULT_SERIES), not its base's (the user, Dec 2026: "All of the ports still use their base fighter's series except
for Byleth"; port_check U5 series).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# the vanilla table's series names (cross_f.rpx v288 0x1033CEE0; the Vault's categories 0x190+ and the items 0x1F4+
# left out)
VANILLA = {
    'smashbros': 0x00, 'donkeykong': 0x01, 'starfox': 0x02, 'kirby': 0x03, 'fzero': 0x04, 'metroid': 0x05,
    'mother': 0x06, 'pokemon': 0x07, 'zelda': 0x08, 'mario': 0x09, 'yoshi': 0x0A, 'fireemblem': 0x0B,
    'gamewatch': 0x0C, 'pikmin': 0x0D, 'wario': 0x0E, 'palutena': 0x0F, 'famicomrobot': 0x11, 'sonic': 0x12,
    'plankton': 0x13, 'touch': 0x14, 'doubutsu': 0x15, 'wiifit': 0x16, 'xenoblade': 0x17, 'punchout': 0x18,
    'duckhunt': 0x19, 'rhythm': 0x1A, 'rockman': 0x1B, 'nintendogs': 0x1C, 'miiplaza': 0x1D, 'pacman': 0x1E,
    'tomodachi': 0x1F, 'wreckingcrew': 0x20, 'wuhuisland': 0x21, 'miiverse': 0x22, 'lightplane': 0x23,
    'braintraining': 0x24, 'balloonfight': 0x25, 'diary': 0x26, 'streetfighter': 0x27, 'finalfantasy': 0x28,
    'bayonetta': 0x29, 'etc': 0x63,
}
# added by tools/series_cave.py (the executable): Minecraft for Minecraft World (exe since the stage's v18e); Dragon
# Quest for Hero and My Hero Academia for Cementoss (css_portraits_fix_v2's executable 101a3866, tools/exe_chain.py)
# and JoJo's Bizarre Adventure for Yuya (Yuya phase 2's executable 022a1191: exe_chain.py step jojo_series)
ADDED = {'minecraft': 0x2A, 'dragonquest': 0x2B, 'myheroacademia': 0x2C, 'jojo': 0x2D}
PLANNED = {}
# a vanilla series with DLC (ui_mark_db flag 1): its symbols in ui/replace/append/mark and the DLC content needed
DLC = {'streetfighter', 'finalfantasy', 'bayonetta', 'minecraft'}

# the port -> its series (Ultimate's ui_chara_db ui_series_id; Cementoss isn't in Ultimate: the user's My Hero
# Academia, "This should be the logo used for Cementoss")
ULT_SERIES = {
    'brave': 'dragonquest', 'edge': 'finalfantasy', 'gaogaen': 'pokemon', 'pickel': 'minecraft',
    'pzenigame': 'pokemon', 'master': 'fireemblem', 'cementoss': 'myheroacademia', 'gigamac': 'punchout',
    'supamario': 'mario', 'buddy': 'banjokazooie', 'dolly': 'fatalfury', 'demon': 'tekken', 'trail': 'kingdomhearts',
    'jack': 'persona', 'packun': 'mario', 'ken': 'streetfighter', 'richter': 'castlevania', 'simon': 'castlevania',
    'krool': 'donkeykong', 'shizue': 'doubutsu', 'inkling': 'splatoon', 'ridley': 'metroid', 'daisy': 'mario',
    'chrom': 'fireemblem', 'pichu': 'pokemon', 'plizardon': 'pokemon', 'pfushigisou': 'pokemon',
    'ptrainer': 'pokemon', 'wolf': 'starfox', 'snake': 'metalgear', 'ice_climber': 'iceclimber',
    'miienemyf': 'smashbros', 'tantan': 'arms', 'pickelgirl': 'minecraft', 'eflame': 'xenoblade',
    'elight': 'xenoblade', 'koopajr': 'mario', 'samusd': 'metroid', 'lucas': 'mother', 'younglink': 'zelda',
    'pitb': 'palutena', 'lucina': 'fireemblem', 'roy': 'fireemblem', 'mewtwo': 'pokemon',
}


def resolve(v, names=None):
    """a series given as a name or a number -> (id, name); names: {name: id} the executable has (default VANILLA +
    ADDED); a name it lacks -> (None, name)"""
    names = dict(VANILLA, **ADDED) if names is None else names
    if isinstance(v, int) or (isinstance(v, str) and v.strip()[:1].isdigit()):
        i = int(v, 0) if isinstance(v, str) else v
        return i, {k: n for n, k in names.items()}.get(i)
    return names.get(v), v


def exe_table(rpx):
    """{name: id} from an executable's series table, wherever the stub 0x0293DD44 points it (vanilla or
    series_cave.py's cave)"""
    import rpx_patch
    d, _a, _b, secs = rpx_patch.load(rpx)
    cache = {}

    def w(a):
        return rpx_patch.read_u32(d, secs, a, cache)
    hi, cnt, lo = w(0x0293DD48), w(0x0293DD4C), w(0x0293DD50)
    if hi >> 16 != 0x3C60 or cnt >> 16 != 0x3880 or lo >> 16 != 0x3863:
        raise SystemExit('%s: 0x0293DD44 is not the series table stub (lis / li / addi)' % rpx)
    table = ((hi & 0xFFFF) << 16) + (lo & 0xFFFF) - (0x10000 if lo & 0x8000 else 0)
    out = {}
    for i in range(cnt & 0xFFFF):
        k, p = w(table + 8 * i), w(table + 8 * i + 4)
        if not p or k >= 0x190:
            continue
        s = bytearray()
        while len(s) < 64:
            q = p + len(s)
            c = (w(q & ~3) >> (8 * (3 - (q & 3)))) & 0xFF
            if not c:
                break
            s.append(c)
        if s:
            out[s.decode('latin1')] = k
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rpx')
    a = ap.parse_args()
    names = exe_table(a.rpx) if a.rpx else dict(VANILLA, **ADDED)
    for n, i in sorted(names.items(), key=lambda kv: kv[1]):
        print('0x%02X %s' % (i, n))
    for port, s in sorted(ULT_SERIES.items()):
        i, _ = resolve(s, names)
        if port in ('brave', 'edge', 'gaogaen', 'pickel', 'pzenigame', 'master', 'cementoss', 'gigamac', 'supamario'):
            print('%-10s %-15s %s' % (port, s, '0x%02X' % i if i is not None else 'not in the executable'))


if __name__ == '__main__':
    main()
