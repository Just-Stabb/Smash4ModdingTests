using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;

namespace MovesetMapper.Core
{
    /// <summary>A JSON object whose keys are written in the order they were added (the mapping file's fixed order).</summary>
    public class JObj : IEnumerable<KeyValuePair<string, object>>
    {
        readonly List<KeyValuePair<string, object>> items = new List<KeyValuePair<string, object>>();

        public void Add(string key, object value) { items.Add(new KeyValuePair<string, object>(key, value)); }
        public int Count { get { return items.Count; } }
        public IEnumerator<KeyValuePair<string, object>> GetEnumerator() { return items.GetEnumerator(); }
        IEnumerator IEnumerable.GetEnumerator() { return items.GetEnumerator(); }
    }

    public class JsonException : Exception
    {
        public JsonException(string message) : base(message) { }
    }

    /// <summary>A small JSON reader and a deterministic writer (.NET 4.0 has no JSON in the base library). Reading gives
    /// Dictionary&lt;string, object&gt; (ordinal keys), List&lt;object&gt;, string, long (whole numbers), double, bool and
    /// null. Writing: JObj keys in their order, dictionaries' keys sorted (ordinal), two-space indents; a container from
    /// the second level down goes on one line when it fits in 110 characters; doubles in their shortest round-trip form.</summary>
    public static class Json
    {
        // ------------------------------------------------------------ reading
        public static object Parse(string text)
        {
            int i = 0;
            var v = Value(text, ref i, 0);
            Ws(text, ref i);
            if (i < text.Length) throw Err(text, i, "text after the end");
            return v;
        }

        static JsonException Err(string s, int i, string what)
        {
            int line = 1, col = 1;
            for (int k = 0; k < i && k < s.Length; k++) { if (s[k] == '\n') { line++; col = 1; } else col++; }
            return new JsonException(string.Format("JSON line {0}, column {1}: {2}", line, col, what));
        }

        static void Ws(string s, ref int i) { while (i < s.Length && (s[i] == ' ' || s[i] == '\t' || s[i] == '\n' || s[i] == '\r' || s[i] == '﻿')) i++; }

        static object Value(string s, ref int i, int depth)
        {
            if (depth > 200) throw Err(s, i, "nested too deep");
            Ws(s, ref i);
            if (i >= s.Length) throw Err(s, i, "a value expected");
            char c = s[i];
            if (c == '{')
            {
                i++;
                var d = new Dictionary<string, object>(StringComparer.Ordinal);
                Ws(s, ref i);
                if (i < s.Length && s[i] == '}') { i++; return d; }
                while (true)
                {
                    Ws(s, ref i);
                    if (i >= s.Length || s[i] != '"') throw Err(s, i, "a key expected");
                    string k = Str(s, ref i);
                    Ws(s, ref i);
                    if (i >= s.Length || s[i] != ':') throw Err(s, i, "':' expected");
                    i++;
                    d[k] = Value(s, ref i, depth + 1);
                    Ws(s, ref i);
                    if (i < s.Length && s[i] == ',') { i++; continue; }
                    if (i < s.Length && s[i] == '}') { i++; return d; }
                    throw Err(s, i, "',' or '}' expected");
                }
            }
            if (c == '[')
            {
                i++;
                var l = new List<object>();
                Ws(s, ref i);
                if (i < s.Length && s[i] == ']') { i++; return l; }
                while (true)
                {
                    l.Add(Value(s, ref i, depth + 1));
                    Ws(s, ref i);
                    if (i < s.Length && s[i] == ',') { i++; continue; }
                    if (i < s.Length && s[i] == ']') { i++; return l; }
                    throw Err(s, i, "',' or ']' expected");
                }
            }
            if (c == '"') return Str(s, ref i);
            if (Lit(s, ref i, "true")) return true;
            if (Lit(s, ref i, "false")) return false;
            if (Lit(s, ref i, "null")) return null;
            int st = i;
            if (i < s.Length && (s[i] == '-' || s[i] == '+')) i++;
            while (i < s.Length && (char.IsDigit(s[i]) || s[i] == '.' || s[i] == 'e' || s[i] == 'E' || ((s[i] == '-' || s[i] == '+') && (s[i - 1] == 'e' || s[i - 1] == 'E')))) i++;
            string t = s.Substring(st, i - st);
            if (t.Length == 0) throw Err(s, st, "a value expected");
            long lv;
            if (t.IndexOfAny(new[] { '.', 'e', 'E' }) < 0 && long.TryParse(t, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out lv)) return lv;
            double dv;
            if (double.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out dv)) return dv;
            throw Err(s, st, "not a number: " + t);
        }

        static bool Lit(string s, ref int i, string w)
        {
            if (string.CompareOrdinal(s, i, w, 0, w.Length) != 0) return false;
            i += w.Length;
            return true;
        }

