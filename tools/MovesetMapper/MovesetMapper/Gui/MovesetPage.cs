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
    /// highlighted) and the selected slot's editor: keep the base's animation, or source clip pieces (each trimmed on a
    /// timeline), the length, facing turn, body height, last-frame hold and notes.</summary>
    public class MovesetPage : UserControl
    {
        readonly MainForm main;
        public readonly TreeView Slots = new TreeView { Dock = DockStyle.Fill, HideSelection = false, FullRowSelect = true, ShowLines = false };
        public readonly TextBox Filter = new TextBox { Width = 150 };
        public readonly CheckBox UndecidedOnly = new CheckBox { Text = "undecided only", AutoSize = true };
        public readonly Label Header = new Label { AutoSize = true, Font = new Font(SystemFonts.DefaultFont.FontFamily, 11f, FontStyle.Bold) };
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
        public readonly Label Result = new Label { AutoSize = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold) };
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
        readonly Panel sourcePanel = new Panel { Dock = DockStyle.Top, Height = 610 };
        public SlotInfo Current { get; private set; }
        /// <summary>The game frame shown (60 a second; 0 .. the slot's Total - 1).</summary>
        public int GameFrame { get; private set; }
        /// <summary>The slot's timing (null: not a source slot with clips).</summary>
        public SlotTiming Timing { get; private set; }
        bool following;
        bool loading;

        public static readonly Color UndecidedBack = Color.FromArgb(255, 225, 225);

        public MovesetPage(MainForm main)
        {
            this.main = main;
            Padding = new Padding(6);
            var split = new SplitContainer { Dock = DockStyle.Fill, FixedPanel = FixedPanel.Panel1 };

            // ---- the slot list
            var filterRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            filterRow.Controls.Add(new Label { Text = "Find:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            filterRow.Controls.Add(Filter);
            filterRow.Controls.Add(UndecidedOnly);
            Filter.TextChanged += (s, e) => Rebuild();
            UndecidedOnly.CheckedChanged += (s, e) => Rebuild();
            var listButtons = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 66 };
            var newSlot = new Button { Text = "New slot...", AutoSize = true };
            var delSlot = new Button { Text = "Remove new slot", AutoSize = true };
            var keepRest = new Button { Text = "Keep base for undecided", AutoSize = true };
            newSlot.Click += (s, e) => NewSlotDialog();
            delSlot.Click += (s, e) =>
            {
                if (Current != null && Current.IsNew) { main.Project.RemoveNewSlot(Current); Current = null; main.MarkDirty(); Rebuild(); }
            };
            keepRest.Click += (s, e) => KeepBaseForUndecided();
            listButtons.Controls.AddRange(new Control[] { newSlot, delSlot, keepRest });
            Slots.AfterSelect += (s, e) => { var si = e.Node.Tag as SlotInfo; if (si != null) Select(si); };
            split.Panel1.Controls.Add(Slots);
            split.Panel1.Controls.Add(filterRow);
            split.Panel1.Controls.Add(listButtons);

            // ---- the editor
            var head = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 46, FlowDirection = FlowDirection.TopDown, WrapContents = false };
            head.Controls.Add(Header);
            head.Controls.Add(SubHeader);
            var useRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 28 };
            useRow.Controls.AddRange(new Control[] { UseNone, UseBase, UseSource });
            foreach (var r in new[] { UseNone, UseBase, UseSource }) r.CheckedChanged += (s, e) => { if (((RadioButton)s).Checked) UseChanged(); };

            var clipsBox = new GroupBox { Text = "Clips (joined in order; frames 0 = the clip's first frame, last included)", Dock = DockStyle.Top, Height = 230 };
            foreach (var c in new[] { "#", "Source", "Clip", "First", "Last", "Frames" })
                Pieces.Columns.Add(c, c == "Clip" ? 170 : c == "Source" ? 90 : c == "#" ? 28 : 50);
            Pieces.SelectedIndexChanged += (s, e) => ShowPiece();
            var addRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            var add = new Button { Text = "Add", Width = 64 };
            var remove = new Button { Text = "Remove", Width = 64 };
            var up = new Button { Text = "Up", Width = 64 };
            var down = new Button { Text = "Down", Width = 64 };
            add.Click += (s, e) => AddPiece();
            remove.Click += (s, e) => RemovePiece();
            up.Click += (s, e) => MovePiece(-1);
            down.Click += (s, e) => MovePiece(1);
            addRow.Controls.AddRange(new Control[] { ClipPicker, add, remove, up, down });
            var trimRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            trimRow.Controls.Add(new Label { Text = "First:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            trimRow.Controls.Add(FirstBox);
            trimRow.Controls.Add(new Label { Text = "Last:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            trimRow.Controls.Add(LastBox);
            trimRow.Controls.Add(new Label { Text = "(drag the blue handles; click to show a frame)", AutoSize = true, ForeColor = Color.Gray, Padding = new Padding(0, 6, 0, 0) });
            FirstBox.ValueChanged += (s, e) => TrimChanged((int)FirstBox.Value, -1);
            LastBox.ValueChanged += (s, e) => TrimChanged(-1, (int)LastBox.Value);
            Timeline.RangeChanged += (s, e) => TrimChanged(Timeline.First, Timeline.Last);
            Timeline.CurrentChanged += (s, e) => TimelineClicked();
            Timeline.Seek += SeekTo;
            clipsBox.Controls.Add(trimRow);
            clipsBox.Controls.Add(Timeline);
            clipsBox.Controls.Add(Pieces);
            clipsBox.Controls.Add(addRow);

            var timing = new GroupBox { Text = "Length, facing and height", Dock = DockStyle.Top, Height = 98 };
            var t1 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            LengthMode.Items.AddRange(new object[] { "the source's length", "match the base motion", "a number of frames:" });
            t1.Controls.Add(new Label { Text = "Length:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            t1.Controls.Add(LengthMode);
            t1.Controls.Add(LengthFrames);
            t1.Controls.Add(new Label { Text = " Hold the last frame:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            t1.Controls.Add(HoldBox);
            var t2 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            t2.Controls.Add(new Label { Text = "Facing turn (yaw):", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            t2.Controls.Add(YawDefault);
            t2.Controls.Add(YawBox);
            t2.Controls.Add(new Label { Text = "  Body height:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            t2.Controls.Add(HeightOn);
            t2.Controls.Add(HeightBox);
            timing.Controls.Add(t2);
            timing.Controls.Add(t1);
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

            var resultRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 40 };
            Result.MaximumSize = new Size(540, 0);
            resultRow.Controls.Add(Result);

            // ---- the motion rates
            var ratesBox = new GroupBox { Text = "Motion rate (like ME_ANM_SPEED_SET: from a source frame on, the clips play this many times as fast)", Dock = DockStyle.Top, Height = 240 };
            foreach (var c in new[] { "From frame", "Rate", "Origin" }) RateList.Columns.Add(c, c == "Origin" ? 250 : 80);
            RateList.SelectedIndexChanged += (s, e) => RateSelected();
            var r0 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            r0.Controls.Add(new Label { Text = "Rates from:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            r0.Controls.Add(RatesFromBox);
            RatesFromBox.SelectedIndexChanged += (s, e) => RatesFromChanged();
            var r1 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            r1.Controls.Add(new Label { Text = "From:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            r1.Controls.Add(RateFromBox);
            r1.Controls.Add(new Label { Text = "rate:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            r1.Controls.Add(RateValueBox);
            r1.Controls.AddRange(new Control[] { RateAdd, RateChange, RateRemove });
            var r2 = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 30 };
            r2.Controls.AddRange(new Control[] { RateAddAtPlayhead, RateFill });
            var rateHelp = new Label { Dock = DockStyle.Top, Height = 60, ForeColor = Color.DimGray, Text =
                "Frames count as First / Last do (the clip's own numbers); with several clips they go on across the joined clips. " +
                "The first row starts at the first frame; before any row the rate is 1. A fixed length keeps the rates' shape and " +
                "scales every rate by one factor to fit it." };
            RateAdd.Click += (s, e) => AddRate((int)RateFromBox.Value, (double)RateValueBox.Value);
            RateAddAtPlayhead.Click += (s, e) => AddRateAtPlayhead();
            RateChange.Click += (s, e) => ChangeRate();
            RateRemove.Click += (s, e) => RemoveRate();
            RateFill.Click += (s, e) => FillRatesFromData();
            ratesBox.Controls.Add(rateHelp);
            ratesBox.Controls.Add(r2);
            ratesBox.Controls.Add(r1);
            ratesBox.Controls.Add(RateList);
            ratesBox.Controls.Add(r0);

            sourcePanel.Controls.Add(resultRow);
            sourcePanel.Controls.Add(ratesBox);
            sourcePanel.Controls.Add(timing);
            sourcePanel.Controls.Add(clipsBox);

            var notesBox = new GroupBox { Text = "Notes (anything that isn't an animation: charging, holding, stances, command grabs, multi-part specials ...)", Dock = DockStyle.Top, Height = 170 };
            notesBox.Controls.Add(Notes);
            Notes.Dock = DockStyle.Fill;
            Notes.MinimumSize = new Size(100, 120);       // (Mono keeps a multiline box one line high otherwise)
            Notes.TextChanged += (s, e) => Edit(en => en.Notes = Notes.Text, false);

            var left = new Panel { Dock = DockStyle.Left, Width = 560, AutoScroll = true };
            left.Controls.Add(notesBox);
            left.Controls.Add(sourcePanel);
            left.Controls.Add(useRow);
            left.Controls.Add(head);
            var right = new Panel { Dock = DockStyle.Fill, Padding = new Padding(6, 0, 0, 0) };
            var prevRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 26 };
            prevRow.Controls.Add(new Label { Text = "Preview in game frames (60 a second): the clips as the slot plays them, the base at the same point (drag: turn, right-drag: move, wheel: zoom)", AutoSize = true, ForeColor = Color.DimGray, Padding = new Padding(0, 4, 0, 0) });
            Preview.Advance += n => Advance(n);
            Preview.Seek += SeekTo;
            Preview.Changed += (s, e) => UpdatePreview();
            right.Controls.Add(Preview);
            right.Controls.Add(prevRow);
            editor.Controls.Add(right);
            editor.Controls.Add(left);
            split.Panel2.Controls.Add(editor);
            Controls.Add(split);
            split.Panel1MinSize = 200;
            // the list's width once the page has its size (set earlier, it is clamped to the size the split had then)
            bool placed = false;
            split.SizeChanged += (s, e) => { if (!placed && split.Width > 700) { placed = true; split.SplitterDistance = 300; } };
            ShowSlot();
        }

        // ------------------------------------------------------------ the list
        string StatusText(SlotInfo s, SlotEntry e)
        {
            if (e == null || e.Use == null) return "undecided";
            if (e.Use == "base") return "keep base";
            if (e.Pieces.Count == 0) return "source: no clip yet";
            var p = e.Pieces[0];
            return p.Clip + " " + p.First + "-" + p.Last + (e.Pieces.Count > 1 ? " +" + (e.Pieces.Count - 1) : "");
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
            foreach (var g in SlotGroups.All)
            {
                var items = all.Where(s => s.Group == g[0]).ToList();
                if (items.Count == 0) continue;
                var gn = new TreeNode(GroupText(g, items)) { NodeFont = new Font(Slots.Font, FontStyle.Bold), Tag = g };
                foreach (var s in items)
                {
                    var e = p.Mapping.Slot(s.Folder, s.Key);
                    bool und = e == null || e.Use == null;
                    if (UndecidedOnly.Checked && !und) continue;
                    if (f.Length > 0 && !(s.Key + " " + s.Script + " " + s.Friendly + " " + s.Folder).ToLowerInvariant().Contains(f)) continue;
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

        string NodeText(SlotInfo s, SlotEntry e)
        {
            string fr = s.Frames.HasValue ? s.Frames + "f" : "new";
            return string.Format("{0}{1}{2}  [{3}]  - {4}", s.Folder == "body" ? "" : s.Folder + "/", s.Script,
                                 s.Friendly.Length > 0 ? " (" + s.Friendly + ")" : "", fr, StatusText(s, e));
        }

        static void Tint(TreeNode n, SlotEntry e)
        {
            if (e == null || e.Use == null) { n.BackColor = UndecidedBack; n.ForeColor = System.Drawing.Color.Firebrick; }
            else if (e.Use == "base") { n.BackColor = System.Drawing.Color.Empty; n.ForeColor = System.Drawing.Color.Gray; }
            else { n.BackColor = System.Drawing.Color.Empty; n.ForeColor = System.Drawing.Color.DarkGreen; }
        }

        string GroupText(string[] g, List<SlotInfo> items)
        {
            int decided = items.Count(s => { var e = main.Project.Mapping.Slot(s.Folder, s.Key); return e != null && e.Use != null; });
            return string.Format("{0}  ({1} / {2} decided)", g[1], decided, items.Count);
        }

        void RefreshNode()
        {
            if (Current == null) return;
            var all = main.Project.AllSlots();
            foreach (TreeNode g in Slots.Nodes)
            {
                var gid = g.Tag as string[];
                if (gid != null && gid[0] == Current.Group) g.Text = GroupText(gid, all.Where(s => s.Group == gid[0]).ToList());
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
            sourcePanel.Enabled = UseSource.Checked;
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

        void UpdateResult()
        {
            var e = Entry(false);
            Timing = e != null && e.Use == "source" && e.Pieces.Any(p => p.Count > 0) ? main.Project.Timing(e, Current.Frames) : null;
            if (Timing != null) GameFrame = Math.Max(0, Math.Min(GameFrame, Math.Max(0, Timing.Total - 1)));
            if (Current == null || e == null || e.Use == null) { Result.Text = Current == null ? "" : "Undecided: the builder will ask."; return; }
            if (e.Use == "base") { Result.Text = "The base's animation is kept (" + (Current.Frames ?? 0) + " frames)."; return; }
            if (Timing == null) { Result.Text = "Result: no clip yet."; return; }
            var t = Timing;
            bool rated = t.Rate.Any(r => Math.Abs(r - 1) > 1e-9);
            string fps = string.Join(" / ", t.Fps.Distinct().Select(f => Num(f)));
            string how = string.Format("{0} source frames at {1} fps{2} = {3} game frames", t.N, fps, rated ? " with the rates" : "", Num(t.D));
            string fit = e.Length == "base" ? ", fitted to the base's " + t.Length + " (every rate x" + Num(t.D / Math.Max(1, t.Length)) + ")" :
                         e.Length == "frames" ? ", fitted to " + t.Length + " (every rate x" + Num(t.D / Math.Max(1, t.Length)) + ")" : "";
            Result.Text = string.Format("Result: {0} game frames at 60 fps ({1}{2}{3}){4}", t.Total, how, fit, t.Hold > 0 ? ", +" + t.Hold + " held" : "",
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

        void RemovePiece()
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
            Timeline.Frames = clip != null ? clip.Frames : Current != null && Current.Frames.HasValue ? Math.Max(1, Current.Frames.Value) : 1;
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

        /// <summary>A piece's index in the timing (-1: none).</summary>
        int TimingPiece(Piece p) { return Timing == null || p == null ? -1 : Timing.Pieces.IndexOf(p); }

        /// <summary>The game frames the slot plays (the base motion's when there is no clip).</summary>
        public int TotalFrames
        {
            get { return Timing != null ? Math.Max(1, Timing.Total) : Current != null && Current.Frames.HasValue ? Math.Max(1, Current.Frames.Value) : 1; }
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

        /// <summary>The frame buttons and keys: "home", "back", "forward", "end" (a game frame each).</summary>
        public void SeekTo(string what)
        {
            int g = what == "home" ? 0 : what == "end" ? TotalFrames - 1 : what == "back" ? GameFrame - 1 : what == "forward" ? GameFrame + 1 : GameFrame;
            ShowGameFrame(g);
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
                    RateList.Items.Add(new ListViewItem(new[] { r.From.ToString(), Num(r.Rate), r.Origin == null ? "yours" : "from " + r.Origin }));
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
        /// <summary>The base motion's frame shown with the game frame: the same game frame when the length is the base's
        /// (or there is no clip), else the same point of the slot (proportional).</summary>
        public float BaseFrame()
        {
            if (Current == null || !Current.Frames.HasValue || Current.Frames <= 0) return 0;
            int b = Current.Frames.Value;
            var e = Entry(false);
            if (Timing == null || (e != null && e.Length == "base")) return Math.Min(GameFrame, b - 1);
            double u = TotalFrames > 1 ? GameFrame / (double)(TotalFrames - 1) : 0;
            return (float)Math.Round(Math.Max(0, Math.Min(1, u)) * (b - 1));
        }

        /// <summary>The timeline's rate band, change markers, game-frame ticks, hit bars, playhead and readout.</summary>
        void DecorateTimeline(TimingSample s)
        {
            Timeline.Segments.Clear();
            Timeline.Changes.Clear();
            Timeline.GameTicks.Clear();
            Timeline.Hits.Clear();
            Timeline.Cancels.Clear();
            Timeline.Playhead = double.NaN;
            var p = SelectedPiece;
            int ti = TimingPiece(p);
            var e = Entry(false);
            if (Timing == null || ti < 0)
            {
                Timeline.Readout = string.Format("game frame {0} / {1}", GameFrame, TotalFrames - 1);
                Timeline.Invalidate();
                return;
            }
            var t = Timing;
            int off = t.Offset[ti];
            for (int j = off; j < off + p.Count; )
            {
                int k = j;
                while (k + 1 < off + p.Count && Math.Abs(t.Rate[k + 1] - t.Rate[j]) < 1e-12) k++;
                Timeline.Segments.Add(new[] { p.First + (j - off), p.First + (k - off) + 1.0, t.Rate[j] });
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
                if (gs.Piece == ti) Timeline.GameTicks.Add(gs.ClipFrame);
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
                Timeline.Hits.Add(Tuple.Create(a, b, ga == gb ? "g" + ga : "g" + ga + "-" + gb));
            }
            foreach (var c in main.Project.CancelsFor(e, p))
                if (c.Item1 >= p.First && c.Item1 <= p.Last) Timeline.Cancels.Add(Tuple.Create(c.Item1, c.Item2));
            if (s.Piece == ti) Timeline.Playhead = s.ClipFrame;
            Timeline.Readout = string.Format("game frame {0} / {1}  |  source frame {2}{3}  |  x{4}", GameFrame, TotalFrames - 1, Num(s.ClipFrame),
                s.Held ? " (held)" : "", Num(s.Rate * (e.Length == "source" ? 1 : t.Scale)));
            Timeline.Invalidate();
        }

        public void UpdatePreview()
        {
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
            string baseTitle = proj.Base == null ? "base (not loaded)" :
                "base: " + proj.Base.Name + (Current != null && Current.Frames.HasValue ? " " + Current.Script + ", frame " + at : " (rest)");
            string srcTitle = sc != null && clip != null ? string.Format("{0}: {1}, frame {2}", p.Source, p.Clip, Num(frame)) : Current == null ? "" : "no source clip";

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
            }
            catch (Exception ex) { src = new RScene(); src.Notes.Add("can't pose the source: " + ex.Message); }
            src.Title = srcTitle;
            RScene bs = new RScene { Title = baseTitle };
            if (proj.Base != null)
            {
                try { bs = proj.Base.Scene(Current != null && Current.Frames.HasValue ? Current : null, at); bs.Title = baseTitle; }
                catch (Exception ex) { bs.Notes.Add("can't pose the base: " + ex.Message); }
            }
            RScene mp = new RScene { Title = "mapped" };
            if (Preview.Mode == PreviewPanel.ShowAll && sc != null && clip != null)
            {
                try { mp = Retarget.Mapped(proj, p.Source, p.Clip, frame, boxes); }
                catch (Exception ex) { mp.Notes.Add("can't map: " + ex.Message); }
                mp.Title = "mapped: " + p.Clip + " on " + (proj.Base == null ? "?" : proj.Base.Name) + " (skeleton)";
            }
            Preview.SetScenes(src, bs, mp);
        }

        /// <summary>Play: n game frames on (the whole slot, every piece, with its rates; no clip: the base motion); at the
        /// end, back to game frame 0 with "loop", else stop on the last frame.</summary>
        public void Advance(int n = 1)
        {
            int total = TotalFrames, g = GameFrame + Math.Max(1, n);
            if (g > total - 1)
            {
                if (Preview.LoopBox.Checked) g = total <= 1 ? 0 : g % total;
                else { Preview.Playing = false; g = total - 1; }
            }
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
