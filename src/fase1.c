#include "fase1.h"
#include "mapa_fase1.h"
#include "jogador.h"
#include "inimigos.h"
#include "sfx_fm.h"
#include "resources.h"

static u16 ind_tiles = 0;
static s16 camera_x = 0;
static s16 camera_y = 0;
static s16 ultima_col_esq = -1;
static s16 ultima_col_dir = -1;
static s16 ultima_lin_topo = -1;
static s16 ultima_lin_base = -1;
static bool musica_agua_tocando = FALSE;

void atualizarBlocoNaVRAM(u16 bx, u16 by)
{
    if (bx >= MAPA_LARGURA || by >= MAPA_ALTURA) return;
    u8 bloco_id = mapa_fase1[by][bx];
    u16 t = ind_tiles + (bloco_id * 4);
    u16 tx = (bx * 2) & 63;
    u16 ty = (by * 2) & 31;

    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t),     tx,     ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 1), (tx + 1) & 63, ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 2), tx,     (ty + 1) & 31);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 3), (tx + 1) & 63, (ty + 1) & 31);
}

static void desenharRetanguloMapa(s16 x0, s16 y0, s16 x1, s16 y1)
{
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 >= MAPA_LARGURA) x1 = MAPA_LARGURA - 1;
    if (y1 >= MAPA_ALTURA) y1 = MAPA_ALTURA - 1;

    for (s16 by = y0; by <= y1; by++)
    {
        for (s16 bx = x0; bx <= x1; bx++)
        {
            atualizarBlocoNaVRAM(bx, by);
        }
    }
}

static void atualizarStreamMapa(void)
{
    s16 col_esq = camera_x / 16;
    s16 col_dir = (camera_x + 335) / 16;
    s16 lin_topo = camera_y / 16;
    s16 lin_base = (camera_y + 239) / 16;

    if (col_esq < 0) col_esq = 0;
    if (col_dir >= MAPA_LARGURA) col_dir = MAPA_LARGURA - 1;
    if (lin_topo < 0) lin_topo = 0;
    if (lin_base >= MAPA_ALTURA) lin_base = MAPA_ALTURA - 1;

    if (ultima_col_esq == -1)
    {
        desenharRetanguloMapa(col_esq, lin_topo, col_dir, lin_base);
    }
    else
    {
        if (lin_base > ultima_lin_base)
            desenharRetanguloMapa(col_esq, ultima_lin_base + 1, col_dir, lin_base);
        if (lin_topo < ultima_lin_topo)
            desenharRetanguloMapa(col_esq, lin_topo, col_dir, ultima_lin_topo - 1);
        if (col_dir > ultima_col_dir)
            desenharRetanguloMapa(ultima_col_dir + 1, lin_topo, col_dir, lin_base);
        if (col_esq < ultima_col_esq)
            desenharRetanguloMapa(col_esq, lin_topo, ultima_col_esq - 1, lin_base);
    }

    ultima_col_esq = col_esq;
    ultima_col_dir = col_dir;
    ultima_lin_topo = lin_topo;
    ultima_lin_base = lin_base;
}

static void trocarMusicaFase(const u8* faixa)
{
    XGM2_stop();
    PSG_reset();
    XGM2_play(faixa);
    XGM2_setPSGVolume(75);
    XGM2_setFMVolume(100);
}

void iniciarFase1(u16 tile_base)
{
    ind_tiles = tile_base;
    musica_agua_tocando = FALSE;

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

    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_A, 0);
    VDP_setHorizontalScroll(BG_B, 0);
    VDP_setVerticalScroll(BG_B, 0);
    VDP_setTextPalette(PAL0);
    VDP_setTextPriority(TRUE);

    PAL_setPalette(PAL0, pal_fase1.data, DMA);
    VDP_loadTileSet(&ts_fase1, ind_tiles, DMA);

    camera_x = 0;
    camera_y = 0;
    ultima_col_esq = -1;
    atualizarStreamMapa();

    SPR_init();
    iniciarJogador();
    iniciarInimigos();
}

void atualizarFase1(u16 botoes, u16 botoes_novos)
{
    atualizarSfxFM();
    atualizarJogador(botoes, botoes_novos, camera_x, camera_y);

    bool na_agua_agora = obterJogadorNaAgua();
    if (na_agua_agora && !musica_agua_tocando)
    {
        musica_agua_tocando = TRUE;
        trocarMusicaFase(bgm_water);
    }
    else if (!na_agua_agora && musica_agua_tocando)
    {
        musica_agua_tocando = FALSE;
        trocarMusicaFase(musica_fase1);
    }

    s16 jog_x = obterJogadorX();
    s16 jog_y = obterJogadorY();

    // Camera vertical: acompanha a descida do Monte Eterno (igual ao original, nao sobe)
    s16 alvo_cam_y = jog_y - 96;
    if (alvo_cam_y > camera_y) camera_y = alvo_cam_y;

    s16 max_cam_y = (MAPA_ALTURA * 16) - 224;
    if (camera_y > max_cam_y) camera_y = max_cam_y;
    if (camera_y < 0) camera_y = 0;

    // Camera horizontal: trava em 0 na descida (linhas < 61) e libera no lago horizontal
    if (jog_y < 976)
    {
        camera_x = 0;
    }
    else
    {
        s16 alvo_cam_x = jog_x - 144;
        if (alvo_cam_x > camera_x) camera_x = alvo_cam_x;
    }

    s16 max_cam_x = (MAPA_LARGURA * 16) - 320;
    if (camera_x > max_cam_x) camera_x = max_cam_x;
    if (camera_x < 0) camera_x = 0;

    atualizarStreamMapa();
    VDP_setHorizontalScroll(BG_B, -camera_x);
    VDP_setVerticalScroll(BG_B, camera_y);
    VDP_setHorizontalScroll(BG_A, 0);
    VDP_setVerticalScroll(BG_A, 0);

    atualizarPosicaoVisualJogador(camera_x, camera_y);
    SPR_update();
}
