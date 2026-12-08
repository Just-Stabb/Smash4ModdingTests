using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Windows.Forms;
using Sm4shCommand.Classes;
using SALT.Moveset;

namespace Sm4shCommand.Nodes
{
    public class ScriptNode : BaseNode
    {
        private static ContextMenuStrip _menu;
        static ScriptNode()
        {
            _menu = new ContextMenuStrip();
        }

        public ScriptNode()
        {
            this.ContextMenuStrip = _menu;
            Scripts = new Dictionary<string, IScript>(4);

        }
        public ScriptNode(uint ident, string text) : this()
        {
            Identifier = ident;
            this.Text = text;
        }
        public ScriptNode(uint ident, string text, IScript script) : this(ident, text)
        {
            Identifier = ident;
            Scripts.Add("Script", script);
        }

        public Dictionary<string, IScript> Scripts { get; set; }
        public uint Identifier { get; set; }

        /// <summary>
        /// Index in motion.mtable, or -1 for a script that isn't in it (an "unlisted" script, e.g. one
        /// only reached through JUMP/CALL) or when there's no motion table (single-file mode).
        /// </summary>
        public int MotionIndex { get; set; } = -1;

        /// <summary>
        /// View > Show Animation IDs: list scripts with their animation (motion) ID, the motion.mtable
        /// index the game's code uses (e.g. 0x5F for AttackS4: MotionModule / func_22(0x5f, ...) in MSC).
        /// </summary>
        public static bool ShowAnimationIds = true;

        /// <summary>
        /// Shows the script's name (or hash) the way its mode lists it.
        /// </summary>
        public void UpdateText()
        {
            string label = Runtime.ScriptLabel(Identifier);
            if (MotionIndex >= 0)
                Text = ShowAnimationIds ? $"0x{MotionIndex:X} - {label}" : label;
            else if (Unlisted)
                Text = $"[unlisted] {label}";
            else
                Text = label;
            if (NoScript)
                Text += " (no script)";
            ToolTipText = $"0x{Identifier:X8}" + (MotionIndex >= 0 ? $" - animation ID 0x{MotionIndex:X} ({MotionIndex})" : "") +
                (Unlisted ? (NoScript ? " - not in motion.mtable (a name the fighter knows: its animation, or ModAnimNames.txt)" : " - not in motion.mtable (reached through JUMP/CALL, or unused)") : "") +
                (MissingKinds.Count > 0 ? "\n(no script) in: " + string.Join(", ", MissingKinds) + " - open it and type in that tab, or right-click > Create Script / Add Script File" : "");
        }

        /// <summary>v1.7.42: the files (of game / effect / sound / expression, or "Script" for the one file open alone) that
        /// have no script for this hash; shown as "(no script)" tabs when it is opened.</summary>
        public List<string> MissingKinds { get; set; } = new List<string>();

        /// <summary>v1.7.42: no file has a script for this hash (a motion.mtable entry, or a name the fighter knows): listed
        /// greyed "(no script)".</summary>
        public bool NoScript { get { return Scripts.Count == 0 && Identifier != 0; } }   // (0: an empty motion.mtable slot)

        /// <summary>
        /// True for a fighter's script that isn't in motion.mtable.
        /// </summary>
        public bool Unlisted { get; set; }
    }
}
