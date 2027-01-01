#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -x build/toolchain/bin/calx ]]; then
    export PATH="$PWD/build/toolchain/bin:$PATH"
fi
case "${1:-quick}" in
    quick) options=(--cases checks/regressions.txt --frozen) ;;
    original) options=(--frozen) ;;
    full) options=(--large --frozen) ;;
    client) options=(--large) ;;
    *) echo "Usage: bash checks/run.sh [quick|original|full|client]" >&2; exit 2 ;;
esac
for stage in base details; do
    python3 checks/verify.py "$stage" "${options[@]}"
done
if [[ ${1:-quick} == client ]]; then
    python3 checks/nether.py --client
else
    python3 checks/nether.py
fi
python3 checks/tags.py
python3 checks/cache.py
"${CC:-cc}" -std=c11 -O2 checks/pack.c src/cache.c -o build/check-pack
build/check-pack
"${CC:-cc}" -std=c11 -O2 checks/flight.c src/cache.c -o build/check-flight
build/check-flight
if [[ ${1:-quick} == client ]]; then
    python3 checks/regions.py --client
else
    python3 checks/regions.py
fi
