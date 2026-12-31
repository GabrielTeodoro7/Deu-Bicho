#undef NDEBUG
// Câmara fria: hides the smell at once, the breath shows at 10 s within 6 m, teeth chatter from 25 s, and it fades twice as fast.
#include "Rules/Cold.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  Cold c; assert(c.Smell() && !c.Seen(1) && c.Noise()==0);
  c.Step(true); assert(!c.Smell());
  for (int t=1;t<Cold::Fog;++t) c.Step(true);
  assert(c.Seen(5) && !c.Seen(7) && c.Noise()==0);
  for (int t=Cold::Fog;t<Cold::Chatter;++t) c.Step(true);
  assert(c.Noise()==30);
  for (int t=0;t<1000;++t) c.Step(true);
  assert(c.chill==Cold::Max && c.Noise()==70);
  for (int t=0;t<Cold::Max/2;++t) c.Step(false);
  assert(c.chill==0 && c.Smell());   // 15 s out of the cold, all gone
  std::puts("ColdHarness: smell hidden at once, breath at 10 s, teeth at 25 s, fades twice as fast");
}
