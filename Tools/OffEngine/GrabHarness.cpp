// DEU BICHO! — Gabriel Teodoro / GATEON Games
// How each of them catches you (Rules/Grab.h): every catch of a whole night is told to the engine with who, how and whom,
// the Fiscal's has four faces, and during his wind-up the sign of what is coming is there to play. Nothing here changes who escapes.
#include "Crews.h"
#include <cstring>
using deubicho::ECatch;
using deubicho::CatchTable;
using deubicho::EMode;

int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  for (int k=1;k<int(ECatch::Count);++k) {
    const auto& c=CatchTable[k];
    assert(*c.what && *c.tell && *c.sound && c.close>0 && c.close<=15 && c.hold>=1 && c.hold<=1.6); // short: the cage is waiting
  }
  using deubicho::FiscalCatch;
  assert(FiscalCatch(true,true,true)==ECatch::Locker && FiscalCatch(false,true,true)==ECatch::Shelf);
  assert(FiscalCatch(false,false,true)==ECatch::Back && FiscalCatch(false,false,false)==ECatch::Face);
  for (int k=0;k<6;++k) assert(deubicho::OfRoster(k)==ECatch(int(ECatch::Watchman)+k));
  assert(deubicho::OfRoster(6)==ECatch::None);

  // Whole nights as the game plays them: every catch is told once, to a raccoon that is there, and his tell plays before his.
  int seen[int(ECatch::Count)]={},told=0,windups=0,tells=0;
  for (EMode mode:{EMode::Intern,EMode::Overtime,EMode::Audit}) for (unsigned seed=0;seed<8;++seed) {
    deubicho::Tuning how;
    how.opener=120; how.dawn=28.6; how.lineup=true;
    M m;
    m.Start(seed,4,how,1,mode);
    Player player; player.luck=seed*7919u+13;
    B bots[4];
    for (int b=1;b<=3;++b) bots[b].Start(b,K(int(seed+unsigned(b)*5u)%6),seed);
    int last=-1;
    for (int t=1;t<20*60*20 && m.State().Running();++t) {
      player.Turn(m,Human::Plays,t);
      for (int b=1;b<=3;++b) obey(m,b,bots[b].Think(m));
      m.Tick(.05);
      if (m.Act()==EFiscalAct::Strike) { ++windups; tells+=m.Coming()!=ECatch::None; }
      const auto& c=m.Caught();
      if (c.tick==last) continue;
      assert(c.how!=ECatch::None && m.State().Valid(c.victim) && c.tick>last);
      last=c.tick; ++told; ++seen[int(c.how)];
    }
  }
  int kinds=0,fiscal=0;
  for (int k=1;k<int(ECatch::Count);++k) { kinds+=seen[k]>0; fiscal+=k<=int(ECatch::Shelf) && seen[k]>0; std::printf("%-58s %d\n",CatchTable[k].what,seen[k]); }
  std::printf("%d catches told, %d kinds, %d of the Fiscal's 4; his tell in %d of %d wind-up ticks\n",told,kinds,fiscal,tells,windups);
  assert(told>50 && kinds>=8 && fiscal>=2 && windups>0 && tells==windups);
  std::printf("GrabHarness passed\n");
}
