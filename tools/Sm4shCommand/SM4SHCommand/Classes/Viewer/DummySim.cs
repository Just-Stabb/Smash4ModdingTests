using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows.Forms;

namespace Sm4shCommand.Viewer
{
    /// <summary>A stage for the dummy and the stage view (Viewer\Stages.txt, make_viewer_tables.py --stages: read from the
    /// stage's own .lvd): its blast zone, main floor, camera bounds and collision outlines.</summary>
    public class StageInfo
    {
        public string Name, Source = "";
        public float Left = -240, Right = 240, Top = 180, Bottom = -115;     // the blast zone
        public float FloorLeft = -86.9f, FloorRight = 86.9f, FloorY;         // the main floor (flat, its mean height)
        public float CamLeft, CamRight, CamTop, CamBottom;                    // camera bounds (0s: none)
        public List<float[]> Solids = new List<float[]>(), Platforms = new List<float[]>();   // x, y, x, y, ...
        public bool BuiltIn;                 // not from Stages.txt: the viewer's own known values
        public override string ToString() { return Name + (BuiltIn ? " (built-in values)" : ""); }

        public bool OverFloor(double x) { return x >= FloorLeft && x <= FloorRight; }

        static float F(string s) { return float.Parse(s, NumberStyles.Float, CultureInfo.InvariantCulture); }

        public static List<StageInfo> Load()
        {
            var list = new List<StageInfo>();
            try
            {
                string path = Path.Combine(Application.StartupPath, "Viewer", "Stages.txt");
                if (File.Exists(path)) list = Parse(File.ReadAllLines(path));
            }
            catch (Exception) { }
            if (list.Count == 0) list = BuiltInStages();
            return list;
        }

        public static List<StageInfo> Parse(IEnumerable<string> lines)
        {
            var list = new List<StageInfo>();
            StageInfo cur = null;
            foreach (var raw in lines)
            {
                var line = raw.Trim();
                if (line.Length == 0 || line.StartsWith("#")) continue;
                var f = line.Split('\t');
                try
                {
                    if (f[0] == "stage" && f.Length >= 9)
                    {
                        cur = new StageInfo
                        {
                            Name = f[1], Left = F(f[2]), Right = F(f[3]), Top = F(f[4]), Bottom = F(f[5]),
                            FloorLeft = F(f[6]), FloorRight = F(f[7]), FloorY = F(f[8]),
                        };
                        if (f.Length >= 13) { cur.CamLeft = F(f[9]); cur.CamRight = F(f[10]); cur.CamTop = F(f[11]); cur.CamBottom = F(f[12]); }
                        if (f.Length >= 14) cur.Source = f[13];
                        list.Add(cur);
                    }
                    else if ((f[0] == "solid" || f[0] == "platform") && cur != null && f.Length >= 2)
                    {
                        var pts = new List<float>();
                        foreach (var xy in f[1].Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries))
                        {
                            var c = xy.Split(',');
                            pts.Add(F(c[0])); pts.Add(F(c[1]));
                        }
                        (f[0] == "solid" ? cur.Solids : cur.Platforms).Add(pts.ToArray());
                    }
                }
                catch (FormatException) { }
                catch (IndexOutOfRangeException) { }
            }
            return list;
        }

