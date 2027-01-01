#pragma once
#include "Rules/Limbs.h"
// Two paws that are never still: what each wrist and each finger does this frame. Pure, like the rest of Rules.
// Centimetres of a raccoon of one metre, from the eyes: forward, right, up. Hand 0 is the left one, 1 the right.
// Turns are the same for both hands: pitch the fingers up, yaw them towards the other hand, roll the palm: 0 faces down, 90 the other hand, 180 up.
// Tools/OffEngine/PawsHarness.cpp measures it. The torch in his fist swings by itself in Rules/Grip.h; this only adds to it.
namespace deubicho {
enum class EHold { Free, Torch, Cart, Rung, Knob, Small, Box, Claw };           // what a paw closes on
enum class EPaw {
  None,
  Wash, Count, Drum, Cap, Own,                                                 // manias: the last one is each raccoon's own
  Thumb, Point, Wave, Hush, Three,                                             // gestures
  Fright, Total };
inline constexpr int PawManias=5, PawSigns=5;
struct FPawPose { float pos[3]={0,0,0}, rot[3]={0,0,0}, curl[5]={.22f,.30f,.37f,.42f,.16f}, fan=0; }; // curl: index to little and the thumb, 0 straight, 1 a fist. fan: degrees between fingers

// How each thing is held, finger by finger, and how the wrist turns for it.
struct FPawGrip { float curl[5], turn[3]; };
inline constexpr FPawGrip PawGrips[]={
  {{.22f,.30f,.37f,.42f,.16f},{16,14,28}},      // nothing
  {{.74f,.73f,.75f,.77f,.86f},{-61,0,90}},      // the torch lies across the palm: UMartAnim::Fist
  {{.72f,.78f,.80f,.76f,.55f},{20,4,6}},        // the bar of a cart
  {{.85f,.90f,.91f,.86f,.70f},{44,0,0}},        // a rung
  {{.58f,.66f,.72f,.76f,.46f},{8,8,20}},        // a door handle
  {{.44f,.50f,.66f,.78f,.48f},{-6,10,34}},      // something small, between thumb and two fingers
  {{.26f,.30f,.33f,.36f,.05f},{14,16,74}},      // a box, flat palms on its sides
  {{.50f,.62f,.70f,.66f,.35f},{30,0,0}}};       // clawing at the floor

struct FPawsIn {
  float dt=0, speed=0, stride=0, yawRate=0, pitchRate=0; // as in Rules/Grip.h
  float fear=0, room=1;                        // room: how much of the arm's length ahead is free
  float wall=99, corner=99;                    // to the left: how far a wall is, and how far ahead of him it ends
  float lens=10;                               // nothing of a hand comes closer to the eyes than this
  float reach=-1;                              // 0 to 1 on the way to at[0] and back, below 0: he is not reaching
  float at[2][3]={{0,0,0},{0,0,0}};
  EHold hold=EHold::Free; bool both=true;      // hold: the wrists go to at. both: the right one too
  EHold grip=EHold::Small;                     // what he is reaching for
  int who=0;
  bool run=false, crouch=false, air=false, calm=false;
  bool shelf=false;                            // the wall is a shelf
  bool lamp=false;                             // the right fist has the torch
  bool body=false;                             // seen from outside: higher, on his own face, and the torch stays in the paw
  bool one=false;                              // only the torch's paw in the picture: the left one comes up to do something and goes
  bool rest=true;                              // free to play with his paws
};
struct FPawsOut {
  FPawPose paw[2];
  float lamp[3]={0,0,0}, lean[3]={0,0,0};      // what the walk and the stops add to the torch in his fist, position and turn. A mania is never in here
  float tuck=0;                                // cm the torch goes down because its paw is wanted for something else
  bool bare=false;                             // it is out of the picture and the bare right paw may show
  bool hands=false;                            // that paw is still on its way out: do not bring the torch yet
  bool toy=false; float spin=0;                // the bare right paw has the torch and plays with it: degrees around the index finger
  float power[2]={0,0};                        // 0 to 1: how much a paw is doing something of its own, for whoever sees him from outside
  EPaw act=EPaw::None;
};

class FPaws {
public:
  static constexpr float Patience=4;           // seconds without moving before he starts playing with his paws
  explicit FPaws(unsigned seed=1) : dice(seed*2654435761u|1u) {}
  FPawsOut out;

