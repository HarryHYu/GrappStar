#pragma once
#define NAN __builtin_nanf("")
extern "C" { float acosf(float); float asinf(float); float atan2f(float, float); float roundf(float); float powf(float, float); float expf(float); }
static inline float sqrtf(float x) { return __builtin_sqrtf(x); }
static inline float fabsf(float x) { return __builtin_fabsf(x); }
static inline double fabs(double x) { return __builtin_fabs(x); }
static inline long lrintf(float x) { return (long)__builtin_rintf(x); }
static inline float fminf(float a, float b) { return a < b ? a : b; }
static inline float fmaxf(float a, float b) { return a > b ? a : b; }
