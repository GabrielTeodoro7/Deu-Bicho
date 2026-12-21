// Partida simulada: equipe + registro de saque + rodada + ExtractionHold (protótipo) + alerta do Fiscal.
#include "../../Prototypes/ExtractionHold/ExtractionHold.hpp"
#include "HeistRules.h"
#include "HeistSession.h"
#include <cmath>
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using R = EHeistResult;
using deubicho::ExtractionHold;

// Invariantes: o que cada mochila diz carregar/entregar bate com o registro; mundo não tem dono.
static bool Consistent(const FHeistSession& S) {
  int64 Carried[4] = {0, 0, 0, 0}, Delivered = 0;
  for (int32 i = 0; i < S.Loot.Count; ++i) {
    const FLootItem& It = S.Loot.Items[i];
    if (It.State == ELootState::World && It.Owner != -1) return false;
    if (It.State == ELootState::Carried) { if (It.Owner < 0 || It.Owner >= S.Humans) return false; Carried[It.Owner] += It.Value; }
    if (It.State == ELootState::Delivered) Delivered += It.Value;
  }
  int64 BagDelivered = 0;
  for (int32 m = 0; m < 4; ++m) { if (Carried[m] != S.Bags[m].Carried) return false; BagDelivered += S.Bags[m].Delivered; }
  return Delivered == BagDelivered;
}
static void Fill(FHeistSession& S, int32 Items, int32 Value) { for (int32 id = 1; id <= Items; ++id) S.Loot.Add(id, Value, false); }

