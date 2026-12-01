#!/usr/bin/env python3
"""Sm4shEasyStageEditor from the command line (the window's edits, for scripts and batch jobs).

A stage is given as a folder (--stage FOLDER), or from a project (--project OUT with --clone NAME or --vanilla NAME,
--form melee|end). The result goes to a folder (--out FOLDER), back into the project's clone (--save), or into a new
stage clone of the project (--new-clone NAME [--title T] [--page 1|2]).

  python cli.py info    --stage FOLDER                       parts, layers, collisions, checks
  python cli.py check   --project OUT --clone NAME            the checks (exit 1 on an error)
  python cli.py import  --stage FOLDER --model scene.fbx --name island [--layer 0-3] [--scale S] [--move X,Y,Z]
                        [--rotate X,Y,Z] [--preset auto|lit|unlit|...] [--collision] --out OUT_FOLDER
  python cli.py copy    --stage FOLDER --from OTHER_FOLDER --parts a,b [--collisions 0,3] --out OUT_FOLDER
  python cli.py slice   --stage FOLDER --part NAME [--no-ledges] [--drop] --out OUT_FOLDER
  python cli.py background --stage FOLDER --part NAME --layer 2 --out OUT_FOLDER
  python cli.py build   --project OUT --clone NAME              Sm4shCloneTool's build (executable outputs)
  python cli.py render  --stage FOLDER --png OUT.png [--side] [--size 1280x720]   (needs OpenGL 3.3)
  python cli.py track   --stage FOLDER --exe cross_f.rpx [--frames N]   (1.14) the stage's own code run for its
                        preview (made once and cached, as the window does): what it moves, hides, copies and makes
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sm4sheasystageeditor import collision as C  # noqa: E402
from sm4sheasystageeditor import editor as E  # noqa: E402
from sm4sheasystageeditor import modelbuild as MB  # noqa: E402
from sm4sheasystageeditor import project as PJ  # noqa: E402
from sm4sheasystageeditor import stage as ST  # noqa: E402


def _vec(s, n=3):
    v = [float(x) for x in (s or '').split(',') if x.strip()]
    return tuple((v + [0.0] * n)[:n])


def load(a):
    proj = None
    if a.project:
        proj = PJ.Project(a.project, a.data, a.exe)
        if a.clone:
            doc = proj.open_clone(a.clone, a.form)
        elif a.vanilla:
            doc = proj.open_vanilla(a.vanilla, a.form)
        else:
            raise SystemExit('--project needs --clone NAME or --vanilla NAME')
    elif a.stage:
        doc = ST.StageDoc.load(a.stage, a.name_in_files, a.form)
        doc.clone = None
    else:
        raise SystemExit('give --stage FOLDER or --project OUT')
    return proj, doc


def finish(a, proj, doc, ed):
    issues = ed.checks()
    for i in issues:
        print('check: %r' % i)
    if a.out:
        files = doc.save(a.out)
        print('wrote %s (%d files)' % (a.out, len(files)))
    elif a.new_clone:
        spec = proj.save_as_clone(doc, a.new_clone, a.title or a.new_clone, a.page, None, bool(proj.exe))
        print('new stage clone %s (cosmetic 0x%X)' % (a.new_clone, spec['cosmetic']))
    elif a.save:
        proj.save(doc)
    else:
        print('(nothing written: give --out FOLDER, --save or --new-clone NAME)')
    return 1 if any(i.severity == 'error' for i in issues) else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=['info', 'check', 'import', 'copy', 'slice', 'background', 'build', 'render',
                                        'track'])
    ap.add_argument('--stage')
    ap.add_argument('--name-in-files', help='the stage\'s name in its file names (default: the folder\'s name)')
    ap.add_argument('--project')
    ap.add_argument('--data')
    ap.add_argument('--exe')
    ap.add_argument('--clone')
    ap.add_argument('--vanilla')
    ap.add_argument('--form', default='melee', choices=['melee', 'end'])
    ap.add_argument('--out')
    ap.add_argument('--save', action='store_true')
    ap.add_argument('--new-clone')
    ap.add_argument('--title')
    ap.add_argument('--page', type=int, default=2)
    ap.add_argument('--model')
    ap.add_argument('--name', default='model')
    ap.add_argument('--layer', type=int, default=0)
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--move')
    ap.add_argument('--rotate')
    ap.add_argument('--preset', default='auto')
    ap.add_argument('--no-flip-v', action='store_true')
    ap.add_argument('--two-sided', action='store_true')
    ap.add_argument('--collision', action='store_true', help='import: also collision from the model')
    ap.add_argument('--from', dest='src')
    ap.add_argument('--parts', default='')
    ap.add_argument('--collisions', default='')
    ap.add_argument('--part')
    ap.add_argument('--no-ledges', action='store_true')
    ap.add_argument('--drop', action='store_true')
    ap.add_argument('--png')
    ap.add_argument('--side', action='store_true')
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--frames', type=int, default=0)
    a = ap.parse_args(argv)
    proj, doc = load(a)
    ed = E.Editor(doc)
    if a.command == 'track':                         # (1.14)
        from sm4sheasystageeditor import stagesim as SS
        exe = a.exe or (proj.exe if proj is not None else None)
        if not exe:
            raise SystemExit('track needs --exe cross_f.rpx')
        tr = SS.make(doc, exe, frames=a.frames or SS.FRAMES,
                     progress=lambda d, n: print('  frame %d of %d' % (d, n), flush=True) if d % 600 == 0 else None)
        moved = sorted({f for f, _c in tr.keys if tr.moved(f)})
        print('stage %s: %d frames (%s), %.1f s' % (doc.name, tr.frames, tr.status, tr.seconds))
        for n, cps in sorted(tr.parts().items()):
            print('  %s: %d model(s)%s' % (n, len(cps), ', moved / hidden by its code' if n in moved else ''))
        print('  %d collision(s) its code makes' % len(tr.grounds))
        return 0 if tr.status == 'ok' else 1
    if a.command == 'info':
        print('stage %s (%s), %s' % (doc.name, doc.form, doc.folder))
        for n, p in doc.parts.items():
            print('  part %-36s %-18s light set %2d, order %2d, %d texture(s)%s%s' % (
                n, p.layer, p.lightset or 0, p.drawing_order or 0, len(p.texture_ids()),
                ', animated' if p.anims else '', ', collision: ' + ', '.join(c.name for c in doc.part_collisions(p))
                if doc.part_collisions(p) else ''))
        for c in doc.lvd.collisions:
            print('  collision %-34s %s, %d line(s), %d ledge(s): %s' % (
                c.name, 'drop-through' if C.drop_through(c) else 'solid', C.line_count(c), len(c.cliffs),
                ', '.join(sorted({C.kind_name(m[3]) for m in c.mats}))))
        print('  %d spawns, %d respawns, %d camera / %d blast box(es), %d item spawner(s)' % (
            len(doc.lvd.spawns), len(doc.lvd.respawns), len(doc.lvd.camera), len(doc.lvd.blast), len(doc.lvd.items)))
        from sm4sheasystageeditor import gimmicks as GM          # (1.6)
        for k in ('dmg', 'shape', 'gpt'):
            for e in GM.section(doc.lvd, k):
                code, _why = GM.status(k, e)
                if GM.settings_point(k, e):                      # (1.7) values, not a place
                    print('  %-13s %-40s values (%g, %g, %g): live (stage clones, Sm4shCloneTool %s)' % (
                        GM.TITLES[k], GM.label(k, e), e.x, e.y, e.z,
                        '2.8' if GM.tag_code(e)[0] in ('ANM', 'STP') else
                        '2.7' if GM.tag_code(e)[0] in tuple(GM.HAZARDS_18) + tuple(GM.POINT_HAZARDS) + ('HRK',)
                        else '2.6'))
                    continue
                print('  %-13s %-40s %-9s at (%.1f, %.1f): %s' % (
                    GM.TITLES[k], GM.label(k, e), GM.shape_kind(k, e), *GM.center(k, e),
                    ('live (stage clones, Sm4shCloneTool %s)' % ('2.8' if GM.hazard(k, e) == GM.TRIGGER_AREA else '2.7'
                                                                 if GM.hazard(k, e) in GM.SETTINGS else '2.6')
                     if GM.hazard(k, e) else 'live (works in a new stage)')
                    if code == 'live' else 'stage code only'))
        for i in ed.checks():
            print('check: %r' % i)
        return 0
    if a.command == 'check':
        issues = ed.checks()
        for i in issues:
            print(repr(i))
        print('%d error(s), %d warning(s)' % (sum(i.severity == 'error' for i in issues),
                                             sum(i.severity == 'warning' for i in issues)))
        return 1 if any(i.severity == 'error' for i in issues) else 0
    if a.command == 'import':
        from sm4sheasystageeditor import meshio
        sc = meshio.load(a.model)
        print(sc.summary())
        opts = MB.ImportOptions(a.name, a.preset, a.layer, a.scale, _vec(a.rotate), _vec(a.move), not a.no_flip_v,
                                a.two_sided)
        name = ed.import_model(sc, opts)
        if a.collision:
            ed.collision_from_part(name)
        return finish(a, proj, doc, ed)
    if a.command == 'copy':
        src = ST.StageDoc.load(a.src)
        parts = [x for x in a.parts.split(',') if x]
        cols = [int(x) for x in a.collisions.split(',') if x]
        ed.copy_parts(src, parts, True, cols)
        return finish(a, proj, doc, ed)
    if a.command == 'slice':
        ed.collision_from_part(a.part, ledges=not a.no_ledges, drop=a.drop)
        return finish(a, proj, doc, ed)
    if a.command == 'background':
        ed.background_copy(a.part, a.layer)
        return finish(a, proj, doc, ed)
    if a.command == 'build':
        if proj is None:
            raise SystemExit('build needs --project')
        s = proj.build(doc if a.clone else None)
        for line in s.get('checks', []):
            print('check: ' + line)
        return 0
    if a.command == 'render':
        from PIL import Image
        from sm4sheasystageeditor import gl as G
        w, h = (int(x) for x in a.size.lower().split('x'))
        cam = G.Camera()
        cam.side = a.side
        pts = [v for c in doc.lvd.collisions for v in c.verts] or [(0, 0)]
        import numpy as np
        arr = np.array(pts)
        cam.frame(np.r_[arr.min(0) - 20, -30], np.r_[arr.max(0) + 20, 30])
        Image.fromarray(G.offscreen(doc, cam, w, h)).save(a.png)
        print('wrote %s' % a.png)
        return 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