  bool Start(EPaw what) { // a gesture, a mania or the fright. The fright wins over everything, a gesture over a mania
    if (what<=EPaw::None || what>=EPaw::Total || act==EPaw::Fright) return false;
    act=what; age=0; still=0; if (what<=EPaw::Own) last=int(what);
    return true;
  }
  void Stop() { if (act!=EPaw::Fright) act=EPaw::None; still=0; } // something real to do
  static float Long(EPaw what,int who) {
    static constexpr float All[]={0,3.4f,5.4f,2.8f,2.2f,0,1.7f,1.7f,2.f,1.7f,3.6f,1.1f};
    return what==EPaw::Own ? who==0 ? 2.6f : 3.4f : All[int(what)];
  }
  static bool Both(EPaw what,int who) { return what==EPaw::Wash || what==EPaw::Fright || Plays(what,who) || (what==EPaw::Own && who==3); } // needs the right paw
  static bool Plays(EPaw what,int who) { return what==EPaw::Drum || (what==EPaw::Own && who==0); }                                    // and the torch in it
  // Where the fingers point and where the palm looks: forward, right, up.
  static void Axes(int side,const float (&rot)[3],Limbs::V& along,Limbs::V& palm) {
    const float k=.01745329f,in=side ? -1.f : 1.f,cp=std::cos(rot[0]*k),sp=std::sin(rot[0]*k),cy=std::cos(rot[1]*k),sy=std::sin(rot[1]*k)*in,cr=std::cos(rot[2]*k),sr=std::sin(rot[2]*k);
    along={cp*cy,cp*sy,sp}; palm=Limbs::V{sp*cy,sp*sy,-cp}*cr+Limbs::V{-sy*in,cy*in,0}*sr;
  }

  const FPawsOut& Tick(const FPawsIn& in) {
    const float dt=std::clamp(std::isfinite(in.dt) ? in.dt : 0.f,0.f,.1f);
    const bool tied=in.hold!=EHold::Free;
    if (dt<=0) return out;
    // What the paws feel when he starts, stops and lands.
    const float shock=std::clamp(in.speed-was,-220.f,220.f)*(in.calm ? .3f : 1.f); was=in.speed;
    for (int i=0;i<3;++i) for (int k=0;k<3;++k) if (k!=1) { swayv[i][k]-=shock*(k ? .08f : .42f)*(i==1 ? .9f : 1.f); }
    for (auto& v:bendv) v[0]+=shock*.60f;
    if (in.air!=flying) { flying=in.air; if (!flying) { const float hard=in.calm ? .3f : 1.f; for (auto& v:swayv) v[2]-=62*hard; for (auto& v:bendv) v[0]-=190*hard; } }

    // One thing at a time, and the first real one ends the games.
    const bool sign=act>=EPaw::Thumb && act<=EPaw::Three,mania=act>EPaw::None && act<=EPaw::Own;
    if ((tied && (in.both || act!=EPaw::Fright)) || ((sign || mania) && (in.reach>=0 || in.air)) || (mania && (in.speed>40 || in.fear>.5f || !in.rest))) { act=EPaw::None; still=0; }
    if (in.one && act==EPaw::Fright) act=EPaw::None;
    const bool quiet=!tied && in.reach<0 && in.rest && !in.air && !in.run && in.speed<12 && in.fear<.35f;
    if (act==EPaw::None) { still=quiet ? still+dt : 0; if (still>=Patience) Start(Pick(in)); }

    for (float left=dt;left>1e-6f;left-=Slice) Step(std::min(left,Slice),in);
    Finish(in);
    return out;
  }

private:
  static constexpr float Slice=1/120.f,Low=-31; // Low: the bare right paw waits under the picture
  using V=Limbs::V;
  static float Go(float a,float b,float t) { return Limbs::Step01(a,b,t); }
  struct FWant { V at,turn; float curl[5]; float fan=0; };
  static void Pull(float& x,float& v,float to,float w,float damp,float dt) { v+=(w*w*(to-x)-2*damp*w*v)*dt; x+=v*dt; }
  static float Ease(float& x,float to,float rate,float dt) { return x=to+(x-to)*std::exp(-rate*dt); }
  float Roll() { dice^=dice<<13; dice^=dice>>17; dice^=dice<<5; return float(dice&0xffffff)/float(0x1000000); }
  EPaw Pick(const FPawsIn& in) { // never the same twice, and no playing with a torch he is not holding
    int all[PawManias],n=0;
    for (int i=1;i<=PawManias;++i) if (i!=last && (in.lamp || !Plays(EPaw(i),in.who))) all[n++]=i;
    return EPaw(all[std::min(n-1,int(Roll()*n))]);
  }
  static void Close(FWant& w,float index,float middle,float ring,float little,float thumb) { const float c[]={index,middle,ring,little,thumb}; std::copy(c,c+5,w.curl); }
  static void Close(FWant& w,const FPawGrip& g,float how=1) { for (int i=0;i<5;++i) w.curl[i]=PawGrips[0].curl[i]*(1-how)+g.curl[i]*how; }

