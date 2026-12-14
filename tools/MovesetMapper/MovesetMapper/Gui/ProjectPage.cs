using System;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;
using MovesetMapper.Fbx;

namespace MovesetMapper.Gui
{
    /// <summary>Tab 1: the base Smash 4 fighter (its folder, model.vbn, motion folder, scripts) and the source FBX files.</summary>
    public class ProjectPage : UserControl
    {
        readonly MainForm main;
        public readonly TextBox NameBox = new TextBox { Width = 220 };
        public readonly NumericUpDown YawBox = new NumericUpDown { Minimum = -180, Maximum = 180, DecimalPlaces = 1, Width = 70 };
        public readonly TextBox FighterBox = new TextBox(), ModelBox = new TextBox(), MotionBox = new TextBox(), ScriptBox = new TextBox();
        public readonly Label BaseInfo = new Label { AutoSize = true, ForeColor = Color.DimGray, Padding = new Padding(0, 4, 0, 4) };
        public readonly ListView Sources = new ListView { View = View.Details, FullRowSelect = true, HideSelection = false, Dock = DockStyle.Fill, MultiSelect = true };
        public readonly TreeView Details = new TreeView { Dock = DockStyle.Fill };
        bool loading;

        public ProjectPage(MainForm main)
        {
            this.main = main;
            Padding = new Padding(8);

            var baseBox = new GroupBox { Text = "Base Smash 4 fighter", Dock = DockStyle.Top, Height = 205 };
            var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 3, RowCount = 6 };
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 170));
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 90));
            AddRow(grid, 0, "Fighter folder (fighter/NAME):", FighterBox, "Browse...", () => BrowseFolder(FighterBox, true));
            AddRow(grid, 1, "Model (model.vbn):", ModelBox, "Browse...", () => BrowseFile(ModelBox, "model.vbn|model.vbn|VBN files (*.vbn)|*.vbn"));
            AddRow(grid, 2, "Motion folder (motion):", MotionBox, "Browse...", () => BrowseFolder(MotionBox, false));
            AddRow(grid, 3, "Scripts (optional):", ScriptBox, "Browse...", () => BrowseFolder(ScriptBox, false));
            var load = new Button { Text = "Load the base fighter", AutoSize = true };
            load.Click += (s, e) => LoadBase();
            grid.Controls.Add(load, 1, 4);
            grid.Controls.Add(BaseInfo, 1, 5);
            grid.SetColumnSpan(BaseInfo, 2);
            baseBox.Controls.Add(grid);

            var top = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 34, Padding = new Padding(0, 4, 0, 0) };
            top.Controls.Add(new Label { Text = "Port name:", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            top.Controls.Add(NameBox);
            top.Controls.Add(new Label { Text = "   Default facing turn (yaw, degrees):", AutoSize = true, Padding = new Padding(0, 6, 0, 0) });
            top.Controls.Add(YawBox);
            NameBox.TextChanged += (s, e) => { if (loading) return; main.Project.Mapping.Name = NameBox.Text; main.MarkDirty(); };
            YawBox.ValueChanged += (s, e) => { if (loading) return; main.Project.Mapping.DefaultYaw = (double)YawBox.Value; main.MarkDirty(); };

            var srcBox = new GroupBox { Text = "Source FBX files (one or more takes each; a folder adds every .fbx in it)", Dock = DockStyle.Fill };
            var buttons = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 34 };
            var addFiles = new Button { Text = "Add FBX files...", AutoSize = true };
            var addFolder = new Button { Text = "Add a folder...", AutoSize = true };
            var remove = new Button { Text = "Remove", AutoSize = true };
            addFiles.Click += (s, e) => AddFiles();
            addFolder.Click += (s, e) => AddFolder();
            remove.Click += (s, e) =>
            {
                foreach (ListViewItem it in Sources.SelectedItems) main.Project.RemoveSource((string)it.Tag);
                main.RefreshAll();
            };
            buttons.Controls.AddRange(new Control[] { addFiles, addFolder, remove });
            foreach (var c in new[] { "Id", "File", "Format", "Bones", "Clips", "Meshes", "fps" })
                Sources.Columns.Add(c, c == "File" ? 330 : c == "Id" ? 110 : 70);
            Sources.SelectedIndexChanged += (s, e) => ShowDetails();
            var split = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Horizontal };
            split.Panel1.Controls.Add(Sources);
            split.Panel2.Controls.Add(Details);
            srcBox.Controls.Add(split);
            srcBox.Controls.Add(buttons);
            split.SplitterDistance = 120;

            Controls.Add(srcBox);
            Controls.Add(top);
            Controls.Add(baseBox);
        }

        static void AddRow(TableLayoutPanel grid, int row, string label, TextBox box, string button, Action click)
        {
            grid.Controls.Add(new Label { Text = label, AutoSize = true, Anchor = AnchorStyles.Left, Padding = new Padding(0, 6, 0, 0) }, 0, row);
            box.Dock = DockStyle.Fill;
            grid.Controls.Add(box, 1, row);
            var b = new Button { Text = button, Dock = DockStyle.Fill };
            b.Click += (s, e) => click();
            grid.Controls.Add(b, 2, row);
        }

        void BrowseFolder(TextBox box, bool fighter)
        {
            using (var d = new FolderBrowserDialog { SelectedPath = Directory.Exists(box.Text) ? box.Text : "" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                box.Text = d.SelectedPath;
                if (fighter) FillFromFighter(d.SelectedPath);
            }
        }

        void BrowseFile(TextBox box, string filter)
        {
            using (var d = new OpenFileDialog { Filter = filter })
                if (d.ShowDialog(this) == DialogResult.OK) box.Text = d.FileName;
        }

        /// <summary>The model / motion / scripts boxes filled from a fighter folder's usual layout.</summary>
        public void FillFromFighter(string folder)
        {
            string model, motion, script;
            BaseFighter.Guess(folder, out model, out motion, out script);
            FighterBox.Text = folder;
            ModelBox.Text = model;
            MotionBox.Text = motion;
            ScriptBox.Text = script ?? "";
        }

        public bool LoadBase()
        {
            try
            {
                string script = ScriptBox.Text.Trim().Length == 0 ? null : ScriptBox.Text.Trim();
                if (script != null && !Directory.Exists(script)) { main.Warn("No scripts folder " + script + " (leave it empty if there is none)."); return false; }
                main.Project.SetBase(FighterBox.Text.Trim(), ModelBox.Text.Trim(), MotionBox.Text.Trim(), script);
                main.RefreshAll();
                return true;
            }
            catch (Exception e) { main.Warn("Can't load the base fighter:\n" + e.Message); return false; }
        }

        void AddFiles()
        {
            using (var d = new OpenFileDialog { Filter = "FBX files (*.fbx)|*.fbx|All files|*.*", Multiselect = true, Title = "Add source FBX files" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                AddPaths(d.FileNames);
            }
        }

        public void AddPaths(string[] paths)
        {
            var bad = new System.Collections.Generic.List<string>();
            foreach (var f in paths)
            {
                try { main.Project.AddSource(f); }
                catch (Exception e) { bad.Add(e.Message); }
            }
            main.RefreshAll();
            if (bad.Count > 0) main.Warn("Not added:\n" + string.Join("\n", bad));
        }

        void AddFolder()
        {
            using (var d = new FolderBrowserDialog { Description = "A folder of FBX files (one clip a file, or several)" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                main.Project.Problems.Clear();
                var added = main.Project.AddFolder(d.SelectedPath);
                main.RefreshAll();
                if (main.Project.Problems.Count > 0) main.Warn("Not added:\n" + string.Join("\n", main.Project.Problems));
                else if (added.Count == 0) main.Warn("No .fbx files in " + d.SelectedPath);
            }
        }

        public void LoadFromProject()
        {
            loading = true;
            var p = main.Project;
            NameBox.Text = p.Mapping.Name ?? "";
            YawBox.Value = (decimal)Math.Max(-180, Math.Min(180, p.Mapping.DefaultYaw));
            if (p.Mapping.BaseFighter != null)
            {
                FighterBox.Text = p.Mapping.BaseFighter;
                ModelBox.Text = p.Mapping.BaseModel ?? "";
                MotionBox.Text = p.Mapping.BaseMotion ?? "";
                ScriptBox.Text = p.Mapping.BaseScript ?? "";
            }
            if (p.Base != null)
            {
                var b = p.Base;
                BaseInfo.Text = string.Format("{0}: {1} bones, {2} motion slots in {3} ({4}){5}{6}", b.Name, b.Skeleton.Bones.Count, b.Slots.Count,
                    string.Join(", ", b.MotionFolders), b.Prefix, b.ScriptPath != null ? string.Format(", {0} game scripts", b.ScriptHashes.Count) : ", no scripts folder",
                    b.Notes.Count > 0 ? "\n" + string.Join("\n", b.Notes.Take(4)) : "");
            }
            else BaseInfo.Text = p.Mapping.BaseFighter == null ? "Not loaded yet." : "Not loaded (see the problems when the mapping was opened).";
            Sources.BeginUpdate();
            Sources.Items.Clear();
            foreach (var s in p.Mapping.Sources)
            {
                FbxScene sc;
                p.Scenes.TryGetValue(s.Id, out sc);
                var it = new ListViewItem(new[] { s.Id, s.File, sc == null ? "(can't read)" : sc.Kind + " " + sc.Version, sc == null ? "" : sc.Bones.Count.ToString(),
                                                  sc == null ? "" : sc.Clips.Count.ToString(), sc == null ? "" : sc.Meshes.Count.ToString(),
                                                  sc == null ? "" : sc.Fps.ToString("0.##", CultureInfo.InvariantCulture) }) { Tag = s.Id };
                if (sc == null) it.ForeColor = Color.Firebrick;
                Sources.Items.Add(it);
            }
            Sources.EndUpdate();
            if (Sources.Items.Count > 0 && Sources.SelectedItems.Count == 0) Sources.Items[0].Selected = true;
            ShowDetails();
            loading = false;
        }

        void ShowDetails()
        {
            Details.BeginUpdate();
            Details.Nodes.Clear();
            if (Sources.SelectedItems.Count > 0)
            {
                FbxScene sc;
                string id = (string)Sources.SelectedItems[0].Tag;
                if (main.Project.Scenes.TryGetValue(id, out sc))
                {
                    var root = Details.Nodes.Add(id + ": " + sc.Summary);
                    var clips = root.Nodes.Add("Clips (" + sc.Clips.Count + ")");
                    foreach (var c in sc.Clips)
                        clips.Nodes.Add(string.Format(CultureInfo.InvariantCulture, "{0}: {1} frames at {2:0.##} fps, from frame {3:0.##}, {4} curves{5}{6}", c.Name, c.Frames, c.Fps, c.StartFrame,
                            c.CurveCount, c.KeyKinds.Count > 0 ? " (" + string.Join(", ", c.KeyKinds) + " keys)" : "", c.Notes.Count > 0 ? "; " + string.Join("; ", c.Notes) : ""));
                    var meshes = root.Nodes.Add("Meshes (" + sc.Meshes.Count + ")");
                    foreach (var m in sc.Meshes) meshes.Nodes.Add(m);
                    var skel = root.Nodes.Add("Skeleton (" + sc.Bones.Count + " bones, rig signature " + sc.Signature + ")");
                    var nodes = new TreeNode[sc.Bones.Count];
                    foreach (var b in sc.Bones.OrderBy(b => b.Depth))
                    {
                        var n = new TreeNode(b.Name + (b.Type != "LimbNode" ? "  [" + b.Type + "]" : ""));
                        nodes[b.BoneIndex] = n;
                        if (b.BoneParent >= 0 && nodes[b.BoneParent] != null) nodes[b.BoneParent].Nodes.Add(n); else skel.Nodes.Add(n);
                    }
                    if (sc.Notes.Count > 0)
                    {
                        var notes = root.Nodes.Add("Notes (" + sc.Notes.Count + ")");
                        foreach (var x in sc.Notes) notes.Nodes.Add(x);
                    }
                    root.Expand();
                    clips.Expand();
                    meshes.Expand();
                    skel.Expand();
                }
            }
            Details.EndUpdate();
        }
    }
}
