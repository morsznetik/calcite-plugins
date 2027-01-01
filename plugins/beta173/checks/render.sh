#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
root=$PWD
cd "${CALCITE_DATA_DIR:-$root}"
"${CALCITE:-calcite}" --render-generator "$root/beta173.calcite" --seed 5 \
    --slice -128,0,127,0 --y 0,127 --out "$root/build/populated.png"
cd "$root"
echo '9ae3e540bd549476640d2b55d458b619244626171a50597d74c020f4360dfd56  build/populated.png' | sha256sum --check
