"""(1.16) A transforming / travelling stage's forms, areas, rooms and events, from its preview track (stagesim.Track).

Each stage whose class switches forms does it through its base class's lvd-record calls (0x0314AF98 camera range and
blast zone from record n, 0x0314BC84 -> 0x0314B9D4 the collisions of record n, 0x0314B054 the area index), and keeps
its state in its own words (stagesim.STATE_FIELDS). The four stages traced by hand (v288, read in their code and run in
the emulator) are named here with their parts and how each form / event is forced (a word written into the stage
object at a frame: stagesim.record's pokes); any other stage whose track switches lvd records gets one entry per
record (its parts: the timed parts shown only while it is live).

- Castle Siege (melee/XEmblem, class 0x02D0B578): three forms in a fixed order (+0x11D8; the swap 0x02D0D01C -
  0x02D0D048: next = form + 1, `cmplwi r0, 3` at 0x02D0D02C wraps it; 0x02D0B980 switches the lvd record, the render /
  light files): 40 s a form (stdat value 0, the timer +0x11E0), a transition of 100 - 200 frames (random) with the
  connecting platform `dyr_Tsunagi_set`. Forced: `+0x11E0 = 1.0` (the transition starts on the next frame).
- Kalos Pokemon League (melee/Kalos, class 0x0245BA74): the hall and four rooms (+0x196C: 0 the hall, 1 Fire, 2
  Water, 3 Steel, 4 Dragon), the next room from a shuffled deck (+0x1AEC..+0x1AF8, room - 1 each), each room's event
  a trainer's team or (stdat value 6: 20 %) a legendary (the byte +0x1AD6 forces it; +0x1154 the chance). Forced: the
  deck, the hall's counter `+0x1968 = 600.0` (leave now), +0x1154 = -1.0 (never the legendary) or +0x1AD6 = 1.
- Mushroom Kingdom U (melee/MarioU, class 0x02CB2194): four areas (+0x1148, lvd MarioU_00..03), changed by Kamek
  after 35 - 40 s (stdat values 20 / 21; the timer +0x1140 runs after GO), the next from a shuffled deck
  (+0x14CC..+0x14D8); five sub-events (+0x114C 1 - 5, a deck at +0x1504.., the timer +0x1144).
- Pokemon Stadium 2 (melee/XStadium, class 0x025BF2CC): Normal (lvd record 0) and four types (records 1 - 4) from a
  deck of 4 (+0x2058 bytes, index +0x2054), the change announced on the big screen (`stc_dy_OV*`).

In game: the stage's own class runs only on the vanilla stage; the editor saves a stage as a new stage clone, and a
clone runs the game's generic stage (no forms at all: every model drawn, every .omo looped). What a clone can carry
(bake): each part the code moves / shows as 1.5 keys (position / rotation / scale) and 1.9 visibility keys, played
from the match's start, looping on the baked cycle; and (Sm4shCloneTool 2.12, stage_forms) the lvd record switched on
the same schedule (camera range, blast zone, collisions). See ingame().
"""
from . import stagesim as SS

F1 = 0x3F800000                 # 1.0f
F_600 = 0x44160000              # 600.0f
F_M1 = 0xBF800000               # -1.0f
KALOS_HALL = (20, 0x1968, F_600)


def _kalos_deck(room):
    """the deck with room first (the deck holds room - 1), then the others"""
    rest = [r for r in range(4) if r != room - 1]
    return [(10, 0x1AEC + 4 * i, v) for i, v in enumerate([room - 1] + rest)]


def _mariou_deck(area):
    rest = [a for a in range(4) if a != area]
    return [(10, 0x14CC + 4 * i, v) for i, v in enumerate([area] + rest)] + [(10, 0x1140, F1)]


STADIUM_DECK = {0: 0, 1: 3, 2: 2, 3: 1}     # type t (record t + 1) -> the deck's value for it (read in the emulator)


def _stadium(t):
    """the type deck (+0x2058 bytes; the next type is its first byte's) with type t first, and the Normal timer
    (+0x1B88, the seconds left x 60) run out"""
    vals = [STADIUM_DECK[t]] + [STADIUM_DECK[x] for x in range(4) if x != t]
    return [(10, 0x2058, (vals[0] << 24) | (vals[1] << 16) | (vals[2] << 8) | vals[3]), (10, 0x1B88, F1)]