        static string Str(string s, ref int i)
        {
            i++;
            var sb = new StringBuilder();
            while (true)
            {
                if (i >= s.Length) throw Err(s, i, "a string is not closed");
                char c = s[i++];
                if (c == '"') return sb.ToString();
                if (c != '\\') { sb.Append(c); continue; }
                if (i >= s.Length) throw Err(s, i, "a string is not closed");
                char e = s[i++];
                switch (e)
                {
                    case '"': sb.Append('"'); break;
                    case '\\': sb.Append('\\'); break;
                    case '/': sb.Append('/'); break;
                    case 'b': sb.Append('\b'); break;
                    case 'f': sb.Append('\f'); break;
                    case 'n': sb.Append('\n'); break;
                    case 'r': sb.Append('\r'); break;
                    case 't': sb.Append('\t'); break;
                    case 'u':
                        if (i + 4 > s.Length) throw Err(s, i, "a \\u escape is cut short");
                        sb.Append((char)int.Parse(s.Substring(i, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                        i += 4;
                        break;
                    default: throw Err(s, i - 1, "unknown escape \\" + e);
                }
            }
        }

        // ------------------------------------------------------------ helpers for reading a parsed document
        public static Dictionary<string, object> Obj(object o) { return o as Dictionary<string, object>; }
        public static List<object> List(object o) { return o as List<object>; }

        public static object Get(Dictionary<string, object> d, string key)
        {
            object v;
            return d != null && d.TryGetValue(key, out v) ? v : null;
        }

        public static string GetString(Dictionary<string, object> d, string key) { return Get(d, key) as string; }

        public static double? GetNumber(Dictionary<string, object> d, string key)
        {
            var v = Get(d, key);
            if (v is long) return (long)v;
            if (v is double) return (double)v;
            return null;
        }

        public static long? GetInt(Dictionary<string, object> d, string key)
        {
            var v = Get(d, key);
            if (v is long) return (long)v;
            if (v is double && (double)v == Math.Floor((double)v) && Math.Abs((double)v) < 1e15) return (long)(double)v;
            return null;
        }

        // ------------------------------------------------------------ writing
        public static string Write(object value)
        {
            var sb = new StringBuilder();
            Emit(sb, value, 0);
            sb.Append('\n');
            return sb.ToString();
        }

        const int Width = 110;

        static void Emit(StringBuilder sb, object v, int depth)
        {
            if (v is JObj || v is IDictionary)
            {
                var pairs = Pairs(v);
                if (pairs.Count == 0) { sb.Append("{}"); return; }
                if (depth >= 2)
                {
                    string one = Compact(v);
                    if (one.Length + 2 * depth <= Width) { sb.Append(one); return; }
                }
                sb.Append("{\n");
                for (int k = 0; k < pairs.Count; k++)
                {
                    sb.Append(' ', 2 * (depth + 1));
                    sb.Append(Quote(pairs[k].Key)).Append(": ");
                    Emit(sb, pairs[k].Value, depth + 1);
                    sb.Append(k + 1 < pairs.Count ? ",\n" : "\n");
                }
                sb.Append(' ', 2 * depth).Append('}');
                return;
            }
            if (v is IList && !(v is string))
            {
                var l = ((IList)v).Cast<object>().ToList();
                if (l.Count == 0) { sb.Append("[]"); return; }
                string one = Compact(v);
                // a list fitting the width, or of plain values, on one line
                if (one.Length + 2 * depth <= Width || l.All(IsScalar)) { sb.Append(one); return; }
                sb.Append("[\n");
                for (int k = 0; k < l.Count; k++)
                {
                    sb.Append(' ', 2 * (depth + 1));
                    Emit(sb, l[k], depth + 1);
                    sb.Append(k + 1 < l.Count ? ",\n" : "\n");
                }
                sb.Append(' ', 2 * depth).Append(']');
                return;
            }
            sb.Append(Scalar(v));
        }

        static bool IsScalar(object o) { return !(o is IDictionary) && !(o is JObj) && !(o is IList && !(o is string)); }

        static List<KeyValuePair<string, object>> Pairs(object v)
        {
            var j = v as JObj;
            if (j != null) return j.ToList();
            var d = (IDictionary)v;
            var keys = d.Keys.Cast<object>().Select(k => k.ToString()).ToList();
            keys.Sort(StringComparer.Ordinal);
            return keys.Select(k => new KeyValuePair<string, object>(k, d[k])).ToList();
        }

        public static string Compact(object v)
        {
            if (v is JObj || v is IDictionary)
                return "{" + string.Join(", ", Pairs(v).Select(p => Quote(p.Key) + ": " + Compact(p.Value))) + "}";
            if (v is IList && !(v is string))
                return "[" + string.Join(", ", ((IList)v).Cast<object>().Select(Compact)) + "]";
            return Scalar(v);
        }

        static string Scalar(object v)
        {
            if (v == null) return "null";
            if (v is bool) return (bool)v ? "true" : "false";
            if (v is string) return Quote((string)v);
            if (v is int || v is long || v is short) return Convert.ToInt64(v).ToString(CultureInfo.InvariantCulture);
            if (v is double || v is float)
            {
                double d = Convert.ToDouble(v);
                if (double.IsNaN(d) || double.IsInfinity(d)) return "null";
                if (d == Math.Floor(d) && Math.Abs(d) < 1e15) return ((long)d).ToString(CultureInfo.InvariantCulture);
                return d.ToString("R", CultureInfo.InvariantCulture);
            }
            return Quote(v.ToString());
        }

        public static string Quote(string s)
        {
            var sb = new StringBuilder("\"");
            foreach (char c in s)
            {
                switch (c)
                {
                    case '"': sb.Append("\\\""); break;
                    case '\\': sb.Append("\\\\"); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': sb.Append("\\r"); break;
                    case '\t': sb.Append("\\t"); break;
                    case '\b': sb.Append("\\b"); break;
                    case '\f': sb.Append("\\f"); break;
                    default:
                        if (c < 0x20) sb.AppendFormat("\\u{0:x4}", (int)c);
                        else sb.Append(c);
                        break;
                }
            }
            return sb.Append('"').ToString();
        }
    }
}
