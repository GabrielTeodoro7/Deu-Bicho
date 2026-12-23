#!/usr/bin/env bash
# Compile each harness separately against the real rules, without Unreal.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
flags=(-std=c++17 -O1 -Wall -Wextra -Werror -ffp-contract=off)
if [[ ${SANITIZE:-0} == 1 ]]; then
  flags+=(-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all -g -no-pie)
fi
for test in "$root"/Tools/OffEngine/*Harness.cpp "$root/Prototypes/ExtractionHold/test.cpp"; do
  echo "Running ${test#"$root"/}"
  "${CXX:-g++}" "${flags[@]}" -I"$root/Tools/OffEngine/shim" -I"$root/Source/DeuBicho/Public" \
    "$root/Source/DeuBicho/Private/HeistRules.cpp" "$test" -o "$out/check"
  "$out/check"
done
