#pragma once
#include <algorithm>

// Alarme antifurto (idea, 30/12): the store's food carries security tags. Walking out through the front sensor with
// tagged food sets off the alarm: the Fiscal comes to the door and the escape becomes a chase. A tag comes off at the
// till's deactivator, 2 s per item, standing still and lit by the till screen. So the haul costs time at the till or
// a loud exit. One item in four is untagged.
namespace deubicho {
struct Tags {
  static constexpr int PerItem=40,Untagged=4; // ticks at the deactivator; every 4th item has no tag
  int tagged=0,peeling=0;
  void Picked(int index) { if (index%Untagged!=Untagged-1) ++tagged; } // index: how many items the raccoon had before this one
  // Every tick at the deactivator. Returns true when one tag came off.
  bool Peel() { if (!tagged) { peeling=0; return false; } if (++peeling<PerItem) return false; peeling=0; --tagged; return true; }
  void Away() { peeling=0; }           // stepped off: the current tag starts over
  bool Alarm() const { return tagged>0; } // at the sensor
  void Drop(int items) { tagged=std::max(0,tagged-items); }
};
} // namespace deubicho
