"""Fresh Java comparisons, including a separate continuous exploration experiment."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
from pathlib import Path
import random
import subprocess
import tempfile
from world_layout import prepare

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--tiles', type=int, default=280)
parser.add_argument('--jobs', type=int, default=4)
parser.add_argument('--continuous', action='store_true', help='compare against one continuous 12x12 population history')
parser.add_argument('--rng', type=int, default=17365, help='reproducible random test sequence')
parser.add_argument('--layout', type=int, nargs=3, metavar=('X','Z','WIDTH'), help='use a specific world layout as in build-world.sh')
parser.add_argument('--failures', type=Path)
args = parser.parse_args()
if args.tiles < 1 or args.jobs < 1:
    parser.error('positive tile and worker counts required')
if sha1(Path('beta.jar').read_bytes()).hexdigest() != '43db9b498cb67058d2e12d394e6507722e71bb45':
    raise SystemExit('Expected the original Beta 1.7.3 client')
if args.failures:
    args.failures.mkdir(parents=True, exist_ok=False)

rng = random.Random(args.rng)
seeds = [0, -1, 1, -(1<<63), (1<<63)-1, 5, 5+(1<<48), -135789]
points = [(0,0), (784426,0), (-784426,0), (784426,-784426),
          (1750000,-1500000), (-1800000,1799999)]
def tile(seed, x, z):
    return seed, x-(x-13)%6, z-(z+25)%6, 6, 1

windows = [tile(s, x, z) for x,z in points for s in seeds]
while len(windows) < args.tiles:
    radius = rng.choice([32,2048,1800000])
    windows.append(tile(rng.randrange(-(1<<63), 1<<63),rng.randint(-radius,radius),rng.randint(-radius,radius)))
windows = windows[:args.tiles]
if args.continuous:
    windows = [(s,7,-31,12,1) for s in seeds]

def keys(window):
    seed,x,z,width,_ = window
    return [(seed,i,j) for i in range(x,x+width) for j in range(z,z+width)]

def batch(exe, folder, requests):
    cmd = [exe, '--batch', 'shared']
    for i,key in enumerate(requests):
        cmd.extend([*map(str,key),folder/str(i)])
    subprocess.run(cmd,check=True,timeout=180)
    for i,key in enumerate(requests):
        data = (folder/str(i)).read_bytes()
        if len(data) != 32768:
            raise RuntimeError(f'Short output for {key}')
        yield key,data

def compare(group):
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)
        raw = subprocess.check_output(['java','-XX:ActiveProcessorCount=2','-Xlog:all=warning:stderr','-Xss32m','-Xmx512m','-cp',f'{root}:beta.jar','Reference','region'],
            input=''.join('%s %s %s %s %s\n'%w for w in group).encode(),timeout=180)
        requests = [k for w in group for k in keys(w)]
        if len(raw) != len(requests)*32768:
            raise RuntimeError(f'Client output length {len(raw)} expected {len(requests)*32768}, head {raw[:96]!r}')
        requests_order = requests.copy()
        local = random.Random(str(group[0]))
        expected = {key:raw[i*32768:(i+1)*32768] for i,key in enumerate(requests)}
        if args.continuous:
            requests_order.sort(key=lambda k:tile(*k))
        else:
            for i in range(0,len(requests),36):
                part = requests[i:i+36]
                local.shuffle(part)
                requests_order[i:i+36] = part
        bad = 0
        counts = Counter()
        for key,data in batch(exe,folder,requests_order):
            ref = expected[key]
            if data == ref:
                continue
            bad += 1
            counts.update((a,b) for a,b in zip(ref,data,strict=True) if a!=b)
            if args.failures:
                name = '_'.join(map(str,key))
                (args.failures/(name+'.java.bin')).write_bytes(ref)
                (args.failures/(name+'.calx.bin')).write_bytes(data)
        print(group[0],len(requests),'chunks,',bad,'mismatches,',sum(counts.values()),'IDs',flush=True)
        return bad, counts

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    exe = root/'dump'
    subprocess.run(['javac','-cp','beta.jar','-d',root,'checks/Reference.java'],check=True)
    source = prepare(root, *args.layout) if args.layout else Path('src')
    subprocess.run(['calx','build','--release','--fuel',source/'dump.calx','-o',exe],check=True)
    # Force collisions in the base, climate and published caches, then revisit
    # every result after interleaving seeds and opposite signed coordinates.
    pressure = [(s,x,z) for s in seeds for x,z in [(0,0),(96,0),(0,-96),(-96,96)]]
    cold = {key:next(batch(exe,root,[key]))[1] for key in pressure}
    shuffled = pressure*4
    rng.shuffle(shuffled)
    for key,data in batch(exe,root,shuffled):
        if data != cold[key]:
            raise SystemExit(f'Order dependent output at {key}')
    print('128 colliding and reseeded requests matched cold starts',flush=True)
    step = 1 if args.continuous else 35
    groups = [windows[i:i+step] for i in range(0,len(windows),step)]
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(compare,groups))
    bad = sum(n for n,_ in results)
    counts = sum((c for _,c in results),Counter())
    print(sum(len(keys(w)) for w in windows),'chunks,',bad,'differing chunks,',sum(counts.values()),'differing IDs')
    if bad:
        print(counts.most_common(20))
        raise SystemExit(1)
