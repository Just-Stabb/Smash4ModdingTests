"""(2.2) The site catalogue: every word of the game Sm4shCloneTool's generators can write, with the part that writes
it, its shape (how a master's word there can be read, and later chained) and the game's own word.

It is made from the generators themselves rather than a list: they run once (exe.generate) on the vanilla executable
with a sample registry that uses every part (two fighter clones, one with its own article and custom moves, Kirby's
copy with its own hat / motions / scripts / voices, a stage clone, an article of another fighter's for a vanilla
fighter: the vl hooks), and every word they write outside the tool's code space is a site. The motion infos the
importer moves (motion_exe: per vanilla fighter, +0 / +4 / +8 of its descriptor's motion info) are added per kind.

Shapes (docs/sm4shclonetool.md, "Merging"):
  A  branch hook      `b cave` (the cave replays the displaced word, returns with `b site + 4`)
  B  call hook        `bl cave` (a subroutine ending in blr)
  C  call redirect    `bl F` made `bl W` (W calls F): the game's word is a call too
  D  far jump         lis / addi (ori) / mtctr / bctr (4 words; D is the first, D+ the others)
  E  immediate        the same instruction with another immediate (a count, a bound)
  F  table pointer    a lis / addis or a low half pointing into the tool's code space (a moved table)
  G  block            a rewritten instruction (another instruction in place)
  H  data             a word in .data (motion infos, descriptors)
"""
import os
import shutil
import tempfile

from . import _paths  # noqa: F401
from . import exe as X
from .rpx import Rpx

HOOK_SHAPES = ('A', 'B', 'C', 'D')
_CACHE = {}


def sample_registry():
    """a registry that makes every part of the patch write its sites"""
    def fighter(i, src, name, cap, **kw):
        r = {'kind': 0x41 + i, 'name': name, 'cap': cap, 'ui_id': 59 + i, 'ui_name': cap, 'title': cap,
             'base': src, 'source': src, 'source_kind': 0, 'source_ui': cap, 'base_ui_id': 10, 'base_ui_name': 'Fox',
             'weapons': [], 'customs': False, 'random': True, 'own_sound': True, 'own_effects': True, 'call': 'own',
             'kirby': True, 'kirby_body': name, 'kirby_hat': name + 'cap', 'kirby_voice': True,
             'kirby_slots': [[0x30, 0x31, 1300]], 'kirby_copy_bank': [2001 + i, 1100 + i],
             'sound_alias': [1101 + i, 1102 + i, 0, 0]}
        r.update(kw)
        return r
    return {'fighters': [fighter(0, 'fox', 'sitecatfox', 'Sitecatfox', weapons=['blaster'], customs=True,
                                 base_ui_id=10, base_ui_name='Fox'),
                         fighter(1, 'szerosuit', 'sitecatzss', 'Sitecatzss', base_ui_id=26,
                                 base_ui_name='Szerosuit')],
            'stages': [{'name': 'SitecatField', 'cosmetic': 0x38, 'kind': 0x80, 'source': 'BattleField_f',
                        'source_cosmetic': 1, 'title': 'SitecatField', 'page': 1, 'random': True}],
            'imports': {'articles': [{'owner': 'fox', 'name': 'sitecatgun', 'source_owner': 'szerosuit',
                                      'source': 'paralyzer_bullet', 'max': 1, 'article_id': 5}]}}


def labels():
    """{address: name} of the named hook sites (the generators' constants)"""
    import kind_expand as K
    import base_effects_cave as BE
    import base_customs_cave as BC
    from . import clone_extras as CE
    from . import random_select as RS
    from . import articles as A
    out = {}
    for nm in ('SETUP_HOOK', 'FS_HOOK', 'CALL', 'GRANT', 'BODY', 'HAT', 'VOICE', 'KMAP', 'COPYID'):
        out[getattr(CE, nm)] = 'clone extras %s' % nm.replace('_HOOK', '')
    for i, (a, _n, _x) in enumerate(CE.RES):
        out[a] = 'clone extras RES %d' % (i + 1)
    for nm in ('REFILL', 'COUNT_AT', 'REMOVE', 'PICK', 'AVAIL_COUNT', 'STAGE_AVAIL_COUNT', 'STAGE_STORE_AB',
               'STAGE_STORE_CD', 'AVAIL_BIT'):
        out[getattr(RS, nm)] = 'random select %s' % nm
    out[A.VL_LOAD], out[A.VL_UNLOAD] = 'articles VL_LOAD', 'articles VL_UNLOAD'
    out[K.VL_TAIL], out[K.VL_UNLOAD_STORE] = 'kind expansion VL_TAIL', 'kind expansion VL_UNLOAD_STORE'
    out[K.SAVE_RECORD_HOOK] = 'kind expansion SAVE_RECORD_HOOK'
    out[K.AI_GUARD] = 'kind expansion AI_GUARD'
    out[BC.LINEAR], out[BC.OWN_INDEX] = 'custom moves LINEAR', 'custom moves OWN_INDEX'
    for site in BE.SITES + BE.FINAL_SITES:
        out[site[0]] = 'base effects %s' % site[2]
    for nm, (cmp, _n, _r, _t) in K.SWITCHES.items():
        out[cmp] = 'kind switch %s (bound)' % nm
    for a, _o, _n, which in K.IMMEDIATES:
        out[a] = 'kind %s immediate' % which
    out[K.CHR_COUNT_SITE] = 'character name rows (count)'
    return out


