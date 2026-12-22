#pragma once
#include "CoreMinimal.h"
#include "GameTime.h"

// Máquina de estados de sobrevivência de UM tripulante, pura. Tempo em segundos; valores são PLACEHOLDERS.
// "Sangrando" é derivado (IsBleeding): Caído/Carregado sem estabilizar. Toda transição é validada: inválida devolve false.
enum class ECrewState : uint8 { Healthy, Injured, Downed, Carried, Captured, Recovering, Dead, Recovered, Extracted };

struct FSurvivalConfig {
  float MaxHp = 100.f;
  float InjuredBelowHp = 70.f;
  float BleedoutSeconds = 60.f;             // tempo até morrer caído (a dificuldade escala isto)
  float ReDownedBleedoutFactor = 0.5f;      // cair de novo durante a vulnerabilidade sangra mais rápido
  float DownedDamageSecondsPerHp = 0.5f;    // dano em caído encurta o tempo de vida
  float RecoveredHp = 30.f;
  float MedkitRecoveredHp = 60.f;
  float DeathRecoveryHp = 20.f;
  float RecoveredVulnerableSeconds = 10.f;
  float VulnerableDamageMult = 2.f;
  float CaptureSeconds = 120.f;             // confinamento: passou disso sem resgate, o capturado se perde
  int32 EscapeAttempts = 1;
};

struct FCrewSurvival {
  FSurvivalConfig Cfg;
  ECrewState State = ECrewState::Healthy;
  float Hp = 100.f;
  float BleedRemaining = 0.f;
  float VulnerableRemaining = 0.f;
  float CaptureRemaining = 0.f;
  int32 EscapeLeft = 1;
  bool bStabilized = false;

  void Init(const FSurvivalConfig& C) {
    *this = FCrewSurvival{};
    Cfg = C; Hp = C.MaxHp; EscapeLeft = C.EscapeAttempts < 0 ? 0 : C.EscapeAttempts;
  }
  bool IsAble() const { return State == ECrewState::Healthy || State == ECrewState::Injured || State == ECrewState::Recovered; }
  bool IsAlive() const { return State != ECrewState::Dead; }
  bool IsBleeding() const { return (State == ECrewState::Downed || State == ECrewState::Carried) && !bStabilized; }

