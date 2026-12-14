using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using MovesetMapper.Core;

namespace MovesetMapper.Fbx
{
    /// <summary>An AnimationCurve: key times (seconds) and values, and each key's attributes (interpolation, slopes,
    /// weights, TCB). A port of tools/sm4shclonetool's anim_import.FbxCurve: constant (0x02; 0x100 = the next key's
    /// value), linear (0x04), cubic (0x08: a Bezier in time from the right slope and the next key's left slope, per
    /// second, with the weights of KeyAttrDataFloat[2] when 0x01000000 / 0x02000000 are set, else 1/3), TCB (0x200);
    /// before / after the keys the end values.</summary>
    public class FbxCurve
    {
        public readonly double[] T, V;
        readonly long[] flags;
        readonly double[] rs, ls, wr, wl;
        readonly double[,] tcb;
        public readonly double Default;
        public readonly List<string> Kinds = new List<string>();

        public const double Ticks = 46186158000.0;

        public FbxCurve(FbxNode node)
        {
            var times = Array(node, "KeyTime");
            var vals = Array(node, "KeyValueFloat");
            if (vals.Length == 0) vals = Array(node, "KeyValueDouble");
            if (times.Length != vals.Length)
                throw new FbxException("a curve has " + times.Length + " key times and " + vals.Length + " values");
            int n = times.Length;
            T = times.Select(t => t / Ticks).ToArray();
            V = vals;
            var dn = node.Child("Default");
            Default = dn != null && dn.Props.Count > 0 ? FbxNode.Num(dn.Props[0]) : n > 0 ? V[0] : 0.0;
            var fl = Array(node, "KeyAttrFlags").Select(x => (long)Math.Round(x)).ToList();
            if (fl.Count == 0) fl.Add(4);
            var data = Array(node, "KeyAttrDataFloat").ToList();
            var refs = Array(node, "KeyAttrRefCount").Select(x => (int)Math.Round(x)).ToList();
            if (refs.Count == 0) refs.Add(n);
            var idx = new List<int>();
            for (int a = 0; a < refs.Count; a++) for (int c = 0; c < refs[a]; c++) idx.Add(a);
            while (idx.Count < n) idx.Add(fl.Count - 1);
            if (idx.Count > n) idx.RemoveRange(n, idx.Count - n);
            for (int i = 0; i < idx.Count; i++) idx[i] = Math.Min(idx[i], fl.Count - 1);
            while (data.Count < 4 * fl.Count) data.Add(0.0);
            flags = new long[n]; rs = new double[n]; ls = new double[n]; wr = new double[n]; wl = new double[n];
            tcb = new double[n, 3];
            for (int k = 0; k < n; k++)
            {
                int i = idx[k];
                flags[k] = fl[i];
                rs[k] = data[4 * i];
                ls[k] = data[4 * i + 1];
                double x = data[4 * i + 2];
                long wb;
                if (x == Math.Floor(x) && Math.Abs(x) >= 1) wb = (long)x & 0xFFFFFFFFL;
                else wb = BitConverter.ToUInt32(BitConverter.GetBytes((float)x), 0);
                wr[k] = (flags[k] & 0x01000000) != 0 ? (wb & 0xFFFF) / 9999.0 : 1 / 3.0;
                wl[k] = (flags[k] & 0x02000000) != 0 ? ((wb >> 16) & 0xFFFF) / 9999.0 : 1 / 3.0;
                for (int c = 0; c < 3; c++) tcb[k, c] = data[4 * i + c];
            }
            for (int k = 1; k < n; k++)
                if (T[k] < T[k - 1]) throw new FbxException("a curve's key times go backwards");
            for (int k = 0; k < Math.Max(n - 1, 0); k++)
            {
                string kind = (flags[k] & 2) != 0 ? "constant" : (flags[k] & 8) != 0 ? "cubic" : "linear";
                if (!Kinds.Contains(kind)) Kinds.Add(kind);
            }
            Kinds.Sort(StringComparer.Ordinal);
            if (Kinds.Contains("cubic")) Slopes();
        }

        static double[] Array(FbxNode node, string name)
        {
            var c = node.Child(name);
            if (c == null || c.Props.Count == 0) return new double[0];
            return c.Doubles(0) ?? new double[0];
        }

        double[] srs, sls;

