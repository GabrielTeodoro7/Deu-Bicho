#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// What the six new creatures share: a home, a way of coming and going out of sight, and the same few states. Ticks of 50 ms.
#include "Rules/Walker.h"

enum class EBeastKind : uint8 { Watchman, Till, Cart, Janitor, Stocker, Brood, Count };
// Warn always comes before anything that hurts. Hold: it has somebody. Rest: it lets them breathe.
enum class EBeastAct : uint8 { Away, Roam, Warn, Hunt, Hold, Rest };

namespace deubicho {
inline constexpr int Beasts=int(EBeastKind::Count);
struct Print { int cell=-1,tick=0; }; // a footstep that was not crouched
// Everything a creature may know, and what it did this tick. Members by index, -1 for nobody.
struct BeastWorld {
  const Dock::FFloor& floor; // with bTables
  const Point* crew;
  const bool *prey,*loud;    // in the open and fair game; making noise now
  const int* food;           // carried
  const Print* prints;
  int count,printed,now;
  bool lit;                  // a torch on it. Only the engine can tell, see HappyMart::ShineOn
  bool pulled;               // a friend beside whoever it holds, or enough kicking
  unsigned* dice;
  int hurt=-1,shake=-1,steal=-1,scan=-1,call=-1,puddle=-1,tidy=-1; // member, member, member, member, cell, cell, cell
  unsigned Roll(unsigned n) { *dice=1664525u**dice+1013904223u; return (*dice^(*dice>>16))%n; }
};
struct Beast : Walker {
  EBeastAct act=EBeastAct::Away;
  int timer=0,mark=-1,goal=-1,stay=0,home=0; // stay: ticks left around here before it goes somewhere else
  int full=1;                                // length of the current state, for Level
  Point aim;
  bool Here() const { return act!=EBeastAct::Away; }
  bool Hunting() const { return act==EBeastAct::Warn || act==EBeastAct::Hunt || act==EBeastAct::Hold; }
  double Level() const { return full>0 ? 1-double(timer)/full : 1; } // 0 to 1 through the current state
  void Begin(EBeastAct next,int length) { act=next; timer=full=length; }
  static bool Unseen(const BeastWorld& w,int cell) {
    Dock::FFloor eyes=w.floor;
    eyes.bTables=false; // they see out from under a counter
    for (int i=0;i<w.count;++i) if (Gap(w.crew[i],Centre(cell))<1600 || eyes.Clear(CellAt(w.crew[i]),cell)) return false;
    return true;
  }
  static int Spot(BeastWorld& w,int sector) {
    const auto& s=Dock::Planta::Sectors[sector];
    for (int k=0;k<12;++k) {
      const int c=Dock::At(s.floor,s.x1+int(w.Roll(unsigned(s.x2-s.x1))),s.y1+int(w.Roll(unsigned(s.y2-s.y1))));
      if (w.floor.Open(c) && Dock::LinkOf(c)<0 && c!=Dock::Drop && w.floor.Route(Dock::Drop).Valid(c)) return c;
    }
    return -1;
  }
  // Appears in one of its places, where nobody can see it appear.
  // The ones who wait for people to walk past take the best of several, the closest to somebody.
  bool Arrive(BeastWorld& w,const int* homes,int many,bool waits=false) {
    int spot=-1,place=0;
    double least=1e12;
    for (int k=0;k<(waits ? 14 : 6) && (waits || spot<0);++k) {
      const int h=int(w.Roll(unsigned(many))),c=Spot(w,homes[h]);
      if (c<0 || !Unseen(w,c)) continue;
      double by=1e11;
      for (int i=0;i<w.count;++i) by=std::min(by,Gap(w.crew[i],Centre(c)));
      if (by<least) { least=by; spot=c; place=h; }
    }
    if (spot>=0) {
      const int c=spot;
      home=place; guard=c; body=aim=Centre(c); goal=-1; mark=-1; climb=0;
      stay=700+int(w.Roll(700));
      Begin(EBeastAct::Roam,0);
      return true;
    }
    return false;
  }
  // Its round: from place to place in its sector, then gone, and back somewhere else.
  void Drift(BeastWorld& w,const int* homes,int many,double pace,int pause) {
    if (stay>0) --stay;
    else if (Unseen(w,guard) && Arrive(w,homes,many)) return;
    if (timer>0) { --timer; return; }
    if (goal<0 || Gap(body,Centre(goal))<12) { goal=Spot(w,homes[home]); timer=pause; if (goal<0) return; }
    if (!Go(w,goal,Centre(goal),pace)) goal=-1;
  }
  bool Go(BeastWorld& w,int cell,Point to,double pace) {
    if ((w.now+goal)%4==0 || Gap(body,aim)<10 || climb>0) { // the way is worked out five times a second, the step is taken every tick
      if (!Toward(w.floor,cell,to)) return false;
      aim=to;
    }
    Advance(w.floor,aim,pace);
    return true;
  }
  // The nearest one it could go for, in a straight line. half: of the angle it sees, in radians.
  int Nearest(const BeastWorld& w,double range,double half=4) const {
    int best=-1;
    for (int i=0;i<w.count;++i) {
      const double far=Gap(body,w.crew[i]);
      if (!w.prey[i] || far>range || (best>=0 && far>=Gap(body,w.crew[best])) || !w.floor.Clear(guard,CellAt(w.crew[i])) || std::abs(Side(w.crew[i]))>half) continue;
      best=i;
    }
    return best;
  }
  double Side(Point p) const { return std::remainder(std::atan2(p.y-body.y,p.x-body.x)-heading,2*3.14159265358979); }
  bool Holds(const BeastWorld& w,double range,double half=4) const { // still has a line to the one it marked
    return mark>=0 && mark<w.count && w.prey[mark] && Gap(body,w.crew[mark])<range && w.floor.Clear(guard,CellAt(w.crew[mark])) && std::abs(Side(w.crew[mark]))<=half;
  }
  void Settle(int rest) { mark=-1; goal=-1; Begin(EBeastAct::Rest,rest); }
};

}
