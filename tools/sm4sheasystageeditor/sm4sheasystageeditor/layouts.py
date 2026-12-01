"""(1.11) One layout of a stage at a time.

- **Collision files**: a stage folder can hold several (Mario Maker: `MarioMaker_00.lvd` .. `_03.lvd` and
  `MarioMaker_f_00.lvd`); the game loads them all, in the order `*00.lvd`, `*01.lvd`... (default_lvd). The editor edits
  and draws one (View > Layout): by default the game's first (the one a stage's code reads); another is chosen there.
- **Course pieces**: Mario Maker's collision file is a bank of course pieces its own code puts together at the match's
  start (its course setup 0x0247F1A8 parses the names: `Land_<Island|Ground>_<nn>_<A|B|C>_<Static|Rail|Grip|Donut|..>`,
  the theme strings at 0x10064364 / 0x1006436C, the kinds at 0x10064394..0x100643DC), and templates it places at run
  time (`Misc_Brick`, `Misc_Hatena`, `Misc_Donut`, `Float_*`, `FloatMisc_*`, `LandMisc_*`: blocks, floats, sudden
  death's floor 0x1006432C / 0x10064348). Drawn together they overlap: the editor shows one course (a theme and a
  number: its A, B and C sections) and hides the other pieces and the templates (View > Layout > Course). Which course
  a match gets is its code's (one of its sets of sections at random); the editor's choice is a view only, kept with
  the project's scene data, never written to the stage.
"""
import re

from . import gimmicks as GM

PIECE = re.compile(r'(?:^|_)Land_(Island|Ground)_(\d\d)_([ABC])(?:_|$)')
TEMPLATE = re.compile(r'(?:^|_)(Misc_|Float_|FloatMisc_|LandMisc_)')


def _name(e):
    return '%s %s' % (getattr(e, 'name', '') or '', getattr(e, 'subname', '') or '')


def courses(doc):
    """['Island 00', ...] of the course pieces' layouts in the stage's collision file ([] for an ordinary stage)"""
    out = set()
    lv = doc.lvd
    for e in list(lv.collisions) + list(lv.shapes) + list(lv.points):
        m = PIECE.search(_name(e))
        if m:
            out.add('%s %s' % (m.group(1), m.group(2)))
    return sorted(out, key=lambda s: (s.split()[0] != 'Island', s))


def course(doc):
    """the course shown (the first by default), or None"""
    cs = courses(doc)
    if not cs:
        return None
    v = doc.scene.data.get('view', {}).get('course')
    return v if v in cs else cs[0]


def hidden(doc):
    """the scene ids the layout hides: other courses' pieces and the templates the stage's code places"""
    c = course(doc)
    if c is None:
        return set()
    theme, num = c.split()
    out = set()
    lv = doc.lvd
    for kind, items in (('col', lv.collisions), ('shape', lv.shapes), ('gpt', lv.points), ('dmg', lv.damage)):
        for i, e in enumerate(items):
            n = _name(e)
            m = PIECE.search(n)
            off = (m is not None and (m.group(1), m.group(2)) != (theme, num)) or (m is None and TEMPLATE.search(n))
            if off:
                out.add('col:%s' % e.name if kind == 'col' else '%s:%d' % (kind, i))
    return out


def lvd_files(doc):
    """the stage folder's collision files (the one edited included)"""
    out = sorted(r for r in doc.files if r.lower().endswith('.lvd'))
    if doc.lvd_rel and doc.lvd_rel not in out:
        out.append(doc.lvd_rel)
    return sorted(out)


def default_lvd(names, stage_name=None):
    """the collision file the game makes the stage's first (record 0, the one its code reads: Mario Maker's course
    setup 0x0314C5F0(stage, 0)): StageBase's loader 0x03147470 counts the param folder's `.lvd` files (`*/param/*`,
    `*.lvd`: 0x1016BBDC / 0x1016BBCC) and, with more than one, loads `*%02u.lvd` for 0 .. count - 1 (0x1016BBE8, the
    first file each pattern matches); with one, that one. So: the first `..00.lvd` in the folder's order"""
    names = sorted(names)
    return next((r for r in names if re.search(r'00\.lvd$', r)), names[0] if names else None)


def switch_lvd(doc, rel):
    """the collision file rel edited and drawn: the one edited goes back into the folder's files (as it is now)"""
    if rel == doc.lvd_rel:
        return False
    if rel not in doc.files:
        raise ValueError('no collision file %s' % rel)
    doc.files[doc.lvd_rel] = doc.lvd.write()
    lv = GM.LVD()
    lv.read(doc.files.pop(rel))
    doc.lvd, doc.lvd_rel, doc.lvd_raw = lv, rel, lv.write()
    doc.scene.data['view']['lvd'] = rel
    doc.scene.sync(doc)
    return True
