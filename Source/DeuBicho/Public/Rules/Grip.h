#pragma once
#include <algorithm>
#include <cmath>

// The torch in his own hand, for his own eyes: where the fist goes, how it swings and when the light fails. Pure, like the rest of Rules.
// Centimetres from the eyes: forward, right, up. Degrees: pitch, yaw, roll. Nothing here changes the night; the server keeps its own torch.
namespace deubicho {
struct FGripIn {
  float dt=0, speed=0, stride=0;      // cm/s, and the phase of the step the camera bobs with
  float yawRate=0, pitchRate=0;       // degrees/s of the eyes
  float fear=0, room=1;               // 0 to 1: how close he is; how much of the arm's length is free of shelves
  float relief=0;                     // 1 just after he got away, 0 when he has his breath back
  bool run=false, crouch=false, air=false, flat=false, hidden=false; // flat: down on the floor. hidden: in a locker
  bool away=false;                    // both paws are busy, or he is caught: the torch goes down out of the picture
  bool on=false, calm=false, fewFlashes=false;
};
struct FGripOut {
  float pos[3]={0,0,0}, rot[3]={0,0,0}; // on top of the rest pose
  float beam[2]={0,0};                // pitch and yaw the light itself takes from the swing. The tilt at a wall is not in it, or he would light the ceiling
  float thumb=0, button=0;            // degrees down; 0 to 1
  float light=0;                      // 0 to 1, with its faults
  bool click=false, knock=false;      // this frame: the button went down; he slapped it back to life
  bool gone=false;                    // out of the picture: the bare arm may come back
};

class Grip {
public:
  static constexpr float Press=.09f, Release=.30f; // seconds until the button gives, and until the thumb is back
  static constexpr float Quiet=45;                 // seconds between two faults, at the very least
  explicit Grip(unsigned seed=1) : dice(seed*2654435761u|1u) { next=Quiet+60*Roll(); }

  // A blow or a fall: side -1 to 1, from where it came.
  void Hit(float strength,float side) {
    strength=std::clamp(strength,0.f,1.5f); side=std::clamp(side,-1.f,1.f);
    pv[0]-=70*strength; pv[1]-=90*side*strength; pv[2]-=80*strength;
    sv[0]-=260*strength; sv[1]-=300*side*strength; sv[2]+=340*(side>=0 ? 1 : -1)*strength;
  }

  FGripOut Tick(const FGripIn& in) {
    FGripOut out;
    const float dt=std::clamp(std::isfinite(in.dt) ? in.dt : 0.f,0.f,.25f);
    if (in.on!=wanted) { wanted=in.on; pressing=0; }
    // The button: down, click, back up.
    if (pressing>=0) {
      const float was=pressing; pressing+=dt;
      if (was<Press && pressing>=Press) { lit=wanted; out.click=true; sv[0]-=26; }
      if (pressing>=Release) { pressing=-1; if (lit!=wanted) lit=wanted; }
    }
    const float down=pressing<0 ? 0 : pressing<Press ? pressing/Press : std::max(0.f,1-(pressing-Press)/(Release-Press));
    out.thumb=9*down; out.button=down;
    if (in.air!=flying) { flying=in.air; if (!flying) { pv[2]-=in.calm ? 14 : 46; sv[0]-=in.calm ? 20 : 95; } } // lands
    Fault(dt,in,out);

    const float swing=in.calm ? .25f : 1, lag=in.calm ? .4f : 1;
    for (float left=dt;left>1e-6f;left-=Slice) Step(std::min(left,Slice),in,swing,lag);

    for (int i=0;i<3;++i) { out.pos[i]=p[i]+sway[i]; out.rot[i]=r[i]+s[i]; }
    out.beam[0]=std::clamp(s[0]*.55f,-14.f,14.f); out.beam[1]=std::clamp(s[1]*.55f,-14.f,14.f);
    out.gone=in.away && p[2]<-17;
    return out;
  }
  bool Lit() const { return lit; }
  void Fail(int kind) { if (kind>=0 && kind<3) { last=fault=kind; since=0; length=kind==1 ? 2.8f : .8f; } } // testing: 0 stutters, 1 sinks, 2 dies and is slapped

private:
  static constexpr float Slice=1/120.f;
  static void Pull(float& x,float& v,float to,float w,float damp,float dt) { v+=(w*w*(to-x)-2*damp*w*v)*dt; x+=v*dt; }
  float Roll() { dice^=dice<<13; dice^=dice>>17; dice^=dice<<5; return float(dice&0xffffff)/float(0x1000000); }

