// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The narrow beam: four seconds of heat, eight to twelve of rest, a blinded Fiscal, and the price of showing it.
#include "HeistRules.h"
#include "HappyMart.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using H=HappyMart;
static void Run(H& h,double s) { for (int i=0;i<int(s*20+.5);++i) h.Tick(.0500001); }
int main() {
  H h;
  h.Start(7,1);
  h.Lamp(0,true,true);
  assert(h.Narrow(0) && h.Charge(0)==1);
  Run(h,3.8);
  assert(h.Narrow(0) && h.Charge(0)>0 && h.Charge(0)<.1);
  Run(h,.5);
  assert(!h.Narrow(0) && h.Charge(0)==0); // burnt out while the button is still down
  h.Lamp(0,true,false);
  Run(h,2);
  h.Lamp(0,true,true);
  assert(!h.Narrow(0)); // no flicking it back on
  h.Lamp(0,true,false);
  Run(h,14);
  assert(h.Charge(0)==1);
  h.Lamp(0,false,true);
  assert(!h.Narrow(0));
  h.Lamp(-1,true,true); h.Lamp(9,true,true); h.Glare(9); h.Glare(-1); // nobody
  // On his face, once he is awake.
  Run(h,8);
  h.Lamp(0,true,true);
  h.Glare(0);
  Run(h,.3);
  assert(h.Act()!=EFiscalAct::Dazzled);
  Run(h,.2);
  assert(h.Act()==EFiscalAct::Dazzled);
  const Point was=h.Body();
  Run(h,1.3);
  assert(h.Act()==EFiscalAct::Dazzled && Walker::Gap(was,h.Body())==0);
  Run(h,.3);
  assert(h.Act()!=EFiscalAct::Dazzled && h.Alert()!=EFiscalState::Patrol); // he comes to where it shone from
  // Not twice in a row, whatever the battery says, and three times a night at most.
  int stings=0;
  EFiscalAct last=h.Act();
  for (int i=0;i<20*13;++i) { h.Lamp(0,true,h.Charge(0)>.5); h.Tick(.0500001); stings+=h.Act()==EFiscalAct::Dazzled && last!=h.Act(); last=h.Act(); }
  assert(stings==0);
  for (int i=0;i<20*120;++i) { h.Lamp(0,true,h.Charge(0)>.5); h.Tick(.0500001); stings+=h.Act()==EFiscalAct::Dazzled && last!=h.Act(); last=h.Act(); }
  assert(stings<=2);
  std::printf("torch OK\n");
}
