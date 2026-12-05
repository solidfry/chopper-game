using System;
using System.Collections.Generic;
using Chopper.Presentation.Menu;
using UnityEngine.UIElements;

namespace Chopper.UI.Home
{
    /// <summary>
    /// The CUSTOM GAMES page (lobby step 6): the server browser on the left (open games, REFRESH, JOIN) and the HOST form
    /// on the right (name, map, mode). Drawn from <see cref="CustomGamesModel"/>; the model does the work.
    /// </summary>
    internal sealed class CustomGamesPage : IDisposable
    {
        private readonly CustomGamesModel _model;
        private readonly Label _status;
        private readonly ScrollView _list;
        private readonly Button _refresh;
        private readonly Button _join;
        private readonly TextField _name;
        private readonly DropdownField _map;
        private readonly DropdownField _mode;
        private readonly Button _host;
        private readonly List<Button> _rows = new();
        private int _selected = -1;

        public CustomGamesPage(VisualElement root, CustomGamesModel model)
        {
            _model = model;
            Back = root.Q<Button>("custom-back");
            _status = root.Q<Label>("custom-status");
            _list = root.Q<ScrollView>("custom-list");
            _refresh = root.Q<Button>("custom-refresh");
            _join = root.Q<Button>("custom-join");
            _name = root.Q<TextField>("custom-name");
            _map = root.Q<DropdownField>("custom-map");
            _mode = root.Q<DropdownField>("custom-mode");
            _host = root.Q<Button>("custom-host");
            if (_name != null) _name.maxLength = CustomGamesModel.MaxNameLength;
            if (_map != null) Fill(_map, model.Maps);
            if (_mode != null) Fill(_mode, model.Modes);
            if (_refresh != null) _refresh.clicked += model.Refresh;
            if (_join != null) _join.clicked += OnJoin;
            if (_host != null) _host.clicked += OnHost;
            model.Changed += Draw;
        }

        public Button Back { get; }

        public void Dispose()
        {
            _model.Changed -= Draw;
            if (_refresh != null) _refresh.clicked -= _model.Refresh;
            if (_join != null) _join.clicked -= OnJoin;
            if (_host != null) _host.clicked -= OnHost;
        }

        /// <summary>The page opened: list the games and focus the list.</summary>
        public void Show()
        {
            _selected = -1;
            _model.Refresh();
            Draw();
            Focus();
        }

        public void Hide() => _model.Cancel();

        public void Focus()
        {
            if (_rows.Count > 0) _rows[0].Focus();
            else _refresh?.Focus();
        }

        private void Draw()
        {
            var ready = _model.Available && !_model.Busy;
            if (_status != null)
                _status.text = !_model.Available ? "OFFLINE: SIGN IN TO UNITY SERVICES" : _model.Status;
            _refresh?.SetEnabled(ready);
            _host?.SetEnabled(ready && _model.Maps.Count > 0);
            if (_list == null) return;

            _list.Clear();
            _rows.Clear();
            var games = _model.Games;
            if (_selected >= games.Count) _selected = -1;
            for (var i = 0; i < games.Count; i++)
            {
                var game = games[i];
                var index = i;
                var row = new Button(() => Select(index)) { focusable = true };
                row.AddToClassList("custom-row");
                row.EnableInClassList("custom-row--selected", i == _selected);
                row.EnableInClassList("custom-row--full", game.Players >= game.MaxPlayers);
                row.Add(Cell(game.Name.ToUpperInvariant(), "custom-row__name chopper-title"));
                row.Add(Cell(_model.MapLabel(game.Map).ToUpperInvariant(), "custom-row__map"));
                row.Add(Cell(_model.ModeLabel(game.Mode).ToUpperInvariant(), "custom-row__mode"));
                row.Add(Cell($"{game.Players}/{game.MaxPlayers}", "custom-row__count chopper-title"));
                row.RegisterCallback<NavigationSubmitEvent>(_ => OnJoin());
                _list.Add(row);
                _rows.Add(row);
            }
            _join?.SetEnabled(ready && _selected >= 0 && games[_selected].Players < games[_selected].MaxPlayers);
        }

        private void Select(int index)
        {
            // A second click on the chosen game joins it.
            if (index == _selected)
            {
                OnJoin();
                return;
            }
            _selected = index;
            Draw();
            if (index < _rows.Count) _rows[index].Focus();
        }

        private void OnJoin()
        {
            if (_selected >= 0) _model.Join(_selected);
        }

        private void OnHost()
        {
            var map = _map != null && _map.index >= 0 && _map.index < _model.Maps.Count ? _model.Maps[_map.index].Id : "";
            var mode = _mode != null && _mode.index >= 0 && _mode.index < _model.Modes.Count ? _model.Modes[_mode.index].Id : "ffa";
            _model.Host(_name?.value, map, mode);
        }

        private static Label Cell(string text, string classes)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            foreach (var name in classes.Split(' ')) label.AddToClassList(name);
            return label;
        }

        private static void Fill(DropdownField field, IReadOnlyList<CustomGameChoice> choices)
        {
            var labels = new List<string>(choices.Count);
            foreach (var choice in choices) labels.Add(choice.Label.ToUpperInvariant());
            field.choices = labels;
            field.index = labels.Count > 0 ? 0 : -1;
        }
    }
}
