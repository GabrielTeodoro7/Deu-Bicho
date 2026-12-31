// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The car park before the night, case by case from the rule in the calendar (Doc "Regra da pré-fase do estacionamento").
#include "Crews.h"
using G=M::EGate;
static M lobby(unsigned seed,int crew) { deubicho::Tuning t; t.lobby=true; M m; m.Start(seed,crew,t); return m; }
static void stand(M& m,int i,int cell) { const P c=M::Centre(cell); m.Place(i,c.x,c.y,EStealthMove::Walk,false); }
static void wait(M& m,int ticks) { for (int t=0;t<ticks;++t) m.Tick(.05); }
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  const int spot=Dock::At(0,29,Dock::Front),in=Dock::At(0,29,Dock::Front-2),far=Dock::At(0,29,Dock::Front+3);
  int back=0;
  for (unsigned seed=0;seed<64;++seed) {
    // 1. Three of four by the door, under a minute: nothing starts and the clock stands still.
    M m=lobby(seed,4);
    const double hour=m.Hour();
    for (int i=0;i<3;++i) stand(m,i,spot);
    wait(m,M::Patience/2);
    assert(m.Gate()==G::Gather && !m.Begun() && m.Missing()==1 && m.Hour()==hour);
    // 3. All four, then one walks off two seconds in: the countdown goes back to zero.
    stand(m,3,spot); wait(m,40); assert(m.Counting());
    stand(m,3,far); wait(m,1); assert(!m.Counting() && m.Gate()==G::Gather);
    // 2. All four for three seconds: the middle door opens; once they are in, the night starts and the doors lock.
    stand(m,3,spot); wait(m,M::Count3+2);
    assert(m.Gate()==G::Enter && !m.Begun() && m.Hour()==hour);
    for (int i=0;i<4;++i) stand(m,i,in);
    wait(m,2);
    assert(m.Begun() && m.Gate()==G::Shut);
    // 7. The hours count from the start of the night, not from the car park.
    wait(m,200); assert(m.Hour()>hour);
    // 5. Waiting for one asleep, the three inside cannot step back out.
    M s=lobby(seed,4);
    for (int i=0;i<3;++i) stand(s,i,spot);
    wait(s,M::Patience+M::Count3+4);
    for (int i=0;i<3;++i) stand(s,i,in);
    wait(s,2);
    assert(s.Begun() && s.Gate()==G::Enter && s.Missing()==1);
    stand(s,0,Dock::At(0,29,Dock::Front-1)); stand(s,0,spot);
    back+=Dock::Outside(s.State().Crew[0].cell);
  }
  // 4. One player and three computer raccoons: the raccoons count, so the player alone at the door starts nothing.
  M b=lobby(7,4);
  stand(b,0,spot); wait(b,M::Patience/2);
  assert(b.Gate()==G::Gather && b.Missing()==3);
  for (int i=1;i<4;++i) stand(b,i,spot);
  wait(b,M::Count3+2); assert(b.Gate()==G::Enter);
  // 6. Gabriel, 26/12: whoever drops in the car park gets a computer raccoon until they are back. The game keeps the
  // line connected (HappyMartState::Leave), so in the rules the seat still counts and is walked to the door like a bot's.
  // Only a line the rules are told is gone stops counting, and then the rest can start without it.
  M k=lobby(9,4);
  for (int i=0;i<3;++i) stand(k,i,spot);
  wait(k,M::Count3+2);
  assert(k.Gate()==G::Gather && k.Missing()==1);
  stand(k,3,spot); wait(k,M::Count3+2); assert(k.Gate()==G::Enter);
  M d=lobby(9,4);
  for (int i=0;i<3;++i) stand(d,i,spot);
  d.Connect(3,false); wait(d,M::Count3+2);
  assert(d.Gate()==G::Enter && d.State().Humans==4 && !d.State().Crew[3].online);
  std::printf("prefase: 7 cases on 64 nights; %d nights let somebody back out while the door waited\n",back);
  assert(back==0);
}
