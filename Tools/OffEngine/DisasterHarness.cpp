#undef NDEBUG
#include "HappyMart.h"
#include "Rules/Disaster.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <set>
using namespace deubicho;
using S=ECrewStatus;
int main() {
  FHeistSession g; g.Start(12,4); g.Cage=Dock::Index(0,0);
  FDisaster d;
  const auto tick=[&](int hunted=-1) { d.Watch(g,hunted,.05); };
  tick();
  // 1 falls twice, and 2 picks him up the first time.
  g.Crew[1].state=S::Downed; tick(); tick(); assert(d.Of[1].downs==1);
  g.Crew[1].helper=2; tick(); g.Crew[1].helper=-1; g.Crew[1].state=S::Recovering; tick();
  assert(d.Of[2].raised==1 && d.Of[2].freed==0);
  g.Crew[1].state=S::Healthy; tick(); assert(d.Of[2].raised==1);
  g.Crew[1].state=S::Bleeding; tick(); assert(d.Of[1].downs==2);
  g.Crew[1].state=S::Carried; tick(); g.Crew[1].state=S::Downed; tick(); assert(d.Of[1].downs==2); // put back down is not another fall
  // He takes him, 3 opens the cage.
  g.Crew[1].state=S::Captured; g.Crew[1].jailed=1; tick(); g.Crew[1].helper=3; tick();
  g.Crew[1].helper=-1; g.Crew[1].state=S::Recovering; tick();
  assert(d.Of[3].freed==1 && d.Of[3].raised==0 && d.Of[1].cages==1);
  g.Crew[1].state=S::Healthy;
  for (int i=0;i<15;++i) d.Noise(0);
  d.Noise(-1); d.Noise(4);
  d.Walk(0,100); d.Walk(0,5000); d.Walk(0,-3); assert(d.Of[0].metres==1);
  for (int i=0;i<200;++i) tick(2);
  assert(d.Of[2].hunted>9.9 && d.Of[2].hunted<10.1);
  FDisaster::FAward a[4]; d.Judge(4,a);
  assert(a[0].title==ETitle::Alarm && a[0].value==15);
  assert(a[2].title==ETitle::Medic && a[3].title==ETitle::Locksmith);
  assert(a[1].title==ETitle::Regular || a[1].title==ETitle::Doormat);
  std::set<ETitle> seen; for (auto& x:a) assert(seen.insert(x.title).second);
  FDisaster::FAward none[4]; FDisaster{}.Judge(4,none); for (auto& x:none) assert(x.title==ETitle::Tourist);
  // Feats: each of them only for what happened.
  auto won=g; won.Round.Result=EHeistResult::Won; won.Outcome=EEscape::Perfect; won.Round.LootTarget=0;
  for (auto& c:won.Crew) c.state=S::Extracted;
  assert(d.Earned(won,27)&NoNoise); assert(!(d.Earned(won,27)&PerfectPlan)); assert(!(d.Earned(won,27)&Overtime)); assert(d.Earned(won,29.5)&Overtime);
  assert(FDisaster{}.Earned(won,27)&PerfectPlan); assert(FDisaster{}.Earned(won,27)&FamilyFirst);
  auto left=won; left.Crew[1].state=S::Captured; assert(d.Earned(left,27)&FalseFriend); assert(!(d.Earned(left,27)&(FamilyFirst|LastRaccoon)));
  left.Crew[2].state=left.Crew[3].state=S::Dead; assert(d.Earned(left,27)&LastRaccoon);
  auto lost=g; lost.Round.LootTarget=12; lost.Round.Result=EHeistResult::Lost; lost.Outcome=EEscape::Defeat;
  const auto f=d.Earned(lost,27); assert((f&RealBug) && (f&DomSad) && !(f&(FalseFriend|JustBread|LastRaccoon|PerfectPlan|FamilyFirst|Overtime|FlyingCart)));
  d.cart=true; assert(d.Earned(lost,27)&FlyingCart);
  for (int i=1;i<9;++i) { const char* p=std::strchr(TitleText[i].line,'%'); assert(p && p[1]=='d' && !std::strchr(p+1,'%')); } // the engine prints exactly one number
  std::puts("disaster ok");
}
