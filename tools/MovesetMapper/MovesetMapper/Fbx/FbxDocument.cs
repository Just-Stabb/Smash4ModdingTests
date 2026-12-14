using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;

namespace MovesetMapper.Fbx
{
    /// <summary>A malformed or unsupported FBX file.</summary>
    public class FbxException : Exception
    {
        public FbxException(string message) : base(message) { }
    }

    /// <summary>An FBX node: its name, its properties and its children. Properties: long (I, L, Y), double (F, D),
    /// bool (C), string (S: Latin-1, so binary object names keep their "\0\x01" separator), byte[] (R), and arrays as
    /// double[] (f, d) or long[] (i, l, b). ASCII files give the same shapes (integers long, decimals double, arrays
    /// from "*N { a: ... }").</summary>
    public class FbxNode
    {
        public string Name;
        public readonly List<object> Props = new List<object>();
        public readonly List<FbxNode> Children = new List<FbxNode>();

        public FbxNode(string name) { Name = name; }

        public FbxNode Child(string name) { return Children.FirstOrDefault(c => c.Name == name); }
        public IEnumerable<FbxNode> ChildrenNamed(string name) { return Children.Where(c => c.Name == name); }

        public override string ToString() { return Name + " (" + Props.Count + " props, " + Children.Count + " children)"; }

        public static double Num(object o)
        {
            if (o is double) return (double)o;
            if (o is long) return (long)o;
            if (o is int) return (int)o;
            if (o is bool) return (bool)o ? 1 : 0;
            if (o is string)
            {
                double d;
                if (double.TryParse((string)o, NumberStyles.Float, CultureInfo.InvariantCulture, out d)) return d;
            }
            throw new FbxException("a number expected, found " + (o == null ? "nothing" : o.GetType().Name));
        }

        public static long Int(object o)
        {
            if (o is long) return (long)o;
            if (o is int) return (int)o;
            if (o is double) return (long)Math.Round((double)o);
            if (o is bool) return (bool)o ? 1 : 0;
            throw new FbxException("an integer expected, found " + (o == null ? "nothing" : o.GetType().Name));
        }

        public static string Str(object o) { return o as string ?? (o == null ? "" : Convert.ToString(o, CultureInfo.InvariantCulture)); }

        /// <summary>A property that is an array, as doubles (null if it isn't one).</summary>
        public double[] Doubles(int i = 0)
        {
            if (i >= Props.Count) return null;
            var d = Props[i] as double[];
            if (d != null) return d;
            var l = Props[i] as long[];
            return l == null ? null : l.Select(x => (double)x).ToArray();
        }

        public long[] Longs(int i = 0)
        {
            if (i >= Props.Count) return null;
            var l = Props[i] as long[];
            if (l != null) return l;
            var d = Props[i] as double[];
            return d == null ? null : d.Select(x => (long)Math.Round(x)).ToArray();
        }
    }

    /// <summary>A whole FBX file: binary (7.x, 32- or 64-bit node records) or ASCII (7.x).</summary>
    public class FbxDocument
    {
        public int Version;
        public bool Ascii;
        public readonly List<FbxNode> Nodes = new List<FbxNode>();

        public string Kind { get { return Ascii ? "ascii" : "binary"; } }
        public FbxNode Top(string name) { return Nodes.FirstOrDefault(n => n.Name == name); }

        static readonly Encoding Latin1 = Encoding.GetEncoding(28591);
        const string BinaryMagic = "Kaydara FBX Binary  ";

        public static FbxDocument Load(string path)
        {
            byte[] d;
            try { d = File.ReadAllBytes(path); }
            catch (Exception e) { throw new FbxException(Path.GetFileName(path) + ": can't read (" + e.Message + ")"); }
            try { return Parse(d); }
            catch (FbxException e) { throw new FbxException(Path.GetFileName(path) + ": " + e.Message); }
        }

        public static FbxDocument Parse(byte[] d)
        {
            if (d.Length >= 27 && Latin1.GetString(d, 0, 20) == BinaryMagic)
                return ParseBinary(d);
            string text = Encoding.UTF8.GetString(d);
            string head = text.Length > 100000 ? text.Substring(0, 100000) : text;
            if (!head.Contains("FBXHeaderExtension") && !text.Contains("Objects"))
                throw new FbxException("neither a binary nor an ASCII FBX");
            return ParseAscii(text);
        }

        // ------------------------------------------------------------ binary
        static FbxDocument ParseBinary(byte[] d)
        {
            var doc = new FbxDocument { Version = BitConverter.ToInt32(d, 23) };
            bool wide = doc.Version >= 7500;
            int o = 27;
            while (o < d.Length)
            {
                FbxNode n;
                o = ReadNode(d, o, wide, 0, out n);
                if (n == null) break;
                doc.Nodes.Add(n);
            }
            return doc;
        }

