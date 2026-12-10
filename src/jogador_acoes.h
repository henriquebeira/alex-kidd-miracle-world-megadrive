#ifndef JOGADOR_ACOES_H
#define JOGADOR_ACOES_H

#include "jogador.h"

void processarSocoJogador(EstadoJogador* jog, u16 botoes_novos);
void verificarColetaItensJogador(EstadoJogador* jog);
bool quebrarBlocoComMoto(EstadoJogador* jog);

#endif
