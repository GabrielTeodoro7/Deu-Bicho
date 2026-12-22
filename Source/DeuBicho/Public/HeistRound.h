#pragma once
#include "CoreMinimal.h"

// Estado da rodada, puro: meta batida abre a saída; sair com a saída aberta vence; equipe toda pega perde.
enum class EHeistResult : uint8 { InProgress, Won, Lost };

struct FHeistRound {
  int32 LootTarget = 0;
  int32 CrewAlive = 0;
  bool bExitOpen = false;
  EHeistResult Result = EHeistResult::InProgress;

  void Start(int32 InLootTarget, int32 Humans) {
    LootTarget = InLootTarget;
    CrewAlive = FMath::Clamp(Humans, 1, 4);
    bExitOpen = false;
    Result = EHeistResult::InProgress;
  }
  void OnLootDelivered(int32 TotalDelivered) {
    if (Result == EHeistResult::InProgress && LootTarget > 0 && TotalDelivered >= LootTarget) bExitOpen = true;
  }
  void OnPlayerCaught() {
    if (Result != EHeistResult::InProgress || CrewAlive <= 0) return;
    if (--CrewAlive == 0) Result = EHeistResult::Lost;
  }
  void Finish(bool bWon) { if (Result == EHeistResult::InProgress) Result = bWon ? EHeistResult::Won : EHeistResult::Lost; }
  void OnPlayerExited() {
    if (Result == EHeistResult::InProgress && bExitOpen && CrewAlive > 0) Result = EHeistResult::Won;
  }
};
