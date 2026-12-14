using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using MovesetMapper.Core;

namespace MovesetMapper.Fbx
{
    /// <summary>A material of a mesh: its name, diffuse colour and diffuse texture (the PNG / image the FBX names,
    /// found relative to the FBX file; TexturePath null when it isn't there: the mesh is drawn in Diffuse).</summary>
    public class FbxMaterial
    {
        public string Name = "";
        public double[] Diffuse = { 0.8, 0.8, 0.8 };
        public string TextureName;           // as the file gives it (RelativeFilename, else FileName); null: no texture
        public string TexturePath;           // the file found on disk, or null
        public override string ToString() { return Name + (TextureName != null ? " (" + TextureName + (TexturePath == null ? ", missing" : "") + ")" : ""); }
    }

    /// <summary>A skin cluster: the bone (model index) and the control points it moves with their weights;
    /// Offset is the matrix from the mesh's geometry to the bone's bind space (see FbxMeshData.Skin).</summary>
    public class FbxCluster
    {
        public int Bone = -1;
        public int[] Indexes = new int[0];
        public double[] Weights = new double[0];
        public Mat Transform, TransformLink;  // as in the file (null when missing)
        public Mat Offset = Mat.Identity();
        public string Convention = "";       // how Transform reads: "blender" (bone space), "sdk" (mesh world) or "" (unknown)
    }

    /// <summary>A mesh (a Model of type Mesh and its Geometry): control points, the polygon corners (each with its
    /// point and, from the layer elements, its normal and UV), the triangles (n-gons triangulated by ear clipping), the
    /// triangles' materials, the skin clusters and the mesh's bind matrix.</summary>
    public class FbxMeshData
    {
        public string Name;
        public int Model;                    // the mesh model's index in the scene's Models
        public double[] Points = new double[0];          // x y z per control point (geometry space)
        public int[] CornerPoint = new int[0];          // the control point of each polygon corner
        public double[] CornerNormal;                    // x y z per corner (geometry space), or null
        public double[] CornerUV;                        // u v per corner, v down (image rows: 1 - the FBX v), or null
        public int[] Tris = new int[0];                  // 3 corner indices a triangle
        public int[] TriMaterial = new int[0];           // per triangle: an index into Materials (-1: none)
        public int[] TriPolygon = new int[0];            // per triangle: its polygon
        public readonly List<FbxMaterial> Materials = new List<FbxMaterial>();
        public readonly List<FbxCluster> Clusters = new List<FbxCluster>();
        public int Polygons, Ngons;                      // polygon count; polygons with more than 4 corners
        public Mat Geometric = Mat.Identity();           // the mesh model's geometric (object-offset) transform
        public Mat Bind = Mat.Identity();                // the mesh's world at bind time (BindPose, else its rest world)
        public bool Skinned { get { return Clusters.Count > 0; } }
        public int PointCount { get { return Points.Length / 3; } }
        public int TriangleCount { get { return Tris.Length / 3; } }

        // per control point: the clusters (index into Clusters) and weights, built by Prepare()
        public int[][] PointClusters;
        public double[][] PointWeights;

        public void Prepare()
        {
            int n = PointCount;
            var pc = new List<int>[n];
            var pw = new List<double>[n];
            for (int c = 0; c < Clusters.Count; c++)
            {
                var cl = Clusters[c];
                for (int k = 0; k < cl.Indexes.Length && k < cl.Weights.Length; k++)
                {
                    int i = cl.Indexes[k];
                    if (i < 0 || i >= n || cl.Weights[k] == 0) continue;
                    if (pc[i] == null) { pc[i] = new List<int>(4); pw[i] = new List<double>(4); }
                    pc[i].Add(c);
                    pw[i].Add(cl.Weights[k]);
                }
            }
            PointClusters = pc.Select(l => l == null ? new int[0] : l.ToArray()).ToArray();
            PointWeights = pw.Select(l => l == null ? new double[0] : l.ToArray()).ToArray();
        }

