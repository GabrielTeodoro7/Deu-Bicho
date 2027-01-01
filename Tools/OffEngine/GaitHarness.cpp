#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <string>
#include "Rules/Gait.h"
using namespace deubicho::Gait;
using deubicho::Limbs::Long;
// The four of them walk, run, sneak, stop, turn on the spot, go sideways and backwards, tremble, tire, limp and trip, on the movement the game really gives them (1150 to start, 950 to stop, 620 degrees a second).
// With arguments, a scene and a hero, it writes the pose of every frame for Art/guaxinim/passo.py instead.
static const float Tall[]={.94f,.74f,.86f,.62f};
static const char* Scenes[]={"andar","correr","furtivo","parado","tudo","medo","cansado","curva","lado","girar","tropeco","mancar","lanterna"};
template<class T> void play(const std::string& k,int h,float dt,T each) {
  FGait g; FIn in; in.scale=Tall[h]; in.dt=dt; V vel;
  for (float t=0;t<6;t+=dt) {
    float want=0,dir=0,yaw=0; in.low=false; in.fear=in.tired=in.hurt=in.close=in.threat=0;
    if (k=="andar" || k=="lanterna") want=200;
    in.lamp=k=="lanterna";
    in.talk=k=="conversa" && t<3; in.heed=k=="conversa"; in.toward=.8f; // he talks for three seconds, then he listens
    if (k=="correr") want=420;
    if (k=="furtivo") { want=100; in.low=true; }
    if (k=="tudo") { want=t<.6f ? 0 : t<2 ? 200 : t<3.4f ? 420 : t<4 ? 0 : t<5.2f ? 100 : 0; in.low=t>=4 && t<5.2f; }
    if (k=="medo") { want=t<2 ? 0 : t<4 ? 200 : 420; in.fear=1; in.close=.8f; in.threat=t<2 ? 0 : 3; }
    if (k=="cansado") { want=t<3 ? 200 : 0; in.tired=1; } if (k=="mancar") { want=125; in.hurt=1; in.lamp=1; }
    if (k=="curva") { want=t<3 ? 200 : 420; yaw=1.6f*std::sin(t*2.2f); } if (k=="lado") { want=200; dir=t<2 ? 1.57f : t<4 ? 3.14f : -1.57f; }
    if (k=="girar") yaw=t<1 ? 0 : t<2.5f ? 1.2f : -1.3f;
    if (k=="tropeco") { want=420; if (t>=2 && t-dt<2) g.Trip(); }
    in.yaw+=Clamp(yaw-in.yaw,-10.8f*dt,10.8f*dt);
    const V w{std::cos(in.yaw+dir)*want,std::sin(in.yaw+dir)*want,0},d=w-vel; const float n=Long(d),m=(want>0 ? 1150 : 950)*dt; vel=n>m ? vel+d*(m/n) : w;
    in.speed=vel; in.at=in.at+vel*dt;
    each(t,in,g.Step(h,in),g);
  }
}
int main(int argc,char** argv) {
  const auto ladder=[](int h,auto each) { FGait g; FIn in; in.scale=Tall[h]; in.dt=1/60.f; float up=0; for (float t=0;t<3;t+=in.dt) { in.speed={0,0,t<2 ? 150.f : 0.f}; up+=in.speed.z*in.dt; in.at.z=up; each(t,in,g.Climb(h,in,up,44)); } };
  if (argc>2) {
    const auto put=[](float t,const FIn& in,const FOut& o) {
      std::printf("%.5f %.4f %.4f %.4f %.5f ",t,in.at.x,in.at.y,in.at.z,in.yaw);
      for (int s=0;s<2;++s) std::printf("%.4f %.4f %.4f %.3f %.3f ",o.ankle[s].x,o.ankle[s].y,o.ankle[s].z,o.foot[s],o.turn[s]);
      std::printf("%.4f %.4f %.4f ",o.hips.x,o.hips.y,o.hips.z); for (auto* q:{o.hip,o.spine,o.chest,o.head}) std::printf("%.3f %.3f %.3f ",q[0],q[1],q[2]);
      for (int s=0;s<2;++s) std::printf("%.3f %.3f %.3f %.3f ",o.arm[s][0],o.arm[s][1],o.arm[s][2],o.arm[s][3]);
      std::printf("%.3f %.3f %.3f %d %.3f %.3f %.3f %.3f %.3f %.3f %.2f\n",o.shrug,o.tail,o.lift,o.grab,o.hand[0].x,o.hand[0].y,o.hand[0].z,o.hand[1].x,o.hand[1].y,o.hand[1].z,o.knee);
    };
    if (std::string(argv[1])=="escada") ladder(std::atoi(argv[2]),put); else play(argv[1],std::atoi(argv[2]),1/60.f,[&](float t,const FIn& in,const FOut& o,const FGait&) { put(t,in,o); });
    return 0;
  }
  for (int h=0;h<4;++h) { // up a ladder: whoever holds a rung stays on it, and there is always somebody holding
    float slip=0; FOut last; float lastUp=0; bool any=false; int loose=0;
    ladder(h,[&](float t,const FIn& in,const FOut& o) {
      int holds=0;
      for (int s=0;s<2 && any;++s) for (int hand=0;hand<2;++hand) {
        const float now=(hand ? o.hand[s].z : o.ankle[s].z)*in.scale+in.at.z,before=(hand ? last.hand[s].z : last.ankle[s].z)*in.scale+lastUp,step=std::abs(now-before);
        if (step<.1f) { ++holds; slip=std::max(slip,step); }
      }
      loose+=any && t<2 && holds<1; last=o; lastUp=in.at.z; any=true;
    });
    std::printf("ladder, hero %d: a held rung moves %.2f cm, %d frames with nothing held\n",h,slip,loose); assert(slip<.1f && loose<70);
  }
  for (int h=0;h<4;++h) { // nobody is a statue in a conversation: in every half second the head goes somewhere, whoever is talking
    float low=999,high=-999,least=999,until=1; play("conversa",h,1/60.f,[&](float t,const FIn&,const FOut& o,const FGait&) {
      if (t<.5f) return;
      const float v=o.head[0]+2*o.head[1]+o.head[2]; low=std::min(low,v); high=std::max(high,v); if (t>=until) { until=t+1; least=std::min(least,high-low); low=999; high=-999; } });
    std::printf("talk, hero %d: the head moves %.1f degrees in its quietest second\n",h,least); assert(least>2.5f);
  }
  for (const char* k:Scenes) for (float dt:{1/30.f,1/60.f,1/144.f}) {
    float slide=0,hop=0,snap=0,short4=0,bent=0,straight=180; int steps[2]={},frames=0,out4=0; float first=9;
    for (int h=0;h<4;++h) {
      V sole[2]; bool had[2]={}; FOut last; bool any=false;
      play(k,h,dt,[&](float t,const FIn& in,const FOut& o,const FGait& g) {
        const float c=std::cos(in.yaw),n=std::sin(in.yaw);
        for (int s=0;s<2;++s) {
          // What touches the floor: toes or heel, worked back from the ankle and the angle alone, as the engine will see it.
          const float b=o.foot[s]*Pi/180,l=o.turn[s]*Pi/180,r=b>0 ? FGait::Toe : -FGait::Heel;
          const float along=r*std::cos(b)-FGait::Ankle*std::sin(b),up=o.ankle[s].z-r*std::sin(b)-FGait::Ankle*std::cos(b);
          const V m{o.ankle[s].x-std::sin(l)*along,o.ankle[s].y+std::cos(l)*along,0}; const V w{in.at.x+(m.y*c+m.x*n)*in.scale,in.at.y+(m.y*n-m.x*c)*in.scale,0};
          const V flat{w.x-std::cos(in.yaw+l)*r*in.scale,w.y-std::sin(in.yaw+l)*r*in.scale,0};
          assert(up>-.05f); // never through the floor
          if (g.foot[s].down) { assert(std::abs(up)<.05f); if (had[s] && !o.step[s]) slide=std::max(slide,Long(flat-sole[s])); }
          sole[s]=flat; had[s]=g.foot[s].down; steps[s]+=o.step[s]; if (o.step[s] || !g.foot[s].down) first=std::min(first,t);
          const float hx=(s ? -1 : 1)*FGait::HipX,hy=std::cos(o.hip[0]*Pi/180); const V hip{o.hips.x+hx*hy,o.hips.y+hx*std::sin(o.hip[0]*Pi/180),o.hips.z+FGait::Hip};
          const float d=Long(o.ankle[s]-hip); ++frames; if (d>FGait::Leg+.4f) { ++out4; short4=std::max(short4,d-FGait::Leg); }
          const float knee=180-2*std::asin(std::min(1.f,d/27.4f))*180/Pi; if (t>1) { bent=std::max(bent,knee); straight=std::min(straight,knee); }
        }
        if (any && t>.05f) {
          hop=std::max(hop,Long(o.hips-last.hips));
          for (auto q:{&FOut::hip,&FOut::spine,&FOut::chest,&FOut::head}) for (int i=0;i<3;++i) snap=std::max(snap,std::abs((o.*q)[i]-(last.*q)[i]));
        }
        last=o; any=true;
      });
    }
    std::printf("%-8s %3.0f fps: planted sole moves %.3f cm, knees %2.0f to %3.0f degrees, legs too short %.1f%% (worst %.1f cm), hips %.1f cm and spine %.1f degrees a frame at most, %d and %d steps\n",k,1/dt,slide,straight,bent,100.f*out4/frames,short4,hop,snap,steps[0],steps[1]);
    std::fflush(stdout);
    const std::string n=k; const float slow=dt*60;
    assert(slide<.02f); assert(out4<frames*.06f); assert(hop<2.8f*slow+.8f); assert(snap<11*slow+1);
    if (n=="parado") assert(!steps[0] && !steps[1]); else assert(std::abs(steps[0]-steps[1])<=8 && steps[0]>=4);
    if (n=="andar" || n=="correr") { assert(first<.09f); assert(bent-straight>45); } // the controls wait for nothing
  }
}
