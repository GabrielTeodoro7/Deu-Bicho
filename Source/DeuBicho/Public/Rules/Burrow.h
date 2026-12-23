#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// What the crew steals tonight is what the family eats tomorrow. Leftovers are the only cushion.
namespace deubicho {
struct Burrow {
  static constexpr int Shelf=30; // the pantry is a hole in a wall
  int night=1, pantry=4, best=1;
  int Meal() const { return night<3 ? 2 : night<6 ? 3 : 4; }
  bool Settle(int delivered,int target,bool escaped) { // false: the family went hungry and the run is over
    const int home=escaped && delivered>0 ? delivered : 0;
    if (home<target) pantry-=Meal();
    else pantry=pantry+(home-target)>Shelf ? Shelf : pantry+(home-target);
    if (pantry<0) { const int record=best>night ? best : night; *this=Burrow{}; best=record; return false; }
    ++night;
    if (night>best) best=night;
    return true;
  }
};
}