  void Step(float dt,const FGripIn& in,float swing,float lag) {
    clock+=dt;
    const float walk=std::clamp(in.speed/150,0.f,1.6f)*(in.air ? 0 : 1), fear=std::clamp(in.fear,0.f,1.f), near=1-std::clamp(in.room,0.f,1.f), tired=std::clamp(in.relief,0.f,1.f);
    // Where he holds it.
    float to[3]={0,0,0}, turn[3]={0,0,0};
    if (in.run) { to[0]-=2.5f; to[2]-=1.2f; turn[0]-=5; turn[2]-=4; }
    if (in.crouch) { to[0]-=1.8f; to[2]+=1.2f; turn[2]+=7; }
    if (in.hidden) { to[0]-=5; to[1]-=2; to[2]-=2.5f; turn[0]-=10; turn[1]-=6; }  // held against his chest
    if (in.flat) { to[2]-=2.5f; to[1]+=1.5f; turn[2]+=24; turn[0]+=5; }
    to[0]-=2*fear; to[1]-=1.4f*fear;                                               // close to the body
    to[0]-=8*near; to[2]+=2.2f*near; turn[0]+=34*near; turn[2]-=9*near;            // no torch through a shelf: it comes back and points up
    if (in.away) { to[2]-=24; turn[0]-=32; }
    for (int i=0;i<3;++i) { Pull(p[i],pv[i],to[i],in.away ? 15 : 12,.86f,dt); Pull(r[i],rv[i],turn[i],11,.8f,dt); }

    // What moves it.
    const float side=std::sin(in.stride), lift=std::fabs(std::cos(in.stride)), gait=walk*swing*(in.calm ? 1 : 2.1f)*(in.run ? 1.7f : in.crouch ? .6f : 1);
    breath+=dt*(1.6f+4.2f*fear+3.4f*tired);
    const float air=std::sin(breath)*(.22f+.35f*fear+.75f*tired)*(in.calm ? .4f : 1);
    float push[3]={-.35f*lift*gait,.62f*side*gait,(.75f*lift-.4f)*gait+air};
    float bend[3]={(.9f*lift-.45f)*gait*1.6f+air*1.1f,.95f*side*gait,-1.5f*side*gait};
    const float yaw=std::clamp(in.yawRate,-420.f,420.f), pitch=std::clamp(in.pitchRate,-300.f,300.f); // it arrives after the eyes, and leans into the turn
    bend[1]-=yaw*.024f*lag; bend[2]+=yaw*.020f*lag; bend[0]-=pitch*.020f*lag; push[1]-=yaw*.0050f*lag; push[2]-=pitch*.0045f*lag;
    if (!in.calm) { // the shiver of a small animal: fast, uneven, and only when he is close
      const float f=fear*fear;
      push[1]+=f*.28f*(std::sin(clock*71)+.6f*std::sin(clock*97+1)); push[2]+=f*.24f*(std::sin(clock*83+2)+.5f*std::sin(clock*61));
      bend[0]+=f*1.3f*(std::sin(clock*77+.5f)+.5f*std::sin(clock*53)); bend[1]+=f*1.1f*std::sin(clock*67+3);
    }
    for (int i=0;i<3;++i) { Pull(sway[i],swayv[i],push[i],21,.7f,dt); Pull(s[i],sv[i],bend[i],i==2 ? 13 : 16,.55f,dt); }
    // A blow goes through the same springs, so nothing can leave the picture for good.
    for (int i=0;i<3;++i) { p[i]=std::clamp(p[i],-34.f,14.f); s[i]=std::clamp(s[i],-38.f,38.f); sway[i]=std::clamp(sway[i],-5.f,5.f); }
  }

  // Now and then it fails, never twice the same way running and never on a beat. With few flashes it only fades.
  void Fault(float dt,const FGripIn& in,FGripOut& out) {
    if (!lit) { fault=-1; out.light=0; return; }
    if (fault<0) {
      next-=dt*(1+1.2f*std::clamp(in.fear,0.f,1.f));
      if (next<=0) {
        int kind=int(Roll()*3)%3;
        if (kind==last) kind=(kind+1)%3;
        if (in.fewFlashes) kind=1;
        last=fault=kind; since=0; length=kind==0 ? .5f+.4f*Roll() : kind==1 ? 2.2f+1.4f*Roll() : .8f+.6f*Roll();
      }
    }
    out.light=1;
    if (fault<0) return;
    since+=dt;
    const float t=std::min(1.f,since/length);
    if (fault==0) out.light=std::fmod(t*3.1f+.35f*std::sin(t*9),1.f)<.42f ? .12f : 1;       // stutters
    else if (fault==1) out.light=1-.68f*std::sin(3.14159265f*std::pow(t,.6f));              // sinks to an ember and comes back
    else out.light=t<.08f ? .4f : 0;                                                        // dead
    out.light=std::clamp(out.light,0.f,1.f);
    if (t<1) return;
    if (fault==2) { out.knock=true; pv[2]-=55; pv[0]+=35; sv[0]-=190; sv[2]+=150; }         // so he slaps it
    fault=-1; out.light=1; next=Quiet+110*Roll();
  }

  float p[3]={0,0,-24}, pv[3]={0,0,0}, r[3]={0,0,0}, rv[3]={0,0,0};      // the pose. He starts with it out of the picture and brings it up
  float sway[3]={0,0,0}, swayv[3]={0,0,0}, s[3]={0,0,0}, sv[3]={0,0,0};  // and the swing
  float clock=0, breath=0, pressing=-1, next=0, since=0, length=1;
  int fault=-1, last=-1;
  unsigned dice;
  bool wanted=false, lit=false, flying=false;
};
}
