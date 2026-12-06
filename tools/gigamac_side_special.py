#!/usr/bin/env python3
"""GigaMac v14: his side special = Little Mac's custom 2 (Grounding Blow, the user's version) scaled to him, as a command
grab (fighters/gigamac/README.md "GigaMac v14"). Writes his scripts, his body pack and his vl file:

  python3 tools/gigamac_side_special.py ACMD_DIR MAIN.pac VL.bin OUT_DIR

  ACMD_DIR: his animcmd/body folder as installed (game / effect / sound / expression .bin, motion.mtable)
  MAIN.pac: his motion/body/main.pac as installed (v8's)
  VL.bin:   his param/fighter/fighter_param_vl_gigamac.bin as installed (v3's)
  OUT_DIR:  game.bin, effect.bin, sound.bin, expression.bin, main.pac, fighter_param_vl_gigamac.bin

The side special's motion slots are the default ones (his MSC adds no custom offset there, v14 func_107):
  0x25D specialsjump / 0x265 specialairsjump: the jump, 0x269 specialairsblow: the punch, 0x26D specialsjumpend: the
  command throw (SpecialSJumpEnd is never entered in vanilla: its animation becomes his ThrowLw's, its scripts the
  throw's). 0x271 (the landing) is his own as before.
Sources (all here, so the build needs only his own files): the user's Little Mac game.bin / expression.bin (custom 2:
specialsjump_c2, specialairsjump_c2, specialairsblow_c2) and effect.bin (the "2" folder's), the user's vl row 1 of
group 14; his own ThrowLw scripts (the command throw's base). Changes:
  - hitbox / grab box sizes and offsets, effect offsets and sizes x K (1.2782: tools/gigamac_acmd.py's, the
    skeletons' hip heights);
  - speeds by Nintendo's own Giga Mac / Little Mac ratios of the default side special's (vl group 14 row 0: H ground
    2.0 / 2.0, H air 1.7 / 1.3, V ground 1.9 / 1.4, V air 1.8 / 1.3);
  - the startup doubled (the jump at half the custom's rate, its arc the same: the MSC slows its speeds by
    gm_ss_slow() 2 and gravity / friction by 4, and the jump scripts' Add_Momentum impulses are / 2 here); the motion
    rates are the MSC's (gm_ss_jump_rate 0.625, gm_ss_blow_rate 1.25: the custom's Set_Frame_Duration 0.8 dropped);
  - the punch's hitboxes -> grab boxes (TargetStatus 0x3F, both situations), same bones / frames;
  - sounds: Little Mac's bank (0x763....) isn't loaded for him: his own side special's (0x82B0001 / 0x82B0002, his
    voice 0x803A0001); the throw: his ThrowLw's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import omo  # noqa: E402
import s4param  # noqa: E402

K = 1.2782                       # hitbox / effect scale (tools/gigamac_acmd.py)
RH_G, RH_A = 2.0 / 2.0, 1.7 / 1.3   # H speed ratios (Giga Mac's vl row 0 / Little Mac's)
RV_G, RV_A = 1.9 / 1.4, 1.8 / 1.3   # V
SLOW = 2.0                       # the startup's slow-down (gigamac.c gm_ss_slow())
JUMP_G, JUMP_A, BLOW, THROW, THROWLW = 0x25D, 0x265, 0x269, 0x26D, 0x7B
INTANG = (3, 0x10, 0x16, 4, 8, 5, 9)   # the custom's intangible bones (its frames 5 - 15)

# the throw: his ThrowLw's frames, its spike
THROW_DMG, THROW_ANGLE, THROW_KBG, THROW_BKB = 20.0, 280, 95, 50
THROW_RELEASE = 17               # ThrowLw's Throw_Applier frame (motion frames; x 1 / 0.8 in game frames)
QUAKE_KIND = 6                   # XL (Arceus's): one-shot (kinds 3 - 7); his ThrowLw's is 5 (L)
GUARD_END = 12                   # the grab boxes go (gigamac.c gm_ss_guard_end())

# the user's vl row 1 of group 14 (Little Mac's custom 2): H ground, H air, V ground, V air, ?, ?, landing check
# delay (0x16000006), punch input frame (0x16000007, motion frames), friction, ?, 0x1600000A, landing lag
USER_ROW = [1.2, 1.2, 2.8, 3.2, 0.03, 1.5, 0, 16, 0.015, 1.4, 20, 8]
ROW = [round(USER_ROW[0] * RH_G, 4), round(USER_ROW[1] * RH_A, 4), round(USER_ROW[2] * RV_G, 4),
       round(USER_ROW[3] * RV_A, 4)] + USER_ROW[4:]


def r(v):
    return round(v, 3)


def scripts():
    """{(kind, slot): text}"""
    out = {}
    g = ['FRAME(Frames=5)'] + ['Set_Bone_Intangibility(Bone=%d, Mode=2)' % b for b in INTANG]
    g += ['FRAME(Frames=15)'] + ['Set_Bone_Intangibility(Bone=%d, Mode=0)' % b for b in INTANG]
    for f, v in ((20, -0.7), (23, -0.7), (26, -0.7), (28, -1.0)):
        g += ['FRAME(Frames=%d)' % f, 'Add_Momentum(Horizontal=0, Vertical=%r)' % r(v * RV_G / SLOW)]
    out[('game', JUMP_G)] = g
    a = []
    for f, v in ((18, -0.8), (24, -0.5)):
        a += ['FRAME(Frames=%d)' % f, 'Add_Momentum(Horizontal=0, Vertical=%r)' % r(v * RV_A / SLOW)]
    out[('game', JUMP_A)] = a
    gb = 'TargetStatus=0x3F, SituationMask=3'
    out[('game', BLOW)] = [
        'Add/Set_Momentum(Horizontal=%r, Vertical=%r, Mode=1)' % (r(1.0 * RH_A), r(-5.4 * RV_A)),
        'Allow/Disallow_Ledgegrab(State=2)',
        'FRAME(Frames=1)',
        'Grab_Collision(ID=0, Bone=0x10, Size=%r, X=%r, Y=0, Z=0, %s)' % (r(5 * K), r(3 * K), gb),
        'FRAME(Frames=2)',
        'Grab_Collision(ID=1, Bone=0xF, Size=%r, X=0, Y=0, Z=0, %s)' % (r(3 * K), gb),
        'Grab_Collision(ID=2, Bone=0, Size=%r, X=0, Y=%r, Z=%r, %s)' % (r(3.5 * K), r(4.5 * K), r(5 * K), gb),
        'FRAME(Frames=%d)' % GUARD_END,
        'Remove_All_Grab_Collisions()',
        'ENABLE_CANCEL()',
        'ON_FLAG(Variable=0x2100000D)',
        'STRANS_GROUP_ON(STransGroup=0x1F000008)']
    out[('effect', JUMP_G)] = [
        'Graphic_Effect3(Graphic=0x1000028, Bone=0, X=0, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=%r, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=1)' % r(1.3 * K),
        'External_Graphic(Graphic=0x3290009, Bone=0x11, X=0, Y=0, Z=0, XRot=0, YRot=90, ZRot=0, Size=%r, '
        'Terminate=1)' % r(0.5 * K)]
    out[('effect', JUMP_A)] = [
        'Graphic_Effect2(Graphic=0x100000C, Bone=0, X=0, Y=0, Z=%r, XRot=0, YRot=0, ZRot=0, Size=%r, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=1)' % (r(2 * K), r(0.8 * K)),
        'External_Graphic(Graphic=0x3290009, Bone=0x11, X=0, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=%r, '
        'Terminate=1)' % r(0.5 * K)]
    out[('effect', BLOW)] = [
        'External_Graphic(Graphic=0x3290009, Bone=0x11, X=%r, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=%r, '
        'Terminate=1)' % (r(0.5 * K), r(1.2 * K)),
        'External_Graphic(Graphic=0x3290011, Bone=0, X=0, Y=%r, Z=%r, XRot=90, YRot=0, ZRot=0, Size=%r, '
        'Terminate=0)' % (r(20 * K), r(7 * K), r(1.2 * K)),
        'FRAME(Frames=12)',
        'Terminate_Graphic_Effect(Graphic=0x3290009, KillParticles=0, KillImmediately=0)']
    jump_snd = ['FRAME(Frames=1)', 'Sound_Effect(SFX=0x82B0001)', 'Low_Voice_Clip(Sequence=0x803A0001)']
    out[('sound', JUMP_G)] = jump_snd
    out[('sound', JUMP_A)] = jump_snd
    out[('sound', BLOW)] = ['FRAME(Frames=1)', 'Sound_Effect(SFX=0x82B0002)']
    out[('expression', JUMP_G)] = ['FRAME(Frames=2)', 'Rumble(Kind=0x11, StartFrame=0)']
    out[('expression', JUMP_A)] = ['JUMP(Hash=0x%08X)' % acmd.crc('specialsjump')]
    out[('expression', BLOW)] = ['Rumble(Kind=0x12, StartFrame=0)']
    return out


def throw_scripts(gm):
    """the command throw (slot 0x26D) from his ThrowLw's scripts: {(kind, slot): [Command]}"""
    out = {}
    lw = {k: [acmd.Command(c.ident, c.params) for c in gm[k].script(MT[THROWLW])] for k in gm}
    game = [cmd('Remove_All_Grab_Collisions()')]
    seen = set()
    for c in lw['game']:
        if c.name == 'Throw_Specifier' and c.params[0] == 0:
            p = dict(zip(c.info['syntax'], c.params))
            p.update(Damage=THROW_DMG, Angle=THROW_ANGLE, KBG=THROW_KBG, BKB=THROW_BKB, WBKB=0, SFXLevel=2,
                     SFXType=1)
            c = acmd.Command(c.ident, [p[n] for n in c.info['syntax']])
        if c.name in ('Special_Hitbox', 'Remove_All_Hitboxes') or (c.name == 'FRAME' and c.params[0] == 15):
            continue             # ThrowLw's frame-15 hit on bystanders: not part of this throw (its damage is the spike's)
        if c.name == 'Throw_Applier':
            seen.add('applier')
        game.append(c)
    assert 'applier' in seen
    frames = [c.params[0] for c in lw['game'] if c.name == 'FRAME']
    assert THROW_RELEASE in frames, frames
    out['game'] = game
    # ThrowLw's expression with its quake (L, frame 15) moved to the release and made XL, its rumble with it
    ex = []
    for c in lw['expression']:
        if c.name in ('QUAKE', 'Rumble'):
            continue
        if c.name == 'FRAME' and c.params[0] > THROW_RELEASE and not any(x.name == 'QUAKE' for x in ex):
            ex += [cmd('FRAME(Frames=%d)' % THROW_RELEASE), cmd('QUAKE(Kind=%d)' % QUAKE_KIND),
                   cmd('Rumble(Kind=0x12, StartFrame=0)')]
        if c.name == 'FRAME' and c.params[0] == 15:
            continue
        ex.append(c)
    assert any(x.name == 'QUAKE' for x in ex)
    out['expression'] = ex
    out['effect'] = lw['effect']
    out['sound'] = lw['sound']
    return out


