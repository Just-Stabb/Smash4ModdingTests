using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Linq;
using System.Windows.Forms;
using MovesetMapper.Core;

namespace MovesetMapper.Gui
{
    /// <summary>A clip as the gallery shows it.</summary>
    public class ClipCard
    {
        public ClipFacts Facts;
        public string Source { get { return Facts.Source; } }
        public string Clip { get { return Facts.Clip; } }
        public string Key { get { return Facts.Source + "|" + Facts.Clip; } }
        public string Title;                  // the rule's label ("5H") or the clip's name
        public string UsedBy = "";            // the Smash 4 moves it is used for
        public int Poster;                    // the frame shown when it isn't playing (the first hit, else the middle)
        public int[] Samples;                 // the frames its loop shows
    }

    /// <summary>The clip gallery (v0.5.0): every clip a card with its model's picture; the card under the mouse and the
    /// selected one play in a loop (Play all: every card shown). Drawn by itself (a few hundred cards stay quick); the
    /// pictures come from the ThumbCache. Click selects, a double-click (or Enter) uses the clip, a drag carries it onto
    /// a Smash 4 move.</summary>
    public class ClipGallery : Control
    {
        public const string DragFormat = "MovesetMapper.Clip";
        public readonly List<ClipCard> Items = new List<ClipCard>();
        public ThumbCache Cache;
        public Func<Project> ProjectOf;
        public readonly VScrollBar Bar = new VScrollBar { Dock = DockStyle.Right };
        public int ThumbSize = 150;
        public bool PlayAll;
        public string Empty = "No clips yet: choose your clips folder on the Start tab.";
        int hover = -1, selected = -1;
        double clock;
        Point downAt;
        bool down;
        public event EventHandler SelectedChanged, Activated;

        const int Gap = 10, TextH = 70;

        public ClipGallery()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            BackColor = Ui.Page;
            Controls.Add(Bar);
            Bar.ValueChanged += (s, e) => { if (Cache != null) Cache.Drop(this); Invalidate(); };
        }

        public int CardW { get { return ThumbSize + 12; } }
        public int CardH { get { return ThumbSize + TextH; } }
        public int Columns { get { return Math.Max(1, (Width - Bar.Width - Gap) / (CardW + Gap)); } }
        public int Rows { get { return (Items.Count + Columns - 1) / Columns; } }

        public ClipCard Selected { get { return selected >= 0 && selected < Items.Count ? Items[selected] : null; } }
        public int SelectedIndex
        {
            get { return selected; }
            set
            {
                int v = Items.Count == 0 ? -1 : Math.Max(-1, Math.Min(Items.Count - 1, value));
                if (v == selected) return;
                selected = v;
                ScrollTo(v);
                Invalidate();
                if (SelectedChanged != null) SelectedChanged(this, EventArgs.Empty);
            }
        }

        public void Select(string source, string clip)
        {
            SelectedIndex = Items.FindIndex(c => c.Source == source && c.Clip == clip);
        }

        public void SetItems(IEnumerable<ClipCard> cards)
        {
            var keep = Selected;
            Items.Clear();
            Items.AddRange(cards);
            selected = keep == null ? -1 : Items.FindIndex(c => c.Key == keep.Key);
            hover = -1;
            if (Cache != null) Cache.Drop(this);
            UpdateBar();
            Invalidate();
            if (keep != null && selected < 0 && SelectedChanged != null) SelectedChanged(this, EventArgs.Empty);
        }

        void UpdateBar()
        {
            int total = Rows * (CardH + Gap) + Gap;
            Bar.Maximum = Math.Max(0, total);
            Bar.LargeChange = Math.Max(1, Height);
            Bar.SmallChange = Math.Max(1, (CardH + Gap) / 3);
            Bar.Enabled = total > Height;
            if (Bar.Value > Math.Max(0, total - Height)) Bar.Value = Math.Max(0, total - Height);
        }

        protected override void OnSizeChanged(EventArgs e) { base.OnSizeChanged(e); UpdateBar(); }

        public Rectangle CardRect(int i)
        {
            int c = i % Columns, r = i / Columns;
            int x0 = Gap + Math.Max(0, (Width - Bar.Width - Gap - Columns * (CardW + Gap)) / 2);
            return new Rectangle(x0 + c * (CardW + Gap), Gap + r * (CardH + Gap) - Bar.Value, CardW, CardH);
        }

