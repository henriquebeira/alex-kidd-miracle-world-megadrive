#include <genesis.h>
#include "resources.h"
#include "fase1.h"
#include "sfx_fm.h"

#define ESTADO_TITULO       0
#define ESTADO_DEBUG_SELECT 1
#define ESTADO_JOGANDO      2

#define COMBO_DEBUG (BUTTON_A | BUTTON_B | BUTTON_C)

static u8 estado_jogo;
static u16 botoes_anteriores;
static u8 opcao_debug;

static void desenharTelaTitulo(void)
{
    XGM2_stop();
    PSG_reset();

    SPR_init();
    SPR_reset();
    VDP_clearSprites();
    VDP_updateSprites(1, DMA);

    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setHorizontalScroll(BG_B, 0);
    VDP_setVerticalScroll(BG_B, 0);

    VDP_clearPlane(BG_A, TRUE);
    VDP_clearPlane(BG_B, TRUE);
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);
    VDP_drawImageEx(BG_A, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, TILE_USER_INDEX), 0, 0, FALSE, TRUE);

    XGM2_play(musica_titulo);
    XGM2_setPSGVolume(75);
    XGM2_setFMVolume(100);
}

static void desenharMenuDebug(void)
{
    VDP_clearPlane(BG_A, TRUE);
    VDP_clearPlane(BG_B, TRUE);
    PAL_setColor(0, RGB24_TO_VDPCOLOR(0x000044));
    PAL_setColor(15, RGB24_TO_VDPCOLOR(0xFFFFFF));
    VDP_setTextPalette(PAL0);

    VDP_drawText("=== DEBUG STAGE SELECT ===", 7, 5);
    VDP_drawText(opcao_debug == 0 ? "> 1. MT. ETERNAL PART 1" : "  1. MT. ETERNAL PART 1", 7, 10);
    VDP_drawText(opcao_debug == 1 ? "> 2. MT. ETERNAL PART 2" : "  2. MT. ETERNAL PART 2", 7, 13);
    VDP_drawText(opcao_debug == 2 ? "> 3. LAKE FATHOM PART 1" : "  3. LAKE FATHOM PART 1", 7, 16);
    VDP_drawText("UP/DOWN: SELECT   START: GO", 6, 22);
}

int main(void)
{
    estado_jogo = ESTADO_TITULO;
    opcao_debug = 0;
    botoes_anteriores = 0xFFFF;

    JOY_init();
    VDP_setScreenWidth320();
    VDP_setScreenHeight224();
    iniciarSfxFM();

    desenharTelaTitulo();
    SYS_doVBlankProcess();
    botoes_anteriores = JOY_readJoypad(JOY_1);

    while (TRUE)
    {
        u16 botoes = JOY_readJoypad(JOY_1);
        u16 botoes_novos = botoes & ~botoes_anteriores;
        botoes_anteriores = botoes;

        if (estado_jogo == ESTADO_TITULO)
        {
            if (botoes_novos & BUTTON_START)
            {
                if (((botoes & COMBO_DEBUG) == COMBO_DEBUG) ||
                    ((botoes & (BUTTON_A | BUTTON_B)) == (BUTTON_A | BUTTON_B)) ||
                    ((botoes & (BUTTON_B | BUTTON_C)) == (BUTTON_B | BUTTON_C)))
                {
                    estado_jogo = ESTADO_DEBUG_SELECT;
                    opcao_debug = 0;
                    desenharMenuDebug();
                    botoes_anteriores = JOY_readJoypad(JOY_1);
                }
                else
                {
                    estado_jogo = ESTADO_JOGANDO;
                    iniciarFaseNaSubfase(TILE_USER_INDEX, 1);
                    botoes_anteriores = JOY_readJoypad(JOY_1);
                }
            }
        }
        else if (estado_jogo == ESTADO_DEBUG_SELECT)
        {
            if (botoes_novos & BUTTON_UP)
            {
                opcao_debug = (opcao_debug == 0) ? 2 : (opcao_debug - 1);
                desenharMenuDebug();
            }
            else if (botoes_novos & BUTTON_DOWN)
            {
                opcao_debug = (opcao_debug + 1) % 3;
                desenharMenuDebug();
            }
            else if (botoes_novos & (BUTTON_START | BUTTON_C | BUTTON_A))
            {
                estado_jogo = ESTADO_JOGANDO;
                iniciarFaseNaSubfase(TILE_USER_INDEX, opcao_debug + 1);
                botoes_anteriores = JOY_readJoypad(JOY_1);
            }
        }
        else
        {
            atualizarFase1(botoes, botoes_novos);
        }

        SYS_doVBlankProcess();
    }

    return 0;
}
