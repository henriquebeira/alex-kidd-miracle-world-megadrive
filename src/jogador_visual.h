#ifndef JOGADOR_VISUAL_H
#define JOGADOR_VISUAL_H

#include "jogador.h"

void iniciarVisualJogador(const EstadoJogador* jog);
void atualizarPosicaoSpriteJogador(const EstadoJogador* jog, s16 camera_x, s16 camera_y);
void definirDirecaoSpriteJogador(bool olhando_esquerda);
void atualizarAnimacaoJogador(EstadoJogador* jog);
void atualizarHUDJogador(const EstadoJogador* jog);
void exibirMensagemFaseConcluida(void);

#endif
