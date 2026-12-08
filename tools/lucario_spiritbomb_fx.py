#!/usr/bin/env python3
"""Spirit Bomb (XV2 skill 4, 004_GOK_GKD) and Super Spirit Bomb (skill 40, 040_GKG_GKD): their effects converted into
Lucario's effect bank (0x31E, effect/lucario/lucario.010d0000.*; Mega Lucario draws from the same bank) with
tools/xv2_smash_fx.py's settings (5.04 units a metre, vibrance / HDR from each material's glare, facing-safe emitters),
the particle sets (ptcl.emb + pbind.emb EMPs) and the effect models in XV2's own colours (their EMM tints).

  python3 -I tools/lucario_spiritbomb_fx.py SKILL4_DIR SKILL40_DIR EFFECT_DIR MARIO_PTCL OUT_DIR

SKILL4_DIR / SKILL40_DIR: the two skill folders. EFFECT_DIR: Lucario's effect/lucario (the bank to add to).
MARIO_PTCL: vanilla Mario's mario.010d0000.ptcl: tools/xv2_to_ptcl.py's emitter templates (TEMPLATES) are Mario's;
each template emitter is copied into Lucario's bank first as a one-emitter set under its set's name. Writes
OUT_DIR/effect/lucario/{lucario.010d0000.ptcl, .efc, model/EffLucarioSb*} and OUT_DIR/spiritbomb_fx.json: every set /
model, its efc index and ACMD id (0x031E0000 | index), for tools/lucario_spiritbomb_build.py, and previews in
OUT_DIR/preview/ (every model, the emitters' shape x colour).

The XV2 data is read only (xv2vfx, never run); run with python3 -I.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)
import xv2_smash_fx as FX  # noqa: E402

BANK = 0x31E
BASE = 'lucario.010d0000'
TEX_BASE = 0x151EF000           # the effect models' textures (0x151EF000 + 0x10 a model; the bank has no others here)
TEX_MAX = 128
# the skills: (key, particle-set prefix, model prefix, the EMO models). The models are spheres / shells drawn round
# their bone (no turn baked: XV2's +Z forward is the throw's direction, along the weapon's own Z here)
SKILLS = (('sb', 'PtcLucarioSb', 'EffLucarioSb', ('Gkd_Bom', 'Gkd_Bas', 'Gkd_Plm')),
          ('ssb', 'PtcLucarioSsb', 'EffLucarioSsb', ('Gkd_Cor', 'Gkd_Shot', 'Gkd_End', 'Gkd_Hit')))


def _emp_of(set_name, names):
    for b in sorted((n[:-4] for n in names), key=len, reverse=True):
        if set_name == b or (set_name.startswith(b + '_') and set_name[len(b) + 1:].isdigit()):
            return b + '.emp'
    return set_name + '.emp'


def add_templates(p, mario):
    """xv2_to_ptcl.TEMPLATES' emitters (Mario's) into p, each a one-emitter set under its set's name"""
    import xv2_to_ptcl
    done = []
    for sname, ename in xv2_to_ptcl.TEMPLATES.values():
        try:
            p.find_set(sname)
            continue
        except KeyError:
            pass
        si = mario.find_set(sname)
        k = [mario.emitter_name(e['data']) for e in mario.sets[si]['emitters']].index(ename)
        p.new_set(sname, [p.import_emitter(mario, si, k)], [ename])
        done.append('%s/%s' % (sname, ename))
    return done


LONG_NOTES = []


def _sanitize_long(orig):
    """xv2_to_ptcl.sanitize, after thinning a one-time emitter whose buffer (all it emits over its frames) is past
    xv2_to_ptcl's 4 x MAX_LIVE: its rate lowered (at least 1), then its interval widened (the same frames, fewer
    emissions). Gkd's long charge emitters (XV2 emits a particle a frame for ~300 frames) need it"""
    import xv2_to_ptcl as X

    def run(p, em):
        cap = 4 * X.MAX_LIVE
        if p.field(em, 'one_time') and X.buffer_count(p, em) > cap:
            b0 = X.buffer_count(p, em)
            rate = p.field(em, 'emit_rate')
            if rate > 1:
                p.set_field(em, 'emit_rate', float(max(1.0, rate * cap / float(b0))))
            while X.buffer_count(p, em) > cap:
                p.set_field(em, 'emit_interval', p.field(em, 'emit_interval') + 1)
            LONG_NOTES.append('buffer %d -> %d (rate %g -> %g, interval %d)' % (
                b0, X.buffer_count(p, em), rate, p.field(em, 'emit_rate'), p.field(em, 'emit_interval')))
        return orig(p, em)
    return run


