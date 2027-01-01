"""Compare all 32,768 Nether IDs per case, including moving and still lava."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path


cases = ["0 0 0", "5 -2 4", "57 0 0", "0 15 -22"]
cases.extend(Path("checks/regressions.txt").read_text().splitlines())
client = "--client" in sys.argv
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    if client:
        subprocess.run(["javac", "-cp", "beta.jar", "-d", root, "checks/Reference.java"], check=True)
    if "--dump" in sys.argv:
        dump = sys.argv[sys.argv.index("--dump") + 1]
    else:
        dump = root / "dump"
        subprocess.run(["calx", "build", "--release", "src/dump.calx", "-o", dump], check=True)
    for mode in ("nether-base", "nether"):
        if client:
            data = subprocess.check_output(
                ["java", "-Xss32m", "-cp", f"{root}:beta.jar", "Reference", mode],
                input=("\n".join(cases)+"\n").encode())
            if len(data) != 32768 * len(cases):
                raise SystemExit("Incomplete Nether reference")
        else:
            hashes = Path(f"checks/{mode}.sha256").read_text().splitlines()
            if len(hashes) != len(cases):
                raise SystemExit("Incomplete Nether fixtures")
        for offset in range(0, len(cases), 16):
            batch = range(offset, min(offset + 16, len(cases)))
            args = [dump, "--batch", mode]
            for i in batch:
                args.extend([*cases[i].split(), root / str(i)])
            subprocess.run(args, check=True)
            for i in batch:
                raw = (root / str(i)).read_bytes()
                if client:
                    same = raw == data[i*32768:(i+1)*32768]
                else:
                    same = hashlib.sha256(raw).hexdigest() == hashes[i]
                if not same:
                    raise SystemExit(f"{mode} mismatch at {cases[i]}")
        print(f"{mode} matched {len(cases)} chunks")
