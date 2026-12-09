#include <genesis.h>
#include "resources.h"
#include "fase1.h"
#include "sfx_fm.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0;
    u16 botoes_anteriores = 0;
    u8 subfase_selecionada = 1;
    bool menu_selecao_aberto = FALSE;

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
            if (!menu_selecao_aberto)
            {
                // Verifica A + B + C segurados junto com START
                if ((botoes & (BUTTON_A | BUTTON_B | BUTTON_C)) == (BUTTON_A | BUTTON_B | BUTTON_C) &&
                    (botoes_novos & BUTTON_START))
                {
                    menu_selecao_aberto = TRUE;
                    VDP_setTextPalette(PAL0);
                    VDP_drawText("SELECAO DE FASE (CIMA/BAIXO + START)", 2, 22);
                    VDP_drawText("> 1 - MOUNT ETERNAL (PARTE 1)", 5, 24);
                }
                else if (botoes_novos & BUTTON_START)
                {
                    estado_jogo = 1;
                    VDP_clearPlane(BG_A, TRUE);
                    iniciarFaseNaSubfase(ind, 1);
                }
            }
            else
            {
                // Navegacao no menu secreto
                if (botoes_novos & BUTTON_DOWN)
                {
                    subfase_selecionada++;
                    if (subfase_selecionada > 3) subfase_selecionada = 1;
                }
                else if (botoes_novos & BUTTON_UP)
                {
                    subfase_selecionada--;
                    if (subfase_selecionada < 1) subfase_selecionada = 3;
                }

                if (botoes_novos & (BUTTON_UP | BUTTON_DOWN))
                {
                    VDP_clearTextLine(24);
                    if (subfase_selecionada == 1)
                        VDP_drawText("> 1 - MOUNT ETERNAL (PARTE 1)", 5, 24);
                    else if (subfase_selecionada == 2)
                        VDP_drawText("> 2 - MOUNT ETERNAL (PARTE 2)", 5, 24);
                    else if (subfase_selecionada == 3)
                        VDP_drawText("> 3 - LAKE FATHOM (PARTE 1)  ", 5, 24);
                }

                if (botoes_novos & BUTTON_START)
                {
                    estado_jogo = 1;
                    VDP_clearPlane(BG_A, TRUE);
                    iniciarFaseNaSubfase(ind, subfase_selecionada);
                }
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
