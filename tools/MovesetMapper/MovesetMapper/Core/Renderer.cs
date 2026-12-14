using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Linq;
using System.Runtime.InteropServices;

namespace MovesetMapper.Core
{
    /// <summary>An orbit camera (orthographic): yaw / pitch in degrees about the target, pixels a unit, a pan in
    /// pixels. Yaw 0 looks at the model's front (+Z toward the viewer, Y up); yaw -90 is the side the game shows (the
    /// fighter facing right: screen right = +Z).</summary>
    public class Camera
    {
        public double Yaw, Pitch, Zoom = 1, PanX, PanY;
        public Vec3 Target;
        public const double FrontYaw = 0, SideYaw = -90;

        public Camera Clone() { return (Camera)MemberwiseClone(); }

        /// <summary>Screen right, screen up and into the screen (world axes).</summary>
        public void Basis(out Vec3 right, out Vec3 up, out Vec3 fwd)
        {
            double y = Yaw * Math.PI / 180, p = Math.Max(-89, Math.Min(89, Pitch)) * Math.PI / 180;
            var d = new Vec3(Math.Sin(y) * Math.Cos(p), Math.Sin(p), Math.Cos(y) * Math.Cos(p));     // target -> camera
            fwd = -d;
            right = Norm(Cross(fwd, new Vec3(0, 1, 0)));
            up = Cross(right, fwd);
        }

        static Vec3 Cross(Vec3 a, Vec3 b) { return new Vec3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X); }
        static Vec3 Norm(Vec3 a) { double l = a.Length; return l < 1e-12 ? new Vec3(1, 0, 0) : a * (1 / l); }

        /// <summary>Zoom and target so that the box fills most of a w x h view (pan reset).</summary>
        public void Fit(Vec3 min, Vec3 max, int w, int h, double fill = 0.86)
        {
            Target = new Vec3((min.X + max.X) / 2, (min.Y + max.Y) / 2, (min.Z + max.Z) / 2);
            Vec3 r, u, f;
            Basis(out r, out u, out f);
            double sx = 1e-9, sy = 1e-9;
            for (int k = 0; k < 8; k++)
            {
                var c = new Vec3((k & 1) != 0 ? max.X : min.X, (k & 2) != 0 ? max.Y : min.Y, (k & 4) != 0 ? max.Z : min.Z) - Target;
                sx = Math.Max(sx, Math.Abs(Dot(c, r)));
                sy = Math.Max(sy, Math.Abs(Dot(c, u)));
            }
            Zoom = Math.Max(1e-6, fill * Math.Min(w / (2 * sx), h / (2 * sy)));
            PanX = PanY = 0;
        }

        public static double Dot(Vec3 a, Vec3 b) { return a.X * b.X + a.Y * b.Y + a.Z * b.Z; }

