#!/usr/bin/env bash
set -eu
for pair in '0 112,-496,303,-305' '-9223372036854775808 -32,-32,31,31' '9223372036854775807 12550784,-32,12550847,31' '5 -12550848,12550784,-12550785,12550847'; do
 read -r seed area <<< "$pair"
 echo "$seed $area"
 "${CALCITE:-calcite}" --check-generator beta173.calcite --seed "$seed" --area "$area" --workers 1,4,8
done
