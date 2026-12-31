#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include "DockFloor.h"
#include <algorithm>
#include <cmath>
namespace deubicho {
struct Point { double x=0,y=0; }; // cm, origin at the centre of cell 0
// A big body that walks the store on foot. Shared by every monster.
struct Walker {
  static constexpr double Step=.05;
  Point body;
  double heading=1.5707963267948966; // radians, 0 = +x, facing the shop floor
  int guard=0,facing=Dock::Down;     // cell and side, for the sense checks
  static constexpr int Climbing=70;  // 3.5 s of heavy boots on a ladder: time to get away from the top of it
  int climb=0;
  static Point Centre(int c) { return {double(c%Dock::Width)*Dock::CellCm,double(c/Dock::Width)*Dock::CellCm}; }
  static int CellAt(Point p) {
    const int x=int(std::floor(p.x/Dock::CellCm+.5)),y=int(std::floor(p.y/Dock::CellCm+.5));
    return Dock::Index(x,y);
  }
  static double Gap(Point a,Point b) { return std::hypot(a.x-b.x,a.y-b.y)+(Dock::RuleFloor(a.y)==Dock::RuleFloor(b.y) ? 0 : 1e5); } // nothing reaches through a ceiling
  void Turn(Point to,double most=.3) {
    const double want=std::atan2(to.y-body.y,to.x-body.x);
    Face(heading+std::clamp(std::remainder(want-heading,2*3.14159265358979),-most,most));
  }
  void Face(double angle) {
    heading=angle;
    const double c=std::cos(heading),s=std::sin(heading);
    facing=std::abs(c)>=std::abs(s) ? (c<0?Dock::Left:Dock::Right) : (s<0?Dock::Up:Dock::Down);
  }
  // Straight line with room for his shoulders.
  static bool Wide(const Dock::FFloor& f,Point a,Point b) {
    if (Gap(a,b)>2400) return false; // no aisle is worth measuring farther than this
    const int n=1+int(Gap(a,b)/20);
    int was[4]={-1,-1,-1,-1};
    for (int i=0;i<=n;++i) {
      const double x=a.x+(b.x-a.x)*i/n,y=a.y+(b.y-a.y)*i/n;
      int here[4];
      for (int k=0;k<4;++k) here[k]=CellAt({x+(k%2?42:-42),y+(k/2?42:-42)});
      if (i && std::equal(here,here+4,was)) continue; // same four cells as the step before
      for (int k=0;k<4;++k) {
        const int c=here[k];
        if (!f.Open(c) || (i && f.Barred(was[k],c)) || (k && f.Barred(was[k-1],c)) || (k>1 && f.Barred(was[k-2],c))) return false;
        was[k]=c;
      }
    }
    return true;
  }
  // Turns a far goal into the farthest point he can walk to in a straight line.
  bool Toward(const Dock::FFloor& f,int cell,Point& to) const {
    if (guard==cell || Wide(f,body,to)) return true;
    const auto& path=f.Route(cell);
    if (!path.Valid(guard)) return false;
    int n=path.Step(guard);
    if (Dock::Floor(n)!=Dock::Floor(guard)) { to=Centre(Gap(body,Centre(guard))>8 ? guard : n); return true; } // to the foot of the ladder, then up
    to=Wide(f,body,Centre(n)) ? Centre(n) : Centre(guard);
    if (Gap(body,to)<1) to=Centre(n);
    while (n!=cell && Wide(f,body,Centre(path.Step(n)))) to=Centre(n=path.Step(n));
    return true;
  }
  // Stuck against something: the open cell next to him that is nearest the goal, not the one he was walking into. -1 for none.
  static int Aside(const Dock::FFloor& f,const Dock::FRoute& path,int from) {
    const int ahead=path.Step(from);
    int best=-1;
    for (int d=0;d<4;++d) {
      const int n=Dock::Neighbor(from,d);
      if (n==ahead || !f.Pass(from,n) || !path.Valid(n)) continue;
      if (best<0 || path.Distance[n]<path.Distance[best]) best=n;
    }
    return best;
  }
  void Advance(const Dock::FFloor& floor,Point to,double pace) {
    if (const int c=CellAt(to); Dock::Floor(c)!=Dock::Floor(guard)) {
      if (++climb>=Climbing) { climb=0; body=to; guard=c; }
      return;
    }
    climb=0;
    const double left=Gap(body,to);
    Turn(to);
    const double ahead=std::cos(std::atan2(to.y-body.y,to.x-body.x)-heading);
    const double go=std::min(left,pace*Step*std::max(.2,ahead));
    if (left>0) { body.x+=(to.x-body.x)*go/left; body.y+=(to.y-body.y)*go/left; }
    if (floor.Open(CellAt(body))) guard=CellAt(body);
  }
};
}
