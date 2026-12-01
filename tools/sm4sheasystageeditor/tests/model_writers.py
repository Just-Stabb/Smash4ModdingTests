#!/usr/bin/env python3
"""Test models written by the tests themselves: one scene (a platform box with a grass texture, a slope with a plain
stone colour, and a floating drop-through slab) written as OBJ + MTL, COLLADA (Z-up, centimetres, a node
transform), FBX 7.4 binary and ASCII (Z-up, a model translation, per-polygon materials, normals by polygon vertex,
UVs by index) and glTF 2.0 (.gltf with an embedded buffer, .glb).

In the game's frame (Y up) the scene spans x -60..100, y -10..20, z -15..15; the platform's top is y = 0."""
import base64
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TOOLS, 'sm4shclonetool', 'tests'))


def box(x0, x1, y0, y1, z0, z1):
    """8 corners, 6 quads (outward, counter-clockwise seen from outside), per-quad normals"""
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], dtype=np.float64)
    # index = 4 * xi + 2 * yi + zi
    quads = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)),
             ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))]
    return c, quads


def scene():
    """[(name, material, positions [n, 3], polygons [[corner vertex ids]], normals per polygon, uv per corner)]"""
    out = []
    pos, quads = box(-60, 60, -10, 0, -15, 15)
    out.append(('platform', 'grass', pos, [q for q, _n in quads], [n for _q, n in quads],
                [[(0, 0), (1, 0), (1, 1), (0, 1)] for _ in quads]))
    # a wedge: x 60..100, its top rising from y 0 to 20 (5 faces)
    w = np.array([[60, -10, -15], [100, -10, -15], [100, 20, -15], [60, 0, -15],
                  [60, -10, 15], [100, -10, 15], [100, 20, 15], [60, 0, 15]], dtype=np.float64)
    wq = [((0, 3, 2, 1), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)),
          ((1, 2, 6, 5), (1, 0, 0)), ((3, 7, 6, 2), (-0.447, 0.894, 0)), ((0, 4, 7, 3), (-1, 0, 0))]
    out.append(('slope', 'stone', w, [q for q, _n in wq], [n for _q, n in wq],
                [[(0, 0), (1, 0), (1, 1), (0, 1)] for _ in wq]))
    pos, quads = box(-30, 30, 30, 32, -10, 10)
    out.append(('slab', 'grass', pos, [q for q, _n in quads], [n for _q, n in quads],
                [[(0, 0), (1, 0), (1, 1), (0, 1)] for _ in quads]))
    return out


def texture(path):
    from PIL import Image
    a = np.zeros((64, 64, 4), np.uint8)
    a[..., 1] = 160
    a[..., 3] = 255
    a[::8, :, 0] = 200
    a[:, ::8, 2] = 200
    Image.fromarray(a, 'RGBA').save(path)


def write_obj(d):
    os.makedirs(d, exist_ok=True)
    texture(os.path.join(d, 'grass.png'))
    with open(os.path.join(d, 'scene.mtl'), 'w') as f:
        f.write('newmtl grass\nKd 1 1 1\nmap_Kd grass.png\n\nnewmtl stone\nKd 0.5 0.5 0.55\n')
    lines = ['mtllib scene.mtl']
    vo = vt = vn = 0
    for name, mat, pos, polys, nrms, uvs in scene():
        lines.append('o %s' % name)
        lines.append('usemtl %s' % mat)
        lines += ['v %.6f %.6f %.6f' % tuple(p) for p in pos]
        for poly, n, uv in zip(polys, nrms, uvs):
            lines += ['vt %g %g' % t for t in uv]
            lines.append('vn %g %g %g' % n)
            vn += 1
            lines.append('f ' + ' '.join('%d/%d/%d' % (vo + i + 1, vt + k + 1, vn) for k, i in enumerate(poly)))
            vt += len(poly)
        vo += len(pos)
    path = os.path.join(d, 'scene.obj')
    open(path, 'w').write('\n'.join(lines) + '\n')
    return path


