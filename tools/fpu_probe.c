// Float code for JieLi clang, from which pi32v2_ins_float.sinc was worked out (see tools/README.md).
// Each function isolates one operation; values sit in different registers where it matters.
typedef int s32;
typedef unsigned int u32;

// binary operations: dest = src1 op src2
float f_add(float a, float b) { return a + b; }
float f_sub(float a, float b, float c) { return c - b; }
float f_mul(float a, float b) { return a * b; }
float f_div(float a, float b) { return a / b; }
float f_min(float a, float b) { return __builtin_fminf(a, b); }
float f_max(float a, float b) { return __builtin_fmaxf(a, b); }
double d_add(double a, double b) { return a + b; }
double d_sub(double a, double b) { return a - b; }
double d_mul(double a, double b) { return a * b; }
double d_div(double a, double b) { return a / b; }
double d_min(double a, double b) { return __builtin_fmin(a, b); }
double d_max(double a, double b) { return __builtin_fmax(a, b); }

// conversions: the source is src2, the kind is in the src1 field
float c_ftoi(float a, float b, s32 *o) { *o = (s32)b; return a; }
float c_ftou(float a, float b, u32 *o) { *o = (u32)b; return a; }
float c_itof(float a, s32 b) { return a + (float)b; }
float c_utof(float a, u32 b) { return a + (float)b; }
float c_trunc(float a, float b) { return a + __builtin_truncf(b); }
float c_ceil(float a, float b) { return a + __builtin_ceilf(b); }
float c_floor(float a, float b) { return a * __builtin_floorf(b); }
double c_ftod(double a, float b) { return a + b; }
float c_dtof(float a, double b) { return a + (float)b; }
s32 c_dtoi(s32 a, double b) { return a + (s32)b; }   // via a 64-bit result
double c_itod(double a, s32 b) { return a + b; }     // via a 64-bit source

// compares as values (register if-blocks); the if-block holds the negated condition
s32 v_olt(float a, float b) { return a < b; }
s32 v_ole(float a, float b) { return a <= b; }
s32 v_ogt(float a, float b) { return a > b; }
s32 v_oge(float a, float b) { return a >= b; }
s32 v_oeq(float a, float b) { return a == b; }
s32 v_une(float a, float b) { return a != b; }
s32 v_ult(float a, float b) { return !(a >= b); }
s32 v_ule(float a, float b) { return !(a > b); }
s32 v_ugt(float a, float b) { return !(a <= b); }
s32 v_uge(float a, float b) { return !(a < b); }
s32 v_dolt(double a, double b) { return a < b; }

// compares as branches (register compare-and-branch); the loop branches back while the condition holds
s32 b_olt(const float *v, float t) { s32 n = 0; while (v[n] < t) n++; return n; }
s32 b_ole(const float *v, float t) { s32 n = 0; while (v[n] <= t) n++; return n; }
s32 b_ogt(const float *v, float t) { s32 n = 0; while (v[n] > t) n++; return n; }
s32 b_oge(const float *v, float t) { s32 n = 0; while (v[n] >= t) n++; return n; }
s32 b_oeq(const float *v, float t) { s32 n = 0; while (v[n] == t) n++; return n; }
s32 b_une(const float *v, float t) { s32 n = 0; while (v[n] != t) n++; return n; }
s32 b_uge(const float *v, float t) { s32 n = 0; while (!(v[n] < t)) n++; return n; }
s32 b_ugt(const float *v, float t) { s32 n = 0; while (!(v[n] <= t)) n++; return n; }
s32 b_ule(const float *v, float t) { s32 n = 0; while (!(v[n] > t)) n++; return n; }
s32 b_ult(const float *v, float t) { s32 n = 0; while (!(v[n] >= t)) n++; return n; }
s32 b_dolt(const double *v, double t) { s32 n = 0; while (v[n] < t) n++; return n; }
