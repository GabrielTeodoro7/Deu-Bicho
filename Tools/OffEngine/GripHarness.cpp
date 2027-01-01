#include "Rules/Grip.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
static FGripOut run(Grip& g,FGripIn in,float seconds,float fps,float* most=nullptr) {
  FGripOut o; in.dt=1/fps;
  for (int i=0;i<int(seconds*fps+.5f);++i) { in.stride+=in.speed/31*in.dt; o=g.Tick(in); for (int k=0;k<3;++k) { assert(std::isfinite(o.pos[k]) && std::isfinite(o.rot[k])); if (most) most[k]=std::max(most[k],std::fabs(o.rot[k])); } }
  return o;
}
int main() {
  FGripIn still; still.on=true;
  { // comes up from below, settles, and the click is late by the travel of the button
    Grip g; FGripIn in=still; in.dt=1/60.f; bool click=false; float at=0; int clicks=0;
    for (int i=0;i<60;++i) { const auto o=g.Tick(in); if (o.click) { ++clicks; if (!click) at=i/60.f; click=true; } if (!click) assert(o.light==0); }
    assert(clicks==1 && at>.05f && at<.13f && g.Lit());
    const auto o=run(g,still,3,60); assert(std::fabs(o.pos[2])<1 && std::fabs(o.pos[0])<1 && o.light==1 && o.thumb==0);
    in.on=false; clicks=0; for (int i=0;i<60;++i) { const auto q=g.Tick(in); clicks+=q.click; } assert(clicks==1 && !g.Lit());
    in.on=true; g.Tick(in); in.on=false; g.Tick(in); in.on=true; for (int i=0;i<60;++i) g.Tick(in); assert(g.Lit()); // a hand faster than the thumb still ends where it asked
  }
  { // the same turn at 30 and at 144 frames
    float far=0;
    for (const float turn : {90.f,-300.f}) { Grip a,b; FGripIn in=still; run(a,in,2,30); run(b,in,2,144); in.yawRate=turn; const auto x=run(a,in,.5f,30), y=run(b,in,.5f,144); for (int k=0;k<3;++k) far=std::max(far,std::fabs(x.rot[k]-y.rot[k])); }
    std::printf("30 against 144 fps: at most %.2f degrees apart\n",far); assert(far<.8f);
  }
  { // it trails the eyes, swings past and comes to rest
    Grip g; FGripIn in=still; run(g,in,2,60); in.yawRate=250; const float trail=run(g,in,.4f,60).rot[1]; in.yawRate=0; float past=0; in.dt=1/60.f;
    for (int i=0;i<40;++i) past=std::max(past,g.Tick(in).rot[1]);
    const float rest=std::fabs(run(g,in,1.5f,60).rot[1]); std::printf("turning at 250 deg/s: %.1f behind, %.1f past, %.2f at rest\n",trail,past,rest);
    assert(trail<-3 && trail>-12 && past>.2f && past<4 && rest<.1f);
  }
  { // walking, running, crouching, fear and calm: more, most, less, a shiver, hardly
    const auto most=[&](FGripIn in) { Grip g; run(g,in,2,60); float m[3]={0,0,0}; run(g,in,4,60,m); return m[0]+m[1]; };
    FGripIn walk=still, sprint=still, low=still, afraid=still, calm; walk.speed=150; sprint.speed=330; sprint.run=true; low.speed=75; low.crouch=true; afraid.fear=1; calm=sprint; calm.calm=true;
    const float a=most(still),b=most(walk),c=most(sprint),d=most(low),e=most(afraid),f=most(calm); std::printf("swing: still %.1f, walking %.1f, running %.1f, crouching %.1f, afraid %.1f, running with the calm camera %.1f\n",a,b,c,d,e,f);
    assert(a<b && b<c && d<b && e>a*2 && f<c && c<24);
  }
  { // a shelf at his nose: back and up, but the light still goes where he looks
    Grip g; FGripIn in=still; in.room=0; const auto o=run(g,in,2,60); assert(o.pos[0]<-6 && o.rot[0]>25 && std::fabs(o.beam[0])<2);
  }
  { // both paws busy: out of the picture, and back
    Grip g; FGripIn in=still; run(g,in,2,60); in.away=true; assert(run(g,in,.6f,60).gone); in.away=false; const auto o=run(g,in,1.2f,60); assert(!o.gone && std::fabs(o.pos[2])<1.5f);
  }
  { // blows, falls and a frozen machine never throw it away for good
    Grip g(9); FGripIn in=still; in.dt=.05f; for (int i=0;i<400;++i) { g.Hit(1.5f,i%2 ? 1.f : -1.f); in.air=i%3==0; in.yawRate=i%2 ? 9000.f : -9000.f; in.dt=i%7 ? .05f : 5; const auto o=g.Tick(in); for (int k=0;k<3;++k) assert(std::isfinite(o.pos[k]) && std::fabs(o.pos[k])<45 && std::fabs(o.rot[k])<90); }
    const auto o=run(g,still,3,60); assert(std::fabs(o.pos[0])<1 && std::fabs(o.rot[2])<1.5f);
  }
  { // the faults: rare, not on a beat, never the same twice running, never a flash for who asked for none
    int faults=0, knocks=0; float least=1e9f, longest=0, dark=0, all=0;
    for (unsigned seed=1;seed<=40;++seed) {
      Grip g(seed); FGripIn in=still; in.dt=1/30.f; bool was=false; float last=-1;
      for (int i=0;i<30*900;++i) { const auto o=g.Tick(in); const float t=i/30.f; if (i<10) continue; const bool bad=o.light<1; all+=in.dt; dark+=bad*in.dt; knocks+=o.knock; if (bad && !was && (last<0 || t-last>5)) { if (last>=0) { least=std::min(least,t-last); longest=std::max(longest,t-last); } last=t; ++faults; } was=bad; }
    }
    std::printf("faults: %d in 10 h of light, %.0f to %.0f s apart, %d knocks, %.1f%% of the time\n",faults,least,longest,knocks,100*dark/all);
    assert(least>=Grip::Quiet && longest>least*2 && knocks>20 && dark/all<.03f);
    Grip g(3); FGripIn in=still; in.fewFlashes=true; in.dt=1/60.f; float before=1; for (int i=0;i<60*1200;++i) { const auto o=g.Tick(in); if (i>20) assert(std::fabs(o.light-before)<.12f); before=o.light; }
  }
  std::puts("grip ok");
}
