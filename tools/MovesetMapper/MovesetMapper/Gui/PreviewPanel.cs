using System;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The preview: the source and the base side by side in 3D (or one of them, or with the mapped skeleton
    /// beside them), with camera presets, the skeleton overlay, play / pause and the loop of the trimmed range. The old
    /// 2D skeleton view stays as "2D skeletons" and is what shows if the 3D view fails.</summary>
    public class PreviewPanel : UserControl
    {
        public readonly ModelView SourceView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView BaseView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView MappedView = new ModelView { Dock = DockStyle.Fill };
        public readonly PosePreview Flat = new PosePreview { Dock = DockStyle.Fill };
        public readonly ComboBox ShowBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 150 };
        public readonly CheckBox Bones = new CheckBox { Text = "skeleton", AutoSize = true };
        public readonly CheckBox LoopBox = new CheckBox { Text = "loop the trimmed range", AutoSize = true, Checked = true };
        public readonly Button FrontButton = new Button { Text = "Front", Width = 52 };
        public readonly Button SideButton = new Button { Text = "Side", Width = 52 };
        public readonly Button ResetButton = new Button { Text = "Reset", Width = 52 };
        public readonly Button PlayButton = new Button { Text = "Play", Width = 60 };
        public readonly Label Message = new Label { Dock = DockStyle.Top, AutoSize = false, Height = 0, ForeColor = Color.Firebrick };
        readonly TableLayoutPanel grid = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 1 };
        readonly Panel body = new Panel { Dock = DockStyle.Fill };
        readonly Timer timer = new Timer { Interval = 33 };
        public event EventHandler Tick, Changed;
        public bool Side { get; private set; }
        public bool HasMapped { get; private set; }

        public const string ShowBoth = "source | base", ShowSource = "source", ShowBase = "base", ShowAll = "source | base | mapped", Show2D = "2D skeletons";

        public PreviewPanel(bool playControls, bool mapped)
        {
            HasMapped = mapped;
            ShowBox.Items.AddRange(mapped ? new object[] { ShowBoth, ShowSource, ShowBase, ShowAll, Show2D } : new object[] { ShowBoth, ShowSource, ShowBase, Show2D });
            ShowBox.SelectedIndex = 0;
            var bar = new FlowLayoutPanel { Dock = DockStyle.Top, Height = playControls ? 60 : 32, WrapContents = true };
            bar.Controls.AddRange(new Control[] { ShowBox, FrontButton, SideButton, ResetButton, Bones });
            if (playControls) bar.Controls.AddRange(new Control[] { PlayButton, LoopBox });
            foreach (var v in Views)
            {
                var view = v;
                view.Orbited += (s, e) => { foreach (var o in Views.Where(o => o != view)) o.SetAngles(view.Cam.Yaw, view.Cam.Pitch, false); };
                view.Failed += (s, e) => Fallback("The 3D view failed (" + view.Error.Message + "): showing the skeletons in 2D.");
            }
            ShowBox.SelectedIndexChanged += (s, e) => { Layout3D(); if (Changed != null) Changed(this, EventArgs.Empty); };
            Bones.CheckedChanged += (s, e) => { foreach (var v in Views) { v.Options.Skeleton = Bones.Checked; v.Invalidate(); } };
            FrontButton.Click += (s, e) => Preset(Camera.FrontYaw);
            SideButton.Click += (s, e) => Preset(Camera.SideYaw);
            ResetButton.Click += (s, e) => Preset(Side ? Camera.SideYaw : Camera.FrontYaw);
            PlayButton.Click += (s, e) => Playing = !Playing;
            timer.Tick += (s, e) => { if (Tick != null) Tick(this, EventArgs.Empty); };
            body.Controls.Add(grid);
            body.Controls.Add(Flat);
            Controls.Add(body);
            Controls.Add(Message);
            Controls.Add(bar);
            Layout3D();
            if (!Renderer3DWorks()) Fallback("The 3D view isn't available here (" + selfTestError + "): showing the skeletons in 2D.");
        }

        public ModelView[] Views { get { return new[] { SourceView, BaseView, MappedView }; } }

        public string Mode { get { return ShowBox.SelectedItem as string ?? ShowBoth; } set { ShowBox.SelectedItem = value; } }
        public bool Use3D { get { return Mode != Show2D; } }

        void Layout3D()
        {
            bool flat = !Use3D;
            Flat.Visible = flat;
            grid.Visible = !flat;
            grid.SuspendLayout();
            grid.Controls.Clear();
            grid.ColumnStyles.Clear();
            var show = Mode == ShowSource ? new[] { SourceView } : Mode == ShowBase ? new[] { BaseView } :
                       Mode == ShowAll ? new[] { SourceView, BaseView, MappedView } : new[] { SourceView, BaseView };
            grid.ColumnCount = show.Length;
            for (int i = 0; i < show.Length; i++)
            {
                grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f / show.Length));
                grid.Controls.Add(show[i], i, 0);
            }
            grid.ResumeLayout();
        }

        /// <summary>Front or side: every view turned and fitted (the 2D view: front (X, Y) or side (Z, Y)).</summary>
        public void Preset(double yaw)
        {
            Side = yaw == Camera.SideYaw;
            foreach (var v in Views) v.SetAngles(yaw, 0, true);
            Flat.Side = Side;
            Flat.Invalidate();
        }

        public void Fallback(string why)
        {
            Message.Text = why;
            Message.Height = 30;
            Mode = Show2D;
            Layout3D();
        }

        public bool Playing
        {
            get { return timer.Enabled; }
            set { timer.Enabled = value; PlayButton.Text = value ? "Pause" : "Play"; }
        }

        /// <summary>The play rate: one timeline frame a tick at the clip's frame rate.</summary>
        public void SetFps(double fps) { timer.Interval = Math.Max(10, (int)Math.Round(1000 / Math.Max(1, Math.Min(120, fps)))); }
        public int Interval { get { return timer.Interval; } }

        public void SetScenes(RScene source, RScene based, RScene mapped)
        {
            SourceView.SetScene(source);
            BaseView.SetScene(based);
            MappedView.SetScene(mapped);
        }

        // ------------------------------------------------------------ is the 3D view usable here?
        static bool? works;
        static string selfTestError = "";

        /// <summary>Draws a triangle off-screen once; false (and the 2D view) when that fails (no System.Drawing
        /// bitmaps, out of memory ...). The renderer needs no OpenGL or graphics driver.</summary>
        public static bool Renderer3DWorks()
        {
            if (works.HasValue) return works.Value;
            if (Environment.GetEnvironmentVariable("MOVESET_MAPPER_NO_3D") == "1") { selfTestError = "MOVESET_MAPPER_NO_3D=1"; return (works = false).Value; }
            try
            {
                var s = new RScene();
                s.Meshes.Add(new RMesh { Pos = new float[] { 0, 0, 0, 1, 0, 0, 0, 1, 0 }, Tris = new[] { 0, 1, 2 } });
                var c = new Camera();
                c.Fit(new Vec3(0, 0, 0), new Vec3(1, 1, 0), 16, 16);
                using (var b = Renderer.Draw(s, c, 16, 16, new Renderer.Options { Labels = false }))
                    works = b.GetPixel(6, 9).ToArgb() != new Renderer.Options().Background;
                if (!works.Value) selfTestError = "the test triangle wasn't drawn";
            }
            catch (Exception e) { works = false; selfTestError = e.Message; }
            return works.Value;
        }
    }
}
