// Moveset Mapper headless tests (Mono; the GUI part under Xvfb). Built next to MovesetMapper.exe:
//   csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll -r:<mono 4.5>/{mscorlib,System,System.Core,
//       System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs
//   python3 tools/moveset_mapper_fixtures.py FX
//   mono MapperTest.exe FX [gui=PICTURES]        the checks (FX/out/: the mapping it writes, for tools/moveset_mapper_test.py)
//   mono MapperTest.exe dump FILE.fbx            the reader's view of a file as JSON (tools/moveset_mapper_test.py cross-checks it)
//   mono MapperTest.exe skin MODEL.fbx [ANIM.fbx FRAME]   every mesh's skinned points as JSON (cross-checked with tools/fbx_preview.py)
//   mono MapperTest.exe render OUT.png MODEL.fbx [ANIM.fbx] [frames=0,6] [yaw=0,-90] [size=360] [extra=A.fbx,B.fbx] [bones=1]
//                                                a contact sheet through the preview's own code (real files: look at it)
//   mono MapperTest.exe shot OUTDIR FIGHTER SOURCE.fbx [extra=A.fbx,B.fbx] [slot=body/C01AttackS3S] [frames=0,10] [mode=source | base]
//                                                (Xvfb) the Mapper's window and preview with a real fighter and clip: pictures to look at
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Windows.Forms;
using MovesetMapper;
using MovesetMapper.Core;
using MovesetMapper.Fbx;
using MovesetMapper.Gui;

class MapperTest
{
    static int fails, passes;
    static readonly CultureInfo IC = CultureInfo.InvariantCulture;

