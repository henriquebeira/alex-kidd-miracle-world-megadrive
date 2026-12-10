#include "jogador_visual.h"
#include "resources.h"

static Sprite* alex = NULL;
static Sprite* moto = NULL;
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
    // Sem texto sobreposto na tela durante a transicao
}

void iniciarVisualJogador(const EstadoJogador* jog)
{
    anim_timer = 0;
    anim_passo = 0;
    anim_atual = 0;

    atualizarHUDJogador(jog);

    PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
    alex = SPR_addSprite(&spr_alex, fix32ToInt(jog->x), fix32ToInt(jog->y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
    SPR_setAnim(alex, 0);
    SPR_setFrame(alex, 0);

    /* Sprite do Alex pilotando a moto (48x32, centralizado em x-8) */
    PAL_setPalette(PAL2, spr_moto.palette->data, DMA);
    moto = SPR_addSprite(&spr_moto, fix32ToInt(jog->x) - 8, fix32ToInt(jog->y), TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(moto, 0);
    SPR_setFrame(moto, 0);
    SPR_setVisibility(moto, HIDDEN);
}

void atualizarPosicaoSpriteJogador(const EstadoJogador* jog, s16 camera_x, s16 camera_y)
{
    SPR_setPosition(alex, fix32ToInt(jog->x) - camera_x, fix32ToInt(jog->y) - camera_y);
    SPR_setPosition(moto, fix32ToInt(jog->x) - 8 - camera_x, fix32ToInt(jog->y) - camera_y);
}

void definirDirecaoSpriteJogador(bool olhando_esquerda)
{
    SPR_setHFlip(alex, olhando_esquerda);
    SPR_setHFlip(moto, olhando_esquerda);
}

void atualizarAnimacaoJogador(EstadoJogador* jog)
{
    if (jog->fase_concluida)
    {
        SPR_setVisibility(moto, HIDDEN);
        if (anim_atual != 0)
        {
            anim_atual = 0;
            SPR_setAnim(alex, 0);
        }
        SPR_setFrame(alex, 0);
        return;
    }

    /* Pilotando: esconde o Alex a pe e mostra o sprite da moto */
    if (jog->tem_moto)
    {
        SPR_setVisibility(alex, HIDDEN);
        if (jog->timer_invencivel > 0)
        {
            jog->timer_invencivel--;
            SPR_setVisibility(moto, (jog->timer_invencivel & 2) ? HIDDEN : VISIBLE);
        }
        else
        {
            SPR_setVisibility(moto, VISIBLE);
        }
        SPR_setHFlip(moto, FALSE);
        SPR_setAnim(moto, 0);
        SPR_setFrame(moto, 0);
        return;
    }
    SPR_setVisibility(moto, HIDDEN);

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
            SPR_setAnim(alex, 1);
            SPR_setFrame(alex, 0);
            return;
        }

        if (jog->timer_soco > 0)
        {
            jog->timer_soco--;
            SPR_setFrame(alex, 2);
        }
        else
        {
            anim_timer++;
            if (anim_timer >= 10)
            {
                anim_timer = 0;
                anim_passo ^= 1;
            }
            SPR_setFrame(alex, anim_passo);
        }
        return;
    }

    if (anim_atual != 0)
    {
        anim_atual = 0;
        anim_timer = 0;
        anim_passo = 0;
        SPR_setAnim(alex, 0);
    }

    if (jog->timer_soco > 0)
    {
        jog->timer_soco--;
        SPR_setFrame(alex, 5);
    }
    else if (jog->agachado)
    {
        if (anim_atual != 1)
        {
            anim_atual = 1;
            SPR_setAnim(alex, 1);
        }
        SPR_setFrame(alex, 3);
    }
    else if (!jog->no_chao)
    {
        SPR_setFrame(alex, 4);
    }
    else if (jog->vel_x != FIX32(0))
    {
        anim_timer++;
        if (anim_timer >= 4)
        {
            anim_timer = 0;
            anim_passo = (anim_passo + 1) & 3;
        }
        SPR_setFrame(alex, CICLO_CORRIDA[anim_passo]);
    }
    else
    {
        anim_timer = 0;
        anim_passo = 0;
        SPR_setFrame(alex, 0);
    }
}
