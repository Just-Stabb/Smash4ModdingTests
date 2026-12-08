using Sm4shCommand.Nodes;
using System.Windows.Forms;

namespace Sm4shCommand.GUI
{
    public partial class CodeEditor : TabPage
    {
        public CodeEditor(ScriptNode node)
        {
            InitializeComponent();
            foreach (var pair in node.Scripts)
            {
                TabPage p = new TabPage(pair.Key);
                p.Controls.Add(new ITS_EDITOR(pair.Value) { Dock = DockStyle.Fill });
                tabControl1.TabPages.Add(p);
            }
        }
        public CodeEditor(ScriptNode node, string[] autocomplete)
        {
            InitializeComponent();
            foreach (var pair in node.Scripts)
            {
                if (pair.Value is SALT.Moveset.MSC.MSCScript)
                {
                    TabPage p = new TabPage(pair.Key);
                    p.Controls.Add(new ITS_EDITOR((SALT.Moveset.MSC.MSCScript)pair.Value,false) { Dock = DockStyle.Fill });
                    tabControl1.TabPages.Add(p);

                    p = new TabPage(pair.Key);
                    p.Controls.Add(new ITS_EDITOR((SALT.Moveset.MSC.MSCScript)pair.Value, true) { Dock = DockStyle.Fill });
                    tabControl1.TabPages.Add(p);
                }
                else
                {
                    TabPage p = new TabPage(pair.Key);
                    p.Controls.Add(new ITS_EDITOR((SALT.Moveset.AnimCMD.ACMDScript)pair.Value) { Dock = DockStyle.Fill });
                    tabControl1.TabPages.Add(p);
                }
            }
        }

        // ---- v1.7.42: "(no script)" tabs: a file that has no script for the hash -----------------------------------------

        /// <summary>A "(no script)" tab's title: the file's kind and this.</summary>
        public const string NoScriptSuffix = " (no script)";

        /// <summary>A "(no script)" tab asks for its script: (this page, the file's kind, the tab's editor, typed: true when
        /// it came from typing in the tab, false for Create Script). The main window puts the editor's script in the file
        /// and calls <see cref="Promote"/>.</summary>
        public event System.Action<CodeEditor, string, ITS_EDITOR, bool> CreateRequested;

        /// <summary>The script hash the tab shows.</summary>
        public uint Crc { get; private set; }

        /// <summary>The ACMD editor with "(no script)" tabs for the files (kinds) that have no script for the hash: each an
        /// empty editor (its script not in any file) under a line that says so; typing in it, its link or right-click >
        /// Create Script raise <see cref="CreateRequested"/>. The tabs in the files' order (as the existing ones: by name).</summary>
        public CodeEditor(ScriptNode node, string[] autocomplete, System.Collections.Generic.IEnumerable<string> missing) : this(node, autocomplete)
        {
            Crc = node.Identifier;
            foreach (var kind in missing)
                AddPlaceholder(kind, autocomplete);
            var pages = new System.Collections.Generic.List<TabPage>();
            foreach (TabPage p in tabControl1.TabPages) pages.Add(p);
            pages.Sort((a, b) => string.CompareOrdinal(KindOf(a), KindOf(b)));
            tabControl1.TabPages.Clear();
            foreach (var p in pages) tabControl1.TabPages.Add(p);
        }

        /// <summary>The file kind of a tab: its title, without " (no script)".</summary>
        public static string KindOf(TabPage p)
        {
            return p.Tag is string ? (string)p.Tag : p.Text;
        }

        /// <summary>Whether a tab is a "(no script)" tab (its file has no script for the hash yet).</summary>
        public static bool IsPlaceholder(TabPage p) { return p != null && p.Tag is string; }

        /// <summary>The selected tab when it is a "(no script)" one, else null.</summary>
        public TabPage SelectedPlaceholder { get { return IsPlaceholder(tabControl1.SelectedTab) ? tabControl1.SelectedTab : null; } }

        /// <summary>The "(no script)" tabs' kinds.</summary>
        public System.Collections.Generic.List<string> PlaceholderKinds
        {
            get
            {
                var l = new System.Collections.Generic.List<string>();
                foreach (TabPage p in tabControl1.TabPages) if (IsPlaceholder(p)) l.Add((string)p.Tag);
                return l;
            }
        }

