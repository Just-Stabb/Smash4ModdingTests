// Sm4shCommand v1.7.2: a motion's script added to (and removed from) one of its four ACMD files in fighter mode (Add
// Script File / Remove Script File: ScriptFileSet, on the main window's open files, then its save: Export of each file),
// saved, read back; a missing file made from nothing; the Hitbox Viewer's scripts finding the new one. The editors
// (FastColoredTextBox) don't load on Mono: the script text goes in as the editor's compile would put it.
// Build (next to the built SM4SHCommand.exe / SALT.dll): csc -out:SfTest.exe -r:SALT.dll -r:SM4SHCommand.exe
// -r:<mono 4.5>/mscorlib.dll -r:<mono 4.5>/System.dll -r:<mono 4.5>/System.Core.dll -r:<mono 4.5>/System.Windows.Forms.dll
// -r:<mono 4.5>/System.Drawing.dll -r:FastColoredTextBox.dll -nostdlib script_files_test.cs
// Run: mono SfTest.exe Events.cfg ANIMCMD_BODY_DIR WORK_DIR   (ANIMCMD_BODY_DIR: a fighter's
// script/animcmd/body with game / effect / sound / expression.bin; copied into WORK_DIR, never changed)
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Windows.Forms;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;
using Sm4shCommand.Viewer;

class SfTest
{
    static int fails = 0, oks = 0;

