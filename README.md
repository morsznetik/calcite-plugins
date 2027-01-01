# Calcite plugins

| Plugin | ID | Purpose |
| --- | --- | --- |
| [Aragonite](plugins/aragonite/README.md) | `worlds` | Create and manage additional worlds, control access and travel between them. |
| [Beta 1.7.3 World Generation](plugins/beta173/README.md) | `beta173` | Generate Beta terrain in the vanilla Overworld and Nether. |

Install either plugin independently. Aragonite uses the `/worlds` command, the `worlds.*` permissions and the `worlds` save namespace. Installing both plugins does not make Beta terrain available in additional worlds.

## Building

Put Calx on PATH and set `CALCITE` to an absolute path to the Calcite executable. Check each plugin's README for its toolchain and platform requirements. From this directory, run the command for the plugin you want.

```sh
bash plugins/aragonite/build.sh
bash plugins/beta173/build.sh
```

Each build writes its own package in the plugin directory. Each plugin vendors the SDK it was built against. Keep its manifest, SDK notice, version, tests and release artifacts together. Release each plugin separately and use plugin-specific tags such as `aragonite/v0.3.0` or `beta173/v0.11.3`.

## Verification

Follow [Aragonite's test procedure](plugins/aragonite/TESTING.md). For Beta, run `bash plugins/beta173/checks/run.sh quick` with the build tools available. Each SDK's license applies to that SDK only.