        static long Word(byte[] d, int o, bool wide)
        {
            if (o + (wide ? 8 : 4) > d.Length) throw new FbxException("cut short at 0x" + o.ToString("X"));
            return wide ? BitConverter.ToInt64(d, o) : BitConverter.ToUInt32(d, o);
        }

        static int ReadNode(byte[] d, int o, bool wide, int depth, out FbxNode node)
        {
            node = null;
            if (depth > 64) throw new FbxException("nodes nested deeper than 64 at 0x" + o.ToString("X"));
            int start = o;
            int w = wide ? 8 : 4;
            long end = Word(d, o, wide), nprops = Word(d, o + w, wide);
            o += 3 * w;
            if (o >= d.Length) throw new FbxException("cut short at 0x" + o.ToString("X"));
            int nl = d[o];
            if (o + 1 + nl > d.Length) throw new FbxException("cut short at 0x" + o.ToString("X"));
            string name = Latin1.GetString(d, o + 1, nl);
            o += 1 + nl;
            if (end == 0) return o;
            if (end <= start || end > d.Length)
                throw new FbxException(string.Format("a node at 0x{0:X} ends at 0x{1:X} (outside the file)", start, end));
            var n = new FbxNode(name);
            for (long i = 0; i < nprops; i++)
            {
                object v;
                o = ReadProp(d, o, out v);
                n.Props.Add(v);
            }
            int nullLen = wide ? 25 : 13;
            while (o < end - nullLen)
            {
                FbxNode k;
                o = ReadNode(d, o, wide, depth + 1, out k);
                if (k == null) break;
                n.Children.Add(k);
            }
            node = n;
            return (int)end;
        }

        static void Need(byte[] d, int o, int n)
        {
            if (o < 0 || n < 0 || o + n > d.Length) throw new FbxException("a property at 0x" + o.ToString("X") + " runs past the end");
        }

        static int ReadProp(byte[] d, int o, out object v)
        {
            Need(d, o, 1);
            char t = (char)d[o++];
            switch (t)
            {
                case 'Y': Need(d, o, 2); v = (long)BitConverter.ToInt16(d, o); return o + 2;
                case 'C': Need(d, o, 1); v = d[o] != 0; return o + 1;
                case 'I': Need(d, o, 4); v = (long)BitConverter.ToInt32(d, o); return o + 4;
                case 'F': Need(d, o, 4); v = (double)BitConverter.ToSingle(d, o); return o + 4;
                case 'D': Need(d, o, 8); v = BitConverter.ToDouble(d, o); return o + 8;
                case 'L': Need(d, o, 8); v = BitConverter.ToInt64(d, o); return o + 8;
                case 'S':
                case 'R':
                    {
                        Need(d, o, 4);
                        int n = BitConverter.ToInt32(d, o);
                        Need(d, o + 4, n);
                        if (t == 'S') v = Latin1.GetString(d, o + 4, n);
                        else { var b = new byte[n]; Array.Copy(d, o + 4, b, 0, n); v = b; }
                        return o + 4 + n;
                    }
                case 'f':
                case 'd':
                case 'l':
                case 'i':
                case 'b':
                    {
                        Need(d, o, 12);
                        int count = BitConverter.ToInt32(d, o), enc = BitConverter.ToInt32(d, o + 4), clen = BitConverter.ToInt32(d, o + 8);
                        o += 12;
                        Need(d, o, clen);
                        int size = t == 'd' || t == 'l' ? 8 : t == 'b' ? 1 : 4;
                        if (count < 0 || (long)count * size > int.MaxValue) throw new FbxException("an array of " + count + " at 0x" + o.ToString("X"));
                        byte[] raw;
                        if (enc == 1) raw = Inflate(d, o, clen, count * size);
                        else { raw = new byte[clen]; Array.Copy(d, o, raw, 0, clen); }
                        if (raw.Length < count * size)
                            throw new FbxException("a property array at 0x" + (o - 12).ToString("X") + " is shorter than its count");
                        if (t == 'f' || t == 'd')
                        {
                            var a = new double[count];
                            for (int k = 0; k < count; k++) a[k] = t == 'f' ? BitConverter.ToSingle(raw, 4 * k) : BitConverter.ToDouble(raw, 8 * k);
                            v = a;
                        }
                        else
                        {
                            var a = new long[count];
                            for (int k = 0; k < count; k++)
                                a[k] = t == 'l' ? BitConverter.ToInt64(raw, 8 * k) : t == 'i' ? BitConverter.ToInt32(raw, 4 * k) : raw[k];
                            v = a;
                        }
                        return o + clen;
                    }
                default:
                    throw new FbxException(string.Format("property type '{0}' at 0x{1:X}", t, o - 1));
            }
        }

