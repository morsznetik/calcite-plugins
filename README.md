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

## Desktop packages

Aragonite builds include WebAssembly and the current Linux architecture. Set
`WASM_ONLY=1` for a portable sandboxed package. To add native Windows and
macOS builds for both x64 and ARM64, use Zig (tested with 0.17.1), LLVM
tools including wasm-ld and llvm-strip, and unzip on Linux.

```sh
bash build-desktop.sh aragonite
```

The script compiles Calx's generated C and the matching runtime for each
target. Use a clean build directory without personal paths. Set `CALX_RUNTIME`
if the runtime is outside the compiler installation. On x64, set `ARM_CALX`
and `ARM_CC` as described in Aragonite's instructions to include Linux ARM64.
Check the archive for all six libraries and `plugin.wasm` before distribution.

Install one intact archive per plugin. On hosts that prefer Wasm for unlisted
plugins, review the native code and add the desired IDs to `trusted-plugins`
in `calcite.properties` to opt into native execution. An explicit `wasm-plugins`
selection takes precedence. Check the startup log for the backend in use.
Native code runs inside the server process. Wasm needs the matching Wasmtime
library beside Calcite. Cross-compilation alone does not establish platform
compatibility or equal performance.

## Verification

Follow [Aragonite's test procedure](plugins/aragonite/TESTING.md). For Beta, run `bash plugins/beta173/checks/run.sh quick` with the build tools available. Each SDK's license applies to that SDK only.
