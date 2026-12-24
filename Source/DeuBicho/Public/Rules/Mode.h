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
  double pick;   // seconds to work the cage lock from the inside, alone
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
   .8,900,240,14,0,3,6,0,30,3,6},
  {"MÉDIO","Hora extra","Ninguém pediu para ele ficar. Ele ficou.",
   "Acendeu a luz? Em dois minutos ele vem apagar","Cada captura devolve um item para a prateleira","Luz na cara cega, e depois ele cobre os olhos",
   1,900,150,16,80,3,7,1,15,2,8},
  {"DIFÍCIL","Balanço de estoque","Hoje ele conta tudo. Duas vezes.",
   "Pegou um item, ele vai conferir a prateleira","Um monstro a mais no turno","Dois usos e ele conhece o esconderijo",
   1.04,900,120,24,80,2,10,1,8,2,10},
  {"BLACK FRIDAY","Tudo pela metade","Tudo pela metade. Até você.",
   "Metade da noite, da cota e da sua resistência","Todos os monstros, desde a primeira noite","O gerador não aguenta: religou, cai de novo",
   1,450,100,24,40,3,7,0,8,2,8},
};
}
