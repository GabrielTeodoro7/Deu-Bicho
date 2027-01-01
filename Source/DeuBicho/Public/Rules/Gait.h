#pragma once
#include "Rules/Limbs.h"
// Steps. A foot on the floor stays where it landed, whatever the body does, and the body goes over it: that is where the weight comes from.
// Centimetres and seconds. Inputs in the world (yaw in radians, turning right is +, as in the engine), outputs in the model: +X his left, +Y ahead, angles in degrees around those axes.
// Tools/OffEngine/GaitHarness.cpp runs it; Art/guaxinim/passo.py draws it on the real models.
namespace deubicho { namespace Gait {
using Limbs::V;
inline constexpr float Pi=3.14159265f;
inline float Clamp(float a,float lo,float hi) { return std::min(hi,std::max(lo,a)); }
inline float Mix(float a,float b,float k) { return a+(b-a)*k; }
inline float Wrap(float a) { return a-2*Pi*std::floor((a+Pi)/(2*Pi)); }
inline float Toward(float a,float to,float rate,float dt) { return to+(a-to)*std::exp(-rate*dt); }

// Four ways of getting about. 1 is an ordinary raccoon.
struct FStyle { float beat,wide,bounce,sway,twist,lean,swing,open,lift,low,nerves,toe; };
inline constexpr FStyle Styles[4]={
  {1.00f, 0.0f,1.00f,1.0f,1.25f, 1.0f,1.10f, 9,1.00f,0.0f,.6f, 9}, // Bandit: the leader, shoulders first
  {1.14f, 2.6f,1.25f,2.0f, .75f,  .5f, .70f,22, .70f,0.6f,.5f,16}, // Chonky: from one leg to the other, the belly follows
  {1.10f,-2.2f, .45f, .5f, .90f, 1.7f, .65f, 3, .85f,2.6f,.8f, 3}, // Sneaky: long, low and level, like walking on glass
  { .90f,-0.6f,1.30f, .7f,1.05f,  .8f,1.25f,14,1.25f,0.0f,1.6f, 6}, // Sparky: quick, on his toes, never quite still
};

struct FIn {
  float dt=0; V at; float yaw=0,scale=1; V speed; // at: between his feet
  bool low=false;                                  // crouched
  float talk=0,heed=0,toward=0;                    // he is saying something; somebody is, or listens; and where that one is, radians to his left
  float fear=0,tired=0,hurt=0,lamp=0,threat=0,close=0; // threat: where it is, radians to his left of straight ahead; close 0 to 1
};
struct FOut {
  V ankle[2]; float foot[2]={},turn[2]={};         // heel up is +
  V hips; float hip[3]={},spine[3]={},chest[3]={},head[3]={}; // turn, side, nod: around Z, Y and X
  float arm[2][4]={},shrug=0;                      // forward, out, elbow, and the forearm across the chest
  float tail=0,lift=0;
  bool step[2]={};                                 // it landed now
  bool grab=false; V hand[2]; float knee=.18f;     // on a ladder the wrists have a place to be, and the knees go out
  bool hang=false;                                 // the bar of a cart: the body goes up to it if the arms are too short, see Rules/Trolley.h
};

struct FGait {
  static constexpr float Hip=33.75f,HipX=10.1f,Ankle=6.75f,Leg=27.2f,Toe=9.5f,Heel=3,Back=-1.4f,Home=13.f;
  static constexpr float Stance=34;                // cm of floor a foot covers under him: as far as these legs reach
  struct FFoot { V at,from; float yaw=0,yawFrom=0,yawGoal=0,k=1,lift=0,pitch=0,off=0,off2=0,rest=1; bool down=true,hurry=false; V goal; } foot[2]; // off: the phase it left at
  float phase=0,hipYaw=0,clock=0,low=0,go=0,duty=.6f,trip=0;
  int style=0;
  FOut out;

  void Reset(const FIn& in) {
    was=in.at; yawWas=in.yaw; hipYaw=in.yaw; ready=true; moving=turning=false; push=V{}; speed=V{}; phase=0; trip=0; low=in.low; drop.set=false;
    for (int s=0;s<2;++s) { foot[s]=FFoot{}; foot[s].at=foot[s].from=Spot(in,s,in.yaw,0); foot[s].yaw=foot[s].yawFrom=in.yaw+Side(s)*-Styles[style].toe*Pi/180; }
  }
  void Trip() { trip=1; }                          // he slipped, or ran into something
  void Land(float hard) { drop.speed.z-=hard; }    // cm/s the hips are still carrying