# v1.3: Super Spirit Bomb's models are drawn round their own centre (XV2 draws Gkd_Cor round the user's head bone with
# its ALL bone 3.3 m down and 3.7 m back: in Smash 4, on the bomb's bone 0, that put the sphere 24 units below and 28
# behind the bomb, the user's clip). RECENTRE: the models whose root (TopN) gets a translation each frame that puts
# their biggest mesh's centre on the origin; their full radius (for the ACMD's sizes) goes into spiritbomb_fx.json
RECENTRE = ('Gkd_Cor', 'Gkd_Shot', 'Gkd_End', 'Gkd_Hit')


def mesh_extents(model_dir):
    """[(frame, [(mesh name, centre xyz, radius)])] of an effect model folder, its meshes through its animation"""
    import numpy as np
    import nud
    import omo
    bones = omo.vbn_read(os.path.join(model_dir, 'model.vbn'))
    o = omo.Omo(open(os.path.join(model_dir, 'model.omo'), 'rb').read())
    ms = nud.read(os.path.join(model_dir, 'model.nud'))
    out = []
    for fr in range(o.frames):
        w = omo.world(o, bones, fr)
        row = []
        for m in ms:
            mat = np.array(w[bones[m.bone][0]])
            pts = np.array(m.polygons[0].pos)[:, :3]
            q = (np.c_[pts, np.ones(len(pts))] @ mat.T)[:, :3]
            c = q.mean(0)
            row.append((m.name, [float(x) for x in c], float(np.linalg.norm(q - c, axis=1).max())))
        out.append((fr, row))
    return out


def recentre(model_dir):
    """TopN translated each frame by minus its biggest mesh's centre (a mesh scaled to nothing: the last centre kept);
    returns the biggest radius drawn"""
    import omo
    bones = omo.vbn_read(os.path.join(model_dir, 'model.vbn'))
    path = os.path.join(model_dir, 'model.omo')
    o = omo.Omo(open(path, 'rb').read())
    h = bones[0][2]
    assert bones[0][0] == 'TopN' and not 0 <= bones[0][1] < len(bones)          # the root
    ext = mesh_extents(model_dir)
    pos, rot, scl, last, rmax = [], [], [], (0.0, 0.0, 0.0), 0.0
    for fr, row in ext:
        _n, c, r = max(row, key=lambda t: t[2])
        if r > 1e-3:
            last = c
        rmax = max(rmax, r)
        p0, q0, s0 = o.sample(h, fr) or ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0))
        pos.append(tuple(p0[k] - last[k] for k in range(3)))       # TopN's translation is in the world: a shift
        rot.append(tuple(q0))
        scl.append(tuple(s0))
    omo.set_node(o, h, pos=pos, rot=rot, scl=scl)
    open(path, 'wb').write(o.encode())
    return rmax


