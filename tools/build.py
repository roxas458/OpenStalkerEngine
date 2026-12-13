"""Unified manual build entry point. Desktop currently builds upstream OpenXRay."""
import argparse
from pathlib import Path
import platform
import subprocess
import sys
from engine_sources import ROOT, by_id, verify

def run(args):
    subprocess.run([str(x) for x in args], cwd=ROOT, check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["android","desktop","host"])
    parser.add_argument("--config", choices=["Debug","Release","RelWithDebInfo"], default=None)
    parser.add_argument("--generator")
    parser.add_argument("--configure-only", action="store_true")
    parser.add_argument("--bootstrap", action="store_true")
    parser.add_argument("--accept-licenses", action="store_true")
    parser.add_argument("--lint", action="store_true")
    args = parser.parse_args()
    if args.target == "android":
        if args.config not in (None, "Debug") or args.generator or args.configure_only:
            parser.error("Android baseline uses the upstream assembleDebug task; desktop build options do not apply")
        flags = [name for name, value in [("--bootstrap",args.bootstrap),("--accept-licenses",args.accept_licenses),("--lint",args.lint)] if value]
        run([sys.executable, ROOT/"tools/build_android.py", *flags])
        return
    if args.bootstrap or args.accept_licenses or args.lint:
        parser.error("Android options require android target")
    args.config = args.config or "Release"
    source = ROOT if args.target == "host" else verify(by_id("openxray"))
    if args.target == "desktop":
        run([sys.executable, ROOT/"tools/prepare_desktop.py"])
    folder = ROOT/"build"/args.target/platform.system().lower()/platform.machine().lower()/args.config
    command = ["cmake","-S",source,"-B",folder,"-DCMAKE_BUILD_TYPE="+args.config]
    if args.generator:
        command += ["-G",args.generator]
    if args.target == "host":
        command += ["-DBUILD_TESTING=ON"]
    run(command)
    if not args.configure_only:
        run(["cmake","--build",folder,"--config",args.config])
        if args.target == "host":
            run(["ctest","--test-dir",folder,"-C",args.config,"--output-on-failure"])
        else:
            print("Built OSE-patched desktop baseline; not a unified OSE game release:",folder)

if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        sys.exit(1)
