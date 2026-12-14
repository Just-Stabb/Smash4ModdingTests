#!/usr/bin/env python3
"""Incineroar v8's rope article MSC (fighters/gaogaen/README.md "v8"): fighters/gaogaen/weapons/rope.c, compiled to
OUT/script/msc/rope/rope.mscsb.

  python3 tools/gaogaen_rope_msc.py [--compile FIGHTER_DIR]

The framework is Cementoss's articles' (tools/cementoss_articles_msc.py framework(): the moon article's, vanilla
moon.mscsb decompiled, one status that does nothing, the article run every frame by global14). The rope finds its
owner (the nearest Incineroar, kind 0x43, with a rope waiting in his VAR_24), takes its place (VAR_25 / 26), facing
(VAR_27: away from him) and number (VAR_29), and from then on follows his command (VAR_28) through Ultimate's
WEAPON_GAOGAEN_ROPE statuses (lua2cpp / main.bin: APPEAR plays d01specialsappear then WAIT, BEND d01specialsbend
then END_WAIT (wait), END the appear motion reversed, then it is removed). It is removed at once when its owner is gone
(KO, another fighter in his slot) or has asked for a newer rope (VAR_29 changed / a rope waiting again). Its point never
moves: no energy (the fireball base's cleared every frame), its place set every frame.

Rollback: everything it keeps is in its MSC globals (the game's own heap objects); it reads only the owner's shared
variables and the slot table (game state) and counts its own frames; nothing from the host.

The protocol (gaogaen.c "Alolan Whip v8: the ropes"): VAR_24 1 = a rope waiting (the rope sets it back to 0), VAR_25
/ 26 its point (world), VAR_27 its facing, VAR_28 the command (1 stand, 2 bend, 3 end), VAR_29 the rope's number.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cementoss_articles_msc as CAM  # noqa: E402
import gaogaen_rope as GR  # noqa: E402

OUT = os.path.join(ROOT, 'fighters', 'gaogaen', 'weapons', 'rope.c')

ROPE = r'''
// ===================================================================
// Incineroar's ropes (tools/gaogaen_rope_msc.py)
// ===================================================================
int rp_on;              // 1 once started (its owner and place known)
int rp_wait;            // frames waited for its owner's rope code
int rp_slot;            // its owner's player slot (0 - 7)
int rp_seq;             // its number (its owner's VAR_29 when it was made)
int rp_state;           // Ultimate's statuses: 1 APPEAR, 2 WAIT, 3 BEND, 4 END_WAIT, 5 END
int rp_t;               // frames into its motion
float rp_x;             // its point (world)
float rp_y;
float rp_lr;            // its facing (away from its owner)

int rp_slot_appear() { return %(appear)d; }
int rp_slot_wait() { return %(wait)d; }
int rp_slot_bend() { return %(bend)d; }
int rp_slot_end() { return %(end)d; }
int rp_appear_frames() { return %(appear_n)d; }
int rp_wait_frames() { return %(wait_n)d; }
int rp_bend_frames() { return %(bend_n)d; }
int rp_end_frames() { return %(end_n)d; }
int rp_wait_max() { return 30; }

float rp_shared(int k)
{
    return WorkModuleF(0, 0x0f000340 + 8 * rp_slot + k);
}

void rp_share(int k, float v)
{
    WorkModule(0, v + 0, 0x0f000340 + 8 * rp_slot + k);
}

float rp_slot_pos(int s, int n)
{
    return WorkModuleF(0, 0x0f000020 + 4 * s + n);
}

int rp_slot_kind(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 5);
}

int rp_slot_status(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 2);
}

// its owner: the nearest Incineroar (kind 0x43) with a rope waiting (VAR_24); -1 none
int rp_find_owner()
{
    int s;
    int best;
    float bd;
    float d;
    float dx;
    float dy;
    best = -1;
    bd = 0;
    s = 0;
    while (s < 8)
    {
        if (rp_slot_kind(s) == 0x43 && WorkModuleF(0, 0x0f000340 + 8 * s) > 0.5f)
        {
            dx = rp_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = rp_slot_pos(s, 1) - PostureModuleF(0x2);
            d = dx * dx + dy * dy;
            if (best < 0 || d < bd)
            {
                best = s;
                bd = d;
            }
        }
        s += 1;
    }
    return best;
}

int rp_take()
{
    rp_slot = rp_find_owner();
    if (rp_slot < 0)
    {
        return 0;
    }
    rp_x = rp_shared(1);
    rp_y = rp_shared(2);
    rp_lr = 1.0f;
    if (rp_shared(3) < 0)
    {
        rp_lr = -1.0f;
    }
    rp_seq = (int)(rp_shared(5) + 0.5f);
    rp_share(0, 0);
    return 1;
}

// no energy (the fireball's: speed, gravity cleared), its life count never running out (the fireball's base)
void rp_still()
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    WorkModule(0x7, 9999, 0x10000004);
}

void rp_place()
{
    PostureModule(0x3, rp_x, rp_y, 0);
}

// its model's +Z toward rp_lr (weapon models lie along +Z; the facing turns +Z to its side: cementoss cm_turn)
void rp_turn()
{
    PostureModule(0, rp_lr);
    PostureModule(0x2);
    PostureModule(0x2717, 0, 0, 0);
}

void rp_motion(int slot)
{
    MotionModule(0x1, slot, 0, 1.0f);
    rp_t = 0;
}

void rp_remove()
{
    VisibilityModule(0x2710, 0);
    BattleObject(0x9);
}

// its owner gone (KO / respawn, no longer an Incineroar), or a newer rope asked for (its number changed, or a rope
// waiting again: the old one makes room at once, the descriptor's max is 1)
int rp_owner_gone()
{
    int st;
    st = rp_slot_status(rp_slot);
    if (rp_slot_kind(rp_slot) != 0x43 || st == 0xb1 || st == 0xb2)
    {
        return 1;
    }
    if ((int)(rp_shared(5) + 0.5f) != rp_seq)
    {
        return 1;
    }
    return rp_shared(0) > 0.5f;
}

int rp_cmd()
{
    return (int)(rp_shared(4) + 0.5f);
}

void rp_frame()
{
    int c;
    rp_still();
    if (rp_on == 0)
    {
        if (rp_take() == 0)
        {
            VisibilityModule(0x2710, 0);
            rp_wait += 1;
            if (rp_wait > rp_wait_max())
            {
                rp_remove();
            }
            return;
        }
        rp_on = 1;
        rp_turn();
        rp_place();
        rp_state = 1;
        rp_motion(rp_slot_appear());
        VisibilityModule(0x2710, 1);
        return;
    }
    if (rp_owner_gone())
    {
        rp_remove();
        return;
    }
    rp_place();
    rp_t += 1;
    c = rp_cmd();
    if (c == 3 && rp_state != 5)
    {
        rp_state = 5;                       // END: the appear motion reversed (Ultimate's set_reverse)
        rp_motion(rp_slot_end());
        return;
    }
    if (c == 2 && (rp_state == 1 || rp_state == 2))
    {
        rp_state = 3;                       // BEND (the opponent meets the ropes)
        rp_motion(rp_slot_bend());
        return;
    }
    if (rp_state == 1 && rp_t >= rp_appear_frames() - 1)
    {
        rp_state = 2;                       // APPEAR -> WAIT at its motion's end
        rp_motion(rp_slot_wait());
    }
    else if (rp_state == 3 && rp_t >= rp_bend_frames() - 1)
    {
        rp_state = 4;                       // BEND -> END_WAIT (the wait motion) at its end
        rp_motion(rp_slot_wait());
    }
    else if ((rp_state == 2 || rp_state == 4) && rp_t >= rp_wait_frames() - 1)
    {
        rp_motion(rp_slot_wait());          // the wait loop
    }
    else if (rp_state == 5 && rp_t >= rp_end_frames() - 1)
    {
        rp_remove();                        // END: removed at its motion's end
    }
}
'''


def generate():
    frames = dict(zip(('appear_n', 'wait_n', 'bend_n', 'end_n'), GR.FRAMES))
    text = ('// Incineroar: his ropes (weapon kind 0x1AA, his article 1, a copy of Mario\'s fireball: tools/extra_kinds.json).'
            ' Generated by tools/gaogaen_rope_msc.py: edit it there.\n')
    head = CAM.framework(1).replace('cem_frame', 'rp_frame')
    return text + head + ROPE % dict(appear=GR.SLOT_APPEAR, wait=GR.SLOT_WAIT, bend=GR.SLOT_BEND, end=GR.SLOT_END,
                                     **frames)


def main():
    text = generate()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write(text)
    print(os.path.relpath(OUT, ROOT))
    if '--compile' in sys.argv:
        fdir = sys.argv[sys.argv.index('--compile') + 1]
        d = os.path.join(fdir, 'script', 'msc', 'rope')
        os.makedirs(d, exist_ok=True)
        out = os.path.join(d, 'rope.mscsb')
        subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                        os.path.join(HERE, 'mscinfo.xml'), OUT, '-o', out], check=True)
        print('%s: %d bytes' % (out, os.path.getsize(out)))


if __name__ == '__main__':
    main()