        /// <summary>Each control point's blended matrix (geometry -> world, the file's axes) for the models' world
        /// matrices `worlds` (FbxScene.ModelWorlds / ModelWorldsFrom): a skinned point is
        /// sum(w x bone world x cluster Offset) / sum(w) (linear blend skinning; Offset = TransformLink^-1 x the mesh's
        /// bind world x its geometric transform, so a point at the bind pose stays where it was bound); a point no
        /// cluster moves, and every point of an unskinned mesh, follows the mesh model: its world x geometric.</summary>
        public double[][] SkinMatrices(Mat[] worlds)
        {
            if (PointClusters == null) Prepare();
            int n = PointCount;
            var rigid = (worlds[Model] * Geometric).M;
            var cm = new double[Clusters.Count][];
            for (int c = 0; c < Clusters.Count; c++)
            {
                var cl = Clusters[c];
                cm[c] = cl.Bone >= 0 && cl.Bone < worlds.Length ? (worlds[cl.Bone] * cl.Offset).M : rigid;
            }
            var o = new double[n][];
            for (int i = 0; i < n; i++)
            {
                var cs = PointClusters[i];
                if (cs.Length == 0) { o[i] = rigid; continue; }
                if (cs.Length == 1) { o[i] = cm[cs[0]]; continue; }
                var m = new double[12];
                double ws = 0;
                var w = PointWeights[i];
                for (int k = 0; k < cs.Length; k++)
                {
                    var a = cm[cs[k]];
                    for (int j = 0; j < 12; j++) m[j] += w[k] * a[j];
                    ws += w[k];
                }
                if (Math.Abs(ws) > 1e-12 && Math.Abs(ws - 1) > 1e-9) for (int j = 0; j < 12; j++) m[j] /= ws;
                o[i] = m;
            }
            return o;
        }

        /// <summary>The control points posed (the file's axes): see SkinMatrices.</summary>
        public double[] Skin(Mat[] worlds)
        {
            var sm = SkinMatrices(worlds);
            var o = new double[Points.Length];
            for (int i = 0; i < sm.Length; i++)
            {
                var m = sm[i];
                double x = Points[3 * i], y = Points[3 * i + 1], z = Points[3 * i + 2];
                o[3 * i] = m[0] * x + m[1] * y + m[2] * z + m[3];
                o[3 * i + 1] = m[4] * x + m[5] * y + m[6] * z + m[7];
                o[3 * i + 2] = m[8] * x + m[9] * y + m[10] * z + m[11];
            }
            return o;
        }

        public override string ToString() { return string.Format("{0}: {1} points, {2} polygons, {3} triangles, {4} clusters", Name, PointCount, Polygons, TriangleCount, Clusters.Count); }
    }

    /// <summary>Reads the meshes of an FBX scene: geometry, layer elements (normals, UVs, materials; ByPolygonVertex,
    /// ByControlPoint, ByPolygon or AllSame, Direct or IndexToDirect), materials and their diffuse textures, skin
    /// clusters and the BindPose. Cluster matrices: Blender writes Transform = bone bind world^-1 x mesh world and
    /// TransformLink = bone bind world (tools/fbx_write.py, tools/xfbin_to_fbx.py do the same); the FBX SDK writes
    /// Transform = the mesh's world at bind. Both give Offset = TransformLink^-1 x mesh bind world, which is what is
    /// used (TransformLink missing: Transform as Blender's, else the bone's rest world).</summary>
    public static class FbxGeometry
    {
        internal class Ctx
        {
            public FbxScene Scene;
            public Dictionary<long, FbxNode> ById;
            public Dictionary<long, List<long>> Children;      // OO: parent -> children, in connection order
            public List<Tuple<long, long, string>> Ops;         // OP: (child, parent, property)
            public Dictionary<long, int> ModelIndex;
            public string Dir;
            Mat[] rest;
            public Mat[] Rest { get { return rest ?? (rest = Scene.ModelWorlds(null, 0)); } }
        }

        internal static void Read(Ctx c)
        {
            var sc = c.Scene;
            ReadBindPose(c);
            foreach (var m in sc.Models)
            {
                if (m.Type != "Mesh") continue;
                List<long> kids;
                if (!c.Children.TryGetValue(m.Id, out kids)) continue;
                long gid = kids.FirstOrDefault(k => Kind(c, k) == "Geometry" && c.ById[k].Props.Count > 2 && FbxNode.Str(c.ById[k].Props[2]) == "Mesh");
                if (gid == 0) continue;
                try
                {
                    var md = ReadMesh(c, m, c.ById[gid], gid);
                    if (md != null) sc.MeshData.Add(md);
                }
                catch (Exception e) { sc.Notes.Add("mesh " + m.Name + " left out: " + e.Message); }
            }
        }

        static string Kind(Ctx c, long id) { FbxNode n; return c.ById.TryGetValue(id, out n) ? n.Name : null; }

