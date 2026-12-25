#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O VIGIA. An empty uniform with a torch where the head should be. It only sees what its beam touches.
#include "Rules/Beast.h"
namespace deubicho {
struct Watchman : Beast {
  static constexpr int Fix=24,Chase=160,Breath=240; // 1.2 s in the beam before the whistle, 8 s after somebody, 12 s of peace
  static constexpr double Range=900,Half=.36,Pace=130,Run=235,Reach=110;
  static constexpr int Where[]={Dock::Named("Segurança"),Dock::Named("Passarela oeste"),Dock::Named("Caixa 07"),Dock::Named("Bebidas"),Dock::Named("Passarela sul")};
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) Begin(EBeastAct::Roam,0); return; }
    if (act==EBeastAct::Roam) {
      if ((mark=Nearest(w,Range,Half))>=0) { Begin(EBeastAct::Warn,Fix); return; }
      if (timer>0) Face(heading+.045); // the beam goes round while it stands
      Drift(w,Where,5,Pace,70);
      return;
    }
    if (!Holds(w,Range,act==EBeastAct::Warn ? Half : .8)) { Settle(60); return; } // out of the light, out of its mind
    Turn(w.crew[mark],.05);
    if (act==EBeastAct::Warn) { if (--timer<=0) { w.call=CellAt(w.crew[mark]); Begin(EBeastAct::Hunt,Chase); } return; }
    if (Gap(body,w.crew[mark])<Reach) { w.hurt=mark; Settle(Breath); return; }
    if (--timer<=0 || !Go(w,CellAt(w.crew[mark]),w.crew[mark],Run)) Settle(Breath);
  }
};
}
