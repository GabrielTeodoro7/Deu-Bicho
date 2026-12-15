#!/usr/bin/env bash
# Compila o HeistRules.cpp real com shims (sem Unreal) e roda as checagens. Uso: Tools/OffEngine/run.sh
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="$(mktemp -d)"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Source/DeuBicho/Private/HeistRules.cpp" "$R/Tools/OffEngine/HeistRulesHarness.cpp" -o "$O/h" && "$O/h"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Tools/OffEngine/StealthNoiseHarness.cpp" -o "$O/s" && "$O/s"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Tools/OffEngine/FiscalAlertHarness.cpp" -o "$O/f" && "$O/f"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Tools/OffEngine/StealthVisionHarness.cpp" -o "$O/v" && "$O/v"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Tools/OffEngine/StealthScenarioHarness.cpp" -o "$O/c" && "$O/c"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Source/DeuBicho/Private/HeistRules.cpp" "$R/Tools/OffEngine/LootBagHarness.cpp" -o "$O/l" && "$O/l"
g++ -std=c++17 -Wall -Wextra -ffp-contract=off -I"$R/Tools/OffEngine/shim" -I"$R/Source/DeuBicho/Public" \
  "$R/Source/DeuBicho/Private/HeistRules.cpp" "$R/Tools/OffEngine/HeistRoundHarness.cpp" -o "$O/r" && "$O/r"
