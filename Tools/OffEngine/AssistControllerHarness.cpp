// Interação exclusiva: um ajudante por alvo, um alvo por ajudante, tempos, kit médico, ameaça e entradas inválidas.
#include "AssistController.h"
#include "HeistRules.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using R = EAssistResult; using K = EAssistKind;
int main() {
  const FAssistConfig Cfg;
  { // 3 s de referência: 6 passos de 0,5 s; não é instantâneo
    FAssistController A; CHECK(A.Begin(K::Revive, 0, 1, false, Cfg) == R::Started);
    int N = 0; bool Done = false; while (!Done && N < 50) { ++N; Done = A.Advance(1, 0.5f, Cfg); } CHECK(Done && N == 6);
  }
  { // exclusividade: segundo ajudante no mesmo alvo e mesmo ajudante em dois alvos são recusados
    FAssistController A; CHECK(A.Begin(K::Revive, 0, 2, false, Cfg) == R::Started);
    CHECK(A.Begin(K::Revive, 1, 2, false, Cfg) == R::TargetBusy);                     // reanimação simultânea no mesmo alvo
    CHECK(A.Begin(K::Revive, 0, 3, false, Cfg) == R::HelperBusy);                     // um ajudante, um alvo
    CHECK(A.Begin(K::Rescue, 1, 2, false, Cfg) == R::TargetBusy);                     // nem resgate em cima de reanimação
    CHECK(A.Begin(K::Revive, 1, 3, false, Cfg) == R::Started && A.Slots[2].Helper == 0 && A.Slots[3].Helper == 1);
    A.Cancel(2); CHECK(A.Slots[2].Kind == K::None && A.Slots[2].Progress == 0.f && A.Begin(K::Revive, 1, 2, false, Cfg) == R::HelperBusy && A.Begin(K::Revive, 0, 2, false, Cfg) == R::Started); // interrompida perde o progresso
  }
  { // kit médico: metade do tempo; só vale para reanimação; resgate demora mais; autorreanimação é mais lenta
    FAssistController A; A.Begin(K::Revive, 0, 1, true, Cfg); CHECK(A.Slots[1].Required == 1.5f && A.Slots[1].bMedkit);
    A.Begin(K::Rescue, 0 + 2, 3, true, Cfg); CHECK(A.Slots[3].Required == 5.f && !A.Slots[3].bMedkit);
    FAssistController S; CHECK(S.Begin(K::SelfRevive, 2, 2, false, Cfg) == R::Started && S.Slots[2].Required == 6.f && S.Slots[2].Required > Cfg.ReviveSeconds);
  }
  { // ameaça perto deixa mais lento (não pausa)
    FAssistController A; A.Begin(K::Revive, 0, 1, false, Cfg); A.SetThreat(1, true);
    for (int i = 0; i < 6; ++i) CHECK(!A.Advance(1, 0.5f, Cfg));
    A.SetThreat(1, false); int N = 0; bool D = false; while (!D && N < 20) { ++N; D = A.Advance(1, 0.5f, Cfg); } CHECK(D && N <= 3);
    FAssistConfig Stall; Stall.ThreatSpeedFactor = -1.f; FAssistController B; B.Begin(K::Revive, 0, 1, false, Stall); B.SetThreat(1, true); CHECK(!B.Advance(1, 1.f, Stall) && B.Slots[1].Progress == 0.f);
  }
  { // tipos e índices inválidos; SelfRevive exige ajudante == alvo; demais exigem diferente
    FAssistController A;
    CHECK(A.Begin(K::Revive, -1, 1, false, Cfg) == R::InvalidIndex && A.Begin(K::Revive, 0, 4, false, Cfg) == R::InvalidIndex);
    CHECK(A.Begin(K::None, 0, 1, false, Cfg) == R::InvalidKind && A.Begin(static_cast<K>(9), 0, 1, false, Cfg) == R::InvalidKind);
    CHECK(A.Begin(K::Revive, 1, 1, false, Cfg) == R::InvalidKind && A.Begin(K::SelfRevive, 0, 1, false, Cfg) == R::InvalidKind);
    CHECK(!A.Advance(0, 1.f, Cfg) && !A.Advance(9, 1.f, Cfg)); A.SetThreat(-1, true); A.Cancel(-1); A.Cancel(8);
  }
  { // dt inválido não avança; engasgo longo vale no máximo 1 s; config zerada nunca é instantânea
    FAssistController A; A.Begin(K::Revive, 0, 1, false, Cfg);
    A.Advance(1, std::numeric_limits<float>::quiet_NaN(), Cfg); A.Advance(1, -4.f, Cfg); CHECK(A.Slots[1].Progress == 0.f);
    CHECK(!A.Advance(1, 100.f, Cfg) && A.Slots[1].Progress == 1.f);
    FAssistConfig Zero; Zero.ReviveSeconds = 0.f; FAssistController Z; Z.Begin(K::Revive, 0, 1, false, Zero); CHECK(Z.Slots[1].Required > 0.f && !Z.Advance(1, 0.f, Zero));
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
