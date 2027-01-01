# Beta 1.7.3 World Generation for Calcite

[Download 0.11.3 from the Calcite Marketplace](https://calcitemc.com/plugins/beta173)

This server plugin generates Beta-style Overworld and Nether terrain from a numeric seed. Players can join with an unmodified client. The End keeps its existing generator.

## Build from source

On Linux, install Calx, Calcite, a C11 compiler, binutils and Python 3.10 or later. Put `calx` and `calcite` on your PATH, or set `CALCITE` to the absolute path of the Calcite executable.

```sh
bash build.sh
bash checks/run.sh quick
```

The build produces `beta173.calcite` for the current machine. The quick checks use saved reference data. Only the optional direct comparisons need a locally installed Beta client.

## Source and attribution

The generator is implemented in Calx with native C helpers. The offline Java harness runs the original client generator to compare results under controlled chunk loading orders. This directory excludes the game client, game assets and generated worlds.

The bundled [Calcite SDK](https://github.com/ellipog/calcite/tree/e143d10ca191b319703cf048024002b21c523dff/plugins/sdk) is distributed under its [MIT license](sdk/LICENSE). That license applies to the SDK only. No separate license is granted here for the plugin code.

This is an unofficial project. It is not affiliated with or endorsed by Mojang or Microsoft.

## Installation

Use Calcite with the population SDK and worldgen configuration API 1.46 or newer. Copy `beta173.calcite` to the server's plugins directory and start Calcite with a fresh Overworld and the same numeric seed. Existing chunks stay unchanged. The marketplace package contains native Linux libraries for x86-64 (x86-64-v3) and ARM64 (ARMv8-A). Strict mode requires trusting beta173 and granting providers.

The local build script builds for the current machine. For a combined release, build the same revision on each architecture and stage both libraries in a clean package directory under `native/` with `plugin.toml` and `assets/`. Pack that directory with Calcite's `--pack-plugin`. Keep the resulting release separate from per-machine builds.

The Overworld covers Y 0 through 127, including terrain, caves, beaches, lakes, ores, trees, ground cover, springs, snow, dungeon rooms, loot and spawners. The Nether generates netherrack caverns, bedrock, lava, soul sand, gravel, fire, glowstone and mushrooms over the same height range. Both dimensions suppress modern structures and features. The End is unchanged.

## Nether generation

Use a fresh Nether. Already generated chunks keep their old terrain, and Calcite can reject changing the provider of an existing dimension. Back up saves before upgrading. Nether Wastes represents the single Beta Nether biome. Mob behavior, portals and later gameplay ticks follow the host.

Each 4x4 output tile assembles a 6x6 square in increasing X then Z order. Workers can generate terrain in parallel. The cache stores the surface random state with each chunk so the 5x5 decoration origins always resume from the last chunk in load order. Neighboring chunks share writes within the tile. A different exploration order can move decorations, and features can stop at tile boundaries. The Overworld layout options only affect the Overworld.

Run `python3 checks/integration.py previous.calcite beta173.calcite minecraft:the_nether` to compare six alternating 576-chunk height renders. The timings include Calcite startup and PNG output.

Run `python3 checks/nether.py` with Calx on PATH for frozen block ID comparisons or add `--client` with the local Beta client JAR and JDK available. Both stages check 140 chunks. These comparisons cover the specified loading order, not fluid metadata or subsequent ticks.

## Calcite integration

Use Beta as the sole terrain provider for the Overworld and Nether. Version 0.11.3 accepts 0.11.0, 0.11.1 and 0.11.2 worlds and saved 0.9.x and 0.10.x Overworld plans. Existing saved biomes are left alone.

When Calcite advertises `complete_worldgen` on ABI 1.105 or later, the plugin claims only the complete stage. It submits nonempty terrain sections and dungeon entities in one invocation per chunk. A 16-entry biome plane supplies all omitted air sections. [Calcite PR #2426](https://github.com/ellipog/calcite/pull/2426) at e143d10 offers this mode only in single-plugin `--render-generator` and `--check-generator` runs.

Live servers and older hosts use staged replacement. Calcite preserves finer vanilla boundaries when the supplied quart ID equals the original. The plugin initializes air sections with an intermediate biome outside the Beta mapping, then explicitly replaces every quart in the surface stage. This costs extra section writes. Both paths use the same Beta climate sample at local offsets (2, 2) in each 4×4 column, repeated through the full world height.

Use `python3 checks/integration.py path/to/previous.calcite beta173.calcite` only when both releases should produce identical height maps. Version 0.8.0 corrects plant drops, cached skylight and immediate fluid updates. Some blocks can change even when rendered heights are identical.

## Shared population

By default, each 6×6 output tile uses one mutable 8×8 terrain region. Population starts one chunk northwest of the tile and visits 7×7 origins in increasing X then Z order. Trees, ground cover, lakes and springs see the effects of earlier placements. Each tile starts its own world-seeded tick stream. This keeps output independent of worker scheduling. A first request can generate a whole tile. Subsequent requests reuse the completed blocks with their chest and spawner records. A chunk with more than four records bypasses the finished cache.

The grid is anchored at chunk (13, −25), the first output chunk in the reported vanilla window. The same layout repeats every six chunks on both axes for all seeds. The constants in `src/layout.calx` supply the default offer. Calcite saves the anchor, dimensions and ordered origins with the world when generation starts. Later requests decode the world's plan and run it with fresh terrain and tick state on a cache miss. The finished cache compares every plan byte alongside seed and coordinates. Only the requested chunk is submitted to Calcite. Each pass requires a complete square of 1–12 output chunks per side with the leading row and column of origins. Invalid plans fail generation.

Version 0.8.0 did not store this plan. A custom build's old anchor and width cannot be inferred from existing chunks. Use a fresh world and choose the matching package before generating terrain. Changing the grid changes which placements and tick draws happen before each chunk. Mixing generated chunks from different releases can create seams. Use a fresh world for comparison.

### Reproducing a different population history

The Calcite stage includes chunk coordinates but does not tell the plugin which neighboring chunks were populated first in a particular Beta save. Select one layout per world. The default package preserves the original 6×6 history. For the continuous 12×12 test, use the alternative package built by this command.

```sh
bash build-world.sh 7 -31 12
```

The arguments are the first published chunk X, first published chunk Z and square width (1–12). This produces `beta173-7--31-12.calcite` in a separate build, without changing the default plugin. Install one package only. The 12×12 package starts population at (6, −32), visits 13×13 origins and publishes X 7–18, Z −31 through −20. This pattern repeats across the world. Larger tiles do more work on a cold miss. Arbitrary exploration orders and subsequent gameplay updates are outside this model.

## Performance

The optimized build skips fully contained ore spheres, narrows candidate blocks to their centers and lets waiting workers help other active tiles with the same seed. In paired 576-chunk renders on the complete API, the previous and optimized packages took 0.695 s and 0.645 s median. All six height PNGs matched. Alternating the optimized build with Calcite default over the same six seeds gave 0.647 s (890 chunks/s) and 1.435 s (401 chunks/s). The 1,000 chunks/s goal requires 0.576 s. Timings include process startup and PNG output. Compare within each run because laptop speeds vary.

In an earlier run, six alternating 576-chunk height renders on the laptop gave medians of 0.620 s for 0.10.0 and 1.226 s for the default generator on e143d10. A separate staged-only comparison on 64eda69 took 3.651 s for 0.10.0 and 2.591 s for 0.9.0. All six height maps were byte-identical between plugin versions on both hosts. These are offline render timings including startup. Live throughput has not been measured.

The Linux x86-64 library reserves about 157 MiB of zero-initialized storage, including separate 48×48 terrain and finished chunk caches. Workers can help generate base chunks, wait up to 500 ms, then retry the cache and generate privately if necessary. Neither cached blocks nor integer dungeon records contain pointers into the Calcite invocation heap.

Use `python3 checks/bench.py` for one-worker 12×12 areas without the host. For the packaged benchmark set CALCITE and run `python3 checks/integration.py old.calcite beta173.calcite`. It alternates process order over six seeds, compares the heights PNGs and includes startup and rendering. Results depend on CPU and worker scheduling.

On this Linux x86-64 laptop, median wall time for a 576-chunk packaged height render fell from 3.612 s in 0.7.0 to 2.875 s in 0.8.0. All six PNGs matched. Alternating the standalone builds for three runs each gave median single-worker populated throughput of 471 and 534 chunks/s respectively across 15 timed samples per build. Both benchmarks used the default layout. These are offline measurements.

## Regression tests

With Calx, a C11 compiler and Python 3.10 or later, run from the project root.

```sh
bash checks/run.sh quick
bash checks/run.sh full
```

The quick suite covers 136 cases selected for previous failures, extreme seeds and the Far Lands. The full suite checks 10,000 isolated chunks across 142 seeds. All suites also run the shared-region tests. Use `bash checks/run.sh original` to isolate the original 620 cases. Each suite builds release executables from the current source, checks both generation stages and validates the plugin's dungeon NBT encoder. The cache test compares cold requests with repeated chunks, adjacent chunks, colliding coordinates and seed changes in one process. The packing test checks all 32,768 positions with synthetic state IDs and checks the buffer boundaries. Any mismatch fails the command.

The compressed SHA-256 files contain one Java reference digest per seed and chunk coordinate. The base digest covers all 32,768 legacy block IDs. The details digest covers populated IDs, packed metadata for every position, 256 biome classifications and ordered dungeon records. The separate NBT test checks 228 chest inventories and 145 spawners in 178 chunks against the saved client records. It compares all occupied slots, item variants and quantities, mob types and initial delays.

## Compare directly with the client

Install JDK 21 and link the unmodified Beta 1.7.3 client as `beta.jar` in the project root. Only the direct tests need Java. The verifier checks the client's SHA-1 against Mojang's version manifest. The JAR is excluded from both deliverables.

```sh
bash checks/run.sh client
python3 checks/plans.py
# Requires Pillow and CALCITE set to the host under test
python3 checks/biomes.py
python3 checks/verify.py details --cases checks/regressions.txt --failures build/repro
```

Use a new failures directory for each run. Each row of a cases file contains a signed decimal seed, chunk X and chunk Z separated by spaces. Use `--jobs 4` on smaller machines. The direct comparison reports the first differing position or byte in each field. For an ID-only comparison use `python3 checks/verify.py populated --large`. To audit a frozen baseline, pass `--record build/new.sha256.gz` to a direct base or details run with `--large`. This writes only client hashes and refuses to overwrite an existing file. Investigate differences before changing the checked-in baselines.

## Build and smoke test

The source archive includes the SDK from Calcite e143d10ca191b319703cf048024002b21c523dff. Tested with Calx 55c20296bf1a and Linux x86-64 hosts built from that commit and 64eda69. Set CALCITE to the executable if it is outside PATH.

```sh
bash build.sh
bash checks/render.sh
```

The renderer needs an initialized Calcite data cache. Set CALCITE_DATA_DIR to the directory containing that cache if it lives outside this project. The renderer test checks a 16-chunk vertical slice on seed 5 against the PNG produced by the tested Calcite build. Changes to Calcite colors or PNG encoding can affect that check independently of generation.

## Scope of verification

The packaged biome test compares six 384×384 maps and a 384×384 vertical slice against the Java climate samples converted to Calcite biome colors. Run it on both a complete-capable host and a staged host. On the staged host 0.9.0 had 1,260 surface mismatches. Both 0.10.0 paths had zero in these samples. On a disposable copy of a 0.9.0 save, 64 freshly generated chunks matched Java at all 6,291,456 stored biome positions with the same 4×4 sampling rule.

The plan test compares all 144 output chunks for eight seeds in both forward and reverse origin order against the offline Java client. It alternates plans in the same process per seed to catch cache contamination. The 2,304 block-ID comparisons include a skylight regression under leaves over ice on seed 57. Reversing origin order changed 1,067 of the 1,152 paired chunks. Changing worker traversal must preserve the output for any one fixed plan.

The 10,000-case comparison matched 327,680,000 block IDs per stage. The populated comparison also matched all metadata, 2,560,000 biome classifications and 373 block entity records. These are sampled checks under fixed conditions.

The 10,000 historic cases use isolated four-origin population to retain coverage of the original algorithms. Run `python3 checks/regions.py --client` to verify the frozen shared-region hashes against the local Java client. The suite compares 594 production chunks in both forward and reverse order, including all 1,179,648 block IDs in the original seed 0 window. It also reproduces the 244 historical chunks with their original explicit bounds, including the older 4×4 layout.

The vanilla client itself produced 65 different IDs between the former 4×4 runs and the 6×6 run near X 251, Z −352. The default package follows the latter run. All 36 chunks match its original full-block hashes. Each neighboring tile is checked against its own population history. An exploration that crosses these boundaries in a single continuous vanilla world may produce different results. Longer flows, lighting history and later ticks can also affect the result. The Java reference disables queued lighting updates.

Comparisons use Beta data before modern block conversion. Calcite uses modern biome equivalents sampled at 4×4 resolution, modern leaf behavior and uncarved pumpkins. It handles lighting, spawning and gameplay. Offline rendering exercises the packaged plugin. Earlier 0.9.0 live tests used a disposable seed 0 world on Calcite 64eda69 with two local bots, peaceful creative mode, view distance 4, simulation distance 3 and random ticks disabled for comparison. Across two clean restarts and a confirmed unload and reload of 156 chunks, saved blocks, biomes, heightmaps, lighting, seven stocked chests and four spawners had no unexplained changes. A temporary gold block at (251, 125, −351) survived restart. After removal, all 64 original sample chunks matched the baseline again. Moving bots sometimes lacked a full view while chunks streamed in. Both kept a full view during the stationary check. A separate short test on a copy of that world used Normal survival and random tick speed 3. Covered grass converted to dirt. Calcite recovered from two forced worker process kills during fresh terrain generation with the supervisor intact. The saved plan, player inventories, three test blocks and dungeon records survived a subsequent clean restart. All 512 distant test chunks were readable, full and marked lit. The original bots needed a fresh login after the first crash. Both bots with configuration handshake support resumed automatically after the second. These tests do not cover power loss, guaranteed recovery of unflushed changes or prolonged survival play.

## Phone builds

Use a clean source extraction on Linux ARM64 with Calx, binutils and the matching Calcite SDK. The build script selects baseline ARMv8-A on ARM64 and checks the ELF machine type before packaging. The Galaxy S9 server requires baseline ARMv8-A without mandatory LSE instructions. Verify on the device before enabling in a live world. This release was tested on Linux x86-64. Calx armv7-linux currently builds standalone executables only, so a 32-bit ARM plugin is unavailable.

## Stress tests

Use a fresh output directory for each run. These checks fail on every block ID difference. The first three commands sample 10,080 chunks, 12,600 chunks and 1,152 chunks respectively. They include repeated extreme seeds and coordinates, so the samples overlap.

```sh
python3 checks/stress.py --failures build/random-failures
python3 checks/stress.py --rng 984637 --tiles 350 --failures build/expanded-failures
python3 checks/stress.py --continuous --layout 7 -31 12 --failures build/continuous-failures
bash checks/stress-render.sh
```

All three matching-history checks passed with the local client on Linux x86-64. The 18 previously failing chunks from the two randomized suites have permanent client hashes in `checks/edge.sha256`. The collision test compares 128 shuffled requests with cold starts. The packaged test checks repeatability with 1, 4 and 8 workers and reverse traversal on 192 chunks including the Far Lands and signed seed extremes.

For a deliberately conflicting history, run `python3 checks/stress.py --continuous` with no layout argument. This compares the default four independent 6×6 regions against a single continuous 12×12 client run. The test retains its nonzero exit on disagreement. It found 8,236 differences in 103 of 1,152 chunks with those conflicting histories, including 17 positions in the original 36 chunks on seed 0. With the continuous layout the same 1,152 chunks matched exactly. Both histories can generate different blocks for the same coordinates. Passing the matching-layout tests does not establish parity for arbitrary exploration.
