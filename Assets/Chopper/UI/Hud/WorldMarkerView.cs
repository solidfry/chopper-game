using System;
using Chopper.Presentation.Hud;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// Draws the <see cref="WorldMarkerModel"/>: a fixed pool of marker elements (made once, never per frame) and the
    /// rocket and gun lead indicators. Layout and colours are in <c>ChopperHud.uss</c> (<c>hud-marker*</c>, <c>hud-lead*</c>,
    /// <c>hud-gun-lead*</c>).
    /// Made and disposed by <see cref="ChopperHudView"/>.
    /// </summary>
    public sealed class WorldMarkerView : IDisposable
    {
        private const string MarkerClass = "hud-marker";
        private const string HiddenClass = "hud-marker--hidden";
        private const string GroundClass = "hud-marker--ground";
        private const string AllyClass = "hud-marker--ally";
        private const string NukeClass = "hud-marker--nuke";
        private const string HomeBaseClass = "hud-marker--home-base";
        private const string EnemyBaseClass = "hud-marker--enemy-base";
        private const string OffScreenClass = "hud-marker--offscreen";
        private const string LockedClass = "hud-marker--locked";
        private const string PingedClass = "hud-marker--pinged";
        private const string NoHealthClass = "hud-marker--no-health";
        private const string LeadHiddenClass = "hud-lead--hidden";
        private const string LeadFreeClass = "hud-lead--free";
        private const string GunLeadHiddenClass = "hud-gun-lead--hidden";

        private readonly WorldMarkerModel _model;
        private readonly HudLook _look;
        private readonly VisualElement _layer;
        private readonly VisualElement _lead;
        private readonly VisualElement _gunLead;
        private readonly Slot[] _slots = new Slot[WorldMarkerModel.Capacity];

        private sealed class Slot
        {
            public VisualElement Root;
            public VisualElement Arrow;
            public Label Distance;
            public VisualElement HealthFill;
            public int ShownDistance = -1;
        }

        /// <param name="gunLead">The gun lead ring; null = not in this layout (no gun lead drawn).</param>
        public WorldMarkerView(WorldMarkerModel model, HudLook look, VisualElement layer, VisualElement lead, VisualElement gunLead = null)
        {
            _model = model;
            _look = look;
            _layer = layer;
            _lead = lead;
            _gunLead = gunLead;
            for (var i = 0; i < _slots.Length; i++)
                _slots[i] = CreateSlot(layer);

            _model.Changed += Refresh;
            Refresh();
        }

        public void Dispose() => _model.Changed -= Refresh;

        private static Slot CreateSlot(VisualElement layer)
        {
            var slot = new Slot { Root = Element(MarkerClass, HiddenClass) };
            slot.Root.Add(Element("hud-marker__icon"));
            slot.Arrow = Element("hud-marker__arrow");
            slot.Root.Add(slot.Arrow);
            slot.Distance = new Label { pickingMode = PickingMode.Ignore };
            slot.Distance.AddToClassList("hud-marker__distance");
            slot.Root.Add(slot.Distance);
            var health = Element("hud-marker__health");
            slot.HealthFill = Element("hud-marker__health-fill");
            health.Add(slot.HealthFill);
            slot.Root.Add(health);
            layer.Add(slot.Root);
            return slot;
        }

        private static VisualElement Element(params string[] classes)
        {
            var element = new VisualElement { pickingMode = PickingMode.Ignore };
            foreach (var name in classes) element.AddToClassList(name);
            return element;
        }

        private void Refresh()
        {
            // The panel dropped this tree (rebuild before the view's reload callback): its elements can no longer be styled.
            if (_layer.panel == null) return;
            var markers = _model.Markers;
            var next = 0;
            for (var i = 0; i < _slots.Length; i++)
            {
                // Skip markers kept for the radar only (enemies out of the view cone or behind walls).
                while (next < markers.Length && markers[next].HudHidden) next++;
                var slot = _slots[i];
                var visible = next < markers.Length;
                slot.Root.EnableInClassList(HiddenClass, !visible);
                if (visible) Show(slot, markers[next++]);
            }

            if (_gunLead != null)
            {
                _gunLead.EnableInClassList(GunLeadHiddenClass, !_model.GunLeadVisible);
                if (_model.GunLeadVisible) Place(_gunLead, _model.GunLeadViewport);
            }

            _lead.EnableInClassList(LeadHiddenClass, !_model.LeadVisible);
            if (!_model.LeadVisible) return;
            _lead.EnableInClassList(LeadFreeClass, !_model.LeadOnTarget);
            Place(_lead, _model.LeadViewport);
        }

        private void Place(VisualElement element, UnityEngine.Vector2 viewport)
        {
            var point = _look.ToHud(viewport);
            element.style.left = Length.Percent(point.x * 100f);
            element.style.top = Length.Percent((1f - point.y) * 100f);
        }

        /// <summary>Viewport y goes up, panel top goes down.</summary>
        private void Show(Slot slot, in WorldMarker marker)
        {
            var root = slot.Root;
            var point = _look.ToHud(marker.Viewport);
            root.style.left = Length.Percent(point.x * 100f);
            root.style.top = Length.Percent((1f - point.y) * 100f);
            root.EnableInClassList(GroundClass, marker.Kind == WorldMarkerKind.Ground);
            root.EnableInClassList(AllyClass, marker.Kind == WorldMarkerKind.Ally);
            root.EnableInClassList(NukeClass, marker.Kind == WorldMarkerKind.Nuke);
            root.EnableInClassList(HomeBaseClass, marker.Kind == WorldMarkerKind.HomeBase);
            root.EnableInClassList(EnemyBaseClass, marker.Kind == WorldMarkerKind.EnemyBase);
            root.EnableInClassList(OffScreenClass, !marker.OnScreen);
            root.EnableInClassList(LockedClass, marker.IsLockTarget);
            root.EnableInClassList(PingedClass, marker.Pinged);
            root.EnableInClassList(NoHealthClass, marker.HealthFraction < 0f);

            if (!marker.OnScreen) slot.Arrow.style.rotate = new Rotate(Angle.Degrees(marker.EdgeAngleDegrees));
            if (marker.HealthFraction >= 0f) slot.HealthFill.style.width = Length.Percent(marker.HealthFraction * 100f);

            // Text only when it changes: no string per marker per frame. The nuke says what it is, and when you can hook it.
            var key = marker.Kind != WorldMarkerKind.Nuke ? marker.Distance : marker.InRange ? -2 : -3 - marker.Distance;
            if (slot.ShownDistance == key) return;
            slot.ShownDistance = key;
            slot.Distance.text = marker.Kind != WorldMarkerKind.Nuke ? TabularText.Wrap(marker.Distance.ToString())
                : marker.InRange ? "IN RANGE · HOLD"
                : "NUKE " + TabularText.Wrap(marker.Distance.ToString());
        }
    }
}