        /// <summary>An FBX matrix (16 numbers, column after column) -> Mat (row-major, column vectors).</summary>
        public static Mat Matrix(double[] a)
        {
            if (a == null || a.Length < 16) return null;
            var m = new Mat();
            for (int r = 0; r < 4; r++) for (int col = 0; col < 4; col++) m[r, col] = a[col * 4 + r];
            return m;
        }

        static void ReadBindPose(Ctx c)
        {
            foreach (var n in c.ById.Values.Where(n => n.Name == "Pose"))
            {
                var t = n.Child("Type");
                if (t == null || t.Props.Count == 0 || FbxNode.Str(t.Props[0]) != "BindPose") continue;
                foreach (var pn in n.ChildrenNamed("PoseNode"))
                {
                    var nd = pn.Child("Node");
                    var mx = pn.Child("Matrix");
                    if (nd == null || mx == null || nd.Props.Count == 0) continue;
                    long id;
                    try { id = FbxNode.Int(nd.Props[0]); } catch (FbxException) { continue; }
                    int mi;
                    var mat = Matrix(mx.Doubles(0));
                    if (mat != null && c.ModelIndex.TryGetValue(id, out mi) && !c.Scene.BindPose.ContainsKey(mi)) c.Scene.BindPose[mi] = mat;
                }
            }
        }

        static double[] Arr(FbxNode n, string name)
        {
            var c = n.Child(name);
            return c == null ? null : c.Doubles(0);
        }

        static string Text(FbxNode n, string name)
        {
            var c = n.Child(name);
            return c == null || c.Props.Count == 0 ? null : FbxNode.Str(c.Props[0]);
        }

        /// <summary>A layer element's values for every corner (comps numbers each), or null.</summary>
        static double[] PerCorner(FbxNode el, string data, string index, int comps, int[] cornerPoint, int[] cornerPoly, int points)
        {
            var d = Arr(el, data);
            if (d == null) return null;
            int[] idx = null;
            var ia = el.Child(index);
            if (ia == null && index.EndsWith("Index")) ia = el.Child(index.Substring(0, index.Length - 5) + "sIndex");   // NormalsIndex / NormalIndex
            if (ia != null) { var l = ia.Longs(0); if (l != null) idx = l.Select(x => (int)x).ToArray(); }
            string map = Text(el, "MappingInformationType") ?? "ByPolygonVertex";
            string refm = Text(el, "ReferenceInformationType") ?? "Direct";
            bool indexed = (refm == "IndexToDirect" || refm == "Index") && idx != null;
            int nc = cornerPoint.Length, nv = d.Length / comps;
            var o = new double[nc * comps];
            for (int k = 0; k < nc; k++)
            {
                int at;
                switch (map)
                {
                    case "ByVertice": case "ByVertex": case "ByControlPoint": at = cornerPoint[k]; break;
                    case "ByPolygon": at = cornerPoly[k]; break;
                    case "AllSame": at = 0; break;
                    default: at = k; break;
                }
                if (indexed) at = at >= 0 && at < idx.Length ? idx[at] : -1;
                if (at < 0 || at >= nv) continue;
                for (int j = 0; j < comps; j++) o[k * comps + j] = d[at * comps + j];
            }
            return o;
        }

        static FbxNode Layer(FbxNode geo, string name)
        {
            // the first element of that kind (index 0 if numbered)
            var els = geo.ChildrenNamed(name).ToList();
            return els.FirstOrDefault(e => e.Props.Count > 0 && FbxNode.Num(e.Props[0]) == 0) ?? els.FirstOrDefault();
        }

