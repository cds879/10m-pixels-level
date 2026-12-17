# Starfall for 10 Million Pixels

A new map with **10 million breakable pixels**. Clear the sky to uncover a rocket, a ringed planet, an observatory and a compass rose.

**[Download Starfall for Windows](https://github.com/cds879/10m-pixels-level/archive/refs/heads/main.zip)** · Right-click the ZIP and choose **Extract All**.

## Play without installing anything extra

If you plan to finish in one session, **the patch is optional**. You only need the Steam game and the extracted **Starfall** folder. If you plan to quit and continue later, apply the [optional patch](#optional-patch) before reloading.

1. Close the game and let Steam Cloud finish syncing.
2. Press **Windows + R**, paste the following path and press **Enter**.

   ```text
   %USERPROFILE%\AppData\LocalLow\BATTLE LAB\10 Million Pixels\save
   ```

3. Pick a slot that doesn't already have a folder. Copy the **Starfall** folder from the extracted download into **save**.
4. Rename the **copy** to **slot1**, **slot2** or **slot3**, whichever is free.
5. Start the game and select that slot. The first load can take a little longer.

For example, if slot 2 is free, you should see `save\slot2\world.dat`. If you see `save\slot2\Starfall\world.dat`, move the files up one level.

**Don't merge folders.** If all slots are occupied, use the script below to back up and replace one. If the save directory is missing, play the game once and exit normally.

## Optional patch

The game uses the original map's artwork when it recounts cleared pixels on reload. That can make hundreds of thousands of cleared pixels appear to be left. A shadow of the original map can also hide the last few pixels, even during a single session. The patch fixes both problems for Starfall and lets a fully cleared save trigger its missed ending.

1. Close the game. Install [Python 3 for Windows](https://www.python.org/downloads/windows/) if needed. No extra packages, Unity or build tools are required.
2. Double-click **Starfall.py** in the extracted folder. Keep **starfall.delta** next to it. If Windows opens a text editor, open Terminal in the extracted folder and run `py Starfall.py`.
3. Choose an option.

| Choose | What happens |
| --- | --- |
| **1** | Install a fresh map. Pick slot 1, 2 or 3. The script asks before replacing an occupied slot and offers the patch afterward. |
| **2** | Apply the patch only. **Choose this if you already copied the map or started playing.** Your progress stays intact. |
| **3** | Undo the DLL patch. Your save files stay intact. |

If the script asks where the game is installed, right-click **10 Million Pixels** in Steam, choose **Manage → Browse local files**, and copy the folder path from File Explorer.

## Backups and updates

Option 1 requires you to type **RESET** to replace an occupied slot. The script saves the old folder under `%USERPROFILE%\StarfallBackups`. To recover it, close the game, move the current slot folder somewhere safe and copy the backed-up slot folder into **save**.

The patch uses a small binary difference file to update your own copy of `Assembly-CSharp.dll`. It checks the original, patch and result before replacing anything. It keeps the original next to the DLL with the suffix `.starfall-original`. No game DLLs are distributed.

If Steam updates the game, the patch may need updating too. If the script reports an unsupported version, don't force it. You can still play the map in one session. If you need to restore the original game files without a backup, Steam's **Verify integrity of game files** can also remove other mods.

---

Starfall is an unofficial community project. This project was made purely with ChatGPT Astra Light. ChatGPT generated the name **Starfall** and the complete layout of the custom map.
