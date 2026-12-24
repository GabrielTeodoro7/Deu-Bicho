#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// One raccoon played by the computer. It only reads the mission, and it asks for things the way a player's client does.
#include "HappyMart.h"

enum class EBuddyOrder : uint8 { Auto, Follow, Wait, Hide, Loot, Help, Leave };
enum class EBuddyKind : uint8 { Brave, Timid, Smart, Greedy, Careful, Clumsy };
enum class EBuddySay : uint8 { None, SawHim, Hiding, Found, Full, CantReach, Helping, Scared, Coming, Exit, Okay, HelpMe, Butcher, Count };
enum class EBuddyTask : uint8 { Follow, Wait, Hide, Loot, Deliver, Rescue, Power, Tape, Leave, Fuse, Return, Evade, Flee, Freeze, Down };

struct FBuddyMove {
  double x=0,y=0; // next point, in this cell or the one beside it
  EStealthMove stance=EStealthMove::Walk;
  bool move=false; // false: still call Place, a crouch under a counter only hides if it is reported
  int command=-1,target=-1;
  bool lamp=true;
  EBuddySay say=EBuddySay::None;
};

namespace deubicho {
class Buddy {
public:
  // What this raccoon remembers of a monster. Nothing else in here knows where he is.
  struct FThreat {
    Point at;
    int cell=-1,age=9999,wake=0; // age in ticks since last perceived
    bool angry=false,sight=false;
  };

  void Start(int member,EBuddyKind nature,unsigned seed,int follows=0) {
    *this=Buddy{};
    self=member;
    kind=nature;
    leader=follows;
    rng=seed*2654435761u+unsigned(member)*7919u+13u;
  }
  void Order(EBuddyOrder what) { asked=what; obeyAt=now+Delay(); }
  EBuddyOrder Ordered() const { return order; }
  EBuddyKind Kind() const { return kind; }
  EBuddyTask Task() const { return task; }
  int Goal() const { return goal; }
  const FThreat& Fiscal() const { return fiscal; }
  const FThreat& Blind() const { return blind; }

  // Once per rules tick (20 Hz).
  FBuddyMove Think(const HappyMart& m) {
    ++now;
    FBuddyMove out;
    const auto& g=m.State();
    if (!g.Running() || !g.Valid(self)) return out;
    const auto& me=g.Crew[self];
    here=m.Stands(self);
    out.x=here.x;
    out.y=here.y;
    Dock::FFloor floor;
    if (m.DoorClosed()) floor.ClosedDoor=HappyMart::Door;
    if (!me.Standing()) { Fallen(m,out); return out; }
    if (task==EBuddyTask::Down) { task=EBuddyTask::Follow; plan=0; }
    cell=me.cell;
    if (Walker::Gap(here,stood)>100) { stood=here; stoodAt=now; }
    Sense(m,floor);
    if (obeyAt && now>=obeyAt) Obey();
    if (now>=plan || cell!=planned) {
      Flood(m,floor);
      if (!Reflex(m,floor)) Choose(m,floor);
      plan=now+10;
      planned=cell;
    }
    Act(m,floor,out);
    if (lure>=0 && out.command<0 && now>=commandAt) { out.command=int(Cmd::Throw); out.target=lure; commandAt=now+100; lure=-1; }
    out.lamp=!(Aware(fiscal,200) && Walker::Gap(here,fiscal.at)<1300) && !m.Hidden(self);
    out.say=say;
    say=EBuddySay::None;
    return out;
  }

private:
  using S=ECrewStatus;
  using C=PowerGrid::Circuit;
  using Cmd=HappyMart::Command;
  // Reaction and nerve in ticks, fear in cm, bag as food value, leash in cells from the player, slip in percent.
  struct FTrait { int react,nerve; double fear; int bag,leash,slip; bool sneaks; };
  const FTrait& Trait() const {
    static constexpr FTrait T[]={
      {11, 50,450,6,7, 4,false},  // Brave
      { 8,180,950,3,4, 5,true},   // Timid
      { 9, 90,700,5,6, 1,true},   // Smart
      {14, 70,550,8,8, 4,false},  // Greedy
      {12,130,800,4,5, 2,true},   // Careful
      {17, 90,600,5,6,18,false}}; // Clumsy
    return T[int(kind)];
  }
  static constexpr double Sight=1200,Dim=800,Steps=550,Whistle=1200;
  static constexpr int Refresh=60; // 3 s out of touch and he has to be noticed all over again

