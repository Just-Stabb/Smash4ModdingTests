using System;
using System.Collections.Generic;
using System.Linq;

namespace MovesetMapper.Core
{
    /// <summary>A motion rate change: from joined source frame From on, the source plays Rate times as fast (2: twice as
    /// fast). Origin: where an auto-filled row came from (a short label of the data, e.g. the sidecar's file), or null for
    /// the user's own row.</summary>
    public class RateRow
    {
        public int From;
        public double Rate = 1;
        public string Origin;
        public RateRow Clone() { return (RateRow)MemberwiseClone(); }
    }

    /// <summary>Where a game frame of a slot lands in its source clips.</summary>
    public struct TimingSample
    {
        public int Piece;            // the piece (index in the slot's pieces), -1: none
        public double ClipFrame;     // the frame of that piece's clip it samples (fractional: interpolated between keys)
        public double Joined;        // the same in joined source frames (the rates' "from" numbering)
        public double Rate;          // the rate in effect there (before the length's scale)
        public bool Held;            // a "hold the last frame" frame
    }

    /// <summary>A slot's timing in Smash game frames (60 a second) from its pieces, their clips' frame rates, the rate
    /// rows, the length mode and the hold. docs/moveset-mapper.md "Timing":
    ///   joined source frames: the pieces end to end, numbered from the first piece's `first` (J0) on, so with one piece
    ///   they are the clip's own frame numbers; joined frame j (0-based: J0 + j) lasts
    ///     d_j = 60 / (fps_j x r_j) game frames
    ///   (fps_j: its clip's frame rate; r_j: the rate of the last row with from &lt;= J0 + j, 1 before the first row);
    ///   D = sum of d_j; the source's own length G = ceil(D) (D within 1e-9 of a whole number counts as it);
    ///   the length L = G ("source"), the base motion's frames ("base") or N ("frames"); s = D / L (1 for "source");
    ///   game frame g &lt; L samples time t = g x s: the joined frame j with T_j &lt;= t &lt; T_j + d_j (T_j = d_0 + ... + d_(j-1)),
    ///   at (t - T_j) / d_j past it (0 on a piece's last frame: nothing after it to blend toward);
    ///   game frames L .. L + hold - 1 show the last frame. So a fixed length keeps the rates' shape and scales every rate
    ///   by one factor, D / L.</summary>
    public class SlotTiming
    {
        public List<Piece> Pieces = new List<Piece>();
        public int[] Offset = new int[0];        // each piece's first joined frame (0-based)
        public double[] Fps = new double[0];     // each piece's clip frame rate
        public int J0, N;                        // the joined frames: J0 .. J0 + N - 1
        public double[] Dur = new double[0], Start = new double[0], Rate = new double[0];
        public double D;                         // the joined frames' game time with the rates (game frames)
        public int Natural;                      // ceil(D): the source's own length in game frames
        public int Length;                       // before the hold
        public int Hold;
        public double Scale = 1;                 // game frame -> time (D / Length for a fixed length)
        public int Total { get { return Length + Hold; } }

        public const double GameFps = 60;

        public static int Ceil(double d) { double r = Math.Round(d); return Math.Abs(d - r) < 1e-9 ? (int)r : (int)Math.Ceiling(d); }

        /// <summary>fps: a piece's clip frame rate (unknown clips: 60).</summary>
        public static SlotTiming Of(SlotEntry e, int? baseFrames, Func<Piece, double> fps)
        {
            var t = new SlotTiming { Hold = Math.Max(0, e.Hold) };
            t.Pieces = e.Pieces.Where(p => p.Count > 0).ToList();
            int k = t.Pieces.Count;
            t.Offset = new int[k];
            t.Fps = new double[k];
            for (int i = 0; i < k; i++)
            {
                t.Offset[i] = t.N;
                t.N += t.Pieces[i].Count;
                double f = fps == null ? 0 : fps(t.Pieces[i]);
                t.Fps[i] = f > 0 ? f : GameFps;
            }
            t.J0 = k > 0 ? t.Pieces[0].First : 0;
            t.Dur = new double[t.N];
            t.Start = new double[t.N];
            t.Rate = new double[t.N];
            var rows = e.Rates.Where(r => r.Rate > 0).OrderBy(r => r.From).ToList();
            int pi = 0;
            for (int j = 0; j < t.N; j++)
            {
                while (pi + 1 < k && j >= t.Offset[pi + 1]) pi++;
                double r = 1;
                foreach (var row in rows) if (row.From <= t.J0 + j) r = row.Rate; else break;
                t.Rate[j] = r;
                t.Dur[j] = GameFps / (t.Fps[pi] * r);
                t.Start[j] = t.D;
                t.D += t.Dur[j];
            }
            t.Natural = t.N == 0 ? 0 : Math.Max(1, Ceil(t.D));
            t.Length = e.Length == "base" ? (baseFrames ?? 0) : e.Length == "frames" ? e.LengthFrames : t.Natural;
            t.Length = Math.Max(0, t.Length);
            t.Scale = e.Length == "source" || t.Length <= 0 ? 1 : t.D / t.Length;
            return t;
        }

