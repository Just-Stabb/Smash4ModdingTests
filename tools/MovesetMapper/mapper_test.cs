// Moveset Mapper headless tests (Mono; the GUI part under Xvfb). Built next to MovesetMapper.exe:
//   csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll -r:<mono 4.5>/{mscorlib,System,System.Core,
//       System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs
//   python3 tools/moveset_mapper_fixtures.py FX
//   mono MapperTest.exe FX [gui=PICTURES]        the checks (FX/out/: the mapping it writes, for tools/moveset_mapper_test.py)
//   mono MapperTest.exe dump FILE.fbx            the reader's view of a file as JSON (tools/moveset_mapper_test.py cross-checks it)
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
        if (args.Length < 1) { Console.WriteLine("usage: MapperTest.exe FIXTURES [gui=PICTURES] | dump FILE.fbx"); return 2; }
        string fx = Path.GetFullPath(args[0]);
        string gui = args.Skip(1).Where(a => a.StartsWith("gui=")).Select(a => a.Substring(4)).FirstOrDefault();
        Project.ModAnimNamesPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ModAnimNames.txt");
        FbxChecks(fx);
        Malformed(fx);
        JsonChecks();
        BaseChecks(fx);
        BoneChecks(fx);
        MappingChecks(fx);
        if (gui != null) GuiChecks(fx, gui);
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
        Check("gui: the selected bone and its target highlighted in the preview", sk.Preview.LeftSkel.Highlight.Count + " " + sk.Preview.RightSkel.Highlight.Count, "1 1");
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
        Check("gui: the preview shows the clip's frame and the base", mv.Preview.LeftSkel.Pos.Length + " " + mv.Preview.RightSkel.Pos.Length + " " + mv.Preview.LeftSkel.Title,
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
        mv.SideView.Checked = true;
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
