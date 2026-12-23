#pragma once
#include "DockFloor.h"
#include "HeistSession.h"
#include "HeistRules.h"
#include "Rules/RespawnSelection.h"
#include "Rules/Butcher.h"
#include "Rules/Mannequin.h"
#include "Rules/Promoter.h"
#include "Rules/Dangler.h"
#include "Rules/Frost.h"
#include "Rules/Memory.h"

// Game-thread mission. Only commands cross the trust boundary, never client positions or timers.
enum class EFiscalAct : uint8 { Roam, Look, Notice, Strike, Recover, Drag, Tidy };
// What the store's loudspeaker is saying.
enum class ECall : uint8 { None, Midnight, Overtime, Truck, Spill, Cut };

namespace deubicho {
class HappyMart : Walker {
public:
  using Walker::Centre;
  using Walker::CellAt;
  using S=ECrewStatus;
  using C=PowerGrid::Circuit;
  static constexpr int Exit=Dock::Index(1,9), Security=Dock::Index(4,8),
      Switch=Dock::Index(8,4), Door=Dock::Index(8,5), Counter=Dock::Index(12,8), Pallet=Dock::Index(8,3);
  enum class Command : uint8 {
    Right, Down, Left, Up, Use, Aid, Carry, Release, Self, Return, Help, Emergency, Cancel, Throw
  };

