using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using Sm4shCommand;
using Sm4shCommand.Viewer;

namespace MovesetMapper.Core
{
    /// <summary>One motion slot of the base fighter (or a new one the mapping adds).</summary>
    public class SlotInfo
    {
        public string Folder, Key;           // motion folder (body, bodyentry ...) and motion key (C00Attack11)
        public string Script;                // the script name, as Sm4shCommand names it (Attack11)
        public string Group;                 // SlotGroups id
        public int? Frames;                  // the base motion's length (null: a new slot)
        public bool HasScript;               // game.bin has a script for it
        public bool IsNew;
        public string Id { get { return Folder + "/" + Key; } }
        public string Friendly { get { return SlotGroups.Friendly(Script); } }
    }

    /// <summary>The base Smash 4 fighter: its skeleton (model.vbn, Sm4shCommand's Hitbox Viewer reader), its motion
    /// slots (every body* motion folder's main.pac, named as Sm4shCommand names their scripts) and, optionally, which of
    /// them have a game script (script/animcmd/body/game.bin).</summary>
    public class BaseFighter
    {
        public string Folder, ModelPath, MotionPath, ScriptPath;
        public string Name;                  // the fighter folder's name
        public string Prefix;                // the motion file prefix, e.g. FitMarioBodyMain
        public Skeleton Skeleton;
        public readonly List<SlotInfo> Slots = new List<SlotInfo>();
        public readonly List<string> MotionFolders = new List<string>();
        public readonly List<string> Notes = new List<string>();
        public HashSet<uint> ScriptHashes = new HashSet<uint>();
        public List<string> ModNames = new List<string>();

        public IEnumerable<string> BoneNames { get { return Skeleton.Bones.Select(b => b.Name); } }

        /// <summary>The usual places in a fighter folder (fighter/NAME): model/body/c00/model.vbn, motion,
        /// script/animcmd/body (null when missing).</summary>
        public static void Guess(string folder, out string model, out string motion, out string script)
        {
            model = Path.Combine(folder, "model", "body", "c00", "model.vbn");
            if (!File.Exists(model))
            {
                var any = Directory.Exists(Path.Combine(folder, "model")) ?
                    Directory.GetFiles(Path.Combine(folder, "model"), "model.vbn", SearchOption.AllDirectories).OrderBy(x => x, StringComparer.Ordinal).FirstOrDefault() : null;
                model = any ?? model;
            }
            motion = Path.Combine(folder, "motion");
            script = Path.Combine(folder, "script", "animcmd", "body");
            if (!Directory.Exists(script)) script = null;
        }

        public static BaseFighter Load(string folder, string model, string motion, string script, string modAnimNames = null)
        {
            var b = new BaseFighter { Folder = folder, ModelPath = model, MotionPath = motion, ScriptPath = script };
            b.Name = folder == null ? "" : new DirectoryInfo(folder).Name;
            if (model == null || !File.Exists(model)) throw new IOException("no model.vbn at " + model);
            b.Skeleton = Skeleton.Load(model);
            if (b.Skeleton.Bones.Count == 0) throw new IOException(model + ": no bones");
            if (motion == null || !Directory.Exists(motion)) throw new IOException("no motion folder at " + motion);
            if (script != null && Directory.Exists(script))
            {
                b.ScriptHashes = new HashSet<uint>(ScriptFileSet.HashesIn(Path.Combine(script, "game.bin")));
                if (modAnimNames != null && File.Exists(modAnimNames))
                    try { b.ModNames = ScriptFileSet.ModNames(File.ReadAllLines(modAnimNames), script); }
                    catch (Exception e) { b.Notes.Add("ModAnimNames.txt: " + e.Message); }
            }
            var rx = new Regex(@"^(.*Main)([A-Z]\d\d.*)\.omo$");
            bool bodyPrefix = false;
            foreach (var dir in Directory.GetDirectories(motion).OrderBy(x => x, StringComparer.Ordinal))
            {
                string f = Path.GetFileName(dir);
                string pac = Path.Combine(dir, "main.pac");
                if (!f.StartsWith("body", StringComparison.OrdinalIgnoreCase) || !File.Exists(pac)) continue;
                Dictionary<string, byte[]> files;
                try { files = Pac.Load(pac); }
                catch (Exception e) { b.Notes.Add(f + "/main.pac: " + e.Message); continue; }
                b.MotionFolders.Add(f);
                foreach (var name in files.Keys.OrderBy(x => x, StringComparer.Ordinal))
                {
                    var m = rx.Match(name);
                    if (!m.Success) continue;
                    if (f == "body" ? !bodyPrefix : b.Prefix == null)
                    {
                        b.Prefix = m.Groups[1].Value;
                        bodyPrefix = f == "body";
                    }
                    int? frames = null;
                    try { frames = new Omo(files[name]).Frames; }
                    catch (Exception) { b.Notes.Add(f + "/" + name + ": not a readable OMO"); }
                    string key = m.Groups[2].Value;
                    string scr = SlotGroups.ScriptName(key);
                    b.Slots.Add(new SlotInfo
                    {
                        Folder = f, Key = key, Script = scr, Group = SlotGroups.Group(f, key), Frames = frames,
                        HasScript = b.ScriptHashes.Contains(ScriptFileSet.Hash(scr)),
                    });
                }
            }
            if (b.MotionFolders.Count == 0) throw new IOException("no body motion folder (body/main.pac) in " + motion);
            return b;
        }

        public SlotInfo Slot(string folder, string key) { return Slots.FirstOrDefault(s => s.Folder == folder && s.Key == key); }

        /// <summary>The bones' rest positions (Y up, the fighter facing +Z, its left at +X).</summary>
        public Vec3[] RestPositions()
        {
            var w = Skeleton.World(null, 0);
            return w.Select(m => new Vec3(m[0, 3], m[1, 3], m[2, 3])).ToArray();
        }

        /// <summary>The bones' positions in a motion at a frame (the slot's main.pac OMO; null if it can't be read).</summary>
        readonly Dictionary<string, Dictionary<string, byte[]>> pacs = new Dictionary<string, Dictionary<string, byte[]>>();

        public Vec3[] MotionPositions(SlotInfo slot, float frame)
        {
            try
            {
                Dictionary<string, byte[]> files;
                if (!pacs.TryGetValue(slot.Folder, out files))
                    pacs[slot.Folder] = files = Pac.Load(Path.Combine(MotionPath, slot.Folder, "main.pac"));
                byte[] data;
                if (!files.TryGetValue(Prefix + slot.Key + ".omo", out data))
                {
                    var k = files.Keys.FirstOrDefault(n => n.EndsWith(slot.Key + ".omo", StringComparison.OrdinalIgnoreCase));
                    if (k == null) return null;
                    data = files[k];
                }
                var omo = new Omo(data);
                var w = Skeleton.World(omo, Math.Min(frame, Math.Max(0, omo.Frames - 1)));
                return w.Select(m => new Vec3(m[0, 3], m[1, 3], m[2, 3])).ToArray();
            }
            catch (Exception) { return null; }
        }
    }
}
