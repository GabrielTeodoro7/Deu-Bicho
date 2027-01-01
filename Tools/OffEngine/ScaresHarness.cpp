#undef NDEBUG
#include "Rules/Scares.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <vector>
using namespace deubicho;
int main() {
  const double dt=.05;
  int seen[int(EScare::Count)]{}, minute=0;
  for (int mode=0;mode<4;++mode) {
    double total=0;
    for (unsigned s=1;s<=700;++s) { // 400 when there were 18 of them: the same number of chances for each
      FScares f; f.Start(s*7919,mode);
      std::vector<int> got, when; double gap=1e9, since=0; bool laughed=false;
      for (int t=0;t<12000;++t) { // ten minutes
        FScareNow n; n.dark=t/2400%2==0; n.alone=t/900%3==0; n.friends=s%2; n.fiscal=4+(t/300%5)*4; n.hour=t/12000.;
        n.calm=t%4000>600;
        // one walk through the store: aisles, fruit, tills, and once in a while the cage and the way out of it
        const unsigned way[]={ECue::Shelf|ECue::Moving,ECue::Shelf|ECue::Moving,ECue::Moving,ECue::LowTorch|ECue::Moving,ECue::Fruit|ECue::Moving,ECue::Till|ECue::Screen};
        const int c=t%4000; // the cage comes round every 200 s
        n.at=c>=3000 && c<3700 ? ECue::Caged : c>=3700 && c<3900 ? unsigned(ECue::Freed|ECue::Moving) : way[((t/200*2654435761u+s*97u)>>16)%6];
        if (c>600 && c<1400) n.at|=ECue::Shaken; // he has just got away from him
        if (s%3) n.at|=ECue::Voices;
        const auto e=f.Step(n,dt); since+=dt;
        if (e==EScare::None) continue;
        assert(n.calm);
        const auto& i=ScareTable[int(e)];
        assert((!i.dark || n.dark) && (!i.alone || n.alone) && n.fiscal>=i.nearest && (e!=EScare::Friend || n.friends) && !(i.needs&~n.at));
        assert(bool(n.at&ECue::Caged)==bool(i.needs&ECue::Caged)); // behind bars only what belongs there
        assert(!(i.joke && laughed)); laughed=i.joke;
        for (size_t k=got.size()>5 ? got.size()-5 : 0;k<got.size();++k) assert(got[k]!=int(e)); // none of the last five
        if (!got.empty()) gap=std::min(gap,since);
        since=0; when.push_back(t);
        minute=std::max(minute,int(std::count_if(when.begin(),when.end(),[&](int w) { return t-w<1200; })));
        got.push_back(int(e)); ++seen[int(e)];
      }
      assert(gap>=4.9); total+=got.size();
    }
    std::printf("modo %d: %.1f sustos por turno\n",mode,total/700);
    assert(total/700>4 && total/700<20);
  }
  std::printf("no pior minuto: %d sustos\n",minute); assert(minute<=5); // it was 7 with the first eighteen, on this same walk: a second one may follow the first, a third may not
  for (int i=1;i<int(EScare::Count);++i) { std::printf("%5d  %s\n",seen[i],ScareTable[i].name); assert(ScareTable[i].rare ? seen[i]>20 && seen[i]<200 : seen[i]>200); } // the rare ones: most nights, none
  FScares a,b; a.Start(5,1); b.Start(5,1); FScareNow n; n.calm=n.dark=n.alone=true;
  for (int t=0;t<20000;++t) assert(a.Step(n,dt)==b.Step(n,dt)); // same seed, same night
  FScares c; c.Start(9,3); FScareNow hunted; for (int t=0;t<20000;++t) assert(c.Step(hunted,dt)==EScare::None);
  // After a chase, twenty quiet seconds.
  for (unsigned s=1;s<=300;++s) { FScares f; f.Start(s,3); FScareNow q; q.calm=true; for (int t=0;t<2000;++t) f.Step(q,dt); q.calm=false; q.hunted=true; f.Step(q,dt); q.calm=true; q.hunted=false; for (int t=0;t<int(FScares::Rest/dt)-2;++t) assert(f.Step(q,dt)==EScare::None); }
  // Who he is decides what he gets: the runner more steps, the hider more lockers, the loner more voices.
  const auto share=[&](EHabit who,EHabit of) {
    int mine=0,all=0;
    for (unsigned s=1;s<=400;++s) { FScares f; f.Start(s*31,1); for (int t=0;t<12000;++t) {
      FScareNow q; q.calm=t%1600<1200; q.dark=q.friends=true; q.at=ECue::Moving; q.alone=who==EHabit::Loner || t%400<100; q.running=who==EHabit::Runner; q.hiding=who==EHabit::Hider && !q.calm;
      if (const auto e=f.Step(q,dt); e!=EScare::None) { ++all; mine+=ScareTable[int(e)].habit==of; } } }
    return double(mine)/all;
  };
  for (const auto h:{EHabit::Runner,EHabit::Hider,EHabit::Loner}) { const double his=share(h,h), others=share(EHabit::None,h); std::printf("habito %d: %.0f%% contra %.0f%%\n",int(h),his*100,others*100); assert(his>others*1.3); }
  // Out of the cage, half the time one of the two that belong there.
  int out=0; for (unsigned s=1;s<=1000;++s) { FScares f; f.Start(s,1); FScareNow q; q.calm=true; for (int t=0;t<400;++t) f.Step(q,dt); q.at=ECue::Freed; for (int t=0;t<240;++t) if (const auto e=f.Step(q,dt); e==EScare::Padlock || e==EScare::Waiting) { ++out; break; } }
  std::printf("saindo da jaula: %d em 1000\n",out); assert(out>200 && out<600);
  std::puts("scares ok");
}
