#pragma once
#include "../HeistSession.h"
#include <algorithm>
#include <cstdint>

// The disaster report: what each of the four really did tonight. Every number comes from the session, none is made up.
namespace deubicho {
enum class ETitle : uint8_t { Tourist, Alarm, Regular, Doormat, Courier, Medic, Locksmith, Bait, Marathon };
inline constexpr struct { const char* name; const char* line; } TitleText[]={
  {"SÓ VIM OLHAR","Entrou, passeou, foi embora. %d metros de passeio."},
  {"ALARME AMBULANTE","%d barulhos. O Fiscal agradece a companhia."},
  {"CLIENTE PREFERENCIAL","Preso %d vez(es). Já tem cartão fidelidade da jaula."},
  {"TAPETE DA ENTRADA","Caiu %d vez(es). O chão já sabe o nome dele."},
  {"ENTREGADOR DO MÊS","%d de comida na doca. Sem gorjeta."},
  {"SAMU DE RABO LISTRADO","Levantou %d amigo(s) do chão."},
  {"CHAVEIRO 24 HORAS","Abriu a jaula %d vez(es). Não cobrou a visita."},
  {"ISCA OFICIAL","%d segundos com o Fiscal no cangote."},
  {"MARATONISTA DO CORREDOR 3","%d metros. A maioria na direção errada."},
};
enum EFeat : uint32_t {
  RealBug=1, FalseFriend=2, Overtime=4, JustBread=8, Cancelled=16, LastRaccoon=32,
  FlyingCart=64, PerfectPlan=128, NoNoise=256, DomSad=512, FamilyFirst=1024
};
inline constexpr struct { const char* name; const char* line; } FeatText[]={
  {"Deu Bicho Mesmo","Ninguém voltou."},
  {"Amigo da Onça","Fugiram, e alguém ficou na jaula."},
  {"CLT do Crime","Saíram depois das 5h. Hora extra não paga."},
  {"Só Vim Comprar Pão","Entregaram exatamente o que faltava."},
  {"CPF Cancelado","O mesmo guaxinim preso três vezes numa noite."},
  {"O Último Guaxinim","Um só chegou na doca."},
  {"Carrinho Voador","O Fiscal conheceu o carrinho pela canela."},
  {"Plano Infalível","Ninguém caiu, ninguém foi preso."},
  {"Não Era Para Fazer Barulho","Quinze barulhos do mesmo guaxinim."},
  {"Dom Guaxin Está Decepcionado","A noite acabou com zero comida na doca."},
  {"A Família Vem Primeiro","Todos em casa, com metade a mais na mesa."},
};
inline constexpr int Feats=int(sizeof(FeatText)/sizeof(FeatText[0]));

struct FDisaster {
  struct FTally { int downs=0, cages=0, raised=0, freed=0, noise=0, food=0; double metres=0, hunted=0; };
  struct FAward { ETitle title=ETitle::Tourist; int value=0; };
  FTally Of[4];
  bool cart=false;
  void Noise(int m) { if (m>=0 && m<4) ++Of[m].noise; }
  void Walk(int m,double cm) { if (m>=0 && m<4 && cm>0 && cm<200) Of[m].metres+=cm/100; } // farther than that is a teleport
  // Once per rules tick, after it. hunted: who he is chasing, -1 for nobody.
  void Watch(const FHeistSession& g,int hunted,double dt) {
    for (int i=0;i<g.Humans;++i) {
      const auto& c=g.Crew[i];
      const auto was=before[i];
      const bool lay=was==ECrewStatus::Downed || was==ECrewStatus::Bleeding;
      if (c.Fallen() && !lay && was!=ECrewStatus::Carried) ++Of[i].downs;
      Of[i].cages=c.jailed;
      if (c.helper>=0) helper[i]=c.helper;
      const bool up=c.Standing() || c.state==ECrewStatus::Recovering;
      if (up && helper[i]>=0) {
        if (lay) ++Of[helper[i]].raised;
        if (was==ECrewStatus::Captured) ++Of[helper[i]].freed;
      }
      if (up) helper[i]=-1;
      Of[i].food=g.Bags[i].Delivered;
      before[i]=c.state;
    }
    if (hunted>=0 && hunted<4) Of[hunted].hunted+=dt;
  }
  // What stood out most, measured in "enough to be remembered for it". No two share a title while there are others to give.
  void Judge(int count,FAward (&out)[4]) const {
    bool taken[9]{}, done[4]{};
    for (int turn=0;turn<count;++turn) {
      double best=0; int who=-1, what=0;
      for (int i=0;i<count;++i) if (!done[i]) for (int t=1;t<9;++t) if (!taken[t]) {
        const double s=Value(i,t)/Enough[t];
        if (s>=1 && s>best) { best=s; who=i; what=t; }
      }
      if (who<0) break;
      taken[what]=done[who]=true;
      out[who]={static_cast<ETitle>(what),int(Value(who,what))};
    }
    for (int i=0;i<count;++i) if (!done[i]) out[i]={ETitle::Tourist,int(Of[i].metres)};
  }
  uint32_t Earned(const FHeistSession& g,double hour) const {
    const bool won=g.Round.Result==EHeistResult::Won;
    int home=0,jailed=0,downs=0,cages=0,worst=0,loudest=0;
    for (int i=0;i<g.Humans;++i) {
      home+=g.Crew[i].state==ECrewStatus::Extracted || g.Crew[i].Standing();
      jailed+=g.Crew[i].state==ECrewStatus::Captured;
      downs+=Of[i].downs; cages+=Of[i].cages;
      worst=std::max(worst,Of[i].cages); loudest=std::max(loudest,Of[i].noise);
    }
    const int got=g.TotalDelivered(), need=g.Round.LootTarget;
    uint32_t f=0;
    if (g.Outcome==EEscape::Defeat) f|=RealBug;
    if (won && jailed) f|=FalseFriend;
    if (won && hour>=29) f|=Overtime;
    if (won && got==need) f|=JustBread;
    if (worst>=3) f|=Cancelled;
    if (won && g.Humans>1 && home==1) f|=LastRaccoon;
    if (cart) f|=FlyingCart;
    if (won && !downs && !cages) f|=PerfectPlan;
    if (loudest>=15) f|=NoNoise;
    if (!won && !got) f|=DomSad;
    if (won && home==g.Humans && got*2>=need*3) f|=FamilyFirst;
    return f;
  }
private:
  static constexpr double Enough[9]={1,6,1,2,4,1,1,20,450};
  double Value(int i,int t) const {
    const auto& o=Of[i];
    const double v[9]={0,double(o.noise),double(o.cages),double(o.downs),double(o.food),double(o.raised),double(o.freed),o.hunted,o.metres};
    return v[t];
  }
  ECrewStatus before[4]{};
  int helper[4]={-1,-1,-1,-1};
};
}
