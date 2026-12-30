#undef NDEBUG
// The 30/12 batch: radio (right direction mostly, hisses up close, 25 m reach), security monitors (5 s safe, then he
// looks back, certain within 35 s), holding hands (slower, a grab drags the other unless he lets go within 1 s) and
// the Fiscal with his torch off (20 s, 2 min apart, never in the opening or a chase).
#include "Rules/Radio.h"
#include "Rules/Monitors.h"
#include "Rules/Hands.h"
#include "Rules/Stalk.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  { Radio r; r.Start(3); int right=0,n=0;
    for (int i=0;i<8000;++i) { const double a=i%8*M_PI/4; const int s=r.Direction(10*std::cos(a),10*std::sin(a)); assert(s>=0 && s<8); right+=s==i%8; ++n; }
    std::printf("rádio certo %.0f%%\n",100.*right/n); assert(right>n*3/4 && right<n);
    assert(r.Direction(30,0)==-1 && Radio::Noise(12)==0 && Radio::Noise(0)==80 && Radio::Noise(5)>Radio::Noise(8)); }
  { int total=0,worst=0;
    for (unsigned s=1;s<=2000;++s) { Monitors m; m.Start(s); int t=0; while (!m.Watch()) ++t; assert(t>=Monitors::Grace && t<=Monitors::Grace+Monitors::Ramp); total+=t; worst=t>worst ? t : worst; assert(!m.Watch()); }
    std::printf("câmeras: ele olha de volta em %.1f s em média, no máximo %.1f s\n",total/2000.*.05,worst*.05);
    Monitors m; m.Start(1); for (int t=0;t<Monitors::Grace;++t) assert(!m.Watch()); m.Leave(); assert(m.watched==Monitors::Grace); }
  { Hands h; assert(h.Take(0,1) && !h.Take(2,3) && h.Speed(0)==Hands::Walk && h.Speed(2)==1);
    assert(h.Grab(1)==0); for (int t=0;t<Hands::LetGo-1;++t) assert(!h.Step(false)); assert(h.Step(false) && !h.Holding(0)); // held on: caught too
    h.Take(2,3); assert(h.Grab(3)==2); assert(!h.Step(true) && !h.Holding(2));                // let go in time
    assert(h.Grab(0)==-1 && !h.Take(1,1)); }
  { for (unsigned s=1;s<=500;++s) { Stalk k; k.Start(s); int on=0,last=-1,runs=0,run=0;
      for (int t=0;t<20*60*15;++t) { const bool chasing=t%3000<200; const bool off=k.Step(t,chasing);
        if (off) { assert(!chasing && t>=Stalk::Opener); if (!run) { assert(last<0 || t-last>=Stalk::Gap); ++runs; } ++run; ++on; }
        else if (run) { assert(run<=Stalk::Long); run=0; last=t; } }
      assert(runs>=2 && runs<=6); (void)on; }
    assert(Stalk::Heard(5,true) && !Stalk::Heard(7,true) && !Stalk::Heard(1,false)); }
  std::puts("NightToolsHarness: radio, monitors, holding hands and the dark Fiscal, each with its cost");
}
