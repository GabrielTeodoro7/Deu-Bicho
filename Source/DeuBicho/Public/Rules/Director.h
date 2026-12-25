#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The night's director. Watches how the crew is doing and changes the night a few times, inside limits that keep it winnable.
// Same seed and same facts, same night. Ticks of 50 ms. Show the texts with UTF8_TO_TCHAR.
#include <algorithm>
namespace deubicho {
static_assert(sizeof("ç")==3, "Director.h needs UTF-8 literals: compile with /utf-8");
enum class EEvent : int { None, Flood, Intruder, TorchesOut, Promo, Doors, Impostor, ExitBlocked, Storm, Stranger, Contract, Virus };
enum class EPhase : int { Quiet, Omen, Live, Leaving };
enum class EVoice : int { Loudspeaker, Dom, Whisper };
enum class EFavour : int { ColdMeat, NoRunning, LightsOut };
// What the director may know. The caller fills it every tick.
struct Pulse {
  int alert=0;          // 0 calm, 1 looking for them, 2 chase
  int free=1,hurt=0;    // on their feet; on the floor or in the cage
  double food=0;        // delivered over required
  double calm=99;       // seconds since the last blow
  double split=0;       // cm between the two who are farthest apart
  int apart=-1;         // free member farthest from the rest, -1 when alone
  int shelf=-1;         // a shelf cell with food for the sale, -1 for none
  int absent=0;         // bit mask of the creatures not in the store tonight
  bool power=false,fading=false,evidence=false,dock=false; // dock: somebody is on it
  bool meat=false;      // the cold room still has its good meat
  bool dom=false;       // there is a contract to change (after they met)
};
struct EventInfo {
  double live,leave;    // seconds at full, seconds to fade
  int base,lean;        // weight; 1 presses a crew that is doing well, -1 helps one that is not
  EVoice voice;
  const char *omen,*line,*end;
};
inline constexpr EventInfo EventTable[]={
  {0,0,0,0,EVoice::Loudspeaker,"","",""},
  {80,15,10,1,EVoice::Loudspeaker,"Senhores clientes, o barulho de água é normal. A água, não.","Oferta relâmpago: leve o piso e ganhe o mar.","O ralo agradece a preferência."},
  {75,4,8,1,EVoice::Loudspeaker,"Um colaborador que não é da casa acaba de bater o ponto.","Visitante na loja. O crachá dele está em branco.","O visitante foi embora. A porta não abriu."},
  {18,1.5,10,1,EVoice::Loudspeaker,"As pilhas desta loja vencem hoje. Agora.","Lanternas em manutenção. Fiquem parados. Ele não vai ficar.","Pilha nova. Não perguntem de quem."},
  {60,3,11,0,EVoice::Loudspeaker,"Atenção: oferta válida enquanto durarem os clientes.","Comida em dobro na prateleira que está tocando. Ele também gosta de oferta.","Oferta encerrada. Obrigado por avisarem onde estavam."},
  {60,2,9,0,EVoice::Loudspeaker,"As portas foram treinadas para receber bem. Faltou a professora.","Portas automáticas em modo opinião própria.","As portas pediram desculpa. Uma delas mentiu."},
  {45,2,9,0,EVoice::Loudspeaker,"Contagem de clientes: um a mais do que entrou.","Um de vocês não pisca. Reparem.","Contagem corrigida. Ele levou o boné de lembrança."},
  {60,2,8,1,EVoice::Loudspeaker,"O caminhão está manobrando na Doca 07. Sem motorista.","Doca 07 interditada. A saída volta já. Vocês, não sabemos.","Doca 07 liberada. Cuidado com quem está no degrau."},
  {80,8,11,-1,EVoice::Loudspeaker,"Previsão do tempo para dentro da loja: sim.","Trovoada. Ninguém ouve vocês. Vocês não ouvem ninguém.","A chuva passou. Agora dá para ouvir tudo de novo."},
  {90,4,13,-1,EVoice::Whisper,"Psiu. Atrás do freezer. Não aponta nada para mim.","","Deixa. Eu peço para outro. Eu sempre peço."},
  {10,3,9,0,EVoice::Dom,"Aqui é o Dom. Achei uma letrinha miúda no nosso papel.","","Assinado com a pata de vocês. Eu guardei o molde."},
  {40,3,9,1,EVoice::Loudspeaker,"Atualizando o sistema da loja. Não desliguem os olhos.","O sistema está vendo vocês com os olhos novos.","Atualização concluída. Nada mudou. Podem conferir."},
};
inline constexpr int Events=int(sizeof(EventTable)/sizeof(EventTable[0]))-1;
inline constexpr const char* FavourLine[]={
  "Leva a carne da câmara fria para a doca. Esqueci uma coisa nela.",
  "Entrega comida na doca sem ninguém correr. Correr me acorda.",
  "Apaga a luz por vinte segundos. Quero lembrar como eu era."};
inline constexpr const char* FavourKept="Trato é trato. Olha o que eu deixei para vocês.";
inline constexpr const char* ContractLine[]={
  "Vocês estão dando dó. Tira três da conta. Dó eu não cobro. Ainda.",
  "Mais três de comida. Em troca, abato quatro da dívida. Sou um anjo."};

struct Director {
  static constexpr double Step=.05,First=70,Breath=45,Dark=18,Blocked=60,Last=20,LightsOut=20;
  static constexpr int Most[]={2,3,3,4},Quota=3,Relief=4,Reward=4; // events a night by mode; contract; food the stranger pays

