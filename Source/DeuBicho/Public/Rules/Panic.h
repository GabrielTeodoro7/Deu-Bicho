#pragma once
#include <cstdlib>

// Pânico em grupo (idea, 30/12): two raccoons who scream within a second of each other and within 5 m of each other
// panic together: both drop one food from their bags on the floor, and the double scream carries twice as far.
// Sticking together calms fear (Fear.h), but scared together it costs food.
namespace deubicho {
struct Panic {
  static constexpr int Players=4,Together=20; static constexpr double Close=5;
  int last[Players]={-1000,-1000,-1000,-1000};
  // A loud scream (Recap::ScreamLoud or more). apart: metres between raccoons. drop[i] true: raccoon i spills one food.
  // Returns how far the noise carries, as a multiple of one scream.
  double Scream(int who,int tick,const double (&apart)[Players][Players],bool (&drop)[Players]) {
    for (bool& d:drop) d=false;
    if (who<0 || who>=Players) return 1;
    last[who]=tick;
    bool any=false;
    for (int k=0;k<Players;++k) if (k!=who && std::abs(tick-last[k])<=Together && apart[who][k]<Close) drop[k]=any=true;
    if (any) drop[who]=true;
    return any ? 2 : 1;
  }
};
} // namespace deubicho