KALOS_ROOMS = ((1, 'Fire room (Malva)', 'F01', ('dys_pokabu_set', 'dys_bursyamo_set', 'dys_kaenjishi_set',
                                                 'dys_goukazaru_set'), ('dys_houou_set',), 'Ho-Oh'),
               (2, 'Water room (Siebold)', 'W02', ('dys_bloster_set', 'dys_kamex_set', 'dys_pochama_set',
                                                    'dys_whaloh_set'),
                ('dys_manaphy_set', 'dyr_W02_RUNNING_water_SURIBACHI_set'), 'Manaphy (the flood, Kalos_01.lvd)'),
               (3, 'Steel room (Wikstrom)', 'S03', ('dys_gigigiaru_set', 'dys_haganeil_set', 'dys_hassam_set',
                                                     'dys_hitotsuki_set'), ('dys_registeel_set',), 'Registeel'),
               (4, 'Dragon room (Drasna)', 'D04', ('dys_gaburias_set', 'dys_kairyu_set', 'dys_kibago_set',
                                                    'dys_sazandora_set'),
                ('dys_rayquaza_set', 'dyr_D04_DragonThunder_blend_buffer_set'), 'Rayquaza'))


def _defs(name):
    """[entry dicts] of a stage traced by hand (None: from its lvd records)"""
    if name == 'XEmblem':
        return [
            dict(key='form0', title='Castle exterior', kind='form', field=('form', 0), lvd=0, force=[],
                 parts=['stc_S00_outside_set', 'stc_S00_Ring_set', 'stc_S00_etc_set', 'stc_S00_flag_set',
                        'dyr_S00_sun_set']),
            dict(key='form1', title='Throne room (the statues)', kind='form', field=('form', 1), lvd=1,
                 force=[(10, 0x11E0, F1)],
                 parts=['stc_S01_ashiba_set', 'stc_S01_etc_set', 'stc_S01_light_set', 'stc_S01_ShadowOnly_set',
                        'dyr_S01_Zou1_set', 'dyr_S01_Zou2_set', 'dyr_S01_ZouCrash1_set', 'dyr_S01_ZouCrash2_set']),
            dict(key='form2', title='Lava room', kind='form', field=('form', 2), lvd=2,
                 force=[(10, 0x11E0, F1), (600, 0x11E0, F1)],
                 parts=['stc_S02_hashira_set', 'stc_S02_etc_set', 'dyr_S02_ashiba_set']),
            dict(key='tsunagi', title='The connecting platform (each change)', kind='transition',
                 parts=['dyr_Tsunagi_set'], force=[(10, 0x11E0, F1)]),
        ]
    if name == 'Kalos':
        out = [dict(key='hall', title='The hall (Big Hall)', kind='form', field=('room', 0), lvd=0, force=[],
                    parts=['stc_B00_BattleRing_BigHall_set', 'stc_B00_BigHall_BG_set',
                           'stc_B00_YAKUMONO_bighall_surinuke_set'])]
        for room, title, tag, team, legend, ltitle in KALOS_ROOMS:
            base = _kalos_deck(room) + [KALOS_HALL]
            out.append(dict(key='room%d' % room, title=title, kind='form', field=('room', room), lvd=0, force=base,
                            prefix=('stc_%s_' % tag, 'dyr_%s_' % tag, 'dys_%s_' % tag,
                                    'dyr_%s__' % tag), exclude=legend))
            out.append(dict(key='room%d_team' % room, title='%s: the trainer\'s team' % title.split(' (')[0],
                            kind='event', parent='room%d' % room, parts=list(team),
                            force=base + [(10, 0x1154, F_M1)]))
            out.append(dict(key='room%d_legend' % room, title='%s: %s' % (title.split(' (')[0], ltitle),
                            kind='event', parent='room%d' % room, parts=list(legend),
                            force=base + [(10, 0x1AD4, 0x100)]))
        out.append(dict(key='way', title='The way between the hall and a room', kind='transition',
                        prefix=('stc_interval_',), force=_kalos_deck(1) + [KALOS_HALL]))
        return out
    if name == 'MarioU':
        areas = (('S00', 'Rock tower (S00)'), ('S01', 'Acorn Plains (S01, the start)'), ('S02', 'Meringue Clouds (S02)'),
                 ('S03', 'Peach\'s Castle gears (S03)'))
        out = []
        for i, (tag, title) in enumerate(areas):
            out.append(dict(key='area%d' % i, title=title, kind='form', field=('area', i), lvd=i,
                            force=[] if i == 1 else _mariou_deck(i), prefix=('stc_%s_' % tag, 'dyr_%s_' % tag)))
        out.append(dict(key='kamek', title='Kamek (each area change)', kind='transition',
                        parts=['dys_Kameck_set', 'stc_Whiteout_set'], force=_mariou_deck(2)))
        subs = (('Airships', ('dyr_SUB00_hikousen_set',)),
                ('Blocks', ('stc_SUB01_block_set',)),
                ('Icicles', ('dyr_SUB02_tsurara_TYPE01_set', 'stc_SUB02_tsurara_TYPE02_set',
                             'dys_SUB02_tsurara_TYPE03_set')),
                ('Rising water', ('dyr_SUB05_water_set', 'dyr_SUB04_waterpillar_set', 'dys_SUB03_unizoBig_set')),
                ('Beanstalk', ('dys_SUB07_beanstalk_set', 'dyr_SUB14_root01_set', 'dyr_SUB14_root02_set',
                               'dyr_SUB14_root03_set', 'dyr_SUB14_root04_set', 'dyr_SUB14_root05_set',
                               'dys_SUB08_tsuru_set', 'dys_SUB09_tsuruReverse_set', 'dys_SUB10_leaf_set',
                               'dys_SUB12_leafBig_set', 'dys_SUB13_leafBigReverse_set')))
        for k, (title, parts) in enumerate(subs):
            out.append(dict(key='event%d' % (k + 1), title='Event %d: %s' % (k + 1, title), kind='event',
                            field=('event', k + 1), parts=list(parts),
                            force=[(10, 0x1504, k), (10, 0x1144, F1)]))
        return out
    if name == 'XStadium':
        types = (('Electric', ['stc_Denki_gr_set', 'stc_Denki_ashiba_set', 'stc_Denki_Conveyor_set',
                               'dyr_Denki_Ring_set', 'dys_Jibacoil_set', 'dys_elekible_set']),
                 ('Flying', ['stc_Hikou_tra_set', 'stc_Hikou_tra1_set', 'stc_Hikou_tra2_set', 'dyr_Hikou_anim_set',
                             'dys_Airmd_set', 'dys_Fuwante_set', 'dys_Hanecco_set', 'stc_Hikou_gr_set']),
                 ('Ice', ['stc_Koori_gr_set', 'stc_Koori_ashiba_set', 'dys_Yukikaburi_set', 'dys_Yukiwarashi_set']),
                 ('Ground', ['stc_Tuchi_gr_set', 'dys_Dugtrio_set', 'dys_Karakara_set']))
        out = [dict(key='normal', title='Normal', kind='form', lvd_value=0, lvd=0, force=[],
                    parts=['stc_st_AshibaL_set', 'stc_st_AshibaR_set'])]
        for t, (title, parts) in enumerate(types):
            out.append(dict(key='type%d' % (t + 1), title=title, kind='form', lvd_value=t + 1, lvd=t + 1,
                            parts=parts, force=_stadium(t)))
        out.append(dict(key='screen', title='The big screen\'s announcement (each change)', kind='transition',
                        parts=['stc_dy_OVNormal_set', 'stc_dy_OVDenki_set', 'stc_dy_OVHikou_set', 'stc_dy_OVKouri_set',
                               'stc_dy_OVZimen_set'], force=_stadium(0)))
        return out
    return None


