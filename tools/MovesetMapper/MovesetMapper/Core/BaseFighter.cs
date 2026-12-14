using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Text.RegularExpressions;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;
using Sm4shCommand;
using Sm4shCommand.Viewer;
using ViewerHitbox = Sm4shCommand.Viewer.HitboxData;

namespace MovesetMapper.Core
{
    /// <summary>One motion slot of the base fighter (or a new one the mapping adds).</summary>
    public class SlotInfo
    {
        public string Folder, Key;           // motion folder (body, bodyentry ...) and motion key (C00Attack11)
        public string Script;                // the script name, as Sm4shCommand names it (Attack11)
        public string Group;                 // SlotGroups id
        public int? Frames;                  // the base motion's length (null: a new slot)
        public bool HasScript;               // game.bin has a script for it
        public bool IsNew;
        public string Id { get { return Folder + "/" + Key; } }
        public string Friendly { get { return SlotGroups.Friendly(Script); } }
    }

    /// <summary>The base Smash 4 fighter: its skeleton (model.vbn, Sm4shCommand's Hitbox Viewer reader), its motion
    /// slots (every body* motion folder's main.pac, named as Sm4shCommand names their scripts) and, optionally, which of
    /// them have a game script (script/animcmd/body/game.bin).</summary>
    public class BaseFighter
    {
        public string Folder, ModelPath, MotionPath, ScriptPath;
        public string Name;                  // the fighter folder's name
        public string Prefix;                // the motion file prefix, e.g. FitMarioBodyMain
        public Skeleton Skeleton;
        public readonly List<SlotInfo> Slots = new List<SlotInfo>();
        public readonly List<string> MotionFolders = new List<string>();
        public readonly List<string> Notes = new List<string>();
        public HashSet<uint> ScriptHashes = new HashSet<uint>();
        public List<string> ModNames = new List<string>();

        public IEnumerable<string> BoneNames { get { return Skeleton.Bones.Select(b => b.Name); } }

        /// <summary>The usual places in a fighter folder (fighter/NAME): model/body/c00/model.vbn, motion,
        /// script/animcmd/body (null when missing).</summary>
        public static void Guess(string folder, out string model, out string motion, out string script)
        {
            model = Path.Combine(folder, "model", "body", "c00", "model.vbn");
            if (!File.Exists(model))
            {
                var any = Directory.Exists(Path.Combine(folder, "model")) ?
                    Directory.GetFiles(Path.Combine(folder, "model"), "model.vbn", SearchOption.AllDirectories).OrderBy(x => x, StringComparer.Ordinal).FirstOrDefault() : null;
                model = any ?? model;
            }
            motion = Path.Combine(folder, "motion");
            script = Path.Combine(folder, "script", "animcmd", "body");
            if (!Directory.Exists(script)) script = null;
        }

        public static BaseFighter Load(string folder, string model, string motion, string script, string modAnimNames = null)
        {
            var b = new BaseFighter { Folder = folder, ModelPath = model, MotionPath = motion, ScriptPath = script };
            b.Name = folder == null ? "" : new DirectoryInfo(folder).Name;
            if (model == null || !File.Exists(model)) throw new IOException("no model.vbn at " + model);
            b.Skeleton = Skeleton.Load(model);
            if (b.Skeleton.Bones.Count == 0) throw new IOException(model + ": no bones");
            if (motion == null || !Directory.Exists(motion)) throw new IOException("no motion folder at " + motion);
            if (script != null && Directory.Exists(script))
            {
                ReadCommandDefinitions();
                b.ScriptHashes = new HashSet<uint>(ScriptFileSet.HashesIn(Path.Combine(script, "game.bin")));
                if (modAnimNames != null && File.Exists(modAnimNames))
                    try { b.ModNames = ScriptFileSet.ModNames(File.ReadAllLines(modAnimNames), script); }
                    catch (Exception e) { b.Notes.Add("ModAnimNames.txt: " + e.Message); }
            }
            var rx = new Regex(@"^(.*Main)([A-Z]\d\d.*)\.omo$");
            bool bodyPrefix = false;
            foreach (var dir in Directory.GetDirectories(motion).OrderBy(x => x, StringComparer.Ordinal))
            {
                string f = Path.GetFileName(dir);
                string pac = Path.Combine(dir, "main.pac");
                if (!f.StartsWith("body", StringComparison.OrdinalIgnoreCase) || !File.Exists(pac)) continue;
                Dictionary<string, byte[]> files;
                try { files = Pac.Load(pac); }
                catch (Exception e) { b.Notes.Add(f + "/main.pac: " + e.Message); continue; }
                b.MotionFolders.Add(f);
                foreach (var name in files.Keys.OrderBy(x => x, StringComparer.Ordinal))
                {
                    var m = rx.Match(name);
                    if (!m.Success) continue;
                    if (f == "body" ? !bodyPrefix : b.Prefix == null)
                    {
                        b.Prefix = m.Groups[1].Value;
                        bodyPrefix = f == "body";
                    }
                    int? frames = null;
                    try { frames = new Omo(files[name]).Frames; }
                    catch (Exception) { b.Notes.Add(f + "/" + name + ": not a readable OMO"); }
                    string key = m.Groups[2].Value;
                    string scr = SlotGroups.ScriptName(key);
                    b.Slots.Add(new SlotInfo
                    {
                        Folder = f, Key = key, Script = scr, Group = SlotGroups.Group(f, key), Frames = frames,
                        HasScript = b.ScriptHashes.Contains(ScriptFileSet.Hash(scr)),
                    });
                }
            }
            if (b.MotionFolders.Count == 0) throw new IOException("no body motion folder (body/main.pac) in " + motion);
            return b;
        }

