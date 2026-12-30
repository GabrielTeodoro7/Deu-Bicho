#undef NDEBUG
// Passos atrasados and mancando: his steps keep your time only when alone and unseen within 15 m, one late step after
// you stop costs you a stride; a near miss slows you 20 s, twice 40 s, a friend beside you halves it.
#include "Rules/Echo.h"
#include "Rules/Limp.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  Echo e; double g=0; int steps=0;
  for (int t=0;t<100;++t) steps+=e.Step(t,t%8==0,true,true,false,10,g);
  assert(steps==13 && g==0);                                           // in step with every one of his
  int late=-1;
  for (int t=100;t<140;++t) if (e.Step(t,false,false,true,false,10,g)) { assert(late<0 && g>0); late=t; }
  assert(late==100+Echo::Late);                                         // exactly one step after he stops
  Echo f; for (int t=0;t<100;++t) { assert(f.Step(t,true,true,false,false,10,g)==0); assert(f.Step(t,true,true,true,true,10,g)==0); assert(f.Step(t,true,true,true,false,20,g)==0); } // with a friend, seen, or far: nothing
  Echo h; assert(h.Step(0,false,false,true,false,10,g)==0 && h.Step(6,false,false,true,false,10,g)==0); // standing still from the start: never
  Limp l; assert(l.Speed()==1 && l.CanSprint());
  l.Escaped(); assert(l.Speed()==Limp::Slow && l.Noise()==Limp::Loud && !l.CanSprint());
  for (int t=0;t<Limp::Long;++t) l.Step(9);
  assert(l.left==0 && l.CanSprint());
  l.Escaped(); l.Escaped(); l.Escaped(); assert(l.left==Limp::Most);
  int t=0; while (l.left) { l.Step(1); ++t; } assert(t==Limp::Most/2);  // a friend beside him: half the time
  std::puts("EchoHarness: his steps in time with yours, one late step costs a stride; limping after a near miss");
}
