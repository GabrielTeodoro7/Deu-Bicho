#undef NDEBUG
#pragma GCC diagnostic error "-Wshadow"
#include "Rules/Cinema.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <map>
#include <set>
#include <string>
using namespace deubicho;
static int Letters(const char* s) { int n=0; for (;*s;++s) n+=(*s&0xc0)!=0x80; return n; }
static void Check(const char* name,const FFilm& f,float low,float high) {
  std::printf("%-22s %6.1f s, %zu cortes, %zu falas\n",name,f.Length(),f.cuts.size(),f.says.size());
  assert(f.Length()>=low && f.Length()<=high);
  float t=0;
  for (const auto& c:f.cuts) {
    assert(std::fabs(c.start-t)<.01f && c.length>.5f && c.length<20); t+=c.length;
    if (c.dark) continue;
    const float d=std::hypot(std::hypot(c.look.x-c.from.x,c.look.y-c.from.y),c.look.z-c.from.z);
    assert(d>10 && c.fov>=20 && c.fov<=70 && c.fov2>=20 && c.from.z>4 && c.to.z>4);
  }
  // Every line has time to be read before the next one, and before its cut ends.
  for (size_t i=0;i<f.says.size();++i) {
    const auto& s=f.says[i]; const int k=f.At(s.at); const auto& c=f.cuts[k];
    assert(!c.dark);
    float until=c.start+c.length+.25f; if (i+1<f.says.size()) until=std::min(until,f.says[i+1].at);
    const float need=.35f+Letters(s.text)*.043f;
    if (*s.text && until-s.at<need) { std::printf("  CURTA: \"%s\" tem %.1f s, precisa %.1f\n",s.text,until-s.at,need); assert(false); }
  }
  // Whoever speaks on screen has been placed in that place.
  std::map<int,EPlace> where;
  std::vector<std::pair<float,int>> order;
  for (const auto& a:f.acts) { assert(a.at<=f.Length()); assert(a.who<=Role::Fiscal); }
  for (const auto& s:f.says) if (s.who<4) {
    bool here=false; for (const auto& a:f.acts) if (a.who==s.who && a.at<=s.at+.01f && f.cuts[f.At(a.at+.001f)].place==f.cuts[f.At(s.at)].place) here=true;
    if (!here) std::printf("  FORA DE CENA: %d \"%s\"\n",s.who,s.text);
    assert(here);
  }
}
int main() {
  const auto zero=EpisodeZero();
  Check("episodio zero",zero,200,290);
  Check("entrada",TheEntrance(),25,75);
  for (int home=1;home<16;++home) for (int seen=0;seen<2;++seen) {
    const auto e=TheEscape(home,seen!=0);
    if (home==15) Check(seen ? "fuga com ele olhando" : "fuga dos quatro",e,20,45); else assert(e.Length()>15 && e.Length()<35);
    for (const auto& a:e.acts) assert(a.who==Role::Fiscal || (home>>a.who&1)); // nobody left behind is in the van
    for (const auto& s:e.says) assert(home>>s.who&1);
    if (home!=15) for (const auto& s:e.says) assert(!std::strstr(s.text,"perfeito"));
  }
  { const auto three=TheEscape(7,false,7); bool perfect=false,empty=false; for (const auto& s:three.says) { assert(s.who!=Role::Sparky); perfect|=std::strstr(s.text,"perfeito")!=nullptr; empty|=std::strstr(s.text,"sobrando")!=nullptr; } assert(perfect && !empty); } // three went in and three came out
  Check("volta para casa",TheReturn(),15,30);
  Check("gancho do Dom",TheHook(),10,25);
  bool seen[4]{}; for (const auto& s:zero.says) if (s.who<4) seen[s.who]=true; for (bool b:seen) assert(b);
  int pea=0; for (const auto& s:zero.says) pea+=std::strstr(s.text,"ervilha")!=nullptr; assert(pea);
  std::puts("cinema ok");
}
