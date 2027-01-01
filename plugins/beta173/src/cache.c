#define _GNU_SOURCE
// Calcite resets the Calx heap per invocation. Keep only fixed-size copies,
// never pointers into that heap. Contention is a miss, no slot lock is held during generation.
#include <stdint.h>
#include <stdatomic.h>
#include <string.h>

enum {
    BYTES = 32768,
    TERRAIN_SIDE = 48,
    CLIMATE_SIDE = 48,
    FINISHED_SIDE = 48,
    FLIGHT_SLOTS = 256,
    SEED_SLOTS = 16,
    TERRAIN_XYZ = 82 * 3,
    TERRAIN_PERM = 82 * 256,
    CLIMATE_XY = 10 * 2,
    CLIMATE_PERM = 10 * 256,
};

typedef struct {
    _Alignas(64) _Atomic unsigned busy;
    unsigned valid;
    int64_t seed;
    int32_t x, z;
    union { uint8_t max_stone; int64_t surface_state; };
    _Alignas(64) uint8_t bytes[BYTES];
} Slot;
static Slot slots[TERRAIN_SIDE][TERRAIN_SIDE];

static inline unsigned mod_pos(int32_t v, int32_t m) {
    int32_t r = v % m;
    return (unsigned)(r < 0 ? r + m : r);
}

enum { OVERWORLD = 1, NETHER = 2 };

static int32_t terrain_cache(int64_t seed, int32_t x, int32_t z, uint8_t *data,
                             uint8_t *max_stone, int64_t *state, int32_t write) {
    Slot *s = &slots[mod_pos(x, TERRAIN_SIDE)][mod_pos(z, TERRAIN_SIDE)];
    if (atomic_exchange_explicit(&s->busy, 1, memory_order_acquire)) return 0;
    unsigned dimension = state ? NETHER : OVERWORLD;
    int hit = s->valid == dimension && s->seed == seed && s->x == x && s->z == z;
    if (write) {
        s->seed = seed;
        s->x = x;
        s->z = z;
        if (state) s->surface_state = *state;
        else s->max_stone = *max_stone;
        memcpy(s->bytes, data, BYTES);
        s->valid = dimension;
    } else if (hit) {
        if (state) *state = s->surface_state;
        else *max_stone = s->max_stone;
        memcpy(data, s->bytes, BYTES);
    }
    atomic_store_explicit(&s->busy, 0, memory_order_release);
    return hit;
}

int32_t beta_cache(int64_t seed, int32_t x, int32_t z, uint8_t *data, uint8_t *max_stone, int32_t write) {
    return terrain_cache(seed, x, z, data, max_stone, NULL, write);
}

int32_t beta_nether_cache(int64_t seed, int32_t x, int32_t z, uint8_t *data, int64_t *state, int32_t write) {
    return terrain_cache(seed, x, z, data, NULL, state, write);
}

int32_t beta_cache_has(int64_t seed, int32_t x, int32_t z) {
    Slot *s = &slots[mod_pos(x, TERRAIN_SIDE)][mod_pos(z, TERRAIN_SIDE)];
    if (atomic_exchange_explicit(&s->busy, 1, memory_order_acquire)) return 0;
    int hit = s->valid == OVERWORLD && s->seed == seed && s->x == x && s->z == z;
    atomic_store_explicit(&s->busy, 0, memory_order_release);
    return hit;
}

int32_t beta_nether_cache_has(int64_t seed, int32_t x, int32_t z) {
    Slot *s = &slots[mod_pos(x, TERRAIN_SIDE)][mod_pos(z, TERRAIN_SIDE)];
    if (atomic_exchange_explicit(&s->busy, 1, memory_order_acquire)) return 0;
    int hit = s->valid == NETHER && s->seed == seed && s->x == x && s->z == z;
    atomic_store_explicit(&s->busy, 0, memory_order_release);
    return hit;
}

