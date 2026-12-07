using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.Linq;
using System.Windows.Forms;

namespace Sm4shCommand.Viewer
{
    /// <summary>v1.7.38: the physics dummy's overlays (its hurtbox, a ruler, the percent sweep), dragging it, and the
    /// small whole-stage view (the stage's collisions, blast zone and camera bounds to scale, the attacker, the dummy,
    /// the frame's hitboxes, the flight and the KO point).</summary>
    public partial class Viewport
    {
        public float[] DummyBox;             // the dummy's hurtbox: z, y (feet), height, radius; null: none
        public float[] DummyHome;            // where it was put (z, y): the ruler's distance
        public bool ShowRuler = true, ShowStageInset = true;
        public StageInfo Stage;              // the stage the dummy is on (null: none)
        public float AttackerX;              // the attacker's place on it
        public List<float[]> DummyFlight;    // the dummy's hip, (z, y) a real frame, from its launch
        public int DummyFlightNow = -1;      // how much of it has happened on the shown frame
        public float[] KOPoint;              // (z, y) where it left the blast zone
        public List<List<float[]>> SweepPaths = new List<List<float[]>>();
        public List<string> SweepLabels = new List<string>();
        public List<bool> SweepKO = new List<bool>();
        /// <summary>The dummy dragged (in the view or the stage view): its new z, y.</summary>
        public event Action<float, float> DummyMoved;
        /// <summary>The attacker dragged along the stage in the stage view: its new place.</summary>
        public event Action<float> AttackerMoved;

        int dragWhat;                        // 0 the view, 1 the dummy, 2 the dummy in the stage view, 3 the attacker there
        float dragZ, dragY;
        RectangleF insetRect;
        float insetScale, insetX0, insetY1;

        /// <summary>The view is the stage moved so the attacker stands at 0, 0 on its floor: a view height + FY is the
        /// stage's.</summary>
        float FY { get { return Stage != null ? Stage.FloorY : 0; } }

        PointF Inset(double x, double y)
        {
            return new PointF(insetRect.X + (float)(x - insetX0) * insetScale, insetRect.Y + (float)(insetY1 - y) * insetScale);
        }

        RectangleF DummyScreenRect()
        {
            if (DummyBox == null) return RectangleF.Empty;
            float[] r, u, f;
            Axes(out r, out u, out f);
            float d;
            var pts = new[] {
                Project(new[] { 0f, DummyBox[1], DummyBox[0] - DummyBox[3] }, r, u, out d),
                Project(new[] { 0f, DummyBox[1] + DummyBox[2], DummyBox[0] + DummyBox[3] }, r, u, out d),
                Project(new[] { 0f, DummyBox[1], DummyBox[0] + DummyBox[3] }, r, u, out d),
                Project(new[] { 0f, DummyBox[1] + DummyBox[2], DummyBox[0] - DummyBox[3] }, r, u, out d) };
            float x0 = pts.Min(p => p.X), x1 = pts.Max(p => p.X), y0 = pts.Min(p => p.Y), y1 = pts.Max(p => p.Y);
            return RectangleF.FromLTRB(x0 - 4, y0 - 4, x1 + 4, y1 + 4);
        }

        int DragTarget(Point p)
        {
            if (Stage != null && ShowStageInset && insetRect.Contains(p))
            {
                if (DummyBox != null)
                {
                    var c = Inset(AttackerX + DummyBox[0], FY + DummyBox[1] + DummyBox[2] / 2);
                    if (Math.Abs(p.X - c.X) < 8 && Math.Abs(p.Y - c.Y) < 10) return 2;
                }
                return 3;
            }
            if (DummyBox != null && DummyScreenRect().Contains(p)) { dragZ = DummyBox[0]; dragY = DummyBox[1]; return 1; }
            return 0;
        }

        void DragTo(Point p)
        {
            int dx = p.X - dragFrom.X, dy = p.Y - dragFrom.Y;
            if (dragWhat == 1)
            {
                float[] r, u, f;
                Axes(out r, out u, out f);
                // the mouse's move in the view's plane: screen right = r, up = u (a unit is zoom pixels)
                dragZ += (dx * r[2] - dy * u[2]) / zoom;
                dragY = Math.Max(-500, dragY + (dx * r[1] - dy * u[1]) / zoom);
                dragFrom = p;
                if (DummyMoved != null) DummyMoved(dragZ, dragY);
            }
            else if (dragWhat == 2 || dragWhat == 3)
            {
                float x = insetX0 + (p.X - insetRect.X) / insetScale, y = insetY1 - (p.Y - insetRect.Y) / insetScale;
                if (dragWhat == 3) { if (AttackerMoved != null) AttackerMoved((float)Math.Round(x, 1)); }
                else if (DummyMoved != null && DummyBox != null)
                    DummyMoved((float)Math.Round(x - AttackerX, 1), (float)Math.Round(Math.Max(0, y - FY - DummyBox[2] / 2), 1));
            }
        }

