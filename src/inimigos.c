#include "inimigos.h"
#include "resources.h"

#define TOTAL_INIMIGOS 18
#define MAX_BOLHAS 2
#define INIMIGO_KILLER_FISH 3

typedef struct {
    Sprite* spr;
    u8 tipo;
    u8 hp;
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

static const s8 ONDA_SENO[16] = {
    0, 3, 6, 7, 8, 7, 6, 3, 0, -3, -6, -7, -8, -7, -6, -3
};

static Inimigo inimigos[TOTAL_INIMIGOS];
static BolhaMerman bolhas[MAX_BOLHAS];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 1180;
static s16 bolinho_y = 1072;
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;

void iniciarInimigos(void)
{
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    const s16 configs[TOTAL_INIMIGOS][5] = {
        // Montanha (11 Monster Birds alinhados com as 8 capturas)
        { INIMIGO_PASSARO,      72,  256,   48,  144 },
        { INIMIGO_PASSARO,     152,  336,  112,  224 },
        { INIMIGO_PASSARO,      80,  552,   64,  112 },
        { INIMIGO_PASSARO,     112,  600,   64,  176 },
        { INIMIGO_PASSARO,      96,  720,   64,  160 },
        { INIMIGO_PASSARO,     112,  792,   64,  176 },
        { INIMIGO_PASSARO,     152,  864,   96,  208 },
        { INIMIGO_PASSARO,     144,  936,   64,  224 },
        { INIMIGO_PASSARO,     104, 1008,   48,  160 },
        { INIMIGO_PASSARO,      48, 1112,   32,   96 },
        { INIMIGO_PASSARO,      72, 1192,   32,  112 },
        // Lago (3 Small Fish + 2 Small Fish + Merman + Killer Fish)
        { INIMIGO_PEIXE,        64, 1120,   48,   96 },
        { INIMIGO_PEIXE,       240, 1088,  208,  272 },
        { INIMIGO_PEIXE,       256, 1136,  224,  288 },
        { INIMIGO_PEIXE,       560, 1056,  512,  592 },
        { INIMIGO_PEIXE,       528, 1136,  496,  592 },
        { INIMIGO_POLVO,       832, 1120, 1040, 1152 },
        { INIMIGO_KILLER_FISH,1024, 1040,  960, 1088 }
    };

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        inimigos[i].tipo = (u8)configs[i][0];
        inimigos[i].hp = (inimigos[i].tipo == INIMIGO_POLVO) ? 3 : 1;
        inimigos[i].timer_dano = 0;
        inimigos[i].timer_ataque = 45;
        inimigos[i].fase_onda = 0;
        inimigos[i].x = configs[i][1];
        inimigos[i].y = configs[i][2];
        inimigos[i].y_base = configs[i][2];
        inimigos[i].lim_min = configs[i][3];
        inimigos[i].lim_max = configs[i][4];
        inimigos[i].dir = (i % 2 == 0) ? 1 : -1;
        inimigos[i].ativo = TRUE;
        inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
        SPR_setFrame(inimigos[i].spr, 0);
    }

    for (u8 b = 0; b < MAX_BOLHAS; b++)
    {
        bolhas[b].ativa = FALSE;
        bolhas[b].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(bolhas[b].spr, INIMIGO_POLVO);
        SPR_setFrame(bolhas[b].spr, 2);
    }

    bolinho_x = 1180;
    bolinho_y = 1072;
    bolinho_ativo = TRUE;
    spr_bolinho = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(spr_bolinho, 0);
    SPR_setFrame(spr_bolinho, 2);
}

static void dispararBolhasMerman(s16 mx, s16 my)
{
    for (u8 b = 0; b < MAX_BOLHAS; b++)
    {
        bolhas[b].ativa = TRUE;
        bolhas[b].x = mx + (b == 0 ? 0 : 8);
        bolhas[b].y = my - 4;
        bolhas[b].vx = (b == 0) ? -1 : 1;
        bolhas[b].vy = -1;
    }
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

        if (inimigos[i].timer_dano > 0)
        {
            inimigos[i].timer_dano--;
            SPR_setVisibility(inimigos[i].spr, (inimigos[i].timer_dano & 2) ? HIDDEN : VISIBLE);
        }
        else
        {
            SPR_setVisibility(inimigos[i].spr, VISIBLE);
        }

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

            s16 dist_x = alex_x - inimigos[i].x;
            if (dist_x > -200 && dist_x < 200)
            {
                if (inimigos[i].timer_ataque > 0)
                {
                    inimigos[i].timer_ataque--;
                }
                else
                {
                    inimigos[i].timer_ataque = 85;
                    dispararBolhasMerman(inimigos[i].x, inimigos[i].y);
                }
            }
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

            if (inimigos[i].tipo == INIMIGO_KILLER_FISH)
            {
                if ((anim_timer & 3) == 0)
                {
                    inimigos[i].fase_onda = (inimigos[i].fase_onda + 1) & 15;
                }
                inimigos[i].y = inimigos[i].y_base + ONDA_SENO[inimigos[i].fase_onda];
            }

            SPR_setHFlip(inimigos[i].spr, (inimigos[i].dir < 0));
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

            if (socando && inimigos[i].timer_dano == 0 &&
                punho_x2 >= px1 && punho_x1 <= px2 && punho_y2 >= py1 && punho_y1 <= py2)
            {
                if (inimigos[i].hp > 1)
                {
                    inimigos[i].hp--;
                    inimigos[i].timer_dano = 24;
                    *acertou_inimigo = TRUE;
                }
                else
                {
                    inimigos[i].ativo = FALSE;
                    SPR_setPosition(inimigos[i].spr, -32, -32);
                    *acertou_inimigo = TRUE;
                }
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

    for (u8 b = 0; b < MAX_BOLHAS; b++)
    {
        if (!bolhas[b].ativa) continue;

        bolhas[b].x += bolhas[b].vx;
        bolhas[b].y += bolhas[b].vy;

        if (bolhas[b].y <= 992)
        {
            bolhas[b].ativa = FALSE;
            SPR_setPosition(bolhas[b].spr, -32, -32);
            continue;
        }

        s16 bx_tela = bolhas[b].x - camera_x;
        s16 by_tela = bolhas[b].y - camera_y;

        if (bx_tela > -16 && bx_tela < 328 && by_tela > -16 && by_tela < 232)
        {
            SPR_setPosition(bolhas[b].spr, bx_tela, by_tela);

            if (corpo_x2 >= bolhas[b].x + 5 && corpo_x1 <= bolhas[b].x + 18 &&
                corpo_y2 >= bolhas[b].y + 5 && corpo_y1 <= bolhas[b].y + 18)
            {
                bolhas[b].ativa = FALSE;
                SPR_setPosition(bolhas[b].spr, -32, -32);
                *levou_dano = TRUE;
            }
        }
        else
        {
            bolhas[b].ativa = FALSE;
            SPR_setPosition(bolhas[b].spr, -32, -32);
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
