"""Where the editor finds Sm4shCloneTool (its shared core): beside it in the repository (../sm4shclonetool) or inside the
package (clonetool/). Its vendor/ folder (the stage-format readers: lvd, nud, nut, omo, xmb, mta, fbx_bin, ...) goes on
the path too."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CANDIDATES = [os.path.join(ROOT, 'clonetool'), os.path.join(os.path.dirname(ROOT), 'sm4shclonetool')]
CLONETOOL = next((c for c in CANDIDATES if os.path.isdir(os.path.join(c, 'sm4shclonetool'))), None)
if CLONETOOL is None:
    raise ImportError('Sm4shCloneTool not found (looked in %s)' % ', '.join(CANDIDATES))
VENDOR = os.path.join(CLONETOOL, 'vendor')
for p in (CLONETOOL, VENDOR):
    if p not in sys.path:
        sys.path.insert(0, p)
