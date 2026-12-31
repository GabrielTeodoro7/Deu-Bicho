#pragma once
#include <cstdint>

// Lanterna apagada (idea, 30/12): now and then the Fiscal switches his own torch off and walks in the dark for 20 s.
// You cannot see him coming; only his breathing gives him away, within 6 m. Never in the calm opening, never more
// than once every 2 minutes, and never while he is already chasing someone.
namespace deubicho {
struct Stalk {
  static constexpr int Long=400,Gap=2400,Opener=2400; static constexpr double Breath=6;
  uint32_t seed=1; int until=-1,next=Opener;
  void Start(uint32_t s) { seed=s ? s : 1; until=-1; next=Opener+Roll(Gap); }
  // Every tick. Returns true while his torch is off.
  bool Step(int tick,bool chasing) {
    if (until>=0 && (tick>=until || chasing)) { until=-1; next=tick+Gap+Roll(Gap/2); }
    if (until<0 && !chasing && tick>=next) until=tick+Long;
    return until>=0;
  }
  static bool Heard(double metres,bool dark) { return dark && metres<Breath; }
private:
  int Roll(int n) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%uint32_t(n)); }
};
} // namespace deubicho
