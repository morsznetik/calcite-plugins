"""Cross-check warm, adjacent, evicted and reseeded requests against cold runs."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

keys = [(5, 0, 0), (5, 1, 0), (5, -1, -1), (5, 96, 0), (5, 0, -32),
        (57, 0, 0), (5 + (1 << 48), 0, 0), (57, -1143, 1927)]
order = [0, 1, 2, 0, 0, 3, 0, 4, 0, 5, 6, 0, 7, 7, 1, 0]
with TemporaryDirectory() as temp:
    root = Path(temp)
    exe = root / "dump"
    subprocess.run(["calx", "build", "--release", "src/dump.calx", "-o", exe], check=True)
    cold = []
    for key in keys:
        subprocess.run([exe, *map(str, key), root/"cold", "details"], check=True)
        cold.append((root/"cold").read_bytes())
    cmd = [exe, "--batch", "details"]
    for i, index in enumerate(order):
        cmd.extend([*map(str, keys[index]), root/str(i)])
    subprocess.run(cmd, check=True)
    for i, index in enumerate(order):
        if (root/str(i)).read_bytes() != cold[index]:
            raise SystemExit(f"cache mismatch at request {i}, {keys[index]}")
print("Cache reuse, eviction and seed changes matched cold generation")
