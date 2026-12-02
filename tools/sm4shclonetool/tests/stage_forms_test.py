#!/usr/bin/env python3
"""(2.12) A stage clone's form schedule (stage_forms.py) in unicorn, on the game's own code around the hooks:

  python3 tools/sm4shclonetool/tests/stage_forms_test.py PATCHED.rpx

PATCHED: an executable the tool patched with a stage clone whose stage file has a form schedule (run_all's build 5:
CloneField with `_tag_FRS` points: a 600-frame cycle, records 0 -> 1 at frame 200 -> 2 at frame 400).

Checks:
- the part is laid out after the stage enemies' (empty without enemies), the kinds part after it; the two hooks
  (0x02D1CFD4, 0x02D1A6B8) are `bl` into the part, from the game's own words (`fmr f31, f1`, `li r12, 0`);
- the game's constructor 0x02D1A660 (its base constructor and resource handles stood in for) runs through the hook:
  every row's clock 0 and live record -1, r12 = 0 as the game's word (the bytes +0x1128 / +0x1129 and words +0x1120 /
  +0x1124 it clears are 0), the stage returned;
- the game's update 0x02D1CF9C (the base update 0x031415C8 stood in for) on the clone's kind: the lvd record calls
  0x0314AF98, 0x0314BC84 and 0x0314B054 (stood in for: recorded; the first writes the record's stand-in blast zone to
  the stage's +0xE8 and camera range to +0xF8, as the game's copies the lvd record's) with the stage and the scheduled
  record, then the push 0x03141FCC (the game's own code, run) with the stage, at the first frame and at each scheduled
  frame, in that order, the cycle repeated (two cycles: 6 switches, the first of the second cycle at frame 600); the
  update's own result returned (the base update's), f1 kept (the update runs on with it);
- the camera manager (a stand-in object at [0x10352470] with the game's vtable 0x1011E1C8, so its own setters run)
  holds the scheduled record's camera range (its getter +0xF4) and blast zone (+0x10C, zone 0) after each switch:
  what the out-of-bounds checks read (the stage's scales +0x334..+0x340 1.0: the stprm isn't loaded here);
- at half speed (f1 0.5: the models' animations advance by it too) the switches come at twice the frames;
- the Omega form's kind (kind + 1) has the same schedule;
- a vanilla stage kind (0x15) and the kind past the clones: no call, the update as without the part;
- a new match (the constructor again) starts the schedule from its first entry.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import stage_motion_test as MT  # noqa: E402
from sm4shclonetool import stage_forms as SF  # noqa: E402

FAILS = []
CTOR = 0x02D1A660
BASE_CTOR, HANDLE = 0x031408CC, 0x032D3E3C
PUSH = 0x03141FCC                       # the game's push of the stage's boxes to the camera manager
MEMSET = 0x04B811D0                     # an import the push's scaled-box code calls
CAM_PTR, CAM_VT = 0x10352470, 0x1011E1C8
CAM_RANGE, CAM_BLAST = 0x02D2AD24, 0x02D2AD9C   # the camera manager's getters (+0xF4, +0x10C)


def rec_boxes(r):
    """record r's stand-in camera range and blast zone (left, right, top, bottom each)"""
    return ((-150.0 - 5 * r, 150.0 + 5 * r, 130.0 + 5 * r, -50.0 - 5 * r),
            (-200.0 - 10 * r, 200.0 + 10 * r, 180.0 + 10 * r, -100.0 - 10 * r))


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def _target(a, w):
    off = w & 0x03FFFFFC
    if off & 0x02000000:
        off -= 0x04000000
    return (a + off) & 0xFFFFFFFF