  // Hanging free. s: 0 left, 1 right.
  FWant Idle(int s,const FPawsIn& in) const {
    const float side=s ? 1.f : -1.f,t=clock+s*2.3f; FWant w; Close(w,PawGrips[0]);
    w.at={16.5f+1.2f*hurry,side*(10-.8f*hurry),-12+2.6f*hurry+2.2f*turning-(in.crouch ? .8f : 0.f)}; w.turn={16+8*hurry,14+6*turning,28+10*hurry};
    for (int i=0;i<5;++i) w.curl[i]+=.05f*std::sin(t*(1.1f+.23f*i)+i*1.7f)+.22f*hurry;  // no two fingers ever do the same
    if (scared>.01f) { // paws to the chest, and when it is bad the claws go between the teeth
      const float k=scared,bite=nail*(s ? 0.f : 1.f); V to{15.5f,side*4.5f,-10}; V turn{48,18,120}; float c[]={.5f,.58f,.64f,.7f,.4f};
      if (bite>0) { const float nib=std::max(0.f,std::sin(clock*23))*std::max(0.f,std::sin(clock*2.9f)); to=to+(V{13.5f+.7f*nib,-2.2f,-10.5f+(in.body ? 13 : 0)+.6f*nib}-to)*bite; turn=turn+(V{66,30,172}-turn)*bite; c[0]+=(.34f+.16f*nib-c[0])*bite; }
      w.at=w.at+(to-w.at)*k; w.turn=w.turn+(turn-w.turn)*k; for (int i=0;i<5;++i) w.curl[i]+=(c[i]-w.curl[i])*k;
    }
    return w;
  }
  // The left one finds what is beside him.
  void Beside(FWant& w,const FPawsIn& in) const {
    if (near4<.01f) return;
    FWant t; const float at=std::min(wide,30.f);
    if (in.corner<30) { t.at={std::clamp(in.corner-4,13.f,20.f),2.5f-at,-7}; t.turn={50,-4,-62}; Close(t,.70f,.76f,.8f,.74f,.3f); } // he holds the edge he looks round
    else if (in.shelf) { t.at={19.5f,9-at,-8.5f}; t.turn={12,-34,-10}; for (int i=0;i<5;++i) t.curl[i]=.12f+.26f*std::max(0.f,std::sin(in.stride*2.3f-i*.9f)); t.fan=3; } // fingers run over the packets
    else { t.at={19,5-at,-8}; t.turn={42,-8,-80}; Close(t,.06f,.03f,.05f,.10f,.02f); t.fan=6; }
    t.at.y=std::min(t.at.y,-8.f);
    w.at=w.at+(t.at-w.at)*near4; w.turn=w.turn+(t.turn-w.turn)*near4; w.fan+=(t.fan-w.fan)*near4; for (int i=0;i<5;++i) w.curl[i]+=(t.curl[i]-w.curl[i])*near4;
  }
  void Do(FWant (&w)[2],const FPawsIn& in) const {
    const float t=age,up=in.body ? 1.f : 0.f; FWant &l=w[0],&r=w[1];
    const auto fist=[](FWant& q) { Close(q,.95f,.97f,.98f,.96f,.75f); };
    switch (act) {
    case EPaw::Wash: { // one over the other, round and round, the way they do it in a stream
      const float a=t*11; for (int s=0;s<2;++s) { const float k=s ? -1.f : 1.f; w[s].at={18+1.7f*k*std::sin(a),-k*2.5f,-8.5f+1.1f*k*std::cos(a)}; w[s].turn={26+9*k*std::sin(a),26,88+16*std::sin(a*.5f)*k}; for (int i=0;i<5;++i) w[s].curl[i]=.28f+.2f*std::sin(a+i*.8f+s*2); }
      break; }
    case EPaw::Count: { // one, two, three, five? He shakes it off and starts again
      static constexpr int Up[]={0,1,3,7,31,0,1,3,0}; static constexpr float At[]={.35f,.8f,1.25f,1.7f,2.7f,3.35f,3.8f,4.4f,9};
      int k=0; while (t>=At[k]) ++k;
      l.at={20,-4.5f,-10.5f}; l.turn={76,10,176}; for (int i=0;i<5;++i) l.curl[i]=Up[k]>>i&1 ? -.02f : i==4 ? .8f : .96f;
      if (k==4) l.turn.z+=14*std::sin((t-1.7f)*7);                              // that cannot be right
      if (k==5) { l.at.y+=2.4f*std::sin(t*19); l.turn.x-=14; }
      if (k<4 || k>5) l.at.z+=.7f*std::exp(-7*(t-(k ? At[k-1] : 0)));           // a nod for each
      break; }
    case EPaw::Drum: // little finger to index, over and over
      r.at={19,16,-15}; r.turn={4,72,166}; Close(r,PawGrips[1]);
      for (int i=0;i<4;++i) { const float a=std::sin(t*14+i*1.15f); r.curl[i]-=.42f*std::max(0.f,a)*Go(.25f,.6f,t)*(1-Go(2.3f,2.6f,t)); }
      break;
    case EPaw::Cap: { // up to the peak, two tugs
      const float tug=std::sin(6.2831853f*std::clamp((t-.6f)/.5f,0.f,2.f)); l.at={17.5f,-10+up*4,1+up*14+.9f*tug}; l.turn={52,40,10+10*tug}; Close(l,.42f,.46f,.5f,.6f,.35f); break; }
    case EPaw::Own:
      if (in.who==0) { // Bandit: the gunslinger
        r.at={20,6.5f,-7+1.2f*std::sin(3.14159265f*std::clamp(t/2.2f,0.f,1.f))}; r.turn={6,4,88}; const float open=Go(.2f,.45f,t)*(1-Go(1.95f,2.2f,t));
        Close(r,PawGrips[1]); for (int i=1;i<5;++i) r.curl[i]-=(i==4 ? .75f : .5f)*open; r.curl[0]+=.06f*open;
        r.turn.x+=(-61-6)*(1-open);
      } else if (in.who==1) { // Chonky: crumbs, one finger after the other
        const float n=std::fmod(t,.8f)/.8f,in4=std::sin(3.14159265f*n); const int f=int(t/.8f)%4;
        l.at={18-4.2f*in4,-5+2.4f*in4,-10.5f+1.2f*in4+up*13}; l.turn={58+12*in4,26,172}; for (int i=0;i<5;++i) l.curl[i]=i==f ? .08f+.2f*in4 : i==4 ? .5f : .74f;
      } else if (in.who==2) { // Sneaky: a hairpin rolled between thumb and two fingers
        const float a=t*8.5f; l.at={19.5f,-4.5f,-9+.4f*std::sin(a)}; l.turn={52+6*std::sin(a),20,120+34*std::sin(a*.5f)}; for (int i=0;i<4;++i) l.curl[i]=i<3 ? .46f+.16f*std::sin(a-i*1.5f) : .74f; l.curl[4]=.42f+.12f*std::sin(a+1.6f);
      } else { // Sparky: the plaster on the other paw comes loose, and is pressed back
        const float pick=std::max(0.f,std::sin(t*7))*(1-Go(2.3f,2.5f,t)),press=Go(2.4f,2.6f,t)*(1-Go(3,3.2f,t));
        r.at={20,2.5f,-13}; r.turn={14,54,16+8*std::sin(t*3)}; Close(r,.5f,.55f,.6f,.62f,.4f);
        l.at={19.5f-.6f*pick,-5+1.4f*press,-8.5f+1.6f*pick-1.1f*press}; l.turn={-14+16*pick,44,18}; Close(l,.4f+.2f*pick-.25f*press,.46f+.18f*pick-.25f*press,.66f-.35f*press,.72f-.35f*press,.44f+.14f*pick);
      }
      break;
    case EPaw::Thumb: l.at={20.5f,-6,-7.5f+.9f*std::sin(6.2831853f*std::clamp((t-.35f)/.4f,0.f,2.f))}; l.turn={8,26,88}; fist(l); l.curl[4]=-.15f; break;
    case EPaw::Point: l.at={20.5f+1.6f*std::sin(6.2831853f*std::clamp((t-.3f)/.45f,0.f,2.f)),-6,-7}; l.turn={14,12,74}; fist(l); l.curl[0]=-.05f; break;
    case EPaw::Wave: l.at={20,-7+3*std::sin(t*11),-8.5f+up*8}; l.turn={76,6*std::sin(t*11),22*std::sin(t*11+.5f)}; for (int i=0;i<5;++i) l.curl[i]=.08f+.1f*std::sin(t*11-i*.6f); l.fan=7; break;
    case EPaw::Hush: l.at={16.5f+up*4,-1+.35f*std::sin(t*9),-12+up*9}; l.turn={84,6,96}; fist(l); l.curl[0]=-.04f; break;
    case EPaw::Three: { // three, two, one, and go
      const int n=t<1 ? 3 : t<1.85f ? 2 : t<2.7f ? 1 : 0; const float since=t-(n==3 ? 0 : n==2 ? 1 : n==1 ? 1.85f : 2.7f);
      l.at={20,-5,-10+up*4-1.1f*std::exp(-9*since)}; l.turn={78,6,10}; for (int i=0;i<5;++i) l.curl[i]=i<n ? -.03f : i==4 ? .8f : .96f; l.fan=n>1 ? 5.f : 0.f;
      if (!n) { l.at.x+=1.5f*std::sin(3.14159265f*std::min(1.f,since/.5f)); l.turn.x-=52*std::sin(3.14159265f*std::min(1.f,since/.5f)); }
      break; }
    case EPaw::Fright: { // both over his eyes, half a second of looking through the fingers, and down
      const float peek=Go(.40f,.48f,t)*(1-Go(.90f,.98f,t)),low=(in.calm ? 4.5f : 0.f)+(in.body ? 0.f : .6f*std::max(0.f,in.lens-11)); for (int s=0;s<2;++s) { const float k=s ? 1.f : -1.f; w[s].at={14.f+up*7,k*(4.4f+.9f*peek),-6.5f+up*13-low}; w[s].turn={84,9,178}; Close(w[s],.05f,.03f,.05f,.09f,.12f); w[s].fan=17*peek; }
      break; }
    default: break;
    }
    if (in.body && act>=EPaw::Thumb && act<=EPaw::Three && act!=EPaw::Hush) l.at=l.at+(act==EPaw::Wave ? V{-1,-11,3} : V{4,-6,4}); // out where friends can see it
  }

