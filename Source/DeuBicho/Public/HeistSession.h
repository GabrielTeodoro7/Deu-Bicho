#pragma once
#include "CoreMinimal.h"
#include "AssistController.h"
#include "CrewSurvival.h"
#include "ExtractionRules.h"
#include "GameTime.h"
#include "HeistRound.h"
#include "LootBag.h"
#include "LootInteraction.h"
#include "LootRegistry.h"
#include "StealthNoise.h"

// Sessão do assalto v2, pura e AUTORITATIVA (servidor): equipe (CrewSurvival), saque (LootRegistry + mochilas),
// reanimação/resgate exclusivos, carregar, captura, recuperação pós-morte, desconexão, extração e derrota.
// Cada operação valida e devolve false/resultado sem mudar nada se for inválida. Tempo em segundos via Tick(Dt).
// Valores marcados PLACEHOLDER são decisões de design em aberto. Nada aqui foi validado dentro da Unreal.
struct FCarryEffects { float Speed = 1.f; float StaminaDrain = 1.f; float Visibility = 1.f; bool bCanUseEquipment = true; };

struct FHeistSession {
  static constexpr float DisconnectGraceSeconds = 30.f; // PLACEHOLDER: depois disso o ausente é dado como perdido
  static constexpr int32 MaxRecoveries = 2;             // PLACEHOLDER: recuperações pós-morte por missão
  static constexpr int32 MaxMedkits = 3;

  FSurvivalConfig SurvivalCfg;
  FAssistConfig AssistCfg;
  FExtractionConfig ExtractionCfg;
  FHeistRound Round;
  FLootRegistry Loot;
  FLootBag Bags[4];
  FCrewSurvival Crew[4];
  FAssistController Assist;
  FExtractionHold Hold;
  EExtractionOutcome Outcome = EExtractionOutcome::None;
  int64 Reward = 0;
  bool bInZone[4] = {false, false, false, false};
  bool bConnected[4] = {true, true, true, true};
  int32 Carrying[4] = {-1, -1, -1, -1};
  int32 CarriedBy[4] = {-1, -1, -1, -1};
  int32 MedKits[4] = {0, 0, 0, 0};
  int32 SelfRevives[4] = {0, 0, 0, 0};
  int32 Confinement[4] = {-1, -1, -1, -1};
  bool bRecoveredOnce[4] = {false, false, false, false};
  float AwayFor[4] = {0.f, 0.f, 0.f, 0.f};
  int32 ObjectivesRequired = 0;
  int32 ObjectivesDone = 0;
  int32 RecoveryTokens = 0;
  int32 RecoveriesUsed = 0;
  bool bExitPowered = true;
  bool bThreat = false;
  int32 Humans = 0; // 0 = sem Start(): toda operação é rejeitada

  void Start(int32 LootTarget, int32 InHumans, int32 InObjectives = 0, int32 InRecoveryTokens = 1) {
    Round.Start(LootTarget, InHumans);
    Humans = Round.CrewAlive;
    Loot = FLootRegistry{}; Assist = FAssistController{}; Hold = FExtractionHold{};
    Outcome = EExtractionOutcome::None; Reward = 0;
    ObjectivesRequired = InObjectives < 0 ? 0 : InObjectives; ObjectivesDone = 0;
    RecoveryTokens = FMath::Clamp(InRecoveryTokens, 0, MaxRecoveries); RecoveriesUsed = 0;
    bExitPowered = true; bThreat = false;
    for (int32 i = 0; i < 4; ++i) {
      Bags[i] = FLootBag{}; Crew[i].Init(SurvivalCfg);
      bInZone[i] = false; bConnected[i] = true; Carrying[i] = -1; CarriedBy[i] = -1; Confinement[i] = -1;
      MedKits[i] = 0; SelfRevives[i] = Humans == 1 ? 1 : 0; // solo: 1 autorreanimação (PLACEHOLDER)
      bRecoveredOnce[i] = false; AwayFor[i] = 0.f;
    }
  }

