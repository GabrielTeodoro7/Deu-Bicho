#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Terror psicológico (pedido de 01/01/2027): a visita à jaula, os eventos raríssimos e o diretor de paranoia.
// Pure: ticks of 50 ms, dice from the seed, no Unreal types. FVisit and FParanoia run one per player on his own machine,
// like FScares: a lie is local and the server never hears it. Only a real visit asks the server for the Fiscal (WantsFiscal).
// Every sound has a twin: real, lie or building. The lie is never louder than the truth.
#include <algorithm>
#include <cstdint>

namespace deubicho {
static_assert(sizeof("ç")==3, "Dread.h needs UTF-8 literals: compile with /utf-8");
namespace dread {
inline int Roll(std::uint32_t& s,int n) { s^=s<<13; s^=s>>17; s^=s<<5; return int(s%std::uint32_t(n)); }
inline constexpr int Second=20; // ticks
}

// ---------------------------------------------------------------- A visita
// Intensity, from the menu: 0 Leve, 1 Normal, 2 Pesadelo.
enum class EVisit : uint8_t { None, Bars, Key, Sack, Tally, Empty, Kinds };
enum class EVisitCue : uint8_t {
  None, Hush, ChainFar, Silence, Steps, BarsScrape, Sniff, LampOff, LampOn, Face, Swing,
  KeyTurn, DoorAjar, DoorShut, Laugh, SackDrop, SackBreath, SackCall, Tally, Wrapped, Abort, Done
};
inline constexpr bool IsLamp(EVisitCue c) { return c==EVisitCue::LampOff || c==EVisitCue::LampOn || c==EVisitCue::Face; }
struct FBeat { int at; EVisitCue cue; };
// Base ticks, scaled by 0.7 to 1.3 on each visit. Lamp changes are 30 apart, so even at 0.7 they stay a second apart (27/12 rule).
inline constexpr FBeat BarsScript[]={{0,EVisitCue::Hush},{40,EVisitCue::ChainFar},{120,EVisitCue::Silence},{180,EVisitCue::Steps},{240,EVisitCue::BarsScrape},
  {300,EVisitCue::Sniff},{320,EVisitCue::LampOff},{350,EVisitCue::LampOn},{380,EVisitCue::LampOff},{410,EVisitCue::Face},{440,EVisitCue::LampOff},
  {470,EVisitCue::LampOn},{500,EVisitCue::Swing},{540,EVisitCue::Done}};
inline constexpr FBeat KeyScript[]={{0,EVisitCue::Hush},{40,EVisitCue::ChainFar},{120,EVisitCue::Steps},{200,EVisitCue::KeyTurn},{240,EVisitCue::DoorAjar},
  {300,EVisitCue::DoorShut},{340,EVisitCue::Laugh},{380,EVisitCue::Done}};
inline constexpr FBeat SackScript[]={{0,EVisitCue::Hush},{40,EVisitCue::ChainFar},{120,EVisitCue::Steps},{200,EVisitCue::SackDrop},{260,EVisitCue::SackBreath},
  {320,EVisitCue::SackCall},{380,EVisitCue::Steps},{440,EVisitCue::Done}};
inline constexpr FBeat TallyScript[]={{0,EVisitCue::Hush},{60,EVisitCue::Tally},{260,EVisitCue::Done}};
inline constexpr FBeat EmptyScript[]={{0,EVisitCue::Hush},{40,EVisitCue::ChainFar},{120,EVisitCue::Silence},{180,EVisitCue::Steps},{240,EVisitCue::BarsScrape},
  {320,EVisitCue::LampOff},{350,EVisitCue::LampOn},{380,EVisitCue::Wrapped},{420,EVisitCue::Done}};
struct FScript { const FBeat* beats; int count; bool real, lie; }; // real: the Fiscal may come in person; lie: it may be sound only
inline constexpr FScript Scripts[]={{nullptr,0,false,false},{BarsScript,14,true,true},{KeyScript,8,true,false},{SackScript,8,true,false},
  {TallyScript,3,false,true},{EmptyScript,9,false,true}};
static_assert(sizeof(Scripts)/sizeof(Scripts[0])==int(EVisit::Kinds));

struct FVisitNow {
  bool caged=false;
  double friendNear=99;  // metres from the cage to the nearest free friend
  bool fiscalFree=false; // the Fiscal is chasing nobody: he can come in person
  bool held=false;       // Breath::holding this tick
  bool gasp=false;       // Breath::Step returned 90 this tick
  bool friendFar=false;  // some friend is over 15 m away: the sack may call in his voice
  int behind=1;     // raccoons behind bars now, for the tally
};
struct FVisitOut { EVisitCue cue=EVisitCue::None; EVisit kind=EVisit::None; bool real=false; int number=0; bool faceFar=false; };

struct FVisit {
  static constexpr int Earliest=8*dread::Second, Window=20*dread::Second, Retry=2*dread::Second, PerNight=2, Back=10*dread::Second, Shorter=4*dread::Second;
  static constexpr double Friend=6; // metres: a friend this close and nothing comes, or it stops
  std::uint32_t seed=1; int intensity=1;
  void StartNight(std::uint32_t s,int intense) { const EVisit keep=last; *this=FVisit{}; seed=s ? s : 1; intensity=std::clamp(intense,0,2); last=keep; }
  bool Busy() const { return kind!=EVisit::None; }
  bool WantsFiscal() const { return Busy() && real; } // the server takes him off his round while this is true
  int Tonight() const { return tonight; }

