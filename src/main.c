#include <genesis.h>
#include "resources.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0; // 0 = Tela de Titulo, 1 = Jogo Iniciado

    // Define a resolucao da tela para 320x224
    VDP_setScreenWidth320();

    // Carrega as 16 cores da imagem na Paleta 0 do Mega Drive
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);

    // Desenha a imagem da Tela de Titulo no Plano B
    // Se sua imagem for 256x192, mude os zeros para (4, 2) para centralizar
    VDP_drawImageEx(BG_B, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, ind), 0, 0, FALSE, TRUE);

    while(TRUE)
    {
        // Le os botoes pressionados no Controle 1
        u16 botoes = JOY_readJoypad(JOY_1);

        if (estado_jogo == 0)
        {
            // Verifica se o botao START foi apertado
            if (botoes & BUTTON_START)
            {
                estado_jogo = 1;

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
