using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>Tab 2: every source bone -> a base bone (map), or kept as an extra bone, or dropped. Auto-suggested by
    /// name and position; the user's own choices are marked "user" and kept by later suggestions.</summary>
    public class SkeletonPage : UserControl
    {
        readonly MainForm main;
        public readonly ListView Bones = new ListView { View = View.Details, FullRowSelect = true, HideSelection = false, Dock = DockStyle.Fill, MultiSelect = true };
        public readonly RadioButton MapRadio = new RadioButton { Text = "Map to the base bone:", AutoSize = true };
        public readonly RadioButton ExtraRadio = new RadioButton { Text = "Keep as an extra bone", AutoSize = true };
        public readonly RadioButton DropRadio = new RadioButton { Text = "Drop", AutoSize = true };
        public readonly ComboBox Target = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 230 };
        public readonly Label Selected = new Label { AutoSize = true, Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold) };
        public readonly Label Summary = new Label { AutoSize = true, ForeColor = Color.DimGray, MaximumSize = new Size(330, 0) };
        public readonly PreviewPanel Preview = new PreviewPanel(false, false) { Dock = DockStyle.Fill };
        /// <summary>(v0.5.1) Whose bones are mapped: your character's onto the base fighter (the bone map), or a slot part's
        /// model onto the Smash 4 fighter it borrows a move from.</summary>
        public readonly ComboBox MapFor = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 520 };
        readonly List<KeyValuePair<string, SlotPart>> forParts = new List<KeyValuePair<string, SlotPart>>();
        Button loadButton, saveButton;
        bool loading;
        List<BoneInfo> src = new List<BoneInfo>(), dst = new List<BoneInfo>();

        public static readonly Color Undecided = Color.FromArgb(255, 225, 225), ExtraColor = Color.FromArgb(225, 235, 255), DropColor = Color.FromArgb(238, 238, 238);

        public SkeletonPage(MainForm main)
        {
            this.main = main;
            Padding = new Padding(8);
            foreach (var c in new[] { "Source bone", "Action", "Base bone", "By", "Score" })
                Bones.Columns.Add(c, c == "Source bone" ? 260 : c == "Base bone" ? 140 : 70);
            Bones.SelectedIndexChanged += (s, e) => ShowSelected();

            var side = new Panel { Dock = DockStyle.Right, Width = 480, Padding = new Padding(8, 0, 0, 0) };
            Preview.Bones.Checked = true;
            Preview.Changed += (s, e) => UpdatePreview();
            var flow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 330, FlowDirection = FlowDirection.TopDown, WrapContents = false };
            var suggest = new Button { Text = "Auto-suggest (keep my choices)", AutoSize = true };
            var suggestAll = new Button { Text = "Auto-suggest everything again", AutoSize = true };
            var load = new Button { Text = "Load a bone map...", AutoSize = true };
            var save = new Button { Text = "Save the bone map as...", AutoSize = true };
            suggest.Click += (s, e) => { Suggest(true); main.MarkDirty(); Rebuild(); };
            suggestAll.Click += (s, e) => { Suggest(false); main.MarkDirty(); Rebuild(); };
            load.Click += (s, e) => LoadBoneMapDialog();
            save.Click += (s, e) => SaveBoneMapDialog();
            loadButton = load;
            saveButton = save;
            var row = new FlowLayoutPanel { AutoSize = true, FlowDirection = FlowDirection.LeftToRight, WrapContents = false };
            row.Controls.Add(MapRadio);
            row.Controls.Add(Target);
            flow.Controls.AddRange(new Control[] { Selected, row, ExtraRadio, DropRadio, new Label { Height = 6 }, suggest, suggestAll, load, save,
                                                   new Label { Height = 4 }, Summary });
            MapRadio.CheckedChanged += (s, e) => Apply();
            ExtraRadio.CheckedChanged += (s, e) => Apply();
            DropRadio.CheckedChanged += (s, e) => Apply();
            Target.SelectedIndexChanged += (s, e) => { if (!loading) { loading = true; MapRadio.Checked = true; loading = false; Apply(); } };
            side.Controls.Add(Preview);
            side.Controls.Add(flow);

            var forRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 32, WrapContents = false };
            forRow.Controls.Add(new Label { Text = "Map for:", AutoSize = true, Margin = new Padding(0, 7, 4, 0), Font = new Font(SystemFonts.DefaultFont, FontStyle.Bold) });
            forRow.Controls.Add(MapFor);
            MapFor.SelectedIndexChanged += (s, e) => { if (!loading) Rebuild(); };

            Controls.Add(Bones);
            Controls.Add(side);
            Controls.Add(forRow);
        }

        /// <summary>The part whose bones are mapped (null: your character onto the base fighter).</summary>
        public SlotPart Part { get { int i = MapFor.SelectedIndex - 1; return i >= 0 && i < forParts.Count ? forParts[i].Value : null; } }

        /// <summary>The decisions being edited: the bone map's, or the part's borrow map.</summary>
        IDictionary<string, BoneEntry> Map { get { var pt = Part; return pt != null ? pt.Borrow.Bones : main.Project.BoneMap.Bones; } }

        void Suggest(bool keepUser)
        {
            var pt = Part;
            if (pt != null) main.Project.SuggestBorrowBones(pt, keepUser);
            else main.Project.SuggestBones(keepUser);
        }

        /// <summary>Shows the map for a slot's borrowed part (the review's "Map its bones" link).</summary>
        public void ShowFor(SlotPart pt)
        {
            Rebuild();
            int i = forParts.FindIndex(kv => ReferenceEquals(kv.Value, pt));
            if (i >= 0) MapFor.SelectedIndex = i + 1;
        }

        void FillMapFor()
        {
            var p = main.Project;
            var keep = Part;
            forParts.Clear();
            forParts.AddRange(p.BorrowParts());
            MapFor.Items.Clear();
            MapFor.Items.Add("Your character -> the base fighter (the bone map)");
            foreach (var kv in forParts)
            {
                var b = kv.Value.Borrow;
                string who = b.Fighter != null ? Path.GetFileName(b.Fighter.TrimEnd('/', '\\')) : (b.Hint.Length > 0 ? b.Hint + " (not chosen yet)" : "(no fighter chosen)");
                MapFor.Items.Add(kv.Key + ": " + kv.Value.Label + " -> " + who + "'s " + (b.Script ?? "move"));
            }
            int i = keep == null ? -1 : forParts.FindIndex(kv => ReferenceEquals(kv.Value, keep));
            MapFor.SelectedIndex = i >= 0 ? i + 1 : 0;
        }

        public void Rebuild()
        {
            loading = true;
            var p = main.Project;
            FillMapFor();
            var part = Part;
            if (part == null)
            {
                src = p.SourceBones();
                dst = p.BaseBones();
                if (src.Count > 0 && dst.Count > 0 && p.BoneMap.Bones.Count == 0) p.SuggestBones(true);
            }
            else
            {
                var m = p.LoadModel(part.Borrow.Model);
                src = Project.BonesOf(m == null ? null : m.Scene);
                dst = Project.BonesOf(p.Borrowed(part.Borrow.Fighter));
                if (src.Count > 0 && dst.Count > 0 && part.Borrow.Bones.Count == 0) p.SuggestBorrowBones(part, true);
            }
            loadButton.Enabled = saveButton.Enabled = part == null;
            var map = Map;
            var sel = Bones.SelectedItems.Cast<ListViewItem>().Select(i => (string)i.Tag).ToList();
            Bones.BeginUpdate();
            Bones.Items.Clear();
            foreach (var b in src)
            {
                var it = new ListViewItem(new string(' ', 3 * b.Depth) + b.Name) { Tag = b.Name };
                it.SubItems.AddRange(new[] { "", "", "", "" });
                Fill(it);
                Bones.Items.Add(it);
                if (sel.Contains(b.Name)) it.Selected = true;
            }
            Bones.EndUpdate();
            var names = new List<string> { "" };
            names.AddRange(dst.Select(b => b.Name));
            Target.Items.Clear();
            Target.Items.AddRange(names.ToArray());
            int nmap = map.Count(kv => kv.Value.Action == "map"), byName = map.Count(kv => kv.Value.Action == "map" && kv.Value.By == "name"),
                byPos = map.Count(kv => kv.Value.Action == "map" && kv.Value.By == "position");
            int undecided = src.Count(b => !map.ContainsKey(b.Name));
            Summary.Text = part != null && src.Count == 0 ? part.Label + "'s model isn't loaded (" + (part.Borrow.Model ?? "none") + ")." :
                part != null && dst.Count == 0 ? "Choose the fighter " + part.Label + " borrows from (Review: Borrow from a Smash 4 fighter...)." :
                src.Count == 0 ? "Add the source FBX files (1. Project)." : dst.Count == 0 ? "Load the base fighter (1. Project)." :
                string.Format("{0} source bones: {1} mapped ({2} by name, {3} by position, {4} yours), {5} extra, {6} dropped, {7} undecided.\n" +
                              "Base bones with no source bone keep the base's pose: {8}.",
                              src.Count, nmap, byName, byPos, nmap - byName - byPos, map.Count(kv => kv.Value.Action == "extra"),
                              map.Count(kv => kv.Value.Action == "drop"), undecided,
                              string.Join(", ", dst.Select(b => b.Name).Where(n => !map.Values.Any(e => e.Action == "map" && e.To == n)).Take(12)) +
                              (dst.Count - nmap > 12 ? " ..." : "")) +
                (part != null ? "\n(" + part.Label + "'s bones -> the fighter it borrows " + part.Borrow.Script + " from: they move it and carry that move's hitboxes.)" : "");
            loading = false;
            ShowSelected();
        }

        void Fill(ListViewItem it)
        {
            BoneEntry e;
            Map.TryGetValue((string)it.Tag, out e);
            it.SubItems[1].Text = e == null ? "(undecided)" : e.Action;
            it.SubItems[2].Text = e != null && e.Action == "map" ? e.To : "";
            it.SubItems[3].Text = e == null ? "" : e.By ?? "";
            it.SubItems[4].Text = e != null && e.Action == "map" && e.By != "user" ? e.Score.ToString("0.00", CultureInfo.InvariantCulture) : "";
            it.BackColor = e == null ? Undecided : e.Action == "extra" ? ExtraColor : e.Action == "drop" ? DropColor : SystemColors.Window;
            it.ForeColor = e != null && e.Action == "drop" ? Color.Gray : SystemColors.WindowText;
        }

        void ShowSelected()
        {
            loading = true;
            var items = Bones.SelectedItems.Cast<ListViewItem>().ToList();
            Selected.Text = items.Count == 0 ? "Select a bone (or several)." : items.Count == 1 ? (string)items[0].Tag : items.Count + " bones";
            BoneEntry e = null;
            if (items.Count > 0) Map.TryGetValue((string)items[0].Tag, out e);
            MapRadio.Checked = e != null && e.Action == "map";
            ExtraRadio.Checked = e != null && e.Action == "extra";
            DropRadio.Checked = e != null && e.Action == "drop";
            Target.SelectedItem = e != null && e.Action == "map" ? e.To : "";
            foreach (Control c in new Control[] { MapRadio, ExtraRadio, DropRadio, Target }) c.Enabled = items.Count > 0;
            loading = false;
            UpdatePreview();
        }

        /// <summary>The radio buttons / the target -> the selected bones' entries (marked as the user's).</summary>
        void Apply()
        {
            if (loading) return;
            var items = Bones.SelectedItems.Cast<ListViewItem>().ToList();
            if (items.Count == 0) return;
            string act = MapRadio.Checked ? "map" : ExtraRadio.Checked ? "extra" : DropRadio.Checked ? "drop" : null;
            if (act == null) return;
            string to = Target.SelectedItem as string;
            if (act == "map" && string.IsNullOrEmpty(to)) return;
            foreach (var it in items)
            {
                SetBone((string)it.Tag, act, to);
                Fill(it);
                if (act == "map") break;          // one source bone a base bone
            }
            main.MarkDirty();
            UpdatePreview();
        }

        /// <summary>One source bone's decision, as the user's (a bone already mapped to the same target loses it: extra).</summary>
        public void SetBone(string name, string action, string to)
        {
            var bm = Map;
            if (action == "map")
                foreach (var kv in bm.Where(kv => kv.Key != name && kv.Value.Action == "map" && kv.Value.To == to).ToList())
                {
                    bm[kv.Key] = new BoneEntry { Action = "extra", By = "user" };
                    var other = Bones.Items.Cast<ListViewItem>().FirstOrDefault(i => (string)i.Tag == kv.Key);
                    if (other != null) Fill(other);
                }
            bm[name] = new BoneEntry { Action = action, To = action == "map" ? to : null, By = "user" };
            var self = Bones.Items.Cast<ListViewItem>().FirstOrDefault(i => (string)i.Tag == name);
            if (self != null) Fill(self);
            if (Part == null) main.Project.UpdateRig();
            else main.Project.Dirty = true;
        }

        void UpdatePreview()
        {
            var p = main.Project;
            var sel = new HashSet<string>(Bones.SelectedItems.Cast<ListViewItem>().Select(i => (string)i.Tag));
            var flat = Preview.Flat;
            var map = Map;
            var part = Part;
            var bf = part == null ? null : p.Borrowed(part.Borrow.Fighter);
            var dropped = new HashSet<string>(src.Where(b => { BoneEntry e; return map.TryGetValue(b.Name, out e) && e.Action == "drop"; }).Select(b => b.Name));
            flat.LeftSkel.Title = part != null ? part.Label + " (rest)" : "source rig (rest)";
            flat.LeftSkel.Pos = src.Select(b => b.Pos).ToArray();
            flat.LeftSkel.Parent = src.Select(b => b.Parent).ToArray();
            flat.LeftSkel.Highlight = new HashSet<int>(src.Select((b, i) => i).Where(i => sel.Contains(src[i].Name)));
            flat.LeftSkel.Dim = new HashSet<int>(src.Select((b, i) => i).Where(i => dropped.Contains(src[i].Name)));
            var targets = new HashSet<string>(sel.Select(n => { BoneEntry e; return map.TryGetValue(n, out e) && e.Action == "map" ? e.To : null; }).Where(x => x != null));
            flat.RightSkel.Title = part != null ? (bf == null ? "the fighter (not chosen)" : "borrowed from: " + bf.Name) : p.Base == null ? "base (not loaded)" : "base: " + p.Base.Name;
            flat.RightSkel.Pos = dst.Select(b => b.Pos).ToArray();
            flat.RightSkel.Parent = dst.Select(b => b.Parent).ToArray();
            flat.RightSkel.Highlight = new HashSet<int>(dst.Select((b, i) => i).Where(i => targets.Contains(dst[i].Name)));
            flat.Invalidate();
            if (!Preview.Use3D) return;
            // the models at rest, the selected bones (and the parts of the mesh they move) highlighted
            RScene a, b;
            try { a = part != null ? p.PartRigScene(part, sel, dropped) : p.RigScene3D(sel, dropped); }
            catch (Exception e) { a = new RScene(); a.Notes.Add("can't show the source model: " + e.Message); }
            a.Title = (part != null ? part.Label + " (rest)" : "source (rest)") + (sel.Count == 1 ? ": " + sel.First() : "");
            var right = part != null ? bf : p.Base;
            try { b = right == null ? new RScene() : right.Scene(null, 0, targets); }
            catch (Exception e) { b = new RScene(); b.Notes.Add("can't show the base model: " + e.Message); }
            b.Title = right == null ? (part != null ? "the fighter (not chosen)" : "base (not loaded)") : (part != null ? "borrowed from: " : "base: ") + right.Name + (targets.Count == 1 ? ": " + targets.First() : "");
            Preview.SetScenes(a, b, new RScene());
        }

        public void LoadBoneMapDialog()
        {
            using (var d = new OpenFileDialog { Filter = "Bone maps (*.bonemap.json)|*.bonemap.json|JSON files (*.json)|*.json|All files|*.*", Title = "Load a bone map" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                try
                {
                    var m = BoneMap.Load(d.FileName);
                    int n = main.Project.ApplyBoneMap(m);
                    var rig = main.Project.RigScene;
                    main.MarkDirty();
                    Rebuild();
                    main.Warn(string.Format("{0} bone decisions applied from {1}.{2}", n, Path.GetFileName(d.FileName),
                        rig != null && m.RigSignature != null && m.RigSignature != rig.Signature ? "\nIt was made for another rig (signature " + m.RigSignature + "): bones matched by name." : ""));
                }
                catch (Exception e) { main.Warn("Can't load the bone map:\n" + e.Message); }
            }
        }

        public void SaveBoneMapDialog()
        {
            using (var d = new SaveFileDialog { Filter = "Bone maps (*.bonemap.json)|*.bonemap.json", Title = "Save the bone map (reusable for this rig)", FileName = "rig.bonemap.json" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                try
                {
                    main.Project.UpdateRig();
                    main.Project.BoneMap.Save(d.FileName);
                    main.Project.Mapping.BoneMapPath = Path.GetFullPath(d.FileName);
                    main.MarkDirty();
                }
                catch (Exception e) { main.Warn("Can't save the bone map:\n" + e.Message); }
            }
        }
    }
}
