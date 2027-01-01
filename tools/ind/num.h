// hybrid integer: int64 fast path, GMP when it overflows
#pragma once
#include <gmp.h>
#include <cstdint>
#include <cstdlib>
#include <cmath>
#include <string>
struct Num {
    long v = 0; __mpz_struct* z = nullptr;
    Num() {} Num(long x) : v(x) {}
    Num(const Num& o) : v(o.v) { if (o.z) { z = alloc(); mpz_init_set(z, o.z); } }
    Num(Num&& o) noexcept : v(o.v), z(o.z) { o.z = nullptr; }
    ~Num() { drop(); }
    static __mpz_struct* alloc() { return (__mpz_struct*)malloc(sizeof(__mpz_struct)); }
    void drop() { if (z) { mpz_clear(z); free(z); z = nullptr; } }
    Num& operator=(const Num& o) { if (this == &o) return *this; if (!o.z) { drop(); v = o.v; } else { if (!z) { z = alloc(); mpz_init(z); } mpz_set(z, o.z); } return *this; }
    Num& operator=(Num&& o) noexcept { if (this != &o) { drop(); v = o.v; z = o.z; o.z = nullptr; } return *this; }
    bool big() const { return z != nullptr; }
    void get(mpz_t r) const { if (z) mpz_set(r, z); else mpz_set_si(r, v); }
    static Num from(const mpz_t x) { Num n; if (mpz_fits_slong_p(x)) { long t = mpz_get_si(x); if (t > -(1L << 61) && t < (1L << 61)) { n.v = t; return n; } } n.z = alloc(); mpz_init_set(n.z, x); return n; }
    size_t bits() const { if (z) return mpz_sizeinbase(z, 2); return v ? 64 - __builtin_clzl((unsigned long)std::labs(v)) : 0; }
    int sign() const { return z ? mpz_sgn(z) : (v > 0) - (v < 0); }
    double log10v() const { if (z) { long e; double d = mpz_get_d_2exp(&e, z); return log10(std::fabs(d)) + e * 0.30102999566398; } return v ? log10((double)std::labs(v)) : 0; }
    std::string str() const { if (!z) return std::to_string(v); char* s = mpz_get_str(nullptr, 10, z); std::string r = s; free(s); return r; }
};
#define NUMBIN(name, fast, slow) \
static inline Num name(const Num& a, const Num& b) { \
    if (!a.z && !b.z) { long r; if (!fast(a.v, b.v, &r) && r > -(1L << 61) && r < (1L << 61)) return Num(r); } \
    mpz_t x, y; mpz_init(x); mpz_init(y); a.get(x); b.get(y); slow(x, x, y); Num r = Num::from(x); mpz_clear(x); mpz_clear(y); return r; }
NUMBIN(nadd, __builtin_saddl_overflow, mpz_add)
NUMBIN(nsub, __builtin_ssubl_overflow, mpz_sub)
NUMBIN(nmul, __builtin_smull_overflow, mpz_mul)
static inline int ncmp(const Num& a, const Num& b) {
    if (!a.z && !b.z) return (a.v > b.v) - (a.v < b.v);
    mpz_t x, y; mpz_init(x); mpz_init(y); a.get(x); b.get(y); int c = mpz_cmp(x, y); mpz_clear(x); mpz_clear(y); return (c > 0) - (c < 0); }
static inline Num nfdiv(const Num& a, long d) { // floor division, d>0
    if (!a.z) { long q = a.v / d; if (a.v % d < 0) q--; return Num(q); }
    mpz_t x; mpz_init(x); mpz_fdiv_q_ui(x, a.z, d); Num r = Num::from(x); mpz_clear(x); return r; }
static inline long nfmod(const Num& a, long d) {
    if (!a.z) { long r = a.v % d; return r < 0 ? r + d : r; }
    return mpz_fdiv_ui(a.z, d); }
