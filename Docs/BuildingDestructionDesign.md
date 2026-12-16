# Building destruction: from the nuke, and from guns and rockets

Owner, 16 Dec 2026. State: **steps 1 to 5 built and released (0.1.19, 17 Dec).** Numbers marked (measured) come from the project on
16 Dec; the other numbers are first values to tune.

## 1. What the player sees

- **Nuke:** the shock front goes out from the base at 340 m/s. Close buildings fall when it reaches them. Further out,
  windows break, lights go off and fires start. The far camera of the round end shows all of it.
- **Rockets, bombs and missiles:** a small building takes damage, smokes, then falls.
- **Guns:** marks, dust and broken windows. A gun can finish a damaged small building, but slowly.
- **After a fall:** a broken stump and rubble stay. You can fly over it, hide behind it and hit it.

## 2. Which buildings can fall

| Kind | City01 | City04 | Height | Nuke | Weapons |
|---|---|---|---|---|---|
| Blocks, slums, industry | 488 | 289 | 11-53 m | falls | falls |
| Towers | 127 | 67 | 65-597 m | falls | damage only |
| Landmarks (mega, halo, orb, twins) | 6 | 3 | 246-540 m | damage only | damage only |

- Street props, bases, roads and terrain do not change in this work.
- Towers do not fall to weapons: one pilot must not be able to remove the cover of half the map.
- Landmarks never fall: pilots use them to find their way.
- **Towers and landmarks hit by weapons get damage spots**, not one state for the whole building: a rough bite cut out
  of the tower by the same shader that cuts a ruin, 10-15 m wide, with dark floors inside and black edges, and pieces
  that fall down. More hits there make it grow, then start a fire with smoke.
  A few spots a building (first value 4; the oldest goes). Picture only: the collision does not change.
  A late player gets the spots from the city ghost (step 4).
- Later, if wanted: the top of a tower breaks off after very heavy damage.

Buildings round each nuke base (measured):

| Base | within 300 m | within 600 m |
|---|---|---|
| New Wreck City A / B | 27 / 19 | 122 / 113 |
| Satan's Cauldron A / B | 16 / 21 | 86 / 122 |

No building is nearer than 140 m to a base centre. First values: **fall within 300 m, damage within 600 m.** So a blast
takes down 16-27 buildings, and about 70-100 more are damaged.

## 3. The main idea: one cut height

Each building has a state: **whole, damaged, ruin**. A ruin is the same building, cut off at one height (about 25 % of
it, 6-25 m).

- **Collision:** the old boxes, cut at that height. The setup step makes them from the CityForge data.
- **Picture:** the old model, with a shader that removes everything above a rough edge at that height, plus rubble.
- The two come from one number, so they always agree. We do not need about 150 new ruin models to start.

A ruin always fits inside the space of the old building. So:

- the bots' flight map and the trucks' street map stay safe and do not need a new bake;
- nothing solid appears where a chopper was flying.

## 4. What must change first: the city is one solid body

- Today all buildings of a city are in **one** physics body: one compound of about 10,000 boxes, 5.9 MB, and the
  server has 5 static bodies in total (measured). One building cannot be removed from it.
- Cause: Unity joins static colliders under the topmost static parent, here the `Buildings` object.
- Fix in `CityAssets.BuildScene`: every building becomes its own body, with its own number (its place in the layout list).
- Cost of a change in the static tree (measured in the editor, without Burst): 1.5 ms for 630 bodies, 7.3 ms for 2,600.
  So **only real buildings get their own body** (621 and 359). The 2,233 props of City04 stay together.
- Copies of one building do not share a collider, and memory stayed the same (measured in step 1: 19.5 MB in New Wreck City).

## 5. Who decides what

| Part | Where |
|---|---|
| Building health, state, who falls | Server only |
| State of all buildings | One ghost, "city state": 2 bits a building, about 160 bytes, fixed size |
| Collision of a ruin | Server and client, from the state |
| Fall, dust, fire, sound, rubble | Client only, when a state changes |

