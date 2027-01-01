#include <cassert>
#include <cstdio>
#include "Rules/Bodies.h"
using namespace deubicho::Limbs;
// Arms swept all over each of the four bodies: they end outside, whole, and move without a jump.
int main() {
  float worst=0,crossed=0,jump=0; int inside=0,total=0,through=0,deepest=0;
  for (const FBody& b:Bodies) {
    FPose pose; for (int s=0;s<2;++s) { const float x=s ? -10.f : 10.f; pose.leg[s][0]={x,0,34}; pose.leg[s][1]={x*1.2f,1,21}; pose.leg[s][2]={x*1.4f,-1,7}; }
    const V rest[2]={{b.tip[0],b.tip[1],b.tip[2]},{-b.tip[0],b.tip[1],b.tip[2]}};
    const float wide=std::max(0.f,Read(b.trunk,4,1.5708f)-17); // a round belly holds the hands further out
    // At rest nothing touches him, so nothing moves.
    FArm still[2]; for (int s=0;s<2;++s) { const float k=s ? -1.f : 1.f; const float out=b.tip[0]-24.8f; still[s]={{(12+out*.4f)*k,-1.5f,66},{(21.2f+out*1.2f)*k,-.8f,51},{(24+out*1.1f)*k,2.7f,40},rest[s]}; }
    FArm same[2]={still[0],still[1]}; Solid(b,pose,same); for (int s=0;s<2;++s) assert(Long(same[s].wrist-still[s].wrist)<1.6f);
    FArm last[2]; bool first=true; FHold hold;
    for (float t=0;t<200;t+=1.f/60) {
      FArm a[2];
      for (int s=0;s<2;++s) {
        const float k=s ? -1.f : 1.f,u=t*(s ? .31f : .37f); a[s]=still[s]; a[s].shoulder.x=k*(12+.8f*(b.tip[0]-24.8f));
        a[s].wrist={k*(6+14*std::sin(u)),16+wide+11*std::cos(u*.7f),58+16*std::sin(u*.43f)}; a[s].tip=a[s].wrist+Unit({-k,.3f*std::sin(u),.6f})*12;
        Reach(a[s],17.9f,11.8f,{k*30,-6,50});
      }
      float deep=0; for (auto& x:a) deep=std::max(deep,Depth(b,pose,x.wrist,b.palm)); inside+=deep>1; ++total;
      hold.Step(b,pose,a,1.f/60);
      for (int s=0;s<2;++s) {
        assert(std::abs(Long(a[s].elbow-a[s].shoulder)-17.9f)<.05f && std::abs(Long(a[s].wrist-a[s].elbow)-11.8f)<.05f && std::abs(Long(a[s].tip-a[s].wrist)-12)<.05f);
        worst=std::max({worst,Depth(b,pose,a[s].wrist,b.palm),Depth(b,pose,(a[s].wrist+a[s].tip)*.5f,b.palm),Depth(b,pose,a[s].tip,b.palm*.8f)});
        if (!first) jump=std::max(jump,Long(a[s].wrist-last[s].wrist));
        last[s]=a[s];
      }
      deepest+=std::max(Depth(b,pose,a[0].wrist,b.palm),Depth(b,pose,a[1].wrist,b.palm))>2;
      V p,q; Nearest(a[0].wrist,a[0].tip,a[1].wrist,a[1].tip,p,q); crossed=std::max(crossed,b.palm*2-Long(p-q)); through+=b.palm*2-Long(p-q)>1.5f;
      first=false;
    }
  }
  std::printf("arms: %d of %d poses went in, worst after %.2f cm (%d beyond 2 cm), hands %.2f cm (%d late), biggest step %.2f cm\n",inside,total,worst,deepest,crossed,through,jump); std::fflush(stdout);
  assert(inside>total/10); assert(deepest<total/100); // only thrown across the round one's belly, further than his arm goes assert(through<total/50); // a hand thrown straight at the other one is late, never for long assert(jump<8);
  // A touch arrives, at any frame rate the spring lands without passing the mark.
  FArm a{{12,-1.5f,66},{21,-1,51},{24,3,40},{25,4,29}}; Touch(a,{13,17,92},1); assert(Long(a.tip-V{13,17,92})<6);
  for (float dt:{1.f/144,1.f/60,1.f/24}) { FSpring s; s.Step({},dt,26); float most=0; for (float t=0;t<1;t+=dt) most=std::max(most,s.Step({10,0,0},dt,26).x); assert(most<=10.01f && s.at.x>9.99f); }
}
