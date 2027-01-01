#pragma once
#include <cmath>
#include <cstdio>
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
#include "Rules/Mode.h"
#include "Rules/Grab.h"
#include "Rules/CageTricks.h"
#include "Rules/Director.h"
#include "Rules/Shifts.h"
#include "Rules/Virus.h"

// Game-thread mission. Only commands cross the trust boundary, never client positions or timers.
enum class EFiscalAct : uint8 { Roam, Look, Notice, Strike, Recover, Drag, Tidy, Dazzled, Taunt, Slam };
// What the store's loudspeaker is saying.
enum class ECall : uint8 { None, Midnight, Overtime, Truck, Spill, Cut };

namespace deubicho {
struct FLocker { int cell; double x,y,yaw; };
// Its back to the side given, looking at the other.
constexpr FLocker Against(int cell,int side) { return {cell,cell%Dock::Width*200.+Dock::DX[side]*68,cell/Dock::Width*200.+Dock::DY[side]*68,side==Dock::Right ? 180. : side==Dock::Down ? -90. : side==Dock::Left ? 0. : 90.}; }
inline constexpr FLocker LockerTable[]={
    Against(Dock::At(0,8,4),Dock::Up),Against(Dock::At(0,20,1),Dock::Up),Against(Dock::At(0,33,10),Dock::Up),Against(Dock::At(0,7,13),Dock::Up),
    Against(Dock::At(0,46,26),Dock::Right),Against(Dock::At(0,51,30),Dock::Down),Against(Dock::At(0,22,32),Dock::Down),
    Against(Dock::At(1,8,9),Dock::Left),Against(Dock::At(1,25,10),Dock::Right),Against(Dock::At(1,48,13),Dock::Up),Against(Dock::At(1,18,31),Dock::Left),
    Against(Dock::At(2,9,5),Dock::Up),Against(Dock::At(2,33,27),Dock::Down),Against(Dock::At(2,48,11),Dock::Left)};
class HappyMart : Walker {
public:
  using Walker::Centre;
  using Walker::CellAt;
  using S=ECrewStatus;
  using C=PowerGrid::Circuit;
  static constexpr int Exit=Dock::Planta::Van, Drop=Dock::Drop, // out by the van, and where food is handed over: inside, by the middle door
      Security=Dock::At(1,17,10), Switch=Dock::At(2,33,10), Door=Dock::At(0,23,3),
      Counter=Dock::At(0,50,31), Pallet=Dock::At(0,18,5), Camera=Dock::At(0,30,31), // the camera hangs over the tills and looks south
      Card=Dock::Planta::Card, Panel=Dock::Planta::Panel, Breaker=Dock::Planta::Breaker, // three ways to open the cage
      Kits[2]={Dock::At(0,6,31),Dock::At(1,50,10)}, Fuses[2]={Dock::At(0,14,5),Dock::At(2,48,29)};
  static_assert(Dock::In(Dock::Named("Segurança"),Security) && Dock::In(Dock::Named("Gerador"),Switch) && Dock::In(Dock::Named("Câmara fria"),Door) &&
      Dock::In(Dock::Named("Devoluções"),Counter) && Dock::In(Dock::Named("Estoque"),Pallet) && Dock::FFloor::Den(Dock::Planta::Cage));
  // The front of the store. Gather: the car park, nobody hunts and the clock stands still. Enter: the middle door is open.
  // Shut: locked for everybody. Leave: food and tape are done, the middle door opens again and stays open.
  enum class EGate : uint8 { Gather, Enter, Shut, Leave };
  static constexpr int Patience=1200,Count3=60; // ticks: a minute for the last one, three seconds of countdown
  // What has been used on the cage since it last shut. One is enough, in any order. Bits, so they replicate as one byte.
  enum EWay : int { WayCard=1, WayPanel=2, WayBreaker=4 };
  enum class Command : uint8 {
    Right, Down, Left, Up, Use, Aid, Carry, Release, Self, Return, Help, Emergency, Cancel, Throw, Climb, Trick // Trick: target is CageTricks::Pack
  };

