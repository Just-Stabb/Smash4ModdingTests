using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using SALT.Moveset;
using SALT.Moveset.AnimCMD;

namespace Sm4shCommand
{
    /// <summary>
    /// v1.7.2: a fighter's (or an article's) four ACMD files as the main window holds them in fighter mode (path -> file):
    /// a motion's script added to one of them, or taken out, and the files written back. A motion's script in a file is
    /// keyed by the motion's hash (the CRC32 of its lower-case name), as the game and every other script are. A file the
    /// folder hasn't got is made (an empty ACMD file in the endianness of the folder's other files) and written on save.
    /// </summary>
    public static class ScriptFileSet
    {
        /// <summary>The four ACMD files of a motion, in the order the game runs them.</summary>
        public static readonly string[] Kinds = { "game", "effect", "sound", "expression" };

        /// <summary>The kind's file (KIND.bin, in folder or whichever open file has that name), or null (path: where it goes).</summary>
        public static ACMDFile Find(IDictionary<string, IScriptCollection> files, string folder, string kind, out string path)
        {
            path = folder != null ? Path.Combine(folder, kind + ".bin") : null;
            foreach (var pair in files)
                if (pair.Value is ACMDFile && string.Equals(Path.GetFileNameWithoutExtension(pair.Key), kind, StringComparison.OrdinalIgnoreCase))
                {
                    path = pair.Key;
                    return (ACMDFile)pair.Value;
                }
            return null;
        }

        /// <summary>Whether the kind's file has the motion's script.</summary>
        public static bool Has(IDictionary<string, IScriptCollection> files, string folder, uint crc, string kind)
        {
            string path;
            var f = Find(files, folder, kind, out path);
            return f != null && f.Scripts.ContainsKey(crc);
        }

        /// <summary>A new empty script (Script_End) for the motion in the kind's file; the file made (and put in files) when
        /// missing, in the given endianness. Returns the file's path; made: whether the file is new.</summary>
        public static string Add(IDictionary<string, IScriptCollection> files, string folder, uint crc, string kind, Endianness endian, out bool made)
        {
            return Add(files, folder, crc, kind, endian, null, out made);
        }

        /// <summary>v1.7.42: as <see cref="Add(IDictionary{string, IScriptCollection}, string, uint, string, Endianness, out bool)"/>
        /// with the script to put there (a "(no script)" tab's script, typed into: the same object, so its editor keeps
        /// writing to it), or a new empty one when null. Never a second entry: when the file already has a script for the
        /// hash it stays (and script isn't used).</summary>
        public static string Add(IDictionary<string, IScriptCollection> files, string folder, uint crc, string kind, Endianness endian, ACMDScript script, out bool made)
        {
            string path;
            var f = Find(files, folder, kind, out path);
            made = f == null;
            if (made)
            {
                if (path == null) throw new InvalidOperationException("no folder for a new " + kind + ".bin");
                f = new ACMDFile { Endian = endian };
                files.Add(path, f);
            }
            if (!f.Scripts.ContainsKey(crc))
                f.Scripts.Add(crc, script ?? ACMDScript.CreateEmpty(crc));
            return path;
        }

        // ---- v1.7.42: scripts for the hashes that have none --------------------------------------------------------------

        /// <summary>The kinds (of the four) whose file hasn't a script for the hash (a missing file counts: it is made).</summary>
        public static List<string> Missing(IDictionary<string, IScriptCollection> files, string folder, uint crc)
        {
            return Kinds.Where(k => !Has(files, folder, crc, k)).ToList();
        }

        /// <summary>Add Script..'s choice: a new empty script for the hash in each of the kinds' files that hasn't one (the
        /// file made when missing). The kinds that already have one are left as they are (never a second entry). Returns
        /// the kinds given a script.</summary>
        public static List<string> AddScripts(IDictionary<string, IScriptCollection> files, string folder, uint crc, IEnumerable<string> kinds, Endianness endian)
        {
            var added = new List<string>();
            foreach (var k in Kinds.Where(x => kinds.Contains(x, StringComparer.OrdinalIgnoreCase)))
            {
                if (Has(files, folder, crc, k)) continue;
                bool made;
                Add(files, folder, crc, k, endian, out made);
                added.Add(k);
            }
            return added;
        }