        /// <summary>The right slope and the next key's left slope of each key; TCB keys get Kochanek-Bartels tangents.</summary>
        void Slopes()
        {
            int n = T.Length;
            srs = (double[])rs.Clone();
            sls = (double[])ls.Clone();
            for (int i = 0; i < n; i++)
            {
                if ((flags[i] & 0x200) == 0) continue;
                double ten = tcb[i, 0], con = tcb[i, 1], bia = tcb[i, 2];
                foreach (var js in new[] { new { j = i, r = true }, new { j = i + 1, r = false } })
                {
                    int j = js.j;
                    double d;
                    if (j <= 0 || j >= n - 1)
                    {
                        int a = Math.Max(j - 1, 0), b = Math.Min(j + 1, n - 1);
                        d = (V[b] - V[a]) / Math.Max(T[b] - T[a], 1e-12);
                    }
                    else
                    {
                        double d0 = (V[j] - V[j - 1]) / Math.Max(T[j] - T[j - 1], 1e-12);
                        double d1 = (V[j + 1] - V[j]) / Math.Max(T[j + 1] - T[j], 1e-12);
                        d = js.r ? (1 - ten) * ((1 + bia) * (1 - con) * d0 + (1 - bia) * (1 + con) * d1) / 2
                                 : (1 - ten) * ((1 + bia) * (1 + con) * d0 + (1 - bia) * (1 - con) * d1) / 2;
                    }
                    if (js.r) srs[i] = d; else sls[i] = d;
                }
            }
        }

        /// <summary>The value at a time (seconds).</summary>
        public double Eval(double time)
        {
            int n = T.Length;
            if (n == 0) return Default;
            if (n == 1) return V[0];
            if (time <= T[0]) return V[0];
            if (time >= T[n - 1]) return V[n - 1];
            // the last key at or before the time (searchsorted right - 1), clamped to [0, n - 2]
            int lo = 0, hi = n;
            while (lo < hi) { int mid = (lo + hi) / 2; if (T[mid] <= time) lo = mid + 1; else hi = mid; }
            int i = Math.Min(Math.Max(lo - 1, 0), n - 2);
            double t0 = T[i], t1 = T[i + 1], v0 = V[i], v1 = V[i + 1];
            double dt = Math.Max(t1 - t0, 1e-12);
            double u = Math.Min(Math.Max((time - t0) / dt, 0.0), 1.0);
            long f = flags[i];
            if ((f & 2) != 0) return (f & 0x100) != 0 ? v1 : v0;
            if ((f & 8) != 0)
            {
                double x1 = wr[i], x2 = 1 - wl[i];
                double y1 = v0 + srs[i] * wr[i] * dt, y2 = v1 - sls[i] * wl[i] * dt;
                double a = 0, b = 1;
                for (int k = 0; k < 48; k++)
                {
                    double s0 = (a + b) / 2;
                    double x = 3 * (1 - s0) * (1 - s0) * s0 * x1 + 3 * (1 - s0) * s0 * s0 * x2 + s0 * s0 * s0;
                    if (x < u) a = s0; else b = s0;
                }
                double s = (a + b) / 2;
                return (1 - s) * (1 - s) * (1 - s) * v0 + 3 * (1 - s) * (1 - s) * s * y1 + 3 * (1 - s) * s * s * y2 + s * s * s * v1;
            }
            return v0 + (v1 - v0) * u;
        }
    }

    /// <summary>A Model node: its rest (static) transform properties and where it sits in the hierarchy.</summary>
    public class FbxModel
    {
        public long Id;
        public string Name, Type;
        public int Index;
        public int Parent = -1;              // index into the scene's Models
        public bool IsBone;
        public int BoneIndex = -1;           // index into the scene's Bones
        public int BoneParent = -1;          // the nearest bone ancestor (index into Bones)
        public int Depth;                    // bone depth (0 for a top bone)
        public Vec3 T, R, S = Vec3.One;
        public string Order = "XYZ";
        public int OrderCode;
        public Mat Pre = Mat.Identity(), PostInv = Mat.Identity();
        public Mat Geometric = Mat.Identity();     // GeometricTranslation / Rotation / Scaling (the object offset; meshes)
        public Vec3 ROffset, RPivot, SOffset, SPivot;
        public bool HasPivots;
        public Mat Rest;