def _bt(addr, w):
    off = w & 0x3FFFFFC
    if off & 0x2000000:
        off -= 0x4000000
    return (off if w & 2 else addr + off) & 0xFFFFFFFF


def _far(words, a):
    """the 4-word lis / addi|ori / mtctr / bctr jump at a in words, or None: its target"""
    w = [words.get(a + 4 * i) for i in range(4)]
    if None in w or w[0] >> 26 != 15 or (w[0] >> 16) & 31 or w[3] != 0x4E800420:
        return None
    n = (w[0] >> 21) & 31
    if w[2] != (0x7C0903A6 | n << 21) or w[1] >> 26 not in (14, 24):
        return None
    lo = w[1] & 0xFFFF
    if w[1] >> 26 == 14 and lo & 0x8000:
        lo -= 0x10000
    return ((w[0] & 0xFFFF) << 16) + lo & 0xFFFFFFFF


def build(vanilla, log=None):
    """[{addr, part, shape, vanilla, tool (the sample's word), name}] (cached per memory image); vanilla: the vanilla
    executable's path or Rpx"""
    x = vanilla if isinstance(vanilla, Rpx) else Rpx(vanilla)
    key = x.image_digest()
    if key in _CACHE:
        return _CACHE[key]
    tmp = tempfile.mkdtemp(prefix='s4ct_sitecat_')
    try:
        view = os.path.join(tmp, 'view.rpx')
        x.save(view)
        g = X.generate(view, X.DEFAULT_BASE, sample_registry())
    finally:
        shutil.rmtree(tmp)
    lo, hi = X.DEFAULT_BASE, X.DEFAULT_BASE + X.MAX_SPACE
    words = {a: w for a, w in g['words'].items() if not lo <= a < hi}
    names = labels()
    text_lo, text_hi = 0x02000000, X.VANILLA_TEXT_END
    out = []
    far_tail = set()
    for a in sorted(words):
        if _far(words, a) is not None:
            far_tail |= {a + 4, a + 8, a + 12}
    his = set()
    for a in sorted(words):
        w, v = words[a], x.r32(a)
        if w >> 26 == 15 and lo - 0x8000 <= ((w & 0xFFFF) << 16) < hi + 0x8000:
            his.add(a)
    for a in sorted(words):
        w, v = words[a], x.r32(a)
        in_text = text_lo <= a < text_hi
        if _far(words, a) is not None:
            shape = 'D'
        elif a in far_tail:
            shape = 'D+'
        elif not in_text:
            shape = 'H'
        elif w >> 26 == 18 and lo <= _bt(a, w) < hi:
            shape = 'C' if v >> 26 == 18 and v & 1 else ('B' if w & 1 else 'A')
        elif a in his or (w >> 26 == v >> 26 and (w ^ v) >> 16 == 0 and
                          any(b in his for b in range(a - 24, a, 4))):
            shape = 'F'
        elif w >> 26 == v >> 26 and (w ^ v) >> 16 == 0:
            shape = 'E'
        else:
            shape = 'G'
        out.append({'addr': a, 'part': g['owners'].get(a, '?'), 'shape': shape, 'vanilla': v, 'tool': w,
                    'name': names.get(a)})
    # the importer's motion infos (+0 / +4 / +8), per vanilla fighter
    from . import motion_exe as ME
    from . import roster as R
    for k in range(3, 0x3A):
        try:
            desc = ME.vanilla_descriptor(x.r32, k)
            minfo = x.r32(desc + 4)
            for off in (0, 4, 8):
                out.append({'addr': minfo + off, 'part': 'imported motions', 'shape': 'H', 'vanilla': x.r32(minfo + off),
                            'tool': None, 'name': 'motion info of %s +%d' % (R.KINDS[k], off)})
        except Exception:                          # noqa: BLE001 (a kind without a plain descriptor)
            continue
    _CACHE[key] = out
    if log:
        log('site catalogue: %d words (%s)' % (len(out), ', '.join('%s %d' % (s, sum(1 for c in out if c['shape'] == s))
                                                                 for s in ('A', 'B', 'C', 'D', 'D+', 'E', 'F', 'G', 'H'))))
    return out
