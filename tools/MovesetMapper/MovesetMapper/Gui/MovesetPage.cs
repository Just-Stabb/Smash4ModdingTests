using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;
using MovesetMapper.Fbx;

namespace MovesetMapper.Gui
{
    /// <summary>Tab 3: the slot list (the base's motions grouped, named as Sm4shCommand names their scripts; undecided ones
    /// highlighted; slot actions under "Slots") and the selected slot's editor: what the slot uses (undecided, the base's
    /// animation, source clips) over the preview, which takes most of the page (the clip and the base fighter side by
    /// side, each with its own speed and hitboxes), the timeline and the result under it, and the editors grouped in tabs:
    /// Clip (the pieces, each trimmed), Motion rate (the clip's rates), Base fighter (its motion, script and hit frames),
    /// Output (length, hold, facing turn, body height) and Notes.</summary>
    public class MovesetPage : UserControl
    {
        readonly MainForm main;
        public readonly TreeView Slots = new TreeView { Dock = DockStyle.Fill, HideSelection = false, FullRowSelect = true, ShowLines = false };
        public readonly TextBox Filter = new TextBox { Width = 150 };
        public readonly CheckBox UndecidedOnly = new CheckBox { Text = "undecided only", AutoSize = true };
        public readonly Label Header = new Label { AutoSize = true, Font = new Font(SystemFonts.DefaultFont.FontFamily, 11f, FontStyle.Bold) };
        public readonly Button SlotsButton = new Button { Text = "Slots \u25BE", AutoSize = true };
        public readonly ContextMenuStrip SlotsMenu = new ContextMenuStrip();
        public readonly TabControl EditorTabs = new TabControl { Dock = DockStyle.Fill };
        public readonly TabPage ClipTab = new TabPage("Clip"), RateTab = new TabPage("Motion rate"), BaseTab = new TabPage("Base fighter"),
                               OutputTab = new TabPage("Output"), NotesTab = new TabPage("Notes");
        public readonly Label BaseInfo = new Label { Dock = DockStyle.Fill, Padding = new Padding(4) };
        // (v0.4.0) Sm4shCommand's pieces: the list in its order, the Hitbox Viewer's hitbox and effect lists, the scripts
        public readonly ComboBox ListMode = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 130 };
        public const string ListAcmd = "Sm4shCommand", ListGroups = "groups";
        public readonly TabPage HitTab = new TabPage("Hitboxes"), EffectTab = new TabPage("Effects"), GameTab = new TabPage("Game"),
                               EffectScriptTab = new TabPage("Effect"), SoundTab = new TabPage("Sound"), ExpressionTab = new TabPage("Expression");
        public readonly DataGridView HitGrid = Grid(), EffectGrid = Grid();
        public readonly TextBox HitDetails = new TextBox { Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Dock = DockStyle.Right, Width = 330,
                                                           Font = new Font(FontFamily.GenericMonospace, 8.25f) };
        public readonly Label EffectNote = new Label { Dock = DockStyle.Bottom, Height = 30, ForeColor = Color.DimGray };
        /// <summary>The read-only ACMD views by kind ("game", "effect", "sound", "expression"), built when their tab is shown.</summary>
        public readonly Dictionary<string, ScriptView> ScriptViews = new Dictionary<string, ScriptView>();
        readonly Dictionary<string, string> scriptFor = new Dictionary<string, string>();
        /// <summary>The hitbox (its id; a grab box 100000 + id) and the effect (its index) picked in the lists: drawn picked.</summary>
        public int SelectedHitbox = -1, SelectedEffect = -1;
        readonly Dictionary<string, string> listPrefix = new Dictionary<string, string>();
        bool gridFilling, keepGrid;