  void Step(float dt,const FPawsIn& in) {
    clock+=dt; if (act!=EPaw::None && (age+=dt)>=Long(act,in.who)) { act=EPaw::None; still=-5*Roll(); }
    const bool tied=in.hold!=EHold::Free,takes=act!=EPaw::None && Both(act,in.who); const float fear=std::clamp(in.fear,0.f,1.f);
    const float walk=std::clamp(in.speed/150,0.f,1.7f)*(in.air ? 0 : 1);
    Ease(hurry,in.run && !in.crouch ? 1.f : 0.f,7,dt); Ease(turning,std::clamp((std::fabs(in.yawRate)-50)/200,0.f,1.f),6,dt);
    Ease(scared,std::clamp((fear-.35f)/.3f,0.f,1.f),6,dt); if (fear>.72f) biting=true; if (fear<.6f) biting=false; Ease(nail,biting && !tied && in.speed<40 ? 1.f : 0.f,5,dt);
    const bool beside=!in.one && !tied && in.wall<30 && (in.speed>25 || in.corner<30 || turning>.15f) && scared<.5f; Ease(near4,beside ? 1.f : 0.f,beside ? 7.f : 9.f,dt);
    Ease(wide,std::min(in.wall,60.f),14,dt);

    // Who has the torch. The fist goes down with it before the bare paw comes up, and the other way round.
    const bool torch=in.lamp && !in.body; const bool wants=torch && takes;
    if (wants && act==EPaw::Fright) hasty=true; else if (!bare) hasty=false;
    tuck.Step({0,0,wants || (torch && bare && paw[1][0].at.z>Low+9) ? -26.f : 0.f},dt,hasty ? 34.f : 17.f);
    bare=torch ? tuck.at.z<-17 : false;
    if (wants || in.body) toy=in.lamp && Plays(act,in.who); else if (!bare) toy=false;

    // Where each wrist wants to be.
    FWant w[2]={Idle(0,in),Idle(1,in)}; Beside(w[0],in);
    const float ahead=.55f+.45f*std::clamp(in.room,0.f,1.f);
    if (act!=EPaw::None) Do(w,in);
    else if (in.one) w[0].at={16,-8,Low};
    for (int s=0;s<2;++s) if (tied && (!s || in.both)) {
      const auto& g=PawGrips[int(in.hold)]; w[s].at={in.at[s][0],in.at[s][1],in.at[s][2]}; w[s].turn={g.turn[0],g.turn[1],g.turn[2]}; w[s].fan=0; Close(w[s],g);
      for (int i=0;i<5;++i) w[s].curl[i]+=.03f*std::sin(clock*(1.3f+.2f*i)+i+s);
    }
    if (in.reach>=0 && !(tied && in.both)) { // open on the way there, closed on the way back
      const float k=std::sin(3.14159265f*std::min(1.f,in.reach)),shut=Go(.42f,.62f,in.reach),knob=in.grip==EHold::Knob ? 1.f : 0.f; const auto& g=PawGrips[int(in.grip)];
      w[0].at=w[0].at+(V{in.at[0][0],in.at[0][1],in.at[0][2]}-w[0].at)*k; w[0].turn=w[0].turn+(V{g.turn[0],g.turn[1],g.turn[2]+46*knob*Go(.5f,.7f,in.reach)}-w[0].turn)*k; Close(w[0],g,shut); if (!shut) w[0].fan=5*k;
      for (int i=0;i<5;++i) w[0].curl[i]-=.16f*k*(1-shut);
    }
    if (torch && !(bare && takes)) w[1].at={16,8,Low};                         // under the picture
    if (in.lamp && !Plays(act,in.who) && (in.body || toy)) Close(w[1],PawGrips[1]); // it is still in that paw

    const float quick=in.hold==EHold::Rung || in.hold==EHold::Claw ? 30.f : act==EPaw::Fright ? 30.f : act!=EPaw::None || in.reach>=0 ? 24.f : tied ? 20.f : 13.f;
    if (in.hold==EHold::Rung) Ease(clasp,1,2.2f,dt); else clasp=0;             // once it has the rung it stays on it, however fast he climbs
    for (int s=0;s<2;++s) {
      if (!tied) w[s].at.x*=ahead;
      const float pull=s && bare ? std::max(24.f,quick) : quick; rate[s]=std::min(pull,Ease(rate[s],pull,8,dt)); // it takes hold little by little
      paw[s][0].Step(w[s].at,dt,rate[s]); if (clasp>0) paw[s][0].at=paw[s][0].at+(w[s].at-paw[s][0].at)*(1-std::exp(-240*clasp*clasp*dt));
      paw[s][1].Step(w[s].turn,dt,rate[s]);
      paw[s][2].Step({w[s].curl[0],w[s].curl[1],w[s].curl[2]},dt,std::max(26.f,rate[s])); paw[s][3].Step({w[s].curl[3],w[s].curl[4],w[s].fan*.01f},dt,std::max(26.f,rate[s]));
      const bool own=(act!=EPaw::None && (s ? takes : !Plays(act,in.who))) || (!s && in.reach>=0); // the free arm also counts beside a wall and at his teeth
      Ease(power[s],own ? 1.f : s ? 0.f : std::max(near4,nail),own ? 11.f : 8.f,dt);
      Ease(loose[s],tied && (!s || in.both) ? (in.hold==EHold::Rung ? 0.f : .3f) : act!=EPaw::None && own ? .3f : 1.f-.6f*near4*(s ? 0.f : 1.f),10,dt);
    }
    if (toy && act==EPaw::Own) spin=720*Go(.45f,1.95f,age); else { spin=std::remainder(spin,360.f); Ease(spin,0,14,dt); } // two turns, and a whole turn is where it started

    // What moves them: 0 left, 1 right, 2 the torch, which already swings in Grip.
    const float swing=in.calm ? .3f : 1.f,lag=in.calm ? .35f : 1.f,side=std::sin(in.stride),lift=std::fabs(std::cos(in.stride)),gait=walk*swing*(in.run ? 1.35f : in.crouch ? .6f : 1.f);
    breath+=dt*(1.6f+4*fear+1.2f*hurry); const float air=std::sin(breath)*(.5f+.4f*fear+.35f*hurry)*(in.calm ? .5f : 1.f);
    const float yaw=std::clamp(in.yawRate,-420.f,420.f)*lag,pitch=std::clamp(in.pitchRate,-300.f,300.f)*lag;
    for (int i=0;i<3;++i) {
      const float s=i ? -1.f : 1.f,in4=i==1 ? -1.f : 1.f,part=i<2 ? 1.f : in.run ? .3f : .55f; // arms swing against each other; the torch counts its turns as Grip does
      float push[3]={1.5f*side*s*gait,1.25f*side*gait-yaw*.0125f,(2.3f*lift-1.4f)*gait+air-pitch*.010f};
      float bend[3]={(9*lift-5.5f)*gait+air*2.2f-pitch*.045f,(5*side*gait-yaw*.050f)*in4,-7*side*in4*gait+yaw*.040f*in4};
      for (int k=0;k<3;++k) { Pull(sway[i][k],swayv[i][k],push[k]*part,k==1 ? 12.f : 14.f,.46f,dt); Pull(bent[i][k],bendv[i][k],bend[k]*part,14,.46f,dt); sway[i][k]=std::clamp(sway[i][k],-5.5f,5.5f); bent[i][k]=std::clamp(bent[i][k],-30.f,30.f); }
    }
  }