        public int IndexAt(Point p)
        {
            for (int i = FirstVisible(); i < Items.Count && i <= LastVisible(); i++) if (CardRect(i).Contains(p)) return i;
            return -1;
        }

        int FirstVisible() { return Math.Max(0, (Bar.Value - Gap) / (CardH + Gap)) * Columns; }
        int LastVisible() { return Math.Min(Items.Count - 1, ((Bar.Value + Height) / (CardH + Gap) + 1) * Columns - 1); }

        public IEnumerable<int> VisibleCards() { for (int i = FirstVisible(); i <= LastVisible(); i++) yield return i; }

        public void ScrollTo(int i)
        {
            if (i < 0 || i >= Items.Count) return;
            var r = CardRect(i);
            int v = Bar.Value;
            if (r.Top < 0) v += r.Top - Gap;
            else if (r.Bottom > Height) v += r.Bottom - Height + Gap;
            v = Math.Max(0, Math.Min(Math.Max(0, Bar.Maximum - Height), v));
            if (v != Bar.Value) Bar.Value = v;
        }

        /// <summary>The clock moves on: the playing cards are repainted.</summary>
        public void Tick(double seconds)
        {
            clock = seconds;
            foreach (int i in VisibleCards()) if (Playing(i)) Invalidate(CardRect(i));
        }

        bool Playing(int i) { return PlayAll || i == hover || i == selected; }

        public static string FrameKey(ClipCard c, int frame, int size) { return "clip|" + c.Source + "|" + c.Clip + "|" + frame + "|" + size; }

        /// <summary>The frame a card shows now (its poster, or its loop's frame while it plays).</summary>
        public int FrameNow(int i)
        {
            var c = Items[i];
            if (!Playing(i) || c.Samples.Length == 0) return c.Poster;
            double fps = c.Facts.Fps > 0 ? c.Facts.Fps : 30;
            int step = c.Samples.Length > 1 ? c.Samples[1] - c.Samples[0] : 1;
            int k = (int)Math.Floor(clock * fps / step) % c.Samples.Length;
            return c.Samples[k];
        }

        Bitmap Picture(int i, int priority)
        {
            var c = Items[i];
            var p = ProjectOf();
            int size = ThumbSize;
            Func<int, Func<Bitmap>> render = f => () => ThumbCache.ClipFrame(p, c.Source, c.Clip, f, size, size, Color.White);
            string posterKey = FrameKey(c, c.Poster, size);
            int f0 = FrameNow(i);
            string key = FrameKey(c, f0, size);
            var b = Cache.Get(key);
            if (b == null) Cache.Want(key, priority, this, render(f0));
            if (Playing(i))
                foreach (var s in c.Samples) Cache.Want(FrameKey(c, s, size), priority + 1, this, render(s));
            if (b == null && key != posterKey)
            {
                b = Cache.Get(posterKey);
                if (b == null) Cache.Want(posterKey, priority, this, render(c.Poster));
            }
            return b;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(BackColor);
            if (Items.Count == 0)
            {
                Ui.DrawText(g, Empty, Ui.Big, Ui.Muted, new RectangleF(20, 20, Width - 40, 60));
                return;
            }
            g.SmoothingMode = SmoothingMode.AntiAlias;
            foreach (int i in VisibleCards())
            {
                var r = CardRect(i);
                if (!r.IntersectsWith(e.ClipRectangle)) continue;
                DrawCard(g, i, r);
            }
        }