        /// <summary>zlib (RFC 1950) -> bytes: the 2-byte header skipped, the deflate stream read (the Adler-32 ignored).</summary>
        static byte[] Inflate(byte[] d, int o, int len, int want)
        {
            if (len < 2) throw new FbxException("a compressed array at 0x" + o.ToString("X") + " is empty");
            try
            {
                using (var ms = new MemoryStream(d, o + 2, len - 2))
                using (var z = new DeflateStream(ms, CompressionMode.Decompress))
                {
                    var outp = new byte[want];
                    int got = 0;
                    while (got < want)
                    {
                        int n = z.Read(outp, got, want - got);
                        if (n <= 0) break;
                        got += n;
                    }
                    if (got < want) Array.Resize(ref outp, got);
                    return outp;
                }
            }
            catch (InvalidDataException e) { throw new FbxException("a compressed array at 0x" + o.ToString("X") + ": " + e.Message); }
        }

        // ------------------------------------------------------------ ASCII
        enum Tok { None, Name, Str, Star, Num, Open, Close, Comma, Word }

        class Lexer
        {
            readonly string s;
            public int Pos;
            public Tok Kind;
            public string Text;
            public int Start;

            public Lexer(string text) { s = text; }

            static bool IsNameStart(char c) { return char.IsLetter(c) || c == '_'; }
            static bool IsNameChar(char c) { return char.IsLetterOrDigit(c) || c == '_' || c == '|' || c == '-'; }

            /// <summary>Reads the next token (Pos moves past it); Kind None at the end.</summary>
            public void Next()
            {
                while (true)
                {
                    while (Pos < s.Length && char.IsWhiteSpace(s[Pos])) Pos++;
                    if (Pos < s.Length && s[Pos] == ';') { while (Pos < s.Length && s[Pos] != '\n') Pos++; continue; }
                    break;
                }
                Start = Pos;
                Text = null;
                if (Pos >= s.Length) { Kind = Tok.None; return; }
                char c = s[Pos];
                if (c == '"')
                {
                    int e = s.IndexOf('"', Pos + 1);
                    if (e < 0) throw new FbxException("ASCII FBX: a string is not closed at character " + Pos);
                    Text = s.Substring(Pos + 1, e - Pos - 1);
                    Kind = Tok.Str;
                    Pos = e + 1;
                    return;
                }
                if (c == '{') { Kind = Tok.Open; Pos++; return; }
                if (c == '}') { Kind = Tok.Close; Pos++; return; }
                if (c == ',') { Kind = Tok.Comma; Pos++; return; }
                if (c == '*')
                {
                    int e = Pos + 1;
                    while (e < s.Length && char.IsDigit(s[e])) e++;
                    Text = s.Substring(Pos + 1, e - Pos - 1);
                    Kind = Tok.Star;
                    Pos = e;
                    return;
                }
                if (IsNameStart(c))
                {
                    int e = Pos + 1;
                    while (e < s.Length && IsNameChar(s[e])) e++;
                    int k = e;
                    while (k < s.Length && (s[k] == ' ' || s[k] == '\t')) k++;
                    if (k < s.Length && s[k] == ':')
                    {
                        Text = s.Substring(Pos, e - Pos);
                        Kind = Tok.Name;
                        Pos = k + 1;
                        return;
                    }
                    // a bare word (T / F / Y / W flags): letters, digits, _ . - |
                    e = Pos + 1;
                    while (e < s.Length && (IsNameChar(s[e]) || s[e] == '.')) e++;
                    Text = s.Substring(Pos, e - Pos);
                    Kind = Tok.Word;
                    Pos = e;
                    return;
                }
                if (c == '-' || c == '+' || c == '.' || char.IsDigit(c))
                {
                    int e = Pos + 1;
                    while (e < s.Length && (char.IsDigit(s[e]) || s[e] == '.' || s[e] == 'e' || s[e] == 'E' ||
                                            ((s[e] == '-' || s[e] == '+') && (s[e - 1] == 'e' || s[e - 1] == 'E')))) e++;
                    Text = s.Substring(Pos, e - Pos);
                    Kind = Tok.Num;
                    Pos = e;
                    return;
                }
                throw new FbxException("ASCII FBX: can't read at character " + Pos + ": " + Snip(Pos));
            }

            public string Snip(int at) { return s.Substring(at, Math.Min(30, s.Length - at)).Replace("\n", " "); }

            public int Peek(out Tok kind)
            {
                int save = Pos;
                Tok k = Kind; string t = Text; int st = Start;
                Next();
                kind = Kind;
                int after = Pos;
                Pos = save; Kind = k; Text = t; Start = st;
                return after;
            }

