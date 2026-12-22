// Sobrevivência: cada evento aplicado a cada estado, comparado com uma tabela-oráculo escrita à parte.
#include "CrewSurvival.h"
#include "HeistRules.h"
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using S = ECrewState;
// Ordem das colunas: Healthy Injured Downed Carried Captured Recovering Dead Recovered Extracted
//   letras: H I D C K R X V E; '-' = evento rejeitado (estado não muda)
static const S Order[9] = {S::Healthy, S::Injured, S::Downed, S::Carried, S::Captured, S::Recovering, S::Dead, S::Recovered, S::Extracted};
static S Letter(char c) { const char* L = "HIDCKRXVE"; for (int i = 0; i < 9; ++i) if (L[i] == c) return Order[i]; return S::Healthy; }
struct Row { const char* Name; const char* Exp; };
static const Row Oracle[] = {
  {"SmallDamage",   "HIDC-R-V-"}, {"LethalDamage",  "DDXX-X-D-"}, {"TickLong",      "HIXXXRXIE"},
  {"BeginRevive",   "--R------"}, {"InterruptRev",  "-----D---"}, {"CompleteRev",   "-----V---"},
  {"BeginCarry",    "--C------"}, {"EndCarry",      "---D-----"}, {"Capture",       "KKKK-K-K-"},
  {"Rescue",        "----V----"}, {"EscapeOk",      "----V----"}, {"Die",           "XXXXXX-X-"},
  {"Recover",       "------V--"}, {"Extract",       "EE-E---E-"}, {"Stabilize",     "--DC-R---"},
  {"Heal",          "HH-----V-"},
};
static FCrewSurvival Make(S Target) {
  FCrewSurvival C; C.Init(FSurvivalConfig());
  switch (Target) {
    case S::Healthy: break;
    case S::Injured: C.Damage(40.f); break;
    case S::Downed: C.Damage(1000.f); break;
    case S::Carried: C.Damage(1000.f); C.BeginCarry(); break;
    case S::Captured: C.Capture(); break;
    case S::Recovering: C.Damage(1000.f); C.BeginRevive(); break;
    case S::Dead: C.Die(); break;
    case S::Recovered: C.Damage(1000.f); C.BeginRevive(); C.CompleteRevive(false); break;
    case S::Extracted: C.Extract(); break;
  }
  return C;
}
static void Run(FCrewSurvival& C, int Seconds) { for (int i = 0; i < Seconds; ++i) { C.Tick(1.f); } }
static bool Apply(int Ev, FCrewSurvival& C) {
  switch (Ev) {
    case 0: return C.Damage(5.f);
    case 1: return C.Damage(1000.f);
    case 2: Run(C, 200); return true;
    case 3: return C.BeginRevive();
    case 4: return C.InterruptRevive();
    case 5: return C.CompleteRevive(false);
    case 6: return C.BeginCarry();
    case 7: return C.EndCarry();
    case 8: return C.Capture();
    case 9: return C.Rescue();
    case 10: return C.TryEscape(true);
    case 11: return C.Die();
    case 12: return C.Recover();
    case 13: return C.Extract();
    case 14: return C.Stabilize();
    case 15: return C.Heal(50.f);
  }
  return false;
}
int main() {
  for (int s = 0; s < 9; ++s) CHECK(Make(Order[s]).State == Order[s] && Make(Order[s]).Valid()); // pontos de partida
  int Cells = 0;
  for (int ev = 0; ev < 16; ++ev) for (int s = 0; s < 9; ++s) {
    FCrewSurvival C = Make(Order[s]); const char E = Oracle[ev].Exp[s];
    const bool Ok = Apply(ev, C);
    const S Want = E == '-' ? Order[s] : Letter(E);
    if (ev != 2) CHECK(Ok == (E != '-')); // TickLong só observa o estado final
    if (C.State != Want || !C.Valid()) { std::printf("  oráculo: %s a partir do estado %d => %d (esperado %d) valid=%d\n", Oracle[ev].Name, s, (int)C.State, (int)Want, (int)C.Valid()); ++Fails; }
    ++Cells;
  }
  CHECK(Cells == 144);
  { // caído continua vulnerável e perde tempo de vida com dano; não morre de um tapa leve
    FCrewSurvival C = Make(S::Downed); const float Before = C.BleedRemaining; CHECK(C.Damage(10.f) && C.BleedRemaining == Before - 5.f && C.State == S::Downed);
    CHECK(C.IsBleeding()); CHECK(C.Stabilize() && !C.IsBleeding()); Run(C, 500); CHECK(C.State == S::Downed); // estabilizado não sangra
  }
  { // sangramento durante o transporte: carregado continua morrendo; estabilizar o salva
    FCrewSurvival C = Make(S::Carried); Run(C, 59); CHECK(C.State == S::Carried && C.IsBleeding()); C.Tick(1.f); CHECK(C.State == S::Dead);
    FCrewSurvival D = Make(S::Carried); Run(D, 30); D.Stabilize(); Run(D, 300); CHECK(D.State == S::Carried && D.Valid());
  }
  { // reanimação pausa o sangramento; interrompida retoma de onde parou
    FCrewSurvival C = Make(S::Downed); Run(C, 20); const float Left = C.BleedRemaining; C.BeginRevive();
    Run(C, 100); CHECK(C.BleedRemaining == Left && C.State == S::Recovering); C.InterruptRevive(); CHECK(C.BleedRemaining == Left && C.IsBleeding());
  }
  { // recuperado: vulnerável (dano dobrado), cair de novo sangra mais rápido, depois vira Ferido
    FCrewSurvival C = Make(S::Recovered); CHECK(C.Hp == 30.f && C.VulnerableRemaining == 10.f); C.Damage(10.f); CHECK(C.Hp == 10.f && C.State == S::Recovered);
    C.Damage(10.f); CHECK(C.State == S::Downed && C.BleedRemaining == 30.f); // 60 s * 0,5
    FCrewSurvival M = Make(S::Downed); M.BeginRevive(); M.CompleteRevive(true); CHECK(M.Hp == 60.f);              // kit médico recupera mais
    Run(M, 10); CHECK(M.State == S::Injured && M.Hp == 60.f && M.Valid());
    FCrewSurvival H = Make(S::Recovered); CHECK(H.Heal(60.f) && H.Hp == 90.f && H.State == S::Recovered); Run(H, 10); CHECK(H.State == S::Healthy);
  }
  { // captura: derruba tudo é da sessão; aqui: tempo limitado, fuga limitada, resgate, perda por demora
    FCrewSurvival C = Make(S::Captured); Run(C, 119); CHECK(C.State == S::Captured); C.Tick(1.f); CHECK(C.State == S::Dead);
    FCrewSurvival E = Make(S::Captured); CHECK(E.TryEscape(false) && E.State == S::Captured && !E.TryEscape(true) && E.State == S::Captured); // 1 tentativa só
    FSurvivalConfig Cfg; Cfg.EscapeAttempts = 2; FCrewSurvival F; F.Init(Cfg); F.Capture(); CHECK(F.TryEscape(false) && F.TryEscape(true) && F.State == S::Recovered);
    FSurvivalConfig Zero; Zero.EscapeAttempts = -3; FCrewSurvival Z; Z.Init(Zero); Z.Capture(); CHECK(!Z.TryEscape(true));
  }
  { // morte: retorno limitado a Recuperado com pouca vida; Dead não recebe nada
    FCrewSurvival C = Make(S::Dead); CHECK(!C.Damage(5.f) && !C.Heal(5.f) && !C.Stabilize() && C.Recover() && C.Hp == 20.f && C.State == S::Recovered && C.Valid());
  }
  { // entradas inválidas
    const float NaN = std::numeric_limits<float>::quiet_NaN(), Inf = std::numeric_limits<float>::infinity();
    FCrewSurvival C = Make(S::Healthy); CHECK(!C.Damage(NaN) && !C.Damage(Inf) && !C.Damage(-5.f) && !C.Damage(0.f) && C.Hp == 100.f);
    C.Tick(NaN); C.Tick(-1.f); C.Tick(Inf); CHECK(C.State == S::Healthy && !C.Heal(NaN) && !C.Heal(-1.f) && C.Valid());
    FSurvivalConfig Bad; Bad.BleedoutSeconds = 0.f; Bad.RecoveredVulnerableSeconds = -1.f; Bad.RecoveredHp = 0.f; FCrewSurvival B; B.Init(Bad);
    B.Damage(1000.f); CHECK(B.State == S::Downed && B.Valid()); B.BeginRevive(); B.CompleteRevive(false); CHECK(B.State == S::Recovered && B.Valid()); // config ruim não cria estado impossível
  }
  { // passeio aleatório: nenhuma sequência produz estado inválido
    uint32 Seed = 12345; bool AllValid = true;
    for (int Run = 0; Run < 3000 && AllValid; ++Run) {
      FCrewSurvival C; C.Init(FSurvivalConfig());
      for (int Step = 0; Step < 60; ++Step) {
        Seed = Seed * 1664525u + 1013904223u; const int Ev = (Seed >> 16) % 16; Apply(Ev, C);
        if (!C.Valid()) { AllValid = false; std::printf("  inválido após evento %d\n", Ev); break; }
        if (C.State == S::Extracted) break;
      }
    }
    CHECK(AllValid);
  }
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
