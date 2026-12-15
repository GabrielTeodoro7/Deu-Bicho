#pragma once
#include "CoreMinimal.h"
#include "StealthNoise.h"

// Eventos de ruído no plano (cm). O Fiscal investiga o evento audível mais alto; o arremesso (distração) vence passos.
struct FNoiseEvent { float X = 0.f, Y = 0.f, Loudness = 0.f; };

// Índice do evento a investigar, ou -1 se nenhum é audível (ou entrada inválida). Empate de volume: o mais perto.
inline int32 PickLoudestAudible(const FNoiseEvent* Events, int32 Count, float FiscalX, float FiscalY) {
  if (!Events || Count <= 0) return -1;
  int32 Best = -1; float BestDistSq = 0.f;
  for (int32 i = 0; i < Count; ++i) {
    const float dx = Events[i].X - FiscalX, dy = Events[i].Y - FiscalY, DistSq = dx * dx + dy * dy;
    if (!StealthNoise::IsHeard(Events[i].Loudness, DistSq)) continue;
    if (Best < 0 || Events[i].Loudness > Events[Best].Loudness
        || (Events[i].Loudness == Events[Best].Loudness && DistSq < BestDistSq)) { Best = i; BestDistSq = DistSq; }
  }
  return Best;
}