  bool Damage(float Amount) {
    if (!std::isfinite(Amount) || !(Amount > 0.f)) return false;
    switch (State) {
      case ECrewState::Healthy: case ECrewState::Injured: case ECrewState::Recovered: {
        const bool bWasRecovered = State == ECrewState::Recovered;
        Hp -= bWasRecovered ? Amount * Cfg.VulnerableDamageMult : Amount;
        if (Hp <= 0.f) GoDowned(bWasRecovered);
        else if (!bWasRecovered) State = Hp < Cfg.InjuredBelowHp ? ECrewState::Injured : ECrewState::Healthy;
        return true;
      }
      case ECrewState::Downed: case ECrewState::Carried: case ECrewState::Recovering:
        BleedRemaining -= Amount * Cfg.DownedDamageSecondsPerHp;
        if (BleedRemaining <= 0.f) Kill();
        return true;
      default: return false; // capturado/morto/extraído não recebem dano
    }
  }
  void Tick(float RawDt) {
    const float Dt = GameTime::Step(RawDt);
    if (Dt <= 0.f) return;
    switch (State) {
      case ECrewState::Downed: case ECrewState::Carried:
        if (!bStabilized) { BleedRemaining -= Dt; if (BleedRemaining <= 0.f) Kill(); }
        break;
      case ECrewState::Captured:
        CaptureRemaining -= Dt; if (CaptureRemaining <= 0.f) Kill();
        break;
      case ECrewState::Recovered:
        VulnerableRemaining -= Dt;
        if (VulnerableRemaining <= 0.f) { VulnerableRemaining = 0.f; State = Hp < Cfg.InjuredBelowHp ? ECrewState::Injured : ECrewState::Healthy; }
        break;
      default: break; // Recovering: sangramento pausado enquanto alguém ajuda
    }
  }
  bool BeginRevive() { return To(ECrewState::Downed, ECrewState::Recovering); }
  bool InterruptRevive() { return To(ECrewState::Recovering, ECrewState::Downed); }
  bool CompleteRevive(bool bMedkit) {
    if (State != ECrewState::Recovering) return false;
    BecomeRecovered(bMedkit ? Cfg.MedkitRecoveredHp : Cfg.RecoveredHp);
    return true;
  }
  bool BeginCarry() { return To(ECrewState::Downed, ECrewState::Carried); }
  bool EndCarry() { return To(ECrewState::Carried, ECrewState::Downed); }
  bool Capture() {
    if (!(State == ECrewState::Healthy || State == ECrewState::Injured || State == ECrewState::Downed || State == ECrewState::Carried ||
          State == ECrewState::Recovering || State == ECrewState::Recovered)) return false;
    State = ECrewState::Captured; CaptureRemaining = Cfg.CaptureSeconds; VulnerableRemaining = 0.f; bStabilized = false;
    return true;
  }
  bool Rescue() {
    if (State != ECrewState::Captured) return false;
    BecomeRecovered(Cfg.RecoveredHp);
    return true;
  }
  // Consome uma tentativa; o sorteio do sucesso é do servidor. Sem tentativas, nada acontece.
  bool TryEscape(bool bSuccess) {
    if (State != ECrewState::Captured || EscapeLeft <= 0) return false;
    --EscapeLeft;
    if (bSuccess) BecomeRecovered(Cfg.RecoveredHp);
    return true;
  }
  bool Die() { if (State == ECrewState::Dead || State == ECrewState::Extracted) return false; Kill(); return true; }
  bool Recover() { // retorno pós-morte; custo/limite ficam na sessão
    if (State != ECrewState::Dead) return false;
    BecomeRecovered(Cfg.DeathRecoveryHp);
    return true;
  }
  bool Extract() {
    if (!(State == ECrewState::Healthy || State == ECrewState::Injured || State == ECrewState::Recovered || State == ECrewState::Carried)) return false;
    State = ECrewState::Extracted; bStabilized = false;
    return true;
  }
  bool Stabilize() {
    if (!(State == ECrewState::Downed || State == ECrewState::Carried || State == ECrewState::Recovering)) return false;
    bStabilized = true;
    return true;
  }
  bool Heal(float Amount) {
    if (!(State == ECrewState::Healthy || State == ECrewState::Injured || State == ECrewState::Recovered)) return false;
    if (!std::isfinite(Amount) || !(Amount > 0.f)) return false;
    Hp = Hp + Amount > Cfg.MaxHp ? Cfg.MaxHp : Hp + Amount;
    if (State != ECrewState::Recovered) State = Hp < Cfg.InjuredBelowHp ? ECrewState::Injured : ECrewState::Healthy;
    return true;
  }
  // Invariantes: nenhum estado impossível (vida fora da faixa, sangramento sem tempo, morto com vida...).
  bool Valid() const {
    if (!(Hp >= 0.f && Hp <= Cfg.MaxHp)) return false;
    switch (State) {
      case ECrewState::Healthy: return Hp >= Cfg.InjuredBelowHp;
      case ECrewState::Injured: return Hp > 0.f && Hp < Cfg.InjuredBelowHp;
      case ECrewState::Recovered: return Hp > 0.f && VulnerableRemaining > 0.f;
      case ECrewState::Downed: case ECrewState::Carried: case ECrewState::Recovering: return Hp == 0.f && BleedRemaining > 0.f;
      case ECrewState::Captured: return CaptureRemaining > 0.f && EscapeLeft >= 0;
      case ECrewState::Dead: return Hp == 0.f;
      default: return true;
    }
  }

private:
  bool To(ECrewState From, ECrewState To_) { if (State != From) return false; State = To_; return true; }
  void GoDowned(bool bFromRecovered) {
    State = ECrewState::Downed; Hp = 0.f; VulnerableRemaining = 0.f; bStabilized = false;
    BleedRemaining = Cfg.BleedoutSeconds * (bFromRecovered ? Cfg.ReDownedBleedoutFactor : 1.f);
    if (!(BleedRemaining > 0.f)) BleedRemaining = 1.f; // config inválida nunca cria "caído sem tempo"
  }
  void BecomeRecovered(float NewHp) {
    State = ECrewState::Recovered; Hp = NewHp > Cfg.MaxHp ? Cfg.MaxHp : NewHp; if (!(Hp > 0.f)) Hp = 1.f;
    VulnerableRemaining = Cfg.RecoveredVulnerableSeconds > 0.f ? Cfg.RecoveredVulnerableSeconds : 1.f;
    BleedRemaining = 0.f; CaptureRemaining = 0.f; bStabilized = false;
  }
  void Kill() { State = ECrewState::Dead; Hp = 0.f; BleedRemaining = 0.f; VulnerableRemaining = 0.f; CaptureRemaining = 0.f; bStabilized = false; }
};
