#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// A NINHADA. Eggs in the stockroom. Noise hatches them: dozens of little ones that steal food and scream. Light sends them back.
#include "Rules/Beast.h"
namespace deubicho {
struct Brood : Beast {
  static constexpr int Crack=40,Swarm=240,Breath=500,Dazzle=8; // 2 s of cracking, 12 s of running, .4 s of light
  static constexpr double Ears=750,Run=255,Reach=90,Range=1500;
  static constexpr int Where[]={Dock::Named("Estoque"),Dock::Named("Triagem"),Dock::Named("Docas"),Dock::Named("Bombas"),Dock::Named("Brinquedos")};
  int glare=0,bite=0;
  void Tick(BeastWorld& w) {
    if (act==EBeastAct::Rest) { if (--timer<=0) { stay=0; Begin(EBeastAct::Roam,0); } return; }
    glare=w.lit ? glare+1 : 0;
    if (bite>0) --bite;
    if (act==EBeastAct::Roam) { // eggs: they do not move, they listen
      if (stay>0) --stay; else if (Unseen(w,guard) && Arrive(w,Where,5)) return;
      for (int i=0;i<w.count;++i) if (w.prey[i] && w.loud[i] && Gap(body,w.crew[i])<Ears) { mark=i; Begin(EBeastAct::Warn,Crack); return; }
      return;
    }
    if (glare>=Dazzle) { glare=0; Settle(Breath); return; }
    if (act==EBeastAct::Warn) { if (--timer<=0) Begin(EBeastAct::Hunt,Swarm); return; }
    if (--timer<=0 || mark>=w.count || !w.prey[mark] || Gap(body,w.crew[mark])>Range) { Settle(Breath); return; }
    if (Gap(body,w.crew[mark])<Reach) {
      if (bite) return;
      bite=40;
      w.call=CellAt(w.crew[mark]);
      if (w.food[mark]>0) w.steal=mark; else Settle(Breath);
      return;
    }
    if (!Go(w,CellAt(w.crew[mark]),w.crew[mark],Run)) Settle(Breath);
  }
};
}
