"""Compare the production grid and explicit population histories with Beta."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

# Seed, first output chunk X/Z, output width, leading population padding.
reported = (0, 13, -25, 6, 1)
legacy = [(0, x, z, 4, 2) for x in (12, 16) for z in (-28, -24, -20)]
legacy += [(5, x, 0, 4, 2) for x in (-8, -4, 0, 4)]
legacy += [(57, 0, 0, 4, 2), (-135789, -8, 4, 4, 2), (0, 0, 0, 4, 2)]
# Independent client fixtures for adjacent tiles, the origin, negative
# coordinates, the smoke-test slice and reuse of coordinates on another seed.
extra = [(0, x, z, 6, 1) for x in (7, 13, 19) for z in (-31, -25, -19)
         if (x, z) != (13, -25)]
extra += [(5, x, -1, 6, 1) for x in (-11, -5, 1, 7)]
extra += [(57, 13, -25, 6, 1), (-135789, -11, 5, 6, 1), (0, -5, -1, 6, 1)]
size = 32768


def digest(data):
    return hashlib.sha256(data).hexdigest()


def coords(region):
    seed, x, z, width, _ = region
    for i in range(x, x + width):
        for j in range(z, z + width):
            yield seed, i, j


def java(root, regions):
    data = subprocess.check_output(
        ['java', '-Xss32m', '-cp', f'{root}:beta.jar', 'Reference', 'region'],
        input=''.join('%s %s %s %s %s\n' % r for r in regions).encode())
    if len(data) != sum(r[3]**2 for r in regions) * size:
        raise SystemExit('Incomplete client output')
    return [digest(data[i:i+size]) for i in range(0, len(data), size)], data


def run(root):
    edge = []
    for line in Path('checks/edge.sha256').read_text().splitlines():
        seed, x, z, checksum = line.split()
        edge.append(((int(seed), int(x), int(z)), checksum))
    historical = Path('checks/regions.sha256').read_text().splitlines()
    grid = Path('checks/grid.sha256')
    if '--client' in sys.argv or '--record' in sys.argv:
        subprocess.run(['javac', '-cp', 'beta.jar', '-d', root, 'checks/Reference.java'], check=True)
        old, data = java(root, [reported] + legacy)
        wood = bytes(i if i in (17, 18) else 0 for i in range(256))
        if old + [digest(data[:36*size].translate(wood))] != historical:
            raise SystemExit('Original client region hashes changed')
        edge_tiles = sorted({(s, x-(x-13)%6, z-(z+25)%6, 6, 1) for (s,x,z),_ in edge})
        tile_keys = [key for region in edge_tiles for key in coords(region)]
        edge_refs = dict(zip(tile_keys, java(root, edge_tiles)[0], strict=True))
        for key, checksum in edge:
            if edge_refs[key] != checksum:
                raise SystemExit(f'Original stress reference changed for {key}')
        hashes, _ = java(root, extra)
        if '--record' in sys.argv:
            with grid.open('x') as out:
                print(*hashes, sep='\n', file=out)
        if hashes != grid.read_text().splitlines():
            raise SystemExit('Additional client region hashes changed')

    exe = root / 'dump'
    subprocess.run(['calx', 'build', '--release', 'src/dump.calx', '-o', exe], check=True)
    # Retain all original hashes, even where overlapping reference worlds
    # produce mutually exclusive block IDs. Use their exact population bounds.
    expected = iter(historical[:-1])
    for region in [reported] + legacy:
        _, x, z, width, pad = region
        for key in coords(region):
            subprocess.run([exe, *map(str, key), root/'window', 'region',
                            str(x-pad), str(z-pad), str(width+pad+1)], check=True)
            if digest((root/'window').read_bytes()) != next(expected):
                raise SystemExit(f'Explicit window mismatch at {key}')
    if next(expected, None) is not None:
        raise SystemExit('Unused historical hashes')

    # Use the original 36 full-block hashes directly. No tree filter,
    # tolerance or explicit window arguments in the production comparison.
    keys = [key for region in [reported] + extra for key in coords(region)]
    cases = list(zip(keys, historical[:36] + grid.read_text().splitlines(), strict=True))
    cases.extend(edge)
    dungeons = set()
    for order in (cases, cases[::-1]):
        cmd = [exe, '--batch', 'shared']
        for k, (key, _) in enumerate(order):
            cmd.extend([*map(str, key), root/str(k)])
        subprocess.run(cmd, check=True)
        for k, (key, h) in enumerate(order):
            blocks = (root/str(k)).read_bytes()
            if 52 in blocks or 54 in blocks:
                dungeons.add(key)
            if digest(blocks) != h:
                raise SystemExit(f'Production block mismatch at {key}')
    if not dungeons:
        raise SystemExit('Missing coverage of cached dungeon records')
    for key in sorted(dungeons):
        subprocess.run([exe, '--batch', 'records', *map(str,key), root/'cold',
                        *map(str,key), root/'warm'], check=True)
        cold = (root/'cold').read_bytes()
        if not cold or cold != (root/'warm').read_bytes():
            raise SystemExit(f'Cached block entity mismatch at {key}')
    print(f'{len(dungeons)} dungeon chunks retain identical encoded NBT after publication')
    print(f'{len(cases)} production chunks matched in both orders, including all 36 reported chunks')
    print(f'{len(historical)-1} original explicit-window chunks matched')


with tempfile.TemporaryDirectory() as tmp:
    run(Path(tmp))
