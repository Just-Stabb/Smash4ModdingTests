using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>A clip's frames on a line: the used range (first .. last, dragged by its two handles), the frame a
    /// click or drag shows, and the slot's timing drawn on it: the rate segments (shaded by rate, a marker at each change),
    /// a tick for every game frame (dense where the motion is slow), the hit frames (bars), the playhead at the source frame
    /// the current game frame samples (fractional) and a readout with the game frame.</summary>
    public class Timeline : Control
    {
        int frames = 1, first, last, current;
        int drag = -1;                       // 0 first, 1 last, 2 current

        public event EventHandler RangeChanged, CurrentChanged;
        /// <summary>Left / Right / Home / End: "back", "forward", "home", "end" (a game frame each).</summary>
        public event Action<string> Seek;

        /// <summary>The source frame the current game frame shows (NaN: not in this clip's piece; the playhead is drawn at
        /// Current then only when there is no timing at all).</summary>
        public double Playhead = double.NaN;
        /// <summary>The rate segments in this clip's frames: (from, to (exclusive), rate).</summary>
        public readonly List<double[]> Segments = new List<double[]>();
        /// <summary>The frames where a rate row starts (markers).</summary>
        public readonly List<double> Changes = new List<double>();
        /// <summary>The clip frame each game frame samples (one tick each).</summary>
        public readonly List<double> GameTicks = new List<double>();
        /// <summary>Hit frames: (first, last) clip frames, and a label (the game frames).</summary>
        public readonly List<Tuple<double, double, string>> Hits = new List<Tuple<double, double, string>>();
        /// <summary>The base fighter's hit frames (its game script's hitboxes), at the same point of the slot: (first, last)
        /// in the timeline's frames, and a label; blue bars under the clip's.</summary>
        public readonly List<Tuple<double, double, string>> BaseHits = new List<Tuple<double, double, string>>();
        /// <summary>(v0.4.0) The base fighter's effects (its effect calls and sword trails), as its hit frames are: (first, last)
        /// in the timeline's frames and a label; violet bars under the base's hit bars.</summary>
        public readonly List<Tuple<double, double, string>> Effects = new List<Tuple<double, double, string>>();
        /// <summary>(v0.4.0) The real frames (1-based: the in-game frame) on the timeline: (timeline frame, real frame), one a
        /// game frame; every few of them numbered under the ticks.</summary>
        public readonly List<Tuple<double, int>> RealLabels = new List<Tuple<double, int>>();
        /// <summary>(v0.4.0) What a hovered frame is (the tooltip's first lines): timeline frame -> text; null: none.</summary>
        public Func<int, string> Describe;
        /// <summary>The tooltip's last lines (what the timeline shows).</summary>
        public string Hint = "";
        readonly ToolTip hover = new ToolTip { AutoPopDelay = 20000, InitialDelay = 300, ReshowDelay = 100 };
        int hovered = -2;
        /// <summary>Cancel frames: clip frame and the op (set / add / sub), small green ticks.</summary>
        public readonly List<Tuple<double, string>> Cancels = new List<Tuple<double, string>>();
        /// <summary>The readout (bottom right): the game frame and the source frame; null: "frame N / M".</summary>
        public string Readout;

        public Timeline()
        {
            DoubleBuffered = true;
            SetStyle(ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            Height = 124;
            BackColor = SystemColors.Window;
        }

        public int Frames { get { return frames; } set { frames = Math.Max(1, value); Clamp(); Invalidate(); } }
        public int First { get { return first; } set { first = value; Clamp(); Invalidate(); } }
        public int Last { get { return last; } set { last = value; Clamp(); Invalidate(); } }
        public int Current { get { return current; } set { current = value; Clamp(); Invalidate(); } }
        public bool RangeEnabled = true;

        void Clamp()
        {
            first = Math.Max(0, Math.Min(first, frames - 1));
            last = Math.Max(first, Math.Min(last, frames - 1));
            current = Math.Max(0, Math.Min(current, frames - 1));
        }

        const int Pad = 12;
        public float X(double f) { return Pad + (float)((Width - 2 * Pad) * (frames <= 1 ? 0 : Math.Max(0, Math.Min(frames - 1, f)) / (frames - 1))); }
        int FrameAt(int x) { return frames <= 1 ? 0 : (int)Math.Round((x - Pad) * (frames - 1) / (double)Math.Max(1, Width - 2 * Pad)); }

        /// <summary>A rate's colour: grey at 1, orange faster, blue slower, deeper the further from 1.</summary>
        public static Color RateColor(double rate)
        {
            double k = Math.Min(1, Math.Abs(Math.Log(Math.Max(1e-6, rate), 2)) / 2);
            Color c = rate > 1 ? Color.FromArgb(240, 140, 30) : Color.FromArgb(60, 120, 220);
            int a = rate == 1 ? 50 : (int)(70 + 150 * k);
            return Math.Abs(rate - 1) < 1e-9 ? Color.FromArgb(a, 150, 150, 150) : Color.FromArgb(a, c);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(BackColor);
            int y = 22;
            using (var axis = new Pen(Color.FromArgb(150, 150, 150)))
                g.DrawLine(axis, X(0), y, X(frames - 1), y);
            int step = frames <= 20 ? 1 : frames <= 60 ? 5 : frames <= 200 ? 10 : frames <= 600 ? 50 : 100;
            using (var tick = new Pen(Color.FromArgb(170, 170, 170)))
            using (var f = new Font(Font.FontFamily, 7f))
                for (int k = 0; k < frames; k += step)
                {
                    bool big = k % (step * (step == 1 ? 5 : 2)) == 0;
                    g.DrawLine(tick, X(k), y - (big ? 5 : 3), X(k), y + (big ? 5 : 3));
                    if (big) g.DrawString(k.ToString(), f, Brushes.Gray, X(k) - 6, y + 7);
                }
            if (RangeEnabled)
            {
                using (var b = new SolidBrush(Color.FromArgb(110, 70, 140, 220)))
                    g.FillRectangle(b, X(first), y - 7, Math.Max(2, X(last) - X(first)), 14);
                foreach (var h in new[] { first, last })
                {
                    var pts = new[] { new PointF(X(h), y - 8), new PointF(X(h) - 6, y - 18), new PointF(X(h) + 6, y - 18) };
                    g.FillPolygon(Brushes.SteelBlue, pts);
                }
                using (var f = new Font(Font.FontFamily, 7.5f, FontStyle.Bold))
                {
                    g.DrawString(first.ToString(), f, Brushes.SteelBlue, X(first) - 18, 0);
                    float lw = g.MeasureString(last.ToString(), f).Width;
                    g.DrawString(last.ToString(), f, Brushes.SteelBlue, Math.Min(X(last) + 6, Width - lw - 1), 0);
                }
            }
            // the rates: a band under the axis, a marker at each change, a tick per game frame
            int ry = y + 20;
            using (var f = new Font(Font.FontFamily, 7f))
                foreach (var sg in Segments)
                {
                    float x0 = X(sg[0]), x1 = Math.Max(x0 + 1, sg[1] > frames - 1 ? X(frames - 1) + 1 : X(sg[1]));
                    using (var b = new SolidBrush(RateColor(sg[2])))
                        g.FillRectangle(b, x0, ry, x1 - x0, 10);
                    string t = "x" + sg[2].ToString("0.###", System.Globalization.CultureInfo.InvariantCulture);
                    string t2 = sg.Length > 3 && sg[3] > 0 ? t + " from f" + sg[3].ToString("0", System.Globalization.CultureInfo.InvariantCulture) : t;
                    if (x1 - x0 > g.MeasureString(t2, f).Width + 2) g.DrawString(t2, f, Brushes.Black, x0 + 1, ry - 1);
                    else if (x1 - x0 > g.MeasureString(t, f).Width + 2) g.DrawString(t, f, Brushes.Black, x0 + 1, ry - 1);
                }
            foreach (var c in Changes)
                g.FillPolygon(Brushes.DarkOrange, new[] { new PointF(X(c), ry - 1), new PointF(X(c) - 4, ry - 6), new PointF(X(c) + 4, ry - 6) });
            using (var p = new Pen(Color.FromArgb(120, 60, 60, 60)))
                foreach (var t in GameTicks) g.DrawLine(p, X(t), ry + 11, X(t), ry + 15);
            // the real frames: every few numbered (purple), as the frame boxes count them (1 = the first)
            if (RealLabels.Count > 0)
                using (var f = new Font(Font.FontFamily, 6.5f))
                using (var p = new Pen(Color.FromArgb(150, 120, 60, 160)))
                using (var b = new SolidBrush(Color.FromArgb(120, 60, 160)))
                {
                    float wmax = g.MeasureString(RealLabels[RealLabels.Count - 1].Item2.ToString(), f).Width + 4;
                    int every = 1;
                    foreach (var k in new[] { 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000 })
                    {
                        every = k;
                        int n = RealLabels.Count(r => r.Item2 % k == 0 || r.Item2 == 1);
                        if (n * wmax < Width - 2 * Pad) break;
                    }
                    float lastX = -1000;
                    foreach (var r in RealLabels)
                    {
                        if (r.Item2 % every != 0 && r.Item2 != 1) continue;
                        float x = X(r.Item1);
                        if (x - lastX < wmax) continue;
                        g.DrawLine(p, x, ry + 11, x, ry + 17);
                        g.DrawString(r.Item2.ToString(), f, b, x - 3, ry + 16);
                        lastX = x;
                    }
                }
            // the hit frames
            using (var b = new SolidBrush(Color.FromArgb(200, 220, 30, 30)))
            using (var f = new Font(Font.FontFamily, 6.5f))
                foreach (var h in Hits)
                {
                    float x0 = X(h.Item1), x1 = Math.Max(x0 + 3, X(h.Item2));
                    g.FillRectangle(b, x0, ry + 27, x1 - x0, 5);
                    if (!string.IsNullOrEmpty(h.Item3)) g.DrawString(h.Item3, f, Brushes.Firebrick, x0, ry + 32);
                }
            using (var b = new SolidBrush(Color.FromArgb(200, 40, 90, 220)))
            using (var f = new Font(Font.FontFamily, 6.5f))
                foreach (var h in BaseHits)
                {
                    float x0 = X(h.Item1), x1 = Math.Max(x0 + 3, X(h.Item2));
                    g.FillRectangle(b, x0, ry + 43, x1 - x0, 5);
                    if (!string.IsNullOrEmpty(h.Item3)) g.DrawString(h.Item3, f, Brushes.RoyalBlue, x0, ry + 48);
                }
            using (var b = new SolidBrush(Color.FromArgb(200, 150, 70, 200)))
            using (var tb = new SolidBrush(Color.FromArgb(120, 50, 150)))
            using (var f = new Font(Font.FontFamily, 6.5f))
            {
                // the bars on one line, each label where the one before has ended (else left out: the tooltip names them)
                float end = -1000;
                foreach (var h in Effects.OrderBy(x => x.Item1))
                {
                    float x0 = X(h.Item1), x1 = Math.Max(x0 + 3, X(h.Item2));
                    g.FillRectangle(b, x0, ry + 58, x1 - x0, 4);
                    string t = h.Item3 ?? "";
                    float tw = t.Length == 0 ? 0 : g.MeasureString(t, f).Width;
                    if (tw > 0 && x0 >= end) { g.DrawString(t, f, tb, x0, ry + 61); end = x0 + tw + 2; }
                }
            }
            using (var p = new Pen(Color.ForestGreen, 2))
            using (var f = new Font(Font.FontFamily, 6.5f))
                foreach (var c in Cancels)
                {
                    g.DrawLine(p, X(c.Item1), ry - 8, X(c.Item1), ry - 2);
                    if (!string.IsNullOrEmpty(c.Item2)) g.DrawString(c.Item2, f, Brushes.ForestGreen, X(c.Item1) + 1, ry - 13);
                }
            double head = double.IsNaN(Playhead) ? (Segments.Count == 0 && GameTicks.Count == 0 ? current : double.NaN) : Playhead;
            if (!double.IsNaN(head))
                using (var p = new Pen(Color.OrangeRed, 2))
                    g.DrawLine(p, X(head), y - 10, X(head), ry + 16);
            using (var f = new Font(Font.FontFamily, 7.5f))
            {
                string r = Readout ?? "frame " + current + " / " + (frames - 1);
                float w = g.MeasureString(r, f).Width;
                using (var bg = new SolidBrush(Color.FromArgb(230, BackColor)))
                    g.FillRectangle(bg, Width - w - 6, Height - 14, w + 6, 14);
                g.DrawString(r, f, Brushes.OrangeRed, Width - w - 4, Height - 13);
            }
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            Focus();
            if (RangeEnabled && Math.Abs(e.X - X(first)) <= 6 && e.Y < 26) drag = 0;
            else if (RangeEnabled && Math.Abs(e.X - X(last)) <= 6 && e.Y < 26) drag = 1;
            else drag = 2;
            DragTo(e.X, true);
        }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            if (drag >= 0) { DragTo(e.X, false); return; }
            int f = Math.Max(0, Math.Min(frames - 1, FrameAt(e.X)));
            if (f == hovered) return;
            hovered = f;
            hover.SetToolTip(this, TipAt(f));
        }

        protected override void OnMouseLeave(EventArgs e) { hovered = -2; base.OnMouseLeave(e); }

        /// <summary>The hover tip at a timeline frame: what it is (Describe) and the timeline's hint.</summary>
        public string TipAt(int f)
        {
            string d = null;
            try { d = Describe != null ? Describe(f) : null; } catch (Exception) { }
            return string.IsNullOrEmpty(d) ? Hint : d + (string.IsNullOrEmpty(Hint) ? "" : "\n\n" + Hint);
        }
        protected override void OnMouseUp(MouseEventArgs e) { drag = -1; }

        void DragTo(int x, bool click)
        {
            int f = Math.Max(0, Math.Min(frames - 1, FrameAt(x)));
            if (drag == 0 && f != first) { first = Math.Min(f, last); current = first; Invalidate(); Raise(true); }
            else if (drag == 1 && f != last) { last = Math.Max(f, first); current = last; Invalidate(); Raise(true); }
            else if (drag == 2 && (f != current || click)) { current = f; Invalidate(); Raise(false); }
        }

        void Raise(bool range)
        {
            if (range && RangeChanged != null) RangeChanged(this, EventArgs.Empty);
            if (CurrentChanged != null) CurrentChanged(this, EventArgs.Empty);
        }

        /// <summary>Shows a clip frame as if clicked (tests, the page).</summary>
        public void ClickFrame(int frame) { current = frame; Clamp(); Invalidate(); Raise(false); }

        protected override bool IsInputKey(Keys k) { return k == Keys.Left || k == Keys.Right || k == Keys.Home || k == Keys.End || base.IsInputKey(k); }

        protected override void OnKeyDown(KeyEventArgs e)
        {
            string what = e.KeyCode == Keys.Left ? "back" : e.KeyCode == Keys.Right ? "forward" : e.KeyCode == Keys.Home ? "home" : e.KeyCode == Keys.End ? "end" : null;
            if (what == null) return;
            e.Handled = true;
            if (Seek != null) Seek(what);
            else if (what == "back" && current > 0) { current--; Invalidate(); Raise(false); }
            else if (what == "forward" && current < frames - 1) { current++; Invalidate(); Raise(false); }
        }

        /// <summary>A key as the keyboard would send it (tests).</summary>
        public void Key(Keys k) { OnKeyDown(new KeyEventArgs(k)); }
    }

    public class Skeleton2D
    {
        public string Title = "";
        public Vec3[] Pos = new Vec3[0];
        public int[] Parent = new int[0];
        public HashSet<int> Highlight = new HashSet<int>();
        public HashSet<int> Dim = new HashSet<int>();
        public Color Color = Color.SteelBlue;
    }

    /// <summary>Two skeletons side by side (the source's pose, the base's), front (X, Y) or side (Z, Y) view: the
    /// stage-1 preview. The stage-2 preview (the retargeted model in the Hitbox Viewer's renderer) takes its place.</summary>
    public class PosePreview : Control
    {
        public readonly Skeleton2D LeftSkel = new Skeleton2D(), RightSkel = new Skeleton2D { Color = Color.SeaGreen };
        public bool Side;

        public PosePreview()
        {
            DoubleBuffered = true;
            SetStyle(ControlStyles.ResizeRedraw, true);
            BackColor = Color.FromArgb(250, 250, 252);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(BackColor);
            int half = Width / 2;
            Draw(g, LeftSkel, new Rectangle(0, 0, half, Height));
            using (var p = new Pen(Color.Gainsboro)) g.DrawLine(p, half, 4, half, Height - 4);
            Draw(g, RightSkel, new Rectangle(half, 0, Width - half, Height));
            using (var f = new Font(Font.FontFamily, 7.5f))
                g.DrawString(Side ? "side view (Z, Y)" : "front view (X, Y)", f, Brushes.Gray, 4, Height - 14);
        }

        void Draw(Graphics g, Skeleton2D s, Rectangle r)
        {
            using (var f = new Font(Font.FontFamily, 8f, FontStyle.Bold))
                g.DrawString(s.Title, f, Brushes.DimGray, r.X + 4, r.Y + 2);
            if (s.Pos == null || s.Pos.Length == 0) return;
            Func<Vec3, double> hx = v => Side ? v.Z : v.X;
            var use = Enumerable.Range(0, s.Pos.Length).Where(i => !s.Dim.Contains(i)).ToList();
            if (use.Count == 0) use = Enumerable.Range(0, s.Pos.Length).ToList();
            double minX = use.Min(i => hx(s.Pos[i])), maxX = use.Max(i => hx(s.Pos[i]));
            double minY = use.Min(i => s.Pos[i].Y), maxY = use.Max(i => s.Pos[i].Y);
            double span = Math.Max(Math.Max(maxX - minX, maxY - minY), 1e-6);
            double sc = Math.Min(r.Width - 24, r.Height - 40) / span;
            double cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
            Func<Vec3, PointF> pt = v => new PointF((float)(r.X + r.Width / 2 + (hx(v) - cx) * sc), (float)(r.Y + r.Height / 2 + 6 - (v.Y - cy) * sc));
            using (var dim = new Pen(Color.FromArgb(70, s.Color), 1))
            using (var pen = new Pen(s.Color, 2))
            using (var hi = new Pen(Color.OrangeRed, 3))
            {
                for (int i = 0; i < s.Pos.Length; i++)
                {
                    int p = i < s.Parent.Length ? s.Parent[i] : -1;
                    if (p < 0 || p >= s.Pos.Length) continue;
                    var pen2 = s.Highlight.Contains(i) ? hi : s.Dim.Contains(i) ? dim : pen;
                    g.DrawLine(pen2, pt(s.Pos[p]), pt(s.Pos[i]));
                }
                foreach (var i in s.Highlight)
                    if (i >= 0 && i < s.Pos.Length)
                    {
                        var q = pt(s.Pos[i]);
                        g.FillEllipse(Brushes.OrangeRed, q.X - 4, q.Y - 4, 8, 8);
                    }
            }
        }
    }
}
