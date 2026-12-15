using System;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The "Progress" tab: how many moves come from your clips, keep the Smash 4 move or are left, by group,
    /// and "Export mapping for Claude" (the mapping file, its bone map and a short readable summary).</summary>
    public class ProgressPage : UserControl
    {
        readonly MainForm main;
        public readonly Label FromClips = Tile(), Kept = Tile(), LeftTile = Tile(), Waiting = Tile(), SameTile = Tile();
        public readonly ProgressBar Bar = new ProgressBar { Width = 760, Height = 26, Margin = new Padding(4, 8, 4, 4) };
        public readonly Label BarText = new Label { AutoSize = true, Font = Ui.Big, Margin = new Padding(4, 4, 4, 8) };
        public readonly ListView Groups = new ListView { View = View.Details, Width = 800, Height = 260, Font = Ui.Text, FullRowSelect = true, HeaderStyle = ColumnHeaderStyle.Nonclickable };
        public readonly Button Export = Ui.BigButton("Export mapping for Claude...", Ui.Good, "Saves the mapping file, its bone map and a short summary (NAME.summary.txt) to give Claude");
        public readonly Button ReviewLeft = Ui.BigButton("Review what's left", Ui.Accent);
        public readonly Button CheckButton = Ui.BigButton("Check for problems");
        public readonly Label Exported = new Label { AutoSize = true, Font = Ui.Text, ForeColor = Ui.Muted, MaximumSize = new Size(760, 0), Margin = new Padding(4, 8, 4, 4) };

        static Label Tile()
        {
            return new Label { Width = 180, Height = 96, Font = Ui.BigBold, ForeColor = Color.White, TextAlign = ContentAlignment.MiddleCenter, Margin = new Padding(4, 4, 10, 4) };
        }

        public ProgressPage(MainForm main)
        {
            this.main = main;
            BackColor = Ui.Page;
            var f = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false, AutoScroll = true, Padding = new Padding(24, 12, 12, 12) };
            f.Controls.Add(Ui.Heading("Progress"));
            var tiles = new FlowLayoutPanel { AutoSize = true, WrapContents = false };
            FromClips.BackColor = Ui.Good; Kept.BackColor = Ui.Keep; LeftTile.BackColor = Ui.Medium; Waiting.BackColor = Ui.Accent; SameTile.BackColor = Ui.Same;
            Ui.Tip(FromClips, "Moves that will play one of your clips");
            Ui.Tip(Kept, "Moves that keep the Smash 4 fighter's own animation");
            Ui.Tip(LeftTile, "Moves not decided yet: they keep the Smash 4 animation unless you decide");
            Ui.Tip(Waiting, "Suggestions you haven't accepted, changed or skipped yet (Review tab)");
            Ui.Tip(SameTile, "Moves this move set shares with another (the rules' \"inherit\"): they play that set's move, built once");
            tiles.Controls.AddRange(new Control[] { FromClips, Kept, SameTile, LeftTile, Waiting });
            f.Controls.Add(tiles);
            f.Controls.Add(Bar);
            f.Controls.Add(BarText);
            Groups.Columns.Add("Moves", 220);
            Groups.Columns.Add("From your clips", 120);
            Groups.Columns.Add("Smash 4 move kept", 140);
            Groups.Columns.Add("Same as another set", 150);
            Groups.Columns.Add("Left", 70);
            Groups.Columns.Add("Waiting", 80);
            f.Controls.Add(Groups);
            var row = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = new Padding(0, 10, 0, 0) };
            row.Controls.AddRange(new Control[] { Export, ReviewLeft, CheckButton });
            f.Controls.Add(row);
            f.Controls.Add(Exported);
            Controls.Add(f);
            Export.Click += (s, e) => ExportDialog();
            ReviewLeft.Click += (s, e) => { main.ReviewPage.ShowMode.SelectedIndex = ReviewPage.ModeCheck; main.ShowPage(main.ReviewPage); };
            CheckButton.Click += (s, e) => main.ShowCheck();
        }

        public void Rebuild()
        {
            var p = main.Project;
            var c = p.Counts();
            int waiting = 0;
            foreach (var s in p.AllSlots())
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                if (e != null && e.Use == null && e.Auto != null && e.Auto.Status == AutoPick.Suggested && e.Auto.Use == "source") waiting++;
            }
            FromClips.Text = c[0] + "\nfrom your clips";
            Kept.Text = c[1] + "\nSmash 4 move kept";
            LeftTile.Text = c[2] + "\nleft to decide";
            Waiting.Text = waiting + "\nsuggested clips to check";
            Bar.Maximum = Math.Max(1, c[3]);
            int same = p.Inherited();
            var sameIds = p.AllSlots().Select(x => p.Mapping.Slot(x.Folder, x.Key)).Where(x => x != null && x.Use == "inherit").Select(x => p.Mapping.InheritLabel(x.Inherit)).Distinct().ToList();
            SameTile.Text = same + "\nsame as " + (sameIds.Count == 1 ? sameIds[0] : "another set");
            SameTile.Visible = same > 0;
            Bar.Value = Math.Min(Bar.Maximum, c[0] + c[1] + same);
            BarText.Text = c[3] == 0 ? "Choose your clips and the Smash 4 fighter on the Start tab." :
                string.Format("{0} of {1} moves decided ({2:0}%){3}.", c[0] + c[1] + same, c[3], 100.0 * (c[0] + c[1] + same) / c[3],
                              same > 0 ? "; " + same + " of them are the same as " + (sameIds.Count == 1 ? sameIds[0] : "another set") + "'s (built once)" : "");
            Groups.BeginUpdate();
            Groups.Items.Clear();
            var slots = p.AllSlots();
            foreach (var g in SlotGroups.All)
            {
                var gs = slots.Where(s => s.Group == g[0]).ToList();
                if (gs.Count == 0) continue;
                int a = 0, b = 0, l = 0, w = 0, sm = 0;
                foreach (var s in gs)
                {
                    var e = p.Mapping.Slot(s.Folder, s.Key);
                    if (e != null && e.Use == "source") a++;
                    else if (e != null && e.Use == "base") b++;
                    else if (e != null && e.Use == "inherit") sm++;
                    else { l++; if (e != null && e.Auto != null && e.Auto.Status == AutoPick.Suggested && e.Auto.Use == "source") w++; }
                }
                var it = new ListViewItem(g[1] + " (" + gs.Count + ")");
                it.SubItems.Add(a.ToString());
                it.SubItems.Add(b.ToString());
                it.SubItems.Add(sm.ToString());
                it.SubItems.Add(l.ToString());
                it.SubItems.Add(w.ToString());
                Groups.Items.Add(it);
            }
            Groups.EndUpdate();
            Export.Enabled = p.Base != null;
        }

        void ExportDialog()
        {
            string path = main.Project.MappingPath;
            using (var d = new SaveFileDialog { Filter = "Mapping files (*.mapping.json)|*.mapping.json|All files|*.*", Title = "Export the mapping for Claude",
                                                FileName = path != null ? Path.GetFileName(path) : (string.IsNullOrEmpty(main.Project.Mapping.Name) ? "port" : main.Project.Mapping.Name) + ".mapping.json",
                                                InitialDirectory = path != null ? Path.GetDirectoryName(path) : "" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                ExportTo(d.FileName);
            }
        }

        public static string SummaryPath(string mappingPath)
        {
            string stem = Path.GetFileNameWithoutExtension(mappingPath);
            if (stem.EndsWith(".mapping", StringComparison.OrdinalIgnoreCase)) stem = stem.Substring(0, stem.Length - 8);
            return Path.Combine(Path.GetDirectoryName(Path.GetFullPath(mappingPath)), stem + ".summary.txt");
        }

        /// <summary>Saves the mapping (and bone map) and writes the summary next to it; the summary's path, or null.</summary>
        public string ExportTo(string path)
        {
            if (!main.SaveTo(path)) return null;
            string sum = SummaryPath(path);
            try { File.WriteAllText(sum, MappingSummary.Text(main.Project, path, MainForm.AppVersion)); }
            catch (Exception e) { main.Warn("Saved the mapping, but not the summary:\n" + e.Message); return null; }
            Exported.Text = "Exported for Claude:\n  " + path + "\n  " + main.Project.Mapping.BoneMapPath + "\n  " + sum +
                            "\nGive Claude these three files (and say where your clips are).";
            main.SetStatus("Exported " + Path.GetFileName(path) + ", its bone map and " + Path.GetFileName(sum) + ".");
            return sum;
        }
    }
}
