#include "CompanionBot.h"
#include <cstdio>
static int Fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++Fails; } } while (0)
using A = EBotAction; using S = EFiscalState;
int main() {
  using namespace CompanionBot;
  FBotContext C;
  CHECK(Decide(C) == A::Follow);
  C.bLootNearby = true; CHECK(Decide(C) == A::CollectLoot);
  C.bCarryingLoot = true; CHECK(Decide(C) == A::Follow);                    // carregando: não coleta mais
  C.bAtDeliveryZone = true; CHECK(Decide(C) == A::Deliver);
  C = FBotContext{}; C.bExitOpen = true; CHECK(Decide(C) == A::GoToExit);
  C.bCarryingLoot = true; CHECK(Decide(C) == A::Follow);                    // carregado e sem zona: segue
  C = FBotContext{}; C.Fiscal = S::Chase; CHECK(Decide(C) == A::Freeze);
  C.bHideSpotNearby = true; CHECK(Decide(C) == A::Hide);
  for (S F : {S::Investigate, S::Search}) { FBotContext X; X.Fiscal = F; X.bLootNearby = X.bExitOpen = X.bAtDeliveryZone = X.bCarryingLoot = true; CHECK(Decide(X) == A::Freeze); } // alerta vence tudo
  FBotContext Y; Y.Fiscal = S::Chase; Y.bAtDeliveryZone = Y.bCarryingLoot = true; CHECK(Decide(Y) == A::Freeze);  // perseguido não entrega
  CHECK(Move(S::Patrol) == EStealthMove::Walk);
  for (S F : {S::Investigate, S::Chase, S::Search}) CHECK(Move(F) == EStealthMove::Crouch);
  // nunca corre: o ruído do bot é sempre menor que correr
  CHECK(StealthNoise::Loudness(Move(S::Patrol), false) < StealthNoise::Loudness(EStealthMove::Run, false));
  std::printf("%s (%d falhas)\n", Fails ? "FAIL" : "OK", Fails);
  return Fails != 0;
}
