using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using Storytaco;
using TMPro;
using UnityEngine;

namespace FiveHeartsArabic
{
    /// <summary>
    /// Builds a runtime TMP_FontAsset from the bundled Noto Sans Arabic TTF and injects a
    /// LocalizedFontData { LANGUAGE = Arabic } entry into the game's LocalizedFontAsset.
    /// Main fonts stay primary; they receive Noto Sans Arabic as an additional fallback, and
    /// Noto Sans Arabic receives every main font (plus TMP's default font) as fallback so that
    /// Latin letters, ASCII digits, %, symbols and Hangul keep rendering.
    /// </summary>
    internal static class ArabicFontManager
    {
        private const string FontFileName = "NotoSansArabic-Regular.ttf";
        private const string FontFamilyName = "Noto Sans Arabic";
        private const uint FR_PRIVATE = 0x10;

        private static bool s_attempted;
        private static TMP_FontAsset s_arabicFont;
        private static Material s_arabicMaterial;
        private static bool s_injected;
        private static bool s_loggedWire;

        [DllImport("gdi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern int AddFontResourceEx(string lpszFilename, uint fl, IntPtr pdv);

        public static void Reset()
        {
            s_attempted = false;
            s_arabicFont = null;
            s_arabicMaterial = null;
            s_injected = false;
            s_loggedWire = false;
        }

        public static void EnsureInjected()
        {
            if (s_injected) return;
            LocalizedFontAsset inst = LocalizedFontAsset.Instance;
            if (inst == null) return;
            InjectInto(inst);
        }

        public static void InjectInto(LocalizedFontAsset inst)
        {
            if (inst == null) return;
            if (!BuildFont()) return;

            Type t = typeof(LocalizedFontAsset);
            FieldInfo arrField = t.GetField("m_ArrayOfLocalizedFontData", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
            FieldInfo dicField = t.GetField("m_DicOfLocalizedFontAsset", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
            if (arrField == null || dicField == null)
            {
                FiveHeartsArabicPlugin.Log.LogError("LocalizedFontAsset fields not found via reflection.");
                return;
            }

            var arr = arrField.GetValue(inst) as LocalizedFontData[];
            var dic = dicField.GetValue(inst) as Dictionary<string, LocalizedFontData>;
            if (dic == null)
            {
                dic = new Dictionary<string, LocalizedFontData>();
                dicField.SetValue(inst, dic);
            }
            if (arr == null) arr = new LocalizedFontData[0];

            LocalizedFontData entry = null;
            for (int i = 0; i < arr.Length; i++)
            {
                LocalizedFontData d = arr[i];
                if (d != null && string.Equals(d.GetStringLanguage(), "Arabic", StringComparison.Ordinal))
                {
                    entry = d;
                    break;
                }
            }

            if (entry == null)
            {
                if (dic.TryGetValue("Arabic", out entry) && entry != null)
                {
                    Array.Resize(ref arr, arr.Length + 1);
                    arr[arr.Length - 1] = entry;
                    arrField.SetValue(inst, arr);
                }
                else
                {
                    entry = new LocalizedFontData
                    {
                        LANGUAGE = SystemLanguage.Arabic,
                        FONT_ASSET = s_arabicFont,
                        FONT_MATERIAL = s_arabicMaterial
                    };
                    Array.Resize(ref arr, arr.Length + 1);
                    arr[arr.Length - 1] = entry;
                    arrField.SetValue(inst, arr);
                    dic["Arabic"] = entry;
                    FiveHeartsArabicPlugin.Log.LogInfo("Injected LocalizedFontData[Arabic] into LocalizedFontAsset (array entries=" + arr.Length + ").");
                }
            }
            else
            {
                if (entry.FONT_ASSET == null) entry.FONT_ASSET = s_arabicFont;
                if (entry.FONT_MATERIAL == null) entry.FONT_MATERIAL = s_arabicMaterial;
                if (!dic.ContainsKey("Arabic")) dic["Arabic"] = entry;
            }

            if (!ReferenceEquals(entry.FONT_ASSET, s_arabicFont) || !ReferenceEquals(entry.FONT_MATERIAL, s_arabicMaterial))
            {
                entry.FONT_ASSET = s_arabicFont;
                entry.FONT_MATERIAL = s_arabicMaterial;
            }

            WireFallbacks(inst);
            s_injected = true;
        }

        private static bool BuildFont()
        {
            if (s_arabicFont != null) return true;
            if (s_attempted) return s_arabicFont != null;
            s_attempted = true;

            string path = Path.Combine(Path.Combine(FiveHeartsArabicPlugin.PluginDir, "fonts"), FontFileName);
            if (!File.Exists(path))
            {
                FiveHeartsArabicPlugin.Log.LogError("Arabic font file not found: " + path);
                return false;
            }

            // Touch TMP_Settings first so TMP shaders referenced by the game's font materials are loaded
            // before CreateFontAsset looks up TextMeshPro/Mobile/Distance Field via Shader.Find.
            try
            {
                TMP_FontAsset def = TMP_Settings.defaultFontAsset;
                if (def != null) FiveHeartsArabicPlugin.Log.LogInfo("TMP default font: " + def.name + ", shader=" + (def.material != null && def.material.shader != null ? def.material.shader.name : "null"));
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogDebug("TMP_Settings probe: " + e.Message);
            }

            // Attempt 1: dynamic Font straight from the bundled TTF path (Font(string) -> Internal_CreateFontFromPath).
            try
            {
                Font font = new Font(path);
                if (font != null)
                {
                    TMP_FontAsset fa = TMP_FontAsset.CreateFontAsset(font);
                    if (fa != null)
                    {
                        s_arabicFont = fa;
                        s_arabicMaterial = fa.material;
                        FiveHeartsArabicPlugin.Log.LogInfo("Created Arabic TMP_FontAsset from bundled TTF file: " + FontFileName);
                    }
                    else
                    {
                        FiveHeartsArabicPlugin.Log.LogWarning("TMP_FontAsset.CreateFontAsset(new Font(path)) returned null.");
                    }
                }
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogWarning("Creating Arabic font from file path failed: " + e.Message);
            }

            // Attempt 2: register the TTF for this process and create a dynamic OS font by family name.
            if (s_arabicFont == null)
            {
                try
                {
                    int added = AddFontResourceEx(path, FR_PRIVATE, IntPtr.Zero);
                    Font osFont = Font.CreateDynamicFontFromOSFont(FontFamilyName, 90);
                    if (osFont != null)
                    {
                        TMP_FontAsset fa = TMP_FontAsset.CreateFontAsset(osFont);
                        if (fa != null)
                        {
                            s_arabicFont = fa;
                            s_arabicMaterial = fa.material;
                            FiveHeartsArabicPlugin.Log.LogInfo("Created Arabic TMP_FontAsset from OS font family (AddFontResourceEx=" + added + ").");
                        }
                    }
                }
                catch (Exception e)
                {
                    FiveHeartsArabicPlugin.Log.LogError("Creating Arabic font from OS family failed: " + e);
                }
            }

            if (s_arabicFont == null)
            {
                FiveHeartsArabicPlugin.Log.LogError("Unable to create Arabic TMP_FontAsset.");
                return false;
            }

            try { s_arabicFont.name = "NotoSansArabic-Regular SDF"; } catch { }
            if (s_arabicMaterial != null)
            {
                FiveHeartsArabicPlugin.Log.LogInfo("Arabic font material: " + s_arabicMaterial.name + ", shader=" +
                    (s_arabicMaterial.shader != null ? s_arabicMaterial.shader.name : "null"));
            }
            return true;
        }

        private static void WireFallbacks(LocalizedFontAsset inst)
        {
            try
            {
                FieldInfo mainField = typeof(LocalizedFontAsset).GetField(
                    "m_ArrayOfMainFontAsset", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
                var mains = mainField != null ? mainField.GetValue(inst) as TMP_FontAsset[] : null;

                var fallbacksForArabic = new List<TMP_FontAsset>();
                if (mains != null)
                {
                    for (int i = 0; i < mains.Length; i++)
                    {
                        TMP_FontAsset m = mains[i];
                        if (m == null || ReferenceEquals(m, s_arabicFont)) continue;
                        fallbacksForArabic.Add(m);
                        AppendFallback(m, s_arabicFont);
                    }
                }

                TMP_FontAsset def = null;
                try { def = TMP_Settings.defaultFontAsset; } catch { }
                if (def != null && !ReferenceEquals(def, s_arabicFont) && !fallbacksForArabic.Contains(def))
                {
                    fallbacksForArabic.Add(def);
                }

                List<TMP_FontAsset> arFallbacks = s_arabicFont.fallbackFontAssetTable;
                if (arFallbacks == null)
                {
                    arFallbacks = new List<TMP_FontAsset>();
                    s_arabicFont.fallbackFontAssetTable = arFallbacks;
                }
                for (int i = 0; i < fallbacksForArabic.Count; i++)
                {
                    TMP_FontAsset f = fallbacksForArabic[i];
                    if (f != null && !arFallbacks.Contains(f)) arFallbacks.Add(f);
                }

                if (!s_loggedWire)
                {
                    s_loggedWire = true;
                    FiveHeartsArabicPlugin.Log.LogInfo("Font fallbacks wired: Noto Sans Arabic -> " + arFallbacks.Count + " fallback font(s); main fonts=" + (mains != null ? mains.Length : 0) + ".");
                }
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("WireFallbacks failed: " + e);
            }
        }

        private static void AppendFallback(TMP_FontAsset font, TMP_FontAsset fallback)
        {
            if (font == null || fallback == null) return;
            List<TMP_FontAsset> list = font.fallbackFontAssetTable;
            if (list == null)
            {
                list = new List<TMP_FontAsset>();
                font.fallbackFontAssetTable = list;
            }
            if (!list.Contains(fallback)) list.Add(fallback);
        }
    }
}
