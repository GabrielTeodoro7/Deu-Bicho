#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The store gets into the screen. It lies, it never touches the rules: no number here is a real one, and nobody loses their paws for it.
#include <algorithm>
namespace deubicho {
// Falha: the picture tears. ReciboReescrito: the mission slip changes its words. AvisoFalso: a warning about nothing. RostoNasTVs: a face on every set.
// NomeDoJogador: the receipt prints their name. BateriaMente: the battery shows `lie`. Possessao: all of it, stronger the worse the night is going.
enum class EVirus : unsigned char { None, Falha, ReciboReescrito, AvisoFalso, RostoNasTVs, NomeDoJogador, BateriaMente, Possessao, Count };
struct Glitch {
  EVirus kind=EVirus::None;
  int target=-1,start=0,length=0; // member who sees it; ticks
  int lie=0;                      // BateriaMente: 0 to 100
  double strength=0;              // 0 to 1
};
struct Virus {
  static constexpr int Length[]={0,14,120,70,60,90,80,20}; // ticks. The two that cover the picture, Falha and Possessao, last a second at most
  static constexpr int First=1400,Gap=700,Spread=900;      // 70 s of calm, then 35 to 80 s apart
  // So it frightens without wearing them out, outbreak included: 4 s of nothing after each one,
  // 12 s before the same raccoon is fooled again, 30 s between two that cover the whole picture.
  static constexpr int Rest=80,Again=240,Blind=600;
  Glitch now;
  void Start(unsigned seed) { *this={}; rng=seed*2654435761u+4242u; next=First+Roll(Spread); }
  bool On(int tick) const { return now.kind!=EVirus::None && tick<now.start+now.length; }
  static constexpr bool Covers(int kind) { return kind==int(EVirus::Falha) || kind==int(EVirus::Possessao); }
  // fair: one bit for each member free to be fooled: on their feet, not held, not helping, not chased. outbreak: the director's event.
  void Tick(int tick,unsigned fair,double tension,bool outbreak) {
    if (now.kind!=EVirus::None && (tick>=now.start+now.length || !(fair>>now.target&1))) { now={}; ended=tick; next=std::max(next,tick+40); }
    if (outbreak && next>tick+160) next=tick+80+Roll(80);
    if (tick<next || tick<ended+Rest || now.kind!=EVirus::None) return;
    unsigned ok=0;
    for (int i=0;i<4;++i) if ((fair>>i&1) && tick>=fooled[i]+Again) ok|=1u<<i;
    if (!ok) return;
    int who=Roll(4);
    while (!(ok>>who&1)) who=(who+1)%4;
    int kind=1+Roll(int(EVirus::Count)-1);
    if (kind==last) kind=1+kind%(int(EVirus::Count)-1); // never the same twice in a row
    if (Covers(kind) && tick<covered+Blind) { // too soon for another blinding one: one of the quiet five, still not the last
      kind=2+Roll(5);
      if (kind==last) kind=2+(kind-1)%5;
    }
    last=kind; fooled[who]=tick;
    if (Covers(kind)) covered=tick;
    now={EVirus(kind),who,tick,Length[kind],Roll(101),std::clamp(.35+.65*tension,0.,1.)};
    next=tick+(outbreak ? 100+Roll(100) : Gap+Roll(Spread));
  }
private:
  unsigned rng=1;
  int next=First,last=0,ended=-100000,covered=-100000;
  int fooled[4]={-100000,-100000,-100000,-100000};
  int Roll(int n) { rng=1664525u*rng+1013904223u; return int((rng^(rng>>16))%unsigned(n)); }
};
}
