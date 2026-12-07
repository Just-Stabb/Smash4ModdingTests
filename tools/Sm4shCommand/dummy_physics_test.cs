// The Hitbox Viewer's physics dummy (Sm4shCommand v1.7.38, Classes/Viewer/DummySim.cs) against hand-computed values:
// the flight (launch decay 0.051 along the launch, gravity, max fall), hitlag / launch / hitstun timing, the ground slide
// (traction), the speed caps, bouncing, knockdown, a KO frame against Final Destination's blast zone, the KO percent, the
// hit log (Remove_All_Hitboxes, one hit per Part), the launch direction behind the attacker, the attacker's stops and
// the stage table (Viewer\Stages.txt). The expected numbers were worked out by hand / in a few lines of Python from the
// rules in the README ("The physics dummy"), not by running DummySim.
// Build (next to the built SM4SHCommand.exe / SALT.dll): csc -out:DpTest.exe -r:SALT.dll -r:SM4SHCommand.exe
// -r:System.Windows.Forms.dll ... dummy_physics_test.cs. Run: mono DpTest.exe
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Sm4shCommand.Viewer;

class DpTest
{
    static int fails = 0, oks = 0;
    static readonly CultureInfo IC = CultureInfo.InvariantCulture;

    static void Check(string what, object got, object want)
    {
        bool ok = Equals(got, want);
        if (ok) oks++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : $": got {got} (want {want})"));
    }

    static void Near(string what, double got, double want, double tol = 2e-3)
    {
        bool ok = Math.Abs(got - want) <= tol;
        if (ok) oks++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : string.Format(IC, ": got {0:0.#####} (want {1:0.#####})", got, want)));
    }

    // a test fighter: weight 100, gravity g, max fall 1.5, traction 0.05, 16 tall, radius 4
    static FighterAttributes Fighter(float g)
    {
        return new FighterAttributes { Name = "Test", Weight = 100, Gravity = g, FallSpeed = 1.5f, FastFall = 2.4f, Traction = 0.05f, Height = 16, Radius = 4 };
    }

    // a hitbox at (0, y, z) (attacker space: z forward), knockback pinned to kb (KBMin = KBMax)
    static HitboxData Box(int id, float z, float y, int angle, float kb, float damage = 10, int part = 0)
    {
        return new HitboxData { Id = id, Part = part, Damage = damage, Angle = angle, KBG = 100, BKB = 50, Size = 3, X = 0, Y = y, Z = z, KBMin = kb, KBMax = kb };
    }

    static Func<int, List<DummyHitbox>> On(int from, int to, params HitboxData[] hs)
    {
        return sf => sf < from || sf > to ? new List<DummyHitbox>()
            : hs.Select(h => new DummyHitbox { H = h, A = new[] { h.X, h.Y, h.Z }, B = new[] { h.X, h.Y, h.Z } }).ToList();
    }

    static DummyRun Run(DummySetup s, int frames, Func<int, List<DummyHitbox>> boxes, Func<int, bool> cleared = null)
    {
        return DummySim.Run(s, frames, boxes, sf => null, cleared ?? (sf => false));
    }

    static int Main(string[] args)
    {
        // ---- 1. the flight: KB 100 at 45 degrees, no floor (held in the air), gravity 0.095 (the tumble boost 5 x (0.095 -
        // 0.075) = 0.1 up): launch 2.12132 forward, 2.22132 up; each frame it moves by the launch + gravity, then the launch
        // slows by 0.051 along itself (|v| 3.07154: it stops after the 61st move) and gravity grows by 0.095 to -1.5
        var s = new DummySetup { Z = 10, Floor = false };
        s.Calc.Target = Fighter(0.095f);
        var run = Run(s, 5, On(1, 1, Box(0, 10, 8, 45, 100)));
        Check("1: one hit, on real frame 1", run.Hits.Count + " " + (run.Hits.Count > 0 ? run.Hits[0].Real : 0), "1 1");
        var r = run.Hits[0].Result;
        int hl = r.FinalTargetHitlag;
        Check("1: hitlag = floor(damage x 0.3846154 + 5) - 1", hl, (int)Math.Floor(r.Damage * 0.3846154 + 5) - 1);
        Check("1: hitstun = floor(100 x 0.4) - 1, +1 tumble = 40", r.FinalHitstun, 40);
        Near("1: launch forward 3 cos 45", run.Hits[0].VX, 2.1213203);
        Near("1: launch up 3 sin 45 + 0.1", run.Hits[0].VY, 2.2213203);
        Check("1: frozen on the hit frame and its hitlag (reals 1 - " + (hl + 1) + "), launch frame " + (hl + 2),
              run.States.Take(hl + 1).All(x => x.Hitlag && x.Z == 10 && x.Y == 0) + " " + run.LaunchReal + " " + run.At(hl + 2).Z, "True " + (hl + 2) + " 10");
        int L = run.LaunchReal;
        var want = new Dictionary<int, double[]> {
            { 1, new[] { 12.1213, 2.2213 } }, { 2, new[] { 14.2074, 4.3108 } }, { 30, new[] { 58.3177, 18.1955 } },
            { 61, new[] { 74.9430, -10.8955 } }, { 62, new[] { 74.9430, -12.3955 } }, { 80, new[] { 74.9430, -39.3955 } } };
        foreach (var kv in want)
        {
            var st = run.At(L + kv.Key);
            Near("1: after " + kv.Key + " frames of flight: forward", st.Z, kv.Value[0]);
            Near("1: after " + kv.Key + " frames of flight: up", st.Y, kv.Value[1]);
        }
        Check("1: can act on hit + hitlag + hitstun + 1 (the calculator's)", run.ActsReal, 1 + hl + 40 + 1);
        Check("1: in hitstun the frame before, tumble", run.At(run.ActsReal - 1).InHitstun + " " + run.At(run.ActsReal - 1).Tumble, "True True");
        Check("1: the attacker's stop: {1, its hitlag}; script frame 1 held through it",
              string.Join(";", run.AttackerStops.Select(x => x[0] + "," + x[1]).ToArray()) + " " +
              run.States.Take(r.FinalAttackerHitlag + 1).All(x => x.Script == 1) + " " + run.At(r.FinalAttackerHitlag + 2).Script,
              "1," + r.FinalAttackerHitlag + " True 2");

        // ---- 2. the ground slide: KB 50 at 0 degrees, standing: 1.5 forward, no tumble (hitstun 19), braked 0.05 a frame:
        // 20 frames 20.5, all 30 frames 23.25
        s = new DummySetup { Z = 10 };
        s.Calc.Target = Fighter(0.095f);
        run = Run(s, 5, On(1, 1, Box(0, 10, 8, 0, 50)));
        L = run.LaunchReal;
        Check("2: grounded hit, launch 1.5 / 0, hitstun 19, not tumble", run.Hits[0].Grounded + " " + run.Hits[0].VX.ToString("0.###", IC) + " " +
              run.Hits[0].VY + " " + run.Hits[0].Result.FinalHitstun + " " + run.Hits[0].Result.Tumble, "True 1.5 0 19 False");
        Near("2: slid 20.5 after 20 frames", run.At(L + 20).Z, 30.5);
        Near("2: slid 23.25 in all (30 frames)", run.States.Last().Z, 33.25);
        Check("2: stays on the floor", run.States.All(x => x.Y == 0 && x.Grounded), true);

        // ---- 3. KO: Final Destination (right blast zone 240), the attacker at x 0, the dummy held at 20 up and 10 forward,
        // KB 300 at 0 degrees, gravity 0.075 (no boost): 9 forward a frame, minus 0.051 a frame: 10 + 9 + 8.949 + ... passes
        // 240 on the 28th frame of flight (242.72)
        var fd = StageInfo.BuiltInStages().First(x => x.Name == "Final Destination");
        s = new DummySetup { Z = 10, Y = 20, Airborne = true, Stage = fd };
        s.Calc.Target = Fighter(0.075f);
        run = Run(s, 5, On(1, 1, Box(0, 10, 28, 0, 300)));
        Check("3: KO'd off the right blast zone on the 28th frame of flight", run.KOSide + " " + (run.KOReal - run.LaunchReal), "right 28");
        Near("3: at 242.72 forward", run.At(run.KOReal).Z, 242.722, 0.01);
        Check("3: not KO'd the frame before", run.At(run.KOReal - 1).KO, false);
        s.AttackerX = -40;
        Check("3: the attacker 40 further left: KO'd later", Run(s, 5, On(1, 1, Box(0, 10, 28, 0, 300))).KOReal > run.KOReal, true);

        // ---- 4. the KO percent: the lowest whole percent that KOs; one under it does not; KOs never stop going up the sweep
        s = new DummySetup { Z = 10, Stage = fd };
        s.Calc.Target = Fighter(0.095f);
        var kbox = new HitboxData { Id = 0, Damage = 12, Angle = 45, KBG = 100, BKB = 30, Size = 4, X = 0, Y = 8, Z = 10 };
        var kb = On(1, 1, kbox);
        int ko = DummySim.KOPercent(s, 5, kb, sf => null, sf => false);
        var c = s.Copy(); c.Calc.TargetPercent = ko;
        var c1 = s.Copy(); c1.Calc.TargetPercent = ko - 1;
        Check("4: KO percent " + ko + ": KO there, none at " + (ko - 1), (ko > 0) + " " + (Run(c, 5, kb).KOReal > 0) + " " + (Run(c1, 5, kb).KOReal > 0), "True True False");
        var sw = DummySim.Sweep(s, 0, 300, 25, 5, kb, sf => null, sf => false);
        bool mono = true;
        for (int i = 1; i < sw.Count; i++) if (sw[i - 1].Value.KOReal > 0 && sw[i].Value.KOReal < 0) mono = false;
        var drift = sw.First(x => x.Key == 50).Value;
        Check("4: at 50% it drifts past FD's edge and falls out of the bottom after it can act: noted, not a KO",
              (drift.KOReal < 0) + " " + drift.FellSide + " " + (drift.FellReal > drift.ActsReal), "True bottom True");
        Check("4: the sweep: 13 runs, KOs from the KO percent up", sw.Count + " " + mono + " " + sw.All(x => (x.Value.KOReal > 0) == (x.Key >= ko)), "13 True True");

        // ---- 5. the hit log: a held hitbox (Hitbox_Hold 2: no travel) out frames 1 - 12 hits once; Remove_All_Hitboxes on
        // frame 6 lets it hit again on 6; of two hitboxes of one Part the lowest ID hits
        s = new DummySetup { Z = 10 };
        s.Calc.Target = Fighter(0.095f);
        var hold = Box(0, 10, 8, 45, 50); hold.Hold = 2;
        Check("5: hits once without a clear", string.Join(" ", Run(s, 12, On(1, 12, hold)).Hits.Select(x => x.Script.ToString(IC)).ToArray()), "1");
        var twice = Run(s, 12, On(1, 12, hold), sf => sf == 6);
        Check("5: cleared on frame 6: hits on 1 and 6, the percent twice", string.Join(" ", twice.Hits.Select(x => x.Script.ToString(IC)).ToArray()) + " " +
              (twice.States.Last().Percent == 2 * twice.Hits[0].Result.Damage), "1 6 True");
        Check("5: held: never moved", twice.States.All(x => x.Z == 10 && x.Y == 0), true);
        var pair = Run(s, 3, On(1, 1, Box(1, 10, 8, 45, 50), Box(0, 10, 8, 45, 50)));
        Check("5: two hitboxes of one Part: one hit, by ID 0", pair.Hits.Count + " " + pair.Hits[0].Hitbox.Id, "1 0");
        var parts = Run(s, 3, On(1, 1, Box(1, 10, 8, 45, 50, 10, 1), Box(0, 10, 8, 45, 50, 10, 0)));
        Check("5: (the first frame picks the lowest ID; the other Part hits a frame later once out again)", parts.Hits.Count, 1);

        // ---- 6. direction and caps: behind the attacker it is launched back; KB 2500 straight up is capped at 10 up
        s = new DummySetup { Z = -10 };
        s.Calc.Target = Fighter(0.095f);
        run = Run(s, 3, On(1, 1, Box(0, -10, 8, 45, 100)));
        Check("6: behind the attacker: launched back", (run.Hits[0].VX < 0) + " " + run.Hits[0].Direction, "True -1");
        s = new DummySetup { Z = 10 };
        s.Calc.Target = Fighter(0.095f);
        run = Run(s, 3, On(1, 1, Box(0, 10, 8, 90, 2500)));
        Near("6: KB 2500 up: launch capped at 10 up", run.Hits[0].VY, 10);

        // ---- 7. bouncing: a tumble spike (270, KB 100) on a standing dummy bounces it up at 3 x 0.8 = 2.4; one held 10 up
        // lands on the 4th frame of flight at 2.796 down (>= 0.8): bounces up at x 0.9; a slow tumble landing in hitstun
        // is a knockdown
        s = new DummySetup { Z = 10 };
        s.Calc.Target = Fighter(0.075f);
        run = Run(s, 3, On(1, 1, Box(0, 10, 8, 270, 100)));
        Near("7: spiked on the ground: bounces up at 2.4", run.Hits[0].VY, 2.4);
        Check("7: ... noted", run.Hits[0].How.Contains("bounces"), true);
        s = new DummySetup { Z = 10, Y = 10, Airborne = true };
        s.Calc.Target = Fighter(0.075f);
        run = Run(s, 3, On(1, 1, Box(0, 10, 18, 270, 100)));
        L = run.LaunchReal;
        Check("7: spiked from 10 up: on the floor on the 4th frame, then up again", run.At(L + 4).Y + " " + (run.At(L + 5).Y > 0), "0 True");
        Near("7: ... at 2.796 x 0.9 = 2.5164 up the next frame", run.At(L + 5).Y, 2.5164);
        s = new DummySetup { Z = 10, HitstunMul = 3 };
        s.Calc.Target = Fighter(0.095f);
        run = Run(s, 3, On(1, 1, Box(0, 10, 8, 80, 80)));
        Check("7: launched up (KB 80, tumble), hitstun x3: lands in hitstun: knocked down", run.States.Any(x => x.Knockdown), true);

        // ---- 8. the stage table
        var parsed = StageInfo.Parse(new[] {
            "stage\tTest\t-100\t100\t80\t-60\t-50\t50\t2\t-90\t90\t70\t-50\tt.lvd",
            "solid\t-50,2 50,2 50,-10 -50,-10", "platform\t-20,30 20,30" });
        var t = parsed.Single();
        Check("8: Stages.txt line: blast, floor, camera, collisions",
              string.Format(IC, "{0} {1} {2} {3} {4} {5} {6} {7} {8} {9} {10} {11} {12}", t.Name, t.Left, t.Right, t.Top, t.Bottom, t.FloorLeft, t.FloorRight,
                            t.FloorY, t.CamLeft, t.CamTop, t.Solids.Count, t.Solids[0].Length, t.Platforms.Count),
              "Test -100 100 80 -60 -50 50 2 -90 70 1 8 1");
        var loaded = StageInfo.Load();
        var lfd = loaded.FirstOrDefault(x => x.Name == "Final Destination");
        Check("8: Viewer\\Stages.txt: 16 stages, FD's blast zone from its LVD", loaded.Count + " " + (lfd != null ? lfd.Left + " " + lfd.Right + " " + lfd.Top + " " + lfd.Bottom + " " + lfd.BuiltIn : "none"),
              "16 -240 240 180 -115 False");
        var bf = loaded.FirstOrDefault(x => x.Name == "Battlefield");
        Check("8: Battlefield: 3 platforms, blast -250 / 250 / 192 / -138", bf != null ? bf.Platforms.Count + " " + bf.Left + " " + bf.Right + " " + bf.Top + " " + bf.Bottom : "none",
              "3 -250 250 192 -138");
        // a floor not at 0 (Castle Siege's is at 5): the view puts the attacker's feet at 0; the blast zone stays the stage's
        s = new DummySetup { Z = 10, Y = 20, Airborne = true, Stage = parsed[0] };
        s.Calc.Target = Fighter(0.075f);
        run = Run(s, 5, On(1, 1, Box(0, 10, 28, 90, 300)));
        Check("8: launched up on a floor at 2: KO'd off the top", run.KOSide, "top");
        var top = run.At(run.KOReal);
        Check("8: ... once the hip (y + 8) + the floor's 2 passes 80", (top.Y + 8 + 2 > 80) + " " + (run.At(run.KOReal - 1).Y + 8 + 2 > 80), "True False");

        Console.WriteLine(fails == 0 ? "ALL " + oks + " OK" : fails + " FAILED, " + oks + " ok");
        return fails == 0 ? 0 : 1;
    }
}
