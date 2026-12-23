#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The cold room. Its plastic curtain hides whoever is inside, but teeth chatter, and huddling together is warm.
#include "Rules/Walker.h"
namespace deubicho {
struct Frost {
  // Warmth per second: 25 s alone until it bites, 100 s side by side.
  static constexpr double Alone=4,Huddled=1,Thaw=12,Oven=40,Shiver=50,Numb=15,Again=40,Close=150;
  static constexpr int Shelf=Dock::Index(16,6);
  double warmth=100;
  int teeth=0;
  static constexpr bool Cold(int c) { return c>=0 && c%Dock::Width>=15 && c/Dock::Width>=5 && c/Dock::Width<=8; }
  static constexpr bool Warm(int c) { return c>=0 && c%Dock::Width>=14 && c/Dock::Width>=1 && c/Dock::Width<=4; } // the bakery ovens never cooled down
  static constexpr bool Veiled(int a,int b) { return Cold(a)!=Cold(b); }
  enum Bite { None, Chatter, Loud, Wound };
  Bite Tick(int cell,bool friendNear) {
    if (!Cold(cell)) { warmth=std::min(100.,warmth+(Warm(cell) ? Oven : Thaw)*Walker::Step); teeth=0; return None; }
    warmth-=(friendNear ? Huddled : Alone)*Walker::Step;
    if (warmth<=0) { warmth=Again; return Wound; }
    if (warmth>=Shiver) { teeth=0; return None; }
    if (--teeth>0) return None;
    teeth=warmth<Numb ? 20 : 40;
    return warmth<Numb ? Loud : Chatter;
  }
};
}
