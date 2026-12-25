// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The six creatures and the virus: a warning before anything that hurts, a way out that works, the right hour, never a crowd on one raccoon.
#include "Crews.h"
#include <cstring>
using namespace deubicho;
using BA=EBeastAct;
static const FHeistSession empty;
struct Room { // one creature, one raccoon, one place
  Dock::FFloor floor;
  Point crew[1];
  bool prey[1]={true},loud[1]={false};
  int food[1]={4};
  Print prints[48];
  int printed=0,now=1000;
  unsigned dice=77;
  bool lit=false,pulled=false;
  int hurt=0,shake=0,steal=0,scan=0,call=0,puddle=0;
  Room() { floor.bTables=true; }
  template<class B> void Step(B& b) {
    BeastWorld w{floor,crew,prey,loud,food,prints,1,printed,++now,lit,pulled,&dice};
    b.Tick(w);
    hurt+=w.hurt>=0; shake+=w.shake>=0; steal+=w.steal>=0; scan+=w.scan>=0; call+=w.call>=0; puddle+=w.puddle>=0;
  }
};
template<class B> static void put(B& b,int cell,double looks=0) { b.guard=cell; b.body=b.aim=Walker::Centre(cell); b.Face(looks); b.stay=9999; b.goal=-1; b.Begin(BA::Roam,999); }
static void powers() {
  const int row=Dock::At(0,26,14);
  // Watchman: a second and a bit in the beam, then the whistle, then him. Behind his back, nothing.
  { Room r; Watchman b; put(b,row); r.crew[0]=Walker::Centre(row+3); b.timer=0;
    for (int t=0;t<Watchman::Fix;++t) { r.Step(b); assert(!r.call && !r.hurt); }
    for (int t=0;t<4;++t) r.Step(b);
    assert(r.call==1);
    for (int t=0;t<200 && !r.hurt;++t) r.Step(b);
    assert(r.hurt==1 && b.act==BA::Rest); }
  { Room r; Watchman b; put(b,row); r.crew[0]=Walker::Centre(row+3);
    for (int t=0;t<10;++t) r.Step(b);
    assert(b.act==BA::Warn); r.crew[0].y+=700; // out of the beam
    for (int t=0;t<60;++t) r.Step(b);
    assert(!r.call && !r.hurt); }
  // Till: beeps whoever stays in view for 1.1 s, never touches.
  { Room r; Till b; put(b,row); r.crew[0]=Walker::Centre(row+4);
    for (int t=0;t<Till::Beep;++t) { r.Step(b); assert(!r.scan); }
    r.Step(b); r.Step(b); assert(r.scan==1 && !r.hurt); }
  { Room r; Till b; put(b,row); r.crew[0]=Walker::Centre(row+4); for (int t=0;t<12;++t) r.Step(b);
    r.crew[0]=Walker::Centre(Dock::At(0,20,16)); for (int t=0;t<60;++t) r.Step(b); assert(!r.scan); }
  // Cart: shivers for 1.3 s. Step away and it bites air; stay and it runs off with you until a friend tugs.
  for (int stays=0;stays<2;++stays) {
    Room r; Cart b; put(b,row); r.crew[0]={Walker::Centre(row).x+110,Walker::Centre(row).y};
    int t=0; while (b.act!=BA::Warn) { r.Step(b); assert(++t<5); }
    if (!stays) r.crew[0].x+=250;
    for (int k=0;k<Cart::Shiver-1;++k) { r.Step(b); assert(!r.hurt && b.act==BA::Warn); }
    r.Step(b); assert(r.hurt==stays && (b.act==BA::Hold)==(stays==1));
    if (stays) { for (int k=0;k<20;++k) r.Step(b); r.pulled=true; r.Step(b); assert(b.act==BA::Rest); } }
  // Janitor: follows footprints to whoever left them, shakes the food out, and never finds who crawled.
  for (int walked=0;walked<2;++walked) {
    Room r; Janitor b; put(b,row); b.timer=0; r.crew[0]=Walker::Centre(row+6);
    if (walked) for (int k=1;k<=6;++k) r.prints[r.printed++]={row+k,990+k};
    bool warned=false; int t=0;
    for (;t<150 && !r.shake;++t) { r.Step(b); warned|=b.act==BA::Warn; if (!walked) { b.goal=-1; b.timer=5; } }
    assert(r.shake==walked && (!walked || (warned && !r.hurt)) && r.puddle>0); }
  // Stocker: 1.6 s of creaking arms, then everything within two and a half metres.
  for (int stays=0;stays<2;++stays) {
    Room r; Stocker b; put(b,row); r.crew[0]={Walker::Centre(row).x+200,Walker::Centre(row).y};
    r.Step(b); assert(b.act==BA::Warn);
    if (!stays) r.crew[0].x+=300;
    for (int k=0;k<Stocker::Creak-1;++k) { r.Step(b); assert(!r.hurt); }
    r.Step(b); assert(r.hurt==stays); }
  // Brood: silence keeps the eggs shut, noise hatches them, they pinch food, light sends them home.
  { Room r; Brood b; put(b,row); r.crew[0]=Walker::Centre(row+2); for (int t=0;t<200;++t) r.Step(b); assert(b.act==BA::Roam);
    r.loud[0]=true; r.Step(b); assert(b.act==BA::Warn); r.loud[0]=false;
    for (int t=0;t<Brood::Crack+60 && !r.steal;++t) r.Step(b);
    assert(r.steal==1 && !r.hurt); r.lit=true; for (int t=0;t<Brood::Dazzle;++t) r.Step(b); assert(b.act==BA::Rest); }
}
static void nights() {
  int tally[Beasts][3]={},guests=0,most=0,crowd=0,runs=0,glitches[int(EVirus::Count)]={},over=0;
  double worst=0;
  for (unsigned seed=0;seed<48;++seed) for (int crew:{1,4}) {
    M m; m.Start(seed,crew);
    Player p; p.luck=seed*7919u+13;
    B bots[4]; for (int b=1;b<crew;++b) bots[b].Start(b,K((seed+unsigned(b))%6),seed);
    int seen=0,kinds=0,in[Beasts+1]={};
    Glitch last;
    int lastEnd=-9999;
    ++runs;
    for (int t=1;t<20000 && m.State().Running();++t) {
      p.Turn(m,Human::Plays,t);
      for (int b=1;b<crew;++b) obey(m,b,bots[b].Think(m));
      Point was[Beasts]; bool here[Beasts]; int floors[Beasts];
      for (int k=0;k<Beasts;++k) { was[k]=m.Of(k).body; here[k]=m.Of(k).Here(); floors[k]=Dock::Floor(m.Of(k).guard); }
      const int before=m.ClockedIn();
      const double charge=m.Charge(0);
      m.Tick(.05);
      for (int k=0;k<=Beasts;++k) if ((m.ClockedIn()&~before)>>k&1) { ++in[k]; const int hour=k<Beasts ? Roster[k].hour : GuestHour; assert(m.Hour()>=hour-.01 && m.Hour()<hour+.6 && *m.Entry()); }
      for (int k=0;k<Beasts;++k) {
        const auto& b=m.Of(k);
        if (!b.Here()) continue;
        kinds|=1<<k;
        assert(Dock::FFloor{}.Open(b.guard) && Dock::FFloor{}.Tile(b.guard)!='H');
        if (Roster[k].hour) assert(m.Hour()>=Roster[k].hour-.01);
        // It walks, climbs, or comes back where nobody was looking. Never a jump in plain sight.
        if (here[k] && Dock::Floor(b.guard)==floors[k] && std::hypot(b.body.x-was[k].x,b.body.y-was[k].y)>15)
          for (int i=0;i<crew;++i) if (m.HeldBy(i)<0 && m.Cargo()!=i) assert(deubicho::Walker::Gap(b.body,m.Stands(i))>1500 && !m.Map().Clear(m.State().Crew[i].cell,b.guard));
        if (b.Hunting() && b.mark>=0) seen|=1<<k;
      }
      for (int i=0;i<crew;++i) { const int n=m.Pursuing(i); most=std::max(most,n); crowd+=n>Pursuers; }
      const auto& g=m.Glitched();
      if (g.kind!=EVirus::None && g.start!=last.start) {
        ++glitches[int(g.kind)];
        assert(g.target>=0 && g.target<crew && m.State().Crew[g.target].Standing() && m.Cargo()<0 && g.start>=lastEnd+20);
        if (g.kind==EVirus::Falha || g.kind==EVirus::Possessao) assert(g.length<=20);
        last=g; lastEnd=g.start+g.length;
      }
      if (g.kind==EVirus::BateriaMente) assert(std::abs(m.Charge(0)-charge)<.02);
      if (m.Infected(0) && m.State().Crew[0].helper>=0) ++over;
    }
    for (int k=0;k<=Beasts;++k) assert(in[k]<=1);
    if (m.Hour()>29.6) for (int k=0;k<Beasts;++k) if (Roster[k].hour) assert(in[k]==1);
    if (m.Hour()>24) assert((kinds&(1<<2)) && (kinds&(1<<5)));
    guests+=in[Beasts];
    for (int k=0;k<Beasts;++k) { tally[k][0]+=kinds>>k&1; tally[k][1]+=seen>>k&1; }
    worst=std::max(worst,m.Hour());
  }
  for (int k=0;k<Beasts;++k) std::printf("%-14s in %d of %d nights, went for somebody in %d\n",Roster[k].name,tally[k][0],runs,tally[k][1]);
  std::printf("guest of five o'clock %d; at most %d after one raccoon (%d ticks over the limit); glitches",guests,most,crowd);
  for (int k=1;k<int(EVirus::Count);++k) { std::printf(" %d",glitches[k]); assert(glitches[k]>3); }
  std::printf("\n");
  assert(!over);
  for (int k=0;k<Beasts;++k) assert(tally[k][1]*(Roster[k].hour>=28 ? 5 : 4)>tally[k][0]); // each of them matters. The last to clock in has two hours of seven
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  for (const auto& i:Roster) { assert(*i.name && *i.form && *i.power && *i.counter && *i.sound && (i.hour ? *i.entry!=0 : !*i.entry)); }
  powers();
  nights();
  Virus a,b; a.Start(5); b.Start(5);
  for (int t=0;t<18000;++t) { a.Tick(t,15,.3,t/4000%2); b.Tick(t,15,.3,t/4000%2); assert(a.now.kind==b.now.kind && a.now.start==b.now.start && a.now.target==b.now.target); }
  a.Start(9); for (int t=0;t<18000;++t) { a.Tick(t,0,1,true); assert(a.now.kind==EVirus::None); } // nobody fair to fool
  std::puts("beasts ok");
}
