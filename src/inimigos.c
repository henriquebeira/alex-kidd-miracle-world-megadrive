#include "inimigos.h"
#include "resources.h"

#define TOTAL_INIMIGOS 9

typedef struct {
    Sprite* spr;
    u8 tipo;
    s16 x;
    s16 y;
    s16 lim_min;
    s16 lim_max;
    s8 dir;
    bool ativo;
} Inimigo;

static Inimigo inimigos[TOTAL_INIMIGOS];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 1168;
static s16 bolinho_y = 1136;
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;

void iniciarInimigos(void)
{
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    // { tipo, x, y, lim_min, lim_max }
    // Passaros e Peixes patrulham no eixo X (lim_min..lim_max)
    // Polvos patrulham no eixo Y (lim_min..lim_max)
    const s16 configs[TOTAL_INIMIGOS][5] = {
        { INIMIGO_PASSARO,  140,  216,   56,  232 }, // Descida 1
        { INIMIGO_PASSARO,  180,  360,   40,  240 }, // Descida 2
        { INIMIGO_PASSARO,  100,  520,   48,  220 }, // Descida 3
        { INIMIGO_PASSARO,  160,  744,   48,  248 }, // Descida 4
        { INIMIGO_PEIXE,    460, 1088,  416,  528 }, // Lago peixe 1
        { INIMIGO_POLVO,    568, 1072, 1024, 1144 }, // Lago polvo 1 (vertical)
        { INIMIGO_PEIXE,    760, 1080,  720,  816 }, // Lago peixe 2
        { INIMIGO_POLVO,    864, 1060, 1024, 1144 }, // Lago polvo 2 (vertical)
        { INIMIGO_PEIXE,    980, 1088,  928, 1056 }  // Lago peixe 3
    };

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        inimigos[i].tipo = (u8)configs[i][0];
        inimigos[i].x = configs[i][1];
        inimigos[i].y = configs[i][2];
        inimigos[i].lim_min = configs[i][3];
        inimigos[i].lim_max = configs[i][4];
        inimigos[i].dir = (i % 2 == 0) ? 1 : -1;
        inimigos[i].ativo = TRUE;
        inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
        SPR_setFrame(inimigos[i].spr, 0);
    }

    // Bolinho de arroz (Onigiri) na sala final a direita do lago
    bolinho_x = 1168;
    bolinho_y = 1136;
    bolinho_ativo = TRUE;
    spr_bolinho = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(spr_bolinho, 0);
    SPR_setFrame(spr_bolinho, 2);
}

void atualizarInimigos(s16 camera_x, s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho)
{
    *acertou_inimigo = FALSE;
    *levou_dano = FALSE;
    *pegou_bolinho = FALSE;

    anim_timer++;
    if (anim_timer >= 8)
    {
        anim_timer = 0;
        anim_frame ^= 1;
    }

    s16 punho_x1 = olhando_esq ? (alex_x - 2) : (alex_x + 18);
    s16 punho_x2 = punho_x1 + 14;
    s16 punho_y1 = alex_y + 10;
    s16 punho_y2 = alex_y + 26;

    s16 corpo_x1 = alex_x + 8;
    s16 corpo_x2 = alex_x + 22;
    s16 corpo_y1 = alex_y + 10;
    s16 corpo_y2 = alex_y + 28;

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (!inimigos[i].ativo) continue;

        if (inimigos[i].tipo == INIMIGO_POLVO)
        {
            inimigos[i].y += inimigos[i].dir;
            if (inimigos[i].y <= inimigos[i].lim_min)
            {
                inimigos[i].y = inimigos[i].lim_min;
                inimigos[i].dir = 1;
            }
            else if (inimigos[i].y >= inimigos[i].lim_max)
            {
                inimigos[i].y = inimigos[i].lim_max;
                inimigos[i].dir = -1;
            }
            SPR_setHFlip(inimigos[i].spr, FALSE);
        }
        else
        {
            inimigos[i].x += inimigos[i].dir;
            if (inimigos[i].x <= inimigos[i].lim_min)
            {
                inimigos[i].x = inimigos[i].lim_min;
                inimigos[i].dir = 1;
            }
            else if (inimigos[i].x >= inimigos[i].lim_max)
            {
                inimigos[i].x = inimigos[i].lim_max;
                inimigos[i].dir = -1;
            }
            SPR_setHFlip(inimigos[i].spr, (inimigos[i].dir > 0));
        }

        SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
        SPR_setFrame(inimigos[i].spr, anim_frame);

        s16 tela_x = inimigos[i].x - camera_x;
        s16 tela_y = inimigos[i].y - camera_y;

        if (tela_x > -24 && tela_x < 328 && tela_y > -24 && tela_y < 232)
        {
            SPR_setPosition(inimigos[i].spr, tela_x, tela_y);

            s16 px1 = inimigos[i].x + 3;
            s16 px2 = inimigos[i].x + 20;
            s16 py1 = inimigos[i].y + 4;
            s16 py2 = inimigos[i].y + 20;

            if (socando && punho_x2 >= px1 && punho_x1 <= px2 && punho_y2 >= py1 && punho_y1 <= py2)
            {
                inimigos[i].ativo = FALSE;
                SPR_setPosition(inimigos[i].spr, -32, -32);
                *acertou_inimigo = TRUE;
            }
            else if (corpo_x2 >= px1 && corpo_x1 <= px2 && corpo_y2 >= py1 && corpo_y1 <= py2)
            {
                *levou_dano = TRUE;
            }
        }
        else
        {
            SPR_setPosition(inimigos[i].spr, -32, -32);
        }
    }

    if (bolinho_ativo)
    {
        s16 bx_tela = bolinho_x - camera_x;
        s16 by_tela = bolinho_y - camera_y;

        if (bx_tela > -24 && bx_tela < 328 && by_tela > -24 && by_tela < 232)
        {
            SPR_setPosition(spr_bolinho, bx_tela, by_tela);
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