  int self=1,leader=0;
  EBuddyKind kind=EBuddyKind::Smart;
  EBuddyOrder order=EBuddyOrder::Auto,asked=EBuddyOrder::Auto;
  EBuddyTask task=EBuddyTask::Follow;
  EBuddySay say=EBuddySay::None;
  unsigned rng=1;
  int now=0,obeyAt=0,plan=0,planned=-1,cell=0,goal=-1,post=-1,patient=-1,lure=-1;
  int commandAt=0,pause=0,quiet=0,hush[int(EBuddySay::Count)]={};
  int still=0,fails=0,tries=0,calmAt=0;
  int stoodAt=0;
  Point here,anchor,stood;
  FThreat fiscal,blind;
  Dock::FRoute way; // cost from here, and the cell before each one
  int seen[Dock::Count]={};   // 0 never looked, 1 empty, 2 food, 3 heavy food
  int banned[Dock::Count]={},wall[Dock::Count]={};
  bool lens[Dock::Count]={};  // under the security camera
  int lensFor=-2;

  unsigned Next() { rng=1664525u*rng+1013904223u; return rng^(rng>>16); }
  int Delay() { return std::min(20,Trait().react+int(Next()%4)); } // .4 to 1 s, like anybody
  bool Slips() { return int(Next()%100)<Trait().slip; }
  bool Aware(const FThreat& t,int memory) const { return t.age<memory && now>=t.wake; }
  void Say(EBuddySay what) {
    if (now<hush[int(what)] || (now<quiet && what!=EBuddySay::SawHim)) return;
    say=what;
    quiet=now+40;
    hush[int(what)]=now+300;
  }

  // The only place that looks at the monsters, and only through this raccoon's own eyes and ears.
  void Sense(const HappyMart& m,const Dock::FFloor& floor) {
    const double range=m.State().Power.powered(C::Lights) ? Sight : Dim;
    const auto notice=[&](FThreat& t,int at,Point body,double hearing,bool angry) {
      const double gap=Walker::Gap(here,body);
      const bool sight=gap<=range && floor.Clear(cell,at);
      if (!sight && gap>hearing) { ++t.age; t.sight=false; return false; }
      const bool fresh=t.age>Refresh;
      if (fresh) t.wake=now+Delay();
      t.at=body; t.cell=at; t.age=0; t.sight=sight; t.angry=angry;
      return now==t.wake;
    };
    if (notice(fiscal,m.Guard(),m.Body(),Steps,m.Alert()==EFiscalState::Chase)) { plan=0; if (fiscal.sight) Say(EBuddySay::SawHim); }
    const auto& b=m.Blind();
    if (b.Here() && notice(blind,b.guard,b.body,b.Whistles() ? Whistle : Steps,!b.Whistles())) { plan=0; Say(EBuddySay::Butcher); }
    if (now%10==self) Look(m,floor,range);
  }
  void Look(const HappyMart& m,const Dock::FFloor& floor,double range) {
    const auto& loot=m.State().Loot;
    const auto visible=[&](int c) { return Walker::Gap(here,Walker::Centre(c))<=range && floor.Clear(cell,c); };
    for (int c=0;c<Dock::Count;++c) if ((seen[c]>1 || floor.Tile(c)=='L') && visible(c)) seen[c]=1;
    for (int i=0;i<loot.Count;++i) {
      const auto& item=loot.Items[i];
      if (item.State==ELootState::World && visible(item.Cell) && item.Cell!=HappyMart::Exit) seen[item.Cell]=item.bHeavy ? 3 : 2;
    }
  }
  void Obey() {
    obeyAt=0;
    order=asked;
    post=cell;
    plan=pause=0;
    std::fill(std::begin(banned),std::end(banned),0);
    hush[int(EBuddySay::CantReach)]=0; // a new order deserves its own answer
    Say(order==EBuddyOrder::Follow || order==EBuddyOrder::Help ? EBuddySay::Coming :
        order==EBuddyOrder::Leave ? EBuddySay::Exit : EBuddySay::Okay);
  }
  void Fallen(const HappyMart& m,FBuddyMove& out) {
    const auto& me=m.State().Crew[self];
    if (task!=EBuddyTask::Down) Say(EBuddySay::HelpMe);
    task=EBuddyTask::Down;
    goal=-1;
    out.stance=EStealthMove::Crouch;
    out.lamp=false;
    out.say=say;
    say=EBuddySay::None;
    if (now<commandAt) return;
    const bool caged=me.state==S::Captured && me.cell==me.prison;
    if (m.Cargo()==self) { out.command=int(Cmd::Self); commandAt=now+4+int(Next()%4); }
    else if ((me.Fallen() && me.kit) || (caged && me.pick)) { out.command=int(Cmd::Self); commandAt=now+20; }
    else if (me.Fallen() || caged) { out.command=int(Cmd::Help); commandAt=now+160; }
  }

