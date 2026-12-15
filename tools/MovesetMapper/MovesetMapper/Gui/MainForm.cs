using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The Mapper's window. The friendly tabs (v0.5.0): Start (the four steps), Clips (the gallery), Review (each
    /// Smash 4 move's suggestion beside it) and Progress (and the export for Claude). "Advanced editing" adds the
    /// detailed tabs of 0.4: Project, Skeleton map and Moveset (trims, rates, length, scripts, hitboxes, effects).
    /// Edit undoes / redoes every change (Core/History.cs); File saves / opens the mapping file (and its bone map).</summary>
    public class MainForm : Form
    {
        public Project Project { get; private set; }
        public readonly TabControl Tabs = new TabControl { Dock = DockStyle.Fill };
        public readonly ProjectPage ProjectPage;
        public readonly SkeletonPage SkeletonPage;
        public readonly MovesetPage MovesetPage;
        public readonly StartPage StartPage;
        public readonly ClipsPage ClipsPage;
        public readonly ReviewPage ReviewPage;
        public readonly ProgressPage ProgressPage;
        public readonly ThumbCache Thumbs = new ThumbCache();
        public readonly History History;
        public readonly ToolStripMenuItem UndoButton = new ToolStripMenuItem("\u21B6 Undo") { ToolTipText = "Undo the last change (Ctrl+Z)" };
        public readonly ToolStripMenuItem RedoButton = new ToolStripMenuItem("\u21B7 Redo") { ToolTipText = "Redo (Ctrl+Y)" };
        public readonly ToolStripMenuItem AdvancedButton = new ToolStripMenuItem("\u2610 Advanced editing") { CheckOnClick = true, Font = Ui.Bold, Alignment = ToolStripItemAlignment.Right,
            ToolTipText = "Show the detailed tabs: the project's files, the skeleton map and every move's trims, speed, length, scripts, hitboxes and effects" };
        /// <summary>(v0.5.0) The move set being edited (a stance's own moves: Stand off / Stand on); shown when the mapping
        /// has more than one.</summary>
        public readonly ToolStripComboBox SetBox = new ToolStripComboBox { DropDownStyle = ComboBoxStyle.DropDownList, AutoSize = false, Width = 170,
            ToolTipText = "The move set you are mapping: a fighter with stances (e.g. a Stand on and off) maps every move once a set. Edit > Add a move set... adds one." };
        readonly ToolStripLabel setLabel = new ToolStripLabel("Moves for:") { Font = Ui.Bold };
        readonly ToolStripMenuItem renameSetItem, removeSetItem;
        bool fillingSets;
        readonly ToolStripMenuItem undoItem, redoItem, advancedItem;
        readonly ToolStripStatusLabel status = new ToolStripStatusLabel { Spring = true, TextAlign = ContentAlignment.MiddleLeft };
        readonly TabPage[] friendlyTabs, advancedTabs;
        readonly Timer clock = new Timer { Interval = 40 };
        readonly System.Diagnostics.Stopwatch since = System.Diagnostics.Stopwatch.StartNew();

        public const string AppVersion = "0.5.2";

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
            file.DropDownItems.Insert(4, new ToolStripMenuItem("&Export mapping for Claude...", null, (s, e) => { ShowPage(ProgressPage); ProgressPage.Export.PerformClick(); }));
            var edit = new ToolStripMenuItem("&Edit");
            undoItem = new ToolStripMenuItem("&Undo", null, (s, e) => Undo()) { ShortcutKeys = Keys.Control | Keys.Z };
            redoItem = new ToolStripMenuItem("&Redo", null, (s, e) => Redo()) { ShortcutKeys = Keys.Control | Keys.Y };
            edit.DropDownItems.Add(undoItem);
            edit.DropDownItems.Add(redoItem);
            edit.DropDownItems.Add(new ToolStripSeparator());
            edit.DropDownItems.Add(new ToolStripMenuItem("&Add a move set (a stance)...", null, (s, e) => AddSetDialog())
                { ToolTipText = "A second full set of moves for a stance (e.g. Stand on): every Smash 4 move is mapped again for it" });
            renameSetItem = new ToolStripMenuItem("Re&name this move set...", null, (s, e) => RenameSetDialog());
            removeSetItem = new ToolStripMenuItem("Re&move this move set", null, (s, e) => RemoveSetDialog());
            edit.DropDownItems.Add(renameSetItem);
            edit.DropDownItems.Add(removeSetItem);
            var view = new ToolStripMenuItem("&View");
            advancedItem = new ToolStripMenuItem("&Advanced editing", null, (s, e) => Advanced = !Advanced);
            view.DropDownItems.Add(advancedItem);
            var tools = new ToolStripMenuItem("&Tools");
            tools.DropDownItems.Add(new ToolStripMenuItem("Suggest &moves (auto-map)", null, (s, e) => RunAutoMap(false)));
            tools.DropDownItems.Add(new ToolStripMenuItem("&Suggest the bone map (keep my choices)", null, (s, e) => { Project.SuggestBones(true); Changed("Suggest the bone map"); RefreshAll(); }));
            tools.DropDownItems.Add(new ToolStripMenuItem("&Check the mapping", null, (s, e) => ShowCheck()));
            var help = new ToolStripMenuItem("&Help");
            help.DropDownItems.Add(new ToolStripMenuItem("&About", null, (s, e) => MessageBox.Show(this,
                "Moveset Mapper v" + AppVersion + "\n\nDescribe a fighter port from any game: which of your clips goes in which Smash 4 " +
                "move, and which frames of it. Start: choose your clips and the Smash 4 fighter, and let it suggest the moves; Clips: " +
                "every clip playing; Review: each suggestion beside the Smash 4 move; Progress: export the mapping for Claude. " +
                "Advanced editing keeps every detail (trims, speed, length, scripts, hitboxes, effects).\n\n" +
                "Built on Sm4shCommand and SALT (Sammi Husky; see LICENSE.txt / COPYING.txt).", "About", MessageBoxButtons.OK, MessageBoxIcon.Information)));
            menu.Items.AddRange(new ToolStripItem[] { file, edit, view, tools, help });
            MainMenuStrip = menu;
            History = new History(() => Project.Snapshot(), snap => Project.Restore(snap)) { Coalesce = TimeSpan.FromMilliseconds(600) };

            // the buttons on the menu's row (no extra bar: the pages keep their height)
            UndoButton.Click += (s, e) => Undo();
            RedoButton.Click += (s, e) => Redo();
            AdvancedButton.CheckedChanged += (s, e) => Advanced = AdvancedButton.Checked;
            var exportButton = new ToolStripMenuItem("Export for Claude...", null, (s, e) => { ShowPage(ProgressPage); ProgressPage.Export.PerformClick(); })
                               { ToolTipText = "Save the mapping, its bone map and a short summary to give Claude" };
            menu.Items.Add(new ToolStripSeparator());
            menu.Items.AddRange(new ToolStripItem[] { UndoButton, RedoButton, new ToolStripMenuItem("Save", null, (s, e) => Save(false)) { ToolTipText = "Save the mapping (Ctrl+S)" }, exportButton, setLabel, SetBox, AdvancedButton });
            SetBox.SelectedIndexChanged += (s, e) =>
            {
                if (fillingSets || SetBox.SelectedIndex < 0 || SetBox.SelectedIndex >= Project.Mapping.Sets.Count) return;
                SelectSet(Project.Mapping.Sets[SetBox.SelectedIndex].Id);
            };
            menu.ShowItemToolTips = true;

            ProjectPage = new ProjectPage(this) { Dock = DockStyle.Fill };
            SkeletonPage = new SkeletonPage(this) { Dock = DockStyle.Fill };
            MovesetPage = new MovesetPage(this) { Dock = DockStyle.Fill };
            StartPage = new StartPage(this) { Dock = DockStyle.Fill };
            ClipsPage = new ClipsPage(this) { Dock = DockStyle.Fill };
            ReviewPage = new ReviewPage(this) { Dock = DockStyle.Fill };
            ProgressPage = new ProgressPage(this) { Dock = DockStyle.Fill };
            // (the tabs' big font is for their names only: each page keeps the usual font)
            Func<Control, string, TabPage> tab = (c, t) => { var tp = new TabPage(t) { Font = Control.DefaultFont }; tp.Controls.Add(c); return tp; };
            friendlyTabs = new[] { tab(StartPage, "Start"), tab(ClipsPage, "Clips"), tab(ReviewPage, "Review"), tab(ProgressPage, "Progress") };
            advancedTabs = new[] { tab(ProjectPage, "Project (advanced)"), tab(SkeletonPage, "Skeleton map (advanced)"), tab(MovesetPage, "Moveset (advanced)") };
            Tabs.TabPages.AddRange(friendlyTabs);
            Tabs.Font = Ui.Bold;
            Tabs.Padding = new Point(14, 4);
            Tabs.SelectedIndexChanged += (s, e) => RefreshPage();
            var strip = new StatusStrip();
            strip.Items.Add(status);
            Controls.Add(Tabs);
            Controls.Add(strip);
            Controls.Add(menu);
            clock.Tick += (s, e) => Animate();
            clock.Start();
            FormClosed += (s, e) => clock.Stop();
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
            Thumbs.Clear();
            History.Reset();
            RefreshAll();
            ShowPage(StartPage);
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
                Thumbs.Clear();
                History.Reset();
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

        public void ShowCheck()
        {
            var p = Project.Check();
            var c = Project.Counts();
            string head = string.Format("{0} slots from the source, {1} keep the base's animation, {2} undecided (of {3}).", c[0], c[1], c[2], c[3]);
            if (Program.Headless) { Console.WriteLine("(dialog) " + head); return; }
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
            History.Note();
            UpdateTitle();
        }

        void UpdateTitle()
        {
            Text = "Moveset Mapper v" + AppVersion + " - " + (Project.MappingPath == null ? "(new mapping)" : Path.GetFileName(Project.MappingPath)) + (Project.Dirty ? " *" : "");
            var c = Project.Counts();
            UndoButton.Enabled = undoItem.Enabled = History.UndoCount > 0 || Project.Dirty;
            RedoButton.Enabled = redoItem.Enabled = History.RedoCount > 0;
            UndoButton.ToolTipText = History.UndoLabel != null ? "Undo: " + History.UndoLabel + " (Ctrl+Z)" : "Undo the last change (Ctrl+Z)";
            RedoButton.ToolTipText = History.RedoLabel != null ? "Redo: " + History.RedoLabel + " (Ctrl+Y)" : "Redo (Ctrl+Y)";
            SetStatus(Project.Base == null ? "Start here: choose your clips and the Smash 4 fighter (Start tab)." :
                (Project.Mapping.Sets.Count > 1 ? Project.Mapping.Active.Shown + " - " : "") +
                string.Format("{0}: {1} moves - {2} from your clips, {3} keep the Smash 4 move, {4}{5} left. {6} clip file(s), {7} bones mapped.",
                              Project.Base.Name, c[3], c[0], c[1], SameCount(), c[2], Project.Mapping.Sources.Count, Project.BoneMap.Bones.Count(b => b.Value.Action == "map")));
        }

        /// <summary>(v0.5.2) "60 the same as Stand off, " for the counts ("" when no move is another set's).</summary>
        string SameCount()
        {
            int n = Project.Inherited();
            return n == 0 ? "" : n + " the same as another set, ";
        }

        public void SetStatus(string text) { status.Text = text; }

        public void RefreshAll()
        {
            UpdateSets();
            ProjectPage.LoadFromProject();
            SkeletonPage.Rebuild();
            MovesetPage.Rebuild();
            StartPage.Refresh2();
            ClipsPage.Rebuild();
            ReviewPage.Rebuild();
            ProgressPage.Rebuild();
            UpdateTitle();
        }

        /// <summary>The page on the selected tab.</summary>
        public Control CurrentPage { get { return Tabs.SelectedTab == null || Tabs.SelectedTab.Controls.Count == 0 ? null : Tabs.SelectedTab.Controls[0]; } }

        void RefreshPage()
        {
            var c = CurrentPage;
            if (c != ClipsPage) Thumbs.Drop(ClipsPage.Gallery);
            if (c != ReviewPage) Thumbs.Drop(ReviewPage.List);
            if (c == ProjectPage) ProjectPage.LoadFromProject();
            if (c == SkeletonPage) SkeletonPage.Rebuild();
            if (c == MovesetPage) MovesetPage.Rebuild();
            if (c == StartPage) StartPage.Refresh2();
            if (c == ClipsPage) ClipsPage.Rebuild();
            if (c == ReviewPage) ReviewPage.Rebuild();
            if (c == ProgressPage) ProgressPage.Rebuild();
            UpdateTitle();
        }

        // ------------------------------------------------------------ v0.5.0: move sets (stances)
        /// <summary>The set box: one item a set, the one edited selected; shown only with more than one set.</summary>
        public void UpdateSets()
        {
            var m = Project.Mapping;
            fillingSets = true;
            try
            {
                SetBox.Items.Clear();
                foreach (var ms in m.Sets) SetBox.Items.Add(ms.Shown);
                SetBox.SelectedIndex = m.ActiveIndex;
            }
            finally { fillingSets = false; }
            SetBox.Visible = setLabel.Visible = m.Sets.Count > 1;
            renameSetItem.Enabled = m.Sets.Count > 1;
            removeSetItem.Enabled = m.ActiveIndex > 0;
        }

        /// <summary>Edits another move set: every page shows its moves, review and progress.</summary>
        public bool SelectSet(string id)
        {
            if (Project.Mapping.Active.Id == id) return true;
            if (!Project.Mapping.Select(id)) return false;
            if (ClipsPage.PickFor != null) ClipsPage.EndPick(false);
            RefreshAll();
            SetStatus("Now mapping the moves of \"" + Project.Mapping.Active.Shown + "\". " + StatusCounts());
            return true;
        }

        string StatusCounts()
        {
            var c = Project.Counts();
            return string.Format("{0} from your clips, {1} keep the Smash 4 move, {2}{3} left.", c[0], c[1], SameCount(), c[2]);
        }

        /// <summary>Adds a move set and edits it (the first time, the main set is named too when it has no name).</summary>
        public MoveSet AddSet(string label, string mainLabel = null)
        {
            var m = Project.Mapping;
            if (m.Sets.Count == 1 && m.Sets[0].Label.Length == 0 && !string.IsNullOrEmpty(mainLabel)) m.Sets[0].Label = mainLabel;
            var ms = m.AddSet(label);
            Changed("Add the move set " + ms.Shown);
            m.Select(ms.Id);
            RefreshAll();
            return ms;
        }

        public void RenameSet(string label)
        {
            Project.Mapping.Active.Label = label ?? "";
            Changed("Rename the move set");
            RefreshAll();
        }

        public void RemoveSet()
        {
            var m = Project.Mapping;
            if (m.ActiveIndex <= 0) return;
            string name = m.Active.Shown;
            m.RemoveSet(m.Active.Id);
            m.Select(MoveSet.MainId);
            Changed("Remove the move set " + name);
            RefreshAll();
        }

        void AddSetDialog()
        {
            var m = Project.Mapping;
            string label = AskText("Add a move set", "A move set maps every Smash 4 move again, for a stance with its own moves (e.g. \"Stand on\").\nIts name:", "");
            if (string.IsNullOrWhiteSpace(label)) return;
            string main = null;
            if (m.Sets.Count == 1 && m.Sets[0].Label.Length == 0)
                main = AskText("Add a move set", "And the moves you have mapped so far: their set's name (e.g. \"Stand off\"):", "Main");
            AddSet(label.Trim(), main == null ? null : main.Trim());
        }

        void RenameSetDialog()
        {
            string label = AskText("Rename the move set", "The name of this move set:", Project.Mapping.Active.Label);
            if (label != null) RenameSet(label.Trim());
        }

        void RemoveSetDialog()
        {
            var m = Project.Mapping;
            if (m.ActiveIndex <= 0) return;
            if (!Program.Headless && MessageBox.Show(this, "Remove the move set \"" + m.Active.Shown + "\" and every move mapped in it? (Ctrl+Z brings it back.)", "Moveset Mapper",
                                                     MessageBoxButtons.YesNo, MessageBoxIcon.Warning) != DialogResult.Yes) return;
            RemoveSet();
        }

        /// <summary>A one-line text question; null when cancelled.</summary>
        string AskText(string title, string prompt, string value)
        {
            if (Program.Headless) return value;
            using (var d = new Form { Text = title, FormBorderStyle = FormBorderStyle.FixedDialog, StartPosition = FormStartPosition.CenterParent,
                                      MinimizeBox = false, MaximizeBox = false, ClientSize = new Size(460, 150), Font = Ui.Text })
            {
                var l = new Label { Text = prompt, Location = new Point(12, 10), Size = new Size(436, 54) };
                var t = new TextBox { Text = value ?? "", Location = new Point(12, 68), Width = 436 };
                var ok = new Button { Text = "OK", DialogResult = DialogResult.OK, Location = new Point(272, 106), Size = new Size(84, 32) };
                var no = new Button { Text = "Cancel", DialogResult = DialogResult.Cancel, Location = new Point(364, 106), Size = new Size(84, 32) };
                d.Controls.AddRange(new Control[] { l, t, ok, no });
                d.AcceptButton = ok; d.CancelButton = no;
                return d.ShowDialog(this) == DialogResult.OK ? t.Text : null;
            }
        }

        // ------------------------------------------------------------ v0.5.0: the friendly pages
        /// <summary>The detailed tabs (Project, Skeleton map, Moveset) are shown.</summary>
        public bool Advanced
        {
            get { return Tabs.TabPages.Contains(advancedTabs[0]); }
            set
            {
                if (value == Advanced) { AdvancedButton.Checked = advancedItem.Checked = value; AdvancedButton.Text = (value ? "\u2611" : "\u2610") + " Advanced editing"; return; }
                if (value) Tabs.TabPages.AddRange(advancedTabs);
                else foreach (var t in advancedTabs) Tabs.TabPages.Remove(t);
                AdvancedButton.Checked = advancedItem.Checked = value;
                AdvancedButton.Text = (value ? "\u2611" : "\u2610") + " Advanced editing";
            }
        }

        /// <summary>Shows a page (an advanced one turns Advanced editing on).</summary>
        public void ShowPage(Control page)
        {
            var tp = friendlyTabs.Concat(advancedTabs).First(t => t.Controls.Contains(page));
            if (advancedTabs.Contains(tp)) Advanced = true;
            if (Tabs.SelectedTab == tp) RefreshPage(); else Tabs.SelectedTab = tp;
        }

        /// <summary>A change from a friendly page: noted for undo (label: its own step; null: joined with the last if
        /// quick), and the page shown is refreshed (the others when they are shown).</summary>
        public void Changed(string label)
        {
            Project.Dirty = true;
            History.Note(label);
            var c = CurrentPage;
            if (c == StartPage) StartPage.Refresh2();
            else if (c == ClipsPage) ClipsPage.Rebuild();
            else if (c == ReviewPage) ReviewPage.Rebuild();
            else if (c == ProgressPage) ProgressPage.Rebuild();
            else RefreshPage();
            UpdateTitle();
        }

        public bool Undo()
        {
            if (!History.Undo()) { SetStatus("Nothing to undo."); return false; }
            string what = History.RedoLabel;
            RefreshAll();
            SetStatus("Undone: " + what + ".");
            return true;
        }

        public bool Redo()
        {
            if (!History.Redo()) { SetStatus("Nothing to redo."); return false; }
            string what = History.UndoLabel;
            RefreshAll();
            SetStatus("Redone: " + what + ".");
            return true;
        }

        /// <summary>(tests, pictures) Stops the views playing by themselves (the frame shown stays).</summary>
        public bool Frozen;

        void Animate()
        {
            double t = since.Elapsed.TotalSeconds;
            var c = CurrentPage;
            if (Frozen) { }
            else if (c == ClipsPage) ClipsPage.Tick(t);
            else if (c == ReviewPage) ReviewPage.Tick(t);
            Thumbs.Pump(22);
        }

        // the clips' facts and the rules, read again when the clips change
        string factsKey;
        List<ClipFacts> facts = new List<ClipFacts>();
        MapRules rules;

        string SourcesKey() { return string.Join("\n", Project.Mapping.Sources.Select(s => s.Id + "|" + s.File + "|" + s.Model)); }

        void ReadFacts()
        {
            string k = SourcesKey();
            if (k == factsKey) return;
            factsKey = k;
            try { rules = AutoMap.RulesFor(Project); } catch (Exception) { rules = null; }
            facts = AutoMap.Facts(Project, rules ?? new MapRules());
        }

        /// <summary>The rules file that fits the clips' names (null: none does).</summary>
        public MapRules Rules { get { ReadFacts(); return rules; } }

        /// <summary>What the auto-map knows of every clip (kind, frames, first hit ...), for the gallery.</summary>
        public List<ClipFacts> ClipFactsList() { ReadFacts(); return facts; }

        /// <summary>The auto-map: suggests a clip (or "keep") for every move not decided yet (all: the skipped and
        /// suggested ones again too); one undo step.</summary>
        public int RunAutoMap(bool again)
        {
            if (Project.Base == null || Project.Mapping.Sources.Count == 0) { Warn("Choose your clips and the Smash 4 fighter first (Start tab)."); return 0; }
            var r = Rules;
            if (r == null)
            {
                Warn("None of the rules files (the rules folder next to the Mapper) knows these clip names, so no moves can be suggested.\n\n" +
                     "Map the moves by hand in the Clips tab, or write a rules file for this game (docs/moveset-mapper.md, \"Auto-mapping rules\").");
                return 0;
            }
            Cursor = Cursors.WaitCursor;
            int n;
            try
            {
                // every set the rules make (a stance's own moves), main first; the set shown stays the same
                int before = Project.Mapping.Sets.Count;
                n = AutoMap.SuggestAll(Project, r, ClipFactsList());
                if (Project.Mapping.Sets.Count != before) UpdateSets();
            }
            finally { Cursor = Cursors.Default; }
            Changed("Suggest moves");
            int src = Project.AllSlots().Count(s => { var e = Project.Mapping.Slot(s.Folder, s.Key); return e != null && e.Use == null && e.Auto != null && e.Auto.Use == "source"; });
            SetStatus(n + " moves suggested (" + src + " with one of your clips). Check them on the Review tab. (Ctrl+Z undoes it.)");
            if (!again) ShowPage(ReviewPage);
            return n;
        }

        /// <summary>The gallery in pick mode for one move; `after` runs when a clip is chosen or it is cancelled.</summary>
        public void PickClipFor(SlotInfo s, Action after)
        {
            ShowPage(ClipsPage);
            ClipsPage.StartPick(s, after);
        }

        /// <summary>(v0.5.1) The skeleton map for a slot part's borrowed move (its model's bones -> that fighter's).</summary>
        public void ShowBoneMapFor(SlotPart pt)
        {
            ShowPage(SkeletonPage);
            SkeletonPage.ShowFor(pt);
        }

        /// <summary>A move in the detailed Moveset tab (Advanced editing on).</summary>
        public void EditInDetail(SlotInfo s)
        {
            ShowPage(MovesetPage);
            MovesetPage.SelectSlot(s.Folder, s.Key);
        }

        /// <summary>For each clip ("source|clip"), the moves that use it.</summary>
        public Dictionary<string, string> UsedBy()
        {
            var d = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var s in Project.AllSlots())
            {
                var e = Project.Mapping.Slot(s.Folder, s.Key);
                if (e == null || e.Use != "source") continue;
                foreach (var pc in e.Pieces)
                {
                    string k = pc.Source + "|" + pc.Clip, v;
                    d[k] = d.TryGetValue(k, out v) ? (v.Contains(MoveName(s)) ? v : v + ", " + MoveName(s)) : MoveName(s);
                }
            }
            return d;
        }

        /// <summary>The moves in the friendly pages' order: by group (attacks first, as SlotGroups.All), then as listed.</summary>
        public static List<SlotInfo> FriendlyOrder(IEnumerable<SlotInfo> slots)
        {
            var order = SlotGroups.All.Select(g => g[0]).ToList();
            return slots.Select((s, i) => new { s, i }).OrderBy(x => order.IndexOf(x.s.Group) < 0 ? 99 : order.IndexOf(x.s.Group)).ThenBy(x => x.i).Select(x => x.s).ToList();
        }

        /// <summary>A move in plain words ("forward smash"), else its script name.</summary>
        public static string MoveName(SlotInfo s)
        {
            string f = s.Friendly;
            string n = f.Length > 0 ? f : s.Script;
            if (s.Folder != "body") n += " (" + s.Folder + ")";
            return n;
        }

        /// <summary>How a clip is called in the lists: its name without the character code.</summary>
        public static string ClipLabel(Project p, string source, string clip)
        {
            var src = p.Mapping.Source(source);
            string raw = src != null && src.Clips.Count <= 1 && src.File != null ? Path.GetFileNameWithoutExtension(src.File) : clip;
            return raw;
        }

        /// <summary>A slot's clips as text ("" when it has none).</summary>
        public static string ClipText(Project p, SlotEntry e)
        {
            if (e == null || e.Use == null) return "";
            if (e.Use == "base") return "Smash 4 move kept";
            if (e.Use == "inherit") return "same as " + p.Mapping.InheritLabel(e.Inherit);
            return string.Join(" + ", e.Pieces.Select(x =>
            {
                var c = p.Clip(x.Source, x.Clip);
                bool whole = c != null && x.First == 0 && x.Last == c.Frames - 1;
                return ClipLabel(p, x.Source, x.Clip) + (whole ? "" : " " + x.First + "-" + x.Last);
            }));
        }
    }
}
