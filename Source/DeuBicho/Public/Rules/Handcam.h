#pragma once
#include <algorithm>
#include "Rules/Recap.h"

// The hand camera (asked 29/12, a camcorder, not a phone): a raccoon picks it up and films the night. Three things pay: the Fiscal or a
// monster in frame (closer pays more, and closer is where he grabs you), a friend getting scared, and a friend's
// funny moment. His best take goes into the camera reel and the end-of-night awards, and its tier gives a bonus.
// The first time a raccoon's take reaches a tier, the camera gets better for the rest of the campaign (author, 29/12:
// "something for the next chapters"): bronze zoom, silver night vision, gold a flash that blinds the Fiscal for 1.5 s
// and then sends him straight at whoever flashed. Ticks are 0.05 s.
namespace deubicho {
enum class ETier : uint8_t { None, Bronze, Prata, Ouro };
enum class EGear : int { Zoom=1<<0, Night=1<<1, Flash=1<<2 }; // each value is its bit in CamGear::bits
// Saved next to the Campaign, not inside it: one int, so an old save keeps working.
struct CamGear {
  int bits=0;
  bool Has(EGear g) const { return (bits&int(g))!=0; }
  void Earn(ETier t) { if (t>=ETier::Bronze) bits|=int(EGear::Zoom); if (t>=ETier::Prata) bits|=int(EGear::Night); if (t>=ETier::Ouro) bits|=int(EGear::Flash); }
  CamGear Sane() const { return {bits&7}; }
  static constexpr const char* Name[]={"zoom: filma de mais longe","visão noturna: o visor enxerga no escuro","flash: cega o Fiscal por 1,5 s, uma vez por noite, e ele vem direto em você"};
};
struct FTake {
  int who=-1,from=-1,to=-1,monster=0,friends=0,funny=0,peak=-1,peakValue=-1; // peak: the tick the reel shows, not the whole take
  int Score() const { return std::min(100,monster/20+friends+funny); }
};

struct Handcam {
  static constexpr int Players=Recap::Players,Longest=400; // one take is 20 s at most: the tape is a raccoon's
  static constexpr int Prata=60,Ouro=90;
  static constexpr double Close=4,Mid=8,Far=12,Zoomed=16;  // metres; with the zoom the far band reaches 16 m
  static constexpr int FlashBlind=30;                      // 1.5 s, and the flash shows him exactly where you are ("não deixa fácil", 29/12)
  static constexpr double RecGlow=1.25;                    // the red REC light: the Fiscal sees a filming raccoon 25% farther in the dark
  static constexpr int Beasts=8,PerBeast=300,NewBeast=200; // staring at the same one stops paying after 15 points; each new one in the take pays 10 at once

  void Start(CamGear g={}) { *this=Handcam{}; gear=g.Sane(); }
  const CamGear& Gear() const { return gear; }
  void Begin(int who,int tick) { if (Valid(who) && tick>=0 && !On(who)) { now[who]=FTake{}; now[who].who=who; now[who].from=tick; for (int& b:onBeast[who]) b=-1; } }
  void End(int who,int tick) {
    if (!On(who)) return;
    now[who].to=std::max(tick,now[who].from);
    if (now[who].Score()>best[who].Score()) best[who]=now[who];
    now[who].from=-1;
  }
  bool On(int who) const { return Valid(who) && now[who].from>=0; }
  // Every tick he films: which monster is in frame (-1: none; 0 the Fiscal, the rest by kind), and how far.
  void Frame(int who,int tick,int beast,double metres) {
    if (!On(who)) return;
    if (tick-now[who].from>=Longest) { End(who,tick); return; }
    if (beast<0 || beast>=Beasts || metres>=(gear.Has(EGear::Zoom) ? Zoomed : Far)) return;
    int& got=onBeast[who][beast];
    if (got<0) { got=0; now[who].monster+=NewBeast; }        // variety pays more than staring
    const int add=std::min(metres<Close ? 3 : metres<Mid ? 2 : 1,PerBeast-got);
    got+=add; now[who].monster+=add;
    Peak(who,tick,metres<Close ? 30 : 0);                    // a monster in his face is a moment
  }
  // Something happened to a friend while he was in frame: a fright pays as friends, anything else as funny.
  // Caught while still filming is funny too: the take keeps going until the camera hits the floor.
  void Saw(int who,int subject,EMoment kind,int score,int tick) {
    if (!On(who) || !Valid(subject)) return;
    score=std::clamp(score,0,100);
    if (subject==who) { if (kind!=EMoment::Pego) return; now[who].funny+=score/2; Peak(who,tick,score); End(who,tick); return; }
    (kind==EMoment::Susto ? now[who].friends : now[who].funny)+=score/2;
    Peak(who,tick,score);
  }
  // Gold only: the flash, once a night per raccoon; true means the engine blinds the Fiscal for FlashBlind ticks.
  bool Flash(int who) { if (!Valid(who) || !gear.Has(EGear::Flash) || flashed[who]) return false; flashed[who]=true; return true; }
  // Caught with the camera on, it falls on the floor still holding his take (Saw ends it). A friend who picks it up
  // saves that take as his own best if it beats his, so going back for the camera is worth the risk.
  void Drop(int who,int cell) { if (Valid(who) && !On(who) && cell>=0) { floor=best[who]; floorCell=cell; best[who]=FTake{}; } }
  bool Pick(int who,int cell) {
    if (!Valid(who) || floorCell<0 || cell!=floorCell) return false;
    if (floor.Score()>best[who].Score()) { best[who]=floor; best[who].who=who; }
    floor=FTake{}; floorCell=-1; return true;
  }
  int Dropped() const { return floorCell; } // -1: nobody's camera on the floor
  const FTake& Best(int who) const { static const FTake none; return Valid(who) ? best[who] : none; }
  static ETier Tier(int score) { return score>=Ouro ? ETier::Ouro : score>=Prata ? ETier::Prata : score>=Handcam_Bronze ? ETier::Bronze : ETier::None; }
  // At the end screen: his best take joins the reel and the awards.
  // Also earns the camera upgrades: the campaign keeps the returned gear.
  CamGear Report(Recap& r) const {
    CamGear g=gear;
    for (int i=0;i<Players;++i) if (best[i].Score()>=Handcam_Bronze) {
      g.Earn(Tier(best[i].Score()));
      r.Filmed(i,best[i].Score());
      r.Moment(EMoment::Filmagem,i,best[i].peak>=0 ? best[i].peak : (best[i].from+best[i].to)/2,best[i].Score());
    }
    return g;
  }
private:
  static bool Valid(int who) { return who>=0 && who<Players; }
  void Peak(int who,int tick,int value) { if (value>now[who].peakValue) { now[who].peakValue=value; now[who].peak=tick; } }
  FTake now[Players]{},best[Players]{};
  int onBeast[Players][Beasts]{};
  bool flashed[Players]{};
  FTake floor; int floorCell=-1;
  CamGear gear;
};
} // namespace deubicho
