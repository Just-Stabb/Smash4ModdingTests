using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using MovesetMapper.Fbx;

namespace MovesetMapper.Core
{
    /// <summary>A clip of a source, as the slot editor lists it.</summary>
    public class ClipChoice
    {
        public string Source;
        public FbxClip Clip;
        public override string ToString() { return Source + ": " + Clip.Label; }
    }

    /// <summary>Everything the Mapper has open: the mapping file, the bone map, the base fighter and the source FBX
    /// scenes. The GUI edits it; the headless tests drive it directly.</summary>
    public class Project
    {
        public MappingFile Mapping = new MappingFile();
        public BoneMap BoneMap = new BoneMap();
        public BaseFighter Base;
        public readonly Dictionary<string, FbxScene> Scenes = new Dictionary<string, FbxScene>(StringComparer.Ordinal);
        public string MappingPath;
        public readonly List<string> Problems = new List<string>();
        public bool Dirty;

        /// <summary>ModAnimNames.txt (next to the exe): the mods' script names, for the base's folder.</summary>
        public static string ModAnimNamesPath;

        // ------------------------------------------------------------ the base fighter
        public void SetBase(string folder, string model, string motion, string script)
        {
            Base = BaseFighter.Load(folder, model, motion, script, ModAnimNamesPath);
            Mapping.BaseFighter = Path.GetFullPath(folder);
            Mapping.BaseModel = Path.GetFullPath(model);
            Mapping.BaseMotion = Path.GetFullPath(motion);
            Mapping.BaseScript = script == null ? null : Path.GetFullPath(script);
            BoneMap.Base = Base.Name;
            foreach (var s in Base.Slots)
            {
                var e = Mapping.Slot(s.Folder, s.Key);
                if (e != null && string.IsNullOrEmpty(e.Name)) e.Name = s.Script;
            }
            Dirty = true;
        }

        // ------------------------------------------------------------ sources
        public SourceRef AddSource(string path, string id = null)
        {
            path = Path.GetFullPath(path);
            var existing = Mapping.Sources.FirstOrDefault(s => string.Equals(s.File, path, StringComparison.OrdinalIgnoreCase));
            if (existing != null) return existing;
            var sc = FbxScene.Load(path);
            string baseId = id ?? Regex.Replace(Path.GetFileNameWithoutExtension(path), @"[^A-Za-z0-9_\-]+", "_");
            if (baseId.Length == 0) baseId = "source";
            string sid = baseId;
            for (int k = 2; Mapping.Source(sid) != null; k++) sid = baseId + "_" + k;
            var r = new SourceRef { Id = sid, File = path };
            Snapshot(r, sc);
            Mapping.Sources.Add(r);
            Scenes[sid] = sc;
            if (sc.MeshData.Count == 0) r.Model = AutoModel(r, sc);
            Dirty = true;
            return r;
        }

        static void Snapshot(SourceRef r, FbxScene sc)
        {
            r.Clips.Clear();
            foreach (var c in sc.Clips) r.Clips.Add(new ClipRef { Name = c.Name, Frames = c.Frames, Fps = c.Fps });
        }

        /// <summary>Every .fbx file in a folder (not its subfolders), by name: one clip a file, or several.</summary>
        /// <summary>Every .fbx file in a folder as a source, but for companion files (ANIM@SKELETON.fbx next to an
        /// ANIM.fbx: another skeleton's part of that clip, which the preview draws with the clip).</summary>
        public List<SourceRef> AddFolder(string dir)
        {
            var added = new List<SourceRef>();
            foreach (var f in Directory.GetFiles(dir).Where(f => f.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)).OrderBy(f => f, StringComparer.OrdinalIgnoreCase))
            {
                if (IsCompanion(f)) continue;
                try { added.Add(AddSource(f)); }
                catch (FbxException e) { Problems.Add(e.Message); }
            }
            return added;
        }

        public void RemoveSource(string id)
        {
            Mapping.Sources.RemoveAll(s => s.Id == id);
            Scenes.Remove(id);
            Dirty = true;
        }

        public IEnumerable<ClipChoice> AllClips()
        {
            foreach (var s in Mapping.Sources)
            {
                FbxScene sc;
                if (!Scenes.TryGetValue(s.Id, out sc)) continue;
                foreach (var c in sc.Clips) yield return new ClipChoice { Source = s.Id, Clip = c };
            }
        }