// Single aligned bank: half-chunk population climate tiles assemble directly
// from the four adjacent aligned chunk tiles already cached by base terrain.
// Layout: values[0..256] = heat, values[256..512] = rain.
typedef struct {
    _Alignas(64) _Atomic unsigned busy;
    unsigned valid;
    int64_t seed;
    int32_t cx, cz;
    _Alignas(64) double values[512];
} ClimateSlot;
static ClimateSlot weather[CLIMATE_SIDE][CLIMATE_SIDE];

int32_t beta_weather(int64_t seed, int32_t cx, int32_t cz, double *data, int32_t write) {
    ClimateSlot *s = &weather[mod_pos(cx, CLIMATE_SIDE)][mod_pos(cz, CLIMATE_SIDE)];
    if (atomic_exchange_explicit(&s->busy, 1, memory_order_acquire)) return 0;
    int hit = s->valid && s->seed == seed && s->cx == cx && s->cz == cz;
    if (write) {
        s->seed = seed;
        s->cx = cx;
        s->cz = cz;
        memcpy(s->values, data, sizeof s->values);
        s->valid = 1;
    } else if (hit) {
        memcpy(data, s->values, sizeof s->values);
    }
    atomic_store_explicit(&s->busy, 0, memory_order_release);
    return hit;
}

// Seed permutation caches: multiple workers can read the same seed concurrently
// without contention; writers skip caching if any reader or writer is active.
static inline unsigned seed_slot(int64_t seed) {
    return (unsigned)(((uint64_t)seed * 0x9e3779b97f4a7c15ULL) >> 60);
}

typedef struct {
    _Alignas(64) _Atomic uint32_t lock;
    unsigned valid;
    int64_t seed;
    _Alignas(64) double xyz[TERRAIN_XYZ];
    _Alignas(64) uint8_t perm[TERRAIN_PERM];
} TerrainSeedSlot;
static TerrainSeedSlot terrain_seeds[SEED_SLOTS];

int32_t beta_terrain_seed(int64_t seed, double *xyz, uint8_t *perm, int32_t write) {
    TerrainSeedSlot *s = &terrain_seeds[seed_slot(seed)];
    if (write) {
        uint32_t expected = 0;
        if (!atomic_compare_exchange_strong_explicit(
                &s->lock, &expected, 0x80000000u, memory_order_acquire, memory_order_relaxed)) {
            return 0;
        }
        s->seed = seed;
        memcpy(s->xyz, xyz, sizeof s->xyz);
        memcpy(s->perm, perm, sizeof s->perm);
        s->valid = 1;
        atomic_store_explicit(&s->lock, 0, memory_order_release);
        return 1;
    }
    for (int tries = 0; tries < 4; tries++) {
        uint32_t v = atomic_load_explicit(&s->lock, memory_order_relaxed);
        if (v & 0x80000000u) return 0;
        if (atomic_compare_exchange_weak_explicit(
                &s->lock, &v, v + 1, memory_order_acquire, memory_order_relaxed)) {
            int hit = s->valid && s->seed == seed;
            if (hit) {
                memcpy(xyz, s->xyz, sizeof s->xyz);
                memcpy(perm, s->perm, sizeof s->perm);
            }
            atomic_fetch_sub_explicit(&s->lock, 1, memory_order_release);
            return hit;
        }
    }
    return 0;
}

typedef struct {
    _Alignas(64) _Atomic uint32_t lock;
    unsigned valid;
    int64_t seed;
    _Alignas(64) double xy[CLIMATE_XY];
    _Alignas(64) uint8_t perm[CLIMATE_PERM];
    _Alignas(64) uint8_t perm12[CLIMATE_PERM];
} ClimateSeedSlot;
static ClimateSeedSlot climate_seeds[SEED_SLOTS];

