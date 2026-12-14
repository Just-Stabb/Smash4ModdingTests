using System;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The Mapper's window: the project (base fighter and source FBX files), the skeleton map and the slot
    /// list, on three tabs; File saves / opens the mapping file (and its bone map).</summary>
    public class MainForm : Form
    {
        public Project Project { get; private set; }
        public readonly TabControl Tabs = new TabControl { Dock = DockStyle.Fill };
        public readonly ProjectPage ProjectPage;
        public readonly SkeletonPage SkeletonPage;
        public readonly MovesetPage MovesetPage;
        readonly ToolStripStatusLabel status = new ToolStripStatusLabel { Spring = true, TextAlign = ContentAlignment.MiddleLeft };

        public const string AppVersion = "0.3.1";

        public MainForm()
        {
            Project = new Project();
            Text = "Moveset Mapper";
            ClientSize = new Size(1280, 800);
            MinimumSize = new Size(900, 600);
            StartPosition = FormStartPosition.CenterScreen;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }

            var menu = new MenuStrip();
            var file = new ToolStripMenuItem("&File");
            file.DropDownItems.Add(new ToolStripMenuItem("&New", null, (s, e) => NewProject()) { ShortcutKeys = Keys.Control | Keys.N });
            file.DropDownItems.Add(new ToolStripMenuItem("&Open mapping...", null, (s, e) => OpenDialog()) { ShortcutKeys = Keys.Control | Keys.O });
            file.DropDownItems.Add(new ToolStripMenuItem("&Save", null, (s, e) => Save(false)) { ShortcutKeys = Keys.Control | Keys.S });
            file.DropDownItems.Add(new ToolStripMenuItem("Save &as...", null, (s, e) => Save(true)));
            file.DropDownItems.Add(new ToolStripSeparator());
            file.DropDownItems.Add(new ToolStripMenuItem("Load a &bone map...", null, (s, e) => SkeletonPage.LoadBoneMapDialog()));
            file.DropDownItems.Add(new ToolStripMenuItem("Save the bone map as...", null, (s, e) => SkeletonPage.SaveBoneMapDialog()));
            file.DropDownItems.Add(new ToolStripSeparator());
            file.DropDownItems.Add(new ToolStripMenuItem("E&xit", null, (s, e) => Close()));
            var tools = new ToolStripMenuItem("&Tools");
            tools.DropDownItems.Add(new ToolStripMenuItem("&Suggest the bone map (keep my choices)", null, (s, e) => { Project.SuggestBones(true); RefreshAll(); }));
            tools.DropDownItems.Add(new ToolStripMenuItem("&Check the mapping", null, (s, e) => ShowCheck()));
            var help = new ToolStripMenuItem("&Help");
            help.DropDownItems.Add(new ToolStripMenuItem("&About", null, (s, e) => MessageBox.Show(this,
                "Moveset Mapper v" + AppVersion + "\n\nDescribe a fighter port from any game: which source animation goes in which Smash 4 " +
                "motion slot, and which frames of it. Saves a mapping file (and a bone map) to build the port from.\n\n" +
                "Built on Sm4shCommand and SALT (Sammi Husky; see LICENSE.txt / COPYING.txt).", "About", MessageBoxButtons.OK, MessageBoxIcon.Information)));
            menu.Items.AddRange(new ToolStripItem[] { file, tools, help });
            MainMenuStrip = menu;

            ProjectPage = new ProjectPage(this) { Dock = DockStyle.Fill };
            SkeletonPage = new SkeletonPage(this) { Dock = DockStyle.Fill };
            MovesetPage = new MovesetPage(this) { Dock = DockStyle.Fill };
            foreach (var p in new Control[] { ProjectPage, SkeletonPage, MovesetPage })
            {
                var tp = new TabPage(p == ProjectPage ? "1. Project" : p == SkeletonPage ? "2. Skeleton map" : "3. Moveset");
                tp.Controls.Add(p);
                Tabs.TabPages.Add(tp);
            }
            Tabs.SelectedIndexChanged += (s, e) => RefreshPage();
            var strip = new StatusStrip();
            strip.Items.Add(status);
            Controls.Add(Tabs);
            Controls.Add(strip);
            Controls.Add(menu);
            FormClosing += (s, e) =>
            {
                if (Project.Dirty && !AskDiscard()) e.Cancel = true;
            };
            RefreshAll();
        }

        bool AskDiscard()
        {
            return MessageBox.Show(this, "The mapping has unsaved changes. Discard them?", "Moveset Mapper",
                                   MessageBoxButtons.YesNo, MessageBoxIcon.Warning) == DialogResult.Yes;
        }

        public void NewProject()
        {
            if (Project.Dirty && !AskDiscard()) return;
            Project = new Project();
            RefreshAll();
        }

        void OpenDialog()
        {
            if (Project.Dirty && !AskDiscard()) return;
            using (var d = new OpenFileDialog { Filter = "Mapping files (*.json)|*.json|All files|*.*", Title = "Open a mapping file" })
                if (d.ShowDialog(this) == DialogResult.OK) OpenMapping(d.FileName);
        }

        public void OpenMapping(string path)
        {
            try
            {
                Project = Project.Open(path);
                RefreshAll();
                if (Project.Problems.Count > 0)
                    Warn("Opened with problems:\n\n" + string.Join("\n", Project.Problems.Take(20)));
            }
            catch (Exception e) { Warn("Can't open " + Path.GetFileName(path) + ":\n" + e.Message); }
        }

        public bool Save(bool ask)
        {
            string path = Project.MappingPath;
            if (ask || path == null)
            {
                using (var d = new SaveFileDialog { Filter = "Mapping files (*.json)|*.json", Title = "Save the mapping file",
                                                    FileName = (string.IsNullOrEmpty(Project.Mapping.Name) ? "port" : Project.Mapping.Name) + ".mapping.json" })
                {
                    if (d.ShowDialog(this) != DialogResult.OK) return false;
                    path = d.FileName;
                }
            }
            return SaveTo(path);
        }

        public bool SaveTo(string path)
        {
            try
            {
                Project.Save(path);
                RefreshAll();
                SetStatus("Saved " + path + " and " + Path.GetFileName(Project.Mapping.BoneMapPath));
                return true;
            }
            catch (Exception e) { Warn("Can't save:\n" + e.Message); return false; }
        }

        void ShowCheck()
        {
            var p = Project.Check();
            var c = Project.Counts();
            string head = string.Format("{0} slots from the source, {1} keep the base's animation, {2} undecided (of {3}).", c[0], c[1], c[2], c[3]);
            MessageBox.Show(this, head + "\n\n" + (p.Count == 0 ? "No problems found. (tools/moveset_mapper.py checks the saved file fully.)" :
                string.Join("\n", p.Take(30))), "Check", MessageBoxButtons.OK, p.Count == 0 ? MessageBoxIcon.Information : MessageBoxIcon.Warning);
        }

        public void Warn(string text)
        {
            if (Program.Headless) { Console.WriteLine("(dialog) " + text); return; }
            MessageBox.Show(this, text, "Moveset Mapper", MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }

        public void MarkDirty()
        {
            Project.Dirty = true;
            UpdateTitle();
        }

        void UpdateTitle()
        {
            Text = "Moveset Mapper v" + AppVersion + " - " + (Project.MappingPath == null ? "(new mapping)" : Path.GetFileName(Project.MappingPath)) + (Project.Dirty ? " *" : "");
            var c = Project.Counts();
            SetStatus(Project.Base == null ? "Choose the base fighter and the source FBX files (1. Project)." :
                string.Format("{0}: {1} slots - {2} from the source, {3} keep the base, {4} undecided. {5} source file(s), {6} bones mapped.",
                              Project.Base.Name, c[3], c[0], c[1], c[2], Project.Mapping.Sources.Count, Project.BoneMap.Bones.Count(b => b.Value.Action == "map")));
        }

        public void SetStatus(string text) { status.Text = text; }

        public void RefreshAll()
        {
            ProjectPage.LoadFromProject();
            SkeletonPage.Rebuild();
            MovesetPage.Rebuild();
            UpdateTitle();
        }

        void RefreshPage()
        {
            if (Tabs.SelectedIndex == 1) SkeletonPage.Rebuild();
            if (Tabs.SelectedIndex == 2) MovesetPage.Rebuild();
            UpdateTitle();
        }
    }
}