        public FbxClip Clip(string source, string clip)
        {
            FbxScene sc;
            return source != null && Scenes.TryGetValue(source, out sc) ? sc.Clip(clip) : null;
        }

        /// <summary>The scene that stands for the source rig: the one with the most bones.</summary>
        public FbxScene RigScene
        {
            get { return Mapping.Sources.Select(s => { FbxScene sc; return Scenes.TryGetValue(s.Id, out sc) ? sc : null; }).Where(x => x != null).OrderByDescending(x => x.Bones.Count).FirstOrDefault(); }
        }


        // ------------------------------------------------------------ preview models
        readonly Dictionary<string, SourceModel> modelCache = new Dictionary<string, SourceModel>(StringComparer.OrdinalIgnoreCase);
        readonly Dictionary<string, FbxScene> sceneCache = new Dictionary<string, FbxScene>(StringComparer.OrdinalIgnoreCase);
        readonly Dictionary<string, List<string>> dirModels = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
        readonly Dictionary<string, Dictionary<string, List<int[]>>> sidecars = new Dictionary<string, Dictionary<string, List<int[]>>>(StringComparer.OrdinalIgnoreCase);

        /// <summary>An FBX scene by path (a source's own scene when it is one), cached; null when it can't be read.</summary>
        public FbxScene LoadScene(string path)
        {
            if (string.IsNullOrEmpty(path)) return null;
            path = Path.GetFullPath(path);
            var own = Mapping.Sources.FirstOrDefault(s => string.Equals(s.File, path, StringComparison.OrdinalIgnoreCase));
            FbxScene sc;
            if (own != null && Scenes.TryGetValue(own.Id, out sc)) return sc;
            if (sceneCache.TryGetValue(path, out sc)) return sc;
            try { sc = FbxScene.Load(path); } catch (Exception) { sc = null; }
            return sceneCache[path] = sc;
        }

        /// <summary>A model FBX ready to pose (cached), or null when it can't be read.</summary>
        public SourceModel LoadModel(string path)
        {
            if (string.IsNullOrEmpty(path)) return null;
            path = Path.GetFullPath(path);
            SourceModel m;
            if (modelCache.TryGetValue(path, out m) && (m == null || m.Scene == LoadScene(path))) return m;
            var sc = LoadScene(path);
            return modelCache[path] = sc == null ? null : new SourceModel(sc);
        }

        /// <summary>Quick look at a file's start: an FBX whose header (Definitions) names Geometry objects. Animation-only
        /// files (one clip a file, hundreds in a folder) don't, so the folder is scanned without parsing them.</summary>
        public static bool MightHaveMeshes(string path)
        {
            try
            {
                using (var f = File.OpenRead(path))
                {
                    var buf = new byte[(int)Math.Min(f.Length, 1 << 18)];
                    int n = 0;
                    while (n < buf.Length) { int r = f.Read(buf, n, buf.Length - n); if (r <= 0) break; n += r; }
                    var key = System.Text.Encoding.ASCII.GetBytes("Geometry");
                    for (int i = 0; i + key.Length <= n; i++)
                    {
                        int k = 0;
                        while (k < key.Length && buf[i + k] == key[k]) k++;
                        if (k == key.Length) return true;
                    }
                }
            }
            catch (Exception) { }
            return false;
        }

