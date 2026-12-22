// Minimal stand-in for Unreal types so Source/DeuBicho/Private/HeistRules.cpp compiles WITHOUT the engine.
// Only what HeistRules uses. Not a substitute for a real UE compile.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
using int32 = int32_t;
using uint8 = uint8_t;
using int64 = int64_t;
using uint32 = uint32_t;
#define UE_SMALL_NUMBER (1.e-8f)
#define DEUBICHO_API
#define UPROPERTY(...)
#define UFUNCTION(...)
#define USTRUCT(...)
#define UCLASS(...)
#define GENERATED_BODY()
namespace FMath {
template <class T> T Clamp(T X, T Lo, T Hi) { return X < Lo ? Lo : (X < Hi ? X : Hi); }
inline int32 FloorToInt(float F) { return (int32)std::floor(F); }
inline int32 RoundToInt(float F) { return FloorToInt(F + 0.5f); } // same as UE
inline bool IsNearlyEqual(float A, float B, float Tol = UE_SMALL_NUMBER) { return std::fabs(A - B) <= Tol; }
}
