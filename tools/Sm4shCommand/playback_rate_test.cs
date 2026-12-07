// The Hitbox Viewer's playback speed (Sm4shCommand v1.7.39, Classes/Viewer/PlaybackClock.cs, HitboxViewer's Speed box):
// 1. the frame advance against a made-up clock: exactly N frames after N / fps seconds (and N - 1 one clock tick before)
//    at 60, 30 and 120 fps (and the other presets), whatever the timer's ticks (every frame, Windows' 15.625 ms, 1 ms,
//    16 ms, random 1 - 40 ms) and the clock's units (Stopwatch at 1 GHz, 10 MHz, 3.579545 MHz); a long stall;
// 2. Classic (the old playback, kept as an option): one frame a tick on a 33 ms timer, the old step's loop; its real rate
//    with the system's timer resolution (15.625 ms: 21.33 fps; 1 ms: 30.30 fps);
// 3. the typed / saved values and the "60 fps (1.0x)" text;
// 4. the same game frames whatever the speed: a move (hitboxes, a dummy hit, its hitlag freeze on the timeline, a sword
//    trail; with fx=FIGHTER_FOLDER, real particle effects from that fighter's bank) played at every preset, a typed 45,
//    1000 and Classic, each shown frame's hitboxes / dummy / trail / particles against the same frame stepped one by one;
// 5. with gui=FIGHTER_FOLDER (an X display: xvfb-run): the viewer itself: its Speed box and label, the setting
//    remembered, the timer interval, playback through its own tick (made-up clock) giving the frames stepped one by one,
//    and a picture of the window (pb_viewer.png, pb_viewer_classic.png).
// Build (next to the built SM4SHCommand.exe / SALT.dll): csc -out:PbTest.exe -r:SALT.dll -r:SM4SHCommand.exe
// -r:<mono 4.5>/{mscorlib,System,System.Core,System.Drawing,System.Windows.Forms}.dll -nostdlib playback_rate_test.cs.
// Run: mono PbTest.exe Events.cfg [fx=DIR] [gui=DIR [anim=NAME]]   (gui: xvfb-run -a mono PbTest.exe ...)
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;
using Sm4shCommand.Viewer;

class PbTest
{
    static int fails = 0, oks = 0;
    static readonly CultureInfo IC = CultureInfo.InvariantCulture;

