// Server-side inventory, survival and extraction invariants.
#include "HeistRules.h"
#include "HeistSession.h"
#include <cmath>
#include <cstdio>
#include <limits>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using R = EHeistResult;
using deubicho::ExtractionHold;

// Invariantes: o que cada mochila diz carregar/entregar bate com o registro; mundo não tem dono.
static bool Consistent(const FHeistSession& S) {
  int64 Carried[4] = {0, 0, 0, 0}, Delivered = 0;
  for (int32 i = 0; i < S.Loot.Count; ++i) {
    const FLootItem& It = S.Loot.Items[i];
    if (It.State == ELootState::World && It.Owner != -1) return false;
    if (It.State == ELootState::Carried) { if (It.Owner < 0 || It.Owner >= S.Humans) return false; Carried[It.Owner] += It.Value; }
    if (It.State == ELootState::Delivered) Delivered += It.Value;
  }
  int64 BagDelivered = 0;
  for (int32 m = 0; m < 4; ++m) { if (Carried[m] != S.Bags[m].Carried) return false; BagDelivered += S.Bags[m].Delivered; }
  return Delivered == BagDelivered;
}
static void Fill(FHeistSession& S, int32 Items, int32 Value) { for (int32 id = 1; id <= Items; ++id) S.Loot.Add(id, Value, false); }

