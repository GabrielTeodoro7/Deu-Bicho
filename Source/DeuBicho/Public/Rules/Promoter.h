#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// A Promotora. She never touches anyone: refuse the sample and she screams for O Fiscal.
#include "Rules/Walker.h"

enum class EPromoterAct : uint8 { Away, Stand, Stroll, Offer, Scream, Sated };

namespace deubicho {
struct Promoter : Walker {
  // Ticks of 50 ms: 3 s at each aisle end, 3 s with the tray out, 10 s at most chasing someone who keeps walking,
  // 2 s of scream, 12 s to calm down, 25 s happy, a burp 8 s after the sample.
  static constexpr int Wait=60,Holding=60,Chase=200,Yell=40,Sulk=240,Full=500,Digest=160;
  static constexpr double Pace=90,Glide=190,Sight=700,Ears=500,Cone=3.14159265358979/3,Close=165,Taste=245,Lost=450;
  // Aisle ends, in walking order.
  static constexpr int Stops=6,Spots[Stops]={Dock::At(0,24,15),Dock::At(0,37,15),Dock::At(0,37,22),Dock::At(0,36,30),Dock::At(0,24,30),Dock::At(0,23,22)};
  EPromoterAct act=EPromoterAct::Away;
  int timer=0,mark=-1,spot=0,stride=1,burp=-1,burpIn=0;
  bool served=false;  // she got close and the 3 s are running
  double leash=Sight; // farther than this is running away
  double gap=Sight;   // to the marked member, as of the last tick

  bool Here() const { return act!=EPromoterAct::Away; }
  void Begin(EPromoterAct next,int length) { act=next; timer=length; }
  void Arrive(unsigned seed) {
    *this=Promoter{};
    stride=seed/Stops%2 ? Stops-1 : 1; // clockwise or not
    guard=Spots[seed%Stops];
    spot=int(seed%Stops+stride)%Stops;
    body=Centre(guard);
    Face(1.5707963267948966);
    Begin(EPromoterAct::Stand,Wait);
  }
  // True on the tick the scream starts; screamed is who refused.
  bool Tick(const Dock::FFloor& floor,const Point* crew,const bool* prey,const bool* loud,int count,int& screamed) {
    if (!Here()) return false;
    if (burpIn>0) --burpIn;
    if (timer>0) --timer;
    if (act==EPromoterAct::Scream) { if (!timer) Begin(EPromoterAct::Sated,Sulk); return false; }
    if (act==EPromoterAct::Sated) { if (!timer) { mark=-1; act=EPromoterAct::Stroll; } return false; }
    Dock::FFloor mine=floor;
    mine.bTables=true;
    if (mine.ClosedDoor==guard) mine.ClosedDoor=-1; // shut on top of her: let her step out
    if (act==EPromoterAct::Offer) {
      if (!Serve(floor,mine,crew,prey,count)) return false;
      screamed=mark;
      Begin(EPromoterAct::Scream,Yell);
      return true;
    }
    mark=Notice(floor,mine,crew,prey,loud,count);
    if (mark>=0) { served=false; leash=Sight; gap=Gap(body,crew[mark]); Begin(EPromoterAct::Offer,Chase); return false; }
    if (act==EPromoterAct::Stand) { if (!timer) act=EPromoterAct::Stroll; return false; }
    Point to=Centre(Spots[spot]);
    if (Gap(body,to)<8 || !Toward(mine,Spots[spot],to)) { spot=(spot+stride)%Stops; Begin(EPromoterAct::Stand,Wait); return false; }
    Advance(floor,to,Pace);
    return false;
  }
  // The marked member takes the sample while the tray is out.
  bool Accept(int member) {
    if (act!=EPromoterAct::Offer || member!=mark || gap>=Taste) return false;
    burp=member; // one slot is enough: she stays happy for longer than a digestion
    burpIn=Digest;
    Begin(EPromoterAct::Sated,Full);
    return true;
  }
  // The member who burps now, once; otherwise -1.
  int Burp() {
    if (burp<0 || burpIn>0) return -1;
    const int who=burp;
    burp=-1;
    return who;
  }

private:
  // True when the offer was refused.
  bool Serve(const Dock::FFloor& floor,const Dock::FFloor& mine,const Point* crew,const bool* prey,int count) {
    if (mark>=count || (!served && !prey[mark])) { GiveUp(); return false; }
    const Point who=crew[mark];
    gap=Gap(body,who);
    if (gap<Lost) leash=Lost;
    if (!timer || gap>leash) return true;
    if (gap<=Close && floor.Clear(guard,CellAt(who))) {
      if (!served) { served=true; timer=Holding; }
      Turn(who);
      return false;
    }
    Point to=who;
    if (Toward(mine,CellAt(who),to)) Advance(floor,to,Glide);
    else if (!served) GiveUp(); // under a counter or behind a shut door
    return false;
  }
  void GiveUp() { mark=-1; Begin(EPromoterAct::Stand,Wait); }
  // The closest one on foot she sees ahead or hears, if she can walk there without going round a wall.
  int Notice(const Dock::FFloor& floor,const Dock::FFloor& mine,const Point* crew,const bool* prey,const bool* loud,int count) const {
    const auto& path=mine.Route(guard);
    int best=-1;
    for (int i=0;i<count;++i) {
      const int cell=CellAt(crew[i]);
      const double far=Gap(body,crew[i]);
      if (!prey[i] || !path.Valid(cell) || path.Distance[cell]>Dock::Manhattan(guard,cell)+1 || (best>=0 && far>=Gap(body,crew[best]))) continue;
      const double side=std::remainder(std::atan2(crew[i].y-body.y,crew[i].x-body.x)-heading,2*3.14159265358979);
      if ((loud[i] && far<=Ears) || (far<=Sight && std::abs(side)<=Cone && floor.Clear(guard,cell))) best=i;
    }
    return best;
  }
};
}
