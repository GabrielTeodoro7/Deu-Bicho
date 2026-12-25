#include "HappyMart.h"
#include <cassert>
#include <cstdio>
#include <random>

using M=deubicho::HappyMart;
using A=M::Command;
using S=ECrewStatus;

static void check(const M& m) {
  const FHeistSession& g=m.State();
  int bags[4]={},delivered=0;
  for (int i=0;i<g.Loot.Count;i++) {
    const auto& item=g.Loot.Items[i];
    assert(g.Loot.Find(item.Id)==i);
    if (item.State==ELootState::World) {
      assert(item.Owner==-1 && Dock::FFloor{}.Open(item.Cell));
    } else {
      assert(item.Cell==-1);
      if (item.State==ELootState::Carried) {
        assert(g.Valid(item.Owner));
        bags[item.Owner]+=item.Value;
      } else {
        assert(item.Owner==-1);
        delivered+=item.Value;
      }
    }
  }
  assert(delivered==g.TotalDelivered());
  for (int i=0;i<g.Humans;i++) {
    const auto& t=g.Crew[i];
    assert(Dock::FFloor{}.Open(t.cell) && t.stamina.energy()>=0 && t.stamina.energy()<=100);
    assert(bags[i]==g.Bags[i].Carried);
    if (t.state==S::Dead || (t.state==S::Captured && m.Cargo()!=i)) assert(!bags[i]); // what he drags keeps the pack until the cage, see Jail
    assert(t.state!=S::Dead); // there is a cage in this store
    assert((t.state==S::Carried)==(t.carrier>=0));
    if (t.carrier>=0) {
      assert(g.Passenger(t.carrier)==i && g.Crew[t.carrier].Standing());
      assert(g.Crew[t.carrier].cell==t.cell && t.helper<0);
    }
    if (t.helper>=0) {
      assert(t.helper!=i && g.Crew[t.helper].Standing() && g.Crew[t.helper].online);
      assert(t.Fallen() || t.state==S::Captured);
    }
  }
}
int main() {
  M m;
  std::mt19937 r(722);
  int checks=0;
  for (int seed=0;seed<64;seed++) {
    m.Start(seed,4);
    for(int j=0;j<1200 && m.State().Running();j++) {
      const int i=r()%4;
      if (r()%65==0) m.Connect(i,!m.State().Crew[i].online);
      if (r()%2) m.Do(i,A(r()%4),-1,EStealthMove(r()%3));
      else m.Do(i,A(4+r()%11),int(r()%6)-1);
      m.Tick(.15);
      check(m);
      ++checks;
    }
    m.Tick(901);
    assert(!m.State().Running());
    check(m);
    const auto score=m.State().Score;
    assert(!m.Do(0,A::Use));
    m.Tick(10);
    assert(m.State().Score==score);
  }
  // Race two use commands against the switch on one server step.
  bool contested=false;
  for (int seed=0;seed<64 && !contested;seed++) {
    m.Start(seed,2);
    const auto path=m.Map().Route(M::Switch);
    for(int j=0;j<400 && m.State().Running();j++) {
      for(int i=0;i<2;i++) {
        int p=m.State().Crew[i].cell;
        if (p==M::Switch) continue;
        if (Dock::Floor(path.Step(p))!=Dock::Floor(p)) m.Do(i,A::Climb);
        else for(int d=0;d<4;d++) if (Dock::Neighbor(p,d)==path.Step(p))
          m.Do(i,A(d),-1,EStealthMove::Crouch);
      }
      if (m.State().Crew[0].cell==M::Switch && m.State().Crew[1].cell==M::Switch &&
          m.State().Free(0) && m.State().Free(1) && m.Do(0,A::Use)) {
        assert(!m.Do(1,A::Use));
        assert(m.State().Power.powered(M::C::Lights));
        contested=true;
        break;
      }
      m.Tick(1);
    }
  }
  assert(contested);
  std::printf("%d snapshots, 64 bounded missions, switch race OK\n",checks);
}
