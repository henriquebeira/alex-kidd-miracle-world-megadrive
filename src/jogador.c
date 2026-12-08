#include "jogador.h"
#include "jogador_acoes.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "inimigos.h"
#include "sfx_fm.h"
#include "resources.h"

static EstadoJogador jog;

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

void iniciarJogador(void)
{
    jog.x = FIX32(36);
    jog.y = FIX32(48);
    jog.vel_x = FIX32(0);
    jog.vel_y = FIX32(0);
    jog.no_chao = FALSE;
    jog.olhando_esquerda = FALSE;
    jog.na_agua = FALSE;
    jog.fase_concluida = FALSE;
    jog.timer_soco = 0;
    jog.timer_invencivel = 0;
    jog.timer_segurando_pulo = 0;
    jog.pulo_longo_ativado = FALSE;
    jog.dinheiro = 0;

    iniciarVisualJogador(&jog);
}

s16 obterJogadorX(void)
{
    return fix32ToInt(jog.x);
}

s16 obterJogadorY(void)
{
    return fix32ToInt(jog.y);
}

void atualizarPosicaoVisualJogador(s16 camera_x, s16 camera_y)
{
    atualizarPosicaoSpriteJogador(&jog, camera_x, camera_y);
}

static void atualizarMovimentoHorizontal(u16 botoes, s16 camera_x)
{
    if (jog.timer_soco > 0 && jog.no_chao && !jog.na_agua)
    {
        jog.vel_x = FIX32(0);
    }
    else
    {
        if (botoes & BUTTON_LEFT)
        {
            jog.vel_x -= ACELERACAO;
            if (jog.vel_x < -VEL_MAX) jog.vel_x = -VEL_MAX;
            jog.olhando_esquerda = TRUE;
            definirDirecaoSpriteJogador(TRUE);
        }
        else if (botoes & BUTTON_RIGHT)
        {
            jog.vel_x += ACELERACAO;
            if (jog.vel_x > VEL_MAX) jog.vel_x = VEL_MAX;
            jog.olhando_esquerda = FALSE;
            definirDirecaoSpriteJogador(FALSE);
        }
        else
        {
            if (jog.vel_x > FIX32(0))
            {
                jog.vel_x -= ATRITO;
                if (jog.vel_x < FIX32(0)) jog.vel_x = FIX32(0);
            }
            else if (jog.vel_x < FIX32(0))
            {
                jog.vel_x += ATRITO;
                if (jog.vel_x > FIX32(0)) jog.vel_x = FIX32(0);
            }
        }
    }

    jog.x += jog.vel_x;

    s16 limite_esq = camera_x + 8;
    s16 limite_dir = (MAPA_LARGURA * 16) - 32;
    if (jog.x < FIX32(limite_esq)) { jog.x = FIX32(limite_esq); jog.vel_x = FIX32(0); }
    if (jog.x > FIX32(limite_dir)) { jog.x = FIX32(limite_dir); jog.vel_x = FIX32(0); }

    s16 ax = fix32ToInt(jog.x);
    s16 ay = fix32ToInt(jog.y);
    u16 by_topo = (ay + 8) / 16;
    u16 by_base = (ay + 29) / 16;

    if (jog.vel_x > FIX32(0))
    {
        u16 bx_dir = (ax + 22) / 16;
        if (bx_dir < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_dir])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_dir]))))
        {
            jog.x = FIX32((bx_dir * 16) - 23);
            jog.vel_x = FIX32(0);
        }
    }
    else if (jog.vel_x < FIX32(0))
    {
        u16 bx_esq = (ax + 8) / 16;
        if (bx_esq < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_esq])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_esq]))))
        {
            jog.x = FIX32(((bx_esq + 1) * 16) - 8);
            jog.vel_x = FIX32(0);
        }
    }
}

