// Sm4shEasyStageEditor's tests (1.5): Sm4shCommand's own animation reader (its Hitbox Viewer's Skeleton and Omo, Smash
// Forge's OMO layout) on a part's model.vbn and the .omo the editor wrote for its keys. One line a frame and bone: the
// bone's world matrix (rows 0-2) at that whole frame, as Sm4shCommand poses a model.
//   OmoCheck.exe model.vbn anim.omo
using System;
using System.Globalization;
using System.IO;
using Sm4shCommand.Viewer;

class OmoCheck
{
    static int Main(string[] args)
    {
        var sk = Skeleton.Load(args[0]);
        var anim = new Omo(File.ReadAllBytes(args[1]));
        var ci = CultureInfo.InvariantCulture;
        Console.WriteLine("frames {0} bones {1}", anim.Frames, sk.Bones.Count);
        for (int f = 0; f < anim.Frames; f++)
        {
            var w = sk.World(anim, f);
            for (int b = 0; b < w.Length; b++)
            {
                var sb = new System.Text.StringBuilder();
                sb.AppendFormat(ci, "f {0} b {1}", f, b);
                for (int r = 0; r < 3; r++)
                    for (int c = 0; c < 4; c++)
                        sb.Append(' ').Append(w[b][r, c].ToString("R", ci));
                Console.WriteLine(sb.ToString());
            }
        }
        return 0;
    }
}
