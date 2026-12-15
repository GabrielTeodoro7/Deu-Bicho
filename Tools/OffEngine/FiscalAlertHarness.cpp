#include "FiscalAlert.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using S = EFiscalState;
int main() {
  FFiscalAlert F;
  F.Tick(1.f, false, false); CHECK(F.State == S::Patrol);
  F.Tick(0.1f, true, false); CHECK(F.State == S::Investigate);
  F.Tick(FFiscalAlert::InvestigateTime + 0.1f, false, false); CHECK(F.State == S::Patrol); // desistiu
  F.Tick(0.1f, true, false); F.Tick(0.1f, false, true); CHECK(F.State == S::Chase);       // viu: persegue
  F.Tick(FFiscalAlert::ChaseMemoryTime - 0.5f, false, false); CHECK(F.State == S::Chase);  // ainda lembra
  F.Tick(1.f, false, false); CHECK(F.State == S::Search);                                  // perdeu: procura
  F.Tick(0.1f, true, false); CHECK(F.State == S::Investigate);                             // barulho na busca
  F.Tick(0.1f, false, true); F.Tick(FFiscalAlert::ChaseMemoryTime + 0.1f, false, false);
  F.Tick(FFiscalAlert::SearchTime + 0.1f, false, false); CHECK(F.State == S::Patrol);     // busca esgota
  F.Tick(0.1f, false, true); F.Tick(0.1f, true, false); CHECK(F.State == S::Chase);        // ouvir não rebaixa perseguição
  FFiscalAlert G; G.Tick(0.f, true, true); G.Tick(-1.f, true, true);
  G.Tick(std::numeric_limits<float>::quiet_NaN(), true, true); CHECK(G.State == S::Patrol); // Dt inválido
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
