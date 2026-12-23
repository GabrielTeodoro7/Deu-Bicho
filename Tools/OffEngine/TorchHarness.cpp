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
  // On his face, once he is awake. A quarter of the light is four times slower, and he only squints at first.
  Run(h,8);
  h.Lamp(0,true);
  h.Glare(0,.25);
  Run(h,1); assert(!h.Annoyed() && h.Exposure()>.2);
  Run(h,.6); assert(h.Annoyed() && h.Act()!=EFiscalAct::Dazzled);
  h.Glare(-1,0);
  Run(h,1); assert(!h.Annoyed());
  Run(h,1); assert(h.Exposure()==0);
  h.Lamp(0,false); h.Glare(0,1); Run(h,2); assert(h.Exposure()==0); // a torch that is off is not light
  h.Lamp(0,true,true);
  h.Glare(0,1);
  Run(h,.6);
  assert(h.Act()!=EFiscalAct::Dazzled && h.Annoyed());
  Run(h,.4);
  assert(h.Act()==EFiscalAct::Dazzled && h.Resist()>0);
  const Point was=h.Body();
  Run(h,1.2);
  assert(h.Act()==EFiscalAct::Dazzled && Walker::Gap(was,h.Body())==0);
  Run(h,.4);
  assert(h.Act()!=EFiscalAct::Dazzled && h.Alert()!=EFiscalState::Patrol); // he comes to where it shone from
  // With his arm up the light only annoys. It never stops working for good, and never keeps him still.
  Run(h,4);
  assert(h.Resist()>0 && h.Annoyed() && h.Exposure()==0);
  int stings=0,blind=0;
  EFiscalAct last=h.Act();
  for (int i=0;i<20*120;++i) { h.Glare(0,1); h.Tick(.0500001); stings+=h.Act()==EFiscalAct::Dazzled && last!=h.Act(); blind+=h.Act()==EFiscalAct::Dazzled; last=h.Act(); }
  assert(stings>=5 && stings<=14 && blind<20*120/6);
  std::printf("torch OK\n");
}
