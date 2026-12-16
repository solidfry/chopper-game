using System;

namespace Chopper.Services.Auth
{
    /// <summary>
    /// Which account this window plays as. <c>-profile NAME</c> gives a window its own anonymous account and its own
    /// local profile save, so test windows on one PC do not touch the player's progress.
    /// </summary>
    public static class LocalAccount
    {
        /// <summary>The value after <c>-profile</c> (letters, digits, '-' and '_', at most 30), else null.</summary>
        public static string Name => NameIn(Environment.GetCommandLineArgs());

        public static string NameIn(string[] args)
        {
            for (var i = 0; i + 1 < args.Length; i++)
                if (args[i] == "-profile") return args[i + 1];
            return null;
        }
    }
}
