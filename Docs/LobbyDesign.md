# Match lobby (design, 5 Dec 2026 — built, steps 1-6)

Owner TODO (5 Dec): a lobby screen where the match fills and players can chat while they wait. It must work with the
Matchmaker. Add Relay for friend matches.

Picture: `Docs/References/lobby-figma.png` (owner's Figma frame, 1920 x 1080).

## How it works (recommended)

- **Warm-up on the game server.** The Matchmaker sends players to the Edgegap server as now. The server holds a new
  `Lobby` match phase before the round starts. Players see the lobby screen, chat, and wait. Backfill (plan section 6,
  Phase 3) adds players while the lobby is open.
- The round starts when the lobby is full, or when a countdown ends with at least the minimum players.
- Chat is an RPC to the server; the server sends it to all clients (server is authoritative; rate limit and length
  limit on the server).
- **Relay later:** friend matches without Edgegap (host on a player's PC). Uses the same lobby screen.

## Layout from the Figma frame

| Part | Value |
|---|---|
| Frame | 1920 x 1080, black, faint photo grid at 6 % opacity, green-to-cyan gradient (`#00FF94` → `#00F0FF`) at 7 % |
| Top bar | Tabs HOME, LOADOUTS, MATCHMAKING, SETTINGS (thin wide font, `#00FF94`); active tab has a 6 px green underline; 1 px green line under the bar; yellow pill (`#FFDF6C`) top left |
| Title | "LOBBY", thin wide font, `#00FF94` with a green glow, at (80, 146) |
| Team A | Label "TEAM A", bold wide font, cyan `#00F0FF` with glow, left column x 80-676 |
| Team B | Label "TEAM B", yellow `#FFDF6B`, right column x 1244-1840, mirrored (text right-aligned, avatar on the right) |
| Player card | 594 x 91, fill `#1C2829` (A) / `#292721` (B), 2 px border in the team colour, soft outer glow; small white corner brackets top-left and bottom-right; 6 cards per team, 112 px apart |
| Card content | Round avatar 60 px (2 px ring, team colour at 22 %); name in the bold wide font (team colour); class ("Assault") in body font below; "Lvl. 100" on the far side |
| Centre | Large green "VS" glyph with a green glow (`#00FF94`, 60 %), at the screen centre |
| Corners | Small green deco numbers bottom left and bottom right (same as our HUD deco) |

The 2023 lobby (commits `efe219bc`, `f7d87c11`) had the same layout: left and right profile prefabs, VS image,
Ethnocentric fonts. Its code (`_LegacyNGO~/Networking/LobbyManager.cs`) is a stub; nothing to reuse but the layout.

## To fit our game

- Build in UI Toolkit (no UGUI), with our theme fonts and deco classes.
- Add a **chat panel**; the Figma frame has none. Proposed: under the VS, centre column (x 700-1220), with a text box.
- Add a **countdown / "waiting for players 7/12"** line under the title.
- Empty slots: dim card with "Searching…".
- FFA: one list (or two columns with no team names); TDM: Team A / Team B as drawn.
- Your own card: green border (HUD rule: you are green).
- Avatar: the pilot portrait (Pilots catalog); class: the chassis name; level: profile level.

## Decisions (owner, 5 Dec)

1. ~~Team colours~~ **Decided (owner, 5 Dec):** the game's colours, not the Figma ones: your team blue, enemies red
   (as the HUD and kill feed); your own card green. Use the theme's existing team colour variables.
2. **Decided (owner, 5 Dec): two kinds of lobby.**
   - **Public (matchmade):** waits until it has **4 players on each team** (4 v 4). When full, a short **10 s**
     countdown, then the match. Backfill fills the places of players who leave. The team size is data (mode rules).
     The `tdm` queue today allows 2 teams of 1-4 (`Matchmaker/Tdm.mmq`): it needs a minimum of 4 per team, or backfill
     into the lobby, before this works.
   - **Custom (friends, Relay):** starts when the **creator** presses Start. No wait limit; empty slots stay empty
     The creator adds bots by clicking an empty slot (click a bot slot again to remove it); other players see the
     bot card. Owner, 5 Dec.
   - **Public wait time (owner, 5 Dec): 120 s** from the first player. At the end the match starts with the players
     there; bots fill the empty slots. The timer shows in the lobby. Data (mode rules).
   - **Custom (owner, 5 Dec):** no wait limit. The creator presses Start, then a short countdown (10 s) shows to all,
     then the match starts.
   - **FFA (owner, 5 Dec):** a public FFA lobby waits for **8 players** (same 120 s limit, then bots fill).
3. **Decided (owner, 5 Dec): yes**, players can change their loadout in the lobby (hangar loadouts, the same server
   gate as now). The loadout locks 3 s before the match starts; the last one sent is used.

## Server browser (owner TODO, 5 Dec — not designed)

A list of open servers and custom lobbies to join by hand, next to matchmaking. Needs a list source (Unity Lobby
service queries for custom lobbies; Edgegap deployments are not listed publicly), so it comes with the Relay /
custom-lobby step.

## Build steps

1. **Server lobby phase (built 5 Dec):** `MatchPhase.Lobby`, `LobbyRules` in `MatchRules` (120 s, 10 s when full,
   FFA 8, 4 per team, loadout lock 3 s), `LobbyClock`; `MatchScoreSystem` starts dedicated servers in the lobby
   (`-lobby 0` turns it off; editor and training never have one); no spawns (`ChopperRespawnSystem`) and no bots
   (`ServerBotFillSystem`) until the start, then all spawn together and bots fill. Chat: `LobbyChatSendRpc` →
   `LobbyChatSystem` (120 chars, 1 line/s) → `LobbyChatRpc` to all. Match log phase `lobby`. Tests `LobbyTests`.
2. **Client (built 5 Dec):** lobby model (phase, time, roster from `ScoreRpc`, chat) and the UI Toolkit screen.
3. **Cards (built 5 Dec):** the screen follows the Options terminal colour and screen grid (owner: "match the theme in
   the options"); your card stays green, enemies red, allies blue. Each card shows the display name, the pilot and
   chassis ("PILOT VIPER · SCOUT"), the account level, and a picture: Steam avatar, else the pilot portrait, else the
   pilot's letter. Data: the client sends display name and Steam id at join (`AccountClaim` → `GoInGameRequest`);
   the server keeps `PlayerCard` and sends `PlayerCardRpc` (name, Steam id, pilot, chassis, account XP) on join, on
   change and every 5 s (`PlayerCardSystem`). Avatars: `IAvatarSource` (`NoAvatars` until a Steam source exists:
   Steamworks.NET is not installed, and `LocalIdentity` has no name or Steam id yet).
4. **Loadout (built 5 Dec):** chassis and pilot picker in the lobby (`LobbyLoadout`, unlocked only; saved build or
   stock modules). `LobbyLoadoutRpc` → `LobbyLoadoutSystem` takes it until 3 s before the start and runs the unlock
   gate again.
5. **Matchmaker backfill (written 5 Dec, not deployed):** all queues have `backfillEnabled`. A server starts sooner
   (FFA: 1 player after 10 s; TDM / CTN: 1 team after 10 s, up to 4 per team). The allocator passes the matchmaker's
   backfill ticket as `BACKFILL_TICKET_ID`; `ServerBackfillSystem` approves it every 1 s while the lobby waits (so
   later players join this server, up to 8) and deletes it when the match starts. Uses the server's service account
   token (`CloudProgressClient.TokenAsync`). Needs: deploy the queues and the Cloud Code module, give the service
   account a Matchmaker role if the approval is refused, rebuild and release the server.
6. **Custom games and server browser (built 5 Dec):** Home > CUSTOM GAMES. The browser lists open games
   (`ICustomGameService.ListAsync`, Unity Multiplayer Sessions, type `chopper-custom`; name, map, mode, pilots) with
   REFRESH and JOIN. HOST (name, map, mode) makes the server and client worlds (`LocalSession.CreateHost`, with a
   `CustomLobby` singleton), then a Relay session: the Multiplayer package's Netcode for Entities handler makes the
   drivers and connects the host to itself; joiners make a client world (`LocalSession.CreateClient`) and connect
   through Relay; the map loads from the session's `map` property. Server: `MatchState.Custom` / `CreatorNetworkId`
   (first player), no wait limit until the creator's `LobbyStartRpc` (then 10 s, `LobbyClock.StepCustom`).
   `LobbyBotRpc`: the creator clicks an empty slot to add a bot to that team (`TeamWish`) or a bot's card to remove
   it (`CustomLobbySystem` checks creator, lobby and free slots; `ServerBotFillSystem` makes it; no auto fill).
   Leaving a match leaves the session (the host's leave closes it). Checked in the editor 5 Dec (host, bots on both
   teams, START, countdown, match). Not checked yet: a second PC joining.
