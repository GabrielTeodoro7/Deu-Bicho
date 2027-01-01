#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O Manequim. Shop furniture for as long as anyone looks at it.
#include "Rules/Walker.h"

enum class EMannequinAct : uint8 { Away, Pose, Stalk, Loom, Strike, Gone };

namespace deubicho {
struct Mannequin : Walker {
  // Ticks of 50 ms: .3 s before it dares after a glance, 2.5 s breathing down a neck, .4 s until both hands land,
  // .8 s to finish the blow, 25 s out of the store.
  static constexpr int Bored=500,Settle=6,Looming=50,Windup=8,Follow=16,Absence=500,Poses=6,Scent=9;
  static constexpr double Pace=260,Near=150,Lost=210,Swing=220,Distance=800;
  static constexpr int Dock7=Dock::Drop;
  // Grocery shelf ends and the toy aisle.
  static constexpr int Spots[]={Dock::At(0,16,15),Dock::At(0,19,19),Dock::At(0,16,24),Dock::At(0,50,24),Dock::At(0,54,25),Dock::At(0,57,28)};
  EMannequinAct act=EMannequinAct::Away;
  int pose=0,timer=0,mark=-1,detour=0;
  bool fed=false;
  bool roams=false; // the real game: it is in the store every night, and comes back on whichever floor somebody is
  int bored=0;
  unsigned dice=1;

  bool Here() const { return act!=EMannequinAct::Away && act!=EMannequinAct::Gone; }
  void Begin(EMannequinAct next,int length) { act=next; timer=length; }
  void Arrive(unsigned seed) { dice=seed; Stand(Spots[Roll()%6]); }
  bool Tick(const Dock::FFloor& floor,bool watched,const Point* crew,const bool* prey,int count,int& victim) {
    if (act==EMannequinAct::Away) return false;
    if (act==EMannequinAct::Gone) {
      if (timer>0) --timer;
      else Return(floor,crew,count);
      return false;
    }
    if (watched) { bored=0; Freeze(); return false; }
    if (timer>0) --timer;
    Dock::FFloor mine=floor;
    mine.bTables=true;
    if (mine.ClosedDoor==guard) mine.ClosedDoor=-1; // shut on top of it: let it step out
    if (act==EMannequinAct::Pose || act==EMannequinAct::Strike) {
      if (timer>0) return false;
      if (fed) { fed=false; Begin(EMannequinAct::Gone,Absence); return false; }
      if (act==EMannequinAct::Strike) {
        act=EMannequinAct::Stalk;
        if (!Beside(mine,crew,prey,count,Swing)) return false;
        fed=true;
        victim=mark;
        Begin(EMannequinAct::Strike,Follow);
        return true;
      }
    }
    if (act==EMannequinAct::Loom) {
      if (!Beside(mine,crew,prey,count,Lost)) { act=EMannequinAct::Stalk; return false; }
      Turn(crew[mark]);
      if (!timer) Begin(EMannequinAct::Strike,Windup);
      return false;
    }
    mark=Quarry(mine,crew,prey,count);
    if (mark<0) { if (act==EMannequinAct::Stalk) Freeze(); if (roams && ++bored>Bored) { bored=0; Begin(EMannequinAct::Gone,Scent*20); } return false; } // nobody near: it goes and stands somewhere else
    bored=0;
    act=EMannequinAct::Stalk;
    if (Beside(mine,crew,prey,count,Near)) { Begin(EMannequinAct::Loom,Looming); return false; }
    const int goal=CellAt(crew[mark]);
    Point to=crew[mark];
    if (!Toward(mine,goal,to)) return false;
    // The floor can only shut one cell, and the service door may be using it: go round the dock on a second map.
    mine.ClosedDoor=Dock7;
    // Having set out that way it keeps to it for a second: two ways just as long had it rocking on the spot at 30,31.
    if (detour>0) --detour;
    if (detour>0 || !Wide(mine,body,to)) { if (!detour) detour=20; to=crew[mark]; Toward(mine,goal,to); }
    Advance(floor,to,Pace);
    return false;
  }

private:
  unsigned Roll() { return (dice=dice*1664525u+1013904223u)>>16; }
  // Seen: whatever it was doing never happened. Every freeze is a new pose, worse than the last.
  void Freeze() {
    if (act!=EMannequinAct::Pose) pose=(pose+1)%Poses;
    Begin(EMannequinAct::Pose,Settle);
  }
  void Stand(int cell) {
    const int side=Dock::FFloor().Tile(cell-1)=='#' ? 1 : -1; // back against the shelf
    guard=cell;
    body=Centre(cell);
    body.x-=side*45;
    Face(side>0 ? 0 : 3.14159265358979);
    pose=0; mark=-1; detour=0; fed=false;
    Begin(EMannequinAct::Pose,Settle);
  }
  void Return(const Dock::FFloor& floor,const Point* crew,int count) {
    if (roams && count>0) { // against a shelf or a wall some fifteen metres from one of them, where nobody is looking
      const int near4=CellAt(crew[Roll()%count]);
      if (near4<0) return;
      for (int t=0;t<12;++t) {
        const int cell=int(Roll()*65536u+Roll())%Dock::Count;
        if (cell<1 || Dock::Floor(cell)!=Dock::Floor(near4) || Dock::Outside(cell) || Dock::FFloor().Tile(cell)=='H' || !floor.Open(cell) || Dock::FFloor().Tile(cell-1)!='#') continue;
        if (Dock::Manhattan(cell,near4)>12) continue;
        bool hidden=true;
        for (int i=0;i<count;++i) hidden&=Gap(crew[i],Centre(cell))>=Distance && !floor.Clear(CellAt(crew[i]),cell);
        if (hidden) { Stand(cell); return; }
      }
      return;
    }
    const int cell=Spots[Roll()%6];
    for (int i=0;i<count;++i) if (Gap(crew[i],Centre(cell))<Distance || floor.Clear(CellAt(crew[i]),cell)) return;
    Stand(cell);
  }
  bool Beside(const Dock::FFloor& f,const Point* crew,const bool* prey,int count,double reach) const {
    return mark>=0 && mark<count && prey[mark] && Gap(body,crew[mark])<reach && CellAt(crew[mark])!=Dock7 && f.Clear(guard,CellAt(crew[mark]));
  }
  // The closest one on foot, by the way it really walks. The dock and the underside of a table are safe.
  int Quarry(const Dock::FFloor& f,const Point* crew,const bool* prey,int count) const {
    Dock::FFloor round=f;
    round.ClosedDoor=Dock7;
    const auto &path=f.Route(guard),&dock=round.Route(guard);
    int best=-1;
    for (int i=0;i<count;++i) {
      const int cell=CellAt(crew[i]);
      if (!prey[i] || cell==Dock7 || Dock::Floor(cell)!=Dock::Floor(guard) || !path.Valid(cell) || std::max(path.Distance[cell],dock.Distance[cell])>Scent) continue;
      if (best<0 || Gap(body,crew[i])<Gap(body,crew[best])) best=i;
    }
    return best;
  }
};
}
