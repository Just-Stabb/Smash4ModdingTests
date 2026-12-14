using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using MovesetMapper.Fbx;
using Sm4shCommand.Viewer;

namespace MovesetMapper.Core
{
    /// <summary>A material as the renderer draws it: a texture (Sm4shCommand's Viewer.Texture) or a flat colour.</summary>
    public class RMaterial
    {
        public string Name = "";
        public Texture Tex;
        public int Color = unchecked((int)0xFFC4BCB2);
        public bool AlphaTest;
        public bool Missing;                 // a texture was named but not found: drawn in Color
    }

    /// <summary>A posed mesh, ready to draw (Y up): points, the triangle corners (each a point, a normal and a UV),
    /// the triangles' materials and an optional highlight weight per point.</summary>
    public class RMesh
    {
        public string Name = "";
        public float[] Pos = new float[0];        // x y z per point
        public int[] CornerPoint;                 // null: corner k is point k
        public float[] CornerNrm;                 // x y z per corner, or null (flat shading)
        public float[] CornerUV;                  // u v per corner (v down), or null
        public int[] Tris = new int[0];           // corner indices, 3 a triangle
        public int[] TriMat;                      // per triangle (null: all material 0)
        public RMaterial[] Mats = { new RMaterial() };
        public float[] Tint;                      // per point 0 .. 1: the highlight (the selected bones' weight), or null
        public int Point(int corner) { return CornerPoint == null ? corner : CornerPoint[corner]; }
    }

    /// <summary>A skeleton overlay (Y up): bone positions, parents, highlighted and dimmed bones.</summary>
    public class RSkeleton
    {
        public float[] Pos = new float[0];
        public int[] Parent = new int[0];
        public string[] Names = new string[0];
        public HashSet<int> Highlight = new HashSet<int>(), Dim = new HashSet<int>();
        public Color Color = Color.SteelBlue;
        public int Count { get { return Pos.Length / 3; } }
    }

    /// <summary>A live hitbox in a view, in world space (Y up): a sphere (A, Radius), a capsule (A to B, Radius) or a box
    /// (centre A, its three axes Axes scaled by Half).</summary>
    public class RHitbox
    {
        public string Shape = "sphere", Label = "";
        public Vec3 A, B;
        public double Radius;
        public Vec3[] Axes;
        public Vec3 Half;
        public Color Color = Color.Red;
        /// <summary>The fill's alpha, and the outline (null: the colour at 220) and its width.</summary>
        public int FillAlpha = 90;
        public Color? Outline;
        public float OutlineWidth = 1.5f;
        /// <summary>(v0.4.0) The knockback angle's arrow as the Hitbox Viewer draws it (degrees in the fighter's facing plane:
        /// forward +Z, up +Y; 361: an "S"); null: none (a grab box, the clip's data).</summary>
        public int? Angle;
        /// <summary>(v0.4.0) The hitbox picked in the Hitboxes tab: drawn stronger, as the viewer draws its selected one.</summary>
        public bool Selected;
        public int Id = -1;

        /// <summary>Sm4shCommand's Hitbox Viewer colours, by id (Viewport.HitboxColors: red, orange, yellow, green, cyan,
        /// blue, purple, pink, cycling).</summary>
        public static Color ColorFor(int id)
        {
            var c = Sm4shCommand.Viewer.Viewport.HitboxColors;
            return c[((id % c.Length) + c.Length) % c.Length];
        }

        /// <summary>The box's 8 corners.</summary>
        public Vec3[] Corners()
        {
            var o = new List<Vec3>();
            for (int i = 0; i < 8; i++)
                o.Add(A + Axes[0] * (Half.X * ((i & 1) == 0 ? -1 : 1)) + Axes[1] * (Half.Y * ((i & 2) == 0 ? -1 : 1)) + Axes[2] * (Half.Z * ((i & 4) == 0 ? -1 : 1)));
            return o.ToArray();
        }
    }

    /// <summary>(v0.4.0) An effect call's marker, as Sm4shCommand's Hitbox Viewer draws one (Viewport.DrawEffects): a disc at
    /// the effect's place (its bone + offset) sized by its size, its three axes (X red, Y green, Z blue: its turn), its
    /// colour (the call's / LAST_EFFECT_SET_COLOR's), dashed for a one-shot effect (it stays where it was started), and its
    /// label (its id and name).</summary>
    public class REffect
    {
        public Vec3 O;
        public Vec3[] Axes = new Vec3[0];       // the ends of its X, Y, Z axes (world)
        public double Size = 1;                 // the call's size (x its scale)
        public Color Color = Color.FromArgb(70, 110, 200);
        public float Alpha = 1;
        public bool OneShot, Selected;
        public string Label = "";
        public int Index = -1;
    }

