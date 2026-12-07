using System;
using System.Globalization;

namespace Sm4shCommand.Viewer
{
    /// <summary>
    /// v1.7.39: the Hitbox Viewer's playback speed: how many game frames a second of wall-clock time plays. 60 is the game's
    /// own speed (60 game frames = 1 second). The viewer's timer only asks "how many whole frames are due now?" on each tick:
    /// the answer comes from a clock (System.Diagnostics.Stopwatch in the viewer), not from counting ticks, so a WinForms
    /// Timer's coarse resolution (about 15.6 ms on Windows) doesn't change the speed: at 60 fps exactly N frames have been
    /// played after N / 60 seconds, a tick that comes late plays the frames it owes at once and the latest one is shown.
    /// Only the wall-clock speed changes: every frame is still the same game frame (the scripts, effects, trails and the
    /// dummy are worked out per game frame, whatever frames the screen skips).
    ///
    /// Classic: the playback of v1.7.38 and before, kept as it was: a WinForms Timer with Interval 33 that moves the
    /// slider one frame per tick. Its speed is whatever the timer gives: on Windows a 33 ms WM_TIMER comes every 3 system
    /// ticks of 15.625 ms (46.875 ms: about 21.3 frames a second, 0.36x the game) at the default timer resolution, every
    /// 33 - 34 ms (about 30 a second, 0.5x) while some program has raised the resolution to 1 ms; slower again when a
    /// frame takes longer than that to draw.
    /// </summary>
    public sealed class PlaybackClock
    {
        public const double GameFps = 60;
        public static readonly double[] Presets = { 1, 5, 10, 15, 20, 30, 60, 120 };
        public const double MinFps = 0.1, MaxFps = 1000;
        /// <summary>The old playback's timer interval (ms; one frame per tick).</summary>
        public const int ClassicInterval = 33;
        /// <summary>Windows' default timer resolution (ms): 64 ticks a second.</summary>
        public const double WindowsTimerResolution = 1000.0 / 64;
        /// <summary>The longest a late tick catches up (seconds): after a longer stall (a dialog, a slow frame) playback
        /// carries on from where it is instead of jumping ahead.</summary>
        public double CatchUpSeconds = 0.25;

        readonly long freq;
        long start, delivered;
        bool running;

        /// <summary>ticksPerSecond: the clock's units (Stopwatch.Frequency for Stopwatch.GetTimestamp()).</summary>
        public PlaybackClock(long ticksPerSecond)
        {
            if (ticksPerSecond <= 0) throw new ArgumentOutOfRangeException("ticksPerSecond");
            freq = ticksPerSecond;
            Fps = GameFps;
        }

        public double Fps { get; private set; }
        public bool Classic { get; private set; }
        public bool Running { get { return running; } }

        public void SetFps(double fps)
        {
            Classic = false;
            Fps = Clamp(fps);
        }

        public void SetClassic() { Classic = true; }

        public static double Clamp(double fps)
        {
            if (double.IsNaN(fps)) return GameFps;
            return Math.Max(MinFps, Math.Min(MaxFps, fps));
        }

        /// <summary>Starts counting from clock time now (play pressed, or the speed changed while playing).</summary>
        public void Start(long now)
        {
            start = now;
            delivered = 0;
            running = true;
        }

        public void Stop() { running = false; }

        /// <summary>The whole game frames to move on at clock time now (a timer tick): Classic, always 1 (one per tick, as
        /// before); else the frames due since Start (floor(elapsed x fps)) that haven't been given yet, at most
        /// CatchUpSeconds' worth (the rest of a long stall is dropped).</summary>
        public int Tick(long now)
        {
            if (!running) return 0;
            if (Classic) return 1;
            long due = FramesIn(now - start, Fps, freq);
            long n = due - delivered;
            if (n <= 0) return 0;
            long cap = Math.Max(1, (long)Math.Ceiling(Fps * CatchUpSeconds));
            if (n > cap)
            {
                start = now;            // behind by more than the catch-up: carry on from here
                delivered = 0;
                return (int)cap;
            }
            delivered = due;
            return (int)n;
        }