        static FbxMeshData ReadMesh(Ctx c, FbxModel m, FbxNode geo, long gid)
        {
            var md = new FbxMeshData { Name = m.Name, Model = m.Index, Geometric = m.Geometric };
            md.Points = Arr(geo, "Vertices") ?? new double[0];
            if (md.Points.Length % 3 != 0) throw new FbxException("Vertices isn't a list of x y z");
            int np = md.Points.Length / 3;
            var pvi = geo.Child("PolygonVertexIndex");
            var raw = pvi == null ? new long[0] : (pvi.Longs(0) ?? new long[0]);
            var cornerPoint = new List<int>(raw.Length);
            var cornerPoly = new List<int>(raw.Length);
            var polyStart = new List<int>();
            int poly = 0;
            bool open = false;
            for (int k = 0; k < raw.Length; k++)
            {
                long v = raw[k];
                bool last = v < 0;
                int pi = (int)(last ? ~v : v);
                if (pi < 0 || pi >= np) throw new FbxException("a polygon names point " + pi + " of " + np);
                if (!open) { polyStart.Add(cornerPoint.Count); open = true; }
                cornerPoint.Add(pi);
                cornerPoly.Add(poly);
                if (last) { poly++; open = false; }
            }
            if (open) poly++;        // an unterminated last polygon
            polyStart.Add(cornerPoint.Count);
            md.CornerPoint = cornerPoint.ToArray();
            md.Polygons = poly;
            var cp = cornerPoly.ToArray();

            var nel = Layer(geo, "LayerElementNormal");
            if (nel != null) md.CornerNormal = PerCorner(nel, "Normals", "NormalsIndex", 3, md.CornerPoint, cp, np);
            var uel = Layer(geo, "LayerElementUV");
            if (uel != null)
            {
                var uv = PerCorner(uel, "UV", "UVIndex", 2, md.CornerPoint, cp, np);
                if (uv != null) for (int k = 1; k < uv.Length; k += 2) uv[k] = 1 - uv[k];
                md.CornerUV = uv;
            }
            int[] polyMat = null;
            var mel = Layer(geo, "LayerElementMaterial");
            if (mel != null)
            {
                var mats = mel.Child("Materials");
                var ml = mats == null ? null : mats.Longs(0);
                if (ml != null && ml.Length > 0)
                {
                    string map = Text(mel, "MappingInformationType") ?? "AllSame";
                    polyMat = new int[poly];
                    for (int p = 0; p < poly; p++) polyMat[p] = (int)(map == "AllSame" ? ml[0] : p < ml.Length ? ml[p] : ml[ml.Length - 1]);
                }
            }

            // triangles
            var tris = new List<int>();
            var tmat = new List<int>();
            var tpoly = new List<int>();
            var pts = new List<double>();
            for (int p = 0; p < poly; p++)
            {
                int s = polyStart[p], e = polyStart[p + 1], n = e - s;
                if (n < 3) continue;
                if (n > 4) md.Ngons++;
                pts.Clear();
                for (int k = s; k < e; k++) { int q = md.CornerPoint[k]; pts.Add(md.Points[3 * q]); pts.Add(md.Points[3 * q + 1]); pts.Add(md.Points[3 * q + 2]); }
                var t = Triangulate(pts.ToArray());
                foreach (int k in t) tris.Add(s + k);
                for (int k = 0; k < t.Count / 3; k++) { tmat.Add(polyMat == null ? 0 : polyMat[p]); tpoly.Add(p); }
            }
            md.Tris = tris.ToArray();
            md.TriMaterial = tmat.ToArray();
            md.TriPolygon = tpoly.ToArray();

            // materials (connected to the mesh model, in connection order)
            List<long> mk;
            c.Children.TryGetValue(m.Id, out mk);
            foreach (var id in (mk ?? new List<long>()).Where(k => Kind(c, k) == "Material"))
                md.Materials.Add(ReadMaterial(c, id));
            if (md.Materials.Count == 0) md.Materials.Add(new FbxMaterial { Name = "(none)" });
            for (int k = 0; k < md.TriMaterial.Length; k++)
                if (md.TriMaterial[k] < 0 || md.TriMaterial[k] >= md.Materials.Count) md.TriMaterial[k] = 0;

            // the bind world: the BindPose's matrix, else the mesh's rest world
            Mat bind;
            var rest = c.Rest[m.Index];
            if (!c.Scene.BindPose.TryGetValue(m.Index, out bind)) bind = rest;
            md.Bind = bind;

            // skin
            List<long> gk;
            c.Children.TryGetValue(gid, out gk);
            foreach (var skid in (gk ?? new List<long>()).Where(k => Kind(c, k) == "Deformer" && c.ById[k].Props.Count > 2 && FbxNode.Str(c.ById[k].Props[2]) == "Skin"))
            {
                List<long> ck;
                c.Children.TryGetValue(skid, out ck);
                foreach (var cid in (ck ?? new List<long>()).Where(k => Kind(c, k) == "Deformer"))
                {
                    var cn = c.ById[cid];
                    var cl = new FbxCluster();
                    var ix = cn.Child("Indexes");
                    cl.Indexes = ix == null ? new int[0] : (ix.Longs(0) ?? new long[0]).Select(x => (int)x).ToArray();
                    cl.Weights = Arr(cn, "Weights") ?? new double[0];
                    cl.Transform = Matrix(Arr(cn, "Transform"));
                    cl.TransformLink = Matrix(Arr(cn, "TransformLink"));
                    List<long> bk;
                    c.Children.TryGetValue(cid, out bk);
                    int bi;
                    var bone = (bk ?? new List<long>()).FirstOrDefault(k => c.ModelIndex.ContainsKey(k));
                    cl.Bone = bone != 0 && c.ModelIndex.TryGetValue(bone, out bi) ? bi : -1;
                    var meshBind = bind * md.Geometric;
                    if (cl.TransformLink != null)
                    {
                        cl.Offset = cl.TransformLink.Inverse() * meshBind;
                        if (cl.Transform != null)
                            cl.Convention = Near(cl.TransformLink * cl.Transform, meshBind) ? "blender" : Near(cl.Transform, meshBind) ? "sdk" : "";
                    }
                    else if (cl.Transform != null) { cl.Offset = cl.Transform; cl.Convention = "blender"; }
                    else if (cl.Bone >= 0)
                    {
                        Mat bb;
                        if (!c.Scene.BindPose.TryGetValue(cl.Bone, out bb)) bb = c.Rest[cl.Bone];
                        cl.Offset = bb.Inverse() * meshBind;
                    }
                    if (cl.Indexes.Length > 0) md.Clusters.Add(cl);
                }
            }
            md.Prepare();
            return md;
        }

