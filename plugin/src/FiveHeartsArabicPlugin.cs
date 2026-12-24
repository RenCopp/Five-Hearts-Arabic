using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;
using Storytaco;
using UnityEngine;

namespace FiveHeartsArabic
{
    /// <summary>
    /// BepInEx entry point for the Arabic localization of Five Hearts Under One Roof.
    /// Everything is applied at runtime; original game files are never modified.
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public class FiveHeartsArabicPlugin : BaseUnityPlugin
    {
        public const string PluginGuid = "com.risot.fivehearts.arabic";
        public const string PluginName = "Five Hearts Under One Roof - Arabic";
        public const string PluginVersion = "1.0.1";

        internal static ManualLogSource Log;
        internal static string PluginDir;

        private ConfigEntry<bool> _forceArabic;

        private void Awake()
        {
            Log = Logger;
            PluginDir = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
            Log.LogInfo(PluginName + " v" + PluginVersion + " loading from " + PluginDir);

            _forceArabic = Config.Bind(
                "General",
                "ForceArabicOnStart",
                false,
                "If true, the game language is forced to Arabic on every launch. When false (default), choose العربية from the in-game language dropdown.");

            ArabicRuntime.Initialize();
            ArabicFontManager.Reset();
            ArabicRtl.Reset();

            try
            {
                var harmony = new Harmony(PluginGuid);
                harmony.PatchAll(Assembly.GetExecutingAssembly());
                Log.LogInfo("Harmony patches applied (ResourceManager.LoadResourceJson, TextManager.ParseJsonToDictionary x2, LocalizationSettings.SetLanguage, LocalizedFontAsset.Initialization, FontInitializer.UpdateFont, TMP_Text.set_text).");
            }
            catch (Exception e)
            {
                Log.LogError("Harmony PatchAll failed: " + e);
            }

            try
            {
                ArabicRuntime.EnsureRegistration();
                ArabicRuntime.RefreshLanguage();
            }
            catch (Exception e)
            {
                Log.LogError("Registration failed: " + e);
            }

            try
            {
                bool envForce = Environment.GetEnvironmentVariable("FIVEHEARTS_FORCE_ARABIC") == "1";
                if (_forceArabic.Value || envForce)
                {
                    ArabicRuntime.ForceArabic();
                }
            }
            catch (Exception e)
            {
                Log.LogError("ForceArabic failed: " + e);
            }

            try
            {
                ArabicFontManager.EnsureInjected();
            }
            catch (Exception e)
            {
                Log.LogWarning("Arabic font injection deferred to first use: " + e.Message);
            }
        }

        private void Start()
        {
            // Second chance: by now every game scene Awake has run and Resources is definitely usable.
            try
            {
                ArabicRuntime.EnsureRegistration();
                ArabicRuntime.RefreshLanguage();
                ArabicFontManager.EnsureInjected();
            }
            catch (Exception e)
            {
                Log.LogWarning("Start initialization deferred: " + e.Message);
            }
        }
    }

    /// <summary>
    /// Language registration, bundled runtime data lookup and language-state cache.
    /// </summary>
    internal static class ArabicRuntime
    {
        public const string LanguageKey = "Arabic";          // SystemLanguage.Arabic.ToString()
        public const string RuntimeLanguageKey = "ARABIC";   // TextManager.CheckAndGetLanguage() result in Arabic mode
        public const int LanguageNameStringId = 5119;        // id of the language label ("العربية") in STRING
        public const string StringsResourcePath = "Scripts/STRING";

        private static bool _initialized;
        private static bool _dictRegistered;
        private static bool _listRegistered;
        private static bool _languageInitialized;
        private static bool _isArabic;
        private static string _stringsJson;
        private static string _originalStringsJson;
        private static Dictionary<string, string> _scriptFiles; // asset name -> runtime JSON path
        private static readonly Dictionary<string, string> _scriptCache = new Dictionary<string, string>(StringComparer.Ordinal);
        private static readonly HashSet<string> _loggedScripts = new HashSet<string>(StringComparer.Ordinal);
        private static bool _loggedStrings;

        public static bool IsArabic
        {
            get
            {
                if (!_languageInitialized) RefreshLanguage();
                return _isArabic;
            }
        }

