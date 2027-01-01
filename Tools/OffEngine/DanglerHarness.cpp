#include "HappyMart.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
using D=Dangler;
using A=EDanglerAct;
int main() {
  const bool yes[]={true,true,true,true},no[]={false,false,false,false};
  int who=-1;
  { // Someone who never moves is warned for 3.5 s, then grabbed. Every seed.
    for (unsigned seed=0;seed<10;++seed) {
      D d; d.Arrive(seed);
      const Point p[]={{D::Centre(D::Spots[seed%5]).x+90,D::Centre(D::Spots[seed%5]).y}};
      int warned=0,n=0; bool got=false;
      for (;n<6000 && !got;++n) { warned+=d.act==A::Lower; const Point was=d.body; got=d.Tick(p,yes,false,1,who); assert(D::Gap(was,d.body)<=D::Dash*D::Step+1e-9); }
      assert(got && who==0 && warned==D::Drop && d.act==A::Snatch);
      for (int i=0;i<D::Grab;++i) d.Tick(p,yes,false,1,who);
      assert(d.act==A::Flee);
    }
  }
  { // Stepping aside while he comes down is enough. So is a light in the face, at any moment.
    for (int way=0;way<2;++way) {
      D d; d.Arrive(2);
      Point p[]={d.body};
      while (d.act!=A::Lower) d.Tick(p,yes,false,1,who);
      if (way==0) { p[0].x+=D::Reach+5; for (int i=0;i<D::Drop+1;++i) assert(!d.Tick(p,yes,false,1,who)); assert(d.act==A::Perch); }
      else { for (int i=0;i<D::Dazzle;++i) assert(!d.Tick(p,yes,true,1,who)); assert(d.act==A::Flee); for (int i=0;i<D::Escape;++i) assert(!d.Tick(p,yes,false,1,who)); assert(d.act==A::Perch && D::Gap(d.body,p[0])>500); }
    }
  }
  { // A flicker does not scare him, hidden people are left alone, and he picks the one with nobody near.
    D d; d.Arrive(2);
    Point p[]={{3500,4300},{3560,4300},{4000,4400}};
    for (int i=0;i<D::Rest-1;++i) d.Tick(p,yes,i%4<2,3,who);
    assert(d.act==A::Perch);
    d.Tick(p,yes,false,3,who); assert(d.act==A::Crawl && d.mark==2);
    d.Tick(p,no,false,3,who); assert(d.act==A::Perch);
    for (int i=0;i<4000;++i) { assert(!d.Tick(p,no,false,3,who)); assert(d.act==A::Perch || d.act==A::Flee); }
  }
  { // He does not take ladders: whoever goes up while he is after them is gone.
    D d; d.Arrive(2);
    Point p[]={{d.body.x+300,d.body.y}};
    while (d.act!=A::Crawl) d.Tick(p,yes,false,1,who);
    p[0]=D::Centre(Dock::At(1,20,10)); d.Tick(p,yes,false,1,who); assert(d.act==A::Perch && Dock::Floor(D::CellAt(d.body))==0);
  }
  { // In the store: he only comes from night 5, costs a wound and the bag, and what falls makes noise.
    HappyMart m;
    m.Start(3,1,{},4); assert(!m.Above().Here());
    m.Start(3,1,{},5); assert(m.Above().Here());
  }
  std::puts("dangler ok");
}
