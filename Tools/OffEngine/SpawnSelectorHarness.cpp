// Seletor de spawn único: IDs duplicados, elegibilidade, determinismo, ordem da lista e sem repetir o anterior.
#include "HeistRules.h"
#include "SpawnSelector.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
static FSpawnPoint P(int32 Id, bool En = true, bool Occ = false, bool Vis = false, bool Reach = true) { FSpawnPoint S; S.Id = Id; S.bEnabled = En; S.bOccupied = Occ; S.bVisible = Vis; S.bReachable = Reach; return S; }
int main() {
  using namespace SpawnSelector;
  CHECK(Select(nullptr, 3, -1, 1) == -1);
  FSpawnPoint A[] = {P(1), P(2), P(3)};
  CHECK(Select(A, 0, -1, 1) == -1 && Select(A, -2, -1, 1) == -1 && Select(A, MaxPoints + 1, -1, 1) == -1);
  for (uint32 Seed = 0; Seed < 200; ++Seed) { const int32 R = Select(A, 3, -1, Seed); CHECK(R >= 1 && R <= 3 && R == Select(A, 3, -1, Seed)); } // determinístico
  { // ordem da lista não muda a escolha
    FSpawnPoint B[] = {P(3), P(1), P(2)}; bool Same = true;
    for (uint32 Seed = 0; Seed < 200; ++Seed) Same = Same && Select(A, 3, -1, Seed) == Select(B, 3, -1, Seed);
    CHECK(Same);
  }
  { // ID duplicado: os dois registros viram ambíguos e saem; o resultado nunca é o ID duplicado (corrige o caso que o protótipo tratava de 2 jeitos)
    FSpawnPoint D[] = {P(7), P(7), P(8)};
    for (uint32 Seed = 0; Seed < 100; ++Seed) CHECK(Select(D, 3, -1, Seed) == 8);
    FSpawnPoint OnlyDup[] = {P(7), P(7)}; CHECK(Select(OnlyDup, 2, -1, 3) == -1);
  }
  { // inválidos: Id<=0, desligado, ocupado, inalcançável nunca são escolhidos
    FSpawnPoint X[] = {P(0), P(-4), P(1, false), P(2, true, true), P(3, true, false, false, false), P(4)};
    for (uint32 Seed = 0; Seed < 100; ++Seed) CHECK(Select(X, 6, -1, Seed) == 4);
  }
  { // visível só serve se não houver alternativa; nunca afrouxa ocupado/desligado/inalcançável
    FSpawnPoint V[] = {P(1, true, false, true), P(2, true, false, false)};
    for (uint32 Seed = 0; Seed < 50; ++Seed) CHECK(Select(V, 2, -1, Seed) == 2);
    FSpawnPoint AllVis[] = {P(1, true, false, true), P(2, true, false, true)};
    for (uint32 Seed = 0; Seed < 50; ++Seed) { const int32 R = Select(AllVis, 2, -1, Seed); CHECK(R == 1 || R == 2); }
    FSpawnPoint Bad[] = {P(1, true, true, true), P(2, false, false, true), P(3, true, false, true, false)}; CHECK(Select(Bad, 3, -1, 1) == -1);
  }
  { // não repete o anterior se houver outro; se só há um, repete
    int Seen[4] = {0, 0, 0, 0};
    for (uint32 Seed = 0; Seed < 300; ++Seed) { const int32 R = Select(A, 3, 2, Seed); CHECK(R == 1 || R == 3); ++Seen[R]; }
    CHECK(Seen[1] > 50 && Seen[3] > 50);                                  // as duas alternativas aparecem
    FSpawnPoint One[] = {P(5)}; CHECK(Select(One, 1, 5, 9) == 5);
  }
  { // distribuição razoável entre 3 pontos (a semente não pode viciar um só ponto)
    int Seen[4] = {0, 0, 0, 0};
    for (uint32 Seed = 0; Seed < 3000; ++Seed) ++Seen[Select(A, 3, -1, Seed)];
    CHECK(Seen[1] > 700 && Seen[2] > 700 && Seen[3] > 700);
  }
  { // lista cheia (64) e sem ponto elegível: -1, sem estouro de buffer
    FSpawnPoint Full[MaxPoints]; for (int32 i = 0; i < MaxPoints; ++i) Full[i] = P(i + 1, false);
    CHECK(Select(Full, MaxPoints, -1, 1) == -1);
    Full[63].bEnabled = true; CHECK(Select(Full, MaxPoints, -1, 1) == 64);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