int32_t beta_climate_seed(int64_t seed, double *xy, uint8_t *perm, uint8_t *perm12, int32_t write) {
    ClimateSeedSlot *s = &climate_seeds[seed_slot(seed)];
    if (write) {
        uint32_t expected = 0;
        if (!atomic_compare_exchange_strong_explicit(
                &s->lock, &expected, 0x80000000u, memory_order_acquire, memory_order_relaxed)) {
            return 0;
        }
        s->seed = seed;
        memcpy(s->xy, xy, sizeof s->xy);
        memcpy(s->perm, perm, sizeof s->perm);
        memcpy(s->perm12, perm12, sizeof s->perm12);
        s->valid = 1;
        atomic_store_explicit(&s->lock, 0, memory_order_release);
        return 1;
    }
    for (int tries = 0; tries < 4; tries++) {
        uint32_t v = atomic_load_explicit(&s->lock, memory_order_relaxed);
        if (v & 0x80000000u) return 0;
        if (atomic_compare_exchange_weak_explicit(
                &s->lock, &v, v + 1, memory_order_acquire, memory_order_relaxed)) {
            int hit = s->valid && s->seed == seed;
            if (hit) {
                memcpy(xy, s->xy, sizeof s->xy);
                memcpy(perm, s->perm, sizeof s->perm);
                memcpy(perm12, s->perm12, sizeof s->perm12);
            }
            atomic_fetch_sub_explicit(&s->lock, 1, memory_order_release);
            return hit;
        }
    }
    return 0;
}

// Beta 1.7.3 65536-entry FDLIBM sine table, filled once from Calx.
static _Atomic unsigned sin_state;
static _Alignas(64) float sin_table[65536];

const float *beta_sin_ptr(void) {
    if (atomic_load_explicit(&sin_state, memory_order_acquire) == 2) {
        return sin_table;
    }
    return (const float *)0;
}

const float *beta_sin_fill(const float *qtr, float pi_val) {
    unsigned expected = 0;
    if (atomic_compare_exchange_strong_explicit(
            &sin_state, &expected, 1, memory_order_acquire, memory_order_relaxed)) {
        sin_table[0] = qtr[0];
        sin_table[16384] = qtr[16384];
        sin_table[32768] = pi_val;
        sin_table[49152] = -qtr[16384];
        for (int i = 1; i < 16384; i++) {
            float v = qtr[i];
            sin_table[i] = v;
            sin_table[32768 - i] = v;
            sin_table[32768 + i] = -v;
            sin_table[65536 - i] = -v;
        }
        atomic_store_explicit(&sin_state, 2, memory_order_release);
        return sin_table;
    }
    if (atomic_load_explicit(&sin_state, memory_order_acquire) == 2) {
        return sin_table;
    }
    return (const float *)0;
}

// Resolved Calcite palette & biome IDs (publish-once per loaded plugin).
static _Atomic unsigned palette_state;
static uint32_t cached_palette[256];
static uint32_t cached_biomes[10];

int32_t beta_palette_get(uint32_t *palette, uint32_t *biomes) {
    if (atomic_load_explicit(&palette_state, memory_order_acquire) != 2) return 0;
    memcpy(palette, cached_palette, sizeof cached_palette);
    memcpy(biomes, cached_biomes, sizeof cached_biomes);
    return 1;
}

void beta_palette_set(const uint32_t *palette, const uint32_t *biomes) {
    unsigned expected = 0;
    if (atomic_compare_exchange_strong_explicit(
            &palette_state, &expected, 1, memory_order_acquire, memory_order_relaxed)) {
        memcpy(cached_palette, palette, sizeof cached_palette);
        memcpy(cached_biomes, biomes, sizeof cached_biomes);
        atomic_store_explicit(&palette_state, 2, memory_order_release);
    }
}

static _Atomic unsigned nether_ids_state;
static uint64_t cached_nether_dim;
static uint32_t cached_wastes_biome;

int32_t beta_nether_ids_get(uint64_t *dim, uint32_t *wastes) {
    if (atomic_load_explicit(&nether_ids_state, memory_order_acquire) != 2) return 0;
    *dim = cached_nether_dim;
    *wastes = cached_wastes_biome;
    return 1;
}

