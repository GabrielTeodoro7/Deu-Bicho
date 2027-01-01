#undef NDEBUG
#pragma GCC diagnostic error "-Wshadow"
#include "Rules/Lobby.h"
#include "Rules/Voices.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <set>
using namespace deubicho;
int main() {
  // Ready: alone at once; together everybody, three seconds, and one second thought stops it.
  { FMuster m; assert(m.Tick(.1,1,0)==EMuster::Waiting && m.Tick(.1,1,1)==EMuster::Go); }
  { FMuster m; assert(m.Tick(.1,7,3)==EMuster::Waiting); assert(m.Tick(.1,7,7)==EMuster::Counting);
    for (int i=0;i<20;++i) assert(m.Tick(.1,7,7)==EMuster::Counting);
    assert(m.Tick(.1,7,5)==EMuster::Waiting); assert(m.Tick(.1,7,7)==EMuster::Counting && m.left==FMuster::Count);
    m.Tick(1,7,7); assert(m.Tick(.1,15,7)==EMuster::Waiting);            // a friend arrives, not ready
    int steps=0; while (m.Tick(.1,15,15)!=EMuster::Go) assert(++steps<40);
    assert(steps>=29);
    assert(m.Tick(.1,0,0)==EMuster::Waiting); }                          // an empty car park starts nothing
  // Talk: only by those present, never twice before the pool is empty, never a wall of chatter.
  for (unsigned cast=1;cast<16;++cast) for (unsigned s=1;s<40;++s) {
    FSmallTalk t; t.seed=s; double at=0,lastAt=-99; std::set<int> heard; int said=0,before=-1;
    for (;at<600;at+=.1) {
      t.Age(.1);
      const int i=t.Tick(.1,cast);
      if (i<0) continue;
      assert((cast>>Talks[i].who&1) && (Talks[i].other<0 || (cast>>Talks[i].other&1)));
      assert(i!=before || TalkCount<2); assert(at-lastAt>=13.8);
      if (Talks[i].topic==ETopic::Any && heard.count(i)) heard.clear();
      heard.insert(i); before=i; lastAt=at; ++said;
    }
    if (cast==15) assert(said>=18 && said<=44);
  }
  { FSmallTalk t; int horn=0; for (double at=0;at<60;at+=.1) { t.Age(.1); horn+=t.Tick(.1,15,ETopic::Horn)>=0; } assert(horn>=2 && horn<=4); } // leaning on the horn for a minute
  for (const auto& t:Talks) { assert(std::strlen(t.line)<100 && (t.other>=0)==(*t.answer!=0) && t.other!=t.who); }
  // Inside the store: only what happened, begun by who it happened to, far apart, never in danger. No idle chatter.
  { FSmallTalk t; FBanter b; double at=0,lastAt=-99,scared=-99; int said=0; unsigned topics=0;
    const ETopic all[]={ETopic::Any,ETopic::Hush,ETopic::Packed,ETopic::Both,ETopic::Bars};
    for (int k=0;at<7200;at+=.05,++k) {
      const bool danger=k/2000%4==3; const auto what=all[k/700%5]; const unsigned who=1u<<(k/300%4);
      if (danger) scared=at;
      const int i=b.Step(.05,danger,who,15,what,t);
      if (i<0) continue;
      assert(!danger && Talks[i].topic==what && what!=ETopic::Any && (who>>Talks[i].who&1));
      assert(at>=FBanter::First-.1 && at-lastAt>=FBanter::Rest-.1 && at-scared>=FBanter::After-.1);
      lastAt=at; ++said; topics|=1u<<int(what);
    }
    std::printf("dentro da loja: %d conversas em 2 h\n",said); assert(said>=20 && said<=90 && topics>>int(ETopic::Hush)==15); }
  { FSmallTalk t; FBanter b; int i=-1; for (int k=0;k<4000 && i<0;++k) i=b.Step(.05,false,1,1,ETopic::Both,t); assert(i<0); } // nobody there to answer
  // A line here with no recording falls back to the made up voice. The number only changes when somebody records or writes one.
  int mute=0; const auto Voiced=[&](int who,const char* text) { for (const auto& t:Takes) if (t.who==who && !std::strcmp(t.text,text)) return; ++mute; std::printf("sem gravacao: %d \"%s\"\n",who,text); };
  for (const auto& t:Talks) { Voiced(t.who,t.line); if (t.other>=0) Voiced(t.other,t.answer); }
  assert(mute==28); // "Profissionais.", and the 27 inside the store
  // The sign: it takes a while, the first one is never him, and he is gone as soon as somebody really looks.
  int watchers=0, nights=4000;
  for (int n=1;n<=nights;++n) {
    FFirstSign f; f.Start(unsigned(n)); double at=0, first=-1; int begun=0, him=0; ESign before=ESign::None;
    for (;at<240;at+=.1) if (f.Tick(.1,false)) {
      if (first<0) { first=at; assert(f.now!=ESign::Watcher); }
      assert(f.now!=before); before=f.now; ++begun; him+=f.now==ESign::Watcher;
    }
    assert(first>34 && first<61 && begun>=2 && begun<=7 && him<=1); watchers+=him;
  }
  std::printf("quem espera 4 min ve o Fiscal no vidro em %.0f%% das noites\n",100.*watchers/nights);
  assert(watchers>nights*.3 && watchers<nights*.75);
  { FFirstSign f; f.now=ESign::Watcher; double t=0; while (f.now!=ESign::None) { f.Tick(.1,true); t+=.1; } assert(t>1 && t<1.4); }
  // Every bot always has somewhere to go that is not through the van.
  for (auto a:Strolls) { int ways=0; for (auto b:Strolls) ways+=(a.x!=b.x || a.y!=b.y) && ClearWalk(a,b); assert(ways>=2); assert(std::hypot(a.x-VanX,a.y-VanY)>VanRound); }
  assert(!ClearWalk({330,-600},{330,-1400}));
  std::puts("lobby ok");
}
