#pragma once
#include "CoreMinimal.h"
#include "DockFloor.h"
#include "FiscalAlert.h"
#include "HeistRound.h"
#include "LootInteraction.h"
#include "LootRegistry.h"
#include "Rules/ExtractionHold.h"
#include "Rules/PowerGrid.h"
#include "Rules/SprintStamina.h"

enum class ECrewStatus : uint8 {
  Healthy, Wounded, Downed, Bleeding, Carried, Captured, Recovering, Dead, Recovered, Extracted
};
enum class EEscape : uint8 { None, Perfect, Partial, Emergency, Incomplete, Defeat };
enum class EPingKind : uint8 { Help, Danger, Objective };

namespace deubicho {
struct Tuning {
  double bleed = 40, revive = 3, hold = 3, grace = 15, vulnerable = 5;
  bool lobby = false; // the night waits in the car park for everybody, see HappyMart::Gate
  int captive = -1; // who starts the night in the cage, -1 for nobody
  bool creatures = true; // the six of Rules/Shifts.h and the virus
  bool soloKit = true, events = true; // events: the director may change the night
  double opener = 20; // seconds after the doors lock in which no monster is about, only the virus. The game uses 120
  double dawn = 0;    // the hour (24 is midnight) before which the front door will not open to leave, 0 any time. The game uses 28.6 (04:36); NightHarness checks both
  bool lineup = false; // every monster every night, at the hours the mode's Lineup (Rules/Mode.h) gives. The game uses it
  bool Valid() const {
    for (double t : {bleed, revive, hold, grace, vulnerable})
      if (!std::isfinite(t) || t < .05 || t > 3600) return false;
    return std::isfinite(opener) && opener >= 0 && opener <= 300 && std::isfinite(dawn) && dawn >= 0 && dawn <= 30;
  }
};
struct Member {
  ECrewStatus state = ECrewStatus::Healthy;
  int cell = 0, carrier = -1, helper = -1, prison = -1;
  bool online = true, inside = false, kit = false, pick = false; // pick: in the cage, he may try a trick of Rules/CageTricks.h
  double expiry = 0, progress = 0, offline = 0, weakness = 0;
  SprintStamina stamina;
  int jailed = 0; // times in the cage tonight; each one after the first makes the lock half as slow again
  double Lock() const { return state==ECrewStatus::Captured ? 1+.5*std::max(0,jailed-1) : 1; }
  EPingKind ping = EPingKind::Help;
  double pingLife = 0;
  bool Standing() const {
    return state == ECrewStatus::Healthy || state == ECrewStatus::Wounded ||
           state == ECrewStatus::Recovered;
  }
  bool Fallen() const {
    return state == ECrewStatus::Downed || state == ECrewStatus::Bleeding;
  }
};
}

// Single writer on the server game thread. Distances and membership come from the world.
struct FHeistSession {
  using S = ECrewStatus;
  using Circuit = deubicho::PowerGrid::Circuit;
  FHeistRound Round;
  FLootRegistry Loot;
  FLootBag Bags[4];
  deubicho::Member Crew[4];
  deubicho::PowerGrid Power;
  deubicho::Tuning Rules;
  int Humans = 0, Score = 0;
  int Cage = -1, Vault = -1; // where the store keeps raccoons and what they carried. Without a cage the fallen die
  EEscape Outcome = EEscape::None;
  double Force = 1;  // how much longer the cage lock takes without the card
  int Card = -1;     // who has the card of the cage, -1 for nobody
  bool Evidence = false, Emergency = false, Fuse = false, Returned = false;

