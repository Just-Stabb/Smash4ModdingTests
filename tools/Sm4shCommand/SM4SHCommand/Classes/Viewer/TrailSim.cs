using System;
using System.Collections.Generic;

namespace Sm4shCommand.Viewer
{
    /// <summary>(v1.7.37) A sword trail (Sword_Glow / Sword_Trace / AFTER_IMAGE) as the game builds it, ported from
    /// cross_f.rpx v288 (float maths, the game's order):
    /// - set-up 0x032F515C: blur (u32) under 2 stops it; a ring of blur x 16 + 1 points of 0x30 bytes (+0xB8), fade +0x30 = 1,
    ///   slide +0x34 = 0;
    /// - tick 0x032F6624, once a game frame: step = max(step x rate, 1/16); while fading the seconds left (+0x28) count down by
    ///   step / 60 (at 0 or under the trail is gone) and fade -= step / n, slide += step / n; then the blade's two points
    ///   (bone 1 x offset 1, bone 2 x offset 2): the same two as the newest key's, no key (a still blade or hitlag adds
    ///   nothing and ages nothing); else the angle between the last blade and this one picks how many points go between them
    ///   (0x032F5F00: 0, 1, 3, 7 or 15) and the keys older than blur - 1 frames of time are cut off (the key at exactly
    ///   blur - 1 is kept as the end);
    /// - the points between two keys: recursive halving with 0x032F5FA8, each a point on the circular arc through the two
    ///   blades (the chord's midpoint pushed out along the middle blade direction by the arc's sagitta);
    /// - Terminate_Sword_Glow(n) 0x032F5DF8: n / 60 seconds left, fade over 1 / n a frame (n 0 removes it at once, 0x0334CC7C);
    /// - draw 0x032F804C / 0x032F84D0: at least two keys, newest first, each key's points in turn; t = time so far / the
    ///   whole time (alpha (1 - t) x fade), U = 1 - min(slide + time so far / (blur - 1), 1), V = 1 - k / 3 across the blade
    ///   (1 at point 1, 0 at point 2).</summary>
    public sealed class TrailSim
    {
        public sealed class Key
        {
            public float AX, AY, AZ, BX, BY, BZ;
            public int Count = 1;       // +0x24: the slots this key draws (itself and the points between it and the older key)
            public float Dt;            // +0x28: the time since the older key
            public int Link = -1;       // +0x2C: the older key (-1: none, the trail's end)
        }

        /// <summary>A drawn point: the blade's two ends, t (0 at the newest, 1 at the end) and U.</summary>
        public struct Row
        {
            public float AX, AY, AZ, BX, BY, BZ, T, U;
        }

        public readonly int Blur;
        readonly Key[] ring;
        int cur = -1;
        public int Keys;                // +0x10
        public float Fade = 1, Slide;   // +0x30 / +0x34
        float left, perFrame;           // +0x28 / +0x2C
        bool fading;                    // +0xCC
        public bool Dead;
        public float Rate = 1;          // +0x3C
        public int Inserted;            // (test) the points the last tick put between its key and the one before

        public TrailSim(int blur)
        {
            Blur = blur;
            if (blur < 2 || blur > 4096) { Dead = true; ring = new Key[1]; return; }   // set-up: blur < 2 (unsigned) fails
            ring = new Key[blur * 16 + 1];
            for (int i = 0; i < ring.Length; i++) ring[i] = new Key();
        }

        public int Capacity { get { return ring.Length; } }

        /// <summary>0x032F5DF8 with delay 0 (Terminate_Sword_Glow's): n frames of fade. n 0 is the game's kill (no fade).</summary>
        public void Terminate(int n)
        {
            if (n <= 0) { Dead = true; return; }
            left = n / 60f;
            fading = true;
            perFrame = 1f / n;
        }

        /// <summary>0x032F5F00: how many points go between two keys, from the blade's turn (radians) and the step.</summary>
        public static int Divisions(float angle, float step)
        {
            if (angle < 0.049087387f || step < 0.125f) return 0;        // pi / 64
            if (angle < 0.09817477f || step < 0.25f) return 1;          // pi / 32
            if (angle < 0.19634955f || step < 0.5f) return 3;           // pi / 16
            if (angle < 0.3926991f || step < 1f) return 7;              // pi / 8
            return 15;
        }