def main():
    path = sys.argv[1]
    m = MT.M(path)
    from sm4shclonetool import exe as X
    from sm4shclonetool.rpx import Rpx
    base, rec = X.find_marker(Rpx(path))
    stages = rec['registry']['stages']
    clone = next(s for s in stages if s.get('forms'))
    kind = clone['kind']
    sc = clone['forms']
    lay = X.layout(base, rec['registry'])
    lo, hi = lay['stage_forms']
    check('the part is laid out after the stage enemies\' (0x%08X-0x%08X), the kinds part after it' % (lo, hi),
          (lo == lay['stage_enemies'][1], hi - lo == SF.SIZE, lay['kinds'][0] == hi), (True, True, True))
    for a, w in SF.SITES:
        word = m.w(a)
        check('hook 0x%08X is a bl into the part (was 0x%08X)' % (a, w),
              (word >> 26 == 18 and word & 3 == 1, lo <= _target(a, word) < hi), (True, True))
    calls = []
    frame = [0]

    def lvd_record():               # 0x0314AF98 stood in for: the record's boxes into the stage's fields
        r = m.r(4)
        cam_box, blast = rec_boxes(r)
        m.mu.mem_write(m.r(3) + 0xE8, struct.pack('>8f', *(blast + cam_box)))
        calls.append((frame[0], 'camera', m.r(3), r))
    m.stub(SF.CAMERA_BLAST, lvd_record)
    for fn, nm in ((SF.COLLISIONS, 'collisions'), (SF.AREA, 'area')):
        m.stub(fn, lambda nm=nm: (calls.append((frame[0], nm, m.r(3), m.r(4))), None)[1])
    m.mu.hook_add(MT.UC_HOOK_CODE, lambda uc, a, s, u: calls.append((frame[0], 'push', m.r(3), None)), None,
                  PUSH, PUSH)        # the game's push runs (recorded only)
    m.stub(MEMSET, lambda: (m.mu.mem_write(m.r(3), bytes([m.r(4) & 0xFF]) * m.r(5)), m.r(3))[1], import_=True)
    m.stub(BASE_CTOR, lambda: m.r(3))
    m.stub(HANDLE, lambda: m.r(3))
    cam = m.alloc(0x800)
    m.setw(cam, CAM_VT)
    m.setw(CAM_PTR, cam)

    def cam_boxes():
        return (struct.unpack('>4f', bytes(m.mu.mem_read(m.call(CAM_RANGE, cam), 16))),
                struct.unpack('>4f', bytes(m.mu.mem_read(m.call(CAM_BLAST, cam, 0), 16))))

    def make(k):
        st = m.alloc(0x1200)
        m.mu.mem_write(st + 0x1120, b'\xAA' * 12)       # what the constructor clears
        got = m.call(CTOR, st, 0)
        m.setw(st, k)
        for off in (0x1044, 0x104C):
            m.setw(st + off, 0)
        for off in (0x334, 0x338, 0x33C, 0x340):       # the stage's camera scales (its stprm's): 1.0
            m.setf(st + off, 1.0)
        m.mu.mem_write(cam + 0x380, bytes(0x180))      # the camera manager's boxes as before any push
        return st, got

    st, got = make(kind)
    rows = lo + _rows_off(m, lo)
    check('the game\'s constructor ran through its hook: the stage returned, the words it clears 0 (r12 = 0 as its own '
          'word), every row\'s clock 0 and live record -1', (got == st, m.w(st + 0x1120), m.w(st + 0x1124),
                                                           bytes(m.mu.mem_read(st + 0x1128, 2)),
                                                           _row_state(m, rows, kind)),
          (True, 0, 0, b'\0\0', (0.0, 0xFFFFFFFF)))

    def run(st, n, rate=1.0):
        out = []
        for f in range(n):
            frame[0] = f
            calls.clear()
            r = m.call(MT.STAGE_UPDATE, st, f=(rate,))
            if calls:
                out.append((f, [(c[1], c[2] == st, c[3]) for c in calls], cam_boxes()))
            if r != m.base_result:
                out.append((f, 'result 0x%X' % r))
        return out
    cyc = sc['cycle']
    want = []
    for c in range(2):
        for f, r in sc['entries']:
            want.append((c * cyc + f, [('camera', True, r), ('collisions', True, r), ('area', True, r),
                                       ('push', True, None)], rec_boxes(r)))
    got = run(st, 2 * cyc)
    check('the update on the clone\'s kind 0x%X: the camera manager holds each scheduled record\'s camera range and '
          'blast zone after its switch (%s)' % (kind, ', '.join('frame %d: record %d' % tuple(e) for e in sc['entries'])),
          [(f, b) for f, _c, b in got], [(f, b) for f, _c, b in want])
    check('the update on the clone\'s kind 0x%X: the three lvd record calls then the push 0x%08X at the first frame '
          'and each scheduled frame, two cycles of %d frames (%s), the update\'s result the base update\'s' % (
              kind, PUSH, cyc, ', '.join('%d -> %d' % tuple(e) for e in sc['entries'])), got, want)
    st2, _ = make(kind)
    got2 = run(st2, 2 * cyc, 0.5)
    want2 = [(2 * f, c, b) for f, c, b in want if 2 * f < 2 * cyc]
    check('at half speed (f1 0.5) the switches at twice the frames', got2, want2)
    st3, _ = make(kind + 1)
    check('the Omega form\'s kind 0x%X: the same schedule' % (kind + 1), run(st3, cyc), want[:len(sc['entries'])])
    for k in (0x15, 0x7F, kind + 2 if kind + 2 not in {s['kind'] for s in stages} else 0xFE):
        stv, _ = make(k)
        check('kind 0x%X (not a clone with a schedule): no call, the update\'s result the base update\'s' % k,
              run(stv, 50), [])
    st4, _ = make(kind)
    got4 = run(st4, 5)
    check('a new match (the constructor again): the schedule from its first entry', got4, want[:1])
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


def _rows_off(m, lo):
    """fm_rows' offset in the part: the assembled part's label (the part is made again as the build made it)"""
    return _ROWS[0]


_ROWS = [0]


def _row_state(m, rows, kind):
    a = rows
    while m.w(a) != 0xFFFFFFFF:
        if m.w(a) == kind:
            return (m.fl(a + 16), m.w(a + 20))
        a += 24
    return None


if __name__ == '__main__':
    p = sys.argv[1]
    from sm4shclonetool import exe as X0
    from sm4shclonetool.rpx import Rpx as R0
    b0, r0 = X0.find_marker(R0(p))
    lay0 = X0.layout(b0, r0['registry'])
    a0 = SF.assemble(SF.rows(r0['registry']['stages']), lay0['stage_forms'][0])
    _ROWS[0] = a0.labels['fm_rows'] - lay0['stage_forms'][0]
    sys.exit(main())
