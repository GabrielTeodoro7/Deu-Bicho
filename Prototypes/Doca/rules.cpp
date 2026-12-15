// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Compile the finite part of the C++ simulation into tables for an offline browser.
// No copies of hand-tuned sight, hearing, crew or alert thresholds in the client.
#include "DockFloor.h"
#include "CompanionBot.h"
#include "HeistRules.h"
#include "HeistRound.h"
#include "LootInteraction.h"
#include "NoiseEvents.h"
#include "../ExtractionHold/ExtractionHold.hpp"
#include <cstdio>
#include <cstdlib>

namespace {
using namespace Dock;
constexpr int Hz = 20;
constexpr int Capacity = 6;
const FFloor Floor;
constexpr float Dt = 1.f / Hz;
float X(int p) { return (p % Width) * CellCm; }
float Y(int p) { return (p / Width) * CellCm; }

void WriteFloor() {
    std::printf("{\"width\":%d,\"rows\":[", Width);
    for (int y = 0; y < Height; ++y) std::printf("%s\"%s\"", y ? "," : "", Floor.Rows[y]);
    std::printf("],\"route\":\"");
    for (int goal = 0; goal < Count; ++goal) {
        const auto route = Floor.Route(goal);
        for (int p = 0; p < Count; ++p) {
            int d = 0;
            while (d < 4 && (!route.Valid(p) || Neighbor(p, d) != route.Step(p))) ++d;
            std::putchar('0' + d);
        }
    }
    std::printf("\",\"senses\":\"");
    for (int a = 0; a < Count; ++a) for (int b = 0; b < Count; ++b) {
        int mask = 0;
        for (int d = 0; d < 4; ++d)
            if (Floor.Sees(a, d, b, false)) mask |= 1 << d;
        if (Floor.Sees(a, Right, b, true)) mask |= 16;
        for (int i = 0; i < 6; ++i)
            if (Floor.Hears(a, b, EStealthMove(i % 3), i >= 3)) mask |= 32 << i;
        const FNoiseEvent can{X(b), Y(b), StealthNoise::ThrownObjectLoudness};
        if (Floor.Open(a) && Floor.Open(b) && PickLoudestAudible(&can, 1, X(a), Y(a)) == 0)
            mask |= 2048;
        std::printf("%03x", mask);
    }
    std::printf("\"");
}

void WriteActors() {
    std::printf(",\"hz\":%d,\"bot\":[", Hz);
    for (int i = 0; i < 128; ++i) {
        FBotContext c{EFiscalState(i & 3), bool(i & 4), bool(i & 8), bool(i & 16),
                      bool(i & 32), bool(i & 64)};
        std::printf("%s%d", i ? "," : "", int(CompanionBot::Decide(c)));
    }
    std::printf("],\"alert\":[");
    // One row per (state, remaining ticks, signal). Timers saturate at a
    // configured maximum, so no floating-point time accumulates in JS.
    const int limit = int(FFiscalAlert::SearchTime * Hz + 0.5f);
    for (int s = 0; s < 4; ++s) {
        std::printf("%s[", s ? "," : "");
        for (int t = 0; t <= limit; ++t) {
            std::printf("%s[", t ? "," : "");
            for (int signal = 0; signal < 3; ++signal) {
                FFiscalAlert alert{EFiscalState(s), t * Dt};
                alert.Tick(Dt, signal == 1, signal == 2);
                const int ticks = FMath::RoundToInt(alert.Timer * Hz);
                if (ticks > limit) std::abort();
                std::printf("%s[%d,%d]", signal ? "," : "", int(alert.State), ticks > 0 ? ticks : 0);
            }
            std::printf("]");
        }
        std::printf("]");
    }
    std::printf("]");
}

void WriteLoot() {
    const FHeistDifficulty rules = UHeistRules::ForCrew(1, 1);
    FHeistRound round;
    round.Start(rules.LootTarget, 1);
    int required = 0;
    while (!round.bExitOpen && required <= 100) round.OnLootDelivered(++required);
    if (!round.bExitOpen) std::abort();
    deubicho::ExtractionHold hold;
    int ticks = 1;
    while (!hold.update(1.0 / Hz, true, true, false)) ++ticks;
    std::printf(",\"target\":%d,\"threat\":%.4f,\"hold\":%d,\"capacity\":%d,\"pickup\":[",
                required, rules.ThreatMultiplier, ticks, Capacity);
    // Item index 0/1/2 = tin, snack pack, heavy crate. State 7 = full hands.
    for (int i = 0; i <= Capacity + 1; ++i) {
        std::printf("%s[", i ? "," : "");
        for (int item = 0; item < 3; ++item) {
            const int values[] = {2, 3, 5};
            FLootBag bag{i > Capacity ? values[2] : i, 0, i > Capacity};
            int result = -1;
            if (LootInteraction::TryPickUp(bag, 0, values[item], item == 2) && bag.Carried <= Capacity)
                result = bag.bCarryingHeavy ? Capacity + 1 : bag.Carried;
            std::printf("%s%d", item ? "," : "", result);
        }
        std::printf("]");
    }
    std::printf("],\"deliver\":[");
    for (int i = 0; i <= Capacity + 1; ++i) {
        FLootBag bag{i > Capacity ? 5 : i, 0, i > Capacity};
        std::printf("%s%d", i ? "," : "", LootInteraction::TryDeliver(bag, 0));
    }
    std::printf("]}\n");
}
}
int main() {
    WriteFloor();
    WriteActors();
    WriteLoot();
    return std::ferror(stdout) ? 1 : 0;
}
