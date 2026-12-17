# Spectators: watch a live match

Owner, 16 Dec 2026: show matches on the home screen that people can watch. It also helps with tests.

**Status:** steps 1 to 3 released (server 0.1.17). Step 5 built 17 Dec 2026 (client only, works with server 0.1.19), not released. Step 4 not started.

## How it works

- A spectator is a normal client that joins with `GoInGameRequest.Observe`. The server marks the connection `Observer` and gives it
  no `PlayerId`. Teams, scores, bots, XP and the chopper spawn all count `PlayerId`, so a spectator does not change the match.
- It takes no player slot, and it does not keep an empty server running. The server takes 4 spectators at most
  (`ObserverRules.MaxObservers`), because each one costs one more data stream.
- The server already sends every object to every client, so a spectator can look at anything.
- `ObserverDirector` picks the subject. `ObserverCameraSystem` films it and fills `SpectatorHudModel`; `SpectatorView` shows it.

## Test window

`./Tools/MpTest/local-match.ps1 -Clients 1 -Hidden -Spectate vehicles` (or `all`), or any client with
`-join IP:PORT -spectate [-watch vehicles]`. Left and right arrow: other subject. Space: change by itself on or off. V: vehicles only. F: follow or circle.
A bot match needs at least one player connection: bots fill only for players.

## Steps

| Step | Work | Needs |
|---|---|---|
| 1. Test window | Done. Local server, City04: 60 ticks/s, 0 exceptions | - |
| 2. Good to watch | Done. Bar with team, name, health, "has the nuke" and keys; follow view; the camera goes to the nuke carrier, then hits, then shots (5 s minimum, 12 s maximum); it climbs over walls. City04, 4 min: 60 ticks/s, 0 exceptions. Left: bigger score, dark choppers at night | - |
| 3. Live list on the home screen | "LIVE NOW" panel: map, mode, score, time, players, WATCH button. Each server writes its state to the cloud every 15 s; a Cloud Code function gives the list (and only then the address) | Cloud Code deploy, new server release |
| 5. More views (owner, 16 Dec). **Built 17 Dec** | Free camera, cockpit view of the pilot in view, free rotation round the subject with the mouse or stick | Step 2 |
| 4. Live picture behind the home menu | The home screen's background shows a real match when there is one, else the present flyover | Steps 2 and 3 |

## Decisions (owner, 16 Dec 2026)

- **What they see:** everything, live, for the playtest. They can tell a friend where the enemies are, so look at it again before launch
  (a delay of about 30 s needs a second data path).
- **Who can be watched:** all public matches; custom games only when the creator allows it.
  Custom games run on a player's PC through Unity Relay, not on our servers, so the list below cannot show them. They need their
  own path (a spectator joins the session), after the public list works.
- **No live match:** the list stays hidden. No bot show match: the plan allows 1 active server, so it would block real matches.

## Live list (step 3)

- `CloudCode/ChopperAllocator/Project/LiveMatches.cs`: `Live_Report` and `Live_End` (game server only), `Live_List` and
  `Live_Watch` (signed-in player). Private shared data in Cloud Save, id `live-matches`, one item per match.
- The list has no addresses: `Live_Watch` gives the address of one match. A match with no report for 50 s leaves the list.
- Server: `Presentation/Profile/ServerLiveReport.cs` reports every 15 s while a match runs with at least one person, and ends the entry
  after it. It needs the service account, the match id and Edgegap's `ARBITRIUM_PUBLIC_IP` and `ARBITRIUM_PORT_GAMEPORT_EXTERNAL`
  (names not checked on a real deployment: the server log says `[Live]` either way).
- Home screen: `LiveMatchService.cs`, `LiveMatchesModel.cs`, `LivePanel.cs`. It asks every 15 s while the main page shows, 3 rows at
  most, hidden when empty. WATCH joins with `LocalSession.Join(observe: true)`.
- Left: deploy the module, release server and client together, test with a real match (also WATCH on a match that just ended).

## Views (step 5)

- `ObserverView`: follow, cockpit, free. The camera key (C, pad north) goes through them. Keys and pad buttons: `InputPrompts` ("Watch..."), read in `ObserverCameraSystem.ReadInput`.
- **Look round:** the mouse or right stick turns the view in all three; the wheel sets the distance. Follow: the viewer's angle stays until F. While the viewer looks about, the automatic camera does not cut for 5 s.
- **Cockpit:** the camera sits at the pilot's eye, with the cockpit model of their chassis and their hull hidden. `PresentationContext.CockpitChopper` says which chopper that is: your own, or the watched one. The instrument screens are dark: the server's HUD data is only for your own chopper. A ground vehicle has no seat: the view follows it.
- **Free:** W A S D, Q / E down and up, shift = 3 times faster, wheel = speed (5 to 250 m/s). Walls and the ground stop it; it stays within 250 m of the combat area. Left / right goes to another pilot.
- The rig knows that it only watches (`ChopperCameraRig.WatchKind`). Before, a spectator with the cockpit as saved view heard the match muffled, as from inside.
