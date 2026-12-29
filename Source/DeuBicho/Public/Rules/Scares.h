#pragma once
#include <algorithm>
#include <cstdint>

// The small frights. None of them hurts. Which one, when, and never the same twice in a row.
// One of these runs on each player's own machine: two friends side by side do not see the same thing, and argue about it.
namespace deubicho {
enum class EScare : uint8_t {
  None, Peek, Crossing, TorchDies, Shelf, Locker, ChainPass, Steps, Sniff, Name, Register, Silence, CanDrop, Friend, Glass, Tv, Speaker, Psst, Neck, Count
};
struct FScareInfo { const char* name; int weight; bool dark, alone, seen; double nearest; }; // nearest: metres he must be away for the lie to work
inline constexpr FScareInfo ScareTable[]={
  {"",0,false,false,false,0},
  {"espia no fim do corredor",3,false,false,true,14},
  {"atravessa correndo",2,false,false,true,16},
  {"a lanterna falha e ele está ali",2,true,false,true,12},
  {"olhos entre os produtos",3,true,false,true,9},
  {"o armário bate sozinho",3,false,false,false,0},
  {"a corrente passa atrás",4,false,false,false,12},
  {"passos no teto",3,false,false,false,0},
  {"alguém fareja sua nuca",2,true,true,false,8},
  {"chamam o seu nome",2,false,true,false,0},
  {"o caixa registra sozinho",3,false,false,false,0},
  {"tudo fica mudo",2,false,false,false,8},
  {"uma lata cai no corredor do lado",4,false,false,false,0},
  {"a voz de um amigo que não está ali",2,false,true,false,0},
  {"uma cara no vidro da geladeira",2,true,false,true,10},
  {"a TV da vitrine liga sozinha no chiado",3,false,false,false,0},
  {"o alto-falante avisa que tem um guaxinim na loja",2,false,false,false,0},
  {"alguém faz psiu de dentro de um armário",2,false,true,false,6},
  {"um estalo de pescoço bem atrás de você",2,true,true,false,8},
};
static_assert(sizeof(ScareTable)/sizeof(ScareTable[0])==int(EScare::Count));

struct FScareNow {
  bool calm=false;      // free, on his feet, nobody hunting, nothing else on stage
  bool dark=false;      // the mains are off
  bool alone=false;     // no friend within eight metres
  bool friends=false;   // somebody else is playing: a voice needs an owner
  double fiscal=99;     // metres
  double hour=0;        // of the shift, 0..1
};

struct FScares {
  static constexpr int Memory=5;
  std::uint32_t seed=1;
  double wait=0;
  int count=0;
  void Start(std::uint32_t s,int mode) { *this={}; seed=s ? s : 1; pace=mode==0 ? 1.7 : mode==1 ? 1 : mode==2 ? .8 : .6; wait=(30+Roll(25))*pace; }
  // Call every frame. The clock only runs while he is calm, so a chase buys silence afterwards.
  EScare Step(const FScareNow& n,double dt) {
    if (!n.calm) { wait=std::max(wait,9.); return EScare::None; } // never on top of something real
    if ((wait-=dt)>0) return EScare::None;
    int total=0, weight[int(EScare::Count)]{};
    for (int i=1;i<int(EScare::Count);++i) total+=weight[i]=Fits(i,n) ? ScareTable[i].weight : 0;
    if (!total) { wait=4; return EScare::None; }
    int pick=Roll(total), i=1;
    while ((pick-=weight[i])>=0) ++i;
    last[count++%Memory]=i;
    // Longer after the big ones, closer together as dawn comes, and one time in six a second one follows while he still laughs at the first.
    wait=Roll(6)==0 ? 5+Roll(5) : (ScareTable[i].seen ? 55 : 38)*pace*(1.15-.4*std::clamp(n.hour,0.,1.))+Roll(22);
    return static_cast<EScare>(i);
  }
private:
  bool Fits(int i,const FScareNow& n) const {
    const auto& s=ScareTable[i];
    if ((s.dark && !n.dark) || (s.alone && !n.alone) || n.fiscal<s.nearest) return false;
    if (i==int(EScare::Friend) && !n.friends) return false;
    for (int k=0;k<std::min(count,Memory);++k) if (last[k]==i) return false;
    return true;
  }
  int Roll(int n) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%std::uint32_t(n)); }
  int last[Memory]{};
  double pace=1;
};
}
