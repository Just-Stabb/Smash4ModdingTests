// Variables in the number fields of the effect, speed, motion-rate, position / rotation and the mod's own commands
// (acmd_vars v1, tools/acmd_vars_cave.py) in SALT / Sm4shCommand v1.7.45 (Mono): every covered field of every covered
// command compiles a variable to its word (names, New_Vars, IDs, |NEG / |FOLLOW / |WORLD), shows it by name and
// round-trips; |FOLLOW is refused on the read-once commands and |WORLD off the horizontal fields; a number and the
// fields not covered are as before; the conversion the Hitbox Viewer uses (the executable's: tools/acmd_vars_test.py)
// and what it draws; every example in Events.cfg compiles and round-trips, and each covered command has one with a
// variable in a covered field.
// Build (next to the built SM4SHCommand.exe / SALT.dll): csc -out:AvTest.exe -r:SALT.dll -r:SM4SHCommand.exe
// -r:<mono 4.5>/mscorlib.dll -r:<mono 4.5>/System.dll -r:<mono 4.5>/System.Core.dll -nostdlib acmd_vars_test.cs.
// Run: mono AvTest.exe Events.cfg Aliases [LIST] (LIST: `python3 tools/acmd_vars_cave.py --list` output, checked
// against the table SALT has)
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;

class AvTest
{
    static int fails = 0, oks = 0;
    static bool verbose = false;

