using System.Collections.Generic;
using Chopper.Simulation.Combat;
using UnityEngine;

namespace Chopper.Presentation.Effects
{
    /// <summary>
    /// Draws the smoke clouds of the smoke countermeasure (<see cref="SmokeCloud"/>). One burst of big soft puffs fills the
    /// real radius, so what you see is what hides you; the cloud follows the same flight as the server's. Driven by
    /// <see cref="FlareEffectsSystem"/>.
    /// </summary>
    public sealed class SmokeClouds
    {
        private const int Puffs = 70;
        /// <summary>Puff size against the cloud radius: big enough to overlap into one body.</summary>
        private const float PuffShare = 0.75f;
        private const float FadeSeconds = 1.5f;

        private struct Cloud
        {
            public ParticleSystem System;
            public CountermeasureState State;
            public float Until;
        }

        private readonly List<Cloud> _clouds = new();

        public void Drop(CombatEffectsSettings settings, in CountermeasureState state)
        {
            if (settings.MissileSmokeMaterial == null) return;
            var go = new GameObject("SmokeCloud");
            go.transform.position = FlareFlight.Position(state);
            var system = go.AddComponent<ParticleSystem>();
            system.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            Configure(system, settings, state.SmokeRadius, state.FlareRemaining);
            system.Play();
            _clouds.Add(new Cloud { System = system, State = state, Until = state.FlareRemaining + FadeSeconds });
        }

        public void Tick(float deltaTime)
        {
            for (var i = _clouds.Count - 1; i >= 0; i--)
            {
                var cloud = _clouds[i];
                cloud.Until -= deltaTime;
                cloud.State.FlareAge += deltaTime;
                if (cloud.System == null || cloud.Until <= 0f)
                {
                    if (cloud.System != null) Object.Destroy(cloud.System.gameObject);
                    _clouds.RemoveAt(i);
                    continue;
                }
                cloud.System.transform.position = FlareFlight.Position(cloud.State);
                _clouds[i] = cloud;
            }
        }

        public void Clear()
        {
            foreach (var cloud in _clouds)
                if (cloud.System != null) Object.Destroy(cloud.System.gameObject);
            _clouds.Clear();
        }

        private static void Configure(ParticleSystem system, CombatEffectsSettings settings, float radius, float seconds)
        {
            var puff = radius * PuffShare;
            var main = system.main;
            main.loop = false;
            main.playOnAwake = false;
            main.duration = 1f;
            main.simulationSpace = ParticleSystemSimulationSpace.Local;
            main.maxParticles = Puffs;
            main.startLifetime = new ParticleSystem.MinMaxCurve(seconds, seconds + FadeSeconds);
            main.startSpeed = 0f;
            main.startSize = new ParticleSystem.MinMaxCurve(puff * 0.8f, puff * 1.25f);
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            var colour = settings.MissileSmokeColour;
            colour.a = 1f;
            main.startColor = new ParticleSystem.MinMaxGradient(colour, colour * new Color(0.78f, 0.78f, 0.8f, 1f));

            var emission = system.emission;
            emission.enabled = true;
            emission.rateOverTime = 0f;
            emission.SetBursts(new[] { new ParticleSystem.Burst(0f, (short)Puffs) });

            // Puff centres stay inside, so their soft edges end near the real radius.
            var shape = system.shape;
            shape.enabled = true;
            shape.shapeType = ParticleSystemShapeType.Sphere;
            shape.radius = radius * 0.72f;
            shape.radiusThickness = 1f;

            var grow = system.sizeOverLifetime;
            grow.enabled = true;
            grow.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(
                new Keyframe(0f, SmokeCloud.StartShare), new Keyframe(SmokeCloud.GrowSeconds / seconds, 1f), new Keyframe(1f, 1.15f)));

            var fade = new Gradient();
            fade.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(new Color(0.88f, 0.88f, 0.92f), 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.04f), new GradientAlphaKey(0.9f, 0.75f), new GradientAlphaKey(0f, 1f) });
            var overLife = system.colorOverLifetime;
            overLife.enabled = true;
            overLife.color = new ParticleSystem.MinMaxGradient(fade);

            var spin = system.rotationOverLifetime;
            spin.enabled = true;
            spin.z = new ParticleSystem.MinMaxCurve(-0.15f, 0.15f);

            SmokeSheet.Apply(system);

            var renderer = system.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode = ParticleSystemRenderMode.Billboard;
            renderer.sharedMaterial = settings.MissileSmokeMaterial;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.sortMode = ParticleSystemSortMode.Distance;
            renderer.maxParticleSize = 4f;
        }
    }
}
