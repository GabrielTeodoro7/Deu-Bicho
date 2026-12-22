#pragma once
#include "CoreMinimal.h"
#include "GameTime.h"

// Extração unificada (substitui as 6 versões dos protótipos gt/): decide O RESULTADO e QUANTO TEMPO segurar.
// Tempo em segundos; valores são PLACEHOLDERS de design. Abandonar alguém nunca é mais rápido nem mais bem pago.
enum class EExtractionOutcome : uint8 { None, Perfect, Partial, Emergency, MissionIncomplete, Defeat };

struct FExtractionConfig {
  float StandardHoldSeconds = 5.f;
  float ManualHoldSeconds = 8.f;     // saída sem energia: manivela manual, mais lenta
  int32 PartialMinLootPercent = 50;  // abaixo disso nenhuma saída conta como sucesso
};

struct FExtractionInput {
  int32 Extractable = 0;    // aptos dentro da zona (mais carregados cujo carregador está na zona)
  int32 CarriedOut = 0;     // subconjunto de Extractable: caídos levados nos braços (salvo, mas não é "perfeita")
  int32 AbleOutside = 0;    // aptos fora da zona: ficariam para trás
  int32 Incapacitated = 0;  // caídos, capturados ou em recuperação: ficariam para trás
  int32 Dead = 0;           // baixas sem recuperação em andamento
  int32 LootPercent = 0;    // saque garantido / meta, em %
  bool bObjectivesDone = false;
  bool bExitPowered = true;
  bool bContested = false;  // ameaça na zona (ex.: Fiscal em perseguição)
};

struct FExtractionEval {
  bool bCanHold = false;
  EExtractionOutcome Outcome = EExtractionOutcome::None;
  float RequiredSeconds = 0.f;
};

namespace ExtractionRules {
inline FExtractionEval Evaluate(const FExtractionInput& In, const FExtractionConfig& Cfg = FExtractionConfig()) {
  FExtractionEval E;
  if (In.Extractable <= 0 || In.bContested) return E;
  E.bCanHold = true;
  E.RequiredSeconds = In.bExitPowered ? Cfg.StandardHoldSeconds : Cfg.ManualHoldSeconds;
  if (!(E.RequiredSeconds > 0.f)) E.RequiredSeconds = 5.f; // config inválida/NaN nunca vira extração instantânea
  const bool bLeftBehind = In.AbleOutside > 0 || In.Incapacitated > 0;
  if (!In.bObjectivesDone || In.LootPercent < Cfg.PartialMinLootPercent) E.Outcome = EExtractionOutcome::MissionIncomplete; // emergência não vale sem objetivo obrigatório
  else if (bLeftBehind) E.Outcome = EExtractionOutcome::Emergency;
  else if (In.Dead == 0 && In.CarriedOut == 0 && In.LootPercent >= 100) E.Outcome = EExtractionOutcome::Perfect;
  else E.Outcome = EExtractionOutcome::Partial;
  return E;
}
}

// Cronômetro: reinicia quando o resultado ou o tempo exigido mudam (equipe, energia, captura...), mas o passo atual
// JÁ conta (corrige o bug do 1º tick perdido do ExtractionGate dos protótipos).
struct FExtractionHold {
  float Elapsed = 0.f;
  float Required = 0.f;
  EExtractionOutcome Outcome = EExtractionOutcome::None;

  void Reset() { Elapsed = 0.f; Required = 0.f; Outcome = EExtractionOutcome::None; }
  bool Tick(float Dt, const FExtractionEval& E) {
    if (!E.bCanHold || !(E.RequiredSeconds > 0.f)) { Reset(); return false; }
    if (E.Outcome != Outcome || E.RequiredSeconds != Required) { Elapsed = 0.f; Outcome = E.Outcome; Required = E.RequiredSeconds; }
    Elapsed += GameTime::Step(Dt);
    if (Elapsed > Required) Elapsed = Required;
    return Elapsed >= Required;
  }
  float Progress() const { return Required > 0.f ? Elapsed / Required : 0.f; }
};

// Pontos por resultado: monotônico (Perfeita > Parcial > Emergência > Incompleta > Derrota) e cada abandonado custa.
namespace ExtractionScore {
constexpr int32 AbandonPenaltyPoints = 150; // PLACEHOLDER
inline int32 MultiplierPercent(EExtractionOutcome O) {
  switch (O) {
    case EExtractionOutcome::Perfect: return 100;
    case EExtractionOutcome::Partial: return 70;
    case EExtractionOutcome::Emergency: return 40;
    case EExtractionOutcome::MissionIncomplete: return 10;
    default: return 0;
  }
}
inline int64 Points(EExtractionOutcome O, int64 LootDelivered, int32 Abandoned) {
  if (LootDelivered < 0) LootDelivered = 0;
  if (Abandoned < 0) Abandoned = 0;
  const int64 Base = LootDelivered * MultiplierPercent(O); // 100 pontos por unidade de saque a 100%
  const int64 Penalty = static_cast<int64>(Abandoned) * AbandonPenaltyPoints;
  return Base > Penalty ? Base - Penalty : 0;
}
}