  // ---- saque ----
  bool PickUp(int32 Member, int32 ItemId, float ItemDistanceSq) {
    if (!CanLoot(Member)) return false;
    const int32 i = Loot.Find(ItemId);
    if (i < 0 || Loot.Items[i].State != ELootState::World) return false; // já pego/entregue por alguém
    if (!LootInteraction::TryPickUp(Bags[Member], ItemDistanceSq, Loot.Items[i].Value, Loot.Items[i].bHeavy)) return false;
    Loot.Items[i].State = ELootState::Carried; Loot.Items[i].Owner = Member;
    return true;
  }
  // Devolve o valor entregue (0 se nada).
  int32 Deliver(int32 Member, float ZoneDistanceSq) {
    if (!CanAct(Member)) return 0;
    const int32 Value = LootInteraction::TryDeliver(Bags[Member], ZoneDistanceSq);
    if (Value <= 0) return 0;
    MarkDelivered(Member);
    Round.OnLootDelivered(TotalDelivered());
    return Value;
  }
  int32 TotalDelivered() const {
    int64 Sum = 0;
    for (int32 i = 0; i < 4; ++i) Sum += Bags[i].Delivered;
    return Sum > 0x7fffffff ? 0x7fffffff : static_cast<int32>(Sum);
  }

  // ---- eventos do mundo (o servidor decide; aqui só as regras) ----
  bool Damage(int32 Member, float Amount) {
    if (!Active() || !Valid(Member)) return false;
    if (!Mutate(Member, [&](FCrewSurvival& C) { return C.Damage(Amount); })) return false;
    if (Crew[Member].IsAble()) CancelAssistsBy(Member); // ser atingido interrompe quem está ajudando
    return true;
  }
  bool Capture(int32 Member, int32 ConfinementId) {
    if (!Active() || !Valid(Member)) return false;
    if (!Mutate(Member, [](FCrewSurvival& C) { return C.Capture(); })) return false;
    Confinement[Member] = ConfinementId;
    return true;
  }
  bool TryEscape(int32 Member, bool bSuccess) {
    if (!Active() || !Valid(Member) || !bConnected[Member]) return false;
    return Mutate(Member, [&](FCrewSurvival& C) { return C.TryEscape(bSuccess); });
  }
  void SetInZone(int32 Member, bool bInside) { if (Valid(Member)) bInZone[Member] = bInside; }
  void SetExitPowered(bool bOn) { bExitPowered = bOn; }
  void SetThreat(bool bOn) { bThreat = bOn; }
  void CompleteObjective() { if (Active() && ObjectivesDone < ObjectivesRequired) ++ObjectivesDone; }
  void GiveMedkit(int32 Member, int32 N = 1) { if (Valid(Member) && N > 0) MedKits[Member] = FMath::Clamp(MedKits[Member] + N, 0, MaxMedkits); }
  void AddRecoveryToken() { if (Active() && RecoveryTokens < MaxRecoveries) ++RecoveryTokens; }

