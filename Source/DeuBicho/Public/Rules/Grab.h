#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// How each of them catches you. The rules decide who hit whom and from where; the engine plays it: the sign that it is coming,
// the sound, and the camera pushed up against the face. None of it changes a number: running off still escapes. Show with UTF8_TO_TCHAR.
#include <cstdint>
namespace deubicho {
static_assert(sizeof("ç")==3, "Grab.h needs UTF-8 literals: compile with /utf-8");
enum class ECatch : uint8_t {
  None,
  Face, Back, Locker, Shelf,                                 // O Fiscal, by where you were
  Watchman, Till, Cart, Janitor, Stocker, Brood,             // the six of Shifts.h, in Roster order
  Butcher, Promoter, Dangler, Mannequin,                     // the old four
  Count
};
struct FCatchInfo {
  const char *what;  // what happens to you
  const char *tell;  // what you feel coming before it
  const char *sound;
  double close;      // cm from your eyes to its face when the camera stops
  double hold;       // seconds the camera stays there before it lets go
};
inline constexpr FCatchInfo CatchTable[]={
  {"","","",0,0},
  {"ele para, vira a cabeça devagar, e a cara vem colada na sua","as luzes do corredor tremem e o pescoço dele estala","estalo de pescoço e um grito abafado",8,1.4},
  {"uma mão gelada fecha no seu ombro por trás e te gira","os passos atrás de você param de repente","respiração na nuca e tecido rasgando",12,1.2},
  {"a porta do armário abre de fora e ele te puxa pelo pé","a luz da fresta some: tem alguém na frente","dobradiça rangendo e um puxão seco",10,1.6},
  {"o braço dele atravessa a prateleira, entre os produtos","as latas da prateleira começam a tremer","latas caindo e um grunhido do outro lado",14,1.2},
  {"a lanterna da cabeça gruda na sua cara e apita sem parar","o facho para em você e começa a piscar","apito agudo que não para",6,1.3},
  {"o braço leitor estica e bipa no seu peito","os bipes ficam cada vez mais rápidos","bipe longo de produto não cadastrado",9,1.2},
  {"a grade do carrinho abre como uma boca e fecha em você","a roda treme parada, bem do seu lado","rangido de metal e dentes de grade",11,1.5},
  {"ele te puxa pelo pé no chão molhado, de cara no balde","o pano molhado para de esfregar","balde virando e um arrasto",10,1.4},
  {"a gôndola se abre em braços e te abraça","os rótulos virados para trás se mexem","madeira estalando e prateleiras batendo",12,1.6},
  {"dezenas de bichinhos pulam no seu rosto","a casca trinca perto do seu pé","guinchos e casca quebrando",5,1.1},
  {"o cutelo bate na gôndola do lado, e a mão te acha pelo som","o corte na tábua para: ele está ouvindo","cutelo no metal e um bufo",9,1.3},
  {"ela enfia a amostra na sua boca e grita na sua cara","o sorriso dela fica largo demais","grito de oferta pelo alto-falante",7,1.2},
  {"ele desce de cabeça para baixo, cara a cara, e te levanta","uma gota cai do teto no seu ombro","forro rasgando e ossos estalando",6,1.5},
  {"você pisca e o manequim está colado no seu rosto","as juntas dele estalam quando você não olha","plástico estalando bem perto",4,1.4},
};
static_assert(sizeof(CatchTable)/sizeof(CatchTable[0])==int(ECatch::Count));
inline constexpr ECatch OfRoster(int kind) { return kind>=0 && kind<6 ? ECatch(int(ECatch::Watchman)+kind) : ECatch::None; }
// The Fiscal's: from the locker he opened, through a shelf, from behind a raccoon walking off, or face to face.
inline constexpr ECatch FiscalCatch(bool locker,bool shelf,bool away) {
  return locker ? ECatch::Locker : shelf ? ECatch::Shelf : away ? ECatch::Back : ECatch::Face;
}
// The last catch of the night, for the engine to play while its hold lasts.
struct FCatchNow { ECatch how=ECatch::None; int victim=-1, tick=-1; };
}