        /// <summary>Final Destination and Battlefield as their .lvd files give them (End_f_00.lvd, BattleField_f00.lvd),
        /// for when Viewer\Stages.txt is missing.</summary>
        public static List<StageInfo> BuiltInStages()
        {
            var fd = new StageInfo { Name = "Final Destination", BuiltIn = true, CamLeft = -180, CamRight = 180, CamTop = 130, CamBottom = -60 };
            fd.Solids.Add(new float[] { 0, -65.5f, -12.5f, -63, -32.5f, -55, -59, -37, -76.25f, -24.5f, -86.9f, -7.5f, -86.9f, 0, 86.9f, 0,
                                        86.9f, -7.5f, 76.25f, -24.5f, 59, -37, 32.5f, -55, 12.5f, -63, 0, -65.5f });
            var bf = new StageInfo { Name = "Battlefield", BuiltIn = true, Left = -250, Right = 250, Top = 192, Bottom = -138,
                                     FloorLeft = -77.98f, FloorRight = 77.96f, FloorY = 0.11f, CamLeft = -170, CamRight = 170, CamTop = 130, CamBottom = -80 };
            bf.Solids.Add(new float[] { -78, 0.11f, 78, 0.11f, 70, -20, 0, -49.5f, -70, -20, -78, 0.11f });
            bf.Platforms.Add(new float[] { -59.2f, 24.2f, -24.6f, 24.2f });
            bf.Platforms.Add(new float[] { -17.2f, 47.3f, 17.4f, 47.3f });
            bf.Platforms.Add(new float[] { 24.8f, 24.2f, 59.4f, 24.2f });
            return new List<StageInfo> { bf, fd };
        }
    }

    /// <summary>Where the dummy is and what the move's hits are worked out with (the calculator's settings).</summary>
    public class DummySetup
    {
        public KnockbackInput Calc = new KnockbackInput();   // Target (fighter), TargetPercent (its starting %), rage, stale ...
        public float Z = 14, Y;              // its place: Z forward of the attacker (the attacker faces +Z), Y its feet
        public bool Airborne;                // in the air (held at Y until hit), else standing on the floor
        public bool FacingAttacker = true;
        public StageInfo Stage;              // null: no stage
        public float AttackerX;              // the attacker's place on the stage (it faces right)
        public bool Floor = true;            // no stage: an endless floor at height 0 (off: none)
        public float HitstunMul = 1, AttackerStopMul = 1, TargetStopMul = 1;   // the viewer's own multipliers
        public int MaxFrames = 600;
        public float Height { get { return Calc.Target != null && Calc.Target.Height > 0 ? Calc.Target.Height : 16; } }
        public float Radius { get { return Calc.Target != null && Calc.Target.Radius > 0 ? Calc.Target.Radius : Height * 0.27f; } }
        public DummySetup Copy() { var s = (DummySetup)MemberwiseClone(); s.Calc = (KnockbackInput)Calc.Copy(); return s; }
    }

    /// <summary>A hitbox of one script frame in model space (the attacker at 0, facing +Z): its two ends (the same for a
    /// sphere).</summary>
    public class DummyHitbox
    {
        public HitboxData H;
        public float[] A, B;
    }

    public class DummyHit
    {
        public int Real, Script;
        public HitboxData Hitbox;
        public KnockbackResult Result;
        public float PercentBefore;
        public int Direction = 1;            // +1 launched toward the attacker's facing, -1 the other way
        public bool Grounded;                // the dummy was on the ground when hit
        public double VX, VY;                // the launch speed it got (forward / up, after DI, caps and the hold)
        public string How = "";
    }

    /// <summary>The dummy on one real frame.</summary>
    public class DummyState
    {
        public int Script;                   // the attacker's script frame on this real frame
        public float Z, Y, Percent;
        public string Status = "standing";
        public bool Hitlag, Hitstop, InHitstun, Tumble, Grounded = true, KO, Knockdown, Launched;
        public int HitstunLeft, Hit = -1;
    }

    public class DummyRun
    {
        public List<DummyHit> Hits = new List<DummyHit>();
        public List<DummyState> States = new List<DummyState>();     // real frame n at [n - 1]
        public List<int[]> AttackerStops = new List<int[]>();        // {script frame, frames}
        public int KOReal = -1, ActsReal = -1, LaunchReal = -1;
        public string KOSide;
        public int FellReal = -1;                                    // out of the blast zone only after it could act
        public string FellSide;
        public float ClosestGap = float.MaxValue;                    // no hit: how far the nearest hitbox stayed
        public int ClosestFrame;
        public DummyState At(int real) { return States.Count == 0 ? null : States[Math.Max(0, Math.Min(real, States.Count) - 1)]; }
        /// <summary>The dummy's hip (feet + half its height) each real frame from its first launch: its flight.</summary>
        public List<float[]> Flight(float height)
        {
            var l = new List<float[]>();
            if (LaunchReal < 1) return l;
            for (int i = LaunchReal - 1; i < States.Count; i++) l.Add(new[] { States[i].Z, States[i].Y + height / 2 });
            return l;
        }
    }

    /// <summary>
    /// The Hitbox Viewer's dummy (v1.7.38): the move's hitboxes, frame by frame, against a dummy standing (or held in the
    /// air) where it is put; each hit's knockback from KnockbackCalc (the calculator's formulas and settings), then the
    /// dummy's flight frame by frame. From the executable (cross_f.rpx v288):
    /// - the launch lives on the damage energy (KineticModule energy 4, update 0x02E84348): in the air it slows by common
    ///   param 0x02000122 (0.051) a frame along its own direction (0x02E847AC - 0x02E84808: speed x (|v| - 0.051) / |v|)
    ///   and stops once under it (0x02E84A30); on the ground it brakes by the fighter's traction (param 0x03000007) x
    ///   common 0x02000121 (1.0) (0x02E84684 - 0x02E846D8);
    /// - gravity is its own energy (1, update 0x02E8159C): -gravity (0x03000018) a frame, held at -max fall speed
    ///   (0x03000019); the two are summed, so the launch's direction never changes;
    /// - each energy's speed is capped after its update (0x0275FF54): on the ground |x| 17 (0x02000289), in the air |x|
    ///   100, up 10, down 100 (0x0200028A - C);
    /// - a fighter is KO'd when its hip (joint 3) leaves the blast zone, any side (0x02E1C084, docs/native-notes.md "The
    ///   blast zone").
    /// Inferred, not read: the order of moving and slowing within a frame (moved by the speed, then slowed: Sm4sh-
    /// Calculator's order, matched to the game by its author); landing, bounce and knockdown (the community's param
    /// descriptions: battle_object 29 / 30, fighter_param_common 275 / 276); the hit log (Remove_All_Hitboxes clears it,
    /// Rehit after its frames); facing restrictions (3 / 4 from vanilla scripts' use, the rest the community's table); autolink
    /// angles 365 - 367.
    /// </summary>
    public static class DummySim
    {
        const double DECAY = 0.051, GROUND_FRICTION_MUL = 1.0, GROUND_CAP = 17, AIR_X_CAP = 100, AIR_UP_CAP = 10, AIR_DOWN_CAP = 100,
            BOUNCE_ANGLE = 0.1745329, BOUNCE_MUL = 0.8, AIR_BOUNCE_SPEED = 0.8, AIR_BOUNCE_MUL = 0.9,
            LINK_365 = 0.5, LINK_AIR = 0.2, LINK_GROUND = 0.3, LINK_CAP = 3;

        /// <summary>A hitbox command's parameter by name (Special_Hitbox's Rehit, FacingRestrict, Ground/Air,
        /// DisableHitlag), else def.</summary>
        public static int Param(HitboxData h, string name, int def)
        {
            if (h == null || h.Source == null) return def;
            try
            {
                var syn = h.Source.ParamSyntax;
                for (int i = 0; i < syn.Length && i < h.Source.Parameters.Count; i++)
                    if (syn[i].Trim() == name)
                    {
                        object p = h.Source.Parameters[i];
                        if (p is float || p is double || p is decimal) return (int)Convert.ToDouble(p, CultureInfo.InvariantCulture);
                        return Convert.ToInt32(p, CultureInfo.InvariantCulture);
                    }
            }
            catch (Exception) { }
            return def;
        }

        /// <summary>The distance between two segments (closest points), 3D.</summary>
        public static double SegmentDistance(float[] p1, float[] q1, float[] p2, float[] q2)
        {
            double[] d1 = { q1[0] - p1[0], q1[1] - p1[1], q1[2] - p1[2] }, d2 = { q2[0] - p2[0], q2[1] - p2[1], q2[2] - p2[2] },
                r = { p1[0] - p2[0], p1[1] - p2[1], p1[2] - p2[2] };
            Func<double[], double[], double> dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
            double a = dot(d1, d1), e = dot(d2, d2), f = dot(d2, r), s, t;
            if (a <= 1e-9 && e <= 1e-9) return Math.Sqrt(dot(r, r));
            if (a <= 1e-9) { s = 0; t = Clamp(f / e); }
            else
            {
                double c = dot(d1, r);
                if (e <= 1e-9) { t = 0; s = Clamp(-c / a); }
                else
                {
                    double b = dot(d1, d2), den = a * e - b * b;
                    s = den > 1e-12 ? Clamp((b * f - c * e) / den) : 0;
                    t = (b * s + f) / e;
                    if (t < 0) { t = 0; s = Clamp(-c / a); }
                    else if (t > 1) { t = 1; s = Clamp((b - c) / a); }
                }
            }
            double x = p1[0] + d1[0] * s - (p2[0] + d2[0] * t), y = p1[1] + d1[1] * s - (p2[1] + d2[1] * t), z = p1[2] + d1[2] * s - (p2[2] + d2[2] * t);
            return Math.Sqrt(x * x + y * y + z * z);
        }

        static double Clamp(double v) { return v < 0 ? 0 : v > 1 ? 1 : v; }

        /// <summary>The gap between a hitbox and the dummy's hurtbox (a capsule up its middle): under 0 they touch.</summary>
        public static double Gap(DummyHitbox b, double z, double y, float height, float radius)
        {
            float r = Math.Min(radius, height / 2);
            var lo = new[] { 0f, (float)(y + r), (float)z };
            var hi = new[] { 0f, (float)(y + height - r), (float)z };
            return SegmentDistance(b.A, b.B, lo, hi) - b.H.Size - r;
        }

        /// <summary>Runs the move against the dummy: boxesAt(script frame) the hitboxes of that frame, writesAt(script
        /// frame) its SET_FLOATs (the script's hitstun / hitstop changes), cleared(script frame) whether
        /// Remove_All_Hitboxes ran on it.</summary>
        public static DummyRun Run(DummySetup s, int scriptFrames, Func<int, List<DummyHitbox>> boxesAt,
                                   Func<int, IEnumerable<VarWrite>> writesAt, Func<int, bool> cleared)
        {
            var run = new DummyRun();
            var t = s.Calc.Target ?? new FighterAttributes();
            float H = s.Height, R = s.Radius;
            var st = s.Stage;
            bool hasFloor = st != null || s.Floor;
            double floorY = 0;                         // the view: the stage moved so its floor is at 0 (stage height = y + FloorY)
            Func<double, bool> over = z => st == null ? s.Floor : st.OverFloor(s.AttackerX + z);
            double z0 = s.Z, y0 = s.Airborne ? Math.Max(s.Y, hasFloor && over(s.Z) ? floorY : s.Y) : floorY;
            bool grounded = !s.Airborne && over(z0), held = s.Airborne || !over(z0);   // held: kept where put until hit
            double zz = z0, yy = grounded ? floorY : y0, lvx = 0, lvy = 0, gv = 0;
            float percent = s.Calc.TargetPercent;
            int sf = 1, attackerHold = 0, hitlag = 0, k = -1, kStun = 0, stopLeft = 0;
            var pendingStops = new Dictionary<int, int>();
            var scheduled = new HashSet<int>();          // script frames whose SELF hitstop is already counted
            KnockbackResult cur = null;
            var stopsLeft = new List<int[]>();
            DummyHit curHit = null;
            bool tumble = false, knockdown = false, ko = false, launchedOnce = false;
            var hitLog = new Dictionary<int, int>();       // Part -> script frame of its last hit
            var lastById = new Dictionary<int, int>();     // hitbox ID -> script frame of its last hit (Rehit)
            float[] prevCentre = null;
            for (int real = 1; real <= s.MaxFrames; real++)
            {
                bool fresh;
                if (real == 1) fresh = true;
                else if (attackerHold > 0) { attackerHold--; fresh = false; }
                else { sf++; fresh = true; }
                // ---- the attacker's hitboxes against the dummy (each new script frame of the move)
                if (fresh && sf <= scriptFrames && !ko)
                {
                    var boxes = boxesAt(sf) ?? new List<DummyHitbox>();
                    DummyHitbox pick = null;
                    foreach (var b in boxes.OrderBy(x => x.H.Id))
                    {
                        if (b.H.Grab) continue;
                        double gap = Gap(b, zz, yy, H, R);
                        if (gap < run.ClosestGap) { run.ClosestGap = (float)gap; run.ClosestFrame = sf; }
                        if (gap > 0) continue;
                        int ga = Param(b.H, "Ground/Air", 3) & 0xFF;
                        if (ga == 1 && !grounded || ga == 2 && grounded) continue;
                        if (knockdown && (Param(b.H, "Ground/Air", 0) & unchecked((int)0x80000000)) != 0) continue;
                        int part = b.H.Part, last;
                        if (hitLog.TryGetValue(part, out last))
                        {
                            bool again = false;
                            for (int f = last + 1; f <= sf && !again; f++) again = cleared(f);
                            int rehit = Param(b.H, "Rehit", 0), lid;
                            if (!again && rehit > 0 && lastById.TryGetValue(b.H.Id, out lid) && sf - lid >= rehit) again = true;
                            if (!again) continue;
                        }
                        pick = b;
                        break;
                    }
                    if (pick != null)
                    {
                        var h = pick.H;
                        var inp = s.Calc.Copy();
                        inp.Hitbox = h;
                        inp.TargetPercent = percent;
                        inp.TargetAerial = !grounded;
                        var r = KnockbackCalc.Calculate(inp);
                        if (s.HitstunMul != 1 || s.AttackerStopMul != 1 || s.TargetStopMul != 1)
                        {
                            r.Hitstun = r.FinalHitstun = (int)Math.Round(r.Hitstun * s.HitstunMul);
                            r.AttackerHitlag = r.FinalAttackerHitlag = (int)Math.Round(r.AttackerHitlag * s.AttackerStopMul);
                            r.TargetHitlag = r.FinalTargetHitlag = (int)Math.Round(r.TargetHitlag * s.TargetStopMul);
                        }
                        if (Param(h, "DisableHitlag", 0) != 0)
                        {
                            r.AttackerHitlag = r.FinalAttackerHitlag = 0;
                            r.TargetHitlag = r.FinalTargetHitlag = 0;
                        }
                        // the script's changes: from after the last hit (a LASTHIT hitstun multiplier set before this one) to
                        // 120 frames on (its hitstun / hitstop changes)
                        var w = new List<VarWrite>();
                        int wFrom = run.Hits.Count > 0 ? run.Hits[run.Hits.Count - 1].Script + 1 : 1;
                        for (int f = wFrom; f <= Math.Min(scriptFrames + 60, sf + 120); f++)
                        {
                            var ws = writesAt(f);
                            if (ws != null) w.AddRange(ws);
                        }
                        ScriptModifiers.Apply(r, sf, w);
                        KnockbackCalc.Retime(r);
                        var hit = new DummyHit { Real = real, Script = sf, Hitbox = h, Result = r, PercentBefore = percent, Grounded = grounded };
                        percent = Math.Min(999, percent + r.Damage);
                        // the direction: the hitbox's FacingRestrict. Read from vanilla scripts (Mario's game.bin): forward
                        // smashes and the pummel use 3, the back air 4, so 3 (and 1, "no difference with 3") launch the way the
                        // attacker faces and 4 (and 6, "as 4") the other way: the community table (Sm4sh_params "Facing
                        // Restriction") names the two the other way round. 0 (no flag): away from the attacker's position;
                        // 2 the way the dummy faces, 5 away from the hitbox's centre, 7 left, 8 right, 9 front (the table's)
                        int fr = Param(h, "FacingRestrict", 0);
                        float centreZ = (pick.A[2] + pick.B[2]) / 2;
                        int dir;
                        switch (fr)
                        {
                            case 1: case 3: case 8: case 9: dir = 1; if (zz < 0) hit.How = "facing restriction " + fr + ": the way the attacker faces (from behind it too)"; break;
                            case 4: case 6: dir = -1; hit.How = "facing restriction " + fr + ": against the way the attacker faces (back air, back throw)"; break;
                            case 2: dir = (s.FacingAttacker ? -1 : 1) * (zz >= 0 ? 1 : -1); hit.How = "facing restriction 2: the way the dummy faces"; break;
                            case 5: dir = zz >= centreZ ? 1 : -1; hit.How = "facing restriction 5: away from the hitbox's centre"; break;
                            case 7: dir = -1; hit.How = "facing restriction 7: left"; break;
                            default: dir = zz >= 0 ? 1 : -1; if (dir < 0) hit.How = "behind the attacker: launched back"; break;
                        }
                        hit.Direction = dir;
                        // the launch: the calculator's vector (DI, caps and the hold in it), or an autolink's
                        double ang = r.PathAngle * Math.PI / 180;
                        double vx = Math.Cos(ang) >= 0 ? r.PathX : -r.PathX, vy = Math.Sin(ang) >= 0 ? r.PathY : -r.PathY;
                        if (h.Angle >= 365 && h.Angle <= 367)
                        {
                            var c = new[] { 0f, (pick.A[1] + pick.B[1]) / 2, centreZ };
                            double mx = prevCentre != null ? c[2] - prevCentre[2] : 0, my = prevCentre != null ? c[1] - prevCentre[1] : 0;
                            if (h.Angle == 365) { vx = mx * LINK_365; vy = my * LINK_365; hit.How = "autolink 365: the hitbox's own movement x0.5 (the attacker's momentum)"; }
                            else
                            {
                                double m = grounded ? LINK_GROUND : LINK_AIR;
                                vx = mx + (c[2] - zz) * m; vy = my + (c[1] - (yy + H / 2)) * m;
                                double l = Math.Sqrt(vx * vx + vy * vy);
                                if (l > LINK_CAP) { vx *= LINK_CAP / l; vy *= LINK_CAP / l; }
                                hit.How = "autolink " + h.Angle + ": toward the hitbox (x" + m.ToString(CultureInfo.InvariantCulture) + ", capped at 3)";
                            }
                            dir = 1;
                            hit.Direction = 1;
                        }
                        else vx *= dir;
                        // on the ground: a downward launch bounces off the floor (more than 10 degrees down, tumble) or slides
                        bool air = !grounded;
                        if (grounded && !(h.Angle >= 365 && h.Angle <= 367))
                        {
                            if (vy > 0) air = true;
                            else if (vy < 0)
                            {
                                if (r.Tumble && Math.Atan2(-vy, Math.Abs(vx)) > BOUNCE_ANGLE)
                                {
                                    vy = -vy * BOUNCE_MUL; air = true;
                                    hit.How = (hit.How.Length > 0 ? hit.How + "; " : "") + "spiked on the ground: bounces up (x0.8)";
                                }
                                else vy = 0;
                            }
                            if (!air) vx = Math.Max(-GROUND_CAP, Math.Min(GROUND_CAP, vx));
                        }
                        else if (vy > 0 || !hasFloor) air = true;
                        hit.VX = vx; hit.VY = vy;
                        run.Hits.Add(hit);
                        cur = r; curHit = hit; stopsLeft = new List<int[]>(r.TargetStops);
                        lvx = vx; lvy = vy; gv = 0;
                        grounded = !air && grounded;
                        held = false;
                        tumble = r.Tumble;
                        knockdown = false;
                        // the hit frame, then its hitlag frozen (as the attacker: SetTimeline), then the launch frame (k = 0:
                        // the calculator's Path[0]) and hitstun: it can act FinalHitstun frames after the launch frame, on
                        // hit + hitlag + hitstun + 1 (the calculator's "acts on")
                        hitlag = r.FinalTargetHitlag + 1;
                        k = -1; kStun = 0; stopLeft = 0;
                        hitLog[h.Part] = sf;
                        lastById[h.Id] = sf;
                        // the attacker: its hitlag now, the script's own later stops once (an earlier hit may have them already)
                        for (int i = 0; i < r.AttackerStops.Count; i++)
                        {
                            var stp = r.AttackerStops[i];
                            if (stp[1] <= 0 || stp[0] < sf || i > 0 && !scheduled.Add(stp[0])) continue;
                            if (stp[0] == sf) attackerHold += stp[1];
                            else { int n; pendingStops.TryGetValue(stp[0], out n); pendingStops[stp[0]] = n + stp[1]; }
                            run.AttackerStops.Add(new[] { stp[0], stp[1] });
                        }
                    }
                    if (boxes.Count > 0)
                    {
                        var b0 = boxes.Where(x => !x.H.Grab).OrderBy(x => x.H.Id).FirstOrDefault();
                        if (b0 != null) prevCentre = new[] { 0f, (b0.A[1] + b0.B[1]) / 2, (b0.A[2] + b0.B[2]) / 2 };
                    }
                }
                if (fresh && pendingStops.ContainsKey(sf)) { attackerHold += pendingStops[sf]; pendingStops.Remove(sf); }
                // ---- the dummy's frame
                var ds = new DummyState { Script = sf, Percent = percent, Tumble = tumble, Hit = run.Hits.Count - 1 };
                if (ko) { }
                else if (cur == null)
                {
                    ds.Status = held && !grounded ? "in the air (held there until hit)" : "standing";
                }
                else if (hitlag > 0)
                {
                    hitlag--;
                    ds.Hitlag = true;
                    ds.Status = hitlag == cur.FinalTargetHitlag ? "hit: " + hitlag + " frames of hitlag to come" : "hitlag, " + (hitlag + 1) + " frames left";
                    ds.HitstunLeft = cur.FinalHitstun;
                }
                else
                {
                    k++;
                    if (k == 0)
                    {
                        if (!launchedOnce) { run.LaunchReal = real; launchedOnce = true; }
                    }
                    else if (stopLeft > 0) { stopLeft--; ds.Hitstop = true; }
                    else
                    {
                        // a hitstop the script puts in the middle of the hitstun (TargetStops: {frame of hitstun, frames})
                        var stop = stopsLeft.FirstOrDefault(x => x[0] == kStun && x[1] > 0);
                        if (stop != null && !ds.Hitstop) { stopLeft = stop[1] - 1; ds.Hitstop = true; stopsLeft.Remove(stop); }
                        else
                        {
                            kStun++;
                            Step(s, t, st, over, hasFloor, floorY, ref zz, ref yy, ref lvx, ref lvy, ref gv, ref grounded, ref tumble,
                                 ref knockdown, kStun <= cur.FinalHitstun, curHit);
                        }
                    }
                    int left = cur.FinalHitstun - kStun;
                    ds.HitstunLeft = Math.Max(0, left);
                    ds.InHitstun = left > 0 && !knockdown;
                    ds.Launched = true;
                    if (ds.Hitstop) ds.Status = "hitstop (the script's), " + (stopLeft + 1) + " frames left";
                    else if (knockdown)
                    {
                        // landed in tumble without a tech: down; its get-up options from the end of hitstun (the down
                        // animation's own length is not modelled)
                        ds.Status = left > 0 ? "knockdown (landed in tumble, no tech)" : "knockdown: can get up";
                        if (left <= 0 && (run.ActsReal < 0 || run.ActsReal < curHit.Real)) run.ActsReal = real;
                    }
                    else if (left > 0)
                    {
                        var can = new List<string>();
                        if (kStun + 1 >= cur.FinalAirdodgeCancel && !grounded) can.Add("airdodge");
                        if (kStun + 1 >= cur.FinalAerialCancel && !grounded) can.Add("aerial");
                        ds.Status = "hitstun, " + left + " frames left" + (tumble ? " (tumble)" : "") +
                                    (can.Count > 0 ? ", can cancel with " + string.Join(" / ", can.ToArray()) : "");
                    }
                    else
                    {
                        ds.Status = "out of hitstun, can act";
                        if (run.ActsReal < 0 || run.ActsReal < curHit.Real) run.ActsReal = real;
                    }
                }
                ds.Z = (float)zz; ds.Y = (float)yy; ds.Grounded = grounded; ds.Knockdown = knockdown;
                // ---- the blast zone: the hip (feet + half the height) out of it, any side. A KO while the hit has it (in
                // hitstun); once it can act a player would recover, so a dummy that only drifts or falls out afterwards is
                // noted (FellReal) and not counted
                bool fell = false;
                if (!ko && st != null && cur != null)
                {
                    double x = s.AttackerX + zz, hip = yy + st.FloorY + H / 2;
                    string side = x < st.Left ? "left" : x > st.Right ? "right" : hip > st.Top ? "top" : hip < st.Bottom ? "bottom" : null;
                    if (side != null && run.ActsReal > 0 && curHit != null && run.ActsReal >= curHit.Real)
                    {
                        fell = true; run.FellReal = real; run.FellSide = side;
                        ds.Status = "out of the blast zone (" + side + ") after it could act: no recovery here, not counted as a KO";
                    }
                    else if (side != null) { ko = true; run.KOReal = real; run.KOSide = side; }
                }
                if (ko) { ds.KO = true; ds.Status = "KO (blast zone, " + run.KOSide + ")"; }
                run.States.Add(ds);
                if (fell) break;
                // done: the move is over and the dummy can act (or is gone), a little after
                bool moveOver = sf >= scriptFrames && attackerHold == 0 && pendingStops.Count == 0;
                if (moveOver && (ko || cur == null || (run.ActsReal > 0 && grounded && real > run.ActsReal + 10) || (run.ActsReal > 0 && real > run.ActsReal + 120)))
                    break;
            }
            return run;
        }

        /// <summary>One frame of movement after the hit's hitlag: moved by the launch and gravity, then the launch slowed
        /// along itself by 0.051 and gravity added (held at the max fall speed); on the ground the launch slides,
        /// braked by traction. Landing, bouncing and leaving the floor's edge.</summary>
        static void Step(DummySetup s, FighterAttributes t, StageInfo st, Func<double, bool> over, bool hasFloor, double floorY,
                         ref double z, ref double y, ref double lvx, ref double lvy, ref double gv, ref bool grounded, ref bool tumble,
                         ref bool knockdown, bool inHitstun, DummyHit hit)
        {
            if (grounded)
            {
                z += lvx;
                double br = t.Traction * GROUND_FRICTION_MUL;
                lvx = Math.Abs(lvx) <= br ? 0 : lvx - Math.Sign(lvx) * br;
                lvy = 0; gv = 0;
                if (!over(z)) { grounded = false; }        // slid off the edge: falls
                return;
            }
            double py = y;
            z += lvx;
            y += lvy + gv;
            double len = Math.Sqrt(lvx * lvx + lvy * lvy);
            if (len <= DECAY) { lvx = 0; lvy = 0; }
            else { double m = (len - DECAY) / len; lvx *= m; lvy *= m; }
            gv = Math.Max(gv - t.Gravity, -t.FallSpeed);
            lvx = Math.Max(-AIR_X_CAP, Math.Min(AIR_X_CAP, lvx));
            lvy = Math.Max(-AIR_DOWN_CAP, Math.Min(AIR_UP_CAP, lvy));
            if (hasFloor && over(z) && py >= floorY - 0.001 && y < floorY)
            {
                y = floorY;
                if (inHitstun && tumble)
                {
                    if (-lvy >= AIR_BOUNCE_SPEED)
                    {   // spiked into the floor: bounces (x0.9)
                        lvy = -lvy * AIR_BOUNCE_MUL; lvx *= AIR_BOUNCE_MUL; gv = 0;
                        if (hit != null && !hit.How.Contains("bounced")) hit.How = (hit.How.Length > 0 ? hit.How + "; " : "") + "bounced off the floor (x0.9)";
                        return;
                    }
                    knockdown = true;
                }
                grounded = true;
                lvy = 0; gv = 0;
                lvx = Math.Max(-GROUND_CAP, Math.Min(GROUND_CAP, lvx));
            }
        }

        /// <summary>The percent sweep: the run from each starting percent (from, to, step).</summary>
        public static List<KeyValuePair<float, DummyRun>> Sweep(DummySetup s, float from, float to, float step, int scriptFrames,
            Func<int, List<DummyHitbox>> boxesAt, Func<int, IEnumerable<VarWrite>> writesAt, Func<int, bool> cleared)
        {
            var l = new List<KeyValuePair<float, DummyRun>>();
            if (step <= 0) step = 10;
            for (float p = from; p <= to + 1e-3 && l.Count < 200; p += step)
            {
                var c = s.Copy();
                c.Calc.TargetPercent = p;
                l.Add(new KeyValuePair<float, DummyRun>(p, Run(c, scriptFrames, boxesAt, writesAt, cleared)));
            }
            return l;
        }

        /// <summary>The lowest starting percent (whole numbers, 0 - 999) at which the move KOs the dummy, or -1.</summary>
        public static int KOPercent(DummySetup s, int scriptFrames, Func<int, List<DummyHitbox>> boxesAt,
                                    Func<int, IEnumerable<VarWrite>> writesAt, Func<int, bool> cleared)
        {
            if (s.Stage == null) return -1;
            var c = s.Copy();
            c.Calc.TargetPercent = 999;
            if (Run(c, scriptFrames, boxesAt, writesAt, cleared).KOReal < 0) return -1;
            for (int p = 0; p <= 999; p++)
            {
                c.Calc.TargetPercent = p;
                if (Run(c, scriptFrames, boxesAt, writesAt, cleared).KOReal >= 0) return p;
            }
            return -1;
        }
    }
}
