#undef NDEBUG
// Fingir de manequim: only near mannequins, fails when he moves, when the Fiscal is within 2 m, at 8 s, or on a sneeze;
// legs shake from 6 s; 10 s before the next pose; about one pose in eight ends in a sneeze.
#include "Rules/Pose.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  Pose p; p.Start(1);
  assert(!p.Begin(false));
  int sneezes=0,full=0;
  for (unsigned s=1;s<=4000;++s) {
    Pose q; q.Start(s); assert(q.Begin(true) && !q.Begin(true));
    int t=0; bool ok=true;
    while ((ok=q.Step(false,9))) { ++t; assert(t<Pose::Give); if (t>=Pose::Shake) assert(q.Shaking()); else assert(!q.Shaking()); }
    if (t==Pose::Give-1) { ++full; assert(!q.sneezed); } else { ++sneezes; assert(q.sneezed); }
    assert(!q.Begin(true));                                    // resting
    for (int r=0;r<Pose::Rest;++r) q.Step(false,9);
    assert(q.Begin(true));
  }
  std::printf("espirros: %d de 4000\n",sneezes);
  assert(sneezes>300 && sneezes<700 && full+sneezes==4000);
  Pose m; m.Start(5); m.Begin(true); assert(m.Step(false,3) && !m.Step(false,1.5) && m.held>=0); // the Fiscal at 1.5 m sees him; the pose goes on
  Pose n; n.Start(5); n.Begin(true); assert(!n.Step(true,9) && n.held<0 && !n.sneezed);                  // moving ends it
  std::puts("PoseHarness: works only still, away from him, under 8 s, and one in eight sneezes");
}
