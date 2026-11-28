// Sm4shEasyStageEditor's tests: Sm4shCommand's own loaders (its Hitbox Viewer's NudModel, Nut, Skeleton) on model folders
// the editor wrote. One line a folder: what they read, and the problems (a polygon's texture not in its .nut, an index
// past its vertices, a position that isn't finite).
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Sm4shCommand.Viewer;

class SseCheck
{
    static int Main(string[] args)
    {
        int fails = 0;
        foreach (var dir in args)
        {
            try
            {
                var m = NudModel.Load(Path.Combine(dir, "model.nud"));
                var nutPath = Path.Combine(dir, "model.nut");
                var tex = Nut.Load(nutPath);
                int polys = 0, verts = 0, tris = 0, unresolved = 0, bad = 0;
                foreach (var mesh in m.Meshes)
                    foreach (var p in mesh.Polys)
                    {
                        polys++;
                        int vc = p.Pos.Length / 3;
                        verts += vc;
                        tris += p.Tris.Length / 3;
                        if (!tex.ContainsKey(p.TextureHash)) unresolved++;
                        if (p.Tris.Any(t => t < 0 || t >= vc)) bad++;
                        if (p.Pos.Any(x => float.IsNaN(x) || float.IsInfinity(x))) bad++;
                    }
                var vbn = Path.Combine(dir, "model.vbn");
                int bones = File.Exists(vbn) ? Skeleton.Load(vbn).Bones.Count : 0;
                Console.WriteLine("folder {0} meshes {1} polys {2} verts {3} tris {4} bones {5} textures {6} unresolved {7} bad {8}",
                                  Path.GetFileName(dir.TrimEnd('/', '\\')), m.Meshes.Count, polys, verts, tris, bones,
                                  tex.Count, unresolved, bad);
                if (unresolved > 0 || bad > 0) fails++;
            }
            catch (Exception e)
            {
                Console.WriteLine("folder {0} FAILED {1}", Path.GetFileName(dir), e.Message);
                fails++;
            }
        }
        return fails == 0 ? 0 : 1;
    }
}