  // Cheapest way to everywhere: around where he was last seen, off the metal, out of the camera.
  void Flood(const HappyMart& m,const Dock::FFloor& floor) {
    const bool filming=m.State().Power.powered(C::Cameras);
    if (const int key=filming ? floor.ClosedDoor : -3; key!=lensFor) {
      lensFor=key;
      for (int c=0;c<Dock::Count;++c) lens[c]=filming && floor.Sees(HappyMart::Switch,Dock::Down,c,false);
    }
    const bool him=Aware(fiscal,200),butcher=Aware(blind,200);
    way=Dock::FRoute{};
    int queue[Dock::Count],head=0,size=1;
    bool waiting[Dock::Count]={};
    queue[0]=cell;
    way.Distance[cell]=0;
    way.Next[cell]=cell;
    while (size>0) {
      const int p=queue[head];
      head=(head+1)%Dock::Count;
      --size;
      waiting[p]=false;
      for (int d=0;d<4;++d) {
        const int n=Dock::Neighbor(p,d);
        if (!floor.Pass(p,n)) continue;
        int cost=way.Distance[p]+1+(lens[n]?3:0)+(floor.Tile(n)=='M'?1:0)+(now<wall[n]?60:0);
        if (him) { const int far=Dock::Manhattan(n,fiscal.cell); cost+=far<3 ? 12 : far<5 ? 5 : 0; }
        if (butcher && Dock::Manhattan(n,blind.cell)<3) cost+=8;
        if (way.Distance[n]>=0 && way.Distance[n]<=cost) continue;
        way.Distance[n]=cost;
        way.Next[n]=p;
        if (!waiting[n]) { waiting[n]=true; queue[(head+size++)%Dock::Count]=n; }
      }
    }
  }
  bool Reach(int c) const { return way.Valid(c) && now>=banned[c]; }
  static int LockerIn(int c) { for (int i=0;i<HappyMart::Lockers;++i) if (HappyMart::LockerAt[i].cell==c) return i; return -1; }
  static bool Corner(int c) { return c==0 || c==Dock::Width-1; } // his cage is in one of them
  bool Taken(const FHeistSession& g,int c) const {
    for (int i=0;i<g.Humans;++i) if (i!=self && g.Crew[i].cell==c && g.Crew[i].state!=S::Dead) return true;
    return false;
  }
  bool Cover(const HappyMart& m,int c) const {
    return !Corner(c) && !m.State().Bags[self].bCarryingHeavy && !Taken(m.State(),c) && (Dock::FFloor{}.Tile(c)=='H' || LockerIn(c)>=0);
  }
  void Set(EBuddyTask what,int c) {
    if (what!=task || c!=goal) {
      fails=tries=0;
      still=now;
      anchor=here;
      if (what!=EBuddyTask::Flee && what!=EBuddyTask::Follow && Slips()) pause=now+10+int(Next()%10);
    }
    task=what;
    goal=c;
  }

