#include "inimigos_dados.h"
#include "inimigos.h"

const s8 ONDA_SENO[16] = {
    0, 3, 6, 7, 8, 7, 6, 3, 0, -3, -6, -7, -8, -7, -6, -3
};

const s8 SALTO_FROG[16] = {
    0, 0, 0, 0, -6, -14, -22, -28, -32, -32, -28, -22, -14, -6, 0, 0
};

const s16 CONFIGS_INIMIGOS_P1[TOTAL_INIMIGOS][5] = {
    { INIMIGO_PASSARO,      72,  256,   48,  144 },
    { INIMIGO_PASSARO,     152,  336,  112,  224 },
    { INIMIGO_PASSARO,      80,  552,   64,  112 },
    { INIMIGO_PASSARO,     112,  600,   64,  176 },
    { INIMIGO_PASSARO,      96,  720,   64,  160 },
    { INIMIGO_PASSARO,     112,  792,   64,  176 },
    { INIMIGO_PASSARO,     152,  864,   96,  208 },
    { INIMIGO_PASSARO,      48,  888,   24,   80 },
    { INIMIGO_PASSARO,      80,  928,   32,  144 },
    { INIMIGO_PASSARO,     144,  760,   80,  224 },
    { INIMIGO_PASSARO,      96,  656,   48,  192 },
    { INIMIGO_PEIXE,        64, 1120,   48,   96 },
    { INIMIGO_PEIXE,       240, 1088,  208,  272 },
    { INIMIGO_PEIXE,       256, 1136,  224,  288 },
    { INIMIGO_PEIXE,       560, 1056,  512,  592 },
    { INIMIGO_PEIXE,       528, 1136,  496,  592 },
    { INIMIGO_POLVO,       832, 1120, 1040, 1152 },
    { INIMIGO_KILLER_FISH,1024, 1040,  960, 1088 }
};

const s16 CONFIGS_INIMIGOS_P2[TOTAL_INIMIGOS][5] = {
    { INIMIGO_SCORPION,  256, 168,  208,  320 },
    { INIMIGO_SCORPION,  400, 168,  352,  464 },
    { INIMIGO_FROG,      560, 136,  560,  560 },
    { INIMIGO_FROG,      608,  88,  608,  608 },
    { INIMIGO_FROG,      816, 136,  816,  816 },
    { INIMIGO_FROG,      864,  88,  864,  864 },
    { INIMIGO_SCORPION, 1088, 168, 1024, 1152 },
    { INIMIGO_FROG,     1248, 168, 1248, 1248 },
    { INIMIGO_FROG,     1344, 168, 1344, 1344 },
    { INIMIGO_FROG,     1440, 168, 1440, 1440 },
    { INIMIGO_FROG,     1552, 136, 1552, 1552 },
    { INIMIGO_FROG,     1600,  88, 1600, 1600 },
    { INIMIGO_FROG,     1808, 136, 1808, 1808 },
    { INIMIGO_FROG,     1856,  88, 1856, 1856 },
    { INIMIGO_SCORPION, 2000, 168, 1952, 2080 },
    { INIMIGO_FROG,     2112, 168, 2112, 2112 },
    { INIMIGO_FROG,     2320, 168, 2320, 2320 },
    { INIMIGO_POLVO,    2480, 160,  128,  168 }
};
