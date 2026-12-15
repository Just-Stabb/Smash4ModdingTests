using System;
using System.Collections.Generic;
using System.Linq;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;

namespace Sm4shCommand.Viewer
{
    /// <summary>A hitbox as an ACMD command creates it.</summary>
    public class HitboxData
    {
        public int Id, Part, Bone, Angle, KBG, WBKB, BKB, Effect, ShieldDamage, Line;
        public float Damage, Size, X, Y, Z, X2, Y2, Z2, Hitlag = 1, SDI = 1;
        public bool Extended, Windbox, Special;
        public string Command;
        public string Script = "game";      // (v1.7.2) the script that made it: game, effect, sound or expression
        // Extra_Special_Hitbox / Extra_Extended_Special_Hitbox's six extras (docs/acmd-extra-commands.md):
        // multipliers of 0 or less are x1, frames of 0 are "computed"
        public bool HasExtras;
        public float HitstunMul, HitstopMul, SelfHitstopMul, DIMul;
        public int HitstopFrames, SelfHitstopFrames;
        // knockback limits (exe_v46z_ui13 / gkb24: Hitbox_KB_Limit, or KBMin / KBMax at the end of an Extra command):
        // 0 = none; the calculator holds the knockback to them (KnockbackCalc)
        public float KBMin, KBMax;
        // fields that take a variable (exe_v43): "Angle=STICK_ANGLE|FOLLOW = 0" (the value used here: the script's
        // last SET_FLOAT of it, else a stand-in)
        public string VarsText = "";
        // v1.7.37: Hitbox_Hold's mode (0 off, 1 ground hold, 2 always: the hit gives no launch travel), a grab box
        // (Grab_Collision & co., drawn purple, no knockback), the command that made it and the commands that changed it
        // since (Change_Hitbox_Size / _Damage, Move_Hitbox, Hitbox_KB_Limit, Hitbox_Hold, ATK_CATEGORY), the game frame it
        // came out on, and (Show all outcomes) the condition outcomes it comes out under
        public int Hold;
        public bool Grab;
        public ACMDCommand Source;
        public List<string> Changes = new List<string>();
        public int MadeFrame;
        public string Outcome = "";

        public HitboxData Clone()
        {
            var h = (HitboxData)MemberwiseClone();
            h.Changes = new List<string>(Changes);
            return h;
        }

        /// <summary>Electric hitboxes (effect 3) add hitlag and hitstun.</summary>
        public bool Electric { get { return Effect == 3; } }

        static float Mul(float m) { return m > 0 ? m : 1; }
        public float HitstunMultiplier { get { return HasExtras ? Mul(HitstunMul) : 1; } }
        public float HitstopMultiplier { get { return HasExtras ? Mul(HitstopMul) : 1; } }
        public float SelfHitstopMultiplier { get { return HasExtras ? Mul(SelfHitstopMul) : 1; } }
        public float DIMultiplier { get { return HasExtras ? Mul(DIMul) : 1; } }

        /// <summary>The extras that change anything, for the list ("" when none).</summary>
        public string ExtrasText
        {
            get
            {
                if (!HasExtras && KBMin <= 0 && KBMax <= 0 && Hold == 0 && VarsText.Length == 0) return "";
                var ic = System.Globalization.CultureInfo.InvariantCulture;
                var o = new List<string>();
                if (HitstunMultiplier != 1) o.Add("hitstun x" + HitstunMultiplier.ToString("0.###", ic));
                if (HitstopFrames > 0) o.Add("hitstop " + HitstopFrames + "f");
                else if (HitstopMultiplier != 1) o.Add("hitstop x" + HitstopMultiplier.ToString("0.###", ic));
                if (SelfHitstopFrames > 0) o.Add("self hitstop " + SelfHitstopFrames + "f");
                else if (SelfHitstopMultiplier != 1) o.Add("self hitstop x" + SelfHitstopMultiplier.ToString("0.###", ic));
                if (DIMultiplier != 1) o.Add("DI x" + DIMultiplier.ToString("0.###", ic));
                if (KBMin > 0) o.Add("KB min " + KBMin.ToString("0.###", ic));
                if (KBMax > 0) o.Add("KB max " + KBMax.ToString("0.###", ic));
                if (Hold == 1) o.Add("hold: ground");
                else if (Hold == 2) o.Add("hold: always");
                if (VarsText.Length > 0) o.Add(VarsText);
                return string.Join(", ", o.ToArray());
            }
        }
    }

    /// <summary>A SET_FLOAT the script does to a variable (e.g. LASTHIT_HITSTUN_MUL), and on which game frame.</summary>
    public class VarWrite
    {
        public int GameFrame;
        public uint Variable;
        public float Value;
        public string Note;     // v1.7.37: Status_Set / Hitstun_Set / Hitstop_Set (the command, listed with the hit)
    }

    /// <summary>The script's state on one in-game frame.</summary>
    public class FrameState
    {
        public int GameFrame;
        public float AnimFrame;          // the animation frame shown on this game frame
        public List<HitboxData> Hitboxes = new List<HitboxData>();
        public bool Intangible, Invincible, SuperArmor;
        public List<VarWrite> Writes = new List<VarWrite>();   // SET_FLOATs done on this frame
        public double Speed = 1;                                // the animation frames this game frame moved on
        // the effect script's, on the same timeline (v1.5.0): the effects on now, the sword trails, the screen
        // events of this frame
        public List<EffectData> Effects = new List<EffectData>();
        public List<TrailData> Trails = new List<TrailData>();
        public List<ScreenEvent> Screen = new List<ScreenEvent>();
        // v1.6.2: the body colour overlay on this frame (r g b a, 0-1; null: none; OverlayLight: a flash light, added) and
        // the visibility groups' states (Model_Changer & co.)
        public float[] Overlay;
        public bool OverlayLight;
        public VisState Vis = new VisState();
        // v1.7.13: this object's Outline_Set glow on this frame (r g b 0-1, strength (Alpha / 255 x fade x pulse), tint
        // (Tint / 255 x fade x pulse)); null: none
        public float[] Outline;
        // v1.7.14: this object's Outline_Shell band on this frame (r g b 0-1, alpha 0-1, width (pixels of 1280 x 720 when
        // above 0, game units when below) x fade x pulse, blend 0 over / 1 added); null: none
        public float[] Shell;
        // v1.7.38: Remove_All_Hitboxes ran on this frame (the dummy's hit log is cleared: the move's hitboxes can hit it again)
        public bool Cleared;
    }

    /// <summary>v1.6.2: a script's visibility state: each group's state (Model_Changer / VIS_SET_DEFAULT ...), the defaults
    /// it set, the whole model's visibility (Visibility; null: as is), the frame each last changed and the commands.</summary>
    public class VisState
    {
        public Dictionary<int, int> Groups = new Dictionary<int, int>(), Defaults = new Dictionary<int, int>(), Changed = new Dictionary<int, int>();
        public bool? Whole;
        public List<ScreenEvent> Events = new List<ScreenEvent>();
        /// <summary>v1.7.13: Mesh_Visibility's overrides (exe_v46z_outline): the mesh (its name's CRC32, or 0-255 its
        /// index) -> 0 hidden / 1 shown, over the groups and the visibility animation. The viewer plays one motion, so
        /// Persist 0 and 1 look the same here.</summary>
        public Dictionary<uint, int> Meshes = new Dictionary<uint, int>();
        public VisState Clone()
        {
            return new VisState { Groups = new Dictionary<int, int>(Groups), Defaults = new Dictionary<int, int>(Defaults),
                                  Changed = new Dictionary<int, int>(Changed), Whole = Whole, Events = new List<ScreenEvent>(Events),
                                  Meshes = new Dictionary<uint, int>(Meshes) };
        }

        /// <summary>v1.7.13: Mesh_Visibility's override of a mesh (its name, its index in the model), or null.</summary>
        public bool? MeshOverride(string name, int index)
        {
            int v;
            if (Meshes.Count == 0) return null;
            if (Meshes.TryGetValue(System.Security.Cryptography.Crc32.Compute(name), out v)) return v != 0;
            if (index >= 0 && index < 256 && Meshes.TryGetValue((uint)index, out v)) return v != 0;
            return null;
        }

        /// <summary>Two scripts' states (the game script's and the expression script's) as one: per group the one changed
        /// last.</summary>
        public static VisState Merge(VisState a, VisState b)
        {
            if (a == null) return b; if (b == null) return a;
            var o = a.Clone();
            foreach (var kv in b.Changed)
            {
                int ca;
                if (o.Changed.TryGetValue(kv.Key, out ca) && ca > kv.Value) continue;
                o.Changed[kv.Key] = kv.Value;
                if (kv.Key == -1) o.Whole = b.Whole;
                else if (b.Groups.ContainsKey(kv.Key)) o.Groups[kv.Key] = b.Groups[kv.Key];
                else o.Groups.Remove(kv.Key);
            }
            foreach (var kv in b.Defaults) o.Defaults[kv.Key] = kv.Value;
            foreach (var kv in b.Meshes) o.Meshes[kv.Key] = kv.Value;
            o.Events.AddRange(b.Events);
            return o;
        }
    }

    /// <summary>v1.6.2: the body colour overlay over time: set at once, or changed over a transition (Change_Overlay).</summary>
    public class OverlayState
    {
        float[] from, to;
        int start, frames;
        public bool Light;

        public void Set(int frame, float[] c, int transition)
        {
            var now = At(frame);
            from = transition > 0 ? (now ?? (c == null ? null : new[] { c[0], c[1], c[2], 0f })) : c;
            to = c; start = frame; frames = transition;
        }

        public float[] At(int frame)
        {
            if (to == null && (frames <= 0 || from == null)) return null;
            if (frames <= 0 || frame >= start + frames || from == null) return to == null ? null : (float[])to.Clone();
            float t = Math.Max(0, Math.Min(1, (frame - start) / (float)frames));
            var a = from; var b = to ?? new[] { from[0], from[1], from[2], 0f };
            return new[] { a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t };
        }
    }

    /// <summary>v1.7.13: Outline_Set's glow over time, as the game runs it (tools/outline_cave.py): a fade in, Frames held,
    /// a fade out, the pulse (Flash: full -> off -> full every Flash frames, smooth), Alpha 0 ends it (FadeOut).</summary>
    public class OutlineState
    {
        float r, g, b, alpha, tint, w0, wEnd;
        int start = -1, frames, fin, fout, flash, endAt = -1;

        public void Set(int frame, float red, float green, float blue, float a, float t, int fr, int fadeIn, int fadeOut, int fl)
        {
            float now = Weight(frame);
            if (a <= 0)
            {
                if (start < 0 || now <= 0) { start = -1; return; }
                endAt = frame; wEnd = now; fout = Math.Max(0, fadeOut);
                return;
            }
            r = red / 255f; g = green / 255f; b = blue / 255f; alpha = a / 255f; tint = Math.Max(0, Math.Min(1, t / 255f));
            frames = Math.Max(0, fr); fin = Math.Max(0, fadeIn); fout = Math.Max(0, fadeOut); flash = Math.Max(0, fl);
            w0 = start >= 0 ? now : 0; start = frame; endAt = -1;
        }

        float Weight(int frame)
        {
            if (start < 0 || frame < start) return 0;
            if (endAt >= 0)
                return fout <= 0 ? 0 : Math.Max(0, wEnd - (frame - endAt) / (float)fout);
            int t = frame - start;
            float w = fin > 0 ? Math.Min(1, w0 + t / (float)fin) : 1;
            int tin = fin > 0 ? (int)Math.Ceiling((1 - w0) * fin) : 0;
            if (frames > 0 && t > tin + frames)
                w = fout <= 0 ? 0 : Math.Max(0, 1 - (t - tin - frames) / (float)fout);
            return w;
        }

        public float[] At(int frame)
        {
            float w = Weight(frame);
            if (w <= 0) return null;
            if (flash > 0)
            {
                float tri = Math.Abs(2f * ((frame - start) % flash) / flash - 1f);
                w *= tri * tri * (3 - 2 * tri);
            }
            return new[] { r, g, b, alpha * w, tint * w };
        }
    }

    /// <summary>v1.7.14: Outline_Shell's band over time, as the game runs it (tools/outline_shell_cave.py): Outline_Set's
    /// timing (grow in, Frames held, shrink, the pulse, Alpha 0 ends it), which scales the band's width; the colour and
    /// alpha stay.</summary>
    public class ShellState
    {
        readonly OutlineState timing = new OutlineState();
        float r, g, b, alpha = 1, width;
        int blend;

        public void Set(int frame, float red, float green, float blue, float a, float wd, int fr, int fadeIn, int fadeOut, int fl, int bl)
        {
            if (a > 0)
            {
                r = red / 255f; g = green / 255f; b = blue / 255f; alpha = Math.Min(1, a / 255f);
                width = Math.Max(-64, Math.Min(64, wd)); blend = bl != 0 ? 1 : 0;
            }
            timing.Set(frame, 255, 255, 255, a > 0 ? 255 : 0, 0, fr, fadeIn, fadeOut, fl);
        }

