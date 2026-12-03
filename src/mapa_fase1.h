#ifndef MAPA_FASE1_H
#define MAPA_FASE1_H

#include <genesis.h>

#define MAPA_LARGURA 20
#define MAPA_ALTURA  72

// Codigos dos blocos:
// 0 = Ceu, 1 = Grama, 2 = Pedra, 3 = Bloco Estrela, 4 = Nuvem, 5 = Saco Dinheiro, 6 = Pedra Quebravel, 7 = Agua
extern u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];

void resetarMapaFase1(void);

#endif
