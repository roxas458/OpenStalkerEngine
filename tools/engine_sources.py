"""Check pinned source trees and compare real subsystem files without merging them."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENGINES = json.loads((ROOT / "compatibility/engines.json").read_text(encoding="utf-8"))["engines"]

def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()

def invalid_submodule_lines(status):
    return [line for line in status.splitlines() if line.startswith(("-", "+", "U"))]

def verify(engine):
    path = ROOT / engine["path"]
    entry = git("ls-files", "-s", "--", engine["path"]).split()
    if len(entry) < 3 or entry[:3] != ["160000", engine["commit"], "0"]:
        raise RuntimeError(f"Gitlink mismatch: {engine['id']}")
    if not (path / ".git").exists():
        raise RuntimeError(f"Initialize {engine['path']} with git submodule update --init --recursive")
    if git("rev-parse", "HEAD", cwd=path) != engine["commit"]:
        raise RuntimeError(f"Checkout mismatch: {engine['id']}")
    if not (path / engine["root"]).is_dir() or not (path / engine["license"]).is_file():
        raise RuntimeError(f"Missing source root or license: {engine['id']}")
    status = subprocess.check_output(["git", "-C", str(path), "submodule", "status", "--recursive"], text=True)
    if invalid_submodule_lines(status):
        raise RuntimeError(f"Nested revision mismatch: {engine['id']}")
    return path

def by_id(name):
    return next(e for e in ENGINES if e["id"] == name)

def audit():
    # Compare committed upstream content, not locally applied OSE overlays.
    for e in ENGINES:
        path = verify(e)
        logical = e["root"] + "/xrGame/alife_simulator.cpp"
        data = subprocess.check_output(["git", "-C", str(path), "show", f"HEAD:{logical}"])
        print(f"{e['id']}: {logical}: {hashlib.sha256(data).hexdigest()}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", choices=[e["id"] for e in ENGINES])
    args = p.parse_args()
    try:
        if args.engine:
            print(verify(by_id(args.engine)))
        else:
            audit()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Source verification failed: {exc}", file=sys.stderr)
        sys.exit(1)