        public float[] At(int frame)
        {
            var t = timing.At(frame);
            if (t == null) return null;
            float wd = width * t[3];
            return new[] { r, g, b, alpha, wd == 0 ? 0 : wd, blend };
        }
    }

    /// <summary>
    /// Runs a game (ACMD) script frame by frame the way the game times it, following Smash Forge's
    /// ACMDScript.cs (MIT): FRAME / WAIT timers in animation frames, Set_Frame_Duration and
    /// Frame_Speed_Multiplier, hitbox creation / deletion / changes, loops, subroutines (JUMP / CALL)
    /// and if blocks (conditions it can't know are taken as <see cref="ConditionsTrue"/>).
    /// </summary>
    public class HitboxRunner
    {
        public bool ConditionsTrue = true;
        public bool UseFrameSpeed = true;
        public Func<uint, IList<ICommand>> GetScript;
        /// <summary>v1.5.0, the effect script: the game script's per-frame speeds (FrameState.Speed), so it runs on the
        /// game script's timeline (its Set_Frame_Duration changes the motion's rate, which every script follows).</summary>
        public double[] SpeedSchedule;
        /// <summary>(v1.7.43) The motion (animation) kind of the script shown: its motion.mtable index (the animation ID),
        /// -1 when not known. Motion_Get(Target 0, What 0) reads it.</summary>
        public int MotionKind = -1;
        /// <summary>A one-shot effect's play time in frames: &gt; 0 that long, 0 not known (DefaultLife), -1 never ends by
        /// itself (on until terminated).</summary>
        public Func<uint, int> OneShotLife;
        public int DefaultLife = 20;
        /// <summary>(v1.7.2) The script this runner runs ("game" for the one Run is given): the hitboxes / effects it makes
        /// carry it.</summary>
        public string Kind = "game";

        /// <summary>(v1.7.2) One of the move's other scripts: its kind (effect, sound, expression), its commands and where
        /// its CALL / JUMP targets come from (its own file).</summary>
        public class ScriptSource
        {
            public string Kind;
            public IList<ICommand> Commands;
            public Func<uint, IList<ICommand>> GetScript;
        }

        /// <summary>
        /// (v1.7.2) The move's other scripts, run with the one Run is given, as the game runs them: every frame each of the
        /// motion's four ACMD scripts (game, effect, sound, expression, in that order) goes on from where it stopped, each
        /// with its own frame cursor (FRAME / WAIT timers, loops, If / Else blocks, CALLs, Thread_Start), all on the
        /// motion's frame rate (Set_Frame_Duration / Frame_Speed_Multiplier / the rate variable, from whichever script sets
        /// it); any command works in any of them, so a hitbox, a body state, an effect, a trail, an overlay or a
        /// visibility command in the effect / sound / expression script is the move's as much as one in game.bin (they share
        /// the hitboxes, the variables, the effects and the body state). Up to v1.7.1 the viewer took hitboxes from the game
        /// script only and effects from the effect script only (the game script's were dropped when the move had an effect
        /// script, the sound script's never run).
        /// </summary>
        public List<ScriptSource> Others = new List<ScriptSource>();
        readonly List<HitboxRunner> parallel = new List<HitboxRunner>();
        bool isParallel;
        double frameSpeedNow = 1;       // the motion's rate this game frame (the parallel scripts' step)

        const uint ASYNC = 0x42ACFE7D, SYNC = 0x4B7B6E51, FRAME_DURATION = 0x7172A764, FRAME_DURATION2 = 0xB2E91D0C,
            FRAME_MUL = 0xA546845C, CALL1 = 0x9126EBA2, CALL2 = 0xFA1BC28A, HITBOX = 0xB738EABD,
            EXT_HITBOX = 0x2988D50F, SPECIAL = 0x14FCC7E4, EXT_SPECIAL = 0x7075DC5A, COLLATERAL = 0xCC7CC705,
            EXTRA_SPECIAL = 0x974EA5BE, EXTRA_EXT_SPECIAL = 0x5C8A67C9,
            EXTRA_SPECIAL_KB = 0x9E2AF15B, EXTRA_EXT_SPECIAL_KB = 0xAA513C20, KB_LIMIT = 0xE7993974,
            EXT_COLLATERAL = 0xED67D5DA, CLEAR = 0x9245E1A8, DELETE = 0xFF379EB6, DEACTIVATE_LAST = 0x7698BB42,
            SIZE = 0x684264C9, DAMAGE = 0xDFA4517A, MOVE = 0x1AFDA8E6, SET_LOOP = 0x0EB375E3, GOTO = 0x38A3EC78,
            BODY = 0xF0D25BDA, SET_FLOAT = 0x1E3AB92A, ANIM_RATE = 0x0F000098, ARMOR = 0x2A25155D, TRUE = 0xA5BD4F32, ELSE = 0x895B9275, FALSE = 0x870CF021, END = 0x5766F889,
            THREAD_START = 0x4C0DBE48, THREAD_STOP = 0x1B492AD1,
            // v1.7.37
            HOLD = 0xAB0FC57C, EFFECT_LOOP = 0x17940AFE, STATUS_SET = 0x4F6B304E, HITSTUN_SET = 0x72D266EA, HITSTOP_SET = 0x0F4F6EF4,
            BODY_STATE_SET = 0x83D8148C, ARMOR_SET = 0xE33213D8, GRAB_CLEAR = 0xF3A464AC, GRAB_DELETE = 0x2F08F54F,
            // v1.7.40: Status_Set_Hold(Target, Status, Hold, Frames) (status_trail v2): listed as Status_Set
            STATUS_SET_HOLD = 0xC656BBA0,
            // v1.7.43: Motion_Get(Target, What, Variable) simulated for Target 0 (motion_trail v1)
            MOTION_GET = 0x4BD9E69A;
        const int GRAB_KEY = 100000;      // grab boxes' keys in the hitbox list (their own IDs: CatchModule's)
        static readonly HashSet<uint> VanillaHitboxes = new HashSet<uint> {
            0xDBDDC840 /* ATTACK_IND */, 0xBD04BDC3 /* ATTACK_FP_IND */, 0x97E2CEAA /* ATTACK_FP_IGNORE_THROW */,
            0x633DECC0 /* ATTACK_FP_CAPSULE_IGNORE_THROW */, 0x16945ACC /* ATTACK_MOTION_FLIP */, 0xC93DA32A /* Special_Hitbox2 */,
            0x126AB61D /* Intensity_Special_Hitbox */, 0x3DF66202 /* Intensity_Extended_Special_Hitbox */, 0x7640AEEB /* ATTACK_FP_ATKW */ };
        static readonly HashSet<uint> GrabBoxes = new HashSet<uint> {
            0x548F2D4C /* Grab_Collision */, 0x1EAF840C /* Grab_Collision2 */, 0x323FB9D4 /* Grab_Collision3 */,
            0x46F15F52 /* FT_CATCH_SP */, 0x7B48FE1C /* Extended_Grab_Collision */, 0xEF787D43 /* Extended_Grab_Collision2 */ };
        int bodyUntil = -1, bodyState = -1;
        bool cleared;           // v1.7.38: Remove_All_Hitboxes on this frame

        IList<ICommand> script;
        readonly List<IList<ICommand>> subscripts = new List<IList<ICommand>>();
        readonly Stack<int[]> states = new Stack<int[]>();
        int index, loopStart, loopIterations, skipWords;
        double currentFrame, animFrame, frameSpeed, syncFrames, rate;
        int gameFrame;
        List<VarWrite> writes = new List<VarWrite>();
        Dictionary<uint, float> varValues = new Dictionary<uint, float>();   // SET_FLOATs so far (threads share them)
        // v1.6.2: the body overlay and the visibility groups as the script sets them (threads share the root's)
        OverlayState overlay = new OverlayState();
        OutlineState outline = new OutlineState();
        ShellState shell = new ShellState();         // v1.7.14
        VisState vis = new VisState();
        // what a variable in an Extra hitbox is drawn with when the script doesn't SET_FLOAT it first
        static readonly float[] VarStandIn = { 10, 0, 100, 0, 40, 4 };
        double Speed
        {
            get
            {
                if (isParallel) return root.frameSpeedNow;      // (v1.7.2) the motion's rate this frame, as the game script's
                var sched = (root ?? this).SpeedSchedule;
                int g = (root ?? this).gameFrame - 1;
                if (sched != null && !isThread && g >= 0 && g < sched.Length) return sched[g];
                return frameSpeed * rate;     // the move's frame speed x the animation rate variable
            }
        }
        bool incrementFrame;
        SortedDictionary<int, HitboxData> hitboxes = new SortedDictionary<int, HitboxData>();
        bool intangible, invincible, armor;

        // Thread_Start(Offset, ID, Flags){ ... } (docs/acmd-extra-commands.md): the block runs on its own, from the
        // game frame after Thread_Start, one frame per game frame (FRAME counted from 0 there), sharing the
        // hitboxes, while the script goes on past it. Thread_Stop(ID) / (-1) stops them.
        class ScriptThread
        {
            public int Id, StartFrame;
            public HitboxRunner Runner;
            public bool First = true;
            public int Loop;            // v1.7.37: Effect_Loop's mode (1 / 2: the block runs again when it ends)
            public IList<ICommand> Block;
        }
        readonly List<ScriptThread> threads = new List<ScriptThread>();
        HitboxRunner root;
        bool isThread;

        void StartThread(int id, IList<ICommand> block)
        {
            var r = root ?? this;
            r.threads.RemoveAll(x => x.Id == id);
            var th = new HitboxRunner { ConditionsTrue = ConditionsTrue, UseFrameSpeed = false, GetScript = GetScript, Kind = Kind };
            th.isThread = true;
            th.root = r;
            th.hitboxes = r.hitboxes;
            th.varValues = r.varValues;
            th.condVars = r.condVars;
            th.overlay = r.overlay;
            th.outline = r.outline;
            th.shell = r.shell;
            th.vis = r.vis;
            th.fx = r.fx;
            th.script = block;
            th.frameSpeed = 1; th.rate = 1; th.syncFrames = -1;
            r.threads.Add(new ScriptThread { Id = id, StartFrame = r.gameFrame, Runner = th, Block = block });
        }

        /// <summary>One game frame of every thread started before this frame; ended ones are dropped.</summary>
        void StepThreads()
        {
            foreach (var th in threads.ToArray())
            {
                if (th.StartFrame >= gameFrame || !threads.Contains(th))
                    continue;
                var r = th.Runner;
                if (th.First) { r.currentFrame = 0; th.First = false; }
                else r.currentFrame += 1;
                r.gameFrame = gameFrame;
                r.writes = writes;
                bool i0 = r.intangible, v0 = r.invincible, a0 = r.armor;
                r.ProcessFrame();
                if (r.intangible != i0) intangible = r.intangible;
                if (r.invincible != v0) invincible = r.invincible;
                if (r.armor != a0) armor = r.armor;
                if (r.index >= r.script.Count && r.subscripts.Count == 0)
                {
                    if (th.Loop > 0)
                    {
                        // Effect_Loop: re-armed, the block starts again on the next frame (FRAME counted from 0 again)
                        r.index = 0; r.loopStart = 0; r.loopIterations = 0; r.skipWords = 0; r.syncFrames = -1;
                        th.First = true; th.StartFrame = gameFrame;
                    }
                    else
                        threads.Remove(th);
                }
            }
        }

        /// <summary>The block after a Thread_Start at index: its commands up to blockWords words, without the
        /// Script_End that ends it.</summary>
        static List<ICommand> ThreadBlock(IList<ICommand> list, int index, int blockWords)
        {
            var o = new List<ICommand>();
            int words = 0;
            for (int i = index + 1; i < list.Count && words < blockWords; i++)
            {
                var c = list[i] as ACMDCommand;
                int w = c != null ? c.Parameters.Count + 1 : 1;
                words += w;
                if (c != null && c.Ident == END && words >= blockWords)
                    break;
                o.Add(list[i]);
            }
            return o;
        }

