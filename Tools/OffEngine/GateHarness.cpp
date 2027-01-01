// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The car park before the night, and the three doors that lock behind everybody.
#include "Crews.h"
using G=M::EGate;
using Dock::EFront;
static M lobby(unsigned seed,int crew) { deubicho::Tuning t; t.lobby=true; M m; m.Start(seed,crew,t); return m; }
static void stand(M& m,int i,int cell) { const P c=M::Centre(cell); m.Place(i,c.x,c.y,EStealthMove::Walk,false); }
static bool anyOut(const M& m) { for (int i=0;i<m.State().Humans;++i) if (Dock::Outside(m.State().Crew[i].cell)) return true; return false; }
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  const int spot=Dock::At(0,29,Dock::Front),in=Dock::At(0,29,Dock::Front-2);
  // The drawing: shut, no way between inside and outside. In the middle, only the middle. Nobody is left in a pocket either way.
  Dock::FFloor open,shut,middle;
  shut.Doors=EFront::Shut; middle.Doors=EFront::Middle;
  int doorways=0;
  for (int c=0;c<Dock::Count;++c) if (open.Open(c)) {
    assert(shut.Route(M::Drop).Valid(c)!=Dock::Outside(c) && shut.Route(M::Exit).Valid(c)==Dock::Outside(c));
    assert(middle.Route(M::Exit).Valid(c) && middle.Route(M::Drop).Valid(c));
    for (int d=0;d<4;++d) if (const int n=Dock::Neighbor(c,d); open.Pass(c,n) && Dock::Outside(c)!=Dock::Outside(n)) {
      ++doorways;
      assert(!shut.Pass(c,n) && !shut.Pass(n,c) && !shut.Clear(c,n) && middle.Pass(c,n)==Dock::Middle(c));
    }
  }
  assert(doorways==16); // eight cells wide in three doors, both ways
  const int out=middle.Route(M::Exit).Distance[M::Drop];
  // Every seed, one and four: gathered, in, locked, and the way out opens for whoever did the job.
  int longest=0;
  for (unsigned seed=0;seed<256;++seed) for (int crew:{1,2,4}) {
    M m=lobby(seed,crew);
    B bots[4]; for (int b=1;b<crew;++b) bots[b].Start(b,K((seed+unsigned(b))%6),seed);
    assert(!m.Begun() && m.Gate()==G::Gather);
    for (int i=0;i<crew;++i) assert(Dock::Outside(m.State().Crew[i].cell) && m.State().Crew[i].cell!=m.Guard());
    const int lair=m.Guard();
    const double hour=m.Hour();
    for (int t=0;t<600;++t) { for (int b=1;b<crew;++b) obey(m,b,bots[b].Think(m)); m.Tick(.05); if (t<20) assert(!m.Do(0,A::Use)); }
    assert(m.Gate()==G::Gather && m.Missing()==1 && m.Hour()==hour && m.Guard()==lair && m.Alert()==EFiscalState::Patrol); // half a minute and still waiting for the player
    stand(m,0,spot);
    int t=0;
    bool counted=false;
    for (;t<1200 && m.Gate()!=G::Shut;++t) {
      if (m.Gate()==G::Enter) { assert(m.Map().Doors==EFront::Middle); if (m.State().Crew[0].cell==spot) stand(m,0,Dock::At(0,29,Dock::Front-1)); else stand(m,0,in); }
      for (int b=1;b<crew;++b) obey(m,b,bots[b].Think(m));
      counted|=m.Counting();
      m.Tick(.05);
    }
    longest=std::max(longest,t);
    assert(counted && m.Begun() && m.Gate()==G::Shut && m.Map().Doors==EFront::Shut && !m.Missing() && !anyOut(m));
    const auto& way=m.Map().Route(M::Drop);
    assert(way.Valid(m.Guard()) && !way.Valid(M::Exit));
    for (int i=0;i<m.State().Loot.Count;++i) assert(way.Valid(m.State().Loot.Items[i].Cell));
    for (int c:{M::Switch,M::Security,M::Card,M::Panel,M::Breaker,m.Cage()}) assert(way.Valid(c));
    // Leaning on the locked door from inside does nothing, whatever the position says.
    stand(m,0,Dock::At(0,29,Dock::Front-1)); stand(m,0,spot);
    assert(!Dock::Outside(m.State().Crew[0].cell));
    auto& g=session(m);
    g.Evidence=true; m.Tick(.05); assert(m.Gate()==G::Shut);
    g.Gift(g.Round.LootTarget); m.Tick(.05);
    assert(m.Gate()==G::Leave && m.Map().Doors==EFront::Middle && m.Map().Route(M::Exit).Distance[M::Drop]==out);
    g.Bags[0].Delivered=0; g.Round.bExitOpen=false; m.Tick(.05); assert(m.Gate()==G::Leave); // food taken back does not shut anybody out
  }
  // Somebody asleep: after a minute the other three go in, the clock starts, and the door waits for him. He is never moved.
  M m=lobby(3,4);
  const int bed=m.State().Crew[3].cell;
  for (int i=0;i<3;++i) stand(m,i,spot);
  for (int t=0;t<M::Patience-2;++t) m.Tick(.05);
  assert(m.Gate()==G::Gather && m.Missing()==1 && m.GateLeft()<1);
  for (int t=0;t<M::Count3+4;++t) m.Tick(.05);
  assert(m.Gate()==G::Enter && !m.Begun());
  for (int i=0;i<3;++i) stand(m,i,in);
  m.Tick(.1);
  assert(m.Begun() && m.Gate()==G::Enter && m.State().Crew[3].cell==bed && m.Missing()==1);
  m.Tick(20); assert(m.Gate()==G::Enter && m.State().Crew[3].cell==bed);
  stand(m,3,in); m.Tick(.1); assert(m.Gate()==G::Shut);
  // Two missing is not one asleep, and a dropped connection holds nobody.
  m=lobby(4,4);
  stand(m,0,spot); stand(m,1,spot);
  m.Tick(90); assert(m.Gate()==G::Gather && m.Missing()==2);
  m.Connect(2,false); m.Connect(3,false); m.Tick(4);
  assert(m.Gate()==G::Enter);
  stand(m,0,in); stand(m,1,in); m.Tick(20);
  assert(m.Begun() && m.Gate()==G::Shut && !anyOut(m));
  std::printf("gate: 768 nights gathered, locked and opened again, slowest %.1f s from the last one arriving; van %d steps from the middle door\n",longest*.05,out);
}
