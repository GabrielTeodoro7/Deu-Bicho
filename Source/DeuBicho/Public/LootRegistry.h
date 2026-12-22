#pragma once
#include "CoreMinimal.h"

// Registro autoritativo dos itens do mundo: cada item está em um só lugar (mundo, carregado ou entregue)
// e tem dono quando carregado. Evita dois jogadores pegarem o mesmo item e permite devolvê-lo ao mundo.
enum class ELootState : uint8 { World, Carried, Delivered };

struct FLootItem {
  int32 Id = 0;
  int32 Value = 0;
  bool bHeavy = false;
  ELootState State = ELootState::World;
  int32 Owner = -1;
  int32 Cell = 0; // World only. Carried and delivered use -1.
};

struct FLootRegistry {
  static constexpr int32 MaxItems = 64;
  FLootItem Items[MaxItems];
  int32 Count = 0;

  int32 Find(int32 Id) const {
    for (int32 i = 0; i < Count; ++i) if (Items[i].Id == Id) return i;
    return -1;
  }
  bool Add(int32 Id, int32 Value, bool bHeavy, int32 Cell = 0) {
    if (Cell < 0 || Id <= 0 || Value <= 0 || Count >= MaxItems || Find(Id) >= 0) return false; // id inválido ou repetido
    Items[Count].Id = Id; Items[Count].Value = Value; Items[Count].bHeavy = bHeavy;
    Items[Count].State = ELootState::World; Items[Count].Owner = -1;
    Items[Count].Cell = Cell;
    ++Count;
    return true;
  }
};
