// Encadeia ruído + visão + alerta em cenas simuladas (1 tick = 0.1 s) para achar incoerências entre as peças.
#include "FiscalAlert.h"
#include "StealthNoise.h"
#include "StealthVision.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using S = EFiscalState;
static void Step(FFiscalAlert& F, float Dist, EStealthMove M, bool bHeavy, bool bLOS, bool bHidden) {
  const bool Heard = StealthNoise::IsHeard(StealthNoise::Loudness(M, bHeavy), Dist * Dist);
  F.Tick(0.1f, Heard, StealthVision::CanSee(Dist * Dist, bLOS, bHidden));
}
int main() {
  { FFiscalAlert F; Step(F, 1400.f, EStealthMove::Run, false, false, false); CHECK(F.State == S::Investigate); } // correr atrás da parede é ouvido
  { FFiscalAlert F; Step(F, 1400.f, EStealthMove::Crouch, false, false, false); CHECK(F.State == S::Patrol); }   // agachado passa
  { FFiscalAlert F; Step(F, 600.f, EStealthMove::Crouch, true, false, false); CHECK(F.State == S::Investigate); } // saque pesado denuncia (0.5*1500=750)
  { // visto -> some em esconderijo -> memória -> busca -> volta à patrulha
    FFiscalAlert F; Step(F, 1000.f, EStealthMove::Walk, false, true, false); CHECK(F.State == S::Chase);
    for (int i = 0; i < 40; ++i) Step(F, 1000.f, EStealthMove::Crouch, false, true, true); // escondido, silencioso
    CHECK(F.State == S::Search);
    for (int i = 0; i < 70; ++i) Step(F, 1000.f, EStealthMove::Crouch, false, true, true);
    CHECK(F.State == S::Patrol);
  }
  { // escondido mas correndo perto: ainda é pego
    FFiscalAlert F; Step(F, 100.f, EStealthMove::Run, false, true, true); CHECK(F.State == S::Chase);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
