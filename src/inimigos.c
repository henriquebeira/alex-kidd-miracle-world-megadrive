#include "inimigos.h"
#include "mapa_fase1.h"
#include "resources.h"

#define TOTAL_INIMIGOS 12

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
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;

void iniciarInimigos(void)
{
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    // Coordenadas (x*16, y*16) extraidas diretamente do mapa ASCII 1:1
    const s16 configs[TOTAL_INIMIGOS][6] = {
        { INIMIGO_PASSARO,  64, 128,  32, 160,  1 }, // P (x=4, y=8)
        { INIMIGO_PASSARO,  96, 176,  32, 176, -1 }, // P (x=6, y=11)
        { INIMIGO_PASSARO, 128, 208,  64, 208,  1 }, // P (x=8, y=13)
        { INIMIGO_PASSARO, 176, 256,  96, 208, -1 }, // P (x=11, y=16)
        { INIMIGO_PASSARO, 112, 336,  48, 192,  1 }, // P (x=7, y=21)
        { INIMIGO_PASSARO, 144, 448,  64, 192, -1 }, // P (x=9, y=28)
        { INIMIGO_PASSARO,  96, 512,  48, 176,  1 }, // P (x=6, y=32)
        { INIMIGO_PASSARO,  64, 608,  32, 160, -1 }, // P (x=4, y=38)
        { INIMIGO_PEIXE,   288, 800, 272, 320,  1 }, // > (x=18, y=50)
        { INIMIGO_PEIXE,   432, 800, 384, 464, -1 }, // < (x=27, y=50)
        { INIMIGO_PEIXE,   656, 752, 608, 704, -1 }, // < (x=41, y=47)
        { INIMIGO_POLVO,   864, 816, 752, 848, -1 }  // M no tunel (x=54, y=51)
    };

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        inimigos[i].tipo = (u8)configs[i][0];
        inimigos[i].x = configs[i][1];
        inimigos[i].y = configs[i][2];
        inimigos[i].lim_min = configs[i][3];
        inimigos[i].lim_max = configs[i][4];
        inimigos[i].dir = (s8)configs[i][5];
        inimigos[i].ativo = TRUE;
        inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
        SPR_setFrame(inimigos[i].spr, 0);
    }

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
        s16 bx_tela = ONIGIRI_X - camera_x;
        s16 by_tela = ONIGIRI_Y - camera_y;

        if (bx_tela > -24 && bx_tela < 328 && by_tela > -24 && by_tela < 232)
        {
            SPR_setPosition(spr_bolinho, bx_tela, by_tela);
            if (corpo_x2 >= ONIGIRI_X + 4 && corpo_x1 <= ONIGIRI_X + 20 &&
                corpo_y2 >= ONIGIRI_Y + 4 && corpo_y1 <= ONIGIRI_Y + 20)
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
