"""(1.9) Where a part is in game, when its files don't say: parts the stage's own code places and poses.

A stage part is drawn where its files put it: its vertices (a still model), its bones' rest (model.vbn) and its own
animation (animation/<folder>/*.omo), its model.xmb's layer. A **skinned** part (meshes weighted to several bones: a
character) with **no animation of its own** has none of that: its stage's code shows it, places it and plays an
animation from another folder on it. Smashville's guests are so (v288: the stage's guest code around `0x025CFDF4`
(the animation's name made with `%s%s`), its table at `0x102FC65C`: `stage/melee/XVillage/animation/dys_common_set`
and the motion names `_wait`,
`_hear`, `_clap`, `_walk`, `_run`, `_sleep`, `_sit`, `_pose_wait`, `_Monban_wait`, `%s%s` with the guest's folder
(`dys_GUEST_..._set`); an animation folder no model has, which the editor keeps as files). Drawn as their files say,
such parts stand in their rest pose at the skeleton's rest place (the stage's origin), all on top of each other: not
where the game shows them. The editor hides them by default (the scene tree's hidden list: Show brings them back),
says why in the scene tree and the checks, and warns what a stage clone does with them: the game's generic stage draws
every model folder of the stage, so on a clone they would stand there in game too (delete them: a deleted part is kept
as a hidden model)."""
from . import formats as FM


def shared_animations(doc):
    """the stage's animation folders that no model folder has (posed onto other parts by its code)"""
    out = set()
    for rel in doc.files:
        bits = rel.split('/')
        if len(bits) == 3 and bits[0] == 'animation' and bits[1] not in doc.parts:
            out.add(bits[1])
    return sorted(out)


def code_placed(doc):
    """{part name: why} of the parts whose place and pose in game come from the stage's code, not its files"""
    out = {}
    shared = shared_animations(doc)
    for n, p in sorted(doc.parts.items()):
        if p.keyed or not p.files.get('model.nud') or not p.files.get('model.vbn'):
            continue
        if p.animation() is not None:
            continue
        try:
            skinned = bool(FM.nud_skin(p.files['model.nud'])) and len(p.bones()) > 1
        except Exception:           # noqa: BLE001
            continue
        if not skinned:
            continue
        why = ('a skinned model (meshes weighted to its %d bones) with no animation of its own: the stage\'s own code '
               'shows it, places it and poses it' % len(p.bones()))
        if shared:
            why += ' (with the stage\'s shared animation%s %s)' % ('s' if len(shared) > 1 else '', ', '.join(shared))
        out[n] = why
    return out


def default_hidden(doc):
    """the scene ids hidden by default when a stage opens with no saved tree"""
    return ['part:' + n for n in code_placed(doc)]
