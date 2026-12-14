using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.Linq;
using System.Reflection;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using FastColoredTextBoxNS;
using SALT.Moveset.AnimCMD;

namespace MovesetMapper.Gui
{
    /// <summary>
    /// (v0.4.0) A view's frame controls as Sm4shCommand's Hitbox Viewer lays them out under its view: "&lt;", the slider,
    /// "&gt;" (and Left / Right on the slider: one frame), then the frame counter: the real frame (1-based: the in-game
    /// frame at 60 a second, the number FRAME() and the Hitbox Viewer's "frame" count) of how many, and the animation frame
    /// it shows. Both numbers are boxes: type either one (Enter or leaving the box) to go there.
    /// </summary>
    public class FrameBar : UserControl
    {
        public readonly Button Prev = new Button { Text = "<", Width = 26, Height = 24 }, Next = new Button { Text = ">", Width = 26, Height = 24 };
        public readonly TrackBar Slider = new TrackBar { Minimum = 1, Maximum = 1, TickStyle = TickStyle.None, AutoSize = false, Height = 24, Dock = DockStyle.Fill, SmallChange = 1, LargeChange = 5 };
        public readonly NumericUpDown FrameBox = new NumericUpDown { Width = 50, Minimum = 1, Maximum = 1 };
        public readonly NumericUpDown AnimBox = new NumericUpDown { Width = 60, Minimum = 0, Maximum = 100000, DecimalPlaces = 2, Increment = 1 };
        public readonly Label OfLabel = new Label { AutoSize = true, Padding = new Padding(0, 6, 0, 0) };
        public readonly Label AnimLabel = new Label { AutoSize = true, Padding = new Padding(4, 6, 0, 0), Text = "anim" };
        /// <summary>A real frame (1-based) was picked: the slider, the arrows or the frame box.</summary>
        public event Action<int> FrameChosen;
        /// <summary>An animation frame was typed (in the bar's own numbering: see AnimLabel).</summary>
        public event Action<double> AnimChosen;
        bool filling;

        public FrameBar()
        {
            Height = 30;
            // as the Hitbox Viewer's bar: "<", ">" and the slider, the counter on the right
            var right = new FlowLayoutPanel { Dock = DockStyle.Right, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink, WrapContents = false,
                                              Padding = new Padding(0), Margin = new Padding(0) };
            var frameLabel = new Label { Text = "frame", AutoSize = true, Padding = new Padding(2, 6, 0, 0) };
            right.Controls.AddRange(new Control[] { frameLabel, FrameBox, OfLabel, AnimLabel, AnimBox });
            Prev.Dock = DockStyle.Left;
            Next.Dock = DockStyle.Left;
            Slider.Dock = DockStyle.Fill;
            Controls.Add(Slider);
            Controls.Add(right);
            Controls.Add(Next);
            Controls.Add(Prev);
            var tips = new ToolTip { AutoPopDelay = 20000 };
            tips.SetToolTip(FrameBox, "The real frame: the in-game frame at 60 a second (1 = the move's first), as Sm4shCommand counts it (FRAME(n), " +
                                      "the Hitbox Viewer's \"frame\"). Type one to go there.");
            tips.SetToolTip(Slider, "The real frames (Left / Right: one frame)");
            Prev.Click += (s, e) => Choose(Slider.Value - 1);
            Next.Click += (s, e) => Choose(Slider.Value + 1);
            Slider.ValueChanged += (s, e) => { if (!filling) Choose(Slider.Value); };
            FrameBox.ValueChanged += (s, e) => { if (!filling) Choose((int)FrameBox.Value); };
            AnimBox.ValueChanged += (s, e) => { if (!filling && AnimChosen != null) AnimChosen((double)AnimBox.Value); };
            FrameBox.KeyDown += (s, e) => { if (e.KeyCode == Keys.Enter) { FrameBox.Validate(); e.SuppressKeyPress = true; } };
            AnimBox.KeyDown += (s, e) => { if (e.KeyCode == Keys.Enter) { AnimBox.Validate(); e.SuppressKeyPress = true; } };
        }

        void Choose(int real)
        {
            real = Math.Max(1, Math.Min(Slider.Maximum, real));
            if (FrameChosen != null) FrameChosen(real);
        }

        /// <summary>Shows a real frame (1-based) of `total` and the animation frame it shows (anim: in the bar's numbering).</summary>
        public void Show(int real, int total, double anim, double animMax)
        {
            filling = true;
            try
            {
                total = Math.Max(1, total);
                real = Math.Max(1, Math.Min(total, real));
                if (Slider.Maximum != total) { Slider.Minimum = 1; Slider.Maximum = total; }
                Slider.Value = real;
                FrameBox.Maximum = total;
                FrameBox.Value = real;
                OfLabel.Text = "/ " + total;
                AnimBox.Maximum = (decimal)Math.Max(1, animMax);
                AnimBox.Value = (decimal)Math.Max((double)AnimBox.Minimum, Math.Min(Math.Max(1, animMax), Math.Round(anim, 2)));
            }
            finally { filling = false; }
        }

