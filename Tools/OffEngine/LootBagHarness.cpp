#include "HeistRules.h"
#include "LootBag.h"
#include "StealthNoise.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  FLootBag B;
  CHECK(!B.TryPickUp(0, false) && !B.TryPickUp(-3, false));            // inválido
  CHECK(B.TryPickUp(2, false) && B.TryPickUp(1, false) && B.Carried == 3);
  CHECK(!B.TryPickUp(5, true));                                         // pesado com mãos cheias
  B.Deliver(); CHECK(B.Delivered == 3 && B.Carried == 0);
  CHECK(B.TryPickUp(5, true) && B.bCarryingHeavy);
  CHECK(!B.TryPickUp(1, false));                                        // mãos ocupadas pelo pesado
  CHECK(StealthNoise::Loudness(EStealthMove::Walk, B.bCarryingHeavy) > StealthNoise::Loudness(EStealthMove::Walk, false));
  B.DropAll(); CHECK(B.Carried == 0 && !B.bCarryingHeavy && B.Delivered == 3); // entregue não se perde
  FLootBag O; CHECK(O.TryPickUp(0x7fffffff, false) && !O.TryPickUp(1, false)); // overflow
  O.Deliver(); O.TryPickUp(1, false); O.Deliver(); CHECK(O.Delivered == 0x7fffffff);
  // meta vem do HeistRules: solo = 7
  const int32 Target = UHeistRules::ForCrew(1, 0).LootTarget;
  FLootBag G; for (int i = 0; i < 6; ++i) { G.TryPickUp(1, false); G.Deliver(); }
  CHECK(!G.Complete(Target)); G.TryPickUp(1, false); G.Deliver(); CHECK(G.Complete(Target));
  CHECK(!G.Complete(0));                                                // meta inválida nunca completa
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
