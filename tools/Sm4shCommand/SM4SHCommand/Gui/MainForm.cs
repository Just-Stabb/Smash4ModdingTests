using Sm4shCommand.GUI;
using Sm4shCommand.Nodes;
using Sm4shCommand.Classes;
using System;
using System.Drawing;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using System.Windows.Forms;
using static Sm4shCommand.Runtime;
using SALT.PARAMS;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;
using System.ComponentModel;
using SALT.Moveset.MSC;

namespace Sm4shCommand
{
    public partial class AcmdMain : Form
    {
        public AcmdMain()
        {
            InitializeComponent();
            this.Text = $"{Program.Title} - ";
            Manager = new WorkspaceManager();
            ScriptFiles = new SortedList<string, IScriptCollection>();

            // The toolbar buttons had no handlers.
            saveToolStripButton.Click += saveToolStripMenuItem_Click;
            saveToolStripButton.ToolTipText = "Save all (Ctrl+S)";
            openToolStripButton.Click += fOpen_Click;

            var defs = new ToolStripMenuItem("Command Definitions..", null, commandDefinitions_Click);
            toolsToolStripMenuItem.DropDownItems.Add(defs);
            var cmdList = new ToolStripMenuItem("Commands..", null, commandList_Click)
            {
                ShortcutKeys = Keys.F1,
                ToolTipText = "Every ACMD command, grouped by what it does, with its parameters; inserts one into the open script.",
            };
            viewToolStripMenuItem.DropDownItems.Add(cmdList);
            var varNames = new ToolStripMenuItem("Show variables as LA-Int[1] style") { CheckOnClick = true };
            varNames.Checked = FighterVariable.ShowDescriptiveNames = Runtime.GetSetting("DescriptiveVariableNames", false);
            varNames.CheckedChanged += (o, e) =>
            {
                FighterVariable.ShowDescriptiveNames = varNames.Checked;
                Runtime.SetSetting("DescriptiveVariableNames", varNames.Checked);
                LogMessage("Reopen a script to see the change.");
            };
            viewToolStripMenuItem.DropDownItems.Add(varNames);
            var aliases = new ToolStripMenuItem("Show Variable Aliases (e.g. OPP_HITSTUN)") { CheckOnClick = true };
            aliases.Checked = FighterVariable.ShowAliases = Runtime.GetSetting("VariableAliases", true);
            aliases.ToolTipText = "Variables with a name in the Aliases folder are shown by it. Names always compile.";
            aliases.CheckedChanged += (o, e) =>
            {
                FighterVariable.ShowAliases = aliases.Checked;
                Runtime.SetSetting("VariableAliases", aliases.Checked);
                LogMessage("Reopen a script to see the change (names and numbers both compile).");
            };
            viewToolStripMenuItem.DropDownItems.Add(aliases);

            // Int parameters as decimal / floats instead of hex (ACMDCommand.FormatInt); they compile
            // back to the same values either way.
            var decimalInts = new ToolStripMenuItem("Show Numbers as Decimal (e.g. Angle=361)") { CheckOnClick = true };
            var floatBits = new ToolStripMenuItem("Show Float Values in Int Parameters as Floats (1.5f)") { CheckOnClick = true };
            var hexParams = new ToolStripMenuItem("Parameters Always in Hex..");
            ACMDCommand.DecimalInts = decimalInts.Checked = Runtime.GetSetting("DecimalNumbers", false);
            ACMDCommand.FloatBitsAsFloats = floatBits.Checked = Runtime.GetSetting("FloatBitsAsFloats", true);
            floatBits.Enabled = decimalInts.Checked;
            string savedHex = Runtime.GetSettingText("HexParameters", null);
            if (savedHex != null)
                SetHexParams(savedHex);
            decimalInts.CheckedChanged += (o, e) =>
            {
                ACMDCommand.DecimalInts = decimalInts.Checked;
                floatBits.Enabled = decimalInts.Checked;
                Runtime.SetSetting("DecimalNumbers", decimalInts.Checked);
                LogMessage("Reopen a script to see the change (both forms compile).");
            };
            floatBits.CheckedChanged += (o, e) =>
            {
                ACMDCommand.FloatBitsAsFloats = floatBits.Checked;
                Runtime.SetSetting("FloatBitsAsFloats", floatBits.Checked);
                LogMessage("Reopen a script to see the change (both forms compile).");
            };
            hexParams.Click += (o, e) =>
            {
                string current = string.Join(", ", ACMDCommand.HexParams.OrderBy(x => x).ToArray());
                using (var dlg = new Form())
                {
                    dlg.Text = "Parameters Always in Hex";
                    dlg.FormBorderStyle = FormBorderStyle.FixedDialog;
                    dlg.MinimizeBox = dlg.MaximizeBox = false;
                    dlg.StartPosition = FormStartPosition.CenterParent;
                    dlg.ClientSize = new Size(440, 130);
                    var label = new Label { Left = 12, Top = 10, Width = 416, Height = 30, Text = "Parameter names (comma separated) shown in hex even with decimal numbers on, e.g. hashes and IDs:" };
                    var box = new TextBox { Left = 12, Top = 46, Width = 416, Text = current };
                    var ok = new Button { Text = "OK", Left = 272, Top = 92, Width = 75, DialogResult = DialogResult.OK };
                    var cancel = new Button { Text = "Cancel", Left = 353, Top = 92, Width = 75, DialogResult = DialogResult.Cancel };
                    dlg.Controls.AddRange(new Control[] { label, box, ok, cancel });
                    dlg.AcceptButton = ok;
                    dlg.CancelButton = cancel;
                    if (dlg.ShowDialog(this) != DialogResult.OK)
                        return;
                    SetHexParams(box.Text);
                    Runtime.SetSettingText("HexParameters", string.Join(", ", ACMDCommand.HexParams.ToArray()));
                    LogMessage("Reopen a script to see the change.");
                }
            };
            var animIds = new ToolStripMenuItem("Show Animation IDs (e.g. 0x5F - AttackS4)") { CheckOnClick = true };
            animIds.Checked = ScriptNode.ShowAnimationIds = Runtime.GetSetting("AnimationIds", true);
            animIds.ToolTipText = "List scripts with their animation (motion) ID: the motion.mtable index the game's code\n" +
                "(MSC MotionModule calls) uses. Needs motion.mtable (fighter / project mode, or next to an opened .bin).";
            animIds.CheckedChanged += (o, e) =>
            {
                ScriptNode.ShowAnimationIds = animIds.Checked;
                Runtime.SetSetting("AnimationIds", animIds.Checked);
                RefreshScriptNames();
            };
            viewToolStripMenuItem.DropDownItems.Add(animIds);

            // Parameter jump (ITS_EDITOR.ProcessKey): a key selects the next parameter's value
            Keys savedKey;
            if (Enum.TryParse(Runtime.GetSettingText("ParamJumpKey", "Tab"), true, out savedKey) && savedKey != Keys.None)
                ITS_EDITOR.ParamJumpKey = savedKey;
            var paramJump = new ToolStripMenuItem() { CheckOnClick = true };
            var paramJumpKey = new ToolStripMenuItem("Parameter Jump Key..");
            Action jumpText = () =>
            {
                paramJump.Text = string.Format("Jump Between Parameters ({0}; Shift+{0}: back)", ITS_EDITOR.ParamJumpKey);
                paramJump.ToolTipText = string.Format("In a script, {0} selects the next parameter's value on the line (e.g. from a Hitbox's\n" +
                    "ID to its Bone, Damage, ...), so typing replaces it; Shift+{0} goes back. After the line's\n" +
                    "last parameter it goes to the next line's first. Off: {0} works as usual.", ITS_EDITOR.ParamJumpKey);
            };
            jumpText();
            paramJump.Checked = ITS_EDITOR.ParamJumpEnabled = Runtime.GetSetting("ParamJump", false);
            paramJump.CheckedChanged += (o, e) =>
            {
                ITS_EDITOR.ParamJumpEnabled = paramJump.Checked;
                Runtime.SetSetting("ParamJump", paramJump.Checked);
            };
            paramJumpKey.Click += (o, e) =>
            {
                using (var dlg = new Form())
                {
                    dlg.Text = "Parameter Jump Key";
                    dlg.FormBorderStyle = FormBorderStyle.FixedDialog;
                    dlg.MinimizeBox = dlg.MaximizeBox = false;
                    dlg.StartPosition = FormStartPosition.CenterParent;
                    dlg.ClientSize = new Size(360, 110);
                    Keys chosen = ITS_EDITOR.ParamJumpKey;
                    var label = new Label { Left = 12, Top = 10, Width = 336, Height = 30, Text = "Press the key that jumps to the next parameter (Shift + it goes back):" };
                    var box = new TextBox { Left = 12, Top = 44, Width = 336, ReadOnly = true, Text = chosen.ToString() };
                    box.PreviewKeyDown += (s, k) => k.IsInputKey = true;    // Tab, arrows, ... reach KeyDown
                    box.KeyDown += (s, k) =>
                    {
                        var code = k.KeyCode;
                        if (code != Keys.ShiftKey && code != Keys.ControlKey && code != Keys.Menu && code != Keys.Escape)
                        {
                            chosen = code;
                            box.Text = code.ToString();
                        }
                        k.SuppressKeyPress = k.Handled = true;
                    };
                    var ok = new Button { Text = "OK", Left = 192, Top = 76, Width = 75, DialogResult = DialogResult.OK };
                    var cancel = new Button { Text = "Cancel", Left = 273, Top = 76, Width = 75, DialogResult = DialogResult.Cancel };
                    dlg.Controls.AddRange(new Control[] { label, box, ok, cancel });
                    dlg.CancelButton = cancel;
                    dlg.Shown += (s, k) => box.Focus();
                    if (dlg.ShowDialog(this) != DialogResult.OK)
                        return;
                    ITS_EDITOR.ParamJumpKey = chosen;
                    Runtime.SetSettingText("ParamJumpKey", chosen.ToString());
                    jumpText();
                }
            };
            viewToolStripMenuItem.DropDownItems.Add(new ToolStripSeparator());
            viewToolStripMenuItem.DropDownItems.Add(paramJump);
            viewToolStripMenuItem.DropDownItems.Add(paramJumpKey);
            viewToolStripMenuItem.DropDownItems.Add(new ToolStripSeparator());
            viewToolStripMenuItem.DropDownItems.Add(decimalInts);
            viewToolStripMenuItem.DropDownItems.Add(floatBits);
            viewToolStripMenuItem.DropDownItems.Add(hexParams);

            var autoParse = new ToolStripMenuItem("Auto-Parse Animations on Open") { CheckOnClick = true };
            autoParse.Checked = Runtime.GetSetting("AutoParseAnimations", true);
            autoParse.ToolTipText = "When a file, fighter folder or project is opened, parse the fighter's motion folder\n" +
                "(found next to the opened folder or one of its parents) to name its scripts.";
            autoParse.CheckedChanged += (o, e) =>
            {
                Runtime.SetSetting("AutoParseAnimations", autoParse.Checked);
                if (autoParse.Checked && _lastOpened != null)
                    AutoParseAnimations(_lastOpened, true);
            };
            toolsToolStripMenuItem.DropDownItems.Insert(toolsToolStripMenuItem.DropDownItems.IndexOf(parseAnimationsToolStripMenuItem) + 1, autoParse);

            var gotoId = new ToolStripMenuItem("Go to Animation ID..", null, gotoAnimationId_Click);
            gotoId.ShortcutKeys = Keys.Control | Keys.Shift | Keys.G; // Ctrl+G is the editor's Go to line
            toolsToolStripMenuItem.DropDownItems.Add(gotoId);

            Viewport.SelectedIndexChanged += (o, e) => FollowTabInViewer();
            var hitboxViewer = new ToolStripMenuItem("Hitbox Viewer..", null, hitboxViewer_Click);
            hitboxViewer.ShortcutKeys = Keys.Control | Keys.Shift | Keys.H;
            toolsToolStripMenuItem.DropDownItems.Add(hitboxViewer);
            // v1.7.32: the fighter's (and the common) sounds: preview, aliases, add to the script
            var soundViewer = new ToolStripMenuItem("Sound Effect Viewer..", null, soundViewer_Click)
            {
                ShortcutKeys = Keys.Control | Keys.Shift | Keys.E,
                ToolTipText = "The open fighter's sounds and the common ones: their sound IDs, preview, your aliases, add one to the script.",
            };
            toolsToolStripMenuItem.DropDownItems.Add(soundViewer);

            toolsToolStripMenuItem.DropDownItems.Add(new ToolStripSeparator());
            toolsToolStripMenuItem.DropDownItems.Add(new ToolStripMenuItem("Reload Tooltips", null, (o, e) =>
            {
                Tooltips.Load();
                LogMessage($"Tooltips: {Tooltips.Entries.Count} value tooltips.");
            }));
            toolsToolStripMenuItem.DropDownItems.Add(new ToolStripMenuItem("Open Tooltips Folder", null, (o, e) =>
            {
                try
                {
                    System.IO.Directory.CreateDirectory(Tooltips.Folder);
                    System.Diagnostics.Process.Start(Tooltips.Folder);
                }
                catch (Exception ex) { LogMessage($"Couldn't open {Tooltips.Folder}: {ex.Message}"); }
            }));
            toolsToolStripMenuItem.DropDownItems.Add(new ToolStripMenuItem("Reload Variable Aliases", null, (o, e) => LoadAliases()));
            toolsToolStripMenuItem.DropDownItems.Add(new ToolStripMenuItem("Open Aliases Folder", null, (o, e) =>
            {
                try
                {
                    System.IO.Directory.CreateDirectory(VariableAliases.Folder);
                    System.Diagnostics.Process.Start(VariableAliases.Folder);
                }
                catch (Exception ex) { LogMessage($"Couldn't open {VariableAliases.Folder}: {ex.Message}"); }
            }));

            var treeMenu = new ContextMenuStrip { ShowItemToolTips = true };
            treeMenu.Items.Add(new ToolStripMenuItem("Open", null, (o, e) => { if (FileTree.SelectedNode != null) OpenNode(FileTree.SelectedNode); }));
            treeMenu.Items.Add(new ToolStripMenuItem("Add Script..", null, addScript_Click)
            {
                ToolTipText = "A script for an animation name or 0xHASH, also one already in motion.mtable or in another of the files: " +
                              "pick the files (game / effect / sound / expression, or all four); only the missing scripts are made.",
            });
            // v1.7.2: a motion's script in one more of the four files (or out of one), the file made on save if missing
            var addTo = new ToolStripMenuItem("Add Script File");
            var removeFrom = new ToolStripMenuItem("Remove Script File");
            treeMenu.Items.Add(addTo);
            treeMenu.Items.Add(removeFrom);
            treeMenu.Opening += (o, e) =>
            {
                var sn = FileTree.SelectedNode as ScriptNode;
                FillKindMenus(addTo, removeFrom, sn != null && IsAcmdNode(sn) ? sn.Identifier : (uint?)null);
            };
            treeMenu.Items.Add(new ToolStripMenuItem("Set Name..", null, setName_Click));
            treeMenu.Items.Add(new ToolStripMenuItem("Copy Hash", null, (o, e) =>
            {
                var sn = FileTree.SelectedNode as ScriptNode;
                if (sn != null)
                    Clipboard.SetText($"0x{sn.Identifier:X8}");
            }));
            FileTree.ContextMenuStrip = treeMenu;

            ITS_EDITOR.OpenScriptRequested += OpenScriptByHash;
        }

