#pragma once
#include <cmath>
#include <cstdint>

// Rádio do vigia (idea, 30/12): a walkie-talkie the night watchman left behind. Its partner is on the Fiscal's belt.
// Pressed to the ear it tells which way he is (one of 8 directions, and now and then the wrong one), but it hisses
// when he is close, loud enough for him to hear, and the closer the louder. It only reaches 25 m.
namespace deubicho {
struct Radio {
  static constexpr double Reach=25,Hiss=10; static constexpr int WrongOdds=6;
  uint32_t seed=1;
  void Start(uint32_t s) { seed=s ? s : 1; }
  // dx,dy: from the raccoon to the Fiscal, metres. Returns 0..7 (0 = +x, counter-clockwise) or -1 out of reach.
  int Direction(double dx,double dy) {
    const double d=std::hypot(dx,dy);
    if (d>Reach) return -1;
    int s=int(std::lround(std::atan2(dy,dx)/(M_PI/4)))&7;
    if (Roll(WrongOdds)==0) s=(s+(Roll(2) ? 1 : 7))&7;          // static: one sector off
    return s;
  }
  // Noise 0..100 the Fiscal hears from the radio while it is held to the ear.
  static int Noise(double metres) { return metres>=Hiss ? 0 : int(std::lround(30+50*(1-metres/Hiss))); }
private:
  int Roll(int n) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%uint32_t(n)); }
};
} // namespace deubicho
