#!/usr/bin/env bash
# Build the same plugin for a different, fixed world population history.
set -euo pipefail
cd "$(dirname "$0")"
if [[ $# != 3 ]]; then
    echo "Usage: bash build-world.sh FIRST_CHUNK_X FIRST_CHUNK_Z WIDTH" >&2
    exit 2
fi
mkdir -p build
work=$(mktemp -d "$PWD/build/world.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
python3 checks/world_layout.py "$work" "$@"
mkdir "$work/beta173"
cp beta173/plugin.toml "$work/beta173/"
cp -R beta173/assets "$work/beta173/"
cp build.sh "$work/"
bash "$work/build.sh"
cp "$work/beta173.calcite" "beta173-$1-$2-$3.calcite"