- **Why a ghost and not a message:** a player who joins late, or a spectator, gets the right city at once.
- **No fall for old changes:** a client that joins gets ruins directly, without 30 falls at the same time.
- Clients never write health or state.

**Damage path (exists already):** rockets, bullets and splash look for a `DamageEvent` list on what they hit. A building
with that list gets damage without a change in the weapons. A new `BuildingDamageSystem` reads it. Buildings do **not** get
the `Health` component, so there are no kills, XP or kill feed lines for a building.

**Nuke:** `NukeShockSystem` already moves a shock front out from the blast. The same front changes the buildings it passes.

## 6. Rules and first values

| | Value |
|---|---|
| Health: slum / industry / block | 250 / 300 / 400 |
| Damage from bullets | x 0.25 |
| Damage from explosions | x 1 |
| Damaged state | below 50 % health |
| Time of a fall | 2-4 s, by height |

- For scale: a full load of bombs is 4 x 90 direct damage, so about one load for a block.
- **Choppers:** one that is inside the plot of a falling building, below its old roof, takes damage. Credit goes to the
  pilot who made it fall. Parts in the air do not hit you.
- **Protected:** a building with a spawn point or an objective on it does not fall.
- All values go in one asset, `CityDamageSettings`, linked from the game config.

## 7. How a fall looks

1. Windows go dark, dust bursts out at the bottom.
2. The building sinks into its own dust cloud and leans a little. Towers lean more.
3. Under the dust, the sinking model is changed for the ruin.
4. Smoke and a small fire stay on some ruins.

- Only damaged buildings use the new shader. The whole city costs the same as now until something is hit.
- At most 8 full dust clouds at the same time, the nearest first; the others get one cheap cloud.
- Street lights, neon and smoke outlets get the number of their building, so they go off with it.
- Sounds: one deep collapse sound by size, from the existing sound cues.

## 8. Steps

Each step works alone and can be released.

| Step | Work | Done when |
|---|---|---|
| 1 | One body and one number per building. No change in the game | Same flight, hits and bot routes; server load measured with 8 bots |
| 2 | State, ghost, cut colliders, nuke. Simple look: the building is replaced under a dust cloud | Two rounds, late join and spectator all show the same ruins |
| 3 | The real look: shader cut, sinking, dust, fire, lights off, sound | Owner accepts it on the effects bench and in a match |
| 4 | Guns and rockets: health, damaged state, choppers under a fall | A block falls to about one load of bombs; bots still fly well |
| 5 | Nuke light on the buildings (separate todo, same blast) | |
| 6 | If needed: special ruin models from CityForge for buildings that look poor | |

**Step 1, done 16 Dec 2026:** 621 and 359 buildings, each with its own body. The static tree was rebuilt in 0 of 300 frames
when nothing changed. Server load with 8 bots as before: 60 ticks/s, 0.9 to 2.3 ms per tick.

**Step 2, done 17 Dec 2026** (`Simulation/City`, `CityFallSystem`): the nuke leaves 19 ruins in New Wreck City and 21 in
Satan's Cauldron (base 2). Server, player, late player and spectator show the same check number in the `[City]` log line.
During the falls the worst server frame was 30 ms, as without falls. The look is simple: the model sinks in dust.
- The values are in `Data/CityDamageSettings.asset`, linked from the `CityState` prefab, which is in each city scene. A change
  needs a new server and client build.
- The client now goes in game only when **all** subscenes are loaded: the city scene has a ghost, and netcode cuts the link
  when a ghost prefab is missing (`GoInGameClientSystem`).
- A building with a spawn point, turret or nuke dock on it does not fall.
- Test: `./Tools/MpTest/local-match.ps1 -Clients 2 -Hidden -TestBlast 50 -LateSeconds 60 -Minutes 1.6`.

Steps 1 and 2 change the network data and both city scenes: **server and client must be released together.**