  const FHeistSession& State() const { return game; }
  int Guard() const { return guard; }
  bool Lurking() const { return feint>=0; }                     // the hunt is over, but he is waiting round the corner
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
  static constexpr int Lockers=14;
  static constexpr const FLocker (&LockerAt)[Lockers]=LockerTable;
  static int LockerNear(Point p) { for (int i=0;i<Lockers;++i) if (Gap(p,{LockerAt[i].x,LockerAt[i].y})<LockerReach) return i; return -1; }
  int Locker(int m) const { return game.Valid(m) ? locker[m] : -1; }
  static constexpr double Reach=125,Hauling=300,LockerReach=135;
  // cm per second. The pawn and the rehearsal share these.
  static constexpr double Pace(EStealthMove s) { return s==EStealthMove::Run ? 420 : s==EStealthMove::Walk ? 200 : 100; }
  // A full pack is slower than he is. Greed has to be a choice.
  static constexpr double Burden(int carried) { return carried<=2 ? 1 : carried>=12 ? .7 : 1-.03*(carried-2); }
  static constexpr double CrawlPace=70,CarryPace=140;
  static constexpr int Rewire=1200; // ticks: 1 min. With ten monsters in, the cage fills more than twice a night
  static constexpr int Alone=900; // 45 s for a friend to open the cage before he may try to get out by himself
  static constexpr int Up=40,Laden=70; // ticks on a ladder, and with arms or pack full
  // Real movement. The server owns the pawn and reports where it stands.
  bool AtDoor(int m) const { const int c=game.Crew[m].cell; return Dock::Outside(c) && Dock::Middle(c) && Dock::Row(c)<=Dock::Front+1; } // four metres
  bool Place(int m,double x,double y,EStealthMove stance,bool moving) {
    if (!game.Running() || !game.Valid(m) || !std::isfinite(x) || !std::isfinite(y) || stance>EStealthMove::Run) return false;
    auto& a=game.Crew[m];
    if ((!a.Standing() && !a.Fallen()) || locker[m]>=0 || up[m]>0 || HeldBy(m)>=0) return false;
    int next=CellAt({x,y});
    if (next<0) return false;
    if (!floor.Open(next) || (Dock::Outside(next)!=Dock::Outside(a.cell) && (floor.Doors==Dock::EFront::Shut || (gate==EGate::Enter && Dock::Outside(next))))) next=a.cell; // leaning on a shut door still counts as this side of it
    at[m]={x,y};
    if (a.Fallen()) stance=EStealthMove::Crouch;
    const bool loaded=game.Passenger(m)>=0;
    if (loaded || (stance==EStealthMove::Run && Winded(m))) stance=EStealthMove::Walk;
    if (moving && (loaded || stance==EStealthMove::Run)) delay[m]=effort[m]=2*Step;
    if (next!=a.cell) Enter(m,next,stance);
    Hide(m,!loaded && !game.Bags[m].bCarryingHeavy && stance==EStealthMove::Crouch && floor.Tile(next)=='H');
    return true;
  }
  EGate Gate() const { return gate; }
  bool Begun() const { return begun; }                           // the clock is running and the store is awake
  int Missing() const {                                          // Gather: who is not by the middle door. Enter: who is still outside
    int n=0;
    for (int i=0;i<game.Humans;++i) n+=game.Crew[i].online && (gate==EGate::Gather ? !AtDoor(i) : gate==EGate::Enter && Dock::Outside(game.Crew[i].cell));
    return n;
  }
  double GateLeft() const { return gate!=EGate::Gather ? 0 : ready>0 ? (Count3-ready)*Step : waited>0 ? (Patience-waited)*Step : 0; } // the countdown, or how long they still wait for the last one
  bool Counting() const { return gate==EGate::Gather && ready>0; }
  // The six creatures of Shifts.h. Kind is the row of Roster; an act of Away is not in the store.
  const Beast& Of(int kind) const { return kind==0 ? static_cast<const Beast&>(watchman) : kind==1 ? static_cast<const Beast&>(till) : kind==2 ? static_cast<const Beast&>(cart) : kind==3 ? static_cast<const Beast&>(janitor) : kind==4 ? static_cast<const Beast&>(stocker) : static_cast<const Beast&>(brood); }
  void ShineOn(int kind,bool lit) { if (kind>=0 && kind<Beasts) beamed[kind]=lit; } // whether a torch is on it, only the engine can tell
  int HeldBy(int m) const { return cart.act==EBeastAct::Hold && cart.mark==m ? int(EBeastKind::Cart) : -1; } // dragged about: he is at Stands, like in the Fiscal's hand
  double Listed(int m) const { return listed[m]*Step; }          // seconds left with the Till's mark on him
  bool Slipping(int m) const { return slid[m]>0; }
  bool Wet(int cell) const { for (int c:puddles) if (c==cell) return cell>=0; return Dock::In(Spray,cell) || Dock::In(Tank,cell) || Dock::In(Pumps,cell); }
  const int (&Puddles() const)[12] { return puddles; }           // mopped cells, -1 for none
  static constexpr int Trail=24; // crumbs on the floor at once
  const Print (&Crumbs() const)[Trail] { return crumbs; }       // crumbs on the floor, cell -1 for none: the Fiscal follows them
  ECatch Coming() const { return act==EFiscalAct::Strike && game.Valid(victim) ? From(victim) : ECatch::None; } // during the wind-up: play its tell, CatchTable
  const FCatchNow& Caught() const { return lastCatch; } // the last catch: who, how, whom and when; Rules/Grab.h says what to play
  int ClockedIn() const { return entered; }                      // bits: who has come in at an hour so far. Bit Beasts is the guest of five o'clock, the next four the old four with Tuning::lineup
  const char* Entry() const { // what the loudspeaker prints while somebody clocks in
    if (ticks>=entryEnds) return "";
    const int clock=int(std::lround(entryHour*60))%(24*60);
    std::snprintf(said,sizeof(said),"%02d:%02d  %s",clock/60,clock%60,entryText);
    return said;
  }
  int Pursuing(int m) const { return Chasers(m,false); }
  // The store in the screen. Read Glitched() for whom and what; every real number stays where it was.
  const Glitch& Glitched() const { return virus.now; }
  bool Infected(int m) const { return virus.On(ticks) && virus.now.target==m; }
  double Age() const { return ticks*Step; }                      // seconds of night, the clock of Glitch::start (in ticks)
  // The three floors.
  const Dock::FFloor& Map() const { return floor; }              // tonight's store: door, hatch
  double Climbing(int m) const { return game.Valid(m) && up[m]>0 ? 1-double(up[m])/span[m] : 0; } // 0 to 1 on the ladder of his cell. Above 0 the rules own him: then he is at Stands
  double GuardClimb() const { return double(climb)/Walker::Climbing; } // the same for the Fiscal
  // The cage.
  int LockWays() const { return ways; }                          // EWay bits
  bool Spent(int way) const { return (burnt&way) && ticks-rewired[way]<Rewire; } // panel and breaker open it once, then he pulls the wires out and puts them back 1 min later
  int CardHolder() const { return game.Card; }                   // -1: still in the cold room
  bool HatchOpen() const { return !floor.bHatchShut; }           // the panel's shortcut into his office
  double Heat(int sector) const { return heat[sector]; }         // how much he wants to look there
  // Lost somebody: the lamps of the aisle where they vanished go out while he hunts, slowly and once, never over a player.
  static constexpr int GloomFall=60,GloomReach=6; // ticks to go fully dark (3 s, back as slowly once the hunt ends); cells round the spot
  int GloomAt() const { return gloomAt; }                        // -1: every lamp as the power has it
  double GloomLevel() const { return double(gloomed)/GloomFall; } // 0 to 1, only rises while he hunts
  // How dark the lamp over `tube` goes, 0 to 1. The engine asks the same with the members it shows.
  static double Gloom(int tube,int at,double level,const int* crew,int n) {
    if (at<0 || level<=0 || tube<0 || Dock::SectorOf(tube)!=Dock::SectorOf(at) || Dock::Manhattan(tube,at)>GloomReach) return 0;
    for (int i=0;i<n;++i) if (crew[i]>=0 && Dock::Manhattan(tube,crew[i])<=1) return 0; // the one over your head stays on
    return std::min(1.,level);
  }
  double Gloom(int tube) const {
    int crew[4]={-1,-1,-1,-1};
    for (int i=0;i<game.Humans && i<4;++i) crew[i]=game.Crew[i].cell;
    return Gloom(tube,gloomAt,GloomLevel(),crew,4);
  }
  // Physical objects live in the engine. These are the only ways they reach the rules.
  bool Toss(int m) {
    if (!game.Running() || !game.Valid(m) || !game.Free(m) || distractions[m]<=0) return false;
    --distractions[m];
    return true;
  }
  // The cute thing in each pocket (approved 26/12): each one helps in its own way, never a requirement. Needs Cast().
  // Chonky's biscuit: thrown up to 4 cells, it calls him from up to 20 cells on his floor and he stops 4 s to eat it. Once a night, not mid-chase.
  bool Biscuit(int m,int target) {
    if (!game.Running() || !game.Valid(m) || !game.Free(m) || cast[m]!=1 || pocket[m] || Danger() || target<0 || target>=Dock::Count) return false;
    const int p=game.Crew[m].cell;
    if (Dock::Manhattan(p,target)>4 || !floor.Open(target) || !floor.Clear(p,target)) return false;
    pocket[m]=true;
    snack=target;
    snackEnds=ticks+SnackLife;
    if (Dock::Floor(target)==Dock::Floor(guard) && Dock::Manhattan(target,guard)<=SnackSmell) noise=target;
    return true;
  }
  bool Eating() const { return ticks<munchEnds; } // the engine plays him crouched over the biscuit
  int Snack() const { return snack; }              // where the biscuit lies, -1 for none
  // Sparky's headphones: his steps are heard from 16 cells on the same floor, everybody else's ears reach 8. The engine plays them and lights the icon.
  bool Footsteps(int m) const {
    if (!game.Valid(m) || guard<0 || Dock::Floor(guard)!=Dock::Floor(game.Crew[m].cell)) return false;
    return Dock::Manhattan(guard,game.Crew[m].cell)<=(cast[m]==3 ? PhonesReach : EarsReach);
  }
  // Bandit's spare battery: once a night the torch is full again, even when it ran flat.
  bool Spare(int m) {
    if (!game.Running() || !game.Valid(m) || cast[m]!=0 || pocket[m] || Dead() || !rules().battery) return false;
    pocket[m]=true;
    charge[m]=rules().battery;
    spent[m]=false;
    return true;
  }
  bool Used(int m) const { return game.Valid(m) && pocket[m]; } // the biscuit or the battery is gone for tonight. Sneaky's hairpin and Sparky's headphones never run out
  int Cargo() const { return cargo; }
  // A torch squeezed to a needle: seen from farther away, runs hot for four seconds, and stings his eyes.
  void Lamp(int m,bool on,bool narrow=false) { if (game.Valid(m)) { lamp[m]=on; focus[m]=on && narrow; } }
  bool Narrow(int m) const { return game.Valid(m) && focus[m] && !spent[m] && !shaky[m] && !Dead(); }
  double Charge(int m) const { return spent[m] ? 0 : rules().battery ? double(charge[m])/rules().battery : 1; }
  // The best light on his face this tick and whose it is, -1 for nobody: 0 to 1, from the wide beam far away to the needle up close. Only the engine can tell.
  void Glare(int m,double gain=1) { shiner=m; glow=game.Valid(m) && lamp[m] && !Dead() ? std::clamp(gain,0.,1.) : 0; }
  bool Annoyed() const { return exposure>=.35 || (Resist()>0 && glow>0); } // squinting, slower, still coming
  double Resist() const { return std::max(0,wary-ticks)/double(Wary); }    // above 0 he keeps an arm over his eyes
  double Exposure() const { return exposure; }
  double Wriggle() const { return double(wriggle)/Fight; }
  const Butcher& Blind() const { return butcher; }
  const Mannequin& Doll() const { return doll; }
  void Bring(int m) { // testing: the Mannequin, some ten metres from him by the way it walks
    const auto& way=floor.Route(game.Crew[m].cell);
    for (int c=1;c<Dock::Count;++c) if (way.Valid(c) && way.Distance[c]==5 && floor.Open(c) && !Dock::Outside(c) && floor.Tile(c)!='H') { doll={}; doll.dice=rng; doll.roams=true; doll.guard=c; doll.body=Walker::Centre(c); doll.Begin(EMannequinAct::Pose,Mannequin::Settle); if (Next()%3==0) return; }
  }
  const Promoter& Promo() const { return promo; }
  int Habit(int c) const { return c>=0 && c<Dock::Count ? habit[c] : 0; }
  void Doze() { Calm=1<<29; } // testing: he sleeps all night
  void Learn(int c) { if (c>=0 && c<Dock::Count) habit[c]=std::max(habit[c],1); } // from another night
  double Warmth(int m) const { return frost[m].warmth; }
  const Dangler& Above() const { return dangler; }
  void Lure(int m) { if (game.Valid(m)) { dangler.Arrive(0); dangler.body=at[m]; dangler.Begin(EDanglerAct::Lower,Dangler::Drop); } } // testing
  void Shine(bool on) { shone=on; } // whether anybody lights him up, only the engine can tell
  int Burping() const { return ticks<gasEnds ? gas : -1; }
  void Watch(bool seen) { watched=seen; } // whether anybody has the doll in sight, only the engine can tell
  int Tosses(int m) const { return distractions[m]; }
  // Nobody left on his feet outside, or they have taken 45 s already: whoever is inside may try one of the tricks that are left, see Rules/CageTricks.h.
  bool CanPick(int m) const {
    if (!game.Caged(m) || !game.Crew[m].online || !tricks.Hope(m)) return false;
    if (jailed[m] && ticks-since[m]>=Alone) return true;
    for (int i=0;i<game.Humans;++i) if (const auto& a=game.Crew[i]; i!=m && a.online && (a.Standing() || a.state==S::Recovering || a.state==S::Carried)) return false;
    return true;
  }
  double Picking(int m) const { return game.Caged(m) ? tricks.Progress(m) : 0; } // how far his trick has got
  const CageTricks& Tricks() const { return tricks; }
  // What the director is doing to the night. The engine shows it; its effect on the rules is in Direct.
  const Director& Night() const { return director; }
  bool Dead() const { return director.On(EEvent::TorchesOut); } // every torch, wide or narrow
  double Wade() const { return 1-.25*director.Water(); }        // what is left of anybody's pace, his too
  int Favour() const { return favour; }                         // debt won or lost to tonight's change of contract
  void Summon(EEvent e) { director.Force(e); } // testing
  void Unmask() { if (director.On(EEvent::Impostor)) director.Finish(); }
  // Back from the cage: for 45 s he gets his breath back at half speed, lifts nothing heavy and cannot hold the beam still.
  double Shaken(int m) const { return shaky[m]*Step; }
  // The store collected him from the floor: nobody saw him being dragged.
  bool Swept(int m) const { return game.Caged(m) && !dragged[m]; }
  int Fined() const { return fined; } // items he took back from the dock tonight, one or two for each of them he locks up
  // Who plays: 0 Bandit, 1 Chonky, 2 Sneaky, 3 Sparky, -1 nobody. Small help, never a requirement.
  void Cast(int m,int hero) { if (game.Valid(m)) cast[m]=hero; }
  // On top of Pace and Burden. Bandit is quick with his arms full, Chonky does not feel the first items.
  double Gait(int m) const {
    if (!game.Valid(m)) return 1;
    const auto& bag=game.Bags[m];
    return Wade()*(slid[m]>0 ? .3 : 1)*(cast[m]==0 && bag.bCarryingHeavy ? 1.1 : cast[m]==1 ? Burden(std::max(0,bag.Carried-3))/Burden(bag.Carried) : 1);
  }
  // Eleven to five at the old pace, 15 minutes for the seven hours. The fifth more that the shift got is all in the last hour, the one they run for the door in.
  double Five() const { return Length()/1.2*6/7; } // seconds
  double Hour() const { const double s=ticks*Step; return s<Five() ? 23+6*s/Five() : 29+(s-Five())/(Length()-Five()); }
  EMode Mode() const { return mode; }
  double Elapsed() const { return ticks*Step; } // seconds since the doors locked
  double Anger() const { return std::clamp((Hour()-24)/5,0.,1.); } // 0 till midnight, 1 from five o'clock on: the longer they stay, the less patience he has
  double Length() const { return rules().length; } // of the shift, in seconds
  bool Fading() const { return mode==EMode::BlackFriday && game.Power.powered(C::Lights) && fuseAt-ticks<int(6/Step); } // coughing before it dies
  // The intern whistles on his round and only stops when something is wrong.
  bool Humming() const { return mode==EMode::Intern && ticks>Calm && act==EFiscalAct::Roam && alert.State==EFiscalState::Patrol; }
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
  // He remembers. After a few uses of the same spot, it is on his round.
  bool Found(int m) const { return found[m]; }
  bool Stale(int m) const { return Hidden(m) && habit[game.Crew[m].cell]>=rules().known-1; }
  bool Hidden(int m) const { return game.Valid(m) && hidden[m]; }
  bool DoorClosed() const { return floor.ClosedDoor==Door; }
  bool Connect(int m,bool on) { return game.Connect(m,on); }

