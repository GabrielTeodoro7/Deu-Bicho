#undef NDEBUG
#include "Rules/Dread.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;

int main() {
  // ---- A visita: limits, lamp rule, variety, real only when he is free.
  int visits=0, reals=0, kinds[int(EVisit::Kinds)]{}, aborts=0;
  for (unsigned s=1;s<=2000;++s) {
    FVisit v; EVisit prev=EVisit::None;
    for (int night=1;night<=3;++night) {
      v.StartNight(s*977+night,1);
      int started=0;
      for (int stay=0;stay<4;++stay) { // four times in the cage tonight, 40 s each
        int lastLamp=-999, inCage=0, thisStay=0; bool lampSeen=false;
        for (int t=0;t<800;++t) {
          FVisitNow n; n.caged=true; ++inCage;
          n.fiscalFree=(s+t/200)%3!=0;
          n.friendNear=(s%7==0 && t>500) ? 3 : 20; // now and then help arrives
          n.friendFar=s%2; n.held=s%5==0 && t%3==0;
          const bool wasBusy=v.Busy();
          const auto o=v.Step(n);
          if (!wasBusy && v.Busy()) { // a visit began this tick
            assert(inCage>=FVisit::Earliest);
            assert(n.friendNear>=FVisit::Friend);
            ++thisStay; ++started; ++visits; ++kinds[int(o.kind)];
            if (o.real) { ++reals; assert(n.fiscalFree); assert(Scripts[int(o.kind)].real); } else assert(Scripts[int(o.kind)].lie);
            assert(o.kind!=prev); prev=o.kind;
          }
          if (v.WantsFiscal()) assert(o.real);
          if (o.cue==EVisitCue::Abort) ++aborts;
          if (o.cue==EVisitCue::SackCall) assert(n.friendFar);
          if (IsLamp(o.cue)) { assert(!lampSeen || t-lastLamp>=dread::Second); lastLamp=t; lampSeen=true; }
        }
        assert(thisStay<=2); // one, and at most the one the gasp brought back
        FVisitNow out; v.Step(out);
      }
      assert(started<=FVisit::PerNight);
    }
  }
  std::printf("visitas: %d, reais %.0f%%, interrompidas %d\n",visits,100.*reals/visits,aborts);
  for (int k=1;k<int(EVisit::Kinds);++k) { std::printf("  tipo %d: %d\n",k,kinds[k]); assert(kinds[k]>300); }
  assert(reals>visits*.30 && reals<visits*.60); // half are asked for real; he is busy a third of the time
  { // Pesadelo asks for the Fiscal more often.
    int r1=0,r2=0;
    for (int mode=1;mode<=2;++mode) for (unsigned s=1;s<=3000;++s) { FVisit v; v.StartNight(s,mode); FVisitNow n; n.caged=true; n.fiscalFree=true;
      for (int t=0;t<800;++t) { const bool b=v.Busy(); const auto o=v.Step(n); if (!b && v.Busy()) (mode==1 ? r1 : r2)+=o.real; } }
    std::printf("reais com o Fiscal livre: normal %d, pesadelo %d em 3000\n",r1,r2); assert(r1>1300 && r1<1700 && r2>1800 && r2<2200);
  }
  { // No friend near the cage ever sees it start; a friend walking up ends it.
    FVisit v; v.StartNight(3,1); FVisitNow n; n.caged=true; n.friendNear=2; for (int t=0;t<4000;++t) { v.Step(n); assert(!v.Busy()); }
  }
  { // The same seed, the same visit.
    FVisit a,b; a.StartNight(42,1); b.StartNight(42,1); FVisitNow n; n.caged=n.fiscalFree=true;
    for (int t=0;t<3000;++t) { const auto x=a.Step(n), y=b.Step(n); assert(x.cue==y.cue && x.kind==y.kind); }
  }

  // ---- Eventos raríssimos: one a night at most, about one night in ten, pity works, rules hold.
  int nights=0, picked=0, fired=0, saw15=0, chains=0;
  for (unsigned save=1;save<=3000;++save) {
    FRare r; bool any15=false; int prevChain=-9;
    for (int night=1;night<=40;++night) {
      const ERare e=r.Pick(save*2654435761u,night,1,4,night>=5);
      ++nights; picked+=e!=ERare::None;
      if (e!=ERare::None) assert(night>=RareTable[int(e)].fromNight);
      if (e==ERare::Chain) { assert(prevChain!=night-1); prevChain=night; ++chains; }
      int hits=0;
      for (int t=0;t<200;++t) hits+=r.Fire(t%2 ? ~0u : 0u);
      assert(hits<=1); fired+=hits; if (hits && night<=15) any15=true;
      r.EndNight();
    }
    saw15+=any15;
  }
  std::printf("raros: %.1f%% das noites, %d noites da corrente, %.0f%% dos saves veem um em 15 noites\n",100.*picked/nights,chains,100.*saw15/3000);
  assert(fired==picked); // with every need met, whatever is picked happens
  assert(saw15>3000*.88);
  { // Without pity the base is one night in ten.
    int p=0; for (unsigned s=1;s<=20000;++s) { FRare r; p+=r.Pick(s*7919,8,1,4,true)!=ERare::None; }
    std::printf("base: %.1f%% das noites\n",100.*p/20000); assert(p>20000*.085 && p<20000*.12);
  }
  { // The fifth raccoon needs three people; the ladder needs the Hangman.
    for (unsigned s=1;s<=20000;++s) { FRare r; const ERare e=r.Pick(s,8,1,2,false); assert(e!=ERare::Fifth && e!=ERare::Ladder); }
  }

  // ---- Diretor de paranoia.
  int lies=0, personal=0, near=0;
  for (unsigned s=1;s<=400;++s) {
    FParanoia p; p.StartNight(s,1);
    int last=-9999; int prevOwed=0;
    for (int t=1;t<=24000;++t) { // twenty minutes
      FParanoiaNow n;
      n.hunted=t%6000>5000; n.visit=t%8000>7700; n.dark=t/3000%2; n.nearest=t/1500%4==0 ? 5 : 30; n.alone=n.nearest>8 ? (t%1500)/20. : 0;
      n.moving=true; n.scared=t%4000==0; n.hiding=t%2000>1800; n.hideUses=3; n.torch=.6;
      const auto h=p.Step(n);
      if (h.hint==EHint::Lie || h.hint==EHint::WaitOutside) {
        assert(t>=FParanoia::Opening && !n.hunted && !n.visit);
        assert(t-last>=FParanoia::Gap); last=t;
        assert(p.LiesInWindow()<=FParanoia::MostLies);
        assert(p.mood==EMood::Calm || p.mood==EMood::Uneasy);
        ++lies; personal+=h.personal; if (n.nearest<8) { ++near; assert(h.volume<1); }
        if (h.personal) assert(n.alone>20 && n.nearest>15);
      }
      if (n.hunted) assert(p.mood==EMood::Peak);
      (void)prevOwed;
    }
  }
  std::printf("mentiras: %.1f por noite de 20 min, %d pessoais, %d com amigo perto\n",lies/400.,personal,near);
  assert(lies/400.>8 && lies/400.<60 && personal>0 && near>0);
  { // Shrugging a lie off makes a real approach owed; Leve lies half as much as Normal.
    int owed=0; for (unsigned s=1;s<=200;++s) { FParanoia p; p.StartNight(s,1); FParanoiaNow n; n.dark=true; n.nearest=30; n.alone=60; n.moving=true;
      for (int t=0;t<12000;++t) { const auto h=p.Step(n); if (h.hint==EHint::Lie) { p.Step(n); owed+=p.Owed(); break; } } }
    assert(owed>150);
    int by[3]{}; for (int m=0;m<3;m+=2) for (unsigned s=1;s<=300;++s) { FParanoia p; p.StartNight(s,m); FParanoiaNow n; n.dark=true; n.nearest=30; n.alone=60;
      for (int t=0;t<24000;++t) by[m]+=p.Step(n).hint==EHint::Lie; }
    FParanoia q; int normal=0; for (unsigned s=1;s<=300;++s) { q.StartNight(s,1); FParanoiaNow n; n.dark=true; n.nearest=30; n.alone=60; for (int t=0;t<24000;++t) normal+=q.Step(n).hint==EHint::Lie; }
    std::printf("mentiras sozinho no escuro: leve %d, normal %d, pesadelo %d\n",by[0],normal,by[2]);
    assert(by[0]<normal*.6 && normal<by[2]);
  }
  { // After a chase, quiet.
    FParanoia p; p.StartNight(7,2); FParanoiaNow n; n.dark=true; n.nearest=30; n.alone=60;
    for (int t=0;t<4000;++t) p.Step(n);
    n.hunted=true; p.Step(n); n.hunted=false;
    for (int t=0;t<25*dread::Second;++t) assert(p.Step(n).hint==EHint::None);
  }
  { // The same seed, the same night.
    FParanoia a,b; a.StartNight(11,1); b.StartNight(11,1); FParanoiaNow n; n.dark=true; n.nearest=30; n.alone=40;
    for (int t=0;t<24000;++t) assert(a.Step(n).hint==b.Step(n).hint);
  }
  std::puts("dread ok");
}
