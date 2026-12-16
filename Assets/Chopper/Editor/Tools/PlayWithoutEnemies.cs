using System;
using System.Linq;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using UnityEditor;

namespace Chopper.Editor.Tools
{
    /// <summary>
    /// Chopper → Play Without Enemies: the next play runs have no bots, turrets or trucks. Ticked while on; off again when
    /// the editor restarts. It puts the server switch in <see cref="ServerArgs.EditorVariable"/>.
    /// </summary>
    public static class PlayWithoutEnemies
    {
        private const string Path = "Chopper/Play Without Enemies";

        [MenuItem(Path, priority = 2)]
        private static void Toggle()
        {
            var others = Args().Where(a => a != NoEnemiesSystem.Switch);
            var args = IsOn() ? others : others.Append(NoEnemiesSystem.Switch);
            Environment.SetEnvironmentVariable(ServerArgs.EditorVariable, string.Join(" ", args));
        }

        [MenuItem(Path, true)]
        private static bool Validate()
        {
            Menu.SetChecked(Path, IsOn());
            return !EditorApplication.isPlayingOrWillChangePlaymode;
        }

        private static bool IsOn() => Args().Contains(NoEnemiesSystem.Switch);

        private static string[] Args() =>
            (Environment.GetEnvironmentVariable(ServerArgs.EditorVariable) ?? "").Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
    }
}
