# Source assets

Moved from `CLAUDE.md` on 16 Dec 2026.

## Source assets (git-ignored — not in the repo)

These folders are excluded from version control and must be obtained separately. A fresh clone has **no audio**.

| Folder | Size | Used for |
|---|---|---|
| `Assets/ThirdParty/Audio/Gun & Explosion Sounds` | 230 MB, 540 clips | Default input for the cyberpunk audio tool |
| `Assets/ThirdParty/Audio/Ultimate SFX Bundle - HD Remaster` | 1.0 GB | Available SFX library |
| `Assets/ThirdParty/Audio/Colossal Game Music Collection` | 653 MB | Available music library |
| `Assets/ThirdParty/Audio/Total Music Collection` | 710 MB | Available music library (untracked from the index, still on disk) |
| `Assets/ThirdParty/NatureManufacture` | 299 MB | Fire and Smoke Particles (Asset Store) with its URP support pack imported. The chopper explosion layers use it; without it the wreck blast is only the missile-impact flash |
| `Assets/ThirdParty/_DLNK` | 1.7 GB | DLNK "Neon props - Ads" (Asset Store). Files ignored, folders not: bring in single items with `!` lines in `.gitignore` (file + `.meta`) |
| `Packages/com.occasoftware.buto` | 192 MB | Buto volumetric fog (embedded package). Optional: `Chopper.Presentation.Buto` compiles only with it (`BUTO_PRESENT`); Setup step 9 adds its render feature |

Music used by the game lives in `Assets/Chopper/Audio/Music` and is stored with **Git LFS** (run `git lfs install` before cloning). Processed SFX are in `Assets/Chopper/Audio/SFX` (plain git).

`Assets/Chopper/TempPreview/` is also ignored — it is scratch output from the audio tool, rewritten on each preview.

The audio tool reads from these bundles, so on a fresh clone its file list is empty until they are restored.
