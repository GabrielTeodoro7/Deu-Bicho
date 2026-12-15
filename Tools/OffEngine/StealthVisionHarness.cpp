#include "StealthVision.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  using namespace StealthVision;
  CHECK(CanSee(0.f, true, false));
  CHECK(CanSee(SightRange * SightRange, true, false));              // borda inclusiva
  CHECK(!CanSee(SightRange * SightRange * 1.01f, true, false));
  CHECK(!CanSee(0.f, false, false));                                // sem linha de visão
  CHECK(!CanSee(500.f * 500.f, true, true));                        // escondido some a média distância
  CHECK(CanSee(100.f * 100.f, true, true));                         // mas perto demais é achado
  CHECK(!CanSee(-1.f, true, false) && !CanSee(std::numeric_limits<float>::quiet_NaN(), true, false));
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
