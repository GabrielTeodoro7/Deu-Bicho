// One simulated player with one, two or three computer raccoons. Measures whether they help, obey and play fair.
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC optimize("O1") // run.sh builds without optimisation, and this one plays hundreds of whole nights
#endif
#include "Rules/Buddy.h"
#include <cassert>
#include <cstdio>
#include <future>
#include <vector>
using M=deubicho::HappyMart;
using P=deubicho::Point;
using B=deubicho::Buddy;
using A=M::Command;
using S=ECrewStatus;
using O=EBuddyOrder;
using K=EBuddyKind;
using T=EBuddyTask;

// The fairness test has to change what O Fiscal is thinking without anybody seeing it.
template<class Tag,typename Tag::Type Where> struct Pry { friend typename Tag::Type Key(Tag) { return Where; } };
struct AlertTag { using Type=FFiscalAlert M::*; friend Type Key(AlertTag); };
struct ActTag { using Type=EFiscalAct M::*; friend Type Key(ActTag); };
template struct Pry<AlertTag,&M::alert>;
template struct Pry<ActTag,&M::act>;
static deubicho::Walker& body(M& m) { return (deubicho::Walker&)m; }
static FHeistSession& session(M& m) { return const_cast<FHeistSession&>(m.State()); }

// The simulated player asks for the same routes every tick, so they are worked out once.
static const Dock::FRoute& route(int goal,bool shut) {
  static const auto all=[] {
    std::vector<Dock::FRoute> v;
    for (int door:{-1,M::Door}) for (int c=0;c<Dock::Count;++c) { Dock::FFloor f; f.ClosedDoor=door; v.push_back(f.Route(c)); }
    return v;
  }();
  return all[std::size_t(goal+(shut ? Dock::Count : 0))];
}
enum class Human { Plays, Idle, Parked, Errands }; // Parked waits on the dock. Errands does power and tape but never carries food.
struct Player {
  int refuge=-1,since=0,known=-1;
  unsigned luck=0;
  void Turn(M& m,Human how,int t) {
    const auto& g=m.State();
    const auto& me=g.Crew[0];
    if (how==Human::Idle) return;
    Dock::FFloor f;
    if (m.DoorClosed()) f.ClosedDoor=M::Door;
    if (me.Fallen() || (me.state==S::Captured && me.cell==me.prison)) m.Do(0,A::Self);
    const bool danger=m.Alert()==EFiscalState::Chase;
    if (known<0) known=m.Guard();
    int goal=M::Exit,friendly=-1;
    if (how!=Human::Parked) {
      if (!g.Power.powered(M::C::Lights)) goal=M::Switch;
      else if (!g.Evidence) goal=M::Security;
      else if (how==Human::Plays && !g.Bags[0].Carried && g.TotalDelivered()<g.Round.LootTarget) {
        const auto& far=route(me.cell,m.DoorClosed());
        int best=999;
        for (int i=0;i<g.Loot.Count;++i) {
          const int c=g.Loot.Items[i].Cell;
          if (c>=0 && !g.Loot.Items[i].bHeavy && far.Valid(c) && far.Distance[c]<best) { best=far.Distance[c]; goal=c; }
        }
      }
      for (int i=1;i<g.Humans;++i) if (g.Crew[i].Fallen() && (g.Crew[i].helper<=0) && Dock::Manhattan(me.cell,g.Crew[i].cell)<8) { friendly=i; goal=g.Crew[i].cell; }
    }
    // Same human limits as the rehearsal: .8 s to react, no sight through shelves, one bad turn in four.
    since=danger ? since+1 : 0;
    if (f.Clear(m.Guard(),me.cell) || t%60==0) known=m.Guard();
    if (!danger) refuge=-1;
    else if (since>16 && t%12==0) {
      luck=luck*1664525u+1013904223u;
      const bool panic=(luck>>16)%4==0;
      const auto &his=route(known,m.DoorClosed()),&mine=route(me.cell,m.DoorClosed());
      int best=-999;
      for (int c=0;c<Dock::Count;++c) if (his.Valid(c) && mine.Valid(c) && (panic || mine.Distance[c]<his.Distance[c])) {
        const int score=3*his.Distance[c]-2*mine.Distance[c]+(f.Clear(known,c)?0:9)+(c==refuge?3:0)+(panic?int((luck>>20)+c*37)%23:0);
        if (score>best) { best=score; refuge=c; }
      }
    }
    if (refuge>=0) goal=refuge;
    if (!me.Standing() && !me.Fallen()) return;
    const auto& path=route(goal,m.DoorClosed());
    const P here=m.Stands(0);
    const P to=M::Centre(me.cell==goal ? goal : path.Valid(me.cell) ? path.Step(me.cell) : me.cell);
    const double left=std::hypot(to.x-here.x,to.y-here.y);
    const bool near=known==m.Guard() && std::hypot(here.x-m.Body().x,here.y-m.Body().y)<900;
    const auto pace=refuge>=0 && !m.Winded(0) ? EStealthMove::Run : near && !danger ? EStealthMove::Crouch : EStealthMove::Walk;
    const double go=std::min(left,.05*(me.Fallen() ? M::CrawlPace : M::Pace(pace)*M::Burden(g.Bags[0].Carried)));
    if (left>1) { m.Place(0,here.x+(to.x-here.x)*go/left,here.y+(to.y-here.y)*go/left,pace,true); return; }
    m.Place(0,here.x,here.y,pace,false);
    if (me.cell!=goal || refuge>=0) return;
    if (friendly>0) { if (g.Crew[friendly].helper<0) m.Do(0,A::Aid,friendly); }
    else if (goal!=M::Exit || g.Bags[0].Carried) m.Do(0,A::Use);
  }
};
// What Unreal does with a decision. A cell in `cart` is blocked by something the rules know nothing about.
static void obey(M& m,int b,const FBuddyMove& d,int cart=-1) {
  const auto& a=m.State().Crew[b];
  m.Lamp(b,d.lamp);
  if (a.Standing()) {
    const P here=m.Stands(b);
    const int to=M::CellAt({d.x,d.y});
    if (d.move) assert(Dock::FFloor{}.Open(to) && Dock::Manhattan(a.cell,to)<=1); // always within one straight step
    const auto pace=d.stance==EStealthMove::Run && m.Winded(b) ? EStealthMove::Walk : d.stance;
    const double left=std::hypot(d.x-here.x,d.y-here.y),go=d.move ? std::min(left,.05*M::Pace(pace)*M::Burden(m.State().Bags[b].Carried)) : 0;
    P next=left>0 ? P{here.x+(d.x-here.x)*go/left,here.y+(d.y-here.y)*go/left} : here;
    if (cart>=0 && a.cell!=cart && M::CellAt(next)==cart) next=here;
    m.Place(b,next.x,next.y,d.stance,go>0);
  }
  if (d.command>=0) m.Do(b,A(d.command),d.target);
}

