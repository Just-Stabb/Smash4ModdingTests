using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

namespace MovesetMapper.Core
{
    /// <summary>File paths as the mapping file stores them: relative to a folder where possible, '/' separators.</summary>
    public static class Paths
    {
        static StringComparison Cmp { get { return Path.DirectorySeparatorChar == '\\' ? StringComparison.OrdinalIgnoreCase : StringComparison.Ordinal; } }

        /// <summary>target relative to the folder (with "../" as needed), or absolute when they share no root.</summary>
        public static string Relative(string fromDir, string target)
        {
            if (string.IsNullOrEmpty(target)) return target;
            string a = Path.GetFullPath(fromDir).TrimEnd('/', '\\'), b = Path.GetFullPath(target);
            var sa = a.Split(new[] { '/', '\\' }, StringSplitOptions.RemoveEmptyEntries);
            var sb = b.Split(new[] { '/', '\\' }, StringSplitOptions.RemoveEmptyEntries);
            bool rootA = a.StartsWith("/") || a.StartsWith("\\"), rootB = b.StartsWith("/") || b.StartsWith("\\");
            if (sa.Length == 0 || sb.Length == 0 || rootA != rootB || !string.Equals(sa[0], sb[0], Cmp) || (a.StartsWith("\\\\") != b.StartsWith("\\\\")))
                return b.Replace('\\', '/');
            int k = 0;
            while (k < sa.Length && k < sb.Length && string.Equals(sa[k], sb[k], Cmp)) k++;
            var parts = new List<string>();
            for (int i = k; i < sa.Length; i++) parts.Add("..");
            for (int i = k; i < sb.Length; i++) parts.Add(sb[i]);
            return parts.Count == 0 ? "." : string.Join("/", parts);
        }

        /// <summary>A stored path (relative to the folder, or absolute) -> a full path.</summary>
        public static string Resolve(string dir, string stored)
        {
            if (string.IsNullOrEmpty(stored)) return null;
            string p = stored.Replace('/', Path.DirectorySeparatorChar).Replace('\\', Path.DirectorySeparatorChar);
            bool abs = Path.IsPathRooted(p) || (stored.Length > 2 && stored[1] == ':' && (stored[2] == '/' || stored[2] == '\\'));
            return Path.GetFullPath(abs ? p : Path.Combine(dir, p));
        }
    }

    /// <summary>One piece of a slot's animation: frames first..last (inclusive, 0 = the clip's first frame) of a clip.</summary>
    public class Piece
    {
        public string Source, Clip;
        public int First, Last;
        public int Count { get { return Last - First + 1; } }
        public Piece Clone() { return (Piece)MemberwiseClone(); }
    }

    /// <summary>(v0.5.1) A Smash 4 move borrowed for a part: another fighter's motion (its folder, the motion), played on
    /// the part's own skeleton through a bone map (the part's model bones -> that fighter's bones, as the main bone map's
    /// format), with that fighter's hitboxes (its game script) on the mapped bones.</summary>
    public class BorrowRef
    {
        public string Fighter;               // the fighter/NAME folder (a full path in memory; null until the user points at it)
        public string Hint = "";             // which fighter the rules mean (e.g. szerosuit), shown until Fighter is set
        public string Script = "";           // the motion's script name (AttackAirHi)
        public string Motion;                // FOLDER/KEY in that fighter (body/C05AttackAirHi), filled once it is found
        public string Model;                 // the part's model FBX (its skeleton is what the move is put on); full path
        public readonly SortedDictionary<string, BoneEntry> Bones = new SortedDictionary<string, BoneEntry>(StringComparer.Ordinal);
        public BorrowRef Clone()
        {
            var o = new BorrowRef { Fighter = Fighter, Hint = Hint, Script = Script, Motion = Motion, Model = Model };
            foreach (var kv in Bones) o.Bones[kv.Key] = kv.Value.Clone();
            return o;
        }
    }

