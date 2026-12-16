# Ground vehicles: the mobile AA and the tank

Owner, 15 Dec 2026: ground AI for Capture the Nuke, the mobile AA first. State: **AA written and compiled outside Unity,
run in Unity 16 Dec, played on City01 and City04.** Tank: not started.

## 1. What it does

- Each team has one AA truck: a heavy eight-wheel hull, 8.2 m long (owner: "heavier"). It patrols a ring 30 m outside its base and shoots enemy choppers.
- It slows to 40 % speed while its gun has a target.
- Destroyed: it stops where it is, its guns droop, and it is repaired there after 90 s.
- Other modes: the trucks are removed at the start, like the pad turrets (`TurretModeSystem`).

## 2. How it is built: a turret that drives

The truck has the same parts as a pad turret (`TurretConfig`, `TurretState`, `TurretRig`). So these work with no new code:
aim and lead, server bullets, damage, health per pilot, locks, tracers, kill feed, and bots that shoot it.

| File (`Assets/Chopper/Simulation/Ground`) | Job |
|---|---|
| `GroundNav.cs` | The ground map and the path search (A*). Pure rules, tested |
| `GroundNavBakeSystem.cs` | Makes the map with rays down, on worker threads, only round the patrol rings |
| `GroundVehicle.cs` | Components and the driving rules. Pure rules, tested |
| `GroundVehicleSystem.cs` | Server: patrol, drive, stand on the slope |
| `GroundVehicleAuthoring.cs` | Put it beside `TurretAuthoring` to make a turret drive |

- **Map:** 4 m cells. Closed: walls, cars, steep ground (over 20 degrees), lava, holes, the space under a bridge. The
  bots' map has 12 m cells, too coarse for a street.
- **Paths** keep to the middle of the street (cells near a wall cost more).
- **Body:** kinematic. It moves by its velocity, so a chopper that hits it feels a solid thing. It cannot be pushed.
- **Network:** only the pose and the turret state go to clients. The drive data is on the server only.
- **Pad turrets:** the rule "they come back together" does not count the trucks.
- **Bots** shoot a truck, but do not lay siege to it (`BotTurretInfo.Mobile`).

## 3. Numbers to tune (prefab `MobileAA`)

| | Mobile AA | Pad turret |
|---|---|---|
| Range | 200 m | 260 m |
| Damage a shot | 3 | 4 |
| Barrel turn speed | 60 deg/s | 70 deg/s |
| Aim error | 2 deg | 1.5 deg |
| Back after | 90 s | 600 s, all together |
| Health (a pilot / least / most) | 25 / 35 / 100 | 15 / 20 / 60 |
| Drive | 8 m/s, turns 40 deg/s | - |

A chopper that flies past close and fast is quicker than the barrel. That is the way to beat it.

## 4. Do this in Unity

1. Open the project. Let it import and compile. Check the console.
2. Run the EditMode tests (`GroundVehicleTests`, 13).
3. Open a match map (not the Hangar). Chopper > Setup: step 5 (makes `Prefabs/MobileAA.prefab`), then step 4 (puts one truck
   at each base). Do this for each map, then Validate.
4. Play Capture the Nuke (`MATCH_MODE=ctn`). Look at:
   - the trucks move to a street about 1 s after the map is loaded;
   - they stay on the streets, and do not go through walls or the base;
   - the hull follows slopes and does not shake;
   - the guns turn correctly while the truck turns;
   - the bots still take the nuke to the enemy base.
5. Rebuild server and client before an online test (new ghosts).

Not known until then: if each city base has a free street on its ring (a truck with no street does not move), the time to make the
map on the Edgegap server, and the balance.

## 5. Next

1. **Tank:** the same drive code, a slower hull, and a gun that shoots ground targets. It needs targets on the ground first (the
   enemy truck and base).
2. **Look: done 16 Dec** (`GroundVehicleLookSystem`, client only): wheels, dust, engine loop (`Tools/Audio/truck_engine.py`), team lights (blue friend, red enemy; off when destroyed). Tune in `CombatEffectsSettings`, "Ground vehicles".
3. **Flak Turret (module 121):** written 15 Dec, see `Docs/HandoffArchive.md`, "Flak Turret (module 121)".