  void Finish(const FPawsIn& in) {
    out.act=act; out.tuck=tuck.at.z; out.bare=bare; out.hands=!bare && (!in.lamp || paw[1][0].at.z>Low+9); out.toy=toy && (bare || in.body); out.spin=spin;
    for (int k=0;k<3;++k) { out.lamp[k]=sway[2][k]; out.lean[k]=bent[2][k]; }
    for (int s=0;s<2;++s) {
      auto& p=out.paw[s]; const V at=paw[s][0].at,turn=paw[s][1].at,a=paw[s][2].at,b=paw[s][3].at; out.power[s]=power[s];
      const float shake=in.calm ? 0.f : scared*scared*loose[s],quake[3]={.12f*std::sin(clock*59+s),.24f*(std::sin(clock*73+2*s)+.5f*std::sin(clock*41)),.22f*(std::sin(clock*67+2+s)+.5f*std::sin(clock*47))}; // fast and uneven, past the springs or they would eat it
      const float base[3]={at.x,at.y,at.z},angle[3]={turn.x,turn.y,turn.z},c[5]={a.x,a.y,a.z,b.x,b.y};
      for (int k=0;k<3;++k) { p.pos[k]=base[k]+sway[s][k]*loose[s]+shake*quake[k]; p.rot[k]=angle[k]+bent[s][k]*loose[s]+shake*4*quake[k]; }
      for (int i=0;i<5;++i) p.curl[i]=std::clamp(c[i],-.2f,1.f);
      p.fan=b.z*100;
      if (in.body) continue;
      if (!s) p.pos[1]=std::max(p.pos[1],2.5f-wide);          // not into the wall it leans on
      V along,palm; Axes(s,p.rot,along,palm); const float tip=std::min({0.f,along.x*11,along.x*6+palm.x*4}); // the whole hand stays on the far side of the lens
      p.pos[0]=std::max(p.pos[0],in.lens+2-tip); p.pos[2]-=1.3f*power[s]*std::max(0.f,in.lens+4.5f-p.pos[0]); // a small one's sleeve must not be cut open by the lens
    }
  }

  Limbs::FSpring paw[2][4],tuck;                 // place, turn, two rows of fingers
  float sway[3][3]={},swayv[3][3]={},bent[3][3]={},bendv[3][3]={},rate[2]={13,13},power[2]={0,0},loose[2]={1,1};
  float clock=0,breath=0,was=0,age=0,still=0,hurry=0,turning=0,scared=0,nail=0,near4=0,wide=60,clasp=0,spin=0;
  EPaw act=EPaw::None; int last=0; unsigned dice;
  bool flying=false,biting=false,bare=false,toy=false,hasty=false;
};
}
