#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Eight chapters between an empty pantry and four endings. A bad night costs something, never the campaign.
#include "Rules/Burrow.h"
namespace deubicho {
enum class EChoice : int { // each value is its bit in Campaign::choices
  Obey=1<<0, Question=1<<1,   // ch 3: do as Dom Guaxin says, or ask who Beto was
  Share=1<<2,                 // ch 4: feed the burrow next door
  Plate=1<<3,                 // ch 5: leave the seventh plate at the store
  Sell=1<<4, Burn=1<<5,       // ch 6: the factory batch
  Sign=1<<6, Break=1<<7, Publish=1<<8, Dinner=1<<9 // the finale: only one, and it is final
};
enum class EClue : int { Badge=1<<0, Ledger=1<<1, Tape=1<<2, Timecard=1<<3, Poster=1<<4, Recipe=1<<5, Contract=1<<6, Door=1<<7 };
enum class ESupper : int { None, Full, Pantry, Neighbours, Basket }; // who fed the family tonight
enum class EEnding : int { None, Freedom, Deal, Secret, Hidden };

struct Campaign { // ints only: save every field, load them, then call Sane()
  static constexpr int Version=1, Chapters=8, Loan=80, DebtCap=120, BasketCost=6, Haul=99, AllClues=255, Finals=15<<6;
  int version=Version, chapter=1, night=1, misses=0;
  int pantry=4, debt=0, cans=0, handed=0, trust=0, left=0;
  int choices=0, clues=0;
  int haul=0, table=0; // food waiting for Split; saved, so quitting on that screen loses nothing

  static constexpr int Nights(int c) { return c==1 ? 3 : c==8 ? 1 : 2; }
  static constexpr int CansBy(int c) { return c<2 ? 0 : c<4 ? 1 : c<7 ? c-2 : 5; } // chapters 1, 3, 4, 5 and 6 hold one each
  bool Has(EChoice c) const { return (choices&int(c))!=0; }
  bool Has(EClue c) const { return (clues&int(c))!=0; }
  int ClueCount() const { int n=0; for (int b=clues; b; b&=b-1) ++n; return n; }
  bool Unlocked(int c) const { return c>=1 && c<=chapter; }
  bool Finale() const { return chapter==Chapters && night>Nights(Chapters); }
  bool Pending() const { return table>0; }
  int Meal() const { return Burrow{chapter}.Meal(); }
  int CanPrice() const { return 10+2*trust; }

