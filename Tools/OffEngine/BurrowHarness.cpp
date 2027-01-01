#include "Rules/Burrow.h"
#include <cassert>
#include <cstdio>
using deubicho::Burrow;
int main() {
  Burrow b;
  assert(b.Settle(7,7,true) && b.night==2 && b.pantry==4);   // just enough: nobody hungry, nothing saved
  assert(b.Settle(12,9,true) && b.pantry==7);                // greed pays
  assert(b.Settle(20,9,false) && b.pantry==4 && b.night==4); // caught with the food: it never got home
  assert(b.Settle(3,9,true) && b.pantry==1);                 // ran early
  assert(!b.Settle(0,9,false) && b.night==1 && b.pantry==4 && b.best==5); // the end, the record stays
  for (int i=0;i<99;++i) assert(b.Settle(1<<20,1,true) && b.pantry<=Burrow::Shelf);
  std::puts("burrow ok");
}
