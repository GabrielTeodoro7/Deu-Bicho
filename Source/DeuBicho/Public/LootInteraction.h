#pragma once
#include "CoreMinimal.h"
#include "LootBag.h"

// Interação com o saque, pura: pegar item e entregar só funcionam dentro do alcance. Valores são PLACEHOLDERS (cm).
namespace LootInteraction {
constexpr float PickUpRange = 150.f;
constexpr float DeliveryRange = 200.f;

inline bool InRange(float DistanceSq, float Range) { return DistanceSq >= 0.f && DistanceSq <= Range * Range; } // NaN/negativo = fora

inline bool TryPickUp(FLootBag& Bag, float ItemDistanceSq, int32 Value, bool bHeavyItem) {
  return InRange(ItemDistanceSq, PickUpRange) && Bag.TryPickUp(Value, bHeavyItem);
}
// Devolve o valor entregue (0 se fora do zona ou sem nada carregado).
inline int32 TryDeliver(FLootBag& Bag, float ZoneDistanceSq) {
  if (!InRange(ZoneDistanceSq, DeliveryRange) || Bag.Carried <= 0) return 0;
  const int32 Value = Bag.Carried;
  Bag.Deliver();
  return Value;
}
}