        int PieceOf(int j)
        {
            int pi = 0;
            while (pi + 1 < Offset.Length && j >= Offset[pi + 1]) pi++;
            return pi;
        }

        /// <summary>The source frame game frame g shows.</summary>
        public TimingSample At(int g)
        {
            var s = new TimingSample { Piece = -1, Rate = 1 };
            if (N == 0) return s;
            int j;
            double frac;
            if (g >= Length || Length <= 0) { j = N - 1; frac = 0; s.Held = g >= Length; }
            else
            {
                double t = Math.Max(0, g) * Scale;
                int lo = 0, hi = N - 1;
                while (lo < hi) { int m = (lo + hi + 1) / 2; if (Start[m] <= t + 1e-9) lo = m; else hi = m - 1; }
                j = lo;
                frac = Math.Max(0, Math.Min(1, (t - Start[j]) / Dur[j]));
                if (frac > 1 - 1e-9) frac = 0;
            }
            int pi = PieceOf(j);
            if (j == Offset[pi] + Pieces[pi].Count - 1) frac = 0;
            s.Piece = pi;
            s.ClipFrame = Pieces[pi].First + (j - Offset[pi]) + frac;
            s.Joined = J0 + j + frac;
            s.Rate = Rate[j];
            return s;
        }

        /// <summary>The first game frame that shows joined frame `joined` or later (Length - 1 past the end).</summary>
        public int GameFrameOf(double joined)
        {
            if (N == 0 || Length <= 0) return 0;
            double j = Math.Max(0, Math.Min(N - 1, joined - J0));
            int ji = (int)Math.Floor(j);
            double t = Start[ji] + (j - ji) * Dur[ji];
            int g = Ceil(t / Scale - 1e-9);
            return Math.Max(0, Math.Min(Length - 1, g));
        }

        /// <summary>A piece's clip frame -> joined frame.</summary>
        public double JoinedOf(int piece, double clipFrame) { return J0 + Offset[piece] + (clipFrame - Pieces[piece].First); }

        /// <summary>A joined frame -> (piece, clip frame); piece -1 outside.</summary>
        public int PieceAt(double joined, out double clipFrame)
        {
            clipFrame = 0;
            double j = joined - J0;
            if (N == 0 || j < 0 || j > N) return -1;
            int pi = PieceOf(Math.Min(N - 1, (int)Math.Floor(j)));
            clipFrame = Pieces[pi].First + (j - Offset[pi]);
            return pi;
        }
    }

    /// <summary>Play: the game frame shown is worked out from the time alone, as the frame play started (or was moved) at
    /// plus the game frames due since (60 a second x the speed), wrapped into the slot's game frames (0 .. Total - 1: the
    /// trimmed pieces with their rates, then the hold) with "loop". Nothing kept from one tick to the next but that start,
    /// so a tick that comes late (a slow frame, a coarse timer) skips frames instead of slowing the motion down, and no
    /// state the page changes while showing a frame can hold play back: every loop wraps to game frame 0 and runs on.</summary>
    public class PlayClock
    {
        int start;
        double t0, speed = 1;
        public int Total = 1;
        public bool Loop = true;
        /// <summary>True once play without "loop" reached the last game frame.</summary>
        public bool Ended { get; private set; }
        /// <summary>How many times play wrapped to game frame 0 since the start.</summary>
        public long Loops { get; private set; }
        public int StartFrame { get { return start; } }
        public double Speed { get { return speed; } }

        /// <summary>(Re)starts the clock: game frame `frame` is the one shown at time `now` (seconds), at `speed`.</summary>
        public void Restart(int frame, double now, double speed)
        {
            start = Math.Max(0, frame);
            t0 = now;
            this.speed = speed > 0 ? speed : 1;
            Ended = false;
            Loops = 0;
        }

        /// <summary>The game frames due at `now` since the start (never negative).</summary>
        public long Due(double now) { return Math.Max(0L, (long)Math.Floor((now - t0) * SlotTiming.GameFps * speed + 1e-9)); }

        /// <summary>The game frame to show at `now`.</summary>
        public int FrameAt(double now)
        {
            bool ended;
            long loops;
            int f = Wrap(start + Due(now), Total, Loop, out ended, out loops);
            Ended = ended;
            Loops = loops;
            return f;
        }