  // ---- ajuda: reanimar, resgatar, autorreanimar, estabilizar, carregar ----
  EAssistResult BeginRevive(int32 Helper, int32 Target, float DistSq, bool bMedkit) {
    if (!Active() || !Valid(Helper) || !Valid(Target) || Helper == Target) return EAssistResult::InvalidIndex;
    if (!CanLoot(Helper)) return EAssistResult::HelperUnable;
    if (Crew[Target].State != ECrewState::Downed || !bConnected[Target]) return EAssistResult::TargetInvalidState;
    if (!InReach(DistSq)) return EAssistResult::TooFar;
    if (bMedkit && MedKits[Helper] <= 0) return EAssistResult::NoMedkit;
    const EAssistResult R = Assist.Begin(EAssistKind::Revive, Helper, Target, bMedkit, AssistCfg);
    if (R == EAssistResult::Started) Crew[Target].BeginRevive();
    return R;
  }
  EAssistResult BeginRescue(int32 Helper, int32 Target, float DistSq) {
    if (!Active() || !Valid(Helper) || !Valid(Target) || Helper == Target) return EAssistResult::InvalidIndex;
    if (!CanLoot(Helper)) return EAssistResult::HelperUnable;
    if (Crew[Target].State != ECrewState::Captured || !bConnected[Target]) return EAssistResult::TargetInvalidState;
    if (!InReach(DistSq)) return EAssistResult::TooFar;
    return Assist.Begin(EAssistKind::Rescue, Helper, Target, false, AssistCfg);
  }
  EAssistResult BeginSelfRevive(int32 Member) {
    if (!Active() || !Valid(Member)) return EAssistResult::InvalidIndex;
    if (!bConnected[Member] || SelfRevives[Member] <= 0) return EAssistResult::NoMedkit;
    if (Crew[Member].State != ECrewState::Downed) return EAssistResult::TargetInvalidState;
    const EAssistResult R = Assist.Begin(EAssistKind::SelfRevive, Member, Member, false, AssistCfg);
    if (R == EAssistResult::Started) Crew[Member].BeginRevive();
    return R;
  }
  // O servidor informa a distância ajudante-alvo a cada passo; longe demais interrompe (progresso perdido).
  void ReportAssistDistance(int32 Target, float DistSq) {
    if (Valid(Target) && Assist.Slots[Target].Kind != EAssistKind::None && Assist.Slots[Target].Kind != EAssistKind::SelfRevive && !InReach(DistSq)) CancelAssist(Target);
  }
  void SetAssistThreat(int32 Target, bool bOn) { if (Valid(Target)) Assist.SetThreat(Target, bOn); }
  // Kit médico estanca o sangramento de um caído/carregado/em recuperação; quem carrega não pode (mãos ocupadas).
  bool Stabilize(int32 Helper, int32 Target, float DistSq) {
    if (!CanLoot(Helper) || !Valid(Target) || Helper == Target || Assist.HelperBusy(Helper) || MedKits[Helper] <= 0 || !InReach(DistSq)) return false;
    if (!Crew[Target].Stabilize()) return false;
    --MedKits[Helper];
    return true;
  }
  // Carregar um caído: exige mãos livres, então derruba o item pesado (a escolha saque x amigo).
  bool BeginCarry(int32 Carrier, int32 Target, float DistSq) {
    if (!CanLoot(Carrier) || !Valid(Target) || Carrier == Target || !InReach(DistSq)) return false;
    if (Crew[Target].State != ECrewState::Downed || Assist.Slots[Target].Kind != EAssistKind::None) return false;
    if (Assist.HelperBusy(Carrier)) return false;
    ReleaseItems(Carrier, true);
    if (!Crew[Target].BeginCarry()) return false;
    Carrying[Carrier] = Target; CarriedBy[Target] = Carrier;
    return true;
  }
  bool EndCarry(int32 Carrier) {
    if (!Active() || !Valid(Carrier) || Carrying[Carrier] < 0) return false;
    DropCarry(Carrier);
    return true;
  }

  // ---- recuperação pós-morte: custa um recurso raro, exige instalação ligada e alguém vivo para operá-la ----
  // O morto volta com a mochila VAZIA (o saque já foi ao mundo na morte): nada se duplica.
  bool RecoverDead(int32 Member, bool bStationPowered) {
    if (!Active() || !Valid(Member) || !bConnected[Member] || Crew[Member].State != ECrewState::Dead) return false;
    if (!bStationPowered || RecoveryTokens <= 0 || RecoveriesUsed >= MaxRecoveries || bRecoveredOnce[Member] || !AnyAbleConnected()) return false;
    if (!Crew[Member].Recover()) return false;
    --RecoveryTokens; ++RecoveriesUsed; bRecoveredOnce[Member] = true;
    return true;
  }

