#pragma once
#include <algorithm>
#include <cstdint>

// O Fiscal lembra de você (approved 29/12): every capture marks the hiding spot it happened in, for that raccoon.
// The next night the Fiscal starts his round there and checks it first when he loses that raccoon. It fades by half
// each night, so changing habits pays, but never all at once. Saved next to the Campaign as plain ints.
namespace deubicho {
struct Grudge {
  static constexpr int Players=4,Spots=32,Cap=9;
  uint8_t marks[Players][Spots]{};
  void Caught(int who,int spot) { if (Valid(who) && spot>=0 && spot<Spots) marks[who][spot]=uint8_t(std::min(Cap,marks[who][spot]+2)); }
  void Night() { for (auto& row:marks) for (auto& m:row) m=uint8_t(m/2); } // after each night
  // The spot he hates most for this raccoon, -1 if none; ties go to the lower spot.
  int Worst(int who) const {
    if (!Valid(who)) return -1;
    int best=-1; for (int s=0;s<Spots;++s) if (marks[who][s] && (best<0 || marks[who][s]>marks[who][best])) best=s;
    return best;
  }
  // Where he starts the round: the worst spot of the raccoon he has caught most, -1 for a normal start.
  int Start() const {
    int who=-1,most=0;
    for (int i=0;i<Players;++i) { int sum=0; for (auto m:marks[i]) sum+=m; if (sum>most) { most=sum; who=i; } }
    return who<0 ? -1 : Worst(who);
  }
  Grudge Sane() const { Grudge g=*this; for (auto& row:g.marks) for (auto& m:row) m=std::min<uint8_t>(m,Cap); return g; }
private:
  static bool Valid(int who) { return who>=0 && who<Players; }
};
} // namespace deubicho
