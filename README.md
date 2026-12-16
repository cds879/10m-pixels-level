# Starfall for 10 Million Pixels

Explore an original map with **10,000,000 breakable pixels**. Start in a compass rose and uncover a rocket, a ringed planet, an observatory and constellations as you clear the terrain. The white drawings stay behind. Openings in the outlines let balls pass through.

This community project builds the map locally and patches your own Steam installation. **No Unity Editor or Unity Hub required.** The Python installer offers slots 1, 2 and 3. It uses a small C# helper for the game code changes. No game assemblies, original game graphics, player saves or prebuilt executables are included.

**Already playing Starfall? Choose 2 (Repair DLL only).** Option 1 creates a new world and resets progress in the selected slot. Repair preserves your saves, including a world where the last pixel is gone but the counter still shows hundreds of thousands.

## Before you start

1. Install the Windows Steam edition of 10 Million Pixels and launch it at least once. For the default save path, play and exit a game so the save directory exists.
2. Quit the game completely. Let Steam Cloud finish syncing. Make an independent copy of the entire save directory outside Steam. The installer also backs up an occupied slot before replacing it.
3. [Download the source ZIP](https://github.com/cds879/10m-pixels-level/archive/refs/heads/main.zip), extract it and open a terminal in the directory containing `install.py`. Review the scripts before running them. Use your ordinary user account.
4. Install 64-bit [Python](https://www.python.org/downloads/) 3.11 or 3.12 and the helper prerequisites below. The game itself supplies its Unity runtime.

### Windows

Install the [.NET 8 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/8.0), including the runtime. The helper restores Mono.Cecil from NuGet when built. Internet access is needed for dependencies.

Run in Command Prompt from the extracted folder.

```bat
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe install.py
```

### macOS with CrossOver

Use the Windows game in a Steam bottle. Run the installer in macOS Terminal, outside the bottle. Install either [Mono MDK](https://www.mono-project.com/download/stable/) with Mono.Cecil 0.11 in its system GAC or the .NET 8 SDK. The installer prefers Mono if present.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python install.py
```

For later runs repeat only the last line for your platform. NumPy and Pillow are for generating and checking maps. DLL repair and restore use Python's standard library and the local C# toolchain.

## Choose an action

| Option | Effect |
| --- | --- |
| 1. New Starfall | Choose a slot. Generate and verify a fresh map, install the DLL fix, back up the chosen slot if occupied, then replace it. |
| 2. Repair DLL only | Apply the fixes to an existing Starfall installation. No save files are written by this action. |
| 3. Restore DLL | Restore the verified original DLL. Existing maps and saves remain on disk. |
| 4. Restore slot backup | Choose a slot and one of its local backups. The current slot is backed up before restoration. This leaves the DLL alone. |

The installer prints the resolved paths. For options 1 and 4, check the occupied slots, enter a number, then type the exact slot name such as `slot2`. Press Enter at the selection prompt to cancel. After success, start the game and select that slot. The first load processes **12,996 chunks**, so allow extra time. If the game offers only a new game, exit and check the paths and Steam Cloud before proceeding.

### Non-default paths

Use `--game` for the folder **containing** `10 Million Pixels_Data`. Use `--save` for the **parent** of the numbered slots. Either option may be supplied independently on Windows or macOS. Quote paths with spaces.

```bat
.venv\Scripts\python.exe install.py --game "D:\SteamLibrary\steamapps\common\10 Million Pixels" --save "%USERPROFILE%\AppData\LocalLow\BATTLE LAB\10 Million Pixels\save"
```

Windows defaults to Steam under Program Files (x86) and the user save path shown above. On macOS the default bottle root is `~/Library/Application Support/CrossOver/Bottles/Steam/drive_c`. For a different bottle, substitute its name here.

```sh
drive="$HOME/Library/Application Support/CrossOver/Bottles/MyBottle/drive_c"
.venv/bin/python install.py \
  --game "$drive/Program Files (x86)/Steam/steamapps/common/10 Million Pixels" \
  --save "$drive/users/crossover/AppData/LocalLow/BATTLE LAB/10 Million Pixels/save"
```

## How it works

### Map generation

[starfall.py](starfall.py) draws original geometric artwork with Pillow. A rounded boundary expands until the playable area contains exactly ten million tiles, excluding permanent walls. A four-direction flood fill closes isolated pockets and the generator rebalances the count. It checks connectivity again with an 11-by-11 square clearance test. This is a geometric test. Actual ball trajectories depend on in-game physics.

Terrain health increases outward with wavy bands. The generator places 269 upgrade pickups, 80 silver-ball rewards and 15 individually numbered silver pixels. Each replaces one breakable tile. The spawn stays solid for the game's opening animation. The game clears the starting pocket and supplies the first currency.

The map ships with no fixed gold coordinates. A flag in world.dat asks the game to pick a location on first load. The inner terrain uses lower tile types to encourage placement farther away. The game controls the final choice and saves it. Reloading the same world does not reroll gold.

### Save format and validation

The generator writes a 3,648 × 3,648 tile square centered in the game's 6,400 × 6,400 coordinate system. The saved square includes solid outer padding. The rest of the coordinate system stays outside the intended play area.

| File | Contents |
| --- | --- |
| `world.dat` | Version, world size, noise offset, seed and initial gold state |
| `worldLayout.dat` | Layout version and upgrade counts |
| `region_X_Y.dat` | An 8 × 8 index of chunks, each containing 32 × 32 tiles |

A region begins with REGN, version 1 and width 8. Its 64 entries each store offset, byte count and compression flag as little-endian 32-bit integers. The generator writes raw DEFLATE payloads. Tiles use 14 bytes each in Python struct format `<iiBiB` for type, health or collectible ID, visibility flag, visibility level and collider flag. The compiler flips image Y and writes X-major tile order. [install.py](install.py) reads the output back, checks coverage and validates tile and pickup counts before modifying the game.

### Why a DLL patch is needed

The stock game checks its own artwork when recounting mined tiles on load. A cleared custom tile behind that artwork can be excluded. In one completed Starfall run the counter still showed 818,793. A separate late-game fade can draw the original silhouette over custom terrain.

[Patch.cs](patch/Patch.cs) uses Mono.Cecil to edit the installed `10 Million Pixels_Data/Managed/Assembly-CSharp.dll` locally. It verifies the original SHA-256 before writing and uses a temporary file and a rollback copy. The supported original hash is

```text
b9043c2f3fb4038cef23176476039be1503d3796b5bc68c3a91506668b4fe087
```

The modified DLL loads for all slots. The fixes run only in an active game outside the main menu with Starfall's seed 761231, noise offset 4242.5 and layout count 269. Another map reusing this combination would also match.

- The recount ignores the stock artwork filter and counts mined tiles in the loaded world.
- The endgame overlay uses zero opacity for Starfall. This package does not replace level0.
- After loading, a corrected count of 10,000,000 out of 10,000,000 with no recorded ending triggers the normal completion notification. An unfinished world or one with a recorded ending skips this step. The game uses its current timer. A historical finish time cannot be recovered from a missed event.

### Recovery and limits

- Slot backups are under `StarfallBackups` in your home folder, organized by timestamp and slot. The installer compares file hashes, stages the replacement beside the save directory and refuses a slot that changed during generation. Keep the game closed to avoid races. A slot failure after patching can leave the DLL fix installed. Option 3 restores it.
- The local DLL backup is `Assembly-CSharp.dll.starfall-original` beside the installed assembly. Keep it private. Restore before updating when possible. Steam updates or file verification can undo the patch. Never copy an older DLL over a newer build or bypass the hash check.
- If the tool rejects a build, leave the game files intact. Report the game version, OS and original DLL hash. Do not upload the DLL, saves or local build output. For a missing backup, Steam's installed-file verification can restore stock files and may undo other mods.
- Steam Cloud can synchronize replacement saves. Inspect any sync conflict carefully. This utility does not manage cloud history or merge saves.
- Tested on macOS with CrossOver, Python 3.12 and Mono. The Windows and .NET fallback paths need real-world testing. The ending notification has been exercised in an isolated test harness. In-game confirmation is still pending.

## Development and editor roadmap

Run `python -m unittest -v` from an activated virtual environment for offline map, backup, cancellation and recovery tests. Run `python starfall.py new-folder` to generate a clean save in a new directory without touching Steam. The tests use temporary directories and do not exercise a real game DLL.

1. **Separate the save codec.** Extract region reading and writing into a library. Add round-trip tests for chunk boundaries, all tile types, partial regions and asymmetric landmarks that catch flipped axes.
2. **Define an editable project.** Store original artwork, terrain rules, spawn, tagged pickups, a seed and a format version in a JSON project. Keep progress in exported saves separate. Replace the fixed Starfall signature with an explicit registry of supported custom worlds before exporting unrelated maps.
3. **Build a read-only viewer first.** Render chunks on demand with pan, zoom, coordinates, a minimap and toggles for terrain, walls, pickups and cleared tiles. Compare a decoded export against the project preview.
4. **Add drawing tools.** Start with brush, eraser, lines, symmetry, undo and redo. Add image import, white-wall thresholds, pickup painting, health gradients and a live breakable count.
5. **Validate before export.** Highlight inaccessible pockets, inadequate openings, duplicate silver IDs and blocked spawn areas. Require exact tile totals and a successful decode. Export to a new folder first, then reuse the installer for slot selection and backups.

This is an unofficial community tool. Use your own legally installed copy. Share this repository link instead of the patched files.
