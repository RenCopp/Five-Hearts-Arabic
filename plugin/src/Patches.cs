using System;
using HarmonyLib;
using Storytaco;
using TMPro;

namespace FiveHeartsArabic
{
    /// <summary>
    /// ResourceManager.LoadResourceJson(string path): the single choke point through which every
    /// script JSON (story, album, ending, select, chat, object...) is loaded. In Arabic mode we
    /// serve the pre-generated runtime JSON whose SCRIPT.ENGLISH holds the final Arabic text,
    /// because ScriptData has no ARABIC field and GetScript() falls back to ENGLISH.
    /// </summary>
    [HarmonyPatch(typeof(ResourceManager), nameof(ResourceManager.LoadResourceJson))]
    internal static class ResourceManagerLoadResourceJsonPatch
    {
        internal static int Hits;

        private static bool Prefix(string path, ref string __result)
        {
            try
            {
                if (!ArabicRuntime.IsArabic) return true;
                string json;
                if (ArabicRuntime.TryGetRuntimeScriptJson(path, out json))
                {
                    __result = json;
                    if (Hits == 0)
                    {
                        FiveHeartsArabicPlugin.Log.LogInfo("LoadResourceJson prefix served first runtime script JSON for path: " + path);
                    }
                    Hits++;
                    return false;
                }
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("LoadResourceJson prefix failed: " + e);
            }
            return true;
        }
    }

    /// <summary>TextManager.ParseJsonToDictionary(string json, string language, bool isLocal, bool isClear, bool isConvertingBB2Rich).</summary>
    [HarmonyPatch(typeof(TextManager), "ParseJsonToDictionary", new Type[] { typeof(string), typeof(string), typeof(bool), typeof(bool), typeof(bool) })]
    internal static class TextManagerParseJsonToDictionaryPatch5
    {
        private static void Prefix(ref string json, string language, bool isLocal)
        {
            try
            {
                ArabicRuntime.RewriteStringTableJson(ref json, language, isLocal);
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("ParseJsonToDictionary(5-arg) prefix failed: " + e);
            }
        }
    }

    /// <summary>TextManager.ParseJsonToDictionary(string json, bool isLocal, bool isClear, bool isConvertingBB2Rich).</summary>
    [HarmonyPatch(typeof(TextManager), "ParseJsonToDictionary", new Type[] { typeof(string), typeof(bool), typeof(bool), typeof(bool) })]
    internal static class TextManagerParseJsonToDictionaryPatch4
    {
        private static void Prefix(ref string json, bool isLocal)
        {
            try
            {
                ArabicRuntime.RewriteStringTableJson(ref json, null, isLocal);
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("ParseJsonToDictionary(4-arg) prefix failed: " + e);
            }
        }
    }

    /// <summary>Refresh the cached Arabic-mode flag whenever the game persists a language change.</summary>
    [HarmonyPatch(typeof(LocalizationSettings), nameof(LocalizationSettings.SetLanguage))]
    internal static class LocalizationSettingsSetLanguagePatch
    {
        private static void Postfix()
        {
            try
            {
                ArabicRuntime.RefreshLanguage();
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogDebug("SetLanguage postfix: " + e.Message);
            }
        }
    }

    /// <summary>Make sure the Arabic LocalizedFontData entry exists when the game initializes its font asset.</summary>
    [HarmonyPatch(typeof(LocalizedFontAsset), nameof(LocalizedFontAsset.Initialization))]
    internal static class LocalizedFontAssetInitializationPatch
    {
        private static void Postfix(LocalizedFontAsset __instance)
        {
            try
            {
                ArabicFontManager.InjectInto(__instance);
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("LocalizedFontAsset.Initialization postfix failed: " + e);
            }
        }
    }

    /// <summary>Defensive: if any FontInitializer runs before injection, inject first.</summary>
    [HarmonyPatch(typeof(FontInitializer), nameof(FontInitializer.UpdateFont))]
    internal static class FontInitializerUpdateFontPatch
    {
        private static void Prefix()
        {
            try
            {
                ArabicFontManager.EnsureInjected();
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogDebug("FontInitializer.UpdateFont prefix: " + e.Message);
            }
        }
    }

    /// <summary>
    /// TMP_Text.text setter: shape Arabic text with the game's bundled RTLTMPro engine
    /// (RTLSupport.FixRTL), reverse it to visual order and switch the component to
    /// isRightToLeftText = true (which makes TMP right-align and wrap RTL correctly).
    /// Mirrors RTLTMPro.RTLTextMeshPro.UpdateText / GetFixedText.
    /// </summary>
    [HarmonyPatch(typeof(TMP_Text), "set_text")]
    internal static class TmpTextSetTextPatch
    {
        private static void Prefix(TMP_Text __instance, ref string value)
        {
            try
            {
                ArabicRtl.Process(__instance, ref value);
            }
            catch (Exception e)
            {
                if (!ArabicRtl.LoggedError)
                {
                    ArabicRtl.LoggedError = true;
                    FiveHeartsArabicPlugin.Log.LogError("RTL set_text prefix failed: " + e);
                }
            }
        }
    }
}
