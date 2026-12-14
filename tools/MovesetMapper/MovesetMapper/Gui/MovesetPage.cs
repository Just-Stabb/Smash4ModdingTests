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
        readonly Panel editor = new Panel { Dock = DockStyle.Fill };
        readonly Panel sourcePanel = new Panel { Dock = DockStyle.Top, Height = 360 };
        public SlotInfo Current { get; private set; }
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
            Timeline.CurrentChanged += (s, e) => UpdatePreview();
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

            var resultRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 26 };
            resultRow.Controls.Add(Result);
            sourcePanel.Controls.Add(resultRow);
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
            prevRow.Controls.Add(new Label { Text = "Preview: the clip at the timeline's frame, the base at the same point (drag: turn, right-drag: move, wheel: zoom)", AutoSize = true, ForeColor = Color.DimGray, Padding = new Padding(0, 4, 0, 0) });
            Preview.Tick += (s, e) => Advance();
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
            UpdateEnabled();
            UpdateResult();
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

        void UpdateResult()
        {
            var e = Entry(false);
            if (Current == null || e == null || e.Use == null) { Result.Text = Current == null ? "" : "Undecided: the builder will ask."; return; }
            if (e.Use == "base") { Result.Text = "The base's animation is kept (" + (Current.Frames ?? 0) + " frames)."; return; }
            int src = e.Pieces.Sum(p => Math.Max(0, p.Count));
            var n = e.ResultFrames(Current.Frames);
            Result.Text = string.Format("Result: {0} frames ({1} from the clips{2}{3}){4}", n, src, e.Length == "base" ? ", re-timed to the base's " + Current.Frames :
                e.Length == "frames" ? ", re-timed to " + e.LengthFrames : "", e.Hold > 0 ? ", +" + e.Hold + " held" : "",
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
            e.Pieces.Add(new Piece { Source = source, Clip = clip, First = first, Last = last });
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
            e.Pieces.RemoveAt(i);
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
            var p = e.Pieces[i];
            e.Pieces[i] = e.Pieces[j];
            e.Pieces[j] = p;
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
            UpdatePreview();
        }

        void TrimChanged(int first, int last)
        {
            if (loading) return;
            var p = SelectedPiece;
            if (p == null) return;
            if (first >= 0) p.First = first;
            if (last >= 0) p.Last = last;
            if (p.Last < p.First) { if (first >= 0) p.Last = p.First; else p.First = p.Last; }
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
            Changed();
        }

        // ------------------------------------------------------------ the preview
        /// <summary>The base motion's frame shown with the timeline's: the same point of the trimmed piece (no piece:
        /// the timeline is the base motion's).</summary>
        public float BaseFrame()
        {
            var p = SelectedPiece;
            var clip = p == null ? null : main.Project.Clip(p.Source, p.Clip);
            if (Current == null || !Current.Frames.HasValue || Current.Frames <= 0) return 0;
            if (clip == null) return Math.Min(Timeline.Current, Current.Frames.Value - 1);
            double u = p.Count > 1 ? (Timeline.Current - p.First) / (double)(p.Count - 1) : 0;
            return (float)Math.Round(Math.Max(0, Math.Min(1, u)) * (Current.Frames.Value - 1));
        }

        public void UpdatePreview()
        {
            var proj = main.Project;
            var p = SelectedPiece;
            FbxScene sc = null;
            FbxClip clip = null;
            if (p != null && proj.Scenes.TryGetValue(p.Source, out sc)) clip = sc.Clip(p.Clip);
            var dropped = new HashSet<string>(proj.BoneMap.Bones.Where(kv => kv.Value.Action == "drop").Select(kv => kv.Key));
            float at = BaseFrame();
            string baseTitle = proj.Base == null ? "base (not loaded)" :
                "base: " + proj.Base.Name + (Current != null && Current.Frames.HasValue ? " " + Current.Script + ", frame " + at : " (rest)");
            string srcTitle = sc != null && clip != null ? string.Format("{0}: {1}, frame {2}", p.Source, p.Clip, Timeline.Current) : Current == null ? "" : "no source clip";
            Preview.SetFps(clip != null ? clip.Fps : 60);

            // the 2D skeletons
            var flat = Preview.Flat;
            if (sc != null && clip != null)
            {
                flat.LeftSkel.Title = srcTitle;
                flat.LeftSkel.Pos = sc.BonePositions(clip, Timeline.Current);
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
            RScene src;
            try
            {
                if (sc != null && clip != null) src = proj.SourceScene(p.Source, p.Clip, Timeline.Current, null, dropped);
                else { src = proj.RigScene3D(null, dropped); src.Notes.Add("the source model at rest"); }
            }
            catch (Exception e) { src = new RScene(); src.Notes.Add("can't pose the source: " + e.Message); }
            src.Title = srcTitle;
            RScene bs = new RScene { Title = baseTitle };
            if (proj.Base != null)
            {
                try { bs = proj.Base.Scene(Current != null && Current.Frames.HasValue ? Current : null, at); bs.Title = baseTitle; }
                catch (Exception e) { bs.Notes.Add("can't pose the base: " + e.Message); }
            }
            RScene mp = new RScene { Title = "mapped" };
            if (Preview.Mode == PreviewPanel.ShowAll && sc != null && clip != null)
            {
                try { mp = Retarget.Mapped(proj, p.Source, p.Clip, Timeline.Current); }
                catch (Exception e) { mp.Notes.Add("can't map: " + e.Message); }
                mp.Title = "mapped: " + p.Clip + " on " + (proj.Base == null ? "?" : proj.Base.Name) + " (skeleton)";
            }
            Preview.SetScenes(src, bs, mp);
        }

        /// <summary>Play: the next frame of the trimmed range (no clip: of the base motion); at its end, back to its
        /// first frame with "loop", else stop.</summary>
        public void Advance()
        {
            int first = Timeline.RangeEnabled ? Timeline.First : 0, last = Timeline.RangeEnabled ? Timeline.Last : Timeline.Frames - 1;
            if (Timeline.Current < first) Timeline.Current = first;
            else if (Timeline.Current >= last)
            {
                if (Preview.LoopBox.Checked) Timeline.Current = first;
                else { Preview.Playing = false; return; }
            }
            else Timeline.Current = Timeline.Current + 1;
            UpdatePreview();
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
