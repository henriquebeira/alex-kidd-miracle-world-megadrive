#ifndef JOGADOR_H
#define JOGADOR_H

#include <genesis.h>

void iniciarJogador(void);
void atualizarJogador(u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y);
void atualizarPosicaoVisualJogador(s16 camera_x, s16 camera_y);
s16 obterJogadorX(void);
s16 obterJogadorY(void);

#endif
