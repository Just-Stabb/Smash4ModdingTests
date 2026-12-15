using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using MovesetMapper.Fbx;
using Sm4shCommand.Viewer;

namespace MovesetMapper.Core
{
    /// <summary>(v0.5.1) A slot's parts (Core/Mapping.cs SlotPart): a second character played with the slot's own clips
    /// (a Stand's side of the move, from its own clips, timed by its own rate data), or a move borrowed from another
    /// Smash 4 fighter, retargeted onto the part's skeleton through a bone map, with that fighter's hitboxes on the
    /// mapped bones. The preview draws them with the character, on the same game clock.</summary>
    public partial class Project
    {
        readonly Dictionary<string, BaseFighter> borrowed = new Dictionary<string, BaseFighter>(StringComparer.OrdinalIgnoreCase);
        /// <summary>Why the last borrowed fighter couldn't be read (null: it could).</summary>
        public string BorrowProblem;

        /// <summary>Loads the clips of every part the rules know (a Stand's own folder, `folder` from the character's
        /// clips folder) that has none loaded yet: the files whose names the part's `clips` matches. The number added.</summary>
        public int AddPartFolders(MapRules rules, string clipsDir)
        {
            int n = 0;
            if (rules == null || clipsDir == null) return 0;
            foreach (var part in rules.Parts.Where(x => !string.IsNullOrEmpty(x.Folder) && x.Clips != null))
            {
                if (Mapping.Sources.Any(s => s.File != null && rules.PartOf(Path.GetFileNameWithoutExtension(s.File)) == part)) continue;
                string d;
                try { d = Path.GetFullPath(Path.Combine(clipsDir, part.Folder.Replace('/', Path.DirectorySeparatorChar))); } catch (Exception) { continue; }
                if (!Directory.Exists(d)) continue;
                foreach (var f in Directory.GetFiles(d).Where(f => f.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase) && !IsCompanion(f))
                                           .OrderBy(f => f, StringComparer.OrdinalIgnoreCase))
                {
                    if (rules.PartOf(Path.GetFileNameWithoutExtension(f)) != part) continue;
                    try { AddSource(f); n++; }
                    catch (FbxException e) { Problems.Add(e.Message); }
                }
            }
            return n;
        }

        /// <summary>The model FBX of a part (the model its first loaded clip drives), or null.</summary>
        public string PartModel(MapRules rules, string partId)
        {
            if (rules == null) return null;
            var def = rules.Parts.FirstOrDefault(x => x.Id == partId);
            if (def == null) return null;
            foreach (var s in Mapping.Sources)
                if (s.File != null && rules.PartOf(Path.GetFileNameWithoutExtension(s.File)) == def)
                {
                    var m = ModelPathFor(s);
                    if (m != null) return m;
                }
            return null;
        }

        /// <summary>A clip part as a slot entry of its own: its pieces, its rates from its data (RatesFrom).</summary>
        public SlotEntry PartEntry(SlotPart pt)
        {
            var e = new SlotEntry { Use = "source", Length = "source" };
            e.Pieces.AddRange(pt.Pieces.Select(x => x.Clone()));
            FillRates(e, pt.RatesFrom);
            return e;
        }

        /// <summary>The game frames a part lasts (its clips with their rates; a borrowed move: its script's); -1 when
        /// unknown (a borrowed move whose fighter isn't chosen yet).</summary>
        public int PartFrames(SlotPart pt)
        {
            if (pt.Borrow != null)
            {
                var bf = Borrowed(pt.Borrow.Fighter);
                var slot = bf == null ? null : BorrowSlot(bf, pt.Borrow);
                return slot == null ? -1 : Math.Max(1, bf.GameFrames(slot));
            }
            if (pt.Pieces.Count == 0) return -1;
            try { return Math.Max(1, Timing(PartEntry(pt), null).Total); } catch (Exception) { return -1; }
        }

