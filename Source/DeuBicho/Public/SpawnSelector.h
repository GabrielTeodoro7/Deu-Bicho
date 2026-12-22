#pragma once
#include "CoreMinimal.h"

// Seletor de spawn único (unifica RespawnSelection e SpawnRotation dos protótipos gt/).
// Política: IDs devem ser únicos e > 0; um ID repetido torna TODOS os registros dele ambíguos e eles são ignorados.
// Determinístico: mesma lista (em qualquer ordem) + semente => mesma escolha. Reprodutível em testes, imprevisível
// em jogo se o servidor sortear a semente. Sem ponto seguro/visível livre, afrouxa SÓ a visibilidade (nunca
// ocupado, desligado ou inalcançável), para a aleatoriedade não impossibilitar a missão. Devolve -1 se nada serve.
struct FSpawnPoint { int32 Id = 0; bool bEnabled = true, bOccupied = false, bVisible = false, bReachable = true; };

namespace SpawnSelector {
constexpr int32 MaxPoints = 64;

inline uint32 Mix(uint32 Seed) {
  Seed ^= Seed >> 16; Seed *= 0x7feb352du; Seed ^= Seed >> 15; Seed *= 0x846ca68bu; Seed ^= Seed >> 16;
  return Seed;
}

inline int32 Select(const FSpawnPoint* Points, int32 Count, int32 Previous, uint32 Seed) {
  if (!Points || Count <= 0 || Count > MaxPoints) return -1;
  for (int32 Pass = 0; Pass < 2; ++Pass) { // 0: estrito; 1: aceita ponto visível
    int32 Eligible[MaxPoints]; int32 N = 0;
    for (int32 i = 0; i < Count; ++i) {
      const FSpawnPoint& P = Points[i];
      if (P.Id <= 0 || !P.bEnabled || P.bOccupied || !P.bReachable || (Pass == 0 && P.bVisible)) continue;
      bool bDuplicate = false;
      for (int32 j = 0; j < Count; ++j) if (j != i && Points[j].Id == P.Id) { bDuplicate = true; break; }
      if (!bDuplicate) Eligible[N++] = P.Id;
    }
    if (N == 0) continue;
    for (int32 a = 1; a < N; ++a) { // ordena por ID: independe da ordem da lista
      const int32 V = Eligible[a]; int32 b = a - 1;
      while (b >= 0 && Eligible[b] > V) { Eligible[b + 1] = Eligible[b]; --b; }
      Eligible[b + 1] = V;
    }
    if (N > 1) { // evita repetir o spawn anterior quando há alternativa
      int32 M = 0;
      for (int32 a = 0; a < N; ++a) if (Eligible[a] != Previous) Eligible[M++] = Eligible[a];
      N = M;
    }
    return Eligible[Mix(Seed) % static_cast<uint32>(N)];
  }
  return -1;
}
}
