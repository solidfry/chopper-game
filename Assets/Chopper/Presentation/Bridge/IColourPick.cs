using System;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// A colour the player picks in the options menu: a fixed choice, or CUSTOM (a cell of the <see cref="TerminalPalette"/>
    /// grid, set with hue and strength). The menu's picker (<c>TerminalColourPicker</c>) edits any of them: the terminal
    /// colour (<see cref="TerminalColourOption"/>) and each HUD group's colour (<c>HudGroupColour</c>).
    /// </summary>
    public interface IColourPick
    {
        bool IsCustom { get; }

        /// <summary>0 to <see cref="TerminalPalette.HueSteps"/> - 1.</summary>
        int CustomHue { get; set; }

        /// <summary>0 (grey) to <see cref="TerminalPalette.StrengthSteps"/> (full colour).</summary>
        int CustomStrength { get; set; }

        /// <summary>The custom colour as a choice (also when it is not the current one).</summary>
        TerminalColour Custom { get; }

        /// <summary>After the choice or the custom colour changes.</summary>
        event Action Changed;
    }
}
