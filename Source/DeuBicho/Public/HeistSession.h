#pragma once
#include "CoreMinimal.h"
#include "FiscalAlert.h"
#include "HeistRound.h"
#include "LootBag.h"
#include "LootInteraction.h"
#include "LootRegistry.h"

// Sessão do assalto, pura e autoritativa (servidor): junta equipe, saque, registro de itens e rodada.
// O cronômetro de extração NÃO mora aqui: o chamador usa ExtractionHold com ExtractionZoneReady()/Round.bExitOpen
// e avisa OnExtractionHoldComplete(). Revive/sangramento também são externos (OnDowned/OnRevived/OnCaught).
// Regras marcadas "placeholder" são decisões de design em aberto.
enum class ECrewStatus : uint8 { Active, Downed, Caught };

struct FHeistSession {
  FHeistRound Round;
  FLootRegistry Loot;
  FLootBag Bags[4];
  ECrewStatus Status[4] = {ECrewStatus::Active, ECrewStatus::Active, ECrewStatus::Active, ECrewStatus::Active};
  bool bInZone[4] = {false, false, false, false};
  int32 Humans = 0; // 0 = sem Start(): toda operação é rejeitada

  void Start(int32 LootTarget, int32 InHumans) {
    Round.Start(LootTarget, InHumans);
    Humans = Round.CrewAlive;
    Loot = FLootRegistry{};
    for (int32 i = 0; i < 4; ++i) { Bags[i] = FLootBag{}; Status[i] = ECrewStatus::Active; bInZone[i] = false; }
  }

  bool PickUp(int32 Member, int32 ItemId, float ItemDistanceSq) {
    if (!CanAct(Member)) return false;
    const int32 i = Loot.Find(ItemId);
    if (i < 0 || Loot.Items[i].State != ELootState::World) return false; // já pego/entregue por alguém
    if (!LootInteraction::TryPickUp(Bags[Member], ItemDistanceSq, Loot.Items[i].Value, Loot.Items[i].bHeavy)) return false;
    Loot.Items[i].State = ELootState::Carried;
    Loot.Items[i].Owner = Member;
    return true;
  }
  // Devolve o valor entregue (0 se nada).
  int32 Deliver(int32 Member, float ZoneDistanceSq) {
    if (!CanAct(Member)) return 0;
    const int32 Value = LootInteraction::TryDeliver(Bags[Member], ZoneDistanceSq);
    if (Value <= 0) return 0;
    for (int32 i = 0; i < Loot.Count; ++i)
      if (Loot.Items[i].State == ELootState::Carried && Loot.Items[i].Owner == Member) {
        Loot.Items[i].State = ELootState::Delivered; Loot.Items[i].Owner = -1;
      }
    Round.OnLootDelivered(TotalDelivered());
    return Value;
  }
  int32 TotalDelivered() const {
    int64 Sum = 0;
    for (int32 i = 0; i < 4; ++i) Sum += Bags[i].Delivered;
    return Sum > 0x7fffffff ? 0x7fffffff : static_cast<int32>(Sum);
  }

  // Placeholder: caído e pego soltam o que carregam (o item volta ao mundo).
  void OnDowned(int32 Member) {
    if (!CanAct(Member)) return;
    Status[Member] = ECrewStatus::Downed;
    DropCarried(Member);
  }
  void OnRevived(int32 Member) {
    if (Round.Result == EHeistResult::InProgress && Valid(Member) && Status[Member] == ECrewStatus::Downed)
      Status[Member] = ECrewStatus::Active;
  }
  void OnCaught(int32 Member) {
    if (Round.Result != EHeistResult::InProgress || !Valid(Member) || Status[Member] == ECrewStatus::Caught) return;
    Status[Member] = ECrewStatus::Caught;
    DropCarried(Member);
    Round.OnPlayerCaught();
  }
  void SetInZone(int32 Member, bool bInside) { if (Valid(Member)) bInZone[Member] = bInside; }

  // Todos os não pegos ativos e dentro da zona; caído bloqueia (placeholder) até reviver ou ser pego.
  bool ExtractionZoneReady() const {
    int32 Eligible = 0;
    for (int32 i = 0; i < Humans; ++i) {
      if (Status[i] == ECrewStatus::Caught) continue;
      if (Status[i] != ECrewStatus::Active || !bInZone[i]) return false;
      ++Eligible;
    }
    return Eligible > 0;
  }
  static bool ExtractionContested(EFiscalState Fiscal) { return Fiscal == EFiscalState::Chase; }
  // O chamador diz que o ExtractionHold terminou; revalida o estado antes de vencer (dado possivelmente velho).
  bool OnExtractionHoldComplete() {
    if (Round.Result != EHeistResult::InProgress || !Round.bExitOpen || !ExtractionZoneReady()) return false;
    Round.OnPlayerExited();
    return Round.Result == EHeistResult::Won;
  }

private:
  bool Valid(int32 Member) const { return Member >= 0 && Member < Humans; }
  bool CanAct(int32 Member) const {
    return Round.Result == EHeistResult::InProgress && Valid(Member) && Status[Member] == ECrewStatus::Active;
  }
  void DropCarried(int32 Member) {
    Bags[Member].DropAll();
    for (int32 i = 0; i < Loot.Count; ++i)
      if (Loot.Items[i].State == ELootState::Carried && Loot.Items[i].Owner == Member) {
        Loot.Items[i].State = ELootState::World; Loot.Items[i].Owner = -1;
      }
  }
};