  const FHeistSession& State() const { return game; }
  int Guard() const { return guard; }
  EFiscalState Alert() const { return alert.State; }
  int Cage() const { return cage; }
  Point Body() const { return body; }
  double Heading() const { return heading; }
  EFiscalAct Act() const { return act; }
  // An item still where it was stocked sits on the shelf, not on the floor.
  static bool Shelved(const FLootItem& i) { return i.Id==i.Cell && Dock::FFloor{}.Shelf(i.Cell)>=0; }
  static Point Spot(int cell) { // front edge of the shelf
    const int d=Dock::FFloor{}.Shelf(cell);
    const Point c=Centre(cell);
    return d<0 ? c : Point{c.x+Dock::DX[d]*106,c.y+Dock::DY[d]*106};
  }
  // Lockers. Shut inside one, nobody sees you. Your voice still comes through the vents.
  struct FLocker { int cell; double x,y,yaw; };
  static constexpr int Lockers=5;
  static constexpr FLocker LockerAt[Lockers]={{Dock::Index(6,0),1200,-68,90},{Dock::Index(9,0),1800,-68,90},{Dock::Index(0,10),-62,2000,0},{Dock::Index(11,9),2128,1800,0},{Dock::Index(5,9),1072,1800,180}};
  static int LockerNear(Point p) { for (int i=0;i<Lockers;++i) if (Gap(p,{LockerAt[i].x,LockerAt[i].y})<LockerReach) return i; return -1; }
  int Locker(int m) const { return game.Valid(m) ? locker[m] : -1; }
  static constexpr double Reach=125,Hauling=240,LockerReach=135;
  // cm per second. The pawn and the rehearsal share these.
  static constexpr double Pace(EStealthMove s) { return s==EStealthMove::Run ? 340 : s==EStealthMove::Walk ? 150 : 80; }
  // A full pack is slower than he is. Greed has to be a choice.
  static constexpr double Burden(int carried) { return carried<=2 ? 1 : carried>=12 ? .7 : 1-.03*(carried-2); }
  static constexpr double CrawlPace=60,CarryPace=100;
  // Real movement. The server owns the pawn and reports where it stands.
  bool Place(int m,double x,double y,EStealthMove stance,bool moving) {
    if (!game.Running() || !game.Valid(m) || !std::isfinite(x) || !std::isfinite(y) || stance>EStealthMove::Run) return false;
    auto& a=game.Crew[m];
    if ((!a.Standing() && !a.Fallen()) || locker[m]>=0) return false;
    int next=CellAt({x,y});
    if (next<0) return false;
    if (!floor.Open(next)) next=a.cell; // leaning on a shut door still counts as this side of it
    at[m]={x,y};
    if (a.Fallen()) stance=EStealthMove::Crouch;
    const bool loaded=game.Passenger(m)>=0;
    if (loaded || (stance==EStealthMove::Run && Winded(m))) stance=EStealthMove::Walk;
    if (moving && (loaded || stance==EStealthMove::Run)) delay[m]=effort[m]=2*Step;
    if (next!=a.cell) Enter(m,next,stance);
    Hide(m,!loaded && !game.Bags[m].bCarryingHeavy && stance==EStealthMove::Crouch && floor.Tile(next)=='H');
    return true;
  }
  // Physical objects live in the engine. These are the only ways they reach the rules.
  bool Toss(int m) {
    if (!game.Running() || !game.Valid(m) || !game.Free(m) || distractions[m]<=0) return false;
    --distractions[m];
    return true;
  }
  int Cargo() const { return cargo; }
  void Lamp(int m,bool on) { if (game.Valid(m)) lamp[m]=on; }
  double Wriggle() const { return double(wriggle)/Fight; }
  const Butcher& Blind() const { return butcher; }
  const Mannequin& Doll() const { return doll; }
  const Promoter& Promo() const { return promo; }
  int Habit(int c) const { return c>=0 && c<Dock::Count ? habit[c] : 0; }
  void Learn(int c) { if (c>=0 && c<Dock::Count) habit[c]=std::max(habit[c],1); } // from another night
  double Warmth(int m) const { return frost[m].warmth; }
  const Dangler& Above() const { return dangler; }
  void Lure(int m) { if (game.Valid(m)) { dangler.Arrive(0); dangler.body=at[m]; dangler.Begin(EDanglerAct::Lower,Dangler::Drop); } } // testing
  void Shine(bool on) { shone=on; } // whether anybody lights him up, only the engine can tell
  int Burping() const { return ticks<gasEnds ? gas : -1; }
  void Watch(bool seen) { watched=seen; } // whether anybody has the doll in sight, only the engine can tell
  int Tosses(int m) const { return distractions[m]; }
  double Hour() const { return 23+ticks*Step*7/Limit; }
  ECall Call() const { return ticks<callEnds ? call : ECall::None; }
  int CallCell() const { return callCell; }
  // A shelf came down. Four seconds later the loudspeaker tells everyone where, him included.
  void Spill(double x,double y) {
    const int c=CellAt({x,y});
    if (ticks<=Calm || spill>=0 || !floor.Open(c)) return;
    spill=c;
    spillAt=ticks+80;
  }
  void Clatter(double x,double y) { // also a player's own voice
    const int c=CellAt({x,y});
    if (c<0 || ticks<=Calm) return;
    const bool heard=Sound(c);
    Betray(c);
    if (!heard) return;
    for (int i=0;i<game.Humans;++i) if (game.Crew[i].cell==c) loud[i]=ticks+10;
  }
  bool Trip() { // a cart to the shins: 2 s on the floor, then 15 s of balance
    if (ticks<=Calm || ticks<steady) return false;
    steady=ticks+300;
    if (cargo>=0) Lose();
    Begin(EFiscalAct::Recover,40);
    return true;
  }
  bool Winded(int m) const { return game.Crew[m].stamina.exhausted() || game.Crew[m].stamina.energy()<10 || frost[m].warmth<Frost::Numb; }
  Point Stands(int m) const { return at[m]; }
  // He remembers. The third time somebody uses the same spot, it is on his round.
  static constexpr int Known=3;
  bool Found(int m) const { return found[m]; }
  bool Stale(int m) const { return Hidden(m) && habit[game.Crew[m].cell]>=Known-1; }
  bool Hidden(int m) const { return game.Valid(m) && hidden[m]; }
  bool DoorClosed() const { return floor.ClosedDoor==Door; }
  bool Connect(int m,bool on) { return game.Connect(m,on); }