        static DataGridView Grid()
        {
            return new DataGridView
            {
                Dock = DockStyle.Fill, ReadOnly = true, AllowUserToAddRows = false, AllowUserToDeleteRows = false, AllowUserToResizeRows = false,
                RowHeadersVisible = false, SelectionMode = DataGridViewSelectionMode.FullRowSelect, MultiSelect = false,
                AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.AllCells, BackgroundColor = SystemColors.Window,
            };
        }
        readonly SplitContainer previewSplit = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Horizontal, FixedPanel = FixedPanel.Panel2 };
        public readonly Label SubHeader = new Label { AutoSize = true, ForeColor = Color.DimGray };
        public readonly RadioButton UseNone = new RadioButton { Text = "Undecided", AutoSize = true };
        public readonly RadioButton UseBase = new RadioButton { Text = "Keep the base animation", AutoSize = true };
        public readonly RadioButton UseSource = new RadioButton { Text = "From source clips", AutoSize = true };
        public readonly ListView Pieces = new ListView { View = View.Details, FullRowSelect = true, HideSelection = false, Height = 96, Dock = DockStyle.Top, MultiSelect = false };
        public readonly ComboBox ClipPicker = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 260 };
        public readonly Timeline Timeline = new Timeline { Dock = DockStyle.Top };
        public readonly NumericUpDown FirstBox = new NumericUpDown { Width = 60, Maximum = 100000 }, LastBox = new NumericUpDown { Width = 60, Maximum = 100000 };
        public readonly ComboBox LengthMode = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 190 };
        public readonly NumericUpDown LengthFrames = new NumericUpDown { Width = 60, Minimum = 1, Maximum = 65535, Value = 30 };
        public readonly NumericUpDown HoldBox = new NumericUpDown { Width = 60, Maximum = 10000 };
        public readonly CheckBox YawDefault = new CheckBox { Text = "default", AutoSize = true, Checked = true };
        public readonly NumericUpDown YawBox = new NumericUpDown { Width = 70, Minimum = -180, Maximum = 180, DecimalPlaces = 1 };
        public readonly CheckBox HeightOn = new CheckBox { Text = "hold the hips at", AutoSize = true };
        public readonly NumericUpDown HeightBox = new NumericUpDown { Width = 70, Minimum = -1000, Maximum = 1000, DecimalPlaces = 2, Increment = 0.1m };
        public readonly Label Result = new Label { Dock = DockStyle.Top, Height = 20, AutoEllipsis = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold), Padding = new Padding(2, 3, 0, 0) };
        public readonly TextBox Notes = new TextBox { Multiline = true, ScrollBars = ScrollBars.Vertical, Dock = DockStyle.Fill, AcceptsReturn = true };
        public readonly PreviewPanel Preview = new PreviewPanel(true, true) { Dock = DockStyle.Fill };
        // the motion rates
        public readonly ListView RateList = new ListView { View = View.Details, FullRowSelect = true, HideSelection = false, Height = 92, Dock = DockStyle.Top, MultiSelect = false };
        public readonly NumericUpDown RateFromBox = new NumericUpDown { Width = 60, Minimum = 0, Maximum = 100000 };
        public readonly NumericUpDown RateValueBox = new NumericUpDown { Width = 64, Minimum = 0.001m, Maximum = 100, DecimalPlaces = 3, Increment = 0.25m, Value = 1 };
        public readonly Button RateAdd = new Button { Text = "Add", Width = 50 }, RateAddAtPlayhead = new Button { Text = "Add at playhead", AutoSize = true },
                               RateChange = new Button { Text = "Change", Width = 60 }, RateRemove = new Button { Text = "Remove", Width = 60 },
                               RateFill = new Button { Text = "Fill from the clip's data", AutoSize = true };
        public readonly ComboBox RatesFromBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 330 };
        public const string RatesNone = "none / manual";
        readonly Panel editor = new Panel { Dock = DockStyle.Fill };
        Control[] sourceOnly = new Control[0];
        readonly ToolTip tips = new ToolTip { AutoPopDelay = 30000 };
        public SlotInfo Current { get; private set; }
        /// <summary>The game frame shown (60 a second; 0 .. the slot's Total - 1).</summary>
        public int GameFrame { get; private set; }
        /// <summary>The slot's timing (null: not a source slot with clips).</summary>
        public SlotTiming Timing { get; private set; }
        int baseGame;
        /// <summary>The base fighter's game frame shown (its own clock's; linked: the clip's point of the slot).</summary>
        public int BaseGame { get { return Preview.Linked ? BaseGameOf(GameFrame) : Math.Max(0, Math.Min(BaseGameFrames - 1, baseGame)); } }
        /// <summary>The game frames the base's move lasts (its script's run, else its motion's frames).</summary>
        public int BaseGameFrames
        {
            get
            {
                if (Current == null || !Current.Frames.HasValue) return 1;
                return main.Project.Base != null ? main.Project.Base.GameFrames(Current) : Math.Max(1, Current.Frames.Value);
            }
        }
        bool following;
        bool loading;

        public static readonly Color UndecidedBack = Color.FromArgb(255, 225, 225);

        public MovesetPage(MainForm main)
        {
            this.main = main;
            Padding = new Padding(4);
            var split = new SplitContainer { Dock = DockStyle.Fill, FixedPanel = FixedPanel.Panel1 };

            // ---- the slot list (its actions under "Slots")
            var filterRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            filterRow.Controls.Add(new Label { Text = "Find:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            Filter.Width = 110;
            filterRow.Controls.Add(Filter);
            filterRow.Controls.Add(UndecidedOnly);
            Filter.TextChanged += (s, e) => Rebuild();
            UndecidedOnly.CheckedChanged += (s, e) => Rebuild();
            var listButtons = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 34, WrapContents = false };
            SlotsMenu.Items.Add("New slot...", null, (s, e) => NewSlotDialog());
            SlotsMenu.Items.Add("Remove this new slot", null, (s, e) => RemoveNewSlot());
            SlotsMenu.Items.Add("Keep the base for every undecided slot", null, (s, e) => KeepBaseForUndecided());
            SlotsButton.Click += (s, e) => SlotsMenu.Show(SlotsButton, new Point(0, SlotsButton.Height));
            listButtons.Controls.Add(SlotsButton);
            ListMode.Items.AddRange(new object[] { ListAcmd, ListGroups });
            ListMode.SelectedIndex = 0;
            ListMode.SelectedIndexChanged += (s, e) => Rebuild();
            listButtons.Controls.Add(new Label { Text = "List:", AutoSize = true, Padding = new Padding(4, 7, 0, 0) });
            listButtons.Controls.Add(ListMode);
            tips.SetToolTip(ListMode, "Sm4shCommand: the scripts as Sm4shCommand's tree lists them (ACMD, by animation ID: motion.mtable's " +
                "order, \"0x2A - Attack11\"; the ones it doesn't list after them), other motion folders and new slots after. Groups: by move kind.");
            Slots.AfterSelect += (s, e) => { var si = e.Node.Tag as SlotInfo; if (si != null) Select(si); };
            split.Panel1.Controls.Add(Slots);
            split.Panel1.Controls.Add(filterRow);
            split.Panel1.Controls.Add(listButtons);

            // ---- the slot's header: its name, its base motion, what it uses
            var head = new Panel { Dock = DockStyle.Top, Height = 46 };
            var names = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false };
            names.Controls.Add(Header);
            names.Controls.Add(SubHeader);
            var useRow = new FlowLayoutPanel { Dock = DockStyle.Right, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink, WrapContents = false, Padding = new Padding(0, 4, 0, 0) };
            useRow.Controls.Add(new Label { Text = "Use:", AutoSize = true, Padding = new Padding(0, 5, 0, 0) });
            UseBase.Text = "the base's animation";
            UseSource.Text = "source clips";
            useRow.Controls.AddRange(new Control[] { UseNone, UseBase, UseSource });
            foreach (var r in new[] { UseNone, UseBase, UseSource }) r.CheckedChanged += (s, e) => { if (((RadioButton)s).Checked) UseChanged(); };
            head.Controls.Add(names);
            head.Controls.Add(useRow);

            // ---- Clip: the pieces (joined in order), the picker, the trim
            foreach (var c in new[] { "#", "Source", "Clip", "First", "Last", "Frames" })
                Pieces.Columns.Add(c, c == "Clip" ? 200 : c == "Source" ? 110 : c == "#" ? 28 : 56);
            Pieces.Dock = DockStyle.Fill;
            Pieces.SelectedIndexChanged += (s, e) => ShowPiece();
            var clipRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            var add = new Button { Text = "Add", Width = 60 };
            var remove = new Button { Text = "Remove", Width = 64 };
            var up = new Button { Text = "Up", Width = 44 };
            var down = new Button { Text = "Down", Width = 50 };
            add.Click += (s, e) => AddPiece();
            remove.Click += (s, e) => RemovePiece();
            up.Click += (s, e) => MovePiece(-1);
            down.Click += (s, e) => MovePiece(1);
            clipRow.Controls.AddRange(new Control[] { ClipPicker, add, remove, up, down, Gap(), Caption("First:"), FirstBox, Caption("Last:"), LastBox });
            tips.SetToolTip(Pieces, "The clips, joined in order. Frames: the clip's own numbers (0 = its first frame), the last included.");
            tips.SetToolTip(FirstBox, "The first frame used (or drag the timeline's left handle)");
            tips.SetToolTip(LastBox, "The last frame used (or drag the timeline's right handle)");
            FirstBox.ValueChanged += (s, e) => TrimChanged((int)FirstBox.Value, -1);
            LastBox.ValueChanged += (s, e) => TrimChanged(-1, (int)LastBox.Value);
            Timeline.RangeChanged += (s, e) => TrimChanged(Timeline.First, Timeline.Last);
            Timeline.CurrentChanged += (s, e) => TimelineClicked();
            Timeline.Seek += SeekTo;
            Timeline.Hint = "The selected clip: drag the blue handles to trim, click to show a frame. The rates (band, each from the real frame it " +
                "starts on), the real frames (ticks: one a game frame, the purple numbers: frame 1 = the first, as FRAME() counts), the clip's hit " +
                "frames (red), the base fighter's (blue) and its effects (violet), at the same point of the slot.";
            Timeline.Describe = TimelineTip;
            ClipTab.Controls.Add(Pieces);
            ClipTab.Controls.Add(clipRow);

            // ---- Motion rate: the clip's rates (the slot's: ME_ANM_SPEED_SET-like)
            foreach (var c in new[] { "From frame", "Rate", "Origin", "Real frame" }) RateList.Columns.Add(c, c == "Origin" ? 150 : c == "Real frame" ? 70 : 66);
            RateList.Dock = DockStyle.Left;   // the list beside the boxes, so a short window still shows its rows
            RateList.Width = 360;
            RateList.SelectedIndexChanged += (s, e) => RateSelected();
            var r0 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            r0.Controls.AddRange(new Control[] { Caption("Rates from:"), RatesFromBox, RateFill });
            RatesFromBox.SelectedIndexChanged += (s, e) => RatesFromChanged();
            var r1 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            r1.Controls.AddRange(new Control[] { Caption("From:"), RateFromBox, Caption("rate:"), RateValueBox, RateAdd, RateChange, RateRemove, RateAddAtPlayhead });
            RateFill.Text = "Fill from the clip's data";
            tips.SetToolTip(RateList, "Like ME_ANM_SPEED_SET: from a source frame on, the clips play this many times as fast. Frames count as First / Last do " +
                "(the clip's own numbers); with several clips they go on across the joined clips. The first row starts at the first frame; before " +
                "any row the rate is 1. A fixed length keeps the rates' shape and scales every rate by one factor to fit it. These are the " +
                "clip's (the slot's) rates: the base fighter's own rate is its script's (Set_Frame_Duration), read only.");
            RateAdd.Click += (s, e) => AddRate((int)RateFromBox.Value, (double)RateValueBox.Value);
            RateAddAtPlayhead.Click += (s, e) => AddRateAtPlayhead();
            RateChange.Click += (s, e) => ChangeRate();
            RateRemove.Click += (s, e) => RemoveRate();
            RateFill.Click += (s, e) => FillRatesFromData();
            var rateSide = new Panel { Dock = DockStyle.Fill, Padding = new Padding(6, 0, 0, 0) };
            rateSide.Controls.Add(r1);
            rateSide.Controls.Add(r0);
            RateTab.Controls.Add(RateList);
            RateTab.Controls.Add(rateSide);
            rateSide.BringToFront();

            // ---- Base fighter: its motion, script, game frames and hit frames (its speed and hitboxes: over its view)
            BaseTab.Controls.Add(BaseInfo);

            // ---- Output: length, hold, facing, height
            var t1 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            LengthMode.Items.AddRange(new object[] { "the source's length", "match the base motion", "a number of frames:" });
            t1.Controls.AddRange(new Control[] { Caption("Length:"), LengthMode, LengthFrames, Gap(), Caption("Hold the last frame:"), HoldBox });
            var t2 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30, WrapContents = false };
            t2.Controls.AddRange(new Control[] { Caption("Facing turn (yaw):"), YawDefault, YawBox, Gap(), Caption("Body height:"), HeightOn, HeightBox });
            OutputTab.Controls.Add(t2);
            OutputTab.Controls.Add(t1);
            LengthMode.SelectedIndexChanged += (s, e) => Edit(en =>
            {
                en.Length = LengthMode.SelectedIndex == 1 ? "base" : LengthMode.SelectedIndex == 2 ? "frames" : "source";
                if (en.Length == "frames" && en.LengthFrames <= 0) en.LengthFrames = (int)LengthFrames.Value;     // the number shown
            });
            LengthFrames.ValueChanged += (s, e) => Edit(en => en.LengthFrames = (int)LengthFrames.Value);
            HoldBox.ValueChanged += (s, e) => Edit(en => en.Hold = (int)HoldBox.Value);
            YawDefault.CheckedChanged += (s, e) => Edit(en => en.Yaw = YawDefault.Checked ? (double?)null : (double)YawBox.Value);
            YawBox.ValueChanged += (s, e) => { if (!loading && YawDefault.Checked) { loading = true; YawDefault.Checked = false; loading = false; } Edit(en => en.Yaw = (double)YawBox.Value); };
            HeightOn.CheckedChanged += (s, e) => Edit(en => en.Height = HeightOn.Checked ? (double?)HeightBox.Value : null);
            HeightBox.ValueChanged += (s, e) => { if (!loading && !HeightOn.Checked) { loading = true; HeightOn.Checked = true; loading = false; } Edit(en => en.Height = (double)HeightBox.Value); };

            // ---- Notes
            NotesTab.Controls.Add(Notes);
            Notes.Dock = DockStyle.Fill;
            Notes.MinimumSize = new Size(100, 60);        // (Mono keeps a multiline box one line high otherwise)
            tips.SetToolTip(Notes, "Anything that isn't an animation: charging, holding, stances, command grabs, multi-part specials ...");
            Notes.TextChanged += (s, e) => Edit(en => en.Notes = Notes.Text, false);
            BuildViewerTabs();
            EditorTabs.TabPages.AddRange(new[] { ClipTab, RateTab, BaseTab, OutputTab, NotesTab, HitTab, EffectTab, GameTab, EffectScriptTab, SoundTab, ExpressionTab });
            EditorTabs.SelectedIndexChanged += (s, e) => FillViewerTab();
            sourceOnly = new Control[] { clipRow, Pieces, RateList, r0, r1, t1, t2 };

            // ---- the preview over the timeline, the result and the tabs
            Preview.PlayTotal = () => TotalFrames;
            Preview.PlayFrame = () => GameFrame;
            Preview.BaseTotal = () => BaseGameFrames;
            Preview.BaseFrame = () => BaseGame;
            Preview.Play += ShowGameFrame;
            Preview.BasePlay += ShowBaseGameFrame;
            Preview.Seek += SeekTo;
            Preview.Changed += (s, e) => UpdatePreview();
            Preview.SourceBar.FrameChosen += r => ShowGameFrame(r - 1);
            Preview.SourceBar.AnimChosen += ClipFrameChosen;
            Preview.BaseBar.FrameChosen += r => GoBase(r - 1);
            Preview.BaseBar.AnimChosen += a => { if (main.Project.Base != null && Current != null && Current.Frames.HasValue) GoBase(main.Project.Base.GameOfAnim(Current, a)); };
            previewSplit.Panel1.Controls.Add(Preview);
            var bottom = previewSplit.Panel2;
            bottom.Controls.Add(EditorTabs);
            bottom.Controls.Add(Result);
            bottom.Controls.Add(Timeline);
            previewSplit.Panel1MinSize = 200;
            previewSplit.Panel2MinSize = 150;
            editor.Controls.Add(previewSplit);
            editor.Controls.Add(head);
            split.Panel2.Controls.Add(editor);
            Controls.Add(split);
            split.Panel1MinSize = 180;
            // the list's width and the editor's height once the page has its size (set earlier, they are clamped to the size
            // the splits had then): the preview gets the rest
            bool placed = false;
            split.SizeChanged += (s, e) => { if (!placed && split.Width > 700) { placed = true; split.SplitterDistance = split.Width >= 1400 ? 300 : 250; } };
            previewSplit.SizeChanged += (s, e) => PlaceEditor();
            ShowSlot();
        }

        int editorHeight = -1;

        /// <summary>The editor under the preview: 300 pixels (less in a small window: 45%), the preview the rest.</summary>
        void PlaceEditor()
        {
            int h = previewSplit.Height;
            if (h < previewSplit.Panel1MinSize + previewSplit.Panel2MinSize + 10) return;
            int want = editorHeight > 0 ? editorHeight : Math.Max(previewSplit.Panel2MinSize, Math.Min(300, h * 9 / 20));
            int d = Math.Max(previewSplit.Panel1MinSize, h - want - previewSplit.SplitterWidth);
            if (Math.Abs(previewSplit.SplitterDistance - d) > 1) previewSplit.SplitterDistance = d;
        }

        static Label Caption(string t) { return new Label { Text = t, AutoSize = true, Padding = new Padding(0, 6, 0, 0) }; }
        static Control Gap() { return new Label { Width = 14, AutoSize = false }; }

        /// <summary>Shows an editor tab: "clip", "rate", "base", "output", "notes", "hitboxes", "effects", and the scripts
        /// "game", "effect", "sound", "expression".</summary>
        public void ShowTab(string which)
        {
            EditorTabs.SelectedTab = which == "rate" ? RateTab : which == "base" ? BaseTab : which == "output" ? OutputTab : which == "notes" ? NotesTab :
                which == "hitboxes" ? HitTab : which == "effects" ? EffectTab : which == "game" ? GameTab : which == "effect" ? EffectScriptTab :
                which == "sound" ? SoundTab : which == "expression" ? ExpressionTab : ClipTab;
        }

        // ------------------------------------------------------------ v0.4.0: the Hitbox Viewer's lists, the scripts
        void BuildViewerTabs()
        {
            foreach (var c in new[] { "ID", "Damage", "Angle", "KBG", "WBKB", "BKB", "Size", "Bone", "Hitlag", "SDI", "Shield", "Effect", "Extras", "Command", "Outcome" })
                HitGrid.Columns.Add(c, c);
            HitTab.Controls.Add(HitGrid);
            HitTab.Controls.Add(HitDetails);
            HitGrid.SelectionChanged += (s, e) =>
            {
                if (gridFilling) return;
                var h = HitGrid.SelectedRows.Count > 0 ? HitGrid.SelectedRows[0].Tag as Sm4shCommand.Viewer.HitboxData : null;
                SelectedHitbox = h == null ? -1 : h.Grab ? 100000 + h.Id : h.Id;
                HitDetails.Text = BaseFighter.HitboxDetails(h);
                keepGrid = true;
                try { UpdatePreview(); } finally { keepGrid = false; }
            };
            tips.SetToolTip(HitGrid, "The base fighter's hitboxes on the frame shown, as Sm4shCommand's Hitbox Viewer lists them (pick one: drawn " +
                "picked, its every property on the right).");
            foreach (var c in new[] { "#", "ID", "Name", "Bone", "Offset", "Rotation", "Size", "Colour / alpha", "Kind", "Real frames", "Command" })
                EffectGrid.Columns.Add(c, c);
            EffectTab.Controls.Add(EffectGrid);
            EffectTab.Controls.Add(EffectNote);
            EffectNote.Text = "The base fighter's effects on the frame shown, as Sm4shCommand's Hitbox Viewer lists them. A following effect lasts until " +
                "it is turned off; a one-shot for its particles' life (its .ptcl), else 20 frames (not known).";
            EffectGrid.SelectionChanged += (s, e) =>
            {
                if (gridFilling) return;
                var fx = EffectGrid.SelectedRows.Count > 0 ? EffectGrid.SelectedRows[0].Tag as Sm4shCommand.Viewer.EffectData : null;
                SelectedEffect = fx == null ? -1 : fx.Index;
                keepGrid = true;
                try { UpdatePreview(); } finally { keepGrid = false; }
            };
            foreach (var t in new[] { GameTab, EffectScriptTab, SoundTab, ExpressionTab }) t.Padding = new Padding(0);
        }

        static string Kind(TabPage t)
        {
            return t == null ? null : t.Text == "Game" ? "game" : t.Text == "Effect" ? "effect" : t.Text == "Sound" ? "sound" : t.Text == "Expression" ? "expression" : null;
        }

        /// <summary>A script tab's view for the slot (built the first time the tab is shown for it): the base's script, read
        /// only, each line timed on the run, the frame shown marked.</summary>
        public ScriptView ScriptTab(string kind)
        {
            var tab = kind == "game" ? GameTab : kind == "effect" ? EffectScriptTab : kind == "sound" ? SoundTab : ExpressionTab;
            string id = Current == null ? "" : Current.Id;
            ScriptView v;
            string was;
            if (ScriptViews.TryGetValue(kind, out v) && scriptFor.TryGetValue(kind, out was) && was == id) return v;
            if (v != null) { tab.Controls.Remove(v); v.Dispose(); }
            var b = main.Project.Base;
            var script = b != null && Current != null && !Current.IsNew ? b.Script(Current, kind) : null;
            string none = b == null ? "no base fighter loaded" : b.ScriptPath == null ? "no script folder (script/animcmd/body)" :
                          Current == null ? "no slot" : "no " + kind + " script " + Current.Script + " in " + kind + ".bin";
            v = new ScriptView(script, none) { Dock = DockStyle.Fill };
            if (script != null && Current.Frames.HasValue)
            {
                v.LineFrames = b.LineFrames(Current, v.Lines);
                v.RunLength = BaseGameFrames;
            }
            v.LineClicked += GoBase;
            tab.Controls.Add(v);
            ScriptViews[kind] = v;
            scriptFor[kind] = id;
            v.ShowFrame(BaseGame);
            return v;
        }

        /// <summary>Fills the tab shown, if it is one of the viewer's (its lists, its script's marked line).</summary>
        void FillViewerTab()
        {
            var t = EditorTabs.SelectedTab;
            if (keepGrid && (t == HitTab || t == EffectTab)) return;
            if (t == HitTab) FillHitGrid();
            else if (t == EffectTab) FillEffectGrid();
            else { var k = Kind(t); if (k != null) ScriptTab(k).ShowFrame(BaseGame); }
        }

        /// <summary>The base's game frame b (0-based): its own clock, or linked, the slot's frame at that point.</summary>
        public void GoBase(int b)
        {
            if (Preview.Linked) { int g = SlotGameOf(b); ShowGameFrame(g < 0 ? TotalFrames - 1 : g); }
            else ShowBaseGameFrame(b);
        }

        /// <summary>A clip frame typed in the clip's bar: the first game frame showing it (in the piece shown).</summary>
        void ClipFrameChosen(double cf)
        {
            if (Timing == null) { ShowGameFrame((int)Math.Round(cf)); return; }
            var s = Timing.At(GameFrame);
            int ti = s.Piece >= 0 ? s.Piece : TimingPiece(SelectedPiece);
            if (ti < 0) return;
            var p = Timing.Pieces[ti];
            ShowGameFrame(Timing.GameFrameOf(Timing.JoinedOf(ti, Math.Max(p.First, Math.Min(p.Last, cf)))));
        }

        void FillHitGrid()
        {
            var b = main.Project.Base;
            var st = b != null && Current != null && Current.Frames.HasValue ? b.ScriptFrame(Current, BaseGame) : null;
            gridFilling = true;
            HitGrid.SuspendLayout();
            HitGrid.Rows.Clear();
            Sm4shCommand.Viewer.HitboxData pick = null;
            if (st != null)
                foreach (var h in st.Hitboxes)
                {
                    int r = HitGrid.Rows.Add(h.Id, h.Damage, h.Angle, h.KBG, h.WBKB, h.BKB, h.Size, "0x" + h.Bone.ToString("X"), h.Hitlag, h.SDI, h.ShieldDamage, h.Effect,
                                             h.ExtrasText, (h.Grab ? "grab box: " : "") + (h.Script != "game" ? h.Command + " (" + h.Script + " script)" : h.Command), h.Outcome);
                    HitGrid.Rows[r].Tag = h;
                    var hc = BaseFighter.ViewerColor(h);
                    HitGrid.Rows[r].DefaultCellStyle.BackColor = Color.FromArgb(255 - (255 - hc.R) * 3 / 10, 255 - (255 - hc.G) * 3 / 10, 255 - (255 - hc.B) * 3 / 10);
                    if ((h.Grab ? 100000 + h.Id : h.Id) == SelectedHitbox) pick = h;
                }
            HitGrid.ClearSelection();
            foreach (DataGridViewRow r in HitGrid.Rows) if (r.Tag == pick && pick != null) r.Selected = true;
            // none picked: the first, as the Hitbox Viewer does
            if (pick == null && SelectedHitbox < 0 && HitGrid.Rows.Count > 0)
            {
                pick = (Sm4shCommand.Viewer.HitboxData)HitGrid.Rows[0].Tag;
                HitGrid.Rows[0].Selected = true;
                SelectedHitbox = pick.Grab ? 100000 + pick.Id : pick.Id;
            }
            HitGrid.ResumeLayout();
            gridFilling = false;
            HitDetails.Text = st == null ? "No script run for this slot (the base fighter's game script: the Base fighter tab)." : BaseFighter.HitboxDetails(pick);
        }

        void FillEffectGrid()
        {
            var b = main.Project.Base;
            var st = b != null && Current != null && Current.Frames.HasValue ? b.ScriptFrame(Current, BaseGame) : null;
            var ic = CultureInfo.InvariantCulture;
            gridFilling = true;
            EffectGrid.SuspendLayout();
            EffectGrid.Rows.Clear();
            if (st != null)
            {
                var spans = b.EffectSpans(Current);
                var tspans = b.TrailSpans(Current);
                foreach (var e in st.Effects)
                {
                    string kind = e.Follow ? (e.DetachFrame >= 0 ? "follow, detached " + e.DetachFrame : "follow") : "one-shot";
                    if (e.World) kind += ", world";
                    var span = spans.FirstOrDefault(x => x.Item1.Index == e.Index);
                    string frames = (span != null ? (span.Item2 + 1) + "-" + (span.Item3 + 1) : e.StartFrame + "-") +
                                    " (" + BaseFighter.LifeText(e.Follow && e.DetachFrame < 0 ? 0 : b.LifeOf(e.Id), e.Follow && e.DetachFrame < 0) + ")";
                    string col = (e.HasColor ? string.Format(ic, "{0:0.###} {1:0.###} {2:0.###}", e.R, e.G, e.B) : "-") +
                                 (e.HasAlpha ? string.Format(ic, " a {0:0.###}", e.A) : "") + (e.HasScale ? string.Format(ic, " scale {0:0.##} {1:0.##} {2:0.##}", e.SX, e.SY, e.SZ) : "");
                    string label = b.EffectLabel(e);
                    int sp = label.IndexOf(' ');
                    int row = EffectGrid.Rows.Add(e.Index, e.Id != 0 ? "0x" + e.Id.ToString("X") : "?", sp > 0 ? label.Substring(sp + 1) : "",
                        e.World ? "-" : e.Bone < 0 ? "(by name)" : "0x" + e.Bone.ToString("X"),
                        string.Format(ic, "{0:0.##}, {1:0.##}, {2:0.##}", e.X, e.Y, e.Z), string.Format(ic, "{0:0.##}, {1:0.##}, {2:0.##}", e.RX, e.RY, e.RZ),
                        e.Size.ToString("0.###", ic), col, kind, frames, e.Script != "effect" ? e.Command + " (" + e.Script + " script)" : e.Command);
                    EffectGrid.Rows[row].Tag = e;
                    var c0 = Sm4shCommand.Viewer.Viewport.EffectColor(e);
                    EffectGrid.Rows[row].DefaultCellStyle.BackColor = Color.FromArgb(255 - (255 - c0.R) * 2 / 10, 255 - (255 - c0.G) * 2 / 10, 255 - (255 - c0.B) * 2 / 10);
                }
                foreach (var t in st.Trails)
                    EffectGrid.Rows.Add("trail " + t.Index, t.Graphic != 0 ? "0x" + t.Graphic.ToString("X") : "", "sword trail", "0x" + t.Bone1.ToString("X") + " / 0x" + t.Bone2.ToString("X"),
                        string.Format(ic, "{0:0.##}, {1:0.##}, {2:0.##} / {3:0.##}, {4:0.##}, {5:0.##}", t.X1, t.Y1, t.Z1, t.X2, t.Y2, t.Z2), "", "", "", "trail (blur " + t.Blur + ")",
                        tspans.Where(x => x.Item1.Index == t.Index).Select(x => (x.Item2 + 1) + "-" + (x.Item3 + 1)).FirstOrDefault() ?? t.StartFrame + "-",
                        t.Script != "effect" ? t.Command + " (" + t.Script + " script)" : t.Command);
            }
            EffectGrid.ClearSelection();
            foreach (DataGridViewRow r in EffectGrid.Rows) { var e = r.Tag as Sm4shCommand.Viewer.EffectData; if (e != null && e.Index == SelectedEffect) r.Selected = true; }
            EffectGrid.ResumeLayout();
            gridFilling = false;
        }

        void RemoveNewSlot()
        {
            if (Current != null && Current.IsNew) { main.Project.RemoveNewSlot(Current); Current = null; main.MarkDirty(); Rebuild(); }
        }

        // ------------------------------------------------------------ the list
        string StatusText(SlotInfo s, SlotEntry e)
        {
            if (e == null || e.Use == null) return "undecided";
            if (e.Use == "base") return "keep base";
            if (e.Use == "inherit") return "same as " + main.Project.Mapping.InheritLabel(e.Inherit);
            if (e.Pieces.Count == 0) return "source: no clip yet";
            var p = e.Pieces[0];
            return p.Clip + " " + p.First + "-" + p.Last + (e.Pieces.Count > 1 ? " +" + (e.Pieces.Count - 1) : "");
        }

        /// <summary>A root of the list: its label and every slot under it (the filter aside: its count).</summary>
        public class SlotRoot
        {
            public string Id, Label;
            public List<SlotInfo> Items = new List<SlotInfo>();
            public override string ToString() { return Label; }
        }

        /// <summary>The list's roots: Sm4shCommand's order (ACMD: the body scripts by animation ID, motion.mtable's order,
        /// "0x2A - Attack11", then the ones it doesn't list, "[unlisted] ..."; each other motion folder; the new slots), or
        /// the move-kind groups.</summary>
        List<SlotRoot> Roots(List<SlotInfo> all)
        {
            var o = new List<SlotRoot>();
            listPrefix.Clear();
            var b = main.Project.Base;
            if (ListMode.SelectedItem as string == ListGroups || b == null)
            {
                foreach (var g in SlotGroups.All)
                {
                    var items = all.Where(s => s.Group == g[0]).ToList();
                    if (items.Count > 0) o.Add(new SlotRoot { Id = g[0], Label = g[1], Items = items });
                }
                return o;
            }
            var acmd = new SlotRoot { Id = "*acmd", Label = "ACMD" };
            var listed = new List<Tuple<int, SlotInfo>>();
            var unlisted = new List<SlotInfo>();
            foreach (var s in all.Where(x => !x.IsNew && x.Folder == "body"))
            {
                int i = b.MotionIndex(s);
                if (i >= 0) { listed.Add(Tuple.Create(i, s)); listPrefix[s.Id] = "0x" + i.ToString("X") + " - "; }
                else { unlisted.Add(s); listPrefix[s.Id] = "[unlisted] "; }
            }
            acmd.Items.AddRange(listed.OrderBy(x => x.Item1).Select(x => x.Item2));
            acmd.Items.AddRange(unlisted);
            if (acmd.Items.Count > 0) o.Add(acmd);
            foreach (var folder in all.Where(x => !x.IsNew && x.Folder != "body").Select(x => x.Folder).Distinct())
                o.Add(new SlotRoot { Id = "*folder:" + folder, Label = "ACMD (" + folder + ")", Items = all.Where(x => !x.IsNew && x.Folder == folder).ToList() });
            var fresh = all.Where(x => x.IsNew).ToList();
            if (fresh.Count > 0) o.Add(new SlotRoot { Id = "*new", Label = "New slots", Items = fresh });
            return o;
        }

        public void Rebuild()
        {
            var p = main.Project;
            string keep = Current == null ? null : Current.Id;
            Slots.BeginUpdate();
            Slots.Nodes.Clear();
            var all = p.AllSlots();
            string f = Filter.Text.Trim().ToLowerInvariant();
            TreeNode select = null;
            foreach (var root in Roots(all))
            {
                var gn = new TreeNode(GroupText(root.Label, root.Items)) { NodeFont = new Font(Slots.Font, FontStyle.Bold), Tag = root };
                foreach (var s in root.Items)
                {
                    var e = p.Mapping.Slot(s.Folder, s.Key);
                    bool und = e == null || e.Use == null;
                    if (UndecidedOnly.Checked && !und) continue;
                    if (f.Length > 0 && !(s.Key + " " + s.Script + " " + s.Friendly + " " + s.Folder + " " + Prefix(s)).ToLowerInvariant().Contains(f)) continue;
                    var n = new TreeNode(NodeText(s, e)) { Tag = s };
                    Tint(n, e);
                    gn.Nodes.Add(n);
                    if (s.Id == keep) select = n;
                }
                if (gn.Nodes.Count == 0) continue;
                Slots.Nodes.Add(gn);
                gn.Expand();
            }
            Slots.EndUpdate();
            if (select != null) Slots.SelectedNode = select;
            else if (Current != null && !all.Any(s => s.Id == Current.Id)) { Current = null; ShowSlot(); }
            else if (Current == null && Slots.Nodes.Count > 0 && Slots.Nodes[0].Nodes.Count > 0) Slots.SelectedNode = Slots.Nodes[0].Nodes[0];
            RefreshClipPicker();
        }

        string Prefix(SlotInfo s) { string x; return listPrefix.TryGetValue(s.Id, out x) ? x : ""; }

        string NodeText(SlotInfo s, SlotEntry e)
        {
            string fr = s.Frames.HasValue ? s.Frames + "f" : "new";
            return string.Format("{0}{1}{2}{3}  [{4}]  - {5}", Prefix(s), s.Folder == "body" ? "" : s.Folder + "/", s.Script,
                                 s.Friendly.Length > 0 ? " (" + s.Friendly + ")" : "", fr, StatusText(s, e));
        }

        static void Tint(TreeNode n, SlotEntry e)
        {
            if (e == null || e.Use == null) { n.BackColor = UndecidedBack; n.ForeColor = System.Drawing.Color.Firebrick; }
            else if (e.Use == "base") { n.BackColor = System.Drawing.Color.Empty; n.ForeColor = System.Drawing.Color.Gray; }
            else if (e.Use == "inherit") { n.BackColor = System.Drawing.Color.Empty; n.ForeColor = Ui.Same; }
            else { n.BackColor = System.Drawing.Color.Empty; n.ForeColor = System.Drawing.Color.DarkGreen; }
        }

        string GroupText(string label, List<SlotInfo> items)
        {
            int decided = items.Count(s => { var e = main.Project.Mapping.Slot(s.Folder, s.Key); return e != null && e.Use != null; });
            return string.Format("{0}  ({1} / {2} decided)", label, decided, items.Count);
        }

        void RefreshNode()
        {
            if (Current == null) return;
            var all = main.Project.AllSlots();
            foreach (TreeNode g in Slots.Nodes)
            {
                var root = g.Tag as SlotRoot;
                if (root != null && root.Items.Any(s => s.Id == Current.Id)) g.Text = GroupText(root.Label, root.Items);
                foreach (TreeNode n in g.Nodes)
                    if (((SlotInfo)n.Tag).Id == Current.Id)
                    {
                        var e = main.Project.Mapping.Slot(Current.Folder, Current.Key);
                        n.Text = NodeText(Current, e);
                        Tint(n, e);
                    }
            }
        }

        void RefreshClipPicker()
        {
            var sel = ClipPicker.SelectedItem as ClipChoice;
            ClipPicker.Items.Clear();
            foreach (var c in main.Project.AllClips()) ClipPicker.Items.Add(c);
            if (sel != null)
                foreach (ClipChoice c in ClipPicker.Items)
                    if (c.Source == sel.Source && c.Clip.Name == sel.Clip.Name) ClipPicker.SelectedItem = c;
            if (ClipPicker.SelectedIndex < 0 && ClipPicker.Items.Count > 0) ClipPicker.SelectedIndex = 0;
        }

        // ------------------------------------------------------------ the editor
        public void Select(SlotInfo s)
        {
            Current = s;
            ShowSlot();
        }

        /// <summary>Selects a slot by folder / key (the list's node too); false when there is none.</summary>
        public bool SelectSlot(string folder, string key)
        {
            foreach (TreeNode g in Slots.Nodes)
                foreach (TreeNode n in g.Nodes)
                {
                    var s = (SlotInfo)n.Tag;
                    if (s.Folder == folder && s.Key == key) { Slots.SelectedNode = n; Select(s); return true; }
                }
            return false;
        }

        SlotEntry Entry(bool create) { return Current == null ? null : main.Project.Entry(Current, create); }

        void ShowSlot()
        {
            loading = true;
            var e = Entry(false);
            bool any = Current != null;
            editor.Enabled = any;
            Header.Text = any ? Current.Script + (Current.Friendly.Length > 0 ? "  -  " + Current.Friendly : "") : "Select a slot";
            SubHeader.Text = any ? string.Format("{0}/{1}   base motion: {2}   game script: {3}   group: {4}", Current.Folder, Current.Key,
                Current.Frames.HasValue ? Current.Frames + " frames" : "none (a new slot; its script name goes in ModAnimNames.txt)",
                main.Project.Base == null || main.Project.Base.ScriptPath == null ? "?" : Current.HasScript ? "yes" : "no", SlotGroups.Label(Current.Group)) : "";
            UseNone.Checked = e == null || e.Use == null;
            UseBase.Checked = e != null && e.Use == "base";
            UseSource.Checked = e != null && e.Use == "source";
            UseBase.Enabled = any && !Current.IsNew;
            LengthMode.SelectedIndex = e == null || e.Length == "source" ? 0 : e.Length == "base" ? 1 : 2;
            LengthFrames.Value = Math.Max(1, Math.Min(65535, e != null && e.LengthFrames > 0 ? e.LengthFrames : Current != null && Current.Frames.HasValue ? Math.Max(1, Current.Frames.Value) : 30));
            HoldBox.Value = e == null ? 0 : Math.Min(10000, e.Hold);
            YawDefault.Checked = e == null || !e.Yaw.HasValue;
            YawBox.Value = (decimal)Math.Max(-180, Math.Min(180, e != null && e.Yaw.HasValue ? e.Yaw.Value : main.Project.Mapping.DefaultYaw));
            HeightOn.Checked = e != null && e.Height.HasValue;
            HeightBox.Value = (decimal)Math.Max(-1000, Math.Min(1000, e != null && e.Height.HasValue ? e.Height.Value : 0));
            Notes.Text = e == null ? "" : e.Notes ?? "";
            FillPieces(0);
            loading = false;
            GameFrame = 0;
            baseGame = 0;
            SelectedHitbox = SelectedEffect = -1;
            Preview.RebaseBase();
            UpdateEnabled();
            UpdateResult();
            FillRates(-1);
            ShowPiece();
        }

        void FillPieces(int select)
        {
            var e = Entry(false);
            Pieces.BeginUpdate();
            Pieces.Items.Clear();
            if (e != null)
                for (int i = 0; i < e.Pieces.Count; i++)
                {
                    var p = e.Pieces[i];
                    var it = new ListViewItem(new[] { (i + 1).ToString(), p.Source, p.Clip, p.First.ToString(), p.Last.ToString(), p.Count.ToString() });
                    if (main.Project.Clip(p.Source, p.Clip) == null) it.ForeColor = System.Drawing.Color.Firebrick;
                    Pieces.Items.Add(it);
                }
            Pieces.EndUpdate();
            if (Pieces.Items.Count > 0) Pieces.Items[Math.Max(0, Math.Min(select, Pieces.Items.Count - 1))].Selected = true;
        }

        void UpdateEnabled()
        {
            foreach (var c in sourceOnly) c.Enabled = UseSource.Checked;
            LengthFrames.Enabled = LengthMode.SelectedIndex == 2;
        }

        void UseChanged()
        {
            if (loading || Current == null) return;
            var e = Entry(true);
            e.Use = UseSource.Checked ? "source" : UseBase.Checked ? "base" : null;
            if (e.Use == "source" && e.Pieces.Count == 0 && ClipPicker.SelectedItem != null) AddPiece();
            Changed();
            UpdateEnabled();
        }

        void Edit(Action<SlotEntry> change, bool redraw = true)
        {
            if (loading || Current == null) return;
            change(Entry(true));
            UpdateEnabled();
            Changed(redraw);
        }

        void Changed(bool redraw = true)
        {
            main.MarkDirty();
            RefreshNode();
            UpdateResult();
            if (redraw) UpdatePreview();
        }

        static string Num(double d) { return d.ToString("0.##", CultureInfo.InvariantCulture); }

        /// <summary>The Base fighter tab: the slot's base motion, its script's run and hit frames.</summary>
        void UpdateBaseInfo()
        {
            var b = main.Project.Base;
            if (Current == null || b == null) { BaseInfo.Text = b == null ? "No base fighter loaded (1. Project)." : ""; return; }
            if (!Current.Frames.HasValue) { BaseInfo.Text = "A new slot: the base fighter has no motion for it."; return; }
            var lines = new List<string> { string.Format("Motion: {0}/{1}, {2} frames.", Current.Folder, Current.Key, Current.Frames) };
            var run = b.ScriptFrames(Current);
            if (b.ScriptPath == null) lines.Add("No script folder (script/animcmd/body): no hitboxes.");
            else if (run == null) lines.Add("Game script " + Current.Script + ": " + (Current.HasScript ? "can't be run (" + b.ScriptProblem + ")" : "none in game.bin") + ".");
            else
            {
                var hits = b.HitFrames(Current);
                lines.Add(string.Format("Game script {0}: {1} real frames as Sm4shCommand's Hitbox Viewer runs it (to the motion's last frame; " +
                    "Set_Frame_Duration / FSM count).", Current.Script, run.Count));
                lines.Add(hits.Count == 0 ? "No hitboxes." : "Hitboxes on real frames " + string.Join(", ", hits.Select(h => h[0] == h[1] ? (h[0] + 1).ToString() : (h[0] + 1) + "-" + (h[1] + 1))) +
                    " (frame 1 = the first, as FRAME() counts; the blue bars on the timeline; the Hitboxes tab lists them).");
                var fx = b.EffectSpans(Current);
                var tr = b.TrailSpans(Current);
                lines.Add(fx.Count + tr.Count == 0 ? "No effects." : string.Format("Effects: {0} ({1}); the violet bars on the timeline, the Effects tab lists them.",
                    fx.Count + tr.Count, string.Join(", ", fx.Select(x => b.EffectLabel(x.Item1).Split(' ')[0] + " " + (x.Item2 + 1) + "-" + (x.Item3 + 1))
                        .Concat(tr.Select(x => "trail " + (x.Item2 + 1) + "-" + (x.Item3 + 1))).Take(8)) + (fx.Count + tr.Count > 8 ? " ..." : "")));
            }
            if (BaseFighter.EventsProblem != null) lines.Add(BaseFighter.EventsProblem);
            lines.Add("Its playback speed is over its view; \"link base to clip\" puts it on the clip's clock.");
            BaseInfo.Text = string.Join("\n", lines);
        }

        void UpdateResult()
        {
            UpdateResultText();
            // the rate rows' real frames follow the timing
            var e = Entry(false);
            if (e != null && RateList.Items.Count == e.Rates.Count)
                for (int i = 0; i < e.Rates.Count; i++)
                    if (RateList.Items[i].SubItems.Count > 3) RateList.Items[i].SubItems[3].Text = RealStart(e.Rates[i].From);
        }

        void UpdateResultText()
        {
            UpdateBaseInfo();
            var e = Entry(false);
            Timing = e != null && e.Use == "source" && e.Pieces.Any(p => p.Count > 0) ? main.Project.Timing(e, Current.Frames) : null;
            if (Timing != null) GameFrame = Math.Max(0, Math.Min(GameFrame, Math.Max(0, Timing.Total - 1)));
            if (Current == null || e == null || e.Use == null) { Result.Text = Current == null ? "" : "Undecided: the builder will ask."; return; }
            if (e.Use == "base") { Result.Text = "The base's animation is kept (" + (Current.Frames ?? 0) + " frames)."; return; }
            if (e.Use == "inherit") { Result.Text = "The same as " + main.Project.Mapping.InheritLabel(e.Inherit) + "'s (built once, with it): edit it there, or choose another use here to give this set its own."; return; }
            if (Timing == null) { Result.Text = "Result: no clip yet."; return; }
            var t = Timing;
            bool rated = t.Rate.Any(r => Math.Abs(r - 1) > 1e-9);
            string fps = string.Join(" / ", t.Fps.Distinct().Select(f => Num(f)));
            string how = string.Format("{0} source frames at {1} fps{2} = {3} real frames", t.N, fps, rated ? " with the rates" : "", t.Natural);
            string fit = e.Length == "base" ? ", fitted to the base's " + t.Length + " (every rate x" + Num(t.Scale) + ")" :
                         e.Length == "frames" ? ", fitted to " + t.Length + " (every rate x" + Num(t.Scale) + ")" : "";
            Result.Text = string.Format("Result: {0} real frames at 60 fps ({1}{2}{3}){4}", t.Total, how, fit, t.Hold > 0 ? ", +" + t.Hold + " held" : "",
                Current.Frames.HasValue ? "; the base motion has " + Current.Frames : "");
        }

        // ------------------------------------------------------------ pieces
        public void AddPiece()
        {
            var c = ClipPicker.SelectedItem as ClipChoice;
            if (c == null || Current == null) return;
            AddPiece(c.Source, c.Clip.Name, 0, c.Clip.Frames - 1);
        }

        /// <summary>Adds a clip piece to the current slot (and makes it a source slot).</summary>
        public void AddPiece(string source, string clip, int first, int last)
        {
            if (Current == null) return;
            var e = Entry(true);
            e.Use = "source";
            bool data = main.Project.RatesAreData(e);
            e.Pieces.Add(new Piece { Source = source, Clip = clip, First = first, Last = last });
            main.Project.PiecesChanged(e, data);
            FillRates(-1);
            loading = true;
            UseSource.Checked = true;
            loading = false;
            FillPieces(e.Pieces.Count - 1);
            UpdateEnabled();
            Changed();
            ShowPiece();
        }

        public void RemovePiece()
        {
            var e = Entry(false);
            if (e == null || Pieces.SelectedIndices.Count == 0) return;
            int i = Pieces.SelectedIndices[0];
            bool data = main.Project.RatesAreData(e);
            e.Pieces.RemoveAt(i);
            main.Project.PiecesChanged(e, data);
            FillRates(-1);
            FillPieces(i);
            Changed();
            ShowPiece();
        }

        void MovePiece(int d)
        {
            var e = Entry(false);
            if (e == null || Pieces.SelectedIndices.Count == 0) return;
            int i = Pieces.SelectedIndices[0], j = i + d;
            if (j < 0 || j >= e.Pieces.Count) return;
            bool data = main.Project.RatesAreData(e);
            var p = e.Pieces[i];
            e.Pieces[i] = e.Pieces[j];
            e.Pieces[j] = p;
            main.Project.PiecesChanged(e, data);
            FillRates(-1);
            FillPieces(j);
            Changed();
        }

        Piece SelectedPiece
        {
            get
            {
                var e = Entry(false);
                if (e == null || Pieces.SelectedIndices.Count == 0 || Pieces.SelectedIndices[0] >= e.Pieces.Count) return null;
                return e.Pieces[Pieces.SelectedIndices[0]];
            }
        }

        void ShowPiece()
        {
            loading = true;
            var p = SelectedPiece;
            var clip = p == null ? null : main.Project.Clip(p.Source, p.Clip);
            // no clip: the timeline runs over the base motion (its preview plays it)
            Timeline.Frames = clip != null ? clip.Frames : BaseGameFrames;
            Timeline.First = p != null ? p.First : 0;
            Timeline.Last = p != null ? p.Last : 0;
            Timeline.Current = p != null ? p.First : 0;
            Timeline.RangeEnabled = p != null;
            FirstBox.Maximum = LastBox.Maximum = Math.Max(0, Timeline.Frames - 1);
            FirstBox.Value = p != null ? Math.Min(FirstBox.Maximum, Math.Max(0, p.First)) : 0;
            LastBox.Value = p != null ? Math.Min(LastBox.Maximum, Math.Max(0, p.Last)) : 0;
            FirstBox.Enabled = LastBox.Enabled = clip != null;
            loading = false;
            // a piece picked in the list: the game frame where it starts (playback moving into a piece keeps its frame)
            if (!following)
            {
                int ti = TimingPiece(p);
                GameFrame = ti >= 0 ? Timing.GameFrameOf(Timing.JoinedOf(ti, p.First)) : 0;
            }
            UpdatePreview();
        }

        /// <summary>The timeline's hover tip: a clip frame and the real frames that show it (no clip: the base's frame).</summary>
        string TimelineTip(int f)
        {
            var p = SelectedPiece;
            int ti = TimingPiece(p);
            if (Timing == null || ti < 0)
            {
                if (Current == null || !Current.Frames.HasValue) return null;
                return string.Format("frame {0} / {1}{2}", f + 1, TotalFrames, main.Project.Base != null ? ", anim " + Num(main.Project.Base.AnimFrame(Current, f) + 1) : "");
            }
            if (f < p.First || f > p.Last) return string.Format("clip frame {0}: not used (this piece is {1}-{2})", f, p.First, p.Last);
            var t = Timing;
            double j = t.JoinedOf(ti, f);
            int a = t.GameFrameOf(j), b = f >= p.Last && ti == t.Pieces.Count - 1 ? t.Length - 1 : Math.Max(a, t.GameFrameOf(j + 1) - 1);
            return string.Format("clip frame {0}: real frame{1} {2} of {3}, at x{4}", f, a == b ? "" : "s", a == b ? (a + 1).ToString() : (a + 1) + "-" + (b + 1),
                                 TotalFrames, Num(t.At(a).Rate * (Entry(false) != null && Entry(false).Length == "source" ? 1 : t.Scale)));
        }

        /// <summary>A piece's index in the timing (-1: none).</summary>
        int TimingPiece(Piece p) { return Timing == null || p == null ? -1 : Timing.Pieces.IndexOf(p); }

        /// <summary>The game frames the slot plays (the base motion's when there is no clip).</summary>
        public int TotalFrames
        {
            get { return Timing != null ? Math.Max(1, Timing.Total) : BaseGameFrames; }
        }

        /// <summary>A click on the timeline: the first game frame that shows that clip frame.</summary>
        void TimelineClicked()
        {
            if (loading) return;
            int ti = TimingPiece(SelectedPiece);
            if (ti >= 0) GameFrame = Timing.GameFrameOf(Timing.JoinedOf(ti, Timeline.Current));
            else GameFrame = Math.Min(Timeline.Current, TotalFrames - 1);
            UpdatePreview();
        }

        /// <summary>After a trim: the game frame of the timeline's frame.</summary>
        void ShowAtTimeline()
        {
            int ti = TimingPiece(SelectedPiece);
            GameFrame = ti >= 0 ? Timing.GameFrameOf(Timing.JoinedOf(ti, Timeline.Current)) : Math.Min(GameFrame, TotalFrames - 1);
            UpdatePreview();
        }

        /// <summary>Shows a game frame (playback, the frame buttons, the keys): the piece it falls in is selected and the
        /// timeline follows.</summary>
        public void ShowGameFrame(int g)
        {
            GameFrame = Math.Max(0, Math.Min(TotalFrames - 1, g));
            if (Timing != null)
            {
                var s = Timing.At(GameFrame);
                if (s.Piece >= 0 && TimingPiece(SelectedPiece) != s.Piece)
                {
                    var e = Entry(false);
                    int li = e.Pieces.IndexOf(Timing.Pieces[s.Piece]);
                    if (li >= 0 && li < Pieces.Items.Count)
                    {
                        following = true;
                        try { Pieces.Items[li].Selected = true; ShowPiece(); }
                        finally { following = false; }
                        return;
                    }
                }
            }
            UpdatePreview();
        }

        /// <summary>Shows a game frame of the base fighter (its own clock; ignored while linked).</summary>
        public void ShowBaseGameFrame(int b)
        {
            if (Preview.Linked) return;
            baseGame = Math.Max(0, Math.Min(BaseGameFrames - 1, b));
            Preview.RebaseBase();
            UpdatePreview();
        }

        /// <summary>The frame buttons and keys: "home", "back", "forward", "end" (a game frame each, the clip's and the
        /// base's: each on its own game frames).</summary>
        public void SeekTo(string what)
        {
            Func<int, int, int> to = (cur, total) => what == "home" ? 0 : what == "end" ? total - 1 : what == "back" ? cur - 1 : what == "forward" ? cur + 1 : cur;
            if (!Preview.Linked)
            {
                baseGame = Math.Max(0, Math.Min(BaseGameFrames - 1, to(BaseGame, BaseGameFrames)));
                Preview.RebaseBase();
            }
            ShowGameFrame(to(GameFrame, TotalFrames));
        }

        void TrimChanged(int first, int last)
        {
            if (loading) return;
            var p = SelectedPiece;
            if (p == null) return;
            var en = Entry(false);
            bool data = main.Project.RatesAreData(en);
            if (first >= 0) p.First = first;
            if (last >= 0) p.Last = last;
            if (p.Last < p.First) { if (first >= 0) p.Last = p.First; else p.First = p.Last; }
            main.Project.PiecesChanged(en, data);
            FillRates(-1);
            loading = true;
            Timeline.First = p.First;
            Timeline.Last = p.Last;
            if (first >= 0 && last < 0) Timeline.Current = p.First;
            if (last >= 0 && first < 0) Timeline.Current = p.Last;
            FirstBox.Value = Math.Min(FirstBox.Maximum, p.First);
            LastBox.Value = Math.Min(LastBox.Maximum, p.Last);
            loading = false;
            int i = Pieces.SelectedIndices[0];
            var it = Pieces.Items[i];
            it.SubItems[3].Text = p.First.ToString();
            it.SubItems[4].Text = p.Last.ToString();
            it.SubItems[5].Text = p.Count.ToString();
            Changed(false);
            ShowAtTimeline();
        }

        // ------------------------------------------------------------ the motion rates
        /// <summary>Fills the rate list and the "Rates from" choices from the slot (select: the row to select, -1 none).</summary>
        void FillRates(int select)
        {
            var e = Entry(false);
            bool was = loading;
            loading = true;
            RateList.BeginUpdate();
            RateList.Items.Clear();
            if (e != null)
                foreach (var r in e.Rates)
                    RateList.Items.Add(new ListViewItem(new[] { r.From.ToString(), Num(r.Rate), r.Origin == null ? "yours" : "from " + r.Origin, RealStart(r.From) }));
            RateList.EndUpdate();
            if (select >= 0 && select < RateList.Items.Count) RateList.Items[select].Selected = true;
            RatesFromBox.Items.Clear();
            var sets = e == null ? new List<RateSet>() : main.Project.RateChoices(e);
            foreach (var set in sets) RatesFromBox.Items.Add(set);
            RatesFromBox.Items.Add(RatesNone);
            object pick = RatesNone;
            if (e != null && !string.IsNullOrEmpty(e.RatesFrom)) pick = sets.FirstOrDefault(x => x.Entry == e.RatesFrom) ?? (object)RatesNone;
            RatesFromBox.SelectedItem = pick;
            RatesFromBox.Enabled = sets.Count > 0;
            RateFill.Enabled = sets.Count > 0;
            loading = was;
        }

        /// <summary>The real frame (1-based, the in-game frame) a rate row starts on: the first game frame showing its source frame.</summary>
        string RealStart(int from)
        {
            var t = Timing;
            if (t == null || from < t.J0 || from > t.J0 + t.N - 1) return "-";
            return t.RealFrameOf(from).ToString();
        }

        void RateSelected()
        {
            if (loading) return;
            var e = Entry(false);
            if (e == null || RateList.SelectedIndices.Count == 0 || RateList.SelectedIndices[0] >= e.Rates.Count) return;
            var r = e.Rates[RateList.SelectedIndices[0]];
            loading = true;
            RateFromBox.Value = Math.Max(RateFromBox.Minimum, Math.Min(RateFromBox.Maximum, r.From));
            RateValueBox.Value = (decimal)Math.Max(0.001, Math.Min(100, r.Rate));
            loading = false;
        }

        void RatesEdited(SlotEntry e, int select)
        {
            e.Rates.Sort((a, b) => a.From.CompareTo(b.From));
            FillRates(select);
            Changed();
        }

        /// <summary>Adds (or, at a frame that has one, replaces) a rate row: the user's own.</summary>
        public void AddRate(int from, double rate)
        {
            var e = Entry(false);
            if (e == null || Current == null || !(rate > 0)) return;
            e.Rates.RemoveAll(r => r.From == from);
            var row = new RateRow { From = from, Rate = rate };
            e.Rates.Add(row);
            e.Rates.Sort((a, b) => a.From.CompareTo(b.From));
            RatesEdited(e, e.Rates.IndexOf(row));
        }

        /// <summary>A row at the source frame the playhead shows (the frame it is in), at the rate box's value.</summary>
        public void AddRateAtPlayhead()
        {
            if (Timing == null) return;
            var s = Timing.At(GameFrame);
            AddRate((int)Math.Floor(s.Joined + 1e-9), (double)RateValueBox.Value);
        }

        void ChangeRate()
        {
            var e = Entry(false);
            if (e == null || RateList.SelectedIndices.Count == 0) return;
            var r = e.Rates[RateList.SelectedIndices[0]];
            e.Rates.RemoveAll(x => x != r && x.From == (int)RateFromBox.Value);
            r.From = (int)RateFromBox.Value;
            r.Rate = (double)RateValueBox.Value;
            r.Origin = null;
            e.Rates.Sort((a, b) => a.From.CompareTo(b.From));
            RatesEdited(e, e.Rates.IndexOf(r));
        }

        void RemoveRate()
        {
            var e = Entry(false);
            if (e == null || RateList.SelectedIndices.Count == 0) return;
            int i = RateList.SelectedIndices[0];
            e.Rates.RemoveAt(i);
            RatesEdited(e, Math.Min(i, e.Rates.Count - 1));
        }

        /// <summary>"Fill from the clip's data": the chosen set's rows again (the user's rows replaced, on purpose).</summary>
        public void FillRatesFromData()
        {
            var e = Entry(false);
            if (e == null) return;
            var set = RatesFromBox.SelectedItem as RateSet;
            if (!main.Project.FillRates(e, set != null ? set.Entry : null)) { main.SetStatus("The clips have no rate data (a sidecar .json with rate_sets)."); return; }
            RatesEdited(e, -1);
        }

        void RatesFromChanged()
        {
            if (loading) return;
            var e = Entry(false);
            if (e == null) return;
            var set = RatesFromBox.SelectedItem as RateSet;
            if (set != null) main.Project.FillRates(e, set.Entry);
            else { e.RatesFrom = ""; e.Rates.RemoveAll(r => r.Origin != null); }
            RatesEdited(e, -1);
        }

        // ------------------------------------------------------------ the preview
        /// <summary>The base's game frame at the same point of the slot as the clip's game frame g (linked play, the
        /// timeline's base row): the same game frame when the length is the base's (or there is no clip), else the same
        /// point of the slot (proportional).</summary>
        public int BaseGameOf(int g)
        {
            if (Current == null || !Current.Frames.HasValue || Current.Frames <= 0) return 0;
            int n = BaseGameFrames;
            var e = Entry(false);
            if (Timing == null || (e != null && e.Length == "base")) return Math.Max(0, Math.Min(g, n - 1));
            double u = TotalFrames > 1 ? g / (double)(TotalFrames - 1) : 0;
            return (int)Math.Round(Math.Max(0, Math.Min(1, u)) * (n - 1));
        }

        /// <summary>The other way: the slot's game frame at the same point as the base's game frame b (-1: past the slot's
        /// end): the same game frame when the length is the base's (or there is no clip), else proportional (a short
        /// window of the base's always lands on at least one game frame of the slot).</summary>
        public int SlotGameOf(int b)
        {
            int n = BaseGameFrames, total = TotalFrames;
            var e = Entry(false);
            if (Timing == null || (e != null && e.Length == "base")) return b <= total - 1 ? Math.Max(0, b) : -1;
            double u = n > 1 ? b / (double)(n - 1) : 0;
            return (int)Math.Round(Math.Max(0, Math.Min(1, u)) * (total - 1));
        }

        /// <summary>The base motion's frame shown: its script's anim frame on the base's game frame (Set_Frame_Duration
        /// and the like count), else that game frame.</summary>
        public float BaseFrame()
        {
            if (Current == null || !Current.Frames.HasValue || Current.Frames <= 0) return 0;
            if (main.Project.Base == null) return Math.Min(BaseGame, Current.Frames.Value - 1);
            return main.Project.Base.AnimFrame(Current, BaseGame);
        }

        /// <summary>The timeline's rate band, change markers, game-frame ticks, hit bars, playhead and readout.</summary>
        void DecorateTimeline(TimingSample s)
        {
            Timeline.Segments.Clear();
            Timeline.Changes.Clear();
            Timeline.GameTicks.Clear();
            Timeline.Hits.Clear();
            Timeline.Cancels.Clear();
            Timeline.BaseHits.Clear();
            Timeline.Effects.Clear();
            Timeline.RealLabels.Clear();
            Timeline.Playhead = double.NaN;
            var p = SelectedPiece;
            int ti = TimingPiece(p);
            var e = Entry(false);
            var bf = main.Project.Base;
            bool motion = bf != null && Current != null && Current.Frames.HasValue;
            var baseHits = motion ? bf.HitFrames(Current) : new List<int[]>();
            // the base's effects (and trails): their game frames and a short label (the effect's name, else its id)
            var fxSpans = new List<Tuple<int, int, string>>();
            if (motion)
            {
                foreach (var x in bf.EffectSpans(Current))
                {
                    var l = bf.EffectLabel(x.Item1);
                    int sp = l.IndexOf(' ');
                    fxSpans.Add(Tuple.Create(x.Item2, x.Item3, sp > 0 ? l.Substring(sp + 1) : l));
                }
                foreach (var x in bf.TrailSpans(Current)) fxSpans.Add(Tuple.Create(x.Item2, x.Item3, "trail"));
            }
            Func<int, int, string> real = (a, b) => a == b ? "f" + (a + 1) : "f" + (a + 1) + "-" + (b + 1);
            if (Timing == null)
            {
                // no clip: the timeline is the base's game frames
                foreach (var h in baseHits) Timeline.BaseHits.Add(Tuple.Create((double)h[0], (double)h[1], "base " + real(h[0], h[1])));
                foreach (var x in fxSpans) Timeline.Effects.Add(Tuple.Create((double)x.Item1, (double)x.Item2, x.Item3 + " " + real(x.Item1, x.Item2)));
                for (int g = 0; g < Timeline.Frames; g++) Timeline.RealLabels.Add(Tuple.Create((double)g, g + 1));
            }
            else if (ti >= 0)
            {
                // the base's hit frames at the same point of the slot as the clip (SlotGameOf), on this piece's clip frames
                var t0 = Timing;
                foreach (var h in baseHits)
                {
                    int ga = SlotGameOf(h[0]), gb = Math.Max(ga, SlotGameOf(h[1]));
                    if (ga < 0) continue;
                    var on = Enumerable.Range(ga, Math.Min(gb, t0.Total - 1) - ga + 1).ToList();
                    var mine = on.Where(g => t0.At(g).Piece == ti).ToList();
                    if (mine.Count == 0) continue;
                    double a = t0.At(mine.First()).ClipFrame, b2 = t0.At(mine.Last()).ClipFrame;
                    Timeline.BaseHits.Add(Tuple.Create(a, b2, "base " + real(on.First(), on.Last())));
                }
                // the base's effects the same way
                foreach (var x in fxSpans)
                {
                    int ga = SlotGameOf(x.Item1), gb = Math.Max(ga, SlotGameOf(x.Item2));
                    if (ga < 0) continue;
                    var mine = Enumerable.Range(ga, Math.Min(gb, t0.Total - 1) - ga + 1).Where(g => t0.At(g).Piece == ti).ToList();
                    if (mine.Count == 0) continue;
                    Timeline.Effects.Add(Tuple.Create(t0.At(mine.First()).ClipFrame, t0.At(mine.Last()).ClipFrame, x.Item3 + " " + real(ga, Math.Min(gb, t0.Total - 1))));
                }
            }
            if (Timing == null || ti < 0)
            {
                Timeline.Readout = string.Format("frame {0} / {1}", GameFrame + 1, TotalFrames);
                Timeline.Invalidate();
                return;
            }
            var t = Timing;
            int off = t.Offset[ti];
            for (int j = off; j < off + p.Count; )
            {
                int k = j;
                while (k + 1 < off + p.Count && Math.Abs(t.Rate[k + 1] - t.Rate[j]) < 1e-12) k++;
                Timeline.Segments.Add(new[] { p.First + (j - off), p.First + (k - off) + 1.0, t.Rate[j], t.RealFrameOf(t.J0 + j) });
                j = k + 1;
            }
            foreach (var r in e.Rates)
            {
                int j = r.From - t.J0 - off;
                if (j >= 0 && j < p.Count) Timeline.Changes.Add(p.First + j);
            }
            for (int g = 0; g < t.Length && g < 4000; g++)
            {
                var gs = t.At(g);
                if (gs.Piece == ti) { Timeline.GameTicks.Add(gs.ClipFrame); Timeline.RealLabels.Add(Tuple.Create(gs.ClipFrame, g + 1)); }
            }
            var clip = main.Project.Clip(p.Source, p.Clip);
            double end = clip != null ? clip.Frames - 1 : p.Last;
            // the hit frames: the hitboxes' own on .. off (both live), else the data's "hits" summary
            var hits = main.Project.HitboxesFor(e, p).Select(h => new[] { h.On, Math.Min(end, h.Off) }).ToList();
            if (hits.Count == 0) hits = main.Project.HitsFor(e, p).Select(h => new[] { h[0], Math.Min(end, h[1]) }).ToList();
            foreach (var h in hits)
            {
                if (h[1] < p.First || h[0] > p.Last) continue;
                double a = Math.Max(p.First, h[0]), b = Math.Min(p.Last, h[1]);
                // from the first game frame showing frame a to the last one showing (part of) frame b
                double jb = t.JoinedOf(ti, Math.Floor(b)) + 1;
                int ga = t.GameFrameOf(t.JoinedOf(ti, a)), gb = jb > t.J0 + t.N - 1 ? t.Length - 1 : Math.Max(ga, t.GameFrameOf(jb) - 1);
                Timeline.Hits.Add(Tuple.Create(a, b, real(ga, gb)));
            }
            foreach (var c in main.Project.CancelsFor(e, p))
                if (c.Item1 >= p.First && c.Item1 <= p.Last) Timeline.Cancels.Add(Tuple.Create(c.Item1, c.Item2));
            if (s.Piece == ti) Timeline.Playhead = s.ClipFrame;
            Timeline.Readout = string.Format("frame {0} / {1}  |  clip frame {2}{3}  |  x{4}", GameFrame + 1, TotalFrames, Num(s.ClipFrame),
                s.Held ? " (held)" : "", Num(s.Rate * (e.Length == "source" ? 1 : t.Scale)));
            Timeline.Invalidate();
        }

        public void UpdatePreview()
        {
            Preview.Rebase();          // a frame shown other than by play's tick: play goes on from it
            var proj = main.Project;
            var e = Entry(false);
            var sample = Timing != null ? Timing.At(GameFrame) : new TimingSample { Piece = -1, Rate = 1 };
            var p = sample.Piece >= 0 ? Timing.Pieces[sample.Piece] : SelectedPiece;
            double frame = sample.Piece >= 0 ? sample.ClipFrame : p != null ? Timeline.Current : 0;
            if (sample.Piece >= 0 && sample.Piece == TimingPiece(SelectedPiece)) { bool was = loading; loading = true; Timeline.Current = (int)Math.Round(frame); loading = was; }
            else if (Timing == null && p == null) { bool was = loading; loading = true; Timeline.Current = GameFrame; loading = was; }
            DecorateTimeline(sample);
            FbxScene sc = null;
            FbxClip clip = null;
            if (p != null && proj.Scenes.TryGetValue(p.Source, out sc)) clip = sc.Clip(p.Clip);
            var dropped = new HashSet<string>(proj.BoneMap.Bones.Where(kv => kv.Value.Action == "drop").Select(kv => kv.Key));
            float at = BaseFrame();
            bool baseMotion = Current != null && Current.Frames.HasValue;
            string baseTitle = proj.Base == null ? "base (not loaded)" :
                "base: " + proj.Base.Name + (baseMotion ? " " + Current.Script + ", frame " + (BaseGame + 1) + " / " + BaseGameFrames + ", anim " + Num(at + 1) : " (rest)");
            string srcTitle = sc != null && clip != null ? string.Format("{0}: {1}, frame {2} / {3}, clip frame {4}", p.Source, p.Clip, GameFrame + 1, TotalFrames, Num(frame)) :
                              Current == null ? "" : "no source clip";
            // the frame bars: the real frame and the animation frame it shows
            Preview.SourceBar.Show(GameFrame + 1, TotalFrames, sc != null && clip != null ? frame : GameFrame, clip != null ? Math.Max(1, clip.Frames - 1) : Math.Max(1, TotalFrames - 1));
            int motionFrames = baseMotion ? Math.Max(1, Current.Frames.Value) : 1;
            Preview.BaseBar.Show(BaseGame + 1, BaseGameFrames, at + 1, motionFrames);
            FillViewerTab();

            // the 2D skeletons
            var flat = Preview.Flat;
            if (sc != null && clip != null)
            {
                flat.LeftSkel.Title = srcTitle;
                flat.LeftSkel.Pos = sc.BonePositions(clip, frame);
                flat.LeftSkel.Parent = sc.Bones.Select(b => b.BoneParent).ToArray();
                flat.LeftSkel.Dim = new HashSet<int>(sc.Bones.Where(b => dropped.Contains(b.Name)).Select(b => b.BoneIndex));
            }
            else
            {
                flat.LeftSkel.Title = srcTitle;
                flat.LeftSkel.Pos = new Vec3[0];
            }
            if (proj.Base != null)
            {
                Vec3[] bp = Current != null && Current.Frames.HasValue && Current.Frames > 0 ? proj.Base.MotionPositions(Current, at) : null;
                flat.RightSkel.Title = baseTitle;
                flat.RightSkel.Pos = bp ?? proj.Base.RestPositions();
                flat.RightSkel.Parent = proj.Base.Skeleton.Bones.Select((b, i) => b.Parent >= 0 && b.Parent < i ? b.Parent : -1).ToArray();
            }
            flat.Invalidate();

            // the 3D views
            if (!Preview.Use3D) return;
            var boxes = e != null && p != null && sc != null && clip != null ? proj.HitboxesFor(e, p) : new List<HitboxData>();
            RScene src;
            try
            {
                if (sc != null && clip != null)
                {
                    src = proj.SourceScene(p.Source, p.Clip, frame, null, dropped);
                    var missing = new List<string>();
                    src.Hitboxes.AddRange(proj.SourceHitboxes(p.Source, p.Clip, frame, boxes, missing));
                    if (missing.Count > 0) src.Notes.Add("hitbox bones not in the clip: " + string.Join(", ", missing));
                    var unsure = boxes.SelectMany(h => h.Unsure).Distinct().ToList();
                    if (src.Hitboxes.Count > 0 && unsure.Count > 0) src.Notes.Add("hitboxes: size / shape not confirmed (the data's notes: the hitboxes box's tooltip)");
                    Preview.HitboxNote = unsure.Count == 0 ? "The hitboxes of the clip's rate data (its sidecar .json), live on their frames." :
                        "Not confirmed (the data's own notes):\n- " + string.Join("\n- ", unsure);
                }
                else { src = proj.RigScene3D(null, dropped); src.Notes.Add("the source model at rest"); }
                if (e != null && e.Parts.Count > 0 && sc != null && clip != null) proj.AddParts(src, e, GameFrame);
            }
            catch (Exception ex) { src = new RScene(); src.Notes.Add("can't pose the source: " + ex.Message); }
            src.Title = srcTitle;
            RScene bs = new RScene { Title = baseTitle };
            if (proj.Base != null)
            {
                try
                {
                    bs = proj.Base.Scene(baseMotion ? Current : null, at);
                    bs.Title = baseTitle;
                    if (baseMotion)
                    {
                        // its own hitboxes: its scripts run by the Hitbox Viewer's engine, drawn where and as the viewer draws them
                        bs.Hitboxes.AddRange(proj.Base.Hitboxes(Current, BaseGame));
                        foreach (var h in bs.Hitboxes) h.Selected = h.Id == SelectedHitbox;
                        // its effects as the viewer marks them (and its sword trails)
                        bs.Effects.AddRange(proj.Base.Effects(Current, BaseGame));
                        foreach (var fx in bs.Effects) fx.Selected = fx.Index == SelectedEffect;
                        bs.Trails.AddRange(proj.Base.Trails(Current, BaseGame));
                        var state = proj.Base.BodyState(Current, BaseGame);
                        if (state.Count > 0) bs.Notes.Add(string.Join(", ", state));
                    }
                }
                catch (Exception ex) { bs.Notes.Add("can't pose the base: " + ex.Message); }
            }
            RScene mp = new RScene { Title = "mapped" };
            if (Preview.Mode == PreviewPanel.ShowAll && sc != null && clip != null)
            {
                try
                {
                    Sm4shCommand.Viewer.Mat4[] pose;
                    mp = Retarget.Mapped(proj, p.Source, p.Clip, frame, boxes, out pose);
                    // the base's effects at the same point of the slot, on the mapped bones
                    if (Preview.MappedEffectBox.Checked && pose != null && baseMotion && proj.Base != null)
                        mp.Effects.AddRange(proj.Base.Effects(Current, BaseGameOf(GameFrame), pose));
                }
                catch (Exception ex) { mp.Notes.Add("can't map: " + ex.Message); }
                mp.Title = "mapped: " + p.Clip + " on " + (proj.Base == null ? "?" : proj.Base.Name) + " (skeleton)";
            }
            Preview.SetScenes(src, bs, mp);
        }

        /// <summary>n game frames on, as play moves (the whole slot, every piece, with its rates; no clip: the base
        /// motion): at the end, back to game frame 0 with "loop", else stop on the last frame (PlayClock.Wrap).</summary>
        public void Advance(int n = 1)
        {
            bool ended;
            long loops;
            int g = PlayClock.Wrap(GameFrame + (long)Math.Max(1, n), TotalFrames, Preview.LoopBox.Checked, out ended, out loops);
            if (ended) Preview.Playing = false;
            ShowGameFrame(g);
        }

        // ------------------------------------------------------------ list actions
        void KeepBaseForUndecided()
        {
            var p = main.Project;
            int n = 0;
            foreach (var s in p.AllSlots().Where(s => !s.IsNew))
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                if (e != null && e.Use != null) continue;
                p.Entry(s, true).Use = "base";
                n++;
            }
            main.MarkDirty();
            Rebuild();
            ShowSlot();
            main.SetStatus(n + " undecided slots now keep the base's animation.");
        }

        void NewSlotDialog()
        {
            var p = main.Project;
            if (p.Base == null) { main.Warn("Load the base fighter first (1. Project)."); return; }
            using (var d = new Form { Text = "New slot", FormBorderStyle = FormBorderStyle.FixedDialog, StartPosition = FormStartPosition.CenterParent,
                                      ClientSize = new Size(470, 150), MinimizeBox = false, MaximizeBox = false })
            {
                var folder = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Left = 130, Top = 12, Width = 160 };
                folder.Items.AddRange(p.Base.MotionFolders.Cast<object>().ToArray());
                folder.SelectedItem = Current != null && p.Base.MotionFolders.Contains(Current.Folder) ? Current.Folder : "body";
                if (folder.SelectedIndex < 0 && folder.Items.Count > 0) folder.SelectedIndex = 0;
                var key = new TextBox { Left = 130, Top = 44, Width = 320, Text = Current != null ? Current.Key + "Hold" : "D00SpecialNHold" };
                var why = new Label { Left = 12, Top = 76, Width = 440, Height = 32, ForeColor = System.Drawing.Color.Firebrick };
                var ok = new Button { Text = "Add", Left = 290, Top = 112, Width = 75, DialogResult = DialogResult.OK };
                var cancel = new Button { Text = "Cancel", Left = 375, Top = 112, Width = 75, DialogResult = DialogResult.Cancel };
                d.Controls.AddRange(new Control[] { new Label { Text = "Motion folder:", Left = 12, Top = 15, AutoSize = true }, folder,
                                                    new Label { Text = "Motion key:", Left = 12, Top = 47, AutoSize = true }, key, why, ok, cancel });
                d.AcceptButton = ok;
                d.CancelButton = cancel;
                Action check = () =>
                {
                    string prob = p.NewSlotProblem(folder.SelectedItem as string, key.Text.Trim());
                    why.Text = prob ?? "Script name: " + SlotGroups.ScriptName(key.Text.Trim()) + " (goes in ModAnimNames.txt when the port is built)";
                    why.ForeColor = prob == null ? System.Drawing.Color.DimGray : System.Drawing.Color.Firebrick;
                    ok.Enabled = prob == null;
                };
                key.TextChanged += (s, e) => check();
                folder.SelectedIndexChanged += (s, e) => check();
                check();
                if (d.ShowDialog(this) != DialogResult.OK) return;
                var slot = p.AddNewSlot(folder.SelectedItem as string, key.Text.Trim());
                main.MarkDirty();
                Rebuild();
                SelectSlot(slot.Folder, slot.Key);
            }
        }
    }
}
