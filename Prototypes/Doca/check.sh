#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd ../.. && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
"${CXX:-g++}" -std=c++17 -Wall -Wextra -Werror -ffp-contract=off -I"$root/Tools/OffEngine/shim" \
    -I"$root/Source/DeuBicho/Public" "$root/Source/DeuBicho/Private/HeistRules.cpp" rules.cpp -o "$out/bake"
"$out/bake" > "$out/rules.json"
DOCK_RULES="$out/rules.json" node --test tests/*.test.cjs
