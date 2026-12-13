"""Apply a small, revision-checked local overlay to the real Android engine.

No upstream code is vendored into the OSE parent. Refuse unrelated local edits;
reapplying an identical overlay is safe. Run only on an initialized checkout.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engines" / "openxrdroid16"
PIN = "f5d6b2b215e44dcbfa9d17fbb73e87fbd1828925"
NATIVE = "android/app/src/main/cpp/"
PATCHES = {
    NATIVE + "android_main.cpp": [
        ('#include <SDL.h>', '#include <SDL.h>\n#include "ose_android_runtime.hpp"'),
        (
            "        CApplication application(commandLine.c_str(), &xrGame, renderModules);\n"
            "        return application.Run();",
            "        return ose::run_native(\n"
            "            {ose::profile_from_upstream(GameFlavorName(layout.flavor)),\n"
            "             ose::GraphicsBackend::Vulkan, archiveMirror.size()},\n"
            "            ose::android::log_runtime_event, [&]() {\n"
            "                CApplication application(commandLine.c_str(), &xrGame, renderModules);\n"
            "                return application.Run();\n"
            "            });",
        ),
    ],
    NATIVE + "CMakeLists.txt": [
        ('add_library(main SHARED\n',
         'add_library(main SHARED\n'),
    ],
}
CMAKE_TAIL = '\n# OSE local integration overlay\ninclude("${OPENXRAY_ROOT}/../../cmake/OSEAndroid.cmake")\nose_attach_android(main)\n'

def git(*args):
    return subprocess.check_output(["git", "-C", str(ENGINE), *args])

def normalize(data):
    return data.replace(b"\r\n", b"\n")

def transform(path, original):
    text = original.decode("utf-8")
    for anchor, replacement in PATCHES[path]:
        if text.count(anchor) != 1:
            raise RuntimeError(f"Unexpected upstream anchor in {path}")
        text = text.replace(anchor, replacement, 1)
    if path.endswith("CMakeLists.txt"):
        if "ose_attach_android(" in text:
            raise RuntimeError("Unexpected existing OSE integration")
        text = text.rstrip("\n") + "\n" + CMAKE_TAIL
    return text.encode("utf-8")

def atomic_write(path, data):
    fd, temporary = tempfile.mkstemp(prefix=".ose-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(temporary, path.stat().st_mode & 0o777)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def prepare(check_only=False):
    if git("rev-parse", "HEAD").decode().strip() != PIN:
        raise RuntimeError("Unsupported Android source revision; review and rebase the OSE overlay")
    pending = []
    for path in PATCHES:
        target = ENGINE / path
        original = normalize(git("show", f"{PIN}:{path}"))
        current_bytes = target.read_bytes()
        current = normalize(current_bytes)
        expected = transform(path, original)
        if current == expected:
            continue
        if current != original:
            raise RuntimeError(f"Refusing to overwrite unrelated edits in {path}")
        data = expected.replace(b"\n", b"\r\n") if b"\r\n" in current_bytes else expected
        pending.append((target, data))
    if not check_only:
        for path, data in pending:
            atomic_write(path, data)
    print(f"OSE overlay {'validated' if check_only else 'ready'}; {len(pending)} file(s) {'would change' if check_only else 'updated'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prepare(args.check)
