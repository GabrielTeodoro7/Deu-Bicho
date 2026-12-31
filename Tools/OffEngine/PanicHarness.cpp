#undef NDEBUG
// Pânico em grupo and alarme antifurto: two close screams in the same second spill food from both and carry twice as far;
// far apart or seconds apart, nothing; tagged food sets the alarm off, 2 s per tag at the till, every 4th item untagged.
#include "Rules/Panic.h"
#include "Rules/Tags.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  double apart[4][4]; for (int i=0;i<4;++i) for (int k=0;k<4;++k) apart[i][k]=i==k ? 0 : 3;
  apart[0][3]=apart[3][0]=apart[1][3]=apart[3][1]=apart[2][3]=apart[3][2]=12;
  Panic p; bool d[4];
  assert(p.Scream(0,100,apart,d)==1 && !d[0] && !d[1]);
  assert(p.Scream(1,115,apart,d)==2 && d[0] && d[1] && !d[2] && !d[3]);   // 0.75 s later, 3 m away: both spill
  assert(p.Scream(3,118,apart,d)==1 && !d[3]);                             // 12 m away: no panic
  assert(p.Scream(2,400,apart,d)==1 && !d[2]);                             // 15 s later: alone
  assert(p.Scream(9,0,apart,d)==1);
  Tags t; for (int i=0;i<8;++i) t.Picked(i); assert(t.tagged==6 && t.Alarm()); // items 3 and 7 are untagged
  int ticks=0; while (t.Alarm()) { if (ticks%100==99) t.Away(); t.Peel(); ++ticks; }
  std::printf("6 etiquetas: %.1f s no caixa\n",ticks*.05);
  assert(ticks>=6*Tags::PerItem && ticks<7*Tags::PerItem+120);          // about 12 s, more if he steps off
  assert(!t.Peel() && !t.Alarm());
  Tags u; u.Picked(0); u.Picked(1); u.Drop(5); assert(!u.Alarm());
  std::puts("PanicHarness: close screams spill food, tagged food rings at the door, 2 s a tag at the till");
}
