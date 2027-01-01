#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O FAXINEIRO. He looks at the floor and nothing else: footprints and food on it. What he mops is slippery.
#include "Rules/Beast.h"
namespace deubicho {
struct Janitor : Beast {
  static constexpr int Raise=22,Breath=260,Fresh=500; // 1.1 s with the mop in the air, footprints last 25 s
  static constexpr double Pace=170,Track=240,Reach=150;
  static constexpr int Nose=10; // cells. He comes in at least 8 away from anybody, and with 7 he rarely found the first footprint
  static constexpr int Where[]={Dock::Named("Corredor de serviço"),Dock::Named("Padaria"),Dock::Named("Planeta Ervilha"),Dock::Named("Esteiras"),Dock::Named("Drenagem")};
  int last=0; // the newest footprint he has read
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) Begin(EBeastAct::Roam,0); return; }
    if (w.now%30==0) w.puddle=guard;
    if (act==EBeastAct::Warn) {
      if (--timer>0) return;
      if (Holds(w,Reach+40)) w.shake=mark; // he turns them upside down: the food goes, they do not
      Settle(Breath);
      return;
    }
    if (const int near=Nearest(w,Reach); near>=0) { mark=near; Turn(w.crew[near],9); Begin(EBeastAct::Warn,Raise); return; }
    // The oldest step he has not read yet, close by, on this floor. That is a trail.
    int next=-1;
    for (int k=0;k<w.printed;++k) {
      const Print& p=w.prints[k];
      if (p.cell<0 || p.tick<=last || w.now-p.tick>Fresh || Dock::Manhattan(p.cell,guard)>Nose || (next>=0 && p.tick>=w.prints[next].tick)) continue;
      next=k;
    }
    if (next>=0) {
      act=EBeastAct::Hunt; timer=0;
      const int c=w.prints[next].cell;
      if (guard==c || !Go(w,c,Centre(c),Track)) last=w.prints[next].tick;
      return;
    }
    if (act==EBeastAct::Hunt) Begin(EBeastAct::Roam,0);
    Drift(w,Where,5,Pace,40);
  }
};
}
