#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdlib>

// End of the night (approved 26/12): one award per raccoon, written for the badge, and the 3 worst frights
// as clip windows a streamer can cut straight away. The engine feeds the events; nothing here touches the world.
// Ticks are 0.05 s.
namespace deubicho {
inline constexpr int Handcam_Bronze=30; // a take worth a prize; Handcam.h uses the same number for its first tier
enum class EAward : uint8_t { None, Gritou, MesmoArmario, Jaula, Heroi, Fantasma, Ultimo, Sobrevivente, Tentou, Isca, PorUmFio, Fominha, Cinegrafista, Count }; // new ones go before Count so the old numbers stay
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
  {"Isca da turma","correu pro Fiscal te seguir."},
  {"Por um fio","o Fiscal quase. quase."},
  {"Fominha","levou mais do que cabia."},
  {"Cinegrafista","filmou o que ninguém quis ver."},
};
static_assert(sizeof(AwardTable)/sizeof(AwardTable[0])==int(EAward::Count));

// What a moment was, for the security-camera reel (asked 29/12): the frights, and the funny ones around them.
enum class EMoment : uint8_t { Susto, Quase, Pego, Resgate, Tombo, Conversa, Filmagem, Count }; // Quase: got away from his hands; Tombo: fell, crashed into a shelf, dropped the loot; Conversa: 2+ friends laughing or yelling together on voice
inline constexpr const char* MomentName[]={"susto","por um fio","pego","resgate","tombo","conversa","filmagem"};
static_assert(sizeof(MomentName)/sizeof(MomentName[0])==int(EMoment::Count));
struct FFright { int who=-1,tick=-1,score=0; EMoment kind=EMoment::Susto; unsigned voices=0; }; // voices: who is heard in a Conversa  // score: how bad, 0..100, from the engine (scream loudness, distance, virus kind)
struct FClip { int who=-1,tick=0,from=0,to=0,score=0,crowd=1; EMoment kind=EMoment::Susto; unsigned voices=0; }; // crowd: raccoons that screamed in the same second // from..to: the window to cut

struct Recap {
  static constexpr int Players=4,Lockers=32,Keep=64;
  static constexpr int ScreamLoud=70,Before=80,After=60,Apart=200; // fright score that counts as a scream; 4 s before, 3 s after; 10 s between clips
  static constexpr int Reels=7,PerKind=2; // the camera reel: 3 moments plus one per raccoon, no more than 2 of a funny kind
  static constexpr int VoiceLoud=60,VoiceBurst=10,VoiceTogether=40; // voice level 0..100; loud for 0.5 s is a burst; bursts from 2+ friends within 2 s are a conversation
  static constexpr int SameLocker=3,Together=20,CrowdBonus=15; // a scream shared within 1 s ranks higher: the whole crew yelling is the clip