static void atualizarMovimentoVertical(u16 botoes, u16 botoes_novos, s16 camera_y)
{
    if (jog.na_agua)
    {
        if (botoes_novos & (BUTTON_C | BUTTON_A))
        {
            jog.vel_y = FIX32(-2.4);
            tocarSfxPuloCurto();
        }
    }
    else
    {
        if ((botoes_novos & (BUTTON_C | BUTTON_A)) && jog.no_chao)
        {
            jog.vel_y = FORCA_PULO_CURTO;
            jog.no_chao = FALSE;
            jog.timer_segurando_pulo = 1;
            jog.pulo_longo_ativado = FALSE;
            tocarSfxPuloCurto();
        }
        else if (!jog.no_chao && !jog.pulo_longo_ativado && jog.timer_segurando_pulo > 0)
        {
            if (botoes & (BUTTON_C | BUTTON_A))
            {
                jog.timer_segurando_pulo++;
                if (jog.timer_segurando_pulo >= 6)
                {
                    jog.pulo_longo_ativado = TRUE;
                    jog.vel_y = FORCA_PULO_LONGO;
                    tocarSfxPuloLongo();
                }
            }
            else
            {
                jog.timer_segurando_pulo = 0;
            }
        }
    }

    jog.y += jog.vel_y;
    jog.vel_y += jog.na_agua ? FIX32(0.10) : GRAVIDADE;
    if (jog.vel_y > FIX32(4.2)) jog.vel_y = FIX32(4.2);

    if (jog.y < FIX32(camera_y + 16))
    {
        jog.y = FIX32(camera_y + 16);
        if (jog.vel_y < FIX32(0)) jog.vel_y = FIX32(0);
    }

    s16 limite_chao = (MAPA_ALTURA * 16) - 48;
    if (jog.y > FIX32(limite_chao))
    {
        jog.y = FIX32(limite_chao);
        jog.vel_y = FIX32(0);
        jog.no_chao = TRUE;
    }

    s16 ax = fix32ToInt(jog.x);
    s16 ay = fix32ToInt(jog.y);
    u16 bx_pes_esq = (ax + 9) / 16;
    u16 bx_pes_dir = (ax + 21) / 16;

    if (jog.vel_y >= FIX32(0))
    {
        u16 by_pes = (ay + 32) / 16;
        if (by_pes < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_dir]))))
        {
            jog.y = FIX32((by_pes * 16) - 32);
            jog.vel_y = FIX32(0);
            jog.no_chao = TRUE;
        }
        else
        {
            jog.no_chao = FALSE;
        }
    }
    else
    {
        u16 by_cabeca = (ay + 6) / 16;
        if (by_cabeca < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_dir]))))
        {
            jog.y = FIX32(((by_cabeca + 1) * 16) - 6);
            jog.vel_y = FIX32(0);
        }
    }
}

void atualizarJogador(u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y)
{
    if (jog.fase_concluida)
    {
        atualizarAnimacaoJogador(&jog);
        return;
    }

    s16 ax = fix32ToInt(jog.x);
    s16 ay = fix32ToInt(jog.y);
    u16 bx_atual = (ax + 15) / 16;
    u16 by_atual = (ay + 18) / 16;

    jog.na_agua = (bx_atual < MAPA_LARGURA && by_atual < MAPA_ALTURA &&
                   (mapa_fase1[by_atual][bx_atual] == 7 || by_atual >= 62));

    processarSocoJogador(&jog, botoes_novos);
    atualizarMovimentoHorizontal(botoes, camera_x);
    atualizarMovimentoVertical(botoes, botoes_novos, camera_y);
    verificarColetaItensJogador(&jog);

    ax = fix32ToInt(jog.x);
    ay = fix32ToInt(jog.y);

    bool acertou_inimigo = FALSE, levou_dano = FALSE, pegou_bolinho = FALSE;
    atualizarInimigos(camera_x, camera_y, ax, ay, (jog.timer_soco > 0), jog.olhando_esquerda,
                      &acertou_inimigo, &levou_dano, &pegou_bolinho);

    if (acertou_inimigo)
    {
        XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
        jog.dinheiro += 10;
        atualizarHUDJogador(&jog);
    }
    else if (levou_dano && jog.timer_invencivel == 0)
    {
        jog.timer_invencivel = 60;
        jog.vel_y = FIX32(-3.2);
        jog.no_chao = FALSE;
        tocarSfxPuloCurto();
    }

    if (pegou_bolinho)
    {
        jog.fase_concluida = TRUE;
        tocarSfxDinheiro();
        exibirMensagemFaseConcluida();
    }

    atualizarAnimacaoJogador(&jog);
}
