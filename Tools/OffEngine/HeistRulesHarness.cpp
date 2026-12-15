// Off-engine checks of the real HeistRules.cpp. Mirrors DeuBicho.Heist.* tests (see PR #1/#2).
#include "HeistRules.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  const int32 In[] = {INT32_MIN, -1, 0, 1, 2, 3, 4, 5, INT32_MAX};
  for (int32 H : In) for (int32 B : In) {
    auto R = UHeistRules::ForCrew(H, B);
    int32 SH = FMath::Clamp(H, 1, 4);
    CHECK(R.BotSlots >= 0 && R.BotSlots <= 4 - SH);
    CHECK(R.LootTarget >= 7 && R.LootTarget <= 16);
    CHECK(std::isfinite(R.ThreatMultiplier) && R.ThreatMultiplier >= 0.79f && R.ThreatMultiplier <= 1.26f);
  }
  auto S = UHeistRules::ForCrew(1, 0), A = UHeistRules::ForCrew(1, 3), F = UHeistRules::ForCrew(4, 99);
  CHECK(S.BotSlots == 0 && S.LootTarget == 7 && FMath::IsNearlyEqual(S.ThreatMultiplier, 0.8f, 1e-4f));
  CHECK(A.BotSlots == 3 && A.LootTarget == 13 && FMath::IsNearlyEqual(A.ThreatMultiplier, 1.0925f, 1e-4f));
  CHECK(F.BotSlots == 0 && F.LootTarget == 16 && FMath::IsNearlyEqual(F.ThreatMultiplier, 1.25f, 1e-4f));
  for (int32 H = 1; H <= 4; ++H) for (int32 B = 1; B <= 4 - H; ++B) {
    auto P = UHeistRules::ForCrew(H, B - 1), N = UHeistRules::ForCrew(H, B);
    CHECK(N.LootTarget > P.LootTarget && N.ThreatMultiplier > P.ThreatMultiplier);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
