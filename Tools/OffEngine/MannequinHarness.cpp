#include "HeistRules.h"
#include "Rules/Mannequin.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using M=Mannequin;
using A=EMannequinAct;
static bool Allowed(int cell) {
  Dock::FFloor f;
  f.bTables=true;
  return f.Open(cell) && cell!=M::Dock7;
}
// One tick with every promise checked.
struct Trial {
  M m;
  Dock::FFloor floor;
  int looming=0,windup=0,hits=0,still=0;
  bool Step(bool watched,const Point* crew,const bool* prey,int count,int& victim) {
    const M was=m;
    const bool hit=m.Tick(floor,watched,crew,prey,count,victim);
    const double moved=M::Gap(was.body,m.body);
    if (was.Here()) {
      assert(moved<=M::Pace*M::Step+1e-9);
      if (watched) assert(was.body.x==m.body.x && was.body.y==m.body.y && was.heading==m.heading && !hit && m.act==A::Pose);
      if (watched && was.act!=A::Pose) assert(m.pose!=was.pose);
      if (was.act==A::Loom || was.act==A::Strike) assert(moved==0);
    }
    assert(m.pose>=0 && m.pose<6 && Allowed(M::CellAt(m.body)) && m.guard==M::CellAt(m.body));
    for (int k=0;k<4;++k) assert(M::CellAt({m.body.x+(k%2?30:-30),m.body.y+(k/2?30:-30)})<0 || Dock::FFloor().Open(M::CellAt({m.body.x+(k%2?30:-30),m.body.y+(k/2?30:-30)})));
    if (was.guard!=floor.ClosedDoor) assert(m.guard!=floor.ClosedDoor);
    if (hit) { assert(looming==M::Looming && windup==M::Windup && victim>=0 && victim<count && prey[victim]); ++hits; }
    if (m.act==A::Loom) looming=was.act==A::Loom ? looming+1 : 1;
    else if (m.act!=A::Strike) looming=0;
    windup=m.act==A::Strike ? windup+1 : 0;
    still=m.act==A::Stalk && moved<.5 ? still+1 : 0;
    assert(still<40); // hunting and going nowhere for two seconds
    return hit;
  }
};
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  int hunts=0,slowest=0,ignored=0,returns=0;
  // Someone who never looks, on every cell, from every other cell, with the service door open and shut.
  for (int door : {-1,Dock::At(0,16,22)}) for (int from=Dock::At(0,0,13);from<Dock::At(0,0,43);++from) for (int cell=0;cell<Dock::Count;++cell) {
    if (Dock::Manhattan(from,cell)>11 || !Allowed(from) || !Dock::FFloor().Open(cell) || from==door || cell==door || (from*7+cell)%31) continue;
    Trial t;
    t.floor.ClosedDoor=door;
    Dock::FFloor tables=t.floor;
    tables.bTables=true;
    t.m.Arrive(1);
    t.m.guard=from;
    t.m.body=M::Centre(from);
    const Point crew[]={{M::Centre(cell).x+(cell%7-3)*28,M::Centre(cell).y+(cell%5-2)*42}};
    const bool prey[]={true};
    const auto path=tables.Route(from);
    tables.ClosedDoor=M::Dock7;
    const auto round=tables.Route(from); // it never crosses the dock
    const bool fair=Allowed(cell) && path.Valid(cell) && std::max(path.Distance[cell],round.Distance[cell])<=M::Scent;
    int victim=-1,n=0;
    const int most=fair ? 400 : 20;
    while (n<most && !t.Step(false,crew,prey,1,victim)) ++n;
    assert((n<most)==fair);
    if (!fair) { assert(t.m.body.x==M::Centre(from).x && t.m.body.y==M::Centre(from).y); ++ignored; continue; }
    ++hunts;
    slowest=std::max(slowest,n);
    if (hunts%20) continue;
    // Gone for 25 s, back somewhere far and out of sight.
    int away=0;
    while (t.m.Here()) t.Step(false,crew,prey,1,victim);
    while (!t.m.Here()) { t.Step(true,crew,prey,1,victim); assert(++away<700); }
    assert(away>=M::Absence && M::Gap(t.m.body,crew[0])>700 && !t.floor.Clear(M::CellAt(crew[0]),t.m.guard) && t.m.pose==0);
    ++returns;
  }
  std::printf("mannequin: %d hunts all land, slowest %.2f s, %d out of reach never move it, %d returns\n",hunts,slowest*.05,ignored,returns);
  // One glance every two seconds is enough to live, with it standing right there.
  int closest=9999;
  for (int cell=0;cell<Dock::Count;++cell) {
    if (!Allowed(cell) || cell%7) continue;
    Trial t;
    const Point crew[]={M::Centre(cell)};
    const bool prey[]={true};
    int victim=-1;
    for (unsigned seed=0;seed<2;++seed) {
      t.m.Arrive(seed);
      for (int n=0;n<1200;++n) { assert(!t.Step(n%40==39,crew,prey,1,victim)); closest=std::min(closest,int(M::Gap(t.m.body,crew[0]))); }
    }
  }
  std::printf("mannequin: a glance every 2 s survives 1 min everywhere, closest %d cm\n",closest);
  // Four people wandering, looking at random, for ten minutes a night. Played twice, it must be the same night.
  int blows=0,poses=0;
  for (unsigned night=0;night<12;++night) {
    double sum[2]={0,0};
    for (int run=0;run<2;++run) {
      unsigned dice=night*977+5;
      const auto roll=[&dice](unsigned n) { dice=dice*1103515245u+12345u; return (dice>>16)%n; };
      Trial t;
      t.m.Arrive(night);
      Point crew[4],goal[4];
      bool prey[4]={true,true,true,true};
      for (int i=0;i<4;++i) crew[i]=goal[i]=M::Centre(i<2 ? Dock::At(0,16+4*i,22) : Dock::At(0,48+3*(i-2),30));
      bool watched=false;
      for (int n=0;n<12000;++n) {
        if (n%900==0) { const int door=Dock::At(0,16,22); t.floor.ClosedDoor=roll(2) ? door : -1; for (int i=0;i<4;++i) if (M::CellAt(crew[i])==door || M::CellAt(goal[i])==door) t.floor.ClosedDoor=-1; }
        for (int i=0;i<4;++i) {
          if (roll(200)==0) prey[i]=!prey[i] || roll(3);
          const double left=M::Gap(crew[i],goal[i]);
          if (left>9) { crew[i].x+=(goal[i].x-crew[i].x)*9/left; crew[i].y+=(goal[i].y-crew[i].y)*9/left; continue; }
          crew[i]=goal[i];
          if (roll(30)) continue;
          const int next=Dock::Neighbor(M::CellAt(crew[i]),int(roll(4)));
          if (t.floor.Open(next) && Dock::In(Dock::Named(i<2 ? "Mercearia" : "Brinquedos"),next)) // they shop where it lives: the store is too big to meet by chance
            goal[i]=M::Centre(next);
        }
        if (roll(watched ? 25 : 70)==0) watched=!watched;
        int victim=-1;
        const int pose=t.m.pose;
        if (t.Step(watched,crew,prey,4,victim)) prey[victim]=false;
        poses+=t.m.pose!=pose;
        sum[run]+=t.m.body.x*3+t.m.body.y+t.m.heading+int(t.m.act)*7;
      }
      blows+=t.hits;
    }
    assert(sum[0]==sum[1]);
  }
  std::printf("mannequin: 12 nights of 10 min, %d blows, %d pose changes, same night twice\n",blows/2,poses/2);
  assert(blows>24);
}
