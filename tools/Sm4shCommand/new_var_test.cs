// New_Var in SALT / Sm4shCommand v1.4.9 - v1.4.10 (Mono): compile / decompile round trips, names surviving a saved file,
// errors, and every new command's examples. Run: mono NvTest.exe Events.cfg Aliases BODY_DIR TMP_DIR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;

class NvTest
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

    static ACMDScript Compile(string text, uint crc = 0x1234)
    {
        var s = new ACMDScript(crc);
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

    static void WriteAcmd(ACMDFile f, string path)
    {
        var orig = File.ReadAllBytes(path);
        var keys = f.Scripts.Keys.OrderBy(k => k).ToList();
        var body = new List<byte>();
        var table = new List<byte>();
        int baseOff = 0x10 + 8 * keys.Count, total = 0;
        Func<uint, byte[]> be = v => new[] { (byte)(v >> 24), (byte)(v >> 16), (byte)(v >> 8), (byte)v };
        foreach (var k in keys)
        {
            var sc = (ACMDScript)f.Scripts[k];
            table.AddRange(be(k));
            table.AddRange(be((uint)(baseOff + body.Count)));
            body.AddRange(Bytes(sc));
            total += sc.Count;
        }
        var outb = new List<byte>(orig.Take(8));
        outb.AddRange(be((uint)keys.Count));
        outb.AddRange(be((uint)total));
        outb.AddRange(table);
        outb.AddRange(body);
        File.WriteAllBytes(path, outb.ToArray());
    }

    static int Main(string[] args)
    {
        var errors = new List<string>();
        int n = ACMD_INFO.OverrideInfo(args[0], errors);
        Check("Events.cfg loads with no errors", string.Join("; ", errors), "");
        Check("commands", ACMD_INFO.CMD_NAMES.Count, 648);   // v1.7.47: + World_Stop; v1.7.43: + Trail_Start, Trail_Stop; v1.7.42: + Got_Hit_Check, Got_Hit_Get, Got_Hit_Reset; v1.7.41: + Hitbox_KB_Weight, Throw_KB_Weight; v1.7.40: + Status_Set_Hold; v1.7.36: + Hitbox_KB_Limit and the Extra commands' two KB forms; v1.7.35: + Effect_Loop; v1.7.14: + Outline_Shell; v1.7.13: + Outline_Set, Mesh_Visibility; v1.7.12: + Screen_Invert; v1.4.12: + Position_Place, Position_Offset_Get; v1.4.13: + Buffer_Clear, Buffer_Set; v1.7.0: + Time_Scale, Target_Time_Scale, Stage_Freeze; v1.7.3: + Line_Test; v1.7.4: + Var_Reset_Set; v1.7.5: + Hitbox_Hold; v1.7.6: + Effect_Camera
        Check("New_Var known: size 11, group", ACMD_INFO.CMD_SIZES[FighterVariable.NewVarIdent] + " " +
              ACMD_INFO.GetCategory(FighterVariable.NewVarIdent), "11 New Commands / Variables");
        Check("commands with help", ACMD_INFO.CMD_HELP.Count, 70);       // v1.7.43: + Trail_Start, Trail_Stop (Motion_Get's replaced); v1.7.42: + Got_Hit_Check, Got_Hit_Get, Got_Hit_Reset; v1.7.41: + Hitbox_KB_Weight, Throw_KB_Weight; v1.7.40: + Status_Set_Hold; v1.7.36: + Hitbox_KB_Limit, the two KB forms (the Extra commands' help); v1.7.35: + Effect_Loop; Cementoss v2: + Float_Var_Compare, SET_FLOAT (the CEM_* variables); v1.7.32: + Sound_Effect, Transient_Sound_Effect, Stop_Sound_Effect (sound ids); v1.7.31: + Sword_Glow, Sword_Glow2 (their new trail texture ids); v1.7.14: + Outline_Shell; v1.7.13: + Outline_Set, Mesh_Visibility; v1.7.12: + Screen_Invert; v1.7.0: + Time_Scale, Target_Time_Scale, Stage_Freeze; v1.7.3: + Line_Test; v1.7.4: + Var_Reset_Set; v1.7.5: + Hitbox_Hold; v1.7.6: + Effect_Camera
        Check("group help blocks", ACMD_INFO.GROUP_HELP.Count, 11);      // v1.7.0: + New Commands / Time & stage; v1.7.6: + New Commands / Effects
        LoadAliases(args[1]);
        Check("aliases loaded", FighterVariable.AliasCount > 500, true);

        // ---- a declaration, its bytes and its text
        FighterVariable.ClearNewVars();
        var s = Compile("New_Var(Name=charge, Type=int, Initial=0, Scope=move)\nINC_INT(Variable=charge)");
        var b = Bytes(s);
        Check("New_Var bytes", Hex(b.Take(44).ToArray()),
              "A321746C" + "0F000380" + "00000001" + "00000000" + "00000001" + "63686172" + "67650000" + "00000000" +
              "00000000" + "00000000" + "00000000");
        Check("INC_INT(charge) -> 0x0F000380", Hex(b.Skip(44).Take(8).ToArray()), "8827F88C0F000380");
        Check("decompiled", s.Deserialize(), string.Join(Environment.NewLine, "New_Var(Name=charge, Type=int, Initial=0, Scope=move, Slot=0)",
              "INC_INT(Variable=charge)", "Script_End()"));
        var s2 = Compile(s.Deserialize());
        Check("decompile -> compile: the same bytes", Hex(Bytes(s2)), Hex(b));

        // ---- defaults, positional, numbers, a second name, use before the declaration
        s = Compile("SET_FLOAT(Value=2.5, Variable=power)\nNew_Var(power)\nNew_Var(Name=hits, Type=1, Initial=3, Scope=1)\n" +
                    "Int_Var_Compare(Variable=hits, Method=3, Value=2)\nSUB_FLOAT_2(Variable=power, SourceVariable=hits)\n" +
                    "Hit_Get(Target=0, When=0, Variable=power)");
        var lines = s.Deserialize().Split(new[] { Environment.NewLine }, StringSplitOptions.None);
        Check("used above its declaration", lines[0], "SET_FLOAT(Value=2.5, Variable=power)");
        Check("defaults: float, 0, object, the next free slot", lines[1], "New_Var(Name=power, Type=float, Initial=0, Scope=object, Slot=1)");
        Check("numbers for Type / Scope", lines[2], "New_Var(Name=hits, Type=int, Initial=3, Scope=move, Slot=2)");
        Check("Int_Var_Compare by name", lines[3], "Int_Var_Compare(Variable=hits, Method=0x3, Value=0x2)");
        Check("an int parameter (SUB_FLOAT_2) by name", lines[4], "SUB_FLOAT_2(Variable=power, SourceVariable=hits)");
        Check("a new command's Variable by name", lines[5], "Hit_Get(Target=0x0, When=0x0, Variable=power)");
        Check("their IDs", Hex(Bytes(s).Skip(4).Take(8).ToArray()), "402000000F000381");
        // another script uses the names without declaring them; a name's slot is kept when declared again
        s = Compile("INC_INT(Variable=CHARGE)\nNew_Var(Name=charge, Type=int)");
        Check("another script: the same name (any case) -> the same ID; re-declared: the same slot",
              Hex(Bytes(s).Take(8).ToArray()) + " " + s.Deserialize().Split('\n')[1].Trim(),
              "8827F88C0F000380 New_Var(Name=charge, Type=int, Initial=0, Scope=object, Slot=0)");
        s = Compile("New_Var(Name=fixed, Initial=-1.25, Slot=40)\nSET_INT(Value=1, Variable=fixed)");
        Check("Slot=40, Initial -1.25", s.Deserialize().Split('\n')[0].Trim(), "New_Var(Name=fixed, Type=float, Initial=-1.25, Scope=object, Slot=40)");
        Check("... its ID 0x0F0003A8", Hex(Bytes(s).Skip(4).Take(4).ToArray()), "0F0003A8");
        s = Compile("New_Var(Name=next)");
        Check("auto slot skips the taken ones (0, 1, 2, 40)", s.Deserialize().Split('\n')[0].Trim(),
              "New_Var(Name=next, Type=float, Initial=0, Scope=object, Slot=3)");
        s = Compile("New_Var(Name=name_of_24_characters_ab, Type=int, Initial=7)");
        Check("24 characters (all 6 words)", s.Deserialize().Split('\n')[0].Trim(),
              "New_Var(Name=name_of_24_characters_ab, Type=int, Initial=7, Scope=object, Slot=4)");
        Check("raw form (10 parameters) still compiles", Hex(Bytes(Compile(
              "New_Var(Name=0x0F000385, Type=0, Initial=0, Scope=0, Text1=0x6162, Text2=0, Text3=0, Text4=0, Text5=0, Text6=0)")).Take(28).ToArray()),
              "A321746C0F0003850000000000000000000000000000616200000000");

        // ---- v1.7.4: New_Var's Reset (bits 8-11 of the Scope word; 0: the words as before)
        FighterVariable.ClearNewVars();
        s = Compile("New_Var(Name=combo, Type=int, Initial=0, Scope=object, Reset=2)");
        Check("Reset=2: Scope's word 0x200", Hex(Bytes(s).Skip(16).Take(4).ToArray()), "00000200");
        Check("Reset=2 shown (before Slot)", s.Deserialize().Split('\n')[0].Trim(),
              "New_Var(Name=combo, Type=int, Initial=0, Scope=object, Reset=2, Slot=0)");
        Check("... round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        s = Compile("New_Var(Name=flag, Type=int, Scope=move, Reset=landing|ledge)");
        Check("Reset by names (landing|ledge = 6) with Scope move: 0x601", Hex(Bytes(s).Skip(16).Take(4).ToArray()), "00000601");
        Check("... shown as the number", s.Deserialize().Split('\n')[0].Trim(),
              "New_Var(Name=flag, Type=int, Initial=0, Scope=move, Reset=6, Slot=1)");
        s = Compile("New_Var(Name=buff, Initial=1, Reset=KO+hit)");
        Check("KO+hit = 9", Hex(Bytes(s).Skip(16).Take(4).ToArray()), "00000900");
        s = Compile("New_Var(Name=plain, Type=int, Initial=0, Scope=move, Reset=0)");
        Check("Reset=0: the old word (1), not shown", Hex(Bytes(s).Skip(16).Take(4).ToArray()) + " " +
              s.Deserialize().Split('\n')[0].Trim(), "00000001 New_Var(Name=plain, Type=int, Initial=0, Scope=move, Slot=3)");
        Check("Reset 16: an error", Error("New_Var(Name=bad, Reset=16)").Contains("Reset"), true);
        Check("Reset=jump: an error", Error("New_Var(Name=bad2, Reset=jump)").Contains("Reset"), true);
        s = Compile("Var_Reset_Set(Variable=VAR_0, Reset=2, Value=0, Owner=0)\nVar_Reset_Set(Variable=combo, Reset=9, Value=1.5, Owner=4)");
        Check("Var_Reset_Set: 5 words, its CRC, the variable by name", Hex(Bytes(s).Take(20).ToArray()),
              "048FC81B0F000300000000020000000000000000");
        Check("Var_Reset_Set round-trips (a New_Var name too)", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("... shown", s.Deserialize().Split('\n')[1].Trim(), "Var_Reset_Set(Variable=combo, Reset=0x9, Value=1.5, Owner=0x4)");
        // ---- v1.7.5: Hitbox_Hold(ID, Mode) (exe_v46y_hold)
        s = Compile("Hitbox_Hold(ID=1, Mode=1)\nHitbox_Hold(ID=-1, Mode=2)");
        Check("Hitbox_Hold: 3 words, its CRC, ID, Mode; ID -1 (then the end marker)", Hex(Bytes(s)),
              "AB0FC57C0000000100000001AB0FC57CFFFFFFFF000000025766F889");
        Check("Hitbox_Hold round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Hitbox_Hold: New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(0xAB0FC57C), "New Commands / Hitboxes & hits");
        // ---- v1.7.36: Hitbox_KB_Limit(ID, KBMin, KBMax) (exe_v46z_ui13 / gkb24); the Extra commands' KB forms are
        //      checked in hitbox_var_test.cs
        s = Compile("Hitbox_KB_Limit(ID=0, KBMin=30, KBMax=75)\nHitbox_KB_Limit(ID=-1, KBMin=0, KBMax=0)");
        Check("Hitbox_KB_Limit: 4 words, its CRC, ID, two floats; ID -1, 0, 0 (then the end marker)", Hex(Bytes(s)),
              "E79939740000000041F0000042960000E7993974FFFFFFFF00000000000000005766F889");
        Check("Hitbox_KB_Limit round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Hitbox_KB_Limit shown", s.Deserialize().Split('\n')[0].Trim(), "Hitbox_KB_Limit(ID=0x0, KBMin=30, KBMax=75)");
        Check("Hitbox_KB_Limit: New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(0xE7993974), "New Commands / Hitboxes & hits");
        // ---- v1.7.41: Hitbox_KB_Weight(ID, Weight) / Throw_KB_Weight(Kind, Weight) (GigaMac v27,
        //      tools/gigamac_uspec_cave.py): Weight a float or a variable (as Hitbox_KB_Limit's KBMin / KBMax)
        s = Compile("Hitbox_KB_Weight(ID=2, Weight=100)\nHitbox_KB_Weight(ID=-1, Weight=0)\nThrow_KB_Weight(Kind=0, Weight=100)");
        Check("Hitbox_KB_Weight / Throw_KB_Weight: 3 words each, their CRCs, the ID / Kind, a float (then the end marker)",
              Hex(Bytes(s)), "1D8F8EED0000000242C800001D8F8EEDFFFFFFFF00000000209B836A0000000042C800005766F889");
        Check("Hitbox_KB_Weight / Throw_KB_Weight round-trip", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Hitbox_KB_Weight shown", s.Deserialize().Split('\n')[0].Trim(), "Hitbox_KB_Weight(ID=0x2, Weight=100)");
        s = Compile("Hitbox_KB_Weight(ID=2, Weight=VAR_3)\nThrow_KB_Weight(Kind=0, Weight=VAR_3|NEG)");
        Check("Hitbox_KB_Weight / Throw_KB_Weight: Weight from a variable (VAR_3; |NEG) compiles to the variable's word",
              ACMDCommand.IsHitboxVarWord(BitConverter.ToUInt32(Bytes(s).Skip(8).Take(4).Reverse().ToArray(), 0)) &&
              ACMDCommand.IsHitboxVarWord(BitConverter.ToUInt32(Bytes(s).Skip(20).Take(4).Reverse().ToArray(), 0)), true);
        Check("... and round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Hitbox_KB_Weight: New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(0x1D8F8EED), "New Commands / Hitboxes & hits");
        Check("Throw_KB_Weight: New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(0x209B836A), "New Commands / Hitboxes & hits");
        // ---- v1.7.40: Status_Set_Hold(Target, Status, Hold, Frames) (status_trail v2); Status_Set keeps its 3 words
        s = Compile("Status_Set_Hold(Target=2, Status=0x59, Hold=1, Frames=8)\nStatus_Set(Target=12, Status=0x46)");
        Check("Status_Set_Hold: 5 words, its CRC, Target, Status, Hold, Frames; Status_Set still 3 (then the end marker)",
              Hex(Bytes(s)), "C656BBA0000000020000005900000001000000084F6B304E0000000C000000465766F889");
        Check("Status_Set_Hold round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Status_Set_Hold shown", s.Deserialize().Split('\n')[0].Trim(), "Status_Set_Hold(Target=0x2, Status=0x59, Hold=0x1, Frames=0x8)");
        Check("Status_Set_Hold: New Commands / Fighter state", ACMD_INFO.GetCategory(0xC656BBA0), "New Commands / Fighter state");
        // ---- v1.7.6: Effect_Camera(Graphic, X, Y, Z, XRot, YRot, ZRot, Size, Mode, Frames, Flags) (exe_v46z_camfx)
        s = Compile("Effect_Camera(Graphic=0x3410012, X=0, Y=0.5, Z=20, XRot=0, YRot=0, ZRot=90, Size=1.9, Mode=1, Frames=90, Flags=1)");
        Check("Effect_Camera: 12 words, its CRC, Graphic, 7 floats, Mode, Frames, Flags (then the end marker)", Hex(Bytes(s)),
              "F20DCF5803410012000000003F00000041A00000000000000000000042B400003FF33333000000010000005A000000015766F889");
        Check("Effect_Camera round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Effect_Camera shown (ints in hex, the editor's default)", s.Deserialize().Split('\n')[0].Trim(),
              "Effect_Camera(Graphic=0x3410012, X=0, Y=0.5, Z=20, XRot=0, YRot=0, ZRot=90, Size=1.9, Mode=0x1, Frames=0x5A, Flags=0x1)");
        Check("Effect_Camera: New Commands / Effects", ACMD_INFO.GetCategory(0xF20DCF58), "New Commands / Effects");
        // ---- v1.7.12: Screen_Invert(Mode, Strength, Frames, FadeIn, FadeOut, Saturation, Brightness, Red, Green, Blue) (exe_v46z_inv)
        s = Compile("Screen_Invert(Mode=1, Strength=1, Frames=30, FadeIn=0, FadeOut=20, Saturation=0.15, Brightness=0.6, Red=102, Green=104, Blue=110)");
        Check("Screen_Invert: 11 words, its CRC, Mode, Strength, Frames, FadeIn, FadeOut, 5 floats (then the end marker)", Hex(Bytes(s)),
              "370CA2AD000000013F8000000000001E00000000000000143E19999A3F19999A42CC000042D0000042DC00005766F889");
        Check("Screen_Invert round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Screen_Invert shown (ints in hex, the editor's default)", s.Deserialize().Split('\n')[0].Trim(),
              "Screen_Invert(Mode=0x1, Strength=1, Frames=0x1E, FadeIn=0x0, FadeOut=0x14, Saturation=0.15, Brightness=0.6, Red=102, Green=104, Blue=110)");
        Check("Screen_Invert: New Commands / Effects", ACMD_INFO.GetCategory(0x370CA2AD), "New Commands / Effects");

        // ---- v1.7.13: Outline_Set(Target, Red, Green, Blue, Alpha, Tint, Frames, FadeIn, FadeOut, Flash) and
        //      Mesh_Visibility(Target, Mesh, Visible, Persist) (exe_v46z_outline); a name in quotes is its CRC32
        s = Compile("Outline_Set(Target=0, Red=255, Green=255, Blue=255, Alpha=510, Tint=0, Frames=120, FadeIn=4, FadeOut=10, Flash=0)");
        Check("Outline_Set: 11 words, its CRC, Target, 5 floats, Frames, FadeIn, FadeOut, Flash (then the end marker)", Hex(Bytes(s)),
              "DB280FCF00000000437F0000437F0000437F000043FF00000000000000000078000000040000000A000000005766F889");
        Check("Outline_Set round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Outline_Set: New Commands / Effects", ACMD_INFO.GetCategory(0xDB280FCF), "New Commands / Effects");
        s = Compile("Mesh_Visibility(Target=0, Mesh=\"stethoscope_VIS_O_OBJ\", Visible=0, Persist=1)");
        Check("Mesh_Visibility: 5 words, Mesh=\"name\" -> the name's CRC32 (exact case)", Hex(Bytes(s)),
              "D627E02A000000001B9A6F8400000000000000015766F889");
        Check("Mesh_Visibility round-trips (shown with the hash)", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Mesh_Visibility shown", s.Deserialize().Split('\n')[0].Trim(),
              "Mesh_Visibility(Target=0x0, Mesh=0x1B9A6F84, Visible=0x0, Persist=0x1)");
        Check("Mesh_Visibility(Mesh=-1): every override ends", Hex(Bytes(Compile("Mesh_Visibility(Target=0, Mesh=-1, Visible=0, Persist=0)"))),
              "D627E02A00000000FFFFFFFF00000000000000005766F889");
        Check("Mesh_Visibility: New Commands / Animation", ACMD_INFO.GetCategory(0xD627E02A), "New Commands / Animation");
        // ---- v1.7.14: Outline_Shell(Target, Red, Green, Blue, Alpha, Width, Frames, FadeIn, FadeOut, Flash, Blend)
        //      (exe_v46z_outline2); Mesh_Visibility's multi-part meshes (the same words)
        s = Compile("Outline_Shell(Target=0, Red=255, Green=255, Blue=255, Alpha=255, Width=1.5, Frames=120, FadeIn=4, FadeOut=10, Flash=0, Blend=1)");
        Check("Outline_Shell: 12 words, its CRC, Target, 5 floats (Width 1.5), Frames, FadeIn, FadeOut, Flash, Blend", Hex(Bytes(s)),
              "FFC6078500000000437F0000437F0000437F0000437F00003FC0000000000078000000040000000A00000000000000015766F889");
        Check("Outline_Shell round-trips", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Outline_Shell: a game-unit width (-0.4) compiles", Hex(Bytes(Compile("Outline_Shell(Target=0, Red=0, Green=0, Blue=0, Alpha=255, Width=-0.4, Frames=0, FadeIn=0, FadeOut=0, Flash=0, Blend=0)"))).Substring(48, 8),
              "BECCCCCD");
        Check("Outline_Shell: New Commands / Effects", ACMD_INFO.GetCategory(0xFFC60785), "New Commands / Effects");
        Check("Mesh_Visibility v1.7.14: a multi-part mesh's name compiles as any (HammerM2_O_OBJ's CRC32)",
              Hex(Bytes(Compile("Mesh_Visibility(Target=0, Mesh=\"HammerM2_O_OBJ\", Visible=0, Persist=0)"))).Substring(16, 8),
              System.Security.Cryptography.Crc32.Compute("HammerM2_O_OBJ").ToString("X8"));

        // ---- errors
        Check("unknown name", Error("INC_INT(Variable=nothing_here)"),
              "unknown variable or alias \"nothing_here\" (a new variable needs New_Var(Name=nothing_here) in one of the fighter's scripts)");
        Check("an alias name", Error("New_Var(Name=VAR_0)"), "New_Var: VAR_0 is already a variable name (Aliases folder): pick another");
        Check("a command name", Error("New_Var(Name=frame)"), "New_Var: frame is a command's name: pick another");
        Check("too long", Error("New_Var(Name=name_of_25_characters_abc)"), "New_Var: \"name_of_25_characters_abc\" is longer than 24 characters");
        Check("not a name", Error("New_Var(Name=2fast)"), "New_Var: \"2fast\" isn't a name (letters, digits and _, not starting with a digit)");
        Check("no name", Error("New_Var(Type=int)"), "New_Var needs a Name (e.g. New_Var(Name=charge))");
        Check("bad type", Error("New_Var(Name=x1, Type=double)"), "New_Var: Type is float or int, not \"double\"");
        Check("bad slot", Error("New_Var(Name=x1, Slot=64)"), "New_Var: Slot must be 0-63 (or auto), not \"64\"");
        Check("unknown key", Error("New_Var(Name=x1, Value=3)") != null, true);

        // ---- 64 slots
        FighterVariable.ClearNewVars();
        Compile(string.Join("\n", Enumerable.Range(0, 64).Select(i => $"New_Var(Name=v{i})")));
        Check("64 names: slots 0-63", FighterVariable.NewVars.Select(v => v.Slot).SequenceEqual(Enumerable.Range(0, 64)), true);
        Check("a 65th: an error", Error("New_Var(Name=v64)"), "New_Var: all 64 slots have names already (give Slot= to share one)");
        Check("a 65th sharing a slot", Error("New_Var(Name=v64, Slot=3)"), null);

        // ---- a preview compile (the Hitbox Viewer following the editor) leaves no half-typed names behind
        FighterVariable.ClearNewVars();
        Compile("New_Var(Name=kept)");
        var before = FighterVariable.SaveNewVars();
        Compile("New_Var(Name=c)\nNew_Var(Name=ch)");
        FighterVariable.RestoreNewVars(before);
        Check("preview: only the names from before", string.Join(",", FighterVariable.NewVars.Select(v => v.Name + "=" + v.Slot)), "kept=0");

        // ---- aliases off: hex, which compiles back
        FighterVariable.ClearNewVars();
        s = Compile("New_Var(Name=charge, Type=int)\nINC_INT(Variable=charge)");
        FighterVariable.ShowAliases = false;
        string off = s.Deserialize();
        FighterVariable.ShowAliases = true;
        Check("aliases off: the use in hex, New_Var still named", off.Split('\n')[1].Trim(), "INC_INT(Variable=0x0F000380)");
        Check("... compiles back", Hex(Bytes(Compile(off))), Hex(Bytes(s)));

        // ---- names survive a saved file (new session: no names known until the file is opened)
        string body = args[2], tmp = args[3];
        Directory.CreateDirectory(tmp);
        string path = Path.Combine(tmp, "game.bin");
        File.Copy(Path.Combine(body, "game.bin"), path, true);
        FighterVariable.ClearNewVars();
        var file = new ACMDFile(path);
        var keys = file.Scripts.Keys.Take(2).ToArray();
        var a = (ACMDScript)file.Scripts[keys[0]];
        var bscr = (ACMDScript)file.Scripts[keys[1]];
        string aText = "New_Var(Name=charge, Type=int, Initial=0, Scope=move)\nFRAME(Frames=5)\nINC_INT(Variable=charge)\n" +
                       "Int_Var_Compare(Variable=charge, Method=3, Value=20)\nTrue(Offset=0){\n    SET_FLOAT(Value=1.5, Variable=boost)\n}\n" + a.Deserialize();
        string bText = "New_Var(Name=boost, Initial=1, Scope=object)\nFloat_Var_Compare(Variable=boost, Method=5, Value=1)\n" + bscr.Deserialize();
        bscr.Serialize(bText);      // (boost is declared in B: compiled first, so A can use it)
        a.Serialize(aText);
        string aWant = a.Deserialize(), bWant = bscr.Deserialize();
        byte[] aBytes = Bytes(a), bBytes = Bytes(bscr);
        string saved = Path.Combine(tmp, "game_saved.bin");
        File.Copy(path, saved, true);
        WriteAcmd(file, saved);     // (SALT's Export maps a temp file, which Mono refuses: the same bytes by hand)
        FighterVariable.ClearNewVars();
        Check("a new session: no names", FighterVariable.NewVars.Count, 0);
        var again = new ACMDFile(saved);
        Check("reopened: the names from the file", string.Join(",", FighterVariable.NewVars.Select(v => v.Name + "=" + v.Slot + "/" + v.TypeName + "/" + v.ScopeName)),
              "boost=0/float/object,charge=1/int/move");
        Check("reopened: script A's text (names everywhere)", ((ACMDScript)again.Scripts[keys[0]]).Deserialize(), aWant);
        Check("reopened: script B's text", ((ACMDScript)again.Scripts[keys[1]]).Deserialize(), bWant);
        Check("reopened: the bytes", Hex(Bytes((ACMDScript)again.Scripts[keys[0]])) + Hex(Bytes((ACMDScript)again.Scripts[keys[1]])),
              Hex(aBytes) + Hex(bBytes));
        Check("script A's first lines", string.Join(" | ", aWant.Split('\n').Take(6).Select(x => x.Trim())),
              "New_Var(Name=charge, Type=int, Initial=0, Scope=move, Slot=1) | FRAME(Frames=5) | INC_INT(Variable=charge) | " +
              "Int_Var_Compare(Variable=charge, Method=0x3, Value=0x14) | True(Offset=0x5){ | SET_FLOAT(Value=1.5, Variable=boost)");

        // ---- every script of the fighter's four files: decompile -> compile gives the same bytes (no regressions)
        foreach (var name in new[] { "game.bin", "effect.bin", "sound.bin", "expression.bin" })
        {
            var f = new ACMDFile(Path.Combine(body, name));
            int bad = 0, total = 0;
            foreach (var kv in f.Scripts)
            {
                var sc = (ACMDScript)kv.Value;
                total++;
                try { if (Hex(Bytes(Compile(sc.Deserialize()))) != Hex(Bytes(sc))) bad++; }
                catch (Exception) { bad++; }
            }
            Check($"{name}: every script round-trips ({total}; effect.bin: its 5 else-if chains differ, as upstream)", bad, name == "effect.bin" ? 5 : 0);
        }

        // ---- v1.7.42: Got_Hit_Check(Target, When, Kinds, From) / Got_Hit_Get(Target, When, Variable, AttackerVariable) /
        //      Got_Hit_Reset(Target) (tools/got_hit_cave.py): ints, the _Get's two variables
        s = Compile("Got_Hit_Check(Target=0, When=0, Kinds=207, From=0)\nGot_Hit_Get(Target=13, When=1, Variable=VAR_0, AttackerVariable=VAR_1)\nGot_Hit_Reset(Target=0)");
        Check("Got_Hit_Check / _Get / _Reset: 5 / 5 / 2 words, their CRCs, the numbers, the variables' words (then the end marker)",
              Hex(Bytes(s)), "E7D4FE230000000000000000000000CF00000000" + "68451C3B0000000D00000001" + Hex(Bytes(s)).Substring(8 * 8, 8 * 2) +
              "8BC7ED7D00000000" + "5766F889");
        Check("Got_Hit_Check round-trip", Hex(Bytes(Compile(s.Deserialize()))), Hex(Bytes(s)));
        Check("Got_Hit_Check shown", s.Deserialize().Split('\n')[0].Trim(), "Got_Hit_Check(Target=0x0, When=0x0, Kinds=0xCF, From=0x0)");
        Check("Got_Hit_Get: its variables shown as given", s.Deserialize().Split('\n')[1].Trim(),
              "Got_Hit_Get(Target=0xD, When=0x1, Variable=VAR_0, AttackerVariable=VAR_1)");
        s = Compile("Got_Hit_Get(Target=12, When=1, Variable=VAR_2, AttackerVariable=0x0)");
        Check("Got_Hit_Get: AttackerVariable 0x0 (don't store it) compiles to 0 and round-trips", Hex(Bytes(s)).Substring(8 * 4, 8) + " " +
              (Hex(Bytes(Compile(s.Deserialize()))) == Hex(Bytes(s))), "00000000 True");
        foreach (var id in new uint[] { 0xE7D4FE23, 0x68451C3B, 0x8BC7ED7D })
            Check(ACMD_INFO.CMD_NAMES[id] + ": New Commands / Hitboxes & hits", ACMD_INFO.GetCategory(id), "New Commands / Hitboxes & hits");

        // ---- v1.7.43 (motion_trail v1): Trail_Start(ID + Sword_Glow's 26) / Trail_Stop(ID, FadeTime), Motion_Get's new targets
        s = Compile("Trail_Start(ID=1, Texture1=272, Texture2=273, BlurLength=8, Bone1=0x19, X1=0, Y1=0.1, Z1=0, Bone2=0x19, X2=0, Y2=14, " +
                    "Z2=0, Terminate=0, Graphic=0x3390001, Bone3=0x19, X=0, Y=0, Z=0, RotX=0, RotY=0, RotZ=0, Size=1, TrailMode=0, Axis=0, " +
                    "Unused=0, BlendMode=0xB, Shader=1)\nTrail_Stop(ID=-1, FadeTime=8)\nMotion_Get(Target=104, What=1, Variable=VAR_4)");
        string th = Hex(Bytes(s));
        Check("Trail_Start: 28 words (CRC 0xFCB475BD, the ID, Sword_Glow's 26: Y1 a float); Trail_Stop: 3 (-1, 8); Motion_Get 104",
              th.Substring(0, 8) + " " + th.Substring(8, 8) + " " + th.Substring(8 * 7, 8) + " " + th.Substring(8 * 28, 8 * 3) + " " + th.Substring(8 * 31, 8 * 2),
              "FCB475BD 00000001 3DCCCCCD 721AFDABFFFFFFFF00000008 4BD9E69A00000068");
        Check("Trail_Start / Trail_Stop / Motion_Get 104 round-trip", Hex(Bytes(Compile(s.Deserialize()))), th);
        foreach (var id in new uint[] { 0xFCB475BD, 0x721AFDAB })
            Check(ACMD_INFO.CMD_NAMES[id] + ": New Commands / Effects", ACMD_INFO.GetCategory(id), "New Commands / Effects");

        // ---- every new command's examples compile, and come back the same after decompile -> compile
        foreach (var kv in ACMD_INFO.CMD_EXAMPLE.Where(x => ACMD_INFO.GetCategory(x.Key).StartsWith("New Commands")))
        {
            var ex = kv.Value;
            var blocks = new List<List<string>> { new List<string>() };
            foreach (var l in ex) { if (l.Length == 0) blocks.Add(new List<string>()); else blocks.Last().Add(l); }
            int i = 0;
            foreach (var blk in blocks.Where(x => x.Count > 0))
            {
                i++;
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
        Console.WriteLine($"{oks} ok, {fails} failures");
        return fails == 0 ? 0 : 1;
    }
}
