#undef NDEBUG
#include "Rules/V4.h"
#include <cassert>
#include <cstdio>
#include <iterator>
#include <string>
using namespace deubicho;
int main() {
  const auto f=V4::Film(); const float all=f.Length();
  assert(all>120 && all<200 && std::size(V4::Focus)==f.cuts.size());
  float t=0;
  for (size_t i=0;i<f.cuts.size();++i) { const auto& c=f.cuts[i]; assert(std::fabs(c.start-t)<.02f && c.length>.4f && c.fov>=20 && c.fov<=70); t=c.start+c.length;
    const auto& z=V4::Focus[i]; if (z.who) assert(z.d>80 && z.d2>80 && z.d<600); else if (!c.dark) assert(std::hypot(std::hypot(c.look.x-c.from.x,c.look.y-c.from.y),c.look.z-c.from.z)>10); }
  // Every line was recorded, and nobody talks over anybody.
  for (size_t i=0;i<f.says.size();++i) { const auto& s=f.says[i]; bool have=false; for (const auto& k:Takes) have|=k.who==s.who && !std::strcmp(k.text,s.text);
    if (!have) std::printf("  SEM GRAVACAO %d \"%s\"\n",s.who,s.text);
    assert(have);
    if (i+1<f.says.size()) assert(s.at+Seconds(s.who,s.text)<=f.says[i+1].at+.06f);
    assert(s.at+Seconds(s.who,s.text)<=all); }
  // In every cut whoever the lens is on is there, doing something, for all of it.
  for (size_t i=0;i<f.cuts.size();++i) for (int w=0;w<4;++w) { const float m=f.cuts[i].start+f.cuts[i].length/2; int here=0; for (const auto& s:V4::Steps) here+=s.who==w && s.at<=m && m<s.until;
    assert(here<=1); if (V4::Focus[i].who>>w&1) assert(here==1);
    if (here) { bool acts=false,looks=false; for (const auto& d:V4::Deeds) acts|=d.who==w && d.at>=f.cuts[i].start-.01f && d.at<=m; for (const auto& g:V4::Gazes) looks|=g.who==w && g.at>=f.cuts[i].start-.01f && g.at<=m; assert(acts && looks); } }
  // Nobody jumps inside a cut.
  for (const auto& a:V4::Steps) for (const auto& b:V4::Steps) if (a.who==b.who && std::fabs(a.until-b.at)<.002f && f.At(a.at+.001f)==f.At(b.at+.001f)) assert(std::hypot(a.to.x-b.from.x,a.to.y-b.from.y)<1);
  for (const auto& a:V4::Things) { assert(a.until>a.at && (a.who<0)==(*a.bone==0)); }
  int swings=0; bool on=true; float last=-9; for (float s=0;s<all;s+=.02f) { const bool now=V4::Level(V4::Shop,s)>.35f; if (now!=on) { on=now; swings+=s-last<.34f; last=s; } } // the shop lamps: never more than three flashes in a second
  assert(swings<=3);
  std::printf("v4: %.1f s, %zu planos, %zu falas, %zu passos\nv4 ok\n",all,f.cuts.size(),f.says.size(),std::size(V4::Steps));
}
