using UnityEngine;
using UnityEngine.InputSystem;

namespace Chopper.Simulation.Input
{
    /// <summary>
    /// The player's own keys, saved in PlayerPrefs as binding overrides on <see cref="PlayerControls"/>. Each owner of a
    /// PlayerControls loads them when it makes one (flight input, and the presentation context for menus and prompts).
    /// </summary>
    public static class ControlOverrides
    {
        private const string Key = "Chopper.Input.Bindings";

        public static void Load(PlayerControls controls)
        {
            var json = PlayerPrefs.GetString(Key, "");
            controls.RemoveAllBindingOverrides();
            if (string.IsNullOrEmpty(json)) return;
            try
            {
                controls.LoadBindingOverridesFromJson(json);
            }
            catch (System.Exception e)
            {
                // A damaged save must not stop the game: fly with the default keys.
                Debug.LogWarning($"Saved keys could not be read; using the default keys. {e.Message}");
                controls.RemoveAllBindingOverrides();
            }
        }

        public static void Save(PlayerControls controls) =>
            PlayerPrefs.SetString(Key, controls.SaveBindingOverridesAsJson());
    }
}