  void Start() { *this=Recap{}; }
  // Voice (asked 29/12): off until each player says yes on screen. Without his yes his voice is never looked at,
  // and saying no later drops his conversations; the engine keeps his audio only inside the clips and only until the end screen closes.
  void Consent(int who,bool yes) {
    if (!Valid(who)) return;
    voiceOk[who]=yes; run[who]=0; burst[who]=-1;
    if (!yes) { int k=0; for (int i=0;i<count;++i) if (!(frights[i].kind==EMoment::Conversa && Speaks(frights[i],who))) frights[k++]=frights[i]; count=k; }
  }
  bool VoiceOk(int who) const { return Valid(who) && voiceOk[who]; }
  // Every tick, the loudness of each player's voice. Only loudness is used: nothing here hears words.
  void Voice(int who,int tick,int level) {
    if (!VoiceOk(who) || tick<0) return;
    if (tick!=heard[who]+1) run[who]=0; // a gap in the samples ends the burst
    heard[who]=tick;
    if (level<VoiceLoud) { run[who]=0; return; }
    peak[who]=++run[who]==1 ? level : std::max(peak[who],level);
    if (run[who]!=VoiceBurst) return;
    burst[who]=tick;
    int together=0,loud=peak[who],first=who; unsigned mask=0;
    for (int k=0;k<Players;++k) if (voiceOk[k] && burst[k]>=0 && tick-burst[k]<=VoiceTogether) { ++together; mask|=1u<<k; loud=std::max(loud,peak[k]); if (burst[k]<burst[first]) first=k; }
    if (together<2 || tick-lastTalk<Apart) return;      // one per 10 s is plenty
    lastTalk=tick;
    Log({first,tick,std::min(100,loud/2+20*together),EMoment::Conversa,mask});
  }
  void Fright(int who,int tick,int score) {
    if (!Valid(who) || tick<0) return;
    score=std::clamp(score,0,100);
    if (score>=ScreamLoud) ++screams[who];
    Log({who,tick,score,EMoment::Susto});
  }
  // A moment for the reel that is not a fright; the awards still come from Close/Caged/Rescued.
  void Moment(EMoment kind,int who,int tick,int score) {
    if (!Valid(who) || tick<0 || kind==EMoment::Susto || kind==EMoment::Conversa || kind>=EMoment::Count) return; // Conversa only comes from Voice()
    Log({who,tick,std::clamp(score,0,100),kind});
  }
  void Locker(int who,int locker) { if (Valid(who) && locker>=0 && locker<Lockers && lockers[who][locker]<255) ++lockers[who][locker]; }
  void Seen(int who) { if (Valid(who)) ++seen[who]; }
  void Caged(int who) { if (Valid(who)) ++caged[who]; }
  void Rescued(int by) { if (Valid(by)) ++rescues[by]; }
  void Out(int who,int tick) { if (Valid(who) && out[who]<0) out[who]=tick; }
  void Chased(int who) { if (Valid(who)) ++chases[who]; }
  void Close(int who) { if (Valid(who)) ++close[who]; } // the Fiscal within reach and he still got away
  void Carried(int who,int food) { if (Valid(who) && food>0) carried[who]+=food; }
  void Filmed(int who,int score) { if (Valid(who)) filmed[who]=std::max(filmed[who],score); } // his best take on the hand camera (Handcam.h)