  FVisitOut Step(const FVisitNow& n) {
    if (!n.caged) { kind=EVisit::None; inCage=-1; spent=false; back=-1; return {}; }
    if (inCage<0) { inCage=0; at=Earliest+dread::Roll(seed,Window); }
    ++inCage;
    if (Busy()) return Play(n);
    if (back>=0 && inCage>=back && n.fiscalFree && n.friendNear>=Friend) { back=-1; Begin(EVisit::Bars,true,false); return Play(n); } // the gasp brought him back
    if (spent || tonight>=PerNight || inCage<at) return {};
    if (n.friendNear<Friend) { at=inCage+Retry; return {}; }
    const bool wantReal=dread::Roll(seed,6)<(intensity==2 ? 4 : 3); // 2 in 3 on Pesadelo, half otherwise
    const bool goesReal=wantReal && n.fiscalFree;
    int pick[int(EVisit::Kinds)],k=0;
    for (int v=1;v<int(EVisit::Kinds);++v) if (v!=int(last) && (goesReal ? Scripts[v].real : Scripts[v].lie)) pick[k++]=v;
    Begin(EVisit(pick[dread::Roll(seed,k)]),goesReal,true);
    return Play(n);
  }
private:
  void Begin(EVisit v,bool isReal,bool counts) {
    kind=v; real=isReal; beat=0; clock=0; shift=0; scale=70+dread::Roll(seed,61); lit=false;
    if (counts) { last=v; ++tonight; spent=true; }
  }
  int When(int i) const { return Scripts[int(kind)].beats[i].at*scale/100-shift; }
  FVisitOut Play(const FVisitNow& n) {
    FVisitOut o; o.kind=kind; o.real=real; o.faceFar=intensity==0;
    if (n.friendNear<Friend) { kind=EVisit::None; o.cue=EVisitCue::Abort; return o; } // help has come: it is over
    const FScript& s=Scripts[int(kind)];
    if (real && n.gasp && back<0 && kind==EVisit::Bars) back=inCage+Back;
    // Holding the breath before the lamp starts: he leaves 4 s sooner. Only then, so lamp changes keep their second apart.
    if (real && n.held && !lit && beat<s.count && shift==0) shift=std::min(Shorter,std::max(0,When(beat)-clock-1));
    if (beat<s.count && clock>=When(beat)) {
      o.cue=s.beats[beat].cue;
      if (IsLamp(o.cue)) lit=true;
      if (o.cue==EVisitCue::SackCall && !n.friendFar) o.cue=EVisitCue::SackBreath; // only a voice that could be true
      if (o.cue==EVisitCue::Tally) o.number=n.behind+1;
      if (++beat==s.count) kind=EVisit::None;
    }
    ++clock;
    return o;
  }
  EVisit kind=EVisit::None, last=EVisit::None;
  bool real=false, spent=false, lit=false;
  int inCage=-1, at=0, beat=0, clock=0, scale=100, shift=0, tonight=0, back=-1;
};

// ---------------------------------------------------------------- Eventos raríssimos
enum class ERare : uint8_t { None, Employee, Tape, Till3, Locker, Ladder, Fifth, Cry, Shelf, Hour, Breath, Chain, Count };
namespace ERareNeed { enum : unsigned { Alone=1, Lit=2, Calm=4, Tills=8, LateHalf=16, FiscalFar=32, ColdDoor=64, EmptyAisle=128, FriendFar=256, EndOfNight=512, StillAlone=1024 }; }
enum class ERareWho : uint8_t { One, All, Near };
struct FRareInfo { const char* name; int chance; int fromNight; unsigned needs; ERareWho who; bool hangman=false; int crew=1; };
// chance: tenths of a percent a night.
inline constexpr FRareInfo RareTable[]={
  {"",0,0,0,ERareWho::One},
  {"Funcionário do mês",15,1,ERareNeed::Alone|ERareNeed::Lit|ERareNeed::Calm,ERareWho::One},
  {"A fita",15,1,ERareNeed::EndOfNight|ERareNeed::StillAlone,ERareWho::All},
  {"O caixa 3",15,1,ERareNeed::Tills|ERareNeed::LateHalf,ERareWho::One},
  {"O vestiário",5,5,ERareNeed::Alone|ERareNeed::FiscalFar,ERareWho::One},
  {"A escada de 1996",10,5,ERareNeed::Alone,ERareWho::One,true},
  {"O quinto guaxinim",10,1,ERareNeed::EndOfNight,ERareWho::All,false,3},
  {"O choro da câmara fria",10,1,ERareNeed::ColdDoor,ERareWho::Near},
  {"A prateleira arrumada",10,1,ERareNeed::EmptyAisle,ERareWho::One},
  {"A hora errada",5,1,ERareNeed::LateHalf,ERareWho::All},
  {"O fôlego no rádio",5,1,ERareNeed::Alone|ERareNeed::FriendFar,ERareWho::One},
  {"A noite da corrente",2,3,0,ERareWho::All},
};
static_assert(sizeof(RareTable)/sizeof(RareTable[0])==int(ERare::Count));

// Lives in the save, beside Memory. Pick once when the night starts, Fire when its moment comes, EndNight when it is over.
struct FRare {
  static constexpr int Pity=10; // a tenth of a percent more for each night with nothing: almost everybody sees one in 15 nights
  int dry=0, lastChain=-99; unsigned seen=0; // seen: bits of ERare, for the hidden achievements
  ERare Pick(std::uint32_t saveSeed,int night,int intensity,int crew,bool hangman) {
    tonight=ERare::None; fired=false;
    std::uint32_t s=(saveSeed ? saveSeed : 1)^std::uint32_t(night)*2654435761u; if (!s) s=1;
    int weight[int(ERare::Count)]{},total=0;
    for (int i=1;i<int(ERare::Count);++i) {
      const auto& r=RareTable[i];
      if (night<r.fromNight || crew<r.crew || (r.hangman && !hangman) || (i==int(ERare::Chain) && lastChain==night-1)) continue;
      total+=weight[i]=r.chance;
    }
    if (!total) return tonight;
    const int odds=(total*(intensity==2 ? 3 : 2))/2+dry*Pity; // tenths of a percent
    if (dread::Roll(s,1000)>=odds) return tonight;
    int pick=dread::Roll(s,total),i=1;
    while ((pick-=weight[i])>=0) ++i;
    tonight=ERare(i);
    if (tonight==ERare::Chain) lastChain=night;
    return tonight;
  }
  ERare Tonight() const { return tonight; }
  // Every tick with what is true now. True once, the moment it happens. The Chain happens by being picked: it needs nothing.
  bool Fire(unsigned now) {
    if (tonight==ERare::None || fired) return false;
    const unsigned need=RareTable[int(tonight)].needs;
    if (need&~now) return false;
    fired=true; seen|=1u<<int(tonight); return true;
  }
  void EndNight() { dry=fired ? 0 : dry+1; tonight=ERare::None; fired=false; }
private:
  ERare tonight=ERare::None; bool fired=false;
};

// ---------------------------------------------------------------- O diretor de paranoia
enum class EMood : uint8_t { Calm, Uneasy, Peak, Relief };
enum class EHint : uint8_t { None, Lie, Building, WaitOutside };
struct FParanoiaNow {
  double nearest=99;  // metres to the nearest friend; 99 when playing alone
  double alone=0;     // seconds without a friend within 8 m
  double fear=0;      // Fear::fear/Fear::Max
  double torch=1;     // battery, 0..1
  double carrying=0;  // loot over what the cart holds, 0..1
  bool dark=false, hunted=false, scared=false; // scared: a real fright of any kind played this tick
  bool visit=false;   // FVisit::Busy
  bool hiding=false; int hideUses=0; // uses of this same hideout tonight (HappyMart habit)
  bool moving=false;
};
struct FHint { EHint hint=EHint::None; bool personal=false; float volume=1; };

struct FParanoia {
  static constexpr int Opening=90*dread::Second, Gap=12*dread::Second, CalmGap=40*dread::Second, Window=180*dread::Second, MostLies=5;
  static constexpr int Quick=3*dread::Second, Owe=30*dread::Second;
  std::uint32_t seed=1; int intensity=1;
  EMood mood=EMood::Calm; double tension=0;
  void StartNight(std::uint32_t s,int intense) { *this=FParanoia{}; seed=s ? s : 1; intensity=std::clamp(intense,0,2); next=Opening+dread::Roll(seed,10*dread::Second); }
  // True while a real approach is owed: he ignored a lie. The client sends it as a hint; the server takes one every 2 min at most.
  bool Owed() const { return owed>0; }
  int LiesInWindow() const { int k=0; for (int w:when) k+=w>=0 && tick-w<Window; return k; }

