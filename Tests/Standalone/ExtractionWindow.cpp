// DEU BICHO! - Gabriel Teodoro & GATEON Games
// Standalone C++17 prototype. Server owns the clock and occupancy mask.
#include <cstdint>
#include <cassert>
namespace deubicho {
class ExtractionWindow {
    std::uint32_t required_, hold_, elapsed_ = 0;
    bool complete_ = false;
public:
    ExtractionWindow(std::uint32_t required, std::uint32_t hold) noexcept
        : required_(required), hold_(hold) {}
    bool tick(std::uint32_t present, bool objectiveReady, bool threatened,
              std::uint32_t delta) noexcept {
        if (complete_) return true;
        if (!required_ || !hold_ || !objectiveReady || threatened ||
            (present & required_) != required_) { elapsed_ = 0; return false; }
        const auto remaining = hold_ - elapsed_;
        elapsed_ += delta >= remaining ? remaining : delta;
        complete_ = elapsed_ == hold_;
        return complete_;
    }
    std::uint32_t progress() const noexcept { return elapsed_; }
};
}
#ifdef EXTRACTION_WINDOW_TEST
int main() {
    using deubicho::ExtractionWindow;
    ExtractionWindow w(3,100);
    assert(!w.tick(1,true,false,100));
    assert(!w.tick(3,false,false,100));
    assert(!w.tick(3,true,false,40));
    assert(w.progress()==40);
    assert(!w.tick(3,true,true,1));
    assert(w.progress()==0);
    assert(!w.tick(7,true,false,99));
    assert(!w.tick(7,true,false,0));
    assert(w.tick(3,true,false,UINT32_MAX));
    assert(w.progress()==100);
    assert(w.tick(0,false,true,0));
    ExtractionWindow invalid(0,100), zero(1,0);
    assert(!invalid.tick(0,true,false,100));
    assert(!zero.tick(1,true,false,100));
}
#endif
