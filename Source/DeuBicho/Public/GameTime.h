#pragma once
#include "CoreMinimal.h"
#include <cmath>

// Unidade de tempo de gameplay: SEGUNDOS (float; relógio do servidor em double). Conversões explícitas aqui,
// nunca dependentes da taxa de quadros. Valores inválidos viram 0 (a ação simplesmente não avança).
namespace GameTime {
constexpr float MaxStepSeconds = 1.f; // um engasgo longo não avança mais que isso por passo (placeholder)

inline float Step(float Dt) {
  if (!std::isfinite(Dt) || !(Dt > 0.f)) return 0.f;
  return Dt > MaxStepSeconds ? MaxStepSeconds : Dt;
}
inline float FromMs(int64 Ms) { return Ms <= 0 ? 0.f : static_cast<float>(Ms) / 1000.f; }
inline float FromTicks(int64 Ticks, float TickRateHz) {
  if (Ticks <= 0 || !std::isfinite(TickRateHz) || !(TickRateHz > 0.f)) return 0.f;
  return static_cast<float>(Ticks) / TickRateHz;
}
}
