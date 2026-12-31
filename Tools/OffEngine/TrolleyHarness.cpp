#undef NDEBUG
// The cart: empty it is quick, full it is late, wide and long to stop; two push better than one; a wall costs groceries; and it does the same at 30 and at 144 pictures a second.
#include "Rules/Trolley.h"
#include <cassert>
#include <cstdio>
using namespace deubicho; using namespace deubicho::Trolley;
struct Run { FTrolley t; FIn in; V at; float yaw=0,clock=0; V v; float spin=0;
  Run(float load,int paws,float fps=60) { in.dt=1/fps; in.load=load; in.paws=paws; in.push=1; in.run=true; }
  const FOut& Tick() { // the engine, with nothing in the way
    in.yaw=yaw; in.speed=v; in.spin=spin; const FOut& o=t.Step(in);
    v=o.speed; spin=o.spin; yaw+=spin*in.dt; at=at+v*in.dt; clock+=in.dt;
    assert(std::isfinite(v.x) && std::isfinite(v.y) && std::isfinite(yaw) && Limbs::Long(v)<900 && std::abs(spin)<6);
    assert(o.effort>=0 && o.effort<=1 && o.off>=0 && o.off<=1 && o.noise>=0 && o.noise<=1);
    return o; }
  void For(float s) { for (float n=0;n<s;n+=in.dt) Tick(); }
  float Until(float speed) { while (t.out.along<speed) { Tick(); assert(clock<60); } return clock; }
};
static float Stop(float load,int paws,bool wet,float from=200) { Run r(load,paws); r.v={from,0,0}; r.in.push=0; r.in.brake=true; r.in.wet=wet; r.Tick(); while (r.t.out.along>5) { r.Tick(); assert(r.clock<60); } return r.at.x; }
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  // One raccoon, two raccoons, empty and full.
  float quick[4],top[4]; int n=0;
  for (const float load:{0.f,Heap}) for (const int paws:{1,2}) { Run r(load,paws); quick[n]=r.Until(150); r.For(12); top[n]=r.t.out.along; std::printf("%2.0f kg, %d: 150 cm/s in %.2f s, top %.0f\n",load,paws,quick[n],top[n]); ++n; }
  assert(quick[2]>2*quick[0] && top[0]>1.35f*top[2]);               // full is another cart
  assert(quick[1]<quick[0] && quick[3]<.7f*quick[2] && top[1]>top[0] && top[3]>1.15f*top[2]); // two help, most when it is heavy
  assert(top[0]>Wild && top[2]<Lift);                               // alone he flies and shakes with an empty one, never with a full one
  { Run w(0,1); w.in.run=false; w.For(8); assert(w.t.out.along>150 && w.t.out.along<Touch && w.t.out.off<.01f); }
  // Brakes: longer when full, hopeless in a puddle, none at all while his feet are in the air.
  const float dry=Stop(0,1,false),heavy=Stop(Heap,1,false),wet=Stop(0,1,true); std::printf("brakes from 200: %.0f cm, full %.0f, wet %.0f\n",dry,heavy,wet);
  assert(heavy>1.8f*dry && wet>2*dry && Stop(Heap,2,false)<heavy);
  { Run r(0,1); r.Until(300); r.For(1); assert(r.t.out.off>.9f && r.t.out.lean>20); const float fast=r.t.out.along; r.in.push=0; r.in.brake=true; r.For(.25f); assert(r.t.out.along>fast*.85f); r.For(4); assert(r.t.out.along<5 && r.t.out.off<.01f); }
  // A quarter turn on the move: full it is later and wider. Then it goes straight: past the mark once at most, by little, and no more.
  float took[2],wide[2]; n=0;
  for (const float load:{0.f,Heap}) {
    Run r(load,1); r.in.run=false; r.v={150,0,0}; r.For(2); const float y0=r.at.y,x0=r.at.x,t0=r.clock; r.in.way=Gait::Pi/2; took[n]=0; float over=0; int turns=0; bool past=false;
    for (int i=0;i<600;++i) { r.Tick(); const float e=r.yaw-Gait::Pi/2; if (took[n]<=0 && e>-.1f) { took[n]=r.clock-t0; } over=std::max(over,e); if (std::abs(e)>.01f && (e>0)!=past) { past=e>0; ++turns; } }
    wide[n]=r.at.x-x0; std::printf("%2.0f kg: a quarter turn in %.2f s, %.0f cm wide, %.3f rad past it, %d crossings\n",load,took[n],wide[n],over,turns); (void)y0;
    assert(over<.12f && turns<=2 && std::abs(r.yaw-Gait::Pi/2)<.01f && std::abs(r.t.out.slip)<2); ++n;
  }
  assert(took[1]>1.5f*took[0] && wide[1]>1.3f*wide[0]);
  { float slid[2]; for (int w=0;w<2;++w) { Run r(Heap/2,2); r.For(3); r.in.wet=w; r.in.way=1.2f; slid[w]=0; for (int i=0;i<120;++i) slid[w]=std::max(slid[w],std::abs(r.Tick().slip)); } std::printf("skid in a curve: %.0f dry, %.0f wet\n",slid[0],slid[1]); assert(slid[0]>5 && slid[1]>1.5f*slid[0]); }
  // Wanting to go behind him is pulling: it backs out, straight.
  { Run r(20,1); r.in.way=Gait::Pi; r.For(2); assert(r.t.out.along<-50 && r.t.out.along>-125 && std::abs(r.yaw)<.01f); r.in.stuck=true; r.For(.3f); assert(std::abs(r.t.out.along)<1); r.in.way=0; r.For(1); assert(r.t.out.along>50); }
  // The bent wheel: quiet up to 300, zigzag over it, and never away from where he points.
  { Run r(0,2); r.For(8); float lo=9,hi=-9; int flips=0; float last=0; for (int i=0;i<240;++i) { const float w=r.Tick().wobble; lo=std::min(lo,w); hi=std::max(hi,w); if (w*last<0) ++flips; last=w; } std::printf("shimmy at %.0f: %.2f to %.2f rad/s, %d swings in 4 s\n",r.t.out.along,lo,hi,flips); assert(hi>.2f && lo<-.2f && flips>40 && flips<70 && std::abs(r.yaw)<.1f); assert(Shimmy(299)==0 && Shimmy(420)==1); }
  // Down a slope it runs away with him; up the same one full it hardly goes. Let go on the level it stops by itself.
  { Run d(Heap,1),u(Heap,1); d.in.slope=.12f; u.in.slope=-.12f; d.For(5); u.For(5); assert(d.t.out.along>Lift && u.t.out.along<60); Run f(0,0); f.v={300,0,0}; f.For(15); assert(Limbs::Long(f.v)<1 && f.at.x>400); }
  // A wall: it feels it, bounces, is dazed for a moment, and he can push and back out again. Effort is greatest against something that does not give.
  { Run r(Heap,2); r.For(5); const float hit=r.t.out.along; r.v={-.15f*hit,0,0}; r.Tick(); assert(r.t.out.bump>hit && r.t.out.along<-.2f*hit); r.For(.3f); assert(r.t.out.along<=0); r.v={0,0,0}; r.Tick(); for (int i=0;i<120;++i) { r.v={0,0,0}; r.Tick(); assert(r.t.out.bump==0); } assert(r.t.out.effort>.5f); r.in.way=Gait::Pi; r.For(1); assert(r.t.out.along<-30);
    Run e(0,1),h(Heap,1); e.For(.3f); h.For(.3f); assert(h.t.out.effort>1.2f*e.t.out.effort && h.t.out.lean>e.t.out.lean); }
  { Run r(0,1); r.For(4); r.v=r.v*.78f; r.Tick(); assert(r.t.out.bump>70); r.For(1.5f); assert(r.t.out.along>250); } // a carton is only a carton
  assert(Falls(80,18)==0 && Falls(120,6)==0 && Falls(120,18)==1 && Falls(300,18)==4 && Falls(300,2)==2 && Falls(300,0)==0);
  // The same at any frame rate, and nothing left to swing.
  float far[4],turned[4]; n=0;
  for (const float fps:{30.f,60.f,90.f,144.f}) { Run r(25,1,fps); r.For(2); r.in.way=1; r.For(2); r.in.push=0; r.in.brake=true; r.For(3); far[n]=std::hypot(r.at.x,r.at.y); turned[n]=r.yaw; std::printf("%3.0f fps: %.0f cm, %.3f rad\n",fps,far[n],turned[n]); assert(Limbs::Long(r.v)<1); ++n; }
  for (int i=1;i<4;++i) assert(std::abs(far[i]-far[0])<.04f*far[0] && std::abs(turned[i]-turned[0])<.03f);
  // The cargo leans against the push, less than it can, and comes to rest.
  for (const float fps:{30.f,144.f}) { FSway s; float most=0; for (int i=0;i<int(6*fps);++i) { const float t=i/fps; s.Step(1/fps,{t<1 ? 300*t : t<1.1f ? 300-3000*(t-1) : 0.f,0,0},0); most=std::max(most,std::abs(s.y)); if (t>.2f && t<.3f) assert(s.y<0); } assert(most>4 && most<=18 && std::abs(s.y)<.05f && std::abs(s.x)<.01f); }
  // On the bar: two paws where the bar is, legs behind when he flies, and the next step is a clean one again.
  { Gait::FGait g; Gait::FIn w; w.dt=1.f/60; for (int i=0;i<600;++i) { w.at.x+=150*w.dt; w.speed={150,0,0}; g.Step(i%4,w); const V bar[2]={{15,20,88},{-15,20,88}}; Hold(g.out,bar,20,i%2,0,i/60.f); assert(g.out.grab && g.out.hang && g.out.hand[1].x<0 && std::abs(g.out.hip[2])<60 && g.out.shrug<4); if (i%2) assert(g.out.ankle[0].y<-25); } g.Step(0,w); assert(!g.out.grab && !g.out.hang); }
  std::puts("TrolleyHarness: empty is not full, two are not one, it brakes, it skids, it never runs wild");
}