void beta_nether_ids_set(uint64_t dim, uint32_t wastes) {
    unsigned expected = 0;
    if (atomic_compare_exchange_strong_explicit(
            &nether_ids_state, &expected, 1, memory_order_acquire, memory_order_relaxed)) {
        cached_nether_dim = dim;
        cached_wastes_biome = wastes;
        atomic_store_explicit(&nether_ids_state, 2, memory_order_release);
    }
}

void beta_copy(uint8_t *dst, const uint8_t *src, size_t n) {
    memcpy(dst, src, n);
}

void beta_fill_section_tail(uint8_t *restrict dst, const uint32_t *biomes) {
    uint8_t *p = dst + 16384;
    for (unsigned q = 0; q < 4; ++q) {
        memcpy(p + q * 64, biomes, 64);
    }
    memset(dst + 16640, 0, 8);
}

// Transpose Beta XZY columns into the ABI's YZX order. The two supported
// Linux targets are little endian. memcpy permits unaligned section buffers.
void beta_pack_section(uint8_t *restrict dst, const uint8_t *blocks,
                       const uint32_t *palette) {
    for (unsigned z = 0; z < 16; ++z) {
        for (unsigned x = 0; x < 16; ++x) {
            const uint8_t *column = blocks + (16*x + z)*128;
            for (unsigned y = 0; y < 16; ++y) {
                uint32_t state = palette[column[y]];
                memcpy(dst + 4*(256*y + 16*z + x), &state, sizeof state);
            }
        }
    }
}

// Returns 0 if every block in the 16-block slice is air (0), skipping transpose.
int32_t beta_pack_section_nonair(uint8_t *restrict dst, const uint8_t *blocks,
                                 const uint32_t *palette) {
    uint64_t any = 0;
    for (unsigned xz = 0; xz < 256; ++xz) {
        uint64_t lo, hi;
        memcpy(&lo, blocks + xz * 128, 8);
        memcpy(&hi, blocks + xz * 128 + 8, 8);
        any |= lo | hi;
    }
    if (any == 0) return 0;
    beta_pack_section(dst, blocks, palette);
    return 1;
}

// A finished chunk and its dungeon records are published together.
// count < 0 reads a slot. Return -1 on miss or contention.
typedef struct {
    Slot slot;
    int32_t records[4 * 58];
    int32_t count;
    // SDK header and at most 13 x 13 ordered origin pairs.
    uint8_t plan[11 + 2 * 13 * 13];
    size_t plan_len;
} Finished;
static Finished finished[FINISHED_SIDE][FINISHED_SIDE];

int32_t beta_finished(int64_t seed, int32_t x, int32_t z, uint8_t *data,
                      int32_t *records, int32_t count, const uint8_t *plan, size_t len) {
    Finished *f = &finished[mod_pos(x, FINISHED_SIDE)][mod_pos(z, FINISHED_SIDE)];
    Slot *s = &f->slot;
    if (len > sizeof f->plan || count > 4 || atomic_exchange_explicit(&s->busy, 1, memory_order_acquire)) return -1;
    if (count >= 0) {
        s->seed = seed;
        s->x = x;
        s->z = z;
        memcpy(s->bytes, data, BYTES);
        f->count = count;
        f->plan_len = len;
        memcpy(f->plan, plan, len);
        memcpy(f->records, records, count * 58 * sizeof(int32_t));
        s->valid = 1;
    } else if (s->valid && s->seed == seed && s->x == x && s->z == z &&
               f->plan_len == len && !memcmp(f->plan, plan, len)) {
        memcpy(data, s->bytes, BYTES);
        count = f->count;
        memcpy(records, f->records, count * 58 * sizeof(int32_t));
    }
    atomic_store_explicit(&s->busy, 0, memory_order_release);
    return count;
}

