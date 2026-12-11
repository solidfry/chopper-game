using System.Collections.Generic;
using Chopper.Presentation.Hud;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// Draws the kill feed (<see cref="MatchHudModel.KillFeed"/>) as rows in the <c>kill-feed</c> element: killer, a
    /// picture of how (<see cref="KillIcon"/>) with the weapon's name or the way down, victim. A fixed pool of rows (no allocation per kill). A new row slides in, a row
    /// near the end of its time fades out. Look and colours are in <c>ChopperHud.uss</c> (<c>.hud-feed</c>).
    /// </summary>
    public sealed class KillFeedView
    {
        private const string RowClass = "hud-feed__row";
        private const string RowHiddenClass = "hud-feed__row--hidden";
        private const string RowNewClass = "hud-feed__row--new";
        private const string RowLeavingClass = "hud-feed__row--leaving";
        private const string RowScoredClass = "hud-feed__row--you-scored";
        private const string RowDownClass = "hud-feed__row--you-down";
        private const string NameClass = "hud-feed__name";
        private const string HowClass = "hud-feed__how";
        private const string IconClass = "hud-feed__icon";
        private const string HowTextClass = "hud-feed__how-text";
        private const string HowCrashClass = "hud-feed__how--crash";
        private const string HiddenClass = "hud-feed__part--hidden";
        private static readonly string[] SideClasses =
        {
            "hud-feed__name--other", "hud-feed__name--you", "hud-feed__name--ally", "hud-feed__name--enemy",
        };

        /// <summary>A row starts to fade this long before the model drops it (the USS fade is a little shorter).</summary>
        private const float LeavingSeconds = 0.7f;

        private readonly MatchHudModel _model;
        private readonly List<Row> _rows = new();
        /// <summary>Rows with a higher id than this are new and slide in; older rows only move up.</summary>
        private int _newestShown;

        private sealed class Row
        {
            public VisualElement Root;
            public Label Killer;
            public VisualElement How;
            public KillIcon Icon;
            public Label HowText;
            public Label Victim;
        }

        public KillFeedView(VisualElement container, MatchHudModel model)
        {
            _model = model;
            container.Clear();
            for (var i = 0; i < MatchHudModel.MaxKillFeedEntries; i++)
            {
                var row = new Row { Root = new VisualElement { pickingMode = PickingMode.Ignore } };
                row.Root.AddToClassList(RowClass);
                row.Root.AddToClassList(RowHiddenClass);
                row.Killer = Part(row.Root, NameClass);
                row.How = new VisualElement { pickingMode = PickingMode.Ignore };
                row.How.AddToClassList(HowClass);
                row.Root.Add(row.How);
                row.Icon = new KillIcon();
                row.Icon.AddToClassList(IconClass);
                row.How.Add(row.Icon);
                row.HowText = Part(row.How, HowTextClass);
                row.Victim = Part(row.Root, NameClass);
                container.Add(row.Root);
                _rows.Add(row);
            }
            // Rows already in the model (a rebuilt tree) show at once, without the slide.
            var feed = model.KillFeed;
            if (feed.Count > 0) _newestShown = feed[feed.Count - 1].Id;
            Refresh();
        }

        private static Label Part(VisualElement row, string ussClass)
        {
            var label = new Label { pickingMode = PickingMode.Ignore };
            label.AddToClassList(ussClass);
            row.Add(label);
            return label;
        }

        /// <summary>Call when <see cref="MatchHudModel.KillFeedVersion"/> changes: fills the rows from the model.</summary>
        public void Refresh()
        {
            var feed = _model.KillFeed;
            var newest = _newestShown;
            for (var i = 0; i < _rows.Count; i++)
            {
                var row = _rows[i];
                var shown = i < feed.Count;
                row.Root.EnableInClassList(RowHiddenClass, !shown);
                if (!shown) continue;

                var entry = feed[i];
                row.Killer.text = entry.Killer;
                row.Killer.EnableInClassList(HiddenClass, !entry.HasKiller);
                SetSide(row.Killer, entry.KillerSide);
                row.Icon.Icon = entry.Icon;
                row.HowText.text = entry.How;
                row.HowText.EnableInClassList(HiddenClass, entry.How.Length == 0);
                row.How.EnableInClassList(HowCrashClass, entry.Icon is KillFeedIcon.Crash or KillFeedIcon.Bounds);
                row.Victim.text = entry.Victim;
                SetSide(row.Victim, entry.VictimSide);
                row.Root.EnableInClassList(RowScoredClass, entry.HasKiller && entry.KillerSide == KillFeedSide.You);
                row.Root.EnableInClassList(RowDownClass, entry.VictimSide == KillFeedSide.You);
                row.Root.EnableInClassList(RowLeavingClass, entry.Remaining < LeavingSeconds);

                if (entry.Id > _newestShown)
                {
                    // Start off to the right and clear; dropping the class next frame lets the USS transition slide it in.
                    row.Root.AddToClassList(RowNewClass);
                    row.Root.schedule.Execute(() => row.Root.RemoveFromClassList(RowNewClass)).ExecuteLater(16);
                    if (entry.Id > newest) newest = entry.Id;
                }
                else
                {
                    row.Root.RemoveFromClassList(RowNewClass);
                }
            }
            _newestShown = newest;
        }

        /// <summary>Each frame: rows near the end of their time fade out.</summary>
        public void Tick()
        {
            var feed = _model.KillFeed;
            for (var i = 0; i < feed.Count && i < _rows.Count; i++)
                _rows[i].Root.EnableInClassList(RowLeavingClass, feed[i].Remaining < LeavingSeconds);
        }

        private static void SetSide(VisualElement name, KillFeedSide side)
        {
            for (var i = 0; i < SideClasses.Length; i++) name.EnableInClassList(SideClasses[i], i == (int)side);
        }
    }
}