        static bool Bad(float f) { return float.IsNaN(f) || float.IsInfinity(f); }

        static float Clamp1(float c) { return c <= -1f ? -1f : c >= 1f ? 1f : c; }

        /// <summary>One game frame (0x032F6624): a and b are the blade's two points this frame (model space).</summary>
        public void Tick(float[] a, float[] b, float step = 1)
        {
            if (Dead) return;
            float s = step * Rate;
            if (s - 0.0625f < 0) s = 0.0625f;
            if (fading && left != 0)
            {
                left -= s / 60f;
                if (left <= 0) { Dead = true; return; }
                Fade -= perFrame * s;
                Slide += perFrame * s;
            }
            if (cur < 0)
            {
                cur = 0;
                Keys = 1;
                Set(ring[0], a, b);
                ring[0].Count = 1;
                ring[0].Link = -1;
                ring[0].Dt = s;
                Inserted = 0;
                return;
            }
            var p = ring[cur];
            if (p.AX == a[0] && p.AY == a[1] && p.AZ == a[2] && p.BX == b[0] && p.BY == b[1] && p.BZ == b[2]) { Inserted = -1; return; }
            float px = p.BX - p.AX, py = p.BY - p.AY, pz = p.BZ - p.AZ;
            float cx = b[0] - a[0], cy = b[1] - a[1], cz = b[2] - a[2];
            float len = (float)Math.Sqrt((px * px + py * py + pz * pz) * (cx * cx + cy * cy + cz * cz));
            float cos = (px * cx + py * cy + pz * cz) / len;
            float angle = Bad(cos) ? 0 : (float)Math.Acos(Clamp1(cos));
            int n = Divisions(angle, s);
            Inserted = n;
            // the ageing walk: f0 = the time from the new key back to the key looked at
            float f0 = s, end = Blur - 1;
            int k = cur, newer = -1, keys = 2;
            while (true)
            {
                if (f0 == end) { Keys = keys; ring[k].Link = -1; ring[k].Count = 1; break; }
                if (f0 > end)
                {
                    Keys = keys - 1;
                    if (newer < 0) { Dead = true; return; }     // a step past the whole trail: the game ends it (return 0)
                    ring[newer].Link = -1; ring[newer].Count = 1;
                    break;
                }
                f0 += ring[k].Dt;
                if (ring[k].Link < 0) { Keys = keys; break; }
                newer = k;
                k = ring[k].Link;
                keys++;
            }
            int prev = cur;
            int idx = (cur + n + 1) % ring.Length;
            cur = idx;
            var nk = ring[idx];
            Set(nk, a, b);
            nk.Count = n + 1;
            nk.Dt = s;
            nk.Link = prev;
            if (n > 0) Fill(idx + ring.Length, idx + ring.Length - (n + 1));
        }

        int Slot(int i) { i %= ring.Length; return i < 0 ? i + ring.Length : i; }

        /// <summary>The points between key slots hi (newer) and lo (older): the middle one first, then each half.</summary>
        void Fill(int hi, int lo)
        {
            if (hi - lo <= 1) return;
            int m = (hi + lo) / 2;
            Midpoint(ring[Slot(hi)], ring[Slot(lo)], ring[Slot(m)]);
            Fill(hi, m);
            Fill(m, lo);
        }

        static void Set(Key k, float[] a, float[] b)
        {
            k.AX = a[0]; k.AY = a[1]; k.AZ = a[2]; k.BX = b[0]; k.BY = b[1]; k.BZ = b[2];
        }