  // Immediate danger beats any order.
  bool Reflex(const HappyMart& m,const Dock::FFloor& floor) {
    const auto& g=m.State();
    const bool running=task==EBuddyTask::Flee || task==EBuddyTask::Evade;
    const double gap=Walker::Gap(here,fiscal.at);
    const bool line=fiscal.cell>=0 && floor.Clear(fiscal.cell,cell);
    const double fear=Trait().fear;
    const bool chased=Aware(fiscal,100) && fiscal.angry && (line || gap<fear);
    const bool spotted=Aware(fiscal,40) && line && gap<fear;
    if (!chased && !spotted && Aware(blind,60) && blind.angry && Walker::Gap(here,blind.at)<700 && now-stoodAt<180) {
      Set(EBuddyTask::Freeze,Sidestep(g,floor));
      return true;
    }
    if (chased || spotted) calmAt=now+(Locked(g)>=0 ? std::min(Trait().nerve,40) : Trait().nerve); // somebody is waiting for them
    else if (!running || now>=calmAt) return false;
    if (now-stoodAt>(m.Hidden(self) ? 400 : 180) && !chased) return false; // 9 s behind a shelf is long enough, 20 in a locker
    if (m.Locker(self)>=0) { Set(EBuddyTask::Evade,cell); return true; }
    if (m.Hidden(self) && !chased) { Set(EBuddyTask::Evade,cell); return true; }
    if (running && !chased && !spotted && goal>=0 && Reach(goal)) return true; // on the way to a hiding place
    const auto his=floor.Route(fiscal.cell),mine=floor.Route(cell);
    const bool panic=Slips();
    const int loyal=now-stoodAt>60 ? 30 : 3; // two exits just as good would keep it dancing in the middle
    int best=-1,top=-9999;
    for (int c=0;c<Dock::Count;++c) {
      if (!his.Valid(c) || !mine.Valid(c) || !Reach(c) || Corner(c) || (!panic && mine.Distance[c]>=his.Distance[c] && c!=cell)) continue;
      const bool hid=!floor.Clear(fiscal.cell,c);
      const int score=3*his.Distance[c]-mine.Distance[c]+(hid?9:0)+(c==goal?loyal:0)
        +(hid && Cover(m,c)?7:0)-(Taken(g,c)?6:0)+(panic?int(Next()%12):0);
      if (score>top) { top=score; best=c; }
    }
    Set(chased ? EBuddyTask::Flee : EBuddyTask::Evade,best<0 ? cell : best);
    if (chased) Say(EBuddySay::Scared);
    return true;
  }

  // He walks to where the noise was, which is often right here. A slow crouch past two metres is silent to him, closer than that nobody moves.
  int Sidestep(const FHeistSession& g,const Dock::FFloor& floor) const {
    if (Walker::Gap(here,blind.at)<200) return cell;
    const auto mine=floor.Route(cell);
    int best=cell;
    double top=-1e9;
    for (int c=0;c<Dock::Count;++c) {
      if (!mine.Valid(c) || mine.Distance[c]>4 || !Reach(c) || Corner(c) || Taken(g,c)) continue;
      const double score=Walker::Gap(Walker::Centre(c),blind.at)+(floor.Clear(c,blind.cell)?0:250)-40*mine.Distance[c]+(c==goal?60:0);
      if (score>top) { top=score; best=c; }
    }
    return best;
  }

