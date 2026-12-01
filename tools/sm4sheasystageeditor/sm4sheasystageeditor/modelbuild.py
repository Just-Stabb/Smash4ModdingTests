"""An imported model (meshio.Scene) as a new model part of the stage: model.nud (triangle lists, the game's stage vertex
layout), model.nut (NTWU textures with ids new to the stage), a one-bone model.vbn and a model.xmb (the folder's light
set, draw range, drawing order), with material setups the game's own stage models use.

Material presets (flags = the shader; blending / alpha test / culling are GPU states): each copies a setup a vanilla
stage model has (Battlefield's unbound models: the ring, the near grass, the rubble, the far objects, the moon), with
the property list stage ports were tested in game with (texture scale, its own fog: none, diffuse colour, material
hash). Vertex colours: 127 = 1.0. Textures: one mip, BC1 when opaque, BC3 with alpha, power-of-two sizes from 64 to
2048 (as the game's).
"""
import os

import numpy as np

from . import _paths  # noqa: F401
from . import formats as FM
from . import stage as ST
import nud  # noqa: E402
import nut  # noqa: E402

NO_FOG = ([0.0, 0.0, 0.0, 0.0], [36000.0, 42300.0, 0.0, 0.0])     # fog colour, fog params (start, end, strengths)

# key: (label, flags, src, dst, alpha func, alpha ref, cull, glow)
PRESETS = [
    ('lit', 'Lit: takes the stage\'s lights and fighters\' shadows (solid)', 0xA4001041, 0, 0, 0, 0, 1029, False),
    ('lit_cutout', 'Lit, cut-out (alpha test: leaves, fences)', 0xA4011001, 0, 0, 518, 128, 1029, False),
    ('lit_blend', 'Lit, see-through (alpha blending)', 0xA4001041, 5, 1, 516, 0, 1029, False),
    ('unlit', 'Unlit: texture x vertex colour (backgrounds, sky)', 0xA2001001, 0, 0, 0, 0, 1029, False),
    ('unlit_cutout', 'Unlit, cut-out (alpha test)', 0xA2001001, 0, 0, 518, 128, 1029, False),
    ('unlit_blend', 'Unlit, see-through (alpha blending)', 0xA2001001, 5, 1, 516, 0, 1029, False),
    ('glow', 'Glow: additive (lights, the sun)', 0xA3C01081, 5, 2, 516, 0, 1029, True),
]
PRESET = {p[0]: p for p in PRESETS}
MAX_TRIS = 21845                 # a polygon's index count is 16-bit (65535 indices)
MAX_VERTS = 65535


class BuildError(Exception):
    pass


def material(preset, tex_id, two_sided=False, color=(1, 1, 1, 1)):
    key, _label, flags, src, dst, af, ref, cull, glow = PRESET[preset]
    m = nud.Material(flags, src, dst, af, ref, 0 if two_sided and 'cutout' in key else cull)
    m.textures.append(dict(hash=tex_id, map_mode=0, wrap_s=1, wrap_t=1, min_f=3, mag_f=2, mip=6, unk=0, unk2=0))
    props = [('NU_colorSamplerUV', [1.0, 1.0, 0.0, 0.0])]
    if glow:
        props.append(('NU_finalColorGain', [1.0, 1.0, 1.0, 1.0]))
    else:
        props += [('NU_fogParams', list(NO_FOG[1])), ('NU_fogColor', list(NO_FOG[0]))]
    props += [('NU_diffuseColor', [float(c) for c in color]), ('NU_materialHash', [0.0, 0.0, 0.0, 0.0])]
    m.props = props
    return m


# ---------------------------------------------------------------- textures
def load_image(src):
    """RGBA uint8 array from a PNG / TGA / DDS / JPG / BMP file (Pillow), or ('embedded', bytes)"""
    from PIL import Image
    import io
    if isinstance(src, tuple):
        im = Image.open(io.BytesIO(src[1]))
    else:
        im = Image.open(src)
    im.load()
    return np.asarray(im.convert('RGBA'))