        /// <summary>Runs the script for frames game frames (one FrameState each).</summary>
        public List<FrameState> Run(IList<ICommand> commands, int frames)
        {
            script = commands;
            subscripts.Clear(); states.Clear(); hitboxes.Clear(); threads.Clear(); varValues.Clear();
            PrepareConditions(commands);
            cond = null; condHow = ""; bodyUntil = -1; bodyState = -1;
            fx = new EffectState();
            overlay = new OverlayState();
            outline = new OutlineState();
            shell = new ShellState();
            vis = new VisState();
            index = 0; loopStart = 0; loopIterations = 0; skipWords = 0;
            currentFrame = 0; animFrame = 0; frameSpeed = 1; syncFrames = -1; rate = 1;
            incrementFrame = true;
            intangible = invincible = armor = false;
            // (v1.7.2) the other scripts: their own cursors, the shared state
            parallel.Clear();
            foreach (var o in Others)
            {
                if (o == null || o.Commands == null) continue;
                var pr = new HitboxRunner { ConditionsTrue = ConditionsTrue, UseFrameSpeed = UseFrameSpeed, GetScript = o.GetScript, Kind = o.Kind };
                pr.isParallel = true;
                pr.root = this;
                pr.hitboxes = hitboxes;
                pr.varValues = varValues;
                pr.condVars = condVars;
                pr.overlay = overlay;
                pr.outline = outline;
                pr.shell = shell;
                pr.vis = vis;
                pr.fx = fx;
                pr.script = o.Commands;
                pr.frameSpeed = 1; pr.rate = 1; pr.syncFrames = -1;
                pr.incrementFrame = true;
                parallel.Add(pr);
            }
            var outList = new List<FrameState>();
            int guard = 0;
            for (int game = 0; game < frames; game++)
            {
                gameFrame = game + 1;
                writes = new List<VarWrite>();
                fx.Screen = new List<ScreenEvent>();
                double speedNow = Speed;
                frameSpeedNow = speedNow;
                if (incrementFrame)
                    currentFrame += Speed;
                animFrame += Speed;
                bool keep = true;
                while (keep && guard++ < 100000)
                {
                    keep = false;
                    ProcessFrame();
                    if (currentFrame < 1)     // the game's first-frame handling (Forge)
                    {
                        currentFrame += Speed;
                        if (currentFrame > 1)
                            incrementFrame = false;
                        else
                        {
                            incrementFrame = true;
                            keep = true;
                        }
                    }
                    else
                        incrementFrame = true;
                }
                foreach (var pr in parallel)
                    StepParallel(pr, ref guard);
                StepThreads();
                if (bodyState >= 0)
                {
                    // Body_State_Set on this object (v1.7.37): its frames from the command on, then back to normal
                    bool on = bodyUntil >= gameFrame;
                    if (bodyState == 0) intangible = on; else if (bodyState == 1) invincible = on;
                    if (!on) bodyState = -1;
                }
                var st = new FrameState
                {
                    GameFrame = game + 1,
                    AnimFrame = (float)(animFrame - 1),
                    Intangible = intangible, Invincible = invincible, SuperArmor = armor, Writes = writes,
                    Speed = speedNow, Screen = fx.Screen,
                    Overlay = overlay.At(game + 1), OverlayLight = overlay.Light, Vis = vis.Clone(),
                    Outline = outline.At(game + 1), Shell = shell.At(game + 1), Cleared = cleared,
                };
                cleared = false;
                foreach (var h in hitboxes.Values)
                    st.Hitboxes.Add(h.Clone());
                ExpireEffects();
                // a trail shows to its end and its fade after it (Terminate_Sword_Glow's FadeTime)
                fx.Trails.RemoveAll(t => t.EndFrame >= 0 && gameFrame >= t.EndFrame + t.Fade);
                foreach (var e in fx.Live)
                    st.Effects.Add(e.Clone());
                foreach (var t in fx.Trails)
                    st.Trails.Add(t.Clone());
                outList.Add(st);
            }
            return outList;
        }

        /// <summary>(v1.7.2) One game frame of another of the move's scripts: its cursor moved on by the motion's rate
        /// (the game script's frame start rate, frameSpeedNow) and its commands run up to its next timer, with the game's
        /// first-frame handling (as Run does for the game script); its body state changes become the move's.</summary>
        void StepParallel(HitboxRunner pr, ref int guard)
        {
            pr.gameFrame = gameFrame;
            pr.writes = writes;
            pr.intangible = intangible; pr.invincible = invincible; pr.armor = armor;     // the move's body state so far
            bool ib = pr.intangible, vb = pr.invincible, ab = pr.armor;
            if (pr.incrementFrame)
                pr.currentFrame += frameSpeedNow;
            pr.animFrame = animFrame;
            bool keep = true;
            while (keep && guard++ < 100000)
            {
                keep = false;
                pr.ProcessFrame();
                if (pr.currentFrame < 1)
                {
                    pr.currentFrame += frameSpeedNow;
                    if (pr.currentFrame > 1)
                        pr.incrementFrame = false;
                    else
                    {
                        pr.incrementFrame = true;
                        keep = true;
                    }
                }
                else
                    pr.incrementFrame = true;
            }
            if (pr.intangible != ib) intangible = pr.intangible;
            if (pr.invincible != vb) invincible = pr.invincible;
            if (pr.armor != ab) armor = pr.armor;
        }

        IList<ICommand> Current { get { return subscripts.Count > 0 ? subscripts[subscripts.Count - 1] : script; } }

        void ProcessFrame()
        {
            int guard = 0;
            while (guard++ < 10000)
            {
                var list = Current;
                if (index >= list.Count)
                {
                    if (subscripts.Count == 0)
                        return;
                    var s = states.Pop();
                    index = s[0]; loopStart = s[1]; loopIterations = s[2];
                    subscripts.RemoveAt(subscripts.Count - 1);
                    index++;
                    continue;
                }
                if (!Process(list[index]))
                    return;
                index++;
            }
        }

        /// <summary>An Extra hitbox's fields that hold a variable: the value it would give (the script's last SET_FLOAT
        /// of it, else a stand-in), converted as the game does, facing right (ACMDCommand.HitboxVarValue).</summary>
        void HitboxVars(ACMDCommand cmd, IList<object> p, HitboxData h)
        {
            var ic = System.Globalization.CultureInfo.InvariantCulture;
            var o = new List<string>();
            for (int k = 0; k < ACMDCommand.HitboxVarCount; k++)
            {
                int i = ACMDCommand.HitboxVarFirst + k;
                if (i >= p.Count) break;
                uint w = ACMDCommand.ParamWord(p[i]);
                if (!ACMDCommand.IsHitboxVarWord(w)) continue;
                uint id = w & ~ACMDCommand.HitboxVarFlagMask;
                float v;
                bool known = varValues.TryGetValue(id & 0x0FFFFFFF, out v);
                if (!known) v = VarStandIn[k];
                float x = ACMDCommand.HitboxVarValue(k, w, v);
                switch (k)
                {
                    case 0: h.Damage = x; break;
                    case 1: h.Angle = (int)x; break;
                    case 2: h.KBG = (int)x; break;
                    case 3: h.WBKB = (int)x; break;
                    case 4: h.BKB = (int)x; break;
                    case 5: h.Size = x; break;
                }
                o.Add(string.Format(ic, "{0}={1} {2} {3}", ACMDCommand.HitboxVarFields[k], ACMDCommand.FormatHitboxVar(w),
                    known ? "=" : "drawn as", x.ToString("0.###", ic)));
            }
            h.VarsText = string.Join(", ", o.ToArray());
        }

        /// <summary>v1.7.45 (acmd_vars, tools/acmd_vars_cave.py): a command whose number fields hold variables (an
        /// effect's X / Size / colour, Set_Frame_Speed's Multiplier, Position_Set's X, ...) is drawn with their values:
        /// the script's last SET_FLOAT of each (else a stand-in: CmdVarStandIn), worked out as the executable does (|NEG,
        /// |WORLD facing right, an int field rounded). The command itself (its text, its words) is left as it is.</summary>
        List<object> CmdVars(ACMDCommand cmd, List<object> p)
        {
            if (!ACMDVarFields.Commands.ContainsKey(cmd.Ident))
                return p;
            List<object> q = null;
            string[] syn;
            try { syn = cmd.ParamSyntax; } catch { syn = new string[0]; }
            for (int i = 0; i < p.Count && i < 32; i++)
            {
                if (!ACMDCommand.IsCmdVarField(cmd.Ident, i))
                    continue;
                uint w = ACMDCommand.ParamWord(p[i]);
                if (!ACMDCommand.IsHitboxVarWord(w))
                    continue;
                float v;
                if (!varValues.TryGetValue((w & ~ACMDCommand.HitboxVarFlagMask) & 0x0FFFFFFF, out v))
                    v = CmdVarStandIn(cmd.Name, i < syn.Length ? syn[i] : "");
                float x = ACMDCommand.CmdVarValue(cmd.Ident, i, w, v);
                if (q == null)
                    q = new List<object>(p);
                if (p[i] is float)
                    q[i] = x;
                else if (ACMDCommand.IsCmdVarInt(cmd.Ident, i))
                    q[i] = (int)x;
                else            // a float field Events.cfg shows as an int: its bits (F() reads them back)
                    q[i] = BitConverter.ToInt32(BitConverter.GetBytes(x), 0);
            }
            return q ?? p;
        }

        /// <summary>What a variable the script hasn't SET_FLOAT is drawn as: 1 for a size, scale, rate, multiplier, strength
        /// or speed (not a speed's X / Y), the full value for a colour (255; LAST_PARTICLE_SET_COLOR's R / G / B, 0 - 1: 1)
        /// or an alpha (an effect's 100, anything else's 255), 0 for the rest (a position, an angle, a speed's X / Y,
        /// frames): the command drawn as it would be with its usual numbers.</summary>
        public static float CmdVarStandIn(string command, string field)
        {
            string f = (field ?? "").Trim().ToLowerInvariant();
            string c = command ?? "";
            if (f == "red" || f == "green" || f == "blue") return 255;
            if (f == "r" || f == "g" || f == "b") return 1;
            if (f == "alpha" || f == "a")
                return c.StartsWith("Graphic_Effect") || c.Contains("EFFECT") ? 100 : 255;
            foreach (var k in new[] { "size", "scale", "rate", "mul", "strength", "speed" })
                if (f.Contains(k) && !f.StartsWith("speedx") && !f.StartsWith("speedy"))
                    return 1;
            return 0;
        }

        /// <summary>KBMin / KBMax from their parameters: a number (0 or less: none), or a variable (its value: the
        /// script's last SET_FLOAT of it, else none), read as the executable does (hv_value field 0: NEG, at least 0).</summary>
        void KBLimits(HitboxData h, object min, object max)
        {
            Func<object, float> val = o =>
            {
                uint w = ACMDCommand.ParamWord(o);
                if (!ACMDCommand.IsHitboxVarWord(w))
                {
                    float f = F(o);
                    return f > 0 ? f : 0;
                }
                float v;
                if (!varValues.TryGetValue((w & ~ACMDCommand.HitboxVarFlagMask) & 0x0FFFFFFF, out v)) return 0;
                return ACMDCommand.HitboxVarValue(0, w, v);
            };
            h.KBMin = val(min);
            h.KBMax = val(max);
        }

        static int I(object o)
        {
            if (o is FighterVariable) return (int)((FighterVariable)o).Raw;
            try { return Convert.ToInt32(o); } catch { return 0; }
        }
        static float F(object o)
        {
            if (o is int || o is uint)      // an int parameter: a number, or float bits (> 0xFFFF)
            {
                int v = unchecked((int)Convert.ToInt64(o));
                return Math.Abs(v) <= 0xFFFF ? v : BitConverter.ToSingle(BitConverter.GetBytes(v), 0);
            }
            try { return Convert.ToSingle(o); } catch { return 0; }
        }
        static int ParamIndex(ACMDCommand c, string name, int fallback)
        {
            try
            {
                var syn = c.ParamSyntax;
                for (int i = 0; i < syn.Length; i++)
                    if (syn[i].Trim().Equals(name, StringComparison.OrdinalIgnoreCase))
                        return i;
            }
            catch { }
            return fallback;
        }

