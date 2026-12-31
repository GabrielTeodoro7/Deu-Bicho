#pragma once
#include "Rules/Gait.h"
// The shopping cart as something with weight. Not Rules/Cart.h: that one bites.
// Centimetres, kilos, seconds, radians, in the world of the engine: yaw grows to the right. The engine moves the body and tells back what really happened to it.
// Tools/OffEngine/TrolleyHarness.cpp pushes it about without the engine.
namespace deubicho { namespace Trolley {
using Limbs::V;
inline float Clamp(float a,float lo,float hi) { return std::min(hi,std::max(lo,a)); }
inline constexpr float Bare=24,Each=2.5f,Heap=45;    // the cart, one product, and what it weighs loaded to the brim
inline constexpr int Most=18,Rim=12;                 // products it takes; from Rim on they stand over the edge
inline constexpr float Lift=260,Touch=230,Wild=300;  // cm/s: his feet leave the floor, come back to it, and the bent wheel starts to shake
inline bool Hangs(bool was,float speed) { return speed>(was ? Touch : Lift); }
inline float Shimmy(float speed) { return Clamp((std::abs(speed)-Wild)/120,0,1); }
inline float Noise(float speed) { return Clamp(std::abs(speed)/420,0,1)*.7f+.3f*Shimmy(speed); } // the bent wheel, 0 to 1
// How many jump out when it loses that much speed at once. A heap over the rim goes first.
inline int Falls(float lost,int aboard) {
  const float least=aboard>Rim ? 90.f : 150.f;
  return lost<least ? 0 : std::min(aboard,1+int((lost-least)/70));
}

inline float Lean(float effort,float off,float heel) { return 6+22*effort+18*off-30*heel; } // degrees his back leans into it

struct FIn {
  float dt=0; int paws=0;                            // raccoons at the bar, 0 to 2
  float push=0,way=0;                                // 0 to 1, and where they want to go
  float yaw=0,spin=0; V speed;                       // what the body is really doing
  float load=0,slope=0;                              // kg aboard; radians, nose down is +
  bool wet=false,brake=false,run=false;
  bool stuck=false;                                  // a shelf has whoever is pushing: it neither turns nor backs over him
};
struct FOut {
  V speed; float spin=0;                             // what the body should do now
  float along=0,slip=0;                              // cm/s along the nose, and sideways: the skid
  float roll=0;                                      // radians the wheels have turned
  float wobble=0;                                    // radians a second of the shaking wheel, already in spin
  float effort=0,lean=0;                             // 0 to 1; degrees, forward is +
  float off=0;                                       // 0 his feet are on the floor, 1 he flies behind the bar
  float noise=0,bump=0;                              // 0 to 1; cm/s it has just lost against something
};

struct FTrolley {
  FOut out;
  const FOut& Step(const FIn& in) {
    if (in.dt<=0) return out;
    V v{in.speed.x,in.speed.y,0};
    // Slower than it was sent off: something was in the way. It bounces a little, and he needs a moment.
    out.bump=0;
    const float sent=Limbs::Long(out.speed);
    if (ready && sent>1) {
      const float lost=sent-Limbs::Dot(v,out.speed)/sent;
      if (lost>70) { out.bump=lost; if (lost>120) { v=v-out.speed*(std::min(60.f,lost*.2f)/sent); dazed=.45f; } }
    }
    ready=true;
    const float dt=std::min(in.dt,.1f); const int bites=std::max(1,int(std::ceil(dt*120-.01f))); const float h=dt/bites;
    const float mass=Bare+std::max(0.f,in.load),full=Clamp(in.load/Heap,0,1),team=in.paws<=0 ? 0.f : in.paws==1 ? 1.f : 1.8f; // two are in each other's way
    float spin=in.spin-out.wobble,yaw=in.yaw;
    for (int i=0;i<bites;++i) {
      const V nose{std::cos(yaw),std::sin(yaw),0},side{-nose.y,nose.x,0};
      float along=Limbs::Dot(v,nose),slip=Limbs::Dot(v,side);
      dazed=std::max(0.f,dazed-h);
      hang=in.paws>0 && Hangs(hang,along);
      out.off=Gait::Toward(out.off,hang ? 1.f : 0.f,6,h);
      // Where to: behind him means pulling, not turning round.
      float err=Gait::Wrap(in.way-yaw); const bool back=std::cos(err)<-.3f; if (back) err=Gait::Wrap(err+Gait::Pi);
      const float dir=back ? -1.f : 1.f,want=in.paws>0 && dazed<=0 && !(in.stuck && back) ? Clamp(in.push,0,1) : 0;
      // Along the nose. Hanging he kicks as hard as running, or he would bob up and down at the edge of it.
      const float top=back ? 120.f : in.run ? 470.f : 260.f,ground=1-out.off;
      const float pull=team*10000*want*std::max(.25f,std::cos(err))*Clamp(1-dir*along/top,0,1.5f)*(in.wet ? .6f : 1.f)/mass*dir+980*std::sin(in.slope);
      along+=pull*h;
      float drag=8+14*full;                          // what stops it, never what moves it
      if (in.paws>0 && want<=0) drag+=team*3400*ground/mass;
      if (in.paws>0 && in.brake) drag+=team*7500*ground*(in.wet ? .12f : 1.f)/mass;
      if (in.stuck && along<0) drag+=1500;
      along*=std::exp(-.25f*h); along-=Clamp(along,-drag*h,drag*h);
      // Across it the wheels hold as far as they can.
      const float grip=in.wet ? 160.f : 800.f;
      slip-=Clamp(slip*(1-std::exp(-10*h)),-grip*h,grip*h);
      // Turning. The heavier, the later and the wider.
      if (in.paws>0) {
        const float late=.12f+.28f*full,most=(3.2f-1.7f*full)*(in.paws>1 ? 1.15f : 1.f)/(1+std::abs(along)/600);
        const float to=want>0 && !in.stuck ? Clamp(err*.4f/late,-most,most) : 0;
        spin=Gait::Toward(spin,to,1/late,h);
      } else spin=spin*std::exp(-1.2f*h)+(std::abs(along)>80 ? .0009f*along*h : 0); // alone it follows the bent wheel
      v=nose*along+side*slip; yaw+=spin*h;
      out.roll+=along/6*h; shake+=2*Gait::Pi*7*h;
      out.along=along; out.slip=slip;
      const float work=want*Clamp(.25f+.75f*mass/(Bare+Heap)/std::max(1.f,team),0,1)*(1-.6f*Clamp(dir*along/top,0,1))*(1-.5f*out.off);
      out.effort=Gait::Toward(out.effort,work,6,h);
      const float heel=in.paws>0 && in.brake && ground>.5f ? Clamp(along/60,0,1) : 0;
      out.lean=Gait::Toward(out.lean,in.paws>0 ? Lean(out.effort,out.off,heel) : 0,7,h);
    }
    out.roll-=2*Gait::Pi*std::floor(out.roll/(2*Gait::Pi)); shake-=2*Gait::Pi*std::floor(shake/(2*Gait::Pi));
    out.wobble=.9f*Shimmy(out.along)*std::sin(shake);
    out.spin=spin+out.wobble; out.speed=v; out.noise=Noise(out.along);
    return out;
  }
private:
  float shake=0,dazed=0; bool hang=false,ready=false;
};

// What is aboard leans away from every push and swings back. Degrees: x to the right, y forward.
struct FSway {
  float x=0,y=0;
  void Step(float dt,V speed,float yaw) {
    const float h=std::min(dt,.1f); if (h<=0) return;
    const V pull=ready ? (speed-was)*(1/h) : V{}; was=speed; ready=true;
    const float c=std::cos(yaw),s=std::sin(yaw),ax=Clamp(-pull.x*s+pull.y*c,-1500,1500),ay=Clamp(pull.x*c+pull.y*s,-1500,1500);
    const int bites=std::max(1,int(std::ceil(h*120-.01f)));
    for (int i=0;i<bites;++i) { Swing(x,dx,ax,h/bites); Swing(y,dy,ay,h/bites); }
  }
private:
  static void Swing(float& at,float& rate,float a,float h) { rate+=(-90*at-5*rate-a*1.6f)*h; at=Clamp(at+rate*h,-18,18); if (std::abs(at)>=18) rate=0; }
  float dx=0,dy=0; V was; bool ready=false;
};

// Both paws on the bar, over whatever his legs are doing. bar: where each wrist goes, in the space of the model (+Y ahead, 0 his left).
inline void Hold(Gait::FOut& o,const V (&bar)[2],float lean,float off,float heel,float clock) {
  o.grab=o.hang=true; o.hand[0]=bar[0]; o.hand[1]=bar[1];
  o.hip[2]-=lean*.4f; o.spine[2]-=lean*.3f; o.chest[2]-=lean*.3f; o.head[2]+=lean*.8f;
  o.tail+=14*off*std::sin(clock*5); o.lift-=20*off;
  for (int s=0;s<2;++s) {
    const float g=Gait::FGait::Side(s);
    const V fly{g*(9+3*std::sin(clock*7+s)),-30.f,16+4*std::sin(clock*9+2.4f*s)},dig{g*12,15,Gait::FGait::Ankle}; // legs out behind; heels dug in ahead
    o.ankle[s]=o.ankle[s]+(fly-o.ankle[s])*off; o.foot[s]=Gait::Mix(o.foot[s],60,off);
    o.ankle[s]=o.ankle[s]+(dig-o.ankle[s])*heel; o.foot[s]=Gait::Mix(o.foot[s],-14,heel);
  }
}
} }
