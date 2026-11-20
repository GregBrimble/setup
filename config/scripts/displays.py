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
STATE = Path.home() / ".local/state/gregd/display-profiles.json"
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
        persistent = identity[3:]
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


def selection_key(profile):
    return "|".join(sorted(d["id"] for d in profile["displays"]))


def selections():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def remember(path):
    saved = selections()
    saved[selection_key(json.loads(path.read_text()))] = path.stem
    STATE.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(saved, indent=2) + "\n")
    temporary.replace(STATE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("save").add_argument("name")
    commands.add_parser("apply").add_argument("name")
    commands.add_parser("auto")
    commands.add_parser("next")
    args = parser.parse_args()
    displays = connected()
    if args.command == "save":
        path = profile_path(args.name)
        profile = {"displays": [{"id": d["id"], "settings": d["settings"]} for d in displays]}
        ROOT.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(profile, indent=2) + "\n")
        temporary.replace(path)
        remember(path)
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
        key = selection_key(json.loads(matches[0][0].read_text()))
        preferred = selections().get(key)
        selected = next((i for i, (p, _) in enumerate(matches) if p.stem == preferred), None)
        if args.command == "next":
            path, command = matches[0 if selected is None else (selected + 1) % len(matches)]
        elif selected is not None:
            path, command = matches[selected]
        elif len(matches) == 1:
            path, command = matches[0]
        else:
            print("Displays: choose a profile with displays:apply: " + ", ".join(p.stem for p, _ in matches))
            return
    current = ["id:" + d["persistent"] + " " + d["settings"] for d in displays]
    if sorted(current) == sorted(command):
        remember(path)
        print("Displays: " + path.stem + " already applied.")
        return
    subprocess.run([DISPLAYPLACER, *command], check=True)
    remember(path)
    print("Displays: applied " + path.stem + ".")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        print("Displays: " + str(error), file=sys.stderr)
        sys.exit(1)
