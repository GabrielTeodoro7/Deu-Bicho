#undef NDEBUG
// Carrinho de fuga: two on the handle beat running, one does not, riders slow it, straight is silent, sharp and fast tips.
#include "Rules/Getaway.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  assert(Getaway::Speed(0,1)==0 && Getaway::Speed(1,0)<1 && Getaway::Speed(2,0)>1);
  assert(Getaway::Speed(2,1)>1 && Getaway::Speed(2,2)<Getaway::Speed(2,1) && Getaway::Speed(1,2)>=.5 && Getaway::Speed(9,9)==Getaway::Speed(2,2));
  assert(Getaway::Turn(1.4,10).noise==0 && Getaway::Turn(0,200).noise==0);          // straight, or standing: silent
  assert(Getaway::Rolling(0)==0 && Getaway::Rolling(.9)>0 && Getaway::Rolling(1.4)>Getaway::Rolling(.9)); // never silent while moving
  const auto soft=Getaway::Turn(1.4,45),hard=Getaway::Turn(1.4,90),slow=Getaway::Turn(.9,90);
  assert(soft.noise>0 && !soft.tipped && hard.noise>soft.noise && hard.tipped && !slow.tipped && Getaway::Turn(1,90).tipped && slow.noise<hard.noise);
  for (double s=0;s<=1.5;s+=.1) for (double d=-300;d<=300;d+=7) { const auto t=Getaway::Turn(s,d); assert(t.noise>=0 && t.noise<=100); }
  std::printf("2 pushers %.2f, 2 pushers + 1 rider %.2f, hard turn noise %d\n",Getaway::Speed(2,0),Getaway::Speed(2,1),hard.noise);
  std::puts("GetawayHarness: two beat running, riders slow it, sharp and fast tips");
}
