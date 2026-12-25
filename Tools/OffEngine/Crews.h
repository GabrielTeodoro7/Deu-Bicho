#pragma once
// A simulated player with up to three computer raccoons, for BuddyHarness and ModeHarness.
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

enum class Human { Plays, Idle, Parked, Errands }; // Parked waits on the dock. Errands does power and tape but never carries food.
struct Player {
  int refuge=-1,since=0,known=-1;
  unsigned luck=0;
  void Turn(M& m,Human how,int t) {
    const auto& g=m.State();
    const auto& me=g.Crew[0];
    if (how==Human::Idle) return;
    const Dock::FFloor f=m.Map();
    const auto route=[&](int c) -> const Dock::FRoute& { return f.Route(c); };
    if (m.Climbing(0)>0) return;
    if (me.Fallen() || (m.CanPick(0) && Dock::Manhattan(m.Guard(),m.Cage())>8)) m.Do(0,A::Self); // with friends about he keeps quiet in there
    // A creature that has picked him counts as danger too, and that is who he runs from.
    const deubicho::Beast* beast=nullptr;
    for (int k=0;k<deubicho::Beasts;++k) if (const auto& b=m.Of(k); b.Hunting() && b.mark==0 && f.Clear(b.guard,me.cell)) beast=&b;
    m.ShineOn(5,m.Of(5).mark==0 && beast==&m.Of(5) && deubicho::Walker::Gap(m.Stands(0),beast->body)<450); // light on the little ones
    if (m.HeldBy(0)>=0) { if (t%8==0) m.Do(0,A::Self); return; }
    const bool danger=m.Alert()==EFiscalState::Chase || beast;
    if (known<0) known=m.Guard();
    int goal=g.Bags[0].Carried || m.Gate()!=M::EGate::Leave ? M::Drop : M::Exit,friendly=-1;
    if (how!=Human::Parked) {
      const bool dark=!g.Power.powered(M::C::Lights); // light only for the tape and for the dock
      if (!g.Evidence) goal=dark ? M::Switch : M::Security;
      else if (dark && how==Human::Errands) goal=M::Switch; // he looks after the light
      else if (dark && g.Round.bExitOpen && !g.Bags[0].Carried) goal=M::Switch;
      else if (how==Human::Plays && g.Bags[0].Carried<5 && g.TotalDelivered()+g.Bags[0].Carried<g.Round.LootTarget) { // a trip is long: the pack comes back full
        const auto& far=route(me.cell);
        int best=999;
        for (int i=0;i<g.Loot.Count;++i) {
          const int c=g.Loot.Items[i].Cell;
          if (c>=0 && !g.Loot.Items[i].bHeavy && far.Valid(c) && far.Distance[c]<best) { best=far.Distance[c]; goal=c; }
        }
      }
      for (int i=1;i<g.Humans;++i) if (g.Crew[i].Fallen() && (g.Crew[i].helper<=0) && Dock::Manhattan(me.cell,g.Crew[i].cell)<12) { friendly=i; goal=g.Crew[i].cell; }
      for (int i=1;i<g.Humans;++i) if (friendly<0 && g.Caged(i) && g.Crew[i].online && g.Crew[i].helper<=0) { // whichever way to open it is on hand
        for (int c:{M::Panel,M::Breaker}) if (!m.Spent(c==M::Panel ? M::WayPanel : M::WayBreaker) && route(c).Distance[me.cell]<14) goal=c;
        if (route(m.Cage()).Distance[me.cell]<14 && Dock::Manhattan(known,m.Cage())>4) { friendly=i; goal=Dock::Neighbor(m.Cage(),Dock::Down); }
      }
    }
    // Same human limits as the rehearsal: .8 s to react, no sight through shelves, one bad turn in four.
    since=danger ? since+1 : 0;
    if (f.Clear(m.Guard(),me.cell) || t%60==0) known=m.Guard();
    if (beast) known=beast->guard;
    if (!danger) refuge=-1;
    else if (since>16 && t%12==0) {
      luck=luck*1664525u+1013904223u;
      const bool panic=(luck>>16)%4==0;
      const auto &his=route(known),&mine=route(me.cell);
      int best=-999;
      for (int c=0;c<Dock::Count;++c) if (his.Valid(c) && mine.Valid(c) && mine.Distance[c]<=28 && (panic || mine.Distance[c]<his.Distance[c])) {
        const int score=3*std::min(his.Distance[c]+0,28)-2*mine.Distance[c]+(f.Clear(known,c)?0:9)+(c==refuge?3:0)+(panic?int((luck>>20)+c*37)%23:0);
        if (score>best) { best=score; refuge=c; }
      }
    }
    if (refuge>=0) goal=refuge;
    if (!me.Standing() && !me.Fallen()) return;
    const auto& path=route(goal);
    const P here=m.Stands(0);
    if (me.Standing() && me.cell!=goal && Dock::Floor(path.Step(me.cell))!=Dock::Floor(me.cell) && deubicho::Walker::Gap(here,M::Centre(me.cell))<2) { m.Do(0,A::Climb); return; }
    const int next=me.cell==goal ? goal : path.Valid(me.cell) ? path.Step(me.cell) : me.cell;
    const P to=M::Centre(Dock::Floor(next)==Dock::Floor(me.cell) ? next : me.cell);
    const double left=std::hypot(to.x-here.x,to.y-here.y);
    const bool near=known==m.Guard() && std::hypot(here.x-m.Body().x,here.y-m.Body().y)<900;
    const auto pace=refuge>=0 && !m.Winded(0) ? EStealthMove::Run : near && !danger ? EStealthMove::Crouch : EStealthMove::Walk;
    const double go=std::min(left,.05*m.Gait(0)*(me.Fallen() ? M::CrawlPace : M::Pace(pace)*M::Burden(g.Bags[0].Carried)));
    if (left>1) { m.Place(0,here.x+(to.x-here.x)*go/left,here.y+(to.y-here.y)*go/left,pace,true); return; }
    m.Place(0,here.x,here.y,pace,false);
    if (me.cell!=goal || refuge>=0) return;
    if (friendly>0) { if (g.Crew[friendly].helper<0) m.Do(0,A::Aid,friendly); }
    else if (goal!=M::Exit && (goal!=M::Drop || g.Bags[0].Carried)) m.Do(0,A::Use);
  }
};
// What Unreal does with a decision. A cell in `cart` is blocked by something the rules know nothing about.
static void obey(M& m,int b,const FBuddyMove& d,int cart=-1) {
  const auto& a=m.State().Crew[b];
  m.Lamp(b,d.lamp);
  if (const auto& eggs=m.Of(5); eggs.mark==b && eggs.Hunting()) m.ShineOn(5,d.lamp && deubicho::Walker::Gap(m.Stands(b),eggs.body)<450 && m.Map().Clear(a.cell,eggs.guard));
  if (a.Standing() && !(m.Climbing(b)>0)) {
    const P here=m.Stands(b);
    const int to=M::CellAt({d.x,d.y});
    if (d.move) assert(Dock::FFloor{}.Open(to) && Dock::Manhattan(a.cell,to)<=1); // always within one straight step
    const auto pace=d.stance==EStealthMove::Run && m.Winded(b) ? EStealthMove::Walk : d.stance;
    const double left=std::hypot(d.x-here.x,d.y-here.y),go=d.move ? std::min(left,.05*m.Gait(b)*M::Pace(pace)*M::Burden(m.State().Bags[b].Carried)) : 0;
    P next=left>0 ? P{here.x+(d.x-here.x)*go/left,here.y+(d.y-here.y)*go/left} : here;
    if (cart>=0 && a.cell!=cart && M::CellAt(next)==cart) next=here;
    m.Place(b,next.x,next.y,d.stance,go>0);
  }
  if (d.command>=0) m.Do(b,A(d.command),d.target);
}

