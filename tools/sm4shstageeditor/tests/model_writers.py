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


def write_all(d):
    return {'obj': write_obj(d), 'dae': write_dae(d), 'fbx_bin': write_fbx(d, True), 'fbx_ascii': write_fbx(d, False),
            'gltf': write_gltf(d), 'glb': write_gltf(d, True)}


if __name__ == '__main__':
    print(write_all(sys.argv[1]))
