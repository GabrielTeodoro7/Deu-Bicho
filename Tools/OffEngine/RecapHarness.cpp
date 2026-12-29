#undef NDEBUG
// End of the night: one award each and never twice, the right raccoon for each, and the 3 worst frights 10 s apart.
#include "Rules/Recap.h"
#include <cassert>
#include <cstdio>
#include <cstring>
using namespace deubicho;
int main() {
  std::setvbuf(stdout,nullptr,_IONBF,0);
  { // the night of the example: seat 0 screams, seat 1 hides in locker 5 three times, seat 2 opens the cage twice, seat 3 is caught twice
    Recap r; r.Start();
    for (int t:{100,900,2000,5000}) r.Fright(0,t,90);
    r.Fright(1,3000,95);
    for (int k=0;k<3;++k) r.Locker(1,5);
    r.Locker(1,6);
    r.Rescued(2); r.Rescued(2);
    r.Caged(3); r.Caged(3); r.Seen(3);
    r.Seen(0); r.Seen(1); r.Seen(2);
    r.Out(0,15000); r.Out(1,15100); r.Out(2,14000); r.Out(3,16000);
    EAward a[4]; r.Awards(4,a);
    assert(a[0]==EAward::Gritou && a[1]==EAward::MesmoArmario && a[2]==EAward::Heroi && a[3]==EAward::Jaula);
    FClip c[3]; const int n=r.Worst(c);
    assert(n==3 && c[0].who==1 && c[0].score==95 && c[0].from==3000-Recap::Before && c[0].to==3000+Recap::After);
    assert(c[1].tick==100 && c[1].from==20 && c[2].tick==900); // oldest first among equals; the window never starts before 0
  }
  { // locker 2 times is not enough; a quiet night still gives everybody something fitting
    Recap r; r.Start();
    r.Locker(0,1); r.Locker(0,1); r.Fright(0,50,40);
    r.Out(0,100); r.Out(1,200);
    EAward a[4]; r.Awards(3,a);
    assert(a[0]==EAward::Fantasma && a[1]==EAward::Ultimo && a[2]==EAward::Tentou && a[3]==EAward::None);
    FClip c[3]; assert(r.Worst(c)==1);
  }
  { // frights close together make one clip; a full log still keeps a late, bad one
    Recap r; r.Start();
    for (int t=0;t<Recap::Keep*10;t+=10) r.Fright(t/10%4,t,30);
    r.Fright(2,99999,99);
    FClip c[3]; const int n=r.Worst(c);
    assert(n==3 && c[0].tick==99999 && c[0].who==2);
    for (int i=0;i<n;++i) for (int k=0;k<i;++k) assert(std::abs(c[i].tick-c[k].tick)>=Recap::Apart);
    r.Fright(-1,10,100); r.Fright(4,10,100); r.Locker(0,Recap::Lockers); r.Caged(9); // ignored
  }
  { // the new awards fill seats that would only get the generic ones: bait, near misses, most food
    Recap r; r.Start();
    for (int t:{100,900}) r.Fright(0,t,90);
    for (int k=0;k<3;++k) r.Chased(1);
    r.Close(2); r.Close(2); r.Close(3);
    r.Carried(3,5); r.Carried(1,2); r.Carried(2,-4);
    EAward a[4]; r.Awards(4,a);
    assert(a[0]==EAward::Gritou && a[1]==EAward::Isca && a[2]==EAward::PorUmFio && a[3]==EAward::Fominha);
    Recap q; q.Start(); q.Chased(0); q.Close(0); EAward b[4]; q.Awards(1,b); assert(b[0]==EAward::Tentou); // once is not enough
  }
  { // three raccoons screaming in the same second beat one louder scream alone
    Recap r; r.Start();
    r.Fright(0,1000,80); r.Fright(1,1010,75); r.Fright(2,1015,72); r.Fright(0,1012,40);
    r.Fright(3,5000,95);
    FClip c[3]; const int n=r.Worst(c);
    assert(n==2 && c[0].tick==1000 && c[0].crowd==3 && c[0].score==80 && c[1].tick==5000 && c[1].crowd==1);
    Recap q; q.Start(); q.Fright(0,10,80); q.Fright(0,15,90); FClip d[3]; q.Worst(d); assert(d[0].crowd==1 && d[0].tick==15); // the same raccoon twice is not a crowd
  }
  { // the camera reel, 1 raccoon: 4 moments, frights and funny ones, 2 of a kind at most, 10 s apart, in order
    Recap r; r.Start();
    r.Fright(0,4000,99); r.Fright(0,6000,98); r.Fright(0,9000,97); // 3 big frights: only 2 make the reel
    r.Moment(EMoment::Tombo,0,1000,60); r.Moment(EMoment::Quase,0,2000,80); r.Moment(EMoment::Pego,0,8000,70);
    r.Moment(EMoment::Resgate,0,8100,95);                          // 5 s after the catch: the bigger one wins the spot
    r.Moment(EMoment::Susto,0,500,100);                              // a fright must come through Fright()
    FClip c[Recap::Reels]; const int n=r.Reel(1,c);
    assert(n==4);
    const int ticks[]={2000,4000,6000,8100};
    for (int i=0;i<n;++i) assert(c[i].tick==ticks[i]);
    assert(c[0].kind==EMoment::Quase && c[3].kind==EMoment::Resgate && c[1].kind==EMoment::Susto);
    FClip w[3]; assert(r.Worst(w)==3 && w[2].tick==9000);             // the worst frights ignore the funny moments
    assert(r.Screams(0)==3);                                          // 3 loud frights; a near miss is not a scream
  }
  { // 4 online: everybody shows up with his own fright, even the quiet one; then the funny ones; 7 at most
    Recap r; r.Start();
    for (int t=0;t<6;++t) r.Fright(0,1000+t*500,95-t);              // seat 0 had a terrible night
    r.Fright(1,9000,40); r.Fright(2,12000,30);                       // mild ones still make it: they are theirs
    r.Moment(EMoment::Tombo,3,15000,20);                             // seat 3 never got scared, only fell over
    r.Moment(EMoment::Tombo,0,17000,90); r.Moment(EMoment::Quase,1,20000,85); r.Moment(EMoment::Resgate,2,23000,80);
    r.Moment(EMoment::Pego,5,26000,99);                              // bad seat: ignored
    FClip c[Recap::Reels]; const int n=r.Reel(4,c);
    assert(n==7);
    bool seen[4]{}; for (int i=0;i<n;++i) { seen[c[i].who]=true; if (i) assert(c[i].tick>c[i-1].tick); }
    assert(seen[0] && seen[1] && seen[2] && seen[3]);
    int frights=0; for (int i=0;i<n;++i) frights+=c[i].kind==EMoment::Susto; assert(frights>=3 && frights<=4);
    FClip two[Recap::Reels]; assert(r.Reel(2,two)==4);               // a crew of 2: room for 5, but only 2 frights and their 2 funny ones
    for (int i=0;i<4;++i) assert(two[i].who<2);
  }
  { // voice: nothing without a yes; 2 friends loud together is a conversation; saying no later drops it
    Recap r; r.Start();
    const auto loud=[&](int who,int from){ for (int t=from;t<from+12;++t) r.Voice(who,t,80); };
    loud(0,100); loud(1,110);
    FClip c[Recap::Reels]; assert(r.Reel(4,c)==0);                    // nobody said yes yet
    r.Consent(0,true); r.Consent(1,true); r.Consent(2,true);
    loud(0,1000); assert(r.Reel(4,c)==0);                              // one alone is not a conversation
    loud(1,1030);                                                      // 1.5 s later: together
    assert(r.Reel(4,c)==1 && c[0].kind==EMoment::Conversa && c[0].who==0 && c[0].voices==3u && c[0].score==80);
    loud(2,1060); loud(0,1080); assert(r.Reel(4,c)==1);                // still the same 10 s: no second one
    for (int t=3000;t<3012;++t) { r.Voice(1,t,50); r.Voice(2,t,90); }   // a quiet voice is not a burst
    assert(r.Reel(4,c)==1);
    loud(1,5000); loud(2,5005); assert(r.Reel(4,c)==2);
    r.Consent(1,false); assert(r.Reel(4,c)==0 && !r.VoiceOk(1));       // seat 1 was in both: both gone
    r.Voice(-1,0,99); r.Voice(7,0,99); r.Moment(EMoment::Conversa,0,9000,99); assert(r.Reel(4,c)==0); // ignored
  }
  // random nights: one award each, never repeated, every title and badge filled in
  unsigned x=7;
  for (int night=0;night<2000;++night) {
    Recap r; r.Start();
    const int crew=1+night%4;
    for (int e=0;e<200;++e) {
      x^=x<<13; x^=x>>17; x^=x<<5;
      const int who=int(x%4),kind=int(x/4%12),v=int(x/24%Recap::Lockers);
      switch (kind) {
        case 0: r.Fright(who,e*60,int(x/97%101)); break;
        case 1: r.Locker(who,v); break;
        case 2: r.Seen(who); break;
        case 3: if (x%7==0) r.Caged(who); break;
        case 4: if (x%9==0) r.Rescued(who); break;
        case 5: if (x%5==0) r.Out(who,e*60); break;
        case 6: r.Chased(who); break;
        case 7: if (x%3==0) r.Close(who); break;
        case 8: r.Carried(who,int(x%3)); break;
        case 9: r.Moment(EMoment(1+x/40%4),who,e*60,int(x/97%101)); break;
        case 10: r.Consent(who,x%3!=0); break;
        case 11: for (int t=0;t<12;++t) r.Voice(who,e*60+t,int(x/7%101)); break;
      }
    }
    EAward a[4]; r.Awards(crew,a);
    for (int i=0;i<4;++i) {
      if (i>=crew) { assert(a[i]==EAward::None); continue; }
      assert(a[i]!=EAward::None && std::strlen(AwardTable[int(a[i])].title) && std::strlen(AwardTable[int(a[i])].badge)<=40);
      for (int k=0;k<i;++k) assert(a[i]!=a[k] || a[i]==EAward::Sobrevivente || a[i]==EAward::Tentou);
    }
    FClip reel[Recap::Reels]; const int m=r.Reel(crew,reel); int kinds[int(EMoment::Count)]{};
    assert(m<=3+crew);
    for (int i=0;i<m;++i) { assert(reel[i].who<crew && ++kinds[int(reel[i].kind)]<=(reel[i].kind==EMoment::Susto ? std::max(2,crew) : Recap::PerKind)); if (i) assert(reel[i].tick-reel[i-1].tick>=Recap::Apart); }
    FClip c[3]; const int n=r.Worst(c);
    for (int i=0;i<n;++i) { assert(c[i].kind==EMoment::Susto && c[i].from>=0 && c[i].to>c[i].from && c[i].who>=0 && c[i].who<4); assert(c[i].crowd>=1 && c[i].crowd<=4); if (i) assert(Recap::Rank(c[i])<=Recap::Rank(c[i-1])); }
  }
  std::puts("RecapHarness: awards one each, worst 3 frights 10 s apart, a shared scream ranks first");
}
