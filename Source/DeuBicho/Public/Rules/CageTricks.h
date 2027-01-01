#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Getting out of the cage with nobody's help. Three raccoon tricks, each one works once a NIGHT for the whole crew: the Fiscal
// mends the weak spot. Whoever got out alone goes on the chain the next time. Pure: ticks of 50 ms, and dice from the seed.
#include <algorithm>
#include <cmath>
#include <cstdint>

enum class ECageTrick : uint8_t { None, Key, Squeeze, Hinge, Count };
// What a push of the button did. Heard: he heard it. Lost: the trick is gone for everybody. The last two are out of the cage.
enum class ECageCue : uint8_t { None, Good, Bad, Clink, Heard, Jingle, Lost, Out, Crash };

namespace deubicho {
struct CageTricks {
  static constexpr int Members=4;
  // Key: the bunch swings on its hook. Throw the hood string where it is, then pull twice as it passes the middle.
  static constexpr int Misses=3,Pulls=2,Again=10,Sway=48; // errors of the whole crew; pulls; ticks between two tries; ticks of one swing
  static constexpr double Loop=.25,Middle=.4;             // how far off the throw and the pull may be, the swing goes from -1 to 1
  // Squeeze: two buttons in turn, in time with his breath. A wrong one, or out of time, slides him back one.
  static constexpr int Breaths=10,Early=10,Late=24,Wedged=200; // ten breaths of .5 to 1.2 s; Chonky stops halfway for 10 s
  // Hinge: every push turns a screw. A push each .6 s is 40 s of quiet work. Faster works too, and that is the trap.
  static constexpr int Screws=4,Fast=5,Pair=100; // ticks between two turns at the fastest; two screws on the floor within 5 s and he hears

  struct Try {
    ECageTrick trick=ECageTrick::None;
    int step=0,last=-9999,button=-1,wedged=0,errors=0; // step: throw and pulls, breaths, or screws out
    double turn=0;                                     // of the screw he is on, 0 to 1
    bool stuck=false;                                  // Chonky has already been through his ten seconds
  };

  // One number for a push, so it travels like any other target. aim: -1 to 1, only the throw reads it.
  static constexpr int Aims=100;
  static int Pack(ECageTrick trick,int button=0,double aim=0) { return int(trick)+4*(button&1)+8*int(std::lround((std::clamp(std::isfinite(aim) ? aim : 0,-1.,1.)+1)*Aims)); }

  void Start(unsigned seed) { *this=CageTricks{}; phase=int((seed*2654435761u>>16)%unsigned(Sway)); }
  void Tick() { ++clock; }

  const Try& Of(int m) const { return tries[Valid(m) ? m : 0]; }
  bool Used(ECageTrick t) const { return used>>int(t)&1; }
  int UsedBits() const { return int(used); }
  int Errors() const { return errors; }                          // of the key tonight, 3 and it is out of reach
  bool Chained(int m) const { return Valid(m) && chained[m]; }   // only a friend, the card, the panel or the breaker
  bool Marked(int m) const { return Valid(m) && marked[m]; }     // got out alone: the chain next time
  bool Bare(int m) const { return Valid(m) && bare[m]; }         // his sweatshirt stayed on the bars
  bool Hooded(int m) const { return Valid(m) && hooded[m]; }     // no string in his hood: it falls over his eyes when he runs
  double Swing() const { return std::sin(6.283185307179586*(clock+phase)/Sway); }
  bool Wedge(int m) const { return Valid(m) && tries[m].wedged>clock; }
  bool May(int m,ECageTrick t) const {
    if (!Valid(m) || chained[m] || t<=ECageTrick::None || t>=ECageTrick::Count || Used(t)) return false;
    for (int i=0;i<Members;++i) if (i!=m && tries[i].trick==t) return false; // one pair of paws at a time
    return true;
  }
  // Whether he can still get out by himself tonight, whoever is at it now.
  bool Hope(int m) const { return Valid(m) && !chained[m] && used!=All; }
  double Progress(int m) const {
    if (!Valid(m)) return 0;
    const Try& a=tries[m];
    return a.trick==ECageTrick::Key ? a.step/double(1+Pulls) : a.trick==ECageTrick::Squeeze ? a.step/double(Breaths) : a.trick==ECageTrick::Hinge ? (a.step+a.turn)/Screws : 0;
  }

