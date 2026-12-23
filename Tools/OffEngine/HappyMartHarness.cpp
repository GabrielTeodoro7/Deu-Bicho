#include "HappyMart.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using M=HappyMart;
using A=M::Command;
static void walk(M& m,int dest) {
  for(int i=0;i<50;++i) {
    if (!m.State().Active(0)) return;
    auto p=m.State().Crew[0].cell;
    if (p==dest) return;
    Dock::FFloor floor;
    if(m.DoorClosed()) floor.ClosedDoor=M::Door;
    auto n=floor.Route(dest).Step(p);
    assert(n>=0);
    for(int d=0;d<4;++d) if(Dock::Neighbor(p,d)==n) {
      assert(m.Do(0,A(d),-1,EStealthMove::Crouch));m.Tick(1);break;
    }
  }
}
int main() {
  assert(!SelectRespawn({{1,true,false,true},{1,false,false,true}},1));
  assert(!SelectRespawn({{1,false,false,true},{1,false,false,true}},1));
  assert(!SelectRespawn({{0,false,false,true},{2,false,true,true},{3,false,false,false}},0));
  assert(SelectRespawn({{2,false,false,true},{5,false,false,true}},0,2)==5);
  Dock::FFloor floor;
  auto a=Dock::Index(5,5),b=Dock::Index(11,5);
  assert(floor.Hears(a,b,EStealthMove::Run,false));
  floor.ClosedDoor=M::Door;
  assert(!floor.Clear(a,b) && !floor.Hears(a,b,EStealthMove::Run,false));
  assert(!floor.Hears(Dock::Index(1,2),Dock::Index(5,2),EStealthMove::Run,false));
  M m,n;
  int victories=0, first=-1;
  for(unsigned seed=0;seed<256;seed++) {
    m.Start(seed,4);n.Start(seed,4);
    assert(m.State().Running() && m.Guard()==n.Guard());
    floor.ClosedDoor=m.DoorClosed()?M::Door:-1;
    const auto routes=floor.Route(M::Exit);
    assert(routes.Valid(m.Cage()) && routes.Valid(M::Switch) && routes.Valid(m.Spare()));
    for(int i=0;i<4;++i) {
      auto pos=m.State().Crew[i].cell;
      assert(routes.Valid(pos) && n.State().Crew[i].cell==pos);
      for(int j=0;j<i;++j) assert(pos!=m.State().Crew[j].cell);
    }
    m.Tick(10);
    for(int frame=0;frame<600;frame++) n.Tick(1./60);
    assert(n.Guard()==m.Guard() && n.Alert()==m.Alert());
    m.Start(seed,1);
    // No cheats or direct state edits. Security, food run, return to the dock.
    for(int p:{M::Security,Dock::Index(1,5),Dock::Index(3,10),Dock::Index(4,8),M::Exit}) {
      walk(m,p);
      if (!m.State().Active(0)) break;
      m.Do(0,A::Use);
    }
    m.Tick(3);
    if (m.State().Outcome==EEscape::Perfect) {
      if (!victories) first=int(seed);
      ++victories;
      assert(m.State().Evidence && m.State().TotalDelivered()>=7);
    }
  }
  // He sleeps for 20 s, then a blow always leaves 3 s to run.
  int blows=0;
  for(unsigned seed=0;seed<256;seed++) {
    m.Start(seed,1);
    const int lair=m.Guard();
    for(int t=0;t<400;++t) { m.Tick(.05); assert(m.Guard()==lair && m.State().Crew[0].state==ECrewStatus::Healthy); }
    int hurt=-1;
    for(int t=0;t<6000 && m.State().Running();++t) {
      m.Tick(.05);
      const auto s=m.State().Crew[0].state;
      if (hurt<0 && s==ECrewStatus::Wounded) { hurt=t; ++blows; }
      if (hurt>=0 && s!=ECrewStatus::Wounded) { assert(t-hurt>=60); break; }
    }
  }
  assert(blows>0);
  std::printf("256 solo routes, %d perfect, first seed %d\n",victories,first);
  assert(victories>0);
}
