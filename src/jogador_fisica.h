#ifndef JOGADOR_FISICA_H
#define JOGADOR_FISICA_H

#include "jogador.h"

void atualizarFisicaJogador(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y);
void atualizarMovimentoHorizontalJogador(EstadoJogador* jog, u16 botoes, s16 camera_x);

#endif
