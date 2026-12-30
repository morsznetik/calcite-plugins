#include <assert.h>
#include <stdint.h>
#include <stdio.h>

int32_t beta_begin(int64_t, int32_t, int32_t, int32_t);
int32_t beta_help_next(int32_t, int64_t, int32_t *);
int32_t beta_help_nether_next(int32_t, int64_t, int32_t *);
int32_t beta_flight_next(int32_t, int64_t, int32_t, int32_t, int32_t);
void beta_flight_pop(int32_t);
void beta_end(int32_t);
int32_t beta_cache(int64_t, int32_t, int32_t, uint8_t *, uint8_t *, int32_t);
int32_t beta_cache_has(int64_t, int32_t, int32_t);
int32_t beta_nether_cache(int64_t, int32_t, int32_t, uint8_t *, int64_t *, int32_t);

int main(void) {
    int32_t coords[2];
    int waiter = beta_begin(5, 0, 0, 8) - 1;
    int other = beta_begin(6, 0, 0, 8) - 1;
    assert(waiter >= 0 && other >= 0);
    beta_flight_pop(waiter);
    int nether = beta_begin(5, 4, 4, -6) - 1;
    assert(nether >= 0);
    assert(!beta_help_next(waiter, 5, coords));
    assert(beta_help_nether_next(waiter, 5, coords));
    assert(coords[0] == 3 && coords[1] == 3);
    assert(beta_flight_next(nether, 5, 4, 4, -6) == 1);
    beta_end(nether);

    // a shared slot must restore the surface draw position only for Nether reads
    uint8_t data[32768] = {87}, height = 80;
    int64_t state = 0xabcdef123456;
    beta_nether_cache(5, 4, 4, data, &state, 1);
    assert(!beta_cache_has(5, 4, 4));
    assert(!beta_cache(5, 4, 4, data, &height, 0));
    state = 0;
    data[0] = 0;
    assert(beta_nether_cache(5, 4, 4, data, &state, 0));
    assert(state == 0xabcdef123456 && data[0] == 87);
    beta_cache(5, 4, 4, data, &height, 1);
    assert(!beta_nether_cache(5, 4, 4, data, &state, 0));
    assert(beta_flight_next(other, 6, 0, 0, 8) == 0);

    int tile = beta_begin(5, -12, 6, 8) - 1;
    assert(tile >= 0);
    assert(!beta_help_nether_next(waiter, 5, coords));
    for (int i = 0; i < 64; ++i) {
        if (i % 2 == 0) {
            assert(beta_flight_next(tile, 5, -12, 6, 8) == i);
        } else {
            assert(beta_help_next(waiter, 5, coords));
            assert(coords[0] == -13 + i / 8 && coords[1] == 5 + i % 8);
        }
    }
    assert(!beta_help_next(waiter, 5, coords));
    beta_end(tile);
    tile = beta_begin(5, -12, 6, 8) - 1;
    assert(tile >= 0);
    beta_end(waiter);
    assert(!beta_help_next(waiter, 5, coords));
    assert(beta_flight_next(tile, 5, -12, 6, 8) == 0);
    beta_end(tile);
    beta_end(other);
    puts("Cross-tile work sharing, seed isolation and slot reuse passed");
}