    /// <summary>(v0.5.1) A part of a slot played with its own pieces, on the same game clock from its first frame: a second
    /// character in the move (a Stand: Highway Star's side of Yuya's Stand attack), from the project's clips (`Pieces`,
    /// timed by its own rate data `RatesFrom`), or a move borrowed from another Smash 4 fighter (`Borrow`).</summary>
    public class SlotPart
    {
        public string Id = "", Label = "";   // the rules' part id ("stand") and what it is ("Highway Star")
        public readonly List<Piece> Pieces = new List<Piece>();
        public string RatesFrom;             // the sidecar entry (PL_ANM_ATK_S_8M) its rates and hitboxes come from; null: its first
        public BorrowRef Borrow;
        public readonly Dictionary<string, object> Extra = new Dictionary<string, object>(StringComparer.Ordinal);
        public SlotPart Clone()
        {
            var o = new SlotPart { Id = Id, Label = Label, RatesFrom = RatesFrom, Borrow = Borrow == null ? null : Borrow.Clone() };
            o.Pieces.AddRange(Pieces.Select(x => x.Clone()));
            foreach (var kv in Extra) o.Extra[kv.Key] = kv.Value;
            return o;
        }
        public string Text { get { return Label + ": " + (Borrow != null ? "borrowed " + (Borrow.Script ?? "") + " from " + (Borrow.Fighter != null ? Path.GetFileName(Borrow.Fighter.TrimEnd('/', '\\')) : Borrow.Hint + " (not chosen yet)") : string.Join(" + ", Pieces.Select(x => x.Clip))); } }
    }

    /// <summary>A slot's entry: what goes in one motion of the base fighter (or a new one).</summary>
    public class SlotEntry
    {
        public string Name;                  // the script name (Sm4shCommand's), e.g. Attack11
        public string Use;                   // "source", "base", (v0.5.2) "inherit" or null (undecided)
        /// <summary>(v0.5.2) With use "inherit": the id of the set whose entry for the same slot this one plays ("the same as
        /// Stand off"; the build writes that motion once, for both sets).</summary>
        public string Inherit;
        public bool New;                     // a motion the base lacks
        public readonly List<Piece> Pieces = new List<Piece>();
        public string Length = "source";     // "source", "base" or "frames"
        public int LengthFrames;             // with Length "frames"
        public double? Yaw;                  // degrees about Y; null: the file's defaults.yaw
        public double? Height;               // the hips held at this height (the base's units); null: the source's own
        public int Hold;                     // the last frame held this many more frames
        /// <summary>Motion rate changes (Core/Timing.cs): from a joined source frame on, the source plays at a rate; none:
        /// rate 1 all through.</summary>
        public readonly List<RateRow> Rates = new List<RateRow>();
        /// <summary>The data set the rates were filled from (a sidecar's rate_sets entry), "" when the user chose none /
        /// manual, null when never filled.</summary>
        public string RatesFrom;
        public string Notes = "";
        public object Marks;                 // stage 2 (hits, projectiles, cancel, effects, sounds, invincible): kept as read
        /// <summary>(v0.5.0) The auto-map's suggestion for the slot and what the user did with it (Core/AutoMap.cs); null: none.</summary>
        public AutoPick Auto;
        /// <summary>(v0.5.1) Parts played with the slot's own pieces (a Stand's side of the move); with use "source".</summary>
        public readonly List<SlotPart> Parts = new List<SlotPart>();
        public readonly Dictionary<string, object> Extra = new Dictionary<string, object>(StringComparer.Ordinal);

        /// <summary>Nothing to save (an undecided, untouched slot).</summary>
        public bool IsEmpty { get { return Use == null && !New && string.IsNullOrEmpty(Notes) && MarksEmpty && Extra.Count == 0 && Auto == null && Parts.Count == 0; } }

        public bool MarksEmpty
        {
            get
            {
                var d = Marks as Dictionary<string, object>;
                if (Marks == null) return true;
                if (d == null) return false;
                return d.Values.All(v => v == null || (v is List<object> && ((List<object>)v).Count == 0));
            }
        }

        /// <summary>The game frames (60 a second) the slot's animation lasts: the pieces joined and timed by their clips'
        /// frame rates and the rates, then the length mode, then the hold (Core/Timing.cs); baseFrames: the base motion's
        /// length (null if none); fps: a piece's clip frame rate (null: 60 for every clip).</summary>
        public int? ResultFrames(int? baseFrames, Func<Piece, double> fps = null)
        {
            if (Use != "source") return Use == "base" ? baseFrames : null;
            return Timing(baseFrames, fps).Total;
        }

        public SlotTiming Timing(int? baseFrames, Func<Piece, double> fps = null) { return SlotTiming.Of(this, baseFrames, fps); }
    }

    /// <summary>A source FBX file in the mapping: an id (pieces name it) and the clips it had when mapped.</summary>
    public class SourceRef
    {
        public string Id, File;              // File: a full path in memory
        /// <summary>The model FBX whose skin the source's clips drive in the preview (a full path in memory; null: the
        /// source file itself, when it has meshes).</summary>
        public string Model;
        public readonly List<ClipRef> Clips = new List<ClipRef>();
    }

    public class ClipRef
    {
        public string Name;
        public int Frames;
        public double Fps;
    }

