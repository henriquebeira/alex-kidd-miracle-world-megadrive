#include <genesis.h>
#include "resources.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0; // 0 = Tela de Titulo, 1 = Jogo Iniciado

    // Define a resolucao da tela para 320x224
    VDP_setScreenWidth320();

    // Carrega a paleta e desenha a Tela de Titulo original
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);
    VDP_drawImageEx(BG_B, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, ind), 0, 0, FALSE, TRUE);

    // Toca a musica da Tela de Titulo usando o driver XGM2 (suporta PSG/Master System)
    XGM2_play(musica_titulo);

    while(TRUE)
    {
        u16 botoes = JOY_readJoypad(JOY_1);

        if (estado_jogo == 0)
        {
            if (botoes & BUTTON_START)
            {
                estado_jogo = 1;

                // Para a musica da Tela de Titulo
                XGM2_stop();

                // Limpa o cenario e exibe aviso de inicio
                VDP_clearPlane(BG_B, TRUE);
                VDP_drawText("JOGO INICIADO - FASE 1!", 8, 13);
            }
        }

        // Atualiza a tela a 60 FPS
        SYS_doVBlankProcess();
    }

    return 0;
}
