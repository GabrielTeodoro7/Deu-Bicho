#undef NDEBUG
// The three hard ideas: the Fiscal remembers where he caught you (and forgets slowly), a bait costs food and stops
// working on the third throw, and the blackout comes once, between minutes 3 and 8, and helps him more than you.
#include "Rules/Grudge.h"
#include "Rules/Bait.h"
#include "Rules/Blackout.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  { Grudge g; assert(g.Start()<0 && g.Worst(0)<0);
    g.Caught(1,7); g.Caught(1,7); g.Caught(1,3); g.Caught(0,5);
    assert(g.Worst(1)==7 && g.Start()==7);
    g.Night(); assert(g.Worst(1)==7 && g.marks[1][7]==2 && g.marks[1][3]==1);   // halves, still there
    g.Night(); g.Night(); assert(g.Start()<0);                                    // three nights clean: forgotten
    for (int i=0;i<20;++i) g.Caught(2,4);
    assert(g.marks[2][4]<=Grudge::Cap);
    g.Caught(9,1); g.Caught(0,40); Grudge bad; bad.marks[0][0]=200; assert(bad.Sane().marks[0][0]==Grudge::Cap); }
  { Bait b; b.Start(); int food=3;
    FBait a=b.Throw(food,10,50); assert(a.ok && a.goTo==50 && food==2);
    a=b.Throw(food,11,60); assert(a.goTo==60 && food==1);
    a=b.Throw(food,12,70); assert(a.ok && a.goTo==12 && food==0);                // third: he comes for you
    a=b.Throw(food,13,80); assert(!a.ok && food==0);                              // nothing left to throw
    b.Start(); food=1; assert(b.Throw(food,1,2).goTo==2); }                       // next night he forgot
  { for (unsigned s=1;s<=2000;++s) {
      Blackout o; o.Start(s); int first=-1,len=0;
      for (int t=0;t<20*60*15;++t) { const bool calm=t%2000>300; if (o.Step(t,calm)) { if (first<0) { first=t; assert(calm); } ++len; } }
      assert(first>=Blackout::Earliest && first<Blackout::Latest+400 && len==Blackout::Long);  // once, 60 s, a chase only delays it
      assert(o.HearMul(first)>1 && o.WalkMul(first)>1 && o.TorchMul(first)>1 && o.HearMul(first+Blackout::Long)==1);
    } }
  std::puts("DarkNightHarness: he remembers and forgets slowly, bait costs and wears out, one blackout that helps him");
}