        public SlotInfo Slot(string folder, string key) { return Slots.FirstOrDefault(s => s.Folder == folder && s.Key == key); }

        /// <summary>The bones' rest positions (Y up, the fighter facing +Z, its left at +X).</summary>
        public Vec3[] RestPositions()
        {
            var w = Skeleton.World(null, 0);
            return w.Select(m => new Vec3(m[0, 3], m[1, 3], m[2, 3])).ToArray();
        }

        readonly Dictionary<string, Dictionary<string, byte[]>> pacs = new Dictionary<string, Dictionary<string, byte[]>>();
        readonly Dictionary<string, FighterAssets> parts = new Dictionary<string, FighterAssets>();
        readonly Dictionary<string, Omo> omos = new Dictionary<string, Omo>();

        /// <summary>A slot's motion (its main.pac OMO, with the part animations next to it: the hands' lhand / rhand.pac
        /// and the props', as Sm4shCommand's FighterAssets.PartsOf finds them), or null if it can't be read.</summary>
        public Omo Motion(SlotInfo slot)
        {
            if (slot == null) return null;
            Omo omo;
            if (omos.TryGetValue(slot.Id, out omo)) return omo;
            omo = null;
            try
            {
                Dictionary<string, byte[]> files;
                string dir = Path.Combine(MotionPath, slot.Folder);
                if (!pacs.TryGetValue(slot.Folder, out files))
                    pacs[slot.Folder] = files = Pac.Load(Path.Combine(dir, "main.pac"));
                string name = Prefix + slot.Key + ".omo";
                if (!files.ContainsKey(name))
                    name = files.Keys.FirstOrDefault(n => n.EndsWith(slot.Key + ".omo", StringComparison.OrdinalIgnoreCase));
                if (name != null)
                {
                    omo = new Omo(files[name]);
                    FighterAssets fa;
                    if (!parts.TryGetValue(slot.Folder, out fa))
                    {
                        parts[slot.Folder] = fa = new FighterAssets();
                        try { fa.LoadParts(dir); } catch (Exception) { }
                    }
                    try { omo.Parts = fa.PartsOf(name); } catch (Exception) { }
                }
            }
            catch (Exception) { omo = null; }
            return omos[slot.Id] = omo;
        }

        /// <summary>The bones' world matrices in a slot's motion at a frame (slot null or unreadable: the bind pose).</summary>
        public Mat4[] World(SlotInfo slot, float frame)
        {
            var omo = Motion(slot);
            return Skeleton.World(omo, omo == null ? 0 : Math.Min(frame, Math.Max(0, omo.Frames - 1)));
        }

        /// <summary>The bones' positions in a motion at a frame (the slot's main.pac OMO; null if it can't be read).</summary>
        public Vec3[] MotionPositions(SlotInfo slot, float frame)
        {
            if (Motion(slot) == null) return null;
            return World(slot, frame).Select(m => new Vec3(m[0, 3], m[1, 3], m[2, 3])).ToArray();
        }

        bool modelTried;
        BaseModel model;
        public string ModelProblem;

        /// <summary>The model (model.nud / model.nut next to the model.vbn), or null (ModelProblem says why).</summary>
        public BaseModel Model
        {
            get
            {
                if (modelTried) return model;
                modelTried = true;
                try
                {
                    model = BaseModel.Load(Skeleton, ModelPath);
                    if (model == null) ModelProblem = "no model.nud next to " + Path.GetFileName(ModelPath) + ": the skeleton only";
                }
                catch (Exception e) { ModelProblem = "model.nud: " + e.Message; model = null; }
                return model;
            }
        }

        /// <summary>The base view: the model (or, without one, the skeleton) in a slot's motion at a frame.</summary>
        public RScene Scene(SlotInfo slot, float frame, ICollection<string> highlight = null) { return Scene(slot, frame, highlight, true); }

