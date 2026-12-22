// Cenários obrigatórios da missão (sessão v2): sobrevivência, saque, reanimação, captura, extração, energia, rede,
// pontuação e um passeio aleatório que procura estados impossíveis. Tudo fora da Unreal.
#include "HeistRules.h"
#include "HeistSession.h"
#include <cmath>
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using R = EHeistResult; using A = EAssistResult; using St = ECrewState; using O = EExtractionOutcome;

static void Tick(FHeistSession& S, float Dt, int N) { for (int i = 0; i < N; ++i) { S.Tick(Dt); } }
static int64 TotalValue(const FHeistSession& S) { int64 V = 0; for (int32 i = 0; i < S.Loot.Count; ++i) V += S.Loot.Items[i].Value; return V; }
static const FLootItem& Item(const FHeistSession& S, int32 Id) { return S.Loot.Items[S.Loot.Find(Id)]; }
// 5 itens leves de valor 2 (ids 1..5) = meta 10; o membro 0 entrega tudo => 100% do saque garantido.
static void Rich(FHeistSession& S, int32 Humans, int32 Objectives = 0) {
  S.Start(10, Humans, Objectives);
  for (int32 id = 1; id <= 5; ++id) S.Loot.Add(id, 2, false);
  for (int32 id = 1; id <= 5; ++id) S.PickUp(0, id, 0.f);
  S.Deliver(0, 0.f);
}
static void AllInZone(FHeistSession& S) { for (int32 m = 0; m < S.Humans; ++m) S.SetInZone(m, true); }

