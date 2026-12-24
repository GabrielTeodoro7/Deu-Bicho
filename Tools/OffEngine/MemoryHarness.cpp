#include <cassert>
#include <cstdio>
#include "CoreMinimal.h"
#include "HappyMart.h"
using namespace deubicho;
int main() {
  Memory m;
  assert(m.Add({1,int(EScar::Blood),10,2400,2200}) && m.scars.size()==1);
  assert(m.Add({3,int(EScar::Blood),2,2450,2220}) && m.scars.size()==1 && m.scars[0].night==3); // same spot
  assert(!m.Add({0,1,0,0,0}) && !m.Add({1,9,0,0,0}) && !m.Add({1,1,7,2400,2200}) && !m.Add({1,1,0,-9000,0}) && !m.Add({1,1,0,0,0}));
  int open=0;
  for (int c=1;c<Dock::Count;++c) if (Dock::FFloor{}.Open(c)) { const auto p=Walker::Centre(c); assert(m.Add({4,int(EScar::Fell),11,int(p.x),int(p.y)})); ++open; }
  assert(open>40 && int(m.scars.size())==Memory::Most);
  for (int i=0;i<9;++i) assert(m.Add({4,int(EScar::Cart),0,2400,2200}));
  assert(int(m.scars.size())==Memory::Most+Memory::Carts);
  const auto disk=m.Write();
  assert(Memory::Read(disk.data(),int(disk.size())).Write()==disk);
  assert(Memory::Read(disk.data(),int(disk.size())-3).scars.size()==m.scars.size()-1 && Memory::Read(nullptr,50).scars.empty());
  m.Forget(EScar::Cart);
  assert(int(m.scars.size())==Memory::Most);
  { // a hiding place he found out about last night wears out one visit sooner
    HappyMart a;
    a.Start(5,2);
    const int c=Dock::At(0,50,3);
    assert(a.Habit(c)==0); a.Learn(c); assert(a.Habit(c)==1); a.Learn(c); assert(a.Habit(c)==1); a.Learn(-1);
  }
  std::printf("memory ok\n");
}
