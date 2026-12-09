#ifndef FASE1_H
#define FASE1_H

#include <genesis.h>

void iniciarFase1(u16 tile_base);
void iniciarFaseNaSubfase(u16 tile_base, u8 subfase_inicial);
void atualizarFase1(u16 botoes, u16 botoes_novos);
void atualizarBlocoNaVRAM(u16 bx, u16 by);

#endif