        /// <summary>An empty script: only Script_End (or nothing).</summary>
        public static bool IsEmpty(IScript s)
        {
            var a = s as ACMDScript;
            return a != null && a.Cast<ACMDCommand>().All(c => c.Ident == ACMDScript.ScriptEnd);
        }

        /// <summary>Before a save: the scripts made by typing into a "(no script)" tab (typed) that are empty again are taken
        /// out of their files (and out of typed), so an empty script nobody kept isn't written. (Scripts made with Create
        /// Script / Add Script File / Add Script.. are kept: they were asked for.) Returns (file kind, hash) of each one taken out.</summary>
        public static List<KeyValuePair<string, uint>> DropEmptyTyped(IDictionary<string, IScriptCollection> files, ICollection<IScript> typed)
        {
            var gone = new List<KeyValuePair<string, uint>>();
            foreach (var pair in files)
            {
                var f = pair.Value as ACMDFile;
                if (f == null) continue;
                foreach (var kv in f.Scripts.ToList())
                    if (typed.Contains(kv.Value) && IsEmpty(kv.Value))
                    {
                        f.Scripts.Remove(kv.Key);
                        typed.Remove(kv.Value);
                        gone.Add(new KeyValuePair<string, uint>(Path.GetFileNameWithoutExtension(pair.Key), kv.Key));
                    }
            }
            return gone;
        }

        /// <summary>The script hash of a name: the CRC32 of its lower-case form, as the game keys every script.</summary>
        public static uint Hash(string name) { return System.Security.Cryptography.Crc32.Compute(name.ToLower()); }

        /// <summary>Every hash a fighter (or article) knows, for the script list: its motion.mtable entries (not 0), the
        /// hashes of every script in its ACMD files, and the names given (its animations, its ModAnimNames.txt lines).</summary>
        public static SortedSet<uint> KnownHashes(IEnumerable<uint> mtable, IDictionary<string, IScriptCollection> files, IEnumerable<string> names)
        {
            var set = new SortedSet<uint>();
            if (mtable != null) foreach (var h in mtable) if (h != 0) set.Add(h);
            if (files != null)
                foreach (var f in files.Values.OfType<ACMDFile>())
                    foreach (var h in f.Scripts.Keys) set.Add(h);
            if (names != null) foreach (var n in names) if (!string.IsNullOrEmpty(n)) set.Add(Hash(n));
            return set;
        }

        /// <summary>The animation names in a motion file (.pac: the .omo names; .bch: its animation names), without the
        /// prefix (e.g. "AttackS4S" of FitLittleMacBodyMainD00AttackS4S.omo). Parse Animations reads them the same way.</summary>
        public static List<string> AnimFileNames(string path)
        {
            var names = new List<string>();
            if (path.EndsWith(".pac", StringComparison.OrdinalIgnoreCase))
            {
                byte[] filebytes = File.ReadAllBytes(path);
                int count = (int)Util.GetWord(filebytes, 8, Endianness.Big);
                for (int i = 0; i < count; i++)
                {
                    uint off = (uint)Util.GetWord(filebytes, 0x10 + (i * 4), Endianness.Big);
                    string fileName = Util.GetString(filebytes, off, Endianness.Big);
                    string name = System.Text.RegularExpressions.Regex.Match(fileName, @"(.*)([A-Z])([0-9][0-9])(.*)\.omo").Groups[4].ToString();
                    if (!string.IsNullOrEmpty(name)) names.Add(name);
                }
            }
            else if (path.EndsWith(".bch", StringComparison.OrdinalIgnoreCase))
            {
                using (var stream = File.Open(path, FileMode.Open, FileAccess.Read))
                using (var reader = new BinaryReader(stream))
                {
                    stream.Seek(0xC, SeekOrigin.Begin);
                    int off = reader.ReadInt32();
                    stream.Seek(off, SeekOrigin.Begin);
                    while (reader.PeekChar() != '\0')
                    {
                        var tmp = reader.ReadStringNT();
                        string name = System.Text.RegularExpressions.Regex.Match(tmp, @"(.*)([A-Z])([0-9][0-9])(.*)").Groups[4].ToString();
                        if (!string.IsNullOrEmpty(name)) names.Add(name);
                    }
                }
            }
            return names;
        }

