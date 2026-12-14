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
        public readonly ListBox ExtraModels = new ListBox { Dock = DockStyle.Fill, IntegralHeight = false, HorizontalScrollbar = true };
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
            var setModel = new Button { Text = "Model FBX...", AutoSize = true };
            var autoModel = new Button { Text = "Own / auto model", AutoSize = true };
            addFiles.Click += (s, e) => AddFiles();
            addFolder.Click += (s, e) => AddFolder();
            setModel.Click += (s, e) => SetModelDialog();
            autoModel.Click += (s, e) =>
            {
                foreach (ListViewItem it in Sources.SelectedItems)
                {
                    var src = main.Project.Mapping.Source((string)it.Tag);
                    FbxScene sc;
                    if (src == null || !main.Project.Scenes.TryGetValue(src.Id, out sc)) continue;
                    main.Project.SetSourceModel(src.Id, sc.MeshData.Count > 0 ? null : main.Project.AutoModel(src, sc));
                }
                main.MarkDirty();
                main.RefreshAll();
            };
            remove.Click += (s, e) =>
            {
                foreach (ListViewItem it in Sources.SelectedItems) main.Project.RemoveSource((string)it.Tag);
                main.RefreshAll();
            };
            buttons.Controls.AddRange(new Control[] { addFiles, addFolder, remove, new Label { Width = 12 }, setModel, autoModel });
            foreach (var c in new[] { "Id", "File", "Model (preview)", "Format", "Bones", "Clips", "Meshes", "fps" })
                Sources.Columns.Add(c, c == "File" ? 300 : c == "Id" ? 110 : c == "Model (preview)" ? 170 : 62);
            Sources.SelectedIndexChanged += (s, e) => ShowDetails();
            var split = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Horizontal };
            split.Panel1.Controls.Add(Sources);
            split.Panel2.Controls.Add(Details);
            // the extra models (beside the details)
            var extraBox = new GroupBox { Text = "Extra models for the preview (moved by ANIM@SKELETON.fbx files next to the clip)", Dock = DockStyle.Right, Width = 380 };
            var extraButtons = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 32 };
            var addModel = new Button { Text = "Add model FBX...", AutoSize = true };
            var removeModel = new Button { Text = "Remove", AutoSize = true };
            addModel.Click += (s, e) => AddModelsDialog();
            removeModel.Click += (s, e) =>
            {
                var sel = ExtraModels.SelectedItem as ModelItem;
                if (sel == null) return;
                main.Project.RemoveModel(sel.Path);
                main.MarkDirty();
                main.RefreshAll();
            };
            extraButtons.Controls.AddRange(new Control[] { addModel, removeModel });
            extraBox.Controls.Add(ExtraModels);
            extraBox.Controls.Add(extraButtons);
            split.Panel2.Controls.Add(extraBox);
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

        public void BrowseFolder(TextBox box, bool fighter)
        {
            string title = fighter ? "The base fighter's folder (fighter/NAME)" : box == MotionBox ? "The base fighter's motion folder" : "The base fighter's game scripts folder (script/animcmd/body)";
            string start = box.Text.Trim().Length > 0 ? box.Text : FighterBox.Text;
            string f = FolderPicker.Pick(this, title, start);
            if (f == null) return;
            box.Text = f;
            if (fighter) FillFromFighter(f);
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

        public void AddFolder()
        {
            var last = main.Project.Mapping.Sources.LastOrDefault();
            string folder = FolderPicker.Pick(this, "A folder of FBX files (one clip a file, or several)", last == null ? null : Path.GetDirectoryName(last.File));
            if (folder == null) return;
            main.Project.Problems.Clear();
            var added = main.Project.AddFolder(folder);
            main.RefreshAll();
            if (main.Project.Problems.Count > 0) main.Warn("Not added:\n" + string.Join("\n", main.Project.Problems));
            else if (added.Count == 0) main.Warn("No .fbx files in " + folder);
        }

        /// <summary>The model FBX the selected sources' clips drive in the preview (a file with meshes).</summary>
        void SetModelDialog()
        {
            var ids = Sources.SelectedItems.Cast<ListViewItem>().Select(i => (string)i.Tag).ToList();
            if (ids.Count == 0) { main.Warn("Select the source(s) first."); return; }
            var s0 = main.Project.Mapping.Source(ids[0]);
            using (var d = new OpenFileDialog { Filter = "FBX files (*.fbx)|*.fbx|All files|*.*", Title = "The model FBX (with meshes) these clips move",
                                                InitialDirectory = s0 != null && s0.File != null ? Path.GetDirectoryName(s0.File) : "" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                SetModel(ids, d.FileName);
            }
        }

        public bool SetModel(System.Collections.Generic.IEnumerable<string> ids, string path)
        {
            var m = path == null ? null : main.Project.LoadModel(path);
            if (path != null && (m == null || !m.HasMeshes)) { main.Warn(Path.GetFileName(path) + " has no meshes (or can't be read): not a model."); return false; }
            foreach (var id in ids) main.Project.SetSourceModel(id, path);
            main.MarkDirty();
            main.RefreshAll();
            return true;
        }

        void AddModelsDialog()
        {
            using (var d = new OpenFileDialog { Filter = "FBX files (*.fbx)|*.fbx|All files|*.*", Multiselect = true, Title = "Add extra model FBX files (a stand, a weapon, props ...)" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                AddModels(d.FileNames);
            }
        }

        public void AddModels(string[] paths)
        {
            var bad = new System.Collections.Generic.List<string>();
            foreach (var f in paths)
            {
                try { main.Project.AddModel(f); }
                catch (Exception e) { bad.Add(e.Message); }
            }
            main.MarkDirty();
            main.RefreshAll();
            if (bad.Count > 0) main.Warn("Not added:\n" + string.Join("\n", bad));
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
                string mp = p.ModelPathFor(s);
                string model = sc == null ? "" : mp == null ? "(none: the skeleton only)" : string.Equals(mp, s.File, StringComparison.OrdinalIgnoreCase) ? "(its own meshes)" : Path.GetFileName(mp);
                var it = new ListViewItem(new[] { s.Id, s.File, model, sc == null ? "(can't read)" : sc.Kind + " " + sc.Version, sc == null ? "" : sc.Bones.Count.ToString(),
                                                  sc == null ? "" : sc.Clips.Count.ToString(), sc == null ? "" : sc.Meshes.Count.ToString(),
                                                  sc == null ? "" : sc.Fps.ToString("0.##", CultureInfo.InvariantCulture) }) { Tag = s.Id };
                if (sc == null) it.ForeColor = Color.Firebrick;
                Sources.Items.Add(it);
            }
            Sources.EndUpdate();
            ExtraModels.Items.Clear();
            foreach (var x in p.Mapping.Models) ExtraModels.Items.Add(new ModelItem { Path = x });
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
                    foreach (var m in sc.Meshes)
                    {
                        var md = sc.MeshData.FirstOrDefault(x => x.Name == m);
                        var mn = meshes.Nodes.Add(md == null ? m : string.Format("{0}: {1} points, {2} polygons ({3} triangles{4}), {5}", m, md.PointCount, md.Polygons, md.TriangleCount,
                            md.Ngons > 0 ? ", " + md.Ngons + " n-gons" : "", md.Skinned ? md.Clusters.Count + " skin clusters" : "not skinned"));
                        if (md != null) foreach (var mt in md.Materials) mn.Nodes.Add("material " + mt);
                    }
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

    class ModelItem
    {
        public string Path;
        public override string ToString() { return System.IO.Path.GetFileName(Path) + "   (" + System.IO.Path.GetDirectoryName(Path) + ")"; }
    }
}
