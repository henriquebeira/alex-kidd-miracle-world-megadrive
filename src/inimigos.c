#include "inimigos.h"
#include "inimigos_dados.h"
#include "resources.h"

#define MAX_BOLHAS 2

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

static Inimigo inimigos[TOTAL_INIMIGOS];
static BolhaMerman bolhas[MAX_BOLHAS];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 1180;
static s16 bolinho_y = 1072;
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;

static void limparSpritesInimigos(void)
{
    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (inimigos[i].spr != NULL)
        {
            SPR_releaseSprite(inimigos[i].spr);
            inimigos[i].spr = NULL;
        }
        inimigos[i].ativo = FALSE;
    }
    for (u8 b = 0; b < MAX_BOLHAS; b++)
    {
        if (bolhas[b].spr != NULL)
        {
            SPR_releaseSprite(bolhas[b].spr);
            bolhas[b].spr = NULL;
        }
        bolhas[b].ativa = FALSE;
    }
    if (spr_bolinho != NULL)
    {
        SPR_releaseSprite(spr_bolinho);
        spr_bolinho = NULL;
    }
}

static void carregarListaInimigos(const s16 configs[TOTAL_INIMIGOS][5], bool habilitar_ataque_merman, s16 onigiri_x, s16 onigiri_y)
{
    limparSpritesInimigos();
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        inimigos[i].tipo = (u8)configs[i][0];
        inimigos[i].hp = (inimigos[i].tipo == INIMIGO_POLVO) ? 3 : 1;
        inimigos[i].timer_dano = 0;
        inimigos[i].timer_ataque = habilitar_ataque_merman ? 45 : 9999;
        inimigos[i].fase_onda = (i * 3) & 15;
        inimigos[i].x = configs[i][1];
        inimigos[i].y = configs[i][2];
        inimigos[i].y_base = configs[i][2];
        inimigos[i].lim_min = configs[i][3];
        inimigos[i].lim_max = configs[i][4];
        inimigos[i].dir = (i % 2 == 0) ? 1 : -1;
        inimigos[i].ativo = TRUE;
        inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(inimigos[i].spr, (inimigos[i].tipo >= INIMIGO_FROG) ? 4 : inimigos[i].tipo);
        SPR_setFrame(inimigos[i].spr, (inimigos[i].tipo == INIMIGO_SCORPION) ? 2 : 0);
    }

    if (habilitar_ataque_merman)
    {
        for (u8 b = 0; b < MAX_BOLHAS; b++)
        {
            bolhas[b].ativa = FALSE;
            bolhas[b].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(bolhas[b].spr, INIMIGO_POLVO);
            SPR_setFrame(bolhas[b].spr, 2);
        }
    }

    bolinho_x = onigiri_x;
    bolinho_y = onigiri_y;
    bolinho_ativo = TRUE;
    spr_bolinho = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(spr_bolinho, 0);
    SPR_setFrame(spr_bolinho, 2);
}

void iniciarInimigos(void)
{
    carregarListaInimigos(CONFIGS_INIMIGOS_P1, TRUE, 1180, 1072);
}

