#pragma once
#include <cstdint>

// O Fiscal imita um amigo (approved 29/12): while he searches for someone he lost, he calls that raccoon in a friend's
// voice, from a locker near him: "aqui, no armário!". Only when the friend is really far away and the raccoon is alone,
// so it could be true. The tell, always there for whoever pays attention: the real friend's name on the HUD stays dark.
namespace deubicho {
struct FMimicNow { bool searching=false; int lost=-1; bool alive[4]{}; double apart[4][4]{}; }; // metres between raccoons
struct FMimic { int target=-1,voiceOf=-1; };
struct Mimic {
  static constexpr int Players=4,Rest=1800,PerNight=2; // 90 s between calls, 2 a night for each raccoon
  static constexpr double Alone=8,Far=15;
  uint32_t seed=1; int wait=0,used[Players]{};
  void Start(uint32_t s) { *this=Mimic{}; seed=s ? s : 1; wait=Rest; }
  FMimic Step(const FMimicNow& n) {
    if (wait>0) --wait;
    const int t=n.lost;
    if (wait>0 || !n.searching || t<0 || t>=Players || !n.alive[t] || used[t]>=PerNight) return {};
    int pick[Players],k=0;
    for (int f=0;f<Players;++f) {
      if (f==t || !n.alive[f]) continue;
      if (n.apart[t][f]<Alone) return {};       // a friend is right there: the lie would not work
      if (n.apart[t][f]>=Far) pick[k++]=f;
    }
    if (!k) return {};
    seed^=seed<<13; seed^=seed>>17; seed^=seed<<5;
    ++used[t]; wait=Rest;
    return {t,pick[seed%uint32_t(k)]};
  }
};
} // namespace deubicho