using S=ECrewStatus;
using E=EEscape;
static void advance(FHeistSession& s,int steps,bool danger=false) {
  for(int i=0;i<steps;++i) { s.Step(.05,danger); CHECK(Consistent(s)); }
}
static FHeistSession ready() {
  FHeistSession s;
  s.Start(2,2);
  Fill(s,3,2);
  CHECK(s.PickUp(0,1,0) && !s.PickUp(1,1,0));
  CHECK(s.Deliver(0,0)==2 && s.Deliver(0,0)==0);
  s.Evidence=true;
  s.SetInZone(0,true);
  s.SetInZone(1,true);
  return s;
}
int main() {
  FHeistSession s;
  CHECK(!s.PickUp(0,0,0) && !s.SelfHelp(0) && !s.Carry(-1,8));
  s.Start(2,3); Fill(s,3,1);
  CHECK(!s.Loot.Add(1,1,false) && !s.Loot.Add(0,1,false) && !s.Loot.Add(4,0,false));
  CHECK(!s.PickUp(-1,1,0) && !s.PickUp(3,1,0) && !s.PickUp(1,0,0));
  CHECK(!s.PickUp(0,1,NAN) && !s.PickUp(1,1,1e9f) && !s.PickUp(2,99,0));
  s.OnDowned(99);s.SetInZone(-1,true);
  CHECK(s.PickUp(1,1,0) && !s.Deliver(1,1e9f));
  s.OnDowned(1);
  CHECK(s.Bags[1].Carried==1 && !s.PickUp(1,2,0) && Consistent(s));
  CHECK(s.Ping(1,EPingKind::Help) && !s.Ping(1,EPingKind::Help));
  CHECK(s.Rescue(0,1) && !s.Rescue(2,1) && !s.Carry(2,1));
  advance(s,57);advance(s,1,true);
  CHECK(s.Crew[1].helper<0 && s.Rescue(2,1));
  advance(s,40);s.Connect(2,false);
  CHECK(s.Crew[1].progress==0 && s.Connect(2,true));
  CHECK(s.Rescue(0,1));advance(s,59);CHECK(s.Crew[1].Fallen());
  advance(s,1);CHECK(s.Crew[1].state==S::Recovering && !s.Active(1));
  advance(s,20);CHECK(s.Crew[1].state==S::Recovered && s.Bags[1].Carried==1);
  s.Damage(1);CHECK(s.Crew[1].Fallen());
  CHECK(s.PickUp(0,2,0) && s.Carry(0,1) && s.Bags[0].Carried==0 && !s.PickUp(0,2,0));
  advance(s,20);CHECK(s.Crew[1].expiry<40 && s.Crew[1].state==S::Carried);
  s.Connect(0,false);CHECK(s.Crew[1].Fallen());s.Connect(0,true);
  CHECK(s.OnCaught(1,3) && !s.OnCaught(1,3) && s.Bags[1].Carried==0);
  CHECK(s.Loot.Items[0].Cell==0 && s.PickUp(2,1,0) && !s.Rescue(0,1));
  s.Crew[0].cell=s.Crew[1].cell=3;
  {
    auto far=s; // the chase is elsewhere: helping goes on. Next to it, it does not.
    CHECK(far.Rescue(0,1)); for(int i=0;i<80;++i) far.Step(.05,true,1u); CHECK(far.Active(1) && Consistent(far));
    auto near=s;
    CHECK(near.Rescue(0,1)); for(int i=0;i<80;++i) near.Step(.05,true,2u); CHECK(!near.Active(1) && near.Crew[1].helper<0);
  }
  CHECK(s.Rescue(0,1));advance(s,80);CHECK(s.Active(1) && Consistent(s));
  s.Start(8,2);s.Loot.Add(1,4,true);
  CHECK(s.PickUp(1,1,0));s.OnDowned(1);CHECK(s.Bags[1].Carried==0 && s.PickUp(0,1,0));
  s.OnDowned(0);CHECK(s.Outcome==E::Defeat);
  s.Start(8,1);s.OnDowned(0);CHECK(s.Running() && s.SelfHelp(0));advance(s,20);
  s.OnDowned(0);CHECK(s.Outcome==E::Defeat && !s.SelfHelp(0));
  // The cage keeps, it does not kill: alone in there the night goes on, and nothing in it can hurt him.
  s.Start(8,1);s.OnCaught(0,2);CHECK(s.Running() && !s.SelfHelp(0) && !s.Escape(0));
  s.Crew[0].cell=2;s.Damage(0);advance(s,20*300);
  CHECK(s.Running() && s.Caged(0) && !s.SelfHelp(0) && s.Escape(0) && !s.Escape(0));advance(s,20);CHECK(s.Active(0));
  s.OnCaught(0,2);s.Crew[0].cell=2;CHECK(s.Running());s.ExpireMission();CHECK(s.Outcome==E::Incomplete);
  s.Start(8,2);s.OnCaught(1,2);s.Crew[1].cell=2;s.OnDowned(0);CHECK(s.Running()); // one inside is still hope
  { // a store with a cage collects whoever nobody helped, and locks up his food in the same room
    s=ready();s.Cage=5;s.Vault=6;s.Rules.bleed=3;CHECK(s.PickUp(1,2,0));s.OnDowned(1);advance(s,60);
    CHECK(s.Caged(1) && s.Crew[1].cell==5 && !s.Bags[1].Carried && s.Loot.Items[1].Cell==6 && s.Crew[1].jailed==1);
    s.OnDowned(0);CHECK(s.Running());advance(s,61);CHECK(s.Running() && s.Caged(0)); // both: still not over
    CHECK(s.Escape(0));advance(s,20);s.Fuse=true;CHECK(s.ReturnAtCounter(0,1,5) && s.Crew[1].state==S::Recovering);advance(s,20);
    s.Power.setGenerator(true);s.OnCaught(1,5);s.Jail(1);CHECK(s.Crew[1].Lock()==1.5 && s.Rescue(0,1));
    advance(s,80);CHECK(s.Caged(1));advance(s,10);CHECK(s.Crew[1].state==S::Recovering);
  }
  { // fifteen seconds without a connection: with a cage in the store it locks him up once, alive, and he comes back to be freed
    s=ready();s.Evidence=false;s.Cage=5;s.Vault=6;CHECK(s.PickUp(1,2,0));s.Connect(1,false);advance(s,299);CHECK(s.Crew[1].Standing());
    advance(s,200);CHECK(s.Caged(1) && s.Crew[1].jailed==1 && s.Loot.Items[1].Cell==6 && !s.Bags[1].Carried);
    CHECK(s.Connect(1,true) && s.Caged(1));s.Crew[0].cell=5;CHECK(s.Rescue(0,1));advance(s,80);CHECK(s.Active(1));
    s.Crew[1].cell=9;s.OnCaught(1,5);s.Connect(1,false);advance(s,400);CHECK(s.Crew[1].state==S::Captured && s.Crew[1].jailed==1); // already on his way there
    CHECK(s.Slip(1));advance(s,301);CHECK(s.Caged(1) && s.Crew[1].jailed==2);
  }
  { // the lock: with the card in hand it is quick, forced it is slow, and the card only counts in the paw that has it
    s.Start(8,3);s.Force=3;s.Crew[0].cell=s.Crew[2].cell=2;s.OnCaught(1,2);s.Crew[1].cell=2;
    CHECK(s.Need(1)==9 && s.Rescue(0,1));advance(s,179);CHECK(s.Caged(1));advance(s,1);CHECK(!s.Caged(1));advance(s,20);
    s.OnCaught(1,2);s.Card=2;CHECK(s.Rescue(0,1) && s.Need(1)==9);s.Interrupt(0);CHECK(s.Rescue(2,1));advance(s,23);CHECK(s.Caged(1));advance(s,1);CHECK(!s.Caged(1));
  }
  { // through the bars, never through a wall
    s.Start(8,2);const int c=Dock::At(0,10,3);s.OnCaught(1,c);s.Crew[1].cell=c;
    s.Crew[0].cell=Dock::At(0,12,3);CHECK(Dock::FFloor::Walled(Dock::At(0,11,2),Dock::At(0,12,2)));s.Crew[1].cell=s.Crew[1].prison=Dock::At(0,11,2);s.Crew[0].cell=Dock::At(0,12,2);CHECK(!s.Rescue(0,1));s.Crew[0].cell=Dock::At(0,11,3);CHECK(s.Rescue(0,1));
  }
  s=ready();s.Rules.bleed=3;
  s.PickUp(1,2,0);s.OnDowned(1);CHECK(s.Rescue(0,1));advance(s,60);
  CHECK(s.Crew[1].state==S::Dead && !s.ReturnAtCounter(0,1,0));
  s.Fuse=true;
  CHECK(s.ReturnAtCounter(0,1,0) && !s.ReturnAtCounter(0,1,0));
  CHECK(!s.Power.powered(FHeistSession::Circuit::Exit));
  advance(s,20);CHECK(s.Bags[1].Carried==0 && s.PickUp(0,2,0) && !s.PickUp(1,2,0));
  s.OnDowned(1);advance(s,60);s.Fuse=true;
  CHECK(!s.ReturnAtCounter(0,1,0) && Consistent(s));
  s=ready();advance(s,59);CHECK(s.Running());advance(s,1);
  CHECK(s.Outcome==E::Perfect && s.Crew[1].state==S::Extracted);
  int full=s.Score;advance(s,100);CHECK(s.Score==full && !s.Connect(0,false));
  s=ready();advance(s,59);s.OnCaught(1,1);advance(s,64);CHECK(s.Progress()==0 && s.Crew[1].state==S::Captured);
  s.SetEmergency(true);s.Evidence=false;advance(s,60);CHECK(s.Running());
  s.Evidence=true;advance(s,60);CHECK(s.Outcome==E::Emergency && s.Score<full/2);
  s=ready();s.OnCaught(1,2);advance(s,60);CHECK(s.Running());s.Crew[1].cell=2; // on the way there they can still wait; behind bars they can be left
  advance(s,61);CHECK(s.Outcome==E::Partial && s.Crew[1].state==S::Captured && s.Score==full/2);
  s=ready();advance(s,40);s.Power.setGenerator(false);advance(s,60);CHECK(s.Progress()==0);
  s.Power.setGenerator(true);advance(s,50);s.Connect(1,false);s.Connect(1,true);
  CHECK(s.Progress()==0 && s.TotalDelivered()==2);s.SetInZone(1,true);
  advance(s,50);advance(s,1,true);CHECK(s.Progress()==0);
  s.Connect(1,false);advance(s,359);CHECK(s.Running());advance(s,2);
  CHECK(s.Outcome==E::Partial && s.Score==full/2);
  // Carrying a friend to the exit saves them, but is worth less than reviving them first.
  s=ready();s.OnDowned(1);CHECK(s.Carry(0,1));advance(s,59);CHECK(s.Running());advance(s,1);
  CHECK(s.Outcome==E::Partial && s.Crew[0].state==S::Extracted && s.Crew[1].state==S::Extracted);
  CHECK(s.Crew[1].carrier<0 && s.Score<full && s.Score>full/2);
  const int saved=s.Score;
  s=ready();s.OnDowned(1);s.SetEmergency(true);advance(s,60);
  CHECK(s.Outcome==E::Emergency && s.Crew[1].state!=S::Extracted);
  const int abandoned=s.Score;
  s=ready();s.SetEmergency(true);s.OnDowned(1);CHECK(s.Carry(0,1));advance(s,60);
  CHECK(s.Outcome==E::Emergency && s.Crew[1].state==S::Extracted);
  CHECK(s.Score>abandoned && s.Score<saved);
  s=ready();s.OnDowned(1);s.Carry(0,1);advance(s,40);s.Interrupt(0);advance(s,1);CHECK(s.Running() && s.Progress()==0);
  s=ready();s.Rules.bleed=2;s.OnDowned(1);s.Carry(0,1);advance(s,41);
  CHECK(s.Crew[1].state==S::Dead && s.Running());advance(s,60);CHECK(s.Outcome==E::Partial && s.Score==full/2);
  s=ready();s.ExpireMission();CHECK(s.Outcome==E::Incomplete && !s.Score);
  s.Start(2,2);Fill(s,64,2);CHECK(!s.Loot.Add(65,1,false));
  ExtractionHold h(.1);
  CHECK(!h.update(.05,true,true,false,3));
  CHECK(!h.update(.05,true,true,false,5));
  CHECK(h.update(.1,true,true,false,9));
  CHECK(!h.update(.1,true,true,false,16));
  std::printf("HeistSession: %d failures\n",Fails);
  return Fails!=0;
}