  // ---- rede ----
  bool Disconnect(int32 Member) {
    if (!Active() || !Valid(Member) || !bConnected[Member]) return false;
    bConnected[Member] = false; AwayFor[Member] = 0.f;
    CancelAssistsBy(Member);
    if (Assist.Slots[Member].Kind != EAssistKind::None) CancelAssist(Member);
    if (Carrying[Member] >= 0) DropCarry(Member);
    if (CarriedBy[Member] >= 0) DropCarry(CarriedBy[Member]);
    ReleaseItems(Member, true); // mãos soltam; a mochila fica durante a tolerância
    return true;
  }
  bool Reconnect(int32 Member) {
    if (!Active() || !Valid(Member) || bConnected[Member]) return false;
    bConnected[Member] = true; AwayFor[Member] = 0.f;
    return true;
  }

  // ---- tempo ----
  void Tick(float RawDt) {
    if (!Active()) return;
    const float Dt = GameTime::Step(RawDt);
    if (Dt <= 0.f) return;
    for (int32 m = 0; m < Humans; ++m) {
      const ECrewState Before = Crew[m].State;
      Crew[m].Tick(Dt);
      if (Crew[m].State != Before) OnStateEntered(m);
      if (!bConnected[m] && Crew[m].IsAble()) { // caído/capturado ausente segue o próprio relógio (sangrar/confinamento)
        AwayFor[m] += Dt;
        if (AwayFor[m] >= DisconnectGraceSeconds) Mutate(m, [](FCrewSurvival& C) { return C.Die(); });
      }
    }
    for (int32 t = 0; t < Humans; ++t) {
      const FAssist A = Assist.Slots[t];
      if (A.Kind == EAssistKind::None) continue;
      const bool bHelperOk = A.Kind == EAssistKind::SelfRevive ? bConnected[t] : CanLoot(A.Helper);
      const ECrewState Need = A.Kind == EAssistKind::Rescue ? ECrewState::Captured : ECrewState::Recovering;
      if (!bHelperOk || Crew[t].State != Need) { CancelAssist(t); continue; }
      if (Assist.Advance(t, Dt, AssistCfg)) CompleteAssist(t, A);
    }
    if (!AnyLegitPath()) { Conclude(EExtractionOutcome::Defeat, 0); return; }
    const FExtractionInput In = BuildInput();
    const FExtractionEval E = ExtractionRules::Evaluate(In, ExtractionCfg);
    if (Hold.Tick(Dt, E)) Finalize(In, E.Outcome); // decidido AGORA com o estado atual: revalida por construção
  }

  // ---- efeitos para os outros sistemas ----
  float Loudness(int32 Member, EStealthMove Move) const {
    return StealthNoise::Loudness(Move, Valid(Member) && (Bags[Member].bCarryingHeavy || Carrying[Member] >= 0));
  }
  FCarryEffects EffectsFor(int32 Member) const { // PLACEHOLDERS
    FCarryEffects E;
    if (!Valid(Member)) return E;
    if (Carrying[Member] >= 0) { E.Speed = 0.6f; E.StaminaDrain = 2.f; E.Visibility = 1.25f; E.bCanUseEquipment = false; }
    else if (Bags[Member].bCarryingHeavy) { E.Speed = 0.85f; E.StaminaDrain = 1.25f; }
    return E;
  }