// Concurrent Calcite workers often request the same 6x6 tile simultaneously.
// The first worker claims the tile as owner; arriving waiters cooperatively
// help generate the tile's independent base chunks in parallel into beta_cache
// before waiting on the futex for population/publication to finish.
typedef struct {
    _Alignas(64) _Atomic uint32_t state; // 0=free, 1=init, 2=base_gen, 3=populating
    _Atomic int64_t seed;
    _Atomic int32_t x;
    _Atomic int32_t z;
    _Atomic int32_t side;
    _Atomic uint32_t next_base;
} Flight;
static Flight flights[FLIGHT_SLOTS];

static uint32_t flight_slot_index(int64_t seed, int32_t x, int32_t z) {
    uint32_t h = (uint32_t)seed ^ (uint32_t)((uint64_t)seed >> 32);
    h ^= (uint32_t)x * 0x9e3779b9u;
    h ^= (uint32_t)z * 0x85ebca6bu;
    h ^= h >> 16;
    return h & (FLIGHT_SLOTS - 1);
}

#ifdef __linux__
#include <linux/futex.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <time.h>
#include <limits.h>
#include <sched.h>
#endif

static inline int flight_matches(const Flight *f, int64_t seed, int32_t x, int32_t z, int32_t side) {
    return atomic_load_explicit(&f->seed, memory_order_relaxed) == seed &&
           atomic_load_explicit(&f->x, memory_order_relaxed) == x &&
           atomic_load_explicit(&f->z, memory_order_relaxed) == z &&
           atomic_load_explicit(&f->side, memory_order_relaxed) == side;
}

// Returns +(slot+1) if caller became owner, -(slot+1) if caller joined an
// active matching flight as helper/waiter, or 0 on hash collision / fallback.
int32_t beta_begin(int64_t seed, int32_t x, int32_t z, int32_t side) {
    uint32_t idx = flight_slot_index(seed, x, z);
    Flight *f = &flights[idx];
    uint32_t expected = 0;
    if (atomic_compare_exchange_strong_explicit(
            &f->state, &expected, 1, memory_order_acquire, memory_order_relaxed)) {
        atomic_store_explicit(&f->seed, seed, memory_order_relaxed);
        atomic_store_explicit(&f->x, x, memory_order_relaxed);
        atomic_store_explicit(&f->z, z, memory_order_relaxed);
        atomic_store_explicit(&f->side, side, memory_order_relaxed);
        atomic_store_explicit(&f->next_base, 0, memory_order_relaxed);
        atomic_store_explicit(&f->state, 2, memory_order_release);
        return (int32_t)(idx + 1);
    }
    for (int spin = 0; spin < 64 && expected == 1; ++spin) {
        expected = atomic_load_explicit(&f->state, memory_order_acquire);
    }
    if ((expected == 2 || expected == 3) && flight_matches(f, seed, x, z, side)) {
        return -(int32_t)(idx + 1);
    }
    return 0;
}

int32_t beta_flight_next(int32_t slot, int64_t seed, int32_t x, int32_t z, int32_t side) {
    if (slot < 0 || slot >= FLIGHT_SLOTS) return -1;
    Flight *f = &flights[slot];
    if (atomic_load_explicit(&f->state, memory_order_acquire) != 2 || !flight_matches(f, seed, x, z, side)) {
        return -1;
    }
    uint32_t total = (uint32_t)(side * side);
    uint32_t k = atomic_fetch_add_explicit(&f->next_base, 1, memory_order_relaxed);
    return k < total ? (int32_t)k : -1;
}