        /// <summary>The script names of a script folder's own animations: in fighter/NAME/motion, the folder named as the
        /// script folder (body for script/animcmd/body, the article's for script/animcmd/weapon/ARTICLE), its .pac / .bch
        /// files' animation names (AttackS4S also gives AttackS4, as Parse Animations does; not its guesses, _C2 / L / R).
        /// Empty when there is no such folder.</summary>
        public static List<string> MotionNames(string scriptFolder)
        {
            var names = new List<string>();
            try
            {
                if (string.IsNullOrEmpty(scriptFolder)) return names;
                string own = new DirectoryInfo(scriptFolder).Name;
                DirectoryInfo dir = new DirectoryInfo(scriptFolder);
                string motion = null;
                for (int i = 0; dir != null && i < 6; i++, dir = dir.Parent)
                {
                    var m = Path.Combine(dir.FullName, "motion");
                    if (Directory.Exists(m)) { motion = m; break; }
                }
                if (motion == null) return names;
                string sub = Path.Combine(motion, own);
                if (!Directory.Exists(sub)) return names;
                foreach (var p in Directory.EnumerateFiles(sub, "*.*", SearchOption.AllDirectories))
                    if (p.EndsWith(".pac", StringComparison.OrdinalIgnoreCase) || p.EndsWith(".bch", StringComparison.OrdinalIgnoreCase))
                        foreach (var n in AnimFileNames(p))
                        {
                            names.Add(n);
                            if (n.EndsWith("s4s", StringComparison.OrdinalIgnoreCase) || n.EndsWith("s3s", StringComparison.OrdinalIgnoreCase))
                                names.Add(n.Substring(0, n.Length - 1));
                        }
            }
            catch (Exception) { }
            return names.Distinct().ToList();
        }

        /// <summary>The names ModAnimNames.txt gives a fighter's script folder: under the fighter's heading ("// ---- Kirby",
        /// "// ---- Hero (brave)": its folder name in brackets, or the heading itself), up to the next heading, the plain name
        /// lines and the "Name -> folder/File.omo" lines' names. A name whose "->" line plays an article's animation (a
        /// folder named as one of the fighter's articles, script/animcmd/weapon/FOLDER) is that article's; the rest are the
        /// body's. ("0xHASH = label" lines label hashes; they aren't names.)</summary>
        public static List<string> ModNames(IEnumerable<string> lines, string scriptFolder)
        {
            var names = new List<string>();
            string fighter = FighterOf(scriptFolder);
            if (lines == null || string.IsNullOrEmpty(fighter)) return names;
            string own = new DirectoryInfo(scriptFolder).Name;
            bool body = IsBody(scriptFolder);
            // the fighter's articles: script/animcmd/weapon/* next to the body (or the article's own siblings)
            var articles = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            try
            {
                var dir = new DirectoryInfo(scriptFolder);
                string weapon = body ? Path.Combine(dir.Parent.FullName, "weapon") : dir.Parent.FullName;
                if (Directory.Exists(weapon))
                    foreach (var d in Directory.GetDirectories(weapon)) articles.Add(Path.GetFileName(d));
            }
            catch (Exception) { }
            var plain = new List<string>();
            var folderOf = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            bool on = false;
            foreach (var raw in lines)
            {
                var line = raw.Trim();
                if (line.StartsWith("// ----"))
                {
                    var head = line.Substring(7).Trim().ToLowerInvariant();
                    on = head.Contains("(" + fighter + ")") || head.Replace(" ", "") == fighter;
                    continue;
                }
                if (!on || line.Length == 0 || line.StartsWith("//") || line.StartsWith("#")) continue;
                int arrow = line.IndexOf("->", StringComparison.Ordinal);
                if (arrow > 0)
                {
                    string name = line.Substring(0, arrow).Trim(), rest = line.Substring(arrow + 2).Trim();
                    int slash = rest.IndexOf('/');
                    folderOf[name] = slash > 0 ? rest.Substring(0, slash).Trim() : "body";
                    plain.Add(name);
                    continue;
                }
                if (line.StartsWith("0x", StringComparison.OrdinalIgnoreCase) && line.Contains("=")) continue;
                plain.Add(line);
            }
            foreach (var n in plain.Distinct())
            {
                string f;
                bool article = folderOf.TryGetValue(n, out f) && articles.Contains(f);
                if (body ? !article : article && string.Equals(f, own, StringComparison.OrdinalIgnoreCase)) names.Add(n);
            }
            return names;
        }

