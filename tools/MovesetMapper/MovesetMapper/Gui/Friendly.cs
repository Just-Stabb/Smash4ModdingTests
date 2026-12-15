using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The friendly pages' look (v0.5.0): big text and buttons, plain colours for "how sure".</summary>
    public static class Ui
    {
        static readonly FontFamily Family = SystemFonts.DefaultFont.FontFamily;
        public static readonly Font Text = new Font(Family, 10f), Bold = new Font(Family, 10f, FontStyle.Bold),
                                    Big = new Font(Family, 11.5f), BigBold = new Font(Family, 11.5f, FontStyle.Bold),
                                    Title = new Font(Family, 16f, FontStyle.Bold), Small = new Font(Family, 8.5f),
                                    Huge = new Font(Family, 26f, FontStyle.Bold);
        public static readonly Color Good = Color.FromArgb(40, 150, 70), Medium = Color.FromArgb(214, 140, 20),
                                     Low = Color.FromArgb(200, 75, 60), Keep = Color.FromArgb(95, 110, 140),
                                     Accent = Color.FromArgb(35, 105, 200), Muted = Color.FromArgb(100, 106, 118),
                                     Page = Color.FromArgb(246, 247, 250), Card = Color.White, Line = Color.FromArgb(214, 219, 228),
                                     Picked = Color.FromArgb(225, 238, 255), Hover = Color.FromArgb(240, 245, 252),
                                     Same = Color.FromArgb(20, 130, 140);     // (v0.5.2) "the same as Stand off": another set's move

        public static Color LevelColor(string level)
        {
            switch (level)
            {
                case "high": return Good;
                case "medium": return Medium;
                case "low": return Low;
                default: return Keep;
            }
        }

        /// <summary>"Very likely" / "Maybe" / "Unsure" / "You choose" / "No good match": how sure the suggestion is, in words.</summary>
        public static string LevelWords(string level)
        {
            switch (level)
            {
                case "high": return "Very likely";
                case "medium": return "Maybe";
                case "low": return "Unsure";
                case "choose": return "You choose";
                default: return "No good match";
            }
        }

        public static Button BigButton(string text, Color? back = null, string tip = null)
        {
            var b = new Button { Text = text, AutoSize = true, Font = BigBold, Padding = new Padding(12, 6, 12, 6), MinimumSize = new Size(120, 42),
                                 Margin = new Padding(4), UseVisualStyleBackColor = back == null };
            if (back != null)
            {
                b.BackColor = back.Value; b.ForeColor = Color.White; b.FlatStyle = FlatStyle.Flat; b.FlatAppearance.BorderSize = 0;
                b.EnabledChanged += (s, e) => { b.BackColor = b.Enabled ? back.Value : Color.FromArgb(200, 204, 212); };
            }
            if (tip != null) Tips.SetToolTip(b, tip);
            return b;
        }

        public static Label Heading(string text) { return new Label { Text = text, AutoSize = true, Font = Title, Margin = new Padding(4, 8, 4, 4) }; }
        public static Label Words(string text, Font f = null, Color? c = null)
        {
            return new Label { Text = text, AutoSize = true, Font = f ?? Text, ForeColor = c ?? Color.FromArgb(40, 44, 52), Margin = new Padding(4, 4, 4, 4) };
        }

        /// <summary>One tooltip component for every friendly page (long delay off: it shows at once).</summary>
        public static readonly ToolTip Tips = new ToolTip { AutoPopDelay = 15000, InitialDelay = 350, ReshowDelay = 100, ShowAlways = true };
        public static T Tip<T>(T c, string text) where T : Control { Tips.SetToolTip(c, text); return c; }

        /// <summary>Text cut to a width with "...".</summary>
        public static void DrawText(Graphics g, string s, Font f, Color c, RectangleF r, bool center = false)
        {
            using (var sf = new StringFormat { Trimming = StringTrimming.EllipsisCharacter, FormatFlags = StringFormatFlags.NoWrap, LineAlignment = StringAlignment.Near,
                                               Alignment = center ? StringAlignment.Center : StringAlignment.Near })
            using (var b = new SolidBrush(c))
                g.DrawString(s ?? "", f, b, r, sf);
        }

        public static void Pill(Graphics g, string s, Font f, Color back, float x, float y, out float width)
        {
            var sz = g.MeasureString(s, f);
            width = sz.Width + 10;
            using (var b = new SolidBrush(back)) g.FillRectangle(b, x, y, width, sz.Height + 2);
            g.DrawString(s, f, Brushes.White, x + 5, y + 1);
        }
    }

    /// <summary>The rendered preview frames (thumbnails) of the clip gallery and the review list, kept so they play smoothly:
    /// a picture is rendered once (Core.Renderer, on the UI thread, a few a tick: Pump) and kept while the cache is under
    /// its memory budget (the least recently shown go first). Pages ask for what they show (Want) while they paint; a
    /// picture not rendered yet is drawn as the nearest one that is.</summary>
    public class ThumbCache
    {
        class Entry { public string Key; public Bitmap Image; public long Bytes; }
        class Request { public string Key; public int Priority; public long Order; public Func<Bitmap> Render; public Control Owner; }

        readonly Dictionary<string, LinkedListNode<Entry>> map = new Dictionary<string, LinkedListNode<Entry>>(StringComparer.Ordinal);
        readonly LinkedList<Entry> lru = new LinkedList<Entry>();
        readonly Dictionary<string, Request> wanted = new Dictionary<string, Request>(StringComparer.Ordinal);
        long order;
        public long Budget = 160L << 20;
        public long Bytes { get; private set; }
        public int Count { get { return map.Count; } }
        public int Waiting { get { return wanted.Count; } }
        /// <summary>Pictures rendered and the time they took (for the speed report and the tests).</summary>
        public int Rendered { get; private set; }
        public double RenderMs { get; private set; }
        public int Evicted { get; private set; }
        public int Failures { get; private set; }

        public Bitmap Get(string key)
        {
            LinkedListNode<Entry> n;
            if (!map.TryGetValue(key, out n)) return null;
            lru.Remove(n);
            lru.AddFirst(n);
            return n.Value.Image;
        }

        public bool Has(string key) { return map.ContainsKey(key); }

        /// <summary>Asks for a picture (lower priority first; among equals, the last asked first: what was just shown).</summary>
        public void Want(string key, int priority, Control owner, Func<Bitmap> render)
        {
            if (map.ContainsKey(key)) return;
            Request r;
            if (wanted.TryGetValue(key, out r)) { r.Priority = Math.Min(r.Priority, priority); r.Order = ++order; return; }
            wanted[key] = new Request { Key = key, Priority = priority, Order = ++order, Render = render, Owner = owner };
        }

        /// <summary>Forgets an owner's requests (a page that scrolled: it asks again for what it now shows).</summary>
        public void Drop(Control owner)
        {
            foreach (var k in wanted.Where(kv => kv.Value.Owner == owner).Select(kv => kv.Key).ToList()) wanted.Remove(k);
        }

        /// <summary>Renders what is wanted for up to `ms` milliseconds (at least one picture); the owners are repainted.
        /// The number rendered.</summary>
        public int Pump(double ms)
        {
            if (wanted.Count == 0) return 0;
            var sw = Stopwatch.StartNew();
            var owners = new HashSet<Control>();
            int n = 0;
            foreach (var r in wanted.Values.OrderBy(x => x.Priority).ThenByDescending(x => x.Order).ToList())
            {
                if (n > 0 && sw.Elapsed.TotalMilliseconds >= ms) break;
                wanted.Remove(r.Key);
                var t0 = sw.Elapsed.TotalMilliseconds;
                Bitmap b = null;
                try { b = r.Render(); }
                catch (Exception) { Failures++; }
                RenderMs += sw.Elapsed.TotalMilliseconds - t0;
                Rendered++;
                n++;
                if (b != null) Put(r.Key, b);
                if (r.Owner != null) owners.Add(r.Owner);
            }
            foreach (var o in owners) if (!o.IsDisposed) o.Invalidate();
            return n;
        }

        /// <summary>Renders everything wanted (the tests and the speed report).</summary>
        public int PumpAll() { int n = 0; while (wanted.Count > 0) n += Pump(1000); return n; }

        void Put(string key, Bitmap b)
        {
            LinkedListNode<Entry> old;
            if (map.TryGetValue(key, out old)) { Bytes -= old.Value.Bytes; lru.Remove(old); old.Value.Image.Dispose(); }
            var e = new Entry { Key = key, Image = b, Bytes = (long)b.Width * b.Height * 4 };
            map[key] = lru.AddFirst(e);
            Bytes += e.Bytes;
            while (Bytes > Budget && lru.Count > 1)
            {
                var last = lru.Last;
                lru.RemoveLast();
                map.Remove(last.Value.Key);
                Bytes -= last.Value.Bytes;
                last.Value.Image.Dispose();
                Evicted++;
            }
        }

        public void Clear()
        {
            foreach (var e in lru) e.Image.Dispose();
            lru.Clear();
            map.Clear();
            wanted.Clear();
            Bytes = 0;
        }

        // ------------------------------------------------------------ what a picture is
        public static double Yaw = -35, Pitch = 8;

        public static Bitmap Draw(RScene sc, int w, int h, Color back)
        {
            var cam = new Camera { Yaw = Yaw, Pitch = Pitch };
            Vec3 lo, hi;
            if (sc.FitBounds(out lo, out hi)) cam.Fit(lo, hi, w, h, 0.9);
            return Renderer.Draw(sc, cam, w, h, new Renderer.Options { Grid = false, Labels = false, Hitboxes = false, Effects = false, Background = back.ToArgb() });
        }

        /// <summary>A source clip at a frame: the converted model (or its skeleton), the camera fitted to the whole clip.</summary>
        public static Bitmap ClipFrame(Project p, string source, string clip, double frame, int w, int h, Color back)
        {
            return Draw(p.SourceScene(source, clip, frame), w, h, back);
        }

        /// <summary>A base fighter's slot at a motion frame.</summary>
        public static Bitmap BaseFrame(BaseFighter b, SlotInfo s, float frame, int w, int h, Color back)
        {
            return Draw(b.Scene(s, frame), w, h, back);
        }

        /// <summary>The frames a card's loop shows: at most `max`, evenly over the clip.</summary>
        public static int[] Samples(int frames, int max)
        {
            frames = Math.Max(1, frames);
            int step = Math.Max(1, (int)Math.Ceiling(frames / (double)max));
            var o = new List<int>();
            for (int f = 0; f < frames; f += step) o.Add(f);
            return o.ToArray();
        }
    }

    /// <summary>A strip under a big preview: the frames, the hit frames in red and where the playhead is.</summary>
    public class FrameStrip : Control
    {
        public int Frames = 1;
        public double Current;
        public readonly List<double[]> Hits = new List<double[]>();
        /// <summary>(v0.5.1) Stand Rush windows: a blue band under the bar.</summary>
        public readonly List<double[]> Rush = new List<double[]>();
        public string Caption = "";
        public event Action<double> Scrubbed;

        public FrameStrip()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true);
            Height = 34;
            Font = Ui.Small;
        }

        float X(double f) { return 6 + (float)((Width - 12) * (Frames <= 1 ? 0 : Math.Max(0, Math.Min(Frames - 1, f)) / (Frames - 1))); }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Ui.Page);
            float y = 4, hgt = 12;
            using (var b = new SolidBrush(Color.FromArgb(205, 212, 224))) g.FillRectangle(b, 6, y, Width - 12, hgt);
            foreach (var h in Hits)
            {
                float a = X(h[0]), z = X(double.IsInfinity(h[1]) ? Frames - 1 : h[1]);
                using (var b = new SolidBrush(Color.FromArgb(220, 60, 50))) g.FillRectangle(b, a - 1, y, Math.Max(3, z - a + 2), hgt);
            }
            foreach (var h in Rush)
            {
                float a = X(h[0]), z = X(double.IsInfinity(h[1]) ? Frames - 1 : h[1]);
                using (var b = new SolidBrush(Color.FromArgb(60, 110, 220))) g.FillRectangle(b, a - 1, y + hgt - 4, Math.Max(3, z - a + 2), 4);
            }
            float px = X(Current);
            g.FillRectangle(Brushes.Black, px - 1, y - 2, 3, hgt + 4);
            Ui.DrawText(g, Caption, Font, Ui.Muted, new RectangleF(4, y + hgt + 2, Width - 8, 14));
        }

        protected override void OnMouseDown(MouseEventArgs e) { Scrub(e.X); }
        protected override void OnMouseMove(MouseEventArgs e) { if (e.Button == MouseButtons.Left) Scrub(e.X); }
        void Scrub(int x)
        {
            double f = Frames <= 1 ? 0 : Math.Max(0, Math.Min(Frames - 1, (x - 6) / (double)Math.Max(1, Width - 12) * (Frames - 1)));
            if (Scrubbed != null) Scrubbed(Math.Round(f));
        }
    }

    /// <summary>One clip in a big view that plays by itself (the gallery's preview, the review's "Your clip"): the model
    /// in the clip, its hitboxes on the hit frames, a frame strip under it. Orbit / zoom as the Moveset tab's views.</summary>
    public class ClipPlayer : UserControl
    {
        public readonly ModelView View = new ModelView { Dock = DockStyle.Fill };
        public readonly FrameStrip Strip = new FrameStrip { Dock = DockStyle.Bottom };
        public readonly Label Caption = new Label { Dock = DockStyle.Top, Height = 24, Font = Ui.BigBold, TextAlign = ContentAlignment.MiddleLeft, AutoEllipsis = true };
        Project project;
        string source, clip;
        int frames = 1;
        double fps = 30;
        List<HitboxData> boxes = new List<HitboxData>();
        public double Frame { get; private set; }
        /// <summary>Set by the owner instead of the clock (the review syncs the two views): the frame to show next.</summary>
        public bool Paused;

        public ClipPlayer()
        {
            Controls.Add(View);
            Controls.Add(Strip);
            Controls.Add(Caption);
            View.Options.Grid = true;
            View.Options.Labels = false;
            View.SetAngles(ThumbCache.Yaw, ThumbCache.Pitch, false);
            Strip.Scrubbed += f => { Paused = true; Show(f); };
        }

        public string Source { get { return source; } }
        public string Clip { get { return clip; } }
        public int Frames { get { return frames; } }

        /// <summary>(v0.5.1) Called on every frame shown with the scene before it is drawn (the review adds the slot's
        /// parts: a Stand, a borrowed move).</summary>
        public Action<RScene> Decorate;
        string entry;
        public string Entry { get { return entry; } }

        public void SetClip(Project p, string src, string clipName, string caption) { SetClip(p, src, clipName, caption, null); }

        /// <summary>`rateEntry`: the clip's rate data set (its PRM entry) whose hits / hitboxes / Stand Rush it shows; null:
        /// its first.</summary>
        public void SetClip(Project p, string src, string clipName, string caption, string rateEntry)
        {
            project = p;
            source = src;
            clip = clipName;
            entry = rateEntry;
            Caption.Text = caption ?? "";
            var c = src == null ? null : p.Clip(src, clipName);
            frames = c == null ? 1 : Math.Max(1, c.Frames);
            fps = c == null || c.Fps <= 0 ? 30 : c.Fps;
            var sets = src == null ? new List<RateSet>() : p.RateSets(src);
            var set = sets.FirstOrDefault(x => rateEntry != null && x.Entry == rateEntry) ?? sets.FirstOrDefault();
            boxes = set == null ? new List<HitboxData>() : set.Hitboxes;
            Strip.Frames = frames;
            Strip.Hits.Clear();
            Strip.Rush.Clear();
            if (set != null) { Strip.Hits.AddRange(set.Hits); Strip.Rush.AddRange(set.StandRush); }
            Frame = -1;
            Show(0);
        }

        /// <summary>Plays on: the frame at `seconds` since the clip started, looping.</summary>
        public void Tick(double seconds)
        {
            if (Paused || source == null) return;
            double f = Math.Floor(seconds * fps) % frames;
            if (f != Frame) Show(f);
        }

        public void Show(double f)
        {
            Frame = f;
            if (project == null || source == null) { View.SetScene(new RScene()); return; }
            var sc = project.SourceScene(source, clip, f);
            try { sc.Hitboxes.AddRange(project.SourceHitboxes(source, clip, f, boxes)); } catch (Exception) { }
            if (Decorate != null) { try { Decorate(sc); } catch (Exception ex) { sc.Notes.Add(ex.Message); } }
            View.SetScene(sc);
            Strip.Current = f;
            Strip.Caption = string.Format("frame {0} of {1}{2}{3}", (int)f + 1, frames, Strip.Hits.Count > 0 ? "   (red: it hits)" : "", Strip.Rush.Count > 0 ? "   (blue: Stand Rush)" : "");
            Strip.Invalidate();
        }
    }
}