  void Start(int target, int count, deubicho::Tuning tuning = {}) {
    *this = FHeistSession{};
    if (tuning.Valid()) Rules = tuning;
    Hold = deubicho::ExtractionHold(Rules.hold);
    Round.Start(target, count);
    Humans = Round.CrewAlive;
    if (Humans == 1 && Rules.soloKit) Crew[0].kit = true;
  }
  bool Running() const { return Humans > 0 && Round.Result == EHeistResult::InProgress; }
  bool Valid(int m) const { return m >= 0 && m < Humans; }
  int Passenger(int m) const {
    if (Valid(m)) for (int i=0; i<Humans; ++i) if (Crew[i].carrier == m) return i;
    return -1;
  }
  bool Active(int m) const { return Running() && Valid(m) && Crew[m].online && Crew[m].Standing(); }
  bool Free(int m) const {
    if (!Active(m) || Passenger(m)>=0) return false;
    for (int i=0; i<Humans; ++i) if (Crew[i].helper==m) return false;
    return true;
  }
  bool PickUp(int32 Member, int32 ItemId, float ItemDistanceSq) {
    if (!Free(Member)) return false;
    const int32 i = Loot.Find(ItemId);
    if (i < 0 || Loot.Items[i].Cell != Crew[Member].cell || Loot.Items[i].State != ELootState::World) return false; // já pego/entregue por alguém
    if (!LootInteraction::TryPickUp(Bags[Member], ItemDistanceSq, Loot.Items[i].Value, Loot.Items[i].bHeavy)) return false;
    Loot.Items[i].State = ELootState::Carried;
    Loot.Items[i].Owner = Member;
    Loot.Items[i].Cell = -1;
    return true;
  }
  // Devolve o valor entregue (0 se nada).
  int32 Deliver(int32 Member, float ZoneDistanceSq) {
    if (!Free(Member)) return 0;
    const int32 Value = LootInteraction::TryDeliver(Bags[Member], ZoneDistanceSq);
    if (Value <= 0) return 0;
    for (int32 i = 0; i < Loot.Count; ++i)
      if (Loot.Items[i].State == ELootState::Carried && Loot.Items[i].Owner == Member) {
        Loot.Items[i].State = ELootState::Delivered; Loot.Items[i].Owner = -1;
      }
    Round.OnLootDelivered(TotalDelivered());
    return Value;
  }
  // From outside the shelves: somebody left food on the dock, or the contract changed in the middle of the night.
  void Gift(int food) { if (Running() && food>0) { Bags[0].Delivered+=food; Round.OnLootDelivered(TotalDelivered()); } }
  void Requota(int change) { if (Running()) { Round.LootTarget=std::max(1,Round.LootTarget+change); Round.OnLootDelivered(TotalDelivered()); } }
  int32 TotalDelivered() const {
    int64 Sum = 0;
    for (int32 i = 0; i < 4; ++i) Sum += Bags[i].Delivered;
    return Sum > 0x7fffffff ? 0x7fffffff : static_cast<int32>(Sum);
  }