        /// <summary>The counter as one line (the tests): "frame R / N, anim A".</summary>
        public string Counter
        {
            get { return string.Format(CultureInfo.InvariantCulture, "frame {0} / {1}, {2} {3:0.##}", FrameBox.Value, Slider.Maximum, AnimLabel.Tag as string ?? AnimLabel.Text, (double)AnimBox.Value); }
        }
    }

    /// <summary>
    /// (v0.4.0) A base slot's ACMD script, read only, as Sm4shCommand's editor shows it: its own text box (ITS_EDITOR: the
    /// same text, syntax colours and tooltips) with the commands the shown frame has reached marked: the block from the last
    /// FRAME / WAIT that has fired to the next one. Clicking a line raises LineClicked with its game frame (to go there).
    /// The Mapper never writes a script: the box can't be edited and its edit menu is left out. Where Sm4shCommand's box
    /// can't be made (Mono: FastColoredTextBox calls Windows for the platform), the same text in a read-only box coloured
    /// by the editor's own rules (Native false).
    /// </summary>
    public class ScriptView : UserControl
    {
        /// <summary>The game frame (0-based) each line runs on (BaseFighter.LineFrames); null: not timed.</summary>
        public int[] LineFrames;
        /// <summary>The run's length in game frames (lines timed past it are never reached).</summary>
        public int RunLength = int.MaxValue;
        /// <summary>The marked block's first and last lines (-1: none).</summary>
        public int MarkFrom = -1, MarkTo = -1;
        public event Action<int> LineClicked;
        public readonly bool HasScript;
        /// <summary>Sm4shCommand's own editor (false: the stand-in box).</summary>
        public readonly bool Native;
        readonly NativeView native;
        readonly ScriptLines plain;
        readonly string[] lines;
        static bool? canNative;

        /// <summary>Whether Sm4shCommand's editor (FastColoredTextBox) can be made here.</summary>
        public static bool CanNative
        {
            get
            {
                if (!canNative.HasValue)
                {
                    try { System.Runtime.CompilerServices.RuntimeHelpers.RunClassConstructor(typeof(SyntaxHighlighter).TypeHandle); canNative = true; }
                    catch (Exception) { canNative = false; }
                }
                return canNative.Value;
            }
        }

        public ScriptView(ACMDScript script, string none)
        {
            HasScript = script != null;
            string text = "// " + none;
            if (HasScript) { try { text = Sm4shCommand.Classes.ScriptComments.TextFor(script); } catch (Exception) { text = script.Deserialize(); } }
            if (CanNative)
            {
                try
                {
                    native = new NativeView(script) { Dock = DockStyle.Fill };
                    if (!HasScript) native.Text = text;
                    native.ClearUndo();
                    native.MouseClick += (s, e) => { if (e.Button == MouseButtons.Left) ClickLine(native.PointToPlace(e.Location).iLine); };
                    Controls.Add(native);
                    Native = true;
                }
                catch (Exception) { native = null; }
            }
            if (native == null)
            {
                plain = new ScriptLines(text) { Dock = DockStyle.Fill };
                plain.LineClicked += ClickLine;
                Controls.Add(plain);
            }
            lines = (native != null ? native.Text : text).Replace("\r\n", "\n").Split('\n');
        }

        /// <summary>The text's lines (as shown).</summary>
        public IList<string> Lines { get { return lines; } }
        public int LinesCount { get { return lines.Length; } }
        public bool ReadOnly { get { return native != null ? native.ReadOnly : true; } }
        public override string Text { get { return string.Join("\n", lines); } set { } }

        /// <summary>A line clicked: its game frame, if the run reaches it (LineClicked).</summary>
        public void ClickLine(int line)
        {
            if (LineFrames == null || LineClicked == null) return;
            if (line >= 0 && line < LineFrames.Length && LineFrames[line] < RunLength) LineClicked(LineFrames[line]);
        }