    /// <summary>The mapping file (docs/moveset-mapper.md "The mapping file"): format "moveset-mapper", version 1.</summary>
    /// <summary>(v0.5.0) One full set of slot decisions: a fighter with stances (a Stand user's Stand off / Stand on) has
    /// one set a stance, each mapping every Smash slot its own way. The first set (id "main") is the file's own "slots";
    /// the others are in its optional "sets" list. A fighter without sets has only the main one, as before.</summary>
    public class MoveSet
    {
        public const string MainId = "main";
        public string Id = MainId, Label = "";
        /// <summary>motion folder -> motion key -> entry</summary>
        public readonly SortedDictionary<string, SortedDictionary<string, SlotEntry>> Slots =
            new SortedDictionary<string, SortedDictionary<string, SlotEntry>>(StringComparer.Ordinal);
        public readonly Dictionary<string, object> Extra = new Dictionary<string, object>(StringComparer.Ordinal);
        /// <summary>The label shown for it ("Main" for an unlabelled main set).</summary>
        public string Shown { get { return Label.Length > 0 ? Label : Id == MainId ? "Main" : Id; } }
    }

    public class MappingFile
    {
        public const string Format = "moveset-mapper";
        public const int Version = 1;

        public string Name = "";
        public string BaseFighter, BaseModel, BaseMotion, BaseScript;    // full paths in memory
        public string BoneMapPath;                                       // full path in memory
        public double DefaultYaw;
        public readonly List<SourceRef> Sources = new List<SourceRef>();
        /// <summary>Extra model FBX files for the preview (full paths in memory): drawn when an ANIM@SKELETON.fbx file
        /// next to the clip, or the clip itself, moves their skeleton (a stand that fights beside the fighter).</summary>
        public readonly List<string> Models = new List<string>();
        /// <summary>The slot sets (v0.5.0): [0] is the main one (the file's "slots"); the rest are its "sets".</summary>
        public readonly List<MoveSet> Sets = new List<MoveSet> { new MoveSet() };
        int active;
        /// <summary>The set being edited: every page reads and changes this one's slots.</summary>
        public MoveSet Active { get { return Sets[Math.Max(0, Math.Min(active, Sets.Count - 1))]; } }
        public int ActiveIndex { get { return Sets.IndexOf(Active); } set { active = Math.Max(0, Math.Min(value, Sets.Count - 1)); } }
        /// <summary>motion folder -> motion key -> entry, of the set being edited</summary>
        public SortedDictionary<string, SortedDictionary<string, SlotEntry>> Slots { get { return Active.Slots; } }
        public readonly Dictionary<string, object> Extra = new Dictionary<string, object>(StringComparer.Ordinal);

        public MoveSet Set(string id) { return Sets.FirstOrDefault(x => x.Id == id); }

        /// <summary>Makes the set with this id the one edited (false: there is none).</summary>
        public bool Select(string id)
        {
            int i = Sets.FindIndex(x => x.Id == id);
            if (i < 0) return false;
            active = i;
            return true;
        }

        /// <summary>An id for a new set from its label ("Stand on" -> "stand_on"), unique in the file.</summary>
        public string NewSetId(string label)
        {
            string b = Regex.Replace((label ?? "").Trim().ToLowerInvariant(), "[^a-z0-9]+", "_").Trim('_');
            if (b.Length == 0) b = "set";
            string id = b;
            for (int n = 2; Set(id) != null || id == MoveSet.MainId; n++) id = b + "_" + n;
            return id;
        }

        /// <summary>Adds a set (id from the label when none is given) and returns it.</summary>
        public MoveSet AddSet(string label, string id = null)
        {
            if (id != null && (Set(id) != null || id == MoveSet.MainId)) throw new ArgumentException("there is already a set " + id);
            var ms = new MoveSet { Id = id ?? NewSetId(label), Label = label ?? "" };
            Sets.Add(ms);
            return ms;
        }

        /// <summary>Removes a set (never the main one); the set edited stays the same unless it was the one removed (then the main one).</summary>
        public void RemoveSet(string id)
        {
            int i = Sets.FindIndex(x => x.Id == id);
            if (i <= 0) return;
            var cur = Active;
            Sets.RemoveAt(i);
            active = Math.Max(0, Sets.IndexOf(cur));
        }

        public SlotEntry Slot(string folder, string key, bool create = false)
        {
            SortedDictionary<string, SlotEntry> f;
            if (!Slots.TryGetValue(folder, out f))
            {
                if (!create) return null;
                Slots[folder] = f = new SortedDictionary<string, SlotEntry>(StringComparer.Ordinal);
            }
            SlotEntry e;
            if (!f.TryGetValue(key, out e) && create) f[key] = e = new SlotEntry();
            return e;
        }