struct Night { bool won=false; int aids=0,falls=0,raised=0,taken=0,freed=0,botFood=0,food=0,fair=0,blows=0; double seconds=0,still=0,hid=0,vigil=0; int said[int(EBuddySay::Count)]={}; };
struct Setup { Human human=Human::Plays; int bots=0,night=1,kind=-1,cart=-1; O order=O::Auto; bool fairness=false,absent=false; deubicho::EMode mode=deubicho::EMode::Overtime; }; // absent: the others left at the start, only their quota stays

static bool same(const FBuddyMove& a,const FBuddyMove& b) {
  return a.x==b.x && a.y==b.y && a.stance==b.stance && a.move==b.move && a.command==b.command && a.target==b.target && a.lamp==b.lamp && a.say==b.say;
}
// Rewrites everything this raccoon cannot perceive and demands the very same decisions for the next half second.
static int ghost(const M& real,const B& bot,int b,unsigned dice) {
  const auto& me=real.State().Crew[b];
  if (!me.Standing()) return 0;
  M other=real;
  const Dock::FFloor f=real.Map();
  const auto out=[&](int c,P at,double ears) { const P h=real.Stands(b); return !f.Clear(me.cell,c) && deubicho::Walker::Gap(h,at)>ears; };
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
  m.Start(seed,1+s.bots,{},s.night,s.mode);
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
  for (int t=1;t<20000 && m.State().Running();++t) {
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
[[maybe_unused]] static Sum many(const Setup& s,int seeds) {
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
