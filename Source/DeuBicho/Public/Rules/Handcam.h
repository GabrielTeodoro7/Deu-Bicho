#pragma once
#include <algorithm>
#include "Rules/Recap.h"

// The hand camera (asked 29/12, a camcorder, not a phone): a raccoon picks it up and films the night. Three things pay: the Fiscal or a
// monster in frame (closer pays more, and closer is where he grabs you), a friend getting scared, and a friend's
// funny moment. His best take goes into the camera reel and the end-of-night awards, and its tier gives a bonus.
// What each tier gives is still the author's call; Bonus() only says the tier. Ticks are 0.05 s.
namespace deubicho {
enum class ETier : uint8_t { None, Bronze, Prata, Ouro };
struct FTake { int who=-1,from=-1,to=-1,monster=0,friends=0,funny=0; int Score() const { return std::min(100,monster/20+friends+funny); } };

struct Handcam {
  static constexpr int Players=Recap::Players,Longest=400; // one take is 20 s at most: the tape is a raccoon's
  static constexpr int Prata=60,Ouro=90;
  static constexpr double Close=4,Mid=8,Far=12;            // metres

  void Start() { *this=Handcam{}; }
  void Begin(int who,int tick) { if (Valid(who) && tick>=0 && !On(who)) { now[who]=FTake{}; now[who].who=who; now[who].from=tick; } }
  void End(int who,int tick) {
    if (!On(who)) return;
    now[who].to=std::max(tick,now[who].from);
    if (now[who].Score()>best[who].Score()) best[who]=now[who];
    now[who].from=-1;
  }
  bool On(int who) const { return Valid(who) && now[who].from>=0; }
  // Every tick he films: is a monster in frame, and how far. Caught means the take ends there, kept.
  void Frame(int who,int tick,bool monster,double metres) {
    if (!On(who)) return;
    if (tick-now[who].from>=Longest) { End(who,tick); return; }
    if (monster && metres<Far) now[who].monster+=metres<Close ? 3 : metres<Mid ? 2 : 1;
  }
  // Something happened to a friend while he was in frame: a fright pays as friends, anything else as funny.
  void Saw(int who,int subject,EMoment kind,int score) {
    if (!On(who) || subject==who || !Valid(subject)) return;
    (kind==EMoment::Susto ? now[who].friends : now[who].funny)+=std::clamp(score,0,100)/2;
  }
  const FTake& Best(int who) const { static const FTake none; return Valid(who) ? best[who] : none; }
  static ETier Tier(int score) { return score>=Ouro ? ETier::Ouro : score>=Prata ? ETier::Prata : score>=Handcam_Bronze ? ETier::Bronze : ETier::None; }
  // At the end screen: his best take joins the reel and the awards.
  void Report(Recap& r) const {
    for (int i=0;i<Players;++i) if (best[i].Score()>=Handcam_Bronze) {
      r.Filmed(i,best[i].Score());
      r.Moment(EMoment::Filmagem,i,(best[i].from+best[i].to)/2,best[i].Score());
    }
  }
private:
  static bool Valid(int who) { return who>=0 && who<Players; }
  FTake now[Players]{},best[Players]{};
};
} // namespace deubicho