def zup(p):
    """a Y-up point as a Z-up file has it"""
    p = np.asarray(p, dtype=np.float64)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def write_dae(d):
    """Z-up, 1 unit = 1 cm (0.01 m): positions x100... no: kept in the scene's units with unit meter 1; a node
    translation (0, 0, 5) Z-up = (0, 5, 0) Y-up is undone by a matrix child"""
    os.makedirs(d, exist_ok=True)
    texture(os.path.join(d, 'grass.png'))
    geoms, nodes = [], []
    for name, mat, pos, polys, nrms, uvs in scene():
        P = zup(pos)
        N = zup(np.array(nrms, dtype=np.float64))
        uv = np.array([t for u in uvs for t in u], dtype=np.float64)
        vcount = ' '.join(str(len(p)) for p in polys)
        pidx = []
        k = 0
        for pi, poly in enumerate(polys):
            for i in poly:
                pidx += [i, pi, k]
                k += 1
        geoms.append(
            '<geometry id="%s-mesh" name="%s"><mesh>'
            '<source id="%s-pos"><float_array id="%s-pos-a" count="%d">%s</float_array><technique_common>'
            '<accessor source="#%s-pos-a" count="%d" stride="3"/></technique_common></source>'
            '<source id="%s-nrm"><float_array id="%s-nrm-a" count="%d">%s</float_array><technique_common>'
            '<accessor source="#%s-nrm-a" count="%d" stride="3"/></technique_common></source>'
            '<source id="%s-uv"><float_array id="%s-uv-a" count="%d">%s</float_array><technique_common>'
            '<accessor source="#%s-uv-a" count="%d" stride="2"/></technique_common></source>'
            '<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>'
            '<polylist material="%s-sym" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/>'
            '<input semantic="NORMAL" source="#%s-nrm" offset="1"/><input semantic="TEXCOORD" source="#%s-uv" '
            'offset="2" set="0"/><vcount>%s</vcount><p>%s</p></polylist></mesh></geometry>' % (
                name, name, name, name, P.size, ' '.join('%g' % x for x in P.ravel()), name, len(P),
                name, name, N.size, ' '.join('%g' % x for x in N.ravel()), name, len(N),
                name, name, uv.size, ' '.join('%g' % x for x in uv.ravel()), name, len(uv),
                name, name, mat, len(polys), name, name, name, vcount, ' '.join(map(str, pidx))))
        nodes.append('<node id="%s" name="%s"><translate>0 0 5</translate><node id="%s-in" name="%s">'
                     '<matrix>1 0 0 0 0 1 0 0 0 0 1 -5 0 0 0 1</matrix><instance_geometry url="#%s-mesh">'
                     '<bind_material><technique_common><instance_material symbol="%s-sym" target="#%s-mat"/>'
                     '</technique_common></bind_material></instance_geometry></node></node>'
                     % (name, name, name, name, name, mat, mat))
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" '
           'version="1.4.1"><asset><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>'
           '<library_images><image id="grass-img"><init_from>grass.png</init_from></image></library_images>'
           '<library_effects><effect id="grass-fx"><profile_COMMON><newparam sid="grass-surf"><surface type="2D">'
           '<init_from>grass-img</init_from></surface></newparam><newparam sid="grass-samp"><sampler2D>'
           '<source>grass-surf</source></sampler2D></newparam><technique sid="c"><lambert><diffuse>'
           '<texture texture="grass-samp" texcoord="UVMap"/></diffuse></lambert></technique></profile_COMMON>'
           '</effect><effect id="stone-fx"><profile_COMMON><technique sid="c"><lambert><diffuse><color>0.5 0.5 0.55 1'
           '</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>'
           '<library_materials><material id="grass-mat" name="grass"><instance_effect url="#grass-fx"/></material>'
           '<material id="stone-mat" name="stone"><instance_effect url="#stone-fx"/></material></library_materials>'
           '<library_geometries>%s</library_geometries><library_visual_scenes><visual_scene id="Scene">%s'
           '</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n'
           % (''.join(geoms), ''.join(nodes)))
    path = os.path.join(d, 'scene.dae')
    open(path, 'w').write(xml)
    return path


