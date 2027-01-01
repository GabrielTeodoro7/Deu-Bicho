#pragma once
#include <algorithm>
#include <cmath>

// Carrinho de fuga (approved 29/12): two raccoons on the handle push a store trolley faster than anyone runs, and a
// friend can ride inside. Every sharp turn at speed squeals, and a hard one tips it: the riders spill out (a Tombo
// for the camera reel). Speeds are multiples of a raccoon's run; noise is 0..100, what the Fiscal hears.
namespace deubicho {
struct Getaway {
  static constexpr int Handles=2,Seats=2;
  static constexpr double Solo=.9,Pair=1.4,Rider=.12,Squeal=30,Tip=75; // one pusher is a bit slower than running; turn degrees per second
  static double Speed(int pushers,int riders) {
    pushers=std::clamp(pushers,0,Handles); riders=std::clamp(riders,0,Seats);
    if (!pushers) return 0;
    return std::max(.5,(pushers==1 ? Solo : Pair)-Rider*riders);
  }
  static int Rolling(double speed) { return speed>1 ? 20 : speed>0 ? 8 : 0; } // the wheels rattle all the time: faster is louder (29/12)
  struct FTurn { int noise=0; bool tipped=false; };
  // The squeal grows with speed and how sharp the turn is; above Tip degrees per second at more than a run, it tips.
  static FTurn Turn(double speed,double degreesPerSecond) {
    const double a=std::abs(degreesPerSecond);
    if (speed<=0 || a<Squeal) return {};
    return {int(std::min(100.,(a-Squeal)*speed*.8+20)),a>=Tip && speed>.95}; // a loaded trolley tips just above walking pace
  }
};
} // namespace deubicho
