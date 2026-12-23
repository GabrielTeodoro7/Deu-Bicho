#undef NDEBUG
#include "Rules/Scares.h"
#include <cassert>
#include <cstdio>
#include <vector>
using namespace deubicho;
int main() {
  const double dt=.05;
  int seen[int(EScare::Count)]{};
  for (int mode=0;mode<4;++mode) {
    double total=0;
    for (unsigned s=1;s<=400;++s) {
      FScares f; f.Start(s*7919,mode);
      std::vector<int> got; double gap=1e9, since=0;
      for (int t=0;t<12000;++t) { // ten minutes
        FScareNow n; n.dark=t/2400%2==0; n.alone=t/900%3==0; n.friends=s%2; n.fiscal=4+(t/300%5)*4; n.hour=t/12000.;
        n.calm=t%4000>600;
        const auto e=f.Step(n,dt); since+=dt;
        if (e==EScare::None) continue;
        assert(n.calm);
        const auto& i=ScareTable[int(e)];
        assert((!i.dark || n.dark) && (!i.alone || n.alone) && n.fiscal>=i.nearest && (e!=EScare::Friend || n.friends));
        for (size_t k=got.size()>5 ? got.size()-5 : 0;k<got.size();++k) assert(got[k]!=int(e)); // none of the last five
        if (!got.empty()) gap=std::min(gap,since);
        since=0; got.push_back(int(e)); ++seen[int(e)];
      }
      assert(gap>=4.9); total+=got.size();
    }
    std::printf("modo %d: %.1f sustos por turno\n",mode,total/400);
    assert(total/400>4 && total/400<20);
  }
  for (int i=1;i<int(EScare::Count);++i) { std::printf("%5d  %s\n",seen[i],ScareTable[i].name); assert(seen[i]>200); }
  FScares a,b; a.Start(5,1); b.Start(5,1); FScareNow n; n.calm=n.dark=n.alone=true;
  for (int t=0;t<20000;++t) assert(a.Step(n,dt)==b.Step(n,dt)); // same seed, same night
  FScares c; c.Start(9,3); FScareNow hunted; for (int t=0;t<20000;++t) assert(c.Step(hunted,dt)==EScare::None);
  std::puts("scares ok");
}
