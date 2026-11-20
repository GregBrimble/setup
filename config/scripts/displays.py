#!/usr/bin/python3
"""Save and restore displayplacer layouts for an exact set of displays."""

import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


ROOT = Path.home() / ".config/mise/displays"
DISPLAYPLACER = "/opt/homebrew/bin/displayplacer"


def connected():
    output = subprocess.check_output([DISPLAYPLACER, "list"], text=True)
    headers = {}
    for block in output.split("Persistent screen id: ")[1:]:
        persistent = block.splitlines()[0].strip()
        serial = re.search(r"^Serial screen id: (.+)$", block, re.MULTILINE)
        headers[persistent] = serial[1].strip() if serial else None
    command = next((line for line in output.splitlines() if line.startswith("displayplacer ")), None)
    if not command:
        raise ValueError("No displays found in this login session.")
    displays = []
    for arg in shlex.split(command)[1:]:
        identity, settings = arg.split(" ", 1)
        persistent = identity.removeprefix("id:") if hasattr(str, "removeprefix") else identity[3:]
        if "+" in persistent:
            raise ValueError("Mirrored layouts are not supported by this helper.")
        if persistent not in headers:
            raise ValueError("Unrecognized displayplacer output.")
        serial = headers[persistent]
        unique_serial = serial and serial != "s0" and list(headers.values()).count(serial) == 1
        displays.append({"persistent": persistent, "id": serial if unique_serial else persistent, "settings": settings})
    return displays


def matching(profile, displays):
    saved = profile["displays"]
    if len(saved) != len(displays):
        return None
    remaining = list(displays)
    args = []
    for item in saved:
        candidates = [d for d in remaining if item["id"] in (d["id"], d["persistent"])]
        if len(candidates) != 1:
            return None
        live = candidates[0]
        remaining.remove(live)
        args.append("id:" + live["persistent"] + " " + item["settings"])
    return args


def profile_path(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError("Use a profile name containing lowercase letters, numbers, hyphens or underscores.")
    return ROOT / (name + ".json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("save").add_argument("name")
    commands.add_parser("apply").add_argument("name")
    commands.add_parser("auto")
    args = parser.parse_args()
    displays = connected()
    if args.command == "save":
        path = profile_path(args.name)
        profile = {"displays": [{"id": d["id"], "settings": d["settings"]} for d in displays]}
        for other in ROOT.glob("*.json"):
            if other != path and matching(json.loads(other.read_text()), displays) is not None:
                raise ValueError("This display set already belongs to profile " + other.stem + ". Update that profile instead.")
        ROOT.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(profile, indent=2) + "\n")
        temporary.replace(path)
        print("Displays: saved " + args.name + ".")
        return
    if args.command == "apply":
        path = profile_path(args.name)
        command = matching(json.loads(path.read_text()), displays)
        if command is None:
            raise ValueError("Connected displays do not match profile " + args.name + ".")
    else:
        matches = []
        for path in sorted(ROOT.glob("*.json")):
            command = matching(json.loads(path.read_text()), displays)
            if command is not None:
                matches.append((path, command))
        if not matches:
            print("Displays: no matching profile; leaving configuration unchanged.")
            return
        if len(matches) != 1:
            raise ValueError("Multiple profiles match; remove the duplicate display set.")
        path, command = matches[0]
    current = ["id:" + d["persistent"] + " " + d["settings"] for d in displays]
    if sorted(current) == sorted(command):
        print("Displays: " + path.stem + " already applied.")
        return
    subprocess.run([DISPLAYPLACER, *command], check=True)
    print("Displays: applied " + path.stem + ".")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        print("Displays: " + str(error), file=sys.stderr)
        sys.exit(1)
