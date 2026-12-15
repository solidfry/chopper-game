using System.Collections.Generic;
using UnityEngine;

namespace Chopper.Simulation.Definitions
{
    /// <summary>
    /// A gun on a chopper's turret slot that aims and fires by itself (owner, 15 Dec 2026: the Flak Turret). It shoots the
    /// closest enemy it can see. Baked to a <see cref="Combat.ChopperTurret"/>.
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/Weapons/Turret", fileName = "Turret")]
    public sealed class TurretWeaponDefinition : WeaponDefinition
    {
        [Header("Gun")]
        [SerializeField] private float roundsPerMinute = 300f;
        [SerializeField] private float damagePerShot = 4f;
        [SerializeField] private float range = 180f;
        [SerializeField, Tooltip("Damage starts to fall here, metres (0 = no falloff).")] private float falloffStart = 100f;
        [SerializeField, Range(0f, 1f)] private float falloffFloor = 0.5f;
        [SerializeField, Tooltip("Metres per second.")] private float bulletSpeed = 500f;

        [Header("Aim")]
        [SerializeField, Tooltip("How fast the barrel turns, degrees per second.")] private float turnRate = 90f;
        [SerializeField, Tooltip("Fires when the barrel is this close to the aim point, degrees.")] private float fireCone = 4f;
        [SerializeField, Tooltip("Random aim error per shot, degrees.")] private float spread = 1.5f;
        [SerializeField, Range(0f, 90f), Tooltip("How far up it can aim, degrees above level: more would hit its own hull.")]
        private float maxUp = 10f;

        [Header("Model")]
        [SerializeField, Tooltip("The centre of the ball, from the socket, metres.")] private Vector3 pivot = new(0f, -0.36f, 0f);
        [SerializeField, Tooltip("Ball centre to barrel tip, metres.")] private float barrelLength = 1.1f;

        public float FireInterval => 60f / Mathf.Max(1f, roundsPerMinute);
        public float DamagePerShot => damagePerShot;
        public float DamagePerSecond => damagePerShot / FireInterval;
        public float Range => range;
        public float FalloffStart => falloffStart;
        public float FalloffFloor => falloffFloor;
        public float BulletSpeed => Mathf.Max(1f, bulletSpeed);
        public float TurnRate => turnRate;
        public float FireCone => fireCone;
        public float Spread => spread;
        public float MaxUp => maxUp;
        public Vector3 Pivot => pivot;
        public float BarrelLength => barrelLength;

        public override void CollectProblems(List<string> problems)
        {
            base.CollectProblems(problems);
            if (roundsPerMinute <= 0f) problems.Add($"{name}: rounds per minute must be above 0.");
            if (damagePerShot <= 0f) problems.Add($"{name}: damage must be above 0.");
            if (range <= 0f) problems.Add($"{name}: range must be above 0.");
            if (bulletSpeed <= 0f) problems.Add($"{name}: bullet speed must be above 0.");
            if (turnRate <= 0f) problems.Add($"{name}: turn rate must be above 0, or it never aims.");
        }
    }
}
