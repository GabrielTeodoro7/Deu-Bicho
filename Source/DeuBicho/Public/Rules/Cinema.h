#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <vector>
#include "Rules/Voices.h"

// The films, played live with the game's own models. A film is a list of cuts; everything after a Cut happens inside it.
// Centimetres in the frame of each place. A facing of 90 looks to +Y, where the cameras of the sets stand.
namespace deubicho {
enum class EPlace : std::uint8_t { Kitchen, Street, Yard, Store, Burrow, Office, Count };
// 0 to 3 are the heroes in the order of the poster.
namespace Role { enum : int { Bandit, Chonky, Sneaky, Sparky, Fiscal, Kid, Voice, Dom, All }; }
enum class EMood : std::uint8_t { Says, Asks, Shouts, Mutters, Laughs };
struct FSpot { float x=0,y=0,z=0; };
struct FCut { float start,length; EPlace place; FSpot from,to,look,look2; float fov,fov2,roll=0,shake=0; bool dark=false, bolted=false; }; // bolted: only the aim follows the face, there is a shelf over the lens
struct FAct { float at; int who; const char* clip; float x,y,z,face; float x2,y2; float over; };        // over 0: stands there
struct FSay { float at; int who; const char* text; EMood mood; };
struct FPut { float at; const char* prop; FSpot from; float yaw; FSpot to; float yaw2; float over,arc; bool gone=false; };
struct FCue { float at; const char* name; float volume; bool music; };                                    // music "" stops it dead
struct FCard { float at,length; const char* big; const char* small; };
struct FLamp { float at; int who; bool on; };

// How long a line sounds. Kid, announcer and Dom have made up voices: the longest file of each.
inline float Seconds(int who,const char* text) {
  for (const auto& t:Takes) if (t.who==who && std::strcmp(t.text,text)==0) return t.seconds;
  return who==Role::Voice ? 2 : who==Role::Dom ? 3.1f : 1.2f;
}
// And how long it takes to read.
inline float Reading(const char* s) { int n=0; for (;*s;++s) n+=(*s&0xc0)!=0x80; return .36f+n*.043f; }

struct FFilm {
  std::vector<FCut> cuts; std::vector<FAct> acts; std::vector<FSay> says; std::vector<FPut> puts; std::vector<FCue> cues; std::vector<FCard> cards; std::vector<FLamp> lamps;
  float Length() const { return cuts.empty() ? 0 : cuts.back().start+cuts.back().length; }
  int At(float t) const { int c=-1; for (const auto& k:cuts) { if (t<k.start) break; ++c; } return c; }