  EEvent event=EEvent::None;
  EPhase phase=EPhase::Quiet;
  int target=-1;                    // Promo: shelf cell. Impostor: who is copied. Intruder: which creature
  EFavour favour=EFavour::ColdMeat;
  bool frees=false;                 // the stranger pays by opening the cage instead of with food
  bool kept=false;                  // his favour was done
  int quota=0,debt=0;               // Contract, to apply when it begins
  double tension=0;                 // 0 to 1

  void Start(unsigned seed,int how,double seconds) {
    *this={};
    rng=seed*2654435761u+97u;
    mode=std::clamp(how,0,3);
    scale=std::min(1.,seconds/600);
    length=int(seconds/Step);
    next=T(First+Roll(45));
  }
  bool On(EEvent e) const { return event==e && phase==EPhase::Live; }
  bool Began(EEvent e) const { return begun==e; }   // the tick its effect starts
  bool Ended(EEvent e) const { return ended==e; }   // the tick after its effect stops, whatever stopped it
  // 0 to 1. The flood takes its time to rise and to drain.
  double Strength() const {
    if (phase==EPhase::Live) return std::min(1.,age/(event==EEvent::Flood ? span*.7 : std::min(40.,span*.2)));
    return phase==EPhase::Leaving ? peak*(1-double(age)/span) : 0;
  }
  double Left() const { return phase==EPhase::Live ? (span-age)*Step : 0; }  // seconds, for the favour's clock
  double Water() const { return event==EEvent::Flood ? Strength() : 0; }
  double Hearing() const { return event==EEvent::Storm ? 1-.6*Strength() : 1; } // multiplies how far any noise carries
  bool Flash() const { return struck; }
  bool Dipping() const { return On(EEvent::Storm) && clock<dipEnds; }        // the lamps blink out for a second and a half
  bool Toggle() const { return On(EEvent::Doors) && age%100==0; }
  bool Lured() const { return On(EEvent::Promo) && age==span/2; }            // he comes to see who likes a bargain
  const char* Line() const {
    const auto& i=EventTable[int(event)];
    if (phase==EPhase::Omen) return i.omen;
    if (phase==EPhase::Leaving) return kept ? FavourKept : i.end;
    return event==EEvent::Stranger ? FavourLine[int(favour)] : event==EEvent::Contract ? ContractLine[quota>0] : i.line;
  }
  // Only the engine can tell: the favour was done, or somebody unmasked the double.
  void Finish() {
    if (!On(EEvent::Stranger) && !On(EEvent::Impostor)) return;
    kept=event==EEvent::Stranger;
    Leave();
  }
  void Force(EEvent e) { event=e; Set(EPhase::Omen,T0(4)); } // testing
  void Tick(const Pulse& p) {
    ++clock;
    struck=false;
    begun=EEvent::None;
    ended=pending;
    pending=EEvent::None;
    const double feel=std::min(1.,(p.alert==2 ? .6 : p.alert ? .25 : 0)+.25*p.hurt+(p.calm<20 ? .3 : 0));
    tension+=(feel-tension)*(feel>tension ? .01 : .002); // up in seconds, down in half a minute
    ++age;
    switch (phase) {
      case EPhase::Quiet:
        // Nobody needs a surprise while running, and a crew on its knees gets a moment first.
        if (clock>=next && told<Most[mode] && p.alert<2 && p.free>0 && tension<.75) Choose(p);
        return;
      case EPhase::Omen:
        if (age<span) return;
        if (!Fits(event,p)) { event=EEvent::None; phase=EPhase::Quiet; --told; Rest(); return; } // the moment passed
        Go(p);
        return;
      case EPhase::Live:
        if (On(EEvent::TorchesOut) && (p.alert==2 || p.fading || (lit && !p.power))) { Leave(); return; }
        if (On(EEvent::Stranger) && favour==EFavour::LightsOut) { off=p.power ? 0 : off+1; if (off>=T0(LightsOut)) { Finish(); return; } }
        if (On(EEvent::Storm)) {
          struck=clock>=flash;
          if (struck) { flash=clock+T0(3+Roll(6)); if (Roll(3)<1) dipEnds=clock+30; }
        }
        if (age>=span) Leave();
        return;
      case EPhase::Leaving:
        if (age<span) return;
        event=EEvent::None;
        phase=EPhase::Quiet;
        kept=false;
        Rest();
    }
  }
  // How well it is going, 0 to 1: food against the clock, nobody hurt, no fright lately.
  double Grip(const Pulse& p) const {
    const double ahead=p.food-double(clock)/length;
    return std::clamp(.55+.8*ahead+(p.calm>60 ? .1 : 0)-.3*p.hurt-.5*tension,0.,1.);
  }
  double Weight(EEvent e,const Pulse& p) const {
    if (told>=Most[mode] || !Fits(e,p)) return 0;
    const auto& i=EventTable[int(e)];
    const double grip=Grip(p);
    double w=i.base*(i.lean>0 ? .15+1.85*grip : i.lean<0 ? .15+1.85*(1-grip) : 1);
    if (e==EEvent::Impostor && p.split>1200) w*=2; // nobody saw where he had been
    if (e==EEvent::Stranger && p.hurt) w*=1.5;
    return w;
  }

private:
  unsigned rng=1;
  int mode=1,length=12000,clock=0,next=0,told=0,age=0,span=1,flash=0,dipEnds=0,off=0;
  double scale=1,peak=0;
  bool used[Events+1]={},lit=false,struck=false;
  EEvent begun=EEvent::None,ended=EEvent::None,pending=EEvent::None;
  double Roll(double most) { rng=1664525u*rng+1013904223u; return most*((rng^(rng>>16))&0xffff)/65536.; }
  static int T0(double seconds) { return int(seconds/Step); }
  int T(double seconds) const { return int(seconds*scale/Step); }
  // A favour, the torches and the contract keep their time; the rest shrinks with the shift.
  int Lasts(EEvent e) const { return e==EEvent::TorchesOut || e==EEvent::Contract ? T0(EventTable[int(e)].live) : T(EventTable[int(e)].live); }
  bool Fits(EEvent e,const Pulse& p) const {
    if (used[int(e)] && e!=event) return false;
    const int ahead=(phase==EPhase::Omen ? 0 : T0(6))+Lasts(e)+T0(EventTable[int(e)].leave);
    if (clock+ahead+T(Last)>length) return false; // nothing outlives the shift
    switch (e) {
      case EEvent::Intruder: return (p.absent&15)!=0;
      case EEvent::TorchesOut: return p.alert<2 && !p.fading;
      case EEvent::Promo: return p.shelf>=0;
      case EEvent::Impostor: return p.free>1 && p.apart>=0;
      case EEvent::ExitBlocked: return clock+ahead<=length*3/4 && !(p.dock && p.evidence && p.food>=1);
      case EEvent::Contract: return p.dom && mode!=3 && clock<length*3/5; // time to bring three more
      default: return true;
    }
  }
  void Choose(const Pulse& p) {
    double sum=0;
    for (int e=1;e<=Events;++e) sum+=Weight(EEvent(e),p);
    if (sum<=0) return;
    double at=Roll(sum);
    for (int e=1;e<=Events;++e) {
      const double w=Weight(EEvent(e),p);
      if (w<=0) continue;
      event=EEvent(e);
      if ((at-=w)<0) break;
    }
    used[int(event)]=true;
    ++told;
    Set(EPhase::Omen,T0(4+Roll(2)));
  }
  void Go(const Pulse& p) {
    Set(EPhase::Live,Lasts(event));
    begun=event;
    lit=p.power;
    if (event==EEvent::Promo) target=p.shelf;
    if (event==EEvent::Impostor) target=p.apart;
    if (event==EEvent::Storm) flash=clock+20;
    if (event==EEvent::Intruder) {
      int skip=int(Roll(4));
      for (int i=0;;i=(i+1)%4) if (p.absent&1<<i && skip--<=0) { target=i; break; }
    }
    if (event==EEvent::Stranger) {
      favour=p.meat && Roll(2)<1 ? EFavour::ColdMeat : p.power && Roll(2)<1 ? EFavour::LightsOut : EFavour::NoRunning;
      frees=p.hurt>0;
      off=0;
    }
    if (event==EEvent::Contract) {
      const bool more=Grip(p)>.5 && p.food<1; // whoever has filled the bag already is not asked to come back
      quota=more ? Quota : -Quota;
      debt=more ? -Relief : 0;
    }
  }
  void Leave() {
    peak=Strength();
    pending=event;
    Set(EPhase::Leaving,std::max(1,T0(EventTable[int(event)].leave)));
  }
  void Set(EPhase to,int ticks) { phase=to; span=ticks; age=0; }
  void Rest() { next=clock+T(Breath+Roll(50)); }
};
}