def pow2(v, lo=64, hi=2048):
    p = lo
    while p < v and p < hi:
        p *= 2
    # nearest power of two at or above, but no more than twice a size just above one (2049 -> 2048)
    if p > v * 1.5 and p // 2 >= lo:
        p //= 2
    return max(lo, min(hi, p))


def texture_for(img, max_size=2048):
    """(GX2 format, RGBA) ready for write_ntwu: power-of-two size (64-2048), BC1 if opaque, BC3 if not"""
    from PIL import Image
    h, w = img.shape[:2]
    W, H = pow2(w, 64, max_size), pow2(h, 64, max_size)
    if (W, H) != (w, h):
        img = np.asarray(Image.fromarray(img, 'RGBA').resize((W, H), Image.LANCZOS))
    fmt = 0x31 if (img[..., 3] >= 250).all() else 0x33
    return fmt, np.ascontiguousarray(img)


def alpha_kind(img):
    """'opaque' / 'cutout' (alpha mostly 0 or 255) / 'blend'"""
    a = img[..., 3]
    if (a >= 250).all():
        return 'opaque'
    mid = ((a > 16) & (a < 240)).mean()
    return 'cutout' if mid < 0.05 else 'blend'


def solid_image(color):
    c = np.clip(np.round(np.asarray(color[:3] + (1.0,) if len(color) == 3 else color) * 255), 0, 255).astype(np.uint8)
    return np.tile(c[None, None, :], (64, 64, 1))


# ---------------------------------------------------------------- the part
class ImportOptions:
    def __init__(self, name='imported', preset='auto', layer=0, scale=1.0, rotate=(0, 0, 0), translate=(0, 0, 0),
                 flip_v=True, two_sided=False, max_texture=2048, shadow=None, animate=True, clip=None, loop=True):
        self.name, self.preset, self.layer, self.scale = name, preset, layer, scale
        self.rotate, self.translate, self.flip_v, self.two_sided = rotate, translate, flip_v, two_sided
        self.max_texture, self.shadow = max_texture, shadow
        # (1.13) its skeleton and animation clips (a file that has them): kept (animate), the clip that plays
        # (None: the first that moves), looping or once
        self.animate, self.clip, self.loop = animate, clip, loop


def part_folder_name(name, doc=None):
    import re
    stem = re.sub(r'[^A-Za-z0-9_]', '_', name).strip('_') or 'model'
    folder = 'stc_%s_set' % stem
    return doc.unique_part_name(folder) if doc is not None else folder


def _chunks(idx, nv):
    """split a triangle list into pieces of at most MAX_TRIS triangles / MAX_VERTS vertices: [(vertex ids, idx)]"""
    tri = idx.reshape(-1, 3)
    out = []
    start = 0
    while start < len(tri):
        end = min(len(tri), start + MAX_TRIS)
        while True:
            sub = tri[start:end]
            used = np.unique(sub)
            if len(used) <= MAX_VERTS or end - start <= 1:
                break
            end = start + (end - start) // 2
        remap = np.full(nv, -1, dtype=np.int64)
        remap[used] = np.arange(len(used))
        out.append((used, remap[sub].reshape(-1)))
        start = end
    return out


def template_xmb(doc, draw_range):
    """a model.xmb of the stage to start from: a part with that draw range, else the main stage part's, else any"""
    parts = list(doc.parts.values())
    if draw_range == 0:
        # the stage's main model: its static parts on draw range 0, the biggest model first (Battlefield's ring,
        # Kongo Jungle 64's stage, Yoshi's Island's ground)
        main = sorted((p for p in parts if p.draw_range == 0 and p.files.get('model.xmb') and p.files.get('model.nud')),
                      key=lambda p: (not p.name.startswith('stc_'), -len(p.files['model.nud'])))
        if main:
            return main[0]
    for want in (lambda p: p.draw_range == draw_range and p.files.get('model.xmb'),
                 lambda p: p.draw_range == 0 and p.files.get('model.xmb'),
                 lambda p: p.files.get('model.xmb')):
        for p in parts:
            if want(p):
                return p
    return None