    static void Check(string what, object got, object want)
    {
        string g = Show(got), w = Show(want);
        bool ok = g == w;
        if (ok) passes++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : ": " + g + " (want " + w + ")"));
    }

    static void True(string what, bool cond, string detail = "")
    {
        if (cond) passes++; else fails++;
        Console.WriteLine((cond ? "ok   " : "FAIL ") + what + (cond || detail.Length == 0 ? "" : ": " + detail));
    }

    static string Show(object o)
    {
        if (o == null) return "null";
        if (o is string) return (string)o;
        if (o is double) return ((double)o).ToString("R", IC);
        if (o is System.Collections.IEnumerable)
            return "[" + string.Join(", ", ((System.Collections.IEnumerable)o).Cast<object>().Select(Show)) + "]";
        return Convert.ToString(o, IC);
    }

    static int Main(string[] args)
    {
        Program.Headless = true;
        if (args.Length == 2 && args[0] == "dump") { Console.Write(Dump(args[1])); return 0; }
        if (args.Length >= 2 && args[0] == "skin") { Console.Write(SkinDump(args[1], args.Length > 2 ? args[2] : null, args.Length > 3 ? double.Parse(args[3], IC) : 0)); return 0; }
        if (args.Length >= 3 && args[0] == "render") return RenderSheet(args.Skip(1).ToArray());
        if (args.Length >= 4 && args[0] == "shot") return Shot(args.Skip(1).ToArray());
        if (args.Length < 1) { Console.WriteLine("usage: MapperTest.exe FIXTURES [gui=PICTURES] | dump FILE.fbx | skin MODEL [ANIM FRAME] | render OUT.png MODEL [ANIM] [options]"); return 2; }
        string fx = Path.GetFullPath(args[0]);
        string gui = args.Skip(1).Where(a => a.StartsWith("gui=")).Select(a => a.Substring(4)).FirstOrDefault();
        Project.ModAnimNamesPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ModAnimNames.txt");
        FbxChecks(fx);
        Malformed(fx);
        JsonChecks();
        BaseChecks(fx);
        BoneChecks(fx);
        MappingChecks(fx);
        PreviewChecks(fx);
        FolderPickerChecks(fx, false);
        if (gui != null) { FolderPickerChecks(fx, true); GuiChecks(fx, gui); Gui3DChecks(fx, gui); }
        Console.WriteLine(string.Format("{0} passed, {1} failed", passes, fails));
        return fails == 0 ? 0 : 1;
    }

    // ------------------------------------------------------------ the FBX reader against the generator's values
    static void FbxChecks(string fx)
    {
        var exp = Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))));
        foreach (var kv in Json.Obj(exp["files"]).OrderBy(k => k.Key, StringComparer.Ordinal))
        {
            var e = Json.Obj(kv.Value);
            var sc = FbxScene.Load(Path.Combine(fx, kv.Key));
            string f = kv.Key;
            Check(f + ": version / kind / fps", sc.Version + " " + sc.Kind + " " + sc.Fps.ToString(IC),
                  Json.GetInt(e, "version") + " " + Json.GetString(e, "kind") + " " + ((double)Json.GetNumber(e, "fps")).ToString(IC));
            var bones = Json.List(e["bones"]).Select(Json.Obj).ToList();
            Check(f + ": bones and their parents (" + bones.Count + ")",
                  sc.Bones.Select(b => b.Name + "<" + (b.BoneParent < 0 ? "-" : sc.Bones[b.BoneParent].Name)),
                  bones.Select(b => Json.GetString(b, "name") + "<" + (Json.GetString(b, "parent") ?? "-")));
            Check(f + ": meshes", sc.Meshes, Json.List(e["meshes"]).Cast<string>());
            var clips = Json.List(e["clips"]).Select(Json.Obj).ToList();
            Check(f + ": clips (name, first frame, frames, fps)",
                  sc.Clips.Select(c => c.Name + " " + Math.Round(c.StartFrame, 6).ToString(IC) + " " + c.Frames + " " + c.Fps.ToString(IC)),
                  clips.Select(c => Json.GetString(c, "name") + " " + Json.GetNumber(c, "start").Value.ToString(IC) + " " + Json.GetInt(c, "frames") + " " +
                                    Json.GetNumber(c, "fps").Value.ToString(IC)));
            var rest = sc.BoneWorlds(null, 0);
            double worst = 0;
            string worstBone = "";
            foreach (var rw in Json.Obj(e["rest_world"]))
            {
                var b = sc.Bone(rw.Key);
                var want = Json.List(rw.Value).Select(x => Convert.ToDouble(x, IC)).ToArray();
                var got = rest[b.BoneIndex].Position;
                double d = Math.Max(Math.Abs(got.X - want[0]), Math.Max(Math.Abs(got.Y - want[1]), Math.Abs(got.Z - want[2])));
                if (d > worst) { worst = d; worstBone = rw.Key; }
            }
            True(f + ": every bone's rest world position (largest difference " + worst.ToString("0.######", IC) + ")", worst < 1e-5, worstBone);
            foreach (var c in clips)
            {
                var clip = sc.Clip(Json.GetString(c, "name"));
                int n = 0;
                double bad = 0;
                string where = "";
                foreach (var s in Json.List(c["samples"]).Select(Json.List))
                {
                    var bone = sc.Models.First(m => m.Name == (string)s[0]);
                    int prop = (string)s[1] == "Lcl Translation" ? 0 : (string)s[1] == "Lcl Rotation" ? 1 : 2;
                    int ax = (int)(long)s[2], fr = (int)(long)s[3];
                    double want = Convert.ToDouble(s[4], IC);
                    double got = sc.Channel(bone, prop, clip, fr)[ax];
                    n++;
                    if (Math.Abs(got - want) > bad) { bad = Math.Abs(got - want); where = s[0] + " " + s[1] + " " + ax + " frame " + fr; }
                }
                True(string.Format(IC, "{0} {1}: {2} channel samples as written (largest difference {3:0.######})", f, clip.Name, n, bad), bad < 1e-4, where);
            }
        }
        // the cubic and constant curves (clips/taunt.fbx): constant holds, cubic passes through its keys
        var t = FbxScene.Load(Path.Combine(fx, "clips", "taunt.fbx"));
        var tc = t.Clips[0];
        Check("taunt: key kinds", tc.KeyKinds, new[] { "constant", "cubic", "linear" });
        var head = t.Bone("head");
        Check("taunt: the head's constant Y keys hold (frames 4, 5, 9, 12)", new[] { 4, 5, 9, 12 }.Select(fr => Math.Round(t.Channel(head, 1, tc, fr).Y, 4)),
              new[] { 0.0, 30.0, 30.0, -20.0 });
        var sp = t.Bone("spine_02");
        double mid = t.Channel(sp, 1, tc, 3).Z;
        True("taunt: the cubic spine curve between its keys 0 and 20 (frame 3: " + mid.ToString("0.###", IC) + ")", mid > 0 && mid < 20);
        // the folder: one clip a file
        var p = new Project();
        var added = p.AddFolder(Path.Combine(fx, "clips"));
        Check("a folder of FBX files: one source each, ids from the names", added.Select(s => s.Id + ":" + string.Join("|", s.Clips.Select(c => c.Name))),
              new[] { "jump:Armature|Jump", "taunt:Armature|Taunt", "walk:Armature|Walk" });
        Check("the same rig's signature in every file", p.Scenes.Values.Select(s => s.Signature).Distinct().Count(), 1);
        var a = FbxScene.Load(Path.Combine(fx, "rig_a.fbx"));
        var yup = a.BonePositions(null, 0);
        Check("rig A (Blender: armature turned -90 about X): the head above the pelvis in Y-up space",
              Math.Round(yup[a.Bone("head").BoneIndex].Y, 3) + " " + Math.Round(yup[a.Bone("pelvis").BoneIndex].Y, 3), "160 95");
    }

    static void Malformed(string fx)
    {
        var good = File.ReadAllBytes(Path.Combine(fx, "rig_a.fbx"));
        foreach (int cut in new[] { 30, 500, good.Length / 2 })
        {
            var b = good.Take(cut).ToArray();
            string msg = "";
            try { FbxScene.FromDocument(FbxDocument.Parse(b), "cut.fbx"); msg = "read"; }
            catch (FbxException e) { msg = "refused: " + e.Message; }
            catch (Exception e) { msg = "CRASH " + e.GetType().Name + ": " + e.Message; }
            True("a binary FBX cut at " + cut + " bytes is refused cleanly (" + msg + ")", msg.StartsWith("refused"));
        }
        var bad = (byte[])good.Clone();
        BitConverter.GetBytes(7100).CopyTo(bad, 23);
        string m6;
        try { FbxScene.FromDocument(FbxDocument.Parse(Encoding.ASCII.GetBytes("; FBX 6.1.0 project file\nFBXHeaderExtension:  {\n FBXVersion: 6100\n}\n")), "old.fbx"); m6 = "read"; }
        catch (FbxException e) { m6 = e.Message; }
        True("FBX 6 refused with a hint (" + m6 + ")", m6.Contains("FBX 7"));
        string m7;
        try { FbxDocument.Parse(Encoding.ASCII.GetBytes("Objects:  {\n  Model: 1, \"Model::x\" {\n")); m7 = "read"; }
        catch (FbxException e) { m7 = e.Message; }
        True("an ASCII FBX with an open block refused (" + m7 + ")", m7.Contains("not closed"));
        string m8;
        try { FbxDocument.Parse(Encoding.ASCII.GetBytes("hello")); m8 = "read"; }
        catch (FbxException e) { m8 = e.Message; }
        True("not an FBX at all refused (" + m8 + ")", m8.Contains("neither"));
    }

    // ------------------------------------------------------------ JSON
    static void JsonChecks()
    {
        var o = new JObj();
        o.Add("b", 1L);
        o.Add("a", new Dictionary<string, object> { { "z", 1.5 }, { "y", null }, { "x", "q\"\\\n" } });
        o.Add("l", new List<object> { 1L, 2.25, true });
        string s = Json.Write(o);
        Check("JSON: JObj keys in order, dictionaries sorted, short containers inline", s.Replace("\n", "|"),
              "{|  \"b\": 1,|  \"a\": {|    \"x\": \"q\\\"\\\\\\n\",|    \"y\": null,|    \"z\": 1.5|  },|  \"l\": [1, 2.25, true]|}|");
        var back = Json.Obj(Json.Parse(s));
        Check("JSON: read back", Json.GetString(Json.Obj(back["a"]), "x") + "|" + Json.GetNumber(Json.Obj(back["a"]), "z") + "|" + Show(back["l"]), "q\"\\\n|1.5|[1, 2.25, True]");
        string err;
        try { Json.Parse("{\"a\": [1, 2,}"); err = ""; } catch (JsonException e) { err = e.Message; }
        True("JSON: a syntax error names the line and column (" + err + ")", err.Contains("line 1, column"));
        Check("JSON: doubles shortest round-trip, whole doubles as integers", Json.Compact(new List<object> { 0.1, 1e-7, 60.0, -2.5 }), "[0.1, 1E-07, 60, -2.5]");
    }

    // ------------------------------------------------------------ the base fighter
    static void BaseChecks(string fx)
    {
        string f = Path.Combine(fx, "base", "testbase");
        string model, motion, script;
        BaseFighter.Guess(f, out model, out motion, out script);
        var b = BaseFighter.Load(f, model, motion, script, Project.ModAnimNamesPath);
        Check("base: bones, motion folders, prefix", b.Skeleton.Bones.Count + " " + string.Join(",", b.MotionFolders) + " " + b.Prefix,
              "34 body,bodyentry,bodyresult,bodyroutemap FitTestbaseBodyMain");
        Check("base: slots per folder", b.MotionFolders.Select(x => b.Slots.Count(s => s.Folder == x)), new[] { 19, 1, 3, 2 });
        var s1 = b.Slot("body", "C03AttackS4S");
        Check("base: C03AttackS4S = script AttackS4S (forward smash), 45 frames, a game script, smash group",
              s1.Script + " " + s1.Friendly + " " + s1.Frames + " " + s1.HasScript + " " + s1.Group, "AttackS4S forward smash 45 True smash");
        Check("base: no game script for B00Guard", b.Slot("body", "B00Guard").HasScript, false);
        var groups = new[] { "C00Attack11", "C05AttackAirN", "D00SpecialN", "E01ThrowF", "F00DamageHi1", "A02Run", "G01CliffCatch", "H00LightGet" }
            .Select(k => b.Slot("body", k).Group);
        Check("base: groups", groups, new[] { "ground", "aerial", "special", "throw", "damage", "movement", "movement", "other" });
        Check("base: entry / results -> taunts, entry and wins; routemap -> other",
              b.Slot("bodyentry", "J00Entry").Group + " " + b.Slot("bodyresult", "J02Win1").Group + " " + b.Slot("bodyroutemap", "J01AppealHi").Group, "appeal appeal other");
        Check("slot names: friendly hints", new[] { "AttackAirLw", "SpecialAirHiEnd", "Attack11", "Win2Wait", "Whatever" }.Select(SlotGroups.Friendly),
              new[] { "down air", "up special (air) - End", "jab 1", "victory 2 (held)", "" });
        var rest = b.RestPositions();
        Check("base: HeadN's rest position (Y up)", rest[b.Skeleton.Bones.FindIndex(x => x.Name == "HeadN")].ToString(), "(0, 10.1, 0.1)");
    }

    // ------------------------------------------------------------ the bone map
    static void BoneChecks(string fx)
    {
        var parse = new Dictionary<string, string>
        {
            { "Bip01 L UpperArm", "L:upperarm" }, { "upper_arm.L", "L:upperarm" }, { "forearm.R", "R:forearm" }, { "shin.L", "L:calf" },
            { "DEF-thigh.L", "L:thigh" }, { "J_L_Hand", "L:hand" }, { "mixamorig:LeftHandThumb2", "L:thumb#2" }, { "L_indexfinger_A", "L:index#1" },
            { "Bip01 R Finger0", "R:thumb#1" }, { "Bip01 L Finger21", "L:middle#2" }, { "spine.003", "spine#3" }, { "Lshoulder", "L:clavicle" },
            { "pelvis", "hips" }, { "ik_hand_gun", "hand drop" }, { "HeadTop_End", "head drop" }, { "左足", "L:-" }, { "c_root", "-" },
        };
        Check("bone names: the naming patterns", parse.Keys.Select(k => BoneMatcher.ParseSource(k).ToString()), parse.Values);
        var smash = new Dictionary<string, string>
        {
            { "LShoulderN", "L:clavicle" }, { "LShoulderJ", "L:upperarm" }, { "RArmJ", "R:forearm" }, { "LLegJ", "L:thigh" }, { "RKneeJ", "R:calf" },
            { "WaistN", "spine#1" }, { "BustN", "chest" }, { "RotN", "-" }, { "LHaveN", "L:-" }, { "RIndex2N", "R:index#2" }, { "HLP_LArmTwistjb", "-" },
        };
        Check("bone names: Smash's", smash.Keys.Select(k => BoneMatcher.ParseBase(k).ToString()), smash.Values);

        var p = new Project();
        string model, motion, script;
        BaseFighter.Guess(Path.Combine(fx, "base", "testbase"), out model, out motion, out script);
        p.SetBase(Path.Combine(fx, "base", "testbase"), model, motion, script);
        p.AddSource(Path.Combine(fx, "rig_a.fbx"));
        p.SuggestBones(false);
        var want = new Dictionary<string, string>
        {
            { "root", "TransN" }, { "pelvis", "HipN" }, { "spine_01", "WaistN" }, { "spine_02", "(extra)" }, { "spine_03", "BustN" }, { "neck_01", "NeckN" },
            { "head", "HeadN" }, { "head_end", "(drop)" }, { "clavicle_l", "LShoulderN" }, { "upperarm_l", "LShoulderJ" }, { "lowerarm_l", "LArmJ" },
            { "hand_l", "LHandN" }, { "thumb_01_l", "LThumb1N" }, { "thumb_02_l", "(extra)" }, { "index_01_l", "LIndex1N" }, { "index_03_r", "RIndex3N" },
            { "thigh_l", "LLegJ" }, { "calf_r", "RKneeJ" }, { "foot_l", "LFootJ" }, { "ball_r", "RToeN" }, { "ik_foot_root", "(drop)" }, { "ik_foot_l", "(drop)" },
        };
        Func<BoneEntry, string> show = e => e.Action == "map" ? e.To : "(" + e.Action + ")";
        Check("rig A (UE4 names) suggested by name", want.Keys.Select(k => k + "=" + show(p.BoneMap.Bones[k])), want.Select(kv => kv.Key + "=" + kv.Value));
        var w = p.BoneMap.Bones["weapon_r"];
        Check("rig A: weapon_r (no body-part name) by position -> the right hand's held-item bone", w.Action + " " + w.To + " " + w.By, "map RHaveN position");
        Check("rig A: every bone decided, by name 30", p.BoneMap.Bones.Count + " " + p.BoneMap.Bones.Count(kv => kv.Value.By == "name"), "37 30");
        // the user's choice survives a new suggestion
        p.BoneMap.Bones["spine_02"] = new BoneEntry { Action = "map", To = "BustN", By = "user" };
        p.SuggestBones(true);
        Check("a user's choice kept by Auto-suggest (and its target not reused)", show(p.BoneMap.Bones["spine_02"]) + " " + show(p.BoneMap.Bones["spine_03"]), "BustN (extra)");

        var q = new Project();
        q.SetBase(Path.Combine(fx, "base", "testbase"), model, motion, script);
        q.AddSource(Path.Combine(fx, "rig_b_ascii.fbx"));
        q.SuggestBones();
        var wb = new Dictionary<string, string>
        {
            { "Hips", "HipN" }, { "Spine", "WaistN" }, { "Spine1", "(extra)" }, { "Spine2", "BustN" }, { "Neck", "NeckN" }, { "Head", "HeadN" },
            { "HeadTop_End", "(drop)" }, { "LeftShoulder", "LShoulderN" }, { "LeftArm", "LShoulderJ" }, { "LeftForeArm", "LArmJ" }, { "LeftHand", "LHandN" },
            { "LeftHandIndex1", "LIndex1N" }, { "RightHandIndex3", "RIndex3N" }, { "LeftUpLeg", "LLegJ" }, { "LeftLeg", "LKneeJ" }, { "RightFoot", "RFootJ" },
            { "LeftToeBase", "LToeN" }, { "LeftToe_End", "(drop)" },
        };
        Check("rig B (Mixamo, ASCII) suggested by name", wb.Keys.Select(k => k + "=" + show(q.BoneMap.Bones["mixamorig:" + k])), wb.Select(kv => kv.Key + "=" + kv.Value));

        // by position alone: the rig's bones renamed to nothing useful
        var src = p.SourceBones().Select(b => new BoneInfo { Name = "b" + b.Name.GetHashCode().ToString("X8"), Parent = b.Parent, Depth = b.Depth, Pos = b.Pos }).ToList();
        var names = p.SourceBones().Select(b => b.Name).ToList();
        var pos = BoneMatcher.Suggest(src, p.BaseBones());
        var hits = new[] { "pelvis", "spine_01", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "foot_r" }.Select(n => n + "=" + show(pos[src[names.IndexOf(n)].Name]));
        Check("names that say nothing: the hips by position, the legs and the waist under them by direction", hits,
              new[] { "pelvis=HipN", "spine_01=WaistN", "thigh_l=LLegJ", "calf_l=LKneeJ", "foot_l=LFootJ", "ball_l=LToeN", "thigh_r=RLegJ", "foot_r=RFootJ" });
        Console.WriteLine("     (the rest: " + string.Join(", ", names.Where(n => pos[src[names.IndexOf(n)].Name].Action == "map")
                                                         .Select(n => n + "=" + pos[src[names.IndexOf(n)].Name].To)) + ")");
    }

    // ------------------------------------------------------------ the mapping file
    public static Project BuildProject(string fx)
    {
        var p = new Project();
        string f = Path.Combine(fx, "base", "testbase"), model, motion, script;
        BaseFighter.Guess(f, out model, out motion, out script);
        p.SetBase(f, model, motion, script);
        p.AddSource(Path.Combine(fx, "rig_a.fbx"));
        p.AddFolder(Path.Combine(fx, "clips"));
        p.SuggestBones();
        p.Mapping.Name = "testport";
        p.Mapping.DefaultYaw = -20;
        var b = p.Base;
        var e = p.Entry(b.Slot("body", "C00Attack11"), true);
        e.Use = "source";
        e.Pieces.Add(new Piece { Source = "rig_a", Clip = "Armature|Attack", First = 0, Last = 29 });
        e.Marks = Json.Parse("{\"hits\": [{\"id\": 0, \"first\": 5, \"last\": 8, \"bone\": \"RHandN\", \"size\": 4.5, \"offset\": [0, 0, 0], " +
                             "\"strength\": {\"damage\": 8, \"angle\": 361, \"kbg\": 100, \"bkb\": 30}}], \"cancel\": 25}");
        e = p.Entry(b.Slot("body", "A00Wait1"), true);
        e.Use = "source";
        e.Pieces.Add(new Piece { Source = "rig_a", Clip = "Armature|Idle", First = 0, Last = 39 });
        e.Pieces.Add(new Piece { Source = "walk", Clip = "Armature|Walk", First = 4, Last = 11 });
        e.Length = "base";
        e = p.Entry(b.Slot("body", "C03AttackS4S"), true);
        e.Use = "source";
        e.Pieces.Add(new Piece { Source = "taunt", Clip = "Armature|Taunt", First = 2, Last = 17 });
        e.Length = "frames";
        e.LengthFrames = 45;
        e.Yaw = 15;
        e.Height = 9.5;
        e.Hold = 3;
        e.Notes = "Charges while A is held; the hit comes out on release.";
        p.Entry(b.Slot("body", "A02Run"), true).Use = "base";
        var ns = p.AddNewSlot("body", "D00SpecialNHold");
        e = p.Entry(ns, true);
        e.Use = "source";
        e.Pieces.Add(new Piece { Source = "jump", Clip = "Armature|Jump", First = 0, Last = 15 });
        e.Notes = "Hold B: Highway Star waits behind him.";
        e = p.Entry(b.Slot("bodyresult", "J02Win1"), true);
        e.Use = "source";
        e.Pieces.Add(new Piece { Source = "taunt", Clip = "Armature|Taunt", First = 0, Last = 19 });
        e.Extra["future_field"] = "kept";
        p.Entry(b.Slot("body", "E01ThrowF"), true).Notes = "A command grab? (ask)";
        p.Mapping.Extra["stats"] = Json.Parse("{\"like\": \"mario\"}");
        return p;
    }

    static void MappingChecks(string fx)
    {
        string outDir = Path.Combine(fx, "out");
        Directory.CreateDirectory(outDir);
        var p = BuildProject(fx);
        string path = Path.Combine(outDir, "testport.mapping.json");
        p.Save(path);
        string text = File.ReadAllText(path);
        Check("mapping: saved with its bone map next to it", File.Exists(Path.Combine(outDir, "testport.bonemap.json")), true);
        foreach (var bit in new[] { "\"format\": \"moveset-mapper\"", "\"version\": 1", "\"fighter\": \"../base/testbase\"", "\"model\": \"model/body/c00/model.vbn\"",
                                    "\"motion\": \"motion\"", "\"script\": \"script/animcmd/body\"", "\"bonemap\": \"testport.bonemap.json\"",
                                    "\"file\": \"../rig_a.fbx\"", "\"file\": \"../clips/walk.fbx\"", "\"length\": 45", "\"length\": \"base\"", "\"new\": true",
                                    "\"future_field\": \"kept\"", "\"like\": \"mario\"", "\"cancel\": 25" })
            True("mapping text has " + bit, text.Contains(bit));
        Check("mapping: an untouched slot isn't written; a slot with only notes is (use null)",
              text.Contains("A01WalkSlow") + " " + text.Contains("\"E01ThrowF\": {\"name\": \"ThrowF\", \"use\": null, \"notes\""), "False True");
        int keyAt = text.IndexOf("\"format\""), slotsAt = text.IndexOf("\"slots\""), stats = text.IndexOf("\"stats\"");
        True("mapping: fixed key order (format first, slots, then unknown keys)", keyAt < slotsAt && slotsAt < stats);
        var q = Project.Open(path);
        Check("mapping: opened again with no problems", q.Problems, new string[0]);
        string again = Path.Combine(outDir, "again.mapping.json");
        q.Mapping.BoneMapPath = Path.Combine(outDir, "testport.bonemap.json");
        q.Save(again);
        Check("mapping: open + save gives the same text (deterministic, nothing lost)", File.ReadAllText(again), text);
        File.Delete(again);
        var e = q.Mapping.Slot("body", "C03AttackS4S");
        Check("mapping: a slot read back", string.Format(IC, "{0} {1} {2} {3} {4} {5} {6}", e.Use, e.Length, e.LengthFrames, e.Yaw, e.Height, e.Hold, e.ResultFrames(45)),
              "source frames 45 15 9.5 3 48");
        Check("mapping: result frames (pieces joined; the base's length)", q.Mapping.Slot("body", "A00Wait1").ResultFrames(60) + " " +
              q.Mapping.Slot("body", "C00Attack11").ResultFrames(20), "60 30");
        Check("mapping: counts (source, keep, undecided, total)", q.Counts(), new[] { 5, 1, 20, 26 });
        Check("mapping: the new slot is listed (in Specials)", q.AllSlots().Where(s => s.IsNew).Select(s => s.Id + " " + s.Group), new[] { "body/D00SpecialNHold special" });
        Check("mapping: the app's own check finds nothing", q.Check(), new string[0]);
        q.Mapping.Slot("body", "C00Attack11").Pieces[0].Last = 30;
        Check("mapping: a frame past the clip's end is found", q.Check(), new[] { "body/C00Attack11: frames 0 - 30 outside Armature|Attack (0 - 29)" });
        Check("new slot: a bad key / an existing one refused", q.NewSlotProblem("body", "SpecialN") + " | " + q.NewSlotProblem("body", "C00Attack11"),
              "a slot key is a capital letter, two digits and a name (e.g. D00SpecialNHold) | body/C00Attack11 already exists");
        foreach (var bad in new[] { "{\"format\": \"moveset-mapper\", \"version\": 2}", "{\"format\": \"other\", \"version\": 1}" })
        {
            string msg;
            try { MappingFile.Parse(bad, outDir); msg = "read"; } catch (JsonException x) { msg = x.Message; }
            True("mapping refused: " + msg, msg.Contains("newer Mapper") || msg.Contains("not a Moveset Mapper file"));
        }
        // paths: relative where possible
        Check("paths: relative", Paths.Relative("/a/b/c", "/a/b/d/e.fbx") + " " + Paths.Relative("/a/b", "/a/b/x") + " " + Paths.Relative("/a/b", "/a/b"), "../d/e.fbx x .");
        Check("paths: resolved", Paths.Resolve("/a/b", "../c/d.fbx").Replace('\\', '/'), "/a/c/d.fbx");
        var bm = BoneMap.Load(Path.Combine(outDir, "testport.bonemap.json"));
        Check("bone map: read back (rig, base, bones)", bm.RigBones + " " + bm.RigSignature.Length + " " + bm.Base + " " + bm.Bones.Count, "37 16 testbase 37");
        var r = new Project();
        r.SetBase(p.Mapping.BaseFighter, p.Mapping.BaseModel, p.Mapping.BaseMotion, p.Mapping.BaseScript);
        r.AddSource(Path.Combine(fx, "clips", "jump.fbx"));
        Check("bone map: reused on another file of the same rig", r.ApplyBoneMap(bm) + " " + r.BoneMap.Bones["upperarm_l"].To, "37 LShoulderJ");
    }


    // ------------------------------------------------------------ the 3D preview: meshes, skinning, textures, models
    static double MaxDiff(IList<double> got, IList<object> want)
    {
        var w = want.SelectMany(x => Json.List(x)).Select(x => Convert.ToDouble(x, IC)).ToList();
        if (got.Count != w.Count) return double.PositiveInfinity;
        return got.Select((g, i) => Math.Abs(g - w[i])).DefaultIfEmpty(0).Max();
    }

    static double TriArea(double[] p, int a, int b, int c)
    {
        double ux = p[3 * b] - p[3 * a], uy = p[3 * b + 1] - p[3 * a + 1], uz = p[3 * b + 2] - p[3 * a + 2];
        double vx = p[3 * c] - p[3 * a], vy = p[3 * c + 1] - p[3 * a + 1], vz = p[3 * c + 2] - p[3 * a + 2];
        double x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
        return 0.5 * Math.Sqrt(x * x + y * y + z * z);
    }

    static bool InTri(double[] p, int a, int b, int c, double qx, double qz)
    {
        // in the X-Z plane (the pentagon's)
        Func<int, int, double> side = (i, j) => (p[3 * j] - p[3 * i]) * (qz - p[3 * i + 2]) - (p[3 * j + 2] - p[3 * i + 2]) * (qx - p[3 * i]);
        double d1 = side(a, b), d2 = side(b, c), d3 = side(c, a);
        return !((d1 < 0 || d2 < 0 || d3 < 0) && (d1 > 0 || d2 > 0 || d3 > 0));
    }

    static void PreviewChecks(string fx)
    {
        var exp = Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["skinned"]);
        var em = Json.Obj(exp["meshes"]);
        var es = Json.Obj(em["Skin"]);
        var m = FbxScene.Load(Path.Combine(fx, "skinned", "model.fbx"));
        var anim = FbxScene.Load(Path.Combine(fx, "skinned", "anims", "wave.fbx"));
        Check("skinned: meshes read", m.MeshData.Select(x => x.Name), new[] { "Skin", "Knuckle" });
        var skin = m.MeshData[0];
        Check("skinned: points, polygons, n-gons, triangles, clusters",
              skin.PointCount + " " + skin.Polygons + " " + skin.Ngons + " " + skin.TriangleCount + " " + skin.Clusters.Count,
              Json.GetInt(es, "points") + " " + Json.GetInt(es, "polygons") + " " + Json.GetInt(es, "ngons") + " " + Json.GetInt(es, "triangles") + " " + Json.GetInt(es, "clusters"));
        Check("skinned: Blender-style clusters (Transform = the mesh in the bone's bind space)", skin.Clusters.Select(c => c.Convention).Distinct(), new[] { "blender" });
        Check("skinned: materials in connection order", skin.Materials.Select(x => x.Name), Json.List(es["materials"]).Cast<string>());
        var pm = Json.List(es["poly_materials"]).Select(x => Convert.ToInt32(x, IC)).ToList();
        Check("skinned: each triangle's material is its polygon's (by polygon, index to direct)",
              Enumerable.Range(0, skin.TriangleCount).Select(t => skin.TriMaterial[t]), Enumerable.Range(0, skin.TriangleCount).Select(t => pm[skin.TriPolygon[t]]));
        Check("skinned: a normal and a UV a corner (by polygon vertex); UV v flipped to image rows",
              (skin.CornerNormal == null ? 0 : skin.CornerNormal.Length / 3) + " " + (skin.CornerUV == null ? 0 : skin.CornerUV.Length / 2) + " " +
              skin.CornerUV[0] + "," + skin.CornerUV[1] + " " + skin.CornerUV[4] + "," + skin.CornerUV[5], "17 17 0,1 1,0");

        // the n-gon
        var ng = Json.Obj(exp["ngon"]);
        var pts = Json.List(ng["points"]).SelectMany(x => Json.List(x)).Select(x => Convert.ToDouble(x, IC)).ToArray();
        var tri = FbxGeometry.Triangulate(pts);
        double area = 0;
        for (int t = 0; t + 2 < tri.Count; t += 3) area += TriArea(pts, tri[t], tri[t + 1], tri[t + 2]);
        var notch = Json.List(ng["notch"]).Select(x => Convert.ToDouble(x, IC)).ToArray();
        bool covered = false;
        for (int t = 0; t + 2 < tri.Count; t += 3) covered |= InTri(pts, tri[t], tri[t + 1], tri[t + 2], notch[0], notch[2]);
        Check("n-gon: a concave pentagon -> 3 triangles covering its area (27), not its notch",
              (tri.Count / 3) + " " + Math.Round(area, 6).ToString(IC) + " " + covered, Json.GetInt(ng, "triangles") + " 27 False");
        var sq = FbxGeometry.Triangulate(new double[] { 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, -0.5, 0.5, 0 });
        double a2 = 0;
        var sqp = new double[] { 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, -0.5, 0.5, 0 };
        for (int t = 0; t + 2 < sq.Count; t += 3) a2 += TriArea(sqp, sq[t], sq[t + 1], sq[t + 2]);
        Check("n-gon: a convex pentagon -> 3 triangles, area 1.25", (sq.Count / 3) + " " + Math.Round(a2, 6).ToString(IC), "3 1.25");
        var ngTris = Enumerable.Range(0, skin.TriangleCount).Where(t => skin.TriPolygon[t] == 3).ToList();
        double meshArea = 0;
        foreach (var t in ngTris) meshArea += TriArea(skin.Points, skin.CornerPoint[skin.Tris[3 * t]], skin.CornerPoint[skin.Tris[3 * t + 1]], skin.CornerPoint[skin.Tris[3 * t + 2]]);
        Check("n-gon: the mesh's pentagon read as 3 triangles of area 27", ngTris.Count + " " + Math.Round(meshArea, 6).ToString(IC), "3 27");

        // skinning (CPU) against the generator's (sum of w x bone world x Transform x p / sum of w)
        var rest = m.ModelWorlds(null, 0);
        var posed = m.ModelWorldsFrom(anim, anim.Clips[0], Json.GetInt(exp, "frame").Value);
        foreach (var name in new[] { "Skin", "Knuckle" })
        {
            var md = m.MeshData.First(x => x.Name == name);
            double dr = MaxDiff(md.Skin(rest), Json.List(Json.Obj(em[name])["rest"]));
            double dp = MaxDiff(md.Skin(posed), Json.List(Json.Obj(em[name])["posed"]));
            True("skin: " + name + " at rest and at frame 7 of wave (a skeleton-only clip, bones by name) as the generator's", dr < 1e-3 && dp < 1e-3,
                 string.Format(IC, "max differences {0} / {1}", dr, dp));
        }
        var prop = FbxScene.Load(Path.Combine(fx, "skinned", "prop_model.fbx"));
        var pa = FbxScene.Load(Path.Combine(fx, "skinned", "anims", "wave@prop_rig.fbx"));
        double dq = MaxDiff(prop.MeshData[0].Skin(prop.ModelWorldsFrom(pa, pa.Clips[0], 7)), Json.List(Json.Obj(em["PropMesh"])["posed"]));
        True("skin: the prop posed by its own skeleton's animation (wave@prop_rig.fbx)", dq < 1e-3, "max difference " + dq);

        // textures
        var tx = Json.Obj(exp["texture"]);
        var sm = new SourceModel(m);
        var mats = sm.Materials(0);
        var t0 = mats[0].Tex;
        Check("texture: tex/skin.png found next to the FBX and decoded (2x2, top-left red)",
              (t0 == null ? "null" : t0.Width + "x" + t0.Height + " " + (t0.Argb[0] & 0xFFFFFF).ToString("X6")) + " " + mats[0].Missing, "2x2 FF0000 False");
        var mc = Json.List(tx["missing_color"]).Select(x => Convert.ToInt32(x, IC)).ToArray();
        Check("texture: a missing texture -> flat colour (the material's DiffuseColor), marked missing",
              (mats[1].Tex == null) + " " + mats[1].Missing + " " + Color.FromArgb(mats[1].Color).R + "," + Color.FromArgb(mats[1].Color).G + "," + Color.FromArgb(mats[1].Color).B,
              "True True " + mc[0] + "," + mc[1] + "," + mc[2]);
        Check("texture: FbxMaterial says which file is missing", skin.Materials[1].TexturePath == null && skin.Materials[1].TextureName == "tex/missing.png", true);
        string sk = Path.Combine(fx, "skinned");
        Check("texture lookup: relative, absolute elsewhere -> by name in tex/, nowhere -> null",
              Path.GetFileName(Path.GetDirectoryName(FbxGeometry.FindTexture(sk, "tex/skin.png", null) ?? "x/x")) + " " +
              Path.GetFileName(FbxGeometry.FindTexture(sk, "elsewhere/skin.png", "C:/nowhere/skin.png") ?? "null") + " " +
              (FbxGeometry.FindTexture(sk, "tex/missing.png", "C:/nowhere/missing.png") ?? "null"), "tex skin.png null");
        Check("texture: an unreadable file -> null (flat colour)", TextureFiles.Load(Path.Combine(sk, "anims", "wave.json")) == null, true);

        // the project: a skeleton-only clip finds its model, the companion skeleton drives the extra model
        var p = new Project();
        string f = Path.Combine(fx, "base", "testbase"), model, motion, script;
        BaseFighter.Guess(f, out model, out motion, out script);
        p.SetBase(f, model, motion, script);
        var src = p.AddSource(Path.Combine(sk, "anims", "wave.fbx"));
        Check("project: the skeleton-only clip's model picked from the parent folder (most bones in common)", Path.GetFileName(p.ModelPathFor(src) ?? "null"), "model.fbx");
        Check("project: the companion files of wave.fbx", Project.CompanionFiles(src.File).Select(Path.GetFileName), new[] { "wave@prop_rig.fbx" });
        string err = "";
        try { p.AddModel(Path.Combine(sk, "anims", "wave.fbx")); } catch (FbxException e) { err = e.Message; }
        True("project: a file with no meshes isn't an extra model", err.Contains("mesh"), err);
        p.AddModel(Path.Combine(sk, "prop_model.fbx"));
        var inst = p.Instances(src.Id, "Armature|Wave");
        Check("project: two models drawn: the source's, the prop by wave@prop_rig.fbx (visible 0-9 from wave.json)",
              inst.Select(i => Path.GetFileName(i.Model.Path) + (i.Visible == null ? "" : " " + string.Join(",", i.Visible.Select(r => r[0] + "-" + r[1])))),
              new[] { "model.fbx", "prop_model.fbx 0-9" });
        var s7 = p.SourceScene(src.Id, "Armature|Wave", 7);
        var s12 = p.SourceScene(src.Id, "Armature|Wave", 12);
        Check("project: frame 7 draws Skin, Knuckle and the prop; frame 12 hides the prop",
              string.Join(",", s7.Meshes.Select(x => x.Name)) + " | " + string.Join(",", s12.Meshes.Select(x => x.Name)) + " | " + string.Join(";", s12.Notes),
              "Skin,Knuckle,PropMesh | Skin,Knuckle | 1 extra model hidden on this frame (the clip's .json visible_frames)");
        Func<RScene, string> box = sc => { Vec3 a0, a1; sc.FitBounds(out a0, out a1); return a0 + " " + a1; };
        bool inside = true;
        foreach (var fr in new[] { 0, 5, 13, 19 })
            foreach (var x in p.SourceScene(src.Id, "Armature|Wave", fr).Meshes.Where(mm => mm.Name == "Skin"))
                for (int i = 0; i < x.Pos.Length; i += 3)
                    inside &= x.Pos[i] >= s7.Focus[0].X - 1e-4 && x.Pos[i] <= s7.Focus[1].X + 1e-4 && x.Pos[i + 1] >= s7.Focus[0].Y - 1e-4 &&
                              x.Pos[i + 1] <= s7.Focus[1].Y + 1e-4 && x.Pos[i + 2] >= s7.Focus[0].Z - 1e-4 && x.Pos[i + 2] <= s7.Focus[1].Z + 1e-4;
        Check("project: the camera's box is the clip's (the same every frame) and holds the source's model all through it",
              (box(s7) == box(s12)) + " " + inside, "True True");
        double d7 = MaxDiff(s7.Meshes[0].Pos.Select(x => (double)x).ToList(), Json.List(es["posed"]));
        True("project: the preview's Skin at frame 7 (Y up already: unchanged) as the generator's", d7 < 1e-3, "max difference " + d7);
        p.SetSourceModel(src.Id, Path.Combine(sk, "model.fbx"));
        var hl = p.SourceScene(src.Id, "Armature|Wave", 7, new[] { "hand" });
        var tint = hl.Meshes[0].Tint;
        Check("project: highlighting a bone tints its points by weight (hand: 0, 0.75, 0.75 on the arm)",
              tint == null ? "null" : string.Join(" ", new[] { 6, 7, 8 }.Select(i => Math.Round(tint[i], 2).ToString(IC))), "0 0.75 0.75");

        // saved and opened again
        string outDir = Path.Combine(fx, "out");
        Directory.CreateDirectory(outDir);
        p.Mapping.Name = "skinned";
        string path = Path.Combine(outDir, "skinned.mapping.json");
        p.Save(path);
        string text = File.ReadAllText(path);
        True("mapping: the source's model and the extra models written",
             text.Contains("\"model\": \"../skinned/model.fbx\"") && text.Contains("\"models\": [\"../skinned/prop_model.fbx\"]"), text);
        var q = Project.Open(path);
        Check("mapping: opened again: the model and the extra model, no problems",
              Path.GetFileName(q.ModelPathFor(q.Mapping.Sources[0])) + " " + string.Join(",", q.Mapping.Models.Select(Path.GetFileName)) + " " + q.Problems.Count,
              "model.fbx prop_model.fbx 0");
        string again = Path.Combine(outDir, "skinned_again.mapping.json");
        q.Mapping.BoneMapPath = Path.Combine(outDir, "skinned.bonemap.json");
        q.Save(again);
        Check("mapping: open + save gives the same text with models", File.ReadAllText(again), text);
        string broken = Path.Combine(outDir, "skinned_broken.mapping.json");
        File.WriteAllText(broken, text.Replace("prop_model.fbx", "gone_model.fbx"));
        var bq = Project.Open(broken);
        True("mapping: a missing extra model is a problem on open", bq.Problems.Any(x => x.Contains("gone_model.fbx")), string.Join("; ", bq.Problems));

        // the base fighter's model (model.nud / model.nut through Sm4shCommand's viewer) playing its motion
        var eb = Json.Obj(Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["base"])["model"]);
        var b = p.Base;
        var anim3 = Json.List(eb["animated"]);
        var slot = b.Slot("body", (string)anim3[0]);
        Check("base model: model.nud's meshes, the torso textured from model.nut",
              string.Join(",", b.Model.Nud.Meshes.Select(x => x.Name)) + " " + (b.Model.Nud.Meshes[0].Polys[0].Texture != null), string.Join(",", Json.List(eb["meshes"]).Cast<string>()) + " True");
        var b0 = b.Scene(slot, 0);
        var b1 = b.Scene(slot, slot.Frames.Value - 1);
        Func<RScene, string> tip = sc => { var a = sc.Meshes.First(x => x.Name == "Arm").Pos; return string.Format(IC, "{0:0.00} {1:0.00} {2:0.00}", a[6], a[7], a[8]); };
        Func<string, string> show3 = k => string.Join(" ", Json.List(eb[k]).Select(x => Convert.ToDouble(x, IC).ToString("0.00", IC)));
        Check("base model: skinned by the motion (the arm's tip at rest, then turned 90 degrees about the shoulder)",
              tip(b0) + " | " + tip(b1), show3("arm_tip_rest") + " | " + show3("arm_tip_end"));
        Check("base model: the scene's skeleton and the models", b1.Skeletons[0].Count + " " + b1.Meshes.Count, "34 2");

        // the mapped view: the source clip on the base skeleton through the bone map
        var rp = BuildProject(fx);
        var mapped = Retarget.Mapped(rp, "rig_a", "Armature|Attack", 10);
        Check("mapped: the base skeleton, the mapped bones counted", mapped.Skeletons.Count + " " + mapped.Skeletons[0].Count + " " + string.Join(";", mapped.Notes),
              "1 34 " + rp.BoneMap.Bones.Values.Where(x => x.Action == "map").Select(x => x.To).Distinct().Count() + " of 34 base bones mapped (the others dim)");
        var restMapped = Retarget.Mapped(rp, "rig_a", "Armature|Empty", 0);
        var baseRest = rp.Base.RestPositions();
        double worstRest = 0;
        for (int i = 0; i < baseRest.Length; i++)
            worstRest = Math.Max(worstRest, Math.Max(Math.Abs(restMapped.Skeletons[0].Pos[3 * i] - baseRest[i].X),
                                 Math.Max(Math.Abs(restMapped.Skeletons[0].Pos[3 * i + 1] - baseRest[i].Y), Math.Abs(restMapped.Skeletons[0].Pos[3 * i + 2] - baseRest[i].Z))));
        True("mapped: a clip at the source's rest pose gives the base's rest pose", worstRest < 1e-3, "worst " + worstRest);
        var m0 = Retarget.Mapped(rp, "rig_a", "Armature|Attack", 0);
        True("mapped: moves with the clip", m0.Skeletons[0].Pos.Zip(mapped.Skeletons[0].Pos, (x, y) => Math.Abs(x - y)).Max() > 0.05);

        // drawn
        var cam = new Camera();
        Vec3 lo, hi;
        s7.Bounds(out lo, out hi);
        cam.Fit(lo, hi, 200, 200);
        using (var bmp = Renderer.Draw(s7, cam, 200, 200, new Renderer.Options { Labels = false }))
        {
            int red = 0, blue = 0, fg = 0;
            int bg = new Renderer.Options().Background;
            for (int y = 0; y < bmp.Height; y++)
                for (int x = 0; x < bmp.Width; x++)
                {
                    var c = bmp.GetPixel(x, y);
                    if (c.ToArgb() != bg) fg++;
                    if (c.R > 150 && c.G < 60 && c.B < 60) red++;
                    if (c.B > 120 && c.B > c.R + 60 && c.G > 50 && c.G < c.B) blue++;
                }
            True("render: the textured mesh (red texels) and the missing texture's flat blue drawn", red > 100 && blue > 50 && fg > 2000,
                 string.Format("red {0}, blue {1}, drawn {2}", red, blue, fg));
        }
        var sw = System.Diagnostics.Stopwatch.StartNew();
        for (int i = 0; i < 5; i++) using (Renderer.Draw(p.SourceScene(src.Id, "Armature|Wave", i), cam, 400, 400, new Renderer.Options())) { }
        Console.WriteLine("     (pose + draw 400x400: {0:0} ms a frame)", sw.Elapsed.TotalMilliseconds / 5);
    }

    // ------------------------------------------------------------ the folder dialogs
    static void FolderPickerChecks(string fx, bool dialogs)
    {
        string deep = Path.Combine(fx, "skinned", "no", "such", "folder");
        if (dialogs) { PickChecks(fx, deep); return; }      // (Mono's FolderBrowserDialog needs a display: under Xvfb)
        Check("folder picker: the Explorer dialog on Windows Vista or later under .NET; the tree elsewhere",
              new[] { FolderPicker.Method(PlatformID.Win32NT, new Version(10, 0), false), FolderPicker.Method(PlatformID.Win32NT, new Version(6, 1), false),
                      FolderPicker.Method(PlatformID.Win32NT, new Version(5, 1), false), FolderPicker.Method(PlatformID.Win32NT, new Version(10, 0), true),
                      FolderPicker.Method(PlatformID.Unix, new Version(6, 0), false), FolderPicker.Method(PlatformID.MacOSX, new Version(10, 0), false) },
              new[] { "explorer", "explorer", "tree", "tree", "tree", "tree" });
        Check("folder picker: this run (Mono) uses the tree", FolderPicker.Method(), "tree");
        Check("folder picker: starts in the nearest folder that exists; none given -> null",
              Path.GetFileName(FolderPicker.StartFolder(deep)) + " " + (FolderPicker.StartFolder("") ?? "null"), "skinned null");
    }

    static void PickChecks(string fx, string deep)
    {
        var saved = FolderPicker.ShowFallback;
        var savedCreate = FolderPicker.CreateDialog;
        try
        {
            string seenTitle = null, seenStart = null;
            FolderPicker.ShowFallback = (d, o) => { seenTitle = d.Description; seenStart = d.SelectedPath; d.SelectedPath = Path.Combine(fx, "clips"); return DialogResult.OK; };
            string got = FolderPicker.Pick(null, "Pick one", deep);
            Check("folder picker: on Mono the tree dialog, with the title and the start folder; its folder returned",
                  FolderPicker.LastMethod + " | " + FolderPicker.LastFallbackReason + " | " + seenTitle + " | " + Path.GetFileName(seenStart) + " | " + Path.GetFileName(got),
                  "tree | Mono | Pick one | skinned | clips");
            FolderPicker.ForcedMethod = FolderPicker.Explorer;
            FolderPicker.CreateDialog = () => { throw new System.Runtime.InteropServices.COMException("Class not registered", unchecked((int)0x80040154)); };
            got = FolderPicker.Pick(null, "Pick one", null);
            Check("folder picker: the Explorer dialog failing (COM) falls back to the tree",
                  FolderPicker.LastMethod + " | " + FolderPicker.LastFallbackReason + " | " + Path.GetFileName(got), "tree | COMException: Class not registered | clips");
            FolderPicker.CreateDialog = savedCreate;
            got = FolderPicker.Pick(null, "Pick one", null);
            True("folder picker: the real COM dialog can't be made on Mono: falls back (" + FolderPicker.LastFallbackReason + ")",
                 FolderPicker.LastMethod == "tree" && FolderPicker.LastFallbackReason.Length > 0 && got != null);
            FolderPicker.ShowFallback = (d, o) => DialogResult.Cancel;
            Check("folder picker: cancelled -> null", FolderPicker.Pick(null, "Pick one", null) ?? "null", "null");
        }
        finally { FolderPicker.ShowFallback = saved; FolderPicker.CreateDialog = savedCreate; FolderPicker.ForcedMethod = null; }
    }

    // ------------------------------------------------------------ the GUI (Xvfb)
    static void GuiChecks(string fx, string pics)
    {
        Directory.CreateDirectory(pics);
        var form = new MainForm();
        form.Show();
        Pump();
        string fighter = Path.Combine(fx, "base", "testbase");
        form.ProjectPage.FillFromFighter(fighter);
        Check("gui: the fighter folder fills the model / motion / scripts boxes",
              Path.GetFileName(form.ProjectPage.ModelBox.Text) + " " + Path.GetFileName(form.ProjectPage.MotionBox.Text) + " " + Path.GetFileName(form.ProjectPage.ScriptBox.Text),
              "model.vbn motion body");
        True("gui: the base fighter loads", form.ProjectPage.LoadBase());
        form.ProjectPage.AddPaths(new[] { Path.Combine(fx, "rig_a.fbx"), Path.Combine(fx, "clips", "walk.fbx"), Path.Combine(fx, "clips", "taunt.fbx") });
        form.ProjectPage.NameBox.Text = "testport";
        Check("gui: three sources listed", form.ProjectPage.Sources.Items.Count, 3);
        Pump();
        Save(form, Path.Combine(pics, "1_project.png"));

        form.Tabs.SelectedIndex = 1;
        Pump();
        var sk = form.SkeletonPage;
        Check("gui: every source bone listed and suggested", sk.Bones.Items.Count + " " + form.Project.BoneMap.Bones.Count, "37 37");
        var it = sk.Bones.Items.Cast<ListViewItem>().First(i => (string)i.Tag == "upperarm_l");
        it.Selected = true;
        Pump();
        Check("gui: a bone's row (action, base bone, by)", it.SubItems[1].Text + " " + it.SubItems[2].Text + " " + it.SubItems[3].Text, "map LShoulderJ name");
        Check("gui: the selected bone and its target highlighted in the preview", sk.Preview.Flat.LeftSkel.Highlight.Count + " " + sk.Preview.Flat.RightSkel.Highlight.Count, "1 1");
        var spine2 = sk.Bones.Items.Cast<ListViewItem>().First(i => (string)i.Tag == "spine_02");
        Check("gui: an extra bone's row is blue, a dropped one grey", spine2.BackColor.ToArgb() + " " +
              sk.Bones.Items.Cast<ListViewItem>().First(i => (string)i.Tag == "ik_foot_l").BackColor.ToArgb(),
              SkeletonPage.ExtraColor.ToArgb() + " " + SkeletonPage.DropColor.ToArgb());
        sk.SetBone("spine_02", "drop", null);
        Check("gui: the user's choice", form.Project.BoneMap.Bones["spine_02"].Action + " " + form.Project.BoneMap.Bones["spine_02"].By, "drop user");
        Save(form, Path.Combine(pics, "2_skeleton.png"));

        form.Tabs.SelectedIndex = 2;
        Pump();
        var mv = form.MovesetPage;
        int nodes = mv.Slots.Nodes.Cast<TreeNode>().Sum(g => g.Nodes.Count);
        Check("gui: every slot in the list, in groups", nodes + " " + mv.Slots.Nodes.Count, "25 9");
        True("gui: slots named as Sm4shCommand names their scripts, undecided ones highlighted",
             mv.Slots.Nodes.Cast<TreeNode>().SelectMany(g => g.Nodes.Cast<TreeNode>()).All(n => n.BackColor == MovesetPage.UndecidedBack) &&
             mv.Slots.Nodes[0].Nodes[0].Text.StartsWith("Attack11 (jab 1)  [20f]"), mv.Slots.Nodes[0].Nodes[0].Text);
        True("gui: select C00Attack11", mv.SelectSlot("body", "C00Attack11"));
        var choice = mv.ClipPicker.Items.Cast<ClipChoice>().First(c => c.Clip.Name == "Armature|Attack");
        mv.ClipPicker.SelectedItem = choice;
        mv.AddPiece();
        mv.FirstBox.Value = 2;
        mv.LastBox.Value = 25;
        mv.Timeline.Current = 12;
        mv.UpdatePreview();
        mv.Notes.Text = "Two hits: the stand's fist, then his.";
        Pump();
        var en = form.Project.Mapping.Slot("body", "C00Attack11");
        Check("gui: the slot's piece trimmed on the timeline", en.Use + " " + en.Pieces[0].First + "-" + en.Pieces[0].Last + " " + mv.Timeline.First + "-" + mv.Timeline.Last, "source 2-25 2-25");
        Check("gui: the result line", mv.Result.Text, "Result: 24 frames (24 from the clips); the base motion has 20");
        Check("gui: the node now green, with its clip", mv.Slots.SelectedNode.ForeColor.Name + " | " + mv.Slots.SelectedNode.Text,
              "DarkGreen | Attack11 (jab 1)  [20f]  - Armature|Attack 2-25");
        Check("gui: the group's count follows", mv.Slots.Nodes[0].Text, "Ground attacks  (1 / 2 decided)");
        Check("gui: the preview shows the clip's frame and the base", mv.Preview.Flat.LeftSkel.Pos.Length + " " + mv.Preview.Flat.RightSkel.Pos.Length + " " + mv.Preview.Flat.LeftSkel.Title,
              "37 34 rig_a: Armature|Attack, frame 12");
        Save(form, Path.Combine(pics, "3_moveset.png"));
        mv.SelectSlot("body", "C03AttackS4S");
        mv.ClipPicker.SelectedItem = mv.ClipPicker.Items.Cast<ClipChoice>().First(c => c.Clip.Name == "Armature|Taunt");
        mv.AddPiece();
        mv.LengthMode.SelectedIndex = 2;
        mv.LengthFrames.Value = 45;
        mv.HoldBox.Value = 4;
        mv.YawBox.Value = -30;
        mv.HeightOn.Checked = true;
        mv.HeightBox.Value = 6.5m;
        mv.Preview.Preset(Camera.SideYaw);
        mv.Timeline.Current = 9;
        mv.UpdatePreview();
        var s4 = form.Project.Mapping.Slot("body", "C03AttackS4S");
        Check("gui: length / hold / yaw / height edited", string.Format(IC, "{0} {1} {2} {3} {4}", s4.Length, s4.LengthFrames, s4.Hold, s4.Yaw, s4.Height), "frames 45 4 -30 6.5");
        Pump();
        Save(form, Path.Combine(pics, "4_moveset_smash.png"));
        mv.UndecidedOnly.Checked = true;
        Pump();
        Check("gui: 'undecided only' hides the decided slots", mv.Slots.Nodes.Cast<TreeNode>().Sum(g => g.Nodes.Count), 23);
        mv.UndecidedOnly.Checked = false;
        var slot = form.Project.AddNewSlot("body", "D00SpecialNHold");
        mv.Rebuild();
        True("gui: a new slot listed and selectable", mv.SelectSlot(slot.Folder, slot.Key));
        Check("gui: a new slot can't keep a base animation", mv.UseBase.Enabled, false);
        string path = Path.Combine(fx, "out", "gui.mapping.json");
        True("gui: File > Save", form.SaveTo(path));
        var r = new Moveset_check(path);
        Check("gui: the saved file has the slots edited", r.Summary, "C00Attack11:source C03AttackS4S:source D00SpecialNHold:null");
        form.Project.Dirty = false;
        form.OpenMapping(Path.Combine(fx, "out", "testport.mapping.json"));
        Pump();
        Check("gui: File > Open (the file the headless part wrote): name, sources, bones, the slot list",
              form.ProjectPage.NameBox.Text + " " + form.ProjectPage.Sources.Items.Count + " " + form.SkeletonPage.Bones.Items.Count + " " +
              form.MovesetPage.Slots.Nodes.Cast<TreeNode>().Sum(g => g.Nodes.Count), "testport 4 37 26");
        True("gui: ... the reopened slot as saved", form.MovesetPage.SelectSlot("body", "C03AttackS4S") && form.MovesetPage.LengthFrames.Value == 45 &&
             form.MovesetPage.HoldBox.Value == 3 && form.MovesetPage.Notes.Text.StartsWith("Charges"));
        form.Project.Dirty = false;
        form.Close();
    }



    /// <summary>shot OUTDIR FIGHTER SOURCE.fbx [extra=..] [slot=folder/key] [frames=..] [mode=..]: the Mapper's window
    /// with a fighter and a clip of one's own, the 3D preview's pictures (and the time a frame takes) to look at.</summary>
    static int Shot(string[] a)
    {
        string outDir = a[0], fighter = a[1], source = a[2];
        Func<string, string, string> opt = (k, d) => a.Where(x => x.StartsWith(k + "=")).Select(x => x.Substring(k.Length + 1)).FirstOrDefault() ?? d;
        Directory.CreateDirectory(outDir);
        var form = new MainForm();
        form.Show();
        Pump();
        form.ProjectPage.FillFromFighter(fighter);
        if (!form.ProjectPage.LoadBase()) { Console.WriteLine("can't load " + fighter); return 1; }
        form.ProjectPage.AddPaths(new[] { source });
        var extra = opt("extra", "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
        if (extra.Length > 0) form.ProjectPage.AddModels(extra);
        form.Project.SuggestBones();
        form.RefreshAll();
        Save(form, Path.Combine(outDir, "project.png"));
        form.Tabs.SelectedIndex = 1;
        Pump();
        Save(form, Path.Combine(outDir, "skeleton.png"));
        form.Tabs.SelectedIndex = 2;
        Pump();
        var mv = form.MovesetPage;
        var slot = opt("slot", "body/C01AttackS3S").Split('/');
        if (!mv.SelectSlot(slot[0], slot[1])) { Console.WriteLine("no slot " + string.Join("/", slot)); return 1; }
        mv.ClipPicker.SelectedIndex = 0;
        mv.AddPiece();
        mv.Preview.Mode = opt("mode", PreviewPanel.ShowBoth);
        foreach (var f in opt("frames", "0").Split(',').Select(x => int.Parse(x, IC)))
        {
            mv.Timeline.Current = f;
            mv.UpdatePreview();
            Pump();
            var sw = System.Diagnostics.Stopwatch.StartNew();
            form.MovesetPage.UpdatePreview();
            foreach (var v in mv.Preview.Views.Where(v => v.Visible && v.Parent != null)) v.Render().Dispose();
            Console.WriteLine("frame {0}: posed and drawn in {1} ms (views {2})", f, sw.ElapsedMilliseconds,
                              string.Join(", ", mv.Preview.Views.Where(v => v.Visible && v.Parent != null).Select(v => v.Width + "x" + v.Height)));
            foreach (var v in mv.Preview.Views.Where(v => v.Visible && v.Parent != null))
            {
                Vec3 lo, hi;
                v.Scene.Bounds(out lo, out hi);
                Console.WriteLine("  {0}: bounds {1} - {2}, camera zoom {3:0.00} target {4}", v.Scene.Title, lo, hi, v.Cam.Zoom, v.Cam.Target);
            }
            Save(form, Path.Combine(outDir, "moveset_f" + f + ".png"));
            SaveView(mv.Preview, Path.Combine(outDir, "preview_f" + f + ".png"));
        }
        mv.Preview.Preset(Camera.SideYaw);
        mv.UpdatePreview();
        SaveView(mv.Preview, Path.Combine(outDir, "preview_side.png"));
        form.Project.Dirty = false;
        form.Close();
        return 0;
    }

    // ------------------------------------------------------------ the GUI's 3D preview (Xvfb)
    static void SaveView(Control c, string path)
    {
        c.FindForm().Refresh();
        for (int i = 0; i < 20; i++) { Application.DoEvents(); System.Threading.Thread.Sleep(15); }
        var r = c.RectangleToScreen(c.ClientRectangle);
        using (var bmp = new Bitmap(r.Width, r.Height))
        {
            using (var gr = Graphics.FromImage(bmp)) gr.CopyFromScreen(r.Location, Point.Empty, r.Size);
            bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
        }
        Console.WriteLine("     (picture: " + path + ")");
    }

    static int Drawn(ModelView v)
    {
        int bg = v.Options.Background, n = 0;
        using (var b = v.Render())
            for (int y = 0; y < b.Height; y += 2)
                for (int x = 0; x < b.Width; x += 2)
                    if (b.GetPixel(x, y).ToArgb() != bg) n++;
        return n;
    }

    static void Gui3DChecks(string fx, string pics)
    {
        True("gui 3D: the software renderer works here (no OpenGL)", PreviewPanel.Renderer3DWorks());
        var form = new MainForm();
        form.Show();
        Pump();
        var pp = form.ProjectPage;
        var savedShow = FolderPicker.ShowFallback;
        try
        {
            // the folder buttons go through FolderPicker: on Mono its FolderBrowserDialog fallback (answered here)
            string seen = null;
            FolderPicker.ShowFallback = (d, o) => { seen = d.Description; d.SelectedPath = Path.Combine(fx, "base", "testbase"); return DialogResult.OK; };
            pp.BrowseFolder(pp.FighterBox, true);
            Check("gui folder picker: the fighter folder's Browse (the fallback dialog on Mono, titled) fills the boxes",
                  FolderPicker.LastMethod + " | " + seen + " | " + Path.GetFileName(pp.ModelBox.Text), "tree | The base fighter's folder (fighter/NAME) | model.vbn");
            True("gui 3D: the base fighter loads", pp.LoadBase());
            FolderPicker.ShowFallback = (d, o) => { d.SelectedPath = Path.Combine(fx, "skinned", "anims"); return DialogResult.OK; };
            pp.AddFolder();
            Check("gui folder picker: Add folder... adds the clip (not its companion wave@prop_rig.fbx)",
                  string.Join(",", form.Project.Mapping.Sources.Select(x => Path.GetFileName(x.File))), "wave.fbx");
        }
        finally { FolderPicker.ShowFallback = savedShow; }
        Check("gui 3D: the source's model column (picked automatically)", pp.Sources.Items[0].SubItems.Cast<ListViewItem.ListViewSubItem>().Any(x => x.Text == "model.fbx"), true);
        pp.AddModels(new[] { Path.Combine(fx, "skinned", "prop_model.fbx") });
        Check("gui 3D: the extra model listed", pp.ExtraModels.Items.Count, 1);
        form.Project.SuggestBones();
        Save(form, Path.Combine(pics, "5_project_models.png"));

        // the skeleton map: the models at rest, the selected bone highlighted
        form.Tabs.SelectedIndex = 1;
        Pump();
        var sk = form.SkeletonPage;
        var arm = sk.Bones.Items.Cast<ListViewItem>().First(i => (string)i.Tag == "arm");
        arm.Selected = true;
        Pump();
        var sv = sk.Preview.SourceView.Scene;
        True("gui 3D: skeleton map: the source model at rest, the selected bone's points tinted",
             sv.Meshes.Count >= 2 && sv.Meshes[0].Tint != null && sv.Meshes[0].Tint.Max() > 0.5 && sv.Skeletons[0].Highlight.Count == 1,
             sv.Meshes.Count + " meshes");
        True("gui 3D: skeleton map: the base model drawn", sk.Preview.BaseView.Scene.Meshes.Count == 2 && Drawn(sk.Preview.BaseView) > 200);
        Save(form, Path.Combine(pics, "6_skeleton_3d.png"));

        // the moveset: the clip on the model, the base playing its motion, the mapped skeleton
        form.Tabs.SelectedIndex = 2;
        Pump();
        var mv = form.MovesetPage;
        True("gui 3D: select C01AttackS3S", mv.SelectSlot("body", "C01AttackS3S"));
        mv.ClipPicker.SelectedItem = mv.ClipPicker.Items.Cast<ClipChoice>().First(c => c.Clip.Name == "Armature|Wave");
        mv.AddPiece();
        mv.Preview.Mode = PreviewPanel.ShowAll;
        mv.Timeline.Current = 7;
        mv.UpdatePreview();
        Pump();
        var src = mv.Preview.SourceView.Scene;
        Check("gui 3D: the source view: the model and the prop posed at frame 7", string.Join(",", src.Meshes.Select(x => x.Name)), "Skin,Knuckle,PropMesh");
        Check("gui 3D: the three views shown", mv.Preview.Views.Count(v => v.Visible && v.Parent != null) + " " + mv.Preview.MappedView.Scene.Skeletons.Count, "3 1");
        int ds = Drawn(mv.Preview.SourceView), db = Drawn(mv.Preview.BaseView);
        True("gui 3D: the source and base views draw their models", ds > 300 && db > 100, ds + " / " + db);
        Check("gui 3D: plays at the clip's rate (30 fps)", mv.Preview.Interval, 33);
        Save(form, Path.Combine(pics, "7_moveset_3d.png"));
        SaveView(mv.Preview, Path.Combine(pics, "7_moveset_3d_preview.png"));
        var before = mv.Preview.SourceView.Cam.Yaw;
        mv.Preview.Preset(Camera.SideYaw);
        Check("gui 3D: the side preset turns every view", mv.Preview.Views.Select(v => v.Cam.Yaw).Distinct(), new[] { -90.0 });
        mv.Preview.Bones.Checked = true;
        Pump();
        SaveView(mv.Preview, Path.Combine(pics, "8_moveset_3d_side.png"));
        mv.Preview.Preset(Camera.FrontYaw);
        mv.Preview.Bones.Checked = false;

        // orbit / zoom / reset
        var cam = mv.Preview.SourceView.Cam;
        double z0 = cam.Zoom;
        mv.Preview.SourceView.SetAngles(35, 20, false);
        mv.Preview.SourceView.Zoom(2);
        True("gui 3D: orbit and zoom", cam.Yaw == 35 && cam.Pitch == 20 && Math.Abs(cam.Zoom - 2 * z0) < 1e-9);
        mv.Preview.ResetButton.PerformClick();
        Check("gui 3D: Reset: front, fitted again", cam.Yaw + " " + cam.Pitch + " " + Math.Round(cam.Zoom / z0, 6).ToString(IC), "0 0 1");

        // play / loop the trimmed range
        mv.FirstBox.Value = 4;
        mv.LastBox.Value = 8;
        mv.Timeline.Current = 7;
        var seenFrames = new List<int>();
        for (int i = 0; i < 6; i++) { mv.Advance(); seenFrames.Add(mv.Timeline.Current); }
        Check("gui 3D: Play loops the trimmed range", seenFrames, new[] { 8, 4, 5, 6, 7, 8 });
        mv.Preview.LoopBox.Checked = false;
        mv.Preview.Playing = true;
        mv.Advance();
        Check("gui 3D: without loop, play stops at the range's end", mv.Timeline.Current + " " + mv.Preview.Playing, "8 False");
        mv.Preview.LoopBox.Checked = true;
        mv.Preview.Playing = true;
        for (int i = 0; i < 30; i++) { Application.DoEvents(); System.Threading.Thread.Sleep(10); }
        mv.Preview.Playing = false;
        True("gui 3D: the play timer moves the timeline", mv.Timeline.Current >= 4 && mv.Timeline.Current <= 8);
        mv.Timeline.Current = 7;
        mv.UpdatePreview();
        var sw = System.Diagnostics.Stopwatch.StartNew();
        mv.Preview.SourceView.Render().Dispose();
        Console.WriteLine("     (the source view drawn in {0} ms)", sw.ElapsedMilliseconds);

        // the 2D view stays available, and is the fallback
        mv.Preview.Mode = PreviewPanel.Show2D;
        Pump();
        True("gui 3D: '2D skeletons' shows the old view", mv.Preview.Flat.Visible && !mv.Preview.SourceView.Visible);
        Save(form, Path.Combine(pics, "9_moveset_2d.png"));
        mv.Preview.Mode = PreviewPanel.ShowBoth;
        mv.Preview.Fallback("test: the 3D view isn't available");
        Pump();
        Check("gui 3D: the fallback: a message and the 2D view", mv.Preview.Message.Text + " | " + mv.Preview.Mode + " " + mv.Preview.Flat.Visible,
              "test: the 3D view isn't available | 2D skeletons True");
        form.Project.Dirty = false;
        form.Close();
    }

    class Moveset_check
    {
        public string Summary;
        public Moveset_check(string path)
        {
            var m = MappingFile.Load(path);
            Summary = string.Join(" ", m.Slots["body"].Select(kv => kv.Key + ":" + (kv.Value.Use ?? "null")));
        }
    }

    static void Pump()
    {
        for (int i = 0; i < 10; i++) { Application.DoEvents(); System.Threading.Thread.Sleep(15); }
    }

    static void Save(Form f, string path)
    {
        f.Refresh();
        for (int i = 0; i < 30; i++) { Application.DoEvents(); System.Threading.Thread.Sleep(20); }
        var r = f.RectangleToScreen(f.ClientRectangle);      // (no window manager under Xvfb: the client area is the window)
        using (var bmp = new Bitmap(r.Width, r.Height))
        {
            using (var gr = Graphics.FromImage(bmp)) gr.CopyFromScreen(r.Location, Point.Empty, r.Size);
            bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
        }
        Console.WriteLine("     (picture: " + path + ")");
    }


    // ------------------------------------------------------------ skin / render (real files, local only)
    /// <summary>The C# skin of every mesh of MODEL posed by ANIM at FRAME (no ANIM: the rest), the file's axes, as
    /// JSON {mesh: [x, y, z, ...]} (tools/moveset_mapper_test.py compares it with tools/fbx_preview.py's).</summary>
    static string SkinDump(string model, string anim, double frame)
    {
        var m = FbxScene.Load(model);
        var a = anim == null ? null : FbxScene.Load(anim);
        var w = a == null ? m.ModelWorlds(null, 0) : m.ModelWorldsFrom(a, a.Clips.FirstOrDefault(), frame);
        var o = new JObj();
        foreach (var md in m.MeshData) o.Add(md.Name, md.Skin(w).Select(x => (object)Math.Round(x, 5)).ToList());
        return Json.Write(o);
    }

    /// <summary>render OUT.png MODEL.fbx [ANIM.fbx] [frames=0,6] [yaw=0,-90] [size=360] [extra=A.fbx,B.fbx]: a contact sheet
    /// (one tile a frame and yaw, the camera fitted over all the frames of a yaw) through the Mapper's own preview code
    /// (Project.SourceScene: the model posed by the clip, extra models by ANIM@SKELETON files, Core.Renderer).</summary>
    static int RenderSheet(string[] a)
    {
        string outp = a[0], model = a[1];
        string anim = a.Length > 2 && !a[2].Contains("=") ? a[2] : null;
        Func<string, string, string> opt = (k, d) => a.Where(x => x.StartsWith(k + "=")).Select(x => x.Substring(k.Length + 1)).FirstOrDefault() ?? d;
        var p = new Project();
        var src = p.AddSource(anim ?? model);
        if (anim != null) p.SetSourceModel(src.Id, model);
        foreach (var x in opt("extra", "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries)) p.AddModel(x);
        var sc = p.Scenes[src.Id];
        var clip = sc.Clips.FirstOrDefault();
        var frames = anim == null ? new List<double> { 0 } : opt("frames", "0").Split(',').Select(x => double.Parse(x, IC)).ToList();
        var yaws = opt("yaw", "0,-90").Split(',').Select(x => double.Parse(x, IC)).ToList();
        int size = int.Parse(opt("size", "360"), IC);
        bool bones = opt("bones", "0") == "1";
        var tiles = new List<Bitmap>();
        var sw = System.Diagnostics.Stopwatch.StartNew();
        int renders = 0;
        foreach (var yaw in yaws)
        {
            var scenes = frames.Select(f => p.SourceScene(src.Id, clip == null ? null : clip.Name, f)).ToList();
            Vec3 lo = new Vec3(1e30, 1e30, 1e30), hi = new Vec3(-1e30, -1e30, -1e30);
            foreach (var s in scenes)
            {
                Vec3 mn, mx;
                if (!s.Bounds(out mn, out mx)) continue;
                lo = new Vec3(Math.Min(lo.X, mn.X), Math.Min(lo.Y, mn.Y), Math.Min(lo.Z, mn.Z));
                hi = new Vec3(Math.Max(hi.X, mx.X), Math.Max(hi.Y, mx.Y), Math.Max(hi.Z, mx.Z));
            }
            var cam = new Camera { Yaw = yaw };
            cam.Fit(lo, hi, size, size);
            for (int k = 0; k < frames.Count; k++)
            {
                scenes[k].Title = string.Format(IC, "{0} f{1} yaw {2}", clip == null ? "rest" : clip.Name, frames[k], yaw);
                tiles.Add(Renderer.Draw(scenes[k], cam, size, size, new Renderer.Options { Skeleton = bones }));
                renders++;
            }
        }
        double ms = sw.Elapsed.TotalMilliseconds;
        int cols = frames.Count, rows = yaws.Count;
        using (var sheet = new Bitmap(cols * size, rows * size))
        {
            using (var g = Graphics.FromImage(sheet))
                for (int k = 0; k < tiles.Count; k++) g.DrawImageUnscaled(tiles[k], (k % cols) * size, (k / cols) * size);
            sheet.Save(outp, System.Drawing.Imaging.ImageFormat.Png);
        }
        var inst = p.Instances(src.Id, clip == null ? null : clip.Name);
        Console.WriteLine("{0}: {1} tiles ({2:0} ms each, posing included); models: {3}", outp, renders, ms / Math.Max(1, renders),
                          string.Join("; ", inst.Select(i => i.Why + (i.Visible != null ? " visible " + string.Join(",", i.Visible.Select(r => r[0] + "-" + r[1])) : ""))));
        return 0;
    }

    // ------------------------------------------------------------ dump (for the Python cross-check)
    static string Dump(string file)
    {
        var sc = FbxScene.Load(file);
        var o = new JObj();
        o.Add("version", sc.Version);
        o.Add("kind", sc.Kind);
        o.Add("fps", sc.Fps);
        o.Add("signature", sc.Signature);
        o.Add("bones", sc.Bones.Select(b => { var j = new JObj(); j.Add("name", b.Name); j.Add("parent", b.BoneParent < 0 ? null : sc.Bones[b.BoneParent].Name); return (object)j; }).ToList());
        o.Add("meshes", sc.Meshes.Cast<object>().ToList());
        var clips = new List<object>();
        foreach (var c in sc.Clips)
        {
            var j = new JObj();
            j.Add("name", c.Name); j.Add("frames", c.Frames); j.Add("fps", c.Fps); j.Add("start", c.Start); j.Add("curves", c.CurveCount);
            j.Add("kinds", c.KeyKinds.Cast<object>().ToList());
            var frames = Enumerable.Range(0, c.Frames).Where(f => f % 3 == 0 || f == c.Frames - 1).ToList();
            var locals = new JObj();
            foreach (var m in sc.Models)
                locals.Add(m.Name, frames.Select(f => (object)sc.Local(m, c, f).M.Select(x => (object)Math.Round(x, 7)).ToList()).ToList());
            j.Add("frames_sampled", frames.Cast<object>().ToList());
            j.Add("locals", locals);
            clips.Add(j);
        }
        o.Add("clips", clips);
        var rest = new JObj();
        var rw = sc.ModelWorlds(null, 0);
        foreach (var m in sc.Models) rest.Add(m.Name, rw[m.Index].M.Select(x => (object)Math.Round(x, 7)).ToList());
        o.Add("rest_world", rest);
        return Json.Write(o);
    }
}