            public string Source { get { return s; } }
        }

        static object Number(string t)
        {
            long l;
            if (t.IndexOfAny(new[] { '.', 'e', 'E' }) < 0 && long.TryParse(t, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out l))
                return l;
            double d;
            if (double.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out d)) return d;
            throw new FbxException("ASCII FBX: not a number: " + t);
        }

        static FbxDocument ParseAscii(string text)
        {
            var doc = new FbxDocument { Ascii = true };
            // "; FBX 7.4.0 project file"
            int at = text.IndexOf("; FBX ", StringComparison.Ordinal);
            if (at >= 0 && at < 4096)
            {
                var parts = text.Substring(at + 6, Math.Min(20, text.Length - at - 6)).Split(' ', '\r', '\n')[0].Split('.');
                int a, b, c;
                if (parts.Length >= 3 && int.TryParse(parts[0], out a) && int.TryParse(parts[1], out b) && int.TryParse(parts[2], out c))
                    doc.Version = a * 1000 + b * 100 + c;
            }
            var lx = new Lexer(text);
            lx.Next();
            doc.Nodes.AddRange(Block(lx, false, 0));
            if (doc.Version == 0)
            {
                var h = doc.Top("FBXHeaderExtension");
                var v = h == null ? null : h.Child("FBXVersion");
                if (v != null && v.Props.Count > 0) doc.Version = (int)FbxNode.Int(v.Props[0]);
            }
            return doc;
        }

        static bool IsValue(Tok k) { return k == Tok.Str || k == Tok.Num || k == Tok.Star || k == Tok.Word; }

        static object Value(Lexer lx)
        {
            switch (lx.Kind)
            {
                case Tok.Str: return lx.Text;
                case Tok.Num: return Number(lx.Text);
                case Tok.Star: return new ArrayMark { Count = int.Parse(lx.Text, CultureInfo.InvariantCulture) };
                default: return lx.Text;
            }
        }

        class ArrayMark { public int Count; }

        /// <summary>Nodes until the end (outer) or the closing brace (inner); the lexer is on the first token.</summary>
        static List<FbxNode> Block(Lexer lx, bool inner, int depth)
        {
            if (depth > 64) throw new FbxException("ASCII FBX: nested deeper than 64");
            var outp = new List<FbxNode>();
            while (true)
            {
                if (lx.Kind == Tok.None)
                {
                    if (inner) throw new FbxException("ASCII FBX: a block is not closed");
                    return outp;
                }
                if (lx.Kind == Tok.Close)
                {
                    if (!inner) throw new FbxException("ASCII FBX: a \"}\" too many at character " + lx.Start);
                    lx.Next();
                    return outp;
                }
                if (lx.Kind != Tok.Name) throw new FbxException("ASCII FBX: a name expected at character " + lx.Start + ": " + lx.Snip(lx.Start));
                var n = new FbxNode(lx.Text);
                lx.Next();
                if (IsValue(lx.Kind))
                {
                    n.Props.Add(Value(lx));
                    lx.Next();
                    while (lx.Kind == Tok.Comma)
                    {
                        lx.Next();
                        if (!IsValue(lx.Kind)) break;
                        n.Props.Add(Value(lx));
                        lx.Next();
                    }
                }
                if (lx.Kind == Tok.Open)
                {
                    var mark = n.Props.Count > 0 ? n.Props[0] as ArrayMark : null;
                    if (mark != null)
                    {
                        // *N { a: v, v, ... }
                        lx.Next();
                        if (lx.Kind != Tok.Name || lx.Text != "a")
                            throw new FbxException("ASCII FBX: an array of " + n.Name + " is not \"a: ...\"");
                        var vals = new List<object>();
                        lx.Next();
                        while (lx.Kind == Tok.Num || lx.Kind == Tok.Comma)
                        {
                            if (lx.Kind == Tok.Num) vals.Add(Number(lx.Text));
                            lx.Next();
                        }
                        if (lx.Kind != Tok.Close) throw new FbxException("ASCII FBX: an array of " + n.Name + " is not closed");
                        lx.Next();
                        n.Props.Clear();
                        if (vals.All(v => v is long)) n.Props.Add(vals.Select(v => (long)v).ToArray());
                        else n.Props.Add(vals.Select(FbxNode.Num).ToArray());
                    }
                    else
                    {
                        lx.Next();
                        n.Children.AddRange(Block(lx, true, depth + 1));
                    }
                }
                else
                {
                    for (int i = 0; i < n.Props.Count; i++)
                        if (n.Props[i] is ArrayMark) n.Props[i] = new long[0];
                }
                outp.Add(n);
            }
        }
    }
}
