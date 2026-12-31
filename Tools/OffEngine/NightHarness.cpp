// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The whole night with the game's own opener: 2 minutes of nothing but the virus, every monster at its hour, and how long the night lasts.
// It also plays the same nights with the front door shut until 04:36 (Tuning::dawn), the option that makes every escape 12 to 15 minutes.
// Both with Tuning::lineup, as the game: all ten monsters every night, each mode bringing them its own way.
#include "Crews.h"
using deubicho::EMode;
using deubicho::Roster;
using deubicho::Lineup;
constexpr int Faces=deubicho::Beasts+5; // the six, the guest of five o'clock, the old four

struct Run { bool won=false; double seconds=0,first=1e9,scare=1e9; double in[Faces]; };
static Run night(unsigned seed,EMode mode,double dawn) {
  deubicho::Tuning how;
  how.opener=120; how.dawn=dawn; how.lineup=true; // as HappyMartState.cpp starts the night
  M m;
  m.Start(seed,4,how,1,mode);
  Player player; player.luck=seed*7919u+13;
  B bots[4];
  for (int b=1;b<=3;++b) bots[b].Start(b,K(int(seed+unsigned(b)*5u)%6),seed);
  Run r;
  for (double& x:r.in) x=-1;
  int had=0;
  for (int t=1;t<20*60*20 && m.State().Running();++t) {
    player.Turn(m,Human::Plays,t);
    for (int b=1;b<=3;++b) obey(m,b,bots[b].Think(m));
    m.Tick(.05);
    const double now=(m.Hour()-23)*m.Length()/7; // seconds since the doors locked
    const int in=m.ClockedIn();
    for (int k=0;k<Faces;++k) if ((in>>k&1) && !(had>>k&1)) r.in[k]=now;
    had=in;
    // Anything that comes for them: the Fiscal off his round, a monster clocking in, a blow.
    bool woke=m.Alert()!=EFiscalState::Patrol || in;
    for (int i=0;i<4;++i) woke|=m.State().Crew[i].state!=S::Healthy;
    if (woke) r.first=std::min(r.first,now);
    if (m.Glitched().kind!=deubicho::EVirus::None) r.scare=std::min(r.scare,now);
    r.seconds=now;
  }
  r.won=m.State().Round.Result==EHeistResult::Won;
  return r;
}

int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  const int seeds=24; // 12 is too few: each crew is one coin toss at the door
  int alive[3]={};
  for (double dawn:{0.,28.6}) for (EMode mode:{EMode::Intern,EMode::Overtime,EMode::Audit}) {
    std::vector<std::future<Run>> jobs;
    for (int s=0;s<seeds;++s) jobs.push_back(std::async(std::launch::async,night,unsigned(s),mode,dawn));
    int wins=0,scared=0,full=0; double sum=0,low=1e9,high=0,out=0;
    for (auto& j:jobs) {
      const Run r=j.get();
      assert(r.first>=120); // the opener: nobody is touched, chased or met by a monster for 2 minutes
      scared+=r.scare<120;
      // Each one clocks in at its hour: 128.6 s a shift hour, a second of slack for the 20-tick beat.
      const auto& line=Lineup[int(mode)];
      for (int k=0;k<deubicho::Beasts;++k) if (Roster[k].hour && r.in[k]>=0) assert(std::abs(r.in[k]-(Roster[k].hour-line.early-23)*900./7)<1.06); // the 20-tick beat and the rounding of the hour
      double last=0; // every one of the ten comes in a night that lasts past the last of them
      for (int k=0;k<deubicho::Beasts;++k) if (Roster[k].hour) last=std::max(last,Roster[k].hour-line.early);
      for (int k=0;k<4;++k) {
        last=std::max(last,line.guest[k]);
        if (r.in[deubicho::Beasts+1+k]>=0) assert(std::abs(r.in[deubicho::Beasts+1+k]-(line.guest[k]-23)*900./7)<1.06); // the 20-tick beat and the rounding of the hour
      }
      if (r.seconds>(last-23)*900./7+1.06) {
        for (int k=0;k<deubicho::Beasts;++k) assert(!Roster[k].hour || r.in[k]>=0);
        for (int k=0;k<4;++k) assert(r.in[deubicho::Beasts+1+k]>=0);
        ++full;
      }
      if (r.won) { ++wins; out+=r.seconds; if (dawn>0) assert(r.seconds>=12*60 && r.seconds<=15*60); }
      sum+=r.seconds; low=std::min(low,r.seconds); high=std::max(high,r.seconds);
    }
    std::printf("%s, door %s: %d of %d out alive (in %.1f min on average), the night %.1f to %.1f min (%.1f on average), a virus scare in the opener %d of %d, all ten met in %d\n",
                deubicho::ModeTable[int(mode)].name,dawn>0 ? "shut until 04:36" : "as today",wins,seeds,wins ? out/wins/60 : 0.,low/60,high/60,sum/seeds/60,scared,seeds,full);
    assert(scared>=seeds*3/4); // the virus' first one comes 70 to 115 s in; only a crew it cannot fool misses it
    if (dawn==0) assert(wins>0); else alive[int(mode)]=wins;
  }
  assert(alive[0]>alive[1] && alive[1]>alive[2] && alive[2]>0); // hard is hard, but somebody gets out
  std::printf("NightHarness passed\n");
}
