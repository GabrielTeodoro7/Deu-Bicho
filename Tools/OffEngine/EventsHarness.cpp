// DEU BICHO! — Gabriel Teodoro / GATEON Games
// What each of the director's events does to a real night, on whole simulated nights.
#include "Crews.h"
#include <cstring>
using deubicho::Director;
using deubicho::EEvent;
using E=EEvent;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  int seen[deubicho::Events+1]={},toggled=0,doubled=0,visits=0,paid=0,freed=0,debts=0,held=0,wet=0,storm=0;
  for (unsigned seed=0;seed<96;++seed) for (int night:{1,5}) {
    M m;
    deubicho::Tuning quiet;
    quiet.events=false;
    m.Start(seed,3,quiet,night); assert(m.Night().event==E::None);
    m.Start(seed,3,{},night);
    Player player;
    player.luck=seed*7919u+13;
    B bots[4];
    for (int b=1;b<3;++b) bots[b].Start(b,K((seed+unsigned(b))%6),seed);
    int guests=0,shelfValue=0,door=0,favour=0;
    bool wasShut=false;
    while (m.State().Running()) {
      const auto before=m.State();
      const auto here=[&] { return m.Blind().Here()+2*m.Promo().Here()+4*m.Above().Here()+8*(m.Doll().act!=EMannequinAct::Away); };
      const int in=here();
      wasShut=m.DoorClosed();
      player.Turn(m,Human::Plays,1+int(m.Hour()*1000));
      for (int b=1;b<3;++b) obey(m,b,bots[b].Think(m));
      wasShut=m.DoorClosed();
      const int fined=m.Fined(),delivered=m.State().TotalDelivered(),target=m.State().Round.LootTarget;
      const int clock=m.ClockedIn();
      m.Tick(.05);
      const bool five=(m.ClockedIn()&~clock)>>deubicho::Beasts&1; // the guest of five o'clock: he comes by the clock, not by the director, and stays
      const Director& d=m.Night();
      const auto& g=m.State();
      assert(m.Wade()>=.75 && m.Wade()<=1 && m.Dead()==d.On(E::TorchesOut));
      for (int e=1;e<=deubicho::Events;++e) seen[e]+=d.Began(E(e));
      if (m.Dead()) for (int i=0;i<3;++i) assert(!m.Narrow(i));
      wet+=m.Wade()<.8; storm+=d.Hearing()<.6;
      // A visitor comes and goes. Whoever belonged to the night stays.
      if (d.Began(E::Intruder)) { guests=in; assert(here()==(in|1<<d.target) && !(in>>d.target&1)); ++visits; }
      if (d.Ended(E::Intruder)) assert(here()==guests);
      if (five) { assert((here()&in)==in && here()!=in); guests|=here()&~in; }
      else if (!d.Began(E::Intruder) && !d.Ended(E::Intruder)) assert(here()==in);
      const auto value=[&](int id) { return g.Loot.Items[g.Loot.Find(id)].Value; };
      if (d.Began(E::Promo)) { shelfValue=before.Loot.Items[before.Loot.Find(d.target)].Value; assert(value(d.target)==2*shelfValue); ++doubled; }
      if (d.Ended(E::Promo) && g.Loot.Items[g.Loot.Find(d.target)].State==ELootState::World) assert(value(d.target)==shelfValue);
      if (d.Began(E::Doors)) door=1;
      if (wasShut!=m.DoorClosed()) { assert(door); ++toggled; for (int i=0;i<3;++i) assert(g.Crew[i].cell!=M::Door); assert(m.Guard()!=M::Door); }
      if (door && !d.On(E::Doors) && d.event!=E::Doors) door=0;
      if (d.On(E::ExitBlocked)) {
        ++held;
        assert(g.Progress()==0 && g.Round.Result!=EHeistResult::Won);
        for (int i=0;i<3;++i) if (g.Crew[i].cell==M::Exit) assert(!m.Do(i,A::Emergency) && !g.Crew[i].inside);
      }
      if (m.Fined()>fined) assert(g.TotalDelivered()<delivered+Director::Reward); // somebody was locked up: food goes back to the shelves
      else if (d.Ended(E::Stranger) && d.kept) { if (d.frees && g.TotalDelivered()==delivered) ++freed; else { assert(g.TotalDelivered()==delivered+Director::Reward); ++paid; } }
      else assert(g.TotalDelivered()==delivered);
      if (d.Began(E::Contract)) { assert(g.Round.LootTarget==std::max(1,target+d.quota) && m.Favour()==favour+d.debt); favour=m.Favour(); ++debts; }
      else assert(g.Round.LootTarget==target && m.Favour()==favour);
      if (d.On(E::Impostor) && d.Left()<30) { m.Unmask(); assert(!d.On(E::Impostor)); }
      const auto phase=d.phase; if (!d.On(E::Impostor)) m.Unmask(); assert(d.phase==phase); // nobody to unmask
    }
  }
  std::printf("events:");
  for (int e=1;e<=deubicho::Events;++e) std::printf(" %d",seen[e]);
  std::printf("\n%d doors, %d sales, %d visitors, stranger paid %d and opened %d, %d contracts, dock shut %.0f s, deep water %.0f s, deaf %.0f s\n",toggled,doubled,visits,paid,freed,debts,held*.05,wet*.05,storm*.05);
  for (int e=1;e<=deubicho::Events;++e) assert(seen[e]>4);
  assert(toggled>50 && paid>3 && debts>4 && wet>1000 && storm>1000);
}