  FCut& Cut(EPlace p,float len,FSpot from,FSpot look,float fov=45) { cuts.push_back({Length(),len,p,from,from,look,look,fov,fov}); return cuts.back(); }
  FCut& Dolly(EPlace p,float len,FSpot from,FSpot to,FSpot look,FSpot look2,float fov=45,float fov2=0) { cuts.push_back({Length(),len,p,from,to,look,look2,fov,fov2>0 ? fov2 : fov}); return cuts.back(); }
  void Black(float len) { cuts.push_back({Length(),len,cuts.empty() ? EPlace::Kitchen : cuts.back().place,{},{},{1,0,0},{1,0,0},45,45}); cuts.back().dark=true; }
  void Act(float at,int who,const char* clip,float x,float y,float face,float z=0) { acts.push_back({T(at),who,clip,x,y,z,face,x,y,0}); }
  void Walk(float at,int who,const char* clip,float x,float y,float x2,float y2,float over,float face) { acts.push_back({T(at),who,clip,x,y,0,face,x2,y2,over}); }
  void Say(float at,int who,const char* text,EMood mood=EMood::Says) { says.push_back({T(at),who,text,mood}); }
  // Speech is chained by the recordings, so a new take never overlaps the next one. All of it in seconds of the present cut.
  float Quiet() const { return says.empty() ? 0 : says.back().at+Seconds(says.back().who,says.back().text)-T(0); } // the last voice stops
  float Then(float gap,int who,const char* text,EMood mood=EMood::Says) { // gap after it, or after the cut
    const float at=says.empty() ? gap : std::max({gap,Quiet()+gap,says.back().at+Reading(says.back().text)-T(0)});
    Say(at,who,text,mood); return at;
  }
  void Till(float after) { cuts.back().length=std::max({cuts.back().length,Quiet()+after,says.back().at+Reading(says.back().text)-T(0)}); } // call it last: the cut waits for the voice
  void Put(float at,const char* prop,FSpot p,float yaw=0) { puts.push_back({T(at),prop,p,yaw,p,yaw,0,0}); }
  void Move(float at,const char* prop,FSpot a,float yaw,FSpot b,float yaw2,float over,float arc=0) { puts.push_back({T(at),prop,a,yaw,b,yaw2,over,arc}); }
  void Away(float at,const char* prop) { puts.push_back({T(at),prop,{},0,{},0,0,0,true}); }
  void Hear(float at,const char* name,float volume=1) { cues.push_back({T(at),name,volume,false}); }
  void Music(float at,const char* name,float volume=.8f) { cues.push_back({T(at),name,volume,true}); }
  void Card(float at,float len,const char* big,const char* small="") { cards.push_back({T(at),len,big,small}); }
  void Lamp(float at,int who,bool on) { lamps.push_back({T(at),who,on}); }
private:
  float T(float at) const { return (cuts.empty() ? 0 : cuts.back().start)+at; }
};

// Where things are in the car park. The van sleeps in the third bay, its hatch to the store.
namespace Yard {
  inline constexpr float VanX=330, VanY=-1010, VanYaw=-15, DoorX=828, DoorY=-2063, InX=.87f, InY=-.49f; // In: the way into the store
}

inline FFilm EpisodeZero() {
  using P=EPlace; using M=EMood; using namespace Role;
  FFilm f; float q=0;
  // ---------------------------------------------------------------- 1. the last pea
  f.Black(1.8f); f.Hear(.2f,"Ronco");
  f.Dolly(P::Kitchen,3.2f,{20,20,10},{-15,-10,12},{-20,45,10},{-55,-5,12},38);
  f.Music(0,"TemaErvilha",.9f); f.Put(0,"Geladeira",{-80,-92,0}); f.Put(0,"GeladeiraPorta",{-111,-72,0}); f.Put(0,"Ervilha",{-80,-86,90});
  f.Walk(0,Chonky,"PassoDramatico",-15,70,-62,-8,3.2f,-110);
  f.Dolly(P::Kitchen,1.5f,{-72,-52,90},{-70,-46,92},{-64,-8,90},{-64,-8,92},36); f.Act(0,Chonky,"FurtivoParado",-64,-8,-100);
  f.Cut(P::Kitchen,1.9f,{-158,-10,92},{-92,-58,82},42); f.Act(0,Chonky,"AbrirPorta",-66,-18,-100); f.Move(.6f,"GeladeiraPorta",{-111,-72,0},0,{-111,-72,0},112,1.0f); f.Hear(.5f,"GeladeiraAbre");
  f.Cut(P::Kitchen,1.7f,{-80,-88,96},{-68,-8,90},46).bolted=true; f.Act(0,Chonky,"Encantado",-68,-14,-95); f.Hear(0,"GeladeiraZumbido",.4f);
  f.Dolly(P::Kitchen,2.1f,{-46,22,120},{-72,-34,100},{-80,-88,92},{-80,-88,91},44,26); f.Music(1.3f,""); f.Hear(1.3f,"Corte");
  f.Cut(P::Kitchen,2.9f,{-80,-90,96},{-68,-8,88},46).bolted=true; f.Act(0,Chonky,"Parado",-68,-16,-95); f.Act(.3f,Chonky,"OlharTras",-68,-16,-95); f.Act(1.5f,Chonky,"Beliscar",-70,-24,-95);
  f.Cut(P::Kitchen,1.9f,{-8,-20,16},{-78,-72,12},40); f.Move(0,"Ervilha",{-76,-60,80},0,{-58,-46,2},400,.55f); f.Move(.55f,"Ervilha",{-58,-46,2},0,{-92,-84,2},900,1.3f,9); f.Hear(.45f,"ErvilhaQuica");
  f.Dolly(P::Kitchen,1.0f,{-52,46,70},{0,170,168},{-68,-20,70},{-68,-30,40},52,58).roll=6; f.Act(0,Chonky,"Joelhos",-68,-18,80); f.Say(.1f,Chonky,"Nããão!",M::Shouts); f.Till(.3f); f.Music(0,"TemaErvilha",.7f);
  f.Cut(P::Kitchen,1.0f,{-20,150,92},{-40,0,62},44); f.Act(0,Chonky,"JoelhosGrito",-72,-26,-100); f.Music(.1f,""); f.Walk(0,Sneaky,"Andar",50,48,2,14,.5f,-150); f.Act(.5f,Sneaky,"CruzarBracos",2,14,-158);
  f.Then(.3f,Sneaky,"Calma, calma, pra ver se eu tô entendendo. Você tá chorando por uma ervilha?",M::Asks); f.Then(.15f,Chonky,"Era tudo que a gente tinha!",M::Shouts); f.Till(.4f);
  f.Black(2.2f); f.Card(.1f,2.0f,"GATEON GAMES","apresenta"); f.Hear(.1f,"TituloBatida",.7f);
  // ---------------------------------------------------------------- 2. it is complicated
  f.Dolly(P::Kitchen,2.2f,{45,60,96},{34,0,104},{45,-15,46},{25,-112,92},46); f.Music(0,"TemaCasa",.45f); f.Away(0,"Ervilha"); f.Move(0,"GeladeiraPorta",{-111,-72,0},112,{-111,-72,0},18,.8f); f.Hear(1.0f,"Ronco",.5f);
  f.Act(0,Bandit,"Parado",45,-76,90); f.Act(0,Chonky,"Parado",-26,-28,12); f.Act(0,Sneaky,"CruzarBracos",116,-24,168); f.Act(0,Sparky,"Parado",104,40,216);
  f.Dolly(P::Burrow,1.0f,{-24,214,80},{-30,170,74},{-30,-30,52},{-38,-40,50},42); f.Act(0,Chonky,"FalarCalmo",60,96,-140);
  f.Then(.3f,Kid,"Vai ter janta hoje?",M::Asks); f.Then(.1f,Chonky,"Daqui a pouco. Hoje vai ter banquete."); f.Till(.3f);
  f.Cut(P::Kitchen,1.0f,{45,128,92},{45,-40,66},46); f.Act(0,Chonky,"Parado",-26,-28,12); f.Act(0,Bandit,"FalarCalmo",45,-76,90); f.Move(.2f,"Moeda",{45,-40,70},0,{45,-20,46.5f},720,.5f); f.Hear(.55f,"Moeda");
  f.Then(.9f,Bandit,"Rapaziada, fiz as contas."); f.Then(.1f,Sneaky,"E aí?",M::Asks); f.Till(.15f);
  f.Dolly(P::Kitchen,1.0f,{45,10,86},{45,-8,86},{45,-76,86},{45,-76,86},38); f.Then(.1f,Bandit,"Estamos oficialmente... quebrados."); f.Till(.3f); f.Music(0,"");
  f.Cut(P::Kitchen,1.0f,{58,-46,92},{104,40,78},40); f.Act(0,Sparky,"FalarCalmo",104,40,216); f.Then(.2f,Sparky,"Deixa eu conferir."); q=f.Quiet(); f.Put(0,"Calculadora",{92,14,47}); f.Act(q-.2f,Sparky,"Digitar",104,40,216);
  f.Hear(q+.1f,"CalcBip",.7f); f.Hear(q+.4f,"CalcBip",.7f); f.Hear(q+.7f,"CalcBip",.7f); f.Hear(q+1.05f,"CalcMorre"); f.Act(q+1.2f,Sparky,"Parado",104,40,216); f.Then(1.9f,Sparky,"Até a calculadora desistiu.",M::Mutters); f.Till(.2f);
  f.Cut(P::Kitchen,1.0f,{52,-6,70},{-26,-28,80},38); f.Act(0,Chonky,"Encantado",-26,-28,8); f.Then(.3f,Chonky,"Será que isso compra um pão?",M::Asks); f.Till(.05f);
  f.Cut(P::Kitchen,.9f,{40,-22,86},{116,-24,86},36); f.Then(.1f,Sneaky,"Compra."); f.Till(.1f);
  f.Cut(P::Kitchen,.6f,{44,-14,76},{-26,-28,82},32); f.Act(0,Chonky,"Rir",-26,-28,8);
  f.Cut(P::Kitchen,1.0f,{40,-22,86},{116,-24,86},30); f.Then(.05f,Sneaky,"Uma foto de um pão."); f.Till(.2f);
  f.Dolly(P::Kitchen,1.1f,{44,-14,76},{36,-16,78},{-26,-28,82},{-26,-28,80},32); f.Act(0,Chonky,"Parado",-26,-28,8);
  // ---------------------------------------------------------------- 3. the advert
  f.Dolly(P::Kitchen,2.0f,{58,-14,74},{98,-47,66},{128,-70,62},{128,-70,62},42,34); f.Hear(0,"TvLiga"); f.Music(.3f,"JingleHappy",.7f); f.Then(.7f,Voice,"HappyMart! Aqui sua família encontra tudo que precisa!"); f.Till(.1f);
  f.Cut(P::Kitchen,2.0f,{150,-104,96},{34,0,70},58); f.Act(0,Bandit,"Parado",45,-76,8); f.Act(0,Sneaky,"Parado",116,-24,-70); f.Act(0,Sparky,"Parado",104,40,-70); f.Then(.2f,Voice,"HappyMart! Porque ninguém merece dormir com fome!"); f.Till(.1f);
  f.Dolly(P::Kitchen,1.0f,{70,-34,82},{40,-30,84},{-26,-28,86},{-26,-28,88},36); f.Act(0,Chonky,"Encantado",-26,-28,-6); f.Then(.2f,Chonky,"Tá sentindo cheiro de pão?",M::Asks); f.Till(.05f);
  f.Cut(P::Kitchen,1.0f,{40,-22,88},{116,-24,86},36); f.Act(0,Sneaky,"CruzarBracos",116,-24,168); f.Then(.05f,Sneaky,"Tô sentindo cheiro de encrenca.",M::Mutters); f.Till(.15f);
  f.Dolly(P::Kitchen,.9f,{45,18,90},{45,-4,90},{45,-76,88},{45,-76,88},38,32); f.Act(0,Bandit,"OlharTras",45,-76,60); f.Music(.1f,"");
  f.Cut(P::Kitchen,1.0f,{45,120,92},{58,-40,72},42); f.Act(0,Bandit,"FalarCalmo",45,-76,90); f.Act(0,Sparky,"Parado",104,40,216); f.Act(0,Chonky,"Parado",-26,-28,12); f.Then(.1f,Bandit,"Rapaziada..."); f.Then(.02f,Sneaky,"Não."); f.Till(.02f);
  f.Cut(P::Kitchen,1.0f,{20,48,92},{88,-46,76},40); f.Then(.05f,Bandit,"Eu nem falei ainda."); q=f.Then(.12f,Sneaky,"Quando você começa com \"rapaziada\", normalmente termina com alguém correndo."); f.Act(q-.1f,Sneaky,"FalarCalmo",116,-24,168); f.Till(.15f);
  f.Dolly(P::Kitchen,1.0f,{45,24,84},{45,-22,86},{45,-76,88},{45,-76,90},40,30); f.Then(.3f,Bandit,"Eu tenho um plano."); f.Till(.05f);
  f.Cut(P::Kitchen,1.0f,{40,-22,88},{116,-24,86},36); f.Act(0,Sneaky,"CruzarBracos",116,-24,168); f.Then(.07f,Sneaky,"Seu último plano terminou com a gente empurrando a van."); f.Till(.1f);
  f.Cut(P::Kitchen,1.0f,{45,10,86},{45,-76,86},38); f.Act(0,Bandit,"FalarBravo",45,-76,90); f.Then(.05f,Bandit,"Entrou, pegou, saiu. Simples."); f.Till(.05f);
  f.Cut(P::Kitchen,1.0f,{58,-46,92},{104,40,80},38); f.Act(0,Sparky,"FalarCalmo",104,40,216); f.Then(.07f,Sparky,"Você falou isso da última vez."); f.Till(.4f);
  // ---------------------------------------------------------------- 4. the perfect plan
  f.Dolly(P::Kitchen,2.0f,{128,64,136},{90,96,118},{45,-20,50},{45,-30,60},46); f.Music(0,"TemaPlano",.7f); f.Move(.1f,"Plano",{45,-60,74},0,{45,-18,47},0,.6f); f.Hear(.1f,"PapelAbre"); f.Act(0,Bandit,"FalarCalmo",45,-76,90);
  f.Then(.7f,Bandit,"Senhores guaxinins! Apresento a operação mais bem planejada da nossa história!"); f.Till(.1f);
  f.Dolly(P::Kitchen,1.0f,{45,2,104},{45,-8,86},{45,-19,47},{45,-19,47},40); f.Then(.3f,Chonky,"Por que eu sou uma bola?",M::Asks); f.Till(.05f);                 // the drawing, while he asks
  f.Cut(P::Kitchen,1.0f,{70,56,96},{0,-40,74},44); f.Act(0,Chonky,"Apontar",-26,-28,12); f.Then(.05f,Bandit,"Foco na missão."); f.Till(.1f);
  f.Cut(P::Kitchen,1.0f,{0,34,96},{78,-14,72},44); f.Act(0,Sparky,"Apontar",104,40,216); f.Then(.2f,Sparky,"Você fez isso usando escala?",M::Asks); f.Then(.1f,Bandit,"Fiz usando uma caneta."); f.Till(.15f);
  f.Cut(P::Kitchen,1.0f,{10,40,98},{84,-44,72},42); f.Act(0,Sneaky,"Apontar",116,-24,168); f.Then(.2f,Sneaky,"É isso aqui?",M::Asks); q=f.Then(.1f,Bandit,"A saída."); f.Act(q+.3f,Sneaky,"CruzarBracos",116,-24,168); f.Then(.2f,Sneaky,"Parece um banheiro."); f.Till(.15f);
  f.Dolly(P::Kitchen,1.0f,{45,40,88},{45,14,88},{45,-76,84},{45,-76,86},40); f.Act(0,Bandit,"FalarBravo",45,-76,90); f.Then(.25f,Bandit,"A gente entra, pega comida suficiente pra nossas famílias e sai."); f.Till(.1f);
  f.Cut(P::Kitchen,1.0f,{58,-46,92},{104,40,80},38); f.Act(0,Sparky,"FalarCalmo",104,40,216); f.Then(.15f,Sparky,"E se alguma coisa der errado?",M::Asks); f.Till(.1f);
  f.Dolly(P::Kitchen,1.3f,{45,30,104},{45,-6,84},{45,-19,47},{45,-19,47},42,36); f.Music(0,""); f.Away(.1f,"Plano"); f.Put(.1f,"PlanoVerso",{45,-18,47}); f.Hear(.1f,"PapelVira"); f.Hear(.5f,"Corte");
  f.Cut(P::Kitchen,1.0f,{40,-22,88},{116,-24,86},36); f.Act(0,Sneaky,"CruzarBracos",116,-24,168); f.Then(.1f,Sneaky,"Finalmente um plano que eu entendo."); f.Till(.1f);
  f.Cut(P::Kitchen,.8f,{60,24,84},{-26,-28,78},42); f.Act(0,Chonky,"LevantarMao",-26,-28,12); f.Music(.1f,"TemaPlano",.5f);
  f.Dolly(P::Kitchen,1.0f,{20,60,80},{20,80,34},{-2,-10,46},{-2,20,6},44); f.Move(0,"Lista",{-2,-12,50},0,{-2,-4,46},0,.5f); f.Hear(0,"PapelAbre"); f.Then(.1f,Chonky,"Posso fazer uma lista?",M::Asks); f.Till(.1f);   // it is already on the floor
  f.Cut(P::Kitchen,1.0f,{45,124,92},{14,-44,72},44); f.Act(0,Bandit,"FalarBravo",45,-76,150); f.Act(0,Chonky,"Parado",-26,-28,-30); f.Then(.05f,Bandit,"Chonky, a gente vai alimentar nossas famílias. Não abrir um restaurante."); f.Then(.1f,Chonky,"Visão de futuro."); f.Till(.2f);
  f.Dolly(P::Kitchen,1.35f,{160,110,130},{96,70,96},{45,-18,60},{45,-18,66},46); f.Act(0,Bandit,"MaoCentro",45,-66,90); f.Then(.2f,Bandit,"Todo mundo junto?",M::Asks); f.Act(.35f,Chonky,"MaoCentro",-18,-24,12); f.Act(.45f,Sneaky,"MaoCentro",108,-24,168); f.Act(.6f,Sparky,"MaoCentro",92,24,216);
  f.Cut(P::Kitchen,1.0f,{52,-6,72},{-20,-28,80},36); f.Act(0,Chonky,"Encantado",-24,-28,8); f.Then(.1f,Chonky,"Alguém vai comer essa moeda?",M::Asks); f.Till(.4f); f.Music(f.Quiet(),"");
  // ---------------------------------------------------------------- 5. professionals
  constexpr float vx=Yard::VanX, vy=Yard::VanY;
  f.Dolly(P::Yard,1.4f,{vx-190,vy+250,20},{vx-180,vy+230,34},{vx-150,vy+90,70},{vx-150,vy+90,84},48); f.Music(0,"TemaMontagem",.85f); f.Put(0,"Van",{vx,vy,0},Yard::VanYaw); f.Move(0,"VanMala",{},0,{},96,.4f); f.Hear(0,"VanMala",.4f); f.Act(0,Bandit,"AjustarMochila",vx-150,vy+90,95); f.Hear(.3f,"MochilaZip");
  f.Dolly(P::Yard,1.4f,{vx+30,vy+330,40},{vx-10,vy+300,60},{vx-40,vy+190,78},{vx-40,vy+190,86},40); f.Act(0,Sneaky,"Comemorar",vx-40,vy+190,80);
  f.Cut(P::Yard,1.1f,{vx-260,vy-70,86},{vx-160,vy-60,70},42); f.Act(0,Sparky,"Digitar",vx-160,vy-60,175); f.Hear(.2f,"LanternaClique");
  f.Cut(P::Yard,1.0f,{vx-250,vy-330,86},{vx-20,vy-255,64},44); f.Act(0,Bandit,"FalarCalmo",vx-70,vy-300,20); f.Act(0,Chonky,"AjustarMochila",vx+20,vy-262,195); f.Put(0,"Frigideira",{vx-4,vy-262,66},40);
  f.Then(.2f,Bandit,"Por que você tá levando uma frigideira?",M::Asks); q=f.Then(.15f,Chonky,"Emergência."); f.Act(q-.1f,Chonky,"FalarCalmo",vx+20,vy-262,195); f.Then(.08f,Bandit,"Que emergência?",M::Asks); f.Then(.3f,Chonky,"Fome."); f.Till(.35f);
  f.Cut(P::Yard,1.0f,{vx-300,vy-120,80},{vx-170,vy-90,74},38); f.Away(0,"Frigideira"); f.Act(0,Sparky,"VerLanterna",vx-170,vy-90,190); f.Lamp(0,Sparky,true); f.Then(.2f,Sparky,"Equipamento revisado. Cem por cento confiável."); q=f.Quiet(); f.Lamp(q+.1f,Sparky,false); f.Hear(q+.1f,"LanternaMorre",.7f);
  f.Act(q+.4f,Sparky,"BaterLanterna",vx-170,vy-90,190); f.Hear(q+.8f,"LanternaBate"); f.Lamp(q+.95f,Sparky,true); f.Then(1.1f,Sparky,"Noventa e oito por cento."); q=f.Quiet(); f.Lamp(q+.1f,Sparky,false); f.Hear(q+.1f,"LanternaMorre",.7f); f.Then(.6f,Sparky,"Setenta.",M::Mutters); f.Till(.2f);
  f.Cut(P::Yard,1.0f,{vx-330,vy+10,86},{vx-200,vy-120,74},44); f.Act(0,Bandit,"FalarCalmo",vx-230,vy-150,45); f.Act(0,Sparky,"VerLanterna",vx-170,vy-90,225); f.Then(.15f,Bandit,"Todo mundo com lanterna?",M::Asks); f.Then(.12f,Sparky,"Depende do que você considera funcionando."); f.Till(.2f);
  f.Cut(P::Yard,1.0f,{vx-320,vy-40,44},{vx-190,vy-115,62},50); f.Act(0,Sparky,"Apontar",vx-170,vy-90,225); f.Then(.3f,Sparky,"Conferi a van. Três rodas estão ótimas."); f.Then(.12f,Bandit,"E a quarta?",M::Asks); q=f.Then(.1f,Sparky,"(riso)",M::Laughs); f.Act(q,Sparky,"Rir",vx-170,vy-90,225); f.Till(.1f);
  f.Cut(P::Yard,3.0f,{vx-190,vy-420,74},{vx-20,vy-220,70},50); f.Act(0,Sneaky,"EmpurrarMala",vx-30,vy-262,75); f.Act(0,Chonky,"Parado",vx+70,vy-280,120); f.Act(0,Bandit,"Parado",vx-130,vy-300,40);
  f.Move(.5f,"Mochila",{vx-30,vy-190,96},0,{vx-54,vy-290,6},200,.5f); f.Move(.5f,"VanMala",{},40,{},96,.3f); f.Hear(.9f,"ImpSaco1"); f.Move(1.4f,"Frigideira",{vx-10,vy-200,96},0,{vx+34,vy-300,3},500,.5f); f.Hear(1.8f,"FrigideiraCai"); f.Hear(2.1f,"TralhaCai");
  f.Dolly(P::Yard,1.6f,{vx-60,vy-240,84},{vx-80,vy-262,86},{vx-130,vy-300,86},{vx-130,vy-300,88},34); f.Act(0,Bandit,"Negar",vx-130,vy-300,30); f.Music(1.1f,""); f.Hear(1.1f,"Corte");
  // ---------------------------------------------------------------- 6. the van of hope
  f.Dolly(P::Street,2.4f,{-330,330,90},{-300,150,120},{0,20,80},{0,0,80},52); f.Music(0,"TemaVan",.7f); f.Hear(0,"ChuvaLeve",.5f); f.Hear(0,"VanLiga",.6f); f.Hear(.6f,"VanMotor",.5f); f.Put(0,"Van",{0,0,0},0); f.Move(0,"VanMala",{},0,{},0,.01f); f.Away(0,"Mochila"); f.Away(0,"Frigideira");
  f.Act(0,Bandit,"Dirigir",38,52,90,0); f.Act(0,Sneaky,"Sentado",-38,52,90,0); f.Act(0,Sparky,"Sentado",38,-30,90,0); f.Act(0,Chonky,"Sentado",-38,-30,90,0);
  f.Cut(P::Street,1.0f,{0,158,118},{0,10,98},52).shake=.5f; f.Then(.15f,Bandit,"Ninguém inventa moda."); f.Then(.15f,Sneaky,"Relaxa. Somos profissionais."); f.Then(.15f,Sparky,"Profissionais é uma palavra muito forte.",M::Mutters); f.Till(.05f);
  f.Cut(P::Street,1.5f,{-10,150,120},{20,0,98},46).shake=1.4f; f.Hear(.05f,"VanBuraco"); for (int w=1;w<4;++w) f.Act(.1f,w,"Sacolejo",w==Sparky ? 38.f : -38.f,w==Sneaky ? 52.f : -30.f,90);
  f.Move(.15f,"Mochila",{38,-40,128},0,{36,-26,104},90,.3f);
  f.Cut(P::Street,.9f,{-60,-30,104},{-600,60,220},50); f.Away(0,"Mochila"); f.Act(0,Sparky,"Sentado",38,-30,90); f.Act(0,Sneaky,"Sentado",-38,52,90);
  f.Cut(P::Street,1.0f,{-6,60,112},{-24,-30,100},58).shake=.5f; f.Act(0,Chonky,"Sentado",-38,-30,90); f.Then(.1f,Chonky,"Será que eles deixam a padaria ligada de madrugada?",M::Asks); f.Then(.1f,Bandit,"Não."); f.Then(.25f,Chonky,"Então... qual o sentido de viver?",M::Asks); f.Till(.05f);
  f.Cut(P::Street,1.0f,{0,158,118},{0,10,98},50).shake=.5f; f.Act(0,Sneaky,"RirSentado",-38,52,90); f.Then(.05f,Sneaky,"(riso)",M::Laughs); f.Till(.1f);
  f.Cut(P::Street,1.0f,{-10,150,120},{-20,0,98},46).shake=.5f; f.Music(0,""); f.Hear(.05f,"VanRadio",.5f); f.Hear(.05f,"VanMotor",.4f); f.Act(0,Sneaky,"Sentado",-38,52,90); f.Then(1.1f,Chonky,"Essa é a minha música!",M::Shouts); f.Act(1.1f,Chonky,"RirSentado",-38,-30,90); f.Till(.3f);
  f.Dolly(P::Street,1.7f,{120,-330,130},{160,-700,190},{0,0,90},{0,60,90},50); f.Music(0,""); f.Music(0,"TemaVan",.6f); f.Hear(0,"VanMotor",.4f); f.Hear(0,"ChuvaLeve",.5f);
  // ---------------------------------------------------------------- 7. here we are
  f.Dolly(P::Yard,3.4f,{-60,-560,60},{-40,-590,110},{480,-1500,150},{560,-1700,210},62); f.Hear(0,"PneuMolhado",.6f); f.Move(0,"Van",{vx-150,vy+520,0},165,{vx,vy,0},180+Yard::VanYaw,3.1f);
  // the horn: he leans in through the passenger's window and finds it
  f.Cut(P::Yard,1.6f,{vx-290,vy+150,80},{vx-90,vy+60,84},44); f.Music(0,""); f.Hear(.02f,"CidadeLonge",.35f); f.Put(0,"Van",{vx,vy,0},Yard::VanYaw); f.Hear(.1f,"VanPorta",.5f); f.Act(0,Chonky,"Apontar",vx-105,vy+95,-15); f.Hear(.9f,"VanBuzina",.8f);
  f.Cut(P::Yard,1.0f,{vx-250,vy+290,96},{vx-10,vy+190,76},44); f.Act(0,Bandit,"FalarBravo",vx+90,vy+250,218); f.Act(0,Sneaky,"CruzarBracos",vx+20,vy+235,228); f.Act(0,Sparky,"Parado",vx-60,vy+215,249); f.Then(.05f,Bandit,"Quer avisar o mercado inteiro?",M::Asks);
  q=f.Quiet(); f.Act(q,Chonky,"Apontar",vx-105,vy+95,-15); f.Hear(q+.02f,"VanBuzina",.7f); f.Then(.48f,Sneaky,"De novo. Mais alto. Acho que na lua não ouviram."); f.Till(.1f);
  f.Cut(P::Yard,1.0f,{vx-60,vy+400,88},{vx-85,vy+160,74},46); f.Act(0,Sparky,"Negar",vx-60,vy+215,249); f.Then(.05f,Sparky,"Era pra ser uma missão silenciosa.",M::Mutters); q=f.Then(.1f,Chonky,"(riso)",M::Laughs); f.Act(q-.05f,Chonky,"Rir",vx-105,vy+95,70); f.Till(.1f);
  f.Cut(P::Yard,1.0f,{vx-250,vy+290,96},{vx-10,vy+190,76},44); f.Act(0,Sparky,"Espiar",vx-60,vy+215,-60); f.Act(0,Sneaky,"Alongar",vx+20,vy+235,150); f.Act(0,Bandit,"Parado",vx+90,vy+250,-70); f.Act(0,Chonky,"Parado",vx-130,vy+150,-60);
  f.Then(.4f,Sparky,"Você tem certeza de que esse mercado tá fechado?",M::Asks); f.Then(.15f,Sneaky,"Melhor ainda. Não tem ninguém."); f.Till(.15f);
  f.Cut(P::Yard,1.0f,{vx+165,vy+200,90},{vx+275,vy-50,66},44); f.Act(0,Chonky,"LevantarMao",vx+285,vy-70,93); f.Act(0,Sneaky,"CruzarBracos",vx+277,vy+64,-86); f.Then(.3f,Chonky,"Posso levar um carrinho pra dentro?",M::Asks); q=f.Then(.12f,Sneaky,"Pode levar o mercado inteiro, se conseguir."); f.Act(q,Chonky,"Encantado",vx+285,vy-70,93); f.Till(.15f);
  f.Cut(P::Yard,1.0f,{vx+40,vy+470,90},{vx-100,vy+300,70},44); f.Act(0,Chonky,"Encantado",vx-85,vy+330,180); f.Act(0,Sparky,"Apontar",vx-95,vy+245,85); f.Then(.4f,Sparky,"Não encosta nisso.",M::Shouts); q=f.Then(.1f,Chonky,"Eu só ia lamber.",M::Mutters); f.Act(q,Chonky,"Parado",vx-85,vy+330,250); f.Till(.4f);
  // a light goes, and only the public sees why
  f.Dolly(P::Store,4.2f,{100,1060,96},{100,640,104},{100,-400,96},{100,-600,100},58); f.Hear(0,"CamaEscuro",.8f); f.Hear(.2f,"LuzCai",.6f); f.Walk(.9f,Fiscal,"F_Andar",-340,-260,360,-260,3.2f,0); f.Hear(.9f,"CorrenteTilinta1",.9f); f.Hear(1.6f,"CorrenteTilinta2",.9f); f.Hear(2.3f,"CorrenteTilinta3",.9f); f.Hear(3.0f,"CorrenteTilinta4",.9f);
  f.Hear(.9f,"CorrenteArrasta",.5f);
  f.Cut(P::Yard,1.0f,{vx-250,vy+290,96},{vx-10,vy+190,76},44); f.Hear(0,"CidadeLonge",.3f); f.Music(0,"Tensao1",.5f); f.Act(0,Sparky,"Congelar",vx-60,vy+215,-60); f.Act(0,Bandit,"Parado",vx+90,vy+250,200); f.Act(0,Sneaky,"Parado",vx+20,vy+235,-60); f.Act(0,Chonky,"Congelar",vx-110,vy+160,-60);
  f.Then(.1f,Sparky,"Vocês viram isso?",M::Asks); f.Then(.15f,Bandit,"Isso o quê?",M::Asks); f.Till(.1f);
  f.Cut(P::Yard,1.0f,{vx-45,vy+400,90},{vx-45,vy+200,76},44); f.Act(0,Chonky,"OlharTras",vx-110,vy+160,60); f.Act(0,Sneaky,"CruzarBracos",vx+20,vy+235,195); f.Then(.2f,Chonky,"Tinha alguém ali.",M::Mutters); f.Then(.15f,Sneaky,"Era o seu reflexo."); f.Till(.4f);
  f.Dolly(P::Yard,1.0f,{vx-72,vy+372,92},{vx-62,vy+356,92},{vx-20,vy+225,78},{vx-20,vy+225,80},46); f.Act(0,Sneaky,"OlharTras",vx+20,vy+235,150); f.Act(0,Sparky,"Parado",vx-60,vy+215,-60); f.Then(.5f,Sneaky,"Aquela luz tava acesa.",M::Mutters); f.Then(.45f,Sparky,"Estava.",M::Mutters); q=f.Quiet(); f.Hear(q+.2f,"CorrenteTilinta2",.5f); f.Music(q+.2f,""); f.Till(1.3f);
  f.Cut(P::Yard,1.0f,{vx-250,vy+290,96},{vx-10,vy+190,76},44); f.Hear(0,"CidadeLonge",.3f); f.Act(0,Sparky,"Digitar",vx-60,vy+215,150); f.Act(0,Sneaky,"Alongar",vx+20,vy+235,150); f.Act(0,Bandit,"Parado",vx+90,vy+250,190); f.Act(0,Chonky,"Parado",vx-130,vy+150,70); f.Then(.3f,Sparky,"Quatro minutos. Eu cronometrei."); f.Then(.15f,Sneaky,"Eu envelheci aqui fora."); f.Till(.15f);
  f.Cut(P::Yard,1.0f,{vx+20,vy+360,84},{vx+90,vy+250,82},38); f.Act(0,Bandit,"AjustarMochila",vx+90,vy+250,85); f.Hear(.05f,"VanPorta",.6f); f.Then(.35f,Bandit,"Chegou a hora."); f.Till(.1f);
  f.Cut(P::Yard,1.0f,{vx-190,vy+250,60},{vx-130,vy+150,90},40); f.Act(0,Chonky,"LevantarMao",vx-130,vy+150,140); f.Then(.2f,Chonky,"Só mais uma coisa: eu tô com fome."); f.Till(.1f);
  f.Dolly(P::Yard,1.0f,{vx+20,vy+360,84},{vx+35,vy+340,84},{vx+90,vy+250,82},{vx+90,vy+250,84},38); f.Act(0,Bandit,"FalarCalmo",vx+90,vy+250,85); f.Then(.1f,Bandit,"É por isso que a gente veio."); f.Then(.35f,Bandit,"Vamos alimentar nossas famílias."); f.Till(.1f);
  f.Dolly(P::Yard,1.0f,{vx-190,vy+250,60},{vx-196,vy+262,56},{vx-130,vy+150,90},{vx-130,vy+150,96},40); f.Act(0,Chonky,"Encantado",vx-130,vy+150,140); f.Then(.15f,Chonky,"Finalmente!"); f.Till(.4f);
  // ---------------------------------------------------------------- 8. the controls are yours
  f.Dolly(P::Yard,4.4f,{vx-330,vy+310,84},{vx+40,vy+440,96},{vx-130,vy+150,74},{vx+90,vy+250,78},48); f.Music(0,"TemaChegada",.8f); f.Act(0,Bandit,"AjustarMochila",vx+90,vy+250,100); f.Act(0,Chonky,"Encantado",vx-130,vy+150,130); f.Act(0,Sneaky,"Alongar",vx+20,vy+235,110); f.Act(0,Sparky,"VerLanterna",vx-60,vy+215,120); f.Lamp(0,Sparky,true);
  f.Card(.3f,4.0f,"HAPPYMART","03:07 da madrugada.   Prepare-se para a missão.");
  return f;
}

// Under a minute from the van to the dark. The last joke dies at the door.
inline FFilm TheEntrance() {
  using P=EPlace; using M=EMood; using namespace Role;
  constexpr float vx=Yard::VanX, vy=Yard::VanY, dx=Yard::DoorX, dy=Yard::DoorY, ix=Yard::InX, iy=Yard::InY, way=-29.4f;
  const auto X=[&](float back,float side) { return dx-ix*back-iy*side; }; const auto Y=[&](float back,float side) { return dy-iy*back+ix*side; }; // metres before the door, and to the right of it
  FFilm f; float q=0;
  f.Cut(P::Yard,1.0f,{vx-240,vy-400,88},{vx-10,vy-270,66},46); f.Music(0,"TemaPlano",.35f); f.Hear(0,"CidadeLonge",.35f); f.Put(0,"Van",{vx,vy,0},Yard::VanYaw); f.Move(0,"VanMala",{},96,{},0,.4f); f.Hear(.3f,"VanMala");
  f.Act(0,Bandit,"EmpurrarMala",vx-30,vy-262,75); f.Act(.6f,Bandit,"FalarCalmo",vx-40,vy-270,250); f.Act(0,Sparky,"Parado",vx-120,vy-330,30); f.Act(0,Sneaky,"CruzarBracos",vx+40,vy-350,110); f.Act(0,Chonky,"Parado",vx-40,vy-360,85);
  f.Say(.7f,Bandit,"Lanternas?",M::Asks); f.Then(.05f,Sparky,"Sim!"); f.Then(.1f,Bandit,"Mochilas?",M::Asks); f.Then(.05f,Sneaky,"Sim..."); f.Then(.1f,Bandit,"Plano de emergência?",M::Asks); f.Then(.1f,Chonky,"Correr!"); f.Then(.3f,Bandit,"Perfeito."); f.Till(.05f);
  f.Cut(P::Yard,1.0f,{vx-150,vy-520,90},{vx-50,vy-340,76},52); f.Act(0,Sneaky,"CruzarBracos",vx+40,vy-350,215); f.Act(0,Sparky,"FalarCalmo",vx-120,vy-330,-20); f.Then(.15f,Sneaky,"Se der ruim, eu nunca vi vocês."); f.Then(.15f,Sparky,"Excelente preparação.",M::Mutters); f.Till(.2f);
  f.Dolly(P::Yard,2.6f,{X(960,-55),Y(960,-55),68},{X(700,-40),Y(700,-40),92},{dx,dy,150},{dx,dy,130},52); f.Music(0,"TemaChegada",.6f);
  const float side[4]={-20,70,-110,150}, back[4]={760,800,820,860};
  for (int w=0;w<4;++w) f.Walk(0,w,"Andar",X(back[w]-60,side[w]),Y(back[w]-60,side[w]),X(back[w]-460,side[w]*.75f),Y(back[w]-460,side[w]*.75f),2.6f,way);
  f.Dolly(P::Yard,1.6f,{X(330,330),Y(330,330),70},{X(230,300),Y(230,300),76},{X(300,0),Y(300,0),66},{X(180,0),Y(180,0),66},46); for (int w=0;w<4;++w) f.Walk(0,w,"Andar",X(back[w]-430,side[w]*.75f),Y(back[w]-430,side[w]*.75f),X(back[w]-660,side[w]*.75f),Y(back[w]-660,side[w]*.75f),1.5f,way);
  const float s2[4]={-24,52,-88,112}, b2[4]={112,130,96,150};
  f.Cut(P::Yard,1.0f,{X(330,-10),Y(330,-10),104},{X(20,0),Y(20,0),92},50); f.Music(0,""); f.Hear(.02f,"CidadeLonge",.35f); for (int w=0;w<4;++w) f.Act(0,w,"Parado",X(b2[w],s2[w]),Y(b2[w],s2[w]),way);
  f.Act(.2f,Sneaky,"Acenar",X(b2[2],s2[2]),Y(b2[2],s2[2]),way); f.Then(1.6f,Sneaky,"Nem a porta quer que a gente entre."); f.Till(.15f);
  f.Cut(P::Yard,2.2f,{X(20,-130),Y(20,-130),84},{X(110,20),Y(110,20),72},52); f.Walk(0,Sparky,"Andar",X(b2[3],s2[3]),Y(b2[3],s2[3]),X(78,70),Y(78,70),.5f,way); f.Act(.5f,Sparky,"Espiar",X(78,70),Y(78,70),way);
  f.Move(.8f,"PortaAut",{},0,{},1,1.3f); f.Hear(.7f,"PortaAutAbre"); for (int w=0;w<4;++w) f.Act(1.0f,w,"Congelar",X(w==3 ? 78 : b2[w],w==3 ? 70 : s2[w]),Y(w==3 ? 78 : b2[w],w==3 ? 70 : s2[w]),way);
  f.Dolly(P::Yard,1.0f,{X(250,0),Y(250,0),96},{X(170,0),Y(170,0),96},{X(-200,0),Y(-200,0),92},{X(-200,0),Y(-200,0),92},46); f.Act(0,Chonky,"Espiar",X(96,36),Y(96,36),way); f.Then(.3f,Chonky,"Tá aberto."); f.Then(.2f,Sparky,"Isso não me tranquiliza.",M::Mutters); f.Till(.3f);
  f.Cut(P::Yard,1.0f,{X(-40,-10),Y(-40,-10),88},{X(110,10),Y(110,10),76},56); f.Lamp(.2f,Sparky,true); f.Hear(.2f,"LanternaClique"); f.Lamp(.55f,Bandit,true); f.Hear(.55f,"LanternaClique"); f.Lamp(.9f,Sneaky,true); f.Hear(.9f,"LanternaClique");
  f.Act(1.0f,Chonky,"BaterLanterna",X(96,36),Y(96,36),way); f.Hear(1.4f,"LanternaBate"); f.Hear(1.9f,"LanternaBate"); f.Then(2.4f,Sparky,"Setenta por cento."); q=f.Quiet(); f.Lamp(q+.15f,Chonky,true); f.Hear(q+.15f,"LanternaClique"); f.Till(.6f);
  // inside: the outside world goes away
  f.Dolly(P::Store,2.0f,{-40,760,110},{-10,600,100},{0,1120,80},{0,980,80},58); f.Hear(0,"CamaEscuro",.8f); f.Hear(0,"Zumbido",.3f);
  const float ex[4]={0,70,-70,130}; for (int w=0;w<4;++w) f.Walk(0,w,"Andar",ex[w],1150+w*22.f,ex[w],930+w*22.f,1.6f,-90); for (int w=0;w<4;++w) f.Act(1.6f,w,"FurtivoParado",ex[w],930+w*22.f,-90);
  f.Act(1.7f,Chonky,"Encantado",70,952,-40); f.Then(1.8f,Chonky,"Rapaziada... tem biscoito."); f.Act(f.Quiet()-.7f,Bandit,"LevantarMao",0,930,20); f.Till(.3f);
  f.Cut(P::Store,1.0f,{150,820,84},{0,1040,74},52); f.Hear(0,"PortaAutFecha"); for (int w=0;w<4;++w) f.Act(.3f,w,w==2 ? "OlharTras" : "Congelar",ex[w],930+w*22.f,w==2 ? 60.f : -90.f);
  f.Then(1.6f,Sneaky,"Ela vai abrir de novo, né?",M::Asks); f.Then(.2f,Sparky,"Provavelmente.",M::Mutters); f.Till(.3f);
  f.Cut(P::Store,1.0f,{0,700,92},{30,950,82},50); f.Hear(.1f,"CorrenteArrasta",.6f); f.Hear(.2f,"CorrenteTilinta1",1); for (int w=0;w<4;++w) f.Act(.4f,w,"Congelar",ex[w],930+w*22.f,-96);
  q=f.Then(1.5f,Bandit,"É só pegar comida e ir embora."); f.Act(q,Bandit,"FalarCalmo",0,930,-90); f.Then(.2f,Sneaky,"O que pode dar errado?",M::Asks); f.Till(.5f); f.Music(0,"Tensao4",.6f);
  f.Dolly(P::Store,3.2f,{-1100,300,100},{-1000,300,100},{900,300,100},{900,300,100},50); f.Music(0,""); f.Hear(0,"EscuroRespira1",.7f); f.Walk(.4f,Fiscal,"F_Andar",300,520,300,60,2.8f,-90); f.Hear(.6f,"CorrenteTilinta2"); f.Hear(1.5f,"CorrenteTilinta3");
  f.Black(3.0f); f.Hear(.1f,"TituloBatida"); f.Card(.1f,2.8f,"DEU BICHO!","Capítulo 1.   A fome");
  return f;
}

// How the night ended, told by the van. home: which of the four got out, one bit each. seen: he comes to the door to watch them go.
inline FFilm TheEscape(int home,bool seen,int crew=15) {
  using P=EPlace; using M=EMood; using namespace Role;
  constexpr float vx=Yard::VanX, vy=Yard::VanY;
  const auto Out=[&](int w) { return (home>>w&1)!=0; }; const bool all=home==crew;
  FFilm f; float q=0;
  const float px[4]={vx+60,vx-20,vx-90,vx-150};
  f.Dolly(P::Yard,2.4f,{vx-300,vy-120,70},{vx-280,vy+60,80},{vx+60,vy-420,60},{vx-20,vy-200,60},54).shake=1; f.Music(0,"TemaFuga",.9f); f.Put(0,"Van",{vx,vy,0},Yard::VanYaw); f.Move(0,"VanMala",{},96,{},96,.01f);
  for (int w=0;w<4;++w) if (Out(w)) f.Walk(0,w,"Correr",px[w]+230,vy-880-w*40.f,px[w],vy-240-w*22.f,2.2f,110);
  f.Cut(P::Yard,1.3f,{vx-200,vy-360,80},{vx,vy-210,80},48).shake=1; f.Move(.2f,"VanMala",{},96,{},0,.4f); f.Hear(.5f,"VanMala"); for (int w=1;w<4;++w) if (Out(w)) { f.Act(0,w,"EmpurrarMala",vx-20,vy-262,75); break; }
  const float sx[4]={38,-38,-38,38}, sy[4]={52,-30,52,-30};
  f.Cut(P::Street,4.6f,{0,158,118},{0,10,98},52).shake=.6f; f.Put(0,"Van",{0,0,0},0); for (int w=0;w<4;++w) if (Out(w)) f.Act(0,w,w==0 ? "Dirigir" : "Sentado",sx[w],sy[w],90);
  if (Out(0)) f.Then(.1f,Bandit,"Todo mundo entrou?",M::Asks);
  f.Hear(f.Quiet()+.05f,"VanNaoPega"); if (Out(2)) f.Then(.4f,Sneaky,"Anda!",M::Shouts); if (Out(3)) f.Then(.05f,Sparky,"Eu falei que precisava revisar esse motor!",M::Shouts);
  if (home&12) { f.Hear(f.Quiet()+.05f,"VanNaoPega"); } if (Out(1)) f.Then(.4f,Chonky,"Cadê o pão?",M::Shouts); f.Hear(f.Quiet()+.05f,"VanLiga"); f.Till(.9f);
  f.Dolly(P::Yard,2.8f,{vx-380,vy+330,60},{vx-360,vy+300,70},{vx,vy,80},{vx-60,vy+500,80},54); f.Move(0,"Van",{vx,vy,0},Yard::VanYaw,{vx-160,vy+900,0},Yard::VanYaw+8,2.7f); f.Hear(0,"PneuMolhado"); f.Hear(0,"VanMotor",.8f);
  if (seen) { f.Cut(P::Yard,3.6f,{vx-60,vy+260,110},{Yard::DoorX,Yard::DoorY,150},26); f.Music(0,""); f.Act(0,Fiscal,"F_Imovel",Yard::DoorX-40,Yard::DoorY+22,150); f.Move(0,"PortaAut",{},1,{},1,.01f); f.Hear(.5f,"CorrenteTilinta1"); f.Hear(2.0f,"CorrenteTilinta2",.7f); }
  // quiet, then what there is to say
  f.Dolly(P::Street,5.4f,{0,166,118},{0,146,114},{0,10,98},{0,10,98},50).shake=.3f; f.Music(0,""); f.Hear(0,"VanMotor",.4f); f.Hear(0,"ChuvaLeve",.4f); f.Put(0,"Van",{0,0,0},0);
  for (int w=0;w<4;++w) if (Out(w)) f.Act(0,w,w==0 ? "Dirigir" : "Sentado",sx[w],sy[w],90);
  if (all) {
    if (Out(0)) f.Then(1.3f,Bandit,"Como eu falei... plano perfeito.");
    if (Out(2)) f.Then(.4f,Sneaky,"Você tá falando sério?",M::Asks);
    if (Out(3)) f.Then(.4f,Sparky,"Eu perdi duas lanternas!",M::Mutters);
    if (Out(1)) f.Then(.4f,Chonky,"Eu quase morri por um pacote de biscoito.");
    if (Out(0)) f.Then(.4f,Bandit,"Mas conseguimos.");
    q=f.Quiet()+.1f; for (int w=1;w<4;++w) if (Out(w)) f.Act(q,w,"RirSentado",sx[w],sy[w],90);
    if (Out(1)) q=f.Then(.15f,Chonky,"(riso)",M::Laughs)+.7f;
    if (Out(2)) f.Say(q,Sneaky,"(riso)",M::Laughs);
    if (Out(0)) f.Then(.4f,Bandit,"A gente volta amanhã.");
    f.Till(1.0f);
  } else { // nobody celebrates an empty seat
    const int who=Out(2) ? Sneaky : Out(3) ? Sparky : Out(0) ? Bandit : Chonky; // each says what he recorded
    if (who>=Sneaky) f.Then(1.3f,who,who==Sneaky ? "Tá sobrando lugar aqui atrás." : "Tá sobrando lugar aqui embaixo.",M::Mutters); else if (who==Chonky) f.Then(1.3f,Chonky,"Eu quase morri por um pacote de biscoito.",M::Mutters);
    if (Out(0)) f.Then(who==Bandit ? 1.3f : .6f,Bandit,"A gente volta amanhã.");
    f.Till(1.0f);
  }
  return f;
}

// The pea goes back where it belongs. Only after the first night they win.
inline FFilm TheReturn() {
  using P=EPlace; using namespace Role;
  FFilm f;
  f.Dolly(P::Burrow,3.8f,{-18,250,100},{-18,214,86},{0,-20,52},{0,-30,52},50); f.Music(0,"TemaCasa",.8f); f.Say(.7f,Kid,"É banquete mesmo!",EMood::Shouts); f.Act(0,Bandit,"FalarCalmo",92,92,-150); f.Act(0,Chonky,"Comemorar",40,100,-110);
  f.Dolly(P::Kitchen,2.6f,{-30,60,110},{-52,10,102},{-80,-70,84},{-80,-88,88},46); f.Put(0,"Geladeira",{-80,-92,0}); f.Put(0,"GeladeiraPorta",{-111,-72,0},112); f.Put(0,"Compras",{-80,-86,88}); f.Act(0,Chonky,"Parado",-66,-14,-95); f.Away(0,"Ervilha"); f.Away(0,"Moeda"); f.Away(0,"PlanoVerso"); f.Away(0,"Lista"); f.Away(0,"Calculadora");
  f.Cut(P::Kitchen,4.0f,{-80,-90,98},{-68,-8,88},48); f.Act(.2f,Chonky,"Beliscar",-68,-20,-95); f.Move(1.0f,"Ervilha",{-72,-52,92},0,{-66,-82,91},0,.7f); f.Act(2.4f,Chonky,"Encantado",-68,-18,-95);
  f.Cut(P::Kitchen,1.9f,{-158,-10,92},{-92,-58,82},42); f.Act(0,Chonky,"AbrirPorta",-66,-18,-100); f.Move(.6f,"GeladeiraPorta",{-111,-72,0},112,{-111,-72,0},0,.7f); f.Hear(1.1f,"GeladeiraFecha");
  f.Dolly(P::Kitchen,3.6f,{-52,46,84},{-54,36,86},{-66,-18,86},{-66,-18,88},40); f.Act(0,Chonky,"Encantado",-66,-18,75); f.Then(.6f,Chonky,"Agora sim."); f.Till(1.6f);
  return f;
}

// After the credits of the first chapter.
inline FFilm TheHook() {
  using P=EPlace; using namespace Role;
  FFilm f;
  f.Black(1.4f);
  f.Dolly(P::Office,6.0f,{-10,330,60},{-10,290,66},{0,-20,64},{0,-20,66},34); f.Music(0,"TemaDomFinal",.8f); f.Hear(1.0f,"VanMotor",.12f); f.Say(3.4f,Dom,"Interessante.",EMood::Mutters);
  f.Dolly(P::Office,5.2f,{0,150,92},{0,120,88},{0,20,52},{0,20,52},38); f.Say(1.6f,Dom,"Encontrem esses quatro."); f.Hear(4.0f,"Chamada",.8f);
  f.Black(4.4f); f.Music(.1f,""); f.Hear(.2f,"TituloBatida",.8f); f.Card(.5f,3.7f,"A HISTÓRIA ESTÁ APENAS COMEÇANDO","");
  return f;
}
}
