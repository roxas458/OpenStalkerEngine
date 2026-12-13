"""Basic AMD64 PE executable check; does not execute the binary."""
import argparse
from pathlib import Path
import struct

def verify(path):
    with path.open("rb") as stream:
        dos = stream.read(64)
        if len(dos) != 64 or dos[:2] != b"MZ":
            raise ValueError("Invalid DOS header")
        offset = struct.unpack_from("<I", dos, 60)[0]
        if offset < 64 or offset > path.stat().st_size - 26:
            raise ValueError("Invalid PE offset")
        stream.seek(offset)
        pe = stream.read(26)
        if pe[:4] != b"PE\0\0" or struct.unpack_from("<H", pe, 4)[0] != 0x8664:
            raise ValueError("Expected AMD64 PE")
        flags = struct.unpack_from("<H", pe, 22)[0]
        if not flags & 2 or flags & 0x2000 or struct.unpack_from("<H", pe, 24)[0] != 0x20b:
            raise ValueError("Expected PE32+ executable")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    verify(parser.parse_args().exe)
    print("AMD64 PE32+ executable header verified")