        public const string FileFilter =
                              "All Supported Files (*.bin, *.mscsb)|*.bin;*.mscsb|" +
                              "ACMD Binary (*.bin)|*.bin|" +
                              "MotionScript Binary (*.mscsb)|*.mscsb|" +
                              "All Files (*.*)|*.*";

        private OpenFileDialog ofDlg = new OpenFileDialog() { Filter = FileFilter };
        private SaveFileDialog sfDlg = new SaveFileDialog() { Filter = FileFilter };
        private FolderSelectDialog fsDlg = new FolderSelectDialog();

        private WorkspaceManager Manager { get; set; }
        public Project ActiveProject
        {
            get
            {
                if (FileTree.SelectedNode == null)
                    return null;

                var node = FileTree.SelectedNode;
                while (!((node = node.Parent) is Project))
                    node = node.Parent;

                if (node is Project)
                    return (Project)node;
                else
                    return null;
            }
        }

        public SortedList<string, IScriptCollection> ScriptFiles { get; set; }
        public ParamFile ParamFile { get; set; }
        public MTable MotionTable { get; set; }
        public IDE_MODE IDEMode { get; private set; }

        private void ACMDMain_Load(object sender, EventArgs e)
        {
            Runtime.LoadAnimNames();
            LogMessage($"AnimNames.txt: {Runtime.AnimNames.Count} script names.");
            Tooltips.Load();
            LogMessage($"Tooltips: {Tooltips.Entries.Count} value tooltips from {Tooltips.Folder}.");
            LoadAliases();
            Sound.SoundTips.PickedData = Runtime.GetSettingText("SoundDataFolder", "");   // (v1.7.32)
            Runtime.LoadCommandDefinitions();
        }
        private void LoadAliases()
        {
            var problems = VariableAliases.Load();
            LogMessage($"Variable aliases: {FighterVariable.AliasCount} from {VariableAliases.Folder}." +
                (problems.Count > 0 ? $" Skipped {problems.Count} bad line(s): " + string.Join("; ", problems.Take(5).ToArray()) : ""));
        }
        private void tabControl1_DrawItem(object sender, DrawItemEventArgs e)
        {
            if (e.Index > Viewport.TabPages.Count - 1)
                return;

            if (e.Index == Viewport.SelectedIndex)
                e.Graphics.FillRectangle(Brushes.ForestGreen, e.Bounds);
            else
                e.Graphics.FillRectangle(SystemBrushes.ActiveBorder, e.Bounds);

            e.Graphics.FillEllipse(new SolidBrush(Color.IndianRed), e.Bounds.Right - 18, e.Bounds.Top + 3, e.Graphics.MeasureString("x", Font).Width + 4, Font.Height);
            e.Graphics.DrawEllipse(Pens.Black, e.Bounds.Right - 18, e.Bounds.Top + 3, e.Graphics.MeasureString("X", Font).Width + 3, Font.Height);
            e.Graphics.DrawString("X", new Font(e.Font, FontStyle.Bold), Brushes.Black, e.Bounds.Right - 17, e.Bounds.Top + 3);
            e.Graphics.DrawString(Viewport.TabPages[e.Index].Text, e.Font, Brushes.Black, e.Bounds.Left + 17, e.Bounds.Top + 3);
            e.DrawFocusRectangle();
        }

        private void cboMode_SelectedIndexChanged(object sender, EventArgs e)
        {
            Runtime.WorkingEndian = (Endianness)cboMode.SelectedIndex;
        }
        private void aboutToolStripMenuItem_Click_1(object sender, EventArgs e)
        {
            var abtBox = new AboutBox();
            abtBox.ShowDialog();
        }

        private void fOpen_Click(object sender, EventArgs e)
        {
            if (ofDlg.ShowDialog() == DialogResult.OK)
                OpenFile(ofDlg.FileName);
        }

        /// <summary>
        /// Opens a path given on the command line (or dropped on the exe): a folder opens as a
        /// fighter, a file as a single file.
        /// </summary>
        public void OpenPath(string path)
        {
            if (Directory.Exists(path))
                OpenFighter(path);
            else if (File.Exists(path))
                OpenFile(path);
            else
                LogMessage($"Not found: {path}");
        }