        public SourceRef Source(string id) { return Sources.FirstOrDefault(s => s.Id == id); }

        /// <summary>(v0.5.2) The entry a slot plays in a set (default: the one edited): its own, or for use "inherit" the
        /// entry of the set it inherits from, followed (8 sets at most); null when there is none (or the chain loops).</summary>
        public SlotEntry Resolve(string folder, string key, MoveSet ms = null)
        {
            ms = ms ?? Active;
            for (int k = 0; k < 8 && ms != null; k++)
            {
                SortedDictionary<string, SlotEntry> f;
                SlotEntry e = null;
                if (ms.Slots.TryGetValue(folder, out f)) f.TryGetValue(key, out e);
                if (e == null || e.Use != "inherit") return e;
                var next = Set(e.Inherit ?? MoveSet.MainId);
                if (next == ms) return null;
                ms = next;
            }
            return null;
        }

        /// <summary>(v0.5.2) What an inherited slot is called: "Stand off" (the set's label), else its id.</summary>
        public string InheritLabel(string id)
        {
            var ms = Set(id ?? MoveSet.MainId);
            return ms != null ? ms.Shown : id ?? MoveSet.MainId;
        }

        static readonly string[] TopKeys = { "format", "version", "_comment", "name", "base", "bonemap", "defaults", "sources", "models", "slots", "sets" };
        static readonly string[] SetKeys = { "id", "label", "slots" };
        static readonly string[] SlotKeys = { "name", "use", "new", "pieces", "length", "yaw", "height", "hold", "rates", "rates_from", "notes", "marks", "auto", "parts", "inherit" };
        static readonly string[] PartKeys = { "id", "label", "pieces", "rates_from", "borrow" };

        // ------------------------------------------------------------ writing
        public string ToJson(string path)
        {
            string dir = Path.GetDirectoryName(Path.GetFullPath(path));
            var o = new JObj();
            o.Add("format", Format);
            o.Add("version", Version);
            o.Add("_comment", "Moveset Mapper mapping file (tools/MovesetMapper); the fields: docs/moveset-mapper.md \"The mapping file\"");
            o.Add("name", Name ?? "");
            var b = new JObj();
            b.Add("fighter", BaseFighter == null ? null : Paths.Relative(dir, BaseFighter));
            string fdir = BaseFighter ?? dir;
            b.Add("model", BaseModel == null ? null : Paths.Relative(fdir, BaseModel));
            b.Add("motion", BaseMotion == null ? null : Paths.Relative(fdir, BaseMotion));
            b.Add("script", BaseScript == null ? null : Paths.Relative(fdir, BaseScript));
            o.Add("base", b);
            o.Add("bonemap", BoneMapPath == null ? null : Paths.Relative(dir, BoneMapPath));
            var df = new JObj();
            df.Add("yaw", DefaultYaw);
            o.Add("defaults", df);
            var src = new List<object>();
            foreach (var s in Sources)
            {
                var so = new JObj();
                so.Add("id", s.Id);
                so.Add("file", s.File == null ? null : Paths.Relative(dir, s.File));
                if (s.Model != null) so.Add("model", Paths.Relative(dir, s.Model));
                so.Add("clips", s.Clips.Select(c =>
                {
                    var co = new JObj();
                    co.Add("name", c.Name); co.Add("frames", c.Frames); co.Add("fps", c.Fps);
                    return (object)co;
                }).ToList());
                src.Add(so);
            }
            o.Add("sources", src);
            if (Models.Count > 0) o.Add("models", Models.Select(x => (object)Paths.Relative(dir, x)).ToList());
            o.Add("slots", SlotsJson(Sets[0].Slots, dir));
            if (Sets.Count > 1 || Sets[0].Label.Length > 0 || Sets[0].Extra.Count > 0)
            {
                // (v0.5.0) the sets: the main one's id and label (its slots are "slots" above), then each other set
                var sets = new List<object>();
                foreach (var ms in Sets)
                {
                    var so = new JObj();
                    so.Add("id", ms.Id);
                    so.Add("label", ms.Label);
                    if (ms != Sets[0]) so.Add("slots", SlotsJson(ms.Slots, dir));
                    foreach (var k in ms.Extra.Keys.Where(k => !SetKeys.Contains(k)).OrderBy(k => k, StringComparer.Ordinal)) so.Add(k, ms.Extra[k]);
                    sets.Add(so);
                }
                o.Add("sets", sets);
            }
            foreach (var k in Extra.Keys.Where(k => !TopKeys.Contains(k)).OrderBy(k => k, StringComparer.Ordinal))
                o.Add(k, Extra[k]);
            return Json.Write(o);
        }