  void Choose(const HappyMart& m,const Dock::FFloor& floor) {
    const auto& g=m.State();
    const bool lit=g.Power.powered(C::Lights);
    patient=Patient(g);
    const int locked=Locked(g);
    lure=locked>=0 && patient<0 && Aware(fiscal,60) && !fiscal.angry && m.Tosses(self)>0 && Dock::Manhattan(fiscal.cell,locked)<=4 ? Decoy(floor,locked) : -1;
    // The cage does not kill. What he has on his back gets home first, unless the way there is the long one.
    if (locked>=0 && (patient<0 || g.Crew[patient].state==S::Captured) && g.Bags[self].Carried>0 && Reach(HappyMart::Exit) &&
        (patient<0 || way.Distance[HappyMart::Exit]<=way.Distance[locked])) { patient=-1; Set(EBuddyTask::Deliver,HappyMart::Exit); return; }
    if (patient>=0) { Set(EBuddyTask::Rescue,g.Crew[patient].cell); Say(EBuddySay::Helping); return; }
    if (locked>=0 && lure<0 && order!=EBuddyOrder::Wait && order!=EBuddyOrder::Hide && Aware(fiscal,40) && Dock::Manhattan(fiscal.cell,locked)<=4 && First(g,locked))
      if (const int c=Lurk(floor,locked); c>=0) { Set(EBuddyTask::Follow,c); return; }
    const bool orphan=g.Valid(leader) && !Led(g); // locked up or gone: they manage on their own
    if (orphan && Raise(g,lit)) return;
    switch (g.Valid(leader) && g.Crew[leader].state==S::Dead ? EBuddyOrder::Auto : order) {
      case EBuddyOrder::Wait: Set(EBuddyTask::Wait,post); return;
      case EBuddyOrder::Hide: if (Burrow(m)) return; Say(EBuddySay::CantReach); break;
      case EBuddyOrder::Leave: if (Reach(HappyMart::Exit)) { Set(EBuddyTask::Leave,HappyMart::Exit); return; } break;
      case EBuddyOrder::Loot: if (Fetch(g,false)) return; Say(EBuddySay::CantReach); break;
      case EBuddyOrder::Help:
        if (!lit && Reach(HappyMart::Switch)) { Set(EBuddyTask::Power,HappyMart::Switch); return; }
        if (lit && !g.Evidence && Reach(HappyMart::Security)) { Set(EBuddyTask::Tape,HappyMart::Security); return; }
        break;
      case EBuddyOrder::Auto:
        // The dock opens with the power on: one of them sees to it, the others wait there.
        if (g.Round.bExitOpen && g.Evidence && !lit && Electrician(g) && Reach(HappyMart::Switch)) { Set(EBuddyTask::Power,HappyMart::Switch); return; }
        if (g.Round.bExitOpen && g.Evidence && Reach(HappyMart::Exit)) {
          Set(EBuddyTask::Leave,HappyMart::Exit);
          Say(EBuddySay::Exit);
          return;
        }
        if (orphan && !lit && Reach(HappyMart::Switch)) { Set(EBuddyTask::Power,HappyMart::Switch); return; }
        break;
      case EBuddyOrder::Follow: break;
    }
    if (g.Valid(leader) && m.Hidden(leader) && (order==EBuddyOrder::Follow || Aware(fiscal,400)) && Burrow(m)) return;
    if ((orphan || order==EBuddyOrder::Auto || order==EBuddyOrder::Help) && Fetch(g,true)) return;
    Escort(m,floor);
  }
  bool Led(const FHeistSession& g) const { return g.Valid(leader) && g.Crew[leader].state!=S::Dead && !g.Caged(leader); }
  // First bot still on its feet. Everybody knows everybody's number, so nobody has to ask.
  bool Electrician(const FHeistSession& g) const {
    for (int i=0;i<self;++i) if (i!=leader && g.Crew[i].Standing() && g.Crew[i].online) return false;
    return true;
  }
  // Achados e Perdidos gives back one raccoon a night, for a fuse. The fuse lies in one of two places.
  bool Raise(const FHeistSession& g,bool lit) {
    if (g.Returned) return false;
    if (g.Fuse) {
      if (!lit && Reach(HappyMart::Switch)) Set(EBuddyTask::Power,HappyMart::Switch);
      else if (lit && Reach(HappyMart::Counter)) Set(EBuddyTask::Return,HappyMart::Counter);
      else return false;
      return true;
    }
    int best=-1;
    for (int c:{Dock::Index(15,5),Dock::Index(1,5)}) if (Reach(c) && (best<0 || way.Distance[c]<way.Distance[best])) best=c;
    if (best<0) return false;
    Set(EBuddyTask::Fuse,best);
    return true;
  }
  // The player comes first, even over an order to stay put: with him down nobody is left to give another.
  int Patient(const FHeistSession& g) const {
    int best=-1;
    for (int i=0;i<g.Humans;++i) {
      const auto& t=g.Crew[i];
      if (i==self || !t.online || !(t.Fallen() || (t.state==S::Captured && t.cell==t.prison)) || !Reach(t.cell)) continue;
      if (t.helper>=0 && t.helper!=self) continue;
      const bool caged=t.state==S::Captured;
      // He is in there or right outside: come back later. The cage does not kill, he does.
      if (caged && Aware(fiscal,40) && Dock::Manhattan(fiscal.cell,t.cell)<=4) continue;
      // One goes, the rest carry on. Even for the player: he is safe behind bars.
      if (caged && order!=EBuddyOrder::Help && t.helper!=self && !First(g,t.cell)) continue;
      if (i==leader) return i;
      if (order==EBuddyOrder::Wait || order==EBuddyOrder::Hide) continue;
      if (caged) { if (best<0) best=i; continue; } // the wounded first
      bool nearer=false;
      for (int k=0;k<g.Humans;++k) nearer|=k!=self && k!=leader && k!=i && g.Crew[k].Standing() &&
        Dock::Manhattan(g.Crew[k].cell,t.cell)<Dock::Manhattan(cell,t.cell);
      if (nearer && t.expiry>20 && t.helper!=self && order!=EBuddyOrder::Help) continue;
      if (best<0 || way.Distance[t.cell]<way.Distance[g.Crew[best].cell]) best=i;
    }
    return best;
  }
  int Locked(const FHeistSession& g) const { for (int i=0;i<g.Humans;++i) if (i!=self && g.Caged(i) && g.Crew[i].online) return g.Crew[i].cell; return -1; }
  // As close to the room as it can be without him seeing it: the moment he leaves, it is there.
  int Lurk(const Dock::FFloor& floor,int room) const {
    int best=-1,least=999;
    for (int c=0;c<Dock::Count;++c) if (Reach(c) && !Dock::FFloor::Den(c) && Dock::Manhattan(c,fiscal.cell)>=4 && !floor.Clear(fiscal.cell,c))
      if (const int cost=2*Dock::Manhattan(c,room)+way.Distance[c]/2-(c==goal?3:0); cost<least) { least=cost; best=c; }
    return best;
  }
  // Something to throw at, away from the room and from here: he goes to look, the way is clear.
  int Decoy(const Dock::FFloor& floor,int room) const {
    int best=-1,top=5;
    for (int c=0;c<Dock::Count;++c) if (floor.Open(c) && Dock::Manhattan(cell,c)==4 && floor.Clear(cell,c) && Dock::Manhattan(c,room)>top) { top=Dock::Manhattan(c,room); best=c; }
    return best;
  }
  bool First(const FHeistSession& g,int c) const {
    const int mine=Dock::Manhattan(cell,c);
    for (int k=0;k<g.Humans;++k) if (k!=self && k!=leader && g.Crew[k].Standing())
      if (const int his=Dock::Manhattan(g.Crew[k].cell,c); his<mine || (his==mine && k<self)) return false;
    return true;
  }
  bool Burrow(const HappyMart& m) {
    if (m.Locker(self)>=0) { Set(EBuddyTask::Hide,cell); return true; }
    if (m.Stale(self)) banned[cell]=now+1200; // he knows this one
    if (task==EBuddyTask::Hide && goal>=0 && Reach(goal) && Cover(m,goal)) return true;
    int best=-1;
    for (int c=0;c<Dock::Count;++c)
      if (Reach(c) && Cover(m,c) && (best<0 || way.Distance[c]<way.Distance[best])) best=c;
    if (best<0) return false;
    Set(EBuddyTask::Hide,best);
    return true;
  }
  // On its own initiative it stays near the player and stops once the crew holds enough. The player still has to run the night.
  bool Fetch(const FHeistSession& g,bool leashed) {
    const auto& bag=g.Bags[self];
    int held=g.TotalDelivered();
    for (int i=0;i<g.Humans;++i) held+=g.Bags[i].Carried;
    const bool enough=leashed && held>=g.Round.LootTarget,full=bag.bCarryingHeavy || bag.Carried>=Trait().bag;
    const bool lead=Led(g);
    const int centre=lead ? g.Crew[leader].cell : cell;
    int best=-1,least=0;
    if (!enough && !full) for (int c=0;c<Dock::Count;++c) {
      const bool look=!seen[c] && Dock::FFloor{}.Tile(c)=='L';
      if ((!look && seen[c]<2) || !Reach(c) || LockerIn(c)>=0 || c==HappyMart::Exit) continue;
      if (c==HappyMart::Security && !g.Evidence) continue; // Use would copy the tape there, and that is the player's call
      if (seen[c]==3 && bag.Carried>0) continue;
      if (leashed && lead && Dock::Manhattan(c,centre)>Trait().leash) continue;
      const int cost=way.Distance[c]+(look?4:0)+(seen[c]==3?40:0)+(Closer(g,c)?6:0)-(c==goal?3:0);
      if (best<0 || cost<least) { best=c; least=cost; }
    }
    if (best>=0) {
      if (seen[best]>1 && goal!=best) Say(EBuddySay::Found);
      Set(EBuddyTask::Loot,best);
      return true;
    }
    if (bag.Carried<=0 || !Reach(HappyMart::Exit)) return false;
    if (full) Say(EBuddySay::Full);
    Set(EBuddyTask::Deliver,HappyMart::Exit);
    return true;
  }
  bool Closer(const FHeistSession& g,int c) const {
    for (int i=0;i<g.Humans;++i) if (i!=self && g.Crew[i].Standing() && Dock::Manhattan(g.Crew[i].cell,c)<Dock::Manhattan(cell,c)) return true;
    return false;
  }
  // A place of its own, 1.4 to 3.2 m from the player and in sight of them.
  void Escort(const HappyMart& m,const Dock::FFloor& floor) {
    const auto& g=m.State();
    if (!Led(g)) { Set(EBuddyTask::Follow,Reach(HappyMart::Exit) ? HappyMart::Exit : cell); return; }
    const int friendly=g.Crew[leader].cell;
    const Point them=m.Stands(leader);
    int best=-1,least=0;
    for (int c=0;c<Dock::Count;++c) {
      const double gap=Walker::Gap(Walker::Centre(c),them);
      if (gap<140 || gap>320 || !Reach(c) || Taken(g,c) || !floor.Clear(c,friendly)) continue;
      const int cost=4*way.Distance[c]+(c*7+self*5)%4-(c==goal?5:0)-(c==cell?6:0);
      if (best<0 || cost<least) { best=c; least=cost; }
    }
    // No room beside him, or a door in between: as close as there is a cell of its own.
    if (best<0) for (int c=0;c<Dock::Count;++c) {
      if (!Reach(c) || Taken(g,c)) continue;
      const int cost=4*Dock::Manhattan(c,friendly)+way.Distance[c]-(c==cell?3:0);
      if (best<0 || cost<least) { best=c; least=cost; }
    }
    if (best<0) best=cell;
    Set(EBuddyTask::Follow,best);
  }

