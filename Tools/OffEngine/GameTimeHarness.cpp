// Unidade de tempo (segundos), conversões explícitas e ping unificado.
#include "CrewPing.h"
#include "GameTime.h"
#include "HeistRules.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
int main() {
  const float NaN = std::numeric_limits<float>::quiet_NaN(), Inf = std::numeric_limits<float>::infinity();
  CHECK(GameTime::Step(0.016f) == 0.016f && GameTime::Step(0.f) == 0.f && GameTime::Step(-1.f) == 0.f);
  CHECK(GameTime::Step(NaN) == 0.f && GameTime::Step(Inf) == 0.f && GameTime::Step(-Inf) == 0.f);
  CHECK(GameTime::Step(30.f) == GameTime::MaxStepSeconds);               // engasgo longo é limitado
  CHECK(GameTime::FromMs(3000) == 3.f && GameTime::FromMs(0) == 0.f && GameTime::FromMs(-5) == 0.f);
  CHECK(GameTime::FromTicks(30, 10.f) == 3.f && GameTime::FromTicks(30, 0.f) == 0.f && GameTime::FromTicks(30, NaN) == 0.f && GameTime::FromTicks(-1, 10.f) == 0.f);
  // a mesma ação (3 s) vale igual em 30 e 60 quadros por segundo: a duração não depende da taxa de quadros
  for (float Fps : {30.f, 60.f, 144.f}) {
    float T = 0.f; int N = 0;
    while (T < 3.f - 1e-4f && N < 100000) { T += GameTime::Step(1.f / Fps); ++N; }
    CHECK(std::fabs(T - 3.f) < 0.02f);
  }
  { // ping: 4 jogadores, recarga 2 s, vida 8 s, tipos válidos, relógio monotônico
    FCrewPing P;
    CHECK(P.Send(0, EPingKind::Danger, 5, 10.0) == EPingResult::Accepted && P.IsActive(0, 10.0) && P.IsActive(0, 17.99) && !P.IsActive(0, 18.0));
    CHECK(P.Send(0, EPingKind::Help, 1, 11.0) == EPingResult::Cooldown && P.Send(0, EPingKind::Help, 1, 12.0) == EPingResult::Accepted);
    CHECK(P.Send(1, EPingKind::Objective, 0, 11.0) == EPingResult::Accepted && !P.IsActive(2, 11.0));   // um jogador não toma o espaço do outro
    CHECK(P.Send(4, EPingKind::Danger, 0, 1.0) == EPingResult::InvalidPlayer && P.Send(-1, EPingKind::Danger, 0, 1.0) == EPingResult::InvalidPlayer);
    CHECK(P.Send(2, static_cast<EPingKind>(9), 0, 1.0) == EPingResult::InvalidKind && P.Send(2, EPingKind::Danger, -1, 1.0) == EPingResult::InvalidTarget);
    CHECK(P.Send(2, EPingKind::Danger, 0, std::numeric_limits<double>::quiet_NaN()) == EPingResult::StaleClock);
    CHECK(P.Send(0, EPingKind::Danger, 0, 5.0) == EPingResult::StaleClock && !P.IsActive(0, 5.0));     // relógio voltou
    CHECK(!P.IsActive(9, 1.0) && !P.IsActive(0, std::numeric_limits<double>::infinity()));
    P.Reset(); CHECK(!P.IsActive(0, 12.0) && P.Send(0, EPingKind::Danger, 0, 0.0) == EPingResult::Accepted);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
