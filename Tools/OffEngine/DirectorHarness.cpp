// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The director's promises, on thousands of nights: believable ones, and ones where every fact is noise.
#include "Rules/Director.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <map>
#include <set>
#include <string>
using namespace deubicho;
using E=EEvent;
struct Dice { unsigned s; int operator()(int n) { s=1103515245u*s+12345u; return int((s>>16)%unsigned(n)); } };
struct Night { std::string seq; int events=0,first=0; };
enum class Crew { Good, Bad, Noise };

static Night Play(unsigned seed,int mode,Crew how,bool dom=true) {
  const double seconds=mode==3 ? 300 : 600;
  const int length=int(seconds*20);
  const double scale=seconds/600;
  Director d;
  d.Start(seed,mode,seconds);
  Dice dice{seed*7+1};
  Pulse p;
  p.free=3; p.apart=2; p.shelf=40; p.absent=15; p.meat=true; p.dom=dom;
  Night out;
  int live=0,omen=0,quiet=0,torches=0,blocked=0,flashes=0,toggles=0,lured=0,began=0,ended=0;
  bool seen[Events+1]={};
  E was=E::None;
  for (int t=1;t<=length;++t) {
    if (how==Crew::Noise) { // everything flickers, inside and outside sensible values
      if (!dice(4)) p={dice(3),dice(5),dice(5),dice(200)/100.,double(dice(100)),double(dice(4000)),dice(5)-1,dice(3) ? dice(187) : -1,dice(256),!dice(2),!dice(5),!dice(2),!dice(2),!dice(2),!dice(2)};
    } else if (t%100==0) {
      const bool bad=how==Crew::Bad;
      p.alert=dice(100)<(bad ? 20 : 6) ? 2 : dice(3)==0;
      p.hurt=bad ? 1+dice(2) : 0;
      p.free=3-p.hurt;
      p.calm=bad ? dice(60) : 99;
      p.food=double(t)/length*(bad ? .3 : 1.4);
      p.power=dice(3)>0;
    }
    if (how==Crew::Noise && !dice(300)) d.Finish();
    d.Tick(p);
    const auto& i=EventTable[int(d.event)];
    assert(d.Strength()>=0 && d.Strength()<=1 && d.Water()<=1 && d.Hearing()>=.4-1e-9 && d.Hearing()<=1);
    assert((d.phase==EPhase::Quiet)==(d.event==E::None));
    if (d.phase!=EPhase::Quiet) assert(d.Line()[0]);
    if (d.phase==EPhase::Quiet) { ++quiet; omen=live=0; }
    if (d.phase==EPhase::Omen) {
      if (!omen++) {
        assert(t>=70*scale*20-1 && p.alert<2 && p.free>0);
        if (!out.first) out.first=t;
        else assert(quiet>=45*scale*20-1); // room to breathe
        assert(!seen[int(d.event)]);
        seen[int(d.event)]=true;
        quiet=0;
      }
      assert(omen<=6*20+1);
    }
    for (int e=1;e<=Events;++e) if (d.Began(E(e))) {
      assert(E(e)==d.event && d.phase==EPhase::Live && omen>=4*20);
      ++began;
      out.seq+=char('A'+e);
      ++out.events;
      live=0;
      if (E(e)==E::Contract) assert(p.dom && mode!=3 && ((d.quota>0 && d.debt<0) || (d.quota<0 && !d.debt)) && !(d.quota>0 && p.food>=1) && t<length*.6);
      if (E(e)==E::Impostor) assert(d.target==p.apart && p.free>1);
      if (E(e)==E::Promo) assert(d.target==p.shelf && d.target>=0);
      if (E(e)==E::Intruder) assert(d.target>=0 && d.target<4 && p.absent&1<<d.target);
      if (E(e)==E::ExitBlocked) assert(!(p.dock && p.evidence && p.food>=1));
    }
    if (d.phase==EPhase::Live) { ++live; assert(live<=int(i.live*20)+1); }
    if (d.On(E::TorchesOut)) { ++torches; assert(p.alert<2 && !p.fading); }
    if (d.On(E::ExitBlocked)) { ++blocked; assert(length-t>=length/4); }
    flashes+=d.Flash(); toggles+=d.Toggle(); lured+=d.Lured();
    for (int e=1;e<=Events;++e) if (d.Ended(E(e))) { assert(!d.On(E(e)) && was==E(e)); ++ended; }
    was=d.event;
  }
  assert(d.phase==EPhase::Quiet && began==ended); // nothing outlives the shift
  assert(out.events<=Director::Most[mode] && torches<=18*20 && blocked<=60*20 && lured<=1);
  if (how!=Crew::Noise) {
    if (out.seq.find(char('A'+int(E::Storm)))!=std::string::npos) assert(flashes>=5*scale);
    if (out.seq.find(char('A'+int(E::Doors)))!=std::string::npos) assert(toggles>=5);
  }
  return out;
}