        /// <summary>How long a held pose (or a looped clip) lasts in a slot: its longest part, else the Smash 4 move.</summary>
        public int HeldLength(SlotEntry e, SlotInfo s)
        {
            int n = e.Parts.Select(PartFrames).DefaultIfEmpty(-1).Max();
            if (n > 0) return n;
            if (Base != null && s != null && !s.IsNew) { try { return Math.Max(1, Base.GameFrames(s)); } catch (Exception) { } }
            return s != null && s.Frames.HasValue ? Math.Max(1, s.Frames.Value) : 1;
        }

        /// <summary>A held pose (one piece of one frame): its hold made to last HeldLength.</summary>
        public void SyncHold(SlotEntry e, SlotInfo s)
        {
            if (e.Pieces.Count != 1 || e.Pieces[0].Count != 1) return;
            e.Hold = 0;
            int one = Math.Max(1, Timing(e, s == null ? null : s.Frames).Total);
            e.Hold = Math.Max(0, HeldLength(e, s) - one);
        }

        // ------------------------------------------------------------ borrowed moves
        /// <summary>A Smash 4 fighter a move is borrowed from (fighter/NAME), cached; null when it can't be read
        /// (BorrowProblem says why).</summary>
        public BaseFighter Borrowed(string folder)
        {
            if (string.IsNullOrEmpty(folder)) return null;
            folder = Path.GetFullPath(folder);
            BaseFighter bf;
            if (borrowed.TryGetValue(folder, out bf)) return bf;
            try
            {
                if (Base != null && Mapping.BaseFighter != null && string.Equals(Path.GetFullPath(Mapping.BaseFighter), folder, StringComparison.OrdinalIgnoreCase)) bf = Base;
                else
                {
                    string model, motion, script;
                    BaseFighter.Guess(folder, out model, out motion, out script);
                    bf = BaseFighter.Load(folder, model, motion, script, ModAnimNamesPath);
                }
                BorrowProblem = null;
            }
            catch (Exception e) { BorrowProblem = e.Message; bf = null; }
            return borrowed[folder] = bf;
        }

        /// <summary>The borrowed motion's slot: by FOLDER/KEY, else the script name in "body", else in any folder.</summary>
        public static SlotInfo BorrowSlot(BaseFighter bf, BorrowRef b)
        {
            if (bf == null || b == null) return null;
            return bf.Slots.FirstOrDefault(x => b.Motion != null && x.Id == b.Motion) ??
                   bf.Slots.FirstOrDefault(x => x.Folder == "body" && x.Script == b.Script) ?? bf.Slots.FirstOrDefault(x => x.Script == b.Script);
        }

        public static List<BoneInfo> BonesOf(FbxScene sc)
        {
            var o = new List<BoneInfo>();
            if (sc == null) return o;
            var pos = sc.BonePositions(null, 0);
            foreach (var b in sc.Bones)
                o.Add(new BoneInfo { Name = b.Name, Pos = pos[b.BoneIndex], Depth = b.Depth, Parent = b.BoneParent });
            return o;
        }

        public static List<BoneInfo> BonesOf(BaseFighter bf)
        {
            var o = new List<BoneInfo>();
            if (bf == null) return o;
            var pos = bf.RestPositions();
            var bones = bf.Skeleton.Bones;
            for (int i = 0; i < bones.Count; i++)
            {
                int p = bones[i].Parent >= 0 && bones[i].Parent < i ? bones[i].Parent : -1;
                o.Add(new BoneInfo { Name = bones[i].Name, Parent = p, Pos = pos[i], Depth = p < 0 ? 0 : o[p].Depth + 1 });
            }
            return o;
        }

        /// <summary>Points a borrowed part at a fighter folder: the fighter read, its motion found (by the part's script
        /// name), the bone map (the part's model bones -> the fighter's) suggested, keeping the user's own choices. Null
        /// when it worked, else why not.</summary>
        public string SetBorrowFighter(SlotPart pt, string folder, string motionId = null)
        {
            if (pt == null || pt.Borrow == null) return "not a borrowed part";
            var bf = Borrowed(folder);
            if (bf == null) return "that folder can't be read as a Smash 4 fighter" + (BorrowProblem != null ? ": " + BorrowProblem : "");
            var b = pt.Borrow;
            var slot = motionId != null ? bf.Slots.FirstOrDefault(x => x.Id == motionId) : BorrowSlot(bf, new BorrowRef { Script = b.Script });
            if (slot == null) return bf.Name + " has no " + (motionId ?? b.Script) + " motion";
            b.Fighter = Path.GetFullPath(folder);
            b.Motion = slot.Id;
            b.Script = slot.Script;
            if (b.Bones.Count == 0 || b.Bones.All(kv => kv.Value.By != "user")) SuggestBorrowBones(pt, true);
            Dirty = true;
            return null;
        }

