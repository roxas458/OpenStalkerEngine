"""Check for expected Android engine libraries and obvious game-data paths."""
import argparse
from pathlib import Path
import re
import zipfile

def check(path):
    with zipfile.ZipFile(path) as archive:
        entries = set(archive.namelist())
        for library in ("libSDL2.so", "libmain.so", "libopenal.so"):
            if "lib/arm64-v8a/" + library not in entries:
                raise ValueError("Missing native library: " + library)
        for name in entries:
            if re.search(r"(^|/)(gamedata|levels|textures|sounds|videos)(/|$)", name, re.I) or re.search(r"\.db[0-9a-z]*$", name, re.I):
                raise ValueError("Unexpected game-data-like archive entry: " + name)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    check(parser.parse_args().apk)
    print("Native library presence and game-data path boundary passed")