def convert(skills, effect_dir, out_dir, mario_ptcl, hdr='glare'):
    import efc
    import ptcl
    import xv2_to_ptcl
    import xv2vfx
    dst = os.path.join(out_dir, 'effect', 'lucario')
    prev = os.path.join(out_dir, 'preview')
    os.makedirs(os.path.join(dst, 'model'), exist_ok=True)
    os.makedirs(prev, exist_ok=True)
    p = ptcl.Ptcl(open(os.path.join(effect_dir, BASE + '.ptcl'), 'rb').read())
    e = efc.Efc(open(os.path.join(effect_dir, BASE + '.efc'), 'rb').read())
    before = len(p.build())
    templates = add_templates(p, ptcl.Ptcl(open(mario_ptcl, 'rb').read()))
    doc = {'templates': templates, 'bank': '0x%X' % BANK, 'tex_base': '0x%08X' % TEX_BASE, 'unit': FX.UNIT, 'hdr': hdr, 'skills': {}}
    k_model = 0
    for (key, prefix, mprefix, models), skill_dir in zip(SKILLS, skills):
        pkg = xv2vfx.load_package(skill_dir, strict=False)
        mats = FX.material_table(pkg)
        old, old_rep = xv2_to_ptcl.TEX_MAX, xv2_to_ptcl.REPEAT_UV
        old_san = xv2_to_ptcl.sanitize
        xv2_to_ptcl.TEX_MAX = TEX_MAX
        xv2_to_ptcl.REPEAT_UV = True
        xv2_to_ptcl.sanitize = _sanitize_long(old_san)
        del LONG_NOTES[:]
        try:
            made, log = xv2_to_ptcl.convert_package(p, skill_dir, prefix, unit=FX.UNIT, strict=False)
        finally:
            xv2_to_ptcl.TEX_MAX, xv2_to_ptcl.REPEAT_UV, xv2_to_ptcl.sanitize = old, old_rep, old_san
        sets, notes = {}, []
        for si, name, chunk in made:
            emp = _emp_of(name[len(prefix):], list(pkg['emp']))
            idx = e.add(si + 1)
            names = [en for _b, en, _n in chunk]
            sets.setdefault(emp, []).append({'set': name, 'set_index': si, 'efc': idx,
                                             'id': '0x%08X' % ((BANK << 16) | idx), 'emitters': names})
            k = 0
            for em in p.sets[si]['emitters']:
                d = em['data']
                if d is None:
                    continue
                en = names[k] if k < len(names) else None
                k += 1
                notes.append('%s %s: %s' % (name, en, FX.hdr_emitter(p, d, mats.get(emp, {}).get(en), hdr)))
                FX.facing_safe(p, d)
        mdoc = {}
        for name in models:
            emm = pkg['emm'].get(name + '.emm', {})
            tints = FX.model_tints(emm)
            if tints is None:
                mdoc[name + '.emo'] = {'left_out': 'refraction material: no Smash 4 equivalent'}
                continue
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'xv2_to_nud.py'), skill_dir, name,
                                os.path.join(dst, 'model'), '--prefix', mprefix, '--tex-base',
                                hex(TEX_BASE + 0x10 * k_model), '--plain', '1', '--scale', str(FX.UNIT),
                                # v1.3: XV2's MTN colour lerp(MatCol2, MatCol1, tex) (v1-v1.2's MatCol1 x MatCol2 was
                                # 0 for Gkd_Bas / Bom / Plm: the black sphere), the brightest drawn channel at
                                # FX.HDR_CAP (SSB's x8 GlareCol tint: the flat saturated cyan blob), each model's
                                # textures its own IDs (SbBas / SbBom shared 0x151EF010 / 11)
                                '--matcol', 'lerp', '--gain-cap', str(FX.HDR_CAP), '--tex-exact', '1',
                                '--tint', ';'.join('%s=%g,%g,%g' % ((m,) + t) for m, t in tints.items())],
                               capture_output=True, text=True)
            if r.returncode != 0:
                mdoc[name + '.emo'] = {'left_out': 'xv2_to_nud: ' + (r.stderr or r.stdout)[-300:]}
                continue
            folder = mprefix + name.split('_', 1)[1]
            radius = recentre(os.path.join(dst, 'model', folder)) if name in RECENTRE else None
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'xv2_to_nud.py'), 'verify',
                                os.path.join(dst, 'model', folder)], capture_output=True, text=True)
            assert r.returncode == 0, (r.stdout + r.stderr)[-2000:]
            # the preview (best effort: a frame scaled to 0, e.g. Gkd_Cor's first, has no inverse for its normals)
            subprocess.run([sys.executable, '-I', os.path.join(HERE, 'xv2_to_nud.py'), 'verify',
                            os.path.join(dst, 'model', folder), '--preview', prev], capture_output=True, text=True)
            idx = e.add(0, folder)
            mdoc[name + '.emo'] = {'folder': folder, 'efc': idx, 'id': '0x%08X' % ((BANK << 16) | idx),
                                   'tex_base': '0x%08X' % (TEX_BASE + 0x10 * k_model), 'tint': tints}
            if radius is not None:
                mdoc[name + '.emo'].update(recentred=True, radius=round(radius, 3))
            k_model += 1
        doc['skills'][key] = {'dir': os.path.basename(os.path.normpath(skill_dir)), 'sets': sets, 'models': mdoc,
                              'skipped': log, 'emitter_notes': notes, 'thinned': list(LONG_NOTES)}
    out = p.build()
    assert ptcl.Ptcl(out).validate() == []
    open(os.path.join(dst, BASE + '.ptcl'), 'wb').write(out)
    open(os.path.join(dst, BASE + '.efc'), 'wb').write(e.build())
    doc['ptcl_bytes'] = [before, len(out)]
    doc['facing_problems'] = FX.facing_emitters(p, [s['set_index'] for sk in doc['skills'].values()
                                                    for v in sk['sets'].values() for s in v])
    return doc


def main():
    a = sys.argv[1:]
    if len(a) != 5:
        sys.exit(__doc__)
    doc = convert(a[:2], a[2], a[4], a[3])
    with open(os.path.join(a[4], 'spiritbomb_fx.json'), 'w') as fh:
        json.dump(doc, fh, indent=1)
    print('ptcl %d -> %d bytes' % tuple(doc['ptcl_bytes']))
    for key, sk in doc['skills'].items():
        for emp, v in sk['sets'].items():
            print('%s %-24s %s' % (key, emp, ', '.join('%s %s' % (s['set'], s['id']) for s in v)))
        for m, v in sk['models'].items():
            print('%s %-24s %s' % (key, m, v.get('id', v.get('left_out'))))
        print('%s skipped %d' % (key, len(sk['skipped'])))
    print('facing problems %d' % len(doc['facing_problems']))


if __name__ == '__main__':
    main()