def fbx_tree(d):
    """the scene as FBX nodes (Z-up, UnitScaleFactor 1 = cm); each model translated by (0, 0, 5) Z-up with its
    geometry moved back by (0, 0, -5)"""
    from anim_import_test import N, P
    objs, conns = [], []
    nid = [1000]

    def new():
        nid[0] += 1
        return nid[0]
    mats = {}
    for mname, col, tex in (('grass', (1, 1, 1), 'grass.png'), ('stone', (0.5, 0.5, 0.55), None)):
        mid = new()
        mats[mname] = mid
        objs.append(N('Material', [('L', mid), ('NAME', ('Material', mname)), ('S', '')], [
            N('Properties70', [], [P('DiffuseColor', 'Color', '', 'A', *map(float, col))])]))
        if tex:
            tid = new()
            objs.append(N('Texture', [('L', tid), ('NAME', ('Texture', mname + '_tex')), ('S', '')], [
                N('FileName', [('S', 'C:/somewhere/else/' + tex)]), N('RelativeFilename', [('S', tex)])]))
            conns.append(N('C', [('S', 'OP'), ('L', tid), ('L', mid), ('S', 'DiffuseColor')]))
    for name, mat, pos, polys, nrms, uvs in scene():
        P_ = zup(pos) + np.array([0, 0, -5.0])
        pvi = []
        for poly in polys:
            pvi += list(poly[:-1]) + [-poly[-1] - 1]
        nr = []
        for poly, n in zip(polys, nrms):
            nr += list(zup(np.array(n))) * len(poly)
        uvv, uvi = [], []
        for u in uvs:
            for t in u:
                uvi.append(len(uvv) // 2)
                uvv += list(t)
        gid, mid = new(), new()
        geo = N('Geometry', [('L', gid), ('NAME', ('Geometry', name)), ('S', 'Mesh')], [
            N('Vertices', [('d', [float(x) for x in P_.ravel()])]),
            N('PolygonVertexIndex', [('i', pvi)]),
            N('LayerElementNormal', [('I', 0)], [N('MappingInformationType', [('S', 'ByPolygonVertex')]),
                                                 N('ReferenceInformationType', [('S', 'Direct')]),
                                                 N('Normals', [('d', [float(x) for x in nr])])]),
            N('LayerElementUV', [('I', 0)], [N('MappingInformationType', [('S', 'ByPolygonVertex')]),
                                             N('ReferenceInformationType', [('S', 'IndexToDirect')]),
                                             N('UV', [('d', [float(x) for x in uvv])]), N('UVIndex', [('i', uvi)])]),
            N('LayerElementMaterial', [('I', 0)], [N('MappingInformationType', [('S', 'AllSame')]),
                                                   N('ReferenceInformationType', [('S', 'IndexToDirect')]),
                                                   N('Materials', [('i', [0])])])])
        model = N('Model', [('L', mid), ('NAME', ('Model', name)), ('S', 'Mesh')], [
            N('Properties70', [], [P('Lcl Translation', 'Lcl Translation', '', 'A', 0.0, 0.0, 5.0)])])
        objs += [geo, model]
        conns += [N('C', [('S', 'OO'), ('L', gid), ('L', mid)]), N('C', [('S', 'OO'), ('L', mid), ('L', 0)]),
                  N('C', [('S', 'OO'), ('L', mats[mat]), ('L', mid)])]
    gs = N('GlobalSettings', [], [N('Properties70', [], [P('UpAxis', 'int', 'Integer', '', 2),
                                                         P('UpAxisSign', 'int', 'Integer', '', 1),
                                                         P('UnitScaleFactor', 'double', 'Number', '', 1.0)])])
    return [N('FBXHeaderExtension', [], [N('FBXVersion', [('I', 7400)])]), gs, N('Objects', [], objs),
            N('Connections', [], conns)]


def write_fbx(d, binary=True):
    from anim_import_test import write_fbx_binary, write_fbx_ascii
    os.makedirs(d, exist_ok=True)
    texture(os.path.join(d, 'grass.png'))
    path = os.path.join(d, 'scene_%s.fbx' % ('bin' if binary else 'ascii'))
    (write_fbx_binary if binary else write_fbx_ascii)(path, fbx_tree(d))
    return path


def write_gltf(d, glb=False):
    os.makedirs(d, exist_ok=True)
    texture(os.path.join(d, 'grass.png'))
    blob = bytearray()
    views, accs, meshes, nodes = [], [], [], []

    def add(arr, comp, target=None):
        arr = np.ascontiguousarray(arr)
        o = len(blob)
        blob.extend(arr.tobytes())
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': o, 'byteLength': arr.nbytes})
        a = {'bufferView': len(views) - 1, 'componentType': 5126 if arr.dtype == np.float32 else 5125,
             'count': len(arr), 'type': {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3'}[comp]}
        if comp == 3 and arr.dtype == np.float32:
            a['min'], a['max'] = arr.min(0).tolist(), arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1
    for name, mat, pos, polys, nrms, uvs in scene():
        P_, N_, U_, I_ = [], [], [], []
        for poly, n, uv in zip(polys, nrms, uvs):
            base = len(P_)
            for i, t in zip(poly, uv):
                P_.append(pos[i])
                N_.append(n)
                U_.append((t[0], 1.0 - t[1]))          # glTF: v down
            for k in range(1, len(poly) - 1):
                I_ += [base, base + k, base + k + 1]
        prim = {'attributes': {'POSITION': add(np.array(P_, np.float32), 3),
                               'NORMAL': add(np.array(N_, np.float32), 3),
                               'TEXCOORD_0': add(np.array(U_, np.float32), 2)},
                'indices': add(np.array(I_, np.uint32), 1), 'material': 0 if mat == 'grass' else 1}
        meshes.append({'name': name, 'primitives': [prim]})
        nodes.append({'name': name, 'mesh': len(meshes) - 1})
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes,
           'meshes': meshes, 'accessors': accs, 'bufferViews': views,
           'materials': [{'name': 'grass', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}}},
                         {'name': 'stone', 'pbrMetallicRoughness': {'baseColorFactor': [0.5, 0.5, 0.55, 1]}}],
           'textures': [{'source': 0}], 'images': [{'uri': 'grass.png'}]}
    if glb:
        doc['buffers'] = [{'byteLength': len(blob)}]
        js = json.dumps(doc).encode()
        js += b' ' * (-len(js) % 4)
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
        out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
        path = os.path.join(d, 'scene.glb')
        open(path, 'wb').write(out)
    else:
        doc['buffers'] = [{'byteLength': len(blob), 'uri': 'data:application/octet-stream;base64,' +
                           base64.b64encode(bytes(blob)).decode()}]
        path = os.path.join(d, 'scene.gltf')
        open(path, 'w').write(json.dumps(doc))
    return path