        public static void Initialize()
        {
            if (_initialized) return;
            _initialized = true;
            try
            {
                string dataDir = Path.Combine(FiveHeartsArabicPlugin.PluginDir, "data");
                string stringsPath = Path.Combine(dataDir, "strings_ar.json");
                if (File.Exists(stringsPath))
                {
                    _stringsJson = File.ReadAllText(stringsPath, Encoding.UTF8);
                }
                else
                {
                    FiveHeartsArabicPlugin.Log.LogError("Missing bundled data: " + stringsPath);
                }

                _scriptFiles = new Dictionary<string, string>(StringComparer.Ordinal);
                string scriptsDir = Path.Combine(dataDir, "scripts");
                if (Directory.Exists(scriptsDir))
                {
                    string[] files = Directory.GetFiles(scriptsDir, "*.json");
                    for (int i = 0; i < files.Length; i++)
                    {
                        _scriptFiles[Path.GetFileNameWithoutExtension(files[i])] = files[i];
                    }
                }

                FiveHeartsArabicPlugin.Log.LogInfo(
                    "Bundled Arabic data loaded: strings_ar.json=" +
                    (_stringsJson != null ? _stringsJson.Length.ToString() : "0") +
                    " chars, runtime script files=" + _scriptFiles.Count);
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("Failed to load bundled Arabic data: " + e);
            }
        }

