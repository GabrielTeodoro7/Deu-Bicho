#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O CARRINHO. A trolley like any other, except that one wheel shivers when nobody is pushing it.
#include "Rules/Beast.h"
namespace deubicho {
struct Cart : Beast {
  static constexpr int Shiver=26,Drag=100,Breath=300; // 1.3 s of warning, 5 s with somebody in its teeth
  static constexpr double Near=230,Bite=140,Run=190;
  static constexpr int Where[]={Dock::Named("Caixa 07"),Dock::Named("Mercearia"),Dock::Named("Hortifrúti"),Dock::Named("Bebidas"),Dock::Named("Docas")};
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) { stay=0; Begin(EBeastAct::Roam,0); } return; }
    if (act==EBeastAct::Roam) { // it never moves while somebody could see it
      if (stay>0) --stay; else if (Unseen(w,guard) && Arrive(w,Where,5)) return;
      if ((mark=Nearest(w,Near))>=0) Begin(EBeastAct::Warn,Shiver);
      return;
    }
    if (act==EBeastAct::Warn) {
      if (--timer>0) return;
      if (!Holds(w,Bite)) { Settle(40); return; }
      w.hurt=mark;
      goal=Spot(w,Where[home]);
      Begin(EBeastAct::Hold,Drag);
      return;
    }
    if (w.pulled || --timer<=0 || goal<0 || Gap(body,Centre(goal))<20 || Dock::Floor(goal)!=Dock::Floor(guard) || !Go(w,goal,Centre(goal),Run)) Settle(Breath);
  }
};
}
