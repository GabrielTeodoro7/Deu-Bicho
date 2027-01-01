#pragma once
#include <algorithm>

// Prender a respiração (idea, 30/12): inside a hiding place, when the Fiscal comes within 4 m he can hear you breathe.
// Hold the button to hold your breath. It lasts 6 s, less the more afraid you are; let go too late and you gasp,
// loud, and he knows. Letting go early is quiet only while he is not right there.
namespace deubicho {
struct Breath {
  static constexpr int Lungs=120,Recover=3; // 6 s of air; refills 3 times slower than it empties
  static constexpr double Hears=4; // metres: he hears normal breathing within 4 m, a held breath never
  double air=Lungs; bool holding=false;
  // Every tick while hidden. fear 0..1 (Fear::fear/Max) shortens the breath by up to half. Returns the noise he can hear:
  // 0 silent, 20 breathing (it matters only within Hears metres), 90 a gasp.
  int Step(bool hold,double fear,double fiscal) {
    if (hold && air>0) {
      holding=true; air-=1+std::clamp(fear,0.,1.);                       // fear empties the lungs up to twice as fast
      if (air<=0) { air=0; holding=false; return 90; }
      return 0;
    }
    holding=false;
    air=std::min(double(Lungs),air+1./Recover);
    return fiscal<Hears ? 20 : 0;
  }
};
} // namespace deubicho
