// A player who walks freely, runs from O Fiscal and hides. Measures how fair a night is.
#include "HappyMart.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>
using M=deubicho::HappyMart;
using P=deubicho::Point;
using A=M::Command;
using S=ECrewStatus;
struct Night { bool won=false; int chases=0,blows=0,caught=0,escapes=0; double seconds=0,firstChase=-1; };

static Night play(unsigned seed,bool flees,int night=1) {
  M m;
  m.Start(seed,1,{},night);
  Night n;
  bool chased=false;
  int chop=0,strike=0,guest=0,beast=0,refuge=-1,since=0,known=m.Guard();
  unsigned luck=seed*7919u+13;
  P was=m.Body();
  auto state=m.State().Crew[0].state;
  for (int t=1;t<20000 && m.State().Running();++t) {
    const auto& g=m.State();
    const auto& me=g.Crew[0];
    const Dock::FFloor f=m.Map();
    if (me.Fallen() || (m.CanPick(0) && Dock::Manhattan(m.Guard(),m.Cage())>8)) m.Do(0,A::Self); // his steps have to fade first
    const bool danger=m.Alert()==EFiscalState::Chase;
    int goal=g.Bags[0].Carried || m.Gate()!=M::EGate::Leave ? M::Drop : M::Exit;
    // Light only when it is needed: for the tape, and to open the dock once the food is in.
    const bool dark=!g.Power.powered(M::C::Lights);
    if (!g.Evidence) goal=dark ? M::Switch : M::Security;
    else if (dark && g.Round.bExitOpen && !g.Bags[0].Carried) goal=M::Switch;
    else if (g.Bags[0].Carried<5 && g.TotalDelivered()+g.Bags[0].Carried<g.Round.LootTarget) { // a trip is long: the pack comes back full
      const auto& far=f.Route(me.cell);
      int best=999;
      for (int i=0;i<g.Loot.Count;++i) {
        const int c=g.Loot.Items[i].Cell;
        if (c>=0 && !g.Loot.Items[i].bHeavy && far.Valid(c) && far.Distance[c]<best) { best=far.Distance[c]; goal=c; }
      }
    }
    // Human limits: .8 s to react, no sight through shelves, one bad turn in four.
    since=danger ? since+1 : 0;
    if (f.Clear(m.Guard(),me.cell) || t%60==0) known=m.Guard();
    if (!danger) refuge=-1;
    else if (flees && since>16 && t%12==0) {
      luck=luck*1664525u+1013904223u;
      const bool panic=(luck>>16)%4==0;
      const auto &his=f.Route(known),&mine=f.Route(me.cell);
      int best=-999;
      for (int c=0;c<Dock::Count;++c) if (his.Valid(c) && mine.Valid(c) && mine.Distance[c]<=28 && (panic || mine.Distance[c]<his.Distance[c])) {
        const int score=3*std::min(his.Distance[c]+0,28)-2*mine.Distance[c]+(f.Clear(known,c)?0:9)+(c==refuge?3:0)+(panic?int((luck>>20)+c*37)%23:0);
        if (score>best) { best=score; refuge=c; }
      }
    }
    if (refuge>=0) goal=refuge;
    if ((me.Standing() || me.Fallen()) && !(m.Climbing(0)>0)) {
      const auto& route=f.Route(goal);
      const P here=m.Stands(0);
      const int next=me.cell==goal ? goal : route.Valid(me.cell) ? route.Step(me.cell) : me.cell;
      const bool ladder=Dock::Floor(next)!=Dock::Floor(me.cell);
      P to=M::Centre(ladder ? me.cell : next);
      const double left=std::hypot(to.x-here.x,to.y-here.y);
      const bool near=known==m.Guard() && std::hypot(here.x-m.Body().x,here.y-m.Body().y)<900;
      const auto pace=refuge>=0 && !m.Winded(0) ? EStealthMove::Run : near && !danger ? EStealthMove::Crouch : EStealthMove::Walk;
      const double go=std::min(left,.05*m.Wade()*(me.Fallen() ? M::CrawlPace : M::Pace(pace)*M::Burden(g.Bags[0].Carried)));
      if (left>1) m.Place(0,here.x+(to.x-here.x)*go/left,here.y+(to.y-here.y)*go/left,pace,true);
      else if (ladder && me.Standing()) m.Do(0,A::Climb);
      else {
        m.Place(0,here.x,here.y,pace,false);
        if (me.cell==goal && refuge<0 && goal!=M::Exit && !(goal==M::Drop && !g.Bags[0].Carried)) m.Do(0,A::Use);
      }
    }
    m.Tick(.05);
    const P now=m.Body();
    assert(Dock::FFloor{}.Open(M::CellAt(now)) && M::CellAt(now)==m.Guard());
    assert(Dock::RuleFloor(now.y)!=Dock::RuleFloor(was.y) ? std::hypot(now.x-was.x,Dock::WorldY(now.y)-Dock::WorldY(was.y))<8.1 : std::hypot(now.x-was.x,now.y-was.y)<=20.76); // on foot, or straight up a ladder
    if (t<=400) assert(now.x==was.x && now.y==was.y);
    was=now;
    const auto next=m.State().Crew[0].state;
    if (next!=state && (next==S::Wounded || next==S::Downed || next==S::Captured)) {
      assert(strike>=10 || chop>=11 || guest>=8 || beast>=8 || m.State().Caged(0) || m.Warmth(0)==deubicho::Frost::Again); // the cold warns with his teeth. Never without a readable wind-up; the store collecting him off the floor is not a blow
      ++(next==S::Captured ? n.caught : n.blows);
    }
    strike=m.Act()==EFiscalAct::Strike ? strike+1 : 0;
    guest=m.Doll().act==EMannequinAct::Strike || m.Above().act==EDanglerAct::Lower || m.Above().act==EDanglerAct::Snatch ? guest+1 : 0; // a visitor has a wind-up of its own
    bool aims=false; for (int k=0;k<deubicho::Beasts;++k) aims|=m.Of(k).Hunting() && m.Of(k).mark==0;
    beast=aims ? beast+1 : std::max(0,beast-4); // one of the six has him marked: Warn, then the hunt, always in this order
    chop=m.Blind().act==EButcherAct::Strike ? chop+1 : 0;
    state=next;
    const bool chase=m.Alert()==EFiscalState::Chase;
    if (chase && !chased) { ++n.chases; if (n.firstChase<0) n.firstChase=t*.05; assert(m.Act()==EFiscalAct::Notice || m.Act()==EFiscalAct::Strike); }
    if (!chase && chased && next!=S::Captured) ++n.escapes;
    chased=chase;
    n.seconds=t*.05;
  }
  n.won=m.State().Round.Result==EHeistResult::Won;
  return n;
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  int wins[2]={};
  for (int flees=0;flees<2;++flees) {
    double seconds=0,first=0;
    int chases=0,blows=0,caught=0,escapes=0,seen=0;
    for (unsigned seed=0;seed<256;++seed) {
      const auto n=play(seed,flees);
      wins[flees]+=n.won; seconds+=n.seconds; chases+=n.chases; blows+=n.blows; caught+=n.caught; escapes+=n.escapes;
      if (n.firstChase>=0) { ++seen; first+=n.firstChase; }
    }
    std::printf("%s: %d/256 wins, %.0f s a night, first chase at %.0f s in %d nights, %.1f chases, %.0f%% shaken off, %.1f blows, %.1f caught\n",
      flees?"runs away":"ignores him",wins[flees],seconds/256,first/std::max(1,seen),seen,chases/256.,100.*escapes/std::max(1,chases),blows/256.,caught/256.);
  }
  int third=0;
  for (unsigned seed=0;seed<256;++seed) third+=play(seed,true,3).won;
  std::printf("night 3, with the butcher: %d/256 wins\n",third);
  assert(third>=90 && third<wins[1]); // harder, never hopeless, even for a player who does not know his rule
  assert(wins[0]*5<=256*3 && wins[1]>=wins[0]*3/2); // whoever never runs loses about half the nights
  assert(wins[1]>=205); // a careful player can always make it out
}