static void DownedKeepsBackpack() {
  FHeistSession S; S.Start(9, 2); S.Loot.Add(1, 2, false); S.Loot.Add(2, 3, false); S.Loot.Add(3, 5, true);
  S.PickUp(0, 1, 0.f); S.PickUp(0, 2, 0.f);
  CHECK(S.Damage(0, 1000.f) && S.Crew[0].State == St::Downed);
  CHECK(S.Bags[0].Carried == 5 && Item(S, 1).State == ELootState::Carried && Item(S, 1).Owner == 0 && S.Consistent()); // mochila mantida
  CHECK(!S.PickUp(0, 3, 0.f) && S.Deliver(0, 0.f) == 0);                                                              // caído não age
  S.PickUp(1, 3, 0.f); CHECK(S.Bags[1].bCarryingHeavy);
  S.Damage(1, 1000.f);
  CHECK(Item(S, 3).State == ELootState::World && Item(S, 3).Owner == -1 && S.Bags[1].Carried == 0 && !S.Bags[1].bCarryingHeavy && S.Consistent()); // item na mão cai
  CHECK(TotalValue(S) == 10);
}
static void CapturedDropsLoot() {
  FHeistSession S; S.Start(9, 2); for (int32 id = 1; id <= 3; ++id) S.Loot.Add(id, 2, false);
  S.PickUp(0, 1, 0.f); S.PickUp(0, 2, 0.f);
  CHECK(S.Capture(0, 7) && S.Crew[0].State == St::Captured && S.Confinement[0] == 7);
  CHECK(S.Bags[0].Carried == 0 && Item(S, 1).State == ELootState::World && Item(S, 2).State == ELootState::World && S.Consistent());
  CHECK(!S.Capture(0, 8) && !S.Damage(0, 5.f));                                                                       // preso: nada de captura dupla/dano
  CHECK(S.PickUp(1, 1, 0.f) && S.PickUp(1, 2, 0.f) && S.Bags[1].Carried == 4 && TotalValue(S) == 6 && S.Consistent()); // o saque recuperado não duplica
  S.Tick(1.f); CHECK(S.Bags[0].Carried == 0);
}
static void ContestedItem() {
  for (int Order = 0; Order < 2; ++Order) {
    FHeistSession S; S.Start(9, 2); S.Loot.Add(1, 2, false);
    const int32 First = Order, Second = 1 - Order;
    CHECK(S.PickUp(First, 1, 0.f) && !S.PickUp(Second, 1, 0.f) && Item(S, 1).Owner == First && S.Bags[Second].Carried == 0 && S.Consistent());
    CHECK(S.Deliver(First, 0.f) == 2 && !S.PickUp(Second, 1, 0.f) && S.TotalDelivered() == 2 && S.Consistent());      // entregue não volta a ser pego
  }
}
static void ReviveInterruptedAndSimultaneous() {
  FHeistSession S; S.Start(9, 3); S.Damage(1, 1000.f);
  CHECK(S.BeginRevive(0, 1, 0.f, false) == A::Started && S.Crew[1].State == St::Recovering && S.Consistent());
  CHECK(S.BeginRevive(2, 1, 0.f, false) != A::Started);                                                               // segundo ajudante no mesmo alvo
  S.Damage(2, 1000.f); CHECK(S.BeginRevive(0, 2, 0.f, false) == A::HelperBusy);                                       // mesmo ajudante, dois alvos
  S.Capture(2, 1);                                                                                                    // 2 sai da jogada
  Tick(S, 0.5f, 4);                                                                                                   // 2 s de 3
  CHECK(S.Damage(0, 10.f) && S.Crew[1].State == St::Downed && S.Assist.Slots[1].Kind == EAssistKind::None && S.Consistent()); // atingido: interrompe
  CHECK(S.BeginRevive(0, 1, 0.f, false) == A::Started); Tick(S, 0.5f, 5); CHECK(S.Crew[1].State == St::Recovering);   // progresso perdido: 2,5 s não bastam
  S.Tick(0.5f); CHECK(S.Crew[1].State == St::Recovered && S.Crew[1].Hp == 30.f && S.Consistent());                    // 6º passo = 3 s
  CHECK(!S.Damage(1, 0.f) && S.Damage(1, 10.f) && S.Crew[1].Hp == 10.f);                                              // recuperado fica vulnerável (dano dobrado)
  { // longe demais, ajudante desconecta, alvo capturado, kit médico
    FHeistSession T; T.Start(9, 3); T.Damage(1, 1000.f);
    CHECK(T.BeginRevive(0, 1, 500.f * 500.f, false) == A::TooFar && T.BeginRevive(0, 1, std::numeric_limits<float>::quiet_NaN(), false) == A::TooFar);
    CHECK(T.BeginRevive(0, 1, 0.f, true) == A::NoMedkit && T.BeginRevive(0, 0, 0.f, false) == A::InvalidIndex && T.BeginRevive(0, 5, 0.f, false) == A::InvalidIndex);
    CHECK(T.BeginRevive(0, 2, 0.f, false) == A::TargetInvalidState);                                                  // alvo saudável
    T.GiveMedkit(0); CHECK(T.BeginRevive(0, 1, 0.f, true) == A::Started); Tick(T, 0.5f, 2); T.ReportAssistDistance(1, 900.f * 900.f);
    CHECK(T.Crew[1].State == St::Downed && T.Consistent());                                                           // se afastou: interrompe
    CHECK(T.BeginRevive(0, 1, 0.f, true) == A::Started); T.Disconnect(0); CHECK(T.Crew[1].State == St::Downed && T.MedKits[0] == 1 && T.Consistent()); // desconexão não gasta o kit
    T.Reconnect(0); CHECK(T.BeginRevive(0, 1, 0.f, true) == A::Started); T.Capture(1, 3); CHECK(T.Crew[1].State == St::Captured && T.Assist.Slots[1].Kind == EAssistKind::None && T.Consistent());
    FHeistSession K; K.Start(9, 2); K.Damage(1, 1000.f); K.GiveMedkit(0); K.BeginRevive(0, 1, 0.f, true); Tick(K, 0.5f, 3);
    CHECK(K.Crew[1].State == St::Recovered && K.Crew[1].Hp == 60.f && K.MedKits[0] == 0 && K.Consistent());          // kit: 1,5 s, mais vida, consumido uma vez
    FHeistSession Th; Th.Start(9, 2); Th.Damage(1, 1000.f); Th.BeginRevive(0, 1, 0.f, false); Th.SetAssistThreat(1, true); Tick(Th, 0.5f, 6);
    CHECK(Th.Crew[1].State == St::Recovering); Tick(Th, 0.5f, 6); CHECK(Th.Crew[1].State == St::Recovered);          // inimigo perto: mais lento, não impossível
  }
}
static void BleedingDuringTransport() {
  FHeistSession S; S.Start(9, 3); S.Loot.Add(3, 5, true); S.PickUp(0, 3, 0.f); S.Damage(1, 1000.f);
  CHECK(S.BeginCarry(0, 1, 0.f) && S.Crew[1].State == St::Carried && Item(S, 3).State == ELootState::World && S.Bags[0].Carried == 0); // carregar derruba o pesado
  CHECK(S.Carrying[0] == 1 && S.CarriedBy[1] == 0 && S.Consistent());
  const FCarryEffects E = S.EffectsFor(0);
  CHECK(E.Speed < 1.f && E.StaminaDrain > 1.f && E.Visibility > 1.f && !E.bCanUseEquipment);
  CHECK(S.Loudness(0, EStealthMove::Walk) > S.Loudness(2, EStealthMove::Walk) && S.Loudness(0, EStealthMove::Run) > S.Loudness(0, EStealthMove::Walk)); // carregar faz barulho
  S.Loot.Add(4, 1, false); CHECK(!S.PickUp(0, 4, 0.f) && S.Stabilize(0, 1, 0.f) == false);                          // mãos ocupadas
  Tick(S, 1.f, 59); CHECK(S.Crew[1].State == St::Carried && S.Crew[1].IsBleeding() && S.Consistent());
  S.Tick(1.f);
  CHECK(S.Crew[1].State == St::Dead && S.Carrying[0] == -1 && S.CarriedBy[1] == -1 && S.PickUp(0, 4, 0.f) && S.Consistent()); // sangrou até morrer: carregador livre
  FHeistSession T; T.Start(9, 3); T.Damage(1, 1000.f); T.BeginCarry(0, 1, 0.f); T.GiveMedkit(2); Tick(T, 1.f, 30);
  CHECK(T.Stabilize(2, 1, 0.f) && T.MedKits[2] == 0); Tick(T, 1.f, 300); CHECK(T.Crew[1].State == St::Carried && T.Consistent()); // estancado por um terceiro
  T.EndCarry(0); CHECK(T.Crew[1].State == St::Downed && T.Carrying[0] == -1 && T.CarriedBy[1] == -1 && !T.EndCarry(0) && T.Consistent());
  FHeistSession U; U.Start(9, 3); U.Damage(1, 1000.f); U.BeginCarry(0, 1, 0.f); U.Damage(0, 1000.f); // carregador cai: solta o amigo
  CHECK(U.Crew[0].State == St::Downed && U.Crew[1].State == St::Downed && U.Carrying[0] == -1 && U.Consistent());
  FHeistSession V; V.Start(9, 3); V.Damage(1, 1000.f); V.BeginCarry(0, 1, 0.f); V.Capture(0, 2);                       // carregador capturado: amigo é solto, não perdido
  CHECK(V.Crew[1].State == St::Downed && V.Carrying[0] == -1 && V.Consistent());
  FHeistSession W; W.Start(9, 3); W.Damage(1, 1000.f); W.BeginCarry(0, 1, 0.f); W.Capture(1, 2);                       // carregado capturado: carregador livre
  CHECK(W.Crew[1].State == St::Captured && W.Carrying[0] == -1 && W.Consistent());
  CHECK(!W.BeginCarry(0, 2, 0.f) && !W.BeginCarry(0, 0, 0.f) && !W.BeginCarry(0, 1, 0.f));                          // não carrega saudável/si mesmo/capturado
}
static void RescueAndCapture() {
  FHeistSession S; S.Start(9, 3); S.Capture(2, 7);
  CHECK(S.BeginRescue(0, 2, 0.f) == A::Started && S.BeginRescue(1, 2, 0.f) == A::TargetBusy && S.BeginRescue(0, 1, 0.f) == A::TargetInvalidState);
  Tick(S, 1.f, 4); CHECK(S.Crew[2].State == St::Captured); S.Tick(1.f);                                                // 5 s de resgate
  CHECK(S.Crew[2].State == St::Recovered && S.Crew[2].Hp == 30.f && S.Consistent());
  FHeistSession T; T.Start(9, 3); T.Capture(2, 7); T.BeginRescue(0, 2, 0.f); Tick(T, 1.f, 2);
  CHECK(T.Capture(0, 8) && T.Assist.Slots[2].Kind == EAssistKind::None && T.Crew[2].State == St::Captured && T.Crew[0].State == St::Captured && T.Consistent()); // o socorrista também foi pego
  CHECK(T.BeginRescue(1, 0, 0.f) == A::Started && T.BeginRescue(1, 2, 0.f) == A::HelperBusy);
  CHECK(T.TryEscape(2, false) && !T.TryEscape(2, true) && T.Crew[2].State == St::Captured);                          // fuga limitada: 1 tentativa
  FHeistSession U; U.Start(9, 3); U.Capture(1, 1); Tick(U, 1.f, 119); CHECK(U.Crew[1].State == St::Captured && U.Round.Result == R::InProgress); U.Tick(1.f);
  CHECK(U.Crew[1].State == St::Dead && U.Consistent());                                                              // demora: o capturado se perde
  FHeistSession E; E.Start(9, 3); E.Capture(2, 7); E.BeginRescue(0, 2, 0.f); CHECK(E.TryEscape(2, true) && E.Assist.Slots[2].Kind == EAssistKind::None && !E.Assist.HelperBusy(0) && E.Consistent()); // fugiu no meio do resgate (regressão achada pelo passeio aleatório)
  FHeistSession V; V.Start(9, 3); V.Capture(1, 1); CHECK(V.TryEscape(1, true) && V.Crew[1].State == St::Recovered && V.Consistent());
}
static void DeathRecovery() {
  FHeistSession S; S.Start(9, 3, 0, 1); S.Loot.Add(1, 2, false); S.Loot.Add(2, 3, false); S.PickUp(1, 1, 0.f); S.PickUp(1, 2, 0.f);
  const int32 Count = S.Loot.Count; const int64 Value = TotalValue(S);
  S.Damage(1, 1000.f); S.Damage(1, 1000.f);
  CHECK(S.Crew[1].State == St::Dead && S.Bags[1].Carried == 0 && Item(S, 1).State == ELootState::World && S.Consistent());
  CHECK(!S.RecoverDead(1, false));                                                                                   // instalação sem energia
  CHECK(!S.RecoverDead(0, true));                                                                                    // vivo não é recuperado
  CHECK(S.RecoverDead(1, true) && S.Crew[1].State == St::Recovered && S.Crew[1].Hp == 20.f && S.RecoveryTokens == 0 && S.RecoveriesUsed == 1);
  CHECK(S.Bags[1].Carried == 0 && S.Bags[1].Delivered == 0 && S.Loot.Count == Count && TotalValue(S) == Value && S.Consistent()); // volta de mãos vazias: sem duplicar
  CHECK(S.PickUp(0, 1, 0.f) && S.PickUp(1, 2, 0.f) && S.Consistent());                                                // o saque antigo segue no mundo, uma vez só
  S.Damage(1, 1000.f); S.Damage(1, 1000.f); S.AddRecoveryToken();
  CHECK(S.Crew[1].State == St::Dead && !S.RecoverDead(1, true));                                                      // 1 retorno por pessoa por missão
  S.Damage(2, 1000.f); S.Damage(2, 1000.f); CHECK(S.RecoverDead(2, true) && S.RecoveriesUsed == 2);                  // gasta o 2º e último
  S.AddRecoveryToken(); S.Damage(2, 1000.f); S.Damage(2, 1000.f); CHECK(!S.RecoverDead(2, true) && S.RecoveriesUsed == 2 && S.Consistent()); // limite por missão
  FHeistSession T; T.Start(9, 2, 0, 1); T.Damage(0, 1000.f); T.Damage(0, 1000.f);
  T.Disconnect(0); CHECK(!T.RecoverDead(0, true)); T.Reconnect(0);                                                    // desconectado não volta
  T.Damage(1, 1000.f); CHECK(!T.RecoverDead(0, true));                                                                // ninguém apto para operar a instalação
  FHeistSession U; U.Start(9, 2, 0, 0); U.Damage(0, 1000.f); U.Damage(0, 1000.f); CHECK(!U.RecoverDead(0, true));    // sem recurso raro
  FHeistSession V; V.Start(9, 3, 0, 7); CHECK(V.RecoveryTokens == FHeistSession::MaxRecoveries);                      // tokens limitados
}
static void AllDownedAndDefeat() {
  FHeistSession S; S.Start(9, 2); S.Damage(0, 1000.f); S.Tick(0.1f);
  CHECK(S.Round.Result == R::InProgress && S.Crew[1].IsAble());                                                      // um segue de pé
  S.Damage(1, 1000.f); S.Tick(0.1f);
  CHECK(S.Round.Result == R::Lost && S.Outcome == O::Defeat && S.Reward == 0 && S.Consistent());                    // todos caídos, sem saída: derrota
  CHECK(!S.PickUp(0, 1, 0.f) && !S.Damage(0, 1.f) && S.BeginRevive(0, 1, 0.f, false) == A::InvalidIndex && !S.RecoverDead(0, true));
  FHeistSession T; T.Start(9, 1); T.Damage(0, 1000.f); Tick(T, 1.f, 3);                                              // solo: autorreanimação legítima segura a partida
  CHECK(T.Round.Result == R::InProgress && T.BeginSelfRevive(0) == A::Started && T.Crew[0].State == St::Recovering && T.Consistent());
  Tick(T, 1.f, 5); CHECK(T.Crew[0].State == St::Recovering); T.Tick(1.f);                                            // 6 s
  CHECK(T.Crew[0].State == St::Recovered && T.SelfRevives[0] == 0 && T.Consistent());
  T.Damage(0, 1000.f); T.Tick(1.f); CHECK(T.Round.Result == R::Lost && T.Outcome == O::Defeat);                      // sem carga de novo: derrota
  FHeistSession U; U.Start(9, 1); U.Damage(0, 1000.f); Tick(U, 1.f, 59); CHECK(U.Round.Result == R::InProgress);     // não trava: sangrar encerra
  U.Tick(1.f); CHECK(U.Crew[0].State == St::Dead && U.Round.Result == R::Lost);
  FHeistSession V; V.Start(9, 2); V.Damage(0, 1000.f); V.Capture(1, 1); Tick(V, 1.f, 5);                             // capturado com fuga disponível mantém a esperança
  CHECK(V.Round.Result == R::InProgress); V.TryEscape(1, false); V.Tick(1.f); CHECK(V.Round.Result == R::Lost && V.Outcome == O::Defeat);
  FHeistSession W; W.Start(9, 2); W.Capture(0, 1); W.Capture(1, 2); W.TryEscape(0, false); W.TryEscape(1, false); W.Tick(1.f);
  CHECK(W.Round.Result == R::Lost);                                                                                  // fugas esgotadas e ninguém para resgatar
  FHeistSession X; X.Start(9, 2); X.Damage(0, 1000.f); X.BeginSelfRevive(0); CHECK(X.SelfRevives[0] == 0 && X.BeginSelfRevive(0) == A::NoMedkit); // coop não tem autorreanimação
}
static void ExtractionFlows() {
  { // coletiva perfeita (5 s), nada instantâneo
    FHeistSession S; Rich(S, 3); AllInZone(S); const int32 Delivered = S.TotalDelivered();
    Tick(S, 1.f, 4); CHECK(S.Round.Result == R::InProgress && S.Hold.Outcome == O::Perfect);
    S.Tick(1.f);
    CHECK(S.Round.Result == R::Won && S.Outcome == O::Perfect && S.Reward == ExtractionScore::Points(O::Perfect, Delivered, 0) && S.Reward == 1000);
    CHECK(S.Crew[0].State == St::Extracted && S.Crew[2].State == St::Extracted && S.Consistent() && !S.PickUp(0, 1, 0.f));
  }
  { // mochila cheia no momento da saída sai junto e conta
    FHeistSession S; S.Start(4, 2); S.Loot.Add(1, 2, false); S.Loot.Add(2, 2, false); S.PickUp(0, 1, 0.f); S.PickUp(1, 2, 0.f); AllInZone(S);
    Tick(S, 1.f, 5); CHECK(S.Round.Result == R::Won && S.Outcome == O::Perfect && S.TotalDelivered() == 4 && Item(S, 1).State == ELootState::Delivered && S.Consistent());
  }
  { // sem objetivo obrigatório: fuga de emergência NÃO contradiz a campanha
    FHeistSession S; Rich(S, 3, 1); AllInZone(S); Tick(S, 1.f, 5);
    CHECK(S.Round.Result == R::Lost && S.Outcome == O::MissionIncomplete && S.Reward == ExtractionScore::Points(O::MissionIncomplete, 10, 0));
    FHeistSession T; Rich(T, 3, 1); T.CompleteObjective(); T.CompleteObjective(); AllInZone(T); Tick(T, 1.f, 5); CHECK(T.Outcome == O::Perfect && T.ObjectivesDone == 1);
  }
  { // fuga de emergência: caído ficou para trás, pontua menos que reviver e levar
    FHeistSession S; Rich(S, 3); S.Damage(2, 1000.f); S.SetInZone(0, true); S.SetInZone(1, true); Tick(S, 1.f, 5);
    CHECK(S.Round.Result == R::Won && S.Outcome == O::Emergency && S.Reward == ExtractionScore::Points(O::Emergency, 10, 1) && S.Crew[2].State == St::Downed && S.Consistent());
    FHeistSession C; Rich(C, 3); C.Damage(2, 1000.f); C.BeginCarry(0, 2, 0.f); AllInZone(C); Tick(C, 1.f, 5);                // levado nos braços: Parcial
    CHECK(C.Outcome == O::Partial && C.Crew[2].State == St::Extracted && C.Reward == 700 && C.Reward > S.Reward && C.Consistent());
    FHeistSession P; Rich(P, 3); P.Damage(2, 1000.f); P.BeginRevive(0, 2, 0.f, false); Tick(P, 1.f, 3); AllInZone(P); Tick(P, 1.f, 5); // reviver antes: Perfeita
    CHECK(P.Outcome == O::Perfect && P.Reward == 1000 && P.Reward > C.Reward);
    FHeistSession D; Rich(D, 3); D.Damage(2, 1000.f); D.Damage(2, 1000.f); AllInZone(D); Tick(D, 1.f, 5);                    // baixa: Parcial
    CHECK(D.Outcome == O::Partial && D.Reward == 700);
  }
  { // captura DURANTE a extração: o resultado muda, o progresso recomeça (revalidação), inclusive no último instante
    FHeistSession S; Rich(S, 3); AllInZone(S); Tick(S, 1.f, 4); CHECK(S.Hold.Elapsed == 4.f && S.Hold.Outcome == O::Perfect);
    S.Capture(2, 5); S.Tick(1.f);
    CHECK(S.Round.Result == R::InProgress && S.Hold.Outcome == O::Emergency && S.Hold.Elapsed == 1.f && S.Crew[2].State == St::Captured);
    Tick(S, 1.f, 4); CHECK(S.Round.Result == R::Won && S.Outcome == O::Emergency && S.Reward == ExtractionScore::Points(O::Emergency, 10, 1) && S.Consistent());
  }
  { // mudança de equipe durante a extração: o passo da troca conta (bug do 1º tick)
    FHeistSession S; Rich(S, 3); S.SetInZone(0, true); S.SetInZone(1, true); Tick(S, 1.f, 3); CHECK(S.Hold.Outcome == O::Emergency && S.Hold.Elapsed == 3.f); // terceiro apto fora da zona
    S.SetInZone(2, true); S.Tick(1.f); CHECK(S.Hold.Outcome == O::Perfect && S.Hold.Elapsed == 1.f);
    Tick(S, 1.f, 3); CHECK(S.Round.Result == R::InProgress); S.Tick(1.f); CHECK(S.Round.Result == R::Won && S.Outcome == O::Perfect);               // 5 passos após a troca, não 6
    FHeistSession T; Rich(T, 3); AllInZone(T); Tick(T, 1.f, 3); T.SetInZone(1, false); T.Tick(1.f); CHECK(T.Hold.Outcome == O::Emergency && T.Hold.Elapsed == 1.f);
    T.SetInZone(0, false); T.SetInZone(2, false); T.Tick(1.f); CHECK(T.Hold.Elapsed == 0.f && T.Hold.Outcome == O::None);                        // zona vazia zera
  }
  { // ameaça (Fiscal em perseguição) interrompe; passou, recomeça do zero
    FHeistSession S; Rich(S, 2); AllInZone(S); Tick(S, 1.f, 3); S.SetThreat(true); S.Tick(1.f); CHECK(S.Hold.Elapsed == 0.f);
    S.SetThreat(false); Tick(S, 1.f, 4); CHECK(S.Round.Result == R::InProgress); S.Tick(1.f); CHECK(S.Round.Result == R::Won);
  }
  { // falha de energia: manivela manual, 8 s; cair no meio reinicia; volta e fica 5 s
    FHeistSession S; Rich(S, 2); AllInZone(S); S.SetExitPowered(false); Tick(S, 1.f, 7); CHECK(S.Round.Result == R::InProgress); S.Tick(1.f);
    CHECK(S.Round.Result == R::Won && S.Outcome == O::Perfect);                                                                                 // sem energia ainda é perfeita, só mais lenta
    FHeistSession T; Rich(T, 2); AllInZone(T); Tick(T, 1.f, 4); T.SetExitPowered(false); T.Tick(1.f); CHECK(T.Hold.Required == 8.f && T.Hold.Elapsed == 1.f);
    T.SetExitPowered(true); T.Tick(1.f); CHECK(T.Hold.Required == 5.f && T.Hold.Elapsed == 1.f);
  }
  { // saque insuficiente e solo
    FHeistSession S; S.Start(10, 1); S.SetInZone(0, true); Tick(S, 1.f, 5); CHECK(S.Outcome == O::MissionIncomplete && S.Round.Result == R::Lost && S.Reward == 0);
    FHeistSession T; T.Start(10, 1); for (int32 id = 1; id <= 3; ++id) T.Loot.Add(id, 2, false); for (int32 id = 1; id <= 3; ++id) T.PickUp(0, id, 0.f);
    T.Deliver(0, 0.f); T.SetInZone(0, true); Tick(T, 1.f, 5); CHECK(T.Outcome == O::Partial && T.Round.Result == R::Won && T.Reward == 6 * 70); // 60%: parcial
  }
}
static void NetworkAndDisconnect() {
  { // carregando e desconecta: amigo é solto e continua sangrando; pesado cai; nada se duplica
    FHeistSession S; S.Start(9, 3); S.Loot.Add(1, 2, false); S.PickUp(0, 1, 0.f); S.Damage(1, 1000.f); S.BeginCarry(0, 1, 0.f);
    CHECK(S.Disconnect(0) && S.Crew[1].State == St::Downed && S.Carrying[0] == -1 && S.CarriedBy[1] == -1 && S.Bags[0].Carried == 2 && S.Consistent()); // mochila fica durante a tolerância
    CHECK(!S.Disconnect(0) && !S.PickUp(0, 1, 0.f) && S.BeginRevive(0, 1, 0.f, false) == A::HelperUnable);
  }
  { // desconectar caído não pausa o sangramento
    FHeistSession S; S.Start(9, 3); S.Damage(1, 1000.f); S.Disconnect(1); Tick(S, 1.f, 59); CHECK(S.Crew[1].State == St::Downed); S.Tick(1.f); CHECK(S.Crew[1].State == St::Dead && S.Consistent());
  }
  { // desconectar durante reanimação: volta a Caído (progresso perdido); quem era o alvo e sumiu também
    FHeistSession S; S.Start(9, 3); S.Damage(1, 1000.f); S.BeginRevive(0, 1, 0.f, false); S.Tick(1.f); S.Disconnect(1);
    CHECK(S.Crew[1].State == St::Downed && S.Assist.Slots[1].Kind == EAssistKind::None && S.Consistent());
    FHeistSession T; T.Start(9, 3); T.Capture(2, 1); T.BeginRescue(0, 2, 0.f); T.Disconnect(0); CHECK(T.Assist.Slots[2].Kind == EAssistKind::None && T.Crew[2].State == St::Captured && T.Consistent());
  }
  { // tolerância esgotada: ausente vira baixa, a mochila vai ao mundo UMA vez; reconectar depois não restaura nada
    FHeistSession S; S.Start(9, 3); S.Loot.Add(1, 2, false); S.PickUp(1, 1, 0.f); const int64 V = TotalValue(S); S.Disconnect(1);
    Tick(S, 1.f, 29); CHECK(S.Crew[1].State == St::Healthy && S.Bags[1].Carried == 2); S.Tick(1.f);
    CHECK(S.Crew[1].State == St::Dead && S.Bags[1].Carried == 0 && Item(S, 1).State == ELootState::World && TotalValue(S) == V && S.Consistent());
    S.Reconnect(1); CHECK(S.Bags[1].Carried == 0 && S.Crew[1].State == St::Dead && S.Consistent());
  }
  { // reconexão dentro da tolerância restaura o estado
    FHeistSession S; S.Start(9, 3); S.Loot.Add(1, 2, false); S.PickUp(1, 1, 0.f); S.Damage(1, 40.f); const float Hp = S.Crew[1].Hp;
    S.Disconnect(1); Tick(S, 1.f, 20); CHECK(S.Reconnect(1) && !S.Reconnect(1) && S.Crew[1].State == St::Injured && S.Crew[1].Hp == Hp && S.Bags[1].Carried == 2 && S.AwayFor[1] == 0.f && S.Consistent());
    CHECK(S.Deliver(1, 0.f) == 2 && S.Consistent()); Tick(S, 1.f, 100); CHECK(S.Crew[1].State == St::Injured);
  }
  { // ausente em tolerância não bloqueia a extração dos outros nem é dado como abandonado
    FHeistSession S; Rich(S, 3); S.SetInZone(0, true); S.SetInZone(1, true); S.Disconnect(2); Tick(S, 1.f, 5);
    CHECK(S.Round.Result == R::Won && S.Outcome == O::Perfect && S.Crew[2].State == St::Healthy);
  }
  { // único apto desconecta: dentro da tolerância a partida segue; esgotada, derrota (não trava)
    FHeistSession S; S.Start(9, 2); S.Damage(1, 1000.f); S.Disconnect(0); Tick(S, 1.f, 10); CHECK(S.Round.Result == R::InProgress); Tick(S, 1.f, 25);
    CHECK(S.Round.Result == R::Lost && S.Outcome == O::Defeat);
  }
  { // pesado na mão cai ao desconectar
    FHeistSession S; S.Start(9, 2); S.Loot.Add(1, 5, true); S.PickUp(0, 1, 0.f); S.Disconnect(0); CHECK(Item(S, 1).State == ELootState::World && S.Consistent());
  }
}
static void InvalidInputs() {
  FHeistSession S; CHECK(!S.PickUp(0, 1, 0.f) && S.Deliver(0, 0.f) == 0 && !S.Damage(0, 5.f) && !S.Capture(0, 1) && !S.Disconnect(0) && S.Consistent()); S.Tick(1.f); // sem Start
  S.Start(2, 2); S.Loot.Add(1, 1, false);
  CHECK(!S.PickUp(-1, 1, 0.f) && !S.PickUp(2, 1, 0.f) && !S.PickUp(0, 0, 0.f) && !S.PickUp(0, 99, 0.f) && !S.PickUp(0, 1, std::numeric_limits<float>::quiet_NaN()) && !S.PickUp(0, 1, 1e9f));
  CHECK(!S.Damage(-1, 5.f) && !S.Damage(9, 5.f) && !S.Damage(0, std::numeric_limits<float>::quiet_NaN()) && !S.Damage(0, -3.f) && !S.Capture(7, 1) && !S.TryEscape(9, true));
  S.SetInZone(9, true); S.GiveMedkit(-1); S.GiveMedkit(0, -5); S.Tick(std::numeric_limits<float>::quiet_NaN()); S.Tick(-1.f); S.ReportAssistDistance(9, 0.f); S.SetAssistThreat(-1, true);
  CHECK(S.BeginSelfRevive(9) == A::InvalidIndex && !S.Stabilize(0, 0, 0.f) && !S.EndCarry(0) && !S.EndCarry(9) && S.Consistent());
  CHECK(!S.Loot.Add(1, 1, false) && !S.Loot.Add(0, 1, false) && !S.Loot.Add(5, 0, false));                              // id repetido/inválido/valor 0
  for (int32 id = 2; id <= FLootRegistry::MaxItems; ++id) CHECK(S.Loot.Add(id, 1, false));
  CHECK(!S.Loot.Add(FLootRegistry::MaxItems + 1, 1, false));
  FHeistSession H; H.Start(9, 1); H.Loot.Add(1, 5, true); H.Loot.Add(2, 1, false);
  CHECK(H.PickUp(0, 2, 0.f) && !H.PickUp(0, 1, 0.f) && H.Deliver(0, 500.f * 500.f) == 0 && H.Deliver(0, 0.f) == 1 && H.PickUp(0, 1, 0.f) && H.Bags[0].bCarryingHeavy && H.Consistent());
}
// Passeio aleatório: qualquer sequência de eventos mantém as invariantes e conserva o saque (nem some nem duplica).
static void Fuzz() {
  uint32 Rng = 0x9e3779b9u; auto Next = [&Rng](uint32 N) { Rng ^= Rng << 13; Rng ^= Rng >> 17; Rng ^= Rng << 5; return Rng % N; };
  int64 Bad = 0, Ops = 0;
  for (int Run = 0; Run < 4000 && Bad == 0; ++Run) {
    FHeistSession S; const int32 H = 1 + static_cast<int32>(Next(4)); S.Start(6 + static_cast<int32>(Next(10)), H, static_cast<int32>(Next(2)), static_cast<int32>(Next(3)));
    for (int32 id = 1; id <= 8; ++id) S.Loot.Add(id, 1 + static_cast<int32>(Next(3)), id == 8);
    const int32 Count = S.Loot.Count; const int64 Value = TotalValue(S);
    for (int Step = 0; Step < 160 && S.Round.Result == R::InProgress; ++Step) {
      const int32 a = static_cast<int32>(Next(5)) - (Next(9) == 0 ? 1 : 0), b = static_cast<int32>(Next(5)); // às vezes índice inválido
      const float Dist = Next(6) == 0 ? 900.f * 900.f : 0.f;
      switch (Next(24)) {
        case 0: case 1: S.PickUp(a, 1 + static_cast<int32>(Next(9)), Dist); break;
        case 2: S.Deliver(a, Dist); break;
        case 3: S.Damage(a, Next(3) == 0 ? 1000.f : 5.f + static_cast<float>(Next(40))); break;
        case 4: S.Capture(a, static_cast<int32>(Next(4))); break;
        case 5: S.TryEscape(a, Next(2) == 0); break;
        case 6: S.BeginRevive(a, b, Dist, Next(2) == 0); break;
        case 7: S.BeginRescue(a, b, Dist); break;
        case 8: S.BeginSelfRevive(a); break;
        case 9: S.BeginCarry(a, b, Dist); break;
        case 10: S.EndCarry(a); break;
        case 11: S.Stabilize(a, b, Dist); break;
        case 12: S.GiveMedkit(a); break;
        case 13: S.Disconnect(a); break;
        case 14: S.Reconnect(a); break;
        case 15: S.RecoverDead(a, Next(4) != 0); break;
        case 16: S.SetInZone(a, Next(2) == 0); break;
        case 17: S.SetExitPowered(Next(2) == 0); break;
        case 18: S.SetThreat(Next(5) == 0); break;
        case 19: S.CompleteObjective(); break;
        case 20: S.ReportAssistDistance(a, Dist); break;
        case 21: S.SetAssistThreat(a, Next(2) == 0); break;
        default: S.Tick(0.25f + static_cast<float>(Next(8)) * 0.4f); break;
      }
      ++Ops;
      int32 Line = 0; if (!S.Consistent(&Line) || S.Loot.Count != Count || TotalValue(S) != Value) { ++Bad; std::printf("  estado impossível: run %d passo %d (HeistSession.h:%d)\n", Run, Step, Line); break; }
    }
  }
  CHECK(Bad == 0 && Ops > 100000);
}

int main() {
  DownedKeepsBackpack(); CapturedDropsLoot(); ContestedItem(); ReviveInterruptedAndSimultaneous(); BleedingDuringTransport(); RescueAndCapture();
  DeathRecovery(); AllDownedAndDefeat(); ExtractionFlows(); NetworkAndDisconnect(); InvalidInputs(); Fuzz();
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
