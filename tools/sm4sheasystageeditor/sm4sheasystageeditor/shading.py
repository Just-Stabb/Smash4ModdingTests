"""(1.7) How Smash 4 shades a stage model, worked out from the game's own shaders, for the viewer's game view (glgame.py
draws it; the functions here are the reference the tests hold it to).

Where it comes from: the game's model shaders (`shader/texas_cross.nsh`, 620 GX2 vertex / pixel program pairs; a NUD
material's flags are its shader's id) were read program by program (decaf-emu's Latte disassembler and a symbolic run
of every ALU clause; the uniform names from the programs' GX2 headers). Every stage shader (the 0xA..., 0xB0... and
0xE... ids, 430 of them) comes down to the same few steps:

- **Lighting is per vertex** (the vertex program; the pixel program only multiplies): N = the normal turned by the
  model's matrix, normalised; light 1 = lightDirColor1 x sat(dot(N, -lightDir1)); the rest = ambientColor +
  lightDirColor2 x sat(dot(N, -lightDir2)) + lightDirColor3 x sat(dot(N, -lightDir3)) (lightDir: the direction the
  light travels; the model's light set, lighting.Lights.game_set). Lit shaders: lighting_of() (the flags' 0x0F000000
  nibble 4-8 or 0xD; 0xA / 0xB with bit 0x4000 and neither 0x8000 nor 0x800). The others (0x2 / 0x3 nibbles, 0xB0
  effect models, 0xE2) aren't lit at all.
- **Fog is per vertex** (flags bit 0x10000): d = |eye - world position|, t = sat((d - fogParams.x) / (fogParams.y -
  fogParams.x)), f = min(fogParams.w, max(fogParams.z, t^2 (3 - 2t))) (a smoothstep clamped to [z, w], the material's
  own NU_fogParams); the colour is x (1 - f) and fogColor x f is added, fogColor being the light set's (light.bin's
  per-set colour or light_set_param's fog group), not the material's NU_fogColor (which no stage pixel program reads).
- **Vertex colour** (flags bit 0x1000): 2 x the byte colour / 255 (the editor's colour / 127), alpha too; without the
  bit, 1. Unlit shaders with NU_finalColorGain (0xA3C..., 0xA3E...) multiply it into the vertex colour (rgb and alpha);
  0xB0 effect models NU_effColorGain.
- **UVs**: uv x NU_colorSamplerUV.xy; with flags bit 0x800 (uv + zw x uvScrollCounter) x xy, the counter in seconds
  (the instance's +0x724 grows by frames / 60 x its rate, cross_f 0x03422F18); with bit 0x100 or a second colour
  layer, (uv + zw) x xy; otherwise zw isn't read at all (an MTA animating it changes nothing in game). 294 of the 318
  stage shaders with a colour sampler follow this.
- **The pixel**: rgb = max(g_constantMin, NU_diffuseColor x texture(s) x colour x (light 1 + the rest) + fog colour x
  f); alpha = texture alpha x colour alpha. Layers (NU_colorSampler2UV / 3UV: colorSampler2 / 3 on UV sets 2 / 3):
  c = mix(t0 x gain1, t1 x gain2, t1.a x gain2.w) + t2 x gain3 x t2.a x gain3.w (0xADA19101, 0xABA15101); the
  0xE46... grass: t1 + t0 x gain x gain.w x t1.a, alpha t1.a.
- **Reflections** (0xA6..., NU_reflectionParams): out = max(c, r + sat(c) sat(1 - r)) (a screen blend), r =
  t0.a x cube(reflect(view, N)) x reflectionGain x reflectionParams.x.
- Every program writes colour x hdrRange (FB3) and the game divides the finished picture by it again, so the colours
  are as above (hdrRange only matters for what over-bright parts the glare picks up).

Not from the game's code (said where used): g_constantVolume = 1, g_constantOffset = g_constantMin = 0 (the model
instance's defaults; the game changes them for its own effects), reflectionGain = 1 and the reflection cube taken
as its average colour (its faces aren't decoded), blending factors as Smash Forge's table, normal / sphere / AO /
light maps not used, the characters' shadow (VSM) left out (no characters).
"""
import numpy as np