        void DrawCard(Graphics g, int i, Rectangle r)
        {
            var c = Items[i];
            bool sel = i == selected, hov = i == hover;
            using (var b = new SolidBrush(sel ? Ui.Picked : hov ? Ui.Hover : Ui.Card)) g.FillRectangle(b, r);
            using (var pen = new Pen(sel ? Ui.Accent : Ui.Line, sel ? 3 : 1)) g.DrawRectangle(pen, r.X, r.Y, r.Width - 1, r.Height - 1);
            var tr = new Rectangle(r.X + 6, r.Y + 6, ThumbSize, ThumbSize);
            var pic = Picture(i, sel || hov ? 0 : 2);
            if (pic != null) g.DrawImageUnscaled(pic, tr.X, tr.Y);
            else
            {
                g.FillRectangle(Brushes.White, tr);
                Ui.DrawText(g, "drawing...", Ui.Small, Ui.Muted, new RectangleF(tr.X, tr.Y + tr.Height / 2 - 8, tr.Width, 16), true);
            }
            if (Playing(i) && pic != null) g.FillPolygon(Brushes.SeaGreen, new[] { new PointF(tr.Right - 16, tr.Y + 5), new PointF(tr.Right - 6, tr.Y + 10), new PointF(tr.Right - 16, tr.Y + 15) });
            float y = tr.Bottom + 2;
            float pw;
            Ui.Pill(g, c.Facts.KindLabel, Ui.Small, KindColor(c.Facts.Kind), r.X + 6, y + 2, out pw);
            Ui.DrawText(g, c.Title, Ui.Bold, Color.Black, new RectangleF(r.X + 10 + pw, y, r.Width - 16 - pw, 18));
            Ui.DrawText(g, c.Facts.Raw, Ui.Small, Ui.Muted, new RectangleF(r.X + 6, y + 19, r.Width - 12, 14));
            string info = c.Facts.Frames + " frames" + (c.Facts.FirstHitReal.HasValue ? ", hits on frame " + c.Facts.FirstHitReal : "");
            Ui.DrawText(g, info, Ui.Small, Color.FromArgb(60, 64, 72), new RectangleF(r.X + 6, y + 32, r.Width - 12, 14));
            if (c.UsedBy.Length > 0) Ui.DrawText(g, "✔ " + c.UsedBy, Ui.Small, Ui.Good, new RectangleF(r.X + 6, y + 45, r.Width - 12, 14));
        }