        /// <summary>floor(ticks / freq x fps): the whole frames in that much clock time (exact for whole tick counts).</summary>
        public static long FramesIn(long ticks, double fps, long freq)
        {
            if (ticks <= 0) return 0;
            return (long)Math.Floor(ticks * fps / freq + 1e-9);
        }

        /// <summary>The timer interval (ms) to ask for: Classic's 33; else about half a frame (so a tick comes at least
        /// once a frame), 1 - 50 ms. A WinForms Timer gives no better than the system's resolution (about 15.6 ms on
        /// Windows): fine, the clock decides how many frames a tick plays.</summary>
        public int TimerInterval
        {
            get { return Classic ? ClassicInterval : Math.Max(1, Math.Min(50, (int)(500 / Fps))); }
        }

        /// <summary>The slider position after moving n frames from value (min .. max), looping past the end as before
        /// (n = 1: the old step: max goes back to min).</summary>
        public static int Wrap(int value, int min, int max, int n)
        {
            int count = max - min + 1;
            if (count <= 1) return min;
            long v = Math.Max(0, Math.Min(count - 1, value - min));
            v = ((v + n) % count + count) % count;
            return min + (int)v;
        }

        /// <summary>The time between the old timer's ticks (ms) at a system timer resolution (ms; 0: exact): 33 ms rounded
        /// up to a whole number of the system's ticks, as Windows does with WM_TIMER.</summary>
        public static double ClassicPeriod(double resolution)
        {
            if (resolution <= 0) return ClassicInterval;
            return Math.Ceiling(ClassicInterval / resolution - 1e-9) * resolution;
        }

        /// <summary>The old playback's frames a second at a system timer resolution (ms): 21.33 at Windows' default 15.625,
        /// 30.30 at 1 ms.</summary>
        public static double ClassicFps(double resolution) { return 1000 / ClassicPeriod(resolution); }

        /// <summary>The Speed list's Classic entry (its rate at Windows' default timer resolution).</summary>
        public static readonly string ClassicItem = string.Format(CultureInfo.InvariantCulture, "Classic (old timer, ~{0:0} fps)",
                                                                  ClassicFps(WindowsTimerResolution));

        /// <summary>A speed's entry in the Speed list: "30 fps", "60 fps (game speed)".</summary>
        public static string Item(double fps)
        {
            string t = fps.ToString("0.###", CultureInfo.InvariantCulture) + " fps";
            return fps == GameFps ? t + " (game speed)" : t;
        }

        /// <summary>The Speed list: the presets (60 the game's speed), then Classic; any other value can be typed.</summary>
        public static string[] Items()
        {
            var l = new System.Collections.Generic.List<string>();
            foreach (double f in Presets) l.Add(Item(f));
            l.Add(ClassicItem);
            return l.ToArray();
        }

        /// <summary>"60 fps (1.0×)": the speed and its multiple of the game's.</summary>
        public static string Describe(double fps)
        {
            var ic = CultureInfo.InvariantCulture;
            return fps.ToString("0.##", ic) + " fps (" + (fps / GameFps).ToString("0.0##", ic) + "×)";
        }

        /// <summary>The setting's text: "classic" or the frames a second ("60", "45.5").</summary>
        public string SettingText { get { return Classic ? "classic" : Fps.ToString("0.###", CultureInfo.InvariantCulture); } }

        /// <summary>Reads a setting / a typed value: "classic" (any text starting with it), else its leading number
        /// ("45", "45 fps", "60 fps (game speed)"; "," as a decimal point too). False when there's no number.</summary>
        public static bool TryParse(string text, out double fps, out bool classic)
        {
            fps = GameFps;
            classic = false;
            if (text == null) return false;
            string t = text.Trim();
            if (t.StartsWith("classic", StringComparison.OrdinalIgnoreCase)) { classic = true; return true; }
            int i = 0;
            while (i < t.Length && (char.IsDigit(t[i]) || t[i] == '.' || t[i] == ',')) i++;
            double v;
            if (i == 0 || !double.TryParse(t.Substring(0, i).Replace(',', '.'), NumberStyles.Float, CultureInfo.InvariantCulture, out v) || v <= 0)
                return false;
            fps = Clamp(v);
            return true;
        }
    }
}
