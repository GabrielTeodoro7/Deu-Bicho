#undef NDEBUG
// O Fiscal imita um amigo: only while searching for the one he lost, only when that one is alone and the friend is far,
// 90 s apart, twice a night per raccoon, never in the voice of the dead or of the target himself.
#include "Rules/Mimic.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  FMimicNow n; n.searching=true; n.lost=0; for (bool& a:n.alive) a=true;
  for (int i=0;i<4;++i) for (int k=0;k<4;++k) n.apart[i][k]=i==k ? 0 : 30;
  Mimic m; m.Start(7);
  int calls=0,first=-1;
  for (int t=0;t<20*600;++t) { const FMimic c=m.Step(n); if (c.target<0) continue; assert(c.target==0 && c.voiceOf>0 && c.voiceOf<4); if (first<0) first=t; ++calls; }
  assert(calls==Mimic::PerNight && first>=Mimic::Rest-1);       // not in the first 90 s, and only twice for seat 0
  Mimic q; q.Start(7); FMimicNow k=n; k.apart[0][2]=k.apart[2][0]=5;                       // a friend at 5 m: never
  for (int t=0;t<9000;++t) assert(q.Step(k).target<0);
  q.Start(7); k=n; k.apart[0][1]=k.apart[0][2]=k.apart[0][3]=10;                           // nobody close, nobody far: never
  for (int t=0;t<9000;++t) assert(q.Step(k).target<0);
  q.Start(7); k=n; k.alive[1]=k.alive[2]=false;                                              // only seat 3 can be imitated
  for (int t=0;t<9000;++t) { const FMimic c=q.Step(k); if (c.target>=0) assert(c.voiceOf==3); }
  q.Start(7); k=n; k.searching=false; for (int t=0;t<9000;++t) assert(q.Step(k).target<0);   // only while he searches
  q.Start(7); k=n; k.lost=9; for (int t=0;t<9000;++t) assert(q.Step(k).target<0);
  std::puts("MimicHarness: only alone, only a far friend's voice, 90 s apart, twice a night");
}
