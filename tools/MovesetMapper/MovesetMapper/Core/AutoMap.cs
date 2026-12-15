using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using MovesetMapper.Fbx;

namespace MovesetMapper.Core
{
    /// <summary>A rules file (tools/MovesetMapper/rules/*.json, format "moveset-mapper-rules"): name patterns and hints that say
    /// which source clip suits which Smash 4 slot (docs/moveset-mapper.md "Auto-mapping rules"). No game data: one file
    /// a source game (or a family of converted characters). tools/moveset_automap.py reads the same files the same way.</summary>
    public class MapRules
    {
        public const string Format = "moveset-mapper-rules";
        public const int Version = 1;

        public string Name = "", Title = "", Path;
        /// <summary>(v0.5.0) An override file's base: the `name` of the rules file it adds to (e.g. one character of a
        /// game); null for a game's own rules. It is applied on top of that file when its own `detect` fits the clips.</summary>
        public string Extends;
        public Regex Detect, Strip;
        public readonly List<string> Folders = new List<string>();
        public double High = 0.75, Medium = 0.5, KeepBelow = 0.35, ReusePenalty = 0.25, UpAt = 40, LowAt = -40;
        public readonly List<RuleKind> Kinds = new List<RuleKind>();
        public readonly List<Rule> Rules = new List<Rule>();
        public readonly List<RuleCheck> Checks = new List<RuleCheck>();
        /// <summary>Set picks: a slot gets this clip, whatever the rules score (`pick`).</summary>
        public readonly List<RulePick> Picks = new List<RulePick>();
        /// <summary>Slots left to the user: no clip is suggested for them (`choose`), level "choose".</summary>
        public readonly List<RuleChoose> Chooses = new List<RuleChoose>();
        /// <summary>The override files applied on top of this one (their names), in order.</summary>
        public readonly List<string> Applied = new List<string>();

        public class RulePick
        {
            public string Slots = "", Clip = "", Why = "";
            public double Confidence = 1;
            public readonly List<string> Join = new List<string>();
            /// <summary>(v0.5.1) The clip's PRM entry the slot uses (its rates and hitboxes, and the parts' clips found by
            /// it): a clip several entries play (one jumping clip for three aerials) needs it. Null: the clip's first.</summary>
            public string Entry;
            /// <summary>(v0.5.1) A held pose: the clip's frame (-1: its middle) held for the slot's length.</summary>
            public int? Hold;
            /// <summary>(v0.5.1) Left to the user although a clip is given for now ("you choose"): the reason.</summary>
            public string Choose;
            /// <summary>(v0.5.1) A part borrowed from another Smash 4 fighter's motion.</summary>
            public RuleBorrow Borrow;
            /// <summary>(v0.5.1) Notes the slot gets when accepted.</summary>
            public string Notes = "";
            /// <summary>(v0.5.2) Parts played with this move only (ids of `parts`), besides the set's own.</summary>
            public readonly List<string> PartIds = new List<string>();
        }

        /// <summary>(v0.5.1) `borrow` in a pick: the part (an id of `parts`) plays another Smash 4 fighter's motion.</summary>
        public class RuleBorrow { public string Part = "", Fighter = "", Motion = ""; }

        /// <summary>(v0.5.1) A second character in the moves (`parts`): a Stand, played with the character's own clip.
        /// Its clips (`clips`: on the lower-case file name) are no one's suggestion of their own; a set listing the part
        /// gets, for each suggested clip, the part's clip that the same PRM entry plays. `folder`: where its clips are,
        /// from the character's clips folder (loaded with them).</summary>
        public class RulePart
        {
            public string Id = "", Label = "", Folder;
            public Regex Clips;
            /// <summary>(v0.5.2) `pair_entry`: [pattern, template] on a PRM entry of the character's clip -> the part's entry
            /// (PL_ANM_BAS_FALL -> PL_ANM_BAS_S_FALL), tried when no part clip holds the same entry.</summary>
            public readonly List<KeyValuePair<Regex, string>> PairEntry = new List<KeyValuePair<Regex, string>>();
            /// <summary>(v0.5.2) `pair`: [pattern, template] on the character's clip's stripped name -> the part clip's
            /// stripped name (bas_jump -> bas_s_jump), tried last.</summary>
            public readonly List<KeyValuePair<Regex, string>> Pair = new List<KeyValuePair<Regex, string>>();
        }

        /// <summary>(v0.5.1) The parts the rules know.</summary>
        public readonly List<RulePart> Parts = new List<RulePart>();

        /// <summary>The part a clip file belongs to (by its lower-case name), or null: the character's own.</summary>
        public RulePart PartOf(string raw)
        {
            string n = (raw ?? "").ToLowerInvariant();
            return Parts.FirstOrDefault(x => x.Clips != null && x.Clips.IsMatch(n));
        }

        /// <summary>A `choose`: slots left to the user; (v0.5.2) `for_now`: another set's id, whose suggestion the slot
        /// gets for now (its clip, with this set's parts).</summary>
        public class RuleChoose { public Regex Slots; public string Why = "", ForNow; }

        /// <summary>(v0.5.0) A slot set the rules make (`sets`): a stance with its own moves (e.g. Stand on). `only` /
        /// `except`: the clips (stripped names) it draws from; `pick` / `choose`: its own; `choose_rest`: every slot it
        /// gives no clip is left to the user ("you choose") instead of keeping the base. The entry with id "main" sets the
        /// main set's label and clips (the file's top-level pick / choose are the main set's too).</summary>
        public class RuleSet
        {
            public string Id = MoveSet.MainId, Label = "", ChooseWhy = "";
            public Regex Only, Except, OnlyPrm, ExceptPrm;
            public bool ChooseRest;
            /// <summary>(v0.5.2) `inherit`: the id of the set whose suggestion every slot this set neither picks nor leaves
            /// to the user takes ("the same as Stand off"); `inherit_slots`: only the slots whose script it matches.</summary>
            public string Inherit;
            public Regex InheritSlots;
            /// <summary>(v0.5.1) The parts played with this set's moves (ids of the rules' `parts`).</summary>
            public readonly List<string> PartIds = new List<string>();
            public readonly List<RulePick> Picks = new List<RulePick>();
            public readonly List<RuleChoose> Chooses = new List<RuleChoose>();
            /// <summary>Whether the set draws a clip: `only` on its stripped name or `only_prm` on one of its PRM entry names
            /// (the sidecar's rate sets: PL_ANM_SPA_S_10) lets it in (neither given: every clip); `except` / `except_prm` keep it out.</summary>
            public bool Draws(string name, IEnumerable<string> entries = null)
            {
                var es = (entries ?? Enumerable.Empty<string>()).Where(e => !string.IsNullOrEmpty(e)).ToList();
                bool @in = (Only == null && OnlyPrm == null) || (Only != null && Only.IsMatch(name)) || (OnlyPrm != null && es.Any(e => OnlyPrm.IsMatch(e)));
                bool @out = (Except != null && Except.IsMatch(name)) || (ExceptPrm != null && es.Any(e => ExceptPrm.IsMatch(e)));
                return @in && !@out;
            }
        }

        /// <summary>The sets the rules make, as written (the "main" entry among them, if any).</summary>
        public readonly List<RuleSet> Sets = new List<RuleSet>();

        /// <summary>The rules for one set: its entry, with the top-level pick / choose for the main set.</summary>
        public RuleSet SetRules(string id)
        {
            id = string.IsNullOrEmpty(id) ? MoveSet.MainId : id;
            var e = Sets.FirstOrDefault(x => x.Id == id);
            if (id != MoveSet.MainId) return e;
            var m = new RuleSet { Id = id };
            if (e != null) { m.Label = e.Label; m.Only = e.Only; m.Except = e.Except; m.OnlyPrm = e.OnlyPrm; m.ExceptPrm = e.ExceptPrm; m.ChooseRest = e.ChooseRest; m.ChooseWhy = e.ChooseWhy; m.Inherit = e.Inherit; m.InheritSlots = e.InheritSlots; m.PartIds.AddRange(e.PartIds); m.Picks.AddRange(e.Picks); m.Chooses.AddRange(e.Chooses); }
            m.Picks.AddRange(Picks);
            m.Chooses.AddRange(Chooses);
            return m;
        }

        /// <summary>The ids of the sets to suggest for: main, then each other set the rules make.</summary>
        public List<string> SetIds() { return new[] { MoveSet.MainId }.Concat(Sets.Where(x => x.Id != MoveSet.MainId).Select(x => x.Id)).ToList(); }

