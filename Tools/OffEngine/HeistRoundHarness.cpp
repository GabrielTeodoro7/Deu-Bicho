#include "HeistRound.h"
#include "HeistRules.h"
#include "LootBag.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using R = EHeistResult;
int main() {
  const int32 Target = UHeistRules::ForCrew(1, 0).LootTarget; // 7
  { FHeistRound H; H.Start(Target, 1); FLootBag B;
    H.OnPlayerExited(); CHECK(H.Result == R::InProgress);                 // sair antes da meta não vence
    for (int i = 0; i < 6; ++i) { B.TryPickUp(1, false); B.Deliver(); H.OnLootDelivered(B.Delivered); }
    CHECK(!H.bExitOpen); H.OnPlayerExited(); CHECK(H.Result == R::InProgress);
    B.TryPickUp(1, false); B.Deliver(); H.OnLootDelivered(B.Delivered); CHECK(H.bExitOpen);
    H.OnPlayerExited(); CHECK(H.Result == R::Won); }
  { FHeistRound H; H.Start(Target, 2); H.OnPlayerCaught(); CHECK(H.CrewAlive == 1 && H.Result == R::InProgress);
    H.OnPlayerCaught(); CHECK(H.Result == R::Lost); H.OnPlayerCaught(); CHECK(H.CrewAlive == 0); } // não fica negativo
  { FHeistRound H; H.Start(Target, 1); H.OnLootDelivered(Target); H.OnPlayerCaught(); CHECK(H.Result == R::Lost);
    H.OnPlayerExited(); H.OnLootDelivered(Target); CHECK(H.Result == R::Lost); }   // resultado final não muda
  { FHeistRound H; H.Start(Target, 1); H.OnLootDelivered(Target); H.OnPlayerExited(); H.OnPlayerCaught(); CHECK(H.Result == R::Won); }
  { FHeistRound H; H.Start(0, 1); H.OnLootDelivered(100); CHECK(!H.bExitOpen); }   // meta inválida nunca abre a saída
  { FHeistRound H; H.Start(Target, 99); CHECK(H.CrewAlive == 4); H.Start(Target, -5); CHECK(H.CrewAlive == 1); }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
