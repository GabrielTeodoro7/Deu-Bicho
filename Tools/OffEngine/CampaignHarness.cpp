#include "Rules/Campaign.h"
#include "Rules/Script.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <random>
#include <set>
#include <string>
#include <type_traits>
using namespace deubicho;

static_assert(std::is_trivially_copyable<Campaign>::value && sizeof(Campaign)==14*sizeof(int), "new field: teach Sane() about it");
static bool Same(const Campaign& a,const Campaign& b) { return std::memcmp(&a,&b,sizeof a)==0; }
static void Check(const Campaign& c) { // a state the rules produce must survive a save untouched
  assert(Same(c,c.Sane()));
  if (c.chapter==1) assert(c.debt==0 && c.cans==0 && c.trust==0);
  assert(!c.Finale() || c.Ending()!=EEnding::None || c.CanChoose(EChoice::Sign));
}
static void Eat(Campaign& c,int food,int pay=0) { c.Night(food,7,food>0,false); c.Split(pay); Check(c); }
static void To(Campaign& c,int chapter,int food=9) { while (c.chapter<chapter) Eat(c,food); }
static int Finish(Campaign c) { int n=0; for (; !c.Finale(); ++n) { assert(n<32); Eat(c,0); } return n; }

static size_t longest=0;
static int lines=0;
static std::set<std::string> seen;
static void Line(const char* text) {
  size_t n=0;
  for (const char* p=text; *p; ++p) n+=(static_cast<unsigned char>(*p)&0xC0)!=0x80;
  if (n<1 || n>90 || !seen.insert(text).second) { std::printf("bad line (%zu): %s\n",n,text); assert(false); }
  if (n>longest) longest=n;
  ++lines;
}
template <size_t N> static void Scene(const FLine (&s)[N],size_t lo,size_t hi) {
  assert(N>=lo && N<=hi);
  for (const auto& l:s) { assert(l.who<Who::Count); Line(l.text); }
}

