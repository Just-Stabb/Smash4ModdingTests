// Spirit Bomb / Super Spirit Bomb sounds read back by Sm4shCommand's own sound code (its Sound Effect Viewer / Sound
// Adder classes: SM4SHCommand/Classes/Sound Nus3Bank.cs, Idsp.cs, SoundLabelTable.cs; v1.7.33+), compiled with this
// file by tools/lucario_spiritbomb_test.py (Mono):
//   SbSoundCheck.exe SOUNDLABELTABLE BANK... -- ID...
// Per bank: "BANK name id tones roundtrip" (roundtrip 1: Build() gives the file back byte for byte). Per sound ID:
// "ID id bankid tone name kind codec channels rate samples loops volume peak" (the tone the table's row / label reaches in
// the bank with that id; peak: the decoded audio's, 0-32767), or "ID id NONE why".
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Sm4shCommand.Sound;

static class SbSoundCheck
{
    static int Main(string[] args)
    {
        int sep = Array.IndexOf(args, "--");
        if (args.Length < 3 || sep < 2)
        {
            Console.WriteLine("SbSoundCheck.exe SOUNDLABELTABLE BANK... -- ID...");
            return 2;
        }
        var table = SoundLabelTable.Load(args[0]);
        var banks = new List<Nus3Bank>();
        for (int i = 1; i < sep; i++)
        {
            var b = Nus3Bank.Load(args[i]);
            banks.Add(b);
            bool same = b.Build().SequenceEqual(File.ReadAllBytes(args[i]));
            Console.WriteLine("BANK {0} {1} {2} {3}", b.Name, b.Id, b.Tones.Count, same ? 1 : 0);
        }
        for (int i = sep + 1; i < args.Length; i++)
        {
            uint id = Convert.ToUInt32(args[i], 16);
            uint bankId;
            int tone = table.ToneOf(id, out bankId);
            var bank = banks.FirstOrDefault(b => b.Id == bankId);
            if (bank == null || tone < 0 || tone >= bank.Tones.Count)
            {
                Console.WriteLine("ID 0x{0:X} NONE bank {1} tone {2}", id, bankId, tone);
                continue;
            }
            var t = bank.Tones[tone];
            int peak = 0;
            if (t.HasAudio)
            {
                var clip = Idsp.Decode(bank.ReadAudio(t));
                foreach (short s in clip.Pcm) peak = Math.Max(peak, Math.Abs((int)s));
            }
            Console.WriteLine("ID 0x{0:X} {1} {2} {3} {4} {5} {6} {7} {8} {9} {10:F2} {11}", id, bankId, tone, t.Name, t.Kind,
                              t.Codec, t.Channels, t.SampleRate, t.Samples, t.Loops ? 1 : 0, t.VolumeDb, peak);
        }
        return 0;
    }
}
