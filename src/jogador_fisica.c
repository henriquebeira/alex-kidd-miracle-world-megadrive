#include "jogador_fisica.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "sfx_fm.h"

static const fix32 GRAVIDADE = FIX32(0.28);
static const fix32 FLUTUACAO_AGUA = FIX32(-0.07);
static const fix32 VEL_MERGULHO = FIX32(1.45);
static const fix32 VEL_SUBIDA_AGUA = FIX32(-1.35);
static const fix32 FORCA_PULO_CURTO = FIX32(-3.8);
static const fix32 FORCA_PULO_LONGO = FIX32(-5.4);
static const fix32 VEL_MAX = FIX32(2.2);
static const fix32 VEL_MAX_AGUA = FIX32(1.55);
static const fix32 IMPULSO_NADO_X = FIX32(2.35);
static const fix32 ACELERACAO = FIX32(0.24);
static const fix32 ATRITO = FIX32(0.18);

static bool blocoEhParede(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9);
}

static bool blocoEhChaoOuTeto(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6 || id == 8 || id == 9 || id == 10 || id == 11);
}

static void atualizarMovimentoHorizontal(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_x)
{
    fix32 limite_vel_x = jog->na_agua ? VEL_MAX_AGUA : VEL_MAX;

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
    else
    {
        // Impulso horizontal rapido ao apertar C/A dentro da agua (igual ao Master System)
        if (jog->na_agua && (botoes_novos & (BUTTON_C | BUTTON_A)))
        {
            jog->vel_x = jog->olhando_esquerda ? -IMPULSO_NADO_X : IMPULSO_NADO_X;
            tocarSfxPuloCurto();
        }
        else if (botoes & BUTTON_LEFT)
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
}

static void atualizarMovimentoVertical(EstadoJogador* jog, u16 botoes, u16 botoes_novos, s16 camera_y)
{
    if (jog->na_agua)
    {
        jog->no_chao = FALSE;

        if (botoes & BUTTON_DOWN)
        {
            // Segura para baixo para mergulhar
            jog->vel_y += FIX32(0.16);
            if (jog->vel_y > VEL_MERGULHO) jog->vel_y = VEL_MERGULHO;
        }
        else if (botoes & BUTTON_UP)
        {
            // Segura para cima para subir mais rapido
            jog->vel_y -= FIX32(0.16);
            if (jog->vel_y < VEL_SUBIDA_AGUA) jog->vel_y = VEL_SUBIDA_AGUA;
        }
        else
        {
            // Sem apertar cima/baixo, o Alex boia suavemente para a superficie
            jog->vel_y += FLUTUACAO_AGUA;
            if (jog->vel_y < FIX32(-0.75)) jog->vel_y = FIX32(-0.75);
        }

        jog->y += jog->vel_y;

        // Limite da superficie da agua (linha 62 = y 992 -> mantem o corpo boiando na superficie)
        s16 superficie_y = (62 * 16) - 10;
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
        if (by_pes < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhChaoOuTeto(mapa_fase1[by_pes][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhChaoOuTeto(mapa_fase1[by_pes][bx_pes_dir]))))
        {
            jog->y = FIX32((by_pes * 16) - 32);
            jog->vel_y = FIX32(0);
            if (!jog->na_agua) jog->no_chao = TRUE;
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
    atualizarMovimentoHorizontal(jog, botoes, botoes_novos, camera_x);
    atualizarMovimentoVertical(jog, botoes, botoes_novos, camera_y);
}
