"""Validate native ABI in an APK without extracting or executing its contents."""
import argparse
from pathlib import Path
import struct
import zipfile

def verify_elf(header):
    if len(header) < 64 or header[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError("Expected little-endian ELF64")
    kind, machine, version = struct.unpack_from("<HHI", header, 16)
    if (kind, machine, version) != (3, 183, 1):
        raise ValueError("Expected AArch64 ET_DYN library")
    if struct.unpack_from("<H", header, 52)[0] != 64:
        raise ValueError("Invalid ELF header size")

def verify_apk(path):
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        if len(set(names)) != len(names):
            raise ValueError("APK contains duplicate ZIP entries")
        for required in ("AndroidManifest.xml", "classes.dex", "lib/arm64-v8a/libmain.so"):
            if required not in names or apk.getinfo(required).file_size == 0:
                raise ValueError("Missing or empty APK entry: " + required)
        libraries = [name for name in names if name.startswith("lib/") and name.endswith(".so")]
        for name in libraries:
            parts = name.split("/")
            if len(parts) != 3 or parts[1] != "arm64-v8a":
                raise ValueError("Unexpected native library ABI: " + name)
            with apk.open(name) as stream:
                verify_elf(stream.read(64))
        return sorted(libraries)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    for library in verify_apk(args.apk):
        print(library)