void iniciarInimigosParte2(void)
{
    carregarListaInimigos(CONFIGS_INIMIGOS_P2, FALSE, 2512, 160);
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
            if (inimigos[i].y <= inimigos[i].lim_min) { inimigos[i].y = inimigos[i].lim_min; inimigos[i].dir = 1; }
            else if (inimigos[i].y >= inimigos[i].lim_max) { inimigos[i].y = inimigos[i].lim_max; inimigos[i].dir = -1; }
            SPR_setHFlip(inimigos[i].spr, FALSE);

            if (inimigos[i].timer_ataque < 500)
            {
                s16 dist_x = alex_x - inimigos[i].x;
                if (dist_x > -200 && dist_x < 200)
                {
                    if (inimigos[i].timer_ataque > 0) inimigos[i].timer_ataque--;
                    else { inimigos[i].timer_ataque = 85; dispararBolhasMerman(inimigos[i].x, inimigos[i].y); }
                }
            }
            SPR_setAnim(inimigos[i].spr, INIMIGO_POLVO);
            SPR_setFrame(inimigos[i].spr, anim_frame);
        }
        else if (inimigos[i].tipo == INIMIGO_FROG)
        {
            if ((anim_timer & 3) == 0) inimigos[i].fase_onda = (inimigos[i].fase_onda + 1) & 15;
            s8 desloc_y = SALTO_FROG[inimigos[i].fase_onda];
            inimigos[i].y = inimigos[i].y_base + desloc_y;
            SPR_setHFlip(inimigos[i].spr, (alex_x > inimigos[i].x));
            SPR_setAnim(inimigos[i].spr, 4);
            SPR_setFrame(inimigos[i].spr, (desloc_y < 0) ? 1 : 0);
        }
        else if (inimigos[i].tipo == INIMIGO_SCORPION)
        {
            inimigos[i].x += inimigos[i].dir;
            if (inimigos[i].x <= inimigos[i].lim_min) { inimigos[i].x = inimigos[i].lim_min; inimigos[i].dir = 1; }
            else if (inimigos[i].x >= inimigos[i].lim_max) { inimigos[i].x = inimigos[i].lim_max; inimigos[i].dir = -1; }
            SPR_setHFlip(inimigos[i].spr, (inimigos[i].dir > 0));
            SPR_setAnim(inimigos[i].spr, 4);
            SPR_setFrame(inimigos[i].spr, 2);
        }
        else
        {
            inimigos[i].x += inimigos[i].dir;
            if (inimigos[i].x <= inimigos[i].lim_min) { inimigos[i].x = inimigos[i].lim_min; inimigos[i].dir = 1; }
            else if (inimigos[i].x >= inimigos[i].lim_max) { inimigos[i].x = inimigos[i].lim_max; inimigos[i].dir = -1; }

            if (inimigos[i].tipo == INIMIGO_KILLER_FISH)
            {
                if ((anim_timer & 3) == 0) inimigos[i].fase_onda = (inimigos[i].fase_onda + 1) & 15;
                inimigos[i].y = inimigos[i].y_base + ONDA_SENO[inimigos[i].fase_onda];
            }
            SPR_setHFlip(inimigos[i].spr, (inimigos[i].dir < 0));
            SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
            SPR_setFrame(inimigos[i].spr, anim_frame);
        }

        s16 tela_x = inimigos[i].x - camera_x;
        s16 tela_y = inimigos[i].y - camera_y;

        if (tela_x > -24 && tela_x < 328 && tela_y > -24 && tela_y < 232)
        {
            SPR_setPosition(inimigos[i].spr, tela_x, tela_y);
            s16 px1 = inimigos[i].x + 3, px2 = inimigos[i].x + 20;
            s16 py1 = inimigos[i].y + 4, py2 = inimigos[i].y + 20;

            if (socando && inimigos[i].timer_dano == 0 &&
                punho_x2 >= px1 && punho_x1 <= px2 && punho_y2 >= py1 && punho_y1 <= py2)
            {
                if (inimigos[i].hp > 1) { inimigos[i].hp--; inimigos[i].timer_dano = 24; *acertou_inimigo = TRUE; }
                else { inimigos[i].ativo = FALSE; SPR_setPosition(inimigos[i].spr, -32, -32); *acertou_inimigo = TRUE; }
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
        if (bolhas[b].y <= 992) { bolhas[b].ativa = FALSE; SPR_setPosition(bolhas[b].spr, -32, -32); continue; }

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
        else { bolhas[b].ativa = FALSE; SPR_setPosition(bolhas[b].spr, -32, -32); }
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
        else { SPR_setPosition(spr_bolinho, -32, -32); }
    }
}
