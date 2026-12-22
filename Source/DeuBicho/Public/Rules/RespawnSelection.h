#pragma once
// DEU BICHO! — Gabriel Teodoro & GATEON Games
#include <cstdint>
#include <optional>
#include <vector>
#include <algorithm>
namespace deubicho {
struct Spawn { std::uint32_t id; bool occupied, visible, reachable; };
// Caller supplies a server-generated random value; stable IDs make ordering irrelevant.
inline std::optional<std::uint32_t> SelectRespawn(const std::vector<Spawn>& points,
 std::uint32_t random, std::optional<std::uint32_t> previous = std::nullopt) {
 std::vector<std::uint32_t> eligible;
 for (const auto& p : points) {
  if (!p.id || p.occupied || p.visible || !p.reachable) continue;
  // Reject ambiguous duplicate IDs, even if only one record is safe.
  if (std::count_if(points.begin(), points.end(), [&](const Spawn& q){return q.id==p.id;}) != 1) continue;
  eligible.push_back(p.id);
 }
 if (eligible.empty()) return std::nullopt;
 std::sort(eligible.begin(), eligible.end());
 if (previous && eligible.size()>1) eligible.erase(std::remove(eligible.begin(),eligible.end(),*previous),eligible.end());
 return eligible[random % eligible.size()];
}
}
