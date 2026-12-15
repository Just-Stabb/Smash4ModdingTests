using System;
using System.Collections.Generic;
using System.Linq;
using MovesetMapper.Fbx;
using Sm4shCommand.Viewer;

namespace MovesetMapper.Core
{
    /// <summary>The "mapped" preview: the source clip through the bone map on the base skeleton, drawn as the skeleton
    /// only. A quick look, not the build's retarget: each mapped base bone turns (in world space, both rigs Y up and
    /// facing +Z) as its source bone turns from its rest; the base keeps its own bone lengths; the top mapped bone (the
    /// hips) also moves as the source's does, scaled by the two hip heights; unmapped base bones follow their parent at
    /// their bind offset. Hitboxes: each at its source bone's mapped base bone (the nearest mapped bone up the source's
    /// chain; none, as for the root itself: the base's root), its offset and size in the character's frame turned as the mapped root (the top mapped base bone) turns
    /// from its bind pose (as the source's root does in fbx_preview.hitbox_world), scaled by the two hip heights' ratio.</summary>
    public static class Retarget
    {
        public static RScene Mapped(Project p, string sourceId, string clipName, double frame, IEnumerable<HitboxData> boxes = null)
        {
            Mat4[] pose;
            return Mapped(p, sourceId, clipName, frame, boxes, out pose);
        }