        /// <summary>local = T Roff Rp Rpre R Rpost^-1 Rp^-1 Soff Sp S Sp^-1 (the FBX SDK's order)</summary>
        public Mat Build(Vec3 t, Vec3 r, Vec3 s)
        {
            var rot = Pre * Mat.Euler(r, Order) * PostInv;
            return Mat.Translation(t) * Mat.Translation(ROffset + RPivot) * rot * Mat.Translation(SOffset + SPivot - RPivot) *
                   Mat.Scaling(s) * Mat.Translation(-SPivot);
        }

        public override string ToString() { return Name + " (" + Type + ")"; }
    }

    /// <summary>An animation stack (take): its span and the curves that move each model.</summary>
    public class FbxClip
    {
        public string Name;
        public double Start, Stop;           // seconds
        public double Fps;
        public int Frames;                   // round((Stop - Start) x Fps) + 1
        public double StartFrame { get { return Start * Fps; } }
        public int CurveCount;
        public readonly List<string> KeyKinds = new List<string>();
        public readonly List<string> Notes = new List<string>();
        /// <summary>model index -> [property (0 translation, 1 rotation, 2 scaling)][axis] curve or null</summary>
        public readonly Dictionary<int, FbxCurve[][]> Channels = new Dictionary<int, FbxCurve[][]>();

        /// <summary>The time (seconds) of a clip frame (0 = the stack's start).</summary>
        public double Time(double frame) { return Start + frame / Fps; }

        public bool Animates(int model) { return Channels.ContainsKey(model); }

        public string Label { get { return string.Format(CultureInfo.InvariantCulture, "{0} ({1} frames, {2:0.##} fps)", Name, Frames, Fps); } }
    }

    /// <summary>An FBX scene as the Mapper reads it: the skeleton (bones, parents, rest transforms), every animation
    /// stack as a clip, the mesh names. A port of the readers in tools/fbx_bin.py, tools/fbx_anim.py and
    /// tools/sm4shclonetool's anim_import.read_fbx (docs/fbx-animations.md, docs/sm4shclonetool.md "2.1").</summary>
    public class FbxScene
    {
        public string Path;
        public int Version;
        public string Kind;                  // "binary" / "ascii"
        public double Fps = 30;
        public int UpAxis = 1, UpSign = 1, FrontAxis = 2, FrontSign = 1, CoordAxis = 0, CoordSign = 1;
        public double UnitScale = 1;         // UnitScaleFactor: centimetres a file unit
        public readonly List<FbxModel> Models = new List<FbxModel>();
        public readonly List<FbxModel> Bones = new List<FbxModel>();
        public readonly List<string> Meshes = new List<string>();
        /// <summary>The meshes' geometry, materials and skins (FbxGeometry).</summary>
        public readonly List<FbxMeshData> MeshData = new List<FbxMeshData>();
        /// <summary>The BindPose's world matrices, by model index.</summary>
        public readonly Dictionary<int, Mat> BindPose = new Dictionary<int, Mat>();
        public readonly List<FbxClip> Clips = new List<FbxClip>();
        public readonly List<string> Notes = new List<string>();
        public string Signature;

        public static readonly Dictionary<int, double> TimeModes = new Dictionary<int, double>
        {
            {0, 30}, {1, 120}, {2, 100}, {3, 60}, {4, 50}, {5, 48}, {6, 30}, {7, 30}, {8, 29.97}, {9, 29.97}, {10, 25},
            {11, 24}, {12, 1000}, {13, 23.976}, {15, 96}, {16, 72}, {17, 59.94}, {18, 119.88},
        };
        static readonly string[] Orders = { "XYZ", "XZY", "YZX", "YXZ", "ZXY", "ZYX", "XYZ" };
        static readonly string[] BoneKinds = { "LimbNode", "Limb", "Root" };
        static readonly string[] Props = { "Lcl Translation", "Lcl Rotation", "Lcl Scaling" };

        public FbxModel Bone(string name) { return Bones.FirstOrDefault(b => b.Name == name); }
        public FbxClip Clip(string name) { return Clips.FirstOrDefault(c => c.Name == name); }