    /// <summary>(v0.4.0) A sword trail as the Hitbox Viewer's Level 1 band: the blade's points newest first (Sm4shCommand's
    /// TrailSim), t (0 at the blade .. 1 at the tail) per point, and its fade.</summary>
    public class RTrail
    {
        public readonly List<Vec3[]> Rows = new List<Vec3[]>();
        public readonly List<float> T = new List<float>();
        public float Fade = 1;
    }

    /// <summary>What one 3D view shows at a frame.</summary>
    public class RScene
    {
        public string Title = "";
        public readonly List<RMesh> Meshes = new List<RMesh>();
        public readonly List<RSkeleton> Skeletons = new List<RSkeleton>();
        public readonly List<RHitbox> Hitboxes = new List<RHitbox>();
        public readonly List<REffect> Effects = new List<REffect>();
        public readonly List<RTrail> Trails = new List<RTrail>();
        public readonly List<string> Notes = new List<string>();
        /// <summary>Changes when what is shown changes (another model / clip / motion): the view refits its camera.</summary>
        public string FitKey = "";

        /// <summary>The part the camera fits to (the source's own model, not the extra models that can stand far off),
        /// or null: everything.</summary>
        public Vec3[] Focus;

        /// <summary>What the camera fits and the grid covers: Focus, else Bounds.</summary>
        public bool FitBounds(out Vec3 min, out Vec3 max)
        {
            if (Focus != null) { min = Focus[0]; max = Focus[1]; return true; }
            return Bounds(out min, out max);
        }

        /// <summary>The box around the scenes' FitBounds, or null.</summary>
        public static Vec3[] Union(IEnumerable<RScene> scenes)
        {
            Vec3[] u = null;
            foreach (var s in scenes)
            {
                Vec3 lo, hi;
                if (!s.FitBounds(out lo, out hi)) continue;
                u = u == null ? new[] { lo, hi } : new[] { new Vec3(Math.Min(u[0].X, lo.X), Math.Min(u[0].Y, lo.Y), Math.Min(u[0].Z, lo.Z)),
                                                            new Vec3(Math.Max(u[1].X, hi.X), Math.Max(u[1].Y, hi.Y), Math.Max(u[1].Z, hi.Z)) };
            }
            return u;
        }

        public bool Bounds(out Vec3 min, out Vec3 max)
        {
            double[] lo = { double.MaxValue, double.MaxValue, double.MaxValue }, hi = { double.MinValue, double.MinValue, double.MinValue };
            Action<float[]> add = p =>
            {
                for (int i = 0; i + 2 < p.Length; i += 3)
                    for (int c = 0; c < 3; c++)
                    {
                        float v = p[i + c];
                        if (float.IsNaN(v) || float.IsInfinity(v)) continue;
                        if (v < lo[c]) lo[c] = v;
                        if (v > hi[c]) hi[c] = v;
                    }
            };
            foreach (var m in Meshes) add(m.Pos);
            foreach (var s in Skeletons) add(s.Pos);        // (a model that covers only part of its skeleton: all of it in view)
            min = new Vec3(lo[0], lo[1], lo[2]);
            max = new Vec3(hi[0], hi[1], hi[2]);
            return lo[0] <= hi[0];
        }
    }

    /// <summary>Images for the source models' textures (PNG, JPEG, BMP, ... as System.Drawing reads them), as
    /// Sm4shCommand's Viewer.Texture (ARGB, top row first). A file that can't be read gives null.</summary>
    public static class TextureFiles
    {
        static readonly Dictionary<string, Texture> cache = new Dictionary<string, Texture>(StringComparer.OrdinalIgnoreCase);

