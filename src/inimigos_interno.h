#ifndef INIMIGOS_INTERNO_H
#define INIMIGOS_INTERNO_H

#include "inimigos.h"
#include "inimigos_dados.h"

#define MAX_BOLHAS 2
#define MAX_GOMOS_TENTACULO 8

typedef struct {
    Sprite* spr;
    u8 tipo;
    u8 hp;
    u8 gomos_tentaculo;
    u8 timer_dano;
    u16 timer_ataque;
    u8 fase_onda;
    s16 x;
    s16 y;
    s16 y_base;
    s16 lim_min;
    s16 lim_max;
    s8 dir;
    bool ativo;
} Inimigo;

typedef struct {
    Sprite* spr;
    s16 x;
    s16 y;
    s8 vx;
    s8 vy;
    bool ativa;
} BolhaMerman;

void atualizarComportamentoInimigo(Inimigo* ini, s16 alex_x, u8 anim_frame, u16 anim_timer, BolhaMerman bolhas[MAX_BOLHAS]);
void atualizarBolhasMerman(BolhaMerman bolhas[MAX_BOLHAS], s16 camera_x, s16 camera_y,
                           s16 corpo_x1, s16 corpo_x2, s16 corpo_y1, s16 corpo_y2, bool* levou_dano);

void iniciarSpritesTentaculo(void);
void limparSpritesTentaculo(void);
void atualizarTentaculoPolvo(Inimigo inimigos[TOTAL_INIMIGOS], u16 anim_timer, s16 camera_x, s16 camera_y,
                             s16 punho_x1, s16 punho_x2, s16 punho_y1, s16 punho_y2, bool socando,
                             s16 corpo_x1, s16 corpo_x2, s16 corpo_y1, s16 corpo_y2,
                             bool* acertou_inimigo, bool* levou_dano);

#endif