  // Two empty nights in a row still move the story, so nobody is stuck on a night they cannot beat.
  void Night(int delivered,int target,bool escaped,bool leftBehind) {
    Split(0); // first: an unsettled last night may open the finale
    if (Finale()) return;
    haul=Range(escaped ? delivered : 0,0,Haul);
    table=Range(target,1,Haul);
    if (haul>0) misses=0;
    else if (++misses==2) { misses=0; haul=1; } // a pocketful: the first can must come home among food
    if (leftBehind) left=Range(left+1,0,9);
    else if (escaped && left>0) --left; // a clean escape brings one friend back
  }
  // The family eats first. toDon is what the player takes off the table to pay the debt.
  ESupper Split(int toDon) {
    if (!Pending()) return ESupper::None;
    const int paid=Range(toDon,0,haul<debt ? haul : debt), missing=table-(haul-paid);
    const int eaten=missing<Meal() ? missing : Meal();
    const bool moved=haul>0;
    ESupper supper=ESupper::Full;
    debt-=paid;
    haul=table=0;
    if (missing<=0) pantry=Range(pantry-missing,0,Burrow::Shelf);
    else if (pantry>=eaten) { pantry-=eaten; supper=ESupper::Pantry; }
    else {
      pantry=0;
      supper=chapter<2 || Has(EChoice::Share) ? ESupper::Neighbours : ESupper::Basket;
      if (supper==ESupper::Basket) debt=Range(debt+BasketCost,0,DebtCap); // his kindness has a price
    }
    if (moved) Advance();
    return supper;
  }
  bool HandCan() { // keeping it is the other choice: Dom Guaxin counts cans at the end of each chapter
    if (chapter<2 || cans<1 || Ending()!=EEnding::None) return false;
    debt=Range(debt-CanPrice(),0,DebtCap);
    --cans; ++handed;
    trust=Range(trust+1,-3,3);
    return true;
  }
  bool CanFind(EClue c) const {
    if (Ending()!=EEnding::None || Has(c) || chapter<From(c)) return false;
    return c!=EClue::Door || Has(EChoice::Question) || trust>=2; // someone asked, or he trusts them enough to confess
  }
  bool Find(EClue c) { if (!CanFind(c)) return false; clues|=int(c); return true; }
  bool CanChoose(EChoice c) const {
    if (Ending()!=EEnding::None || Has(c) || chapter<From(c)) return false;
    switch (c) {
      case EChoice::Obey: return !Has(EChoice::Question);
      case EChoice::Question: return !Has(EChoice::Obey);
      case EChoice::Share: return pantry>=6;
      case EChoice::Plate: return pantry>=3;
      case EChoice::Sell: return !Has(EChoice::Burn);
      case EChoice::Burn: return !Has(EChoice::Sell);
      case EChoice::Sign: return Finale(); // always open: the finale can never be a dead end
      case EChoice::Break: return Finale() && (debt==0 || cans>0); // owe nothing, or hold something he needs
      case EChoice::Publish: return Finale() && Has(EClue::Recipe) && ClueCount()>=5 && !Has(EChoice::Sell); // sold the proof
      case EChoice::Dinner: return Finale() && clues==AllClues && Has(EChoice::Plate) && left==0;
    }
    return false;
  }
  bool Choose(EChoice c) {
    if (!CanChoose(c)) return false;
    choices|=int(c);
    int bond=0;
    switch (c) {
      case EChoice::Obey: bond=1; debt=Range(debt-5,0,DebtCap); break;
      case EChoice::Question: bond=-1; break;
      case EChoice::Share: pantry-=6; break;
      case EChoice::Plate: pantry-=3; break;
      case EChoice::Sell: bond=1; debt=Range(debt-15,0,DebtCap); break;
      case EChoice::Burn: bond=-2; break;
      default: break;
    }
    trust=Range(trust+bond,-3,3);
    return true;
  }
  EEnding Ending() const {
    return Has(EChoice::Dinner) ? EEnding::Hidden : Has(EChoice::Publish) ? EEnding::Secret
      : Has(EChoice::Break) ? EEnding::Freedom : Has(EChoice::Sign) ? EEnding::Deal : EEnding::None;
  }
  // The disk is not trusted. An unknown version starts over: the caller keeps the old file.
  Campaign Sane() const {
    if (version!=Version) return Campaign{};
    Campaign s=*this;
    s.chapter=Range(chapter,1,Chapters);
    s.night=Range(night,1,Nights(s.chapter)+(s.chapter==Chapters ? 1 : 0));
    s.misses=Range(misses,0,1);
    s.pantry=Range(pantry,0,Burrow::Shelf);
    s.debt=s.chapter<2 ? 0 : Range(debt,0,DebtCap); // the first heist is only for the family
    s.cans=Range(cans,0,CansBy(s.chapter));
    s.handed=CansBy(s.chapter)-s.cans;
    s.trust=s.chapter<2 ? 0 : Range(trust,-3,3);
    s.left=Range(left,0,9);
    s.table=s.Finale() ? 0 : Range(table,0,Haul);
    s.haul=s.table>0 ? Range(haul,0,Haul) : 0;
    s.clues=s.choices=0;
    for (int b=1; b<=int(EClue::Door); b<<=1) if ((clues&b) && s.chapter>=From(EClue(b))) s.clues|=b;
    for (int b=1; b<int(EChoice::Sign); b<<=1) if ((choices&b) && s.chapter>=From(EChoice(b))) s.choices|=b;
    if (s.Has(EChoice::Obey)) s.choices&=~int(EChoice::Question);
    if (s.Has(EChoice::Sell)) s.choices&=~int(EChoice::Burn);
    for (int b=int(EChoice::Sign); b<=int(EChoice::Dinner); b<<=1) // an ending nobody earned goes back to the question
      if ((choices&Finals)==b && s.CanChoose(EChoice(b))) s.choices|=b;
    return s;
  }
private:
  static constexpr int Range(int v,int lo,int hi) { return v<lo ? lo : v>hi ? hi : v; }
  static constexpr int From(EClue c) { int n=1; for (int b=int(c); b>1; b>>=1) ++n; return n>7 ? 7 : n; }
  static constexpr int From(EChoice c) {
    return int(c)>=int(EChoice::Sign) ? 8 : int(c)>=int(EChoice::Sell) ? 6 : c==EChoice::Plate ? 5 : c==EChoice::Share ? 4 : 3;
  }
  void Advance() {
    if (++night<=Nights(chapter) || chapter==Chapters) return;
    if (chapter>1 && cans>0) trust=Range(trust-1,-3,3);
    cans+=CansBy(chapter+1)-CansBy(chapter);
    if (++chapter==2) debt=Loan; // only now: the can was his
    night=1;
  }
};
}
