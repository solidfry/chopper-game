using UnityEditor;
using UnityEditor.Build.Reporting;

namespace Chopper.Editor.Setup
{
    /// <summary>What the client and the server build share: the step before it, and when it counts as good.</summary>
    internal static class BuildChecks
    {
        /// <summary>
        /// Call first. Netcode deletes its temporary folder (<c>Assets/netcode-build-assets-temp</c>) on disk after a build
        /// and does not tell the asset database. With the editor in the background the next build still "finds" the folder,
        /// cannot write <c>script-order.asset</c> in it, and makes a player that logs an AssertionException at start
        /// (14 Dec 2026). A refresh drops the folder that is gone.
        /// </summary>
        public static void Prepare() => AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);

        /// <summary>Unity can report "Succeeded" with errors (a build step that threw): such a player is not good.</summary>
        public static bool Good(BuildSummary summary) => summary.result == BuildResult.Succeeded && summary.totalErrors == 0;

        /// <summary>The result word for the log and the result file.</summary>
        public static string Word(BuildSummary summary) =>
            summary.result == BuildResult.Succeeded && summary.totalErrors > 0 ? "Failed (built with errors, do not ship)" : summary.result.ToString();
    }
}