  // ---- invariantes: nenhum item sem lugar/dono, nenhum vínculo quebrado, nenhum estado impossível ----
  bool Consistent(int32* FailLine = nullptr) const { // FailLine: qual verificação falhou (diagnóstico)
    auto Fail = [FailLine](int32 Line) { if (FailLine) *FailLine = Line; return false; };
    if (Humans < 0 || Humans > 4) return Fail(__LINE__);
    int64 Carried[4] = {0, 0, 0, 0}, ItemsCarried[4] = {0, 0, 0, 0}, Delivered = 0;
    for (int32 i = 0; i < Loot.Count; ++i) {
      const FLootItem& It = Loot.Items[i];
      if (It.Id <= 0 || It.Value <= 0) return Fail(__LINE__);
      if (It.State == ELootState::World || It.State == ELootState::Delivered) { if (It.Owner != -1) return Fail(__LINE__); }
      else { if (It.Owner < 0 || It.Owner >= Humans) return Fail(__LINE__); Carried[It.Owner] += It.Value; ++ItemsCarried[It.Owner]; }
      if (It.State == ELootState::Delivered) Delivered += It.Value;
    }
    int64 BagDelivered = 0;
    for (int32 m = 0; m < 4; ++m) {
      if (Carried[m] != Bags[m].Carried) return Fail(__LINE__);
      if (Bags[m].bCarryingHeavy && ItemsCarried[m] != 1) return Fail(__LINE__);
      BagDelivered += Bags[m].Delivered;
      if (m >= Humans) continue;
      const ECrewState S = Crew[m].State;
      if (!Crew[m].Valid()) return Fail(__LINE__);
      if ((S == ECrewState::Captured || S == ECrewState::Dead) && Bags[m].Carried != 0) return Fail(__LINE__);
      if ((S == ECrewState::Downed || S == ECrewState::Carried || S == ECrewState::Recovering) && Bags[m].bCarryingHeavy) return Fail(__LINE__);
      if (S == ECrewState::Carried && CarriedBy[m] < 0) return Fail(__LINE__);
      if (Carrying[m] >= 0) {
        const int32 T = Carrying[m];
        if (T >= Humans || T == m || CarriedBy[T] != m || Crew[T].State != ECrewState::Carried || !Crew[m].IsAble()) return Fail(__LINE__);
      }
      if (CarriedBy[m] >= 0 && (CarriedBy[m] >= Humans || Carrying[CarriedBy[m]] != m)) return Fail(__LINE__);
      if (MedKits[m] < 0 || MedKits[m] > MaxMedkits || SelfRevives[m] < 0) return Fail(__LINE__);
    }
    if (Delivered != BagDelivered) return Fail(__LINE__);
    for (int32 t = 0; t < 4; ++t) {
      const FAssist& A = Assist.Slots[t];
      if (A.Kind == EAssistKind::None) { if (t < Humans && Crew[t].State == ECrewState::Recovering) return Fail(__LINE__); continue; }
      if (t >= Humans || A.Helper < 0 || A.Helper >= Humans) return Fail(__LINE__);
      for (int32 u = t + 1; u < 4; ++u) if (Assist.Slots[u].Kind != EAssistKind::None && Assist.Slots[u].Helper == A.Helper) return Fail(__LINE__); // 1 ajudante, 1 alvo
      if (A.Kind == EAssistKind::Rescue) { if (Crew[t].State != ECrewState::Captured || A.Helper == t || !Crew[A.Helper].IsAble()) return Fail(__LINE__); }
      else if (Crew[t].State != ECrewState::Recovering) return Fail(__LINE__);
      if (A.Kind == EAssistKind::Revive && (A.Helper == t || !Crew[A.Helper].IsAble())) return Fail(__LINE__);
      if (A.Kind == EAssistKind::SelfRevive && A.Helper != t) return Fail(__LINE__);
    }
    if (RecoveryTokens < 0 || RecoveriesUsed < 0 || RecoveriesUsed > MaxRecoveries) return Fail(__LINE__);
    const bool bWinOutcome = Outcome == EExtractionOutcome::Perfect || Outcome == EExtractionOutcome::Partial || Outcome == EExtractionOutcome::Emergency;
    if (Round.Result == EHeistResult::InProgress) { if (Outcome != EExtractionOutcome::None) return Fail(__LINE__); }
    else if (Round.Result == EHeistResult::Won) { if (!bWinOutcome) return Fail(__LINE__); }
    else if (Outcome != EExtractionOutcome::MissionIncomplete && Outcome != EExtractionOutcome::Defeat) return Fail(__LINE__);
    for (int32 m = 0; m < Humans; ++m) if (Crew[m].State == ECrewState::Extracted && Round.Result == EHeistResult::InProgress) return Fail(__LINE__);
    return true;
  }

private:
  bool Active() const { return Humans > 0 && Round.Result == EHeistResult::InProgress; }
  bool Valid(int32 M) const { return M >= 0 && M < Humans; }
  bool CanAct(int32 M) const { return Active() && Valid(M) && bConnected[M] && Crew[M].IsAble(); }
  bool CanLoot(int32 M) const { return CanAct(M) && Carrying[M] < 0; } // mãos ocupadas carregando alguém
  bool InReach(float DistSq) const { return std::isfinite(DistSq) && DistSq >= 0.f && DistSq <= AssistCfg.MaxDistance * AssistCfg.MaxDistance; }
  bool AnyAbleConnected() const { for (int32 m = 0; m < Humans; ++m) if (bConnected[m] && Crew[m].IsAble()) return true; return false; }

