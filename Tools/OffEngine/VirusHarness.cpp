#undef NDEBUG
// The virus frightens without wearing them out: rest after each one, the same raccoon not again too soon,
// the blinding ones far apart, outbreak or not, alone or with friends, chased or calm.
#include "Rules/Virus.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  int kinds[int(EVirus::Count)]{},total=0,outbreaks=0;
  for (unsigned seed=1;seed<=300;++seed) for (int crew:{1,2,4}) {
    Virus v; v.Start(seed);
    int lastEnd=-100000,lastKind=0,covered=-100000,start=-1,fooled[4]={-100000,-100000,-100000,-100000};
    unsigned x=seed*97u+1;
    for (int t=0;t<36000;++t) { // thirty minutes at 20 ticks a second
      x^=x<<13; x^=x>>17; x^=x<<5;
      unsigned fair=(1u<<crew)-1;
      if (x%9==0) fair&=~(1u<<(x/9%4));          // somebody chased for a moment
      const bool outbreak=(t+seed*311)%12000<800;   // the director's event, 40 s in every 10 min
      outbreaks+=outbreak && t%12000==0;
      v.Tick(t,fair,(t%3000)/3000.,outbreak);
      const Glitch& g=v.now;
      if (g.kind!=EVirus::None && g.start==t) {     // a new one
        const int k=int(g.kind);
        assert(g.target>=0 && g.target<crew && (fair>>g.target&1));
        assert(t>=lastEnd+Virus::Rest);
        assert(t>=fooled[g.target]+Virus::Again);
        assert(k!=lastKind);
        if (Virus::Covers(k)) { assert(t>=covered+Virus::Blind); covered=t; }
        assert(g.length==Virus::Length[k] && (!Virus::Covers(k) || g.length<=20));
        fooled[g.target]=t; lastKind=k; start=t; ++kinds[k]; ++total;
      }
      if (start>=0 && (g.kind==EVirus::None || g.start!=start)) { lastEnd=t; start=-1; }
    }
  }
  std::printf("virus: %d sustos em 900 turnos de 30 min, %d surtos;",total,outbreaks);
  for (int k=1;k<int(EVirus::Count);++k) { std::printf(" %d",kinds[k]); assert(kinds[k]>100); }
  std::printf("\n");
  std::printf("media %.1f por turno\n",total/900.); assert(total>900*20 && total<900*60);             // not a desert, not a slideshow
  Virus a; a.Start(3); for (int t=0;t<20000;++t) { a.Tick(t,0,1,true); assert(a.now.kind==EVirus::None); }
  Virus b,c; b.Start(7); c.Start(7);
  for (int t=0;t<20000;++t) { b.Tick(t,15,.5,t/3000%2); c.Tick(t,15,.5,t/3000%2); assert(b.now.kind==c.now.kind && b.now.start==c.now.start); }
  std::puts("virus ok");
}