        public unsafe void OpenFile(string fileName)
        {
            {
                this.Reset();
                if (fileName.EndsWith(".bin"))
                {
                    DataSource source = new DataSource(FileMap.FromFile(fileName));
                    if (*(buint*)source.Address == 0x41434D44) // ACMD
                    {
                        if (*(byte*)(source.Address + 0x04) == 0x02)
                            Runtime.WorkingEndian = Endianness.Little;
                        else if ((*(byte*)(source.Address + 0x04) == 0x00))
                            Runtime.WorkingEndian = Endianness.Big;

                        var f = new ACMDFile(source);
                        ScriptFiles.Add(fileName, f);
                        ScriptComments.Load(fileName, f);
                        var node = new TreeNode("ACMD") { Name = "nACMD" };
                        var ids = MotionIndexesNextTo(fileName);
                        var nodes = new List<ScriptNode>();
                        foreach (var keypair in f.Scripts)
                        {
                            var sn = new ScriptNode(keypair.Key, "", keypair.Value);
                            int id;
                            if (ids != null)
                            {
                                if (ids.TryGetValue(keypair.Key, out id))
                                    sn.MotionIndex = id;
                                else
                                    sn.Unlisted = true;
                            }
                            sn.UpdateText();
                            nodes.Add(sn);
                        }
                        // v1.7.42: the hashes the fighter knows that this file has no script for (motion.mtable's, the other
                        // three files', its animations' and ModAnimNames.txt's names): listed greyed "(no script)", to give one
                        foreach (var crc in FileModeKnown(fileName, f))
                        {
                            var sn = new ScriptNode(crc, "") { ForeColor = Color.DimGray };
                            int id;
                            if (ids != null && ids.TryGetValue(crc, out id)) sn.MotionIndex = id; else sn.Unlisted = true;
                            sn.MissingKinds.Add(Path.GetFileNameWithoutExtension(fileName));
                            sn.UpdateText();
                            nodes.Add(sn);
                        }
                        // With motion.mtable: in animation ID order, then the unlisted scripts (as in fighter mode).
                        if (ids != null)
                            nodes = nodes.OrderBy(x => x.MotionIndex < 0 ? int.MaxValue : x.MotionIndex)
                                .ThenBy(x => Runtime.ScriptLabel(x.Identifier), StringComparer.OrdinalIgnoreCase).ToList();
                        node.Nodes.AddRange(nodes.ToArray());
                        FileTree.Nodes.Add(node);
                    }
                    else if (*(buint*)source.Address == 0xFFFF0000)
                    {
                        source.Close();
                        ParamFile = new ParamFile(fileName);
                        var node = new TreeNode("PARAMS") { Name = "nPARAMS" };
                        FileTree.Nodes.Add(node);
                        PopulateParams();
                    }
                }
                else if (fileName.EndsWith(".mscsb")) // MSC
                {
                    var f = new MSCFile(fileName);
                    ScriptFiles.Add(fileName, f);

                    var node = new TreeNode("MSC") { Name = "nMSC" };
                    for (int i = 0; i < f.Scripts.Count; i++)
                    {
                        var sn = new ScriptNode((uint)i, $"{i:D8}", f.Scripts.Values[i]);
                        if (((MSCScript)f.Scripts.Values[i]).IsEntrypoint)
                            sn.Text = "Entrypoint";
                        else if (i == 0)
                            sn.Text = "Init";

                        node.Nodes.Add(sn);
                    }
                    FileTree.Nodes.Add(node);
                }
                IDEMode = IDE_MODE.File;
                this.Text += fileName;
            }
            AutoParseAnimations(fileName);
        }
        private void fitOpen_Click(object sender, EventArgs e)
        {
            if (fsDlg.ShowDialog() == DialogResult.OK)
                OpenFighter(fsDlg.SelectedPath);
        }

        public void OpenFighter(string folder)
        {
            {
                this.Reset();
                foreach (var p in Directory.EnumerateFiles(folder))
                {
                    if (p.EndsWith(".bin"))
                    {
                        var acmd = new ACMDFile(p);
                        ScriptFiles.Add(p, acmd);
                        ScriptComments.Load(p, acmd);
                        Runtime.WorkingEndian = acmd.Endian;
                    }
                }
                var mtable = Path.Combine(folder, "motion.mtable");
                if (File.Exists(mtable))
                    MotionTable = new MTable(mtable, Runtime.WorkingEndian);
                else
                {
                    MotionTable = new MTable(new List<uint>(), Runtime.WorkingEndian);
                    LogMessage("No motion.mtable in this folder; every script is listed as unlisted.");
                }

                var acmdnode = new TreeNode("ACMD") { Name = "nACMD" };
                FileTree.Nodes.Add(acmdnode);
                FighterFolder = folder;
                PopulateFighterScripts();
                IDEMode = IDE_MODE.Fighter;
                this.Text += folder;
            }
            AutoParseAnimations(folder);
        }

        /// <summary>
        /// Lists a fighter's scripts: one node per motion.mtable entry, then every script that isn't in
        /// the motion table ("unlisted": subroutines reached through JUMP/CALL, and unused ones).
        /// </summary>
        void PopulateFighterScripts()
        {
            var acmdnode = FileTree.Nodes.Find("nACMD", false).FirstOrDefault();
            if (acmdnode == null)
                return;
            FileTree.BeginUpdate();
            acmdnode.Nodes.Clear();
            for (int i = 0; i < MotionTable.Count; i++)
                acmdnode.Nodes.Add(MakeFighterNode(MotionTable[i], i, false));

            var listed = new HashSet<uint>(MotionTable.ToList());
            var unlisted = new SortedSet<uint>();
            foreach (var file in ScriptFiles.Values)
                foreach (var crc in file.Scripts.Keys)
                    if (!listed.Contains(crc))
                        unlisted.Add(crc);
            foreach (var crc in unlisted.OrderBy(x => Runtime.ScriptLabel(x), StringComparer.OrdinalIgnoreCase))
                acmdnode.Nodes.Add(MakeFighterNode(crc, -1, true));
            // v1.7.42: then the names the fighter knows (its animations, its ModAnimNames.txt names) that no file has a script
            // for and motion.mtable hasn't: greyed "(no script)", to give them scripts
            var known = ScriptFileSet.KnownHashes(null, null, KnownNamesOf(FighterFolder));
            known.ExceptWith(listed);
            known.ExceptWith(unlisted);
            foreach (var crc in known.OrderBy(x => Runtime.ScriptLabel(x), StringComparer.OrdinalIgnoreCase))
                acmdnode.Nodes.Add(MakeFighterNode(crc, -1, true));
            FileTree.EndUpdate();
            _nodeCache = null;
        }

        ScriptNode MakeFighterNode(uint crc, int motionIndex, bool unlisted)
        {
            var node = new ScriptNode(crc, "") { MotionIndex = motionIndex, Unlisted = unlisted };
            foreach (var keypair in ScriptFiles)
            {
                if (keypair.Value.Scripts.Keys.Contains(crc))
                    node.Scripts.Add(Path.GetFileNameWithoutExtension(keypair.Key), keypair.Value.Scripts[crc]);
            }
            node.MissingKinds = crc != 0 ? ScriptFileSet.Missing(ScriptFiles, FighterFolder, crc) : new List<string>();
            if (unlisted || node.NoScript)
                node.ForeColor = Color.DimGray;
            node.UpdateText();
            return node;
        }

        /// <summary>v1.7.42: a script folder's names (its animations, ModAnimNames.txt), read once per folder per session (the
        /// list is made again on every add / remove).</summary>
        readonly Dictionary<string, List<string>> knownNames = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
        List<string> KnownNamesOf(string folder)
        {
            if (string.IsNullOrEmpty(folder)) return new List<string>();
            List<string> l;
            if (!knownNames.TryGetValue(folder, out l))
                knownNames[folder] = l = ScriptFileSet.KnownNames(folder, Runtime.ModAnimNamesPath);
            return l;
        }

        /// <summary>v1.7.42 (single-file mode): the hashes the fighter knows that the open file has no script for: motion.mtable
        /// next to it, the other ACMD files there (game / effect / sound / expression.bin), its animations' and
        /// ModAnimNames.txt's names.</summary>
        IEnumerable<uint> FileModeKnown(string fileName, ACMDFile f)
        {
            string folder = Path.GetDirectoryName(fileName);
            var ids = MotionIndexesNextTo(fileName);
            var known = ScriptFileSet.KnownHashes(ids != null ? ids.Keys : null, null, KnownNamesOf(folder));
            foreach (var kind in ScriptFileSet.Kinds)
            {
                string other = Path.Combine(folder, kind + ".bin");
                if (!string.Equals(Path.GetFullPath(other), Path.GetFullPath(fileName), StringComparison.OrdinalIgnoreCase) && File.Exists(other))
                    known.UnionWith(ScriptFileSet.HashesIn(other));
            }
            known.Remove(0);
            known.ExceptWith(f.Scripts.Keys);
            return known;
        }
        private void projOpen_Click(object sender, EventArgs e)
        {
            ProjectWizard dlg = new ProjectWizard();
            dlg.ShowDialog();
            if (dlg.DialogResult == DialogResult.OK)
            {
                Manager.OpenProject(dlg.Project.ProjPath);
                IDEMode = IDE_MODE.Project;
                AutoParseAnimations(dlg.Project.ProjPath);
            }
        }
        private void saveToolStripMenuItem_Click(object sender, EventArgs e)
        {
            // Scripts open in tabs only reach the file when they're compiled, which used to happen
            // only when their tab was closed, so saving with tabs open saved nothing new.
            if (!ApplyOpenEditors())
                return;
            DropEmptyTypedScripts();

            if (IDEMode == IDE_MODE.Project)
            {
                if (Manager.Projects.Count > 0)
                    foreach (var proj in Manager.Projects.Values)
                        proj.Save();
            }
            else if (IDEMode == IDE_MODE.Fighter)
            {
                // Each file goes back where it was opened from (this used to write to the working directory).
                foreach (var keypair in ScriptFiles)
                {
                    keypair.Value.Export(keypair.Key);
                    ScriptComments.Save(keypair.Key, keypair.Value);
                }
                MotionTable.Export(
                    Path.Combine(Path.GetDirectoryName(ScriptFiles.Keys[0]), "motion.mtable"));
            }
            else if (IDEMode == IDE_MODE.File)
            {
                if (ScriptFiles.Count > 0)
                {
                    ScriptFiles.Values[0].Export(ScriptFiles.Keys[0]);
                    ScriptComments.Save(ScriptFiles.Keys[0], ScriptFiles.Values[0]);
                }
                else if (ParamFile != null)
                {
                    ParamFile.Export(ParamFile.Filepath);
                }
            }
            else
                return;
            LogMessage("Saved.");
        }