class Entry:
    """one form / area / room / event: its parts, where the track has it (spans: recorded frames [f0, f1)), its lvd
    record, how to force it"""

    def __init__(self, key, title, kind, parts=(), spans=(), lvd=None, force=None, parent=None):
        self.key, self.title, self.kind = key, title, kind
        self.parts = list(parts)
        self.spans = list(spans)
        self.lvd = lvd
        self.force = force
        self.parent = parent

    @property
    def first(self):
        return self.spans[0][0] if self.spans else None

    def frames(self):
        return sum(b - a for a, b in self.spans)

    def __repr__(self):
        return 'Entry(%s, %s, %d parts, %s)' % (self.key, self.title, len(self.parts), self.spans[:3])


def lvd_name(doc, n):
    """the lvd file of record n (the folder's *NN.lvd in order)"""
    lv = sorted(r for r in doc.files if r.startswith('param/') and r.lower().endswith('.lvd'))
    num = [r for r in lv if r[-6:-4].isdigit()]
    lv = num or lv
    return lv[n] if n is not None and 0 <= n < len(lv) else None


def entries(doc, tr=None):
    """[Entry] of the stage (empty: no forms / events): the hand-traced ones with the track's spans, else one per lvd
    record the track switches to"""
    tr = tr if tr is not None else getattr(doc, 'preview_track', None)
    name = getattr(doc, 'name', '')
    if getattr(doc, 'clone', None):
        name = getattr(doc, 'forms_base', None) or ''
    # the hand-traced classes are the stages' normal forms' (an Omega form, end/, is another class: its lvd records)
    defs = _defs(name) if getattr(doc, 'form', 'melee') == 'melee' else None
    out = []
    if defs is not None:
        for d in defs:
            parts = [p for p in d.get('parts', []) if p in doc.parts]
            if d.get('prefix'):
                ex = set(d.get('exclude', ()))
                parts += [p for p in sorted(doc.parts) if p.startswith(tuple(d['prefix'])) and p not in parts and
                          p not in ex]
            spans = []
            if tr is not None and tr.frames:
                if d.get('field') and d['field'][0] in tr.fields:
                    fn, fv = d['field']
                    spans = tr.fields[fn].spans(lambda v, fv=fv: v == fv, tr.frames)
                elif 'lvd_value' in d and 'record' in tr.lvd:
                    spans = tr.lvd['record'].spans(lambda v, fv=d['lvd_value']: v == fv, tr.frames)
                else:
                    spans = SS.merge_spans([s for p in parts for s in tr.shown_spans(p)])
            out.append(Entry(d['key'], d['title'], d['kind'], parts, spans, d.get('lvd'), d.get('force'),
                             d.get('parent')))
        return out
    if tr is None or not tr.frames:
        return out
    rec = tr.lvd.get('record')
    if rec is None or len(set(rec.v)) < 2:
        return out
    timed = {}
    for p in tr.parts():
        sp = tr.shown_spans(p)
        if sp and sum(b - a for a, b in sp) < tr.frames:
            timed[p] = sp
    for n in sorted(set(rec.v)):
        spans = rec.spans(lambda v, n=n: v == n, tr.frames)
        mine = []
        for p, sp in timed.items():
            tot = sum(b - a for a, b in sp)
            inside = sum(max(0, min(b, d) - max(a, c)) for a, b in sp for c, d in spans)
            if tot and inside >= 0.8 * tot:
                mine.append(p)
        f = lvd_name(doc, n)
        out.append(Entry('record%d' % n, 'Layout %d%s' % (n, ' (%s)' % f.split('/')[-1] if f else ''), 'form',
                         sorted(mine), spans, n, None))
    return out


