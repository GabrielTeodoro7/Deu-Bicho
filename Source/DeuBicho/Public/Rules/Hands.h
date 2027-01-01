#pragma once

// De mãos dadas (idea, 30/12): two raccoons can hold hands. Together their fear comes down twice as fast and only one
// torch is needed, but both walk at 80%, nobody can sprint, and if the Fiscal grabs one he drags the other too: the
// friend has 1 s to let go or both are caught.
namespace deubicho {
struct Hands {
  static constexpr double Walk=.8,Calm=2; static constexpr int LetGo=20;
  int a=-1,b=-1,grabbed=-1,since=0;
  bool Take(int x,int y) { if (x<0 || y<0 || x==y || a>=0) return false; a=x; b=y; grabbed=-1; return true; }
  void Release() { a=b=grabbed=-1; }
  bool Holding(int who) const { return who>=0 && (who==a || who==b); }
  double Speed(int who) const { return Holding(who) ? Walk : 1; }
  // The Fiscal grabbed someone. Returns the other hand, now on a 1 s clock, or -1.
  int Grab(int who) { if (!Holding(who)) return -1; grabbed=who; since=0; return who==a ? b : a; }
  // Every tick after a grab: true when the friend held on too long and is caught too.
  bool Step(bool friendLetsGo) {
    if (grabbed<0) return false;
    if (friendLetsGo) { Release(); return false; }
    if (++since<LetGo) return false;
    Release(); return true;
  }
};
} // namespace deubicho
