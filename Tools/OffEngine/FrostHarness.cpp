#include <cassert>
#include <cstdio>
#include "CoreMinimal.h"
#include "HappyMart.h"
using namespace deubicho;
static double Last(bool pal,int& chatter) { // seconds until the cold wounds
  Frost f; chatter=0;
  for (int t=1;;++t) { const auto b=f.Tick(Frost::Shelf,pal); chatter+=b==Frost::Chatter || b==Frost::Loud; if (b==Frost::Wound) return t*Walker::Step; }
}
int main() {
  int alone=0,both=0;
  const double a=Last(false,alone),b=Last(true,both);
  assert(a>24 && a<26 && b>99 && b<101 && alone>4);
  Frost f;
  for (int i=0;i<200;++i) assert(f.Tick(Frost::Shelf,false)==Frost::None); // ten quiet seconds: in, grab, out
  while (f.warmth<100) assert(f.Tick(Dock::At(0,5,16),false)==Frost::None);
  assert(!Frost::Cold(-1) && !Frost::Cold(Dock::At(0,22,5)) && Frost::Cold(Dock::At(0,23,5)) && !Frost::Cold(Dock::At(1,24,8)) && Frost::Cold(HappyMart::Card));
  assert(Frost::Veiled(Dock::At(0,27,8),Dock::At(0,27,10)) && !Frost::Veiled(Dock::At(0,27,8),Dock::At(0,30,5)));
  for (unsigned s=0;s<64;++s) { // the meat is there every night and somebody can reach it
    HappyMart m; m.Start(s,2,{},1);
    int found=0; for (int i=0;i<m.State().Loot.Count;++i) found+=m.State().Loot.Items[i].Id==Frost::Shelf && m.State().Loot.Items[i].Value==5;
    assert(found==1 && Dock::FFloor{}.Route(HappyMart::Exit).Valid(Frost::Shelf));
  }
  std::printf("cold: %.0f s alone, %.0f s huddled\nfrost ok\n",a,b);
}
