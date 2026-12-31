#pragma once
#include <algorithm>

// Esconder na câmara fria (idea, 29/12): the cold room hides your smell from the Fiscal, but not for long. After 10 s
// your breath fogs and he sees it within 6 m; after 25 s your teeth chatter and he hears it. Out of the cold, it fades
// at twice the speed it came. Ticks are 0.05 s.
namespace deubicho {
struct Cold {
  static constexpr int Fog=200,Chatter=500,Max=600;
  static constexpr double FogSeen=6;            // metres
  int chill=0;
  void Step(bool inCold) { chill=inCold ? std::min(Max,chill+1) : std::max(0,chill-2); }
  bool Smell() const { return chill==0; }        // any cold at all hides the smell; the engine skips the sniff
  bool Seen(double fiscal) const { return chill>=Fog && fiscal<FogSeen; }
  int Noise() const { return chill>=Chatter ? 30+(chill-Chatter)*40/(Max-Chatter) : 0; } // 0..70, chattering teeth
};
} // namespace deubicho
