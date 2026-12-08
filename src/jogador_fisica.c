#include "jogador_fisica.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "sfx_fm.h"

static const fix32 GRAVIDADE = FIX32(0.28);
static const fix32 FORCA_PULO_CURTO = FIX32(-3.8);
static const fix32 FORCA_PULO_LONGO = FIX32(-5.4);
static const fix32 VEL_MAX = FIX32(2.2);
static const fix32 ACELERACAO = FIX32(0.24);
static const fix32 ATRITO = FIX32(0.18);

static bool blocoEhSolido(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9);
}

static void atualizarMovimentoHorizontal(EstadoJogador* jog, u16 botoes, s16 camera_x)
{
    if (jog->timer_soco > 0 && jog->no_chao && !jog->na_agua)
    {
        jog->vel_x = FIX32(0);
    }
    else
    {
        if (botoes & BUTTON_LEFT)
        {
            jog->vel_x -= ACELERACAO;
            if (jog->vel_x < -VEL_MAX) jog->vel_x = -VEL_MAX;
            jog->olhando_esquerda = TRUE;
            definirDirecaoSpriteJogador(TRUE);
        }
        else if (botoes & BUTTON_RIGHT)
        {
            jog->vel_x += ACELERACAO;
            if (jog->vel_x > VEL_MAX) jog->vel_x = VEL_MAX;
            jog->olhando_esquerda = FALSE;
            definirDirecaoSpriteJogador(FALSE);
        }
        else
        {
            if (jog->vel_x > FIX32(0))
            {
                jog->vel_x -= ATRITO;
                if (jog->vel_x < FIX32(0)) jog->vel_x = FIX32(0);
            }
            else if (jog->vel_x < FIX32(0))
            {
                jog->vel_x += ATRITO;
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

    // Na agua (nadando deitado), a hitbox fica mais baixa (14px de altura) para passar em tuneis de 16px
    s16 off_topo = jog->na_agua ? 17 : 8;
    s16 off_base = jog->na_agua ? 30 : 29;
    u16 by_topo = (ay + off_topo) / 16;
    u16 by_base = (ay + off_base) / 16;

    if (jog->vel_x > FIX32(0))
    {
        u16 bx_dir = (ax + 24) / 16;
        if (bx_dir < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_dir])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_dir]))))
        {
            jog->x = FIX32((bx_dir * 16) - 25);
            jog->vel_x = FIX32(0);
        }
    }
    else if (jog->vel_x < FIX32(0))
    {
        u16 bx_esq = (ax + 6) / 16;
        if (bx_esq < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_esq])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_esq]))))
        {
            jog->x = FIX32(((bx_esq + 1) * 16) - 6);
            jog->vel_x = FIX32(0);
        }
    }
}

static void atualizarMovimentoVertical(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_y)
{
    if (jog->na_agua)
    {
        if (botoes_novos & (BUTTON_C | BUTTON_A))
        {
            jog->vel_y = FIX32(-2.2);
            tocarSfxPuloCurto();
        }
        else if (botoes & BUTTON_UP)
        {
            jog->vel_y -= FIX32(0.18);
            if (jog->vel_y < FIX32(-1.6)) jog->vel_y = FIX32(-1.6);
        }
        else if (botoes & BUTTON_DOWN)
        {
            jog->vel_y += FIX32(0.18);
            if (jog->vel_y > FIX32(1.8)) jog->vel_y = FIX32(1.8);
        }
    }
    else
    {
        if ((botoes_novos & (BUTTON_C | BUTTON_A)) && jog->no_chao)
        {
            jog->vel_y = FORCA_PULO_CURTO;
            jog->no_chao = FALSE;
            jog->timer_segurando_pulo = 1;
            jog->pulo_longo_ativado = FALSE;
            tocarSfxPuloCurto();
        }
        else if (!jog->no_chao && !jog->pulo_longo_ativado && jog->timer_segurando_pulo > 0)
        {
            if (botoes & (BUTTON_C | BUTTON_A))
            {
                jog->timer_segurando_pulo++;
                if (jog->timer_segurando_pulo >= 6)
                {
                    jog->pulo_longo_ativado = TRUE;
                    jog->vel_y = FORCA_PULO_LONGO;
                    tocarSfxPuloLongo();
                }
            }
            else
            {
                jog->timer_segurando_pulo = 0;
            }
        }
    }

    jog->y += jog->vel_y;
    jog->vel_y += jog->na_agua ? FIX32(0.06) : GRAVIDADE;
    fix32 vel_queda_max = jog->na_agua ? FIX32(1.8) : FIX32(4.2);
    if (jog->vel_y > vel_queda_max) jog->vel_y = vel_queda_max;

    if (jog->y < FIX32(camera_y + 16))
    {
        jog->y = FIX32(camera_y + 16);
        if (jog->vel_y < FIX32(0)) jog->vel_y = FIX32(0);
    }

    s16 limite_chao = (MAPA_ALTURA * 16) - 48;
    if (jog->y > FIX32(limite_chao))
    {
        jog->y = FIX32(limite_chao);
        jog->vel_y = FIX32(0);
        jog->no_chao = TRUE;
    }

    s16 ax = fix32ToInt(jog->x);
    s16 ay = fix32ToInt(jog->y);
    // Pes ligeiramente mais estreitos (ax + 10 e ax + 20) que a parede (ax + 6 e ax + 24)
    u16 bx_pes_esq = (ax + 10) / 16;
    u16 bx_pes_dir = (ax + 20) / 16;

    if (jog->vel_y >= FIX32(0))
    {
        u16 by_pes = (ay + 32) / 16;
        if (by_pes < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_dir]))))
        {
            jog->y = FIX32((by_pes * 16) - 32);
            jog->vel_y = FIX32(0);
            jog->no_chao = TRUE;
        }
        else
        {
            jog->no_chao = FALSE;
        }
    }
    else
    {
        s16 off_cabeca = jog->na_agua ? 16 : 6;
        u16 by_cabeca = (ay + off_cabeca) / 16;
        if (by_cabeca < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_dir]))))
        {
            jog->y = FIX32(((by_cabeca + 1) * 16) - off_cabeca);
            jog->vel_y = FIX32(0);
        }
    }
}

void atualizarFisicaJogador(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y)
{
    atualizarMovimentoHorizontal(jog, botoes, camera_x);
    atualizarMovimentoVertical(jog, botoes, botoes_novos, camera_y);
}