        public static Color KindColor(string kind)
        {
            int h = 0;
            foreach (char ch in kind ?? "") h = h * 31 + ch;
            var palette = new[] { Color.FromArgb(200, 80, 60), Color.FromArgb(60, 120, 200), Color.FromArgb(70, 150, 90), Color.FromArgb(150, 90, 180),
                                  Color.FromArgb(200, 140, 40), Color.FromArgb(40, 150, 160), Color.FromArgb(120, 120, 130), Color.FromArgb(180, 80, 140) };
            if (kind == "attack") return palette[0];
            if (kind == "special") return palette[3];
            if (kind == "movement") return palette[1];
            if (kind == "damage") return palette[6];
            return palette[Math.Abs(h) % palette.Length];
        }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            int i = IndexAt(e.Location);
            if (i != hover)
            {
                if (hover >= 0 && hover < Items.Count) Invalidate(CardRect(hover));
                hover = i;
                if (i >= 0) Invalidate(CardRect(i));
            }
            if (down && e.Button == MouseButtons.Left && Selected != null && (Math.Abs(e.X - downAt.X) > 6 || Math.Abs(e.Y - downAt.Y) > 6))
            {
                down = false;
                var data = new DataObject();
                data.SetData(DragFormat, Selected.Source + "\n" + Selected.Clip);
                data.SetData(DataFormats.Text, Selected.Facts.Raw);
                DoDragDrop(data, DragDropEffects.Copy);
            }
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            if (hover >= 0 && hover < Items.Count) Invalidate(CardRect(hover));
            hover = -1;
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            Focus();
            int i = IndexAt(e.Location);
            if (i >= 0) SelectedIndex = i;
            down = e.Button == MouseButtons.Left && i >= 0;
            downAt = e.Location;
        }

        protected override void OnMouseUp(MouseEventArgs e) { down = false; }

        protected override void OnMouseDoubleClick(MouseEventArgs e)
        {
            if (IndexAt(e.Location) >= 0 && Activated != null) Activated(this, EventArgs.Empty);
        }

        protected override void OnMouseWheel(MouseEventArgs e)
        {
            int v = Bar.Value - e.Delta / 120 * (CardH + Gap) / 2;
            Bar.Value = Math.Max(0, Math.Min(Math.Max(0, Bar.Maximum - Height), v));
        }

        protected override bool IsInputKey(Keys k) { return k == Keys.Left || k == Keys.Right || k == Keys.Up || k == Keys.Down || base.IsInputKey(k); }

        protected override void OnKeyDown(KeyEventArgs e)
        {
            if (Items.Count == 0) return;
            int s = Math.Max(0, selected);
            if (e.KeyCode == Keys.Right) SelectedIndex = s + 1;
            else if (e.KeyCode == Keys.Left) SelectedIndex = s - 1;
            else if (e.KeyCode == Keys.Down) SelectedIndex = Math.Min(Items.Count - 1, s + Columns);
            else if (e.KeyCode == Keys.Up) SelectedIndex = Math.Max(0, s - Columns);
            else if (e.KeyCode == Keys.Enter && Activated != null && Selected != null) Activated(this, EventArgs.Empty);
        }
    }

    /// <summary>The "Clips" tab: the gallery of your clips, the Smash 4 moves to drop them on, and a big preview of the
    /// selected clip. In pick mode (Review's "Pick another") a banner names the move being chosen for.</summary>
    public class ClipsPage : UserControl
    {
        readonly MainForm main;
        public readonly ClipGallery Gallery = new ClipGallery { Dock = DockStyle.Fill };
        public readonly TextBox Search = new TextBox { Width = 220, Font = Ui.Big };
        public readonly ComboBox Kind = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 180, Font = Ui.Big };
        public readonly CheckBox UnusedOnly = new CheckBox { Text = "Only clips not used yet", AutoSize = true, Font = Ui.Text, Padding = new Padding(0, 6, 0, 0) };
        public readonly CheckBox PlayAll = new CheckBox { Text = "Play every card", AutoSize = true, Font = Ui.Text, Padding = new Padding(0, 6, 0, 0) };
        public readonly ComboBox CardSize = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 110, Font = Ui.Text };
        public readonly Label Count = new Label { AutoSize = true, Font = Ui.Text, ForeColor = Ui.Muted, Padding = new Padding(0, 7, 0, 0) };
        public readonly ListView Moves = new ListView { View = View.Details, FullRowSelect = true, HideSelection = false, MultiSelect = false, Dock = DockStyle.Fill,
                                                        AllowDrop = true, Font = Ui.Text, ShowItemToolTips = true };
        public readonly CheckBox MovesOpenOnly = new CheckBox { Text = "Only moves not decided yet", AutoSize = true, Dock = DockStyle.Top, Font = Ui.Text, Padding = new Padding(4, 2, 0, 2) };
        public readonly ClipPlayer Player = new ClipPlayer { Dock = DockStyle.Fill };
        public readonly Label Info = new Label { Dock = DockStyle.Bottom, Height = 78, Font = Ui.Text, Padding = new Padding(6, 4, 6, 4) };
        public readonly Button UseButton = Ui.BigButton("Use this clip", Ui.Good, "Put the selected clip in the selected Smash 4 move (drag a card onto a move does the same)");
        /// <summary>(v0.5.1) For a move with parts (a Stand's side, a borrowed move): the clip whole, one frame of it held (the
        /// frame the player shows: scrub its strip), or looped, for as long as the parts last.</summary>
        public readonly ComboBox UseAs = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 260, Font = Ui.Text };
        public readonly FlowLayoutPanel UseAsRow = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 34, WrapContents = false, Visible = false };
        public static readonly string[] UseAsModes = { "the whole clip", "this frame, held (scrub to choose it)", "looped" };
        public readonly Panel PickBanner = new Panel { Dock = DockStyle.Top, Height = 52, BackColor = Color.FromArgb(255, 241, 196), Visible = false };
        public readonly Label PickLabel = new Label { AutoSize = false, Dock = DockStyle.Fill, Font = Ui.BigBold, TextAlign = ContentAlignment.MiddleLeft, Padding = new Padding(10, 0, 0, 0) };
        public readonly Button PickCancel = Ui.BigButton("Cancel");
        public readonly Button PickUse = Ui.BigButton("Use this clip", Ui.Good);
        /// <summary>The move the user is choosing a clip for (pick mode), or null.</summary>
        public SlotInfo PickFor { get; private set; }
        Action afterPick;
        List<SlotInfo> moveSlots = new List<SlotInfo>();
        bool building;

        public ClipsPage(MainForm main)
        {
            this.main = main;
            BackColor = Ui.Page;
            Gallery.Cache = main.Thumbs;
            Gallery.ProjectOf = () => main.Project;

            var top = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 44, Padding = new Padding(6, 6, 6, 0), WrapContents = false };
            top.Controls.Add(Ui.Words("Find:", Ui.Big));
            top.Controls.Add(Ui.Tip(Search, "Type part of a clip's name (e.g. 5h, jump, spa)"));
            top.Controls.Add(Ui.Words("Kind:", Ui.Big));
            top.Controls.Add(Ui.Tip(Kind, "Show only one kind of clip (attacks, movement, damage ...)"));
            top.Controls.Add(UnusedOnly);
            top.Controls.Add(Ui.Tip(PlayAll, "Every card on screen plays (slower); otherwise only the card under the mouse and the selected one"));
            top.Controls.Add(Ui.Words("Cards:", Ui.Text));
            top.Controls.Add(CardSize);
            top.Controls.Add(Count);
            CardSize.Items.AddRange(new object[] { "Small", "Medium", "Large" });
            CardSize.SelectedIndex = 1;

            PickBanner.Controls.Add(PickLabel);
            var pb = new FlowLayoutPanel { Dock = DockStyle.Right, AutoSize = true, WrapContents = false, Padding = new Padding(0, 2, 6, 0) };
            pb.Controls.Add(PickUse);
            pb.Controls.Add(PickCancel);
            PickBanner.Controls.Add(pb);

            Moves.Columns.Add("Smash 4 move", 150);
            Moves.Columns.Add("Your clip", 120);
            Moves.SizeChanged += (s, e) =>
            {
                int w = Math.Max(120, Moves.ClientSize.Width - SystemInformation.VerticalScrollBarWidth - 6);
                Moves.Columns[0].Width = w * 54 / 100;
                Moves.Columns[1].Width = w - Moves.Columns[0].Width;
            };
            var movesBox = new Panel { Dock = DockStyle.Fill };
            movesBox.Controls.Add(Moves);
            movesBox.Controls.Add(MovesOpenOnly);
            movesBox.Controls.Add(new Label { Text = "Smash 4 moves - drag a clip onto one", Dock = DockStyle.Top, Height = 26, Font = Ui.BigBold, Padding = new Padding(4, 4, 0, 0) });

            var right = new Panel { Dock = DockStyle.Fill, BackColor = Ui.Page };
            var useRow = new FlowLayoutPanel { Dock = DockStyle.Bottom, Height = 54, WrapContents = false };
            useRow.Controls.Add(UseButton);
            // (its text names the move, so it is as wide as the panel, never wider: a long move name ends in "...")
            UseButton.AutoSize = false; UseButton.AutoEllipsis = true; UseButton.Height = 42;
            useRow.SizeChanged += (s, e) => UseButton.Width = Math.Max(120, useRow.ClientSize.Width - UseButton.Margin.Horizontal - 2);
            UseAs.Items.AddRange(UseAsModes);
            UseAs.SelectedIndex = 0;
            UseAsRow.Controls.Add(Ui.Words("Use as:", Ui.Text));
            UseAsRow.Controls.Add(Ui.Tip(UseAs, "This move has another part (e.g. the Stand's side, or a move borrowed from a Smash 4 fighter): your character can do the whole clip, hold one frame of it, or loop it, for as long as that part lasts"));
            right.Controls.Add(Player);
            right.Controls.Add(Info);
            right.Controls.Add(UseAsRow);
            right.Controls.Add(useRow);

            var inner = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Vertical, FixedPanel = FixedPanel.Panel2 };
            inner.Panel1.Controls.Add(Gallery);
            inner.Panel2.Controls.Add(right);
            var outer = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Vertical, FixedPanel = FixedPanel.Panel1 };
            outer.Panel1.Controls.Add(movesBox);
            outer.Panel2.Controls.Add(inner);
            Controls.Add(outer);
            Controls.Add(PickBanner);
            Controls.Add(top);
            Load += (s, e) => Layout2(outer, inner);
            SizeChanged += (s, e) => Layout2(outer, inner);

            Search.TextChanged += (s, e) => Rebuild();
            Kind.SelectedIndexChanged += (s, e) => { if (!building) Rebuild(); };
            UnusedOnly.CheckedChanged += (s, e) => Rebuild();
            PlayAll.CheckedChanged += (s, e) => { Gallery.PlayAll = PlayAll.Checked; Gallery.Invalidate(); };
            CardSize.SelectedIndexChanged += (s, e) => { Gallery.ThumbSize = new[] { 110, 150, 200 }[Math.Max(0, CardSize.SelectedIndex)]; main.Thumbs.Drop(Gallery); Gallery.SetItems(Gallery.Items.ToList()); };
            Gallery.SelectedChanged += (s, e) => ShowSelected();
            Gallery.Activated += (s, e) => UseSelected();
            UseButton.Click += (s, e) => UseSelected();
            PickUse.Click += (s, e) => UseSelected();
            PickCancel.Click += (s, e) => EndPick(false);
            MovesOpenOnly.CheckedChanged += (s, e) => FillMoves();
            Moves.SelectedIndexChanged += (s, e) => UpdateUseButton();
            UseAs.SelectedIndexChanged += (s, e) => { if (UseAs.SelectedIndex == 1) Player.Paused = true; };
            Moves.DragEnter += (s, e) => e.Effect = e.Data.GetDataPresent(ClipGallery.DragFormat) ? DragDropEffects.Copy : DragDropEffects.None;
            Moves.DragOver += (s, e) =>
            {
                if (!e.Data.GetDataPresent(ClipGallery.DragFormat)) { e.Effect = DragDropEffects.None; return; }
                var it = Moves.GetItemAt(Moves.PointToClient(new Point(e.X, e.Y)).X, Moves.PointToClient(new Point(e.X, e.Y)).Y);
                e.Effect = it != null ? DragDropEffects.Copy : DragDropEffects.None;
                if (it != null && !it.Selected) { it.Selected = true; it.Focused = true; }
            };
            Moves.DragDrop += (s, e) =>
            {
                var pt = Moves.PointToClient(new Point(e.X, e.Y));
                var it = Moves.GetItemAt(pt.X, pt.Y);
                var text = e.Data.GetData(ClipGallery.DragFormat) as string;
                if (it != null && text != null) DropClip((SlotInfo)it.Tag, text);
            };
        }

        void Layout2(SplitContainer outer, SplitContainer inner)
        {
            try
            {
                outer.SplitterDistance = Math.Max(200, Math.Min(400, Width * 23 / 100));
                int rw = Math.Max(300, Math.Min(520, (Width - outer.SplitterDistance) * 2 / 5));
                inner.SplitterDistance = Math.Max(200, inner.Width - rw);
            }
            catch (Exception) { }
        }

        /// <summary>Fills the gallery from the project's clips (the search, kind and "not used" filters applied).</summary>
        public void Rebuild()
        {
            var p = main.Project;
            var facts = main.ClipFactsList();
            var rules = main.Rules;
            building = true;
            string k = Kind.SelectedItem as string;
            Kind.Items.Clear();
            Kind.Items.Add("All kinds");
            foreach (var label in facts.Where(f => !f.Skip).Select(f => f.KindLabel).Distinct().OrderBy(x => x)) Kind.Items.Add(label);
            Kind.SelectedItem = k != null && Kind.Items.Contains(k) ? k : "All kinds";
            building = false;
            var used = main.UsedBy();
            string q = Search.Text.Trim().ToLowerInvariant();
            string kind = Kind.SelectedItem as string;
            var cards = new List<ClipCard>();
            foreach (var f in facts)
            {
                if (f.Skip && (kind == null || kind == "All kinds")) continue;
                if (kind != null && kind != "All kinds" && f.KindLabel != kind) continue;
                if (q.Length > 0 && f.Raw.ToLowerInvariant().IndexOf(q, StringComparison.Ordinal) < 0 && (f.Label ?? "").ToLowerInvariant().IndexOf(q, StringComparison.Ordinal) < 0) continue;
                string u;
                used.TryGetValue(f.Source + "|" + f.Clip, out u);
                if (UnusedOnly.Checked && !string.IsNullOrEmpty(u)) continue;
                int poster = f.FirstHit.HasValue ? (int)Math.Round(f.FirstHit.Value) : f.Frames / 2;
                cards.Add(new ClipCard { Facts = f, Title = f.Label != f.Name ? f.Label : f.Name, UsedBy = u ?? "", Poster = Math.Max(0, Math.Min(f.Frames - 1, poster)),
                                         Samples = ThumbCache.Samples(f.Frames, 24) });
            }
            // attacks first, then grabs, specials ... (the kinds' usual ids; others after them by name), each by name
            cards = cards.Select((c, i) => new { c, i }).OrderBy(x => KindRank(x.c.Facts.Kind)).ThenBy(x => x.c.Facts.KindLabel, StringComparer.Ordinal)
                         .ThenBy(x => x.c.Facts.Raw, StringComparer.Ordinal).Select(x => x.c).ToList();
            Gallery.SetItems(cards);
            Gallery.Empty = p.Mapping.Sources.Count == 0 ? "No clips yet: choose your clips folder on the Start tab." : "No clip fits the search.";
            int hidden = facts.Count(f => f.Skip);
            Count.Text = cards.Count + " of " + facts.Count + " clips" + (hidden > 0 && (kind == null || kind == "All kinds") ? " (" + hidden + " faces / cutscenes hidden)" : "");
            FillMoves();
            ShowSelected();
        }

        static readonly string[] KindOrder = { "attack", "throw", "special", "super", "guard", "movement", "damage", "taunt", "win" };
        static int KindRank(string kind) { int i = Array.IndexOf(KindOrder, kind); return i < 0 ? KindOrder.Length : i; }

        public void FillMoves()
        {
            var p = main.Project;
            var keep = Moves.SelectedItems.Count > 0 ? ((SlotInfo)Moves.SelectedItems[0].Tag).Id : PickFor != null ? PickFor.Id : null;
            Moves.BeginUpdate();
            Moves.Items.Clear();
            moveSlots = MainForm.FriendlyOrder(p.AllSlots());
            foreach (var s in moveSlots)
            {
                var e = p.Mapping.Slot(s.Folder, s.Key);
                bool decided = e != null && e.Use != null;
                if (MovesOpenOnly.Checked && decided && (PickFor == null || PickFor.Id != s.Id)) continue;
                var it = new ListViewItem(MainForm.MoveName(s)) { Tag = s, UseItemStyleForSubItems = false };
                bool sug = !decided && e != null && e.Auto != null && e.Auto.Use == "source" && e.Auto.Status == AutoPick.Suggested;
                var sub = it.SubItems.Add(decided ? MainForm.ClipText(p, e) : sug ? "suggested: " + string.Join(" + ", e.Auto.Clips.Select(c => MainForm.ClipLabel(p, c.Source, c.Clip))) : "");
                it.BackColor = !decided ? Color.FromArgb(255, 236, 236) : e.Use == "source" ? Color.FromArgb(228, 246, 232) : e.Use == "inherit" ? Color.FromArgb(224, 244, 245) : Color.FromArgb(236, 240, 247);
                sub.BackColor = it.BackColor;
                sub.ForeColor = decided ? Color.Black : Ui.Muted;
                it.ToolTipText = it.Text + "  (" + s.Id + ")" + (sub.Text.Length > 0 ? "\n" + sub.Text : "");
                Moves.Items.Add(it);
                if (s.Id == keep) { it.Selected = true; it.Focused = true; }
            }
            Moves.EndUpdate();
            if (Moves.SelectedItems.Count > 0) Moves.SelectedItems[0].EnsureVisible();
            UpdateUseButton();
        }

        public SlotInfo SelectedMove { get { return Moves.SelectedItems.Count > 0 ? (SlotInfo)Moves.SelectedItems[0].Tag : null; } }

        public void SelectMove(SlotInfo s)
        {
            foreach (ListViewItem it in Moves.Items)
                if (((SlotInfo)it.Tag).Id == s.Id) { it.Selected = true; it.Focused = true; it.EnsureVisible(); return; }
        }

        void UpdateUseButton()
        {
            var s = PickFor ?? SelectedMove;
            UseButton.Enabled = Gallery.Selected != null && s != null;
            UseButton.Text = s == null ? "Use this clip (pick a Smash 4 move on the left)" : "Use this clip for " + MainForm.MoveName(s);
            PickUse.Enabled = Gallery.Selected != null;
            UseAsRow.Visible = HasParts(s);
        }

        void ShowSelected()
        {
            var c = Gallery.Selected;
            if (c == null)
            {
                Player.SetClip(main.Project, null, null, "Pick a clip to see it big");
                Info.Text = "Click a card to see it here. Hover a card to play it.";
            }
            else
            {
                Player.SetClip(main.Project, c.Source, c.Clip, c.Title + "   (" + c.Facts.Raw + ")");
                Player.Paused = false;
                Info.Text = c.Facts.KindLabel + ": " + c.Facts.Summary + "." + (c.UsedBy.Length > 0 ? "\nUsed for: " + c.UsedBy : "\nNot used yet.") +
                            "\nDrag the card onto a Smash 4 move on the left, or pick a move and press the button below.";
            }
            UpdateUseButton();
        }

        void UseSelected()
        {
            var c = Gallery.Selected;
            var s = PickFor ?? SelectedMove;
            if (c == null) return;
            if (s == null) { main.Warn("First pick the Smash 4 move on the left that this clip is for (or drag the card onto it)."); return; }
            int mode = HasParts(s) ? Math.Max(0, UseAs.SelectedIndex) : 0;
            Assign(s, c.Source, c.Clip, mode == 1 ? "hold" : mode == 2 ? "loop" : null, (int)Math.Max(0, Player.Frame));
        }

        /// <summary>Whether a move has parts (its own, or its suggestion's).</summary>
        public bool HasParts(SlotInfo s)
        {
            if (s == null) return false;
            var e = main.Project.Mapping.Slot(s.Folder, s.Key);
            return e != null && (e.Parts.Count > 0 || e.Auto != null && e.Auto.Parts.Count > 0);
        }

        /// <summary>A card dropped on a move ("source\nclip").</summary>
        public void DropClip(SlotInfo s, string data)
        {
            var parts = data.Split('\n');
            if (parts.Length == 2) Assign(s, parts[0], parts[1]);
        }

        public void Assign(SlotInfo s, string source, string clip) { Assign(s, source, clip, null, 0); }

        /// <summary>`how`: null (the whole clip), "hold" (clip frame `frame` held) or "loop" (AutoMap.UseClip).</summary>
        public void Assign(SlotInfo s, string source, string clip, string how, int frame)
        {
            AutoMap.UseClip(main.Project, s, source, clip, how, frame);
            var f = main.ClipFactsList().FirstOrDefault(x => x.Source == source && x.Clip == clip);
            string what = (f != null ? f.Raw : clip) + (how == "hold" ? " (frame " + frame + " held)" : how == "loop" ? " (looped)" : "");
            main.Changed("Use " + what + " for " + MainForm.MoveName(s));
            main.SetStatus("Your clip " + what + " is now the " + MainForm.MoveName(s) + ". (Ctrl+Z undoes it.)");
            if (PickFor != null) EndPick(true);
        }

        /// <summary>Pick mode: choose a clip for one move; `after` runs when it is chosen (or cancelled).</summary>
        public void StartPick(SlotInfo s, Action after)
        {
            PickFor = s;
            afterPick = after;
            PickLabel.Text = "Choose your clip for: " + MainForm.MoveName(s) + "  - click a card, then \"Use this clip\" (or double-click it).";
            PickBanner.Visible = true;
            FillMoves();
            SelectMove(s);
            var e = main.Project.Mapping.Slot(s.Folder, s.Key);
            var first = e == null ? null : e.Use == "source" && e.Pieces.Count > 0 ? e.Pieces[0] : e.Auto != null && e.Auto.Clips.Count > 0 ? e.Auto.Clips[0] : null;
            if (first != null) Gallery.Select(first.Source, first.Clip);
            UpdateUseButton();
        }

        public void EndPick(bool picked)
        {
            PickFor = null;
            PickBanner.Visible = false;
            var a = afterPick;
            afterPick = null;
            UpdateUseButton();
            if (a != null) a();
        }

        public void Tick(double seconds)
        {
            Gallery.Tick(seconds);
            Player.Tick(seconds);
        }
    }
}
