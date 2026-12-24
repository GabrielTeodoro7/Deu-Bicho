#pragma once
#include <algorithm>
#include <cmath>
// Arms that know where the body is: a hand stops on the belly, the head, the legs or the other arm. Centimetres, the model looks along +Y, E (his left) is +X.
namespace deubicho { namespace Limbs {
struct V {
  float x=0,y=0,z=0;
  V operator+(V o) const { return {x+o.x,y+o.y,z+o.z}; }
  V operator-(V o) const { return {x-o.x,y-o.y,z-o.z}; }
  V operator*(float k) const { return {x*k,y*k,z*k}; }
};
inline float Dot(V a,V b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
inline V Cross(V a,V b) { return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; }
inline float Long(V a) { return std::sqrt(Dot(a,a)); }
inline V Unit(V a,V other={0,1,0}) { const float n=Long(a); return n>1e-4f ? a*(1/n) : other; }
inline float Step01(float a,float b,float t) { t=std::min(1.f,std::max(0.f,(t-a)/(b-a))); return t*t*(3-2*t); }

// How far the skin is from the middle, measured on the model at rest by Tools/corpo_tabela.py.
constexpr int Rows=10,Around=16;
struct FBody {
  float cx,cy,low,high;               // the trunk: rings of a standing column
  float trunk[Rows][Around];
  float head[3];                      // the head: rays out of its middle, row 0 straight down
  float skull[Rows][Around];
  float thigh,shin,sleeve,forearm,palm; // radii
  float tip[3];                       // the end of the left hand
};
struct FFrame { V x{1,0,0},y{0,1,0},z{0,0,1},o; // from the body at rest to where the bone has it now
  V Out(V p) const { return x*p.x+y*p.y+z*p.z+o; }
  V Turn(V p) const { return x*p.x+y*p.y+z*p.z; }
  V In(V p) const { p=p-o; return {Dot(p,x),Dot(p,y),Dot(p,z)}; } };
struct FPose { FFrame hips,chest,head; V leg[2][3]; }; // hip, knee, ankle
struct FArm { V shoulder,elbow,wrist,tip; };

inline float Read(const float (&map)[Rows][Around],float row,float turn) {
  const float a=(turn/6.2831853f-std::floor(turn/6.2831853f))*Around; const int i=int(a)%Around,j=(i+1)%Around; const float u=a-std::floor(a);
  row=std::min(float(Rows-1),std::max(0.f,row)); const int r=std::min(Rows-2,int(row)); const float v=row-r;
  return (map[r][i]*(1-u)+map[r][j]*u)*(1-v)+(map[r+1][i]*(1-u)+map[r+1][j]*u)*v;
}
// The way out for a ball at p, zero if it is clear.
inline V OutOfTrunk(const FBody& b,V p,float r) {
  const float dx=p.x-b.cx,dy=p.y-b.cy,d=std::sqrt(dx*dx+dy*dy);
  if (p.z<b.low-r || p.z>b.high+r) return {};
  const float edge=Step01(b.low-r,b.low+1,p.z)*(1-Step01(b.high-1,b.high+r,p.z)); // the ends are round, so nothing pops
  const float deep=(Read(b.trunk,(p.z-b.low)/(b.high-b.low)*(Rows-1),std::atan2(dy,dx))+r-d)*edge;
  return deep>0 ? Unit({dx,dy,0})*deep : V{};
}
inline V OutOfHead(const FBody& b,V p,float r) {
  const V q{p.x-b.head[0],p.y-b.head[1],p.z-b.head[2]}; const float d=Long(q);
  if (d<1e-3f) return {0,b.skull[Rows/2][Around/4],0};
  const float deep=Read(b.skull,(std::asin(std::min(1.f,std::max(-1.f,q.z/d)))/3.14159265f+.5f)*(Rows-1),std::atan2(q.y,q.x))+r-d;
  return deep>0 ? q*(deep/d) : V{};
}
inline V OutOfBar(V a,V c,float bar,V p,float r) {
  const V ab=c-a; const float t=std::min(1.f,std::max(0.f,Dot(p-a,ab)/std::max(1e-3f,Dot(ab,ab)))); const V n=p-(a+ab*t); const float deep=bar+r-Long(n);
  return deep>0 ? Unit(n)*deep : V{};
}
inline V Clear(const FBody& b,const FPose& pose,V p,float r) {
  V best; float most=0;
  const auto take=[&](V push) { const float n=Dot(push,push); if (n>most) { most=n; best=push; } };
  const V up=pose.chest.In(p); const float high=Step01(b.low+(b.high-b.low)*.35f,b.low+(b.high-b.low)*.6f,up.z);
  take(pose.chest.Turn(OutOfTrunk(b,up,r))*high+pose.hips.Turn(OutOfTrunk(b,pose.hips.In(p),r))*(1-high));
  take(pose.head.Turn(OutOfHead(b,pose.head.In(p),r)));
  for (const auto& l:pose.leg) { take(OutOfBar(l[0],l[1],b.thigh,p,r)); take(OutOfBar(l[1],l[2],b.shin,p,r)); }
  return best;
}
inline float Depth(const FBody& b,const FPose& pose,V p,float r) { return Long(Clear(b,pose,p,r)); }

// Two bones reach the wrist and keep the elbow on the side it was.
inline void Reach(FArm& a,float upper,float fore,V hint) {
  V to=a.wrist-a.shoulder; float d=Long(to); const V dir=Unit(to,{0,0,-1}); const float want=std::min((upper+fore)*.998f,std::max(std::abs(upper-fore)*1.02f+.5f,d));
  if (want!=d) { const V moved=a.shoulder+dir*want-a.wrist; a.wrist=a.wrist+moved; a.tip=a.tip+moved; d=want; }
  const float along=(upper*upper-fore*fore+d*d)/(2*d),side=std::sqrt(std::max(0.f,upper*upper-along*along));
  V pole=hint-a.shoulder; pole=pole-dir*Dot(pole,dir);
  a.elbow=a.shoulder+dir*along+Unit(pole,Unit(Cross(dir,{1,0,0})))*side;
}
inline void Nearest(V a,V b,V c,V d,V& p,V& q) { // two bars
  const V u=b-a,v=d-c,w=a-c; const float uu=std::max(1e-4f,Dot(u,u)),vv=std::max(1e-4f,Dot(v,v)),uv=Dot(u,v),uw=Dot(u,w),vw=Dot(v,w),den=uu*vv-uv*uv;
  float s=den>1e-3f ? std::min(1.f,std::max(0.f,(uv*vw-vv*uw)/den)) : .5f,t=std::min(1.f,std::max(0.f,(uv*s+vw)/vv)); s=std::min(1.f,std::max(0.f,(uv*t-uw)/uu));
  p=a+u*s; q=c+v*t;
}
inline void Solid(const FBody& b,const FPose& pose,FArm (&arm)[2]) {
  float upper[2],fore[2],hand[2];
  for (int s=0;s<2;++s) { upper[s]=Long(arm[s].elbow-arm[s].shoulder); fore[s]=Long(arm[s].wrist-arm[s].elbow); hand[s]=Long(arm[s].tip-arm[s].wrist); }
  for (int pass=0;pass<6;++pass) {
    for (int s=0;s<2;++s) {
      FArm& a=arm[s];
      for (float k:{0.f,.5f}) { const V push=Clear(b,pose,a.wrist+(a.tip-a.wrist)*k,b.palm); a.wrist=a.wrist+push; a.tip=a.tip+push; }
      { const V push=Clear(b,pose,a.tip,b.palm*.8f); a.tip=a.wrist+Unit(a.tip+push-a.wrist)*hand[s]; const V rest=Clear(b,pose,a.tip,b.palm*.8f); a.wrist=a.wrist+rest; a.tip=a.tip+rest; } // the hand bends first
      { const V push=Clear(b,pose,a.wrist+(a.elbow-a.wrist)*.5f,b.forearm); a.wrist=a.wrist+push*.6f; a.tip=a.tip+push*.6f; a.elbow=a.elbow+push; }
      a.elbow=a.elbow+Clear(b,pose,a.elbow,b.sleeve);
      Reach(a,upper[s],fore[s],a.elbow);
    }
    // Arm over arm: the outer one gives way.
    V worst; float most=0,share=.5f; const float thick=b.palm+b.forearm;
    for (int i=0;i<2;++i) for (int j=0;j<2;++j) {
      V p,q; Nearest(i ? arm[0].wrist : arm[0].elbow,i ? arm[0].tip : arm[0].wrist,j ? arm[1].wrist : arm[1].elbow,j ? arm[1].tip : arm[1].wrist,p,q);
      const float gap=Long(p-q); if (thick-gap<=most) continue;
      const auto off=[&](V x) { const V in=pose.chest.In(x); return std::hypot(in.x-b.cx,in.y-b.cy); };
      const V mid=pose.chest.In((p+q)*.5f),away=pose.chest.Turn(Unit({mid.x-b.cx,mid.y-b.cy,0}));
      share=Step01(-9,-3,off(p)-off(q)); const float in=Step01(1,5,gap); // in doubt the left one stays outside, or they would take turns
      const V n=Unit(Unit(p-q,away)*in+away*((2*share-1)*(1-in)),away);
      most=thick-gap; worst=n*most;
    }
    if (most>0) { arm[0].wrist=arm[0].wrist+worst*share; arm[0].tip=arm[0].tip+worst*share; arm[1].wrist=arm[1].wrist-worst*(1-share); arm[1].tip=arm[1].tip-worst*(1-share); for (int s=0;s<2;++s) Reach(arm[s],upper[s],fore[s],arm[s].elbow); }
  }
}
// The fingers go all the way to what the gesture is about.
inline void Touch(FArm& a,V goal,float power) {
  const float upper=Long(a.elbow-a.shoulder),fore=Long(a.wrist-a.elbow),hand=Long(a.tip-a.wrist);
  const V along=Unit(Unit(a.tip-a.wrist)*(1-.6f*power)+Unit(goal-a.shoulder)*(.6f*power)); // the hand points where it goes
  a.tip=a.tip+(goal-a.tip)*power; a.wrist=a.tip-along*hand; Reach(a,upper,fore,a.elbow);
}
// Weight: a hand never starts or stops at once. Critically damped, the same at any frame rate.
struct FSpring { V at,speed; bool set=false;
  V Step(V want,float dt,float quick) {
    if (!set || dt>.25f) { at=want; speed={}; set=true; return at; }
    const V off=at-want,k=speed+off*quick; const float e=std::exp(-quick*dt);
    at=want+(off+k*dt)*e; speed=(speed-k*(quick*dt))*e; return at;
  } };
// The correction itself has weight: it grows and fades, it does not switch on.
struct FHold { FSpring fix[2][3];
  void Step(const FBody& b,const FPose& pose,FArm (&arm)[2],float dt) {
    FArm to[2]={arm[0],arm[1]}; Solid(b,pose,to);
    for (int s=0;s<2;++s) {
      FArm& a=arm[s]; const float upper=Long(a.elbow-a.shoulder),fore=Long(a.wrist-a.elbow),hand=Long(a.tip-a.wrist);
      const auto ease=[&](int i,V from,V want) { return from+pose.chest.Turn(fix[s][i].Step(pose.chest.In(want)-pose.chest.In(from),dt,45)); };
      const V elbow=ease(0,a.elbow,to[s].elbow); a.wrist=ease(1,a.wrist,to[s].wrist); a.tip=a.wrist+Unit(ease(2,a.tip,to[s].tip)-a.wrist)*hand; Reach(a,upper,fore,elbow);
    }
  } };
} }
