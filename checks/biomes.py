"""Compare Calcite's rendered quart cells with independently sampled Java climate."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

# Calcite render/colors.calx, in Reference.biomes order.
colors = [
    bytes.fromhex(c)
    for c in (
        "4f8a10",
        "64a06a",
        "2f7a35",
        "90b8b0",
        "f0c850",
        "90b65a",
        "f2f6f8",
        "4c6b4f",
        "bdb25f",
        "d9cb74",
    )
]
seeds = [5, 57, -135789, 0, 1729, 42]
cases = [(seed, x, z) for seed in seeds for x in range(-12, 12) for z in range(-12, 12)]
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(
        ["javac", "-cp", "beta.jar", "-d", tmp, "checks/Reference.java"], check=True
    )
    data = subprocess.check_output(
        [
            "java",
            "-Xss32m",
            "-cp",
            tmp + os.pathsep + "beta.jar",
            "Reference",
            "biomes",
        ],
        input="".join("%s %s %s\n" % c for c in cases).encode(),
    )
    if len(data) != 256 * len(cases):
        raise SystemExit("Incomplete Java climate output")
    errors = 0
    for seed in seeds:
        path = Path(tmp) / "map.png"
        subprocess.run(
            [
                os.environ["CALCITE"],
                "--render-generator",
                sys.argv[1] if len(sys.argv) > 1 else "beta173.calcite",
                "--seed",
                str(seed),
                "--view",
                "biomes",
                "--area",
                "-192,-192,191,191",
                "--out",
                path,
            ],
            check=True,
        )
        im = Image.open(path).convert("RGB")
        if im.size != (384, 384):
            raise SystemExit("Unexpected render size")
        pixels = im.load()
        bad = 0
        for k, (s, x, z) in enumerate(cases):
            if s != seed:
                continue
            for dx in range(16):
                for dz in range(16):
                    px, pz = x * 16 + dx, z * 16 + dz
                    idx = 256 * k + ((dx // 4) * 4 + 2) * 16 + (dz // 4) * 4 + 2
                    expected = colors[data[idx]]
                    actual = bytes(pixels[px + 192, pz + 192])
                    if actual != expected:
                        if bad == 0:
                            print(
                                "First mismatch",
                                seed,
                                px,
                                pz,
                                expected.hex(),
                                actual.hex(),
                            )
                        bad += 1
        print(seed, bad, "mismatches", flush=True)
        errors += bad
    # Exercise omitted sections and the full height of written sections at
    # a boundary that leaked through the old staged provider on seed 5.
    subprocess.run(
        [
            os.environ["CALCITE"],
            "--render-generator",
            sys.argv[1] if len(sys.argv) > 1 else "beta173.calcite",
            "--seed",
            "5",
            "--view",
            "biomes",
            "--slice",
            "-192,12,191,12",
            "--y",
            "-64,319",
            "--out",
            path,
        ],
        check=True,
    )
    im = Image.open(path).convert("RGB")
    if im.size != (384, 384):
        raise SystemExit("Unexpected slice size")
    for px in range(384):
        k = cases.index((5, px // 16 - 12, 0))
        color = colors[data[k * 256 + (px % 16 // 4 * 4 + 2) * 16 + 14]]
        # Calcite blends biome colors with 60% white where blocks are clear.
        pale = bytes(v + (255 - v) * 60 // 100 for v in color)
        for py in range(384):
            actual = bytes(im.getpixel((px, py)))
            if actual not in (color, pale):
                raise SystemExit(
                    f"Slice mismatch at {px - 192},{319 - py},12: {actual.hex()} vs {color.hex()}"
                )
    print("147456 full-height biome slice pixels matched")
    print(errors, "differences across", len(data), "rendered biome pixels")
    sys.exit(int(errors != 0))