        /// <summary>Suggests the borrowed part's bone map (its model's bones -> the borrowed fighter's), keeping the user's.</summary>
        public void SuggestBorrowBones(SlotPart pt, bool keepUser)
        {
            var b = pt.Borrow;
            var m = LoadModel(b.Model);
            var bf = Borrowed(b.Fighter);
            if (m == null || bf == null) return;
            var keep = keepUser ? b.Bones.Where(kv => kv.Value.By == "user").ToDictionary(kv => kv.Key, kv => kv.Value) : null;
            var s = BoneMatcher.Suggest(BonesOf(m.Scene), BonesOf(bf), keep);
            b.Bones.Clear();
            foreach (var kv in s) b.Bones[kv.Key] = kv.Value;
            Dirty = true;
        }

        /// <summary>Every borrowed part in the move set shown ("FOLDER/KEY" -> the part): the slot's own parts, else its
        /// suggestion's (they are what Accept puts in). For the skeleton map's "Map for:".</summary>
        public List<KeyValuePair<string, SlotPart>> BorrowParts()
        {
            var o = new List<KeyValuePair<string, SlotPart>>();
            foreach (var f in Mapping.Slots)
                foreach (var kv in f.Value)
                {
                    var e = kv.Value;
                    var parts = e.Parts.Count > 0 ? e.Parts : e.Auto != null ? e.Auto.Parts : new List<SlotPart>();
                    foreach (var pt in parts.Where(x => x.Borrow != null)) o.Add(new KeyValuePair<string, SlotPart>(f.Key + "/" + kv.Key, pt));
                }
            return o;
        }

        /// <summary>A borrowed part's model at rest (its selected bones highlighted), for the skeleton map.</summary>
        public RScene PartRigScene(SlotPart pt, ICollection<string> highlight, ICollection<string> dim)
        {
            var r = new RScene();
            var m = pt == null || pt.Borrow == null ? null : LoadModel(pt.Borrow.Model);
            if (m == null) { r.Notes.Add("no model for " + (pt == null ? "the part" : pt.Label)); return r; }
            var w = m.Scene.ModelWorlds(null, 0);
            r.Meshes.AddRange(m.PoseWorlds(w, highlight));
            r.Skeletons.Add(m.Skeleton(w, highlight, dim));
            return r;
        }

        static Mat4 ToMat4(Mat m)
        {
            var o = new Mat4();
            for (int k = 0; k < 16; k++) o.M[k] = (float)m.M[k];
            return o;
        }

        static Mat WithPos(Mat rot, Vec3 pos)
        {
            var o = rot.Transposed3().Transposed3();
            o[0, 3] = pos.X; o[1, 3] = pos.Y; o[2, 3] = pos.Z;
            return o;
        }