  void Start(unsigned seed,int count,Tuning tuning={},int night=1,EMode how=EMode::Overtime) {
    *this=HappyMart{};
    mode=EMode(std::clamp(int(how),0,Modes-1));
    shift=night=std::clamp(night,1,99);
    const bool half=mode==EMode::BlackFriday;
    const int quota=UHeistRules::ForCrew(count,0).LootTarget+2*std::min(night-1,5)+(count==1 ? 5 : count-1); // many paws, more to carry; alone nobody else gets hurt, so there is more to carry
    game.Start(half ? (quota+1)/2-(count>1 ? 2 : 0) : quota,count,tuning); // getting four out of there is work enough
    game.Power.setGenerator(false); // the store sleeps in the dark; tape and exit need it awake
    if (tuning.events) director.Start(seed,int(mode),Length());
    creatures=tuning.creatures;
    loose=tuning.dawn>0;
    if (tuning.Valid()) { Calm=int(tuning.opener/Step+.5); dawn=tuning.dawn; } else { Calm=400; dawn=0; }
    fate=seed*747796405u+9973u;
    tricks.Start(seed);
    virus.Start(seed);
    events=tuning.events;
    for (int i=0;i<4;++i) { charge[i]=rules().battery; distractions[i]=rules().tosses; pocket[i]=false; }
    snack=-1; snackEnds=munchEnds=0;
    rng=seed;
    Next(); // there used to be two cages
    cage=game.Cage=Dock::Planta::Cage;
    game.Force=3;
    begun=!tuning.lobby;
    gate=begun ? EGate::Shut : EGate::Gather;
    floor.Doors=Dock::EFront::Shut;
    floor.bHatchShut=true;
    game.Vault=Dock::At(0,56,2);
    guard=Next()%2 ? Dock::At(0,53,7) : Dock::At(1,50,16);
    body=Centre(guard);
    floor.ClosedDoor=Next()%2 ? Door : -1;
    const auto& paths=floor.Route(begun ? Drop : Exit);
    const auto& walk=floor.Route(Drop);
    std::vector<Spawn> sites;
    // Nine shelves (more on later nights) out of the possible ones, so no two nights ask for the same walk. The heavy one waits on its pallet.
    std::vector<int> stock;
    for (int p=1; p<Dock::Count; ++p) if (floor.Tile(p)=='L' && p!=Frost::Shelf && walk.Distance[p]>5) stock.push_back(p);
    for (int i=0; i<20+2*std::min(night,7) && i<int(stock.size()); ++i) {
      std::swap(stock[i],stock[i+Next()%(stock.size()-i)]);
      game.Loot.Add(stock[i],2+int(Next()%2),false,stock[i]);
    }
    lineup=tuning.lineup;
    bool in[4]={half || night>=3,half || night>=4,half || night>=5,half || night==2 || night>=6};
    if (lineup) for (int k=0;k<4;++k) in[k]=Lineup[int(mode)].guest[k]<=0; // the rest clock in at their hour, see Creatures
    else if (mode==EMode::Audit) for (bool& i:in) if (!i) { i=true; break; } // the inventory needs one more pair of hands
    if (in[0]) butcher.Arrive();
    if (in[1]) promo.Arrive(seed);
    if (in[2]) dangler.Arrive(seed);
    if (in[3]) { doll.Arrive(seed); doll.Begin(EMannequinAct::Gone,0); } // walks in unseen. One new face a night, then all of them
    game.Loot.Add(Pallet,3,true,Pallet);
    game.Loot.Add(Frost::Shelf,5,false,Frost::Shelf); // the good meat is always in the cold
    for (unsigned p=1; p<Dock::Count; ++p) {
      if (paths.Valid(p) && paths.Distance[p]<=3 && (begun || Dock::Row(int(p))>Dock::Front+1)) // nobody starts the night already at the door
        sites.push_back({p,false,floor.Sees(guard,facing,p,false),true});
    }
    for (int i=0; i<game.Humans; ++i) {
      const auto p=SelectRespawn(sites,Next());
      if (!p) { game.ExpireMission(); return; }
      game.Crew[i].cell=int(*p);
      at[i]=Centre(int(*p));
      for (auto& site:sites) if (site.id==*p) site.occupied=true;
    }
    lonely=Quiet()/8-int(Next()%600); // the first visit comes soon after he wakes up
    medical=Kits[Next()%2];
    spare=Fuses[Next()%2];
    if (tuning.captive>=0 && tuning.captive<game.Humans && game.Humans>1) { game.OnCaught(tuning.captive,cage); game.Jail(tuning.captive); } // Operação Chonky: one of them has been in there since yesterday
  }
  int Medical() const { return medical; }
  int Spare() const { return spare; }
  bool Do(int m,Command action,int target=-1,EStealthMove move=EStealthMove::Walk) {
    if (!game.Running() || !game.Valid(m) || !game.Crew[m].online) return false;
    auto& a=game.Crew[m];
    if (!begun && action>Command::Up) return false; // nothing to do out here but walk in
    if (up[m]>0 && action!=Command::Help) return false; // both paws on the ladder
    if (HeldBy(m)>=0 && action==Command::Self) { ++kicks; return true; }
    if (HeldBy(m)>=0 && action!=Command::Help) return false;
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
        if (game.Caged(m)) return Bars(m);
        if (!game.SelfHelp(m)) return false;
        immunity[m]=50;
        Sound(a.cell);
        return true;
      case Command::Trick: return Trick(m,target);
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
    if (action==Command::Climb) return Ladder(m);
    if (!game.Free(m)) return false;
    const int p=a.cell;
    if (action==Command::Use) {
      if (promo.Accept(m)) return true; // chew and smile
      if (locker[m]>=0) { Leave(m); return true; }
      if (const int l=LockerNear(at[m]); l>=0 && LockerAt[l].cell==p && a.Standing() && game.Passenger(m)<0 && !game.Bags[m].bCarryingHeavy) {
        for (int i=0;i<game.Humans;++i) if (locker[i]==l) return false; // one raccoon per locker
        found[m]=(Danger() && floor.Clear(guard,p)) || habit[p]>=rules().known-1; // he watched the door close, or he knows this one
        locker[m]=l;
        at[m]={LockerAt[l].x,LockerAt[l].y};
        Hide(m,true);
        Sound(p,EStealthMove::Walk,false);
        return true;
      }
      if (p==Drop && !Blocked() && game.Deliver(m,0)>0) { handed=ticks; return true; }
      if (Unlock(m,p)) return true;
      if (p==Security && !game.Evidence && game.Power.powered(C::Cameras)) {
        game.Evidence=true; // The register recorded a sale after the store closed.
        game.Power.set(C::Cameras,false);
        return true;
      }
      if (p==medical && !a.kit) { a.kit=true; medical=-1; return true; }
      if (p==spare && !game.Fuse) { game.Fuse=true; spare=-1; return true; }
      for (int j=0; j<game.Loot.Count; ++j)
        if (game.Loot.Items[j].Cell==p && (!Shelved(game.Loot.Items[j]) || Gap(at[m],Spot(p))<Reach) && !(shaky[m] && game.Loot.Items[j].bHeavy) &&
            game.PickUp(m,game.Loot.Items[j].Id,0)) {
          Stir(p,2); // he feels it when the shelves get lighter
          if (mode==EMode::Audit && p==game.Loot.Items[j].Id) { if (gap<0) gapAt=ticks+Count; gap=p; }
          return true;
        }
      if (p==Switch && lock<=0) {
        if (floor.ClosedDoor<0) {
          if (guard==Door) return false;
          for (int j=0;j<game.Humans;++j) if (game.Crew[j].cell==Door) return false;
        }
        floor.ClosedDoor=DoorClosed() ? -1 : Door;
        game.Power.setGenerator(!game.Power.powered(C::Lights));
        cutting=false;
        fuseAt=ticks+int(rules().power*(cast[m]==3 ? 1.1 : 1)*(loose ? .7+Next()%61/100. : 1)/Step); // nobody can count on the minute. Sparky knows generators
        lock=1;
        Sound(p);
        Stir(p,6); // the whole store hums, and he knows who pays the bill
        return true;
      }
      return Ladder(m);
    }
    if (action==Command::Return && !Danger() && game.ReturnAtCounter(m,target,Counter)) {
      at[target]=Centre(Counter);
      Sound(p);
      return true;
    }
    if ((action==Command::Emergency || action==Command::Cancel) && p==Exit && lock<=0 && !Blocked()) {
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
    pending+=std::min(seconds,Length());
    while (pending+1e-10>=Step && game.Running()) {
      pending-=Step;
      Simulate();
    }
  }
private:
  friend struct HuntProbe; // Tools/OffEngine/HuntHarness.cpp looks at the hunt
  friend struct GloomProbe; // Tools/OffEngine/GloomHarness.cpp too
  friend struct FeintProbe; // Tools/OffEngine/FeintHarness.cpp too
  friend struct TrailProbe; // Tools/OffEngine/TrailHarness.cpp too
  friend struct PocketProbe; // Tools/OffEngine/PocketHarness.cpp too
  EMode mode=EMode::Overtime;
  const ModeInfo& rules() const { return ModeTable[int(mode)]; }
  static constexpr int Spray=Dock::Named("Hortifrúti"),Tank=Dock::Named("Cisterna"),Pumps=Dock::Named("Bombas"); // where there is water to wash in
  Watchman watchman; Till till; Cart cart; Janitor janitor; Stocker stocker; Brood brood;
  Virus virus;
  bool beamed[Beasts]={};
  Print prints[48];
  // Crumbs: food in the bag drops one every few steps unless you crouch. He follows them, oldest first, and sweeps each one up.
  static constexpr int CrumbEvery=4,CrumbLife=900,CrumbNose=6,CrumbSight=12; // steps; 45 s; cells on foot to the next; cells he spots one from
  Print crumbs[Trail];
  // The pockets. Ticks are 0.05 s.
  static constexpr int SnackLife=400,SnackSmell=20,Munch=80,PhonesReach=16,EarsReach=8; // 20 s on the floor; cells; 4 s eating; cells
  static constexpr double Hairpin=.7; // of the pushes a screw takes
  bool pocket[4]={};
  int snack=-1,snackEnds=0,munchEnds=0;
  int crumbAt=0,crumbStep[4]={},crumbRead=-1; // ring position, steps since each one's last crumb, tick of the newest he has swept
  int printAt=0,puddles[12]={-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1},puddleAt=0,kicks=0,entered=0,entryEnds=0,listed[4]={},relief[4]={},slid[4]={};
  const char* entryText="";
  double entryHour=0;
  mutable char said[96]={};
  bool lineup=false;
  FCatchNow lastCatch;
  void Catch(ECatch how,int m) { lastCatch={how,m,ticks}; }
  int left=0; // bits as ClockedIn: who clocked out again, Lineup::shift
  void Say(double hour,const char* text) { entryHour=hour; entryText=text; entryEnds=ticks+120; }
  int Pursuing() const { return lineup ? Lineup[int(mode)].pursuers : Pursuers; }
  unsigned fate=1; // the creatures' own dice: what they roll does not move the Fiscal's
  EGate gate=EGate::Shut;
  bool begun=true,creatures=true;
  int waited=0,ready=0;
  int up[4]={},span[4]={1,1,1,1},ways=0,burnt=0,rewired[5]={},lonely=0,errand=0,drawn=-1; bool met=false; // met: the first seat has had him close.   drawn: who he is being led to
  float heat[Dock::Sectors]={};
  Point trail; // which way the quarry was going
  // Inventory: five seconds after a shelf loses something, he comes to count it.
  static constexpr int Count=100;
  int fined=0,since[4]={},rattle[4]={},cast[4]={-1,-1,-1,-1};
  CageTricks tricks;
  int hopeless=0;     // ticks with everybody inside and nobody able to do anything about it
  bool crashed=false; // the door is on the floor, and he is coming to see
  bool jailed[4]={},dragged[4]={},caught[4]={},safe[4]={}; // caught: with his paws at a trick. safe: on the way out of the room
  int away=0,visit=0,idle=0; // his own room: until when he stays out of it, when he next looks in; when he last got anywhere
  static constexpr int Stuck=20; // ticks without 30 cm before he steps aside (was 120: six seconds against a door)
  int detour=-1,jams=0,walked=-9; // the cell he sidesteps to, sidesteps since he last arrived, last tick he walked
  // Lost somebody: 20 s of hunting, at most three hiding places near where they vanished, a listen at each. Quiet ones get away.
  static constexpr int HuntTime=400,Hideouts=3,HuntReach=8,HuntWalk=14; // ticks; cells as the crow flies; cells on foot
  int hunt[Hideouts]={-1,-1,-1},hunts=0,huntAt=0,lost=-1,look=1;
  double huntFace=0;
  int gloomAt=-1,gloomed=0; bool gloomy=false; // the dark aisle: where, ticks into it, still hunting there
  // Hunt over, he pretends to leave: just round the corner he waits, listening, and comes straight back for whoever gets out too soon.
  static constexpr int FeintNear=5,FeintFar=10,FeintWalk=140,FeintWait=80; // cells on foot from where he lost them; ticks to get there; 4 to 6 s waiting
  int feint=-1,feintBy=0,feintEnd=-1; bool tucked[4]={}; // the corner, by when he gives up getting there, when he stops waiting, who was hiding
  Point spot;
  double exposure=0,glow=0;
  int shaky[4]={}; // ticks
  Director director;
  bool events=true,owed=false;
  S before[4]={};
  int blow=-1,ran=-9999,handed=-1,asked=0,visitor=-1,was=-1,favour=0;
  int gap=-1,gapAt=0,fuseAt=0; // fuseAt: when the light has been on for too long
  // The shift runs from 23:00 to 06:00. Hours past midnight count on from 24.
  int At(double hour) const { return int((hour<29 ? (hour-23)/6*Five() : Five()+(hour-29)*(Length()-Five()))/Step); }
  bool Late() const { return ticks>=At(26); }
  void Announce(ECall what,int cell=-1) { call=what; callCell=cell; callEnds=ticks+120; }
  int callCell=-1;
  int shift=1,firm=0;
  bool lamp[4]={true,true,true,true}, focus[4]={}, spent[4]={}, cutting=false, found[4]={};
  int charge[4]={}, shiner=-1,wary=0,stings=0;
  static constexpr int Squint=30,Wary=200;
  int locker[4]={-1,-1,-1,-1};
  // Ticks of 50 ms: 1 s of warning, .55 s of wind-up, 3 s to run after a blow. Calm: asleep after the doors lock, Tuning::opener.
  int Calm=400;
  double dawn=0;
  bool loose=false; // the real game: the light lasts more or less what it should
  static constexpr double Arm=140,Lunge=220; // cm; cm per second
  static constexpr int Warning=20,Windup=11,Stagger=60,Miss=18,Glance=40,Glimpse=12,Fight=14,Order=50;
  FHeistSession game;
  Dock::FFloor floor;
  FFiscalAlert alert;
  unsigned rng=0;
  int victim=0,cage=0,clue=-1,noise=-1,medical=-1,spare=-1;
  int immunity[4]={}, spill=-1, spillAt=0, callEnds=0;
  ECall call=ECall::None;
  int distractions[4]={},ticks=0,timer=0,gaze=0,steady=0,cargo=-1,wriggle=0;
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

  // How many are after this one, not counting creature `but`. Near: how many are close, whatever they are doing.
  int Chasers(int m,bool close,int but=-1) const {
    int n=0;
    const auto add=[&](bool here,bool after,Point where) { n+=here && (close ? Gap(where,at[m])<1000 : after); };
    int his=-1;
    for (int i=0;i<game.Humans;++i) if (his<0 || Gap(at[i],quarry)<Gap(at[his],quarry)) his=i;
    add(true,Danger() && his==m,body);
    add(butcher.Here(),false,butcher.body);
    add(promo.Here(),promo.act==EPromoterAct::Offer && promo.mark==m,promo.body);
    add(doll.Here(),doll.act!=EMannequinAct::Pose && doll.mark==m,doll.body);
    add(dangler.Here(),dangler.act!=EDanglerAct::Perch && dangler.mark==m,dangler.body);
    for (int k=0;k<Beasts;++k) if (k!=but) { const Beast& b=Of(k); add(b.Here(),b.Hunting() && b.mark==m,b.body); }
    return n;
  }
  template<class B> void Turn1(B& b,int kind,BeastWorld& w,const bool* fair) {
    const auto& info=Roster[kind];
    const double hour=info.hour-(lineup ? Lineup[int(mode)].early : 0),stay=lineup && info.hour ? Lineup[int(mode)].shift : 0;
    if (stay>0 && b.Here() && ticks>=At(hour+stay) && b.act!=EBeastAct::Hunt && b.act!=EBeastAct::Hold && b.act!=EBeastAct::Warn) { // its shift is over: it goes when nobody is in its teeth
      b.act=EBeastAct::Away; left|=1<<kind; Say(Hour(),ClockOut); return;
    }
    if (!b.Here()) {
      if (left>>kind&1) return;
      if ((info.hour ? ticks<At(hour) : ticks<=Calm) || (ticks+kind*7)%20) return;
      if (!b.Arrive(w,B::Where,int(sizeof(B::Where)/sizeof(int)))) return;
      if (info.hour) { entered|=1<<kind; Say(hour,info.entry+7); } // the entry starts with its own "HH:MM  "
      return;
    }
    bool prey[4]={};
    for (int i=0;i<game.Humans;++i) prey[i]=fair[i] && (b.mark==i && b.Hunting() ? true : relief[i]<=0 && Chasers(i,false,kind)<Pursuing() && Chasers(i,true,kind)<Company);
    const int had=b.Hunting() ? b.mark : -1;
    w.prey=prey; w.lit=beamed[kind];
    w.hurt=w.shake=w.steal=w.scan=w.call=w.puddle=w.tidy=-1;
    b.Tick(w);
    const auto touched=[&](int m) { immunity[m]=Stagger; relief[m]=Relief; };
    if (w.call>=0) { if (!Danger() && ticks>=away) noise=w.call; if (butcher.Here()) butcher.Hear(w.call); Stir(w.call,3); }
    if (w.hurt>=0) { game.Damage(w.hurt); touched(w.hurt); Catch(OfRoster(kind),w.hurt); }
    if (w.shake>=0) { game.Drop(w.shake); touched(w.shake); Catch(OfRoster(kind),w.shake); Sound(game.Crew[w.shake].cell); }
    if (w.steal>=0) game.Pinch(w.steal);
    if (w.scan>=0) listed[w.scan]=Till::Listed;
    if (w.puddle>=0) { puddles[puddleAt]=w.puddle; puddleAt=(puddleAt+1)%12; }
    if (had>=0 && !b.Hunting() && had<4) relief[had]=std::max(relief[had],Relief/2);
  }
  void Creatures() {
    if (ticks<=Calm) return;
    Dock::FFloor mine=floor;
    mine.bTables=true;
    bool fair[4]={},noisy[4]={};
    int food[4]={};
    for (int i=0;i<game.Humans;++i) {
      const auto& a=game.Crew[i];
      if (relief[i]>0) --relief[i];
      if (slid[i]>0) --slid[i];
      if (listed[i]>0 && --listed[i]%40==0 && !Danger() && a.Standing()) noise=a.cell; // beep
      fair[i]=a.Standing() && locker[i]<0 && !hidden[i] && immunity[i]<=0 && up[i]<=0 && !safe[i] && !Dock::FFloor::Den(a.cell) && !Dock::Outside(a.cell);
      noisy[i]=loud[i]>ticks || listed[i]>0;
      food[i]=game.Bags[i].bCarryingHeavy ? 0 : game.Bags[i].Carried;
    }
    bool pull=kicks>=8;
    if (cart.act==EBeastAct::Hold) {
      const int m=cart.mark;
      if (!game.Crew[m].Standing()) pull=true;
      for (int i=0;i<game.Humans;++i) pull|=i!=m && game.Crew[i].Standing() && Gap(at[i],cart.body)<190;
      if (m>=0) fair[m]=true;
    } else kicks=0;
    BeastWorld w{mine,at,fair,noisy,food,prints,game.Humans,48,ticks,false,pull,&fate};
    Turn1(watchman,0,w,fair); Turn1(till,1,w,fair); Turn1(cart,2,w,fair); Turn1(janitor,3,w,fair); Turn1(stocker,4,w,fair); Turn1(brood,5,w,fair);
    if (cart.act==EBeastAct::Hold) { // whoever is in its teeth goes where it goes
      const int m=cart.mark;
      game.Interrupt(m);
      at[m]=cart.body;
      game.Crew[m].cell=cart.guard;
    }
    if (!lineup && ticks==At(GuestHour)) { // the fifth of the hour, one of the old four that is not in tonight
      const int gone=Absent();
      if (gone&1) butcher.Arrive(); else if (gone&8) { doll.Arrive(rng); doll.Begin(EMannequinAct::Gone,0); } else if (gone&2) promo.Arrive(rng); else if (gone&4) dangler.Arrive(rng);
      if (gone) { entered|=1<<Beasts; Say(GuestHour,GuestEntry+7); }
    }
    if (loose) { // the real game: the Mannequin is in every night from the end of the opener on, and whatever sends it home, it is back
      if (doll.act==EMannequinAct::Away) { if (!doll.roams) Say(Hour(),GuestLine[3]); doll.Arrive(rng); doll.Begin(EMannequinAct::Gone,0); }
      doll.roams=true;
    }
    if (lineup) for (int k=0;k<4;++k) if (const double hour=Lineup[int(mode)].guest[k],stay=Lineup[int(mode)].shift; hour>0 && stay>0 && ticks>=At(hour+stay) && !(left>>(Beasts+1+k)&1)) {
      using BA=EButcherAct; using PA=EPromoterAct; using DA=EDanglerAct; using MA=EMannequinAct;
      const bool quiet=k==0 ? butcher.act==BA::Work || butcher.act==BA::Back : k==1 ? promo.act==PA::Stand || promo.act==PA::Stroll || promo.act==PA::Sated
                      : k==2 ? dangler.act==DA::Perch || dangler.act==DA::Crawl || dangler.act==DA::Flee : doll.act==MA::Pose || doll.act==MA::Gone;
      if (!quiet) continue; // not in the middle of somebody
      if (k==0) butcher.act=BA::Away; else if (k==1) promo.act=PA::Away; else if (k==2) dangler.act=DA::Away; else doll.act=MA::Away;
      left|=1<<(Beasts+1+k); Say(Hour(),ClockOut);
    }
    if (lineup) for (int k=0;k<4;++k) if (const double hour=Lineup[int(mode)].guest[k]; hour>0 && ticks==At(hour)) {
      entered|=1<<(Beasts+1+k); // bits Beasts+1 to Beasts+4: the old four
      Say(hour,GuestLine[k]);
      if (!(Absent()>>k&1)) continue; // something already brought it in
      if (k==0) butcher.Arrive(); else if (k==1) promo.Arrive(rng); else if (k==2) dangler.Arrive(rng); else { doll.Arrive(rng); doll.Begin(EMannequinAct::Gone,0); }
    }
  }
  // After everything else has happened, so it never lands on somebody who has just been hit.
  void Infect() {
    unsigned fooled=0;
    for (int i=0;i<game.Humans;++i) {
      bool busy=cargo>=0 || HeldBy(i)>=0 || !game.Crew[i].Standing() || !game.Crew[i].online;
      for (int j=0;j<game.Humans;++j) busy|=game.Crew[j].helper==i || game.Crew[j].helper>=0;
      if (!busy) fooled|=1u<<i;
    }
    virus.Tick(ticks,fooled,director.tension,director.On(EEvent::Virus));
  }
  void Doors() {
    using F=Dock::EFront;
    if (gate==EGate::Gather) {
      int here=0,all=0;
      for (int i=0;i<game.Humans;++i) if (game.Crew[i].online) { ++all; here+=AtDoor(i); }
      waited=all>1 && here==all-1 ? waited+1 : 0;
      ready=all>0 && (here==all || waited>=Patience) ? ready+1 : 0; // somebody asleep cannot hold up the other three
      if (ready<Count3) return;
      gate=EGate::Enter;
      floor.Doors=F::Middle;
    }
    if (gate==EGate::Enter) {
      int in=0;
      for (int i=0;i<game.Humans;++i) in+=game.Crew[i].online && !Dock::Outside(game.Crew[i].cell);
      const int out=Missing();
      if (!begun && in>0 && (!out || (waited>=Patience && out==1))) begun=true; // the last one can still come in: it only locks behind everybody
      if (!out && in>0) { gate=EGate::Shut; floor.Doors=F::Shut; Sound(Drop); }
    }
    if (gate==EGate::Shut && game.Round.bExitOpen && game.Evidence && ticks>=At(dawn)) { gate=EGate::Leave; floor.Doors=F::Middle; Stir(Drop,8); }
  }
  bool Ladder(int m) {
    const auto& a=game.Crew[m];
    if (!a.Standing() || locker[m]>=0 || floor.Climb(a.cell)<0) return false;
    for (int i=0;i<game.Humans;++i) if (game.Crew[i].helper==m) return false;
    up[m]=span[m]=game.Passenger(m)>=0 || game.Bags[m].bCarryingHeavy || game.Bags[m].Carried>=8 ? Laden : Up;
    Sound(a.cell,EStealthMove::Walk,false);
    return true;
  }
  void Rise(int m) {
    if (up[m]<=0) return;
    if (!game.Crew[m].Standing()) { up[m]=0; return; }
    if (--up[m]>0) return;
    const int to=floor.Climb(game.Crew[m].cell);
    if (to<0) return; // the hatch
    at[m]=Centre(to);
    Enter(m,to,EStealthMove::Walk);
  }
  // Card, panel or breaker: any one opens the cage. The card has to be carried there, the other two work from afar and he hears them.
  bool Unlock(int m,int p) {
    if (p==Card && game.Card<0) { game.Card=m; ways|=WayCard; Stir(p,3); return true; }
    if (p!=Panel && p!=Breaker) return false;
    const bool shut=p==Panel && floor.bHatchShut;
    const int way=p==Panel ? WayPanel : WayBreaker;
    const bool opens=Inside(true) && !Spent(way);
    if (!opens && !shut) return false;
    if (p==Panel) floor.bHatchShut=false; else { game.Power.setGenerator(false); cutting=false; }
    ways|=way;
    if (opens) { burnt|=way; rewired[way]=ticks; }
    Stir(p,3);
    Sound(p);
    for (int i=0;opens && i<game.Humans;++i) if (game.Caged(i) && game.Crew[i].online) game.Escape(i);
    return true;
  }
  void Stir(int cell,double much) { if (const int s=Dock::SectorOf(cell); s>=0) heat[s]=float(std::min(12.,heat[s]+much)); }
  // Lockers and the gap under the counters closest to where he lost them, a little out of order so he cannot be learnt.
  void Hunt(int from) {
    hunts=huntAt=0;
    if (from<0) return;
    Dock::FFloor open=floor;
    open.bTables=open.bPiles=false; // the counters are where he looks, not what he walks round
    const auto& path=open.Route(from);
    std::pair<int,int> spots[Lockers+(2*HuntReach+1)*(2*HuntReach+1)];
    int n=0;
    const auto take=[&](int c) { if (c!=cage && path.Valid(c) && path.Distance[c]<=HuntWalk && Dock::Manhattan(c,from)<=HuntReach) spots[n++]={path.Distance[c]+int(Next()%3),c}; };
    for (const auto& l:LockerAt) take(l.cell);
    for (int dy=-HuntReach;dy<=HuntReach;++dy) for (int dx=-HuntReach;dx<=HuntReach;++dx) {
      const int c=from+dy*Dock::Width+dx;
      if (c>=0 && c<Dock::Count && Dock::Manhattan(c,from)<=HuntReach && floor.Tile(c)=='H') take(c);
    }
    std::sort(spots,spots+n);
    for (int i=0;i<n && hunts<Hideouts;++i) {
      bool near=false;
      for (int k=0;k<hunts;++k) near|=Dock::Manhattan(hunt[k],spots[i].second)<=2; // one look covers a whole counter
      if (!near) hunt[hunts++]=spots[i].second;
    }
    for (int k=0;k+1<hunts;++k) if (Next()%2) std::swap(hunt[k],hunt[k+1]); // nearest first, mostly
  }
  // His places checked, he keeps walking the aisles around where he lost them rather than standing in one.
  int Prowl() {
    const auto& back=floor.Route(lost);
    for (int k=0;k<8;++k) {
      const int c=lost+(int(Next()%(2*HuntReach+1))-HuntReach)*Dock::Width+int(Next()%(2*HuntReach+1))-HuntReach;
      if (c>=0 && c<Dock::Count && c!=guard && floor.Open(c) && floor.Tile(c)!='H' && back.Valid(c) && Dock::Manhattan(c,lost)<=HuntReach && !ByRoom(c) && LockerNear(Centre(c))<0) return c; // walking past, not checking another one
    }
    return lost!=guard ? lost : Round();
  }
  // Listening for whoever is tucked away where the sound came from.
  void Overhear(int cell) {
    for (int i=0;i<game.Humans;++i)
      if (game.Crew[i].cell==cell && Dock::Manhattan(guard,cell)<=4) { if (locker[i]>=0) found[i]=true; else hidden[i]=false; }
  }
  // A slow look one way, then the other.
  void Peer(int length) { look=length; huntFace=heading; Begin(EFiscalAct::Look,length); }
  // Off he goes, but only to a cell out of sight of where he lost them, a short walk away.
  void Feint() {
    feint=-1,feintEnd=-1;
    for (int i=0;i<4;++i) tucked[i]=i<game.Humans && game.Crew[i].Standing() && (locker[i]>=0 || hidden[i]) && Dock::Manhattan(game.Crew[i].cell,lost)<=HuntReach;
    const auto& back=floor.Route(lost);
    for (int k=0;k<32 && feint<0;++k) {
      const int c=lost+(int(Next()%(2*FeintFar+1))-FeintFar)*Dock::Width+int(Next()%(2*FeintFar+1))-FeintFar;
      if (c>=0 && c<Dock::Count && c!=guard && floor.Open(c) && floor.Tile(c)!='H' && back.Valid(c) && back.Distance[c]>=FeintNear && back.Distance[c]<=FeintFar && !floor.Clear(c,lost) && !ByRoom(c) && LockerNear(Centre(c))<0) feint=c;
    }
    if (feint<0) return;
    clue=feint;
    feintBy=ticks+FeintWalk;
  }
  // Waiting round the corner. A locker door or somebody crawling out from under a counter: he is back at once.
  void Lurk() {
    if (alert.State!=EFiscalState::Patrol || (feintEnd<0 && ticks>=feintBy)) { feint=-1; return; } // something else called him, or he never got there
    for (int i=0;i<game.Humans;++i) if (tucked[i] && locker[i]<0 && !hidden[i] && game.Crew[i].Standing()) {
      feint=-1;
      clue=game.Crew[i].cell;
      alert.State=EFiscalState::Investigate;
      alert.Timer=FFiscalAlert::InvestigateTime;
      errand=ticks+800;
      if (act==EFiscalAct::Look) act=EFiscalAct::Roam; // no more waiting
      return;
    }
    if (feintEnd>=0 && ticks>=feintEnd) { feint=-1; clue=Round(); } // nobody fell for it: he really goes
  }
  // Lost them: he goes for the way out he would take himself, not for the empty corner where they were.
  int Likely(int from) const {
    int best=from,least=14;
    const auto& mine=floor.Route(from);
    const Point a=Centre(from);
    const auto weigh=[&](int c,int to) {
      if (!mine.Valid(c) || mine.Distance[c]>=least) return;
      const Point b=Centre(c);
      if (c!=from && (b.x-a.x)*trail.x+(b.y-a.y)*trail.y<=0) return;
      least=mine.Distance[c]; best=to;
    };
    for (const auto& l:Dock::Planta::Links) { if (floor.Climb(l.from)>=0) { weigh(l.from,l.to); weigh(l.to,l.from); } }
    weigh(Exit,Exit);
    return best;
  }
  bool Move(int m,int dir,EStealthMove stance) {
    auto& a=game.Crew[m];
    const int next=Dock::Neighbor(a.cell,dir);
    const bool loaded=game.Passenger(m)>=0;
    if ((!a.Standing() && !a.Fallen()) || !floor.Pass(a.cell,next) || delay[m]>1e-8 ||
        stance>EStealthMove::Run || (loaded && floor.Tile(next)=='H')) return false;
    if (a.Fallen()) stance=EStealthMove::Crouch;
    if (loaded || (stance==EStealthMove::Run && Winded(m))) stance=EStealthMove::Walk;
    delay[m]=Dock::CellCm/Wade()/(a.Fallen()?CrawlPace:loaded?CarryPace:Pace(stance));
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
    const bool rattles=loaded || game.Bags[m].Carried>=8 || director.Water()>.5; // or splashes
    Hide(m,!loaded && stance==EStealthMove::Crouch && floor.Tile(next)=='H');
    if (stance!=EStealthMove::Crouch) { prints[printAt]={next,ticks}; printAt=(printAt+1)%48; }
    if (stance!=EStealthMove::Crouch && game.Bags[m].Carried>0 && ++crumbStep[m]>=CrumbEvery) { crumbStep[m]=0; crumbs[crumbAt]={next,ticks}; crumbAt=(crumbAt+1)%Trail; }
    if (Wet(next)) listed[m]=0; // washed off
    if (stance==EStealthMove::Run && passenger<0) for (int c:puddles) if (c==next) { slid[m]=16; Sound(next); } // legs everywhere
    const bool heard=Sound(next,stance,rattles,cast[m]==2 ? .9 : 1);
    if (heard || stance==EStealthMove::Run || (rattles && stance!=EStealthMove::Crouch)) loud[m]=ticks+10;
    game.SetInZone(m,next==Exit && !Blocked());
  }
  // Thunder shortens how far it goes. Same walls as FFloor::Hears.
  bool Carries(int cell,EStealthMove how,bool heavy,double soft) const {
    const double h=director.Hearing()*soft;
    if (!floor.Hears(guard,cell,how,heavy)) return false;
    if (h>=1) return true;
    if (Dock::Floor(cell)!=Dock::Floor(guard)) return h>.7; // a stairwell already muffles it
    const double gain=(floor.Clear(guard,cell) ? 1 : Dock::FFloor{}.Clear(guard,cell) ? .35 : .2)*(floor.Tile(cell)=='M' ? 1.5 : 1);
    return Gap(Centre(cell),Centre(guard))<=StealthNoise::BaseHearingRadius*gain*StealthNoise::Loudness(how,heavy)*h;
  }
  // Every sound in the store goes through here. True when the butcher caught it.
  bool Sound(int cell,EStealthMove how=EStealthMove::Run,bool heavy=true,double soft=1) {
    if (const float l=StealthNoise::Loudness(how,heavy); l>=.5f) Stir(cell,l*.15);
    if (Carries(cell,how,heavy,soft) && !(ticks<away && ByRoom(cell))) noise=cell;
    // His ears are sharp but short: a careful crouch passes two metres away.
    if (!butcher.Here() || !floor.Hears(butcher.guard,cell,how,heavy) ||
        Gap(Centre(cell),butcher.body)>soft*director.Hearing()*Butcher::Ears*StealthNoise::Loudness(how,heavy)) return false;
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
      if (habit[c]>=rules().known && c!=guard && c!=cage && Dock::Manhattan(c,guard)<=25 && (best<0 || Dock::Manhattan(c,guard)<Dock::Manhattan(best,guard))) best=c;
    return best;
  }
  bool Exposed(int i) const { return locker[i]>=0 ? found[i] : !hidden[i] || Danger() || (clue==game.Crew[i].cell && habit[clue]>=rules().known); }
  bool Prey(int i,double reach) const {
    const auto& a=game.Crew[i];
    return (a.Standing() || a.Fallen()) && Gap(at[i],body)<reach && floor.Clear(guard,a.cell);
  }
  // The floor as he walks it: around the counters, unless that leaves no way to get there.
  Dock::FFloor Around(int goal) const {
    Dock::FFloor mine=floor;
    mine.bPiles=!Dock::Pile(goal) && !Dock::Pile(guard);
    mine.bTables=floor.Tile(goal)!='H' && floor.Tile(guard)!='H';
    if (!mine.Route(goal).Valid(guard)) mine.bTables=false;
    if (!mine.Route(goal).Valid(guard)) mine.bPiles=false;
    return mine;
  }
  // He takes his catch to the cage himself. Until he gets there, the crew can still make him drop it.
  void Haul() {
    auto& a=game.Crew[cargo];
    if (a.state!=S::Captured) { cargo=-1; Begin(EFiscalAct::Recover,Miss); return; }
    act=EFiscalAct::Drag;
    timer=0;
    const int bars=Dock::Neighbor(cage,Dock::Down);
    a.cell=guard==cage ? bars : guard; // cutting the corner through the open cage is not being in it yet
    if (ticks<firm) { Turn(at[cargo]); return; } // the hand closes before he walks
    Point to=Centre(bars);
    const Dock::FFloor mine=Around(bars);
    if (!Toward(mine,bars,to)) to=Centre(bars);
    Advance(floor,to,Hauling);
    a.cell=guard==cage ? bars : guard;
    Point tail={body.x-std::cos(heading)*95,body.y-std::sin(heading)*95};
    if (!mine.Open(CellAt(tail))) tail=body;
    const double slack=std::min(Gap(at[cargo],tail),1e4),pull=slack>30 ? 30/slack : 1; // the body swings round behind him, it does not jump
    if (Gap(at[cargo],body)>1e5) at[cargo]=body; // up the ladder over his shoulder
    at[cargo]={at[cargo].x+(tail.x-at[cargo].x)*pull,at[cargo].y+(tail.y-at[cargo].y)*pull};
    if (Gap(body,Centre(bars))>12) return;
    dragged[cargo]=true;
    game.Jail(cargo);
    cargo=-1;
    Begin(EFiscalAct::Taunt,Stagger); // one last look at what he caught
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
      if (item.State!=ELootState::World || item.Cell!=guard || item.Cell==item.Id || guard==Exit || guard==Drop || guard==game.Vault) continue;
      item.Cell=item.Id; // back where it belongs
      Begin(EFiscalAct::Tidy,Order);
      return;
    }
    if (cutting && alert.State==EFiscalState::Patrol) clue=Switch; // he has decided the lights are a waste
    if (clue<0 || !floor.Open(clue)) clue=Round();
    if (clue==cage) clue=Dock::Neighbor(cage,Dock::Down); // he looks in from the bars
    const Dock::FFloor mine=Around(clue);
    if (ticks-walked>1 || climb>0) idle=ticks; // a look, a blow or a ladder is not being stuck
    walked=ticks;
    if (ticks-idle>Stuck) { // a second against something: step to the side that gets him closer, twice, then another way round
      idle=ticks;
      detour=++jams>2 ? -1 : Aside(mine,mine.Route(clue),guard);
      if (detour<0) { jams=0; clue=Round(); return; }
    }
    const Point goal=sees ? quarry : Centre(clue);
    Point to=goal;
    if (detour>=0 && (guard==detour || !mine.Open(detour))) detour=-1;
    if (detour>=0) to=Centre(detour);
    else if (!Toward(mine,clue,to)) { clue=-1; return; }
    if (Gap(body,spot)>30) { spot=body; idle=ticks; }
    if (Gap(body,goal)<8) {
      idle=ticks;
      jams=0;
      if (guard==Dock::Neighbor(cage,Dock::Down) && clue==guard && Inside()) { Begin(EFiscalAct::Taunt,80); return; }
      if (cutting && guard==Switch) {
        cutting=false;
        game.Power.setGenerator(false);
        Announce(ECall::Cut);
      }
      if (snack>=0 && guard==snack && !Danger()) {
        snack=-1;
        munchEnds=ticks+Munch;
        Begin(EFiscalAct::Look,Munch); // eating, not looking about
        return;
      }
      if (feint>=0 && guard==feint && alert.State==EFiscalState::Patrol) {
        if (feintEnd<0) feintEnd=ticks+FeintWait+int(Next()%41);
        Begin(EFiscalAct::Look,std::max(1,feintEnd-ticks)); // still, listening
        return;
      }
      if (hunts>0 && alert.State==EFiscalState::Search) {
        Peer(Glance-10+int(Next()%21)); // 1.5 to 2.5 s, never the same rhythm twice
        clue=huntAt<hunts ? hunt[huntAt++] : Prowl();
        return;
      }
      if (alert.State==EFiscalState::Patrol && feint<0) {
        Sweep();
        if (const int c=Crumb(); c>=0) { clue=c; return; } // on along the trail
      }
      Begin(EFiscalAct::Look,Glance);
      errand=0; // seen to it
      if (guard==clue) habit[clue]=0;
      const int suspect=Suspect();
      if (suspect>=0) clue=suspect;
      else if (alert.State==EFiscalState::Patrol) clue=Round();
      return;
    }
    Advance(floor,to,Wade()*(Annoyed() ? .7 : 1)*rules().pace*std::min(415.,(Danger() ? 1 : 1+.12*Anger())*(Danger() ? (Late() ? 415 : 400) : alert.State==EFiscalState::Patrol ? (ByRoom(guard) && ticks<away ? 320 : drawn>=0 && Dock::Manhattan(guard,game.Crew[drawn].cell)>14 ? 380 : Late() ? 345 : 300) : 380))); // he does not linger on the way out
  }
  // From where he gets m: out of a locker, through the shelf on his side, from behind a raccoon walking off since the wind-up began, or face to face.
  ECatch From(int m) const {
    const int c=game.Crew[m].cell;
    int side=-1;
    for (int d=0;d<4;++d) if (const int n=Dock::Neighbor(c,d); n>=0 && (side<0 || Gap(Centre(n),body)<Gap(Centre(side),body))) side=n;
    return FiscalCatch(locker[m]>=0,side>=0 && floor.Tile(side)=='L',Gap(at[m],body)>Gap(quarry,body)+10);
  }
  // The wind-up is readable, so stepping away makes him miss.
  void Land() {
    if (!Prey(victim,180)) { Begin(EFiscalAct::Recover,Miss); return; }
    Catch(From(victim),victim);
    Leave(victim); // dragged out by the leg
    const auto& a=game.Crew[victim];
    if (a.Fallen() || a.state==S::Recovered) {
      game.OnCaught(victim,cage);
      if (a.state==S::Captured) { cargo=victim; wriggle=0; firm=ticks+14; Haul(); return; }
    } else Hurt(victim);
    immunity[victim]=Stagger;
    Begin(EFiscalAct::Recover,Stagger);
  }
  bool Inside(bool online=false) const { for (int i=0;i<game.Humans;++i) if (game.Caged(i) && (!online || game.Crew[i].online)) return true; return false; }
  bool ByRoom(int cell) const { return Dock::FFloor::Den(cell) || Dock::Manhattan(cell,cage)<=8; }
  // Where he goes when nothing calls him. With somebody locked up his room has visits of its own.
  // Sector by sector, all three floors. Noise and missing food draw him, and so do short walks.
  int Round() {
    static constexpr int Outside=Dock::Named("Estacionamento");
    const Dock::FRoute& far=floor.Route(guard);
    // Food on the floor offends him: if he can see some from here, that comes first.
    for (int i=0;i<game.Loot.Count;++i) if (const auto& item=game.Loot.Items[i]; item.State==ELootState::World && item.Cell!=item.Id && item.Cell!=Exit && item.Cell!=Drop && item.Cell!=game.Vault && item.Cell!=guard && far.Valid(item.Cell) && !ByRoom(item.Cell) && floor.Tile(item.Cell)!='H' && floor.Clear(guard,item.Cell)) return item.Cell;
    if (const int c=Crumb(true); c>=0) return c; // then a crumb he can see: the start of a trail
    double sum=0,want[Dock::Sectors];
    int spots[Dock::Sectors];
    for (int s=0;s<Dock::Sectors;++s) {
      const auto& r=Dock::Planta::Sectors[s];
      want[s]=0;
      int c=-1;
      for (int k=0;k<6 && c<0;++k) { c=Dock::At(r.floor,r.x1+int(Next()%unsigned(r.x2-r.x1)),r.y1+int(Next()%unsigned(r.y2-r.y1))); if (!far.Valid(c) || floor.Tile(c)=='H' || c==guard) c=-1; }
      spots[s]=c;
      if (c<0 || (ByRoom(c) && (ticks<away || Inside()))) continue;
      sum+=want[s]=(.3+heat[s])/(1+far.Distance[c]/60.)*(s==Outside ? .3 : 1);
    }
    double pick=(Next()%10000)/10000.*sum;
    for (int s=0;s<Dock::Sectors;++s) if (want[s]>0 && (pick-=want[s])<0) { heat[s]*=.6f; return spots[s]; }
    return Dock::Neighbor(cage,Dock::Down);
  }
  // He sweeps up the crumbs where he stands and remembers how far along the trail he got.
  void Sweep() {
    for (auto& p:crumbs) if (p.cell>=0 && p.cell==guard) { crumbRead=std::max(crumbRead,p.tick); p.cell=-1; }
  }
  // The oldest fresh crumb newer than the last he swept: a few steps from him on foot, or, from afar, one he can see.
  int Crumb(bool far=false) {
    const Dock::FRoute& r=floor.Route(guard);
    int best=-1;
    for (int k=0;k<Trail;++k) {
      const Print& p=crumbs[k];
      if (p.cell<0 || p.tick<=crumbRead || ticks-p.tick>CrumbLife || p.cell==guard || !r.Valid(p.cell) || ByRoom(p.cell) || floor.Tile(p.cell)=='H') continue;
      if (far ? Dock::Manhattan(p.cell,guard)>CrumbSight || !floor.Clear(guard,p.cell) : r.Distance[p.cell]>CrumbNose) continue;
      if (best<0 || p.tick<crumbs[best].tick) best=k;
    }
    return best<0 ? -1 : crumbs[best].cell;
  }
  // Off to the other end of the store, and for a while nothing near the room interests him. That is the window for a rescue.
  void Depart(int length) {
    away=ticks+length;
    visit=away+int(Next()%500);
    if (!Danger()) { alert.State=EFiscalState::Patrol; clue=Round(); noise=-1; }
  }
  // Out through the door in one piece: him, and whoever is in there with him.
  void Freed(int m) {
    for (int i=0;i<game.Humans;++i) if (i==m || (game.Crew[i].Standing() && Dock::FFloor::Den(game.Crew[i].cell))) { safe[i]=true; immunity[i]=std::max(immunity[i],200); }
    Depart(500);
    if (butcher.Here()) butcher.Hear(cage); // the lock clangs, and he is not the only one with ears
  }
  // From inside the cage. With friends outside, rattling the bars calls him to his own room and away from them.
  bool Bars(int m) {
    if (ticks<rattle[m] || Dock::FFloor::Den(guard)) return false;
    noise=cage; away=0; // a call he does not refuse
    rattle[m]=ticks+60;
    return true;
  }
  // One push of the button. Everything he does in there can be heard, some of it from very far.
  bool Trick(int m,int packed) {
    if (!CanPick(m) || Dock::FFloor::Den(guard)) return false;
    const auto what=ECageTrick(packed>=0 ? packed%4 : 0);
    const auto cue=tricks.Push(m,packed,rules().pick,cast[m]==2 ? 1/Hairpin : 1,cast[m]==1); // Sneaky's hairpin, Chonky's belly
    if (cue==ECageCue::None) return false;
    if (cue==ECageCue::Clink || cue==ECageCue::Bad) Sound(cage,EStealthMove::Walk,false);
    if (cue==ECageCue::Jingle || cue==ECageCue::Lost) Sound(cage);
    if (cue==ECageCue::Heard) { noise=cage; away=0; }
    if (cue!=ECageCue::Out && cue!=ECageCue::Crash) return true;
    if (cue==ECageCue::Crash) { crashed=true; Stir(cage,8); }
    game.Drop(m); // what he took stays locked up in there
    game.Escape(m);
    if (what!=ECageTrick::Squeeze) for (int i=0;i<game.Humans;++i) if (game.Caged(i) && game.Crew[i].online && !tricks.Chained(i)) game.Escape(i); // the door is open for whoever is not on the chain
    return true;
  }
  void Pick(int m) {
    const bool may=CanPick(m);
    game.Crew[m].pick=may;
    if (!game.Caged(m)) {
      if (jailed[m]) { shaky[m]=900; jailed[m]=dragged[m]=false; tricks.Free(m); Freed(m); }
      if (safe[m] && (!Dock::FFloor::Den(game.Crew[m].cell) || immunity[m]<=0)) { safe[m]=false; immunity[m]=std::min(immunity[m],30); }
      return;
    }
    if (!jailed[m]) { jailed[m]=true; since[m]=ticks; Leave(m); bool friends=false; for (int i=0;i<game.Humans;++i) friends|=i!=m && game.Crew[i].online; tricks.Jail(m,friends); ways=0; if (game.Card==m) game.Card=-1; if (game.Card>=0) ways=WayCard; // he shuts it again, and the card goes back to its hook
       if (game.Crew[m].online) for (int i=0;i<rules().fine && !game.Round.bExitOpen;++i) fined+=game.Reclaim(); } // a dropped connection is not fined, nor anybody once the quota is in: the way out stays open
    at[m]=Centre(cage);
    if (!Dock::FFloor::Den(guard)) caught[m]=false;
    else if (!caught[m] && tricks.Progress(m)>0) { caught[m]=true; tricks.Caught(m); } // once each time he comes in
  }
  bool Blocked() const { return director.On(EEvent::ExitBlocked); }
  int Absent() const { return (butcher.Here() ? 0 : 1)+(promo.Here() ? 0 : 2)+(dangler.Here() ? 0 : 4)+(doll.act==EMannequinAct::Away ? 8 : 0); }
  // Too quiet for too long: something tells him where to walk next. He goes there on foot, like on any round, and still has to notice them.
  // Half the time it is the first seat, where there is always a person.
  int Quiet() const { return int(rules().nose/Step/(1+.1*(std::min(shift,6)-1)+.5*Anger())); }
  void Draw() {
    met|=Dock::Manhattan(guard,game.Crew[0].cell)<=9 && ticks>Calm;
    if (ticks<=Calm || Danger() || cutting || cargo>=0) return;
    if (drawn<0) {
      if (++lonely<Quiet() && (met || lonely<Quiet()/8)) return;
      lonely=0;
      drawn=!met || Next()%2 ? 0 : int(Next()%unsigned(game.Humans));
    }
    const auto& a=game.Crew[drawn];
    if (!a.Standing() || locker[drawn]>=0 || Dock::FFloor::Den(a.cell) || Dock::Manhattan(guard,a.cell)<=6) { drawn=-1; return; }
    if (alert.State!=EFiscalState::Patrol || act!=EFiscalAct::Roam || ticks<errand || ticks%60) return;
    for (int k=0;k<8;++k) { // near them, never on them
      const int c=Dock::At(Dock::Floor(a.cell),a.cell%Dock::Width+int(Next()%9)-4,Dock::Row(a.cell)+int(Next()%9)-4);
      if (floor.Open(c) && floor.Tile(c)!='H' && !ByRoom(c)) { clue=c; return; }
    }
  }
  bool Doorway() const {
    for (int i=0;i<game.Humans;++i) if (game.Crew[i].cell==Door) return true;
    return guard==Door || (butcher.Here() && butcher.guard==Door) || (promo.Here() && promo.guard==Door) || (doll.Here() && doll.guard==Door);
  }
  // Tells the director how the night is going, then does its share of whatever it decided.
  void Direct() {
    if (!events) return;
    Pulse p;
    p.alert=Danger() ? 2 : alert.State!=EFiscalState::Patrol;
    p.free=0;
    double most=-1;
    for (int i=0;i<game.Humans;++i) {
      const auto& a=game.Crew[i];
      const bool hit=a.state==S::Wounded || a.Fallen() || a.state==S::Captured;
      if (hit && a.state!=before[i]) blow=ticks;
      before[i]=a.state;
      p.hurt+=a.Fallen() || a.state==S::Captured || a.state==S::Carried;
      if (effort[i]>1e-8) ran=ticks;
      if (!a.Standing()) continue;
      ++p.free;
      p.dock|=a.cell==Exit || a.cell==Drop;
      double near=1e9;
      for (int j=0;j<game.Humans;++j) if (j!=i && game.Crew[j].Standing()) { const double d=Gap(at[i],at[j]); near=std::min(near,d); p.split=std::max(p.split,d); }
      if (near<1e9 && near>most) { most=near; p.apart=i; }
    }
    p.food=double(game.TotalDelivered())/game.Round.LootTarget;
    p.calm=blow<0 ? 99 : (ticks-blow)*Step;
    for (int i=0;i<game.Loot.Count;++i) if (const auto& item=game.Loot.Items[i]; item.State==ELootState::World && Shelved(item)) {
      if (item.Id==Frost::Shelf) p.meat=true;
      else if (!item.bHeavy) p.shelf=item.Cell; // the stock was shuffled at the start
    }
    p.absent=Absent();
    p.power=game.Power.powered(C::Lights);
    p.fading=Fading();
    p.evidence=game.Evidence;
    p.dom=shift>3; // they have met him
    director.Tick(p);

    using E=EEvent;
    const auto item=[&](int id) { return game.Loot.Find(id); };
    if (director.Began(E::Intruder)) {
      visitor=director.target;
      if (visitor==0) butcher.Arrive();
      if (visitor==1) promo.Arrive(Next());
      if (visitor==2) dangler.Arrive(Next());
      if (visitor==3) { doll.Arrive(Next()); doll.Begin(EMannequinAct::Gone,0); }
    }
    if (director.Ended(E::Intruder)) {
      if (visitor==0) butcher={};
      if (visitor==1) promo={};
      if (visitor==2) dangler={};
      if (visitor==3) doll={};
    }
    // The sale is on what stands on that shelf. Whoever took it in time keeps the double.
    if (director.Began(E::Promo)) if (const int i=item(director.target); i>=0) game.Loot.Items[i].Value*=2;
    if (director.Ended(E::Promo)) if (const int i=item(director.target); i>=0 && game.Loot.Items[i].State==ELootState::World) game.Loot.Items[i].Value/=2;
    if (director.Lured() && ticks>Calm) noise=director.target;
    if (director.Began(E::Doors)) { owed=true; was=floor.ClosedDoor; }
    if (director.Toggle() && !Doorway()) floor.ClosedDoor=DoorClosed() ? -1 : Door;
    if (owed && !director.On(E::Doors) && !Doorway()) { floor.ClosedDoor=was; owed=false; }
    if (director.Began(E::Stranger)) asked=ticks;
    if (director.On(E::Stranger)) {
      const int meat=item(Frost::Shelf);
      if (director.favour==EFavour::ColdMeat && game.Loot.Items[meat].State==ELootState::Delivered) director.Finish();
      if (director.favour==EFavour::NoRunning && handed>asked && ran<handed-200) director.Finish(); // ten quiet seconds up to the dock
    }
    if (director.Ended(E::Stranger) && director.kept) {
      int inside=-1;
      for (int i=0;i<game.Humans;++i) if (game.Caged(i) && game.Crew[i].online) inside=i; // whoever is away stays safe in there
      if (director.frees && inside>=0) { game.Escape(inside); immunity[inside]=50; }
      else game.Gift(Director::Reward);
    }
    if (director.Began(E::Contract)) { game.Requota(director.quota); favour+=director.debt; }
  }
  void Hurt(int m) {
    if (mode==EMode::BlackFriday && game.Crew[m].state==S::Healthy) game.Damage(m); // half a raccoon: one blow from the Fiscal and he is down
    game.Damage(m);
  }
  void Simulate() {
    Doors();
    if (!begun) { // the car park: they walk, and that is all
      for (int i=0;i<game.Humans;++i) { auto& a=game.Crew[i]; a.stamina.tick(Step,effort[i]>1e-8,delay[i]>1e-8); delay[i]-=Step; effort[i]-=Step; }
      game.Step(Step,false,0);
      return;
    }
    if (++ticks>=int(Length()/Step)) { game.ExpireMission(); return; }
    if (ticks==At(24) && game.Power.powered(C::Lights)) { game.Power.setGenerator(false); Announce(ECall::Midnight); }
    Direct();
    lock=std::max(0.,lock-Step);
    if (ticks==At(26)) Announce(ECall::Overtime);
    if (!game.Power.powered(C::Lights)) cutting=false;
    else if (ticks==fuseAt && mode!=EMode::BlackFriday) cutting=true; // he comes to put it out himself
    else if (ticks==fuseAt) { game.Power.setGenerator(false); Announce(ECall::Cut); } // no hand needed
    if (ticks==At(29)) { Announce(ECall::Truck); noise=floor.Doors==Dock::EFront::Shut ? Drop : Exit; } // he goes to meet the truck, right where you leave
    if (gap>=0 && ticks>=gapAt) { noise=gap; gap=-1; }
    if (spill>=0 && ticks>=spillAt) { Announce(ECall::Spill,spill); noise=spill; spill=-1; }
    if (lock<1e-8) lock=0;
    if (ticks%20==0) for (float& h:heat) h*=.985f;
    Draw();
    tricks.Tick();
    int seen=-1;
    bool close=false;
    for (int i=0;i<game.Humans;++i) {
      auto& a=game.Crew[i];
      Rise(i);
      if (shaky[i]) --shaky[i];
      a.stamina.tick(shaky[i] && effort[i]<=1e-8 ? Step/2 : Step,effort[i]>1e-8,delay[i]>1e-8);
      delay[i]-=Step;
      effort[i]-=Step;
      if (immunity[i]>0) --immunity[i];
      const int battery=rules().battery;
      if (Narrow(i) && battery) spent[i]=--charge[i]<=0;
      else if (charge[i]<battery && ticks%3==0 && ++charge[i]>=battery/4) spent[i]=false;
      if (!a.Standing() && !a.Fallen()) continue;
      game.SetInZone(i,a.cell==Exit && !Blocked());
      const bool loaded=game.Passenger(i)>=0;
      const bool dark=!game.Power.powered(C::Lights) && Dock::Manhattan(guard,a.cell)>(Narrow(i)?12:lamp[i] && !Dead()?rules().glow:loaded?5:3); // lit, he sees to the end of the aisle; in the dark a torch gives you away
      const bool camera=game.Power.powered(C::Cameras) && !Frost::Cold(a.cell) && floor.Sees(Camera,Dock::Down,a.cell,hidden[i]);
      if (locker[i]<0 && !safe[i] && (camera || (!dark && !Frost::Veiled(guard,a.cell) && floor.Sees(guard,facing,a.cell,hidden[i] && !loaded)))) {
        if (seen<0 || Gap(at[i],body)<Gap(quarry,body)) { if (seen<0) { const Point last=quarry; if (Gap(at[i],last)<200 && Gap(at[i],last)>1) trail={at[i].x-last.x,at[i].y-last.y}; } seen=a.cell; quarry=at[i]; }
        close|=Gap(at[i],body)<350;
      }
    }
    if (snack>=0 && ticks>=snackEnds) snack=-1; // trodden in
    if (ticks<=Calm) seen=noise=-1;
    // Under a second of the best light blinds him for a second and a half, and he lets go of whoever he was dragging. Then he covers his eyes for a while.
    if (ticks>Calm && Resist()<=0) exposure=glow>0 ? exposure+glow*Step/.9 : std::max(0.,exposure-Step/1.5);
    if (exposure>=1) {
      exposure=0;
      wary=ticks+Squint+std::min(Wary,int(rules().resist/Step)+40*stings++);
      if (cargo>=0) Lose();
      Begin(EFiscalAct::Dazzled,Squint);
      noise=game.Crew[shiner].cell; // and now he knows where it came from
    }
    if (act==EFiscalAct::Dazzled) seen=-1;
    // A glimpse makes him curious. Only a held look starts the chase.
    gaze=seen<0 ? std::max(0,gaze-1) : std::min(Glimpse,gaze+(close?4:1));
    if (seen>=0 && !Danger() && gaze<Glimpse) { noise=seen; seen=-1; }
    if (seen>=0) clue=lost=seen;
    else if (noise>=0 && !Danger()) { clue=noise; errand=ticks+800; }
    if (noise>=0 && hunts>0 && alert.State==EFiscalState::Search) Overhear(noise); // a sound from his hiding place gives him away
    if (seen>=0 || noise>=0) lonely=0;
    const bool calm=!Danger(),hunting=Danger() && seen<0 && guard==clue;
    if (hunting) clue=Likely(clue);
    const EFiscalState prior=alert.State;
    alert.Tick(float(Step),noise>=0,seen>=0);
    noise=-1;
    const bool done=prior==EFiscalState::Search && alert.State==EFiscalState::Patrol && hunts>0;
    if (alert.State!=EFiscalState::Search) hunts=0,gloomy=false;
    else if (prior==EFiscalState::Chase) {
      alert.Timer=float(HuntTime*Step);
      Hunt(lost>=0 ? lost : guard);
      if (gloomAt<0) gloomAt=lost>=0 ? lost : guard,gloomed=0; // a hunt right after another keeps the aisle already going dark
      gloomy=true;
      if (hunts>0) clue=hunt[huntAt++];
      if (act==EFiscalAct::Roam) Peer(Glance+int(Next()%11)); // first he stops where he lost them
    }
    if (done) Feint();
    if (feint>=0) Lurk();
    if (gloomy || feint>=0) gloomed=std::min(GloomFall,gloomed+1); // the lights coming back would give the trick away
    else if (gloomAt>=0 && --gloomed<=0) gloomAt=-1,gloomed=0; // back as slowly as it went
    if (cargo>=0) Haul();
    else if (calm && Danger() && act!=EFiscalAct::Dazzled) Begin(EFiscalAct::Notice,Warning);
    if (timer>0 && --timer==0) {
      if (act==EFiscalAct::Strike) Land();
      else if (act==EFiscalAct::Taunt) {
        bool hands=false;
        for (int i=0;i<4;++i) if (caught[i]) { hands=true; rattle[i]=ticks+80; }
        if (hands) Begin(EFiscalAct::Slam,20); else { act=EFiscalAct::Roam; Depart(500); }
      } else { if (act==EFiscalAct::Slam) Depart(500); act=EFiscalAct::Roam; }
    }
    if (act==EFiscalAct::Notice || act==EFiscalAct::Strike) Turn(quarry);
    // Winding up he keeps up with a walk, and only just: strolling away is not a dodge, running or a corner is. Whoever stands still keeps his arm's length.
    if (act==EFiscalAct::Strike && Prey(victim,1e4) && Gap(at[victim],body)>Arm && Wide(Around(game.Crew[victim].cell),body,at[victim])) Advance(floor,at[victim],Wade()*Lunge);
    if (act==EFiscalAct::Taunt || act==EFiscalAct::Slam) Turn(Centre(cage)); // his back to the room
    if (Inside() && ticks>=visit && ticks>=away && alert.State==EFiscalState::Patrol && act==EFiscalAct::Roam) { clue=Dock::Neighbor(cage,Dock::Down); visit=ticks+1200; }
    if (act==EFiscalAct::Look && hunts>0) Face(heading+std::clamp(std::remainder(huntFace+(timer*2>look ? .55 : -.55)-heading,6.283185307179586),-.08,.08)); // 30 degrees each way, about 90 degrees a second
    else if (act==EFiscalAct::Look && timer%10==0 && feint<0) Face(heading+1.3);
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
        Catch(ECatch::Butcher,near);
      }
    }
    for (int i=0;i<game.Humans;++i) {
      const auto& a=game.Crew[i];
      if (!a.Standing() && !a.Fallen()) continue;
      bool pal=false;
      for (int j=0;j<game.Humans;++j) pal|=j!=i && (game.Crew[j].Standing() || game.Crew[j].Fallen()) && Gap(at[i],at[j])<Frost::Close;
      const auto bite=frost[i].Tick(a.cell,pal,tricks.Bare(i));
      if (bite==Frost::Chatter) Sound(a.cell,EStealthMove::Walk,false);
      if (bite==Frost::Loud) Sound(a.cell,EStealthMove::Run,false);
      if (bite==Frost::Wound && a.Standing()) game.Damage(i);
    }
    if (creatures) Creatures();
    if (ticks>Calm) {
      bool prey[4]={};
      for (int i=0;i<game.Humans;++i) prey[i]=game.Crew[i].Standing() && locker[i]<0 && !hidden[i] && immunity[i]<=0;
      bool noisy[4]={};
      for (int i=0;i<game.Humans;++i) noisy[i]=loud[i]>ticks;
      int refused=-1;
      if (promo.Tick(floor,at,prey,noisy,game.Humans,refused)) { // the whole store hears this one
        noise=game.Crew[refused].cell;
        Catch(ECatch::Promoter,refused); // she never touches anyone: the scream in your face is hers
        if (butcher.Here()) butcher.Hear(noise);
      }
      if (const int full=promo.Burp(); full>=0) { gas=full; gasEnds=ticks+20; Sound(game.Crew[full].cell); }
      int grabbed=-1;
      if (doll.Tick(floor,watched,at,prey,game.Humans,grabbed) && grabbed>=0) {
        game.Damage(grabbed);
        immunity[grabbed]=Stagger;
        Catch(ECatch::Mannequin,grabbed);
      }
      for (int i=0;i<game.Humans;++i) prey[i]=prey[i] && immunity[i]<=0 && !Frost::Cold(game.Crew[i].cell) && !Dock::FFloor::Den(game.Crew[i].cell); // rooms with a ceiling of their own
      int above=-1;
      if (dangler.Tick(at,prey,shone,game.Humans,above) && above>=0) { // he shakes the food out of whoever he lifts, and food is loud
        game.Drop(above);
        game.Damage(above);
        immunity[above]=Stagger;
        Catch(ECatch::Dangler,above);
        Sound(game.Crew[above].cell);
      }
    }
    for (int i=0;i<game.Humans;++i) {
      const auto& t=game.Crew[i];
      if (t.helper>=0 && t.state==S::Captured && !Danger() &&
          t.progress+Step+1e-9>=game.Need(i)) { // the lock clangs
        Sound(t.cell);
      } else if (t.helper>=0 && game.Caged(i) && t.helper!=game.Card && ticks%40==0) Sound(t.cell); // forced, it screams the whole time
    }
    bool over=true,dropped=false; // dropped: only somebody without a connection could still get out
    for (int i=0;i<game.Humans;++i) {
      Pick(i);
      const auto& a=game.Crew[i];
      over&=a.state==S::Dead || (game.Caged(i) && !(a.online && tricks.Hope(i)));
      dropped|=game.Caged(i) && !a.online && tricks.Hope(i);
    }
    if (crashed) { crashed=false; away=0; noise=cage; } // after Freed has sent him off
    hopeless=over ? hopeless+1 : 0;
    if (over && (!dropped || hopeless>=Alone)) { game.ExpireMission(EEscape::Defeat); return; } // all of them inside, nobody left to come, and no trick left to try
    unsigned pressed=0;
    for (int i=0;i<game.Humans;++i) pressed|=unsigned(Pressed(game.Crew[i].cell))<<i;
    game.Step(Step,Danger(),pressed);
    if (creatures) Infect(); // the virus also plays in the opener, before any monster: it never fires before its own First
  }
};
}
