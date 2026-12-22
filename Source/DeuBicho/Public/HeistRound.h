#pragma once
#include "CoreMinimal.h"

// Only the session decides victory and defeat after resolving rescue opportunities.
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
};
