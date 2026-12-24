#include <cassert>
#include <cstdio>
#include <cstring>
#include <iterator>
#include "MartFace.h"
#include "Rules/Prova.h"
#include "Rules/Voices.h"
using namespace deubicho;
int main() {
  // Blinks: 2 to 6 s apart, sometimes double, never missed at 20 fps, and each raccoon in his own time.
  int doubles=0,total=0; float first[4]={};
  for (unsigned who=0;who<4;++who) {
    FDice d{(who+1)*2654435761u|1}; FBlink b; float last=-9; bool shut=false;
    for (float t=0;t<600;t+=.05f) {
      const float k=b.Step(.05f,d); assert(k>=0 && k<=1);
      if (k>.95f && !shut) { ++total; const float gap=t-last; if (last>0) { assert(gap<6.6f && (gap>2 || gap<.5f)); doubles+=gap<.5f; if (!first[who]) first[who]=gap; } last=t; }
      shut=k>.95f;
    }
  }
  assert(total>400 && total<900 && doubles>total/20 && doubles<total/3);
  assert(first[0]!=first[1] && first[1]!=first[2] && first[2]!=first[3]);

  // Eyes before head, and together they arrive.
  FDice d{77}; FSight s;
  for (int i=0;i<6;++i) s.Step(40,10,true,true,1.f/60,d);
  assert(s.eyeX>s.headX && s.eyeX>18);
  for (int i=0;i<240;++i) { s.Step(40,10,true,true,1.f/60,d); assert(std::abs(s.eyeX)<=FSight::Wide && std::abs(s.eyeY)<=FSight::Tall); }
  assert(std::abs(s.headX-28)<1 && std::abs(s.headX+s.eyeX-40)<4 && std::abs(s.headY+s.eyeY-10)<4);
  FSight blind; for (int i=0;i<240;++i) blind.Step(40,10,true,false,1.f/60,d);
  assert(std::abs(blind.headX-40)<1 && blind.eyeX==0); // a monster still turns all the way

  // The tail swings against the turn, the tip last, and it comes to rest at any frame rate.
  for (float dt:{1.f/144,1.f/60,1.f/20,.5f}) {
    FTail t; for (float a=0;a<1;a+=dt) t.Step(400,dt);
    for (float x:t.at) assert(x<-5 && x>=-24);
    for (float a=0;a<8;a+=std::min(dt,.1f)) t.Step(0,dt);
    for (float x:t.at) assert(std::abs(x)<.1f);
  }
  FTail lag; for (int i=0;i<4;++i) lag.Step(400,1.f/60);
  assert(lag.at[0]<lag.at[3]);

  assert(Jaw(0)==0 && Jaw(.58f)<.54f && Jaw(1)>.98f && Jaw(1)<=1.001f);
  for (float v=0;v<1;v+=.01f) assert(Jaw(v+.01f)>Jaw(v));

  FCues c; assert(Choose(c).face==EFace::Neutro);
  c.hauling=true; assert(Choose(c).face==EFace::Feliz);
  c.relieved=true; assert(Choose(c).face==EFace::Alivio);
  c.dread=.4f; assert(Choose(c).face==EFace::Medo);
  c.dread=.9f; assert(Choose(c).face==EFace::Panico);
  c.dragged=c.won=true; assert(Choose(c).face==EFace::Panico);
  assert(FaceOf(2).face==EFace::Raiva && FaceOf(-1).face==EFace::Neutro && FaceOf(99).face==EFace::Neutro);
  FMask m; for (int i=0;i<300;++i) m.Toward(Masks[int(EFace::Panico)],.5f,Ease(8,1.f/60));
  assert(std::abs(m.ear[0]-21)<.1f && std::abs(m.ear[1]-19)<.1f);
  const auto& sly=Masks[int(EFace::Desconfiada)]; assert(sly.brow[0]>0 && sly.brow[1]<0 && sly.lid[1]>sly.lid[0]);
  assert(Lips(0xF3).pucker>.5f && Lips(0xD3).pucker>.5f && Lips(0x55).pucker>.9f && Lips(0x69).wide>.9f && Lips(0x6D).open<.1f && Lips(0x20).pucker==0);
  for (float t=0;t<60;t+=.02f) { const auto q=Drift(t); assert(std::abs(q.x)<.3f && std::abs(q.y)<.3f); }
  FBlink wink; wink.age=.01f; assert(wink.Other()==0 && FBlink::Shut(.01f)>0); wink.age=.08f; assert(wink.Other()>.9f);

  // The four scenes: no column leaves its range or jumps, except eyes, lids, mouth and ears, and it reads the same past either end.
  { using namespace Prova; const char* who[]={"Bandit","Chonky","Sneaky","Sparky"}; assert(std::size(Scenes)==4);
  for (int h=0;h<4;++h) {
    const auto& act=Scenes[h]; const float end=float(Frames)/Fps; assert(!std::strcmp(act.who,who[h]));
    for (int k=0;k<Columns;++k) assert(act.At(-1,k)==act.table[0][k] && act.At(99,k)==act.table[Frames-1][k]);
    for (int i=0;i<Frames;++i) {
      const auto& r=act.table[i];
      assert(std::abs(r[olhos_giro])<=FSight::Wide+1 && std::abs(r[olhos_sobe])<=FSight::Tall && r[boca]>=0 && r[boca]<=.3f && r[bico]>=0 && r[bico]<=1);
      for (int e:{palpE,palpD}) assert(r[e]>=-.35f && r[e]<=1);
      if (r[boca]>.2f) assert(r[cantoE_cm]<.45f && r[cantoD_cm]<.45f); // a wide smile with the mouth open is all teeth
      if (i) assert(std::abs(r[cabeca_giro]-act.table[i-1][cabeca_giro])<13 && std::abs(r[peito_giro]-act.table[i-1][peito_giro])<6);
    }
    assert(std::abs(act.At(1.5f/Fps,cabeca_giro)-(act.table[1][cabeca_giro]+act.table[2][cabeca_giro])/2)<.001f);
    float cut=0; for (const auto& take:act.shots) { assert(std::abs(take.at-cut)<.001f && take.until>take.at && take.still<take.until); cut=take.until; } assert(cut==end); // no hole between two shots
    float last=-1; for (const auto& g:act.gestures) { assert(g.at>last && g.at<end && g.blend>0); last=g.at; } assert(act.gestures.first->at==0);
    // He says his own line, with his own recording, to its end; the mouth moves with it and rests after it.
    int spoken=0; for (const auto& q:act.sounds) for (const auto& t:Takes) if (!std::strcmp(q.name,t.sound)) { ++spoken; assert(t.who==h && !std::strcmp(t.text,act.line) && q.at+t.seconds<end); float most=0; for (float u=0;u<t.seconds;u+=.02f) most=std::max(most,act.At(q.at+u,boca)); assert(most>.12f && act.At(q.at+t.seconds,boca)<.05f); }
    assert(spoken==1);
  }
  assert(Scenes[2].At(4.68f,bico)>.4f && Scenes[2].At(9.5f,bico)==0); } // "prO"

  // The title: nothing jumps, not even between laps, the pea lands, and everything is home at the end.
  float high=0,wide=0;
  for (int lap=0;lap<12;++lap) for (float t=0;t<Title::Loop;t+=.01f) {
    const auto a=Title::Pea(t,lap),b=Title::Pea(t-.01f,lap);
    assert(a.z>=0 && std::abs(a.x-b.x)<1.2f && std::abs(a.z-b.z)<2.4f && std::abs(Title::Can(t)-Title::Can(t-.01f))<.4f);
    high=std::max(high,a.z); wide=std::max(wide,std::abs(a.x));
    assert(Title::Follow(t)>=0 && Title::Follow(t)<=1);
  }
  assert(high>18 && high<27 && wide<9 && Title::Can(16.8f)>21);
  for (float t:{0.f,4.9f,6.5f,7.8f,12.f,19.99f}) assert(Title::Pea(t,3).z==0);
  assert(Title::Pea(19.99f,3).x==0 && Title::Can(19.99f)==0 && Title::Follow(19.99f)==0 && Title::Act(0)==Title::Act(19.99f));
  float relax[4];
  for (int w=0;w<4;++w) {
    for (int i=1;i<Title::Most;++i) assert(Title::Beats[w][i].at>=Title::Beats[w][i-1].at);
    const auto& z=Title::Beat(w,19.99f); const auto& a=Title::Beat(w,0);
    assert(z.face==a.face && z.power==a.power && z.look==a.look);
    for (float t=5.4f;t<9;t+=.1f) assert(Title::Beat(w,t).look==Title::ELook::Pea); // everybody watches it jump
    relax[w]=0; for (const auto& b:Title::Beats[w]) if (b.at<Title::Loop && b.face==EFace::Alivio) relax[w]=b.at;
  }
  assert(relax[2]>relax[0] && relax[2]>relax[1] && relax[2]>relax[3]); // Sneaky is the last to believe it
  for (size_t i=1;i<std::size(Title::Cues);++i) assert(Title::Cues[i].at>Title::Cues[i-1].at);
  std::printf("%d blinks in 40 min, %d double; the pea jumps %.0f cm\nface ok\n",total,doubles,high);
}