        RScene Scene(SlotInfo slot, float frame, ICollection<string> highlight, bool focus)
        {
            var r = new RScene { FitKey = "base|" + (slot == null ? "" : slot.Id) };
            var w = World(slot, frame);
            var hi = highlight == null ? null : new HashSet<int>(Skeleton.Bones.Select((b, i) => i).Where(i => highlight.Contains(Skeleton.Bones[i].Name)));
            if (Model != null) r.Meshes.AddRange(Model.Pose(w, hi));
            else if (ModelProblem != null) r.Notes.Add(ModelProblem);
            r.Skeletons.Add(BaseModel.SkeletonOf(Skeleton, w, hi));
            if (focus) r.Focus = MotionFocus(slot);
            return r;
        }

        // ------------------------------------------------------------ the base's own hitboxes: its scripts, run by the Hitbox Viewer's engine
        /// <summary>Sm4shCommand's command definitions (Events.cfg; null: the one next to the exe), read once before a script
        /// is, as Sm4shCommand reads them at start: the commands SALT doesn't know built in are then read at their right
        /// sizes (without it a vanilla game.bin's scripts would be misread after the first such command).</summary>
        public static string EventsPath;
        public static string EventsProblem;
        static bool eventsRead;

        public static void ReadCommandDefinitions()
        {
            if (eventsRead) return;
            eventsRead = true;
            string p = EventsPath ?? Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Events.cfg");
            if (!File.Exists(p)) { EventsProblem = "no Events.cfg next to the exe: only SALT's built-in commands are read"; return; }
            try { ACMD_INFO.OverrideInfo(p, new List<string>()); }
            catch (Exception e) { EventsProblem = "Events.cfg: " + e.Message; }
        }

        ViewerScripts scripts;
        readonly Dictionary<string, List<FrameState>> runs = new Dictionary<string, List<FrameState>>(StringComparer.Ordinal);
        public string ScriptProblem;

        /// <summary>A slot's scripts as Sm4shCommand's Hitbox Viewer runs them, a FrameState a game frame (index 0: the
        /// first): its game script from game.bin (with the effect / sound / expression scripts of the same name beside it,
        /// HitboxRunner.Others, as the viewer runs them: any of them can make hitboxes), read by the viewer's ViewerScripts,
        /// run by its HitboxRunner (If conditions true, frame speed on: the viewer's defaults) for 600 game frames and cut
        /// where the viewer cuts it: the game frame the motion reaches its last frame on. Null when the slot has no script
        /// (or it can't be read: ScriptProblem says why).</summary>
        public List<FrameState> ScriptFrames(SlotInfo slot)
        {
            if (slot == null || ScriptPath == null || !slot.HasScript) return null;
            List<FrameState> f;
            if (runs.TryGetValue(slot.Id, out f)) return f;
            f = null;
            try
            {
                ReadCommandDefinitions();
                if (scripts == null) scripts = new ViewerScripts(ScriptPath, () => Enumerable.Empty<KeyValuePair<string, IScriptCollection>>());
                uint crc = ScriptFileSet.Hash(slot.Script);
                var game = scripts.Get("game", crc);
                var others = new List<HitboxRunner.ScriptSource>();
                foreach (var kind in new[] { "effect", "sound", "expression" })
                {
                    var c = scripts.Get(kind, crc);
                    if (c != null) others.Add(new HitboxRunner.ScriptSource { Kind = kind, Commands = c, GetScript = scripts.Getter(kind) });
                }
                if (game != null || others.Count > 0)
                {
                    var runner = new HitboxRunner { ConditionsTrue = true, UseFrameSpeed = true, GetScript = scripts.Getter("game"), Others = others };
                    var probe = runner.Run(game ?? new List<ICommand>(), 600);
                    var omo = Motion(slot);
                    int length = omo != null ? (int)omo.Frames : 0, n;
                    if (length > 0)
                    {
                        int end = probe.FindIndex(x => x.AnimFrame >= length - 1);
                        n = end >= 0 ? end + 1 : 600;
                    }
                    else
                    {
                        int last = probe.FindLastIndex(x => x.Hitboxes.Count > 0);
                        n = Math.Max(60, last + 20);
                    }
                    f = probe.Take(Math.Max(1, n)).ToList();
                }
            }
            catch (Exception e) { ScriptProblem = slot.Script + ": " + e.Message; f = null; }
            return runs[slot.Id] = f;
        }

        /// <summary>The game frames a slot's base move lasts: its script's (Set_Frame_Duration and the other frame speed
        /// changes count), else its motion's frames.</summary>
        public int GameFrames(SlotInfo slot)
        {
            var f = ScriptFrames(slot);
            if (f != null) return f.Count;
            return slot != null && slot.Frames.HasValue ? Math.Max(1, slot.Frames.Value) : 1;
        }

