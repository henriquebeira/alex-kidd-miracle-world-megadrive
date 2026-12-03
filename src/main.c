#include <genesis.h>
#include "resources.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0; // 0 = Tela de Titulo, 1 = Fase 1 Iniciada

    // Define a resolucao da tela para 320x224
    VDP_setScreenWidth320();

    // Carrega a paleta e desenha a Tela de Titulo original
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);
    VDP_drawImageEx(BG_B, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, ind), 0, 0, FALSE, TRUE);

    // Toca a musica da Tela de Titulo
    XGM2_play(musica_titulo);

    while(TRUE)
    {
        u16 botoes = JOY_readJoypad(JOY_1);

        if (estado_jogo == 0)
        {
            if (botoes & BUTTON_START)
            {
                estado_jogo = 1;

                // Troca para a musica tema da Fase 1 (Monte Eterno)
                XGM2_stop();
                XGM2_play(musica_fase1);

                // Limpa a tela de titulo e prepara o ceu azul da Fase 1
                VDP_clearPlane(BG_B, TRUE);
                PAL_setColor(0, RGB24_TO_VDPCOLOR(0x0055FF));
                VDP_drawText("MONTE ETERNO - FASE 1", 9, 11);
            }
        }

        // Atualiza a tela a 60 FPS
        SYS_doVBlankProcess();
    }

    return 0;
}
