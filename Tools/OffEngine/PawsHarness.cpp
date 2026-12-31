#undef NDEBUG
#include "Rules/Paws.h"
#include "Rules/Grip.h"
#include <cassert>
#include <cstdio>
#include <functional>
#include <vector>
using namespace deubicho;
static float gap(const float (&a)[3],const float (&b)[3]) { return std::hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]); }
static FPawsOut run(FPaws& p,FPawsIn in,float seconds,float fps=60,const std::function<void(const FPawsOut&,float)>& see=nullptr) {
  FPawsOut o; in.dt=1/fps;
  for (int i=0;i<int(seconds*fps+.5f);++i) { in.stride+=in.speed/31*in.dt; o=p.Tick(in); if (see) see(o,(i+1)/fps); }
  return o;
}
struct FSpan { float lo[3]={1e9f,1e9f,1e9f},hi[3]={-1e9f,-1e9f,-1e9f}; void See(const float* v) { for (int k=0;k<3;++k) { lo[k]=std::min(lo[k],v[k]); hi[k]=std::max(hi[k],v[k]); } } float Wide(int k) const { return hi[k]-lo[k]; } };
static FPawsIn torch() { FPawsIn in; in.lamp=true; return in; }
// A minute of everything at once, the same at any frame rate.
struct FShow {
  std::vector<FPawsIn> part; std::vector<int> act;
  explicit FShow(unsigned seed,bool body=false) {
    const auto roll=[&] { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return float(seed&0xffffff)/float(0x1000000); };
    for (int i=0;i<60;++i) {
      FPawsIn in; in.who=int(seed%4); in.body=body; in.lens=10/.62f; in.speed=roll()<.4f ? 0 : 340*roll(); in.run=in.speed>200; in.crouch=!in.run && roll()<.2f; in.air=roll()<.1f; in.fear=roll()<.3f ? roll() : 0; in.yawRate=roll()<.3f ? 700*(roll()-.5f) : 0; in.pitchRate=roll()<.3f ? 300*(roll()-.5f) : 0;
      in.room=roll()<.2f ? roll() : 1; in.wall=roll()<.35f ? 23+7*roll() : 99; in.corner=roll()<.2f ? 10+15*roll() : 99; in.shelf=roll()<.5f; in.lamp=roll()<.85f;
      if (roll()<.25f) { in.hold=EHold(2+int(roll()*6)); in.both=roll()<.8f; in.lamp=in.lamp && !in.both; for (int s=0;s<2;++s) { in.at[s][0]=15+9*roll(); in.at[s][1]=(s ? 1 : -1)*(5+9*roll()); in.at[s][2]=-14+12*roll(); } if (i && part.back().hold==EHold::Rung) in.hold=EHold::Box; }
      part.push_back(in); act.push_back(roll()<.6f ? 1+int(roll()*11) : 0);
    }
  }
  template<class F> void Play(float fps,F see) const {
    FPaws p(5); float stride=0; const int each=int(fps*.6f+.5f);
    for (size_t i=0;i<part.size();++i) { if (act[i]) p.Start(EPaw(act[i])); FPawsIn in=part[i]; in.dt=1/fps; for (int k=0;k<each;++k) { stride+=in.speed/31*in.dt; in.stride=stride; see(p.Tick(in),in,int(i),k==each-1); } }
  }
};
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  { // walking: the wrist is plainly on the move, and so is the torch in the other fist
    FPaws p; Grip g; FPawsIn in=torch(); FGripIn gi; gi.on=true; gi.dt=1/60.f; run(p,in,1); for (int i=0;i<60;++i) g.Tick(gi);
    in.speed=150; gi.speed=150; in.dt=1/60.f; FSpan at,turn,lamp,lean; FSpan alone;
    for (int i=0;i<60*6;++i) { in.stride+=in.speed/31*in.dt; gi.stride=in.stride; const auto& o=p.Tick(in); const auto q=g.Tick(gi); if (i<60) continue; at.See(o.paw[0].pos); turn.See(o.paw[0].rot); const float a[]={q.pos[0]+o.lamp[0],q.pos[1]+o.lamp[1],q.pos[2]+o.lamp[2]},b[]={q.rot[0]+o.lean[0],q.rot[1]+o.lean[1],q.rot[2]+o.lean[2]}; lamp.See(a); lean.See(b); alone.See(q.pos); }
    std::printf("walking, left wrist: %.1f cm along, %.1f across, %.1f up; %.0f, %.0f and %.0f degrees\n",at.Wide(0),at.Wide(1),at.Wide(2),turn.Wide(0),turn.Wide(1),turn.Wide(2));
    std::printf("walking, torch fist: %.1f cm along, %.1f across, %.1f up; %.0f, %.0f and %.0f degrees (Grip by itself: %.1f across, %.1f up)\n",lamp.Wide(0),lamp.Wide(1),lamp.Wide(2),lean.Wide(0),lean.Wide(1),lean.Wide(2),alone.Wide(1),alone.Wide(2));
    assert(at.Wide(1)>2 && at.Wide(2)>2 && turn.Wide(0)>7 && turn.Wide(2)>9 && lamp.Wide(2)>2.2f && lean.Wide(2)>6);
    FSpan still; FPaws q; run(q,torch(),2); run(q,torch(),1.9f,60,[&](const FPawsOut& o,float) { still.See(o.paw[0].pos); }); std::printf("standing: %.2f cm of breath\n",still.Wide(2)); assert(still.Wide(2)>.4f && still.Wide(2)<1.5f);
  }
  { // the eyes turn: the paws come after them, swing past and settle
    FPaws p; FPawsIn in=torch(); const float home=run(p,in,1).paw[0].pos[1]; in.yawRate=250; const auto late=run(p,in,.4f); in.yawRate=0; float past=-9,twist=-99; run(p,in,.6f,60,[&](const FPawsOut& o,float) { past=std::max(past,o.paw[0].pos[1]-home); twist=std::max(twist,o.paw[0].rot[2]); });
    const auto rest=run(p,in,1.2f); std::printf("turning at 250 deg/s: %.1f cm behind, %.1f past, %.2f at rest; %.1f cm higher meanwhile\n",home-late.paw[0].pos[1],past,std::fabs(rest.paw[0].pos[1]-home),late.paw[0].pos[2]-rest.paw[0].pos[2]);
    assert(home-late.paw[0].pos[1]>2 && past>.4f && past<3 && std::fabs(rest.paw[0].pos[1]-home)<.15f && late.paw[0].pos[2]-rest.paw[0].pos[2]>1);
  }
  { // off with a jerk, a stop, a landing. With the calm camera, much less of it
    float most[2][3]={};
    for (int calm=0;calm<2;++calm) {
      FPaws p; FPawsIn in=torch(); in.calm=calm; const auto home=run(p,in,1.5f); const auto felt=[&](FPawsIn how,int k,int which) { run(p,how,.5f,60,[&](const FPawsOut& o,float) { most[calm][which]=std::max(most[calm][which],std::fabs(o.paw[0].pos[k]-home.paw[0].pos[k])); }); run(p,in,1.5f); };
      FPawsIn go=in; go.speed=150; felt(go,0,0); run(p,go,1); felt(in,0,1); FPawsIn up=in; up.air=true; run(p,up,.5f); felt(in,2,2);
    }
    std::printf("start %.1f cm, stop %.1f, landing %.1f; calm %.1f, %.1f, %.1f\n",most[0][0],most[0][1],most[0][2],most[1][0],most[1][1],most[1][2]); for (int k=0;k<3;++k) assert(most[0][k]>1.2f && most[1][k]<most[0][k]*.7f);
    FSpan loud,calm; FPawsIn in=torch(); in.speed=150; FPaws a,b; run(a,in,3,60,[&](const FPawsOut& o,float) { loud.See(o.paw[0].pos); }); in.calm=true; run(b,in,3,60,[&](const FPawsOut& o,float) { calm.See(o.paw[0].pos); }); assert(calm.Wide(2)<loud.Wide(2)*.5f);
  }
  { // running it comes up; beside a wall it leans on it, on a shelf the fingers run one after the other, round a corner they hook on. Never into the wall
    FPaws p; FPawsIn in=torch(); const auto home=run(p,in,1); FPawsIn fast=in; fast.speed=330; fast.run=true; float mid=0; int n=0; run(p,fast,2); run(p,fast,2,60,[&](const FPawsOut& o,float) { mid+=o.paw[0].pos[2]; ++n; }); std::printf("running: %.1f cm higher\n",mid/n-home.paw[0].pos[2]); assert(mid/n>home.paw[0].pos[2]+1.5f);
    for (int kind=0;kind<3;++kind) {
      FPaws q; FPawsIn by=in; by.speed=kind==2 ? 0.f : 150.f; by.wall=24; by.shelf=kind==1; by.corner=kind==2 ? 18.f : 99.f; float nearest=99,apart=0; run(q,by,1.2f);
      const auto o=run(q,by,2,60,[&](const FPawsOut& x,float) { Limbs::V along,palm; FPaws::Axes(0,x.paw[0].rot,along,palm); nearest=std::min(nearest,x.paw[0].pos[1]+24); const float tip=x.paw[0].pos[1]+along.y*11*(1-x.paw[0].curl[1])+24; assert(tip>-3.5f); apart=std::max(apart,std::fabs(x.paw[0].curl[0]-x.paw[0].curl[3])); });
      std::printf("%s: wrist %.1f cm from it, power %.2f, index and little %.2f apart\n",kind==0 ? "wall" : kind==1 ? "shelf" : "corner",nearest,o.power[0],apart); assert(nearest>=2.4f && nearest<11 && o.power[0]>.9f); if (kind==1) assert(apart>.15f); if (kind==2) assert(o.paw[0].curl[1]>.6f);
    }
  }
  { // each thing has a grip of its own, no two fingers alike, and the wrists are where the thing is
    std::vector<FPawPose> all;
    for (int h=int(EHold::Cart);h<=int(EHold::Claw);++h) { FPaws p; FPawsIn in; in.hold=EHold(h); for (int s=0;s<2;++s) { in.at[s][0]=20; in.at[s][1]=s ? 10.f : -10.f; in.at[s][2]=-10; } const auto o=run(p,in,1.5f); for (int s=0;s<2;++s) assert(gap(o.paw[s].pos,in.at[s])<(h==int(EHold::Rung) ? .05f : 1.f)); assert(o.paw[0].curl[0]!=o.paw[0].curl[1] && o.paw[0].curl[1]!=o.paw[0].curl[2] && o.paw[0].curl[2]!=o.paw[0].curl[3]); all.push_back(o.paw[0]); }
    FPaws q; FPawsIn up; up.hold=EHold::Rung; for (int s=0;s<2;++s) { up.at[s][0]=20; up.at[s][1]=s ? 9.f : -9.f; } run(q,up,1); float slip=0; for (int i=0;i<60;++i) { up.at[0][2]=8*std::sin(i/60.f*34); up.dt=1/60.f; slip=std::max(slip,gap(q.Tick(up).paw[0].pos,up.at[0])); } std::printf("climbing at %.0f cm/s: the paw is %.1f cm from its rung at most\n",8*34.f,slip); assert(slip<1.5f);
    for (size_t i=0;i<all.size();++i) for (size_t k=0;k<i;++k) { float d=0; for (int f=0;f<5;++f) d+=std::fabs(all[i].curl[f]-all[k].curl[f]); d+=gap(all[i].rot,all[k].rot)/60; assert(d>.2f); }
    FPaws p; FPawsIn in=torch(); in.speed=0; run(p,in,1); in.grip=EHold::Knob; in.at[0][0]=22; in.at[0][1]=-3; in.at[0][2]=-8; float open=1,shut=0,close=99; in.dt=1/60.f; for (int i=0;i<36;++i) { in.reach=i/36.f; const auto& o=p.Tick(in); if (in.reach<.45f && in.reach>.25f) open=std::min(open,o.paw[0].curl[1]); if (in.reach>.6f) shut=std::max(shut,o.paw[0].curl[1]); close=std::min(close,gap(o.paw[0].pos,in.at[0])); }
    std::printf("door handle: %.1f cm from it, fingers %.2f on the way there and %.2f on the way back\n",close,open,shut); assert(close<4 && open<.25f && shut>.45f);
  }
  { // four seconds still and he plays with his paws. Never the same twice, never the torch when he has none, and moving ends it
    for (int who=0;who<4;++who) for (int lamp=0;lamp<2;++lamp) {
      FPaws p(who*7+3); FPawsIn in; in.lamp=lamp; in.who=who; int seen[6]={},last=0,twice=0,many=0; float first=0,quiet=0; EPaw was=EPaw::None;
      run(p,in,900,30,[&](const FPawsOut& o,float t) { if (o.act!=was) { if (o.act!=EPaw::None) { if (!many) first=t; else assert(quiet>=3.9f); ++many; ++seen[int(o.act)]; twice+=int(o.act)==last; last=int(o.act); assert(lamp || !FPaws::Plays(o.act,who)); } was=o.act; quiet=0; } quiet+=1/30.f; });
      assert(std::fabs(first-FPaws::Patience)<.1f && !twice && many>70); for (int i=1;i<=PawManias;++i) assert((seen[i]>many/12)==(lamp || !FPaws::Plays(EPaw(i),who)));
      if (lamp) std::printf("%d: %d manias in 15 minutes: %d %d %d %d and %d of his own\n",who,many,seen[1],seen[2],seen[3],seen[4],seen[5]);
      p.Start(EPaw::Wash); FPawsIn off=in; off.speed=150; assert(run(p,off,.1f).act==EPaw::None);
    }
    FPaws a(1),b(2); std::vector<int> x,y; const auto list=[&](FPaws& p,std::vector<int>& to) { EPaw was=EPaw::None; run(p,torch(),200,30,[&](const FPawsOut& o,float) { if (o.act!=was && o.act!=EPaw::None) to.push_back(int(o.act)); was=o.act; }); }; list(a,x); list(b,y); assert(x!=y);
    FPaws busy; FPawsIn in=torch(); in.rest=false; assert(run(busy,in,20).act==EPaw::None); in.rest=true; in.fear=.5f; assert(run(busy,in,20).act==EPaw::None);
  }
  { // counting: one, two, three, five, and again from the start
    FPaws p; FPawsIn in=torch(); run(p,in,1); p.Start(EPaw::Count); std::vector<int> said; int was=-1,held=0; run(p,in,5,60,[&](const FPawsOut& o,float) { int up=0; for (int i=0;i<5;++i) up+=o.paw[0].curl[i]<.3f; if (up==was) { if (++held==12 && up && (said.empty() || said.back()!=up)) said.push_back(up); } else { was=up; held=0; } });
    std::printf("counts:"); for (int n:said) std::printf(" %d",n); std::puts(""); assert((said==std::vector<int>{1,2,3,5,1,2}));
  }
  { // drumming goes from finger to finger; the gunslinger makes two whole turns; the light never knows
    for (int who=0;who<4;++who) for (int what=1;what<=11;++what) {
      FPaws a(9),b(9); FPawsIn in=torch(),dull=torch(); in.who=dull.who=who; dull.rest=false; run(a,in,1.5f); run(b,dull,1.5f); a.Start(EPaw(what)); in.rest=true; float off=0,low=0,turned=0,spin=0; int order=0,wave=-1; bool toy=false;
      for (int i=0;i<60*6;++i) { in.dt=dull.dt=1/60.f; const auto o=a.Tick(in); const auto q=b.Tick(dull); if (o.act!=EPaw::None && o.act!=EPaw(what)) break; off=std::max({off,gap(o.lamp,q.lamp),gap(o.lean,q.lean)}); low=std::min(low,o.tuck); if (o.toy) { toy=true; turned+=std::remainder(o.spin-spin,360.f); } spin=o.spin; if (o.toy && what==3) for (int f=0;f<4;++f) if (o.paw[1].curl[f]<.5f && f!=wave) { ++order; wave=f; } }
      assert(off==0); assert((low<-20)==FPaws::Both(EPaw(what),who) && toy==FPaws::Plays(EPaw(what),who));
      if (what==3) assert(order>12);
      if (what==5 && who==0) { std::printf("gunslinger: %.0f degrees\n",turned); assert(std::fabs(turned-720)<2); }
    }
    Grip g; FGripIn gi; gi.on=true; gi.dt=1/60.f; for (int i=0;i<120;++i) g.Tick(gi); float wide=0; for (int i=0;i<600;++i) { const auto q=g.Tick(gi); wide=std::max({wide,std::fabs(q.beam[0]),std::fabs(q.beam[1])}); } std::printf("the beam during a mania: 0.00 cm and 0.00 degrees of it, %.2f degrees of breath from Grip\n",wide); assert(wide<.6f);
  }
  { // the fright: over his eyes at once, half a second between the fingers, down again. On a ladder he does not let go
    FPaws p; FPawsIn in=torch(); run(p,in,1); p.Start(EPaw::Fright); float covered=-1,peek=0,done=0; run(p,in,3,60,[&](const FPawsOut& o,float t) { const bool up=o.paw[0].pos[2]>-9 && o.paw[1].pos[2]>-9 && o.bare; if (up && covered<0) covered=t; peek+=(up && o.paw[0].fan>8)/60.f; if (up) done=t; });
    std::printf("fright: covered after %.2f s, looks through the fingers for %.2f s, down after %.2f\n",covered,peek,done); assert(covered>0 && covered<.4f && peek>.4f && peek<.65f && done<1.7f);
    FPawsIn rung; rung.hold=EHold::Rung; for (int s=0;s<2;++s) { rung.at[s][0]=20; rung.at[s][1]=s ? 9.f : -9.f; } run(p,rung,1); p.Start(EPaw::Fright); run(p,rung,1.2f,60,[&](const FPawsOut& o,float) { assert(gap(o.paw[0].pos,rung.at[0])<.1f); });
  }
  { // very afraid: a claw between the teeth, and the shake
    FPaws p; FPawsIn in=torch(); run(p,in,1); in.fear=1; run(p,in,2); FSpan s; const auto o=run(p,in,2,60,[&](const FPawsOut& x,float) { s.See(x.paw[0].pos); }); FPaws q; in.calm=true; run(q,in,3); FSpan c; run(q,in,2,60,[&](const FPawsOut& x,float) { c.See(x.paw[0].pos); });
    std::printf("afraid: paw at %.1f %.1f %.1f, shakes %.1f cm, calm %.1f\n",o.paw[0].pos[0],o.paw[0].pos[1],o.paw[0].pos[2],s.Wide(1),c.Wide(1)); assert(std::fabs(o.paw[0].pos[1])<5 && o.paw[0].curl[0]+.2f<o.paw[0].curl[2] && s.Wide(1)>.5f && c.Wide(1)<s.Wide(1)*.7f);
  }
  { // the gestures say what they say
    const auto at=[](EPaw what,float t) { FPaws p; FPawsIn in=torch(); run(p,in,1); p.Start(what); return run(p,in,t).paw[0]; };
    const auto up=[](const FPawPose& h) { int n=0; for (int i=0;i<5;++i) n|=(h.curl[i]<.3f)<<i; return n; };
    assert(up(at(EPaw::Thumb,1))==16 && up(at(EPaw::Point,1))==1 && up(at(EPaw::Wave,1))==31 && up(at(EPaw::Hush,1))==1 && up(at(EPaw::Three,.8f))==7 && up(at(EPaw::Three,1.6f))==3 && up(at(EPaw::Three,2.5f))==1 && up(at(EPaw::Three,3.2f))==0);
    Limbs::V along,palm; FPaws::Axes(0,at(EPaw::Hush,1).rot,along,palm); assert(along.z>.95f); FPaws::Axes(0,at(EPaw::Point,1).rot,along,palm); assert(along.x>.9f);
    FPaws p; FPawsIn in=torch(); run(p,in,1); p.Start(EPaw::Wave); in.speed=150; assert(run(p,in,.5f).act==EPaw::Wave); in.reach=.3f; assert(run(p,in,.02f).act==EPaw::None); in.reach=-1; p.Start(EPaw::Wave); in.hold=EHold::Cart; in.lamp=false; assert(run(p,in,.02f).act==EPaw::None);
    for (int side=0;side<2;++side) { const float flat[]={0,0,0},in4[]={0,0,90}; FPaws::Axes(side,flat,along,palm); assert(palm.z<-.99f && along.x>.99f); FPaws::Axes(side,in4,along,palm); assert(palm.y*(side ? -1 : 1)>.99f); }
  }
  { // everything thrown at him at once: no jump, nothing in the lens, the bare paw and the torch never in the same place, and the same show at 30 and at 144
    float step[2]={},bend[2]={},curl[2]={},lens=99; const float rates[2]={60,240};
    for (int r=0;r<2;++r) for (unsigned seed=1;seed<=12;++seed) for (int body=0;body<2;++body) {
      FPawsOut was; bool first=true; FShow(seed,body).Play(rates[r],[&](const FPawsOut& o,const FPawsIn& in,int,bool) {
        for (int s=0;s<2;++s) {
          const auto& h=o.paw[s]; for (int k=0;k<3;++k) assert(std::isfinite(h.pos[k]) && std::isfinite(h.rot[k]));
          Limbs::V along,palm; FPaws::Axes(s,h.rot,along,palm); if (!body) for (const float d:{0.f,h.pos[0]>0 ? 11*along.x : 0.f,6*along.x+4*palm.x}) lens=std::min(lens,h.pos[0]+d-in.lens);
          if (!first) { step[r]=std::max(step[r],gap(h.pos,was.paw[s].pos)); bend[r]=std::max(bend[r],gap(h.rot,was.paw[s].rot)); for (int f=0;f<5;++f) curl[r]=std::max(curl[r],std::fabs(h.curl[f]-was.paw[s].curl[f])); }
        }
        if (in.lamp && !body && !first && was.tuck<-17 && o.tuck>=-17) assert(o.paw[1].pos[2]<-16);
        was=o; first=false; }); }
    std::printf("between two frames, at most: %.2f cm, %.1f degrees and %.2f of a fist at 60; %.2f, %.1f and %.2f at 240. Nearest to the lens %.2f cm\n",step[0],bend[0],curl[0],step[1],bend[1],curl[1],lens);
    assert(lens>1.4f && step[0]<5 && step[1]<step[0]*.4f && bend[1]<bend[0]*.4f && curl[1]<curl[0]*.4f);
    float far=0,turn=0,fist=0;
    for (unsigned seed=1;seed<=12;++seed) { std::vector<FPawsOut> a,b; const FShow show(seed); show.Play(30,[&](const FPawsOut& o,const FPawsIn&,int,bool last) { if (last) a.push_back(o); }); show.Play(145,[&](const FPawsOut& o,const FPawsIn&,int,bool last) { if (last) b.push_back(o); });
      for (size_t i=0;i<a.size();++i) for (int s=0;s<2;++s) { assert(a[i].act==b[i].act); far=std::max(far,gap(a[i].paw[s].pos,b[i].paw[s].pos)); turn=std::max(turn,gap(a[i].paw[s].rot,b[i].paw[s].rot)); for (int f=0;f<5;++f) fist=std::max(fist,std::fabs(a[i].paw[s].curl[f]-b[i].paw[s].curl[f])); } }
    std::printf("30 against 145 fps: at most %.2f cm, %.1f degrees and %.2f of a fist apart\n",far,turn,fist); assert(far<1.5f && turn<9 && fist<.12f);
    FPaws p; FPawsIn in=torch(); for (int i=0;i<300;++i) { in.dt=i%7 ? .05f : 5; in.yawRate=i%2 ? 9e3f : -9e3f; in.speed=i%2 ? 9e3f : 0.f; in.air=i%3==0; const auto& o=p.Tick(in); for (const auto& h:o.paw) for (int k=0;k<3;++k) assert(std::isfinite(h.pos[k]) && std::fabs(h.pos[k])<60); } // a machine that hangs
  }
  std::puts("paws ok");
}
