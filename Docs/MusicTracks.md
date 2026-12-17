# Music tracks made for Airwing Nitro

Updated 17 Dec 2026. This list tracks the songs that we make in Musio Studio. Pack music is not in this list.
Update it when a song changes status.

**Status words:** Idea → Made (in Musio) → Approved (owner) → Exported → In game.

## Made

| Song | Length | Tempo, key | Use in the game (proposed) | Status |
|---|---|---|---|---|
| Payload | 3:13 | 96 bpm, F# minor | Capture the Nuke, while a chopper carries the nuke | Approved 17 Dec ("sounds cool"). Not exported. |
| Street Fight | 3:03 | 90 / 180 bpm, D minor | Match playlist. Made in the style of "Heavy Riff 1" | Made. Changed after feedback (three dense parts thinner, fake guitar squeals replaced with recorded steel). Owner check of the last version: open. Not exported. |
| Neon Knives (Crunch) | 3:05 | 100 bpm, E minor | Match playlist | Approved ("much better"). Export is old: export again. |
| Iron Litany (Crunch) | 2:47 | 130 bpm, D minor | Match playlist | Approved ("much better"). Export is old: export again. |
| Redline Seance (Crunch) | 2:43 | 145 bpm, B minor | Match playlist | Approved ("much better"). Export is old: export again. |
| Drowned Cathedral (Crunch) | 3:19 | 90 bpm, C minor | Match playlist | Approved ("much better"). Export is old: export again. |

**Do not use:**
- Carousel of Knives (both versions): too much like a circus (owner). Neon Knives replaced it.
- The versions without "(Crunch)" in the name: too clean (owner).

**Exports are out of date (17 Dec):** the files in the `Exports` folder are from before the abrupt cuts were fixed. Do not put them in the game. Export the six songs again first.

## To make

| No. | Song | Where it plays | Idea | Status |
|---|---|---|---|---|
| 1 | Satan's Cauldron | Map: Satan's Cauldron (volcano) | Slow doom. Molten bass, low choir, anvil hits, distant rumbles. | Idea |
| 2 | New Wreck City | Map: New Wreck City (desert basin) | Dusty industrial stomp. Scrap-metal drums, rusted bass, a lonely bent lead. | Idea |
| 3 | Rotor Wash | Free For All and Team Deathmatch | Pure speed. Thrash drums chopped like rotor blades, a climbing bass line like "Heavy Riff 1" at 20 s. | Idea |
| 4 | Night Stalker | Hangar | Cold, quiet, low. It can loop for a long time. | Idea |
| 5 | Spool Up | Find Match, through loading | One engine pulse that gets tighter and does not release. | Idea |
| 6 | Short cues: victory, defeat, nuke armed, nuke blast | Match events | One shared motif. The blast cue fits the 16 s round-over phase. | Idea |

## Put a song in the game

- **Ready now:** `Assets/Chopper/Data/Audio/MusicLibrary.asset` has a menu track, a Find Match queue track and one shuffled match playlist. The playlist songs, Night Stalker and Spool Up can go there.
- **Needs code:** a different song for each map, a different song for each mode, music that changes when a chopper carries the nuke, and the short cues.
- Payload is one finished song. Music that follows the nuke needs separate layers also.

## Where the files are

- Songs: `C:\Users\User\Music\Musio Studio\Songs`. Their names start with "Darksynth". Exports: the `Exports` folder next to it.
- How to make a song: skills `musio-darksynth` and `musio-darksynth-styling`, in `C:\Users\User\.agents\skills`. Copy in the private repo `claude-mods`, branch `add-musio-skills`.

## What the owner wants

- Crunchy, rugged, dark, gritty cyberpunk with metal. The bass leads.
- Space between hits. No wall of sound.
- Smooth joins. No abrupt cuts.
- Real recorded sounds. No fake guitars, voices or screams.
