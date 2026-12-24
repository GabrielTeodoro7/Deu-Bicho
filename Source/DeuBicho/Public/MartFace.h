#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

// The sums behind the faces, the tails and the title's twenty seconds. No engine in here: Tools/OffEngine/FaceHarness.cpp runs it.
namespace deubicho {
enum class EFace : std::uint8_t { Neutro, Feliz, Triste, Medo, Panico, Vergonha, Raiva, Desconfiada, Fome, Surpresa, Alivio, Sono, Choro, Culpa, Comemora, Count };

// His left and his right, E and D like the bones. One number means both.
struct FPair {
  float e=0,d=0;
  constexpr FPair() = default;
  constexpr FPair(float both) : e(both),d(both) {}
  constexpr FPair(float left,float right) : e(left),d(right) {}
  float& operator[](int side) { return side ? d : e; }
  constexpr float operator[](int side) const { return side ? d : e; }
};
// brow and corner in cm up; tilt in degrees, inner end up; lid 0 open to 1 shut, below 0 wide open; ear in degrees, back; jaw 0 to 1; down in degrees the eyes drop.
struct FMask {
  FPair brow,tilt,lid,ear,corner; float jaw=0,down=0;
  void Toward(const FMask& to,float power,float k) {
    const auto one=[&](float& a,float b) { a+=(b*power-a)*k; };
    for (int s=0;s<2;++s) { one(brow[s],to.brow[s]); one(tilt[s],to.tilt[s]); one(lid[s],to.lid[s]); one(ear[s],to.ear[s]); one(corner[s],to.corner[s]); }
    one(jaw,to.jaw); one(down,to.down);
  }
};
inline constexpr FMask Masks[int(EFace::Count)]={
  {{},{},{},{0,-2},{},0,0},                                        // Neutro
  {.5f,4,.12f,-4,{.95f,.8f},.06f,0},                               // Feliz
  {.1f,20,.28f,{26,22},-.8f,0,8},                                  // Triste
  {{.8f,.65f},17,-.18f,{30,36},-.5f,.10f,0},                       // Medo
  {1.2f,22,-.32f,{42,38},{-.7f,-.55f},.42f,0},                     // Panico
  {.2f,14,.30f,{22,16},{.35f,0},0,14},                             // Vergonha
  {-.8f,-20,{.14f,.20f},18,{-.5f,-.3f},.05f,0},                    // Raiva
  {{.45f,-.55f},{-3,-12},{.26f,.48f},{-10,-3},{.1f,-.2f},0,0},     // Desconfiada: one brow up, one eye half shut
  {.7f,6,-.1f,-10,.5f,.24f,0},                                     // Fome
  {{1.3f,1.1f},3,-.3f,{-14,-9},0,.26f,0},                          // Surpresa
  {.3f,9,{.50f,.56f},{10,5},{.7f,.5f},.10f,0},                     // Alivio
  {-.2f,5,{.60f,.70f},{16,11},0,.03f,8},                           // Sono
  {.5f,26,.42f,34,-1.0f,.20f,6},                                   // Choro
  {.3f,{23,18},.18f,30,-.4f,0,12},                                 // Culpa
  {.9f,5,.20f,-10,1.2f,.40f,0},                                    // Comemora
};
inline float Ease(float rate,float dt) { return 1-std::exp(-rate*dt); }
inline float Smooth(float from,float to,float t) { const float u=std::clamp((t-from)/(to-from),0.f,1.f); return u*u*(3-2*u); }

struct FDice {
  std::uint32_t s=1;
  float Roll() { s^=s<<13; s^=s>>17; s^=s<<5; return float(s>>8)/16777216.f; } // 0 to 1. s is never 0
};

// Two to six seconds apart, now and then two in a row.
struct FBlink {
  static constexpr float Long=.2f;
  float wait=1,age=Long; bool again=false;
  static float Shut(float t) { return t<0 ? 0 : t<.05f ? t/.05f : t<.1f ? 1 : t<Long ? (Long-t)/(Long-.1f) : 0; } // shut for a whole frame even at 20 fps
  float Other() const { return .94f*Shut(age-.018f); } // the second eye: a breath later, and not quite as tight
  float Step(float dt,FDice& dice) {
    age+=dt;
    if (age>=Long && (wait-=dt)<=0) {
      age=0; again=!again && dice.Roll()<.18f;
      wait=again ? .07f : 2+4*dice.Roll();
    }
    return Shut(age);
  }
};

// Eyes are never still, not even on something that is: a slow slide of a fifth of a degree with a faint shiver on it.
struct FDrift { float x,y; };
inline FDrift Drift(float t) { return {.16f*std::sin(t*1.9f)+.08f*std::sin(t*4.7f+1)+.03f*std::sin(t*31),.12f*std::sin(t*1.3f+2)+.06f*std::sin(t*5.9f)+.03f*std::sin(t*27+1)}; }

// The eyes jump first and the head comes after them, leaving the last degrees to the eyes. Eyeless models turn the head all the way.
struct FSight {
  static constexpr float Lead=12,Wide=30,Tall=18;
  float headX=0,headY=0,eyeX=0,eyeY=0;
  void Step(float turn,float rise,bool target,bool eyes,float dt,FDice& dice) {
    const float lead=eyes ? Lead : 0;
    headX+=(turn-std::clamp(turn,-lead,lead)-headX)*Ease(5,dt);
    headY+=(rise-std::clamp(rise,-lead*.6f,lead*.6f)-headY)*Ease(5,dt);
    if (!eyes) { eyeX=eyeY=0; return; }
    if ((fix-=dt)<=0) { // a new detail of the same thing; with nothing to see, the room
      offX=(dice.Roll()-.5f)*(target ? 3.f : 26.f); offY=(dice.Roll()-.5f)*(target ? 2.f : 9.f);
      fix=target ? .35f+1.3f*dice.Roll() : .8f+2.4f*dice.Roll();
    }
    if (target!=had) { had=target; if (target) offX=offY=0; }
    if (std::abs(turn+offX-goalX)+std::abs(rise+offY-goalY)>(target ? 1.6f : .5f)) { goalX=turn+offX; goalY=rise+offY; }
    const float x=goalX-aimX,y=goalY-aimY,far=std::sqrt(x*x+y*y),go=std::min(far,480*dt);
    if (far>0) { aimX+=x/far*go; aimY+=y/far*go; }
    clock+=dt; const FDrift d=Drift(clock);
    eyeX=std::clamp(aimX-headX+d.x,-Wide,Wide); eyeY=std::clamp(aimY-headY+d.y,-Tall,Tall);
  }
private:
  float aimX=0,aimY=0,goalX=0,goalY=0,offX=0,offY=0,fix=0,clock=0; bool had=false;
};

// Four bones on springs, each softer than the one before: the tip arrives last.
struct FTail {
  float at[4]={},speed[4]={};
  void Step(float push,float dt) {
    static constexpr float Stiff[]={90,70,52,38},Drag[]={9,7,5.6f,4.6f},Share[]={3.2f,2.6f,2.f,1.5f};
    for (float left=std::min(dt,.1f);left>0;left-=1.f/60) {
      const float h=std::min(left,1.f/60);
      for (int i=0;i<4;++i) { speed[i]+=(-at[i]*Stiff[i]-speed[i]*Drag[i]-push*Share[i])*h; at[i]=std::clamp(at[i]+speed[i]*h,-24.f,24.f); }
    }
  }
};

// Talking stays under half a mouth. Past the level the Fiscal hears (150 of 255) it opens all the way.
inline float Jaw(float voice) { return voice<.588f ? voice*.9f : .53f+(voice-.588f)*1.14f; }

// What the lips do for a letter of Portuguese. The loudness opens the mouth; this says how far it may, and pulls the corners in for O and U.
struct FLips {
  float open=1,wide=0,pucker=0;
  void Toward(const FLips& to,float k) { open+=(to.open-open)*k; wide+=(to.wide-wide)*k; pucker+=(to.pucker-pucker)*k; }
};
inline FLips Lips(int c) { // a code point
  if ((c>='A' && c<='Z') || (c>=0xC0 && c<=0xDE)) c+=32;
  if (c=='a' || (c>=0xE0 && c<=0xE3)) return {1.1f,.2f,0};
  if (c=='e' || c==0xE9 || c==0xEA) return {.85f,.6f,0};
  if (c=='i' || c==0xED) return {.6f,1,0};
  if (c=='o' || (c>=0xF3 && c<=0xF5)) return {.9f,0,.75f};
  if (c=='u' || c=='w' || c==0xFA) return {.55f,0,1};
  if (c=='m' || c=='b' || c=='p') return {.08f,0,.1f};
  if (c=='f' || c=='v') return {.25f,.2f,0};
  if (c=='s' || c=='z' || c=='t' || c=='d' || c=='n' || c=='l' || c==0xE7) return {.5f,.4f,0};
  if (c=='x' || c=='j' || c=='h') return {.45f,0,.45f};
  return {.7f,0,0};
}

struct FMien { EFace face; float power; };
// EMood of Rules/Cinema.h: says, asks, shouts, mutters, laughs.
inline FMien FaceOf(int mood) {
  constexpr FMien All[]={{EFace::Neutro,1},{EFace::Surpresa,.6f},{EFace::Raiva,.9f},{EFace::Desconfiada,.8f},{EFace::Feliz,1}};
  return mood>=0 && mood<5 ? All[mood] : All[0];
}
struct FCues { bool won=false,dragged=false,caged=false,down=false,relieved=false,shouting=false,eating=false,hauling=false,cold=false,winded=false,hurt=false,low=false; float dread=0,still=0; };
inline FMien Choose(const FCues& c) {
  if (c.dragged) return {EFace::Panico,1};
  if (c.won) return {EFace::Comemora,1};
  if (c.down) return {EFace::Choro,.9f};
  if (c.dread>.6f) return {EFace::Panico,std::min(1.f,c.dread+.1f)};
  if (c.dread>.15f) return {EFace::Medo,std::min(1.f,.4f+c.dread)};
  if (c.relieved) return {EFace::Alivio,1};
  if (c.caged) return {EFace::Triste,.9f};
  if (c.shouting) return {EFace::Raiva,.7f};
  if (c.eating) return {EFace::Feliz,1};
  if (c.cold) return {EFace::Triste,.6f};
  if (c.winded) return {EFace::Sono,.5f};
  if (c.hauling) return {EFace::Feliz,.6f};
  if (c.hurt) return {EFace::Triste,.5f};
  if (c.low) return {EFace::Desconfiada,.6f};
  if (c.still>15) return {EFace::Sono,std::min(.8f,(c.still-15)/12)};
  return {EFace::Neutro,1};
}

// The title, see 05_Storyboard: hush, the pea, the hand, the can, and back to where it began.
namespace Title {
inline constexpr float Loop=20,Hand=9; // Hand: when his fist reaches the ground
struct FHop { float at,up,x; };
inline constexpr FHop Hops[]={{5.f,207,7},{6.55f,180,-5},{7.9f,150,3},{Hand+.05f,60,1}}; // his steps shake the ground under it
inline constexpr float Gravity=980,Bounce=.55f;
struct FSpot2 { float x=0,z=0; }; // cm to the right of where it lies, and off the ground
inline FSpot2 Pea(float t,int lap) {
  if (t<0) { t+=Loop; --lap; }
  FSpot2 p;
  const float odd=1+.06f*std::sin(lap*2.4f); // no two laps quite the same
  for (const auto& h:Hops) {
    if (t<h.at) break;
    float u=t-h.at,air=2*h.up*odd/Gravity,v=h.up*odd;
    const float all=air/(1-Bounce),k=std::min(1.f,u/all);
    p.x+=h.x*k*(2-k);
    if (u>=all) continue;
    while (u>=air && air>.01f) { u-=air; air*=Bounce; v*=Bounce; }
    p.z=std::max(0.f,v*u-Gravity/2*u*u);
  }
  p.x*=1-Smooth(14.6f,18.4f,t); // the water takes it home
  return p;
}
inline float Can(float t) { const float s=t>14.2f && t<19.4f ? std::sin((t-14.2f)/5.2f*3.14159265f) : 0; return 22*s*s; } // cm rolled: out and back
inline float Follow(float t) { return Smooth(7.8f,8.2f,t)*(1-Smooth(12,14,t)); } // the torch goes with the last jump
enum class ELook : std::uint8_t { Pea, Can, Him };
struct FBeat { float at=0; EFace face=EFace::Neutro; float power=0; ELook look=ELook::Pea; };
inline constexpr float Late[4]={.12f,.38f,.22f,.30f}; // how far behind the pea each one's eyes are
inline constexpr int Most=9;
inline constexpr FBeat Beats[4][Most]={
  {{0,EFace::Raiva,.7f,ELook::Him},{3.2f,EFace::Desconfiada,.8f,ELook::Pea},{5.1f,EFace::Surpresa,.6f,ELook::Pea},{9.1f,EFace::Medo,1,ELook::Pea},{11.5f,EFace::Medo,.8f,ELook::Him},{14.3f,EFace::Surpresa,.7f,ELook::Can},{16.2f,EFace::Alivio,.9f,ELook::Pea},{18.9f,EFace::Raiva,.7f,ELook::Him},{99}},
  {{0,EFace::Feliz,.6f,ELook::Pea},{1.6f,EFace::Surpresa,.7f,ELook::Him},{3.6f,EFace::Medo,.4f,ELook::Pea},{5.2f,EFace::Fome,1,ELook::Pea},{9.2f,EFace::Panico,.8f,ELook::Pea},{14.5f,EFace::Surpresa,.6f,ELook::Can},{15.9f,EFace::Alivio,1,ELook::Pea},{17.6f,EFace::Fome,.6f,ELook::Pea},{19,EFace::Feliz,.6f,ELook::Pea}},
  {{0,EFace::Desconfiada,.8f,ELook::Him},{5.15f,EFace::Desconfiada,1,ELook::Pea},{9.15f,EFace::Medo,.9f,ELook::Him},{14.4f,EFace::Desconfiada,1,ELook::Can},{18.1f,EFace::Alivio,.8f,ELook::Pea},{19.3f,EFace::Desconfiada,.8f,ELook::Him},{99},{99},{99}},
  {{0,EFace::Medo,.5f,ELook::Him},{4,EFace::Neutro,1,ELook::Pea},{5.3f,EFace::Surpresa,.9f,ELook::Pea},{9.1f,EFace::Panico,1,ELook::Him},{14.6f,EFace::Medo,.7f,ELook::Can},{17,EFace::Alivio,1,ELook::Pea},{19,EFace::Medo,.5f,ELook::Him},{99},{99}}};
inline const FBeat& Beat(int who,float t) { int i=0; while (i+1<Most && Beats[who][i+1].at<=t) ++i; return Beats[who][i]; }
// What the Fiscal plays: 0 lurks, 1 the hand, 2 turns to the can, 3 withdraws.
inline int Act(float t) { return t<8.6f || t>=19.6f ? 0 : t<15.2f ? 1 : t<17.4f ? 2 : 3; }
struct FCue2 { float at; const char* sound; int variants; float volume; };
inline constexpr FCue2 Cues[]={{.6f,"Psiu",0,.3f},{5.f,"EscuroPasso",3,.5f},{5.42f,"ErvilhaQuica",0,.5f},{8.2f,"ErvilhaQuica",0,.3f},{Hand,"ImpSaco",2,.6f},{Hand+.4f,"CorrenteTilinta",4,.6f},{Hand+.9f,"CorrenteTilinta",4,.3f},{14.25f,"EscuroLata",2,.3f},{15.3f,"CorrenteTilinta",4,.3f}};
}
}
