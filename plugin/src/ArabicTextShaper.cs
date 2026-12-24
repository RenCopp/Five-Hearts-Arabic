using System;
using System.Text;
using RTLTMPro;

namespace FiveHeartsArabic
{
    /// <summary>
    /// Deterministic Arabic text preparation for TMP components rendered with
    /// isRightToLeftText = true (TMP lays the assigned characters out right-to-left):
    ///  1. Arabic letters are shaped in logical order (contextual forms + lam-alef) with
    ///     RTLTMPro's GlyphFixer; digits are preserved as Western digits and text tags are
    ///     left untouched.
    ///  2. The resulting string is in logical reading order. TMP's RTL layout draws the first
    ///     character at the right edge, so RTL text/neutral punctuation already appears in the
    ///     right order; only runs of LTR characters (Latin letters, digits, numbers such as
    ///     "176.7", "24/7", "20%" and LTR emoticons such as ":D" or ";(") are reversed so TMP
    ///     draws them left-to-right inside the RTL line.
    ///  3. Bracket characters are replaced by their mirrored counterpart ( ( <-> ), [ <-> ],
    ///     { <-> }, « <-> » ) because they are drawn in an RTL paragraph. This fixes square
    ///     brackets (which RTLTMPro's LigatureFixer did not mirror) and punctuation ordering
    ///     around ellipses / question marks / Latin runs, which RTLTMPro's LigatureFixer
    ///     shuffled when neutral punctuation sat next to LTR runs.
    /// </summary>
    internal static class ArabicTextShaper
    {
        private static FastStringBuilder s_input;
        private static FastStringBuilder s_shaped;
        private static StringBuilder s_output;

        internal static string ToTmpRtl(string input)
        {
            if (string.IsNullOrEmpty(input)) return input;

            if (s_input == null) s_input = new FastStringBuilder(2048);
            if (s_shaped == null) s_shaped = new FastStringBuilder(2048);
            if (s_output == null) s_output = new StringBuilder(2048);

            s_input.Clear();
            s_shaped.Clear();
            s_input.SetValue(input);

            // Shaping only: logical order, Western digits preserved, tags ignored by the shaper.
            GlyphFixer.Fix(s_input, s_shaped, true /* preserveNumbers */, false /* farsi */, true /* fixTextTags */);

            int len = s_shaped.Length;
            s_output.Length = 0;
            // Filter the lam-alef placeholder written by GlyphFixer (U+FFFF) and ZWNJ (U+200C).
            for (int i = 0; i < len; i++)
            {
                int code = s_shaped.Get(i);
                if (code == 0xFFFF || code == 0x200C) continue;
                s_output.Append((char)code);
            }
            string shaped = s_output.ToString();
            return BuildTmpOrder(shaped);
        }

        private static string BuildTmpOrder(string s)
        {
            int n = s.Length;
            StringBuilder sb = new StringBuilder(n + 8);
            int i = 0;
            while (i < n)
            {
                char c = s[i];

                if (c == '\n' || c == '\r')
                {
                    sb.Append(c);
                    i++;
                    continue;
                }

                // TMP rich-text tag: copy verbatim.
                if (c == '<')
                {
                    int close = FindTagEnd(s, i);
                    if (close > i)
                    {
                        sb.Append(s, i, close - i + 1);
                        i = close + 1;
                        continue;
                    }
                }

                // LTR emoticon token (":D", ":)", ":>", ";(", ...).
                int emoLen;
                if (TryEmoticon(s, i, out emoLen))
                {
                    for (int k = i + emoLen - 1; k >= i; k--) sb.Append(s[k]);
                    i += emoLen;
                    continue;
                }

                // Latin/digit run: reverse it so TMP's right-to-left layout draws it left-to-right.
                if (IsLtrCore(c))
                {
                    int end = ScanLtrRun(s, i);
                    for (int k = end - 1; k >= i; k--) sb.Append(s[k]);
                    i = end;
                    continue;
                }

                // Mirror brackets in the RTL paragraph.
                switch (c)
                {
                    case '(': sb.Append(')'); i++; continue;
                    case ')': sb.Append('('); i++; continue;
                    case '[': sb.Append(']'); i++; continue;
                    case ']': sb.Append('['); i++; continue;
                    case '{': sb.Append('}'); i++; continue;
                    case '}': sb.Append('{'); i++; continue;
                    case '\u00AB': sb.Append('\u00BB'); i++; continue; // « -> »
                    case '\u00BB': sb.Append('\u00AB'); i++; continue; // » -> «
                }

                sb.Append(c);
                i++;
            }
            return sb.ToString();
        }

