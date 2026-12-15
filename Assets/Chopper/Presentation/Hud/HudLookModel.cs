using System;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// The gameplay-driven part of the HUD look: turns hits, low hull, locks, missiles and disruptions (EMP, hack, death)
    /// into glitch, flicker, colour split, noise and pulse values for the shader. In a cockpit view it also drives the
    /// world feed (<see cref="Feed"/>): a cover that closes before the respawn and opens after it, and noise again on hits. Plain C#, so it can be tested.
    /// <see cref="HudLook"/> feeds it and sends the outputs to the GPU.
    /// </summary>
    public sealed class HudLookModel
    {
        /// <summary>New flicker and glitch-band samples per second (steady, not tied to frame rate).</summary>
        private const float SampleRate = 30f;
        /// <summary>With 'reduce effects': glitch, pulse and noise are scaled by this; flicker is off.</summary>
        public const float ReducedScale = 0.25f;
        /// <summary>The cockpit lights are up after this part of the opening.</summary>
        private const float LightsUpShare = 0.25f;
        /// <summary>Glitch adds this much noise at full strength.</summary>
        private const float GlitchNoise = 0.3f;
        /// <summary>Glitch adds this much flicker at full strength.</summary>
        private const float GlitchFlicker = 0.4f;

        private readonly Random _random;
        private HudLookProfile _profile;
        private HudLookReactions _reactions;
        private bool _reduceEffects;
        private float _impulse;
        private float _pulse;
        private float _disruption;
        private float _disruptionTime;
        private float _sampleTime;
        private float _flickerSample;
        private float _feedCover;
        private float _feedHold;

        public HudLookModel(int seed = 1984) => _random = new Random(seed);

        /// <summary>The hull is below the low-health line: the HUD flickers more.</summary>
        public bool LowHull { get; set; }

        /// <summary>0 = no missile, 1 = about to hit (<see cref="ChopperHudModel.MissileUrgency"/>).</summary>
        public float MissileUrgency { get; set; }

        /// <summary>The camera is in a cockpit view: the world is seen through a camera feed.</summary>
        public bool CockpitView { get; set; }

        /// <summary>Seconds until the respawn, below 0 when none is counted: the world feed closes at the end of it.</summary>
        public float RespawnLeft { get; set; } = -1f;

        /// <summary>0 = clean, 1 = full glitch (bands torn sideways, colour split).</summary>
        public float Glitch { get; private set; }
        /// <summary>HUD brightness multiplier: flicker below 1, lock pulse above 1.</summary>
        public float Brightness { get; private set; } = 1f;
        /// <summary>0 to 1: extra glow from the lock pulse.</summary>
        public float Pulse { get; private set; }
        /// <summary>Colour split at the screen edge, in HUD texture pixels.</summary>
        public float Chromatic { get; private set; }
        public float Noise { get; private set; }
        /// <summary>Changes <see cref="SampleRate"/> times a second while glitching, so the torn bands jump.</summary>
        public float GlitchSeed { get; private set; }
        /// <summary>World feed noise: 0 = clear view, 1 = full static. Always 0 outside a cockpit view.</summary>
        public float Feed { get; private set; }
        /// <summary>How far the view is closed: 0 = open, 1 = dark. It closes at the end of the kill cam and opens on spawn.
        /// Always 0 outside a cockpit view.</summary>
        public float FeedCover { get; private set; }
        /// <summary>0 = the cockpit is dark, 1 = lit. Dark while the view closes (the new cockpit can show a moment before the
        /// spawn is known), then up at the start of the opening.</summary>
        public float CockpitLights { get; private set; } = 1f;

        public void Configure(in HudLookProfile profile, in HudLookReactions reactions, bool reduceEffects)
        {
            _profile = profile;
            _reactions = reactions;
            _reduceEffects = reduceEffects;
        }

        /// <summary>We took damage: a glitch that grows with the damage.</summary>
        public void OnDamage(float amount)
        {
            if (amount <= 0f || _reactions.FullGlitchDamage <= 0f) return;
            _impulse = Math.Min(1f, _impulse + amount / _reactions.FullGlitchDamage);
        }

        /// <summary>Our seeker locked a target.</summary>
        public void OnLockAcquired() => _pulse = 1f;

        /// <summary>
        /// Holds the glitch at least at <paramref name="strength"/> for <paramref name="seconds"/>, then lets it decay.
        /// For death, spawn, and later EMP and hack darts.
        /// </summary>
        public void Disrupt(float strength, float seconds)
        {
            _disruption = Math.Max(_disruption, Math.Clamp(strength, 0f, 1f));
            _disruptionTime = Math.Max(_disruptionTime, seconds);
        }

        /// <summary>The chopper spawned: the world feed starts dark, then opens. Seen only in a cockpit view.</summary>
        public void BootFeed()
        {
            if (_reactions.FeedBootSeconds <= 0f) return;
            _feedCover = 1f;
            _feedHold = Math.Max(0f, _reactions.FeedBootHold);
        }

        /// <summary>Closes the feed over the last part of the respawn countdown and keeps it dark until the spawn; else holds,
        /// then opens it.</summary>
        private void TickFeedCover(float deltaTime)
        {
            if (RespawnLeft >= 0f && RespawnLeft <= _reactions.FeedCloseSeconds && _reactions.FeedBootSeconds > 0f)
            {
                _feedCover = _reactions.FeedCloseSeconds > 0f ? Math.Min(1f, _feedCover + deltaTime / _reactions.FeedCloseSeconds) : 1f;
                return;
            }
            // The hold first; time left over this frame goes to opening.
            var held = Math.Min(_feedHold, deltaTime);
            _feedHold -= held;
            _feedCover = _reactions.FeedBootSeconds > 0f ? Math.Max(0f, _feedCover - (deltaTime - held) / _reactions.FeedBootSeconds) : 0f;
        }

        public void Tick(float deltaTime)
        {
            _impulse = Math.Max(0f, _impulse - _reactions.GlitchDecay * deltaTime);
            _pulse = Math.Max(0f, _pulse - _reactions.PulseDecay * deltaTime);
            if (_disruptionTime > 0f)
                _disruptionTime = Math.Max(0f, _disruptionTime - deltaTime);
            else
                _disruption = Math.Max(0f, _disruption - _reactions.GlitchDecay * deltaTime);

            var scale = _reduceEffects ? ReducedScale : 1f;
            Glitch = Math.Max(_impulse, _disruption) * scale;
            Pulse = _pulse * _reactions.LockPulse * scale;
            Chromatic = _profile.Chromatic + Glitch * _reactions.GlitchChromatic;
            TickFeedCover(deltaTime);
            // A slow fade with no flashes, so 'reduce effects' keeps it whole: at a part of it the switch would show.
            FeedCover = CockpitView ? _feedCover : 0f;
            CockpitLights = FeedCover <= 0f ? 1f : RespawnLeft >= 0f ? 0f : Math.Min(1f, (1f - FeedCover) / LightsUpShare);
            Feed = CockpitView ? Math.Clamp(Math.Max(FeedCover, Glitch * _reactions.FeedGlitch), 0f, 1f) : 0f;
            Noise = (_profile.Noise + Glitch * GlitchNoise + Math.Clamp(MissileUrgency, 0f, 1f) * _reactions.MissileNoise) * scale;

            _sampleTime -= deltaTime;
            if (_sampleTime <= 0f)
            {
                _sampleTime += 1f / SampleRate;
                if (_sampleTime <= 0f) _sampleTime = 1f / SampleRate;
                _flickerSample = (float)_random.NextDouble();
                if (Glitch > 0f) GlitchSeed = (float)_random.NextDouble() * 100f;
            }

            // Flicker is the photosensitivity risk: 'reduce effects' turns it off completely.
            var flicker = _reduceEffects ? 0f : _profile.Flicker + (LowHull ? _reactions.LowHullFlicker : 0f) + Glitch * GlitchFlicker;
            Brightness = (1f - Math.Clamp(flicker, 0f, 1f) * _flickerSample) * (1f + Pulse);
        }
    }
}
