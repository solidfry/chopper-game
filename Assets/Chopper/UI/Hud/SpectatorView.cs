using Chopper.Presentation.Hud;
using Chopper.UI.Cockpit;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// The spectator bar (<see cref="SpectatorHudModel"/>): who is in view, their team and health, and the keys. While it
    /// shows, the parts of the match layer that are about you (kills and deaths) hide: class <c>hud--spectating</c> on the
    /// HUD's root.
    /// </summary>
    public sealed class SpectatorView
    {
        private const string SpectatingClass = "hud--spectating";
        private const string TeamClassPrefix = "hud-spectator--team";
        private const string NukeHiddenClass = "hud-spectator__nuke--hidden";
        private const int TeamColours = 2;

        private readonly SpectatorHudModel _model;
        private readonly VisualElement _root;
        private readonly VisualElement _bar;
        private readonly Label _team, _name, _health, _auto;
        private readonly VisualElement _nuke;
        private readonly SegmentBar _healthBar;

        public SpectatorView(VisualElement root, SpectatorHudModel model)
        {
            _root = root;
            _model = model;
            _bar = root.Q("spectator");
            _team = root.Q<Label>("spectator-team");
            _name = root.Q<Label>("spectator-name");
            _health = root.Q<Label>("spectator-health");
            _auto = root.Q<Label>("spectator-auto");
            _nuke = root.Q("spectator-nuke");
            _healthBar = root.Q<SegmentBar>("spectator-health-bar");
            _model.Changed += Refresh;
            Refresh();
        }

        public void Dispose() => _model.Changed -= Refresh;

        private void Refresh()
        {
            _root.EnableInClassList(SpectatingClass, _model.Active);
            if (_bar == null || !_model.Active) return;
            _name.text = _model.Name;
            _team.text = _model.TeamText;
            for (var i = 1; i <= TeamColours; i++) _bar.EnableInClassList(TeamClassPrefix + i, _model.Team == i);
            _health.text = _model.Health.ToString();
            _healthBar.value = _model.HealthShare;
            _nuke.EnableInClassList(NukeHiddenClass, !_model.CarriesNuke);
            _auto.text = _model.Auto ? "AUTO CAMERA: ON" : "AUTO CAMERA: OFF";
        }
    }
}
