#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The HappyMart never forgets. What went wrong on one night is still there on the next.
#include "Rules/Walker.h"
#include <vector>
namespace deubicho {
enum class EScar : int { Blood=1, Fell, Taken, Cart, Hideout };
struct Scar {
  int night=0,kind=0,who=0,x=0,y=0; // who: 0-5 a bot's personality, 10-13 a player's seat
  bool Lasting() const { return kind!=int(EScar::Cart); }
};
struct Memory {
  static constexpr int Fields=5,Most=16,Carts=5;
  std::vector<Scar> scars;

  // The file sits on a player's disk: anything out of place is dropped, not repaired.
  static Memory Read(const int* p,int count) {
    Memory m;
    for (int i=0;p && i+Fields<=count;i+=Fields) m.Add({p[i],p[i+1],p[i+2],p[i+3],p[i+4]});
    return m;
  }
  std::vector<int> Write() const {
    std::vector<int> out;
    for (const auto& s:scars) for (int v:{s.night,s.kind,s.who,s.x,s.y}) out.push_back(v);
    return out;
  }
  // The oldest goes when there is no room, so the first nights fade like they do for people.
  bool Add(const Scar& s) {
    const bool named=(s.who>=0 && s.who<6) || (s.who>=10 && s.who<14);
    if (s.night<1 || s.night>99 || s.kind<int(EScar::Blood) || s.kind>int(EScar::Hideout) || !named) return false;
    const int c=Walker::CellAt({double(s.x),double(s.y)});
    if (c<0 || !Dock::FFloor{}.Open(c)) return false;
    for (auto& o:scars) if (o.kind==s.kind && o.Lasting() && Walker::Gap({double(o.x),double(o.y)},{double(s.x),double(s.y)})<120) { o=s; return true; } // same place again: only the date changes
    scars.push_back(s);
    int same=0;
    for (const auto& o:scars) same+=o.Lasting()==s.Lasting();
    if (same>(s.Lasting() ? Most : Carts))
      for (auto it=scars.begin();it!=scars.end();++it) if (it->Lasting()==s.Lasting()) { scars.erase(it); break; }
    return true;
  }
  void Forget(EScar kind) { for (auto it=scars.begin();it!=scars.end();) it=it->kind==int(kind) ? scars.erase(it) : it+1; }
};
}