        /// <summary>The same, with the mapped base bones' world matrices (pose: null when nothing is mapped), so the base's
        /// effects can be put on the mapped skeleton.</summary>
        public static RScene Mapped(Project p, string sourceId, string clipName, double frame, IEnumerable<HitboxData> boxes, out Mat4[] pose)
        {
            pose = null;
            var r = new RScene { FitKey = "mapped|" + sourceId + "|" + clipName };
            FbxScene sc;
            if (p.Base == null || sourceId == null || !p.Scenes.TryGetValue(sourceId, out sc)) { r.Notes.Add("no clip or base"); return r; }
            var clip = clipName == null ? null : sc.Clip(clipName);
            var skel = p.Base.Skeleton;
            int n = skel.Bones.Count;
            var A = sc.AxisToYUp();
            var srcT = sc.ModelWorlds(clip, frame);
            var src0 = sc.ModelWorlds(null, 0);
            var byName = sc.Bones.GroupBy(b => b.Name).ToDictionary(g => g.Key, g => g.First());
            var map = new Dictionary<string, FbxModel>(StringComparer.Ordinal);
            foreach (var kv in p.BoneMap.Bones)
            {
                FbxModel m;
                if (kv.Value.Action == "map" && kv.Value.To != null && byName.TryGetValue(kv.Key, out m) && !map.ContainsKey(kv.Value.To)) map[kv.Value.To] = m;
            }
            var bind = skel.World(null, 0).Select(ToMat).ToArray();
            // the translation driver: the mapped base bone whose source bone is the highest in its rig
            int root = -1;
            for (int i = 0; i < n; i++)
            {
                FbxModel m;
                if (map.TryGetValue(skel.Bones[i].Name, out m) && (root < 0 || m.Depth < map[skel.Bones[root].Name].Depth)) root = i;
            }
            double ratio = 1;
            if (root >= 0)
            {
                var s0 = A * src0[map[skel.Bones[root].Name].Index];
                double hb = bind[root][1, 3], hs = s0[1, 3];
                ratio = Math.Abs(hs) > 1e-9 && Math.Abs(hb) > 1e-9 ? hb / hs : 1;
            }
            var w = new Mat[n];
            for (int i = 0; i < n; i++)
            {
                var b = skel.Bones[i];
                int pa = b.Parent >= 0 && b.Parent < i ? b.Parent : -1;
                var local = ToMat(Mat4.TRS(b.Pos, b.Rot, b.Scale));
                FbxModel m;
                if (!map.TryGetValue(b.Name, out m)) { w[i] = pa < 0 ? local : w[pa] * local; continue; }
                var st = A * srcT[m.Index];
                var s0 = A * src0[m.Index];
                var delta = Rot(st) * Rot(s0).Transposed3();
                var rot = delta * Rot(bind[i]);
                Vec3 pos = pa < 0 ? bind[i].Position : (w[pa] * local).Position;
                if (i == root) pos = bind[i].Position + (st.Position - s0.Position) * ratio;
                rot[0, 3] = pos.X; rot[1, 3] = pos.Y; rot[2, 3] = pos.Z;
                w[i] = rot;
            }
            pose = new Mat4[n];
            for (int i = 0; i < n; i++) { pose[i] = new Mat4(); for (int k = 0; k < 16; k++) pose[i].M[k] = (float)w[i].M[k]; }
            var sk = new RSkeleton { Color = System.Drawing.Color.DarkOrange };
            sk.Pos = new float[n * 3];
            for (int i = 0; i < n; i++) { sk.Pos[3 * i] = (float)w[i][0, 3]; sk.Pos[3 * i + 1] = (float)w[i][1, 3]; sk.Pos[3 * i + 2] = (float)w[i][2, 3]; }
            sk.Parent = skel.Bones.Select((b, i) => b.Parent >= 0 && b.Parent < i ? b.Parent : -1).ToArray();
            sk.Names = skel.Bones.Select(b => b.Name).ToArray();
            sk.Dim = new HashSet<int>(Enumerable.Range(0, n).Where(i => !map.ContainsKey(skel.Bones[i].Name)));
            r.Skeletons.Add(sk);
            var live = boxes == null ? new List<HitboxData>() : boxes.Where(h => h.LiveAt(frame)).ToList();
            if (live.Count > 0)
            {
                var turn = root < 0 ? Mat.Identity() : Project.RootTurn(w[root], bind[root]);
                var baseOf = new Dictionary<string, int>(StringComparer.Ordinal);
                foreach (var kv in map) { int bi = skel.Bones.FindIndex(b => b.Name == kv.Key); if (bi >= 0) baseOf[kv.Value.Name] = bi; }
                double cm = sc.UnitScale > 0 ? 1 / sc.UnitScale : 1;
                foreach (var h in live)
                {
                    var sb = Project.HitboxBone(sc, h.Bone);
                    int bi = -1;
                    for (var t = sb; t != null && bi < 0; t = t.BoneParent >= 0 ? sc.Bones[t.BoneParent] : null)
                        if (!baseOf.TryGetValue(t.Name, out bi)) bi = -1;
                    if (bi < 0) bi = Enumerable.Range(0, n).FirstOrDefault(i => skel.Bones[i].Parent < 0 || skel.Bones[i].Parent >= i);   // no mapped bone up the chain (the root itself): the base's root
                    r.Hitboxes.Add(Project.Place(h, w[bi].Position, turn * Project.Linear(A), cm * ratio));
                }
            }
            r.Notes.Add(map.Count + " of " + n + " base bones mapped (the others dim)");
            return r;
        }

        public static Mat ToMat(Mat4 m)
        {
            var o = new Mat();
            for (int i = 0; i < 16; i++) o.M[i] = m.M[i];
            return o;
        }

        /// <summary>The rotation part (columns normalised and made orthogonal), no translation.</summary>
        public static Mat Rot(Mat m)
        {
            var x = new Vec3(m[0, 0], m[1, 0], m[2, 0]);
            var y = new Vec3(m[0, 1], m[1, 1], m[2, 1]);
            x = x * (1 / Math.Max(1e-12, x.Length));
            y = y - x * Camera.Dot(x, y);
            y = y * (1 / Math.Max(1e-12, y.Length));
            var z = new Vec3(x.Y * y.Z - x.Z * y.Y, x.Z * y.X - x.X * y.Z, x.X * y.Y - x.Y * y.X);
            var o = Mat.Identity();
            for (int r = 0; r < 3; r++) { o[r, 0] = x[r]; o[r, 1] = y[r]; o[r, 2] = z[r]; }
            return o;
        }
    }
}
