using System;

namespace Chopper.Presentation.Hud
{
    /// <summary>What a spectator watches now (<see cref="Camera.ObserverCameraSystem"/> sets it, the HUD shows it).</summary>
    public sealed class SpectatorHudModel
    {
        /// <summary>Raised when anything shown changes.</summary>
        public event Action Changed;

        /// <summary>This client watches and has something in view.</summary>
        public bool Active { get; private set; }
        public string Name { get; private set; } = "";
        /// <summary>0 = no team.</summary>
        public byte Team { get; private set; }
        public string TeamText { get; private set; } = "";
        /// <summary>Whole points, as the pilot's own HUD shows them.</summary>
        public int Health { get; private set; }
        public float HealthShare { get; private set; }
        public bool CarriesNuke { get; private set; }
        /// <summary>The camera goes to the action by itself.</summary>
        public bool Auto { get; private set; }

        public void Show(string name, byte team, float health, float maxHealth, bool carriesNuke, bool auto)
        {
            name ??= "";
            var points = (int)MathF.Ceiling(MathF.Max(0f, health));
            var share = maxHealth > 0f ? Math.Clamp(points / maxHealth, 0f, 1f) : 0f;
            if (Active && Name == name && Team == team && Health == points && HealthShare == share && CarriesNuke == carriesNuke && Auto == auto) return;
            Active = true;
            Name = name;
            if (Team != team || TeamText.Length == 0) TeamText = team == 0 ? "" : MatchHudModel.TeamName(team);
            Team = team;
            Health = points;
            HealthShare = share;
            CarriesNuke = carriesNuke;
            Auto = auto;
            Changed?.Invoke();
        }

        public void Clear()
        {
            if (!Active) return;
            Active = false;
            Changed?.Invoke();
        }
    }
}