        static JObj SlotsJson(SortedDictionary<string, SortedDictionary<string, SlotEntry>> all, string dir)
        {
            var slots = new JObj();
            foreach (var f in all)
            {
                var fo = new JObj();
                foreach (var kv in f.Value)
                    if (!kv.Value.IsEmpty) fo.Add(kv.Key, SlotJson(kv.Value, dir));
                if (fo.Count > 0) slots.Add(f.Key, fo);
            }
            return slots;
        }

        static object PiecesJson(IEnumerable<Piece> pieces)
        {
            return pieces.Select(p =>
            {
                var po = new JObj();
                po.Add("source", p.Source); po.Add("clip", p.Clip); po.Add("first", p.First); po.Add("last", p.Last);
                return (object)po;
            }).ToList();
        }

        static List<Piece> ReadPieces(object x)
        {
            return (Json.List(x) ?? new List<object>()).Select(Json.Obj).Where(po => po != null).Select(po => new Piece
            {
                Source = Json.GetString(po, "source"), Clip = Json.GetString(po, "clip"),
                First = (int)(Json.GetInt(po, "first") ?? 0), Last = (int)(Json.GetInt(po, "last") ?? 0),
            }).ToList();
        }

        /// <summary>(v0.5.1) A slot's parts as the file keeps them (paths relative to the mapping's folder).</summary>
        public static List<object> PartsJson(IEnumerable<SlotPart> parts, string dir)
        {
            return parts.Select(pt =>
            {
                var o = new JObj();
                o.Add("id", pt.Id);
                o.Add("label", pt.Label);
                if (pt.Borrow == null)
                {
                    o.Add("pieces", PiecesJson(pt.Pieces));
                    o.Add("rates_from", pt.RatesFrom);
                }
                else
                {
                    var b = new JObj();
                    b.Add("fighter", pt.Borrow.Fighter == null ? null : Paths.Relative(dir, pt.Borrow.Fighter));
                    b.Add("hint", pt.Borrow.Hint);
                    b.Add("script", pt.Borrow.Script);
                    b.Add("motion", pt.Borrow.Motion);
                    b.Add("model", pt.Borrow.Model == null ? null : Paths.Relative(dir, pt.Borrow.Model));
                    var bones = new JObj();
                    foreach (var kv in pt.Borrow.Bones)
                    {
                        var be = new JObj();
                        be.Add("action", kv.Value.Action);
                        if (kv.Value.Action == "map") be.Add("to", kv.Value.To);
                        if (!string.IsNullOrEmpty(kv.Value.By)) be.Add("by", kv.Value.By);
                        bones.Add(kv.Key, be);
                    }
                    b.Add("bones", bones);
                    o.Add("borrow", b);
                }
                foreach (var k in pt.Extra.Keys.Where(k => !PartKeys.Contains(k)).OrderBy(k => k, StringComparer.Ordinal)) o.Add(k, pt.Extra[k]);
                return (object)o;
            }).ToList();
        }

        public static List<SlotPart> ReadParts(object x, string dir)
        {
            var o = new List<SlotPart>();
            foreach (var po in (Json.List(x) ?? new List<object>()).Select(Json.Obj).Where(v => v != null))
            {
                var pt = new SlotPart { Id = Json.GetString(po, "id") ?? "", Label = Json.GetString(po, "label") ?? "", RatesFrom = Json.GetString(po, "rates_from") };
                pt.Pieces.AddRange(ReadPieces(Json.Get(po, "pieces")));
                var b = Json.Obj(Json.Get(po, "borrow"));
                if (b != null)
                {
                    pt.Borrow = new BorrowRef
                    {
                        Fighter = Paths.Resolve(dir, Json.GetString(b, "fighter")), Hint = Json.GetString(b, "hint") ?? "", Script = Json.GetString(b, "script") ?? "",
                        Motion = Json.GetString(b, "motion"), Model = Paths.Resolve(dir, Json.GetString(b, "model")),
                    };
                    var bones = Json.Obj(Json.Get(b, "bones"));
                    if (bones != null)
                        foreach (var kv in bones)
                        {
                            var be = Json.Obj(kv.Value);
                            if (be == null) continue;
                            string act = Json.GetString(be, "action");
                            if (act != "map" && act != "extra" && act != "drop") continue;
                            pt.Borrow.Bones[kv.Key] = new BoneEntry { Action = act, To = Json.GetString(be, "to"), By = Json.GetString(be, "by") };
                        }
                }
                foreach (var kv in po.Where(v => !PartKeys.Contains(v.Key))) pt.Extra[kv.Key] = kv.Value;
                o.Add(pt);
            }
            return o;
        }

