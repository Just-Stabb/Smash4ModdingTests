#!/usr/bin/env python3
"""Help for the new ACMD commands (tools/acmd_ext_cave.py) in Sm4shCommand's command list (View > Commands).

Data only: acmd_ext_cave.py --labels puts GROUP, HELP and EXAMPLES into tools/Sm4shCommand/param_labels.json
("_group", "_help", "_example"); make_events_cfg.py writes them to Events.cfg as the command's
"Category: New Commands / GROUP", its "Help:" lines and its "Example:" lines, and GROUP_HELP as "Group:" blocks
(the text shown when a group is picked in the list).

Help lines: "## text" is a heading, "" an empty line, anything else a paragraph / list line. Example lines are
script text that compiles in Sm4shCommand as written ("//" lines are comments, "" separates examples). Keep both
accurate to acmd_ext_cave.py and docs/acmd-extra-commands.md / docs/position-variables.md.
"""

NEW_GROUP = 'New Commands'

# subgroup of each new command (the command list shows them under "New Commands", in SUBGROUPS' order)
SUBGROUPS = ['Hitboxes & hits', 'Fighter state', 'Inputs', 'Position & rotation', 'Animation', 'Targets & tracking',
             'Threads', 'Time & stage', 'Variables']
GROUP = {}
for _g, _names in (
        ('Hitboxes & hits', ['Extra_Special_Hitbox', 'Extra_Extended_Special_Hitbox', 'Hit_Check', 'Hit_Get',
                             'Hit_Reset', 'Hit_Log_Clear']),
        ('Fighter state', ['Status_Get', 'Status_Set', 'Status_Set_Hold', 'Hitstun_Get', 'Hitstun_Set', 'Hitstop_Set', 'Damage_Get',
                           'Damage_Set', 'Body_State_Set', 'Armor_Set', 'Item_State_Set', 'Stage_Collision_Set',
                           'Leave_Ground_Cancel', 'Gravity_Set']),
        ('Inputs', ['Input_Compare', 'Input_Get', 'Input_Set', 'Buffer_Clear', 'Buffer_Set']),
        ('Position & rotation', ['Position_Get', 'Position_Set', 'Position_Place', 'Position_Offset_Get', 'Rotation_Get',
                                 'Rotation_Set', 'Joint_Position_Get', 'Line_Test']),
        ('Animation', ['Motion_Get', 'Motion_Set', 'Animation_Rate_Set']),
        ('Targets & tracking', ['Track_Target', 'Last_Hit_Get', 'Target_Slot_Get']),
        ('Threads', ['Thread_Start', 'Thread_Stop', 'Effect_Loop']),
        ('Time & stage', ['Time_Scale', 'Target_Time_Scale', 'Stage_Freeze', 'World_Stop']),
        ('Variables', ['New_Var'])):
    for _n in _names:
        GROUP[_n] = _g

# --- shared text ---------------------------------------------------------------------------------------------------
NEEDS = ('Needs the patched cross_f.rpx (tools/acmd_ext_cave.py, part of the standard build). Without it a script '
         'that uses this command won\'t load properly: ship the executable with any script that uses it.')
TARGETS = [
    '## Target',
    '- 0: this object: the fighter, or the article (projectile) whose script it is.',
    '- 1: the nearest opponent (by X/Y distance; teams aren\'t considered).',
    '- 2: the last fighter this one hit (its current attack\'s newest hit; once the attack is over, a fighter whose '
    'last attacker is this one).',
    '- 3-10: player slots 1-8 (Target = 2 + slot: player 1 is 3, player 2 is 4, ...).',
    '- 11: the last fighter that hit this one (the game\'s own record, its projectiles included).',
    '- 12: the fighter this attack hit (new in exe_v46k): the current attack\'s newest hit only, with NO fallback: '
    'before the attack hits and once it is over, it is nobody (the command does nothing, reads give 0). Target 2 '
    'goes on meaning someone after the attack (the fighter whose last attacker is this one, which the game keeps for '
    'KO credit and can\'t be cleared); use 12 when acting on a fighter this attack didn\'t hit would be wrong.',
    'Targets 1, 2, 11 and 12 are worked out from a fighter\'s own script; from an article\'s script they find nobody. '
    'A target that isn\'t there (empty slot, nobody hit yet): the command does nothing and reads give 0.',
    'Changed in exe_v46k: Target 12 works in every command that takes a Target (the input commands too) and has its '
    'own variables, ATKHIT_... (0x0F0002C8-0x0F0002FF; docs/position-variables.md). Targets 0-11 are unchanged.',
]
VARS = [
    '## Where the value goes',
    'Variable is any float variable. The usual choice is this object\'s own VAR_0-VAR_31 (0x0F000300-0x0F00031F): '
    'every object (fighter or article) has its own, they start at 0 and keep their value until the object is set up '
    'again (a fighter\'s KO, a projectile\'s next shot). Test them with Float_Var_Compare, set them with SET_FLOAT. '
    'Floats only: SET_INT and Int_Var_Compare don\'t work on them, and ADD_FLOAT does nothing in this game (to add, '
    'SUB_FLOAT_2 a variable holding the negative step).',
]
METHODS = ('Method is Float_Var_Compare\'s: 0 ==, 1 !=, 2 <=, 3 >=, 4 <, 5 > (read as "input Method Value").')
NOT_VIEWER = 'The Hitbox Viewer doesn\'t simulate this command (it only acts in game).'


def _hitbox(cmd='Hitbox', **kw):
    """a hitbox line with every parameter named (kw overrides the defaults; '/' names as Ground_Air)"""
    keys = ['ID', 'Part', 'Bone', 'Damage', 'Angle', 'KBG', 'FKB', 'BKB', 'Size', 'X', 'Y', 'Z', 'Effect', 'Trip',
            'Hitlag', 'SDI', 'Clang', 'Rebound', 'ShieldDamage', 'SFXLevel', 'SFXType', 'Ground/Air', 'Direct/Indirect',
            'Type']
    special = ['HitBits', 'Unk41', 'CollisionPart', 'NoScale', 'Shieldable', 'Reflectable', 'Absorbable', 'Rehit',
               'IgnoreInvuln', 'HitAllStates', 'FacingRestrict', 'NoGrabRelease', 'TeamDamage', 'DisableHitlag',
               'NoGFX', 'Flinchless']
    extras = ['HitstunMul', 'HitstopMul', 'HitstopFrames', 'SelfHitstopMul', 'SelfHitstopFrames', 'DIMul']
    if cmd == 'Hitbox':
        pass
    elif cmd in ('Special_Hitbox', 'Extra_Special_Hitbox'):
        keys += special + ['Shape']
    elif cmd in ('Extended_Special_Hitbox', 'Extra_Extended_Special_Hitbox'):
        keys += special + ['X2', 'Y2', 'Z2']
    if cmd.startswith('Extra_'):
        keys += extras
        if 'KBMin' in kw or 'KBMax' in kw:     # the knockback limits after the extras (exe_v46z_ui13 / gkb24)
            keys += ['KBMin', 'KBMax']
    d = dict(ID=0, Part=0, Bone=0, Damage=12, Angle=361, KBG=100, FKB=0, BKB=40, Size=5, X=0, Y=8, Z=6, Effect=0,
             Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=2, SFXType=1, Ground_Air=3,
             Direct_Indirect=1, Type=1, HitBits='0x3F', Unk41=0, CollisionPart='0xF', NoScale=0, Shieldable=1,
             Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, NoGrabRelease=0,
             TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, Shape=0, X2=0, Y2=8, Z2=14, HitstunMul=0,
             HitstopMul=0, HitstopFrames=0, SelfHitstopMul=0, SelfHitstopFrames=0, DIMul=0, KBMin=0, KBMax=0)
    d.update(kw)
    return '%s(%s)' % (cmd, ', '.join('%s=%s' % (k, d[k.replace('/', '_')]) for k in keys))


# --- the groups' own help (shown when a group is picked) ----------------------------------------------------------
# the team variables (tools/team_vars_cave.py, exe_chain.py step team_vars): the group text and Float_Var_Compare's
_TEAM_VARS_HELP = [
    '## Team variables (exe step team_vars)',
    'Read-only floats: the team of a fighter (tools/team_vars_cave.py; Float_Var_Compare, SUB_FLOAT_2 and SET_FLOAT '
    'are unchanged, they just accept these IDs). TEAM_OF + target, the targets of the other position variables: '
    'SELF_TEAM (0x0F000510), OPP_TEAM (511: the nearest other fighter, whatever its team), LASTHIT_TEAM (512), '
    'SLOT1_TEAM - SLOT8_TEAM (513 - 51A: the fighter in player slot 1 - 8), ATKHIT_TEAM (51C: the fighter this '
    'attack hit, target 12). The value is the fighter\'s TeamModule team id (the word TEAM 0x0F000334 reads for an '
    'object itself): in a team battle teammates read the same number (red 0, blue 1, green 2), in free-for-all every '
    'fighter\'s differs, so two fighters are teammates when their numbers are equal. -1 when there is no fighter '
    'there: an empty slot, a player out of the match, no opponent, nobody hit. A KO\'d fighter still in the match '
    '(respawning) keeps its team. An article\'s (projectile\'s) scripts read the SLOTn ones; its SELF / OPP / LASTHIT '
    '/ ATKHIT read -1 (TEAM is its own team, its owner\'s). Writes are ignored. An executable without the step '
    'reads something else for these IDs: ship the executable with a script that uses them.',
    'Float_Var_Compare compares a variable with a number, so to compare two teams, take one from the other into a '
    'VAR (SUB_FLOAT_2 subtracts its SourceVariable) and compare that with 0. Example, the nearest opponent pulled '
    '12 in front of this fighter only when it isn\'t a teammate:',
    '  SET_FLOAT(Value=0, Variable=VAR_0)',
    '  SUB_FLOAT_2(Variable=VAR_0, SourceVariable=SELF_TEAM)',
    '  SET_FLOAT(Value=0, Variable=VAR_1)',
    '  SUB_FLOAT_2(Variable=VAR_1, SourceVariable=OPP_TEAM)',
    '  SUB_FLOAT_2(Variable=VAR_0, SourceVariable=VAR_1)',
    '  Float_Var_Compare(Variable=VAR_0, Method=1, Value=0)',
    '  True(Offset=0){',
    '    SET_FLOAT(Value=12, Variable=POS_OPP_OFFSET_X)',
    '  }',
    'VAR_0 = OPP_TEAM - SELF_TEAM: 0 for a teammate. MSC reads them as any position variable: '
    '(int)WorkModuleF(0, 0x0F000513 + slot) is slot (0 - 7)\'s team (Yuya\'s Highway Star skips Yuya\'s teammates so).',
]

GROUP_HELP = {
    NEW_GROUP: [
        'Commands this mod adds to ACMD. They work in game, effect, sound and expression scripts, in fighters\' and '
        'articles\' (projectiles\') scripts alike, and Sm4shCommand, tools/acmd.py and the Hitbox Viewer know them. '
        'Vanilla commands stay in their usual groups; everything new is here.',
        '',
        '## Requirement',
        'They need the patched cross_f.rpx (tools/acmd_ext_cave.py, part of the standard build). Without it a script '
        'that uses any of them won\'t load properly: ship the executable with any script that uses them.',
        '',
        '## Groups',
        '- Hitboxes & hits: hitboxes with hitstun / hitstop / DI extras, checking what an attack connected with, '
        'clearing the "has hit" flag and the hit records.',
        '- Fighter state: read or change any fighter\'s status, hitstun, hitstop, damage, intangibility, armor, '
        'item states and stage collision; let a grounded move go on in the air (Leave_Ground_Cancel); change its '
        'gravity and fall speed for a move (Gravity_Set).',
        '- Inputs: read, test or force a fighter\'s buttons and sticks.',
        '- Position & rotation: read or move a fighter / article, rotate it, read a joint\'s position.',
        '- Animation: which animation plays, its frame and rate; play another one; the fighter\'s overall speed.',
        '- Targets & tracking: homing (Track_Target), who was hit last / hit this one last, player slots.',
        '- Threads: a block that keeps running on its own after the animation ends or changes.',
        '- Time & stage (exe_v46n): slow down or speed up the whole match (Time_Scale), slow down one fighter '
        '(Target_Time_Scale), freeze the stage (Stage_Freeze).',
        '- Variables: New_Var declares your own named variables (int or float, a starting value), usable in every '
        'variable parameter.',
        '',
    ] + TARGETS + [
        '',
        '## Conditions',
        'Hit_Check and Input_Compare work like Float_Var_Compare: the True(...){ } block right after them runs when '
        'the test passes, an Else(...){ } after that block when it fails. Sm4shCommand works out the blocks\' Offset '
        'from the braces when the script compiles (write Offset=0).',
        METHODS,
        '',
    ] + VARS + [
        'Also per object: TIMER_0-TIMER_15 (0x0F000320-0x0F00032F: set frames, they count down by 1 every frame the '
        'object moves, not in hitlag, and stop at 0), KINETIC_TYPE (0x0F000330), TRACK_FRAMES (0x0F000331), SPEED_X / '
        'SPEED_Y (read only), GRAVITY / MAX_FALL (0x0F000337 / 338: a fighter\'s gravity and max fall speed in effect, '
        'Gravity_Set\'s included; read only), STICK_ANGLE / STICK_ANGLE_RAW / STICK_LEN and the C-stick\'s '
        '(0x0F0003C0-3C5: the stick\'s angle along the facing / on screen, in degrees, and how far it is pushed), '
        'ROT_X / ROT_Y / ROT_Z (0x0F0003C6-3C8: the rotation in degrees; read only; exe_v43), SLOT_FACE (0x0F0003CE, '
        'write +n / -n: the fighter in player slot n faces right / left; Giga Mac v23\'s executable: Rotation_Set\'s '
        'help), PLAYER_KEEP (0x0F0003CF, a float per player kept through KOs and form changes; Lucario\'s aura '
        'executable: New_Var\'s help). SLOT1_SHARED_0-SLOT8_SHARED_7 are VAR_24-VAR_31 of the fighter in that player slot, '
        'so another object can leave values there for it.',
        'More, with your own names: New_Var(Name=charge, Type=int, Initial=0) gives up to 64 more per object (Variables '
        'group), and those work with SET_INT / ADD_INT / INC_INT / Int_Var_Compare too.',
        '',
        '## Costume variables (exe_v46s)',
        'Read-only floats a fighter\'s scripts test with Float_Var_Compare (new in exe_v46s, tools/costume_group_cave.py; '
        'Float_Var_Compare itself is unchanged, it just accepts these IDs): COSTUME (0x0F000500: the fighter\'s costume '
        'as its player loaded it, 0 for c00 ... 7 for c07, Little Mac up to 15), COSTUME_PARITY (0x0F000501: 1 for '
        'c01 / c03 / c05 / c07, 0 for the even ones: Ultimate\'s FIGHTER_INSTANCE_WORK_ID_INT_COLOR % 2) and '
        'MOTION_GROUP (0x0F000502: 1 when the fighter plays its second motion set, motion/body2/: Bayonetta 2\'s '
        'costumes, a new kind\'s extra_kinds.json motion_group2 costumes such as Byleth\'s female c01 / c03 / c05 / '
        'c07). In an article\'s (projectile\'s) script, or anything that isn\'t a fighter, they read 0; writes are '
        'ignored; an executable older than exe_v46s reads 0 (the even / first branch). The tool that ports Ultimate '
        'scripts (tools/ultimate_acmd.py) turns Ultimate\'s costume tests into them. Example, a flash only the female '
        'Byleth plays on frame 10 of a taunt and the male on frame 19:',
        '  FRAME(Frames=10)',
        '  Float_Var_Compare(Variable=COSTUME_PARITY, Method=0, Value=1)',
        '  True(Offset=0){',
        '    Graphic_Effect2(Graphic=0x3470087, Bone=0x3E9, X=14.5, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=0.3, '
        'RandomX=0, RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=1)',
        '  }',
        '  FRAME(Frames=19)',
        '  Float_Var_Compare(Variable=COSTUME_PARITY, Method=0, Value=0)',
        '  True(Offset=0){',
        '    Graphic_Effect2(Graphic=0x3470087, Bone=0x3E9, X=14.5, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=0.3, '
        'RandomX=0, RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=1)',
        '  }',
        'A per-costume value: Float_Var_Compare(Variable=COSTUME, Method=0, Value=3) is true for c03 only; '
        'Float_Var_Compare(Variable=COSTUME, Method=3, Value=4) for c04 and up.',
        '',
    ] + _TEAM_VARS_HELP + [
        '',
        '## More',
        'ACMD-new-commands.md next to Sm4shCommand.exe (the repository\'s docs/acmd-extra-commands.md) has the '
        'details; docs/position-variables.md the variables these commands are built on.',
    ],
    NEW_GROUP + ' / Hitboxes & hits': [
        'Extra_Special_Hitbox / Extra_Extended_Special_Hitbox make the vanilla Special hitboxes with six extras '
        '(hitstun / hitstop / DI); their Damage, Angle, KBG, FKB, BKB and Size can be variables (exe_v43: '
        'Angle=STICK_ANGLE, Damage=VAR_0, |FOLLOW to follow them every frame). Hit_Check / Hit_Get tell what an attack connected with (a hurtbox, a shield, ...). '
        'Hit_Reset clears the "has hit" flag (SELF_HIT); Hit_Log_Clear the record of who a hitbox Part has hit, so '
        'the same hitboxes can hit again. Hitbox_Hold (exe_v46y_hold) makes a hitbox\'s hits keep the victim in place '
        '(no knockback travel: rapid jabs, drills). Hitbox_KB_Limit (exe_v46z_ui13 / gkb24) gives any hitbox a '
        'knockback minimum and cap; the Extra commands take the same two values (KBMin, KBMax) at their end.',
    ],
    NEW_GROUP + ' / Fighter state': [
        'Read or change a fighter\'s status, hitstun, hitstop, damage, intangibility / invincibility, armor, item '
        'states and stage collision, on any target (self, the nearest opponent, the last fighter hit, a player slot, '
        'the last attacker). Each is the matching position variable\'s own code (docs/position-variables.md) with '
        'parameters instead of a variable ID. They act on fighters: on an article (Target 0 in a projectile\'s '
        'script) they do nothing. Leave_Ground_Cancel decides whether this fighter\'s grounded move ends when it '
        'leaves the ground; Gravity_Set changes this fighter\'s gravity and max fall speed for the move.',
    ],
    NEW_GROUP + ' / Inputs': [
        'A fighter\'s controller: test an input (Input_Compare, then True / Else), copy it into a variable '
        '(Input_Get), or force it as if the controller did it (Input_Set). Targets 0-10 and 12 (exe_v46k: the fighter '
        'this attack hit); not 11.',
        'Buffer_Clear / Buffer_Set (exe_v46l) work on the input buffer instead: what the game keeps of presses for 10 '
        'frames so a move comes out as soon as the fighter can act. Clear it (all, or attacks / specials / jump / ...), '
        'or put an input in it as if pressed. Every target (11 included).',
    ],
    NEW_GROUP + ' / Position & rotation': [
        'Where a fighter or article is, which way it faces, its rotation, and a joint\'s place, read into variables '
        'or set. They run the same PostureModule ops MSC does, so articles work too.',
        'Position_Place and Position_Offset_Get (exe_v46k) do what the position variables (POS_..., ..._OFFSET_X, '
        'docs/position-variables.md) do, as commands, for every target: put a fighter in front of / above this one, at '
        'a stage point, move it, put this fighter next to it, some axes only, once or held every frame (through the '
        'stage if wanted); read where it is, how far in front / above / behind, or the distance. The variables still '
        'work as before.',
    ],
    NEW_GROUP + ' / Animation': [
        'Which animation (motion) a fighter or article plays, its frame and rate; play another one or jump within '
        'the current one; speed up / slow down everything a fighter does.',
    ],
    NEW_GROUP + ' / Targets & tracking': [
        'Track_Target makes a fighter or projectile home in on the nearest fighter. Last_Hit_Get and '
        'Target_Slot_Get give player slots (1-8) of the last fighter hit, the last attacker, the fighter this attack '
        'hit (exe_v46k: Which 2 / Target 12, nobody once the attack is over) or any target.',
    ],
    NEW_GROUP + ' / Threads': [
        'Thread_Start(ID, Flags){ ... } runs its block on its own, frame by frame, while the script goes on; it '
        'keeps going after the animation ends or changes. Thread_Stop(ID) ends it. Effect_Loop(ID, Mode) (exe_v46z_ui12) '
        'makes a thread re-run its block each time it ends until the move\'s effects end: looped sword trails and '
        'glows (Mode 2 holds one trail unbroken).',
    ],
    NEW_GROUP + ' / Variables': [
        'New_Var(Name=..., Type=int / float, Initial=..., Scope=object / move) declares a variable with your own name. '
        'The name then works in every variable parameter of every open script: SET_FLOAT / SET_INT / ADD_INT / INC_INT, '
        'Float_Var_Compare / Int_Var_Compare, SUB_FLOAT_2, the new commands\' Variable=... (Hit_Get, Position_Get, '
        'Input_Get, ...). 64 per object (fighter or article), besides VAR_0-VAR_31 and TIMER_0-TIMER_15, which work '
        'as before.',
    ],
}

# --- each command's help (after its description and parameters in View > Commands) ---------------------------------
_EXTRA_RULES = [
    '## The six extras',
    '- HitstunMul (float): multiplies the hitstun this hit gives (the game\'s knockback x 0.4). A negative value adds '
    'that many frames instead: -2 = 2 frames more (Ultimate\'s set_add_reaction_frame).',
    '- HitstopMul (float): multiplies the opponent\'s hitstop (hitlag), on top of the hitbox\'s own Hitlag parameter.',
    '- HitstopFrames (int): the opponent\'s hitstop in frames, replacing the computed one (HitstopMul is then '
    'ignored).',
    '- SelfHitstopMul (float): multiplies the attacker\'s own hitstop from this hit.',
    '- SelfHitstopFrames (int): the attacker\'s own hitstop in frames, replacing the computed one.',
    '- DIMul (float): multiplies how far DI can turn this hit\'s launch angle (0.5 half, 2 double).',
    '',
    '## Rules',
    '- A multiplier of 0 or less means x1 (unchanged), so all six at 0 make exactly the plain command\'s hitbox.',
    '- Frames 0 means "computed"; above 0 replaces it. Frame values aren\'t capped at 30 like the computed hitstop.',
    '- No DI at all: DIMul=0.001 (a tiny value; 0 would mean x1). No hitstop at all: the hitbox\'s DisableHitlag=1 '
    '(HitstopFrames=0 means computed, not none).',
    '- The extras stack with everything else: LASTHIT_HITSTUN_MUL (0x0F000052), Set_Frame_Duration slowdowns, '
    'Strike Kirby\'s hitstop, ... Hitstop frame values are applied after the game\'s slowdown rate, so they are exact.',
    '',
    '## Gotchas',
    '- Each Extra command takes its own extras record, so re-issuing the same ID every frame (a multi-hit, a moving '
    'hitbox) keeps each hit\'s own extras.',
    '- How long the extras last (changed in exe_v46z_ui11, and gkb22 / gkb22_cem16 / gkb22_cem18 built on it): as '
    'long as the hitbox stays out, however long that is and whatever else runs meanwhile. A hitbox put out once and '
    'left out (a long active window, a lingering trap, a beam, a held drill) hits with its extras on its last frame '
    'as on its first. The records are shared by every fighter and article in the match (128 of them); one a hitbox '
    'still holds is never handed out again until that hitbox is gone (replaced by another command with its ID, or '
    'removed and its ID reused). Only with more than 128 Extra hitboxes out at once does the oldest lose its extras.',
    '- Before that (exe_v46y - exe_v46z_ui10, gkb21, cem16, cem18): the records were handed out in turn whether a '
    'hitbox still held one or not, so a hitbox left out lost its extras once 128 other Extra commands had run (anyone\'s: '
    'another fighter\'s multi-hit, a projectile\'s) and then hit as its plain command (no extra hitstun, hitstop or DI '
    'change). On those executables re-issue a long hitbox every few frames, as a multi-hit does.',
    '- A later plain hitbox command with the same ID replaces the hitbox and drops the extras. Change_Hitbox_Damage / '
    'Change_Hitbox_Size keep them.',
    '- DIMul scales the max DI angle (fighter_param 0x0200011A) the fighter that was hit reads, until its next hit. '
    'It doesn\'t touch LSI or SDI (SDI is the hitbox\'s own SDI parameter). Not yet checked in game for every '
    'fighter\'s damage code.',
    '- IDs: fighters have hitbox IDs 0-9 and Parts 0-19; Din\'s Fire and the articles copied from it only IDs 0-6 '
    'and Parts 0-1. The game doesn\'t check: a hitbox past them crashes the game when it connects.',
    '- ShieldDamage is read unsigned: never negative (a negative value breaks a shield in one hit).',
    '- Works in articles\' (projectiles\') scripts too.',
    '- Hitbox Viewer: drawn like the plain command, with the six extras in the list\'s Extras column; the '
    'knockback / hitstun calculator uses them.',
    '',
    '## Variables in Damage, Angle, KBG, FKB, BKB and Size (exe_v43 and later)',
    'Any of these six can be a variable instead of a number: Damage=VAR_0, Angle=STICK_ANGLE, Size=charge (a New_Var), '
    'or an ID (0x0F000300). The variable is read when the command runs, and the hitbox is made from its value exactly '
    'as from a number (the game\'s own hitbox code). Fields left as numbers work as before, and a command with no '
    'variable is the same as in older executables.',
    '- Which variables: VAR_0-VAR_31, New_Var names (int or float), the mod\'s other variables (STICK_ANGLE, ROT_X, '
    'POS_..., SELF_DAMAGE, ...), and the game\'s own floats / ints (0x1000xxxx ints are read as ints). Not flags '
    '(0x2xxxxxxx).',
    '- How the value is used: Damage and Size as they are (below 0: 0). KBG, FKB and BKB rounded to a whole number '
    '(halves away from 0; below 0: 0). Angle rounded, then any value works: -30 is 330, 725 is 5, 360 is 0; 361-368 '
    'stay as they are (361 = the Sakurai angle).',
    '- The angle is along the facing, as every hitbox angle is (0 forward, 90 up, 180 backward, 270 down): the game '
    'mirrors it for a fighter facing left. STICK_ANGLE / CSTICK_ANGLE are measured that way, so Angle=STICK_ANGLE '
    'launches the way the stick points whichever way the fighter faces.',
    '- Flags after the variable, with |: |FOLLOW: the field is read again every frame while the hitbox is out (a '
    'stick-aimed hitbox that follows the stick, damage that grows with a charge); |WORLD (Angle): the value is an '
    'angle on screen (0 right, 90 up, 180 left), turned into the hitbox\'s angle for the facing (facing left: '
    '180 - value), e.g. Angle=STICK_ANGLE_RAW|WORLD; |NEG: minus the value (Angle=ROT_X|NEG). Several: '
    'Angle=STICK_ANGLE|FOLLOW.',
    '- Variables for it: STICK_ANGLE (0x0F0003C0: the control stick\'s angle along the facing, 0-360; 0 in '
    'neutral), STICK_ANGLE_RAW (0x0F0003C1, on screen: 0 right), STICK_LEN (0x0F0003C2: how far it is pushed, 0-1), '
    'the same for the C-stick (CSTICK_ANGLE, CSTICK_ANGLE_RAW, CSTICK_LEN: 0x0F0003C3-3C5), ROT_X / ROT_Y / ROT_Z '
    '(0x0F0003C6-3C8: this object\'s rotation in degrees, what Rotation_Get stores). All read only, this object\'s '
    'own.',
    '- FOLLOW lasts until another hitbox is made with the same ID (Extra or plain), the object is reset (KO / a '
    'projectile\'s next use), or 16 FOLLOW hitboxes later (the oldest goes). It doesn\'t update during hitlag (the '
    'object is frozen). Damage and Size change through the same calls as Change_Hitbox_Damage / Change_Hitbox_Size, so '
    'the hitbox really resizes; Damage keeps whatever the game did to the first value (Strike Kirby\'s x1.15, ...).',
    '- The Hitbox Viewer draws a variable with the script\'s last SET_FLOAT of it, else a stand-in (Damage 10, '
    'Angle 0, KBG 100, FKB 0, BKB 40, Size 4), and lists it in the Extras column.',
    '- Needs exe_v43 or later: an older executable reads the variable\'s ID as a number (a hitbox of size 0 and '
    'an angle in the millions).',
    '',
    '## KBMin, KBMax: knockback limits (new in exe_v46z_ui13 / gkb24: changed command)',
    'Changed: the command takes two more parameters at its very end, after DIMul: KBMin and KBMax (floats). Leave '
    'them out and it is the command as before, the same words in the file, working on every executable; write them '
    'and its hits\' knockback is held between the two (each 0 = no limit). Sm4shCommand picks the form by the '
    'parameter count (written with them it is a separate command in the file, which only exe_v46z_ui13 / gkb24 '
    'and later know).',
    '- KBMin: a hit gives at least this much knockback. KBMax: at most this much. 0 (or less) = no limit; KBMin '
    'is applied first, then KBMax (a KBMin above KBMax gives KBMax).',
    '- Units: the game\'s knockback (what the Hitbox Viewer\'s calculator shows): hitstun = knockback x 0.4 '
    'frames, launch speed = knockback x 0.03, tumble from 80 (hitstun 32).',
    '- Applied to the final knockback of the hit: after the damage (staleness, charge), the victim\'s percent and '
    'weight, rage, the victim\'s multipliers (crouch cancel, Metal Box, its own), for a set knockback (FKB) hit as '
    'for any other; the game\'s own 0 - 2500 hold comes after. Hitstun, tumble and the launch follow the limited '
    'value (HitstunMul then multiplies that hitstun). The launch rate (match setting) is applied after it.',
    '- A variable works in KBMin / KBMax too (VAR_0, a New_Var, |NEG): read once, when the command runs (|FOLLOW '
    'and |WORLD aren\'t accepted there); its value below 0 is 0 (no limit).',
    '- The limits last as the extras do (the whole time the hitbox is out); Hitbox_KB_Limit changes or clears them '
    'later on.',
    '- Hitbox Viewer: the calculator holds the knockback to them ("raised to KBMin" / "capped at KBMax", with the '
    'value without it), and the list\'s Extras column shows them.',
]
HELP = {
    'Extra_Special_Hitbox': [
        '## How it works',
        'Special_Hitbox\'s 41 parameters (the same, in the same order, ending with Shape), then six extras. The '
        'hitbox itself is made exactly as Special_Hitbox makes it; the extras are remembered for that hitbox and '
        'applied when it connects (the victim\'s hitstun and hitstop, the attacker\'s hitstop, the victim\'s DI). To '
        'turn an existing Special_Hitbox into one, rename it and add the six values at the end.',
        'Optional since exe_v46z_ui13 / gkb24: KBMin, KBMax after the six (49 parameters): the hit\'s knockback held '
        'between them (see "KBMin, KBMax" below). Without them: 47 parameters, as before.',
        '',
    ] + _EXTRA_RULES + ['', NEEDS],
    'Extra_Extended_Special_Hitbox': [
        '## How it works',
        'Extended_Special_Hitbox\'s 43 parameters (a capsule from X/Y/Z to X2/Y2/Z2, the same order), then the same '
        'six extras as Extra_Special_Hitbox. The hitbox is made exactly as Extended_Special_Hitbox makes it; the '
        'extras apply when it connects. Use it for long hitboxes (a sword, a beam) that need the extras.',
        'Optional since exe_v46z_ui13 / gkb24: KBMin, KBMax after the six (51 parameters): the hit\'s knockback held '
        'between them (see "KBMin, KBMax" below). Without them: 49 parameters, as before.',
        '',
    ] + _EXTRA_RULES + ['', NEEDS],
    'Hit_Check': [
        '## How it works',
        'A condition, like Float_Var_Compare: the True(...){ } block after it runs when the target\'s attack has '
        'connected with any of the Kinds, an Else(...){ } after that when it hasn\'t. It reads the game\'s own '
        'record, what MSC\'s AttackModule(0x2727 / 0x2726, kinds) reads (Ryu\'s specials cancel on 6, "hit or '
        'shield"; Kirby\'s star missile checks 2, "hit").',
        '',
        '## Kinds (bits: add them)',
        '- 2: a hurtbox (it hit a fighter or object).',
        '- 4: a shield.',
        '- 6: either (2 + 4).',
        '- 0: anything (0x7F, MSC\'s default).',
        '- Not confirmed (they follow Ultimate\'s collision kinds): 1 another attack (clank), 8 a reflector, 16 an '
        'absorber, 32 a search box, 64 other.',
        '',
        '## When',
        '- 0: since the move started (or since the last Hit_Reset).',
        '- 1: this frame only (the frame the hit lands: put the check on that frame, or every frame in a loop).',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- The check runs where it is in the script: FRAME(Frames=20) then Hit_Check tests once, on frame 20. To react '
        'on whichever frame the hit lands, check When=1 every frame (a Set_Loop of WAIT(Frames=1)), or When=0 after the '
        'hitbox is gone.',
        '- "Since the move started" stays set until the move ends: use Hit_Reset between hitboxes to check a later '
        'one on its own.',
        '- Hitbox Viewer (v1.7.37): its Conditions tab lists this test: Auto reads it as the game\'s usual state (or '
        '"If conditions true" when that can\'t be known), True / False forces it, and the scripts run again.',
        '',
        NEEDS,
    ],
    'Hit_Get': [
        '## How it works',
        'Stores what the target\'s attack connected with in a float variable, as the same bits Hit_Check tests: 2 a '
        'hurtbox, 4 a shield (6 both), 1 / 8 / 16 / 32 / 64 the unconfirmed kinds (clank, reflector, absorber, search '
        'box, other); 0 = nothing. Use it when one check isn\'t enough: store once, then compare the variable several '
        'times (hit only, shield only, both).',
        '',
        '## When',
        '- 0: since the move started (or the last Hit_Reset). 1: this frame only.',
        '',
    ] + TARGETS + [''] + VARS + [
        '',
        '## Gotchas',
        '- The value is a bit mask stored as a float (the kinds added up): == 2 only a hurtbox, == 4 only a shield, '
        '== 6 both, == 0 nothing. A test like ">= 2" also counts the unconfirmed kinds (8 and up) if they ever show up.',
        '- In a block that isn\'t run (a False / Else branch not taken), it does nothing.',
        '',
        NEEDS,
    ],
    'Hit_Reset': [
        '## How it works',
        'Sets this object\'s "attack has hit" flag back to 0: the SELF_HIT variable (0x0F0000A0), and what Hit_Check / '
        'Hit_Get read with When=0. The flag otherwise stays 1 from the first connecting hitbox until the move ends, so '
        'without a reset a check after a second hitbox would also be true when only the first one hit. It is the '
        'game\'s own AttackModule(0x2724). Writing any value to SELF_HIT does the same.',
        '',
        '## Gotchas',
        '- Only the flag is cleared. The game\'s "already hit this fighter" record (which stops one hitbox Part '
        'hitting the same fighter twice) isn\'t: use Hit_Log_Clear for that.',
        '- Acts on this object only (no Target).',
        '',
        NEEDS,
    ],
    'Hit_Log_Clear': [
        '## How it works',
        'Makes this object forget which fighters its hitboxes of Part have hit, so the same hitboxes can hit them '
        'again, as a new attack would. Each Part has one record, shared by the hitboxes with that Part number; it '
        'stays through Remove_All_Hitboxes and new hitbox commands until the move (status) ends, which is why a '
        'second wave of the same Part normally can\'t hit the same fighter. Part=-1 clears every part. Unlike '
        'Hit_Reset, this is the record itself (the game\'s own clear, as when an object is set up).',
        '',
        '## Gotchas',
        '- A Part the object doesn\'t have does nothing: fighters have Parts 0-19; Din\'s Fire and the articles copied '
        'from it only 0-1.',
        '- Clear it between waves, not while the hitbox is still out: a hitbox that is still overlapping the fighter '
        'can hit again on the next frame.',
        '- Hitboxes with Rehit (a rehit rate) already hit again on their own; this is for hitboxes without it.',
        '- Sephiroth\'s Shadow Flare orbs use it to give each orb strike a new record.',
        '',
        NEEDS,
    ],
    'Status_Get': [
        '## How it works',
        'Stores the target\'s status (action) kind, the number its MSC runs (reference/msc-note-sheet/'
        'Actions_Fighters.csv), in a float variable: 0x0 Wait, 0xE Fall, 0x1C Guard (shielding), 0x1E GuardDamage '
        '(shield stun), 0x46 Damage (hitstun), 0x47 DamageFly (tumble), 0x59 shield break, 0x5D dizzy, ... '
        'Special moves\' statuses are the fighter\'s own numbers.',
        '',
    ] + TARGETS + [''] + VARS + ['', NOT_VIEWER, NEEDS],
    'Status_Set': [
        '## How it works',
        'Changes the target\'s status (StatusModule(3, status, 0), as MSC\'s change_status), e.g. 0x59 shield break, '
        '0x5D dizzy, 0xE fall. The change takes effect on the target\'s next frame.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- A status runs its own code: it may need things the move didn\'t set up (a dizzy without a shield break '
        'before it, a status of another fighter\'s number). Stick to common statuses, or test in game.',
        '- On an opponent this attack hits (exe_v46z_ui12, gkb23 and later: changed): set it on the frame the hit is '
        'known (Hit_Check sees it: the frame after the hit lands, as Example 1) or the frame after that. The request '
        'is now held for the target for its frame and the 2 after it: the status the hit gives it in that window '
        '(Damage, DamageFly, GuardDamage, shield break, sleep, stun, trip, bury, freeze, ...) becomes yours, so yours '
        'sticks. Your status then runs from the hit on, in place of the damage status: the hit\'s hitstun isn\'t set '
        '(Hitstun_Set or the status decides), its damage and hitlag are kept.',
        '- Before (exe_v46z_ui11, gkb22, cem16, cem18 and older) the hit\'s own damage status was set after the '
        'script ran and overwrote it, so a Status_Set on the hit frame never showed: these help pages said to wait '
        'out the hitlag (a WAIT past the hit\'s hitstop, Example 3). That still works on every executable; on the '
        'new ones it\'s no longer needed.',
        '- Several Status_Set on one target in a frame: the last one wins. A second hit (another attacker) landing '
        'in the window also becomes your status. Your status itself (e.g. 0x1B) is never replaced, nor a status that '
        'isn\'t a hit\'s (a landing, Wait). On this fighter itself (Target 0) nothing is held, as before.',
        '- Changed in status_trail v2 (the Giga Mac executable from StatusSet_damage_fix on): a damage reaction '
        '(0x45 Damage on the ground, 0x46 Damage, 0x47 DamageFly, 0x48 DamageFlyRoll, 0x13A Ryu\'s DamageFly) is no '
        'longer held: it is still written at once, but a hit\'s own status in the window stands, as before ui12. So '
        'Status_Set(Target=2, Status=0x46) to free a frozen fighter, with a launcher the same frame, now launches it '
        '(Example 4; the hold turned the launcher\'s DamageFly into your 0x46). Every other status is held as above '
        '(shield break 0x59, dizzy, sleep, freeze, bury, trip, ...). A Status_Set 0x46 / 0x47 / 0x48 used to force a '
        'reaction from a weak hit (tumble from a flinch) no longer replaces the hit\'s own reaction: use '
        'Status_Set_Hold with Hold=1 for that. Status_Set_Hold also chooses the hold for any status (always / never) '
        'and how long it lasts. Scripts don\'t change: Status_Set keeps its two parameters.',
        '- Shield break chain: 0x59 launch, 0x5A tumble, 0x5B landing, 0x5C-0x5E dizzy.',
        '',
        'Hitbox Viewer (v1.7.37): listed under the frame it runs (a hit\'s knockback preview names it, '
        '"(listed: not simulated)"); the enemy\'s status itself isn\'t played.',
        NEEDS,
    ],
    'Hitstun_Get': [
        '## How it works',
        'What 0: the target\'s hitstun frames left (0 when it isn\'t in hitstun). What 1: the hitstun of the last hit '
        'it took (frames, the game\'s DamageModuleF(1)).',
        '',
    ] + TARGETS + [''] + VARS + ['', NOT_VIEWER, NEEDS],
    'Hitstun_Set': [
        '## How it works',
        'Sets the target\'s hitstun frames left (WorkModule int 0x1000003E). 0 ends its hitstun now: it can act on its '
        'next frame (airdodge, attack, ...); a larger value extends it.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- It only matters while the target is in a hit status (Damage, DamageFly, ...).',
        '- To change the hitstun a move gives instead (before or after the hit), use LASTHIT_HITSTUN_MUL '
        '(SET_FLOAT to 0x0F000052) or an Extra hitbox\'s HitstunMul.',
        '- On an opponent this attack hits (exe_v46z_ui12, gkb23 and later: changed): set it on the frame the hit is '
        'known (Hit_Check sees it: the frame after the hit lands, as Example 1) or the frame after that. The frames '
        'are now held for the target for that frame and the 2 after it: the hitstun the hit\'s damage status sets in '
        'that window (and a rescale of it) is replaced by yours. Your frames win over the hit\'s computed hitstun and '
        'over LASTHIT_HITSTUN_MUL / HitstunMul; after the window the hitstun counts down from them as usual.',
        '- Before (exe_v46z_ui11, gkb22, cem16, cem18 and older) the hit\'s damage status set its own hitstun after '
        'the script ran and overwrote yours, so these help pages said to wait out the hitlag (a WAIT past the hit\'s '
        'hitstop, Example 3). That still works everywhere; on the new executables it\'s no longer needed.',
        '- Several Hitstun_Set on one target in a frame: the last one wins. On this fighter itself (Target 0) nothing '
        'is held, as before.',
        '',
        'Hitbox Viewer (v1.7.37): Target 2 / 12 (the fighter this attack hit) works as LASTHIT_HITSTUN in the '
        'knockback preview (the hitstun becomes Frames from the frame it runs, the command shown under the results); '
        'other targets are listed only.',
        'Hitbox Viewer (v1.7.38): the physics dummy (Dummy tab) takes it the same way: its hitstun ends Frames frames '
        'after the frame it runs (its status and the frame it can act follow).',
        NEEDS,
    ],
    'Hitstop_Set': [
        '## How it works',
        'Freezes the target in hitstop (hitlag) for Frames frames (StopModule(2, frames)). Shake 1 also shakes it as '
        'a hit does (ShakeModule), Shake 0 freezes it still.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- Hitstop stops the target\'s animation, script timers and movement; its threads pause too (unless started '
        'with Flags 1).',
        '- To change the hitstop of a hit itself, use an Extra hitbox (HitstopFrames / SelfHitstopFrames) or the '
        'hitbox\'s Hitlag parameter: they are applied by the hit.',
        '- Target 0 freezes this fighter itself (its own script stops counting during the freeze).',
        '',
        'Hitbox Viewer (v1.7.37): Target 2 / 12 works as LASTHIT_HITSTOP / _SHAKE and Target 0 as SELF_HITSTOP in '
        'the knockback preview (the freeze from the frame it runs, the command shown under the results); other '
        'targets are listed only.',
        'Hitbox Viewer (v1.7.38): the physics dummy (Dummy tab) freezes where it is for it (Target 2 / 12) and the '
        'attacker stands still for Target 0, frame by frame on the slider.',
        NEEDS,
    ],
    'Damage_Get': [
        '## How it works',
        'Stores the target\'s damage % in a float variable. Compare it to make a move behave differently at high '
        'percent (a stronger finisher, a guaranteed follow-up below some %).',
        '',
    ] + TARGETS + [''] + VARS + ['', NOT_VIEWER, NEEDS],
    'Damage_Set': [
        '## How it works',
        'Sets the target\'s damage % (the HUD counter follows). 0 heals it completely.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- It sets the %, it doesn\'t deal a hit: no knockback, no hitstun, no hitlag.',
        '- Percent is a number or (v1.7.45, acmd_vars) a variable, read once. To add or take away an amount, use the '
        'damage variable with SUB_FLOAT_2 '
        '(a read, the change, a write): SELF_DAMAGE (0x0F000117), OPP_DAMAGE, LASTHIT_DAMAGE, SLOTn_DAMAGE. '
        'SUB_FLOAT_2 subtracts, so put a negative step in the source variable to add damage.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Body_State_Set': [
        '## How it works',
        'State 0: the target is intangible for Frames frames (HitModule(2, frames): hitboxes pass through it). State '
        '1: invincible for Frames frames (HitModule(1, frames): hitboxes connect but do nothing). Other States do '
        'nothing.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- It is a timed state on top of the status\'s own: the stronger of the two counts. For hurtbox states for the '
        'move itself, Body_Collision / Bone_Collision are still the usual way; this one is for timed states (and other '
        'fighters).',
        '- Read it with the input variables: SELF_INTANGIBLE / SELF_INVINCIBLE (or Input_Get Input 27 / 28).',
        '',
        'Hitbox Viewer (v1.7.37): Target 0 shows this object intangible / invincible for Frames frames from the '
        'frame it runs; other targets aren\'t drawn.',
        NEEDS,
    ],
    'Armor_Set': [
        '## How it works',
        'Gives the target armor (DamageModule(0xB, type, threshold)), set before Type is applied so the type reads '
        'it. It holds until set again: Armor_Set(Type=0) ends it.',
        '- Type 0: none.',
        '- Type 1: super armor (no flinching from any hit).',
        '- Type 2: knockback-based: hits whose knockback is below Threshold don\'t make it flinch.',
        '- Type 3: damage-based: hits dealing less than Threshold % don\'t make it flinch.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- End it yourself (Type 0) where the move\'s armor should end, rather than relying on the move ending.',
        '- The fighter still takes the damage %, only the flinch is skipped.',
        '',
        'Hitbox Viewer (v1.7.37): Target 0 with Type 1-3 shows super armor until Armor_Set(Type=0) (the Threshold '
        'isn\'t checked); other targets aren\'t drawn.',
        NEEDS,
    ],
    'Item_State_Set': [
        '## How it works',
        'Puts one of the items\' own states on the target, through the game\'s function for it (the one the item\'s '
        'pickup calls), with the item\'s own durations:',
        '- Code 1: metal on (the Metal Box: look, physics, knockback resistance). Code 2: metal off.',
        '- Code 3: giant (Super Mushroom). Code 4: small (Poison Mushroom).',
        '- Code 5: Super Star (invincible, flashing).',
        '- Code 6: the Lip\'s Stick flower on its head.',
        '- Code 7: the Timer\'s slow on every other fighter (half speed, 450 frames).',
        '- Code 8: the camera closes in on the target. Code 9: the camera back to normal.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- The mushrooms refuse while the fighter can\'t grow / shrink (its flags 0x20000025, 0x20000037, 0x2000001B).',
        '- Code 2 ends metal; the other states last the item\'s own duration.',
        '- Used by Hero\'s Kaclang (metal), Metal Slash (metal on the last fighter hit), Hocus Pocus and critical hits '
        '(8 / 9).',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Stage_Collision_Set': [
        '## How it works',
        'Sets how the target collides with the stage (GroundModule(0x2710, mode), as Smash 4\'s own grab statuses do):',
        '- Mode 0: none: it passes through the stage and floors (as a grabbed fighter does).',
        '- Mode 5: air.',
        '- Mode 1 / 2: ground (1 can slide off edges, 2 can\'t).',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- The target\'s status sets its own collision again when it changes: set it every frame for as long as it '
        'should hold (a Set_Loop of WAIT(Frames=1), or a thread), and 5 (or the status\'s own) to end it.',
        '- A fighter left inside the stage with mode 0 falls through it; put it back in the air (5) somewhere open.',
        '- Sephiroth\'s held forward air drags fighters back through the stage with it.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Leave_Ground_Cancel': [
        '## How it works',
        'Decides whether this grounded move is cut short when the fighter leaves the ground (walks or slides off an '
        'edge, or is moved up off it). Normally (on) the move ends there and the fighter goes to Fall. Off, the move '
        'goes on in the air: its animation, hitboxes, effects and the rest of its scripts, with air physics.',
        '- Enabled 1: on, the normal game (the move ends in Fall when the fighter leaves the ground).',
        '- Enabled 0: off: the move goes on in the air, and a move that stops at edges can slide off them.',
        '- Enabled 2: off, but the move still stops at edges: it leaves the ground only by moving up.',
        '',
        '## Edges',
        'Most Smash 4 ground moves stop at edges (ground correction 2, "cliff stop": every dash attack), so they never '
        'leave the ground sideways. With Enabled=0 such a move slides off edges (as a walk does) while it\'s on the '
        'ground, so a dash attack runs off the stage; Enabled=2 keeps the stop. A move that already slides off is left '
        'as it is.',
        '',
        '## In the air, and after',
        '- The frame it is in the air, the fighter gets the air kinetics and stage collision the game\'s own ground / '
        'air moves switch to (kinetic 0 FALL: gravity, air drift and air friction, with the speed it carried). The '
        'animation keeps playing (the status doesn\'t change).',
        '- The move ends in Fall at its interrupt frame (its cancel window opening: the vl file\'s cancel frame or '
        'ENABLE_CANCEL) or at the end of its animation, whichever comes first; in Fall it can act again.',
        '- Landing during it: the move goes on, grounded (no landing, no landing lag), until it ends as it normally '
        'would (with Enabled=0 still sliding off the next edge).',
        '',
        '## Gotchas',
        '- It resets to on by itself at every status change (the next move, Fall, a hit, ...), so it never carries into '
        'another move; it stays through a motion change inside one status (a smash attack\'s charge and swing).',
        '- Turning it back on in the air (Enabled=1) ends the move in Fall on the next frame.',
        '- Fighters only (Kirby\'s copies too); in an article\'s script it does nothing.',
        '- No ledge grab during the move (the move isn\'t Fall).',
        '- Only the leave-ground Fall is held back: a move that ends through its own MSC (a smash charge\'s hold, a '
        'rapid jab\'s loop, a motion change from MSC) won\'t end in the air until its interrupt frame, its '
        'animation\'s end, or the ground. Use it on moves that end by their animation (dash attacks, tilts, jabs, '
        'smash swings), or turn it back on at a frame in the script.',
        '- Not tested in game yet (emulator only, tools/leave_ground_test.py): the momentum carried into the air.',
        '',
        NOT_VIEWER,
        'Needs exe_v41 or later (the patched cross_f.rpx, tools/acmd_ext_cave.py; in exe_v39 / v40 the move still '
        'ended in Fall once it had slid off the edge). Without it a script that uses this command won\'t load '
        'properly: ship the executable with any script that uses it.',
    ],
    'Gravity_Set': [
        '## How it works',
        'Sets this fighter\'s gravity (how much its vertical speed drops each frame) and max fall speed for the rest '
        'of the move. It works in any move where the fighter falls with gravity: aerials, specials, a grounded move '
        'that went on in the air with Leave_Ground_Cancel(Enabled=0), ... The game\'s own gravity code does the rest '
        '(the same curve, with these two numbers).',
        '- Accel: the gravity, on the scale of the fighter_param "Gravity" (Diddy Kong 0.105, Jigglypuff 0.053). 0: '
        'no gravity: the vertical speed stays as it is (a rise keeps rising: use a small Accel with MaxFall 0 to '
        'hover). Below 0 (write -1): the fighter\'s own.',
        '- MaxFall: the max fall speed, on the scale of "Maximum Fall Speed" (Diddy 1.75). Falling faster than it '
        '(a fall already going when the command runs), the fighter slows to it gradually, by its "V acceleration" '
        '(Diddy 0.016) a frame, as the game does after a fast fall; Mode 2 cuts it at once. 0: it stops falling. '
        'Below 0 (-1): the fighter\'s own.',
        '- Mode (bits, add them): 1 Accel and MaxFall are multipliers of the fighter\'s own (0.5 = half; -1 still '
        'means its own); 2 a fall faster than MaxFall is cut to it at once (every frame it holds); 4 no fast fall '
        'while it holds (the fast-fall flag is turned off every frame, so pressing down does nothing).',
        '- Off: Accel and MaxFall both -1 with Mode 0 (or 1) turns it off at that frame.',
        '',
        '## When it ends',
        'Back to the fighter\'s own values by itself, so it never carries over:',
        '- at the next status change (the next move, Fall, landing, a jump, a grab or throw, a KO, ...);',
        '- the moment a hit takes effect (the fighter will flinch or fly), before its damage status even starts; a hit '
        'with no reaction (armor, or too weak to make it flinch) leaves it, since the move goes on;',
        '- on a ledge grab, whichever way it happens (the ledge situation, a cliff status, a tether hang), even if the '
        'status change hasn\'t happened yet.',
        'It stays through a motion change inside one status (an aerial\'s landing motion is a new status, so it ends '
        'there).',
        '',
        '## Gotchas',
        '- Only while the fighter falls with gravity. A move whose own kinetics turn gravity off (a special that '
        'moves by its animation, a hover the move itself does) isn\'t changed: there is no gravity to set.',
        '- It wins over the move\'s own gravity changes from MSC (KineticModule 0xF / 0x14 / 0x15 on energy 1) and '
        'over the kinetic type changing mid-move: every frame the fighter\'s gravity is computed with these values.',
        '- Without Mode 4 a fast fall (down during an aerial) still falls at the fighter\'s own fast-fall speed.',
        '- GRAVITY (0x0F000337) and MAX_FALL (0x0F000338) read the values in effect (Gravity_Set\'s, or the '
        'fighter\'s own), e.g. to test them with Float_Var_Compare. Read only.',
        '- Fighters only (Kirby\'s copies too); in an article\'s script it does nothing.',
        '- Not tested in game yet (emulator only, tools/gravity_set_test.py, with the game\'s own gravity code).',
        '',
        NOT_VIEWER,
        'Needs exe_v42 or later (the patched cross_f.rpx, tools/acmd_ext_cave.py). Without it a script that uses this '
        'command won\'t load properly: ship the executable with any script that uses it.',
    ],
    'New_Var': [
        '## How it works',
        'Declares a variable with your own name. Sm4shCommand gives the name a slot (0-63, the variable ID '
        '0x0F000380 + slot) and keeps the name in the command itself, so the script shows the name again when it is '
        'opened later. From then on the name works wherever a variable goes, in every script of the open fighter '
        '(game, effect, sound, expression): SET_FLOAT(Value=0, Variable=charge), INC_INT(Variable=charge), '
        'Int_Var_Compare(Variable=charge, Method=3, Value=30), Hit_Get(Target=0, When=0, Variable=charge), ...',
        'When it runs in game, it sets the variable to Initial (see Scope) and gives it its Type.',
        '',
        '## Parameters',
        '- Name: letters, digits and _, not starting with a digit, up to 24 characters; case doesn\'t matter (charge '
        '= Charge). Not a name the Aliases folder already has (VAR_0, SELF_HIT, ...) or a command\'s.',
        '- Type: float (the default) or int (also 0 / 1). Both are numbers the int and the float commands take: '
        'SET_INT, ADD_INT, INC_INT, Int_Var_Compare, INT_VAR_COMPARE_VAR read and write an int variable as a whole '
        'number; SET_FLOAT, SUB_FLOAT_2, Float_Var_Compare and the new commands\' Variable=... as a float. An int '
        'variable keeps whole numbers: a float written to it is cut toward 0 (2.7 -> 2, -2.7 -> -2). A float one '
        'read by an int command is cut the same way (the variable keeps its fraction).',
        '- Initial: the starting value (0 if left out).',
        '- Scope: object (the default, also 0): Initial is set the first time a New_Var for it runs for this object; '
        'after that New_Var leaves it alone, and the value stays (between moves, like VAR_n) until the object is set up '
        'again: a fighter\'s KO, a projectile\'s next shot. move (also 1): Initial is set every time this New_Var runs: '
        'at the top of a move\'s script it starts fresh at every use of the move.',
        '- Slot: optional, 0-63. Left out (or auto), the name keeps the slot it already has in the open scripts, else '
        'gets the lowest free one. Sm4shCommand shows it when the script is shown again (Slot=0, ...). Give it to '
        'fix the ID, e.g. for MSC.',
        '',
        '## Where they live',
        '- Each object has its own 64: a fighter\'s scripts and its articles\' (projectiles\') scripts each see their '
        'own, as with VAR_n. The same name in a fighter and in its projectile is two variables.',
        '- Before any New_Var or write, a variable reads 0. Writing it (SET_FLOAT, ...) before New_Var ran works: the '
        'first New_Var (Scope object) then still sets Initial.',
        '- They are apart from VAR_0-VAR_31 / TIMER_0-TIMER_15 (which work as before) and from every other object\'s.',
        '- MSC: WorkModuleF(0, 0x0F000380 + slot) reads one (WorkModule(6, ...) as an int), WorkModule(0, value, ID) / '
        'WorkModule(7, value, ID) write it.',
        '',
        '## Names in Sm4shCommand',
        '- A name is known once a script declaring it compiles, or a file with its New_Var is opened. Declare it in '
        'the script that sets it first; other scripts may use the name without declaring it again (or declare it too: '
        'with Scope object, a second New_Var doesn\'t reset it).',
        '- Names are per opened fighter / file / project: opening another forgets the old ones.',
        '- A name used nowhere in a New_Var gives "unknown variable" when compiling. Without its name a variable shows '
        'as 0x0F000380 + slot, which compiles too.',
        '- View > Commands lists the names known (pick New_Var), and hovering a name in a script shows its slot.',
        '',
        '## Gotchas',
        '- Up to 48 objects at once have variables (as VAR_n): past that the oldest one\'s are reset.',
        '- Floats hold whole numbers exactly up to 16,777,216.',
        '- Not for parameters that take a number, not a variable (FRAME(Frames=charge) doesn\'t work), except the '
        'number fields acmd_vars covers (v1.7.45: effects, speeds, rates, positions, the mod\'s commands; each '
        'command\'s help "## Variables" says which): Size=charge there.',
        '',
        NOT_VIEWER,
        'Needs exe_v40 or later (the patched cross_f.rpx, tools/acmd_ext_cave.py). Without it a script that uses this '
        'command won\'t load properly, and SET_INT / INC_INT on 0x0F000380+ write out of bounds: ship the executable '
        'with any script that uses it.',
    ],
    'Input_Compare': [
        '## How it works',
        'A condition, like Float_Var_Compare: tests "input Method Value" and the True(...){ } block after it runs when '
        'it holds, an Else(...){ } after that when it doesn\'t.',
        METHODS,
        '',
        '## Inputs',
        '- 0-7: attack, special, jump, shield, grab, taunt up, taunt side, taunt down, held (1 / 0).',
        '- 8-15: the same buttons pressed this frame (1 only on the frame of the press).',
        '- 16 / 17: stick X (along the fighter\'s facing: + = forward) / Y, -1 to 1.',
        '- 18 / 19: C-stick X (forward +) / Y.',
        '- 20: a stick is forced (1 / 0). 21: its own controller is ignored (1 / 0).',
        '- 22-31: state: 22 situation (0 ground, 1 ledge, 2 air), 23 damage %, 24 / 25 jumps used / max, 26 shield '
        'HP, 27 intangible, 28 invincible, 29 armor type, 30 armor threshold, 31 KO (reads 0).',
        '- 32 / 33: stick / C-stick X on screen (+ = right, whatever the facing).',
        '',
        '## Target',
        '0 self, 1 the nearest opponent, 2 the last fighter hit, 3-10 player slots 1-8. (11 isn\'t supported by the '
        'input commands.)',
        '',
        '## Gotchas',
        '- The test runs where it is in the script: FRAME(Frames=12) then Input_Compare tests on frame 12 only. To '
        'catch a press any time in a window, test each frame (a Set_Loop of WAIT(Frames=1)) or use a held input.',
        '- Stick values are the game\'s own, after its dead zone (-1 to 1).',
        '- An unknown Target or Input compares 0; an unknown Method is false.',
        '- The fighter\'s own buttons (Target 0, inputs 0-15) are read with the game\'s ControlModule, as fighter MSC '
        'reads them; the rest through the input variables (docs/position-variables.md, "Inputs and state").',
        '- Hitbox Viewer (v1.7.37): its Conditions tab lists this test: Auto reads it as the game\'s usual state (or '
        '"If conditions true" when that can\'t be known), True / False forces it, and the scripts run again.',
        '',
        NEEDS,
    ],
    'Input_Get': [
        '## How it works',
        'Stores the input in a float variable: buttons 1 / 0, sticks -1 to 1, the state inputs their value. Same '
        'Target and Input numbers as Input_Compare:',
        '- 0-7 held / 8-15 pressed: attack, special, jump, shield, grab, taunt up / side / down.',
        '- 16 / 17 stick X (forward +) / Y, 18 / 19 C-stick, 20 a stick is forced, 21 controller ignored.',
        '- 22 situation, 23 damage, 24 / 25 jumps used / max, 26 shield HP, 27 intangible, 28 invincible, 29 / 30 '
        'armor type / threshold, 31 KO (0).',
        '- 32 / 33 stick / C-stick X on screen (+ = right).',
        '',
        '## Target',
        '0 self, 1 the nearest opponent, 2 the last fighter hit, 3-10 player slots 1-8 (no 11).',
        '',
    ] + VARS + [
        '',
        '## Gotchas',
        '- The value is read once, where the command is: read it again later for a newer value.',
        '- Use it to keep a value for later (the stick direction at the start of a move) or to compare inputs with '
        'each other (Float_Var_Compare_Var).',
        '- In a block that isn\'t run, it does nothing.',
        '',
        NEEDS,
    ],
    'Input_Set': [
        '## How it works',
        'Forces the target\'s input as if its controller did it. Forced inputs go in where the game reads the '
        'controller, so they act exactly like the real thing (a forced press is "pressed" on its first frame, a stick '
        'forced from neutral to 1 is a smash input) and work on CPUs too.',
        '',
        '## Value per Input',
        '- Buttons 0-15 (held or pressed numbers alike): 1 hold it until 0 is set, 2 press it for one frame, 0 stop '
        'forcing it.',
        '- Sticks 16-19 and 32 / 33: force the stick to the value (-1 to 1) until Input 20 is set.',
        '- 20: any value: stop forcing both sticks.',
        '- 21: 1 ignore its own controller (forced inputs still work), 0 back on.',
        '- 22-30: set that state (22 situation, 23 damage %, 24 / 25 jumps used / max (0 used gives every jump back), 26 '
        'shield HP, 27 intangible for N frames, 28 invincible for N frames, 29 armor type, 30 armor threshold, set '
        'before 29).',
        '- 31: any value but 0 KOs the target at once (it explodes as if KO\'d).',
        '',
        '## Target',
        '0 self, 1 the nearest opponent, 2 the last fighter hit, 3-10 player slots 1-8 (no 11).',
        '',
        '## Gotchas',
        '- The inputs of this frame were read before the script ran: a forced press counts from the next frame.',
        '- Forced inputs last until changed: always undo a hold (Value 0), a forced stick (Input 20) and Input 21. '
        'They are all cleared when the fighter is KO\'d, respawns, or in the match\'s entrance and results.',
        '- In a block that isn\'t run, it does nothing.',
        '',
        NEEDS,
    ],
    'Position_Get': [
        '## How it works',
        'Stores one coordinate of the target\'s world position, or its facing, in a float variable '
        '(PostureModuleF):',
        '- Axis 0: X. Axis 1: Y. Axis 2: Z (world units; Y up).',
        '- Axis 3: facing: 1 right, -1 left.',
        'Articles work too (Target 0 in a projectile\'s script is the projectile).',
        '',
    ] + TARGETS + [''] + VARS + [
        '',
        '## Gotchas',
        '- Positions are world coordinates, not relative to this fighter. For "how far in front of me" use the '
        'position variables (POS_OPP_OFFSET_X, 0x0F00000C, is the opponent\'s X minus self\'s along self\'s facing) '
        'or subtract two Position_Gets and multiply by the facing.',
        '- The position is the object\'s base (feet for fighters), not its centre: use Joint_Position_Get for a body part.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Position_Set': [
        '## How it works',
        'Moves the target (MSC PostureModule(3, x, y, z)):',
        '- Mode 0: puts it at (X, Y, Z), world coordinates.',
        '- Mode 1: moves it by X forward (along its own facing), Y up, Z from where it is.',
        'Fighters and articles alike.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- It is a teleport: no collision on the way. A fighter can end up inside a wall or off stage.',
        '- A grounded fighter moved up is still in a grounded status: the game\'s ground checks may snap it back or '
        'switch it to a fall on the next frame (the same as MSC). Put it in the air first, or move it along the '
        'ground.',
        '- Mode 1\'s "forward" is the target\'s facing, not this fighter\'s.',
        '- For "put the opponent N in front of me", the position variable POS_OPP_OFFSET_X (0x0F00000C) does it in one '
        'SET_FLOAT.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Rotation_Get': [
        '## How it works',
        'Stores the target\'s model rotation about one axis, in degrees (PostureModuleF(4 / 5 / 6)):',
        '- Axis 0: about X. Axis 1: about Y. Axis 2: about Z.',
        'The rotation that Rotation_Set sets (and MSC\'s PostureModule(4, ...)); not the facing (Position_Get Axis 3).',
        'For a hitbox angle: store it, then give the variable as an Extra hitbox\'s Angle (Angle=VAR_1; exe_v43). '
        'ROT_X / ROT_Y / ROT_Z (0x0F0003C6-3C8) read the same rotation directly, as a live variable '
        '(Angle=ROT_X|FOLLOW follows it every frame).',
        '',
    ] + TARGETS + [''] + VARS + ['', NOT_VIEWER, NEEDS],
    'Rotation_Set': [
        '## How it works',
        'Sets the target\'s model rotation in degrees (MSC PostureModule(4, x, y, z)), relative to its facing: +X tilts '
        'it forward. Fighters and articles: a projectile rotated keeps the rotation until it\'s changed.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- A fighter\'s status may set its own rotation every frame (rolls, damage flips): set it every frame (a loop '
        'or a thread) to keep it, and back to 0 when done.',
        '- It turns the model, not the movement direction: Track_Target or the projectile\'s MSC steers.',
        '',
        '## Turning another fighter round: SLOT_FACE (new variable, Giga Mac\'s executable)',
        'Rotation_Set tilts a model; it doesn\'t change which way a fighter faces, and nothing else in ACMD or MSC could '
        'set another fighter\'s facing (Position_Get Axis 3 and the position variables only read it). The variable '
        'SLOT_FACE (0x0F0003CE, a float; Giga Mac v23\'s executable: tools/gigamac_dspec_cave.py, step 10 of '
        'tools/gigamac_exe_build.py) does:',
        '- Write +n: the fighter in player slot n (1-8) faces right. Write -n: it faces left. As the game turns a '
        'fighter (PostureModule set_lr, then its model turned to the new facing at once, as a turn-around status does).',
        '- 0, a value past 8 or -8, an empty slot or a fighter that isn\'t in play (KO\'d, not yet entered): nothing.',
        '- Read: always 0. So SUB_FLOAT_2(Variable=SLOT_FACE, SourceVariable=VAR_n) writes minus VAR_n: with a slot '
        'from Target_Slot_Get in VAR_n it turns that fighter left; keep the negative of the slot in another variable '
        '(SET_FLOAT 0, then SUB_FLOAT_2 the slot from it) to turn it right.',
        '- Any object may write it, for any slot (its own included): a fighter\'s or an article\'s ACMD, or MSC '
        '(WorkModule(0, value, 0x0F0003CE), as Giga Mac\'s down special turns each fighter its stand pulls toward him, '
        'every frame of the pull).',
        '- The fighter\'s own status may turn it again (a turn, a dash back, a damage status that faces the attacker): '
        'write it every frame for as long as it must hold (a loop or a thread).',
        '- Only the facing and the model\'s turn are set: the fighter\'s status, motion and speed aren\'t touched.',
        'Needs Giga Mac\'s executable from v23 (cross_f.rpx built by tools/gigamac_exe_build.py with step 10). On any '
        'other executable the variable reads 0 and writing it does nothing (no crash, no error).',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Joint_Position_Get': [
        '## How it works',
        'Stores the world X / Y / Z of one of the target\'s joints in three variables (ModelModuleF(0 / 1 / 2, joint), '
        'the op Zelda\'s MSC places world effects with). Joint is a model.jtb table 0 ID, the numbers ACMD uses for '
        'bones (Bone=), not a model.vbn bone index (they often agree for the first bones: WaistN is 11 for most '
        'fighters).',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- It gives the joint\'s unanimated place on the target (its rest pose, moved with the fighter), not the '
        'current pose: fine for the waist or the hip, wrong for a hand or a foot in the middle of an attack.',
        '- A joint ID of 0x200 or more, or a target that isn\'t there, reads 0.',
        '- Sephiroth\'s Shadow Flare centres its orb ring on the target\'s waist with it.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Line_Test': [
        '## How it works',
        'Tests the stage between two points with the game\'s own line check (GroundModule ray_check, the one its '
        'ledge and ground checks use): the segment from (X0, Y0) to (X1, Y1) is followed from its start, and the '
        'first stage line it meets (floor, wall, ceiling, platform) is the result. Any object can use it: a fighter, '
        'an article, a projectile.',
        '- Space 0: the points are relative to this object: X forward along its facing (so the same script works '
        'facing left or right), Y up, from its position (TransN). The results come back the same way. Space 1: world '
        'coordinates (as Position_Get gives them).',
        '- Floors 0: every line, passable (drop-through) platforms too. Floors 1: those platforms left out (what the '
        'game does for things that should pass up through them).',
        '- Distance: how far from the start the first line is met; the whole length (|end - start|) when nothing is '
        'met. Compare it with Float_Var_Compare to cut a hitbox or an effect at the wall.',
        '- HitX / HitY: the point met (the end when nothing is met).',
        '- Kind: 0 nothing met, 1 a floor (the line\'s normal points up: its Y 0.6 or more), 3 a ceiling (-0.6 or '
        'less), 2 a wall (anything between: steep slopes count as walls).',
        'A variable parameter of 0x0 stores nothing. The test runs once, where the command is: put it in a loop or on '
        'every frame it should be repeated.',
        '',
        '## Variables (MSC, or a test with numbers from variables)',
        'The same test from variables, for MSC (WorkModule(0, value, id) / WorkModuleF(0, id)) and for scripts whose '
        'points change: write LINE_X0 / LINE_Y0 / LINE_X1 / LINE_Y1 (0x0F0003D0-3D3), then LINE_TEST (0x0F0003D4) = '
        'Space + 2 x Floors runs it; then read LINE_TEST (1 met, 0 not), LINE_DIST (3D5), LINE_HIT_X / _Y (3D6 / 3D7), '
        'LINE_KIND (3D8) and the line\'s normal LINE_NX / LINE_NY (3D9 / 3DA; NX along the facing in Space 0: '
        'negative for a wall in front). They are per object and keep their values until the next test.',
        '',
        '## Gotchas',
        '- The test is a line, not a box: a wall a few units above or below the line isn\'t met. Test two lines '
        '(or the line a weapon\'s hitbox spans) for a thick object.',
        '- The start inside a wall or the floor meets that line at once (distance 0).',
        '- Stage lines only: fighters, items and moving hitboxes aren\'t met.',
        '- Byleth\'s up special (the whip stops at the first wall and latches) and his max arrow (its line cut at '
        'the first ground) use it.',
        '',
        NOT_VIEWER,
        'Needs the patched cross_f.rpx with tools/line_test_cave.py (exe_v46v_line or later). Without it a script '
        'that uses this command won\'t load properly and the variables read 0.',
    ],
    'Motion_Get': [
        '## How it works',
        'Stores what the target\'s animation is doing in a float variable:',
        '- What 0: the motion (animation) kind playing (MotionModule(7)): the animation ID, its index in the '
        'fighter\'s motion.mtable (View > Show Animation IDs: 0x5F AttackS4, ...). Numbers are per fighter.',
        '- What 1: its current frame.',
        '- What 2: its rate (speed; 1 = normal).',
        '',
    ] + TARGETS + [''] + VARS + ['', NOT_VIEWER, NEEDS],
    'Motion_Set': [
        '## How it works',
        '- Motion 0 or more: plays that motion (animation) from Frame at Rate (MSC MotionModule(1, ...)). A negative '
        'Frame starts at 0; Rate 0 or less plays at 1.',
        '- Motion -1: keeps the current animation; jumps to Frame (MotionModule(0x2713), if Frame isn\'t negative) '
        'and sets Rate (MotionModule(4), if Rate is above 0). Frame -1 with a rate changes only the speed.',
        '',
    ] + TARGETS + [
        '',
        '## Gotchas',
        '- On this fighter itself (Target 0) a new motion ENDS THIS SCRIPT: the game binds the new motion\'s game / '
        'expression scripts at once (its own rule for every motion change), so nothing after Motion_Set runs, and '
        'the new motion\'s game script starts from its beginning on the next frame (its effect / sound scripts too). '
        'Put everything that must still happen before the Motion_Set, or into the new motion\'s scripts. Changed in '
        'exe_v46j: up to exe_v46i, when the motion change ran the new script at once (its frame sync), Motion_Set '
        'stepped 5 words into the NEW script and the interpreter read it from there (misread commands); now the '
        'old script stops cleanly and the new one is left as the game set it.',
        '- Only the animation changes: the status keeps running, with its own code, and may play its own motion '
        'again or end at the new motion\'s end (e.g. Link\'s AirCatch goes to Fall when its motion ends). To be in '
        'another state (helpless SpecialFall, a landing, ...), change the status (Status_Set): the status plays its '
        'own motion and lands, acts and ends as that state does.',
        '- Motion numbers are per fighter: what is 0x5F for one fighter is another animation for the next. Kinds '
        '0x000-0x210 are common to every fighter (0x24 Fall, 0x2A FallSpecial, 0x3A LandingLight, ...: '
        'tools/mtable.py). A plain number is decimal (Motion=42 is 0x2A); View > Show Animation IDs shows hex.',
        '- Rate here is the motion\'s own (like Set_Frame_Speed); Animation_Rate_Set multiplies on top.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Animation_Rate_Set': [
        '## How it works',
        'Sets this fighter\'s animation rate multiplier (SELF_ANIM_RATE, 0x0F000098: MotionModule\'s second rate, the '
        'one Mii Fighters\' MII_ENABLE_RATE sets). Every animation, and the ACMD timed to it, runs that many times '
        'faster until it\'s set back to 1. It multiplies each move\'s own rate (Set_Frame_Speed / Set_Frame_Duration / '
        'MotionModule(4)), so moves keep their own speed changes on top.',
        '',
        '## Gotchas',
        '- It stays after the move ends: always set it back (Rate=1), e.g. in a thread, or at the end of the effect.',
        '- This fighter only (no Target).',
        '- The Hitbox Viewer follows the variable form (SET_FLOAT to 0x0F000098), not this command.',
        '- Kirby\'s Overdrive uses the same value.',
        '',
        NEEDS,
    ],
    'Track_Target': [
        '## How it works',
        'Makes the object running the script (a fighter, or a projectile in its own script) home in on the nearest '
        'other fighter for Frames frames: every frame its direction turns toward the target by up to TurnRate '
        'degrees and it moves at Speed. It runs right after the object\'s script each frame it moves (not in hitlag).',
        '',
        '## Parameters in practice',
        '- Frames: how long. -1 = until stopped (Track_Target with Frames=0, or SET_FLOAT 0 to TRACK_FRAMES, '
        '0x0F000331, or the object being set up again). 0 stops it now.',
        '- Speed: travel speed. 0 keeps the current speed and only turns it.',
        '- TurnRate: degrees per frame. 0 (or 180 and up) points straight at the target every frame (a hard homing).',
        '- Range: only targets within this X/Y distance; 0 = any. With nobody in range it keeps going as it was.',
        '- Mode (bits, add them): 1 horizontal only (ignore height), 2 fighters turn to face the target, 4 no gravity '
        'while tracking (fighters). E.g. 6 = face it and fly level.',
        '- TargetOwner 1: a projectile may also go for the fighter who fired it (normally skipped).',
        '- TargetTeammates 1: teammates count too (normally a fighter this object couldn\'t hit because of teams is '
        'skipped).',
        '',
        '## Projectiles',
        '- Steers the projectile\'s own movement (its first kinetic energy, the one its MSC sets when fired); gravity '
        'stays as it was, so give a falling projectile enough Speed.',
        '- A reflected projectile goes back at the fighter who fired it, at any distance (Range doesn\'t apply); if '
        'that fighter is gone, at the nearest other fighter than the reflector.',
        '- Untested in game: projectiles whose movement isn\'t their first energy won\'t turn.',
        '',
        '## Fighters',
        '- Sets their X and Y speed every frame (X as Add / Set_Momentum does, no braking; Y through gravity\'s '
        'energy). Gravity keeps acting (a slow track sags) unless Mode has 4; nothing is left over when it ends.',
        '- Works in the air; on the ground the fighter\'s status may move it its own way.',
        '',
        '## Gotchas',
        '- Read the frames left with TRACK_FRAMES (0x0F000331); compare it to react when tracking ends.',
        '- The target is picked again every frame: with several fighters it switches to whoever is nearest.',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Last_Hit_Get': [
        '## How it works',
        'Stores a player slot (1-8; 0 = none) in a float variable:',
        '- Which 0: the last fighter this one hit (its current attack\'s newest hit; once the attack is over, a '
        'fighter whose last attacker is this one). The same fighter is Target 2 of the other commands.',
        '- Which 1: the last fighter that hit this one (the game\'s own record, the player number it keeps for the hit '
        'effects\' colour, so its projectiles count). Target 11 of the other commands.',
        '- Which 2 (new in exe_v46k): the fighter this attack hit: the current attack\'s newest hit only, 0 before it '
        'hits and once the attack is over (no fallback, unlike Which 0). Target 12 of the other commands.',
        '',
    ] + VARS + [
        '',
        '## Gotchas',
        '- You rarely need the slot itself: Target 2 / 11 act on these fighters directly. The slot is for keeping '
        'who it was (the next hit may be on someone else), for the SLOTn_ position / shared variables, or for '
        'comparing with Target_Slot_Get.',
        '- From an article\'s script it finds nobody (0).',
        '- Unconfirmed: what "hit last" holds before the fighter\'s first hit (slot 1 or none).',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Target_Slot_Get': [
        '## How it works',
        'Stores which player slot (1-8) a target is in a float variable; 0 = none, or not a fighter. Target 0 gives '
        'this fighter\'s own slot.',
        '',
    ] + TARGETS + [''] + VARS + [
        '',
        '## Gotchas',
        '- A player slot number n is Target 2 + n of the other commands and the SLOTn_ variables (POS_SLOTn_X, '
        'SLOTn_SHARED_k, ...).',
        '',
        NOT_VIEWER,
        NEEDS,
    ],
    'Thread_Start': [
        '## How it works',
        'Thread_Start(ID, Flags){ ... }: the commands in the block run on their own, frame by frame, while the script '
        'goes on past the block (the script itself jumps over it). Any command works inside: FRAME, WAIT, True / '
        'Else, loops, hitboxes, effects, sounds, CALL.',
        '- The thread\'s first frame is the frame after Thread_Start; FRAME inside counts from the thread\'s start.',
        '- It runs 1 frame per game frame, whatever the animation\'s speed.',
        '- It keeps running after the animation ends or changes, and while the character is KO\'d.',
        '- It ends at the end of its block, at Thread_Stop(ID), or when the object is set up again (a projectile\'s '
        'next use).',
        '',
        '## Parameters in practice',
        '- Offset: words to the end of the block; Sm4shCommand works it out from the braces (write 0).',
        '- ID: any number of yours. Thread_Start with an ID that is already running restarts that thread.',
        '- Flags: bit 1 = keep running during hitlag (normally the thread pauses while the object is in hitlag).',
        '',
        '## Gotchas',
        '- Up to 32 threads at once, across all objects.',
        '- Hitboxes made by a thread while the fighter is in a KO status may be ignored by the game.',
        '- Kirby: don\'t leave a thread running in a copy ability\'s script when Kirby can lose the copy: the script '
        'may be unloaded with it and the game would crash.',
        '- Sm4shCommand ends the block with a Script_End when it compiles (and hides it when it decompiles); older '
        'versions (before v1.4.6) cut the script at that Script_End when the file was opened again.',
        '- Hitbox Viewer: the block runs on its own from the frame after Thread_Start, alongside the script.',
        '- Untested in game: whether a respawn counts as "set up again" and ends the threads.',
        '- Effects: in-game test v3, a thread\'s Graphic_Effect stars were drawn for all its 60 frames (the taunt '
        'outlasted them, so whether they show after the move has ended is untested). Graphic_Effect is the one effect command with a '
        'switch that can refuse it (the fighter\'s EffectModule bytes +0x9F / +0xA0): it is the game\'s FOOT_EFFECT, '
        'meant for ground dust, and in game it is refused while the fighter is in the air (Byleth v11: his catch '
        'effects in an air status never showed). Graphic_Effect2, External_Graphic and the EFFECT_ commands have no such switch, so they are the '
        'safest choice for effects that must show (Example 4).',
        '',
        '## What changed in exe_v46m (threads run on fighters)',
        '- Before exe_v46m no thread ever ran in game: Thread_Start registered it, but the per-frame runner skipped '
        'every object. The runner checked where the game keeps the object it was handed, and the game keeps it on '
        'its update thread\'s stack, which in Cemu lies outside the range the check allowed. Only the emulated tests '
        'ever ran a thread. exe_v46m takes that stack slot: fighters\', projectiles\' and items\' threads run.',
        '- Nothing else changed: same timing (from the frame after Thread_Start, once per frame the object is '
        'updated, before that frame\'s status change and script), same hitlag rule (Flags 1), same ends.',
        '- On a frame the game skips for every fighter (the whole fighter update is skipped: its script doesn\'t '
        'run either), the thread waits too.',
        '- A thread a fighter started before exe_v46m was never run; scripts written around that (God Fist v5+: no '
        'threads) don\'t change.',
        '',
        NEEDS,
    ],
    'Thread_Stop': [
        '## How it works',
        'Stops this object\'s thread with that ID (the ID given to Thread_Start); -1 stops every thread of this '
        'object. Stopping a thread that isn\'t running does nothing.',
        '',
        '## Gotchas',
        '- Called from inside the thread it stops, the thread finishes the current frame first (the rest of that '
        'frame\'s commands still run).',
        '- Only this object\'s threads: a projectile\'s threads are the projectile\'s.',
        '- Threads also end on their own at the end of their block: Thread_Stop is for ending one early (the move was '
        'cancelled, the fighter was hit, ...).',
        '',
        NEEDS,
    ],
}

# --- examples (Events.cfg "Example:" lines; Insert Example adds them all) -------------------------------------------
EXAMPLES = {
    'Extra_Special_Hitbox': [
        '// Example 1: a 12% hit: half the hitstun, the opponent frozen 20 frames, (almost) no DI',
        'FRAME(Frames=5)',
        _hitbox('Extra_Special_Hitbox', HitstunMul=0.5, HitstopFrames=20, DIMul=0.001),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: a multi-hit (IDs 0 and 1 every 4 frames) that holds the opponent: 2 frames more hitstun and',
        '// no DI on each hit, then a launcher with 1.3x hitstun and a heavy freeze on both fighters',
        'FRAME(Frames=4)',
        'Set_Loop(Iterations=4){',
        '    ' + _hitbox('Extra_Special_Hitbox', Damage=1.5, Angle=80, KBG=20, BKB=20, Size=4, Z=8, Hitlag=0.5,
                         SFXLevel=0, HitstunMul=-2, DIMul=0.001),
        '    ' + _hitbox('Extra_Special_Hitbox', ID=1, Damage=1.5, Angle=80, KBG=20, BKB=20, Size=6, Z=14,
                         Hitlag=0.5, SFXLevel=0, HitstunMul=-2, DIMul=0.001),
        '    WAIT(Frames=2)',
        '    Remove_All_Hitboxes()',
        '    Hit_Log_Clear(Part=0)',
        '    WAIT(Frames=2)',
        '    Goto(Offset=0)',
        '}',
        _hitbox('Extra_Special_Hitbox', Damage=6, Angle=45, KBG=130, BKB=50, Size=7, Z=10, SFXLevel=2,
                HitstunMul=1.3, HitstopMul=1.5, SelfHitstopMul=1.5),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 3: a stronger sweet spot only if special is still held on frame 10',
        'FRAME(Frames=10)',
        'Input_Compare(Target=0, Input=1, Method=0, Value=1)',
        'True(Offset=0){',
        '    ' + _hitbox('Extra_Special_Hitbox', Damage=18, KBG=95, BKB=60, Size=6, SFXLevel=2, HitstopFrames=16,
                         SelfHitstopFrames=12),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Special_Hitbox', Damage=11, Size=5),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 4 (exe_v43): a hit launched the way the control stick points on frame 8. STICK_ANGLE is the',
        '// stick\'s angle along the fighter\'s facing (0 forward, 90 up, 180 back, 270 down), so it works facing',
        '// either way. (With the stick in neutral it reads 0: forward.)',
        'FRAME(Frames=8)',
        _hitbox('Extra_Special_Hitbox', Damage=10, Angle='STICK_ANGLE', KBG=80, BKB=50, Size=6, Z=8),
        'WAIT(Frames=4)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 5 (exe_v43): the same, but the angle follows the stick every frame while the hitbox is out',
        '// (|FOLLOW), and a neutral stick sends straight up instead (STICK_LEN: how far the stick is pushed)',
        'FRAME(Frames=8)',
        'Float_Var_Compare(Variable=STICK_LEN, Method=5, Value=0.3)',
        'True(Offset=0){',
        '    ' + _hitbox('Extra_Special_Hitbox', Damage=10, Angle='STICK_ANGLE|FOLLOW', KBG=80, BKB=50, Size=6, Z=8),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Extra_Special_Hitbox', Damage=10, Angle=90, KBG=80, BKB=50, Size=6, Z=8),
        '}',
        'WAIT(Frames=10)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 6 (exe_v43): launch along the fighter\'s current rotation. Rotation_Get stores it in VAR_1',
        '// (degrees; Axis 0 = about X: a fighter\'s forward tilt, as Rotation_Set\'s X), and the hitbox takes',
        '// VAR_1 as its angle. (Angle=ROT_X does the same without the variable; Angle=ROT_X|NEG takes minus it:',
        '// tilted 30 degrees forward, nose down, launches 30 degrees down, 330.)',
        'FRAME(Frames=6)',
        'Rotation_Get(Target=0, Axis=0, Variable=VAR_1)',
        _hitbox('Extra_Special_Hitbox', Damage=9, Angle='VAR_1', KBG=90, BKB=40, Size=5, Z=7),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 7 (exe_v43): a hitbox that grows while special is held: damage 4% to 14% and size 3 to 7 over',
        '// 20 frames (New_Vars charge / reach; SUB_FLOAT_2 of a negative step adds). |FOLLOW reads them again every',
        '// frame while the hitbox is out',
        'New_Var(Name=charge, Type=float, Initial=4, Scope=move)',
        'New_Var(Name=reach, Type=float, Initial=3, Scope=move)',
        'SET_FLOAT(Value=-0.5, Variable=VAR_2)',
        'SET_FLOAT(Value=-0.2, Variable=VAR_3)',
        'FRAME(Frames=5)',
        _hitbox('Extra_Special_Hitbox', Damage='charge|FOLLOW', Angle=45, KBG=90, BKB=50, Size='reach|FOLLOW', Z=8),
        'Set_Loop(Iterations=20){',
        '    Input_Compare(Target=0, Input=1, Method=0, Value=1)',
        '    True(Offset=0){',
        '        SUB_FLOAT_2(Variable=charge, SourceVariable=VAR_2)',
        '        SUB_FLOAT_2(Variable=reach, SourceVariable=VAR_3)',
        '    }',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Remove_All_Hitboxes()',
        '',
        '// Example 8 (exe_v46z_ui11 and later): a long-lived Extra hitbox. A drill held out for 90 frames, put out',
        '// once: every hit of it, the last as the first, gives 3 frames more hitstun and no DI, however many other',
        '// Extra commands run meanwhile (other fighters\' multi-hits, projectiles). Hit_Log_Clear lets it hit again',
        '// every 6 frames without re-issuing it. (Older executables: the extras could be gone after 128 other Extra',
        '// commands in the match; there, re-issue the hitbox inside the loop instead.)',
        'FRAME(Frames=10)',
        _hitbox('Extra_Special_Hitbox', Damage=1.2, Angle=361, KBG=15, BKB=25, Size=5, Z=9, Hitlag=0.4, SFXLevel=0,
                HitstunMul=-3, DIMul=0.001),
        'Set_Loop(Iterations=15){',
        '    WAIT(Frames=6)',
        '    Hit_Log_Clear(Part=0)',
        '    Goto(Offset=0)',
        '}',
        'Remove_All_Hitboxes()',
        '',
        '// Example 9 (changed in exe_v46z_ui13 / gkb24: KBMin, KBMax at the end): a launcher whose knockback stays',
        '// between 60 and 110 whatever the percent, weight or rage: at 0% it still pops the victim into tumble range',
        '// for a follow-up, at 150% it doesn\'t KO. The six extras stay 0 (x1); the two limits come last',
        'FRAME(Frames=6)',
        _hitbox('Extra_Special_Hitbox', Damage=9, Angle=85, KBG=90, BKB=45, Size=6, Y=10, Z=4, KBMin=60, KBMax=110),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 10: a KBMax from a variable: the cap rises with a charge kept in a New_Var (read when the hitbox',
        '// is made), and the same hit without the limits for comparison (47 parameters, as in older executables)',
        'New_Var(Name=kbcap, Type=float, Initial=70, Scope=move)',
        'FRAME(Frames=12)',
        _hitbox('Extra_Special_Hitbox', ID=0, Damage=14, Angle=40, KBG=100, BKB=50, Size=7, Z=9, HitstunMul=1.1,
                KBMin=0, KBMax='kbcap'),
        'WAIT(Frames=2)',
        _hitbox('Extra_Special_Hitbox', ID=0, Damage=14, Angle=40, KBG=100, BKB=50, Size=7, Z=9, HitstunMul=1.1),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
    ],
    'Extra_Extended_Special_Hitbox': [
        '// Example 1: a sword swing as a capsule from (0, 8, 6) to (0, 8, 14): half the hitstun, a 20-frame freeze',
        '// on the opponent, no DI',
        'FRAME(Frames=5)',
        _hitbox('Extra_Extended_Special_Hitbox', HitstunMul=0.5, HitstopFrames=20, DIMul=0.001),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: a long beam on the hand bone (Bone=0x1C here: use your fighter\'s) whose tip is a sweet',
        '// spot: double DI on the sour part, 1.5x hitstun and a longer freeze for the attacker on the tip',
        'FRAME(Frames=12)',
        _hitbox('Extra_Extended_Special_Hitbox', ID=0, Bone='0x1C', Damage=8, Angle=50, KBG=80, BKB=40, Size=3, X=0,
                Y=0, Z=0, X2=0, Y2=0, Z2=20, DIMul=2),
        _hitbox('Extra_Extended_Special_Hitbox', ID=1, Bone='0x1C', Damage=15, Angle=40, KBG=90, BKB=50, Size=4,
                X=0, Y=0, Z=20, X2=0, Y2=0, Z2=26, SFXLevel=2, HitstunMul=1.5,
                SelfHitstopFrames=14),
        'WAIT(Frames=4)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 3 (exe_v43): a long sweep that launches the way the C-stick points on screen, followed every',
        '// frame (CSTICK_ANGLE_RAW is 0 = right, 90 = up whichever way the fighter faces; |WORLD turns it into the',
        '// hitbox\'s angle for the facing: the same as CSTICK_ANGLE)',
        'FRAME(Frames=10)',
        _hitbox('Extra_Extended_Special_Hitbox', Damage=11, Angle='CSTICK_ANGLE_RAW|WORLD|FOLLOW', KBG=85, BKB=45,
                Size=4, Z=4, Z2=18),
        'WAIT(Frames=6)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 4 (changed in exe_v46z_ui13 / gkb24: KBMin, KBMax at the end): a sword whose sweet tip never',
        '// sends past 140 knockback (a reliable combo starter at any percent) and whose sour base always gives at',
        '// least 50 (it never leaves the victim in front of the attacker)',
        'FRAME(Frames=8)',
        _hitbox('Extra_Extended_Special_Hitbox', ID=0, Damage=7, Angle=70, KBG=70, BKB=45, Size=3.5, Z=3, Z2=10,
                KBMin=50, KBMax=0),
        _hitbox('Extra_Extended_Special_Hitbox', ID=1, Damage=13, Angle=50, KBG=95, BKB=50, Size=4, Z=10, Z2=16,
                SFXLevel=2, HitstunMul=1.2, KBMin=0, KBMax=140),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
    ],
    'Hit_Check': [
        '// Example 1: a jump cancel on hit or on shield (MSC\'s AttackModule(0x2727, 6)), from frame 20',
        'FRAME(Frames=20)',
        'Hit_Check(Target=0, When=0, Kinds=6)',
        'True(Offset=0){',
        '    Input_Set(Target=0, Input=2, Value=2)',
        '}',
        '',
        '// Example 2: a follow-up only when the first hit landed on a body, not a shield',
        'FRAME(Frames=6)',
        _hitbox('Hitbox', Damage=5, Angle=80, KBG=30, BKB=60, Size=5, Z=8),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    FRAME(Frames=14)',
        '    ' + _hitbox('Hitbox', Damage=9, Angle=45, KBG=110, BKB=50, Size=7, Y=12, Z=10),
        '    WAIT(Frames=3)',
        '    Remove_All_Hitboxes()',
        '}',
        'Else(Offset=0){',
        '    // whiffed or shielded: a longer ending',
        '    Set_Frame_Duration(Speed=1.5)',
        '}',
        '',
        '// Example 3: react on the very frame the hitbox connects (test every frame while it\'s out)',
        'FRAME(Frames=8)',
        _hitbox('Hitbox', Damage=10, Size=6, Z=9),
        'Set_Loop(Iterations=4){',
        '    Hit_Check(Target=0, When=1, Kinds=2)',
        '    True(Offset=0){',
        '        Graphic_Effect(Graphic=0x1000017, Bone=0, X=0, Y=8, Z=9, XRot=0, YRot=0, ZRot=0, Size=0.6, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)',
        '    }',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Remove_All_Hitboxes()',
    ],
    'Hit_Get': [
        '// Example 1: different endings for hit, shield and whiff',
        'FRAME(Frames=18)',
        'Hit_Get(Target=0, When=0, Variable=VAR_0)',
        '// VAR_0: 2 hit a hurtbox, 4 hit a shield, 6 both, 0 nothing',
        'Float_Var_Compare(Variable=VAR_0, Method=0, Value=4)',
        'True(Offset=0){',
        '    // only a shield: a slower, punishable ending (each script frame lasts 1.4 game frames)',
        '    Set_Frame_Duration(Speed=1.4)',
        '}',
        'Float_Var_Compare(Variable=VAR_0, Method=0, Value=2)',
        'True(Offset=0){',
        '    // a clean hit: a faster ending',
        '    Set_Frame_Duration(Speed=0.8)',
        '}',
        '',
        '// Example 2: did the nearest opponent\'s attack hit anything since its move started?',
        'Hit_Get(Target=1, When=0, Variable=VAR_1)',
        'Float_Var_Compare(Variable=VAR_1, Method=3, Value=2)',
    ],
    'Hit_Reset': [
        '// Example: two hitboxes, and a bonus only if the SECOND one connects',
        'FRAME(Frames=5)',
        _hitbox('Hitbox', Damage=4, Angle=70, KBG=40, BKB=40, Size=5, Z=8),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '// forget the first hit (SELF_HIT back to 0)',
        'Hit_Reset()',
        'FRAME(Frames=20)',
        _hitbox('Hitbox', Damage=9, Angle=45, KBG=100, BKB=40, Size=6, Y=10, Z=10),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        'Float_Var_Compare(Variable=SELF_HIT, Method=0, Value=1)',
        'True(Offset=0){',
        '    // the second hitbox connected: freeze the fighter it hit for 10 more frames',
        '    Hitstop_Set(Target=2, Frames=10, Shake=1)',
        '}',
        '// (Hit_Check(Target=0, When=0, Kinds=2) reads the same flag, with the kinds)',
    ],
    'Hit_Log_Clear': [
        '// Example 1: a second wave of the same hitboxes (Part 0) that can hit the fighters the first one hit',
        'FRAME(Frames=5)',
        _hitbox('Special_Hitbox', Damage=5, Angle=80, KBG=30, BKB=50, Size=8),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        'FRAME(Frames=20)',
        'Hit_Log_Clear(Part=0)',
        _hitbox('Special_Hitbox', Damage=7, Angle=45, KBG=100, BKB=50, Size=9),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: a lingering field that hits every 6 frames, every part cleared each time',
        'FRAME(Frames=10)',
        'Set_Loop(Iterations=5){',
        '    Hit_Log_Clear(Part=-1)',
        '    ' + _hitbox('Hitbox', Damage=2, Angle=90, KBG=10, BKB=30, Size=12, Y=6, Z=0, SFXLevel=0),
        '    WAIT(Frames=2)',
        '    Remove_All_Hitboxes()',
        '    WAIT(Frames=4)',
        '    Goto(Offset=0)',
        '}',
    ],
    'Status_Get': [
        '// Example 1: a command grab-style bonus if the nearest opponent is shielding (status 0x1C, Guard)',
        'FRAME(Frames=6)',
        'Status_Get(Target=1, Variable=VAR_0)',
        'Float_Var_Compare(Variable=VAR_0, Method=0, Value=0x1C)',
        'True(Offset=0){',
        '    Status_Set(Target=1, Status=0x59)',
        '}',
        '',
        '// Example 2: is the last fighter hit in tumble (0x47 DamageFly)?',
        'Status_Get(Target=2, Variable=VAR_1)',
        'Float_Var_Compare(Variable=VAR_1, Method=0, Value=0x47)',
    ],
    'Status_Set': [
        '// Example 1 (exe_v46z_ui12 and later): a hit that shield-breaks the fighter it hit (0x59 = the shield break',
        '// launch), set the frame the hit is known: it sticks (the hit\'s damage status becomes 0x59). Before ui12 this',
        '// was overwritten by the hit\'s damage status: see Example 3',
        'FRAME(Frames=10)',
        _hitbox('Hitbox', Damage=8, Angle=361, KBG=100, BKB=40, Size=5, Z=8),
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Status_Set(Target=2, Status=0x59)',
        '}',
        '',
        '// Example 2: end this move early in the air: fall (0xE) if this fighter is airborne (situation 2)',
        'FRAME(Frames=25)',
        'Input_Compare(Target=0, Input=22, Method=0, Value=2)',
        'True(Offset=0){',
        '    Status_Set(Target=0, Status=0xE)',
        '}',
        '',
        '// Example 3 (any executable; what ui11 and older need): wait out the hitlag first (about 8 frames for an 8%',
        '// hit), so the hit\'s own damage status is already in and is replaced',
        'FRAME(Frames=10)',
        _hitbox('Hitbox', Damage=8, Angle=361, KBG=100, BKB=40, Size=5, Z=8),
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    WAIT(Frames=9)',
        '    Status_Set(Target=2, Status=0x59)',
        '}',
        '',
        '// Example 4 (status_trail v2: changed): freeze, then free the frozen fighter (0x46 Damage) and launch it with a',
        '// 12% hit the same frame. 0x46 is a damage reaction, so it isn\'t held: the launcher\'s own DamageFly stands',
        '// and the fighter flies normally (ui12 - Giga Mac v23 held the 0x46 over the launch)',
        'FRAME(Frames=15)',
        _hitbox('Hitbox', Damage=4, Angle=361, KBG=40, BKB=30, Size=6, Z=9, Effect=4),
        'FRAME(Frames=18)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=-18, Variable=LASTHIT_OFFSET_X)',
        '    SET_FLOAT(Value=4, Variable=LASTHIT_OFFSET_Y)',
        '    Status_Set(Target=2, Status=0x46)',
        '}',
        _hitbox('Special_Hitbox', Damage=12, Angle=361, KBG=80, BKB=60, Size=7, Z=9),
        'FRAME(Frames=21)',
        'Remove_All_Hitboxes()',
    ],
    'Hitstun_Get': [
        '// Example: a follow-up only if the fighter just hit still has more than 15 hitstun frames left',
        'FRAME(Frames=24)',
        'Hitstun_Get(Target=2, What=0, Variable=VAR_0)',
        'Float_Var_Compare(Variable=VAR_0, Method=5, Value=15)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=6, Angle=80, KBG=60, BKB=60, Size=6, Y=12, Z=6),
        '    WAIT(Frames=2)',
        '    Remove_All_Hitboxes()',
        '}',
        '',
        '// the hitstun the last fighter hit was given by its last hit',
        'Hitstun_Get(Target=2, What=1, Variable=VAR_1)',
    ],
    'Hitstun_Set': [
        '// Example 1 (exe_v46z_ui12 and later): a weak poke whose victim can act right after the hitlag: no hitstun,',
        '// set the frame the hit is known. It sticks: the hitstun the hit\'s damage status sets is replaced by 0.',
        '// Before ui12 the hit\'s own hitstun overwrote it: see Example 3',
        'FRAME(Frames=4)',
        _hitbox('Hitbox', Damage=3, Angle=361, KBG=20, BKB=20, Size=4, Z=7, SFXLevel=0),
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Hitstun_Set(Target=2, Frames=0)',
        '}',
        '',
        '// Example 2: lock the fighter in player slot 2 in hitstun for 30 more frames',
        'Hitstun_Set(Target=4, Frames=30)',
        '',
        '// Example 3 (any executable; what ui11 and older need): wait out the hitlag (about 6 frames for a 3% hit),',
        '// then end the hitstun',
        'FRAME(Frames=4)',
        _hitbox('Hitbox', Damage=3, Angle=361, KBG=20, BKB=20, Size=4, Z=7, SFXLevel=0),
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    WAIT(Frames=7)',
        '    Hitstun_Set(Target=2, Frames=0)',
        '}',
    ],
    'Hitstop_Set': [
        '// Example 1: a dramatic freeze on the fighter just hit, 8 frames, shaking',
        'FRAME(Frames=12)',
        _hitbox('Hitbox', Damage=14, Angle=361, KBG=95, BKB=50, Size=6, Z=9),
        'WAIT(Frames=1)',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Hitstop_Set(Target=2, Frames=8, Shake=1)',
        '    // and freeze this fighter still for 4 frames',
        '    Hitstop_Set(Target=0, Frames=4, Shake=0)',
        '}',
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
    ],
    'Damage_Get': [
        '// Example: a finisher that only launches hard at 100% or more',
        'FRAME(Frames=14)',
        'Damage_Get(Target=1, Variable=VAR_0)',
        'Float_Var_Compare(Variable=VAR_0, Method=3, Value=100)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=16, Angle=40, KBG=110, BKB=60, Size=7, Z=10, SFXLevel=2),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=10, Angle=70, KBG=70, BKB=50, Size=7, Z=10),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
    ],
    'Damage_Set': [
        '// Example 1: heal the last fighter that hit this one completely',
        'Damage_Set(Target=11, Percent=0)',
        '',
        '// Example 2: a fixed 50% on the fighter just hit, if the move connected',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Damage_Set(Target=2, Percent=50)',
        '}',
        '',
        '// Example 3: heal this fighter by 10% and add 5% to the nearest opponent (Damage_Set only takes a fixed',
        '// number: amounts go through the damage variables; SUB_FLOAT_2 subtracts the source variable)',
        'SET_FLOAT(Value=10, Variable=VAR_0)',
        'SUB_FLOAT_2(Variable=SELF_DAMAGE, SourceVariable=VAR_0)',
        'SET_FLOAT(Value=-5, Variable=VAR_1)',
        'SUB_FLOAT_2(Variable=OPP_DAMAGE, SourceVariable=VAR_1)',
    ],
    'Body_State_Set': [
        '// Example 1: intangible for the first 10 frames of the move',
        'FRAME(Frames=1)',
        'Body_State_Set(Target=0, State=0, Frames=10)',
        '',
        '// Example 2: invincible (hits connect but do nothing) for 20 frames from frame 5',
        'FRAME(Frames=5)',
        'Body_State_Set(Target=0, State=1, Frames=20)',
        '',
        '// Example 3: give the fighter just hit 30 frames of intangibility (a "mercy" window)',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Body_State_Set(Target=2, State=0, Frames=30)',
        '}',
    ],
    'Armor_Set': [
        '// Example 1: knockback armor (anything under 60 knockback) during the wind-up, then none',
        'FRAME(Frames=4)',
        'Armor_Set(Target=0, Type=2, Threshold=60)',
        'FRAME(Frames=14)',
        'Armor_Set(Target=0, Type=0, Threshold=0)',
        '',
        '// Example 2: super armor during the active frames only',
        'FRAME(Frames=15)',
        'Armor_Set(Target=0, Type=1, Threshold=0)',
        _hitbox('Hitbox', Damage=20, Angle=361, KBG=90, BKB=60, Size=8, Z=10),
        'WAIT(Frames=4)',
        'Remove_All_Hitboxes()',
        'Armor_Set(Target=0, Type=0, Threshold=0)',
        '',
        '// Example 3: shrug off hits under 8% for the rest of a charge',
        'Armor_Set(Target=0, Type=3, Threshold=8)',
    ],
    'Item_State_Set': [
        '// Example 1: the last fighter hit turns metal (the Metal Box\'s), as Hero\'s Metal Slash',
        'FRAME(Frames=9)',
        _hitbox('Hitbox', Damage=10, Size=6, Z=9),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Item_State_Set(Target=2, Code=1)',
        '}',
        '',
        '// Example 2: this fighter grows (Super Mushroom), and the camera closes in for a moment',
        'Item_State_Set(Target=0, Code=3)',
        'Item_State_Set(Target=0, Code=8)',
        'WAIT(Frames=40)',
        'Item_State_Set(Target=0, Code=9)',
    ],
    'Stage_Collision_Set': [
        '// Example: a held hit that drags the fighter it hit through the floor for 20 frames',
        '// (its status sets its own collision again, so set it every frame), then gives it back',
        'Set_Loop(Iterations=20){',
        '    Stage_Collision_Set(Target=2, Mode=0)',
        '    Position_Set(Target=2, X=0, Y=-1, Z=0, Mode=1)',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Stage_Collision_Set(Target=2, Mode=5)',
        '',
        '// the same as a thread, so it keeps going if this move ends first',
        'Thread_Start(Offset=0, ID=2, Flags=1){',
        '    Set_Loop(Iterations=20){',
        '        Stage_Collision_Set(Target=2, Mode=0)',
        '        WAIT(Frames=1)',
        '        Goto(Offset=0)',
        '    }',
        '    Stage_Collision_Set(Target=2, Mode=5)',
        '}',
    ],
    'Leave_Ground_Cancel': [
        '// Example 1: Diddy Kong\'s dash attack (AttackDash, game script) keeps cartwheeling off the stage',
        'Leave_Ground_Cancel(Enabled=0)',
        'FRAME(Frames=9)',
        'Hitbox(ID=1, Part=0, Bone=0, Damage=2, Angle=0x28, KBG=0x64, FKB=0x37, BKB=0, Size=3.5, X=0, Y=7, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, '
        'Ground/Air=0x80000003, Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'FRAME(Frames=18)',
        'Hitbox(ID=0, Part=0, Bone=0, Damage=2, Angle=0x16E, KBG=0x64, FKB=0x3E, BKB=0, Size=3.5, X=0, Y=7, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, '
        'Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'FRAME(Frames=24)',
        'Hitbox(ID=0, Part=0, Bone=0, Damage=3, Angle=0x4E, KBG=0x5A, FKB=0, BKB=0x50, Size=4.5, X=0, Y=6, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=2, SFXType=1, Ground/Air=3, '
        'Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: goes on in the air only if lifted (it still stops at edges); normal again from frame 20',
        'Leave_Ground_Cancel(Enabled=2)',
        'FRAME(Frames=20)',
        'Leave_Ground_Cancel(Enabled=1)',
    ],
    'Gravity_Set': [
        '// Example 1: Diddy Kong\'s dash attack (AttackDash, game script) cartwheels off the stage and floats down',
        '// (gravity 0.02 instead of 0.105, falling at most 0.6 instead of 1.75)',
        'Leave_Ground_Cancel(Enabled=0)',
        'Gravity_Set(Accel=0.02, MaxFall=0.6, Mode=0)',
        'FRAME(Frames=9)',
        'Hitbox(ID=1, Part=0, Bone=0, Damage=2, Angle=0x28, KBG=0x64, FKB=0x37, BKB=0, Size=3.5, X=0, Y=7, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, '
        'Ground/Air=0x80000003, Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'FRAME(Frames=18)',
        'Hitbox(ID=0, Part=0, Bone=0, Damage=2, Angle=0x16E, KBG=0x64, FKB=0x3E, BKB=0, Size=3.5, X=0, Y=7, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, '
        'Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        'FRAME(Frames=24)',
        'Hitbox(ID=0, Part=0, Bone=0, Damage=3, Angle=0x4E, KBG=0x5A, FKB=0, BKB=0x50, Size=4.5, X=0, Y=6, Z=8.5, '
        'Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=2, SFXType=1, Ground/Air=3, '
        'Direct/Indirect=1, Type=6)',
        'WAIT(Frames=1)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: a floaty aerial: half the fighter\'s own gravity and max fall from frame 6, its own again at 30',
        'FRAME(Frames=6)',
        'Gravity_Set(Accel=0.5, MaxFall=0.5, Mode=1)',
        'FRAME(Frames=30)',
        'Gravity_Set(Accel=-1, MaxFall=-1, Mode=0)',
        '',
        '// Example 3: a hover special: a rise slows to a stop and the fall stops at once (no fast fall), then from',
        '// frame 40 a heavy drop (gravity 0.2, max fall 3)',
        'Gravity_Set(Accel=0.03, MaxFall=0, Mode=6)',
        'FRAME(Frames=40)',
        'Gravity_Set(Accel=0.2, MaxFall=3, Mode=0)',
        '',
        '// Example 4: only if the fighter isn\'t already floaty (its gravity in effect under 0.05: leave it)',
        'Float_Var_Compare(Variable=GRAVITY, Method=3, Value=0.05)',
        'True(Offset=0){',
        '    Gravity_Set(Accel=0.03, MaxFall=1, Mode=0)',
        '}',
    ],
    'New_Var': [
        '// Example 1: a charge counter (Scope=move: 0 at every use of the move). Counts the frames special is held',
        '// from frame 5 to 34, then a stronger hitbox if it was held for 20 of them',
        'New_Var(Name=charge, Type=int, Initial=0, Scope=move)',
        'FRAME(Frames=5)',
        'Set_Loop(Iterations=30){',
        '    Input_Compare(Target=0, Input=1, Method=0, Value=1)',
        '    True(Offset=0){',
        '        INC_INT(Variable=charge)',
        '    }',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Int_Var_Compare(Variable=charge, Method=3, Value=20)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=18, BKB=60, Size=7, Z=9),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=10, Size=5, Z=8),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: every third use of this move is stronger (Scope=object: the count is kept between uses,',
        '// until the fighter is KO\'d)',
        'New_Var(Name=uses, Type=int, Initial=0, Scope=object)',
        'INC_INT(Variable=uses)',
        'FRAME(Frames=10)',
        'Int_Var_Compare(Variable=uses, Method=3, Value=3)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=16, BKB=60, Size=6, Z=8),
        '    SET_INT(Value=0, Variable=uses)',
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=8, Size=5, Z=8),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 3: float variables with the target commands: how far the move has risen since it started',
        'New_Var(Name=start_y, Initial=0, Scope=move)',
        'New_Var(Name=now_y, Initial=0, Scope=move)',
        'Position_Get(Target=0, Axis=1, Variable=start_y)',
        'FRAME(Frames=20)',
        'Position_Get(Target=0, Axis=1, Variable=now_y)',
        '// now_y - start_y (SUB_FLOAT_2: Variable -= SourceVariable)',
        'SUB_FLOAT_2(Variable=now_y, SourceVariable=start_y)',
        'Float_Var_Compare(Variable=now_y, Method=5, Value=15)',
        'True(Offset=0){',
        '    // risen more than 15 units: a meteor hitbox',
        '    ' + _hitbox('Hitbox', Damage=12, Angle=270, BKB=30, Size=6, Y=2, Z=4),
        '}',
        '',
        '// Example 4: a hit counter kept on the fighter for the stock (game script of any move that should count),',
        '// read in another script, e.g. the up special\'s, which declares it too (the same name: the same slot)',
        'New_Var(Name=hits_landed, Type=int, Initial=0)',
        'FRAME(Frames=12)',
        _hitbox('Hitbox', Damage=6, Size=5, Z=8),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    INC_INT(Variable=hits_landed)',
        '}',
        '',
        '// Example 5: the same variable with a fixed slot (so MSC can use WorkModuleF(0, 0x0F000385)), as a float',
        'New_Var(Name=power, Type=float, Initial=1, Scope=object, Slot=5)',
        'SET_FLOAT(Value=1.5, Variable=power)',
    ],
    'Input_Compare': [
        '// Example 1: on frame 12, a stronger hitbox if special is still held',
        'FRAME(Frames=12)',
        'Input_Compare(Target=0, Input=1, Method=0, Value=1)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=14, BKB=50, Size=6, Z=8),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=9, Size=5, Z=8),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: a follow-up if attack is PRESSED (input 8) any time in frames 20-29',
        '// (VAR_0 keeps its value from the last time: clear it first)',
        'SET_FLOAT(Value=0, Variable=VAR_0)',
        'FRAME(Frames=20)',
        'Set_Loop(Iterations=10){',
        '    Input_Compare(Target=0, Input=8, Method=0, Value=1)',
        '    True(Offset=0){',
        '        SET_FLOAT(Value=1, Variable=VAR_0)',
        '    }',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Float_Var_Compare(Variable=VAR_0, Method=0, Value=1)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=7, Angle=80, KBG=70, BKB=50, Size=6, Y=12, Z=6),
        '    WAIT(Frames=2)',
        '    Remove_All_Hitboxes()',
        '}',
        '',
        '// Example 3: the stick held forward past halfway (Method 5: >), or down (stick Y < -0.5)',
        'Input_Compare(Target=0, Input=16, Method=5, Value=0.5)',
        'Input_Compare(Target=0, Input=17, Method=4, Value=-0.5)',
    ],
    'Input_Get': [
        '// Example 1: remember the stick\'s height at the start of the move, aim the hitbox with it later',
        'FRAME(Frames=1)',
        'Input_Get(Target=0, Input=17, Variable=VAR_0)',
        'FRAME(Frames=10)',
        'Float_Var_Compare(Variable=VAR_0, Method=5, Value=0.3)',
        'True(Offset=0){',
        '    // stick was up: an upward-angled hit',
        '    ' + _hitbox('Hitbox', Damage=9, Angle=70, Size=6, Y=14, Z=7),
        '}',
        'Else(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=9, Angle=40, Size=6, Y=8, Z=9),
        '}',
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        '',
        '// Example 2: the nearest opponent\'s shield HP (input 26) and situation (22: 0 ground, 1 ledge, 2 air)',
        'Input_Get(Target=1, Input=26, Variable=VAR_1)',
        'Input_Get(Target=1, Input=22, Variable=VAR_2)',
    ],
    'Input_Set': [
        '// Example 1: the fighter just hit jumps (one press) and can\'t use its controller for 30 frames',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Input_Set(Target=2, Input=21, Value=1)',
        '    Input_Set(Target=2, Input=2, Value=2)',
        '}',
        'WAIT(Frames=30)',
        '// always give the controller back',
        'Input_Set(Target=2, Input=21, Value=0)',
        '',
        '// Example 2: hold this fighter\'s shield for 20 frames, then let go',
        'Input_Set(Target=0, Input=3, Value=1)',
        'WAIT(Frames=20)',
        'Input_Set(Target=0, Input=3, Value=0)',
        '',
        '// Example 3: push player 1\'s stick fully left on screen (input 32) for 15 frames, then release both sticks',
        'Input_Set(Target=3, Input=32, Value=-1)',
        'WAIT(Frames=15)',
        'Input_Set(Target=3, Input=20, Value=0)',
    ],
    'Position_Get': [
        '// Example 1: VAR_0 / VAR_1 = the nearest opponent\'s X / Y; a different move if it\'s above this fighter',
        'Position_Get(Target=1, Axis=0, Variable=VAR_0)',
        'Position_Get(Target=1, Axis=1, Variable=VAR_1)',
        'Position_Get(Target=0, Axis=1, Variable=VAR_2)',
        '// VAR_1 -= VAR_2: the height difference',
        'SUB_FLOAT_2(Variable=VAR_1, SourceVariable=VAR_2)',
        'Float_Var_Compare(Variable=VAR_1, Method=5, Value=20)',
        'True(Offset=0){',
        '    ' + _hitbox('Hitbox', Damage=8, Angle=90, Size=7, Y=18, Z=2),
        '    WAIT(Frames=3)',
        '    Remove_All_Hitboxes()',
        '}',
        '',
        '// Example 2: which way does the last fighter hit face? (1 right, -1 left)',
        'Position_Get(Target=2, Axis=3, Variable=VAR_3)',
    ],
    'Position_Set': [
        '// Example 1: a short blink: 10 forward and 5 up from where this fighter is',
        'FRAME(Frames=8)',
        'Position_Set(Target=0, X=10, Y=5, Z=0, Mode=1)',
        '',
        '// Example 2: pull the fighter just hit 2 units toward this one every frame for 10 frames',
        '// (Mode 1 moves along ITS facing: here it is assumed to face this fighter)',
        'Set_Loop(Iterations=10){',
        '    Position_Set(Target=2, X=2, Y=0, Z=0, Mode=1)',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        '',
        '// Example 3: put player 2 at the world point (0, 30, 0)',
        'Position_Set(Target=4, X=0, Y=30, Z=0, Mode=0)',
    ],
    'Rotation_Get': [
        '// Example: VAR_0 = this article\'s rotation about Z; level it out once it is tilted past 30 degrees',
        'Rotation_Get(Target=0, Axis=2, Variable=VAR_0)',
        'Float_Var_Compare(Variable=VAR_0, Method=5, Value=30)',
        'True(Offset=0){',
        '    Rotation_Set(Target=0, X=0, Y=0, Z=0)',
        '}',
    ],
    'Rotation_Set': [
        '// Example 1: in a projectile\'s script: tilt it 45 degrees about Z',
        'Rotation_Set(Target=0, X=0, Y=0, Z=45)',
        '',
        '// Example 2: make this projectile wobble (+15 / -15 degrees every 3 frames) for 36 frames, in a thread so',
        '// the script goes on (fixed angles here; since v1.7.45 they can be variables: see the |FOLLOW example)',
        'Thread_Start(Offset=0, ID=5, Flags=0){',
        '    Set_Loop(Iterations=6){',
        '        Rotation_Set(Target=0, X=0, Y=0, Z=15)',
        '        WAIT(Frames=3)',
        '        Rotation_Set(Target=0, X=0, Y=0, Z=-15)',
        '        WAIT(Frames=3)',
        '        Goto(Offset=0)',
        '    }',
        '    Rotation_Set(Target=0, X=0, Y=0, Z=0)',
        '}',
        '',
        '// Example 3: the last fighter hit back upright',
        'Rotation_Set(Target=2, X=0, Y=0, Z=0)',
        '',
        '// Example 4 (SLOT_FACE, Giga Mac v23\'s executable): turn player 2 to face left, player 3 to face right',
        'SET_FLOAT(Value=-2, Variable=SLOT_FACE)',
        'SET_FLOAT(Value=3, Variable=SLOT_FACE)',
        '',
        '// Example 5 (SLOT_FACE): the fighter this attack hit turned to face this one, on the hit frame.',
        '// VAR_0 = its player slot (0 if it hit nobody: SLOT_FACE then does nothing), VAR_1 = minus that,',
        '// VAR_2 = its X minus this fighter\'s. SLOT_FACE reads 0, so SUB_FLOAT_2 on it writes minus the source',
        'FRAME(Frames=9)',
        'Target_Slot_Get(Target=12, Variable=VAR_0)',
        'SET_FLOAT(Value=0, Variable=VAR_1)',
        'SUB_FLOAT_2(Variable=VAR_1, SourceVariable=VAR_0)',
        'Position_Get(Target=12, Axis=0, Variable=VAR_2)',
        'Position_Get(Target=0, Axis=0, Variable=VAR_3)',
        'SUB_FLOAT_2(Variable=VAR_2, SourceVariable=VAR_3)',
        'Float_Var_Compare(Variable=VAR_2, Method=5, Value=0)',
        'True(Offset=0){',
        '    // it is to this fighter\'s right: it faces left (minus its slot)',
        '    SUB_FLOAT_2(Variable=SLOT_FACE, SourceVariable=VAR_0)',
        '}',
        'Else(Offset=0){',
        '    SUB_FLOAT_2(Variable=SLOT_FACE, SourceVariable=VAR_1)',
        '}',
        '',
        '// Example 6 (SLOT_FACE): held for 20 frames in a thread (its own status would turn it back), player 1',
        '// facing right',
        'Thread_Start(Offset=0, ID=6, Flags=0){',
        '    Set_Loop(Iterations=20){',
        '        SET_FLOAT(Value=1, Variable=SLOT_FACE)',
        '        WAIT(Frames=1)',
        '        Goto(Offset=0)',
        '    }',
        '}',
    ],
    'Joint_Position_Get': [
        '// Example: VAR_0-2 = player 1\'s waist (joint 11, WaistN for most fighters); something if it\'s above Y 20',
        'Joint_Position_Get(Target=3, Joint=11, VariableX=VAR_0, VariableY=VAR_1, VariableZ=VAR_2)',
        'Float_Var_Compare(Variable=VAR_1, Method=5, Value=20)',
        'True(Offset=0){',
        '    Hitstop_Set(Target=3, Frames=6, Shake=1)',
        '}',
        '',
        '// the nearest opponent\'s waist, to place something there later',
        'Joint_Position_Get(Target=1, Joint=11, VariableX=VAR_3, VariableY=VAR_4, VariableZ=VAR_5)',
    ],
    'Motion_Get': [
        '// Example 1: VAR_0 = the animation frame the last fighter hit is on',
        'Motion_Get(Target=2, What=1, Variable=VAR_0)',
        '',
        '// Example 2: only if this fighter is still playing motion 0x5F (its animation ID: View > Show Animation IDs)',
        'Motion_Get(Target=0, What=0, Variable=VAR_1)',
        'Float_Var_Compare(Variable=VAR_1, Method=0, Value=0x5F)',
        'True(Offset=0){',
        '    // and it\'s past frame 30',
        '    Motion_Get(Target=0, What=1, Variable=VAR_2)',
        '    Float_Var_Compare(Variable=VAR_2, Method=5, Value=30)',
        '    True(Offset=0){',
        '        Set_Frame_Duration(Speed=0.5)',
        '    }',
        '}',
    ],
    'Motion_Set': [
        '// Example 1: play motion 0x5F from frame 10 at half speed',
        'Motion_Set(Target=0, Motion=0x5F, Frame=10, Rate=0.5)',
        '',
        '// Example 2: keep the current animation: skip to frame 20 (rate unchanged)',
        'Motion_Set(Target=0, Motion=-1, Frame=20, Rate=0)',
        '',
        '// Example 3 (Fox, any move\'s game script): from frame 20 play FallSpecial (0x2A, a common kind) at half'
        ' speed. The rest of this script never runs: FallSpecial\'s own script takes over (exe_v46j: cleanly)',
        'FRAME(Frames=20)',
        'Motion_Set(Target=0, Motion=0x2A, Frame=0, Rate=0.5)',
        '',
        '// Example 4 (Link\'s AirCatch, from frame 11): helpless special fall is a STATE, not just its animation:'
        ' SpecialFall (status 0x10) plays FallSpecial itself, lands with LandingFallSpecial, and AirCatch\'s exit'
        ' takes the hookshot back',
        'FRAME(Frames=11)',
        'Remove_All_Hitboxes()',
        'Status_Set(Target=0, Status=0x10)',
        '',
        '// Example 5: on hit, slow the fighter just hit\'s animation to a quarter for 30 frames (frame unchanged)',
        'Hit_Check(Target=0, When=0, Kinds=2)',
        'True(Offset=0){',
        '    Motion_Set(Target=2, Motion=-1, Frame=-1, Rate=0.25)',
        '    WAIT(Frames=30)',
        '    // back to normal speed (1)',
        '    Motion_Set(Target=2, Motion=-1, Frame=-1, Rate=1)',
        '}',
    ],
    'Animation_Rate_Set': [
        '// Example 1: everything 1.2x faster for 60 frames, then back',
        'Animation_Rate_Set(Rate=1.2)',
        'WAIT(Frames=60)',
        'Animation_Rate_Set(Rate=1)',
        '',
        '// Example 2: a buff that outlasts the move: a thread puts the rate back after 5 seconds',
        'Animation_Rate_Set(Rate=1.15)',
        'Thread_Start(Offset=0, ID=7, Flags=1){',
        '    FRAME(Frames=300)',
        '    Animation_Rate_Set(Rate=1)',
        '}',
    ],
    'Track_Target': [
        '// Example 1: in a projectile\'s script: home in on the nearest opponent for 60 frames at speed 1.8,',
        '// turning at most 4 degrees a frame, at any distance',
        'Track_Target(Frames=60, Speed=1.8, TurnRate=4, Range=0, Mode=0, TargetOwner=0, TargetTeammates=0)',
        '// stop tracking early (it keeps flying straight)',
        'FRAME(Frames=40)',
        'Track_Target(Frames=0, Speed=0, TurnRate=0, Range=0, Mode=0, TargetOwner=0, TargetTeammates=0)',
        '',
        '// Example 2: a fighter\'s homing dash: face the target, no gravity, only if someone is within 60 units,',
        '// until stopped, with a hitbox the whole way; stop when the hitbox connects',
        'FRAME(Frames=6)',
        'Track_Target(Frames=-1, Speed=2.5, TurnRate=6, Range=60, Mode=6, TargetOwner=0, TargetTeammates=0)',
        _hitbox('Hitbox', Damage=8, Angle=45, KBG=90, BKB=50, Size=6, Y=8, Z=4),
        'Set_Loop(Iterations=30){',
        '    Hit_Check(Target=0, When=1, Kinds=6)',
        '    True(Offset=0){',
        '        SET_FLOAT(Value=0, Variable=TRACK_FRAMES)',
        '    }',
        '    WAIT(Frames=1)',
        '    Goto(Offset=0)',
        '}',
        'Remove_All_Hitboxes()',
        'Track_Target(Frames=0, Speed=0, TurnRate=0, Range=0, Mode=0, TargetOwner=0, TargetTeammates=0)',
    ],
    'Last_Hit_Get': [
        '// Example 1: VAR_0 = the player slot (1-8) this fighter last hit; VAR_1 = the one that last hit it',
        'Last_Hit_Get(Which=0, Variable=VAR_0)',
        'Last_Hit_Get(Which=1, Variable=VAR_1)',
        '',
        '// Example 2: revenge: a stronger hit if the fighter we hit is the one who hit us last',
        'FRAME(Frames=10)',
        _hitbox('Hitbox', Damage=10, Size=6, Z=8),
        'WAIT(Frames=2)',
        'Remove_All_Hitboxes()',
        'Last_Hit_Get(Which=0, Variable=VAR_0)',
        'Last_Hit_Get(Which=1, Variable=VAR_1)',
        'Float_Var_Compare_Var(Variable1=VAR_0, Method=0, Variable2=VAR_1)',
        'True(Offset=0){',
        '    Hitstop_Set(Target=2, Frames=10, Shake=1)',
        '}',
    ],
    'Target_Slot_Get': [
        '// Example 1: VAR_0 = the nearest opponent\'s player slot (1-8); VAR_1 = this fighter\'s own',
        'Target_Slot_Get(Target=1, Variable=VAR_0)',
        'Target_Slot_Get(Target=0, Variable=VAR_1)',
        '',
        '// Example 2: armor only while the nearest opponent is the fighter who hit this one last',
        'Target_Slot_Get(Target=1, Variable=VAR_2)',
        'Last_Hit_Get(Which=1, Variable=VAR_3)',
        'Float_Var_Compare_Var(Variable1=VAR_2, Method=0, Variable2=VAR_3)',
        'True(Offset=0){',
        '    Armor_Set(Target=0, Type=2, Threshold=50)',
        '}',
        '',
        '// Example 3: only if the nearest opponent is player 1',
        'Target_Slot_Get(Target=1, Variable=VAR_4)',
        'Float_Var_Compare(Variable=VAR_4, Method=0, Value=1)',
    ],
    'Thread_Start': [
        '// Example 1: a lingering explosion 30 frames after the move starts, whatever the fighter is doing by then',
        '// (Offset is worked out from the braces when the script compiles)',
        'Thread_Start(Offset=0, ID=1, Flags=0){',
        '    FRAME(Frames=30)',
        '    Graphic_Effect(Graphic=0x1000017, Bone=0, X=0, Y=8, Z=0, XRot=0, YRot=0, ZRot=0, Size=1.5, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)',
        '    ' + _hitbox('Hitbox', ID=3, Damage=8, Angle=361, KBG=80, BKB=50, Size=9, Y=8, Z=0),
        '    WAIT(Frames=3)',
        '    Remove_Hitbox(ID=3)',
        '}',
        '',
        '// Example 2: a 2-second window (120 frames) where this fighter is intangible every other 10 frames,',
        '// running through hitlag too (Flags 1)',
        'Thread_Start(Offset=0, ID=2, Flags=1){',
        '    Set_Loop(Iterations=6){',
        '        Body_State_Set(Target=0, State=0, Frames=10)',
        '        WAIT(Frames=20)',
        '        Goto(Offset=0)',
        '    }',
        '}',
        '',
        '// Example 3: a delayed effect that depends on what happened: 40 frames later, if the move hit, heal 5%',
        '// (VAR_0 is set below by Hit_Get: 2 or more = it hit something)',
        'SET_FLOAT(Value=0, Variable=VAR_0)',
        'Thread_Start(Offset=0, ID=3, Flags=0){',
        '    FRAME(Frames=40)',
        '    Float_Var_Compare(Variable=VAR_0, Method=3, Value=2)',
        '    True(Offset=0){',
        '        SET_FLOAT(Value=5, Variable=VAR_1)',
        '        SUB_FLOAT_2(Variable=SELF_DAMAGE, SourceVariable=VAR_1)',
        '    }',
        '}',
        '',
        '// Example 4: a star over the head every 10 frames for a second, still drawn after the move has ended',
        '// (Graphic_Effect2: the effect command with no switch that can refuse it)',
        'Thread_Start(Offset=0, ID=4, Flags=0){',
        '    Set_Loop(Iterations=6){',
        '        Graphic_Effect2(Graphic=0x100000F, Bone=0, X=0, Y=18, Z=0, XRot=0, YRot=0, ZRot=0, Size=0.6, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)',
        '        WAIT(Frames=10)',
        '        Goto(Offset=0)',
        '    }',
        '}',
        '// ... the move\'s hitbox, then remember whether it hit (the thread reads VAR_0 on its frame 40)',
        'FRAME(Frames=10)',
        _hitbox('Hitbox', Damage=9, Size=6, Z=8),
        'WAIT(Frames=3)',
        'Remove_All_Hitboxes()',
        'Hit_Get(Target=0, When=0, Variable=VAR_0)',
        '',
        '// Example 4 (exe_v46m: a fighter\'s thread runs; before it, this block never did): an up taunt whose',
        '// thread puts a star over the fighter every 10 frames for a second, past the taunt\'s end',
        'Thread_Start(Offset=0, ID=0x7E, Flags=0){',
        '    Set_Loop(Iterations=6){',
        '        Graphic_Effect(Graphic=0x100000F, Bone=0, X=0, Y=18, Z=0, XRot=0, YRot=0, ZRot=0, Size=0.6, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)',
        '        WAIT(Frames=10)',
        '        Goto(Offset=0)',
        '    }',
        '}',
    ],
    'Thread_Stop': [
        '// Example 1: stop thread 1 (started by Thread_Start(ID=1)) if it\'s still running',
        'Thread_Stop(ID=1)',
        '',
        '// Example 2: stop every thread this object started',
        'Thread_Stop(ID=-1)',
        '',
        '// Example 3: a thread that ends itself early when the move connects',
        'Thread_Start(Offset=0, ID=4, Flags=0){',
        '    Set_Loop(Iterations=60){',
        '        Hit_Check(Target=0, When=1, Kinds=2)',
        '        True(Offset=0){',
        '            Thread_Stop(ID=4)',
        '        }',
        '        WAIT(Frames=1)',
        '        Goto(Offset=0)',
        '    }',
        '}',
    ],
}

# --- exe_v46k: Position_Place / Position_Offset_Get, and Target 12 (the fighter this attack hit) -------------------
HELP['Position_Place'] = [
    '## How it works',
    'Puts a fighter (or this object) at a place worked out from Fwd, Up and Depth (new in exe_v46k). Relative says '
    'what they are measured from:',
    '- 0: the stage. Fwd / Up / Depth are the world X / Y / Z (X right +, Y up +).',
    '- 1: this object. The target goes to this object\'s position + Fwd along this object\'s facing (+ = in front of '
    'it), Up, Depth. (As the ..._OFFSET_X / Y / Z and POS_OPP_OFFSET_ variables\' writes.)',
    '- 2: the target itself. It moves by Fwd along its own facing, Up, Depth from where it is (as POS_SELF_MOVE_FWD / '
    'UP / Z, and Position_Set Mode 1).',
    '- 3: this object goes next to the target: the target\'s position + Fwd along this object\'s facing, Up, Depth '
    '(facing it, Fwd 15 = past it, "teleport behind"; Fwd -15 = on this side of it). (As POS_SELF_OFFSET_.)',
    'Axes picks which coordinates change (bits: 1 X, 2 Y, 4 Z; 0 = all three); the others keep the placed one\'s own '
    'value: Axes=1 moves only sideways (it keeps its height), Axes=2 only up / down.',
    '',
    '## Frames: once, or held',
    '- 0 or 1: once, at once (the next command already sees the new position).',
    '- 2 or more: now, and again every frame after this object\'s script (its frame step, not in its hitlag), that '
    'many frames in all, worked out again each time: held 12 in front of a fighter that moves, it moves along.',
    '- -1: every frame until this object\'s status changes.',
    'A hold ends early when this object\'s status changes (the move ends, it is hit, it grabs a ledge), or when this '
    'object or the placed one is set up again (a KO). A new Position_Place of the same target from this object '
    'replaces the hold; up to 16 holds at a time in all (more: placed once, not held).',
    '',
    '## Collision',
    '- 0: the placed one\'s stage collision is left as it is.',
    '- 1: off while it is held (it passes through floors and walls, as a grabbed fighter does; '
    'GroundModule(0x2710, 0) every frame), then back to air collision (5) when the hold ends. With Frames 0 / 1 there '
    'is no hold: it stays off, as 2.',
    '- 2: off, and left off. Put it back with Stage_Collision_Set(Target, 5) (air) yourself.',
    '',
] + TARGETS + [
    '',
    '## Gotchas',
    '- It is a teleport: no collision on the way, and Collision 1 / 2 let it go inside the stage. A fighter left '
    'inside the floor or a wall with its collision back on is pushed out by the game.',
    '- A grounded fighter moved up is still in a grounded status: the game may snap it back down or switch it to a '
    'fall on the next frame (as MSC\'s PostureModule(3, ...)). Hold it (Frames) with Collision 1, or put it in the '
    'air first.',
    '- The placed fighter\'s own status keeps moving it: its speed (knockback, gravity) applies on its own frame, so '
    'between two placements it may drift a little; hold it (Frames) for a firm hold, and give it hitstun / hitstop '
    'if it shouldn\'t act.',
    '- Facing: Relative 1 and 3 use this object\'s facing, Relative 2 the target\'s own. Turning this object '
    'during a hold moves the held one to its other side.',
    '- With Target 12 (the fighter this attack hit) place it on a frame after the hit: the hit is made after the '
    'script runs, so on the hitbox\'s own frame the attack hasn\'t hit anyone yet (nothing happens). Once a hold is '
    'set it keeps the fighter it found, even after the attack is over.',
    '- Relative 1 with Target 0 or Relative 2 held every frame moves it by that much every frame (a constant drift).',
    '- The position variables (POS_..., ..._OFFSET_X) keep working as before.',
    '',
    NOT_VIEWER,
    NEEDS,
]
HELP['Position_Offset_Get'] = [
    '## How it works',
    'Stores where a target is in a float variable (new in exe_v46k). RelativeTo:',
    '- 0: the stage: Axis 0 / 1 / 2 its world X / Y / Z, Axis 3 its facing (1 right, -1 left). (As Position_Get.)',
    '- 1: the target - this object: Axis 0 X along this object\'s facing (+ = the target is in front of it), 1 Y (+ = '
    'above it), 2 Z, 3 the X/Y distance between them. (As the ..._OFFSET_X / Y / Z variables and POS_OPP_DIST.)',
    '- 2: this object - the target: Axis 0 X along this object\'s facing, 1 Y, 2 Z (the minus of 1), 3 the distance. '
    '(As POS_SELF_OFFSET_.)',
    '- 3: this object - the target, X along the TARGET\'s facing: Axis 0 + = this object is in front of the target '
    '(it faces this object), - = behind its back; 1 / 2 / 3 as 2.',
    'Positions are the objects\' bases (a fighter\'s feet).',
    '',
] + TARGETS + [''] + VARS + [
    '',
    '## Gotchas',
    '- No such target (empty slot, Target 12 before the hit or after the attack): the variable gets 0, so check '
    'Target_Slot_Get (or the distance being 0) when 0 is a real answer.',
    '- Axis 4 or more, RelativeTo 4 or more: 0.',
    '',
    NOT_VIEWER,
    NEEDS,
]
EXAMPLES['Position_Place'] = [
    '// Example 1: a grab-like hit: once it connects, hold the fighter this attack hit 12 in front of this fighter',
    '// and 5 up for 10 frames, through the stage (Target 12: nothing happens if the hit missed)',
    'FRAME(Frames=6)',
    _hitbox('Hitbox', Damage=3, Angle=361, KBG=0, BKB=10, Size=6, Z=10, Hitlag=0.5),
    'WAIT(Frames=1)',
    'Remove_All_Hitboxes()',
    'Position_Place(Target=12, Relative=1, Fwd=12, Up=5, Depth=0, Axes=0, Frames=10, Collision=1)',
    '// its hitstun: exe_v46z_ui12 and later, here, the frame the hit is known (held: the hit\'s own hitstun becomes',
    '// 20); ui11 and older overwrote it with the hit\'s, and needed a WAIT(Frames=4) past the hitlag first',
    'Hitstun_Set(Target=12, Frames=20)',
    'FRAME(Frames=17)',
    _hitbox('Hitbox', Damage=8, Angle=45, KBG=90, BKB=60, Size=8, Y=10, Z=12),
    'WAIT(Frames=2)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: pull the nearest opponent to 8 in front of this fighter, sideways only (it keeps its height)',
    'FRAME(Frames=12)',
    'Position_Place(Target=1, Relative=1, Fwd=8, Up=0, Depth=0, Axes=1, Frames=0, Collision=0)',
    '',
    '// Example 3: move player 2 (Target 4) 3 up from where it is',
    'Position_Place(Target=4, Relative=2, Fwd=0, Up=3, Depth=0, Axes=0, Frames=0, Collision=0)',
    '',
    '// Example 4: teleport 15 behind the nearest opponent, on its level (this fighter facing it)',
    'FRAME(Frames=9)',
    'Position_Place(Target=1, Relative=3, Fwd=15, Up=0, Depth=0, Axes=0, Frames=0, Collision=0)',
    'Position_Offset_Get(Target=1, Axis=0, RelativeTo=1, Variable=VAR_0)',
    '// (VAR_0 is now -15: the opponent is behind this fighter; turn around with your own TURN command if wanted)',
    '',
    '// Example 5: ride the fighter this attack hit for the rest of the move: this fighter stays 4 above it',
    'Position_Place(Target=12, Relative=3, Fwd=0, Up=4, Depth=0, Axes=0, Frames=-1, Collision=1)',
    '',
    '// Example 6: put this fighter at height 40 on the stage, where it is sideways (Axes 2: Y only)',
    'Position_Place(Target=0, Relative=0, Fwd=0, Up=40, Depth=0, Axes=2, Frames=0, Collision=0)',
]
EXAMPLES['Position_Offset_Get'] = [
    '// Example 1: only if the nearest opponent is in front of this fighter, closer than 20',
    'Position_Offset_Get(Target=1, Axis=0, RelativeTo=1, Variable=VAR_0)',
    'Float_Var_Compare(Variable=VAR_0, Method=5, Value=0)',
    'True(Offset=0){',
    '    Float_Var_Compare(Variable=VAR_0, Method=4, Value=20)',
    '    True(Offset=0){',
    '        ' + _hitbox('Hitbox', Damage=11, Size=7, Z=12),
    '        WAIT(Frames=2)',
    '        Remove_All_Hitboxes()',
    '    }',
    '}',
    '',
    '// Example 2: a backstab: a stronger hit when this fighter is behind the opponent\'s back',
    'Position_Offset_Get(Target=1, Axis=0, RelativeTo=3, Variable=VAR_1)',
    'Float_Var_Compare(Variable=VAR_1, Method=4, Value=0)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=16, KBG=110, BKB=50, Size=6, Z=9),
    '}',
    'Else(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=9, Size=6, Z=9),
    '}',
    'WAIT(Frames=2)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: VAR_2 = the distance to the nearest opponent; VAR_3 = how far above this fighter the fighter',
    '// this attack hit is (0 if it hit nobody)',
    'Position_Offset_Get(Target=1, Axis=3, RelativeTo=1, Variable=VAR_2)',
    'Position_Offset_Get(Target=12, Axis=1, RelativeTo=1, Variable=VAR_3)',
    '',
    '// Example 4: player 1\'s world X / Y and facing',
    'Position_Offset_Get(Target=3, Axis=0, RelativeTo=0, Variable=VAR_4)',
    'Position_Offset_Get(Target=3, Axis=1, RelativeTo=0, Variable=VAR_5)',
    'Position_Offset_Get(Target=3, Axis=3, RelativeTo=0, Variable=VAR_6)',
]
# every command that takes a Target gains Target 12 (exe_v46k): one example each showing it
_T12 = {
    'Hit_Check': ['// Target 12: did the fighter this attack hit trade hits (its own attack connected this frame)?',
                  'Hit_Check(Target=12, When=1, Kinds=2)',
                  'True(Offset=0){',
                  '    Hitstop_Set(Target=0, Frames=10, Shake=1)',
                  '}'],
    'Hit_Get': ['// Target 12: what the fighter this attack hit has connected with in its own move (0: nothing, or this',
                '// attack hit nobody)',
                'Hit_Get(Target=12, When=0, Variable=VAR_3)'],
    'Rotation_Get': ['// Target 12: the fighter this attack hit, its rotation about Z (0 if the attack hit nobody)',
                     'Rotation_Get(Target=12, Axis=2, Variable=VAR_1)'],
    'Rotation_Set': ['// Target 12: lay the fighter this attack hit on its side (nobody hit: nothing)',
                     'Rotation_Set(Target=12, X=0, Y=0, Z=90)'],
    'Position_Get': ['// Target 12: the height of the fighter this attack hit (0 if it hit nobody, or after the attack)',
                     'Position_Get(Target=12, Axis=1, Variable=VAR_0)'],
    'Position_Set': ['// Target 12: pop the fighter this attack hit 3 up, only if this attack hit someone (Target 2',
                     '// would move the last fighter hit even when this attack missed)',
                     'Position_Set(Target=12, X=0, Y=3, Z=0, Mode=1)'],
    'Motion_Get': ['// Target 12: the motion kind the fighter this attack hit is playing',
                   'Motion_Get(Target=12, What=0, Variable=VAR_0)'],
    'Motion_Set': ['// Target 12: slow the fighter this attack hit\'s animation to a quarter (frame unchanged)',
                   'Motion_Set(Target=12, Motion=-1, Frame=-1, Rate=0.25)'],
    'Target_Slot_Get': ['// Target 12: VAR_0 = the player slot this attack hit, 0 = it hit nobody (yet)',
                        'Target_Slot_Get(Target=12, Variable=VAR_0)'],
    'Status_Get': ['// Target 12: the status of the fighter this attack hit',
                   'Status_Get(Target=12, Variable=VAR_0)'],
    'Status_Set': ['// Target 12: dizzy (0x5D) only the fighter this attack hit; nobody if it missed.',
                   '// exe_v46z_ui12 and later: the frame the hit is known (the hit\'s damage status becomes 0x5D);',
                   '// ui11 and older: after the hit\'s hitlag (on the hit frame its damage status overwrote it)',
                   'FRAME(Frames=12)',
                   'Status_Set(Target=12, Status=0x5D)'],
    'Hitstun_Get': ['// Target 12: frames of hitstun the fighter this attack hit has left',
                    'Hitstun_Get(Target=12, What=0, Variable=VAR_0)'],
    'Hitstun_Set': ['// Target 12: 40 frames of hitstun for the fighter this attack hit',
                    'Hitstun_Set(Target=12, Frames=40)'],
    'Hitstop_Set': ['// Target 12: freeze the fighter this attack hit for 15 frames, shaking',
                    'Hitstop_Set(Target=12, Frames=15, Shake=1)'],
    'Damage_Get': ['// Target 12: the damage % of the fighter this attack hit',
                   'Damage_Get(Target=12, Variable=VAR_0)'],
    'Damage_Set': ['// Target 12: set the fighter this attack hit to 100%',
                   'Damage_Set(Target=12, Percent=100)'],
    'Body_State_Set': ['// Target 12: the fighter this attack hit can\'t be hit for 20 frames (no double hits)',
                       'Body_State_Set(Target=12, State=0, Frames=20)'],
    'Armor_Set': ['// Target 12: break the armor of the fighter this attack hit',
                  'Armor_Set(Target=12, Type=0, Threshold=0)'],
    'Item_State_Set': ['// Target 12: the fighter this attack hit goes metal',
                       'Item_State_Set(Target=12, Code=1)'],
    'Stage_Collision_Set': ['// Target 12: the fighter this attack hit passes through the stage, then back to air collision',
                            'Stage_Collision_Set(Target=12, Mode=0)',
                            'WAIT(Frames=10)',
                            'Stage_Collision_Set(Target=12, Mode=5)'],
    'Joint_Position_Get': ['// Target 12: where the waist (joint 11) of the fighter this attack hit is',
                           'Joint_Position_Get(Target=12, Joint=11, VariableX=VAR_0, VariableY=VAR_1, VariableZ=VAR_2)'],
    'Input_Compare': ['// Target 12: is the fighter this attack hit holding shield?',
                      'Input_Compare(Target=12, Input=3, Method=0, Value=1)',
                      'True(Offset=0){',
                      '    Hitstop_Set(Target=12, Frames=8, Shake=1)',
                      '}'],
    'Input_Get': ['// Target 12: the stick X of the fighter this attack hit (forward +)',
                  'Input_Get(Target=12, Input=16, Variable=VAR_0)'],
    'Input_Set': ['// Target 12: the fighter this attack hit can\'t use its controller for 30 frames',
                  'Input_Set(Target=12, Input=21, Value=1)',
                  'WAIT(Frames=30)',
                  'Input_Set(Target=12, Input=21, Value=0)'],
    'Last_Hit_Get': ['// Which 2: the player slot this attack hit (0: it hit nobody, or the attack is over); Which 0 still',
                     '// gives a fighter after the attack (the one whose last attacker is this one)',
                     'Last_Hit_Get(Which=2, Variable=VAR_0)'],
}
for _n, _lines in _T12.items():
    _k = sum(1 for _l in EXAMPLES[_n] if _l.startswith('// Example')) + 1
    _head = '// Example %d (exe_v46k): %s' % (_k, _lines[0][3:])
    EXAMPLES[_n] = EXAMPLES[_n] + ['', _head] + _lines[1:]

# --- exe_v46l: Buffer_Clear / Buffer_Set (the input buffer) ----------------------------------------------------------
_BUFFER = [
    '## The input buffer',
    'A fighter doesn\'t act on a press only on the frame it presses: the game turns each press into commands (attack, '
    'forward tilt, up special, jump, roll, ...: worked out from the button and the stick that frame) and keeps them '
    'for 10 frames (the buffer window). Whenever the fighter can act (the move\'s end, its interrupt frame, hitstun\'s '
    'end, landing), its status picks the first command still there: so a button pressed during a move, or during '
    'hitstun / a grab, comes out the moment it can. The game empties the buffer itself at many status changes.',
    'The buffer counts down when the fighter\'s input is read (once a frame). Unconfirmed: whether that stops while it '
    'is frozen in hitstop; if so, a press made before a long freeze (a grab-like move holding it) is still there when '
    'it ends: clear it on release.',
]
HELP['Buffer_Clear'] = [
    '## How it works',
    'Empties the target\'s input buffer (new in exe_v46l), so nothing it pressed before comes out when it can act. '
    'Inputs picks what goes (bits, add them):',
    '- 1 attacks: jab, tilts, smashes (A, the C-stick, A+B), aerials.',
    '- 2 specials (neutral, side, up, down).',
    '- 4 jump: the jump button and the stick (tap) jump.',
    '- 8 shield: shield / air dodge, spot dodge, rolls.',
    '- 16 grab.',
    '- 32 taunts.',
    '- 64 stick commands: dash, turn and the stick\'s flicks (a flick just made won\'t count as a smash input).',
    '- 0 (or 128): everything, as the game\'s own clear at a status change: every command, the press / release '
    'buffer, this frame\'s presses and the per-button "pressed N frames ago" counters.',
    'The selected inputs\' presses this frame go too, so the target\'s status this frame doesn\'t see them either.',
    '',
    '## Frames',
    '- 0 / 1: once, now.',
    '- 2 or more: now, and again after each of its next Frames - 1 input reads (one a frame): what it presses in that '
    'time goes too. Use it when the target may still be pressing (mashing) '
    'until it is let go. A Buffer_Clear with Frames replaces the target\'s earlier one.',
    '',
] + _BUFFER + [
    '',
    '## Buffer_Clear, Buffer_Set and Input_Set',
    '- Input_Set (and the input variables) forces the controller itself: a held or pressed button, a tilted stick, '
    'or the controller ignored (Input 21). The game then sees those presses as real ones, and buffers them as it does '
    'any press.',
    '- Buffer_Clear empties what is already in the buffer; it doesn\'t stop new presses (for that, Input_Set(Target, '
    '21, 1) ignores its controller; set it back with 0). A held button isn\'t a new press: holding attack through a '
    'Buffer_Clear doesn\'t buffer another attack; holding shield still shields, as holding does.',
    '- Buffer_Set puts a press in the buffer without touching the controller (Buffer_Set\'s help).',
    '',
    'MSC (no ACMD command there): WorkModule(0, slot, 0x0F0003C9) (BUFFER_CLEAR) clears player slot 1-8\'s buffer '
    'now (0: this fighter\'s), everything; slot + 16 x Inputs for some inputs only. SET_FLOAT works too.',
    '',
] + TARGETS + [
    '',
    '## Gotchas',
    '- Fighters only (Target an article: nothing).',
    '- It clears the buffer at this moment of the frame: if the target already acted on it this frame (its status ran '
    'before this script), that action stays. Clear a frame early, or use Frames.',
    '- Target 2 / 12 is only "the fighter this attack hit" while the attack lasts; to clear the buffer of a fighter '
    'released later, keep its slot (Target_Slot_Get) and use Target 2 + slot, or BUFFER_CLEAR from the MSC.',
    '',
    NOT_VIEWER,
    'Needs exe_v46l (the patched cross_f.rpx, tools/acmd_ext_cave.py).',
]
HELP['Buffer_Set'] = [
    '## How it works',
    'Puts an input in the target\'s buffer as if it had pressed it (new in exe_v46l): at the target\'s next input read '
    '(its next frame), the game builds its commands from that press as from a real one (with the stick it is told), '
    'and the target does it as soon as it can act: a jump at the end of a move, an attack out of hitstun, a shield '
    'the moment it lands. Its controller is left alone: nothing is held after, and its own stick is back the same '
    'frame.',
    '- Input: 0 attack, 1 special, 2 jump, 3 shield, 4 grab, 5 taunt up, 6 taunt side, 7 taunt down.',
    '- Direction: 0 the fighter\'s own stick (as it is held); 1 neutral, 2 forward (along its facing), 3 back, 4 up, '
    '5 down; add 8 for a flick (the stick slammed that frame: a smash attack with Input 0, a tap jump with 12 and Input '
    '2, a roll / spot dodge with Input 3, a dash ...). Attack + 2 = a forward tilt (or forward air in the air); + 10 = '
    'a forward smash.',
    '- Frames: 0 the game\'s buffer window (10 frames from its next input read); 1-255: the commands it made stay '
    'that many frames instead.',
    'One Buffer_Set waits per fighter (a new one replaces it); it is used at the target\'s next input read.',
    '',
] + _BUFFER + [
    '',
    '## Buffer_Set or Input_Set?',
    '- Input_Set(Target, Input, 2) presses the button on its controller for one frame (and Input_Set 16-19 tilts its '
    'stick until set back): its status also sees the press that frame (ControlModule pressed), and the stick stays '
    'forced until you stop it.',
    '- Buffer_Set only fills the buffer: the press is never on the controller, its stick isn\'t moved, and Frames can '
    'keep it waiting longer than the game\'s window. What the fighter does with it is the game\'s own choice for '
    'that command in its status (a buffered attack in the air is an aerial, on the ground a tilt or jab).',
    '',
] + TARGETS + [
    '',
    '## Gotchas',
    '- Fighters only. CPUs too (their inputs go through the same buffer).',
    '- It takes effect at the target\'s next frame, not this one, and only when the target can act does the command '
    'come out: in a status that ignores the command (or with the move\'s own conditions unmet) nothing happens, and '
    'after its window it\'s gone.',
    '- The game clears the buffer at many status changes (the start of most moves): a Buffer_Set made long before a '
    'status change may be gone by then; make it within the last frames.',
    '- Tilt or smash, which aerial, which special: the game decides from the stick it is given, as for a player. With '
    'Direction 0 the fighter\'s own stick decides.',
    '- A Buffer_Clear with Frames on the same fighter clears what Buffer_Set made (the clear runs after it).',
    '',
    NOT_VIEWER,
    'Needs exe_v46l (the patched cross_f.rpx, tools/acmd_ext_cave.py).',
]
EXAMPLES['Buffer_Clear'] = [
    '// Example 1: a grab-like move (Super God Fist): the fighter it hit is held, then let go at frame 40 with nothing',
    '// buffered: everything it pressed while held is gone, and for 5 more frames whatever it mashes',
    'FRAME(Frames=40)',
    'Remove_All_Hitboxes()',
    'Buffer_Clear(Target=2, Inputs=0, Frames=5)',
    '',
    '// Example 2: the nearest opponent loses its buffered attacks and specials (it can still jump or shield)',
    'Buffer_Clear(Target=1, Inputs=3, Frames=0)',
    '',
    '// Example 3: on the catch, empty the buffer of the fighter this attack hit (Target 12: nobody if it missed),',
    '// and remember its slot for the release',
    'FRAME(Frames=8)',
    'Buffer_Clear(Target=12, Inputs=0, Frames=0)',
    'Target_Slot_Get(Target=12, Variable=VAR_0)',
    '',
    '// Example 4: this fighter\'s own buffer emptied at the start of a move (no jump or shield buffered into it)',
    'Buffer_Clear(Target=0, Inputs=12, Frames=0)',
    '',
    '// Example 5: the MSC\'s way, as a variable: player 2\'s buffer, everything (player 2 + 16 x 1: attacks only)',
    'SET_FLOAT(Value=2, Variable=BUFFER_CLEAR)',
    'SET_FLOAT(Value=18, Variable=BUFFER_CLEAR)',
]
EXAMPLES['Buffer_Set'] = [
    '// Example 1: buffer a jump for this fighter near the end of a move: it jumps the frame the move ends',
    '// (Frames 20: kept 20 frames, so it can go 10 frames before the end)',
    'FRAME(Frames=30)',
    'Buffer_Set(Target=0, Input=2, Direction=0, Frames=20)',
    '',
    '// Example 2: the fighter this attack hit does a down smash as soon as it can act (kept 40 frames)',
    'FRAME(Frames=12)',
    'Buffer_Set(Target=12, Input=0, Direction=13, Frames=40)',
    '',
    '// Example 3: a buffered forward air out of this fighter\'s up special (in the air: attack + forward)',
    'FRAME(Frames=25)',
    'Buffer_Set(Target=0, Input=0, Direction=2, Frames=0)',
    '',
    '// Example 4: the nearest opponent shields the moment it can (kept 15 frames)',
    'Buffer_Set(Target=1, Input=3, Direction=1, Frames=15)',
    '',
    '// Example 5: player 1 (Target 3) does a neutral special out of the move\'s freeze',
    'Buffer_Set(Target=3, Input=1, Direction=1, Frames=0)',
]


# --- exe_v46n: Time_Scale / Target_Time_Scale / Stage_Freeze --------------------------------------------------------
GROUP_HELP[NEW_GROUP + ' / Time & stage'] = [
    'Time_Scale slows down or speeds up the whole match; Target_Time_Scale slows down one fighter; Stage_Freeze stops '
    'the stage. They use the game\'s own mechanisms: the global slow-motion (what Final Smashes and training\'s speed '
    'use), the Timer item\'s per-fighter slow, and the stage manager\'s stop (what some Final Smashes freeze the '
    'stage with). A speed-up runs extra game steps a frame (the game has no faster mode of its own).',
    'World_Stop stops the rest of the game for a few frames: every fighter, article, item and enemy, and the stage, '
    'while the one who called it (and, if asked, his articles) goes on.',
    '',
    '## When they end',
    '- After their Frames (screen frames), at the same command with Rate 1 / On 0, or when the match ends: nothing '
    'carries over to the next match.',
    '- Target_Time_Scale also ends when the fighter is set up again (a respawn), as the Timer does.',
    '- A KO doesn\'t end Time_Scale or Stage_Freeze: they belong to the match, not to the fighter that started them. '
    'Give them Frames, or end them yourself.',
    '',
    '## Offline only',
    'They change how fast the game runs: online, the other console doesn\'t know and the match desyncs.',
    '',
    'Needs exe_v46n (the patched cross_f.rpx, tools/acmd_ext_cave.py).',
]
HELP['Time_Scale'] = [
    '## How it works',
    'Time_Scale(Rate, Frames) changes how fast the whole match runs: every fighter, item and projectile, and the stage '
    'and its background.',
    '- Rate below 1: the game\'s own slow-motion (its global slow manager, as Final Smashes and training\'s speed use).',
    '  - Fighters, items and projectiles move one frame in every N, at 1/N speed: 0.5 is half speed, 0.33 a third, '
    '0.25 a quarter. Rates are rounded to 1/N, down to 1/20.',
    '  - The stage and its background run smoothly at 1/N.',
    '- Rate 2, 3 or 4: that many game steps every frame, so everything runs 2, 3 or 4 times as fast: fighters, items, '
    'the stage, the match timer. Rounded; at most 4.',
    '- Rate 1 (or 0): back to normal.',
    '',
    '## Parameters in practice',
    '- Rate: 0.25-0.99 slower, 1 normal, 2-4 faster (a float: write 0.5, 2, ...).',
    '- Frames: 0 lasts until the next Time_Scale or the end of the match. N goes back to normal by itself after N '
    'frames. Frames are screen frames, so a 2x speed-up for 120 frames is 2 seconds of real time (240 game steps).',
    '- Another Time_Scale replaces the one running.',
    '',
    '## How it stacks',
    '- The game keeps the slowest of all slow-motion requests: a Final Smash\'s, training\'s speed and this one. '
    'Time_Scale(0.5) during a slower slow-motion changes nothing until that one ends. Its own end frees only its '
    'own request.',
    '- A speed-up multiplies with a slow-motion in effect: 2 steps a frame at half speed is normal speed.',
    '- The Timer item\'s per-fighter slow and Target_Time_Scale apply on top.',
    '',
    '## Gotchas',
    '- A speed-up isn\'t applied while the match is paused or ending. The pause menu, the match end and the results '
    'run at normal speed.',
    '- In a speed-up the timer and every countdown run faster too: a timed match ends sooner.',
    '- Effects and sounds play their own animation at normal speed. Those started by the fighters start as often as '
    'the faster game asks.',
    '- A KO doesn\'t end it: give it Frames, or end it with Time_Scale(1).',
    '- Offline only: online, the other console doesn\'t know and the match desyncs.',
    '',
    '## What changed in exe_v46u_threads (training, Frames, resets)',
    '- Before exe_v46u_threads the per-frame part (the Frames countdown, the speed-up\'s extra steps, the clean-up) '
    'only ran on one of the game\'s battle screens, not the one training uses: in training a Time_Scale(0.5, 120) '
    'never ended, and a speed-up did nothing.',
    '- Now the Frames are counted in the battle\'s object update, which every battle mode runs, training included, '
    'once a frame (a slowed frame counts too: Frames are screen frames).',
    '- A training reset, a restart and the end of a match end it (the game clears every slow-motion then, and '
    'Time_Scale goes with them). So does a Final Smash that clears the slow-motion when it ends.',
    '- A speed-up in training runs the battle\'s whole frame 2-4 times (Example 5).',
    '',
    NOT_VIEWER,
    'Needs exe_v46n (the patched cross_f.rpx, tools/acmd_ext_cave.py); training, Frames and resets: exe_v46u_threads '
    '(tools/ts_tick_cave.py).',
]
HELP['Target_Time_Scale'] = [
    '## How it works',
    'Target_Time_Scale(Target, Rate, Frames) slows down one fighter (or this article) the way the Timer item slows its '
    'opponents.',
    '- Rate below 1: the fighter runs at 1/N speed (0.5 half, 0.33 a third, 0.25 a quarter; rounded to 1/N, down to '
    '1/20).',
    '  - Slowed: its animation, its scripts\' frames, its movement, its status and hitstun counting, and its attacks\' '
    'timing.',
    '  - Not slowed: the rest of the match.',
    '- Rate 1 or more: back to normal. One fighter can only be slowed: the game has no per-fighter speed-up. For an '
    'animation-only speed-up use Animation_Rate_Set; for everything use Time_Scale.',
    '',
    '## Parameters in practice',
    '- Target: as the other commands. 12 (the fighter this attack hit) and 2 (the last fighter hit) are the usual '
    'ones; 1 the nearest opponent; 3-10 a player slot.',
    '- Rate: a float (0.5, 0.25, ...).',
    '- Frames: N of the fighter\'s own frames, counted down by the game. 0 lasts until Target_Time_Scale(Target, 1, 0) '
    'or a respawn.',
    '',
    '## Gotchas',
    '- It is the Timer item\'s own slow (its slot in the fighter\'s SlowModule): a Timer and this replace each other on '
    'that fighter, and the last one set counts.',
    '- A respawn ends it, as for the Timer.',
    '- The match\'s global slow-motion (Time_Scale, a Final Smash) applies on top.',
    '- Target 12 is nobody once the attack is over: use it while the hitbox is out, or Target 2 after.',
    '- Offline only: online, the other console doesn\'t know and the match desyncs.',
] + TARGETS + [
    '',
    NOT_VIEWER,
    'Needs exe_v46n (the patched cross_f.rpx, tools/acmd_ext_cave.py).',
]
HELP['Stage_Freeze'] = [
    '## How it works',
    'Stage_Freeze(On, Frames) stops the stage. Its animations, moving platforms, hazards and background stand still; '
    'the fighters, items and projectiles go on.',
    '- On 1 (camera_effects v3) skips the stage\'s update (the stage manager\'s own flag): platforms, hazards and the '
    'stage\'s scripts and timers stand still, and nothing else happens: no white screen.',
    '- On 2 is the game\'s full stop, the one the Final Smashes and the pause use: the update skipped and the stage '
    'told (its objects\' animations and effects paused or hidden). In game it whites the screen out for as long as it '
    'lasts (it was On 1 before v3).',
    '- On 3 is the full stop with what the Final Smashes do along with it: the effects of the class they pause '
    '(key 0x01080000 / mask 0xFF080000) are hidden and paused too, and shown again on resume.',
    '- On 0 lets the stage go on (any of them). Other non-zero values: as 1.',
    '',
    '## Parameters in practice',
    '- On: 1 freeze (no flash), 2 the game\'s full stop (with the white screen), 3 the Final Smash stop, 0 resume.',
    '- Frames (with On 1): 0 lasts until Stage_Freeze(0) or the end of the match. N goes on by itself after N screen '
    'frames.',
    '',
    '## Gotchas',
    '- Stage hazards that are objects of their own (enemies and items a stage spawns) aren\'t the stage: they keep '
    'moving.',
    '- A Final Smash that freezes and resumes the stage itself takes over: its resume lets the stage go on even with a '
    'Stage_Freeze running. And Stage_Freeze(0), or the end of its Frames, resumes a stage a Final Smash froze.',
    '- It ends with the match: the next match\'s stage runs. A KO doesn\'t end it: give it Frames, or end it '
    'yourself.',
    '- On 2 / 3: the stage\'s objects and their effects are held with it (the stage is told). On 1 stops the stage\'s '
    'update only: an object that animates by itself (a background model) may go on.',
    '- Offline only: online, the other console doesn\'t know and the match desyncs.',
    '',
    '## What changed in camera_effects v3 (exe_v46z_camfx3): no white screen',
    '- Stage_Freeze(1, ...) used the game\'s full stop, which also tells the stage to stop (0x031427D0: its objects\' '
    'animations and effects paused or hidden, the stage\'s own pause): in game the screen went white for the whole '
    'freeze (the user\'s Dr. Mario test: 120 frames of white, cut off at the freeze\'s end; Supamario\'s Time Skip '
    'too). On 1 now only skips the stage\'s update; the old stop is On 2 (Example 5), the Final Smash stop On 3.',
    '- Scripts with On 1 keep working and lose the flash; to keep it, write On 2.',
    '- Confirmed in game (camera_effects v3\'s test, Dr. Mario in training): On 1 freezes with no flash; On 2 and On 3 '
    'flash, as the Final Smash stop does.',
    '',
    '## What changed in exe_v46u_threads (training, Frames, resets)',
    '- Before exe_v46u_threads the Frames countdown and the clean-up only ran on one of the game\'s battle screens, '
    'not training\'s: in training a Stage_Freeze(1, 180) never let go, not even after a training reset.',
    '- Now the Frames are counted in the battle\'s object update, which every battle mode runs, once a frame; a '
    'training reset, a restart and the end of a match let the stage go on (Example 4).',
    '',
    NOT_VIEWER,
    'Needs exe_v46n (the patched cross_f.rpx, tools/acmd_ext_cave.py); training, Frames and resets: exe_v46u_threads '
    '(tools/ts_tick_cave.py); On 1 without the flash, On 2 / 3: exe_v46z_camfx3 or later (tools/camera_effect_cave.py).',
]
EXAMPLES['Time_Scale'] = [
    '// Example 1: everything at double speed for 2 seconds (120 screen frames)',
    'Time_Scale(Rate=2, Frames=120)',
    '',
    '// Example 2: a dramatic slow-motion on a finishing blow: when the hitbox connects, half speed for 90 frames',
    'FRAME(Frames=12)',
    _hitbox('Hitbox', Damage=18, Angle=361, KBG=95, BKB=40, Size=7, Z=10),
    'WAIT(Frames=2)',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    Time_Scale(Rate=0.5, Frames=90)',
    '}',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: back to normal now (ends a Time_Scale with no Frames)',
    'Time_Scale(Rate=1, Frames=0)',
    '',
    '// Example 4: a quarter speed until the move ends it at its frame 60',
    'Time_Scale(Rate=0.25, Frames=0)',
    'FRAME(Frames=60)',
    'Time_Scale(Rate=1, Frames=0)',
    '',
    '// Example 5 (exe_v46u_threads): a taunt that speeds the match up 2x for 2 seconds, in training too;',
    '// a training reset ends it at once',
    'Time_Scale(Rate=2, Frames=120)',
]
EXAMPLES['Target_Time_Scale'] = [
    '// Example 1: the fighter this attack hits runs at half speed for 60 of its frames',
    '// (Target 12 while the hitbox is out: nobody if it missed)',
    'FRAME(Frames=8)',
    _hitbox('Hitbox', Damage=8, Angle=361, KBG=60, BKB=50, Size=6, Z=9),
    'FRAME(Frames=10)',
    'Target_Time_Scale(Target=12, Rate=0.5, Frames=60)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: the nearest opponent at a quarter speed for 2 seconds',
    'Target_Time_Scale(Target=1, Rate=0.25, Frames=120)',
    '',
    '// Example 3: the last fighter this one hit back to normal speed',
    'Target_Time_Scale(Target=2, Rate=1, Frames=0)',
    '',
    '// Example 4: player 2 (Target 4) at a third of its speed until it\'s set back (or respawns)',
    'Target_Time_Scale(Target=4, Rate=0.33, Frames=0)',
]
EXAMPLES['Stage_Freeze'] = [
    '// Example 1: a cinematic hold: the stage stands still from the catch (frame 46) to the release (frame 94)',
    'FRAME(Frames=46)',
    'Stage_Freeze(On=1, Frames=0)',
    'FRAME(Frames=94)',
    'Stage_Freeze(On=0, Frames=0)',
    '',
    '// Example 2: the stage frozen for 3 seconds, whatever happens to the move',
    'Stage_Freeze(On=1, Frames=180)',
    '',
    '// Example 3: a "time stop": the stage frozen and the nearest opponent at a quarter speed for 2 seconds',
    'Stage_Freeze(On=1, Frames=120)',
    'Target_Time_Scale(Target=1, Rate=0.25, Frames=120)',
    '',
    '// Example 4 (exe_v46u_threads): frozen until the match (or a training reset) ends it',
    'Stage_Freeze(On=1, Frames=0)',
    '',
    '// Example 5 (camera_effects v3): On 1 freezes with no flash; On 2 is the old full stop, white screen included',
    '// (a time stop that flashes white while it lasts), On 3 the Final Smash stop',
    'Stage_Freeze(On=2, Frames=60)',
    'FRAME(Frames=80)',
    'Stage_Freeze(On=3, Frames=60)',
]

# --- Byleth v9: Line_Test (tools/line_test_cave.py) ---------------------------------------------------------------
EXAMPLES['Line_Test'] = [
        '// a beam 200 units long cut at the first wall in front: its hitbox ends there',
        'Line_Test(Space=0, X0=0, Y0=8, X1=200, Y1=8, Floors=1, Distance=VAR_0, HitX=0x0, HitY=0x0, Kind=VAR_1)',
        'Float_Var_Compare(Variable=VAR_0, Method=3, Value=100)',
        'True(Offset=0){',
        '    Extended_Special_Hitbox(ID=0, Part=0, Bone=0, Damage=12, Angle=361, KBG=80, FKB=0, BKB=40, Size=3, X=0, Y=8, Z=0, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1, HitBits=63, Unk41=0, CollisionPart=15, NoScale=0, Shieldable=1, Reflectable=1, Absorbable=1, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=0, NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, X2=0, Y2=8, Z2=200)',
        '}',
        'Else(Offset=0){',
        '    // a wall within 100: the short beam only',
        '    Extended_Special_Hitbox(ID=0, Part=0, Bone=0, Damage=12, Angle=361, KBG=80, FKB=0, BKB=40, Size=3, X=0, Y=8, Z=0, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1, HitBits=63, Unk41=0, CollisionPart=15, NoScale=0, Shieldable=1, Reflectable=1, Absorbable=1, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=0, NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, X2=0, Y2=8, Z2=50)',
        '}',
        '',
        '// is there floor under this fighter within 40 (a ledge ahead check: 20 in front, straight down)?',
        'Line_Test(Space=0, X0=20, Y0=5, X1=20, Y1=-40, Floors=0, Distance=VAR_2, HitX=0x0, HitY=0x0, Kind=VAR_3)',
        'Float_Var_Compare(Variable=VAR_3, Method=0, Value=0)',
        'True(Offset=0){',
        '    // nothing below: stop here',
        '    SET_FLOAT(Value=0, Variable=VAR_4)',
        '}',
        '',
        '// the same test from variables (MSC writes the same IDs): from the hand to a point 60 up and 20 ahead',
        'SET_FLOAT(Value=5, Variable=LINE_X0)',
        'SET_FLOAT(Value=20, Variable=LINE_Y0)',
        'SET_FLOAT(Value=25, Variable=LINE_X1)',
        'SET_FLOAT(Value=80, Variable=LINE_Y1)',
        'SET_FLOAT(Value=2, Variable=LINE_TEST)',
        'Float_Var_Compare(Variable=LINE_KIND, Method=0, Value=2)',
        'True(Offset=0){',
        '    // a wall within 10 ahead of the start: hold still (VAR_5 = 1)',
        '    Float_Var_Compare(Variable=LINE_DIST, Method=4, Value=10)',
        '    True(Offset=0){',
        '        SET_FLOAT(Value=1, Variable=VAR_5)',
        '    }',
        '}',
        '',
        '// world space: a line across the stage at height 30 (from x -100 to 100)',
        'Line_Test(Space=1, X0=-100, Y0=30, X1=100, Y1=30, Floors=0, Distance=VAR_6, HitX=VAR_7, HitY=0x0, Kind=0x0)',
    ]

# --- exe_v46w_vars: variable resets (tools/var_reset_cave.py): New_Var's Reset, Var_Reset_Set ------------------------
GROUP['Var_Reset_Set'] = GROUP['New_Var']
_RESETS = [
    '## Resets: when a variable goes back by itself (exe_v46w, Sm4shCommand v1.7.4)',
    'A variable can be put back to a value whenever something happens to the object that owns it, by the game itself, '
    'whatever status or move it is in then:',
    '- 1 KO: its KO (the Dead status starting; or, if that never came, the object being set up for its respawn). Once '
    'per KO.',
    '- 2 landing: it touches the ground from the air (its situation goes from air to ground: a landing of any kind, '
    'a landing in hitstun or a tech too).',
    '- 4 ledge grab: it catches a ledge (CliffCatch, a tether\'s catch).',
    '- 8 hit: a hit takes effect on it (it gets a reaction: hitstun, a flinch). Not a hit on its shield, not a hit its '
    'armor (super / heavy armor) absorbs, not a hit while it is invincible or intangible, not a counter.',
    'Add them for several (2 + 4 = 6: landing or ledge). The events are a fighter\'s: an article\'s (projectile\'s) '
    'variables never reset this way.',
    'The reset is a write of the value, exactly what SET_FLOAT(Value, Variable) in that object\'s script would do at that '
    'moment (an int variable gets a whole number).',
]
HELP['New_Var'][-2:-2] = [
    '## Reset (v1.7.4: what changed)',
    'New_Var has an optional parameter, Reset: the events that put the variable back to Initial. Left out (or 0) '
    'New_Var is exactly as before (old scripts compile to the same words and do the same in game).',
    '- Reset=2 (landing): a combo counter that starts again whenever the fighter lands; Reset=1 (KO), 4 (ledge grab), '
    '8 (hit), or a sum (6 = landing or ledge). The names work too: Reset=landing|ledge.',
    '- It is kept in the command (bits 8-11 of the Scope word); Sm4shCommand shows Reset=... only when it isn\'t 0.',
    '- Every time New_Var runs it sets the reset again (Scope object or move): put it at the top of the move\'s script, '
    'or of a script that always runs. A later New_Var for the same name with Reset 0 takes the reset away.',
    '- Needs exe_v46w (exe_v46w_vars or later). An older exe reads a New_Var with Reset as Scope object: the variable '
    'works, it just never resets.',
    '',
] + _RESETS + ['']
HELP['Var_Reset_Set'] = [
    '## How it works',
    'Gives any variable a reset: when Reset\'s events happen to the Owner, the Variable is set to Value (as SET_FLOAT '
    'would do it in the Owner\'s script). New_Var(..., Reset=...) does this for its own variable with its Initial; '
    'this command does it for any variable: VAR_0-VAR_31, TIMER_0-TIMER_15, a New_Var name (with a value of your own), '
    'and the position / input / state variables (SELF_INPUT_OFF, ...: then the write acts on their target as SET_FLOAT '
    'does). It runs once where it is: the reset stays until it is changed or removed, or the Owner is set up again (its '
    'respawn, a projectile\'s next shot).',
    '',
    '## Parameters',
    '- Variable: the variable, as the Owner sees it (Owner 3 and VAR_24: player 1\'s own VAR_24).',
    '- Reset: the events (bits, add them): 1 KO, 2 landing, 4 ledge grab, 8 hit. 0 removes the variable\'s reset.',
    '- Value: what it is set to.',
    '- Owner: whose events, and whose variable: 0 this object, 1 the nearest opponent, 2 the last fighter this one hit, '
    '3-10 player slots 1-8, 11 the last fighter that hit this one, 12 the fighter this attack hit (as the other '
    'commands\' Target).',
    '',
] + _RESETS + [
    '',
    '## Gotchas',
    '- Up to 31 resets per object (a 32nd is refused; changing or removing one always works), up to 48 objects with '
    'resets (past that the oldest object\'s go).',
    '- A variable written through another fighter (SLOT2_SHARED_0 from Owner 0) changes when THIS object has the event; '
    'to follow the other fighter\'s events give its slot as Owner.',
    '- A KO reset happens once per KO: after it the reset keeps its other events.',
    '',
    'MSC (no ACMD command there): WorkModule(0, index, 0x0F0003CA) (VAR_RESET_ID) picks the variable 0x0F000000 + index '
    '(VAR_0 is 0x300, a New_Var slot 0x380 + slot, SELF_INPUT_OFF 0x115: an index, so the float holds it exactly), '
    '0x0F0003CB (VAR_RESET_VALUE) its value, 0x0F0003CC (VAR_RESET_OWNER) the Owner, then WorkModule(0, mask, '
    '0x0F0003CD) (VAR_RESET) sets it (0 removes it); reading VAR_RESET gives the picked variable\'s mask. Write the '
    'four together, in that order.',
    '',
    NOT_VIEWER,
    'Needs exe_v46w (exe_v46w_vars or later: tools/var_reset_cave.py). Without it a script that uses this command '
    'won\'t load properly: ship the executable with any script that uses it.',
]
_k = sum(1 for _l in EXAMPLES['New_Var'] if _l.startswith('// Example'))
EXAMPLES['New_Var'] = EXAMPLES['New_Var'] + [
    '',
    '// Example %d (v1.7.4, exe_v46w: Reset): a combo counter that starts again when the fighter lands. Every hit of' % (
        _k + 1),
    '// this aerial adds 1 (Reset=2: back to 0 on landing); from the third hit in the same airtime the hit is stronger',
    'New_Var(Name=combo, Type=int, Initial=0, Scope=object, Reset=2)',
    'FRAME(Frames=6)',
    'Int_Var_Compare(Variable=combo, Method=3, Value=2)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=11, BKB=50, Size=6, Z=8),
    '}',
    'Else(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=6, Size=5, Z=8),
    '}',
    'FRAME(Frames=8)',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    INC_INT(Variable=combo)',
    '}',
    'Remove_All_Hitboxes()',
    '',
    '// Example %d (v1.7.4, exe_v46w: Reset): a move usable once per airtime, given back on landing or a ledge grab' % (
        _k + 2),
    '// (Reset=6 = 2 + 4). The flag is set when the move is used; the move\'s MSC (or a check in its first frames)',
    '// reads it, e.g. Float_Var_Compare(Variable=air_used, Method=0, Value=1) at frame 1 to cut it short',
    'New_Var(Name=air_used, Type=int, Initial=0, Scope=object, Reset=landing|ledge)',
    'Float_Var_Compare(Variable=air_used, Method=0, Value=1)',
    'True(Offset=0){',
    '    // used already this airtime: no hitbox this time',
    '    SET_FLOAT(Value=1, Variable=VAR_9)',
    '}',
    'Else(Offset=0){',
    '    SET_INT(Value=1, Variable=air_used)',
    '    SET_FLOAT(Value=0, Variable=VAR_9)',
    '}',
    '',
    '// Example %d (v1.7.4, exe_v46w: Reset): a power-up for the rest of the stock, cleared by a KO (Reset=1): the taunt' % (
        _k + 3),
    '// sets it to 1.3, the attacks multiply their damage by it (Damage=buff in an Extra hitbox would read it too)',
    'New_Var(Name=buff, Type=float, Initial=1, Scope=object, Reset=KO)',
    'FRAME(Frames=20)',
    'SET_FLOAT(Value=1.3, Variable=buff)',
    '',
    '// Example %d (v1.7.4, exe_v46w: Reset): a charge kept between uses, lost when the fighter is hit (Reset=8)' % (
        _k + 4),
    'New_Var(Name=stored, Type=int, Initial=0, Scope=object, Reset=hit)',
    'Input_Compare(Target=0, Input=1, Method=0, Value=1)',
    'True(Offset=0){',
    '    INC_INT(Variable=stored)',
    '}',
    'Int_Var_Compare(Variable=stored, Method=3, Value=60)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=20, BKB=70, Size=8, Z=10),
    '    SET_INT(Value=0, Variable=stored)',
    '}',
]
EXAMPLES['Var_Reset_Set'] = [
    '// Example 1: VAR_0 (a combo counter kept in a plain variable) back to 0 when this fighter lands',
    'Var_Reset_Set(Variable=VAR_0, Reset=2, Value=0, Owner=0)',
    '',
    '// Example 2: TIMER_3 (a cooldown) ended at once by a KO or a ledge grab (1 + 4)',
    'Var_Reset_Set(Variable=TIMER_3, Reset=5, Value=0, Owner=0)',
    '',
    '// Example 3: a lockout on the fighter this attack hit (Target 12): its controller off now, and back on when',
    '// it is hit by anyone or KO\'d (Owner 12, its own SELF_INPUT_OFF, Reset 1 + 8); if THIS fighter is KO\'d first,',
    '// its own reset turns that fighter\'s controller back on too (Owner 0, LASTHIT_INPUT_OFF as this one sees it:',
    '// target 2 still names it once the attack is over; ATKHIT_ wouldn\'t)',
    'Input_Set(Target=12, Input=21, Value=1)',
    'Var_Reset_Set(Variable=SELF_INPUT_OFF, Reset=9, Value=0, Owner=12)',
    'Var_Reset_Set(Variable=LASTHIT_INPUT_OFF, Reset=1, Value=0, Owner=0)',
    'WAIT(Frames=40)',
    'Input_Set(Target=12, Input=21, Value=0)',
    'Var_Reset_Set(Variable=SELF_INPUT_OFF, Reset=0, Value=0, Owner=12)',
    'Var_Reset_Set(Variable=LASTHIT_INPUT_OFF, Reset=0, Value=0, Owner=0)',
    '',
    '// Example 4: a New_Var name with a value of its own (not its Initial): heat back to 50 on landing',
    'New_Var(Name=heat, Type=float, Initial=0, Scope=object)',
    'Var_Reset_Set(Variable=heat, Reset=2, Value=50, Owner=0)',
    '',
    '// Example 5: the same as MSC would set it, from variables (VAR_RESET_ID = the index, 0x301 for VAR_1)',
    'SET_FLOAT(Value=769, Variable=VAR_RESET_ID)',
    'SET_FLOAT(Value=0, Variable=VAR_RESET_VALUE)',
    'SET_FLOAT(Value=0, Variable=VAR_RESET_OWNER)',
    'SET_FLOAT(Value=8, Variable=VAR_RESET)',
]

# --- rapid_setoff v1: Hitbox_Hold (tools/hitbox_hold_cave.py, exe_v46y_hold) ------------------------------------------
GROUP['Hitbox_Hold'] = 'Hitboxes & hits'
HELP['Hitbox_Hold'] = [
    '## How it works',
    'Marks a hitbox that is out (made earlier in the script by Hitbox / Special_Hitbox / Extended_Special_Hitbox / '
    'Extra_... with the same ID) so that its hits don\'t move the victim: the launch speed the hit gives (knockback x '
    '0.03 along the angle, what slides a grounded victim along the floor or sends an airborne one away) is 0. '
    'Everything else is the hit\'s own, as without the mark: damage, hitstun (and an Extra hitbox\'s HitstunMul), '
    'hitlag, SDI, the flinch / reaction animation, shield damage, the hit sound and effect. The hitbox itself is not '
    'changed (its angle stays: keep the real one, 361 for a rapid jab).',
    'Ultimate\'s rapid-jab loop hits (ATTACK_SETOFF_KIND_OFF, angle 361, a small knockback) keep the victim in the '
    'hits\' reach; in Smash 4 the same 361 hit sends a grounded victim at 0 degrees and every hit slides it about 2 '
    'units, out of reach after a few. The port pipeline (tools/ultimate_acmd.py) gives such hits Hitbox_Hold(ID, 1) '
    'with Ultimate\'s own angle. (Ultimate\'s setoff kind itself is the clank behaviour, which Smash 4\'s Clang / '
    'Rebound parameters already carry: ON = Clang 1 Rebound 1, OFF = Clang 1 Rebound 0, THRU = Clang 0.)',
    '',
    '## Parameters',
    '- ID: the hitbox\'s ID (Part doesn\'t matter: Smash 4 keeps one hitbox per ID). -1: every hitbox ID of this '
    'object at once (fighters have 10, a projectile its own count). An ID the object doesn\'t have: nothing.',
    '- Mode:',
    '  - 0: off (the game\'s knockback travel again).',
    '  - 1: ground hold. A victim standing on the ground when hit, whose launch doesn\'t point upward, stays where it '
    'is: 361 under 60 knockback (0 degrees), angles 0 / 180, downward angles. A hit that launches it upward (361 at 60 '
    'knockback or more, any rising angle) and a victim in the air go as normal. The rapid-jab setting: the loop holds '
    'a standing opponent, an airborne one is carried a little as in Ultimate, the finisher launches.',
    '  - 2: always. No victim is moved, on the ground or in the air, whatever the knockback (an airborne one still '
    'falls with gravity, a big hit still plays its tumble). For drills and multi-hits that should hold everything.',
    '  - Any other value: as 0.',
    '',
    '## When it ends',
    '- It belongs to that hitbox: the next hitbox command with the same ID (a new hitbox in that slot, plain or Extra) '
    'starts without it; Remove_All_Hitboxes / Remove_Hitbox take it away with the hitbox. So in a loop that makes the '
    'hitbox again, give Hitbox_Hold again after each hitbox command.',
    '- Change_Hitbox_Damage / Change_Hitbox_Size keep it (the same hitbox).',
    '',
    '## Gotchas',
    '- Order: the hitbox command first, then Hitbox_Hold, in the same frame (a Hitbox_Hold before its hitbox marks the '
    'old one, which the new one then replaces).',
    '- It only removes the knockback travel. The victim\'s own movement, SDI (the hitbox\'s SDI multiplier), a slope '
    'and being pushed by other fighters still move it; the attacker\'s own movement (a rapid jab that walks) isn\'t '
    'held either.',
    '- Hits only: a hit on a shield keeps its shield push (Ultimate\'s ATK_SET_SHIELD_SETOFF_MUL has no Smash 4 '
    'counterpart).',
    '- Mode 1 decides by where the victim was when hit (on the ground or not) and the launch the hit gives: a grounded '
    'victim a spike (downward angle) would bounce is held too.',
    '- Projectiles (articles) can use it in their own scripts, on their own hitbox IDs.',
    '',
    'Hitbox Viewer (v1.7.37): the hitbox\'s Hold row (its info panel, under the list) shows the mode from the '
    'frame it runs, and the knockback calculator holds the victim (a Hold line; the trajectory is zeroed: Mode 2 always, '
    'Mode 1 for a grounded victim the hit doesn\'t lift).',
    'Hitbox Viewer (v1.7.38): the physics dummy (Dummy tab) is held the same way: it takes each loop hit where it '
    'stands (Remove_All_Hitboxes between loops lets the next one hit it), its percent counting up.',
    'Needs exe_v46y_hold (tools/hitbox_hold_cave.py; exe_v46x_whipmot + it). Without it a script that uses this '
    'command won\'t load properly: ship the executable with any script that uses it.',
]
EXAMPLES['Hitbox_Hold'] = [
    '// Example 1: a rapid-jab loop hit (Byleth\'s, from Ultimate\'s Attack100: 0.4%, angle 361, KBG 10, BKB 12 / 10,',
    '// +3 hitstun). Each loop makes the hitboxes again, so each gets Hitbox_Hold again; Mode 1: a standing opponent',
    '// stays in reach, one in the air is carried a little',
    'FRAME(Frames=2)',
    _hitbox('Extra_Special_Hitbox', ID=0, Damage=0.4, Angle=361, KBG=10, BKB=12, Size=6, Y=7, Z=9, Hitlag=0.4,
            SDI=0.7, Rebound=0, SFXLevel=0, SFXType=3, Type=10, Rehit=0, HitstunMul=-3),
    _hitbox('Extra_Special_Hitbox', ID=1, Damage=0.4, Angle=361, KBG=10, BKB=10, Size=6, Y=7, Z=18, Hitlag=0.4,
            SDI=0.7, Rebound=0, SFXLevel=0, SFXType=3, Type=10, Rehit=0, HitstunMul=-3),
    'Hitbox_Hold(ID=0, Mode=1)',
    'Hitbox_Hold(ID=1, Mode=1)',
    'WAIT(Frames=1)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: a multi-hit drill that holds its victim wherever it is, ground or air (Mode 2), every 4 frames',
    '// for 5 hits; the last hit (made without Hitbox_Hold) launches',
    'FRAME(Frames=6)',
    _hitbox('Special_Hitbox', ID=0, Damage=1.5, Angle=80, KBG=30, BKB=25, Size=5, Y=6, Z=10, Hitlag=0.5, SDI=0.5,
            Rehit=4),
    'Hitbox_Hold(ID=0, Mode=2)',
    'FRAME(Frames=26)',
    _hitbox('Special_Hitbox', ID=0, Damage=4, Angle=45, KBG=120, BKB=50, Size=7, Y=6, Z=10),
    'FRAME(Frames=28)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: a normal hit, for comparison: the same 361 hit with no Hitbox_Hold. Under 60 knockback it slides',
    '// a standing opponent back along the floor (0 degrees, knockback x 0.03 a frame), in the air it sends it at',
    '// about 45 degrees: the game\'s own knockback',
    'FRAME(Frames=2)',
    _hitbox('Special_Hitbox', ID=0, Damage=0.4, Angle=361, KBG=10, BKB=12, Size=6, Y=7, Z=9, Hitlag=0.4, SDI=0.7),
    '',
    '// Example 4: every hitbox of this move held at once (ID -1), then let go for the last frames of the move',
    'FRAME(Frames=4)',
    _hitbox('Hitbox', ID=0, Damage=2, Angle=361, KBG=20, BKB=20, Size=4, Z=6),
    _hitbox('Hitbox', ID=1, Damage=2, Angle=361, KBG=20, BKB=20, Size=4, Z=12),
    'Hitbox_Hold(ID=-1, Mode=1)',
    'FRAME(Frames=20)',
    'Hitbox_Hold(ID=-1, Mode=0)',
]

# --- camera_effects v1: Effect_Camera (tools/camera_effect_cave.py, exe_v46z_camfx) --------------------------------------
SUBGROUPS.insert(SUBGROUPS.index('Variables'), 'Effects')
GROUP['Effect_Camera'] = 'Effects'
_ov = GROUP_HELP[NEW_GROUP]
_ov.insert(next(i for i, x in enumerate(_ov) if x.startswith('- Time & stage')) + 1,
           '- Effects (exe_v46z_camfx): an effect attached to the camera (Effect_Camera): screen overlays, bursts in '
           'front of the camera, vignettes.')
GROUP_HELP[NEW_GROUP + ' / Effects'] = [
    'Effects the game can\'t place with its own commands. Effect_Camera (exe_v46z_camfx, tools/camera_effect_cave.py) '
    'starts an effect attached to the camera the game draws with: in front of it, facing it, following its moves and '
    'zooms every frame, for full-screen overlays (a time stop\'s darkening), bursts in front of the camera (glass '
    'shattering) and vignettes. It is the object\'s own effect: the EFFECT commands\' IDs, EFFECT_OFF_KIND '
    '(Terminate_Graphic_Effect) and LAST_EFFECT_SET_COLOR / _ALPHA / _RATE work on it.',
    '',
    'Smash 4\'s particle runtime (eft) has no camera / screen-space mode of its own (an emitter follows its emitter set '
    'or the world; billboards turn single particles, not the set), so the patched executable sets the effect\'s matrix '
    'from the camera every frame (docs/native-notes.md "Camera effects").',
]
HELP['Effect_Camera'] = [
    '## What it does',
    'Starts an effect (as EFFECT / EFFECT_FOLLOW do: the fighter\'s bank or the common one, by its ID) and keeps it '
    'attached to the camera: every frame, before the effects are drawn, its place, turn and size are set from the '
    'camera the game is drawing with (the same eye / target / up / FOV the renderer gets, the camera shake included). '
    'So it stays over the screen whatever the camera does: zooming in and out as fighters spread, panning, a Final '
    'Smash or a close-up camera.',
    'Camera space: X to the screen\'s right, Y up, Z forward (into the screen) from the eye. The effect\'s own axes are '
    'the screen\'s: its X right, its Y up, its Z toward you, so a flat effect authored in its XY plane (a quad, a '
    'billboard) faces the camera as it is.',
    '',
    '## Parameters',
    '- Graphic: the effect\'s ID, as the EFFECT commands take it: 0x1000000 + n a common effect (0x1000013 ...), '
    '0x3KK0000 + n one of the fighter\'s bank (KK its kind: 0x341 Supamario, 0x30C Ganondorf). A projectile\'s script '
    'uses its owner\'s bank as usual.',
    '- X, Y: where on the screen, from its centre: X right, Y up. Mode 0 / 2: in units (at distance Z). Mode 1: in half '
    'the screen\'s height: Y 1 is the top edge, -1 the bottom; X 1 is a half height right (the sides of a 16:9 screen '
    'are at X -1.78 and 1.78).',
    '- Z: the distance in front of the camera (units, from the eye along the view). It has to be past the camera\'s '
    'near clip (2 in battle): anything closer is put at near + 1 (3). Mode 1: 0 (or less) is 20. Fighters and the stage '
    'are 80-300 units away in a normal match, so an effect at 10-30 is in front of all of them.',
    '- XRot, YRot, ZRot: the effect\'s own turn in degrees, applied Rz Ry Rx as the EFFECT commands do, in camera '
    'space (ZRot 90 turns it a quarter round on the screen; XRot 90 lays an XZ plate, eft\'s particle type 2, flat to the '
    'screen). Mode 2: in world space.',
    '- Size: its scale. Mode 0 / 2: as EFFECT\'s Size. Mode 1: each of the effect\'s units is Size half screen heights: '
    'a quad 2 units across (-1 to 1) at Size 1 covers the screen\'s height exactly, at Size 1.78 a 16:9 screen\'s width '
    '(use a little more, 1.9, so its edges never show). Bank effects are much bigger than 2 units: see Sizing below.',
    '- Mode:',
    '  - 0: follow the camera: place and turn, Size as given. As the camera zooms its FOV, the effect covers more or '
    'less of the screen (as anything at a fixed distance would).',
    '  - 1: fixed to the screen: as 0, and X, Y and Size are scaled with the distance x tan(FOV / 2) (the half height '
    'the screen shows at that distance), so it covers the same part of the screen however the camera zooms or moves. '
    'For full-screen overlays, vignettes, anything that belongs to the screen.',
    '  - 2: position only: it moves with the camera, its turn stays the world\'s (XRot / YRot / ZRot in world space, no '
    'turning as the camera tilts): weather and particles that should fall straight down in front of the camera.',
    '  - Any other value: 0.',
    '- Frames: 0: it lasts until it ends by itself (a one-shot effect, when its particles are gone) or is killed '
    '(Terminate_Graphic_Effect with its Graphic). N > 0: it is faded out after N frames (the '
    'emitters stop, live particles die out, still attached to the camera until they are gone).',
    '- Flags: bit 1 (Flags=1): unslowed: the game\'s slow-motion (Time_Scale, Final Smashes\' slow) and the owner\'s own '
    'effect rate (its hitlag, Target_Time_Scale) don\'t slow the effect\'s animation (the game\'s '
    'LAST_EFFECT_SET_DISABLE_SYSTEM_SLOW and a rate of 1 together). Other bits: 0 (reserved).',
    '',
    '## Sizing (read this before picking Size)',
    '- An effect\'s particles are sized in units by its bank: a billboard\'s "scale" is its quad\'s full width (the quad '
    'runs -0.5 to 0.5). Common and fighter effects are big: their flares and smokes are 10-40 units wide, made for a '
    'fighter 15 units tall.',
    '- Mode 1: on screen, a particle of scale W at Size S is W x S / 2 screen heights wide. A 20-unit flare at Size 0.1 is '
    'a whole screen height; at Size 1 it is 10 screen heights (everything covered). Typical Mode 1 sizes for bank effects: '
    '0.02-0.2. Size 1-2 is for effects authored as a unit quad (-1 to 1 or 2 units wide).',
    '- Mode 0 / 2: a particle of scale W at Size S is W x S units wide at distance Z, where the screen is about 0.75 x Z '
    'units tall (2 x Z x tan(20.5 degrees) at the battle camera\'s rest FOV): a 22-unit smoke at Z 30 and Size 1 fills '
    'the screen, at Size 0.25 a quarter of it.',
    '- Check what an ID really is (its emitters, blend, sizes) before using it: some common IDs\' names in the tooltips '
    'are wrong. 0x1000042, labelled "Multiple white stars flashing", is PtcCommonThunder: additive white / orange '
    'flashes 8-40 units wide, looping; as a camera effect at Mode 1 Size 0.08 it blows the screen out to white '
    '(camera_effects v1\'s test). Additive effects (ptcl blend 1) can\'t be darkened by LAST_EFFECT_SET_COLOR: black '
    'makes them invisible, white ones stay white.',
    '',
    '## Ending it, and the other effect commands',
    '- Terminate_Graphic_Effect(Graphic=the same ID, ...) ends it like any of the object\'s effects (KillParticles=1: at '
    'once; 0: the emitters stop and the particles die out). Frames does the same by itself.',
    '- LAST_EFFECT_SET_COLOR / _ALPHA / _RATE / _SCALE_W right after it apply to it (it is the object\'s last effect). A '
    'darkening is an alpha-blended effect (blend 0, normal) set to black with an alpha: an additive effect (blend 1) can '
    'only brighten, black adds nothing.',
    '- LAST_EFFECT_SET_COLOR\'s Red / Green / Blue are 0-255, as in the game\'s own scripts (its handler divides them by '
    '255): they multiply the effect\'s own colours, 255 leaving a channel as the effect has it (over 255 brightens it). '
    'A white effect (the darkening quads) shows the colour as given: (0, 90, 255) is blue. Values of 0-1 are black: '
    'camera_effects v5\'s test passed (0, 0.35, 1) for blue and got black squares. A black darkening "works" at any '
    'scale, as 0 is 0. LAST_EFFECT_SET_ALPHA is in percent (100 opaque).',
    '- A status change doesn\'t end it (as for EFFECT): a looping effect goes on until Frames or '
    'Terminate_Graphic_Effect ends it, so give a looping one either.',
    '- It is hidden while its owner is hidden (VisibilityModule, Kirby\'s Stone): the game switches every effect of the '
    'module with the model\'s visibility.',
    '',
    '## Time (Stage_Freeze, Time_Scale)',
    '- It keeps drawing and following the camera during Stage_Freeze, Time_Scale and Target_Time_Scale: the matrix is set '
    'in the effects\' own frame pass, which runs every displayed frame (Stage_Freeze stops only the stage; the effects '
    'go on).',
    '- Its animation: during Time_Scale\'s slow-motion (1/N) the game\'s effects play at 1/N; so does this one unless '
    'Flags=1. A time-stop overlay wants Flags=1 (it plays at full speed while the match is slowed).',
    '- Frames counts displayed frames (slow-motion included): Frames=90 is 1.5 seconds on screen whatever the time scale. '
    'Pausing the game stops it.',
    '',
    '## Gotchas',
    '- Draw order: it is a 3D effect, drawn with the other effects: under the HUD (damage panels, timer, the pause '
    'screen: they are drawn after the 3D scene and stay on top). At distance 10-30 it covers the stage and the '
    'fighters (they are farther); another effect drawn later in the same pass can still show over it (particles don\'t '
    'write depth), as can effects closer to the camera than it.',
    '- Depth: keep Z past the near clip (3 or more) and in front of whatever it should cover. Its own depth bias '
    '(the emitter\'s camera offset, ptcl 0x4D0) still applies.',
    '- Emitters that don\'t follow: an emitter with follow type 1 or 2 (ptcl 0x310) leaves its particles where they were '
    'emitted, in the world: when the camera moves, those particles stay behind (the effect itself follows). Bursts '
    'during a still camera (a time stop) look right; for an overlay that has to stay put while the camera moves, use '
    'emitters with follow type 0 (tools/ptcl.py sets 0x310).',
    '- Billboard particles (type 0) face the camera anyway (since v5 exactly: the game\'s 2.5D mode used to draw them '
    'in the world\'s XY plane); plates and meshes face it through the effect\'s turn above.',
    '- Shape: a darkening overlay needs a square texture. A flash or glow texture (round) makes a disc, however the quad '
    'is placed: camera_effects v3\'s test square (the common RayGunShotFlash2_Copy1, black) drew as a circle; v4\'s '
    'has a solid white texture (tools/ptcl.py set_texture).',
    '- Size: the effect\'s own size in its bank is what Size scales: measure it (Sm4shCommand\'s Hitbox Viewer, or try '
    'Size 1 and look) before working out a full-screen Size. FOV: the battle camera\'s was 30 degrees (0.524 rad) '
    'in v3\'s log (training; the default camera\'s is 41) and changes as it zooms; Mode 1 follows it, Mode 0 doesn\'t.',
    '- Several cameras: it follows the camera of the TV image (the effect camera table\'s first entry, the one the battle '
    'is drawn with). A second view (the GamePad\'s, Cemu\'s second window when it shows the battle from elsewhere) '
    'draws the same effect at the same place in the world: it can be off screen or out of place there.',
    '- 16 camera effects at once (all objects together): a 17th fades the oldest out (it stops following).',
    '- It needs a match (a camera): in menus / the results it starts nothing.',
    '- Unlike Graphic_Effect (FOOT_EFFECT, refused in the air) it is never refused: it uses the module\'s world request '
    '(the one MSC\'s EffectModule uses), which has no ground check.',
    '',
    '## What changed in camera_effects v3 (exe_v46z_camfx3)',
    '- v2\'s in-game test placed the effects far from the camera, fixed in the world (the corner stars sat on the '
    'stage, up and right of the fighter, and stayed there while the camera moved). v3 makes the camera matrix win '
    'wherever the game could replace it: eft is given it again right after the game\'s own update of the effect '
    '(0x0334E0C8: its follow, billboard and offset passes can no longer move it), the effect\'s position and scale '
    'fields hold the same place, and when the effect camera table has no camera the camera manager\'s own one is '
    'used. Parameters and maths are unchanged; scripts need no change.',
    '- The battle camera\'s near and far clips are fitted to the stage every frame (0x02D27D74): the near clip can be '
    'well past 3. A Z closer than the near clip is drawn at the near clip + 1 (Mode 1 keeps its place and size on the '
    'screen; in Mode 0 / 2 it then looks smaller).',
    '- Stage_Freeze(1) no longer whites the screen out (its own v3 change, confirmed in game): a time stop with a '
    'darkening overlay now shows the overlay (Example 1).',
    '',
    '## What changed in camera_effects v4 (exe_v46z_camfx4): the particles follow the camera',
    '- v1-v3\'s particles never followed the camera: they stayed where the effect started, in the world (a centred '
    'effect looked right until the camera moved; the corner stars were never in their corner). The game gives an '
    'effect\'s particle emitter set a new matrix only when its own update rebuilt or turned it that frame '
    '(0x0334EEB0), and the flag that keeps the camera matrix skips that rebuild. v3 re-gave the matrix to the '
    'effect\'s model (+0x20), which particle effects don\'t have. v4 gives it to the particle emitter sets themselves '
    '(eft\'s own setter) before and after the game\'s update, every frame.',
    '- Nothing to change in scripts.',
    '',
    '## What changed in camera_effects v5 (exe_v46z_camfx5): CPU particles (the dizzy stars) in their place',
    '- v4\'s test: the squares and the smoke followed the camera, but the corner dizzy stars were drawn as small stars '
    'near the screen\'s centre, drifting with the stage when the camera panned. The world request this command uses '
    'switches on Smash\'s 2.5D mode for the effect (instance byte +0x1A3), and in that mode the game\'s particle '
    'callback (0x033508C0) squashes every CPU particle\'s depth toward the stage plane: world Z x 0.07. Near the stage '
    'nobody sees it; 20 units in front of the camera it put the stars on the stage, ten times smaller and near the '
    'centre. GPU particles (emitter flag 0x00800000: the square, the smoke) were never squashed.',
    '- v5 turns the 2.5D mode off for camera effects (at the request and every frame), with its other two parts: the '
    'emitter set\'s billboard switch (eft\'s emp1.z back to 1.0: billboards face the camera exactly) and the model\'s '
    'depth squash.',
    '- Which effects work now: any bank effect, CPU or GPU particles, simple or complex emitters, with a model or not. '
    'What still matters: the emitters\' follow type (0 follows; 1 / 2 leave particles where they were emitted, see '
    'Gotchas) and Size (bank effects are big: see Sizing). Scripts need no change; an effect that relied on v4\'s '
    'squashed (10 x smaller) CPU particles is now its real size: lower its Size.',
    '',
    'The Hitbox Viewer draws it in front of its own view (it has no game camera: X / Y from the view\'s centre, Mode 1 in '
    'half the view\'s height; Z changes nothing in that flat view) and lists it with the effects; Frames ends it there '
    'too.',
    'Needs exe_v46z_camfx (tools/camera_effect_cave.py; exe_v46y_hold + it; v5: exe_v46z_camfx5). Without it a script '
    'that uses this command won\'t load properly: ship the executable with any script that uses it.',
]
EXAMPLES['Effect_Camera'] = [
    '// Example 1: a time stop. The stage freezes for 90 frames and the screen darkens: the fighter\'s own darkening',
    '// effect (here 0x3410012: an alpha-blended unit quad, -1 to 1, its emitter following: ptcl 0x310 = 0) fixed to',
    '// the screen (Mode 1) at Size 1.9 (a 16:9 screen is 1.78 half heights wide), black at 55% alpha, unslowed',
    'FRAME(Frames=12)',
    'Stage_Freeze(On=1, Frames=90)',
    'Effect_Camera(Graphic=0x3410012, X=0, Y=0, Z=20, XRot=0, YRot=0, ZRot=0, Size=1.9, Mode=1, Frames=90, Flags=1)',
    'LAST_EFFECT_SET_COLOR(Red=0, Green=0, Blue=0)',
    'LAST_EFFECT_SET_ALPHA(Alpha=55)',
    '',
    '// Example 2: glass shattering in front of the camera as the time stop ends: a one-shot burst 25 units in front',
    '// of the eye (Mode 0), turned 15 degrees on the screen, over the darkening; the darkening is ended at the same',
    '// time (its emitters stop, its particles fade)',
    'FRAME(Frames=100)',
    'Effect_Camera(Graphic=0x3410013, X=0, Y=0, Z=25, XRot=0, YRot=0, ZRot=15, Size=1.2, Mode=0, Frames=0, Flags=1)',
    'Terminate_Graphic_Effect(Graphic=0x3410012, KillParticles=0, KillImmediately=0)',
    '',
    '// Example 3: a vignette while a smash attack charges: a ring that darkens the screen\'s edges (Mode 1, the same',
    '// part of the screen however the camera zooms), at 70% alpha, ended when the attack comes out',
    'FRAME(Frames=4)',
    'Effect_Camera(Graphic=0x3410014, X=0, Y=0, Z=15, XRot=0, YRot=0, ZRot=0, Size=1.9, Mode=1, Frames=0, Flags=0)',
    'LAST_EFFECT_SET_ALPHA(Alpha=70)',
    'FRAME(Frames=10)',
    'Terminate_Graphic_Effect(Graphic=0x3410014, KillParticles=1, KillImmediately=1)',
    '',
    '// Example 4: the common dizzy stars (0x100002C: alpha-blended stars 2.4-4 units wide on a ring 8.6 units across)',
    '// pinned to the screen\'s top-right for 1.5 seconds (Mode 1: X 1.4, Y 0.7 half screen heights). Size 0.05: a',
    '// 4-unit star is 4 x 0.05 / 2 = 0.1 screen heights (bank effects are big: Mode 1 sizes 0.02-0.2; see Sizing)',
    'Effect_Camera(Graphic=0x100002C, X=1.4, Y=0.7, Z=20, XRot=0, YRot=0, ZRot=0, Size=0.05, Mode=1, Frames=90, Flags=0)',
    '',
    '// Example 5: Mode 2: falling particles that move with the camera but keep the world\'s up (they fall straight',
    '// down however the camera tilts), 40 units ahead and 10 above the view\'s centre, for 2 seconds',
    'Effect_Camera(Graphic=0x3410015, X=0, Y=10, Z=40, XRot=0, YRot=0, ZRot=0, Size=1, Mode=2, Frames=120, Flags=0)',
    '',
    '// Example 6 (v3 / v4): what v1-v3 got wrong in game: a time stop whose darkening (a square effect: a round flash',
    '// texture makes a disc) stays over the whole screen while the camera pans to a moving opponent, with no white',
    '// flash (Stage_Freeze 1 is the flash-free freeze since v3; the particles follow the camera since v4)',
    'Stage_Freeze(On=1, Frames=120)',
    'Effect_Camera(Graphic=0x3410012, X=0, Y=0, Z=20, XRot=0, YRot=0, ZRot=0, Size=1.9, Mode=1, Frames=120, Flags=1)',
    'LAST_EFFECT_SET_COLOR(Red=0, Green=0, Blue=0)',
    'LAST_EFFECT_SET_ALPHA(Alpha=60)',
    '',
    '// Example 7 (v5): what v4 got wrong in game: the dizzy stars are CPU particles (complex emitters), which the',
    '// game\'s 2.5D mode squashed onto the stage (small, near the centre). Since v5 each corner\'s stars sit on',
    '// their corner\'s blue square (the fighter\'s white square quad, 2 units across: Size 0.1 = 0.1 screen heights;',
    '// the colour is 0-255: (0, 90, 255) blue, where v1.7.10\'s (0, 0.35, 1) was black) and both stay in the corners',
    '// while the camera zooms and pans',
    'Effect_Camera(Graphic=0x3410012, X=-1.4, Y=0.7, Z=20, XRot=0, YRot=0, ZRot=0, Size=0.1, Mode=1, Frames=120, Flags=1)',
    'LAST_EFFECT_SET_COLOR(Red=0, Green=90, Blue=255)',
    'Effect_Camera(Graphic=0x3410012, X=1.4, Y=-0.7, Z=20, XRot=0, YRot=0, ZRot=0, Size=0.1, Mode=1, Frames=120, Flags=1)',
    'LAST_EFFECT_SET_COLOR(Red=0, Green=90, Blue=255)',
    'Effect_Camera(Graphic=0x100002C, X=-1.4, Y=0.7, Z=20, XRot=0, YRot=0, ZRot=0, Size=0.05, Mode=1, Frames=120, Flags=0)',
    'Effect_Camera(Graphic=0x100002C, X=1.4, Y=-0.7, Z=20, XRot=0, YRot=0, ZRot=0, Size=0.05, Mode=1, Frames=120, Flags=0)',
]

# --- screen_invert v1: Screen_Invert (tools/screen_invert_cave.py, exe_v46z_inv) -----------------------------------------
GROUP['Screen_Invert'] = 'Effects'
_ov = GROUP_HELP[NEW_GROUP]
_ov.insert(next(i for i, x in enumerate(_ov) if x.startswith('- Effects (exe_v46z_camfx)')) + 1,
           '- Effects (exe_v46z_inv): the 3D picture as a photo-negative, greyed, darkened or tinted, faded in and out '
           '(Screen_Invert).')
GROUP_HELP[NEW_GROUP + ' / Effects'] += [
    '',
    'Screen_Invert (exe_v46z_inv, tools/screen_invert_cave.py) changes the colours of the whole 3D picture: a photo-'
    'negative at any strength, then saturation, brightness and a colour lift, faded in and out. It works on the game\'s '
    'own colour-correction pass (the 3x4 colour matrix the 3D picture is copied through, the one Screen_Tint drives), '
    'so it costs nothing to draw and the HUD isn\'t touched (docs/native-notes.md "Screen colour").',
]
HELP['Screen_Invert'] = [
    '## What it does',
    'Turns the 3D picture (stage, fighters, effects) into a photo-negative: white becomes black, blue becomes orange. '
    'After the negative it can grey the picture (Saturation), darken or brighten it (Brightness) and lift it toward a '
    'colour (Red / Green / Blue), so one command gives Xenoverse 2\'s time-stop look (an inverted, dark blue-grey '
    'world) or a white negative. It fades in and out and ends by itself after Frames, with Mode 0, or when the match '
    'ends / training resets.',
    'It is the game\'s own colour pass: every frame Smash 4 copies the finished 3D picture through a colour matrix '
    '(shader/copy_color.nsh, the PostEffectSettings block) that Screen_Tint and the Final Smash darkenings already '
    'use. The patched executable puts the filter after the game\'s own matrix, so a Screen_Tint showing at the same '
    'time is inverted with the rest of the picture. Nothing is drawn: no performance cost, no new effect.',
    '',
    '## Parameters',
    '- Mode: 1 starts the filter (or replaces the one showing: one filter at a time, whoever started it). 0 ends it: '
    'it fades out over this command\'s FadeOut (0: at once); the other parameters don\'t matter then.',
    '- Strength (float): how much negative. 1 = full (out = 1 - in). 0 = none (only Saturation / Brightness / the '
    'colour). In between is a blend of the picture and its negative, and **0.5 is an even mid-grey** (half of each: '
    'every colour meets its opposite). 0.3 is the picture with its contrast squashed, 0.7 the negative with its '
    'contrast squashed.',
    '- Frames (int): once faded in, held this many frames, then it fades out over FadeOut. 0 = held until Mode 0 or the '
    'match ends.',
    '- FadeIn (int): frames to fade in (0: at once). A filter already showing fades from where it is (no jump).',
    '- FadeOut (int): frames to fade out when Frames run out (0: off at once).',
    '- Saturation (float), after the negative: 1 keeps the colours, 0 grey (the game\'s own luma weights 0.299 / '
    '0.587 / 0.114), 0.3 washed out, 1.5 stronger.',
    '- Brightness (float), then a multiply: 1 kept, 0.8 a fifth darker, 1.2 brighter.',
    '- Red, Green, Blue (float, 0-255), then added: 0 nothing, 40 a clear lift, negative values take away. A mix '
    'toward a colour C by a fraction a is Brightness = 1 - a and Red / Green / Blue = a x C (a 25 % mix toward (60, '
    '80, 160): Brightness 0.75, 15 / 20 / 40).',
    '',
    '## The maths (per channel, 0-1)',
    'f(x) = Brightness x Sat(Strength x (1 - x) + (1 - Strength) x x) + RGB / 255, Sat(y) = Saturation x y + (1 - '
    'Saturation) x luma(y). While it fades, the picture is (1 - w) x + w f(x), w going 0 -> 1 over FadeIn and 1 -> 0 '
    'over FadeOut. With Strength 1 a fade passes through grey half-way (that is what half a negative is); a quick fade '
    '(0-6 frames) reads as a flash, a long one as the picture greying out and coming back inverted.',
    '',
    '## Timing',
    '- Frames and fades are counted in the effects\' frame, as Screen_Tint\'s own fades: they run through hitlag, '
    'Stage_Freeze and Time_Scale, and stop while the game is paused.',
    '- One filter for the whole screen: a second Screen_Invert (from any fighter) replaces the first; Mode 0 from any '
    'script ends it. Give a move that may be cut a Mode 0 in its exit, or a Frames, so it never stays on.',
    '- Ends with the match, a restart and a training reset (the game\'s own "clear every slow-motion", as Time_Scale and '
    'Stage_Freeze).',
    '',
    '## Gotchas',
    '- **The fighters are inverted too.** It works on the finished 3D picture. Xenoverse 2\'s BPE 78 inverts the world '
    'only (its stop keeps the fighters\' colours: its negative is drawn into the background before the characters); '
    'Smash 4 draws the stage and the fighters into one picture, so a world-only negative isn\'t possible this way.',
    '- **The HUD isn\'t touched** (damage panels, timer, names): it is drawn after the colour pass. Effects drawn into '
    'the 3D picture (Effect_Camera overlays included) are inverted with it.',
    '- **Strength 0.5 is grey**, not "half inverted": use 0.3 / 0.7 or a fade for something in between.',
    '- **Black stays black only at Strength 0**: a full negative turns the dark background of a stage white. Lower '
    'Brightness (0.6-0.8) keeps a negative from glaring.',
    '- **Screen_Tint before it is inverted**: a black Screen_Tint under a full Screen_Invert shows white. Use the '
    'Red / Green / Blue lift for the tint you want to see.',
    '- **Not in the Hitbox Viewer**: Sm4shCommand\'s viewer doesn\'t change its colours for it.',
    'Needs exe_v46z_inv (tools/screen_invert_cave.py; exe_v46z_camfx5 + it). Without it a script that uses this '
    'command won\'t load properly: ship the executable with any script that uses it.',
]
EXAMPLES['Screen_Invert'] = [
    '// Example 1: Xenoverse 2\'s time stop (Hit\'s Time Skip, BPE 78): at the catch the stage freezes and the picture',
    '// turns into a dark blue-grey negative (full negative, grey, a fifth darker, lifted toward blue: the values fit',
    '// to XV2\'s own frames), held until the punch, which ends it at once',
    'FRAME(Frames=12)',
    'Stage_Freeze(On=1, Frames=0)',
    'Screen_Invert(Mode=1, Strength=1, Frames=0, FadeIn=0, FadeOut=0, Saturation=0, Brightness=0.8, Red=19, Green=37, Blue=60)',
    'FRAME(Frames=28)',
    'Screen_Invert(Mode=0, Strength=0, Frames=0, FadeIn=0, FadeOut=0, Saturation=1, Brightness=1, Red=0, Green=0, Blue=0)',
    'Stage_Freeze(On=0, Frames=0)',
    '',
    '// Example 2: the white negative after the punch: a pale, almost colourless negative (greys squeezed toward',
    '// white), held 30 frames and faded out over 20',
    'Screen_Invert(Mode=1, Strength=1, Frames=30, FadeIn=0, FadeOut=20, Saturation=0.15, Brightness=0.6, Red=102, Green=104, Blue=110)',
    '',
    '// Example 3: a negative flash on a strong hit: full colour negative for 4 frames, out over 6',
    'FRAME(Frames=14)',
    _hitbox('Hitbox', ID=0, Damage=24, Angle=361, KBG=90, BKB=60, Size=6, Z=10),
    'Screen_Invert(Mode=1, Strength=1, Frames=4, FadeIn=0, FadeOut=6, Saturation=1, Brightness=1, Red=0, Green=0, Blue=0)',
    '',
    '// Example 4: half strength, faded in over 20 frames, held 60, out over 20: half a negative is an even grey, so',
    '// the 3D picture greys out and comes back (Strength 0.3 / 0.7 keep a low-contrast picture / negative instead)',
    'Screen_Invert(Mode=1, Strength=0.5, Frames=60, FadeIn=20, FadeOut=20, Saturation=1, Brightness=1, Red=0, Green=0, Blue=0)',
    '',
    '// Example 5: no negative: a greyscale "memory" look (Strength 0, Saturation 0, a warm 15 % lift), until ended',
    'Screen_Invert(Mode=1, Strength=0, Frames=0, FadeIn=30, FadeOut=0, Saturation=0, Brightness=0.85, Red=30, Green=20, Blue=5)',
    'FRAME(Frames=120)',
    'Screen_Invert(Mode=0, Strength=0, Frames=0, FadeIn=0, FadeOut=30, Saturation=1, Brightness=1, Red=0, Green=0, Blue=0)',
]

# --- model_commands v1: Outline_Set (tools/outline_cave.py) and Mesh_Visibility (tools/mesh_vis_cave.py), exe_v46z_outline
GROUP['Outline_Set'] = 'Effects'
GROUP['Mesh_Visibility'] = 'Animation'
_ov = GROUP_HELP[NEW_GROUP]
_ov.insert(next(i for i, x in enumerate(_ov) if x.startswith('- Effects (exe_v46z_inv)')) + 1,
           '- Effects (exe_v46z_outline): a coloured glow on an object\'s silhouette edges, a rim light that can pulse '
           'and tint the body (Outline_Set).')
_ov.insert(next(i for i, x in enumerate(_ov) if x.startswith('- Animation:')) + 1,
           '- Animation (exe_v46z_outline): hide or show a model part (mesh) by name, for this animation or until '
           'changed (Mesh_Visibility).')
GROUP_HELP[NEW_GROUP + ' / Effects'] += [
    '',
    'Outline_Set (exe_v46z_outline, tools/outline_cave.py) colours the fighter shaders\' own rim light per object: a '
    'glow at the silhouette edges (the parts of the model seen edge-on), optionally pulsing and with a body tint. '
    'Nothing new is drawn: it is one more value in the uniform block the game fills for the model every frame '
    '(docs/native-notes.md "Outline").',
]
GROUP_HELP[NEW_GROUP + ' / Animation'] += [
    '',
    'Mesh_Visibility (exe_v46z_outline, tools/mesh_vis_cave.py) hides or shows one of an object\'s meshes by name, '
    'over the motion\'s visibility animation and the visibility groups (Model_Changer): for the rest of the animation '
    '(as vanilla visibility changes) or until changed (docs/native-notes.md "Mesh visibility").',
]
HELP['Outline_Set'] = [
    '## What it does',
    'Puts a coloured glow on the edges of an object\'s silhouette: where the model turns away from the camera (the '
    'outline of the body, the arms\' and legs\' edges) it is lit in the colour, fading to nothing where the surface '
    'faces the camera. That is a rim (fresnel) light: Xenoverse 2\'s "Flashing White Body Outline" (BPE 85), a power-up '
    'aura\'s edge, a time-stop glow. It can pulse (Flash), tint the whole body as well (Tint), fade in and out, and it '
    'ends by itself after Frames, with Alpha 0, a KO, the match end or a training reset.',
    'How: Smash 4\'s fighter shaders already have a rim term (the material\'s NU_fresnelColor / NU_fresnelParams, '
    'with the stage\'s fresnel light). The patched executable adds the outline\'s colour to that term\'s per-object '
    'part (g_fresnelOffset in the model\'s FB1 uniform block, which the game rebuilds for every model every frame), '
    'and for Tint mixes the overlay colour (the one Color_Overlay / FLASH set) toward it. No new draw, no extra cost.',
    '',
    '## Parameters',
    '- Target: whose model: 0 this object (the fighter, or the article whose script it is), 1 the nearest opponent, '
    '2 the last fighter hit, 3-10 player slots 1-8, 11 the last fighter that hit this one, 12 the fighter this attack '
    'hit (see the New Commands group). One outline per object: a new Outline_Set on it replaces the one showing.',
    '- Red, Green, Blue (float, 0-255): the glow\'s colour. 255, 255, 255 is white.',
    '- Alpha (float): the glow\'s strength. 255 = the colour at full at the very edge; it can go higher (up to 1020, '
    '4x) for a hard, bright edge; 60-120 is a faint one. **0 ends the outline** (fading out over this command\'s '
    'FadeOut, or at once with FadeOut 0; the other parameters don\'t matter then).',
    '- Tint (float, 0-255): a tint of the whole body toward the colour as well (the overlay\'s mix: 255 is the body '
    'all that colour, 64 a quarter). **0 = edge only**: the body keeps its own colours and only the edges glow.',
    '- Frames (int): once faded in, held this many frames, then it fades out over FadeOut. 0 = held until Alpha 0, a '
    'KO or the match end.',
    '- FadeIn (int): frames to fade in (0 at once). A new outline on an object already glowing fades from where that '
    'one is, so changing the colour mid-move doesn\'t blink.',
    '- FadeOut (int): frames to fade out when Frames run out (0 off at once).',
    '- Flash (int): a pulse, one cycle every Flash frames: full, smoothly down to nothing at half the cycle, back to '
    'full (20: three pulses a second; 60: one a second). 0 = steady.',
    '',
    '## How it looks',
    '- The glow is strongest where the surface is seen edge-on and fades toward the middle of the body; how fast it '
    'fades is the material\'s own rim sharpness (NU_fresnelParams: (1 - N.V) to the power fresnelParams.x + 1, about '
    '2-4 on the fighters\' bodies). It is brighter on surfaces facing up than on the undersides (the game\'s rim is '
    'a sky light).',
    '- It is added to the lit colour: on a dark costume a white outline reads as a white rim; on a white costume raise '
    'Alpha (500-1000) or use a coloured outline.',
    '- Counted in the effects\' frame (as Screen_Invert): runs through hitlag and Stage_Freeze, stops while paused.',
    '',
    '## Gotchas',
    '- **Not every material has the rim**: the lit fighter shaders do (every Dr. Mario material, the common fighter '
    'body shaders); a few shader families (the second rim model, NUD flags 0x...3063 / 0x...5061, and unlit materials) '
    'ignore it, so those meshes don\'t glow (the Tint still shows on them). Check the fighter in game.',
    '- **There is no separate "sharpness" setting**: the material decides how far in the glow reaches (see above). '
    'Lower Alpha for a thinner-looking edge; Tint 0 keeps the inside clean.',
    '- **Tint uses the overlay**: with Tint above 0, a Color_Overlay / FLASH showing at the same time is mixed with '
    'it (the outline\'s tint over the overlay).',
    '- **Articles**: Target 0 in an article\'s script outlines that article\'s model (a projectile\'s glow), if its '
    'materials have the rim.',
    '- **The Hitbox Viewer** lists the outline (the Outline row of its effects list: colour, strength, frames) and '
    'tints the model\'s edges in its colour while it shows; the game\'s look is the reference.',
    'Needs exe_v46z_outline (tools/outline_cave.py; exe_v46z_inv + it). Without it a script that uses this command '
    'won\'t load properly: ship the executable with any script that uses it.',
    '',
    '## v1.7.14 (exe_v46z_outline2): Outline_Shell',
    'Outline_Set itself is unchanged (same parameters, same look), but in game its glow is a rim light, so it stays '
    '**inside** the silhouette and reads as lighting. For a real outline, a band of colour **outside** the '
    'silhouette, use **Outline_Shell** (New Commands / Effects, exe_v46z_outline4). The two work together on one '
    'object: the shell round the body and the rim lighting its edges from inside (example 6).',
]
EXAMPLES['Outline_Set'] = [
    '// Example 1: a white edge glow for a time-stop move (Xenoverse 2\'s "Flashing White Body Outline"): edge only,',
    '// strong, faded in over 4 frames and held 120 frames (2 seconds), out over 10',
    'Outline_Set(Target=0, Red=255, Green=255, Blue=255, Alpha=510, Tint=0, Frames=120, FadeIn=4, FadeOut=10, Flash=0)',
    '',
    '// Example 2: a red pulsing outline for a power-up: a pulse every 20 frames (3 a second), a light red tint on the',
    '// body too, until ended (example 3)',
    'Outline_Set(Target=0, Red=255, Green=40, Blue=20, Alpha=400, Tint=40, Frames=0, FadeIn=6, FadeOut=0, Flash=20)',
    '',
    '// Example 3: ending it (from the move\'s end, or another script): fades out over 12 frames',
    'Outline_Set(Target=0, Red=0, Green=0, Blue=0, Alpha=0, Tint=0, Frames=0, FadeIn=0, FadeOut=12, Flash=0)',
    '',
    '// Example 4: XV2\'s flashing outline on the start of Time Skip: white, flashing twice a second, for the dash',
    '// (30 frames), then steady from the catch until the punch ends it',
    'Outline_Set(Target=0, Red=230, Green=240, Blue=255, Alpha=600, Tint=0, Frames=0, FadeIn=0, FadeOut=0, Flash=30)',
    'FRAME(Frames=30)',
    'Outline_Set(Target=0, Red=230, Green=240, Blue=255, Alpha=600, Tint=0, Frames=0, FadeIn=0, FadeOut=0, Flash=0)',
    '',
    '// Example 5: the opponent this attack hit glows blue for a second (a mark / a curse); nothing if it missed',
    'FRAME(Frames=12)',
    _hitbox('Hitbox', ID=0, Damage=8, Angle=361, KBG=50, BKB=40, Size=5, Z=8),
    'FRAME(Frames=14)',
    'Outline_Set(Target=12, Red=40, Green=120, Blue=255, Alpha=700, Tint=0, Frames=60, FadeIn=0, FadeOut=20, Flash=0)',
    '',
    '// Example 6 (v1.7.14, exe_v46z_outline2): XV2\'s white outline in full: a white band outside the silhouette',
    '// (Outline_Shell, 2.5 pixels, added) and the rim lighting the edges inside it, both for 2 seconds',
    'Outline_Shell(Target=0, Red=255, Green=255, Blue=255, Alpha=255, Width=2.5, Frames=120, FadeIn=4, FadeOut=10, Flash=0, Blend=1)',
    'Outline_Set(Target=0, Red=255, Green=255, Blue=255, Alpha=400, Tint=0, Frames=120, FadeIn=4, FadeOut=10, Flash=0)',
]
HELP['Mesh_Visibility'] = [
    '## What it does',
    'Hides or shows one of an object\'s meshes (model parts: a weapon, a prop, a cape, a face) by its name. With '
    'Persist 0 it lasts until the animation changes, as the game\'s own visibility changes do; with Persist 1 it stays '
    'until changed (another Mesh_Visibility), a KO, the match end or a training reset. While it lasts it wins over the '
    'motion\'s visibility animation (the material_anime files that switch faces and props per motion) and over the '
    'visibility groups (Model_Changer / VIS_SET): the game\'s own changes to that mesh are kept aside and come back '
    'when the override ends.',
    'How: every model keeps a visibility state per mesh (set state, the animation\'s value); the game draws a mesh when '
    'its set state says so, or, set to "follow the animation", when the animation says so. The patched executable '
    'forces the set state while the override lasts and puts the game\'s own back afterwards.',
    '',
    '## Parameters',
    '- Target: whose model (0 this object, 1 nearest opponent, ... 12 the fighter this attack hit: see the group).',
    '- Mesh: the mesh. Write its name in quotes, **Mesh="stethoscope_VIS_O_OBJ"**: Sm4shCommand stores the name\'s '
    'CRC32 (exact case; the script shows it as a hex number after it is saved, which compiles the same). The Hitbox '
    'Viewer\'s Model parts tab lists a fighter\'s mesh names (also in the fighter\'s model.nud). A number 0-255 is a mesh '
    'index (the game\'s mesh order: model.nud\'s meshes in order, each with all its polygons). **-1: every '
    'Mesh_Visibility override of this object ends** (Visible / Persist unused). Every mesh with that name is changed, '
    'with all its parts (v1.7.14).',
    '- Visible: 0 hide it, 1 show it (even if the animation hides it), 2 end this mesh\'s override (the motion\'s '
    'visibility and the groups decide again).',
    '- Persist: 0 until the animation changes (the next motion: the end of the move, a hit, a jump); 1 until changed, '
    'a KO, the match end or a training reset; **2 (new in exe_v46z_ui2, Sm4shCommand v1.7.18): the mesh\'s own state**: '
    'Visible 0 hidden, 1 shown, 2 follow the motion\'s visibility animation, written as the game\'s own set state (as a '
    'visibility group writes it): no override entry, nothing ends it (motion changes, KOs, training resets keep it) '
    'until another Persist 2 (or a visibility group) writes that mesh again. An override (Persist 0 / 1) on that mesh '
    'still wins while it lasts and gives this state back when it ends.',
    '',
    '## Gotchas',
    '- **Names, not groups**: a vanilla visibility group (Model_Changer\'s ChangerID) switches between sets of meshes; '
    'this command names the mesh itself. Both work together: a group change on an overridden mesh waits until the '
    'override ends.',
    '- **"The animation changes"** means the motion kind: the same motion played again (a second jab of the same '
    'kind) keeps a Persist 0 override; end it with Visible 2 if needed.',
    '- **Articles** (a projectile, a held item) have their own models: Target 0 in the article\'s script, or the '
    'fighter\'s Mesh_Visibility won\'t find the article\'s meshes.',
    '- A name the model doesn\'t have does nothing (check the spelling and case: "Gamemodel" is not "GameModel").',
    '- **Persist 2 (what changed in exe_v46z_ui2)**: before, Persist was 0 or 1 (an override, kept in a 32-entry table '
    'shared by every object). Persist 2 uses no table entry, so a look that lasts a whole stock (a transformation\'s '
    'hair, a hidden cap) costs nothing; it needs exe_v46z_ui2 or later (an older executable treats 2 as Persist 1). It '
    'does not end by itself: write the mesh\'s state back (usually Visible 2, follow the animation) when the look ends, '
    'e.g. in Entry and in Wait1 (Rebirth plays it).',
    '- The Hitbox Viewer follows it (the Model parts tab shows the mesh hidden / shown "by Mesh_Visibility").',
    'Needs exe_v46z_outline (tools/mesh_vis_cave.py; exe_v46z_inv + the outline + it). Without it a script that uses '
    'this command won\'t load properly: ship the executable with any script that uses it.',
    '',
    '## What changed in v1.7.14 (exe_v46z_outline2)',
    '- **Meshes with several parts** (Smash Forge shows them as Polygon_0, Polygon_1 ... under the mesh: '
    'HammerM2_O_OBJ, Dr. Mario\'s stethoscope and hair) are hidden / shown / given back whole. The game\'s own model '
    'code keeps one visibility entry per mesh with all its polygons; the v2 executable also changes every entry right '
    'after a matched mesh that has no name of its own (a part of it), so whichever way the model was built, all its '
    'parts go (the diag build\'s S4MH lines list each entry changed: part=1 for such a part). Same parameters, same '
    'scripts; v1 scripts work unchanged (example 7).',
    '- If a mesh still shows a part: check that the mesh is in this object\'s model (an article\'s or a held item\'s '
    'meshes need Target 0 in that article\'s script) and send the diag log (S4MC hit= and the S4MH lines).',
    'Needs exe_v46z_outline2 for the multi-part fix (tools/mesh_vis_cave.py v2); exe_v46z_outline runs the same '
    'scripts with v1\'s behaviour.',
    '',
    '## What changed in v1.7.19 (exe_v46z_ui4): names the game stores at odd addresses',
    '- **By name, every mesh is found now.** The game\'s model loader copies all the mesh names of a model into one '
    'buffer, back to back, so most names start at an address that isn\'t a multiple of 4. Up to exe_v46z_ui3 the '
    'name search treated such a name as "no name": that mesh was never found, and was even taken for an extra part '
    'of the mesh found just before it (the v1.7.14 rule), so one command could hide or show its neighbours too '
    '(Supamario\'s Ultra Instinct v4: Mesh="Mario_Nohat_VIS_O_OBJ" also changed Mario_Eye and the half-blink '
    'meshes, while Mario_Hair_VIS_O_OBJ and the silver copies were never reached). Which meshes were affected '
    'depended only on the lengths of the names before them in model.nud, so a command could work on one model '
    'and fail on another. exe_v46z_ui4 reads every name: the same scripts, now finding the mesh they name (and '
    'only its unnamed parts, as v1.7.14 meant). This may also be why HammerM2_O_OBJ (example 7) once stayed '
    'visible.',
    '- **The index form never searched names** and behaved the same in every executable: Mesh=5 is model.nud\'s '
    '6th mesh. A script that must work on an older executable too can name its meshes by index (example 9); the '
    'Hitbox Viewer\'s Model parts tab and Smash Forge list the order.',
    'Needs exe_v46z_ui4 (or an executable built from tools/mesh_vis_cave.py after this change) for the name fix; older '
    'ones run the same scripts with the old search.',
]
EXAMPLES['Mesh_Visibility'] = [
    '// Example 1: hide a weapon mesh for one animation (a punch thrown without the sword): back by itself when the',
    '// move ends',
    'Mesh_Visibility(Target=0, Mesh="sword_VIS_O_OBJ", Visible=0, Persist=0)',
    '',
    '// Example 2: hide it persistently (a sword that breaks), until shown again (example 3)',
    'Mesh_Visibility(Target=0, Mesh="sword_VIS_O_OBJ", Visible=0, Persist=1)',
    '',
    '// Example 3: ... and give it back: the motion\'s own visibility decides again',
    'Mesh_Visibility(Target=0, Mesh="sword_VIS_O_OBJ", Visible=2, Persist=0)',
    '',
    '// Example 4: show a hidden prop: Dr. Mario\'s results-screen mesh shown during a taunt, over the animation that',
    '// hides it, for the taunt only',
    'Mesh_Visibility(Target=0, Mesh="Mario_Result_VIS_O_OBJ", Visible=1, Persist=0)',
    '',
    '// Example 5: Dr. Mario\'s stethoscope / head mirror hidden from frame 10 of a taunt to its end',
    'FRAME(Frames=10)',
    'Mesh_Visibility(Target=0, Mesh="stethoscope_VIS_O_OBJ", Visible=0, Persist=0)',
    '',
    '// Example 6: a mesh by its index (0-255, the order in model.nud), and ending every override of this object',
    'Mesh_Visibility(Target=0, Mesh=32, Visible=0, Persist=1)',
    'FRAME(Frames=30)',
    'Mesh_Visibility(Target=0, Mesh=-1, Visible=0, Persist=0)',
    '',
    '// Example 7 (v1.7.14, exe_v46z_outline2): a mesh with two parts (Polygon_0 and Polygon_1 under HammerM2_O_OBJ',
    '// in Smash Forge) hidden whole for the move, then Dr. Mario\'s two-part hair hidden until given back',
    'Mesh_Visibility(Target=0, Mesh="HammerM2_O_OBJ", Visible=0, Persist=0)',
    'Mesh_Visibility(Target=0, Mesh="MarioD_hair_O_OBJ", Visible=0, Persist=1)',
    'FRAME(Frames=40)',
    'Mesh_Visibility(Target=0, Mesh="MarioD_hair_O_OBJ", Visible=2, Persist=0)',
    '',
    '// Example 8 (Persist 2, exe_v46z_ui2): a transformation that takes the cap off for the rest of the stock with',
    '// no override entry; a silver copy of the hair follows its own visibility track; Entry gives his look back',
    'Mesh_Visibility(Target=0, Mesh="Mario_Hathead_VIS_O_OBJ", Visible=0, Persist=2)',
    'Mesh_Visibility(Target=0, Mesh="Mario_NohatUI_VIS_O_OBJ", Visible=2, Persist=2)',
    '// ... in EntryL / EntryR:',
    'Mesh_Visibility(Target=0, Mesh="Mario_Hathead_VIS_O_OBJ", Visible=2, Persist=2)',
    'Mesh_Visibility(Target=0, Mesh="Mario_NohatUI_VIS_O_OBJ", Visible=0, Persist=2)',
    '',
    '// Example 9 (v1.7.19, exe_v46z_ui4): the same look by mesh index (Supamario\'s model.nud: 4 Mario_Hathead,',
    '// 32 Mario_Hair (the sideburns under the cap), 34 the silver full hair copy): found whatever the executable;',
    '// by name (example 8), Mario_Hair_VIS_O_OBJ is found only from exe_v46z_ui4 on (its name sits at an odd address)',
    'Mesh_Visibility(Target=0, Mesh=4, Visible=0, Persist=2)',
    'Mesh_Visibility(Target=0, Mesh=32, Visible=0, Persist=2)',
    'Mesh_Visibility(Target=0, Mesh=34, Visible=2, Persist=2)',
    'Mesh_Visibility(Target=0, Mesh="Mario_Hair_VIS_O_OBJ", Visible=0, Persist=2)',
]

# --- model_commands v2: Outline_Shell (tools/outline_shell_cave.py), exe_v46z_outline2
GROUP['Outline_Shell'] = 'Effects'
_ov.insert(next(i for i, x in enumerate(_ov) if x.startswith('- Effects (exe_v46z_outline)')) + 1,
           '- Effects (exe_v46z_outline4): a real outline: a band of colour round an object\'s silhouette, outside '
           'it, solid or glowing, growing in and pulsing (Outline_Shell).')
GROUP_HELP[NEW_GROUP + ' / Effects'] += [
    '',
    'Outline_Shell (exe_v46z_outline4, tools/outline_shell_cave.py) draws a band of colour outside an object\'s '
    'silhouette: each of its meshes drawn a second time right after itself, pushed out along its normals with its '
    'front faces culled (only the fattened copy\'s back faces show, round the edges), in a flat colour behind the body '
    '(an inverted hull; docs/native-notes.md "Outline shell").',
]
HELP['Outline_Shell'] = [
    '## What it does',
    'Draws a band of colour **round** an object\'s silhouette, **outside** it: a real outline, as Xenoverse 2\'s '
    '"Flashing White Body Outline" (BPE 85), a power-up\'s aura edge, a selection mark, a cel-shaded ink line. It can '
    'be solid or glowing (Blend), thin or thick (Width), grow in and out (FadeIn / FadeOut), pulse (Flash), and it '
    'ends by itself after Frames, with Alpha 0, a KO, the match end or a training reset.',
    'How (an "inverted hull"): every mesh of the model is drawn a second time right after the game draws it, with the '
    'patched executable\'s own vertex / pixel programs: the vertices pushed out along their normals by Width, the '
    'front faces culled (so only the back faces of the fattened copy are drawn, and they show only round the edges, '
    'where they stick out of the body), in the colour, with the depth test on (behind the body). The game\'s states '
    'are put back after each mesh. Outline_Set (v1) colours the shaders\' rim light, which is inside the silhouette; '
    'this is outside it, and the two can run together.',
    '',
    '## Parameters',
    '- Target: whose model: 0 this object (the fighter, or the article whose script it is), 1 the nearest opponent, '
    '2 the last fighter hit, 3-10 player slots 1-8, 11 the last fighter that hit this one, 12 the fighter this attack '
    'hit (see the New Commands group). One shell per object: a new Outline_Shell on it replaces the one showing.',
    '- Red, Green, Blue (float, 0-255): the band\'s colour.',
    '- Alpha (float, 0-255): how solid. 255 = the colour itself (Blend 0) or the colour added at full (Blend 1); lower '
    'values let what is behind show through. **0 ends the shell** (shrinking away over this command\'s FadeOut, or at '
    'once with FadeOut 0).',
    '- Width (float): the band\'s width outside the silhouette. **Above 0: pixels** of the 1280 x 720 picture, the '
    'same on screen whatever the camera does (1.5 a thin line, 3 a clear band, 6 a thick glow; an upscaled Cemu '
    'picture scales it). **Below 0: game units** round the model (-0.3 to -1 on a fighter: about 2-6 % of Mario\'s '
    'height), which grows as the camera zooms in, like the model. Up to 64 either way. The fades and the pulse scale '
    'the width.',
    '- Frames (int): held this many frames once grown in, then it shrinks away over FadeOut. 0 = held until Alpha 0, '
    'a KO or the match end.',
    '- FadeIn (int): frames to grow in from nothing (0 at once). A new shell on an object that has one grows from '
    'where that one is.',
    '- FadeOut (int): frames to shrink away when Frames run out (0 off at once).',
    '- Flash (int): a pulse, one cycle every Flash frames: full width, smoothly down to nothing at half the cycle, '
    'back to full (20: three pulses a second). 0 = steady.',
    '- Blend (int): 0 the colour drawn over what is behind (Alpha 255: solid, an ink line or a solid band); 1 added '
    'to it (a glow: white stays white over a bright background and lights up a dark one; black adds nothing, so a '
    'black outline wants Blend 0).',
    '',
    '## How it looks',
    '- The band follows the whole silhouette, and also the edges of a part in front of another (an arm across the '
    'body gets its own outline over the body): that is how an inverted hull outline looks.',
    '- It is depth-tested: a stage part in front of the fighter hides it as it hides the fighter.',
    '- It fades by width (growing and shrinking), not by transparency: the band is written to the depth buffer so the '
    'background drawn after the fighter can\'t paint over it, which also means a see-through band (Alpha below 255) '
    'shows what was drawn before the fighter behind it, not the final background. Keep Alpha 255 for a steady band and '
    'Blend 1 for a glow.',
    '- Counted in the effects\' frame (as Outline_Set): runs through hitlag and Stage_Freeze, stops while paused.',
    '',
    '## Gotchas',
    '- **Materials**: drawn for the meshes whose pixel program is a material one (the lit fighter shaders: every '
    'Dr. Mario mesh); other passes (shadows, masks) are left alone. A mesh with no normals gets no band.',
    '- **Two-sided parts** (capes, hair cards, thin cloth) get a band on the side facing away from the camera only.',
    '- **Screen_Invert** inverts the band with the picture (a white band becomes black on the negative): for a white '
    'band on a negative, use a black colour (Blend 0) while the negative is on.',
    '- **Articles**: Target 0 in an article\'s script outlines that article\'s model.',
    '- **The Hitbox Viewer** draws the band round the model\'s silhouette (the outer edge only) and lists the command; '
    'the game\'s look is the reference.',
    'Needs exe_v46z_outline4 or later (exe_v46z_outline5 for the colour as given: v1.7.20 below; '
    'tools/outline_shell_cave.py: exe_v46z_outline + the mesh visibility v2 + it). Without it '
    'a script that uses this command won\'t load properly: ship the executable with any script that uses it.',
    '',
    '## What changed in v1.7.15 (exe_v46z_outline3)',
    '- **The band is drawn now.** With exe_v46z_outline2 the command ran (its timing, fades and pulse) but no band '
    'ever showed: the game byte-swaps each model\'s constant buffer in place for the GPU when it is unlocked '
    '(NU::ConstantBufferWiiU, 0x037291BC), so the mark the shell leaves in it was read back reversed at the draw and '
    'never matched. exe_v46z_outline3 recognises the mark both ways. Same parameters, same scripts: nothing to '
    'change in a script, only the executable (exe_v46z_outline2 draws nothing; v1.7.16: use exe_v46z_outline4).',
    '- The diag build\'s S4SF lines add marked= (the draws that carried the mark so far): if a band still doesn\'t '
    'show, a log with marked=0 means no draw of the model got the mark, marked > 0 with S4ST drawn=0 that the draw '
    'was refused (S4SX lines say why).',
    '',
    '## What changed in v1.7.16 (exe_v46z_outline4)',
    '- **No more crash when the band draws.** exe_v46z_outline3 found the mark but crashed the game at the first '
    'outlined mesh: the shell called the GPU functions (GX2) at the addresses the executable file names for them, and '
    'Cemu puts those functions elsewhere when it loads the game, so the calls jumped into other code. '
    'exe_v46z_outline4 finds each function where the game\'s own calls to it lead at run time. Same parameters, same '
    'scripts: only the executable changes (use exe_v46z_outline4; exe_v46z_outline2 draws nothing, exe_v46z_outline3 '
    'crashes).',
    '- On a greyed negative (Screen_Invert with Saturation 0, Xenoverse 2\'s stop) the picture\'s darkest colour '
    'comes out brightest: draw the band black over (Blend 0) while it is on and it shows as the negative\'s light '
    'colour (example 7).',
    '',
    '## What changed in v1.7.20 (exe_v46z_outline5): the colour shows as given',
    '- **The band\'s colour is honoured now.** Up to exe_v46z_outline4 a light colour always came out white (Time Skip\'s '
    'light blue (150, 195, 255): "the outline is white", "no blue tint"). Smash 4 draws its picture in a range where '
    'every colour is stored multiplied by the frame\'s "hdrRange" (a value below 1; every lit fighter program, sword '
    'trail and effect does it) and the finished frame is divided by it again; the shell wrote its colour unscaled, so '
    'it came out 1 / hdrRange times too bright and light colours clipped to white. exe_v46z_outline5\'s programs read '
    'hdrRange (uniform block FB3) like the game\'s and scale the colour by it, so (150, 195, 255) shows light blue and '
    'darker / saturated colours keep their hue and brightness. Same parameters, same scripts: only the executable '
    'changes. **Colours chosen to look right on the old executable** (e.g. dimmed to fight the white) now show darker '
    'than before: pick the colour you want to see (example 9).',
    '- Alpha and Blend are unchanged (Blend 1 adds the scaled colour x Alpha, as an effect adds its light).',
]
EXAMPLES['Outline_Shell'] = [
    '// Example 1: XV2\'s white outline for a time-stop move: a thin white glowing band (1.5 pixels, added), grown in',
    '// over 4 frames, held 120 frames (2 seconds), shrinking away over 10',
    'Outline_Shell(Target=0, Red=255, Green=255, Blue=255, Alpha=255, Width=1.5, Frames=120, FadeIn=4, FadeOut=10, Flash=0, Blend=1)',
    '',
    '// Example 2: a red pulsing outline for a power-up: 3 pixels, a pulse every 20 frames (3 a second), until ended',
    '// (example 3)',
    'Outline_Shell(Target=0, Red=255, Green=30, Blue=20, Alpha=255, Width=3, Frames=0, FadeIn=6, FadeOut=0, Flash=20, Blend=1)',
    '',
    '// Example 3: ending it from the move\'s end (or another script): shrinks away over 12 frames',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=0, Width=0, Frames=0, FadeIn=0, FadeOut=12, Flash=0, Blend=0)',
    '',
    '// Example 4: a solid black ink outline (cel-shaded look) in game units, so it thickens as the camera zooms in',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=255, Width=-0.4, Frames=0, FadeIn=0, FadeOut=0, Flash=0, Blend=0)',
    '',
    '// Example 5: the opponent this attack hit gets a blue band for a second (a mark); nothing if it missed',
    'FRAME(Frames=12)',
    _hitbox('Hitbox', ID=0, Damage=8, Angle=361, KBG=50, BKB=40, Size=5, Z=8),
    'FRAME(Frames=14)',
    'Outline_Shell(Target=12, Red=40, Green=120, Blue=255, Alpha=255, Width=3, Frames=60, FadeIn=0, FadeOut=20, Flash=0, Blend=1)',
    '',
    '// Example 6: XV2\'s outline over its negative: the white band (example 1) with Screen_Invert, switched to a black',
    '// band while the negative is on (the negative turns black into white), and back to white after it',
    'Outline_Shell(Target=0, Red=255, Green=255, Blue=255, Alpha=255, Width=2, Frames=0, FadeIn=4, FadeOut=0, Flash=0, Blend=1)',
    'FRAME(Frames=20)',
    'Screen_Invert(Mode=1, Strength=1, Frames=60, FadeIn=0, FadeOut=0, Saturation=1, Brightness=1, Red=0, Green=0, Blue=0)',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=255, Width=2, Frames=0, FadeIn=0, FadeOut=0, Flash=0, Blend=0)',
    'FRAME(Frames=80)',
    'Outline_Shell(Target=0, Red=255, Green=255, Blue=255, Alpha=255, Width=2, Frames=30, FadeIn=0, FadeOut=10, Flash=0, Blend=1)',
    '',
    '// Example 7 (v1.7.15, exe_v46z_outline3): Xenoverse 2\'s time stop: a light blue-white glow while he charges,',
    '// then the dark blue-grey stop (Screen_Invert, greyed: Saturation 0) for 45 frames with the band switched to',
    '// black drawn over, which the stop turns into about (223, 241, 255), the same light blue-white; each band',
    '// renewed every 4 frames and held 12, so a cut move loses it within ~16 frames',
    'Outline_Shell(Target=0, Red=215, Green=230, Blue=255, Alpha=220, Width=2.5, Frames=12, FadeIn=4, FadeOut=4, Flash=0, Blend=1)',
    'FRAME(Frames=24)',
    'Screen_Invert(Mode=1, Strength=1, Frames=45, FadeIn=0, FadeOut=0, Saturation=0, Brightness=0.8, Red=19, Green=37, Blue=60)',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=220, Width=2.5, Frames=12, FadeIn=4, FadeOut=4, Flash=0, Blend=0)',
    'FRAME(Frames=28)',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=220, Width=2.5, Frames=12, FadeIn=4, FadeOut=4, Flash=0, Blend=0)',
    'FRAME(Frames=69)',
    'Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=0, Width=0, Frames=0, FadeIn=0, FadeOut=0, Flash=0, Blend=0)',
    '',
    '// Example 8 (v1.7.16, exe_v46z_outline4): the quickest check that the executable draws the band: a thick solid',
    '// green outline for 3 seconds at a taunt\'s start (exe_v46z_outline3 crashed the game here; exe_v46z_outline2',
    '// showed nothing)',
    'Outline_Shell(Target=0, Red=0, Green=255, Blue=0, Alpha=255, Width=4, Frames=180, FadeIn=0, FadeOut=0, Flash=0, Blend=0)',
    '',
    '// Example 9 (v1.7.20, exe_v46z_outline5): the colour as given: Time Skip\'s light blue band (white on',
    '// exe_v46z_outline4), then a soft blue-violet glow (Ultra Instinct\'s) held until the shell is ended, pulsing',
    '// slowly; on exe_v46z_outline4 both came out white',
    'Outline_Shell(Target=0, Red=150, Green=195, Blue=255, Alpha=165, Width=2.5, Frames=90, FadeIn=4, FadeOut=8, Flash=0, Blend=1)',
    'FRAME(Frames=100)',
    'Outline_Shell(Target=0, Red=150, Green=140, Blue=255, Alpha=200, Width=3, Frames=0, FadeIn=10, FadeOut=10, Flash=90, Blend=1)',
]

# --- new values for vanilla commands (v1.7.31): trail textures ----------------------------------------------------
# A vanilla command that takes a new value (a new id, flag or variable) keeps its own group; its Help says what is new
# and its examples gain one showing it (make_events_cfg.py: VANILLA_HELP after the parameters, VANILLA_EXAMPLES after
# the game's own example), and "New Commands"' group text lists it.
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '## New values in vanilla commands',
    '- Trail textures (Sm4shCommand v1.7.31, tools/kamui_trail_cave.py): Sword_Glow / Sword_Glow2 texture ids 272 '
    '(TexKamuiSwordTraceCyan) and 273 (TexKamuiSwordTraceCyanAdd), Corrin\'s cyan sword trail, after the game\'s 259 '
    'and the ports\' 260 - 271 (Sephiroth, Hero, Byleth); they need cross_f.rpx exe_v46z_gkb21 or later. See '
    'Sword_Glow (group "Trails & sword glow"); hover a texture id in a script for its name.',
    '',
]
_TRAIL_IDS = [
    '## Texture ids (changed in v1.7.31: 272 / 273 are new)',
    'Texture1 / Texture2 are trail texture ids: id N is entry N of the trail-name table, and the trail\'s texture is '
    '"<that name>.nut" among the textures of the fighters in the match (every .nut in a fighter\'s '
    'effect/<fighter>/trail/ folder). Texture1 is the trail itself (its alpha is the trail\'s shape), Texture2 is '
    'light added on top ("...Add" textures); 0 = none. Hover an id in a script for its name.',
    '- 1 - 259: the game\'s own table (e.g. Corrin\'s 240 / 241 TexKamuiSwordTrace / Add, Ike\'s 4 / 143, Marth\'s '
    '9 / 144).',
    '- 260 - 271: the ports\' (tools/trail_table_cave.py): Sephiroth 260 - 263, Hero 264 - 269, Byleth 270 / 271.',
    '- New: 272 TexKamuiSwordTraceCyan and 273 TexKamuiSwordTraceCyanAdd, a cyan / light-blue sword trail and its '
    'glow, for Corrin (tools/kamui_trail_cave.py; the textures in fighter/kamui/effect/kamui/trail/). Use them as a '
    'pair, Texture1=272, Texture2=273, with Shader=1 and BlendMode=0xB as her own trail. Sm4shCommand shows them as '
    '0x110 / 0x111 once the script is decompiled.',
    'They need cross_f.rpx exe_v46z_gkb21 or later (released with Corrin cyan trail v1, over Greninja beetle '
    'safety): its trail-name table has them (tools/kamui_trail_cave.py, built into the release by '
    'gekkouga_clone_cave.py\'s ktrail). On an older executable (exe_v46z_gkb20 and before) the table stops at 271 '
    'and a bigger id reads garbage as a name pointer: the game can crash. Like any trail texture they only draw when the fighter\'s trail folder has the .nut (a '
    'texture of another fighter in the match is found too, by name).',
    '',
    '## Adding your own trail texture',
    'A 128 x 128 picture laid out as the game\'s: along the trail left to right (the blade on the right, the tail end '
    'on the left), across the blade top to bottom. tools/kamui_trail_build.py makes the pair (NTP3, one mip: DXT5 and '
    'a DXT1 Add); add its names to tools/kamui_trail_cave.py\'s KAMUI_TRAILS (or trail_table_cave.py\'s NEW_TRAILS '
    'for another fighter), rebuild the executable, and add the names to Sm4shCommand\'s TrailNames.cs and '
    'make_tooltips.py (docs/acmd-params/effects.md "Trails").',
    '',
    'Ultimate\'s AFTER_IMAGE4_ON is Smash 4\'s Sword_Glow (tools/ultimate_acmd.py converts it): the same two '
    'textures, blur length and blade points.',
]
VANILLA_HELP = {
    'Sword_Glow': _TRAIL_IDS,
    'Sword_Glow2': [
        '## Texture ids (changed in v1.7.31: 272 / 273 are new)',
        'Color / Unknown1 are Sword_Glow\'s Texture1 / Texture2 (trail texture ids; Unknown24 its BlendMode, '
        'Unknown25 its Shader): 272 / 273 are Corrin\'s new cyan trail pair, as in Sword_Glow (see its help for every '
        'id, and the executable they need).',
    ],
}
VANILLA_EXAMPLES = {
    'Sword_Glow': [
        '// Corrin\'s forward tilt (AttackS3, effect script) with the new cyan trail: her own Sword_Glow (sword joint',
        '// 0x19, the blade from Y 0.1 to 14, her blade flare 0x3390001) with Texture1=272, Texture2=273 instead of',
        '// her orange 240 / 241. Needs cross_f.rpx exe_v46z_gkb21 or later (tools/kamui_trail_cave.py\'s table) and',
        '// fighter/kamui/effect/kamui/trail/TexKamuiSwordTraceCyan.nut / TexKamuiSwordTraceCyanAdd.nut',
        'FRAME(Frames=7)',
        'Sword_Glow(Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, '
        'Z2=0, Terminate=1, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, '
        'Axis=0, Unused=0, BlendMode=0xB, Shader=1)',
        'FRAME(Frames=8)',
        'Graphic_Effect(Graphic=0x1000019, Bone=0, X=0, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=1.2, RandomX=0, '
        'RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)',
        'FRAME(Frames=12)',
        'Terminate_Sword_Glow(FadeTime=5)',
        '',
        '// Corrin\'s up air (AttackAirHi): a short cyan trail (BlurLength 4) from frame 6, faded out over 3 frames',
        '// from frame 12, as her own',
        'FRAME(Frames=6)',
        'Sword_Glow(Texture1=272, Texture2=273, BlurLength=4, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, '
        'Z2=0, Terminate=1, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, '
        'Axis=0, Unused=0, BlendMode=0xB, Shader=1)',
        'FRAME(Frames=12)',
        'Terminate_Sword_Glow(FadeTime=3)',
    ],
    'Sword_Glow2': [
        '// Corrin\'s neutral air: her second trail (Sword_Glow2 on joint 0x10, her spear textures) in the new cyan pair',
        '// 272 / 273 instead of her own 253 / 252 (TexKamuiSpearTrace01 / TexKamuiSpearTrace), with the sword\'s',
        'FRAME(Frames=5)',
        'Sword_Glow(Texture1=272, Texture2=273, BlurLength=4, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, '
        'Z2=0, Terminate=1, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, '
        'Axis=0, Unused=0, BlendMode=0xB, Shader=1)',
        'Sword_Glow2(Color=272, Unknown1=273, BlurLength=4, Bone1=0x10, X=1, Y=0, Z=0, Bone2=0x10, X2=16, Y2=0, Z2=0, '
        'Anchored=1, Graphic=0, Bone3=0x10, X3=6, Y3=0, Z3=0, RotX=0, RotY=90, RotZ=0, Size=1, Unknown21=0, '
        'Unknown22=0, Unknown23=0, Unknown24=0xB, Unknown25=1, Unknown26=0)',
    ],
}

# --- sound ids (v1.7.32): the Sound Effect Viewer, names and aliases in the sound ids' tooltips ---------------------
# No command changed: Sound_Effect and the other sound commands take the same ids. Their help says how an id is made,
# where the common sounds are, and what Sm4shCommand v1.7.32 shows for one; an example each uses a fighter's own and a
# common id.
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '- Sound ids (Sm4shCommand v1.7.32, no command changed): Tools > Sound Effect Viewer (Ctrl+Shift+E) lists the '
    'fighter\'s and the common sounds with their ids, plays them, keeps your aliases and adds a sound command to the '
    'script; hovering a sound id (Sound_Effect\'s SFX, PLAY_SE_REMAIN\'s Se ...) shows its tone and alias. See '
    'Sound_Effect (group "Sound").',
    '',
]
_SOUND_IDS = [
    '## Sound ids (new in v1.7.32: their names in tooltips, the Sound Effect Viewer)',
    'A sound id is (row << 16) | label: sound/config/soundlabeltable.bin gives each sound bank (by the BINF id inside '
    'its .nus3bank) a row, and each label of the row a tone of the bank. Greninja\'s snd_se_Gekkouga (BINF 2058) is '
    'row 0x768: 0x07680000 + label (his IceBoom, label 97, is 0x07680061); his voices snd_vc_Gekkouga (6071) have '
    'their own row. Costume banks (_c01 ...) share the main bank\'s ids.',
    '- Common sounds: row 0, the common bank sound/se/snd_se_joucyu.nus3bank (BINF 2000): ids 0x00000000 - '
    '0x0000019E, played by every fighter with the same commands (0x46 futtobi_l, the strong-launch sound; 0x61 the '
    'dizzy loop; 0x0F an intangible hit). No other command or form is needed for a common sound.',
    '- Ids from 0x80000000 are voice sequences (Low_Voice_Clip / PLAY_FLY_VOICE): 0x80000000 | set << 16 | index into '
    'the fighter\'s soundseq_<Name>.sqb, a random pick of voice clips.',
    '- An id whose label has no tone, or whose row\'s bank isn\'t loaded for the fighter, plays nothing (no error).',
    'Sm4shCommand v1.7.32: hover an id for its tone (name, bank, length, volume) and your alias; Tools > Sound Effect '
    'Viewer (Ctrl+Shift+E) lists every sound of the fighter and the common bank, plays it, names it (Aliases/sounds/) '
    'and adds this command with its id at the caret (Add to Script).',
]
# --- Cementoss v2 (exe_v46z_gkb21_cem3, tools/cementoss_cave.py): his cement collision and skill HUD variables --------
# No command changed: SET_FLOAT / Float_Var_Compare (and MSC's WorkModule) take the new IDs 0x0F0003DB - 0x0F0003E4.
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '## Cement variables (exe_v46z_gkb21_cem3, Cementoss v2)',
    'CEM_X0 / CEM_Y0 / CEM_X1 / CEM_Y1 (0x0F0003DB-3DE), CEM_OP (3DF), CEM_FREE (3E0), CEM_LIVE (3E1) give any object '
    'a box of stage collision of its own (Cementoss\'s pillars, walls and slabs), and CEM_HUD_A / _B / _G (3E2-3E4) '
    'are his skill HUD\'s words. SET_FLOAT and Float_Var_Compare are unchanged: they take these IDs. See '
    'Float_Var_Compare\'s help (group "Variables") for every value.',
    '',
]
_CEM_VARS = [
    '## Cement variables (new in exe_v46z_gkb21_cem3: Float_Var_Compare / SET_FLOAT accept these IDs)',
    'Each object (a fighter or an article) may own one box of stage collision, made, reshaped and removed through '
    'these variables (tools/cementoss_cave.py; docs/runtime-collision.md). Cementoss\'s cement articles use them '
    'every frame; any object\'s script or MSC can.',
    '- CEM_X0 / CEM_Y0 / CEM_X1 / CEM_Y1 (0x0F0003DB-3DE): the box, in world units (left, bottom, right, top). '
    'Write the four, then CEM_OP. Read: the box the collision has now (after the safety pass below).',
    '- CEM_OP (3DF): write 1 a solid box (floor on top, walls on the sides, a ceiling under it), 2 a passable '
    'platform (one drop-through line along the top), 0 remove it. Writing 1 / 2 again with a new box reshapes the '
    'same collision (it may grow every frame: riders on top are carried). Read: 0 none, 1 live, 2 held (a fighter '
    'stands where the new box would be: it is made once he is clear, or put under him), 3 refused (no room: the '
    'pools or the cap of 40 boxes are full).',
    '- CEM_FREE (3E0, read): how many more boxes fit now. CEM_LIVE (3E1, read): boxes alive, every object\'s.',
    '- A box not rewritten for 20 frames, or whose owner is gone, is removed by itself; every box goes at the end '
    'of a match. A fighter inside a new or grown box is put on its top (or out of its nearer side): nobody is '
    'left inside.',
    '- CEM_HUD_A / _B / _G (3E2-3E4): Cementoss\'s skill HUD words for alpha / beta / gamma (neutral / side / down '
    'special): shots + 8 x max + 64 x reload left (0-100) + 6464 x penalty (1 while an emptied magazine reloads) + '
    '12928 x level (1-9). His MSC writes them every frame; the damage panel shows them for a Cementoss only.',
    '',
    '## New in exe_v46z_gkb21_cem9 (Cementoss v3.1): ramps, belts, the up special\'s HUD word',
    '- CEM_OP 4 (changed: a new value): a RAMP: one floor line (not drop-through) from (CEM_X0, CEM_Y0) to (CEM_X1, '
    'CEM_Y1) exactly as written, at any slope (the four are points here, not a box: they aren\'t sorted). It is made '
    'left to right, so its normal points up whichever way it was written. Writing 4 again with new points moves it '
    '(grow it by moving (X1, Y1)). Fighters stand and walk on it as on a slope of the stage; nobody falls through it '
    'from above, and it can\'t be dropped through (stick down walks down it). Read back: CEM_X1 / CEM_Y1 are the points.',
    '- CEM_BELT (0x0F0003E6, new): the belt speed of this object\'s ramp, in units a frame along it, + toward (X1, Y1), '
    '- back toward (X0, Y0), 0 none. Write it before CEM_OP 4, every frame it should run: everyone standing on the '
    'ramp (standing, walking, attacking) is carried that far along it each frame, their own movement on top: a '
    'conveyor. It is the game\'s own moving-ground carry (the line stays put; its vertices\' previous positions are '
    'set the belt behind, as a moving platform\'s are), so the carried fighters stop at its ends like at a moving '
    'platform\'s. Read: the speed set.',
    '- CEM_HUD_U (0x0F0003E5, new): Cementoss\'s fourth HUD word, the up special\'s cooldown: 64 x the part left '
    '(0-100; 0 = ready). The damage panel dims its picture and fills its bar while it runs.',
    '',
    '## New in exe_v46z_gkb21_cem11 (Cementoss v3.3.1): which hitbox hit, fighters put onto new cement',
    '- CEM_HITID (0x0F0003E7, new, read only): which of THIS object\'s hitbox ids have hit a hurtbox (a fighter\'s or '
    'an article\'s body: shields, reflectors, absorbers and grabs don\'t count), read straight from the game\'s hit '
    'logs: the sum of 2^id, ids 0 - 15 (id 0 = 1, id 1 = 2, id 3 = 8, ids 0 and 4 = 17). A hitbox\'s log is kept '
    'while it is out and emptied when the id is set again (a new Hitbox command on it, Hit_Reset): read it in the '
    'frames after the hit (the hitstop frames are the safe place). To test one id, compare a value range: ids 0 - 3 '
    '(a sweetspot) hit when CEM_HITID mod 16 is not 0 (MSC); in a script, Float_Var_Compare against exact sums, or '
    'give the sweetspot the lowest id and test CEM_HITID >= 1 while only it can hit. A write does nothing.',
    '- CEM_HITID (changed in exe_v46z_gkb21_cem18, Cementoss v3.4.5): the ids are now the hitboxes\' own. The game '
    'keeps one hit log per hitbox PART, not per id (every hitbox of a move with Part=0 shares Part 0\'s log), and each '
    'record keeps the id of the hitbox that made it: cem18 sums 2^id over every Part\'s records. cem11 - cem17 took '
    'the n-th log as id n, so any hit by Part 0\'s hitboxes read 1 (id 0) whichever id hit, and Part 1\'s read 2: a '
    'sourspot on ids 4 / 5 read 1, not 16 / 32 / 48. A log is emptied when a hitbox of its Part is set again after its '
    'ids were removed (a new set of Hitbox commands after Remove_All_Hitboxes): a chop that follows link hits reads its '
    'own ids only. Gotcha: two hitboxes with the same id in different Parts read as one bit.',
    '- CEM_OP (changed in cem11): a fighter standing (grounded) on the stage or a platform where a new box\'s top '
    'appears or rises (his feet from the box\'s bottom up to its top: a pillar fired at his feet, a slab made around '
    'him) is put ON its top and grounded on it, so it carries him up; the same for a ramp (CEM_OP 4) built from his '
    'feet (his feet up to 3 under it or 1.5 over it: stairs from his feet, descending stairs off a ledge), and from '
    'older ramps onto newer ones. Before cem11 the game kept him on his old floor inside the box. Airborne fighters '
    'are left to land on it themselves; a slab (3) / platform (2) only takes them as it is made.',
    '',
    '## New in exe_v46z_gkb21_cem12 (Cementoss v3.3.2), changed in cem13 (v3.3.3.1): hit groups',
    '- CEM_HITGROUP (0x0F0003E8, new, write): puts THIS object in hit group KEY (any whole number 1 or more), shared '
    'with every other object that writes the same key: a fighter whose BODY one member has hit (a hurtbox record in '
    'its hit logs) is never hit by another member\'s hitbox. Write the key every frame the object\'s hitboxes should '
    'take part (after the Hitbox command that frame); a member that hasn\'t written it for 2 frames is out. Write 0 to '
    'leave at once: its hits so far stay the group\'s. A group keeps its victims while any member writes it, and 10 s '
    '(600 frames) after the last write. Use a new key for each use (Cementoss\'s wall: 1 + his slot + 8 x the use\'s '
    'number). Only members\' hitboxes are ever skipped: other objects\' hits, and grabs, are untouched. Read: the '
    'value written.',
    '- CEM_HITGROUP (changed in cem13): only a hit on the BODY counts. In cem12 a member meeting a fighter\'s SHIELD '
    'also made him a victim: one shielded section kept every other section of the wall off him for good (the user\'s '
    '"the wall doesn\'t hit anymore"). Now a shield is each object\'s own business (the game\'s rule: the hitbox that '
    'met it doesn\'t hit his body that time), and the next member can still hit him once.',
    '- Gotcha: a member whose first contact was an INVINCIBLE body (just respawned, a ledge get-up) still uses up the '
    'group\'s hit on him (the game logs the contact).',
    '',
    '## New in exe_v46z_gkb21_cem14 (Cementoss v3.3.4): blocks hit by attacks, full sizes, placement, a ball\'s sweep',
    '- CEM_DMG (0x0F0003E9, new). Write: the player slot (0 - 7) of the fighter who owns this block (his attacks count as '
    'his own; write it every frame, or at least once). Read: the damage OTHER fighters\' attacks and projectiles did to '
    'this object\'s box since the last read, then 0 (the read takes it). Every frame the executable tests every attack '
    'hitbox and projectile out in the game (the game\'s own attack collision: a hitbox\'s swept box, a round hitbox as '
    'a circle) against every live box (CEM_OP 1 / 3; a ramp, CEM_OP 4: a band 6 deep under its line; a platform, 2, '
    'never), once a hitbox Part a box (the Part\'s hitboxes share one hit as in the game: a move\'s sweet and sour spots '
    'count once, the lower id\'s damage), again only after that Part has had no hitbox out for a frame. Not counted: '
    'an attack the game would not let hit the owner himself (its own team / owner test: a teammate\'s with friendly '
    'fire off, the owner\'s projectiles, items and blocks), windboxes (damage 0). The hit makes no hit record: the '
    'attacker gets no hitlag, nobody sees a hit, and a hit on a block is never a hit on its owner. Damage counted this '
    'frame is read the next frame.',
    '- CEM_DMG_OWN (0x0F0003EA, new, read): the damage the OWNER\'s own attacks (his body\'s hitboxes) did to this box '
    'since the last read, then 0 (Cementoss\'s blocks take it x 2).',
    '- CEM_HIT_X / CEM_HIT_Y (0x0F0003EB / 3EC, new, read): where the latest hit (any block\'s) was: the hitbox\'s middle '
    'put into the box it hit, world units.',
    '- CEM_FINAL (0x0F0003ED, new). Write a family key (0 none, else any whole number: only its value mod 256 counts): '
    'the box written last (CEM_X0 - CEM_Y1) becomes this object\'s FULL SIZE: where it will stand once grown, kept '
    'while its entry lives (it has a box, or writes one of the CEM_ variables at least every 20 frames). Full sizes are '
    'what CEM_PLACE keeps other blocks out of; blocks of one family never keep each other out (Cementoss\'s wall: the '
    'use\'s hit group key). Read: 1 when it has a full size.',
    '- CEM_PLACE (0x0F0003EE, new). Write BASE + 8 x WAY: the box written (CEM_X0 - CEM_Y1) is a NEW block\'s full size; '
    'it is moved out of every other block\'s full size it overlaps (by more than 0.25), at most 6 moves. BASE: the side '
    'on its surface (1 its left side, growing +X; 2 its right side, -X; 3 its bottom, +Y; 4 its top, -Y; 5 its middle). '
    'WAY: how the thing that made it flew (1 - 16: 22.5-degree steps, 1 = flying left (180 degrees), 5 = straight down, '
    '9 = right, 13 = up), 0 none. It goes out through the face of the other block it came from (back along WAY from '
    'its base\'s middle: the face crossed first), its far side flush with it; with no WAY, along its growth (+X / -X / '
    '+Y / -Y; BASE 5: up). Read: 1 placed as written, 2 moved (CEM_X0 - CEM_Y1 then read the moved box, while it has '
    'no collision yet), 3 refused (it would still overlap: don\'t make it), 0 no entry (an old executable, or the '
    'table full: place it as written). The placed box is its full size from then on (as CEM_FINAL).',
    '- CEM_SWEEP (0x0F0003EF, new). Write 1 (3: drop-through tops too, for a fall): the step from (CEM_X0, CEM_Y0) to '
    '(CEM_X1, CEM_Y1) against every live box (CEM_OP 1 / 3). Read: 0 nothing met, 10 + KIND (11 a floor, 12 a wall, '
    '13 a ceiling: Line_Test\'s LINE_KIND + 10) for the first face it crosses in; a step STARTING INSIDE a box (one '
    'that grew over it) meets the face it came in through, back along the step (the game\'s line test meets faces from '
    'outside only, so it passes through a box from inside). Then CEM_X0 / CEM_Y0 read the point, CEM_X1 the face\'s '
    'normal X (-1 left side, 1 right side, 0 top / bottom), CEM_Y1 the fraction of the step (0 from inside). Write '
    'CEM_OP 0 after it to free the entry (a projectile has no box of its own).',
    '- Gotcha (cem14): CEM_FINAL / CEM_PLACE boxes are kept to an eighth of a unit; CEM_HIT_X / _Y is the latest hit '
    'anywhere (read it on the frame CEM_DMG or CEM_DMG_OWN read more than 0). Before cem14 all seven read 0.',
    '',
    '## New in exe_v46z_gkb21_cem15 (Cementoss v3.3.5): blocks carried by the line they stand on',
    '- CEM_PLAT (0x0F0003F0, new). Write WAY once: the side this object\'s box stands on (1 a floor under its bottom, 2 a '
    'wall at its left side, 3 a wall at its right side, 4 a ceiling over its top; 0 forgets it). The executable finds '
    'that line with the game\'s own line query (drop-through platforms included, the object\'s own box passed over) '
    'from 1.5 inside that side to 4 outside it (its middle; a ramp, CEM_OP 4: from its higher end, then its lower one). '
    'Read it EVERY FRAME: 0 no line found (yet: looked for on each read for 60 reads; write WAY again to look again), 1 '
    'on its line (CEM_PDX / CEM_PDY then read how far that spot of the line moved since the last read: move the object '
    'and its box by it), 2 the line went (its ground switched off or freed: a platform that vanished; or it jumped more '
    'than 40 in a frame): stays 2 until WAY is written again. The read that finds the line gives the move that puts the '
    'side back on it (when more than 0.1 off: a box made from a contact a frame or more old). The object\'s full size '
    '(CEM_FINAL) moves with it. Works on any line: a moving stage platform, a floor, a wall, another block.',
    '- CEM_PDX / CEM_PDY (0x0F0003F1 / 3F2, new, read): the X / Y move given by the last CEM_PLAT read (0 when it read 0 '
    'or 2).',
    '- Gotcha (cem15): read CEM_PLAT before writing the box each frame, then write the moved box: the box\'s vertex '
    'moves carry whoever stands on it. Before cem15 the three read 0 (nothing found: the object stays put).',
    '',
    '## New in exe_v46z_gkb21_cem16 (Cementoss v3.3.6): sloped blocks',
    '- CEM_TILT (0x0F0003F3, new). Write the angle this object\'s box is turned in the stage plane, in degrees, + '
    'counter-clockwise (+20: its top leaning left; -20: leaning right; 0 or never written: upright, exactly as '
    'before cem16), about its PIVOT (CEM_PIVX / CEM_PIVY). The box itself (CEM_X0 - CEM_Y1, the full size written '
    'with CEM_FINAL, the box given to CEM_PLACE) is still written UPRIGHT: the box it would be with no tilt, around the '
    'same pivot (a pillar on a slope: its base\'s middle on the slope as the pivot, the box from there up as on level '
    'ground); the executable turns it. Everything then works in the box\'s own frame: its collision lines are the '
    'turned box (up to 45 degrees each keeps its role: the top a floor, the sides walls, the underside a ceiling, a '
    'slab\'s top drop-through; past 45, each line\'s kind from its turned normal), the pushes out of a growing box and '
    'the riders lifted on its top go along its turned faces, CEM_DMG\'s hit test, CEM_SWEEP (its point, its normal X '
    'and kind: 11 floor when the turned normal\'s Y is 0.6 or more, 13 ceiling at -0.6 or less, else 12), CEM_PLACE '
    '(a tilted block, or a block placed against one, is moved along its ball\'s way back, or along its turned growth '
    'with no way, until its far side is on the other\'s face: the box and its pivot move alike) and CEM_PLAT (the '
    'line found from its turned side\'s middle along its turned way). Write it before the box each frame, or at least '
    'before the first CEM_OP / CEM_FINAL / CEM_PLACE. Read: the tilt written.',
    '- CEM_PIVX / CEM_PIVY (0x0F0003F4 / 3F5, new). Write the pivot, world X / Y (where the box turns about; write it '
    'whenever the object moves, before its box: a block carried by CEM_PLAT moves its pivot with it). Read: the pivot '
    '(after a CEM_PLACE that moved a tilted block: moved with it).',
    '- CEM_PLAT (changed in cem16): the read that finds the line also puts the side back on it when it is sunk in the '
    'line by more than 0.005 (cem15: only past 0.1 either way). A box made a frame late on a line that moves across '
    'itself slowly (a platform rising under 0.1 a frame, a sloped one sliding) sat sunk in it, and probes started just '
    'over its base (Cementoss\'s support check) met nothing. Floating over it is still left alone up to 0.1. A tilted '
    'box\'s side is put back along its turned way.',
    '- Gotcha (cem16): the model is not turned by these (they are the collision\'s): turn it yourself the same way '
    '(MSC PostureModule(4, -TILT x facing, 0, 0), Rotation_Set), placed at the turned point. Before cem16 all three '
    'read 0 and the box stays upright.',
    '',
    '## Gotchas',
    '- One box per object: a second CEM_OP write reshapes the first. Cementoss\'s wall is many articles, one box '
    'each.',
    '- A size under 0.25 is not made. The game\'s own stage collision is never changed.',
    '- An executable without the cave reads 0 for every one of them and does nothing on a write.',
    '- (cem9) A ramp is one line: it has no sides or underside. CEM_BELT only acts on a ramp (CEM_OP 4); a belt left '
    'on keeps carrying until set to 0 or the ramp is removed. Before exe_v46z_gkb21_cem9, CEM_OP 4 does nothing and '
    'CEM_BELT / CEM_HUD_U read 0.',
]
VANILLA_HELP.update({
    'Float_Var_Compare': _CEM_VARS,
    'SET_FLOAT': _CEM_VARS,
})
VANILLA_EXAMPLES.update({
    'Float_Var_Compare': [
        '// Cementoss\'s pillar article (game script): its box asked for, then a hitbox only while the box is live',
        '// (CEM_OP 1) and not held (2: a fighter in the way)',
        'SET_FLOAT(Value=-10, Variable=CEM_X0)',
        'SET_FLOAT(Value=0, Variable=CEM_Y0)',
        'SET_FLOAT(Value=10, Variable=CEM_X1)',
        'SET_FLOAT(Value=40, Variable=CEM_Y1)',
        'SET_FLOAT(Value=1, Variable=CEM_OP)',
        'Float_Var_Compare(Variable=CEM_OP, Method=0, Value=1)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_2)',
        '}',
        '',
        '// no room for another box (CEM_FREE 0): spend nothing (VAR_3 = 0)',
        'Float_Var_Compare(Variable=CEM_FREE, Method=0, Value=0)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=0, Variable=VAR_3)',
        '}',
        '',
        '// (cem9) the up special still cooling down (CEM_HUD_U above 0): VAR_4 = 1',
        'Float_Var_Compare(Variable=CEM_HUD_U, Method=5, Value=0)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_4)',
        '}',
        '',
        '// (cem11) a down air whose sweetspot is hitbox id 0: VAR_5 = 1 if id 0 (and nothing else) hit a fighter',
        'FRAME(Frames=16)',
        'Float_Var_Compare(Variable=CEM_HITID, Method=0, Value=1)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_5)',
        '}',
        '',
        '// (cem11) any of its hitboxes hit a body (not a shield): VAR_6 = 1',
        'Float_Var_Compare(Variable=CEM_HITID, Method=5, Value=0)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_6)',
        '}',
        '',
        '// (cem18) Cementoss\'s down air: sweetspot ids 0 - 3 and sourspot ids 4 / 5, all Part 0. Only the sourspot hit:',
        '// CEM_HITID reads 16, 32 or 48 (before cem18: 1, as if id 0 had hit). VAR_8 = 1 when it is 16 or more and',
        '// none of ids 0 - 3 hit (under 64 and a multiple of 16: here 16 / 32 / 48 compared one by one)',
        'FRAME(Frames=16)',
        'Float_Var_Compare(Variable=CEM_HITID, Method=0, Value=16)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_8)',
        '}',
        'Float_Var_Compare(Variable=CEM_HITID, Method=0, Value=32)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_8)',
        '}',
        'Float_Var_Compare(Variable=CEM_HITID, Method=0, Value=48)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_8)',
        '}',
        '',
        '// (cem14) a block owned by slot 1, hit by anyone else this frame (CEM_DMG above 0): VAR_7 = 1 (a shake)',
        'SET_FLOAT(Value=1, Variable=CEM_DMG)',
        'Float_Var_Compare(Variable=CEM_DMG, Method=5, Value=0)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_7)',
        '}',
        '',
        '// (cem14) a pillar 31 wide and 47 tall asked on the floor at (0, 0), its ball flying straight down (way 5):',
        '// refused (3: it would overlap another block whatever the move) -> VAR_8 = 1 (don\'t make it)',
        'SET_FLOAT(Value=-15.5, Variable=CEM_X0)',
        'SET_FLOAT(Value=0, Variable=CEM_Y0)',
        'SET_FLOAT(Value=15.5, Variable=CEM_X1)',
        'SET_FLOAT(Value=47, Variable=CEM_Y1)',
        'SET_FLOAT(Value=43, Variable=CEM_PLACE)',
        'Float_Var_Compare(Variable=CEM_PLACE, Method=0, Value=3)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_8)',
        '}',
        '',
        '// (cem14) a projectile\'s next step from (20, 30) to (24, 26) against the blocks: a floor met (11) -> VAR_9 = 1;',
        '// its entry freed after (CEM_OP 0)',
        'SET_FLOAT(Value=20, Variable=CEM_X0)',
        'SET_FLOAT(Value=30, Variable=CEM_Y0)',
        'SET_FLOAT(Value=24, Variable=CEM_X1)',
        'SET_FLOAT(Value=26, Variable=CEM_Y1)',
        'SET_FLOAT(Value=3, Variable=CEM_SWEEP)',
        'Float_Var_Compare(Variable=CEM_SWEEP, Method=0, Value=11)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_9)',
        '}',
        'SET_FLOAT(Value=0, Variable=CEM_OP)',
        '',
        '// (cem15) a block on a platform: its surface asked once (1: the floor under it), then each frame its place',
        '// (VAR_13 / VAR_14) moved by its line\'s move (VAR_10 / VAR_11 = 0 - the move; SUB_FLOAT_2 of them adds it),',
        '// before its box is written from VAR_13 / VAR_14; the line gone (2) -> VAR_12 = 1',
        'SET_FLOAT(Value=1, Variable=CEM_PLAT)',
        'Float_Var_Compare(Variable=CEM_PLAT, Method=0, Value=1)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=0, Variable=VAR_10)',
        '    SUB_FLOAT_2(Variable=VAR_10, SourceVariable=CEM_PDX)',
        '    SUB_FLOAT_2(Variable=VAR_13, SourceVariable=VAR_10)',
        '    SET_FLOAT(Value=0, Variable=VAR_11)',
        '    SUB_FLOAT_2(Variable=VAR_11, SourceVariable=CEM_PDY)',
        '    SUB_FLOAT_2(Variable=VAR_14, SourceVariable=VAR_11)',
        '}',
        'Float_Var_Compare(Variable=CEM_PLAT, Method=0, Value=2)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_12)',
        '}',
        '',
        '// (cem16) a pillar on a slope, tilted 20 degrees (counter-clockwise) about its base (10, 3.64), asked as if',
        '// upright: is the executable turning it (CEM_TILT reads back non-zero: cem16 or later)? -> VAR_15 = 1;',
        '// one asked overlapping another block that was moved out (2): its pivot moved with it -> VAR_16 = the new X',
        'SET_FLOAT(Value=20, Variable=CEM_TILT)',
        'SET_FLOAT(Value=10, Variable=CEM_PIVX)',
        'SET_FLOAT(Value=3.64, Variable=CEM_PIVY)',
        'SET_FLOAT(Value=-5.5, Variable=CEM_X0)',
        'SET_FLOAT(Value=3.64, Variable=CEM_Y0)',
        'SET_FLOAT(Value=25.5, Variable=CEM_X1)',
        'SET_FLOAT(Value=50.64, Variable=CEM_Y1)',
        'SET_FLOAT(Value=3, Variable=CEM_PLACE)',
        'Float_Var_Compare(Variable=CEM_TILT, Method=1, Value=0)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=1, Variable=VAR_15)',
        '}',
        'Float_Var_Compare(Variable=CEM_PLACE, Method=0, Value=2)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=0, Variable=VAR_16)',
        '    SUB_FLOAT_2(Variable=VAR_16, SourceVariable=CEM_PIVX)',
        '}',
        '',
        '// (changed in cem16) a block made a frame late on a platform rising 0.05 a frame: the CEM_PLAT read that finds',
        '// the line now also puts it back out of the line it sank in (CEM_PDY reads 0.05 on that read; cem15 left it',
        '// sunk, read 0): its place VAR_14 moved up by it, as on every later read',
        'SET_FLOAT(Value=1, Variable=CEM_PLAT)',
        'Float_Var_Compare(Variable=CEM_PLAT, Method=0, Value=1)',
        'True(Offset=0){',
        '    SET_FLOAT(Value=0, Variable=VAR_11)',
        '    SUB_FLOAT_2(Variable=VAR_11, SourceVariable=CEM_PDY)',
        '    SUB_FLOAT_2(Variable=VAR_14, SourceVariable=VAR_11)',
        '}',
    ],
    'SET_FLOAT': [
        '// a passable cement slab 32 wide at height 30 (world X -16 to 16), then removed at frame 120',
        'SET_FLOAT(Value=-16, Variable=CEM_X0)',
        'SET_FLOAT(Value=27, Variable=CEM_Y0)',
        'SET_FLOAT(Value=16, Variable=CEM_X1)',
        'SET_FLOAT(Value=30, Variable=CEM_Y1)',
        'SET_FLOAT(Value=2, Variable=CEM_OP)',
        'FRAME(Frames=120)',
        'SET_FLOAT(Value=0, Variable=CEM_OP)',
        '',
        '// (cem12 / cem13) a rising wall section\'s hitbox in hit group 17 (slot 0, use 2): every section of that use',
        '// writes 17 each frame its hitbox is out, so a fighter is hit by only one of them; 0 when it stands (it leaves)',
        'Extended_Special_Hitbox(ID=0, Part=0, Bone=0, Damage=16.67, Angle=40, KBG=76, FKB=0, BKB=34, Size=8.07, X=0, '
        'Y=1, Z=0, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=0, Rebound=0, ShieldDamage=0, SFXLevel=1, SFXType=1, '
        'Ground/Air=3, Direct/Indirect=2, Type=1, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, Shieldable=1, '
        'Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, NoGrabRelease=0, '
        'TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, X2=0, Y2=33.6, Z2=0)',
        'SET_FLOAT(Value=17, Variable=CEM_HITGROUP)',
        'FRAME(Frames=9)',
        'Remove_All_Hitboxes()',
        'SET_FLOAT(Value=0, Variable=CEM_HITGROUP)',
        '',
        '// (cem14) a wall section 27 wide and 33 tall rising from (40, 0): its full size in family 17 (its use) and',
        '// placed out of every other block\'s (base 3: its bottom on the floor; no way: up onto one in its way); its',
        '// owner (slot 0) told so that hits on it count (others\' read from CEM_DMG, his own from CEM_DMG_OWN)',
        'SET_FLOAT(Value=26.5, Variable=CEM_X0)',
        'SET_FLOAT(Value=0, Variable=CEM_Y0)',
        'SET_FLOAT(Value=53.5, Variable=CEM_X1)',
        'SET_FLOAT(Value=33, Variable=CEM_Y1)',
        'SET_FLOAT(Value=17, Variable=CEM_FINAL)',
        'SET_FLOAT(Value=3, Variable=CEM_PLACE)',
        'SET_FLOAT(Value=0, Variable=CEM_DMG)',
        '',
        '// (cem9) a 40-degree ramp 30 long rising to the right from (0, 0), its belt carrying riders up it at 1.1 a',
        '// frame (Cementoss\'s stairs: his slab article sets these every frame); CEM_OP 4 again moves / grows it',
        'SET_FLOAT(Value=0, Variable=CEM_X0)',
        'SET_FLOAT(Value=0, Variable=CEM_Y0)',
        'SET_FLOAT(Value=22.98, Variable=CEM_X1)',
        'SET_FLOAT(Value=19.28, Variable=CEM_Y1)',
        'SET_FLOAT(Value=1.1, Variable=CEM_BELT)',
        'SET_FLOAT(Value=4, Variable=CEM_OP)',
        'FRAME(Frames=60)',
        'SET_FLOAT(Value=0, Variable=CEM_BELT)',
        'SET_FLOAT(Value=4, Variable=CEM_OP)',
        '',
        '// (cem16) a pillar 31 wide and 47 tall standing on a 40-degree slope rising to the right (its normal leans',
        '// left: tilt +40) at (0, 0): its tilt and base (the pivot) first, then its box written upright about the base;',
        '// the executable turns its collision (its top a floor along the normal, its sides walls). Then each frame of',
        '// its growth only the box changes (the tilt and pivot stay)',
        'SET_FLOAT(Value=40, Variable=CEM_TILT)',
        'SET_FLOAT(Value=0, Variable=CEM_PIVX)',
        'SET_FLOAT(Value=0, Variable=CEM_PIVY)',
        'SET_FLOAT(Value=-15.5, Variable=CEM_X0)',
        'SET_FLOAT(Value=0.02, Variable=CEM_Y0)',
        'SET_FLOAT(Value=15.5, Variable=CEM_X1)',
        'SET_FLOAT(Value=47, Variable=CEM_Y1)',
        'SET_FLOAT(Value=1, Variable=CEM_OP)',
        'FRAME(Frames=60)',
        'SET_FLOAT(Value=0, Variable=CEM_OP)',
    ],
})

VANILLA_HELP.update({
    'Sound_Effect': _SOUND_IDS + ['', 'Sound_Effect (PLAY_SE) plays the sound once from the fighter (a looping tone loops '
                                  'until stopped: use Transient_Sound_Effect for those, which ends with the status).'],
    'Transient_Sound_Effect': _SOUND_IDS + ['', 'Transient_Sound_Effect (PLAY_STATUS) plays a looping sound until the status '
                                            'ends (or Stop_Sound_Effect with the same id); the Sound Effect Viewer\'s Loop '
                                            'column shows which tones loop.'],
    'Stop_Sound_Effect': _SOUND_IDS + ['', 'Stop_Sound_Effect (STOP_SE) stops the sound with that id (one started by '
                                       'Sound_Effect / Transient_Sound_Effect).'],
})
VANILLA_EXAMPLES.update({
    'Sound_Effect': [
        '// Greninja (sound script): his own ice detonation sound, label 97 of his se row 0x768 (skeleton / ice',
        '// detonation sound build: tools/gekkouga_sound.py), then the common strong-launch sound futtobi_l (row 0, the common',
        '// bank snd_se_joucyu; every fighter plays these with the same command). The Sound Effect Viewer\'s Add to',
        '// Script writes such lines; hover an id for its tone and alias',
        'FRAME(Frames=12)',
        'Sound_Effect(SFX=0x7680061)',
        'FRAME(Frames=20)',
        'Sound_Effect(SFX=0x46)',
    ],
    'Transient_Sound_Effect': [
        '// the common dizzy loop (0x61, snd_se_common_furafura: it loops) for as long as the status lasts, ended early',
        '// at frame 90 with Stop_Sound_Effect',
        'Transient_Sound_Effect(SFX=0x61)',
        'FRAME(Frames=90)',
        'Stop_Sound_Effect(SFX=0x61)',
    ],
    'Stop_Sound_Effect': [
        '// Greninja: his own skeleton voice (0x0768005D, SkVoice1) cut off at frame 40',
        'Sound_Effect(SFX=0x768005D)',
        'FRAME(Frames=40)',
        'Stop_Sound_Effect(SFX=0x768005D)',
    ],
})

# --- status_trail v1: Effect_Loop (tools/status_trail_cave.py, exe_v46z_ui12) ------------------------------------------
_GLOW = ('Sword_Glow(Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, '
         'Z2=0, Terminate=1, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, '
         'Axis=0, Unused=0, BlendMode=0xB, Shader=1)')
GROUP['Effect_Loop'] = 'Threads'
HELP['Effect_Loop'] = [
    '## How it works',
    'Makes a thread (Thread_Start\'s block, this object\'s, by its ID) an effect loop: each time the block ends it '
    'starts again from its first command (the next frame), so the sword trails and glows in it are put up again '
    'every cycle, for as long as the move lasts. It ends by itself when the move\'s effects end (the status '
    'changes: the game\'s own "end of the action", where it ends the effects and the trails made with Terminate=1), '
    'or at Effect_Loop(ID, 0), Thread_Stop(ID), a KO / the object\'s set-up.',
    '"Sword trails / glows" here: the block\'s Sword_Glow / Sword_Glow2 trail (with its Graphic, the blade flare at '
    'Bone3) and any effect it puts on a bone (External_Graphic, the game\'s EFFECT_FOLLOW, Graphic_Effect4, '
    'EFFECT_FOLLOW_COLOR, ...). Any other command in the block loops too (hitboxes, sounds).',
    '',
    '## What already covered part of it',
    '- A Sword_Glow with Terminate=1 already lasts until Terminate_Sword_Glow or the end of the move: one trail for '
    'one move needs no loop.',
    '- Thread_Start with Set_Loop / Goto and WAIT already re-issues effects (Thread_Start Example 2), but such a '
    'thread outlives the move (threads keep running after the status changes) unless a Thread_Stop catches every '
    'way out of the move, each re-issued Sword_Glow starts a new trail (the old one restarts or a second one '
    'stacks on it), and a Set_Loop has a fixed count.',
    '- Effect_Loop adds: the loop ends with the move by itself, has no count, and (Mode 2) keeps one trail unbroken '
    'however often the block runs.',
    '',
    '## Parameters',
    '- ID: the thread\'s ID (as given to Thread_Start), this object\'s. Give Effect_Loop after the Thread_Start (the '
    'same frame or later). -1: every thread of this object (Modes 1 / 2), every loop of it (Mode 0). An ID with no '
    'thread: nothing.',
    '- Mode:',
    '  - 1: re-arm. The block restarts each time it ends; the period is the block\'s own length (a WAIT at its end). '
    'Each cycle makes its effects again: end the last cycle\'s first (Terminate_Sword_Glow, Terminate_Graphic_Effect '
    'in the block) for a pulse, or leave them for layered glows.',
    '  - 2: re-arm and hold the trail. As 1, and the first trail the block makes runs on unbroken: while it is up, '
    'trail commands of this object (the block\'s next Sword_Glows, the move\'s scripts\') start no other one, and '
    'Terminate_Sword_Glow in the scripts is ignored. The move\'s end still ends it (Terminate=1), and Mode 0 can fade '
    'it. The block\'s other effects re-arm as in Mode 1.',
    '  - 0: stop. The loop(s) and their threads end now (a block in mid-run is cut); a trail Mode 2 held fades over '
    'FadeTime frames (-1: it stays on, for a later Terminate_Sword_Glow or the move\'s end).',
    '- FadeTime: Mode 0 only (as Terminate_Sword_Glow\'s FadeTime); write 0 in Modes 1 / 2.',
    '',
    '## Timing',
    '- The block\'s first run is the frame after Thread_Start (a thread\'s first frame); each restart is the frame '
    'after its Script_End. A block of WAIT(Frames=10) runs every 11 frames.',
    '- Flags bit 1 of the Thread_Start: the loop also runs through hitlag (as any thread).',
    '- The loop\'s end with the move: the status change ends the object\'s effects first, then the loop ends at its '
    'next run (it makes nothing more). A status that keeps the effects (some multi-status moves) keeps the loop too.',
    '',
    '## Gotchas',
    '- A plain Thread_Start again with the same ID restarts the thread as a plain one (no loop): give Effect_Loop again.',
    '- Mode 2 holds one trail per object: while it\'s up, this object\'s other trails (another move\'s, a second '
    'Sword_Glow) don\'t start. End it (Mode 0) before a trail of its own is wanted.',
    '- Effect_Loop from inside its own block (re-issued each cycle) is fine: the same loop, its held trail kept.',
    '- Up to 32 threads at once across all objects (each loop is one).',
    '- Not seen in game yet: tested in an emulator on the executable\'s own code (the thread runner, the game\'s '
    'interpreter, the Sword_Glow / Terminate_Sword_Glow handlers, the EffectModule entries). Whether Sword_Glow\'s '
    'Graphic flare is held with the trail in Mode 2 (made with it) or made again each cycle is not confirmed.',
    '',
    'Hitbox Viewer (v1.7.37): simulated. Mode 1 / 2 runs the thread\'s block again from the frame after it ends, '
    'Mode 2 also holds its trail (Terminate_Sword_Glow skipped, no other trail while it is up); Mode 0 ends the loop '
    'and fades the held trail over FadeTime.',
    'Needs exe_v46z_ui12 / gkb23 / gkb23_cem16 / gkb23_cem18 or later (tools/status_trail_cave.py). Without it a '
    'script that uses this command won\'t load properly: ship the executable with any script that uses it.',
]
EXAMPLES['Effect_Loop'] = [
    '// Example 1: a sword that keeps its cyan trail for the whole move, however long it lasts (a held charge, a',
    '// loop of spins): Mode 2 holds the one trail; the block runs every 21 frames and its Sword_Glow starts no',
    '// second trail. It ends with the move (Terminate=1)',
    'Thread_Start(Offset=0, ID=1, Flags=0){',
    '    ' + _GLOW,
    '    WAIT(Frames=20)',
    '}',
    'Effect_Loop(ID=1, Mode=2, FadeTime=0)',
    '',
    '// Example 2: a pulsing glow on the sword every 12 frames until the move ends: Mode 1 re-arms the block, which',
    '// ends the last pulse first (External_Graphic = the game\'s EFFECT_FOLLOW: the glow follows the sword joint)',
    'Thread_Start(Offset=0, ID=2, Flags=1){',
    '    Terminate_Graphic_Effect(Graphic=0x3390001, KillParticles=0, KillImmediately=0)',
    '    External_Graphic(Graphic=0x3390001, Bone=0x19, X=0, Y=7, Z=0, XRot=0, YRot=0, ZRot=0, Size=1.2, Terminate=1)',
    '    WAIT(Frames=11)',
    '}',
    'Effect_Loop(ID=2, Mode=1, FadeTime=0)',
    '',
    '// Example 3: a held trail let go early: from frame 30 the loop stops and the trail fades over 6 frames',
    '// (Terminate_Sword_Glow alone is ignored while Mode 2 holds the trail)',
    'Thread_Start(Offset=0, ID=3, Flags=0){',
    '    ' + _GLOW,
    '    WAIT(Frames=9)',
    '}',
    'Effect_Loop(ID=3, Mode=2, FadeTime=0)',
    'FRAME(Frames=30)',
    'Effect_Loop(ID=3, Mode=0, FadeTime=6)',
    '',
    '// Example 4: every thread of this move loops (ID -1), until frame 50 where all of them stop and a held trail',
    '// is left on (FadeTime -1) for the move\'s end to take',
    'Thread_Start(Offset=0, ID=4, Flags=0){',
    '    ' + _GLOW,
    '    WAIT(Frames=15)',
    '}',
    'Thread_Start(Offset=0, ID=5, Flags=0){',
    '    External_Graphic(Graphic=0x3390001, Bone=0x19, X=0, Y=12, Z=0, XRot=0, YRot=0, ZRot=0, Size=0.8, Terminate=1)',
    '    WAIT(Frames=7)',
    '}',
    'Effect_Loop(ID=-1, Mode=2, FadeTime=0)',
    'FRAME(Frames=50)',
    'Effect_Loop(ID=-1, Mode=0, FadeTime=-1)',
]
# --- status_trail v2: Status_Set_Hold (tools/status_trail_cave.py --v2) ---------------------------------------------
HELP['Status_Set_Hold'] = [
    '## How it works',
    'Status_Set with a choice of hold. It changes the target\'s status as Status_Set does (the same code: '
    'StatusModule(3, status, 0), written at once; every Target), and chooses, for this one request, whether it is held '
    'against the status a hit gives the target: a hit lands after every script of the frame and the target takes the '
    'hit\'s own status (Damage, DamageFly, GuardDamage, sleep, freeze, ...) on its next status update, which would '
    'replace yours. While a request is held (its frame and the next Frames), a status a hit gives the target becomes '
    'the requested one instead.',
    '',
    '## Parameters',
    '- Target: as Status_Set (0 this object: never held, 1 nearest opponent, 2 the last fighter hit, 3-10 player '
    'slots 1-8, 11 the last attacker, 12 the fighter this attack hit).',
    '- Status: the status kind (reference/msc-note-sheet/Actions_Fighters.csv: 0x59 shield break, 0x5D dizzy, 0x47 '
    'DamageFly, ...).',
    '- Hold: 0 auto: what Status_Set does: held, unless Status is a damage reaction (0x45 Damage on the ground, 0x46 '
    'Damage, 0x47 DamageFly, 0x48 DamageFlyRoll, 0x13A Ryu\'s DamageFly: the statuses that take a hit\'s knockback), '
    'which is written at once and not held, so a launcher\'s own reaction stands. 1 always: held whatever the status, '
    'the damage reactions too (the exe_v46z_ui12 - Giga Mac v23 rule): a weak hit\'s flinch can be turned into '
    'tumble. 2 never: written at once and not held (the rule before ui12): a hit in the window gives its own status. '
    'Any other value: 0.',
    '- Frames: how long the hold lasts: the request\'s frame and this many after it, 1-255 (more is 255). 0 (or '
    'negative): the default, 2 frames, which covers the hit frame\'s and the next one\'s status update. Not used '
    'when the request isn\'t held (Hold 2, or Hold 0 with a damage reaction).',
    '',
] + TARGETS + [
    '',
    '## Gotchas',
    '- Give it the frame the hit is known (Hit_Check sees it: the frame after the hit lands) or the frame after, as '
    'Status_Set.',
    '- A held request turns every hit\'s status in its window into yours, a second attacker\'s too (4 times a '
    'request at most); a long Frames holds through later hits. Your status itself, and a status that isn\'t a hit\'s '
    '(a landing, Wait), are never replaced.',
    '- Several requests (Status_Set or Status_Set_Hold) on one target in a frame: the last one wins; one that isn\'t '
    'held ends an earlier one\'s hold.',
    '- The mode is for this command\'s request only. Status_Set, SET_FLOAT to a STATUS variable and MSC\'s writes '
    'always use auto (there is no variable for the mode).',
    '- Hitstun_Set has no setting: it is held 2 frames, as before.',
    '- New command (5 words): old scripts are unchanged; Status_Set keeps its 2 parameters.',
    '',
    'Hitbox Viewer: listed under the frame it runs, as Status_Set; the enemy\'s status itself isn\'t played.',
    'Needs status_trail v2 (tools/status_trail_cave.py --v2: the Giga Mac executable from StatusSet_damage_fix on). '
    'Without it a script that uses this command won\'t load properly: ship the executable with any script that uses '
    'it.',
]
EXAMPLES['Status_Set_Hold'] = [
    '// Example 1: freeze, then free the frozen fighter (0x46) and launch it with a 12% hit the same frame. Hold=0',
    '// (auto, what Status_Set does) doesn\'t hold a damage reaction: the launcher\'s DamageFly stands',
    'FRAME(Frames=15)',
    _hitbox('Hitbox', Damage=4, Angle=361, KBG=40, BKB=30, Size=6, Z=9, Effect=4),
    'FRAME(Frames=18)',
    'Remove_All_Hitboxes()',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    Status_Set_Hold(Target=2, Status=0x46, Hold=0, Frames=0)',
    '}',
    _hitbox('Special_Hitbox', Damage=12, Angle=361, KBG=80, BKB=60, Size=7, Z=9),
    'FRAME(Frames=21)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: a hit that shield-breaks the fighter it hit (0x59) and sticks: the hit\'s damage status becomes',
    '// 0x59 (Hold=1 says it; auto holds 0x59 too)',
    'FRAME(Frames=10)',
    _hitbox('Hitbox', Damage=8, Angle=361, KBG=100, BKB=40, Size=5, Z=8),
    'WAIT(Frames=1)',
    'Remove_All_Hitboxes()',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    Status_Set_Hold(Target=2, Status=0x59, Hold=1, Frames=0)',
    '}',
    '',
    '// Example 3: tumble forced from a weak jab: Hold=1 holds even a damage reaction, so the jab\'s flinch',
    '// (0x45 / 0x46) becomes DamageFly (0x47) for the fighter this attack hit',
    'FRAME(Frames=3)',
    _hitbox('Hitbox', Damage=3, Angle=361, KBG=30, BKB=20, Size=4, Z=7),
    'WAIT(Frames=1)',
    'Remove_All_Hitboxes()',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    Status_Set_Hold(Target=12, Status=0x47, Hold=1, Frames=0)',
    '}',
    '',
    '// Example 4: dizzy (0x5D) written at once and not held (Hold=2, before ui12): if a hit lands on the fighter in',
    '// the next frames, its own status wins',
    'FRAME(Frames=30)',
    'Status_Set_Hold(Target=2, Status=0x5D, Hold=2, Frames=0)',
    '',
    '// Example 5: a slow multi-hit: the shield break held for 8 frames (Frames=8), so a late hit of the move',
    '// arriving after the default 2 frames also gives 0x59',
    'FRAME(Frames=20)',
    'Status_Set_Hold(Target=2, Status=0x59, Hold=1, Frames=8)',
]
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '## Status_Set / Hitstun_Set on the hit frame (exe_v46z_ui12)',
    '- On an opponent a hit lands on, Status_Set / Hitstun_Set now stick when given the frame the hit is known (or '
    'the frame after): the request is held for the target 2 more frames, and the hit\'s own damage status / hitstun '
    'in that window become yours. Before ui12 they were overwritten, and had to wait out the hitlag (that still '
    'works). See their help.',
    '- status_trail v2: a Status_Set into a damage reaction (0x45 / 0x46 / 0x47 / 0x48 / 0x13A) is no longer held, so '
    'a launcher in the same frame launches; Status_Set_Hold chooses the hold (auto / always / never) and its length.',
    '',
]

# --- kb_limit v1: Hitbox_KB_Limit, the Extra commands' KBMin / KBMax (tools/hitbox_kb_cave.py, exe_v46z_ui13) -----------
GROUP['Hitbox_KB_Limit'] = 'Hitboxes & hits'
HELP['Hitbox_KB_Limit'] = [
    '## How it works',
    'Gives a hitbox that is out (made earlier in the script by Hitbox / Special_Hitbox / Extended_Special_Hitbox / '
    'Collateral / Extra_... with the same ID, this frame or before) a knockback minimum and cap: each of its hits '
    'gives at least KBMin and at most KBMax knockback. The hitbox itself is not changed (damage, angle, KBG / BKB, '
    'the hit\'s effect and sound): only how far and how long the victim is sent. The same as writing KBMin, KBMax at '
    'the end of an Extra command, for any hitbox command.',
    '',
    '## Parameters',
    '- ID: the hitbox\'s ID (Part doesn\'t matter: one hitbox per ID). -1: every hitbox this object has out (fighters '
    'have IDs 0-9, a projectile its own count). An ID the object doesn\'t have: nothing.',
    '- KBMin (float): the least knockback a hit gives. 0 (or less) = no minimum.',
    '- KBMax (float): the most knockback a hit gives. 0 (or less) = no cap. Applied after KBMin (KBMin above KBMax: '
    'KBMax).',
    '- KBMin = KBMax = 0: the hitbox\'s limits cleared (its hits are the game\'s again).',
    '- Either may be a variable (VAR_0, a New_Var, |NEG): its value when the command runs (not followed later; '
    '|FOLLOW / |WORLD aren\'t accepted); below 0: 0.',
    '',
    '## The values',
    '- The game\'s knockback units, what the Hitbox Viewer\'s calculator shows: hitstun = knockback x 0.4 frames, '
    'launch speed = knockback x 0.03 a frame, tumble from 80 knockback (32 frames of hitstun). E.g. KBMax 80 keeps '
    'every hit out of tumble; KBMin 80 makes every hit tumble.',
    '- Applied to the final knockback of each hit: after the damage (staleness, charge), the victim\'s percent and '
    'weight, the attacker\'s rage and the victim\'s multipliers (crouch cancel, Metal Box, its own), a set '
    'knockback (FKB) hit as any other. The game\'s 0 - 2500 hold comes after it, and the match\'s launch rate. '
    'Hitstun, tumble and the launch all follow the limited value; an Extra hitbox\'s HitstunMul multiplies that '
    'hitstun.',
    '',
    '## When it ends',
    '- It belongs to that hitbox: the next hitbox command with the same ID (a new hitbox, plain or Extra) starts '
    'without it; Remove_All_Hitboxes / Remove_Hitbox take it away with the hitbox. Change_Hitbox_Damage / '
    'Change_Hitbox_Size keep it. So in a loop that makes the hitbox again, give Hitbox_KB_Limit again after each '
    'hitbox command.',
    '- A later Hitbox_KB_Limit on the same hitbox replaces its limits (0, 0 removes them).',
    '',
    '## Gotchas',
    '- Order: the hitbox command first, then Hitbox_KB_Limit (the same frame or later). Before its hitbox it limits '
    'the old one, which the new hitbox then replaces.',
    '- On a plain hitbox it takes one of the Extra hitboxes\' 128 shared records (with neutral extras: its hits are '
    'otherwise exactly the plain hitbox\'s), held as long as that hitbox is out, as an Extra command\'s is. ID -1 '
    'takes one for each hitbox the object has set since it was set up (an ID never used is left alone): prefer '
    'explicit IDs in moves that run often.',
    '- Hitbox_Hold works with it on the same hitbox, in either order.',
    '- Hits only: shield damage and shield push are the game\'s.',
    '- Projectiles (articles) use it in their own scripts, on their own hitbox IDs (an item\'s own ACMD too, as long '
    'as its object has the fighters\' AttackModule layout: not checked in game). At hit time the limit is the '
    'victim\'s knockback code\'s, so it works whoever the attacker is: fighter, projectile or item.',
    '',
    'Hitbox Viewer: the calculator holds the knockback to the limits ("raised to KBMin" / "capped at KBMax", with '
    'the value without them) and the list\'s Extras column shows them.',
    'Needs exe_v46z_ui13 / gkb24 or later (tools/hitbox_kb_cave.py). Without it a script that uses this command '
    'won\'t load properly: ship the executable with any script that uses it.',
]
EXAMPLES['Hitbox_KB_Limit'] = [
    '// Example 1: a vanilla Special_Hitbox made a combo starter: never more than 75 knockback (no tumble at any',
    '// percent), never less than 30 (it always pushes the opponent out of the jab range)',
    'FRAME(Frames=5)',
    _hitbox('Special_Hitbox', ID=0, Damage=6, Angle=75, KBG=80, BKB=35, Size=5, Y=8, Z=7),
    'Hitbox_KB_Limit(ID=0, KBMin=30, KBMax=75)',
    'WAIT(Frames=3)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: every hitbox of a multi-part smash capped at 180 knockback (ID -1), and the cap lifted for its',
    '// last active frames (0, 0), when the late hit should kill',
    'FRAME(Frames=14)',
    _hitbox('Hitbox', ID=0, Damage=16, Angle=361, KBG=98, BKB=40, Size=5, Z=8),
    _hitbox('Hitbox', ID=1, Damage=14, Angle=361, KBG=98, BKB=40, Size=4, Z=14),
    'Hitbox_KB_Limit(ID=-1, KBMin=0, KBMax=180)',
    'FRAME(Frames=17)',
    'Hitbox_KB_Limit(ID=-1, KBMin=0, KBMax=0)',
    'FRAME(Frames=19)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: a rapid jab loop that holds the victim (Hitbox_Hold) with a minimum, so each hit gives at least',
    '// 20 knockback (8 frames of hitstun) at 0%: the loop can\'t be escaped between hits. Each loop makes the hitbox',
    '// again, so each gets both again',
    'FRAME(Frames=2)',
    _hitbox('Special_Hitbox', ID=0, Damage=0.5, Angle=361, KBG=10, BKB=10, Size=5, Y=7, Z=9, Hitlag=0.4, SDI=0.5,
            Rebound=0, SFXLevel=0, Type=10),
    'Hitbox_Hold(ID=0, Mode=1)',
    'Hitbox_KB_Limit(ID=0, KBMin=20, KBMax=0)',
    'WAIT(Frames=1)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 4: the cap from a variable set earlier (VAR_4 = 120 here; anything the script works out, e.g. from',
    '// a charge), read when Hitbox_KB_Limit runs',
    'SET_FLOAT(Value=120, Variable=VAR_4)',
    'FRAME(Frames=9)',
    _hitbox('Special_Hitbox', ID=2, Damage=12, Angle=45, KBG=100, BKB=50, Size=6, Z=10),
    'Hitbox_KB_Limit(ID=2, KBMin=0, KBMax=VAR_4)',
    'WAIT(Frames=2)',
    'Remove_All_Hitboxes()',
]
# the longer forms of the Extra commands (KBMin, KBMax at the end; their own CRCs, shown under the same names): the
# same help (the command list shows the original only)
for _short in ('Extra_Special_Hitbox', 'Extra_Extended_Special_Hitbox'):
    GROUP[_short + '_KB'] = GROUP[_short]
    HELP[_short + '_KB'] = HELP[_short]

# --- Lucario's Aura Charges (tools/lucario_cave.py, built on GigaMac v24's d23e83f5): PLAYER_KEEP -------------------------
# No command changed: SET_FLOAT / SUB_FLOAT_2 / Float_Var_Compare (and MSC's WorkModule) take the new ID 0x0F0003CF.
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '## PLAYER_KEEP (Lucario\'s aura executable)',
    'PLAYER_KEEP (0x0F0003CF): a float per player that no KO and no form change resets (Lucario\'s aura charges keep '
    'their level in it through Mega Lucario and back). SET_FLOAT, SUB_FLOAT_2 and Float_Var_Compare are unchanged: '
    'they take this ID. See New_Var\'s help (group "Variables").',
    '',
]
HELP['New_Var'][-2:-2] = [
    '## A value kept through KOs and form changes: PLAYER_KEEP (new variable, Lucario\'s aura executable)',
    'Every variable above (VAR_n, a New_Var name with any Scope) belongs to one object: a KO sets the fighter up again '
    '(its variables back to 0 / Initial), and a form change (Lucario into Mega Lucario, a Final Smash transformation) '
    'is another object with variables of its own. PLAYER_KEEP (0x0F0003CF, a float; tools/lucario_cave.py) is kept '
    'outside the objects, one per player:',
    '- Every form of the fighter in that player slot reads and writes the same value: what Lucario writes, Mega Lucario '
    'reads, and back. (The other kind switches, Bowser / Giga Bowser and Wario / Wario-Man, work the same way: not tested '
    'in game.)',
    '- No KO, respawn or status touches it: it holds for the whole match, every stock.',
    '- It is emptied (0) by the game\'s clear-all: match start, match end or quit, a rematch, a training-mode reset.',
    '- A fighter\'s only: a script of an article (projectile) reads 0 and its writes do nothing (it isn\'t its owner\'s).',
    '- Floats: SET_FLOAT writes it, SUB_FLOAT_2 adds to it (a variable holding the negative step), Float_Var_Compare '
    'tests it. MSC: WorkModule(0, value, 0x0F0003CF) writes, WorkModuleF(0, 0x0F0003CF) reads.',
    '- Lucario\'s MSC keeps his aura charges in it (1 + level + 16 x tumbles + 64 x a KO countdown: '
    'fighters/lucario/README.md): leave it alone in Lucario\'s and Mega Lucario\'s scripts. Any other fighter may use it '
    'freely: each player has his own.',
    '- On any other executable it reads 0 and a write does nothing (no crash). Lucario\'s MSC uses that to tell: it '
    'writes 2 and reads it back (since v1.2 his level starts at 1: 2 is 1 + level 1; v1 wrote 1, level 0).',
    'Needs Lucario\'s aura executable (cross_f.rpx with tools/lucario_cave.py\'s cave: GigaMac v24\'s executable plus '
    'it). The Hitbox Viewer doesn\'t simulate it (it only acts in game).',
    '',
]
_k = sum(1 for _l in EXAMPLES['New_Var'] if _l.startswith('// Example'))
EXAMPLES['New_Var'] = EXAMPLES['New_Var'] + [
    '',
    '// Example %d (PLAYER_KEEP, Lucario\'s aura executable): a counter kept through every KO. Each taunt adds 1 (VAR_0' % (
        _k + 1),
    '// holds -1: SUB_FLOAT_2 of it adds 1), up to 3',
    'FRAME(Frames=30)',
    'Float_Var_Compare(Variable=PLAYER_KEEP, Method=4, Value=3)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=-1, Variable=VAR_0)',
    '    SUB_FLOAT_2(Variable=PLAYER_KEEP, SourceVariable=VAR_0)',
    '}',
    '',
    '// Example %d (PLAYER_KEEP): an attack that grows with that counter (kept from earlier stocks), and spends it' % (
        _k + 2),
    'FRAME(Frames=12)',
    'Float_Var_Compare(Variable=PLAYER_KEEP, Method=3, Value=3)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=18, BKB=60, Size=8, Z=10),
    '    SET_FLOAT(Value=0, Variable=PLAYER_KEEP)',
    '}',
    'Else(Offset=0){',
    '    ' + _hitbox('Hitbox', Damage=9, Size=6, Z=10),
    '}',
    'WAIT(Frames=3)',
    'Remove_All_Hitboxes()',
    '',
    '// Example %d (PLAYER_KEEP): is the executable there? It reads 0 without it: write 1, read it back (VAR_1 = 1' % (
        _k + 3),
    '// with it). A fresh match starts at 0, so 0 can mean "nothing kept yet" as well: keep values 1 and up',
    'Float_Var_Compare(Variable=PLAYER_KEEP, Method=0, Value=0)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=1, Variable=PLAYER_KEEP)',
    '}',
    'SET_FLOAT(Value=0, Variable=VAR_1)',
    'Float_Var_Compare(Variable=PLAYER_KEEP, Method=5, Value=0)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=1, Variable=VAR_1)',
    '}',
]

# --- GigaMac v27: Hitbox_KB_Weight / Throw_KB_Weight (tools/gigamac_uspec_cave.py, over Lucario's 87ba777c) -------------
GROUP['Hitbox_KB_Weight'] = 'Hitboxes & hits'
GROUP['Throw_KB_Weight'] = 'Hitboxes & hits'
_KBW_VALUES = [
    '## The values',
    '- Weight is a fighter_param weight (Mario 100, Bowser 135, Little Mac 86, Jigglypuff 60). The game\'s knockback '
    'formula multiplies the damage part by 200 / (weight + 100) (1.0 at 100, 1.25 at 60, about 0.85 at 135); this '
    'command uses its Weight there instead of the target\'s.',
    '- Weight 100: "ignores weight" (the factor is exactly 1.0): Jigglypuff, Mario and Bowser are sent the same '
    'distance and get the same hitstun at the same percent. Any other value works as a "pretend weight" (60: every '
    'target flies as Jigglypuff does).',
    '- 0 (or less): cleared, the target\'s own weight again.',
    '- A variable (VAR_0, a New_Var, |NEG): its value when the command runs (not followed later; below 0: cleared).',
    '- Only the weight term changes. Damage (staleness, charge), the target\'s percent, KBG, BKB, set knockback '
    '(WBKB / FKB: the weight term is in that formula too, so it is equalised as well), the attacker\'s rage, crouch '
    'cancel, Metal Box, the launch rate and Hitbox_KB_Limit\'s limits all apply as before.',
    '- Hits the game never weighs stay as they are: the sleep, bury and stun elements (the formula leaves the weight '
    'out for them anyway).',
]
_KBW_SNAPSHOT = [
    '- How it is remembered: the command records the hitbox\'s (throw\'s) damage, angle, KBG, WBKB and BKB as they are '
    'when it runs. It applies while that place still holds a hitbox with those numbers. A new hitbox command with the '
    'same ID and other numbers ends it; one with the very same numbers (the same move used again) is weighed again. '
    'Give the command each time after the hitbox anyway: that is what the scripts below do.',
    '- 32 hitboxes / throws can carry a weight at once across the whole match (all fighters); a 33rd replaces the '
    'oldest. ID -1 takes one for every hitbox ID the object has used: prefer explicit IDs in moves that run often.',
]
HELP['Hitbox_KB_Weight'] = [
    '## How it works',
    'Makes a hitbox that is out (made earlier in the script by Hitbox / Special_Hitbox / Extended_Special_Hitbox / '
    'Collateral / Extra_... with the same ID) knock back every target as if it weighed Weight. Weight 100 = the hit '
    'ignores weight: light and heavy fighters take the same knockback. The hitbox itself is not changed (damage, '
    'angle, KBG / BKB, its effect and sound).',
    '',
    '## Parameters',
    '- ID: the hitbox\'s ID (0-9 on a fighter; Part doesn\'t matter). -1: every hitbox ID this object has used (an '
    'ID never used is left alone). An ID the object doesn\'t have: nothing.',
    '- Weight (float): the weight every target is treated as. 100 = ignore weight; 0 or less = clear.',
    '',
] + _KBW_VALUES + [
    '',
    '## When it ends',
    '- It belongs to that hitbox: the next hitbox command with the ID and other numbers starts without it; '
    'Remove_All_Hitboxes / Remove_Hitbox end it with the hitbox. Change_Hitbox_Damage changes the damage: give the '
    'command again after it. Change_Hitbox_Size keeps it.',
] + _KBW_SNAPSHOT + [
    '',
    '## Gotchas',
    '- Order: the hitbox command first, then Hitbox_KB_Weight (the same frame or later). Before its hitbox it marks '
    'the old one.',
    '- Works with Hitbox_KB_Limit and Hitbox_Hold on the same hitbox (any order after the hitbox).',
    '- Projectiles (articles) use it in their own scripts, on their own hitbox IDs.',
    '- Hits only: shield damage and shield push don\'t use weight anyway. Grabs aren\'t hitboxes: for a throw use '
    'Throw_KB_Weight.',
    '',
    NOT_VIEWER + ' (The calculator shows the hit with the target\'s own weight.)',
    'New command (GigaMac v27, tools/gigamac_uspec_cave.py, built on Lucario\'s executable 87ba777c). Without that '
    'cross_f.rpx a script that uses it won\'t load properly: ship the executable with any script that uses it.',
]
HELP['Throw_KB_Weight'] = [
    '## How it works',
    'Makes a throw knock back the thrown fighter as if it weighed Weight. Weight 100 = the throw ignores weight: '
    'Jigglypuff and Bowser fly the same distance from it. It works on the data Throw_Specifier set for that Kind '
    '(the one Throw_Applier then launches with), so it changes only the launch: who can be grabbed, the throw\'s animation and its timing are unchanged.',
    '',
    '## Parameters',
    '- Kind: the Throw_Specifier Kind it is for. 0: the throw (what Throw_Applier(Kind=0) launches); 1: the second '
    'data (the hit the game uses when the throw is broken / for bystanders). 0-7.',
    '- Weight (float): the weight the thrown fighter is treated as. 100 = ignore weight; 0 or less = clear.',
    '',
] + _KBW_VALUES + [
    '',
    '## When it ends',
    '- The next Throw_Specifier of that Kind with other numbers starts without it (the same numbers: kept).',
] + _KBW_SNAPSHOT + [
    '',
    '## Gotchas',
    '- Order: Throw_Specifier first, then Throw_KB_Weight, then Throw_Applier. After the Throw_Applier it\'s too late '
    'for that throw.',
    '- Fighters with a throw table of their own in MSC (a command grab\'s own status) use it the same way, as long as '
    'the throw\'s data comes from the ACMD\'s Throw_Specifier.',
    '',
    NOT_VIEWER,
    'New command (GigaMac v27, tools/gigamac_uspec_cave.py, built on Lucario\'s executable 87ba777c). Without that '
    'cross_f.rpx a script that uses it won\'t load properly: ship the executable with any script that uses it.',
]
_THROW = ('Throw_Specifier(Kind=0, Part=0, Damage=8, Angle=45, KBG=110, WBKB=0, BKB=45, Effect=0, Trip=0, '
          'HitlagMult=1, SDIMult=1, SFXLevel=2, SFXType=1, FacingRestriction=0, DisableHitlag=0, NoReaction=0, Type=8)')
EXAMPLES['Hitbox_KB_Weight'] = [
    '// Example 1: a jab finisher that ignores weight: Jigglypuff and Bowser are sent the same distance',
    'FRAME(Frames=6)',
    _hitbox('Hitbox', ID=0, Damage=5, Angle=361, KBG=110, BKB=50, Size=5, Y=8, Z=9),
    _hitbox('Hitbox', ID=1, Damage=5, Angle=361, KBG=110, BKB=50, Size=4, Y=8, Z=14),
    'Hitbox_KB_Weight(ID=0, Weight=100)',
    'Hitbox_KB_Weight(ID=1, Weight=100)',
    'WAIT(Frames=3)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 2: every hitbox of the move (ID -1) treats its targets as heavyweights (135: Bowser): light',
    '// fighters are sent as far as Bowser would be, so the move is a combo starter on everyone',
    'FRAME(Frames=4)',
    _hitbox('Special_Hitbox', ID=0, Damage=7, Angle=80, KBG=90, BKB=40, Size=5, Y=12, Z=6),
    _hitbox('Special_Hitbox', ID=1, Damage=7, Angle=80, KBG=90, BKB=40, Size=4, Y=18, Z=6),
    'Hitbox_KB_Weight(ID=-1, Weight=135)',
    'WAIT(Frames=4)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: a sweetspot that ignores weight while its sourspot keeps the game\'s weights; the weight',
    '// taken away again (0) for the late hit, which is a new hitbox with the same ID',
    'FRAME(Frames=10)',
    _hitbox('Hitbox', ID=0, Damage=14, Angle=45, KBG=95, BKB=40, Size=4, Y=6, Z=12),
    _hitbox('Hitbox', ID=1, Damage=9, Angle=60, KBG=95, BKB=30, Size=5, Y=6, Z=6),
    'Hitbox_KB_Weight(ID=0, Weight=100)',
    'FRAME(Frames=13)',
    _hitbox('Hitbox', ID=0, Damage=8, Angle=45, KBG=90, BKB=20, Size=4, Y=6, Z=12),
    'Hitbox_KB_Weight(ID=0, Weight=0)',
    'FRAME(Frames=16)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 4: the weight from a variable (VAR_3 = 100 here; set by the MSC when the move is charged, say)',
    'FRAME(Frames=8)',
    _hitbox('Hitbox', ID=2, Damage=12, Angle=361, KBG=100, BKB=30, Size=6, Z=10),
    'Hitbox_KB_Weight(ID=2, Weight=VAR_3)',
    'WAIT(Frames=2)',
    'Remove_All_Hitboxes()',
]
EXAMPLES['Throw_KB_Weight'] = [
    '// Example 1: a forward throw that ignores weight (the same launch on Jigglypuff and Bowser)',
    _THROW,
    'Throw_KB_Weight(Kind=0, Weight=100)',
    'FRAME(Frames=17)',
    'Throw_Applier(Kind=0, Bone=0x1A, TargetObjectVar=0x11000005, TargetHitGroupVar=0x11000006, '
    'TargetHitNoVar=0x11000007)',
    '',
    '// Example 2: a throw that sends everyone as a lightweight (60) and its break hit (Kind 1) as a heavy (135)',
    _THROW,
    'Throw_Specifier(Kind=1, Part=0, Damage=3, Angle=361, KBG=100, WBKB=0, BKB=60, Effect=0, Trip=0, HitlagMult=1, '
    'SDIMult=1, SFXLevel=0, SFXType=0, FacingRestriction=0, DisableHitlag=0, NoReaction=0, Type=8)',
    'Throw_KB_Weight(Kind=0, Weight=60)',
    'Throw_KB_Weight(Kind=1, Weight=135)',
    'FRAME(Frames=15)',
    'Throw_Applier(Kind=0, Bone=0x1A, TargetObjectVar=0x11000005, TargetHitGroupVar=0x11000006, '
    'TargetHitNoVar=0x11000007)',
]


# --- Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset (tools/got_hit_cave.py, over GigaMac v27's 7ff4603c) --------------------
for _n in ('Got_Hit_Check', 'Got_Hit_Get', 'Got_Hit_Reset'):
    GROUP[_n] = 'Hitboxes & hits'
_GOT_NEEDS = ('New command (tools/got_hit_cave.py, built on GigaMac v27\'s executable 7ff4603c: the package\'s '
              'cross_f.rpx, which still holds Giga Mac\'s and Lucario\'s caves). Without that cross_f.rpx a script that '
              'uses it won\'t load properly: ship the executable with any script that uses it.')
_GOT_KINDS = [
    '## Kinds: how it was hit (bits 1-128: add them)',
    '- 1 HURT: its body took a hit (the game\'s damage reaction ran: damage taken, armoured or not, any hit with knockback '
    'or damage). Every hit that gives 2 or 4 also gives 1.',
    '- 2 FLINCH: ... and it reacted: knockback, hitstun or a flinch (the game\'s reaction decision said "react").',
    '- 4 ARMOR: ... and it didn\'t react: super armour, heavy armour (Bowser\'s), Armor_Set / the armour MSC sets, or the '
    'fighter\'s own no-reaction. The damage is still taken.',
    '- 8 SHIELD: its shield (guard bubble) was hit: in GuardOn / Guard / GuardOff / GuardDamage (0x1B - 0x1E). Fighters only.',
    '- 16 INVINCIBLE: an attack connected while that part of it was invincible (Body_State_Set State 1, respawn invincibility, '
    'a move\'s invincible frames, the ledge\'s): the game shows the hit (the attacker has hit) but nothing is taken. Not 1.',
    '- 32 INTANGIBLE: a hitbox overlapped it while that part was intangible (Body_State_Set State 0, dodges, the ledge '
    'grab\'s, a move\'s intangible frames): the game itself records nothing then (the hit simply passes through); this '
    'command checks the overlap the game skipped. Set on EVERY frame of the overlap (the game keeps no "already hit" record '
    'for it). Not for a hitbox that can\'t hit this kind of hurtbox anyway (the game\'s own rules, teams included), nor '
    'for HitAllStates hitboxes (those meet intangible parts by the game\'s own rules: a real hit or not, the game decides).',
    '- 64 GRABBED: it was grabbed: it went into CapturePull (0x3F) or the first status of a command grab (Ganondorf\'s up / '
    'side special, Falcon\'s up special, Bowser\'s side special, DK\'s cargo throw, an inhale, Yoshi\'s egg lay, Diddy\'s side '
    'special, Nosferatu, the Beetle / Galaga / Nabbit, ...: the community status list). Not again for the grab\'s next '
    'statuses (CaptureWait, pummels, Thrown). Who grabbed it isn\'t known: slot 0, source 256.',
    '- 128 COUNTER: a shield shape that isn\'t the guard bubble was hit (it wasn\'t guarding): a counter\'s (Marth, Ike, '
    'Lucina, Roy, Shulk, Peach, Palutena, Corrin, Greninja, Little Mac ...), Link\'s / Toon Link\'s Hylian shield. Whether '
    'the counter then triggers is the move\'s own business.',
    '- 0 = 207: every real hit (1 2 4 8 64 128). INVINCIBLE and INTANGIBLE are "near misses": they count only when their '
    'bits are asked for.',
    '',
    '## Kinds: by what (bits 256-2048: add them to the above; none = any)',
    '- 256: a fighter\'s own hitbox (its body, its sword: not an article), and grabs.',
    '- 512: a projectile (a weapon article: a fireball, an arrow, a bomb), not reflected.',
    '- 1024: a reflected projectile (reflected at least once: who it counts as is the reflector).',
    '- 2048: anything else: items, stage hazards, enemies, an attack with no attacker.',
    '- E.g. 1 + 512 = 513: its body hit by a projectile. 2 + 256 = 258: knocked back by a fighter\'s own attack. 8 + 1536 = '
    '1544: its shield hit by a projectile, reflected or not.',
]
_GOT_WHEN = [
    '## When',
    '- 0: since this fighter\'s status (move) started, or since the last Got_Hit_Reset. The hits of the frame the status '
    'started in count as the new status\'s (a damage status sees the hit that put it there; a hit in the move\'s last frame '
    'shows in the next move). An article: since it was made (or the last Got_Hit_Reset).',
    '- 1: this frame: the hits the game registered since the script last ran. True on the first frame the script runs '
    'after the hit, i.e. after the hitlag (the damage, the knockback and the hitstun are applied once the hitlag is over); '
    'false again the frame after. A thread with Flags 1 (runs during hitlag) sees it on every hitlag frame.',
]
_GOT_FROM = [
    '## From: who hit it',
    '- 0: anyone.',
    '- 3-10: player slot 1-8 (Target-style: player 1 is 3).',
    '- 1, 2, 11, 12, 13: that Target\'s player slot (1 the nearest opponent, 2 the last fighter this one hit, 11 the last '
    'fighter that hit this one, 12 the fighter this attack hit, 13 the owner: an article\'s fighter). A Target that is '
    'nobody: False.',
    '- 14: no fighter: an item / stage hazard no fighter owns, or a grab (the grabber isn\'t known).',
    '- A projectile, an item or an article counts as its owner\'s (its owner\'s owner\'s: a Killer Eye\'s shot is the player '
    'who placed it); a reflected projectile as the reflector\'s. A projectile whose owner has gone: nobody (14).',
    '- Not available: "not a teammate" (teams aren\'t read), and the grabber of a grab.',
]
_GOT_GOTCHAS = [
    '## Gotchas',
    '- A hit that makes a fighter react (2) ends its move: the damage status\'s scripts run, not the move\'s. So a move '
    'can see 2 only through armour (it\'s 4 then), from a thread with Flags 1 in the same frame\'s hitlag, or from '
    'another object (its article, the attacker: Target 12). A move under armour, shielding, dodging or invincible goes on.',
    '- The check runs where it is in the script: to react on whichever frame it happens, check When=1 every frame '
    '(a Set_Loop of WAIT(Frames=1), or a thread), or When=0 later.',
    '- Intangible (32) repeats every frame of the overlap and doesn\'t mark the hitbox as having hit: the same attack can '
    'connect for real once the intangibility is over.',
    '- Invincible (16): the attacker\'s hitbox did "hit" (it won\'t hit again, Hit_Check on the attacker says 2), nothing '
    'was taken.',
    '- A hit is the game\'s: a hitbox that clanked, was absorbed or was shielded is not 1. Damage from a status (a pummel '
    'goes through the body: 1; poison floor, falling off: no hit).',
    '- Works for every fighter and article with a hurtbox (16 / 32 / 1 / 2 / 4); 8 / 128 and 64 are fighters\' only.',
    '- At most 48 objects are tracked at once (each gets an entry when first hit; an object set up again starts with none).',
    '- Hitbox Viewer: its Conditions tab lists Got_Hit_Check: Auto reads it as "not hit" (the viewer has no opponent), True / '
    'False force it.',
]
HELP['Got_Hit_Check'] = [
    '## How it works',
    'A condition, like Hit_Check from the other side: the True(...){ } block after it runs when the Target (this fighter or '
    'article by default) was hit in any of the ways in Kinds, by any of the sources in Kinds, by From; an Else(...){ } after '
    'it runs when it wasn\'t. It reads what the game itself did with the hit: the damage reaction, the armour, the shield, '
    'the invincibility, the grab.',
    '',
    '## Parameters',
    '- Target: whose hits (as the other commands\' Target; 13 = the owner, for an article\'s script). 0 = this object.',
    '- When: 0 since the move started, 1 this frame.',
    '- Kinds: how (1-128) + by what (256-2048); 0 = every real hit by anything.',
    '- From: who (0 anyone, 3-10 a slot, a Target code, 14 no fighter).',
    '',
] + _GOT_KINDS + [''] + _GOT_WHEN + [''] + _GOT_FROM + [''] + TARGETS + [
    '13: the owner: for an article (a projectile, a summon), the fighter that owns it (its owner\'s owner if an article '
    'made it); for a fighter, itself.',
    '',
] + _GOT_GOTCHAS + [
    '',
    'Confirmed by reading the game\'s code and testing it in an emulator with the game\'s own functions (tools/got_hit_cave_test.py); '
    'not yet tested in game. Read the addresses in docs/acmd-extra-commands.md "Got_Hit_Check".',
    _GOT_NEEDS,
]
HELP['Got_Hit_Get'] = [
    '## How it works',
    'Stores how the Target was hit in a float variable, as Got_Hit_Check\'s Kinds bits, plus one source bit for each kind '
    'of attacker seen: 1 body, 2 reacted, 4 armour, 8 shield, 16 invincible, 32 intangible, 64 grabbed, 128 counter; 256 '
    'a fighter, 512 a projectile, 1024 a reflected projectile, 2048 anything else. 0 = not hit. AttackerVariable gets the '
    'player slot (1-8) of the newest attacker (0: none, or no fighter: an item, a stage hazard, a grab).',
    '',
    '## Parameters',
    '- Target: whose hits (13 = the owner). When: 0 since the move started, 1 this frame.',
    '- Variable: float variable for the bits (always stored: 0 when not hit, or when the Target is nobody).',
    '- AttackerVariable: float variable for the newest attacker\'s slot; 0x0 (no variable) = don\'t store it.',
    '',
] + _GOT_WHEN + [''] + VARS + [
    '',
    '## Gotchas',
    '- The value is a sum of bits stored as a float: test it with Float_Var_Compare against exact values only when you '
    'know which bits can occur (a fighter\'s plain hit is 259 = 1 + 2 + 256). For "any body hit", Got_Hit_Check is simpler.',
    '- The newest attacker is the newest hit\'s, whatever its kind.',
    '- The rest as Got_Hit_Check (its help: the kinds, timing, gotchas).',
    _GOT_NEEDS,
]
HELP['Got_Hit_Reset'] = [
    '## How it works',
    'Forgets the hits the Target has had since its move started (Got_Hit_Check / Got_Hit_Get with When 0 are false / 0 '
    'again); this frame\'s (When 1) are kept. Use it between two parts of a move to check the later one on its own.',
    '',
    '## Parameters',
    '- Target: whose (0 this object; 13 the owner; any Target).',
    '',
    '- A fighter\'s hits are also forgotten when its status changes (except the ones of that very frame); an article\'s '
    'only by this command and by the article being made again.',
    _GOT_NEEDS,
]
EXAMPLES['Got_Hit_Check'] = [
    '// Example 1: a counter window: super armour from frame 5 to 25; the first frame a hit lands on the body',
    '// (through the armour: 4), the counterattack comes out and the window ends',
    'FRAME(Frames=5)',
    'Armor_Set(Target=0, Type=1, Threshold=0)',
    'Set_Loop(Iterations=20){',
    '    Got_Hit_Check(Target=0, When=1, Kinds=4, From=0)',
    '    True(Offset=0){',
    '        Armor_Set(Target=0, Type=0, Threshold=0)',
    '        Body_State_Set(Target=0, State=1, Frames=12)',
    '        ' + _hitbox('Hitbox', ID=0, Damage=14, Angle=40, KBG=95, BKB=60, Size=9, Y=9, Z=10),
    '        WAIT(Frames=4)',
    '        Remove_All_Hitboxes()',
    '    }',
    '    WAIT(Frames=1)',
    '    Goto(Offset=0)',
    '}',
    'Armor_Set(Target=0, Type=0, Threshold=0)',
    '',
    '// Example 2: a super armour charge that hits harder if something hit it while armoured',
    'FRAME(Frames=3)',
    'Armor_Set(Target=0, Type=1, Threshold=0)',
    'FRAME(Frames=18)',
    'Armor_Set(Target=0, Type=0, Threshold=0)',
    'Got_Hit_Check(Target=0, When=0, Kinds=4, From=0)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=20, Angle=45, KBG=100, BKB=60, Size=8, Y=8, Z=11),
    '}',
    'Else(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=13, Angle=45, KBG=95, BKB=45, Size=7, Y=8, Z=11),
    '}',
    'WAIT(Frames=3)',
    'Remove_All_Hitboxes()',
    '',
    '// Example 3: a trade: this attack hit someone (Hit_Check 2) AND that same fighter (From 12) hit us back',
    'FRAME(Frames=12)',
    'Hit_Check(Target=0, When=0, Kinds=2)',
    'True(Offset=0){',
    '    Got_Hit_Check(Target=0, When=0, Kinds=1, From=12)',
    '    True(Offset=0){',
    '        Hitstop_Set(Target=12, Frames=12, Shake=1)',
    '    }',
    '}',
    '',
    '// Example 4: in an article\'s (a turret\'s) script: it explodes the frame its owner is hit by anything',
    '// but a grab (13 = its owner)',
    'Set_Loop(Iterations=600){',
    '    Got_Hit_Check(Target=13, When=1, Kinds=1, From=0)',
    '    True(Offset=0){',
    '        ' + _hitbox('Hitbox', ID=0, Damage=10, Angle=361, KBG=80, BKB=50, Size=12, Y=4, Z=0),
    '        WAIT(Frames=3)',
    '        Remove_All_Hitboxes()',
    '    }',
    '    WAIT(Frames=1)',
    '    Goto(Offset=0)',
    '}',
    '',
    '// Example 5: a dodge counter (in the spot dodge\'s script, intangible from frame 3 to 17): an attack passing',
    '// through it slows the game down ("witch time") for 90 frames',
    'FRAME(Frames=3)',
    'Set_Loop(Iterations=15){',
    '    Got_Hit_Check(Target=0, When=1, Kinds=32, From=0)',
    '    True(Offset=0){',
    '        Time_Scale(Rate=0.5, Frames=90)',
    '    }',
    '    WAIT(Frames=1)',
    '    Goto(Offset=0)',
    '}',
    '',
    '// Example 6: respawn invincibility: an attack that bounced off it (16) makes the respawned fighter flash',
    '// back with a hitbox of its own (in its Wait script, say)',
    'Got_Hit_Check(Target=0, When=1, Kinds=16, From=0)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=3, Angle=361, KBG=50, BKB=60, Size=10, Y=8, Z=0),
    '    WAIT(Frames=2)',
    '    Remove_All_Hitboxes()',
    '}',
    '',
    '// Example 7: only a projectile on its shield (8 + 512 + 1024), from player 2 (From 4): a perfect-shield',
    '// style reflect window opens (a variable the MSC reads)',
    'Got_Hit_Check(Target=0, When=1, Kinds=1544, From=4)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=1, Variable=VAR_0)',
    '}',
]
EXAMPLES['Got_Hit_Get'] = [
    '// Example 1: how this fighter was hit during the move (VAR_0) and by which player (VAR_1)',
    'FRAME(Frames=20)',
    'Got_Hit_Get(Target=0, When=0, Variable=VAR_0, AttackerVariable=VAR_1)',
    '// VAR_0 = 261 (1 + 4 + 256): a fighter\'s hit through the armour',
    'Float_Var_Compare(Variable=VAR_0, Method=0, Value=261)',
    'True(Offset=0){',
    '    Hitstop_Set(Target=0, Frames=6, Shake=1)',
    '}',
    '',
    '// Example 2: this frame\'s hits on the fighter this attack hit (Target 12), no attacker stored',
    'Got_Hit_Get(Target=12, When=1, Variable=VAR_2, AttackerVariable=0x0)',
]
EXAMPLES['Got_Hit_Reset'] = [
    '// Example: two armoured hits in one move, each checked on its own',
    'FRAME(Frames=4)',
    'Armor_Set(Target=0, Type=1, Threshold=0)',
    'FRAME(Frames=14)',
    'Got_Hit_Check(Target=0, When=0, Kinds=4, From=0)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=9, Size=7, Z=9),
    '    WAIT(Frames=2)',
    '    Remove_All_Hitboxes()',
    '}',
    'Got_Hit_Reset(Target=0)',
    'FRAME(Frames=30)',
    'Got_Hit_Check(Target=0, When=0, Kinds=4, From=0)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=12, Size=8, Z=10),
    '    WAIT(Frames=2)',
    '    Remove_All_Hitboxes()',
    '}',
    'Armor_Set(Target=0, Type=0, Threshold=0)',
]
# --- motion_trail v1: Motion_Get's new targets, Trail_Start / Trail_Stop (tools/motion_trail_cave.py, over got_hit's be400445)
_MT_NEEDS = ('Needs motion_trail v1\'s cross_f.rpx (tools/motion_trail_cave.py, built on got_hit\'s executable be400445, '
             'which holds Giga Mac\'s, Lucario\'s and Got_Hit\'s caves). Without it a script that uses this command won\'t '
             'load properly: ship the executable with any script that uses it.')
_MT_UNTESTED = ('Not seen in game yet: tested in an emulator on the executable\'s own code (the game\'s Sword_Glow / '
                'Terminate_Sword_Glow handlers, the EffectModule and the trail manager, the thread runner, the MotionModule '
                'wrappers). Untested under rollback (online netplay): the trails are only drawn (no gameplay state), and a '
                'trail that a restored state removes or brings back is left alone (dropped from the list, never ended by '
                'mistake).')
for _n in ('Trail_Start', 'Trail_Stop'):
    GROUP[_n] = 'Effects'
HELP['Motion_Get'] = [
    '## How it works',
    'Stores what the target\'s animation is doing in a float variable:',
    '- What 0: the motion (animation) kind playing (MotionModule(7)): the animation ID, its index in the '
    'fighter\'s motion.mtable (View > Show Animation IDs: 0x5F AttackS4, ...). Numbers are per fighter (an article: '
    'its own motion list).',
    '- What 1: its current frame.',
    '- What 2: its rate (speed; 1 = normal).',
    '- What 3 or more: nothing is written.',
    '',
] + TARGETS + [
    '- 13 (new in motion_trail v1): the owner. From an article\'s script: the fighter that owns it (a projectile '
    'Mario threw: Mario; still Mario after Fox reflects it: the original owner, not the reflector); from a nested '
    'article (an article an article made): its parent article. From a fighter\'s script: the fighter itself. Not the '
    'same as Got_Hit_Check\'s 13 (there always the fighter at the top, its owner\'s owner for a nested article).',
    '- 100 + N (new): this object\'s article N (N is its id in the fighter\'s article list: 104 = article 4). With '
    'several of them out (two fireballs), the newest one. From an article\'s script: that article\'s own articles.',
    '- 200 + N (new): the owner\'s (13\'s) article N. From an article: a sibling (Platinum\'s script reading another '
    'of Giga Mac\'s articles); from a fighter: the same as 100 + N.',
    '- A 13 / 100+ / 200+ target that isn\'t there (no such article out, it was removed, no owner) or has no '
    'animation (an article with no motion module): the variable gets 0. Note that a real frame or kind can be 0 as '
    'well: test the kind (What 0) against the one expected, or keep the article\'s own flag, when "not there" '
    'matters. Targets 0-12 are unchanged (a missing one there writes nothing, as before).',
    '',
] + VARS + [
    '',
    '## Tracking a frame in a thread',
    '- In a Thread_Start block it reads from the thread\'s object (the fighter or article whose script started it), '
    'as the script itself would: Target 0 is that object, 13 its owner, 104 its article 4.',
    '- The value is the live one each time it runs: a thread that reads it every frame (WAIT(Frames=1) in a loop) '
    'follows the frame as it advances, and after a motion change it reads the new motion\'s kind and frame from the '
    'frame it changed. The thread goes on after the script that started it has ended (another move, the same '
    'object), and keeps reading the object\'s current animation.',
    '- Hitlag: a thread with Flags 0 doesn\'t run during hitlag (no reads then: it goes on after it); Flags 1 runs '
    'through it and reads the frame the animation is held on (it doesn\'t advance in hitlag).',
    '',
    '## What changed in motion_trail v1',
    '- New targets 13, 100 + N and 200 + N (above): an article\'s animation from its fighter (Giga Mac reading '
    'Platinum\'s frame), the fighter\'s from its article (an article timing itself to its owner\'s move), a sibling '
    'article\'s from another.',
    '- Usable in threads (Thread_Start) to track a frame over time (Example 4).',
    '- The Hitbox Viewer simulates it (v1.7.43; before, it didn\'t).',
    '- Targets 0-12 behave exactly as before (the same code).',
    '',
    'Hitbox Viewer (v1.7.43): simulated for Target 0, in the script and in threads alike: What 0 the shown script\'s '
    'animation ID (from the fighter\'s motion.mtable; with none, the variable is "read from the game"), What 1 the '
    'frame the viewer draws the animation at that game frame, What 2 its rate (Set_Frame_Duration / '
    'Frame_Speed_Multiplier / the rate variable). The conditions after it decide by it (Auto). Other targets (other '
    'fighters, articles, the owner) aren\'t in the viewer: they read 0.',
    'Needs the patched cross_f.rpx (tools/acmd_ext_cave.py, part of the standard build) for Targets 0-12; Targets 13 / '
    '100+ / 200+ need motion_trail v1\'s (tools/motion_trail_cave.py, over got_hit\'s be400445). On an older executable '
    'those targets write nothing.',
]
EXAMPLES['Motion_Get'] = EXAMPLES['Motion_Get'] + [
    '',
    '// Example 4 (motion_trail v1): track this fighter\'s frame in a thread: every frame VAR_3 = the frame; from frame',
    '// 24 of the animation on, the thread puts out a hitbox once and ends. Flags 1: it reads (the held frame) in hitlag too',
    'Thread_Start(Offset=0, ID=1, Flags=1){',
    '    Set_Loop(Iterations=60){',
    '        Motion_Get(Target=0, What=1, Variable=VAR_3)',
    '        Float_Var_Compare(Variable=VAR_3, Method=3, Value=24)',
    '        True(Offset=0){',
    '            ' + _hitbox('Hitbox', ID=1, Damage=6, Size=6, Z=8),
    '            WAIT(Frames=2)',
    '            Remove_Hitbox(ID=1)',
    '            Thread_Stop(ID=1)',
    '        }',
    '        WAIT(Frames=1)',
    '        Goto(Offset=0)',
    '    }',
    '}',
    '',
    '// Example 5 (motion_trail v1, Giga Mac): the frame of Platinum (his article 4: 104), the newest one out; 0 when',
    '// none is out. Past its frame 30: his punch comes out',
    'Motion_Get(Target=104, What=1, Variable=VAR_4)',
    'Float_Var_Compare(Variable=VAR_4, Method=5, Value=30)',
    'True(Offset=0){',
    '    ' + _hitbox('Hitbox', ID=0, Damage=14, Size=8, Z=12),
    '}',
    '',
    '// Example 6 (motion_trail v1, an article\'s script, e.g. Platinum\'s): its owner\'s (13) motion and frame: only while',
    '// Giga Mac plays motion 0x5F (his animation ID) and is past its frame 10, the article\'s hitbox comes out',
    'Motion_Get(Target=13, What=0, Variable=VAR_5)',
    'Float_Var_Compare(Variable=VAR_5, Method=0, Value=0x5F)',
    'True(Offset=0){',
    '    Motion_Get(Target=13, What=1, Variable=VAR_6)',
    '    Float_Var_Compare(Variable=VAR_6, Method=5, Value=10)',
    '    True(Offset=0){',
    '        ' + _hitbox('Hitbox', ID=0, Damage=8, Size=9, Z=0),
    '    }',
    '}',
]
_TRAIL = ('Trail_Start(ID=1, Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, '
          'Y2=14, Z2=0, Terminate=0, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, '
          'TrailMode=0, Axis=0, Unused=0, BlendMode=0xB, Shader=1)')
HELP['Trail_Start'] = [
    '## How it works',
    'Turns on a sword trail that stays up: across moves, status changes, motion changes and hitlag, until '
    'Trail_Stop with the same ID turns it off. It is Sword_Glow\'s trail (the same parameters, the same names, the '
    'same look: textures, blur length, the two bone points, the Graphic flare, blend mode, shader) with an ID in '
    'front. Works on a fighter or on an article (from its own scripts).',
    '- ID: any number of yours, per object: the fighter\'s IDs and each article\'s are separate. Trail_Start with an '
    'ID this object already has up replaces it (the old one ends at once; no stacking). Several IDs can be up at '
    'once (two trails: one per sword).',
    '- The other parameters: as Sword_Glow\'s (its help and Example; the trail textures: v1.7.31\'s names).',
    '- Terminate: ignored (always 0): the move\'s end must not end it.',
    '',
    '## What leaves it up',
    '- The move\'s end (a status change: the game ends the move\'s trails made with Terminate=1), a motion change, '
    'Terminate_Sword_Glow, Effect_Loop\'s stop, the other scripts\' Sword_Glows (a move\'s own trail can be up next '
    'to it). Hitlag slows it as it slows the move\'s trails.',
    '',
    '## What ends it',
    '- Trail_Stop(ID, FadeTime): by its ID, fading out over FadeTime frames (-1: every one of this object\'s).',
    '- By itself: the fighter\'s KO (it is gone when the fighter is in its KO / respawn statuses), the object\'s '
    'set-up (a respawn; an article\'s next use: a projectile fired again starts with no trail), the article\'s '
    'removal (it disappears, ends, is put away), and anything that ends all of the object\'s effects at once (the '
    'game\'s "end every effect" of the object).',
    '',
    '## Gotchas',
    '- Up to 16 persistent trails at once, across all fighters and articles. A Trail_Start with all 16 up does '
    'nothing (no trail, nothing else happens).',
    '- Effect_Loop Mode 2 (exe_v46z_ui12 and later) is unchanged: while it holds a trail on this object, no other '
    'trail of the object starts, Trail_Start\'s included (nothing happens). Don\'t give Trail_Start inside an '
    'Effect_Loop block: the loop would start it again each cycle (each one replacing the last). Mode 2 doesn\'t hold '
    'a persistent trail (Effect_Loop\'s Mode 0 doesn\'t end it).',
    '- The Graphic flare is made with the trail: it should stay up and end with it (not confirmed in game).',
    '- Trail_Start in a script that runs again (a move used twice) replaces its own trail (same ID): fine. To keep '
    'two up, give them different IDs.',
    '- A trail is put up only while the script runs it (not on the frames a fast-forward skips): as Sword_Glow.',
    '- ' + _MT_UNTESTED,
    '',
    'Hitbox Viewer (v1.7.43): simulated, like Effect_Loop\'s held trail: the trail is drawn from Trail_Start on and stays '
    'up for the rest of the script (Terminate_Sword_Glow and the other trails leave it); Trail_Stop fades it over '
    'FadeTime; the same ID replaces it. A move\'s end, a KO or another move aren\'t in the viewer.',
    _MT_NEEDS,
]
HELP['Trail_Stop'] = [
    '## How it works',
    'Turns off a persistent trail Trail_Start turned on, by its ID, from any script of the same object (another move, '
    'a thread, the same move later).',
    '- ID: the ID given to Trail_Start. -1: every persistent trail of this object (the fighter\'s own; an article\'s '
    'own, from its script).',
    '- FadeTime: frames it fades out over (as Terminate_Sword_Glow\'s), then it is gone. 0: gone at once.',
    '- An ID that isn\'t up: nothing. A trail already fading: left to fade (a second Trail_Stop changes nothing).',
    '- Only this object\'s: a fighter\'s Trail_Stop doesn\'t end its article\'s trails (give it in the article\'s '
    'script), nor another fighter\'s with the same ID.',
    '',
    _MT_UNTESTED,
    '',
    'Hitbox Viewer (v1.7.43): simulated: the trail fades over FadeTime from that frame.',
    _MT_NEEDS,
]
EXAMPLES['Trail_Start'] = [
    '// Example 1: a buff: this move (e.g. the down special\'s game script) turns on a cyan trail on the sword (ID 1),',
    '// which stays through every move after it; another move turns it off (Trail_Stop, Example 1). Texture 272 / 273',
    '// with the additive blend: a cyan-white glow (v1.7.31\'s trail textures)',
    'FRAME(Frames=12)',
    _TRAIL,
    '',
    '// Example 2: an article\'s own trail (in the article\'s game script, e.g. a sword it throws: bone 0 its root),',
    '// up while it flies; it ends with the article (removed, or fired again)',
    'Trail_Start(ID=1, Texture1=272, Texture2=273, BlurLength=6, Bone1=0x0, X1=0, Y1=0, Z1=-4, Bone2=0x0, X2=0, Y2=0, '
    'Z2=4, Terminate=0, Graphic=0x0, Bone3=0x0, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, Axis=0, '
    'Unused=0, BlendMode=0xB, Shader=1)',
    '',
    '// Example 3: a second trail next to the first (ID 2): both up at once, each turned off by its own ID',
    _TRAIL.replace('ID=1,', 'ID=2,').replace('Bone1=0x19', 'Bone1=0x14').replace('Bone2=0x19', 'Bone2=0x14')
    .replace('Bone3=0x19', 'Bone3=0x14'),
]
EXAMPLES['Trail_Stop'] = [
    '// Example 1: the buff ends: another move\'s game script (e.g. the up special\'s) turns off trail 1 of',
    '// Trail_Start\'s Example 1, fading over 8 frames',
    'Trail_Stop(ID=1, FadeTime=8)',
    '',
    '// Example 2: every persistent trail of this fighter, gone at once',
    'Trail_Stop(ID=-1, FadeTime=0)',
    '',
    '// Example 3 (with Motion_Get, motion_trail v1): a thread follows the frame of this fighter\'s article 4 (104)',
    '// and turns trail 1 off (fading over 5 frames) once that article is past its frame 20',
    _TRAIL,
    'Thread_Start(Offset=0, ID=3, Flags=1){',
    '    Set_Loop(Iterations=120){',
    '        Motion_Get(Target=104, What=1, Variable=VAR_7)',
    '        Float_Var_Compare(Variable=VAR_7, Method=5, Value=20)',
    '        True(Offset=0){',
    '            Trail_Stop(ID=1, FadeTime=5)',
    '            Thread_Stop(ID=3)',
    '        }',
    '        WAIT(Frames=1)',
    '        Goto(Offset=0)',
    '    }',
    '}',
]

# --- trail_guard v1 (tools/trail_guard_cave.py, exe_chain.py step trail_guard): trails capped, a failed draw skipped ----
# No new command: Trail_Start / Trail_Stop and the vanilla Sword_Glow / Sword_Glow2 behave differently on that executable.
_TG = [
    '## Changed in trail_guard v1 (Sm4shCommand v1.7.46; the trail_guard executable, tools/trail_guard_cave.py)',
    '- At most 12 trails per object (a fighter, an article) at once: Trail_Start\'s, Sword_Glow\'s and Sword_Glow2\'s '
    'together, and 48 in the whole match. A trail over the cap first ends that object\'s oldest one (at once, no '
    'fade; over 48: the oldest of all); a persistent trail (Trail_Start) only goes when the object has no other trail '
    'to end. Before, nothing limited them: a script making a new trail every frame piled them up until the game '
    'crashed.',
    '- A trail the game has no room to draw on a frame is left out of that frame (hidden) and drawn again on the next. '
    'Before, the game wrote the trail through the missing buffer and crashed (Cemu: "writing guest 0", lr 0x032F8280 or '
    'near it; both netplay PCs at the same frame).',
    '- Unchanged: the same ID again replaces (one trail; the old one is freed 5 frames later), Trail_Stop, the 16 '
    'persistent trails in all.',
    '- Don\'t make trails in a loop: each Sword_Glow (and each Trail_Start with a new ID) starts a new trail, and a '
    'Thread_Start block keeps running after the move, until Thread_Stop or the fighter\'s set-up. A thread with '
    'Set_Loop(Iterations=-1) giving four Sword_Glows a frame (a Corrin mod\'s up tilt) made 240 trails a second '
    'from the first up tilt on, whenever its flag was on. For a glow that stays up across moves, give Trail_Start once '
    '(Example 4); for one that lasts one move, Sword_Glow once with Terminate=1.',
    'Needs the executable with trail_guard (tools/exe_chain.py\'s chain, step trail_guard); on an older one the cap '
    'and the skip are not there.',
    '',
]
HELP['Trail_Start'][HELP['Trail_Start'].index('## Gotchas'):HELP['Trail_Start'].index('## Gotchas')] = _TG
HELP['Trail_Stop'][HELP['Trail_Stop'].index(_MT_UNTESTED):HELP['Trail_Stop'].index(_MT_UNTESTED)] = [
    '## Changed in trail_guard v1 (Sm4shCommand v1.7.46)',
    '- Trail_Stop itself is unchanged. A persistent trail can now also end by itself when its object has 12 trails up '
    'and every other one is persistent too (Trail_Start\'s help); Trail_Stop on it then does nothing. Example 4: the '
    'overdrive\'s four trails turned off together wherever the overdrive ends.',
    '',
]
_OD = [(1, 6), (2, 0xA), (3, 0x19), (4, 0x18)]
EXAMPLES['Trail_Start'] += [
    '',
    '// Example 4 (trail_guard v1): Corrin\'s overdrive glow on four bones, given once where the overdrive starts',
    '// (the pummel\'s game script), not from a thread that makes Sword_Glows every frame: the four trails stay up',
    '// through every move until the Trail_Stops (Trail_Stop\'s Example 4). The loop it replaces (effect.bin AttackHi3:',
    '// Thread_Start(ID=9) { Set_Loop(Iterations=-1) { IS_FLAG(0x200000B6) { 4 x Sword_Glow(Terminate=1) } WAIT(1) } })',
    '// made four new trails a frame for as long as the flag was on and crashed the game; trail_guard caps it at 12',
    'ON_FLAG(Variable=0x200000B6)',
] + [
    'Trail_Start(ID=%d, Texture1=272, Texture2=273, BlurLength=20, Bone1=0x%X, X1=0, Y1=0.1, Z1=0, Bone2=0x%X, X2=0, '
    'Y2=1, Z2=0, Terminate=0, Graphic=0x10000C7, Bone3=0x%X, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=0.25, '
    'TrailMode=0, Axis=0, Unused=0, BlendMode=0xB, Shader=1)' % (i, b, b, b) for i, b in _OD
]
EXAMPLES['Trail_Stop'] += [
    '',
    '// Example 4 (trail_guard v1): the overdrive ends (Dragon Lunge\'s kick, the down special, the landing): its flag',
    '// off and its four trails (Trail_Start\'s Example 4) faded out over 8 frames, together',
    'OFF_FLAG(Variable=0x200000B6)',
] + ['Trail_Stop(ID=%d, FadeTime=8)' % i for i, _b in _OD]
VANILLA_HELP['Sword_Glow'] = VANILLA_HELP['Sword_Glow'] + [
    '',
    '## Changed in trail_guard v1 (Sm4shCommand v1.7.46; the trail_guard executable)',
    'Every Sword_Glow starts a new trail (one with Terminate=1 lasts until the move\'s effects end, at the next status '
    'change that ends them, or Terminate_Sword_Glow). trail_guard caps them: 12 per object (with Trail_Start\'s and '
    'Sword_Glow2\'s), 48 in all; a new one over the cap ends the object\'s oldest at once. A trail with no room to '
    'draw on a frame is skipped for that frame (before: the game crashed). Give a trail once per move, not every frame '
    'from a looping thread (the thread outlives the move): the last example.',
]
VANILLA_HELP['Sword_Glow2'] = VANILLA_HELP['Sword_Glow2'] + [
    '',
    '## Changed in trail_guard v1 (Sm4shCommand v1.7.46)',
    'As Sword_Glow (its help): 12 trails per object, 48 in all, the oldest ended first; a trail with no room to draw '
    'is skipped for the frame.',
]
VANILLA_EXAMPLES['Sword_Glow'] = VANILLA_EXAMPLES['Sword_Glow'] + [
    '',
    '// trail_guard v1: a glow for the whole move, given once (Terminate=1: it ends with the move). Not a thread',
    '// with Set_Loop(Iterations=-1) giving it every frame: that starts a new trail each frame and keeps going after',
    '// the move (the trail_guard executable keeps only the newest 12; an older one crashed)',
    'Sword_Glow(Texture1=272, Texture2=273, BlurLength=20, Bone1=0x6, X1=0, Y1=0.1, Z1=0, Bone2=0x6, X2=0, Y2=1, Z2=0, '
    'Terminate=1, Graphic=0x10000C7, Bone3=0x6, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=0.25, TrailMode=0, Axis=0, '
    'Unused=0, BlendMode=0xB, Shader=1)',
]

# --- power_mul v1 (tools/power_mul_cave.py, built on Incineroar v2's bb57c70e): the attack-power multipliers ----------
# No command changed: SET_FLOAT / Float_Var_Compare (and MSC's WorkModule) take the new IDs 0x0F0003F8 - 0x0F0003FC.
_ov = GROUP_HELP[NEW_GROUP]
_ov[_ov.index('## More'):_ov.index('## More')] = [
    '## Power multipliers (power_mul executable)',
    'POWER_MUL, POWER_MUL_STATUS, POWER_MUL_5TH (0x0F0003F8 - 3FA) multiply the damage of every hitbox of the fighter '
    '/ article whose script writes them, REACTION_MUL / REACTION_MUL_3RD (3FB / 3FC) its knockback: Ultimate\'s '
    'AttackModule::set_power_mul family. SET_FLOAT and Float_Var_Compare are unchanged: they take these IDs. See '
    'New_Var\'s help (group "Variables").',
    '',
]
_PM_HELP = [
    '## Attack power multipliers: POWER_MUL, POWER_MUL_STATUS, POWER_MUL_5TH, REACTION_MUL, REACTION_MUL_3RD (new '
    'variables, the power_mul executable)',
    'Five variables multiply what the hitboxes of the object that writes them do (a fighter\'s own hitboxes, or an '
    'article\'s from the article\'s own script). They are the game\'s own attack multipliers (Smash 4\'s AttackModule '
    'has all of Ultimate\'s), so every hitbox, the Extra ones too, is scaled where the game figures its damage, before '
    'the staling; 1 is normal; write 1 to take one off. Floats: SET_FLOAT writes one, Float_Var_Compare tests it; MSC: '
    'WorkModule(0, value, 0x0F0003F8) writes, WorkModuleF(0, 0x0F0003F8) reads.',
    '- POWER_MUL (0x0F0003F8): damage x value; the knockback grows with it (a 10% hitbox at x1.5 knocks back as a 15% '
    'one would). Kept until written again or the object is set up again: a KO (the respawn), a projectile\'s next shot. '
    'Ultimate\'s set_power_mul. (The game sets it on some projectiles from their params: writing it there replaces it.)',
    '- POWER_MUL_STATUS (0x0F0003F9): the same, but back to 1 at this fighter\'s next status change (every new status, '
    'the same kind again too), as Ultimate\'s set_power_mul_status. Write it once the status has started (in its '
    'ACMD, or its MSC loop). An article has no status change of the fighter\'s kind: it keeps it until its next shot.',
    '- POWER_MUL_5TH (0x0F0003FA): damage x value, but the knockback is figured from the damage WITHOUT it (the game '
    'reads its damage twice, once for the hit and once for the knockback formula, and skips this one there): '
    'Ultimate\'s set_power_mul_5th, Incineroar\'s Revenge. Kept until written again or the KO.',
    '- REACTION_MUL (0x0F0003FB): knockback x value, for every hitbox but set-knockback (fixed) ones; the game\'s own '
    'reaction multiplier (MSC AttackModule(0x272E, value) sets the same one). Kept until written again or the KO.',
    '- REACTION_MUL_3RD (0x0F0003FC): knockback x value, for every hitbox, set-knockback ones too: Ultimate\'s '
    'set_reaction_mul_3rd (Revenge\'s). Kept until written again or the KO.',
    '- They multiply together (POWER_MUL 1.5 and POWER_MUL_STATUS 2: x3), and with the game\'s own (a charged smash, '
    'items). Values below 0 (or not a number) store 0, above 1000 store 1000. Reading one gives its value (1 '
    'unwritten).',
    '- Throws: a throw (Throw_Specifier\'s hit on the thrown fighter) takes POWER_MUL_STATUS x POWER_MUL_5TH on its '
    'damage (the knockback figured without the 5th, as for hitboxes) and REACTION_MUL / REACTION_MUL_3RD on its '
    'knockback (the game\'s own path); POWER_MUL is left off throws (the game sets it on some objects itself, so a '
    'throw stays as it was unless a script writes the status / 5th ones). Before this executable a throw took none of '
    'them. Write POWER_MUL_STATUS in the throw\'s own script (the throw is a status of its own).',
    '- Not scaled: the grab, stage hazards. A projectile does not take its fighter\'s values: write them in the '
    'projectile\'s own script. Shield damage is not checked here (not tested in game).',
    '- On any other executable they read 0 and a write does nothing (no crash): read one after writing 1 to tell. The '
    'Hitbox Viewer doesn\'t simulate them (they only act in game). Needs the power_mul executable (cross_f.rpx with '
    'tools/power_mul_cave.py, Incineroar v3\'s and later).',
    '',
]
HELP['New_Var'][-2:-2] = _PM_HELP
_k = sum(1 for _l in EXAMPLES['New_Var'] if _l.startswith('// Example'))
EXAMPLES['New_Var'] = EXAMPLES['New_Var'] + [
    '',
    '// Example %d (POWER_MUL, power_mul executable): a power-up taunt: from here on every attack deals x1.25 (and' % (
        _k + 1),
    '// knocks back as the bigger damage would) until this fighter is KO\'d',
    'FRAME(Frames=30)',
    'SET_FLOAT(Value=1.25, Variable=POWER_MUL)',
    '',
    '// Example %d (POWER_MUL_STATUS): this move only: a sweetspot window that hits x1.5 harder; the next status' % (
        _k + 2),
    '// (anything after this move) is back to normal by itself',
    'FRAME(Frames=10)',
    'SET_FLOAT(Value=1.5, Variable=POWER_MUL_STATUS)',
    _hitbox('Hitbox', Damage=12, BKB=40, Size=6, Z=10),
    'WAIT(Frames=3)',
    'Remove_All_Hitboxes()',
    '',
    '// Example %d (POWER_MUL_5TH and REACTION_MUL_3RD, as Incineroar\'s Revenge): x2 damage, the knockback only x1.15' % (
        _k + 3),
    'SET_FLOAT(Value=2, Variable=POWER_MUL_5TH)',
    'SET_FLOAT(Value=1.15, Variable=REACTION_MUL_3RD)',
    '',
    '// Example %d: is a boost up? (VAR_2 = 1 while POWER_MUL_5TH is over 1), and taking it off again' % (_k + 4),
    'SET_FLOAT(Value=0, Variable=VAR_2)',
    'Float_Var_Compare(Variable=POWER_MUL_5TH, Method=5, Value=1)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=1, Variable=VAR_2)',
    '    SET_FLOAT(Value=1, Variable=POWER_MUL_5TH)',
    '    SET_FLOAT(Value=1, Variable=REACTION_MUL_3RD)',
    '}',
    '',
    '// Example %d (REACTION_MUL): a heavy-hit stance: x1.3 knockback on every hitbox but set-knockback ones,' % (_k + 5),
    '// kept until written again (here at the end of the move)',
    'SET_FLOAT(Value=1.3, Variable=REACTION_MUL)',
    'FRAME(Frames=40)',
    'SET_FLOAT(Value=1, Variable=REACTION_MUL)',
    '',
    '// Example %d (POWER_MUL_STATUS on a throw): this throw deals x1.5 (8 -> 12) and knocks back as 12 would; the' % (
        _k + 6),
    '// next status is back to normal by itself',
    'SET_FLOAT(Value=1.5, Variable=POWER_MUL_STATUS)',
    _THROW,
    'FRAME(Frames=17)',
    'Throw_Applier(Kind=0, Bone=0x1A, TargetObjectVar=0x11000005, TargetHitGroupVar=0x11000006, '
    'TargetHitNoVar=0x11000007)',
]


# --- acmd_vars v1 (Sm4shCommand v1.7.45, tools/acmd_vars_cave.py): variables in the number fields of the effect,
# speed, motion-rate, position / rotation and the mod's own commands. Each covered command's help gains a
# "## Variables" section (its fields, its flags, how |FOLLOW acts on it) and its examples one or more showing it; the
# vanilla ones through VANILLA_HELP / VANILLA_EXAMPLES (after the game's own example), the mod's own through HELP /
# EXAMPLES. The list of commands and fields is acmd_vars_cave.py's (one source for the executable, the test and this).
def _acmd_vars():
    import json as _json
    import os as _os
    import re as _re
    import struct as _struct
    import acmd_vars_cave as _AV

    here = _os.path.dirname(_os.path.abspath(__file__))
    info = _json.load(open(_os.path.join(here, 'acmd_info.json')))['commands']
    labels = _json.load(open(_os.path.join(here, 'Sm4shCommand', 'param_labels.json')))
    game = _json.load(open(_os.path.join(here, 'Sm4shCommand', 'vanilla_examples.json')))
    cmds = _AV.commands()
    fmt = {}
    for name, crc, syn, _k, _m, van in cmds:
        e = info.get('%08X' % crc) if van else labels.get('%08X' % crc)
        fmt[name] = list(e['format'] if van else e['_format'])

    needs = ('Needs the cross_f.rpx with acmd_vars (the acmd_vars v1 package\'s, or one built on it: '
             'tools/exe_chain.py\'s acmd_vars step). On an older one the field reads the variable\'s ID as the number '
             'itself: about 0 in a float field (VAR_0, 0x0F000300, is 6e-30), 16 million or more in a whole-number '
             'field.')
    flags = ('Write the variable where the number goes: VAR_0 - VAR_31, a New_Var name (declared in the script), the '
             'mod\'s own variables (STICK_ANGLE, POS_..., SELF_DAMAGE, ... docs/position-variables.md), the game\'s '
             'floats / ints by name or ID (0x0F000300, 0x10000065). A float variable gives its value, an int variable '
             'its number (as a float). After the name, | and flags: |NEG uses minus the value.')
    world = ('|WORLD (only the fields marked |WORLD above: a horizontal offset, position or speed) multiplies the value '
             'by this object\'s facing (+1 facing right, -1 facing left). That turns a screen value (+ = right, as a '
             'POS_..._X difference or SELF_STICK_X_RAW) into a facing one (+ = forward, as STICK_X or STICK_ANGLE\'s '
             'side), and a facing one into a screen one: use it when the variable holds the other kind than the field '
             'reads (an effect\'s X offset and the speed / momentum commands\' X are along the facing as far as is '
             'known; ADD_POS, SET_POS2, EFFECT_GLOBAL and Position_Set Mode 0 take a world X). Leave it off when they '
             'match. Sm4shCommand refuses |WORLD on any other field.')
    intl = ('A whole-number field (marked int) gets the value rounded to the nearest whole number, halves away from 0 '
            '(2.5 -> 3, -2.5 -> -3, 2.4 -> 2).')
    follow = {
        _AV.F_NONE: ('|FOLLOW: not on this command: the variable is read once, when the command runs (the result is '
                     'made then: an effect spawned, a value set); Sm4shCommand refuses |FOLLOW here. Run the command '
                     'again to use a new value.'),
        _AV.F_REPLAY: ('|FOLLOW (on any of its fields): the command runs again every frame after the frame\'s script, '
                       'with each |FOLLOW field read again (the other fields keep the values they had when it ran), '
                       'until this object\'s animation (motion) changes, this command runs again on the object (with '
                       'numbers or variables: the new one replaces it), or the object is set up again (a new stock, '
                       'an article made again). Every frame the object moves: not in hitlag. A command that adds '
                       '(a speed, a position) adds again every frame. Up to 24 at once over every object; a 25th ends '
                       'the oldest. It never steps the script: the FRAME / WAIT lines go on as before.'),
        _AV.F_EFFECT: ('|FOLLOW: the value is set again every frame on the effect this command set (the last effect '
                       'when it ran), with the variable read again, until that effect is gone, this command runs again '
                       'on the same effect, the animation (motion) changes, or the object is set up again. Up to 24 at '
                       'once over every object (shared with the commands that run again); a 25th ends the oldest.'),
    }
    viewer = ('The Hitbox Viewer draws the command with the variable\'s value: the script\'s last SET_FLOAT of it, '
              'else a stand-in (1 for a size, scale, rate, multiplier or strength; the full value for a colour, 255, '
              'or an alpha, an effect\'s 100, else 255; 0 for the rest), with |NEG, |WORLD (facing right) and the '
              'rounding applied; |FOLLOW is drawn as read once.')
    notes = {
        'Position_Set': ['- X is |WORLD-able for Mode 1 (X forward along the target\'s facing); |WORLD uses THIS '
                         'object\'s facing. Mode 0\'s X is already a world (screen) X: no |WORLD there.',
                         '- |FOLLOW with Mode 1 moves it again every frame (a steady slide); with Mode 0 it holds it '
                         'at the variables\' point every frame.'],
        'Position_Place': ['- Fwd is |WORLD-able (in front of the reference along its facing).'],
        'Rotation_Set': ['- |FOLLOW: the rotation is set again every frame: a projectile or fighter turned to a live '
                         'angle (STICK_ANGLE, ROT_Z of another, ...). The fighter\'s own status may still set its own '
                         'rotation: |FOLLOW sets it back after the frame\'s script.'],
        'Gravity_Set': ['- |FOLLOW: Accel / MaxFall follow the variables every frame (until the animation changes, as '
                        'any |FOLLOW; the command itself still ends at the status change as before).'],
        'Set_Frame_Duration': ['- |FOLLOW: the animation\'s rate follows the variable every frame; the script\'s own '
                               'pace (when its FRAME / WAIT lines come) keeps the rate of the run that set it. '
                               'Set_Frame_Speed\'s |FOLLOW changes both.'],
        'SET_FLOAT': ['- Value takes a variable: SET_FLOAT(Value=VAR_3, Variable=VAR_5) copies VAR_3 into VAR_5; '
                      'Value=VAR_3|NEG copies minus it; Value=VAR_3|FOLLOW keeps VAR_5 equal to VAR_3 every frame.'],
        'SET_LIMIT_SPEED_EX': ['- A speed cap: no |WORLD (a cap is a size, not a direction).'],
        'Input_Compare': ['- Value takes a variable: compare the input with a value worked out in the script.'],
        'Sword_Glow': ['- BlurLength (int) is rounded; the texture ids, bones and the effect stay numbers.'],
        'Sword_Glow2': ['- BlurLength (int) is rounded; the texture ids, bones and the effect stay numbers.'],
    }
    for n in ('ADD_SPEED_NO_LIMIT', 'Add_Momentum', 'Add/Subtract_Momentum', 'ADD_POS'):
        notes[n] = ['- It adds: with |FOLLOW it adds again every frame (a steady push), as a loop of it would.']
    kname = {_AV.K_FLOAT: '', _AV.K_HORIZ: ' (|WORLD)', _AV.K_INT: ' (int)'}
    adds = ('ADD_SPEED_NO_LIMIT', 'Add_Momentum', 'Add/Subtract_Momentum', 'ADD_POS')

    def helpblock(name, syn, kinds, mode, van):
        fields = ', '.join(syn[k] + kname[kinds[k]] for k in sorted(kinds))
        out = ['', '## Variables (new in v1.7.45: acmd_vars v1)',
               'These fields take a variable instead of a number: %s. The others (ids, hashes, bones, flags, modes) '
               'stay numbers.' % fields, flags]
        if any(v == _AV.K_HORIZ for v in kinds.values()):
            out.append(world)
        if any(v == _AV.K_INT for v in kinds.values()):
            out.append(intl)
        out.append(follow[mode])
        out += notes.get(name, [])
        out += ['A number works exactly as before (no number a script uses is in the variables\' range).', viewer,
                needs]
        return out

    def parse(line):
        m = _re.match(r'\s*([^(]+)\((.*)\)\s*(\{)?\s*$', line)
        return [kv.split('=', 1)[0].strip() for kv in m.group(2).split(',')] if m else []

    def value(text, f, kind):
        """a field's number from an example's text (a float field written as its bits when it's typed int)"""
        t = text.strip()
        try:
            if t.lower().startswith('0x'):
                w = int(t, 16)
                return float(w) if kind == _AV.K_INT else _struct.unpack('>f', _struct.pack('>I', w))[0]
            return float(t.rstrip('fF'))
        except ValueError:
            return None

    def num(v, f, kind):
        """a number as an example writes it in a field of format f"""
        if kind == _AV.K_INT:
            return str(int(round(v)))
        s = ('%.4f' % v).rstrip('0').rstrip('.')
        if s in ('-0', ''):
            s = '0'
        if f == 0 and s != '0' and '.' not in s:
            s += '.0'                      # a float in a field typed int: written with a point, as its bits
        return s

    def setv(v, var):
        return 'SET_FLOAT(Value=%s, Variable=%s)' % (('%.4f' % v).rstrip('0').rstrip('.') or '0', var)

    def fields_of(line):
        m = _re.match(r'(\s*)([^(]+)\((.*)\)(\{?)\s*$', line)
        parts = [kv.split('=', 1) for kv in m.group(3).split(', ')]
        return m.group(1), m.group(2), parts, m.group(4)

    def put(line, repl):
        ind, name, parts, br = fields_of(line)
        parts = [[k, repl.get(k, v)] for k, v in parts]
        return '%s%s(%s)%s' % (ind, name, ', '.join('%s=%s' % (k, v) for k, v in parts), br)

    def get(line, f):
        _i, _n, parts, _b = fields_of(line)
        return dict((k, v) for k, v in parts).get(f)

    # a line of the command with numbers: the game's own (vanilla_examples.json), the mod's first example, or one
    # made from the closest command's game example (the 24 vanilla commands no game script shows)
    pool = {}
    for name, crc, syn, kinds, mode, van in cmds:
        ex = game.get('%08X' % crc, []) if van else EXAMPLES.get(name, [])
        lines = [x.strip() for x in ex if x.strip().startswith(name + '(') and x.strip().endswith(')')]
        if lines:
            pool[name] = (lines[0], [x for x in ex if x.startswith('// ')][:1])
    defaults = {'Size': '1.0', 'Scale': '1.0', 'Strength': '1.0', 'SizePerStrength': '0.5', 'Rate': '1.0',
                'Terminate': '1', 'FlipType': '1', 'Red': '255', 'Green': '255', 'Blue': '255', 'Alpha': '255',
                'BoneNameHash': '0x98FBDE95', 'HandleWork': '0x10000085', 'TextureWork': '0x10000084',
                'GraphicWork': '0x10000083', 'XWork': '0x9', 'YWork': '0xA', 'ZWork': '0xB', 'XRotWork': '0xC',
                'YRotWork': '0xD', 'ZRotWork': '0xE', 'Texture1': '1', 'Texture2': '0x89', 'BlendMode': '0xB',
                'Shader': '1', 'BlurLength': '5', 'Effect': '0x100008F', 'Graphic': '0x100008F',
                'GFXRight': '0x303000B', 'GFXLeft': '0x303000B', 'Bone': '0', 'ScaleX': '1.5', 'ScaleY': '1.5',
                'ScaleZ': '1.5'}
    made = {
        'SET_POS2': 'SET_POS2(X=0, Y=20, Z=0)',
        'ADD_POS': 'ADD_POS(X=2.0, Y=0, Z=0)',
        'SET_ROT': 'SET_ROT(RotX=0, RotY=0, RotZ=45.0)',
        'FLASH_NO_STOP': 'FLASH_NO_STOP(Red=255, Green=255, Blue=255, Alpha=128)',
        'LAST_EFFECT_SET_SCALE': 'LAST_EFFECT_SET_SCALE(ScaleX=1.5, ScaleY=1.5, ScaleZ=1.5)',
    }
    for name, crc, syn, kinds, mode, van in cmds:
        if name in pool:
            continue
        if name in made:
            pool[name] = (made[name], [])
            continue
        best = max((n for n in pool if n in fmt and n != name),
                   key=lambda n: (len(set(parse(pool[n][0])) & set(syn)), -abs(len(parse(pool[n][0])) - len(syn))))
        donor = dict(x.split('=', 1) for x in _re.match(r'[^(]+\((.*)\)', pool[best][0]).group(1).split(', '))
        vals = []
        for k, f in enumerate(syn):
            v = donor.get(f, defaults.get(f, '0'))
            if k in kinds and kinds[k] != _AV.K_INT:
                x = value(v, f, kinds[k])
                v = num(x if x is not None else 0.0, fmt[name][k], kinds[k])
            vals.append('%s=%s' % (f, v))
        pool[name] = ('%s(%s)' % (name, ', '.join(vals)),
                      ['// (no game script uses %s: the effect and the other ids here are examples)' % name])

    prio = ['Size', 'Scale', 'ScaleX', 'Multiplier', 'Rate', 'Speed', 'Alpha', 'Red', 'R', 'Value', 'Percent',
            'Threshold', 'Accel', 'SpeedX', 'Horizontal', 'Fwd', 'Frames', 'Frame', 'Strength', 'Transition',
            'TransitionFrames', 'Offset', 'X', 'Y', 'Z', 'RotZ', 'RotA', 'X0', 'BlurLength', 'FadeTime']
    colour = {'Red': ('Green', 'Blue'), 'R': ('G', 'B')}
    effect_line = ('Graphic_Effect2(Graphic=0x100008F, Bone=0, X=13.8, Y=5.7, Z=3.3, XRot=0, YRot=0, ZRot=0, Size=1, '
                   'RandomX=0, RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=360, Terminate=0)')

    def examples(name, syn, kinds, mode):
        line, where = pool[name]
        idx = {syn[k]: k for k in kinds}
        main = next((f for f in prio if f in idx), syn[min(kinds)])
        k = idx[main]
        kind = kinds[k]
        chosen = [main] + [f for f in colour.get(main, ()) if f in idx]
        repl, sets = {}, []
        for j, f in enumerate(chosen):
            v = value(get(line, f) or '', f, kinds[idx[f]])
            v = 1.0 if v is None else v
            var = 'VAR_%d' % (5 + j)
            repl[f] = var
            sets.append(setv(v, var))
        what = ' / '.join(chosen)
        out = ['// acmd_vars (v1.7.45): %s\'s %s from a variable%s, here set to the number it had (the same' % (
                   name, what, 's' if len(chosen) > 1 else ''),
               '// result); set it anywhere before instead: from a charge, a costume, a hit, ...']
        pre = [effect_line] if mode == _AV.F_EFFECT else []
        out += sets + pre + [put(line, repl)]
        if mode != _AV.F_NONE:
            f2 = chosen[0]
            v1 = value(get(line, f2) or '', f2, kinds[idx[f2]])
            v1 = 1.0 if v1 is None else v1
            v2 = v1 * 2 if v1 else 1.0
            out += ['',
                    '// |FOLLOW: %s is read again every frame (%s):' % (
                        f2, 'on the effect it set' if mode == _AV.F_EFFECT else
                        'the command runs again every frame' + (', so it adds every frame' if name in adds else '')),
                    '// VAR_5 changed 10 frames later changes it from then on (until the animation changes%s)' % (
                        ' or that effect is gone' if mode == _AV.F_EFFECT else ''),
                    setv(v1, 'VAR_5')] + pre + [put(line, {f2: 'VAR_5|FOLLOW'}), 'WAIT(Frames=10)', setv(v2, 'VAR_5')]
        horiz = [syn[j] for j in sorted(kinds) if kinds[j] == _AV.K_HORIZ]
        if horiz:
            h = horiz[0]
            out += ['',
                    '// |WORLD: %s gets VAR_6 times the facing (+1 right, -1 left): a screen value becomes a forward one' % h,
                    '// and a forward one a screen one, for a variable that holds the other kind than %s reads.' % h,
                    '// |NEG would use minus it (both: minus, times the facing)',
                    setv(3.0, 'VAR_6'), put(line, {h: 'VAR_6|WORLD'})]
        ints = [syn[j] for j in sorted(kinds) if kinds[j] == _AV.K_INT]
        if ints:
            f = ints[0]
            out += ['',
                    '// %s is a whole number: the variable is rounded (7.6 -> 8, halves away from 0)' % f,
                    setv(7.6, 'VAR_7'), put(line, {f: 'VAR_7'})]
        return out

    hand = {
        'Set_Frame_Speed': [
            '',
            '// a charged swing: rate 1, or 1.5 once the charge (VAR_5, 0 - 1, set by the charge loop) is past half;',
            '// read every frame (|FOLLOW), so a VAR_6 changed later in the move changes the rate then',
            'SET_FLOAT(Value=1, Variable=VAR_6)',
            'Float_Var_Compare(Variable=VAR_5, Method=5, Value=0.5)',
            'True(Offset=0){',
            '    SET_FLOAT(Value=1.5, Variable=VAR_6)',
            '}',
            'Set_Frame_Speed(Multiplier=VAR_6|FOLLOW)',
        ],
        'SET_SPEED_EX_2_arg_form': [
            '',
            '// a dash whose speed is on screen terms: VAR_5 = +2 (right on screen) whichever way the fighter faces,',
            '// kept every frame (|FOLLOW) until the animation changes; VAR_6 = 0 vertical, read once',
            'SET_FLOAT(Value=2, Variable=VAR_5)',
            'SET_FLOAT(Value=0, Variable=VAR_6)',
            'SET_SPEED_EX_2_arg_form(SpeedX=VAR_5|WORLD|FOLLOW, SpeedY=VAR_6)',
        ],
        'LAST_EFFECT_SET_COLOR': [
            '',
            '// a flame that goes from red to white as the move charges: the effect\'s colour (0 - 255, as the game\'s',
            '// own LAST_EFFECT_SET_COLOR) is set again every frame from VAR_5 - VAR_7 (|FOLLOW), until the effect ends',
            'SET_FLOAT(Value=255, Variable=VAR_5)',
            'SET_FLOAT(Value=50, Variable=VAR_6)',
            'SET_FLOAT(Value=50, Variable=VAR_7)',
            'EFFECT_FOLLOW_COLOR(Graphic=0x1000023, Bone=0, X=0, Y=8, Z=6, XRot=0, YRot=0, ZRot=0, Size=1, Terminate=1, '
            'Red=255, Green=255, Blue=255)',
            'LAST_EFFECT_SET_COLOR(Red=VAR_5|FOLLOW, Green=VAR_6|FOLLOW, Blue=VAR_7|FOLLOW)',
            'WAIT(Frames=10)',
            'SET_FLOAT(Value=150, Variable=VAR_6)',
            'SET_FLOAT(Value=150, Variable=VAR_7)',
            'WAIT(Frames=10)',
            'SET_FLOAT(Value=255, Variable=VAR_6)',
            'SET_FLOAT(Value=255, Variable=VAR_7)',
        ],
        'Position_Set': [
            '',
            '// a carry: the fighter this attack hit is held at this fighter\'s own point (POS_SELF_X / POS_SELF_Y,',
            '// docs/position-variables.md), read again every frame, so it moves with this fighter until the',
            '// animation changes (Mode 0: world coordinates, no |WORLD)',
            'Position_Set(Target=12, X=POS_SELF_X|FOLLOW, Y=POS_SELF_Y|FOLLOW, Z=0, Mode=0)',
        ],
        'Gravity_Set': [
            '',
            '// a float whose gravity is a variable: 0.01 at first, then the fighter\'s own (-1) 20 frames on, read',
            '// every frame (|FOLLOW)',
            'SET_FLOAT(Value=0.01, Variable=VAR_5)',
            'Gravity_Set(Accel=VAR_5|FOLLOW, MaxFall=0.6, Mode=0)',
            'WAIT(Frames=20)',
            'SET_FLOAT(Value=-1, Variable=VAR_5)',
        ],
        'Rotation_Set': [
            '',
            '// a projectile turned to the control stick every frame: STICK_ANGLE (0 forward, 90 up) about Z, read',
            '// again every frame (|FOLLOW). Check the axis and its sign on your model: X tilts it forward',
            'Rotation_Set(Target=0, X=0, Y=0, Z=STICK_ANGLE|FOLLOW)',
        ],
    }

    for name, _crc, syn, kinds, mode, van in cmds:
        block = helpblock(name, syn, kinds, mode, van)
        ex = examples(name, syn, kinds, mode) + hand.get(name, [])
        if van:
            VANILLA_HELP[name] = list(VANILLA_HELP.get(name, [])) + (block if VANILLA_HELP.get(name) else block[1:])
            old = VANILLA_EXAMPLES.get(name, [])
            VANILLA_EXAMPLES[name] = list(old) + ([''] if old else []) + ex
        else:
            HELP[name] = list(HELP.get(name, [])) + block
            EXAMPLES[name] = list(EXAMPLES.get(name, [])) + [''] + ex
    GROUP_HELP[NEW_GROUP].insert(GROUP_HELP[NEW_GROUP].index('## More'), '')
    GROUP_HELP[NEW_GROUP][GROUP_HELP[NEW_GROUP].index('## More') - 1:GROUP_HELP[NEW_GROUP].index('## More') - 1] = [
        '## Variables in number fields (v1.7.45: acmd_vars v1)',
        'The number fields of %d commands take a variable, as the Extra hitboxes\' do: effects (the Graphic_Effect / '
        'EFFECT_... spawns\' offsets, rotations, sizes, colours, alphas; the LAST_EFFECT_SET_... setters; sword '
        'trails), speeds (SET_SPEED_EX, the momentum commands, ADD_SPEED_NO_LIMIT, SET_LIMIT_SPEED_EX, Gravity_Set), '
        'animation rates (Set_Frame_Speed, Set_Frame_Duration, SET_RATE_ARTICLE, Animation_Rate_Set, Motion_Set), '
        'position / rotation (Position_Set, Rotation_Set, Position_Place, SET_POS2, ADD_POS, SET_ROT) and the mod\'s '
        'commands\' amounts and frames. Write VAR_5, a New_Var name or any variable in place of the number, with '
        '|NEG (minus), |WORLD (a forward / back field: times the facing) and, on the commands that can run again '
        'every frame, |FOLLOW. A number works as before. Each command\'s help ("## Variables") lists its fields; '
        'docs/acmd-extra-commands.md "Variables in effect, speed and other commands" has the details. Needs the '
        'acmd_vars cross_f.rpx.' % len(cmds),
    ]


# --- world_stop v1: World_Stop (tools/world_stop_cave.py, exe_chain.py step world_stop; Yuya phase 4) -----------------
GROUP['World_Stop'] = 'Time & stage'
HELP['World_Stop'] = [
    '## How it works',
    'World_Stop(Frames, Keep) stops the whole game for Frames screen frames: no fighter, projectile, item or enemy '
    'steps, their motions hold still, their effects pause, and the stage stands still (no white screen). Sounds, the '
    'camera and the stage\'s own effects go on. It is the game\'s way of stopping everything but one object (the same '
    'frame state a hitstop between two steps uses), from Supamario\'s world stop (Secret Sensation), made a command: '
    'JoJo ASBR\'s Stand Rush start pause (Yuya Fungami\'s side special).',
    '- Keep chooses what goes on moving: 0 nothing (this fighter freezes too), 1 this fighter, 2 his articles (Luma, '
    'Highway Star, projectiles), 4 his effects even while he is stopped (his start flash plays over a frozen scene). '
    'Add them: 7 = he, his articles and his effects. 1 and 2 keep his effects playing too.',
    '- A second World_Stop while one runs keeps the longer one (frames = the longer of what is left and the new '
    'Frames); the first caller stays the one who moves, with his Keep.',
    '',
    '## Parameters',
    '- Frames: screen frames, 1 - 3600 (30 = half a second). 0 ends a running stop now (Keep is ignored). Negative: as 0.',
    '- Keep: bits 1 / 2 / 4 as above; 0, 4 (everyone frozen, only his effects play: the JoJo stand-rush pause), 1, 3, 5, '
    '7. Other bits are ignored.',
    '',
    '## When it ends',
    '- By itself on the last of its Frames (exactly Frames stopped frames).',
    '- At World_Stop(Frames=0, Keep=0).',
    '- At the match\'s end, a restart, quitting and a training reset (the game\'s clear-all).',
    '- A KO doesn\'t end it: the frames run out.',
    '',
    '## Gotchas',
    '- No hit lands while it runs, not even the caller\'s: the game\'s hit checks don\'t run on a stopped frame. Start '
    'hitboxes after it ends.',
    '- Stopped fighters\' hitlag, hitstun, invincibility and timers don\'t count down while it runs.',
    '- Keep 2 (articles) uses two hooks whose addresses are inferred (the weapon update and its second update); Keep 0 '
    '/ 1 / 4 don\'t need them. His articles\' effects pause even with Keep 2 (only his own EffectModule is kept).',
    '- Called from an article\'s script (not a fighter): nobody is kept, whatever Keep says.',
    '- With Supamario\'s world stop at the same time: the frame stays stopped while either runs, each lets only its '
    'own owner through, and the stage stays held until both have ended.',
    '- Online (rollback netplay) it is part of the match: its frames are counted by the game\'s steps and its state is '
    'in the snapshot, so both consoles run it the same way.',
    '',
    'Changed: new in world_stop v1.',
    NOT_VIEWER,
    'Needs the patched cross_f.rpx with world_stop (tools/world_stop_cave.py: exe_chain.py\'s step world_stop, Yuya '
    'phase 4 and later). Without it a script that uses this command won\'t load properly: ship the executable with any '
    'script that uses it.',
]
EXAMPLES['World_Stop'] = [
    '// Example 1: Yuya\'s Stand Rush start, as ASBR: everyone, him included, frozen for half a second while his start',
    '// flash plays',
    'FRAME(Frames=1)',
    'World_Stop(Frames=30, Keep=4)',
    '',
    '// Example 2: everyone but this fighter and his articles frozen for half a second (he and Highway Star go on)',
    'FRAME(Frames=1)',
    'World_Stop(Frames=30, Keep=7)',
    '',
    '// Example 3: a time stop that he walks through, ended early by the move itself',
    'FRAME(Frames=10)',
    'World_Stop(Frames=180, Keep=1)',
    'FRAME(Frames=70)',
    'World_Stop(Frames=0, Keep=0)',
]

# team_vars (tools/team_vars_cave.py): Float_Var_Compare / SUB_FLOAT_2 accept the team variables
VANILLA_HELP['Float_Var_Compare'] = VANILLA_HELP['Float_Var_Compare'] + [''] + [
    l.replace('## Team variables (exe step team_vars)', '## Team variables (new: exe step team_vars)').replace(
        ' Example, the nearest opponent pulled 12 in front of this fighter only when it isn\'t a teammate:',
        ' The first team example below pulls the nearest opponent 12 in front only when it isn\'t a teammate.')
    for l in _TEAM_VARS_HELP if not l.startswith('  ')] + [
    'Changed: Variable may be one of the team variables (SELF_TEAM ... ATKHIT_TEAM, 0x0F000510 - 51C); see the '
    'examples.']
VANILLA_EXAMPLES['Float_Var_Compare'] = VANILLA_EXAMPLES['Float_Var_Compare'] + [
    '',
    '// (team_vars) the nearest opponent pulled 12 in front of this fighter only when it isn\'t a teammate:',
    '// VAR_0 = OPP_TEAM - SELF_TEAM (0 for a teammate; SUB_FLOAT_2 subtracts its source variable)',
    'SET_FLOAT(Value=0, Variable=VAR_0)',
    'SUB_FLOAT_2(Variable=VAR_0, SourceVariable=SELF_TEAM)',
    'SET_FLOAT(Value=0, Variable=VAR_1)',
    'SUB_FLOAT_2(Variable=VAR_1, SourceVariable=OPP_TEAM)',
    'SUB_FLOAT_2(Variable=VAR_0, SourceVariable=VAR_1)',
    'Float_Var_Compare(Variable=VAR_0, Method=1, Value=0)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=12, Variable=POS_OPP_OFFSET_X)',
    '}',
    '',
    '// (team_vars) a Highway Star-style article: player slot 2 empty (SLOT2_TEAM -1), or on team red (0)',
    'Float_Var_Compare(Variable=SLOT2_TEAM, Method=0, Value=-1)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=1, Variable=VAR_2)',
    '}',
    'Float_Var_Compare(Variable=SLOT2_TEAM, Method=0, Value=0)',
    'True(Offset=0){',
    '    SET_FLOAT(Value=2, Variable=VAR_2)',
    '}',
]

_acmd_vars()
