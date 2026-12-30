#pragma once

// Passos atrasados (idea, 30/12): walking alone, a raccoon hears steps that keep exact time with his own. They are the
// Fiscal's, from somewhere he cannot see. Stop, and one more step falls after yours. It tells you he is close, but
// every time you stop to listen he gains on you: he keeps walking for that step.
namespace deubicho {
struct Echo {
  static constexpr double Near=15;  // metres
  static constexpr int Late=6;      // ticks: the extra step 0.3 s after you stop
  bool on=false; int stopped=-1;
  // Every tick. Returns 1 to play his step now, 0 nothing. gained: metres he closed this tick while you stood listening.
  int Step(int tick,bool stepped,bool walking,bool alone,bool seen,double fiscal,double& gained) {
    gained=0;
    const bool fits=alone && !seen && fiscal<Near;
    if (walking && fits) { on=true; stopped=-1; return stepped ? 1 : 0; }
    if (on && !walking && fits) {
      if (stopped<0) stopped=tick;
      if (tick-stopped==Late) { gained=.6; return 1; }   // the step that should not be there; he closed one stride
      return 0;
    }
    on=false; stopped=-1; return 0;
  }
};
} // namespace deubicho
