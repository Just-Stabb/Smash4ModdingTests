#!/usr/bin/env python3
"""Build the standalone Sm4shEasyStageEditor zip: the editor, Sm4shCloneTool's core it runs on (clonetool/: the
sm4shclonetool package, its vendor/ readers and executable patches, the Aroma plugin), the launchers, the README, the
licences and the screenshots. No game data, no tests.

  python3 make_package.py OUT.zip [--check-stage STAGE_FOLDER]

--check-stage: unpack the zip into a temporary folder and run its command line there with `python -I` (nothing but the
package on the path) on that stage folder, and check every module comes from the package.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.join(os.path.dirname(HERE), 'sm4shclonetool')
TOP = 'Sm4shEasyStageEditor'
FILES = ['editor.py', 'cli.py', 'setup.bat', 'run.bat', 'run_cli.bat', 'requirements.txt', 'README.md', 'LICENSE.txt',
         'THIRD_PARTY.txt']
CT_FILES = ['LICENSE.txt', 'THIRD_PARTY.txt', 'aroma/README.md', 'aroma/sm4shclonetool.wps']


def _tree(z, src, dst, exts=('.py', '.json', '.txt')):
    for root, ds, fs in os.walk(src):
        ds[:] = sorted(d for d in ds if d != '__pycache__')
        for f in sorted(fs):
            if f.endswith(exts):
                p = os.path.join(root, f)
                z.write(p, os.path.join(dst, os.path.relpath(p, src)))


def build(out, shots):
    if os.path.exists(out):
        os.unlink(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        _tree(z, os.path.join(HERE, 'sm4sheasystageeditor'), os.path.join(TOP, 'sm4sheasystageeditor'))
        for f in FILES:
            z.write(os.path.join(HERE, f), os.path.join(TOP, f))
        _tree(z, os.path.join(CT, 'sm4shclonetool'), os.path.join(TOP, 'clonetool', 'sm4shclonetool'))
        _tree(z, os.path.join(CT, 'vendor'), os.path.join(TOP, 'clonetool', 'vendor'))
        for f in CT_FILES:
            p = os.path.join(CT, f)
            if os.path.exists(p):
                z.write(p, os.path.join(TOP, 'clonetool', f))
            else:
                print('NOTE: clonetool/%s is not there: the Aroma output of builds needs it' % f)
        for d in shots:                    # the screenshots, and their folders (layout_1_2/: before / after)
            for root, ds, fs in os.walk(d):
                ds.sort()
                for f in sorted(fs):
                    if f.endswith('.png'):
                        p = os.path.join(root, f)
                        z.write(p, os.path.join(TOP, 'screenshots', os.path.relpath(p, d)))
    print('wrote %s (%d bytes)' % (out, os.path.getsize(out)))


def standalone_check(zpath, stage):
    tmp = tempfile.mkdtemp(prefix='sse_pkg_')
    try:
        zipfile.ZipFile(zpath).extractall(tmp)
        top = os.path.join(tmp, TOP)
        r = subprocess.run([sys.executable, '-I', os.path.join(top, 'cli.py'), 'info', '--stage', stage], cwd=tmp,
                           capture_output=True, text=True)
        print(r.stdout.strip()[:600], r.stderr.strip()[-800:])
        r2 = subprocess.run([sys.executable, '-I', '-c', 'import sys; sys.path.insert(0, %r); '
                             'from sm4sheasystageeditor import _paths, stage, editor, project, meshio, modelbuild, '
                             'copyparts, slicer, collision, render, scene, grid, keyframes, timing, shading, glgame, '
                             'stagefx; '
                             'import lvd, nud, nut, omo, xmb, mta, fbx_bin; '
                             'from sm4shclonetool import session, anim_import; '
                             'print(lvd.__file__); print(nud.__file__); print(session.__file__)' % top], cwd=tmp,
                            capture_output=True, text=True)
        print(r2.stdout.strip(), r2.stderr.strip()[-400:])
        ok = r.returncode == 0 and 'COL_' in r.stdout and all(
            os.path.join(top, 'clonetool', *m.split('/')) in r2.stdout for m in ('vendor/lvd.py', 'vendor/nud.py',
                                                                                 'sm4shclonetool/session.py'))
        print('standalone check: %s' % ('ok' if ok else 'FAILED'))
        return ok
    finally:
        shutil.rmtree(tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--screenshots', action='append', help='default: ./screenshots')
    ap.add_argument('--check-stage')
    a = ap.parse_args()
    build(a.out, a.screenshots or [os.path.join(HERE, 'screenshots')])
    if a.check_stage:
        sys.exit(0 if standalone_check(a.out, a.check_stage) else 1)


if __name__ == '__main__':
    main()
