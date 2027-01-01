"""Compare Calx generation to Beta 1.7.3 or its saved reference hashes."""
from hashlib import sha1, sha256
import gzip
import os
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import random
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

cases = [(seed, x, z)
         for seed in [5, 0, -135789, 123456789012345, -9223372036854775808]
         for x, z in [(i, 0) for i in range(-8, 8)] +
                     [(3, -8), (123, 45), (29, -70), (-521, 601), (784426, 0), (-784426, 0),
                      (-1039721, -1284875), (1750000, -1500000)]]
rng = random.Random(18)
for seed, count, radius in [(73, 150, 1800000), (-24, 150, 1800000), (57, 200, 2000)]:
    cases.extend((seed, rng.randrange(-radius, radius), rng.randrange(-radius, radius))
                 for _ in range(count))

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("stage", nargs="?", choices=["base", "populated", "details"], default="base")
parser.add_argument("--large", action="store_true", help="extend the original 620 cases to 10,000")
parser.add_argument("--failures", type=Path, help="write mismatched reference chunks for diagnosis")
parser.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
parser.add_argument("--frozen", action="store_true", help="use saved Beta hashes without Java")
parser.add_argument("--cases", type=Path, help="custom rows of seed, chunk X, chunk Z separated by spaces")
parser.add_argument("--record", type=Path, help="save fresh Java reference hashes to a new file")
args = parser.parse_args()
if args.jobs < 1 or (args.frozen and (args.record or args.failures)):
    parser.error("use positive --jobs and run --record or --failures with the client")
if args.stage == "populated" and (args.frozen or args.record):
    parser.error("use details for populated regression hashes")
mode = [] if args.stage == "base" else [args.stage]
if args.large:
    for _ in range(134):
        seed = rng.randrange(-(1 << 63), 1 << 63)
        for radius in (2048, 1800000):
            cases.extend((seed, rng.randrange(-radius, radius), rng.randrange(-radius, radius))
                         for _ in range(35))
if args.cases:
    cases = [tuple(map(int, line.split())) for line in args.cases.read_text().splitlines() if line.strip()]
    if not cases or any(len(row) != 3 for row in cases):
        parser.error("expected at least one seed X Z triple")
if args.failures:
    args.failures.mkdir(parents=True, exist_ok=False)

def records(raw, count):
    """Split the unpadded Java stream. Each entity has a two-byte position."""
    pos = 0
    for _ in range(count):
        start = pos
        pos += 32768
        if args.stage == "details":
            pos += 16384 + 256
            while raw[pos:pos+2] != b"\xff\xff":
                pos += 5 if raw[pos+2] else 111
            pos += 2
        if pos > len(raw):
            raise ValueError("short reference record")
        yield raw[start:pos]
    if pos != len(raw):
        raise ValueError("trailing reference data")

def fields(data):
    yield "blocks", data[:32768]
    if args.stage == "details":
        yield "metadata", data[32768:49152]
        yield "biomes", data[49152:49408]
        yield "dungeons", data[49408:]

def digest(data):
    return sha256(data).hexdigest()

frozen = {}
if args.frozen:
    with gzip.open(f"checks/{args.stage}.sha256.gz", "rt") as source:
        for line in source:
            seed, x, z, checksum = line.split()
            frozen[int(seed), int(x), int(z)] = checksum
    if not set(cases) <= frozen.keys():
        parser.error("missing frozen cases, run against beta.jar")
elif sha1(Path("beta.jar").read_bytes()).hexdigest() != "43db9b498cb67058d2e12d394e6507722e71bb45":
    parser.error("expected the unmodified Beta 1.7.3 client")

with TemporaryDirectory() as temp:
    if not args.frozen:
        subprocess.run(["javac", "-cp", "beta.jar", "-d", temp, "checks/Reference.java"], check=True)
    subprocess.run(["calx", "build", "--release", "src/dump.calx", "-o", f"{temp}/dump"], check=True)

    def compare(batch):
        counts, differences, hashes = Counter(), [], []
        if not args.frozen:
            data = "".join(f"{seed} {x} {z}\n" for seed, x, z in batch)
            raw = subprocess.check_output(["java", "-Xss32m", "-Xmx256m", "-cp", f"{temp}:beta.jar",
                                           "Reference", *mode], input=data.encode())
            expected = list(records(raw, len(batch)))
        with TemporaryDirectory(dir=temp) as work:
            # Several requests per process exercise the same cache as the server.
            cmd = [f"{temp}/dump", "--batch", args.stage]
            for i, case in enumerate(batch):
                cmd.extend([*map(str, case), Path(work) / str(i)])
            subprocess.run(cmd, check=True)
            for i, case in enumerate(batch):
                key = " ".join(map(str, case))
                chunk = Path(work) / str(i)
                actual = chunk.read_bytes()
                chunk.unlink()
                counts.update(actual[:32768])
                if args.frozen:
                    if digest(actual) != frozen[case]:
                        differences.append((key, "record hash changed"))
                    continue
                reference = expected[i]
                if args.record:
                    hashes.append(f"{key} {digest(reference)}\n")
                if actual == reference:
                    continue
                if args.failures:
                    (args.failures / key).write_bytes(reference)
                errors = []
                for (field, a), (_, b) in zip(fields(actual), fields(reference), strict=True):
                    if a == b:
                        continue
                    indices = [j for j, (u, v) in enumerate(zip(a, b)) if u != v]
                    if len(a) != len(b):
                        errors.append(f"{field} length {len(a)} expected {len(b)}")
                    if indices:
                        j = indices[0]
                        loc = (j // 2048, j % 128, j // 128 % 16) if field == "blocks" else j
                        errors.append(f"{field} {len(indices)} differing bytes, first at {loc} got {a[j]} expected {b[j]}")
                differences.append((key, ", ".join(errors)))
        return counts, differences, hashes

    totals, failures, rows = Counter(), [], []
    size = min(420, (len(cases) + args.jobs - 1) // args.jobs)
    batches = [cases[i:i+size] for i in range(0, len(cases), size)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for counts, differences, hashes in pool.map(compare, batches):
            totals.update(counts)
            failures.extend(differences)
            rows.extend(hashes)
    if args.record:
        with args.record.open("xb") as target:
            target.write(gzip.compress("".join(rows).encode(), mtime=0))
    for key, message in failures:
        print(key, message)
    print("Calx block counts", sorted(totals.items()))
    print(f"{args.stage} {len(cases)-len(failures)}/{len(cases)} chunks matched across "
          f"{len(set(seed for seed, _, _ in cases))} seeds")
    raise SystemExit(bool(failures))
