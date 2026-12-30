"""Prepare a private Calx package with a fixed population history for a world."""
from pathlib import Path
import shutil
import sys


def prepare(folder, x, z, width):
    if not (1 <= width <= 12 and -1875000 <= x <= 1875000 and -1875000 <= z <= 1875000):
        raise ValueError('Expected chunk X/Z within the world and width 1..12')
    target = Path(folder) / 'src'
    shutil.copytree('src',target)
    (target.parent/'sdk').symlink_to(Path('sdk').resolve(),target_is_directory=True)
    layout = target/'layout.calx'
    values = dict(GRID_X=x, GRID_Z=z, WIDTH=width)
    lines = layout.read_text().splitlines()
    for i,line in enumerate(lines):
        for name,value in values.items():
            if line.startswith(f'pub const {name}:'):
                lines[i] = f'pub const {name}: i32 = {value}'
    layout.write_text('\n'.join(lines)+'\n')
    return target


if __name__ == '__main__':
    prepare(sys.argv[1], *map(int,sys.argv[2:]))