  void Start(unsigned seed,int count,Tuning rules={},int night=1) {
    *this=HappyMart{};
    shift=night=std::clamp(night,1,99);
    game.Start(UHeistRules::ForCrew(count,0).LootTarget+2*std::min(night-1,5),count,rules);
    rng=seed;
    cage=Next()%2 ? Dock::Index(0,0) : Dock::Index(16,0);
    guard=Next()%2 ? Dock::Index(8,0) : Dock::Index(15,1);
    body=Centre(guard);
    floor.ClosedDoor=Next()%2 ? Door : -1;
    auto paths=floor.Route(Exit);
    std::vector<Spawn> sites;
    // Nine shelves (more on later nights) out of the possible ones, so no two nights ask for the same walk. The heavy one waits on its pallet.
    std::vector<int> stock;
    for (int p=1; p<Dock::Count; ++p) if (floor.Tile(p)=='L' && p!=Pallet && p!=Frost::Shelf && paths.Distance[p]>5) stock.push_back(p);
    for (int i=0; i<8+std::min(night,7) && i<int(stock.size()); ++i) {
      std::swap(stock[i],stock[i+Next()%(stock.size()-i)]);
      game.Loot.Add(stock[i],2+int(Next()%2),false,stock[i]);
    }
    if (night>=3) butcher.Arrive();
    if (night>=4) promo.Arrive(seed);
    if (night>=5) dangler.Arrive(seed);
    if (night==2 || night>=6) { doll.Arrive(seed); doll.Begin(EMannequinAct::Gone,0); } // walks in unseen. One new face a night, then all of them
    game.Loot.Add(Pallet,3,true,Pallet);
    game.Loot.Add(Frost::Shelf,5,false,Frost::Shelf); // the good meat is always in the cold
    for (unsigned p=1; p<Dock::Count; ++p) {
      if (paths.Valid(p) && paths.Distance[p]<=3)
        sites.push_back({p,false,floor.Sees(guard,facing,p,false),true});
    }
    for (int i=0; i<game.Humans; ++i) {
      const auto p=SelectRespawn(sites,Next());
      if (!p) { game.ExpireMission(); return; }
      game.Crew[i].cell=int(*p);
      at[i]=Centre(int(*p));
      for (auto& site:sites) if (site.id==*p) site.occupied=true;
    }
    medical=Next()%2 ? Dock::Index(4,4) : Dock::Index(12,4);
    spare=Next()%2 ? Dock::Index(15,5) : Dock::Index(1,5);
  }
  int Medical() const { return medical; }
  int Spare() const { return spare; }
  bool Do(int m,Command action,int target=-1,EStealthMove move=EStealthMove::Walk) {
    if (!game.Running() || !game.Valid(m) || !game.Crew[m].online) return false;
    auto& a=game.Crew[m];
    if (action<=Command::Up) return Move(m,int(action),move);
    switch (action) {
      case Command::Help: return game.Ping(m,EPingKind::Help);
      case Command::Self:
        if (m==cargo) { // kicking all the way, but it only works once a night
          if (slipped[m] || ++wriggle<Fight) return !slipped[m];
          slipped[m]=true;
          Lose();
          return true;
        }
        if (!game.SelfHelp(m)) return false;
        immunity[m]=50;
        Sound(a.cell);
        return true;
      case Command::Aid: return !Pressed(a.cell) && game.Rescue(m,target);
      case Command::Carry: return game.Carry(m,target);
      case Command::Release: {
        // Hands first, then the bag. He cannot stand food on the floor, so a dropped haul buys time.
        bool busy=game.Passenger(m)>=0;
        for (int i=0;i<game.Humans;++i) busy|=game.Crew[i].helper==m;
        game.Interrupt(m);
        if (!busy && a.Standing()) game.Drop(m);
        return true;
      }
      default: break;
    }
    if (!game.Free(m)) return false;
    const int p=a.cell;
    if (action==Command::Use) {
      if (promo.Accept(m)) return true; // chew and smile
      if (locker[m]>=0) { Leave(m); return true; }
      if (const int l=LockerNear(at[m]); l>=0 && LockerAt[l].cell==p && a.Standing() && game.Passenger(m)<0 && !game.Bags[m].bCarryingHeavy) {
        for (int i=0;i<game.Humans;++i) if (locker[i]==l) return false; // one raccoon per locker
        found[m]=(Danger() && floor.Clear(guard,p)) || habit[p]>=Known-1; // he watched the door close, or he knows this one
        locker[m]=l;
        at[m]={LockerAt[l].x,LockerAt[l].y};
        Hide(m,true);
        Sound(p,EStealthMove::Walk,false);
        return true;
      }
      if (p==Exit && game.Deliver(m,0)>0) return true;
      if (p==Security && !game.Evidence && game.Power.powered(C::Cameras)) {
        game.Evidence=true; // The register recorded a sale after the store closed.
        game.Power.set(C::Cameras,false);
        return true;
      }
      if (p==medical && !a.kit) { a.kit=true; medical=-1; return true; }
      if (p==spare && !game.Fuse) { game.Fuse=true; spare=-1; return true; }
      for (int j=0; j<game.Loot.Count; ++j)
        if (game.Loot.Items[j].Cell==p && (!Shelved(game.Loot.Items[j]) || Gap(at[m],Spot(p))<Reach) &&
            game.PickUp(m,game.Loot.Items[j].Id,0)) return true;
      if (p==Switch && lock<=0) {
        if (floor.ClosedDoor<0) {
          if (guard==Door) return false;
          for (int j=0;j<game.Humans;++j) if (game.Crew[j].cell==Door) return false;
        }
        floor.ClosedDoor=DoorClosed() ? -1 : Door;
        game.Power.setGenerator(!game.Power.powered(C::Lights));
        lock=1;
        Sound(p);
        return true;
      }
    }
    if (action==Command::Return && !Danger() && game.ReturnAtCounter(m,target,Counter)) {
      at[target]=Centre(Counter);
      Sound(p);
      return true;
    }
    if ((action==Command::Emergency || action==Command::Cancel) && p==Exit && lock<=0) {
      game.SetEmergency(action==Command::Emergency);
      lock=1;
      return true;
    }
    if (action==Command::Throw && distractions[m]>0 && target>=0 && target<Dock::Count &&
        Dock::Manhattan(p,target)<=4 && floor.Clear(p,target)) {
      --distractions[m];
      Sound(target);
      return true;
    }
    return false;
  }
  void Tick(double seconds) {
    if (!std::isfinite(seconds) || seconds<=0 || !game.Running()) return;
    pending+=std::min(seconds,Limit);
    while (pending+1e-10>=Step && game.Running()) {
      pending-=Step;
      Simulate();
    }
  }
private:
  static constexpr double Limit=600;
  // The shift runs from 23:00 to 06:00. Hours past midnight count on from 24.
  static constexpr int At(double hour) { return int((hour-23)*Limit/7/Step); }
  bool Late() const { return ticks>=At(26); }
  void Announce(ECall what,int cell=-1) { call=what; callCell=cell; callEnds=ticks+120; }
  int callCell=-1;
  int shift=1,firm=0;
  bool lamp[4]={}, cutting=false, found[4]={};
  int locker[4]={-1,-1,-1,-1};
  // Ticks of 50 ms: 20 s asleep, 1 s of warning, .55 s of wind-up, 3 s to run after a blow.
  static constexpr int Calm=400,Warning=20,Windup=11,Stagger=60,Miss=18,Glance=40,Glimpse=12,Fight=14,Order=50;
  FHeistSession game;
  Dock::FFloor floor;
  FFiscalAlert alert;
  unsigned rng=0;
  int victim=0,cage=0,clue=-1,noise=-1,medical=-1,spare=-1;
  int immunity[4]={}, spill=-1, spillAt=0, callEnds=0;
  ECall call=ECall::None;
  int distractions[4]={2,2,2,2},ticks=0,timer=0,gaze=0,steady=0,cargo=-1,wriggle=0;
  bool slipped[4]={};
  Point at[4],quarry;
  EFiscalAct act=EFiscalAct::Roam;
  double pending=0,lock=0,delay[4]={},effort[4]={};
  bool hidden[4]={};
  Butcher butcher;
  Mannequin doll;
  Promoter promo;
  Dangler dangler;
  Frost frost[4];
  bool shone=false;
  int gas=-1,gasEnds=0;
  bool watched=false;
  int loud[4]={}; // until when each member counts as making noise
  int habit[Dock::Count]={};
  unsigned Next() { rng=1664525u*rng+1013904223u; return rng^(rng>>16); }
  bool Danger() const { return alert.State==EFiscalState::Chase; }
  // Eight metres. Busy with somebody across the store, he leaves the rest free to help each other.
  bool Pressed(int cell) const { return Danger() && Dock::Manhattan(guard,cell)<=4; }

