using System;
using System.Collections.Generic;
using Chopper.Presentation.Menu;
using UnityEngine.UIElements;

namespace Chopper.UI.Home
{
    /// <summary>The LIVE NOW panel (<see cref="LiveMatchesModel"/>): one row per match, with WATCH. Hidden with no live match.</summary>
    public sealed class LivePanel : IDisposable
    {
        private const string HiddenClass = "home-live--hidden";

        private readonly VisualElement _root;
        private readonly LiveMatchesModel _model;
        private readonly List<(VisualElement Row, Label Title, Label Players, Label Detail, Button Watch)> _rows = new();

        public LivePanel(VisualElement root, LiveMatchesModel model)
        {
            _root = root;
            _model = model;
            var list = root.Q("live-list");
            for (var i = 0; i < LiveMatchesModel.MaxShown; i++)
            {
                var index = i;
                var row = new VisualElement();
                row.AddToClassList("home-live__row");
                var text = new VisualElement { pickingMode = PickingMode.Ignore };
                text.AddToClassList("home-live__text");
                var title = AddLabel(text, "home-live__title", "chopper-title");
                var detail = AddLabel(text, "home-live__detail", "chopper-body");
                var players = AddLabel(text, "home-live__players", "chopper-body");
                var watch = new Button(() => _model.Watch(index)) { text = "WATCH" };
                watch.AddToClassList("home-live__watch");
                watch.AddToClassList("chopper-title");
                row.Add(text);
                row.Add(watch);
                list.Add(row);
                _rows.Add((row, title, players, detail, watch));
            }
            _model.Changed += Refresh;
            Refresh();
        }

        public void Dispose() => _model.Changed -= Refresh;

        private static Label AddLabel(VisualElement parent, string style, string font)
        {
            var label = new Label { pickingMode = PickingMode.Ignore };
            label.AddToClassList(style);
            label.AddToClassList(font);
            parent.Add(label);
            return label;
        }

        private void Refresh()
        {
            _root.EnableInClassList(HiddenClass, _model.Matches.Count == 0);
            for (var i = 0; i < _rows.Count; i++)
            {
                var (row, title, players, detail, watch) = _rows[i];
                var shown = i < _model.Matches.Count;
                row.style.display = shown ? DisplayStyle.Flex : DisplayStyle.None;
                if (!shown) continue;
                var match = _model.Matches[i];
                title.text = _model.TitleOf(match);
                detail.text = LiveMatchesModel.DetailOf(match);
                players.text = LiveMatchesModel.PlayersOf(match);
                watch.SetEnabled(!_model.Joining);
            }
        }
    }
}
