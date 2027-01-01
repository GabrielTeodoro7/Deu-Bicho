#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "Rules/Recap.h"

// End of the night (asked 29/12): the crew watches the store's security cameras, the best, funniest and scariest
// moments of the night (Recap::Reel). During the night the engine writes where every raccoon and the Fiscal stood,
// which way they faced and which animation played; at the end each clip is played back from that log through the
// ceiling camera that sees both the raccoon and what got him. With no camera in reach, a free camera beside them.
// Ticks are 0.05 s, as in Recap; one pose every 2 ticks (10 per second) is enough to look smooth after blending.
namespace deubicho {
struct FPose { int32_t x=0,y=0,z=0; int16_t yaw=0; uint8_t anim=0,phase=0; }; // cm; yaw in hundredths of a degree; phase 0..255 of the animation loop
struct FShot { double cx,cy,cz,lx,ly,lz; };                                        // camera at c, looking at l, in cm
struct FCam { double x,y,z,yaw,half,reach; };                                     // a security camera on the ceiling: degrees, half the view, cm it can make out

struct Replay {
  static constexpr int Actors=8,Every=2,Minutes=30;                 // 4 raccoons, the Fiscal, 3 monsters
  static constexpr int Frames=Minutes*60*20/Every;                    // shortcut: a fixed 30 min ring, older poses are lost; record only around frights if memory ever matters
  static constexpr double Near=350,Height=260;                       // the free camera backs off as the two move apart

  void Start() { log.assign(size_t(Frames)*Actors,FPose{}); first=0; frames=0; }
  // Call every tick; only every second tick is kept.
  void Record(int tick,const FPose (&now)[Actors]) {
    if (tick<0 || tick%Every || log.empty()) return;
    const int f=tick/Every;
    if (frames && f<=last) return;                                    // never go back in time
    if (!frames) first=f;
    std::copy(now,now+Actors,&log[size_t(f%Frames)*Actors]);
    last=f; frames=std::min(Frames,last-first+1);
  }
  bool Has(int tick) const { const int f=tick/Every; return frames && f>=last-frames+1 && f<=last; }
  bool Has(const FClip& c) const { return Has(c.from) && Has(c.to); }
  // The pose of one actor at any tick inside the log: position and facing blended, animation from the earlier frame.
  FPose At(int actor,int tick) const {
    if (!frames || actor<0 || actor>=Actors) return {};
    tick=std::clamp(tick,(last-frames+1)*Every,last*Every);
    const int f=tick/Every; const double t=double(tick%Every)/Every;
    const FPose& a=Frame(f,actor); const FPose& b=Frame(std::min(f+1,last),actor);
    FPose p=a;
    p.x=int32_t(std::lround(a.x+(b.x-a.x)*t)); p.y=int32_t(std::lround(a.y+(b.y-a.y)*t)); p.z=int32_t(std::lround(a.z+(b.z-a.z)*t));
    int d=int(b.yaw)-int(a.yaw); d=((d+18000)%36000+36000)%36000-18000; // shortest way round
    p.yaw=Yaw(a.yaw+d*t);
    return p;
  }
  static int16_t Yaw(double centi) { double v=std::fmod(centi,36000.); if (v>=18000) v-=36000; if (v<-18000) v+=36000; return int16_t(std::lround(v)); } // yaw in hundredths of a degree, -180..180
  // Third person: beside the line from victim to threat, far enough to fit both, a little above.
  static FShot Frame(const FPose& victim,const FPose& threat) {
    const double mx=(victim.x+threat.x)*.5,my=(victim.y+threat.y)*.5,mz=(victim.z+threat.z)*.5+90;
    double dx=threat.x-victim.x,dy=threat.y-victim.y; const double gap=std::hypot(dx,dy);
    if (gap<1) { const double r=victim.yaw*M_PI/18000; dx=std::cos(r); dy=std::sin(r); } else { dx/=gap; dy/=gap; }
    const double back=std::max(Near,gap*.75);                          // half the gap at .75 of it: about 34 degrees each side
    return {mx-dy*back,my+dx*back,mz+Height,mx,my,mz};                 // side-on: both stay in view
  }
  // The nearest security camera that has both in its view and reach; -1 if none. The engine still traces for walls
  // and asks again without that camera if one is in the way.
  static int Camera(const FCam* cams,int n,const FPose& victim,const FPose& threat,int skip=-1) {
    int best=-1; double bestDist=0;
    for (int i=0;i<n;++i) {
      if (i==skip || !Sees(cams[i],victim) || !Sees(cams[i],threat)) continue;
      const double d=std::hypot(cams[i].x-(victim.x+threat.x)*.5,cams[i].y-(victim.y+threat.y)*.5);
      if (best<0 || d<bestDist) { best=i; bestDist=d; }
    }
    return best;
  }
  static bool Sees(const FCam& c,const FPose& p) {
    const double dx=p.x-c.x,dy=p.y-c.y,dist=std::hypot(dx,dy);
    if (std::hypot(dist,c.z-p.z)>c.reach) return false;
    if (dist<1) return true;                                           // right under it
    double off=std::atan2(dy,dx)*180/M_PI-c.yaw; off=std::fmod(off+540,360)-180;
    return std::abs(off)<=c.half;
  }
private:
  const FPose& Frame(int f,int actor) const { return log[size_t(f%Frames)*Actors+actor]; }
  std::vector<FPose> log;
  int first=0,last=0,frames=0;
};
} // namespace deubicho
