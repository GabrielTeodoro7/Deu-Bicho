#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// How hard the night is. Each mode changes the numbers and has one rule nobody else has, see HappyMart. Show with UTF8_TO_TCHAR.
namespace deubicho {
static_assert(sizeof("ç")==3, "Mode.h needs UTF-8 literals: compile with /utf-8");
enum class EMode : int { Intern, Overtime, Audit, BlackFriday };
inline constexpr int Modes=4;
struct ModeInfo {
  const char *name,*title,*line,*rule1,*rule2,*rule3; // 14, 24, 60 and 48 characters at most
  double pace;   // of the Fiscal, 1 is the usual
  double length; // of the shift, in seconds
  double power;  // seconds of light before he comes to put it out; on Black Friday, before it dies
  double pick;   // pushes to get one screw out of the cage hinge, about .6 s each when done quietly
  int battery;   // ticks of narrow beam, 0 never runs hot
  int known;     // uses until he puts a hiding place on his round
  double resist; // seconds he covers his eyes after being blinded
  int fine;      // delivered items he takes back for each one he locks up
  double nose;   // seconds without a trace of anybody until something tells him where to look, on the first night
  int tosses,glow; // things to throw; cells away at which an open torch shows
};
inline constexpr ModeInfo ModeTable[Modes]={
  {"FÁCIL","Turno do estagiário","O Fiscal é novo na firma. E assobia de nervoso.",
   "Ele cantarola: dá para ouvir de onde vem","Anda mais devagar e enxerga menos","A lanterna nunca esquenta",
   .8,1080,200,14,0,3,6,0,140,3,6},
  {"MÉDIO","Hora extra","Ninguém pediu para ele ficar. Ele ficou.",
   "Acendeu a luz? Em dois minutos ele vem apagar","Cada captura devolve um item para a prateleira","Luz na cara cega, e depois ele cobre os olhos",
   1,1080,120,16,80,3,7,1,90,2,8},
  {"DIFÍCIL","Balanço de estoque","Hoje ele conta tudo. Duas vezes.",
   "Pegou um item, ele vai conferir a prateleira","Anda mais rápido e te acha mais cedo","Dois usos e ele conhece o esconderijo",
   1.04,1080,90,24,80,2,10,1,75,2,10},
  {"BLACK FRIDAY","Tudo pela metade","Tudo pela metade. Até você.",
   "Noite curta, meia cota e meia resistência","Todos os monstros, desde a primeira noite","O gerador não aguenta: religou, cai de novo",
   1,720,100,18,40,3,7,0,120,2,8},
};
// With Tuning::lineup (the game): every monster comes every night, and the mode decides how they come.
struct LineupInfo {
  double early;    // hours before its Shifts.h hour each of the six clocks in
  double guest[4]; // when O Açougueiro, A Promotora, O Pendurado and O Manequim clock in; 0: in the store from the start
  int pursuers;    // at most after the same raccoon at once
  double shift;    // hours each one that clocks in stays before it clocks out again, 0 till dawn. O Carrinho and A Ninhada live here
  const char* how; // the fourth line of the mode's card, 48 characters at most
};
inline constexpr LineupInfo Lineup[Modes]={
  {0,{24.5,25.5,26.5,27.5},1,1,"Um monstro novo a cada meia hora, um por vez"}, // one new face every half hour, each on its own
  {0,{25,26,27,28},1,2.5,"Os monstros chegam em dupla, na hora cheia"},          // two at every hour
  {.5,{24,24.5,25,25.5},1,0,"Todos chegam meia hora antes do horário"},          // all ten about by 01:30
  {0,{0,0,0,0},2,0,"Todos já estão na loja quando a porta tranca"},
};
}
