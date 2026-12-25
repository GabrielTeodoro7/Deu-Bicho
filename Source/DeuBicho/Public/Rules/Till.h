#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// A CAIXA. A very long arm with a scanner in the hand. Whoever it beeps is on everybody's list for twenty seconds, or until washed.
#include "Rules/Beast.h"
namespace deubicho {
struct Till : Beast {
  static constexpr int Beep=22,Breath=300,Listed=400; // 1.1 s of red dot, 15 s until the next customer, 20 s on the list
  static constexpr double Range=1100,Half=.9,Pace=95;
  static constexpr int Where[]={Dock::Named("Caixa 07"),Dock::Named("Devoluções"),Dock::Named("Cafeteria"),Dock::Named("Fliperama")};
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) Begin(EBeastAct::Roam,0); return; }
    if (act==EBeastAct::Roam) {
      if ((mark=Nearest(w,Range,Half))>=0) { Begin(EBeastAct::Warn,Beep); return; }
      Drift(w,Where,4,Pace,80);
      return;
    }
    if (!Holds(w,Range+200)) { Settle(80); return; }
    Turn(w.crew[mark],.12);
    if (--timer<=0) { w.scan=mark; w.call=CellAt(w.crew[mark]); Settle(Breath); }
  }
};
}