        static JObj SlotJson(SlotEntry e, string dir)
        {
            var o = new JObj();
            o.Add("name", e.Name ?? "");
            o.Add("use", e.Use);
            if (e.Use == "inherit") o.Add("inherit", e.Inherit ?? MoveSet.MainId);
            if (e.New) o.Add("new", true);
            if (e.Use == "source")
            {
                o.Add("pieces", e.Pieces.Select(p =>
                {
                    var po = new JObj();
                    po.Add("source", p.Source); po.Add("clip", p.Clip); po.Add("first", p.First); po.Add("last", p.Last);
                    return (object)po;
                }).ToList());
                o.Add("length", e.Length == "frames" ? (object)e.LengthFrames : e.Length == "base" ? "base" : "source");
                o.Add("yaw", e.Yaw);
                o.Add("height", e.Height);
                o.Add("hold", e.Hold);
                if (e.Rates.Count > 0)
                    o.Add("rates", e.Rates.Select(r =>
                    {
                        var ro = new JObj();
                        ro.Add("from", r.From); ro.Add("rate", r.Rate);
                        if (r.Origin != null) ro.Add("origin", r.Origin);
                        return (object)ro;
                    }).ToList());
                if (e.RatesFrom != null) o.Add("rates_from", e.RatesFrom);
                if (e.Parts.Count > 0) o.Add("parts", PartsJson(e.Parts, dir));
            }
            if (!string.IsNullOrEmpty(e.Notes)) o.Add("notes", e.Notes);
            if (!e.MarksEmpty) o.Add("marks", e.Marks);
            if (e.Auto != null) o.Add("auto", AutoJson(e.Auto, dir));
            foreach (var k in e.Extra.Keys.Where(k => !SlotKeys.Contains(k)).OrderBy(k => k, StringComparer.Ordinal))
                o.Add(k, e.Extra[k]);
            return o;
        }

        static JObj AutoJson(AutoPick a, string dir)
        {
            var o = new JObj();
            o.Add("rules", a.Rules);
            o.Add("use", a.Use);
            if (a.Use == "source")
                o.Add("clips", a.Clips.Select(p =>
                {
                    var po = new JObj();
                    po.Add("source", p.Source); po.Add("clip", p.Clip); po.Add("first", p.First); po.Add("last", p.Last);
                    return (object)po;
                }).ToList());
            if (a.Inherit != null) o.Add("inherit", a.Inherit);
            if (a.Entry != null) o.Add("entry", a.Entry);
            if (a.Hold.HasValue) o.Add("hold_frame", a.Hold.Value);
            if (a.Parts.Count > 0) o.Add("parts", PartsJson(a.Parts, dir));
            if (!string.IsNullOrEmpty(a.Notes)) o.Add("notes", a.Notes);
            o.Add("confidence", a.Confidence);
            o.Add("level", a.Level);
            o.Add("why", a.Why);
            o.Add("status", a.Status);
            return o;
        }

        static AutoPick ReadAuto(object x, string dir)
        {
            var o = Json.Obj(x);
            if (o == null) return null;
            var a = new AutoPick
            {
                Rules = Json.GetString(o, "rules") ?? "", Use = Json.GetString(o, "use") == "base" ? "base" : "source",
                Confidence = Json.GetNumber(o, "confidence") ?? 0, Level = Json.GetString(o, "level") ?? "", Why = Json.GetString(o, "why") ?? "",
                Status = Json.GetString(o, "status") ?? AutoPick.Suggested,
            };
            foreach (var po in (Json.List(Json.Get(o, "clips")) ?? new List<object>()).Select(Json.Obj).Where(c => c != null))
                a.Clips.Add(new Piece { Source = Json.GetString(po, "source"), Clip = Json.GetString(po, "clip"),
                                        First = (int)(Json.GetInt(po, "first") ?? 0), Last = (int)(Json.GetInt(po, "last") ?? 0) });
            a.Entry = Json.GetString(o, "entry");
            a.Inherit = Json.GetString(o, "inherit");
            var hf = Json.GetInt(o, "hold_frame");
            a.Hold = hf.HasValue ? (int?)hf.Value : null;
            a.Parts.AddRange(ReadParts(Json.Get(o, "parts"), dir));
            a.Notes = Json.GetString(o, "notes") ?? "";
            return a;
        }

        public void Save(string path)
        {
            File.WriteAllText(path, ToJson(path), new UTF8Encoding(false));
        }