  void Drop(int m) {
    if (!Running() || !Valid(m)) return;
    Bags[m].DropAll();
    for (int i=0; i<Loot.Count; ++i) {
      auto& item=Loot.Items[i];
      if (item.Owner!=m) continue;
      item.State=ELootState::World;
      item.Owner=-1;
      item.Cell=Crew[m].cell;
    }
  }
  // One small thing out of the pack, onto the floor. False when there is nothing to take.
  bool Pinch(int m) {
    if (!Running() || !Valid(m) || Bags[m].bCarryingHeavy) return false;
    for (int i=Loot.Count-1; i>=0; --i) {
      auto& item=Loot.Items[i];
      if (item.State!=ELootState::Carried || item.Owner!=m) continue;
      Bags[m].Carried-=item.Value;
      item.State=ELootState::World;
      item.Owner=-1;
      item.Cell=Crew[m].cell;
      return true;
    }
    return false;
  }
  bool Ping(int m, EPingKind kind) {
    if (!Running() || !Valid(m) || !Crew[m].online || Crew[m].state==S::Dead ||
        Crew[m].pingLife>6 || kind>EPingKind::Objective) return false;
    Crew[m].ping=kind;
    Crew[m].pingLife=8;
    return true;
  }
  void Interrupt(int m) {
    if (!Running() || !Valid(m)) return;
    for (int i=0; i<Humans; ++i) {
      auto& t=Crew[i];
      if (t.helper==m || i==m) { t.helper=-1; t.progress=0; }
      if (t.carrier==m || i==m) {
        if (t.state==S::Carried) t.state=S::Bleeding;
        t.carrier=-1;
      }
    }
  }
  void OnDowned(int m) {
    if (!Active(m)) return;
    Interrupt(m);
    if (Bags[m].bCarryingHeavy) Drop(m); // Heavy = hands. Small items stay in the pack.
    auto& t=Crew[m];
    t.state=S::Downed;
    t.expiry=Rules.bleed;
    t.weakness=0;
    t.inside=false;
    Hold.reset();
    Resolve();
  }
  void Damage(int m) {
    if (!Active(m)) return;
    if (Crew[m].state!=S::Healthy) { OnDowned(m); return; }
    Interrupt(m);
    Hold.reset();
    Crew[m].state=S::Wounded;
  }
  bool Carry(int m,int target) {
    if (!Free(m) || !Near(m,target) || !Crew[target].Fallen() || Crew[target].helper>=0) return false;
    Drop(m);
    Crew[target].carrier=m;
    Crew[target].state=S::Carried;
    return true;
  }
  bool OnCaught(int m,int prison) {
    if (!Running() || !Valid(m) || prison<0) return false;
    auto& t=Crew[m];
    if (t.state==S::Captured || t.state==S::Dead) return false;
    Interrupt(m);
    if (Cage<0) Drop(m); // otherwise it goes with him, see Jail
    t.inside=false;
    t.state=S::Captured;
    t.prison=prison;
    t.expiry=0; // the cage keeps him, it never kills him
    t.weakness=0;
    Hold.reset();
    Resolve();
    return true;
  }
  // Behind bars. What he had in the pack is locked up in the same room, for whoever comes to get him.
  void Jail(int m) {
    if (!Running() || !Valid(m) || Cage<0 || Crew[m].state!=S::Captured) return;
    Drop(m);
    for (int i=0;i<Loot.Count;++i) if (auto& item=Loot.Items[i]; item.State==ELootState::World && item.Cell==Crew[m].cell && item.Cell!=item.Id) item.Cell=Vault;
    Crew[m].cell=Crew[m].prison=Cage;
    ++Crew[m].jailed;
  }
  // The Fiscal puts something from the dock back on its shelf. False when there is nothing of theirs left there.
  bool Reclaim() {
    if (!Running()) return false;
    for (int i=Loot.Count-1;i>=0;--i) {
      auto& item=Loot.Items[i];
      if (item.State!=ELootState::Delivered) continue;
      for (auto& bag:Bags) if (bag.Delivered>=item.Value) {
        bag.Delivered-=item.Value;
        item.State=ELootState::World;
        item.Cell=item.Id;
        Round.bExitOpen=TotalDelivered()>=Round.LootTarget;
        return true;
      }
    }
    return false;
  }
  bool Rescue(int m,int target) {
    if (!Free(m) || !Valid(target) || Bags[m].bCarryingHeavy) return false;
    auto& t=Crew[target];
    if (!Reaches(m,target)) return false;
    if (t.helper>=0 || !Rescuable(t)) return false;
    t.helper=m;
    t.progress=0;
    return true;
  }
  bool SelfHelp(int m) {
    if (!Running() || !Valid(m) || !Crew[m].online || !SelfPossible(Crew[m])) return false;
    Crew[m].kit=false;
    Recover(m);
    return true;
  }
  // Seconds of help this one needs: from the floor, or from behind the lock.
  double Need(int m) const {
    const auto& t=Crew[m];
    return Rules.revive*(!AtCage(t) ? 1 : t.helper>=0 && t.helper==Card ? .4 : t.Lock()*Force);
  }
  bool Caged(int m) const { return Valid(m) && AtCage(Crew[m]); }
  // The lock gave way from the inside.
  bool Escape(int m) {
    if (!Running() || !Caged(m)) return false;
    Recover(m);
    return true;
  }
  // Dropped on the way to the cage: back on shaky feet.
  bool Slip(int m) {
    if (!Running() || !Valid(m) || Crew[m].state!=S::Captured || AtCage(Crew[m])) return false;
    Drop(m);
    Recover(m);
    return true;
  }
  // Achados e Perdidos opens the cage from afar. It costs the only spare fuse and blacks out the store.
  bool ReturnAtCounter(int m,int target,int counter) {
    if (!Free(m) || !Valid(target) || Crew[m].cell!=counter || !Crew[target].online ||
        !Fuse || Returned || (Crew[target].state!=S::Dead && !AtCage(Crew[target])) || !Power.powered(Circuit::Lights)) return false;
    Fuse=false;
    Returned=true;
    Power.setGenerator(false);
    Crew[target].cell=counter;
    Recover(target);
    Hold.reset();
    Resolve();
    return true;
  }
  bool Connect(int m,bool online) {
    if (!Running() || !Valid(m) || online==Crew[m].online) return false;
    auto& t=Crew[m];
    Interrupt(m);
    t.online=online;
    t.inside=false;
    t.offline=online ? 0 : Rules.grace;
    Hold.reset();
    Resolve();
    return true;
  }
  void SetInZone(int m,bool inside) {
    if (!Running() || !Valid(m) || Crew[m].inside==inside) return;
    Crew[m].inside=inside;
    Hold.reset();
  }
  void SetEmergency(bool on) {
    if (Running() && on!=Emergency) { Emergency=on; Hold.reset(); }
  }
  double Progress() const { return Hold.progress(); }
  void ExpireMission(EEscape how=EEscape::Incomplete) { if (Running()) Fail(how); }