        /// <summary>A model's name: "Name\0\x01Class" (binary) or "Class::Name" (ASCII) -> Name.</summary>
        public static string ObjName(object raw)
        {
            string s = FbxNode.Str(raw);
            int i = s.IndexOf("\0\x01", StringComparison.Ordinal);
            if (i >= 0) return s.Substring(0, i);
            i = s.IndexOf("::", StringComparison.Ordinal);
            if (i >= 0) return s.Substring(i + 2);
            return s;
        }

        public static Dictionary<string, List<object>> Props70Of(FbxNode node) { return Props70(node); }

        static Dictionary<string, List<object>> Props70(FbxNode node)
        {
            var o = new Dictionary<string, List<object>>();
            if (node == null) return o;
            foreach (var p70 in node.ChildrenNamed("Properties70"))
                foreach (var p in p70.Children)
                    if (p.Name == "P" && p.Props.Count > 0)
                        o[FbxNode.Str(p.Props[0])] = p.Props.Skip(4).ToList();
            return o;
        }

        static double Scalar(Dictionary<string, List<object>> p, string key, double dflt)
        {
            List<object> v;
            if (!p.TryGetValue(key, out v) || v.Count == 0) return dflt;
            try { return FbxNode.Num(v[0]); } catch (FbxException) { return dflt; }
        }

        static bool Has(Dictionary<string, List<object>> p, string key)
        {
            List<object> v;
            return p.TryGetValue(key, out v) && v.Count > 0;
        }

        static Vec3 Vec(Dictionary<string, List<object>> p, string key, Vec3 dflt)
        {
            List<object> v;
            if (!p.TryGetValue(key, out v) || v.Count < 3) return dflt;
            try { return new Vec3(FbxNode.Num(v[0]), FbxNode.Num(v[1]), FbxNode.Num(v[2])); }
            catch (FbxException) { return dflt; }
        }

        public static string RigSignature(IEnumerable<string> names)
        {
            var sorted = names.ToList();
            sorted.Sort(StringComparer.Ordinal);
            using (var sha = SHA1.Create())
            {
                var h = sha.ComputeHash(Encoding.UTF8.GetBytes(string.Join("\n", sorted)));
                return string.Concat(h.Take(8).Select(b => b.ToString("x2")));
            }
        }

        public static FbxScene Load(string path)
        {
            var doc = FbxDocument.Load(path);
            try { return FromDocument(doc, path); }
            catch (FbxException e) { throw new FbxException(System.IO.Path.GetFileName(path) + ": " + e.Message); }
        }

