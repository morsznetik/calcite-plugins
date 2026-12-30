#!/bin/bash
set -eu
cd "$(dirname "$0")"
case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) arch=x64; cpu=x86-64-v3 ;;
    Linux-aarch64|Linux-arm64) arch=arm64; cpu=armv8-a ;;
    *) echo "This build requires Linux x86-64 or ARM64. Calx armv7-linux supports executables only." >&2; exit 1 ;;
esac
mkdir -p build beta173/native
calx build --plugin --release --cpu "$cpu" src/beta173.calx -o build/beta173.so
case "$(LC_ALL=C readelf -h build/beta173.so | awk '/Machine:/ {print $NF}'):$arch" in
    X86-64:x64|AArch64:arm64) ;;
    *) echo "Plugin machine type does not match the selected platform" >&2; exit 1 ;;
esac
cp build/beta173.so "beta173/native/linux-$arch.so"
"${CALCITE:-calcite}" --pack-plugin beta173
