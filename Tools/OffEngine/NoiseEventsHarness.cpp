#include "NoiseEvents.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  using namespace StealthNoise;
  const float Thr = ThrownObjectLoudness;
  const FNoiseEvent Steps{400.f, 0.f, Loudness(EStealthMove::Run, false)};   // 1.0, a 400
  const FNoiseEvent Throw{1700.f, 0.f, Thr};                                  // 1.2, a 1700 (alcance 1800)
  { FNoiseEvent E[] = {Steps, Throw}; CHECK(PickLoudestAudible(E, 2, 0, 0) == 1); }   // distração vence passos mais perto
  { FNoiseEvent E[] = {Throw, Steps}; CHECK(PickLoudestAudible(E, 2, 0, 0) == 0); }
  { FNoiseEvent E[] = {{600.f, 0.f, Loudness(EStealthMove::Crouch, false)}, Throw}; CHECK(PickLoudestAudible(E, 2, 0, 0) == 1); } // agachado inaudível: ouve a 2200 cm, um quarto disso agachado, 550
  { FNoiseEvent E[] = {{600.f, 0.f, Loudness(EStealthMove::Crouch, false)}}; CHECK(PickLoudestAudible(E, 1, 0, 0) == -1); }
  { FNoiseEvent E[] = {{0.f, 900.f, 1.f}, {0.f, 300.f, 1.f}}; CHECK(PickLoudestAudible(E, 2, 0, 0) == 1); }   // empate: mais perto
  { FNoiseEvent E[] = {Throw}; CHECK(PickLoudestAudible(E, 0, 0, 0) == -1 && PickLoudestAudible(nullptr, 3, 0, 0) == -1); }
  { FNoiseEvent E[] = {Throw}; CHECK(PickLoudestAudible(E, 1, 1700.f, 100.f) == 0); }                         // Fiscal em outra posição
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