struct Night { bool won=false; int aids=0,falls=0,raised=0,taken=0,freed=0,botFood=0,food=0,fair=0,blows=0; double seconds=0,still=0,hid=0,vigil=0; int said[int(EBuddySay::Count)]={}; };
struct Setup { Human human=Human::Plays; int bots=0,night=1,kind=-1,cart=-1; O order=O::Auto; bool fairness=false,absent=false; }; // absent: the others left at the start, only their quota stays

static bool same(const FBuddyMove& a,const FBuddyMove& b) {
  return a.x==b.x && a.y==b.y && a.stance==b.stance && a.move==b.move && a.command==b.command && a.target==b.target && a.lamp==b.lamp && a.say==b.say;
}
// Rewrites everything this raccoon cannot perceive and demands the very same decisions for the next half second.
static int ghost(const M& real,const B& bot,int b,unsigned dice) {
  const auto& me=real.State().Crew[b];
  if (!me.Standing()) return 0;
  M other=real;
  Dock::FFloor f;
  if (real.DoorClosed()) f.ClosedDoor=M::Door;
  const auto out=[&](int c,P at,double ears) { const P h=real.Stands(b); return !f.Clear(me.cell,c) && std::hypot(h.x-at.x,h.y-at.y)>ears; };
  const auto place=[&](double ears) {
    for (int i=0;i<Dock::Count;++i) { const int c=int((dice+unsigned(i)*31u)%unsigned(Dock::Count)); if (f.Open(c) && out(c,M::Centre(c),ears)) return c; }
    return -1;
  };
  int changed=0;
  if (const int c=place(600); c>=0 && out(real.Guard(),real.Body(),600)) {
    body(other).guard=c;
    body(other).body=M::Centre(c);
    (other.*Key(AlertTag{})).State=real.Alert()==EFiscalState::Chase ? EFiscalState::Patrol : EFiscalState::Chase;
    other.*Key(ActTag{})=EFiscalAct::Strike;
    changed=1;
  }
  if (const int c=place(1250); real.Blind().Here() && c>=0 && out(real.Blind().guard,real.Blind().body,1250)) {
    auto& blind=const_cast<deubicho::Butcher&>(other.Blind());
    blind.guard=c;
    blind.body=M::Centre(c);
    blind.act=EButcherAct::Go;
    changed=1;
  }
  // Food he has no line to either. Its whereabouts must not leak.
  auto& loot=session(other).Loot;
  for (int i=0;i<loot.Count;++i) if (loot.Items[i].State==ELootState::World && !f.Clear(me.cell,loot.Items[i].Cell)) {
    const int c=int((dice+unsigned(i)*53u)%unsigned(Dock::Count));
    if (f.Open(c) && !f.Clear(me.cell,c)) { loot.Items[i].Cell=c; changed=1; }
  }
  if (!changed) return 0;
  B one=bot,two=bot;
  for (int i=0;i<10;++i) assert(same(one.Think(real),two.Think(other)));
  return 1;
}