# ---------------------------------------------------------------- (1.13) a rigged, animated model
RIG_NODES = [  # (name, parent, rest translation, joint) in the file's frame (Y up)
    ('Base', None, (0.0, 0.0, 0.0), False),
    ('Rig', None, (0.0, 0.0, 0.0), True),
    ('Arm1', 'Rig', (0.0, 10.0, 0.0), True),
    ('Arm2', 'Arm1', (20.0, 0.0, 0.0), True),
    ('Flag', 'Rig', (-30.0, 0.0, 0.0), False),
    ('Bar', None, (0.0, 0.0, 0.0), False),
]
RIG_CLIPS = {'spin': 60, 'wave': 40}       # last frame (60 fps)


def _rot(axis, deg):
    a = np.radians(deg)
    c, s_ = np.cos(a), np.sin(a)
    m = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s_, s_, c
    return m


def rig_anim(clip, f):
    """{node: (translation, (x, y, z) Euler degrees, applied X then Y then Z)} of the animated nodes at frame f"""
    if clip == 'spin':
        return {'Arm1': ((0.0, 10.0, 0.0), (0.0, 0.0, 6.0 * f)),
                'Arm2': ((20.0, 0.0, 0.0), (0.0, 0.0, 30.0 * np.sin(2 * np.pi * f / 60.0)))}
    return {'Arm1': ((0.0, 10.0, 0.0), (30.0 * np.sin(2 * np.pi * f / 80.0), 0.0, 0.0)),
            'Flag': ((-30.0, 5.0 * f / 40.0, 0.0), (0.0, 0.0, 0.0))}


def _local(t, e):
    m = _rot('z', e[2]) @ _rot('y', e[1]) @ _rot('x', e[0])
    m[:3, 3] = t
    return m


def rig_world(clip, f):
    """{node: 4x4 world (file frame, Y up)} at frame f of a clip (None: the rest pose)"""
    an = rig_anim(clip, f) if clip else {}
    out = {}
    for name, par, t, _j in RIG_NODES:
        loc = _local(*an[name]) if name in an else _local(t, (0, 0, 0))
        out[name] = loc if par is None else out[par] @ loc
    return out


def rig_meshes():
    """[(name, node, positions [n, 3] (world at rest), quads, (joint names, ids [n, 4], weights [n, 4]) or None)]"""
    out = []
    pos, quads = box(-40, 40, -10, 0, -10, 10)
    out.append(('Base', 'Base', pos, [q for q, _n in quads], None))
    pos, quads = box(-3, 3, 0, 8, -1, 1)
    out.append(('Flag', 'Flag', pos + [-30.0, 0.0, 0.0], [q for q, _n in quads], None))
    ring = [(8.0, -2.0), (12.0, -2.0), (12.0, 2.0), (8.0, 2.0)]
    pos = np.array([[x, y, z] for x in (0.0, 20.0, 40.0) for y, z in ring])
    quads = []
    for r in range(2):
        for k in range(4):
            a, b = r * 4 + k, r * 4 + (k + 1) % 4
            quads.append((a, b, b + 4, a + 4))
    quads += [(3, 2, 1, 0), (8, 9, 10, 11)]
    ids = np.zeros((12, 4), np.int64)
    w = np.zeros((12, 4))
    for v in range(12):
        r = v // 4
        if r == 0:
            ids[v, 0], w[v, 0] = 0, 1.0
        elif r == 1:
            ids[v, :2], w[v, :2] = (0, 1), (0.5, 0.5)
        else:
            ids[v, 0], w[v, 0] = 1, 1.0
    out.append(('Bar', 'Bar', pos, quads, (['Arm1', 'Arm2'], ids, w)))
    return out


def _tris(quads):
    out = []
    for q in quads:
        for k in range(1, len(q) - 1):
            out += [q[0], q[k], q[k + 1]]
    return out


