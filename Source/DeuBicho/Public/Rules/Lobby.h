#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

// The car park before the shift: who is ready, what they say to each other while they wait, and the first sign of him.
// Nothing in here can hurt anybody. Centimetres in the frame of the yard.
namespace deubicho {
// ------------------------------------------------------------------ the way in
enum class EMuster : std::uint8_t { Waiting, Counting, Go };
struct FMuster {
  static constexpr double Count=3;
  double left=-1;
  std::uint32_t people=0;
  // here and ready: one bit per player. Everybody, or nobody; whoever arrives or changes his mind stops the clock.
  EMuster Tick(double dt,std::uint32_t here,std::uint32_t ready) {
    const bool all=here!=0 && (ready&here)==here;
    if (!all || here!=people) left=-1;
    people=here;
    if (!all) return EMuster::Waiting;
    if (left<0) left=(here&(here-1))==0 ? 0 : Count; // alone there is nobody to wait for
    else left-=dt;
    return left<=0 ? EMuster::Go : EMuster::Counting;
  }
};

// ------------------------------------------------------------------ small talk
enum class ETopic : std::uint8_t { Any, Long, Horn, Radio, Tumble, Dance, Omen, Ready, Hatch, Hush, Packed, Both, Bars }; // what has just happened. The last four are inside the store: asking for silence, a locker with somebody in it, two paws on one product, hands on the lock
struct FTalk { ETopic topic; int who; const char* line; int other; const char* answer; }; // other -1: nobody answers
inline constexpr FTalk Talks[]={ // 0 Bandit, 1 Chonky, 2 Sneaky, 3 Sparky
  {ETopic::Any,0,"Todo mundo com lanterna?",3,"Depende do que você considera funcionando."},
  {ETopic::Any,1,"Posso levar um carrinho pra dentro?",2,"Pode levar o mercado inteiro, se conseguir."},
  {ETopic::Any,0,"Eu tenho um plano.",2,"Seu último plano terminou com a gente empurrando a van."},
  {ETopic::Any,3,"Não encosta nisso.",1,"Eu só ia lamber."},
  {ETopic::Any,1,"Alguém trouxe sacola?",0,"A gente é a sacola."},
  {ETopic::Any,2,"Aposto que eu entro e saio sem ninguém ver.",3,"Você tropeçou saindo da van."},
  {ETopic::Any,3,"Conferi a van. Três rodas estão ótimas.",0,"E a quarta?"},
  {ETopic::Any,1,"Tá sentindo cheiro de pão?",2,"Tô sentindo cheiro de encrenca."},
  {ETopic::Any,0,"Entrou, pegou, saiu. Simples.",3,"Você falou isso da última vez."},
  {ETopic::Any,2,"Se der ruim, eu nunca vi vocês.",1,"E o meu lanche, você viu?"},
  {ETopic::Long,1,"A gente vai entrar antes de vencer a comida?",0,"Quase."},
  {ETopic::Long,2,"Eu envelheci aqui fora.",3,"Quatro minutos. Eu cronometrei."},
  {ETopic::Long,3,"Quanto mais a gente espera, mais eu penso.",2,"Então para de pensar."},
  {ETopic::Horn,0,"Quer avisar o mercado inteiro?",-1,""},
  {ETopic::Horn,3,"Era pra ser uma missão silenciosa.",2,"Era."},
  {ETopic::Horn,2,"De novo. Mais alto. Acho que na lua não ouviram.",-1,""},
  {ETopic::Radio,1,"Essa é a minha música!",2,"É propaganda de colchão."},
  {ETopic::Radio,3,"Só pega essa estação desde 2009.",-1,""},
  {ETopic::Tumble,3,"Excelente preparação.",-1,""},
  {ETopic::Tumble,2,"Profissionais.",0,"Ninguém viu isso."},
  {ETopic::Tumble,1,"O carrinho tá bem?",-1,""},
  {ETopic::Dance,2,"Finalmente, alguém com talento.",-1,""},
  {ETopic::Dance,0,"Guarda essa energia pra correr.",1,"Isso é o meu aquecimento."},
  {ETopic::Omen,3,"Vocês viram isso?",0,"Isso o quê?"},
  {ETopic::Omen,1,"Tinha alguém ali.",2,"Era o seu reflexo."},
  {ETopic::Omen,2,"Aquela luz tava acesa.",3,"Estava."},
  {ETopic::Ready,0,"Chegou a hora.",-1,""},
  {ETopic::Ready,1,"Só mais uma coisa: eu tô com fome.",0,"É por isso que a gente veio."},
  {ETopic::Hatch,3,"Quem foi que deixou a mochila aberta?",1,"Ela tava com fome."},
  {ETopic::Hatch,0,"Pega só o que precisa.",1,"Preciso de tudo."},
  {ETopic::Hush,0,"Psiu. Ninguém faz barulho.",2,"Foi você. Eu vi a lata."}, // a can falls between the two lines, see AHappyMartState::Banter
  {ETopic::Hush,3,"Silêncio total a partir de agora.",0,"Durou bastante."},
  {ETopic::Hush,2,"Pisa leve, igual eu.",1,"Igual a essa lata?"},
  {ETopic::Hush,1,"Eu sou muito silencioso.",3,"Anotado. Junto com a lata."},
  {ETopic::Packed,1,"Chega pra lá que eu entro.",-1,""},
  {ETopic::Packed,2,"Tá ocupado? Eu espero. Rápido.",-1,""},
  {ETopic::Packed,0,"Esse armário era o meu plano.",-1,""},
  {ETopic::Packed,3,"Um armário, um guaxinim. Eu fiz a conta.",-1,""},
  {ETopic::Both,1,"Eu vi primeiro.",2,"Eu cheirei primeiro."},
  {ETopic::Both,0,"Esse é meu.",3,"Tem o seu nome? Não tem."},
  {ETopic::Both,3,"Pode largar. É o último.",1,"Por isso mesmo."},
  {ETopic::Both,2,"Eu pego, você carrega.",0,"Não é assim que divide."},
  {ETopic::Bars,3,"Direita afrouxa... ou é esquerda?",1,"Ele tá vindo. Escolhe um lado!"},
  {ETopic::Bars,0,"Fica calmo. Eu tô calmo. Quem tá tremendo é a grade.",-1,""},
  {ETopic::Bars,1,"Tô puxando! Tô puxando!",3,"Isso é a parede."},
  {ETopic::Bars,2,"Já abri pior que essa.",0,"Então abre pior e mais rápido."},
};
inline constexpr int TalkCount=int(sizeof(Talks)/sizeof(Talks[0]));
static_assert(TalkCount<=64);

struct FSmallTalk {
  std::uint64_t used=0;
  double quiet=6, waited=0;
  unsigned seed=1;
  unsigned Roll(unsigned n) { seed=seed*1664525u+1013904223u; return (seed>>16)%n; }
  // cast: which heroes stand here, one bit each. Returns an index into Talks, or -1. A thing that happened is answered soon, idle talk is rare.
  // first: which of them may be the one to begin.
  int Tick(double dt,std::uint32_t cast,ETopic happened=ETopic::Any,std::uint32_t first=~0u) {
    waited+=dt; quiet-=dt;
    const bool news=happened!=ETopic::Any;
    if (news ? quiet>9 : quiet>0) return -1;           // still talking about the last thing
    if (news && last==happened && since<20 && (since+=0,true)) return -1; // the horn is only funny once in a while
    const ETopic topic=news ? happened : waited>90 && Roll(3)==0 ? ETopic::Long : ETopic::Any;
    int fit[TalkCount], n=0;
    for (int pass=0;pass<2 && !n;++pass) {
      for (int i=0;i<TalkCount;++i) if (Talks[i].topic==topic && (cast&first)>>Talks[i].who&1 && (Talks[i].other<0 || (cast>>Talks[i].other&1)) && !(used>>i&1)) fit[n++]=i;
      if (!n && !pass) for (int i=0;i<TalkCount;++i) if (Talks[i].topic==topic && i!=said) used&=~(std::uint64_t(1)<<i); // heard them all: start over
    }
    if (!n) { if (!news) quiet=10; return -1; }
    said=fit[Roll(unsigned(n))];
    used|=std::uint64_t(1)<<said;
    quiet=14+Roll(12);
    if (news) { last=happened; since=0; }
    return said;
  }
  void Age(double dt) { since+=dt; }
private:
  int said=-1;
  ETopic last=ETopic::Any;
  double since=99;
};

// ------------------------------------------------------------------ inside the store
// The same talk, much rarer, and never while something real is after them.
struct FBanter {
  static constexpr double First=60, Rest=80, After=25, Patience=40; // s: the first one; between two; after a danger; how long the silence waits for one of the others to happen before somebody asks for it
  double wait=First;
  // Talk about what is happening now. Returns an index into Talks, or -1.
  int Step(double dt,bool danger,std::uint32_t first,std::uint32_t cast,ETopic what,FSmallTalk& talk) {
    talk.Age(dt);
    wait-=dt;
    if (danger) { wait=std::max(wait,After); return -1; }
    if (wait>(what==ETopic::Hush ? -Patience : 0) || what==ETopic::Any) return -1;
    talk.quiet=0;
    const int line=talk.Tick(0,cast,what,first);
    if (line>=0) wait=Rest+talk.Roll(50);
    return line;
  }
};

// ------------------------------------------------------------------ the first sign
enum class ESign : std::uint8_t { None, LightDies, Shadow, Chain, Speaker, Watcher, Count };
struct FFirstSign {
  double next=0, age=0, seen=0;
  ESign now=ESign::None;
  int count=0;
  bool watched=false;
  unsigned seed=1;
  void Start(unsigned s) { *this={}; seed=s|1u; next=35+Roll(25); }
  unsigned Roll(unsigned n) { seed=seed*1664525u+1013904223u; return (seed>>16)%n; }
  static constexpr double Length(ESign s) { return s==ESign::Watcher ? 9 : s==ESign::Shadow ? 3 : s==ESign::LightDies ? 2 : 1.5; }
  // looking: somebody has the glass in the middle of his eyes. Returns true when a sign has just begun.
  bool Tick(double dt,bool looking) {
    if (now!=ESign::None) {
      age+=dt;
      seen=looking ? seen+dt : 0;
      if (age>=Length(now) || (now==ESign::Watcher && seen>1.1)) { now=ESign::None; next=30+Roll(40); } // gone before anybody else turns round
      return false;
    }
    if ((next-=dt)>0) return false;
    if (count && !watched && Roll(4)==0) { now=ESign::Watcher; watched=true; }       // once a visit, never first, often never
    else { ESign s; do s=ESign(1+Roll(4)); while (s==was); now=s; }
    was=now; age=seen=0; ++count;
    return true;
  }
private:
  ESign was=ESign::None;
};

// ------------------------------------------------------------------ what stops a body. The store's front leans 29.4 degrees.
struct FBlock { float x,y,z,hx,hy,hz,yaw; bool camera; };
inline constexpr FBlock YardBlocks[]={
  {300,-1000,-20,1900,2300,20,0,true},                                  // the ground
  {330,-1010,95,92,196,95,-15,true},                                    // the van
  {556,-2711,310,591,62,310,60.5,true}, // FachadaE
  {889,-2097,310,107,75,310,60.5,true}, // FachadaPorta
  {1133,-1691,310,367,62,310,60.5,true}, // FachadaD
  {370,-1700,270,20,20,270,-10,false}, // TiPoste
  {-225,-373,180,138,7,185,-8,false}, // TiMuro
  {17,-351,70,41,65,70,-78,false}, // TiCarrinho
  {156,-680,51,66,52,51,12,false}, // TiEngradado
  {686,-1122,65,38,60,65,-60,false}, // TiCarrinho
  {-74,-132,18,34,28,24,-12,false}, // TiCaixote
  {110,-175,6,31,25,22,14,false}, // TiCaixote
  {-940,-1390,120,10,1950,120,0,false}, // CercaO
  {-334,-3340,120,606,10,120,0,false}, // CercaN
  {1600,-190,120,10,750,120,0,false}, // CercaL
  {-340,560,120,600,10,120,0,false}, // CercaS1
  {1300,560,120,300,10,120,0,false}, // CercaS2
  {630,567,120,370,18,120,0,false}, // Cancela
  {1455,-1082,186,338,38,186,60.5,true}, // MuroDoca
  {1359,-340,111,175,121,111,90,true}, // AbrigoCarrinhos
  {1092,-1540,41,85,25,41,60.5,false}, // Banco
  {1447,-872,72,126,57,74,56.5,false}, // Lixeira
  {-666,-2359,53,179,69,55,-8,false}, // Canteiro
  {1254,475,53,179,69,55,0,false}, // Canteiro
  {-892,-521,120,10,8,120,-78,false}, // PlacaVaga
  {961,-222,120,10,8,120,28,false}, // PlacaVaga
};
// ------------------------------------------------------------------ the van and the bots around it
struct FYardAt { float x,y; };
inline constexpr FYardAt Strolls[]={{20,-860},{560,-760},{520,-1260},{120,-1330},{-60,-1080},{360,-640},{480,-1420},{-200,-640},{-420,-900},{340,-420}};
inline constexpr int StrollCount=int(sizeof(Strolls)/sizeof(Strolls[0]));
inline constexpr float VanX=330, VanY=-1010, VanRound=235; // nobody walks through it
struct FRound { float x,y,r; };
inline constexpr FRound InTheWay[]={{VanX,VanY,VanRound},{156,-680,110},{686,-1122,100},{370,-1700,60},{17,-351,95},{-225,-373,160}}; // van, crate, cart, post, cart, wall
inline bool ClearWalk(FYardAt a,FYardAt b) {
  const float dx=b.x-a.x, dy=b.y-a.y, l2=dx*dx+dy*dy;
  for (const auto& o:InTheWay) {
    const float t=l2>0 ? std::clamp(((o.x-a.x)*dx+(o.y-a.y)*dy)/l2,0.f,1.f) : 0;
    if (std::hypot(a.x+dx*t-o.x,a.y+dy*t-o.y)<=o.r) return false;
  }
  return true;
}
}
