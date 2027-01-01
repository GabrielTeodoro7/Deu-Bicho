#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// O Açougueiro. Blind: he never uses anyone's position, only the last sound and his own reach.
#include "Rules/Walker.h"

enum class EButcherAct : uint8 { Away, Work, Listen, Go, Feel, Strike, Back };

namespace deubicho {
struct Butcher : Walker {
  // Ticks of 50 ms: 1.5 s frozen when the whistle stops, .6 s to raise the cleaver, 4 s feeling around in silence.
  static constexpr int Freeze=30,Windup=12,Patience=80,Rest=50,Post=Dock::At(0,40,5);
  static_assert(Dock::In(Dock::Named("Açougue"),Post));
  static constexpr double Pace=190,Reach=135,Swing=165,Touch=62,Ears=1100;
  EButcherAct act=EButcherAct::Away;
  int timer=0,heard=-1;

  bool Here() const { return act!=EButcherAct::Away; }
  bool Whistles() const { return act==EButcherAct::Work || act==EButcherAct::Back; }
  void Arrive() { guard=Post; body=Centre(Post); Face(-1.5707963267948966); act=EButcherAct::Work; }
  void Begin(EButcherAct next,int length) { act=next; timer=length; }
  void Hear(int cell) {
    if (!Here() || act==EButcherAct::Strike) return;
    heard=cell;
    if (Whistles()) Begin(EButcherAct::Listen,Freeze);
    else if (act==EButcherAct::Feel) act=EButcherAct::Go;
  }
  // near: the closest upright member. noisy: that member made a sound just now. Returns true when the cleaver lands.
  bool Tick(const Dock::FFloor& floor,double near,Point where,bool noisy) {
    if (!Here()) return false;
    Dock::FFloor mine=floor;
    mine.bTables=true;
    if (timer>0) --timer;
    if (act==EButcherAct::Strike) {
      if (timer>0) return false;
      Begin(EButcherAct::Feel,Rest);
      return near<Swing;
    }
    if (act==EButcherAct::Listen) {
      Turn(Centre(heard),.06);
      if (!timer) act=EButcherAct::Go;
      return false;
    }
    if (act==EButcherAct::Go || act==EButcherAct::Feel) {
      // Someone still and quiet is safe unless he walks right into them.
      if ((near<Reach && noisy) || near<Touch) { Turn(where,9); Begin(EButcherAct::Strike,Windup); return false; }
    }
    if (act==EButcherAct::Go) {
      Point to=Centre(heard);
      const bool open=mine.Route(heard).Valid(guard);
      if (!open || Gap(body,to)<12 || !Toward(mine,heard,to)) { Begin(EButcherAct::Feel,Patience); return false; }
      Advance(floor,to,Pace);
    } else if (act==EButcherAct::Feel) {
      if (timer%16==0) Face(heading+1.1);
      if (!timer) { act=EButcherAct::Back; heard=-1; }
    } else if (act==EButcherAct::Back) {
      Point to=Centre(Post);
      if (Gap(body,to)<8) { Turn({body.x,body.y-100}); act=EButcherAct::Work; }
      else if (Toward(mine,Post,to)) Advance(floor,to,120);
    } else Turn({body.x,body.y-100});
    return false;
  }
};
}
