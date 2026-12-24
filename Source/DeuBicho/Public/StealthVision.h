#pragma once
#include "CoreMinimal.h"

// Visão d'O Fiscal, pura: linha de visão + alcance; esconder-se reduz muito o alcance.
// Valores são PLACEHOLDERS de design (cm).
namespace StealthVision {
constexpr float SightRange = 1800.f;
constexpr float HiddenDetectRange = 150.f; // escondido: só vê se estiver quase em cima

inline bool CanSee(float DistanceSq, bool bHasLineOfSight, bool bTargetHidden) {
  if (!bHasLineOfSight || !(DistanceSq >= 0.f)) return false; // NaN/negativo = não vê
  const float R = bTargetHidden ? HiddenDetectRange : SightRange;
  return DistanceSq <= R * R;
}
}
