"""Read Calcite's saved generation history and check named terrain providers."""

import argparse
import gzip
import io
from pathlib import Path
import re
import sys

import nbtlib


def saved_pins(world):
    history = world / "data/calcite/generators.dat"
    # Match the host's limits and reject unknown layouts instead of treating
    # unreadable history as evidence that the generator is vanilla.
    if history.stat().st_size > 16 << 20:
        raise ValueError("Generator file exceeds 16 MiB")
    with gzip.open(history) as stream:
        raw = stream.read((32 << 20) + 1)
    if len(raw) > 32 << 20:
        raise ValueError("Generator data exceeds 32 MiB")
    data = nbtlib.File.parse(io.BytesIO(raw))["data"]
    if data["format"] != 1:
        raise ValueError("Unknown generator history format")
    result = {}
    for row in data["dimensions"]:
        dimension = str(row["dimension"])
        if dimension in result:
            raise ValueError(f"Duplicate dimension {dimension}")
        result[dimension] = row["pins"]
    return result


def check(history, expected):
    matched = True
    for name, pins in history.items():
        if not name.startswith("worlds:"):
            continue
        for pin in pins:
            part = f"stage {int(pin['stage'])}" if "stage" in pin else pin["feature"]
            action = "wrap" if pin["wrap"] else "replace"
            print(f"{name} {part} {action} {pin['plugin']} {pin['version']} ({pin['target']})")
    for name, provider in expected.items():
        # Stage 2 is terrain. A wrapper or a features-only claim is insufficient.
        owners = [str(pin["plugin"]) for pin in history.get(name, [])
                  if pin.get("stage") == 2 and not pin["wrap"]]
        if owners != [provider]:
            print(f"{name} expected terrain from {provider}, found {owners}", file=sys.stderr)
            matched = False
    return matched


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world", type=Path, help="server save root, e.g. /srv/calcite/world")
    parser.add_argument("--expect", action="append", default=[], metavar="NAME=PLUGIN")
    args = parser.parse_args()
    expected = {}
    for item in args.expect:
        if not re.fullmatch(r"[a-z0-9_-]{1,32}=[a-z0-9_.-]+", item):
            parser.error("Use --expect name=plugin with a canonical managed name")
        name, provider = item.split("=")
        expected[f"worlds:{name}"] = provider
    try:
        sys.exit(0 if check(saved_pins(args.world), expected) else 1)
    except (OSError, EOFError, ValueError, KeyError, TypeError) as error:
        parser.error(f"Cannot verify generator history: {error}")
