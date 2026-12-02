using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using Chopper.UI.Hangar;
using Chopper.UI.Hud;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Options
{
    /// <summary>
    /// The HUD tab's preview (owner, 2 Dec 2026: "a hud in the hud settings so the changes can be seen live"): the real
    /// HUD layout (<c>GameConfig.HudLayout</c>) at full panel size, scaled down into <c>hud-preview</c>, with no fill so
    /// it draws straight onto the menu. As in flight: the chopper layer and pilot show, the reticle sits in the middle,
    /// and a few sample world markers (an enemy under lock, a ground target, an ally) come from the real
    /// <see cref="WorldMarkerView"/>. Each group takes the player's opacity and colour (<see cref="HudGroups"/>, as the
    /// HUD). The pilot box (a live 3D render in a match) shows a drawn <see cref="PilotPortrait"/>. Values are the
    /// layout's placeholders; nothing in it can be clicked or focused. Make one each time the tree is built.
    /// </summary>
    public sealed class HudPreview
    {
        /// <summary>The panel reference resolution (ChopperPanelSettings): the HUD is laid out at this size.</summary>
        private const float Width = 1920f;
        private const float Height = 1080f;

        /// <summary>The sample lock target, in viewport space (0,0 bottom left).</summary>
        private static readonly Vector2 LockTarget = new(0.62f, 0.6f);

        private readonly VisualElement _box;
        private readonly VisualElement _frame;
        private readonly PresentationContext _context;
        private readonly PilotPortrait _portrait;
        private readonly WorldMarkerModel _samples;
        private readonly WorldMarkerView _markers;
        private readonly List<(HudGroup Group, VisualElement Element)> _groups = new();

        public HudPreview(VisualElement box, PresentationContext context)
        {
            _box = box;
            _context = context;
            var layout = context?.Config != null ? context.Config.HudLayout : null;
            if (_box == null || layout == null) return;

            _frame = new VisualElement { name = "hud-preview-frame", pickingMode = PickingMode.Ignore };
            _frame.style.position = Position.Absolute;
            _frame.style.left = 0;
            _frame.style.top = 0;
            _frame.style.width = Width;
            _frame.style.height = Height;
            _frame.style.transformOrigin = new TransformOrigin(0, 0);
            var tree = layout.Instantiate();
            tree.style.position = Position.Absolute;
            tree.style.left = 0;
            tree.style.top = 0;
            tree.style.right = 0;
            tree.style.bottom = 0;
            _frame.Add(tree);

            // As in flight: the chopper layer and the pilot portrait show (they wait for a chopper in the HUD).
            var hud = tree.Q("hud");
            var chopper = hud?.Q("chopper");
            chopper?.RemoveFromClassList("hud--hidden");
            chopper?.Q("pilot")?.RemoveFromClassList("hud-pilot--hidden");
            HudGroups.Collect(hud, _groups);

            // Reticle in the middle; lock brackets on the sample enemy.
            Place(chopper?.Q("aim"), new Vector2(0.5f, 0.5f));
            var lockBox = chopper?.Q("lock");
            if (lockBox != null)
            {
                lockBox.RemoveFromClassList("hud-lock--hidden");
                Place(lockBox, LockTarget);
                lockBox.style.width = 64;
                lockBox.style.height = 64;
            }

            // Sample world markers, drawn by the real marker view.
            var markerLayer = chopper?.Q("markers");
            var lead = chopper?.Q("lead");
            if (markerLayer != null && lead != null)
            {
                _samples = new WorldMarkerModel();
                _markers = new WorldMarkerView(_samples, _context.HudLook, markerLayer, lead, chopper.Q("gun-lead"));
            }

            var picture = chopper?.Q("pilot-picture");
            if (picture != null)
            {
                _portrait = new PilotPortrait { pickingMode = PickingMode.Ignore };
                _portrait.style.position = Position.Absolute;
                _portrait.style.left = 0;
                _portrait.style.top = 0;
                _portrait.style.right = 0;
                _portrait.style.bottom = 0;
                picture.Add(_portrait);
            }
            var callSign = chopper?.Q<Label>("local-pilot");
            if (callSign != null) callSign.text = "PILOT";

            tree.Query<VisualElement>().ForEach(element =>
            {
                element.pickingMode = PickingMode.Ignore;
                element.focusable = false;
            });

            _box.Add(_frame);
            // After the frame joins the panel: the marker view draws only on a panel.
            if (_samples != null)
            {
                _samples.Begin();
                _samples.Add(Sample(WorldMarkerKind.Enemy, LockTarget, 340, 0.7f, true));
                _samples.Add(Sample(WorldMarkerKind.Ground, new Vector2(0.3f, 0.44f), 820, 1f, false));
                _samples.Add(Sample(WorldMarkerKind.Ally, new Vector2(0.4f, 0.66f), 210, 0.45f, false));
                _samples.End();
            }
            _box.RegisterCallback<GeometryChangedEvent>(OnResize);
            _context.HudOpacity.Changed += ApplyOpacity;
            _context.HudColours.Changed += ApplyColours;
            _context.TerminalColour.Changed += ApplyColours;
            ApplyOpacity();
            ApplyColours();
        }

        public void Dispose()
        {
            if (_frame == null) return;
            _context.HudOpacity.Changed -= ApplyOpacity;
            _context.HudColours.Changed -= ApplyColours;
            _context.TerminalColour.Changed -= ApplyColours;
            _markers?.Dispose();
            _box.UnregisterCallback<GeometryChangedEvent>(OnResize);
            _frame.RemoveFromHierarchy();
        }

        private void ApplyOpacity() => HudGroups.Apply(_groups, _context.HudOpacity);

        /// <summary>Group colours, and the drawn pilot in the pilot group's accent.</summary>
        private void ApplyColours()
        {
            HudGroups.ApplyColours(_groups, _context.HudColours);
            if (_portrait == null) return;
            var pilot = _context.HudColours.Get(HudGroup.Pilot);
            var pick = pilot.Index == 0 ? _context.TerminalColour.Current.Pick
                : pilot.IsCustom ? pilot.Custom.Pick
                : TerminalColourOption.Presets[pilot.Index - 1].Pick;
            _portrait.Set(1, TerminalPalette.Derive(pick).Mid);
        }

        private static WorldMarker Sample(WorldMarkerKind kind, Vector2 viewport, int distance, float health, bool locked) => new()
        {
            Kind = kind,
            Viewport = viewport,
            OnScreen = true,
            Distance = distance,
            HealthFraction = health,
            IsLockTarget = locked,
            InRange = true,
        };

        private static void Place(VisualElement element, Vector2 viewport)
        {
            if (element == null) return;
            element.style.left = Length.Percent(viewport.x * 100f);
            element.style.top = Length.Percent((1f - viewport.y) * 100f);
        }

        private void OnResize(GeometryChangedEvent evt)
        {
            var scale = Mathf.Max(0.01f, _box.contentRect.width / Width);
            _frame.style.scale = new Scale(new Vector3(scale, scale, 1f));
            // 16:9 box: the height follows the width (a second resize sees the same width, so it settles).
            var height = Mathf.Round(_box.resolvedStyle.width * Height / Width);
            if (!Mathf.Approximately(_box.resolvedStyle.height, height)) _box.style.height = height;
        }
    }
}