def write_rig_gltf(d):
    """the rigged model as glTF 2.0 (.glb): a skin (Arm1, Arm2), two animations, a node animation (Flag)"""
    os.makedirs(d, exist_ok=True)
    blob = bytearray()
    views, accs = [], []

    def add(arr, typ, comp=5126):
        arr = np.ascontiguousarray(arr)
        o = len(blob)
        blob.extend(arr.tobytes())
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': o, 'byteLength': arr.nbytes})
        a = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(arr), 'type': typ}
        if typ == 'VEC3' and comp == 5126:
            a['min'], a['max'] = arr.min(0).tolist(), arr.max(0).tolist()
        if typ == 'SCALAR' and comp == 5126:
            a['min'], a['max'] = [float(arr.min())], [float(arr.max())]
        accs.append(a)
        return len(accs) - 1
    names = [n[0] for n in RIG_NODES]
    nodes = []
    for name, par, t, _j in RIG_NODES:
        nodes.append({'name': name, 'translation': list(t)})
    for k, (name, par, _t, _j) in enumerate(RIG_NODES):
        if par:
            nodes[names.index(par)].setdefault('children', []).append(k)
    meshes = []
    rest = rig_world(None, 0)
    for mname, node, pos, quads, skin in rig_meshes():
        k = names.index(node)
        local = np.linalg.inv(rest[node]) if skin is None else np.eye(4)
        p = pos @ local[:3, :3].T + local[:3, 3]
        prim = {'attributes': {'POSITION': add(p.astype(np.float32), 'VEC3')},
                'indices': add(np.array(_tris(quads), np.uint32), 'SCALAR', 5125)}
        if skin is not None:
            prim['attributes']['JOINTS_0'] = add(skin[1].astype(np.uint16), 'VEC4', 5123)
            prim['attributes']['WEIGHTS_0'] = add(skin[2].astype(np.float32), 'VEC4')
            nodes[k]['skin'] = 0
        meshes.append({'name': mname, 'primitives': [prim]})
        nodes[k]['mesh'] = len(meshes) - 1
    js = [names.index('Arm1'), names.index('Arm2')]
    ibm = np.array([np.linalg.inv(rest[names[j]]).T for j in js], np.float32)
    skins = [{'joints': js, 'inverseBindMatrices': add(ibm.reshape(-1, 16), 'MAT4'), 'skeleton': names.index('Rig')}]
    anims = []
    for clip, last in RIG_CLIPS.items():
        times = np.arange(last + 1, dtype=np.float32) / 60.0
        ti = add(times, 'SCALAR')
        samplers, channels = [], []
        an = [rig_anim(clip, f) for f in range(last + 1)]
        for node in an[0]:
            tr = np.array([a[node][0] for a in an], np.float32)
            q = []
            for a in an:
                e = a[node][1]
                m = _rot('z', e[2]) @ _rot('y', e[1]) @ _rot('x', e[0])
                q.append(_quat(m[:3, :3]))
            for path, vals, typ in (('translation', tr, 'VEC3'), ('rotation', np.array(q, np.float32), 'VEC4')):
                samplers.append({'input': ti, 'output': add(vals, typ), 'interpolation': 'LINEAR'})
                channels.append({'sampler': len(samplers) - 1, 'target': {'node': names.index(node), 'path': path}})
        anims.append({'name': clip, 'samplers': samplers, 'channels': channels})
    doc = {'asset': {'version': '2.0'}, 'scene': 0,
           'scenes': [{'nodes': [k for k, n in enumerate(RIG_NODES) if n[1] is None]}], 'nodes': nodes,
           'meshes': meshes, 'skins': skins, 'animations': anims, 'accessors': accs, 'bufferViews': views,
           'materials': [{'name': 'paint', 'pbrMetallicRoughness': {'baseColorFactor': [0.8, 0.4, 0.2, 1]}}]}
    for m in meshes:
        m['primitives'][0]['material'] = 0
    doc['buffers'] = [{'byteLength': len(blob)}]
    js_ = json.dumps(doc).encode()
    js_ += b' ' * (-len(js_) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js_) + 8 + len(blob))
    out += struct.pack('<II', len(js_), 0x4E4F534A) + js_ + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    path = os.path.join(d, 'rig.glb')
    open(path, 'wb').write(out)
    return path


