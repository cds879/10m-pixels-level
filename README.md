# Starfall for 10 Million Pixels

A new map with **10 million breakable pixels**. Clear the sky to uncover a rocket, a ringed planet, an observatory and a compass rose.

**[Download Starfall for Windows](https://github.com/cds879/10m-pixels-level/archive/refs/heads/main.zip)** · Right-click the ZIP and choose **Extract All**.

![Early Starfall gameplay with four ball types and glowing pickups around the starting area](previews/gameplay.webp)

**Starfall — Early gameplay**<br>
*12,225 of 10,000,000 pixels cleared. Discover hidden artwork as you progress.*

<details>
<summary>Spoiler — Reveal Full Map</summary>

![Full Starfall map showing the compass rose and surrounding celestial artwork](previews/full-map.png)

</details>

Want to build or customize the map? The [optional level generator](#optional-level-generator) is included in the ZIP. Players can skip it.

## Choose how to install the map

Close the game and let Steam Cloud finish syncing. **Choose just one method.**

- **[Use the Python installer](#install-with-python)** to pick a save slot and let the script copy the map for you. It backs up an occupied slot before replacing it.
- **[Copy the map manually](#install-manually)** using File Explorer. No Python required.

Both methods work without the [optional patch](#optional-patch). If you plan to play across multiple sessions, apply the patch before reloading Starfall.

## Install with Python

1. Install [Python 3 for Windows](https://www.python.org/downloads/windows/) if needed. No extra packages are required.
2. Double-click **Starfall.py** in the extracted folder. If Windows opens a text editor, open Terminal in that folder and run `py Starfall.py`.
3. Choose **1 — Install a new map**. The installer shows which slots are empty.
4. Enter **1**, **2** or **3** to select your save slot. If it’s occupied, type **RESET** only if you want to back up and replace that save.
5. When you see **Starfall installed**, the map is ready. Press **Enter** to skip the patch or type **Y** to apply it.
6. Start the game and select your chosen slot.

**Already playing Starfall?** Choose **2** at the main menu to apply the patch without resetting your progress.

## Install manually

1. Press **Windows + R**, paste the following path and press **Enter**.

   ```text
   %USERPROFILE%\AppData\LocalLow\BATTLE LAB\10 Million Pixels\save
   ```

2. Pick a slot that doesn't already have a folder. Copy the **Starfall** folder from the extracted download into **save**.
3. Rename the **copy** to **slot1**, **slot2** or **slot3**, whichever is free.
4. Start the game and select that slot. The first load can take a little longer.

For example, if slot 2 is free, you should see `save\slot2\world.dat`. If you see `save\slot2\Starfall\world.dat`, move the files up one level.

**Don't merge folders.** If all slots are occupied, use the [Python installer](#install-with-python) to back up and replace one. If the save directory is missing, play the game once and exit normally.

## Optional patch

The game uses the original map's artwork when it recounts cleared pixels on reload. That can make hundreds of thousands of cleared pixels appear to be left. A shadow of the original map can also hide the last few pixels, even during a single session. The patch fixes both problems for Starfall and lets a fully cleared save trigger its missed ending.

To patch an existing map, close the game and run **Starfall.py** with **starfall.delta** beside it. Choose **2** to apply the patch or **3** to undo it. Both options leave your save files intact.

If the script asks where the game is installed, right-click **10 Million Pixels** in Steam, choose **Manage → Browse local files**, and copy the folder path from File Explorer.

## Backups and updates

Option 1 requires you to type **RESET** to replace an occupied slot. The script saves the old folder under `%USERPROFILE%\StarfallBackups`. To recover it, close the game, move the current slot folder somewhere safe and copy the backed-up slot folder into **save**.

The patch uses a small binary difference file to update your own copy of `Assembly-CSharp.dll`. It checks the original, patch and result before replacing anything. It keeps the original next to the DLL with the suffix `.starfall-original`. No game DLLs are distributed.

If Steam updates the game, the patch may need updating too. If the script reports an unsupported version, don't force it. You can still play the map in one session. If you need to restore the original game files without a backup, Steam's **Verify integrity of game files** can also remove other mods.

## Optional level generator

The [original Starfall generator](generator/generate.py) builds the same layout each time. To design a different level, edit a copy of the script or use the [AI prompt below](#create-your-own-level-with-ai). Only the generator needs NumPy and Pillow. The installer still runs with Python alone.

Install Python 3.12 for Windows. Open Terminal in the extracted folder containing **Starfall.py** and run these commands one at a time.

```powershell
py -3.12 -m pip install -r generator\requirements.txt
py -3.12 generator\generate.py MyStarfall
```

The script checks the pixel count and whether the playable area connects to the starting point. It writes the map to a new **MyStarfall** folder and leaves your saves alone. Choose a new folder name each time.

To play your build, follow [Install manually](#install-manually) using **MyStarfall** in place of **Starfall**. Use an empty slot. The automatic installer verifies the bundled map and rejects modified files.

## Create your own level with AI

Copy this prompt into ChatGPT or another AI that can run Python and return files. Replace the bracketed text with your idea. If the AI can't open the link, download the [original map generator](generator/generate.py) and attach it to your chat. The generator uses NumPy and Pillow. Players only need the finished map folder.

```text
Build a playable, original level for the Steam game 10 Million Pixels.

Theme: [an underwater city with a lighthouse, a giant octopus, a shipwreck and coral gardens]
Difficulty: [easy near spawn, with tougher terrain toward the edges]

Use this Python level generator as your starting point:
https://github.com/cds879/10m-pixels-level/blob/main/generator/generate.py

Give the map a name and design a new layout around my theme. Draw the artwork
with permanent white pixels so it remains visible after clearing. Give every
enclosed shape at least one wide opening so balls can reach the inside.

Keep the generator's save format, world metadata and solid starting area so
the game runs its opening sequence. Include exactly 10,000,000 breakable pixels,
excluding permanent walls. Preserve the 269 upgrade pickups, 80 silver-ball
rewards and 15 uniquely numbered silver pixels. Put several silver pixels near
spawn and leave gold placement to the game on first load.

Run the generator in a new folder. Check connectivity from spawn, including
the 11-by-11 clearance test. Read the saved regions back, verify the tile and
pickup counts, and fix any failures. Tell me which tests you actually ran.

Return a ZIP with the ready-to-copy map folder, a full-map preview that hides
pickup locations, the editable Python generator and Windows installation steps.
Leave my existing saves and game files untouched.
```

**Install your custom map manually.** Follow [Install manually](#install-manually) using your new map folder in place of **Starfall**. The Python installer's option 1 checks for the exact Starfall files and will reject a different layout. The optional patch recognizes Starfall's world settings, so changing those settings may prevent it from working.

---

Starfall is an unofficial community project. This project was made purely with ChatGPT Astra Light. ChatGPT generated the name **Starfall** and the complete layout of the custom map.
