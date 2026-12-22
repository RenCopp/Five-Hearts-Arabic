using System;
using System.Collections.Generic;
using RTLTMPro;
using TMPro;
using UnityEngine;

namespace FiveHeartsArabic
{
    /// <summary>
    /// Text-level RTL support (no layout mirroring):
    ///  - Arabic input: RTLSupport.FixRTL (shaping, ligatures, lam-alef, number/tag preservation)
    ///    then Reverse() to visual order, assigned with isRightToLeftText = true.
    ///  - Non-Arabic input: passed through unchanged; if the component was previously flipped by
    ///    this plugin, isRightToLeftText is restored to false.
    /// RTLTMPro.RTLTextMeshPro components are skipped because they already do this themselves.
    /// </summary>
    internal static class ArabicRtl
    {
        private static FastStringBuilder s_output;
        private static readonly HashSet<int> s_rtlInstances = new HashSet<int>();
        private static string s_lastInput;
        private static string s_lastShaped;
        private static bool s_loggedShaping;
        internal static bool LoggedError;

        public static void Reset()
        {
            s_output = new FastStringBuilder(2048);
            s_rtlInstances.Clear();
            s_lastInput = null;
            s_lastShaped = null;
            s_loggedShaping = false;
            LoggedError = false;
        }

        public static void Process(TMP_Text instance, ref string value)
        {
            if (instance == null) return;
            if (instance is RTLTextMeshPro) return; // handled by RTLTMPro's own override

            string text = value;
            bool hasArabic = ContainsArabic(text);
            int id = instance.GetInstanceID();

            if (hasArabic)
            {
                // Shaped in every language mode: in non-Arabic modes this keeps the native
                // "العربية" label in the language dropdown readable instead of reversed.
                // Whether the bundled data is served is still gated by ArabicRuntime.IsArabic.
                string shaped;
                // Subtitle/typewriter widgets repeatedly assign the same raw string every tick;
                // a one-entry reference cache keeps that path allocation-free.
                if (!ReferenceEquals(text, s_lastInput) || s_lastShaped == null)
                {
                    if (s_output == null) s_output = new FastStringBuilder(2048);
                    s_output.Clear();
                    RTLSupport.FixRTL(text, s_output, false /* farsi */, true /* fixTextTags */, true /* preserveNumbers */);
                    s_output.Reverse();
                    shaped = s_output.ToString();
                    s_lastInput = text;
                    s_lastShaped = shaped;
                }
                else
                {
                    shaped = s_lastShaped;
                }

                s_rtlInstances.Add(id);
                if (!instance.isRightToLeftText) instance.isRightToLeftText = true;
                value = shaped;

                if (!s_loggedShaping)
                {
                    s_loggedShaping = true;
                    FiveHeartsArabicPlugin.Log.LogInfo("RTL shaping active (first text length=" + text.Length + ", shaped length=" + shaped.Length + ", activeMode=" + ArabicRuntime.IsArabic + ").");
                }
                return;
            }

            // Non-Arabic content (or non-Arabic mode): if we previously flipped this component, restore LTR.
            if (s_rtlInstances.Remove(id) && instance.isRightToLeftText)
            {
                instance.isRightToLeftText = false;
            }
        }

        public static bool ContainsArabic(string s)
        {
            if (string.IsNullOrEmpty(s)) return false;
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if ((c >= '\u0600' && c <= '\u06FF') ||
                    (c >= '\u0750' && c <= '\u077F') ||
                    (c >= '\u08A0' && c <= '\u08FF') ||
                    (c >= '\uFB50' && c <= '\uFDFF') ||
                    (c >= '\uFE70' && c <= '\uFEFF'))
                {
                    return true;
                }
            }
            return false;
        }
    }
}
