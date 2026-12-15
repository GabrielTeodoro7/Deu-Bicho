#include "ExtractionHold.hpp"
#include <cassert>
#include <limits>
int main(){
 deubicho::ExtractionHold h(3);
 assert(!h.update(1,true,true,false));
 assert(!h.update(1,true,true,true)); assert(h.progress()==0);
 assert(!h.update(2,true,true,false));
 assert(!h.update(-1,true,true,false));
 assert(!h.update(std::numeric_limits<double>::infinity(),true,true,false));
 assert(h.update(1,true,true,false)); assert(h.progress()==1);
 assert(!h.update(1,false,true,false));
 assert(!h.update(5,true,false,false));
 assert(h.update(5,true,true,false)); h.reset(); assert(h.progress()==0);
}