        // ------------------------------------------------------------ reading
        public static MappingFile Load(string path)
        {
            string text = File.ReadAllText(path, Encoding.UTF8);
            return Parse(text, Path.GetDirectoryName(Path.GetFullPath(path)));
        }

        public static MappingFile Parse(string text, string dir)
        {
            var d = Json.Obj(Json.Parse(text));
            if (d == null || Json.GetString(d, "format") != Format)
                throw new JsonException("not a Moveset Mapper file (\"format\" is not \"" + Format + "\")");
            var ver = Json.GetInt(d, "version");
            if (ver != Version)
                throw new JsonException("version " + (ver.HasValue ? ver.ToString() : "?") + ": this Mapper reads version " + Version +
                                        (ver > Version ? " (the file was written by a newer Mapper)" : ""));
            var m = new MappingFile { Name = Json.GetString(d, "name") ?? "" };
            var b = Json.Obj(Json.Get(d, "base"));
            if (b != null)
            {
                m.BaseFighter = Paths.Resolve(dir, Json.GetString(b, "fighter"));
                string fdir = m.BaseFighter ?? dir;
                m.BaseModel = Paths.Resolve(fdir, Json.GetString(b, "model"));
                m.BaseMotion = Paths.Resolve(fdir, Json.GetString(b, "motion"));
                m.BaseScript = Paths.Resolve(fdir, Json.GetString(b, "script"));
            }
            m.BoneMapPath = Paths.Resolve(dir, Json.GetString(d, "bonemap"));
            m.DefaultYaw = Json.GetNumber(Json.Obj(Json.Get(d, "defaults")), "yaw") ?? 0;
            foreach (var so in (Json.List(Json.Get(d, "sources")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var s = new SourceRef { Id = Json.GetString(so, "id"), File = Paths.Resolve(dir, Json.GetString(so, "file")),
                                        Model = Paths.Resolve(dir, Json.GetString(so, "model")) };
                foreach (var co in (Json.List(Json.Get(so, "clips")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                    s.Clips.Add(new ClipRef { Name = Json.GetString(co, "name"), Frames = (int)(Json.GetInt(co, "frames") ?? 0), Fps = Json.GetNumber(co, "fps") ?? 0 });
                m.Sources.Add(s);
            }
            foreach (var x in Json.List(Json.Get(d, "models")) ?? new List<object>())
                if (x is string && ((string)x).Length > 0) m.Models.Add(Paths.Resolve(dir, (string)x));
            ReadSlots(Json.Obj(Json.Get(d, "slots")), m.Sets[0].Slots, dir);
            foreach (var so in (Json.List(Json.Get(d, "sets")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                string id = Json.GetString(so, "id");
                MoveSet ms;
                if (id == MoveSet.MainId) ms = m.Sets[0];
                else if (string.IsNullOrEmpty(id) || m.Set(id) != null) continue;      // (the checker says why)
                else m.Sets.Add(ms = new MoveSet { Id = id });
                ms.Label = Json.GetString(so, "label") ?? "";
                if (ms != m.Sets[0]) ReadSlots(Json.Obj(Json.Get(so, "slots")), ms.Slots, dir);
                foreach (var x in so.Where(x => !SetKeys.Contains(x.Key))) ms.Extra[x.Key] = x.Value;
            }
            foreach (var x in d.Where(x => !TopKeys.Contains(x.Key))) m.Extra[x.Key] = x.Value;
            return m;
        }

        static void ReadSlots(Dictionary<string, object> slots, SortedDictionary<string, SortedDictionary<string, SlotEntry>> into, string dir)
        {
            if (slots != null)
                foreach (var f in slots)
                {
                    var fo = Json.Obj(f.Value);
                    if (fo == null) continue;
                    foreach (var kv in fo)
                    {
                        var so = Json.Obj(kv.Value);
                        if (so == null) continue;
                        SortedDictionary<string, SlotEntry> fd;
                        if (!into.TryGetValue(f.Key, out fd)) into[f.Key] = fd = new SortedDictionary<string, SlotEntry>(StringComparer.Ordinal);
                        var e = fd[kv.Key] = new SlotEntry();
                        e.Name = Json.GetString(so, "name") ?? "";
                        e.Use = Json.GetString(so, "use");
                        e.Inherit = Json.GetString(so, "inherit");
                        if (e.Use == "inherit" && e.Inherit == null) e.Inherit = MoveSet.MainId;
                        e.New = Json.Get(so, "new") is bool && (bool)Json.Get(so, "new");
                        foreach (var po in (Json.List(Json.Get(so, "pieces")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                            e.Pieces.Add(new Piece
                            {
                                Source = Json.GetString(po, "source"), Clip = Json.GetString(po, "clip"),
                                First = (int)(Json.GetInt(po, "first") ?? 0), Last = (int)(Json.GetInt(po, "last") ?? 0),
                            });
                        var len = Json.Get(so, "length");
                        if (len is string) e.Length = (string)len == "base" ? "base" : "source";
                        else if (Json.GetInt(so, "length").HasValue) { e.Length = "frames"; e.LengthFrames = (int)Json.GetInt(so, "length").Value; }
                        e.Yaw = Json.GetNumber(so, "yaw");
                        e.Height = Json.GetNumber(so, "height");
                        e.Hold = (int)(Json.GetInt(so, "hold") ?? 0);
                        foreach (var ro in (Json.List(Json.Get(so, "rates")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                        {
                            var rf = Json.GetNumber(ro, "from");
                            var rr = Json.GetNumber(ro, "rate");
                            if (rf.HasValue && rr.HasValue) e.Rates.Add(new RateRow { From = (int)Math.Round(rf.Value), Rate = rr.Value, Origin = Json.GetString(ro, "origin") });
                        }
                        e.RatesFrom = Json.GetString(so, "rates_from");
                        e.Notes = Json.GetString(so, "notes") ?? "";
                        e.Marks = Json.Get(so, "marks");
                        e.Auto = ReadAuto(Json.Get(so, "auto"), dir);
                        e.Parts.AddRange(ReadParts(Json.Get(so, "parts"), dir));
                        foreach (var x in so.Where(x => !SlotKeys.Contains(x.Key))) e.Extra[x.Key] = x.Value;
                    }
                }
        }
    }

    /// <summary>One source bone's decision in the bone map.</summary>
    public class BoneEntry
    {
        public string Action;                // "map", "extra" or "drop"
        public string To;                    // the base bone (map)
        public string By;                    // "name", "position" or "user"
        public double Score;                 // the suggestion's confidence (not saved)
        public BoneEntry Clone() { return (BoneEntry)MemberwiseClone(); }
    }

    /// <summary>The bone map file: one source rig's bones -> the base's (format "moveset-mapper-bonemap", version 1).
    /// Saved once per source rig and reused across mappings.</summary>
    public class BoneMap
    {
        public const string Format = "moveset-mapper-bonemap";
        public const int Version = 1;
        public int RigBones;
        public string RigSignature, Base;
        public readonly SortedDictionary<string, BoneEntry> Bones = new SortedDictionary<string, BoneEntry>(StringComparer.Ordinal);

        public string ToJson()
        {
            var o = new JObj();
            o.Add("format", Format);
            o.Add("version", Version);
            o.Add("_comment", "Moveset Mapper bone map: source bone -> {action map (to a base bone) / extra (kept) / drop}; docs/moveset-mapper.md");
            var rig = new JObj();
            rig.Add("bones", RigBones);
            rig.Add("signature", RigSignature);
            o.Add("rig", rig);
            o.Add("base", Base);
            var bones = new JObj();
            foreach (var kv in Bones)
            {
                var e = new JObj();
                e.Add("action", kv.Value.Action);
                if (kv.Value.Action == "map") e.Add("to", kv.Value.To);
                if (!string.IsNullOrEmpty(kv.Value.By)) e.Add("by", kv.Value.By);
                bones.Add(kv.Key, e);
            }
            o.Add("bones", bones);
            return Json.Write(o);
        }

        public void Save(string path) { File.WriteAllText(path, ToJson(), new UTF8Encoding(false)); }

        public static BoneMap Load(string path) { return Parse(File.ReadAllText(path, Encoding.UTF8)); }

        public static BoneMap Parse(string text)
        {
            var d = Json.Obj(Json.Parse(text));
            if (d == null || Json.GetString(d, "format") != Format || Json.GetInt(d, "version") != Version)
                throw new JsonException("not a version-" + Version + " bone map (\"format\": \"" + Format + "\")");
            var m = new BoneMap();
            var rig = Json.Obj(Json.Get(d, "rig"));
            m.RigBones = (int)(Json.GetInt(rig, "bones") ?? 0);
            m.RigSignature = Json.GetString(rig, "signature");
            m.Base = Json.GetString(d, "base");
            var bones = Json.Obj(Json.Get(d, "bones"));
            if (bones != null)
                foreach (var kv in bones)
                {
                    var e = Json.Obj(kv.Value);
                    if (e == null) continue;
                    string act = Json.GetString(e, "action");
                    if (act != "map" && act != "extra" && act != "drop") continue;
                    m.Bones[kv.Key] = new BoneEntry { Action = act, To = Json.GetString(e, "to"), By = Json.GetString(e, "by") };
                }
            return m;
        }
    }
}
