using Unity.Collections;
using Unity.Mathematics;
using Unity.Physics;

namespace Chopper.Simulation.Bots
{
    /// <summary>
    /// Where each team holds while turrets cover the nuke (<see cref="BotObjective.Stage"/>). The straight-home point can be
    /// inside a building or behind one: played 12 Dec on City04, both teams' points were, so bots hung there for a whole
    /// match, never saw a turret and nobody hooked the nuke. This picks a point round the nuke, at the same distance, in
    /// open air and with a clear line to as many live turrets as it can. Searched again only when the nuke or the set of
    /// live turrets changes (about 45 points x 4 rays a team).
    /// </summary>
    public struct BotSiege
    {
        /// <summary>Clear air needed round a point, metres.</summary>
        public const float ClearRadius = 12f;
        /// <summary>One more turret in sight is worth this many degrees off the straight line home.</summary>
        public const float DegreesPerTurret = 60f;
        /// <summary>Climb costs this many degrees per metre: a low point keeps more cover between fights.</summary>
        public const float DegreesPerMetre = 0.2f;

        private const int AngleSteps = 9;
        private const float AngleStep = 20f;
        private const int HeightSteps = 5;

        /// <summary>Points tried for a team.</summary>
        public const int Candidates = AngleSteps * HeightSteps;

        private uint _key;
        private float3 _point1;
        private float3 _point2;

        /// <summary>Fills the siege points of <paramref name="info"/> (from memory when nothing changed).</summary>
        public void Fill(ref BotObjectiveInfo info, in NativeArray<BotTurretInfo> turrets, in CollisionWorld world)
        {
            // A carried nuke moves and needs no siege; keep the old points.
            if (info.Phase == Match.NukePhase.Carried) return;
            var key = Key(info, turrets);
            if (key != _key)
            {
                _key = key;
                _point1 = Find(info, 1, turrets, world);
                _point2 = Find(info, 2, turrets, world);
            }
            info.Siege1 = _point1;
            info.Siege2 = _point2;
        }

        /// <summary>The best point for <paramref name="team"/>; the straight-home point when no candidate sees a turret.</summary>
        public static float3 Find(in BotObjectiveInfo info, byte team, in NativeArray<BotTurretInfo> turrets, in CollisionWorld world)
        {
            var best = BotObjective.DefaultSiege(info, team);
            var bestScore = float.MinValue;
            for (var i = 0; i < Candidates; i++)
            {
                var point = Candidate(info, team, i, out var cost);
                // Even with every turret in sight it could not win: skip the rays.
                if (turrets.Length * DegreesPerTurret - cost <= bestScore) continue;
                if (world.CheckSphere(point, ClearRadius, CollisionFilter.Default, QueryInteraction.IgnoreTriggers)) continue;
                var seen = 0;
                for (var t = 0; t < turrets.Length; t++)
                    if (BotObjective.Covers(info, turrets[t], team) && BotSensing.InSight(world, point, turrets[t].Position, turrets[t].Entity)) seen++;
                var score = seen * DegreesPerTurret - cost;
                if (seen == 0 || score <= bestScore) continue;
                bestScore = score;
                best = point;
            }
            return best;
        }

        /// <summary>Candidate <paramref name="index"/>: fans out from the way home, left and right, at a few heights.</summary>
        public static float3 Candidate(in BotObjectiveInfo info, byte team, int index, out float cost)
        {
            var step = index / HeightSteps;
            var degrees = (step + 1) / 2 * AngleStep * (step % 2 == 0 ? 1f : -1f);
            var climb = (index % HeightSteps) switch { 0 => 0f, 1 => 30f, 2 => 60f, 3 => 100f, _ => 150f };
            cost = math.abs(degrees) + climb * DegreesPerMetre;
            var offset = BotObjective.DefaultSiege(info, team) - info.NukePosition;
            return info.NukePosition + math.rotate(quaternion.RotateY(math.radians(degrees)), offset) + new float3(0f, climb, 0f);
        }

        private static uint Key(in BotObjectiveInfo info, in NativeArray<BotTurretInfo> turrets)
        {
            var key = math.hash((int3)math.round(info.NukePosition / 5f));
            for (var i = 0; i < turrets.Length; i++) key ^= math.hash(new int2(turrets[i].Entity.Index, turrets[i].Entity.Version));
            return key == 0 ? 1 : key;
        }
    }
}
