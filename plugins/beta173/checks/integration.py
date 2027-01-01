"""Time packaged plugins in Calcite and compare the resulting height maps."""
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

def main():
    before, after = map(lambda path: Path(path).resolve(), sys.argv[1:3])
    dimension = sys.argv[3] if len(sys.argv) > 3 else 'minecraft:overworld'
    times = {before: [], after: []}
    with tempfile.TemporaryDirectory() as tmp:
        for i, seed in enumerate([5, 57, -135789, 0, 1729, 42]):
            images = []
            for plugin in ([after, before] if i % 2 else [before, after]):
                output = Path(tmp) / f'{len(images)}.png'
                start = time.monotonic()
                subprocess.run([os.environ.get('CALCITE', 'calcite'), '--render-generator',
                                plugin, '--seed', str(seed), '--dimension', dimension,
                                '--area', '-192,-192,191,191',
                                '--view', 'heights', '--out', output],
                               cwd=os.environ.get('CALCITE_DATA_DIR'), check=True)
                elapsed = time.monotonic() - start
                times[plugin].append(elapsed)
                print(seed, plugin.name, round(elapsed, 3), flush=True)
                images.append(output.read_bytes())
            if images[0] != images[1]:
                raise SystemExit(f'height map mismatch for seed {seed}')
    for plugin, samples in times.items():
        print(plugin, 'median seconds', round(statistics.median(samples), 3))

if __name__ == '__main__':
    main()