        static bool Near(Mat a, Mat b)
        {
            double s = 1e-9;
            for (int i = 0; i < 16; i++) s = Math.Max(s, Math.Abs(b.M[i]));
            for (int i = 0; i < 16; i++) if (Math.Abs(a.M[i] - b.M[i]) > 1e-4 * s) return false;
            return true;
        }

        static readonly string[] DiffuseSlots = { "DiffuseColor", "Diffuse", "BaseColor", "Maya|baseColor", "3dsMax|Parameters|base_color_map" };

        static FbxMaterial ReadMaterial(Ctx c, long id)
        {
            var n = c.ById[id];
            var mat = new FbxMaterial { Name = FbxScene.ObjName(n.Props.Count > 1 ? n.Props[1] : "") };
            var p = FbxScene.Props70Of(n);
            List<object> v;
            if ((p.TryGetValue("DiffuseColor", out v) || p.TryGetValue("Diffuse", out v)) && v.Count >= 3)
                try { mat.Diffuse = new[] { FbxNode.Num(v[0]), FbxNode.Num(v[1]), FbxNode.Num(v[2]) }; } catch (FbxException) { }
            foreach (var slot in DiffuseSlots)
            {
                var tex = c.Ops.FirstOrDefault(o => o.Item2 == id && o.Item3 == slot && Kind(c, o.Item1) == "Texture");
                if (tex == null) continue;
                var tn = c.ById[tex.Item1];
                string name = Text(tn, "RelativeFilename"), abs = Text(tn, "FileName");
                List<long> vk;
                if (c.Children.TryGetValue(tex.Item1, out vk))
                    foreach (var vid in vk.Where(k => Kind(c, k) == "Video"))
                    {
                        var vn = c.ById[vid];
                        name = string.IsNullOrEmpty(name) ? Text(vn, "RelativeFilename") : name;
                        abs = string.IsNullOrEmpty(abs) ? Text(vn, "Filename") : abs;
                    }
                mat.TextureName = !string.IsNullOrEmpty(name) ? name : abs;
                mat.TexturePath = FindTexture(c.Dir, name, abs);
                break;
            }
            return mat;
        }

        /// <summary>Where a texture is: the relative name from the FBX's folder, the absolute name, the file name alone
        /// in the FBX's folder or its tex/ / textures/ folder; null if none exists.</summary>
        public static string FindTexture(string dir, string rel, string abs)
        {
            var tries = new List<string>();
            Func<string, string> norm = s => s.Replace('\\', Path.DirectorySeparatorChar).Replace('/', Path.DirectorySeparatorChar);
            try
            {
                if (!string.IsNullOrEmpty(rel)) tries.Add(Path.IsPathRooted(norm(rel)) ? norm(rel) : Path.Combine(dir ?? "", norm(rel)));
                if (!string.IsNullOrEmpty(abs)) tries.Add(Path.IsPathRooted(norm(abs)) ? norm(abs) : Path.Combine(dir ?? "", norm(abs)));
                foreach (var s in new[] { rel, abs })
                {
                    if (string.IsNullOrEmpty(s)) continue;
                    string f = s.Replace('\\', '/');
                    f = f.Substring(f.LastIndexOf('/') + 1);
                    if (f.Length == 0) continue;
                    tries.Add(Path.Combine(dir ?? "", f));
                    tries.Add(Path.Combine(dir ?? "", "tex", f));
                    tries.Add(Path.Combine(dir ?? "", "textures", f));
                }
            }
            catch (ArgumentException) { }
            foreach (var t in tries)
                try { if (File.Exists(t)) return Path.GetFullPath(t); } catch (Exception) { }
            return null;
        }

