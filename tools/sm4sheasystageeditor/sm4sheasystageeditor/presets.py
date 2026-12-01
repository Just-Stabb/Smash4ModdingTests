"""(1.14) Gimmick presets: Stage > Add gimmick offers, for a ladder, a spring, water and a conveyor, the looks of the
stages that have one: that stage's model (its textures, its animation) copied from the game data folder and fitted
to the gimmick's shape, the gimmick attached to it (1.13's attaching: moved, turned and deleted with it). "No model
(gimmick only)" is the first choice and the default: the gimmick alone, as before.

Each preset names the stage, its model folder (the one 1.12's pairs.py pairs with that gimmick where the stage's code
does: 75m's and Palutena's Temple's ladders, Palutena's Temple's spring, Delfino Plaza's sea, Mario Maker's conveyor
pieces; the others are the stages' own models of the same thing: Wrecking Crew's ladder tile, Windy Hill's spring,
PAC-LAND's jump board) and how its model meets the shape:
- 'stretch': its drawn bounds stretched onto the rectangle (x and y; its depth scaled as its width): a ladder, water;
- 'top': its width stretched onto the rectangle's, its height and depth scaled as its width, its top on the rectangle's
  top (a conveyor's belt, a sea's surface when the model is flat);
- 'foot': scaled evenly to the rectangle's width, its foot on the rectangle's bottom (a spring keeps its shape);
- 'belt': as 'top', its top on the conveyor's floor line (the rectangle runs from 2 below it to 12 above it).
A skinned model (dys_) is scaled in its model space; its bones aren't (its animation moves it as at its own size).
"""
import numpy as np

NONE = 'none'


class Preset:
    def __init__(self, key, what, title, form, stage, folder, fit, note=''):
        self.key, self.what, self.title, self.form, self.stage, self.folder, self.fit, self.note = \
            key, what, title, form, stage, folder, fit, note

    def __repr__(self):
        return 'Preset(%s)' % self.key


PRESETS = [
    Preset('ladder.75m', 'ladder', '75m: a ladder', 'melee', 'XDonkey', 'stc_HASIGO_03_set', 'stretch',
           'its code places its ten ladders (pairs.py: 0x0256A630); this one 10 x 64'),
    Preset('ladder.angeland', 'ladder', 'Palutena\'s Temple: the ladder', 'melee', 'Angeland', 'stc_Ladder_set',
           'stretch', 'its stdat: 9 x 86 at (279.5, 233)'),
    Preset('ladder.wrecking', 'ladder', 'Wrecking Crew: a ladder tile', 'melee', 'Wrecking', 'stc_hashigo_set',
           'stretch', 'one tile (2 x 35 in its code) stretched to the ladder'),
    Preset('spring.angeland', 'spring', 'Palutena\'s Temple: the spring', 'melee', 'Angeland', 'dys_Spring_set', 'foot',
           'its stdat: 10 x 10, power 6.2'),
    Preset('spring.windyhill', 'spring', 'Windy Hill: the spring', 'melee', 'Windyhill', 'dys_spring_skin_set', 'foot',
           'its spring\'s model (the stage\'s code makes the spring with no model)'),
    Preset('spring.pacland', 'spring', 'PAC-LAND: the jump board', 'melee', 'Pacland', 'dyr_Y_S02_jumpBoard_set', 'foot',
           'its jump board (the stage\'s code makes the spring with no model)'),
    Preset('water.xdolpic', 'water', 'Delfino Plaza: the sea', 'melee', 'XDolpic', 'stc_XDolpic_Suimen_set', 'top',
           'its water area 500 x 50 under its surface (0x02D06EDC)'),
    Preset('conveyor.mariomaker', 'conveyor', 'Mario Maker: a conveyor piece', 'melee', 'MarioMaker_f',
           'stc_Land_Ground_07_A_M1_Conveyor_set', 'belt', 'its course piece\'s Conveyor rectangle'),
]
BY_KEY = {p.key: p for p in PRESETS}
NONE_TITLE = 'No model (gimmick only)'


def of(what):
    """the presets of a gimmick kind ('ladder', 'spring', 'water', 'conveyor'): [Preset]"""
    return [p for p in PRESETS if p.what == what]


def source_folder(data, p):
    import os
    return os.path.join(data, 'stage', p.form, p.stage) if data else ''


def available(data, p):
    import os
    f = source_folder(data, p)
    return bool(f) and os.path.isdir(os.path.join(f, 'model', p.folder))


def load_source(data, p):
    from . import stage as ST
    return ST.StageDoc.load(source_folder(data, p), p.stage, p.form)


def model_bounds(part, frame=0):
    """(lo, hi) of the part's drawn bounds at its files' place (not where its stage's code would put it)"""
    from . import render as RD
    sp, part.stage_pose = getattr(part, 'stage_pose', None), None
    try:
        lo, hi = RD.PartModel(part).bounds(frame)
    finally:
        part.stage_pose = sp
    return np.asarray(lo, dtype=np.float64), np.asarray(hi, dtype=np.float64)


def fit_matrix(lo, hi, rect, how):
    """the 4 x 4 matrix that puts a model with bounds (lo, hi) onto rect (left, right, bottom, top) as `how` says"""
    l, r, b, t = rect
    size = np.maximum(hi - lo, 1e-6)
    sx = (r - l) / size[0]
    if how == 'stretch':
        sy = (t - b) / size[1] if size[1] > 1e-3 else 1.0
        sz = sx
    elif how in ('top', 'belt'):
        sy = sz = sx
        if size[1] * sy > (t - b) and size[1] > 1e-3:       # deeper than the rectangle: its height fitted to it
            sy = (t - b) / size[1]
    else:
        sy = sz = sx
    m = np.diag([sx, sy, sz, 1.0])
    cx, cz = (lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0
    if how == 'top':
        ref, at = hi[1], t
    elif how == 'belt':
        ref, at = hi[1], b + 2.0
    elif how == 'foot':
        ref, at = lo[1], b
    else:
        ref, at = lo[1], b
    m[0, 3] = (l + r) / 2.0 - sx * cx
    m[1, 3] = at - sy * ref
    m[2, 3] = -sz * cz
    return m


def describe(p, rect=None, part=None):
    """a line for the dialog"""
    txt = '%s (stage/%s/%s, model/%s): %s' % (p.title, p.form, p.stage, p.folder, p.note)
    if rect is not None and part is not None:
        lo, hi = model_bounds(part)
        size = hi - lo
        txt += '; its model %.1f x %.1f, fitted to %.1f x %.1f (%s)' % (size[0], size[1], rect[1] - rect[0],
                                                                         rect[3] - rect[2], p.fit)
    return txt


def fitted_copy(part, rect, how):
    """a copy of the part with its model fitted to rect (the preview's)"""
    from . import formats as FM
    from . import stage as ST
    lo, hi = model_bounds(part)
    m = fit_matrix(lo, hi, rect, how)
    files = dict(part.files)
    if files.get('model.nud'):
        files['model.nud'] = FM.nud_transform(files['model.nud'], m)
    q = ST.Part(part.name, files, dict(part.anims), origin=getattr(part, 'origin', 'stage'))
    return q, m