def lighting_of(flags):
    """True when a material's shader is lit by its light set (texas_cross: the programs that read lightDirColor1)"""
    nib = (flags >> 24) & 0xF
    top = flags >> 28
    if top == 0xB:                       # 0xB0...: effect models
        return False
    if nib in (0x4, 0x5, 0x6, 0x7, 0x8, 0xD):
        return True
    if nib in (0xA, 0xB):
        return bool(flags & 0x4000) and not flags & 0x8800
    return False


def props(m):
    """{name: [floats]} of a NUD material's properties"""
    return {n: list(v) for n, v in (m.props if m is not None else [])}


def is_dummy(tid):
    """the game's own textures (0x10xxxxxx: shadow / stage maps it makes at run time)"""
    return tid is not None and (tid >> 24) == 0x10


class Material:
    """what the game view needs of one NUD material (its shader's steps, from its flags and properties)"""

    def __init__(self, m):
        self.flags = m.flags if m is not None else 0
        f = self.flags
        self.p = props(m)
        self.effect = (f >> 28) == 0xB
        self.lit = lighting_of(f)
        self.fog = bool(f & 0x10000) and not self.effect        # (no 0xB0... program reads fogParams)
        self.vcol = bool(f & 0x1000)
        self.vcol_clamp = (f >> 28) == 0x9                       # the 0x9... (fighter) programs: sat(2 x a_Color)
        texs = [t['hash'] for t in (m.textures if m is not None else [])]
        self.textures = [t for t in texs if not is_dummy(t)]
        p = self.p
        self.layers = 3 if 'NU_colorSampler3UV' in p else 2 if 'NU_colorSampler2UV' in p else 1
        self.uv_scroll = bool(f & 0x800)
        self.uv_offset = bool(f & 0x100) or self.layers > 1
        self.grass = (f >> 24) in (0xE4, 0xE6) and len(self.textures) >= 2 and self.layers == 1
        self.gain_on_colour = (not self.lit and self.layers == 1 and not self.grass and 'NU_finalColorGain' in p)
        self.reflection = 'NU_reflectionParams' in p and ((f & 0x04) != 0) and len(self.textures) >= 2
        self.diffuse = tuple((p.get('NU_diffuseColor') or [1, 1, 1])[:3]) if not self.effect else (1.0, 1.0, 1.0)
        self.fog_params = tuple((p.get('NU_fogParams') or [0.0, 1.0, 0.0, 0.0])[:4])

    def mode(self):
        """the colour combine: 0 one texture, 1 layers, 2 the grass's two textures"""
        return 2 if self.grass else 1 if self.layers > 1 else 0

    def describe(self):
        bits = ['lit' if self.lit else 'unlit']
        if self.fog:
            bits.append('fog')
        if self.vcol:
            bits.append('vertex colour')
        if self.layers > 1:
            bits.append('%d layers' % self.layers)
        if self.grass:
            bits.append('two textures (grass)')
        if self.reflection:
            bits.append('reflection')
        if self.uv_scroll:
            bits.append('UV scroll')
        elif self.uv_offset:
            bits.append('UV offset')
        return '0x%08X: %s' % (self.flags, ', '.join(bits))


# ---------------------------------------------------------------- the material's values at a frame
def mta_curves(data):
    """{material hash: {property name: [[floats] a frame]}} of a model.mta (every animated property)"""
    import mta
    out = {}
    try:
        m = mta.read(data)
    except Exception:          # noqa: BLE001
        return out
    for mat in m['mats']:
        out[mat['hash']] = {pr['name']: pr['values'] for pr in mat['props'] if pr['values']}
    return out


def value(mat, curves, name, frame, default, loop=True):
    """a property's value at the frame: its MTA curve when it has one, else the material's own"""
    c = (curves or {}).get(name)
    if c:
        n = len(c)
        f = int(frame) % n if loop else min(max(int(frame), 0), n - 1)
        v = list(c[f])
    else:
        v = list(mat.p.get(name) or default)
    v = (v + list(default))[:len(default)] if len(v) < len(default) else v[:len(default)]
    return tuple(float(x) for x in v)


