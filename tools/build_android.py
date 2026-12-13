"""Build the OSE overlay on the pinned native Android Gradle/CMake graph."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engines" / "openxrdroid16"
NDK = "29.0.14206865"
CMAKE = "4.1.2"

def run(args, cwd=ROOT, env=None):
    subprocess.run([str(x) for x in args], cwd=cwd, env=env, check=True)

def output(args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=ENGINE.parent / ".toolchains" / "android-sdk")
    parser.add_argument("--bootstrap", action="store_true", help="Run upstream Windows SDK bootstrap")
    parser.add_argument("--accept-licenses", action="store_true", help="Explicit consent to SDK license acceptance")
    parser.add_argument("--lint", action="store_true", help="Also run Android lint")
    args = parser.parse_args()
    if args.accept_licenses and not args.bootstrap:
        parser.error("--accept-licenses requires --bootstrap")
    if os.name != "nt":
        parser.error("The pinned upstream bootstrap/build contract is currently Windows-only.")
    if not (ENGINE / "android" / "gradlew.bat").is_file():
        parser.error("Initialize engines/openxrdroid16 and its nested submodules first.")
    entry = output(["git", "ls-files", "-s", "--", "engines/openxrdroid16"]).split()
    if len(entry) < 3 or entry[0] != "160000":
        raise RuntimeError("Missing pinned Android engine gitlink")
    if output(["git", "rev-parse", "HEAD"], ENGINE) != entry[1]:
        raise RuntimeError("Android engine checkout differs from the committed pin")
    nested = output(["git", "submodule", "status", "--recursive"], ENGINE)
    if any(line.startswith(("-", "+", "U")) for line in nested.splitlines()):
        raise RuntimeError("Nested dependencies missing or at unexpected revisions")
    sdk = args.sdk.resolve()
    env = dict(os.environ, ANDROID_SDK_ROOT=str(sdk), ANDROID_HOME=str(sdk))
    if args.bootstrap:
        cmd = ["powershell.exe", "-NoProfile", "-File", ENGINE / "misc/android/bootstrap-sdk.ps1", "-SdkRoot", sdk]
        if args.accept_licenses:
            cmd.append("-AcceptLicenses")
        run(cmd, ENGINE, env)
    required = [sdk / "ndk" / NDK / "source.properties", sdk / "cmake" / CMAKE / "bin" / "cmake.exe",
                sdk / "platforms" / "android-36" / "android.jar", sdk / "build-tools" / "36.0.0" / "aapt2.exe"]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        raise RuntimeError("Missing SDK components:\n" + "\n".join(missing))
    run(["powershell.exe", "-NoProfile", "-File", ENGINE / "misc/android/apply-submodule-patches.ps1"], ENGINE, env)
    run([sys.executable, ROOT / "tools/prepare_android.py"])
    tasks = ["assembleDebug"] + (["lintDebug"] if args.lint else [])
    run(["cmd.exe", "/d", "/c", "android\\gradlew.bat", "-p", "android", *tasks], ENGINE, env)
    apk = ENGINE / "android/app/build/outputs/apk/debug/app-debug.apk"
    if not apk.is_file() or apk.stat().st_size == 0:
        raise RuntimeError("Gradle completed but expected APK is missing or empty")
    print("OSE-integrated development APK (upstream package identity):", apk)

if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        sys.exit(1)
