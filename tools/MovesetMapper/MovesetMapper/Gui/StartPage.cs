using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The "Start" tab (v0.5.0): four steps, one at a time. 1 your clips (a folder of converted FBX files),
    /// 2 the Smash 4 fighter to build on, 3 a look at the suggested skeleton match, 4 "Suggest moves for me" (the
    /// auto-map), then on to Review.</summary>
    public class StartPage : UserControl
    {
        readonly MainForm main;
        public static readonly string[] StepNames = { "Your clips", "Smash 4 fighter", "Skeleton", "Suggest moves" };
        public readonly Button[] StepButtons = new Button[4];
        public readonly Panel[] Steps = new Panel[4];
        public readonly Button Back = Ui.BigButton("< Back"), Next = Ui.BigButton("Next >", Ui.Accent);
        public int Step { get; private set; }

        // 1
        public readonly Button ChooseClips = Ui.BigButton("Choose your clips folder...", Ui.Accent, "The folder with your converted clips (FBX files). A folder with an \"anims\" folder in it works too.");
        public readonly LinkLabel AddFiles = new LinkLabel { Text = "or add single FBX files", AutoSize = true, Font = Ui.Text, Margin = new Padding(8, 16, 4, 4) };
        public readonly Label ClipsResult = new Label { AutoSize = true, Font = Ui.Big, MaximumSize = new Size(760, 0), Margin = new Padding(4, 12, 4, 4) };
        public readonly ProgressBar Loading = new ProgressBar { Width = 520, Height = 22, Visible = false, Margin = new Padding(4, 8, 4, 4) };
        public readonly PictureBox YourModel = new PictureBox { Width = 220, Height = 220, BackColor = Color.White, BorderStyle = BorderStyle.FixedSingle };
        // 2
        public readonly Button ChooseBase = Ui.BigButton("Choose the Smash 4 fighter's folder...", Ui.Accent, "A fighter folder (fighter/NAME): its model, motion and (if any) script folders are found in it");
        public readonly Label BaseResult = new Label { AutoSize = true, Font = Ui.Big, MaximumSize = new Size(760, 0), Margin = new Padding(4, 12, 4, 4) };
        public readonly PictureBox BaseModel = new PictureBox { Width = 220, Height = 220, BackColor = Color.White, BorderStyle = BorderStyle.FixedSingle };
        public readonly PictureBox YourModel2 = new PictureBox { Width = 220, Height = 220, BackColor = Color.White, BorderStyle = BorderStyle.FixedSingle };
        // 3
        public readonly ListView Bones = new ListView { View = View.Details, FullRowSelect = true, Width = 640, Height = 330, Font = Ui.Text, HeaderStyle = ColumnHeaderStyle.Nonclickable };
        public readonly Label BonesResult = new Label { AutoSize = true, Font = Ui.Big, MaximumSize = new Size(760, 0), Margin = new Padding(4, 8, 4, 4) };
        public readonly Button MatchAgain = Ui.BigButton("Match again", null, "Match the bones again by name and position (bones you set by hand stay)");
        public readonly Button FixBones = Ui.BigButton("Fix by hand (Advanced)...", null, "Opens the skeleton map: every bone, and a 3D view to check them");
        // 4
        public readonly Button Suggest = Ui.BigButton("Suggest moves for me", Ui.Good, "Reads your clips' names and hit data and suggests a clip for every Smash 4 move");
        public readonly Label SuggestResult = new Label { AutoSize = true, Font = Ui.Big, MaximumSize = new Size(760, 0), Margin = new Padding(4, 12, 4, 4) };
        public readonly Button ToReview = Ui.BigButton("Review the suggestions >", Ui.Accent);

        /// <summary>The key bones the skeleton step lists (the Smash 4 names, plain words).</summary>
        public static readonly string[][] KeyBones =
        {
            new[] { "HipN", "hips" }, new[] { "WaistN", "waist" }, new[] { "BustN", "chest" }, new[] { "NeckN", "neck" }, new[] { "HeadN", "head" },
            new[] { "LShoulderJ", "left shoulder" }, new[] { "LArmJ", "left elbow" }, new[] { "LHandN", "left hand" },
            new[] { "RShoulderJ", "right shoulder" }, new[] { "RArmJ", "right elbow" }, new[] { "RHandN", "right hand" },
            new[] { "LLegJ", "left hip joint" }, new[] { "LKneeJ", "left knee" }, new[] { "LFootJ", "left foot" },
            new[] { "RLegJ", "right hip joint" }, new[] { "RKneeJ", "right knee" }, new[] { "RFootJ", "right foot" },
        };

        public StartPage(MainForm main)
        {
            this.main = main;
            BackColor = Ui.Page;
            var rail = new FlowLayoutPanel { Dock = DockStyle.Left, Width = 250, FlowDirection = FlowDirection.TopDown, WrapContents = false, Padding = new Padding(10, 14, 6, 6), BackColor = Color.FromArgb(234, 238, 245) };
            rail.Controls.Add(new Label { Text = "Make a moveset", Font = Ui.Title, AutoSize = true, Margin = new Padding(4, 0, 4, 12) });
            for (int i = 0; i < 4; i++)
            {
                int k = i;
                StepButtons[i] = new Button { Width = 226, Height = 52, Font = Ui.BigBold, TextAlign = ContentAlignment.MiddleLeft, FlatStyle = FlatStyle.Flat, Margin = new Padding(2, 3, 2, 3) };
                StepButtons[i].FlatAppearance.BorderSize = 0;
                StepButtons[i].Click += (s, e) => GoTo(k);
                rail.Controls.Add(StepButtons[i]);
            }
            rail.Controls.Add(new Label { Text = "Every step can be undone (Ctrl+Z). The Advanced tabs keep every detail: tick \"Advanced editing\" at the top.",
                                          AutoSize = true, MaximumSize = new Size(220, 0), Font = Ui.Small, ForeColor = Ui.Muted, Margin = new Padding(4, 20, 4, 4) });

            Steps[0] = StepPanel("1. Your clips",
                "Choose the folder with your clips: the FBX files a converter wrote (one move a file is fine). Your character's model is found next to them, " +
                "and the hit data the converter saved with each clip (its .json) is read too.",
                Row(ChooseClips, AddFiles), Loading, ClipsResult, Row(Caption(YourModel, "Your character")));
            Steps[1] = StepPanel("2. Smash 4 fighter",
                "Choose the Smash 4 fighter your character is built on: its folder (fighter/NAME). Its moves are the ones to fill, and any you don't fill keep its own animation.",
                ChooseBase, BaseResult, Row(Caption(BaseModel, "Smash 4 fighter"), Caption(YourModel2, "Your character")));
            Bones.Columns.Add("Smash 4 bone", 200);
            Bones.Columns.Add("Your bone", 230);
            Bones.Columns.Add("", 170);
            Steps[2] = StepPanel("3. Skeleton",
                "Your character's bones were matched to the Smash 4 skeleton by their names and places. Check the main ones below: a missing one keeps the Smash 4 pose.",
                BonesResult, Bones, Row(MatchAgain, FixBones));
            Steps[3] = StepPanel("4. Suggest moves",
                "The Mapper reads your clips' names and hit data (when the first hit comes, where it hits) and suggests a clip for every Smash 4 move. " +
                "You check each one next, side by side with the Smash 4 move.",
                Suggest, SuggestResult, ToReview);

            var host = new Panel { Dock = DockStyle.Fill, AutoScroll = true, Padding = new Padding(24, 16, 16, 8) };
            foreach (var p in Steps) { p.Dock = DockStyle.Fill; p.Visible = false; host.Controls.Add(p); }
            var nav = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 62, FlowDirection = FlowDirection.RightToLeft, Padding = new Padding(8, 6, 16, 6) };
            nav.Controls.Add(Next);
            nav.Controls.Add(Back);
            Controls.Add(host);
            Controls.Add(nav);
            Controls.Add(rail);

            Back.Click += (s, e) => GoTo(Step - 1);
            Next.Click += (s, e) => { if (Step == 3) main.ShowPage(main.ReviewPage); else GoTo(Step + 1); };
            ChooseClips.Click += (s, e) => { var f = FolderPicker.Pick(this, "Your clips folder (the FBX files)", LastClipsFolder()); if (f != null) LoadClips(f); };
            AddFiles.LinkClicked += (s, e) =>
            {
                using (var d = new OpenFileDialog { Filter = "FBX files (*.fbx)|*.fbx|All files|*.*", Multiselect = true, Title = "Add your clips (FBX files)" })
                    if (d.ShowDialog(this) == DialogResult.OK) { main.ProjectPage.AddPaths(d.FileNames); main.Changed("Add clips"); }
            };
            ChooseBase.Click += (s, e) => { var f = FolderPicker.Pick(this, "The Smash 4 fighter's folder (fighter/NAME)", main.Project.Mapping.BaseFighter); if (f != null) LoadBase(f); };
            MatchAgain.Click += (s, e) => { main.Project.SuggestBones(true); main.Changed("Match the bones again"); };
            FixBones.Click += (s, e) => main.ShowPage(main.SkeletonPage);
            Suggest.Click += (s, e) => main.RunAutoMap(false);
            ToReview.Click += (s, e) => main.ShowPage(main.ReviewPage);
            GoTo(0);
        }

        static Control Row(params Control[] cs)
        {
            var f = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = new Padding(0, 6, 0, 6) };
            f.Controls.AddRange(cs);
            return f;
        }

        static Control Caption(PictureBox pb, string text)
        {
            var f = new FlowLayoutPanel { AutoSize = true, FlowDirection = FlowDirection.TopDown, WrapContents = false, Margin = new Padding(4, 4, 16, 4) };
            f.Controls.Add(pb);
            f.Controls.Add(new Label { Text = text, AutoSize = true, Font = Ui.Bold, Margin = new Padding(2, 4, 2, 2) });
            return f;
        }

        static Panel StepPanel(string title, string text, params Control[] cs)
        {
            var f = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, WrapContents = false, AutoScroll = true };
            f.Controls.Add(Ui.Heading(title));
            f.Controls.Add(new Label { Text = text, AutoSize = true, MaximumSize = new Size(760, 0), Font = Ui.Big, ForeColor = Color.FromArgb(50, 54, 62), Margin = new Padding(4, 4, 4, 12) });
            f.Controls.AddRange(cs);
            return f;
        }

        string LastClipsFolder()
        {
            var last = main.Project.Mapping.Sources.LastOrDefault();
            return last == null || last.File == null ? null : Path.GetDirectoryName(last.File);
        }

        public void GoTo(int i)
        {
            Step = Math.Max(0, Math.Min(3, i));
            for (int k = 0; k < 4; k++) Steps[k].Visible = k == Step;
            Back.Enabled = Step > 0;
            Next.Text = Step == 3 ? "Review >" : "Next >";
            Refresh2();
        }

        /// <summary>Which steps are done (a tick on the rail).</summary>
        public bool[] Done()
        {
            var p = main.Project;
            return new[]
            {
                p.Mapping.Sources.Count > 0,
                p.Base != null,
                p.Base != null && p.BoneMap.Bones.Values.Any(b => b.Action == "map"),
                p.AllSlots().Any(s => { var e = p.Mapping.Slot(s.Folder, s.Key); return e != null && e.Auto != null; }),
            };
        }

        /// <summary>The folder the clips are read from: the one chosen, or its "anims" folder when it has one with FBX files.</summary>
        public static string ClipsFolder(string folder)
        {
            string anims = Path.Combine(folder, "anims");
            if (Directory.Exists(anims) && Directory.GetFiles(anims, "*.fbx").Length > 0) return anims;
            return folder;
        }

        /// <summary>Step 1: reads every FBX file in the folder (a progress bar while it does).</summary>
        public int LoadClips(string folder)
        {
            string dir = ClipsFolder(folder);
            var files = Directory.GetFiles(dir).Where(f => f.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase) && !Project.IsCompanion(f))
                                 .OrderBy(f => f, StringComparer.OrdinalIgnoreCase).ToList();
            if (files.Count == 0) { main.Warn("No FBX files in " + dir + "."); return 0; }
            var bad = new List<string>();
            Loading.Visible = true;
            Loading.Maximum = files.Count;
            Loading.Value = 0;
            Cursor = Cursors.WaitCursor;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            int n = 0;
            try
            {
                foreach (var f in files)
                {
                    try { main.Project.AddSource(f); n++; }
                    catch (Exception e) { bad.Add(Path.GetFileName(f) + ": " + e.Message); }
                    Loading.Value = Math.Min(Loading.Maximum, Loading.Value + 1);
                    if (sw.ElapsedMilliseconds > 120 && !Program.Headless) { Application.DoEvents(); sw.Restart(); }
                }
            }
            finally { Loading.Visible = false; Cursor = Cursors.Default; }
            // (v0.5.1) the parts the rules know (a Stand's own clips, in its own folder next to these)
            try { main.Project.AddPartFolders(main.Rules, dir); } catch (Exception e) { bad.Add("the parts' clips: " + e.Message); }
            main.Changed("Add the clips of " + Path.GetFileName(dir));
            if (main.Project.Base != null && main.Project.BoneMap.Bones.Count == 0) { main.Project.SuggestBones(true); main.Changed(null); }
            if (bad.Count > 0) main.Warn("Some files could not be read:\n" + string.Join("\n", bad.Take(20)));
            return n;
        }

        /// <summary>Step 2: the base fighter from its folder (model, motion, scripts found in it).</summary>
        public bool LoadBase(string folder)
        {
            string model, motion, script;
            BaseFighter.Guess(folder, out model, out motion, out script);
            try
            {
                Cursor = Cursors.WaitCursor;
                main.Project.SetBase(folder, model, motion, script);
                if (main.Project.Mapping.Sources.Count > 0) main.Project.SuggestBones(true);
            }
            catch (Exception e) { main.Warn("That folder can't be used as the Smash 4 fighter:\n" + e.Message + "\n\nChoose the fighter's own folder (it has model, motion and script folders)."); return false; }
            finally { Cursor = Cursors.Default; }
            main.Changed("Choose the Smash 4 fighter " + main.Project.Base.Name);
            return true;
        }

        public void Refresh2()
        {
            var p = main.Project;
            var done = Done();
            for (int i = 0; i < 4; i++)
            {
                StepButtons[i].Text = (done[i] ? "✔ " : (i + 1) + "  ") + StepNames[i];
                StepButtons[i].BackColor = i == Step ? Ui.Accent : Color.Transparent;
                StepButtons[i].ForeColor = i == Step ? Color.White : done[i] ? Ui.Good : Color.FromArgb(40, 44, 52);
            }
            // 1
            var facts = main.ClipFactsList();
            if (p.Mapping.Sources.Count == 0) ClipsResult.Text = "No clips yet.";
            else
            {
                var first = p.Mapping.Sources[0];
                var model = p.ModelPathFor(first);
                int withData = facts.Count(f => f.Entry != null), hits = facts.Count(f => f.FirstHitReal.HasValue);
                var partCounts = facts.Where(f => f.Kind == "part").GroupBy(f => f.KindLabel).Select(g => g.Count() + " of " + g.Key + "'s").ToList();
                ClipsResult.Text = "✔ " + facts.Count + " clips from " + p.Mapping.Sources.Count + " files (" + Path.GetDirectoryName(first.File) + ")" +
                    (partCounts.Count > 0 ? ", with " + string.Join(", ", partCounts) + " (played with your character's moves)" : "") + ".\n" +
                    (model != null ? "Model: " + Path.GetFileName(model) + "." : "No model found next to the clips: the previews show the skeleton only (set one in Advanced > Project).") + "\n" +
                    (withData > 0 ? withData + " clips have hit data, " + hits + " of them hit." : "No hit data next to the clips (the converter's .json files): suggestions go by name only.") + "\n" +
                    (main.Rules != null ? "They look like " + (main.Rules.Title.Length > 0 ? main.Rules.Title : main.Rules.Name) + " clips: the \"" + main.Rules.Name + "\" rules will suggest the moves."
                                        : "No rules file knows these clip names: the suggestions can't be made (see docs/moveset-mapper.md, \"Auto-mapping rules\"); you can still map by hand.");
            }
            string pk = p.Mapping.Sources.Count == 0 ? null : p.Mapping.Sources[0].Id;
            SetPicture(YourModel, pk == null ? null : "rest|" + pk, () => ThumbCache.Draw(p.SourceScene(pk, null, 0), 220, 220, Color.White));
            SetPicture(YourModel2, pk == null ? null : "rest|" + pk, () => ThumbCache.Draw(p.SourceScene(pk, null, 0), 220, 220, Color.White));
            // 2
            if (p.Base == null) BaseResult.Text = "No Smash 4 fighter yet.";
            else
            {
                var c = p.Counts();
                BaseResult.Text = "✔ " + p.Base.Name + ": " + c[3] + " moves to fill, " + p.Base.Skeleton.Bones.Count + " bones.\n" +
                    (p.Base.Model != null ? "Model found." : "No model (" + p.Base.ModelProblem + "): its moves show as a skeleton.") + " " +
                    (p.Base.ScriptPath != null ? "Scripts found (hit frames shown)." : "No scripts folder (no hit frames for its moves).");
            }
            var wait = p.Base == null ? null : p.Base.Slots.FirstOrDefault(s => s.Script == "Wait1") ?? p.Base.Slots.FirstOrDefault();
            SetPicture(BaseModel, wait == null ? null : "base|" + p.Base.Folder, () => ThumbCache.Draw(p.Base.Scene(wait, 0), 220, 220, Color.White));
            // 3
            Bones.BeginUpdate();
            Bones.Items.Clear();
            var byTarget = p.BoneMap.Bones.Where(kv => kv.Value.Action == "map" && kv.Value.To != null).GroupBy(kv => kv.Value.To).ToDictionary(g => g.Key, g => g.Select(x => x.Key).ToList());
            int found = 0, shown = 0;
            var baseNames = p.Base == null ? new HashSet<string>() : new HashSet<string>(p.Base.BoneNames);
            foreach (var kb in KeyBones)
            {
                if (p.Base != null && !baseNames.Contains(kb[0])) continue;
                shown++;
                List<string> srcs;
                bool ok = byTarget.TryGetValue(kb[0], out srcs);
                if (ok) found++;
                var it = new ListViewItem(kb[1] + "  (" + kb[0] + ")");
                it.SubItems.Add(ok ? string.Join(", ", srcs) : "(none)");
                it.SubItems.Add(ok ? "✔ matched" : "missing: keeps the Smash 4 pose");
                it.ForeColor = ok ? Color.Black : Ui.Low;
                Bones.Items.Add(it);
            }
            Bones.EndUpdate();
            int mapped = p.BoneMap.Bones.Values.Count(b => b.Action == "map");
            BonesResult.Text = p.Base == null || p.Mapping.Sources.Count == 0 ? "Choose your clips and the Smash 4 fighter first." :
                string.Format("{0} of your bones are matched to Smash 4 bones ({1} of the {2} main ones below).{3}", mapped, found, shown,
                              found == shown ? " It looks right." : " Check the missing ones in Advanced if the moves look wrong.");
            // 4
            int sug = 0, high = 0, med = 0, low = 0, keep = 0, yours = 0;
            foreach (var s in p.AllSlots())
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                if (e == null || e.Auto == null) continue;
                if (e.Auto.Level == "choose") { yours++; continue; }
                if (e.Auto.Use == "base") { keep++; continue; }
                sug++;
                if (e.Auto.Level == "high") high++; else if (e.Auto.Level == "medium") med++; else low++;
            }
            Suggest.Enabled = p.Base != null && p.Mapping.Sources.Count > 0;
            SuggestResult.Text = !Suggest.Enabled ? "Choose your clips and the Smash 4 fighter first." :
                sug + keep + yours == 0 ? "Not suggested yet." :
                string.Format("✔ {0} moves have a suggested clip: {1} very likely, {2} maybe, {3} unsure.\n{4} moves have no good match: they keep the Smash 4 move unless you pick a clip.",
                              sug, high, med, low, keep) +
                (yours > 0 ? string.Format("\n{0} moves are left for you to choose (the rules say so).", yours) : "");
            ToReview.Enabled = sug + keep + yours > 0;
        }

        readonly Dictionary<PictureBox, string> shownKeys = new Dictionary<PictureBox, string>();

        void SetPicture(PictureBox pb, string key, Func<Bitmap> draw)
        {
            string old;
            shownKeys.TryGetValue(pb, out old);
            if (key == old) return;
            shownKeys[pb] = key;
            var was = pb.Image;
            pb.Image = null;
            if (was != null) was.Dispose();
            if (key == null) return;
            try { pb.Image = draw(); } catch (Exception) { }
        }
    }
}
