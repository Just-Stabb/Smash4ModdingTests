using System;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The preview: the clip (source) and the base fighter side by side in 3D (or one of them, or with the
    /// mapped skeleton beside them), with camera presets, the skeleton overlay, and playback in game frames (60 a second):
    /// Play, frame steps, Home / End and the loop for both sides, and each side's own viewing speed (1/8x .. 2x) and
    /// hitboxes above its view. The clip and the base play on their own clocks (the clip over the slot's game frames, the
    /// base over its motion's), so one side's speed or length never changes the other's; "link" puts the base back on
    /// the clip's clock (the base at the same point of the slot, at the clip's speed). The old 2D skeleton view stays as
    /// "2D skeletons" and is what shows if the 3D view fails.</summary>
    public class PreviewPanel : UserControl
    {
        public readonly ModelView SourceView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView BaseView = new ModelView { Dock = DockStyle.Fill };
        public readonly ModelView MappedView = new ModelView { Dock = DockStyle.Fill };
        public readonly PosePreview Flat = new PosePreview { Dock = DockStyle.Fill };
        public readonly ComboBox ShowBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 150 };
        public readonly CheckBox Bones = new CheckBox { Text = "skeleton", AutoSize = true };
        /// <summary>The clip's hitboxes (its rate data), on the clip and mapped views.</summary>
        public readonly CheckBox HitboxBox = new CheckBox { Text = "hitboxes", AutoSize = true, Checked = true };
        /// <summary>The base fighter's own hitboxes (its game script), on the base view.</summary>
        public readonly CheckBox BaseHitboxBox = new CheckBox { Text = "hitboxes", AutoSize = true, Checked = true };
        /// <summary>(v0.4.0) Effects: the base fighter's (its effect script's calls and sword trails) on the base view and,
        /// at the same point of the slot, on the mapped skeleton; the clip's (its data has none: off).</summary>
        public readonly CheckBox EffectBox = new CheckBox { Text = "effects", AutoSize = true, Checked = false, Enabled = false },
                                 BaseEffectBox = new CheckBox { Text = "effects", AutoSize = true, Checked = true },
                                 MappedEffectBox = new CheckBox { Text = "effects", AutoSize = true, Checked = true };
        /// <summary>(v0.4.0) Each side's frame controls under its view, as the Hitbox Viewer's: the slider, the steps and the
        /// frame counter (the real frame and the animation frame, both boxes to type into).</summary>
        public readonly FrameBar SourceBar = new FrameBar { Dock = DockStyle.Bottom }, BaseBar = new FrameBar { Dock = DockStyle.Bottom };
        public readonly CheckBox LoopBox = new CheckBox { Text = "loop", AutoSize = true, Checked = true };
        /// <summary>Off (the default): the base plays on its own clock at its own speed. On: at the clip's point and speed.</summary>
        public readonly CheckBox LinkBox = new CheckBox { Text = "link base to clip", AutoSize = true };
        /// <summary>The clip's viewing speed (and the mapped view's), and the base's.</summary>
        public readonly ComboBox SpeedBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 58 };
        public readonly ComboBox BaseSpeedBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 58 };
        public readonly Button HomeButton = new Button { Text = "|<", Width = 30 }, BackButton = new Button { Text = "<", Width = 30 },
                               ForwardButton = new Button { Text = ">", Width = 30 }, EndButton = new Button { Text = ">|", Width = 30 };
        public readonly Button FrontButton = new Button { Text = "Front", Width = 52 };
        public readonly Button SideButton = new Button { Text = "Side", Width = 52 };
        public readonly Button ResetButton = new Button { Text = "Reset", Width = 52 };
        public readonly Button PlayButton = new Button { Text = "Play", Width = 60 };
        /// <summary>Each view's strip: its title and (with play controls) its speed and hitboxes.</summary>
        public readonly Label SourceCaption = new Label { Text = "clip", AutoSize = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold), Padding = new Padding(0, 5, 0, 0) },
                              BaseCaption = new Label { Text = "base fighter", AutoSize = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold), Padding = new Padding(0, 5, 0, 0) },
                              MappedCaption = new Label { Text = "mapped (the clip's speed)", AutoSize = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold), Padding = new Padding(0, 5, 0, 0) };
        public readonly Label Message = new Label { Dock = DockStyle.Top, AutoSize = false, Height = 0, ForeColor = Color.Firebrick };
        readonly TableLayoutPanel grid = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 1 };
        readonly Panel body = new Panel { Dock = DockStyle.Fill };
        readonly Panel sourceCol = new Panel { Dock = DockStyle.Fill }, baseCol = new Panel { Dock = DockStyle.Fill }, mappedCol = new Panel { Dock = DockStyle.Fill };
        readonly Timer timer = new Timer { Interval = 10 };
        static readonly System.Diagnostics.Stopwatch wall = System.Diagnostics.Stopwatch.StartNew();
        /// <summary>The play clocks (Core.PlayClock): the clip's and the base's game frame worked out from the time on every tick.</summary>
        public readonly PlayClock Clock = new PlayClock(), BaseClock = new PlayClock();
        /// <summary>The time in seconds (a monotonic clock; the tests set their own).</summary>
        public Func<double> Now = () => wall.Elapsed.TotalSeconds;
        /// <summary>The clip side's game frames (the loop's length) and the frame it shows (where play starts); the base's.</summary>
        public Func<int> PlayTotal = () => 1, PlayFrame = () => 0, BaseTotal = () => 1, BaseFrame = () => 0;
        bool ticking;
        /// <summary>Play: show these game frames (each clock's frame at the tick's time): the clip's, and the base's (not
        /// raised while linked: the page puts the base at the clip's point).</summary>
        public event Action<int> Play, BasePlay;
        /// <summary>The frame buttons: "home", "back", "forward", "end".</summary>
        public event Action<string> Seek;
        public event EventHandler Changed;
        public static readonly string[] Speeds = { "1/8x", "1/4x", "1/2x", "1x", "2x" };
        static readonly double[] SpeedValues = { 0.125, 0.25, 0.5, 1, 2 };
        public bool Side { get; private set; }
        public bool HasMapped { get; private set; }
        readonly bool controls;

        public const string ShowBoth = "source | base", ShowSource = "source", ShowBase = "base", ShowAll = "source | base | mapped", Show2D = "2D skeletons";

        public PreviewPanel(bool playControls, bool mapped)
        {
            HasMapped = mapped;
            controls = playControls;
            ShowBox.Items.AddRange(mapped ? new object[] { ShowBoth, ShowSource, ShowBase, ShowAll, Show2D } : new object[] { ShowBoth, ShowSource, ShowBase, Show2D });
            ShowBox.SelectedIndex = 0;
            var bar = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 32, WrapContents = true, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink };
            bar.Controls.AddRange(new Control[] { ShowBox, FrontButton, SideButton, ResetButton, Bones });
            foreach (var sb in new[] { SpeedBox, BaseSpeedBox }) { sb.Items.AddRange(Speeds); sb.SelectedIndex = 3; }
            var tip = new ToolTip { AutoPopDelay = 20000 };
            tip.SetToolTip(this, "Drag: turn, right-drag: move, wheel: zoom, double-click: fit");
            foreach (var v in Views) tip.SetToolTip(v, "Drag: turn, right-drag: move, wheel: zoom, double-click: fit");
            sourceCol.Controls.Add(SourceView);
            baseCol.Controls.Add(BaseView);
            mappedCol.Controls.Add(MappedView);
            var strips = new[] { Tuple.Create(sourceCol, SourceCaption), Tuple.Create(baseCol, BaseCaption), Tuple.Create(mappedCol, MappedCaption) };
            foreach (var st in strips)
            {
                var strip = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 28, WrapContents = false, Padding = new Padding(2, 0, 0, 0) };
                strip.Controls.Add(st.Item2);
                if (playControls && st.Item1 == sourceCol) strip.Controls.AddRange(new Control[] { Spacer(), Small("speed"), SpeedBox, HitboxBox, EffectBox });
                if (playControls && st.Item1 == baseCol) strip.Controls.AddRange(new Control[] { Spacer(), Small("speed"), BaseSpeedBox, BaseHitboxBox, BaseEffectBox });
                if (playControls && st.Item1 == mappedCol) strip.Controls.AddRange(new Control[] { Spacer(), MappedEffectBox });
                st.Item1.Controls.Add(strip);
                if (playControls && st.Item1 == sourceCol) { st.Item1.Controls.Add(SourceBar); SourceBar.AnimLabel.Text = "clip"; SourceBar.AnimLabel.Tag = "clip frame"; }
                if (playControls && st.Item1 == baseCol) st.Item1.Controls.Add(BaseBar);
            }
            if (playControls)
            {
                bar.Controls.AddRange(new Control[] { Spacer(), PlayButton, HomeButton, BackButton, ForwardButton, EndButton, LoopBox, LinkBox });
                tip.SetToolTip(SpeedBox, "The clip's playback speed (viewing only: the mapping isn't changed; the clip's motion rates are the slot's). 1x: 60 game frames a second.");
                tip.SetToolTip(BaseSpeedBox, "The base fighter's playback speed (viewing only, the clip's isn't changed). 1x: 60 game frames a second.");
                tip.SetToolTip(LinkBox, "Off: the base plays on its own clock at its own speed. On: the base shows the same point of the slot as the clip, at the clip's speed.");
                tip.SetToolTip(BackButton, "One game frame back (Left on the timeline)");
                tip.SetToolTip(ForwardButton, "One game frame on (Right on the timeline)");
                tip.SetToolTip(HomeButton, "The first frame (Home)");
                tip.SetToolTip(EndButton, "The last frame (End)");
                tip.SetToolTip(EffectBox, "The clip's effects: its data has none (ASBR's motion PRM holds no effect calls: its effects are particle " +
                    "and trail chunks of the animation files, not read). The base fighter's are on its view.");
                tip.SetToolTip(BaseEffectBox, "The base fighter's effects, as Sm4shCommand's Hitbox Viewer marks them: each effect call of its scripts " +
                    "(EFFECT, EFFECT_FOLLOW, LANDING_EFFECT ...) at its bone + offset, turned and sized as the call says, in its colour " +
                    "(LAST_EFFECT_SET_COLOR ...), labelled with its id and name, dashed while it stays where it was started (a one-shot); " +
                    "the sword trails as a band.");
                tip.SetToolTip(MappedEffectBox, "The base fighter's effects on the mapped skeleton, at the same point of the slot: where its effect " +
                    "calls would land on the new animation.");
                tip.SetToolTip(BaseHitboxBox, "The base fighter's own hitboxes: its game script (and its effect / sound / expression scripts) run as Sm4shCommand's Hitbox Viewer runs them, in the viewer's colours.");
            }
            SpeedBox.SelectedIndexChanged += (s, e) => { if (LinkBox.Checked && BaseSpeedBox.SelectedIndex != SpeedBox.SelectedIndex) BaseSpeedBox.SelectedIndex = SpeedBox.SelectedIndex; Rebase(); };
            BaseSpeedBox.SelectedIndexChanged += (s, e) => RebaseBase();
            LoopBox.CheckedChanged += (s, e) => { Rebase(); RebaseBase(); };
            LinkBox.CheckedChanged += (s, e) =>
            {
                if (LinkBox.Checked) BaseSpeedBox.SelectedIndex = SpeedBox.SelectedIndex;
                BaseSpeedBox.Enabled = !LinkBox.Checked;
                RebaseBase();
                if (Changed != null) Changed(this, EventArgs.Empty);
            };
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
            HitboxBox.CheckedChanged += (s, e) => { foreach (var v in new[] { SourceView, MappedView }) { v.Options.Hitboxes = HitboxBox.Checked; v.Invalidate(); } };
            BaseHitboxBox.CheckedChanged += (s, e) => { BaseView.Options.Hitboxes = BaseHitboxBox.Checked; BaseView.Invalidate(); };
            BaseEffectBox.CheckedChanged += (s, e) => { BaseView.Options.Effects = BaseEffectBox.Checked; BaseView.Invalidate(); };
            MappedEffectBox.CheckedChanged += (s, e) => { if (Changed != null) Changed(this, EventArgs.Empty); };
            SourceView.Options.Effects = false;
            Bones.CheckedChanged += (s, e) => { foreach (var v in Views) { v.Options.Skeleton = Bones.Checked; v.Invalidate(); } };
            FrontButton.Click += (s, e) => Preset(Camera.FrontYaw);
            SideButton.Click += (s, e) => Preset(Camera.SideYaw);
            ResetButton.Click += (s, e) => Preset(Side ? Camera.SideYaw : Camera.FrontYaw);
            PlayButton.Click += (s, e) => Playing = !Playing;
            timer.Tick += (s, e) => PlayTick();
            body.Controls.Add(grid);
            body.Controls.Add(Flat);
            Controls.Add(body);
            Controls.Add(Message);
            Controls.Add(bar);
            Layout3D();
            if (!Renderer3DWorks()) Fallback("The 3D view isn't available here (" + selfTestError + "): showing the skeletons in 2D.");
        }

        static Label Small(string t) { return new Label { Text = t, AutoSize = true, ForeColor = Color.DimGray, Padding = new Padding(0, 6, 0, 0) }; }
        static Control Spacer() { return new Label { Width = 10, AutoSize = false }; }

        public ModelView[] Views { get { return new[] { SourceView, BaseView, MappedView }; } }

        public string Mode { get { return ShowBox.SelectedItem as string ?? ShowBoth; } set { ShowBox.SelectedItem = value; } }
        public bool Use3D { get { return Mode != Show2D; } }
        public bool Linked { get { return LinkBox.Checked; } set { LinkBox.Checked = value; } }

        void Layout3D()
        {
            bool flat = !Use3D;
            Flat.Visible = flat;
            grid.Visible = !flat;
            grid.SuspendLayout();
            grid.Controls.Clear();
            grid.ColumnStyles.Clear();
            var show = Mode == ShowSource ? new[] { sourceCol } : Mode == ShowBase ? new[] { baseCol } :
                       Mode == ShowAll ? new[] { sourceCol, baseCol, mappedCol } : new[] { sourceCol, baseCol };
            foreach (var c in new[] { sourceCol, baseCol, mappedCol }) c.Visible = show.Contains(c);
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

        bool playing;
        public bool Playing
        {
            get { return playing; }
            set
            {
                if (value && !playing)
                {
                    playing = true;
                    // each side from the frame it shows; from the start again when play without loop ended on its last frame
                    double now = Now();
                    int f = StartOf(PlayTotal(), PlayFrame());
                    Clock.Restart(f, now, Speed);
                    if (f != PlayFrame() && Play != null) Play(f);
                    int b = StartOf(BaseTotal(), BaseFrame());
                    BaseClock.Restart(b, now, BaseSpeed);
                    if (!Linked && b != BaseFrame() && BasePlay != null) BasePlay(b);
                }
                playing = value;
                timer.Enabled = value;
                PlayButton.Text = value ? "Pause" : "Play";
            }
        }

        int StartOf(int total, int frame)
        {
            total = Math.Max(1, total);
            int f = Math.Max(0, Math.Min(total - 1, frame));
            return !LoopBox.Checked && f >= total - 1 ? 0 : f;
        }

        /// <summary>A timer tick: each clock's game frame now, shown (the page's Play / BasePlay handlers); without loop, a
        /// side holds its last frame and play stops once both have ended. A tick never runs inside another (a frame that
        /// pumps messages), and a failure stops play before it's reported, so it can't repeat on every tick.</summary>
        public void PlayTick()
        {
            if (!playing || ticking) return;
            ticking = true;
            try
            {
                double now = Now();
                Clock.Total = Math.Max(1, PlayTotal());
                Clock.Loop = LoopBox.Checked;
                int f = Clock.FrameAt(now);
                bool ended = Clock.Ended;
                int b = -1;
                if (!Linked)
                {
                    BaseClock.Total = Math.Max(1, BaseTotal());
                    BaseClock.Loop = LoopBox.Checked;
                    b = BaseClock.FrameAt(now);
                    ended = ended && BaseClock.Ended;
                }
                if (ended) Playing = false;
                if (Play != null) Play(f);
                if (b >= 0 && BasePlay != null) BasePlay(b);
            }
            catch (Exception) { Playing = false; throw; }
            finally { ticking = false; }
        }

        /// <summary>The user moved the clip's frame (a click, a key, a button, another piece or slot, an edit) or changed
        /// its speed or the loop while playing: the clip plays on from the frame shown. Ignored inside a tick, so nothing
        /// the page does while showing a frame can move the clock.</summary>
        public void Rebase()
        {
            if (!playing || ticking) return;
            int total = Math.Max(1, PlayTotal());
            Clock.Restart(Math.Max(0, Math.Min(total - 1, PlayFrame())), Now(), Speed);
        }

        /// <summary>The same for the base's clock (its frame moved, its speed changed).</summary>
        public void RebaseBase()
        {
            if (!playing || ticking) return;
            int total = Math.Max(1, BaseTotal());
            BaseClock.Restart(Math.Max(0, Math.Min(total - 1, BaseFrame())), Now(), BaseSpeed);
        }

        /// <summary>The viewing speeds: 1 plays 60 game frames a second. The base's is the clip's while linked.</summary>
        public double Speed { get { return SpeedValues[Math.Max(0, SpeedBox.SelectedIndex)]; } }
        public double BaseSpeed { get { return Linked ? Speed : SpeedValues[Math.Max(0, BaseSpeedBox.SelectedIndex)]; } }

        readonly ToolTip hitboxTip = new ToolTip { AutoPopDelay = 30000 };
        /// <summary>The hitbox checkbox's tooltip: what the data says it isn't sure of.</summary>
        public string HitboxNote
        {
            get { return hitboxTip.GetToolTip(HitboxBox); }
            set { if ((value ?? "") != HitboxNote) hitboxTip.SetToolTip(HitboxBox, value ?? ""); }     // not on every frame played
        }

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