  // Up a ladder with its rungs 'away' cm from the middle of him, 'up' cm over its foot. Paw and opposite foot together, each on a rung while the body goes past it.
  static constexpr float Rung=30;
  const FOut& Climb(int who,const FIn& in,float up,float away) {
    style=who&3;
    const float dt=std::min(in.dt,.05f),beat=2*Rung,held=std::min(.48f,30*in.scale/beat); clock+=dt; ready=false;
    const float busy=Clamp(std::abs(in.speed.z)/60,0,1); go=Toward(go,busy,10,dt);
    out.grab=true; out.hang=false; out.knee=1.1f; out.step[0]=out.step[1]=false;
    const float wall=away/in.scale,near4=wall-26-2.5f*std::max(0.f,Styles[style].wide),turn=2*Pi*up/beat;
    out.hips={1.6f*std::sin(turn)*go,near4,-7.5f+.8f*std::cos(2*turn)*go};
    out.hip[0]=5*std::sin(turn)*go; out.hip[1]=-5*std::sin(turn)*go; out.hip[2]=-7;
    out.spine[0]=-out.hip[0]*.6f; out.spine[1]=6*std::sin(turn)*go; out.spine[2]=4; out.chest[0]=-out.hip[0]; out.chest[1]=4*std::sin(turn)*go; out.chest[2]=-3;
    out.head[0]=0; out.head[1]=-out.chest[1]; out.head[2]=in.speed.z<-20 ? -16 : 15; // he looks where he is going
    out.shrug=1.5f; out.tail=8*std::sin(turn-.8f)*go+4*std::sin(clock*1.6f)*(1-go); out.lift=-14;
    for (int s=0;s<2;++s) {
      const auto place=[&](float base,float half,float& lift) { // a rung near base, in the world, seen from him
        const float ph=up/beat+half,n=std::floor(ph),u=ph-n; float at4=base+held*beat*.5f/in.scale; // at the start of its hold
        const float gone=held*beat/in.scale; lift=0;
        if (u<held) return at4-gone*u/held;
        const float k=(u-held)/(1-held),e=k*k*(3-2*k); lift=std::sin(Pi*k); return at4-gone*(1-e);
      };
      float off=0; const float foot4=place(5,s ? .5f : 0.f,off);
      out.ankle[s]={Side(s)*(12.5f+Styles[style].wide),wall-9-4*off,foot4+Ankle}; out.foot[s]=-6+14*off; out.turn[s]=-Side(s)*24;
      const float hand4=place(70,s ? 0.f : .5f,off);
      out.hand[s]={Side(s)*14.f,wall-3-5*off,hand4}; out.arm[s][0]=70; out.arm[s][1]=8; out.arm[s][2]=50; out.arm[s][3]=0;
    }
    return out;
  }
  // The little one at a run covers 22 cm in a frame at 30 a second: small bites, or his feet land late.
  const FOut& Step(int who,const FIn& in) {
    const int bites=ready ? std::max(1,std::min(6,int(std::ceil(in.dt*120-.01f)))) : 1; FIn part=in; const V from=was; const float face=yawWas; bool landed[2]={};
    if (Limbs::Long(in.at-from)>150) return Bite(who,in);
    for (int i=1;i<=bites;++i) {
      const float k=float(i)/bites; part.dt=std::min(in.dt,.05f)/bites; part.at=from+(in.at-from)*k; part.yaw=face+Wrap(in.yaw-face)*k; if (i==bites) { part.at=in.at; part.yaw=in.yaw; }
      Bite(who,part); landed[0]|=out.step[0]; landed[1]|=out.step[1];
    }
    out.step[0]=landed[0]; out.step[1]=landed[1];
    return out;
  }
  const FOut& Bite(int who,const FIn& in) {
    style=who&3;
    const FStyle& Y=Styles[style];
    const float dt=std::min(in.dt,.05f);
    if (!ready || Limbs::Long(in.at-was)>150) Reset(in);
    out.step[0]=out.step[1]=false; out.grab=out.hang=false; out.knee=.18f;
    if (dt<=0) return out;
    clock+=dt;
    // What the body feels: speed as it is, acceleration through the muscles.
    const V flat{in.speed.x,in.speed.y,0},pull=(flat-speed)*(1/dt);
    speed=flat;
    push=push+(pull-push)*(1-std::exp(-9*dt));
    const float fast=Limbs::Long(flat)/in.scale,turned=Clamp(Wrap(in.yaw-yawWas)/dt,-9.f,9.f);
    spin=Toward(spin,turned,10,dt); was=in.at; yawWas=in.yaw;
    low=Toward(low,in.low ? 1.f : 0.f,9,dt);
    trip=std::max(0.f,trip-dt/.85f);
    const float fear=Clamp(in.fear,0,1),tired=Clamp(in.tired,0,1),hurt=Clamp(in.hurt,0,1);
    const bool go4=fast>(moving ? 9.f : 16.f);
    go=Toward(go,go4 ? 1.f : 0.f,go4 ? 14.f : 7.f,dt);

    // The hips point where he goes; the shoulders and the eyes keep looking where he looks.
    float aim=in.yaw,way=0,across=0; bool back=false;
    if (go4) {
      way=Wrap(std::atan2(flat.y,flat.x)-in.yaw);
      const float fold=std::abs(way)>1.9f ? Wrap(way+Pi) : way; // backwards the hips do not turn round
      aim=in.yaw+Clamp(fold*.8f,-1,1); back=std::abs(way)>1.9f; across=std::abs(std::sin(Wrap((std::abs(way)>1.9f ? way+Pi : way)-(hipYaw-in.yaw)))); turning=false;
    } else {
      const float off=Wrap(in.yaw-hipYaw);
      if (std::abs(off)>.75f) turning=true;
      if (std::abs(off)<.06f) turning=false;
      if (!turning) aim=hipYaw;
    }
    hipYaw+=Clamp(Wrap(aim-hipYaw)*(1-std::exp(-(go4 ? 11 : 6.5f)*dt)),-6*dt,6*dt);
    hipYaw=in.yaw+Clamp(Wrap(hipYaw-in.yaw),-1.15f,1.15f);

    // The beat. Shorter legs, or more speed, and the steps come quicker, never as fast as the speed grows: past a point he flies between them.
    const float beat=Y.beat*(1+.10f*tired)*(1-.10f*fear)*(1-.18f*trip);
    const float cycle=Clamp(.62f-.0021f*std::min(fast,110.f)-.00044f*Clamp(fast-110,0,600),.2f,.62f)*beat;
    const float under=std::min(Stance*(1-.12f*low)*(1-.4f*across)*(back ? .78f : 1.f),fast*cycle*.64f);
    duty=fast>1 ? Clamp(under/(fast*cycle),.18f,.64f) : .64f;
    if (go4 && !moving && go<.25f) { // off with the foot that is further behind
      const V d=Limbs::Unit(flat); const bool e=Limbs::Dot(foot[0].at-foot[1].at,d)<=0;
      phase=e ? duty : duty+.5f;
      if (!foot[0].down) phase=duty+foot[0].k*(1-duty); else if (!foot[1].down) phase=duty+foot[1].k*(1-duty)+.5f;
      for (auto& f:foot) f.off=duty;
    }
    moving=go4;
    if (go4) phase+=dt/cycle;
    phase-=std::floor(phase);

    const float cf=std::cos(in.yaw),sf=std::sin(in.yaw);
    const auto local=[&](V w) { return V{(w.x*sf-w.y*cf)/in.scale,(w.x*cf+w.y*sf)/in.scale,0}; };
    for (int s=0;s<2;++s) {
      FFoot& f=foot[s];
      const float ph=phase+(s ? .5f : 0.f)-std::floor(phase+(s ? .5f : 0.f));
      const float toe=hipYaw-Side(s)*(Y.toe+4*low)*Pi/180;
      bool land=false;
      if (go4) {
        const float limp=hurt*(s ? -.10f : .05f),share=Clamp(duty+limp,.15f,.75f);
        if (f.down) {
          const V o=local(f.at-in.at); const float far=std::sqrt(o.x*o.x+o.y*o.y);
          if (far>Stance*.8f && f.rest>.03f && ph<share) { f.down=false; f.hurry=true; f.from=f.at; f.yawFrom=f.yaw; f.k=0; f.off=ph; f.lift=f.pitch; } // he turned back on himself: a quick one to catch up
          else if (ph>=share && ph<.88f) { f.down=false; f.hurry=false; f.from=f.at; f.yawFrom=f.yaw; f.k=0; f.off=ph; f.lift=f.pitch; }
          else f.pitch=Roll(ph/share,fast,back);
        } else if (f.hurry) { f.k+=dt/.13f; land=f.k>=1; }
        else if (ph<share && ph<f.off) land=true;
        else f.k=std::max(f.k,Clamp((ph-f.off)/(1-f.off),0,1));
        if (!f.down) {
          const float left=f.hurry ? (1-f.k)*.13f : (1-f.k)*(1-f.off)*cycle;
          V to=Spot(in,s,hipYaw,fast)+flat*(left+(f.hurry ? std::max(0.f,share-ph-left/cycle)*.5f : duty*.43f)*cycle); to.z=in.at.z;
          f.goal=to; f.yawGoal=toe;
        }
      } else {
        const V home=Spot(in,s,hipYaw,0);
        if (f.down) {
          f.pitch=Toward(f.pitch,0,16,dt);
          const float off=Limbs::Long(V{home.x-f.at.x,home.y-f.at.y,0})/in.scale,bent=std::abs(Wrap(toe-f.yaw));
          const FFoot& o=foot[1-s];
          if (o.down && o.rest>.05f && (off>4.5f || bent>.42f) && (off>=o.off2 || bent>.42f)) { f.down=false; f.from=f.at; f.yawFrom=f.yaw; f.k=0; f.lift=f.pitch; }
          f.off2=off;
        } else {
          f.k+=dt/Mix(.24f,.17f,fear);
          f.goal=home; f.yawGoal=toe;
          land=f.k>=1;
        }
      }
      if (!f.down) {
        const float k=Clamp(land ? 1.f : f.k,0,1),e=k*k*(3-2*k),high=std::sin(Pi*std::pow(k,.8f));
        f.at=f.from+(f.goal-f.from)*e;
        f.at.z+=high*in.scale*Y.lift*(go4 ? Mix(2.6f,6.0f,Limbs::Step01(90,480,fast)) : 2.4f)*(1-.25f*tired);
        f.yaw=f.yawFrom+Wrap(f.yawGoal-f.yawFrom)*e;
        const float kick=back ? 6.f : go4 ? Mix(14,46,Limbs::Step01(90,450,fast)) : 8.f,ahead=Roll(0,fast,back);
        f.pitch=k<.3f ? Mix(f.lift,std::max(f.lift,kick),k/.3f) : Mix(std::max(f.lift,kick),go4 ? ahead : 0.f,Limbs::Step01(.3f,.95f,k));
      }
      if (land) { f.down=true; f.at=f.goal; f.yaw=f.yawGoal; f.k=1; f.rest=0; f.pitch=go4 ? Roll(0,fast,back) : 0; out.step[s]=true; }
      if (f.down) f.rest+=dt;
    }

    // ---- over the feet
    const float run=Limbs::Step01(130,420,fast),jog=Limbs::Step01(120,190,fast),mid=2*Pi*(phase-duty/2),turn=2*Pi*phase;
    const float side=std::cos(mid)*go,twice=std::cos(2*mid)*go;
    const V felt=local(push);
    const float front=Clamp(felt.y/1300,-1.f,1.f),flank=Clamp(felt.x/1300,-1.f,1.f),curve=Clamp(-spin*fast/980,-.5f,.5f);
    // Standing, the weight goes from one leg to the other now and then.
    if ((shift-=dt)<=0) { shift=2.4f+3.4f*Roll01(); lazy=-lazy; }
    rest=Toward(rest,lazy*(1-go)*(1-.7f*fear)*(1-low*.6f),2.2f,dt);
    const float idle=1-go,hop=Limbs::Step01(1.2f,1.6f,Y.nerves)*idle*(1-low)*std::max(0.f,std::sin(clock*8.6f))*Clamp(std::sin(clock*.9f)*2,0,1);
    const float limpDip=hurt*go*std::max(0.f,std::cos(mid+Pi));
    const float stumble=trip>0 ? std::sin(Pi*std::pow(trip,.7f)) : 0;
    V want{0,0,-(.9f+go*Mix(2.2f,3.6f,run)+low*8.6f*(1-.1f*go)+Y.low*(.45f+.55f*go)*(1-low*.7f)+3.8f*fear+2.f*tired+4.5f*stumble)};
    want.x=rest*3.1f+flank*-1.5f; want.y=low*-1.5f+front*-1.2f-fear*std::cos(in.threat)*in.close*2.5f;
    const V base=drop.Step(want,dt,15);
    V hips=base;
    hips.z+=Y.bounce*std::min(1.f,cycle/.33f)*twice*Mix(.55f,-(1.1f+1.0f*run),jog)*(1-.5f*low)-2.6f*limpDip+hop*1.3f+(1-go)*.18f*std::sin(clock*2.1f);
    hips.x+=Y.sway*side*Mix(1.7f,.7f,run)*(1+.4f*tired);
    const float spanX=std::cos(hipYaw-in.yaw);
    // Never further from a foot on the floor than the leg is long: the heel comes up first, then the hips go down to it.
    float reach=0;
    for (int s=0;s<2;++s) {
      FFoot& f=foot[s];
      const V hip{hips.x+Side(s)*HipX*spanX,hips.y+Side(s)*HipX*std::sin(hipYaw-in.yaw),hips.z+Hip};
      if (f.down) while (Limbs::Long(Lift(in,s)-hip)>Leg && f.pitch>=0 && f.pitch<58) f.pitch+=2;
      out.ankle[s]=Lift(in,s); out.foot[s]=f.pitch; out.turn[s]=Wrap(f.yaw-in.yaw)*180/Pi;
      const float dx=out.ankle[s].x-hip.x,dy=out.ankle[s].y-hip.y,d=std::min(Leg*.95f,std::sqrt(dx*dx+dy*dy));
      if (const V d3=out.ankle[s]-hip; !f.down && Limbs::Long(d3)<13) { const float sole=out.ankle[s].z-(f.at.z-in.at.z)/in.scale; out.ankle[s]=hip+Limbs::Unit(d3,{0,0,-1})*13; out.ankle[s].z=std::max(out.ankle[s].z,sole); } // a knee folds this far
      if (f.down) reach=std::max(reach,hip.z-out.ankle[s].z-std::sqrt(Leg*Leg-d*d));
    }
    sink=Toward(sink,std::min(reach,5.f),reach>sink ? 40 : 14,dt);
    hips.z-=sink;
    out.hips=hips;
    const float lean=(go*Mix(2.5f,12.f,run)*Y.lean+3*Y.low*.6f)*std::cos(way)+13*front+low*23+tired*15+30*stumble+fear*(11-17*in.close*std::max(0.f,std::cos(in.threat)));
    const float tilt=Clamp(curve*34+flank*9-fear*in.close*7*std::sin(in.threat),-16.f,16.f); // into the curve, away from it: the top goes to his left
    const float swing=Y.twist*go*std::cos(turn)*Mix(8,11,run),hipTurn=Wrap(hipYaw-in.yaw)*180/Pi;
    const float shake=fear*(.5f+.5f*idle)*std::sin(clock*67)*.8f,air=std::sin(clock*Mix(2.1f,6.4f,std::max(tired,fear*.7f)));
    out.hip[0]=hipTurn+swing; out.hip[1]=tilt*.45f-Y.sway*side*3.2f-rest*3.f+4*limpDip; out.hip[2]=-lean*.34f;
    out.spine[0]=-hipTurn*.3f-swing*.7f; out.spine[1]=tilt*.3f+Y.sway*side*1.7f+rest*1.6f; out.spine[2]=-lean*.33f+1.2f*twice*jog;
    out.chest[0]=-hipTurn*.35f-swing*1.25f+shake; out.chest[1]=tilt*.25f+Y.sway*side*1.9f+rest*1.6f-2*limpDip; out.chest[2]=-lean*.33f+tired*2.5f*air;
    // The head stays level and arrives late.
    if ((look-=dt)<=0) { look=Mix(2.6f,.55f,fear)*(.6f+.8f*Roll01())/Y.nerves; glance=Roll01()<Mix(.35f,.8f,fear) ? (Roll01()*2-1)*Mix(16,38,fear)*std::min(1.f,Y.nerves) : 0; }
    eyes=Toward(eyes,glance*(1-.4f*run),Mix(5,12,fear),dt);
    const float sum0=out.hip[0]+out.spine[0]+out.chest[0],sum1=out.hip[1]+out.spine[1]+out.chest[1],sum2=out.hip[2]+out.spine[2]+out.chest[2];
    nod=Toward(nod,-sum2*.86f-tired*15-fear*2,18,dt);
    out.head[0]=-sum0*.93f+eyes; out.head[1]=-sum1*.8f+rest*2.2f+Y.sway*side*1.1f; out.head[2]=nod-1.3f*twice*Y.bounce*(.5f+run);

    // Arms against the legs, looser the slower he goes.
    const float wild=stumble*std::sin(clock*17);
    for (int s=0;s<2;++s) {
      const float g=Side(s),c=-g*std::cos(turn-.35f)*go,wave=Y.swing*Mix(30,46,run)*(1-.65f*low)*(1-.45f*fear)*(1+.15f*tired);
      const float guard=fear*(1-.55f*run); // paws to the chest
      float inward=48*guard; float fore=c*wave+(c<0 ? 6*run : 0)+8*std::sin(clock*1.3f+s)*idle,open=Y.open+4+5*run+3*air*(1-go)*.4f,elbow=Mix(16,Mix(38,84,run),go)+c*Mix(14,18,run);
      fore=Mix(fore,24+.3f*fore,low); elbow=Mix(elbow,58,low);
      fore=Mix(fore,30+.25f*fore,guard); elbow=Mix(elbow,104,guard); open=Mix(open,2,guard);
      if (!s && hurt>0) { fore=Mix(fore,20,hurt*.8f); elbow=Mix(elbow,96,hurt*.8f); open=Mix(open,0,hurt*.8f); inward=Mix(inward,55,hurt*.8f); } // holding his ribs
      if (s) { fore=Mix(fore,26+.22f*fore,in.lamp); elbow=Mix(elbow,74+3*twice,in.lamp); open=Mix(open,4+(style==1 ? 16 : 0),in.lamp); inward=Mix(inward,8,in.lamp); }
      fore+=stumble*(35+40*g*wild)+front*-10; open+=stumble*46; elbow=Mix(elbow,35,stumble)+shake*2;
      out.arm[s][3]=arms[s][3]=Toward(arms[s][3],inward*(1-stumble),12,dt); out.arm[s][0]=arms[s][0]=Toward(arms[s][0],fore,22,dt); out.arm[s][1]=arms[s][1]=Toward(arms[s][1],open,12,dt); out.arm[s][2]=arms[s][2]=Toward(arms[s][2],elbow,18,dt);
    }
    // Talk. The head beats the words, one paw and then the other draws them, the body turns to who it is for; who listens nods, tilts and shifts.
    if (in.heed>.01f || in.talk>.01f) {
      static constexpr float Big[4]={1.15f,1.f,.55f,1.3f},Quick[4]={7.2f,5.2f,4.4f,10.5f};   // Bandit gives a speech, Chonky explains with his belly, Sneaky wastes nothing, Sparky cannot stop
      const float say=Clamp(in.talk,0,1)*(1-.6f*run)*(1-.5f*fear),calm=Clamp(in.heed,0,1)*(1-.7f*run),hush=std::max(0.f,calm-say),b=Quick[style],big=Big[style];
      const float pulse=std::sin(clock*b),long4=std::sin(clock*b*.37f+1.3f),face=Clamp(Wrap(in.toward),-1.15f,1.15f)*180/Pi*calm;
      const float nodding=hush*std::max(0.f,std::sin(clock*2.3f+style))*std::max(0.f,std::sin(clock*9.f));
      out.head[0]=Mix(out.head[0],face*.72f,calm*.85f)+say*big*7*long4; out.chest[0]+=face*.20f+say*big*6*long4; out.spine[0]+=face*.10f;
      out.head[2]+=say*big*(6*pulse-3)-8*nodding; out.head[1]+=say*big*5*std::sin(clock*b*.5f)+hush*9*std::sin(clock*.8f+style*1.7f);
      out.chest[2]+=say*big*3*long4; out.chest[1]+=hush*3*std::sin(clock*.8f+style);
      for (int s=0;s<2;++s) {
        const float turn4=Limbs::Step01(-.25f,.45f,(s ? -1 : 1)*long4),up=say*big*(.35f+.65f*turn4)*(s ? 1-.85f*in.lamp : 1.f);
        out.arm[s][0]+=up*(26+13*pulse); out.arm[s][1]+=up*(12+10*long4); out.arm[s][2]+=up*(44-20*pulse);
      }
      out.tail+=say*big*13*std::sin(clock*b*.6f)+hush*7*std::sin(clock*2.6f+style); out.lift-=say*big*6;
      hips.z+=say*big*.5f*pulse; hips.x+=hush*1.6f*std::sin(clock*.7f+style); out.hips=hips;
    }
    out.shrug=Toward(out.shrug,2.6f*fear+1.2f*stumble-1.f*tired,8,dt);
    out.tail=-1.6f*swing-tilt*.8f+(style==3 ? 9 : 5)*idle*(1-fear)*std::sin(clock*(style==3 ? 5.2f : 1.7f)); out.lift=-(8*run-10*low-22*fear*(1-run)-6*tired)+2*twice;
    return out;
  }
  // The foot rolls: heel first when he walks, flat when he runs, and the heel leaves before the toes. u: 0 it lands, 1 it leaves.
  static float Roll(float u,float fast,bool back) {
    if (back) return u<.2f ? Mix(15,0,u/.2f) : -13*Limbs::Step01(.6f,1.05f,u); // the other way round
    const float run=Limbs::Step01(130,300,fast),heel=Mix(-13,-3,run),off=Mix(24,42,run)*Clamp(fast/90,0,1);
    return u<.18f ? Mix(heel,0,u/.18f) : u<.5f ? 0 : off*Limbs::Step01(.5f,1.05f,u);
  }
  static float Side(int s) { return s ? -1.f : 1.f; }

private:
  V was,speed,push; float yawWas=0,spin=0,shift=2,lazy=1,rest=0,look=1,glance=0,eyes=0,nod=0,sink=0,arms[2][4]={{0,12,16,0},{0,12,16,0}};
  bool ready=false,moving=false,turning=false; unsigned dice=7;
  Limbs::FSpring drop;
  float Roll01() { dice=dice*1664525u+1013904223u; return float((dice>>8)&0xffff)/65536; }
  V Spot(const FIn& in,int s,float yaw,float fast) const { // under the hip, closer together the faster he goes
    const float x=Side(s)*(Home+Styles[style].wide-4.2f*Limbs::Step01(90,450,fast)+1.5f*low)*in.scale,y=(Back+(fast<1 ? (s ? -2.f : 1.2f) : 0))*in.scale,c=std::cos(yaw),n=std::sin(yaw);
    return {in.at.x+c*y+n*x,in.at.y+n*y-c*x,in.at.z};
  }
  // The ankle over a sole that turns around its toes or its heel, so what touches the floor does not slide.
  V Lift(const FIn& in,int s) const {
    const FFoot& f=foot[s]; const V d=f.at-in.at; const float c=std::cos(in.yaw),n=std::sin(in.yaw),b=std::abs(f.pitch)*Pi/180,h=Ankle;
    const V flat{(d.x*n-d.y*c)/in.scale,(d.x*c+d.y*n)/in.scale,d.z/in.scale};
    const float along=f.pitch>0 ? Toe-Toe*std::cos(b)+h*std::sin(b) : -Heel+Heel*std::cos(b)-h*std::sin(b),up=f.pitch>0 ? Toe*std::sin(b)+h*std::cos(b) : Heel*std::sin(b)+h*std::cos(b);
    const float t=f.yaw-in.yaw; // ahead of the foot, in the body
    return {flat.x-std::sin(t)*along,flat.y+std::cos(t)*along,flat.z+up};
  }
};
} }