int main() {
  { // partida completa, 2 jogadores: meta 10 (5 itens de valor 2)
    FHeistSession S; S.Start(UHeistRules::ForCrew(2, 0).LootTarget, 2); Fill(S, 5, 2);
    CHECK(S.PickUp(0, 1, 0.f) && S.PickUp(0, 2, 0.f) && !S.PickUp(1, 1, 0.f) && S.PickUp(1, 3, 0.f)); // item 1 já é do jogador 0
    CHECK(Consistent(S));
    CHECK(S.Deliver(0, 0.f) == 4 && S.Deliver(1, 0.f) == 2 && !S.Round.bExitOpen && Consistent(S));      // 6 de 10
    CHECK(S.PickUp(0, 4, 0.f) && S.PickUp(1, 5, 0.f) && S.Deliver(0, 0.f) == 2 && S.Deliver(1, 0.f) == 2);
    CHECK(S.Round.bExitOpen && S.TotalDelivered() == 10 && Consistent(S));
    ExtractionHold H(3.0);
    S.SetInZone(0, true); CHECK(!S.ExtractionZoneReady());                                               // falta o jogador 1
    S.SetInZone(1, true); CHECK(S.ExtractionZoneReady());
    bool Done = false; int Ticks = 0;
    while (!Done && Ticks < 100) { ++Ticks; Done = H.update(0.5, S.ExtractionZoneReady(), S.Round.bExitOpen, FHeistSession::ExtractionContested(EFiscalState::Patrol)); }
    CHECK(Done && Ticks == 6 && S.OnExtractionHoldComplete() && S.Round.Result == R::Won);
    CHECK(!S.PickUp(0, 1, 0.f) && S.Deliver(0, 0.f) == 0);                                               // rodada encerrada
  }
  { // perseguição reinicia a extração; saída fechada não vence
    FHeistSession S; S.Start(4, 1); Fill(S, 2, 2); S.SetInZone(0, true);
    CHECK(!S.OnExtractionHoldComplete());                                                                // meta não batida
    S.PickUp(0, 1, 0.f); S.PickUp(0, 2, 0.f); S.Deliver(0, 0.f);
    ExtractionHold H(3.0);
    H.update(2.0, S.ExtractionZoneReady(), S.Round.bExitOpen, false);
    H.update(0.5, S.ExtractionZoneReady(), S.Round.bExitOpen, FHeistSession::ExtractionContested(EFiscalState::Chase));
    CHECK(H.progress() == 0.0);
    CHECK(FHeistSession::ExtractionContested(EFiscalState::Chase) && !FHeistSession::ExtractionContested(EFiscalState::Search));
  }
  { // caído bloqueia a extração; reviver libera; pego solta o saque e deixa de ser exigido
    FHeistSession S; S.Start(2, 2); Fill(S, 3, 1);
    S.PickUp(1, 3, 0.f); CHECK(S.Bags[1].Carried == 1);
    S.OnDowned(1);
    CHECK(S.Bags[1].Carried == 0 && S.Loot.Items[S.Loot.Find(3)].State == ELootState::World && Consistent(S)); // soltou o item
    CHECK(S.PickUp(0, 3, 0.f));                                                                            // outro jogador pode pegar
    CHECK(!S.PickUp(1, 1, 0.f));                                                                           // caído não age
    S.PickUp(0, 1, 0.f); S.Deliver(0, 0.f); S.SetInZone(0, true); S.SetInZone(1, true);
    CHECK(S.Round.bExitOpen && !S.ExtractionZoneReady() && !S.OnExtractionHoldComplete());                 // caído bloqueia
    S.OnRevived(1); CHECK(S.ExtractionZoneReady());
    S.OnDowned(1); S.OnCaught(1); CHECK(S.Status[1] == ECrewStatus::Caught && S.ExtractionZoneReady() && S.Round.CrewAlive == 1); // pego sai da conta
    S.OnRevived(1); CHECK(S.Status[1] == ECrewStatus::Caught);                                             // pego não revive
    S.OnCaught(1); CHECK(S.Round.CrewAlive == 1);                                                          // pego duas vezes conta uma
    CHECK(Consistent(S));
  }
  { // equipe toda pega: derrota final
    FHeistSession S; S.Start(5, 2); Fill(S, 2, 3); S.PickUp(0, 1, 0.f);
    S.OnCaught(0);
    CHECK(S.Bags[0].Carried == 0 && S.Loot.Items[S.Loot.Find(1)].State == ELootState::World && S.Loot.Items[S.Loot.Find(1)].Owner == -1); // pego solta o saque
    S.OnCaught(1);
    CHECK(S.Round.Result == R::Lost && Consistent(S) && !S.PickUp(0, 2, 0.f));
    S.SetInZone(0, true); S.SetInZone(1, true); CHECK(!S.OnExtractionHoldComplete());
  }
  { // sem Start e entradas inválidas
    FHeistSession S; CHECK(!S.PickUp(0, 1, 0.f) && S.Deliver(0, 0.f) == 0 && !S.ExtractionZoneReady() && !S.OnExtractionHoldComplete());
    S.Start(2, 2); Fill(S, 1, 1);
    CHECK(!S.PickUp(-1, 1, 0.f) && !S.PickUp(2, 1, 0.f) && !S.PickUp(0, 0, 0.f) && !S.PickUp(0, 99, 0.f));
    CHECK(!S.PickUp(0, 1, std::numeric_limits<float>::quiet_NaN()) && !S.PickUp(0, 1, 1e9f) && S.Bags[0].Carried == 0 && Consistent(S));
    CHECK(S.Deliver(5, 0.f) == 0); S.OnDowned(9); S.OnCaught(-3); S.SetInZone(7, true);
    CHECK(!S.Loot.Add(1, 1, false) && !S.Loot.Add(0, 1, false) && !S.Loot.Add(5, 0, false));                // id repetido/inválido/valor 0
    for (int32 id = 2; id <= FLootRegistry::MaxItems; ++id) CHECK(S.Loot.Add(id, 1, false));
    CHECK(!S.Loot.Add(FLootRegistry::MaxItems + 1, 1, false));                                              // capacidade
  }
  { // item pesado: só com mãos livres; ficar sem nada para entregar não faz nada
    FHeistSession S; S.Start(9, 1); S.Loot.Add(1, 5, true); S.Loot.Add(2, 1, false);
    CHECK(S.PickUp(0, 2, 0.f) && !S.PickUp(0, 1, 0.f) && S.Loot.Items[S.Loot.Find(1)].State == ELootState::World);
    CHECK(S.Deliver(0, 500.f * 500.f) == 0 && S.Bags[0].Carried == 1 && Consistent(S));                     // fora da zona
    CHECK(S.Deliver(0, 0.f) == 1 && S.PickUp(0, 1, 0.f) && S.Bags[0].bCarryingHeavy);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
