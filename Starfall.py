"""Windows Starfall installer. Python 3.9+ standard library only."""
import hashlib
import lzma
import os
from pathlib import Path
import shutil
import struct
import tempfile
import time

ROOT = Path(__file__).resolve().parent
GAME = "10 Million Pixels"
SAVE = Path.home() / "AppData" / "LocalLow" / "BATTLE LAB" / GAME / "save"
BACKUPS = Path.home() / "StarfallBackups"
DEFAULT = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam" / "steamapps" / "common" / GAME
DLL = "Assembly-CSharp.dll"
ORIGINAL = "b9043c2f3fb4038cef23176476039be1503d3796b5bc68c3a91506668b4fe087"
PATCHED = "8676423c9fcad05cd4a2c88dfaa3ed29782699bb8ea8329c459e51ea2d9d8044"
DELTA = "a423acc5b0f73e6de575a6571ada3d359bc92d566305001d2ad22304cef5d10a"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rebuild(original, delta):
    """Positive lengths copy spans. Negative ones add byte differences modulo 256."""
    require(digest(original) == ORIGINAL, "Unsupported game version. No patch applied.")
    require(digest(delta) == DELTA, "Wrong delta file. Extract a fresh download.")
    data = lzma.decompress(delta)
    length, = struct.unpack_from("<I", data)
    pos = length + 4
    output = bytearray()
    for offset, count in struct.iter_unpack("<Ii", data[4:pos]):
        block = original[offset:offset + abs(count)]
        if count < 0:
            changes = data[pos:pos-count]
            output.extend((a+b) & 255 for a, b in zip(block, changes))
            pos -= count
        else:
            output.extend(block)
    require(pos == len(data) and digest(output) == PATCHED, "Patch verification failed.")
    return bytes(output)


def patch(path, restore=False):
    require(not path.is_symlink(), "Expected a regular game file.")
    current = path.read_bytes()
    backup = path.with_name(DLL + ".starfall-original")
    if restore:
        if digest(current) == ORIGINAL:
            print("Original DLL already installed.")
            return
        require(digest(current) == PATCHED, "Unrecognized DLL. Restore stopped.")
        new = backup.read_bytes()
        require(digest(new) == ORIGINAL, "Invalid backup. Restore stopped.")
    else:
        if digest(current) == PATCHED:
            print("Starfall patch already installed.")
            return
        new = rebuild(current, (ROOT / "starfall.delta").read_bytes())
        if not backup.exists():
            with backup.open("xb") as dest:
                dest.write(current)
        require(backup.read_bytes() == current, "Different backup found. Patch stopped.")
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        stage = Path(tmp) / DLL
        stage.write_bytes(new)
        require(stage.read_bytes() == new and path.read_bytes() == current,
                "Game files changed. Quit the game and retry.")
        os.replace(stage, path)
    require(path.read_bytes() == new, "Installed file did not verify.")
    print("Original DLL restored." if restore else "Starfall patch applied and verified.")


def game_dll():
    folder = DEFAULT
    relative = Path(GAME + "_Data") / "Managed" / DLL
    if not (folder / relative).is_file():
        print("In Steam, right-click 10 Million Pixels > Manage > Browse local files.")
        folder = Path(input("Paste the folder path here: ").strip().strip('"'))
    path = folder / relative
    require(path.is_file(), "Game not found. Choose the folder containing 10 Million Pixels_Data.")
    print("Game file:", path)
    return path


def files(folder):
    require(folder.is_dir() and not folder.is_symlink(), "Expected a normal slot folder.")
    result = {}
    for path in sorted(folder.iterdir()):
        if path.name == ".DS_Store":
            continue
        require(path.is_file() and not path.is_symlink(), "Unexpected item: " + str(path))
        result[path.name] = digest(path.read_bytes())
    return result


def source_files():
    source = ROOT / "Starfall"
    tree = files(source)
    fingerprint = digest("".join(name + ":" + sha + "\n" for name, sha in sorted(tree.items())).encode())
    require(fingerprint == "2e95b81e901b570e9caa1e4308b6113bae6acbd3d437f39d7fe959c0d332c363", "Map incomplete or changed. Extract a fresh download.")
    return tree


def install(slot):
    require(slot in ("1", "2", "3"), "Choose slot 1, 2 or 3.")
    target = SAVE / ("slot" + slot)
    require(not target.is_symlink(), "Slot is a link. Stopped.")
    expected = source_files()
    old = files(target) if target.exists() else None
    if old is not None:
        print("This resets the progress in", target)
        if input("Type RESET to back it up and replace it: ").strip() != "RESET":
            return False
    with tempfile.TemporaryDirectory(dir=SAVE.parent, prefix="Starfall-") as tmp:
        new = Path(tmp) / "new"
        shutil.copytree(ROOT / "Starfall", new)
        require(files(new) == expected, "Map copy failed verification.")
        if old is not None:
            backup = BACKUPS / str(time.time_ns()) / target.name
            shutil.copytree(target, backup)
            require(files(backup) == old and files(target) == old, "Save changed. Please retry.")
            print("Backup:", backup)
            previous = SAVE.parent / ("Starfall-old-" + str(time.time_ns()))
            target.rename(previous)
        try:
            require(not target.exists(), "Slot appeared during installation. Stopped.")
            new.rename(target)
        except Exception:
            if old is not None and not target.exists():
                previous.rename(target)
            raise
        require(files(target) == expected, "Check Steam Cloud. Installed slot changed.")
        if old is not None:
            shutil.rmtree(previous)
    print("Starfall installed in slot", slot)
    return True


def main():
    print("STARFALL  |  10 Million Pixels\nClose the game and wait for Steam Cloud to finish.\n")
    print("1  Install a new map\n2  Apply the optional patch only (keep your progress)\n3  Undo the patch")
    choice = input("Choose 1, 2 or 3, or press Enter to quit: ").strip()
    if choice == "1":
        require(SAVE.is_dir(), "Run and close the game once to create its save folder.")
        print(SAVE)
        for i in ("1", "2", "3"):
            print("Slot", i, "- occupied" if (SAVE / ("slot" + i)).exists() else "- empty")
        slot = input("Which slot? ").strip()
        if not slot or not install(slot):
            return
        print("The optional patch fixes progress on reload and removes the late-game shadow.")
        if input("Apply it now? [y/N] ").strip().lower() in ("y", "yes"):
            patch(game_dll())
    elif choice in ("2", "3"):
        patch(game_dll(), restore=choice == "3")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, EOFError, KeyboardInterrupt, lzma.LZMAError) as exc:
        print("\nStopped.", exc)
    try:
        input("\nPress Enter to close.")
    except (EOFError, KeyboardInterrupt):
        pass
