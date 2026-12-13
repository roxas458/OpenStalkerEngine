from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_apk import verify_apk, verify_elf
from engine_sources import invalid_submodule_lines

def elf(machine=183):
    header = bytearray(64)
    header[:7] = b"\x7fELF\x02\x01\x01"
    struct.pack_into("<HHI", header, 16, 3, machine, 1)
    struct.pack_into("<H", header, 52, 64)
    return bytes(header)

class Validation(unittest.TestCase):
    def test_submodule_first_line(self):
        for prefix in ("-", "+", "U"):
            self.assertTrue(invalid_submodule_lines(prefix + "abc dependency\n def next\n"))
        self.assertFalse(invalid_submodule_lines(" abc dependency\n def next\n"))
    def test_elf(self):
        verify_elf(elf())
        with self.assertRaises(ValueError):
            verify_elf(elf(62))
        with self.assertRaises(ValueError):
            verify_elf(b"not an ELF")
    def test_zip(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fixture.apk"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("AndroidManifest.xml", b"fixture")
                archive.writestr("classes.dex", b"fixture")
                archive.writestr("lib/arm64-v8a/libmain.so", elf())
            self.assertEqual(verify_apk(path), ["lib/arm64-v8a/libmain.so"])
            with zipfile.ZipFile(path, "a") as archive:
                archive.writestr("lib/x86_64/libbad.so", elf(62))
            with self.assertRaises(ValueError):
                verify_apk(path)

if __name__ == "__main__":
    unittest.main()
