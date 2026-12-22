#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
"${CXX:-g++}" -std=c++17 -Wall -Wextra -Werror -ITools/OffEngine/shim -ISource/DeuBicho/Public \
  Source/DeuBicho/Private/HeistRules.cpp Tools/OffEngine/Play.cpp -o "$out/turno"
"$out/turno" "$@"
