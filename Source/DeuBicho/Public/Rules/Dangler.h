#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O Pendurado. He lives on the ceiling and never sets foot on the floor. He wants whoever is most alone.
#include "Rules/Walker.h"

enum class EDanglerAct : uint8 { Away, Perch, Crawl, Lower, Snatch, Flee };

namespace deubicho {
struct Dangler : Walker {
  // Ticks of 50 ms: 9 s still, 3.5 s coming down, 1.2 s with his hands full, 15 s away, 20 s at most after somebody, .4 s of light in the face.
  static constexpr int Rest=180,Drop=70,Grab=24,Escape=300,Hunt=400,Dazzle=8,Nests=5;
  static constexpr double Pace=125,Dash=430,Sight=2200,Reach=100;
  static constexpr int Spots[Nests]={Dock::At(0,53,14),Dock::At(0,6,26),Dock::At(0,17,22),Dock::At(0,50,28),Dock::At(0,30,31)}; // all on the shop floor: he does not take ladders;
  EDanglerAct act=EDanglerAct::Away;
  int timer=0,mark=-1,glare=0,spot=0;
  Point nest;

  bool Here() const { return act!=EDanglerAct::Away; }
  double Down() const { return act==EDanglerAct::Lower ? 1-double(timer)/Drop : act==EDanglerAct::Snatch ? double(timer)/Grab : 0; }
  void Begin(EDanglerAct next,int length) { act=next; timer=length; }
  void Arrive(unsigned seed) {
    *this=Dangler{};
    body=nest=Centre(Spots[seed%Nests]);
    guard=CellAt(body);
    spot=int(seed%Nests);
    Begin(EDanglerAct::Perch,Rest);
  }
  // prey: on foot, in the open. lit: somebody is looking straight at him with enough light. True on the tick he grabs, and taken is who.
  bool Tick(const Point* crew,const bool* prey,bool lit,int count,int& taken) {
    if (!Here()) return false;
    if (timer>0) --timer;
    glare=lit ? glare+1 : 0;
    if (glare>=Dazzle && act!=EDanglerAct::Flee && act!=EDanglerAct::Snatch) { Run(crew,count); return false; }
    if (act==EDanglerAct::Snatch) { if (!timer) Run(crew,count); return false; }
    if (act==EDanglerAct::Flee) { Creep(nest,Dash); if (!timer) Begin(EDanglerAct::Perch,Rest); return false; }
    if (act==EDanglerAct::Perch) {
      if (timer) return false;
      mark=Loneliest(crew,prey,count);
      if (mark<0) { spot=(spot+1)%Nests; nest=Centre(Spots[spot]); Begin(EDanglerAct::Flee,Rest); } else // nobody below: tries another corner
      Begin(EDanglerAct::Crawl,Hunt);
      return false;
    }
    if (act==EDanglerAct::Crawl) {
      if (!timer || mark>=count || !prey[mark] || Gap(body,crew[mark])>1e5) { Begin(EDanglerAct::Perch,Rest); return false; }
      if (Gap(body,crew[mark])<25) Begin(EDanglerAct::Lower,Drop); else Creep(crew[mark],Pace);
      return false;
    }
    if (timer) return false; // on his way down, slowly enough to hear
    int near=-1;
    for (int i=0;i<count;++i) if (prey[i] && Gap(body,crew[i])<Reach && (near<0 || Gap(body,crew[i])<Gap(body,crew[near]))) near=i;
    if (near<0) { Begin(EDanglerAct::Perch,Rest); return false; }
    taken=mark=near;
    Begin(EDanglerAct::Snatch,Grab);
    return true;
  }

private:
  void Creep(Point to,double pace) { // walls and shelves are nothing to him
    const double left=Gap(body,to),go=std::min(left,pace*Step);
    if (left<1) return;
    Turn(to);
    body.x+=(to.x-body.x)*go/left; body.y+=(to.y-body.y)*go/left;
    guard=CellAt(body);
  }
  void Run(const Point* crew,int count) { // the nest farthest from everybody
    double best=-1;
    for (int c : Spots) {
      double near=1e9;
      for (int i=0;i<count;++i) near=std::min(near,Gap(Centre(c),crew[i]));
      if (near>best) { best=near; nest=Centre(c); }
    }
    glare=0; mark=-1;
    Begin(EDanglerAct::Flee,Escape);
  }
  int Loneliest(const Point* crew,const bool* prey,int count) const {
    int who=-1;
    double most=-1;
    for (int i=0;i<count;++i) if (prey[i] && Gap(body,crew[i])<Sight) {
      double mate=1e6;
      for (int j=0;j<count;++j) if (j!=i) mate=std::min(mate,Gap(crew[i],crew[j]));
      if (mate>most) { most=mate; who=i; }
    }
    return who;
  }
};
}
