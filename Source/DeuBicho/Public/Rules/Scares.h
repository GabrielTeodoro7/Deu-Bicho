#pragma once
#include <algorithm>
#include <cstdint>

// The small frights. None of them hurts. Which one, when, and never the same twice in a row.
// One of these runs on each player's own machine: two friends side by side do not see the same thing, and argue about it.
namespace deubicho {
enum class EScare : uint8_t {
  None, Peek, Crossing, TorchDies, Shelf, Locker, ChainPass, Steps, Sniff, Name, Register, Silence, CanDrop, Friend, Glass, Tv, Speaker, Psst, Neck,
  CartBack, BentWheel, Tug, ThirdPaw, Mirror, Scale, Belt, Gloves, Padlock, Plush, Waiting, Behind, Face,
  Borrowed, Cut, Double, FalseEscape, LiveChain, Dread, Called, Flock, Count
};
// Where he has to be, or what he has to be doing, for it to work. Bits.
namespace ECue { enum : unsigned { Shelf=1, Moving=2, LowTorch=4, Fruit=8, Till=16, Screen=32, Caged=64, Freed=128, Shaken=256, Voices=512 }; }
enum class EHabit : uint8_t { None, Runner, Hider, Loner };
// nearest: metres he must be away for the lie to work. habit: who gets it more often. joke: it ends harmless and silly.
struct FScareInfo { const char* name; int weight; bool dark, alone, seen; double nearest; unsigned needs=0; EHabit habit=EHabit::None; bool joke=false; bool rare=false; }; // rare: only in one night out of Blessed, so that nobody is believed
inline constexpr FScareInfo ScareTable[]={
  {"",0,false,false,false,0},
  {"espia no fim do corredor",5,false,false,true,14},
  {"atravessa correndo",4,false,false,true,16,0,EHabit::Runner},
  {"a lanterna falha e ele está ali",4,false,false,true,12},
  {"olhos entre os produtos",4,false,false,true,9},
  {"o armário bate sozinho",3,false,false,false,0,0,EHabit::Hider},
  {"a corrente passa atrás",4,false,false,false,12},
  {"passos no teto",3,false,false,false,0},
  {"alguém fareja sua nuca",4,true,true,false,8,0,EHabit::Loner},
  {"chamam o seu nome",3,false,true,false,0,0,EHabit::Loner},
  {"o caixa registra sozinho",3,false,false,false,0,0,EHabit::None,true},
  {"tudo fica mudo",2,false,false,false,8},
  {"uma lata cai no corredor do lado",4,false,false,false,0},
  {"a voz de um amigo que não está ali",4,false,true,false,0,0,EHabit::Loner},
  {"uma cara no vidro da geladeira",3,false,false,true,10},
  {"a TV da vitrine liga sozinha no chiado",3,false,false,false,0},
  {"o alto-falante avisa que tem um guaxinim na loja",2,false,false,false,0,0,EHabit::None,true},
  {"alguém faz psiu de dentro de um armário",5,false,true,false,6,0,EHabit::Hider},
  {"um estalo de pescoço bem atrás de você",5,true,true,false,8,0,EHabit::Loner},
  {"o carrinho volta rolando e encosta nas suas costas",3,true,false,false,0,0,EHabit::None,true},
  {"a roda torta anda no corredor do lado e para com você",3,false,false,false,8,ECue::Moving,EHabit::Runner},
  {"uma pata puxa o produto do outro lado da prateleira",3,false,false,false,0,ECue::Shelf},
  {"três patas na frente dos olhos",3,false,false,false,0,ECue::LowTorch},
  {"na tela da câmera, ele está atrás de você",3,false,false,true,8,ECue::Screen},
  {"a balança do hortifrúti marca 180 kg",12,false,false,false,0,ECue::Fruit,EHabit::None,true},
  {"a esteira do caixa traz um boné",4,false,false,false,0,ECue::Till,EHabit::None,true},
  {"duas patas na prateleira fecham os dedos",2,false,false,false,0,ECue::Shelf|ECue::Moving},
  {"o cadeado da jaula fechado de novo",12,false,false,false,8,ECue::Freed},
  {"um guaxinim de pelúcia dentro da jaula",3,false,false,false,6,ECue::Caged,EHabit::None,true},
  {"ele estava esperando do lado de fora",11,false,false,true,14,ECue::Freed},
  {"passos atrás que param com você",5,false,true,false,6,ECue::Moving,EHabit::Runner},
  {"a lanterna pisca e a cara dele está colada na sua",3,false,false,true,12},
  {"a voz de quem está jogando, de onde ele não está",7,false,true,false,10,ECue::Voices,EHabit::Loner},
  {"um pedido de socorro cortado no meio",5,false,true,false,10,0,EHabit::Loner},
  {"um guaxinim de costas que não é amigo",4,false,false,true,12},
  {"os passos dele vão embora, e ele ficou",9,false,false,true,12,ECue::Shaken},
  {"a corrente atravessa o corredor sozinha",4,false,false,true,10},
  {"a corrente passa nas grades e o rosto dele aparece",9,false,false,true,8,ECue::Caged},
  {"o alto-falante sabe o seu nome e onde você está",30,false,false,false,0,0,EHabit::None,false,true},
  {"todos os olhos abrem de uma vez",50,false,false,true,10,0,EHabit::None,false,true},
};
static_assert(sizeof(ScareTable)/sizeof(ScareTable[0])==int(EScare::Count));

struct FScareNow {
  bool calm=false;      // free, on his feet, nobody hunting, nothing else on stage
  bool dark=false;      // the mains are off
  bool alone=false;     // no friend within eight metres
  bool friends=false;   // somebody else is playing: a voice needs an owner
  double fiscal=99;     // metres
  double hour=0;        // of the shift, 0..1
  unsigned at=0;        // ECue bits
  bool running=false, hiding=false, hunted=false; // told on every frame, calm or not
};

struct FScares {
  static constexpr int Memory=5;
  static constexpr double Rest=20, Spacing=12, Learning=45; // s after a chase; s between the last one and the one waiting outside the cage; s in which a habit is made or lost
  std::uint32_t seed=1;
  static constexpr int Blessed=35; // one night in so many has one of the rare ones in it
  double wait=0;
  int count=0;
  bool rare=false;
  void Start(std::uint32_t s,int mode) { *this={}; seed=s ? s : 1; pace=mode==0 ? 1.7 : mode==1 ? 1 : mode==2 ? .8 : .6; wait=(18+Roll(14))*pace; rare=Roll(Blessed)==0; }
  // Call every frame. The clock only runs while he is calm, so a chase buys silence afterwards.
  EScare Step(const FScareNow& n,double dt) {
    since+=dt;
    if (!n.hunted) { // running from him says nothing about who runs all night
      const double f=std::min(1.,dt/Learning);
      const bool does[]={false,n.running,n.hiding,n.alone};
      for (int h=1;h<4;++h) much[h]+=(does[h]-much[h])*f;
    }
    const bool out=(n.at&~was&ECue::Freed)!=0;
    was=n.at;
    if (!n.calm) { wait=std::max(wait,n.hunted ? Rest : 9.); return EScare::None; } // never on top of something real
    if (out && since>=Spacing && Roll(2)) wait=std::min(wait,1.); // the door of the cage does not wait for the clock
    if ((wait-=dt)>0) return EScare::None;
    int total=0, weight[int(EScare::Count)]{};
    for (int i=1;i<int(EScare::Count);++i) total+=weight[i]=Fits(i,n) ? ScareTable[i].weight*(4+int(8*std::min(1.,2*much[int(ScareTable[i].habit)]))) : 0;
    if (!total) { wait=4; return EScare::None; }
    int pick=Roll(total), i=1;
    while ((pick-=weight[i])>=0) ++i;
    last[count++%Memory]=i;
    since=0;
    joked=ScareTable[i].joke;
    if (ScareTable[i].rare) rare=false; // once
    // Longer after the big ones, closer together as dawn comes, and one time in six a second one follows while he still laughs at the first.
    const int breath=quick ? 14 : 0; // after two in a row he is left alone for longer: that is when he hears everything
    quick=!quick && Roll(6)==0; // a second, never a third
    wait=quick ? 5+Roll(5) : (ScareTable[i].seen ? 50 : 34)*pace*(1.15-.4*std::clamp(n.hour,0.,1.))+Roll(22)+breath;
    return static_cast<EScare>(i);
  }
private:
  bool Fits(int i,const FScareNow& n) const {
    const auto& s=ScareTable[i];
    if ((s.dark && !n.dark) || (s.alone && !n.alone) || n.fiscal<s.nearest) return false;
    if (s.rare && !rare) return false;
    if (i==int(EScare::Friend) && !n.friends) return false;
    if ((s.needs&~n.at) || bool(n.at&ECue::Caged)!=bool(s.needs&ECue::Caged) || (s.joke && joked)) return false; // two jokes running and nobody is afraid any more
    for (int k=0;k<std::min(count,Memory);++k) if (last[k]==i) return false;
    return true;
  }
  int Roll(int n) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%std::uint32_t(n)); }
  int last[Memory]{};
  double much[4]{}, since=0; // by EHabit, 0 to 1, and half the time is already a habit: three times the weight; seconds since the last one
  unsigned was=0;
  bool joked=false, quick=false;
  double pace=1;
};
}
