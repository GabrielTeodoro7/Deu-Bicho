// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The way out, with the front door shut until 04:36 as the game plays it: when the door opens, how long the crew waits at it,
// how long from opening to the van, who is left in the cage, and how many nights never open the door at all. Also 04:12, for comparison.
#include "Crews.h"
#include <future>
#include <vector>
using deubicho::EMode;
using HM=deubicho::HappyMart;

struct Exit { bool won=false,opened=false; double open=-1,out=-1,end=0,waited=0; int escaped=0,caged=0,dead=0,standing=0,atVan=0,inside=0; double unpowered=0,danger=0,openTime=0; EEscape how{}; };
static Exit night(unsigned seed,EMode mode,double dawn) {
  deubicho::Tuning how;
  how.opener=120; how.dawn=dawn; how.lineup=true; // as HappyMartState.cpp starts the night
  M m;
  m.Start(seed,4,how,1,mode);
  Player player; player.luck=seed*7919u+13;
  B bots[4];
  for (int b=1;b<=3;++b) bots[b].Start(b,K(int(seed+unsigned(b)*5u)%6),seed);
  Exit r;
  for (int t=1;t<20*60*20 && m.State().Running();++t) {
    player.Turn(m,Human::Plays,t);
    for (int b=1;b<=3;++b) obey(m,b,bots[b].Think(m));
    m.Tick(.05);
    const double now=(m.Hour()-23)*m.Length()/7;
    const auto& g=m.State();
    // Food and tape done, somebody standing by the van, and the door still shut: waiting for 04:36.
    if (m.Gate()==HM::EGate::Shut && g.Round.bExitOpen && g.Evidence) for (int i=0;i<g.Humans;++i) if (g.Crew[i].cell==HM::Exit) { r.waited+=.05; break; }
    if (m.Gate()==HM::EGate::Leave && r.open<0) r.open=now;
    if (m.Gate()==HM::EGate::Leave) { r.openTime+=.05; r.unpowered+=!g.Power.powered(decltype(g.Power)::Circuit::Exit)*.05; r.danger+=(m.Alert()==EFiscalState::Chase)*.05; }
    r.end=now;
  }
  const auto& g=m.State();
  r.won=g.Round.Result==EHeistResult::Won; r.opened=r.open>=0; r.how=g.Outcome;
  for (int i=0;i<g.Humans;++i) { r.escaped+=g.Crew[i].state==S::Extracted; r.caged+=g.Caged(i); r.dead+=g.Crew[i].state==S::Dead; r.standing+=g.Crew[i].Standing(); r.atVan+=g.Crew[i].cell==HM::Exit; r.inside+=g.Crew[i].inside; }
  if (r.won) r.out=r.end;
  return r;
}

int main(int argc,char**) {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  const int seeds=24;
  const bool loud=argc>1; // any argument: one line for every night lost after the door opened
  for (double dawn:{28.6,28.2}) for (EMode mode:{EMode::Intern,EMode::Overtime,EMode::Audit}) {
    std::vector<std::future<Exit>> jobs;
    for (int s=0;s<seeds;++s) jobs.push_back(std::async(std::launch::async,night,unsigned(s),mode,dawn));
    int opened=0,wins=0,all4=0,left=0,emergency=0,shut=0; double open=0,run=0,runMax=0,wait=0,waitMax=0,openLow=1e9;
    for (auto& j:jobs) {
      const Exit r=j.get();
      if (r.opened) { ++opened; open+=r.open; openLow=std::min(openLow,r.open); }
      else shut+=!r.won;
      wait+=r.waited; waitMax=std::max(waitMax,r.waited);
      if (r.won) {
        ++wins; all4+=r.escaped==4; left+=r.caged; emergency+=r.how==EEscape::Emergency;
        if (r.opened) { run+=r.out-r.open; runMax=std::max(runMax,r.out-r.open); assert(r.out>=r.open); }
        if (r.opened) assert(r.escaped>0); // never an empty van
      }
      if (loud && r.opened && !r.won) std::printf("  lost after the door opened: seed %d outcome %d at %.1f min, %d dead, %d caged, %d standing, %d at the van; door open %.0f s, exit unpowered %.0f s, danger %.0f s\n",int(&j-&jobs[0]),int(r.how),r.end/60,r.dead,r.caged,r.standing,r.atVan,r.openTime,r.unpowered,r.danger);
      if (r.won && !r.opened) assert(r.how==EEscape::Emergency); // only the emergency way out skips the door
    }
    std::printf("%s %-8s door opened %2d/%d (at %.1f min, earliest %.1f), won %2d (all 4 out %d, left caged %d, emergency %d), "
                "door to van %.1f s avg / %.0f s max, waiting at the van before 04:36 %.0f s avg / %.0f s max, never opened and lost %d\n",
                dawn>28.4 ? "04:36" : "04:12",deubicho::ModeTable[int(mode)].name,opened,seeds,opened ? open/opened/60 : 0.,opened ? openLow/60 : 0.,wins,all4,left,emergency,
                wins ? run/std::max(1,wins-emergency) : 0.,runMax,wait/seeds,waitMax,shut);
  }
  std::puts("ExitHarness: the way out at 04:36 and 04:12, nobody leaves an empty van");
}
