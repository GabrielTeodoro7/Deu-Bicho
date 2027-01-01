#include "Rules/Parrot.h"
#include <cassert>
#include <cstdio>
using namespace deubicho; using P=FParrot; using W=std::vector<std::int16_t>;
static W tone(double seconds,double level,double hz=220) { W w(std::size_t(seconds*P::Rate)); for (std::size_t i=0;i<w.size();++i) w[i]=std::int16_t(level*1.41421*std::sin(i*hz*6.2831853/P::Rate)*(.75+.25*std::sin(i*5*6.2831853/P::Rate))); return w; }
static int feed(P& p,const W& w,bool caught=false,int step=317) { int kept=0; for (std::size_t i=0;i<w.size();i+=step) kept+=p.Hear(&w[i],int(std::min<std::size_t>(step,w.size()-i)),caught); return kept; }
static double rms(const W& w) { double s=0; for (const auto v:w) s+=double(v)*v; return std::sqrt(s/std::max<std::size_t>(1,w.size())); }
int main() {
  P p;
  assert(!feed(p,tone(20,200)) && !p.Any());                       // the room is not a voice
  assert(!feed(p,tone(.15,2500)) && !feed(p,W(8000)) && !p.Any()); // nor is a click
  assert(feed(p,tone(1.2,2000))+feed(p,W(8000))==1 && p.Last().kind==ETake::Talk);
  assert(std::abs(double(p.Last().wave.size())/P::Rate-1.3)<.2);   // what was said, without the silence round it
  assert(feed(p,tone(1.2,2000),true)+feed(p,W(8000),true)==1 && p.Last().kind==ETake::Plea);
  assert(feed(p,tone(1.2,9000))+feed(p,W(8000))==1 && p.Last().kind==ETake::Scream);
  const int pieces=feed(p,tone(20,2000)); assert(pieces>=6 && pieces<=7 && int(p.Last().wave.size())<=P::Most); // somebody who never stops talking
  for (int k=0;k<9;++k) { feed(p,tone(1,2000+k)); feed(p,W(8000)); }
  assert(p.Pick(ETake::Scream,7)->kind==ETake::Scream && p.Pick(ETake::Plea,3)->kind==ETake::Plea);
  // one way or the other, the same pieces whatever the size of the gulps
  P a,b; W talk=tone(1.1,3000); talk.resize(talk.size()+9000); feed(a,talk,false,97); feed(b,talk,false,1600); assert(a.Last().wave==b.Last().wave);
  // over the net and back: a small packet, and still him
  const W& said=p.Last().wave; const auto sent=P::Pack(said); const W back=P::Unpack(sent.data(),int(sent.size()));
  assert(sent.size()<=24000 && sent.size()*2<=said.size()+1 && std::abs(double(back.size())-double(said.size()))<=2);
  double ab=0,aa=0,bb=0; for (std::size_t i=0;i<back.size() && i<said.size();++i) { ab+=double(said[i])*back[i]; aa+=double(said[i])*said[i]; bb+=double(back[i])*back[i]; }
  std::printf("ida e volta: %zu bytes, semelhanca %.3f\n",sent.size(),ab/std::sqrt(aa*bb)); assert(ab/std::sqrt(aa*bb)>.97);
  assert(P::Unpack(nullptr,0).empty() && P::Pack({}).empty() && P::Ghost({}).empty());
  // whispered or shouted it comes back as loud, never clipped, and the cut one stops short without a click
  const W soft=P::Ghost(tone(1,900)),hard=P::Ghost(tone(1,12000)),cut=P::Ghost(tone(1,3000),.55);
  assert(std::abs(rms(soft)/rms(hard)-1)<.05 && cut.size()==std::size_t(.55*P::Rate) && std::abs(cut.back())<300 && std::abs(cut.front())<300);
  p.Forget(); assert(!p.Any() && !p.Pick(ETake::Talk,0));
  std::puts("parrot ok");
}