        /// <summary>Marks what game frame `game` (0-based) has run: from the last timer line reached to the line before the
        /// next timer that hasn't fired (the commands of that block run on or before this frame).</summary>
        public void ShowFrame(int game)
        {
            if (LineFrames == null || LinesCount == 0 || !HasScript) return;
            int last = -1;
            for (int i = 0; i < LineFrames.Length && i < LinesCount; i++) if (LineFrames[i] <= game) last = i;
            int from = last, to = last;
            if (last >= 0)
            {
                // back to the block's timer line, on to the line before the next line not reached yet
                while (from > 0 && LineFrames[from - 1] == LineFrames[last] && !IsTimer(from)) from--;
                while (to + 1 < LinesCount && to + 1 < LineFrames.Length && LineFrames[to + 1] <= game) to++;
            }
            if (from == MarkFrom && to == MarkTo) return;
            MarkFrom = from; MarkTo = to;
            if (native != null) native.Mark(from, to);
            else plain.Mark(from, to);
        }

        bool IsTimer(int line)
        {
            var t = lines[line].TrimStart();
            return t.StartsWith("FRAME", StringComparison.OrdinalIgnoreCase) || t.StartsWith("WAIT", StringComparison.OrdinalIgnoreCase);
        }

        /// <summary>The marked lines' text (the tests).</summary>
        public string MarkedText
        {
            get { return MarkFrom < 0 ? "" : string.Join("\n", Enumerable.Range(MarkFrom, MarkTo - MarkFrom + 1).Select(i => lines[i].Trim())); }
        }

        public static readonly Color MarkColor = Color.FromArgb(255, 236, 160);

        /// <summary>The stand-in box: the script's lines drawn in Sm4shCommand's editor's font and colours (ITS_EDITOR's
        /// TextChanged rules: comments dark green, JUMP / CALL targets dark blue underlined, if / else blue, hex dark cyan,
        /// numbers red, strings chocolate), the marked block's background yellow, read only; a click raises LineClicked;
        /// Copy / Select all on its menu copy the text.</summary>
        public class ScriptLines : ScrollableControl
        {
            readonly string[] lines;
            readonly List<Tuple<int, int, Color, bool>>[] spans;
            int from = -1, to = -1;
            readonly Font font = new Font(FontFamily.GenericMonospace, 9.75f);
            readonly Font under;
            public event Action<int> LineClicked;
            int lineH = 15;

            public ScriptLines(string text)
            {
                DoubleBuffered = true;
                SetStyle(ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
                BackColor = Color.White;
                AutoScroll = true;
                under = new Font(font, FontStyle.Underline);
                lines = (text ?? "").Replace("\r\n", "\n").Split('\n');
                spans = lines.Select(Spans).ToArray();
                using (var g = CreateGraphics()) lineH = Math.Max(12, (int)Math.Ceiling(font.GetHeight(g)) + 1);
                int w = 0;
                using (var g = CreateGraphics()) foreach (var l in lines.Take(2000)) w = Math.Max(w, (int)g.MeasureString(l, font).Width + 40);
                AutoScrollMinSize = new Size(w, lines.Length * lineH + 4);
                var menu = new ContextMenuStrip();
                menu.Items.Add("Copy", null, (s, e) => { try { Clipboard.SetText(string.Join(Environment.NewLine, lines)); } catch (Exception) { } });
                menu.Items.Add("Select all", null, (s, e) => { try { Clipboard.SetText(string.Join(Environment.NewLine, lines)); } catch (Exception) { } });
                ContextMenuStrip = menu;
            }

            /// <summary>One line's coloured spans: (start, length, colour, underlined), the later rules over the earlier, as
            /// ITS_EDITOR applies them (the first style set on a character wins there: here the rules run in its order and a
            /// character keeps its first colour).</summary>
            static List<Tuple<int, int, Color, bool>> Spans(string l)
            {
                var col = new Color?[l.Length];
                var und = new bool[l.Length];
                Action<string, Color, RegexOptions, bool> rule = (rx, c, o, u) =>
                {
                    foreach (Match m in Regex.Matches(l, rx, o))
                        for (int i = m.Index; i < m.Index + m.Length; i++) if (!col[i].HasValue) { col[i] = c; und[i] = u; }
                };
                rule(@"//.*$", Color.DarkGreen, RegexOptions.None, false);
                rule(@"(?<=\b(?:JUMP|CALL)\s*\(\s*(?:Hash\s*=\s*)?)0x[0-9A-Fa-f]+", Color.DarkBlue, RegexOptions.IgnoreCase, true);
                rule(@"\b(if|else|try|catch)\b", Color.Blue, RegexOptions.None, false);
                rule(@"0x[^\)\s,\r\n]+", Color.DarkCyan, RegexOptions.None, false);
                rule(@"\b(?:[0-9]*\.)?[0-9]+\b", Color.Red, RegexOptions.None, false);
                rule("\"(\\.|[^\"])*\"", Color.Chocolate, RegexOptions.None, false);
                var o = new List<Tuple<int, int, Color, bool>>();
                for (int i = 0; i < l.Length; )
                {
                    int j = i;
                    while (j + 1 < l.Length && col[j + 1] == col[i] && und[j + 1] == und[i]) j++;
                    o.Add(Tuple.Create(i, j - i + 1, col[i] ?? Color.Black, und[i]));
                    i = j + 1;
                }
                return o;
            }

            public void Mark(int a, int b)
            {
                from = a; to = b;
                if (a >= 0)
                {
                    int y = a * lineH, top = -AutoScrollPosition.Y;
                    if (y < top || (b + 1) * lineH > top + ClientSize.Height) AutoScrollPosition = new Point(-AutoScrollPosition.X, Math.Max(0, y - lineH));
                }
                Invalidate();
            }

            protected override void OnPaint(PaintEventArgs e)
            {
                var g = e.Graphics;
                g.Clear(BackColor);
                g.TranslateTransform(AutoScrollPosition.X, AutoScrollPosition.Y);
                int first = Math.Max(0, -AutoScrollPosition.Y / lineH), last = Math.Min(lines.Length - 1, first + ClientSize.Height / lineH + 1);
                var fmt = StringFormat.GenericTypographic;
                fmt.FormatFlags |= StringFormatFlags.MeasureTrailingSpaces;
                using (var mk = new SolidBrush(MarkColor))
                    for (int i = first; i <= last; i++)
                    {
                        int y = 2 + i * lineH;
                        if (from >= 0 && i >= from && i <= to) g.FillRectangle(mk, 0, y, Math.Max(ClientSize.Width, AutoScrollMinSize.Width), lineH);
                        float x = 4;
                        foreach (var sp in spans[i])
                        {
                            string t = lines[i].Substring(sp.Item1, sp.Item2);
                            var f = sp.Item4 ? under : font;
                            using (var b = new SolidBrush(sp.Item3)) g.DrawString(t, f, b, x, y, fmt);
                            x += g.MeasureString(t, f, int.MaxValue, fmt).Width;
                        }
                    }
            }

            protected override void OnMouseDown(MouseEventArgs e)
            {
                Focus();
                base.OnMouseDown(e);
                if (e.Button != MouseButtons.Left) return;
                int line = (e.Y - AutoScrollPosition.Y - 2) / lineH;
                if (line >= 0 && line < lines.Length && LineClicked != null) LineClicked(line);
            }
        }

