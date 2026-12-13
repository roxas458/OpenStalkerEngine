"""Collect OSE-tagged Android diagnostic messages without clearing device logs."""
import argparse
from pathlib import Path
import subprocess

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--serial", help="Select a device when multiple devices are connected")
    parser.add_argument("--output", type=Path, default=Path("ose-android-log.txt"))
    args = parser.parse_args()
    command = [args.adb] + (["-s", args.serial] if args.serial else [])
    data = subprocess.check_output(command + ["logcat", "-d", "-v", "threadtime", "-s", "OpenXRay:V", "OpenStalkerEngine:V", "AndroidRuntime:E", "*:S"])
    with args.output.open("xb") as stream:
        stream.write(data)
    print("Saved:", args.output, "Review logs for private paths or unrelated crash messages before sharing.")

if __name__ == "__main__":
    main()