        /// <summary>The names a script folder knows besides its files' and motion.mtable's hashes: its own animations
        /// (<see cref="MotionNames"/>) and its ModAnimNames.txt names (<see cref="ModNames"/>; modAnimNames: that file's path).</summary>
        public static List<string> KnownNames(string scriptFolder, string modAnimNames)
        {
            var names = MotionNames(scriptFolder);
            try
            {
                if (modAnimNames != null && File.Exists(modAnimNames))
                    names.AddRange(ModNames(File.ReadAllLines(modAnimNames), scriptFolder));
            }
            catch (Exception) { }
            return names.Distinct(StringComparer.OrdinalIgnoreCase).ToList();
        }

        /// <summary>The script hashes in an ACMD file on disk (its entry table), read from its bytes (the file isn't mapped,
        /// so it stays free to save over); empty when it isn't an ACMD file.</summary>
        public static List<uint> HashesIn(string path)
        {
            var l = new List<uint>();
            try
            {
                var b = File.ReadAllBytes(path);
                if (b.Length < 0x10 || b[0] != 'A' || b[1] != 'C' || b[2] != 'M' || b[3] != 'D') return l;
                var e = b[4] == 2 ? Endianness.Little : Endianness.Big;
                int n = (int)Util.GetWord(b, 8, e);
                for (int i = 0; i < n && 0x10 + i * 8 + 8 <= b.Length; i++) l.Add((uint)Util.GetWord(b, 0x10 + i * 8, e));
            }
            catch (Exception) { }
            return l;
        }

        /// <summary>The fighter folder name of a script folder (fighter/NAME/script/animcmd/...), else null.</summary>
        public static string FighterOf(string scriptFolder)
        {
            if (string.IsNullOrEmpty(scriptFolder)) return null;
            var parts = scriptFolder.Replace('\\', '/').Split(new[] { '/' }, StringSplitOptions.RemoveEmptyEntries);
            for (int i = parts.Length - 1; i >= 1; i--)
                if (parts[i].Equals("script", StringComparison.OrdinalIgnoreCase))
                    return parts[i - 1].ToLowerInvariant();
            return null;
        }

        /// <summary>Whether a script folder is a fighter's body (script/animcmd/body), not an article's.</summary>
        public static bool IsBody(string scriptFolder)
        {
            return !string.IsNullOrEmpty(scriptFolder) && new DirectoryInfo(scriptFolder).Name.Equals("body", StringComparison.OrdinalIgnoreCase);
        }

        /// <summary>Takes the motion's script out of the kind's file (the file stays). False when it had none.</summary>
        public static bool Remove(IDictionary<string, IScriptCollection> files, string folder, uint crc, string kind)
        {
            string path;
            var f = Find(files, folder, kind, out path);
            return f != null && f.Scripts.Remove(crc);
        }

        /// <summary>The endianness of the open ACMD files (the first one's), else big (Wii U).</summary>
        public static Endianness EndianOf(IDictionary<string, IScriptCollection> files, Endianness fallback)
        {
            var f = files.Values.OfType<ACMDFile>().FirstOrDefault();
            return f != null ? f.Endian : fallback;
        }
    }
}
