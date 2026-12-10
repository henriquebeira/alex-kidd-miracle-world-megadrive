#include "jogador_fisica.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "inimigos.h"

static const fix32 VEL_MAX = FIX32(2.2);
static const fix32 VEL_MAX_AGUA = FIX32(1.55);
static const fix32 ACELERACAO = FIX32(0.24);
static const fix32 ATRITO = FIX32(0.18);

/* Sukopako: rapida, sem re. Direita acelera, esquerda freia. */
static const fix32 VEL_MAX_MOTO = FIX32(4.5);
static const fix32 ACEL_MOTO = FIX32(0.18);
static const fix32 FREIO_MOTO = FIX32(0.30);
static const fix32 ATRITO_MOTO = FIX32(0.05);

static bool blocoEhParede(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9 ||
            id == 13 || id == 15 || id == 37);
}

void atualizarMovimentoHorizontalJogador(EstadoJogador* jog, u16 botoes, s16 camera_x)
{
    fix32 x_anterior = jog->x;
    fix32 limite_vel_x = jog->tem_moto ? VEL_MAX_MOTO :
                         (jog->na_agua ? VEL_MAX_AGUA : VEL_MAX);

    if (jog->agachado)
    {
        jog->vel_x = FIX32(0);
        if (botoes & BUTTON_LEFT)
        {
            jog->olhando_esquerda = TRUE;
            definirDirecaoSpriteJogador(TRUE);
        }
        else if (botoes & BUTTON_RIGHT)
        {
            jog->olhando_esquerda = FALSE;
            definirDirecaoSpriteJogador(FALSE);
        }
    }
    else if (jog->timer_soco > 0 && jog->no_chao && !jog->na_agua)
    {
        jog->vel_x = FIX32(0);
    }
    else if (jog->tem_moto)
    {
        /* Na moto nao ha re: esquerda so freia ate parar */
        jog->olhando_esquerda = FALSE;
        definirDirecaoSpriteJogador(FALSE);
        if (botoes & BUTTON_RIGHT)
        {
            jog->vel_x += ACEL_MOTO;
            if (jog->vel_x > VEL_MAX_MOTO) jog->vel_x = VEL_MAX_MOTO;
        }
        else if (botoes & BUTTON_LEFT)
        {
            jog->vel_x -= FREIO_MOTO;
            if (jog->vel_x < FIX32(0)) jog->vel_x = FIX32(0);
        }
        else if (jog->vel_x > FIX32(0))
        {
            jog->vel_x -= ATRITO_MOTO;
            if (jog->vel_x < FIX32(0)) jog->vel_x = FIX32(0);
        }
    }
    else
    {
        if (botoes & BUTTON_LEFT)
        {
            jog->vel_x -= ACELERACAO;
            if (jog->vel_x < -limite_vel_x) jog->vel_x = -limite_vel_x;
            jog->olhando_esquerda = TRUE;
            definirDirecaoSpriteJogador(TRUE);
        }
        else if (botoes & BUTTON_RIGHT)
        {
            jog->vel_x += ACELERACAO;
            if (jog->vel_x > limite_vel_x) jog->vel_x = limite_vel_x;
            jog->olhando_esquerda = FALSE;
            definirDirecaoSpriteJogador(FALSE);
        }
        else
        {
            fix32 atrito_atual = jog->na_agua ? FIX32(0.08) : ATRITO;
            if (jog->vel_x > FIX32(0))
            {
                jog->vel_x -= atrito_atual;
                if (jog->vel_x < FIX32(0)) jog->vel_x = FIX32(0);
            }
            else if (jog->vel_x < FIX32(0))
            {
                jog->vel_x += atrito_atual;
                if (jog->vel_x > FIX32(0)) jog->vel_x = FIX32(0);
            }
        }
    }

    jog->x += jog->vel_x;

    s16 limite_esq = camera_x + 8;
    s16 limite_dir = (MAPA_LARGURA * 16) - 32;
    if (jog->x < FIX32(limite_esq)) { jog->x = FIX32(limite_esq); jog->vel_x = FIX32(0); }
    if (jog->x > FIX32(limite_dir)) { jog->x = FIX32(limite_dir); jog->vel_x = FIX32(0); }

    s16 ax = fix32ToInt(jog->x);
    s16 ay = fix32ToInt(jog->y);

    s16 off_topo = (jog->na_agua || jog->agachado) ? 20 : 8;
    s16 off_base = 29;
    u16 by_topo = (ay + off_topo) / 16;
    u16 by_base = (ay + off_base) / 16;

    if (jog->vel_x > FIX32(0))
    {
        u16 bx_dir = (ax + 22) / 16;
        if (bx_dir < MAPA_LARGURA)
        {
            bool bateu_topo = (by_topo < MAPA_ALTURA && blocoEhParede(mapa_fase1[by_topo][bx_dir]));
            bool bateu_base = (by_base < MAPA_ALTURA && blocoEhParede(mapa_fase1[by_base][bx_dir]));

            if (jog->na_agua && bateu_topo && !bateu_base)
                jog->y += FIX32(1.0);
            else if (jog->na_agua && bateu_base && !bateu_topo)
                jog->y -= FIX32(1.0);
            else if (bateu_topo || bateu_base)
            {
                jog->x = FIX32((bx_dir * 16) - 23);
                jog->vel_x = FIX32(0);
            }
        }
    }
    else if (jog->vel_x < FIX32(0))
    {
        u16 bx_esq = (ax + 9) / 16;
        if (bx_esq < MAPA_LARGURA)
        {
            bool bateu_topo = (by_topo < MAPA_ALTURA && blocoEhParede(mapa_fase1[by_topo][bx_esq]));
            bool bateu_base = (by_base < MAPA_ALTURA && blocoEhParede(mapa_fase1[by_base][bx_esq]));

            if (jog->na_agua && bateu_topo && !bateu_base)
                jog->y += FIX32(1.0);
            else if (jog->na_agua && bateu_base && !bateu_topo)
                jog->y -= FIX32(1.0);
            else if (bateu_topo || bateu_base)
            {
                jog->x = FIX32(((bx_esq + 1) * 16) - 9);
                jog->vel_x = FIX32(0);
            }
        }
    }

    // Colisao horizontal solida contra o vaso do polvo
    ax = fix32ToInt(jog->x);
    ay = fix32ToInt(jog->y);
    if (verificarColisaoVasoSolido(ax + 9, ay + off_topo, ax + 22, ay + 30, NULL))
    {
        jog->x = x_anterior;
        jog->vel_x = FIX32(0);
    }
}