def uv_params(mat, curves, frame, loop=True):
    """[(scale u, scale v, add u, add v)] for the texture layers: uv' = (uv + add) x scale, as the shader does"""
    names = ('NU_colorSamplerUV', 'NU_colorSampler2UV', 'NU_colorSampler3UV')
    if mat.grass:
        names = ('NU_colorSamplerUV', 'NU_normalSamplerBUV', 'NU_colorSampler3UV')
    out = []
    t = int(frame) / 60.0
    for n in names:
        s = value(mat, curves, n, frame, (1.0, 1.0, 0.0, 0.0), loop)
        if mat.uv_scroll:
            add = (s[2] * t, s[3] * t)
        elif mat.uv_offset or n != 'NU_colorSamplerUV':
            add = (s[2], s[3])
        else:
            add = (0.0, 0.0)
        out.append((s[0], s[1], add[0], add[1]))
    return out


def gains(mat, curves, frame, loop=True):
    """(colour gain on the vertex colour rgba, layer gains [3 x rgba])"""
    one = (1.0, 1.0, 1.0, 1.0)
    vc = one
    if mat.gain_on_colour:
        vc = value(mat, curves, 'NU_finalColorGain', frame, one, loop)
    if mat.effect:
        vc = value(mat, curves, 'NU_effColorGain', frame, one, loop)
    if mat.layers > 1 or mat.grass:
        g = [value(mat, curves, 'NU_finalColorGain', frame, one, loop),
             value(mat, curves, 'NU_finalColorGain2', frame, (1.0, 1.0, 1.0, 0.0), loop),
             value(mat, curves, 'NU_finalColorGain3', frame, (1.0, 1.0, 1.0, 0.0), loop)]
    else:
        g = [one, (1.0, 1.0, 1.0, 0.0), (1.0, 1.0, 1.0, 0.0)]
    return vc, g


# ---------------------------------------------------------------- the shader's maths (reference for glgame)
def fog_amount(dist, fog_params):
    """the game's per-vertex fog: smoothstep of the distance between NU_fogParams x and y, clamped to [z, w]"""
    x, y, z, w = fog_params
    t = np.clip((np.asarray(dist, np.float64) - x) / ((y - x) if y != x else 1e-6), 0.0, 1.0)
    s = t * t * (3.0 - 2.0 * t)
    return np.minimum(w, np.maximum(z, s))


def light_terms(normal, ls):
    """(light 1, the rest) rgb of a world normal lit by a light set (lighting.Lights.game_set)"""
    n = np.asarray(normal, np.float64)
    n = n / (np.linalg.norm(n) or 1.0)
    l1 = np.zeros(3)
    rest = np.asarray(ls['ambient'], np.float64).copy()
    for k, (d, c) in enumerate(ls['dirs'][:3]):
        term = np.asarray(c, np.float64) * min(1.0, max(0.0, -float(np.dot(n, d))))
        if k == 0:
            l1 += term
        else:
            rest += term
    return l1, rest


def shade(mat, ls, normal, world_pos, eye, tex=(1.0, 1.0, 1.0, 1.0), vcol=(1.0, 1.0, 1.0, 1.0),
          vc_gain=(1.0, 1.0, 1.0, 1.0)):
    """the colour the game writes (before the picture's division by hdrRange) for one point of a single-texture
    material: tex the texture's rgba (0-1), vcol the vertex colour as the editor stores it (byte / 127)"""
    f = float(fog_amount(np.linalg.norm(np.asarray(eye, np.float64) - np.asarray(world_pos, np.float64)),
                         mat.fog_params)) if mat.fog else 0.0
    c = np.asarray(vcol, np.float64) if mat.vcol else np.ones(4)
    if mat.vcol and mat.vcol_clamp:
        c = np.clip(c, 0.0, 1.0)
    c = c * np.asarray(vc_gain, np.float64)
    k = c[:3] * (1.0 - f)
    rgb = np.asarray(mat.diffuse) * np.asarray(tex[:3], np.float64) * k
    if mat.lit and ls is not None:
        l1, rest = light_terms(normal, ls)
        rgb = rgb * (l1 + rest)
    fog_col = np.asarray(ls['fog'] if ls is not None and ls.get('fog') is not None else (0, 0, 0), np.float64)
    rgb = rgb + fog_col * f
    return np.r_[np.maximum(rgb, 0.0), float(tex[3]) * c[3]]
