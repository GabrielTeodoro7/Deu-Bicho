#pragma once
#include <algorithm>

// Medo acumulado (idea, 30/12): every fright, every near miss and every second in the dark alone fills a raccoon's
// fear. Fear is not a bar on screen; it is in his hands. Afraid, his torch shakes, his steps get clumsy and loud,
// and the small frights come sooner. Only a friend close by brings it down; hiding alone does not.
namespace deubicho {
struct Fear {
  static constexpr int Max=1000,Shaky=400,Clumsy=700;
  int fear=0;
  void Fright(int score) { fear=std::min(Max,fear+std::clamp(score,0,100)*3); }  // a 100 fright is 30% of the way
  // Every tick: alone in the dark it creeps up; next to a friend it comes down; anywhere else it holds.
  void Step(bool dark,bool friendNear) { if (friendNear) fear=std::max(0,fear-2); else if (dark) fear=std::min(Max,fear+1); }
  double TorchShake() const { return fear<Shaky ? 0 : double(fear-Shaky)/(Max-Shaky); }          // 0..1 for the engine
  double StepNoise() const { return fear<Clumsy ? 1 : 1+.6*(fear-Clumsy)/(Max-Clumsy); }         // up to 60% louder steps
  double ScareWait() const { return 1-.35*fear/Max; }                                            // multiplies FScares::wait
};
} // namespace deubicho
