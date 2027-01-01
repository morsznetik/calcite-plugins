"""Check actual Calcite NBT against the Beta slots and spawner records."""
import json
from pathlib import Path
from struct import pack
import subprocess
from tempfile import TemporaryDirectory

items = {329: "saddle", 265: "iron_ingot", 297: "bread", 296: "wheat",
         289: "gunpowder", 287: "string", 325: "bucket", 322: "golden_apple",
         331: "redstone", 2256: "music_disc_13", 351: "cocoa_beans", 2257: "music_disc_cat"}
mobs = {1: "skeleton", 2: "zombie", 3: "spider"}

def text(name):
    return pack(">H", len(name)) + name.encode("ascii")

def identifier(name):
    return b"\x08" + text("id") + text("minecraft:" + name)

def expected(entry):
    if isinstance(entry, list):
        mob, delay = entry
        return (b"\x0a" + identifier("mob_spawner") + b"\x0a" + text("SpawnData")
                + b"\x0a" + text("entity") + identifier(mobs[mob]) + b"\0\0\x02"
                + text("Delay") + pack(">H", delay) + b"\0")
    result = b"\x0a" + identifier("chest") + b"\x09" + text("Items") + pack(">BI", 10, len(entry))
    for slot, (item, count, damage) in sorted(entry.items(), key=lambda row: int(row[0])):
        if damage != (3 if item == 351 else 0):
            raise ValueError("unexpected legacy item variant")
        result += (b"\x01" + text("Slot") + bytes([int(slot)]) + identifier(items[item])
                   + b"\x03" + text("count") + pack(">I", count) + b"\0")
    return result + b"\0"

cases = json.loads(Path("checks/dungeons.json").read_text())
with TemporaryDirectory() as temp:
    exe, path = Path(temp)/"tags", Path(temp)/"data"
    subprocess.run(["calx", "build", "--release", "src/dump_tags.calx", "-o", exe], check=True)
    for case, entries in cases.items():
        subprocess.run([exe, *case.split(), path], check=True)
        data = path.read_bytes()
        path.unlink()
        remaining = dict(entries)
        while data:
            pos = str(int.from_bytes(data[:2], "big"))
            if pos not in remaining:
                raise ValueError(f"{case} unexpected block entity at {pos}")
            tag = expected(remaining.pop(pos))
            if data[2:2+len(tag)] != tag:
                raise ValueError(f"{case} incorrect block entity NBT at {pos}")
            data = data[2+len(tag):]
        if remaining:
            raise ValueError(f"{case} missing entities {list(remaining)}")
print(f"Verified {sum(map(len, cases.values()))} block entity tags in {len(cases)} chunks")
