#include "HappyMart.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using M=HappyMart;
using A=M::Command;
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
  { // carts trip him, but not forever, and a wind-up in progress is cancelled
    M m; m.Start(5,1);
    assert(!m.Trip());
    m.Tick(20.1);
    assert(m.Trip() && m.Act()==EFiscalAct::Recover && !m.Trip());
    const auto fell=m.Body();
    m.Tick(1.9);
    assert(m.Body().x==fell.x && m.Body().y==fell.y);
    m.Tick(14);
    assert(m.Trip());
    assert(m.Toss(0) && m.Toss(0) && !m.Toss(0) && !m.Toss(7));
  }
  std::puts("mission rules ok");
}
