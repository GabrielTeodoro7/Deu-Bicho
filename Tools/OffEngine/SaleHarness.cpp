#undef NDEBUG
// Promoção relâmpago: food counts double only in its aisle and only after the announcement, never two in a row in the
// same aisle, never while not calm, at least 2 min apart, and the same seed gives the same night.
#include "Rules/Sale.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  int total=0;
  for (uint32_t s=1;s<=300;++s) {
    Sale a,b; a.Start(s,6); b.Start(s,6);
    int prev=-1,prevAt=-1000000;
    for (int t=0;t<20*60*15;++t) {                        // 15 minutes
      const bool calm=t%3000>800;                        // a chase now and then
      const int got=a.Step(t,calm); assert(got==b.Step(t,calm));
      if (got<0) continue;
      assert(calm && got>=0 && got<6 && got!=prev && t-prevAt>=Sale::Gap+Sale::Long);
      assert(a.Value(t,got,3)==3 && a.FiscalGoal(t)==got);  // announcing: not yet double, but he is already on his way
      assert(a.Value(t+Sale::Warn,got,3)==6 && a.Value(t+Sale::Warn,(got+1)%6,3)==3);
      prev=got; prevAt=t; ++total;
    }
  }
  std::printf("%.1f promoções por noite de 15 min\n",total/300.);
  assert(total/300.>=2 && total/300.<=6);
  Sale one; one.Start(3,1); for (int t=0;t<40000;++t) one.Step(t,true); assert(one.count>=2); // one aisle only: still works
  std::puts("SaleHarness: double only there and after the speaker, never twice in a row, 2 min apart");
}
