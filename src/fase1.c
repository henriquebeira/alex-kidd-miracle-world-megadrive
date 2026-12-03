#include "fase1.h"
#include "mapa_fase1.h"
#include "jogador.h"
#include "inimigos.h"
#include "sfx_fm.h"
#include "resources.h"

static u16 ind_tiles = 0;
static s16 camera_y = 0;
static s16 ultima_linha_desenhada = -1;

void atualizarBlocoNaVRAM(u16 bx, u16 by)
{
    if (bx >= MAPA_LARGURA || by >= MAPA_ALTURA) return;
    u8 bloco_id = mapa_fase1[by][bx];
    u16 t = ind_tiles + (bloco_id * 4);
    u16 tx = bx * 2;
    u16 ty = (by * 2) & 31;

    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t),     tx,     ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 1), tx + 1, ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 2), tx,     (ty + 1) & 31);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 3), tx + 1, (ty + 1) & 31);
}

static void atualizarStreamMapa(void)
{
    s16 linha_topo = camera_y / 16;
    s16 linha_base = (camera_y + 240) / 16;
    if (linha_base >= MAPA_ALTURA) linha_base = MAPA_ALTURA - 1;

    while (ultima_linha_desenhada < linha_base)
    {
        ultima_linha_desenhada++;
        for (u16 bx = 0; bx < MAPA_LARGURA; bx++)
        {
            atualizarBlocoNaVRAM(bx, ultima_linha_desenhada);
        }
    }

    // Garante que todas as 16 linhas visiveis na tela estejam sempre desenhadas
    for (s16 by = linha_topo; by <= linha_base; by++)
    {
        if (by >= 0 && by < MAPA_ALTURA)
        {
            for (u16 bx = 0; bx < MAPA_LARGURA; bx++)
            {
                atualizarBlocoNaVRAM(bx, by);
            }
        }
    }
}

void iniciarFase1(u16 tile_base)
{
    ind_tiles = tile_base;

    XGM2_stop();
    PSG_reset();
    SYS_doVBlankProcess();
    SYS_doVBlankProcess();

    XGM2_play(musica_fase1);
    XGM2_setPSGVolume(75);
    XGM2_setFMVolume(100);

    iniciarSfxFM();
    resetarMapaFase1();

    VDP_setPlaneSize(64, 32, TRUE);
    VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE);
    VDP_clearPlane(BG_B, TRUE);
    VDP_clearPlane(BG_A, TRUE);

    // Mantem BG_A fixo (HUD/Placar) enquanto apenas BG_B rola na vertical
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_B, 0);

    PAL_setPalette(PAL0, pal_fase1.data, DMA);
    VDP_loadTileSet(&ts_fase1, ind_tiles, DMA);

    camera_y = 0;
    ultima_linha_desenhada = -1;
    atualizarStreamMapa();

    SPR_init();
    iniciarJogador();
    iniciarInimigos();
}

void atualizarFase1(u16 botoes, u16 botoes_novos)
{
    atualizarSfxFM();

    s16 jog_y = obterJogadorY();
    s16 alvo_cam = jog_y - 96;
    if (alvo_cam > camera_y) camera_y = alvo_cam;

    s16 max_cam = (MAPA_ALTURA * 16) - 224;
    if (camera_y > max_cam) camera_y = max_cam;
    if (camera_y < 0) camera_y = 0;

    atualizarStreamMapa();
    VDP_setVerticalScroll(BG_B, camera_y);
    VDP_setVerticalScroll(BG_A, 0);

    atualizarJogador(botoes, botoes_novos, camera_y);
    SPR_update();
}
