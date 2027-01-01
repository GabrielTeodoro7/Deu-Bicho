#include "HappyMart.h"
#include <cassert>
#include <cstdio>
using M=deubicho::HappyMart;
using E=EButcherAct;
static void stand(M& m,int cell,EStealthMove how) { const auto c=M::Centre(cell); m.Place(0,c.x,c.y,how,true); }
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  M m;
  m.Start(1,1);
  assert(!m.Blind().Here()); // the first nights belong to O Fiscal
  int runners=0,statues=0;
  for (unsigned seed=0;seed<64;++seed) for (int runs=0;runs<2;++runs) {
    m.Start(seed,1,{},3);
    assert(m.Blind().act==E::Work);
    stand(m,Dock::At(0,42,6),EStealthMove::Crouch); // two metres from his counter, silent
    m.Tick(20.1);
    assert(m.Blind().Whistles() && m.State().Crew[0].state==ECrewStatus::Healthy);
    // One loud noise beside him: the whistle dies at once, he moves only after a second and a half.
    const auto c=M::Centre(Dock::At(0,41,6));
    m.Clatter(c.x,c.y);
    assert(m.Blind().act==E::Listen);
    const auto was=m.Blind().body;
    m.Tick(1.4);
    assert(m.Blind().body.x==was.x && m.Blind().body.y==was.y);
    int windup=0;
    bool hit=false;
    for (int t=0;t<160 && !hit;++t) {
      if (runs && t%4==0) m.Place(0,8300+((t/4)%2 ? 20 : -20),1200,EStealthMove::Run,true); // pacing on the spot in a panic
      windup=m.Blind().act==E::Strike ? windup+1 : 0;
      const int before=windup;
      m.Tick(.05);
      hit=m.State().Crew[0].state==ECrewStatus::Wounded;
      if (hit && m.Act()==EFiscalAct::Recover) { hit=false; break; } // O Fiscal got there first
      if (hit) assert(before>=11);
    }
    (runs ? runners : statues)+=hit;
    if (!runs && !hit && m.Alert()==EFiscalState::Patrol) {
      for (int t=0;t<400 && m.Blind().act!=E::Work;++t) m.Tick(.05);
      assert(m.Blind().Whistles()); // silence always sends him back
    }
  }
  std::printf("butcher: hits %d/64 who keep running, %d/64 who freeze\n",runners,statues);
  assert(runners>=40 && statues==0);
}