        /// <summary>The dummy's hurtbox, the ruler from the attacker to it, the stage's floor and the sweep's flights, in
        /// the main view.</summary>
        void DrawDummyExtras(Graphics g, float[] r, float[] u)
        {
            float d;
            var ic = CultureInfo.InvariantCulture;
            float floorY = 0, fy = FY;
            if (Stage != null)
            {
                using (var pen = new Pen(Color.FromArgb(170, 90, 90, 100), 3))
                    g.DrawLine(pen, Project(new[] { 0f, 0f, Stage.FloorLeft - AttackerX }, r, u, out d),
                                    Project(new[] { 0f, 0f, Stage.FloorRight - AttackerX }, r, u, out d));
                using (var pen = new Pen(Color.FromArgb(160, 220, 40, 40), 1.5f) { DashStyle = DashStyle.Dash })
                {
                    float l = Stage.Left - AttackerX, rr = Stage.Right - AttackerX;
                    g.DrawLines(pen, new[] {
                        Project(new[] { 0f, Stage.Bottom - fy, l }, r, u, out d), Project(new[] { 0f, Stage.Top - fy, l }, r, u, out d),
                        Project(new[] { 0f, Stage.Top - fy, rr }, r, u, out d), Project(new[] { 0f, Stage.Bottom - fy, rr }, r, u, out d),
                        Project(new[] { 0f, Stage.Bottom - fy, l }, r, u, out d) });
                }
            }
            for (int i = 0; i < SweepPaths.Count; i++)
            {
                var path = SweepPaths[i];
                if (path.Count < 2) continue;
                var pts = path.Select(p => Project(new[] { 0f, p[1], p[0] }, r, u, out d)).ToArray();
                bool ko = i < SweepKO.Count && SweepKO[i];
                int a = 70 + 150 * (i + 1) / Math.Max(1, SweepPaths.Count);
                using (var pen = new Pen(ko ? Color.FromArgb(a, 200, 30, 30) : Color.FromArgb(a, 40, 90, 200), 1))
                    g.DrawLines(pen, pts);
                if (i < SweepLabels.Count)
                    using (var br = new SolidBrush(Ink(ko ? Color.DarkRed : Color.DarkBlue)))
                        g.DrawString(SweepLabels[i], Font, br, pts[pts.Length - 1].X + 2, pts[pts.Length - 1].Y - 6);
            }
            if (DummyBox == null) return;
            float z = DummyBox[0], y = DummyBox[1], h = DummyBox[2], rad = DummyBox[3];
            float hz = DummyHome != null ? DummyHome[0] : z, hy = DummyHome != null ? DummyHome[1] : y;
            if (ShowRuler)
            {
                float lo = Math.Min(-20, (float)Math.Floor((hz - 10) / 5) * 5), hi = Math.Max(40, (float)Math.Ceiling((hz + 10) / 5) * 5);
                using (var pen = new Pen(Color.FromArgb(160, 60, 60, 60), 1))
                using (var br = new SolidBrush(Ink(Color.FromArgb(70, 70, 70))))
                {
                    g.DrawLine(pen, Project(new[] { 0f, floorY - 2, lo }, r, u, out d), Project(new[] { 0f, floorY - 2, hi }, r, u, out d));
                    for (float t = lo; t <= hi + 0.01f; t += 5)
                    {
                        bool major = Math.Abs(t % 10) < 0.01f;
                        var a = Project(new[] { 0f, floorY - 2, t }, r, u, out d);
                        var b = Project(new[] { 0f, floorY - (major ? 4.5f : 3.2f), t }, r, u, out d);
                        g.DrawLine(pen, a, b);
                        if (major && zoom * 10 > 24) g.DrawString(t.ToString("0", ic), Font, br, b.X - 6, b.Y);
                    }
                }
                // the distance from the attacker's origin to where the dummy was put (the spacing)
                using (var pen = new Pen(Color.FromArgb(220, 180, 110, 0), 1.5f) { StartCap = LineCap.ArrowAnchor, EndCap = LineCap.ArrowAnchor })
                using (var br = new SolidBrush(Ink(Color.FromArgb(150, 90, 0))))
                {
                    var a = Project(new[] { 0f, floorY - 7, 0f }, r, u, out d);
                    var b = Project(new[] { 0f, floorY - 7, hz }, r, u, out d);
                    if (Math.Abs(b.X - a.X) > 6) g.DrawLine(pen, a, b);
                    g.DrawString(string.Format(ic, "{0:0.#}", hz) + (hy > floorY + 0.01f ? string.Format(ic, ", {0:0.#} up", hy - floorY) : ""),
                                 Font, br, (a.X + b.X) / 2 - 10, Math.Max(a.Y, b.Y) + 1);
                }
            }
            // the hurtbox (the dummy's approximated capsule)
            using (var pen = new Pen(Color.FromArgb(200, 230, 170, 0), 1.5f) { DashStyle = DashStyle.Dash })
            {
                float rr = Math.Min(rad, h / 2);
                var c0 = Project(new[] { 0f, y + rr, z }, r, u, out d);
                var c1 = Project(new[] { 0f, y + h - rr, z }, r, u, out d);
                float pr = rr * zoom;
                g.DrawEllipse(pen, c0.X - pr, c0.Y - pr, 2 * pr, 2 * pr);
                g.DrawEllipse(pen, c1.X - pr, c1.Y - pr, 2 * pr, 2 * pr);
                g.DrawLine(pen, c0.X - pr, c0.Y, c1.X - pr, c1.Y);
                g.DrawLine(pen, c0.X + pr, c0.Y, c1.X + pr, c1.Y);
            }
            if (KOPoint != null)
            {
                var k = Project(new[] { 0f, KOPoint[1], KOPoint[0] }, r, u, out d);
                using (var pen = new Pen(Color.Red, 2.5f)) { g.DrawLine(pen, k.X - 6, k.Y - 6, k.X + 6, k.Y + 6); g.DrawLine(pen, k.X - 6, k.Y + 6, k.X + 6, k.Y - 6); }
            }
        }

