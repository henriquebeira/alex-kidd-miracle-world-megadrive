#include <genesis.h>
#include "resources.h"
#include "fase1.h"
#include "sfx_fm.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0;
    u16 botoes_anteriores = 0;

    VDP_setScreenWidth320();
    iniciarSfxFM();

    // Carrega Tela de Titulo
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);
    VDP_drawImageEx(BG_B, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, ind), 0, 0, FALSE, TRUE);
    XGM2_play(musica_titulo);

    while(TRUE)
    {
        u16 botoes = JOY_readJoypad(JOY_1);
        u16 botoes_novos = botoes & ~botoes_anteriores;
        botoes_anteriores = botoes;

        if (estado_jogo == 0)
        {
            if (botoes_novos & BUTTON_START)
            {
                estado_jogo = 1;
                iniciarFase1(ind);
            }
        }
        else if (estado_jogo == 1)
        {
            atualizarFase1(botoes, botoes_novos);
        }

        SYS_doVBlankProcess();
    }

    return 0;
}
