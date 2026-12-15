#pragma once
#include "CoreMinimal.h"

// Saque do assalto, puro: o que o guaxinim carrega, o que já entregou e se a meta foi batida.
// Item pesado ocupa as mãos (nada junto com ele) e alimenta StealthNoise::Loudness(bCarryingHeavyLoot).
struct FLootBag {
  int32 Carried = 0;
  int32 Delivered = 0;
  bool bCarryingHeavy = false;

  bool TryPickUp(int32 Value, bool bHeavyItem) {
    if (Value <= 0 || bCarryingHeavy) return false;            // valor inválido ou mãos ocupadas
    if (bHeavyItem && Carried > 0) return false;               // pesado exige mãos livres
    if (Value > 0x7fffffff - Carried) return false;            // sem overflow
    Carried += Value;
    bCarryingHeavy = bHeavyItem;
    return true;
  }
  void Deliver() { if (Carried > 0x7fffffff - Delivered) Delivered = 0x7fffffff; else Delivered += Carried; Carried = 0; bCarryingHeavy = false; }
  void DropAll() { Carried = 0; bCarryingHeavy = false; }      // pego/derrubado perde o que carregava
  bool Complete(int32 LootTarget) const { return LootTarget > 0 && Delivered >= LootTarget; }
};
