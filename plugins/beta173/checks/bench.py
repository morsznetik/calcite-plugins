"""Single-worker generation, five 12x12 areas after two warmup areas."""
import statistics
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as temp:
    exe = Path(temp)/"bench"
    subprocess.run(["calx", "build", "--release", "src/bench.calx", "-o", exe], check=True)
    rows = subprocess.check_output([exe], text=True).splitlines()
    for mode in ("base", "populated"):
        times = [int(ns)/144e6 for seed, stage, ns, sample in map(str.split, rows) if stage == mode][2:]
        if len(times) != 5:
            raise RuntimeError(rows)
        ms = statistics.median(times)
        print(f"{mode} median {ms:.3f} ms/chunk, {1000/ms:.1f} chunks/s")