def _quat(r):
    """x y z w of a rotation matrix (w >= 0)"""
    t = np.trace(r)
    if t > 0:
        s_ = np.sqrt(t + 1.0) * 2
        q = [(r[2, 1] - r[1, 2]) / s_, (r[0, 2] - r[2, 0]) / s_, (r[1, 0] - r[0, 1]) / s_, 0.25 * s_]
    else:
        i = int(np.argmax(np.diag(r)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s_ = np.sqrt(1.0 + r[i, i] - r[j, j] - r[k, k]) * 2
        q = [0.0, 0.0, 0.0, (r[k, j] - r[j, k]) / s_]
        q[i] = 0.25 * s_
        q[j] = (r[j, i] + r[i, j]) / s_
        q[k] = (r[k, i] + r[i, k]) / s_
    q = np.array(q)
    return q if q[3] >= 0 else -q


def rig_fbx_tree():
    """the rigged model as FBX nodes (Y up, cm): LimbNode joints, a skin (Deformer / Cluster), a Null + mesh for the
    flag, two takes (AnimationStack) with a key a frame"""
    from anim_import_test import N, P, _curve
    TICKS = 46186158000
    objs, conns = [], []
    nid = [2000]

    def new():
        nid[0] += 1
        return nid[0]
    mat = new()
    objs.append(N('Material', [('L', mat), ('NAME', ('Material', 'paint')), ('S', '')], [
        N('Properties70', [], [P('DiffuseColor', 'Color', '', 'A', 0.8, 0.4, 0.2)])]))
    ids = {}
    for name, par, t, joint in RIG_NODES:
        ids[name] = new()
        objs.append(N('Model', [('L', ids[name]), ('NAME', ('Model', name)), ('S', 'LimbNode' if joint else 'Mesh')], [
            N('Properties70', [], [P('Lcl Translation', 'Lcl Translation', '', 'A', *map(float, t))])]))
        conns.append(N('C', [('S', 'OO'), ('L', ids[name]), ('L', ids[par] if par else 0)]))
    rest = rig_world(None, 0)
    for mname, node, pos, quads, skin in rig_meshes():
        local = np.linalg.inv(rest[node]) if skin is None else np.eye(4)
        p = pos @ local[:3, :3].T + local[:3, 3]
        pvi = []
        for q in quads:
            pvi += list(q[:-1]) + [-q[-1] - 1]
        gid = new()
        objs.append(N('Geometry', [('L', gid), ('NAME', ('Geometry', mname)), ('S', 'Mesh')], [
            N('Vertices', [('d', [float(x) for x in p.ravel()])]), N('PolygonVertexIndex', [('i', pvi)]),
            N('LayerElementMaterial', [('I', 0)], [N('MappingInformationType', [('S', 'AllSame')]),
                                                   N('ReferenceInformationType', [('S', 'IndexToDirect')]),
                                                   N('Materials', [('i', [0])])])]))
        conns += [N('C', [('S', 'OO'), ('L', gid), ('L', ids[node])]), N('C', [('S', 'OO'), ('L', mat), ('L', ids[node])])]
        if skin is not None:
            sk = new()
            objs.append(N('Deformer', [('L', sk), ('NAME', ('Deformer', 'Skin')), ('S', 'Skin')], []))
            conns.append(N('C', [('S', 'OO'), ('L', sk), ('L', gid)]))
            for j, jn in enumerate(skin[0]):
                cl = new()
                vi = [v for v in range(len(p)) for k in range(4) if skin[1][v, k] == j and skin[2][v, k] > 0]
                wv = [float(skin[2][v, k]) for v in range(len(p)) for k in range(4) if skin[1][v, k] == j and
                      skin[2][v, k] > 0]
                objs.append(N('Deformer', [('L', cl), ('NAME', ('SubDeformer', jn)), ('S', 'Cluster')], [
                    N('Indexes', [('i', vi)]), N('Weights', [('d', wv)]),
                    N('Transform', [('d', list(map(float, np.eye(4).T.ravel())))]),
                    N('TransformLink', [('d', list(map(float, rest[jn].T.ravel())))])]))
                conns += [N('C', [('S', 'OO'), ('L', cl), ('L', sk)]), N('C', [('S', 'OO'), ('L', ids[jn]), ('L', cl)])]
    for clip, last in RIG_CLIPS.items():
        st_id, lay_id = new(), new()
        ticks = [f * (TICKS // 60) for f in range(last + 1)]
        objs.append(N('AnimationStack', [('L', st_id), ('NAME', ('AnimStack', clip)), ('S', '')], [
            N('Properties70', [], [P('LocalStart', 'KTime', 'Time', '', ticks[0]),
                                   P('LocalStop', 'KTime', 'Time', '', ticks[-1])])]))
        objs.append(N('AnimationLayer', [('L', lay_id), ('NAME', ('AnimLayer', 'BaseLayer')), ('S', '')], []))
        conns.append(N('C', [('S', 'OO'), ('L', lay_id), ('L', st_id)]))
        an = [rig_anim(clip, f) for f in range(last + 1)]
        for node in an[0]:
            tr = np.array([a[node][0] for a in an])
            eu = np.array([a[node][1] for a in an])
            for prop, vals in (('Lcl Translation', tr), ('Lcl Rotation', eu)):
                cn = new()
                objs.append(N('AnimationCurveNode', [('L', cn), ('NAME', ('AnimCurveNode', prop[4])), ('S', '')], [
                    N('Properties70', [], [P('d|%s' % ax, 'Number', '', 'A', float(vals[0, k]))
                                           for k, ax in enumerate('XYZ')])]))
                conns.append(N('C', [('S', 'OO'), ('L', cn), ('L', lay_id)]))
                conns.append(N('C', [('S', 'OP'), ('L', cn), ('L', ids[node]), ('S', prop)]))
                for k, ax in enumerate('XYZ'):
                    cid = new()
                    objs.append(_curve(cid, ticks, vals[:, k], 'linear'))
                    conns.append(N('C', [('S', 'OP'), ('L', cid), ('L', cn), ('S', 'd|' + ax)]))
    gs = N('GlobalSettings', [], [N('Properties70', [], [
        P('UpAxis', 'int', 'Integer', '', 1), P('UpAxisSign', 'int', 'Integer', '', 1),
        P('UnitScaleFactor', 'double', 'Number', '', 1.0), P('TimeMode', 'enum', '', '', 3)])])
    return [N('FBXHeaderExtension', [], [N('FBXVersion', [('I', 7400)])]), gs, N('Objects', [], objs),
            N('Connections', [], conns)]


def write_rig_fbx(d, binary=True):
    from anim_import_test import write_fbx_binary, write_fbx_ascii
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, 'rig_%s.fbx' % ('bin' if binary else 'ascii'))
    (write_fbx_binary if binary else write_fbx_ascii)(path, rig_fbx_tree())
    return path


def write_rig_dae(d):
    """the rigged model as COLLADA, Z up: matrix nodes, a skin controller, matrix animations in two clips"""
    os.makedirs(d, exist_ok=True)
    Z = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # y-up -> z-up
    Zi = np.linalg.inv(Z)

    def zm(m):
        return Z @ m @ Zi

    def mtx(m):
        return ' '.join('%.9g' % x for x in np.asarray(m).ravel())    # row-major (COLLADA)
    rest = rig_world(None, 0)
    names = [n[0] for n in RIG_NODES]
    geoms, ctrls = [], []
    inst = {}
    for mname, node, pos, quads, skin in rig_meshes():
        local = np.linalg.inv(rest[node]) if skin is None else np.eye(4)
        p = zup(pos @ local[:3, :3].T + local[:3, 3])
        vcount = ' '.join(str(len(q)) for q in quads)
        pidx = ' '.join(str(i) for q in quads for i in q)
        geoms.append('<geometry id="%s-mesh" name="%s"><mesh><source id="%s-pos"><float_array id="%s-pos-a" '
                     'count="%d">%s</float_array><technique_common><accessor source="#%s-pos-a" count="%d" stride="3"/>'
                     '</technique_common></source><vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/>'
                     '</vertices><polylist material="paint-sym" count="%d"><input semantic="VERTEX" source="#%s-vtx" '
                     'offset="0"/><vcount>%s</vcount><p>%s</p></polylist></mesh></geometry>' % (
                         mname, mname, mname, mname, p.size, ' '.join('%g' % x for x in p.ravel()), mname, len(p),
                         mname, mname, len(quads), mname, vcount, pidx))
        mat = ('<bind_material><technique_common><instance_material symbol="paint-sym" target="#paint-mat"/>'
               '</technique_common></bind_material>')
        if skin is None:
            inst[node] = '<instance_geometry url="#%s-mesh">%s</instance_geometry>' % (mname, mat)
            continue
        jn, J, W = skin
        ibm = ' '.join(mtx(np.linalg.inv(zm(rest[j]))) for j in jn)
        wl, vc, vv = [], [], []
        for v in range(len(p)):
            c = 0
            for k in range(4):
                if W[v, k] > 0:
                    vv += [int(J[v, k]), len(wl)]
                    wl.append(float(W[v, k]))
                    c += 1
            vc.append(c)
        ctrls.append('<controller id="%s-skin"><skin source="#%s-mesh"><bind_shape_matrix>%s</bind_shape_matrix>'
                     '<source id="%s-j"><Name_array id="%s-j-a" count="%d">%s</Name_array><technique_common>'
                     '<accessor source="#%s-j-a" count="%d" stride="1"><param name="JOINT" type="name"/></accessor>'
                     '</technique_common></source><source id="%s-ib"><float_array id="%s-ib-a" count="%d">%s'
                     '</float_array><technique_common><accessor source="#%s-ib-a" count="%d" stride="16"/>'
                     '</technique_common></source><source id="%s-w"><float_array id="%s-w-a" count="%d">%s</float_array>'
                     '<technique_common><accessor source="#%s-w-a" count="%d" stride="1"/></technique_common></source>'
                     '<joints><input semantic="JOINT" source="#%s-j"/><input semantic="INV_BIND_MATRIX" source="#%s-ib"/>'
                     '</joints><vertex_weights count="%d"><input semantic="JOINT" source="#%s-j" offset="0"/>'
                     '<input semantic="WEIGHT" source="#%s-w" offset="1"/><vcount>%s</vcount><v>%s</v>'
                     '</vertex_weights></skin></controller>' % (
                         mname, mname, mtx(np.eye(4)), mname, mname, len(jn), ' '.join(jn), mname, len(jn),
                         mname, mname, 16 * len(jn), ibm, mname, len(jn), mname, mname, len(wl),
                         ' '.join('%g' % x for x in wl), mname, len(wl), mname, mname, len(p), mname, mname,
                         ' '.join(map(str, vc)), ' '.join(map(str, vv))))
        inst[node] = '<instance_controller url="#%s-skin"><skeleton>#Rig</skeleton>%s</instance_controller>' % (
            mname, mat)

    def node_xml(name):
        par = [n for n in RIG_NODES if n[0] == name][0]
        loc = zm(rest[name] if par[1] is None else np.linalg.inv(rest[par[1]]) @ rest[name])
        typ = 'JOINT' if par[3] else 'NODE'
        kids = ''.join(node_xml(n[0]) for n in RIG_NODES if n[1] == name)
        return '<node id="%s" name="%s" sid="%s" type="%s"><matrix sid="transform">%s</matrix>%s%s</node>' % (
            name, name, name, typ, mtx(loc), inst.get(name, ''), kids)
    anims, clips = [], []
    for clip, last in RIG_CLIPS.items():
        ids_ = []
        an = [rig_anim(clip, f) for f in range(last + 1)]
        for node in an[0]:
            ms = [zm(_local(*a[node])) for a in an]
            aid = '%s-%s' % (clip, node)
            ids_.append(aid)
            t = ' '.join('%.9g' % (f / 60.0) for f in range(last + 1))
            anims.append('<animation id="%s"><source id="%s-in"><float_array id="%s-in-a" count="%d">%s</float_array>'
                         '<technique_common><accessor source="#%s-in-a" count="%d" stride="1"/></technique_common>'
                         '</source><source id="%s-out"><float_array id="%s-out-a" count="%d">%s</float_array>'
                         '<technique_common><accessor source="#%s-out-a" count="%d" stride="16"/></technique_common>'
                         '</source><source id="%s-ip"><Name_array id="%s-ip-a" count="%d">%s</Name_array>'
                         '<technique_common><accessor source="#%s-ip-a" count="%d" stride="1"/></technique_common>'
                         '</source><sampler id="%s-s"><input semantic="INPUT" source="#%s-in"/>'
                         '<input semantic="OUTPUT" source="#%s-out"/><input semantic="INTERPOLATION" source="#%s-ip"/>'
                         '</sampler><channel source="#%s-s" target="%s/transform"/></animation>' % (
                             aid, aid, aid, last + 1, t, aid, last + 1, aid, aid, 16 * (last + 1),
                             ' '.join(mtx(m) for m in ms), aid, last + 1, aid, aid, last + 1,
                             ' '.join(['LINEAR'] * (last + 1)), aid, last + 1, aid, aid, aid, aid, aid, node))
        clips.append('<animation_clip id="%s" name="%s" start="0" end="%.9g">%s</animation_clip>' % (
            clip, clip, last / 60.0, ''.join('<instance_animation url="#%s"/>' % a for a in ids_)))
    roots = ''.join(node_xml(n[0]) for n in RIG_NODES if n[1] is None)
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" '
           'version="1.4.1"><asset><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>'
           '<library_effects><effect id="paint-fx"><profile_COMMON><technique sid="c"><lambert><diffuse><color>'
           '0.8 0.4 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>'
           '<library_materials><material id="paint-mat" name="paint"><instance_effect url="#paint-fx"/></material>'
           '</library_materials><library_geometries>%s</library_geometries><library_controllers>%s'
           '</library_controllers><library_animations>%s</library_animations><library_animation_clips>%s'
           '</library_animation_clips><library_visual_scenes><visual_scene id="Scene">%s</visual_scene>'
           '</library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (
               ''.join(geoms), ''.join(ctrls), ''.join(anims), ''.join(clips), roots))
    path = os.path.join(d, 'rig.dae')
    open(path, 'w').write(xml)
    return path


def write_rig_all(d):
    return {'glb': write_rig_gltf(d), 'fbx_bin': write_rig_fbx(d, True), 'fbx_ascii': write_rig_fbx(d, False),
            'dae': write_rig_dae(d)}


def write_all(d):
    return {'obj': write_obj(d), 'dae': write_dae(d), 'fbx_bin': write_fbx(d, True), 'fbx_ascii': write_fbx(d, False),
            'gltf': write_gltf(d), 'glb': write_gltf(d, True)}


if __name__ == '__main__':
    print(write_all(sys.argv[1]))
