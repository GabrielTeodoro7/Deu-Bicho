#include "HeistRules.h"
#include "Rules/Promoter.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using P=Promoter;
using A=EPromoterAct;
static constexpr double Pi=3.14159265358979;
static bool Floor(Point p) { return Dock::FFloor().Open(P::CellAt(p)); }
// One tick with every promise checked.
struct Trial {
  P p;
  Dock::FFloor floor;
  int screams=0,yelling=0,still=0;
  bool Step(const Point* crew,const bool* prey,const bool* loud,int count,int& who) {
    const P was=p;
    const bool cry=p.Tick(floor,crew,prey,loud,count,who);
    const double moved=P::Gap(was.body,p.body);
    assert(moved<=(was.act==A::Offer ? P::Glide : P::Pace)*P::Step+1e-9);
    if (was.act!=A::Offer && was.act!=A::Stroll) assert(moved==0);
    // Never through a wall, a counter or the shut service door, shoulders included.
    assert(p.guard==P::CellAt(p.body) && Dock::FFloor().Tile(p.guard)!='H');
    for (int k=0;k<4;++k) { const Point c{p.body.x+(k%2?30:-30),p.body.y+(k/2?30:-30)}; assert(P::CellAt(c)<0 || Floor(c)); }
    if (was.guard!=floor.ClosedDoor) assert(p.guard!=floor.ClosedDoor);
    // A scream is one tick, only out of an offer, and only names who got it.
    assert(cry==(p.act==A::Scream && was.act!=A::Scream));
    if (cry) { assert(was.act==A::Offer && who==was.mark && who>=0 && who<count); ++screams; }
    yelling=p.act==A::Scream ? yelling+1 : 0;
    assert(yelling<=P::Yell);
    // Someone new is marked only if standing and seen ahead or heard.
    if (p.act==A::Offer && was.act!=A::Offer) {
      const Point c=crew[p.mark];
      const double gap=P::Gap(was.body,c),side=std::abs(std::remainder(std::atan2(c.y-was.body.y,c.x-was.body.x)-was.heading,2*Pi));
      assert(prey[p.mark] && ((loud[p.mark] && gap<=500) || (gap<=700 && side<=Pi/3+1e-9 && floor.Clear(was.guard,P::CellAt(c)))));
    }
    still=(p.act==A::Stroll || (p.act==A::Offer && !p.served)) && moved<.5 ? still+1 : 0;
    assert(still<40); // walking and going nowhere for two seconds
    return cry;
  }
};
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  const bool yes[]={true},no[]={false};
  int who=-1;
  // Alone, she visits every aisle end both ways round, with the service door open and shut.
  int longest=0;
  for (int door : {-1,Dock::At(0,23,3)}) for (unsigned seed=0;seed<12;++seed) {
    Trial t;
    t.floor.ClosedDoor=door;
    t.p.Arrive(seed);
    const Point far[]={P::Centre(Dock::At(2,5,6))};
    unsigned seen=0;
    int n=0,stood=0;
    for (;seen!=63;++n) {
      assert(n<6000);
      t.Step(far,no,no,1,who);
      stood=t.p.act==A::Stand ? stood+1 : 0;
      assert(stood<=P::Wait);
      if (t.p.act==A::Stand) for (int i=0;i<P::Stops;++i) if (P::Gap(t.p.body,P::Centre(P::Spots[i]))<8) seen|=1u<<i;
    }
    longest=std::max(longest,n);
    assert(t.screams==0);
  }
  std::printf("promoter: all 6 aisle ends in %.0f s at most, 24 rounds, never a scream alone\n",longest*.05);
  // Someone who ignores her, on every cell, from every aisle end, looking everywhere, quiet and loud.
  int offers=0,unseen=0,slowest=0,accepted=0,hid=0,fled=0;
  for (int from : P::Spots) for (int cell=0;cell<Dock::Count;++cell) if (P::Gap(P::Centre(from),P::Centre(cell))<1100) for (int look=0;look<8;++look) for (int noisy=0;noisy<2;++noisy) {
    Dock::FFloor tables;
    tables.bTables=true;
    if (!tables.Route(from).Valid(cell)) continue;
    const Point crew[]={{P::Centre(cell).x+(cell%7-3)*20,P::Centre(cell).y+(cell%5-2)*30}};
    const bool* loud=noisy ? yes : no;
    Trial t;
    t.p.Arrive(0);
    t.p.guard=from;
    t.p.body=P::Centre(from);
    t.p.Face(look*Pi/4);
    t.Step(crew,yes,loud,1,who);
    if (t.p.act!=A::Offer) { while (t.p.act==A::Stand) assert(!t.Step(crew,yes,loud,1,who)); ++unseen; continue; }
    ++offers;
    const Trial start=t;
    int n=0,close=0;
    while (!t.Step(crew,yes,loud,1,who)) { ++n; close+=t.p.served; assert(n<P::Chase+P::Holding); }
    assert(close==P::Holding && who==0 && P::Gap(t.p.body,crew[0])<=P::Close); // a full 3 s to say yes
    slowest=std::max(slowest,n);
    assert(t.p.Burp()==-1 && !t.p.Accept(0)); // too late
    for (int i=0;i<P::Yell+P::Sulk;++i) { assert(t.p.act==(i<P::Yell ? A::Scream : A::Sated)); assert(!t.Step(crew,yes,loud,1,who)); }
    assert(t.p.act==A::Stroll && t.screams==1);
    // Same offer, accepted as soon as the tray is in reach: a smile, 25 s of peace, one burp at 8 s.
    t=start;
    while (!t.p.Accept(0)) { assert(t.p.gap>=P::Taste && !t.p.Accept(1)); t.Step(crew,yes,loud,1,who); }
    assert(!t.p.Accept(0));
    int burps=0;
    for (int i=1;i<=P::Full;++i) {
      assert(t.p.act==A::Sated && !t.Step(crew,yes,yes,1,who));
      const int b=t.p.Burp();
      assert((b==0)==(i==P::Digest) && (b==0 || b==-1));
      burps+=b==0;
    }
    assert(burps==1 && t.p.act==A::Stroll && t.screams==0);
    ++accepted;
    // Hidden before she gets there: she gives up in silence.
    if (!start.p.served && P::Gap(start.p.body,crew[0])>P::Close+20) {
      t=start;
      t.Step(crew,no,no,1,who);
      assert(t.p.act==A::Stand && t.p.mark==-1 && t.screams==0);
      ++hid;
    }
    // Gone after she arrived: the scream comes at once.
    t=start;
    while (!t.p.served) t.Step(crew,yes,loud,1,who);
    for (int far=0;far<Dock::Count;++far) if (tables.Route(from).Valid(far) && P::Gap(t.p.body,P::Centre(far))>P::Lost) {
      const Point away[]={P::Centre(far)};
      assert(t.Step(away,yes,no,1,who) && who==0);
      ++fled;
      break;
    }
  }
  std::printf("promoter: %d offers, all scream when ignored (slowest %.2f s), %d accepted in silence, %d hid, %d fled, %d never noticed\n",offers,slowest*.05,accepted,hid,fled,unseen);
  assert(offers>500 && accepted==offers && hid>200 && fled>500 && unseen>1000);
  // Four people wandering for ten minutes a night. Played twice, it must be the same night.
  int screams=0,smiles=0,burps=0;
  for (unsigned night=0;night<12;++night) {
    double sum[2]={0,0};
    for (int run=0;run<2;++run) {
      unsigned dice=night*977+5;
      const auto roll=[&dice](unsigned n) { dice=dice*1103515245u+12345u; return (dice>>16)%n; };
      Trial t;
      t.p.Arrive(night);
      Point crew[4],goal[4];
      bool prey[4]={true,true,true,true},loud[4]={};
      for (int i=0;i<4;++i) crew[i]=goal[i]=P::Centre(Dock::At(0,26+3*i,15));
      for (int n=0;n<12000;++n) {
        if (n%900==0) { const int door=Dock::At(0,29,14); t.floor.ClosedDoor=roll(2) ? door : -1; for (int i=0;i<4;++i) if (P::CellAt(crew[i])==door || P::CellAt(goal[i])==door) t.floor.ClosedDoor=-1; }
        for (int i=0;i<4;++i) {
          if (roll(200)==0) prey[i]=!prey[i] || roll(3);
          const double left=P::Gap(crew[i],goal[i]);
          loud[i]=prey[i] && left>9 && roll(6)==0;
          if (left>18) { crew[i].x+=(goal[i].x-crew[i].x)*18/left; crew[i].y+=(goal[i].y-crew[i].y)*18/left; continue; }
          crew[i]=goal[i];
          if (roll(30)) continue;
          const int next=Dock::Neighbor(P::CellAt(crew[i]),int(roll(4)));
          if (t.floor.Open(next)) goal[i]=P::Centre(next);
        }
        t.Step(crew,prey,loud,4,who);
        if (roll(60)==0 && t.p.Accept(int(roll(4)))) ++smiles;
        burps+=t.p.Burp()>=0;
        sum[run]+=t.p.body.x*3+t.p.body.y+t.p.heading+int(t.p.act)*7;
      }
      screams+=t.screams;
    }
    assert(sum[0]==sum[1]);
  }
  std::printf("promoter: 12 nights of 10 min, %d screams, %d samples taken, %d burps, same night twice\n",screams/2,smiles/2,burps/2);
  assert(screams>24 && smiles>0 && smiles-burps<=24);
}