        static List<RulePick> ParsePicks(object list)
        {
            var o = new List<RulePick>();
            foreach (var d in (Json.List(list) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var pk = new RulePick { Slots = Json.GetString(d, "slots") ?? "", Clip = Json.GetString(d, "clip") ?? "", Why = Json.GetString(d, "why") ?? "",
                                        Confidence = Math.Max(0, Math.Min(1, Json.GetNumber(d, "confidence") ?? 1)) };
                foreach (var j in Json.List(Json.Get(d, "join")) ?? new List<object>()) if (j is string) pk.Join.Add((string)j);
                pk.Entry = Json.GetString(d, "entry");
                var hold = Json.Get(d, "hold");
                if (hold is bool && (bool)hold) pk.Hold = -1;
                else if (Json.GetInt(d, "hold").HasValue) pk.Hold = (int)Math.Max(0, Json.GetInt(d, "hold").Value);
                pk.Choose = Json.GetString(d, "choose");
                pk.Notes = Json.GetString(d, "notes") ?? "";
                var b = Json.Obj(Json.Get(d, "borrow"));
                if (b != null) pk.Borrow = new RuleBorrow { Part = Json.GetString(b, "part") ?? "", Fighter = Json.GetString(b, "fighter") ?? "", Motion = Json.GetString(b, "motion") ?? "" };
                foreach (var x in Json.List(Json.Get(d, "parts")) ?? new List<object>()) if (x is string) pk.PartIds.Add((string)x);
                if (pk.Slots.Length > 0 && pk.Clip.Length > 0) o.Add(pk);
            }
            return o;
        }

        /// <summary>(v0.5.2) A part's pair map: [[pattern, template], ...].</summary>
        static List<KeyValuePair<Regex, string>> ParsePairs(object list)
        {
            var o = new List<KeyValuePair<Regex, string>>();
            foreach (var x in Json.List(list) ?? new List<object>())
            {
                var l = Json.List(x);
                if (l == null || l.Count != 2 || !(l[0] is string) || ((string)l[0]).Length == 0 || !(l[1] is string)) continue;
                o.Add(new KeyValuePair<Regex, string>(Rx((string)l[0]), (string)l[1]));
            }
            return o;
        }

        static List<RuleChoose> ParseChooses(object list)
        {
            var o = new List<RuleChoose>();
            foreach (var d in (Json.List(list) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var ch = new RuleChoose { Slots = Rx(Json.GetString(d, "slots")), Why = Json.GetString(d, "why") ?? "", ForNow = Json.GetString(d, "for_now") };
                if (ch.ForNow == "") ch.ForNow = null;
                if (ch.Slots != null) o.Add(ch);
            }
            return o;
        }

        public class RuleKind { public string Id, Label; public Regex Match; public bool Skip; }

        public class Rule
        {
            public Regex Match;
            public string Label = "", Why = "";
            public readonly List<KeyValuePair<string, double>> Slots = new List<KeyValuePair<string, double>>();
            public readonly List<string> Join = new List<string>();
            public bool Share;
        }

        public class RuleCheck
        {
            public Regex Slots, Match;
            public string Kind, Height, Why = "";
            public double[] FirstHit;
            public int HitsAtLeast;
            public bool? NoHits;
            public double Add;
        }

        static Regex Rx(string s) { return string.IsNullOrEmpty(s) ? null : new Regex(s, RegexOptions.CultureInvariant); }

        public static MapRules Load(string path)
        {
            var r = Parse(File.ReadAllText(path, Encoding.UTF8));
            r.Path = System.IO.Path.GetFullPath(path);
            return r;
        }

        public static MapRules Parse(string text)
        {
            var d = Json.Obj(Json.Parse(text));
            if (d == null || Json.GetString(d, "format") != Format)
                throw new JsonException("not a Moveset Mapper rules file (\"format\" is not \"" + Format + "\")");
            if (Json.GetInt(d, "version") != Version) throw new JsonException("rules version " + Json.GetInt(d, "version") + ": this Mapper reads version " + Version);
            var r = new MapRules { Name = Json.GetString(d, "name") ?? "", Title = Json.GetString(d, "title") ?? "", Extends = Json.GetString(d, "extends") };
            r.Detect = Rx(Json.GetString(d, "detect"));
            r.Strip = Rx(Json.GetString(d, "strip"));
            foreach (var f in Json.List(Json.Get(d, "folders")) ?? new List<object>()) if (f is string) r.Folders.Add((string)f);
            var lv = Json.Obj(Json.Get(d, "levels"));
            r.High = Json.GetNumber(lv, "high") ?? r.High;
            r.Medium = Json.GetNumber(lv, "medium") ?? r.Medium;
            r.KeepBelow = Json.GetNumber(d, "keep_below") ?? r.KeepBelow;
            r.ReusePenalty = Json.GetNumber(d, "reuse_penalty") ?? r.ReusePenalty;
            var prm = Json.Obj(Json.Get(d, "prm"));
            r.UpAt = Json.GetNumber(prm, "up_at") ?? r.UpAt;
            r.LowAt = Json.GetNumber(prm, "low_at") ?? r.LowAt;
            foreach (var k in (Json.List(Json.Get(d, "kinds")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                r.Kinds.Add(new RuleKind { Id = Json.GetString(k, "id") ?? "", Label = Json.GetString(k, "label") ?? Json.GetString(k, "id") ?? "",
                                           Match = Rx(Json.GetString(k, "match")), Skip = Json.Get(k, "skip") is bool && (bool)Json.Get(k, "skip") });
            foreach (var o in (Json.List(Json.Get(d, "rules")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var ru = new Rule { Match = Rx(Json.GetString(o, "match")), Label = Json.GetString(o, "label") ?? "", Why = Json.GetString(o, "why") ?? "",
                                    Share = Json.Get(o, "share") is bool && (bool)Json.Get(o, "share") };
                if (ru.Match == null) continue;
                var sl = Json.Obj(Json.Get(o, "slots"));
                if (sl != null)
                    foreach (var kv in sl)
                    {
                        double? v = kv.Value is double ? (double?)(double)kv.Value : kv.Value is long ? (double?)(long)kv.Value : null;
                        if (v.HasValue) ru.Slots.Add(new KeyValuePair<string, double>(kv.Key, v.Value));
                    }
                foreach (var j in Json.List(Json.Get(o, "join")) ?? new List<object>()) if (j is string) ru.Join.Add((string)j);
                r.Rules.Add(ru);
            }
            foreach (var o in (Json.List(Json.Get(d, "checks")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var c = new RuleCheck { Slots = Rx(Json.GetString(o, "slots")), Match = Rx(Json.GetString(o, "match")), Kind = Json.GetString(o, "kind"),
                                        Height = Json.GetString(o, "height"), Why = Json.GetString(o, "why") ?? "", Add = Json.GetNumber(o, "add") ?? 0,
                                        HitsAtLeast = (int)(Json.GetInt(o, "hits_at_least") ?? 0) };
                var fh = Json.List(Json.Get(o, "first_hit"));
                if (fh != null && fh.Count == 2) c.FirstHit = new[] { Convert.ToDouble(fh[0], CultureInfo.InvariantCulture), Convert.ToDouble(fh[1], CultureInfo.InvariantCulture) };
                if (Json.Get(o, "no_hits") is bool) c.NoHits = (bool)Json.Get(o, "no_hits");
                r.Checks.Add(c);
            }
            r.Picks.AddRange(ParsePicks(Json.Get(d, "pick")));
            r.Chooses.AddRange(ParseChooses(Json.Get(d, "choose")));
            foreach (var o in (Json.List(Json.Get(d, "parts")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                string id = Json.GetString(o, "id");
                if (string.IsNullOrEmpty(id) || r.Parts.Any(x => x.Id == id)) continue;
                var part = new RulePart { Id = id, Label = Json.GetString(o, "label") ?? id, Clips = Rx(Json.GetString(o, "clips")), Folder = Json.GetString(o, "folder") };
                part.PairEntry.AddRange(ParsePairs(Json.Get(o, "pair_entry")));
                part.Pair.AddRange(ParsePairs(Json.Get(o, "pair")));
                r.Parts.Add(part);
            }
            foreach (var o in (Json.List(Json.Get(d, "sets")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                string id = Json.GetString(o, "id");
                if (string.IsNullOrEmpty(id) || r.Sets.Any(x => x.Id == id)) continue;
                var rs = new RuleSet { Id = id, Label = Json.GetString(o, "label") ?? "", Only = Rx(Json.GetString(o, "only")), Except = Rx(Json.GetString(o, "except")),
                                       OnlyPrm = Rx(Json.GetString(o, "only_prm")), ExceptPrm = Rx(Json.GetString(o, "except_prm")),
                                       ChooseRest = Json.Get(o, "choose_rest") is bool && (bool)Json.Get(o, "choose_rest"), ChooseWhy = Json.GetString(o, "choose_why") ?? "",
                                       Inherit = Json.GetString(o, "inherit"), InheritSlots = Rx(Json.GetString(o, "inherit_slots")) };
                if (rs.Inherit == "") rs.Inherit = null;
                rs.Picks.AddRange(ParsePicks(Json.Get(o, "pick")));
                rs.Chooses.AddRange(ParseChooses(Json.Get(o, "choose")));
                foreach (var x in Json.List(Json.Get(o, "parts")) ?? new List<object>()) if (x is string) rs.PartIds.Add((string)x);
                r.Sets.Add(rs);
            }
            return r;
        }

        /// <summary>This file with an override file on top (v0.5.0): the override's picks, choices, rules and kinds come
        /// first (a rule's score for a clip and slot still counts at its highest), its checks after this file's; the name
        /// and title are the override's; everything else (detect, strip, folders, levels, keep_below, ...) is this file's.</summary>
        public MapRules With(MapRules over)
        {
            var r = new MapRules
            {
                Name = over.Name, Title = over.Title.Length > 0 ? over.Title : Title, Path = Path, Detect = Detect, Strip = Strip,
                High = High, Medium = Medium, KeepBelow = KeepBelow, ReusePenalty = ReusePenalty, UpAt = UpAt, LowAt = LowAt,
            };
            r.Folders.AddRange(Folders);
            r.Kinds.AddRange(over.Kinds); r.Kinds.AddRange(Kinds);
            r.Rules.AddRange(over.Rules); r.Rules.AddRange(Rules);
            r.Checks.AddRange(Checks); r.Checks.AddRange(over.Checks);
            r.Picks.AddRange(over.Picks); r.Picks.AddRange(Picks);
            r.Chooses.AddRange(over.Chooses); r.Chooses.AddRange(Chooses);
            r.Parts.AddRange(over.Parts); r.Parts.AddRange(Parts.Where(x => !over.Parts.Any(y => y.Id == x.Id)));
            // sets: the override's replace this file's of the same id; the rest of this file's, then the override's new ones
            r.Sets.AddRange(Sets.Select(x => over.Sets.FirstOrDefault(y => y.Id == x.Id) ?? x));
            r.Sets.AddRange(over.Sets.Where(y => !Sets.Any(x => x.Id == y.Id)));
            r.Applied.AddRange(Applied); r.Applied.Add(over.Name);
            return r;
        }

        /// <summary>The rules for a set of clip names: the best game file (Best) with every override file that extends it
        /// and whose own `detect` fits the names (30% at least) on top, in file-name order; null when none fits.</summary>
        public static MapRules For(IList<MapRules> all, ICollection<string> names)
        {
            var best = Best(all, names);
            if (best == null) return null;
            foreach (var o in all.Where(x => x.Extends == best.Name))
                if (o.DetectShare(names) >= 0.3 - 1e-9) best = best.With(o);
            return best;
        }

        /// <summary>A rules file by path; an override file comes on top of the file it extends (by name, in its folder).</summary>
        public static MapRules LoadResolved(string path)
        {
            var r = Load(path);
            if (r.Extends == null) return r;
            var b = LoadFolder(System.IO.Path.GetDirectoryName(r.Path)).FirstOrDefault(x => x.Name == r.Extends && x.Extends == null);
            if (b == null) throw new JsonException("rules " + r.Name + " extends \"" + r.Extends + "\", which isn't in its folder");
            return b.With(r);
        }

        /// <summary>The rules files in a folder (unreadable ones are skipped; `problems` gets why).</summary>
        public static List<MapRules> LoadFolder(string dir, List<string> problems = null)
        {
            var o = new List<MapRules>();
            if (dir == null || !Directory.Exists(dir)) return o;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(f => f, StringComparer.Ordinal))
            {
                try { o.Add(Load(f)); }
                catch (Exception e) { if (problems != null) problems.Add(System.IO.Path.GetFileName(f) + ": " + e.Message); }
            }
            return o;
        }

        /// <summary>The rules folder next to the exe (rules/).</summary>
        public static string DefaultFolder { get { return FolderOverride ?? System.IO.Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "rules"); } }
        /// <summary>(tests) Another rules folder in place of the one next to the Mapper.</summary>
        public static string FolderOverride;

        /// <summary>The share of the names the rules' "detect" pattern matches (0 without one).</summary>
        public double DetectShare(ICollection<string> names)
        {
            if (Detect == null || names.Count == 0) return 0;
            return names.Count(n => Detect.IsMatch(n.ToLowerInvariant())) / (double)names.Count;
        }

        /// <summary>The rules that fit a set of clip names best (at least 30% of them matching its "detect"), or null.</summary>
        public static MapRules Best(IEnumerable<MapRules> all, ICollection<string> names)
        {
            MapRules best = null;
            double bs = 0.3 - 1e-9;
            foreach (var r in all)
            {
                if (r.Extends != null) continue;        // (an override file is never picked on its own)
                double s = r.DetectShare(names);
                if (s > bs) { best = r; bs = s; }
            }
            return best;
        }

        /// <summary>A clip's name as the rules see it: lower case, the "strip" pattern (a character code) removed.</summary>
        public string NameOf(string raw)
        {
            string n = (raw ?? "").ToLowerInvariant();
            if (Strip != null) n = Strip.Replace(n, "", 1);
            return n;
        }

        public RuleKind KindOf(string name) { return Kinds.FirstOrDefault(k => k.Match != null && k.Match.IsMatch(name)); }

        public string LevelOf(double score) { return score >= High - 1e-9 ? "high" : score >= Medium - 1e-9 ? "medium" : "low"; }

        /// <summary>A slot name in a rule ("AttackS3S", or "AppealHi*": every script starting with "AppealHi") against a script.</summary>
        public static bool SlotMatches(string spec, string script)
        {
            if (spec.EndsWith("*")) return script.StartsWith(spec.Substring(0, spec.Length - 1), StringComparison.Ordinal);
            return spec == script;
        }

        /// <summary>The label a clip goes by in the reasons: the first matching rule's own label, else its name.</summary>
        public string LabelOf(string name)
        {
            var r = Rules.FirstOrDefault(x => x.Label.Length > 0 && x.Match.IsMatch(name));
            return r != null ? r.Label : name;
        }
    }

    /// <summary>What the auto-map knows of one clip: its names, kind, frames and what its rate data (the converter's sidecar,
    /// first rate set) says: the first hit (clip frame and real frame with the data's rates), the hits, the hitbox
    /// height.</summary>
    public class ClipFacts
    {
        public string Source, Clip, Raw, Name, Kind, KindLabel, Entry;
        public List<string> Entries = new List<string>();    // every rate set's PRM entry name (PL_ANM_ATK_5H ...)
        public bool Skip;
        public int Frames;
        public double Fps = 30;
        public double? FirstHit;
        public int? FirstHitReal;
        public int Hits;
        public string Height;               // "up", "mid", "low" (null: no hitboxes)
        public double? HitY;
        public string Label;                // what the reasons call it (the rule's label, e.g. "5H")

        public override string ToString() { return Raw; }

        /// <summary>The facts of a clip: name (one clip a file: the file's name, else the take's), frames, and the first rate set.</summary>
        public static ClipFacts Of(Project p, SourceRef s, FbxClip c, MapRules rules)
        {
            string raw = s.Clips.Count <= 1 && s.File != null ? System.IO.Path.GetFileNameWithoutExtension(s.File) : c.Name;
            var sets = p.RateSets(s.Id);
            var f = Make(s.Id, c.Name, raw, c.Frames, c.Fps, sets.FirstOrDefault(), rules);
            f.Entries = sets.Select(x => x.Entry).Where(x => !string.IsNullOrEmpty(x)).ToList();
            return f;
        }

        public static ClipFacts Make(string source, string clip, string raw, int frames, double fps, RateSet set, MapRules rules)
        {
            var f = new ClipFacts { Source = source, Clip = clip, Raw = raw, Frames = frames, Fps = fps > 0 ? fps : 30 };
            f.Name = rules.NameOf(raw);
            var k = rules.KindOf(f.Name);
            f.Kind = k != null ? k.Id : "other";
            f.KindLabel = k != null ? k.Label : "Other";
            f.Skip = k != null && k.Skip;
            f.Label = rules.LabelOf(f.Name);
            if (set != null)
            {
                f.Entry = set.Entry;
                if (!string.IsNullOrEmpty(set.Entry)) f.Entries.Add(set.Entry);
                f.Hits = set.Hits.Count;
                if (set.Hits.Count > 0)
                {
                    double fh = set.Hits.Min(h => h[0]);
                    f.FirstHit = fh;
                    var e = new SlotEntry { Use = "source" };
                    e.Pieces.Add(new Piece { Source = source, Clip = clip, First = 0, Last = Math.Max(0, frames - 1) });
                    e.Rates.AddRange(set.RowsFor(0, Math.Max(0, frames - 1), 0));
                    var t = SlotTiming.Of(e, null, x => f.Fps);
                    f.FirstHitReal = t.RealFrameOf(Math.Min(fh, Math.Max(0, frames - 1)));
                    var live = set.Hitboxes.Where(h => h.LiveAt(fh)).ToList();
                    if (live.Count == 0) live = set.Hitboxes;
                    if (live.Count > 0)
                    {
                        double y = live.Max(h => h.Offset.Y);
                        f.HitY = y;
                        f.Height = y >= rules.UpAt - 1e-9 ? "up" : live.All(h => h.Offset.Y <= rules.LowAt + 1e-9) ? "low" : "mid";
                    }
                }
            }
            return f;
        }

        /// <summary>One line for the gallery / reports: frames, fps, the first hit.</summary>
        public string Summary
        {
            get
            {
                string s = string.Format(CultureInfo.InvariantCulture, "{0} frames at {1:0.##} fps", Frames, Fps);
                if (FirstHitReal.HasValue) s += string.Format(CultureInfo.InvariantCulture, ", {0} hit{1}, first on real frame {2}", Hits, Hits == 1 ? "" : "s", FirstHitReal);
                else if (Entry != null) s += ", no hits";
                return s;
            }
        }
    }

    /// <summary>A suggestion for one slot: its clip(s) from the source ("source") or the base's own animation ("base"),
    /// how sure (0 - 1, and high / medium / low / keep) and why, in plain words.</summary>
    public class Suggestion
    {
        public SlotInfo Slot;
        public string Use;                          // "source" or "base"
        public readonly List<ClipFacts> Pieces = new List<ClipFacts>();
        public double Confidence;
        public string Level;                        // "high", "medium", "low", "keep", "choose" (left to the user)
        public string Why = "";
        public bool Share;
        /// <summary>(v0.5.1) The PRM entry the pick named (null: the clip's first).</summary>
        public string Entry;
        /// <summary>(v0.5.1) A held pose: the clip frame held for the slot's length (null: the clips play).</summary>
        public int? Hold;
        /// <summary>(v0.5.1) The parts played with it (a Stand's side of the move, or a borrowed move).</summary>
        public readonly List<SlotPart> Parts = new List<SlotPart>();
        public string Notes = "";
        /// <summary>(v0.5.2) Taken from another set ("the same as Stand off"): that set's id and label; null: this set's own.</summary>
        public string Inherit, InheritLabel;
        public ClipFacts Clip { get { return Pieces.FirstOrDefault(); } }
        /// <summary>A copy (the same clips and parts).</summary>
        public Suggestion Copy()
        {
            var o = new Suggestion { Slot = Slot, Use = Use, Confidence = Confidence, Level = Level, Why = Why, Share = Share, Entry = Entry, Hold = Hold, Notes = Notes, Inherit = Inherit, InheritLabel = InheritLabel };
            o.Pieces.AddRange(Pieces);
            o.Parts.AddRange(Parts.Select(x => x.Clone()));
            return o;
        }
        public override string ToString()
        {
            return Slot.Id + " <- " + (Inherit != null ? "(same as " + InheritLabel + ") " : "") + (Use == "base" ? (Level == "choose" ? "(you choose)" : "(keep the base)") : string.Join(" + ", Pieces.Select(p => p.Raw))) +
                   (Hold.HasValue ? " (frame " + Hold.Value.ToString(CultureInfo.InvariantCulture) + " held)" : "") + (Entry != null ? " as " + Entry : "") +
                   string.Concat(Parts.Select(x => " with " + x.Label + ": " + (x.Borrow != null ? "borrowed " + x.Borrow.Script + " from " + x.Borrow.Hint : string.Join(" + ", x.Pieces.Select(c => c.Source))))) +
                   string.Format(CultureInfo.InvariantCulture, " [{0} {1:0.00}] {2}", Level, Confidence, Why);
        }
    }

    /// <summary>The auto-map (docs/moveset-mapper.md "Auto-mapping rules"): every rule a clip's name matches gives it
    /// candidate slots with a score; the checks raise or lower each candidate by what the clip's rate data says (its
    /// first hit's real frame, its hits, how high it hits); then each slot, best score first, takes its best clip, a clip
    /// already taken counting reuse_penalty less a time (unless its rule shares it); a slot whose best is under keep_below
    /// keeps the base's animation. tools/moveset_automap.py does the same (the tests compare the two).</summary>
    public static class AutoMap
    {
        class Cand
        {
            public SlotInfo Slot;
            public int SlotIndex;
            public ClipFacts Clip;
            public List<ClipFacts> Pieces;
            public double Score;
            public string Why;
            public bool Share;
            public MapRules.RulePick Pick;
            public readonly List<string> Checks = new List<string>();
        }

        static string Fill(string text, ClipFacts c)
        {
            return text.Replace("{first_hit}", c.FirstHitReal.HasValue ? c.FirstHitReal.Value.ToString(CultureInfo.InvariantCulture) : "?")
                       .Replace("{hits}", c.Hits.ToString(CultureInfo.InvariantCulture))
                       .Replace("{height}", c.Height ?? "?")
                       .Replace("{frames}", c.Frames.ToString(CultureInfo.InvariantCulture));
        }

        static bool Applies(MapRules.RuleCheck k, string script, ClipFacts c)
        {
            if (k.Slots != null && !k.Slots.IsMatch(script)) return false;
            if (k.Match != null && !k.Match.IsMatch(c.Name)) return false;
            if (k.Kind != null && k.Kind != c.Kind) return false;
            if (k.FirstHit != null && !(c.FirstHitReal.HasValue && c.FirstHitReal.Value >= k.FirstHit[0] - 1e-9 && c.FirstHitReal.Value <= k.FirstHit[1] + 1e-9)) return false;
            if (k.HitsAtLeast > 0 && c.Hits < k.HitsAtLeast) return false;
            if (k.NoHits.HasValue && (c.Hits == 0) != k.NoHits.Value) return false;
            if (k.Height != null && c.Height != k.Height) return false;
            return true;
        }

        /// <summary>Rounds a score as both implementations do (4 places), so float sums can't order them differently.</summary>
        public static double Round(double x) { return Math.Round(x, 4, MidpointRounding.AwayFromZero); }

        /// <summary>(v0.5.2) A pair map's template with $1 .. $9 filled from a match (as tools/moveset_automap.py).</summary>
        public static string Expand(Match m, string template)
        {
            return Regex.Replace(template, @"\$(\d)", g => { int k = g.Groups[1].Value[0] - '0'; return k < m.Groups.Count && m.Groups[k].Success ? m.Groups[k].Value : ""; });
        }

        /// <summary>(v0.5.1 / v0.5.2) The part's clip played with a clip of the character, and the PRM entry its rates come
        /// from; null: none. 1. the part's clip holding the same entry (`entries[0]`: the pick's, else the clip's first);
        /// 2. `pair_entry`: each entry (in order) through the part's entry map, the first part clip holding what it makes;
        /// 3. `pair`: the clip's stripped name through the part's name map, the part clip of that name (rates: its own
        /// first entry).</summary>
        public static KeyValuePair<ClipFacts, string>? PairPart(MapRules rules, MapRules.RulePart def, IList<ClipFacts> partClips, IList<string> entries, ClipFacts clip)
        {
            var mine = partClips.Where(c => rules.PartOf(c.Raw) == def).OrderBy(c => c.Raw, StringComparer.Ordinal).ToList();
            if (entries.Count > 0)
            {
                var hit = mine.FirstOrDefault(c => c.Entries.Contains(entries[0]));
                if (hit != null) return new KeyValuePair<ClipFacts, string>(hit, entries[0]);
            }
            foreach (var e in entries)
                foreach (var pr in def.PairEntry)
                {
                    var m = pr.Key.Match(e);
                    if (!m.Success) continue;
                    string want = Expand(m, pr.Value);
                    var hit = mine.FirstOrDefault(c => c.Entries.Contains(want));
                    if (hit != null) return new KeyValuePair<ClipFacts, string>(hit, want);
                }
            foreach (var pr in def.Pair)
            {
                var m = pr.Key.Match(clip.Name);
                if (!m.Success) continue;
                string want = Expand(m, pr.Value);
                var hit = mine.FirstOrDefault(c => c.Name == want);
                if (hit != null) return new KeyValuePair<ClipFacts, string>(hit, hit.Entries.FirstOrDefault());
            }
            return null;
        }

        /// <summary>The parts of a suggestion: a borrowed move, else each part's paired clip (PairPart).</summary>
        static List<SlotPart> PartsOf(MapRules rules, IEnumerable<string> ids, MapRules.RuleBorrow borrow, IList<string> entries, ClipFacts clip, IList<ClipFacts> partClips)
        {
            var o = new List<SlotPart>();
            foreach (var pid in ids)
            {
                var def = rules.Parts.FirstOrDefault(x => x.Id == pid);
                if (def == null) continue;
                if (borrow != null && borrow.Part == pid)
                {
                    o.Add(new SlotPart { Id = pid, Label = def.Label, Borrow = new BorrowRef { Hint = borrow.Fighter, Script = borrow.Motion } });
                    continue;
                }
                var hit = PairPart(rules, def, partClips, entries, clip);
                if (hit == null) continue;
                var pc = hit.Value.Key;
                var part = new SlotPart { Id = pid, Label = def.Label, RatesFrom = hit.Value.Value };
                part.Pieces.Add(new Piece { Source = pc.Source, Clip = pc.Clip, First = 0, Last = Math.Max(0, pc.Frames - 1) });
                o.Add(part);
            }
            return o;
        }

        /// <summary>The suggestions for one slot set (`set`: a rules set's id; null or "main": the main set): its clips
        /// (`only` / `except`, `only_prm` / `except_prm`), its picks and choices, and with `choose_rest` every slot without a clip left to the user.
        /// (v0.5.2) A set that inherits (`inherit`) takes that set's suggestion for every slot it neither picks nor leaves to
        /// the user (Suggestion.Inherit); a choice with `for_now` gives that set's clip for now.</summary>
        public static List<Suggestion> Suggest(MapRules rules, IList<ClipFacts> clips, IList<SlotInfo> slots, string set = null)
        {
            return Suggest(rules, clips, slots, set, new HashSet<string>(StringComparer.Ordinal));
        }

        static List<Suggestion> Suggest(MapRules rules, IList<ClipFacts> clips, IList<SlotInfo> slots, string set, HashSet<string> seenBefore)
        {
            var rs = rules.SetRules(set) ?? new MapRules.RuleSet { Id = set };
            var seen = new HashSet<string>(seenBefore, StringComparer.Ordinal) { rs.Id ?? MoveSet.MainId };
            var allClips = clips;
            var others = new Dictionary<string, Dictionary<string, Suggestion>>(StringComparer.Ordinal);
            Func<string, Dictionary<string, Suggestion>> other = sid =>
            {
                if (seen.Contains(sid) || (sid != MoveSet.MainId && rules.SetRules(sid) == null)) return null;
                Dictionary<string, Suggestion> d;
                if (!others.TryGetValue(sid, out d))
                {
                    d = new Dictionary<string, Suggestion>(StringComparer.Ordinal);
                    foreach (var x in Suggest(rules, allClips, slots, sid, seen)) d[x.Slot.Id] = x;
                    others[sid] = d;
                }
                return d;
            };
            Func<string, string> labelOf = sid => { var e = rules.SetRules(sid); return e != null && e.Label.Length > 0 ? e.Label : sid; };
            Func<SlotInfo, bool> inherits = s => rs.Inherit != null && (rs.InheritSlots == null || rs.InheritSlots.IsMatch(s.Script));
            // (v0.5.1) a part's clips (a Stand's) are played with the character's, never suggested on their own
            var partClips = clips.Where(c => rules.PartOf(c.Raw) != null).ToList();
            clips = clips.Where(c => rules.PartOf(c.Raw) == null && rs.Draws(c.Name, c.Entries)).ToList();
            var byName = new Dictionary<string, ClipFacts>(StringComparer.Ordinal);
            foreach (var c in clips) if (!byName.ContainsKey(c.Name)) byName[c.Name] = c;
            var cands = new Dictionary<string, Cand>(StringComparer.Ordinal);
            var taken = new Dictionary<int, Cand>();
            var used = new Dictionary<string, int>(StringComparer.Ordinal);
            var chosen = new Dictionary<int, MapRules.RuleChoose>();
            var inherited = new Dictionary<int, string>();
            for (int si = 0; si < slots.Count; si++)
            {
                var s = slots[si];
                if (rules.Folders.Count > 0 && !rules.Folders.Contains(s.Folder)) { if (inherits(s)) inherited[si] = rs.Inherit; continue; }
                // set picks first (the first that fits the slot and whose clip is there), then the slots left to the user,
                // then (v0.5.2) the slots another set's suggestion is taken for
                ClipFacts pc;
                var pick = rs.Picks.FirstOrDefault(x => MapRules.SlotMatches(x.Slots, s.Script) && byName.ContainsKey(rules.NameOf(x.Clip)) &&
                                                        (x.Entry == null || byName[rules.NameOf(x.Clip)].Entries.Contains(x.Entry)));
                if (pick != null && byName.TryGetValue(rules.NameOf(pick.Clip), out pc))
                {
                    var pieces = new List<ClipFacts> { pc };
                    if (!pick.Hold.HasValue)
                        foreach (var j in pick.Join) { ClipFacts jc; if (byName.TryGetValue(rules.NameOf(j), out jc) && !pieces.Contains(jc)) pieces.Add(jc); }
                    taken[si] = new Cand { Slot = s, SlotIndex = si, Clip = pc, Pieces = pieces, Score = Round(pick.Confidence), Why = pick.Why, Pick = pick };
                    int u;
                    used.TryGetValue(pc.Name, out u);
                    used[pc.Name] = u + 1;
                    continue;
                }
                var ch = rs.Chooses.FirstOrDefault(x => x.Slots.IsMatch(s.Script));
                if (ch != null) { chosen[si] = ch; continue; }
                if (inherits(s)) { inherited[si] = rs.Inherit; continue; }
                foreach (var c in clips)
                {
                    if (c.Skip) continue;
                    foreach (var r in rules.Rules)
                    {
                        var m = r.Match.Match(c.Name);
                        if (!m.Success) continue;
                        foreach (var kv in r.Slots)
                        {
                            if (!MapRules.SlotMatches(kv.Key, s.Script)) continue;
                            string key = si + "|" + c.Name;
                            Cand old;
                            if (cands.TryGetValue(key, out old) && old.Score >= kv.Value - 1e-12) continue;
                            var pieces = new List<ClipFacts> { c };
                            foreach (var j in r.Join)
                            {
                                ClipFacts jc;
                                if (byName.TryGetValue(m.Result(j), out jc) && !pieces.Contains(jc)) pieces.Add(jc);
                            }
                            cands[key] = new Cand { Slot = s, SlotIndex = si, Clip = c, Pieces = pieces, Score = kv.Value, Why = r.Why, Share = r.Share };
                        }
                    }
                }
            }
            foreach (var cd in cands.Values)
            {
                foreach (var k in rules.Checks)
                    if (Applies(k, cd.Slot.Script, cd.Clip)) { cd.Score += k.Add; if (k.Why.Length > 0) cd.Checks.Add(Fill(k.Why, cd.Clip)); }
                cd.Score = Round(Math.Max(0, Math.Min(1, cd.Score)));
            }

            var list = cands.Values.ToList();
            var bySlot = list.GroupBy(x => x.SlotIndex).ToDictionary(g => g.Key, g => g.ToList());
            while (true)
            {
                Cand best = null;
                double bs = 0;
                foreach (var cd in list)
                {
                    if (taken.ContainsKey(cd.SlotIndex)) continue;
                    int n;
                    used.TryGetValue(cd.Clip.Name, out n);
                    double s = Round(cd.Score - (cd.Share ? 0 : rules.ReusePenalty * n));
                    if (best == null || s > bs + 1e-9 || (Math.Abs(s - bs) <= 1e-9 && (cd.SlotIndex < best.SlotIndex ||
                        (cd.SlotIndex == best.SlotIndex && string.CompareOrdinal(cd.Clip.Name, best.Clip.Name) < 0))))
                    {
                        best = cd;
                        bs = s;
                    }
                }
                if (best == null || bs < rules.KeepBelow - 1e-9) break;
                best.Score = bs;
                taken[best.SlotIndex] = best;
                int u;
                used.TryGetValue(best.Clip.Name, out u);
                used[best.Clip.Name] = u + 1;
            }

            var o = new List<Suggestion>();
            for (int si = 0; si < slots.Count; si++)
            {
                var s = slots[si];
                Cand cd;
                string friendly = s.Friendly.Length > 0 ? s.Friendly : s.Script;
                if (taken.TryGetValue(si, out cd))
                {
                    var pk = cd.Pick;
                    bool yours = pk != null && pk.Choose != null;
                    var sg = new Suggestion { Slot = s, Use = "source", Confidence = cd.Score, Level = yours ? "choose" : rules.LevelOf(cd.Score), Share = cd.Share };
                    sg.Pieces.AddRange(cd.Pieces);
                    var why = new List<string> { cd.Why };
                    why.AddRange(cd.Checks);
                    if (cd.Pieces.Count > 1) why.Add("joined with " + string.Join(" and ", cd.Pieces.Skip(1).Select(p => p.Name)));
                    sg.Why = (yours ? "you choose " + friendly + (pk.Choose.Length > 0 ? ": " + pk.Choose : "") + "; for now " : "") +
                             cd.Clip.Label + ": " + string.Join(", ", why.Where(x => x.Length > 0)) + " → " + friendly;
                    if (pk != null)
                    {
                        sg.Entry = pk.Entry;
                        if (pk.Hold.HasValue) sg.Hold = pk.Hold.Value >= 0 ? Math.Min(pk.Hold.Value, Math.Max(0, cd.Clip.Frames - 1)) : Math.Max(0, cd.Clip.Frames - 1) / 2;
                        sg.Notes = pk.Notes;
                    }
                    // (v0.5.1) the parts: a borrowed move, else each part's clip that the same PRM entry plays (v0.5.2: or that
                    // the part's pair maps pair with it); the set's parts, then (v0.5.2) the pick's own
                    var borrow = pk != null ? pk.Borrow : null;
                    var ids = rs.PartIds.Concat(pk != null ? pk.PartIds : new List<string>()).Concat(borrow != null ? new[] { borrow.Part } : new string[0]).Distinct().ToList();
                    var entries = sg.Entry != null ? new List<string> { sg.Entry } : cd.Clip.Entries.ToList();
                    sg.Parts.AddRange(PartsOf(rules, ids, borrow, entries, cd.Clip, partClips));
                    o.Add(sg);
                }
                else if (chosen.ContainsKey(si))
                {
                    if (s.IsNew) continue;
                    var ch = chosen[si];
                    var sg = new Suggestion { Slot = s, Use = "base", Level = "choose", Confidence = 0,
                                              Why = "you choose " + friendly + (ch.Why.Length > 0 ? ": " + ch.Why : "") };
                    var d = ch.ForNow != null ? other(ch.ForNow) : null;
                    Suggestion src;
                    if (d != null && d.TryGetValue(s.Id, out src))
                    {
                        // (v0.5.2) left to the user, with that set's clip for now (and this set's parts on it)
                        sg.Why += "; for now as in " + labelOf(ch.ForNow) + ": " + src.Why;
                        if (src.Use == "source")
                        {
                            sg.Use = "source";
                            sg.Pieces.AddRange(src.Pieces);
                            sg.Confidence = src.Confidence;
                            sg.Entry = src.Entry;
                            sg.Hold = src.Hold;
                            sg.Notes = src.Notes ?? "";
                            var entries = src.Entry != null ? new List<string> { src.Entry } : src.Pieces[0].Entries.ToList();
                            sg.Parts.AddRange(PartsOf(rules, rs.PartIds, null, entries, src.Pieces[0], partClips));
                        }
                    }
                    o.Add(sg);
                }
                else if (inherited.ContainsKey(si))
                {
                    var d = other(inherited[si]);
                    Suggestion src;
                    if (d != null && d.TryGetValue(s.Id, out src))
                    {
                        var sg = src.Copy();
                        sg.Inherit = inherited[si];
                        sg.InheritLabel = labelOf(inherited[si]);
                        o.Add(sg);
                    }
                    else if (!s.IsNew)
                        o.Add(new Suggestion { Slot = s, Use = "base", Level = "keep", Confidence = 0, Why = "no clip looks like " + friendly + ": keep the base's own animation" });
                }
                else if (rs.ChooseRest && !(rules.Folders.Count > 0 && !rules.Folders.Contains(s.Folder)))
                {
                    if (s.IsNew) continue;
                    o.Add(new Suggestion { Slot = s, Use = "base", Level = "choose", Confidence = 0,
                                           Why = "you choose " + friendly + ": " + (rs.ChooseWhy.Length > 0 ? rs.ChooseWhy : "no clip of this set fits it") });
                }
                else
                {
                    if (s.IsNew) continue;
                    var sg = new Suggestion { Slot = s, Use = "base", Level = "keep", Confidence = 0 };
                    List<Cand> mine;
                    var near = bySlot.TryGetValue(si, out mine) ? mine.OrderByDescending(x => x.Score).ThenBy(x => x.Clip.Name, StringComparer.Ordinal).FirstOrDefault() : null;
                    sg.Why = near == null ? "no clip looks like " + friendly + ": keep the base's own animation"
                                          : string.Format(CultureInfo.InvariantCulture, "the closest clip ({0}, {1:0.00}) is taken or too unsure: keep the base's own animation", near.Clip.Name, near.Score);
                    o.Add(sg);
                }
            }
            return o;
        }

        /// <summary>Adds the slot sets the rules make to the mapping (those it doesn't have), and gives the main set the
        /// rules' label when it has none; the ids to suggest for, main first.</summary>
        public static List<string> EnsureSets(Project p, MapRules rules)
        {
            foreach (var rs in rules.Sets)
            {
                if (rs.Id == MoveSet.MainId) { if (p.Mapping.Sets[0].Label.Length == 0 && rs.Label.Length > 0) p.Mapping.Sets[0].Label = rs.Label; continue; }
                if (p.Mapping.Set(rs.Id) == null) { p.Mapping.AddSet(rs.Label, rs.Id); p.Dirty = true; }
            }
            return rules.SetIds();
        }

        /// <summary>Suggests and records every set the rules make (main first), leaving the set being edited as it was;
        /// the number recorded.</summary>
        public static int SuggestAll(Project p, MapRules rules, IList<ClipFacts> clips, bool all = false)
        {
            int n = 0;
            string cur = p.Mapping.Active.Id;
            try
            {
                foreach (var id in EnsureSets(p, rules))
                {
                    p.Mapping.Select(id);
                    n += Record(p, rules, Suggest(rules, clips, p.AllSlots(), id), all);
                }
            }
            finally { p.Mapping.Select(cur); }
            return n;
        }

        /// <summary>Every clip of the project's sources as facts for the rules (companion files aren't sources).</summary>
        public static List<ClipFacts> Facts(Project p, MapRules rules)
        {
            var o = new List<ClipFacts>();
            foreach (var s in p.Mapping.Sources)
            {
                FbxScene sc;
                if (!p.Scenes.TryGetValue(s.Id, out sc)) continue;
                foreach (var c in sc.Clips)
                {
                    var f = ClipFacts.Of(p, s, c, rules);
                    // (v0.5.1) a part's clip (a Stand's own): its own kind in the gallery, never suggested on its own
                    var part = rules == null ? null : rules.PartOf(f.Raw);
                    if (part != null) { f.Kind = "part"; f.KindLabel = part.Label.Length > 0 ? part.Label : part.Id; }
                    o.Add(f);
                }
            }
            return o;
        }

        /// <summary>The rules for a project's clips: the best of the rules folder's files for their names, or null.</summary>
        public static MapRules RulesFor(Project p, string folder = null)
        {
            var names = p.Mapping.Sources.Select(s => s.File != null ? System.IO.Path.GetFileNameWithoutExtension(s.File) : s.Id).ToList();
            return MapRules.For(MapRules.LoadFolder(folder ?? MapRules.DefaultFolder), names);
        }

        /// <summary>Records the suggestions in the mapping (each slot's "auto": the clip(s), confidence and reason, status
        /// "suggested"), leaving the slots' decisions as they are; slots already decided by the user are left alone unless
        /// `all`. The number recorded.</summary>
        public static int Record(Project p, MapRules rules, IEnumerable<Suggestion> sugs, bool all = false)
        {
            int n = 0;
            foreach (var sg in sugs)
            {
                var e = p.Entry(sg.Slot, true);
                if (!all && e.Use != null && (e.Auto == null || e.Auto.Status == AutoPick.Accepted || e.Auto.Status == AutoPick.Changed)) continue;
                e.Auto = new AutoPick
                {
                    Rules = rules.Name, Use = sg.Use, Confidence = sg.Confidence, Level = sg.Level, Why = sg.Why, Status = AutoPick.Suggested,
                    Clips = sg.Pieces.Select(c => new Piece { Source = c.Source, Clip = c.Clip, First = 0, Last = Math.Max(0, c.Frames - 1) }).ToList(),
                    Entry = sg.Entry, Hold = sg.Hold, Notes = sg.Notes ?? "", Inherit = sg.Inherit,
                };
                // (v0.5.2) a slot the set inherits is decided at once: it plays the other set's entry (whatever is decided
                // there), and the build writes that motion once
                if (sg.Inherit != null && (e.Use == null || e.Use == "inherit" || all)) { SetInherit(e, sg.Inherit); e.Auto.Status = AutoPick.Accepted; }
                foreach (var pt in sg.Parts)
                {
                    var c = pt.Clone();
                    if (c.Borrow != null && c.Borrow.Model == null) c.Borrow.Model = p.PartModel(rules, pt.Id);
                    e.Auto.Parts.Add(c);
                }
                n++;
            }
            p.Dirty = true;
            return n;
        }

        /// <summary>Accepts a slot's suggestion: the clip(s) whole, at their own length, the rates from their data; or "keep
        /// the base".</summary>
        public static void Accept(Project p, SlotInfo slot)
        {
            var e = p.Entry(slot, true);
            var a = e.Auto;
            if (a == null) return;
            if (a.Inherit != null) SetInherit(e, a.Inherit);
            else if (a.Use == "base") { e.Use = "base"; e.Pieces.Clear(); e.Rates.Clear(); e.RatesFrom = null; e.Parts.Clear(); }
            else
            {
                Apply(p, e, a, slot);
                if (!string.IsNullOrEmpty(a.Notes) && (e.Notes ?? "").IndexOf(a.Notes, StringComparison.Ordinal) < 0)
                    e.Notes = string.IsNullOrEmpty(e.Notes) ? a.Notes : e.Notes + "\n" + a.Notes;
            }
            a.Status = AutoPick.Accepted;
            p.Dirty = true;
        }

        /// <summary>(v0.5.2) The slot plays another set's entry for it ("the same as Stand off").</summary>
        public static void SetInherit(SlotEntry e, string set)
        {
            e.Use = "inherit";
            e.Inherit = set ?? MoveSet.MainId;
            e.Pieces.Clear();
            e.Rates.Clear();
            e.RatesFrom = null;
            e.Parts.Clear();
            e.Hold = 0;
        }

        /// <summary>A suggestion's clips put in an entry as accepting it does (v0.5.1: the PRM entry's rates, a held pose,
        /// the parts); also the review's preview of a suggestion.</summary>
        public static void Apply(Project p, SlotEntry e, AutoPick a, SlotInfo slot)
        {
            e.Use = "source";
            e.Pieces.Clear();
            foreach (var c in a.Clips) e.Pieces.Add(c.Clone());
            e.Length = "source";
            e.Rates.Clear();
            e.RatesFrom = null;
            e.Parts.Clear();
            foreach (var pt in a.Parts) e.Parts.Add(pt.Clone());
            if (a.Hold.HasValue && e.Pieces.Count > 0)
            {
                e.Pieces.RemoveRange(1, e.Pieces.Count - 1);
                e.Pieces[0].First = e.Pieces[0].Last = a.Hold.Value;
                e.Hold = 0;
                p.SyncHold(e, slot);
            }
            else
            {
                e.Hold = 0;
                p.FillRates(e, a.Entry);
            }
        }

        /// <summary>The user picked another clip for a slot (from the gallery): it replaces the pieces, and the
        /// suggestion is marked "changed".</summary>
        public static void UseClip(Project p, SlotInfo slot, string source, string clip) { UseClip(p, slot, source, clip, null, 0); }

        /// <summary>(v0.5.1) `how`: null (the whole clip once), "hold" (clip frame `frame` held for the slot's length: as
        /// long as its parts, else the Smash 4 move) or "loop" (the clip again and again for that length). A slot with
        /// parts keeps them (or takes its suggestion's): the user picks the character's own side of the move.</summary>
        public static void UseClip(Project p, SlotInfo slot, string source, string clip, string how, int frame)
        {
            var e = p.Entry(slot, true);
            var c = p.Clip(source, clip);
            if (c == null) return;
            if (e.Parts.Count == 0 && e.Auto != null) foreach (var pt in e.Auto.Parts) e.Parts.Add(pt.Clone());
            e.Use = "source";
            e.Pieces.Clear();
            int last = Math.Max(0, c.Frames - 1);
            e.Hold = 0;
            e.Length = "source";
            e.Rates.Clear();
            e.RatesFrom = null;
            if (how == "hold")
            {
                int f = Math.Max(0, Math.Min(last, frame));
                e.Pieces.Add(new Piece { Source = source, Clip = clip, First = f, Last = f });
                p.SyncHold(e, slot);
            }
            else
            {
                e.Pieces.Add(new Piece { Source = source, Clip = clip, First = 0, Last = last });
                p.FillRates(e, null);
                if (how == "loop")
                {
                    int want = p.HeldLength(e, slot), one = Math.Max(1, p.Timing(e, slot.Frames).Total);
                    for (int k = 1; k < 30 && one * (k + 1) <= Math.Max(one, want + one - 1); k++)
                        e.Pieces.Add(new Piece { Source = source, Clip = clip, First = 0, Last = last });
                    e.Rates.Clear();
                    e.RatesFrom = null;
                    p.FillRates(e, null);
                }
            }
            if (e.Auto != null) e.Auto.Status = AutoPick.Changed;
            p.Dirty = true;
        }

        public static void KeepBase(Project p, SlotInfo slot)
        {
            var e = p.Entry(slot, true);
            e.Use = "base";
            e.Pieces.Clear();
            e.Rates.Clear();
            e.RatesFrom = null;
            e.Parts.Clear();
            if (e.Auto != null) e.Auto.Status = e.Auto.Use == "base" ? AutoPick.Accepted : AutoPick.Changed;
            p.Dirty = true;
        }

        public static void Skip(Project p, SlotInfo slot)
        {
            var e = p.Entry(slot, true);
            if (e.Auto != null) e.Auto.Status = AutoPick.Skipped;
            p.Dirty = true;
        }

        /// <summary>Accepts every suggestion still open at or above a level ("high": the high-confidence ones); the number.</summary>
        public static int AcceptAll(Project p, string level)
        {
            int n = 0;
            foreach (var s in p.AllSlots())
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                if (e == null || e.Auto == null || e.Auto.Status != AutoPick.Suggested) continue;
                bool ok = level == "high" ? e.Auto.Level == "high" : level == "medium" ? (e.Auto.Level == "high" || e.Auto.Level == "medium") :
                          level == "keep" ? e.Auto.Level == "keep" : level == "choose" ? e.Auto.Level == "choose" : e.Auto.Level != "choose";
                if (!ok) continue;
                Accept(p, s);
                n++;
            }
            return n;
        }

        /// <summary>A plain-text list of the suggestions (one a line), for the report and the tests.</summary>
        public static string Report(IEnumerable<Suggestion> sugs)
        {
            var sb = new StringBuilder();
            foreach (var s in sugs) sb.AppendLine(s.ToString());
            return sb.ToString();
        }
    }

    /// <summary>A slot's auto-map suggestion as the mapping file keeps it (optional slot key "auto").</summary>
    public class AutoPick
    {
        public const string Suggested = "suggested", Accepted = "accepted", Changed = "changed", Skipped = "skipped";
        public string Rules = "", Use = "source", Level = "", Why = "", Status = Suggested;
        public double Confidence;
        public List<Piece> Clips = new List<Piece>();
        /// <summary>(v0.5.1) The PRM entry the pick named, a held pose's frame, the parts, notes for the slot.</summary>
        public string Entry, Notes = "";
        /// <summary>(v0.5.2) The suggestion is another set's ("the same as Stand off"): that set's id.</summary>
        public string Inherit;
        public int? Hold;
        public List<SlotPart> Parts = new List<SlotPart>();
        public AutoPick Clone()
        {
            var a = (AutoPick)MemberwiseClone();
            a.Clips = Clips.Select(c => c.Clone()).ToList();
            a.Parts = Parts.Select(c => c.Clone()).ToList();
            return a;
        }
    }

    /// <summary>The short readable summary exported next to the mapping for Claude (v0.5.0 "Export mapping for Claude"):
    /// the counts, then every move: from which clip(s) and frames, kept or left, and how the suggestion went.</summary>
    public static class MappingSummary
    {
        public static string Text(Project p, string mappingPath, string version)
        {
            var sb = new StringBuilder();
            var c = p.Counts();
            var m = p.Mapping;
            string name = System.IO.Path.GetFileName(mappingPath ?? "");
            sb.AppendLine("Moveset Mapper " + version + ": " + (string.IsNullOrEmpty(m.Name) ? "(no name)" : m.Name) + " - a summary of " + name + " for Claude");
            sb.AppendLine();
            sb.AppendLine("Base fighter: " + (p.Base == null ? "(none)" : p.Base.Name + "  (" + m.BaseFighter + ")"));
            var dirs = m.Sources.Where(s => s.File != null).Select(s => System.IO.Path.GetDirectoryName(s.File)).Distinct().ToList();
            sb.AppendLine("Your clips: " + m.Sources.Count + " file(s) in " + (dirs.Count == 0 ? "-" : string.Join(", ", dirs)));
            var rules = m.Sets.SelectMany(ms => ms.Slots.Values.SelectMany(f => f.Values)).Where(e => e.Auto != null).Select(e => e.Auto.Rules).Distinct().ToList();
            if (rules.Count > 0) sb.AppendLine("Suggested by the auto-map rules: " + string.Join(", ", rules));
            string cur = m.Active.Id;
            if (m.Sets.Count > 1)
            {
                sb.AppendLine("Move sets: " + m.Sets.Count + " (" + string.Join(", ", m.Sets.Select(x => x.Shown)) + "): each maps every move its own way (the mapping's \"sets\").");
                foreach (var ms in m.Sets)
                {
                    m.Select(ms.Id);
                    var cc = p.Counts();
                    int same = p.Inherited();
                    sb.AppendLine(string.Format("  {0}: {1} from your clips, {2} keep the base fighter's animation, {3}{4} left undecided (of {5}).", ms.Shown, cc[0], cc[1],
                                                same > 0 ? same + " the same as another set's (built once), " : "", cc[2], cc[3]));
                }
                m.Select(cur);
            }
            else sb.AppendLine(string.Format("Moves: {0} from your clips, {1} keep the base fighter's animation, {2} left undecided (of {3}).", c[0], c[1], c[2], c[3]));
            int bones = p.BoneMap.Bones.Values.Count(b => b.Action == "map");
            sb.AppendLine("Bone map: " + bones + " bones mapped (" + System.IO.Path.GetFileName(m.BoneMapPath ?? "") + ").");
            var probs = p.Check();
            if (probs.Count > 0)
            {
                sb.AppendLine();
                sb.AppendLine("Problems to fix first:");
                foreach (var x in probs) sb.AppendLine("  - " + x);
            }
            try
            {
                foreach (var ms in m.Sets)
                {
                    m.Select(ms.Id);
                    SetText(sb, p, m.Sets.Count > 1 ? ms.Shown + ": " : "");
                }
            }
            finally { m.Select(cur); }
            sb.AppendLine();
            sb.AppendLine("Check the file: python3 tools/moveset_mapper.py " + name);
            return sb.ToString();
        }

        /// <summary>One set's moves (the set being edited): from your clips, kept, left.</summary>
        static void SetText(StringBuilder sb, Project p, string pre)
        {
            var m = p.Mapping;
            var src = new List<string>(); var keep = new List<string>(); var left = new List<string>(); var same = new List<string>();
            foreach (var s in p.AllSlots())
            {
                var e = m.Slot(s.Folder, s.Key);
                string friendly = SlotGroups.Friendly(s.Script);
                string head = s.Id + (friendly.Length > 0 ? " (" + friendly + ")" : "");
                string how = e == null || e.Auto == null ? "" : AutoNote(e);
                if (e != null && e.Use == "source")
                {
                    string pieces = string.Join(" + ", e.Pieces.Select(x => x.Source + (x.Clip != null && x.Clip != x.Source && x.Clip != "Take 001" ? ":" + x.Clip : "") +
                                                                      " " + x.First + "-" + x.Last));
                    string extra = (e.Length == "base" ? ", the base's length" : e.Length == "frames" ? ", length " + e.LengthFrames + " frames" : "") + (e.Rates.Count > 0 ? ", " + e.Rates.Count + " rate change(s)" : "") +
                                   (e.Hold > 0 ? ", +" + e.Hold + " held" : "") + (e.RatesFrom != null ? ", as " + e.RatesFrom : "") +
                                   string.Concat(e.Parts.Select(pt => "; with " + PartNote(pt)));
                    src.Add("  " + head + ": " + pieces + extra + how + (string.IsNullOrEmpty(e.Notes) ? "" : "  NOTE: " + e.Notes));
                }
                else if (e != null && e.Use == "base") keep.Add("  " + head + how + (string.IsNullOrEmpty(e.Notes) ? "" : "  NOTE: " + e.Notes));
                else if (e != null && e.Use == "inherit")
                {
                    // (v0.5.2) the same as another set's: what that set plays, once
                    var r = m.Resolve(s.Folder, s.Key);
                    string what = r == null ? "undecided there" : r.Use == "source" ? string.Join(" + ", r.Pieces.Select(x => x.Source + " " + x.First + "-" + x.Last)) :
                                  r.Use == "base" ? "keeps the base's animation" : "undecided there";
                    same.Add("  " + head + ": the same as " + m.InheritLabel(e.Inherit) + " (" + what + ")" + (string.IsNullOrEmpty(e.Notes) ? "" : "  NOTE: " + e.Notes));
                }
                else left.Add("  " + head + how);
            }
            sb.AppendLine();
            sb.AppendLine(pre + "From your clips (" + src.Count + "):");
            foreach (var x in src) sb.AppendLine(x);
            sb.AppendLine();
            sb.AppendLine(pre + "Keep the base fighter's animation (" + keep.Count + "):");
            foreach (var x in keep) sb.AppendLine(x);
            if (same.Count > 0)
            {
                sb.AppendLine();
                sb.AppendLine(pre + "The same as another move set's (" + same.Count + "; built once, with that set's):");
                foreach (var x in same) sb.AppendLine(x);
            }
            sb.AppendLine();
            sb.AppendLine(pre + "Left undecided (" + left.Count + "; they keep the base's animation unless decided):");
            foreach (var x in left) sb.AppendLine(x);
        }

        /// <summary>(v0.5.1) A part in the summary: its clips (frames, the entry its rates come from), or the borrowed
        /// move (its fighter, motion and how many bones are mapped).</summary>
        static string PartNote(SlotPart pt)
        {
            if (pt.Borrow != null)
            {
                var b = pt.Borrow;
                return pt.Label + ": borrowed " + b.Script + " from " + (b.Fighter != null ? "fighter/" + System.IO.Path.GetFileName(b.Fighter.TrimEnd('/', '\\')) + (b.Motion != null ? " (" + b.Motion + ")" : "") : b.Hint + " (the fighter folder not chosen yet)") +
                       ", on " + (b.Model != null ? System.IO.Path.GetFileName(b.Model) : "the part's model") + " through " + b.Bones.Count(kv => kv.Value.Action == "map") + " mapped bones, its hitboxes from its game script";
            }
            return pt.Label + ": " + string.Join(" + ", pt.Pieces.Select(x => x.Source + " " + x.First + "-" + x.Last)) + (pt.RatesFrom != null ? " (as " + pt.RatesFrom + ")" : "");
        }

        static string AutoNote(SlotEntry e)
        {
            var a = e.Auto;
            string who = a.Use == "base" ? "keep the base" : string.Join(" + ", a.Clips.Select(x => x.Source));
            if (a.Inherit != null && a.Status == AutoPick.Accepted && e.Use == "inherit") return "  [the two sets share it (the rules' \"inherit\")]";
            switch (a.Status)
            {
                case AutoPick.Accepted: return string.Format(CultureInfo.InvariantCulture, "  [suggestion accepted, {0} {1:0.00}]", a.Level, a.Confidence);
                case AutoPick.Changed: return string.Format(CultureInfo.InvariantCulture, "  [changed by the user; suggested: {0}, {1} {2:0.00}]", who, a.Level, a.Confidence);
                case AutoPick.Skipped: return "  [skipped by the user; suggested: " + who + "]";
                default:
                    if (a.Level == "choose") return "  [left for the user to choose: " + a.Why + "]";
                    if (a.Use == "base") return "  [no clip matched: " + a.Why + "]";
                    return string.Format(CultureInfo.InvariantCulture, "  [suggested, not yet accepted: {0}, {1} {2:0.00}: {3}]", who, a.Level, a.Confidence, a.Why);
            }
        }
    }
}
