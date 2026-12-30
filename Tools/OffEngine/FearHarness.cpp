#undef NDEBUG
// Medo e respiração: fear builds in the dark alone and from frights, only a friend lowers it, and it shakes the torch,
// loudens steps and hurries the scares; a held breath is silent for 6 s (3 s at full fear), then a loud gasp.
#include "Rules/Fear.h"
#include "Rules/Breath.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  Fear f; assert(f.TorchShake()==0 && f.StepNoise()==1 && f.ScareWait()==1);
  f.Fright(100); assert(f.fear==300);
  for (int t=0;t<2000;++t) f.Step(false,false);
  assert(f.fear==300);          // lit, alone: holds
  for (int t=0;t<500;++t) f.Step(true,false);
  assert(f.fear==800 && f.TorchShake()>0 && f.StepNoise()>1);
  for (int t=0;t<5000;++t) f.Step(true,false);
  assert(f.fear==Fear::Max && f.TorchShake()==1 && f.StepNoise()<=1.6+1e-9 && f.ScareWait()<.66);
  for (int t=0;t<300;++t) f.Step(true,true);
  assert(f.fear==400);             // a friend, even in the dark, calms him
  f.Fright(-5); f.Fright(500); assert(f.fear==700);
  // breath: calm, 6 s silent then a gasp; terrified, 3 s
  for (double fear:{0.,1.}) {
    Breath b; int t=0,noise=0;
    while ((noise=b.Step(true,fear,1))==0) ++t;
    assert(noise==90); std::printf("medo %.0f: %.1f s sem respirar\n",fear,t*.05);
    assert(fear==0 ? t==Breath::Lungs-1 : t==Breath::Lungs/2-1);
    Breath m; int u=0; while (m.Step(true,.5,1)==0) ++u; assert(u>Breath::Lungs/2 && u<Breath::Lungs-1); // half afraid: in between
  }
  Breath b; for (int t=0;t<20;++t) b.Step(true,0,1); assert(b.Step(false,0,1)==20 && b.Step(false,0,9)==0); // let go early: just breathing; far away: silent
  for (int t=0;t<2000;++t) b.Step(false,0,9);
  assert(b.air==Breath::Lungs);   // refills
  std::puts("FearHarness: fear builds alone in the dark, a friend calms, held breath runs out into a gasp");
}