        // ------------------------------------------------------------ triangulation
        /// <summary>A polygon's triangles (indices into its corners, 3 a triangle): a triangle as it is, larger
        /// polygons (quads and n-gons, convex or not) by ear clipping in the polygon's plane (its Newell normal); a
        /// degenerate rest falls back to a fan.</summary>
        public static List<int> Triangulate(double[] xyz)
        {
            int n = xyz.Length / 3;
            var o = new List<int>(3 * Math.Max(0, n - 2));
            if (n < 3) return o;
            if (n == 3) { o.Add(0); o.Add(1); o.Add(2); return o; }
            // Newell normal -> the plane to work in
            double nx = 0, ny = 0, nz = 0;
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                double x0 = xyz[3 * i], y0 = xyz[3 * i + 1], z0 = xyz[3 * i + 2], x1 = xyz[3 * j], y1 = xyz[3 * j + 1], z1 = xyz[3 * j + 2];
                nx += (y0 - y1) * (z0 + z1); ny += (z0 - z1) * (x0 + x1); nz += (x0 - x1) * (y0 + y1);
            }
            double ax = Math.Abs(nx), ay = Math.Abs(ny), az = Math.Abs(nz);
            int drop = ax >= ay && ax >= az ? 0 : ay >= az ? 1 : 2;
            int u = drop == 0 ? 1 : 0, v = drop == 2 ? 1 : 2;
            double sign = drop == 0 ? nx : drop == 1 ? ny : nz;
            // (dropping Y flips the handedness of (Z, X) -> (X, Z))
            if (drop == 1) sign = -sign;
            var px = new double[n];
            var py = new double[n];
            for (int i = 0; i < n; i++) { px[i] = xyz[3 * i + u]; py[i] = xyz[3 * i + v]; }
            if (sign < 0) for (int i = 0; i < n; i++) py[i] = -py[i];       // counter-clockwise in (px, py)
            var idx = Enumerable.Range(0, n).ToList();
            int guard = 0;
            while (idx.Count > 3 && guard++ < 4 * n * n)
            {
                int m = idx.Count;
                bool clipped = false;
                for (int k = 0; k < m; k++)
                {
                    int a = idx[(k + m - 1) % m], b = idx[k], cc = idx[(k + 1) % m];
                    double cross = (px[b] - px[a]) * (py[cc] - py[a]) - (py[b] - py[a]) * (px[cc] - px[a]);
                    if (cross <= 1e-12 * (1 + Math.Abs(px[a]) + Math.Abs(py[a]))) continue;      // reflex or flat
                    bool inside = false;
                    for (int q = 0; q < m && !inside; q++)
                    {
                        int pi = idx[q];
                        if (pi == a || pi == b || pi == cc) continue;
                        if (px[pi] == px[a] && py[pi] == py[a] || px[pi] == px[b] && py[pi] == py[b] || px[pi] == px[cc] && py[pi] == py[cc]) continue;
                        inside = InTri(px[pi], py[pi], px[a], py[a], px[b], py[b], px[cc], py[cc]);
                    }
                    if (inside) continue;
                    o.Add(a); o.Add(b); o.Add(cc);
                    idx.RemoveAt(k);
                    clipped = true;
                    break;
                }
                if (!clipped) break;
            }
            // the rest: one triangle, or a fan when no ear was found (degenerate)
            for (int k = 1; k + 1 < idx.Count; k++) { o.Add(idx[0]); o.Add(idx[k]); o.Add(idx[k + 1]); }
            return o;
        }

        static bool InTri(double x, double y, double ax, double ay, double bx, double by, double cx, double cy)
        {
            double d1 = (bx - ax) * (y - ay) - (by - ay) * (x - ax);
            double d2 = (cx - bx) * (y - by) - (cy - by) * (x - bx);
            double d3 = (ax - cx) * (y - cy) - (ay - cy) * (x - cx);
            return d1 >= 0 && d2 >= 0 && d3 >= 0;
        }
    }
}