  FHint Step(const FParanoiaNow& n) {
    ++tick; if (owed>0) --owed;
    sinceScare=n.scared ? 0 : sinceScare+1;
    // Tension 0..100: alone, dark, a weak torch and a long quiet push it up; a friend, light and every fright bring it down.
    const double iso=std::clamp((n.nearest-8)/7,0.,1.)*std::clamp(n.alone/20,0.,1.);
    const double target=100*std::clamp(.4*iso+.25*n.dark+.2*std::min(1.,sinceScare/2400.)+.15*(1-std::clamp(n.torch,0.,1.)),0.,1.);
    tension+=(target-tension)*(n.scared ? .5 : .01);
    if (n.hunted) mood=EMood::Peak;
    else if (mood==EMood::Peak) { mood=EMood::Relief; relief=tick+25*dread::Second+dread::Roll(seed,15*dread::Second); fresh=true; }
    else if (mood==EMood::Relief && tick>=relief) mood=EMood::Calm;
    else if (mood==EMood::Calm && tension>30) mood=EMood::Uneasy;
    else if (mood==EMood::Uneasy && tension<25) mood=EMood::Calm;
    if (pending>=0 && n.moving && tick-pending<=Quick) { owed=Owe; pending=-1; } // shrugged it off: the next real one comes soon
    if (pending>=0 && tick-pending>Quick) pending=-1;
    if (n.hunted || n.visit || mood==EMood::Peak || mood==EMood::Relief || tick<Opening) return {};
    const bool room=tick-lastLie>=(intensity==0 ? 2*Gap : Gap) && LiesInWindow()<(intensity==0 ? 3 : MostLies); // Leve: half the ceiling too, or the ceiling hides the difference
    if (n.hiding && n.hideUses==3 && waited!=hideMark && room) { waited=hideMark; return Lie(n,EHint::WaitOutside); }
    if (!n.hiding) hideMark=tick; // a new stay in a hideout is a new mark
    if (tick<next) return {};
    next=tick+6*dread::Second+dread::Roll(seed,9*dread::Second);
    const int r=dread::Roll(seed,100);
    const double scale=(intensity==0 ? .5 : intensity==2 ? 1.3 : 1)*(1-.5*std::clamp(n.fear,0.,1.))*(1-.6*std::clamp(n.carrying,0.,1.))*(fresh ? .3 : 1);
    fresh=false;
    if (mood==EMood::Calm) {
      if (r<60) return {EHint::Building};
      if (r<60+20*scale && tick-lastLie>=CalmGap && room) return Lie(n,EHint::Lie);
      return {};
    }
    if (r<50*scale && room) return Lie(n,EHint::Lie);
    if (r>=80) return {EHint::Building};
    return {};
  }
private:
  FHint Lie(const FParanoiaNow& n,EHint h) {
    lastLie=tick; pending=tick; when[count++%MostLies]=tick;
    FHint o{h};
    o.personal=intensity>0 && n.alone>20 && n.nearest>15;
    o.volume=n.nearest<8 ? .5f : 1.f;
    return o;
  }
  int tick=0, next=0, lastLie=-9999, relief=0, pending=-1, owed=0, count=0, sinceScare=0, hideMark=-1, waited=-2;
  int when[MostLies]{-1,-1,-1,-1,-1};
  bool fresh=false;
};
} // namespace deubicho
