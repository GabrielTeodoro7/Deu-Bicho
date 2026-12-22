// Propagação sonora: portas, paredes e materiais mudam quem ouve; correr atravessa mais do que andar.
#include "HeistRules.h"
#include "SoundPropagation.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using Ob = ESoundObstacle;
int main() {
  using namespace SoundPropagation;
  const float Run = StealthNoise::Loudness(EStealthMove::Run, false), Walk = StealthNoise::Loudness(EStealthMove::Walk, false), Crouch = StealthNoise::Loudness(EStealthMove::Crouch, false);
  const float D400 = 400.f * 400.f, D1000 = 1000.f * 1000.f;
  const Ob Door[] = {Ob::ClosedDoor}, Open[] = {Ob::OpenDoor}, Wall[] = {Ob::Wall}, Thick[] = {Ob::ThickWall}, Two[] = {Ob::ClosedDoor, Ob::Wall};
  // sem obstáculo = igual ao modelo sem propagação
  CHECK(IsHeard(Walk, D400, nullptr, 0) == StealthNoise::IsHeard(Walk, D400) && IsHeard(Walk, D1000, nullptr, 0) == StealthNoise::IsHeard(Walk, D1000));
  // porta fechada altera a propagação; aberta, não
  CHECK(IsHeard(Walk, 600.f * 600.f, Open, 1) && !IsHeard(Walk, 600.f * 600.f, Door, 1));                  // andar a 6 m: ouve com porta aberta, não com fechada
  CHECK(IsHeard(Walk, D400, Door, 1) && !IsHeard(Walk, D400, Wall, 1) && !IsHeard(Run, D1000, Thick, 1));  // parede para o andar; parede grossa segura até a corrida
  // correr passa onde andar não passa; agachar é o mais silencioso
  CHECK(IsHeard(Run, D400, Wall, 1) && !IsHeard(Walk, D400, Wall, 1) && !IsHeard(Crouch, D400, Wall, 1));
  CHECK(EffectiveLoudness(Run, Wall, 1) > EffectiveLoudness(Walk, Wall, 1) && EffectiveLoudness(Walk, Wall, 1) > EffectiveLoudness(Crouch, Wall, 1));
  // monotônico: mais obstáculos nunca aumentam o ruído; ordem não importa; vale o produto
  const Ob WallDoor[] = {Ob::Wall, Ob::ClosedDoor};
  CHECK(EffectiveLoudness(Run, Two, 2) <= EffectiveLoudness(Run, Door, 1) && EffectiveLoudness(Run, Two, 2) <= EffectiveLoudness(Run, Wall, 1));
  CHECK(EffectiveLoudness(Run, Two, 2) == EffectiveLoudness(Run, WallDoor, 2) && std::fabs(EffectiveLoudness(1.f, Two, 2) - 0.55f * 0.35f) < 1e-6f);
  // porta que abre/fecha muda o resultado do mesmo ruído na mesma distância
  CHECK(IsHeard(Walk, 700.f * 700.f, Open, 1) != IsHeard(Walk, 700.f * 700.f, Door, 1));
  // entradas inválidas viram silêncio
  const float NaN = std::numeric_limits<float>::quiet_NaN();
  CHECK(EffectiveLoudness(NaN, Door, 1) == 0.f && EffectiveLoudness(-1.f, Door, 1) == 0.f && EffectiveLoudness(0.f, nullptr, 0) == 0.f && EffectiveLoudness(Run, nullptr, 2) == 0.f);
  CHECK(EffectiveLoudness(Run, Door, -1) == 0.f && EffectiveLoudness(Run, Door, MaxObstacles + 1) == 0.f && !IsHeard(Run, 0.f, nullptr, 3) && !IsHeard(Run, NaN, Door, 1) && !IsHeard(Run, -4.f, Door, 1));
  CHECK(IsHeard(Run, 0.f, nullptr, 0) && Attenuation(Ob::None) == 1.f && Attenuation(static_cast<Ob>(99)) == 1.f);
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
