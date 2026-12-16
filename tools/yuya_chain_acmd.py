#!/usr/bin/env python3
"""Yuya's cancel chain (bug 1216 G9; fighters/yuya/README.md "The cancel chain"): a normal reached through the chain
(a tilt or a smash attack) has lower knockback. Yuya's MSC (yuya.c yy_chain_shift) sets the "chained" flag, VAR_20 =
yy_chain_kb() (0.6) on a chained normal, 0 otherwise; Highway Star's MSC (tico.c yy_chain_report) copies it into his
VAR_3. Each of those moves' game scripts tests it on its first frame and sets its knockback multiplier:

    Float_Var_Compare(Variable=VAR_20, Method=5, Value=0)     // > 0: chained
    True(Offset=7){ SET_FLOAT(Value=VAR_20, Variable=REACTION_MUL) }
    Else(Offset=5){ SET_FLOAT(Value=1, Variable=REACTION_MUL) }

REACTION_MUL (0x0F0003FB: power_mul v1, in Yuya's executable since the teams package) is the AttackModule's reaction
multiplier: the knockback of every hitbox that isn't set-knockback, base and growth alike (docs/acmd-extra-commands.md
"Power multipliers"); SET_FLOAT's Value takes a variable (acmd_vars v1). Nothing new in ACMD: Float_Var_Compare /
True / Else are the game's, SET_FLOAT the game's. A script can tune its own: write a number in place of VAR_20.
Yuya's MSC puts REACTION_MUL back to 1 on every status change (AttackModule 0x272E), Highway Star's on every new paired
motion, so no other move is touched.

  python3 tools/yuya_chain_acmd.py BODY_game.bin OUT_body_game.bin TICO_game.bin OUT_tico_game.bin

A script already edited is left as is. Body: Yuya's Stand-off tilts and smash attacks (his own hits); Highway Star:
his paired Stand-on tilts and smashes (tico motions 0x13 attacks3, 0x15 attacklw3, 0x17 attacks4, 0x1C attacklw4) and
his other tilt / smash scripts (no Stand-on move plays them now: kept the same for when one does).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmd  # noqa: E402

COMPARE = acmd.BY_NAME['float_var_compare']
TRUE = acmd.BY_NAME_SIZE[('true', 2)]
ELSE = acmd.BY_NAME_SIZE[('else', 2)]
SET_FLOAT = acmd.BY_NAME['set_float']
REACTION_MUL = 0x0F0003FB
BODY_VAR, TICO_VAR = 0x0F000314, 0x0F000303       # Yuya's VAR_20, Highway Star's VAR_3
SCRIPTS = ('attacks3', 'attackhi3', 'attacklw3', 'attacks4', 'attacks4hi', 'attacks4lw', 'attackhi4', 'attacklw4')


def var_word(v):
    """a variable in a float field (acmd_vars: its ID's bits)"""
    return struct.unpack('>f', struct.pack('>I', v))[0]


def prologue(var):
    yes = acmd.Command(SET_FLOAT, [var_word(var), REACTION_MUL])
    no = acmd.Command(SET_FLOAT, [1.0, REACTION_MUL])
    return [acmd.Command(COMPARE, [var, 5, 0.0]), acmd.Command(TRUE, [2 + yes.info['size'] + 2]), yes,
            acmd.Command(ELSE, [2 + no.info['size']]), no]


def has(script, var):
    return any(c.ident == COMPARE and c.params[0] == var for c in script)


def edit(path, out, var):
    f = acmd.ACMDFile.load(path)
    done = []
    for n in SCRIPTS:
        sc = f.scripts.get(acmd.crc(n))
        if sc is None or has(sc, var):
            continue
        sc[0:0] = prologue(var)
        done.append(n)
    f.save(out)
    return done


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)
    print('body:', ', '.join(edit(sys.argv[1], sys.argv[2], BODY_VAR)) or 'nothing new')
    print('tico:', ', '.join(edit(sys.argv[3], sys.argv[4], TICO_VAR)) or 'nothing new')


if __name__ == '__main__':
    main()
