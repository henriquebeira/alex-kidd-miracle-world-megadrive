#include "jogador_acoes.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "sfx_fm.h"
#include "resources.h"

extern void atualizarBlocoNaVRAM(u16 bx, u16 by);

static bool soco_ja_acertou_bloco = FALSE;

static bool blocoEhQuebravel(u8 id)
{
    return (id == 3 || id == 6 || id == 9 || id == 13);
}

static bool posicaoEstaNaAgua(u16 by)
{
    return (by >= 62 || mapa_fase1[0][2] == 12);
}

static u8 obterBlocoVazioNaPosicao(u16 by)
{
    return posicaoEstaNaAgua(by) ? 7 : 0;
}

static bool tentarQuebrarBlocoNaPosicao(EstadoJogador* jog, s16 px, s16 py)
{
    if (px < 0 || py < 0) return FALSE;
    u16 bx = px / 16;
    u16 by = py / 16;

    if (bx >= MAPA_LARGURA || by >= MAPA_ALTURA) return FALSE;
    if (!blocoEhQuebravel(mapa_fase1[by][bx])) return FALSE;

    u8 tipo_antigo = mapa_fase1[by][bx];
    u8 bloco_vazio = obterBlocoVazioNaPosicao(by);

    if (tipo_antigo == 3)
    {
        mapa_fase1[by][bx] = posicaoEstaNaAgua(by) ? 38 : 5;
    }
    else if (tipo_antigo == 9)
    {
        mapa_fase1[by][bx] = bloco_vazio;
        if (jog->timer_invencivel == 0)
        {
            jog->timer_invencivel = 60;
            jog->vel_y = FIX32(-2.8);
            jog->vel_x = jog->olhando_esquerda ? FIX32(2.0) : FIX32(-2.0);
            jog->no_chao = FALSE;
        }
    }
    else
    {
        mapa_fase1[by][bx] = bloco_vazio;
    }

    atualizarBlocoNaVRAM(bx, by);
    XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
    return TRUE;
}

void processarSocoJogador(EstadoJogador* jog, u16 botoes_novos)
{
    bool iniciou_soco = FALSE;

    if ((botoes_novos & BUTTON_B) && jog->timer_soco == 0 && jog->timer_entrada_agua == 0)
    {
        jog->timer_soco = 18;
        iniciou_soco = TRUE;
        soco_ja_acertou_bloco = FALSE;
        if (jog->no_chao && !jog->na_agua) jog->vel_x = FIX32(0);
    }

    if (jog->timer_soco == 0)
    {
        soco_ja_acertou_bloco = FALSE;
    }

    // Cada soco quebra no maximo 1 unico bloco
    if (!soco_ja_acertou_bloco && (iniciou_soco || jog->timer_soco >= 12))
    {
        s16 ax = fix32ToInt(jog->x);
        s16 ay = fix32ToInt(jog->y);

        s16 x_perto = jog->olhando_esquerda ? (ax + 8) : (ax + 22);
        s16 x_longe = jog->olhando_esquerda ? (ax + 1) : (ax + 30);

        s16 y_centro = jog->agachado ? (ay + 25) : (ay + 19);
        s16 y_alto   = jog->agachado ? (ay + 21) : (ay + 15);
        s16 y_baixo  = jog->agachado ? (ay + 28) : (ay + 24);

        bool quebrou = tentarQuebrarBlocoNaPosicao(jog, x_perto, y_centro) ||
                       tentarQuebrarBlocoNaPosicao(jog, x_longe, y_centro) ||
                       tentarQuebrarBlocoNaPosicao(jog, x_perto, y_alto)   ||
                       tentarQuebrarBlocoNaPosicao(jog, x_longe, y_alto)   ||
                       tentarQuebrarBlocoNaPosicao(jog, x_perto, y_baixo)  ||
                       tentarQuebrarBlocoNaPosicao(jog, x_longe, y_baixo);

        if (quebrou)
        {
            soco_ja_acertou_bloco = TRUE;
        }
        else if (iniciou_soco)
        {
            XGM2_playPCM(sfx_soco, sizeof(sfx_soco), SOUND_PCM_CH1);
        }
    }
}

/* Na moto, os blocos quebraveis a frente sao destruidos ao encostar.
   Chamado antes da fisica horizontal, para o bloco ja estar vazio
   quando a colisao com a parede for calculada. */
bool quebrarBlocoComMoto(EstadoJogador* jog)
{
    s16 ax;
    s16 ay;
    s16 x_frente;
    s16 y_centro;
    s16 y_alto;
    s16 y_baixo;

    if (!jog->tem_moto || jog->vel_x <= FIX32(1.0)) return FALSE;

    ax = fix32ToInt(jog->x);
    ay = fix32ToInt(jog->y);
    x_frente = ax + 30;
    y_centro = ay + 19;
    y_alto = ay + 15;
    y_baixo = ay + 24;

    return tentarQuebrarBlocoNaPosicao(jog, x_frente, y_centro) ||
           tentarQuebrarBlocoNaPosicao(jog, x_frente, y_alto) ||
           tentarQuebrarBlocoNaPosicao(jog, x_frente, y_baixo);
}

void verificarColetaItensJogador(EstadoJogador* jog)
{
    s16 ax = fix32ToInt(jog->x);
    s16 ay = fix32ToInt(jog->y);

    u16 bx_ini = (ax + 10) / 16;
    u16 bx_fim = (ax + 21) / 16;
    u16 by_ini = (ay + (jog->agachado ? 18 : 10)) / 16;
    u16 by_fim = (ay + 30) / 16;

    if (bx_fim >= MAPA_LARGURA) bx_fim = MAPA_LARGURA - 1;
    if (by_fim >= MAPA_ALTURA) by_fim = MAPA_ALTURA - 1;

    for (u16 by = by_ini; by <= by_fim; by++)
    {
        for (u16 bx = bx_ini; bx <= bx_fim; bx++)
        {
            if (mapa_fase1[by][bx] == 5 || mapa_fase1[by][bx] == 38)
            {
                mapa_fase1[by][bx] = obterBlocoVazioNaPosicao(by);
                atualizarBlocoNaVRAM(bx, by);
                jog->dinheiro += 20;
                atualizarHUDJogador(jog);
                tocarSfxDinheiro();
            }
        }
    }
}
