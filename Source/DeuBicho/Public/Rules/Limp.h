#pragma once
#include <algorithm>

// Mancando (idea, 30/12): getting out of his hands has a price. For 20 s after a near miss the raccoon limps: 25%
// slower, steps 30% louder, and he cannot sprint. Escaping twice in a row stacks to 40 s. A friend walking beside
// him (within 2 m) halves the time left, so the crew has a reason to go back for him.
namespace deubicho {
struct Limp {
  static constexpr int Long=400,Most=800; static constexpr double Slow=.75,Loud=1.3,Beside=2;
  int left=0;
  void Escaped() { left=std::min(Most,left+Long); }
  void Step(double friendMetres) { if (left>0) left=std::max(0,left-(friendMetres<Beside ? 2 : 1)); }
  double Speed() const { return left ? Slow : 1; }
  double Noise() const { return left ? Loud : 1; }
  bool CanSprint() const { return !left; }
};
} // namespace deubicho
