#pragma once
#include <cstdint>

// Sala das câmeras (idea, 30/12): from the security room a raccoon sees the Fiscal on the monitors and can tell the
// crew where he is. Every second of watching, there is a growing chance he stops, turns, and looks straight into the
// camera. Then the screen goes to static and he walks to the security room, which has one door.
namespace deubicho {
struct Monitors {
  static constexpr int Grace=100,Ramp=600; // 5 s safe, then the chance grows; at 30 s more it is certain within a second
  uint32_t seed=1; int watched=0; bool stared=false;
  void Start(uint32_t s) { *this=Monitors{}; seed=s ? s : 1; }
  // Every tick in front of the screens. Returns true on the tick he looks into the camera.
  bool Watch() {
    if (stared) return false;
    ++watched;
    if (watched<=Grace) return false;
    const uint32_t odds=uint32_t(1+(watched-Grace)); // out of Ramp*20 at first, out of 20 at the end
    seed^=seed<<13; seed^=seed>>17; seed^=seed<<5;
    if (watched-Grace>=Ramp || seed%uint32_t(Ramp*20)<odds) stared=true;
    return stared;
  }
  void Leave() { watched=watched>Grace ? Grace : watched; } // walking away resets the risk, not the grace
};
} // namespace deubicho