static Night play(unsigned seed,const Setup& s) {
  M m;
  m.Start(seed,1+s.bots,{},s.night);
  Player player;
  player.luck=seed*7919u+13;
  B bots[4];
  for (int b=1;b<=s.bots;++b) {
    bots[b].Start(b,K(s.kind>=0 ? s.kind : int(seed+unsigned(b)*5u)%6),seed);
    if (s.order!=O::Auto) bots[b].Order(s.order);
  }
  if (s.absent) { for (int b=1;b<=s.bots;++b) m.Connect(b,false); }
  Night n;
  P rest[4];
  int since[4]={},cover[4]={},watch[4]={},helped[4]={-1,-1,-1,-1};
  S was[4]={},before[4]={};
  for (int t=1;t<13000 && m.State().Running();++t) {
    player.Turn(m,s.human,t);
    for (int b=1;b<=s.bots && !s.absent;++b) {
      if (s.fairness && t%120==b) n.fair+=ghost(m,bots[b],b,seed*977u+unsigned(t));
      const auto d=bots[b].Think(m);
      ++n.said[int(d.say)];
      obey(m,b,d,s.cart);
    }
    m.Tick(.05);
    const auto& g=m.State();
    for (int i=0;i<g.Humans;++i) {
      const auto& a=g.Crew[i];
      if (a.helper>=0) helped[i]=a.helper;
      if (a.state!=was[i]) {
        if (a.state==S::Downed || a.state==S::Bleeding) { if (was[i]!=S::Downed && i==0) ++n.falls; }
        if (a.state==S::Captured && i==0) ++n.taken;
        if (a.state==S::Recovering && helped[i]>0) { ++n.aids; if (i==0) ++(was[i]==S::Captured ? n.freed : n.raised); }
        if (a.state!=S::Bleeding && a.state!=S::Captured) helped[i]=-1;
        was[i]=a.state;
      }
      if (!i || s.absent) continue;
      // Judged from outside, by where it stands and what the mission says, not by what it claims to be doing.
      const P at=m.Stands(i),them=m.Stands(0);
      bool busy=!a.Standing() || m.Hidden(i);
      for (int k=0;k<g.Humans;++k) busy|=g.Crew[k].helper==i;
      // Nobody can be freed while the chase is on, so it waits beside them. Counted apart.
      bool vigil=false;
      for (int k=0;k<g.Humans;++k) vigil|=k!=i && m.Alert()==EFiscalState::Chase && ((a.cell==g.Crew[k].cell && g.Crew[k].Fallen()) || (g.Crew[k].state==S::Captured && Dock::Manhattan(a.cell,g.Crew[k].cell)<=1));
      if (!vigil) watch[i]=t;
      n.vigil=std::max(n.vigil,(t-watch[i])*.05);
      busy|=vigil;
      if (a.state!=before[i] && (a.state==S::Wounded || a.state==S::Downed)) ++n.blows;
      before[i]=a.state;
      const bool beside=std::hypot(at.x-them.x,at.y-them.y)<360,dock=a.cell==M::Exit && (g.Round.bExitOpen || !g.Crew[0].Standing());
      if (busy || beside || dock || std::hypot(at.x-rest[i].x,at.y-rest[i].y)>50) { rest[i]=at; since[i]=t; }
      n.still=std::max(n.still,(t-since[i])*.05);
      if (!m.Hidden(i) || !a.Standing()) cover[i]=t;
      n.hid=std::max(n.hid,(t-cover[i])*.05);
    }
    n.seconds=t*.05;
  }
  const auto& g=m.State();
  n.won=g.Round.Result==EHeistResult::Won;
  n.food=g.TotalDelivered();
  for (int b=1;b<=s.bots;++b) n.botFood+=g.Bags[b].Delivered;
  return n;
}
struct Sum { int wins=0,aids=0,falls=0,raised=0,taken=0,freed=0,botFood=0,food=0,fair=0,blows=0; double seconds=0,still=0,hid=0,vigil=0; };
static Sum many(const Setup& s,int seeds) {
  Sum r;
  const auto half=[&](int from) { std::vector<Night> v; for (int i=from;i<seeds;i+=2) v.push_back(play(unsigned(i),s)); return v; };
  auto odd=std::async(std::launch::async,half,1);
  auto nights=half(0);
  for (const auto& n:odd.get()) nights.push_back(n);
  for (const auto& n:nights) {
    r.wins+=n.won; r.aids+=n.aids; r.falls+=n.falls; r.raised+=n.raised; r.taken+=n.taken; r.freed+=n.freed;
    r.botFood+=n.botFood; r.food+=n.food; r.fair+=n.fair; r.blows+=n.blows; r.seconds+=n.seconds/seeds;
    r.still=std::max(r.still,n.still); r.hid=std::max(r.hid,n.hid); r.vigil=std::max(r.vigil,n.vigil);
  }
  return r;
}
static Sum print(const char* name,const Setup& s,int seeds) {
  const auto r=many(s,seeds);
  std::printf("%-20s %3d/%d wins, %3.0f s, food %4.1f (bots %2.0f%%), %.2f aids a night, player down %d raised %d, caged %d freed %d, bot blows %.1f, longest still %.1f s, hidden %.1f s, beside a cage %.1f s\n",
    name,r.wins,seeds,r.seconds,double(r.food)/seeds,100.*r.botFood/std::max(1,r.food),double(r.aids)/seeds,r.falls,r.raised,r.taken,r.freed,double(r.blows)/seeds,r.still,r.hid,r.vigil);
  assert(r.still<=12 && r.hid<=60); // never stuck, never hiding for ever
  return r;
}
static bool clash(const M& m,int b) { for (int i=0;i<m.State().Humans;++i) if (i!=b && m.State().Crew[i].cell==m.State().Crew[b].cell) return true; return false; }