        /// <summary>The FBX files in a folder that have meshes (by name).</summary>
        public List<string> ModelFilesIn(string dir)
        {
            List<string> l;
            if (dir == null || !Directory.Exists(dir)) return new List<string>();
            dir = Path.GetFullPath(dir);
            if (dirModels.TryGetValue(dir, out l)) return l;
            l = Directory.GetFiles(dir).Where(f => f.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase) && Path.GetFileName(f).IndexOf('@') < 0)
                         .OrderBy(f => f, StringComparer.Ordinal).Where(MightHaveMeshes)
                         .Where(f => { var sc = LoadScene(f); return sc != null && sc.MeshData.Count > 0; }).ToList();
            return dirModels[dir] = l;
        }

        /// <summary>A model FBX for a source with no meshes of its own: of the files with meshes in its folder, then its
        /// parent folder, the one with the most of the source's bones (by name; at least half of the smaller rig).
        /// Null when none fits.</summary>
        public string AutoModel(SourceRef s, FbxScene sc)
        {
            if (sc == null || sc.Bones.Count == 0 || s.File == null) return null;
            string dir = Path.GetDirectoryName(Path.GetFullPath(s.File));
            var cands = ModelFilesIn(dir).Concat(ModelFilesIn(Path.GetDirectoryName(dir))).Where(f => !string.Equals(f, s.File, StringComparison.OrdinalIgnoreCase));
            string best = null;
            int bestN = 0;
            foreach (var f in cands)
            {
                var m = LoadScene(f);
                if (m == null) continue;
                int n = m.BonesIn(sc);
                if (n > bestN && n >= Math.Max(1, (Math.Min(m.Bones.Count, sc.Bones.Count) + 1) / 2)) { best = f; bestN = n; }
            }
            return best;
        }

        /// <summary>The model file a source's clips drive: its own model setting, else the source itself when it has
        /// meshes, else null.</summary>
        public string ModelPathFor(SourceRef s)
        {
            if (s == null) return null;
            if (s.Model != null) return s.Model;
            FbxScene sc;
            return Scenes.TryGetValue(s.Id, out sc) && sc.MeshData.Count > 0 ? s.File : null;
        }

        public SourceModel ModelFor(string sourceId) { return LoadModel(ModelPathFor(Mapping.Source(sourceId))); }

        public void SetSourceModel(string sourceId, string path)
        {
            var s = Mapping.Source(sourceId);
            if (s == null) return;
            s.Model = string.IsNullOrEmpty(path) ? null : Path.GetFullPath(path);
            if (s.Model != null && string.Equals(s.Model, s.File, StringComparison.OrdinalIgnoreCase)) s.Model = null;
            Dirty = true;
        }

        public bool AddModel(string path)
        {
            path = Path.GetFullPath(path);
            if (Mapping.Models.Any(x => string.Equals(x, path, StringComparison.OrdinalIgnoreCase))) return false;
            var m = LoadModel(path);
            if (m == null) throw new FbxException(Path.GetFileName(path) + ": can't be read");
            if (!m.HasMeshes) throw new FbxException(Path.GetFileName(path) + ": no meshes");
            Mapping.Models.Add(path);
            Dirty = true;
            return true;
        }

        public void RemoveModel(string path)
        {
            Mapping.Models.RemoveAll(x => string.Equals(x, path, StringComparison.OrdinalIgnoreCase));
            Dirty = true;
        }

        /// <summary>The animation files that go with a clip file: STEM@SKELETON.fbx in its folder (the same animation
        /// for another skeleton: tools/xfbin_to_fbx.py writes one for each other character / prop the animation moves).</summary>
        /// <summary>ANIM@SKELETON.fbx with an ANIM.fbx next to it.</summary>
        public static bool IsCompanion(string file)
        {
            string n = Path.GetFileNameWithoutExtension(file);
            int at = n.IndexOf('@');
            return at > 0 && File.Exists(Path.Combine(Path.GetDirectoryName(Path.GetFullPath(file)), n.Substring(0, at) + Path.GetExtension(file)));
        }

        public static List<string> CompanionFiles(string file)
        {
            if (string.IsNullOrEmpty(file)) return new List<string>();
            string dir = Path.GetDirectoryName(Path.GetFullPath(file)), stem = Path.GetFileNameWithoutExtension(file);
            if (!Directory.Exists(dir) || stem.IndexOf('@') >= 0) return new List<string>();
            return Directory.GetFiles(dir, stem + "@*").Where(f => f.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase))
                            .OrderBy(f => f, StringComparer.Ordinal).ToList();
        }

        /// <summary>The frame ranges each companion file shows in, from the converter's sidecar (STEM.json: clumps[].fbx
        /// and visible_frames), by file name; empty when there's no sidecar.</summary>
        public Dictionary<string, List<int[]>> Sidecar(string file)
        {
            string side = Path.ChangeExtension(Path.GetFullPath(file), ".json");
            Dictionary<string, List<int[]>> o;
            if (sidecars.TryGetValue(side, out o)) return o;
            o = new Dictionary<string, List<int[]>>(StringComparer.OrdinalIgnoreCase);
            try
            {
                if (File.Exists(side))
                    foreach (var c in (Json.List(Json.Get(Json.Obj(Json.Parse(File.ReadAllText(side))), "clumps")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                    {
                        string fbx = Json.GetString(c, "fbx");
                        var vf = Json.List(Json.Get(c, "visible_frames"));
                        if (string.IsNullOrEmpty(fbx) || vf == null) continue;
                        var ranges = vf.Select(Json.List).Where(r => r != null && r.Count >= 2)
                                       .Select(r => new[] { (int)Convert.ToDouble(r[0]), (int)Convert.ToDouble(r[1]) }).ToList();
                        o[Path.GetFileName(fbx.Replace('\\', '/'))] = ranges;
                    }
            }
            catch (Exception) { }
            return sidecars[side] = o;
        }

        /// <summary>The models the source view draws for a clip: the source's model posed by the clip; for each
        /// STEM@SKELETON.fbx next to the clip's file, the model (the source's or an extra one) with the most of its
        /// bones, posed by it (shown in its sidecar's visible frames); every extra model whose skeleton the clip itself
        /// moves (at least half its bones by name).</summary>
        public List<PoseInstance> Instances(string sourceId, string clipName)
        {
            var o = new List<PoseInstance>();
            var src = Mapping.Source(sourceId);
            FbxScene sc;
            if (src == null || !Scenes.TryGetValue(sourceId, out sc)) return o;
            var clip = sc.Clip(clipName);
            var main = ModelFor(sourceId);
            if (main != null) o.Add(new PoseInstance { Model = main, Anim = sc, Clip = clip, Why = Path.GetFileName(main.Path) });
            var extras = Mapping.Models.Select(LoadModel).Where(m => m != null && m.HasMeshes && m != main).ToList();
            var cands = (main != null ? new[] { main } : new SourceModel[0]).Concat(extras).ToList();
            var side = Sidecar(src.File);
            foreach (var f in CompanionFiles(src.File))
            {
                var an = LoadScene(f);
                if (an == null || an.Bones.Count == 0) continue;
                SourceModel best = null;
                int bestN = 0;
                foreach (var m in cands)
                {
                    int n = m.Scene.BonesIn(an);
                    if (n > bestN && n >= Math.Max(1, (m.Scene.Bones.Count + 1) / 2)) { best = m; bestN = n; }
                }
                if (best == null) continue;
                List<int[]> vis;
                side.TryGetValue(Path.GetFileName(f), out vis);
                o.Add(new PoseInstance { Model = best, Anim = an, Clip = an.Clips.FirstOrDefault(), Visible = vis,
                                         Why = Path.GetFileName(best.Path) + " by " + Path.GetFileName(f) });
            }
            foreach (var m in extras)
                if (m.Scene.BonesIn(sc) >= Math.Max(1, (m.Scene.Bones.Count + 1) / 2) && !o.Any(i => i.Model == m && i.Anim == sc))
                    o.Add(new PoseInstance { Model = m, Anim = sc, Clip = clip, Why = Path.GetFileName(m.Path) });
            return o;
        }

        /// <summary>The source view at a clip frame: the instances' meshes (those visible at the frame) and skeletons.</summary>
        public RScene SourceScene(string sourceId, string clipName, double frame, ICollection<string> highlight = null, ICollection<string> dim = null)
        {
            var r = SourceSceneAt(sourceId, clipName, frame, highlight, dim);
            if (clipName != null) r.Focus = ClipFocus(sourceId, clipName) ?? r.Focus;
            return r;
        }

        readonly Dictionary<string, Vec3[]> clipFocus = new Dictionary<string, Vec3[]>(StringComparer.Ordinal);

        /// <summary>The box the source's own model stays in over the whole clip (7 frames sampled), so the camera,
        /// fitted once a clip, keeps the move in view.</summary>
        Vec3[] ClipFocus(string sourceId, string clipName)
        {
            FbxScene sc;
            if (!Scenes.TryGetValue(sourceId, out sc)) return null;
            var clip = sc.Clip(clipName);
            if (clip == null) return null;
            var src = Mapping.Source(sourceId);
            string key = sourceId + "|" + clipName + "|" + ModelPathFor(src) + "|" + string.Join("|", Mapping.Models);
            Vec3[] f;
            if (clipFocus.TryGetValue(key, out f)) return f;
            var frames = Enumerable.Range(0, 7).Select(k => Math.Round(k * (clip.Frames - 1) / 6.0)).Distinct();
            return clipFocus[key] = RScene.Union(frames.Select(fr => SourceSceneAt(sourceId, clipName, fr, null, null)));
        }

        RScene SourceSceneAt(string sourceId, string clipName, double frame, ICollection<string> highlight, ICollection<string> dim)
        {
            var r = new RScene { FitKey = "src|" + sourceId + "|" + clipName };
            FbxScene sc;
            if (sourceId == null || !Scenes.TryGetValue(sourceId, out sc)) return r;
            var clip = clipName == null ? null : sc.Clip(clipName);
            var inst = Instances(sourceId, clipName);
            int hidden = 0;
            foreach (var i in inst)
            {
                if (!i.VisibleAt(frame)) { hidden++; continue; }
                var worlds = i.Model.Scene.ModelWorldsFrom(i.Anim, i.Anim == sc ? clip : i.Clip, frame);
                if (clip == null && i.Anim == sc) worlds = i.Model.Scene.ModelWorldsFrom(sc, null, 0);
                r.Meshes.AddRange(i.Model.PoseWorlds(worlds, highlight));
                var sk = i.Model.Skeleton(worlds, highlight, dim);
                if (i != inst[0]) sk.Color = System.Drawing.Color.MediumPurple;
                r.Skeletons.Add(sk);
                Vec3 lo, hi;
                if (i == inst[0] && inst.Count > 1 && r.Bounds(out lo, out hi)) r.Focus = new[] { lo, hi };
            }
            if (inst.Count == 0)
            {
                // no model: the clip's own skeleton
                var m = new SourceModel(sc);
                r.Skeletons.Add(m.Skeleton(sc.ModelWorlds(clip, frame), highlight, dim));
                r.Notes.Add("no model FBX for " + sourceId + " (set one in 1. Project)");
            }
            if (hidden > 0) r.Notes.Add(hidden + " extra model" + (hidden == 1 ? "" : "s") + " hidden on this frame (the clip's .json visible_frames)");
            return r;
        }

        /// <summary>The source model of the rig (the rig scene's source), at rest, for the skeleton map's preview.</summary>
        public RScene RigScene3D(ICollection<string> highlight, ICollection<string> dim)
        {
            var rig = RigScene;
            var r = new RScene { FitKey = "rig" };
            if (rig == null) return r;
            var src = Mapping.Sources.FirstOrDefault(s => { FbxScene sc; return Scenes.TryGetValue(s.Id, out sc) && sc == rig; });
            var m = src == null ? null : ModelFor(src.Id);
            if (m == null)
            {
                m = new SourceModel(rig);
                r.Notes.Add("no model FBX: the skeleton only");
            }
            var w = m.Scene.ModelWorlds(null, 0);
            r.Meshes.AddRange(m.PoseWorlds(w, highlight));
            r.Skeletons.Add(m.Skeleton(w, highlight, dim));
            r.FitKey = "rig|" + m.Path;
            return r;
        }

        // ------------------------------------------------------------ bones
        /// <summary>The source rig's bones (every source's, the rig scene's first), rest positions Y up.</summary>
        public List<BoneInfo> SourceBones()
        {
            var list = new List<BoneInfo>();
            var seen = new HashSet<string>(StringComparer.Ordinal);
            var scenes = new List<FbxScene>();
            if (RigScene != null) scenes.Add(RigScene);
            scenes.AddRange(Scenes.Values.Where(s => s != RigScene));
            foreach (var sc in scenes)
            {
                var pos = sc.BonePositions(null, 0);
                foreach (var b in sc.Bones)
                {
                    if (!seen.Add(b.Name)) continue;
                    list.Add(new BoneInfo { Name = b.Name, Pos = pos[b.BoneIndex], Depth = b.Depth,
                                            Parent = b.BoneParent < 0 ? -1 : list.FindIndex(x => x.Name == sc.Bones[b.BoneParent].Name) });
                }
            }
            return list;
        }

        public List<BoneInfo> BaseBones()
        {
            if (Base == null) return new List<BoneInfo>();
            var pos = Base.RestPositions();
            var bones = Base.Skeleton.Bones;
            var outp = new List<BoneInfo>();
            for (int i = 0; i < bones.Count; i++)
            {
                int p = bones[i].Parent >= 0 && bones[i].Parent < i ? bones[i].Parent : -1;
                outp.Add(new BoneInfo { Name = bones[i].Name, Parent = p, Pos = pos[i], Depth = p < 0 ? 0 : outp[p].Depth + 1 });
            }
            return outp;
        }

        /// <summary>Auto-suggest the bone map (keepUser: the user's own choices stay).</summary>
        public void SuggestBones(bool keepUser = true)
        {
            var keep = keepUser ? BoneMap.Bones.Where(kv => kv.Value.By == "user").ToDictionary(kv => kv.Key, kv => kv.Value) : null;
            var s = BoneMatcher.Suggest(SourceBones(), BaseBones(), keep);
            BoneMap.Bones.Clear();
            foreach (var kv in s) BoneMap.Bones[kv.Key] = kv.Value;
            UpdateRig();
            Dirty = true;
        }

        public void UpdateRig()
        {
            var rig = RigScene;
            if (rig != null) { BoneMap.RigBones = rig.Bones.Count; BoneMap.RigSignature = rig.Signature; }
            if (Base != null) BoneMap.Base = Base.Name;
        }

        /// <summary>A bone map file's decisions applied to the current rig's bones (by name); the number applied.</summary>
        public int ApplyBoneMap(BoneMap m)
        {
            var names = new HashSet<string>(SourceBones().Select(b => b.Name), StringComparer.Ordinal);
            int n = 0;
            foreach (var kv in m.Bones)
                if (names.Count == 0 || names.Contains(kv.Key)) { BoneMap.Bones[kv.Key] = kv.Value.Clone(); n++; }
            UpdateRig();
            Dirty = true;
            return n;
        }

        // ------------------------------------------------------------ slots
        /// <summary>The base's slots and the mapping's new slots, in list order.</summary>
        public List<SlotInfo> AllSlots()
        {
            var list = Base == null ? new List<SlotInfo>() : Base.Slots.ToList();
            foreach (var f in Mapping.Slots)
                foreach (var kv in f.Value)
                    if (kv.Value.New && !list.Any(s => s.Folder == f.Key && s.Key == kv.Key))
                        list.Add(new SlotInfo { Folder = f.Key, Key = kv.Key, Script = string.IsNullOrEmpty(kv.Value.Name) ? SlotGroups.ScriptName(kv.Key) : kv.Value.Name,
                                                Group = SlotGroups.Group(f.Key, kv.Key), IsNew = true });
            return list;
        }

        public SlotEntry Entry(SlotInfo s, bool create)
        {
            var e = Mapping.Slot(s.Folder, s.Key, create);
            if (e != null && string.IsNullOrEmpty(e.Name)) e.Name = s.Script;
            if (e != null && s.IsNew) e.New = true;
            return e;
        }

        public string NewSlotProblem(string folder, string key)
        {
            if (!Regex.IsMatch(key ?? "", @"^[A-Z]\d\d[A-Za-z0-9_]+$")) return "a slot key is a capital letter, two digits and a name (e.g. D00SpecialNHold)";
            if (AllSlots().Any(s => s.Folder == folder && s.Key == key)) return folder + "/" + key + " already exists";
            return null;
        }

        public SlotInfo AddNewSlot(string folder, string key)
        {
            string p = NewSlotProblem(folder, key);
            if (p != null) throw new ArgumentException(p);
            var e = Mapping.Slot(folder, key, true);
            e.New = true;
            e.Name = SlotGroups.ScriptName(key);
            Dirty = true;
            return AllSlots().First(s => s.Folder == folder && s.Key == key);
        }

        public void RemoveNewSlot(SlotInfo s)
        {
            SortedDictionary<string, SlotEntry> f;
            if (s.IsNew && Mapping.Slots.TryGetValue(s.Folder, out f)) { f.Remove(s.Key); Dirty = true; }
        }

        /// <summary>(slots from the source, kept, undecided, total)</summary>
        public int[] Counts()
        {
            var all = AllSlots();
            int src = 0, keep = 0;
            foreach (var s in all)
            {
                var e = Mapping.Slot(s.Folder, s.Key);
                if (e == null || e.Use == null) continue;
                if (e.Use == "source") src++; else keep++;
            }
            return new[] { src, keep, all.Count - src - keep, all.Count };
        }

        /// <summary>The problems a builder would refuse (the light version of tools/moveset_mapper.py's check).</summary>
        public List<string> Check()
        {
            var p = new List<string>();
            foreach (var f in Mapping.Slots)
                foreach (var kv in f.Value)
                {
                    var e = kv.Value;
                    if (e.Use != "source") continue;
                    if (e.Pieces.Count == 0) p.Add(f.Key + "/" + kv.Key + ": from the source with no clip");
                    foreach (var pc in e.Pieces)
                    {
                        var c = Clip(pc.Source, pc.Clip);
                        if (c == null) p.Add(f.Key + "/" + kv.Key + ": no clip " + pc.Source + ": " + pc.Clip);
                        else if (pc.First < 0 || pc.Last < pc.First || pc.Last >= c.Frames)
                            p.Add(string.Format("{0}/{1}: frames {2} - {3} outside {4} (0 - {5})", f.Key, kv.Key, pc.First, pc.Last, pc.Clip, c.Frames - 1));
                    }
                }
            return p;
        }

        // ------------------------------------------------------------ files
        public string DefaultBoneMapPath(string mappingPath)
        {
            string stem = Path.GetFileNameWithoutExtension(mappingPath);
            if (stem.EndsWith(".mapping", StringComparison.OrdinalIgnoreCase)) stem = stem.Substring(0, stem.Length - 8);
            return Path.Combine(Path.GetDirectoryName(Path.GetFullPath(mappingPath)), stem + ".bonemap.json");
        }

        /// <summary>Saves the mapping file and its bone map (next to it unless it has one already).</summary>
        public void Save(string path)
        {
            path = Path.GetFullPath(path);
            if (Mapping.BoneMapPath == null) Mapping.BoneMapPath = DefaultBoneMapPath(path);
            foreach (var s in Mapping.Sources)
            {
                FbxScene sc;
                if (Scenes.TryGetValue(s.Id, out sc)) Snapshot(s, sc);
            }
            UpdateRig();
            BoneMap.Save(Mapping.BoneMapPath);
            Mapping.Save(path);
            MappingPath = path;
            Dirty = false;
        }

        /// <summary>Opens a mapping file: its base fighter, its sources and its bone map; what can't be read goes to Problems.</summary>
        public static Project Open(string path)
        {
            var p = new Project { Mapping = MappingFile.Load(path), MappingPath = Path.GetFullPath(path) };
            var m = p.Mapping;
            if (m.BaseFighter != null)
            {
                try
                {
                    p.Base = BaseFighter.Load(m.BaseFighter, m.BaseModel, m.BaseMotion, m.BaseScript != null && Directory.Exists(m.BaseScript) ? m.BaseScript : null, ModAnimNamesPath);
                }
                catch (Exception e) { p.Problems.Add("base fighter: " + e.Message); }
            }
            foreach (var s in m.Sources)
            {
                try
                {
                    var sc = p.Scenes[s.Id] = FbxScene.Load(s.File);
                    if (s.Model == null && sc.MeshData.Count == 0) s.Model = p.AutoModel(s, sc);
                    else if (s.Model != null && !File.Exists(s.Model)) p.Problems.Add("source " + s.Id + ": no model file " + s.Model);
                }
                catch (Exception e) { p.Problems.Add("source " + s.Id + ": " + e.Message); }
            }
            foreach (var x in m.Models.Where(x => !File.Exists(x))) p.Problems.Add("extra model: no file " + x);
            if (m.BoneMapPath != null)
            {
                try { if (File.Exists(m.BoneMapPath)) p.BoneMap = BoneMap.Load(m.BoneMapPath); else p.Problems.Add("bone map: no file " + m.BoneMapPath); }
                catch (Exception e) { p.Problems.Add("bone map: " + e.Message); }
            }
            p.Dirty = false;
            return p;
        }
    }
}