**Step 3, built 17 Dec 2026, waits for the owner's eye** (`BuildingRuin` shader, `CityFallSystem`, `RuinRubble`): hit buildings get
the ruin material (dark windows, soot). A fall leans and sinks into dust; then the model is back in its place, cut off raggedly,
with dark floors inside, embers, smoke and a rubble heap made from the ruin's collision boxes. Lights and plumes on the part that
fell go off; a new match puts all back. Broken walls stand up to 4.5 m over the ruin's collision and go up to about 7 m under it.
The ruin material is drawn once while the city loads: without that the blast had a 323 ms frame (editor) and green buildings.
Client build, worst frame in the 30 s with the blast: 20 ms (New Wreck City), 24 ms (Satan's Cauldron).

**Step 4, built 17 Dec 2026, waits for a play test** (`BuildingDamageSystem`, rules in `BuildingHits`, values in `CityDamageSettings`):
- Each building gets the `DamageEvent` list on the server, so the weapons did not change. Health 250 to 400 **by height** (12 to
  40 m), not by type: the city scenes do not hold the type. Four direct bombs brought down a 306 block (measured).
- Towers and landmarks: 60 damage at one place makes a hole, 240 sets it on fire, 360 is full size. At most 4 per building and 64
  per city; the one hit longest ago goes. The holes are a list in the city ghost (`CityBite`), so late players and spectators get them.
- A fall by weapons does 90 damage, once, to a chopper up to 4 m beside the walls and under the roof. The first 30 % of the fall
  (0.6 to 1.2 s) hurts nobody. The kill feed shows FALLING BUILDING and the pilot's name. Falls by the nuke hurt nobody: the
  round is over.
- Bots fight in the open: in 3 minutes on each map they damaged no building to half. Server 1.1 to 1.5 ms per tick, as before.

**Step 5, built 17 Dec 2026, waits for the owner's eye:** the blast had a light already, but too weak to see at 250 m (a light loses
strength with the square of the distance). `nukeFlashIntensity` is now 60000 (was 60) and the fire in the cloud has 0.7 of it
(was 0.12). Towers that face the blast glow for about 8 s. The light has no shadows, so it also reaches buildings behind others.
Worst client frame in the 30 s with the blast: 17 and 27 ms.

## 9. Risks

- **Step 1 touches every ray and collision in the game.** It goes first and alone, so a fault is easy to find.
- The bot map bakes again when the number of static bodies changes (`NavGridBakeSystem`). A ruin must keep its body and
  only change the collider.
- A predicting client can hit a wall for a few ticks after the server removed it. This is short, and to check at 100 ms.
- 25 falls in one second, at the same time as the blast effects. Measure the frame time in step 3; the limit in
  section 7 is there for this.
- Baked light on the street and reflections do not change when a building falls. Accepted.

## 10. Speed rules

A whole building costs nothing extra. Measure each step before and after, with the same match and `-testBlast`.

| | Limit (first values) |
|---|---|
| Nothing falls | No measurable change on server or client |
| Server during a blast | 60 ticks/s with 8 bots |
| Client during a blast | No frame more than 5 ms longer than now |

- Falls are collected and the colliders changed in groups, about 10 times a second: 25 falls = about 9 tree rebuilds.
- Cut colliders are made by the setup step, never in a match.
- The shader values are on every building from the start: a hit changes a number, it does not change the entity's layout.
- Ruins draw a simpler LOD. Rubble and dust are pooled effects, not physics bodies.
- **Check in step 1:** the client predicts some ticks again; the static tree must not be rebuilt for each of them.
- If step 1 is too slow: one body for each small group of buildings.

## 11. Decisions (owner agreed, 16 Dec)

| | Question | Answer |
|---|---|---|
| A | After the nuke, do the ruins stay in round 2? | Yes, until the match ends: the city shows what happened. The blast effects still clear |
| B | Can weapons bring down towers? | No, only the nuke |
| C | Does a falling building hurt choppers near it? | Yes, and the pilot who did it gets the kill |