        bool Process(ICommand icmd)
        {
            var cmd = icmd as ACMDCommand;
            if (cmd == null)
                return true;
            var p = cmd.Parameters;
            if (skipWords > 0)     // inside a true / false block that isn't taken
            {
                skipWords -= p.Count + 1;
                return true;
            }
            p = CmdVars(cmd, p);   // v1.7.45: variables in the number fields (acmd_vars) drawn with their values
            switch (cmd.Ident)
            {
                case ASYNC:
                    {
                        double on = F(p[0]);
                        return Math.Abs(currentFrame - on) < 0.001 || currentFrame > on;
                    }
                case SYNC:
                    {
                        if (syncFrames < 0) syncFrames = 0;
                        else syncFrames += Speed;
                        double left = F(p[0]) - syncFrames;     // not rounded: WAIT(0.2) still takes a frame
                        if (Math.Abs(left) > 0.001 && left > 0)
                            return false;
                        syncFrames = -1;
                        return true;
                    }
                case FRAME_DURATION:
                case FRAME_DURATION2:
                    // (v1.7.2) from any of the move's scripts: the motion's rate, which every script follows (from the
                    // next frame on)
                    if (UseFrameSpeed && F(p[0]) != 0) (isParallel ? root : this).frameSpeed = 1 / F(p[0]);
                    break;
                case FRAME_MUL:
                    if (UseFrameSpeed) (isParallel ? root : this).frameSpeed = F(p[0]);
                    break;
                case CALL1:
                case CALL2:
                    {
                        var sub = GetScript != null ? GetScript((uint)I(p[0])) : null;
                        if (sub != null && subscripts.Count < 16)
                        {
                            states.Push(new[] { index, loopStart, loopIterations });
                            subscripts.Add(sub);
                            index = -1; loopStart = 0; loopIterations = 0;
                        }
                        break;
                    }
                case HITBOX: case EXT_HITBOX: case SPECIAL: case EXT_SPECIAL: case COLLATERAL: case EXT_COLLATERAL:
                case EXTRA_SPECIAL: case EXTRA_EXT_SPECIAL: case EXTRA_SPECIAL_KB: case EXTRA_EXT_SPECIAL_KB:
                    {
                        if (p.Count < 12) break;
                                bool kbForm = cmd.Ident == EXTRA_SPECIAL_KB || cmd.Ident == EXTRA_EXT_SPECIAL_KB;
                        bool extExtra = cmd.Ident == EXTRA_EXT_SPECIAL || cmd.Ident == EXTRA_EXT_SPECIAL_KB;
                        bool extra = cmd.Ident == EXTRA_SPECIAL || extExtra || kbForm;
                        bool special = extra || cmd.Ident == SPECIAL || cmd.Ident == EXT_SPECIAL;
                        bool extended = cmd.Ident == EXT_HITBOX || cmd.Ident == EXT_COLLATERAL || cmd.Ident == EXT_SPECIAL ||
                                        extExtra;
                        var h = new HitboxData
                        {
                            Command = cmd.Name, Script = Kind, Id = I(p[0]), Part = I(p[1]), Bone = I(p[2]), Damage = F(p[3]),
                            Angle = I(p[4]), KBG = I(p[5]), WBKB = I(p[6]), BKB = I(p[7]), Size = F(p[8]),
                            X = F(p[9]), Y = F(p[10]), Z = F(p[11]), Special = special,
                        };
                        int e = ParamIndex(cmd, "Effect", 12), hl = ParamIndex(cmd, "Hitlag", 14), sdi = ParamIndex(cmd, "SDI", 15),
                            sd = ParamIndex(cmd, "ShieldDamage", 18);
                        if (e < p.Count) h.Effect = I(p[e]);
                        if (hl < p.Count) h.Hitlag = F(p[hl]);
                        if (sdi < p.Count) h.SDI = F(p[sdi]);
                        if (sd < p.Count) h.ShieldDamage = I(p[sd]);
                        int flinchless = ParamIndex(cmd, "Flinchless", 39);
                        if (special && flinchless < p.Count && I(p[flinchless]) == 1) h.Windbox = true;
                        if (extended)
                        {
                            int x2 = ParamIndex(cmd, "X2", cmd.Ident == EXT_SPECIAL || extExtra ? 40 : 24);
                            if (p.Count > x2 + 2)
                            {
                                h.Extended = true;
                                h.X2 = F(p[x2]); h.Y2 = F(p[x2 + 1]); h.Z2 = F(p[x2 + 2]);
                            }
                        }
                        if (extra)
                        {
                            // the six extras end the command (Special_Hitbox's 41 / Extended_Special_Hitbox's 43, then these)
                            int first = extExtra ? 43 : 41;
                            Func<string, int, int> at = (n, k) => ParamIndex(cmd, n, first + k);
                            int a = at("HitstunMul", 0), b = at("HitstopMul", 1), c = at("HitstopFrames", 2), d = at("SelfHitstopMul", 3),
                                f = at("SelfHitstopFrames", 4), g = at("DIMul", 5);
                            if (Math.Max(Math.Max(Math.Max(a, b), Math.Max(c, d)), Math.Max(f, g)) < p.Count)
                            {
                                h.HasExtras = true;
                                h.HitstunMul = F(p[a]); h.HitstopMul = F(p[b]); h.HitstopFrames = (int)F(p[c]);
                                h.SelfHitstopMul = F(p[d]); h.SelfHitstopFrames = (int)F(p[f]); h.DIMul = F(p[g]);
                            }
                        }
                        if (extra)
                            HitboxVars(cmd, p, h);
                        if (kbForm)
                        {
                            // KBMin, KBMax after the six extras (exe_v46z_ui13 / gkb24)
                            int kmin = ParamIndex(cmd, "KBMin", extExtra ? 49 : 47);
                            if (kmin + 1 < p.Count)
                                KBLimits(h, p[kmin], p[kmin + 1]);
                        }
                        h.Source = cmd; h.MadeFrame = gameFrame;
                        hitboxes[h.Id] = h;
                        break;
                    }
                case KB_LIMIT:      // Hitbox_KB_Limit(ID, KBMin, KBMax): an existing hitbox's knockback limits (-1: all)
                    {
                        if (p.Count < 3) break;
                        int id = I(p[0]);
                        foreach (var kv in hitboxes.Where(x => id == -1 || x.Key == id).ToList())
                        {
                            var h = kv.Value.Clone();       // (earlier frames keep the hitbox as it was)
                            KBLimits(h, p[1], p[2]);
                            h.Changes.Add("frame " + gameFrame + ": " + Text(cmd));
                            hitboxes[kv.Key] = h;
                        }
                        break;
                    }
                case CLEAR:     // (v1.7.37: the attack hitboxes; grab boxes are CatchModule's)
                    Root.cleared = true;
                    foreach (var k in hitboxes.Keys.Where(x => x < GRAB_KEY).ToList()) hitboxes.Remove(k);
                    break;
                case DELETE:
                    hitboxes.Remove(I(p[0]));
                    break;
                case DEACTIVATE_LAST:
                    if (p.Count >= 2)
                    {
                        // v1.7.37: this word is ATK_CATEGORY(ID, HitBits) (Events.cfg): the hitbox's hit bits, not a removal
                        HitboxData h;
                        if (hitboxes.TryGetValue(I(p[0]), out h)) h.Changes.Add("frame " + gameFrame + ": " + Text(cmd));
                    }
                    else
                    {
                        var keys = hitboxes.Keys.Where(x => x < GRAB_KEY).ToList();
                        if (keys.Count > 0) hitboxes.Remove(keys.Max());
                    }
                    break;
                case SIZE:      // Change_Hitbox_Size(ID, Size): the live hitbox's size (vanilla)
                    {
                        HitboxData h;
                        if (hitboxes.TryGetValue(I(p[0]), out h)) { h.Size = F(p[1]); h.Changes.Add("frame " + gameFrame + ": " + Text(cmd)); }
                        break;
                    }
                case DAMAGE:
                    {
                        HitboxData h;
                        if (hitboxes.TryGetValue(I(p[0]), out h)) { h.Damage = F(p[1]); h.Changes.Add("frame " + gameFrame + ": " + Text(cmd)); }
                        break;
                    }
                case MOVE:
                    {
                        HitboxData h;
                        if (hitboxes.TryGetValue(I(p[0]), out h) && p.Count >= 5)
                        {
                            h.Bone = I(p[1]); h.X = F(p[2]); h.Y = F(p[3]); h.Z = F(p[4]);
                            h.Changes.Add("frame " + gameFrame + ": " + Text(cmd));
                        }
                        break;
                    }
                case SET_LOOP:
                    loopIterations = I(p[0]) - 1;
                    loopStart = index;
                    break;
                case GOTO:
                    if (loopIterations > 0 && loopIterations < 1000)
                    {
                        index = loopStart;
                        loopIterations--;
                    }
                    break;
                case BODY:
                    {
                        int s = I(p[0]);
                        intangible = s == 2 || s == 3;
                        invincible = s == 1;
                        break;
                    }
                case ARMOR:
                    armor = I(p[0]) == 1;
                    break;
                case TRUE:      // v1.7.37: the game's flow (see "conditions"): into the block when it holds, else past it
                    if (!Decide(cmd, cond, condHow)) skipWords = Math.Max(0, I(p[0]) - (p.Count + 1));
                    break;
                case FALSE:     // the other way round (some scripts close a True block with False: reached, it jumps)
                    if (Decide(cmd, cond, condHow)) skipWords = Math.Max(0, I(p[0]) - (p.Count + 1));
                    break;
                case ELSE:      // reached at the end of a True block that ran: always jumps past its own block
                    skipWords = Math.Max(0, I(p[0]) - (p.Count + 1));
                    break;
                case IS_BOOL:
                case IS_NOT_BOOL:
                    if (p.Count >= 2)
                    {
                        string how = "";
                        double? b = p[1] is FighterVariable ? ReadVar(p[1], true, out how) : F(p[1]);
                        if (!(p[1] is FighterVariable)) how = "Bool = " + F(p[1]);
                        bool? auto = b.HasValue ? (bool?)((b.Value != 0) == (cmd.Ident == IS_BOOL)) : null;
                        if (!Decide(cmd, auto, how)) skipWords = Math.Max(0, I(p[0]) - (p.Count + 1));
                    }
                    break;
                case SET_FLOAT:
                    if (p.Count >= 2)
                    {
                        uint v = (uint)I(p[1]);
                        float val = F(p[0]);
                        writes.Add(new VarWrite { GameFrame = gameFrame, Variable = v, Value = val });
                        varValues[v & 0x0FFFFFFF] = val;
                        if (v == ANIM_RATE && UseFrameSpeed && val > 0) (isParallel ? root : this).rate = val;
                    }
                    break;
                case THREAD_START:
                    if (p.Count >= 2)
                    {
                        int blockWords = I(p[0]) - (p.Count + 1);
                        StartThread(I(p[1]), ThreadBlock(Current, index, blockWords));
                        skipWords = blockWords;       // the script jumps over the block
                    }
                    break;
                case THREAD_STOP:
                    if (p.Count >= 1)
                    {
                        var r = root ?? this;
                        int id = I(p[0]);
                        r.threads.RemoveAll(x => id == -1 || x.Id == id);
                    }
                    break;
                case END:
                    break;
                default:
                    if (IsCompare(cmd.Ident)) { cond = Evaluate(cmd, p, out condHow); break; }
                    // v1.7.42: Got_Hit_Check (the fighter was hit): no one attacks in the viewer, so Auto is "not hit" (force
                    // the block True in the Conditions tab to see the hit branch). Hit_Check (what the attack hit) is the
                    // game's: not known (the default); it used to keep the compare before it's result.
                    if (cmd.Ident == GOT_HIT_CHECK) { cond = false; condHow = "Got_Hit_Check: nothing hits the fighter in the viewer (not hit)"; break; }
                    if (cmd.Ident == HIT_CHECK) { cond = null; condHow = "Hit_Check: what the attack connects with (the game's)"; break; }
                    if (OtherCommand(cmd, p)) break;
                    EffectCommand(cmd, p);
                    break;
            }
            TrackVariables(cmd, p);
            return true;
        }