// Dropped into plain view, he must change every kind's mind, but not before .4 s nor after 1 s.
static void reflexes() {
  for (int k=0;k<6;++k) {
    int least=99,most=0,noticed=0;
    for (unsigned seed=0;seed<40;++seed) {
      M m;
      m.Start(seed,2);
      B bot;
      bot.Start(1,K(k),seed);
      bot.Order(O::Wait);
      for (int t=0;t<60;++t) { obey(m,1,bot.Think(m)); m.Tick(.05); }
      Dock::FFloor f;
      if (m.DoorClosed()) f.ClosedDoor=M::Door;
      const int cell=m.State().Crew[1].cell;
      M other=m;
      for (int c=0;c<Dock::Count;++c) if (f.Clear(cell,c) && Dock::Manhattan(cell,c)==2) { body(other).guard=c; body(other).body=M::Centre(c); }
      if (other.Guard()==m.Guard()) continue;
      B calm=bot;
      int t=1;
      while (t<60 && same(calm.Think(m),bot.Think(other))) ++t;
      least=std::min(least,t); most=std::max(most,t); ++noticed;
    }
    std::printf("kind %d reacts to him in plain view after %.2f to %.2f s (%d times)\n",k,(least-1)*.05,(most-1)*.05,noticed);
    assert(noticed>10 && least>=9 && most<=21);
  }
}
static void rescues() {
  int raised=0,freed=0;
  double slowest=0;
  constexpr int Seeds=64;
  for (unsigned seed=0;seed<Seeds;++seed) for (int cage=0;cage<2;++cage) {
    M m;
    m.Start(seed,2);
    B bot;
    bot.Start(1,K(seed%6),seed);
    bot.Order(cage ? O::Follow : O::Wait);
    auto& g=session(m);
    if (cage) { g.OnCaught(0,m.Cage()); g.Crew[0].cell=m.Cage(); } else g.OnDowned(0);
    int t=0;
    for (;t<900 && m.State().Running() && !m.State().Crew[0].Standing();++t) { obey(m,1,bot.Think(m)); m.Tick(.05); }
    if (!m.State().Crew[0].Standing()) continue;
    ++(cage ? freed : raised);
    if (!cage) slowest=std::max(slowest,t*.05);
  }
  std::printf("rescue drill: raised %d/%d (slowest %.1f s), freed from the cage %d/%d\n",raised,Seeds,slowest,freed,Seeds);
  assert(raised==Seeds && slowest<20 && freed>=Seeds*3/4);
}
static void orders() {
  constexpr int Seeds=24;
  int hid=0,power=0,tape=0,dock=0,food[2]={},near=0,follow=0,shared=0,stayed=0,waited=0;
  for (unsigned seed=0;seed<Seeds;++seed) for (O what:{O::Wait,O::Follow,O::Loot,O::Hide,O::Help,O::Leave}) {
    M m;
    m.Start(seed,4);
    Player player;
    player.luck=seed;
    B bots[4];
    P post[4];
    for (int b=1;b<4;++b) { bots[b].Start(b,K((seed+unsigned(b))%6),seed); bots[b].Order(what); }
    if (what==O::Help) session(m).Power.setGenerator(false);
    bool hidden=false,lit=false,out=false;
    for (int t=0;t<2400 && m.State().Running();++t) {
      if (what==O::Follow) player.Turn(m,Human::Errands,t);
      for (int b=1;b<4;++b) {
        const auto d=bots[b].Think(m);
        obey(m,b,d);
        assert(t<7 ? bots[b].Ordered()==O::Auto : t<20 || bots[b].Ordered()==what); // orders take a moment to sink in
        if (t<20) post[b]=m.Stands(b);
        const auto& a=m.State().Crew[b];
        const bool alone=a.Standing() && t>200 && bots[b].Fiscal().age>300 && m.State().Crew[0].Standing();
        if (!alone) continue;
        if (what==O::Wait) { ++waited; stayed+=std::hypot(m.Stands(b).x-post[b].x,m.Stands(b).y-post[b].y)<210; }
        if (what==O::Follow) { ++follow; near+=std::hypot(m.Stands(b).x-m.Stands(0).x,m.Stands(b).y-m.Stands(0).y)<450; shared+=clash(m,b); }
      }
      if (what==O::Hide && t==399) hidden=m.Hidden(1) && m.Hidden(2) && m.Hidden(3);
      lit|=what==O::Help && m.State().Power.powered(M::C::Lights);
      out|=m.State().Crew[1].cell==M::Exit;
      m.Tick(.05);
    }
    hid+=hidden; power+=lit; tape+=what==O::Help && m.State().Evidence; dock+=what==O::Leave && out;
    if (what==O::Loot || what==O::Follow) food[what==O::Loot]+=m.State().TotalDelivered();
  }
  std::printf("orders: Wait held its place %.1f%% of the calm time, Follow within 4.5 m %.1f%% (sharing a cell %.1f%%), Hide all three hidden in 20 s %d/%d,\n        Help restored power %d/%d and copied the tape %d/%d, Leave reached the dock %d/%d, food in 2 min: Loot %.1f, Follow %.1f\n",
    100.*stayed/waited,100.*near/follow,100.*shared/follow,hid,Seeds,power,Seeds,tape,Seeds,dock,Seeds,double(food[1])/Seeds,double(food[0])/Seeds);
  assert(stayed>=waited*.95 && near>=follow*.8 && shared<=follow*.1 && hid>=Seeds*3/4 && power>=Seeds*9/10 && tape>=Seeds*3/4 && dock==Seeds && food[1]>=Seeds*6 && !food[0]);
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  constexpr int Seeds=128;
  reflexes();
  rescues();
  orders();
  const auto alone=print("solo",{Human::Plays,0},Seeds);
  const auto quota=print("solo, quota of four",{Human::Plays,3,1,-1,-1,O::Auto,false,true},Seeds/2);
  Sum crew[4];
  for (int bots=1;bots<4;++bots) {
    char name[32];
    std::snprintf(name,sizeof name,"%d bot%s",bots,bots>1?"s":"");
    Setup s{Human::Plays,bots};
    s.fairness=true;
    crew[bots]=print(name,s,Seeds);
  }
  std::printf("fair play: %d times everything out of sight was rewritten, and not one decision changed\n",crew[1].fair+crew[2].fair+crew[3].fair);
  const auto hard=print("night 3, solo",{Human::Plays,0,3},48),helped=print("night 3, 3 bots",{Human::Plays,3,3},48);
  const auto idle=print("idle, 3 bots",{Human::Idle,3},16),parked=print("on the dock, 3 bots",{Human::Parked,3},16);
  print("no looting, 3 bots",{Human::Errands,3},16);
  print("cart in the way",{Human::Plays,3,1,-1,Dock::Index(5,6)},16);
  const char* names[]={"all brave","all timid","all smart","all greedy","all careful","all clumsy"};
  Sum kind[6];
  for (int k=0;k<6;++k) kind[k]=print(names[k],{Human::Plays,3,1,k},16);
  const auto a=play(5,{Human::Plays,3}),b=play(5,{Human::Plays,3});
  assert(a.seconds==b.seconds && a.food==b.food && a.blows==b.blows && a.hid==b.hid);
  for (int bots=1;bots<4;++bots) assert(crew[bots].wins>=Seeds*4/5);
  assert(crew[1].fair+crew[2].fair+crew[3].fair>20000);
  assert(crew[3].wins>=2*2*quota.wins && crew[3].wins>=alone.wins-13); // more than twice the quota, about the same odds
  assert(crew[3].raised+crew[3].freed>=crew[3].falls/3);
  assert(helped.wins>=hard.wins);
  assert(idle.wins*4<=16 && parked.wins*4<=16); // they help, they do not play the night for you
  const auto share=[&](EBuddyKind k) { return double(kind[int(k)].botFood)/kind[int(k)].food; };
  assert(share(K::Greedy)>1.4*share(K::Timid) && share(K::Brave)>1.2*share(K::Careful) && kind[int(K::Brave)].hid<kind[int(K::Careful)].hid);
}
