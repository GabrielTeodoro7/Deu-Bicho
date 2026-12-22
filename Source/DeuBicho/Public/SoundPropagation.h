#pragma once
#include "CoreMinimal.h"
#include "StealthNoise.h"

// Propagação sonora através de obstáculos, pura: o mundo informa o que o som atravessa (portas, paredes, vidro...)
// e o ruído efetivo cai a cada obstáculo. Fatores são PLACEHOLDERS de design; o caminho vem de raycast/portais na Unreal
// (o DockFloor::Hears dos protótipos ignora paredes: este módulo é o que deve substituí-lo).
enum class ESoundObstacle : uint8 { None, OpenDoor, ClosedDoor, Glass, Shelf, Wall, ThickWall };

namespace SoundPropagation {
constexpr int32 MaxObstacles = 16;

inline float Attenuation(ESoundObstacle O) {
  switch (O) {
    case ESoundObstacle::OpenDoor: return 1.f;      // porta aberta não atrapalha
    case ESoundObstacle::ClosedDoor: return 0.55f;
    case ESoundObstacle::Glass: return 0.7f;
    case ESoundObstacle::Shelf: return 0.85f;
    case ESoundObstacle::Wall: return 0.35f;
    case ESoundObstacle::ThickWall: return 0.15f;
    default: return 1.f;
  }
}
// Entrada inválida (ruído NaN/negativo, caminho nulo, obstáculos demais) vira silêncio, nunca "ouve tudo".
inline float EffectiveLoudness(float Loudness, const ESoundObstacle* Path, int32 Count) {
  if (!std::isfinite(Loudness) || !(Loudness > 0.f) || Count < 0 || Count > MaxObstacles || (Count > 0 && !Path)) return 0.f;
  float L = Loudness;
  for (int32 i = 0; i < Count; ++i) L *= Attenuation(Path[i]);
  return L;
}
inline bool IsHeard(float Loudness, float DistanceSq, const ESoundObstacle* Path, int32 Count, float HearingSensitivity = 1.f) {
  return StealthNoise::IsHeard(EffectiveLoudness(Loudness, Path, Count), DistanceSq, HearingSensitivity);
}
}