def off_keys(doc):
    return list(doc.scene.data.get('view', {}).get('forms_off', []))


def set_off(doc, key, off):
    v = doc.scene.data.setdefault('view', {})
    cur = set(v.get('forms_off', []))
    if off:
        cur.add(key)
    else:
        cur.discard(key)
    v['forms_off'] = sorted(cur)


def hidden_parts(doc, ents=None):
    """the parts the forms / events switched off hide (a part another form that is on shows stays)"""
    ents = ents if ents is not None else entries(doc)
    off = set(off_keys(doc))
    on_parts = {p for e in ents if e.key not in off and not (e.parent and e.parent in off) for p in e.parts}
    out = set()
    for e in ents:
        if e.key in off or (e.parent and e.parent in off):
            out |= {p for p in e.parts if p not in on_parts}
    return out


def skip_spans(doc, ents=None):
    """the recorded spans the playback leaves out: the forms switched off (an event switched off only hides its
    parts)"""
    ents = ents if ents is not None else entries(doc)
    off = set(off_keys(doc))
    out = []
    for e in ents:
        if e.kind == 'form' and e.key in off:
            out += e.spans
    return SS.merge_spans(out)


def apply(doc, tr=None):
    """the playback's skips from the forms switched off"""
    tr = tr if tr is not None else getattr(doc, 'preview_track', None)
    if tr is None:
        return
    tr.set_skip(skip_spans(doc, entries(doc, tr)))


def bake_window(tr, ents):
    """(start, end) of the recorded frames a clone's bake loops on: from the first change of form to the next change into
    the same form after every form was seen (a seamless loop); else the whole track"""
    forms = [e for e in ents if e.kind == 'form' and e.spans]
    if len(forms) < 2:
        return 0, tr.frames
    starts = sorted((a, e.key) for e in forms for a, _b in e.spans if a > 0)
    if not starts:
        return 0, tr.frames
    f0, k0 = starts[0]
    seen = {k0}
    for f, k in starts[1:]:
        if k == k0 and seen >= {e.key for e in forms}:
            return f0, f
        seen.add(k)
    return 0, tr.frames


# ---------------------------------------------------------------------- in game
NOTE_CLONE = ('A stage clone runs the game\'s generic stage, not this stage\'s class: none of its forms, timers or '
              'random choices exist there. Baking (Stage > Bake the stage\'s code into the clone) carries what the '
              'preview shows: each part\'s place (keys) and when it is shown (visibility keys), looping on the baked '
              'cycle, and with Sm4shCloneTool 2.12 the live lvd record (camera range, blast zone, collisions) on the '
              'same schedule. The forms / events switched off here are left out of the bake.')


def ingame(doc, ents=None):
    """[(key, title, 'in game' | 'view only', why)] per entry: what switching it off does in game"""
    ents = ents if ents is not None else entries(doc)
    out = []
    for e in ents:
        if e.kind == 'form':
            out.append((e.key, e.title, 'in game (baked)', 'left out of the clone\'s baked cycle: its parts never '
                        'shown, its frames skipped, its lvd record never switched to'))
        elif e.kind == 'event':
            out.append((e.key, e.title, 'in game (baked)', 'its parts left hidden in the clone\'s baked cycle (the '
                        'cycle\'s time stays)'))
        else:
            out.append((e.key, e.title, 'in game (baked)', 'its parts left hidden in the clone\'s baked cycle'))
    return out
