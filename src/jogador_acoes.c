#include "jogador_acoes.h"
#include "jogador_visual.h"
#include "mapa_fase1.h"
#include "sfx_fm.h"
#include "resources.h"

extern void atualizarBlocoNaVRAM(u16 bx, u16 by);

static bool blocoEhQuebravel(u8 id)
{
    return (id == 3 || id == 6 || id == 9);
}

void processarSocoJogador(EstadoJogador* jog, u16 botoes_novos)
{
    if ((botoes_novos & BUTTON_B) && jog->timer_soco == 0 && jog->timer_entrada_agua == 0)
    {
        jog->timer_soco = 18;
        if (jog->no_chao && !jog->na_agua) jog->vel_x = FIX32(0);

        s16 ax = fix32ToInt(jog->x);
        s16 ay = fix32ToInt(jog->y);
        s16 punho_x = jog->olhando_esquerda ? (ax + 2) : (ax + 28);
        s16 punho_y = ay + 22;
        u16 bx = punho_x / 16;
        u16 by = punho_y / 16;

        if (bx < MAPA_LARGURA && by < MAPA_ALTURA && blocoEhQuebravel(mapa_fase1[by][bx]))
        {
            u8 tipo_antigo = mapa_fase1[by][bx];
            u8 bloco_vazio = (by >= 62) ? 7 : 0;

            if (tipo_antigo == 3)
            {
                mapa_fase1[by][bx] = 5;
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
        }
        else
        {
            XGM2_playPCM(sfx_soco, sizeof(sfx_soco), SOUND_PCM_CH1);
        }
    }
}

void verificarColetaItensJogador(EstadoJogador* jog)
{
    s16 ax = fix32ToInt(jog->x);
    s16 ay = fix32ToInt(jog->y);
    u16 bx_centro = (ax + 15) / 16;
    u16 by_centro = (ay + 22) / 16;

    if (bx_centro < MAPA_LARGURA && by_centro < MAPA_ALTURA && mapa_fase1[by_centro][bx_centro] == 5)
    {
        mapa_fase1[by_centro][bx_centro] = (by_centro >= 62) ? 7 : 0;
        atualizarBlocoNaVRAM(bx_centro, by_centro);
        jog->dinheiro += 20;
        atualizarHUDJogador(jog);
        tocarSfxDinheiro();
    }
}
