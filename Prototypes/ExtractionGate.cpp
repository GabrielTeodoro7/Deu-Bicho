// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Standalone C++17 prototype; Unreal integration pending.
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deu_bicho {
class ExtractionGate {
public:
 enum class State { Waiting, Counting, Complete };
 explicit ExtractionGate(std::uint32_t durationMs): duration(durationMs ? durationMs : 1) {}
 // Server supplies authoritative active and present crew masks (four slots).
 State tick(unsigned active, unsigned present, bool objectives, bool danger, std::uint32_t elapsed) {
  if(state == State::Complete) return state;
  if(!objectives || danger || !active || (active & ~15u) || (present & ~15u) || (present & active)!=active) {
   progress=0; crew=0; return state=State::Waiting;
  }
  if(crew!=active) { progress=0; crew=active; return state=State::Counting; }
  progress += elapsed >= duration-progress ? duration-progress : elapsed;
  return state=progress==duration ? State::Complete : State::Counting;
 }
 std::uint32_t elapsedMs() const { return progress; }
 void reset(){ progress=0; crew=0; state=State::Waiting; }
private:
 std::uint32_t duration, progress=0; unsigned crew=0; State state=State::Waiting;
};
}
#ifdef DEU_BICHO_TEST
int main(){
 using G=deu_bicho::ExtractionGate; using S=G::State; G g(1000);
 assert(g.tick(0,0,true,false,1000)==S::Waiting);
 assert(g.tick(3,1,true,false,1000)==S::Waiting);
 assert(g.tick(3,3,false,false,1000)==S::Waiting);
 assert(g.tick(3,3,true,false,1000)==S::Counting);
 assert(g.elapsedMs()==0);
 assert(g.tick(3,3,true,false,500)==S::Counting);
 assert(g.elapsedMs()==500);
 assert(g.tick(3,3,true,true,500)==S::Waiting);
 assert(g.elapsedMs()==0);
 assert(g.tick(3,3,true,false,0)==S::Counting);
 assert(g.tick(1,1,true,false,1000)==S::Counting);
 assert(g.elapsedMs()==0);
 assert(g.tick(1,1,true,false,UINT32_MAX)==S::Complete);
 assert(g.tick(0,0,false,true,0)==S::Complete);
 g.reset(); assert(g.elapsedMs()==0);
 assert(g.tick(16,16,true,false,1000)==S::Waiting);
 G h(0); assert(h.tick(1,1,true,false,0)==S::Counting);
 assert(h.tick(1,1,true,false,1)==S::Complete);
 std::cout << "18 assertions passed\n";
}
#endif