  bool Move(int m,int dir,EStealthMove stance) {
    auto& a=game.Crew[m];
    const int next=Dock::Neighbor(a.cell,dir);
    const bool loaded=game.Passenger(m)>=0;
    if ((!a.Standing() && !a.Fallen()) || !floor.Open(next) || delay[m]>1e-8 ||
        stance>EStealthMove::Run || (loaded && floor.Tile(next)=='H')) return false;
    if (a.Fallen()) stance=EStealthMove::Crouch;
    if (loaded || (stance==EStealthMove::Run && Winded(m))) stance=EStealthMove::Walk;
    delay[m]=Dock::CellCm/(a.Fallen()?CrawlPace:loaded?CarryPace:Pace(stance));
    effort[m]=loaded || stance==EStealthMove::Run ? delay[m] : 0;
    at[m]=Centre(next);
    Enter(m,next,stance);
    return true;
  }
  void Enter(int m,int next,EStealthMove stance) {
    const int passenger=game.Passenger(m);
    if (passenger<0) game.Interrupt(m);
    game.Crew[m].cell=next;
    if (passenger>=0) game.Crew[passenger].cell=next;
    if (passenger>=0) at[passenger]=at[m];
    const bool loaded=passenger>=0 || game.Bags[m].bCarryingHeavy;
    const bool rattles=loaded || game.Bags[m].Carried>=8;
    Hide(m,!loaded && stance==EStealthMove::Crouch && floor.Tile(next)=='H');
    if (Sound(next,stance,rattles)) loud[m]=ticks+10;
    game.SetInZone(m,next==Exit);
  }
  // Every sound in the store goes through here. True when the butcher caught it.
  bool Sound(int cell,EStealthMove how=EStealthMove::Run,bool heavy=true) {
    if (floor.Hears(guard,cell,how,heavy)) noise=cell;
    // His ears are sharp but short: a careful crouch passes two metres away.
    if (!butcher.Here() || !floor.Hears(butcher.guard,cell,how,heavy) ||
        Gap(Centre(cell),butcher.body)>Butcher::Ears*StealthNoise::Loudness(how,heavy)) return false;
    butcher.Hear(cell);
    return true;
  }
  void Begin(EFiscalAct next,int length) { act=next; timer=length; }
  void Hide(int m,bool now) {
    if (now && !hidden[m]) ++habit[game.Crew[m].cell];
    hidden[m]=now;
  }
  void Leave(int m) { if (locker[m]>=0) { at[m]=Centre(LockerAt[locker[m]].cell); locker[m]=-1; found[m]=hidden[m]=false; } }
  void Betray(int cell) { // a voice inside a locker carries four cells
    for (int i=0;i<game.Humans;++i) if (locker[i]>=0 && game.Crew[i].cell==cell && Dock::Manhattan(guard,cell)<=4) found[i]=true;
  }
  // The habit he has not checked yet that is closest to him.
  int Suspect() const {
    int best=-1;
    for (int c=0;c<Dock::Count;++c)
      if (habit[c]>=Known && c!=guard && c!=cage && (best<0 || Dock::Manhattan(c,guard)<Dock::Manhattan(best,guard))) best=c;
    return best;
  }
  bool Exposed(int i) const { return locker[i]>=0 ? found[i] : !hidden[i] || Danger() || (clue==game.Crew[i].cell && habit[clue]>=Known); }
  bool Prey(int i,double reach) const {
    const auto& a=game.Crew[i];
    return (a.Standing() || a.Fallen()) && Gap(at[i],body)<reach && floor.Clear(guard,a.cell);
  }
  // He takes his catch to the cage himself. Until he gets there, the crew can still make him drop it.
  void Haul() {
    auto& a=game.Crew[cargo];
    if (a.state!=S::Captured) { cargo=-1; Begin(EFiscalAct::Recover,Miss); return; }
    act=EFiscalAct::Drag;
    timer=0;
    if (ticks<firm) { Turn(at[cargo]); return; } // the hand closes before he walks
    const int gate=Dock::Neighbor(cage,Dock::Down);
    Point to=Centre(gate);
    if (!Toward(floor,gate,to)) to=Centre(gate);
    Advance(floor,to,Hauling);
    a.cell=guard;
    Point tail={body.x-std::cos(heading)*95,body.y-std::sin(heading)*95};
    if (!floor.Open(CellAt(tail))) tail=body;
    const double slack=Gap(at[cargo],tail),pull=slack>30 ? 30/slack : 1; // the body swings round behind him, it does not jump
    at[cargo]={at[cargo].x+(tail.x-at[cargo].x)*pull,at[cargo].y+(tail.y-at[cargo].y)*pull};
    if (Gap(body,Centre(gate))>12) return;
    a.cell=cage;
    at[cargo]=Centre(cage);
    cargo=-1;
    Begin(EFiscalAct::Recover,Stagger);
  }
  void Lose() {
    const int m=cargo;
    cargo=-1;
    if (!game.Slip(m)) return;
    immunity[m]=Stagger;
    Begin(EFiscalAct::Recover,Stagger);
  }
  void Walk(bool sees) {
    for (int i=0;i<game.Humans;++i)
      if (immunity[i]<=0 && Exposed(i) && Prey(i,150)) {
        victim=i;
        quarry=at[i];
        Begin(EFiscalAct::Strike,Windup);
        return;
      }
    for (int i=0;i<game.Loot.Count;++i) {
      auto& item=game.Loot.Items[i];
      if (item.State!=ELootState::World || item.Cell!=guard || item.Cell==item.Id || guard==Exit) continue;
      item.Cell=item.Id; // back where it belongs
      Begin(EFiscalAct::Tidy,Order);
      return;
    }
    constexpr int route[]={1,15,86,100,173,185};
    if (cutting && alert.State==EFiscalState::Patrol) clue=Switch; // he has decided the lights are a waste
    if (clue<0 || !floor.Open(clue)) clue=route[Next()%6];
    Dock::FFloor mine=floor;
    mine.bTables=floor.Tile(clue)!='H' && floor.Tile(guard)!='H';
    if (!mine.Route(clue).Valid(guard)) mine.bTables=false;
    const Point goal=sees ? quarry : Centre(clue);
    Point to=goal;
    if (!Toward(mine,clue,to)) { clue=-1; return; }
    if (Gap(body,goal)<8) {
      if (cutting && guard==Switch) {
        cutting=false;
        game.Power.setGenerator(false);
        Announce(ECall::Cut);
      }
      Begin(EFiscalAct::Look,Glance);
      if (guard==clue) habit[clue]=0;
      const int suspect=Suspect();
      if (suspect>=0) clue=suspect;
      else if (alert.State==EFiscalState::Patrol) clue=route[Next()%6];
      return;
    }
    Advance(floor,to,Danger() ? (Late() ? 320 : 300) : alert.State==EFiscalState::Patrol ? (Late() ? 165 : 135) : 190);
  }
  // The wind-up is readable, so stepping away makes him miss.
  void Land() {
    if (!Prey(victim,180)) { Begin(EFiscalAct::Recover,Miss); return; }
    Leave(victim); // dragged out by the leg
    const auto& a=game.Crew[victim];
    if (a.Fallen() || a.state==S::Recovered) {
      game.OnCaught(victim,cage);
      if (a.state==S::Captured) { cargo=victim; wriggle=0; firm=ticks+14; Haul(); return; }
    } else game.Damage(victim);
    immunity[victim]=Stagger;
    Begin(EFiscalAct::Recover,Stagger);
  }
  void Simulate() {
    if (++ticks>=int(Limit/Step)) { game.ExpireMission(); return; }
    if (ticks==At(24)) game.Power.setGenerator(false);
    lock=std::max(0.,lock-Step);
    if (ticks==At(24)) Announce(ECall::Midnight);
    if (ticks==At(26)) Announce(ECall::Overtime);
    if ((shift>1 && ticks==At(23.5)) || ticks==At(25.5) || ticks==At(27.5)) cutting=true;
    if (!game.Power.powered(C::Lights)) cutting=false;
    if (ticks==At(29)) { Announce(ECall::Truck); noise=Exit; } // he goes to meet the truck, right where you leave
    if (spill>=0 && ticks>=spillAt) { Announce(ECall::Spill,spill); noise=spill; spill=-1; }
    if (lock<1e-8) lock=0;
    int seen=-1;
    bool close=false;
    for (int i=0;i<game.Humans;++i) {
      auto& a=game.Crew[i];
      a.stamina.tick(Step,effort[i]>1e-8,delay[i]>1e-8);
      delay[i]-=Step;
      effort[i]-=Step;
      if (immunity[i]>0) --immunity[i];
      if (!a.Standing() && !a.Fallen()) continue;
      game.SetInZone(i,a.cell==Exit);
      const bool loaded=game.Passenger(i)>=0;
      const bool dark=!game.Power.powered(C::Lights) && Dock::Manhattan(guard,a.cell)>(lamp[i]?6:loaded?4:2); // a torch gives you away
      const bool camera=game.Power.powered(C::Cameras) && !Frost::Cold(a.cell) && floor.Sees(Switch,Dock::Down,a.cell,hidden[i]);
      if (locker[i]<0 && (camera || (!dark && !Frost::Veiled(guard,a.cell) && floor.Sees(guard,facing,a.cell,hidden[i] && !loaded)))) {
        if (seen<0 || Gap(at[i],body)<Gap(quarry,body)) { seen=a.cell; quarry=at[i]; }
        close|=Gap(at[i],body)<350;
      }
    }
    if (ticks<=Calm) seen=noise=-1;
    // A glimpse makes him curious. Only a held look starts the chase.
    gaze=seen<0 ? std::max(0,gaze-1) : std::min(Glimpse,gaze+(close?4:1));
    if (seen>=0 && !Danger() && gaze<Glimpse) { noise=seen; seen=-1; }
    if (seen>=0) clue=seen;
    else if (noise>=0 && !Danger()) clue=noise;
    const bool calm=!Danger();
    alert.Tick(float(Step),noise>=0,seen>=0);
    noise=-1;
    if (cargo>=0) Haul();
    else if (calm && Danger()) Begin(EFiscalAct::Notice,Warning);
    if (timer>0 && --timer==0) {
      if (act==EFiscalAct::Strike) Land();
      else act=EFiscalAct::Roam;
    }
    if (act==EFiscalAct::Notice || act==EFiscalAct::Strike) Turn(quarry);
    if (act==EFiscalAct::Look && timer%10==0) Face(heading+1.3);
    if (ticks>Calm && act==EFiscalAct::Roam) Walk(seen>=0);
    if (butcher.Here() && ticks>Calm) {
      int near=-1;
      for (int i=0;i<game.Humans;++i)
        if (game.Crew[i].Standing() && locker[i]<0 && immunity[i]<=0 && (near<0 || Gap(at[i],butcher.body)<Gap(at[near],butcher.body))) near=i;
      const bool reach=near>=0 && floor.Clear(butcher.guard,game.Crew[near].cell);
      // He does not take prisoners. Whoever he hits stays on the floor for a friend, or for the Fiscal.
      if (butcher.Tick(floor,reach ? Gap(at[near],butcher.body) : 9999,near>=0 ? at[near] : Point{},near>=0 && ticks<loud[near])) {
        game.Damage(near);
        immunity[near]=Stagger;
      }
    }
    for (int i=0;i<game.Humans;++i) {
      const auto& a=game.Crew[i];
      if (!a.Standing() && !a.Fallen()) continue;
      bool pal=false;
      for (int j=0;j<game.Humans;++j) pal|=j!=i && (game.Crew[j].Standing() || game.Crew[j].Fallen()) && Gap(at[i],at[j])<Frost::Close;
      const auto bite=frost[i].Tick(a.cell,pal);
      if (bite==Frost::Chatter) Sound(a.cell,EStealthMove::Walk,false);
      if (bite==Frost::Loud) Sound(a.cell,EStealthMove::Run,false);
      if (bite==Frost::Wound && a.Standing()) game.Damage(i);
    }
    if (ticks>Calm) {
      bool prey[4]={};
      for (int i=0;i<game.Humans;++i) prey[i]=game.Crew[i].Standing() && locker[i]<0 && !hidden[i] && immunity[i]<=0;
      bool noisy[4]={};
      for (int i=0;i<game.Humans;++i) noisy[i]=loud[i]>ticks;
      int refused=-1;
      if (promo.Tick(floor,at,prey,noisy,game.Humans,refused)) { // the whole store hears this one
        noise=game.Crew[refused].cell;
        if (butcher.Here()) butcher.Hear(noise);
      }
      if (const int full=promo.Burp(); full>=0) { gas=full; gasEnds=ticks+20; Sound(game.Crew[full].cell); }
      int caught=-1;
      if (doll.Tick(floor,watched,at,prey,game.Humans,caught) && caught>=0) {
        game.Damage(caught);
        immunity[caught]=Stagger;
      }
      for (int i=0;i<game.Humans;++i) prey[i]=prey[i] && immunity[i]<=0 && !Frost::Cold(game.Crew[i].cell); // the cold room has a ceiling of its own
      int above=-1;
      if (dangler.Tick(at,prey,shone,game.Humans,above) && above>=0) { // he shakes the food out of whoever he lifts, and food is loud
        game.Drop(above);
        game.Damage(above);
        immunity[above]=Stagger;
        Sound(game.Crew[above].cell);
      }
    }
    for (int i=0;i<game.Humans;++i) {
      const auto& t=game.Crew[i];
      if (t.helper>=0 && t.state==S::Captured && !Danger() &&
          t.progress+Step+1e-9>=game.Rules.revive && t.expiry>Step) {
        clue=t.cell;
        alert.Tick(float(Step),true,false);
      }
    }
    unsigned pressed=0;
    for (int i=0;i<game.Humans;++i) pressed|=unsigned(Pressed(game.Crew[i].cell))<<i;
    game.Step(Step,Danger(),pressed);
  }
};
}