        /// <summary>The borrowed move on the part's skeleton at a game frame (a quick look, as the mapped view: each mapped
        /// bone of the part turns in world space as its Smash bone turns from that fighter's bind pose; the part keeps its
        /// own bone lengths; its top mapped bone also moves as the Smash one does, scaled by the two hip heights; unmapped
        /// bones follow their parent at their rest offset). `worlds`: the part model's worlds in its file's space (for its
        /// meshes); `pose`: the Smash fighter's bones placed on the part (mapped bones at their part bone, turned as the
        /// Smash bone is; the others following their parent), for its hitboxes; `scale`: the part's size over the
        /// fighter's. False (and why in `note`) when something is missing.</summary>
        public bool BorrowPose(SlotPart pt, int game, out SourceModel model, out Mat[] worlds, out Mat4[] pose, out double scale, out string note)
        {
            model = null; worlds = null; pose = null; scale = 1; note = null;
            var b = pt.Borrow;
            if (b == null) { note = "not a borrowed part"; return false; }
            if (b.Fighter == null) { note = pt.Label + ": borrows " + b.Script + " from " + (b.Hint.Length > 0 ? b.Hint : "another fighter") + ": choose that fighter's folder (Borrow...)"; return false; }
            var bf = Borrowed(b.Fighter);
            if (bf == null) { note = "can't read the fighter " + b.Fighter + (BorrowProblem != null ? ": " + BorrowProblem : ""); return false; }
            var slot = BorrowSlot(bf, b);
            if (slot == null) { note = bf.Name + " has no " + b.Script; return false; }
            model = LoadModel(b.Model);
            if (model == null) { note = pt.Label + "'s model isn't loaded (" + (b.Model ?? "none") + ")"; return false; }
            var sc = model.Scene;
            var A = sc.AxisToYUp();
            var Ai = A.Inverse();
            var w0 = sc.ModelWorlds(null, 0);
            var y0 = w0.Select(w => A * w).ToArray();
            float anim = bf.AnimFrame(slot, Math.Max(0, Math.Min(game, bf.GameFrames(slot) - 1)));
            var sw = bf.World(slot, anim).Select(Retarget.ToMat).ToArray();
            var sb = bf.World(null, 0).Select(Retarget.ToMat).ToArray();
            var skel = bf.Skeleton.Bones;
            int n = skel.Count;
            var smashIndex = new Dictionary<string, int>(StringComparer.Ordinal);
            for (int i = 0; i < n; i++) if (!smashIndex.ContainsKey(skel[i].Name)) smashIndex[skel[i].Name] = i;
            var map = new Dictionary<int, int>();          // part bone (model index) -> smash bone
            var partOf = new Dictionary<int, int>();       // smash bone -> part bone (model index)
            foreach (var bone in sc.Bones)
            {
                BoneEntry e;
                int j;
                if (b.Bones.TryGetValue(bone.Name, out e) && e.Action == "map" && e.To != null && smashIndex.TryGetValue(e.To, out j) && !partOf.ContainsKey(j))
                {
                    map[bone.Index] = j;
                    partOf[j] = bone.Index;
                }
            }
            if (map.Count == 0) { note = pt.Label + ": no bone of " + Path.GetFileName(b.Model) + " is mapped to " + bf.Name + "'s (the skeleton map)"; return false; }
            var root = sc.Bones.Where(x => map.ContainsKey(x.Index)).OrderBy(x => x.Depth).First();
            int rj = map[root.Index];
            double hp = y0[root.Index][1, 3], hs = sb[rj][1, 3];
            scale = Math.Abs(hp) > 1e-9 && Math.Abs(hs) > 1e-9 ? Math.Abs(hp / hs) : 1;
            var ny = (Mat[])y0.Clone();
            foreach (var bone in sc.Bones.OrderBy(x => x.Depth))
            {
                var parent = bone.BoneParent >= 0 ? sc.Bones[bone.BoneParent] : null;
                var restLocal = parent == null ? y0[bone.Index] : y0[parent.Index].Inverse() * y0[bone.Index];
                var follow = parent == null ? y0[bone.Index] : ny[parent.Index] * restLocal;
                int j;
                if (!map.TryGetValue(bone.Index, out j)) { ny[bone.Index] = follow; continue; }
                var rot = Retarget.Rot(sw[j]) * Retarget.Rot(sb[j]).Transposed3() * Retarget.Rot(y0[bone.Index]);
                var pos = bone == root ? y0[bone.Index].Position + (sw[j].Position - sb[j].Position) * scale : follow.Position;
                ny[bone.Index] = WithPos(rot, pos);
            }
            worlds = ny.Select(m => Ai * m).ToArray();
            // the fighter's bones on the part, for its hitboxes
            var ps = new Mat[n];
            for (int i = 0; i < n; i++)
            {
                int pb;
                int pa = skel[i].Parent >= 0 && skel[i].Parent < i ? skel[i].Parent : -1;
                if (partOf.TryGetValue(i, out pb)) ps[i] = WithPos(Retarget.Rot(sw[i]), ny[pb].Position);
                else if (pa < 0) ps[i] = WithPos(Retarget.Rot(sw[i]), sw[i].Position * scale);
                else
                {
                    var local = Retarget.Rot(sw[pa]).Transposed3() * WithPos(Retarget.Rot(sw[i]), new Vec3(0, 0, 0));
                    var d = Retarget.Rot(sw[pa]).Transposed3().TransformDir(sw[i].Position - sw[pa].Position) * scale;
                    ps[i] = WithPos(Retarget.Rot(ps[pa]) * local, ps[pa].Position + Retarget.Rot(ps[pa]).TransformDir(d));
                }
            }
            pose = ps.Select(ToMat4).ToArray();
            note = pt.Label + ": " + bf.Name + "'s " + slot.Script + " (" + map.Count + " bones mapped)";
            return true;
        }

