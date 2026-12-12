using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using UnityEngine;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// HUD bench (owner, 3 Dec): the in-flight HUD with made-up values and no match, so its UXML and USS can be edited
    /// while it plays (UI Toolkit reloads the HUD on each save; nothing dies, respawns or ends the match). Fills the
    /// scene bridge's HUD models every frame from the fields below: flight values, weapons, flares, the pilot ability,
    /// threats, radar contacts, a seeker lock and a kill feed. A picture behind the HUD stands in for the game (a night
    /// city or a bright day, to judge contrast). Built by Setup → "Open HUD bench scene" (<c>HudBenchScene</c>).
    /// </summary>
    public sealed class HudBench : MonoBehaviour
    {
        public enum AbilityShow
        {
            /// <summary>Ready, then on, then cooling down, again and again.</summary>
            Cycle,
            Ready,
            Active,
            Cooldown,
            Hidden,
        }

        [SerializeField] private PresentationBridge bridge;

        [Header("Backdrop")]
        [SerializeField, Tooltip("Pictures behind the HUD (game views without a HUD).")] private Texture2D[] backdrops = new Texture2D[0];
        [SerializeField, Tooltip("Which picture shows.")] private int backdrop;
        [SerializeField, Tooltip("The quad that shows the picture: it fills the camera view.")] private Renderer backdropQuad;

        [Header("Flight")]
        [SerializeField, Tooltip("Values move as in flight. Off: they hold still (easier to judge a layout).")] private bool animate = true;
        [SerializeField, Range(0f, 1f)] private float hull = 0.72f;
        [SerializeField, Range(0f, 50f), Tooltip("Aegis shield points left (of 50); 0 = no shield.")] private float shield;
        [SerializeField, Range(0f, 1f)] private float boost = 0.6f;
        [SerializeField] private float speed = 54f;
        [SerializeField] private float altitude = 120f;
        [SerializeField, Range(0f, 1f)] private float gunHeat = 0.35f;

        [Header("Weapons")]
        [SerializeField] private string pylonName = "HOMING MISSILES";
        [SerializeField, Tooltip("Centre reticle shape (in a match it follows the selected pylon weapon).")]
        private ReticleKind reticle = ReticleKind.Missile;
        [SerializeField] private int pylonRounds = 3;
        [SerializeField] private int pylonMagazine = 4;
        [SerializeField, Tooltip("Flares left. With Animate, one goes every few seconds and the magazine refills.")] private int flares = 4;
        [SerializeField, Tooltip("Flare magazine; -1 = no flares in the loadout.")] private int flareMagazine = 6;

        [Header("Pilot ability")]
        [SerializeField] private string abilityName = "GHOST";
        [SerializeField] private AbilityShow ability = AbilityShow.Cycle;

        [Header("Threats and targets")]
        [SerializeField] private bool enemyLocking;
        [SerializeField] private bool missileInbound;
        [SerializeField, Tooltip("Your seeker locks a target in front (brackets close in, then LOCK).")] private bool seekerLock = true;
        [SerializeField, Tooltip("The target is under the lock floor: a small grey cross, TOO LOW, no lock.")] private bool lockTooLow;
        [SerializeField, Range(0, 8)] private int radarContacts = 4;

        [Header("Match")]
        [SerializeField] private MatchMode mode = MatchMode.FreeForAll;
        [SerializeField, Tooltip("Seconds between made-up kills; 0 = none (use the context menu).")] private float killEvery = 2.5f;
        [SerializeField, Tooltip("Kill feed rows do not run out (to style them).")] private bool holdKillFeed;

        private const int LocalId = 1;
        private static readonly string[] Pilots = { "", "", "[BOT] RAZOR", "[BOT] VECTOR", "NEON 4", "[BOT] OVERWATCH", "SABLE 6", "[BOT] HEX" };
        private static readonly string[] Weapons =
        {
            "M134 Minigun", "Homing Missiles", "Rocket Pod", "Railgun", "Flak Turret", "Cluster Missiles", "Heavy Rockets",
        };

        private float _time;
        private float _nextKill = 1f;
        private float _nextFlare = 4f;
        private float _flareReload = 1f;
        private int _flaresLeft;
        private bool _matchSet;
        private MatchMode _shownMode;
        private readonly System.Random _random = new(7);
        private MaterialPropertyBlock _block;
        /// <summary>-2 = nothing applied yet (-1 = no picture).</summary>
        private int _shownBackdrop = -2;

        private void Start()
        {
            _flaresLeft = flares;
            SetUpMatch();
        }

        private void Update()
        {
            if (bridge == null) return;
            var dt = Time.deltaTime;
            _time += animate ? dt : 0f;
            if (!_matchSet || _shownMode != mode) SetUpMatch();
            bridge.Context.Match.HoldKillFeed = holdKillFeed;

            FeedFlight();
            FeedWeapons(dt);
            FeedAbility();
            FeedTargets();
            FeedKills(dt);
            FitBackdrop();
        }

        private void SetUpMatch()
        {
            var match = bridge.Context.Match;
            var teams = TeamRules.IsTeamMode(mode);
            match.SetLocalPlayer(LocalId);
            match.SetCallSign(LocalId, "HOTWIRE");
            for (var id = 2; id < Pilots.Length; id++) match.SetPlayerName(id, Pilots[id]);
            // Team modes: odd ids with you (team 1), even ids against you (team 2).
            for (var id = 1; id < Pilots.Length; id++)
                match.ApplyScore(id, kills: id == LocalId ? 3 : id % 4, deaths: id % 3, team: teams ? (byte)(id % 2 == 1 ? 1 : 2) : (byte)0);
            match.SetMatch(MatchPhase.InProgress, 9 * 60 + 51, 0, mode, teams ? 2 : 0);
            _matchSet = true;
            _shownMode = mode;
        }

        private void FeedFlight()
        {
            var hud = bridge.Context.Hud;
            var wave = animate ? Mathf.Sin(_time * 0.6f) : 0f;
            var boosting = animate && Mathf.Repeat(_time, 12f) > 9f;
            hud.Update(speed + wave * 18f + (boosting ? 30f : 0f), altitude + wave * 25f,
                animate ? Mathf.Clamp01(boost + Mathf.Sin(_time * 0.3f) * 0.3f) : boost, boosting, 0.2f);
            hud.UpdateHealth(hull * 160f, 160f);
            hud.UpdateShield(shield, 50f);
            hud.UpdateAttitude(wave * 18f, yawRate: wave * 20f, pitchRate: Mathf.Cos(_time * 0.6f) * 6f, pitchDegrees: wave * 6f,
                headingDegrees: Mathf.Repeat(40f + _time * 8f, 360f) - 180f);
            hud.UpdateAim(new Vector3(0.5f, 0.52f, 200f));
        }

        private void FeedWeapons(float dt)
        {
            var hud = bridge.Context.Hud;
            var heat = animate ? Mathf.Clamp01(gunHeat + Mathf.Sin(_time * 0.9f) * 0.35f) : gunHeat;
            if (!animate || flareMagazine < 0)
            {
                _flaresLeft = flares;
                _flareReload = 1f;
            }
            else if (_flaresLeft > 0)
            {
                // One flare every 5 s.
                _flareReload = 1f;
                _nextFlare -= dt;
                if (_nextFlare <= 0f)
                {
                    _flaresLeft--;
                    _nextFlare = 5f;
                    if (_flaresLeft == 0) _flareReload = 0f;
                }
            }
            else
            {
                // Empty: the magazine refills over 4 s.
                _flareReload += dt / 4f;
                if (_flareReload >= 1f)
                {
                    _flaresLeft = Mathf.Max(1, flareMagazine);
                    _flareReload = 1f;
                }
            }
            hud.UpdateWeaponLimits(true, heat, heat >= 0.99f, pylonRounds, pylonMagazine, flareMagazine < 0 ? 0 : _flaresLeft,
                flareMagazine, 1f, _flareReload);
        }

        private void FeedAbility()
        {
            var hud = bridge.Context.Hud;
            var show = ability;
            var active = 0f;
            var cooldown = 0f;
            var fullCooldown = 20f;
            if (show == AbilityShow.Cycle)
            {
                // 4 s ready, 3 s on, 7 s cooling down.
                var t = Mathf.Repeat(_time, 14f);
                show = t < 4f ? AbilityShow.Ready : t < 7f ? AbilityShow.Active : AbilityShow.Cooldown;
                active = 7f - t;
                cooldown = 14f - t;
                fullCooldown = 7f;
            }
            else if (show == AbilityShow.Active) active = 2.4f;
            else if (show == AbilityShow.Cooldown) cooldown = 12f;
            hud.UpdateAbility(show == AbilityShow.Hidden ? "" : abilityName, show == AbilityShow.Active ? active : 0f,
                show == AbilityShow.Cooldown ? cooldown : 0f, 0f, duration: 3f, cooldown: fullCooldown);
        }

        private void FeedTargets()
        {
            var hud = bridge.Context.Hud;
            // The lock builds over 2 s on the first contact, holds 2 s, then starts again.
            var lockT = Mathf.Repeat(_time, 4f);
            var lockAt = new Vector3(0.62f + Mathf.Sin(_time * 0.4f) * 0.04f, 0.58f, 300f);
            hud.SetReticle(reticle);
            hud.UpdateTargeting(seekerLock, lockAt, animate ? Mathf.Clamp01(lockT / 2f) : 1f, !animate || lockT >= 2f, pylonName, true,
                _flaresLeft > 0, lockTooLow);
            hud.UpdateThreats(enemyLocking || missileInbound, enemyLocking, missileInbound, 140f, 420f);

            var markers = bridge.Context.Markers;
            markers.Begin();
            var teams = TeamRules.IsTeamMode(mode);
            for (var i = 0; i < radarContacts; i++)
            {
                // Spread round the chopper; the first is the lock target in front.
                var bearing = i == 0 ? 20f : Mathf.Repeat(i * 97f + _time * (4f + i), 360f) - 180f;
                var distance = i == 0 ? 300 : 180 + i * 70;
                var ally = teams && i % 3 == 2;
                var viewport = i == 0 ? lockAt : new Vector3(0.5f + bearing / 120f, 0.55f + (i % 2 == 0 ? 0.08f : -0.04f), Mathf.Abs(bearing) < 90f ? distance : -distance);
                var onScreen = WorldMarkerModel.Place(viewport, out var position, out var edge);
                markers.Add(new WorldMarker
                {
                    Kind = ally ? WorldMarkerKind.Ally : WorldMarkerKind.Enemy,
                    Viewport = position,
                    OnScreen = onScreen,
                    EdgeAngleDegrees = edge,
                    BearingDegrees = bearing,
                    Distance = distance / WorldMarkerModel.DistanceStep * WorldMarkerModel.DistanceStep,
                    HealthFraction = i == 0 ? 0.55f : 0.3f + 0.1f * i,
                    IsLockTarget = i == 0 && seekerLock,
                });
            }
            markers.End();
        }

        private void FeedKills(float dt)
        {
            if (killEvery <= 0f) return;
            _nextKill -= dt;
            if (_nextKill > 0f) return;
            _nextKill = killEvery;
            var roll = _random.Next(100);
            if (roll < 20) YouScored();
            else if (roll < 32) YouWentDown();
            else if (roll < 42) Crash();
            else Kill(OtherPilot(), OtherPilot());
        }

        private int OtherPilot() => _random.Next(2, Pilots.Length);
        private string RandomWeapon() => Weapons[_random.Next(Weapons.Length)];

        private void Kill(int killer, int victim)
        {
            if (killer == victim) victim = killer == Pilots.Length - 1 ? 2 : killer + 1;
            var weapon = RandomWeapon();
            var blast = weapon.Contains("Missile") || weapon.Contains("Rocket");
            bridge.Context.Match.AddKill(killer, victim, weapon, blast ? DamageKind.Explosion : DamageKind.Bullet);
        }

        [ContextMenu("Kill feed: you scored")]
        private void YouScored() => Kill(LocalId, OtherPilot());

        [ContextMenu("Kill feed: you went down")]
        private void YouWentDown() => Kill(OtherPilot(), LocalId);

        [ContextMenu("Kill feed: a crash")]
        private void Crash() => bridge.Context.Match.AddKill(0, OtherPilot(), "", _random.Next(4) == 0 ? DamageKind.Bounds : DamageKind.Impact);

        /// <summary>A pad turret's kill: team 1 (yours in team modes), team 2 or neutral, in turn.</summary>
        [ContextMenu("Kill feed: a turret kill")]
        private void TurretKill()
        {
            _turretTeam = (byte)((_turretTeam + 1) % 3);
            bridge.Context.Match.AddKill(0, _turretTeam == 2 ? LocalId : OtherPilot(), "Turret", DamageKind.Bullet, true, _turretTeam);
        }

        private byte _turretTeam;

        [ContextMenu("Kill feed: fill all rows")]
        private void FillFeed()
        {
            YouScored();
            Kill(OtherPilot(), OtherPilot());
            Crash();
            TurretKill();
            Kill(OtherPilot(), OtherPilot());
        }

        [ContextMenu("Damage from the left")]
        private void DamageLeft() => bridge.Context.Hud.ShowDamageFrom(-90f);

        /// <summary>Puts the chosen picture on the quad and scales the quad to fill the camera view.</summary>
        private void FitBackdrop()
        {
            if (backdropQuad == null) return;
            var camera = backdropQuad.GetComponentInParent<UnityEngine.Camera>();
            if (camera != null)
            {
                var distance = backdropQuad.transform.localPosition.z;
                var height = 2f * distance * Mathf.Tan(camera.fieldOfView * 0.5f * Mathf.Deg2Rad);
                backdropQuad.transform.localScale = new Vector3(height * camera.aspect, height, 1f);
            }
            var index = backdrops.Length == 0 ? -1 : Mathf.Clamp(backdrop, 0, backdrops.Length - 1);
            if (index == _shownBackdrop) return;
            _shownBackdrop = index;
            _block ??= new MaterialPropertyBlock();
            backdropQuad.GetPropertyBlock(_block);
            if (index >= 0 && backdrops[index] != null) _block.SetTexture("_BaseMap", backdrops[index]);
            backdropQuad.SetPropertyBlock(_block);
            backdropQuad.enabled = index >= 0 && backdrops[index] != null;
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void Configure(PresentationBridge presentation, Renderer quad, Texture2D[] pictures)
        {
            bridge = presentation;
            backdropQuad = quad;
            backdrops = pictures ?? new Texture2D[0];
        }
    }
}
