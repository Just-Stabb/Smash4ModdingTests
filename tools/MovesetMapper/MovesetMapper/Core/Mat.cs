using System;

namespace MovesetMapper.Core
{
    /// <summary>A 3-vector of doubles.</summary>
    public struct Vec3
    {
        public double X, Y, Z;
        public Vec3(double x, double y, double z) { X = x; Y = y; Z = z; }
        public static readonly Vec3 Zero = new Vec3(0, 0, 0);
        public static readonly Vec3 One = new Vec3(1, 1, 1);
        public double this[int i] { get { return i == 0 ? X : i == 1 ? Y : Z; } }
        public static Vec3 operator +(Vec3 a, Vec3 b) { return new Vec3(a.X + b.X, a.Y + b.Y, a.Z + b.Z); }
        public static Vec3 operator -(Vec3 a, Vec3 b) { return new Vec3(a.X - b.X, a.Y - b.Y, a.Z - b.Z); }
        public static Vec3 operator -(Vec3 a) { return new Vec3(-a.X, -a.Y, -a.Z); }
        public static Vec3 operator *(Vec3 a, double s) { return new Vec3(a.X * s, a.Y * s, a.Z * s); }
        public double Length { get { return Math.Sqrt(X * X + Y * Y + Z * Z); } }
        public override string ToString() { return string.Format(System.Globalization.CultureInfo.InvariantCulture, "({0:0.###}, {1:0.###}, {2:0.###})", X, Y, Z); }
    }

    /// <summary>A 4x4 matrix of doubles, row-major, column vectors (p' = M p): translation in column 3.</summary>
    public class Mat
    {
        public readonly double[] M = new double[16];

        public double this[int r, int c] { get { return M[r * 4 + c]; } set { M[r * 4 + c] = value; } }

        public static Mat Identity()
        {
            var m = new Mat();
            m.M[0] = m.M[5] = m.M[10] = m.M[15] = 1;
            return m;
        }

        public static Mat operator *(Mat a, Mat b)
        {
            var m = new Mat();
            for (int r = 0; r < 4; r++)
                for (int c = 0; c < 4; c++)
                {
                    double s = 0;
                    for (int k = 0; k < 4; k++) s += a.M[r * 4 + k] * b.M[k * 4 + c];
                    m.M[r * 4 + c] = s;
                }
            return m;
        }

        public static Mat Translation(Vec3 t)
        {
            var m = Identity();
            m[0, 3] = t.X; m[1, 3] = t.Y; m[2, 3] = t.Z;
            return m;
        }

        public static Mat Scaling(Vec3 s)
        {
            var m = Identity();
            m[0, 0] = s.X; m[1, 1] = s.Y; m[2, 2] = s.Z;
            return m;
        }

        public static Mat RotX(double deg)
        {
            double a = deg * Math.PI / 180, c = Math.Cos(a), s = Math.Sin(a);
            var m = Identity();
            m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c;
            return m;
        }

        public static Mat RotY(double deg)
        {
            double a = deg * Math.PI / 180, c = Math.Cos(a), s = Math.Sin(a);
            var m = Identity();
            m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c;
            return m;
        }

        public static Mat RotZ(double deg)
        {
            double a = deg * Math.PI / 180, c = Math.Cos(a), s = Math.Sin(a);
            var m = Identity();
            m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c;
            return m;
        }

        /// <summary>Euler angles in degrees (x, y, z), the axes applied in `order` ("XYZ": X first: Rz Ry Rx).</summary>
        public static Mat Euler(Vec3 deg, string order = "XYZ")
        {
            var m = Identity();
            foreach (char ax in order)
            {
                var r = ax == 'X' ? RotX(deg.X) : ax == 'Y' ? RotY(deg.Y) : RotZ(deg.Z);
                m = r * m;
            }
            return m;
        }

        public Vec3 Position { get { return new Vec3(M[3], M[7], M[11]); } }

        public Vec3 Transform(Vec3 p)
        {
            return new Vec3(M[0] * p.X + M[1] * p.Y + M[2] * p.Z + M[3],
                            M[4] * p.X + M[5] * p.Y + M[6] * p.Z + M[7],
                            M[8] * p.X + M[9] * p.Y + M[10] * p.Z + M[11]);
        }

        public Vec3 TransformDir(Vec3 p)
        {
            return new Vec3(M[0] * p.X + M[1] * p.Y + M[2] * p.Z, M[4] * p.X + M[5] * p.Y + M[6] * p.Z, M[8] * p.X + M[9] * p.Y + M[10] * p.Z);
        }

        public Mat Transposed3()
        {
            var m = Identity();
            for (int r = 0; r < 3; r++) for (int c = 0; c < 3; c++) m[r, c] = this[c, r];
            return m;
        }

        /// <summary>The inverse (Gauss-Jordan; a singular matrix gives the identity).</summary>
        public Mat Inverse()
        {
            var a = (double[])M.Clone();
            var inv = Identity().M;
            for (int col = 0; col < 4; col++)
            {
                int piv = col;
                for (int r = col + 1; r < 4; r++) if (Math.Abs(a[r * 4 + col]) > Math.Abs(a[piv * 4 + col])) piv = r;
                if (Math.Abs(a[piv * 4 + col]) < 1e-300) return Identity();
                if (piv != col)
                    for (int k = 0; k < 4; k++)
                    {
                        double t = a[col * 4 + k]; a[col * 4 + k] = a[piv * 4 + k]; a[piv * 4 + k] = t;
                        t = inv[col * 4 + k]; inv[col * 4 + k] = inv[piv * 4 + k]; inv[piv * 4 + k] = t;
                    }
                double d = a[col * 4 + col];
                for (int k = 0; k < 4; k++) { a[col * 4 + k] /= d; inv[col * 4 + k] /= d; }
                for (int r = 0; r < 4; r++)
                {
                    if (r == col) continue;
                    double f = a[r * 4 + col];
                    if (f == 0) continue;
                    for (int k = 0; k < 4; k++) { a[r * 4 + k] -= f * a[col * 4 + k]; inv[r * 4 + k] -= f * inv[col * 4 + k]; }
                }
            }
            var m = new Mat();
            Array.Copy(inv, m.M, 16);
            return m;
        }
    }
}
