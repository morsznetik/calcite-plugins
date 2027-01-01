#include <stdint.h>
#include <stdio.h>
#include <string.h>

int32_t beta_pack_section_nonair(uint8_t *, const uint8_t *, const uint32_t *);
void beta_fill_section_tail(uint8_t *, const uint32_t *);

int main(void) {
    uint8_t blocks[32768], buffer[1 + 16648];
    uint32_t palette[256];
    for (unsigned i = 0; i < 256; ++i) palette[i] = 0x10203040u + 0x01030507u * i;
    for (unsigned i = 0; i < sizeof blocks; ++i)
        blocks[i] = (uint8_t)(i * 13 + (i >> 7) * 31 + (i >> 11) * 17);
    for (unsigned sy = 0; sy < 8; ++sy) {
        memset(buffer, 0xa5, sizeof buffer);
        if (!beta_pack_section_nonair(buffer + 1, blocks + sy * 16, palette)) return 1;
        if (buffer[0] != 0xa5) return 1;
        for (unsigned i = 1 + 16384; i < sizeof buffer; ++i)
            if (buffer[i] != 0xa5) return 1;
        for (unsigned i = 0; i < 4096; ++i) {
            unsigned x = i & 15, z = (i >> 4) & 15, y = sy * 16 + (i >> 8);
            uint32_t state = palette[blocks[(x << 11) | (z << 7) | y]];
            for (unsigned b = 0; b < 4; ++b)
                if (buffer[1 + i * 4 + b] != (uint8_t)(state >> (8 * b))) return 1;
        }
    }
    memset(blocks, 0, sizeof blocks);
    blocks[32767] = 87;
    if (beta_pack_section_nonair(buffer + 1, blocks, palette)) return 1;
    if (!beta_pack_section_nonair(buffer + 1, blocks + 112, palette)) return 1;
    beta_fill_section_tail(buffer + 1, palette);
    for (unsigned q = 0; q < 4; ++q)
        if (memcmp(buffer + 1 + 16384 + q * 64, palette, 64)) return 1;
    for (unsigned i = 1 + 16640; i < sizeof buffer; ++i)
        if (buffer[i] != 0) return 1;
    puts("Packed states, empty sections and biome planes matched");
}
