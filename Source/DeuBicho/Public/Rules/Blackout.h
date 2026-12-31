#pragma once
#include <cstdint>

// Apagão geral (approved 29/12, "não deixa fácil"): once a night the mains go for 60 s. Only torches and the hand
// camera light anything. The dark helps the Fiscal more than you: he hears 50% farther and walks 15% faster, and a
// lit torch is seen from twice as far. Never in the calm opening, never on top of a chase starting.
namespace deubicho {
struct Blackout {
  static constexpr int Long=1200,Earliest=3600,Latest=9600; // 60 s; between minute 3 and minute 8 of the night
  static constexpr double Hear=1.5,Walk=1.15,TorchSeen=2;
  int at=-1,from=-1; uint32_t seed=1;
  void Start(uint32_t s) { seed=s ? s : 1; seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; at=Earliest+int(seed%uint32_t(Latest-Earliest)); from=-1; }
  // Every tick; calm: no chase right now. Returns true while the lights are out. A chase only delays it.
  bool Step(int tick,bool calm) {
    if (from<0 && at>=0 && tick>=at && calm) from=tick;
    return Out(tick);
  }
  bool Out(int tick) const { return from>=0 && tick<from+Long; }
  double HearMul(int tick) const { return Out(tick) ? Hear : 1; }
  double WalkMul(int tick) const { return Out(tick) ? Walk : 1; }
  double TorchMul(int tick) const { return Out(tick) ? TorchSeen : 1; }
};
} // namespace deubicho