        /// <summary>The script's state on a game frame (null: no script; past its end: the last).</summary>
        public FrameState ScriptFrame(SlotInfo slot, int game)
        {
            var f = ScriptFrames(slot);
            return f == null || f.Count == 0 ? null : f[Math.Max(0, Math.Min(f.Count - 1, game))];
        }

        /// <summary>The motion frame a game frame shows: the script's (the viewer's AnimFrame, held at the motion's last
        /// frame after its end), else the game frame itself.</summary>
        public float AnimFrame(SlotInfo slot, int game)
        {
            var st = ScriptFrame(slot, game);
            float af = st != null ? Math.Max(0, st.AnimFrame) : game;
            var omo = Motion(slot);
            return omo != null && omo.Frames > 0 ? Math.Min(af, omo.Frames - 1) : af;
        }

        /// <summary>The game frames (first, last) with a hitbox or a grab box live, run together (0-based game frames).</summary>
        public List<int[]> HitFrames(SlotInfo slot)
        {
            var o = new List<int[]>();
            var f = ScriptFrames(slot);
            if (f == null) return o;
            for (int i = 0; i < f.Count; i++)
            {
                if (f[i].Hitboxes.Count == 0) continue;
                int j = i;
                while (j + 1 < f.Count && f[j + 1].Hitboxes.Count > 0) j++;
                o.Add(new[] { i, j });
                i = j;
            }
            return o;
        }

        /// <summary>A game frame's hitboxes where the Hitbox Viewer draws them (Viewport.HitboxEnds: the bone the script
        /// names, Skeleton.ScriptBone, its world matrix in the motion at the frame's AnimFrame without its scale, the offset
        /// through it; an extended hitbox's second end the same way: a capsule), in the viewer's colours (Viewport's by id,
        /// a grab box purple, a windbox white) and its translucency.</summary>
        public List<RHitbox> Hitboxes(SlotInfo slot, int game)
        {
            var o = new List<RHitbox>();
            var st = ScriptFrame(slot, game);
            if (st == null || st.Hitboxes.Count == 0) return o;
            var w = World(slot, AnimFrame(slot, game));
            foreach (var hb in st.Hitboxes)
            {
                int bi = Skeleton.ScriptBone(hb.Bone);
                if (bi < 0 || bi >= w.Length) continue;
                var m = w[bi].ClearScale();
                var a = m.Transform(hb.X, hb.Y, hb.Z);
                var b = hb.Extended ? m.Transform(hb.X2, hb.Y2, hb.Z2) : a;
                var col = ViewerColor(hb);
                o.Add(new RHitbox
                {
                    Shape = hb.Extended ? "capsule" : "sphere", A = new Vec3(a[0], a[1], a[2]), B = new Vec3(b[0], b[1], b[2]), Radius = hb.Size,
                    Color = col, FillAlpha = 95, Outline = Color.FromArgb(170, col.R * 6 / 10, col.G * 6 / 10, col.B * 6 / 10), OutlineWidth = 1,
                    Label = (hb.Grab ? "grab " : hb.Windbox ? "wind " : "") + hb.Id,
                });
            }
            return o;
        }

        /// <summary>The Hitbox Viewer's colour for a hitbox (Viewport.DrawHitboxes).</summary>
        public static Color ViewerColor(ViewerHitbox hb)
        {
            return hb.Grab ? Color.FromArgb(150, 60, 200) : hb.Windbox ? Color.FromArgb(255, 255, 255) : Viewport.HitboxColors[((hb.Id % 8) + 8) % 8];
        }

        /// <summary>What the viewer writes over the view on a game frame: intangible, invincible, super armor.</summary>
        public List<string> BodyState(SlotInfo slot, int game)
        {
            var o = new List<string>();
            var st = ScriptFrame(slot, game);
            if (st == null) return o;
            if (st.Intangible) o.Add("intangible");
            if (st.Invincible) o.Add("invincible");
            if (st.SuperArmor) o.Add("super armor");
            return o;
        }

        readonly Dictionary<string, Vec3[]> focus = new Dictionary<string, Vec3[]>(StringComparer.Ordinal);

        /// <summary>The box the whole motion stays in (7 frames sampled), so the camera, fitted once a slot, keeps the
        /// move in view.</summary>
        Vec3[] MotionFocus(SlotInfo slot)
        {
            string key = slot == null ? "" : slot.Id;
            Vec3[] f;
            if (focus.TryGetValue(key, out f)) return f;
            var omo = Motion(slot);
            int n = omo == null ? 1 : Math.Max(1, (int)omo.Frames);
            var frames = Enumerable.Range(0, 7).Select(k => (float)Math.Round(k * (n - 1) / 6.0)).Distinct();
            return focus[key] = RScene.Union(frames.Select(fr => Scene(slot, fr, null, false)));
        }
    }
}
