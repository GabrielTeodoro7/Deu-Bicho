#include "LootInteraction.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  using namespace LootInteraction;
  FLootBag B;
  CHECK(!TryPickUp(B, 151.f * 151.f, 2, false) && B.Carried == 0);          // longe demais
  CHECK(TryPickUp(B, PickUpRange * PickUpRange, 2, false) && B.Carried == 2); // borda inclusiva
  CHECK(!TryPickUp(B, -1.f, 1, false) && !TryPickUp(B, std::numeric_limits<float>::quiet_NaN(), 1, false));
  CHECK(TryDeliver(B, 500.f * 500.f) == 0 && B.Carried == 2 && B.Delivered == 0); // fora da zona: nada some
  CHECK(TryDeliver(B, 100.f * 100.f) == 2 && B.Carried == 0 && B.Delivered == 2);
  CHECK(TryDeliver(B, 0.f) == 0 && B.Delivered == 2);                           // sem carga não entrega
  CHECK(TryPickUp(B, 0.f, 5, true) && B.bCarryingHeavy && TryDeliver(B, 0.f) == 5 && !B.bCarryingHeavy); // pesado entregue solta as mãos
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
