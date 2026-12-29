#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>

// End of the night (approved 26/12): one award per raccoon, written for the badge, and the 3 worst frights
// as clip windows a streamer can cut straight away. The engine feeds the events; nothing here touches the world.
// Ticks are 0.05 s.
namespace deubicho {
enum class EAward : uint8_t { None, Gritou, MesmoArmario, Jaula, Heroi, Fantasma, Ultimo, Sobrevivente, Tentou, Count };
struct FAwardInfo { const char* title; const char* badge; }; // badge: the line under the title on the crachá
inline constexpr FAwardInfo AwardTable[]={
  {"",""},
  {"Mais gritou","o mercado inteiro ouviu."},
  {"Mesmo armário 3 vezes","ele já sabe o seu endereço."},
  {"Freguês da jaula","cliente fiel. muito fiel."},
  {"Herói do corredor","abriu a jaula pros amigos."},
  {"Fantasma","o Fiscal nem sabe que você veio."},
  {"Último a sair","apagou a luz por todo mundo."},
  {"Sobrevivente","saiu vivo. por pouco."},
  {"Fez o que pôde","amanhã tem mais."},
};
static_assert(sizeof(AwardTable)/sizeof(AwardTable[0])==int(EAward::Count));

struct FFright { int who=-1,tick=-1,score=0; };  // score: how bad, 0..100, from the engine (scream loudness, distance, virus kind)
struct FClip { int who=-1,tick=0,from=0,to=0,score=0; }; // from..to: the window to cut

struct Recap {
  static constexpr int Players=4,Lockers=32,Keep=64;
  static constexpr int ScreamLoud=70,Before=80,After=60,Apart=200; // fright score that counts as a scream; 4 s before, 3 s after; 10 s between clips
  static constexpr int SameLocker=3;

  void Start() { *this=Recap{}; }
  void Fright(int who,int tick,int score) {
    if (!Valid(who) || tick<0) return;
    score=std::clamp(score,0,100);
    if (score>=ScreamLoud) ++screams[who];
    if (count<Keep) frights[count++]={who,tick,score};
    else { // full: drop the mildest so a late, bad one still makes the cut
      int low=0; for (int i=1;i<Keep;++i) if (frights[i].score<frights[low].score) low=i;
      if (score>frights[low].score) frights[low]={who,tick,score};
    }
  }
  void Locker(int who,int locker) { if (Valid(who) && locker>=0 && locker<Lockers && lockers[who][locker]<255) ++lockers[who][locker]; }
  void Seen(int who) { if (Valid(who)) ++seen[who]; }
  void Caged(int who) { if (Valid(who)) ++caged[who]; }
  void Rescued(int by) { if (Valid(by)) ++rescues[by]; }
  void Out(int who,int tick) { if (Valid(who) && out[who]<0) out[who]=tick; }

  // One award each, never the same award twice, in this order of priority; whoever is left gets Sobrevivente or Fez o que pôde.
  void Awards(int crew,EAward (&result)[Players]) const {
    crew=std::clamp(crew,0,Players);
    for (auto& r:result) r=EAward::None;
    const EAward order[]={EAward::Gritou,EAward::MesmoArmario,EAward::Heroi,EAward::Jaula,EAward::Fantasma,EAward::Ultimo};
    for (EAward a:order) {
      int best=-1,bestValue=0;
      for (int i=0;i<crew;++i) {
        if (result[i]!=EAward::None) continue;
        const int v=Value(a,i);
        if (v>bestValue) { best=i; bestValue=v; } // ties go to the lower seat: stable on every machine
      }
      if (best>=0) result[best]=a;
    }
    for (int i=0;i<crew;++i) if (result[i]==EAward::None) result[i]=out[i]>=0 ? EAward::Sobrevivente : EAward::Tentou;
  }
  // The 3 worst frights, worst first, at least 10 s apart so no two clips show the same moment.
  int Worst(FClip (&clips)[3]) const {
    FFright sorted[Keep]; std::copy(frights,frights+count,sorted);
    std::stable_sort(sorted,sorted+count,[](const FFright& a,const FFright& b){ return a.score>b.score || (a.score==b.score && a.tick<b.tick); });
    int n=0;
    for (int i=0;i<count && n<3;++i) {
      bool near=false; for (int k=0;k<n;++k) near|=std::abs(clips[k].tick-sorted[i].tick)<Apart;
      if (!near) clips[n++]={sorted[i].who,sorted[i].tick,std::max(0,sorted[i].tick-Before),sorted[i].tick+After,sorted[i].score};
    }
    return n;
  }
  int Screams(int who) const { return Valid(who) ? screams[who] : 0; }

private:
  static bool Valid(int who) { return who>=0 && who<Players; }
  int Value(EAward a,int i) const {
    switch (a) {
      case EAward::Gritou: return screams[i];
      case EAward::MesmoArmario: { int m=0; for (int l=0;l<Lockers;++l) m=std::max(m,int(lockers[i][l])); return m>=SameLocker ? m : 0; }
      case EAward::Heroi: return rescues[i];
      case EAward::Jaula: return caged[i]>=2 ? caged[i] : 0;
      case EAward::Fantasma: return out[i]>=0 && seen[i]==0 ? 1 : 0;
      case EAward::Ultimo: { if (out[i]<0) return 0; for (int k=0;k<Players;++k) if (k!=i && out[k]>out[i]) return 0; int others=0; for (int k=0;k<Players;++k) others+=k!=i && out[k]>=0; return others ? 1 : 0; }
      default: return 0;
    }
  }
  FFright frights[Keep]{};
  int count=0,screams[Players]{},seen[Players]{},caged[Players]{},rescues[Players]{},out[Players]={-1,-1,-1,-1};
  uint8_t lockers[Players][Lockers]{};
};
} // namespace deubicho
