# First playtest — checklist

2–4 people, Windows client builds, Edgegap server, city map. Fill in one sheet per session.

Planned for 2027 (owner, 16 Dec 2026). Ready now (17 Dec): server `0.1.19` (Edgegap version `0.1.3`) and the protected client
(IL2CPP, setup window "playtest" build) `Builds/AirwingNitro_Playtest_c6d62191.zip`. It is on the password-protected page
`elliotbirch.itch.io/airwing-nitro-playtest` (butler channel `windows`). Give testers only this build. If the network code changes before the playtest, build and release both
again from one commit. Public itch.io page, no download (`elliotbirch.itch.io/airwing-nitro`): `Tools/ItchPage` makes the pictures (`render.ps1`)
and the text and preview (`build_page.py`) in `Builds/ItchPage`. The zip is over itch.io's 1 GB browser limit: upload it with butler.

## Before

- [ ] Client built from current code (Setup window → "Build Windows client (test)"), zipped, sent.
- [ ] Server built from the same commit and released: `Tools/Edgegap/release.ps1 -Version <new> -InPlace 0.1.3` (the account is at its version limit).
- [ ] No old Edgegap deployment running (the plan allows one): `Tools/Edgegap/fetch-logs.ps1` says "no running deployment".
- [ ] Allocator up (development or production) and the client points at it.
- [ ] Each tester: `AirwingNitro.exe -loadLog -logFile playtest.log`. Collect the logs after.
- [ ] Note the commit, map and number of players.

**Try before the session (needs a second PC, a gamepad or a slower PC):**

- [ ] Second PC: join a custom game, INVITE and JOIN PARTY, a party on one team in Team Deathmatch.
- [ ] A real gamepad: menus, chassis bay, flight, key settings.
- [ ] A slower PC: frames per second in a city fight (the development PC tells you nothing here).

## Judge (score 1–5, plus one line why)

**Balance**
- Weapons: time to kill, magazine sizes, which weapon everyone picks.
- Missiles, flares and locks against people (not bots): fair? Too strong? Do flares pull locks and missiles?
- Repair drone: 40 % in 6 s, 30 s reload. Too strong in a duel?
- Chassis: is one clearly best?
- Flak Turret (Assault class, fires by itself): is it fair to be shot by it? It hits far more often than aimed guns, so its accuracy and damage were cut on 16 Dec.
- Mobile AA trucks (Capture the Nuke): do people see them, and can they get past them?

**Feel**
- Turn weight per chassis; hover and speed control.
- Hits on other players: do they register where you aimed? Hit sounds and markers clear?
- Crashes into buildings and the ground: fair or frustrating?

**Hitches and network**
- Rubber-banding, snaps, stalls (write the time).
- Joining, the load screen, leaving, a lost connection.
- Late join: one tester searches 30 s after the others, while the lobby waits; they must land in the same lobby (worked 12 Dec with test clients).
- Server load: `[Load]` lines (`Tools/Edgegap/fetch-logs.ps1`): ticks/s, sim % of the tick budget, worst frame, hitches. The server has 0.5 vCPU.

**Map flow**
- Where do fights happen? Dead areas nobody visits?
- Spawns: too close to enemies or walls? (Editor check 17 Nov: all respawns 150 m+ from the nearest chopper.)
- Can you find enemies? Too much or too little cover?

**Progression (step 4, only testable on Edgegap)**
- After the match: results screen XP matches the popups; restart the client and check that level and XP stayed (Cloud Save write).

## After

- [ ] Top 3 problems, top 3 good things.
- [ ] Server log has `[Progress] Match end: N player record(s) sent to Cloud Save`.
- [ ] Capture the Nuke (open to players since 13 Dec): did people understand it without help?
- [ ] Check the Edgegap dashboard: no deployment left running (stop it by hand if one is).
