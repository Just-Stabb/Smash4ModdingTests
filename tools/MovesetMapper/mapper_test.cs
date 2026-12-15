// Moveset Mapper headless tests (Mono; the GUI part under Xvfb). Built next to MovesetMapper.exe:
//   csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll -r:<mono 4.5>/{mscorlib,System,System.Core,
//       System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs
//   python3 tools/moveset_mapper_fixtures.py FX
//   mono MapperTest.exe FX [gui=PICTURES]        the checks (FX/out/: the mapping it writes, for tools/moveset_mapper_test.py)
//   mono MapperTest.exe dump FILE.fbx            the reader's view of a file as JSON (tools/moveset_mapper_test.py cross-checks it)
//   mono MapperTest.exe skin MODEL.fbx [ANIM.fbx FRAME]   every mesh's skinned points as JSON (cross-checked with tools/fbx_preview.py)
//   mono MapperTest.exe hitboxes ANIM.fbx FRAME...   the live hitboxes of every rate set in ANIM.json at those frames as JSON
//                                                (cross-checked with tools/fbx_preview.py's hitbox_world)
//   mono MapperTest.exe render OUT.png MODEL.fbx [ANIM.fbx] [frames=0,6] [yaw=0,-90] [size=360] [extra=A.fbx,B.fbx] [bones=1]
//                                                a contact sheet through the preview's own code (real files: look at it)
//   mono MapperTest.exe shot OUTDIR FIGHTER SOURCE.fbx [extra=A.fbx,B.fbx] [slot=body/C01AttackS3S] [frames=0,10] [mode=source | base] [base=same | N]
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
        if (args.Length >= 3 && args[0] == "hitboxes") { Console.Write(HitboxDump(args[1], args.Skip(2).Select(x => double.Parse(x, IC)))); return 0; }
        if (args.Length >= 4 && args[0] == "shot") return Shot(args.Skip(1).ToArray());
        if (args.Length >= 2 && args[0] == "automap") return AutoMapRun(args.Skip(1).ToArray());
        if (args.Length >= 4 && args[0] == "friendlyshots") return FriendlyShots(args.Skip(1).ToArray());
        if (args.Length == 2 && args[0] == "friendly") { foreach (var n in args[1].Split(',')) Console.WriteLine(n + "\t" + SlotGroups.Friendly(n)); return 0; }
        if (args.Length < 1) { Console.WriteLine("usage: MapperTest.exe FIXTURES [gui=PICTURES] | dump FILE.fbx | skin MODEL [ANIM FRAME] | render OUT.png MODEL [ANIM] [options]"); return 2; }
        string fx = Path.GetFullPath(args[0]);
        string gui = args.Skip(1).Where(a => a.StartsWith("gui=")).Select(a => a.Substring(4)).FirstOrDefault();
        Project.ModAnimNamesPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ModAnimNames.txt");
        if (args.Contains("only=parts") && gui != null)
        {
            PartChecks(fx);
            FormsChecks(fx);
            PartGuiChecks(fx, gui);
            FormsGuiChecks(fx, gui);
            Console.WriteLine(string.Format("{0} passed, {1} failed", passes, fails));
            return fails == 0 ? 0 : 1;
        }
        if (args.Contains("only=friendly") && gui != null)
        {
            // (just the friendly pages' checks: quicker while working on them)
            FriendlyGuiChecks(fx, gui);
            PartGuiChecks(fx, gui);
            Console.WriteLine(string.Format("{0} passed, {1} failed", passes, fails));
            return fails == 0 ? 0 : 1;
        }
        FbxChecks(fx);
        Malformed(fx);
        JsonChecks();
        BaseChecks(fx);
        BoneChecks(fx);
        MappingChecks(fx);
        RateChecks(fx);
        AutoMapChecks(fx);
        PartChecks(fx);
        FormsChecks(fx);
        HistoryChecks(fx);
        PlayClockChecks();
        PreviewChecks(fx);
        FolderPickerChecks(fx, false);
        if (gui != null) { FolderPickerChecks(fx, true); GuiChecks(fx, gui); Gui3DChecks(fx, gui); FriendlyGuiChecks(fx, gui); PartGuiChecks(fx, gui); FormsGuiChecks(fx, gui); }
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
        BaseHitboxChecks(fx, b);
    }

    /// <summary>The base fighter's own hitboxes (v0.3.1): its game script run by Sm4shCommand's Hitbox Viewer engine
    /// (ViewerScripts + HitboxRunner), against the generator's values and against the engine run here directly.</summary>
    static void BaseHitboxChecks(string fx, BaseFighter b)
    {
        var exp = Json.Obj(Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["base"])["hitboxes"]);
        var s3 = b.Slot("body", "C01AttackS3S");
        var e3 = Json.Obj(exp["AttackS3S"]);
        Check("base hitboxes: Events.cfg read (next to the exe)", BaseFighter.EventsProblem ?? "", "");
        var run = b.ScriptFrames(s3);
        Check("base hitboxes: AttackS3S runs as the viewer cuts it: 28 game frames (the motion's), anim frame = game frame",
              (run == null ? "null" : run.Count + " " + string.Join(",", Enumerable.Range(0, 28).Where(g => b.AnimFrame(s3, g) != g))), "28 ");
        Func<SlotInfo, int, string> live = (slot, g) => string.Join(" | ", b.ScriptFrame(slot, g).Hitboxes.OrderBy(h => h.Grab).ThenBy(h => h.Id).Select(h =>
            h.Id + " " + (h.Grab ? "grab" : h.Extended ? "capsule" : "hit") + " " + b.Skeleton.Bones[b.Skeleton.ScriptBone(h.Bone)].Name + " " + F(h.Size)));
        var want = Json.Obj(e3["live"]);
        Check("base hitboxes: AttackS3S's live hitboxes each game frame (FRAME 5 .. WAIT 3, clear; FRAME 12 grab, WAIT 2, grab clear)",
              Enumerable.Range(0, 28).Select(g => g + ": " + live(s3, g)),
              Enumerable.Range(0, 28).Select(g => g + ": " + string.Join(" | ", Json.List(want[g.ToString()]).Cast<string>())));
        Check("base hitboxes: the hit frames (0-based game frames, run together)", string.Join(" ", b.HitFrames(s3).Select(h => h[0] + "-" + h[1])),
              string.Join(" ", Json.List(e3["hit_frames"]).Select(h => Json.List(h).Select(x => Convert.ToInt32(x, IC))).Select(h => h.First() + "-" + h.Last())));
        // the world ends where the Hitbox Viewer puts them: the bone's world matrix (scale cleared) x the offset
        double worst = 0;
        foreach (var gk in Json.Obj(e3["ends"]))
        {
            var boxes = b.Hitboxes(s3, int.Parse(gk.Key, IC));
            foreach (var ik in Json.Obj(gk.Value))
            {
                var hb = boxes.FirstOrDefault(x => x.Label == ik.Key);
                var ends = Json.List(ik.Value).Select(x => Json.List(x).Select(c => Convert.ToDouble(c, IC)).ToArray()).ToList();
                if (hb == null) { worst = 1e9; continue; }
                foreach (var pair in new[] { Tuple.Create(hb.A, ends[0]), Tuple.Create(hb.B, ends[1]) })
                    worst = Math.Max(worst, Math.Max(Math.Abs(pair.Item1.X - pair.Item2[0]), Math.Max(Math.Abs(pair.Item1.Y - pair.Item2[1]), Math.Abs(pair.Item1.Z - pair.Item2[2]))));
            }
        }
        True("base hitboxes: world ends on game frames 4 and 6 (the arm turning) as the generator works them out, within 1e-4", worst < 1e-4, "worst " + worst);
        var b4 = b.Hitboxes(s3, 4);
        Check("base hitboxes: shapes, radii, the viewer's colours (id 0 red, 1 orange) and translucency",
              string.Join(" | ", b4.Select(h => h.Label + " " + h.Shape + " " + F(h.Radius) + " " + h.Color.ToArgb().ToString("X8") + " " + h.FillAlpha)),
              "0 sphere 3.5 FFFF2828 95 | 1 capsule 2 FFFF9614 95");
        Check("base hitboxes: a grab box is the viewer's purple", string.Join(" ", b.Hitboxes(s3, 11).Select(h => h.Label + " " + h.Color.ToArgb().ToString("X8"))), "grab 0 FF963CC8");
        // the same script run by the engine here directly (as the Hitbox Viewer's Rerun does): the same frames, boxes, anim frames
        var file = new SALT.Moveset.AnimCMD.ACMDFile(Path.Combine(b.ScriptPath, "game.bin"));
        Func<uint, IList<SALT.Moveset.ICommand>> get = crc => file.Scripts.ContainsKey(crc) ? ((SALT.Moveset.AnimCMD.ACMDScript)file.Scripts[crc]).Commands : null;
        foreach (var key in new[] { "C01AttackS3S", "C03AttackS4S" })
        {
            var slot = b.Slot("body", key);
            var probe = new Sm4shCommand.Viewer.HitboxRunner { ConditionsTrue = true, UseFrameSpeed = true, GetScript = get }.Run(get(Sm4shCommand.ScriptFileSet.Hash(slot.Script)), 600);
            int end = probe.FindIndex(x => x.AnimFrame >= slot.Frames.Value - 1);
            var mine = b.ScriptFrames(slot);
            Func<Sm4shCommand.Viewer.FrameState, string> sig = st => F(st.AnimFrame) + ":" + string.Join(",", st.Hitboxes.OrderBy(h => h.Grab).ThenBy(h => h.Id).Select(h => h.Id + "/" + h.Bone + "/" + F(h.Size) + "/" + F(h.X) + "/" + F(h.Y) + "/" + F(h.Z) + (h.Extended ? "/" + F(h.X2) : "")));
            Check("base hitboxes: " + key + ": every game frame as the Hitbox Viewer's own run (" + (end + 1) + " frames)",
                  mine.Select(sig), probe.Take(end + 1).Select(sig));
        }
        var s4 = b.Slot("body", "C03AttackS4S");
        var r4 = b.ScriptFrames(s4);
        var h4 = b.HitFrames(s4);
        Check("base hitboxes: AttackS4S at half speed (Set_Frame_Duration 2): game frames, the hit (FRAME 10 + WAIT 2 in motion frames), anim frame there",
              r4.Count + " | " + string.Join(" ", h4.Select(h => h[0] + "-" + h[1])) + " | " + F(b.AnimFrame(s4, h4[0][0])), "89 | 18-21 | 9");
        True("base hitboxes: AttackS4S lasts about twice its 45 frames, the hit about game frame 19", r4.Count >= 86 && r4.Count <= 92 && h4.Count == 1 && h4[0][0] >= 17 && h4[0][0] <= 20,
             r4.Count + " " + string.Join(" ", h4.Select(h => h[0] + "-" + h[1])));
        Console.WriteLine("     AttackS4S: " + r4.Count + " game frames, hit " + string.Join(" ", h4.Select(h => h[0] + "-" + h[1])) + ", anim frames there " +
                          string.Join(" ", h4.SelectMany(h => Enumerable.Range(h[0], h[1] - h[0] + 1)).Select(g => F(b.AnimFrame(s4, g)))));
        Check("base hitboxes: TransN's hitbox (bone 0) at its offset", string.Join(" ", b.Hitboxes(s4, h4[0][0]).Select(h => h.Label + " " + h.A)), "2 (0, 6, 4)");
        var w1 = b.Slot("body", "A00Wait1");
        Check("base hitboxes: a script without hitboxes: none, its motion's game frames; a slot without a script: no run",
              (w1 == null ? "?" : b.ScriptFrames(w1).Count(x => x.Hitboxes.Count > 0) + " " + b.GameFrames(w1) + "=" + w1.Frames) + " " + (b.ScriptFrames(b.Slot("body", "B00Guard")) == null),
              w1 == null ? "?" : "0 " + w1.Frames + "=" + w1.Frames + " True");
        BaseEffectChecks(fx, b);
    }

    /// <summary>(v0.4.0) The base fighter's effects as Sm4shCommand's Hitbox Viewer runs and places them (effect.bin's
    /// AttackS3S), its frame speed (AttackAirN: FSM 2 then 1), the script lines' frames and the animation IDs.</summary>
    static void BaseEffectChecks(string fx, BaseFighter b)
    {
        var exp = Json.Obj(Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["base"])["effects"]);
        var s3 = b.Slot("body", "C01AttackS3S");
        var spans = b.EffectSpans(s3);
        Check("base effects: AttackS3S's effects and their real frames (follow 2-9: off on 10; the one-shot 5-23: the default life)",
              string.Join(" | ", spans.Select(x => "0x" + x.Item1.Id.ToString("X") + " " + (x.Item1.Follow ? "follow" : "one-shot") + " " + (x.Item2 + 1) + "-" + (x.Item3 + 1))),
              "0x1000009 follow 2-9 | 0x1000013 one-shot 5-23");
        var ex3 = Json.Obj(exp["AttackS3S"]);
        Check("base effects: = expected.json's frames", string.Join(" ", spans.Select(x => (x.Item2 + 1) + "-" + (x.Item3 + 1))),
              string.Join(" ", new[] { "follow", "oneshot" }.Select(k => Json.Obj(ex3[k])["first"] + "-" + Json.Obj(ex3[k])["last"])));
        Check("base effects: the one-shot's life as the viewer takes it: 0 = its files not found (the runner's DefaultLife, 20); its end",
              b.LifeOf(0x1000013) + " " + BaseFighter.DefaultLife + " | " + BaseFighter.LifeText(b.LifeOf(0x1000013), false), "0 20 | life not known: 20 frames");
        Check("base effects: the trail's real frames (Sword_Glow on 6, Terminate_Sword_Glow on 12, fading 3)",
              string.Join(" ", b.TrailSpans(s3).Select(x => (x.Item2 + 1) + "-" + (x.Item3 + 1))), Json.Obj(ex3["trail"])["first"] + "-" + Json.Obj(ex3["trail"])["last"]);
        double worst = 0;
        foreach (var kv in Json.Obj(ex3["follow_origin"]))
        {
            int g = int.Parse(kv.Key);
            var want = Json.List(kv.Value).Select(c => Convert.ToDouble(c, IC)).ToArray();
            var e = b.Effects(s3, g).First(x => x.OneShot == false);
            worst = Math.Max(worst, Math.Max(Math.Abs(e.O.X - want[0]), Math.Max(Math.Abs(e.O.Y - want[1]), Math.Abs(e.O.Z - want[2]))));
        }
        True("base effects: the following effect on LHandN + (0, 1, 0) in the bone's axes, the arm turning (game frames 1, 6, 8), within 1e-4", worst < 1e-4, "worst " + worst);
        var at6 = b.Effects(s3, 6);
        var fol = at6.First(x => !x.OneShot);
        var one = at6.First(x => x.OneShot);
        // its own turn (90 about Z) on the arm's 20 degrees at anim 6: its X axis at 110 degrees; length 2 x size 1.5
        var ax = fol.Axes[0] - fol.O;
        Check("base effects: the follow marker: colour (LAST_EFFECT_SET_COLOR 1, 0.2, 0.2), size, its X axis turned 90 + 20 degrees",
              fol.Color.R + "," + fol.Color.G + "," + fol.Color.B + " " + F(fol.Size) + " " + F(Math.Round(Math.Atan2(ax.Y, ax.X) * 180 / Math.PI, 2)) + " " + F(ax.Length), "255,51,51 1.5 110 3");
        Check("base effects: the one-shot: on TransN at (0, 0, 3), size 2, dashed (one-shot), the viewer's colour for an uncoloured effect",
              one.O + " " + F(one.Size) + " " + one.OneShot + " " + (one.Color.ToArgb() == Sm4shCommand.Viewer.Viewport.EffectColor(b.ScriptFrame(s3, 6).Effects.First(x => !x.Follow)).ToArgb()),
              "(0, 0, 3) 2 True True");
        True("base effects: the labels are the viewer's (0xID and its name)", fol.Label.StartsWith("0x1000009") && one.Label.StartsWith("0x1000013"), fol.Label + " | " + one.Label);
        var tr = b.Trails(s3, 8);
        True("base effects: the trail on game frame 8: a band of rows from LShoulderJ to LHandN", tr.Count == 1 && tr[0].Rows.Count >= 2 && tr[0].Rows.Count == tr[0].T.Count,
             tr.Count + " " + (tr.Count > 0 ? tr[0].Rows.Count.ToString() : ""));
        True("base effects: none before frame 2, none on 24-28", b.Effects(s3, 0).Count == 0 && Enumerable.Range(23, 5).All(g => b.Effects(s3, g).Count == 0), "");
        // the frame speed: Set_Frame_Speed 2, FRAME 10 Set_Frame_Speed 1
        var air = b.Slot("body", "C05AttackAirN");
        var fa = b.ScriptFrames(air);
        Check("base frame speed: AttackAirN (FSM 2, then FRAME 10 FSM 1): the anim frame on each real frame, the count",
              fa.Count + ": " + string.Join(" ", fa.Select(x => F(x.AnimFrame))), "35: 0 2 4 6 8 10 " + string.Join(" ", Enumerable.Range(11, 29)));
        Check("base frame speed: typed anim frames (Sm4shCommand's: + 1) 1, 3, 4, 11, 12, 40 -> the real frame that first shows them",
              string.Join(" ", new[] { 1, 3, 4, 11, 12, 40 }.Select(a => b.GameOfAnim(air, a) + 1)), "1 2 3 6 7 35");
        Check("base frame speed: and back: real frames 1-7 -> anim (+ 1)", string.Join(" ", Enumerable.Range(0, 7).Select(g => F(b.AnimFrame(air, g) + 1))), "1 3 5 7 9 11 12");
        var lines = new[] { "Set_Frame_Speed(Multiplier=2)", "FRAME(Frames=2)", "a()", "FRAME(Frames=5)", "b()", "WAIT(Frames=3)", "c()", "FRAME(Frames=50)", "d()" };
        Check("base script lines: each line's real frame on AttackAirN's run (FRAME: the anim + 1 reached; WAIT adds; past the run: never)",
              string.Join(" ", b.LineFrames(air, lines).Select(g => g >= fa.Count ? "-" : (g + 1).ToString())), "1 2 2 3 3 5 5 - -");
        // the animation IDs (motion.mtable): Sm4shCommand's order
        Check("base animation IDs: AttackS3S is 0xB, Wait1 0, LightGet unlisted (-1)",
              b.MotionIndex(s3) + " " + b.MotionIndex(b.Slot("body", "A00Wait1")) + " " + b.MotionIndex(b.Slot("body", "H00LightGet")), "11 0 -1");
        Check("base scripts: the four kinds for AttackS3S (game, effect; no sound / expression file)",
              string.Join(" ", new[] { "game", "effect", "sound", "expression" }.Select(k => b.Script(s3, k) == null ? "-" : b.Script(s3, k).Count.ToString())), "10 12 - -");
        var hb = b.ScriptFrame(s3, 4).Hitboxes.First();
        var det = BaseFighter.HitboxDetails(hb);
        True("base hitbox details: the viewer's read-out (damage, angle, the command)", det.Contains("9") && det.Contains("361") && det.Contains("Hitbox"), det);
        Console.WriteLine("     details: " + det.Replace("\r\n", " / ").Substring(0, Math.Min(300, det.Length)));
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
            { "H_WristL", "-" }, { "H_ElbowR", "-" },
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
        // (v0.5.0) at the same depth a joint with children ranks before an end bone ("l elbow", a helper beside "l forearm"),
        // and Smash's H_ helper bones (H_WristL) are not the hand
        var arm = new List<BoneInfo>
        {
            new BoneInfo { Name = "c pelvis", Pos = new Vec3(0, 10, 0) }, new BoneInfo { Name = "l upperarm", Parent = 0, Depth = 1, Pos = new Vec3(2, 14, 0) },
            new BoneInfo { Name = "l elbow", Parent = 1, Depth = 2, Pos = new Vec3(4, 14, 0) }, new BoneInfo { Name = "l forearm", Parent = 1, Depth = 2, Pos = new Vec3(4, 14, 0) },
            new BoneInfo { Name = "l hand", Parent = 3, Depth = 3, Pos = new Vec3(6, 14, 0) },
        };
        var smashArm = new List<BoneInfo>
        {
            new BoneInfo { Name = "HipN", Pos = new Vec3(0, 10, 0) }, new BoneInfo { Name = "H_WristL", Parent = 0, Depth = 1, Pos = new Vec3(6, 14, 0) },
            new BoneInfo { Name = "LShoulderJ", Parent = 0, Depth = 1, Pos = new Vec3(2, 14, 0) }, new BoneInfo { Name = "LArmJ", Parent = 2, Depth = 2, Pos = new Vec3(4, 14, 0) },
            new BoneInfo { Name = "LHandN", Parent = 3, Depth = 3, Pos = new Vec3(6, 14, 0) },
        };
        var am = BoneMatcher.Suggest(arm, smashArm);
        Check("bones: the forearm (not its end-bone helper) is LArmJ, the hand LHandN (not the helper H_WristL)",
              show(am["l forearm"]) + " " + show(am["l hand"]) + " " + (am["l elbow"].Action == "map" ? am["l elbow"].To : am["l elbow"].Action), "LArmJ LHandN " + (am["l elbow"].Action == "map" ? am["l elbow"].To : am["l elbow"].Action));
        True("bones: nothing is H_WristL by name", am.Values.All(e => !(e.To == "H_WristL" && e.By == "name")));
        // (v0.5.0) a second skeleton in its own file (a prop or a Stand moving alone): the character's bones as before, the
        // other skeleton's bones extra (a base bone is never given to both)
        var r = new Project();
        r.SetBase(Path.Combine(fx, "base", "testbase"), model, motion, script);
        r.AddSource(Path.Combine(fx, "rig_a.fbx"));
        r.AddSource(Path.Combine(fx, "skinned", "anims", "wave@prop_rig.fbx"));
        r.SuggestBones(false);
        Check("bones with a second skeleton: the character's own bones as with it alone", want.Keys.Select(k => k + "=" + show(r.BoneMap.Bones[k])), want.Select(kv => kv.Key + "=" + kv.Value));
        Check("bones with a second skeleton: its bones are extra", show(r.BoneMap.Bones["prop_root"]) + " " + show(r.BoneMap.Bones["prop_tip"]), "(extra) (extra)");
        var targets = r.BoneMap.Bones.Values.Where(e => e.Action == "map").Select(e => e.To).ToList();
        Check("bones with a second skeleton: no base bone mapped twice", targets.Count, targets.Distinct().Count());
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
        SetChecks(fx, path, text);
    }

    /// <summary>(v0.5.0) Move sets: a second full set of slots (a stance), saved in "sets", read back, edited apart.</summary>
    static void SetChecks(string fx, string path, string plain)
    {
        var q = Project.Open(path);
        Check("sets: a file without sets has only the main one (no label)", q.Mapping.Sets.Count + " " + q.Mapping.Active.Id + " '" + q.Mapping.Active.Label + "' " + q.Mapping.Active.Shown, "1 main '' Main");
        q.Mapping.Sets[0].Label = "Stand off";
        var on = q.Mapping.AddSet("Stand on");
        Check("sets: an id from the label, unique", on.Id + " " + q.Mapping.NewSetId("Stand on") + " " + q.Mapping.NewSetId("main") + " " + q.Mapping.NewSetId("!!"), "stand_on stand_on_2 main_2 set");
        Check("sets: a new set starts empty (the main set's new slot isn't in it) and is edited once selected",
              q.Mapping.Select("stand_on") + " " + q.Counts()[0] + " " + q.Counts()[2] + " " + (q.Mapping.Slot("body", "C00Attack11") == null), "True 0 25 True");
        var wait = q.AllSlots().First(x => x.Key == "A00Wait1");
        var en = q.Entry(wait, true);
        en.Use = "source";
        en.Pieces.Add(new Piece { Source = "taunt", Clip = "Armature|Taunt", First = 0, Last = 9 });
        q.Entry(q.AllSlots().First(x => x.Key == "A02Run"), true).Use = "base";
        Check("sets: each set has its own decisions", string.Join(",", q.Counts()) + " | " + q.Mapping.Select("main") + " " + string.Join(",", q.Counts()) + " " + q.Mapping.Slot("body", "A00Wait1").Pieces[0].Source,
              "1,1,23,25 | True 5,1,20,26 rig_a");
        q.Mapping.Select("stand_on");
        string sp = Path.Combine(fx, "out", "sets.mapping.json");
        q.Save(sp);
        string text = File.ReadAllText(sp);
        True("sets: saved as \"sets\" after the main \"slots\" (the main one's id and label, the other's slots)",
             System.Text.RegularExpressions.Regex.IsMatch(text, "\"sets\": \\[\\s*\\{\"id\": \"main\", \"label\": \"Stand off\"\\},\\s*\\{\\s*\"id\": \"stand_on\",\\s*\"label\": \"Stand on\",\\s*\"slots\": \\{\\s*\"body\": \\{\\s*\"A00Wait1\"") &&
             text.IndexOf("\"slots\"") < text.IndexOf("\"sets\""));
        var back = Project.Open(sp);
        Check("sets: read back: the sets, their labels and slots; the main set edited first",
              string.Join(",", back.Mapping.Sets.Select(x => x.Id + "=" + x.Label)) + " " + back.Mapping.Active.Id + " " + back.Counts()[0] + " " +
              back.Mapping.Set("stand_on").Slots["body"]["A00Wait1"].Pieces[0].Source, "main=Stand off,stand_on=Stand on main 5 taunt");
        back.Mapping.BoneMapPath = q.Mapping.BoneMapPath;
        string again = Path.Combine(fx, "out", "sets_again.mapping.json");
        back.Save(again);
        Check("sets: open + save gives the same text", File.ReadAllText(again), text);
        Check("sets: the app's check names the set of a bad slot",
              (back.Mapping.Set("stand_on").Slots["body"]["A00Wait1"].Pieces[0].Last = 99) + " " + string.Join(" | ", back.Check()), "99 Stand on: body/A00Wait1: frames 0 - 99 outside Armature|Taunt (0 - 19)");
        // undo keeps the set being edited; removing a set
        var h = new History(back.Snapshot, back.Restore);
        back.Mapping.Select("stand_on");
        back.Entry(back.AllSlots().First(x => x.Key == "A02Run"), true).Use = null;
        h.Note("undecide Run");
        h.Undo();
        Check("sets: undo puts back the set's own change and keeps it edited", back.Mapping.Active.Id + " " + back.Mapping.Slot("body", "A02Run").Use, "stand_on base");
        back.Mapping.RemoveSet("stand_on");
        string after = back.Mapping.Sets.Count + " " + back.Mapping.Active.Id;
        back.Mapping.RemoveSet(MoveSet.MainId);
        Check("sets: removing a set (never the main one) edits the main one", after + " " + back.Mapping.Sets.Count, "1 main 1");
        File.Delete(again);
    }


    /// <summary>hitboxes ANIM.fbx FRAME...: {"FRAME": {"SET#ID": {"centre", "axes" (columns), "half", "shape"}}} in the
    /// source view's world (Y up; the converter's files are Y up already, so this is the FBX scene's space).</summary>
    static string HitboxDump(string anim, IEnumerable<double> frames)
    {
        var p = new Project();
        var src = p.AddSource(anim);
        var clip = p.Scenes[src.Id].Clips.FirstOrDefault();
        var sets = p.RateSets(src.Id);
        var o = new StringBuilder("{");
        Func<Vec3, string> v = x => string.Format(IC, "[{0:R}, {1:R}, {2:R}]", x.X, x.Y, x.Z);
        bool firstF = true;
        foreach (var f in frames)
        {
            o.Append(firstF ? "" : ", ").Append("\"" + f.ToString("R", IC) + "\": {");
            firstF = false;
            bool firstB = true;
            for (int si = 0; si < sets.Count; si++)
                foreach (var h in sets[si].Hitboxes.Where(h => h.LiveAt(f)))
                {
                    var hb = p.SourceHitboxes(src.Id, clip == null ? null : clip.Name, f, new[] { h }).FirstOrDefault();
                    if (hb == null) continue;
                    o.Append(firstB ? "" : ", ").Append("\"" + si + "#" + h.Id + "\": {\"shape\": \"" + hb.Shape + "\", \"centre\": " + v(hb.A));
                    if (hb.Axes != null) o.Append(", \"axes\": [" + string.Join(", ", hb.Axes.Select(v)) + "], \"half\": " + v(hb.Half));
                    o.Append("}");
                    firstB = false;
                }
            o.Append("}");
        }
        return o.Append("}").ToString();
    }

    // ------------------------------------------------------------ timing: 60 fps game frames, motion rates, rate data, hitboxes
    static string F(double d) { return Math.Round(d, 4).ToString("0.####", IC); }
    static string Fs(IEnumerable<double> ds) { return string.Join(" ", ds.Select(F)); }
    static string Rows(SlotEntry e) { return string.Join(", ", e.Rates.Select(r => r.From + ":" + F(r.Rate) + (r.Origin != null ? " (" + r.Origin + ")" : ""))); }

    static SlotEntry Slot(params int[] firstLast)
    {
        var e = new SlotEntry { Use = "source" };
        for (int i = 0; i + 1 < firstLast.Length; i += 2) e.Pieces.Add(new Piece { Source = "s" + i / 2, Clip = "c", First = firstLast[i], Last = firstLast[i + 1] });
        return e;
    }

    static void Rate(SlotEntry e, int from, double rate) { e.Rates.Add(new RateRow { From = from, Rate = rate }); }

    /// <summary>The play clock through several loops (the user's "the preview stalls after 1 loop"): a slot of two
    /// trimmed pieces with rates and a hold, at every playback speed, on ticks a game frame apart, on the Windows timer's
    /// 15.6 ms ticks with late ones, and an hour into play.</summary>
    static void PlayClockChecks()
    {
        // frames 2-5 of a 30 fps clip, then 10-12 of a 60 fps one, {2: 1, 6: 2} (10 game frames), + a hold of 3
        var e = Slot(2, 5, 10, 12);
        Rate(e, 2, 1); Rate(e, 6, 2);
        e.Hold = 3;
        var t = SlotTiming.Of(e, null, p => p.Source == "s0" ? 30 : 60);
        int total = t.Total;
        Check("play clock: the slot (10 game frames + a hold of 3)", total, 13);
        bool ended;
        long loops;
        Check("play clock: Wrap: 12 -> 12, 13 -> 0, 27 -> 1 (2 loops), 13 without loop -> 12 (ended)",
              PlayClock.Wrap(12, 13, true, out ended, out loops) + " " + PlayClock.Wrap(13, 13, true, out ended, out loops) + " " +
              PlayClock.Wrap(27, 13, true, out ended, out loops) + ":" + loops + " " + PlayClock.Wrap(13, 13, false, out ended, out loops) + ":" + ended, "12 0 1:2 12:True");
        Check("play clock: one-frame slot: always 0", PlayClock.Wrap(5, 1, true, out ended, out loops), 0);
        var c = new PlayClock { Total = total, Loop = true };
        foreach (var speed in new[] { 0.125, 0.25, 0.5, 1, 2 })
        {
            string sp = "x" + F(speed);
            double t0 = 1234.5678;
            c.Restart(0, t0, speed);
            var seen = Enumerable.Range(1, 4 * total).Select(i => c.FrameAt(t0 + i / (60 * speed))).ToList();
            Check("play clock " + sp + ": a tick a game frame: every frame, back to 0 at each loop's end, 4 loops", string.Join(" ", seen),
                  string.Join(" ", Enumerable.Range(1, 4 * total).Select(i => i % total)));
            Check("play clock " + sp + ": 4 loops counted", c.Loops, 4L);
            // 15.6 ms ticks, a late one (100 ms) every 7th: the frame the time says, through 3+ loops
            var bad = new List<string>();
            int wraps = 0, prev = 0, changes = 0;
            double now = t0;
            for (int i = 1; now - t0 < 3.5 * total / (60 * speed); i++)
            {
                now += i % 7 == 0 ? 0.1 : 0.015625;
                int f = c.FrameAt(now);
                long due = (long)Math.Floor((now - t0) * 60 * speed + 1e-9);
                if (f != due % total) bad.Add(F(now - t0) + ":" + f);
                if (f < prev) wraps++;
                if (f != prev) changes++;
                prev = f;
            }
            Check("play clock " + sp + ": 15.6 ms ticks (late ones too): the frame the time says", string.Join(" ", bad), "");
            True("play clock " + sp + ": 15.6 ms ticks: 3 wraps, the frame moving on", wraps >= 3 && changes > 3 * Math.Min(total, 2), wraps + " wraps, " + changes + " changes");
            // started mid-slot: the first wrap after the rest of the loop
            c.Restart(9, t0, speed);
            Check("play clock " + sp + ": from game frame 9: 10, 11, 12, 0, 1", string.Join(" ", Enumerable.Range(1, 5).Select(i => c.FrameAt(t0 + i / (60 * speed)))), "10 11 12 0 1");
        }
        c.Restart(0, 0, 1);
        Check("play clock: an hour in (216000 game frames = 16615 loops + 5)", c.FrameAt(3600) + " " + c.Loops, "5 16615");
        c.Loop = false;
        c.Restart(10, 0, 1);
        Check("play clock: without loop: 11, 12, then 12 ended", c.FrameAt(1 / 60.0) + " " + c.FrameAt(2 / 60.0) + " " + c.Ended + " " + c.FrameAt(3 / 60.0) + " " + c.Ended,
              "11 12 False 12 True");
        c.Loop = true;
        c.Restart(0, 10, 1);
        Check("play clock: before its start (a clock set back): the start frame", c.FrameAt(9), 0);
    }

    // ------------------------------------------------------------ (v0.5.0) the auto-map and its rules
    static Project AutoProject(string fx)
    {
        var p = new Project();
        string fighter = Path.Combine(fx, "base", "testbase");
        string model, motion, script;
        BaseFighter.Guess(fighter, out model, out motion, out script);
        p.SetBase(fighter, model, motion, script);
        p.AddFolder(Path.Combine(fx, "asbr_like", "anims"));
        return p;
    }

    static void AutoMapChecks(string fx)
    {
        var exp = Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["automap"]);
        var problems = new List<string>();
        var all = MapRules.LoadFolder(MapRules.DefaultFolder, problems);
        Check("automap rules: the rules folder next to the exe reads (asbr; overrides extend it)", string.Join(",", all.Where(r => r.Extends == null).Select(r => r.Name)) + " " + problems.Count +
              " " + all.Where(r => r.Extends != null).All(r => r.Extends == "asbr" && (r.Picks.Count > 0 || r.Chooses.Count > 0 || r.Rules.Count > 0)), "asbr 0 True");
        var rules = all.First(r => r.Name == "asbr");
        Check("automap rules: kinds, rules and checks", (rules.Kinds.Count > 5) + " " + (rules.Rules.Count > 40) + " " + (rules.Checks.Count > 3), "True True True");
        Check("automap rules: a clip's name loses the character code", rules.NameOf("9abc01_atk_5l") + " " + rules.NameOf("4xyz02ghh1_atk") + " " + rules.NameOf("Armature|Walk"),
              "atk_5l ghh1_atk armature|walk");
        Check("automap rules: kinds (a face is skipped)", string.Join(" ", new[] { "atk_5l", "fce_atk_h_01", "bas_nut", "dmg_ghha_l", "zzz_mystery" }.Select(n => rules.KindOf(n).Id + (rules.KindOf(n).Skip ? "!" : ""))),
              "attack face! movement cutscene! other");
        var p = AutoProject(fx);
        var names = p.Mapping.Sources.Select(x => Path.GetFileNameWithoutExtension(x.File)).ToList();
        Check("automap rules: picked for the folder by their detect pattern; none for other names",
              (MapRules.Best(all, names) == null ? "null" : MapRules.Best(all, names).Name) + " " + (MapRules.Best(all, new[] { "walk", "jump", "taunt" }) == null ? "null" : "?") +
              " " + (AutoMap.RulesFor(p) != null ? AutoMap.RulesFor(p).Name : "null"), "asbr null asbr");
        Check("automap: every clip of the folder (no companions)", p.Mapping.Sources.Count, ((List<object>)exp["clips"]).Count);
        var facts = AutoMap.Facts(p, rules);
        Func<string, ClipFacts> fact = n => facts.First(f => f.Raw == n);
        Check("automap facts: 5L's first hit (clip frame 4) on real frame 6 with its rates (2, 1 from 3, 1.5 from 5), hitting mid",
              fact("9abc01_atk_5l").FirstHit + " " + fact("9abc01_atk_5l").FirstHitReal + " " + fact("9abc01_atk_5l").Height + " " + fact("9abc01_atk_5l").Hits, "4 6 mid 1");
        Check("automap facts: 5H's on real frame 12 (as the real 5H), 2H hits high, 5M low; no data: no hits",
              fact("9abc01_atk_5h").FirstHitReal + " " + fact("9abc01_atk_2h").Height + " " + fact("9abc01_atk_5m").Height + " " + fact("9abc01_bas_jojo_01_lp").FirstHitReal + " " + fact("9abc01_fce_atk_h_01").Skip,
              "12 up low  True");
        Check("automap facts: the summary line", fact("9abc01_atk_5l").Summary + " | " + fact("9abc01_bas_nut").Summary, "10 frames at 30 fps, 1 hit, first on real frame 6 | 40 frames at 30 fps, no hits");
        var sugs = AutoMap.Suggest(rules, facts, p.AllSlots());
        var want = ((List<object>)exp["expected"]).Select(Json.Obj).ToDictionary(x => (string)x["slot"]);
        var bad = new List<string>();
        foreach (var sg in sugs)
        {
            Dictionary<string, object> w;
            if (!want.TryGetValue(sg.Slot.Id, out w)) { bad.Add(sg.Slot.Id + ": not expected"); continue; }
            string got = string.Join("+", sg.Pieces.Select(c => c.Raw)) + " " + sg.Level + " " + sg.Confidence.ToString("0.00", IC);
            string wt = string.Join("+", ((List<object>)w["clips"]).Cast<string>()) + " " + w["level"] + " " + Convert.ToDouble(w["confidence"], IC).ToString("0.00", IC);
            if (got != wt) bad.Add(sg.Slot.Id + ": " + got + " (want " + wt + ")");
        }
        Check("automap: every testbase slot's suggestion = expected.json's (worked out by hand from the rules)", string.Join("; ", bad) + " | " + sugs.Count, " | " + want.Count);
        var why = Json.Obj(exp["why"]);
        Check("automap: the reasons in plain words", string.Join(" | ", why.Keys.OrderBy(k => k, StringComparer.Ordinal).Select(k => sugs.First(x => x.Slot.Id == k).Why == (string)why[k] ? "ok" : sugs.First(x => x.Slot.Id == k).Why)),
              string.Join(" | ", why.Keys.Select(k => "ok")));
        // record, accept, change, keep, skip, accept all
        int rec = AutoMap.Record(p, rules, sugs);
        var s3 = p.AllSlots().First(x => x.Key == "C01AttackS3S");
        var e3 = p.Entry(s3, false);
        Check("automap: recorded as suggestions; the slots stay undecided", rec + " " + (e3.Use ?? "null") + " " + e3.Auto.Status + " " + e3.Auto.Clips[0].Clip + " " + e3.Auto.Level, sugs.Count + " null suggested 9abc01_atk_5m high");
        var s1 = p.AllSlots().First(x => x.Key == "C00Attack11");
        AutoMap.Accept(p, s1);
        var e1 = p.Entry(s1, false);
        Check("automap: Accept: the clip whole, its own length, the rates from its data",
              e1.Use + " " + e1.Pieces.Count + " " + e1.Pieces[0].Source + " " + e1.Pieces[0].First + "-" + e1.Pieces[0].Last + " " + e1.Length + " " +
              string.Join(",", e1.Rates.Select(r => r.From + ":" + F(r.Rate))) + " " + e1.Auto.Status, "source 1 9abc01_atk_5l 0-9 source 0:2,3:1,5:1.5 accepted");
        var sw2 = p.AllSlots().First(x => x.Key == "A00Wait2");
        AutoMap.Accept(p, sw2);
        Check("automap: Accept a joined suggestion: its clips in order", string.Join(" + ", p.Entry(sw2, false).Pieces.Select(x => x.Source + " " + x.First + "-" + x.Last)),
              "9abc01_bas_jojo_01_st 0-4 + 9abc01_bas_jojo_01_lp 0-19 + 9abc01_bas_jojo_01_ed 0-4");
        AutoMap.UseClip(p, s3, "9abc01_atk_5h", "9abc01_atk_5h");
        Check("automap: Pick another: the clip replaces the pieces, the suggestion is 'changed'", e3.Use + " " + e3.Pieces[0].Source + " " + e3.Auto.Status, "source 9abc01_atk_5h changed");
        var sc = p.AllSlots().First(x => x.Key == "G01CliffCatch");
        AutoMap.Accept(p, sc);
        Check("automap: accepting 'keep the base'", p.Entry(sc, false).Use + " " + p.Entry(sc, false).Auto.Status, "base accepted");
        var sd = p.AllSlots().First(x => x.Key == "A02Dash");
        AutoMap.Skip(p, sd);
        Check("automap: Skip leaves the slot undecided", (p.Entry(sd, false).Use ?? "null") + " " + p.Entry(sd, false).Auto.Status, "null skipped");
        int highLeft = sugs.Count(x => x.Level == "high") - 1;   // Attack11 accepted; S3S changed; Dash (high) skipped
        int acc = AutoMap.AcceptAll(p, "high");
        Check("automap: Accept all high-confidence: every open high one", acc, highLeft - 2);
        Check("automap: the medium ones stay open", p.AllSlots().Select(x => p.Mapping.Slot(x.Folder, x.Key)).Count(e => e != null && e.Auto != null && e.Auto.Status == AutoPick.Suggested),
              sugs.Count(x => x.Level != "high") - 2);
        // the mapping file keeps it (optional "auto" key), and reads it back
        string path = Path.Combine(fx, "out", "auto.mapping.json");
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        p.Save(path);
        var back = MappingFile.Load(path);
        var b3 = back.Slot("body", "C01AttackS3S");
        Check("automap: saved and read back (rules, use, clips, confidence, level, why, status)",
              b3.Auto.Rules + " " + b3.Auto.Use + " " + b3.Auto.Clips[0].Source + " " + b3.Auto.Confidence.ToString("0.00", IC) + " " + b3.Auto.Level + " " + b3.Auto.Status + " " + (b3.Auto.Why == e3.Auto.Why),
              "asbr source 9abc01_atk_5m 0.80 high changed True");
        Check("automap: a 'keep the base' suggestion has no clips", back.Slot("body", "H00LightGet").Auto.Use + " " + back.Slot("body", "H00LightGet").Auto.Clips.Count, "base 0");
        Check("automap: the file round-trips unchanged", back.ToJson(path) == File.ReadAllText(path), true);
        // the user's own decisions are left alone when suggesting again
        p.Entry(sd, true).Use = "base";
        p.Entry(sd, true).Auto = null;
        AutoMap.Record(p, rules, sugs);
        Check("automap: suggesting again leaves the user's decisions (and accepted ones) alone", (p.Entry(sd, false).Auto == null) + " " + p.Entry(s1, false).Auto.Status, "True accepted");
        OverrideChecks(fx, names);
    }

    /// <summary>The override folder moveset_mapper_test.py override_rules writes: asbr.json and a made-up character's
    /// override (its jab is 5M; up tilt, up smash, back air and neutral air left to the user).</summary>
    static string OverrideRules(string fx)
    {
        string d = Path.Combine(fx, "rules_override");
        Directory.CreateDirectory(d);
        File.Copy(Path.Combine(MapRules.DefaultFolder, "asbr.json"), Path.Combine(d, "asbr.json"), true);
        File.WriteAllText(Path.Combine(d, "asbr_test.json"),
            "{\"format\": \"moveset-mapper-rules\", \"version\": 1, \"name\": \"asbr_test\", \"extends\": \"asbr\", \"title\": \"a test character\", \"detect\": \"^9abc01\",\n" +
            " \"pick\": [{\"slots\": \"Attack11\", \"clip\": \"atk_5m\", \"why\": \"the test character's jab is 5M\"}],\n" +
            " \"choose\": [{\"slots\": \"^(AttackHi3|AttackHi4.*|AttackAirB|AttackAirN)$\", \"why\": \"the test leaves these to the user\"}],\n" +
            " \"sets\": [{\"id\": \"main\", \"label\": \"Off\", \"except\": \"^atk_2l$\"},\n" +
            "          {\"id\": \"alt\", \"label\": \"Alt\", \"only\": \"^atk_(5|2)\", \"choose_rest\": true, \"choose_why\": \"alt has its own moves\"}]}\n");
        return d;
    }

    static void OverrideChecks(string fx, List<string> names)
    {
        string d = OverrideRules(fx);
        var all = MapRules.LoadFolder(d);
        var over = MapRules.For(all, names);
        Check("override: applied on top of asbr for the fixtures' character code; never picked on its own",
              over.Name + " " + string.Join(",", over.Applied) + " " + MapRules.Best(all, names).Name + " " + (over.Rules.Count == all.First(r => r.Name == "asbr").Rules.Count), "asbr_test asbr_test asbr True");
        Check("override: the shipped ones don't fit the fixtures", AutoMap.RulesFor(AutoProject(fx)).Name, "asbr");
        var p = AutoProject(fx);
        var slots = new[] { "Attack11", "AttackHi3", "AttackHi4", "AttackAirB", "AttackS3S" }
            .Select(k => new SlotInfo { Folder = "body", Key = k, Script = k, Group = SlotGroups.Group("body", k) }).ToList();
        var sugs = AutoMap.Suggest(over, AutoMap.Facts(p, over), slots);
        Func<string, Suggestion> sg = k => sugs.First(x => x.Slot.Key == k);
        Check("override: the set pick (jab 1 = 5M, sure) and its reason", sg("Attack11").ToString(),
              "body/Attack11 <- 9abc01_atk_5m [high 1.00] 5M: the test character's jab is 5M → jab 1");
        Check("override: the slots left to the user: no clip, level choose, why",
              string.Join(" | ", new[] { "AttackHi3", "AttackHi4", "AttackAirB" }.Select(k => sg(k).Use + " " + sg(k).Level + " " + sg(k).Pieces.Count)) + " | " + sg("AttackHi3").ToString(),
              "base choose 0 | base choose 0 | base choose 0 | body/AttackHi3 <- (you choose) [choose 0.00] you choose up tilt: the test leaves these to the user");
        Check("override: the picked clip counts as used (forward tilt's 5M loses the reuse penalty)", sg("AttackS3S").Confidence < 0.8, true);
        // recorded on the testbase (its neutral air is left to the user): accept all leaves it; the summary says so
        var tb = p.AllSlots();
        AutoMap.Record(p, over, AutoMap.Suggest(over, AutoMap.Facts(p, over), tb));
        var an = tb.First(x => x.Key == "C05AttackAirN");
        Check("override: recorded with the override's name; neutral air left to the user", p.Entry(an, false).Auto.Rules + " " + p.Entry(an, false).Auto.Level + " " + p.Entry(an, false).Auto.Use,
              "asbr_test choose base");
        AutoMap.AcceptAll(p, "high");
        AutoMap.AcceptAll(p, "medium");
        Check("override: accept all (high, then medium) never decides a slot left to the user", (p.Entry(an, false).Use ?? "null") + " " + p.Entry(an, false).Auto.Status, "null suggested");
        Check("override: the summary says it is left to the user", MappingSummary.Text(p, Path.Combine(fx, "out", "x.mapping.json"), "test").Contains("[left for the user to choose: you choose neutral air: the test leaves these to the user]"), true);
        // (v0.5.0) the rules' move sets: suggested into the mapping's sets, each on its own
        var sp = AutoProject(fx);
        int nrec = AutoMap.SuggestAll(sp, over, AutoMap.Facts(sp, over));
        Check("sets: the rules' sets are added to the mapping (labels), the main one still edited",
              string.Join(",", sp.Mapping.Sets.Select(x => x.Id + "=" + x.Label)) + " " + sp.Mapping.Active.Id + " " + (nrec == 2 * sp.AllSlots().Count), "main=Off,alt=Alt main True");
        sp.Mapping.Select("alt");
        var altE = sp.AllSlots().Where(x => over.Folders.Contains(x.Folder)).Select(x => sp.Mapping.Slot(x.Folder, x.Key)).Where(x => x != null && x.Auto != null).ToList();
        Check("sets: alt's suggestions use only its clips; the rest is left to the user",
              altE.Where(x => x.Auto.Use == "source").All(x => x.Auto.Clips.All(c => System.Text.RegularExpressions.Regex.IsMatch(c.Source, "^9abc01_atk_(5|2)"))) + " " +
              (altE.Count(x => x.Auto.Use == "source") > 2) + " " + string.Join(",", altE.Where(x => x.Auto.Use == "base").Select(x => x.Auto.Level).Distinct()), "True True choose");
        sp.Mapping.Select("main");
        Check("sets: the main set leaves out its excepted clip (2L)", sp.AllSlots().Select(x => sp.Mapping.Slot(x.Folder, x.Key)).Count(x => x != null && x.Auto != null && x.Auto.Clips.Any(c => c.Source == "9abc01_atk_2l")), 0);
        Check("sets: the summary has each set's counts and moves",
              MappingSummary.Text(sp, Path.Combine(fx, "out", "x.mapping.json"), "test").Split('\n').Count(l => l.StartsWith("Alt: From your clips") || l.StartsWith("Off: From your clips") || l.StartsWith("  Alt: ")), 3);
        // a set drawn by the clips' PRM entry names (the sidecar's rate sets), as Yuya's Stand-on set is
        var prm = new MapRules.RuleSet { Id = "prm", OnlyPrm = new System.Text.RegularExpressions.Regex("^PL_ANM_ATK_5[LM]$"), ChooseRest = true };
        Check("sets: a set's clips by PRM entry (only_prm / except_prm): any entry of the clip counts",
              prm.Draws("spa_05", new[] { "PL_ANM_SPA_S_10", "PL_ANM_ATK_5L" }) + " " + prm.Draws("atk_5l", new[] { "PL_ANM_ATK_5H" }) + " " + prm.Draws("atk_5l", null) + " " +
              new MapRules.RuleSet { ExceptPrm = new System.Text.RegularExpressions.Regex("_S_") }.Draws("spa_05", new[] { "PL_ANM_SPA_S_10" }) + " " +
              new MapRules.RuleSet { Only = new System.Text.RegularExpressions.Regex("^spa_09$"), OnlyPrm = new System.Text.RegularExpressions.Regex("_S_") }.Draws("spa_09", null),
              "True False False False True");
        var factsP = AutoMap.Facts(sp, over);
        Check("sets: a clip's facts hold its PRM entry names", string.Join(",", factsP.First(x => x.Name == "atk_5h").Entries), "PL_ANM_ATK_5H");
        over.Sets.Add(prm);
        var prmS = AutoMap.Suggest(over, factsP, sp.AllSlots(), "prm");
        Check("sets: a set by PRM entry suggests only its clips",
              string.Join(",", prmS.Where(x => x.Use == "source").SelectMany(x => x.Pieces).Select(x => x.Name).Distinct().OrderBy(x => x, StringComparer.Ordinal)), "atk_5l,atk_5m");
        over.Sets.Remove(prm);
        Check("override: LoadResolved puts it on top of the file it extends", string.Join(",", MapRules.LoadResolved(Path.Combine(d, "asbr_test.json")).Applied), "asbr_test");
        string lone = Path.Combine(fx, "rules_lone_cs");
        Directory.CreateDirectory(lone);
        File.Copy(Path.Combine(d, "asbr_test.json"), Path.Combine(lone, "asbr_test.json"), true);
        string err = "";
        try { MapRules.LoadResolved(Path.Combine(lone, "asbr_test.json")); } catch (JsonException e) { err = e.Message; }
        Check("override: one whose base is missing is refused", err, "rules asbr_test extends \"asbr\", which isn't in its folder");
    }

    // ------------------------------------------------------------ (v0.5.1) slot parts: a Stand's clips, a borrowed move
    static Project StandProject(string fx, out MapRules rules)
    {
        var p = new Project();
        string fighter = Path.Combine(fx, "base", "testbase");
        string model, motion, script;
        BaseFighter.Guess(fighter, out model, out motion, out script);
        p.SetBase(fighter, model, motion, script);
        string anims = Path.Combine(fx, "stand_like", "anims");
        p.AddFolder(anims);
        rules = MapRules.LoadResolved(Path.Combine(fx, "stand_like", "rules", "stand_test.json"));
        p.AddPartFolders(rules, anims);
        return p;
    }

    static void PartChecks(string fx)
    {
        MapRules rules;
        var p = StandProject(fx, out rules);
        Check("parts: the rules' part (id, label, folder)", string.Join(",", rules.Parts.Select(x => x.Id + "=" + x.Label + "@" + x.Folder)), "stand=The Stand@../stand/anims");
        Check("parts: its clips loaded from its own folder (AddPartFolders), once", p.Mapping.Sources.Count + " " + p.AddPartFolders(rules, Path.Combine(fx, "stand_like", "anims")), "9 0");
        Check("parts: its model (the Stand's, found next to its clips)", Path.GetFileName(Path.GetDirectoryName(p.PartModel(rules, "stand"))) + "/" + Path.GetFileName(p.PartModel(rules, "stand")), "stand/model.fbx");
        var facts = AutoMap.Facts(p, rules);
        Check("parts: its clips are their own kind in the gallery", string.Join(",", facts.Where(f => f.Kind == "part").Select(f => f.Raw + ":" + f.KindLabel)),
              "9xyz01_atk_s_5l:The Stand,9xyz01_atk_s_8l:The Stand,9xyz01_atk_s_8m:The Stand,9xyz01_spa_05:The Stand");
        Check("parts: Stand Rush windows read from a rate set (stand_rush)", string.Join(";", p.RateSets("9abc01_spa_05").Select(r => r.Entry + "=" + string.Join(",", r.StandRush.Select(w => w[0] + "-" + w[1])))),
              "PL_ANM_SPA_S_10=5-10;PL_ANM_SPA_S_15=");
        var slots = p.AllSlots();
        var sugs = AutoMap.Suggest(rules, facts, slots, "stand_on");
        Func<string, Suggestion> sg = k => sugs.First(x => x.Slot.Key == k);
        Check("parts: a pick by PRM entry with the Stand's clip of that entry", sg("C00Attack11").ToString(),
              "body/C00Attack11 <- 9abc01_atk_s_5l as PL_ANM_ATK_S_5L with The Stand: 9xyz01_atk_s_5l [high 1.00] Stand 5L: the Stand-on jab is 5L → jab 1");
        Check("parts: one clip, another entry: the Stand's clip of that entry", sg("C05AttackAirN").ToString(),
              "body/C05AttackAirN <- 9abc01_atk_s_8l as PL_ANM_ATK_S_8M with The Stand: 9xyz01_atk_s_8m [high 1.00] Stand j.L / M / H: the Stand-on neutral air is JM → neutral air");
        Check("parts: a held pose with a borrowed move, left to the user (choose, with a clip for now)", sg("C03AttackS4S").ToString(),
              "body/C03AttackS4S <- 9abc01_atk_s_8l (frame 9 held) with The Stand: borrowed AttackS3S from testbase [choose 1.00] you choose forward smash: the character holds a pose meanwhile; for now Stand j.L / M / H: the Stand does testbase's forward tilt → forward smash");
        Check("parts: part clips are never suggested on their own (the main set)", AutoMap.Suggest(rules, facts, slots).Where(x => x.Use == "source").SelectMany(x => x.Pieces).Count(x => x.Raw.StartsWith("9xyz01")), 0);
        p.Mapping.Select(p.Mapping.AddSet("Stand on").Id);
        AutoMap.Record(p, rules, sugs);
        Func<string, SlotInfo> slot = k => slots.First(x => x.Key == k);
        var aj = p.Entry(slot("C00Attack11"), false).Auto;
        Check("parts: recorded: the entry, the part's pieces and its rates' entry", aj.Entry + " " + aj.Parts.Count + " " + aj.Parts[0].Id + " " + aj.Parts[0].Pieces[0].Source + " " + aj.Parts[0].RatesFrom,
              "PL_ANM_ATK_S_5L 1 stand 9xyz01_atk_s_5l PL_ANM_ATK_S_5L");
        var a4 = p.Entry(slot("C03AttackS4S"), false).Auto;
        Check("parts: recorded: the held frame, the borrow (no fighter yet; the part's model filled in)",
              a4.Hold + " " + a4.Level + " " + (a4.Parts[0].Borrow.Fighter == null) + " " + a4.Parts[0].Borrow.Hint + " " + a4.Parts[0].Borrow.Script + " " + Path.GetFileName(a4.Parts[0].Borrow.Model),
              "9 choose True testbase AttackS3S model.fbx");
        AutoMap.Accept(p, slot("C05AttackAirN"));
        var en = p.Mapping.Slot("body", "C05AttackAirN");
        Check("parts: Accept: the clip with the picked entry's rates, the part kept", en.Use + " " + en.RatesFrom + " " + string.Join(",", en.Rates.Select(r => r.From + ":" + r.Rate.ToString(IC))) + " " + en.Parts[0].Pieces[0].Source,
              "source PL_ANM_ATK_S_8M 0:0.5 9xyz01_atk_s_8m");
        int partN = p.PartFrames(en.Parts[0]);
        Check("parts: a clip part's game frames (its own clip at its rates)", partN, p.Timing(p.PartEntry(en.Parts[0]), null).Total);
        // the held pose: as long as the borrowed move (until it is chosen: the Smash 4 move)
        AutoMap.Accept(p, slot("C03AttackS4S"));
        var e4 = p.Mapping.Slot("body", "C03AttackS4S");
        Check("parts: Accept a held pose: one frame, held as long as the Smash 4 move while the borrow has no fighter",
              e4.Pieces.Count + " " + e4.Pieces[0].First + "-" + e4.Pieces[0].Last + " " + p.Timing(e4, null).Total + " " + p.PartFrames(e4.Parts[0]), "1 9-9 " + p.Base.GameFrames(slot("C03AttackS4S")) + " -1");
        var pt = e4.Parts[0];
        string why = p.SetBorrowFighter(pt, Path.Combine(fx, "nowhere"));
        True("parts: borrow from a folder that isn't a fighter: refused, why", why != null && why.StartsWith("that folder can't be read as a Smash 4 fighter"), why ?? "null");
        why = p.SetBorrowFighter(pt, Path.Combine(fx, "base", "testbase"));
        Check("parts: borrow from testbase: its motion found by the script name, bones suggested", (why ?? "null") + " " + pt.Borrow.Motion + " " + (pt.Borrow.Bones.Count(kv => kv.Value.Action == "map") >= 3),
              "null body/C01AttackS3S True");
        p.SyncHold(e4, slot("C03AttackS4S"));
        int s3 = p.Base.GameFrames(slot("C01AttackS3S"));
        Check("parts: the held pose now lasts as long as the borrowed move", p.PartFrames(pt) + " " + p.Timing(e4, null).Total, s3 + " " + s3);
        // the borrowed move's hitboxes on the part's bones: the capsule from LShoulderJ (offset 0) starts at the part bone mapped to it
        foreach (var k in pt.Borrow.Bones.Where(kv => kv.Value.Action == "map" && kv.Value.To == "LShoulderJ").Select(kv => kv.Key).ToList()) pt.Borrow.Bones.Remove(k);
        pt.Borrow.Bones["arm"] = new BoneEntry { Action = "map", To = "LShoulderJ", By = "user" };
        var r5 = new RScene();
        p.AddParts(r5, e4, 4);
        var skel = r5.Skeletons.FirstOrDefault(x => x.Color == Color.MediumPurple);
        var cap = r5.Hitboxes.FirstOrDefault(h => h.Shape == "capsule");
        True("parts: a borrowed move: the part's model posed, its purple skeleton, the fighter's hitboxes", r5.Meshes.Count > 0 && skel != null && cap != null && r5.Hitboxes.Count == 2,
             r5.Meshes.Count + " " + (skel != null) + " " + r5.Hitboxes.Count + " " + string.Join(" | ", r5.Notes));
        if (skel != null && cap != null)
        {
            int ui = Array.IndexOf(skel.Names, "arm");
            var at = new Vec3(skel.Pos[3 * ui], skel.Pos[3 * ui + 1], skel.Pos[3 * ui + 2]);
            double d = (cap.A - at).Length;
            True("parts: the hitbox on LShoulderJ sits on the part's bone mapped to it (" + d.ToString("0.####", IC) + ")", d < 1e-3, cap.A + " vs " + at);
        }
        Check("parts: a borrowed move's note", r5.Notes.Any(n => n.StartsWith("The Stand: testbase's AttackS3S (")), true);
        var r0 = new RScene();
        p.AddParts(r0, e4, 20);
        Check("parts: no hitboxes off the hit frames", r0.Hitboxes.Count, 0);
        // a clip part: its own clip at the slot's game frame, its own hitboxes
        AutoMap.Accept(p, slot("C00Attack11"));
        var ej = p.Mapping.Slot("body", "C00Attack11");
        var rj = new RScene();
        p.AddParts(rj, ej, 10);
        True("parts: a clip part at a hit frame: its model, purple skeleton, hitbox, note", rj.Meshes.Count > 0 && rj.Skeletons.Any(x => x.Color == Color.MediumPurple) && rj.Hitboxes.Count == 1 &&
             rj.Notes.Contains("The Stand: 9xyz01_atk_s_5l (PL_ANM_ATK_S_5L)"), rj.Meshes.Count + " " + rj.Hitboxes.Count + " " + string.Join(" | ", rj.Notes));
        Check("parts: the view fits both (FitKey names the part)", rj.FitKey.Contains("|part:The Stand:9xyz01_atk_s_5l"), true);
        // the summary
        string sum = MappingSummary.Text(p, Path.Combine(fx, "out", "stand.mapping.json"), "test");
        True("parts: the summary names the entry and the parts", sum.Contains("as PL_ANM_ATK_S_8M") && sum.Contains("with The Stand: 9xyz01_atk_s_8m") && sum.Contains("borrowed AttackS3S from fighter/testbase (body/C01AttackS3S)"), sum);
        // the file: saved and read back (paths relative to the mapping)
        Directory.CreateDirectory(Path.Combine(fx, "out"));
        string mp = Path.Combine(fx, "out", "stand.mapping.json");
        p.Save(mp);
        string text = File.ReadAllText(mp);
        True("parts: the mapping file holds the parts (relative paths)", text.Contains("\"parts\": [") && text.Contains("\"borrow\": {") && text.Contains("\"fighter\": \"../base/testbase\"") &&
             text.Contains("\"rates_from\": \"PL_ANM_ATK_S_5L\"") && text.Contains("\"hold_frame\": 9"), text.Length > 400 ? text.Substring(0, 400) : text);
        var q = Project.Open(mp);
        q.Mapping.Select("stand_on");
        var q4 = q.Mapping.Slot("body", "C03AttackS4S");
        Check("parts: read back: the borrow (fighter, motion, the user's bone), the hold, the auto's parts",
              Path.GetFileName(q4.Parts[0].Borrow.Fighter) + " " + q4.Parts[0].Borrow.Motion + " " + q4.Parts[0].Borrow.Bones["arm"].To + "/" + q4.Parts[0].Borrow.Bones["arm"].By + " " +
              q4.Hold + " " + q4.Auto.Parts.Count + " " + q4.Auto.Hold, "testbase body/C01AttackS3S LShoulderJ/user " + e4.Hold + " 1 9");
        Check("parts: read back: written again the same", q.Mapping.ToJson(mp), p.Mapping.ToJson(mp));
        // the gallery's "use as": held / looped keep the parts
        AutoMap.UseClip(p, slot("C05AttackAirN"), "9abc01_atk_s_8l", p.Mapping.Source("9abc01_atk_s_8l").Clips[0].Name, "hold", 3);
        Check("parts: use a clip held (frame 3): the part kept, as long as it", en.Pieces.Count + " " + en.Pieces[0].First + "-" + en.Pieces[0].Last + " " + en.Parts.Count + " " + p.Timing(en, null).Total, "1 3-3 1 " + partN);
        AutoMap.UseClip(p, slot("C05AttackAirN"), "9abc01_atk_s_5l", p.Mapping.Source("9abc01_atk_s_5l").Clips[0].Name, "loop", 0);
        int one = p.Timing(new SlotEntry { Use = "source", Pieces = { new Piece { Source = "9abc01_atk_s_5l", Clip = en.Pieces[0].Clip, First = 0, Last = en.Pieces[0].Last } } }, null).Total;
        Check("parts: use a clip looped: again and again until the part ends", en.Pieces.Count + " " + (p.Timing(en, null).Total >= partN) + " " + (p.Timing(en, null).Total - one < partN), (partN + one - 1) / one + " True True");
        AutoMap.KeepBase(p, slot("C05AttackAirN"));
        Check("parts: keep the Smash 4 move: no parts", en.Parts.Count, 0);
        // the skeleton map's choices
        Check("parts: the borrowed parts (for the skeleton map's Map for:)", string.Join(",", p.BorrowParts().Select(kv => kv.Key + ":" + kv.Value.Label)), "body/C03AttackS4S:The Stand");
    }

    // ------------------------------------------------------------ (v0.5.2) two forms: pair maps, inherit, for_now, a pick's parts
    static Project FormsProject(string fx, out MapRules rules)
    {
        var p = new Project();
        string fighter = Path.Combine(fx, "base", "testbase");
        string model, motion, script;
        BaseFighter.Guess(fighter, out model, out motion, out script);
        p.SetBase(fighter, model, motion, script);
        string anims = Path.Combine(fx, "stand_forms", "anims");
        p.AddFolder(anims);
        rules = MapRules.LoadResolved(Path.Combine(fx, "stand_forms", "rules", "stand_forms.json"));
        p.AddPartFolders(rules, anims);
        return p;
    }

    static void FormsChecks(string fx)
    {
        MapRules rules;
        var p = FormsProject(fx, out rules);
        var def = rules.Parts[0];
        Check("forms: the part's entry map and name map", def.PairEntry.Count + " " + def.PairEntry[0].Key + " => " + def.PairEntry[0].Value + " | " + def.Pair.Count + " " + def.Pair[0].Key + " => " + def.Pair[0].Value,
              "1 ^PL_ANM_(BAS|GRD)_(.*)$ => PL_ANM_$1_S_$2 | 1 ^(bas|grd)_(.*)$ => $1_s_$2");
        Check("forms: the sets' inherit and inherit_slots", string.Join(",", rules.Sets.Select(x => x.Id + ":" + (x.Inherit ?? "-") + ":" + (x.InheritSlots == null ? "-" : x.InheritSlots.ToString()))),
              "main:-:-,stand_on:main:-,half:stand_on:^Damage");
        Check("forms: a choose's for_now, a pick's own parts", string.Join(",", rules.SetRules("stand_on").Chooses.Select(x => x.ForNow ?? "-")) + " " +
              string.Join(",", rules.Picks.Where(x => x.PartIds.Count > 0).Select(x => x.Slots + "=" + string.Join("+", x.PartIds))), "main,- SpecialN=stand");
        var facts = AutoMap.Facts(p, rules);
        var pc = facts.Where(f => f.Kind == "part").ToList();
        Func<string, string[], string> pr = (name, ent) =>
        {
            var h = AutoMap.PairPart(rules, def, pc, ent, facts.First(f => f.Name == name && f.Kind != "part"));
            return h == null ? "none" : h.Value.Key.Raw + " " + (h.Value.Value ?? "null");
        };
        Check("pair: the same entry first", pr("bas_nut", new[] { "PL_ANM_NUT", "PL_ANM_BAS_NUT" }), "9uvw01_bas_s_nut PL_ANM_NUT");
        Check("pair: by the entry map", pr("bas_jump_front", new[] { "PL_ANM_BAS_JUMP_FRONT" }), "9uvw01_bas_s_jump_front PL_ANM_BAS_S_JUMP_FRONT");
        Check("pair: the entry map wins over the name map", pr("bas_jump_lp", new[] { "PL_ANM_BAS_FALL" }), "9uvw01_bas_s_fall PL_ANM_BAS_S_FALL");
        Check("pair: by the name map when no entry pairs it (no rates)", pr("grd_nut_lp", new[] { "PL_ANM_GRD_NUT_LP" }), "9uvw01_grd_s_nut_lp null");
        Check("pair: the name map alone (no entries)", pr("bas_jump_lp", new string[0]), "9uvw01_bas_s_jump_lp null");
        Check("pair: nothing pairs a clip neither map reaches", pr("dmg_nut_jl", new[] { "PL_ANM_DMG_NUT_JL" }), "none");
        var slots = p.AllSlots();
        Func<string, string, Suggestion> sg = (set, k) => AutoMap.Suggest(rules, facts, slots, set).First(x => x.Slot.Folder == "body" && x.Slot.Key == k);
        Check("forms: the main set's pick with its own part", sg(null, "D00SpecialN").ToString(),
              "body/D00SpecialN <- 9def01_spa_04 as PL_ANM_SPA_04 with The Stand: 9uvw01_spa_04 [high 1.00] special 4: the Stand-off neutral special, with the Stand → neutral special");
        Check("forms: no other main-set slot has a part", AutoMap.Suggest(rules, facts, slots).Count(x => x.Parts.Count > 0), 1);
        Check("forms: a Stand-on pick paired by the entry map", sg("stand_on", "A04Fall").ToString(),
              "body/A04Fall <- 9def01_bas_jump_lp with The Stand: 9uvw01_bas_s_fall [high 0.85] falling: the Stand-on fall, with the Stand → fall");
        Check("forms: a Stand-on pick paired by the name map", sg("stand_on", "B00Guard").ToString(),
              "body/B00Guard <- 9def01_grd_nut_lp with The Stand: 9uvw01_grd_s_nut_lp [high 1.00] guard: the Stand-on shield, with the Stand → shield");
        Check("forms: for_now: you choose, the other set's clip for now with this set's part", sg("stand_on", "A01WalkSlow").ToString(),
              "body/A01WalkSlow <- 9def01_bas_walk_front with The Stand: 9uvw01_bas_s_walk_front [choose 0.75] you choose walk (slow): yours to pick; for now as in Stand off: walk: walking forward → walk (slow)");
        var esc = sg("stand_on", "B02EscapeF");
        Check("forms: inherited (the rest)", esc.ToString() + " | " + esc.Inherit + " " + esc.InheritLabel,
              "body/B02EscapeF <- (same as Stand off) (keep the base) [keep 0.00] no clip looks like roll forward: keep the base's own animation | main Stand off");
        Check("forms: a chain (Half -> Stand on -> main), only Half's inherit_slots", sg("half", "F00DamageHi1").ToString() + " | " +
              AutoMap.Suggest(rules, facts, slots, "half").Count(x => x.Inherit != null),
              "body/F00DamageHi1 <- (same as Stand on) 9def01_dmg_nut_jl [high 0.85] hit high: hurt, high and light → hurt (high) | 1");
        // recorded: the inherited slots decided at once (use "inherit", accepted), the rest suggested
        AutoMap.SuggestAll(p, rules, facts);
        Check("forms: the sets made from the rules", string.Join(",", p.Mapping.Sets.Select(x => x.Id + "=" + x.Shown)), "main=Stand off,stand_on=Stand on,half=Half");
        p.Mapping.Select("stand_on");
        var e = p.Mapping.Slot("body", "B02EscapeF");
        Check("forms: recorded: an inherited slot is decided (use inherit, accepted)", e.Use + " " + e.Inherit + " " + e.Auto.Status + " " + e.Auto.Inherit + " " + e.Pieces.Count, "inherit main accepted main 0");
        var w = p.Mapping.Slot("body", "A00Wait1");
        Check("forms: recorded: a pick waits for the user", (w.Use ?? "null") + " " + w.Auto.Status + " " + w.Auto.Parts.Count + " " + w.Auto.Parts[0].Pieces[0].Source, "null suggested 1 9uvw01_bas_s_nut");
        var c = p.Counts();
        Check("forms: Counts / Inherited (Stand on): inherited slots are neither source, kept nor undecided", string.Join(" ", c) + " " + p.Inherited(), "0 0 14 25 11");
        p.Mapping.Select("half");
        Check("forms: Counts / Inherited (Half)", string.Join(" ", p.Counts()) + " " + p.Inherited(), "0 0 24 25 1");
        var main = p.Mapping.Set("main");
        Check("forms: Resolve follows the chain to main's entry", ReferenceEquals(p.Mapping.Resolve("body", "F00DamageHi1"), main.Slots["body"]["F00DamageHi1"]), true);
        Check("forms: Resolve: a slot of its own is itself", ReferenceEquals(p.Mapping.Resolve("body", "A00Wait1"), p.Mapping.Slot("body", "A00Wait1")), true);
        Func<string, SlotInfo> slot = k => slots.First(x => x.Folder == "body" && x.Key == k);
        p.Mapping.Select("main");
        AutoMap.Accept(p, slot("F00DamageHi1"));
        AutoMap.Accept(p, slot("D00SpecialN"));
        var sp = p.Mapping.Slot("body", "D00SpecialN");
        Check("forms: Accept the main set's pick: its own part", sp.Use + " " + sp.RatesFrom + " " + sp.Parts.Count + " " + sp.Parts[0].Pieces[0].Source + " " + sp.Parts[0].RatesFrom,
              "source PL_ANM_SPA_04 1 9uvw01_spa_04 PL_ANM_SPA_04");
        p.Mapping.Select("half");
        var r = p.Mapping.Resolve("body", "F00DamageHi1");
        Check("forms: Half plays what main decided", r.Use + " " + r.Pieces[0].Source, "source 9def01_dmg_nut_jl");
        p.Mapping.Select("stand_on");
        AutoMap.Accept(p, slot("B02EscapeF"));
        Check("forms: Accept an inherited slot keeps it inherited", e.Use + " " + e.Inherit + " " + e.Auto.Status, "inherit main accepted");
        e.Use = "base";
        AutoMap.SuggestAll(p, rules, facts);
        Check("forms: suggesting again leaves a slot the user decided", e.Use + " " + e.Auto.Status, "base accepted");
        AutoMap.SuggestAll(p, rules, facts, true);
        Check("forms: suggesting again for every slot (all): inherited again", e.Use + " " + e.Inherit, "inherit main");
        Check("forms: no problems", string.Join(" | ", p.Check()), "");
        // problems: a loop, a set that isn't there
        var hesc = p.Mapping.Set("half").Slots["body"]["B02EscapeF"];
        AutoMap.SetInherit(hesc, "stand_on");
        e.Inherit = "half";
        Check("forms: a loop is a problem (both ends)", string.Join(" | ", p.Check()),
              "Stand on: body/B02EscapeF: the same as \"Half\", which leads back to it | Half: body/B02EscapeF: the same as \"Stand on\", which leads back to it");
        Check("forms: Resolve on a loop: null", p.Mapping.Resolve("body", "B02EscapeF") == null, true);
        e.Inherit = "nope";
        True("forms: a set that isn't there is a problem", p.Check().Contains("Stand on: body/B02EscapeF: the same as the move set \"nope\", which isn't there"), string.Join(" | ", p.Check()));
        e.Inherit = "main";
        hesc.Use = null; hesc.Inherit = null;
        // the summary
        string sum = MappingSummary.Text(p, Path.Combine(fx, "out", "stand_forms.mapping.json"), "test");
        True("forms: the summary counts and lists the inherited slots", sum.Contains("  Stand on: 0 from your clips, 0 keep the base fighter's animation, 11 the same as another set's (built once), 14 left undecided (of 25).") &&
             sum.Contains("Stand on: The same as another move set's (11; built once, with that set's):") &&
             sum.Contains("  body/F00DamageHi1 (hurt (high)): the same as Stand off (9def01_dmg_nut_jl 0-13)") &&
             sum.Contains("Half: The same as another move set's (1; built once, with that set's):"), sum);
        // the file: written, read back the same
        Directory.CreateDirectory(Path.Combine(fx, "out"));
        string mp = Path.Combine(fx, "out", "stand_forms.mapping.json");
        p.Save(mp);
        string text = File.ReadAllText(mp);
        True("forms: the file holds use inherit and the set", System.Text.RegularExpressions.Regex.IsMatch(text, "\"B02EscapeF\": \\{\\s*\"name\": \"EscapeF\",\\s*\"use\": \"inherit\",[^}]*\"inherit\": \"main\""), text.Length > 300 ? text.Substring(0, 300) : text);
        var q = Project.Open(mp);
        Check("forms: read back: the inherited slot and its auto record",
              q.Mapping.Set("stand_on").Slots["body"]["B02EscapeF"].Use + " " + q.Mapping.Set("stand_on").Slots["body"]["B02EscapeF"].Inherit + " " +
              q.Mapping.Set("half").Slots["body"]["F00DamageHi1"].Inherit + " " + q.Mapping.Set("half").Slots["body"]["F00DamageHi1"].Auto.Inherit, "inherit main stand_on stand_on");
        Check("forms: read back: written again the same", q.Mapping.ToJson(mp), p.Mapping.ToJson(mp));
    }

    /// <summary>The real-files run: `automap FOLDER [base=FIGHTER] [rules=FILE] [slots=A,B,...] [set=ID]` prints every suggestion
    /// (one a line, as AutoMap.Report writes them; tools/moveset_automap.py prints the same).</summary>
    static int AutoMapRun(string[] a)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        Project.ModAnimNamesPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ModAnimNames.txt");
        Func<string, string> opt = k => a.Where(x => x.StartsWith(k + "=")).Select(x => x.Substring(k.Length + 1)).FirstOrDefault();
        var p = new Project();
        var sw = System.Diagnostics.Stopwatch.StartNew();
        p.AddFolder(a[0]);
        long load = sw.ElapsedMilliseconds;
        if (opt("base") != null)
        {
            string model, motion, script;
            BaseFighter.Guess(opt("base"), out model, out motion, out script);
            p.SetBase(opt("base"), model, motion, script);
        }
        var rules = opt("rules") != null ? MapRules.LoadResolved(opt("rules")) : AutoMap.RulesFor(p);
        if (rules == null) { Console.WriteLine("no rules fit"); return 1; }
        p.AddPartFolders(rules, a[0]);
        List<SlotInfo> slots;
        if (opt("slots") != null)
            slots = opt("slots").Split(',').Where(x => x.Length > 0).Select(x =>
            {
                string folder = x.Contains(":") ? x.Split(':')[0] : "body", scr = x.Contains(":") ? x.Split(':')[1] : x;
                return new SlotInfo { Folder = folder, Key = scr, Script = scr, Group = SlotGroups.Group(folder, scr) };
            }).ToList();
        else slots = p.AllSlots();
        sw.Restart();
        var sugs = AutoMap.Suggest(rules, AutoMap.Facts(p, rules), slots, opt("set"));
        Console.Error.WriteLine(string.Format("{0} sources read in {1} ms; suggested in {2} ms", p.Mapping.Sources.Count, load, sw.ElapsedMilliseconds));
        Console.Write(AutoMap.Report(sugs));
        return 0;
    }

    /// <summary>`friendlyshots CLIPS FIGHTER OUT [size=WxH] [slot=body/KEY] [frame=N] [clip=NAME] [prefix=NAME] [bones=1]`: the friendly pages on real files (local
    /// only): the four wizard steps, the review (one move), the gallery and its previews playing (a strip), the progress;
    /// and the gallery's speed (every card's picture, one card's loop).</summary>
    static int FriendlyShots(string[] a)
    {
        string clips = a[0], fighter = a[1], outDir = a[2];
        Func<string, string, string> opt = (k, d) => a.Where(x => x.StartsWith(k + "=")).Select(x => x.Substring(k.Length + 1)).FirstOrDefault() ?? d;
        var size = opt("size", "1600x1000").Split('x').Select(x => int.Parse(x, IC)).ToArray();
        string pre = opt("prefix", size[0] + "x" + size[1] + "_");
        Directory.CreateDirectory(outDir);
        var form = new MainForm { StartPosition = FormStartPosition.Manual, Location = new Point(0, 0) };
        form.ClientSize = new Size(size[0], size[1]);
        form.Show();
        Pump();
        var sw = System.Diagnostics.Stopwatch.StartNew();
        int n = form.StartPage.LoadClips(clips);
        Console.WriteLine("clips: " + n + " files read in " + sw.ElapsedMilliseconds + " ms; rules " + (form.Rules == null ? "none" : form.Rules.Name));
        Save(form, Path.Combine(outDir, pre + "wizard_1_clips.png"));
        sw.Restart();
        form.StartPage.LoadBase(fighter);
        form.StartPage.GoTo(1);
        Console.WriteLine("base: " + form.Project.Base.Name + " in " + sw.ElapsedMilliseconds + " ms");
        foreach (var kv in form.Project.BoneMap.Bones.Where(kv => kv.Value.Action == "map").OrderBy(kv => kv.Value.To, StringComparer.Ordinal))
            if (opt("bones", "") != "") Console.WriteLine("  bone " + kv.Key + " -> " + kv.Value.To + " (" + kv.Value.By + ")");
        Save(form, Path.Combine(outDir, pre + "wizard_2_base.png"));
        form.StartPage.GoTo(2);
        Save(form, Path.Combine(outDir, pre + "wizard_3_skeleton.png"));
        form.StartPage.GoTo(3);
        sw.Restart();
        form.RunAutoMap(true);
        Console.WriteLine("auto-map: " + sw.ElapsedMilliseconds + " ms");
        form.StartPage.Refresh2();
        Save(form, Path.Combine(outDir, pre + "wizard_4_suggest.png"));
        // the review: one move, at its first hit
        form.ShowPage(form.ReviewPage);
        var rv = form.ReviewPage;
        var slot = opt("slot", "body/C03AttackS4S");
        var s = form.Project.AllSlots().FirstOrDefault(x => x.Id == slot) ?? form.Project.AllSlots().First();
        rv.SelectSlot(s);
        rv.ShowGame(Math.Max(0, int.Parse(opt("frame", "12"), IC)));
        form.Thumbs.PumpAll();
        Save(form, Path.Combine(outDir, pre + "review.png"));
        // the gallery: every card's picture, then the selected card plays
        form.ShowPage(form.ClipsPage);
        var cp = form.ClipsPage;
        var gal = cp.Gallery;
        Pump();
        long r0 = form.Thumbs.Rendered; double ms0 = form.Thumbs.RenderMs;
        sw.Restart();
        foreach (var c in gal.Items) form.Thumbs.Want(ClipGallery.FrameKey(c, c.Poster, gal.ThumbSize), 5, gal, () => ThumbCache.ClipFrame(form.Project, c.Source, c.Clip, c.Poster, gal.ThumbSize, gal.ThumbSize, Color.White));
        form.Thumbs.PumpAll();
        Console.WriteLine(string.Format(IC, "gallery: {0} cards' pictures ({1} px) in {2} ms ({3:0.0} ms each, render only {4:0.0} ms); cache {5} pictures, {6:0.0} MB",
            gal.Items.Count, gal.ThumbSize, sw.ElapsedMilliseconds, sw.ElapsedMilliseconds / (double)Math.Max(1, gal.Items.Count),
            (form.Thumbs.RenderMs - ms0) / Math.Max(1, form.Thumbs.Rendered - r0), form.Thumbs.Count, form.Thumbs.Bytes / 1048576.0));
        var pick = opt("clip", "");
        int sel = gal.Items.FindIndex(c => c.Facts.Raw.EndsWith(pick.Length > 0 ? pick : "_atk_5h"));
        gal.SelectedIndex = sel >= 0 ? sel : 0;
        var card = gal.Selected;
        sw.Restart();
        foreach (var f in card.Samples) form.Thumbs.Want(ClipGallery.FrameKey(card, f, gal.ThumbSize), 0, gal, () => ThumbCache.ClipFrame(form.Project, card.Source, card.Clip, f, gal.ThumbSize, gal.ThumbSize, Color.White));
        form.Thumbs.PumpAll();
        Console.WriteLine("gallery: one card's loop (" + card.Samples.Length + " pictures of " + card.Facts.Frames + " frames) in " + sw.ElapsedMilliseconds + " ms");
        cp.Player.Show(card.Poster);
        Save(form, Path.Combine(outDir, pre + "gallery.png"));
        // the strip: the gallery's top row, every card playing, at 12 moments 0.1 s apart
        cp.PlayAll.Checked = true;
        var shots = new List<Bitmap>();
        for (int k = 0; k < 12; k++)
        {
            cp.Tick(k * 0.1);
            form.Thumbs.PumpAll();
            gal.Refresh();
            Pump();
            var r = gal.RectangleToScreen(new Rectangle(0, 0, Math.Min(gal.Width - gal.Bar.Width, 3 * (gal.CardW + 10) + 10), gal.CardH + 20));
            var bmp = new Bitmap(r.Width, r.Height);
            using (var g = Graphics.FromImage(bmp)) g.CopyFromScreen(r.Location, Point.Empty, r.Size);
            shots.Add(bmp);
        }
        using (var strip = new Bitmap(shots[0].Width, shots.Sum(b => b.Height)))
        {
            using (var g = Graphics.FromImage(strip)) { int y = 0; foreach (var b in shots) { g.DrawImageUnscaled(b, 0, y); y += b.Height; } }
            strip.Save(Path.Combine(outDir, pre + "gallery_strip.png"), System.Drawing.Imaging.ImageFormat.Png);
        }
        for (int k = 0; k < shots.Count; k++) { shots[k].Save(Path.Combine(outDir, pre + "gallery_frame" + k + ".png"), System.Drawing.Imaging.ImageFormat.Png); shots[k].Dispose(); }
        cp.PlayAll.Checked = false;
        // pick mode, then the progress
        cp.StartPick(s, null);
        Save(form, Path.Combine(outDir, pre + "gallery_pick.png"));
        cp.EndPick(false);
        int acc = AutoMap.AcceptAll(form.Project, "high");
        form.Changed("Accept all very likely");
        form.ShowPage(form.ProgressPage);
        Save(form, Path.Combine(outDir, pre + "progress.png"));
        Console.WriteLine("accepted " + acc + "; " + string.Join(" / ", form.Project.Counts()));
        // every other move set (a stance): its review (the same move) and its progress
        foreach (var ms in form.Project.Mapping.Sets.Skip(1).ToList())
        {
            form.SelectSet(ms.Id);
            form.ShowPage(form.ReviewPage);
            rv.SelectSlot(s);
            rv.ShowGame(Math.Max(0, int.Parse(opt("frame", "12"), IC)));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_review.png"));
            // (v0.5.1) set_slots=SCRIPT@FRAME,...: those moves' reviews too (a Stand-on move shows both characters), at that frame
            form.ShowPage(form.ReviewPage);
            form.Frozen = true;
            foreach (var item in opt("set_slots", "").Split(',').Where(x => x.Length > 0))
            {
                string scr = item.Split('@')[0];
                int fr = item.Contains("@") ? int.Parse(item.Split('@')[1], IC) : 12;
                var ss = form.Project.AllSlots().FirstOrDefault(x => x.Folder == "body" && x.Script == scr);
                if (ss == null) { Console.WriteLine("no move " + scr); continue; }
                rv.SelectSlot(ss);
                rv.ShowGame(fr);
                form.Thumbs.PumpAll();
                Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_review_" + scr + ".png"));
                Console.WriteLine("  " + scr + ": " + rv.ClipView.Caption.Text + " | " + string.Join(" | ", rv.ClipView.View.Scene.Notes) + " | hitboxes " + rv.ClipView.View.Scene.Hitboxes.Count);
            }
            // (v0.5.1) borrow=FIGHTER[@FRAME]: the move with a borrowed part borrows from that fighter; its review, its bone map
            if (opt("borrow", "") != "")
            {
                string bfolder = opt("borrow", "").Split('@')[0];
                int bfr = opt("borrow", "").Contains("@") ? int.Parse(opt("borrow", "").Split('@')[1], IC) : 12;
                var bs = form.Project.AllSlots().FirstOrDefault(x => { var be = form.Project.Mapping.Slot(x.Folder, x.Key); return be != null && be.Auto != null && be.Auto.Parts.Any(pp => pp.Borrow != null); });
                if (bs != null)
                {
                    rv.SelectSlot(bs);
                    rv.ShowGame(bfr);
                    Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_borrow_1_before.png"));
                    rv.DoBorrow(bfolder);
                    rv.ShowGame(bfr);
                    form.Thumbs.PumpAll();
                    Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_borrow_2_review.png"));
                    var bp = rv.BorrowPart();
                    Console.WriteLine("borrow: " + bs.Id + " <- " + bp.Borrow.Fighter + " " + bp.Borrow.Motion + ": " + bp.Borrow.Bones.Count(kv => kv.Value.Action == "map") + " bones mapped | " +
                                      string.Join(" | ", rv.ClipView.View.Scene.Notes) + " | hitboxes " + rv.ClipView.View.Scene.Hitboxes.Count);
                    foreach (var kv in bp.Borrow.Bones.Where(kv => kv.Value.Action == "map").OrderBy(kv => kv.Value.To, StringComparer.Ordinal))
                        if (opt("bones", "") != "") Console.WriteLine("  part bone " + kv.Key + " -> " + kv.Value.To + " (" + kv.Value.By + ")");
                    form.ShowBoneMapFor(bp);
                    Pump();
                    Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_borrow_3_skeleton.png"));
                    form.Advanced = false;
                }
                else Console.WriteLine("borrow: no move borrows one");
            }
            form.Frozen = false;
            form.ShowPage(form.ProgressPage);
            Save(form, Path.Combine(outDir, pre + "set_" + ms.Id + "_progress.png"));
            Console.WriteLine("move set " + ms.Id + " (" + ms.Label + "): " + string.Join(" / ", form.Project.Counts()));
        }
        Console.WriteLine(string.Format(IC, "thumbnails: {0} rendered in {1:0} ms ({2:0.0} ms each); {3} kept, {4:0.0} MB, {5} let go", form.Thumbs.Rendered, form.Thumbs.RenderMs,
                                        form.Thumbs.RenderMs / Math.Max(1, form.Thumbs.Rendered), form.Thumbs.Count, form.Thumbs.Bytes / 1048576.0, form.Thumbs.Evicted));
        form.Project.Dirty = false;
        form.Close();
        return 0;
    }

    static void HistoryChecks(string fx)
    {
        var p = AutoProject(fx);
        var h = new History(p.Snapshot, p.Restore);
        Check("undo: nothing to undo at the start", h.UndoCount + " " + h.Undo(), "0 False");
        var s = p.AllSlots().First(x => x.Key == "C00Attack11");
        p.Entry(s, true).Notes = "first";
        h.Note("note");
        p.Entry(s, true).Use = "base";
        h.Note("keep");
        Check("undo: two steps", h.UndoCount + " " + h.UndoLabel, "2 keep");
        h.Undo();
        Check("undo: back to before the last change", (p.Mapping.Slot("body", "C00Attack11").Use ?? "null") + " " + p.Mapping.Slot("body", "C00Attack11").Notes, "null first");
        h.Undo();
        Check("undo: and the one before (the slot empty again)", p.Mapping.Slot("body", "C00Attack11") == null || p.Mapping.Slot("body", "C00Attack11").IsEmpty, true);
        h.Redo();
        h.Redo();
        Check("redo: both back", p.Mapping.Slot("body", "C00Attack11").Use + " " + p.Mapping.Slot("body", "C00Attack11").Notes + " " + h.RedoCount, "base first 0");
        // a change that isn't noted yet is noted by Undo itself, then undone
        p.BoneMap.Bones["hip"] = new BoneEntry { Action = "map", To = "HipN", By = "user" };
        h.Undo();
        Check("undo: a change not yet noted (a bone) is the one undone", p.BoneMap.Bones.ContainsKey("hip") + " " + p.Mapping.Slot("body", "C00Attack11").Use, "False base");
        // coalescing: changes close together make one step
        var t = new DateTime(2026, 1, 1);
        h.Now = () => t;
        h.Coalesce = TimeSpan.FromMilliseconds(600);
        int before = h.UndoCount;
        foreach (var c in "abc") { p.Entry(s, true).Notes += c; h.Note(); t = t.AddMilliseconds(100); }
        Check("undo: typing (three changes 100 ms apart) is one step", h.UndoCount - before, 1);
        // undoing a removed source loads it again
        p.RemoveSource("9abc01_atk_5l");
        h.Note("remove");
        h.Undo();
        Check("undo: a removed source comes back with its clip", p.Mapping.Source("9abc01_atk_5l") != null && p.Clip("9abc01_atk_5l", "9abc01_atk_5l") != null, true);
        Check("undo: paths survive the snapshot", p.Mapping.Source("9abc01_atk_5l").File, Path.Combine(fx, "asbr_like", "anims", "9abc01_atk_5l.fbx"));
    }

    static void RateChecks(string fx)
    {
        // The worked example (docs/moveset-mapper.md "Timing"): a 10-frame clip at 30 fps, rates {0: 2.0, 3: 1.0, 5: 1.5}, as
        // Sm4shCommand's Hitbox Viewer counts frames: the frame shown starts at 0 and each game frame steps by fps / 60 x the
        // rate of the row the frame has reached (FRAME's 0.001 tolerance): 0.5 x 2 = 1 to frame 3, 0.5 from 3, 0.75 from 5;
        // the run ends on the game frame that reaches frame 9: 0 1 2 3 3.5 4 4.5 5 5.75 6.5 7.25 8 8.75 9 = 14 real frames.
        var e = Slot(0, 9);
        Rate(e, 0, 2.0); Rate(e, 3, 1.0); Rate(e, 5, 1.5);
        var t = SlotTiming.Of(e, null, p => 30);
        Check("timing: the natural length, the total", t.Natural + " " + t.Total, "14 14");
        Check("timing: the source frame each game frame shows", Fs(Enumerable.Range(0, 14).Select(g => t.At(g).ClipFrame)),
              "0 1 2 3 3.5 4 4.5 5 5.75 6.5 7.25 8 8.75 9");
        Check("timing: the real frame (1-based) each source frame 0-9 is first shown on", string.Join(" ", Enumerable.Range(0, 10).Select(j => t.RealFrameOf(j))),
              "1 2 3 4 6 8 10 11 12 14");
        Check("timing: the rate at game frames 0, 3, 7", F(t.At(0).Rate) + " " + F(t.At(3).Rate) + " " + F(t.At(7).Rate), "2 1 1.5");
        Check("timing: the first game frame showing source frames 0, 3, 5, 6, 9", string.Join(" ", new[] { 0, 3, 5, 6, 9 }.Select(j => t.GameFrameOf(j))), "0 3 7 9 13");
        // the same run by Sm4shCommand's own engine: the clip's speed as Set_Frame_Speed (FSM: fps / 60 x the rate) at the row's
        // frame (FRAME(from + 1): FRAME counts the animation frame + 1), run until the frame reaches the last
        {
            Func<uint, float[], SALT.Moveset.AnimCMD.ACMDCommand> cmd = (id, ps) => { var c = new SALT.Moveset.AnimCMD.ACMDCommand(id); foreach (var x in ps) c.Parameters.Add(x); return c; };
            BaseFighter.ReadCommandDefinitions();
            const uint FRAMEC = 0x42ACFE7D, FSM = 0xA546845C;
            var list = new List<SALT.Moveset.ICommand>();
            foreach (var r in e.Rates)
            {
                if (r.From > 0) list.Add(cmd(FRAMEC, new[] { (float)(r.From + 1) }));
                list.Add(cmd(FSM, new[] { (float)(30 / 60.0 * r.Rate) }));
            }
            var run = new Sm4shCommand.Viewer.HitboxRunner { ConditionsTrue = true, UseFrameSpeed = true }.Run(list, 100);
            int end = run.FindIndex(x => x.AnimFrame >= 9 - 1e-6);
            Check("timing: the worked example = Sm4shCommand's HitboxRunner with FSM 1 / FRAME(4) FSM 0.5 / FRAME(6) FSM 0.75 (every frame, the count)",
                  Fs(run.Take(end + 1).Select(x => (double)Math.Min(9, x.AnimFrame))) + " | " + (end + 1),
                  Fs(Enumerable.Range(0, t.Length).Select(g => t.At(g).ClipFrame)) + " | " + t.Length);
            // a typed real frame and back: each real frame r -> its source frame -> the first real frame showing it (<= r; = r where a frame starts)
            var typed = Enumerable.Range(1, t.Length).Select(r => t.RealFrameOf(t.At(r - 1).Joined)).ToList();
            True("timing: a typed real frame -> its frame -> back: the first real frame showing it (every r)",
                 typed.Select((x, i) => x <= i + 1 && t.At(x - 1).Joined <= t.At(i).Joined + 1e-9).All(x => x), string.Join(" ", typed));
            // (frames 6 and 7 are passed in mid-step at x1.5: 5.75, 6.5, 7.25: the first real frame to reach them shows 6.5, 7.25)
            Check("timing: typed source frames 0-9 -> real frame -> the frame shown there", string.Join(" ", Enumerable.Range(0, 10).Select(j => F(t.At(t.RealFrameOf(j) - 1).ClipFrame))),
                  "0 1 2 3 4 5 6.5 7.25 8 9");
            // a rate change in mid-frame: from frame 4 while the frame steps 0.75 (3, 3.75, 4.5: the new rate from 4.5 on)
            var mid = Slot(0, 9);
            Rate(mid, 0, 1.5); Rate(mid, 4, 3);
            var tm = SlotTiming.Of(mid, null, p => 30);
            var list2 = new List<SALT.Moveset.ICommand> { cmd(FSM, new[] { 0.75f }), cmd(FRAMEC, new[] { 5f }), cmd(FSM, new[] { 1.5f }) };
            var run2 = new Sm4shCommand.Viewer.HitboxRunner { ConditionsTrue = true, UseFrameSpeed = true }.Run(list2, 100);
            int end2 = run2.FindIndex(x => x.AnimFrame >= 9 - 1e-4);
            Check("timing: a rate change in mid-frame (x1.5 = 0.75 a frame: 0 .. 3.75, 4.5, then 1.5 a frame) = the engine's",
                  Fs(Enumerable.Range(0, tm.Length).Select(g => tm.At(g).Joined)) + " | " + tm.Length,
                  Fs(run2.Take(end2 + 1).Select(x => (double)Math.Min(9, x.AnimFrame))) + " | " + (end2 + 1));
        }
        // an exact one: {0: 2, 3: 1, 5: 2} -> 0 1 2 3 3.5 4 4.5 5 6 7 8 9 = 12
        var ex = Slot(0, 9);
        Rate(ex, 0, 2); Rate(ex, 3, 1); Rate(ex, 5, 2);
        Check("timing: {0: 2, 3: 1, 5: 2} at 30 fps = 12 game frames", SlotTiming.Of(ex, null, p => 30).Total, 12);
        Check("timing: no rates: a 30 fps clip of 10 frames is 19 real frames (frame 9 reached on the 19th), a 60 fps one 10", SlotTiming.Of(Slot(0, 9), null, p => 30).Total + " " +
              SlotTiming.Of(Slot(0, 9), null, p => 60).Total + " " + Slot(0, 9).ResultFrames(null), "19 10 10");
        // a fixed length: the least factor k on every rate whose run reaches the last frame by then; the hold after it
        e.Length = "frames"; e.LengthFrames = 7; e.Hold = 2;
        t = SlotTiming.Of(e, null, p => 30);
        Check("timing: length 7 + hold 2: total, the last frame reached on game frame 6 (not 5), held after",
              t.Total + " " + (t.At(5).ClipFrame < 9) + " " + F(t.At(6).ClipFrame) + " " + F(t.At(7).ClipFrame) + (t.At(7).Held ? " held" : "") + " " + F(t.At(8).ClipFrame), "9 True 9 9 held 9");
        Console.WriteLine("     length 7: k " + F(t.Scale) + ", frames " + Fs(Enumerable.Range(0, 7).Select(g => t.At(g).ClipFrame)));
        e.Length = "base"; e.Hold = 0;
        t = SlotTiming.Of(e, 20, p => 30);
        Check("timing: the base's 20 frames: the length, the last frame first on game frame 19", t.Total + " " + (t.At(18).ClipFrame < 9) + " " + F(t.At(19).ClipFrame), "20 True 9");
        Console.WriteLine("     base 20: k " + F(t.Scale) + ", game frame 10 -> " + F(t.At(10).ClipFrame));
        // two pieces joined: frames 2-5 of a 30 fps clip, then 10-12 of a 60 fps one; the joined frames 2 .. 8 (the second
        // piece's 10 is joined 6); {2: 1, 6: 2}: 0.5 a frame to joined 6 (8 frames), then 2: 6 -> 8: 10 real frames
        var j = Slot(2, 5, 10, 12);
        Rate(j, 2, 1); Rate(j, 6, 2);
        t = SlotTiming.Of(j, null, p => p.Source == "s0" ? 30 : 60);
        double cf;
        int pi = t.PieceAt(7, out cf);
        Check("timing: joined pieces (J0, N, total)", t.J0 + " " + t.N + " " + t.Total, "2 7 10");
        Check("timing: game frames 7, 8, 9 -> (piece, clip frame)", string.Join(" ", new[] { 7, 8, 9 }.Select(g => t.At(g).Piece + ":" + F(t.At(g).ClipFrame))), "0:5 1:10 1:12");   // g 7: 3.5 is in frame 5, the first piece's last: no blend into the next clip
        Check("timing: joined 7 is the second clip's frame 11; and back", pi + ":" + F(cf) + " " + F(t.JoinedOf(1, 11)), "1:11 7");
        // rows out of order / out of range / rate 0
        var bad = Slot(0, 9);
        Rate(bad, 0, 0); Rate(bad, 12, 1); Rate(bad, 4, 1); Rate(bad, 4, 2);
        Check("timing: bad rows found", Project.RateProblems(bad), new[] { "rate 0 from frame 0: must be more than 0", "rate from frame 12: outside the clips' frames 0 - 9",
              "rate from frame 4: after frame 12 (the rows go in increasing order)", "rate from frame 4: after frame 4 (the rows go in increasing order)" });

        // the rate data in a clip's sidecar (wave.json "rate_sets")
        var exp = Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["skinned"]);
        var p = new Project();
        p.AddSource(Path.Combine(fx, "skinned", "anims", "wave.fbx"));
        var sets = p.RateSets("wave");
        Check("rate data: the sets read (entry, rows, hits, hitboxes)", string.Join(" | ", sets.Select(x => x.Entry + " " + x.Rows.Count + " " + x.Hits.Count + " " + x.Hitboxes.Count)),
              "PL_ANM_WAVE_A 3 1 3 | PL_ANM_WAVE_B 2 1 0");
        Check("rate data: a set's label and name", sets[0].Label + " | " + sets[0], "wave_prm.xfbin | PL_ANM_WAVE_A (wave_prm.xfbin@wave_a 0x000100)");
        var w = new SlotEntry { Use = "source" };
        w.Pieces.Add(new Piece { Source = "wave", Clip = "Armature|Wave", First = 0, Last = 19 });
        Check("rate data: filled when the clip is added to a slot with no rates", p.PiecesChanged(w, false) + " " + w.RatesFrom + " | " + Rows(w),
              "True PL_ANM_WAVE_A | 0:2 (wave_prm.xfbin), 3:1 (wave_prm.xfbin), 5:1.5 (wave_prm.xfbin)");
        Check("rate data: 20 frames at 30 fps with them: 3 + 4 + 15 x 4/3 = 27 game frames", p.Timing(w, null).Total, 27);
        bool data = p.RatesAreData(w);
        w.Pieces[0].First = 4;
        p.PiecesChanged(w, data);
        Check("rate data: trimmed to 4 - 19: the row in effect at 4 starts there, earlier rows dropped", data + " | " + Rows(w), "True | 4:1 (wave_prm.xfbin), 5:1.5 (wave_prm.xfbin)");
        data = p.RatesAreData(w);
        w.Pieces[0].First = 0;
        w.Pieces[0].Last = 9;
        w.Pieces.Add(new Piece { Source = "wave", Clip = "Armature|Wave", First = 2, Last = 11 });
        p.PiecesChanged(w, data);
        Check("rate data: two clips: the second's rows moved to its place in the joined frames (its 2 is joined 10)", Rows(w).Replace(" (wave_prm.xfbin)", ""),
              "0:2, 3:1, 5:1.5, 10:2, 11:1, 13:1.5");
        Check("rate data: the joined rows pass the checks", Project.RateProblems(w), new string[0]);
        w.Pieces.RemoveAt(1);
        w.Pieces[0].Last = 19;
        p.FillRates(w, "PL_ANM_WAVE_B");
        Check("rate data: the other set picked", w.RatesFrom + " | " + Rows(w).Replace(" (wave_prm.xfbin)", ""), "PL_ANM_WAVE_B | 0:1, 10:3");
        Check("rate data: hits of the set in use", p.HitsFor(w, w.Pieces[0]).Select(h => F(h[0]) + "-" + F(h[1])), new[] { "12-14" });
        p.FillRates(w, null);
        w.Rates[1].Rate = 1.25;
        w.Rates[1].Origin = null;
        data = p.RatesAreData(w);
        w.Pieces[0].First = 1;
        Check("rate data: the user's edit is never overwritten (a trim after it)", data + " " + p.PiecesChanged(w, data) + " | " + Rows(w),
              "False False | 0:2 (wave_prm.xfbin), 3:1.25, 5:1.5 (wave_prm.xfbin)");
        w.Pieces[0].First = 0;
        w.Rates.RemoveAt(2);
        w.Rates[1].Origin = "wave_prm.xfbin";
        w.Rates[1].Rate = 1;
        Check("rate data: a removed row is an edit too", p.RatesAreData(w), false);
        Check("rate data: 'Fill from the clip's data' brings the rows back on purpose", p.FillRates(w, w.RatesFrom) + " " + p.RatesAreData(w) + " | " + Rows(w).Replace(" (wave_prm.xfbin)", ""),
              "True True | 0:2, 3:1, 5:1.5");
        var none = new SlotEntry { Use = "source", RatesFrom = "" };
        none.Pieces.Add(new Piece { Source = "wave", Clip = "Armature|Wave", First = 0, Last = 19 });
        Check("rate data: 'none / manual' (rates_from \"\") is never filled", p.PiecesChanged(none, p.RatesAreData(none)) + " " + none.Rates.Count, "False 0");
        var plain = new Project();
        plain.AddSource(Path.Combine(fx, "clips", "walk.fbx"));
        var pw = new SlotEntry { Use = "source" };
        pw.Pieces.Add(new Piece { Source = "walk", Clip = "Armature|Walk", First = 0, Last = 23 });
        Check("rate data: a clip with no sidecar data: nothing filled, rate 1 (24 frames at 30 fps = 47 real frames: frame 23 reached on the 47th)", plain.PiecesChanged(pw, false) + " " + pw.Rates.Count + " " + (pw.RatesFrom ?? "null") + " " +
              plain.Timing(pw, null).Total, "False 0 null 47");

        // the hitboxes: where they are on frames 2, 4 and 6 of wave (the generator's own numbers)
        var at = Json.Obj(exp["hitboxes_at"]);
        foreach (var fr in new[] { 2, 4, 6 })
        {
            var want = Json.Obj(at[fr.ToString(IC)]);
            var got = p.SourceHitboxes("wave", "Armature|Wave", fr, sets[0].Hitboxes);
            Check("hitboxes: live on frame " + fr, got.Select(h => h.Label), want.Keys.OrderBy(k => k));
            double worst = 0;
            foreach (var h in got)
            {
                var wo = Json.Obj(want[h.Label]);
                var a = Json.List(wo["a"]).Select(x => Convert.ToDouble(x, IC)).ToArray();
                worst = Math.Max(worst, (h.A - new Vec3(a[0], a[1], a[2])).Length);
                var bl = Json.List(wo["b"]);
                if (bl != null) { var b = bl.Select(x => Convert.ToDouble(x, IC)).ToArray(); worst = Math.Max(worst, (h.B - new Vec3(b[0], b[1], b[2])).Length); }
            }
            True("hitboxes: on frame " + fr + " where the generator puts them (sphere, capsule in the arm's axes, box)", worst < 1e-3, "off by " + worst);
        }
        var shapes = p.SourceHitboxes("wave", "Armature|Wave", 4, sets[0].Hitboxes);
        Check("hitboxes: shapes and sizes", string.Join(" | ", shapes.Select(h => h.Shape + " " + F(h.Radius) + (h.Axes != null ? " half " + h.Half : ""))),
              "sphere 3 | capsule 1.5 | box 0 half (3, 4, 2)");
        True("hitboxes: coloured by group (the Hitbox Viewer's colours)", shapes.Select(h => h.Color.ToArgb()).SequenceEqual(new[] { 0, 1, 2 }.Select(i => RHitbox.ColorFor(i).ToArgb())));
        var missing = new List<string>();
        var hd = HitboxData.Read(Json.Obj(Json.Parse("{\"id\": 3, \"on\": \"Start\", \"off\": 2, \"bone\": \"no such bone\", \"offset\": [0, 0, 0], \"shape\": \"sphere\", \"radius\": 2}")));
        Check("hitboxes: a bone that isn't there is reported, Start = 0, on through the whole of frame off live", p.SourceHitboxes("wave", "Armature|Wave", 0, new[] { hd }, missing).Count + " " + string.Join(",", missing) + " " +
              hd.LiveAt(0) + " " + hd.LiveAt(1.5) + " " + hd.LiveAt(2) + " " + hd.LiveAt(2.5) + " " + hd.LiveAt(3), "0 no such bone True True True True False");

        // the mapping file: rows, their origin and rates_from round-trip; a file without them reads as rate 1
        var bp = BuildProject(fx);
        var se = bp.Mapping.Slot("body", "C00Attack11");
        se.Rates.Add(new RateRow { From = 0, Rate = 2 });
        se.Rates.Add(new RateRow { From = 10, Rate = 0.5, Origin = "a_prm.xfbin" });
        se.RatesFrom = "PL_ANM_TEST";
        string outDir = Path.Combine(fx, "out");
        string rp = Path.Combine(outDir, "rates.mapping.json");
        bp.Save(rp);
        string text = File.ReadAllText(rp);
        True("mapping: rates written after hold, with origin and rates_from", System.Text.RegularExpressions.Regex.IsMatch(text, "\"hold\": 0,\\s+\"rates\": \\[\\{\"from\": 0, \"rate\": 2\\}, \\{\"from\": 10, \"rate\": 0.5, \"origin\": \"a_prm.xfbin\"\\}\\],\\s+\"rates_from\": \"PL_ANM_TEST\""),
             text.Substring(Math.Max(0, text.IndexOf("C00Attack11")), 400));
        var back = Project.Open(rp);
        var be = back.Mapping.Slot("body", "C00Attack11");
        Check("mapping: rates read back", Rows(be) + " | " + be.RatesFrom, "0:2, 10:0.5 (a_prm.xfbin) | PL_ANM_TEST");
        string again = Path.Combine(outDir, "rates_again.mapping.json");
        back.Mapping.BoneMapPath = bp.Mapping.BoneMapPath;
        back.Save(again);
        Check("mapping: with rates, open + save gives the same text", File.ReadAllText(again), text);
        File.Delete(again);
        var old = Project.Open(Path.Combine(outDir, "testport.mapping.json"));
        var oe = old.Mapping.Slot("body", "C00Attack11");
        Check("mapping: an older file (no rates) reads as rate 1: 30 frames at 60 fps = 30 game frames", oe.Rates.Count + " " + (oe.RatesFrom ?? "null") + " " + old.Timing(oe, 20).Total, "0 null 30");
        Check("mapping: rate 1 everywhere (fixed length 45 + 3 held; 20 frames at 30 fps: 39 real frames)", old.Mapping.Slot("body", "C03AttackS4S").ResultFrames(45, old.FpsOf) + " " +
              old.Mapping.Slot("bodyresult", "J02Win1").ResultFrames(null, old.FpsOf), "48 39");
        se.Rates.Add(new RateRow { From = 40, Rate = -1 });
        Check("mapping: the app's check finds bad rows", bp.Check().Where(x => x.Contains("rate")), new[] { "body/C00Attack11: rate -1 from frame 40: must be more than 0",
              "body/C00Attack11: rate from frame 40: outside the clips' frames 0 - 29" });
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
        form.ShowPage(form.ProjectPage);       // (v0.5.0: the detailed tabs are behind "Advanced editing")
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

        form.ShowPage(form.SkeletonPage);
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

        form.ShowPage(form.MovesetPage);
        Pump();
        var mv = form.MovesetPage;
        int nodes = mv.Slots.Nodes.Cast<TreeNode>().Sum(g => g.Nodes.Count);
        // (v0.4.0) Sm4shCommand's order by default: ACMD (the body scripts by animation ID, motion.mtable's order, "0xB -
        // AttackS3S"; the ones it doesn't list after them), each other motion folder's
        Check("gui list: Sm4shCommand's order by default: the roots", mv.ListMode.SelectedItem + " | " + string.Join(" | ", mv.Slots.Nodes.Cast<TreeNode>().Select(n => n.Text)),
              "Sm4shCommand | ACMD  (0 / 19 decided) | ACMD (bodyentry)  (0 / 1 decided) | ACMD (bodyresult)  (0 / 3 decided) | ACMD (bodyroutemap)  (0 / 2 decided)");
        var acmdNodes = mv.Slots.Nodes[0].Nodes.Cast<TreeNode>().Select(n => n.Text.Split(new[] { "  " }, StringSplitOptions.None)[0]).ToList();
        Check("gui list: ACMD in motion.mtable's order, named as Sm4shCommand's tree names them, LightGet unlisted (last)",
              acmdNodes.Take(3).Concat(acmdNodes.Skip(10).Take(3)).Concat(new[] { acmdNodes.Last() }),
              new[] { "0x0 - Wait1 (idle)", "0x1 - Wait2 (idle 2)", "0x2 - WalkSlow (walk (slow))", "0xA - Attack11 (jab 1)", "0xB - AttackS3S (forward tilt)", "0xC - AttackS4S (forward smash)", "[unlisted] LightGet" });
        mv.Filter.Text = "0xb";
        Pump();
        Check("gui list: Find finds the animation ID", string.Join(" ", mv.Slots.Nodes.Cast<TreeNode>().SelectMany(g => g.Nodes.Cast<TreeNode>()).Select(n => ((SlotInfo)n.Tag).Key)), "C01AttackS3S");
        mv.Filter.Text = "";
        mv.ListMode.SelectedItem = MovesetPage.ListGroups;
        Pump();
        Check("gui: every slot in the list, in groups (List: groups)", nodes + " " + mv.Slots.Nodes.Count, "25 9");
        True("gui: slots named as Sm4shCommand names their scripts, undecided ones highlighted",
             mv.Slots.Nodes.Cast<TreeNode>().SelectMany(g => g.Nodes.Cast<TreeNode>()).All(n => n.BackColor == MovesetPage.UndecidedBack) &&
             mv.Slots.Nodes[0].Nodes[0].Text.StartsWith("Attack11 (jab 1)  [20f]"), mv.Slots.Nodes[0].Nodes[0].Text);
        True("gui: select C00Attack11", mv.SelectSlot("body", "C00Attack11"));
        var choice = mv.ClipPicker.Items.Cast<ClipChoice>().First(c => c.Clip.Name == "Armature|Attack");
        mv.ClipPicker.SelectedItem = choice;
        mv.AddPiece();
        mv.FirstBox.Value = 2;
        mv.LastBox.Value = 25;
        mv.Timeline.ClickFrame(12);
        mv.Notes.Text = "Two hits: the stand's fist, then his.";
        Pump();
        var en = form.Project.Mapping.Slot("body", "C00Attack11");
        Check("gui: the slot's piece trimmed on the timeline", en.Use + " " + en.Pieces[0].First + "-" + en.Pieces[0].Last + " " + mv.Timeline.First + "-" + mv.Timeline.Last, "source 2-25 2-25");
        Check("gui: the result line (game frames)", mv.Result.Text, "Result: 24 real frames at 60 fps (24 source frames at 60 fps = 24 real frames); the base motion has 20");
        Check("gui: a click on clip frame 12 shows game frame 10: real frame 11 of 24 (frames 2 - 25 at 60 fps)", mv.GameFrame + " " + mv.Timeline.Readout, "10 frame 11 / 24  |  clip frame 12  |  x1");
        Check("gui: the clip's frame bar: the real frame and the clip frame", mv.Preview.SourceBar.Counter, "frame 11 / 24, clip frame 12");
        Check("gui: the node now green, with its clip", mv.Slots.SelectedNode.ForeColor.Name + " | " + mv.Slots.SelectedNode.Text,
              "DarkGreen | Attack11 (jab 1)  [20f]  - Armature|Attack 2-25");
        Check("gui: the group's count follows", mv.Slots.Nodes[0].Text, "Ground attacks  (1 / 2 decided)");
        Check("gui: the preview shows the clip's frame and the base", mv.Preview.Flat.LeftSkel.Pos.Length + " " + mv.Preview.Flat.RightSkel.Pos.Length + " " + mv.Preview.Flat.LeftSkel.Title,
              "37 34 rig_a: Armature|Attack, frame 11 / 24, clip frame 12");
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
        mv.Timeline.ClickFrame(9);
        var s4 = form.Project.Mapping.Slot("body", "C03AttackS4S");
        Check("gui: length / hold / yaw / height edited", string.Format(IC, "{0} {1} {2} {3} {4}", s4.Length, s4.LengthFrames, s4.Hold, s4.Yaw, s4.Height), "frames 45 4 -30 6.5");
        Check("gui: a fixed length's result line", mv.Result.Text, "Result: 49 real frames at 60 fps (20 source frames at 30 fps = 39 real frames, fitted to 45 (every rate x0.86), +4 held); the base motion has 45");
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
        form.ShowPage(form.ProjectPage);       // (v0.5.0: the detailed tabs are behind "Advanced editing")
        Pump();
        form.ProjectPage.FillFromFighter(fighter);
        if (!form.ProjectPage.LoadBase()) { Console.WriteLine("can't load " + fighter); return 1; }
        form.ProjectPage.AddPaths(new[] { source });
        var extra = opt("extra", "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
        if (extra.Length > 0) form.ProjectPage.AddModels(extra);
        form.Project.SuggestBones();
        form.RefreshAll();
        Save(form, Path.Combine(outDir, "project.png"));
        form.ShowPage(form.SkeletonPage);
        Pump();
        Save(form, Path.Combine(outDir, "skeleton.png"));
        form.ShowPage(form.MovesetPage);
        Pump();
        var mv = form.MovesetPage;
        var slot = opt("slot", "body/C01AttackS3S").Split('/');
        if (!mv.SelectSlot(slot[0], slot[1]))
        {
            Console.WriteLine("no slot " + string.Join("/", slot) + "; slots: " + string.Join(" ", form.Project.Base.Slots.Where(x => x.Folder == slot[0]).Select(x => x.Key)));
            return 1;
        }
        mv.ClipPicker.SelectedIndex = 0;
        mv.AddPiece();
        mv.Preview.Mode = opt("mode", PreviewPanel.ShowBoth);
        Console.WriteLine(mv.Result.Text);
        Console.WriteLine("rates: " + string.Join(", ", mv.RateList.Items.Cast<ListViewItem>().Select(i => i.SubItems[0].Text + ": " + i.SubItems[1].Text + " (" + i.SubItems[2].Text + ")")) +
                          "  [rates from: " + mv.RatesFromBox.SelectedItem + "]");
        Console.WriteLine("timeline: " + mv.Timeline.Readout + "; hits " + string.Join(", ", mv.Timeline.Hits.Select(h => h.Item1 + "-" + h.Item2 + " " + h.Item3)) +
                          "; base row " + string.Join(", ", mv.Timeline.BaseHits.Select(h => F(h.Item1) + "-" + F(h.Item2) + " " + h.Item3)));
        Console.WriteLine("base: " + mv.BaseInfo.Text.Replace("\n", " "));
        foreach (var f in opt("frames", "0").Split(',').Select(x => int.Parse(x, IC)))
        {
            mv.ShowGameFrame(f);
            mv.ShowBaseGameFrame(opt("base", "same") == "same" ? f : int.Parse(opt("base", "0"), IC));     // the base at the same game frame
            Pump();
            var sw = System.Diagnostics.Stopwatch.StartNew();
            form.MovesetPage.UpdatePreview();
            foreach (var v in mv.Preview.Views.Where(v => v.Visible && v.Parent != null)) v.Render().Dispose();
            Console.WriteLine("game frame {0} ({5}): posed and drawn in {1} ms (views {2}); hitboxes {3} / mapped {4} / base {6}", f, sw.ElapsedMilliseconds,
                              string.Join(", ", mv.Preview.Views.Where(v => v.Visible && v.Parent != null).Select(v => v.Width + "x" + v.Height)),
                              mv.Preview.SourceView.Scene.Hitboxes.Count, mv.Preview.MappedView.Scene == null ? 0 : mv.Preview.MappedView.Scene.Hitboxes.Count, mv.Timeline.Readout,
                              string.Join(" ", mv.Preview.BaseView.Scene.Hitboxes.Select(h => h.Label + ":" + h.Shape + "@" + h.A + " r" + F(h.Radius))));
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

    // ------------------------------------------------------------ v0.5.0: the friendly pages (Start, Clips, Review, Progress), undo
    static bool InClient(Form f, Control c)
    {
        var r = c.Parent.RectangleToScreen(c.Bounds);
        var fr = f.RectangleToScreen(f.ClientRectangle);
        return c.Visible && r.Right <= fr.Right && r.Bottom <= fr.Bottom && r.Width > 0 && r.Height > 0;
    }

    static void FriendlyGuiChecks(string fx, string pics)
    {
        var exp = Json.Obj(Json.Obj(Json.Parse(File.ReadAllText(Path.Combine(fx, "expected.json"))))["automap"]);
        var want = ((List<object>)exp["expected"]).Select(Json.Obj).ToList();
        int wantClips = want.Count(w => ((List<object>)w["clips"]).Count > 0), wantHigh = want.Count(w => (string)w["level"] == "high");
        {
            // a slot an override leaves to the user (OverrideChecks) as Review shows it
            var op = AutoProject(fx);
            var ov = MapRules.LoadResolved(Path.Combine(OverrideRules(fx), "asbr_test.json"));
            AutoMap.Record(op, ov, AutoMap.Suggest(ov, AutoMap.Facts(op, ov), op.AllSlots()));
            var oe = op.Entry(op.AllSlots().First(x => x.Key == "C05AttackAirN"), false);
            Check("override: Review shows a slot left to the user as \"You choose\"", ReviewList.Status(oe) + " / " + Ui.LevelWords(oe.Auto.Level), "You choose / You choose");
        }
        var form = new MainForm { StartPosition = FormStartPosition.Manual, Location = Point.Empty, Size = new Size(1600, 1000) };
        form.Show();
        Pump();
        Check("friendly: the tabs (the detailed ones behind Advanced editing)", string.Join(" | ", form.Tabs.TabPages.Cast<TabPage>().Select(t => t.Text)), "Start | Clips | Review | Progress");
        Check("friendly: it opens on Start, step 1", form.CurrentPage == form.StartPage && form.StartPage.Step == 0, true);
        form.Advanced = true;
        Check("friendly: Advanced editing adds the detailed tabs", form.Tabs.TabPages.Count + " " + form.AdvancedButton.Checked, "7 True");
        form.Advanced = false;
        Check("friendly: and takes them away again", form.Tabs.TabPages.Count, 4);
        Check("friendly: the version", MainForm.AppVersion, "0.5.2");
        // the wizard
        var st = form.StartPage;
        Check("wizard: nothing done yet", string.Join(" ", st.Done()), "False False False False");
        Save(form, Path.Combine(pics, "friendly_1_start_empty.png"));
        int n = st.LoadClips(Path.Combine(fx, "asbr_like"));
        Check("wizard 1: a folder with an anims folder: its clips are read (every file, no companions)", n + " " + form.Project.Mapping.Sources.Count, "26 26");
        True("wizard 1: says what it found (clips, model, hit data, the rules)", st.ClipsResult.Text.Contains("26 clips") && st.ClipsResult.Text.Contains("Model: model.fbx") &&
             st.ClipsResult.Text.Contains("15 clips have hit data") && st.ClipsResult.Text.Contains("\"asbr\" rules"), st.ClipsResult.Text);
        True("wizard 1: your character's picture", st.YourModel.Image != null);
        Save(form, Path.Combine(pics, "friendly_2_wizard_clips.png"));
        True("wizard 2: the Smash 4 fighter from its folder", st.LoadBase(Path.Combine(fx, "base", "testbase")));
        st.GoTo(1);
        Check("wizard 2: done, the bones matched with it", string.Join(" ", st.Done().Take(3)), "True True True");
        True("wizard 2: its picture and summary", st.BaseModel.Image != null && st.BaseResult.Text.StartsWith("✔ testbase: 25 moves to fill"), st.BaseResult.Text);
        st.GoTo(2);
        Check("wizard 3: the main bones the base has, each with its match", st.Bones.Items.Count > 0 && st.Bones.Items.Cast<ListViewItem>().All(i => i.SubItems.Count == 3), true);
        True("wizard 3: the summary", st.BonesResult.Text.Contains("of your bones are matched"), st.BonesResult.Text);
        Save(form, Path.Combine(pics, "friendly_3_wizard_skeleton.png"));
        st.GoTo(3);
        True("wizard 4: Suggest is ready", st.Suggest.Enabled && st.SuggestResult.Text == "Not suggested yet.", st.SuggestResult.Text);
        st.Suggest.PerformClick();
        Pump();
        Check("wizard 4: Suggest moves for me: every move gets a suggestion, then the Review tab", form.CurrentPage == form.ReviewPage && st.Done()[3], true);
        st.Refresh2();
        True("wizard 4: the counts", st.SuggestResult.Text.StartsWith("✔ " + wantClips + " moves have a suggested clip: " + wantHigh + " very likely"), st.SuggestResult.Text);
        // the review
        var rv = form.ReviewPage;
        Check("review: 'Suggested clips to check' lists every suggestion with a clip, the surest first",
              rv.List.Rows.Count + " " + form.Project.Mapping.Slot(rv.List.Rows[0].Folder, rv.List.Rows[0].Key).Auto.Level, wantClips + " high");
        Check("review: the counter", rv.Counter.Text.Contains(wantClips + " suggested clips to check"), true);
        var s4 = form.Project.AllSlots().First(x => x.Key == "C03AttackS4S");
        rv.SelectSlot(s4);
        Check("review: a move's title, how sure, why", rv.Title.Text + " | " + rv.Sure.Text + " | " + rv.Why.Text,
              "forward smash   (body/C03AttackS4S) | Very likely (90% sure) | Why: " + (string)Json.Obj(exp["why"])["body/C03AttackS4S"]);
        Check("review: the Smash 4 move on the left, the suggested clip on the right", rv.BaseCaption.Text + " | " + rv.ClipView.Caption.Text,
              "Smash 4 move: forward smash | Suggested clip: 9abc01_atk_5h");
        rv.ShowGame(10);
        var te = new SlotEntry { Use = "source" };
        te.Pieces.Add(new Piece { Source = "9abc01_atk_5h", Clip = form.Project.Mapping.Source("9abc01_atk_5h").Clips[0].Name, First = 0, Last = 24 });
        form.Project.FillRates(te, null);
        var tm = form.Project.Timing(te, null);
        Check("review: in step: game frame 10 shows your clip's frame at its real speed (its rates)", rv.ClipView.Frame.ToString("0.###", IC), tm.At(10).ClipFrame.ToString("0.###", IC));
        True("review: both views drawn", rv.BaseView.Scene.Meshes.Count + rv.BaseView.Scene.Skeletons.Count > 0 && rv.ClipView.View.Scene.Meshes.Count > 0);
        form.Thumbs.PumpAll();
        Save(form, Path.Combine(pics, "friendly_4_review.png"));
        int undo0 = form.History.UndoCount;
        rv.Accept.PerformClick();
        var e4 = form.Project.Mapping.Slot("body", "C03AttackS4S");
        Check("review: Accept: the clip whole, the rates from its data, 'accepted'", e4.Use + " " + e4.Pieces[0].Source + " " + e4.Pieces[0].First + "-" + e4.Pieces[0].Last + " " + e4.Rates.Count + " " + e4.Auto.Status,
              "source 9abc01_atk_5h 0-24 " + e4.Rates.Count + " accepted");
        Check("review: the accepted move leaves the list, the next is selected; one undo step", (rv.List.Rows.Any(x => x.Id == s4.Id)) + " " + (rv.List.Selected != null) + " " + (form.History.UndoCount - undo0), "False True 1");
        Check("review: Ctrl+Z's label", form.History.UndoLabel, "Accept forward smash");
        var sj = form.Project.AllSlots().First(x => x.Key == "C00Attack11");
        rv.SelectSlot(sj);
        rv.KeepBase.PerformClick();
        Check("review: Keep Smash 4 move", form.Project.Mapping.Slot("body", "C00Attack11").Use + " " + form.Project.Mapping.Slot("body", "C00Attack11").Auto.Status, "base changed");
        var sd = form.Project.AllSlots().First(x => x.Key == "A02Dash");
        rv.SelectSlot(sd);
        rv.SkipButton.PerformClick();
        rv.ShowMode.SelectedIndex = ReviewPage.ModeSkipped;
        Check("review: Skip: undecided, listed under 'Skipped'", (form.Project.Mapping.Slot("body", "A02Dash").Use ?? "null") + " " + string.Join(",", rv.List.Rows.Select(x => x.Key)), "null A02Dash");
        rv.ShowMode.SelectedIndex = ReviewPage.ModeCheck;
        // pick another: the gallery in pick mode, then back
        var s3 = form.Project.AllSlots().First(x => x.Key == "C01AttackS3S");
        rv.SelectSlot(s3);
        rv.Pick.PerformClick();
        Pump();
        var cp = form.ClipsPage;
        Check("review: Pick another opens the gallery for that move (a banner), its suggestion selected",
              (form.CurrentPage == cp) + " " + cp.PickBanner.Visible + " " + (cp.PickFor != null ? cp.PickFor.Key : "-") + " " + (cp.Gallery.Selected != null ? cp.Gallery.Selected.Facts.Raw : "-"),
              "True True C01AttackS3S 9abc01_atk_5m");
        Save(form, Path.Combine(pics, "friendly_5_gallery_pick.png"));
        cp.Gallery.Select("9abc01_atk_5h", form.Project.Mapping.Source("9abc01_atk_5h").Clips[0].Name);
        cp.PickUse.PerformClick();
        Pump();
        var e3 = form.Project.Mapping.Slot("body", "C01AttackS3S");
        Check("review: the clip picked is used ('changed'), and it's back on the Review tab with the move",
              e3.Use + " " + e3.Pieces[0].Source + " " + e3.Auto.Status + " " + (form.CurrentPage == rv) + " " + (rv.List.Selected != null ? rv.List.Selected.Key : "-") + " " + cp.PickBanner.Visible,
              "source 9abc01_atk_5h changed True C01AttackS3S False");
        // accept all, undo, redo
        int before = form.Project.Counts()[0];
        rv.AcceptHigh.PerformClick();
        int after = form.Project.Counts()[0];
        Check("review: Accept all 'very likely' (the open ones)", after - before, wantHigh - 4);       // forward smash accepted, jab kept, dash skipped, forward tilt picked
        True("undo: Ctrl+Z undoes Accept all in one step", form.Undo() && form.Project.Counts()[0] == before, form.Project.Counts()[0] + " vs " + before);
        True("redo: and Ctrl+Y does it again", form.Redo() && form.Project.Counts()[0] == after);
        int k = 0;
        while (form.History.UndoCount > 0 && k++ < 50) form.Undo();
        Check("undo: back to the start, step by step (no clips, no fighter)", form.Project.Mapping.Sources.Count + " " + (form.Project.Base == null), "0 True");
        while (form.History.RedoCount > 0) form.Redo();
        Check("redo: and forward again to the last change", form.Project.Counts()[0], after);
        // the gallery
        form.ShowPage(cp);
        Pump();
        var gal = cp.Gallery;
        Check("gallery: every clip a card but the faces (skipped kind), the count", gal.Items.Count + " | " + cp.Count.Text, "25 | 25 of 26 clips (1 faces / cutscenes hidden)");
        cp.Search.Text = "5h";
        Check("gallery: Find", string.Join(",", gal.Items.Select(c => c.Facts.Raw)), "9abc01_atk_5h");
        cp.Search.Text = "";
        cp.Kind.SelectedItem = "Attacks";
        Check("gallery: the kind filter", gal.Items.Count > 0 && gal.Items.All(c => c.Facts.Kind == "attack"), true);
        cp.Kind.SelectedItem = "All kinds";
        cp.UnusedOnly.Checked = true;
        True("gallery: only clips not used yet", gal.Items.All(c => c.UsedBy.Length == 0) && gal.Items.Count < 25, gal.Items.Count.ToString());
        cp.UnusedOnly.Checked = false;
        var c5h = gal.Items.First(c => c.Facts.Raw == "9abc01_atk_5h");
        True("gallery: a card says what uses it", c5h.UsedBy.Contains("forward smash") && c5h.UsedBy.Contains("forward tilt"), c5h.UsedBy);
        Check("gallery: a card's picture is its first hit (else the middle), its loop at most 24 pictures",
              c5h.Poster + " " + c5h.Samples.Length + " " + gal.Items.First(c => c.Facts.Raw == "9abc01_bas_nut").Poster, "8 13 20");
        gal.Refresh();
        form.Thumbs.PumpAll();
        var vis = gal.VisibleCards().ToList();
        True("gallery: after a paint every card on screen has its picture (rendered once, kept)", vis.Count > 0 && vis.All(i => form.Thumbs.Has(ClipGallery.FrameKey(gal.Items[i], gal.Items[i].Poster, gal.ThumbSize))),
             vis.Count + " visible");
        int rendered = form.Thumbs.Rendered;
        gal.Refresh();
        form.Thumbs.PumpAll();
        Check("gallery: painting again renders nothing new (the cache)", form.Thumbs.Rendered - rendered, 0);
        gal.Select(c5h.Source, c5h.Clip);
        int i5 = gal.SelectedIndex;
        gal.Tick(0); int fa = gal.FrameNow(i5);
        gal.Tick(0.4); int fb = gal.FrameNow(i5);
        True("gallery: the selected card plays (its frame moves with the clock)", fa != fb && c5h.Samples.Contains(fb), fa + " " + fb);
        True("gallery: the big preview shows the selected clip", cp.Player.Source == c5h.Source && cp.Player.Caption.Text.Contains("9abc01_atk_5h"), cp.Player.Caption.Text);
        gal.Refresh();
        form.Thumbs.PumpAll();
        True("gallery: the playing card's loop is rendered", c5h.Samples.All(f => form.Thumbs.Has(ClipGallery.FrameKey(c5h, f, gal.ThumbSize))));
        // the memory budget
        var small = new ThumbCache { Budget = 6 * 150 * 150 * 4 };
        foreach (var f in c5h.Samples) small.Want("t" + f, 0, null, () => ThumbCache.ClipFrame(form.Project, c5h.Source, c5h.Clip, f, 150, 150, Color.White));
        small.PumpAll();
        Check("thumbnail cache: under its budget, the oldest let go", small.Count + " " + small.Evicted + " " + (small.Bytes <= small.Budget), "6 " + (c5h.Samples.Length - 6) + " True");
        // drag a card onto a move
        var sw2 = form.Project.AllSlots().First(x => x.Key == "A00Wait2");
        cp.DropClip(sw2, c5h.Source + "\n" + c5h.Clip);
        Check("gallery: a card dropped on a move: used for it", form.Project.Mapping.Slot("body", "A00Wait2").Use + " " + form.Project.Mapping.Slot("body", "A00Wait2").Pieces[0].Source, "source 9abc01_atk_5h");
        form.Undo();
        Check("undo: the drop undone", form.Project.Mapping.Slot("body", "A00Wait2").Use ?? "null", "null");
        cp.SelectMove(sw2);
        gal.Select(c5h.Source, c5h.Clip);
        True("gallery: Use this clip names the move", cp.UseButton.Enabled && cp.UseButton.Text == "Use this clip for idle 2", cp.UseButton.Text);
        Check("gallery: the moves list: by group, attacks first", MainForm.MoveName((SlotInfo)cp.Moves.Items[0].Tag), "jab 1");
        form.Thumbs.PumpAll();
        Save(form, Path.Combine(pics, "friendly_6_gallery.png"));
        // progress and the export
        form.ShowPage(form.ProgressPage);
        var pg = form.ProgressPage;
        var cn = form.Project.Counts();
        Check("progress: the tiles", pg.FromClips.Text + " | " + pg.Kept.Text + " | " + pg.LeftTile.Text, cn[0] + "\nfrom your clips | " + cn[1] + "\nSmash 4 move kept | " + cn[2] + "\nleft to decide");
        True("progress: a row a group", pg.Groups.Items.Count >= 5);
        string outp = Path.Combine(fx, "out", "friendly.mapping.json");
        Directory.CreateDirectory(Path.GetDirectoryName(outp));
        var sum = pg.ExportTo(outp);
        True("progress: Export for Claude: the mapping, its bone map and the summary", sum != null && File.Exists(outp) && File.Exists(form.Project.Mapping.BoneMapPath) && File.Exists(sum) &&
             Path.GetFileName(sum) == "friendly.summary.txt");
        var text = File.ReadAllText(sum);
        True("progress: the summary lists the moves, how they were decided",
             text.Contains("body/C03AttackS4S (forward smash): 9abc01_atk_5h 0-24") && text.Contains("[suggestion accepted, high 0.90]") && text.Contains("[changed by the user; suggested: 9abc01_atk_5m") &&
             text.Contains("Keep the base fighter's animation") && text.Contains("Left undecided"), text.Substring(0, Math.Min(600, text.Length)));
        Save(form, Path.Combine(pics, "friendly_7_progress.png"));
        // the detailed editor from the review
        form.ShowPage(rv);
        rv.ShowMode.SelectedIndex = ReviewPage.ModeAll;
        rv.SelectSlot(s4);
        rv.Advanced.Links[0].Visited = false;
        form.EditInDetail(s4);
        Check("review: 'edit in detail' opens the move in the Moveset tab (Advanced on)", form.Advanced + " " + (form.MovesetPage.Current != null ? form.MovesetPage.Current.Key : "-"), "True C03AttackS4S");
        // 1280x720: everything a click needs is on screen
        form.Advanced = false;
        form.Size = new Size(1280, 720);
        Pump();
        foreach (var page in new Control[] { form.StartPage, form.ClipsPage, form.ReviewPage, form.ProgressPage })
        {
            form.ShowPage(page);
            Pump();
            var need = page == form.StartPage ? new Control[] { st.Next, st.Back } : page == form.ClipsPage ? new Control[] { cp.UseButton, cp.Search } :
                       page == form.ReviewPage ? new Control[] { rv.Accept, rv.Pick, rv.KeepBase, rv.SkipButton, rv.AcceptHigh } : new Control[] { pg.Export, pg.ReviewLeft };
            True("friendly 1280x720: " + page.GetType().Name + ": its buttons on screen", need.All(c => InClient(form, c)),
                 string.Join(", ", need.Select(c => c.Text + " " + c.Parent.RectangleToScreen(c.Bounds))));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "friendly_720_" + page.GetType().Name + ".png"));
        }
        // (v0.5.0) move sets: a second full set of moves (a stance), with its own review and progress
        form.ShowPage(pg);
        Pump();
        string mainFrom = pg.FromClips.Text;
        Check("sets: one set: no set box", form.SetBox.Visible, false);
        form.AddSet("Stand on", "Stand off");
        Pump();
        Check("sets: adding one shows the set box (both sets) and edits the new one",
              form.SetBox.Visible + " " + form.SetBox.Items.Count + " " + form.SetBox.SelectedItem + " " + form.Project.Mapping.Active.Id + " " + form.Project.Mapping.Sets[0].Label,
              "True 2 Stand on stand_on Stand off");
        Check("sets: the new set's progress counts its own moves (none decided)", pg.FromClips.Text.StartsWith("0\n") + " " + pg.Kept.Text.StartsWith("0\n"), "True True");
        form.ShowPage(rv);
        rv.ShowMode.SelectedIndex = ReviewPage.ModeDecided;
        rv.Rebuild();
        Pump();
        Check("sets: the new set's review has nothing decided", rv.List.Rows.Count, 0);
        rv.ShowMode.SelectedIndex = ReviewPage.ModeAll;
        rv.Rebuild();
        form.Thumbs.PumpAll();
        Save(form, Path.Combine(pics, "friendly_720_sets.png"));
        form.SetBox.SelectedIndex = 0;
        Pump();
        Check("sets: switching back (the set box) shows the main set's own progress", form.Project.Mapping.Active.Id + " " + (pg.FromClips.Text == mainFrom), "main True");
        form.Undo();
        Pump();
        Check("sets: undo removes the added set and hides the box", form.Project.Mapping.Sets.Count + " " + form.SetBox.Visible + " " + form.Project.Mapping.Sets[0].Label, "1 False ");
        st.GoTo(0);
        form.Project.Dirty = false;
        form.NewProject();
        Check("new: nothing to undo, back on Start", form.History.UndoCount + " " + (form.CurrentPage == form.StartPage), "0 True");
        form.Close();
    }

    /// <summary>(v0.5.1) The friendly pages with slot parts: the review plays the character and the Stand together, a borrowed
    /// move is chosen and its bones mapped, the gallery's "use as".</summary>
    static void PartGuiChecks(string fx, string pics)
    {
        MapRules.FolderOverride = Path.Combine(fx, "stand_like", "rules");
        try
        {
            var form = new MainForm { StartPosition = FormStartPosition.Manual, Location = Point.Empty, Size = new Size(1600, 1000) };
            form.Show();
            Pump();
            var st = form.StartPage;
            int n = st.LoadClips(Path.Combine(fx, "stand_like"));
            Check("parts gui: the clips, then the Stand's from its own folder (the rules' part)", n + " " + form.Project.Mapping.Sources.Count + " " + form.Rules.Name, "5 9 stand_test");
            True("parts gui: Start says the Stand's clips came too", st.ClipsResult.Text.Contains("with 4 of The Stand's"), st.ClipsResult.Text);
            st.LoadBase(Path.Combine(fx, "base", "testbase"));
            form.RunAutoMap(false);
            Pump();
            Check("parts gui: the sets", string.Join(",", form.Project.Mapping.Sets.Select(x => x.Id)), "main,stand_on");
            form.SelectSet("stand_on");
            form.ShowPage(form.ReviewPage);
            var rv = form.ReviewPage;
            Func<string, SlotInfo> slot = k => form.Project.AllSlots().First(x => x.Key == k);
            rv.SelectSlot(slot("C00Attack11"));
            Check("parts gui: the review's caption names both", rv.ClipView.Caption.Text, "Suggested clip: 9abc01_atk_s_5l  +  The Stand: 9xyz01_atk_s_5l");
            form.Frozen = true;
            rv.ShowGame(10);
            var sc = rv.ClipView.View.Scene;
            True("parts gui: the clip view draws the character and the Stand (purple skeleton, its hitbox at its hit frame)",
                 sc.Skeletons.Any(x => x.Color == Color.MediumPurple) && sc.Hitboxes.Count == 1 && sc.Meshes.Count > 0, sc.Skeletons.Count + " " + sc.Hitboxes.Count + " " + string.Join(" | ", sc.Notes));
            Check("parts gui: the loop lasts as long as the longest of the three", rv.LoopLength,
                  Math.Max(form.Project.Base.GameFrames(slot("C00Attack11")), form.Project.PartFrames(rv.ShownEntry.Parts[0])));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "parts_1_review_both.png"));
            rv.SelectSlot(slot("D00SpecialN"));
            Check("parts gui: the strip shows the picked entry's Stand Rush window", rv.ClipView.Strip.Rush.Count + " " + rv.ClipView.Entry, "1 PL_ANM_SPA_S_10");
            rv.ShowGame(14);
            Save(form, Path.Combine(pics, "parts_2_review_stand_rush.png"));
            // the borrow flow
            var s4 = slot("C03AttackS4S");
            rv.SelectSlot(s4);
            Check("parts gui: a held pose left to the user, with a borrow: the buttons", rv.Accept.Text + " | " + rv.Borrow.Visible + " " + rv.Borrow.Text + " | " + rv.MapBones.Visible,
                  "✔ Use this for now | True Borrow from testbase... | True");
            True("parts gui: until it is chosen, the view says what to do", rv.ClipView.View.Scene.Notes.Any(x => x.Contains("choose that fighter's folder")), string.Join(" | ", rv.ClipView.View.Scene.Notes));
            Save(form, Path.Combine(pics, "parts_3_borrow_before.png"));
            int undo0 = form.History.UndoCount;
            rv.DoBorrow(Path.Combine(fx, "base", "testbase"));
            var pt = rv.BorrowPart();
            Check("parts gui: borrowed: the fighter, the motion, one undo step, the button", Path.GetFileName(pt.Borrow.Fighter) + " " + pt.Borrow.Motion + " " + (form.History.UndoCount - undo0) + " " + rv.Borrow.Text,
                  "testbase body/C01AttackS3S 1 Borrowed from testbase (change...)");
            rv.ShowGame(4);
            sc = rv.ClipView.View.Scene;
            True("parts gui: the borrowed move on the Stand, with testbase's hitboxes", sc.Hitboxes.Count == 2 && sc.Skeletons.Any(x => x.Color == Color.MediumPurple),
                 sc.Hitboxes.Count + " " + string.Join(" | ", sc.Notes));
            Check("parts gui: the held pose lasts the borrowed move", rv.LoopLength, Math.Max(form.Project.Base.GameFrames(s4), form.Project.Base.GameFrames(slot("C01AttackS3S"))));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "parts_4_borrow_review.png"));
            rv.MapBones.Links[0].Visited = false;
            form.ShowBoneMapFor(pt);
            Pump();
            var sk = form.SkeletonPage;
            Check("parts gui: the skeleton map for the part: Map for: (yours, the part), its bones", (sk.Part == pt) + " " + sk.MapFor.Items.Count + " " + sk.MapFor.SelectedItem + " " + sk.Bones.Items.Count,
                  "True 2 body/C03AttackS4S: The Stand -> testbase's AttackS3S " + Project.BonesOf(form.Project.LoadModel(pt.Borrow.Model).Scene).Count);
            int mainBones = form.Project.BoneMap.Bones.Count;
            sk.SetBone("arm", "map", "LShoulderJ");
            Check("parts gui: a bone set there goes to the part's map, not the bone map", pt.Borrow.Bones["arm"].To + " " + pt.Borrow.Bones["arm"].By + " " + (form.Project.BoneMap.Bones.Count == mainBones) + " " +
                  pt.Borrow.Bones.Count(kv => kv.Value.Action == "map" && kv.Value.To == "LShoulderJ"), "LShoulderJ user True 1");
            Save(form, Path.Combine(pics, "parts_5_borrow_skeleton.png"));
            sk.MapFor.SelectedIndex = 0;
            Pump();
            Check("parts gui: back to your character's bone map", (sk.Part == null) + " " + sk.Bones.Items.Count, "True " + form.Project.SourceBones().Count);
            // accept: the part (and its bones) go into the move
            form.ShowPage(rv);
            rv.SelectSlot(s4);
            rv.Accept.PerformClick();
            var e4 = form.Project.Mapping.Slot("body", "C03AttackS4S");
            Check("parts gui: Use this for now: the held pose, the borrow with its bones", e4.Use + " " + e4.Pieces[0].First + "-" + e4.Pieces[0].Last + " " + e4.Parts[0].Borrow.Bones["arm"].To, "source 9-9 LShoulderJ");
            // the gallery: "use as" for a move with parts
            form.ShowPage(form.ClipsPage);
            var cp = form.ClipsPage;
            cp.StartPick(slot("C05AttackAirN"), null);
            Pump();
            Check("parts gui: picking for a move with parts offers held / looped", cp.UseAsRow.Visible, true);
            cp.Gallery.Select("9abc01_atk_s_8l", form.Project.Mapping.Source("9abc01_atk_s_8l").Clips[0].Name);
            cp.UseAs.SelectedIndex = 1;
            cp.Player.Show(6);
            Save(form, Path.Combine(pics, "parts_6_gallery_use_as.png"));
            cp.PickUse.PerformClick();
            var en = form.Project.Mapping.Slot("body", "C05AttackAirN");
            Check("parts gui: used held (the frame the player shows), the Stand kept", en.Pieces.Count + " " + en.Pieces[0].First + " " + en.Parts.Count + " " + form.History.UndoLabel,
                  "1 6 1 Use 9abc01_atk_s_8l (frame 6 held) for neutral air");
            cp.StartPick(form.Project.AllSlots().First(x => x.Folder == "bodyentry"), null);
            Pump();
            Check("parts gui: a move without parts doesn't", cp.UseAsRow.Visible, false);
            cp.EndPick(false);
            // 1280x720
            form.Size = new Size(1280, 720);
            form.ShowPage(rv);
            rv.SelectSlot(slot("C00Attack11"));
            rv.ShowGame(10);
            Pump();
            True("parts gui 1280x720: the review's buttons on screen", new Control[] { rv.Accept, rv.Pick, rv.KeepBase, rv.SkipButton }.All(c => InClient(form, c)));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "parts_720_review_both.png"));
            rv.SelectSlot(s4);
            rv.ShowGame(4);
            True("parts gui 1280x720: the borrow button on screen", InClient(form, rv.Borrow) && InClient(form, rv.MapBones));
            Save(form, Path.Combine(pics, "parts_720_borrow_review.png"));
            form.Frozen = false;
            form.Project.Dirty = false;
            form.Close();
        }
        finally { MapRules.FolderOverride = null; }
    }

    /// <summary>(v0.5.2) Two forms: the review and progress show the moves Stand on shares with Stand off ("Same as Stand
    /// off"), the Stand-off move with the Stand (a pick's own parts).</summary>
    static void FormsGuiChecks(string fx, string pics)
    {
        MapRules.FolderOverride = Path.Combine(fx, "stand_forms", "rules");
        try
        {
            var form = new MainForm { StartPosition = FormStartPosition.Manual, Location = Point.Empty, Size = new Size(1600, 1000) };
            form.Show();
            Pump();
            var st = form.StartPage;
            int n = st.LoadClips(Path.Combine(fx, "stand_forms"));
            Check("forms gui: the clips, the Stand's, the rules", n + " " + form.Project.Mapping.Sources.Count + " " + form.Rules.Name, "9 17 stand_forms");
            st.LoadBase(Path.Combine(fx, "base", "testbase"));
            form.RunAutoMap(false);
            Pump();
            Check("forms gui: the sets", string.Join(",", form.Project.Mapping.Sets.Select(x => x.Id + "=" + x.Shown)), "main=Stand off,stand_on=Stand on,half=Half");
            Func<string, SlotInfo> slot = k => form.Project.AllSlots().First(x => x.Folder == "body" && x.Key == k);
            var rv = form.ReviewPage;
            form.ShowPage(rv);
            rv.ShowMode.SelectedIndex = ReviewPage.ModeAll;
            Pump();
            // Stand off's neutral special: the pick's own part
            rv.SelectSlot(slot("D00SpecialN"));
            Check("forms gui: Stand off's special with the Stand (the pick's parts)", rv.ClipView.Caption.Text, "Suggested clip: 9def01_spa_04  +  The Stand: 9uvw01_spa_04");
            form.Frozen = true;
            int hitAt = Enumerable.Range(1, 40).FirstOrDefault(f => { rv.ShowGame(f); return rv.ClipView.View.Scene.Hitboxes.Count == 1; });
            var sc = rv.ClipView.View.Scene;
            True("forms gui: the clip view draws both, the Stand's hitbox at its hit frames", hitAt > 0 && sc.Skeletons.Any(x => x.Color == Color.MediumPurple) && sc.Hitboxes.Count == 1,
                 hitAt + " " + sc.Skeletons.Count + " " + sc.Hitboxes.Count + " " + string.Join(" | ", sc.Notes));
            Check("forms gui: Stand off's other moves have no Stand", rv.List.Rows.Count(x => { var e = form.Project.Mapping.Slot(x.Folder, x.Key); return e != null && e.Auto != null && e.Auto.Parts.Count > 0; }), 1);
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "forms_1_stand_off_special.png"));
            // Stand on
            form.SelectSet("stand_on");
            Pump();
            rv.SelectSlot(slot("A04Fall"));
            Check("forms gui: a Stand-on pick with the Stand paired by the entry map", rv.ClipView.Caption.Text, "Suggested clip: 9def01_bas_jump_lp  +  The Stand: 9uvw01_bas_s_fall");
            rv.SelectSlot(slot("B00Guard"));
            Check("forms gui: ... by the name map", rv.ClipView.Caption.Text, "Suggested clip: 9def01_grd_nut_lp  +  The Stand: 9uvw01_grd_s_nut_lp");
            rv.SelectSlot(slot("A01WalkSlow"));
            Check("forms gui: for now as in Stand off", rv.Accept.Text + " | " + rv.ClipView.Caption.Text, "✔ Use this for now | Suggested clip: 9def01_bas_walk_front  +  The Stand: 9uvw01_bas_s_walk_front");
            rv.SelectSlot(slot("F00DamageHi1"));
            Check("forms gui: an inherited move: the status, the pill, the button", ReviewList.Status(form.Project.Mapping.Slot("body", "F00DamageHi1"), form.Project.Mapping) + " | " + rv.Sure.Text + " | " + rv.Accept.Text,
                  "✔ Same as Stand off | Same as Stand off | ✔ Same as Stand off");
            True("forms gui: why: the two forms share it", rv.Why.Text.StartsWith("The same as Stand off: the two forms share this move (it is built once, with Stand off's). Stand off plays"), rv.Why.Text);
            Check("forms gui: the clip view plays Stand off's suggestion", rv.ClipView.Caption.Text, "Same as Stand off: 9def01_dmg_nut_jl");
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "forms_2_same_as_stand_off.png"));
            rv.ShowMode.SelectedIndex = ReviewPage.ModeSame;
            Pump();
            Check("forms gui: Show: the same as another move set", rv.List.Rows.Count + " " + rv.List.Rows.Any(x => x.Key == "F00DamageHi1") + " " + rv.List.Rows.Any(x => x.Folder == "body" && x.Key == "A00Wait1"), "11 True False");
            True("forms gui: the counter counts them", rv.Counter.Text.Contains("11 same as Stand off"), rv.Counter.Text);
            // the main set decides; Stand on shows it
            form.SelectSet("main");
            rv.ShowMode.SelectedIndex = ReviewPage.ModeAll;
            rv.SelectSlot(slot("F00DamageHi1"));
            rv.Accept.PerformClick();
            form.SelectSet("stand_on");
            rv.ShowMode.SelectedIndex = ReviewPage.ModeSame;
            rv.SelectSlot(slot("F00DamageHi1"));
            Check("forms gui: decided in Stand off: Stand on plays it", rv.ClipView.Caption.Text + " | " + rv.Why.Text.Contains("Stand off plays 9def01_dmg_nut_jl.") + " " + rv.Why.Text.Contains("suggested"),
                  "Same as Stand off: 9def01_dmg_nut_jl | True False");
            // progress
            form.ShowPage(form.ProgressPage);
            var pg = form.ProgressPage;
            Check("forms gui: progress: the same-as tile", pg.SameTile.Visible + " " + pg.SameTile.Text.Replace("\n", " / "), "True 11 / same as Stand off");
            Save(form, Path.Combine(pics, "forms_3_progress.png"));
            form.SelectSet("main");
            Pump();
            Check("forms gui: progress: no tile for a set that shares nothing", pg.SameTile.Visible, false);
            // 1280x720
            form.SelectSet("stand_on");
            form.Size = new Size(1280, 720);
            form.ShowPage(rv);
            rv.ShowMode.SelectedIndex = ReviewPage.ModeAll;
            rv.SelectSlot(slot("A00Wait1"));
            rv.ShowGame(6);
            Pump();
            True("forms gui 1280x720: the review's buttons on screen", new Control[] { rv.Accept, rv.Pick, rv.KeepBase, rv.SkipButton }.All(c => InClient(form, c)));
            form.Thumbs.PumpAll();
            Save(form, Path.Combine(pics, "forms_720_wait1.png"));
            rv.SelectSlot(slot("B02EscapeF"));
            Pump();
            Save(form, Path.Combine(pics, "forms_720_same_escapef.png"));
            form.Frozen = false;
            form.Project.Dirty = false;
            form.Close();
        }
        finally { MapRules.FolderOverride = null; }
    }

    static void Gui3DChecks(string fx, string pics)
    {
        True("gui 3D: the software renderer works here (no OpenGL)", PreviewPanel.Renderer3DWorks());
        var form = new MainForm();
        form.Show();
        form.ShowPage(form.ProjectPage);       // (v0.5.0: the detailed tabs are behind "Advanced editing")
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
        form.ShowPage(form.SkeletonPage);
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
        form.ShowPage(form.MovesetPage);
        Pump();
        var mv = form.MovesetPage;
        True("gui 3D: select C01AttackS3S", mv.SelectSlot("body", "C01AttackS3S"));
        mv.ClipPicker.SelectedItem = mv.ClipPicker.Items.Cast<ClipChoice>().First(c => c.Clip.Name == "Armature|Wave");
        mv.AddPiece();
        // the clip's sidecar (wave.json) has rate data: the rates filled when the clip was added
        Check("gui rates: filled from the clip's data on adding it", string.Join(", ", mv.RateList.Items.Cast<ListViewItem>().Select(i => i.SubItems[0].Text + ":" + i.SubItems[1].Text + " " + i.SubItems[2].Text)),
              "0:2 from wave_prm.xfbin, 3:1 from wave_prm.xfbin, 5:1.5 from wave_prm.xfbin");
        Check("gui rates: 'Rates from' lists the two sets and none / manual", string.Join(" | ", mv.RatesFromBox.Items.Cast<object>()) + " | selected " + mv.RatesFromBox.SelectedIndex,
              "PL_ANM_WAVE_A (wave_prm.xfbin@wave_a 0x000100) | PL_ANM_WAVE_B (wave_prm.xfbin@wave_b 0x000200) | none / manual | selected 0");
        Check("gui rates: the result line with the rates", mv.Result.Text,
              "Result: 27 real frames at 60 fps (20 source frames at 30 fps with the rates = 27 real frames); the base motion has 28");
        mv.Preview.Mode = PreviewPanel.ShowAll;
        mv.Timeline.ClickFrame(4);
        Pump();
        Check("gui timing: clip frame 4 is first shown on game frame 5: real frame 6 (frames 0-2 x2, 3 x1)", mv.GameFrame + " | " + mv.Timeline.Readout,
              "5 | frame 6 / 27  |  clip frame 4  |  x1");
        Check("gui timeline: rate segments (from, to, rate), change markers, a tick a game frame, the hit bar",
              string.Join(" ", mv.Timeline.Segments.Select(x => F(x[0]) + "-" + F(x[1]) + "x" + F(x[2]))) + " | " + Fs(mv.Timeline.Changes) + " | " + mv.Timeline.GameTicks.Count + " | " +
              string.Join(" ", mv.Timeline.Hits.Select(h => F(h.Item1) + "-" + F(h.Item2) + " " + h.Item3)),
              "0-3x2 3-5x1 5-20x1.5 | 0 3 5 | 27 | 3-6 f4-10 2-8 f3-13 0-19 f1-27");   // a bar a hitbox (on .. off, both live), from the first real frame showing on to the last showing off
        Check("gui timeline: each rate segment's real start frame (x2 from 1, x1 from 4, x1.5 from 8), the real-frame numbers (one a game frame)",
              string.Join(" ", mv.Timeline.Segments.Select(x => F(x[3]))) + " | " + mv.Timeline.RealLabels.Count + " " + mv.Timeline.RealLabels.First().Item2 + "-" + mv.Timeline.RealLabels.Last().Item2,
              "1 4 8 | 27 1-27");
        Check("gui timeline: the hover tip on clip frame 4 and 6 (passed in mid-step)", mv.Timeline.TipAt(4).Split('\n')[0] + " | " + mv.Timeline.TipAt(6).Split('\n')[0],
              "clip frame 4: real frames 6-7 of 27, at x1 | clip frame 6: real frame 10 of 27, at x1.5");
        Check("gui rates: the rate list's real frames (where each row starts)", string.Join(" ", mv.RateList.Items.Cast<ListViewItem>().Select(i => i.SubItems[0].Text + ":" + i.SubItems[3].Text)), "0:1 3:4 5:8");
        Check("gui timeline: game-frame ticks (dense where slow): the first eight", Fs(mv.Timeline.GameTicks.Take(8)), "0 1 2 3 3.5 4 4.5 5");
        var src = mv.Preview.SourceView.Scene;
        Check("gui 3D: the source view: the model and the prop posed at clip frame 4", string.Join(",", src.Meshes.Select(x => x.Name)), "Skin,Knuckle,PropMesh");
        Check("gui hitboxes: the live hitboxes of the set in the source view (frame 4: all three)", string.Join(",", src.Hitboxes.Select(h => h.Shape + h.Label)), "sphere0,capsule1,box2");
        True("gui hitboxes: the mapped view shows them on the base skeleton", mv.Preview.MappedView.Scene.Hitboxes.Count >= 1, mv.Preview.MappedView.Scene.Hitboxes.Count + " in the mapped view");
        Check("gui hitboxes: the checkbox, on by default", mv.Preview.HitboxBox.Checked + " " + mv.Preview.SourceView.Options.Hitboxes, "True True");
        int withBoxes = Drawn(mv.Preview.SourceView);
        mv.Preview.HitboxBox.Checked = false;
        int without = Drawn(mv.Preview.SourceView);
        True("gui hitboxes: unticked, the clip and mapped views draw none (the base view keeps its own)",
             !mv.Preview.SourceView.Options.Hitboxes && !mv.Preview.MappedView.Options.Hitboxes && mv.Preview.BaseView.Options.Hitboxes && without < withBoxes, withBoxes + " / " + without);
        mv.Preview.HitboxBox.Checked = true;
        BaseViewChecks(mv, pics);
        SmashViewerChecks(mv, pics);
        Check("gui 3D: the three views shown", mv.Preview.Views.Count(v => v.Visible && v.Parent != null) + " " + mv.Preview.MappedView.Scene.Skeletons.Count, "3 1");
        int ds = Drawn(mv.Preview.SourceView), db = Drawn(mv.Preview.BaseView);
        True("gui 3D: the source and base views draw their models", ds > 300 && db > 100, ds + " / " + db);
        Save(form, Path.Combine(pics, "7_moveset_3d.png"));
        SaveView(mv.Preview, Path.Combine(pics, "7_moveset_3d_preview.png"));
        SaveView(mv.Timeline, Path.Combine(pics, "7_timeline.png"));

        // speed, frame steps, Home / End (a game frame each)
        Check("gui speed: the choices, 1x by default", string.Join(" ", PreviewPanel.Speeds) + " | " + mv.Preview.SpeedBox.SelectedItem + " " + F(mv.Preview.Speed), "1/8x 1/4x 1/2x 1x 2x | 1x 1");
        var speeds = new List<string>();
        for (int i = 0; i < 5; i++) { mv.Preview.SpeedBox.SelectedIndex = i; speeds.Add(F(mv.Preview.Speed)); }
        Check("gui speed: the speeds (viewing only)", speeds, new[] { "0.125", "0.25", "0.5", "1", "2" });
        Check("gui speed: the mapping isn't changed by it", mv.Result.Text.StartsWith("Result: 27 real frames"), true);
        mv.Preview.SpeedBox.SelectedIndex = 3;
        var steps = new List<string>();
        Action step = () => steps.Add(mv.GameFrame + ":" + F(mv.Preview.SourceView.Scene == null ? -1 : mv.Timing.At(mv.GameFrame).ClipFrame));
        mv.Preview.ForwardButton.PerformClick(); step();
        mv.Preview.ForwardButton.PerformClick(); step();
        mv.Preview.BackButton.PerformClick(); step();
        mv.Timeline.Key(Keys.Right); step();
        mv.Timeline.Key(Keys.Left); step();
        mv.Preview.EndButton.PerformClick(); step();
        mv.Preview.ForwardButton.PerformClick(); step();
        mv.Timeline.Key(Keys.Home); step();
        mv.Preview.BackButton.PerformClick(); step();
        mv.Timeline.Key(Keys.End); step();
        mv.Preview.HomeButton.PerformClick(); step();
        Check("gui steps: > > < Right Left End > Home < End |< (game frame : source frame)", steps,
              new[] { "6:4.5", "7:5", "6:4.5", "7:5", "6:4.5", "26:19", "26:19", "0:0", "0:0", "26:19", "0:0" });

        // the rate list: a row at the playhead, edits are the user's, the data set switch, Fill (the Motion rate tab)
        mv.ShowTab("rate");
        mv.ShowGameFrame(13);                         // t = 13: T9 = 3 + 4 + 4 x 4/3 = 12.33, so frame 9 + (13 - 12.33) / (4/3) = 9.5
        var sample = mv.Timing.At(13);
        mv.RateValueBox.Value = 0.5m;
        mv.RateAddAtPlayhead.PerformClick();
        var en = form.Project.Mapping.Slot("body", "C01AttackS3S");
        Check("gui rates: 'Add at playhead' adds the frame the playhead is in, the user's", F(sample.ClipFrame) + " | " + string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate) + (r.Origin == null ? " yours" : ""))) +
              " | " + mv.RateList.Items[3].SubItems[2].Text, "9.5 | 0:2, 3:1, 5:1.5, 9:0.5 yours | yours");
        Check("gui rates: the result with it (0 1 2 3 | 3.5 4 4.5 5 | 5.75 .. 8.75, 9.5 (frame 9's row reached in mid-step) | 0.25 a frame to 19: 38 more = 52)", mv.Timing.Total, 52);
        mv.FirstBox.Value = 1;
        Check("gui rates: a trim keeps the user's rows", string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))), "0:2, 3:1, 5:1.5, 9:0.5");
        mv.FirstBox.Value = 0;
        mv.RateList.Items[1].Selected = true;
        Check("gui rates: a selected row in the boxes", mv.RateFromBox.Value + " " + F((double)mv.RateValueBox.Value), "3 1");
        mv.RateValueBox.Value = 1.25m;
        mv.RateChange.PerformClick();
        Check("gui rates: Change makes the row the user's", mv.RateList.Items[1].SubItems[1].Text + " " + mv.RateList.Items[1].SubItems[2].Text, "1.25 yours");
        mv.RateList.Items[3].Selected = true;
        mv.RateRemove.PerformClick();
        Check("gui rates: Remove", mv.RateList.Items.Count, 3);
        mv.RatesFromBox.SelectedIndex = 1;
        Check("gui rates: another set picked in 'Rates from'", en.RatesFrom + " | " + string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))), "PL_ANM_WAVE_B | 0:1, 10:3");
        mv.Timeline.ClickFrame(13);
        Check("gui hitboxes: that set has none; its hit bar", mv.Preview.SourceView.Scene.Hitboxes.Count + " | " + string.Join(" ", mv.Timeline.Hits.Select(h => F(h.Item1) + "-" + F(h.Item2))), "0 | 12-14");
        mv.RatesFromBox.SelectedItem = MovesetPage.RatesNone;
        Check("gui rates: none / manual: the data's rows go, rates_from \"\"", en.Rates.Count + " '" + en.RatesFrom + "' " + mv.Timing.Total, "0 '' 39");
        mv.RatesFromBox.SelectedIndex = 0;
        mv.RateFill.PerformClick();
        Check("gui rates: 'Fill from the clip's data'", en.RatesFrom + " | " + string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))), "PL_ANM_WAVE_A | 0:2, 3:1, 5:1.5");
        mv.Preview.Bones.Checked = true;
        mv.ShowGameFrame(8);
        Pump();
        SaveView(mv.Preview, Path.Combine(pics, "8_hitboxes_mapped.png"));
        mv.Preview.Bones.Checked = false;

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

        // play / loop in game frames: trimmed to 4 - 8 the data's rows follow ({4: 1, 5: 1.5}): 2 + 4 x 4/3 = 7.33 -> 8
        mv.FirstBox.Value = 4;
        mv.LastBox.Value = 8;
        Check("gui play: trimmed: the rows follow the trim, 7 real frames (4 4.5 5 5.75 6.5 7.25 8)", string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))) + " | " + mv.Timing.Total, "4:1, 5:1.5 | 7");
        mv.ShowGameFrame(5);
        var seenFrames = new List<string>();
        for (int i = 0; i < 6; i++) { mv.Advance(); seenFrames.Add(mv.GameFrame + ":" + mv.Timeline.Current); }
        Check("gui play: Play loops the slot's game frames (game frame : the timeline's clip frame)", seenFrames, new[] { "6:8", "0:4", "1:4", "2:5", "3:6", "4:6" });
        mv.Advance(2);
        Check("gui play: frames due at once (a slow frame skips, it doesn't slow down)", mv.GameFrame, 6);
        mv.Preview.LoopBox.Checked = false;
        mv.Preview.Playing = true;
        Check("gui play: without loop, Play on the last game frame starts over", mv.GameFrame + " " + mv.Preview.Playing, "0 True");
        mv.ShowGameFrame(6);
        mv.Advance();
        Check("gui play: without loop, play stops on the last game frame", mv.GameFrame + " " + mv.Preview.Playing, "6 False");
        mv.Preview.LoopBox.Checked = true;
        mv.ShowGameFrame(0);
        mv.Preview.Playing = true;
        var clock = System.Diagnostics.Stopwatch.StartNew();
        int moved = 0, last = mv.GameFrame;
        while (clock.ElapsedMilliseconds < 400) { Application.DoEvents(); System.Threading.Thread.Sleep(5); if (mv.GameFrame != last) { moved++; last = mv.GameFrame; } }
        mv.Preview.Playing = false;
        True("gui play: the play clock moves the game frame (60 a second)", moved >= 3, moved + " changes in 0.4 s");
        PlayLoopChecks(form, mv);
        mv.Timeline.ClickFrame(7);
        // the 2D view stays available, and is the fallback
        mv.Preview.Mode = PreviewPanel.Show2D;
        Pump();
        True("gui 3D: '2D skeletons' shows the old view", mv.Preview.Flat.Visible && !mv.Preview.SourceView.Visible);
        Save(form, Path.Combine(pics, "9_moveset_2d.png"));
        mv.Preview.Mode = PreviewPanel.ShowBoth;
        LayoutChecks(form, mv, pics);
        mv.Preview.Fallback("test: the 3D view isn't available");
        Pump();
        Check("gui 3D: the fallback: a message and the 2D view", mv.Preview.Message.Text + " | " + mv.Preview.Mode + " " + mv.Preview.Flat.Visible,
              "test: the 3D view isn't available | 2D skeletons True");
        form.Project.Dirty = false;
        form.Close();
    }

    /// <summary>Play through several loops (the user's "the preview stalls after 1 loop"): two pieces, the rates, a trim
    /// and a hold, at every speed, through the page's own tick (PreviewPanel.PlayTick) on a clock the test sets, then on the
    /// real timer.</summary>
    static void PlayLoopChecks(MainForm form, MovesetPage mv)
    {
        var en = form.Project.Mapping.Slot("body", "C01AttackS3S");
        mv.AddPiece(en.Pieces[0].Source, "Armature|Wave", 10, 15);
        mv.HoldBox.Value = 3;
        int total = mv.TotalFrames;
        var t = mv.Timing;
        Check("gui play loops: the slot: two pieces (4-8, 10-15), the rates, a hold of 3", en.Pieces.Count + " pieces, " + string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))) + ", hold " + t.Hold + ", " + total + " game frames",
              "2 pieces, 4:1, 5:1.5, 9:1.5, hold 3, " + total + " game frames");
        True("gui play loops: the hold and the second piece are in the loop", t.Hold == 3 && t.At(total - 1).Held && t.At(t.Length - 1).Piece == 1, total + " " + t.Length);
        var realNow = mv.Preview.Now;
        double now = 1000.25;
        mv.Preview.Now = () => now;
        mv.Preview.LoopBox.Checked = true;
        try
        {
            for (int k = 0; k < PreviewPanel.Speeds.Length; k++)
            {
                string sp = PreviewPanel.Speeds[k];
                mv.Preview.SpeedBox.SelectedIndex = k;
                double speed = mv.Preview.Speed;
                mv.ShowGameFrame(0);
                mv.Preview.Playing = true;
                // a tick a game frame: every frame in turn, back to 0 at each loop's end, 4 loops
                var seen = new List<int>();
                var pieces = new List<string>();
                var titles = new List<string>();
                int wraps = 0, prev = mv.GameFrame;
                for (int i = 1; i <= 4 * total; i++)
                {
                    now += 1 / (SlotTiming.GameFps * speed);
                    mv.Preview.PlayTick();
                    seen.Add(mv.GameFrame);
                    if (mv.GameFrame < prev) wraps++;
                    prev = mv.GameFrame;
                    int sel = mv.Pieces.SelectedIndices.Count > 0 ? mv.Pieces.SelectedIndices[0] : -1;
                    pieces.Add(sel == t.At(mv.GameFrame).Piece ? "" : mv.GameFrame + ":" + sel);
                    titles.Add(mv.Preview.SourceView.Scene.Title);
                }
                Check("gui play loops " + sp + ": a tick a game frame plays every frame and wraps to 0, 4 loops", string.Join(" ", seen),
                      string.Join(" ", Enumerable.Range(1, 4 * total).Select(i => i % total)));
                Check("gui play loops " + sp + ": wraps, still playing", wraps + " " + mv.Preview.Playing + " " + mv.Preview.Clock.Loops, "4 True 4");
                Check("gui play loops " + sp + ": the piece list follows every frame of every loop", string.Join("", pieces), "");
                // after each wrap the views move on: frames 0, 1, 2 of every loop show different source frames
                var after = Enumerable.Range(1, 3).Select(l => l * total - 1).Select(w => titles[w] != titles[w + 1] && titles[w + 1] != titles[w + 2]).ToList();
                True("gui play loops " + sp + ": the source view changes after each wrap", after.All(x => x), string.Join(",", after));
                // ticks of the Windows timer's 15.6 ms (with a late one now and then): the frame the time says
                mv.ShowGameFrame(0);
                double t0 = now;
                var bad = new List<string>();
                wraps = 0; prev = 0;
                for (int i = 1; now - t0 < 3.5 * total / (SlotTiming.GameFps * speed); i++)
                {
                    now += 0.015625 + (i % 13 == 0 ? 0.09 : 0);
                    mv.Preview.PlayTick();
                    long due = (long)Math.Floor((now - t0) * SlotTiming.GameFps * speed + 1e-9);
                    if (mv.GameFrame != (int)(due % total)) bad.Add(F(now - t0) + ":" + mv.GameFrame + "!=" + due % total);
                    if (mv.GameFrame < prev) wraps++;
                    prev = mv.GameFrame;
                }
                Check("gui play loops " + sp + ": 15.6 ms ticks show the frame the time says through 3 loops", string.Join(" ", bad), "");
                True("gui play loops " + sp + ": 15.6 ms ticks wrap 3 times", wraps >= 3 && mv.Preview.Playing, wraps + " wraps");
                mv.Preview.Playing = false;
            }
            // without loop: play ends on the last frame and stops; a click while playing moves play there
            mv.Preview.SpeedBox.SelectedIndex = 3;
            mv.Preview.LoopBox.Checked = false;
            mv.ShowGameFrame(total - 3);
            // the base near its end too (play stops once both sides have ended; where earlier tests left it varies)
            mv.ShowBaseGameFrame(mv.BaseGameFrames - 3);
            mv.Preview.Playing = true;
            now += 5 / 60.0;
            mv.Preview.PlayTick();
            Check("gui play loops: without loop, play stops on the last frame", mv.GameFrame + " " + mv.Preview.Playing, (total - 1) + " False");
            mv.Preview.LoopBox.Checked = true;
            mv.Preview.Playing = true;
            Check("gui play loops: Play again starts from the frame shown (loop on)", mv.GameFrame + " " + mv.Preview.Clock.StartFrame, (total - 1) + " " + (total - 1));
            now += 1 / 60.0;
            mv.Preview.PlayTick();
            Check("gui play loops: ... and wraps", mv.GameFrame, 0);
            mv.Timeline.ClickFrame(6);
            int clicked = mv.GameFrame;
            now += 2 / 60.0;
            mv.Preview.PlayTick();
            Check("gui play loops: a click while playing: play goes on from there", mv.GameFrame, clicked + 2);
            mv.Preview.Playing = false;
            SeparateClockChecks(mv, en, () => now, x => now = x);
        }
        finally { mv.Preview.Now = realNow; }

        // the real timer (WinForms' Timer; Mono's here): 4 loops at 2x and at 1x, the frame changing after every wrap
        foreach (int k in new[] { 4, 3 })
        {
            mv.Preview.SpeedBox.SelectedIndex = k;
            mv.ShowGameFrame(0);
            mv.Preview.Playing = true;
            var clock = System.Diagnostics.Stopwatch.StartNew();
            var frames = new List<int> { mv.GameFrame };
            double secs = 4.2 * total / (SlotTiming.GameFps * mv.Preview.Speed);
            while (clock.Elapsed.TotalSeconds < secs) { Application.DoEvents(); System.Threading.Thread.Sleep(3); if (mv.GameFrame != frames[frames.Count - 1]) frames.Add(mv.GameFrame); }
            mv.Preview.Playing = false;
            var wrapAt = Enumerable.Range(1, frames.Count - 1).Where(i => frames[i] < frames[i - 1]).ToList();
            bool movesOn = wrapAt.All(i => i + 1 >= frames.Count || frames[i + 1] > frames[i]);     // (the last change may be a wrap)
            True("gui play loops (real timer, " + PreviewPanel.Speeds[k] + "): 3+ wraps in " + F(secs) + " s, the frame moving on after each",
                 wrapAt.Count >= 3 && movesOn, wrapAt.Count + " wraps: " + string.Join(" ", frames));
        }
        mv.HoldBox.Value = 0;
        mv.Pieces.Items[1].Selected = true;
        mv.RemovePiece();
    }

    /// <summary>The streamlined moveset page (v0.3.1): every control still on the page (in its group: the header, the
    /// preview's bar and views, the timeline, the tabs, the Slots menu), the preview most of the editor at 1600x1000 and
    /// 1280x720.</summary>
    static void LayoutChecks(MainForm form, MovesetPage mv, string pics)
    {
        var pv = mv.Preview;
        mv.Preview.Mode = PreviewPanel.ShowBoth;
        var controls = new Dictionary<string, Control>
        {
            { "use: undecided / base / source", mv.UseNone }, { "", mv.UseBase }, { " ", mv.UseSource },
            { "clip: picker", mv.ClipPicker }, { "clip: pieces", mv.Pieces }, { "clip: first", mv.FirstBox }, { "clip: last", mv.LastBox },
            { "clip: speed", pv.SpeedBox }, { "clip: hitboxes", pv.HitboxBox },
            { "rate: list", mv.RateList }, { "rate: from", mv.RateFromBox }, { "rate: value", mv.RateValueBox }, { "rate: add", mv.RateAdd },
            { "rate: change", mv.RateChange }, { "rate: remove", mv.RateRemove }, { "rate: at playhead", mv.RateAddAtPlayhead },
            { "rate: fill", mv.RateFill }, { "rate: rates from", mv.RatesFromBox },
            { "base: speed", pv.BaseSpeedBox }, { "base: hitboxes", pv.BaseHitboxBox }, { "base: info", mv.BaseInfo }, { "link", pv.LinkBox },
            { "output: length", mv.LengthMode }, { "output: frames", mv.LengthFrames }, { "output: hold", mv.HoldBox }, { "output: yaw", mv.YawBox },
            { "output: yaw default", mv.YawDefault }, { "output: height", mv.HeightBox }, { "output: height on", mv.HeightOn }, { "notes", mv.Notes },
            { "play", pv.PlayButton }, { "home", pv.HomeButton }, { "back", pv.BackButton }, { "forward", pv.ForwardButton }, { "end", pv.EndButton },
            { "loop", pv.LoopBox }, { "show", pv.ShowBox }, { "front", pv.FrontButton }, { "side", pv.SideButton }, { "reset", pv.ResetButton },
            { "skeleton", pv.Bones }, { "timeline", mv.Timeline }, { "result", mv.Result }, { "find", mv.Filter }, { "undecided only", mv.UndecidedOnly },
            { "slots", mv.SlotsButton },
        };
        Check("gui layout: every control is on the page", string.Join(", ", controls.Where(kv => kv.Value.FindForm() != form).Select(kv => kv.Key)), "");
        Check("gui layout: the tabs (the Mapper's, then the Hitbox Viewer's lists and the scripts, as Sm4shCommand's)", string.Join(" | ", mv.EditorTabs.TabPages.Cast<TabPage>().Select(t => t.Text)),
              "Clip | Motion rate | Base fighter | Output | Notes | Hitboxes | Effects | Game | Effect | Sound | Expression");
        Check("gui layout: the Slots menu", string.Join(" | ", mv.SlotsMenu.Items.Cast<ToolStripItem>().Select(i => i.Text)),
              "New slot... | Remove this new slot | Keep the base for every undecided slot");
        Func<Control, int> group = c => mv.ClipTab.Contains(c) ? 1 : mv.RateTab.Contains(c) ? 2 : mv.BaseTab.Contains(c) ? 3 : mv.OutputTab.Contains(c) ? 4 : mv.NotesTab.Contains(c) ? 5 : 0;
        Check("gui layout: the editors in their tabs (clip 1, rate 2, base 3, output 4, notes 5)",
              string.Join(" ", new Control[] { mv.ClipPicker, mv.Pieces, mv.FirstBox, mv.RateList, mv.RateAdd, mv.RatesFromBox, mv.BaseInfo, mv.LengthMode, mv.HoldBox, mv.YawBox, mv.HeightBox, mv.Notes }.Select(group)),
              "1 1 1 2 2 2 3 4 4 4 4 5");
        foreach (var size in new[] { new Size(1600, 1000), new Size(1280, 720) })
        {
            form.Location = Point.Empty;
            form.Size = size;
            Pump();
            mv.UpdatePreview();
            Pump();
            int editorH = mv.EditorTabs.Height + mv.Timeline.Height + mv.Result.Height, previewH = pv.Height;
            var vs = pv.SourceView;
            True("gui layout " + size.Width + "x" + size.Height + ": the preview gets most of the editor's height, each view a usable size",
                 previewH > editorH && vs.Width >= 300 && vs.Height >= 200 && pv.BaseView.Width >= 300, "preview " + pv.Width + "x" + previewH + ", the rest " + editorH +
                 ", views " + vs.Width + "x" + vs.Height + " / " + pv.BaseView.Width + "x" + pv.BaseView.Height);
            True("gui layout " + size.Width + "x" + size.Height + ": the tab rows fit (no control cut off on the right)",
                 new Control[] { mv.LastBox, mv.RateFill, mv.RateAddAtPlayhead, mv.HoldBox, mv.HeightBox, pv.LinkBox, pv.BaseHitboxBox }.All(c => c.Parent.RectangleToScreen(c.Bounds).Right <= form.RectangleToScreen(form.ClientRectangle).Right),
                 string.Join(", ", new Control[] { mv.LastBox, mv.RateFill, mv.RateAddAtPlayhead, mv.HoldBox, mv.HeightBox, pv.LinkBox, pv.BaseHitboxBox }.Select(c => c.Name + c.Parent.RectangleToScreen(c.Bounds).Right)));
            foreach (var tab in new[] { "clip", "rate", "base", "output" })
            {
                mv.ShowTab(tab);
                Pump();
                Save(form, Path.Combine(pics, "10_layout_" + size.Width + "x" + size.Height + "_" + tab + ".png"));
                if (tab == "rate")
                    True("gui layout " + size.Width + "x" + size.Height + ": the rate list shows at least 3 rows, beside the boxes",
                         mv.RateList.Height >= 60 && mv.RateList.Right <= mv.RateFromBox.Parent.Parent.Left + 1, "list " + mv.RateList.Bounds + ", boxes " + mv.RateFromBox.Parent.Parent.Bounds);
            }
            mv.ShowTab("clip");
        }
        form.Size = new Size(1600, 1000);
        Pump();
    }

    /// <summary>The clip and the base fighter on their own clocks (v0.3.1, "make the playback speed / motion rate selection
    /// for the clips separate from the one from the base fighter"): the clip's motion rate and speed changed while playing
    /// leave the base's frames as its own clock says, and the base's speed leaves the clip's, each through 3+ loops.</summary>
    static void SeparateClockChecks(MovesetPage mv, SlotEntry en, Func<double> now, Action<double> setNow)
    {
        var pv = mv.Preview;
        pv.Linked = false;
        pv.SpeedBox.SelectedIndex = 3;           // the clip 1x
        pv.BaseSpeedBox.SelectedIndex = 2;       // the base 1/2x
        mv.ShowGameFrame(0);
        mv.ShowBaseGameFrame(0);
        int baseTotal = mv.BaseGameFrames;
        pv.Playing = true;
        // expected: each side from where its clock was (re)started, at its speed, wrapped into its own game frames
        double clipT0 = now(), baseT0 = now();
        int clipF0 = 0, baseF0 = 0;
        double clipSpeed = 1, baseSpeed = 0.5;
        Func<int> clipTotal = () => mv.TotalFrames;
        Func<int> clipWant = () => (int)((clipF0 + (long)Math.Floor((now() - clipT0) * 60 * clipSpeed + 1e-9)) % clipTotal());
        Func<int> baseWant = () => (int)((baseF0 + (long)Math.Floor((now() - baseT0) * 60 * baseSpeed + 1e-9)) % baseTotal);
        Func<double, string> run = secs =>
        {
            var bad = new List<string>();
            int clipWraps = 0, baseWraps = 0, pc = mv.GameFrame, pb = mv.BaseGame;
            double end = now() + secs;
            while (now() < end)
            {
                setNow(now() + 1 / 240.0);
                pv.PlayTick();
                if (mv.GameFrame != clipWant()) bad.Add("clip " + mv.GameFrame + "!=" + clipWant());
                if (mv.BaseGame != baseWant()) bad.Add("base " + mv.BaseGame + "!=" + baseWant());
                if (mv.GameFrame < pc) clipWraps++;
                if (mv.BaseGame < pb) baseWraps++;
                pc = mv.GameFrame; pb = mv.BaseGame;
            }
            return clipWraps + " clip / " + baseWraps + " base loops" + (bad.Count > 0 ? ": " + string.Join(", ", bad.Take(6)) : "");
        };
        // 3+ loops of the base at 1/2x (28 game frames: 0.93 s each)
        string r1 = run(3.3);
        Check("gui separate: the clip at 1x, the base at 1/2x, each on its own game frames, every tick where its own clock says (3.3 s)", r1, "11 clip / 3 base loops");
        // the clip's motion rate changed while playing: the clip's length changes, the base's frames go on as before
        int oldTotal = mv.TotalFrames;
        mv.ShowTab("rate");
        mv.RateFromBox.Value = 10;
        mv.RateValueBox.Value = 0.5m;
        mv.RateAdd.PerformClick();
        mv.ShowTab("clip");
        clipT0 = now(); clipF0 = mv.GameFrame;           // the clip plays on from the frame shown, on its new length
        Check("gui separate: a clip rate row added while playing changes the clip's length only", (mv.TotalFrames != oldTotal) + " " + baseTotal + " " + mv.BaseGameFrames, "True 28 28");
        string r2 = run(3.3);
        Check("gui separate: after the clip's rate change the base's frames are its clock's, unchanged; the clip loops on its new length (3.3 s)", r2, "7 clip / 4 base loops");
        // the clip's speed changed: the base goes on unchanged
        pv.SpeedBox.SelectedIndex = 4;                   // the clip 2x
        clipT0 = now(); clipF0 = mv.GameFrame; clipSpeed = 2;
        string r3 = run(3.3);
        Check("gui separate: the clip's speed changed to 2x: the base's frames unchanged (3.3 s)", r3, "14 clip / 3 base loops");
        // the base's speed changed: the clip's frames go on exactly as before (its clock isn't restarted)
        pv.BaseSpeedBox.SelectedIndex = 4;               // the base 2x
        baseT0 = now(); baseF0 = mv.BaseGame; baseSpeed = 2;
        string r4 = run(1.6);
        Check("gui separate: the base's speed changed to 2x: the clip's frames unchanged (its clock not restarted), the base at 2x (1.6 s)", r4, "7 clip / 7 base loops");
        Check("gui separate: the speeds are viewing settings, not mapping data (the slot's rates: the clip's)", pv.SpeedBox.SelectedItem + " " + pv.BaseSpeedBox.SelectedItem + " | " +
              string.Join(", ", en.Rates.Select(r => r.From + ":" + F(r.Rate))), "2x 2x | 4:1, 5:1.5, 9:1.5, 10:0.5");
        pv.Playing = false;
        // link: the base speed box follows the clip's and is greyed; the base at the clip's point
        pv.Linked = true;
        pv.SpeedBox.SelectedIndex = 1;
        Check("gui link: linked: the base's speed is the clip's, its box greyed", pv.BaseSpeedBox.SelectedIndex + " " + pv.BaseSpeedBox.Enabled + " " + F(pv.BaseSpeed), "1 False 0.25");
        pv.Linked = false;
        Check("gui link: unlinked again: the base's own speed box", pv.BaseSpeedBox.Enabled + " " + F(pv.BaseSpeed), "True 0.25");
        pv.SpeedBox.SelectedIndex = 3;
        pv.BaseSpeedBox.SelectedIndex = 3;
        mv.ShowTab("rate");
        mv.RateList.Items[mv.RateList.Items.Count - 1].Selected = true;
        mv.RateRemove.PerformClick();
        mv.ShowTab("clip");
    }

    /// <summary>The base view's own hitboxes (v0.3.1): the base fighter's game script, its "hitboxes" box (on by default,
    /// apart from the clip's), its hit frames on the timeline's second row, its own game frame and speed.</summary>
    static void BaseViewChecks(MovesetPage mv, string pics)
    {
        var pv = mv.Preview;
        Check("gui base hitboxes: the base view's box, on by default, apart from the clip's", pv.BaseHitboxBox.Checked + " " + pv.BaseView.Options.Hitboxes + " " + pv.Linked, "True True False");
        // the base on its own clock: its game frame 5 (FRAME 5 .. WAIT 3: 0-based 4-6) whatever the clip shows
        int clipFrame = mv.GameFrame;
        mv.ShowBaseGameFrame(5);
        var bs = pv.BaseView.Scene;
        Check("gui base hitboxes: base game frame 5: the sphere and the capsule, the viewer's colours; the clip's frame unchanged",
              string.Join(" | ", bs.Hitboxes.Select(h => h.Label + " " + h.Shape + " " + h.Color.ToArgb().ToString("X8"))) + " | clip " + (mv.GameFrame == clipFrame),
              "0 sphere FFFF2828 | 1 capsule FFFF9614 | clip True");
        Check("gui base hitboxes: the base view's title (anim frame, game frame)", bs.Title, "base: testbase AttackS3S, frame 6 / 28, anim 6");
        Check("gui base hitboxes: the base's frame bar (real frame, anim: Sm4shCommand's)", pv.BaseBar.Counter, "frame 6 / 28, anim 6");
        Pump();
        int on = Drawn(pv.BaseView);
        pv.BaseHitboxBox.Checked = false;
        int off = Drawn(pv.BaseView);
        True("gui base hitboxes: unticked, the base view draws none; the clip's box unchanged", off < on && !pv.BaseView.Options.Hitboxes && pv.HitboxBox.Checked && pv.SourceView.Options.Hitboxes, on + " / " + off);
        pv.BaseHitboxBox.Checked = true;
        Pump();
        SaveView(pv, Path.Combine(pics, "7_base_hitboxes.png"));
        mv.ShowBaseGameFrame(11);
        Check("gui base hitboxes: game frame 11: the grab box (purple)", string.Join(" ", pv.BaseView.Scene.Hitboxes.Select(h => h.Label + " " + h.Color.ToArgb().ToString("X8"))), "grab 0 FF963CC8");
        mv.ShowBaseGameFrame(8);
        Check("gui base hitboxes: game frame 8: none live", pv.BaseView.Scene.Hitboxes.Count, 0);
        // the timeline's second row: the base's hit frames at the same point of the slot, labelled with the slot's game frames
        // (the slot's game frames 4-6 and 11-12 are the base's at the same point: 4 x 27/26 = 4.15 -> 4 ... 12.46 -> 12)
        Check("gui base hitboxes: the timeline's base row (clip frames, the slot's game frames)", string.Join(" ", mv.Timeline.BaseHits.Select(h => F(h.Item1) + "-" + F(h.Item2) + " " + h.Item3)),
              "3.5-4.5 base f5-7 8-8.75 base f12-13");
        Console.WriteLine("     base row: " + string.Join(" ", mv.Timeline.BaseHits.Select(h => F(h.Item1) + "-" + F(h.Item2) + " " + h.Item3)) + " (slot " + mv.TotalFrames + " game frames, base " + mv.BaseGameFrames + ")");
        mv.ShowTab("base");
        True("gui base hitboxes: the Base fighter tab lists the run and the hit frames", mv.BaseInfo.Text.Contains("28 real frames") && mv.BaseInfo.Text.Contains("real frames 5-7, 12-13"), mv.BaseInfo.Text);
        mv.ShowTab("clip");
        // linked: the base at the clip's point (the slot's 27 game frames on the base's 28: proportional)
        pv.Linked = true;
        mv.ShowGameFrame(13);
        Check("gui link: linked, the base shows the clip's point of the slot (13 / 26 -> 14 / 27)", mv.BaseGame, 14);
        pv.Linked = false;
        mv.ShowBaseGameFrame(0);
        mv.ShowGameFrame(clipFrame);
    }

    /// <summary>(v0.4.0) The pieces made like Sm4shCommand's: the frame bars (real frame and animation frame, typed), the base's
    /// effects (its view, the mapped view, the timeline's row), the Hitboxes and Effects lists, the read-only scripts.</summary>
    static void SmashViewerChecks(MovesetPage mv, string pics)
    {
        var pv = mv.Preview;
        int keep = mv.GameFrame;
        // the clip's bar: a real frame typed, a clip frame typed (6 is passed in mid-step: the first real frame reaching it shows 6.5)
        pv.SourceBar.FrameBox.Value = 6;
        Check("gui frame bar: a typed real frame (6) shows game frame 5: clip frame 4", mv.GameFrame + " | " + pv.SourceBar.Counter, "5 | frame 6 / 27, clip frame 4");
        pv.SourceBar.AnimBox.Value = 6;
        Check("gui frame bar: a typed clip frame (6) goes to the first real frame that reaches it (10: 6.5)", (mv.GameFrame + 1) + " | " + pv.SourceBar.Counter, "10 | frame 10 / 27, clip frame 6.5");
        pv.SourceBar.Slider.Value = 3;
        pv.SourceBar.Prev.PerformClick();
        Check("gui frame bar: the slider and '<' (real frames)", (mv.GameFrame + 1) + " " + mv.Timeline.Readout.Split('|')[0].Trim(), "2 frame 2 / 27");
        // the base's bar: its real frame and Sm4shCommand's anim
        pv.BaseBar.FrameBox.Value = 12;
        Check("gui frame bar: the base's typed real frame 12 (the grab box)", mv.BaseGame + " " + pv.BaseBar.Counter + " | " + string.Join(" ", pv.BaseView.Scene.Hitboxes.Select(h => h.Label)),
              "11 frame 12 / 28, anim 12 | grab 0");
        pv.BaseBar.AnimBox.Value = 5;
        Check("gui frame bar: the base's typed anim 5 -> its real frame 5", mv.BaseGame + " " + pv.BaseBar.Counter, "4 frame 5 / 28, anim 5");
        // the base's effects (effect.bin): markers in its view, the trail, the checkbox
        mv.ShowBaseGameFrame(6);
        var bs = pv.BaseView.Scene;
        Check("gui effects: the base view on real frame 7: the following effect, the one-shot, the sword trail",
              string.Join(" | ", bs.Effects.Select(e => e.Label.Split(' ')[0] + (e.OneShot ? " one-shot" : " follow") + " " + e.Color.R + "," + e.Color.G + "," + e.Color.B)) + " | trails " + bs.Trails.Count,
              "0x1000009 follow 255,51,51 | 0x1000013 one-shot 70,110,200 | trails 1");
        Pump();
        int withFx = Drawn(pv.BaseView);
        SaveView(pv, Path.Combine(pics, "12_base_effects.png"));
        pv.BaseEffectBox.Checked = false;
        int withoutFx = Drawn(pv.BaseView);
        True("gui effects: unticked, the base view draws no effect markers", !pv.BaseView.Options.Effects && withoutFx < withFx, withFx + " / " + withoutFx);
        pv.BaseEffectBox.Checked = true;
        Check("gui effects: the clip's effects box: off and greyed (the clip's data has none)", pv.EffectBox.Enabled + " " + pv.EffectBox.Checked + " " + pv.SourceView.Options.Effects, "False False False");
        // the mapped view: the base's effects at the same point of the slot on the mapped bones
        mv.ShowGameFrame(6);
        Check("gui effects: the mapped view (the base's effects at the slot's point, real frame 7)", mv.BaseGameOf(6) + " " + pv.MappedView.Scene.Effects.Count, "6 2");
        pv.MappedEffectBox.Checked = false;
        Check("gui effects: the mapped view's box off: none", pv.MappedView.Scene.Effects.Count, 0);
        pv.MappedEffectBox.Checked = true;
        Check("gui effects: the timeline's effects row (the base's effects and trail at the slot's point)", mv.Timeline.Effects.Count + " " + mv.Timeline.Effects.Count(x => x.Item3.StartsWith("trail")), "3 1");
        // the Hitboxes tab: the Hitbox Viewer's list, the picked one drawn picked, its details
        mv.ShowBaseGameFrame(5);
        mv.ShowTab("hitboxes");
        Pump();
        var g = mv.HitGrid;
        Check("gui hitboxes tab: the viewer's columns and rows (real frame 6)", string.Join(",", g.Columns.Cast<DataGridViewColumn>().Select(c => c.HeaderText)) + " | " +
              string.Join(" ; ", g.Rows.Cast<DataGridViewRow>().Select(r => r.Cells[0].Value + " " + r.Cells[1].Value + " " + r.Cells[2].Value + " " + r.Cells[6].Value)),
              "ID,Damage,Angle,KBG,WBKB,BKB,Size,Bone,Hitlag,SDI,Shield,Effect,Extras,Command,Outcome | 0 9 361 3.5 ; 1 7 361 2");
        g.ClearSelection();
        g.Rows[1].Selected = true;
        Pump();
        Check("gui hitboxes tab: pick one: drawn picked, its details", mv.SelectedHitbox + " " + string.Join(",", pv.BaseView.Scene.Hitboxes.Select(h => h.Label + (h.Selected ? "*" : ""))) + " | " +
              mv.HitDetails.Text.Split('\r')[0], "1 0,1* | Hitbox 1: Extended_Hitbox (game script), out from game frame 5");
        Save(mv.FindForm(), Path.Combine(pics, "12_hitboxes_tab.png"));
        // the Effects tab
        mv.ShowBaseGameFrame(6);
        mv.ShowTab("effects");
        Pump();
        var eg = mv.EffectGrid;
        Check("gui effects tab: the rows (id, kind, real frames and how long it lasts)", string.Join(" ; ", eg.Rows.Cast<DataGridViewRow>().Select(r => r.Cells[1].Value + " " + r.Cells[8].Value + " " + r.Cells[9].Value)),
              "0x1000009 follow 2-9 (until turned off) ; 0x1000013 one-shot 5-23 (life not known: 20 frames) ;  trail (blur 4) 6-14");
        eg.ClearSelection();
        eg.Rows[0].Selected = true;
        Pump();
        Check("gui effects tab: pick one: drawn picked", mv.SelectedEffect + " " + string.Join(",", pv.BaseView.Scene.Effects.Select(e => e.Index + (e.Selected ? "*" : ""))), "0 0*,1");
        Save(mv.FindForm(), Path.Combine(pics, "12_effects_tab.png"));
        // the scripts, read only, the frame's block marked; a line clicked goes to its frame
        mv.ShowTab("effect");
        Pump();
        var ev = mv.ScriptViews["effect"];
        True("gui scripts: the Effect tab: the base's effect script as Sm4shCommand shows it, read only",
             ev.HasScript && ev.ReadOnly && ev.Text.Contains("External_Graphic(") && ev.Text.Contains("Sword_Glow("), ev.Text);
        True("gui scripts: real frame 7: the block from FRAME(Frames=6) marked (the trail's start)", ev.MarkedText.StartsWith("FRAME(Frames=6") && ev.MarkedText.Contains("Sword_Glow("), ev.MarkedText);
        Save(mv.FindForm(), Path.Combine(pics, "12_effect_script.png"));
        int line = Enumerable.Range(0, ev.LinesCount).First(i => ev.Lines[i].Contains("Terminate_Graphic_Effect("));
        ev.ClickLine(line);
        Check("gui scripts: a line clicked (Terminate_Graphic_Effect, after FRAME 10): the base goes to its frame (real 10)", (mv.BaseGame + 1) + " " + ev.MarkedText.Split('\n')[0].Trim(), "10 FRAME(Frames=10)");
        mv.ShowTab("game");
        Pump();
        var gv = mv.ScriptViews["game"];
        mv.ShowBaseGameFrame(5);
        True("gui scripts: the Game tab on real frame 6: the hitboxes' block marked", gv.MarkedText.StartsWith("FRAME(Frames=5") && gv.MarkedText.Contains("Hitbox("), gv.MarkedText);
        mv.ShowTab("sound");
        Pump();
        Check("gui scripts: no sound.bin: the Sound tab says so", mv.ScriptViews["sound"].HasScript + " " + mv.ScriptViews["sound"].Text, "False // no sound script AttackS3S in sound.bin");
        mv.ShowTab("clip");
        mv.ShowBaseGameFrame(0);
        mv.ShowGameFrame(keep);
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