        void AddPlaceholder(string kind, string[] autocomplete)
        {
            var script = SALT.Moveset.AnimCMD.ACMDScript.CreateEmpty(Crc);
            var box = new ITS_EDITOR(script, autocomplete) { Dock = DockStyle.Fill };
            box.Text = "";
            box.IsChanged = false;
            box.ClearUndo();
            var page = new TabPage(kind + NoScriptSuffix) { Tag = kind, ToolTipText = "No " + kind + " script for this hash yet: type here to make one." };
            string file = kind == "Script" ? "the file" : kind + ".bin";
            var banner = new LinkLabel
            {
                Dock = DockStyle.Top, AutoSize = false, Height = 34, Padding = new Padding(4, 2, 4, 2),
                BackColor = System.Drawing.Color.FromArgb(255, 250, 225), ForeColor = System.Drawing.Color.DimGray,
                Text = "No " + (kind == "Script" ? "" : kind + " ") + "script for this hash (0x" + Crc.ToString("X8") + ") in " + file + ". " +
                       "Type below, or click here (or right-click > Create Script), to make one: a new entry for the hash in " + file +
                       ", written when you save. Left empty, nothing is written.",
            };
            banner.LinkArea = new LinkArea(banner.Text.IndexOf("click here"), "click here".Length);
            banner.LinkClicked += (o, e) => Request(page, false);
            page.Controls.Add(box);         // Controls[0]: the editor (as on every script tab)
            page.Controls.Add(banner);
            var create = new ToolStripMenuItem("Create Script", null, (o, e) => Request(page, false))
            {
                ToolTipText = "Give the hash a " + kind + " script in " + file + " (written when you save)",
            };
            if (box.ContextMenuStrip != null)
            {
                box.ContextMenuStrip.Items.Insert(0, create);
                box.ContextMenuStrip.Items.Insert(1, new ToolStripSeparator() { Tag = create });
            }
            box.TextChanged += (o, e) => { if (IsPlaceholder(page) && box.IsChanged && box.Text.Trim().Length > 0) Request(page, true); };
            tabControl1.TabPages.Add(page);
        }

        /// <summary>Asks for a "(no script)" tab's script (Create Script on the selected one when page is null).</summary>
        public void Request(TabPage page, bool typed)
        {
            page = page ?? SelectedPlaceholder;
            if (!IsPlaceholder(page) || CreateRequested == null) return;
            var box = page.Controls.Count > 0 ? page.Controls[0] as ITS_EDITOR : null;
            if (box != null) CreateRequested(this, (string)page.Tag, box, typed);
        }

        /// <summary>The "(no script)" tab of the kind made a script tab: its title the kind, the line and Create Script gone.</summary>
        public void Promote(string kind)
        {
            foreach (TabPage p in tabControl1.TabPages)
                if (IsPlaceholder(p) && (string)p.Tag == kind)
                {
                    p.Tag = null;
                    p.Text = kind;
                    p.ToolTipText = "";
                    for (int i = p.Controls.Count - 1; i >= 1; i--) p.Controls.RemoveAt(i);
                    var box = p.Controls[0] as ITS_EDITOR;
                    if (box != null && box.ContextMenuStrip != null)
                        for (int i = box.ContextMenuStrip.Items.Count - 1; i >= 0; i--)
                        {
                            var it = box.ContextMenuStrip.Items[i];
                            if (it.Text == "Create Script" || it.Tag is ToolStripMenuItem) box.ContextMenuStrip.Items.RemoveAt(i);
                        }
                }
        }

        /// <summary>The editors on the tabs (one per script file).</summary>
        public System.Collections.Generic.IEnumerable<ITS_EDITOR> Editors
        {
            get
            {
                foreach (TabPage p in tabControl1.TabPages)
                    if (p.Controls.Count > 0 && p.Controls[0] is ITS_EDITOR)
                        yield return (ITS_EDITOR)p.Controls[0];
            }
        }

        /// <summary>v1.7.2: the script files' tab strip (its right-click menu adds / removes a file's script).</summary>
        public TabControl Tabs { get { return tabControl1; } }

        /// <summary>v1.7.2: shows the tab of a script file ("effect", ...) when it has one.</summary>
        public void SelectTab(string key)
        {
            foreach (TabPage p in tabControl1.TabPages)
                if (p.Text == key) { tabControl1.SelectedTab = p; return; }
        }

        /// <summary>The editor on the tab for the given script file ("game", "effect", ..), or null.</summary>
        public ITS_EDITOR EditorFor(string key)
        {
            foreach (TabPage p in tabControl1.TabPages)
                if (p.Text == key && p.Controls.Count > 0)
                    return p.Controls[0] as ITS_EDITOR;
            return null;
        }
    }
}