        /// <summary>The whole stage to scale in the top right corner: its collisions (solid filled, platforms as lines),
        /// blast zone (red), camera bounds (dashed), the attacker (blue), the dummy (yellow), the frame's hitboxes, the
        /// dummy's flight (solid so far, faint after) with the KO point, the sweep's flights, a ruler every 50 units.
        /// Drag the dummy (yellow) or anywhere else to move the attacker.</summary>
        void DrawStageInset(Graphics g)
        {
            insetRect = RectangleF.Empty;
            if (Stage == null || !ShowStageInset || Width < 200 || Height < 150) return;
            var st = Stage;
            float x0 = st.Left - 20, x1 = st.Right + 20, y0 = st.Bottom - 10, y1 = st.Top + 14;
            float w = Math.Min(Width * 0.42f, 460), s = w / (x1 - x0), h = (y1 - y0) * s;
            if (h > Height * 0.45f) { h = Height * 0.45f; s = h / (y1 - y0); w = (x1 - x0) * s; }
            insetRect = new RectangleF(Width - w - 6, 6, w, h);
            insetScale = s; insetX0 = x0; insetY1 = y1;
            var ic = CultureInfo.InvariantCulture;
            var state = g.Save();
            using (var bg = new SolidBrush(DarkBackground ? Color.FromArgb(25, 28, 34) : Color.FromArgb(250, 250, 252)))
                g.FillRectangle(bg, insetRect);
            g.SetClip(insetRect);
            Func<float[], PointF[]> poly = a => { var l = new PointF[a.Length / 2]; for (int i = 0; i < l.Length; i++) l[i] = Inset(a[2 * i], a[2 * i + 1]); return l; };
            // camera bounds, blast zone
            if (st.CamRight > st.CamLeft)
                using (var pen = new Pen(Color.FromArgb(150, 120, 120, 140), 1) { DashStyle = DashStyle.Dot })
                {
                    var a = Inset(st.CamLeft, st.CamTop); var b = Inset(st.CamRight, st.CamBottom);
                    g.DrawRectangle(pen, a.X, a.Y, b.X - a.X, b.Y - a.Y);
                }
            using (var pen = new Pen(Color.FromArgb(220, 220, 40, 40), 1.5f))
            {
                var a = Inset(st.Left, st.Top); var b = Inset(st.Right, st.Bottom);
                g.DrawRectangle(pen, a.X, a.Y, b.X - a.X, b.Y - a.Y);
            }
            // the stage
            using (var br = new SolidBrush(Color.FromArgb(200, 120, 125, 140)))
            using (var pen = new Pen(Color.FromArgb(230, 70, 72, 85), 1))
                foreach (var a in st.Solids)
                    if (a.Length >= 6) { var pts = poly(a); g.FillPolygon(br, pts); g.DrawPolygon(pen, pts); }
                    else if (a.Length >= 4) g.DrawLines(pen, poly(a));
            using (var pen = new Pen(Color.FromArgb(230, 70, 72, 85), 2))
                foreach (var a in st.Platforms)
                    if (a.Length >= 4) g.DrawLines(pen, poly(a));
            // a ruler every 50 units along the bottom
            using (var pen = new Pen(Color.FromArgb(150, 90, 90, 90), 1))
            using (var br = new SolidBrush(Ink(Color.FromArgb(90, 90, 90))))
            {
                float yb = insetRect.Bottom - 2;
                for (float t = (float)Math.Ceiling(x0 / 50) * 50; t <= x1; t += 50)
                {
                    float px = Inset(t, 0).X;
                    g.DrawLine(pen, px, yb, px, yb - (Math.Abs(t % 100) < 0.01f ? 6 : 3));
                    if (Math.Abs(t % 100) < 0.01f) g.DrawString(t.ToString("0", ic), Font, br, px - 8, yb - 18);
                }
            }
            // the sweep's flights, the dummy's flight
            for (int i = 0; i < SweepPaths.Count; i++)
                if (SweepPaths[i].Count >= 2)
                    using (var pen = new Pen(i < SweepKO.Count && SweepKO[i] ? Color.FromArgb(110, 200, 30, 30) : Color.FromArgb(110, 40, 90, 200), 1))
                        g.DrawLines(pen, SweepPaths[i].Select(p => Inset(AttackerX + p[0], FY + p[1])).ToArray());
            if (DummyFlight != null && DummyFlight.Count >= 2)
            {
                var pts = DummyFlight.Select(p => Inset(AttackerX + p[0], FY + p[1])).ToArray();
                using (var pen = new Pen(Color.FromArgb(150, 230, 140, 0), 1) { DashStyle = DashStyle.Dash })
                    g.DrawLines(pen, pts);
                int n = Math.Min(pts.Length, DummyFlightNow + 1);
                if (n >= 2)
                    using (var pen = new Pen(Color.FromArgb(240, 240, 140, 0), 2))
                        g.DrawLines(pen, pts.Take(n).ToArray());
            }
            // the attacker, its hitboxes on this frame
            float ah = 14;
            var foot = Inset(AttackerX, st.FloorY);
            using (var br = new SolidBrush(Color.FromArgb(220, 40, 90, 220)))
                g.FillRectangle(br, foot.X - 2.5f, foot.Y - ah * s, 5, ah * s);
            if (Frame != null && world != null && ShowHitboxes)
                foreach (var hb in Frame.Hitboxes)
                {
                    float[] a, b;
                    if (!HitboxEnds(hb, out a, out b)) continue;
                    var pa = Inset(AttackerX + a[2], FY + a[1]);
                    var pb = Inset(AttackerX + b[2], FY + b[1]);
                    var col = hb.Grab ? Color.FromArgb(150, 60, 200) : HitboxColors[Math.Abs(hb.Id) % HitboxColors.Length];
                    float pr = Math.Max(1.5f, hb.Size * s);
                    using (var pen = new Pen(Color.FromArgb(200, col), Math.Max(1.5f, 2 * pr)) { StartCap = LineCap.Round, EndCap = LineCap.Round })
                        if (Math.Abs(pa.X - pb.X) + Math.Abs(pa.Y - pb.Y) > 0.5f) g.DrawLine(pen, pa, pb);
                        else using (var br = new SolidBrush(Color.FromArgb(200, col))) g.FillEllipse(br, pa.X - pr, pa.Y - pr, 2 * pr, 2 * pr);
                }
            // the dummy
            if (DummyBox != null)
            {
                var a = Inset(AttackerX + DummyBox[0] - DummyBox[3], FY + DummyBox[1] + DummyBox[2]);
                using (var br = new SolidBrush(Color.FromArgb(230, 230, 170, 0)))
                    g.FillRectangle(br, a.X, a.Y, Math.Max(3, 2 * DummyBox[3] * s), Math.Max(4, DummyBox[2] * s));
            }
            if (KOPoint != null)
            {
                var k = Inset(AttackerX + KOPoint[0], FY + KOPoint[1]);
                using (var pen = new Pen(Color.Red, 2)) { g.DrawLine(pen, k.X - 4, k.Y - 4, k.X + 4, k.Y + 4); g.DrawLine(pen, k.X - 4, k.Y + 4, k.X + 4, k.Y - 4); }
            }
            g.Restore(state);
            using (var pen = new Pen(Color.FromArgb(160, 80, 80, 90), 1))
                g.DrawRectangle(pen, insetRect.X, insetRect.Y, insetRect.Width, insetRect.Height);
            using (var br = new SolidBrush(Ink(Color.FromArgb(60, 60, 70))))
                g.DrawString(string.Format(ic, "{0}{1}  blast {2:0.#} / {3:0.#} / {4:0.#} / {5:0.#}", st.Name, st.BuiltIn ? " (built-in)" : "",
                    st.Left, st.Right, st.Top, st.Bottom), Font, br, insetRect.X + 3, insetRect.Y + 2);
        }
    }
}
