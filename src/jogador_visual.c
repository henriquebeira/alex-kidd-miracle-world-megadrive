#include "jogador_visual.h"
#include "resources.h"

static Sprite* alex = NULL;
static u16 anim_timer = 0;
static u16 anim_passo = 0;
static u8 anim_atual = 255;
static char texto_hud[32];

static const u8 CICLO_CORRIDA[4] = { 1, 2, 3, 2 };

void atualizarHUDJogador(const EstadoJogador* jog)
{
    sprintf(texto_hud, "MONEY: $%04d", jog->dinheiro);
    VDP_drawText(texto_hud, 2, 1);
}

void exibirMensagemFaseConcluida(void)
{
    VDP_drawText("FASE 1 CONCLUIDA!", 11, 12);
}

void iniciarVisualJogador(const EstadoJogador* jog)
{
    anim_timer = 0;
    anim_passo = 0;
    anim_atual = 255;

    atualizarHUDJogador(jog);

    PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
    alex = SPR_addSprite(&spr_alex, fix32ToInt(jog->x), fix32ToInt(jog->y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
    SPR_setAutoAnimation(alex, FALSE);
    SPR_setAnimAndFrame(alex, 0, 0);
    anim_atual = 0;
}

void atualizarPosicaoSpriteJogador(const EstadoJogador* jog, s16 camera_x, s16 camera_y)
{
    SPR_setPosition(alex, fix32ToInt(jog->x) - camera_x, fix32ToInt(jog->y) - camera_y);
}

void definirDirecaoSpriteJogador(bool olhando_esquerda)
{
    SPR_setHFlip(alex, olhando_esquerda);
}

void atualizarAnimacaoJogador(EstadoJogador* jog)
{
    if (jog->fase_concluida)
    {
        SPR_setAnimAndFrame(alex, 0, 0);
        return;
    }

    if (jog->timer_invencivel > 0)
    {
        jog->timer_invencivel--;
        SPR_setVisibility(alex, (jog->timer_invencivel & 2) ? HIDDEN : VISIBLE);
    }
    else
    {
        SPR_setVisibility(alex, VISIBLE);
    }

    if (jog->na_agua)
    {
        if (anim_atual != 1)
        {
            anim_atual = 1;
            anim_timer = 0;
            anim_passo = 0;
        }

        if (jog->timer_soco > 0)
        {
            jog->timer_soco--;
            SPR_setAnimAndFrame(alex, 1, 2);
        }
        else
        {
            anim_timer++;
            if (anim_timer >= 10)
            {
                anim_timer = 0;
                anim_passo ^= 1;
            }
            SPR_setAnimAndFrame(alex, 1, anim_passo);
        }
        return;
    }

    if (anim_atual != 0)
    {
        anim_atual = 0;
        anim_timer = 0;
        anim_passo = 0;
    }

    if (jog->timer_soco > 0)
    {
        jog->timer_soco--;
        SPR_setAnimAndFrame(alex, 0, 5);
    }
    else if (!jog->no_chao)
    {
        SPR_setAnimAndFrame(alex, 0, 4);
    }
    else if (jog->vel_x != FIX32(0))
    {
        anim_timer++;
        if (anim_timer >= 4)
        {
            anim_timer = 0;
            anim_passo = (anim_passo + 1) & 3;
        }
        SPR_setAnimAndFrame(alex, 0, CICLO_CORRIDA[anim_passo]);
    }
    else
    {
        anim_timer = 0;
        anim_passo = 0;
        SPR_setAnimAndFrame(alex, 0, 0);
    }
}
