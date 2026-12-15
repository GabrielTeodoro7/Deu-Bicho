 # Extraction hold

Gabriel Teodoro / GATEON Games. Independent prototype; no changes to existing heist modules. Run `g++ -std=c++17 -Wall -Wextra -Werror -pedantic test.cpp -o extraction-test && ./extraction-test` from this directory. Local test passed on 2026-12-15. Default hold: 3 seconds; interruption resets progress. Unreal 5.5 integration, authoritative occupancy, replication, Blueprint adapter and round completion latch remain pending. Coordinate with existing round-state PR before integrating. No art assets included.
