#include "jogador_fisica.h"
#include "mapa_fase1.h"
#include "inimigos.h"
#include "sfx_fm.h"

static const fix32 GRAVIDADE = FIX32(0.28);
static const fix32 FLUTUACAO_AGUA = FIX32(-0.07);
static const fix32 VEL_MERGULHO = FIX32(1.45);
static const fix32 VEL_SUBIDA_AGUA = FIX32(-1.35);
static const fix32 FORCA_PULO_CURTO = FIX32(-3.8);
static const fix32 FORCA_PULO_LONGO = FIX32(-5.4);

static bool blocoEhChaoOuTeto(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9 ||
            id == 10 || id == 11 || id == 13 || id == 15 || id == 37);
}

static void atualizarMovimentoVertical(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_y)
{
    if (jog->na_agua)
    {
        jog->no_chao = FALSE;

        if (botoes & BUTTON_DOWN)
        {
            jog->vel_y += FIX32(0.16);
            if (jog->vel_y > VEL_MERGULHO) jog->vel_y = VEL_MERGULHO;
        }
        else if (botoes & BUTTON_UP)
        {
            jog->vel_y -= FIX32(0.16);
            if (jog->vel_y < VEL_SUBIDA_AGUA) jog->vel_y = VEL_SUBIDA_AGUA;
        }
        else
        {
            jog->vel_y += FLUTUACAO_AGUA;
            if (jog->vel_y < FIX32(-0.75)) jog->vel_y = FIX32(-0.75);
        }

        jog->y += jog->vel_y;

        // Superficie: y = 982 na Fase 1, ou y = 4 (linha 0) no Lake Fathom Part 1
        s16 superficie_y = (jog->y >= FIX32(900)) ? ((62 * 16) - 10) : 4;
        if (jog->y < FIX32(superficie_y))
        {
            jog->y = FIX32(superficie_y);
            if (jog->vel_y < FIX32(0)) jog->vel_y = FIX32(0);
        }
    }
    else
    {
        if ((botoes_novos & (BUTTON_C | BUTTON_A)) && jog->no_chao)
        {
            jog->vel_y = FORCA_PULO_CURTO;
            jog->no_chao = FALSE;
            jog->agachado = FALSE;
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

        jog->y += jog->vel_y;
        jog->vel_y += GRAVIDADE;
        if (jog->vel_y > FIX32(4.2)) jog->vel_y = FIX32(4.2);

        if (jog->y < FIX32(camera_y + 16))
        {
            jog->y = FIX32(camera_y + 16);
            if (jog->vel_y < FIX32(0)) jog->vel_y = FIX32(0);
        }
    }

    s16 limite_chao = (MAPA_ALTURA * 16) - 48;
    if (jog->y > FIX32(limite_chao))
    {
        jog->y = FIX32(limite_chao);
        jog->vel_y = FIX32(0);
        if (!jog->na_agua) jog->no_chao = TRUE;
    }

    s16 ax = fix32ToInt(jog->x);
    s16 ay = fix32ToInt(jog->y);
    u16 bx_pes_esq = (ax + 11) / 16;
    u16 bx_pes_dir = (ax + 20) / 16;

    if (jog->vel_y >= FIX32(0))
    {
        u16 by_pes = (ay + 32) / 16;
        s16 vaso_topo_y = 0;

        if (verificarColisaoVasoSolido(ax + 10, ay + 24, ax + 21, ay + 32, &vaso_topo_y))
        {
            jog->y = FIX32(vaso_topo_y - 32);
            jog->vel_y = FIX32(0);
            if (!jog->na_agua) jog->no_chao = TRUE;
        }
        else if (by_pes < MAPA_ALTURA)
        {
            u8 b_esq = (bx_pes_esq < MAPA_LARGURA) ? mapa_fase1[by_pes][bx_pes_esq] : 0;
            u8 b_dir = (bx_pes_dir < MAPA_LARGURA) ? mapa_fase1[by_pes][bx_pes_dir] : 0;

            if (blocoEhChaoOuTeto(b_esq) || blocoEhChaoOuTeto(b_dir))
            {
                jog->y = FIX32((by_pes * 16) - 32);
                jog->vel_y = FIX32(0);
                if (!jog->na_agua) jog->no_chao = TRUE;
            }
            else if (b_esq == 16 || b_dir == 16)
            {
                jog->no_chao = TRUE;
                jog->vel_y = FIX32(0.45);
                if (ay >= 164 && jog->timer_invencivel == 0)
                {
                    jog->timer_invencivel = 60;
                    jog->vel_y = FIX32(-4.0);
                    jog->no_chao = FALSE;
                    tocarSfxPuloCurto();
                }
            }
            else
            {
                jog->no_chao = FALSE;
            }
        }
        else
        {
            jog->no_chao = FALSE;
        }
    }
    else
    {
        s16 off_cabeca = jog->na_agua ? 19 : 7;
        u16 by_cabeca = (ay + off_cabeca) / 16;
        if (by_cabeca < MAPA_ALTURA)
        {
            bool bateu_esq = (bx_pes_esq < MAPA_LARGURA && blocoEhChaoOuTeto(mapa_fase1[by_cabeca][bx_pes_esq]));
            bool bateu_dir = (bx_pes_dir < MAPA_LARGURA && blocoEhChaoOuTeto(mapa_fase1[by_cabeca][bx_pes_dir]));

            if (!jog->na_agua && bateu_esq && !bateu_dir && (botoes & BUTTON_RIGHT))
            {
                jog->x += FIX32(1.5);
            }
            else if (!jog->na_agua && bateu_dir && !bateu_esq && (botoes & BUTTON_LEFT))
            {
                jog->x -= FIX32(1.5);
            }
            else if (bateu_esq || bateu_dir)
            {
                jog->y = FIX32(((by_cabeca + 1) * 16) - off_cabeca);
                jog->vel_y = FIX32(0);
            }
        }
    }
}

void atualizarFisicaJogador(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y)
{
    atualizarMovimentoHorizontalJogador(jog, botoes, camera_x);
    atualizarMovimentoVertical(jog, botoes, botoes_novos, camera_y);
}
