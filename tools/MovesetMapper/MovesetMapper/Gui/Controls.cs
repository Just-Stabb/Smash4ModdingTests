using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>A clip's frames on a line: the used range (first .. last, dragged by its two handles) and the shown
    /// frame (a click or a drag anywhere else).</summary>
    public class Timeline : Control
    {
        int frames = 1, first, last, current;
        int drag = -1;                       // 0 first, 1 last, 2 current

        public event EventHandler RangeChanged, CurrentChanged;

        public Timeline()
        {
            DoubleBuffered = true;
            SetStyle(ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            Height = 54;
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
        float X(double f) { return Pad + (float)((Width - 2 * Pad) * (frames <= 1 ? 0 : f / (frames - 1))); }
        int FrameAt(int x) { return frames <= 1 ? 0 : (int)Math.Round((x - Pad) * (frames - 1) / (double)Math.Max(1, Width - 2 * Pad)); }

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
            using (var p = new Pen(Color.OrangeRed, 2))
                g.DrawLine(p, X(current), y - 10, X(current), y + 10);
            using (var f = new Font(Font.FontFamily, 7.5f))
                g.DrawString("frame " + current + " / " + (frames - 1), f, Brushes.OrangeRed, Width - 95, Height - 14);
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            Focus();
            if (RangeEnabled && Math.Abs(e.X - X(first)) <= 6 && e.Y < 26) drag = 0;
            else if (RangeEnabled && Math.Abs(e.X - X(last)) <= 6 && e.Y < 26) drag = 1;
            else drag = 2;
            DragTo(e.X);
        }

        protected override void OnMouseMove(MouseEventArgs e) { if (drag >= 0) DragTo(e.X); }
        protected override void OnMouseUp(MouseEventArgs e) { drag = -1; }

        void DragTo(int x)
        {
            int f = Math.Max(0, Math.Min(frames - 1, FrameAt(x)));
            if (drag == 0 && f != first) { first = Math.Min(f, last); current = first; Invalidate(); Raise(true); }
            else if (drag == 1 && f != last) { last = Math.Max(f, first); current = last; Invalidate(); Raise(true); }
            else if (drag == 2 && f != current) { current = f; Invalidate(); Raise(false); }
        }

        void Raise(bool range)
        {
            if (range && RangeChanged != null) RangeChanged(this, EventArgs.Empty);
            if (CurrentChanged != null) CurrentChanged(this, EventArgs.Empty);
        }

        protected override bool IsInputKey(Keys k) { return k == Keys.Left || k == Keys.Right || base.IsInputKey(k); }

        protected override void OnKeyDown(KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Left && current > 0) { current--; Invalidate(); Raise(false); }
            if (e.KeyCode == Keys.Right && current < frames - 1) { current++; Invalidate(); Raise(false); }
        }
    }

    /// <summary>A skeleton drawn as lines (bone to parent), front or side view, scaled to fit its pane.</summary>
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
