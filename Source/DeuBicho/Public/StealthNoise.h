#pragma once
#include "CoreMinimal.h"

// Núcleo puro (sem UObject) do sistema de ruído: quanto o jogador faz de barulho e se O Fiscal ouve.
// Valores são PLACEHOLDERS de design (cm); ajustar no playtest, não são balanceamento final.
enum class EStealthMove : uint8 { Crouch, Walk, Run };

namespace StealthNoise {
constexpr float BaseHearingRadius = 1500.f; // alcance com loudness 1.0
constexpr float HeavyLootExtra = 0.25f;     // saque pesado soma ruído
constexpr float ThrownObjectLoudness = 1.2f; // distração arremessada

inline float Loudness(EStealthMove Move, bool bCarryingHeavyLoot) {
  const float Base = Move == EStealthMove::Crouch ? 0.25f : Move == EStealthMove::Walk ? 0.5f : 1.f;
  return Base + (bCarryingHeavyLoot ? HeavyLootExtra : 0.f);
}

// Ouve se a distância cabe no raio; sem sqrt. Entradas negativas/NaN contam como não ouvido.
inline bool IsHeard(float Loudness, float DistanceSq, float HearingSensitivity = 1.f) {
  if (!(Loudness > 0.f) || !(DistanceSq >= 0.f) || !(HearingSensitivity > 0.f)) return false;
  const float R = BaseHearingRadius * Loudness * HearingSensitivity;
  return DistanceSq <= R * R;
}
}