        public static FbxScene FromDocument(FbxDocument doc, string path)
        {
            var sc = new FbxScene { Path = path, Version = doc.Version, Kind = doc.Kind };
            if (doc.Version != 0 && doc.Version < 7000)
                throw new FbxException(string.Format("FBX {0}.{1}: the Mapper reads FBX 7 (export as FBX 7.4 or 7.5)", doc.Version / 1000, doc.Version % 1000 / 100));
            var gs = Props70(doc.Top("GlobalSettings"));
            sc.UpAxis = (int)Scalar(gs, "UpAxis", 1); sc.UpSign = (int)Scalar(gs, "UpAxisSign", 1);
            sc.FrontAxis = (int)Scalar(gs, "FrontAxis", 2); sc.FrontSign = (int)Scalar(gs, "FrontAxisSign", 1);
            sc.CoordAxis = (int)Scalar(gs, "CoordAxis", 0); sc.CoordSign = (int)Scalar(gs, "CoordAxisSign", 1);
            sc.UnitScale = Scalar(gs, "UnitScaleFactor", 1);
            int tm = (int)Scalar(gs, "TimeMode", 0);
            double fps;
            sc.Fps = tm == 14 ? Scalar(gs, "CustomFrameRate", 30) : TimeModes.TryGetValue(tm, out fps) ? fps : 30;
            if (sc.Fps <= 0) sc.Fps = 30;

            // the Model property template (Definitions)
            var tmpl = new Dictionary<string, List<object>>();
            var defs = doc.Top("Definitions");
            if (defs != null)
                foreach (var ot in defs.ChildrenNamed("ObjectType"))
                    if (ot.Props.Count > 0 && FbxNode.Str(ot.Props[0]) == "Model")
                        foreach (var pt in ot.ChildrenNamed("PropertyTemplate"))
                            foreach (var kv in Props70(pt)) tmpl[kv.Key] = kv.Value;

            var objects = doc.Top("Objects");
            var connections = doc.Top("Connections");
            if (objects == null || connections == null) throw new FbxException("no Objects / Connections (not an FBX 7 scene)");
            var objs = objects.Children.Where(n => n.Props.Count > 0).ToList();
            var byId = new Dictionary<long, FbxNode>();
            foreach (var n in objs)
            {
                long id;
                try { id = FbxNode.Int(n.Props[0]); } catch (FbxException) { continue; }
                if (!byId.ContainsKey(id)) byId[id] = n;
            }
            Func<long, string> kindOf = id => { FbxNode n; return byId.TryGetValue(id, out n) ? n.Name : null; };
            var conns = new List<List<object>>();
            foreach (var c in connections.Children)
                if (c.Name == "C" && c.Props.Count >= 3) conns.Add(c.Props);

            // models
            var modelIndex = new Dictionary<long, int>();
            foreach (var kv in byId)
            {
                if (kv.Value.Name != "Model") continue;
                var n = kv.Value;
                var p = new Dictionary<string, List<object>>(tmpl);
                foreach (var e in Props70(n)) p[e.Key] = e.Value;
                var m = new FbxModel
                {
                    Id = kv.Key, Name = ObjName(n.Props.Count > 1 ? n.Props[1] : ""), Type = n.Props.Count > 2 ? FbxNode.Str(n.Props[2]) : "",
                    Index = sc.Models.Count,
                    T = Vec(p, "Lcl Translation", Vec3.Zero), R = Vec(p, "Lcl Rotation", Vec3.Zero), S = Vec(p, "Lcl Scaling", Vec3.One),
                };
                m.OrderCode = (int)Scalar(p, "RotationOrder", 0);
                m.Order = m.OrderCode >= 0 && m.OrderCode < Orders.Length ? Orders[m.OrderCode] : "XYZ";
                m.Pre = Mat.Euler(Vec(p, "PreRotation", Vec3.Zero));
                m.PostInv = Mat.Euler(Vec(p, "PostRotation", Vec3.Zero)).Transposed3();
                m.ROffset = Vec(p, "RotationOffset", Vec3.Zero); m.RPivot = Vec(p, "RotationPivot", Vec3.Zero);
                m.SOffset = Vec(p, "ScalingOffset", Vec3.Zero); m.SPivot = Vec(p, "ScalingPivot", Vec3.Zero);
                m.HasPivots = m.ROffset.Length + m.RPivot.Length + m.SOffset.Length + m.SPivot.Length > 0;
                if (Has(p, "GeometricTranslation") || Has(p, "GeometricRotation") || Has(p, "GeometricScaling"))
                    m.Geometric = Mat.Translation(Vec(p, "GeometricTranslation", Vec3.Zero)) * Mat.Euler(Vec(p, "GeometricRotation", Vec3.Zero)) *
                                  Mat.Scaling(Vec(p, "GeometricScaling", Vec3.One));
                if ((int)Scalar(p, "InheritType", 1) != 1)
                    sc.Notes.Add(m.Name + ": InheritType " + (int)Scalar(p, "InheritType", 1) + " read as RSrs (1)");
                m.Rest = m.Build(m.T, m.R, m.S);
                modelIndex[kv.Key] = m.Index;
                sc.Models.Add(m);
            }

            // hierarchy, clusters, the children of each object
            var clusters = new HashSet<long>(byId.Where(kv => kv.Value.Name == "Deformer" && kv.Value.Props.Count > 2 &&
                                                               FbxNode.Str(kv.Value.Props[2]) == "Cluster").Select(kv => kv.Key));
            var linked = new HashSet<int>();
            var children = new Dictionary<long, List<long>>();
            foreach (var c in conns)
            {
                string how = FbxNode.Str(c[0]);
                long a, b;
                try { a = FbxNode.Int(c[1]); b = FbxNode.Int(c[2]); } catch (FbxException) { continue; }
                if (how != "OO") continue;
                int ia, ib;
                if (modelIndex.TryGetValue(a, out ia) && modelIndex.TryGetValue(b, out ib)) sc.Models[ia].Parent = ib;
                if (modelIndex.TryGetValue(a, out ia) && clusters.Contains(b)) linked.Add(ia);
                List<long> l;
                if (!children.TryGetValue(b, out l)) children[b] = l = new List<long>();
                l.Add(a);
            }
            foreach (var m in sc.Models)
            {
                if (BoneKinds.Contains(m.Type) || linked.Contains(m.Index))
                {
                    m.IsBone = true;
                    m.BoneIndex = sc.Bones.Count;
                    sc.Bones.Add(m);
                }
                if (m.Type == "Mesh") sc.Meshes.Add(m.Name);
            }
            sc.Meshes.Sort(StringComparer.Ordinal);
            foreach (var b in sc.Bones)
            {
                int p = b.Parent;
                var seen = new HashSet<int>();
                while (p >= 0 && !sc.Models[p].IsBone && seen.Add(p)) p = sc.Models[p].Parent;
                b.BoneParent = p >= 0 && sc.Models[p].IsBone ? sc.Models[p].BoneIndex : -1;
            }
            foreach (var b in sc.Bones)
            {
                int d = 0, p = b.BoneParent;
                while (p >= 0 && d < 1000) { d++; p = sc.Bones[p].BoneParent; }
                b.Depth = d;
            }
            // a parent loop would make World() recurse forever: cut it
            foreach (var m in sc.Models)
            {
                var seen = new HashSet<int> { m.Index };
                int p = m.Parent;
                while (p >= 0)
                {
                    if (!seen.Add(p)) { sc.Notes.Add(m.Name + ": a parent loop, cut"); m.Parent = -1; break; }
                    p = sc.Models[p].Parent;
                }
            }
            sc.Signature = RigSignature(sc.Bones.Select(b => b.Name));

            // meshes: geometry, materials, skins
            var ops = new List<Tuple<long, long, string>>();
            foreach (var c in conns)
            {
                if (FbxNode.Str(c[0]) != "OP" || c.Count < 4) continue;
                try { ops.Add(Tuple.Create(FbxNode.Int(c[1]), FbxNode.Int(c[2]), FbxNode.Str(c[3]))); } catch (FbxException) { }
            }
            FbxGeometry.Read(new FbxGeometry.Ctx { Scene = sc, ById = byId, Children = children, Ops = ops, ModelIndex = modelIndex,
                                                   Dir = path == null ? "" : System.IO.Path.GetDirectoryName(System.IO.Path.GetFullPath(path)) });

            // clips: every animation stack
            var curveCache = new Dictionary<long, FbxCurve>();
            Func<long, FbxCurve> curve = id =>
            {
                FbxCurve cv;
                if (!curveCache.TryGetValue(id, out cv)) curveCache[id] = cv = new FbxCurve(byId[id]);
                return cv;
            };
            foreach (var st in objs.Where(n => n.Name == "AnimationStack"))
            {
                long sid = FbxNode.Int(st.Props[0]);
                var clip = new FbxClip { Name = ObjName(st.Props.Count > 1 ? st.Props[1] : ""), Fps = sc.Fps };
                List<long> kids;
                children.TryGetValue(sid, out kids);
                kids = kids ?? new List<long>();
                var layers = kids.Where(k => kindOf(k) == "AnimationLayer").ToList();
                var cnodes = new HashSet<long>();
                for (int k = 0; k < layers.Count; k++)
                {
                    List<long> lk;
                    children.TryGetValue(layers[k], out lk);
                    var cn = (lk ?? new List<long>()).Where(x => kindOf(x) == "AnimationCurveNode").ToList();
                    if (k == 0) foreach (var x in cn) cnodes.Add(x);
                    else if (cn.Count > 0) { clip.Notes.Add(layers.Count + " animation layers: the first is read"); break; }
                }
                if (layers.Count == 0)
                    foreach (var x in kids.Where(x => kindOf(x) == "AnimationCurveNode")) cnodes.Add(x);
                var chan = new Dictionary<int, Dictionary<string, long>>();
                var curves = new Dictionary<long, Dictionary<string, long>>();
                foreach (var c in conns)
                {
                    if (FbxNode.Str(c[0]) != "OP" || c.Count < 4) continue;
                    long a, b;
                    try { a = FbxNode.Int(c[1]); b = FbxNode.Int(c[2]); } catch (FbxException) { continue; }
                    string prop = FbxNode.Str(c[3]);
                    int mi;
                    if (cnodes.Contains(a) && modelIndex.TryGetValue(b, out mi))
                    {
                        Dictionary<string, long> d;
                        if (!chan.TryGetValue(mi, out d)) chan[mi] = d = new Dictionary<string, long>();
                        d[prop == "Lcl Scale" ? "Lcl Scaling" : prop] = a;          // (assimp writes "Lcl Scale")
                    }
                    else if (kindOf(a) == "AnimationCurve" && cnodes.Contains(b))
                    {
                        Dictionary<string, long> d;
                        if (!curves.TryGetValue(b, out d)) curves[b] = d = new Dictionary<string, long>();
                        d[prop] = a;
                    }
                }
                var sp = Props70(st);
                bool h0 = Has(sp, "LocalStart"), h1 = Has(sp, "LocalStop");
                double t0 = Scalar(sp, "LocalStart", 0), t1 = Scalar(sp, "LocalStop", 0);
                if (!h1 || (h0 && t1 <= t0))
                {
                    h0 = Has(sp, "ReferenceStart"); h1 = Has(sp, "ReferenceStop");
                    t0 = Scalar(sp, "ReferenceStart", 0); t1 = Scalar(sp, "ReferenceStop", 0);
                }
                var kinds = new SortedSet<string>(StringComparer.Ordinal);
                double kmin = double.MaxValue, kmax = double.MinValue;
                foreach (var kv in chan)
                {
                    var arr = new FbxCurve[3][];
                    bool any = false;
                    for (int pi = 0; pi < 3; pi++)
                    {
                        long cn;
                        if (!kv.Value.TryGetValue(Props[pi], out cn)) continue;
                        arr[pi] = new FbxCurve[3];
                        Dictionary<string, long> ax;
                        if (!curves.TryGetValue(cn, out ax)) continue;
                        for (int a = 0; a < 3; a++)
                        {
                            long cid;
                            if (!ax.TryGetValue("d|" + "XYZ"[a], out cid)) continue;
                            var cv = curve(cid);
                            arr[pi][a] = cv;
                            any = true;
                            clip.CurveCount++;
                            foreach (var k in cv.Kinds) kinds.Add(k);
                            if (cv.T.Length > 0) { kmin = Math.Min(kmin, cv.T[0]); kmax = Math.Max(kmax, cv.T[cv.T.Length - 1]); }
                        }
                    }
                    if (any) clip.Channels[kv.Key] = arr;
                }
                clip.KeyKinds.AddRange(kinds);
                if (!h0 || !h1 || t1 <= t0)
                {
                    if (kmin <= kmax) { clip.Start = kmin; clip.Stop = kmax; }
                    else { clip.Start = clip.Stop = 0; }
                }
                else { clip.Start = t0 / FbxCurve.Ticks; clip.Stop = t1 / FbxCurve.Ticks; }
                clip.Frames = (int)Math.Round((clip.Stop - clip.Start) * clip.Fps, MidpointRounding.ToEven) + 1;
                sc.Clips.Add(clip);
            }
            return sc;
        }

