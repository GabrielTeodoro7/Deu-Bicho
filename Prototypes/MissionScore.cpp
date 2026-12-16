// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Engine-independent mission debrief; server must supply authoritative counters.
#include <cstdint>
#include <algorithm>
#include <cassert>
namespace deu_bicho {
struct Debrief { bool escaped; std::uint32_t optionalObjectives, rescues, alarms; };
struct Score { unsigned points; char rank; };
constexpr Score evaluate(Debrief d) noexcept {
 if (!d.escaped) return {0,'F'};
 const unsigned bonus = 100u * std::min(d.optionalObjectives, 5u) + 50u * std::min(d.rescues, 4u);
 const unsigned penalty = 100u * std::min(d.alarms, 7u);
 const unsigned points = 300u + bonus > penalty ? 300u + bonus - penalty : 0u;
 return {points, points >= 900 ? 'S' : points >= 700 ? 'A' : points >= 500 ? 'B' : points >= 300 ? 'C' : 'D'};
}
}
#ifdef DEU_BICHO_TEST
int main() {
 using deu_bicho::evaluate;
 assert(evaluate({false,5,4,0}).rank=='F');
 assert(evaluate({true,0,0,0}).points==300);
 assert(evaluate({true,5,4,0}).points==1000);
 assert(evaluate({true,5,4,0}).rank=='S');
 assert(evaluate({true,4,0,0}).rank=='A');
 assert(evaluate({true,2,0,0}).rank=='B');
 assert(evaluate({true,0,0,0}).rank=='C');
 assert(evaluate({true,0,0,1}).rank=='D');
 assert(evaluate({true,0,0,7}).points==0);
 assert(evaluate({true,UINT32_MAX,UINT32_MAX,0}).points==1000);
 assert(evaluate({true,0,0,UINT32_MAX}).points==0);
 assert(evaluate({true,5,4,1}).points==900);
}
#endif