def layer_settings(doc, layer):
    """(lightset, draw_range, drawing_order, shadow caster) for a new part on layer LAYERS[layer]: taken from a part of
    the stage on the same draw range (its light set and order), else the preset"""
    label, lightset, dr, order = ST.LAYERS[layer]
    tp = template_xmb(doc, dr)
    if tp is not None and tp.draw_range == dr:
        return tp.lightset, dr, tp.drawing_order, tp.shadow_caster, tp
    if lightset is None:
        lightset = tp.lightset if tp is not None else 0
    return lightset, dr, order, 0, tp


def _tangents(nrm):
    """(1.13) a tangent and bitangent per normal (rigged vertices carry them; the stage materials don't use them)"""
    a = np.where(np.abs(nrm[:, :1]) < 0.9, [[1.0, 0.0, 0.0]], [[0.0, 1.0, 0.0]])
    t = np.cross(nrm, a)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
    return t, np.cross(nrm, t)


def _weights_u8(w):
    """[n, 4] weights -> u8 summing to 255 (the remainder on the heaviest)"""
    q = np.floor(np.clip(w, 0, 1) * 255.0 + 0.5).astype(np.int64)
    d = 255 - q.sum(1)
    top = np.argmax(w, axis=1)
    q[np.arange(len(q)), top] += d
    return np.clip(q, 0, 255)