        // ------------------------------------------------------------ sampling

        /// <summary>A model's Lcl Translation / Rotation (degrees) / Scaling at a clip frame (clip null: the rest).</summary>
        public Vec3 Channel(FbxModel m, int prop, FbxClip clip, double frame)
        {
            var b = prop == 0 ? m.T : prop == 1 ? m.R : m.S;
            FbxCurve[][] ch;
            if (clip == null || !clip.Channels.TryGetValue(m.Index, out ch) || ch[prop] == null) return b;
            double t = clip.Time(frame);
            var c = ch[prop];
            return new Vec3(c[0] != null ? c[0].Eval(t) : b.X, c[1] != null ? c[1].Eval(t) : b.Y, c[2] != null ? c[2].Eval(t) : b.Z);
        }

        public Mat Local(FbxModel m, FbxClip clip, double frame)
        {
            if (clip == null || !clip.Animates(m.Index)) return m.Rest;
            return m.Build(Channel(m, 0, clip, frame), Channel(m, 1, clip, frame), Channel(m, 2, clip, frame));
        }

        /// <summary>Every model's world matrix (the file's axes) at a clip frame (clip null: the rest pose).</summary>
        public Mat[] ModelWorlds(FbxClip clip, double frame)
        {
            var w = new Mat[Models.Count];
            Func<int, Mat> get = null;
            get = i =>
            {
                if (w[i] != null) return w[i];
                var m = Models[i];
                var loc = Local(m, clip, frame);
                return w[i] = m.Parent < 0 ? loc : get(m.Parent) * loc;
            };
            for (int i = 0; i < Models.Count; i++) get(i);
            return w;
        }