// A waiter can still build immutable base terrain for another active
// tile. Never share populated blocks, per-pass RNG or invocation pointers.
int32_t beta_help_next(int32_t owner, int64_t seed, int32_t *coords) {
    if ((unsigned)owner >= FLIGHT_SLOTS ||
        atomic_load_explicit(&flights[owner].state, memory_order_acquire) < 2) return 0;
    for (unsigned i = 0; i < FLIGHT_SLOTS; ++i) {
        Flight *f = &flights[i];
        if (atomic_load_explicit(&f->state, memory_order_acquire) != 2 ||
            atomic_load_explicit(&f->seed, memory_order_relaxed) != seed) continue;
        int32_t x = atomic_load_explicit(&f->x, memory_order_relaxed);
        int32_t z = atomic_load_explicit(&f->z, memory_order_relaxed);
        int32_t side = atomic_load_explicit(&f->side, memory_order_relaxed);
        if (side < 3 || side > 14 || atomic_load(&f->next_base) >= (unsigned)(side*side)) continue;
        int32_t k = beta_flight_next(i, seed, x, z, side);
        if (k < 0) continue;
        coords[0] = x - 1 + k / side;
        coords[1] = z - 1 + k % side;
        return 1;
    }
    return 0;
}

int32_t beta_help_nether_next(int32_t owner, int64_t seed, int32_t *coords) {
    if ((unsigned)owner >= FLIGHT_SLOTS ||
        atomic_load_explicit(&flights[owner].state, memory_order_acquire) < 2) return 0;
    for (unsigned i = 0; i < FLIGHT_SLOTS; ++i) {
        Flight *f = &flights[i];
        if (atomic_load_explicit(&f->state, memory_order_acquire) != 2 ||
            atomic_load_explicit(&f->seed, memory_order_relaxed) != seed) continue;
        int32_t x = atomic_load_explicit(&f->x, memory_order_relaxed);
        int32_t z = atomic_load_explicit(&f->z, memory_order_relaxed);
        int32_t side = atomic_load_explicit(&f->side, memory_order_relaxed);
        if (side != -6 || atomic_load_explicit(&f->next_base, memory_order_relaxed) >= 36u) continue;
        int32_t k = beta_flight_next((int32_t)i, seed, x, z, -6);
        if (k < 0) continue;
        coords[0] = x - 1 + k / 6;
        coords[1] = z - 1 + k % 6;
        return 1;
    }
    return 0;
}

void beta_flight_pop(int32_t slot) {
    if (slot < 0 || slot >= FLIGHT_SLOTS) return;
    atomic_store_explicit(&flights[slot].state, 3, memory_order_release);
}

void beta_flight_wait(int32_t slot, int64_t seed, int32_t x, int32_t z, int32_t side) {
#ifdef __linux__
    if (slot < 0 || slot >= FLIGHT_SLOTS) return;
    Flight *f = &flights[slot];
    struct timespec now, deadline;
    clock_gettime(CLOCK_MONOTONIC, &now);
    deadline.tv_sec = now.tv_sec;
    deadline.tv_nsec = now.tv_nsec + 500000000L;
    if (deadline.tv_nsec >= 1000000000L) {
        deadline.tv_sec += 1;
        deadline.tv_nsec -= 1000000000L;
    }
    for (;;) {
        uint32_t st = atomic_load_explicit(&f->state, memory_order_acquire);
        if ((st != 2 && st != 3) || !flight_matches(f, seed, x, z, side)) return;
        clock_gettime(CLOCK_MONOTONIC, &now);
        long ds = deadline.tv_sec - now.tv_sec;
        long dn = deadline.tv_nsec - now.tv_nsec;
        if (dn < 0) { ds -= 1; dn += 1000000000L; }
        if (ds < 0 || (ds == 0 && dn <= 0)) return;
        struct timespec rem = {ds, dn};
        syscall(SYS_futex, &f->state, FUTEX_WAIT_PRIVATE, st, &rem, NULL, 0);
    }
#else
    (void)slot; (void)seed; (void)x; (void)z; (void)side;
#endif
}

void beta_yield(void) {
#ifdef __linux__
    sched_yield();
#endif
}

void beta_end(int32_t slot) {
    if (slot < 0 || slot >= FLIGHT_SLOTS) return;
    Flight *f = &flights[slot];
    atomic_store_explicit(&f->state, 0, memory_order_release);
#ifdef __linux__
    syscall(SYS_futex, &f->state, FUTEX_WAKE_PRIVATE, INT_MAX, NULL, NULL, 0);
#endif
}