        /// <summary>v1.7.42: before a save, a script made by typing in a "(no script)" tab and left empty is taken out of its
        /// file again (nothing written for it); its tab shows "(no script)" again.</summary>
        void DropEmptyTypedScripts()
        {
            if (typedScripts.Count == 0) return;
            var gone = ScriptFileSet.DropEmptyTyped(ScriptFiles, typedScripts);
            if (gone.Count == 0) return;
            foreach (var g in gone)
                LogMessage($"Not written: the {(IDEMode == IDE_MODE.File ? "" : g.Key + " ")}script of 0x{g.Value:X8} ({Runtime.ScriptLabel(g.Value)}) was made by typing in its \"(no script)\" tab and is empty.");
            var selected = Viewport.SelectedTab;
            var reopen = new List<uint>();
            foreach (var crc in gone.Select(x => x.Value).Distinct())
            {
                var tab = Viewport.TabPages[$"script_{crc:X8}"];
                if (tab != null) { Viewport.TabPages.Remove(tab); reopen.Add(crc); }
            }
            if (IDEMode == IDE_MODE.Fighter)
                PopulateFighterScripts();
            else
                foreach (var crc in gone.Select(x => x.Value).Distinct())
                {
                    var node = AllNodes(FileTree.Nodes).OfType<ScriptNode>().FirstOrDefault(x => x.Identifier == crc && IsAcmdNode(x));
                    if (node == null) continue;
                    node.Scripts.Clear();
                    node.MissingKinds = new List<string> { Path.GetFileNameWithoutExtension(ScriptFiles.Keys[0]) };
                    node.ForeColor = Color.DimGray;
                    node.UpdateText();
                }
            foreach (var crc in reopen)
                OpenScriptByHash(crc);
        }

        /// <summary>
        /// Compiles every open script tab into its script. On an error, shows that tab and the line
        /// and returns false (nothing should be saved then).
        /// </summary>
        bool ApplyOpenEditors()
        {
            foreach (TabPage page in Viewport.TabPages)
            {
                var editor = page as CodeEditor;
                if (editor == null)
                    continue;
                TabControl tabs = (TabControl)editor.Controls[0];
                foreach (TabPage sub in tabs.TabPages)
                {
                    var box = sub.Controls[0] as ITS_EDITOR;
                    string error;
                    if (box != null && !box.TryApplyChanges(out error))
                    {
                        Viewport.SelectedTab = page;
                        tabs.SelectedTab = sub;
                        box.Focus();
                        MessageBox.Show(this, $"{page.Text} ({sub.Text}) doesn't compile, so nothing was saved.\n\n{error}",
                            "Script error", MessageBoxButtons.OK, MessageBoxIcon.Error);
                        return false;
                    }
                }
            }
            return true;
        }
        private void saveAsToolStripMenuItem_Click(object sender, EventArgs e)
        {
            if (!ApplyOpenEditors())
                return;
            DropEmptyTypedScripts();

            if (IDEMode == IDE_MODE.Project)
            {
                if (fsDlg.ShowDialog() == DialogResult.OK)
                {
                    throw new NotImplementedException("Saving workspaces not yet supported");

                    //if (Manager.Projects.Count > 0)
                    //    foreach (var proj in Manager.Projects.Values)
                    //        proj.Save();
                }
            }
            else if (IDEMode == IDE_MODE.Fighter)
            {
                if (fsDlg.ShowDialog() == DialogResult.OK)
                {
                    foreach (var keypair in ScriptFiles)
                    {
                        keypair.Value.Export(Path.Combine(fsDlg.SelectedPath, Path.GetFileName(keypair.Key)));
                        ScriptComments.Save(Path.Combine(fsDlg.SelectedPath, Path.GetFileName(keypair.Key)), keypair.Value);
                    }
                    MotionTable.Export(Path.Combine(fsDlg.SelectedPath, "motion.mtable"));
                }
            }
            else if (IDEMode == IDE_MODE.File)
            {
                if (ScriptFiles.Count > 0)
                {
                    sfDlg.FileName = Path.GetFileNameWithoutExtension(ScriptFiles.Keys[0]);
                    if (sfDlg.ShowDialog() == DialogResult.OK)
                    {
                        ScriptFiles.Values[0].Export(sfDlg.FileName);
                        ScriptComments.Save(sfDlg.FileName, ScriptFiles.Values[0]);
                    }
                }
                else if (ParamFile != null)
                {
                    sfDlg.FileName = Path.GetFileNameWithoutExtension(ParamFile.Filepath);
                    if (sfDlg.ShowDialog() == DialogResult.OK)
                        ParamFile.Export(sfDlg.FileName);
                }
            }
        }

        private void ProjectToolStripMenuItem_Click(object sender, EventArgs e)
        {
            using (var dlg = new OpenFileDialog())
            {
                dlg.Filter = "All Files (*.*)|*.*|Project (*.fitproj)|*.fitproj";
                if (dlg.ShowDialog() == DialogResult.OK)
                {
                    Manager.OpenProject(dlg.FileName);
                    AutoParseAnimations(dlg.FileName);
                }
            }
        }

        private void FileTree_NodeMouseDoubleClick(object sender, TreeNodeMouseClickEventArgs e)
        {
            OpenNode(e.Node);
        }

        /// <summary>
        /// Opens a script or parameter node in a tab (or switches to its tab).
        /// </summary>
        public void OpenNode(TreeNode node)
        {
            TabPage p = null;
            if (node is ScriptNode)
            {
                TreeNode root = node;
                while (root.Parent != null)
                    root = root.Parent;

                if (root?.Name == "nACMD")
                {
                    // v1.7.42: a "(no script)" tab for each file without a script for the hash (fighter mode: of the four;
                    // single-file mode: the file, when it has none): typing in it or Create Script gives it one
                    var sn = (ScriptNode)node;
                    var missing = IDEMode == IDE_MODE.Fighter && sn.Identifier != 0 ? ScriptFileSet.Missing(ScriptFiles, FighterFolder, sn.Identifier) :
                                  IDEMode == IDE_MODE.File && sn.NoScript && sn.Identifier != 0 ? new List<string> { "Script" } : new List<string>();
                    var ce = new CodeEditor(sn, ACMD_INFO.CMD_NAMES.Values.ToArray(), missing);
                    ce.CreateRequested += CreateFromTab;
                    p = ce;
                    // v1.7.2: right-click the script tabs to add the motion's script to another file (or remove one)
                    if (IDEMode == IDE_MODE.Fighter || IDEMode == IDE_MODE.File)
                    {
                        uint crc = sn.Identifier;
                        var menu = new ContextMenuStrip();
                        var create = new ToolStripMenuItem("Create Script", null, (o, e) => ce.Request(null, false));
                        var addTo = new ToolStripMenuItem("Add Script File");
                        var removeFrom = new ToolStripMenuItem("Remove Script File");
                        menu.Items.Add(create);
                        menu.Items.Add(new ToolStripSeparator());
                        menu.Items.Add(addTo);
                        menu.Items.Add(removeFrom);
                        menu.Opening += (o, e) =>
                        {
                            var ph = ce.SelectedPlaceholder;
                            create.Enabled = ph != null;
                            create.Text = ph != null ? "Create Script (" + CodeEditor.KindOf(ph) + ")" : "Create Script (pick a \"(no script)\" tab)";
                            FillKindMenus(addTo, removeFrom, crc);
                        };
                        ce.Tabs.ContextMenuStrip = menu;
                    }
                }
                else if (root?.Name == "nMSC")
                    p = new CodeEditor(node as ScriptNode, MSC_INFO.NAMES.Values.ToArray());
                else
                    p = new CodeEditor(node as ScriptNode);

            }
            else if (node is ParamListNode)
                p = new ParamEditor(node as ParamListNode);

            if (p != null)
            {
                p.Name = (node is ScriptNode) ? $"script_{((ScriptNode)node).Identifier:X8}" : node.Text + node.Index;
                p.Text = node.Text;
                if (Viewport.TabPages.ContainsKey(p.Name))
                {
                    Viewport.SelectTab(p.Name);
                    return;
                }
                else
                {
                    Viewport.TabPages.Insert(0, p);
                    Viewport.SelectTab(0);
                    FollowTabInViewer();    // no SelectedIndexChanged when the selected index stays 0
                }
            }
        }

        /// <summary>
        /// An ACMD script node (file, fighter or project mode), as opposed to an MSC one.
        /// </summary>
        static bool IsAcmdNode(ScriptNode node)
        {
            return node.Parent != null && node.Parent.Text == "ACMD";
        }

        IEnumerable<TreeNode> AllNodes(TreeNodeCollection nodes)
        {
            foreach (TreeNode n in nodes)
            {
                yield return n;
                foreach (var c in AllNodes(n.Nodes))
                    yield return c;
            }
        }

