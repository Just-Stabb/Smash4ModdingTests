using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace MovesetMapper.Core
{
    /// <summary>A bone for matching: its name, parent (index, -1 for none), depth and rest position (Y up).</summary>
    public class BoneInfo
    {
        public string Name;
        public int Parent = -1;
        public int Depth;
        public Vec3 Pos;
    }

    /// <summary>Suggests the bone map: source bones -> the base's (Smash 4) bones, first by name (the common naming
    /// patterns: hips / pelvis, spine, chest, neck, head, L / R / Left / _l / .L, clavicle / shoulder, upperarm, forearm,
    /// hand, fingers, thigh / upleg, calf / shin, foot, toe; Smash's own names: HipN, WaistN, BustN, LShoulderN (the
    /// clavicle), LShoulderJ (the upper arm), LArmJ (the forearm), LHandN, LLegJ, LKneeJ, LFootJ, LToeN ...), then by
    /// position (both skeletons scaled to their height, the left / right and front / back sides lined up from the
    /// name matches). The rest: "drop" for end / IK / control / helper bones, "extra" for the others.</summary>
    public static class BoneMatcher
    {
        public class Parsed
        {
            public char Side;                // 'L', 'R' or '\0'
            public string Part;              // root, hips, spine, chest, neck, head, clavicle, upperarm, forearm, hand,
                                             // thumb, index, middle, ring, pinky, thigh, calf, foot, toe, leg, jaw, eye
            public int? Index;
            public bool Explicit;            // thigh / upperarm named as such (not a bare "leg" / "arm")
            public bool Drop;                // an end, IK, control or helper bone
            public bool Twist;
            public List<string> Tokens = new List<string>();
            public override string ToString() { return (Side == '\0' ? "" : Side + ":") + (Part ?? "-") + (Index.HasValue ? "#" + Index : "") + (Drop ? " drop" : ""); }
        }

        static readonly Regex Split = new Regex(@"[\s_\.\-]+|(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])");

        /// <summary>A name's words, lower case: "mixamorig:LeftForeArm" -> left, fore, arm; "upperarm_l" -> upperarm, l.</summary>
        public static List<string> Tokens(string name)
        {
            string n = name ?? "";
            int c = Math.Max(n.LastIndexOf(':'), n.LastIndexOf('|'));
            if (c >= 0 && c < n.Length - 1) n = n.Substring(c + 1);
            var t = Split.Split(n).Where(x => x.Length > 0).Select(x => x.ToLowerInvariant()).ToList();
            // Biped's "Bip01" / "Bip001" prefix
            for (int i = 0; i < t.Count; i++)
                if (t[i] == "bip" || t[i] == "biped")
                {
                    t.RemoveAt(i);
                    if (i < t.Count && Regex.IsMatch(t[i], @"^\d+$")) t.RemoveAt(i);
                    i--;
                }
            return t;
        }

        static readonly string[] DropWords = { "end", "nub", "ik", "pole", "target", "ctrl", "control", "helper", "mch", "org", "dummy", "null", "locator", "effector" };
        static readonly string[] TwistWords = { "twist", "roll" };

        public static Parsed ParseSource(string name)
        {
            var p = new Parsed();
            var toks = Tokens(name);
            p.Tokens = toks;
            string raw = name ?? "";
            if (raw.Contains("左")) p.Side = 'L';
            if (raw.Contains("右")) p.Side = 'R';
            var words = new List<string>();
            for (int i = 0; i < toks.Count; i++)
            {
                string w = toks[i];
                if (w == "l" || w == "left" || w == "lft") { p.Side = 'L'; continue; }
                if (w == "r" || w == "right" || w == "rgt" || w == "rt") { p.Side = 'R'; continue; }
                if (Regex.IsMatch(w, @"^\d+$"))
                {
                    if (!p.Index.HasValue) p.Index = int.Parse(w.Length > 6 ? w.Substring(0, 6) : w);
                    continue;
                }
                if (w.Length == 1 && "abcd".Contains(w) && i == toks.Count - 1 && i > 0) { p.Index = "abcd".IndexOf(w) + 1; continue; }
                if (DropWords.Contains(w)) { p.Drop = true; continue; }
                if (TwistWords.Contains(w)) { p.Twist = true; continue; }
                // "lshoulder" / "rhand": a side letter glued to a known word
                // (not "lowerarm" / "loarm" / "lowerleg": the rest must name the same part as the whole word)
                if (w.Length > 3 && (w[0] == 'l' || w[0] == 'r') && Part(w.Substring(1), false) != null && Part(w.Substring(1), false) == Part(w, false))
                {
                    p.Side = char.ToUpperInvariant(w[0]);
                    w = w.Substring(1);
                }
                words.Add(w);
            }
            string j = string.Join("", words);
            p.Part = Part(j, p.Side != '\0');
            p.Explicit = p.Part == "thigh" && Regex.IsMatch(j, "thigh|upleg|upperleg|femur") || p.Part == "upperarm" && Regex.IsMatch(j, "upperarm|uparm|humerus");
            if (p.Part == "finger")
            {
                // Biped: Finger0 = thumb, Finger1 index ... Finger4 pinky; Finger01 = finger 0, joint 1
                int d = p.Index ?? 1;
                int f = d >= 10 ? d / 10 : d, k = d >= 10 ? d % 10 + 1 : 1;
                p.Part = new[] { "thumb", "index", "middle", "ring", "pinky" }[Math.Min(Math.Max(f, 0), 4)];
                p.Index = k;
            }
            return p;
        }

        /// <summary>The body part a name's joined words name (null: none).</summary>
        static string Part(string j, bool sided)
        {
            if (j.Length == 0) return null;
            if (j.Contains("thumb")) return "thumb";
            if (j.Contains("index")) return "index";
            if (j.Contains("middle")) return "middle";
            if (j.Contains("ring")) return "ring";
            if (j.Contains("pinky") || j.Contains("little") || j.Contains("pinkie")) return "pinky";
            if (Regex.IsMatch(j, "^finger$|^fingers$")) return "finger";
            if (j.Contains("toe") || j == "ball") return "toe";
            if (j.Contains("foot") || j.Contains("ankle")) return "foot";
            if (Regex.IsMatch(j, "calf|shin|knee|lowerleg|loleg|crus")) return "calf";
            if (Regex.IsMatch(j, "thigh|upleg|upperleg|femur")) return "thigh";
            if (j.Contains("hip") && sided) return "thigh";
            if (j.Contains("leg")) return "leg";
            if (Regex.IsMatch(j, "hand|wrist|palm")) return "hand";
            if (Regex.IsMatch(j, "forearm|lowerarm|loarm|elbow")) return "forearm";
            if (Regex.IsMatch(j, "upperarm|uparm|humerus")) return "upperarm";
            if (j.Contains("arm")) return "upperarm";
            if (Regex.IsMatch(j, "clavicle|collar|shoulder|scapula")) return "clavicle";
            if (j.Contains("jaw")) return "jaw";
            if (j.Contains("eye") && !j.Contains("brow") && !j.Contains("lid")) return "eye";
            if (j.Contains("head")) return "head";
            if (j.Contains("neck")) return "neck";
            if (Regex.IsMatch(j, "chest|bust|thorax")) return "chest";
            if (Regex.IsMatch(j, "spine|abdomen|torso|waist|belly")) return "spine";
            if (Regex.IsMatch(j, "pelvis|hips|^hip$|^cog$|center|centre")) return "hips";
            if (Regex.IsMatch(j, "^root$|^reference$|^master$|^trans$|^transn$|^world$")) return "root";
            return null;
        }

        static readonly Dictionary<string, string> Smash = new Dictionary<string, string>
        {
            {"TransN", "root"}, {"HipN", "hips"}, {"WaistN", "spine"}, {"BustN", "chest"}, {"NeckN", "neck"}, {"HeadN", "head"},
            {"ShoulderN", "clavicle"}, {"ClavicleN", "clavicle"}, {"ShoulderJ", "upperarm"}, {"ArmJ", "forearm"}, {"HandN", "hand"},
            {"LegJ", "thigh"}, {"KneeJ", "calf"}, {"FootJ", "foot"}, {"ToeN", "toe"}, {"EyeN", "eye"}, {"JawN", "jaw"}, {"FaceJawN", "jaw"},
        };
        static readonly HashSet<string> SmashNone = new HashSet<string> { "RotN", "ThrowN", "HaveN", "HatN", "FaceN", "FingerBaseN", "TopN", "CameraN" };

        /// <summary>A base (Smash 4) bone name: Smash's own naming first, else the general rules.</summary>
        public static Parsed ParseBase(string name)
        {
            var p = new Parsed { Tokens = Tokens(name) };
            string n = name ?? "";
            string rest = n;
            if (n.Length > 2 && (n[0] == 'L' || n[0] == 'R') && char.IsUpper(n[1]))
            {
                p.Side = n[0];
                rest = n.Substring(1);
            }
            string part;
            if (Smash.TryGetValue(rest, out part))
            {
                p.Part = part;
                p.Explicit = true;
                if (rest == "WaistN") p.Index = 1;
                return p;
            }
            var m = Regex.Match(rest, @"^(Thumb|Index|Middle|Ring|Pinky)(\d)N$");
            if (m.Success)
            {
                p.Part = m.Groups[1].Value.ToLowerInvariant();
                p.Index = int.Parse(m.Groups[2].Value);
                return p;
            }
            // helper bones: HLP_ / S_ (swing) and H_ (v0.5.0: e.g. H_WristL, H_ElbowL, which ranked before the real joints)
            if (SmashNone.Contains(rest) || n.StartsWith("HLP_") || n.StartsWith("S_") || n.StartsWith("H_") || Regex.IsMatch(rest, @"^(Middle|Ring|Pinky|Index|Thumb)N$"))
                return p;
            var g = ParseSource(n);
            g.Drop = false;
            return g;
        }

        /// <summary>Each named part's bones ranked 1, 2, ... within their (side, part): by depth, then a joint with
        /// children before an end bone (v0.5.0: a helper "l elbow" beside the real "l forearm"), then their number, then name.</summary>
        static Dictionary<string, int> Ranks(IList<BoneInfo> bones, Parsed[] parsed)
        {
            var rank = new Dictionary<string, int>();
            var parents = new HashSet<int>(bones.Select(b => b.Parent).Where(x => x >= 0));
            var groups = Enumerable.Range(0, bones.Count).Where(i => parsed[i].Part != null && !parsed[i].Drop)
                .GroupBy(i => parsed[i].Side + parsed[i].Part);
            foreach (var g in groups)
            {
                int r = 1;
                foreach (var i in g.OrderBy(i => bones[i].Depth).ThenBy(i => parents.Contains(i) ? 0 : 1).ThenBy(i => parsed[i].Index ?? int.MaxValue).ThenBy(i => bones[i].Name, StringComparer.Ordinal))
                    rank[bones[i].Name] = r++;
            }
            return rank;
        }

        static string Key(Parsed p, int rank) { return p.Side + ":" + p.Part + ":" + rank; }

        /// <summary>The suggested entry of every source bone. keep: decisions to keep (the user's), their target bones
        /// left out of the matching.</summary>
        public static Dictionary<string, BoneEntry> Suggest(IList<BoneInfo> src, IList<BoneInfo> dst, IDictionary<string, BoneEntry> keep = null)
        {
            var result = new Dictionary<string, BoneEntry>(StringComparer.Ordinal);
            var ps = src.Select(b => ParseSource(b.Name)).ToArray();
            var pd = dst.Select(b => ParseBase(b.Name)).ToArray();
            var taken = new HashSet<string>(StringComparer.Ordinal);
            if (keep != null)
                foreach (var kv in keep)
                    if (src.Any(b => b.Name == kv.Key))
                    {
                        result[kv.Key] = kv.Value.Clone();
                        if (kv.Value.Action == "map" && kv.Value.To != null) taken.Add(kv.Value.To);
                    }

            // the legs: a bare "leg" is the calf when the same side has a thigh / upleg, else the thigh
            foreach (var side in new[] { 'L', 'R', '\0' })
            {
                bool thigh = Enumerable.Range(0, src.Count).Any(i => ps[i].Side == side && ps[i].Part == "thigh");
                for (int i = 0; i < src.Count; i++)
                    if (ps[i].Side == side && ps[i].Part == "leg") ps[i].Part = thigh ? "calf" : "thigh";
            }
            // the spine: with no chest bone, the top spine bone is the chest (BustN), the lowest the waist (WaistN)
            if (!ps.Any(p => p.Part == "chest" && !p.Drop))
            {
                var spines = Enumerable.Range(0, src.Count).Where(i => ps[i].Part == "spine" && !ps[i].Drop)
                    .OrderBy(i => src[i].Depth).ThenBy(i => ps[i].Index ?? 0).ToList();
                if (spines.Count >= 2)
                {
                    int top = spines.Last();
                    ps[top].Part = "chest";
                    ps[top].Index = null;
                }
            }
            var rs = Ranks(src, ps);
            var rd = Ranks(dst, pd);
            var byKey = new Dictionary<string, int>();
            for (int i = 0; i < dst.Count; i++)
            {
                int r;
                if (pd[i].Part != null && rd.TryGetValue(dst[i].Name, out r) && !byKey.ContainsKey(Key(pd[i], r))) byKey[Key(pd[i], r)] = i;
            }
            // by name
            for (int i = 0; i < src.Count; i++)
            {
                if (result.ContainsKey(src[i].Name) || ps[i].Part == null || ps[i].Drop) continue;
                int r, j;
                if (!rs.TryGetValue(src[i].Name, out r) || !byKey.TryGetValue(Key(ps[i], r), out j)) continue;
                if (taken.Contains(dst[j].Name)) continue;
                result[src[i].Name] = new BoneEntry { Action = "map", To = dst[j].Name, By = "name", Score = 1 };
                taken.Add(dst[j].Name);
            }
            // by position: the flips that bring the source's left / front to the base's (from the bones matched by name)
            var ns = Normalised(src, i => !ps[i].Drop);
            var nd = Normalised(dst, i => true);
            var pairs = src.Select((b, i) => i).Where(i => result.ContainsKey(src[i].Name) && result[src[i].Name].Action == "map")
                .Select(i => new { s = i, d = dst.ToList().FindIndex(b => b.Name == result[src[i].Name].To) }).Where(x => x.d >= 0).ToList();
            double sx = pairs.Sum(x => ns[x.s].X * nd[x.d].X), sz = pairs.Sum(x => ns[x.s].Z * nd[x.d].Z);
            double fx = sx < 0 ? -1 : 1, fz = sz < 0 ? -1 : 1;
            // the anchor: with no hips matched by name, the lowest bone that branches three ways (spine and two legs) is the hips
            int hip = Enumerable.Range(0, dst.Count).FirstOrDefault(j => dst[j].Name == "HipN");
            if (dst.Count > 0 && dst[hip].Name == "HipN" && !taken.Contains("HipN"))
            {
                var branch = Enumerable.Range(0, src.Count)
                    .Where(i => !result.ContainsKey(src[i].Name) && !ps[i].Drop && Enumerable.Range(0, src.Count).Count(k => src[k].Parent == i && !ps[k].Drop) >= 3)
                    .OrderBy(i => src[i].Depth).ThenBy(i => i).ToList();
                if (branch.Count > 0)
                {
                    result[src[branch[0]].Name] = new BoneEntry { Action = "map", To = "HipN", By = "position", Score = 0.5 };
                    taken.Add("HipN");
                }
            }
            // by place in the hierarchy: a bone under a mapped bone takes the free base bone under that bone's target that lies
            // the same way from it (a weapon / prop bone under the hand -> HaveN), parents first so chains follow
            foreach (int i in Enumerable.Range(0, src.Count).OrderBy(i => src[i].Depth).ThenBy(i => i))
            {
                if (result.ContainsKey(src[i].Name) || ps[i].Drop) continue;
                int a = src[i].Parent, steps = 1;
                BoneEntry ea = null;
                while (a >= 0 && !(result.TryGetValue(src[a].Name, out ea) && ea.Action == "map")) { a = src[a].Parent; steps++; }
                if (a < 0) continue;
                int ta = -1;
                for (int j = 0; j < dst.Count; j++) if (dst[j].Name == ea.To) ta = j;
                if (ta < 0) continue;
                var ds = src[i].Pos - src[a].Pos;
                ds = new Vec3(ds.X * fx, ds.Y, ds.Z * fz);
                if (ds.Length < 1e-9) continue;
                int best = -1;
                double bestScore = 0.7;
                for (int j = 0; j < dst.Count; j++)
                {
                    if (j == ta || taken.Contains(dst[j].Name)) continue;
                    string dn = dst[j].Name;
                    if (dn == "TransN" || dn == "RotN" || dn == "ThrowN") continue;
                    if (ps[i].Side != '\0' && pd[j].Side != '\0' && ps[i].Side != pd[j].Side) continue;
                    int below = 0, k = j;
                    while (k >= 0 && k != ta) { k = dst[k].Parent; below++; }
                    if (k != ta) continue;
                    var dd = dst[j].Pos - dst[ta].Pos;
                    if (dd.Length < 1e-9) continue;
                    double cos = (ds.X * dd.X + ds.Y * dd.Y + ds.Z * dd.Z) / (ds.Length * dd.Length);
                    double score = cos - 0.1 * Math.Abs(below - steps);
                    if (score > bestScore) { bestScore = score; best = j; }
                }
                if (best < 0) continue;
                result[src[i].Name] = new BoneEntry { Action = "map", To = dst[best].Name, By = "position", Score = Math.Round(bestScore, 3) };
                taken.Add(dst[best].Name);
            }
            // by place alone (what has no matched bone above it), close in a skeleton scaled to the same height
            const double Reach = 0.05;
            var cand = new List<Tuple<double, int, int>>();
            for (int i = 0; i < src.Count; i++)
            {
                if (result.ContainsKey(src[i].Name) || ps[i].Drop) continue;
                var a = new Vec3(ns[i].X * fx, ns[i].Y, ns[i].Z * fz);
                for (int j = 0; j < dst.Count; j++)
                {
                    if (taken.Contains(dst[j].Name)) continue;
                    string dn = dst[j].Name;
                    if (dn == "TransN" || dn == "RotN" || dn == "ThrowN") continue;
                    if (ps[i].Side != '\0' && pd[j].Side != '\0' && ps[i].Side != pd[j].Side) continue;
                    double d = (a - nd[j]).Length;
                    if (d <= Reach) cand.Add(Tuple.Create(d, i, j));
                }
            }
            foreach (var c in cand.OrderBy(c => c.Item1).ThenBy(c => c.Item2).ThenBy(c => c.Item3))
            {
                if (result.ContainsKey(src[c.Item2].Name) || taken.Contains(dst[c.Item3].Name)) continue;
                result[src[c.Item2].Name] = new BoneEntry { Action = "map", To = dst[c.Item3].Name, By = "position", Score = Math.Round(1 - c.Item1 / Reach, 3) };
                taken.Add(dst[c.Item3].Name);
            }
            // the rest
            for (int i = 0; i < src.Count; i++)
                if (!result.ContainsKey(src[i].Name))
                    result[src[i].Name] = new BoneEntry { Action = ps[i].Drop ? "drop" : "extra", By = "auto" };
            return result;
        }

        /// <summary>Positions scaled to the skeleton's height (feet at 0), centred on its middle in X and Z.</summary>
        static Vec3[] Normalised(IList<BoneInfo> bones, Func<int, bool> use)
        {
            var idx = Enumerable.Range(0, bones.Count).Where(use).ToList();
            if (idx.Count == 0) idx = Enumerable.Range(0, bones.Count).ToList();
            double minY = idx.Min(i => bones[i].Pos.Y), maxY = idx.Max(i => bones[i].Pos.Y);
            double minX = idx.Min(i => bones[i].Pos.X), maxX = idx.Max(i => bones[i].Pos.X);
            double minZ = idx.Min(i => bones[i].Pos.Z), maxZ = idx.Max(i => bones[i].Pos.Z);
            double h = maxY - minY;
            if (h < 1e-9) h = Math.Max(Math.Max(maxX - minX, maxZ - minZ), 1e-9);
            var o = new Vec3((minX + maxX) / 2, minY, (minZ + maxZ) / 2);
            return bones.Select(b => (b.Pos - o) * (1 / h)).ToArray();
        }
    }
}
