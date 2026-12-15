#pragma once
#include "CoreMinimal.h"

// Máquina de estados de alerta d'O Fiscal, pura (sem UObject), alimentada por audição/visão.
// Tempos são PLACEHOLDERS de design (segundos).
enum class EFiscalState : uint8 { Patrol, Investigate, Chase, Search };

struct FFiscalAlert {
  static constexpr float InvestigateTime = 4.f;
  static constexpr float ChaseMemoryTime = 3.f; // continua perseguindo após perder de vista
  static constexpr float SearchTime = 6.f;

  EFiscalState State = EFiscalState::Patrol;
  float Timer = 0.f;

  void Tick(float Dt, bool bHeard, bool bSees) {
    if (!(Dt > 0.f)) return; // Dt inválido/NaN não avança o estado
    if (bSees) { State = EFiscalState::Chase; Timer = ChaseMemoryTime; return; }
    if (bHeard && (State == EFiscalState::Patrol || State == EFiscalState::Search)) {
      State = EFiscalState::Investigate; Timer = InvestigateTime; return;
    }
    if (State == EFiscalState::Patrol) return;
    Timer -= Dt;
    if (Timer > 0.f) return;
    if (State == EFiscalState::Chase) { State = EFiscalState::Search; Timer = SearchTime; }
    else State = EFiscalState::Patrol; // Investigate ou Search esgotados
  }
};
