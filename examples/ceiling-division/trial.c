#define EXPORT __declspec(dllexport)
typedef __UINT32_TYPE__ uint32_t;
typedef __UINT64_TYPE__ uint64_t;
EXPORT uint32_t original(uint32_t n, uint32_t d) { return (uint32_t)(((uint64_t)n + d - 1) / d); }
EXPORT uint32_t div_up(uint32_t n, uint32_t d) { return n / d + (n % d != 0); }
EXPORT uint32_t guarded(uint32_t n, uint32_t d) { return n ? (n - 1) / d + 1 : 0; }
EXPORT uint32_t broken(uint32_t n, uint32_t d) { return (n + d - 1) / d; }
#define BATCH(name,fn,denom) \
EXPORT uint64_t name(const uint32_t *n, const uint32_t *d, unsigned count, unsigned reps) { \
    uint64_t sum=0; \
    for(unsigned r=0;r<reps;++r){ \
        __asm__ volatile("" ::: "memory"); \
        for(unsigned i=0;i<count;++i) sum+=fn(n[i],denom); \
    } \
    return sum; \
}
BATCH(a,original,d[i])
BATCH(b,div_up,d[i])
BATCH(c,guarded,d[i])
BATCH(at,original,10)
BATCH(bt,div_up,10)
BATCH(ct,guarded,10)