int main() {
  for (const auto& i:EventTable) if (&i!=EventTable) assert(std::strlen(i.omen) && std::strlen(i.end) && i.live>0);
  // Limits, on every mode, with every kind of night.
  long nights=0;
  for (int mode=0;mode<4;++mode) for (int how=0;how<3;++how) for (unsigned seed=0;seed<1500;++seed,++nights) {
    const auto a=Play(seed,mode,Crew(how));
    if (seed<100) { const auto b=Play(seed,mode,Crew(how)); assert(a.seq==b.seq && a.first==b.first); }
  }
  // Variety, and whether it answers to the crew.
  const char* names[]={"","flood","intruder","torches out","sale","doors","double","dock shut","storm","stranger","contract","virus"};
  int count[2][Events+1]={},full=0;
  std::set<std::string> kinds;
  std::map<std::string,int> often;
  for (int how=0;how<2;++how) for (unsigned seed=0;seed<4000;++seed) {
    const auto n=Play(seed,1,Crew(how));
    for (char c:n.seq) ++count[how][c-'A'];
    if (!how) { kinds.insert(n.seq); ++often[n.seq]; full+=n.events==3; }
  }
  int most=0;
  for (const auto& [k,n]:often) most=std::max(most,n);
  std::printf("director: %ld nights inside the limits; %zu different programmes in 4000 good nights, the commonest %.1f%%, three events in %.0f%%\n",nights,kinds.size(),most/40.,full/40.);
  for (int e=1;e<=Events;++e) std::printf("  %-12s good crew %4.1f%%   struggling %4.1f%%\n",names[e],count[0][e]/40.,count[1][e]/40.);
  assert(kinds.size()>400 && most<4000/50 && full>4000*8/10);
  for (int e=1;e<=Events;++e) assert(count[0][e]>40 && count[1][e]>40);
  for (E e:{E::Flood,E::Intruder,E::TorchesOut,E::ExitBlocked}) assert(count[0][int(e)]>1.2*count[1][int(e)]);
  for (E e:{E::Storm,E::Stranger}) assert(count[1][int(e)]>1.5*count[0][int(e)]);
  // Before they meet Dom there is no contract, and the first robbery stays theirs.
  for (unsigned seed=0;seed<500;++seed) assert(Play(seed,1,Crew::Good,false).seq.find(char('A'+int(E::Contract)))==std::string::npos);
  // The favour in the dark: twenty seconds without power, and he pays.
  int paid=0,late=0;
  for (unsigned seed=0;seed<3000;++seed) {
    Director d;
    d.Start(seed,1,600);
    Pulse p; p.free=2; p.power=true; // nothing else to offer but what always fits
    bool asked=false;
    for (int t=0;t<12000;++t) {
      d.Tick(p);
      if (d.On(E::Stranger) && d.favour==EFavour::LightsOut) { asked=true; p.power=seed%2; }
      if (d.phase==EPhase::Leaving && asked && d.event==E::Stranger) { (d.kept ? paid : late)++; assert(d.kept==(seed%2==0) && (!d.kept || !std::strcmp(d.Line(),FavourKept))); break; }
    }
  }
  assert(paid>20 && late>20);
  std::printf("  favour in the dark: paid %d, ignored %d\n",paid,late);
}