        /// <summary>v1.7.37: the hitbox, grab and body commands the viewer skipped before: the vanilla hitbox forms (by
        /// their parameter names: ATTACK_IND, ATTACK_FP_*, Special_Hitbox2, the Intensity forms at their first values,
        /// ATTACK_FP_ATKW's damage from a variable), grab boxes, Hitbox_Hold, Effect_Loop, Status_Set / Hitstun_Set /
        /// Hitstop_Set (to the knockback preview), Body_State_Set / Armor_Set on this object. True when handled.</summary>
        bool OtherCommand(ACMDCommand cmd, IList<object> p)
        {
            Func<string, int> at = n => ParamIndex(cmd, n, -1);
            Func<string, float, float> fl = (n, d) => { int i = at(n); return i >= 0 && i < p.Count ? F(p[i]) : d; };
            Func<string, int, int> it = (n, d) => { int i = at(n); return i >= 0 && i < p.Count ? I(p[i]) : d; };
            if (VanillaHitboxes.Contains(cmd.Ident))
            {
                if (p.Count < 12) return true;
                var h = new HitboxData
                {
                    Command = cmd.Name, Script = Kind, Id = it("ID", 0), Part = it("Part", 0), Bone = it("Bone", 0), Damage = fl("Damage", 0),
                    Angle = it("Angle", 0), KBG = it("KBG", 0), WBKB = at("FKB") >= 0 ? it("FKB", 0) : it("WBKB", 0), BKB = it("BKB", 0),
                    Size = fl("Size", 0), X = fl("X", 0), Y = fl("Y", 0), Z = fl("Z", 0), Effect = it("Effect", 0), Hitlag = fl("Hitlag", 1),
                    SDI = fl("SDI", 1), ShieldDamage = it("ShieldDamage", 0), Special = at("Flinchless") >= 0,
                    Source = cmd, MadeFrame = gameFrame,
                };
                if (h.Special && it("Flinchless", 0) == 1) h.Windbox = true;
                if (at("X2") >= 0 && at("Y2") >= 0)
                {
                    h.Extended = true;
                    h.X2 = fl("X2", h.X); h.Y2 = fl("Y2", h.Y); h.Z2 = fl("Z2", h.Z);
                }
                if (at("DamageWorkInt") >= 0)
                    h.VarsText = "Damage from the int variable " + VarName(p[at("DamageWorkInt")]) + " (drawn as 0)";
                if (at("Damage2") >= 0)
                    h.Changes.Add(string.Format(System.Globalization.CultureInfo.InvariantCulture,
                        "Intensity: Damage {0} - {1}, KBG {2} - {3}, BKB {4} - {5}, Size {6} - {7} by {8} (drawn at the first values)",
                        h.Damage, fl("Damage2", 0), h.KBG, it("KBG2", 0), h.BKB, it("BKB2", 0), h.Size, fl("Size2", 0),
                        at("IntensityWorkFloat") >= 0 && at("IntensityWorkFloat") < p.Count ? VarName(p[at("IntensityWorkFloat")]) : "its float variable"));
                hitboxes[h.Id] = h;
                return true;
            }
            if (GrabBoxes.Contains(cmd.Ident))
            {
                if (p.Count < 6) return true;
                var h = new HitboxData
                {
                    Command = cmd.Name, Script = Kind, Id = it("ID", 0), Bone = it("Bone", 0), Size = fl("Size", 0),
                    X = fl("X", 0), Y = fl("Y", 0), Z = fl("Z", 0), Grab = true, Source = cmd, MadeFrame = gameFrame,
                };
                if (at("X2") >= 0) { h.Extended = true; h.X2 = fl("X2", h.X); h.Y2 = fl("Y2", h.Y); h.Z2 = fl("Z2", h.Z); }
                hitboxes[GRAB_KEY + h.Id] = h;
                return true;
            }
            switch (cmd.Ident)
            {
                case GRAB_CLEAR:
                    foreach (var k in hitboxes.Keys.Where(x => x >= GRAB_KEY).ToList()) hitboxes.Remove(k);
                    return true;
                case GRAB_DELETE:
                    if (p.Count >= 1) hitboxes.Remove(GRAB_KEY + I(p[0]));
                    return true;
                case HOLD:      // Hitbox_Hold(ID, Mode): the hitbox's hits move nobody (1 on the ground, 2 always)
                    if (p.Count >= 2)
                    {
                        int id = I(p[0]);
                        foreach (var kv in hitboxes.Where(x => x.Key < GRAB_KEY && (id == -1 || x.Key == id)).ToList())
                        {
                            var h = kv.Value.Clone();
                            h.Hold = Math.Max(0, Math.Min(2, I(p[1])));
                            h.Changes.Add("frame " + gameFrame + ": " + Text(cmd));
                            hitboxes[kv.Key] = h;
                        }
                    }
                    return true;
                case EFFECT_LOOP:
                    if (p.Count >= 3) EffectLoop(I(p[0]), I(p[1]), I(p[2]));
                    return true;
                case MOTION_GET:
                    MotionGet(p);
                    return true;
                case STATUS_SET:
                case STATUS_SET_HOLD:
                case HITSTUN_SET:
                case HITSTOP_SET:
                    {
                        // to the knockback preview (ScriptModifiers): Target 2 / 12 (the fighter this attack hit) as LASTHIT_,
                        // 0 (this object) as SELF_ for hitstop; Status_Set listed with the hit
                        int target = p.Count > 0 ? I(p[0]) : 0;
                        bool victim = target == 2 || target == 12;
                        var w = new VarWrite { GameFrame = gameFrame, Note = Text(cmd) };
                        if (cmd.Ident == HITSTUN_SET && victim && p.Count >= 2) { w.Variable = 0x0F000050; w.Value = I(p[1]); }
                        else if (cmd.Ident == HITSTOP_SET && p.Count >= 3 && (victim || target == 0))
                        { w.Variable = (victim ? 0x0F000050u : 0x0F000040u) + (I(p[2]) != 0 ? 3u : 4u); w.Value = I(p[1]); }
                        else w.Variable = 0;
                        writes.Add(w);
                        fx.Screen.Add(new ScreenEvent { Frame = gameFrame, Text = Text(cmd) + (target == 0 && (cmd.Ident == STATUS_SET || cmd.Ident == STATUS_SET_HOLD) ? "  (this object: listed only)" : "  (listed; on a hit: the knockback preview)") });
                        return true;
                    }
                case BODY_STATE_SET:    // Body_State_Set(0, State, Frames): this object intangible / invincible for Frames
                    if (p.Count >= 3 && I(p[0]) == 0)
                    {
                        Root.bodyState = I(p[1]);
                        Root.bodyUntil = gameFrame + Math.Max(0, I(p[2])) - 1;
                    }
                    return true;
                case ARMOR_SET:         // Armor_Set(0, Type, Threshold): super armor (1) / knockback (2) / damage (3) armor
                    if (p.Count >= 2 && I(p[0]) == 0) armor = I(p[1]) != 0;
                    return true;
            }
            return false;
        }

        /// <summary>(v1.7.43) Motion_Get(Target, What, Variable): Target 0 (this object, from the script or a thread alike)
        /// reads the shown animation: What 0 its kind (the animation ID, MotionKind; not known: the variable stays
        /// unknown), 1 the frame the viewer draws it at this game frame, 2 its rate this frame (Set_Frame_Duration /
        /// Frame_Speed_Multiplier / the rate variable). Other targets (other fighters, articles, the owner) aren't in the
        /// viewer: 0. What above 2 writes nothing (as in game).</summary>
        void MotionGet(IList<object> p)
        {
            if (p.Count < 3) return;
            int target = I(p[0]), what = I(p[1]);
            uint v = (uint)I(p[2]);
            if (what < 0 || what > 2) return;
            var r = Root;
            double? val;
            if (target != 0) val = 0;
            else if (what == 0) val = r.MotionKind >= 0 ? (double?)r.MotionKind : null;
            else if (what == 1) val = Math.Max(0, r.animFrame - 1);
            else val = r.Speed;
            condVars[v] = val;
            if (!val.HasValue) return;
            writes.Add(new VarWrite { GameFrame = gameFrame, Variable = v, Value = (float)val.Value });
            varValues[v & 0x0FFFFFFF] = (float)val.Value;
        }

        /// <summary>Effect_Loop(ID, Mode, FadeTime): mode 1 / 2 re-arms the thread(s) (the block runs again from the frame
        /// after it ends); 2 also holds the trail its block starts (Terminate_Sword_Glow ignored, no other trail while it
        /// is up); 0 ends the loop and the thread, the held trail fading over FadeTime (-1: left on).</summary>
        void EffectLoop(int id, int mode, int fade)
        {
            var r = Root;
            foreach (var th in r.threads.Where(x => id == -1 || x.Id == id).ToList())
            {
                if (mode == 0)
                {
                    r.threads.Remove(th);
                    foreach (var t in r.fx.Trails.Where(x => x.Held && x.EndFrame < 0))
                    {
                        t.Held = false;
                        if (fade >= 0) { t.EndFrame = gameFrame; t.Fade = fade; }
                    }
                }
                else
                {
                    th.Loop = mode;
                    th.Runner.loopMode = mode;
                }
            }
        }

        // ---- v1.7.37: conditions ------------------------------------------------------------------------------------
        // The game's flow (the vanilla files, Compiler.cs): a compare command sets the script's condition; True(Offset)
        // goes on into its block when it holds, else jumps Offset words from the True (past its block and the Else
        // closing it); False(Offset) the other way round; Else(Offset) always jumps (it is reached at the end of a True
        // block that ran: its own block is the other outcome); Is_Bool / Is_Not_Bool(Offset, Bool) test their Bool.
        // Compare methods (0x02BEE010 / 0x02BEE028, tables 0x10351804 / 0x1035181C): 0 ==, 1 !=, 2 <=, 3 >=, 4 <, 5 >.

        /// <summary>A True / False / Is_Bool block of the move's scripts: what it tests and how it came out.</summary>
        public class ConditionSite
        {
            public string Key, Kind, Test, Block;
            public int Number;
            public int TimesTrue, TimesFalse;
            public string LastHow = "not reached";
            public List<string> Seen = new List<string>();
        }

        /// <summary>A variable (or game value) the scripts' compares read: its name, the value the run found (null:
        /// not known: the game sets it) and where that came from.</summary>
        public class TestedVariable
        {
            public uint Id;
            public string Name, Source = "not set by the scripts";
            public double? Value;
            public bool Int;
        }

        /// <summary>Conditions forced from the Conditions panel (site key -> outcome); the rest are Auto.</summary>
        public Dictionary<string, bool> ConditionOverrides = new Dictionary<string, bool>();
        /// <summary>Values given in the Conditions panel for variables / game values the scripts don't set (or read from the
        /// game with a _Get command).</summary>
        public Dictionary<uint, double> VariableValues = new Dictionary<uint, double>();
        public List<ConditionSite> Sites = new List<ConditionSite>();
        public Dictionary<uint, TestedVariable> Tested = new Dictionary<uint, TestedVariable>();
        readonly Dictionary<ICommand, ConditionSite> siteOf = new Dictionary<ICommand, ConditionSite>();
        Dictionary<uint, double?> condVars = new Dictionary<uint, double?>();
        bool? cond;                 // this script's condition (null: not known)
        string condHow = "";
        int loopMode;               // a thread's Effect_Loop mode (1 / 2)

        const uint INT_VAR_CMP = 0x477705C2, FLOAT_VAR_CMP = 0x2DA7E2B6, FLOAT_VAR_CMP_VAR = 0x377D36CB, INT_VAR_CMP_VAR = 0x5DADD1BF,
            INT_VAR_CMP_TYPE = 0x2AAAE129, FLOAT_VAR_CMP_TYPE = 0x407A065D, INT_CMP = 0x5E6C3483, INT_CMP_VAR = 0x44B6E0FE,
            INT_CMP_TYPE_TYPE = 0x33B1D068, FLOAT_CMP = 0x34BCD3F7, FLOAT_CMP_VAR = 0x2E66078A, IS_FLAG = 0xA21BC6EA,
            INT_NONZERO = 0xED4B60E1, CONST_CMP = 0x5961371C, IS_RANDOM = 0xCD0D7079, INPUT_CMP = 0xD41CE3F4,
            IF_SE_PLAYING = 0xD97D2806, IF_STATUS_SE_PLAYING = 0xA0FA2515, IF_SOUND_VARIATION = 0x7FCE1BCF, IS_PLAYING = 0x372CCA43,
            IS_PLAYING_STATUS = 0xDE961532, IS_BOOL = 0x47810508, IS_NOT_BOOL = 0xC31DF569,
            SET_INT = 0xF38E805D, ADD_INT = 0xA873499D, INC_INT = 0x8827F88C, ON_FLAG = 0x661B30DA, OFF_FLAG = 0x17232732,
            SUB_FLOAT_2 = 0x918F61CD, NEW_VAR = 0xA321746C,
            HIT_CHECK = 0x92753431, GOT_HIT_CHECK = 0xE7D4FE23;     // v1.7.42: the hit checks are a block's test too
        // pseudo variables for the game values a compare reads (value kinds, inputs)
        const uint KIND_INT = 0xFF000000, KIND_FLOAT = 0xFE000000, INPUT = 0xFD000000;

        HitboxRunner Root { get { return root ?? this; } }

        static bool IsCompare(uint id)
        {
            switch (id)
            {
                case INT_VAR_CMP: case FLOAT_VAR_CMP: case FLOAT_VAR_CMP_VAR: case INT_VAR_CMP_VAR: case INT_VAR_CMP_TYPE:
                case FLOAT_VAR_CMP_TYPE: case INT_CMP: case INT_CMP_VAR: case INT_CMP_TYPE_TYPE: case FLOAT_CMP: case FLOAT_CMP_VAR:
                case IS_FLAG: case INT_NONZERO: case CONST_CMP: case IS_RANDOM: case INPUT_CMP: case IF_SE_PLAYING:
                case IF_STATUS_SE_PLAYING: case IF_SOUND_VARIATION: case IS_PLAYING: case IS_PLAYING_STATUS:
                    return true;
            }
            return false;
        }

        /// <summary>Numbers the True / False / Is_Bool blocks of a script (and the scripts it calls) in their written
        /// order, so a block keeps its key (and its forced outcome) from one run to the next.</summary>
        void ScanSites(IList<ICommand> list, string prefix, string kind, Func<uint, IList<ICommand>> get, HashSet<object> seen, int depth)
        {
            if (list == null || !seen.Add(list) || depth > 8) return;
            int n = 0;
            string test = null;
            foreach (var ic in list)
            {
                var c = ic as ACMDCommand;
                if (c == null) continue;
                if (IsCompare(c.Ident) || c.Ident == HIT_CHECK || c.Ident == GOT_HIT_CHECK) test = Text(c);
                else if (c.Ident == TRUE || c.Ident == FALSE || c.Ident == IS_BOOL || c.Ident == IS_NOT_BOOL)
                {
                    if (siteOf.ContainsKey(c)) continue;
                    var site = new ConditionSite
                    {
                        Key = prefix + "#" + (n++), Kind = kind, Block = Text(c), Number = Sites.Count + 1,
                        Test = c.Ident == IS_BOOL || c.Ident == IS_NOT_BOOL ? Text(c) : test ?? "(no compare before it)",
                    };
                    Sites.Add(site);
                    siteOf[c] = site;
                }
                else if ((c.Ident == CALL1 || c.Ident == CALL2) && get != null && c.Parameters.Count > 0)
                {
                    uint crc = (uint)I(c.Parameters[0]);
                    IList<ICommand> sub = null;
                    try { sub = get(crc); } catch (Exception) { }
                    ScanSites(sub, kind + "/0x" + crc.ToString("X8"), kind, get, seen, depth + 1);
                }
            }
        }

        void PrepareConditions(IList<ICommand> commands)
        {
            Sites.Clear(); Tested.Clear(); siteOf.Clear(); condVars.Clear();
            var seen = new HashSet<object>();
            ScanSites(commands, Kind, Kind, GetScript, seen, 0);
            foreach (var o in Others)
                if (o != null && o.Commands != null) ScanSites(o.Commands, o.Kind, o.Kind, o.GetScript, seen, 0);
        }