  template <class F> bool Mutate(int32 M, F Fn) {
    const ECrewState Before = Crew[M].State;
    const bool bOk = Fn(Crew[M]);
    if (Crew[M].State != Before) OnStateEntered(M);
    return bOk;
  }
  // Efeitos de entrar em Caído/Capturado/Morto: soltar o que segura, soltar o saque, parar de ajudar e de carregar.
  void OnStateEntered(int32 M) {
    const ECrewState S = Crew[M].State;
    const FAssist& Slot = Assist.Slots[M]; // ajuda sobre ele só vale enquanto o estado combina (fuga/morte/captura acabam com ela)
    if (Slot.Kind != EAssistKind::None && S != (Slot.Kind == EAssistKind::Rescue ? ECrewState::Captured : ECrewState::Recovering)) CancelAssist(M);
    if (S == ECrewState::Downed) ReleaseItems(M, true);               // derruba o item na mão; a mochila fica
    if (S == ECrewState::Captured || S == ECrewState::Dead) ReleaseItems(M, false); // saque recuperável volta ao mundo (uma vez)
    if (S == ECrewState::Downed || S == ECrewState::Captured || S == ECrewState::Dead) {
      CancelAssistsBy(M);
      if (Carrying[M] >= 0) DropCarry(M);
    }
    if (S == ECrewState::Captured || S == ECrewState::Dead) {
      if (CarriedBy[M] >= 0) { Carrying[CarriedBy[M]] = -1; CarriedBy[M] = -1; }
    }
  }
  void ReleaseItems(int32 M, bool bHeldOnly) {
    for (int32 i = 0; i < Loot.Count; ++i) {
      FLootItem& It = Loot.Items[i];
      if (It.State == ELootState::Carried && It.Owner == M && (!bHeldOnly || It.bHeavy)) { It.State = ELootState::World; It.Owner = -1; }
    }
    if (!bHeldOnly || Bags[M].bCarryingHeavy) Bags[M].DropAll(); // pesado ocupa a mochila inteira
  }
  void MarkDelivered(int32 M) {
    for (int32 i = 0; i < Loot.Count; ++i)
      if (Loot.Items[i].State == ELootState::Carried && Loot.Items[i].Owner == M) { Loot.Items[i].State = ELootState::Delivered; Loot.Items[i].Owner = -1; }
  }
  void CancelAssist(int32 Target) {
    const EAssistKind K = Assist.Slots[Target].Kind;
    if (K == EAssistKind::Revive || K == EAssistKind::SelfRevive) Crew[Target].InterruptRevive();
    Assist.Cancel(Target);
  }
  void CancelAssistsBy(int32 Helper) {
    for (int32 t = 0; t < 4; ++t) if (t != Helper && Assist.Slots[t].Kind != EAssistKind::None && Assist.Slots[t].Helper == Helper) CancelAssist(t);
  }
  void CompleteAssist(int32 T, const FAssist& A) {
    Assist.Cancel(T);
    if (A.Kind == EAssistKind::Rescue) { Crew[T].Rescue(); return; }
    const bool bMedkit = A.bMedkit && MedKits[A.Helper] > 0;
    if (!Crew[T].CompleteRevive(bMedkit)) return;
    if (A.Kind == EAssistKind::SelfRevive && SelfRevives[T] > 0) --SelfRevives[T];
    else if (bMedkit) --MedKits[A.Helper];
  }
  void DropCarry(int32 Carrier) {
    const int32 T = Carrying[Carrier];
    if (T < 0) return;
    Carrying[Carrier] = -1; CarriedBy[T] = -1;
    Crew[T].EndCarry(); // Carregado -> Caído (rejeitado se o alvo já mudou de estado)
  }
  // Há alguma saída legítima? Apto (ou prestes a voltar), fuga de capturado, autorreanimação. Sem nada: derrota.
  bool AnyLegitPath() const {
    for (int32 m = 0; m < Humans; ++m) {
      const FCrewSurvival& C = Crew[m];
      if (C.IsAble() && (bConnected[m] || AwayFor[m] < DisconnectGraceSeconds)) return true;
      if (C.State == ECrewState::Captured && C.EscapeLeft > 0 && bConnected[m]) return true;
      if (bConnected[m] && SelfRevives[m] > 0 && (C.State == ECrewState::Downed || (C.State == ECrewState::Recovering && Assist.Slots[m].Kind == EAssistKind::SelfRevive))) return true;
    }
    return false;
  }
  bool IsExtractable(int32 M) const {
    if (!bConnected[M]) return false;
    const ECrewState S = Crew[M].State;
    if (S == ECrewState::Healthy || S == ECrewState::Injured || S == ECrewState::Recovered) return bInZone[M];
    if (S == ECrewState::Carried) { const int32 C = CarriedBy[M]; return C >= 0 && bConnected[C] && bInZone[C] && Crew[C].IsAble(); } // levado pelo amigo
    return false;
  }
  FExtractionInput BuildInput() const {
    FExtractionInput In;
    int64 Secured = TotalDelivered();
    for (int32 m = 0; m < Humans; ++m) {
      const ECrewState S = Crew[m].State;
      if (S == ECrewState::Dead) { ++In.Dead; continue; }
      if (!bConnected[m]) continue; // ausente em tolerância: não pesa nem a favor nem contra
      if (IsExtractable(m)) { ++In.Extractable; if (S == ECrewState::Carried) ++In.CarriedOut; Secured += Bags[m].Carried; }
      else if (Crew[m].IsAble()) ++In.AbleOutside;
      else ++In.Incapacitated;
    }
    In.LootPercent = Round.LootTarget > 0 ? static_cast<int32>(FMath::Clamp<int64>(Secured * 100 / Round.LootTarget, 0, 1000)) : 0;
    In.bObjectivesDone = ObjectivesDone >= ObjectivesRequired;
    In.bExitPowered = bExitPowered; In.bContested = bThreat;
    return In;
  }
  void Finalize(const FExtractionInput& In, EExtractionOutcome O) {
    bool bOut[4] = {false, false, false, false};
    for (int32 m = 0; m < Humans; ++m) bOut[m] = IsExtractable(m);
    for (int32 m = 0; m < Humans; ++m) if (bOut[m]) { MarkDelivered(m); Bags[m].Deliver(); } // o que levou na mochila sai com ele
    Round.OnLootDelivered(TotalDelivered());
    for (int32 m = 0; m < Humans; ++m) if (bOut[m]) Crew[m].Extract();
    Conclude(O, In.AbleOutside + In.Incapacitated);
  }
  void Conclude(EExtractionOutcome O, int32 Abandoned) {
    for (int32 t = 0; t < 4; ++t) if (Assist.Slots[t].Kind != EAssistKind::None) CancelAssist(t);
    for (int32 m = 0; m < Humans; ++m) if (Carrying[m] >= 0) DropCarry(m);
    Outcome = O;
    Round.Finish(O == EExtractionOutcome::Perfect || O == EExtractionOutcome::Partial || O == EExtractionOutcome::Emergency);
    Reward = ExtractionScore::Points(O, TotalDelivered(), Abandoned);
    Hold.Reset();
  }
};
