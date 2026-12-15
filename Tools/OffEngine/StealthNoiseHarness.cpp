#include "StealthNoise.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  using namespace StealthNoise;
  // ordem: agachado < andando < correndo; saque pesado sempre piora
  const EStealthMove M[] = {EStealthMove::Crouch, EStealthMove::Walk, EStealthMove::Run};
  for (int i = 0; i < 3; ++i) {
    CHECK(Loudness(M[i], true) > Loudness(M[i], false));
    if (i) CHECK(Loudness(M[i], false) > Loudness(M[i - 1], false));
  }
  const float L = Loudness(EStealthMove::Walk, false), R = BaseHearingRadius * L;
  CHECK(IsHeard(L, 0.f));
  CHECK(IsHeard(L, R * R));            // borda inclusiva
  CHECK(!IsHeard(L, R * R * 1.01f));
  CHECK(!IsHeard(Loudness(EStealthMove::Crouch, false), R * R)); // agachado some na mesma distância
  CHECK(IsHeard(ThrownObjectLoudness, 1700.f * 1700.f));         // distração chama de longe
  CHECK(!IsHeard(0.f, 0.f) && !IsHeard(-1.f, 0.f) && !IsHeard(1.f, -1.f));
  CHECK(!IsHeard(std::numeric_limits<float>::quiet_NaN(), 0.f) && !IsHeard(1.f, std::numeric_limits<float>::quiet_NaN()));
  CHECK(!IsHeard(1.f, 0.f, 0.f));      // sensibilidade inválida
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