  // Mission simulation supplies fixed substeps. Expiry wins a tie with aid.
  // pressed: who is too close to the chase to be helped, one bit each.
  void Step(double dt,bool danger,unsigned pressed=~0u) {
    if (!Running() || !std::isfinite(dt) || dt<=0 || dt>.25) return;
    const unsigned before=Occupants();
    const bool eligibleAtStart=Ready(before);
    for (int i=0; i<Humans; ++i) {
      auto& t=Crew[i];
      t.pingLife=std::max(0.,t.pingLife-dt);
      if (!t.online && t.state!=S::Dead && (Cage<0 || t.state!=S::Captured) && (t.offline-=dt)<=1e-9) { Collect(i); continue; }
      if (t.state==S::Recovered && (t.weakness-=dt)<=1e-9) t.state=S::Healthy;
      if (t.state==S::Recovering && (t.expiry-=dt)<=1e-9) {
        t.state=S::Recovered;
        t.weakness=Rules.vulnerable;
      }
      if (t.state==S::Downed) t.state=S::Bleeding;
      if ((t.Fallen() || t.state==S::Carried) && (t.expiry-=dt)<=1e-9) Collect(i);
    }
    for (int i=0; i<Humans; ++i) {
      auto& t=Crew[i];
      const int h=t.helper;
      if (h<0) continue;
      if ((danger && (pressed>>i&1)) || !Active(h) || !Reaches(h,i) || !Rescuable(t)) { Interrupt(i); continue; }
      if ((t.progress+=dt)+1e-9 >= Need(i)) Recover(i);
    }
    Resolve();
    if (!Running()) return;
    const unsigned mask=Occupants();
    const bool clear=eligibleAtStart && Ready(mask) && mask==before;
    if (!Hold.update(dt,clear,Round.bExitOpen,danger,mask) || !Ready(Occupants())) return;
    int escaped=0;
    bool carried=false;
    for (int i=0; i<Humans; ++i) carried|=Crew[i].state==S::Carried && (mask&(1u<<i));
    for (int i=0; i<Humans; ++i) {
      Interrupt(i);
      if (mask&(1u<<i)) { Crew[i].state=S::Extracted; ++escaped; }
      else Drop(i);
    }
    Outcome=Emergency ? EEscape::Emergency : escaped==Humans && !carried ? EEscape::Perfect : EEscape::Partial;
    Score=(300+std::min(TotalDelivered(),100)*10)*escaped/Humans;
    if (carried) Score=Score*3/4; // Saved, yet reviving first pays more.
    if (Emergency) Score/=2;
    Round.Result=EHeistResult::Won;
  }

private:
  deubicho::ExtractionHold Hold;
  bool Near(int a,int b) const {
    return Valid(a) && Valid(b) && a!=b && Crew[b].online && Crew[a].cell==Crew[b].cell;
  }
  // The cage lock can be worked from outside, through the bars.
  bool Reaches(int m,int target) const {
    return Near(m,target) || (m!=target && Crew[target].online && AtCage(Crew[target]) && Dock::Manhattan(Crew[m].cell,Crew[target].cell)==1 && !Dock::FFloor::Walled(Crew[m].cell,Crew[target].cell));
  }
  static bool AtCage(const deubicho::Member& t) { return t.state==S::Captured && t.cell==t.prison; }
  static bool Rescuable(const deubicho::Member& t) { return t.Fallen() || AtCage(t); }
  static bool SelfPossible(const deubicho::Member& t) { return t.Fallen() && t.kit; }
  void Recover(int m) {
    Interrupt(m);
    auto& t=Crew[m];
    t.state=S::Recovering;
    t.expiry=1;
    t.prison=-1;
    t.inside=false;
  }
  // Nobody came for him, or he lost his connection. A store with a cage locks him up, it does not kill.
  void Collect(int m) {
    if (Cage<0) { Die(m); return; }
    OnCaught(m,Cage);
    Jail(m);
  }
  void Die(int m) {
    Interrupt(m);
    Drop(m);
    auto& t=Crew[m];
    t.state=S::Dead;
    t.inside=false;
    t.prison=-1;
    Hold.reset();
  }
  void Fail(EEscape result) { Round.Result=EHeistResult::Lost; Outcome=result; Hold.reset(); }
  void Resolve() {
    bool hope=false;
    Round.CrewAlive=0;
    for (int i=0; i<Humans; ++i) {
      const auto& t=Crew[i];
      if (t.state==S::Dead) continue;
      ++Round.CrewAlive;
      hope |= t.Standing() || t.state==S::Recovering || (t.Fallen() && (t.kit || Cage>=0)) ||
              (t.state==S::Captured && t.online); // alive as long as the night is
    }
    if (!hope) Fail(EEscape::Defeat);
  }
  unsigned Occupants() const {
    unsigned mask=0;
    for (int i=0; i<Humans; ++i) {
      if (!Active(i) || !Crew[i].inside) continue;
      const int friendly=Passenger(i);
      if (friendly>=0) mask|=(1u<<i)|(1u<<friendly); // Whoever is carried leaves with the carrier.
      else if (Free(i)) mask|=1u<<i;
    }
    return mask;
  }
  bool Ready(unsigned mask) const {
    if (!mask || !Evidence || !Round.bExitOpen) return false;
    if (Emergency) return Power.emergencyExitAvailable();
    if (!Power.powered(Circuit::Exit)) return false;
    for (int i=0; i<Humans; ++i)
      if (Crew[i].state!=S::Dead && !AtCage(Crew[i]) && !(mask&(1u<<i))) return false; // the caged one can be left behind, and the night will say so
    return true;
  }
};