        public PointF Project(Vec3 p, int w, int h)
        {
            Vec3 r, u, f;
            Basis(out r, out u, out f);
            var d = p - Target;
            return new PointF((float)(w / 2.0 + PanX + Dot(d, r) * Zoom), (float)(h / 2.0 + PanY - Dot(d, u) * Zoom));
        }
    }

    /// <summary>A small z-buffered software renderer (like Sm4shCommand's Hitbox Viewer, so no graphics driver or
    /// OpenGL is needed): triangles textured (nearest texel, alpha-tested) or flat-coloured, Gouraud-lit from the
    /// corners' normals (the face's when there are none; both sides lit), a highlight tint per point, a ground grid,
    /// and the skeletons drawn over the model.</summary>
    public static class Renderer
    {
        public class Options
        {
            public bool Model = true, Skeleton, Grid = true, Labels = true, Hitboxes = true, Effects = true;
            public int Background = unchecked((int)0xFFE8ECF2);
            public int Highlight = unchecked((int)0xFFFF5A1E);
        }

        public static Bitmap Draw(RScene scene, Camera cam, int w, int h, Options opt)
        {
            w = Math.Max(1, w); h = Math.Max(1, h);
            var pix = new int[w * h];
            var zb = new float[w * h];
            for (int i = 0; i < pix.Length; i++) { pix[i] = opt.Background; zb[i] = float.MaxValue; }
            if (opt.Model) foreach (var m in scene.Meshes) Mesh(pix, zb, w, h, cam, m, opt);
            if (opt.Grid) Grid(pix, zb, w, h, cam, scene);
            var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
            var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            for (int y = 0; y < h; y++) Marshal.Copy(pix, y * w, d.Scan0 + y * d.Stride, w);
            bmp.UnlockBits(d);
            using (var g = Graphics.FromImage(bmp))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                if (opt.Skeleton || !opt.Model || scene.Meshes.Count == 0)
                    foreach (var s in scene.Skeletons) Bones(g, w, h, cam, s);
                else
                    foreach (var s in scene.Skeletons) Highlights(g, w, h, cam, s);
                if (opt.Effects) foreach (var t in scene.Trails) Trail(g, w, h, cam, t);
                if (opt.Hitboxes) foreach (var hb in scene.Hitboxes) Hitbox(g, w, h, cam, hb, opt.Labels);
                if (opt.Effects)
                {
                    var placed = new List<RectangleF>();
                    foreach (var e in scene.Effects) Effect(g, w, h, cam, e, opt.Labels, placed);
                }
                if (opt.Labels)
                    using (var f = new Font(FontFamily.GenericSansSerif, 8f, FontStyle.Bold))
                    using (var f2 = new Font(FontFamily.GenericSansSerif, 7.5f))
                    {
                        g.DrawString(scene.Title ?? "", f, Brushes.DimGray, 4, 3);
                        float y = h - 15;
                        foreach (var n in scene.Notes.AsEnumerable().Reverse().Take(4)) { g.DrawString(n, f2, Brushes.Gray, 4, y); y -= 13; }
                    }
            }
            return bmp;
        }

        static void Mesh(int[] pix, float[] zb, int w, int h, Camera cam, RMesh m, Options opt)
        {
            Vec3 R, U, F;
            cam.Basis(out R, out U, out F);
            float rx = (float)R.X, ry = (float)R.Y, rz = (float)R.Z, ux = (float)U.X, uy = (float)U.Y, uz = (float)U.Z, fx = (float)F.X, fy = (float)F.Y, fz = (float)F.Z;
            float tx = (float)cam.Target.X, ty = (float)cam.Target.Y, tz = (float)cam.Target.Z, zoom = (float)cam.Zoom;
            float cx = (float)(w / 2.0 + cam.PanX), cy = (float)(h / 2.0 + cam.PanY);
            // the light: from the camera's side, above and a little right
            var L = R * 0.35 + U * 0.55 - F * 0.75;
            double ll = L.Length;
            float lx = (float)(L.X / ll), ly = (float)(L.Y / ll), lz = (float)(L.Z / ll);
            int np = m.Pos.Length / 3;
            var sx = new float[np];
            var sy = new float[np];
            var sz = new float[np];
            for (int i = 0; i < np; i++)
            {
                float x = m.Pos[3 * i] - tx, y = m.Pos[3 * i + 1] - ty, z = m.Pos[3 * i + 2] - tz;
                sx[i] = cx + (x * rx + y * ry + z * rz) * zoom;
                sy[i] = cy - (x * ux + y * uy + z * uz) * zoom;
                sz[i] = x * fx + y * fy + z * fz;
            }
            var t = m.Tris;
            var uv = new float[6];
            var sh = new float[3];
            int hl = opt.Highlight;
            for (int i = 0; i + 2 < t.Length; i += 3)
            {
                int c0 = t[i], c1 = t[i + 1], c2 = t[i + 2];
                int p0 = m.Point(c0), p1 = m.Point(c1), p2 = m.Point(c2);
                if (p0 >= np || p1 >= np || p2 >= np) continue;
                var mat = m.Mats[m.TriMat == null || i / 3 >= m.TriMat.Length ? 0 : Math.Min(m.Mats.Length - 1, Math.Max(0, m.TriMat[i / 3]))];
                // shading: the corners' normals, else the face's
                if (m.CornerNrm != null)
                {
                    for (int k = 0; k < 3; k++)
                    {
                        int c = k == 0 ? c0 : k == 1 ? c1 : c2;
                        float d = m.CornerNrm[3 * c] * lx + m.CornerNrm[3 * c + 1] * ly + m.CornerNrm[3 * c + 2] * lz;
                        sh[k] = 0.42f + 0.68f * Math.Abs(d);
                    }
                }
                else
                {
                    float ax = m.Pos[3 * p1] - m.Pos[3 * p0], ay = m.Pos[3 * p1 + 1] - m.Pos[3 * p0 + 1], az = m.Pos[3 * p1 + 2] - m.Pos[3 * p0 + 2];
                    float bx = m.Pos[3 * p2] - m.Pos[3 * p0], by = m.Pos[3 * p2 + 1] - m.Pos[3 * p0 + 1], bz = m.Pos[3 * p2 + 2] - m.Pos[3 * p0 + 2];
                    float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
                    float nl = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz);
                    float d = nl < 1e-12f ? 1 : Math.Abs(nx * lx + ny * ly + nz * lz) / nl;
                    sh[0] = sh[1] = sh[2] = 0.42f + 0.68f * d;
                }
                var tex = mat.Tex;
                if (tex != null && m.CornerUV != null)
                {
                    uv[0] = m.CornerUV[2 * c0]; uv[1] = m.CornerUV[2 * c0 + 1];
                    uv[2] = m.CornerUV[2 * c1]; uv[3] = m.CornerUV[2 * c1 + 1];
                    uv[4] = m.CornerUV[2 * c2]; uv[5] = m.CornerUV[2 * c2 + 1];
                }
                else tex = null;
                float t0 = m.Tint == null ? 0 : m.Tint[p0], t1 = m.Tint == null ? 0 : m.Tint[p1], t2 = m.Tint == null ? 0 : m.Tint[p2];
                Tri(pix, zb, w, h, sx[p0], sy[p0], sz[p0], sx[p1], sy[p1], sz[p1], sx[p2], sy[p2], sz[p2], sh, mat.Color, tex, uv, mat.AlphaTest,
                    m.Tint == null ? null : new[] { t0, t1, t2 }, hl);
            }
        }

        static void Tri(int[] pix, float[] zb, int w, int h, float ax, float ay, float az, float bx, float by, float bz, float cx, float cy, float cz,
                        float[] sh, int col, Sm4shCommand.Viewer.Texture tex, float[] uv, bool alphaTest, float[] tint, int hl)
        {
            int minX = Math.Max(0, (int)Math.Floor(Math.Min(ax, Math.Min(bx, cx))));
            int maxX = Math.Min(w - 1, (int)Math.Ceiling(Math.Max(ax, Math.Max(bx, cx))));
            int minY = Math.Max(0, (int)Math.Floor(Math.Min(ay, Math.Min(by, cy))));
            int maxY = Math.Min(h - 1, (int)Math.Ceiling(Math.Max(ay, Math.Max(by, cy))));
            if (minX > maxX || minY > maxY) return;
            float area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
            if (Math.Abs(area) < 1e-8f) return;
            float inv = 1 / area;
            int hr = hl >> 16 & 255, hg = hl >> 8 & 255, hb = hl & 255;
            for (int y = minY; y <= maxY; y++)
            {
                float py = y + 0.5f;
                for (int x = minX; x <= maxX; x++)
                {
                    float px = x + 0.5f;
                    float w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) * inv;
                    if (w0 < 0) continue;
                    float w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) * inv;
                    if (w1 < 0) continue;
                    float w2 = 1 - w0 - w1;
                    if (w2 < 0) continue;
                    float z = w0 * az + w1 * bz + w2 * cz;
                    int i = y * w + x;
                    if (z >= zb[i]) continue;
                    int c = col;
                    if (tex != null)
                    {
                        c = tex.Sample(w0 * uv[0] + w1 * uv[2] + w2 * uv[4], w0 * uv[1] + w1 * uv[3] + w2 * uv[5]);
                        if (alphaTest && (uint)c >> 24 < 128) continue;
                    }
                    float s = w0 * sh[0] + w1 * sh[1] + w2 * sh[2];
                    int r = (int)((c >> 16 & 255) * s), g = (int)((c >> 8 & 255) * s), b = (int)((c & 255) * s);
                    if (tint != null)
                    {
                        float k = w0 * tint[0] + w1 * tint[1] + w2 * tint[2];
                        if (k > 0) { k *= 0.75f; r = (int)(r + (hr - r) * k); g = (int)(g + (hg - g) * k); b = (int)(b + (hb - b) * k); }
                    }
                    pix[i] = unchecked((int)0xFF000000) | Clamp(r) << 16 | Clamp(g) << 8 | Clamp(b);
                    zb[i] = z;
                }
            }
        }

        static int Clamp(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

        /// <summary>A grid on the ground (y = 0) under the model, behind it (depth-tested).</summary>
        static void Grid(int[] pix, float[] zb, int w, int h, Camera cam, RScene scene)
        {
            Vec3 min, max;
            if (!scene.FitBounds(out min, out max)) return;
            double span = Math.Max(max.X - min.X, Math.Max(max.Y - min.Y, max.Z - min.Z));
            if (!(span > 0)) return;
            double step = Math.Pow(10, Math.Floor(Math.Log10(span / 4)));
            if (span / step > 12) step *= 2;
            double half = Math.Ceiling(span * 0.75 / step) * step;
            double gx = Math.Round(((min.X + max.X) / 2) / step) * step, gz = Math.Round(((min.Z + max.Z) / 2) / step) * step;
            Vec3 R, U, F;
            cam.Basis(out R, out U, out F);
            int col = unchecked((int)0xFFBCC4D0), axis = unchecked((int)0xFF98A4B4);
            for (double a = -half; a <= half + 1e-9; a += step)
            {
                Line(pix, zb, w, h, cam, R, U, F, new Vec3(gx + a, 0, gz - half), new Vec3(gx + a, 0, gz + half), Math.Abs(gx + a) < step / 2 ? axis : col);
                Line(pix, zb, w, h, cam, R, U, F, new Vec3(gx - half, 0, gz + a), new Vec3(gx + half, 0, gz + a), Math.Abs(gz + a) < step / 2 ? axis : col);
            }
        }

        static void Line(int[] pix, float[] zb, int w, int h, Camera cam, Vec3 R, Vec3 U, Vec3 F, Vec3 a, Vec3 b, int col)
        {
            var da = a - cam.Target;
            var db = b - cam.Target;
            double ax = w / 2.0 + cam.PanX + Camera.Dot(da, R) * cam.Zoom, ay = h / 2.0 + cam.PanY - Camera.Dot(da, U) * cam.Zoom, az = Camera.Dot(da, F);
            double bx = w / 2.0 + cam.PanX + Camera.Dot(db, R) * cam.Zoom, by = h / 2.0 + cam.PanY - Camera.Dot(db, U) * cam.Zoom, bz = Camera.Dot(db, F);
            int n = (int)Math.Ceiling(Math.Max(Math.Abs(bx - ax), Math.Abs(by - ay)));
            if (n > 20000) n = 20000;
            for (int k = 0; k <= n; k++)
            {
                double t = n == 0 ? 0 : k / (double)n;
                int x = (int)(ax + (bx - ax) * t), y = (int)(ay + (by - ay) * t);
                if (x < 0 || y < 0 || x >= w || y >= h) continue;
                int i = y * w + x;
                float z = (float)(az + (bz - az) * t);
                if (z < zb[i] + 1e-4f * Math.Abs(z) + 1e-3f && zb[i] == float.MaxValue) pix[i] = col;
            }
        }

        static void Bones(Graphics g, int w, int h, Camera cam, RSkeleton s)
        {
            Func<int, PointF> pt = i => cam.Project(new Vec3(s.Pos[3 * i], s.Pos[3 * i + 1], s.Pos[3 * i + 2]), w, h);
            using (var dim = new Pen(Color.FromArgb(70, s.Color), 1))
            using (var pen = new Pen(s.Color, 2))
            using (var hi = new Pen(Color.OrangeRed, 3))
            {
                for (int i = 0; i < s.Count; i++)
                {
                    int p = i < s.Parent.Length ? s.Parent[i] : -1;
                    if (p < 0 || p >= s.Count) continue;
                    g.DrawLine(s.Highlight.Contains(i) ? hi : s.Dim.Contains(i) ? dim : pen, pt(p), pt(i));
                }
                using (var b = new SolidBrush(s.Color))
                    for (int i = 0; i < s.Count; i++)
                    {
                        if (s.Dim.Contains(i) || s.Highlight.Contains(i)) continue;
                        var q = pt(i);
                        g.FillEllipse(b, q.X - 1.5f, q.Y - 1.5f, 3, 3);
                    }
            }
            Highlights(g, w, h, cam, s);
        }

        /// <summary>A hitbox, translucent over everything (as the Hitbox Viewer draws them): the orthographic camera draws a
        /// sphere as a circle, a capsule as the hull of its two end circles, a box as the hull of its corners.</summary>
        public static void Hitbox(Graphics g, int w, int h, Camera cam, RHitbox hb, bool label)
        {
            float r = (float)(hb.Radius * cam.Zoom);
            var a = cam.Project(hb.A, w, h);
            int fa = hb.Selected ? Math.Max(hb.FillAlpha, 150) : hb.FillAlpha;
            var oc = hb.Outline ?? Color.FromArgb(220, hb.Color);
            using (var fill = new SolidBrush(Color.FromArgb(fa, hb.Color)))
            using (var pen = new Pen(hb.Selected ? Color.FromArgb(255, oc) : oc, hb.Selected ? 2.5f : hb.OutlineWidth))
            using (var path = new GraphicsPath())
            {
                if (hb.Shape == "box" && hb.Axes != null)
                {
                    var hull = Hull(hb.Corners().Select(c => cam.Project(c, w, h)).ToList());
                    if (hull.Count >= 3) path.AddPolygon(hull.ToArray());
                }
                else if (hb.Shape == "capsule")
                {
                    var b = cam.Project(hb.B, w, h);
                    var pts = new List<PointF>();
                    for (int k = 0; k < 24; k++)
                    {
                        double t = k * Math.PI / 12;
                        pts.Add(new PointF(a.X + r * (float)Math.Cos(t), a.Y + r * (float)Math.Sin(t)));
                        pts.Add(new PointF(b.X + r * (float)Math.Cos(t), b.Y + r * (float)Math.Sin(t)));
                    }
                    path.AddPolygon(Hull(pts).ToArray());
                }
                else path.AddEllipse(a.X - r, a.Y - r, 2 * r, 2 * r);
                g.FillPath(fill, path);
                g.DrawPath(pen, path);
            }
            if (hb.Angle.HasValue)
            {
                // the Hitbox Viewer's angle arrow (Viewport.DrawHitboxes): in the facing plane (forward +Z, up +Y), the
                // radius + 10 pixels long; 361 (the Sakurai angle) an "S"
                if (hb.Angle.Value == 361)
                    using (var f = new Font(FontFamily.GenericSansSerif, 7.5f, FontStyle.Bold))
                        g.DrawString("S", f, Brushes.Black, a.X + r * 0.5f, a.Y - 6);
                else
                {
                    double len = (r + 10) / Math.Max(1e-6, cam.Zoom), ang = hb.Angle.Value * Math.PI / 180;
                    var tip = cam.Project(new Vec3(hb.A.X, hb.A.Y + Math.Sin(ang) * len, hb.A.Z + Math.Cos(ang) * len), w, h);
                    using (var pen = new Pen(Color.Black, 1.5f) { EndCap = LineCap.ArrowAnchor })
                        g.DrawLine(pen, a, tip);
                }
            }
            if (label && !string.IsNullOrEmpty(hb.Label))
                using (var f = new Font(FontFamily.GenericSansSerif, 7f, FontStyle.Bold))
                    g.DrawString(hb.Label, f, Brushes.Black, a.X - 4, a.Y - 6);
        }

        static Color Darker(Color c) { return Color.FromArgb(c.R * 6 / 10, c.G * 6 / 10, c.B * 6 / 10); }

        /// <summary>(v0.4.0) An effect marker as Sm4shCommand's Viewport.DrawEffects draws it: a disc 2 x size wide (3 pixels at
        /// least) at its alpha (x 70, x 120 when picked), its outline darker (dashed for a one-shot), its axes as arrows
        /// (X red, Y green, Z blue), its label beside it (moved down past the labels already placed).</summary>
        public static void Effect(Graphics g, int w, int h, Camera cam, REffect e, bool label, List<RectangleF> placed)
        {
            var o = cam.Project(e.O, w, h);
            float rad = (float)Math.Max(3, 2 * e.Size * cam.Zoom);
            int a = (int)(Math.Max(0.15f, Math.Min(1, e.Alpha)) * (e.Selected ? 120 : 70));
            using (var br = new SolidBrush(Color.FromArgb(a, e.Color)))
                g.FillEllipse(br, o.X - rad, o.Y - rad, rad * 2, rad * 2);
            using (var pen = new Pen(Color.FromArgb(e.Selected ? 255 : 200, Darker(e.Color)), e.Selected ? 2.5f : 1.2f))
            {
                if (e.OneShot) pen.DashStyle = DashStyle.Dash;
                g.DrawEllipse(pen, o.X - rad, o.Y - rad, rad * 2, rad * 2);
            }
            var axisColours = new[] { Color.FromArgb(220, 40, 40), Color.FromArgb(30, 170, 30), Color.FromArgb(40, 70, 230) };
            for (int i = 0; i < e.Axes.Length && i < 3; i++)
                using (var pen = new Pen(axisColours[i], 1.5f) { EndCap = LineCap.ArrowAnchor })
                    g.DrawLine(pen, o, cam.Project(e.Axes[i], w, h));
            if (!label || string.IsNullOrEmpty(e.Label)) return;
            using (var f = new Font(FontFamily.GenericSansSerif, 7.5f))
            {
                var sz = g.MeasureString(e.Label, f);
                var at = new RectangleF(o.X + rad * 0.7f + 2, o.Y - rad * 0.7f - 12, sz.Width, sz.Height);
                for (int k = 0; k < 40 && placed != null && placed.Any(x => x.IntersectsWith(at)); k++) at.Y += sz.Height;
                if (placed != null) placed.Add(at);
                using (var br = new SolidBrush(Color.FromArgb(230, Darker(Darker(e.Color)))))
                    g.DrawString(e.Label, f, br, at.X, at.Y);
            }
        }

        /// <summary>(v0.4.0) A sword trail's band (the Hitbox Viewer's Level 1 trail: Viewport.DrawTrails): each two points
        /// filled at alpha 150 x (1 - t) x fade in amber, the blade drawn on the newest point while it isn't fading.</summary>
        public static void Trail(Graphics g, int w, int h, Camera cam, RTrail t)
        {
            var pts = t.Rows.Select(r => new[] { cam.Project(r[0], w, h), cam.Project(r[1], w, h) }).ToList();
            for (int k = 0; k + 1 < pts.Count; k++)
            {
                float va = (1 - (t.T[k] + t.T[k + 1]) / 2) * t.Fade;
                int alpha = Math.Max(0, Math.Min(255, (int)(150 * va)));
                if (alpha == 0) continue;
                using (var br = new SolidBrush(Color.FromArgb(alpha, 255, 200, 60)))
                    g.FillPolygon(br, new[] { pts[k][0], pts[k][1], pts[k + 1][1], pts[k + 1][0] });
            }
            if (pts.Count > 0 && t.Fade >= 1)
                using (var pen = new Pen(Color.FromArgb(230, 200, 120, 0), 2.5f))
                    g.DrawLine(pen, pts[0][0], pts[0][1]);
        }

        /// <summary>The convex hull (monotone chain).</summary>
        static List<PointF> Hull(List<PointF> p)
        {
            p = p.OrderBy(q => q.X).ThenBy(q => q.Y).ToList();
            if (p.Count < 3) return p;
            Func<PointF, PointF, PointF, double> cross = (o, a, b) => (a.X - o.X) * (double)(b.Y - o.Y) - (a.Y - o.Y) * (double)(b.X - o.X);
            var hull = new List<PointF>();
            for (int pass = 0; pass < 2; pass++)
            {
                int start = hull.Count;
                foreach (var q in pass == 0 ? p : Enumerable.Reverse(p))
                {
                    while (hull.Count >= start + 2 && cross(hull[hull.Count - 2], hull[hull.Count - 1], q) <= 0) hull.RemoveAt(hull.Count - 1);
                    hull.Add(q);
                }
                hull.RemoveAt(hull.Count - 1);
            }
            return hull;
        }

        static void Highlights(Graphics g, int w, int h, Camera cam, RSkeleton s)
        {
            foreach (var i in s.Highlight)
                if (i >= 0 && i < s.Count)
                {
                    var q = cam.Project(new Vec3(s.Pos[3 * i], s.Pos[3 * i + 1], s.Pos[3 * i + 2]), w, h);
                    g.FillEllipse(Brushes.OrangeRed, q.X - 4, q.Y - 4, 8, 8);
                    g.DrawEllipse(Pens.White, q.X - 4, q.Y - 4, 8, 8);
                }
        }
    }
}
