#pragma once
#include "DockFloor.h"
#include "HeistSession.h"
#include "HeistRules.h"
#include "Rules/RespawnSelection.h"

// Game-thread mission. Only commands cross the trust boundary, never client positions or timers.
namespace deubicho {
class HappyMart {
public:
  using S=ECrewStatus;
  using C=PowerGrid::Circuit;
  static constexpr int Exit=Dock::Index(1,9), Security=Dock::Index(4,8),
      Switch=Dock::Index(8,4), Door=Dock::Index(8,5), Counter=Dock::Index(12,8);
  enum class Command : uint8 {
    Right, Down, Left, Up, Use, Aid, Carry, Release, Self, Return, Help, Emergency, Cancel, Throw
  };

  const FHeistSession& State() const { return game; }
  int Guard() const { return guard; }
  EFiscalState Alert() const { return alert.State; }
  int Cage() const { return cage; }
  bool Hidden(int m) const { return game.Valid(m) && hidden[m]; }
  bool DoorClosed() const { return floor.ClosedDoor==Door; }
  bool Connect(int m,bool on) { return game.Connect(m,on); }

  void Start(unsigned seed,int count,Tuning rules={}) {
    *this=HappyMart{};
    game.Start(UHeistRules::ForCrew(count,0).LootTarget,count,rules);
    rng=seed;
    cage=Next()%2 ? Dock::Index(0,0) : Dock::Index(16,0);
    guard=Next()%2 ? Dock::Index(8,0) : Dock::Index(15,1);
    floor.ClosedDoor=Next()%2 ? Door : -1;
    auto paths=floor.Route(Exit);
    std::vector<Spawn> sites;
    for (unsigned p=1; p<Dock::Count; ++p) {
      if (floor.Tile(p)=='L') game.Loot.Add(p,2+int(Next()%2),p==Dock::Index(8,3),p);
      if (paths.Valid(p) && paths.Distance[p]<=3)
        sites.push_back({p,false,floor.Sees(guard,facing,p,false),true});
    }
    for (int i=0; i<game.Humans; ++i) {
      const auto p=SelectRespawn(sites,Next());
      if (!p) { game.ExpireMission(); return; }
      game.Crew[i].cell=int(*p);
      for (auto& site:sites) if (site.id==*p) site.occupied=true;
    }
    outage=1200+int(Next()%1800);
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
        if (!game.SelfHelp(m)) return false;
        immunity[m]=50;
        if (floor.Hears(guard,a.cell,EStealthMove::Run,true)) noise=a.cell;
        return true;
      case Command::Aid: return !Danger() && game.Rescue(m,target);
      case Command::Carry: return game.Carry(m,target);
      case Command::Release: game.Interrupt(m); return true;
      default: break;
    }
    if (!game.Free(m)) return false;
    const int p=a.cell;
    if (action==Command::Use) {
      if (p==Exit && game.Deliver(m,0)>0) return true;
      if (p==Security && !game.Evidence && game.Power.powered(C::Cameras)) {
        game.Evidence=true; // The register recorded a sale after the store closed.
        game.Power.set(C::Cameras,false);
        return true;
      }
      if (p==medical && !a.kit) { a.kit=true; medical=-1; return true; }
      if (p==spare && !game.Fuse) { game.Fuse=true; spare=-1; return true; }
      for (int j=0; j<game.Loot.Count; ++j)
        if (game.PickUp(m,game.Loot.Items[j].Id,0)) return true;
      if (p==Switch && lock<=0) {
        if (floor.ClosedDoor<0) {
          if (guard==Door) return false;
          for (int j=0;j<game.Humans;++j) if (game.Crew[j].cell==Door) return false;
        }
        floor.ClosedDoor=DoorClosed() ? -1 : Door;
        game.Power.setGenerator(!game.Power.powered(C::Lights));
        lock=1;
        if (floor.Hears(guard,p,EStealthMove::Run,true)) noise=p;
        return true;
      }
    }
    if (action==Command::Return && !Danger() && game.ReturnAtCounter(m,target,Counter)) {
      if (floor.Hears(guard,p,EStealthMove::Run,true)) noise=p;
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
      if (floor.Hears(guard,target,EStealthMove::Run,true)) noise=target;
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
  static constexpr double Step=.05,Limit=900;
  static constexpr int Calm=400,Stagger=60; // 20 s before he wakes, 3 s to run after a blow
  FHeistSession game;
  Dock::FFloor floor;
  FFiscalAlert alert;
  unsigned rng=0;
  int guard=0,cage=0,facing=Dock::Down,clue=-1,noise=-1,medical=-1,spare=-1;
  int outage=0, immunity[4]={};
  int distractions[4]={2,2,2,2},ticks=0,stagger=0;
  double pending=0,lock=0,delay[4]={},effort[4]={};
  bool hidden[4]={};
  unsigned Next() { rng=1664525u*rng+1013904223u; return rng^(rng>>16); }
  bool Danger() const { return alert.State==EFiscalState::Chase; }

  bool Move(int m,int dir,EStealthMove stance) {
    auto& a=game.Crew[m];
    const int next=Dock::Neighbor(a.cell,dir);
    const int passenger=game.Passenger(m);
    if ((!a.Standing() && !a.Fallen()) || !floor.Open(next) || delay[m]>1e-8 ||
        stance>EStealthMove::Run || (passenger>=0 && floor.Tile(next)=='H')) return false;
    if (passenger<0) game.Interrupt(m);
    if (a.Fallen()) stance=EStealthMove::Crouch;
    if (passenger>=0 || (stance==EStealthMove::Run && (a.stamina.energy()<10 || a.stamina.exhausted())))
      stance=EStealthMove::Walk;
    a.cell=next;
    if (passenger>=0) game.Crew[passenger].cell=next;
    const bool loaded=passenger>=0 || game.Bags[m].bCarryingHeavy;
    hidden[m]=!loaded && stance==EStealthMove::Crouch && floor.Tile(next)=='H';
    delay[m]=a.Fallen()?1.6:passenger>=0?1.2:stance==EStealthMove::Run?.35:stance==EStealthMove::Walk?.65:1.;
    if (passenger>=0 && a.stamina.exhausted()) delay[m]+=.6;
    effort[m]=passenger>=0 || stance==EStealthMove::Run ? delay[m] : 0;
    if (floor.Hears(guard,next,stance,loaded)) noise=next;
    game.SetInZone(m,next==Exit);
    return true;
  }
  void Simulate() {
    if (++ticks>=int(Limit/Step)) { game.ExpireMission(); return; }
    if (ticks==outage) game.Power.setGenerator(false);
    lock=std::max(0.,lock-Step);
    if (lock<1e-8) lock=0;
    int seen=-1;
    for (int i=0;i<game.Humans;++i) {
      auto& a=game.Crew[i];
      a.stamina.tick(Step,effort[i]>1e-8,delay[i]>1e-8);
      delay[i]-=Step;
      effort[i]-=Step;
      if (a.state==S::Captured && a.cell!=cage && ticks%8==0)
        a.cell=floor.Route(cage).Step(a.cell);
      if (!a.Standing() && !a.Fallen()) continue;
      game.SetInZone(i,a.cell==Exit);
      const bool loaded=game.Passenger(i)>=0;
      const bool dark=!game.Power.powered(C::Lights) && Dock::Manhattan(guard,a.cell)>(loaded?4:2);
      const bool camera=game.Power.powered(C::Cameras) && floor.Sees(Switch,Dock::Down,a.cell,hidden[i]);
      if (camera || (!dark && floor.Sees(guard,facing,a.cell,hidden[i] && !loaded))) seen=a.cell;
    }
    if (ticks<=Calm) seen=noise=-1;
    if (stagger>0) --stagger;
    if (seen>=0) clue=seen;
    else if (noise>=0) clue=noise;
    alert.Tick(float(Step),noise>=0,seen>=0);
    noise=-1;
    if (ticks>Calm && stagger==0 && ticks%(Danger()?9:17)==0) {
      if (alert.State==EFiscalState::Patrol || clue<0 || !floor.Open(clue)) {
        constexpr int route[]={1,15,86,100,173,185};
        if (clue<0 || guard==clue || !floor.Open(clue) || ticks%119==0) clue=route[Next()%6];
      }
      int next=floor.Route(clue).Step(guard);
      if (next==guard) facing=(facing+1)%4;
      else if (next>=0) {
        for (int d=0;d<4;++d) if (Dock::Neighbor(guard,d)==next) facing=d;
        guard=next;
      }
    }
    for (int i=0;i<game.Humans && game.Running();++i) {
      const auto& a=game.Crew[i];
      if (immunity[i]>0) { --immunity[i]; continue; }
      if (a.cell!=guard || ticks<=Calm) continue;
      if (a.Fallen() || a.state==S::Recovered) {
        game.OnCaught(i,cage);
      } else if (a.Standing()) {
        game.Damage(i);
        immunity[i]=a.Fallen()?50:Stagger;
        if (!a.Fallen()) stagger=Stagger;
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
    game.Step(Step,Danger());
  }
};
}
