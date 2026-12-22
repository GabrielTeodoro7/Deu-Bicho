#pragma once
#include "CoreMinimal.h"
#include <cmath>

// Ping contextual da equipe (unifica CrewPing e CoopPing dos protótipos gt/). O servidor fornece o relógio em
// segundos (monotônico) e o índice autenticado do jogador. Recarga e vida do ping são placeholders: os protótipos
// usavam 2 vs 20 "ticks"; a 10 Hz ambos são 2 s, então 2 s / 8 s.
enum class EPingKind : uint8 { Danger, Help, Objective };
enum class EPingResult : uint8 { Accepted, InvalidPlayer, InvalidKind, InvalidTarget, Cooldown, StaleClock };

struct FCrewPing {
  static constexpr double CooldownSeconds = 2.0;
  static constexpr double LifetimeSeconds = 8.0;
  struct FPing { bool bUsed = false; EPingKind Kind = EPingKind::Danger; int32 Target = 0; double Time = 0.0; };
  FPing Slots[4];

  EPingResult Send(int32 Player, EPingKind Kind, int32 Target, double Now) {
    if (Player < 0 || Player >= 4) return EPingResult::InvalidPlayer;
    if (static_cast<uint8>(Kind) > static_cast<uint8>(EPingKind::Objective)) return EPingResult::InvalidKind;
    if (Target < 0) return EPingResult::InvalidTarget;
    if (!std::isfinite(Now)) return EPingResult::StaleClock;
    FPing& P = Slots[Player];
    if (P.bUsed && Now < P.Time) return EPingResult::StaleClock;
    if (P.bUsed && Now - P.Time < CooldownSeconds) return EPingResult::Cooldown;
    P.bUsed = true; P.Kind = Kind; P.Target = Target; P.Time = Now;
    return EPingResult::Accepted;
  }
  bool IsActive(int32 Player, double Now) const {
    if (Player < 0 || Player >= 4 || !std::isfinite(Now)) return false;
    const FPing& P = Slots[Player];
    return P.bUsed && Now >= P.Time && Now - P.Time < LifetimeSeconds;
  }
  void Reset() { for (FPing& P : Slots) P = FPing{}; }
};
