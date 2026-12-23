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
    for (int t=1;t<12000 && m.State().Running();++t) {
      if (human==Human::Idle || t%2) player.Turn(m,human,t); // half as fast as the simulated expert
      for (int b=1;b<=bots;++b) obey(m,b,crew[b].Think(m));
      m.Tick(.05);
      for (int i=0;i<=bots;++i) {
        const bool in=m.State().Caged(i);
        if (in && !since[i]) { since[i]=t; r.again+=t-out[i]<20*20; }
        if (!in && since[i]) { r.stays.push_back((t-since[i])*.05); since[i]=0; out[i]=t; }
      }
      if (t==20*200) r.food+=double(m.State().TotalDelivered())/seeds;
    }
    for (int i=0;i<=bots;++i) if (since[i]) ++r.left;
  }
  std::sort(r.stays.begin(),r.stays.end());
  return r;
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  for (const auto& [name,human,bots]:{std::tuple{"slow player, 2 bots",Human::Plays,2},{"idle player, 2 bots",Human::Idle,2},{"slow player, 1 bot",Human::Plays,1},{"slow player, alone",Human::Plays,0}}) {
    const auto r=watch(human,bots,96);
    const auto at=[&](double q) { return r.stays.empty() ? 0 : r.stays[std::size_t(q*double(r.stays.size()-1))]; };
    std::printf("%-20s %3d stays, median %4.1f s, nine in ten under %4.1f s, back inside within 20 s %d, still inside at the end %d, food after 3 min %.1f\n",name,int(r.stays.size()),at(.5),at(.9),r.again,r.left,r.food);
    assert(r.stays.size()>20 && at(.5)<=(bots ? 25 : 45) && at(.9)<=(bots ? 60 : 90));
    assert(r.again*20<=int(r.stays.size()));
    if (bots) assert(r.food>=(human==Human::Idle ? 3 : 4));
  }
}
