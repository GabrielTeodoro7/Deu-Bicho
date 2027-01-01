#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O REPOSITOR. A shelf that was not there yesterday, with every label facing the wall. It feels whoever walks past, and opens its arms.
#include "Rules/Beast.h"
namespace deubicho {
struct Stocker : Beast {
  static constexpr int Creak=32,Breath=200; // 1.6 s of arms opening
  static constexpr double Near=330,Reach=250,Pace=90;
  static constexpr int Where[]={Dock::Named("Mercearia"),Dock::Named("Bebidas"),Dock::Named("Estoque"),Dock::Named("Planeta Ervilha"),Dock::Named("Triagem")};
  int Towards(BeastWorld& w) const {
    int best=-1;
    for (int i=0;i<w.count;++i) if (w.prey[i] && Dock::Floor(CellAt(w.crew[i]))==Dock::Floor(guard) && (best<0 || Gap(body,w.crew[i])<Gap(body,w.crew[best]))) best=i;
    return best>=0 ? CellAt(w.crew[best]) : goal>=0 ? goal : Spot(w,Where[home]);
  }
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) Begin(EBeastAct::Roam,0); return; }
    if (act==EBeastAct::Roam) {
      const int near=Nearest(w,Near);
      if (near>=0) { mark=near; Begin(EBeastAct::Warn,Creak); return; }
      if (stay>0) --stay; else if (Unseen(w,guard)) { if (!Arrive(w,Where,5,true)) return; stay/=2; }
      // It only shifts when nobody is counting shelves, and always towards somebody: each time they look again, it is a little closer.
      if (w.now%40==0 || goal<0) goal=Towards(w);
      if (goal>=0 && Unseen(w,guard) && Gap(body,Centre(goal))>12 && !Go(w,goal,Centre(goal),Pace)) goal=-1;
      return;
    }
    if (--timer>0) return;
    if (const int near=Nearest(w,Reach); near>=0) w.hurt=near;
    Settle(Breath);
  }
};
}
