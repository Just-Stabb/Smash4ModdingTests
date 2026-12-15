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
            if (slot == null || ScriptPath == null) return null;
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
                    var runner = new HitboxRunner { ConditionsTrue = true, UseFrameSpeed = true, GetScript = scripts.Getter("game"), Others = others,
                                                    OneShotLife = LifeOf, MotionKind = MotionKindOf(crc) };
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

        /// <summary>(v0.4.0) The slot's script files as Sm4shCommand reads them (ViewerScripts: game / effect / sound /
        /// expression.bin of the script folder), for the read-only ACMD tabs; null when the file or the script isn't there.</summary>
        public ACMDScript Script(SlotInfo slot, string kind)
        {
            if (slot == null || ScriptPath == null) return null;
            try
            {
                ReadCommandDefinitions();
                if (scripts == null) scripts = new ViewerScripts(ScriptPath, () => Enumerable.Empty<KeyValuePair<string, IScriptCollection>>());
                var file = scripts.File(kind);
                IScript sc;
                return file != null && file.Scripts.TryGetValue(ScriptFileSet.Hash(slot.Script), out sc) ? sc as ACMDScript : null;
            }
            catch (Exception) { return null; }
        }

        // ------------------------------------------------------------ v0.4.0: effects, as the Hitbox Viewer shows them
        EffectLibrary library;
        /// <summary>The fighter's effect banks (fighter/NAME/effect, Sm4shCommand's EffectLibrary): the effects' names and
        /// one-shot lifetimes. Common effects are named from Sm4shCommand's tooltips (gfx.txt).</summary>
        public EffectLibrary Library
        {
            get
            {
                if (library == null)
                {
                    library = new EffectLibrary(Folder);
                    library.CommonName = id =>
                    {
                        ReadTooltips();
                        try
                        {
                            var e = Sm4shCommand.Classes.Tooltips.Find(id, "Graphic_Effect", "Graphic", "int").FirstOrDefault();
                            return e != null ? e.Name : null;
                        }
                        catch (Exception) { return null; }
                    };
                }
                return library;
            }
        }

        /// <summary>A one-shot effect's play time as the Hitbox Viewer takes it (its LifeOf): its .ptcl set's lifetime (and its
        /// effect model's), at least 1; -1 (on until it is turned off) when its bank is there but the set never ends by
        /// itself; 0 when its files aren't found: HitboxRunner's DefaultLife, 20 frames.</summary>
        public int LifeOf(uint id)
        {
            if (id == 0) return 0;
            try
            {
                var l = Library.Lifetime(id);
                return l.HasValue ? Math.Max(1, l.Value) : (Library.GetBank((int)(id >> 16)) != null ? -1 : 0);
            }
            catch (Exception) { return 0; }
        }

        /// <summary>How long an effect lasts, in words (the Effects tab): a following one until it is turned off; a one-shot its
        /// particles' life (its .ptcl), on until turned off (its bank found, no end), or not known (HitboxRunner's DefaultLife).</summary>
        public static string LifeText(int life, bool follow)
        {
            if (follow) return "until turned off";
            return life > 0 ? "its particles' life, " + life + " frames" : life < 0 ? "on until turned off (no end in its .ptcl)" :
                   "life not known: " + DefaultLife + " frames";
        }

        /// <summary>HitboxRunner's DefaultLife: a one-shot effect's frames when its files aren't found (20).</summary>
        public static readonly int DefaultLife = new HitboxRunner().DefaultLife;

        /// <summary>An effect's label as the Hitbox Viewer writes it: 0xID and its name (the .ptcl set, the common effect's).</summary>
        public string EffectLabel(EffectData e)
        {
            uint id = e.Id;
            string name = "";
            if (id == 0) name = e.WorkVar != 0 ? "(from variable 0x" + e.WorkVar.ToString("X") + ")" : "";
            else try { name = Library.Name(id) ?? ""; } catch (Exception) { }
            return (id != 0 ? "0x" + id.ToString("X") : "?") + (name.Length > 0 ? " " + name : "");
        }

        int[] mtable;
        bool mtableRead;
        /// <summary>The fighter's motion.mtable (the animation IDs: script hashes in order, as Sm4shCommand lists them), or
        /// null when there is none.</summary>
        public int[] MotionTable
        {
            get
            {
                if (mtableRead) return mtable;
                mtableRead = true;
                try
                {
                    string p = ScriptPath == null ? null : Path.Combine(ScriptPath, "motion.mtable");
                    if (p != null && File.Exists(p))
                    {
                        var d = File.ReadAllBytes(p);
                        mtable = new int[d.Length / 4];
                        for (int i = 0; i < mtable.Length; i++) mtable[i] = d[4 * i] << 24 | d[4 * i + 1] << 16 | d[4 * i + 2] << 8 | d[4 * i + 3];
                    }
                }
                catch (Exception) { mtable = null; }
                return mtable;
            }
        }

        /// <summary>A slot's animation ID as Sm4shCommand lists it (its script's index in motion.mtable), or -1.</summary>
        public int MotionIndex(SlotInfo slot) { return slot == null || slot.IsNew ? -1 : MotionKindOf(ScriptFileSet.Hash(slot.Script)); }

        /// <summary>A script's animation ID (its index in motion.mtable), or -1.</summary>
        public int MotionKindOf(uint crc)
        {
            var t = MotionTable;
            if (t == null) return -1;
            for (int i = 0; i < t.Length; i++) if ((uint)t[i] == crc) return i;
            return -1;
        }

        /// <summary>An effect's frame in the base's world on a game frame, as the Hitbox Viewer places it (Viewport.EffectMatrix):
        /// its bone (on its spawn frame for a one-shot effect, now for a following one, from its detach frame when detached;
        /// the scale left out), then its offset and its turn (degrees, X then Y then Z as the viewer takes them). Null when
        /// its bone isn't known; a world effect (EFFECT_GLOBAL) at the model's origin.</summary>
        public Mat4 EffectMatrix(SlotInfo slot, EffectData e, int game, Mat4[] pose = null)
        {
            var local = Mat4.TRS(new[] { e.X, e.Y, e.Z },
                Mat4.EulerToQuat(e.RX * (float)Math.PI / 180, e.RY * (float)Math.PI / 180, e.RZ * (float)Math.PI / 180), new[] { 1f, 1f, 1f });
            if (e.World || e.Camera) return local;
            var w = pose;
            if (w == null)
            {
                float at = e.DetachFrame >= 0 && game + 1 >= e.DetachFrame ? e.DetachAnimFrame : e.Follow ? AnimFrame(slot, game) : e.SpawnAnimFrame;
                var omo = Motion(slot);
                if (omo != null && omo.Frames > 0) at = Math.Min(Math.Max(0, at), omo.Frames - 1);
                w = World(slot, at);
            }
            int bi = Skeleton.ScriptBone(e.Bone);
            if (e.Bone < 0 || bi < 0 || bi >= w.Length) return null;
            return w[bi].ClearScale() * local;
        }

        /// <summary>The effects on a game frame as markers (REffect), in the viewer's colours (Viewport.EffectColor). pose:
        /// the bones' world matrices to place them on instead of the base's own (the mapped skeleton: every effect on its
        /// bone as it is now, a one-shot's spawn pose not kept).</summary>
        public List<REffect> Effects(SlotInfo slot, int game, Mat4[] pose = null)
        {
            var o = new List<REffect>();
            var st = ScriptFrame(slot, game);
            if (st == null) return o;
            foreach (var e in st.Effects)
            {
                var m = EffectMatrix(slot, e, game, pose);
                if (m == null) continue;
                float size = Math.Max(0.05f, e.Size * (e.HasScale ? Math.Max(e.SX, Math.Max(e.SY, e.SZ)) : 1));
                float len = Math.Max(1.5f, 2f * size);
                Func<float, float, float, Vec3> at = (x, y, z) => { var p = m.Transform(x, y, z); return new Vec3(p[0], p[1], p[2]); };
                o.Add(new REffect
                {
                    O = at(0, 0, 0), Axes = new[] { at(len, 0, 0), at(0, len, 0), at(0, 0, len) }, Size = size,
                    Color = Viewport.EffectColor(e), Alpha = e.A, OneShot = !e.Follow || e.DetachFrame >= 0, Label = EffectLabel(e), Index = e.Index,
                });
            }
            return o;
        }

        /// <summary>The sword trails on a game frame (Sword_Glow / AFTER_IMAGE ...) as the Hitbox Viewer's band: Sm4shCommand's
        /// TrailSim run from the trail's start with the blade on each game frame (bone 1 + offset 1, bone 2 + offset 2).</summary>
        public List<RTrail> Trails(SlotInfo slot, int game)
        {
            var o = new List<RTrail>();
            var st = ScriptFrame(slot, game);
            if (st == null) return o;
            foreach (var t in st.Trails)
            {
                var sim = TrailSim.Run(t, st.GameFrame, g =>
                {
                    var w = World(slot, AnimFrame(slot, g - 1));
                    int b1 = Skeleton.ScriptBone(t.Bone1), b2 = Skeleton.ScriptBone(t.Bone2);
                    if (b1 < 0 || b1 >= w.Length || b2 < 0 || b2 >= w.Length) return null;
                    return new[] { w[b1].ClearScale().Transform(t.X1, t.Y1, t.Z1), w[b2].ClearScale().Transform(t.X2, t.Y2, t.Z2) };
                });
                var rt = new RTrail { Fade = sim.Fade };
                foreach (var r in sim.Rows())
                {
                    rt.Rows.Add(new[] { new Vec3(r.AX, r.AY, r.AZ), new Vec3(r.BX, r.BY, r.BZ) });
                    rt.T.Add(r.T);
                }
                if (rt.Rows.Count > 0) o.Add(rt);
            }
            return o;
        }

        /// <summary>Every effect of the run and the game frames it is on (0-based, first and last; its last frame of the run
        /// when it is still on at the end): (its EffectData on its first frame, first, last).</summary>
        public List<Tuple<EffectData, int, int>> EffectSpans(SlotInfo slot)
        {
            var o = new List<Tuple<EffectData, int, int>>();
            var f = ScriptFrames(slot);
            if (f == null) return o;
            var first = new Dictionary<int, int>();
            var last = new Dictionary<int, int>();
            var data = new Dictionary<int, EffectData>();
            for (int g = 0; g < f.Count; g++)
                foreach (var e in f[g].Effects)
                {
                    if (!first.ContainsKey(e.Index)) { first[e.Index] = g; data[e.Index] = e; }
                    last[e.Index] = g;
                }
            foreach (var k in first.Keys.OrderBy(k => first[k]).ThenBy(k => k))
                o.Add(Tuple.Create(data[k], first[k], last[k]));
            return o;
        }

        /// <summary>Every trail of the run and its game frames (0-based).</summary>
        public List<Tuple<TrailData, int, int>> TrailSpans(SlotInfo slot)
        {
            var o = new List<Tuple<TrailData, int, int>>();
            var f = ScriptFrames(slot);
            if (f == null) return o;
            var first = new Dictionary<int, int>();
            var last = new Dictionary<int, int>();
            var data = new Dictionary<int, TrailData>();
            for (int g = 0; g < f.Count; g++)
                foreach (var t in f[g].Trails)
                {
                    if (!first.ContainsKey(t.Index)) { first[t.Index] = g; data[t.Index] = t; }
                    last[t.Index] = g;
                }
            foreach (var k in first.Keys.OrderBy(k => first[k]))
                o.Add(Tuple.Create(data[k], first[k], last[k]));
            return o;
        }

        /// <summary>The first game frame (0-based) whose animation frame, as Sm4shCommand's Hitbox Viewer counts it ("anim":
        /// the frame + 1), has reached `anim`; the run's last past its end.</summary>
        public int GameOfAnim(SlotInfo slot, double anim)
        {
            var f = ScriptFrames(slot);
            if (f == null) return Math.Max(0, Math.Min(GameFrames(slot) - 1, (int)Math.Ceiling(anim - 1 - 1e-9)));
            for (int g = 0; g < f.Count; g++) if (f[g].AnimFrame + 1 >= anim - 0.001) return g;
            return f.Count - 1;
        }

        /// <summary>(v0.4.0) Each line of a script's text and the game frame (0-based) it runs on, as its FRAME / WAIT timers
        /// put it on the run's frames: FRAME(Frames=n) at the first game frame whose script frame (the animation frame + 1, the
        /// script's frame cursor) has reached n, WAIT(Frames=n) n script frames after the one before, every other line with the
        /// timer before it (the first ones on game frame 0). Lines are taken in order: an If's both blocks, a loop's body
        /// once, a CALL's script not followed.</summary>
        public int[] LineFrames(SlotInfo slot, IList<string> lines)
        {
            var o = new int[lines.Count];
            var f = ScriptFrames(slot);
            double t = 0;
            var rx = new Regex(@"^\s*(FRAME|WAIT)\s*\(\s*(?:Frames\s*=\s*)?([-0-9.eE+]+)\s*\)", RegexOptions.IgnoreCase);
            for (int i = 0; i < lines.Count; i++)
            {
                var m = rx.Match(lines[i] ?? "");
                double v;
                if (m.Success && double.TryParse(m.Groups[2].Value, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out v))
                    t = m.Groups[1].Value.ToUpperInvariant() == "FRAME" ? v : t + v;
                o[i] = GameOfScriptFrame(f, t);
            }
            return o;
        }

        static int GameOfScriptFrame(List<FrameState> f, double t)
        {
            if (f == null || f.Count == 0) return Math.Max(0, (int)Math.Ceiling(t - 1 - 1e-9));
            for (int g = 0; g < f.Count; g++) if (f[g].AnimFrame + 1 >= t - 0.001) return g;
            return f.Count;     // past the run: never reached
        }

        static bool tooltipsRead;
        /// <summary>Sm4shCommand's tooltips (its Tooltips folder next to the exe: angles, effects, common effect names), read
        /// once, as Sm4shCommand reads them at start.</summary>
        public static void ReadTooltips()
        {
            if (tooltipsRead) return;
            tooltipsRead = true;
            try { Sm4shCommand.Classes.Tooltips.Load(); } catch (Exception) { }
        }

        /// <summary>The Hitbox Viewer's readout of a picked hitbox (Sm4shCommand's HitboxViewer.HitboxDetails, ported line for
        /// line: that class can't be used here, its static constructor starts Sm4shCommand's main window): what it is now,
        /// the command that made it (each parameter with its tooltip: special angles, effects, SFX ...) and what changed it
        /// since.</summary>
        public static string HitboxDetails(ViewerHitbox h)
        {
            const string msc = "Hitboxes made in MSC (the status scripts' AttackModule calls) aren't in the ACMD scripts: the viewer doesn't show them.";
            if (h == null) return "Pick a hitbox in the list: every property of it, the command that made it and what changed it since.\r\n\r\n" + msc;
            ReadTooltips();
            var ic = System.Globalization.CultureInfo.InvariantCulture;
            Func<string, string, string, string> tip = (token, cmd, param) =>
            {
                string t = "";
                try { t = Sm4shCommand.Classes.Tooltips.Describe(token, cmd, param, "int"); } catch (Exception) { }
                var first = t.Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries).FirstOrDefault();
                if (first == null) return "";
                int c = first.IndexOf(": ");
                return c >= 0 ? first.Substring(c + 2) : first;
            };
            var L = new List<string>();
            L.Add(string.Format(ic, "{0} {1}: {2} ({3} script), out from game frame {4}", h.Grab ? "Grab box" : "Hitbox", h.Id, h.Command, h.Script, h.MadeFrame));
            if (h.Outcome.Length > 0) L.Add("Comes out under: " + h.Outcome);
            L.Add(string.Format(ic, "Bone 0x{0:X}, at ({1:0.###}, {2:0.###}, {3:0.###}){4}, size {5:0.###}", h.Bone, h.X, h.Y, h.Z,
                h.Extended ? string.Format(ic, " to ({0:0.###}, {1:0.###}, {2:0.###}) (a capsule: {3:0.##} long)", h.X2, h.Y2, h.Z2,
                    Math.Sqrt((h.X2 - h.X) * (h.X2 - h.X) + (h.Y2 - h.Y) * (h.Y2 - h.Y) + (h.Z2 - h.Z) * (h.Z2 - h.Z))) : "", h.Size));
            if (!h.Grab)
            {
                string at = tip(h.Angle.ToString(ic), h.Command, "Angle");
                L.Add(string.Format(ic, "Damage {0:0.###}%, angle {1}{2}", h.Damage, h.Angle, at.Length > 0 ? " (" + at + ")" : ""));
                L.Add(string.Format(ic, "KBG {0}, WBKB {1}{2}, BKB {3}", h.KBG, h.WBKB, h.WBKB != 0 ? " (set knockback)" : "", h.BKB));
                L.Add(string.Format(ic, "KB limits: {0}", h.KBMin > 0 || h.KBMax > 0
                    ? (h.KBMin > 0 ? "min " + h.KBMin.ToString("0.###", ic) : "no min") + ", " + (h.KBMax > 0 ? "max " + h.KBMax.ToString("0.###", ic) : "no max") : "none"));
                L.Add(string.Format(ic, "Hitlag x{0:0.###}, SDI x{1:0.###}, shield damage {2}{3}", h.Hitlag, h.SDI, h.ShieldDamage,
                    h.ShieldDamage < 0 ? " (negative: read unsigned, breaks a shield)" : ""));
                string et = tip(h.Effect.ToString(ic), h.Command, "Effect");
                L.Add(string.Format(ic, "Effect {0}{1}{2}", h.Effect, et.Length > 0 ? " (" + et + ")" : "", h.Windbox ? "; flinchless (windbox)" : ""));
                if (h.HasExtras)
                    L.Add(string.Format(ic, "Extras: hitstun x{0:0.###}, hitstop {1}, self hitstop {2}, DI x{3:0.###}", h.HitstunMultiplier,
                        h.HitstopFrames > 0 ? h.HitstopFrames + " frames" : "x" + h.HitstopMultiplier.ToString("0.###", ic),
                        h.SelfHitstopFrames > 0 ? h.SelfHitstopFrames + " frames" : "x" + h.SelfHitstopMultiplier.ToString("0.###", ic), h.DIMultiplier));
                L.Add("Hold: " + (h.Hold == 2 ? "2, always (no victim moved)" : h.Hold == 1 ? "1, ground (a grounded victim not launched upward stays)" : "none"));
            }
            if (h.VarsText.Length > 0) L.Add("Variables: " + h.VarsText);
            if (h.Changes.Count > 0)
            {
                L.Add("");
                L.Add("Changed since (or extra):");
                L.AddRange(h.Changes.Select(x => "  " + x));
            }
            if (h.Source != null)
            {
                L.Add("");
                L.Add("The command's parameters:");
                string[] syn = null;
                try { syn = h.Source.ParamSyntax; } catch (Exception) { }
                for (int i = 0; i < h.Source.Parameters.Count; i++)
                {
                    object p = h.Source.Parameters[i];
                    string name = syn != null && i < syn.Length ? syn[i].Trim() : "P" + i;
                    string val = p is FighterVariable ? p.ToString() : p is float ? ((float)p).ToString("0.####", ic)
                        : p is decimal ? ((decimal)p).ToString(ic) : Convert.ToString(p, ic);
                    if (!(p is float) && !(p is FighterVariable) && ACMDCommand.HexParams.Contains(name))
                        try { val = "0x" + Convert.ToInt64(p).ToString("X"); } catch (Exception) { }
                    string t = p is FighterVariable ? "" : tip(val, h.Source.Name, name);
                    L.Add(string.Format("  {0,-18} {1}{2}", name, val, t.Length > 0 ? "   " + t : ""));
                }
            }
            L.Add("");
            L.Add(msc);
            return string.Join("\r\n", L.ToArray());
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
        public List<RHitbox> Hitboxes(SlotInfo slot, int game) { return Hitboxes(slot, game, null, 1); }

        /// <summary>(v0.5.1) The same on other bones: `pose` (the bones' world matrices by this skeleton's index, e.g. put
        /// on a part that borrows the move; null: the motion's own) with the offsets and sizes times `scale`.</summary>
        public List<RHitbox> Hitboxes(SlotInfo slot, int game, Mat4[] pose, double scale)
        {
            var o = new List<RHitbox>();
            var st = ScriptFrame(slot, game);
            if (st == null || st.Hitboxes.Count == 0) return o;
            var w = pose ?? World(slot, AnimFrame(slot, game));
            float k = (float)scale;
            foreach (var hb in st.Hitboxes)
            {
                int bi = Skeleton.ScriptBone(hb.Bone);
                if (bi < 0 || bi >= w.Length) continue;
                var m = w[bi].ClearScale();
                var a = m.Transform(hb.X * k, hb.Y * k, hb.Z * k);
                var b = hb.Extended ? m.Transform(hb.X2 * k, hb.Y2 * k, hb.Z2 * k) : a;
                var col = ViewerColor(hb);
                o.Add(new RHitbox
                {
                    Shape = hb.Extended ? "capsule" : "sphere", A = new Vec3(a[0], a[1], a[2]), B = new Vec3(b[0], b[1], b[2]), Radius = hb.Size * scale,
                    Color = col, FillAlpha = 95, Outline = Color.FromArgb(170, col.R * 6 / 10, col.G * 6 / 10, col.B * 6 / 10), OutlineWidth = 1,
                    Label = (hb.Grab ? "grab " : hb.Windbox ? "wind " : "") + hb.Id,
                    Angle = hb.Grab ? (int?)null : hb.Angle, Id = hb.Grab ? 100000 + hb.Id : hb.Id,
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