        // ------------------------------------------------------------ the preview
        /// <summary>Adds a slot's parts to a source view at a game frame of the slot: each part's model posed (a clip part
        /// by its own clips and rates; a borrowed move retargeted), its skeleton in purple, its hitboxes (a clip part's
        /// rate data; a borrowed move: the fighter's script on the mapped bones). The camera fits them with the character.</summary>
        public void AddParts(RScene r, SlotEntry e, int game, bool hitboxes = true)
        {
            if (e == null || e.Parts.Count == 0) return;
            foreach (var pt in e.Parts)
            {
                var sub = new RScene();
                try
                {
                    if (pt.Borrow != null)
                    {
                        SourceModel m;
                        Mat[] w;
                        Mat4[] pose;
                        double scale;
                        string note;
                        if (BorrowPose(pt, game, out m, out w, out pose, out scale, out note))
                        {
                            sub.Meshes.AddRange(m.PoseWorlds(w));
                            sub.Skeletons.Add(m.Skeleton(w));
                            if (hitboxes)
                            {
                                var bf = Borrowed(pt.Borrow.Fighter);
                                var slot = BorrowSlot(bf, pt.Borrow);
                                sub.Hitboxes.AddRange(bf.Hitboxes(slot, Math.Min(game, bf.GameFrames(slot) - 1), pose, scale));
                            }
                        }
                        if (note != null) r.Notes.Add(note);
                    }
                    else
                    {
                        var pe = PartEntry(pt);
                        var t = Timing(pe, null);
                        if (t.Total <= 0) continue;
                        var at = t.At(Math.Min(game, t.Total - 1));
                        if (at.Piece < 0) continue;
                        var pc = t.Pieces[at.Piece];
                        sub = SourceSceneAt(pc.Source, pc.Clip, at.ClipFrame, null, null);
                        if (hitboxes) sub.Hitboxes.AddRange(SourceHitboxes(pc.Source, pc.Clip, at.ClipFrame, HitboxesFor(pe, pc)));
                        r.Notes.Add(pt.Label + ": " + pc.Clip + (pt.RatesFrom != null ? " (" + pt.RatesFrom + ")" : ""));
                    }
                }
                catch (Exception ex) { r.Notes.Add("can't pose " + pt.Label + ": " + ex.Message); continue; }
                foreach (var sk in sub.Skeletons) sk.Color = System.Drawing.Color.MediumPurple;
                Vec3 lo0, hi0;
                var before = r.Focus ?? (r.Bounds(out lo0, out hi0) ? new[] { lo0, hi0 } : null);
                r.Meshes.AddRange(sub.Meshes);
                r.Skeletons.AddRange(sub.Skeletons);
                r.Hitboxes.AddRange(sub.Hitboxes);
                r.FitKey += "|part:" + pt.Label + ":" + (pt.Borrow != null ? pt.Borrow.Fighter + pt.Borrow.Motion : string.Join(",", pt.Pieces.Select(x => x.Source)));
                Vec3 lo, hi;
                if (sub.Bounds(out lo, out hi))
                    r.Focus = before == null ? new[] { lo, hi } : RScene.Union(new[] { new RScene { Focus = before }, new RScene { Focus = new[] { lo, hi } } });
            }
        }
    }
}