int main() {
  // The first heist is only for the family. The debt arrives with the can, after it.
  Campaign c;
  for (int i=0;i<3;++i) { assert(c.chapter==1 && !c.HandCan()); Eat(c,9,99); }
  assert(c.chapter==2 && c.debt==Campaign::Loan && c.cans==1 && c.pantry==10);
  assert(c.Unlocked(2) && !c.Unlocked(3) && !c.Unlocked(0));

  // Same food, two different nights.
  Campaign family=c, debt=c;
  family.Night(10,7,true,false); assert(family.Split(0)==ESupper::Full && family.pantry==13 && family.debt==80);
  debt.Night(10,7,true,false); assert(debt.Split(10)==ESupper::Pantry && debt.pantry==8 && debt.debt==70);
  Campaign poor=c; poor.pantry=0;
  poor.Night(0,7,false,false); assert(poor.Split(0)==ESupper::Basket && poor.debt==86 && poor.night==1);
  To(c,4); assert(c.Choose(EChoice::Share)); c.pantry=0;
  c.Night(0,7,false,false); assert(c.Split(0)==ESupper::Neighbours && c.debt==80); // the favour comes back

  // Four endings.
  Campaign deal; To(deal,8); Eat(deal,9); // handed nothing, but signed
  assert(deal.Choose(EChoice::Sign) && deal.Ending()==EEnding::Deal && !deal.Choose(EChoice::Break) && !deal.HandCan());
  Campaign held; To(held,8); Eat(held,9);
  assert(held.cans==5 && held.trust==-3 && held.Choose(EChoice::Break) && held.Ending()==EEnding::Freedom);
  Campaign paid;
  while (!paid.Finale()) { Eat(paid,14,7); paid.HandCan(); }
  assert(paid.debt==0 && paid.cans==0 && paid.trust==3 && paid.Choose(EChoice::Break)); // the honest way out
  Campaign broke;
  while (!broke.Finale()) { Eat(broke,1); broke.HandCan(); }
  assert(broke.debt>0 && !broke.CanChoose(EChoice::Break) && broke.CanChoose(EChoice::Sign)); // choices weigh
  Campaign secret; To(secret,8); Eat(secret,9);
  for (int b=1;b<=int(EClue::Recipe);b<<=1) { assert(!secret.CanChoose(EChoice::Publish)); assert(secret.Find(EClue(b))); }
  assert(!secret.Find(EClue::Door)); // nobody asked and he does not trust them
  Campaign sold=secret; assert(sold.Choose(EChoice::Sell) && !sold.CanChoose(EChoice::Publish));
  assert(secret.Choose(EChoice::Publish) && secret.Ending()==EEnding::Secret);
  Campaign hidden; To(hidden,3); assert(!hidden.Choose(EChoice::Plate) && hidden.Choose(EChoice::Question) && !hidden.Choose(EChoice::Obey));
  To(hidden,5); assert(hidden.Choose(EChoice::Plate));
  hidden.Night(9,7,true,true); hidden.Split(0); assert(hidden.left==1);
  To(hidden,8); Eat(hidden,9); assert(hidden.left==0);
  for (int b=1;b<=int(EClue::Door);b<<=1) { assert(!hidden.CanChoose(EChoice::Dinner)); assert(hidden.Find(EClue(b))); }
  Campaign alone=hidden; alone.left=1; assert(!alone.CanChoose(EChoice::Dinner));
  assert(hidden.Choose(EChoice::Dinner) && hidden.Ending()==EEnding::Hidden);
  Check(hidden); Check(secret); Check(held); Check(deal);
  assert(Finish(Campaign{})==32); // losing every single night still reaches the finale

  // Saves: an ending nobody earned is asked again; an unknown version starts clean.
  Campaign forged; forged.chapter=8; forged.night=2; forged.debt=50; forged.choices=int(EChoice::Dinner);
  assert(forged.Sane().Ending()==EEnding::None && forged.Sane().Finale());
  forged.version=99; assert(Same(forged.Sane(),Campaign{}));

  std::mt19937 rng(1996);
  const auto roll=[&](int n) { return int(rng()%unsigned(n)); };
  const auto wild=[&] { return roll(4) ? int(rng()) : roll(12)-2; };
  int ends[5]={}, most=0;
  for (int i=0;i<20000;++i) {
    Campaign r;
    const int skill=roll(101), curious=roll(101), generous=roll(101);
    int nights=0;
    while (!r.Finale()) {
      assert(++nights<=32);
      r.Night(roll(50) ? roll(24) : wild(),roll(50) ? 7+roll(7) : wild(),roll(100)<skill,roll(100)>=skill && roll(2));
      Check(r);
      r.Split(roll(3) ? roll(12) : wild()); Check(r);
      if (roll(100)<generous) r.HandCan();
      Check(r);
      for (int b=1;b<=int(EClue::Door);b<<=1) if (roll(100)<curious) r.Find(EClue(b));
      if (roll(2)) r.Choose(EChoice(1<<roll(6)));
      Check(r);
      if (i%100==0) Finish(r); // from anywhere, by losing only
    }
    if (nights>most) most=nights;
    while (r.Ending()==EEnding::None) r.Choose(EChoice(1<<(6+roll(4))));
    Check(r);
    ++ends[int(r.Ending())];
    const Campaign frozen=r;
    r.Night(9,7,true,true); r.Split(3); r.HandCan(); r.Find(EClue::Door); r.Choose(EChoice::Sign);
    assert(Same(r,frozen));
  }
  for (int e=1;e<5;++e) assert(ends[e]>0);
  for (int i=0;i<20000;++i) { // any garbage on disk becomes a campaign that can end
    int raw[14];
    for (int& v:raw) v=wild();
    raw[0]=Campaign::Version;
    Campaign r; std::memcpy(&r,raw,sizeof r);
    r=r.Sane(); Check(r); Finish(r);
  }

  Scene(Opening,8,12); Scene(Homecoming,8,16); Scene(MeetDom,10,16); Scene(DomRadio,15,15); Scene(Family,12,12);
  for (const auto& bot:Bots) { Scene(bot,5,5); for (const auto& l:bot) assert(l.who==bot[0].who); }
  int weight[4]={}, hint[3]={}, last=0;
  for (const auto& a:Loudspeaker) {
    assert(a.weight>=last && a.weight<=3); // the store gets worse, never better
    last=a.weight; ++weight[a.weight]; ++hint[int(a.hint)]; Line(a.text);
  }
  assert(weight[0]+weight[1]+weight[2]+weight[3]==24 && weight[0] && weight[1] && weight[2] && weight[3] && hint[1] && hint[2]);
  std::printf("campaign ok: 20000 runs, at most %d nights | freedom %d, deal %d, secret %d, hidden %d | 20000 broken saves\n",
    most,ends[1],ends[2],ends[3],ends[4]);
  std::printf("script ok: %d lines, longest %zu of 90 | speaker: %d neutral, %d true, %d lies\n",lines,longest,hint[0],hint[1],hint[2]);
}
