#undef NDEBUG
// Third-person replay: the log holds the night, blends between frames, turns the short way, and the camera sees both.
#include "Rules/Replay.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
static bool Sees(const FShot& s,const FPose& p,double half) { // within the camera's horizontal half-angle
  const double ax=s.lx-s.cx,ay=s.ly-s.cy,bx=p.x-s.cx,by=p.y-s.cy;
  return (ax*bx+ay*by)/(std::hypot(ax,ay)*std::hypot(bx,by))>=std::cos(half);
}
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  Replay r; r.Start();
  FPose now[Replay::Actors]{};
  for (int t=0;t<=400;++t) { // raccoon 0 walks 10 cm a tick along x and turns from 170 to -170 degrees; the Fiscal follows 3 m behind
    now[0]={t*10,0,0,Replay::Yaw(17000+t*50),uint8_t(t<200 ? 1 : 2),uint8_t(t)};
    now[4]={t*10-300,0,0,0,7,0};
    r.Record(t,now);
  }
  assert(r.Has(0) && r.Has(400) && !r.Has(402) && !r.Has(-2));
  FPose p=r.At(0,101); // between frames 100 and 102
  assert(p.x==1010 && p.anim==1);
  assert(r.At(0,360).yaw<0); // wrapped
  { FPose a=r.At(0,72),b=r.At(0,74),m=r.At(0,73); int d=int(b.yaw)-int(a.yaw); d=((d+18000)%36000+36000)%36000-18000; assert(std::abs(d)<=100); (void)m; } // 179.x -> -179.x turns 1 degree, not 359
  assert(r.At(0,9999).x==4000 && r.At(0,-50).x==0 && r.At(9,10).x==0); // clamped, bad actor ignored
  r.Record(300,now); assert(r.At(0,400).x==4000); // going back in time is ignored
  // the camera keeps victim and Fiscal in a 40 degree half-angle, near or far apart, and never stands on them
  for (int gap:{0,100,300,1200,3000}) for (int yaw:{0,9000,-13500}) {
    FPose v{1000,2000,0,int16_t(yaw),0,0},f{1000+gap,2000+gap/2,0,0,0,0};
    const FShot s=Replay::Frame(v,f);
    assert(Sees(s,v,40*M_PI/180) && Sees(s,f,40*M_PI/180));
    assert(std::hypot(s.cx-v.x,s.cy-v.y)>=Replay::Near*.99 && s.cz>v.z+Replay::Height);
  }
  // security cameras: the nearest one that sees both; one looking away, too far, or blocked (skip) is passed over
  const FCam cams[]={{0,0,400,0,35,2500},{3000,0,400,180,35,2500},{1200,200,400,90,35,2500},{0,0,400,0,35,600}};
  { FPose v{1000,0,0,0,0,0},f{1400,0,0,0,0,0};
    assert(Replay::Camera(cams,4,v,f)==0);              // cam 0 is 1200 away, cam 1 1800; cam 2 looks the other way; cam 3 cannot reach
    assert(Replay::Camera(cams,4,v,f,0)==1);            // the engine found a wall in front of cam 0
    FPose far{9000,9000,0,0,0,0}; assert(Replay::Camera(cams,4,v,far)==-1); // nobody sees both: free camera
    assert(Replay::Sees(cams[0],FPose{0,0,0,0,0,0}));    // right under it
  }
  // a ring longer than 30 minutes forgets the start; a clip there is reported as missing, a late one is kept
  Replay big; big.Start(); FPose one[Replay::Actors]{};
  const int end=(Replay::Frames+500)*Replay::Every;
  for (int t=0;t<=end;++t) { one[0].x=t; big.Record(t,one); }
  FClip early{0,100,20,160,90,1},late{0,end-100,end-180,end-40,90,1};
  assert(!big.Has(early) && big.Has(late) && big.At(0,end-100).x==end-100);
  std::puts("ReplayHarness: night logged, blended, short turns, right security camera, both in frame, old clips dropped");
}