def build_part(doc, scene, opts, log=print, rig=None):
    """a Part (not yet added to the doc) from an imported scene. (1.13) rig (animimport.Rig): its skeleton and clips
    kept (opts.animate): a dyr_ part on its own bones with the chosen clip as its .omo"""
    m_all = FM.compose(opts.translate, opts.rotate, opts.scale)
    built = None
    if rig is not None and opts.animate:
        from . import animimport as AN
        from . import meshio
        imp = m_all @ meshio.up_matrix(scene.up)
        stem = part_folder_name(opts.name)[4:-4] or 'model'
        built = AN.Built(rig, imp, stem)
    meshes = [mm.transformed(m_all) for mm in scene.meshes]
    names = list(dict.fromkeys(mm.material for mm in meshes))
    tex_ids = doc.new_texture_ids(len(names))
    textures, mats = [], {}
    notes = []
    for name, tid in zip(names, tex_ids):
        mat = scene.materials.get(name)
        img, kind = None, 'opaque'
        if mat is not None and mat.texture:
            try:
                img = load_image(mat.texture)
            except Exception as e:      # noqa: BLE001
                notes.append('material %s: its texture %s could not be read (%s): a plain colour instead'
                             % (name, mat.texture if isinstance(mat.texture, str) else 'embedded', e))
        elif mat is not None and mat.texture is None and getattr(mat, 'missing', None):
            notes.append('material %s: texture %s not found' % (name, mat.missing))
        color = mat.color if mat is not None else (1, 1, 1, 1)
        if img is None:
            img = solid_image(tuple(color[:3]) + (color[3] if len(color) > 3 else 1.0,))
        else:
            kind = alpha_kind(img)
            if color[3] < 0.999:
                kind = 'blend'
        if mat is not None and mat.alpha in ('cutout', 'blend') and kind == 'opaque' and mat.texture:
            kind = 'opaque'
        fmt, timg = texture_for(img, opts.max_texture)
        textures.append((tid, fmt, timg))
        preset = opts.preset
        if preset == 'auto':
            lit = ST.LAYERS[opts.layer][2] < 2
            preset = ('lit' if lit else 'unlit') + {'opaque': '', 'cutout': '_cutout', 'blend': '_blend'}[kind]
        elif preset in ('lit', 'unlit') and kind != 'opaque':
            preset = preset + {'cutout': '_cutout', 'blend': '_blend'}[kind]
        mats[name] = (preset, tid, kind)
    nud_meshes = []
    binds = []
    for k, mm in enumerate(meshes):
        preset, tid, kind = mats[mm.material]
        pos, idx = mm.pos, mm.idx
        nrm = mm.nrm if mm.nrm is not None else vertex_normals(pos, idx)
        bind, bone, skin = 0, -1, None
        if built is not None:                          # (1.13) on its bones
            if mm.skin is not None and all(j in built.index for j in mm.skin[0]):
                jmap = np.array([built.index[j] for j in mm.skin[0]], dtype=np.int64)
                skin = (jmap[mm.skin[1]], _weights_u8(mm.skin[2]))
                bind = 4
            elif mm.node in built.index:
                bone = built.index[mm.node]
                inv = np.linalg.inv(built.game_world_rest(mm.node))
                pos = pos @ inv[:3, :3].T + inv[:3, 3]
                nn_ = nrm @ np.linalg.inv(inv[:3, :3])
                nrm = nn_ / np.maximum(np.linalg.norm(nn_, axis=1, keepdims=True), 1e-12)
                bind = 8
        binds.append((bind, bone))
        uv = mm.uv if mm.uv is not None else np.zeros((len(pos), 2))
        if opts.flip_v:
            uv = np.c_[uv[:, 0], 1.0 - uv[:, 1]]
        col = mm.col if mm.col is not None else np.ones((len(pos), 4))
        if opts.two_sided and 'cutout' not in preset:
            idx = np.concatenate([idx, idx.reshape(-1, 3)[:, ::-1].reshape(-1)])
        polys = []
        for used, sub in _chunks(idx, len(pos)):
            p = nud.Polygon()
            p.pos = pos[used]
            p.nrm = nrm[used]
            p.uvs = [uv[used]]
            p.col = np.clip(col[used] * 127.0, 0, 255)
            p.idx = sub
            p.materials = [material(preset, tid, opts.two_sided)]
            if skin is not None:
                p.bones, p.weights = skin[0][used], skin[1][used]
                p.tan, p.bit = _tangents(p.nrm)
            polys.append(p)
        nud_meshes.append(nud.Mesh(_mesh_name(mm.name, k), polys, bone=bone, bind=bind))
    if not nud_meshes:
        raise BuildError('nothing to import')
    folder = part_folder_name(opts.name, doc)
    if built is not None:
        folder = doc.unique_part_name('dyr_' + folder[4:])
    lightset, dr, order, caster, tp = layer_settings(doc, opts.layer)
    if tp is None:
        raise BuildError('the stage has no model.xmb to start a new part\'s from')
    part = ST.Part(folder, {}, origin='imported', note='; '.join(notes))
    part.files['model.nud'] = nud.write(nud_meshes)
    part.files['model.nut'] = nut.write_ntwu(textures)
    bone = folder[4:] if folder.startswith('stc_') else folder
    part.files['model.vbn'] = FM.vbn_write([FM.Bone(bone, -1, FM.bone_hash(bone))])
    if built is not None:
        import struct
        from . import animimport as AN
        part.files['model.vbn'] = built.vbn
        d = bytearray(part.files['model.nud'])               # the bones the model uses: all of its skeleton
        struct.pack_into('>hh', d, 0x0C, 0, len(built.bones) - 1)
        part.files['model.nud'] = bytes(d)
        clips, static = {}, []
        for c in rig.clips:
            got = built.clip(c)
            if got is None:
                static.append(c)
                continue
            got.pop('locals', None)
            clips[c] = got
        if not clips:
            raise BuildError('none of %s\'s clips moves it (%s)' % (os.path.basename(rig.path), ', '.join(rig.clips)))
        want = opts.clip if opts.clip in clips else next(iter(clips))
        part.clipset = {'kind': 'import', 'clips': clips, 'clip': want, 'loop': bool(opts.loop),
                        'source': os.path.basename(rig.path), 'root': built.bones[0].name, 'scale': 1.0, 'start': {}}
        AN.write(part)
        nsk = sum(1 for b, _bo in binds if b == 4)
        nrg = sum(1 for b, _bo in binds if b == 8)
        log('%s: its skeleton (%d bones: %s) and %d clip(s) kept (%s); %s plays (%d frames, %s)%s; %d mesh(es) '
            'skinned, %d on a bone, %d still' % (
                folder, len(built.bones), ', '.join(b.name for b in built.bones[:8]) +
                (' ...' if len(built.bones) > 8 else ''), len(clips),
                ', '.join('%s %d frames%s' % (n, c['frames'], '' if c['closed'] else ' (not closed)')
                          for n, c in clips.items()), want, clips[want]['frames'],
                'looping' if opts.loop else 'once', '; still clips left out: %s' % ', '.join(static) if static else '',
                nsk, nrg, len(binds) - nsk - nrg))
    part.files['model.xmb'] = tp.files['model.xmb']
    part.set_xmb({'lightset': {'number': lightset}, 'draw_range': {'number': dr}, 'drawing_order': {'number': order},
                  'shadow': {'caster': caster if opts.shadow is None else int(bool(opts.shadow))}})
    for n in notes:
        log('NOTE: ' + n)
    log('imported %s: %d mesh(es), %d triangles, %d texture(s) (ids %s), layer %s (light set %d, draw range %d, '
        'order %d), materials %s' % (folder, len(nud_meshes), sum(len(p.idx) // 3 for m in nud_meshes for p in m.polygons),
                                     len(textures), ', '.join('0x%08X' % t for t in tex_ids), ST.LAYERS[opts.layer][0],
                                     lightset, dr, order,
                                     ', '.join('%s: %s' % (n, v[0]) for n, v in mats.items())))
    return part


def _mesh_name(name, k):
    import re
    s = re.sub(r'[^A-Za-z0-9_]', '_', name or 'mesh')[:40]
    return '%s_%d' % (s, k) if not s.endswith(str(k)) else s


def vertex_normals(pos, idx):
    tri = idx.reshape(-1, 3)
    fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    n = np.zeros_like(pos)
    for k in range(3):
        np.add.at(n, tri[:, k], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    return np.where(ln > 1e-12, n / np.maximum(ln, 1e-12), [0.0, 1.0, 0.0])


def background_copy(doc, part, layer, log=print):
    """a copy of a part as a background layer (its draw range / light set / order set for that layer)"""
    lightset, dr, order, caster, _tp = layer_settings(doc, layer)
    name = doc.unique_part_name(part.name)
    p = ST.Part(name, dict(part.files), dict(part.anims), origin='copy of %s' % part.name)
    # its textures get ids of their own (a stage folder's ids are unique)
    ids = p.texture_ids()
    new = doc.new_texture_ids(len(ids))
    mp = dict(zip(ids, new))
    p.files['model.nut'] = FM.nut_set_ids(p.files['model.nut'], mp)
    p.files['model.nud'] = FM.nud_retexture(p.files['model.nud'], mp)
    if p.files.get('model.mta'):
        p.files['model.mta'] = FM.mta_retexture(p.files['model.mta'], mp)
    p.set_xmb({'lightset': {'number': lightset}, 'draw_range': {'number': dr}, 'drawing_order': {'number': order}})
    log('%s: a copy of %s as %s (draw range %d, light set %d, order %d), textures renumbered %s'
        % (name, part.name, ST.LAYERS[layer][0], dr, lightset, order,
           ', '.join('0x%08X -> 0x%08X' % kv for kv in mp.items())))
    return p


def texture_file_types():
    return [('Images (PNG, TGA, DDS, JPG)', '*.png *.tga *.dds *.jpg *.jpeg *.bmp'), ('all files', '*.*')]


def exists(path):
    return path and os.path.exists(path)
