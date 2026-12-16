# Spectators: watch a live match

Owner, 16 Dec 2026: show matches on the home screen that people can watch. It also helps with tests.

**Status:** step 1 done (`-spectate` test window, 16 Dec). Steps 2 to 4 not started.

## How it works

- A spectator is a normal client that joins with `GoInGameRequest.Observe`. The server marks the connection `Observer` and gives it
  no `PlayerId`. Teams, scores, bots, XP and the chopper spawn all count `PlayerId`, so a spectator does not change the match.
- It takes no player slot, and it does not keep an empty server running. The server takes 4 spectators at most
  (`ObserverRules.MaxObservers`), because each one costs one more data stream.
- The server already sends every object to every client, so a spectator can look at anything.
- `ObserverDirector` picks the subject and changes it every 12 s. `ObserverCameraSystem` circles it.

## Test window

`./Tools/MpTest/local-match.ps1 -Clients 1 -Hidden -Spectate vehicles` (or `all`), or any client with
`-join IP:PORT -spectate [-watch vehicles]`. Left and right arrow: other subject. Space: change by itself on or off. V: vehicles only.
A bot match needs at least one player connection: bots fill only for players.

## Steps

| Step | Work | Needs |
|---|---|---|
| 1. Test window | Done. Local server, City04: 60 ticks/s, 0 exceptions | - |
| 2. Good to watch | Spectator HUD (score, time, player name and health, key hints) in place of the cockpit HUD; follow view behind a chopper; a director that goes to the action (nuke carrier, fights, kills); other subject when a wall is in the way | HUD files free |
| 3. Live list on the home screen | "LIVE NOW" panel: map, mode, score, time, players, WATCH button. Each server writes its state to the cloud every 15 s; a Cloud Code function gives the list (and only then the address) | Cloud Code deploy, new server release |
| 4. Live picture behind the home menu | The home screen's background shows a real match when there is one, else the present flyover | Steps 2 and 3 |

## Decisions for the owner

- **Cheating:** a spectator sees both teams and can tell a friend. Choices: (a) no limit for now, (b) custom games only, (c) a delay of
  about 30 s. A delay needs a second data path and is much more work. Recommended: (a) for the playtest; look at it again before launch.
- **Who can be watched:** recommended: public matches always; custom games only when the creator allows it.
- **Empty list:** with few players there is often no live match. The panel then stays hidden. A server only for a bot show match costs
  hosting time, and the plan allows 1 active server, so it would block real matches.