        /// <summary>
        /// Opens the script with this hash (Ctrl+click on a JUMP/CALL target).
        /// </summary>
        public void OpenScriptByHash(uint crc)
        {
            if (textBox1.Text.Length > 0)
                textBox1.Text = ""; // the filter may be hiding it
            var node = AllNodes(FileTree.Nodes).OfType<ScriptNode>().FirstOrDefault(x => x.Identifier == crc && IsAcmdNode(x));
            if (node == null)
            {
                MessageBox.Show(this, $"There's no script 0x{crc:X8} ({Runtime.ScriptLabel(crc)}) in the open files.",
                    "Open script", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            FileTree.SelectedNode = node;
            node.EnsureVisible();
            OpenNode(node);
        }
        private void FileTree_NodeMouseClick(object sender, TreeNodeMouseClickEventArgs e)
        {
            FileTree.SelectedNode = FileTree.GetNodeAt(e.Location);
        }

        private void tabControl1_MouseClick(object sender, MouseEventArgs e)
        {
            for (int i = 0; i < Viewport.TabCount; i++)
            {
                Rectangle r = Viewport.GetTabRect(i);
                Rectangle closeButton = new Rectangle(r.Right - 18, r.Top + 3, 13, Font.Height);
                if (closeButton.Contains(e.Location))
                {
                    TabPage p = null;
                    if (Viewport.TabPages[i] is CodeEditor)
                    {
                        p = Viewport.TabPages[i] as CodeEditor;
                        TabControl tmp = (TabControl)p.Controls[0];
                        for (int x = 0; x < tmp.TabCount; x++)
                        {
                            ITS_EDITOR box = (ITS_EDITOR)tmp.TabPages[x].Controls[0];
                            string error;
                            if (!box.TryApplyChanges(out error))
                            {
                                tmp.SelectedIndex = x;
                                var answer = MessageBox.Show(this,
                                    $"{p.Text} ({tmp.TabPages[x].Text}) doesn't compile:\n\n{error}\n\nClose it anyway and lose these changes?",
                                    "Script error", MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
                                if (answer != DialogResult.Yes)
                                    return;
                            }
                        }
                    }
                    else if (Viewport.TabPages[i] is ParamEditor)
                    {
                        var tmp = Viewport.TabPages[i] as ParamEditor;
                        p = tmp;
                        var node = tmp.Node;

                        ParamFile file;
                        if (IDEMode == IDE_MODE.Project)
                            file = ActiveProject.Fighter_Param_vl;
                        else
                            file = ParamFile;

                        ((ParamGroup)file.Groups[node.Group]).Chunks[node.Entry] = node.Parameters.ToArray();
                    }
                    if (p != null)
                        Viewport.TabPages.Remove(p);
                    return;
                }
            }
        }
        static void SetHexParams(string list)
        {
            ACMDCommand.HexParams.Clear();
            foreach (var name in list.Split(','))
                if (name.Trim().Length > 0)
                    ACMDCommand.HexParams.Add(name.Trim());
        }

        // ------------------------------------------------------ automatic parsing

        string _lastOpened;
        readonly HashSet<string> _parsedMotionFolders = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        /// <summary>
        /// Tools > Parse Animations, done automatically on the fighter's motion folder when something
        /// is opened (when the setting is on). Each folder is parsed once per session unless forced.
        /// </summary>
        void AutoParseAnimations(string openedPath, bool force = false)
        {
            _lastOpened = openedPath;
            Tooltips.Fighter = Tooltips.FighterFromPath(openedPath);
            Sound.SoundTips.OpenedPath = openedPath;      // (v1.7.32: the sound ids' tooltips use this fighter's banks)
            if (!Runtime.GetSetting("AutoParseAnimations", true))
                return;
            string motion = Runtime.FindMotionFolder(openedPath);
            if (motion == null)
            {
                LogMessage("Auto-parse: no motion folder found next to this path; use Tools > Parse Animations.. to pick one.");
                return;
            }
            if (!force && _parsedMotionFolders.Contains(motion))
                return;
            try
            {
                Cursor = Cursors.WaitCursor;
                var dict = Runtime.ParseAnimations(motion);
                int before = Runtime.AnimNames.Count;
                Runtime.SaveAnimNames(dict);
                _parsedMotionFolders.Add(motion);
                LogMessage($"Auto-parse: {motion}: {dict.Count} names found, {Runtime.AnimNames.Count - before} new.");
                RefreshScriptNames();
            }
            catch (Exception ex)
            {
                LogMessage($"Auto-parse failed ({motion}): {ex.Message}");
            }
            finally
            {
                Cursor = Cursors.Default;
            }
        }

        private void parseAnimationsToolStripMenuItem_Click(object sender, EventArgs e)
        {
            if (fsDlg.ShowDialog() == DialogResult.OK)
            {
                var dict = Runtime.ParseAnimations(fsDlg.SelectedPath);
                int before = Runtime.AnimNames.Count;
                Runtime.SaveAnimNames(dict); // remembered in AnimNames.txt for next time
                LogMessage($"Parse Animations: {dict.Count} names found, {Runtime.AnimNames.Count - before} new (saved to AnimNames.txt).");
                RefreshScriptNames();
            }
        }

        void RefreshScriptNames()
        {
            FileTree.BeginUpdate();
            foreach (var node in AllNodes(FileTree.Nodes).OfType<ScriptNode>())
            {
                if (IsAcmdNode(node))
                    node.UpdateText();
            }
            if (_nodeCache != null && _childCache != null) // filtered: also the hidden ACMD nodes
            {
                for (int r = 0; r < _nodeCache.Length; r++)
                    if (_nodeCache[r].Text == "ACMD")
                        foreach (var node in _childCache[r].OfType<ScriptNode>())
                            node.UpdateText();
            }
            FileTree.EndUpdate();
        }

        // ------------------------------------------------------------- tree menu

        private void setName_Click(object sender, EventArgs e)
        {
            var node = FileTree.SelectedNode as ScriptNode;
            if (node == null)
                return;
            using (var dlg = new RenameForm(Runtime.AnimNames.ContainsKey(node.Identifier) ? Runtime.AnimNames[node.Identifier] : ""))
            {
                dlg.Text = $"Name for 0x{node.Identifier:X8}";
                if (dlg.ShowDialog(this) != DialogResult.OK || dlg.NewName.Trim().Length == 0)
                    return;
                string name = dlg.NewName.Trim();
                if (System.Security.Cryptography.Crc32.Compute(name.ToLower()) != node.Identifier)
                {
                    var answer = MessageBox.Show(this,
                        $"\"{name}\" isn't this script's animation name (its CRC32 is 0x{System.Security.Cryptography.Crc32.Compute(name.ToLower()):X8}, not 0x{node.Identifier:X8}).\n\nUse it as a label for this script anyway?",
                        "Set name", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                    if (answer != DialogResult.Yes)
                        return;
                }
                Runtime.SaveAnimName(node.Identifier, name);
                RefreshScriptNames();
            }
        }

        private void addScript_Click(object sender, EventArgs e)
        {
            var acmdFiles = ScriptFiles.Where(x => x.Value is ACMDFile).ToList();
            var acmdnode = FileTree.Nodes.Find("nACMD", false).FirstOrDefault();
            if (acmdFiles.Count == 0 || acmdnode == null || (IDEMode != IDE_MODE.File && IDEMode != IDE_MODE.Fighter))
            {
                MessageBox.Show(this, "Open an ACMD file (File > Open > File..) or a fighter folder (File > Open > Fighter..) first.",
                    "Add script", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }

            uint crc;
            string name;
            using (var dlg = new RenameForm(""))
            {
                dlg.Text = "Add script: animation name or 0xHASH (also one in motion.mtable or another file)";
                if (dlg.ShowDialog(this) != DialogResult.OK)
                    return;
                name = dlg.NewName.Trim();
            }
            if (name.Length == 0)
                return;
            if (name.StartsWith("0x", StringComparison.OrdinalIgnoreCase))
            {
                if (!uint.TryParse(name.Substring(2), System.Globalization.NumberStyles.HexNumber, null, out crc))
                {
                    MessageBox.Show(this, $"\"{name}\" isn't a hex hash.", "Add script", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    return;
                }
            }
            else
            {
                crc = System.Security.Cryptography.Crc32.Compute(name.ToLower());
                if (!Runtime.AnimNames.ContainsKey(crc))
                    Runtime.SaveAnimName(crc, name);
            }

            if (crc == 0)
            {
                MessageBox.Show(this, "0x00000000 is motion.mtable's empty slot, not a script hash.", "Add script", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            // v1.7.42: a hash already in motion.mtable, or with a script in some of the four files, is fine: only the missing
            // scripts are made, in the files picked (never a second entry for a hash)
            var missing = IDEMode == IDE_MODE.Fighter ? ScriptFileSet.Missing(ScriptFiles, FighterFolder, crc) :
                          acmdFiles.Where(x => !x.Value.Scripts.ContainsKey(crc)).Select(x => x.Key).ToList();
            if (missing.Count == 0)
            {
                MessageBox.Show(this, $"0x{crc:X8} ({Runtime.ScriptLabel(crc)}) already has a script" + (IDEMode == IDE_MODE.Fighter ? " in all four files." : "."),
                    "Add script", MessageBoxButtons.OK, MessageBoxIcon.Information);
                OpenScriptByHash(crc);
                return;
            }
            if (IDEMode == IDE_MODE.File)
            {
                AddFileModeScript(crc, name);
                return;
            }
            var kinds = ChooseKinds(crc, missing);
            if (kinds == null || kinds.Count == 0)
                return;
            if (!ApplyTab(crc))
                return;

            if (textBox1.Text.Length > 0)
                textBox1.Text = "";

            // A new script (just Script_End) in each file picked that doesn't have one yet (a file the folder hasn't got
            // is made, as with Add Script File)
            var added = ScriptFileSet.AddScripts(ScriptFiles, FighterFolder, crc, kinds, ScriptFileSet.EndianOf(ScriptFiles, Runtime.WorkingEndian));
            var oldTab = Viewport.TabPages[$"script_{crc:X8}"];
            if (oldTab != null) Viewport.TabPages.Remove(oldTab);

            if (IDEMode == IDE_MODE.Fighter)
            {
                if (!MotionTable.Contains(crc))
                {
                    var answer = MessageBox.Show(this,
                        "Also add it to motion.mtable?\n\nYes for an animation the game plays (a new motion).\n" +
                        "No for a script only reached through JUMP/CALL (it's listed as [unlisted]).",
                        "Add script", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                    if (answer == DialogResult.Yes)
                        MotionTable.Add(crc);
                }
                PopulateFighterScripts();
            }
            LogMessage($"Added script 0x{crc:X8} ({Runtime.ScriptLabel(crc)}) to {string.Join(", ", added)}. Save to write it to the files.");
            OpenScriptByHash(crc);
        }

        // ---------------------------------------------- v1.7.2: a motion's scripts in the four files

        /// <summary>The fighter (or article) folder open in fighter mode: its animcmd folder with game / effect / sound /
        /// expression.bin.</summary>
        string FighterFolder;

        /// <summary>The open fighter folder's file of a kind (folder/KIND.bin), or null when it isn't open (missing: it is
        /// made when a script is added to it).</summary>
        ACMDFile KindFile(string kind, out string path) { return ScriptFileSet.Find(ScriptFiles, FighterFolder, kind, out path); }

        /// <summary>The tree's / script tabs' "Add Script File" and "Remove Script File" menus for a motion's hash: one entry
        /// per file that hasn't its script (add) or has it (remove); greyed out outside fighter mode.</summary>
        void FillKindMenus(ToolStripMenuItem addTo, ToolStripMenuItem removeFrom, uint? crc)
        {
            addTo.DropDownItems.Clear();
            removeFrom.DropDownItems.Clear();
            // v1.7.42: single-file mode: the open file's script for a hash it has none for
            var single = IDEMode == IDE_MODE.File && crc.HasValue && crc.Value != 0 ? ScriptFiles.Values.FirstOrDefault() as ACMDFile : null;
            if (single != null)
            {
                removeFrom.Enabled = false;
                if (!single.Scripts.ContainsKey(crc.Value))
                    addTo.DropDownItems.Add(new ToolStripMenuItem("Script (" + Path.GetFileName(ScriptFiles.Keys[0]) + ")", null, (o, e) => AddFileModeScript(crc.Value, null)));
                addTo.Enabled = addTo.DropDownItems.Count > 0;
                return;
            }
            bool ok = IDEMode == IDE_MODE.Fighter && crc.HasValue && crc.Value != 0;
            addTo.Enabled = removeFrom.Enabled = ok;
            if (!ok)
            {
                addTo.ToolTipText = removeFrom.ToolTipText = "Open a fighter's (or an article's) animcmd folder with File > Open > Fighter.. first.";
                return;
            }
            foreach (var kind in ScriptFileSet.Kinds)
            {
                string path;
                var f = KindFile(kind, out path);
                bool has = f != null && f.Scripts.ContainsKey(crc.Value);
                string k = kind;
                if (!has)
                    addTo.DropDownItems.Add(new ToolStripMenuItem(kind + " script" + (f == null ? " (new " + kind + ".bin)" : ""), null,
                        (o, e) => AddKindScript(crc.Value, k)));
                else
                    removeFrom.DropDownItems.Add(new ToolStripMenuItem(kind + " script", null, (o, e) => RemoveKindScript(crc.Value, k)));
            }
            // v1.7.42: every file at once
            var missing = ScriptFileSet.Missing(ScriptFiles, FighterFolder, crc.Value);
            if (missing.Count > 1)
            {
                addTo.DropDownItems.Add(new ToolStripSeparator());
                addTo.DropDownItems.Add(new ToolStripMenuItem("All " + missing.Count + " missing (" + string.Join(", ", missing) + ")", null,
                    (o, e) => AddKindScripts(crc.Value, missing)));
            }
            addTo.Enabled = addTo.DropDownItems.Count > 0;
            removeFrom.Enabled = removeFrom.DropDownItems.Count > 0;
        }

        // ---- v1.7.42: scripts for the hashes that have none ----------------------------------------------------------------

        /// <summary>Scripts made by typing in a "(no script)" tab this session: taken out again on save when they are empty
        /// (ScriptFileSet.DropEmptyTyped), so opening a hash and typing nothing that stays writes nothing.</summary>
        readonly HashSet<IScript> typedScripts = new HashSet<IScript>();

        /// <summary>A "(no script)" tab's script made (typing in it, its link, Create Script): the tab's own script put in its
        /// file as the hash's new entry (the file made when the folder hasn't one), the tab made a script tab, the list
        /// entry updated, the Hitbox Viewer following it.</summary>
        void CreateFromTab(CodeEditor page, string kind, ITS_EDITOR box, bool typed)
        {
            uint crc = page.Crc;
            var script = box.Script as ACMDScript;
            if (script == null || crc == 0) return;
            string where;
            if (IDEMode == IDE_MODE.Fighter && FighterFolder != null)
            {
                if (ScriptFileSet.Has(ScriptFiles, FighterFolder, crc, kind)) { page.Promote(kind); return; }  // (never a second entry)
                bool made;
                string path = ScriptFileSet.Add(ScriptFiles, FighterFolder, crc, kind, ScriptFileSet.EndianOf(ScriptFiles, Runtime.WorkingEndian), script, out made);
                where = Path.GetFileName(path) + (made ? " (a new file, made when you save)" : "");
            }
            else if (IDEMode == IDE_MODE.File && ScriptFiles.Count > 0 && ScriptFiles.Values[0] is ACMDFile)
            {
                var f = (ACMDFile)ScriptFiles.Values[0];
                if (!f.Scripts.ContainsKey(crc)) f.Scripts.Add(crc, script);
                where = Path.GetFileName(ScriptFiles.Keys[0]);
            }
            else return;
            if (typed) typedScripts.Add(script); else typedScripts.Remove(script);
            page.Promote(kind);
            var node = AllNodes(FileTree.Nodes).OfType<ScriptNode>().FirstOrDefault(x => x.Identifier == crc && IsAcmdNode(x));
            if (node != null)
            {
                node.Scripts[kind] = script;
                node.MissingKinds.Remove(kind);
                if (!node.Unlisted) node.ForeColor = FileTree.ForeColor;
                node.UpdateText();
            }
            LogMessage($"Made the {(kind == "Script" ? "" : kind + " ")}script of 0x{crc:X8} ({Runtime.ScriptLabel(crc)}): a new entry in {where}; written when you save" +
                       (typed ? " (left empty, it isn't)." : "."));
            FollowTabInViewer(true);
        }

        /// <summary>Add Script File > All missing: a script for the hash in each of these files.</summary>
        void AddKindScripts(uint crc, IList<string> kinds)
        {
            if (!ApplyTab(crc)) return;
            var added = ScriptFileSet.AddScripts(ScriptFiles, FighterFolder, crc, kinds, ScriptFileSet.EndianOf(ScriptFiles, Runtime.WorkingEndian));
            RefreshMotion(crc, added.FirstOrDefault());
            LogMessage($"Added {string.Join(", ", added)} scripts for 0x{crc:X8} ({Runtime.ScriptLabel(crc)}). Save to write them.");
        }

        /// <summary>Single-file mode: the open file's (empty) script for a hash it has none for, the list and its tab again.</summary>
        void AddFileModeScript(uint crc, string name)
        {
            var f = ScriptFiles.Values.FirstOrDefault() as ACMDFile;
            if (f == null) return;
            if (!ApplyTab(crc)) return;
            if (!f.Scripts.ContainsKey(crc)) f.Scripts.Add(crc, ACMDScript.CreateEmpty(crc));
            var acmdnode = FileTree.Nodes.Find("nACMD", false).FirstOrDefault();
            var old = Viewport.TabPages[$"script_{crc:X8}"];
            if (old != null) Viewport.TabPages.Remove(old);
            if (textBox1.Text.Length > 0) textBox1.Text = "";
            var node = AllNodes(FileTree.Nodes).OfType<ScriptNode>().FirstOrDefault(x => x.Identifier == crc && IsAcmdNode(x));
            if (node == null && acmdnode != null)
            {
                node = new ScriptNode(crc, "");
                acmdnode.Nodes.Add(node);
                _nodeCache = null;
            }
            if (node != null)
            {
                node.Scripts.Clear();
                node.Scripts.Add("Script", f.Scripts[crc]);
                node.MissingKinds.Clear();
                node.ForeColor = node.Unlisted ? Color.DimGray : FileTree.ForeColor;
                node.UpdateText();
            }
            LogMessage($"Added script 0x{crc:X8} ({Runtime.ScriptLabel(crc)}). Save to write it to the file.");
            OpenScriptByHash(crc);
        }

        /// <summary>Add Script..'s choice of files: a box per file (those that already have a script for the hash ticked and
        /// greyed), and "All four"; null when cancelled.</summary>
        List<string> ChooseKinds(uint crc, IList<string> missing)
        {
            using (var dlg = new Form
            {
                Text = $"Add script 0x{crc:X8} ({Runtime.ScriptLabel(crc)})", FormBorderStyle = FormBorderStyle.FixedDialog,
                MinimizeBox = false, MaximizeBox = false, StartPosition = FormStartPosition.CenterParent, AutoSize = true,
                AutoSizeMode = AutoSizeMode.GrowAndShrink, Padding = new Padding(10),
            })
            {
                var flow = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink, WrapContents = false, Location = new Point(10, 10) };
                flow.Controls.Add(new Label { AutoSize = true, MaximumSize = new Size(380, 0), Text = "Make an empty script for it in (each file keeps its other scripts; a file the folder hasn't got is made; written when you save):" });
                var boxes = new List<CheckBox>();
                foreach (var kind in ScriptFileSet.Kinds)
                {
                    string path;
                    var f = ScriptFileSet.Find(ScriptFiles, FighterFolder, kind, out path);
                    bool has = !missing.Contains(kind);
                    var cb = new CheckBox
                    {
                        AutoSize = true, Tag = kind, Checked = true, Enabled = !has,
                        Text = kind + ".bin" + (has ? " (has a script for it already)" : f == null ? " (new file)" : ""),
                    };
                    boxes.Add(cb);
                    flow.Controls.Add(cb);
                }
                var all = new CheckBox { AutoSize = true, Text = "All four", Checked = true };
                bool sync = false;
                all.CheckedChanged += (o, e) => { if (sync) return; sync = true; foreach (var b in boxes) if (b.Enabled) b.Checked = all.Checked; sync = false; };
                foreach (var b in boxes)
                    b.CheckedChanged += (o, e) => { if (sync) return; sync = true; all.Checked = boxes.All(x => x.Checked); sync = false; };
                flow.Controls.Add(all);
                var buttons = new FlowLayoutPanel { AutoSize = true, FlowDirection = FlowDirection.LeftToRight };
                var okb = new Button { Text = "OK", DialogResult = DialogResult.OK };
                var cancel = new Button { Text = "Cancel", DialogResult = DialogResult.Cancel };
                buttons.Controls.Add(okb);
                buttons.Controls.Add(cancel);
                flow.Controls.Add(buttons);
                dlg.Controls.Add(flow);
                dlg.AcceptButton = okb;
                dlg.CancelButton = cancel;
                if (dlg.ShowDialog(this) != DialogResult.OK) return null;
                return boxes.Where(b => b.Enabled && b.Checked).Select(b => (string)b.Tag).ToList();
            }
        }

        /// <summary>
        /// v1.7.2: gives a motion a script in one more file (game / effect / sound / expression.bin): a new empty script
        /// (Script_End) under the motion's hash (the CRC32 of its lower-case name, as every script is keyed), editable in
        /// its own tab at once. When the folder has no such file it is made (an ACMD file in the endianness of the folder's
        /// other files) and written on save. Public for tests; returns the file's path.
        /// </summary>
        public string AddKindScript(uint crc, string kind)
        {
            if (IDEMode != IDE_MODE.Fighter || FighterFolder == null) return null;
            if (!ApplyTab(crc)) return null;
            bool made;
            string path = ScriptFileSet.Add(ScriptFiles, FighterFolder, crc, kind, ScriptFileSet.EndianOf(ScriptFiles, Runtime.WorkingEndian), out made);
            if (made)
                LogMessage($"{kind}.bin isn't in {FighterFolder}: it will be made when you save.");
            RefreshMotion(crc, kind);
            LogMessage($"Added a {kind} script for 0x{crc:X8} ({Runtime.ScriptLabel(crc)}). Save to write it to {Path.GetFileName(path)}.");
            return path;
        }

        /// <summary>v1.7.2: takes a motion's script out of one of its files (asked first; the file stays, without it).</summary>
        public bool RemoveKindScript(uint crc, string kind, bool ask = true)
        {
            string path;
            var f = KindFile(kind, out path);
            if (f == null || !f.Scripts.ContainsKey(crc)) return false;
            if (ask && MessageBox.Show(this, $"Remove the {kind} script of 0x{crc:X8} ({Runtime.ScriptLabel(crc)}) from {Path.GetFileName(path)}?\n\n" +
                    "It is gone from the file when you save.", "Remove script", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes)
                return false;
            if (!ApplyTab(crc)) return false;
            ScriptFileSet.Remove(ScriptFiles, FighterFolder, crc, kind);
            RefreshMotion(crc, null);
            LogMessage($"Removed the {kind} script of 0x{crc:X8} ({Runtime.ScriptLabel(crc)}). Save to write {Path.GetFileName(path)}.");
            return true;
        }

        /// <summary>The motion's open tab compiled into its scripts (so reopening it loses nothing); false on an error.</summary>
        bool ApplyTab(uint crc)
        {
            var page = Viewport.TabPages[$"script_{crc:X8}"] as CodeEditor;
            if (page == null) return true;
            foreach (var box in page.Editors)
            {
                string error;
                if (!box.TryApplyChanges(out error))
                {
                    Viewport.SelectTab(page);
                    MessageBox.Show(this, $"{page.Text} doesn't compile:\n\n{error}\n\nFix it first.", "Script error", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    return false;
                }
            }
            return true;
        }

        /// <summary>The tree again and the motion's tab opened again with its scripts now (showing kind's).</summary>
        void RefreshMotion(uint crc, string kind)
        {
            var old = Viewport.TabPages[$"script_{crc:X8}"];
            if (old != null) Viewport.TabPages.Remove(old);
            if (textBox1.Text.Length > 0) textBox1.Text = "";
            PopulateFighterScripts();
            OpenScriptByHash(crc);
            var page = Viewport.TabPages[$"script_{crc:X8}"] as CodeEditor;
            if (page != null && kind != null) page.SelectTab(kind);
        }

        /// <summary>
        /// {script hash: animation ID (first motion.mtable index)} from the motion.mtable in a file's
        /// folder, or null when there isn't one.
        /// </summary>
        static Dictionary<uint, int> MotionIndexesNextTo(string fileName)
        {
            var path = Path.Combine(Path.GetDirectoryName(fileName), "motion.mtable");
            if (!File.Exists(path))
                return null;
            try
            {
                var table = new MTable(path, Runtime.WorkingEndian);
                var ids = new Dictionary<uint, int>();
                for (int i = 0; i < table.Count; i++)
                    if (table[i] != 0 && !ids.ContainsKey(table[i]))
                        ids.Add(table[i], i);
                return ids;
            }
            catch (Exception ex)
            {
                Runtime.LogMessage($"Couldn't read {path}: {ex.Message}");
                return null;
            }
        }

        /// <summary>
        /// Tools > Go to Animation ID: opens the script with that animation (motion.mtable) ID, in hex
        /// as in MSC (0x5F or 5F).
        /// </summary>
        private void gotoAnimationId_Click(object sender, EventArgs e)
        {
            string text;
            using (var dlg = new RenameForm(""))
            {
                dlg.Text = "Go to animation ID (hex, e.g. 0x5F)";
                if (dlg.ShowDialog(this) != DialogResult.OK)
                    return;
                text = dlg.NewName.Trim();
            }
            if (text.Length == 0)
                return;
            if (text.StartsWith("0x", StringComparison.OrdinalIgnoreCase))
                text = text.Substring(2);
            int id;
            if (!int.TryParse(text, System.Globalization.NumberStyles.HexNumber, null, out id) || id < 0)
            {
                MessageBox.Show(this, $"\"{text}\" isn't a hex number.", "Go to animation ID", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            if (textBox1.Text.Length > 0)
                textBox1.Text = ""; // the filter could hide it
            var nodes = AllNodes(FileTree.Nodes).OfType<ScriptNode>().Where(IsAcmdNode).ToList();
            var node = nodes.FirstOrDefault(x => x.MotionIndex == id);
            if (node != null)
            {
                FileTree.SelectedNode = node;
                OpenNode(node);
            }
            else if (!nodes.Any(x => x.MotionIndex >= 0))
                MessageBox.Show(this, "No animation IDs: open a fighter folder or project, or a .bin with motion.mtable next to it.",
                    "Go to animation ID", MessageBoxButtons.OK, MessageBoxIcon.Information);
            else
                MessageBox.Show(this, $"No animation 0x{id:X} (the motion table has {nodes.Max(x => x.MotionIndex) + 1} entries; empty slots have no script).",
                    "Go to animation ID", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }

        /// <summary>
        /// Tools > Hitbox Viewer: the selected tab's game hitboxes on the fighter's model and animation
        /// (found from the game.bin's folder: fighter/NAME/model and motion), with a knockback calculator.
        /// One viewer: it follows the script tab picked in this window.
        /// </summary>
        private void hitboxViewer_Click(object sender, EventArgs e)
        {
            var page = Viewport.SelectedTab as CodeEditor;
            uint crc = AcmdTabScript(page);
            if (crc == 0 && FileTree.SelectedNode is ScriptNode && IsAcmdNode((ScriptNode)FileTree.SelectedNode))
            {
                OpenNode(FileTree.SelectedNode);
                page = Viewport.SelectedTab as CodeEditor;
                crc = AcmdTabScript(page);
            }
            if (crc == 0)
            {
                MessageBox.Show(this, "Open an ACMD script first (the viewer shows its game script).", "Hitbox Viewer",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            // v1.6.1: the game and effect scripts come from the same place by the same rule (Viewer.ViewerScripts): the
            // files open here in the script folder, else the files on disk next to them; an effect.bin (or sound /
            // expression.bin) opened alone works too, the game script from the game.bin next to it
            string folder = Viewer.ViewerScripts.FolderFor(ScriptFiles);
            var sources = folder != null ? new Viewer.ViewerScripts(folder, () => ScriptFiles) : null;
            if (sources == null || (sources.File("game") == null && sources.File("effect") == null))
            {
                MessageBox.Show(this, "No game.bin or effect.bin is open (or next to the open script file).", "Hitbox Viewer",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            string gamePath = Path.Combine(folder, "game.bin");
            if (hitboxViewerForm != null && !hitboxViewerForm.IsDisposed && string.Equals(hitboxViewerGame, gamePath, StringComparison.OrdinalIgnoreCase))
            {
                hitboxViewerForm.SetOtherScripts(sources.Getter("expression"), ExpressionEditor(page), sources.Getter("sound"), SoundEditor(page));
                hitboxViewerForm.ShowScript(crc, GameEditor(page), TabTitle(page, crc), EffectEditor(page));
                hitboxViewerForm.Activate();
                return;
            }
            string root = Viewer.FighterAssets.FindRoot(gamePath);
            if (root == null)
            {
                MessageBox.Show(this, "Couldn't find the fighter's model and motion folders above\n" + gamePath +
                    "\n\nThe viewer needs the fighter folder laid out as in the game: NAME\\model\\body\\c00 (model.nud, model.vbn, model.jtb), " +
                    "NAME\\motion\\body (main.pac or the .omo files) and NAME\\script\\animcmd\\body.",
                    "Hitbox Viewer", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            Viewer.FighterAssets assets;
            try
            {
                Cursor = Cursors.WaitCursor;
                assets = Viewer.FighterAssets.Load(root);
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "Couldn't load the fighter's model / animations:\n\n" + ex.Message, "Hitbox Viewer",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            finally { Cursor = Cursors.Default; }
            if (hitboxViewerForm != null && !hitboxViewerForm.IsDisposed)
                hitboxViewerForm.Close();       // another fighter's
            var viewer = new HitboxViewer(assets, GameEditor(page), crc, TabTitle(page, crc), sources.Getter("game"), sources.Getter("effect"),
                                          EffectEditor(page));
            // v1.6.2 / v1.7.2: the expression and sound scripts (every script of the move runs, as in the game)
            viewer.SetOtherScripts(sources.Getter("expression"), ExpressionEditor(page), sources.Getter("sound"), SoundEditor(page));
            viewer.MotionIds = MotionIndexesNextTo(gamePath);      // v1.7.43: Motion_Get's What 0 (runs the script again)
            viewer.FormClosed += (o, a) => { if (hitboxViewerForm == viewer) hitboxViewerForm = null; };
            hitboxViewerForm = viewer;
            hitboxViewerGame = gamePath;
            hitboxViewerExpr = sources.Getter("expression");
            hitboxViewerSound = sources.Getter("sound");
            viewer.Show(this);
        }

        HitboxViewer hitboxViewerForm;
        SoundViewer soundViewerForm;

        /// <summary>
        /// v1.7.32: Tools > Sound Effect Viewer: the open fighter's sound banks (fighter/NAME/sound) and the common bank,
        /// found from the open script's folder (else the last opened path; else a folder is asked for). One viewer;
        /// Add to Script writes to the script tab selected here.
        /// </summary>
        private void soundViewer_Click(object sender, EventArgs e)
        {
            string folder = Viewer.ViewerScripts.FolderFor(ScriptFiles);
            string root = Sound.FighterSounds.FindFighterRoot(folder) ?? Sound.FighterSounds.FindFighterRoot(_lastOpened);
            if (soundViewerForm != null && !soundViewerForm.IsDisposed)
            {
                if (root != null && (soundViewerForm.Sounds == null || !string.Equals(soundViewerForm.Sounds.Root, root, StringComparison.OrdinalIgnoreCase)) &&
                    soundViewerForm.ConfirmDrop())      // (v1.7.33: not over the Sound Adder's unsaved sounds unless dropped)
                    soundViewerForm.LoadFighter(root);
                soundViewerForm.Activate();
                return;
            }
            if (root == null)
            {
                using (var dlg = new FolderBrowserDialog { Description = "The fighter's folder (fighter\\NAME, with its sound folder)" })
                {
                    if (dlg.ShowDialog(this) != DialogResult.OK) return;
                    root = Sound.FighterSounds.FindFighterRoot(Path.Combine(dlg.SelectedPath, "x")) ?? dlg.SelectedPath;
                }
            }
            Sound.SoundTips.PickedData = Runtime.GetSettingText("SoundDataFolder", "");
            soundViewerForm = new SoundViewer(root, ActiveAcmdEditor);
            soundViewerForm.FormClosed += (o, a) => soundViewerForm = null;
            soundViewerForm.Show(this);
        }
        string hitboxViewerGame;        // the game.bin it shows
        Func<uint, IList<ICommand>> hitboxViewerExpr;     // v1.6.2: its expression scripts
        Func<uint, IList<ICommand>> hitboxViewerSound;    // v1.7.2: its sound scripts

        /// <summary>The ACMD script open in a tab (its hash, from the tab's name script_XXXXXXXX), or 0.</summary>
        uint AcmdTabScript(CodeEditor page)
        {
            uint crc;
            if (page == null || !page.Name.StartsWith("script_") ||
                !uint.TryParse(page.Name.Substring(7), System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture, out crc))
                return 0;
            return page.Editors.Any(x => x.Script is ACMDScript) ? crc : 0;
        }

        /// <summary>The kind of the one file open in single-file mode ("game", "effect", ...), else null.</summary>
        string SingleFileKind { get { return IDEMode == IDE_MODE.File && ScriptFiles.Count > 0 ? Viewer.ViewerScripts.Kind(ScriptFiles.Keys[0]) : null; } }

        /// <summary>The tab's effect script editor: its effect sub-tab, or its script when the file open alone is an
        /// effect.bin (v1.6.1); null when none.</summary>
        ITS_EDITOR EffectEditor(CodeEditor page) { return Viewer.ViewerScripts.EditorFor(page, "effect", SingleFileKind); }

        /// <summary>v1.6.2: the tab's expression script editor (its visibility commands), or null.</summary>
        ITS_EDITOR ExpressionEditor(CodeEditor page) { return Viewer.ViewerScripts.EditorFor(page, "expression", SingleFileKind); }

        /// <summary>v1.7.2: the tab's sound script editor, or null.</summary>
        ITS_EDITOR SoundEditor(CodeEditor page) { return Viewer.ViewerScripts.EditorFor(page, "sound", SingleFileKind); }

        /// <summary>The tab's game script editor: its game sub-tab, or its script when the file open alone is a game.bin
        /// (v1.6.1: only then: an effect.bin's script isn't taken for the game script); null when none.</summary>
        ITS_EDITOR GameEditor(CodeEditor page) { return Viewer.ViewerScripts.EditorFor(page, "game", SingleFileKind); }

        string TabTitle(CodeEditor page, uint crc)
        {
            return page != null && !string.IsNullOrEmpty(page.Text) ? page.Text : Runtime.ScriptLabel(crc);
        }

        /// <summary>The open hitbox viewer switches to the script of the tab picked here.</summary>
        void FollowTabInViewer(bool force = false)
        {
            if (hitboxViewerForm == null || hitboxViewerForm.IsDisposed) return;
            var page = Viewport.SelectedTab as CodeEditor;
            uint crc = AcmdTabScript(page);
            if (crc == 0) return;
            var editor = GameEditor(page);
            var fxEditor = EffectEditor(page);
            // (force, v1.7.42: a "(no script)" tab given its script: the viewer takes its editor now)
            if (!force && crc == hitboxViewerForm.ScriptCrc && editor == hitboxViewerForm.Editor && fxEditor == hitboxViewerForm.EffectEditorShown) return;
            // v1.6.1: the tab's effect editor too (the viewer kept the first tab's effect editor while following others)
            hitboxViewerForm.SetOtherScripts(hitboxViewerExpr, ExpressionEditor(page), hitboxViewerSound, SoundEditor(page));
            hitboxViewerForm.ShowScript(crc, editor, TabTitle(page, crc), fxEditor);
        }

        CommandListForm commandList;

        // View > Commands (F1): one window, kept open beside the editor
        private void commandList_Click(object sender, EventArgs e)
        {
            if (commandList == null || commandList.IsDisposed)
                commandList = new CommandListForm(ActiveAcmdEditor) { Owner = this };
            commandList.Show();
            commandList.Activate();
        }

        /// <summary>The ACMD script editor in the selected tab, or null.</summary>
        ITS_EDITOR ActiveAcmdEditor()
        {
            var editor = Viewport.SelectedTab as CodeEditor;
            if (editor == null || editor.Controls.Count == 0)
                return null;
            var tabs = editor.Controls[0] as TabControl;
            var box = tabs?.SelectedTab?.Controls.Count > 0 ? tabs.SelectedTab.Controls[0] as ITS_EDITOR : null;
            return box != null && box.Script is ACMDScript ? box : null;
        }

        private void commandDefinitions_Click(object sender, EventArgs e)
        {
            using (var dlg = new CommandDefinitionsForm())
                dlg.ShowDialog(this);
        }

        public void PopulateParams()
        {
            int group = 0;
            foreach (var grp in ParamFile.Groups)
            {
                var groupnode = new TreeNode($"Group[{group}]");
                if (grp is ParamGroup)
                {
                    int entry = 0;
                    foreach (var chunk in ((ParamGroup)grp).Chunks)
                    {
                        var node = new ParamListNode(group, entry) { Text = $"Entry[{entry}]" };
                        foreach (var val in chunk)
                            node.Parameters.Add(val);
                        groupnode.Nodes.Add(node);
                        entry++;
                    }
                }
                else
                {
                    var node = new ParamListNode(group, 0) { Text = $"Values[{group}]" };
                    foreach (var col in grp.Values)
                    {
                        node.Parameters.Add(new ParamEntry(col.Value, col.Type));
                    }
                    groupnode.Nodes.Add(node);
                }

                var paramnode = FileTree.Nodes.Find("nPARAMS", false)[0];
                paramnode?.Nodes.Add(groupnode);
                group++;
            }
        }
        public void Reset()
        {
            this.Text = $"{Program.Title} - ";
            if (hitboxViewerForm != null && !hitboxViewerForm.IsDisposed)
                hitboxViewerForm.Close();       // its scripts are gone
            FileTree.Nodes.Clear();
            ScriptFiles.Clear();
            Viewport.TabPages.Clear();
            ParamFile = null;
            Manager = new WorkspaceManager();
            MotionTable = null;
            IDEMode = IDE_MODE.NONE;
            FighterFolder = null;
            _nodeCache = null;
            FighterVariable.ClearNewVars();     // New_Var names come from the files opened next

        }

        public enum IDE_MODE
        {
            File,
            Fighter,
            Project,
            NONE
        }

        private void closeToolStripMenuItem_Click(object sender, EventArgs e)
        {
            this.Reset();
        }

        TreeNode[] _nodeCache;
        private void textBox1_TextChanged(object sender, EventArgs e)
        {
            if (_nodeCache == null)
            {
                _nodeCache = new TreeNode[FileTree.Nodes.Count];
                FileTree.Nodes.CopyTo(_nodeCache, 0);
                _childCache = _nodeCache.Select(x => x.Nodes.Cast<TreeNode>().ToArray()).ToArray();
            }
            bool addAll = string.IsNullOrEmpty(textBox1.Text);

            FileTree.BeginUpdate();
            for (int r = 0; r < _nodeCache.Length; r++)
            {
                TreeNode root = _nodeCache[r];
                root.Nodes.Clear();
                foreach (TreeNode leaf in _childCache[r])
                {
                    if (addAll || leaf.Text.Contains(textBox1.Text, StringComparison.OrdinalIgnoreCase))
                        root.Nodes.Add(leaf);
                }
            }
            if (!addAll)
                FileTree.ExpandAll();
            FileTree.EndUpdate();
            if (addAll)
                _nodeCache = null; // everything is back in place; later tree changes rebuild the cache
        }
        TreeNode[][] _childCache;
    }
}