    static void Check(string what, object got, object want)
    {
        bool ok = Equals(got, want);
        if (ok) oks++; else fails++;
        if (!ok || verbose)
            Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : $": got {got} (want {want})"));
    }

    static byte[] Bytes(ACMDScript s) => s.Commands.Cast<ACMDCommand>().SelectMany(c => c.GetBytes(Endianness.Big)).ToArray();
    static string Hex(byte[] b) => BitConverter.ToString(b).Replace("-", "");

    static ACMDScript Compile(string text)
    {
        var s = new ACMDScript(0x1234);
        s.Serialize(text);
        return s;
    }

    static string Error(string text)
    {
        try { Compile(text); return null; }
        catch (ACMDCompileException e) { return e.Reason; }
        catch (Exception e) { return "other: " + e.Message; }
    }

    static void LoadAliases(string dir)
    {
        foreach (var f in Directory.GetFiles(dir, "*.txt").OrderBy(x => x))
            foreach (var raw in File.ReadAllLines(f))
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

    // the command crc with every parameter at its plain value (0; a variable parameter VAR_0) but parameter k = text
    static string Line(uint crc, int k, string text)
    {
        var c = new ACMDCommand(crc);
        var syn = c.ParamSyntax;
        var spec = c.ParamSpecifiers;
        var parts = new List<string>();
        for (int i = 0; i < spec.Length; i++)
            parts.Add((i < syn.Length ? syn[i] + "=" : "") + (i == k ? text : spec[i] == 3 ? "VAR_0" : "0"));
        return c.Name + "(" + string.Join(", ", parts) + ")";
    }

    static uint Word(ACMDScript s, int k)
    {
        var b = ((ACMDCommand)s.Commands[0]).GetBytes(Endianness.Big);
        return (uint)(b[4 + 4 * k] << 24 | b[5 + 4 * k] << 16 | b[6 + 4 * k] << 8 | b[7 + 4 * k]);
    }

    // parameter k's text in a decompiled command line
    static string Shown(ACMDScript s, int k)
    {
        var c = (ACMDCommand)s.Commands[0];
        string t = c.ToString();
        string inner = t.Substring(t.IndexOf('(') + 1, t.LastIndexOf(')') - t.IndexOf('(') - 1);
        var p = inner.Split(new[] { ", " }, StringSplitOptions.None)[k];
        return p.Contains("=") ? p.Substring(p.IndexOf('=') + 1) : p;
    }

    static float Bits(uint w) => BitConverter.ToSingle(BitConverter.GetBytes(w), 0);

    static int Main(string[] args)
    {
        verbose = args.Contains("-v");
        var errors = new List<string>();
        ACMD_INFO.OverrideInfo(args[0], errors);
        Check("Events.cfg loads with no errors", string.Join("; ", errors), "");
        LoadAliases(args[1]);
        FighterVariable.ClearNewVars();
        Compile("New_Var(Name=charge, Type=float, Initial=4, Scope=move)\nNew_Var(Name=hits, Type=int, Initial=0, Scope=move)");
        Check("New_Vars charge / hits: 0x0F000380 / 0x0F000381 (an int New_Var's name is its slot's ID too)", (FighterVariable.TryParseAlias("charge", out uint cv) ? cv.ToString("X8") : "-") + " " +
              (FighterVariable.TryParseAlias("hits", out uint hv) ? hv.ToString("X8") : "-"), "0F000380 0F000381");

        // ---- the table: 124 commands, every bit a parameter the command has, as tools/acmd_vars_cave.py --list says
        var T = ACMDVarFields.Commands;
        Check("ACMDVarFields: 124 commands", T.Count, 124);
        int fields = 0, worlds = 0, ints = 0;
        foreach (var kv in T)
        {
            string name = ACMD_INFO.CMD_NAMES.ContainsKey(kv.Key) ? ACMD_INFO.CMD_NAMES[kv.Key] : null;
            Check($"0x{kv.Key:X8}: a command of Events.cfg", name != null, true);
            if (name == null) continue;
            int n = new ACMDCommand(kv.Key).ParamSpecifiers.Length;
            Check($"{name}: its fields are parameters it has", kv.Value.Fields >> n, 0u);
            Check($"{name}: WORLD / int fields among them", (kv.Value.World | kv.Value.Ints) & ~kv.Value.Fields, 0u);
            fields += Enumerable.Range(0, 32).Count(i => (kv.Value.Fields >> i & 1) != 0);
            worlds += Enumerable.Range(0, 32).Count(i => (kv.Value.World >> i & 1) != 0);
            ints += Enumerable.Range(0, 32).Count(i => (kv.Value.Ints >> i & 1) != 0);
        }
        Console.WriteLine($"table: {T.Count} commands, {fields} fields ({worlds} |WORLD, {ints} int); FOLLOW modes: " +
                          string.Join(", ", T.GroupBy(x => x.Value.Follow).OrderBy(g => g.Key).Select(g => $"{g.Key}: {g.Count()}")));
        if (args.Length > 2 && File.Exists(args[2]))
        {
            // "Name[ [mod]] (0xCRC): f1, f2 (|WORLD), f3 (int); mode text"
            int seen = 0;
            foreach (var l in File.ReadAllLines(args[2]).Where(x => x.Contains("(0x")))
            {
                int at = l.IndexOf("(0x");
                uint crc = Convert.ToUInt32(l.Substring(at + 3, 8), 16);
                string rest = l.Substring(l.IndexOf("): ", at) + 3);
                string mode = rest.Substring(rest.LastIndexOf("; ") + 2);
                var fl = rest.Substring(0, rest.LastIndexOf("; ")).Split(new[] { ", " }, StringSplitOptions.None);
                Check($"--list {crc:X8} in SALT's table", T.ContainsKey(crc), true);
                if (!T.ContainsKey(crc)) continue;
                var syn = new ACMDCommand(crc).ParamSyntax;
                uint m = 0, w = 0, im = 0;
                foreach (var f in fl)
                {
                    string fn = f.Replace(" (|WORLD)", "").Replace(" (int)", "");
                    int k = Array.IndexOf(syn, fn);
                    m |= 1u << k;
                    if (f.EndsWith("(|WORLD)")) w |= 1u << k;
                    if (f.EndsWith("(int)")) im |= 1u << k;
                }
                int fm = mode.StartsWith("read once") ? 0 : mode.Contains("on its effect") ? 2 : 1;
                Check($"--list {ACMD_INFO.CMD_NAMES[crc]}: fields / WORLD / ints / FOLLOW as SALT's",
                      $"{T[crc].Fields:X} {T[crc].World:X} {T[crc].Ints:X} {T[crc].Follow}", $"{m:X} {w:X} {im:X} {fm}");
                seen++;
            }
            Check("--list: every command", seen, T.Count);
        }

        // ---- every covered field of every covered command
        int tested = 0, refusedF = 0, refusedW = 0;
        foreach (var kv in T.OrderBy(x => ACMD_INFO.CMD_NAMES[x.Key]))
        {
            uint crc = kv.Key;
            var vc = kv.Value;
            string name = ACMD_INFO.CMD_NAMES[crc];
            var syn = new ACMDCommand(crc).ParamSyntax;
            var spec = new ACMDCommand(crc).ParamSpecifiers;
            var plain = Compile(Line(crc, -1, ""));
            Check($"{name}: the plain line compiles to its command", ((ACMDCommand)plain.Commands[0]).Ident, crc);
            for (int k = 0; k < spec.Length; k++)
            {
                string f = k < syn.Length ? syn[k] : "#" + k;
                bool covered = (vc.Fields >> k & 1) != 0;
                if (!covered)
                {
                    // not covered: as before (a variable name in a float field is an error; in an int field its ID as a
                    // number, shown as a number)
                    if (spec[k] == 1)
                        Check($"{name}.{f} (not covered, float): VAR_5 is an error as before", Error(Line(crc, k, "VAR_5")) != null, true);
                    continue;
                }
                tested++;
                string what = $"{name}.{f}";
                var s = Compile(Line(crc, k, "VAR_5"));
                var pb = Hex(Bytes(plain));
                Check(what + "=VAR_5: the word 0x0F000305", Word(s, k).ToString("X8"), "0F000305");
                Check(what + "=VAR_5: every other word as the plain line", Hex(Bytes(s)).Remove(8 + 8 * k, 8), pb.Remove(8 + 8 * k, 8));
                Check(what + "=VAR_5: shown by name", Shown(s, k), "VAR_5");
                Check(what + "=VAR_5: round trip", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
                s = Compile(Line(crc, k, "VAR_5|NEG"));
                Check(what + "=VAR_5|NEG: 0x0F400305, shown, round trip", Word(s, k).ToString("X8") + " " + Shown(s, k) + " " +
                      (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "0F400305 VAR_5|NEG True");
                s = Compile(Line(crc, k, "charge"));
                Check(what + "=charge (a New_Var): 0x0F000380, shown by name", Word(s, k).ToString("X8") + " " + Shown(s, k), "0F000380 charge");
                s = Compile(Line(crc, k, "hits|NEG"));
                Check(what + "=hits|NEG (an int New_Var): 0x0F400381", Word(s, k).ToString("X8") + " " + Shown(s, k), "0F400381 hits|NEG");
                s = Compile(Line(crc, k, "0x1F000384"));
                Check(what + "=0x1F000384 (a New_Var slot as an int, by ID, no flag): its word, shown as an ID, round trip",
                      Word(s, k).ToString("X8") + " " + (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "1F000384 True");
                s = Compile(Line(crc, k, "STICK_ANGLE"));
                Check(what + "=STICK_ANGLE: 0x0F0003C0", Word(s, k).ToString("X8") + " " + Shown(s, k), "0F0003C0 STICK_ANGLE");
                s = Compile(Line(crc, k, "0x10000065|NEG"));
                Check(what + "=0x10000065|NEG (a game int by ID): 0x10400065, round trip", Word(s, k).ToString("X8") + " " +
                      (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "10400065 True");
                string ef = Error(Line(crc, k, "VAR_5|FOLLOW"));
                if (vc.Follow == 0)
                {
                    Check(what + "=VAR_5|FOLLOW: refused (read once)", ef != null && ef.Contains("no |FOLLOW here"), true);
                    refusedF++;
                }
                else
                {
                    Check(what + "=VAR_5|FOLLOW: compiles", ef, null);
                    if (ef == null)
                    {
                        s = Compile(Line(crc, k, "VAR_5|FOLLOW"));
                        Check(what + "=VAR_5|FOLLOW: 0x0F100305, shown, round trip", Word(s, k).ToString("X8") + " " + Shown(s, k) + " " +
                              (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "0F100305 VAR_5|FOLLOW True");
                    }
                }
                string ew = Error(Line(crc, k, "VAR_5|WORLD"));
                if ((vc.World >> k & 1) == 0)
                {
                    Check(what + "=VAR_5|WORLD: refused (not a horizontal field)", ew != null && ew.Contains("|WORLD is for a horizontal field"), true);
                    refusedW++;
                }
                else
                {
                    Check(what + "=VAR_5|WORLD: compiles", ew, null);
                    if (ew == null)
                    {
                        s = Compile(Line(crc, k, "VAR_5|WORLD|NEG"));
                        Check(what + "=VAR_5|WORLD|NEG: 0x0F600305, round trip", Word(s, k).ToString("X8") + " " +
                              (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "0F600305 True");
                    }
                }
                // a number: as before (a float field: its bits; an int field: the number)
                s = Compile(Line(crc, k, spec[k] == 1 ? "1.5" : "7"));
                Check(what + ": a number compiles as a number", Word(s, k).ToString("X8"), spec[k] == 1 ? "3FC00000" : "00000007");
                Check(what + ": unknown name refused", Error(Line(crc, k, "nope_var|NEG")) != null, true);
            }
        }
        Console.WriteLine($"fields tested: {tested} (|FOLLOW refused on {refusedF}, |WORLD on {refusedW})");
        Check("every field of the table tested", tested, fields);

        // ---- the value the executable gives (av_value; tools/acmd_vars_test.py): NEG, then |WORLD (a horizontal field)
        //      times the facing, then an int field rounded, halves away from 0
        uint sfs = 0xA546845C;                                      // Set_Frame_Speed: Multiplier, float
        uint sse = 0xD3D9401B;                                      // SET_SPEED_EX_2_arg_form: SpeedX (|WORLD), SpeedY
        uint glow = 0xD7F6CBCD;                                     // Sword_Glow: BlurLength (int, parameter 2)
        Check("CmdVarValue: a float as it is; NEG", ACMDCommand.CmdVarValue(sfs, 0, 0x0F000305, 0.75f) + " " +
              ACMDCommand.CmdVarValue(sfs, 0, 0x0F400305, 0.75f), "0.75 -0.75");
        Check("CmdVarValue: |WORLD on a non-horizontal field ignored (facing -1)", ACMDCommand.CmdVarValue(sfs, 0, 0x0F200305, 0.75f, -1), 0.75f);
        Check("CmdVarValue: |WORLD on SpeedX: times the facing (+1, -1); with NEG",
              ACMDCommand.CmdVarValue(sse, 0, 0x0F200305, 2, 1) + " " + ACMDCommand.CmdVarValue(sse, 0, 0x0F200305, 2, -1) + " " +
              ACMDCommand.CmdVarValue(sse, 0, 0x0F600305, 2, -1) + " " + ACMDCommand.CmdVarValue(sse, 1, 0x0F200305, 2, -1), "2 -2 2 2");
        Check("CmdVarValue: SpeedX without |WORLD: not turned (facing -1)", ACMDCommand.CmdVarValue(sse, 0, 0x0F000305, 2, -1), 2f);
        Check("IsCmdVarWorld: SpeedX yes, SpeedY no; IsCmdVarInt: Sword_Glow BlurLength",
              ACMDCommand.IsCmdVarWorld(sse, 0) + " " + ACMDCommand.IsCmdVarWorld(sse, 1) + " " + ACMDCommand.IsCmdVarInt(glow, 2) + " " +
              ACMDCommand.IsCmdVarInt(glow, 4), "True False True False");
        Check("CmdVarValue: an int field rounded, halves away from 0 (7.4 7.5 -2.5 -2.4 -0.5 0.49)",
              string.Join(" ", new[] { 7.4f, 7.5f, -2.5f, -2.4f, -0.5f, 0.49f }.Select(v => ACMDCommand.CmdVarValue(glow, 2, 0x0F000305, v))),
              "7 8 -3 -2 -1 0");
        Check("CmdVarValue: NEG before the rounding (2.5 -> -3)", ACMDCommand.CmdVarValue(glow, 2, 0x0F400305, 2.5f), -3f);
        Check("follow modes: Set_Frame_Speed 1, LAST_EFFECT_SET_COLOR 2, Graphic_Effect 0",
              ACMDCommand.CmdVarFollow(sfs) + " " + ACMDCommand.CmdVarFollow(ACMD_INFO.CMD_NAMES.First(x => x.Value == "LAST_EFFECT_SET_COLOR").Key) +
              " " + ACMDCommand.CmdVarFollow(ACMD_INFO.CMD_NAMES.First(x => x.Value == "Graphic_Effect").Key), "1 2 0");
        Check("a command not covered: no fields", ACMDCommand.IsCmdVarField(ACMD_INFO.CMD_NAMES.First(x => x.Value == "Remove_All_Hitboxes").Key, 0), false);

        // ---- errors read as the user sees them
        string e1 = Error("Graphic_Effect(Graphic=0x1000009, Bone=0, X=0, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=VAR_5|FOLLOW, RandomX=0, " +
                          "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)");
        Check("error: Graphic_Effect Size|FOLLOW", e1, "Graphic_Effect parameter Size: its variable is read once, when the command runs: no |FOLLOW here " +
              "(|FOLLOW: the commands that can run again every frame, e.g. Set_Frame_Speed, SET_SPEED_EX, Position_Set, Gravity_Set, LAST_EFFECT_SET_COLOR)");
        Check("error: SET_SPEED_EX_2_arg_form SpeedY|WORLD", Error("SET_SPEED_EX_2_arg_form(SpeedX=0, SpeedY=VAR_5|WORLD)"),
              "SET_SPEED_EX_2_arg_form parameter SpeedY: |WORLD is for a horizontal field (an X, a speed's X: times the facing); not SpeedY");
        Check("error: an unknown flag", Error("Set_Frame_Speed(Multiplier=VAR_5|FOLOW)") != null, true);

        // ---- the Hitbox Viewer: the script's SET_FLOAT of the variable, else a stand-in, worked out as the executable does
        var run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile(
            "SET_FLOAT(Value=2.5, Variable=VAR_5)\nSET_FLOAT(Value=3, Variable=VAR_6)\n" +
            "Graphic_Effect(Graphic=0x1000009, Bone=0, X=VAR_6|NEG, Y=VAR_6, Z=VAR_9, XRot=0, YRot=0, ZRot=0, Size=VAR_5, RandomX=0, " +
            "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)\n" +
            "Graphic_Effect(Graphic=0x100000A, Bone=0, X=1, Y=2, Z=0, XRot=0, YRot=0, ZRot=0, Size=VAR_9, RandomX=0, " +
            "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)").Commands, 3);
        var fx = run[0].Effects.OrderBy(x => x.Index).ToList();
        Check("viewer: Graphic_Effect X=VAR_6|NEG (3) -3, Y 3, Z unknown 0, Size=VAR_5 2.5",
              fx.Count > 0 ? fx[0].X + " " + fx[0].Y + " " + fx[0].Z + " " + fx[0].Size : "none", "-3 3 0 2.5");
        Check("viewer: Size unknown: drawn as 1 (stand-in), numbers as they are", fx.Count > 1 ? fx[1].X + " " + fx[1].Y + " " + fx[1].Size : "none", "1 2 1");
        Check("viewer: the command's own words untouched (shown as written)", fx.Count > 0 && fx[0].Line.Contains("Size=VAR_5") && fx[0].Line.Contains("X=VAR_6|NEG"), true);
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile(
            "SET_FLOAT(Value=255, Variable=VAR_5)\nSET_FLOAT(Value=0, Variable=VAR_6)\n" +
            "Graphic_Effect(Graphic=0x1000009, Bone=0, X=0, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=1, RandomX=0, " +
            "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)\n" +
            "LAST_EFFECT_SET_COLOR(Red=VAR_5|FOLLOW, Green=VAR_6, Blue=VAR_9)\nLAST_EFFECT_SET_ALPHA(Alpha=VAR_9)").Commands, 3);
        var e = run[0].Effects.FirstOrDefault();
        Check("viewer: LAST_EFFECT_SET_COLOR from variables (255, 0, unknown: full 255); its alpha unknown: an effect's 100",
              e != null ? e.R + " " + e.G + " " + e.B + " " + e.A : "none", "255 0 255 100");
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile("SET_FLOAT(Value=0.5, Variable=VAR_5)\nSet_Frame_Speed(Multiplier=VAR_5|FOLLOW)\n" +
                                                                 "FRAME(Frames=4)\nSET_FLOAT(Value=1, Variable=VAR_9)").Commands, 6);
        Check("viewer: Set_Frame_Speed(Multiplier=VAR_5) with VAR_5 0.5: the frames move at 0.5", run[2].Speed, 0.5);
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile("Set_Frame_Speed(Multiplier=VAR_9)\nFRAME(Frames=4)").Commands, 4);
        Check("viewer: Set_Frame_Speed(Multiplier=unknown): 1 (stand-in)", run[2].Speed, 1.0);
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile("SET_FLOAT(Value=7.6, Variable=VAR_5)\n" +
            "Sword_Glow(Texture1=1, Texture2=0x89, BlurLength=VAR_5, Bone1=0x3E8, X1=1, Y1=0, Z1=0, Bone2=0x3E8, X2=13, Y2=0, Z2=0, " +
            "Terminate=1, Graphic=0x3050000, Bone3=0x3E8, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, Axis=0, Unused=0, " +
            "BlendMode=0xB, Shader=1)").Commands, 3);
        var tr = run[1].Trails.FirstOrDefault();
        Check("viewer: Sword_Glow BlurLength=VAR_5 (7.6): an int field, rounded to 8", tr != null ? tr.Blur.ToString() : "none", "8");
        run = new Sm4shCommand.Viewer.HitboxRunner().Run(Compile("SET_FLOAT(Value=4, Variable=VAR_3)\nSET_FLOAT(Value=VAR_3|NEG, Variable=VAR_5)\n" +
            "Graphic_Effect(Graphic=0x1000009, Bone=0, X=VAR_5, Y=0, Z=0, XRot=0, YRot=0, ZRot=0, Size=1, RandomX=0, " +
            "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)").Commands, 2);
        Check("viewer: SET_FLOAT(Value=VAR_3|NEG) copies minus VAR_3 (4): X -4", run[0].Effects.Count > 0 ? run[0].Effects[0].X : float.NaN, -4f);
        Check("stand-ins: Size 1, SpeedX 0, Speed 1, Red 255, R 1, an effect's Alpha 100, Color_Overlay's 255, X 0",
              string.Join(" ", new[] { Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("Graphic_Effect", "Size"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("SET_SPEED_EX_2_arg_form", "SpeedX"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("AREA_WIND_2ND", "Speed"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("EFFECT_COLOR", "Red"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("LAST_PARTICLE_SET_COLOR", "R"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("Graphic_Effect6", "Alpha"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("Color_Overlay", "Alpha"),
                  Sm4shCommand.Viewer.HitboxRunner.CmdVarStandIn("Position_Set", "X") }), "1 0 1 255 1 100 255 0");

        // ---- every example of every command compiles and round-trips; each covered command has one using a variable
        //      in a covered field (its "## Variables" help, too)
        int blocks = 0, bad = 0;
        foreach (var crc in ACMD_INFO.CMD_NAMES.Keys.OrderBy(x => ACMD_INFO.CMD_NAMES[x]))
        {
            var ex = ACMD_INFO.GetExample(crc);
            if (ex == null || ex.Count == 0) continue;
            var bl = new List<List<string>> { new List<string>() };
            foreach (var l in ex) { if (l.Trim().Length == 0) bl.Add(new List<string>()); else bl.Last().Add(l); }
            int i = 0, withVar = 0;
            foreach (var b in bl.Where(x => x.Any(l => !l.TrimStart().StartsWith("//"))))
            {
                i++;
                blocks++;
                FighterVariable.ClearNewVars();
                string what = $"{ACMD_INFO.CMD_NAMES[crc]} example {i}";
                try
                {
                    var c1 = Compile(string.Join("\n", b));
                    var c2 = Compile(c1.Deserialize());
                    if (Hex(Bytes(c2)) != Hex(Bytes(c1))) { bad++; Check(what + ": round-trips", Hex(Bytes(c2)), Hex(Bytes(c1))); }
                    if (T.ContainsKey(crc))
                        foreach (ACMDCommand c in c1.Commands.OfType<ACMDCommand>().Where(c => c.Ident == crc))
                            for (int k = 0; k < c.Parameters.Count; k++)
                                if (ACMDCommand.IsCmdVarField(crc, k) && ACMDCommand.IsHitboxVarWord(ACMDCommand.ParamWord(c.Parameters[k])))
                                { withVar++; break; }
                }
                catch (Exception x) { bad++; Check(what + ": compiles", x.Message, ""); }
            }
            if (T.ContainsKey(crc))
            {
                Check($"{ACMD_INFO.CMD_NAMES[crc]}: an example with a variable in a covered field", withVar > 0, true);
                var help = ACMD_INFO.GetHelp(crc) ?? new List<string>();
                Check($"{ACMD_INFO.CMD_NAMES[crc]}: its help has the Variables section",
                      help.Any(l => l.StartsWith("## Variables (new in v1.7.45")), true);
            }
        }
        FighterVariable.ClearNewVars();
        Console.WriteLine($"examples: {blocks} blocks, {bad} bad");
        Check("every example compiles and round-trips", bad, 0);

        Console.WriteLine($"{oks} ok, {fails} failures");
        return fails == 0 ? 0 : 1;
    }
}
