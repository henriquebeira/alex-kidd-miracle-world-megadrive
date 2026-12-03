#include "inimigos.h"
#include "resources.h"

#define TOTAL_PASSAROS 4

typedef struct {
    Sprite* spr;
    s16 x;
    s16 y;
    s16 x_min;
    s16 x_max;
    s8 dir;
    bool ativo;
} Passaro;

static Passaro passaros[TOTAL_PASSAROS];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 148;
static s16 bolinho_y = 984;
static bool bolinho_ativo = TRUE;
static u16 anim_asa_timer = 0;
static u8 anim_asa_frame = 0;

void iniciarInimigos(void)
{
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    // Posicoes exatas dos 4 passaros ao longo da descida da Fase 1
    const s16 configs[TOTAL_PASSAROS][4] = {
        { 140, 216,  56, 232 }, // Passaro 1 (apos primeiras ilhas)
        { 180, 360,  40, 240 }, // Passaro 2 (meio da descida)
        { 100, 520,  48, 220 }, // Passaro 3 (perto dos blocos estrela)
        { 160, 744,  48, 248 }  // Passaro 4 (plataformas inferiores)
    };

    for (u8 i = 0; i < TOTAL_PASSAROS; i++)
    {
        passaros[i].x = configs[i][0];
        passaros[i].y = configs[i][1];
        passaros[i].x_min = configs[i][2];
        passaros[i].x_max = configs[i][3];
        passaros[i].dir = (i % 2 == 0) ? 1 : -1;
        passaros[i].ativo = TRUE;
        passaros[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(passaros[i].spr, 0);
        SPR_setFrame(passaros[i].spr, 0);
    }

    // Bolinho de arroz (Onigiri) na superficie do lago final
    bolinho_x = 148;
    bolinho_y = 984;
    bolinho_ativo = TRUE;
    spr_bolinho = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(spr_bolinho, 0);
    SPR_setFrame(spr_bolinho, 2);
}

void atualizarInimigos(s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho)
{
    *acertou_inimigo = FALSE;
    *levou_dano = FALSE;
    *pegou_bolinho = FALSE;

    anim_asa_timer++;
    if (anim_asa_timer >= 8)
    {
        anim_asa_timer = 0;
        anim_asa_frame ^= 1;
    }

    // Caixa do punho estendido quando esta socando
    s16 punho_x1 = olhando_esq ? (alex_x - 2) : (alex_x + 18);
    s16 punho_x2 = punho_x1 + 14;
    s16 punho_y1 = alex_y + 10;
    s16 punho_y2 = alex_y + 24;

    // Caixa do corpo do Alex Kidd
    s16 corpo_x1 = alex_x + 8;
    s16 corpo_x2 = alex_x + 22;
    s16 corpo_y1 = alex_y + 8;
    s16 corpo_y2 = alex_y + 28;

    for (u8 i = 0; i < TOTAL_PASSAROS; i++)
    {
        if (!passaros[i].ativo) continue;

        passaros[i].x += passaros[i].dir;
        if (passaros[i].x <= passaros[i].x_min)
        {
            passaros[i].x = passaros[i].x_min;
            passaros[i].dir = 1;
        }
        else if (passaros[i].x >= passaros[i].x_max)
        {
            passaros[i].x = passaros[i].x_max;
            passaros[i].dir = -1;
        }

        SPR_setHFlip(passaros[i].spr, (passaros[i].dir > 0));
        SPR_setFrame(passaros[i].spr, anim_asa_frame);

        s16 tela_y = passaros[i].y - camera_y;
        if (tela_y > -24 && tela_y < 232)
        {
            SPR_setPosition(passaros[i].spr, passaros[i].x, tela_y);

            s16 px1 = passaros[i].x + 3;
            s16 px2 = passaros[i].x + 20;
            s16 py1 = passaros[i].y + 5;
            s16 py2 = passaros[i].y + 18;

            // Verifica se o soco acertou o passaro
            if (socando && punho_x2 >= px1 && punho_x1 <= px2 && punho_y2 >= py1 && punho_y1 <= py2)
            {
                passaros[i].ativo = FALSE;
                SPR_setPosition(passaros[i].spr, -32, -32);
                *acertou_inimigo = TRUE;
            }
            // Verifica colisao com o corpo do jogador
            else if (corpo_x2 >= px1 && corpo_x1 <= px2 && corpo_y2 >= py1 && corpo_y1 <= py2)
            {
                *levou_dano = TRUE;
            }
        }
        else
        {
            SPR_setPosition(passaros[i].spr, -32, -32);
        }
    }

    // Atualiza o Bolinho de Arroz (Onigiri) no final da fase
    if (bolinho_ativo)
    {
        s16 by_tela = bolinho_y - camera_y;
        if (by_tela > -24 && by_tela < 232)
        {
            SPR_setPosition(spr_bolinho, bolinho_x, by_tela);
            if (corpo_x2 >= bolinho_x + 4 && corpo_x1 <= bolinho_x + 20 &&
                corpo_y2 >= bolinho_y + 4 && corpo_y1 <= bolinho_y + 20)
            {
                bolinho_ativo = FALSE;
                SPR_setPosition(spr_bolinho, -32, -32);
                *pegou_bolinho = TRUE;
            }
        }
        else
        {
            SPR_setPosition(spr_bolinho, -32, -32);
        }
    }
}
