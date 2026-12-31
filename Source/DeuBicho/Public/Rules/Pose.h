#pragma once
#include <algorithm>

// Fingir de manequim (idea, 29/12): next to the store's mannequins a raccoon can freeze in a pose. While he holds it
// the Fiscal takes him for one more mannequin, unless he comes closer than 3 m, sees him move, or the pose lasts too
// long: legs shake after 4 s and give way at 6 s. A sneeze is the punchline: one time in eight, at a random moment.
namespace deubicho {
struct Pose {
  static constexpr int Shake=80,Give=120,Rest=200,SneezeOdds=8; // ticks of 0.05 s; 10 s before he can pose again (harder, 29/12)
  static constexpr double Close=3;                             // metres
  int held=-1,rest=0,sneezeAt=-1; unsigned seed=1; bool sneezed=false; // sneezed: the last pose ended on a sneeze (sound, and a Tombo for the reel)
  void Start(unsigned s) { *this=Pose{}; seed=s ? s : 1; }
  bool Begin(bool nearMannequins) {
    if (held>=0 || rest>0 || !nearMannequins) return false;
    held=0; sneezed=false; sneezeAt=Roll(SneezeOdds)==0 ? 20+Roll(Give-40) : -1; return true;
  }
  // Every tick while posing. True: he passes for a mannequin. False: seen (the Fiscal within 3 m, pose goes on) or the pose ended.
  bool Step(bool moved,double fiscal) {
    if (held<0) { if (rest>0) --rest; return false; }
    ++held;
    if (moved || held>=Give || held==sneezeAt) { sneezed=held==sneezeAt && !moved; End(); return false; }
    return fiscal>=Close;
  }
  bool Shaking() const { return held>=Shake; } // the engine shakes his legs and the camera
  void End() { held=-1; rest=Rest; }
private:
  int Roll(int n) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%unsigned(n)); }
};
} // namespace deubicho