    static void Check(string what, object got, object want)
    {
        bool ok = Equals(got, want);
        if (ok) oks++; else fails++;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : ": got " + got + " (want " + want + ")"));
    }

    /// <summary>An ACMD file read from a copy (SALT maps the file it reads).</summary>
    static ACMDFile Read(string path)
    {
        string copy = Path.GetTempFileName();
        File.Copy(path, copy, true);
        return new ACMDFile(copy);
    }

    static string Bytes(IScript s, Endianness e)
    {
        return BitConverter.ToString(((ACMDScript)s).Cast<ACMDCommand>().SelectMany(c => c.GetBytes(e)).ToArray());
    }

    static void CopyDir(string from, string to)
    {
        if (Directory.Exists(to)) Directory.Delete(to, true);
        Directory.CreateDirectory(to);
        foreach (var f in Directory.GetFiles(from)) File.Copy(f, Path.Combine(to, Path.GetFileName(f)));
    }

    /// <summary>The fighter folder as the main window opens it (OpenFighter: every .bin, path -> file).</summary>
    static SortedList<string, IScriptCollection> Open(string dir)
    {
        var files = new SortedList<string, IScriptCollection>();
        foreach (var p in Directory.EnumerateFiles(dir))
            if (p.EndsWith(".bin")) files.Add(p, Read(p));
        return files;
    }

    /// <summary>The main window's fighter-mode save: every file exported where it was opened from.</summary>
    static void Save(SortedList<string, IScriptCollection> files)
    {
        foreach (var pair in files) pair.Value.Export(pair.Key);
    }

    /// <summary>The script's text compiled into it, as the editor's TryApplyChanges does.</summary>
    static void Edit(ACMDFile f, uint crc, string text)
    {
        ((ACMDScript)f.Scripts[crc]).Serialize(text);
    }

    [STAThread]
    static int Main(string[] args)
    {
        var errors = new List<string>();
        ACMD_INFO.OverrideInfo(args[0], errors);
        string src = args[1], work = args[2];
        // 1. a script added to a file that has others: a motion with a game script and no effect script
        string d1 = Path.Combine(work, "add");
        CopyDir(src, d1);
        var game0 = Read(Path.Combine(src, "game.bin"));
        var fx0 = Read(Path.Combine(src, "effect.bin"));
        uint crc = game0.Scripts.Keys.First(k => !fx0.Scripts.ContainsKey(k) && ((ACMDScript)game0.Scripts[k]).Count > 1);
        Console.WriteLine("motion 0x" + crc.ToString("X8") + ": a game script, no effect script");
        var files = Open(d1);
        Check("before: no effect script", Sm4shCommand.ScriptFileSet.Has(files, d1, crc, "effect"), false);
        bool made;
        string path = Sm4shCommand.ScriptFileSet.Add(files, d1, crc, "effect", Sm4shCommand.ScriptFileSet.EndianOf(files, Endianness.Big), out made);
        Check("added to effect.bin (not a new file)", Path.GetFileName(path ?? "") + " " + made, "effect.bin False");
        Check("an empty script (Script_End)", ((ACMDScript)((ACMDFile)files[path]).Scripts[crc]).Count, 1);
        string text = "FRAME(Frames=3)\nGraphic_Effect2(Graphic=0x1000002, Bone=0, X=0, Y=5, Z=0, XRot=0, YRot=0, ZRot=0, Size=1, RandomX=0, " +
                      "RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)";
        Edit((ACMDFile)files[path], crc, text);
        // the Hitbox Viewer's scripts (the open files, before saving) give it, and it plays with the game script
        var vs = new ViewerScripts(d1, () => files);
        var got = vs.Get("effect", crc);
        Check("the Hitbox Viewer's effect script for the motion (unsaved)", got != null ? got.Count : -1, 3);
        var r = new HitboxRunner { GetScript = vs.Getter("game"), OneShotLife = id => 10 };
        r.Others = new List<HitboxRunner.ScriptSource> { new HitboxRunner.ScriptSource { Kind = "effect", Commands = got, GetScript = vs.Getter("effect") } };
        r.Run(vs.Get("game", crc), 10);
        Check("...played with the game script: its effect", string.Join(",", r.AllEffects.Select(e => "0x" + e.Id.ToString("X") + "@" + e.StartFrame + "/" + e.Script).ToArray()),
              "0x1000002@3/effect");
        Save(files);
        var fx1 = Read(Path.Combine(d1, "effect.bin"));
        Check("effect.bin: one more script", fx1.Scripts.Count, fx0.Scripts.Count + 1);
        Check("the new script is there", fx1.Scripts.ContainsKey(crc), true);
        var sc = fx1.Scripts.ContainsKey(crc) ? (ACMDScript)fx1.Scripts[crc] : null;
        Check("its commands (FRAME, the effect, Script_End)", sc != null ? string.Join(",", sc.Cast<ACMDCommand>().Select(c => c.Name).ToArray()) : "",
              "FRAME,Graphic_Effect2,Script_End");
        int same = fx0.Scripts.Keys.Count(k => fx1.Scripts.ContainsKey(k) && Bytes(fx0.Scripts[k], fx0.Endian) == Bytes(fx1.Scripts[k], fx1.Endian));
        Check("every other effect script byte-identical", same, fx0.Scripts.Count);
        Check("the other files byte-identical", File.ReadAllBytes(Path.Combine(d1, "game.bin")).SequenceEqual(File.ReadAllBytes(Path.Combine(src, "game.bin"))) &&
              File.ReadAllBytes(Path.Combine(d1, "sound.bin")).SequenceEqual(File.ReadAllBytes(Path.Combine(src, "sound.bin"))) &&
              File.ReadAllBytes(Path.Combine(d1, "expression.bin")).SequenceEqual(File.ReadAllBytes(Path.Combine(src, "expression.bin"))), true);
        // reopened: the motion has its effect script; removed again: the file as it was
        files = Open(d1);
        Check("reopened: the effect script", Sm4shCommand.ScriptFileSet.Has(files, d1, crc, "effect"), true);
        Check("removed", Sm4shCommand.ScriptFileSet.Remove(files, d1, crc, "effect"), true);
        Check("removed twice: nothing to remove", Sm4shCommand.ScriptFileSet.Remove(files, d1, crc, "effect"), false);
        Save(files);
        var fx2 = Read(Path.Combine(d1, "effect.bin"));
        Check("effect.bin: the script gone", fx2.Scripts.ContainsKey(crc), false);
        Check("effect.bin byte-identical to the original again", File.ReadAllBytes(Path.Combine(d1, "effect.bin")).SequenceEqual(File.ReadAllBytes(Path.Combine(src, "effect.bin"))), true);

        // 2. a file made from nothing: sound.bin missing from the folder
        string d2 = Path.Combine(work, "new");
        CopyDir(src, d2);
        File.Delete(Path.Combine(d2, "sound.bin"));
        files = Open(d2);
        path = Sm4shCommand.ScriptFileSet.Add(files, d2, crc, "sound", Sm4shCommand.ScriptFileSet.EndianOf(files, Endianness.Big), out made);
        Check("added to a new sound.bin", Path.GetFileName(path ?? "") + " " + made, "sound.bin True");
        Edit((ACMDFile)files[path], crc, "FRAME(Frames=2)\nSound_Effect(SFX=0x51)");
        Save(files);
        Check("sound.bin written", File.Exists(Path.Combine(d2, "sound.bin")), true);
        var b = File.ReadAllBytes(Path.Combine(d2, "sound.bin"));
        var g = File.ReadAllBytes(Path.Combine(src, "game.bin"));
        Check("its header: ACMD, the other files' version / endianness word", b.Length > 16 && b[0] == 'A' && b[1] == 'C' && b[2] == 'M' && b[3] == 'D' &&
              b.Skip(4).Take(4).SequenceEqual(g.Skip(4).Take(4)), true);
        var s2 = Read(Path.Combine(d2, "sound.bin"));
        Check("read back: one script, the motion's, same endianness", s2.Scripts.Count + " " + s2.Scripts.ContainsKey(crc) + " " + (s2.Endian == game0.Endian), "1 True True");
        Check("its commands", string.Join(",", ((ACMDScript)s2.Scripts[crc]).Cast<ACMDCommand>().Select(c => c.Name).ToArray()), "FRAME,Sound_Effect,Script_End");
        // the vanilla sound.bin's layout: a lone script written as the game's files are (header, the hash / offset table, the commands)
        Check("size: 0x10 header + 8 a script + its words x 4", b.Length, 0x10 + 8 + 4 * (2 + 2 + 1));
        // 3. the whole folder new: a script file for an article with only a game.bin
        string d3 = Path.Combine(work, "article");
        if (Directory.Exists(d3)) Directory.Delete(d3, true);
        Directory.CreateDirectory(d3);
        File.Copy(Path.Combine(src, "game.bin"), Path.Combine(d3, "game.bin"));
        files = Open(d3);
        foreach (var k in new[] { "effect", "sound", "expression" })
            Sm4shCommand.ScriptFileSet.Add(files, d3, crc, k, Sm4shCommand.ScriptFileSet.EndianOf(files, Endianness.Big), out made);
        Save(files);
        files = Open(d3);
        Check("article folder: four files, the motion in each", files.Count + " " + Sm4shCommand.ScriptFileSet.Kinds.All(k => Sm4shCommand.ScriptFileSet.Has(files, d3, crc, k)), "4 True");
        // 4. a little-endian folder (3DS files): the new file made little-endian as the others
        string d4 = Path.Combine(work, "little");
        if (Directory.Exists(d4)) Directory.Delete(d4, true);
        Directory.CreateDirectory(d4);
        Read(Path.Combine(src, "game.bin")).Export(Path.Combine(d4, "game.bin"), Endianness.Little);
        files = Open(d4);
        Check("little-endian game.bin read as such", ((ACMDFile)files.Values[0]).Endian, Endianness.Little);
        Sm4shCommand.ScriptFileSet.Add(files, d4, crc, "effect", Sm4shCommand.ScriptFileSet.EndianOf(files, Endianness.Big), out made);
        Save(files);
        var le = File.ReadAllBytes(Path.Combine(d4, "effect.bin"));
        Check("its new effect.bin: little-endian header (version word 02 00 00 00, as game.bin's)", le.Skip(4).Take(4).SequenceEqual(File.ReadAllBytes(Path.Combine(d4, "game.bin")).Skip(4).Take(4)) && le[4] == 2, true);
        Check("read back: little-endian, the motion's script", Read(Path.Combine(d4, "effect.bin")).Endian + " " + Read(Path.Combine(d4, "effect.bin")).Scripts.ContainsKey(crc), "Little True");
        Scriptless(src, work);
        Console.WriteLine(oks + " ok, " + fails + " failed");
        return fails == 0 ? 0 : 1;
    }

    static uint W(byte[] b, int at, bool little)
    {
        return little ? (uint)(b[at] | b[at + 1] << 8 | b[at + 2] << 16 | b[at + 3] << 24) : (uint)(b[at] << 24 | b[at + 1] << 16 | b[at + 2] << 8 | b[at + 3]);
    }

    /// <summary>An ACMD file's layout as the game reads it: "ACMD", version 2, the script count, the command count (every
    /// script's commands), the hash / offset table in ascending hash order (the game's lookup), each offset right after the
    /// previous script (the first right after the table), every script ending in Script_End where the next begins, the
    /// last at the end of the file. Empty when it holds; else what's wrong.</summary>
    static string Layout(string path)
    {
        var b = File.ReadAllBytes(path);
        if (b.Length < 16 || b[0] != 'A' || b[1] != 'C' || b[2] != 'M' || b[3] != 'D') return "no ACMD header";
        bool le = b[4] == 2;
        if (W(b, 4, le) != 2) return "version " + W(b, 4, le);
        int n = (int)W(b, 8, le);
        uint cmds = W(b, 12, le);
        var hashes = new List<uint>();
        var offs = new List<int>();
        for (int i = 0; i < n; i++) { hashes.Add(W(b, 0x10 + i * 8, le)); offs.Add((int)W(b, 0x14 + i * 8, le)); }
        for (int i = 1; i < n; i++) if (hashes[i] <= hashes[i - 1]) return "hashes not ascending at entry " + i;
        // scripts in the file in offset order (the table's order is the hashes'; SALT writes them in that order too)
        var order = Enumerable.Range(0, n).OrderBy(i => offs[i]).ToList();
        if (n > 0 && offs[order[0]] != 0x10 + 8 * n) return "first script at 0x" + offs[order[0]].ToString("X") + ", not right after the table";
        long total = 0;
        for (int k = 0; k < n; k++)
        {
            int start = offs[order[k]], end = k + 1 < n ? offs[order[k + 1]] : b.Length;
            if (end <= start || (end - start) % 4 != 0) return "script 0x" + hashes[order[k]].ToString("X8") + " size " + (end - start);
            if (W(b, end - 4, le) != ACMDScript.ScriptEnd) return "script 0x" + hashes[order[k]].ToString("X8") + " doesn't end in Script_End";
            // its commands: walk the words by each command's size
            int at = start;
            while (at < end)
            {
                uint id = W(b, at, le);
                int size;
                if (!ACMD_INFO.CMD_SIZES.TryGetValue(id, out size)) return "unknown command 0x" + id.ToString("X8") + " in 0x" + hashes[order[k]].ToString("X8");
                at += size * 4;
                total++;
            }
            if (at != end) return "script 0x" + hashes[order[k]].ToString("X8") + " commands run past its end";
        }
        if (total != cmds) return "command count " + cmds + ", the scripts have " + total;
        return "";
    }

    /// <summary>v1.7.42: scripts given to hashes that have none, in all four files: motion.mtable entries a file has no
    /// script for, a hash with no script anywhere, the fighter's known names; Add Script..'s choice (only the missing ones,
    /// never a second entry); a "(no script)" tab's own script put in the file; one typed into and left empty not written;
    /// saved, read back: the layout the game reads, the new scripts' bytes, the others byte for byte; the Hitbox Viewer
    /// playing the new game script.</summary>
    static void Scriptless(string src, string work)
    {
        string d = Path.Combine(work, "scriptless");
        CopyDir(src, d);
        var files = Open(d);
        var game = (ACMDFile)files.First(x => Path.GetFileName(x.Key) == "game.bin").Value;
        bool little = game.Endian == Endianness.Little;
        var mt = new MTable(Path.Combine(d, "motion.mtable"), game.Endian).ToList();
        var K = Sm4shCommand.ScriptFileSet.Kinds;
        var before = K.ToDictionary(k => k, k => Read(Path.Combine(src, k + ".bin")));
        // one motion.mtable hash per file that the file has no script for (a different hash each)
        var pick = new Dictionary<string, uint>();
        foreach (var k in K)
            pick[k] = mt.First(h => h != 0 && !before[k].Scripts.ContainsKey(h) && !pick.ContainsValue(h));
        Console.WriteLine("scriptless: " + string.Join(", ", K.Select(k => k + " 0x" + pick[k].ToString("X8")).ToArray()));
        foreach (var k in K)
            Check(k + ": its hash is in motion.mtable, listed as missing its " + k + " script",
                  mt.Contains(pick[k]) && Sm4shCommand.ScriptFileSet.Missing(files, d, pick[k]).Contains(k), true);
        // the list's hashes: motion.mtable, the four files, the names (a name of the fighter's own: here a made-up one)
        uint named = Sm4shCommand.ScriptFileSet.Hash("Sm4shCommandScriptlessTest");
        var known = Sm4shCommand.ScriptFileSet.KnownHashes(mt, files, new[] { "Sm4shCommandScriptlessTest" });
        Check("the list's hashes: every motion.mtable entry, every file's scripts, the names", mt.Where(h => h != 0).All(known.Contains) &&
              K.All(k => before[k].Scripts.Keys.All(known.Contains)) && known.Contains(named), true);
        Check("a known name with no script anywhere: missing in all four", string.Join(",", Sm4shCommand.ScriptFileSet.Missing(files, d, named).ToArray()),
              "game,effect,sound,expression");
        // Add Script.. on that name, all four ticked: four new scripts; again: nothing (never a second entry)
        var endian = Sm4shCommand.ScriptFileSet.EndianOf(files, Endianness.Big);
        Check("Add Script.. (all four) on a hash with no script anywhere: one each", string.Join(",", Sm4shCommand.ScriptFileSet.AddScripts(files, d, named, K, endian).ToArray()),
              "game,effect,sound,expression");
        int count = files.Values.Sum(f => f.Scripts.Count);
        Check("Add Script.. again: nothing made (each file has one)", Sm4shCommand.ScriptFileSet.AddScripts(files, d, named, K, endian).Count + " " + files.Values.Sum(f => f.Scripts.Count), "0 " + count);
        // Add Script.. on an mtable hash that has scripts in some files: only the files picked, only where missing
        uint part = mt.First(h => h != 0 && K.Count(k => before[k].Scripts.ContainsKey(h)) == 2 && !pick.ContainsValue(h));
        var partMissing = Sm4shCommand.ScriptFileSet.Missing(files, d, part);
        var partPicked = Sm4shCommand.ScriptFileSet.AddScripts(files, d, part, new[] { "game", "effect", "sound", "expression" }.Where(k => k == partMissing[0]).ToArray(), endian);
        Check("Add Script.. on 0x" + part.ToString("X8") + " (scripts in 2 files), one file picked: only that one", string.Join(",", partPicked.ToArray()) + " " +
              Sm4shCommand.ScriptFileSet.Missing(files, d, part).Count, partMissing[0] + " 1");
        // the "(no script)" tabs: their own scripts (typed into) put in the files, the same objects
        var tabScripts = new Dictionary<string, ACMDScript>();
        string text = "";
        var texts = new Dictionary<string, string>
        {
            { "game", "FRAME(Frames=4)\nHitbox(ID=0, Part=0, Bone=0, Damage=7, Angle=361, KBG=100, FKB=0, BKB=30, Size=4, X=0, Y=6, Z=4, Effect=0, Trip=0, Hitlag=1, SDI=1, Clang=1, Rebound=1, ShieldDamage=0, SFXLevel=1, SFXType=1, Ground/Air=3, Direct/Indirect=1, Type=0)\nWAIT(Frames=3)\nRemove_All_Hitboxes()" },
            { "effect", "FRAME(Frames=3)\nGraphic_Effect2(Graphic=0x1000002, Bone=0, X=0, Y=5, Z=0, XRot=0, YRot=0, ZRot=0, Size=1, RandomX=0, RandomY=0, RandomZ=0, RandomXRot=0, RandomYRot=0, RandomZRot=0, Terminate=0)" },
            { "sound", "FRAME(Frames=2)\nSound_Effect(SFX=0x51)" },
            { "expression", "FRAME(Frames=1)\nWAIT(Frames=5)" },
        };
        var typed = new HashSet<IScript>();
        foreach (var k in K)
        {
            var s = ACMDScript.CreateEmpty(pick[k]);
            bool made;
            Sm4shCommand.ScriptFileSet.Add(files, d, pick[k], k, endian, s, out made);
            s.Serialize(texts[k]);          // the tab's editor compiling into its script
            typed.Add(s);
            tabScripts[k] = s;
            Check(k + ": the tab's own script is the file's (same object), no file made", ReferenceEquals(Sm4shCommand.ScriptFileSet.Find(files, d, k, out text).Scripts[pick[k]], s) + " " + made, "True False");
        }
        // a hash typed into and emptied again (game), and a "(no script)" tab never typed into (effect: not in the file)
        uint emptied = mt.First(h => h != 0 && !before["game"].Scripts.ContainsKey(h) && !pick.ContainsValue(h) && h != part);
        var e1 = ACMDScript.CreateEmpty(emptied);
        bool m2;
        Sm4shCommand.ScriptFileSet.Add(files, d, emptied, "game", endian, e1, out m2);
        e1.Serialize("FRAME(Frames=2)");
        e1.Serialize("");
        typed.Add(e1);
        // an explicit empty one (Create Script / Add Script File): kept
        uint keptEmpty = mt.First(h => h != 0 && !before["sound"].Scripts.ContainsKey(h) && !pick.ContainsValue(h) && h != emptied && h != part);
        Sm4shCommand.ScriptFileSet.Add(files, d, keptEmpty, "sound", endian, out m2);
        var gone = Sm4shCommand.ScriptFileSet.DropEmptyTyped(files, typed);
        Check("on save: the typed-then-emptied script taken out (only it)", string.Join(",", gone.Select(g => g.Key + " 0x" + g.Value.ToString("X8")).ToArray()), "game 0x" + emptied.ToString("X8"));
        // the Hitbox Viewer plays the new game script (unsaved: from the open files)
        var vs = new ViewerScripts(d, () => files);
        var gs = vs.Get("game", pick["game"]);
        var r = new HitboxRunner { GetScript = vs.Getter("game"), OneShotLife = id => 10 };
        var fs = r.Run(gs, 12);
        Check("the Hitbox Viewer plays the new game script: hitbox 0 on frames 4-6", string.Join(",", fs.Where(f => f.Hitboxes.Any(h => h.Id == 0)).Select(f => f.GameFrame.ToString()).ToArray()), "4,5,6");
        var want = K.ToDictionary(k => k, k => Bytes(tabScripts[k], game.Endian));
        var mtBytes = File.ReadAllBytes(Path.Combine(d, "motion.mtable"));
        Save(files);
        // read back
        var after = K.ToDictionary(k => k, k => Read(Path.Combine(d, k + ".bin")));
        foreach (var k in K)
        {
            int more = 2 + (k == partMissing[0] ? 1 : 0) + (k == "sound" ? 1 : 0);   // the name's, the pick's (+ the partial hash's, the kept empty one)
            Check(k + ".bin: the game's layout (header, ascending hash table, offsets, Script_End, command count)", Layout(Path.Combine(d, k + ".bin")), "");
            Check(k + ".bin: " + more + " more scripts", after[k].Scripts.Count, before[k].Scripts.Count + more);
            Check(k + ".bin: the new script's bytes", after[k].Scripts.ContainsKey(pick[k]) ? Bytes(after[k].Scripts[pick[k]], after[k].Endian) : "missing", want[k]);
            Check(k + ".bin: the name's script (Script_End)", after[k].Scripts.ContainsKey(named) ? ((ACMDScript)after[k].Scripts[named]).Count : -1, 1);
            Check(k + ".bin: every other script byte-identical", before[k].Scripts.Keys.Count(h => after[k].Scripts.ContainsKey(h) &&
                  Bytes(before[k].Scripts[h], before[k].Endian) == Bytes(after[k].Scripts[h], after[k].Endian)), before[k].Scripts.Count);
        }
        Check("the emptied script not written", after["game"].Scripts.ContainsKey(emptied), false);
        Check("the explicit empty one written", after["sound"].Scripts.ContainsKey(keptEmpty), true);
        Check("motion.mtable untouched", File.ReadAllBytes(Path.Combine(d, "motion.mtable")).SequenceEqual(File.ReadAllBytes(Path.Combine(src, "motion.mtable"))) &&
              mtBytes.SequenceEqual(File.ReadAllBytes(Path.Combine(src, "motion.mtable"))), true);
        // reopened: nothing missing for the picks; saved again unchanged: the same bytes
        files = Open(d);
        Check("reopened: each pick has its script", K.All(k => Sm4shCommand.ScriptFileSet.Has(files, d, pick[k], k)), true);
        var saved = K.ToDictionary(k => k, k => File.ReadAllBytes(Path.Combine(d, k + ".bin")));
        Save(files);
        Check("saved again with no change: byte-identical", K.All(k => File.ReadAllBytes(Path.Combine(d, k + ".bin")).SequenceEqual(saved[k])), true);
        Check("the original files' layout too (the check itself)", string.Join("", K.Select(k => Layout(Path.Combine(src, k + ".bin"))).ToArray()), "");
        // names: a motion folder's animations; ModAnimNames.txt's fighter section (body / article)
        string mod = Path.Combine(work, "ModAnimNames_test.txt");
        File.WriteAllLines(mod, new[] { "// ---- Other", "OtherName", "// ---- Test Fighter (tfighter)", "BodyName", "ShotName", "ShotName -> shot/FitShot.omo", "0x12345678 = label", "// ---- Next", "NextName" });
        string tf = Path.Combine(work, "fighter", "tfighter", "script", "animcmd");
        Directory.CreateDirectory(Path.Combine(tf, "body"));
        Directory.CreateDirectory(Path.Combine(tf, "weapon", "shot"));
        var lines = File.ReadAllLines(mod);
        Check("ModAnimNames: the body's names (its section, not the article's)", string.Join(",", Sm4shCommand.ScriptFileSet.ModNames(lines, Path.Combine(tf, "body")).ToArray()), "BodyName");
        Check("ModAnimNames: the article's names", string.Join(",", Sm4shCommand.ScriptFileSet.ModNames(lines, Path.Combine(tf, "weapon", "shot")).ToArray()), "ShotName");
        Check("the fighter of a script folder", Sm4shCommand.ScriptFileSet.FighterOf(Path.Combine(tf, "weapon", "shot")), "tfighter");
        var mn = Sm4shCommand.ScriptFileSet.MotionNames(src);
        Console.WriteLine("motion names next to the source folder: " + mn.Count);
        if (mn.Count > 0)
            Check("motion names: hashes of the fighter's own animations, AttackS4S also AttackS4, no _C2 / L / R guesses",
                  mn.Any(x => x.EndsWith("_C2") || x == "AttackS4SL") + " " + (!mn.Contains("AttackS4S") || mn.Contains("AttackS4")), "False True");
    }
}