        /// <summary>Sm4shCommand's own editor, read only, its tooltips without the parts that need its main window.</summary>
        class NativeView : Sm4shCommand.ITS_EDITOR
        {
            readonly MarkerStyle mark = new MarkerStyle(new SolidBrush(Color.FromArgb(110, 255, 214, 90)));

            public NativeView(ACMDScript script) : base(script != null ? (SALT.Moveset.IScript)script : new ACMDScript(0))
            {
                ReadOnly = true;
                AddStyle(mark);
                // Sm4shCommand's tooltip handler names a JUMP / CALL target through its Runtime (which starts its main
                // window): the tooltips without that part (a link's hash is shown as it is)
                try
                {
                    var own = typeof(Sm4shCommand.ITS_EDITOR).GetMethod("Editor_ToolTipNeeded", BindingFlags.NonPublic | BindingFlags.Instance);
                    var linkAt = typeof(Sm4shCommand.ITS_EDITOR).GetMethod("LinkAt", BindingFlags.NonPublic | BindingFlags.Instance);
                    if (own != null)
                    {
                        var d = (EventHandler<ToolTipNeededEventArgs>)Delegate.CreateDelegate(typeof(EventHandler<ToolTipNeededEventArgs>), this, own);
                        ToolTipNeeded -= d;
                        ToolTipNeeded += (s, e) =>
                        {
                            object link = linkAt != null ? linkAt.Invoke(this, new object[] { e.Place }) : null;
                            if (link != null) { e.ToolTipTitle = "Script " + link; e.ToolTipText = "Another script of the fighter (open it in Sm4shCommand)."; return; }
                            try { d(s, e); } catch (Exception) { }
                        };
                    }
                }
                catch (Exception) { }
                var menu = new ContextMenuStrip();
                menu.Items.Add("Copy", null, (s, e) => Copy());
                menu.Items.Add("Select all", null, (s, e) => SelectAll());
                ContextMenuStrip = menu;
            }

            public void Mark(int from, int to)
            {
                Range.ClearStyle(mark);
                if (from >= 0)
                {
                    new Range(this, new Place(0, from), new Place(GetLineLength(to), to)).SetStyle(mark);
                    try { DoRangeVisible(new Range(this, new Place(0, from), new Place(0, from))); } catch (Exception) { }
                }
                Invalidate();
            }
        }
    }
}
