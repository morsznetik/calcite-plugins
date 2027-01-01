#!/usr/bin/env bash
# Run from a Linux Calx installation with Zig's bundled macOS and Windows headers.
set -euo pipefail
cd "$(dirname "$0")"
case ${1:-} in
    aragonite) id=worlds ;;
    *) echo "Usage: bash build-desktop.sh aragonite" >&2; exit 2 ;;
esac
cd "plugins/$1"
rt=${CALX_RUNTIME:-$(dirname "$(realpath "$(command -v calx)")")/../runtime}
test -r "$rt/calx_rt.h"
WASM_ONLY=0 bash build.sh
stage=$(mktemp -d "$PWD/build/desktop.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
unzip -q "$id.calcite" -d "$stage/$id"
llvm-strip --strip-debug "$stage/$id/native/"*.so
calx emit-c --plugin --release "src/$id.calx" -o "$stage/generated"

# Both plugins use fixed-width ABI types. Compile the runtime and SDK for
# each target too, so the C compiler supplies its calling convention and TLS.
sources=("$rt"/calx_{alloc,case,float,format,fparse,fs,rt,rt_data,rt_par,rt_sys,text,trace,zlib}.c
         sdk/native/calcite_v1_native.c "$stage"/generated/*.c)
for arch in x64 arm64; do
    cpu=x86_64
    if [[ $arch == arm64 ]]; then cpu=aarch64; fi
    for os in windows macos; do
        if [[ $os == windows ]]; then
            target=$cpu-windows-gnu
            suffix=dll
            libs=(-Wl,--gc-sections -lapi-ms-win-core-synch-l1-2-0 -lws2_32 -lbcrypt -ladvapi32 -luserenv -lshell32 -lole32)
        else
            # Zig otherwise defaults to macOS 15, excluding older Intel Macs.
            target=$cpu-macos.11.0
            suffix=dylib
            libs=(-Wl,-dead_strip "-Wl,-install_name,@rpath/$id-$os-$arch.$suffix")
        fi
        out="$stage/$os-$arch.$suffix"
        zig cc -target "$target" -shared -s -std=gnu17 -O3 -fwrapv -ffp-contract=off \
            -fno-math-errno -fno-trapping-math -ffunction-sections -fdata-sections \
            -fsigned-char -fvisibility=hidden -w -DCX_STATICLIB -DCX_CDYLIB -DCX_PLUGIN \
            -D_CRT_SECURE_NO_WARNINGS -I"$rt" -Isdk/include "${sources[@]}" "${libs[@]}" -o "$out"
        # Keep import libraries and generated headers outside the plugin.
        mv "$out" "$stage/$id/native/"
    done
done
"${CALCITE:-calcite}" --pack-plugin "$stage/$id"
mv "$stage/$id.calcite" "$id.calcite"
sha256sum "$id.calcite"
