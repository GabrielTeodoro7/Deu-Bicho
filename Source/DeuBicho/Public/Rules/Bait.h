#pragma once
#include <algorithm>

// Isca de comida (approved 29/12, "não deixa fácil"): throwing a snack sends the Fiscal to where it lands. It costs:
// the snack comes out of the night's food, the throw makes a small noise where the raccoon stands, and the Fiscal
// learns: the third bait of the night he ignores and walks to where it came from instead.
namespace deubicho {
struct FBait { bool ok=false; int goTo=-1; int thrower=-1; }; // ok: thrown; goTo: the cell the Fiscal heads for
struct Bait {
  static constexpr int Fooled=2,ThrowNoise=25,LandNoise=60; // noise 0..100
  int thrown=0;
  void Start() { thrown=0; }
  // food: how much he carries now; he loses one. from/to: cells.
  FBait Throw(int& food,int from,int to) {
    if (food<=0 || from<0 || to<0) return {};
    --food; ++thrown;
    return {true,thrown<=Fooled ? to : from,from};
  }
};
} // namespace deubicho
