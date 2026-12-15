using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>The review list: one row a Smash 4 move, with the Smash 4 move's picture, your clip's, the suggestion,
    /// how sure it is and why, and what was decided. Drawn by itself; a clip dropped on a row is used for it.</summary>
    public class ReviewList : Control
    {
        public readonly List<SlotInfo> Rows = new List<SlotInfo>();
        public Func<Project> ProjectOf;
        public ThumbCache Cache;
        public readonly VScrollBar Bar = new VScrollBar { Dock = DockStyle.Right };
        public int RowH = 96;
        int selected = -1, hover = -1;
        public event EventHandler SelectedChanged;
        public event Action<SlotInfo, string> ClipDropped;
        public const int Thumb = 84;

        public ReviewList()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            BackColor = Ui.Page;
            Controls.Add(Bar);
            AllowDrop = true;
            Bar.ValueChanged += (s, e) => { if (Cache != null) Cache.Drop(this); Invalidate(); };
        }

        public SlotInfo Selected { get { return selected >= 0 && selected < Rows.Count ? Rows[selected] : null; } }
        public int SelectedIndex
        {
            get { return selected; }
            set
            {
                int v = Rows.Count == 0 ? -1 : Math.Max(-1, Math.Min(Rows.Count - 1, value));
                if (v == selected) return;
                selected = v;
                ScrollTo(v);
                Invalidate();
                if (SelectedChanged != null) SelectedChanged(this, EventArgs.Empty);
            }
        }

        public void SetRows(IEnumerable<SlotInfo> rows)
        {
            var keep = Selected;
            Rows.Clear();
            Rows.AddRange(rows);
            selected = keep == null ? -1 : Rows.FindIndex(s => s.Id == keep.Id);
            UpdateBar();
            if (Cache != null) Cache.Drop(this);
            Invalidate();
        }

        void UpdateBar()
        {
            int total = Rows.Count * RowH;
            Bar.Maximum = Math.Max(0, total);
            Bar.LargeChange = Math.Max(1, Height);
            Bar.SmallChange = RowH / 2;
            Bar.Enabled = total > Height;
            if (Bar.Value > Math.Max(0, total - Height)) Bar.Value = Math.Max(0, total - Height);
        }

        protected override void OnSizeChanged(EventArgs e) { base.OnSizeChanged(e); UpdateBar(); }

        public Rectangle RowRect(int i) { return new Rectangle(0, i * RowH - Bar.Value, Width - Bar.Width, RowH); }
        public int IndexAt(Point p) { int i = (p.Y + Bar.Value) / RowH; return p.Y >= 0 && i >= 0 && i < Rows.Count ? i : -1; }

        public void ScrollTo(int i)
        {
            if (i < 0) return;
            var r = RowRect(i);
            int v = Bar.Value;
            if (r.Top < 0) v += r.Top;
            else if (r.Bottom > Height) v += r.Bottom - Height;
            v = Math.Max(0, Math.Min(Math.Max(0, Bar.Maximum - Height), v));
            if (v != Bar.Value) Bar.Value = v;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(BackColor);
            if (Rows.Count == 0)
            {
                Ui.DrawText(g, "Nothing here. Choose the clips and the Smash 4 fighter on the Start tab, then press \"Suggest moves for me\".", Ui.Big, Ui.Muted,
                            new RectangleF(16, 16, Width - 40, 80));
                return;
            }
            g.SmoothingMode = SmoothingMode.AntiAlias;
            int a = Math.Max(0, Bar.Value / RowH), z = Math.Min(Rows.Count - 1, (Bar.Value + Height) / RowH);
            for (int i = a; i <= z; i++) DrawRow(g, i, RowRect(i));
        }

        public static string BaseKey(SlotInfo s, int frame) { return "base|" + s.Id + "|" + frame + "|" + Thumb; }

        /// <summary>The frame a move's picture shows: its first hit when it has one, else its middle.</summary>
        public static int BasePoster(BaseFighter b, SlotInfo s)
        {
            try
            {
                var hits = b.HitFrames(s);
                int g = hits.Count > 0 ? hits[0][0] : b.GameFrames(s) / 2;
                return (int)Math.Round(b.AnimFrame(s, g));
            }
            catch (Exception) { return s.Frames.HasValue ? s.Frames.Value / 2 : 0; }
        }

        void DrawRow(Graphics g, int i, Rectangle r)
        {
            var p = ProjectOf();
            var s = Rows[i];
            var e = p.Mapping.Slot(s.Folder, s.Key);
            var a = e == null ? null : e.Auto;
            bool sel = i == selected;
            using (var b = new SolidBrush(sel ? Ui.Picked : i == hover ? Ui.Hover : Ui.Card)) g.FillRectangle(b, r.X, r.Y, r.Width, r.Height - 2);
            if (sel) using (var pen = new Pen(Ui.Accent, 3)) g.DrawRectangle(pen, r.X + 1, r.Y + 1, r.Width - 3, r.Height - 5);
            int x = r.X + 6, y = r.Y + 5;
            // the Smash 4 move's picture
            if (p.Base != null && s.Frames.HasValue)
            {
                var bf = p.Base;
                int f = BasePoster(bf, s);
                string key = BaseKey(s, f);
                var bmp = Cache.Get(key);
                if (bmp == null) Cache.Want(key, sel ? 0 : 3, this, () => ThumbCache.BaseFrame(bf, s, f, Thumb, Thumb, Color.FromArgb(236, 240, 247)));
                if (bmp != null) g.DrawImageUnscaled(bmp, x, y); else g.FillRectangle(Brushes.Gainsboro, x, y, Thumb, Thumb);
            }
            else g.FillRectangle(Brushes.Gainsboro, x, y, Thumb, Thumb);
            x += Thumb + 4;
            // your clip's ((v0.5.2) a move the same as another set's: that set's)
            bool same = e != null && e.Use == "inherit";
            var re = same ? p.Mapping.Resolve(s.Folder, s.Key) : e;
            var piece = Shown(re);
            if (piece != null)
            {
                var c = p.Clip(piece.Source, piece.Clip);
                int f = c == null ? 0 : PosterOf(p, piece);
                string key = "clip|" + piece.Source + "|" + piece.Clip + "|" + f + "|" + Thumb;
                var bmp = Cache.Get(key);
                if (bmp == null) Cache.Want(key, sel ? 0 : 3, this, () => ThumbCache.ClipFrame(p, piece.Source, piece.Clip, f, Thumb, Thumb, Color.White));
                if (bmp != null) g.DrawImageUnscaled(bmp, x, y); else g.FillRectangle(Brushes.WhiteSmoke, x, y, Thumb, Thumb);
            }
            else
            {
                g.FillRectangle(Brushes.WhiteSmoke, x, y, Thumb, Thumb);
                Ui.DrawText(g, re != null && re.Use == "base" ? "Smash 4\nmove kept" : "no clip", Ui.Small, Ui.Muted, new RectangleF(x, y + Thumb / 2 - 14, Thumb, 30), true);
            }
            x += Thumb + 10;
            float w = r.Right - x - 8;
            // the status pill on the right
            string st = Status(e, p.Mapping);
            float pw;
            var sz = g.MeasureString(st, Ui.Bold);
            Ui.Pill(g, st, Ui.Bold, StatusColor(e), r.Right - sz.Width - 18, y, out pw);
            Ui.DrawText(g, MainForm.MoveName(s), Ui.BigBold, Color.Black, new RectangleF(x, y, w - pw - 8, 22));
            Ui.DrawText(g, s.Id, Ui.Small, Ui.Muted, new RectangleF(x, y + 21, w, 14));
            string what;
            if (same) what = "Same as " + p.Mapping.InheritLabel(e.Inherit) + ": " + SameText(p, re);
            else if (e != null && e.Use == "source") what = "Your clip: " + MainForm.ClipText(p, e);
            else if (e != null && e.Use == "base") what = "Keeps the Smash 4 move";
            else if (a != null && a.Use == "source") what = "Suggested: " + string.Join(" + ", a.Clips.Select(c => MainForm.ClipLabel(p, c.Source, c.Clip)));
            else if (a != null) what = "Suggested: keep the Smash 4 move";
            else what = "No suggestion yet";
            Ui.DrawText(g, what, Ui.Text, Color.FromArgb(30, 34, 40), new RectangleF(x, y + 36, w, 18));
            if (a != null)
            {
                float lw;
                if (same) Ui.Pill(g, "Same as " + p.Mapping.InheritLabel(e.Inherit), Ui.Small, Ui.Same, x, y + 58, out lw);
                else Ui.Pill(g, Ui.LevelWords(a.Level) + (a.Use == "source" ? string.Format(" {0:0}%", a.Confidence * 100) : ""), Ui.Small, Ui.LevelColor(a.Level), x, y + 58, out lw);
                Ui.DrawText(g, same ? "the two forms share this move: " + a.Why : a.Why, Ui.Small, Ui.Muted, new RectangleF(x + lw + 6, y + 58, w - lw - 6, 30));
            }
        }

        /// <summary>(v0.5.2) What a move the same as another set's plays there: its clip, the Smash 4 move, or its suggestion.</summary>
        public static string SameText(Project p, SlotEntry re)
        {
            if (re == null || (re.Use == null && re.Auto == null)) return "not decided there yet";
            if (re.Use == "source") return MainForm.ClipText(p, re);
            if (re.Use == "base") return "the Smash 4 move kept";
            if (re.Auto.Use == "source") return "suggested " + string.Join(" + ", re.Auto.Clips.Select(c => MainForm.ClipLabel(p, c.Source, c.Clip)));
            return "the Smash 4 move (suggested)";
        }

        /// <summary>The piece a row's "your clip" picture shows: the decided one, else the suggestion's.</summary>
        public static Piece Shown(SlotEntry e)
        {
            if (e == null) return null;
            if (e.Use == "source") return e.Pieces.FirstOrDefault();
            if (e.Use == null && e.Auto != null && e.Auto.Use == "source") return e.Auto.Clips.FirstOrDefault();
            return null;
        }

        static int PosterOf(Project p, Piece piece)
        {
            var set = p.RateSets(piece.Source).FirstOrDefault();
            if (set != null && set.Hits.Count > 0)
            {
                double h = set.Hits.Min(x => x[0]);
                if (h >= piece.First && h <= piece.Last) return (int)Math.Round(h);
            }
            return (piece.First + piece.Last) / 2;
        }

        public static string Status(SlotEntry e, MappingFile m = null)
        {
            if (e == null || (e.Use == null && e.Auto == null)) return "To decide";
            if (e.Use == "inherit") return "✔ Same as " + (m != null ? m.InheritLabel(e.Inherit) : e.Inherit);
            if (e.Use == null) return e.Auto.Status == AutoPick.Skipped ? "Skipped" : e.Auto.Level == "choose" ? "You choose" : e.Auto.Use == "base" ? "No match" : "To check";
            if (e.Auto != null && e.Auto.Status == AutoPick.Accepted) return "✔ Accepted";
            return e.Use == "source" ? "✔ Your pick" : "✔ Smash 4 move";
        }

        public static Color StatusColor(SlotEntry e)
        {
            if (e == null || e.Use == null) return e != null && e.Auto != null && (e.Auto.Status == AutoPick.Skipped || e.Auto.Use == "base") ? Ui.Keep : Ui.Medium;
            if (e.Use == "inherit") return Ui.Same;
            return e.Use == "source" ? Ui.Good : Ui.Keep;
        }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            int i = IndexAt(e.Location);
            if (i != hover) { hover = i; Invalidate(); }
        }

        protected override void OnMouseLeave(EventArgs e) { hover = -1; Invalidate(); }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            Focus();
            int i = IndexAt(e.Location);
            if (i >= 0) SelectedIndex = i;
        }

        protected override void OnMouseWheel(MouseEventArgs e)
        {
            int v = Bar.Value - e.Delta / 120 * RowH;
            Bar.Value = Math.Max(0, Math.Min(Math.Max(0, Bar.Maximum - Height), v));
        }

        protected override bool IsInputKey(Keys k) { return k == Keys.Up || k == Keys.Down || base.IsInputKey(k); }

        protected override void OnKeyDown(KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Down) SelectedIndex = selected + 1;
            else if (e.KeyCode == Keys.Up) SelectedIndex = Math.Max(0, selected - 1);
            else base.OnKeyDown(e);
        }

        protected override void OnDragEnter(DragEventArgs e) { e.Effect = e.Data.GetDataPresent(ClipGallery.DragFormat) ? DragDropEffects.Copy : DragDropEffects.None; }

        protected override void OnDragOver(DragEventArgs e)
        {
            int i = IndexAt(PointToClient(new Point(e.X, e.Y)));
            e.Effect = i >= 0 && e.Data.GetDataPresent(ClipGallery.DragFormat) ? DragDropEffects.Copy : DragDropEffects.None;
            if (i != hover) { hover = i; Invalidate(); }
        }

        protected override void OnDragDrop(DragEventArgs e)
        {
            int i = IndexAt(PointToClient(new Point(e.X, e.Y)));
            var text = e.Data.GetData(ClipGallery.DragFormat) as string;
            if (i >= 0 && text != null && ClipDropped != null) ClipDropped(Rows[i], text);
        }
    }

    /// <summary>The "Review" tab: every Smash 4 move with its suggestion; the selected one plays the Smash 4 move and
    /// your clip side by side, in step (game frame by game frame: your clip at its real speed, with its rates), with
    /// big buttons to accept it, pick another clip, keep the Smash 4 move or skip it for now.</summary>
    public class ReviewPage : UserControl
    {
        readonly MainForm main;
        public readonly ReviewList List = new ReviewList { Dock = DockStyle.Fill };
        public readonly ComboBox ShowMode = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 230, Font = Ui.Big };
        public readonly TextBox Search = new TextBox { Width = 160, Font = Ui.Big };
        public readonly Button AcceptHigh = Ui.BigButton("Accept all \"very likely\"", Ui.Good, "Accept every suggestion still waiting that is very likely right (you can undo it with Ctrl+Z)");
        public readonly Button SuggestAgain = Ui.BigButton("Suggest again", null, "Suggest clips again for the moves you haven't decided (your decisions stay)");
        public readonly ModelView BaseView = new ModelView { Dock = DockStyle.Fill };
        public readonly ClipPlayer ClipView = new ClipPlayer { Dock = DockStyle.Fill };
        public readonly Label BaseCaption = new Label { Dock = DockStyle.Top, Height = 24, Font = Ui.BigBold, Text = "Smash 4 move", TextAlign = ContentAlignment.MiddleLeft };
        public readonly Label BaseInfo = new Label { Dock = DockStyle.Bottom, Height = 34, Font = Ui.Small, ForeColor = Ui.Muted };
        public readonly Label Title = new Label { Dock = DockStyle.Top, Height = 34, Font = Ui.Title, AutoEllipsis = true };
        public readonly Label Why = new Label { Dock = DockStyle.Top, Height = 48, Font = Ui.Text, AutoEllipsis = true };
        public readonly Label Sure = new Label { AutoSize = true, Font = Ui.BigBold, ForeColor = Color.White, Padding = new Padding(6, 3, 6, 3), Margin = new Padding(4, 10, 4, 4) };
        public readonly Button Accept = Ui.BigButton("✔ Accept", Ui.Good, "Use the suggestion (A)");
        public readonly Button Pick = Ui.BigButton("Pick another...", Ui.Accent, "Choose another of your clips for this move, from the gallery (P)");
        public readonly Button KeepBase = Ui.BigButton("Keep Smash 4 move", Ui.Keep, "Keep the Smash 4 fighter's own animation for this move (K)");
        public readonly Button SkipButton = Ui.BigButton("Skip for now", null, "Leave this move undecided and go to the next (S)");
        public readonly LinkLabel Advanced = new LinkLabel { Text = "Trim, speed or hitboxes: edit in detail (Advanced)", AutoSize = true, Font = Ui.Text, Margin = new Padding(8, 18, 4, 4) };
        /// <summary>(v0.5.1) A slot whose part borrows a move from another Smash 4 fighter: choose that fighter's folder.</summary>
        public readonly Button Borrow = Ui.BigButton("Borrow from a Smash 4 fighter...", Ui.Accent, "Choose the Smash 4 fighter's folder (fighter/NAME) the move is borrowed from: it is put on the part's skeleton through a bone map, with that fighter's hitboxes");
        public readonly LinkLabel MapBones = new LinkLabel { Text = "Map its bones (Skeleton map)", AutoSize = true, Font = Ui.Text, Margin = new Padding(8, 18, 4, 4) };
        public readonly CheckBox Synced = new CheckBox { Text = "Play in step (game frames)", Checked = true, AutoSize = true, Font = Ui.Text, Margin = new Padding(8, 16, 4, 4) };
        public readonly Label Counter = new Label { AutoSize = true, Font = Ui.Text, ForeColor = Ui.Muted, Padding = new Padding(0, 2, 0, 0) };
        SlotTiming timing;
        SlotEntry shownEntry;
        int baseTotal = 1, clipTotal = 1, partsTotal = 1;
        public int GameFrame { get; private set; }
        string shownFor;

        public static readonly string[] ShowModes = { "Suggested clips to check", "No match yet, or yours to choose", "All moves", "Decided", "Attacks and specials", "Skipped", "The same as another move set" };
        public const int ModeCheck = 0, ModeNoMatch = 1, ModeAll = 2, ModeDecided = 3, ModeAttacks = 4, ModeSkipped = 5, ModeSame = 6;

        public ReviewPage(MainForm main)
        {
            this.main = main;
            BackColor = Ui.Page;
            List.Cache = main.Thumbs;
            List.ProjectOf = () => main.Project;
            foreach (var m in ShowModes) ShowMode.Items.Add(m);
            ShowMode.SelectedIndex = 0;

            var top = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 54, Padding = new Padding(6, 4, 6, 0), WrapContents = false };
            top.Controls.Add(Ui.Words("Show:", Ui.Big));
            top.Controls.Add(Ui.Tip(ShowMode, "Which moves the list shows"));
            top.Controls.Add(Ui.Words("Find:", Ui.Big));
            top.Controls.Add(Ui.Tip(Search, "Type part of a move's name (e.g. smash, jump, taunt)"));
            top.Controls.Add(AcceptHigh);
            top.Controls.Add(SuggestAgain);
            top.Controls.Add(Counter);

            var baseBox = new Panel { Dock = DockStyle.Fill, BackColor = Ui.Page, Padding = new Padding(4) };
            baseBox.Controls.Add(BaseView);
            baseBox.Controls.Add(BaseInfo);
            baseBox.Controls.Add(BaseCaption);
            var clipBox = new Panel { Dock = DockStyle.Fill, BackColor = Ui.Page, Padding = new Padding(4) };
            clipBox.Controls.Add(ClipView);
            var views = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 1 };
            views.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 50));
            views.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 50));
            views.Controls.Add(baseBox, 0, 0);
            views.Controls.Add(clipBox, 1, 0);
            BaseView.Options.Grid = true;
            BaseView.Options.Labels = false;
            BaseView.SetAngles(ThumbCache.Yaw, ThumbCache.Pitch, false);
            BaseView.Orbited += (s, e) => ClipView.View.SetAngles(BaseView.Cam.Yaw, BaseView.Cam.Pitch, false);
            ClipView.View.Orbited += (s, e) => BaseView.SetAngles(ClipView.View.Cam.Yaw, ClipView.View.Cam.Pitch, false);

            var buttons = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 104, WrapContents = true, Padding = new Padding(4) };
            buttons.Controls.AddRange(new Control[] { Accept, Pick, KeepBase, SkipButton, Borrow, MapBones, Synced, Advanced });
            Borrow.Visible = MapBones.Visible = false;
            ClipView.Decorate = sc => { if (shownEntry != null && shownEntry.Parts.Count > 0) main.Project.AddParts(sc, shownEntry, Math.Max(0, GameFrame)); };
            var sureRow = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 44, WrapContents = false };
            sureRow.Controls.Add(Sure);
            var detail = new Panel { Dock = DockStyle.Fill, Padding = new Padding(8, 4, 8, 4), BackColor = Ui.Page };
            detail.Controls.Add(views);
            detail.Controls.Add(buttons);
            detail.Controls.Add(Why);
            detail.Controls.Add(sureRow);
            detail.Controls.Add(Title);

            var split = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Vertical, FixedPanel = FixedPanel.Panel1 };
            split.Panel1.Controls.Add(List);
            split.Panel2.Controls.Add(detail);
            Controls.Add(split);
            Controls.Add(top);
            SizeChanged += (s, e) => { try { split.SplitterDistance = Math.Max(380, Math.Min(620, Width * 2 / 5)); } catch (Exception) { } };

            ShowMode.SelectedIndexChanged += (s, e) => Rebuild();
            Search.TextChanged += (s, e) => Rebuild();
            List.SelectedChanged += (s, e) => ShowSelected();
            List.ClipDropped += (slot, data) =>
            {
                var parts = data.Split('\n');
                if (parts.Length == 2) { AutoMap.UseClip(main.Project, slot, parts[0], parts[1]); main.Changed("Use " + parts[1] + " for " + MainForm.MoveName(slot)); }
            };
            Accept.Click += (s, e) => DoAccept();
            Pick.Click += (s, e) => DoPick();
            KeepBase.Click += (s, e) => DoKeep();
            SkipButton.Click += (s, e) => DoSkip();
            AcceptHigh.Click += (s, e) => DoAcceptHigh();
            SuggestAgain.Click += (s, e) => main.RunAutoMap(true);
            Advanced.LinkClicked += (s, e) => { if (List.Selected != null) main.EditInDetail(List.Selected); };
            Borrow.Click += (s, e) => DoBorrow(null);
            MapBones.LinkClicked += (s, e) => { var pt = BorrowPart(); if (pt != null) main.ShowBoneMapFor(pt); };
            List.KeyDown += (s, e) =>
            {
                if (e.KeyCode == Keys.A) DoAccept();
                else if (e.KeyCode == Keys.P) DoPick();
                else if (e.KeyCode == Keys.K) DoKeep();
                else if (e.KeyCode == Keys.S) DoSkip();
            };
        }

        /// <summary>The moves the list shows (the "Show" choice and the search).</summary>
        public List<SlotInfo> Wanted()
        {
            var p = main.Project;
            string q = Search.Text.Trim().ToLowerInvariant();
            int mode = Math.Max(0, ShowMode.SelectedIndex);
            var o = new List<SlotInfo>();
            foreach (var s in MainForm.FriendlyOrder(p.AllSlots()))
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                bool decided = e != null && e.Use != null;
                bool skipped = e != null && e.Use == null && e.Auto != null && e.Auto.Status == AutoPick.Skipped;
                bool clip = !decided && !skipped && e != null && e.Auto != null && e.Auto.Use == "source";
                if (mode == ModeCheck && !clip) continue;
                if (mode == ModeNoMatch && (decided || skipped || clip)) continue;
                if (mode == ModeDecided && !decided) continue;
                if (mode == ModeAttacks && s.Group != "ground" && s.Group != "smash" && s.Group != "aerial" && s.Group != "special" && s.Group != "throw") continue;
                if (mode == ModeSkipped && !skipped) continue;
                if (mode == ModeSame && (e == null || e.Use != "inherit")) continue;
                if (q.Length > 0 && (MainForm.MoveName(s) + " " + s.Id).ToLowerInvariant().IndexOf(q, StringComparison.Ordinal) < 0) continue;
                o.Add(s);
            }
            // to check: the surest first (then as listed)
            if (mode == ModeCheck)
                o = o.Select((s, i) => new { s, i }).OrderBy(x => Rank(p.Mapping.Slot(x.s.Folder, x.s.Key))).ThenBy(x => x.i).Select(x => x.s).ToList();
            return o;
        }

        static int Rank(SlotEntry e)
        {
            if (e == null || e.Auto == null) return 9;
            return e.Auto.Level == "high" ? 0 : e.Auto.Level == "medium" ? 1 : e.Auto.Level == "low" ? 2 : 3;
        }

        public void Rebuild()
        {
            var p = main.Project;
            var keep = List.Selected;
            List.SetRows(Wanted());
            if (List.SelectedIndex < 0 && List.Rows.Count > 0) List.SelectedIndex = 0;
            int high = 0, waiting = 0, nomatch = 0, yours = 0, same = p.Inherited();
            foreach (var s in p.AllSlots())
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                if (e == null || e.Use != null || e.Auto == null || e.Auto.Status != AutoPick.Suggested) continue;
                if (e.Auto.Level == "choose") { yours++; continue; }
                if (e.Auto.Use != "source") { nomatch++; continue; }
                waiting++;
                if (e.Auto.Level == "high") high++;
            }
            AcceptHigh.Text = "Accept all \"very likely\" (" + high + ")";
            AcceptHigh.Enabled = high > 0;
            Counter.Text = List.Rows.Count + " shown\n" + waiting + " suggested clips to check, " + nomatch + " no match" + (yours > 0 ? ", " + yours + " for you to choose" : "") +
                           (same > 0 ? ", " + same + " same as " + string.Join(" / ", p.AllSlots().Select(x => p.Mapping.Slot(x.Folder, x.Key)).Where(x => x != null && x.Use == "inherit").Select(x => p.Mapping.InheritLabel(x.Inherit)).Distinct()) : "");
            Ui.Tips.SetToolTip(Counter, nomatch + " moves have no clip that matches: they keep the Smash 4 move unless you pick one (Show: No match yet, or yours to choose)" +
                               (yours > 0 ? "\n" + yours + " moves are left for you to choose (the rules' \"choose\": no clip is suggested for them; Show: No match yet, or yours to choose)" : ""));
            shownFor = null;
            ShowSelected();
        }

        void ShowSelected()
        {
            var p = main.Project;
            var s = List.Selected;
            bool any = s != null;
            foreach (var b in new Control[] { Accept, Pick, KeepBase, SkipButton, Advanced }) b.Enabled = any;
            if (s == null)
            {
                Title.Text = p.AllSlots().Count == 0 ? "Start on the Start tab" : "Nothing left to review here";
                Why.Text = "";
                Sure.Visible = false;
                BaseView.SetScene(new RScene());
                ClipView.SetClip(p, null, null, "Your clip");
                return;
            }
            var e = p.Mapping.Slot(s.Folder, s.Key);
            var a = e == null ? null : e.Auto;
            Title.Text = MainForm.MoveName(s) + "   (" + s.Id + ")";
            // (v0.5.2) a move the same as another set's (the rules' "inherit"): that set's entry plays, built once
            bool same = e != null && e.Use == "inherit";
            string sameAs = same ? p.Mapping.InheritLabel(e.Inherit) : null;
            var re = same ? p.Mapping.Resolve(s.Folder, s.Key) : null;
            if (same)
            {
                Why.Text = "The same as " + sameAs + ": the two forms share this move (it is built once, with " + sameAs + "'s). " + sameAs + " plays " + ReviewList.SameText(p, re) + "." +
                           (a != null ? " Why: " + a.Why : "") + " Pick another or keep the Smash 4 move to give it its own.";
                Sure.Text = "Same as " + sameAs;
                Sure.BackColor = Ui.Same;
                Sure.Visible = true;
            }
            else if (a != null)
            {
                Why.Text = "Why: " + a.Why;
                Sure.Text = Ui.LevelWords(a.Level) + (a.Use == "source" ? string.Format(" ({0:0}% sure)", a.Confidence * 100) : "");
                Sure.BackColor = Ui.LevelColor(a.Level);
                Sure.Visible = true;
            }
            else
            {
                Why.Text = e != null && e.Use != null ? "Decided by you." : "No suggestion for this move. Pick one of your clips, or keep the Smash 4 move.";
                Sure.Visible = false;
            }
            Accept.Enabled = a != null && (e.Use == null || a.Status != AutoPick.Accepted);
            Accept.Text = a != null && a.Inherit != null ? "✔ Same as " + p.Mapping.InheritLabel(a.Inherit) : a != null && a.Level == "choose" ? (a.Use == "source" && a.Clips.Count > 0 ? "✔ Use this for now" : "✔ Keep Smash 4 move for now") :
                          a != null && a.Use == "base" ? "✔ Accept (keep Smash 4 move)" : "✔ Accept";
            var bp = BorrowPart();
            Borrow.Visible = MapBones.Visible = bp != null;
            if (bp != null) Borrow.Text = bp.Borrow.Fighter == null ? "Borrow from " + (bp.Borrow.Hint.Length > 0 ? bp.Borrow.Hint : "a Smash 4 fighter") + "..." : "Borrowed from " + Path.GetFileName(bp.Borrow.Fighter.TrimEnd('/', '\\')) + " (change...)";
            string key = s.Id + "|" + (re != null ? "same:" + re.Use + string.Join(",", re.Pieces.Select(x => x.Source + x.Clip + x.First + x.Last)) + (re.Auto == null ? "" : re.Auto.Status) + "|" : "") +
                         (e == null ? "" : e.Use + string.Join(",", e.Pieces.Select(x => x.Source + x.Clip + x.First + x.Last)) + "|" + e.Hold +
                         string.Join(",", (e.Parts.Count > 0 ? e.Parts : e.Auto != null ? e.Auto.Parts : new List<SlotPart>()).Select(PartKey)) +
                         (e.Auto == null ? "" : e.Auto.Status + string.Join(",", e.Auto.Clips.Select(x => x.Source + x.Clip))));
            if (key == shownFor) return;
            shownFor = key;
            // the Smash 4 move
            baseTotal = p.Base != null && !s.IsNew ? Math.Max(1, p.Base.GameFrames(s)) : 1;
            BaseCaption.Text = p.Base == null ? "Smash 4 move (no fighter chosen)" : s.IsNew ? "Smash 4 move: none (a new move)" : "Smash 4 move: " + MainForm.MoveName(s);
            var hits = p.Base != null && !s.IsNew ? p.Base.HitFrames(s) : new List<int[]>();
            BaseInfo.Text = s.IsNew || p.Base == null ? "" : baseTotal + " frames" + (hits.Count > 0 ? ", hits on frame " + string.Join(", ", hits.Select(h => h[0] == h[1] ? (h[0] + 1).ToString() : (h[0] + 1) + "-" + (h[1] + 1))) : ", no hits");
            // your clip (what's decided, else the suggestion)
            timing = null;
            clipTotal = 1;
            partsTotal = 1;
            SlotEntry shown = null;
            string rateEntry = null;
            if (same)
            {
                // the other set's entry (decided there), else its suggestion as accepting it would make it
                if (re != null && re.Use == "source" && re.Pieces.Count > 0) { shown = re; rateEntry = re.RatesFrom; }
                else if (re != null && re.Use == null && re.Auto != null && re.Auto.Use == "source" && re.Auto.Clips.Count > 0)
                {
                    shown = new SlotEntry();
                    AutoMap.Apply(p, shown, re.Auto, s);
                    rateEntry = re.Auto.Entry;
                }
            }
            else if (e != null && e.Use == "source" && e.Pieces.Count > 0) { shown = e; rateEntry = e.RatesFrom; }
            else if (e != null && e.Use == null && a != null && a.Use == "source" && a.Clips.Count > 0)
            {
                // the suggestion as accepting it would put it in (its PRM entry's rates, a held pose, its parts)
                shown = new SlotEntry();
                AutoMap.Apply(p, shown, a, s);
                rateEntry = a.Entry;
            }
            shownEntry = shown;
            GameFrame = 0;
            if (shown != null)
            {
                try { timing = p.Timing(shown, s.Frames); clipTotal = Math.Max(1, timing.Total); } catch (Exception) { timing = null; }
                foreach (var pt in shown.Parts) partsTotal = Math.Max(partsTotal, p.PartFrames(pt));
                var first = shown.Pieces[0];
                ClipView.SetClip(p, first.Source, first.Clip, (same ? "Same as " + sameAs + ": " : shown == e ? "Your clip: " : "Suggested clip: ") + MainForm.ClipText(p, shown) + PartsText(shown), rateEntry);
            }
            else if (same) ClipView.SetClip(p, null, null, "Same as " + sameAs + ": " + ReviewList.SameText(p, re));
            else ClipView.SetClip(p, null, null, e != null && e.Use == "base" || a != null && a.Use == "base" ? "Your clip: none (the Smash 4 move is kept)" : "Your clip: none yet");
            ClipView.Paused = true;
            GameFrame = -1;
            ShowGame(0);
        }

        /// <summary>Both views at a game frame (each holds its last frame once it ends).</summary>
        public void ShowGame(int g)
        {
            var p = main.Project;
            var s = List.Selected;
            if (s == null) return;
            GameFrame = g;
            if (p.Base != null && !s.IsNew)
            {
                int bg = Math.Min(g, baseTotal - 1);
                BaseView.SetScene(p.Base.Scene(s, p.Base.AnimFrame(s, bg)));
            }
            else BaseView.SetScene(new RScene());
            if (timing != null && ClipView.Source != null)
            {
                var t = timing.At(Math.Min(g, clipTotal - 1));
                if (t.Piece >= 0)
                {
                    var pc = timing.Pieces[t.Piece];
                    if (pc.Source != ClipView.Source || pc.Clip != ClipView.Clip) ClipView.SetClip(p, pc.Source, pc.Clip, ClipView.Caption.Text, ClipView.Entry);
                    ClipView.Show(t.ClipFrame);
                }
                ClipView.Strip.Caption = string.Format("game frame {0} of {1}   (the Smash 4 move: {2})", Math.Min(g, clipTotal - 1) + 1, clipTotal, baseTotal) +
                                         (ClipView.Strip.Hits.Count > 0 ? "   red: it hits" : "") + (ClipView.Strip.Rush.Count > 0 ? "   blue: Stand Rush" : "");
            }
        }

        public int LoopLength { get { return Math.Max(Math.Max(baseTotal, timing != null ? clipTotal : 1), timing != null ? partsTotal : 1); } }

        /// <summary>The entry the clip view shows (the decided one, or the suggestion as accepting it would make it).</summary>
        public SlotEntry ShownEntry { get { return shownEntry; } }

        static string PartKey(SlotPart pt)
        {
            return pt.Id + ":" + (pt.Borrow != null ? pt.Borrow.Fighter + pt.Borrow.Motion + pt.Borrow.Bones.Count + string.Join(",", pt.Borrow.Bones.Select(kv => kv.Key + kv.Value.Action + kv.Value.To)) :
                                  string.Join(",", pt.Pieces.Select(x => x.Source + x.Clip)));
        }

        /// <summary>" with Highway Star: 4hws01_atk_s_5m" (each part), for the caption.</summary>
        string PartsText(SlotEntry e)
        {
            var p = main.Project;
            return string.Concat(e.Parts.Select(pt => "  +  " + pt.Label + ": " + (pt.Borrow != null ?
                (pt.Borrow.Fighter == null ? pt.Borrow.Script + " borrowed from " + (pt.Borrow.Hint.Length > 0 ? pt.Borrow.Hint : "a fighter") + " (not chosen yet)" :
                 pt.Borrow.Script + " from " + Path.GetFileName(pt.Borrow.Fighter.TrimEnd('/', '\\'))) :
                string.Join(" + ", pt.Pieces.Select(x => MainForm.ClipLabel(p, x.Source, x.Clip))))));
        }

        /// <summary>The selected slot's borrowed part: its own (decided), else its suggestion's.</summary>
        public SlotPart BorrowPart()
        {
            var s = List.Selected;
            if (s == null) return null;
            var e = main.Project.Mapping.Slot(s.Folder, s.Key);
            if (e == null) return null;
            var parts = e.Parts.Count > 0 ? e.Parts : e.Auto != null ? e.Auto.Parts : new List<SlotPart>();
            return parts.FirstOrDefault(x => x.Borrow != null);
        }

        /// <summary>Points the selected slot's borrowed part at a Smash 4 fighter folder (asks for it when `folder` is null).</summary>
        public void DoBorrow(string folder)
        {
            var pt = BorrowPart();
            if (pt == null) return;
            var p = main.Project;
            if (folder == null)
            {
                folder = FolderPicker.Pick(this, "The Smash 4 fighter to borrow " + pt.Borrow.Script + " from (fighter/" + (pt.Borrow.Hint.Length > 0 ? pt.Borrow.Hint : "NAME") + ")",
                                           pt.Borrow.Fighter ?? (p.Mapping.BaseFighter == null ? null : Path.GetDirectoryName(Path.GetFullPath(p.Mapping.BaseFighter))));
                if (folder == null) return;
            }
            var why = p.SetBorrowFighter(pt, folder);
            if (why != null) { main.Warn("Can't borrow from " + folder + ":\n" + why); return; }
            int mapped = pt.Borrow.Bones.Count(kv => kv.Value.Action == "map");
            main.Changed("Borrow " + pt.Borrow.Script + " from " + Path.GetFileName(folder.TrimEnd('/', '\\')));
            main.SetStatus(pt.Label + " borrows " + pt.Borrow.Script + " from " + Path.GetFileName(folder.TrimEnd('/', '\\')) + ": " + mapped +
                           " bones mapped (check them: Map its bones).");
            shownFor = null;
            ShowSelected();
        }

        public void Tick(double seconds)
        {
            var s = List.Selected;
            if (s == null) return;
            if (!Synced.Checked)
            {
                // each at its own speed: your clip at its fps, the Smash 4 move at 60
                ClipView.Paused = false;
                ClipView.Tick(seconds);
                var p = main.Project;
                int b = (int)Math.Floor(seconds * SlotTiming.GameFps) % baseTotal;
                if (p.Base != null && !s.IsNew && b != GameFrame) { GameFrame = b; BaseView.SetScene(p.Base.Scene(s, p.Base.AnimFrame(s, b))); }
                return;
            }
            ClipView.Paused = true;
            int n = LoopLength + 20;           // a short rest before it starts again
            int g = Math.Min((int)Math.Floor(seconds * SlotTiming.GameFps) % n, LoopLength - 1);
            if (g != GameFrame) ShowGame(g);
        }

        // ------------------------------------------------------------ the buttons
        public void DoAccept()
        {
            var s = List.Selected;
            if (s == null) return;
            var e = main.Project.Mapping.Slot(s.Folder, s.Key);
            if (e == null || e.Auto == null) return;
            AutoMap.Accept(main.Project, s);
            main.Changed("Accept " + MainForm.MoveName(s));
            Next(s);
        }

        public void DoPick()
        {
            var s = List.Selected;
            if (s == null) return;
            main.PickClipFor(s, () => { main.ShowPage(this); SelectSlot(s); });
        }

        public void DoKeep()
        {
            var s = List.Selected;
            if (s == null) return;
            if (s.IsNew) { main.Warn("This is a new move: there is no Smash 4 animation to keep. Pick one of your clips, or remove the move (Advanced)."); return; }
            AutoMap.KeepBase(main.Project, s);
            main.Changed("Keep the Smash 4 " + MainForm.MoveName(s));
            Next(s);
        }

        public void DoSkip()
        {
            var s = List.Selected;
            if (s == null) return;
            var e = main.Project.Entry(s, true);
            if (e.Auto == null) e.Auto = new AutoPick { Use = "base", Level = "keep", Why = "skipped by you", Status = AutoPick.Skipped, Rules = main.Rules == null ? "" : main.Rules.Name };
            AutoMap.Skip(main.Project, s);
            main.Changed("Skip " + MainForm.MoveName(s));
            Next(s);
        }

        public void DoAcceptHigh()
        {
            int n = AutoMap.AcceptAll(main.Project, "high");
            main.Changed("Accept all very likely (" + n + ")");
            main.SetStatus(n + " very likely suggestions accepted. (Ctrl+Z undoes it.)");
        }

        /// <summary>After a decision: the next move still waiting (in "Suggested clips to check" the decided one leaves the list).</summary>
        void Next(SlotInfo done)
        {
            int i = List.Rows.FindIndex(x => x.Id == done.Id);
            var rows = Wanted();
            List.SetRows(rows);
            if (rows.Count == 0) { List.SelectedIndex = -1; ShowSelected(); return; }
            int j = rows.FindIndex(x => x.Id == done.Id);
            List.SelectedIndex = j >= 0 ? Math.Min(rows.Count - 1, j + 1) : Math.Max(0, Math.Min(rows.Count - 1, i));
            shownFor = null;
            ShowSelected();
        }

        public void SelectSlot(SlotInfo s)
        {
            int i = List.Rows.FindIndex(x => x.Id == s.Id);
            if (i < 0) { ShowMode.SelectedIndex = ModeAll; i = List.Rows.FindIndex(x => x.Id == s.Id); }
            List.SelectedIndex = i;
            shownFor = null;
            ShowSelected();
        }
    }
}