  // One award each, never the same award twice, in this order of priority; whoever is left gets Sobrevivente or Fez o que pôde.
  void Awards(int crew,EAward (&result)[Players]) const {
    crew=std::clamp(crew,0,Players);
    for (auto& r:result) r=EAward::None;
    const EAward order[]={EAward::Gritou,EAward::MesmoArmario,EAward::Heroi,EAward::Jaula,EAward::Fantasma,EAward::Ultimo,EAward::Isca,EAward::PorUmFio,EAward::Fominha,EAward::Cinegrafista};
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
  int Worst(FClip (&clips)[3]) const { return Pick(clips,3,true,3); }
  // The security-camera reel (asked 29/12): every raccoon in the crew shows up, local or online, with his own worst
  // fright if he had one (his best moment if not); then the best of the rest, funny ones included. Frights may take
  // one slot per raccoon, each funny kind 2. Played in the order they happened.
  int Reel(int crew,FClip (&clips)[Reels]) const {
    crew=std::clamp(crew,1,Players);
    FClip all[Keep]; const int m=Sorted(all,false);
    int n=0,used[int(EMoment::Count)]{};
    const auto cap=[&](EMoment k){ return k==EMoment::Susto ? std::max(PerKind,crew) : PerKind; };
    const auto take=[&](const FClip& c){
      if (n>=3+crew || used[int(c.kind)]>=cap(c.kind)) return false;
      for (int k=0;k<n;++k) if (std::abs(clips[k].tick-c.tick)<Apart) return false;
      clips[n++]=c; ++used[int(c.kind)]; return true;
    };
    for (int who=0;who<crew;++who) { // his worst fright first, then anything of his
      bool done=false;
      for (int pass=0;pass<2 && !done;++pass) for (int i=0;i<m && !done;++i) if (all[i].who==who && (pass || all[i].kind==EMoment::Susto)) done=take(all[i]);
    }
    for (int i=0;i<m;++i) if (all[i].who<crew) take(all[i]);
    std::sort(clips,clips+n,[](const FClip& a,const FClip& b){ return a.tick<b.tick; });
    return n;
  }
  static int Rank(const FClip& c) { return c.score+CrowdBonus*(c.crowd-1); }
  int Screams(int who) const { return Valid(who) ? screams[who] : 0; }

private:
  static bool Valid(int who) { return who>=0 && who<Players; }
  static bool Speaks(const FFright& f,int who) { return f.voices>>who&1u; }
  void Log(const FFright& f) {
    if (count<Keep) { frights[count++]=f; return; }
    int low=0; for (int i=1;i<Keep;++i) if (frights[i].score<frights[low].score) low=i; // full: drop the mildest so a late, bad one still makes the cut
    if (f.score>frights[low].score) frights[low]=f;
  }
  int Sorted(FClip (&sorted)[Keep],bool scaresOnly) const {
    int m=0;
    for (int i=0;i<count;++i) {
      const FFright& f=frights[i];
      if (scaresOnly && f.kind!=EMoment::Susto) continue;
      sorted[m++]={f.who,f.tick,std::max(0,f.tick-Before),f.tick+After,f.score,f.kind==EMoment::Susto ? Crowd(f) : 1,f.kind,f.voices};
    }
    std::stable_sort(sorted,sorted+m,[](const FClip& a,const FClip& b){ return Rank(a)>Rank(b) || (Rank(a)==Rank(b) && a.tick<b.tick); });
    return m;
  }
  int Pick(FClip* clips,int most,bool scaresOnly,int perKind) const {
    FClip sorted[Keep]; const int m=Sorted(sorted,scaresOnly);
    int n=0,used[int(EMoment::Count)]{};
    for (int i=0;i<m && n<most;++i) {
      if (used[int(sorted[i].kind)]>=perKind) continue;
      bool near=false; for (int k=0;k<n;++k) near|=std::abs(clips[k].tick-sorted[i].tick)<Apart;
      if (!near) { clips[n++]=sorted[i]; ++used[int(sorted[i].kind)]; }
    }
    return n;
  }
  int Crowd(const FFright& f) const { // f's own raccoon plus every other one who screamed within a second of it
    if (f.score<ScreamLoud) return 1;
    bool in[Players]{}; in[f.who]=true;
    for (int i=0;i<count;++i) if (frights[i].kind==EMoment::Susto && frights[i].score>=ScreamLoud && std::abs(frights[i].tick-f.tick)<=Together) in[frights[i].who]=true;
    int n=0; for (bool b:in) n+=b; return n;
  }
  int Value(EAward a,int i) const {
    switch (a) {
      case EAward::Gritou: return screams[i];
      case EAward::MesmoArmario: { int m=0; for (int l=0;l<Lockers;++l) m=std::max(m,int(lockers[i][l])); return m>=SameLocker ? m : 0; }
      case EAward::Heroi: return rescues[i];
      case EAward::Jaula: return caged[i]>=2 ? caged[i] : 0;
      case EAward::Fantasma: return out[i]>=0 && seen[i]==0 ? 1 : 0;
      case EAward::Isca: return chases[i]>=2 ? chases[i] : 0;
      case EAward::PorUmFio: return close[i]>=2 ? close[i] : 0;
      case EAward::Fominha: return carried[i];
      case EAward::Cinegrafista: return filmed[i]>=Handcam_Bronze ? filmed[i] : 0;
      case EAward::Ultimo: { if (out[i]<0) return 0; for (int k=0;k<Players;++k) if (k!=i && out[k]>out[i]) return 0; int others=0; for (int k=0;k<Players;++k) others+=k!=i && out[k]>=0; return others ? 1 : 0; }
      default: return 0;
    }
  }
  FFright frights[Keep]{};
  bool voiceOk[Players]{}; int run[Players]{},heard[Players]={-2,-2,-2,-2},peak[Players]{},burst[Players]={-1,-1,-1,-1},lastTalk=-1000000;
  int filmed[Players]{};
  int count=0,screams[Players]{},chases[Players]{},close[Players]{},carried[Players]{},seen[Players]{},caged[Players]{},rescues[Players]{},out[Players]={-1,-1,-1,-1};
  uint8_t lockers[Players][Lockers]{};
};
} // namespace deubicho