        string VarName(object o)
        {
            uint id = (uint)I(o);
            if ((id & 0xFF000000) == KIND_INT) return "int value kind " + (id & 0xFFFF);
            if ((id & 0xFF000000) == KIND_FLOAT) return "float value kind " + (id & 0xFFFF);
            if ((id & 0xFF000000) == INPUT) return "input " + (id & 0xFF) + " (target " + ((id >> 8) & 0xFF) + ")";
            string s = o is FighterVariable ? o.ToString() : null;
            return string.IsNullOrEmpty(s) ? "0x" + id.ToString("X8") : s;
        }

        /// <summary>A variable's value now: the scripts' own write, else the panel's value, else not known.</summary>
        double? Read(uint id, string name, bool isInt, out string how)
        {
            var R = Root;
            TestedVariable tv;
            if (!R.Tested.TryGetValue(id, out tv)) R.Tested[id] = tv = new TestedVariable { Id = id, Name = name, Int = isInt };
            double? v;
            double u;
            if (condVars.TryGetValue(id, out v) && v.HasValue)
            {
                tv.Value = v; tv.Source = "set by the script";
                how = name + " = " + v.Value.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture);
                return v;
            }
            if (R.VariableValues.TryGetValue(id, out u))
            {
                tv.Value = u; tv.Source = "given in the panel";
                how = name + " = " + u.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture) + " (given)";
                return u;
            }
            if (condVars.ContainsKey(id)) tv.Source = "read from the game (a _Get command)";
            how = name + " not known";
            return null;
        }

        double? ReadVar(object o, bool isInt, out string how)
        {
            return Read((uint)I(o), VarName(o), isInt, out how);
        }

        static bool? Compare(double a, int method, double b)
        {
            switch (method)
            {
                case 0: return a == b;
                case 1: return a != b;
                case 2: return a <= b;
                case 3: return a >= b;
                case 4: return a < b;
                case 5: return a > b;
            }
            return null;
        }

        /// <summary>A compare command's result from the values known (null: not known).</summary>
        bool? Evaluate(ACMDCommand c, IList<object> p, out string how)
        {
            how = "";
            string h1 = "", h2 = "";
            double? a = null, b = null;
            int m = 0;
            bool isInt = false;
            Func<int, bool, uint, double?> kind = (i, isI, tag) =>
            {
                uint id = tag | ((uint)I(p[i]) & 0xFFFF);
                string hh;
                var r = Read(id, VarName(id), isI, out hh);
                if (h1.Length == 0) h1 = hh; else h2 = hh;
                return r;
            };
            Func<int, bool, double?> rv = (i, isI) =>
            {
                string hh;
                var r = ReadVar(p[i], isI, out hh);
                if (h1.Length == 0) h1 = hh; else h2 = hh;
                return r;
            };
            switch (c.Ident)
            {
                case INT_VAR_CMP: if (p.Count < 3) return null; isInt = true; a = rv(0, true); m = I(p[1]); b = I(p[2]); break;
                case FLOAT_VAR_CMP: if (p.Count < 3) return null; a = rv(0, false); m = I(p[1]); b = F(p[2]); break;
                case FLOAT_VAR_CMP_VAR: if (p.Count < 3) return null; a = rv(0, false); m = I(p[1]); b = rv(2, false); break;
                case INT_VAR_CMP_VAR: if (p.Count < 3) return null; isInt = true; a = rv(0, true); m = I(p[1]); b = rv(2, true); break;
                case INT_VAR_CMP_TYPE: if (p.Count < 3) return null; isInt = true; a = rv(0, true); m = I(p[1]); b = kind(2, true, KIND_INT); break;
                case FLOAT_VAR_CMP_TYPE: if (p.Count < 3) return null; a = rv(0, false); m = I(p[1]); b = kind(2, false, KIND_FLOAT); break;
                case INT_CMP: if (p.Count < 3) return null; isInt = true; a = kind(0, true, KIND_INT); m = I(p[1]); b = F(p[2]); break;
                case INT_CMP_VAR: if (p.Count < 3) return null; isInt = true; a = kind(0, true, KIND_INT); m = I(p[1]); b = rv(2, true); break;
                case INT_CMP_TYPE_TYPE: if (p.Count < 3) return null; isInt = true; a = kind(0, true, KIND_INT); m = I(p[1]); b = kind(2, true, KIND_INT); break;
                case FLOAT_CMP: if (p.Count < 3) return null; a = kind(0, false, KIND_FLOAT); m = I(p[1]); b = F(p[2]); break;
                case FLOAT_CMP_VAR: if (p.Count < 3) return null; a = kind(0, false, KIND_FLOAT); m = I(p[1]); b = rv(2, false); break;
                case CONST_CMP: if (p.Count < 3) return null; a = F(p[0]); m = I(p[1]); b = F(p[2]); break;
                case IS_FLAG:
                case INT_NONZERO:
                    if (p.Count < 1) return null;
                    a = rv(0, true); m = 1; b = 0; isInt = true; break;
                case INPUT_CMP:
                    {
                        if (p.Count < 4) return null;
                        uint id = INPUT | (((uint)I(p[0]) & 0xFF) << 8) | ((uint)I(p[1]) & 0xFF);
                        string hh;
                        a = Read(id, VarName(id), false, out hh); h1 = hh;
                        m = I(p[2]); b = F(p[3]);
                        break;
                    }
                case IS_RANDOM: how = "random (" + (p.Count > 0 ? F(p[0]).ToString("0.###", System.Globalization.CultureInfo.InvariantCulture) : "?") + ")"; return null;
                default: how = "the game's sound state"; return null;
            }
            how = h1 + (h2.Length > 0 ? ", " + h2 : "");
            if (!a.HasValue || !b.HasValue) return null;
            double x = a.Value, y = b.Value;
            if (isInt) { x = Math.Truncate(x); y = Math.Truncate(y); }
            return Compare(x, m, y);
        }

        /// <summary>A block's outcome: forced in the panel, else the compare's result, else the default (If conditions
        /// true). Recorded on its site.</summary>
        bool Decide(ACMDCommand c, bool? auto, string autoHow)
        {
            var R = Root;
            ConditionSite site;
            R.siteOf.TryGetValue(c, out site);
            bool forced, outcome;
            string how;
            if (site != null && R.ConditionOverrides.TryGetValue(site.Key, out forced)) { outcome = forced; how = "forced " + (forced ? "true" : "false"); }
            else if (auto.HasValue) { outcome = auto.Value; how = "auto: " + autoHow; }
            else { outcome = ConditionsTrue; how = "not known (" + (autoHow.Length > 0 ? autoHow : "nothing to read") + "): the default, " + (ConditionsTrue ? "true" : "false"); }
            if (site != null)
            {
                if (outcome) site.TimesTrue++; else site.TimesFalse++;
                site.LastHow = how;
                if (site.Seen.Count < 40) site.Seen.Add("frame " + gameFrame + ": " + (outcome ? "true" : "false") + " (" + how + ")");
            }
            return outcome;
        }

        /// <summary>Show all outcomes: the move run once per combination of the reached conditions not forced (the first 6:
        /// up to 64 runs), each frame's hitboxes (states, from the first run) replaced by the ones of every run, each marked
        /// with the outcomes it comes out under ("C1 T, C2 F | ..." or "every outcome").</summary>
        public static void AllOutcomes(List<FrameState> states, List<ConditionSite> sites, Dictionary<string, bool> forced,
                                       Func<Dictionary<string, bool>, List<FrameState>> run, out string note)
        {
            note = "";
            var free = sites.Where(x => x.TimesTrue + x.TimesFalse > 0 && !forced.ContainsKey(x.Key)).ToList();
            if (free.Count == 0) return;
            bool cut = free.Count > 6;
            if (cut) free = free.Take(6).ToList();
            int combos = 1 << free.Count;
            var ic = System.Globalization.CultureInfo.InvariantCulture;
            var merged = new List<Dictionary<string, Tuple<HitboxData, List<string>>>>();
            for (int i = 0; i < states.Count; i++) merged.Add(new Dictionary<string, Tuple<HitboxData, List<string>>>());
            for (int m = 0; m < combos; m++)
            {
                var ov = new Dictionary<string, bool>(forced);
                var label = new List<string>();
                for (int k = 0; k < free.Count; k++)
                {
                    bool v = (m >> k & 1) != 0;
                    ov[free[k].Key] = v;
                    label.Add("C" + free[k].Number + (v ? " T" : " F"));
                }
                var r = run(ov);
                for (int i = 0; i < states.Count && i < r.Count; i++)
                    foreach (var h in r[i].Hitboxes)
                    {
                        string sig = string.Format(ic, "{0}|{1}|{2}|{3}|{4}|{5}|{6}|{7}|{8}|{9}|{10}|{11}|{12}|{13}|{14}|{15}|{16}|{17}|{18}",
                            h.Id, h.Grab, h.Command, h.Bone, h.Damage, h.Angle, h.KBG, h.WBKB, h.BKB, h.Size, h.X, h.Y, h.Z, h.X2, h.Y2, h.Z2, h.KBMin, h.KBMax, h.Hold);
                        Tuple<HitboxData, List<string>> t;
                        if (!merged[i].TryGetValue(sig, out t)) merged[i][sig] = t = Tuple.Create(h, new List<string>());
                        t.Item2.Add(string.Join(", ", label.ToArray()));
                    }
            }
            for (int i = 0; i < states.Count; i++)
                states[i].Hitboxes = merged[i].Values.Select(t =>
                {
                    var h = t.Item1.Clone();
                    h.Outcome = t.Item2.Count == combos ? "every outcome" : string.Join(" | ", t.Item2.ToArray());
                    return h;
                }).ToList();
            note = string.Format("  All outcomes: {0} runs ({1}){2}.", combos, string.Join(", ", free.Select(x => "C" + x.Number).ToArray()),
                cut ? "; the conditions after the 6th stay as set" : "");
        }

        /// <summary>The variable commands' effect on the values the compares read (SET_INT / ADD_INT / INC_INT /
        /// ON_FLAG / OFF_FLAG / SET_FLOAT / SUB_FLOAT_2, New_Var's initial value; a _Get command's variable: read from the
        /// game, not known here). ADD_FLOAT does nothing in this game (docs).</summary>
        void TrackVariables(ACMDCommand c, IList<object> p)
        {
            Func<int, uint> id = i => (uint)I(p[i]);
            double? v;
            switch (c.Ident)
            {
                case SET_INT: if (p.Count >= 2) condVars[id(1)] = I(p[0]); return;
                case ADD_INT: if (p.Count >= 2) condVars[id(1)] = condVars.TryGetValue(id(1), out v) && v.HasValue ? v + I(p[0]) : null; return;
                case INC_INT: if (p.Count >= 1) condVars[id(0)] = condVars.TryGetValue(id(0), out v) && v.HasValue ? v + 1 : null; return;
                case ON_FLAG: if (p.Count >= 1) condVars[id(0)] = 1; return;
                case OFF_FLAG: if (p.Count >= 1) condVars[id(0)] = 0; return;
                case SET_FLOAT: if (p.Count >= 2) condVars[id(1)] = F(p[0]); return;
                case SUB_FLOAT_2:
                    if (p.Count >= 2)
                    {
                        double? s2;
                        condVars[id(0)] = condVars.TryGetValue(id(0), out v) && v.HasValue && condVars.TryGetValue(id(1), out s2) && s2.HasValue ? v - s2 : null;
                    }
                    return;
                case NEW_VAR: if (p.Count >= 3 && !condVars.ContainsKey(id(0))) condVars[id(0)] = F(p[2]); return;
                case MOTION_GET: return;        // v1.7.43: MotionGet set it (or left it as it was: What above 2)
            }
            string name = null;
            try { name = c.Name; } catch (Exception) { }
            if (name != null && name.EndsWith("_Get"))
            {
                string[] syn = null;
                try { syn = c.ParamSyntax; } catch (Exception) { }
                if (syn != null)
                    for (int i = 0; i < syn.Length && i < p.Count; i++)
                        if (syn[i].Trim().StartsWith("Variable") || syn[i].Trim().EndsWith("Variable"))   // Got_Hit_Get's AttackerVariable
                            condVars[(uint)I(p[i])] = null;
            }
        }

        // ---- the effect script's commands (v1.5.0): effects, sword trails, screen events ------------------------------
        class EffectState
        {
            public List<EffectData> Live = new List<EffectData>();
            public List<EffectData> All = new List<EffectData>();
            public List<TrailData> Trails = new List<TrailData>();
            public List<TrailData> AllTrails = new List<TrailData>();
            public List<ScreenEvent> Screen = new List<ScreenEvent>();
            public List<ScreenEvent> AllScreen = new List<ScreenEvent>();
            public EffectData Last;
        }
        EffectState fx = new EffectState();

        /// <summary>Every effect the last Run started (one entry each, with its end), every trail, every screen event.</summary>
        public List<EffectData> AllEffects { get { return fx.All; } }
        public List<TrailData> AllTrails { get { return fx.AllTrails; } }
        public List<ScreenEvent> AllScreen { get { return fx.AllScreen; } }

        enum FxKind { None, Spawn, Off, OffAll, OffLast, Detach, Last, Trail, TrailOff, TrailStop, Screen, Note, Overlay, Vis, Outline, Shell }

        /// <summary>What an effect command does and where its parameters are, from its name and its parameters' names
        /// (Events.cfg's syntax, from the ACMD events sheet: no fixed positions guessed).</summary>
        class FxCmd
        {
            public FxKind Kind;
            public bool Follow, World, Flip, Light, Particle;
            public bool Camera;         // v1.7.6: Effect_Camera
            public int Mode = -1, Frames = -1;
            public int Target = -1, Tint = -1, FadeIn = -1, Flash = -1;     // v1.7.13: Outline_Set / Mesh_Visibility
            public int Width = -1, Blend = -1;                              // v1.7.14: Outline_Shell
            public string Op;           // v1.6.2: an overlay / visibility command's operation
            public bool Persist;        // v1.7.43: Trail_Start (a persistent trail, by its ID: Id)
            public int Id = -1;
            public int G = -1, GL = -1, Work = -1, Bone = -1, BoneHash = -1, X = -1, Y = -1, Z = -1, RX = -1, RY = -1,
                RZ = -1, Size = -1, Term = -1, R = -1, Gr = -1, B = -1, Alpha = -1, Rate = -1, Fade = -1,
                B1 = -1, B2 = -1, Blur = -1, T1 = -1, T2 = -1, T1W = -1, T2W = -1, Shader = -1;
        }
        static readonly Dictionary<uint, FxCmd> fxCmds = new Dictionary<uint, FxCmd>();
        static readonly HashSet<string> followNames = new HashSet<string>(StringComparer.OrdinalIgnoreCase) {
            // the conventional names of the developers' EFFECT_FOLLOW* (the ACMD events sheet)
            "External_Graphic", "External_Graphic_Effect2", "Graphic_Effect4", "Graphic_Effect5", "Graphic_Effect6" };
        static readonly HashSet<string> screenNames = new HashSet<string>(StringComparer.OrdinalIgnoreCase) {
            "Screen_Tint", "Screen_Tint2", "Limited_Screen_Tint", "End_Screen_Tint", "Color_Overlay", "FLASH_NO_STOP",
            "FLASH_OFF", "Flash_Light_Effect", "Change_Flash_Light_Color", "LIGHT_AXIS", "LIGHT_AXIS_FRM", "LIGHT_OFF",
            "SET_LIGHT_LENGTH", "SET_LIGHT_RADIUS", "EFFECT_LIGHT_END", "Aesthetic_Wind_Effect", "Aesthetic_Wind_Effect2",
            "Aesthetic_Wind_Effect3", "Terminate_Wind_Effect", "Pause_Graphic_Effect_Animation", "EFFECT_RESUME",
            "EFFECT_REQ_LINE_CIRCLE", "EFFECT_REQ_LINE_CIRCLE_OFFSET", "EFFECT_REMOVE_LINE_CIRCLE", "EFFECT_SYNC_SCALE",
            "EFFECT_OFF_KIND_WORK", "EFFECT_DETACH_KIND_WORK", "EFFECT_CONTINUAL_OFF", "LAST_EFFECT_SET_DISABLE_SYSTEM_SLOW",
            "LAST_EFFECT_SET_OFFSET_TO_CAMERA_FLAT", "LAST_EFFECT_SET_RATE_WORK", "LAST_EFFECT_SET_SCALE_W" };

        static FxCmd Describe(ACMDCommand c)
        {
            FxCmd d;
            if (fxCmds.TryGetValue(c.Ident, out d)) return d;
            d = new FxCmd();
            string n = c.Name ?? "";
            string[] syn;
            try { syn = c.ParamSyntax.Select(x => x.Trim()).ToArray(); } catch { syn = new string[0]; }
            Func<string[], int> at = names =>
            {
                for (int i = 0; i < syn.Length; i++)
                    foreach (var nm in names)
                        if (syn[i].Equals(nm, StringComparison.OrdinalIgnoreCase)) return i;
                return -1;
            };
            string up = n.ToUpperInvariant();
            // v1.6.2: the body colour overlays / flashes (drawn on the fighter) and the visibility commands (meshes, the
            // whole model) on the timeline
            if (n == "Color_Overlay" || n == "Change_Overlay" || n == "Terminate_Overlays" || n == "FLASH_NO_STOP" ||
                n == "FLASH_OFF" || n == "Flash_Light_Effect" || n == "Change_Flash_Light_Color")
            {
                d.Kind = FxKind.Overlay;
                d.Op = n;
                d.R = at(new[] { "Red" }); d.Gr = at(new[] { "Green" }); d.B = at(new[] { "Blue" }); d.Alpha = at(new[] { "Alpha" });
                d.Fade = at(new[] { "Transition", "TransitionFrames" });
            }
            else if (n == "Outline_Set")
            {
                // v1.7.13 (exe_v46z_outline): a glow on the silhouette's edges, drawn on the model (Target 0) and listed
                d.Kind = FxKind.Outline;
                d.Target = at(new[] { "Target" });
                d.R = at(new[] { "Red" }); d.Gr = at(new[] { "Green" }); d.B = at(new[] { "Blue" }); d.Alpha = at(new[] { "Alpha" });
                d.Tint = at(new[] { "Tint" }); d.Frames = at(new[] { "Frames" }); d.FadeIn = at(new[] { "FadeIn" });
                d.Fade = at(new[] { "FadeOut" }); d.Flash = at(new[] { "Flash" });
            }
            else if (n == "Outline_Shell")
            {
                // v1.7.14 (exe_v46z_outline2): a band round the silhouette, outside it, drawn round the model (Target 0)
                d.Kind = FxKind.Shell;
                d.Target = at(new[] { "Target" });
                d.R = at(new[] { "Red" }); d.Gr = at(new[] { "Green" }); d.B = at(new[] { "Blue" }); d.Alpha = at(new[] { "Alpha" });
                d.Width = at(new[] { "Width" }); d.Frames = at(new[] { "Frames" }); d.FadeIn = at(new[] { "FadeIn" });
                d.Fade = at(new[] { "FadeOut" }); d.Flash = at(new[] { "Flash" }); d.Blend = at(new[] { "Blend" });
            }
            else if (n == "Mesh_Visibility")
            {
                // v1.7.13 (exe_v46z_outline): a mesh hidden / shown by name over the groups and the animation
                d.Kind = FxKind.Vis;
                d.Op = n;
                d.Target = at(new[] { "Target" });
                d.X = at(new[] { "Mesh" }); d.Y = at(new[] { "Visible" });
            }
            else if (n == "Model_Changer" || n == "VIS_SET_DEFAULT" || n == "VIS_BACK_DEFAULT" || n == "VIS_RESET_DEFAULT" || n == "Visibility")
            {
                d.Kind = FxKind.Vis;
                d.Op = n;
                d.X = at(new[] { "ChangerID", "Group" }); d.Y = at(new[] { "ChangerState", "State" });
            }
            else if (n == "Effect_Camera")
            {
                // v1.7.6 (exe_v46z_camfx): an effect attached to the camera: drawn in front of the viewer's view
                d.Kind = FxKind.Spawn;
                d.Camera = true;
                d.World = true;
                d.G = at(new[] { "Graphic" });
                d.X = at(new[] { "X" }); d.Y = at(new[] { "Y" }); d.Z = at(new[] { "Z" });
                d.RX = at(new[] { "XRot" }); d.RY = at(new[] { "YRot" }); d.RZ = at(new[] { "ZRot" });
                d.Size = at(new[] { "Size" });
                d.Mode = at(new[] { "Mode" }); d.Frames = at(new[] { "Frames" });
            }
            else if (screenNames.Contains(n))
                d.Kind = FxKind.Screen;
            else if (n == "Terminate_Graphic_Effect" || n == "EFFECT_REMOVE_COMMON")
            {
                d.Kind = FxKind.Off;
                d.G = at(new[] { "Graphic", "CommonEffectId" });
            }
            else if (n == "EFFECT_OFF" || n == "EFFECT_REMOVE_ATTR")
                d.Kind = FxKind.OffAll;
            else if (n == "EFFECT_OFF_HANDLE")
                d.Kind = FxKind.OffLast;
            else if (n == "EFFECT_DETACH_KIND")
            {
                d.Kind = FxKind.Detach;
                d.G = at(new[] { "Graphic" });
            }
            else if (up.StartsWith("LAST_EFFECT_SET_") || up == "LAST_PARTICLE_SET_COLOR")
            {
                d.Kind = FxKind.Last;
                d.Particle = up == "LAST_PARTICLE_SET_COLOR";
                d.R = at(new[] { "Red", "R" }); d.Gr = at(new[] { "Green", "G" }); d.B = at(new[] { "Blue", "B" });
                d.Alpha = at(new[] { "Alpha" }); d.Rate = at(new[] { "Rate" });
                d.X = at(new[] { "ScaleX" }); d.Y = at(new[] { "ScaleY" }); d.Z = at(new[] { "ScaleZ" });
            }
            else if (n == "Terminate_Sword_Glow")
            {
                d.Kind = FxKind.TrailOff;
                d.Fade = at(new[] { "FadeTime" });
            }
            else if (n == "Trail_Stop")
            {
                // v1.7.43 (motion_trail v1): this object's persistent trails of ID (-1 all) fade over FadeTime
                d.Kind = FxKind.TrailStop;
                d.Id = at(new[] { "ID" });
                d.Fade = at(new[] { "FadeTime" });
            }
            else if (at(new[] { "Bone1" }) >= 0 && at(new[] { "Bone2" }) >= 0)
            {
                d.Kind = FxKind.Trail;
                d.B1 = at(new[] { "Bone1" }); d.B2 = at(new[] { "Bone2" });
                d.Blur = at(new[] { "BlurLength", "BlurLen" });
                d.G = at(new[] { "Graphic", "Effect" });
                d.T1 = at(new[] { "Texture", "Texture1" }); d.T2 = at(new[] { "Texture2" });
                d.T1W = at(new[] { "TextureWork", "Texture1Work" }); d.T2W = at(new[] { "Texture2Work" });
                d.Shader = at(new[] { "Shader" });
                if (n == "Trail_Start") { d.Persist = true; d.Id = at(new[] { "ID" }); }    // v1.7.43
            }
            else
            {
                d.G = at(new[] { "Graphic", "GFXRight", "Effect", "EffectR" });
                d.Work = at(new[] { "GraphicWork" });
                d.Bone = at(new[] { "Bone" });
                d.BoneHash = at(new[] { "BoneNameHash" });
                bool world = up.StartsWith("EFFECT_GLOBAL") || up.StartsWith("EM_EFFECT");
                // (v1.7.2) sound commands (Sound_Effect, Stop_Sound_Effect, ...: the sound script runs now) aren't effects
                bool named = (up.Contains("EFFECT") || up.Contains("GRAPHIC")) && !up.Contains("SOUND");
                if (named && (d.G == 0 || d.Work == 0) && (d.Bone >= 0 || d.BoneHash >= 0 || world))
                {
                    d.Kind = FxKind.Spawn;
                    d.World = world;
                    d.Follow = followNames.Contains(n) || up.Contains("FOLLOW") || up.Contains("FLW");
                    d.GL = at(new[] { "GFXLeft", "EffectL" });
                    d.Flip = d.GL >= 0;
                    d.X = at(new[] { "X" }); d.Y = at(new[] { "Y" }); d.Z = at(new[] { "Z" });
                    d.RX = at(new[] { "XRot", "RotX" }); d.RY = at(new[] { "YRot", "RotY" }); d.RZ = at(new[] { "ZRot", "RotZ" });
                    d.Size = at(new[] { "Size", "Scale" });
                    d.Term = at(new[] { "Terminate" });
                    d.R = at(new[] { "Red" }); d.Gr = at(new[] { "Green" }); d.B = at(new[] { "Blue" });
                    d.Alpha = at(new[] { "Alpha" });
                    d.Light = at(new[] { "LightIntensity" }) >= 0;   // EFFECT_LIGHT / _FOLLOW_LIGHT: a light's colour
                    d.Rate = at(new[] { "Rate" });          // v1.6.1: a spawn with its own rate (EFFECT_FLW_POS_STRENGTH)
                }
                else if (named && (up.Contains("EFFECT") || up.Contains("TRACE")))
                    d.Kind = FxKind.Note;
            }
            fxCmds[c.Ident] = d;
            return d;
        }

        static string Text(ACMDCommand c)
        {
            try { return c.ToString(); } catch { return c.Name; }
        }

        void EffectCommand(ACMDCommand cmd, IList<object> p)
        {
            var d = Describe(cmd);
            if (d.Kind == FxKind.None) return;
            Func<int, float, float> fl = (i, def) => i >= 0 && i < p.Count ? F(p[i]) : def;
            Func<int, int> it = i => i >= 0 && i < p.Count ? I(p[i]) : 0;
            var r = root ?? this;
            var fs = r.fx;
            switch (d.Kind)
            {
                case FxKind.Spawn:
                    {
                        var e = new EffectData
                        {
                            Index = fs.All.Count, Command = cmd.Name, Line = Text(cmd), Script = Kind, World = d.World, Follow = d.Follow,
                            Id = d.G >= 0 ? (uint)it(d.G) : 0, WorkVar = d.Work >= 0 ? (uint)it(d.Work) : 0,
                            Bone = d.Bone >= 0 ? it(d.Bone) : 0,
                            X = fl(d.X, 0), Y = fl(d.Y, 0), Z = fl(d.Z, 0), RX = fl(d.RX, 0), RY = fl(d.RY, 0), RZ = fl(d.RZ, 0),
                            Size = fl(d.Size, 1), Terminate = it(d.Term),
                            StartFrame = r.gameFrame, SpawnAnimFrame = (float)(r.animFrame - 1),
                        };
                        if (d.Camera)
                        {
                            e.Camera = true;
                            e.CamMode = d.Mode >= 0 ? it(d.Mode) : 0;
                            if (e.CamMode < 0 || e.CamMode > 2) e.CamMode = 0;
                            e.CamFrames = d.Frames >= 0 ? Math.Max(0, it(d.Frames)) : 0;
                        }
                        if (d.Work >= 0) e.Id = 0;
                        if (d.BoneHash >= 0) e.Bone = -1;
                        if (d.Flip) { e.HasLeft = true; e.IdLeft = (uint)it(d.GL); }
                        if (d.R >= 0 && !d.Light) { e.HasColor = true; e.R = fl(d.R, 1); e.G = fl(d.Gr, 1); e.B = fl(d.B, 1); e.SetColour255(); }
                        if (d.Alpha >= 0) { e.HasAlpha = true; e.A = fl(d.Alpha, 1); e.CA = e.A / 100; }
                        if (d.Rate >= 0) e.Rate = fl(d.Rate, 1);
                        fs.Live.Add(e);
                        fs.All.Add(e);
                        fs.Last = e;
                        break;
                    }
                case FxKind.Off:
                    {
                        uint id = (uint)it(d.G);
                        foreach (var e in fs.Live.Where(x => x.Id == id || (x.HasLeft && x.IdLeft == id)).ToList())
                            End(e, "terminated (" + cmd.Name + ")");
                        break;
                    }
                case FxKind.OffAll:
                    foreach (var e in fs.Live.ToList()) End(e, "terminated (" + cmd.Name + ")");
                    break;
                case FxKind.OffLast:
                    if (fs.Last != null && fs.Live.Contains(fs.Last)) End(fs.Last, "terminated (" + cmd.Name + ")");
                    break;
                case FxKind.Detach:
                    {
                        uint id = (uint)it(d.G);
                        foreach (var e in fs.Live.Where(x => x.Id == id && x.Follow && x.DetachFrame < 0))
                        {
                            e.DetachFrame = r.gameFrame;
                            e.DetachAnimFrame = (float)(r.animFrame - 1);
                        }
                        break;
                    }
                case FxKind.Last:
                    {
                        var e = fs.Last;
                        if (e == null) break;
                        if (d.R >= 0 && d.Particle)
                        {
                            // LAST_PARTICLE_SET_COLOR: multipliers as they are (0-1.5), on top of the effect's colour
                            e.HasParticleColor = true; e.PR = fl(d.R, 1); e.PG = fl(d.Gr, 1); e.PB = fl(d.B, 1);
                        }
                        else if (d.R >= 0) { e.HasColor = true; e.R = fl(d.R, 1); e.G = fl(d.Gr, 1); e.B = fl(d.B, 1); e.SetColour255(); }
                        if (d.Alpha >= 0) { e.HasAlpha = true; e.A = fl(d.Alpha, 1); e.CA = e.A / 100; }
                        if (d.Rate >= 0) e.Rate = fl(d.Rate, 1);
                        if (d.X >= 0) { e.HasScale = true; e.SX = fl(d.X, 1); e.SY = fl(d.Y, 1); e.SZ = fl(d.Z, 1); }
                        break;
                    }
                case FxKind.Trail:
                    {
                        var t = new TrailData
                        {
                            Index = fs.AllTrails.Count, Command = cmd.Name, Line = Text(cmd), Script = Kind,
                            Bone1 = it(d.B1), X1 = fl(d.B1 + 1, 0), Y1 = fl(d.B1 + 2, 0), Z1 = fl(d.B1 + 3, 0),
                            Bone2 = it(d.B2), X2 = fl(d.B2 + 1, 0), Y2 = fl(d.B2 + 2, 0), Z2 = fl(d.B2 + 3, 0),
                            Blur = it(d.Blur), Graphic = d.G >= 0 ? (uint)it(d.G) : 0, StartFrame = r.gameFrame,
                            Texture1 = d.T1 >= 0 ? it(d.T1) : d.T1W >= 0 ? -1 : 0, Texture2 = d.T2 >= 0 ? it(d.T2) : d.T2W >= 0 ? -1 : 0,
                            Shader = d.Shader >= 0 ? it(d.Shader) : 1,
                        };
                        if (fs.Trails.Any(x => x.Held && x.EndFrame < 0)) break;     // v1.7.37: Effect_Loop 2 holds one
                        if (d.Persist)
                        {
                            // v1.7.43 Trail_Start: up until Trail_Stop with its ID (Terminate_Sword_Glow, the move's end and
                            // the other trails leave it); the same ID replaces it; 16 at most (a 17th: nothing)
                            int pid = it(d.Id);
                            foreach (var o in fs.Trails.Where(x => x.Persistent && x.PersistId == pid && x.EndFrame < 0))
                            { o.EndFrame = r.gameFrame; o.Fade = 0; }
                            if (fs.Trails.Count(x => x.Persistent && !(x.EndFrame >= 0 && x.Fade == 0)) >= 16) break;
                            t.Persistent = true; t.PersistId = pid;
                            fs.Trails.Add(t);
                            fs.AllTrails.Add(t);
                            break;
                        }
                        t.Held = loopMode == 2;
                        foreach (var o in fs.Trails.Where(x => x.EndFrame < 0 && !x.Persistent)) o.EndFrame = r.gameFrame;   // one at a time
                        fs.Trails.Add(t);
                        fs.AllTrails.Add(t);
                        break;
                    }
                case FxKind.TrailOff:
                    foreach (var t in fs.Trails.Where(x => x.EndFrame < 0 && !x.Held && !x.Persistent))
                    {
                        t.EndFrame = r.gameFrame;
                        t.Fade = Math.Max(0, it(d.Fade));
                    }
                    break;
                case FxKind.TrailStop:
                    {
                        int pid = it(d.Id);
                        foreach (var t in fs.Trails.Where(x => x.Persistent && x.EndFrame < 0 && (pid == -1 || x.PersistId == pid)))
                        {
                            t.EndFrame = r.gameFrame;
                            t.Fade = Math.Max(0, it(d.Fade));
                        }
                        break;
                    }
                case FxKind.Overlay:
                    {
                        var ov = r.overlay;
                        string op = d.Op;
                        if (op == "Terminate_Overlays" || op == "FLASH_OFF")
                            ov.Set(r.gameFrame, null, 0);
                        else
                        {
                            var c = new[] { fl(d.R, 255) / 255, fl(d.Gr, 255) / 255, fl(d.B, 255) / 255, fl(d.Alpha, 255) / 255 };
                            bool change = op == "Change_Overlay" || op == "Change_Flash_Light_Color";
                            bool light = op == "Flash_Light_Effect" || op == "Change_Flash_Light_Color";
                            ov.Light = light;
                            ov.Set(r.gameFrame, c, change ? Math.Max(0, it(d.Fade)) : 0);
                        }
                        var ev = new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) };
                        fs.Screen.Add(ev);
                        fs.AllScreen.Add(ev);
                        break;
                    }
                case FxKind.Outline:
                    {
                        if (it(d.Target) == 0)
                            r.outline.Set(r.gameFrame, fl(d.R, 255), fl(d.Gr, 255), fl(d.B, 255), fl(d.Alpha, 0), fl(d.Tint, 0),
                                          it(d.Frames), it(d.FadeIn), it(d.Fade), it(d.Flash));
                        var ev = new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) + (it(d.Target) == 0 ? "" : "  (another object: listed only)") };
                        fs.Screen.Add(ev);
                        fs.AllScreen.Add(ev);
                        break;
                    }
                case FxKind.Shell:
                    {
                        if (it(d.Target) == 0)
                            r.shell.Set(r.gameFrame, fl(d.R, 255), fl(d.Gr, 255), fl(d.B, 255), fl(d.Alpha, 0), fl(d.Width, 0),
                                        it(d.Frames), it(d.FadeIn), it(d.Fade), it(d.Flash), it(d.Blend));
                        var ev = new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) + (it(d.Target) == 0 ? "" : "  (another object: listed only)") };
                        fs.Screen.Add(ev);
                        fs.AllScreen.Add(ev);
                        break;
                    }
                case FxKind.Vis:
                    if (d.Op == "Mesh_Visibility")
                    {
                        var vs = r.vis;
                        if (it(d.Target) == 0)
                        {
                            uint mesh = unchecked((uint)it(d.X));
                            int v = it(d.Y);
                            if (mesh == 0xFFFFFFFF) vs.Meshes.Clear();
                            else if (v == 2) vs.Meshes.Remove(mesh);
                            else vs.Meshes[mesh] = v != 0 ? 1 : 0;
                        }
                        vs.Events.Add(new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) });
                        break;
                    }
                    else
                    {
                        var vs = r.vis;
                        int g = it(d.X), st2 = d.Y >= 0 ? it(d.Y) : 0;
                        switch (d.Op)
                        {
                            case "Model_Changer": vs.Groups[g] = st2; break;
                            case "VIS_SET_DEFAULT": vs.Defaults[g] = st2; vs.Groups[g] = st2; break;
                            case "VIS_BACK_DEFAULT":
                                if (vs.Defaults.ContainsKey(g)) vs.Groups[g] = vs.Defaults[g]; else vs.Groups.Remove(g);
                                break;
                            case "VIS_RESET_DEFAULT": vs.Defaults.Remove(g); vs.Groups.Remove(g); break;
                            case "Visibility": vs.Whole = st2 != 0; break;
                        }
                        vs.Changed[d.Op == "Visibility" ? -1 : g] = r.gameFrame;
                        vs.Events.Add(new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) });
                        break;
                    }
                case FxKind.Screen:
                case FxKind.Note:
                    {
                        var ev = new ScreenEvent { Frame = r.gameFrame, Text = Text(cmd) };
                        fs.Screen.Add(ev);
                        fs.AllScreen.Add(ev);
                        break;
                    }
            }
        }

        void End(EffectData e, string why)
        {
            var fs = (root ?? this).fx;
            e.EndFrame = (root ?? this).gameFrame;
            e.EndReason = why;
            fs.Live.Remove(e);
        }

        /// <summary>v1.6.1: game frames an effect of `life` frames of its own plays at `rate` (eft's step x the rate; a rate
        /// under 1/16 taken as 1/16, as the game's trail tick floors its step).</summary>
        public static int RatedLife(int life, float rate)
        {
            if (life <= 0 || Math.Abs(rate - 1) < 1e-6f) return life;
            return Math.Max(1, (int)Math.Ceiling(life / Math.Max(1 / 16f, rate) - 1e-4));
        }

        /// <summary>One-shot effects whose play time is over end (after this frame is shown, so a 1-frame one shows).</summary>
        void ExpireEffects()
        {
            foreach (var e in fx.Live.ToList())
            {
                // v1.7.6: Effect_Camera's Frames (the game fades it out after them)
                if (e.Camera && e.CamFrames > 0 && gameFrame >= e.StartFrame + e.CamFrames - 1)
                {
                    fx.Live.Remove(e);
                    e.EndFrame = gameFrame + 1;
                    e.EndReason = "Effect_Camera's Frames (" + e.CamFrames + ")";
                    continue;
                }
                if (e.Follow && e.DetachFrame < 0) continue;
                int life = OneShotLife != null ? OneShotLife(e.Id) : 0;
                if (life < 0) continue;
                if (life == 0) life = DefaultLife;
                // v1.6.1: the effect plays at its rate (LAST_EFFECT_SET_RATE: the emitter set's step x the rate), so its
                // frames of play last life / rate game frames
                life = RatedLife(life, e.Rate);
                int from = e.DetachFrame >= 0 ? e.DetachFrame : e.StartFrame;
                if (gameFrame >= from + life - 1)
                {
                    fx.Live.Remove(e);
                    e.EndFrame = gameFrame + 1;
                    e.EndReason = (OneShotLife != null && OneShotLife(e.Id) > 0 ? "its particles' life" : "(life not known: " + DefaultLife + " frames)") +
                                  (Math.Abs(e.Rate - 1) > 1e-6f ? string.Format(System.Globalization.CultureInfo.InvariantCulture, " at rate {0:0.###}", e.Rate) : "");
                }
            }
        }
    }
}