ARG = re.compile(r'\s*([A-Za-z0-9_/]+)=([^,]+)\s*')


def cmd(text):
    m = re.match(r'([A-Za-z0-9_/]+)\((.*)\)$', text.strip())
    name, body = m.group(1), m.group(2)
    ident = acmd.BY_NAME[name.lower()]
    info = acmd.INFO[ident]
    vals = {}
    for part in [p for p in body.split(',') if p.strip()]:
        k, v = ARG.match(part).groups()
        vals[k] = v.strip()
    assert set(vals) == set(info['syntax']), (name, sorted(vals), info['syntax'])
    params = []
    for i, n in enumerate(info['syntax']):
        v = vals[n]
        if info['format'][i] == 1:
            params.append(float(int(v, 16)) if v.startswith('0x') else float(v))
        else:
            params.append(int(v, 0) if not re.match(r'^-?\d+\.\d*$', v) else int(float(v)))
    return acmd.Command(ident, params)


MT = None


def build(acmd_dir, pac, vl, out_dir):
    global MT
    import struct
    d = open(os.path.join(acmd_dir, 'motion.mtable'), 'rb').read()
    MT = struct.unpack('>%dI' % (len(d) // 4), d)
    gm = {k: acmd.ACMDFile.load(os.path.join(acmd_dir, k + '.bin')) for k in ('game', 'effect', 'sound', 'expression')}
    for (kind, slot), lines in scripts().items():
        gm[kind].scripts[MT[slot]] = [cmd(t) for t in lines] + [acmd.Command(acmd.END)]
    for kind, cmds in throw_scripts(gm).items():
        if cmds and cmds[-1].ident != acmd.END:
            cmds.append(acmd.Command(acmd.END))
        gm[kind].scripts[MT[THROW]] = cmds
    os.makedirs(out_dir, exist_ok=True)
    for k, f in gm.items():
        f.save(os.path.join(out_dir, k + '.bin'))
    # the body pack: SpecialSJumpEnd's animation = ThrowLw's
    entries = omo.pac_read(pac)
    names = [n for n, _d in entries]
    lw = dict(entries)['FitLittlemacBodyMainE01ThrowLw.omo']
    end = 'FitLittlemacBodyMainD01SpecialSJumpEnd.omo'
    assert end in names
    omo.pac_write(os.path.join(out_dir, 'main.pac'), [(n, lw if n == end else dd) for n, dd in entries])
    # the vl: group 14's four rows = Little Mac's custom 2 scaled
    items = s4param.parse(open(vl, 'rb').read())
    g = items[13]
    assert g[0] == 'group' and len(g[2]) == 4 and len(g[2][0]) == len(ROW)
    types = [t for t, _v in g[2][0]]
    g[2] = [[(t, float(v) if t == 7 else int(v)) for t, v in zip(types, ROW)] for _i in range(4)]
    open(os.path.join(out_dir, 'fighter_param_vl_gigamac.bin'), 'wb').write(s4param.build(items))
    return gm


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    gm = build(*sys.argv[1:])
    for kind in ('game', 'effect', 'sound', 'expression'):
        for slot in (JUMP_G, JUMP_A, BLOW, THROW):
            print('== %s 0x%X' % (kind, slot))
            print(acmd.fmt_script(gm[kind].script(MT[slot])))
    print('vl group 14 rows 0-3:', ROW)


if __name__ == '__main__':
    main()
