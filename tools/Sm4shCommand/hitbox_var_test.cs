// Variables in the Extra hitbox commands' Damage / Angle / KBG / FKB / BKB / Size (exe_v43) in SALT / Sm4shCommand
// v1.4.11 (Mono): the words they compile to (names, New_Vars, IDs, |FOLLOW / |WORLD / |NEG), the text they show
// (names on and off), decompile -> compile round trips, numbers as before, errors, the conversion the Hitbox Viewer
// uses (the executable's: tools/hitbox_var_test.py), and every new command's examples.
// Build (next to the built SM4SHCommand.exe / SALT.dll): csc -out:HvTest.exe -r:SALT.dll -r:SM4SHCommand.exe -r:<mono 4.5>/mscorlib.dll
// -r:<mono 4.5>/System.dll -r:<mono 4.5>/System.Core.dll -nostdlib hitbox_var_test.cs. Run: mono HvTest.exe Events.cfg Aliases
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;

class HvTest
{
    static int fails = 0, oks = 0;

    static void Check(string what, object got, object want)
    {
        bool ok = Equals(got, want);
        if (ok) oks++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : $": got {got} (want {want})"));
    }

    static byte[] Bytes(ACMDScript s)
    {
        return s.Commands.Cast<ACMDCommand>().SelectMany(c => c.GetBytes(Endianness.Big)).ToArray();
    }

    static string Hex(byte[] b) { return BitConverter.ToString(b).Replace("-", ""); }

    static ACMDScript Compile(string text)
    {
        var s = new ACMDScript(0x1234);
        s.Serialize(text);
        return s;
    }

    // hitbox ID i on frame f of a viewer run (null: none)
    static Sm4shCommand.Viewer.HitboxData run2(List<Sm4shCommand.Viewer.FrameState> r, int f, int i)
    {
        return r[f].Hitboxes.FirstOrDefault(h => h.Id == i);
    }

    static string Error(string text)
    {
        try { Compile(text); return null; }
        catch (ACMDCompileException e) { return e.Reason; }
        catch (Exception e) { return "other: " + e.Message; }
    }

    static void LoadAliases(string dir)
    {
        foreach (var f in System.IO.Directory.GetFiles(dir, "*.txt").OrderBy(x => x))
            foreach (var raw in System.IO.File.ReadAllLines(f))
            {
                var line = raw.Trim();
                if (line.Length == 0 || line.StartsWith("#") || line.StartsWith("//")) continue;
                int eq = line.IndexOf('=');
                if (eq < 0) continue;
                string v = line.Substring(eq + 1);
                foreach (var m in new[] { "#", "//" }) { int at = v.IndexOf(m); if (at >= 0) v = v.Substring(0, at); }
                v = v.Trim();
                if (v.StartsWith("0x", StringComparison.OrdinalIgnoreCase))
                    FighterVariable.AddAlias(line.Substring(0, eq).Trim(), Convert.ToUInt32(v.Substring(2), 16));
            }
    }

    // an Extra_Special_Hitbox line with Damage ... Size given (the rest fixed)
    static string Hb(string dmg, string ang, string kbg, string fkb, string bkb, string size, string cmd = "Extra_Special_Hitbox",
                     string kb = null)
    {
        string rest = "X=0, Y=8, Z=6, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=2, " +
                      "SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, " +
                      "Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, " +
                      "NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, " +
                      (cmd == "Extra_Special_Hitbox" ? "Shape=0, " : "X2=0, Y2=8, Z2=14, ") +
                      "HitstunMul=0, HitstopMul=0, HitstopFrames=0, SelfHitstopMul=0, SelfHitstopFrames=0, DIMul=0" +
                      (kb != null ? ", " + kb : "");     // v1.7.36: KBMin, KBMax (the longer form)
        return $"{cmd}(ID=0, Part=0, Bone=0, Damage={dmg}, Angle={ang}, KBG={kbg}, FKB={fkb}, BKB={bkb}, Size={size}, {rest})";
    }

    // the words of parameters 3-8 (Damage ... Size) of the script's first command
    static string Fields(ACMDScript s)
    {
        var b = Bytes(s);
        return Hex(b.Skip(16).Take(24).ToArray());
    }

    static string Field(ACMDScript s, string name)
    {
        string t = s.Deserialize().Split('\n')[0];
        int at = t.IndexOf(", " + name + "=");
        int end = t.IndexOf(", ", at + 2);
        return t.Substring(at + 3 + name.Length, end - at - 3 - name.Length);
    }

    // ---- v1.7.37: the conditions (the game's True / False / Else flow, compares evaluated, forced outcomes, given values),
    // Hitbox_Hold, the vanilla hitbox forms and grab boxes, Change_Hitbox_Size's note, Effect_Loop, Status_Set / Hitstun_Set,
    // Body_State_Set
    static string Hbx(int id, int dmg) =>
        $"Hitbox(ID={id}, Part=0, Bone=0, Damage={dmg}, Angle=361, KBG=100, FKB=0, BKB=30, Size=5, X=0, Y=8, Z=6, Effect=0, Trip=0, Hitlag=1, " +
        "SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=2, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1)";

    // a command by name with every parameter 0 but the ones given
    static string Cmd(string name, params string[] set)
    {
        uint ident = ACMD_INFO.CMD_NAMES.First(kv => kv.Value == name).Key;
        var syn = new ACMDCommand(ident).ParamSyntax;
        var given = set.Select(x => x.Split('=')).ToDictionary(x => x[0], x => x[1]);
        return name + "(" + string.Join(", ", syn.Select(n => n.Trim() + "=" + (given.ContainsKey(n.Trim()) ? given[n.Trim()] : "0"))) + ")";
    }

    static List<Sm4shCommand.Viewer.FrameState> Run(string text, out Sm4shCommand.Viewer.HitboxRunner r, bool cond = true,
                                                     Dictionary<string, bool> force = null, Dictionary<uint, double> vals = null)
    {
        r = new Sm4shCommand.Viewer.HitboxRunner { ConditionsTrue = cond };
        if (force != null) r.ConditionOverrides = force;
        if (vals != null) r.VariableValues = vals;
        return r.Run(Compile(text).Commands, 20);
    }

    static string Ids(Sm4shCommand.Viewer.FrameState f) => string.Join(",", f.Hitboxes.Select(h => (h.Grab ? "g" : "") + h.Id).ToArray());

    // v1.7.42: Got_Hit_Check's True / Else in the Conditions tab: Auto is "not hit" (no one attacks in the viewer), forced
    // True shows the hit branch; Hit_Check no longer takes the result of a compare before it; Got_Hit_Get's two variables
    // are "read from the game" (values can be given in the panel)
    // ---- v1.7.43 (motion_trail v1): Motion_Get simulated for Target 0 (script and threads), persistent trails ------------
    static List<Sm4shCommand.Viewer.FrameState> RunK(string text, int kind, out Sm4shCommand.Viewer.HitboxRunner r, bool cond = true)
    {
        r = new Sm4shCommand.Viewer.HitboxRunner { ConditionsTrue = cond, MotionKind = kind };
        return r.Run(Compile(text).Commands, 40);
    }

    static string WritesOf(List<Sm4shCommand.Viewer.FrameState> st, uint v) =>
        string.Join(" ", st.SelectMany(f => f.Writes).Where(w => w.Variable == v).Select(w => w.GameFrame + ":" +
            w.Value.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture)).ToArray());

    static string AnimAt(List<Sm4shCommand.Viewer.FrameState> st, IEnumerable<int> games) =>
        string.Join(" ", games.Select(g => g + ":" + st[g - 1].AnimFrame.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture)).ToArray());

    const string TRAIL = "Trail_Start(ID=1, Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, " +
        "Y2=14, Z2=0, Terminate=0, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, Axis=0, " +
        "Unused=0, BlendMode=0xB, Shader=1)";
    const string GLOW = "Sword_Glow(Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, " +
        "Z2=0, Terminate=1, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, Axis=0, Unused=0, " +
        "BlendMode=0xB, Shader=1)";

    static string Tr(Sm4shCommand.Viewer.FrameState f) =>
        string.Join(",", f.Trails.OrderBy(t => t.Index).Select(t => (t.Persistent ? "P" + t.PersistId : "G") + (t.EndFrame >= 0 ? "~" + t.EndFrame + "+" + t.Fade : "")).ToArray());

    static void V1743()
    {
        Sm4shCommand.Viewer.HitboxRunner r;
        // Motion_Get in the script: What 1 the drawn frame, What 0 the animation ID, What 2 the rate
        var st = RunK("FRAME(Frames=5)\nMotion_Get(Target=0, What=1, Variable=0x1000000A)\nMotion_Get(Target=0, What=0, Variable=0x1000000B)\n" +
                      "Motion_Get(Target=0, What=2, Variable=0x1000000C)\nSet_Frame_Duration(Speed=2)\nWAIT(Frames=2)\n" +
                      "Motion_Get(Target=0, What=2, Variable=0x1000000D)\nMotion_Get(Target=0, What=1, Variable=0x1000000E)\n", 0x5F, out r);
        var w5 = st.SelectMany(f => f.Writes).First(w => w.Variable == 0x1000000A);
        Check("Motion_Get What 1 (FRAME 5): the frame the viewer draws that game frame", w5.Value == st[w5.GameFrame - 1].AnimFrame && w5.Value > 0, true);
        Check("Motion_Get What 0: the animation ID given (0x5F); What 2: the rate (1)", WritesOf(st, 0x1000000B).Split(':')[1] + " " + WritesOf(st, 0x1000000C).Split(':')[1], "95 1");
        var wr = st.SelectMany(f => f.Writes).First(w => w.Variable == 0x1000000D);
        Check("Motion_Get What 2 after Set_Frame_Duration: the rate the viewer runs the animation at", wr.Value == (float)st[wr.GameFrame - 1].Speed && wr.Value != 1, true);
        var wf = st.SelectMany(f => f.Writes).First(w => w.Variable == 0x1000000E);
        Check("... and What 1 then: still the drawn frame", wf.Value == st[wf.GameFrame - 1].AnimFrame, true);
        var nk = RunK("Motion_Get(Target=0, What=0, Variable=0x1000000B)\n", -1, out r);
        Check("What 0 with no animation ID known (no motion.mtable): nothing written, the variable 'read from the game'", WritesOf(nk, 0x1000000B), "");
        var ot = RunK("FRAME(Frames=3)\nMotion_Get(Target=2, What=1, Variable=0x1000000A)\nMotion_Get(Target=104, What=1, Variable=0x1000000B)\n" +
                      "Motion_Get(Target=13, What=0, Variable=0x1000000C)\nMotion_Get(Target=0, What=3, Variable=0x1000000D)\n", 0x5F, out r);
        Check("Other targets (2, 104, 13) read 0; What 3 writes nothing",
              WritesOf(ot, 0x1000000A).Split(':')[1] + " " + WritesOf(ot, 0x1000000B).Split(':')[1] + " " + WritesOf(ot, 0x1000000C).Split(':')[1] + " [" + WritesOf(ot, 0x1000000D) + "]", "0 0 0 []");
        // in a thread: every frame the live frame
        var th = RunK("Thread_Start(Offset=0, ID=1, Flags=0){\n    Set_Loop(Iterations=6){\n        Motion_Get(Target=0, What=1, Variable=0x1000000A)\n" +
                      "        WAIT(Frames=1)\n        Goto(Offset=0)\n    }\n}\nFRAME(Frames=2)\nSet_Frame_Duration(Speed=2)\n", 0x5F, out r);
        var tw = th.SelectMany(f => f.Writes).Where(w => w.Variable == 0x1000000A).ToList();
        Check("Motion_Get in a thread: one read a game frame from the frame after Thread_Start, each the frame drawn then (the rate change too)",
              tw.Count + " " + tw.All(w => w.Value == th[w.GameFrame - 1].AnimFrame) + " " + string.Join(",", tw.Select(w => w.GameFrame.ToString()).ToArray()),
              "6 True 2,3,4,5,6,7");
        Check("... the frames it read: " + WritesOf(th, 0x1000000A), tw.Select(w => w.Value).Distinct().Count(), 6);
        // the condition after it decides by it (Auto): If conditions true off
        string cond = "FRAME(Frames=8)\nMotion_Get(Target=0, What=1, Variable=0x1000000A)\nFloat_Var_Compare(Variable=0x1000000A, Method=5, Value=3)\n" +
                      "True(Offset=0){\n    " + Hbx(0, 10) + "\n}\nMotion_Get(Target=0, What=1, Variable=0x1000000B)\nFloat_Var_Compare(Variable=0x1000000B, Method=5, Value=30)\n" +
                      "True(Offset=0){\n    " + Hbx(1, 10) + "\n}\n";
        var cs = RunK(cond, 0x5F, out r, false);
        Check("Float_Var_Compare after Motion_Get: decided by the frame (> 3 true, > 30 false) with If conditions true off", Ids(cs[12]), "0");
        // persistent trails
        string fade = TRAIL + "\nFRAME(Frames=3)\n" + GLOW + "\nFRAME(Frames=5)\nTerminate_Sword_Glow(FadeTime=2)\nFRAME(Frames=9)\nTrail_Stop(ID=1, FadeTime=4)\n";
        var ts = RunK(fade, 0x5F, out r);
        Check("Trail_Start: up; a Sword_Glow next to it (both); Terminate_Sword_Glow ends the move's only; Trail_Stop(1, 4) fades it",
              Tr(ts[1]) + " | " + Tr(ts[3]) + " | " + Tr(ts[6]) + " | " + Tr(ts[10]),
              "P1 | P1,G | P1 | P1~" + (ts.FindIndex(f => f.Trails.Any(t => t.Persistent && t.EndFrame >= 0)) + 1) + "+4");
        int stopAt = ts.FindIndex(f => f.Trails.Any(t => t.Persistent && t.EndFrame >= 0)) + 1;
        Check("... gone once faded (4 frames after Trail_Stop); up 'for the rest of the script' without Trail_Stop",
              (ts[stopAt + 2].Trails.Count == 1) + " " + (ts[stopAt + 4].Trails.Count == 0) + " " + RunK(TRAIL + "\n", 0, out r).Last().Trails.Count, "True True 1");
        var rs = RunK(TRAIL + "\nFRAME(Frames=4)\n" + TRAIL.Replace("ID=1,", "ID=2,") + "\nFRAME(Frames=6)\n" + TRAIL + "\nFRAME(Frames=8)\nTrail_Stop(ID=-1, FadeTime=0)\nTrail_Stop(ID=5, FadeTime=3)\n", 0, out r);
        Check("two IDs at once; the same ID again replaces (the old one gone at once); Trail_Stop(-1, 0) ends both at once; an ID not up: nothing",
              string.Join(" ", rs.Take(9).Select(f => "[" + Tr(f) + "]").ToArray()) + " | " + r.AllTrails.Count, "[P1] [P1] [P1] [P1,P2] [P1,P2] [P2,P1] [P2,P1] [] [] | 3");
        var full = string.Join("\n", Enumerable.Range(1, 17).Select(i => TRAIL.Replace("ID=1,", "ID=" + i + ","))) + "\n";
        var fs = RunK(full, 0, out r);
        Check("16 at most: a 17th Trail_Start does nothing", fs[2].Trails.Count + " " + fs[2].Trails.Any(t => t.PersistId == 17), "16 False");
        var hold = RunK("Thread_Start(Offset=0, ID=1, Flags=0){\n    " + GLOW + "\n    WAIT(Frames=20)\n}\nEffect_Loop(ID=1, Mode=2, FadeTime=0)\nFRAME(Frames=3)\n" + TRAIL + "\n" +
                        "FRAME(Frames=6)\nEffect_Loop(ID=1, Mode=0, FadeTime=0)\n" + TRAIL + "\nFRAME(Frames=8)\nEffect_Loop(ID=-1, Mode=0, FadeTime=0)\n", 0, out r);
        Check("Effect_Loop Mode 2's held trail blocks Trail_Start; once it stops, Trail_Start works; Effect_Loop's stop leaves the persistent one",
              Tr(hold[4]) + " | " + Tr(hold[7]) + " | " + Tr(hold[9]), "G | P1 | P1");
    }

    static void V1742()
    {
        Sm4shCommand.Viewer.HitboxRunner r;
        string got = "Got_Hit_Check(Target=0, When=0, Kinds=207, From=0)\nTrue(Offset=0){\n    " + Hbx(0, 10) + "\n}\nElse(Offset=0){\n    " + Hbx(1, 20) + "\n}\n";
        var a = Run(got, out r);
        Check("Got_Hit_Check: one block, its test the command", string.Join(" | ", r.Sites.Select(x => x.Key + " " + x.Test).ToArray()),
              "game#0 Got_Hit_Check(Target=0x0, When=0x0, Kinds=0xCF, From=0x0)");
        Check("Got_Hit_Check Auto: not hit (its Else block), even with If conditions true on", Ids(a[0]) + " " + r.Sites[0].LastHow.StartsWith("auto: Got_Hit_Check"), "1 True");
        var b = Run(got, out r, true, new Dictionary<string, bool> { { "game#0", true } });
        Check("Got_Hit_Check forced True: the hit branch", Ids(b[0]), "0");
        string hit = "SET_INT(Value=2, Variable=0x10000005)\nInt_Var_Compare(Variable=0x10000005, Method=0, Value=3)\nHit_Check(Target=0, When=0, Kinds=2)\nTrue(Offset=0){\n    " + Hbx(2, 10) + "\n}\n";
        var c = Run(hit, out r);
        Check("Hit_Check after a false compare: not that compare's result (not known: the default, true)", Ids(c[0]) + " " + r.Sites[0].LastHow.StartsWith("not known"), "2 True");
        var d = Run("Got_Hit_Get(Target=0, When=0, Variable=0x10000008, AttackerVariable=0x10000009)\nInt_Var_Compare(Variable=0x10000009, Method=0, Value=2)\nTrue(Offset=0){\n    " + Hbx(3, 10) + "\n}\n",
                    out r, false, null, new Dictionary<uint, double> { { 0x10000009, 2 } });
        Check("Got_Hit_Get's AttackerVariable read from the game; a value given (2) decides", Ids(d[0]) + " " + r.Tested[0x10000009].Source, "3 given in the panel");
    }

    static void V1737()
    {
        var ic = System.Globalization.CultureInfo.InvariantCulture;
        Sm4shCommand.Viewer.HitboxRunner r;
        string cond = "SET_INT(Value=2, Variable=0x10000005)\nInt_Var_Compare(Variable=0x10000005, Method=0, Value=2)\nTrue(Offset=0){\n    " + Hbx(0, 10) +
                      "\n}\nElse(Offset=0){\n    " + Hbx(1, 20) + "\n}\nInt_Var_Compare(Variable=0x10000006, Method=3, Value=5)\nTrue(Offset=0){\n    " +
                      Hbx(2, 30) + "\n    Remove_Hitbox(ID=0)\n}\n";
        var a = Run(cond, out r);
        Check("conditions: two blocks found (C1 game#0, C2 game#1), their tests", string.Join(" | ", r.Sites.Select(x => x.Key + " " + x.Test).ToArray()),
              "game#0 Int_Var_Compare(Variable=0x10000005, Method=0x0, Value=0x2) | game#1 Int_Var_Compare(Variable=0x10000006, Method=0x3, Value=0x5)");
        Check("conditions: C1 from the script's SET_INT (2 == 2): its True block, not its Else; C2 not known: the default (true)",
              Ids(a[0]), "2");
        Check("... C1's outcome auto, C2's the default", r.Sites[0].LastHow.StartsWith("auto") + " " + r.Sites[1].LastHow.StartsWith("not known"), "True True");
        var b = Run(cond, out r, false);
        Check("conditions: If conditions true off: C1 still true (known), C2 false: none of its block (v1.7.36 ran its last command: Remove_Hitbox)",
              Ids(b[0]), "0");
        var c = Run(cond, out r, true, new Dictionary<string, bool> { { "game#0", false } });
        Check("conditions: C1 forced false: its Else block", Ids(c[0]), "1,2");
        var d = Run(cond, out r, false, null, new Dictionary<uint, double> { { 0x10000006, 7 } });
        Check("conditions: a value given for 0x10000006 (7 >= 5): C2 true with If conditions true off", Ids(d[0]), "2");
        Check("... the variables read: 0x10000005 set by the script, 0x10000006 given",
              string.Join(" | ", r.Tested.Values.OrderBy(x => x.Id).Select(x => x.Source).ToArray()), "set by the script | given in the panel");
        // Show all outcomes: both unknown blocks' outcomes, the hitboxes of all four runs, each with the ones it comes under
        string two = "IS_FLAG(Variable=0x2100000F)\nTrue(Offset=0){\n    " + Hbx(0, 1) + "\n}\nElse(Offset=0){\n    " + Hbx(0, 2) + "\n}\n" +
                     "IS_FLAG(Variable=0x21000010)\nTrue(Offset=0){\n    " + Hbx(1, 3) + "\n}\n" + Hbx(2, 4) + "\n";
        var all = Run(two, out r);
        var runner = r;
        string note;
        Sm4shCommand.Viewer.HitboxRunner.AllOutcomes(all, runner.Sites, new Dictionary<string, bool>(),
            ov => { Sm4shCommand.Viewer.HitboxRunner q; return Run(two, out q, true, ov); }, out note);
        Check("Show all outcomes: 4 runs; hitbox 0 twice (C1 true / false), 1 under C2 true, 2 under every outcome",
              string.Join(" ; ", all[0].Hitboxes.OrderBy(x => x.Id).ThenBy(x => x.Damage).Select(x => x.Id + "/" + x.Damage + ": " + x.Outcome).ToArray()) + " |" + note,
              "0/1: C1 T, C2 F | C1 T, C2 T ; 0/2: C1 F, C2 F | C1 F, C2 T ; 1/3: C1 F, C2 T | C1 T, C2 T ; 2/4: every outcome |  All outcomes: 4 runs (C1, C2).");
        string chain = "Int_Var_Compare(Variable=0x10000007, Method=0, Value=1)\nTrue(Offset=0){\n    " + Hbx(0, 1) + "\n}\nElse(Offset=0){\n" +
                       "    Int_Var_Compare(Variable=0x10000007, Method=0, Value=2)\n    True(Offset=0){\n        " + Hbx(1, 2) + "\n    }\n    Else(Offset=0){\n        " +
                       Hbx(2, 3) + "\n    }\n}\n";
        Check("conditions: an else-if chain: 1, 2, 3 -> its first, second, last block",
              string.Join(" ", new[] { 1, 2, 3 }.Select(v => Ids(Run(chain, out r, true, null, new Dictionary<uint, double> { { 0x10000007, v } })[0])).ToArray()),
              "0 1 2");
        string fl = "SET_FLOAT(Value=1.5, Variable=VAR_2)\nFloat_Var_Compare(Variable=VAR_2, Method=5, Value=1)\nFalse(Offset=0){\n    " + Hbx(0, 1) + "\n}\n" +
                    "ON_FLAG(Variable=0x2100000E)\nIS_FLAG(Variable=0x2100000E)\nTrue(Offset=0){\n    " + Hbx(1, 1) + "\n}\n";
        Check("conditions: False runs its block when the test fails (1.5 > 1: not run); IS_FLAG after ON_FLAG: true", Ids(Run(fl, out r, false)[0]), "1");
        string get = "SET_FLOAT(Value=50, Variable=VAR_3)\nDamage_Get(Target=1, Variable=VAR_3)\nFloat_Var_Compare(Variable=VAR_3, Method=3, Value=100)\nTrue(Offset=0){\n    " +
                     Hbx(0, 1) + "\n}\n";
        Check("conditions: a _Get command's variable: read from the game, not known (default) whatever was set before",
              Ids(Run(get, out r, true)[0]) + "/" + Ids(Run(get, out r, false)[0]) + " " + r.Tested.Values.First().Source, "0/ read from the game (a _Get command)");

        // Hitbox_Hold, Change_Hitbox_Size, the calculator
        var h = Run(Hbx(0, 4) + "\nHitbox_Hold(ID=0, Mode=1)\nFRAME(Frames=2)\nChange_Hitbox_Size(ID=0, Size=9)\n", out r);
        Check("Hitbox_Hold: the hitbox's mode, noted; Change_Hitbox_Size on FRAME 2 (game frame 2: 5 -> 9), noted",
              h[0].Hitboxes[0].Hold + " " + h[0].Hitboxes[0].Changes.Count + " " + h[0].Hitboxes[0].Size + " " + h[1].Hitboxes[0].Size + " " +
              h[1].Hitboxes[0].Changes.Last(), "1 1 5 9 frame 2: Change_Hitbox_Size(ID=0x0, Size=9)");
        Func<int, bool, Sm4shCommand.Viewer.KnockbackResult> kb = (mode, air) =>
        {
            var x = h[0].Hitboxes[0].Clone();
            x.Hold = mode;
            return Sm4shCommand.Viewer.KnockbackCalc.Calculate(new Sm4shCommand.Viewer.KnockbackInput { Hitbox = x, TargetPercent = 0, TargetAerial = air });
        };
        var g1 = kb(1, false); var a1 = kb(1, true); var a2 = kb(2, true); var g0 = kb(0, false);
        Check("Hitbox_Hold 1, grounded, 361 at low knockback (0 degrees): no launch travel, the path stays; knockback / hitstun its own",
              g1.LaunchSpeedX + " " + g1.Path.All(p => p[0] == 0 && p[1] == 0) + " " + (g1.KB == g0.KB) + " " + (g1.Hitstun == g0.Hitstun) + " " + (g0.LaunchSpeedX > 0),
              "0 True True True True");
        Check("Hitbox_Hold 1 in the air: as normal; 2 in the air: no launch, gravity pulls", (a1.LaunchSpeedX > 0) + " " + a2.LaunchSpeedX + " " +
              (a2.Path.Last()[1] < 0) + " " + a2.Hold, "True 0 True Hitbox_Hold 2: no launch travel");

        // the vanilla forms and grab boxes
        var v = Run(Cmd("ATTACK_FP_CAPSULE_IGNORE_THROW", "ID=1", "Damage=7", "Size=3", "Y=5", "X2=0", "Y2=1105") + "\n" +
                    Cmd("Intensity_Special_Hitbox", "ID=2", "Damage=5", "Damage2=12", "Size=4", "Size2=8", "KBG=50", "KBG2=90") + "\n" +
                    Cmd("Grab_Collision", "ID=0", "Size=3", "Y=8", "Z=4") + "\nFRAME(Frames=2)\nRemove_All_Hitboxes()\nFRAME(Frames=3)\nRemove_All_Grab_Collisions()\n", out r);
        var cap = v[0].Hitboxes.FirstOrDefault(x => x.Id == 1);
        Check("ATTACK_FP_CAPSULE_IGNORE_THROW: a capsule 1100 long (X2 / Y2 by name; it has no Z2: Z)",
              cap != null ? cap.Extended + " " + cap.Damage + " " + (cap.Y2 - cap.Y) + " " + cap.Z2 : "none", "True 7 1100 0");
        var ins = v[0].Hitboxes.FirstOrDefault(x => x.Id == 2);
        Check("Intensity_Special_Hitbox: drawn at its first values, the range noted", ins != null ? ins.Damage + " " + ins.Size + " " + ins.KBG + " " +
              ins.Changes[0].StartsWith("Intensity: Damage 5 - 12, KBG 50 - 90") : "none", "5 4 50 True");
        Check("Grab_Collision: a grab box; Remove_All_Hitboxes leaves it, Remove_All_Grab_Collisions takes it",
              Ids(v[0]) + " / " + Ids(v[1]) + " / " + Ids(v[2]), "1,2,g0 / g0 / ");

        // Effect_Loop: the thread's block again from the frame after it ends
        string th = "Thread_Start(Offset=0, ID=1, Flags=0){\n    FRAME(Frames=1)\n    " + Hbx(4, 1) + "\n    FRAME(Frames=2)\n    Remove_Hitbox(ID=4)\n}\n";
        Func<string, string> ons = t => string.Join("", Run(t, out r).Take(14).Select(f => f.Hitboxes.Any(x => x.Id == 4) ? "x" : ".").ToArray());
        Check("Effect_Loop 1: the thread's block runs again from the frame after it ends (hitbox 4 out every 3 frames); without it, once",
              ons(th + "Effect_Loop(ID=1, Mode=1, FadeTime=0)\nFRAME(Frames=14)\n") + " " + ons(th + "FRAME(Frames=14)\n"),
              "..x..x..x..x.. ..x...........");

        // Status_Set / Hitstun_Set to the preview, Body_State_Set on this object
        var st = Run(Hbx(0, 10) + "\nFRAME(Frames=2)\nHitstun_Set(Target=12, Frames=5)\nStatus_Set(Target=12, Status=0x5D)\nBody_State_Set(Target=0, State=0, Frames=3)\n", out r);
        var res = Sm4shCommand.Viewer.KnockbackCalc.Calculate(new Sm4shCommand.Viewer.KnockbackInput { Hitbox = st[0].Hitboxes[0], TargetPercent = 100 });
        Sm4shCommand.Viewer.ScriptModifiers.Apply(res, 1, st.SelectMany(f => f.Writes));
        Check("Hitstun_Set (Target 12) to the preview as LASTHIT_HITSTUN; Status_Set listed",
              res.ScriptNotes.Count(n => n.Contains("Hitstun_Set")) + " " + res.ScriptNotes.Count(n => n.Contains("Status_Set") && n.Contains("listed")), "1 1");
        // v1.7.40: Status_Set_Hold listed as Status_Set
        st = Run(Hbx(0, 10) + "\nFRAME(Frames=2)\nStatus_Set_Hold(Target=2, Status=0x59, Hold=1, Frames=0)\n", out r);
        res = Sm4shCommand.Viewer.KnockbackCalc.Calculate(new Sm4shCommand.Viewer.KnockbackInput { Hitbox = st[0].Hitboxes[0], TargetPercent = 100 });
        Sm4shCommand.Viewer.ScriptModifiers.Apply(res, 1, st.SelectMany(f => f.Writes));
        Check("Status_Set_Hold (Target 2) listed with the hit", res.ScriptNotes.Count(n => n.Contains("Status_Set_Hold") && n.Contains("listed")), 1);
        st = Run(Hbx(0, 10) + "\nFRAME(Frames=2)\nHitstun_Set(Target=12, Frames=5)\nStatus_Set(Target=12, Status=0x5D)\nBody_State_Set(Target=0, State=0, Frames=3)\n", out r);
        Check("Body_State_Set(0, 0, 3) on FRAME 2: intangible game frames 2-4", string.Join("", st.Take(7).Select(f => f.Intangible ? "i" : ".").ToArray()), ".iii...");
    }

    // v1.7.38: the physics dummy reads the hitbox command's own Ground/Air, FacingRestrict, Rehit and DisableHitlag
    static void V1738()
    {
        Sm4shCommand.Viewer.HitboxRunner r;
        Func<string, string, List<Sm4shCommand.Viewer.FrameState>> sp = (extra, frames) => Run(Cmd("Special_Hitbox", ("ID=0, Damage=5, Angle=45, KBG=0, BKB=0, Size=5, " +
            "Y=8, Z=6, Hitlag=1, SDI=1, Type=1, " + extra).Split(new[] { ", " }, StringSplitOptions.None)
            .GroupBy(x => x.Split('=')[0]).Select(g => g.Last()).ToArray()) + "\n" + frames + "\nRemove_All_Hitboxes()\n", out r);
        Func<List<Sm4shCommand.Viewer.FrameState>, float, float, bool, Sm4shCommand.Viewer.DummyRun> dummy = (fs, z, y, air) =>
        {
            var s = new Sm4shCommand.Viewer.DummySetup { Z = z, Y = y, Airborne = air };
            s.Calc.Target = new Sm4shCommand.Viewer.FighterAttributes { Name = "T", Height = 16, Radius = 4 };
            return Sm4shCommand.Viewer.DummySim.Run(s, fs.Count, sf => sf > fs.Count ? new List<Sm4shCommand.Viewer.DummyHitbox>()
                : fs[sf - 1].Hitboxes.Select(h => new Sm4shCommand.Viewer.DummyHitbox { H = h, A = new[] { h.X, h.Y, h.Z }, B = new[] { h.X, h.Y, h.Z } }).ToList(),
                sf => sf <= fs.Count ? fs[sf - 1].Writes : null, sf => sf <= fs.Count && fs[sf - 1].Cleared);
        };
        var ga1 = sp("Ground/Air=1", "FRAME(Frames=2)");
        Check("dummy: Ground/Air 1 (ground only): hits a standing dummy, not one held in the air",
              dummy(ga1, 6, 0, false).Hits.Count + " " + dummy(ga1, 6, 0.5f, true).Hits.Count, "1 0");
        var ga2 = sp("Ground/Air=2", "FRAME(Frames=2)");
        Check("dummy: Ground/Air 2 (air only): the other way round", dummy(ga2, 6, 0, false).Hits.Count + " " + dummy(ga2, 6, 0.5f, true).Hits.Count, "0 1");
        var f4 = sp("Ground/Air=3, FacingRestrict=4, KBG=100, BKB=50", "FRAME(Frames=2)");
        var f3 = sp("Ground/Air=3, FacingRestrict=3, KBG=100, BKB=50, Z=-6", "FRAME(Frames=2)");
        Check("dummy: FacingRestrict 4 (a back air's) launches against the attacker's facing; 3 (a forward smash's) with it, from behind too",
              dummy(f4, 6, 0, false).Hits[0].Direction + " " + dummy(f3, -6, 0, false).Hits[0].Direction, "-1 1");
        var rh = sp("Ground/Air=3, Rehit=4", "FRAME(Frames=13)");
        Check("dummy: Rehit 4: the hitbox out for 12 frames hits on script frames 1, 5, 9",
              string.Join(" ", dummy(rh, 6, 0, false).Hits.Select(h => h.Script.ToString()).ToArray()), "1 5 9");
        var dh = sp("Ground/Air=3, DisableHitlag=1, Damage=20", "FRAME(Frames=2)");
        var dhr = dummy(dh, 6, 0, false).Hits[0].Result;
        Check("dummy: DisableHitlag: no hitlag either side", dhr.FinalTargetHitlag + " " + dhr.FinalAttackerHitlag, "0 0");
        var hs = Run(Hbx(0, 10) + "\nFRAME(Frames=2)\nHitstop_Set(Target=12, Frames=6, Shake=1)\nFRAME(Frames=3)\nRemove_All_Hitboxes()\n", out r);
        var hsr = dummy(hs, 6, 0, false);
        Check("dummy: Hitstop_Set (Target 12) after the hit: the dummy's hitlag is the script's",
              hsr.Hits.Count > 0 ? hsr.Hits[0].Result.ScriptNotes.Any(n => n.Contains("target hitstop 6")).ToString() : "no hit", "True");
    }

    static int Main(string[] args)
    {
        var errors = new List<string>();
        ACMD_INFO.OverrideInfo(args[0], errors);
        Check("Events.cfg loads with no errors", string.Join("; ", errors), "");
        LoadAliases(args[1]);
        Check("aliases: STICK_ANGLE / ROT_X", FighterVariable.TryParseAlias("STICK_ANGLE", out uint sa) + " " + sa.ToString("X8") + " " +
              (FighterVariable.TryParseAlias("rot_x", out uint rx) ? rx.ToString("X8") : "-"), "True 0F0003C0 0F0003C6");
        Check("parameters 3-8 are Damage, Angle, KBG, FKB, BKB, Size (both commands)",
              string.Join(",", new ACMDCommand(ACMDCommand.ExtraHitboxIdent).ParamSyntax.Skip(3).Take(6)) + " " +
              string.Join(",", new ACMDCommand(ACMDCommand.ExtraExtHitboxIdent).ParamSyntax.Skip(3).Take(6)),
              "Damage,Angle,KBG,FKB,BKB,Size Damage,Angle,KBG,FKB,BKB,Size");

        // ---- numbers: as before
        var s = Compile(Hb("12", "361", "100", "0", "40", "5"));
        Check("numbers: the words", Fields(s), "41400000" + "00000169" + "00000064" + "00000000" + "00000028" + "40A00000");
        Check("numbers: shown as before", Field(s, "Angle") + " " + Field(s, "Damage") + " " + Field(s, "Size"), "0x169 12 5");

        // ---- variables
        FighterVariable.ClearNewVars();
        Compile("New_Var(Name=charge, Type=float, Initial=4, Scope=move)");
        s = Compile(Hb("VAR_0", "STICK_ANGLE", "VAR_2|NEG", "0x0F000303", "charge|FOLLOW", "VAR_5|FOLLOW"));
        Check("variables: the words (Damage float field = the ID's bits; flags in bits 20-23)", Fields(s),
              "0F000300" + "0F0003C0" + "0F400302" + "0F000303" + "0F100380" + "0F100305");
        Check("variables: shown by name with their flags", string.Join(" ", new[] { "Damage", "Angle", "KBG", "FKB", "BKB", "Size" }.Select(n => Field(s, n))),
              "VAR_0 STICK_ANGLE VAR_2|NEG VAR_3 charge|FOLLOW VAR_5|FOLLOW");
        Check("variables: decompile -> compile, the same bytes", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        s = Compile(Hb("vAr_0|follow", "stick_angle_raw|World|FOLLOW", "1", "2", "3", "4"));
        Check("any case; several flags in any order", Field(s, "Damage") + " " + Field(s, "Angle"), "VAR_0|FOLLOW STICK_ANGLE_RAW|FOLLOW|WORLD");
        Check("... the words", Fields(s).Substring(0, 16), "0F1003000F3003C1");
        s = Compile(Hb("0x10000005", "0x0F000301|NEG", "0x1F000385", "0", "0", "0x0F000306"));
        Check("IDs (a game int, a New_Var int ID): their words", Fields(s),
              "10000005" + "0F400301" + "1F000385" + "00000000" + "00000000" + "0F000306");
        Check("... round trip", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        s = Compile(Hb("ROT_X", "ROT_X|NEG", "1", "1", "1", "CSTICK_LEN", "Extra_Extended_Special_Hitbox"));
        Check("Extra_Extended_Special_Hitbox too", Fields(s), "0F0003C6" + "0F4003C6" + "00000001" + "00000001" + "00000001" + "0F0003C5");
        Check("... shown", Field(s, "Angle") + " " + Field(s, "Size"), "ROT_X|NEG CSTICK_LEN");
        Check("... round trip", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));

        // ---- names off: the ID in hex (with the flags), which compiles back
        s = Compile(Hb("VAR_0|FOLLOW", "STICK_ANGLE", "1", "1", "1", "1"));
        FighterVariable.ShowAliases = false;
        string off = s.Deserialize();
        FighterVariable.ShowAliases = true;
        Check("names off: hex", Field(Compile(off), "Damage") + " / " + off.Substring(0, off.IndexOf(", KBG")),
              "VAR_0|FOLLOW / Extra_Special_Hitbox(ID=0x0, Part=0x0, Bone=0x0, Damage=0x0F000300|FOLLOW, Angle=0x0F0003C0");
        Check("... compiles back", Hex(Bytes(Compile(off))), Hex(Bytes(s)));

        // ---- other commands / other fields: unchanged (a name there is still an error / a plain alias)
        Check("Special_Hitbox's Damage: a variable is still an error", Error(
              "Special_Hitbox(ID=0, Part=0, Bone=0, Damage=VAR_0, Angle=361, KBG=100, FKB=0, BKB=40, Size=5, X=0, Y=8, Z=6, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=2, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, Shape=0)") != null, true);
        s = Compile(Hb("1", "2", "3", "4", "5", "6").Replace("X=0, Y=8", "X=0x0F000300, Y=8"));
        Check("X (not a variable field): a hex value is float bits, shown as a number", Field(s, "X").Contains("|") || Field(s, "X") == "VAR_0", false);

        // ---- errors
        Check("unknown name", Error(Hb("nope_var", "1", "1", "1", "1", "1")),
              "Extra_Special_Hitbox parameter Damage: unknown variable \"nope_var\" (a name from the Aliases folder, a New_Var, or an ID such as 0x0F000300)");
        Check("unknown name in an int field", Error(Hb("1", "nope_var", "1", "1", "1", "1")),
              "Extra_Special_Hitbox parameter Angle: unknown variable \"nope_var\" (a name from the Aliases folder, a New_Var, or an ID such as 0x0F000300)");
        Check("unknown flag", Error(Hb("1", "VAR_0|FAST", "1", "1", "1", "1")),
              "Extra_Special_Hitbox parameter Angle: unknown flag \"FAST\" (FOLLOW, WORLD or NEG)");
        Check("not a variable ID with a flag", Error(Hb("1", "0x169|FOLLOW", "1", "1", "1", "1")),
              "Extra_Special_Hitbox parameter Angle: 0x169 (0x00000169) can't be used here: a hitbox variable is an ID from 0x01000000 to 0x1FFFFFFF without bits 0x00F00000 (0x0F000300 VAR_0 ..., a New_Var, a game int / float)");
        Check("a flag ID (0x2xxxxxxx) name with a flag", Error(Hb("1", "0x2100000D|FOLLOW", "1", "1", "1", "1")) != null, true);

        // ---- the conversion (as the executable's hv_value; the Hitbox Viewer draws with it)
        Func<int, uint, float, float, float> V = (f, w, v, facing) => ACMDCommand.HitboxVarValue(f, w, v, facing);
        Check("Angle -30 -> 330, 725 -> 5, 359.6 -> 0, 361 -> 361, 369 -> 9, -0.5 -> 359",
              string.Join(",", new[] { -30f, 725f, 359.6f, 361f, 369f, -0.5f }.Select(v => V(1, 0x0F000300, v, 1))), "330,5,0,361,9,359");
        Check("WORLD facing left 30 -> 150; NEG 30 -> 330; NEG|WORLD left 30 -> 210",
              V(1, 0x0F200300, 30, -1) + "," + V(1, 0x0F400300, 30, 1) + "," + V(1, 0x0F600300, 30, -1), "150,330,210");
        Check("KBG 70.5 -> 71, -3 -> 0; Damage -4 -> 0, 7.25 -> 7.25", V(2, 0x0F000300, 70.5f, 1) + "," + V(2, 0x0F000300, -3, 1) + "," +
              V(0, 0x0F000300, -4, 1) + "," + V(0, 0x0F000300, 7.25f, 1), "71,0,0,7.25");

        // ---- every new command's examples compile, and come back the same after decompile -> compile
        int exampleBlocks = 0;
        foreach (var kv in ACMD_INFO.CMD_EXAMPLE.Where(x => ACMD_INFO.GetCategory(x.Key).StartsWith("New Commands")))
        {
            var blocks = new List<List<string>> { new List<string>() };
            foreach (var l in kv.Value) { if (l.Length == 0) blocks.Add(new List<string>()); else blocks.Last().Add(l); }
            int i = 0;
            foreach (var blk in blocks.Where(x => x.Count > 0))
            {
                i++;
                exampleBlocks++;
                string what = $"{ACMD_INFO.CMD_NAMES[kv.Key]} example {i}";
                try
                {
                    var c1 = Compile(string.Join("\n", blk));
                    var c2 = Compile(c1.Deserialize());
                    Check(what + ": compiles, round-trips", Hex(Bytes(c2)), Hex(Bytes(c1)));
                }
                catch (Exception e) { Check(what + ": compiles", e.Message, ""); }
            }
        }
        // the user's two examples: their words
        var ex = ACMD_INFO.CMD_EXAMPLE[ACMDCommand.ExtraHitboxIdent];
        Func<int, string> block = n =>
        {
            var bl = new List<List<string>> { new List<string>() };
            foreach (var l in ex) { if (l.Length == 0) bl.Add(new List<string>()); else bl.Last().Add(l); }
            return string.Join("\n", bl.Where(x => x.Count > 0).ElementAt(n - 1));
        };
        var e4 = Compile(block(4));
        var hb4 = e4.Commands.Cast<ACMDCommand>().First(c => c.Ident == ACMDCommand.ExtraHitboxIdent);
        Check("example 4 (stick angle): Angle = STICK_ANGLE's ID", ACMDCommand.ParamWord(hb4.Parameters[4]).ToString("X8"), "0F0003C0");
        var e6 = Compile(block(6));
        var hb6 = e6.Commands.Cast<ACMDCommand>().First(c => c.Ident == ACMDCommand.ExtraHitboxIdent);
        Check("example 6 (rotation): Rotation_Get into VAR_1, then Angle = VAR_1",
              e6.Commands.Cast<ACMDCommand>().First(c => c.Name == "Rotation_Get").ToString() + " / " +
              ACMDCommand.ParamWord(hb6.Parameters[4]).ToString("X8"),
              "Rotation_Get(Target=0x0, Axis=0x0, Variable=VAR_1) / 0F000301");
        // ---- the Hitbox Viewer: the script's SET_FLOAT of the variable, else a stand-in; listed in Extras
        var run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile("SET_FLOAT(Value=-30, Variable=VAR_1)\nSET_FLOAT(Value=7.5, Variable=charge)\n" +
            Hb("charge|FOLLOW", "VAR_1", "STICK_LEN", "1", "1", "VAR_9|NEG")).Commands, 2);
        var vh = run[0].Hitboxes.Single();
        Check("viewer: Damage 7.5 (SET_FLOAT), Angle 330 (-30), KBG 100 (stand-in), Size 0 (stand-in 4, NEG)",
              vh.Damage + " " + vh.Angle + " " + vh.KBG + " " + vh.Size, "7.5 330 100 0");
        Check("viewer: Extras column", vh.ExtrasText, "Damage=charge|FOLLOW = 7.5, Angle=VAR_1 = 330, KBG=STICK_LEN drawn as 100, Size=VAR_9|NEG drawn as 0");
        // ---- v1.7.13: the Hitbox Viewer follows Outline_Set (Target 0: drawn; fades, Frames, the pulse) and
        //      Mesh_Visibility (Target 0: the mesh overridden by name or index; Visible 2 / Mesh -1 end it)
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile(
            "Outline_Set(Target=0, Red=255, Green=128, Blue=0, Alpha=510, Tint=64, Frames=3, FadeIn=2, FadeOut=2, Flash=0)\n" +
            "Mesh_Visibility(Target=0, Mesh=\"stethoscope_VIS_O_OBJ\", Visible=0, Persist=0)\n" +
            "Mesh_Visibility(Target=0, Mesh=4, Visible=1, Persist=1)\nFRAME(Frames=10)\n" +
            "Mesh_Visibility(Target=0, Mesh=4, Visible=2, Persist=0)\nFRAME(Frames=20)\n" +
            "Mesh_Visibility(Target=0, Mesh=-1, Visible=0, Persist=0)\n" +
            "Outline_Set(Target=0, Red=255, Green=0, Blue=0, Alpha=255, Tint=0, Frames=0, FadeIn=0, FadeOut=0, Flash=20)").Commands, 60);
        Func<int, string> olAt = f => run[f].Outline == null ? "none" : string.Join(" ", run[f].Outline.Select(x => x.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture)));
        Check("viewer: Outline_Set fades in over 2 frames from its frame (0, then strength 2 x 0.5 / tint 0.251 x 0.5, then full)",
              olAt(0) + " / " + olAt(1) + " / " + olAt(2), "none / 1 0.502 0 1 0.125 / 1 0.502 0 2 0.251");
        Check("viewer: held 3 frames once in, out over 2, gone", olAt(5) + " / " + olAt(6) + " / " + olAt(7), "1 0.502 0 2 0.251 / 1 0.502 0 1 0.125 / none");
        int s2 = Enumerable.Range(8, 50).First(f => run[f].Outline != null);
        Check("viewer: Flash 20 (from its frame): full, strength 0 half-way, full again", olAt(s2) + " / " + olAt(s2 + 10) + " / " + olAt(s2 + 20),
              "1 0 0 1 0 / 1 0 0 0 0 / 1 0 0 1 0");
        var vis0 = run[0].Vis;
        Check("viewer: Mesh_Visibility by name (its CRC32) and by index; another mesh not overridden", vis0.MeshOverride("stethoscope_VIS_O_OBJ", 0) + " " +
              vis0.MeshOverride("Gamemodel", 4) + " " + vis0.MeshOverride("MarioD_hair_O_OBJ", 1) + "|", "False True |");
        Check("viewer: Visible 2 ends the index's override, the name's stays", run[s2 - 2].Vis.MeshOverride("Gamemodel", 4) + "|" +
              run[s2 - 2].Vis.MeshOverride("stethoscope_VIS_O_OBJ", 0), "|False");
        Check("viewer: Mesh -1 ends every override", run[s2].Vis.Meshes.Count, 0);
        // ---- v1.7.14: the Hitbox Viewer follows Outline_Shell (Target 0: the band drawn round the silhouette; Outline_Set's
        //      timing scaling the width) and draws it outside the model's pixels
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile(
            "Outline_Shell(Target=0, Red=255, Green=0, Blue=0, Alpha=255, Width=4, Frames=3, FadeIn=2, FadeOut=2, Flash=0, Blend=1)\nFRAME(Frames=10)\n" +
            "Outline_Shell(Target=1, Red=0, Green=0, Blue=255, Alpha=255, Width=3, Frames=0, FadeIn=0, FadeOut=0, Flash=0, Blend=0)\n" +
            "Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=255, Width=-0.5, Frames=0, FadeIn=0, FadeOut=0, Flash=20, Blend=0)").Commands, 60);
        Func<int, string> shAt = f => run[f].Shell == null ? "none" : string.Join(" ", run[f].Shell.Select(x => x.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture)));
        Check("viewer: Outline_Shell grows in over 2 frames (width 4 x 0.5, then 4), colour / alpha / blend kept",
              shAt(0) + " / " + shAt(1) + " / " + shAt(2), "none / 1 0 0 1 2 1 / 1 0 0 1 4 1");
        Check("viewer: held 3 frames once in, shrinks over 2, gone", shAt(5) + " / " + shAt(6) + " / " + shAt(7), "1 0 0 1 4 1 / 1 0 0 1 2 1 / none");
        int s3 = Enumerable.Range(8, 50).First(f => run[f].Shell != null);
        Check("viewer: another object's shell listed only; a game-unit width pulsing (Flash 20): full, width 0 half-way, full",
              shAt(s3) + " / " + shAt(s3 + 10) + " / " + shAt(s3 + 20), "0 0 0 1 -0.5 0 / 0 0 0 1 0 0 / 0 0 0 1 -0.5 0");
        {
            // the band: a 4 x 4 model square in a 20 x 20 view 720 pixels high scale (width in 1280 x 720 pixels = view pixels)
            int vw = 20, vht = 20;
            var pix = new int[vw * vht];
            var zb = new float[vw * vht];
            for (int i = 0; i < zb.Length; i++) { zb[i] = float.MaxValue; pix[i] = unchecked((int)0xFF000000); }
            for (int y = 8; y < 12; y++) for (int x = 8; x < 12; x++) { zb[y * vw + x] = 1; pix[y * vw + x] = unchecked((int)0xFF808080); }
            Sm4shCommand.Viewer.Viewport.DrawShell(pix, zb, vw, vht, new float[] { 1, 0, 0, 1, 2 * 720f / vht, 0 }, 1);
            Func<int, int, int> red = (x, y) => (pix[y * vw + x] >> 16) & 255;
            Check("viewer: the band 2 pixels outside the model (red at 1 and 2 pixels out, not at 4), the model's pixels kept",
                  red(7, 10) + " " + red(6, 10) + " " + red(4, 10) + " " + red(9, 9), "255 255 0 128");
        }
        // ---- v1.7.36: knockback limits (exe_v46z_ui13 / gkb24, tools/hitbox_kb_cave.py): the Extra commands' longer
        //      forms (KBMin, KBMax at the end: their own CRCs, the same names, picked by the parameter count) and
        //      Hitbox_KB_Limit(ID, KBMin, KBMax); the viewer and the calculator hold the knockback to them
        {
            var ic = System.Globalization.CultureInfo.InvariantCulture;
            var shortX = Compile(Hb("12", "361", "100", "0", "40", "5"));
            var longX = Compile(Hb("12", "361", "100", "0", "40", "5", kb: "KBMin=60, KBMax=110"));
            var c0 = (ACMDCommand)shortX.Commands[0];
            var c1 = (ACMDCommand)longX.Commands[0];
            Check("Extra_Special_Hitbox with 47 parameters: the old command (0x974EA5BE, 48 words), unchanged",
                  c0.Ident.ToString("X8") + " " + Bytes(shortX).Length / 4, "974EA5BE 49");
            Check("... with 49 (KBMin, KBMax): the KB form (0x9E2AF15B, 50 words), the same 47 words, then 60.0 and 110.0",
                  c1.Ident.ToString("X8") + " " + (Bytes(longX).Length / 4) + " " +
                  (Hex(Bytes(longX).Skip(4).Take(4 * 47).ToArray()) == Hex(Bytes(shortX).Skip(4).Take(4 * 47).ToArray())) + " " +
                  Hex(Bytes(longX).Skip(4 + 4 * 47).Take(8).ToArray()), "9E2AF15B 51 True 4270000042DC0000");
            Check("... shown under the same name, KBMin / KBMax last", c1.Name + " " + c1.ToString().Substring(c1.ToString().IndexOf(", KBMin")),
                  "Extra_Special_Hitbox , KBMin=60, KBMax=110)");
            Check("... round-trips (both forms)", Hex(Bytes(Compile(longX.Deserialize()))) + Hex(Bytes(Compile(shortX.Deserialize()))),
                  Hex(Bytes(longX)) + Hex(Bytes(shortX)));
            var longXX = Compile(Hb("12", "361", "100", "0", "40", "5", "Extra_Extended_Special_Hitbox", "KBMin=0, KBMax=75.5"));
            var c2 = (ACMDCommand)longXX.Commands[0];
            Check("Extra_Extended_Special_Hitbox with 51: 0xAA513C20, 52 words, KBMax 75.5; round-trips",
                  c2.Ident.ToString("X8") + " " + (Bytes(longXX).Length / 4) + " " + Hex(Bytes(longXX).Skip(4 + 4 * 50).Take(4).ToArray()) + " " +
                  (Hex(Bytes(Compile(longXX.Deserialize()))) == Hex(Bytes(longXX))), "AA513C20 53 42970000 True");
            Check("... 49: the old one (0x5C8A67C9)", ((ACMDCommand)Compile(Hb("1", "2", "3", "4", "5", "6", "Extra_Extended_Special_Hitbox")).Commands[0]).Ident.ToString("X8"),
                  "5C8A67C9");
            Check("48 parameters: an error naming both counts", Error(Hb("12", "361", "100", "0", "40", "5", kb: "KBMin=60")),
                  "Extra_Special_Hitbox takes 47 or 49 parameters but 48 were given");
            Check("TryGetIdent(name): the original; IsLongerForm", (ACMD_INFO.TryGetIdent("Extra_Special_Hitbox", out uint id0) ? id0.ToString("X8") : "-") + " " +
                  ACMD_INFO.IsLongerForm(0x9E2AF15B) + " " + ACMD_INFO.IsLongerForm(0xAA513C20) + " " + ACMD_INFO.IsLongerForm(0x974EA5BE) + " " +
                  ACMD_INFO.IsLongerForm(0xE7993974), "974EA5BE True True False False");
            // variables in KBMin / KBMax: the word (|NEG kept); |FOLLOW / |WORLD refused
            var vx = Compile("New_Var(Name=kbcap, Type=float, Initial=70, Scope=move)\n" + Hb("12", "361", "100", "0", "40", "5", kb: "KBMin=VAR_2|NEG, KBMax=kbcap"));
            var vc = vx.Commands.Cast<ACMDCommand>().First(c => c.Ident == ACMDCommand.ExtraHitboxKBIdent);
            Check("KBMin=VAR_2|NEG, KBMax=kbcap (a New_Var): the variables' words; shown by name; round-trips",
                  ACMDCommand.ParamWord(vc.Parameters[47]).ToString("X8") + " " + (ACMDCommand.ParamWord(vc.Parameters[48]) == (FighterVariable.TryParseAlias("kbcap", out uint kbw) ? kbw : 0)) + " " +
                  vc.ToString().Substring(vc.ToString().IndexOf("KBMin")) + " " + (Hex(Bytes(Compile(vx.Deserialize()))) == Hex(Bytes(vx))),
                  "0F400302 True KBMin=VAR_2|NEG, KBMax=kbcap) True");
            Check("KBMax=VAR_0|FOLLOW refused", Error(Hb("1", "2", "3", "4", "5", "6", kb: "KBMin=0, KBMax=VAR_0|FOLLOW")),
                  "Extra_Special_Hitbox parameter KBMax: a knockback limit's variable is read once, when the command runs: |NEG only (no |FOLLOW or |WORLD)");
            var kl = Compile("Hitbox_KB_Limit(ID=-1, KBMin=30, KBMax=VAR_4)");
            Check("Hitbox_KB_Limit(ID=-1, KBMin=30, KBMax=VAR_4): 4 words; shown; round-trips",
                  Hex(Bytes(kl)) + " " + kl.Commands[0].ToString() + " " + (Hex(Bytes(Compile(kl.Deserialize()))) == Hex(Bytes(kl))),
                  "E7993974FFFFFFFF41F000000F0003045766F889 Hitbox_KB_Limit(ID=0xFFFFFFFF, KBMin=30, KBMax=VAR_4) True");
            Check("Hitbox_KB_Limit: New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(0xE7993974), "New Commands / Hitboxes & hits");
            // the viewer: the KB form's limits; Hitbox_KB_Limit on a plain hitbox (one ID; -1), cleared by 0, 0 and by a
            // new hitbox in the slot
            var vr = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile(
                "SET_FLOAT(Value=95, Variable=VAR_4)\n" +
                Hb("12", "361", "100", "0", "40", "5", kb: "KBMin=60, KBMax=110") + "\n" +
                "Special_Hitbox(ID=1, Part=0, Bone=0, Damage=8, Angle=45, KBG=90, FKB=0, BKB=30, Size=4, X=0, Y=8, Z=12, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=1, HitBits=0x3F, Unk41=0, CollisionPart=0xF, NoScale=0, Shieldable=1, Reflectable=0, Absorbable=0, Rehit=0, IgnoreInvuln=0, HitAllStates=0, FacingRestrict=3, NoGrabRelease=0, TeamDamage=0, DisableHitlag=0, NoGFX=0, Flinchless=0, Shape=0)\n" +
                "Hitbox_KB_Limit(ID=1, KBMin=0, KBMax=VAR_4)\nFRAME(Frames=3)\nHitbox_KB_Limit(ID=-1, KBMin=20, KBMax=0)\nFRAME(Frames=5)\n" +
                "Hitbox_KB_Limit(ID=1, KBMin=0, KBMax=0)\nFRAME(Frames=7)\n" + Hb("12", "361", "100", "0", "40", "5")).Commands, 9);
            Func<int, int, string> lim = (f, i) => { var h = run2(vr, f, i); return h == null ? "none" : h.KBMin.ToString(ic) + "/" + h.KBMax.ToString(ic); };
            Check("viewer: KB form 60 / 110; Hitbox_KB_Limit on the plain one: KBMax = VAR_4 (95)", lim(0, 0) + " " + lim(0, 1), "60/110 0/95");
            Check("viewer: ID -1 (FRAME 3): both 20 / 0; earlier frames keep theirs", lim(3, 0) + " " + lim(3, 1) + " " + lim(1, 1), "20/0 20/0 0/95");
            Check("viewer: 0, 0 clears (frame 5); a new hitbox in slot 0 (frame 7) has none", lim(5, 1) + " " + lim(7, 0) + " " + lim(7, 1),
                  "0/0 0/0 0/0");
            Check("viewer: Extras column shows them", run2(vr, 0, 0).ExtrasText + " | " + run2(vr, 0, 1).ExtrasText, "KB min 60, KB max 110 | KB max 95");
            // the calculator: the knockback held to KBMin / KBMax (after rage, crouch cancel), hitstun from the held value
            var hb = run2(vr, 0, 1).Clone();
            Func<float, float, bool, float, Sm4shCommand.Viewer.KnockbackResult> calc = (min, max, crouch, pct) =>
            {
                hb.KBMin = min; hb.KBMax = max;
                return Sm4shCommand.Viewer.KnockbackCalc.Calculate(new Sm4shCommand.Viewer.KnockbackInput
                    { Hitbox = hb, TargetPercent = pct, AttackerPercent = 150, Crouching = crouch });
            };
            var free = calc(0, 0, false, 120);
            var capped = calc(0, 50, false, 120);
            var raised = calc(free.KB + 30, 0, false, 120);
            Check("calc: no limit: the formula's (" + free.KB.ToString("0.##", ic) + "), KBLimit none", free.KBLimit == null && free.KBUnlimited == free.KB, true);
            Check("calc: KBMax 50: knockback 50, hitstun 19 (50 x 0.4 - 1), noted with the value without it",
                  capped.KB + " " + capped.Hitstun + " " + capped.KBLimit + " " + (capped.KBUnlimited == free.KB), "50 19 capped at KBMax True");
            Check("calc: KBMin above it: raised, launch speed from the raised value",
                  (raised.KB == (float)(free.KB + 30)) + " " + raised.KBLimit + " " + Math.Abs(raised.LaunchSpeed - (free.KB + 30) * 0.03) .ToString("0.000", ic),
                  "True raised to KBMin 0.000");
            var cc = calc(0, 50, true, 300);
            Check("calc: after crouch cancel (x0.85) and rage: still 50 when the unlimited value is above", cc.KB + " " + (cc.KBUnlimited > 50), "50 True");
            var low = calc(0, 80, false, 0);
            Check("calc: a cap above the knockback (80): unchanged", (low.KB < 80) + " " + (low.KBLimit == null), "True True");
        }
        V1737();
        V1743();
        V1742();
        V1738();
        Console.WriteLine($"{exampleBlocks} example blocks");
        Console.WriteLine($"{oks} ok, {fails} failures");
        return fails == 0 ? 0 : 1;
    }
}
