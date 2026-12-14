using System;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The preview: the source and the base side by side in 3D (or one of them, or with the mapped skeleton
    /// beside them), with camera presets, the skeleton overlay, and playback in game frames (60 a second) at a viewing
    /// speed (1/8x .. 2x), frame steps, Home / End and the loop. The old 2D skeleton view stays as "2D skeletons" and is
    /// what shows if the 3D view fails.</summary>
    public class PreviewPanel : UserControl
    {
        public readonly ModelView SourceView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView BaseView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView MappedView = new ModelView { Dock = DockStyle.Fill };
        public readonly PosePreview Flat = new PosePreview { Dock = DockStyle.Fill };
        public readonly ComboBox ShowBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 150 };
        public readonly CheckBox Bones = new CheckBox { Text = "skeleton", AutoSize = true };
        public readonly CheckBox HitboxBox = new CheckBox { Text = "hitboxes", AutoSize = true, Checked = true };
        public readonly CheckBox LoopBox = new CheckBox { Text = "loop", AutoSize = true, Checked = true };
        public readonly ComboBox SpeedBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 58 };
        public readonly Button HomeButton = new Button { Text = "|<", Width = 30 }, BackButton = new Button { Text = "<", Width = 30 },
                               ForwardButton = new Button { Text = ">", Width = 30 }, EndButton = new Button { Text = ">|", Width = 30 };
        public readonly Button FrontButton = new Button { Text = "Front", Width = 52 };
        public readonly Button SideButton = new Button { Text = "Side", Width = 52 };
        public readonly Button ResetButton = new Button { Text = "Reset", Width = 52 };
        public readonly Button PlayButton = new Button { Text = "Play", Width = 60 };
        public readonly Label Message = new Label { Dock = DockStyle.Top, AutoSize = false, Height = 0, ForeColor = Color.Firebrick };
        readonly TableLayoutPanel grid = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 1 };
        readonly Panel body = new Panel { Dock = DockStyle.Fill };
        readonly Timer timer = new Timer { Interval = 10 };
        readonly System.Diagnostics.Stopwatch clock = new System.Diagnostics.Stopwatch();
        double played;
        /// <summary>Play: this many game frames are due (the clock's time x 60 x the speed, so a slow frame or a coarse
        /// timer skips frames instead of slowing the motion down).</summary>
        public event Action<int> Advance;
        /// <summary>The frame buttons: "home", "back", "forward", "end".</summary>
        public event Action<string> Seek;
        public event EventHandler Changed;
        public static readonly string[] Speeds = { "1/8x", "1/4x", "1/2x", "1x", "2x" };
        static readonly double[] SpeedValues = { 0.125, 0.25, 0.5, 1, 2 };
        public bool Side { get; private set; }
        public bool HasMapped { get; private set; }

        public const string ShowBoth = "source | base", ShowSource = "source", ShowBase = "base", ShowAll = "source | base | mapped", Show2D = "2D skeletons";

        public PreviewPanel(bool playControls, bool mapped)
        {
            HasMapped = mapped;
            ShowBox.Items.AddRange(mapped ? new object[] { ShowBoth, ShowSource, ShowBase, ShowAll, Show2D } : new object[] { ShowBoth, ShowSource, ShowBase, Show2D });
            ShowBox.SelectedIndex = 0;
            var bar = new FlowLayoutPanel { Dock = DockStyle.Top, Height = playControls ? 60 : 32, WrapContents = true, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink };
            bar.Controls.AddRange(new Control[] { ShowBox, FrontButton, SideButton, ResetButton, Bones });
            SpeedBox.Items.AddRange(Speeds);
            SpeedBox.SelectedIndex = 3;
            if (playControls)
            {
                bar.Controls.AddRange(new Control[] { HitboxBox, PlayButton, HomeButton, BackButton, ForwardButton, EndButton, SpeedBox, LoopBox });
                var tip = new ToolTip();
                tip.SetToolTip(SpeedBox, "Playback speed (viewing only: the mapping isn't changed). 1x: 60 game frames a second.");
                tip.SetToolTip(BackButton, "One game frame back (Left on the timeline)");
                tip.SetToolTip(ForwardButton, "One game frame on (Right on the timeline)");
                tip.SetToolTip(HomeButton, "The first frame (Home)");
                tip.SetToolTip(EndButton, "The last frame (End)");
            }
            SpeedBox.SelectedIndexChanged += (s, e) => { clock.Reset(); played = 0; if (Playing) clock.Start(); };
            HomeButton.Click += (s, e) => RaiseSeek("home");
            BackButton.Click += (s, e) => RaiseSeek("back");
            ForwardButton.Click += (s, e) => RaiseSeek("forward");
            EndButton.Click += (s, e) => RaiseSeek("end");
            foreach (var v in Views)
            {
                var view = v;
                view.Orbited += (s, e) => { foreach (var o in Views.Where(o => o != view)) o.SetAngles(view.Cam.Yaw, view.Cam.Pitch, false); };
                view.Failed += (s, e) => Fallback("The 3D view failed (" + view.Error.Message + "): showing the skeletons in 2D.");
            }
            ShowBox.SelectedIndexChanged += (s, e) => { Layout3D(); if (Changed != null) Changed(this, EventArgs.Empty); };
            hitboxTip.SetToolTip(HitboxBox, "The hitboxes of the clip's rate data (its sidecar .json), live on their frames.");
            HitboxBox.CheckedChanged += (s, e) => { foreach (var v in Views) { v.Options.Hitboxes = HitboxBox.Checked; v.Invalidate(); } };
            Bones.CheckedChanged += (s, e) => { foreach (var v in Views) { v.Options.Skeleton = Bones.Checked; v.Invalidate(); } };
            FrontButton.Click += (s, e) => Preset(Camera.FrontYaw);
            SideButton.Click += (s, e) => Preset(Camera.SideYaw);
            ResetButton.Click += (s, e) => Preset(Side ? Camera.SideYaw : Camera.FrontYaw);
            PlayButton.Click += (s, e) => Playing = !Playing;
            timer.Tick += (s, e) =>
            {
                int n = (int)Math.Floor(clock.Elapsed.TotalSeconds * SlotTiming.GameFps * Speed - played + 1e-9);
                if (n <= 0) return;
                played += n;
                if (Advance != null) Advance(n);
            };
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
            set
            {
                if (value && !timer.Enabled) { clock.Reset(); played = 0; clock.Start(); }
                if (!value) clock.Stop();
                timer.Enabled = value;
                PlayButton.Text = value ? "Pause" : "Play";
            }
        }

        /// <summary>The viewing speed: 1 plays 60 game frames a second.</summary>
        public double Speed { get { return SpeedValues[Math.Max(0, SpeedBox.SelectedIndex)]; } }

        readonly ToolTip hitboxTip = new ToolTip { AutoPopDelay = 30000 };
        /// <summary>The hitbox checkbox's tooltip: what the data says it isn't sure of.</summary>
        public string HitboxNote { get { return hitboxTip.GetToolTip(HitboxBox); } set { hitboxTip.SetToolTip(HitboxBox, value ?? ""); } }

        public void RaiseSeek(string what) { if (Seek != null) Seek(what); }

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
