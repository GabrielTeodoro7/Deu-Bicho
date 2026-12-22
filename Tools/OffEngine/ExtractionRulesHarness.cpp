// Extração unificada: resultados, cronômetro sem tick perdido, mudança de equipe, energia, pontuação.
#include "ExtractionRules.h"
#include "HeistRules.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using O = EExtractionOutcome;
static FExtractionInput In(int32 Ext, int32 Out, int32 Inc, int32 Dead, int32 Pct, bool Obj = true, bool Pow = true, bool Con = false) {
  FExtractionInput I; I.Extractable = Ext; I.AbleOutside = Out; I.Incapacitated = Inc; I.Dead = Dead; I.LootPercent = Pct; I.bObjectivesDone = Obj; I.bExitPowered = Pow; I.bContested = Con; return I;
}
int main() {
  using namespace ExtractionRules;
  CHECK(Evaluate(In(3, 0, 0, 0, 100)).Outcome == O::Perfect);
  CHECK(Evaluate(In(3, 0, 0, 0, 130)).Outcome == O::Perfect);                       // saque extra não piora
  { FExtractionInput C = In(3, 0, 0, 0, 100); C.CarriedOut = 1; CHECK(Evaluate(C).Outcome == O::Partial); } // caído levado nos braços: salvo, porém não perfeita
  CHECK(Evaluate(In(3, 0, 0, 0, 99)).Outcome == O::Partial && Evaluate(In(3, 0, 0, 0, 50)).Outcome == O::Partial);
  CHECK(Evaluate(In(2, 0, 0, 1, 100)).Outcome == O::Partial);                       // baixa sem recuperação: parcial
  CHECK(Evaluate(In(3, 0, 1, 0, 100)).Outcome == O::Emergency);                     // caído/capturado ficou para trás
  CHECK(Evaluate(In(3, 1, 0, 0, 100)).Outcome == O::Emergency);                     // apto fora da zona também fica para trás
  CHECK(Evaluate(In(3, 0, 0, 0, 100, false)).Outcome == O::MissionIncomplete);      // objetivo obrigatório pendente
  CHECK(Evaluate(In(3, 0, 1, 0, 100, false)).Outcome == O::MissionIncomplete);      // emergência NÃO contradiz objetivo obrigatório
  CHECK(Evaluate(In(3, 0, 0, 0, 49)).Outcome == O::MissionIncomplete);              // saque insuficiente
  CHECK(!Evaluate(In(0, 3, 0, 0, 100)).bCanHold && Evaluate(In(0, 3, 0, 0, 100)).Outcome == O::None); // ninguém na zona
  CHECK(!Evaluate(In(3, 0, 0, 0, 100, true, true, true)).bCanHold);                 // ameaça na zona
  CHECK(Evaluate(In(3, 0, 0, 0, 100)).RequiredSeconds == 5.f && Evaluate(In(3, 0, 0, 0, 100, true, false)).RequiredSeconds == 8.f); // sem energia: manual
  CHECK(Evaluate(In(3, 0, 1, 0, 100)).RequiredSeconds >= Evaluate(In(3, 0, 0, 0, 100)).RequiredSeconds); // abandonar nunca é mais rápido
  { FExtractionConfig Bad; Bad.StandardHoldSeconds = std::numeric_limits<float>::quiet_NaN(); CHECK(Evaluate(In(1, 0, 0, 0, 100), Bad).RequiredSeconds == 5.f); Bad.StandardHoldSeconds = 0.f; CHECK(Evaluate(In(1, 0, 0, 0, 100), Bad).RequiredSeconds > 0.f); }

  { // cronômetro: 5 s a 0,5 s por passo => 10º passo; não é instantâneo
    FExtractionHold H; const FExtractionEval E = Evaluate(In(2, 0, 0, 0, 100)); int N = 0; bool Done = false;
    while (!Done && N < 100) { ++N; Done = H.Tick(0.5f, E); }
    CHECK(Done && N == 10 && H.Outcome == O::Perfect);
  }
  { // BUG DO 1º TICK: troca de equipe reinicia, mas o passo da troca conta (protótipo ExtractionGate perdia esse passo)
    FExtractionHold H; const FExtractionEval Em = Evaluate(In(2, 0, 1, 0, 100)), Pf = Evaluate(In(3, 0, 0, 0, 100));
    H.Tick(1.f, Em); H.Tick(1.f, Em); CHECK(H.Elapsed == 2.f && H.Outcome == O::Emergency);
    H.Tick(1.f, Pf); CHECK(H.Outcome == O::Perfect && H.Elapsed == 1.f);            // reiniciou E contou o passo
    FExtractionHold G; G.Tick(1.f, Em); int N = 0; bool Done = false;
    while (!Done && N < 20) { ++N; Done = G.Tick(1.f, Pf); }
    CHECK(Done && N == 5);                                                            // 5 s = 5 passos após a troca (o gate antigo levava 6)
  }
  { // captura durante a extração (no último instante): resultado muda, o progresso NÃO vale e recomeça
    FExtractionHold H; const FExtractionEval Pf = Evaluate(In(3, 0, 0, 0, 100)), Em = Evaluate(In(2, 0, 1, 0, 100));
    for (int i = 0; i < 9; ++i) CHECK(!H.Tick(0.5f, Pf));
    CHECK(!H.Tick(0.5f, Em) && H.Outcome == O::Emergency && H.Progress() < 0.2f);     // 10º passo já com o capturado
  }
  { // energia cai no meio: exigência sobe de 5 para 8 s e recomeça
    FExtractionHold H; const FExtractionEval On = Evaluate(In(2, 0, 0, 0, 100)), Off = Evaluate(In(2, 0, 0, 0, 100, true, false));
    H.Tick(1.f, On); H.Tick(0.5f, Off); CHECK(H.Required == 8.f && H.Elapsed == 0.5f);
  }
  { // ameaça, zona vazia ou entrada inválida zeram; dt inválido não avança
    FExtractionHold H; const FExtractionEval Pf = Evaluate(In(2, 0, 0, 0, 100)); H.Tick(1.f, Pf);
    H.Tick(1.f, Evaluate(In(2, 0, 0, 0, 100, true, true, true))); CHECK(H.Elapsed == 0.f && H.Outcome == O::None && H.Progress() == 0.f);
    H.Tick(std::numeric_limits<float>::quiet_NaN(), Pf); H.Tick(-3.f, Pf); CHECK(H.Elapsed == 0.f);
    CHECK(!H.Tick(100.f, FExtractionEval()));                                          // eval sem bCanHold
    FExtractionEval Bad; Bad.bCanHold = true; Bad.RequiredSeconds = 0.f; Bad.Outcome = O::Perfect; CHECK(!H.Tick(10.f, Bad)); // exigido 0 nunca vence
    CHECK(!H.Tick(100.f, Pf) && H.Elapsed == GameTime::MaxStepSeconds);                // engasgo longo vale no máximo 1 s: não pula a extração
    bool Done = false; for (int i = 0; i < 10 && !Done; ++i) Done = H.Tick(1.f, Pf);
    CHECK(Done && H.Elapsed == 5.f && H.Tick(1.f, Pf) && H.Elapsed == 5.f);          // não passa do exigido
  }
  { // pontuação: monotônica no resultado, no saque e nos abandonados; nunca negativa; sem overflow
    const O Order[] = {O::Perfect, O::Partial, O::Emergency, O::MissionIncomplete, O::Defeat};
    bool Mono = true, Pos = true;
    for (int64 L : {0, 1, 7, 13, 100, 100000}) for (int32 A = 0; A <= 4; ++A) {
      for (int k = 0; k < 4; ++k) Mono = Mono && ExtractionScore::Points(Order[k], L, A) >= ExtractionScore::Points(Order[k + 1], L, A);
      for (O X : Order) { Pos = Pos && ExtractionScore::Points(X, L, A) >= 0; Mono = Mono && ExtractionScore::Points(X, L, A + 1) <= ExtractionScore::Points(X, L, A) && ExtractionScore::Points(X, L + 1, A) >= ExtractionScore::Points(X, L, A); }
    }
    CHECK(Mono && Pos);
    CHECK(ExtractionScore::Points(O::Perfect, 7, 0) == 700 && ExtractionScore::Points(O::Emergency, 7, 1) == 130);
    CHECK(ExtractionScore::Points(O::Emergency, 7, 1) < ExtractionScore::Points(O::Partial, 7, 0));  // deixar alguém não compensa
    CHECK(ExtractionScore::Points(O::Perfect, 0x7fffffff, 0) == 214748364700LL && ExtractionScore::Points(O::Perfect, -5, -2) == 0);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
