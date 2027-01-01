#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Who works tonight and when each one clocks in. Show the texts with UTF8_TO_TCHAR.
#include "Rules/Watchman.h"
#include "Rules/Till.h"
#include "Rules/Cart.h"
#include "Rules/Janitor.h"
#include "Rules/Stocker.h"
#include "Rules/Brood.h"
namespace deubicho {
static_assert(sizeof("ç")==3, "Shifts.h needs UTF-8 literals: compile with /utf-8");
struct BeastInfo {
  int hour;   // when it clocks in, 24 is midnight. 0: it lives here and is about from the first minute
  int night;  // the first night it may come
  const char *name,*form,*power,*counter,*sound,*entry; // entry: what the loudspeaker prints when it clocks in
};
inline constexpr BeastInfo Roster[Beasts]={
  {25,1,"O VIGIA","uniforme vazio com uma lanterna no lugar da cabeça","1,2 s no facho e ele apita: chama o Fiscal e vem atrás","sair do facho ou se esconder","chaves e botas arrastadas","01:00  VIGIA bateu o ponto. A cabeça veio acesa."},
  {26,1,"A CAIXA","mulher de avental com um braço de leitor muito comprido","quem ela bipa fica marcado e atrai todos por 20 s","quebrar a linha de visão; água limpa a marca","bipes lentos que aceleram","02:00  CAIXA 07 reaberta. Próximo cliente, por favor."},
  {0,1,"O CARRINHO","um carrinho de compras igual aos outros","morde quem encosta e arrasta por 5 s","afastar-se quando a roda treme; um amigo puxa","roda tremendo parada",""},
  {27,1,"O FAXINEIRO","corcunda de macacão que só olha para o chão","segue pegadas e comida caída; deixa o chão escorregadio","andar agachado não deixa rastro; subir uma escada","balde rangendo e pano molhado","03:00  LIMPEZA no corredor em que vocês estão."},
  {28,1,"O REPOSITOR","gigante lento disfarçado de gôndola, rótulos virados para trás","abre os braços e acerta quem está a 2,5 m","sair de perto em 1,6 s; reparar nos rótulos","madeira estalando","04:00  REPOSIÇÃO: chegou uma prateleira que ninguém pediu."},
  {0,1,"A NINHADA","ovos do depósito e muitos bichinhos","barulho choca os ovos; roubam comida e gritam","não fazer barulho perto; lanterna espanta","casca trincando",""},
};
inline constexpr int GuestHour=29; // five o'clock: whichever of the old four is not in yet, see HappyMart
inline constexpr const char* GuestEntry="05:00  Hora extra liberada para mais um colaborador.";
inline constexpr const char* GuestLine[4]={ // what the loudspeaker prints when one of the old four clocks in, with Tuning::lineup
  "AÇOUGUE reaberto. O cutelo já está afiado.",
  "DEGUSTAÇÃO grátis no corredor central. Não recuse.",
  "MANUTENÇÃO no forro. Ninguém olhe para cima.",
  "VITRINE nova montada. Os manequins chegaram.",
};
inline constexpr const char* ClockOut="Fim de turno. Um colaborador foi embora."; // with Tuning::lineup, see LineupInfo::shift
inline constexpr int Pursuers=2,Company=3; // at most, after the same raccoon; near the same raccoon
inline constexpr int Relief=240;           // 12 s in which nobody new goes for whoever has just been through something
}