  // The door shuts on him. friends: somebody else is playing, so the chain has a way off.
  void Jail(int m,bool friends) {
    if (!Valid(m)) return;
    tries[m]=Try{};
    chained[m]=marked[m] && friends;
    marked[m]=false;
  }
  void Free(int m) { if (Valid(m)) { tries[m]=Try{}; chained[m]=false; } }
  // He walks into the room: paws off, and half of the work is gone.
  void Caught(int m) {
    if (!Valid(m)) return;
    Try& a=tries[m];
    const double half=(a.step+a.turn)/2;
    a.step=int(half);
    a.turn=a.trick==ECageTrick::Hinge ? half-a.step : 0;
    a.last=clock;
    a.button=-1;
    fell=-9999;
  }
  // turns: pushes for each screw. nimble: how much of a turn one push is worth. wide: Chonky.
  ECageCue Push(int m,int packed,double turns=16,double nimble=1,bool wide=false) {
    if (packed<0 || packed>=8*(2*Aims+1)) return ECageCue::None;
    const auto t=ECageTrick(packed%4);
    if (!May(m,t)) return ECageCue::None;
    Try& a=tries[m];
    if (a.trick!=t) { a=Try{}; a.trick=t; } // changing his mind starts the new one from nothing
    const int gap=clock-a.last,button=packed/4%2;
    if (t==ECageTrick::Key) {
      if (gap<Again) return ECageCue::None;
      a.last=clock;
      const bool good=a.step==0 ? std::abs(packed/8/double(Aims)-1-Swing())<=Loop : std::abs(Swing())<=Middle;
      if (!good) {
        ++a.errors;
        if (++errors<Misses) return ECageCue::Jingle;
        Spend(t);
        return ECageCue::Lost;
      }
      if (++a.step<=Pulls) return ECageCue::Jingle;
      hooded[m]=true;
      return Leave(m,t,ECageCue::Out);
    }
    if (t==ECageTrick::Squeeze) {
      if (Wedge(m)) return ECageCue::None;
      const bool good=a.button<0 || (button!=a.button && gap>=Early && gap<=Late);
      a.last=clock;
      a.button=button;
      if (!good) { ++a.errors; a.step=std::max(0,a.step-1); return ECageCue::Bad; }
      if (++a.step==Breaths/2 && wide && !a.stuck) { a.stuck=true; a.wedged=clock+Wedged; a.button=-1; return ECageCue::Good; } // whichever comes first after that is right
      if (a.step<Breaths) return ECageCue::Good;
      bare[m]=true;
      return Leave(m,t,ECageCue::Out);
    }
    if (gap<Fast) return ECageCue::None;
    a.last=clock;
    if ((a.turn+=nimble/std::max(1.,turns))<1-1e-9) return ECageCue::Good;
    a.turn=0;
    const bool pair=clock-fell<Pair;
    fell=clock;
    if (++a.step==Screws) return Leave(m,t,ECageCue::Crash);
    return pair ? ECageCue::Heard : ECageCue::Clink;
  }
  // What somebody who knows the trick pushes now, -1 to wait: the computer's raccoons and the simulated players. dice: any number, theirs.
  int Next(int m,unsigned dice) const {
    if (!Valid(m)) return -1;
    const Try& a=tries[m];
    ECageTrick t=a.trick;
    for (int k=1;k<int(ECageTrick::Count) && !May(m,t);++k) t=ECageTrick(k);
    if (!May(m,t)) return -1;
    const int gap=a.trick==t ? clock-a.last : 9999;
    if (t==ECageTrick::Key) return gap<2*Again || (a.step && std::abs(Swing())>Middle*.8) ? -1 : Pack(t,0,Swing()+(int(dice%81)-40)*.01); // four throws in ten go wide
    if (t==ECageTrick::Squeeze) return Wedge(m) || gap<14+int(dice%3) ? -1 : Pack(t,(dice>>8)%16 ? a.button!=1 : a.button==1); // and now and then the wrong paw
    return gap<12 ? -1 : Pack(t);
  }

private:
  static constexpr unsigned All=1u<<int(ECageTrick::Key)|1u<<int(ECageTrick::Squeeze)|1u<<int(ECageTrick::Hinge);
  static bool Valid(int m) { return m>=0 && m<Members; }
  void Spend(ECageTrick t) { used|=1u<<int(t); for (auto& a:tries) if (a.trick==t) a=Try{}; }
  ECageCue Leave(int m,ECageTrick t,ECageCue cue) { Spend(t); marked[m]=true; return cue; }
  Try tries[Members];
  unsigned used=0;
  int clock=0,phase=0,errors=0,fell=-9999;
  bool marked[Members]={},chained[Members]={},bare[Members]={},hooded[Members]={};
};
}
