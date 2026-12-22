#pragma once
#include "CoreMinimal.h"
#include "GameTime.h"

// Interação temporizada EXCLUSIVA por alvo (unifica as 4 reanimações dos protótipos gt/ e vale para resgate).
// Um alvo tem no máximo um ajudante; um ajudante ajuda no máximo um alvo. Tempos em segundos (PLACEHOLDERS).
enum class EAssistKind : uint8 { None, Revive, Rescue, SelfRevive };
enum class EAssistResult : uint8 { Started, InvalidIndex, InvalidKind, TargetBusy, HelperBusy, HelperUnable, TargetInvalidState, TooFar, NoMedkit };

struct FAssistConfig {
  float ReviveSeconds = 3.f;       // referência do design; configurável
  float RescueSeconds = 5.f;
  float SelfReviveSeconds = 6.f;   // sozinho é mais lento que com ajuda
  float MedkitTimeFactor = 0.5f;   // kit médico acelera a reanimação
  float ThreatSpeedFactor = 0.5f;  // inimigo perto atrapalha
  float MaxDistance = 200.f;
};

struct FAssist {
  EAssistKind Kind = EAssistKind::None;
  int32 Helper = -1;
  float Progress = 0.f;
  float Required = 0.f;
  bool bMedkit = false;
  bool bThreat = false;
};

struct FAssistController {
  FAssist Slots[4]; // indexado pelo alvo

  bool HelperBusy(int32 Helper) const { for (const FAssist& A : Slots) if (A.Kind != EAssistKind::None && A.Helper == Helper) return true; return false; }

  EAssistResult Begin(EAssistKind Kind, int32 Helper, int32 Target, bool bMedkit, const FAssistConfig& Cfg) {
    if (Helper < 0 || Helper >= 4 || Target < 0 || Target >= 4) return EAssistResult::InvalidIndex;
    if (Kind == EAssistKind::None || static_cast<uint8>(Kind) > static_cast<uint8>(EAssistKind::SelfRevive)) return EAssistResult::InvalidKind;
    if ((Kind == EAssistKind::SelfRevive) != (Helper == Target)) return EAssistResult::InvalidKind;
    if (Slots[Target].Kind != EAssistKind::None) return EAssistResult::TargetBusy;
    if (HelperBusy(Helper)) return EAssistResult::HelperBusy;
    float Req = Kind == EAssistKind::Revive ? Cfg.ReviveSeconds : Kind == EAssistKind::Rescue ? Cfg.RescueSeconds : Cfg.SelfReviveSeconds;
    const bool bUseMedkit = bMedkit && Kind == EAssistKind::Revive;
    if (bUseMedkit) Req *= Cfg.MedkitTimeFactor;
    if (!(Req > 0.f)) Req = 3.f; // config inválida nunca vira ação instantânea
    Slots[Target] = FAssist{Kind, Helper, 0.f, Req, bUseMedkit, false};
    return EAssistResult::Started;
  }
  void SetThreat(int32 Target, bool bThreat) { if (Target >= 0 && Target < 4) Slots[Target].bThreat = bThreat; }
  // true quando terminou
  bool Advance(int32 Target, float Dt, const FAssistConfig& Cfg) {
    if (Target < 0 || Target >= 4 || Slots[Target].Kind == EAssistKind::None) return false;
    FAssist& A = Slots[Target];
    float Speed = A.bThreat ? Cfg.ThreatSpeedFactor : 1.f;
    if (!(Speed > 0.f)) Speed = 0.f;
    A.Progress += GameTime::Step(Dt) * Speed;
    return A.Progress >= A.Required;
  }
  void Cancel(int32 Target) { if (Target >= 0 && Target < 4) Slots[Target] = FAssist{}; }
};