        /// <summary>
        /// Adds "Arabic" to LocalizationSettings.m_List and to the static language-name map in TextManager.
        /// Idempotent and safe to call from any patch.
        /// </summary>
        public static void EnsureRegistration()
        {
            if (_dictRegistered && _listRegistered) return;
            Initialize();

            if (!_dictRegistered)
            {
                try
                {
                    FieldInfo f = typeof(TextManager).GetField(
                        "kDICT_LANGUAGE_PAIR_TEXT",
                        BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public);
                    var dict = f != null ? f.GetValue(null) as Dictionary<string, int> : null;
                    if (dict != null)
                    {
                        if (!dict.ContainsKey(LanguageKey)) dict.Add(LanguageKey, LanguageNameStringId);
                        _dictRegistered = true;
                        FiveHeartsArabicPlugin.Log.LogInfo("Registered TextManager.kDICT_LANGUAGE_PAIR_TEXT[\"Arabic\"] = " + LanguageNameStringId);
                    }
                    else
                    {
                        FiveHeartsArabicPlugin.Log.LogWarning("TextManager.kDICT_LANGUAGE_PAIR_TEXT not found via reflection.");
                    }
                }
                catch (Exception e)
                {
                    FiveHeartsArabicPlugin.Log.LogWarning("kDICT registration failed: " + e.Message);
                }
            }

            if (!_listRegistered)
            {
                try
                {
                    LocalizationSettings settings = LocalizationSettings.Instance;
                    if (settings != null)
                    {
                        FieldInfo f = typeof(LocalizationSettings).GetField(
                            "m_List",
                            BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
                        var list = f != null ? f.GetValue(settings) as List<LocalizationData> : null;
                        if (list != null)
                        {
                            bool found = false;
                            for (int i = 0; i < list.Count; i++)
                            {
                                if (list[i] != null && list[i].m_Language == SystemLanguage.Arabic)
                                {
                                    found = true;
                                    break;
                                }
                            }
                            if (!found)
                            {
                                list.Add(new LocalizationData { m_Language = SystemLanguage.Arabic, m_IsDefault = false });
                                FiveHeartsArabicPlugin.Log.LogInfo("Added Arabic to LocalizationSettings.m_List (languages=" + list.Count + ").");
                            }
                            _listRegistered = true;
                        }
                    }
                }
                catch (Exception e)
                {
                    FiveHeartsArabicPlugin.Log.LogWarning("LocalizationSettings registration deferred: " + e.Message);
                }
            }
        }

        public static void RefreshLanguage()
        {
            try
            {
                EnsureRegistration();
                LocalizationSettings settings = LocalizationSettings.Instance;
                if (settings == null) return;
                string lang = settings.GetCurrentLanguage();
                bool ar = string.Equals(lang, LanguageKey, StringComparison.Ordinal);
                if (!_languageInitialized || ar != _isArabic)
                {
                    FiveHeartsArabicPlugin.Log.LogInfo(
                        "Active language: " + lang + (ar ? " [Arabic plugin active]" : " [Arabic plugin idle]"));
                }
                _isArabic = ar;
                _languageInitialized = true;
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogDebug("RefreshLanguage: " + e.Message);
            }
        }

        public static void ForceArabic()
        {
            EnsureRegistration();
            LocalizationSettings settings = LocalizationSettings.Instance;
            if (settings == null)
            {
                FiveHeartsArabicPlugin.Log.LogWarning("ForceArabic: LocalizationSettings is not ready yet.");
                return;
            }
            settings.SetLanguage(LanguageKey);
            RefreshLanguage();
            FiveHeartsArabicPlugin.Log.LogInfo("ForceArabic requested; current language is now " + settings.GetCurrentLanguage());
        }

        /// <summary>
        /// Prefix helper for TextManager.ParseJsonToDictionary. In Arabic mode the bundled
        /// "Scripts/STRING" table is replaced with the synthetic strings_ar.json
        /// ([{ "INDEX": n, "SCRIPT": { "ARABIC": "..." } }, ...]).
        /// </summary>
        public static void RewriteStringTableJson(ref string json, string language, bool isLocal)
        {
            if (!isLocal || string.IsNullOrEmpty(json)) return;
            if (!IsArabic) return;
            if (_stringsJson == null) return;
            // 5-arg overload: explicit language comes from CheckAndGetLanguage() == "ARABIC".
            if (language != null && !string.Equals(language, RuntimeLanguageKey, StringComparison.OrdinalIgnoreCase)) return;

            if (_originalStringsJson == null)
            {
                try
                {
                    TextAsset ta = Resources.Load<TextAsset>(StringsResourcePath);
                    if (ta != null) _originalStringsJson = ta.text;
                }
                catch (Exception e)
                {
                    FiveHeartsArabicPlugin.Log.LogDebug("original STRING load: " + e.Message);
                }
            }
            if (_originalStringsJson == null) return;

            if (string.Equals(json, _originalStringsJson, StringComparison.Ordinal) &&
                !string.Equals(json, _stringsJson, StringComparison.Ordinal))
            {
                json = _stringsJson;
                if (!_loggedStrings)
                {
                    _loggedStrings = true;
                    FiveHeartsArabicPlugin.Log.LogInfo("STRING table substitution active (" + _stringsJson.Length + " chars).");
                }
            }
        }

        /// <summary>
        /// Prefix helper for ResourceManager.LoadResourceJson. Returns the runtime JSON
        /// (SCRIPT.ENGLISH already holding the Arabic text) for our 511 localized script assets.
        /// </summary>
        public static bool TryGetRuntimeScriptJson(string path, out string json)
        {
            json = null;
            if (string.IsNullOrEmpty(path) || _scriptFiles == null) return false;
            // Hotspot-position tables share a name with the story script for OBJECT_100
            // (ObjectPos/OBJECT_100 is pure coordinates, Story/OBJECT_100 is the script).
            // Never intercept ObjectPos lookups so both keep their own data.
            if (path.IndexOf("ObjectPos/", StringComparison.OrdinalIgnoreCase) >= 0) return false;
            int slash = path.LastIndexOf('/');
            string name = slash >= 0 ? path.Substring(slash + 1) : path;
            if (!_scriptFiles.ContainsKey(name)) return false;
            if (_scriptCache.TryGetValue(name, out json)) return true;
            try
            {
                string text = File.ReadAllText(_scriptFiles[name], Encoding.UTF8);
                if (string.IsNullOrEmpty(text)) return false;
                _scriptCache[name] = text;
                json = text;
                if (_loggedScripts.Add(name) && _loggedScripts.Count <= 8)
                {
                    FiveHeartsArabicPlugin.Log.LogInfo("Runtime script JSON served: " + path);
                }
                return true;
            }
            catch (Exception e)
            {
                FiveHeartsArabicPlugin.Log.LogError("Failed to read " + _scriptFiles[name] + ": " + e.Message);
                return false;
            }
        }
    }
}
