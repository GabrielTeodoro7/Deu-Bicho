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
  auto a=Dock::At(0,23,1),b=Dock::At(0,23,8); // either side of the cold room's door
  assert(floor.Hears(a,b,EStealthMove::Run,false));
  floor.ClosedDoor=M::Door;
  assert(!floor.Clear(a,b) && !floor.Hears(a,b,EStealthMove::Run,false));
  assert(!floor.Hears(Dock::At(0,14,16),Dock::At(0,22,16),EStealthMove::Run,false));
  M m,n;
  for(unsigned seed=0;seed<256;seed++) {
    m.Start(seed,4);n.Start(seed,4);
    assert(m.State().Running() && m.Guard()==n.Guard());
    const auto routes=m.Map().Route(m.State().Crew[0].cell); // from where they start: the front bars itself the moment the shift opens, so nothing is reached from the car park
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
  { // food comes off a shelf you can actually touch
    for (int p=0;p<Dock::Count;++p) if (floor.Tile(p)=='L') assert((floor.Shelf(p)>=0) == (p!=M::Pallet));
    assert(floor.Shelf(Dock::At(0,9,7))==Dock::Right && floor.Shelf(Dock::At(0,2,14))==Dock::Down && floor.Shelf(M::Exit)<0);
    unsigned nights[2]={};
    for (unsigned seed=0;seed<256;++seed) {
      m.Start(seed,4);
      int value=0;
      for (int i=0;i<m.State().Loot.Count;++i) { value+=m.State().Loot.Items[i].Value; if (seed<2) nights[seed]=nights[seed]*31+m.State().Loot.Items[i].Cell; }
      assert(m.State().Loot.Count==24 && value>=m.State().Round.LootTarget);
    }
    assert(nights[0]!=nights[1]);
    m.Start(3,1);
    const int cell=m.State().Loot.Items[0].Cell;
    const auto c=M::Centre(cell),s=M::Spot(cell);
    m.Place(0,c.x,c.y,EStealthMove::Walk,false);
    m.Place(0,c.x-(s.x-c.x)*.8,c.y-(s.y-c.y)*.8,EStealthMove::Walk,false);
    assert(!m.Do(0,A::Use)); // same cell, back turned to the shelf
    m.Place(0,c.x,c.y,EStealthMove::Walk,false);
    assert(m.Do(0,A::Use));
  }
  // Caught: he carries the player there on foot. A fight or a cart gets them loose, never a teleport.
  int hauled=0,fought=0,dropped=0,climbed=0;
  for (unsigned seed=0;seed<256;++seed) for (int way=0;way<3;++way) {
    m.Start(seed,1);
    int t=0;
    while (++t<12000 && m.State().Running() && m.Cargo()<0) m.Tick(.05);
    if (m.Cargo()<0) continue;
    assert(m.Act()==EFiscalAct::Drag);
    auto was=m.Stands(0);
    if (way==1) { for (int k=0;k<14;++k) assert(m.Do(0,A::Self)); }
    if (way==2) assert(m.Trip());
    if (way) {
      assert(m.Cargo()<0 && m.State().Crew[0].state==ECrewStatus::Recovering && m.Act()==EFiscalAct::Recover);
      ++(way==1?fought:dropped);
      continue;
    }
    for (t=0;t<1600 && m.Cargo()>=0;++t) {
      const int from=m.Guard();
      m.Tick(.05);
      Dock::FFloor round=m.Map(); // he goes around the counters with somebody in tow as well, unless there is no way around
      round.bTables=true;
      climbed+=floor.Tile(from)!='H' && floor.Tile(m.Guard())=='H' && round.Route(Dock::Neighbor(m.Cage(),Dock::Down)).Valid(from);
      const auto now=m.Stands(0);
      assert(m.Cargo()<0 || Dock::Floor(from)!=Dock::Floor(m.Guard()) || std::hypot(now.x-was.x,now.y-was.y)<130);
      was=now;
    }
    if (!m.State().Running()) continue;
    assert(m.Cargo()<0 && m.State().Crew[0].cell==m.Cage());
    ++hauled;
  }
  std::printf("hauled %d to the cage, over a counter %d times\n",hauled,climbed);
  assert(hauled>0 && fought>0 && dropped>0 && !climbed);
  { // the night has hours, and he cleans up after you
    m.Start(5,1,{},4);
    n.Start(5,1);
    assert(m.State().Round.LootTarget==n.State().Round.LootTarget+6 && m.State().Loot.Count>n.State().Loot.Count);
    assert(M::Burden(0)==1 && M::Burden(12)*M::Pace(EStealthMove::Run)<300 && M::Burden(3)<1);
    // Every shift starts in the dark. Midnight only has something to put out if somebody lit the store.
    const auto sw=M::Centre(M::Switch);
    n.Start(5,1); assert(!n.State().Power.powered(M::C::Lights));
    const double hour=n.Length()/7; // midnight is one of them in
    n.Tick(hour+.3); assert(n.Call()==ECall::None);
    m.Start(5,1);
    const auto l=M::Centre(M::LockerAt[2].cell); m.Place(0,l.x,l.y,EStealthMove::Walk,false); assert(m.Do(0,A::Use)); // he comes to look by the van in the first minute
    m.Tick(60);
    assert(m.Do(0,A::Use));
    m.Place(0,sw.x,sw.y,EStealthMove::Walk,false);
    assert(m.Do(0,A::Use));
    m.Place(0,l.x,l.y,EStealthMove::Walk,false); assert(m.Do(0,A::Use));
    m.Tick(hour-61); assert(m.State().Power.powered(M::C::Lights) && m.Call()==ECall::None);
    m.Tick(1.3);  assert(!m.State().Power.powered(M::C::Lights) && m.Call()==ECall::Midnight && m.Hour()>=24);
    m.Tick(8);  assert(m.Call()==ECall::None);
    const auto at=M::Centre(Dock::At(0,24,14));
    m.Spill(at.x,at.y);
    m.Tick(3.9); assert(m.Call()==ECall::None);
    m.Tick(.2);  assert(m.Call()==ECall::Spill && m.CallCell()==Dock::At(0,24,14));
  }
  { // lockers: reachable, one each, blind to his eyes, not to a voice
    int safe=0,caught=0;
    for (int l=0;l<M::Lockers;++l) { assert(floor.Tile(M::LockerAt[l].cell)=='.'); assert(M::LockerNear(M::Centre(M::LockerAt[l].cell))==l); }
    for (unsigned seed=0;seed<64;++seed) for (int talk=0;talk<2;++talk) {
      m.Start(seed,2);
      const auto c=M::Centre(M::LockerAt[3].cell),far=m.Stands(1); // he goes back where he started: outside is barred, and beside the locker he would give it away
      m.Place(0,c.x,c.y,EStealthMove::Walk,false);
      m.Place(1,c.x,c.y,EStealthMove::Walk,false);
      assert(m.Do(0,A::Use) && m.Locker(0)==3 && m.Hidden(0) && !m.Do(1,A::Use) && !m.Place(0,c.x,c.y,EStealthMove::Walk,true));
      m.Place(1,far.x,far.y,EStealthMove::Walk,false);
      for (int t=0;t<9000 && m.State().Running() && m.State().Crew[0].state==ECrewStatus::Healthy;++t) {
        if (talk && t%20==0) m.Clatter(c.x,c.y);
        m.Tick(.05);
      }
      const bool hurt=m.State().Crew[0].state!=ECrewStatus::Healthy;
      if (talk) caught+=hurt; else safe+=!hurt;
      if (!hurt && m.State().Running()) assert(m.Do(0,A::Use) && m.Locker(0)<0 && !m.Hidden(0));
      if (hurt) assert(m.Locker(0)<0);
    }
    printf("armario: %d/64 a salvo calado, %d/64 pego falando\n",safe,caught);
    assert(safe==64 && caught>=60);
    // Lit after midnight, he gives it a minute, then walks over and kills the lights himself.
    int own=0;
    for (unsigned seed=0;seed<32;++seed) {
      m.Start(seed,1);
      const auto hide=[&] { const auto l=M::Centre(M::LockerAt[2].cell); m.Place(0,l.x,l.y,EStealthMove::Walk,false); assert(m.Do(0,A::Use)); };
      hide();
      m.Tick(m.Length()/7+4);
      assert(!m.State().Power.powered(M::C::Lights) && m.Do(0,A::Use));
      const auto g=M::Centre(M::Switch);
      m.Place(0,g.x,g.y,EStealthMove::Walk,false);
      if (!m.Do(0,A::Use) || !m.State().Power.powered(M::C::Lights)) continue; // he is standing in the doorway
      hide();
      for (int t=0;t<6000 && m.Call()!=ECall::Cut;++t) { m.Tick(.05); if (t<deubicho::ModeTable[1].power*20-10) assert(m.Call()!=ECall::Cut); }
      if (m.Call()==ECall::Cut) { assert(!m.State().Power.powered(M::C::Lights) && m.Guard()==M::Switch); ++own; }
    }
    printf("apagou a luz sozinho em %d/32\n",own);
    assert(own>=20);
  }
  int tidied=0;
  for (unsigned seed=0;seed<64;++seed) {
    m.Start(seed,1);
    const auto item=m.State().Loot.Items[0];
    const auto c=M::Centre(item.Cell);
    m.Place(0,c.x,c.y,EStealthMove::Walk,false);
    if (!m.Do(0,A::Use) || m.State().Bags[0].Carried!=item.Value) continue;
    const auto d=M::Centre(Dock::At(0,24,16));
    m.Place(0,d.x,d.y,EStealthMove::Walk,true);
    assert(m.Do(0,A::Release) && !m.State().Bags[0].Carried && m.State().Loot.Items[0].Cell==Dock::At(0,24,16));
    const auto away=M::Centre(M::Exit);
    m.Place(0,away.x,away.y,EStealthMove::Walk,true);
    for (int t=0;t<8000 && m.State().Running() && m.State().Loot.Items[0].Cell!=item.Id;++t) m.Tick(.05);
    if (m.State().Loot.Items[0].Cell==item.Id) { assert(m.Act()==EFiscalAct::Tidy); ++tidied; }
  }
  assert(tidied>0);
  // One good hiding place is safe. The same one three times is a mistake.
  int found[2]={};
  for (int often=1;often<=3;often+=2) for (unsigned seed=0;seed<128;++seed) {
    m.Start(seed,1);
    const int spot=Dock::At(0,15,17);
    const auto in=M::Centre(spot),out=M::Centre(Dock::At(0,14,17));
    for (int k=0;k<often;++k) { m.Place(0,out.x,out.y,EStealthMove::Crouch,true); m.Place(0,in.x,in.y,EStealthMove::Crouch,true); }
    assert(m.Hidden(0) && m.Stale(0)==(often==3));
    for (int t=0;t<9000 && m.State().Running() && m.State().Crew[0].state==ECrewStatus::Healthy;++t) { m.Tick(.05); m.Place(0,in.x,in.y,EStealthMove::Crouch,false); }
    found[often==3]+=m.State().Crew[0].state!=ECrewStatus::Healthy;
  }
  std::printf("hiding: found %d/128 in a fresh spot, %d/128 in a worn one\n",found[0],found[1]);
  assert(found[0]==0 && found[1]>=115);
  std::puts("mission rules ok");
}
