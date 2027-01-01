"""Preview settings for existing Aragonite worlds. Never connect to a server."""

import argparse
from pathlib import Path
import re
import sys

import yaml


FLAGS = {
    "allow-flight": "flight", "allow-weather": "weather", "auto-load": "autoload",
    "bed-respawn": "beds", "anchor-respawn": "anchors", "hidden": "hidden",
    "hunger": "hunger", "pvp": "pvp",
}
NAME = re.compile(r"[a-z0-9_-]{1,32}")


def setting(key, value):
    if key in FLAGS and type(value) is bool:
        return FLAGS[key], str(value).lower()
    if key == "player-limit" and type(value) is int and -1 <= value <= 100000:
        return "limit", max(value, 0)
    if isinstance(value, str):
        levels = ["peaceful", "easy", "normal", "hard"]
        if key == "difficulty" and value.lower() in levels:
            return key, levels.index(value.lower())
        if key == "gamemode" and value.lower() in ("survival", "creative", "adventure", "spectator"):
            return "mode", value.lower()
        if key in ("alias", "respawn-world") and value != "default" and NAME.fullmatch(value):
            return ("alias" if key == "alias" else "respawn"), value
    return None


def preview(data):
    if not isinstance(data, dict) or not isinstance(data.get("worlds", data), dict):
        raise ValueError("Expected a mapping of world names to settings")
    for name, options in data.get("worlds", data).items():
        if not isinstance(name, str) or not NAME.fullmatch(name) or not isinstance(options, dict):
            print(f"Skipped invalid world entry {name!r}", file=sys.stderr)
            continue
        for key, value in options.items():
            converted = setting(key, value)
            if converted is None:
                print(f"{name}: skipped unsupported or invalid {key!r}", file=sys.stderr)
                continue
            option, argument = converted
            yield f"worlds modify {name} {option} {argument}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        for command in preview(yaml.safe_load(args.file.read_text(encoding="utf-8"))):
            print(command)
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.error(str(error))