        /// <summary>Game frame g (any count on from 0) in a slot of `total` game frames: with loop, g mod total (and how
        /// many wraps), else the last frame once past it (ended).</summary>
        public static int Wrap(long g, int total, bool loop, out bool ended, out long loops)
        {
            ended = false;
            loops = 0;
            if (total <= 1) { ended = !loop && g > 0; return 0; }
            if (g < 0) return 0;
            if (g <= total - 1) return (int)g;
            if (!loop) { ended = true; return total - 1; }
            loops = g / total;
            return (int)(g % total);
        }
    }

    /// <summary>One set of rate rows (and hit frames) a converter wrote in a clip's sidecar ANIM.json "rate_sets": the
    /// move (entry) that plays the clip, where it was read (source), rows in the clip's own frames.</summary>
    public class RateSet
    {
        public string Entry = "", Source = "";
        public readonly List<RateRow> Rows = new List<RateRow>();
        public readonly List<double[]> Hits = new List<double[]>();      // [first, last] clip frames (last = first: one frame; "End": +inf)
        public readonly List<HitboxData> Hitboxes = new List<HitboxData>();
        public readonly List<Tuple<double, string>> Cancels = new List<Tuple<double, string>>();   // (clip frame, op)
        /// <summary>A short label of the data's origin for the list: the source's file name (before '@').</summary>
        public string Label
        {
            get
            {
                string s = (Source ?? "").Trim();
                int at = s.IndexOf('@');
                if (at > 0) s = s.Substring(0, at);
                int sp = s.IndexOf(' ');
                if (sp > 0) s = s.Substring(0, sp);
                s = s.Replace('\\', '/');
                if (s.Contains("/")) s = s.Substring(s.LastIndexOf('/') + 1);
                return s.Length > 0 ? s : Entry.Length > 0 ? Entry : "data";
            }
        }
        public override string ToString() { return Entry + (Source.Length > 0 ? " (" + Source + ")" : ""); }

