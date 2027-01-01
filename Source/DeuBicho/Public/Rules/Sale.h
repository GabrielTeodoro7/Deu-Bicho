#pragma once
#include <cstdint>

// Promoção relâmpago (idea, 29/12): the store speaker announces a sale in one aisle. For 30 s food picked there counts
// double, and the Fiscal hears it too: he walks to that aisle. Risk for reward, and a reason to run toward him.
// Same seed, same night; never the same aisle twice in a row; never during the calm opening or a chase.
namespace deubicho {
struct Sale {
  static constexpr int Long=600,Gap=2400,Warn=60; // 30 s of sale, at least 2 min between them, 3 s of announcement first
  uint32_t seed=1; int aisle=-1,from=-1,next=0,last=-1,count=0;
  void Start(uint32_t s,int aisles) { *this=Sale{}; seed=s ? s : 1; n=aisles>1 ? aisles : 1; next=Gap+Roll(Gap); }
  // Every tick. calm: free to start one now (no chase, opening over). Returns the aisle that just got announced, or -1.
  int Step(int tick,bool calm) {
    if (aisle>=0 && tick>=from+Warn+Long) { last=aisle; aisle=-1; next=tick+Gap+Roll(Gap/2); }
    if (aisle>=0 || tick<next || !calm) return -1;
    int pick=Roll(n); if (n>1 && pick==last) pick=(pick+1+Roll(n-1))%n;
    aisle=pick; from=tick; ++count;
    return aisle;
  }
  bool Live(int tick) const { return aisle>=0 && tick>=from+Warn; }       // the speaker has finished: food counts double
  int Value(int tick,int where,int food) const { return Live(tick) && where==aisle ? food*2 : food; }
  int FiscalGoal(int tick) const { return aisle>=0 && tick>=from ? aisle : -1; } // he heads there from the first word
private:
  int n=1;
  int Roll(int k) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return int(seed%uint32_t(k)); }
};
} // namespace deubicho
