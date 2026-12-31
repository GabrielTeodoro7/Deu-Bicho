#pragma once
// What a person does about whoever is after them, the same for the simulated players of RehearsalHarness.cpp and Crews.h.
// Human limits: .8 s to react to a chase and .25 s to a raised arm, no sight through shelves, one bad turn in four.
#include "HappyMart.h"
struct Chased {
  using M=deubicho::HappyMart;
  int refuge=-1,since=0,known=-1,windup=0;
  unsigned luck=0;
  bool frozen=false,tired=false,chase=false;
  void Roll() { luck=luck*1664525u+1013904223u; }
  // Every tick before moving. after: where some creature that has picked him stands, -1 for none. flees: false for whoever ignores it all.
  void Look(M& m,int t,bool flees,int after=-1) {
    const auto& me=m.State().Crew[0];
    const Dock::FFloor f=m.Map();
    const bool sees=f.Clear(m.Guard(),me.cell);
    chase=m.Alert()==EFiscalState::Chase || after>=0;
    // Out of the way of whoever comes to look, not only of whoever already runs.
    const bool danger=flees && (chase || (sees && m.Alert()==EFiscalState::Investigate && Dock::Manhattan(m.Guard(),me.cell)<=8));
    since=danger ? since+1 : 0;
    if (sees || t%60==0 || known<0) known=m.Guard();
    if (after>=0) known=after;
    if (m.Act()!=EFiscalAct::Strike) windup=0;
    else if (++windup==1) { Roll(); frozen=(luck>>16)%4==0; }
    if (const double breath=me.stamina.energy(); breath<15) tired=true; else if (breath>40) tired=false; // keeps enough for one dodge
    if (flees) m.Lamp(0,Dock::Manhattan(known,me.cell)>14); // in the dark a torch gives you away
    if (!danger) refuge=-1;
    else if (since>16 && t%12==0) {
      Roll();
      const bool panic=(luck>>16)%4==0;
      Dock::FFloor big=f; // under the counters and between the cartons he does not fit
      big.bTables=big.bPiles=true;
      const auto &his=(big.Open(known) ? big : f).Route(known),&mine=f.Route(me.cell);
      int best=-999;
      for (int c=0;c<Dock::Count;++c) if (his.Valid(c) && mine.Valid(c) && mine.Distance[c]<=28 && (panic || mine.Distance[c]<his.Distance[c])) {
        // Out of sight is what ends a chase. Being far away in the same hall is not.
        const int score=3*std::min(his.Distance[c]+0,16)-2*mine.Distance[c]+(f.Clear(known,c)?0:20)+(c==refuge?3:0)+(panic?int((luck>>20)+unsigned(c)*37)%23:0);
        if (score>best) { best=score; refuge=c; }
      }
    }
  }
  // In the cage with nobody coming: the tricks, once his steps have faded.
  void Escape(M& m) {
    if (!m.CanPick(0) || Dock::Manhattan(m.Guard(),m.Cage())<=8) return;
    Roll();
    if (const int push=m.Tricks().Next(0,luck>>8); push>=0) m.Do(0,M::Command::Trick,push);
  }
  EStealthMove Pace(const M& m) const {
    const double gap=deubicho::Walker::Gap(m.Stands(0),m.Body());
    if (refuge>=0 && !chase) return EStealthMove::Crouch;
    if (refuge>=0 && !m.Winded(0) && (windup ? windup>=5 && !frozen && gap<300 : !tired)) return EStealthMove::Run;
    return refuge<0 && known==m.Guard() && gap<900 && !chase ? EStealthMove::Crouch : EStealthMove::Walk;
  }
};
