using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// Grab-to-scroll for a <see cref="ScrollView"/> with the mouse (owner, 9 Dec: "grab the content to scroll"): press
    /// on the content, drag past a few pixels, and the list follows the pointer, then glides to a stop on release. A
    /// short press still clicks the button under it; a drag cancels that click. Scroll bars, sliders and text fields keep
    /// their own drag. Touch already scrolls this way in UI Toolkit, so only mouse and pen are handled.
    /// </summary>
    public sealed class DragScroll : PointerManipulator
    {
        /// <summary>Pixels the pointer moves before a press becomes a drag (below it, a click).</summary>
        public const float Threshold = 6f;
        /// <summary>How fast the glide after release slows, per second.</summary>
        public const float Friction = 7f;
        /// <summary>Glide stops under this speed, pixels per second.</summary>
        public const float StopSpeed = 30f;

        private readonly ScrollView _view;
        private int _pointer = -1;
        private bool _dragging;
        private Vector2 _start;
        private Vector2 _startOffset;
        private Vector2 _last;
        private float _lastTime;
        private Vector2 _velocity;
        private IVisualElementScheduledItem _glide;
        private float _glideTime;

        public DragScroll(ScrollView view)
        {
            _view = view;
            activators.Add(new ManipulatorActivationFilter { button = MouseButton.LeftMouse });
        }

        protected override void RegisterCallbacksOnTarget()
        {
            target.RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            target.RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            target.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            target.RegisterCallback<PointerCaptureOutEvent>(OnCaptureOut);
        }

        protected override void UnregisterCallbacksFromTarget()
        {
            target.UnregisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            target.UnregisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            target.UnregisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            target.UnregisterCallback<PointerCaptureOutEvent>(OnCaptureOut);
            _glide?.Pause();
        }

        private void OnDown(PointerDownEvent evt)
        {
            if (evt.pointerType == UnityEngine.UIElements.PointerType.touch || !CanStartManipulation(evt) || OwnDrag(evt.target as VisualElement)) return;
            _glide?.Pause();
            _pointer = evt.pointerId;
            _dragging = false;
            _start = _last = evt.position;
            _startOffset = _view.scrollOffset;
            _lastTime = Time.unscaledTime;
            _velocity = Vector2.zero;
        }

        private void OnMove(PointerMoveEvent evt)
        {
            if (evt.pointerId != _pointer) return;
            Vector2 position = evt.position;
            var delta = position - _start;
            if (!_dragging)
            {
                if (delta.magnitude < Threshold || !Scrollable()) return;
                _dragging = true;
                // Taking the pointer cancels the press on the button under it (its click needs the pointer back).
                target.CapturePointer(_pointer);
            }
            _view.scrollOffset = Allowed(_startOffset - delta);
            var now = Time.unscaledTime;
            var dt = Mathf.Max(now - _lastTime, 1e-3f);
            // Smoothed pointer speed for the glide.
            _velocity = Vector2.Lerp(_velocity, (position - _last) / dt, 0.5f);
            _last = position;
            _lastTime = now;
            evt.StopPropagation();
        }

        private void OnUp(PointerUpEvent evt)
        {
            if (evt.pointerId != _pointer) return;
            var dragged = _dragging;
            End();
            if (!dragged) return;
            evt.StopPropagation();
            // A pause before letting go: no glide.
            if (Time.unscaledTime - _lastTime > 0.1f) _velocity = Vector2.zero;
            StartGlide();
        }

        private void OnCaptureOut(PointerCaptureOutEvent evt)
        {
            if (evt.pointerId == _pointer && _dragging) End();
        }

        private void End()
        {
            if (_dragging && target.HasPointerCapture(_pointer)) target.ReleasePointer(_pointer);
            _dragging = false;
            _pointer = -1;
        }

        private void StartGlide()
        {
            if (_velocity.magnitude < StopSpeed) return;
            _glideTime = Time.unscaledTime;
            _glide ??= _view.schedule.Execute(Glide).Every(16);
            _glide.Resume();
        }

        private void Glide()
        {
            var now = Time.unscaledTime;
            var dt = Mathf.Clamp(now - _glideTime, 0f, 0.05f);
            _glideTime = now;
            _view.scrollOffset = Allowed(_view.scrollOffset - _velocity * dt);
            _velocity *= Mathf.Exp(-Friction * dt);
            if (_velocity.magnitude < StopSpeed || _view.panel == null) _glide.Pause();
        }

        /// <summary>Only the axes the view scrolls on change.</summary>
        private Vector2 Allowed(Vector2 offset)
        {
            var current = _view.scrollOffset;
            if (_view.mode == ScrollViewMode.Vertical) offset.x = current.x;
            if (_view.mode == ScrollViewMode.Horizontal) offset.y = current.y;
            return offset;
        }

        /// <summary>The content is bigger than the view on a scrolling axis.</summary>
        private bool Scrollable()
        {
            var content = _view.contentContainer.layout;
            var viewport = _view.contentViewport.layout;
            return content.height > viewport.height + 1f && _view.mode != ScrollViewMode.Horizontal ||
                   content.width > viewport.width + 1f && _view.mode != ScrollViewMode.Vertical;
        }

        /// <summary>Elements that drag on their own: scroll bars, sliders, text input.</summary>
        private bool OwnDrag(VisualElement element)
        {
            for (var e = element; e != null && e != _view; e = e.parent)
                if (e is Scroller || e is TextField || e is BaseSlider<float> || e is BaseSlider<int> || e is MinMaxSlider)
                    return true;
            return false;
        }
    }

    /// <summary>
    /// Adds <see cref="DragScroll"/> to every scroll view under a screen's root (lists, codex grid, options), so every
    /// list can be grabbed. Make one each time a screen's tree is built, as <see cref="SafeFrameBinding"/>.
    /// </summary>
    public sealed class DragScrollBinding : IDisposable
    {
        private readonly System.Collections.Generic.List<(ScrollView view, DragScroll drag)> _drags = new();

        public DragScrollBinding(VisualElement root)
        {
            root?.Query<ScrollView>().ForEach(view =>
            {
                var drag = new DragScroll(view);
                view.AddManipulator(drag);
                _drags.Add((view, drag));
            });
        }

        public void Dispose()
        {
            foreach (var (view, drag) in _drags) view.RemoveManipulator(drag);
            _drags.Clear();
        }
    }
}