        /// <summary>The sets in a sidecar's parsed JSON ("rate_sets"); unreadable entries are skipped.</summary>
        public static List<RateSet> Read(Dictionary<string, object> side)
        {
            var o = new List<RateSet>();
            foreach (var so in (Json.List(Json.Get(side, "rate_sets")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
            {
                var s = new RateSet { Entry = Json.GetString(so, "entry") ?? "", Source = Json.GetString(so, "source") ?? "" };
                foreach (var ro in (Json.List(Json.Get(so, "rates")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                {
                    var f = Json.GetNumber(ro, "from");
                    var r = Json.GetNumber(ro, "rate");
                    if (f.HasValue && r.HasValue && r.Value > 0) s.Rows.Add(new RateRow { From = (int)Math.Round(f.Value), Rate = r.Value });
                }
                s.Rows.Sort((a, b) => a.From.CompareTo(b.From));
                foreach (var h in Json.List(Json.Get(so, "hits")) ?? new List<object>())
                {
                    var hit = HitOf(h);
                    if (hit != null) s.Hits.Add(hit);
                }
                foreach (var co in (Json.List(Json.Get(so, "cancels")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                {
                    var f = Frame(Json.Get(co, "frame"));
                    if (f.HasValue) s.Cancels.Add(Tuple.Create(f.Value, Json.GetString(co, "op") ?? ""));
                }
                foreach (var ho in (Json.List(Json.Get(so, "hitboxes")) ?? new List<object>()).Select(Json.Obj).Where(x => x != null))
                {
                    var hb = HitboxData.Read(ho);
                    if (hb != null) s.Hitboxes.Add(hb);
                }
                o.Add(s);
            }
            return o;
        }

        /// <summary>A hit as a frame range: a number, [first, last], or an object with frame / first / start / from and
        /// last / end / to.</summary>
        static double[] HitOf(object h)
        {
            Func<object, double?> num = Frame;
            var n = num(h);
            if (n.HasValue) return new[] { n.Value, n.Value };
            var l = Json.List(h);
            if (l != null && l.Count > 0 && num(l[0]).HasValue) return new[] { num(l[0]).Value, l.Count > 1 && num(l[1]).HasValue ? num(l[1]).Value : num(l[0]).Value };
            var d = Json.Obj(h);
            if (d == null) return null;
            double? a = null, b = null;
            foreach (var k in new[] { "frame", "first", "start", "from" }) if (!a.HasValue) a = Frame(Json.Get(d, k));
            foreach (var k in new[] { "last", "end", "to" }) if (!b.HasValue) b = Frame(Json.Get(d, k));
            if (!b.HasValue && (d.ContainsKey("to") || d.ContainsKey("end") || d.ContainsKey("last"))) b = double.PositiveInfinity;   // not turned off: to the end
            if (!a.HasValue) return null;
            return new[] { a.Value, Math.Max(a.Value, b ?? a.Value) };
        }

        /// <summary>A frame as the data writes it: a number, "Start" (0) or "End" (+inf: the clip's end); else null.</summary>
        public static double? Frame(object x)
        {
            if (x is double) return (double)x;
            if (x is long) return (long)x;
            if (x is int) return (int)x;
            var t = x as string;
            if (t != null && t.Equals("Start", StringComparison.OrdinalIgnoreCase)) return 0;
            if (t != null && t.Equals("End", StringComparison.OrdinalIgnoreCase)) return double.PositiveInfinity;
            return null;
        }

        /// <summary>The rows for a piece trimmed to first..last of the clip, moved into the joined numbering (the piece's
        /// first frame at joinedStart): rows before `first` dropped but the one in effect at `first`, which starts there;
        /// rows after `last` dropped.</summary>
        public List<RateRow> RowsFor(int first, int last, int joinedStart)
        {
            var o = new List<RateRow>();
            var before = Rows.LastOrDefault(r => r.From <= first);
            if (before != null) o.Add(new RateRow { From = joinedStart, Rate = before.Rate, Origin = Label });
            foreach (var r in Rows.Where(r => r.From > first && r.From <= last))
                o.Add(new RateRow { From = joinedStart + (r.From - first), Rate = r.Rate, Origin = Label });
            return o;
        }
    }

    /// <summary>A hitbox a converter read for a rate set ("hitboxes", docs/xfbin-conversion.md "Rate sets and hitboxes"):
    /// live from clip frame On through frame Off, both included (Start = 0, End = the clip's end; whether Off itself is live is one of
    /// the data's own "unsure" notes), following a bone's position. Offset / End / HalfSize are in centimetres, in the
    /// space Space names: "character" (the default, as tools/asbr_prm.py writes it: the FBX scene's axes at rest, +X the
    /// character's left, +Y up, +Z forward, turned as the skeleton's root bone turns from its rest) or "bone" (the bone's
    /// own axes).</summary>
    public class HitboxData
    {
        public int Id, Group;
        public double On, Off = double.PositiveInfinity;
        public string Bone = "", Shape = "sphere", Space = "character", Damage;
        public readonly List<string> Unsure = new List<string>();
        public Vec3 Offset;
        public Vec3? End, HalfSize;
        public double Radius;

        /// <summary>Live at a clip frame: from On, through the whole of frame Off (a game frame between keys, 11.33, is in
        /// frame 11).</summary>
        public bool LiveAt(double clipFrame) { return clipFrame >= On - 1e-9 && Math.Floor(clipFrame + 1e-9) <= Off + 1e-9; }

        static Vec3? V(object o)
        {
            var l = Json.List(o);
            if (l == null || l.Count < 3) return null;
            var n = l.Select(RateSet.Frame).ToList();
            if (n.Any(x => !x.HasValue || double.IsInfinity(x.Value))) return null;
            return new Vec3(n[0].Value, n[1].Value, n[2].Value);
        }

        public static HitboxData Read(Dictionary<string, object> o)
        {
            var on = RateSet.Frame(Json.Get(o, "on"));
            if (!on.HasValue) return null;
            var h = new HitboxData { On = on.Value };
            h.Off = RateSet.Frame(Json.Get(o, "off")) ?? double.PositiveInfinity;
            h.Id = (int)(Json.GetNumber(o, "id") ?? 0);
            h.Group = (int)(Json.GetNumber(o, "group") ?? h.Id);
            h.Bone = Json.GetString(o, "bone") ?? "";
            h.Shape = (Json.GetString(o, "shape") ?? "sphere").ToLowerInvariant();
            h.Space = (Json.GetString(o, "space") ?? "character").ToLowerInvariant();
            h.Offset = V(Json.Get(o, "offset")) ?? new Vec3(0, 0, 0);
            h.End = V(Json.Get(o, "end"));
            h.HalfSize = V(Json.Get(o, "half_size"));
            h.Radius = Json.GetNumber(o, "radius") ?? 0;
            var dmg = Json.Get(o, "damage");
            h.Damage = dmg == null ? null : Convert.ToString(dmg, System.Globalization.CultureInfo.InvariantCulture);
            foreach (var u in Json.List(Json.Get(o, "unsure")) ?? new List<object>()) if (u is string) h.Unsure.Add((string)u);
            if (h.Shape == "box" && !h.HalfSize.HasValue) h.Shape = "sphere";
            if (h.Shape == "capsule" && !h.End.HasValue) h.Shape = "sphere";
            if (h.Shape != "box" && h.Radius <= 0) h.Radius = h.HalfSize.HasValue ? Math.Max(h.HalfSize.Value.X, Math.Max(h.HalfSize.Value.Y, h.HalfSize.Value.Z)) : 1;
            return h;
        }
    }
}
