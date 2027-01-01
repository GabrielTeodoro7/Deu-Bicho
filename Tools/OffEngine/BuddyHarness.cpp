// One simulated player with one, two or three computer raccoons. Measures whether they help, obey and play fair.
#include "Crews.h"
static Sum print(const char* name,const Setup& s,int seeds) {
  const auto r=many(s,seeds);
  std::printf("%-20s %3d/%d wins, %3.0f s, food %4.1f (bots %2.0f%%), %.2f aids a night, player down %d raised %d, caged %d freed %d, bot blows %.1f, longest still %.1f s, hidden %.1f s, beside a cage %.1f s\n",
    name,r.wins,seeds,r.seconds,double(r.food)/seeds,100.*r.botFood/std::max(1,r.food),double(r.aids)/seeds,r.falls,r.raised,r.taken,r.freed,double(r.blows)/seeds,r.still,r.hid,r.vigil);
  assert(r.still<=12 && r.hid<=60); // never stuck, never hiding for ever
  return r;
}
static bool clash(const M& m,int b) { for (int i=0;i<m.State().Humans;++i) if (i!=b && m.State().Crew[i].cell==m.State().Crew[b].cell) return true; return false; }

// Dropped into plain view, he must change every kind's mind, but not before .4 s nor after 1 s.
static void reflexes() {
  for (int k=0;k<6;++k) {
    int least=99,most=0,noticed=0;
    for (unsigned seed=0;seed<40;++seed) {
      M m;
      m.Start(seed,2);
      B bot;
      bot.Start(1,K(k),seed);
      bot.Order(O::Wait);
      for (int t=0;t<60;++t) { obey(m,1,bot.Think(m)); m.Tick(.05); }
      const Dock::FFloor f=m.Map();
      const int cell=m.State().Crew[1].cell;
      M other=m;
      for (int c=0;c<Dock::Count;++c) if (f.Clear(cell,c) && Dock::Manhattan(cell,c)==2) { body(other).guard=c; body(other).body=M::Centre(c); }
      if (other.Guard()==m.Guard()) continue;
      B calm=bot;
      int t=1;
      while (t<60 && same(calm.Think(m),bot.Think(other))) ++t;
      least=std::min(least,t); most=std::max(most,t); ++noticed;
    }
    std::printf("kind %d reacts to him in plain view after %.2f to %.2f s (%d times)\n",k,(least-1)*.05,(most-1)*.05,noticed);
    assert(noticed>10 && least>=9 && most<=21);
  }
}
static void rescues() {
  int raised=0,freed=0;
  double slowest=0;
  constexpr int Seeds=64;
  for (unsigned seed=0;seed<Seeds;++seed) for (int cage=0;cage<2;++cage) {
    M m;
    m.Start(seed,2);
    B bot;
    bot.Start(1,K(seed%6),seed);
    bot.Order(cage ? O::Follow : O::Wait);
    auto& g=session(m);
    if (cage) { g.OnCaught(0,m.Cage()); g.Crew[0].cell=m.Cage(); } else g.OnDowned(0);
    int t=0;
    for (;t<900 && m.State().Running() && !m.State().Crew[0].Standing();++t) { obey(m,1,bot.Think(m)); m.Tick(.05); }
    if (!m.State().Crew[0].Standing()) continue;
    ++(cage ? freed : raised);
    if (!cage) slowest=std::max(slowest,t*.05);
  }
  std::printf("rescue drill: raised %d/%d (slowest %.1f s), freed from the cage %d/%d\n",raised,Seeds,slowest,freed,Seeds);
  assert(raised==Seeds && slowest<20 && freed>=Seeds*3/4);
}
static void orders() {
  constexpr int Seeds=64;
  int hid=0,power=0,tape=0,dock=0,food[2]={},near=0,follow=0,shared[2]={},walk[2]={},stayed=0,waited=0;
  for (unsigned seed=0;seed<Seeds;++seed) for (O what:{O::Wait,O::Follow,O::Loot,O::Hide,O::Help,O::Leave}) {
    M m;
    m.Start(seed,4);
    Player player;
    player.luck=seed;
    B bots[4];
    P post[4];
    for (int b=1;b<4;++b) { bots[b].Start(b,K((seed+unsigned(b))%6),seed); bots[b].Order(what); }
    if (what==O::Help) session(m).Power.setGenerator(false);
    bool hidden=false,lit=false,out=false;
    int idle=0;
    for (int t=0;t<2400 && m.State().Running();++t) {
      const P was=m.Stands(0);
      if (what==O::Follow) player.Turn(m,Human::Errands,t);
      idle=std::hypot(m.Stands(0).x-was.x,m.Stands(0).y-was.y)<1 ? idle+1 : 0;
      for (int b=1;b<4;++b) {
        const auto d=bots[b].Think(m);
        obey(m,b,d);
        assert(t<7 ? bots[b].Ordered()==O::Auto : t<20 || bots[b].Ordered()==what); // orders take a moment to sink in
        if (t<20) post[b]=m.Stands(b);
        const auto& a=m.State().Crew[b];
        const bool alone=a.Standing() && t>200 && bots[b].Fiscal().age>300 && m.State().Crew[0].Standing();
        if (!alone) continue;
        if (what==O::Wait) { ++waited; stayed+=std::hypot(m.Stands(b).x-post[b].x,m.Stands(b).y-post[b].y)<210; }
        if (what==O::Follow) { ++follow; near+=std::hypot(m.Stands(b).x-m.Stands(0).x,m.Stands(b).y-m.Stands(0).y)<500; const bool go=idle<60; ++walk[go]; shared[go]+=clash(m,b); }
      }
      if (what==O::Hide && t==599) hidden=m.Hidden(1) && m.Hidden(2) && m.Hidden(3);
      lit|=what==O::Help && m.State().Power.powered(M::C::Lights);
      out|=m.State().Crew[1].cell==M::Drop; // the front is locked until the job is done: by the middle door
      m.Tick(.05);
    }
    hid+=hidden; power+=lit; tape+=what==O::Help && m.State().Evidence; dock+=what==O::Leave && out;
    if (what==O::Loot || what==O::Follow) food[what==O::Loot]+=m.State().TotalDelivered();
  }
  std::printf("orders: Wait held its place %.1f%% of the calm time, Follow within 5 m %.1f%% (sharing a cell %.1f%% while he stands, %.1f%% in single file behind him), Hide all three hidden in 30 s %d/%d,\n        Help restored power %d/%d and copied the tape %d/%d, Leave reached the dock %d/%d, food in 2 min: Loot %.1f, Follow %.1f\n",
    100.*stayed/waited,100.*near/follow,100.*shared[0]/walk[0],100.*shared[1]/walk[1],hid,Seeds,power,Seeds,tape,Seeds,dock,Seeds,double(food[1])/Seeds,double(food[0])/Seeds);
  // 5 m: cells of 2 m, so in single file the third one walks at 4.6.
  // The shift starts in the lobby now, 15 s on foot from the nearest cover: 20 s only gave them 5 to find three of them. One tenth of the time following is spent on ladders, one at a time.
  // On the move they share cells more than when this was written (.45) because then they were seldom behind him at all: 17% of the time against 80%.
  assert(stayed>=waited*.95 && near>=follow*.78 && shared[0]<=walk[0]*.05 && shared[1]<=walk[1]*.6 && hid>=Seeds*3/4 && power>=Seeds*9/10 && tape>=Seeds*3/4 && dock==Seeds && food[1]>=Seeds*6 && !food[0]);
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  constexpr int Seeds=128;
  reflexes();
  rescues();
  orders();
  const auto alone=print("solo",{Human::Plays,0},Seeds);
  const auto quota=print("solo, quota of four",{Human::Plays,3,1,-1,-1,O::Auto,false,true},Seeds/2);
  Sum crew[4];
  for (int bots=1;bots<4;++bots) {
    char name[32];
    std::snprintf(name,sizeof name,"%d bot%s",bots,bots>1?"s":"");
    Setup s{Human::Plays,bots};
    s.fairness=true;
    crew[bots]=print(name,s,Seeds);
  }
  std::printf("fair play: %d times everything out of sight was rewritten, and not one decision changed\n",crew[1].fair+crew[2].fair+crew[3].fair);
  const auto hard=print("night 3, alone",{Human::Plays,3,3,-1,-1,O::Auto,false,true},48),helped=print("night 3, 3 bots",{Human::Plays,3,3},48);
  const auto idle=print("idle, 3 bots",{Human::Idle,3},16),parked=print("on the dock, 3 bots",{Human::Parked,3},16);
  print("no looting, 3 bots",{Human::Errands,3},16);
  print("cart in the way",{Human::Plays,3,1,-1,Dock::Index(5,6)},16);
  const char* names[]={"all brave","all timid","all smart","all greedy","all careful","all clumsy"};
  Sum kind[6];
  for (int k=0;k<6;++k) kind[k]=print(names[k],{Human::Plays,3,1,k},64); // 16 nights were too few to tell them apart
  const auto a=play(5,{Human::Plays,3}),b=play(5,{Human::Plays,3});
  assert(a.seconds==b.seconds && a.food==b.food && a.blows==b.blows && a.hid==b.hid);
  for (int bots=1;bots<4;++bots) assert(crew[bots].wins>=Seeds*4/5);
  assert(crew[1].fair+crew[2].fair+crew[3].fair>20000);
  // Nobody dies any more, so one raccoon with the quota of four mostly runs out of night. With bots it is won more often, and a lot sooner.
  assert(crew[3].wins>2*quota.wins && crew[3].seconds<quota.seconds*.8 && crew[3].wins>=alone.wins-13);
  assert(crew[3].raised+crew[3].freed>=crew[3].falls/3);
  assert(helped.wins>=hard.wins); // the same job with and without them
  assert(idle.wins*4<=16 && parked.wins*4<=16); // they help, they do not play the night for you
  // What they bring in per minute, not their share of the food: a share also moves when the player is locked up more, with the bots doing the same.
  // From 7c33d81 to the locked room (192 nights): Brave 2.47 to 2.43 a minute, Careful 1.65 to 1.61, the player beside Careful 1.24 to 0.93.
  const auto pace=[&](EBuddyKind k) { return kind[int(k)].botFood/kind[int(k)].seconds; };
  std::printf("food the bots bring, against the timid: greedy %.2f; brave against careful %.2f\n",pace(K::Greedy)/pace(K::Timid),pace(K::Brave)/pace(K::Careful));
  assert(pace(K::Greedy)>2*pace(K::Timid) && pace(K::Brave)>1.3*pace(K::Careful) && kind[int(K::Brave)].hid<kind[int(K::Careful)].hid);
}