        public static Texture Load(string path)
        {
            if (string.IsNullOrEmpty(path)) return null;
            Texture t;
            lock (cache)
                if (cache.TryGetValue(path, out t)) return t;
            t = null;
            try
            {
                using (var src = new Bitmap(path))
                using (var bmp = new Bitmap(src.Width, src.Height, PixelFormat.Format32bppArgb))
                {
                    using (var g = Graphics.FromImage(bmp)) g.DrawImage(src, 0, 0, src.Width, src.Height);
                    var d = bmp.LockBits(new Rectangle(0, 0, bmp.Width, bmp.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
                    t = new Texture { Width = bmp.Width, Height = bmp.Height, Argb = new int[bmp.Width * bmp.Height] };
                    for (int y = 0; y < bmp.Height; y++) Marshal.Copy(d.Scan0 + y * d.Stride, t.Argb, y * bmp.Width, bmp.Width);
                    bmp.UnlockBits(d);
                    t.HasAlpha = t.Argb.Any(c => (uint)c >> 24 < 250);
                }
            }
            catch (Exception) { t = null; }
            lock (cache) cache[path] = t;
            return t;
        }
    }

    /// <summary>A source model FBX ready to pose: its scene, its meshes' materials (textures loaded on first use).</summary>
    public class SourceModel
    {
        public string Path;
        public FbxScene Scene;
        RMaterial[][] mats;
        Mat axis;

        public SourceModel(FbxScene sc) { Scene = sc; Path = sc.Path; axis = sc.AxisToYUp(); }

        public bool HasMeshes { get { return Scene.MeshData.Count > 0; } }

        public RMaterial[] Materials(int mesh)
        {
            if (mats == null)
                mats = Scene.MeshData.Select(md => md.Materials.Select(MaterialOf).ToArray()).ToArray();
            return mats[mesh];
        }

        public static RMaterial MaterialOf(FbxMaterial m)
        {
            var r = new RMaterial { Name = m.Name };
            r.Color = unchecked((int)0xFF000000) | Clamp(m.Diffuse[0]) << 16 | Clamp(m.Diffuse[1]) << 8 | Clamp(m.Diffuse[2]);
            if (m.TextureName != null)
            {
                r.Tex = TextureFiles.Load(m.TexturePath);
                r.Missing = r.Tex == null;
                r.AlphaTest = r.Tex != null && r.Tex.HasAlpha;
            }
            return r;
        }

        static int Clamp(double v) { return Math.Max(0, Math.Min(255, (int)Math.Round(v * 255))); }

        /// <summary>The meshes posed by a clip of `anim` (bones matched by name; anim null: this file's rest pose,
        /// anim this scene: its own clip), turned Y up. tint: per bone (model index) a highlight weight, or null.</summary>
        public List<RMesh> Pose(FbxScene anim, FbxClip clip, double frame, ICollection<string> highlight = null)
        {
            var worlds = anim == null ? Scene.ModelWorlds(null, 0) : Scene.ModelWorldsFrom(anim, clip, frame);
            return PoseWorlds(worlds, highlight);
        }

        public List<RMesh> PoseWorlds(Mat[] worlds, ICollection<string> highlight = null)
        {
            var o = new List<RMesh>();
            var A = axis.M;
            for (int k = 0; k < Scene.MeshData.Count; k++)
            {
                var md = Scene.MeshData[k];
                var sm = md.SkinMatrices(worlds);
                int np = md.PointCount;
                var r = new RMesh { Name = md.Name, CornerPoint = md.CornerPoint, Tris = md.Tris, TriMat = md.TriMaterial, Mats = Materials(k) };
                r.Pos = new float[np * 3];
                for (int i = 0; i < np; i++)
                {
                    var m = sm[i];
                    double x = md.Points[3 * i], y = md.Points[3 * i + 1], z = md.Points[3 * i + 2];
                    double wx = m[0] * x + m[1] * y + m[2] * z + m[3], wy = m[4] * x + m[5] * y + m[6] * z + m[7], wz = m[8] * x + m[9] * y + m[10] * z + m[11];
                    r.Pos[3 * i] = (float)(A[0] * wx + A[1] * wy + A[2] * wz);
                    r.Pos[3 * i + 1] = (float)(A[4] * wx + A[5] * wy + A[6] * wz);
                    r.Pos[3 * i + 2] = (float)(A[8] * wx + A[9] * wy + A[10] * wz);
                }
                if (md.CornerNormal != null)
                {
                    int nc = md.CornerPoint.Length;
                    r.CornerNrm = new float[nc * 3];
                    for (int c = 0; c < nc; c++)
                    {
                        var m = sm[md.CornerPoint[c]];
                        double x = md.CornerNormal[3 * c], y = md.CornerNormal[3 * c + 1], z = md.CornerNormal[3 * c + 2];
                        double wx = m[0] * x + m[1] * y + m[2] * z, wy = m[4] * x + m[5] * y + m[6] * z, wz = m[8] * x + m[9] * y + m[10] * z;
                        double ax = A[0] * wx + A[1] * wy + A[2] * wz, ay = A[4] * wx + A[5] * wy + A[6] * wz, az = A[8] * wx + A[9] * wy + A[10] * wz;
                        double l = Math.Sqrt(ax * ax + ay * ay + az * az);
                        if (l > 1e-12) { ax /= l; ay /= l; az /= l; }
                        r.CornerNrm[3 * c] = (float)ax; r.CornerNrm[3 * c + 1] = (float)ay; r.CornerNrm[3 * c + 2] = (float)az;
                    }
                }
                if (md.CornerUV != null) r.CornerUV = md.CornerUV.Select(v => (float)v).ToArray();
                if (highlight != null && highlight.Count > 0) r.Tint = Tint(md, highlight);
                o.Add(r);
            }
            return o;
        }

        float[] Tint(FbxMeshData md, ICollection<string> names)
        {
            var on = md.Clusters.Select(c => c.Bone >= 0 && names.Contains(Scene.Models[c.Bone].Name)).ToArray();
            bool rigidOn = names.Contains(Scene.Models[md.Model].Name);
            var t = new float[md.PointCount];
            for (int i = 0; i < t.Length; i++)
            {
                var cs = md.PointClusters[i];
                if (cs.Length == 0) { t[i] = rigidOn ? 1 : 0; continue; }
                double s = 0, w = 0;
                for (int k = 0; k < cs.Length; k++) { w += md.PointWeights[i][k]; if (on[cs[k]]) s += md.PointWeights[i][k]; }
                t[i] = w > 0 ? (float)(s / w) : 0;
            }
            return t;
        }

        /// <summary>The bones as an overlay (Y up) for model worlds.</summary>
        public RSkeleton Skeleton(Mat[] worlds, ICollection<string> highlight = null, ICollection<string> dim = null)
        {
            var s = new RSkeleton();
            var b = Scene.Bones;
            s.Pos = new float[b.Count * 3];
            for (int i = 0; i < b.Count; i++)
            {
                var p = axis.Transform(worlds[b[i].Index].Position);
                s.Pos[3 * i] = (float)p.X; s.Pos[3 * i + 1] = (float)p.Y; s.Pos[3 * i + 2] = (float)p.Z;
            }
            s.Parent = b.Select(x => x.BoneParent).ToArray();
            s.Names = b.Select(x => x.Name).ToArray();
            if (highlight != null) s.Highlight = new HashSet<int>(Enumerable.Range(0, b.Count).Where(i => highlight.Contains(b[i].Name)));
            if (dim != null) s.Dim = new HashSet<int>(Enumerable.Range(0, b.Count).Where(i => dim.Contains(b[i].Name)));
            return s;
        }
    }

    /// <summary>The base fighter's model as Sm4shCommand's Hitbox Viewer reads it (model.nud, model.nut and the vbn
    /// through its Viewer.NudModel / Nut / Skeleton) and skins it (world x the vbn's inverse bind, 4 weights a vertex,
    /// Viewport.Skin), for the base side of the preview.</summary>
    public class BaseModel
    {
        public Skeleton Skeleton;
        public NudModel Nud;
        public Dictionary<int, Texture> Textures = new Dictionary<int, Texture>();
        public string Folder;
        RMaterial[][] mats;

        /// <summary>model.nud (and model.nut) next to the model.vbn, or null when there's no model.nud.</summary>
        public static BaseModel Load(Skeleton skel, string vbnPath)
        {
            string dir = System.IO.Path.GetDirectoryName(System.IO.Path.GetFullPath(vbnPath));
            string nud = System.IO.Path.Combine(dir, "model.nud");
            if (!File.Exists(nud)) return null;
            var m = new BaseModel { Skeleton = skel, Folder = dir, Nud = NudModel.Load(nud) };
            try { m.Textures = Nut.Load(System.IO.Path.Combine(dir, "model.nut")); } catch (Exception) { }
            foreach (var mesh in m.Nud.Meshes)
            {
                mesh.Visible = mesh.DefaultVisible = !FighterAssets.HiddenByDefault(mesh.Name);
                foreach (var p in mesh.Polys)
                {
                    Texture t;
                    if (p.UV != null && m.Textures.TryGetValue(p.TextureHash, out t)) p.Texture = t;
                    // the body shaders' colorSamplerUV scale and offset (as FighterAssets.LoadModel applies it)
                    float[] st;
                    if (p.UV != null && p.Props.TryGetValue("NU_colorSamplerUV", out st) && st.Length >= 4 && (st[0] != 1 || st[1] != 1 || st[2] != 0 || st[3] != 0))
                        for (int i = 0; i + 1 < p.UV.Length; i += 2) { p.UV[i] = (p.UV[i] + st[2]) * st[0]; p.UV[i + 1] = (p.UV[i + 1] + st[3]) * st[1]; }
                }
            }
            return m;
        }

        public int VisibleMeshes { get { return Nud.Meshes.Count(x => x.Visible); } }

        /// <summary>The visible meshes skinned to the skeleton's world matrices (Skeleton.World(omo, frame)).</summary>
        public List<RMesh> Pose(Mat4[] world, ICollection<int> highlight = null)
        {
            if (mats == null)
                mats = Nud.Meshes.SelectMany(me => me.Polys.Select(p =>
                {
                    // untextured: the Hitbox Viewer's grey, a little different a mesh (a stable hash of its name)
                    int tint = (me.Name.Aggregate(7, (h, ch) => h * 31 + ch) & 0x1F) - 16;
                    var r = new RMaterial { Name = me.Name, Tex = p.Texture, AlphaTest = p.AlphaTest || (p.Texture != null && p.Texture.HasAlpha) };
                    r.Color = unchecked((int)0xFF000000) | (196 + tint) << 16 | (188 + tint / 2) << 8 | (178 - tint);
                    return new[] { r };
                })).ToArray();
            var skin = new Mat4[world.Length];
            for (int i = 0; i < world.Length; i++) skin[i] = world[i] * Skeleton.InverseBind[i];
            var o = new List<RMesh>();
            int k = 0;
            foreach (var me in Nud.Meshes)
                foreach (var p in me.Polys)
                {
                    var mt = mats[k++];
                    if (!me.Visible) continue;
                    int vc = p.Pos.Length / 3;
                    var r = new RMesh { Name = me.Name, Tris = p.Tris, Mats = mt, Pos = new float[vc * 3] };
                    if (p.UV != null && p.Texture != null) r.CornerUV = p.UV;
                    if (highlight != null && highlight.Count > 0) r.Tint = new float[vc];
                    for (int v = 0; v < vc; v++)
                    {
                        float x = p.Pos[v * 3], y = p.Pos[v * 3 + 1], z = p.Pos[v * 3 + 2], ox = 0, oy = 0, oz = 0, ws = 0, hs = 0;
                        for (int j = 0; j < 4; j++)
                        {
                            float w = p.Weights[v * 4 + j];
                            int bi = p.Bones[v * 4 + j];
                            if (w <= 0 || bi < 0 || bi >= skin.Length) continue;
                            var M = skin[bi].M;
                            ox += w * (M[0] * x + M[1] * y + M[2] * z + M[3]);
                            oy += w * (M[4] * x + M[5] * y + M[6] * z + M[7]);
                            oz += w * (M[8] * x + M[9] * y + M[10] * z + M[11]);
                            ws += w;
                            if (r.Tint != null && highlight.Contains(bi)) hs += w;
                        }
                        if (ws <= 0) { ox = x; oy = y; oz = z; }
                        else if (Math.Abs(ws - 1) > 1e-3) { ox /= ws; oy /= ws; oz /= ws; }
                        r.Pos[v * 3] = ox; r.Pos[v * 3 + 1] = oy; r.Pos[v * 3 + 2] = oz;
                        if (r.Tint != null) r.Tint[v] = ws > 0 ? hs / ws : 0;
                    }
                    o.Add(r);
                }
            return o;
        }

        public static RSkeleton SkeletonOf(Skeleton skel, Mat4[] world, ICollection<int> highlight = null)
        {
            var s = new RSkeleton { Color = Color.SeaGreen };
            int n = skel.Bones.Count;
            s.Pos = new float[n * 3];
            for (int i = 0; i < n; i++) { s.Pos[3 * i] = world[i].M[3]; s.Pos[3 * i + 1] = world[i].M[7]; s.Pos[3 * i + 2] = world[i].M[11]; }
            s.Parent = skel.Bones.Select((b, i) => b.Parent >= 0 && b.Parent < i ? b.Parent : -1).ToArray();
            s.Names = skel.Bones.Select(b => b.Name).ToArray();
            if (highlight != null) s.Highlight = new HashSet<int>(highlight);
            return s;
        }
    }

    /// <summary>One model drawn in the source view, posed by one animation: the source's own model by the clip, an
    /// extra model by an ANIM@SKELETON.fbx file next to the clip (or by the clip itself when it has the model's
    /// bones). Visible: the frame ranges the model shows in (from the converter's sidecar ANIM.json), or null.</summary>
    public class PoseInstance
    {
        public SourceModel Model;
        public FbxScene Anim;
        public FbxClip Clip;
        public string Why = "";
        public List<int[]> Visible;
        public bool VisibleAt(double frame)
        {
            if (Visible == null) return true;
            return Visible.Any(r => frame >= r[0] && frame <= r[1]);
        }
    }
}
