// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Four ways to work the night shift. The rule only each one has, and how often the same simulated crews get out alive.
#include "Crews.h"
#include <cstring>
using deubicho::EMode;
using deubicho::ModeTable;
static void run(M& m,double s) { for (int i=0;i<int(s*20+.5);++i) m.Tick(.0500001); }
static int guests(const M& m) { return m.Blind().Here()+m.Promo().Here()+m.Above().Here()+(m.Doll().act!=EMannequinAct::Away); }
static size_t letters(const char* s) { size_t n=0; for (;*s;++s) n+=(*s&0xC0)!=0x80; return n; }

static void identity() {
  for (const auto& i:ModeTable) {
    assert(letters(i.name)<=14 && letters(i.title)<=24 && letters(i.line)<=60);
    for (const char* r:{i.rule1,i.rule2,i.rule3}) assert(letters(r)<=48);
  }
  M m,n;
  // A number from outside never leaves the table, and leaving it out is the usual night.
  m.Start(3,1,{},1,EMode(9)); assert(m.Mode()==EMode::BlackFriday);
  m.Start(3,1,{},1,EMode(-1)); assert(m.Mode()==EMode::Intern);
  m.Start(3,1); assert(m.Mode()==EMode::Overtime && m.Length()==ModeTable[1].length && !m.Humming());

  // Intern: whistles on his round, never in a hurry, and the torch stays cool.
  m.Start(3,1,{},1,EMode::Intern); n.Start(3,1);
  assert(m.Tosses(0)==3 && !m.Humming());
  m.Lamp(0,true,true);
  double slow=0,usual=0;
  int hums=0;
  for (int i=0;i<20*60;++i) {
    const P a=m.Body(),b=n.Body();
    m.Tick(.0500001); n.Tick(.0500001);
    if (Dock::RuleFloor(a.y)==Dock::RuleFloor(m.Body().y)) slow=std::max(slow,deubicho::Walker::Gap(a,m.Body())); // the top of a ladder is not a step
    if (Dock::RuleFloor(b.y)==Dock::RuleFloor(n.Body().y)) usual=std::max(usual,deubicho::Walker::Gap(b,n.Body()));
    hums+=m.Humming();
    assert(!n.Humming() && m.Charge(0)==1);
    if (m.Humming()) assert(m.Alert()==EFiscalState::Patrol);
  }
  std::printf("intern: hums %d ticks of a minute, fastest step %.1f against %.1f\n",hums,slow,usual);
  assert(m.Narrow(0) && hums>100 && slow<usual*.95);

  // Audit: one more monster each night until all four are in, and a shelf that lost something gets a visit.
  for (int night=1;night<9;++night) {
    m.Start(3,1,{},night); n.Start(3,1,{},night,EMode::Audit);
    assert(guests(n)==std::min(4,guests(m)+1));
  }
  int counted=0,chance=0,tries=0;
  for (unsigned seed=0;seed<72;++seed) for (int audit=0;audit<2;++audit) {
    m.Start(seed,1,{},1,audit ? EMode::Audit : EMode::Overtime);
    run(m,21);
    int shelf=-1;
    for (int i=0;i<m.State().Loot.Count && shelf<0;++i) if (const auto& it=m.State().Loot.Items[i]; M::Shelved(it) && !it.bHeavy && Dock::Manhattan(it.Cell,m.Guard())>9 && Dock::Manhattan(it.Cell,m.Guard())<40) // on his floor: the ladders would only add minutes
       shelf=it.Cell;
    if (shelf<0) continue;
    const P at=M::Spot(shelf),mid=M::Centre(shelf);
    m.Place(0,(at.x+mid.x)/2,(at.y+mid.y)/2,EStealthMove::Crouch,false);
    if (!m.Do(0,A::Use) || !m.State().Bags[0].Carried) continue;
    const P away=M::Centre(M::Exit);
    m.Lamp(0,false);
    m.Place(0,away.x,away.y,EStealthMove::Crouch,false);
    tries+=audit;
    bool came=false;
    for (int i=0;i<20*50 && !came;++i) { m.Tick(.0500001); came=m.Guard()==shelf; }
    (audit ? counted : chance)+=came;
  }
  std::printf("inventory: he checked %d of %d robbed shelves within 50 s (%d by chance on a usual night)\n",counted,tries,chance);
  assert(tries>30 && counted>=tries*4/5 && chance*2<counted);

  // Black Friday: two thirds of the night, half of the food, all of them at once, and a generator on its last legs.
  m.Start(3,1,{},1,EMode::BlackFriday); n.Start(3,1);
  assert(guests(m)==4 && m.Length()<=n.Length()*2/3 && m.State().Round.LootTarget==(n.State().Round.LootTarget+1)/2);
  assert(!m.State().Power.powered(M::C::Lights) && !m.Fading());
  const P sw=M::Centre(M::Switch),hall=M::Centre(M::LockerAt[2].cell);
  const auto hide=[&] { m.Place(0,hall.x,hall.y,EStealthMove::Crouch,false); assert(m.Do(0,A::Use) && m.Locker(0)==2); };
  hide(); run(m,m.Length()/7+1); assert(m.Do(0,A::Use)); // midnight puts the light out by itself
  m.Place(0,sw.x,sw.y,EStealthMove::Walk,false);
  assert(m.Do(0,A::Use) && m.State().Power.powered(M::C::Lights));
  hide();
  m.Lamp(0,false);
  run(m,ModeTable[3].power-7); assert(m.State().Running() && m.State().Power.powered(M::C::Lights) && !m.Fading());
  run(m,2); assert(m.Fading());
  run(m,4); assert(m.State().Power.powered(M::C::Lights));
  run(m,2);  assert(!m.State().Power.powered(M::C::Lights) && !m.Fading() && m.Call()==ECall::Cut);
  double dawn=0;
  for (unsigned seed=0;seed<32;++seed) { m.Start(seed,1,{},1,EMode::BlackFriday); const P in=M::Centre(M::LockerAt[2].cell); m.Place(0,in.x,in.y,EStealthMove::Crouch,false); m.Do(0,A::Use); for (int i=0;i<12100 && m.State().Running();++i) m.Tick(.0500001); assert(!m.State().Running()); dawn=std::max(dawn,m.Hour()); }
  assert(dawn>=29.9); // six in the morning all the same, in half the time
  // The torch: twice as fast to burn out as usual.
  m.Start(3,1,{},1,EMode::BlackFriday); m.Lamp(0,true,true); run(m,2.1); assert(!m.Narrow(0));
  n.Start(3,1); n.Lamp(0,true,true); run(n,2.1); assert(n.Narrow(0));
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  identity();
  constexpr int Seeds=64; // the store is 28 times bigger and so is the night's work: half the nights, and margins read with that noise
  int wins[deubicho::Modes]={};
  for (const auto& [bots,night]:{std::pair{0,1},{0,4},{3,1},{3,4}}) for (int k=0;k<deubicho::Modes;++k) {
    Setup s{Human::Plays,bots,night};
    s.mode=EMode(k);
    const auto r=many(s,Seeds);
    std::printf("%-12s %d bots, night %d: %3d/%d wins, %3.0f s, down %d, caged %d (%d freed by a friend), longest still %.1f s, hidden %.1f s\n",ModeTable[k].name,bots,night,r.wins,Seeds,r.seconds,r.falls,r.taken,r.freed,r.still,r.hid);
    assert(r.still<=20 && r.hid<=60);
    wins[k]+=r.wins;
  }
  std::printf("out alive in %d nights each: %d intern, %d overtime, %d inventory, %d Black Friday\n",Seeds*4,wins[0],wins[1],wins[2],wins[3]);
  assert(wins[0]>wins[1] && wins[1]>wins[2] && wins[2]>wins[3]);
  assert(wins[0]<Seeds*4 && wins[3]>Seeds*4/8); // the easy one can be lost, the joke can be won
}