        readonly Dictionary<FbxScene, int[]> drivenBy = new Dictionary<FbxScene, int[]>();

        /// <summary>For each of this scene's models, the model of the same name in `anim` (not a mesh), or -1.</summary>
        public int[] NameMap(FbxScene anim)
        {
            int[] map;
            if (drivenBy.TryGetValue(anim, out map)) return map;
            var by = new Dictionary<string, int>(StringComparer.Ordinal);
            foreach (var m in anim.Models)
                if (m.Type != "Mesh" && !by.ContainsKey(m.Name)) by[m.Name] = m.Index;
            map = Models.Select(m => { int i; return m.Type != "Mesh" && by.TryGetValue(m.Name, out i) ? i : -1; }).ToArray();
            return drivenBy[anim] = map;
        }

        /// <summary>How many of this scene's bones `anim` has (by name).</summary>
        public int BonesIn(FbxScene anim)
        {
            var names = new HashSet<string>(anim.Bones.Select(b => b.Name), StringComparer.Ordinal);
            return Bones.Count(b => names.Contains(b.Name));
        }

        /// <summary>Every model's world matrix (this scene's hierarchy, the file's axes) posed by another scene's clip:
        /// a model with a namesake in `anim` takes that model's local transform at the frame (animated or at its rest
        /// in that file), the others keep their own rest. This is how an animation file that holds the skeleton only
        /// drives a model file's skin (bones matched by name).</summary>
        public Mat[] ModelWorldsFrom(FbxScene anim, FbxClip clip, double frame)
        {
            if (anim == null || anim == this) return ModelWorlds(clip, frame);
            var map = NameMap(anim);
            var w = new Mat[Models.Count];
            Func<int, Mat> get = null;
            get = i =>
            {
                if (w[i] != null) return w[i];
                var m = Models[i];
                var loc = map[i] >= 0 ? anim.Local(anim.Models[map[i]], clip, frame) : m.Rest;
                return w[i] = m.Parent < 0 ? loc : get(m.Parent) * loc;
            };
            for (int i = 0; i < Models.Count; i++) get(i);
            return w;
        }

