"""Interactive installer. No game binaries or incoming game saves required."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib

HERE = Path(__file__).resolve().parent
GAME = "10 Million Pixels"
BACKUPS = Path.home() / "StarfallBackups"
DLL = "Assembly-CSharp.dll"
WORLD = struct.pack("<iifii", 2, 6400, 4242.5, 761231, -1)
LAYOUT = struct.pack("<iii", 1, 269, 0)


def paths():
    if sys.platform == "darwin":
        drive = Path.home() / "Library/Application Support/CrossOver/Bottles/Steam/drive_c"
        steam = drive / "Program Files (x86)/Steam"
        user = drive / "users/crossover"
    elif sys.platform == "win32":
        steam = Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Steam"
        user = Path.home()
    else:
        raise ValueError("Supply both --game and --save for a custom environment")
    return steam / "steamapps/common" / GAME, user / "AppData/LocalLow/BATTLE LAB" / GAME / "save"


def patch(managed, action):
    """Build the helper locally. Do not write build files inside the game."""
    if not (managed / DLL).is_file():
        raise ValueError("Managed DLL not found. Pass --game with the game folder.")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        mono = Path("/Library/Frameworks/Mono.framework/Versions/Current")
        libs = sorted(mono.glob("lib/mono/gac/Mono.Cecil/0.11*/Mono.Cecil.dll"))
        if sys.platform == "darwin" and libs:
            exe = tmp / "Patch.exe"
            subprocess.run([mono / "Commands/mcs", "-r:" + str(libs[-1]),
                            "-out:" + str(exe), HERE / "patch/Patch.cs"], check=True)
            command = [mono / "Commands/mono", exe]
        elif shutil.which("dotnet"):
            for name in ("Starfall.csproj", "Patch.cs"):
                shutil.copy2(HERE / "patch" / name, tmp / name)
            command = ["dotnet", "run", "--project", tmp / "Starfall.csproj", "--"]
        else:
            raise ValueError("Install the .NET 8 SDK or Mono MDK on Mac. See README.")
        subprocess.run(command + [action, managed], check=True)


def validate(folder):
    """Decode all generated chunks before allowing a slot change."""
    import numpy as np
    if (folder / "world.dat").read_bytes() != WORLD or (folder / "worldLayout.dat").read_bytes() != LAYOUT:
        raise ValueError("Unexpected map metadata")
    chunks, ids = set(), []
    total = upgrades = balls = 0
    for path in folder.glob("region_*.dat"):
        rx, ry = map(int, path.stem.split("_")[1:])
        data = path.read_bytes()
        if data[:12] != struct.pack("<4sii", b"REGN", 1, 8) or len(data) < 780:
            raise ValueError("Invalid header")
        for index, (off, size, flag) in enumerate(struct.iter_unpack("<III", data[12:780])):
            if not size:
                continue
            key = (rx*8 + index//8, ry*8 + index%8)
            if key in chunks or flag != 1 or off < 780 or off+size > len(data):
                raise ValueError("Invalid chunk")
            chunks.add(key)
            raw = zlib.decompress(data[off:off+size], -15)
            if len(raw) != 14336:
                raise ValueError("Invalid tile payload")
            kind = np.ndarray(1024, "<i4", raw, 0, (14,))
            hp = np.ndarray(1024, "<i4", raw, 4, (14,))
            if not np.isin(kind, [*range(1, 19), 600, 700, 1000, 54321]).all() or (hp < 1).any():
                raise ValueError("Invalid tile type or health")
            total += int((kind != 1000).sum())
            upgrades += int((kind == 700).sum())
            balls += int((kind == 600).sum())
            ids.extend(hp[kind == 54321])
    if chunks != {(i, j) for i in range(43, 157) for j in range(43, 157)}:
        raise ValueError("Incomplete coverage")
    if (total, upgrades, balls) != (10000000, 269, 80) or sorted(ids) != list(range(1,16)):
        raise ValueError("Tile or pickup totals failed validation")
    print("Verified 10,000,000 breakable tiles, 269 upgrades, 80 ball rewards and 15 silver pixels.")


def safe_tree(root):
    if not root.is_dir() or root.is_symlink() or any(
        p.is_symlink() or getattr(p, "is_junction", lambda: False)() or not (p.is_file() or p.is_dir())
        for p in [root, *root.rglob("*")]
    ):
        raise ValueError("Use a regular directory without links or junctions")


def hashes(root):
    safe_tree(root)
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
            for p in root.rglob("*") if p.is_file()}


def replace(target, source, expected):
    """Stage on the same volume. Roll back if the second rename fails."""
    fingerprint = hashes(source)
    with tempfile.TemporaryDirectory(dir=target.parent.parent, prefix=".starfall-") as stage:
        new = Path(stage) / "new"
        shutil.copytree(source, new)
        if hashes(new) != fingerprint:
            raise ValueError("Staging failed")
        if target.is_symlink() or (hashes(target) if target.exists() else None) != expected:
            raise ValueError("Save changed during installation. Quit the game and retry.")
        old = target.parent.parent / (".previous-" + Path(stage).name)
        if expected is not None:
            dest = BACKUPS / (time.strftime("%Y%m%d-%H%M%S") + "-" + str(time.time_ns())) / target.name
            shutil.copytree(target, dest)
            if hashes(dest) != expected:
                raise ValueError("Backup failed")
            print("Previous slot backed up at", dest)
            target.rename(old)
        try:
            new.rename(target)
        except Exception:
            if expected is not None:
                old.rename(target)
            raise
        if hashes(target) != fingerprint:
            raise ValueError("Installed files changed. Check Steam Cloud and your backup.")
        if expected is not None:
            shutil.rmtree(old)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, help="Folder containing 10 Million Pixels_Data")
    parser.add_argument("--save", type=Path, help="Folder containing slot1, slot2, slot3")
    args = parser.parse_args()
    game, save = (args.game, args.save) if args.game and args.save else paths()
    managed = (args.game or game).expanduser().resolve() / (GAME + "_Data/Managed")
    save = (args.save or save).expanduser().resolve()
    print("Game:", managed, "\nSaves:", save)
    print("Quit the game and wait for Steam Cloud to finish before continuing.")
    action = input("[1] New Starfall  [2] Repair DLL only  [3] Restore DLL  [4] Restore slot backup  [Enter] Exit\n> ").strip()
    if action not in ("1", "2", "3", "4"):
        return
    if action in ("2", "3"):
        if input("Change the local game DLL only? Type YES: ") == "YES":
            patch(managed, "apply" if action == "2" else "restore")
        return
    if not save.is_dir() or save.name.lower() != "save" or save.parent.name.lower() != GAME.lower():
        raise ValueError("Launch the game once first or specify its 10 Million Pixels/save folder.")
    for i in (1, 2, 3):
        path = save / ("slot" + str(i))
        print(i, "occupied" if path.exists() else "empty")
    number = input("Choose slot 1, 2 or 3 (Enter cancels): ").strip()
    if number not in ("1", "2", "3"):
        return
    target = save / ("slot" + number)
    if target.is_symlink():
        raise ValueError("Slot cannot be a link")
    before = hashes(target) if target.exists() else None
    if action == "4":
        choices = sorted(BACKUPS.glob("*/" + target.name), reverse=True)
        if not choices:
            raise ValueError("No matching backup found")
        for i, path in enumerate(choices, 1):
            print(i, path)
        pick = int(input("Backup number: "))
        if not 1 <= pick <= len(choices):
            raise ValueError("Invalid backup")
        source = choices[pick-1]
    else:
        print("This installs the local DLL fix and a fresh map. Use 2 instead to keep playing an existing map.")
    print("Will back up and replace" if before is not None else "Will create", target)
    if input("Type " + target.name + " to confirm: ").strip() != target.name:
        return
    if action == "4":
        replace(target, source, before)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "level"
            subprocess.run([sys.executable, HERE / "starfall.py", source], check=True)
            validate(source)
            patch(managed, "apply")
            replace(target, source, before)
    print("Done. Open the game and select slot", number)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, EOFError, KeyboardInterrupt) as error:
        sys.exit("Stopped. " + str(error))
