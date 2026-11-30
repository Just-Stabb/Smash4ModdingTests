#!/usr/bin/env python3
"""Cementoss v3.3.2: checks on his built motions (fighters/cementoss/README.md "v3.3.2").

  python3 -I tools/cementoss_motion_test.py BODY.pac RESULT.pac HIS_VBN

- the face reset (the user: "facial animation never gets reset, usually angry after doing an attack"): every motion of
  both pacs keys every bone under `face` (the eyes, jaw, eyelids, cheeks, lips, the type bones); a type plate is shown
  (scale > 1) only in a motion EXPRESSIONS names, and the Wait after an attack (Smash plays it next) holds every plate
  hidden at its bind scale 1 from its first frame;
- the tracks in vbn order (the joint table's 26 first, as vanilla's: gameplay joints follow the order);
- up air's upper body (v3.3.3): BustN 1.35 and HeadN 1.35 on top at Ness's peak frame; the face, its plates and the
  helmet (HatN / FaceN) are HeadN's children, so they grow with it (no track of their own scales them back).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
import nud_preview as NP  # noqa: E402
import cementoss_v33 as V  # noqa: E402

FAILS = []


def check(ok, what):
    print('%s %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        FAILS.append(what)


def key_of(name):
    return name.split('Main', 1)[-1][:-4] if 'Main' in name else name


def main():
    body, result, vbn = sys.argv[1:4]
    bones, _ = NP.vbn_bind(vbn)
    names = [n for n, _p, _h in bones]
    hashes = {n: h for n, _p, h in bones}
    face = V.face_rest_bones(bones)
    types = [b for b in face if 'type' in b or b == 'wrinkle']
    order = {h: i for i, (_n, _p, h) in enumerate(bones)}
    check(len(face) == 55 and len(types) == 8, 'the face subtree: %d bones (eyes, jaw, 44 face-rig bones, 8 type '
          'bones: %s)' % (len(face), types))
    for pac, path in (('body', body), ('result', result)):
        miss, shown_wrong, unsorted, n = [], [], [], 0
        for name, data in omo.pac_read(path):
            if not name.endswith('.omo'):
                continue
            n += 1
            o = omo.Omo(data)
            have = {nd[1] for nd in o.nodes}
            lack = [b for b in face if hashes[b] not in have]
            if lack:
                miss.append((key_of(name), len(lack)))
            ex = V.expression_of(key_of(name)) if pac == 'body' else None
            for t in types:
                big = max(max(o.sample(hashes[t], f)[2]) for f in (0, o.frames // 2, o.frames - 1))
                if (big > 1.001) != (t == ex):
                    shown_wrong.append((key_of(name), t, round(big, 2)))
            idx = [order.get(nd[1], len(order)) for nd in o.nodes]
            if idx != sorted(idx):
                unsorted.append(key_of(name))
        check(not miss, '%s: every motion (%d) keys all %d face / type bones%s' % (pac, n, len(face),
                                                                                    (': missing %s' % miss[:5]) if miss else ''))
        check(not shown_wrong, '%s: a plate shown only where EXPRESSIONS asks (%s)' % (pac, shown_wrong[:5]))
        check(not unsorted, '%s: tracks in vbn order (%s)' % (pac, unsorted[:5]))
    ents = dict(omo.pac_read(body))
    pick = lambda k: omo.Omo(ents[[e for e in ents if e.endswith('Main%s.omo' % k)][0]])  # noqa: E731
    jab, wait = pick('C00Attack11'), pick('A00Wait1')
    a_jab = max(jab.sample(hashes['eyetype_A'], f)[2][0] for f in range(jab.frames))
    a_wait = [wait.sample(hashes['eyetype_A'], f)[2][0] for f in range(wait.frames)]
    check(a_jab > 99 and max(a_wait) < 1.001, 'jab 1 then Wait: the angry plate x %.0f in the jab, x %.3f from the Wait\'s '
          'first frame (no plate)' % (a_jab, a_wait[0]))
    ua = pick('C05AttackAirHi')
    peak = max(max(ua.sample(hashes['HeadN'], f)[2]) for f in range(ua.frames))
    bust = [ua.sample(hashes['BustN'], f)[2][0] for f in range(ua.frames)]
    head = [ua.sample(hashes['HeadN'], f)[2][0] for f in range(ua.frames)]
    tot = max(b_ * h_ for b_, h_ in zip(bust, head))
    at = bust.index(max(bust))
    check(abs(peak - V.UAIR_HEAD_PEAK) < 0.01 and abs(max(bust) - V.UAIR_BUST_PEAK) < 0.01 and abs(tot - 1.8225) < 0.01
          and at == 7 and head.index(max(head)) == 7 and abs(bust[14] - 1) < 1e-3 and abs(bust[6] - 1) < 1e-3,
          'v3.3.3 up air: BustN (his chest, arms and head) scale peak %.3f and HeadN\'s own %.3f at frame %d (Ness\'s '
          'curve: 7 - 13), the head %.3f in all; 1 before and after' % (max(bust), peak, at, tot))
    under_bust = [n for n, p_, _h in bones if 0 <= p_ < len(names) and names[p_] == 'BustN']
    check(set(under_bust) >= {'LShoulderN', 'RShoulderN', 'NeckN'}, 'v3.3.3 up air: the shoulders and the neck (and '
          'so the arms and the head) are BustN\'s children: %s' % under_bust)
    par = {n: names[p] if 0 <= p < len(names) else None for n, p, _h in bones}

    def under(b, a):
        while b is not None:
            if b == a:
                return True
            b = par[b]
        return False
    check(all(under(b, 'HeadN') for b in face + ['HatN', 'FaceN']),
          'up air: every face / type bone, HatN and FaceN under HeadN: they grow with it')
    smaller = [b for b in face + ['HatN', 'FaceN'] if b in hashes and ua.node(hashes[b]) and
               min(min(ua.sample(hashes[b], f)[2]) for f in range(ua.frames)) < 0.999]
    check(not smaller, 'up air: no head child keyed smaller (%s)' % smaller)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
