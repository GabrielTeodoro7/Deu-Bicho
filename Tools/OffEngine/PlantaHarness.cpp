// DEU BICHO! — Gabriel Teodoro / GATEON Games
// This plan in particular: nobody trapped, more than one way everywhere it matters, ladders both ways, and the three ways to open the cage.
#include "Crews.h"
#include <ctime>
using namespace Dock;
using H=deubicho::HappyMart;
struct Fiscal : deubicho::Walker { using Walker::Gap; };
static void stand(M& m,int i,int cell) { const P c=M::Centre(cell); m.Place(i,c.x,c.y,EStealthMove::Crouch,false); }
// Paths that share no cell between the two ends: one flow unit for each cell.
static int separate(const FFloor& f,int from,int to) {
  std::vector<int> into(Count,-1),out(Count,-1); // the path through each cell: where it came from, where it goes
  int found=0;
  for (;;++found) {
    std::vector<int> came(2*Count,-1),queue{2*from+1}; // 2c: arriving at c, 2c+1: leaving it
    came[2*from+1]=2*from+1;
    for (std::size_t i=0;i<queue.size() && came[2*to]<0;++i) {
      const int s=queue[i],c=s/2;
      const auto go=[&](int n) { if (came[n]<0) { came[n]=s; queue.push_back(n); } };
      if (s%2) {
        for (const short* n=FFloor::Ways(c).to;*n>=0;++n) if (f.Step(c,*n) && out[c]!=*n && *n!=from) go(2**n);
        if (out[c]>=0) go(2*c); // undo its passage
      } else {
        if (out[c]<0) go(2*c+1);
        if (into[c]>=0 && into[c]!=from) go(2*into[c]+1);
      }
    }
    if (came[2*to]<0) return found;
    std::vector<int> back{2*to};
    while (back.back()!=2*from+1) back.push_back(came[back.back()]);
    std::vector<std::pair<int,int>> add,undo;
    for (std::size_t i=back.size()-1;i>0;--i) {
      const int a=back[i],b=back[i-1];
      if (a/2==b/2) continue;
      if (a%2) add.push_back({a/2,b/2}); else undo.push_back({b/2,a/2});
    }
    for (auto [a,b]:undo) { out[a]=-1; into[b]=-1; }
    for (auto [a,b]:add) { if (a!=from) out[a]=b; if (b!=to) into[b]=a; }
  }
}
// Milliseconds of this thread alone: the machine may be busy with somebody else.
static double cpu() { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t); return double(t.tv_sec)*1e3+double(t.tv_nsec)*1e-6; }
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  // Nobody is ever shut in, whatever is closed. He never sets foot where only they fit.
  int crew=0,his=0,gaps=0;
  for (int k=0;k<4;++k) for (int tables=0;tables<2;++tables) {
    FFloor f;
    f.ClosedDoor=k&1 ? H::Door : -1; f.bHatchShut=k&2; f.bTables=tables;
    const auto& home=f.Route(H::Exit);
    for (int c=0;c<Count;++c) if (f.Open(c)) { assert(home.Valid(c)); ++(tables ? his : crew); }
    for (int c=0;c<Count;++c) if (f.Tile(c)=='H') {
      int ways=0; for (int d=0;d<4;++d) ways+=f.Pass(c,Neighbor(c,d));
      assert(tables ? !f.Open(c) && !home.Valid(c) : ways>0 && home.Valid(c));
      gaps+=!k && !tables;
    }
  }
  assert(gaps==25);
  // Three errands, each there and back in more than one way, and the cage and the van with three.
  FFloor open;
  for (int goal:{H::Card,H::Panel,H::Breaker,Planta::Cage}) {
    const int a=separate(open,H::Exit,goal),b=separate(open,goal,H::Exit);
    std::printf("van to %d: %d steps, %d separate ways, %d back\n",goal,open.Route(goal).Distance[H::Exit],a,b);
    assert(a>=2 && a==b);
  }
  // His office has three ways in on three floors, once the panel has been used.
  int doors=0,ladders=0;
  for (int c=0;c<Count;++c) if (FFloor::Den(c) && open.Open(c)) { for (int d=0;d<4;++d) if (const int n=Neighbor(c,d); open.Pass(c,n) && !FFloor::Den(n)) ++doors; ladders+=open.Climb(c)>=0; }
  assert(doors>=1 && ladders==2);
  for (const auto& s:{H::Security,H::Switch,H::Counter,H::Pallet,H::Camera,H::Kits[0],H::Kits[1],H::Fuses[0],H::Fuses[1],deubicho::Butcher::Post,Planta::Cage}) assert(open.Open(s) && open.Tile(s)!='H');
  for (int c:deubicho::Mannequin::Spots) assert(open.Open(c) && (open.Tile(c-1)=='#' || open.Tile(c+1)=='#'));
  int per[3]={};
  for (const auto& l:H::LockerAt) { assert(open.Tile(l.cell)=='.' && LinkOf(l.cell)<0 && H::LockerNear(H::Centre(l.cell))>=0); ++per[Floor(l.cell)]; }
  assert(per[0]>2 && per[1]>2 && per[2]>2);
  // World and back.
  for (int c=0;c<Count;++c) { assert(CellAt(CentreX(c),CentreY(c),CentreZ(c)+90)==c); const P p=H::Centre(c); assert(p.x==RuleX(CentreX(c)) && p.y==RuleY(CentreY(c),CentreZ(c)+90) && WorldX(p.x)==CentreX(c) && WorldY(p.y)==CentreY(c) && WorldZ(p.y)==CentreZ(c)); }
  // Nine ladders, both ways, for them and for him.
  for (const auto& l:Planta::Links) for (int way=0;way<2;++way) {
    const int a=way ? l.to : l.from,b=way ? l.from : l.to;
    assert(Floor(a)!=Floor(b) && a%Width==b%Width && Row(a)==Row(b) && open.Route(b).Step(a)==b);
    M m; deubicho::Tuning quiet; quiet.events=false; m.Start(3,1,quiet);
    stand(m,0,a);
    if (FFloor::Hatch(a)) { // shut until the panel
      assert(!m.HatchOpen() && !m.Do(0,A::Climb));
      stand(m,0,M::Panel); assert(m.Do(0,A::Use) && m.HatchOpen() && m.LockWays()==M::WayPanel);
      stand(m,0,a);
    }
    assert(m.Do(0,A::Climb) && m.Climbing(0)==0);
    for (int t=0;t<M::Up-1;++t) { m.Tick(.05); assert(m.State().Crew[0].cell==a && m.Climbing(0)>0 && !m.Place(0,0,0,EStealthMove::Walk,true) && !m.Do(0,A::Use)); }
    m.Tick(.05); assert(m.State().Crew[0].cell==b && m.Climbing(0)==0 && m.Stands(0).y==M::Centre(b).y);
    Fiscal w; w.guard=a; w.body=Fiscal::Centre(a);
    int t=0;
    for (;w.guard==a && t<200;++t) { P to=Fiscal::Centre(b); assert(w.Toward(open,b,to)); w.Advance(open,to,300); }
    assert(w.guard==b && t==Fiscal::Climbing);
  }
  // Card, panel or breaker: each one alone opens the cage. The two that work from afar do it once a night, the card always.
  for (unsigned seed=0;seed<32;++seed) {
    M m; deubicho::Tuning quiet; quiet.events=false; quiet.captive=2; m.Start(seed,3,quiet);
    auto& g=session(m);
    assert(g.Caged(2) && !m.LockWays() && m.CardHolder()<0);
    stand(m,0,M::Breaker); g.Power.setGenerator(true); assert(m.Do(0,A::Use) && m.LockWays()==M::WayBreaker && !g.Caged(2) && !g.Power.powered(M::C::Lights));
    assert(!m.Do(0,A::Use)); // nobody inside: it stays where it is
    m.Tick(1.2); g.OnCaught(2,m.Cage()); g.Jail(2); m.Tick(.05); assert(!m.LockWays() && m.State().Caged(2));
    stand(m,0,M::Panel); assert(m.Do(0,A::Use) && m.LockWays()==M::WayPanel && !g.Caged(2) && m.HatchOpen());
    m.Tick(1.2); g.OnCaught(2,m.Cage()); g.Jail(2); m.Tick(.05); assert(!m.LockWays());
    stand(m,0,M::Card); assert(m.Do(0,A::Use) && m.CardHolder()==0 && m.LockWays()==M::WayCard && g.Caged(2)); // it has to be carried there
    stand(m,1,M::Card); assert(!m.Do(1,A::Use));
    assert(m.Spent(M::WayPanel) && m.Spent(M::WayBreaker));
    stand(m,1,M::Breaker); assert(!m.Do(1,A::Use) && g.Caged(2)); stand(m,1,M::Panel); assert(!m.Do(1,A::Use) && g.Caged(2));
    assert(g.Need(2)==9*1.5+4.5 && g.Crew[2].jailed==3);
    stand(m,0,Neighbor(m.Cage(),Down)); assert(m.Do(0,A::Aid,2) && std::abs(g.Need(2)-1.2)<1e-9);
    m.Tick(1.3); assert(!g.Caged(2) && m.CardHolder()==0);
    g.OnCaught(0,m.Cage()); g.Jail(0); m.Tick(.05); assert(m.CardHolder()<0 && !m.LockWays()); // caught with it: back on its hook
  }
  // Bots pick a way by themselves, the player included, and he goes everywhere.
  int freed=0,ways[4]={},floors[3]={},his3=0;
  double slowest=0;
  for (unsigned seed=0;seed<24;++seed) {
    M m; deubicho::Tuning quiet; quiet.captive=0; m.Start(seed,4,quiet);
    B bots[4]; for (int b=1;b<4;++b) bots[b].Start(b,K((seed+unsigned(b))%6),seed);
    int t=0,been=0;
    bool out=false;
    for (;t<12000 && m.State().Running();++t) {
      for (int b=1;b<4;++b) { obey(m,b,bots[b].Think(m)); ++floors[Floor(m.State().Crew[b].cell)]; }
      m.Tick(.05);
      been|=1<<Floor(m.Guard());
      if (!out && !m.State().Caged(0)) { out=true; ++freed; slowest=std::max(slowest,t*.05); ++ways[m.LockWays()&M::WayPanel ? 2 : m.LockWays()&M::WayBreaker ? 3 : m.LockWays() ? 1 : 0]; }
    }
    his3+=been==7;
  }
  std::printf("player freed %d/24, slowest %.0f s: force or pick %d, card %d, panel %d, breaker %d; bots by floor %d %d %d; he used all three floors in %d nights\n",freed,slowest,ways[0],ways[1],ways[2],ways[3],floors[0]/20,floors[1]/20,floors[2]/20,his3);
  assert(freed>=22 && floors[1]>0 && floors[2]>0 && his3>=16);
  // Alone with the job, a bot takes the way that is nearest to it.
  for (int way:{M::Card,M::Panel,M::Breaker,Neighbor(Planta::Cage,Down)}) {
    M m; deubicho::Tuning quiet; quiet.events=false; quiet.captive=0; m.Start(5,2,quiet);
    B bot; bot.Start(1,K::Smart,5);
    stand(m,1,way);
    m.Lamp(1,false);
    for (int t=0;t<390 && m.State().Caged(0);++t) { obey(m,1,bot.Think(m)); m.Tick(.05); }
    assert(way==M::Card ? m.CardHolder()==1 : way==M::Panel ? m.LockWays()==M::WayPanel && !m.State().Caged(0) : way==M::Breaker ? m.LockWays()==M::WayBreaker && !m.State().Caged(0) : !m.LockWays() && !m.State().Caged(0));
  }
  // What a tick costs with four computer raccoons, thinking included.
  double sum=0,worst=0; int n=0;
  for (unsigned seed=0;seed<4;++seed) {
    M m; m.Start(seed,4,{},6);
    B bots[4]; for (int b=0;b<4;++b) bots[b].Start(b,K((seed+unsigned(b))%6),seed);
    std::vector<double> each;
    for (int t=0;t<6000 && m.State().Running();++t) {
      const double t0=cpu();
      for (int b=0;b<4;++b) { const auto d=bots[b].Think(m); obey(m,b,d); }
      m.Tick(.05);
      each.push_back(cpu()-t0);
    }
    std::sort(each.begin(),each.end());
    for (double e:each) sum+=e;
    n+=int(each.size()); worst=std::max(worst,each[each.size()*999/1000]);
  }
  std::printf("a tick with four bots: %.3f ms on average, %.3f ms one time in a thousand\n",sum/n,worst);
}
