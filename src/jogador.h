#ifndef JOGADOR_H
#define JOGADOR_H

#include <genesis.h>

typedef struct {
    fix32 x;
    fix32 y;
    fix32 vel_x;
    fix32 vel_y;
    bool no_chao;
    bool olhando_esquerda;
    bool na_agua;
    bool agachado;
    bool fase_concluida;
    u16 timer_soco;
    u16 timer_invencivel;
    u16 timer_segurando_pulo;
    u8 timer_entrada_agua;
    bool pulo_longo_ativado;
    u16 dinheiro;
    bool tem_moto;
} EstadoJogador;

void iniciarJogador(void);
void definirSubfaseJogador(u8 subfase);
void reposicionarJogadorParte2(void);
void reposicionarJogadorFase2P1(void);
void atualizarJogador(u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y);
void atualizarPosicaoVisualJogador(s16 camera_x, s16 camera_y);
s16 obterJogadorX(void);
s16 obterJogadorY(void);
bool obterJogadorNaAgua(void);
bool obterJogadorFaseConcluida(void);

#endif
