#undef NDEBUG
// The hand camera: closer pays more, friends scared and friends falling pay, his own fright does not, takes end at 20 s,
// and the best take reaches the reel and the Cinegrafista award.
#include "Rules/Handcam.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  Handcam h; h.Start();
  h.Begin(0,100);
  for (int t=100;t<200;++t) h.Frame(0,t,true,3);   // 5 s with the Fiscal at 3 m: 100 ticks x3 = 15 points
  h.Saw(0,1,EMoment::Susto,90);                      // friend scared: 45
  h.Saw(0,0,EMoment::Susto,90);                      // himself: nothing
  h.Saw(0,2,EMoment::Tombo,40);                      // friend fell: 20
  h.End(0,200);
  assert(h.Best(0).Score()==80 && Handcam::Tier(80)==ETier::Prata && !h.On(0));
  h.Begin(0,1000); for (int t=1000;t<1100;++t) h.Frame(0,t,true,10); h.End(0,1100); // 5 s far away: 5 points, not better
  assert(h.Best(0).from==100);
  // a take stops by itself at 20 s; filming nothing for 20 s is worth nothing
  h.Begin(1,0); for (int t=0;t<600;++t) h.Frame(1,t,false,0); assert(!h.On(1) && h.Best(1).Score()==0);
  // monster points only count inside 12 m, and every distance band is worth less than the one closer
  int before=1<<30;
  for (double d:{2.,5.,9.,13.}) {
    Handcam k; k.Start(); k.Begin(0,0); for (int t=0;t<20;++t) k.Frame(0,t,true,d); k.End(0,20);
    std::printf("%4.0f m: %d\n",d,k.Best(0).monster); assert(k.Best(0).monster<before); before=k.Best(0).monster;
  }
  assert(before==0);
  assert(Handcam::Tier(29)==ETier::None && Handcam::Tier(30)==ETier::Bronze && Handcam::Tier(90)==ETier::Ouro);
  h.Saw(3,1,EMoment::Susto,99); h.Frame(9,0,true,1); h.Begin(-1,0); h.End(5,0); // not filming / bad seats: ignored
  Recap r; r.Start(); h.Report(r);
  FClip c[Recap::Reels]; assert(r.Reel(4,c)==1 && c[0].kind==EMoment::Filmagem && c[0].who==0 && c[0].tick==150 && c[0].score==80);
  EAward a[4]; r.Awards(4,a); assert(a[0]==EAward::Cinegrafista);
  std::puts("HandcamHarness: closer pays more, friends pay, best take goes to the reel and the award");
}
