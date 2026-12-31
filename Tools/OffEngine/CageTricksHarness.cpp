// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The three ways out of the cage without a friend: each once a night for everybody, never quiet, and the chain for whoever used one.
#include "HappyMart.h"
#include <cassert>
#include <cstdio>
#include <set>
namespace deubicho {
using T=ECageTrick;
using Q=ECageCue;
using Tr=CageTricks;
static void wait(Tr& t,int n) { for (int i=0;i<n;++i) t.Tick(); }
static bool done(Q q) { return q==Q::Out || q==Q::Crash; }

static void key() {
  std::set<int> starts;
  for (unsigned seed=0;seed<40;++seed) { Tr a,b; a.Start(seed); b.Start(seed); assert(a.Swing()==b.Swing()); starts.insert(int(a.Swing()*1000)); }
  assert(starts.size()>10); // it hangs differently every night, and the same one repeats
  Tr t;
  t.Start(4);
  // Straight at the hook, then two pulls when it passes the middle.
  assert(t.Push(1,Tr::Pack(T::Key,0,t.Swing()))==Q::Jingle && t.Of(1).step==1 && t.Push(1,Tr::Pack(T::Key))==Q::None);
  int pulls=0;
  for (int i=0;i<400 && !t.Used(T::Key);++i) { t.Tick(); if (std::abs(t.Swing())<.3) pulls+=t.Push(1,Tr::Pack(T::Key))!=Q::None; }
  assert(pulls==Tr::Pulls && t.Hooded(1) && t.Marked(1) && !t.Hooded(0) && !t.May(0,T::Key) && t.May(0,T::Hinge));
  // Three misses, whoever they belong to, and the keys are out of reach for the night.
  t.Start(4);
  for (int k=0;k<Tr::Misses;++k) {
    wait(t,Tr::Again);
    while (std::abs(t.Swing())<.5) t.Tick();
    assert(t.Push(k ? 2 : 0,Tr::Pack(T::Key,0,-t.Swing()))==(k==2 ? Q::Lost : Q::Jingle));
    if (!k) { assert(!t.May(2,T::Key)); t.Free(0); } // one at a time
  }
  assert(t.Used(T::Key) && t.Errors()==3 && !t.Marked(2) && t.Hope(2) && t.Push(1,Tr::Pack(T::Key,0,t.Swing()))==Q::None);
}
static void squeeze() {
  for (bool wide:{false,true}) {
    Tr t;
    t.Start(1);
    int button=0,ticks=0;
    Q q=Q::None;
    while (!done(q) && ticks<2000) { q=t.Push(0,Tr::Pack(T::Squeeze,button),16,1,wide); if (q==Q::Good) button=!button; for (int i=0;i<16;++i,++ticks) t.Tick(); }
    std::printf("squeeze: %.1f s%s\n",ticks*.05,wide ? ", Chonky" : "");
    assert(q==Q::Out && t.Bare(0) && t.Of(0).trick==T::None && (wide ? ticks*.05>=17 && ticks*.05<=19.5 : ticks*.05>=7 && ticks*.05<=9));
  }
  Tr t;
  t.Start(1);
  const auto at=[&](int after,int button) { wait(t,after); return t.Push(0,Tr::Pack(T::Squeeze,button)); };
  assert(at(0,0)==Q::Good && at(16,1)==Q::Good && at(16,0)==Q::Good && t.Of(0).step==3);
  assert(at(16,0)==Q::Bad && t.Of(0).step==2 && at(5,1)==Q::Bad && at(40,0)==Q::Bad && t.Of(0).step==0 && at(16,1)==Q::Good); // same paw, too soon, too late
  int out=0; // both buttons as fast as they go: never
  for (int i=0;i<4000;++i) out+=done(at(1,i%2));
  assert(!out && !t.Used(T::Squeeze));
}
static void hinge() {
  const auto work=[](int every,int& ticks,int& heard) {
    Tr t;
    t.Start(1);
    ticks=heard=0;
    Q q=Q::None;
    for (;q!=Q::Crash && ticks<4000;++ticks) { t.Tick(); if (ticks%every==0) { q=t.Push(0,Tr::Pack(T::Hinge)); heard+=q==Q::Heard; } }
    assert(q==Q::Crash && t.Used(T::Hinge) && t.Marked(0));
  };
  int calm,fast,quiet,loud;
  work(12,calm,quiet); work(5,fast,loud);
  std::printf("hinge: %.1f s turning calmly, heard %d times; %.1f s in a hurry, heard %d times\n",calm*.05,quiet,fast*.05,loud);
  assert(calm*.05>35 && calm*.05<42 && !quiet && fast*.05<18 && loud==2); // the last pair is the door itself
  Tr t;
  t.Start(1);
  for (int i=0;i<40;++i) { wait(t,12); t.Push(0,Tr::Pack(T::Hinge)); }
  const double was=t.Progress(0);
  t.Caught(0);
  assert(was==40/64. && std::abs(t.Progress(0)-was/2)<1e-9);
}
// Nonsense from a client changes nothing.
static void refusals() {
  Tr t;
  t.Start(1);
  for (int p:{-1,-99,0,4,1<<20,2147483647}) assert(t.Push(0,p)==Q::None);
  for (int m:{-1,4,99}) assert(t.Push(m,Tr::Pack(T::Hinge))==Q::None && !t.May(m,T::Hinge) && !t.Hope(m) && t.Next(m,1)<0 && t.Progress(m)==0);
  assert(Tr::Pack(T::Key,0,5)==Tr::Pack(T::Key,0,1) && Tr::Pack(T::Key,0,0./1)==Tr::Pack(T::Key));
}

using M=HappyMart;
using A=M::Command;
using S=ECrewStatus;
static FHeistSession& game(M& m) { return const_cast<FHeistSession&>(m.State()); }
static void lock(M& m,int i) { auto& g=game(m); g.OnCaught(i,m.Cage()); g.Jail(i); m.Tick(.0500001); assert(g.Caged(i)); }
static M night(unsigned seed,int crew) { M m; Tuning t; t.events=t.creatures=false; m.Start(seed,crew,t); for (int i=0;i<4;++i) m.Tick(.0500001); return m; }
// Works the trick asked for until it is spent. How many seconds, -1 if he is refused all along.
static double work(M& m,int i,T want,double most=200) {
  unsigned dice=77;
  for (int t=0;t<most*20;++t) {
    dice=dice*1664525u+1013904223u;
    const auto& on=m.Tricks();
    int push=-1;
    if (want==T::Hinge) { if (t%12==0) push=Tr::Pack(want); }
    else if (want==T::Squeeze) { if (t%16==0) push=Tr::Pack(want,on.Of(i).button<0 ? 0 : !on.Of(i).button); }
    else if (on.Of(i).step ? std::abs(on.Swing())<.3 : t%20==0) push=Tr::Pack(want,0,on.Swing());
    if (push>=0) m.Do(i,A::Trick,push);
    if (!m.State().Caged(i)) return t*.05;
    m.Tick(.0500001);
  }
  return -1;
}
static void inside() {
  // With a friend on his feet: nothing for 45 s. Rattling the bars is all he has, as often as he likes, and it opens nothing.
  M m=night(3,2);
  lock(m,0);
  int t=0;
  for (;!m.CanPick(0) && t<2000;++t) { m.Do(0,A::Self); assert(!m.Do(0,A::Trick,Tr::Pack(T::Hinge)) && m.Picking(0)==0); m.Tick(.0500001); }
  assert(t>=M::Alone-2 && t<=M::Alone+2 && m.State().Caged(0));
  // Alone: three captures, three tricks, and the fourth ends the night instead of leaving him to wait for morning.
  int nights=0,over=0;
  for (unsigned seed=0;seed<24;++seed) {
    M n=night(seed,1);
    bool ran=true;
    for (T want:{T::Squeeze,T::Hinge,T::Key}) {
      if (!ran || !n.State().Running()) break;
      lock(n,0);
      assert(n.CanPick(0) && !n.Tricks().Chained(0));
      ran=work(n,0,want)>=0;
      if (!ran) break;
      assert(n.Tricks().Used(want) && n.State().Crew[0].state==S::Recovering);
      if (want!=T::Squeeze) continue;
      assert(n.Tricks().Bare(0));
      lock(n,0);
      assert(work(n,0,T::Squeeze,30)<0 && n.State().Caged(0)); // welded shut
      game(n).Escape(0);
      n.Tick(.0500001);
    }
    if (!ran || !n.State().Running()) continue;
    ++nights;
    lock(n,0);
    n.Tick(.0500001);
    over+=!n.State().Running() && n.State().Outcome==EEscape::Defeat;
    assert(!n.CanPick(0) && work(n,0,T::Hinge,5)<0);
  }
  std::printf("alone: %d of 24 nights used all three, %d of them were over at the fourth cage\n",nights,over);
  assert(nights>=16 && over==nights);
}
static void chain() {
  // Two of them. The first gets out alone, so the next time he is on the chain: no trick, but every way a friend has still works.
  for (int way=0;way<3;++way) {
    M m=night(5,2);
    auto& g=game(m);
    lock(m,1); lock(m,0);
    assert(m.CanPick(0) && work(m,0,T::Squeeze)>=0 && m.State().Caged(1)); // his own belly, his own way out
    for (int i=0;i<60 && !g.Crew[0].Standing();++i) m.Tick(.0500001);
    lock(m,0);
    assert(m.Tricks().Chained(0) && !m.CanPick(0) && m.CanPick(1) && !m.Do(0,A::Trick,Tr::Pack(T::Hinge)));
    assert(m.State().Running()); // the other one still has something to try
    if (way==0) { // the door comes down, and the chain holds
      if (work(m,1,T::Hinge)<0) continue;
      assert(m.State().Caged(0) && !m.State().Caged(1) && m.Tricks().Marked(1));
      for (int i=0;i<60 && !g.Crew[1].Standing();++i) m.Tick(.0500001);
      lock(m,1);
      m.Tick(.0500001);
      assert(!m.State().Running() && g.Outcome==EEscape::Defeat); // both on the chain and nobody outside: over, not stuck
      continue;
    }
    g.Escape(1);
    for (int i=0;i<60 && !g.Crew[1].Standing();++i) m.Tick(.0500001);
    if (way==1) { g.Crew[1].cell=M::Panel; assert(m.Do(1,A::Use) && !m.State().Caged(0)); }
    else { g.Crew[1].cell=Dock::Neighbor(m.Cage(),Dock::Down); assert(g.Rescue(1,0)); for (int i=0;i<20*30 && m.State().Caged(0);++i) g.Step(.05,false,0); assert(!m.State().Caged(0)); }
    m.Tick(.0500001);
    lock(m,0);
    assert(!m.Tricks().Chained(0)); // a friend let him out: the grudge is settled
  }
}
// A connection that drops does not end the night on the spot, and one that never comes back does not hang it either.
static void dropout() {
  M m=night(5,2);
  lock(m,0);
  assert(work(m,0,T::Squeeze)>=M::Alone*.05-1); // a friend is on his feet: 45 s first
  for (int i=0;i<60 && !m.State().Crew[0].Standing();++i) m.Tick(.0500001);
  lock(m,0);
  assert(m.Tricks().Chained(0));
  lock(m,1);
  m.Connect(1,false);
  int t=0;
  for (;m.State().Running() && t<4000;++t) m.Tick(.0500001);
  assert(t>=M::Alone-3 && t<=M::Alone+3 && m.State().Outcome==EEscape::Defeat);
}
static void he() {
  // The door hits the floor and he comes to see. And whoever waits in there is not beaten.
  int came=0,runs=0;
  for (unsigned seed=0;seed<24;++seed) {
    M m=night(seed,1);
    for (int i=0;i<420;++i) m.Tick(.0500001);
    if (!m.State().Crew[0].Standing()) continue;
    lock(m,0);
    if (work(m,0,T::Hinge)<0) continue;
    ++runs;
    for (int i=0;i<3;++i) m.Tick(.0500001);
    came+=m.Alert()==EFiscalState::Investigate || Dock::FFloor::Den(m.Guard());
    for (int i=0;i<160 && Dock::FFloor::Den(m.State().Crew[0].cell);++i) { m.Tick(.0500001); assert(!m.State().Crew[0].Fallen() && !m.State().Caged(0)); }
  }
  std::printf("the door falls: he turned round for %d of %d\n",came,runs);
  assert(runs>10 && came==runs);
}
static void bots() {
  int spent[int(T::Count)]={},nights=0;
  for (unsigned seed=0;seed<60;++seed) {
    Tr t;
    t.Start(seed);
    unsigned dice=seed+1;
    for (int i=0;i<20*120 && t.Hope(0);++i) { dice=dice*1664525u+1013904223u; if (const int push=t.Next(0,dice>>8); push>=0) t.Push(0,push); t.Tick(); }
    nights+=!t.Hope(0);
    for (int k=1;k<int(T::Count);++k) spent[k]+=t.Used(T(k));
  }
  assert(nights==60 && spent[1]==60 && spent[2]==60 && spent[3]==60); // a computer knows how to finish each of them
}
}
int main() {
  using namespace deubicho;
  std::setvbuf(stdout,nullptr,_IONBF,0);
  key(); squeeze(); hinge(); refusals(); bots(); inside(); chain(); dropout(); he();
  std::puts("cage tricks ok");
}
