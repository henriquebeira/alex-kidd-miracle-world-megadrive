#include "inimigos_interno.h"
#include "mapa_fase1.h"

static bool blocoSuportaInimigo(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9 || id == 15);
}

static void dispararBolhasMerman(BolhaMerman bolhas[MAX_BOLHAS], s16 mx, s16 my)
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

void atualizarComportamentoInimigo(Inimigo* ini, s16 alex_x, u8 anim_frame, u16 anim_timer, BolhaMerman bolhas[MAX_BOLHAS])
{
    if (ini->tipo == INIMIGO_POLVO)
    {
        ini->y += ini->dir;
        if (ini->y <= ini->lim_min) { ini->y = ini->lim_min; ini->dir = 1; }
        else if (ini->y >= ini->lim_max) { ini->y = ini->lim_max; ini->dir = -1; }
        SPR_setHFlip(ini->spr, FALSE);

        if (ini->timer_ataque < 500)
        {
            s16 dist_x = alex_x - ini->x;
            if (dist_x > -200 && dist_x < 200)
            {
                if (ini->timer_ataque > 0) ini->timer_ataque--;
                else { ini->timer_ataque = 85; dispararBolhasMerman(bolhas, ini->x, ini->y); }
            }
        }
        SPR_setAnim(ini->spr, INIMIGO_POLVO);
        SPR_setFrame(ini->spr, anim_frame);
    }
    else if (ini->tipo == INIMIGO_FROG)
    {
        u16 bx_sapo = (ini->x + 12) / 16;
        u16 by_apoio = (ini->y_base + 26) / 16;
        if (bx_sapo < MAPA_LARGURA && by_apoio < MAPA_ALTURA &&
            !blocoSuportaInimigo(mapa_fase1[by_apoio][bx_sapo]))
        {
            ini->y_base += 2;
            if (ini->y_base > 168) ini->y_base = 168;
        }

        if ((anim_timer & 3) == 0) ini->fase_onda = (ini->fase_onda + 1) & 15;
        s8 desloc_y = SALTO_FROG[ini->fase_onda];
        ini->y = ini->y_base + desloc_y;
        SPR_setHFlip(ini->spr, (alex_x > ini->x));
        SPR_setAnim(ini->spr, INIMIGO_FROG);
        SPR_setFrame(ini->spr, (desloc_y < 0) ? 1 : 0);
    }
    else if (ini->tipo == INIMIGO_SCORPION)
    {
        ini->x += ini->dir;
        if (ini->x <= ini->lim_min) { ini->x = ini->lim_min; ini->dir = 1; }
        else if (ini->x >= ini->lim_max) { ini->x = ini->lim_max; ini->dir = -1; }
        SPR_setHFlip(ini->spr, (ini->dir > 0));
        SPR_setAnim(ini->spr, INIMIGO_SCORPION);
        SPR_setFrame(ini->spr, anim_frame);
    }
    else if (ini->tipo == INIMIGO_GOOSEKA)
    {
        SPR_setHFlip(ini->spr, (alex_x < ini->x));
        SPR_setAnim(ini->spr, 3);
        SPR_setFrame(ini->spr, 2);
    }
    else if (ini->tipo == INIMIGO_OCTOPUS)
    {
        SPR_setHFlip(ini->spr, FALSE);
        SPR_setAnim(ini->spr, 0);
        SPR_setFrame(ini->spr, 0);
    }
    else if (ini->tipo == INIMIGO_VASO_VAZIO)
    {
        SPR_setHFlip(ini->spr, FALSE);
        SPR_setAnim(ini->spr, 0);
        SPR_setFrame(ini->spr, 2);
    }
    else if (ini->tipo == INIMIGO_SEAHORSE)
    {
        ini->x += ini->dir;
        if (ini->x <= ini->lim_min) { ini->x = ini->lim_min; ini->dir = 1; }
        else if (ini->x >= ini->lim_max) { ini->x = ini->lim_max; ini->dir = -1; }
        if ((anim_timer & 3) == 0) ini->fase_onda = (ini->fase_onda + 1) & 15;
        ini->y = ini->y_base + ONDA_SENO[ini->fase_onda];
        SPR_setHFlip(ini->spr, (ini->dir > 0));
        SPR_setAnim(ini->spr, 0);
        SPR_setFrame(ini->spr, 0);
    }
    else
    {
        ini->x += ini->dir;
        if (ini->x <= ini->lim_min) { ini->x = ini->lim_min; ini->dir = 1; }
        else if (ini->x >= ini->lim_max) { ini->x = ini->lim_max; ini->dir = -1; }

        if (ini->tipo == INIMIGO_KILLER_FISH)
        {
            if ((anim_timer & 3) == 0) ini->fase_onda = (ini->fase_onda + 1) & 15;
            ini->y = ini->y_base + ONDA_SENO[ini->fase_onda];
        }
        SPR_setHFlip(ini->spr, (ini->dir < 0));
        SPR_setAnim(ini->spr, ini->tipo);
        SPR_setFrame(ini->spr, anim_frame);
    }
}

void atualizarBolhasMerman(BolhaMerman bolhas[MAX_BOLHAS], s16 camera_x, s16 camera_y,
                           s16 corpo_x1, s16 corpo_x2, s16 corpo_y1, s16 corpo_y2, bool* levou_dano)
{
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
}
