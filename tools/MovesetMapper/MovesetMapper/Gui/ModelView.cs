using System;
using System.Drawing;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>One 3D view (Core.Renderer: software, no OpenGL): the scene from an orbit camera. Left-drag orbits,
    /// right- or middle-drag pans, the wheel zooms, a double-click fits the view again. The camera fits itself when the
    /// scene's FitKey changes (another model, clip or motion), not on every frame, so a move plays in place.</summary>
    public class ModelView : Control
    {
        public RScene Scene = new RScene();
        public readonly Camera Cam = new Camera();
        public readonly Renderer.Options Options = new Renderer.Options();
        public Exception Error;               // the last render failure (the panel falls back to the 2D view)
        public event EventHandler Orbited, Failed;
        string fitted;
        bool moved;
        Point from;
        MouseButtons button;
        public long LastRenderMs;

        public ModelView()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true);
            BackColor = Color.FromArgb(232, 236, 242);
        }

        public void SetScene(RScene s)
        {
            Scene = s ?? new RScene();
            if (Scene.FitKey != fitted) Fit();
            Invalidate();
        }

        /// <summary>Fit the camera to the scene (keeping the angles).</summary>
        public void Fit()
        {
            fitted = Scene.FitKey;
            moved = false;
            Vec3 min, max;
            if (Scene.FitBounds(out min, out max) && Width > 4 && Height > 4) Cam.Fit(min, max, Width, Height);
            Invalidate();
        }

        public void SetAngles(double yaw, double pitch, bool fit)
        {
            Cam.Yaw = yaw;
            Cam.Pitch = pitch;
            if (fit) Fit(); else Invalidate();
        }

        protected override void OnSizeChanged(EventArgs e)
        {
            base.OnSizeChanged(e);
            if (!moved) Fit();
        }

        /// <summary>The picture the view shows (also for the tests).</summary>
        public Bitmap Render()
        {
            var sw = System.Diagnostics.Stopwatch.StartNew();
            var b = Renderer.Draw(Scene, Cam, Width, Height, Options);
            LastRenderMs = sw.ElapsedMilliseconds;
            return b;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            if (Error == null)
            {
                try
                {
                    using (var bmp = Render()) e.Graphics.DrawImageUnscaled(bmp, 0, 0);
                    return;
                }
                catch (Exception ex)
                {
                    Error = ex;
                    if (Failed != null) BeginInvokeSafe(() => Failed(this, EventArgs.Empty));
                }
            }
            e.Graphics.Clear(BackColor);
            using (var f = new Font(Font.FontFamily, 8f))
                e.Graphics.DrawString("The 3D view can't be drawn: " + Error.Message, f, Brushes.Firebrick, new RectangleF(4, 4, Width - 8, Height - 8));
        }

        void BeginInvokeSafe(Action a)
        {
            try { if (IsHandleCreated) BeginInvoke(a); else a(); } catch (Exception) { }
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            Focus();
            from = e.Location;
            button = e.Button;
        }

        protected override void OnMouseUp(MouseEventArgs e) { button = MouseButtons.None; }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            if (button == MouseButtons.None) return;
            int dx = e.X - from.X, dy = e.Y - from.Y;
            from = e.Location;
            moved = true;
            if (button == MouseButtons.Left)
            {
                Cam.Yaw -= dx * 0.5;
                Cam.Pitch = Math.Max(-89, Math.Min(89, Cam.Pitch + dy * 0.5));
                if (Orbited != null) Orbited(this, EventArgs.Empty);
            }
            else { Cam.PanX += dx; Cam.PanY += dy; }
            Invalidate();
        }

        protected override void OnMouseWheel(MouseEventArgs e)
        {
            moved = true;
            Zoom(e.Delta > 0 ? 1.15 : 1 / 1.15);
        }

        public void Zoom(double k)
        {
            Cam.Zoom *= k;
            Cam.PanX *= k;
            Cam.PanY *= k;
            Invalidate();
        }

        protected override void OnMouseDoubleClick(MouseEventArgs e) { Fit(); }
    }
}