        /// <summary>0x032F5FA8: the point between keys a (newer) and b (older) on the arc through both blades.</summary>
        public static void Midpoint(Key a, Key b, Key o)
        {
            float vax = a.BX - a.AX, vay = a.BY - a.AY, vaz = a.BZ - a.AZ;
            float vbx = b.BX - b.AX, vby = b.BY - b.AY, vbz = b.BZ - b.AZ;
            float dot = vbx * vax + vby * vay + vbz * vaz;
            float len = (float)Math.Sqrt((vbx * vbx + vby * vby + vbz * vbz) * (vax * vax + vay * vay + vaz * vaz));
            float c = dot / len;
            float h = Bad(c) ? 0 : (float)Math.Acos(Clamp1(c)) * 0.5f;
            o.Count = a.Count;
            if (Math.Abs(h) < 0.001f)
            {
                o.AX = (b.AX + a.AX) * 0.5f; o.AY = (b.AY + a.AY) * 0.5f; o.AZ = (b.AZ + a.AZ) * 0.5f;
                o.BX = (b.BX + a.BX) * 0.5f; o.BY = (b.BY + a.BY) * 0.5f; o.BZ = (b.BZ + a.BZ) * 0.5f;
                return;
            }
            float nx, ny, nz;
            if (Math.Abs(dot) > 0.9997f)       // the raw dot (the blades' lengths in it), as the game compares it
            {
                nx = vbx * 0.5f + vax * 0.5f; ny = vby * 0.5f + vay * 0.5f; nz = vbz * 0.5f + vaz * 0.5f;
            }
            else
            {
                float th = (float)Math.Acos(Math.Abs(dot));
                float wb = (float)Math.Sin(0.5f * th), wa = (float)Math.Sin(0.5f * th);
                if (dot < 0) wb = -wb;
                float inv = 1f / (float)Math.Sin(th);
                nx = (vbx * wb + vax * wa) * inv; ny = (vby * wb + vay * wa) * inv; nz = (vbz * wb + vaz * wa) * inv;
            }
            float l2 = nx * nx + ny * ny + nz * nz;
            if (l2 != 0)
            {
                float il = 1f / (float)Math.Sqrt(l2);
                nx *= il; ny *= il; nz *= il;
            }
            float sh = (float)Math.Sin(h), ch = (float)Math.Cos(h);
            float dx = a.AX - b.AX, dy = a.AY - b.AY, dz = a.AZ - b.AZ;
            float k = (float)Math.Sqrt(dx * dx + dy * dy + dz * dz) * 0.5f / sh;
            k = k - k * ch;
            o.AX = nx * k + (b.AX + a.AX) * 0.5f; o.AY = ny * k + (b.AY + a.AY) * 0.5f; o.AZ = nz * k + (b.AZ + a.AZ) * 0.5f;
            dx = a.BX - b.BX; dy = a.BY - b.BY; dz = a.BZ - b.BZ;
            k = (float)Math.Sqrt(dx * dx + dy * dy + dz * dz) * 0.5f / sh;
            k = k - k * ch;
            o.BX = nx * k + (b.BX + a.BX) * 0.5f; o.BY = ny * k + (b.BY + a.BY) * 0.5f; o.BZ = nz * k + (b.BZ + a.BZ) * 0.5f;
        }

        /// <summary>The drawn points (0x032F804C / 0x032F84D0), newest first; none with fewer than two keys or points.</summary>
        public List<Row> Rows()
        {
            var o = new List<Row>();
            if (Dead || cur < 0 || Keys < 2) return o;
            float total = 0;
            int count = 0;
            for (int k = cur; k >= 0; k = ring[k].Link)
            {
                if (ring[k].Link >= 0) total += ring[k].Dt;
                count += ring[k].Count;
            }
            if (count < 2) return o;
            float invT = 1f / total, invB = 1f / (Blur - 1);
            float t = 0, p = Slide;
            for (int k = cur; k >= 0; k = ring[k].Link)
            {
                var key = ring[k];
                float dt = invT * key.Dt / key.Count, dp = key.Dt * invB / key.Count;
                for (int j = 0; j < key.Count; j++)
                {
                    var s = ring[Slot(k - j)];
                    o.Add(new Row { AX = s.AX, AY = s.AY, AZ = s.AZ, BX = s.BX, BY = s.BY, BZ = s.BZ, T = t, U = 1 - Math.Min(p, 1f) });
                    t += dt;
                    p += dp;
                }
            }
            return o;
        }

        /// <summary>A trail from its start to game frame now: blade(g) gives the blade's two points on game frame g (null:
        /// unknown, no key). The terminate frame's tick already fades (the script runs before the effects' update; not
        /// confirmed in game).</summary>
        public static TrailSim Run(TrailData t, int now, Func<int, float[][]> blade)
        {
            var sim = new TrailSim(t.Blur);
            for (int g = t.StartFrame; g <= now && !sim.Dead; g++)
            {
                if (t.EndFrame >= 0 && g == t.EndFrame) sim.Terminate(t.Fade);
                if (sim.Dead) break;
                var ab = blade(g);
                if (ab == null) continue;
                sim.Tick(ab[0], ab[1]);
            }
            return sim;
        }
    }
}
