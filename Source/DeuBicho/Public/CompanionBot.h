#pragma once
#include "CoreMinimal.h"
#include "FiscalAlert.h"
#include "StealthNoise.h"

// Decisão do companheiro de IA (modo solo), pura: uma ação por contexto, prioridade fixa. Sem Behavior Tree ainda.
enum class EBotAction : uint8 { Follow, CollectLoot, Deliver, GoToExit, Hide, Freeze };

struct FBotContext {
  EFiscalState Fiscal = EFiscalState::Patrol;
  bool bExitOpen = false;
  bool bLootNearby = false;
  bool bHideSpotNearby = false;
  bool bCarryingLoot = false;
  bool bAtDeliveryZone = false;
};

namespace CompanionBot {
// Prioridade: perseguição → esconder/congelar; alerta → congelar; depois entregar, sair, coletar, seguir.
inline EBotAction Decide(const FBotContext& C) {
  if (C.Fiscal == EFiscalState::Chase) return C.bHideSpotNearby ? EBotAction::Hide : EBotAction::Freeze;
  if (C.Fiscal != EFiscalState::Patrol) return EBotAction::Freeze; // Investigate/Search: quieto
  if (C.bCarryingLoot && C.bAtDeliveryZone) return EBotAction::Deliver;
  if (C.bExitOpen && !C.bCarryingLoot) return EBotAction::GoToExit;
  if (C.bLootNearby && !C.bCarryingLoot) return EBotAction::CollectLoot;
  return EBotAction::Follow;
}
// Bot nunca corre (ruído); agacha sempre que o Fiscal não está em patrulha.
inline EStealthMove Move(EFiscalState Fiscal) { return Fiscal == EFiscalState::Patrol ? EStealthMove::Walk : EStealthMove::Crouch; }
}