    static void Check(string what, object got, object want)
    {
        bool ok = Equals(got, want);
        if (ok) oks++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : $": got {got} (want {want})"));
    }

    static long CeilTicks(long k, double fps, long freq)
    {
        // the first whole clock tick at or after k / fps seconds
        long t = (long)Math.Ceiling(k * (double)freq / fps);
        while (PlaybackClock.FramesIn(t, fps, freq) < k) t++;
        while (t > 0 && PlaybackClock.FramesIn(t - 1, fps, freq) >= k) t--;
        return t;
    }

    // ---- 1. the frame advance ----------------------------------------------------------------------------------------

    static void Exactness()
    {
        long[] freqs = { 1000000000, 10000000, 3579545 };
        foreach (double fps in new double[] { 60, 30, 120 })
            foreach (long F in freqs)
            {
                // ticks just before and on every frame's due time: frame k is played exactly at k / fps seconds
                var c = new PlaybackClock(F);
                c.SetFps(fps);
                long t0 = 987654321;
                c.Start(t0);
                int N = (int)(fps * 10), total = 0, bad = 0;
                for (int k = 1; k <= N; k++)
                {
                    long due = t0 + CeilTicks(k, fps, F);
                    total += c.Tick(due - 1);
                    if (total != k - 1) bad++;
                    total += c.Tick(due);
                    if (total != k) bad++;
                }
                Check(string.Format(IC, "{0} fps, clock {1} Hz: frame k plays exactly at k / {0} s (not one tick before), k = 1 .. {2}", fps, F, N),
                      bad + " " + total, "0 " + N);
                // timer cadences: whatever the ticks, the frames played = floor(elapsed x fps) on every tick, N after N / fps s
                foreach (var cad in new[] { "15.625ms", "1ms", "16ms", "33ms", "random" })
                {
                    var rnd = new Random(42);
                    c = new PlaybackClock(F);
                    c.SetFps(fps);
                    c.Start(t0);
                    long end = t0 + CeilTicks(N, fps, F);
                    total = 0; bad = 0;
                    int ticks = 0;
                    for (double ms = 0; ; )
                    {
                        ms += cad == "15.625ms" ? 15.625 : cad == "1ms" ? 1 : cad == "16ms" ? 16 : cad == "33ms" ? 33 : 1 + rnd.NextDouble() * 39;
                        long t = Math.Min(end, t0 + (long)Math.Round(ms * F / 1000.0));
                        total += c.Tick(t);
                        ticks++;
                        if (total != PlaybackClock.FramesIn(t - t0, fps, F)) bad++;
                        if (t == end) break;
                    }
                    Check(string.Format(IC, "{0} fps, clock {1} Hz, ticks every {2}: {3} frames after {3} / {0} s ({4} ticks), no drift on any tick",
                          fps, F, cad, N, ticks), bad + " " + total, "0 " + N);
                }
            }
        // every preset, 10 s of 15.625 ms ticks (Windows' default resolution: 640 ticks)
        foreach (double fps in PlaybackClock.Presets)
        {
            var c = new PlaybackClock(10000000);
            c.SetFps(fps);
            c.Start(0);
            int total = 0;
            for (int i = 1; i <= 640; i++) total += c.Tick((long)Math.Round(i * 156250.0));
            Check(string.Format(IC, "preset {0} fps: {1} frames in 10 s of 15.625 ms ticks", fps, fps * 10), total, (int)(fps * 10));
        }
        // a stall (a dialog open, a slow frame): at most 0.25 s caught up, then on at the right speed
        {
            var c = new PlaybackClock(1000);
            c.SetFps(60);
            c.Start(0);
            int total = 0;
            for (int ms = 16; ms <= 1000; ms += 16) total += c.Tick(ms);
            total += c.Tick(1000);
            int before = total;
            int jump = c.Tick(3000);
            int after = 0;
            for (int ms = 3016; ms <= 4000; ms += 16) after += c.Tick(ms);
            after += c.Tick(4000);
            Check("a 2 s stall at 60 fps: 15 frames (0.25 s) caught up, not 120; then 60 in the next second",
                  before + " " + jump + " " + after, "60 15 60");
        }
        // timer intervals asked for
        {
            var c = new PlaybackClock(1000);
            var l = new List<string>();
            foreach (double fps in new double[] { 1, 10, 60, 120, 1000 }) { c.SetFps(fps); l.Add(c.TimerInterval.ToString(IC)); }
            c.SetClassic();
            l.Add(c.TimerInterval.ToString(IC));
            Check("timer interval asked: about half a frame (1 - 50 ms); Classic 33", string.Join(" ", l.ToArray()), "50 50 8 4 1 33");
        }
        // stopped / paused: nothing moves
        {
            var c = new PlaybackClock(1000);
            c.Start(0);
            c.Stop();
            Check("paused: a tick moves nothing", c.Tick(5000), 0);
        }
    }

    // ---- 2. Classic ----------------------------------------------------------------------------------------------------

    static void Classic()
    {
        var c = new PlaybackClock(10000000);
        c.SetClassic();
        c.Start(0);
        var got = new List<int>();
        foreach (long t in new long[] { 1, 330000, 330001, 468750, 50000000 }) got.Add(c.Tick(t));
        Check("Classic: one frame a tick, whenever the tick comes (the old Timer.Tick's step)", string.Join(" ", got.Select(x => x.ToString()).ToArray()), "1 1 1 1 1");
        int bad = 0;
        for (int max = 1; max <= 40; max++)
            for (int v = 1; v <= max; v++)
                if (PlaybackClock.Wrap(v, 1, max, 1) != (v >= max ? 1 : v + 1)) bad++;
        Check("Wrap(n = 1) = the old step (bar.Value >= Maximum ? Minimum : Value + 1), every slider length 1 - 40", bad, 0);
        Check("Wrap: 3 frames from 38 of 40 -> 1; 85 from 1 of 40 -> 6", PlaybackClock.Wrap(38, 1, 40, 3) + " " + PlaybackClock.Wrap(1, 1, 40, 85), "1 6");
        Check("Classic's real rate: 33 ms rounded up to the system's timer ticks: 46.875 ms / 21.33 fps at 15.625 ms (Windows' default), 33 ms / 30.30 fps at 1 ms",
              string.Format(IC, "{0:0.###} {1:0.00} {2:0.###} {3:0.00}", PlaybackClock.ClassicPeriod(15.625), PlaybackClock.ClassicFps(15.625),
                            PlaybackClock.ClassicPeriod(1), PlaybackClock.ClassicFps(1)), "46.875 21.33 33 30.30");
        // 10 s of the old timer (one tick every 46.875 ms) against 10 s at 60 fps
        int classic = 0;
        c.Start(0);
        for (double ms = 46.875; ms <= 10000; ms += 46.875) classic += c.Tick((long)(ms * 10000));
        Check("Classic over 10 s at Windows' default resolution: 213 frames (0.36x the game's 600)", classic, 213);
        Check("the list's Classic entry", PlaybackClock.ClassicItem, "Classic (old timer, ~21 fps)");
    }

    // ---- 3. values and text ----------------------------------------------------------------------------------------------

    static string Parse(string s)
    {
        double f;
        bool cl;
        if (!PlaybackClock.TryParse(s, out f, out cl)) return "no";
        return cl ? "classic" : f.ToString("0.###", IC);
    }

    static void Values()
    {
        Check("typed / saved values", string.Join(" | ", new[] { "60", "60 fps (game speed)", "45", " 45,5 fps", "0.5", "5000", "Classic (old timer, ~21 fps)",
              "classic", "abc", "0", "", "-5" }.Select(Parse).ToArray()), "60 | 60 | 45 | 45.5 | 0.5 | 1000 | classic | classic | no | no | no | no");
        Check("the rate shown", string.Join(" | ", new double[] { 60, 30, 120, 1, 15, 45 }.Select(PlaybackClock.Describe).ToArray()),
              "60 fps (1.0×) | 30 fps (0.5×) | 120 fps (2.0×) | 1 fps (0.017×) | 15 fps (0.25×) | 45 fps (0.75×)");
        var c = new PlaybackClock(1000);
        Check("default: 60 fps, not Classic; its setting text", c.Fps + " " + c.Classic + " " + c.SettingText, "60 False 60");
        c.SetClassic();
        string a = c.SettingText;
        c.SetFps(45.5);
        Check("setting text: classic / 45.5", a + " " + c.SettingText, "classic 45.5");
        Check("the Speed list", string.Join(", ", PlaybackClock.Items()),
              "1 fps, 5 fps, 10 fps, 15 fps, 20 fps, 30 fps, 60 fps (game speed), 120 fps, Classic (old timer, ~21 fps)");
    }

    // ---- 4. the same frames at any speed -------------------------------------------------------------------------------

    static ACMDScript Compile(string text)
    {
        var s = new ACMDScript(0x1234);
        s.Serialize(text);
        return s;
    }

    static string Cmd(string name, params string[] set)
    {
        uint ident = ACMD_INFO.CMD_NAMES.First(kv => kv.Value == name).Key;
        var syn = new ACMDCommand(ident).ParamSyntax;
        var given = set.Select(x => x.Split('=')).ToDictionary(x => x[0], x => x[1]);
        return name + "(" + string.Join(", ", syn.Select(n => n.Trim() + "=" + (given.ContainsKey(n.Trim()) ? given[n.Trim()] : "0"))) + ")";
    }

    static string F(float v) { return v.ToString("0.####", IC); }
    static string V(float[] v) { return v == null ? "null" : string.Join(",", v.Select(F).ToArray()); }

    /// <summary>The slider positions a playback shows: ticks every tickMs (Classic: its 46.875 ms) for seconds of wall
    /// clock, from slider 1, through the viewer's own rule (PlaybackClock + Wrap); the frames moved in all.</summary>
    static List<int> Playback(double fps, bool classic, int count, double tickMs, double seconds, out long moved)
    {
        const long FQ = 10000000;
        var c = new PlaybackClock(FQ);
        if (classic) { c.SetClassic(); tickMs = PlaybackClock.ClassicPeriod(PlaybackClock.WindowsTimerResolution); }
        else c.SetFps(fps);
        c.Start(0);
        var shown = new List<int>();
        int pos = 1;
        moved = 0;
        for (double ms = tickMs; ms <= seconds * 1000 + 1e-6; ms += tickMs)
        {
            int n = c.Tick((long)Math.Round(ms * FQ / 1000));
            if (n <= 0) continue;
            moved += n;
            pos = PlaybackClock.Wrap(pos, 1, count, n);
            shown.Add(pos);
        }
        return shown;
    }

    static void SameFrames(string fxRoot)
    {
        // a move: two hitboxes from FRAME 3, one removed on 8, all on 14; the dummy 10 in front takes a hit (hitlag: the
        // attacker's stop goes on the timeline as with Show hitlag freeze); a sword trail between two moving points
        string text = string.Join("\n", new[] {
            "FRAME(Frames=3)",
            Cmd("Special_Hitbox", "ID=0", "Damage=14", "Angle=45", "KBG=90", "BKB=40", "Size=5", "Y=8", "Z=9", "Hitlag=1", "SDI=1", "Type=1", "Ground/Air=3"),
            Cmd("Special_Hitbox", "ID=1", "Damage=9", "Angle=70", "KBG=80", "BKB=30", "Size=3", "Y=12", "Z=4", "Hitlag=1", "SDI=1", "Type=1", "Ground/Air=3"),
            "FRAME(Frames=8)",
            "Remove_Hitbox(ID=1)",
            "FRAME(Frames=14)",
            "Remove_All_Hitboxes()",
            "FRAME(Frames=40)",
        });
        var frames = new HitboxRunner().Run(Compile(text).Commands, 40);
        var s = new DummySetup { Z = 10 };
        s.Calc.Target = new FighterAttributes { Name = "T", Weight = 100, Gravity = 0.09f, FallSpeed = 1.6f, Traction = 0.05f, Height = 16, Radius = 4 };
        s.Calc.TargetPercent = 80;
        var run = DummySim.Run(s, frames.Count, sf => sf > frames.Count ? new List<DummyHitbox>()
            : frames[sf - 1].Hitboxes.Select(h => new DummyHitbox { H = h, A = new[] { h.X, h.Y, h.Z }, B = new[] { h.X, h.Y, h.Z } }).ToList(),
            sf => sf <= frames.Count ? frames[sf - 1].Writes : null, sf => sf <= frames.Count && frames[sf - 1].Cleared);
        // the viewer's timeline with Show hitlag freeze (HitboxViewer.SetTimeline): {script frame, real frame}
        var timeline = new List<int[]>();
        int extra = 0;
        for (int sf = 1; sf <= frames.Count; sf++)
        {
            timeline.Add(new[] { sf, sf + extra });
            foreach (var st in run.AttackerStops)
                if (st[0] == sf && st[1] > 0)
                {
                    for (int k = 1; k <= st[1]; k++) timeline.Add(new[] { sf, sf + extra + k });
                    extra += st[1];
                }
        }
        Check("the test move: hits the dummy, the attacker's hitlag on the timeline", (run.Hits.Count > 0) + " " + (timeline.Count > frames.Count), "True True");
        var trail = new TrailData { Blur = 6, Fade = 4, StartFrame = 2, EndFrame = 20 };
        Func<int, float[][]> blade = g => new[] { new[] { 0f, 8f + (float)Math.Sin(g * 0.4), 2f + g * 0.3f }, new[] { 0f, 14f + (float)Math.Cos(g * 0.4), 9f + g * 0.2f } };
        // the particle effects (one EffectSim per effect, reused from shown frame to shown frame as Viewport.SimFor does)
        var fx = new List<EffectData>();
        Func<int, EffectAssets> assetsOf = null;
        if (fxRoot != null)
        {
            var lib = new EffectLibrary(fxRoot);
            string name = Path.GetFileName(fxRoot.TrimEnd('/', '\\'));
            int kind = Array.IndexOf(EffectLibrary.Kinds, name);
            int bank = 0x300 + Math.Max(0, kind);
            var found = new List<uint>();
            for (uint n = 0; n < 0x200 && found.Count < 4; n++)
            {
                uint id = ((uint)bank << 16) | n;
                var a = lib.AssetsFor(id);
                if (a == null || a.Emitters.Count == 0) continue;
                var t = new EffectSim(new EffectData { Index = 0, Id = id, StartFrame = 1, Size = 1, Follow = true }, a, 100000);
                t.StepTo(20, g => Mat4.Identity());
                if (t.ParticleCount > 0) found.Add(id);
            }
            int i = 0;
            foreach (uint id in found)
                fx.Add(new EffectData { Index = i, Id = id, StartFrame = 2 + 3 * i++, Size = 1.2f, Follow = true, Rate = i == 2 ? 0.5f : 1 });
            assetsOf = k => lib.AssetsFor(fx[k].Id);
            Check("fx: " + name + "'s bank 0x" + bank.ToString("X") + ": effects with particles found (" +
                  string.Join(" ", found.Select(x => "0x" + x.ToString("X8")).ToArray()) + ")", found.Count > 0, true);
        }
        Func<Dictionary<int, EffectSim>, int, string> state = (sims, pos) =>
        {
            int sf = timeline[pos - 1][0], real = timeline[pos - 1][1];
            var f = frames[sf - 1];
            var sb = new System.Text.StringBuilder();
            sb.Append(sf).Append('/').Append(real).Append(" anim ").Append(F(f.AnimFrame)).Append(" |");
            foreach (var h in f.Hitboxes) sb.Append(' ').Append(h.Id).Append(':').Append(F(h.Damage)).Append(':').Append(h.Angle).Append('@').Append(V(new[] { h.X, h.Y, h.Z }));
            var d = run.At(real);
            sb.Append(" | dummy ").Append(F(d.Z)).Append(',').Append(F(d.Y)).Append(' ').Append(F(d.Percent)).Append(' ').Append(d.Status)
              .Append(' ').Append(d.HitstunLeft).Append(d.Hitlag ? " hitlag" : "");
            var tr = TrailSim.Run(trail, f.GameFrame, blade);
            sb.Append(" | trail");
            foreach (var r in tr.Rows()) sb.Append(' ').Append(F(r.AX)).Append(',').Append(F(r.AY)).Append(',').Append(F(r.AZ)).Append('/').Append(F(r.U));
            for (int k = 0; k < fx.Count; k++)
            {
                EffectSim es;
                if (!sims.TryGetValue(k, out es)) sims[k] = es = new EffectSim(fx[k], assetsOf(k), 100000);
                es.StepTo(f.GameFrame, g => Mat4.TRS(new[] { 0f, 5f + g * 0.1f, 2f }, Mat4.EulerToQuat(0, g * 0.05f, 0), new[] { 1f, 1f, 1f }));
                sb.Append(" | fx").Append(k).Append(' ').Append(es.ParticleCount).Append(':');
                foreach (var e in es.Emitters) foreach (var q in e.Live) sb.Append(V(e.World(q))).Append(';');
            }
            return sb.ToString();
        };
        // the reference: every frame stepped one by one (the > button)
        var refSims = new Dictionary<int, EffectSim>();
        var reference = new string[timeline.Count + 1];
        for (int p = 1; p <= timeline.Count; p++) reference[p] = state(refSims, p);
        int particles = fx.Count == 0 ? 0 : reference.Skip(1).Sum(x => x.Split(';').Length - 1);
        Console.WriteLine("     (" + timeline.Count + " slider frames; " + particles + " particle places compared per pass)");
        var modes = PlaybackClock.Presets.Select(x => Tuple.Create(x, false)).ToList();
        modes.Add(Tuple.Create(45.0, false));
        modes.Add(Tuple.Create(1000.0, false));
        modes.Add(Tuple.Create(0.0, true));
        foreach (var m in modes)
            foreach (double tickMs in new[] { 15.625, 1.0 })
            {
                if (m.Item2 && tickMs != 15.625) continue;
                long moved;
                double secs = m.Item1 >= 120 ? 4 : m.Item1 <= 5 && !m.Item2 ? 12 : 6;
                var shown = Playback(m.Item1, m.Item2, timeline.Count, tickMs, secs, out moved);
                var sims = new Dictionary<int, EffectSim>();
                int bad = 0;
                string first = null;
                foreach (int p in shown)
                {
                    string got = state(sims, p);
                    if (got != reference[p]) { bad++; if (first == null) first = "slider " + p; }
                }
                long want = m.Item2 ? (long)Math.Floor(secs * 1000 / PlaybackClock.ClassicPeriod(PlaybackClock.WindowsTimerResolution) + 1e-9)
                                    : (long)Math.Floor(secs * m.Item1 + 1e-9);
                string label = m.Item2 ? "Classic" : m.Item1.ToString("0.##", IC) + " fps";
                Check(string.Format(IC, "{0}, ticks every {1} ms, {2} s: {3} frames moved, {4} shown (looping): each shown frame = the frame stepped to one by one{5}",
                      label, m.Item2 ? 46.875 : tickMs, secs, moved, shown.Count, first != null ? " (first difference at " + first + ")" : ""),
                      bad + " " + moved, "0 " + want);
            }
    }

    // ---- 5. the viewer itself ------------------------------------------------------------------------------------------

    static object Field(object o, string name)
    {
        return o.GetType().GetField(name, BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Public).GetValue(o);
    }

    static string ViewerState(Sm4shCommand.GUI.HitboxViewer hv)
    {
        var view = (Viewport)Field(hv, "view");
        var f = view.Frame;
        var sb = new System.Text.StringBuilder();
        sb.Append(((System.Windows.Forms.Label)Field(hv, "frameLabel")).Text).Append(" | ").Append(f.GameFrame).Append(' ').Append(F(view.AnimFrame));
        foreach (var h in f.Hitboxes) sb.Append(' ').Append(h.Id).Append(':').Append(F(h.Damage)).Append('@').Append(V(new[] { h.X, h.Y, h.Z }));
        var dr = (DummyRun)Field(hv, "dummyRun");
        if (dr != null)
        {
            var timeline = (List<int[]>)Field(hv, "timeline");
            var d = dr.At(timeline[hv.SliderValue - 1][1]);
            sb.Append(" | dummy ").Append(F(d.Z)).Append(',').Append(F(d.Y)).Append(' ').Append(d.Status);
        }
        foreach (var e in f.Effects)
        {
            var s = view.SimFor(e, f.GameFrame);
            if (s == null) continue;
            sb.Append(" | fx ").Append(e.Id.ToString("X")).Append(' ').Append(s.ParticleCount).Append(':');
            foreach (var em in s.Emitters) foreach (var q in em.Live) sb.Append(V(em.World(q))).Append(';');
        }
        sb.Append(" | ").Append(((System.Windows.Forms.TextBox)Field(hv, "results")).Text.GetHashCode());
        return sb.ToString();
    }

    static void Gui(string root, string anim)
    {
        Console.WriteLine("---- the viewer (" + root + ", " + anim + ")");
        try { File.Delete(Ini); } catch (Exception) { }
        var assets = FighterAssets.Load(FighterAssets.FindRoot(root));
        string body = Path.Combine(assets.Root, "script", "animcmd", "body");
        var game = new ACMDFile(Path.Combine(body, "game.bin"));
        var open = new List<KeyValuePair<string, IScriptCollection>> { new KeyValuePair<string, IScriptCollection>(Path.Combine(body, "game.bin"), game) };
        var src = new ViewerScripts(ViewerScripts.FolderFor(open), () => open);
        string file = assets.FindAnimation(anim);
        uint crc = assets.ScriptsFor(file).First(x => game.Scripts.ContainsKey(x));
        Func<Sm4shCommand.GUI.HitboxViewer> make = () =>
        {
            var v = new Sm4shCommand.GUI.HitboxViewer(assets, null, crc, anim, src.Getter("game"), src.Getter("effect"), null);
            v.SetOtherScripts(src.Getter("expression"), null, src.Getter("sound"), null);
            v.Show();
            System.Windows.Forms.Application.DoEvents();
            return v;
        };
        var hv = make();
        Check("viewer: default speed (no setting): 60, its label, a timer of 8 ms asked",
              hv.SpeedBoxText + " | " + hv.SpeedLabelText + " | " + hv.TimerIntervalUsed, "60 fps (game speed) | 60 fps (1.0×) | 8");
        Check("viewer: the dummy and a slider", (Field(hv, "dummyRun") != null) + " " + (hv.SliderCount > 10), "True True");
        Save(hv, "pb_viewer.png");
        // the frames stepped one by one
        int count = hv.SliderCount;
        var reference = new string[count + 1];
        for (int p = 1; p <= count; p++) { hv.SliderValue = p; reference[p] = ViewerState(hv); }
        const long FQ = 10000000;
        foreach (var mode in new[] { "60", "30", "120", "15", "45", "classic" })
        {
            Check("viewer: speed " + mode + " taken", hv.SetPlaybackSpeed(mode), true);
            hv.SliderValue = 1;
            long t0 = 1000000000L;
            // the viewer's own tick, clock in Stopwatch units (made up: the test's ticks every 15.625 ms; Classic's 46.875)
            long sw = System.Diagnostics.Stopwatch.Frequency;
            hv.StartPlaybackAt(t0);
            double step = hv.Playback.Classic ? 46.875 : 15.625, secs = 3;
            int bad = 0, shown = 0;
            long moved = 0;
            string first = null;
            for (double ms = step; ms <= secs * 1000 + 1e-6; ms += step)
            {
                int n = hv.PlaybackTick(t0 + (long)Math.Round(ms * sw / 1000));
                if (n == 0) continue;
                moved += n;
                shown++;
                if (ViewerState(hv) != reference[hv.SliderValue]) { bad++; if (first == null) first = " (first at slider " + hv.SliderValue + ")"; }
            }
            long want = hv.Playback.Classic ? (long)Math.Floor(secs * 1000 / 46.875) : (long)Math.Floor(secs * hv.Playback.Fps + 1e-9);
            Check(string.Format(IC, "viewer at {0}: {1} frames in {2} s ({3} shown), each = the frame stepped one by one{4}; interval {5}; label '{6}'",
                  mode, moved, secs, shown, first ?? "", hv.TimerIntervalUsed, hv.SpeedLabelText), bad + " " + moved, "0 " + want);
            if (mode == "classic")
            {
                Check("viewer: Classic is the old timer (33 ms), the list shows it", hv.TimerIntervalUsed + " | " + hv.SpeedBoxText, "33 | " + PlaybackClock.ClassicItem);
                Save(hv, "pb_viewer_classic.png");
            }
        }
        Check("viewer: the choice is saved (ViewerPlaybackFps)", Saved(), "classic");
        hv.Close();
        hv = make();
        Check("viewer: a new viewer starts in the saved Classic", hv.Playback.Classic + " " + hv.TimerIntervalUsed, "True 33");
        Check("viewer: a typed 24 fps", hv.SetPlaybackSpeed("24") + " | " + hv.SpeedBoxText + " | " + hv.SpeedLabelText + " | " +
              Saved(), "True | 24 fps | 24 fps (0.4×) | 24");
        Check("viewer: nonsense typed: refused, the speed kept", hv.SetPlaybackSpeed("fast") + " | " + hv.SpeedBoxText, "False | 24 fps");
        hv.SetPlaybackSpeed("60 fps (game speed)");
        hv.Close();
        try { File.Delete(Ini); } catch (Exception) { }
    }

    // Sm4shCommand.ini next to the exe (the app's settings): the saved speed
    static string Ini { get { return Path.Combine(System.Windows.Forms.Application.StartupPath, "Sm4shCommand.ini"); } }
    static string Saved()
    {
        if (!File.Exists(Ini)) return "-";
        foreach (var l in File.ReadAllLines(Ini))
            if (l.Split('=')[0].Trim() == "ViewerPlaybackFps") return l.Substring(l.IndexOf('=') + 1).Trim();
        return "-";
    }

    static void Save(System.Windows.Forms.Form f, string path)
    {
        f.Refresh();
        for (int i = 0; i < 40; i++) { System.Windows.Forms.Application.DoEvents(); System.Threading.Thread.Sleep(25); }
        var r = f.RectangleToScreen(f.ClientRectangle);      // (no window manager under Xvfb: the client area is the window)
        using (var bmp = new System.Drawing.Bitmap(r.Width, r.Height))
        {
            using (var gr = System.Drawing.Graphics.FromImage(bmp)) gr.CopyFromScreen(r.Location, System.Drawing.Point.Empty, r.Size);
            bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
        }
        Console.WriteLine("     (picture: " + Path.GetFullPath(path) + ")");
    }

    static int Main(string[] args)
    {
        var errors = new List<string>();
        ACMD_INFO.OverrideInfo(args[0], errors);
        Check("Events.cfg loads with no errors", string.Join("; ", errors), "");
        Func<string, string> arg = k => args.Skip(1).Where(a => a.StartsWith(k + "=")).Select(a => a.Substring(k.Length + 1)).FirstOrDefault();
        Console.WriteLine("---- 1. the frame advance");
        Exactness();
        Console.WriteLine("---- 2. Classic");
        Classic();
        Console.WriteLine("---- 3. values");
        Values();
        Console.WriteLine("---- 4. the same frames at any speed");
        SameFrames(arg("fx"));
        if (arg("gui") != null) Gui(arg("gui"), arg("anim") ?? "AttackS4S");
        Console.WriteLine($"{oks} ok, {fails} failed");
        return fails == 0 ? 0 : 1;
    }
}
