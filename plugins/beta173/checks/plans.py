"""Exercise both saved orders in one process, using independent client output."""
import itertools
from pathlib import Path
import struct
import subprocess
import tempfile

x, z, width = 7, -31, 12
seeds = (0, 5, 57, -135789, 1729, 42, -2**63, 2**63 - 1)
origins = list(itertools.product(range(width + 1), repeat=2))
coords = list(itertools.product(range(x, x + width), range(z, z + width)))
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    exe = root / 'dump'
    subprocess.run(['calx', 'build', '--release', 'src/dump.calx', '-o', exe], check=True)
    subprocess.run(['javac', '-cp', 'beta.jar', '-d', root, 'checks/Reference.java'], check=True)
    changed = 0
    for seed in seeds:
        req = ''.join(f'{seed} {x} {z} {width} 1 {order}\n' for order in ('forward', 'reverse'))
        data = subprocess.check_output(['java', '-Xss32m', '-cp', f'{root}:beta.jar',
                                        'Reference', 'region'], input=req.encode())
        n = len(coords)
        assert len(data) == 2 * n * 32768
        args = [exe, '--batch', 'plan']
        expected = []
        for reverse in (False, True):
            pairs = origins[::-1] if reverse else origins
            plan = struct.pack('<BiiBB', 1, x, z, width, width) + b''.join(map(bytes, pairs))
            for idx in (reversed(range(n)) if reverse else range(n)):
                cx, cz = coords[idx]
                out = root / str(len(expected))
                out.with_suffix('.plan').write_bytes(plan)
                args.extend([str(seed), str(cx), str(cz), out])
                start = (idx + reverse * n) * 32768
                expected.append((out, cx, cz, reverse, data[start:start+32768]))
                if reverse and data[idx*32768:(idx+1)*32768] != expected[-1][-1]:
                    changed += 1
        subprocess.run(args, check=True)
        for out, cx, cz, reverse, raw in expected:
            if out.read_bytes() != raw:
                raise SystemExit(f'Plan mismatch {seed=} {cx=} {cz=} {reverse=}')
    if not changed:
        raise SystemExit('Fixture did not distinguish population orders')
    print(f'{len(seeds)*2*n} chunks matched Java, {changed} differed between orders')
