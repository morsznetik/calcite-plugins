#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
stage=$(mktemp -d build/package.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/worlds"
cp -r worlds/plugin.toml worlds/assets "$stage/worlds/"
calx build --target wasm32 --release src/worlds.calx -o "$stage/worlds/plugin.wasm"
if [[ ${WASM_ONLY:-0} == 1 ]]; then
    "${CALCITE:-calcite}" --pack-plugin "$stage/worlds"
    mv "$stage/worlds.calcite" worlds.calcite
    exit 0
fi
mkdir -p "$stage/worlds/native"
case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) arch=x64; cpu=x86-64-v3 ;;
    Linux-aarch64|Linux-arm64) arch=arm64; cpu=armv8-a ;;
    *) echo "Build on Linux x86-64 or ARM64." >&2; exit 1 ;;
esac
calx build --plugin --release --cpu "$cpu" src/worlds.calx -o "build/linux-$arch.so"
cp "build/linux-$arch.so" "$stage/worlds/native/linux-$arch.so"

# For cross builds, supply a matching ARM64 Calx runner and C compiler.
if [[ $arch == x64 && -n ${ARM_CALX:-} ]]; then
    CALX_CC="${ARM_CC:?Set ARM_CC to an ARM64 compiler wrapper}" bash "$ARM_CALX" \
        build --plugin --release --cpu armv8-a src/worlds.calx -o build/linux-arm64.so
    cp build/linux-arm64.so "$stage/worlds/native/"
fi
for lib in "$stage"/worlds/native/*.so; do
    machine=$(LC_ALL=C readelf -h "$lib" | awk '/Machine:/ {print $NF}')
    case "${lib##*/}:$machine" in
        linux-x64.so:X86-64|linux-arm64.so:AArch64) ;;
        *) echo "Unexpected architecture for $lib" >&2; exit 1 ;;
    esac
done
"${CALCITE:-calcite}" --pack-plugin "$stage/worlds"
mv "$stage/worlds.calcite" worlds.calcite
sha256sum worlds.calcite