  void Ask(FBuddyMove& out,Cmd what,int whom=-1) {
    if (now<commandAt) return;
    out.command=int(what);
    out.target=whom;
    commandAt=now+10;
    if (what!=Cmd::Aid && ++tries>6) { banned[goal]=now+300; plan=tries=0; } // refused too often, do something else
  }
  void Act(const HappyMart& m,const Dock::FFloor& floor,FBuddyMove& out) {
    const auto& g=m.State();
    const auto& bag=g.Bags[self];
    const bool cowering=task==EBuddyTask::Hide || task==EBuddyTask::Evade || task==EBuddyTask::Flee;
    out.stance=Stance(m);
    if (m.Locker(self)>=0) { if (!cowering) Ask(out,Cmd::Use); return; }
    if (goal<0 || (task==EBuddyTask::Freeze && cell==goal)) return;
    if (now<pause && task!=EBuddyTask::Flee) return;
    if (task==EBuddyTask::Flee && bag.bCarryingHeavy) Ask(out,Cmd::Release);
    const bool bars=task==EBuddyTask::Rescue && g.Valid(patient) && g.Crew[patient].state==S::Captured && Dock::Manhattan(cell,goal)==1;
    if (cell!=goal && !bars) { Walk(floor,out); return; }
    Settle(out);
    switch (task) {
      case EBuddyTask::Loot: if (seen[cell]>1) Ask(out,Cmd::Use); else plan=0; break;
      case EBuddyTask::Deliver: case EBuddyTask::Leave: if (bag.Carried>0) Ask(out,Cmd::Use); break;
      case EBuddyTask::Power: if (!g.Power.powered(C::Lights)) Ask(out,Cmd::Use); else plan=0; break;
      case EBuddyTask::Tape: if (!g.Evidence) Ask(out,Cmd::Use); else plan=0; break;
      case EBuddyTask::Fuse: if (m.Spare()==cell) Ask(out,Cmd::Use); else { banned[cell]=now+12000; plan=0; } break;
      case EBuddyTask::Return: Ask(out,Cmd::Return,leader); break;
      case EBuddyTask::Rescue:
        if (bag.bCarryingHeavy) Ask(out,Cmd::Release);
        else if (g.Valid(patient) && g.Crew[patient].helper<0) Ask(out,Cmd::Aid,patient);
        break;
      case EBuddyTask::Hide: case EBuddyTask::Evade: case EBuddyTask::Flee:
        // Getting in while he watches is the one way to be found in there.
        if (LockerIn(cell)>=0 && Cover(m,cell) && HappyMart::LockerNear(here)==LockerIn(cell) && !(Aware(fiscal,20) && fiscal.sight)) Ask(out,Cmd::Use);
        if (m.Hidden(self)) Say(EBuddySay::Hiding);
        break;
      default: break;
    }
  }
  EStealthMove Stance(const HappyMart& m) const {
    const auto& g=m.State();
    const bool him=Aware(fiscal,120),winded=m.Winded(self);
    const double gap=Walker::Gap(here,fiscal.at);
    if (task==EBuddyTask::Flee && cell!=goal) return winded ? EStealthMove::Walk : EStealthMove::Run;
    if (task==EBuddyTask::Freeze || task==EBuddyTask::Hide || task==EBuddyTask::Flee) {
      return task==EBuddyTask::Hide && cell!=goal && !him ? EStealthMove::Walk : EStealthMove::Crouch;
    }
    if (Aware(blind,200) && Walker::Gap(here,blind.at)<700) return EStealthMove::Crouch;
    if (him && gap<(Trait().sneaks ? 900 : 500)) return EStealthMove::Crouch;
    if (task==EBuddyTask::Evade) return cell==goal ? EStealthMove::Crouch : EStealthMove::Walk;
    if (task==EBuddyTask::Rescue && !Aware(fiscal,120) && !winded && g.Crew[self].stamina.energy()>15 && Dock::Manhattan(cell,goal)>3) return EStealthMove::Run; // out of his hearing, every second counts
    if (Aware(fiscal,300) || winded || g.Crew[self].stamina.energy()<40) return EStealthMove::Walk;
    const bool urgent=task==EBuddyTask::Rescue && g.Valid(patient) && way.Distance[goal]>2 &&
      (kind==EBuddyKind::Brave || (g.Crew[patient].Fallen() && g.Crew[patient].expiry<20));
    return urgent ? EStealthMove::Run : EStealthMove::Walk;
  }
  void Walk(const Dock::FFloor& floor,FBuddyMove& out) {
    if (!way.Valid(goal)) { plan=0; return; }
    int next=goal;
    while (way.Next[next]!=cell && way.Next[next]!=next) next=way.Next[next];
    if (!floor.Open(next)) { plan=0; return; } // the door shut in its face
    const Point mid=Walker::Centre(cell);
    const double off=next/Dock::Width==cell/Dock::Width ? here.y-mid.y : here.x-mid.x;
    const bool square=std::abs(off)<(fails ? 15 : 50); // go round a corner through the middle of the cell
    const Point to=square ? Walker::Centre(next) : mid;
    out.x=to.x;
    out.y=to.y;
    out.move=true;
    if (Walker::Gap(here,anchor)>60) { anchor=here; still=now; }
    else if (now-still>40) { // two seconds against something the floor plan does not show
      still=now;
      plan=0;
      wall[next]=now+400;
      if (++fails>=4) { fails=0; banned[goal]=now+300; Say(EBuddySay::CantReach); }
    }
  }
  // Its own spot inside the cell. Four raccoons fit on the dock without standing on each other.
  void Settle(FBuddyMove& out) {
    Point to=Walker::Centre(cell);
    if (cell==HappyMart::Exit) to={to.x+(self%2?45:-45),to.y+(self/2?45:-45)};
    still=now;
    anchor=here;
    if (Walker::Gap(here,to)<5) return;
    out.x=to.x;
    out.y=to.y;
    out.move=true;
  }
};
}
