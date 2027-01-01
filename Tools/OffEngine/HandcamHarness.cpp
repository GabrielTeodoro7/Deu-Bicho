#undef NDEBUG
// The hand camera: closer pays more, a new monster pays more than staring, friends scared and falling pay, being caught
// while filming is funny, takes end at 20 s, and the reel shows the best second of the take, not all of it.
#include "Rules/Handcam.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  Handcam h; h.Start();
  h.Begin(0,100);
  for (int t=100;t<200;++t) h.Frame(0,t,0,3);         // 5 s with the Fiscal at 3 m: 200 for the new one + 100x3 = 25 points
  h.Saw(0,1,EMoment::Susto,90,160);                    // friend scared: 45, and the moment the reel shows
  h.Saw(0,2,EMoment::Tombo,40,180);                    // friend fell: 20
  h.Saw(0,0,EMoment::Susto,90,190);                    // his own fright: nothing
  h.End(0,200);
  assert(h.Best(0).Score()==90 && h.Best(0).peak==160 && Handcam::Tier(90)==ETier::Ouro && !h.On(0));
  h.Begin(0,1000); for (int t=1000;t<1100;++t) h.Frame(0,t,0,10); h.End(0,1100); // far away: not better
  assert(h.Best(0).from==100);
  { // staring at one monster stops paying; a second one pays at once
    Handcam k; k.Start(); k.Begin(0,0); for (int t=0;t<399;++t) k.Frame(0,t,0,1); k.End(0,399);
    assert(k.Best(0).monster==Handcam::NewBeast+Handcam::PerBeast && k.Best(0).Score()==25);
    k.Begin(1,0); for (int t=0;t<100;++t) k.Frame(1,t,0,1); for (int t=100;t<200;++t) k.Frame(1,t,3,1); k.End(1,200);
    assert(k.Best(1).Score()==50);                     // two monsters in 10 s pay double one for 20 s
  }
  { // caught while filming: funny, and the take ends there
    Handcam k; k.Start(); k.Begin(2,0); for (int t=0;t<50;++t) k.Frame(2,t,0,2);
    k.Saw(2,2,EMoment::Pego,80,50); assert(!k.On(2) && k.Best(2).funny==40 && k.Best(2).peak==50);
  }
  // a take stops by itself at 20 s; filming nothing is worth nothing
  h.Begin(1,0); for (int t=0;t<600;++t) h.Frame(1,t,-1,0); assert(!h.On(1) && h.Best(1).Score()==0);
  // monster points only count inside 12 m, and every distance band is worth less than the one closer
  int before=1<<30;
  for (double d:{2.,5.,9.,13.}) {
    Handcam k; k.Start(); k.Begin(0,0); for (int t=0;t<20;++t) k.Frame(0,t,0,d); k.End(0,20);
    std::printf("%4.0f m: %d\n",d,k.Best(0).monster); assert(k.Best(0).monster<before); before=k.Best(0).monster;
  }
  assert(before==0);
  assert(Handcam::Tier(29)==ETier::None && Handcam::Tier(30)==ETier::Bronze && Handcam::Tier(60)==ETier::Prata && Handcam::Tier(90)==ETier::Ouro);
  h.Saw(3,1,EMoment::Susto,99,0); h.Frame(9,0,0,1); h.Frame(0,0,99,1); h.Begin(-1,0); h.End(5,0); // not filming / bad seats / bad monster: ignored
  { // the camera keeps getting better across the campaign: zoom reaches 16 m, the flash works once a night
    Handcam k; k.Start(); assert(!k.Flash(0));
    k.Begin(0,0); for (int t=0;t<20;++t) k.Frame(0,t,0,14); k.End(0,20); assert(k.Best(0).monster==0); // 14 m: too far without zoom
    CamGear g; g.Earn(ETier::Bronze); assert(g.Has(EGear::Zoom) && !g.Has(EGear::Night));
    k.Start(g); k.Begin(0,0); for (int t=0;t<20;++t) k.Frame(0,t,0,14); k.End(0,20); assert(k.Best(0).monster>0);
    g.Earn(ETier::Ouro); assert(g.bits==7); k.Start(g);
    assert(k.Flash(1) && !k.Flash(1) && k.Flash(2) && !k.Flash(9)); k.Start(g); assert(k.Flash(1)); // next night: again
    assert(CamGear{-1}.Sane().bits==7 && CamGear{8}.Sane().bits==0);   // the disk is not trusted
    g.Earn(ETier::Bronze); assert(g.bits==7);                          // never taken back
  }
  { // caught filming, the camera falls; a friend who goes back for it keeps the take
    Handcam k; k.Start(); k.Begin(2,0); for (int t=0;t<100;++t) k.Frame(2,t,0,2); k.Saw(2,1,EMoment::Susto,100,90); k.Saw(2,2,EMoment::Pego,80,100);
    const int take=k.Best(2).Score(); assert(take>=Handcam_Bronze);
    k.Drop(2,345); assert(k.Dropped()==345 && k.Best(2).Score()==0);
    assert(!k.Pick(1,344) && k.Pick(1,345) && k.Best(1).Score()==take && k.Best(1).who==1 && k.Dropped()<0 && !k.Pick(3,345));
  }
  Recap r; r.Start(); const CamGear won=h.Report(r);
  assert(won.Has(EGear::Flash));                                       // seat 0 got gold tonight
  FClip c[Recap::Reels]; assert(r.Reel(4,c)==1 && c[0].kind==EMoment::Filmagem && c[0].who==0 && c[0].tick==160 && c[0].score==90);
  EAward a[4]; r.Awards(4,a); assert(a[0]==EAward::Cinegrafista);
  std::puts("HandcamHarness: closer and newer pay more, friends pay, caught filming is funny, the reel shows the best second");
}