        private static int FindTagEnd(string s, int start)
        {
            // Valid TMP tag: '<' followed by a non-space, no nested '<', closed by '>'.
            int n = s.Length;
            if (start + 2 >= n) return -1;
            if (s[start + 1] == ' ' || s[start + 1] == '<') return -1;
            for (int j = start + 1; j < n; j++)
            {
                char c = s[j];
                if (c == '<') return -1;
                if (c == '>') return j;
            }
            return -1;
        }

        private static bool TryEmoticon(string s, int i, out int length)
        {
            length = 0;
            char c = s[i];
            if (c != ':' && c != ';') return false;
            if (i + 1 >= s.Length) return false;
            // Only at a token boundary, so "س:(...)" or "12:30" are not taken for emoticons.
            if (i > 0)
            {
                char prev = s[i - 1];
                if (!char.IsWhiteSpace(prev) && prev != '\n' && prev != '(' && prev != ')' && prev != '[' && prev != ']')
                    return false;
            }
            char d = s[i + 1];
            switch (d)
            {
                case ')':
                case '(':
                case 'D':
                case 'P':
                case 'p':
                case 'O':
                case 'o':
                case '3':
                case '>':
                case '<':
                case '/':
                case '*':
                case '-':
                case '^':
                    length = 2;
                    return true;
            }
            return false;
        }

        private static bool IsArabicAny(char c)
        {
            return (c >= '\u0600' && c <= '\u06FF') ||
                   (c >= '\u0750' && c <= '\u077F') ||
                   (c >= '\u08A0' && c <= '\u08FF') ||
                   (c >= '\uFB50' && c <= '\uFDFF') ||
                   (c >= '\uFE70' && c <= '\uFEFF');
        }

        private static bool IsLtrCore(char c)
        {
            if (c >= '0' && c <= '9') return true;
            return char.IsLetter(c) && !IsArabicAny(c);
        }

        private static bool IsBridge(char c)
        {
            switch (c)
            {
                case '.':
                case '-':
                case '/':
                case ':':
                case ',':
                case '\'':
                case '\u2019': // ’
                case '_':
                case '+':
                case '#':
                case '&':
                case '\u00D7': // ×
                    return true;
            }
            return false;
        }

        private static int ScanLtrRun(string s, int start)
        {
            int n = s.Length;
            int j = start;
            int lastCore = start - 1;
            while (j < n)
            {
                char ch = s[j];
                if (IsLtrCore(ch))
                {
                    lastCore = j;
                    j++;
                    continue;
                }
                if (ch == '\n' || ch == '\r' || ch == '<') break;
                if (ch == '(' || ch == ')' || ch == '[' || ch == ']' || ch == '{' || ch == '}' || ch == '\u00AB' || ch == '\u00BB') break;

                if (IsBridge(ch) || ch == '%')
                {
                    int k = j;
                    while (k < n && (IsBridge(s[k]) || s[k] == '%')) k++;
                    if (k < n && IsLtrCore(s[k]))
                    {
                        // Bridge between two LTR cores: "176.7", "24/7", "T.T", "1-10".
                        j = k;
                        continue;
                    }
                    // Trailing attachment immediately after a core: "50%", "C++", "C#".
                    if (j == lastCore + 1 && (ch == '%' || ch == '+' || ch == '#'))
                    {
                        int t = j;
                        while (t < n && (s[t] == '%' || s[t] == '+' || s[t] == '#')) t++;
                        j = t;
                        break;
                    }
                    break;
                }
                break;
            }
            return j;
        }
    }
}
