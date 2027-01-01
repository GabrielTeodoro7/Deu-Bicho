// DEU BICHO! — Gabriel Teodoro / GATEON Games
// How long the cage keeps somebody out of the game, and whether the crew gets anything done meanwhile.
#include "Crews.h"
#include <algorithm>
struct Report { std::vector<double> stays; double food=0; int again=0,left=0; };
static Report watch(Human human,int bots,int seeds,int night=1) {
  Report r;
  for (int seed=0;seed<seeds;++seed) {
    M m;
    m.Start(unsigned(seed),1+bots,{},night);
    Player player;
    player.luck=unsigned(seed)*7919u+13;
    B crew[4];
    for (int b=1;b<=bots;++b) crew[b].Start(b,K((seed+b*5)%6),unsigned(seed));
    int since[4]={},out[4]={-9999,-9999,-9999,-9999};
    for (int t=1;t<30000 && m.State().Running();++t) {
      if (human==Human::Idle || t%2) player.Turn(m,human,t); // half as fast as the simulated expert
      for (int b=1;b<=bots;++b) obey(m,b,crew[b].Think(m));
      m.Tick(.05);
      for (int i=0;i<=bots;++i) {
        const bool in=m.State().Caged(i);
        if (in && !since[i]) { since[i]=t; r.again+=t-out[i]<20*20; }
        if (!in && since[i]) { r.stays.push_back((t-since[i])*.05); since[i]=0; out[i]=t; }
      }
      if (t==20*300) r.food+=double(m.State().TotalDelivered())/seeds;
    }
    for (int i=0;i<=bots;++i) if (since[i]) ++r.left;
  }
  std::sort(r.stays.begin(),r.stays.end());
  return r;
}
// He looks in, he bangs on the bars, he never touches who is inside. And nobody is caught twice in his own room.
static void visits() {
  int taunts=0,slams=0,swept=0,towed=0;
  for (unsigned seed=0;seed<48;++seed) {
    M m;
    deubicho::Tuning quiet;
    quiet.events=false;
    m.Start(seed,2,quiet);
    auto& g=session(m);
    g.OnDowned(0);
    g.Connect(1,false);
    bool was=false,roomed=false;
    auto act=m.Act();
    double before=0;
    int idle=0;
    P spot=m.Body();
    for (int t=0;t<9000 && m.State().Running();++t) {
      const bool drag=m.Cargo()==0;
      m.Tick(.05);
      const bool in=m.State().Caged(0);
      if (in && !was) { ++(m.Swept(0) ? swept : towed); assert(m.Swept(0)==!drag); }
      if (in) {
        assert(g.Crew[0].state==S::Captured && !g.Crew[0].Fallen());
        if (const int push=m.Tricks().Next(0,seed*31u+unsigned(t)*7919u); push>=0 && Dock::Manhattan(m.Guard(),m.Cage())>8) m.Do(0,A::Trick,push);
        if (Dock::FFloor::Den(m.Guard())) assert(!m.Do(0,A::Self) && !m.Do(0,A::Trick,deubicho::CageTricks::Pack(ECageTrick::Hinge)));
        if (m.Act()==EFiscalAct::Slam && act!=EFiscalAct::Slam) ++slams;
        if (Dock::FFloor::Den(m.Guard()) && !roomed) assert(m.Picking(0)<=before/2+1e-9); // paws off, half of it gone
        if (m.Act()==EFiscalAct::Taunt || m.Act()==EFiscalAct::Slam) assert(m.Guard()==Dock::Neighbor(m.Cage(),Dock::Down));
        if (m.Act()==EFiscalAct::Taunt && act!=EFiscalAct::Taunt) { ++taunts; }
      }
      before=m.Picking(0);
      roomed=Dock::FFloor::Den(m.Guard());
      if (was && !in && m.State().Running()) { // out, and left alone for the way to the door
        const int blows=int(g.Crew[0].state);
        for (int k=0;k<20*8 && Dock::FFloor::Den(g.Crew[0].cell);++k) { m.Tick(.05); assert(!g.Crew[0].Fallen() && !m.State().Caged(0) && m.Cargo()!=0); }
        assert(blows==int(S::Recovering) && m.Shaken(0)>30);
        g.OnDowned(0);
      }
      // Walking and getting nowhere for ten seconds never happens.
      if (std::hypot(spot.x-m.Body().x,spot.y-m.Body().y)>30 || m.Act()!=EFiscalAct::Roam || t<420) { spot=m.Body(); idle=0; } else assert(++idle<200);
      was=m.State().Caged(0);
      act=m.Act();
    }
  }
  std::printf("in the cage: %d towed, %d collected, %d visits, %d slams on the bars, nobody hurt inside\n",towed,swept,taunts,slams);
  assert(towed>10 && swept>10 && taunts>towed && slams>3);
  // The cast: a little help each, and the same raccoon without a name.
  M m;
  m.Start(3,4);
  assert(m.Gait(0)==1);
  for (int i=0;i<4;++i) m.Cast(i,i);
  m.Cast(-1,2); m.Cast(9,2);
  for (int i=0;i<4;++i) assert(m.Gait(i)==1);
  session(m).Bags[0].bCarryingHeavy=session(m).Bags[1].bCarryingHeavy=true;
  session(m).Bags[1].Carried=session(m).Bags[2].Carried=8;
  assert(m.Gait(0)>1.09 && m.Gait(1)>1.05 && m.Gait(1)<1.15 && m.Gait(2)==1);
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  visits();
  for (const auto& [name,human,bots]:{std::tuple{"slow player, 2 bots",Human::Plays,2},{"idle player, 2 bots",Human::Idle,2},{"slow player, 1 bot",Human::Plays,1},{"slow player, alone",Human::Plays,0}}) {
    const auto r=watch(human,bots,192);
    const auto at=[&](double q) { return r.stays.empty() ? 0 : r.stays[std::size_t(q*double(r.stays.size()-1))]; };
    std::printf("%-20s %3d stays, median %4.1f s, nine in ten under %4.1f s, back inside within 20 s %d, still inside at the end %d, food after 5 min %.1f\n",name,int(r.stays.size()),at(.5),at(.9),r.again,r.left,r.food);
    assert(r.stays.size()>20 && at(.5)<=(bots>1 ? 26 : bots ? 32 : 50) && at(.9)<=(bots ? 60 : 90));
    if (human!=Human::Idle) assert(r.again*20<=int(r.stays.size())); // the idle one never leaves the room he was freed in
    if (bots) assert(r.food>=(human==Human::Idle ? 3 : 4));
  }
}