        public Mat[] BoneWorlds(FbxClip clip, double frame)
        {
            var mw = ModelWorlds(clip, frame);
            return Bones.Select(b => mw[b.Index]).ToArray();
        }

        /// <summary>The file's axes -> Y up (GlobalSettings: X = the coord axis, Y = the up axis, Z = X x Y).</summary>
        public Mat AxisToYUp()
        {
            var m = Mat.Identity();
            var x = new double[3]; x[Clamp(CoordAxis)] = CoordSign >= 0 ? 1 : -1;
            var y = new double[3]; y[Clamp(UpAxis)] = UpSign >= 0 ? 1 : -1;
            if (Clamp(CoordAxis) == Clamp(UpAxis)) { x = new double[] { 1, 0, 0 }; y = new double[] { 0, 1, 0 }; }
            var z = new[] { x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0] };
            for (int c = 0; c < 3; c++) { m[0, c] = x[c]; m[1, c] = y[c]; m[2, c] = z[c]; }
            return m;
        }

        static int Clamp(int a) { return a < 0 || a > 2 ? 1 : a; }

        /// <summary>The bones' positions (Y up) at a clip frame (null: rest).</summary>
        public Vec3[] BonePositions(FbxClip clip, double frame)
        {
            var a = AxisToYUp();
            return BoneWorlds(clip, frame).Select(w => a.Transform(w.Position)).ToArray();
        }

        public string Summary
        {
            get
            {
                return string.Format(CultureInfo.InvariantCulture, "FBX {0} {1}, {2} bones, {3} clips, {4} meshes, {5:0.##} fps, {6} up",
                                     Kind, Version, Bones.Count, Clips.Count, Meshes.Count, Fps, (UpSign < 0 ? "-" : "+") + "XYZ"[Clamp(UpAxis)]);
            }
        }
    }
}
