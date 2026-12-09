#include "fase1.h"
#include "mapa_fase1.h"
#include "mapa_parte2.h"
#include "mapa_fase2_p1.h"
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
static u8 subfase_atual = 1;
static u16 timer_transicao = 0;
static s16 largura_atual = 76;
static s16 altura_atual = MAPA_ALTURA;
static const u8* proxima_musica = NULL;
static u8 delay_musica = 0;

void atualizarBlocoNaVRAM(u16 bx, u16 by)
{
    if (bx >= largura_atual || by >= altura_atual) return;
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
    if (x1 >= largura_atual) x1 = largura_atual - 1;
    if (y1 >= altura_atual) y1 = altura_atual - 1;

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
    if (col_dir >= largura_atual) col_dir = largura_atual - 1;
    if (lin_topo < 0) lin_topo = 0;
    if (lin_base >= altura_atual) lin_base = altura_atual - 1;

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

static void agendarTrocaMusica(const u8* faixa)
{
    XGM2_stop();
    PSG_reset();
    proxima_musica = faixa;
    delay_musica = 2;
}

static void carregarSubfaseParte2(void)
{
    subfase_atual = 2;
    timer_transicao = 0;
    musica_agua_tocando = FALSE;
    largura_atual = MAPA_PARTE2_LARGURA;
    altura_atual = MAPA_PARTE2_ALTURA;

    for (u16 y = 0; y < MAPA_ALTURA; y++)
    {
        for (u16 x = 0; x < MAPA_LARGURA; x++)
        {
            if (y < MAPA_PARTE2_ALTURA && x < MAPA_PARTE2_LARGURA)
                mapa_fase1[y][x] = MAPA_PARTE2_INICIAL[y][x];
            else
                mapa_fase1[y][x] = 0;
        }
    }

    VDP_clearPlane(BG_B, TRUE);
    camera_x = 0;
    camera_y = 0;
    ultima_col_esq = -1;
    atualizarStreamMapa();

    agendarTrocaMusica(musica_fase1);
    reposicionarJogadorParte2();
    iniciarInimigosParte2();
}

static void carregarSubfaseLakeFathomP1(void)
{
    subfase_atual = 3;
    timer_transicao = 0;
    musica_agua_tocando = TRUE;
    largura_atual = MAPA_FASE2_P1_LARGURA;
    altura_atual = MAPA_FASE2_P1_ALTURA;

    for (u16 y = 0; y < MAPA_ALTURA; y++)
    {
        for (u16 x = 0; x < MAPA_LARGURA; x++)
        {
            if (y < MAPA_FASE2_P1_ALTURA && x < MAPA_FASE2_P1_LARGURA)
                mapa_fase1[y][x] = MAPA_FASE2_P1_INICIAL[y][x];
            else
                mapa_fase1[y][x] = 0;
        }
    }

    VDP_clearPlane(BG_B, TRUE);
    camera_x = 0;
    camera_y = 0;
    ultima_col_esq = -1;
    atualizarStreamMapa();

    agendarTrocaMusica(bgm_water);
    reposicionarJogadorFase2P1();
    iniciarInimigosFase2P1();
}

void iniciarFaseNaSubfase(u16 tile_base, u8 subfase_inicial)
{
    ind_tiles = tile_base;
    subfase_atual = 1;
    timer_transicao = 0;
    musica_agua_tocando = FALSE;
    proxima_musica = NULL;
    delay_musica = 0;
    largura_atual = 76;
    altura_atual = MAPA_ALTURA;

    XGM2_stop();
    PSG_reset();
    SYS_doVBlankProcess();
    SYS_doVBlankProcess();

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

    // Reserva 420 tiles na VRAM para os sprites (evita colisao com a fonte do sistema na anim 6)
    SPR_initEx(420);
    iniciarJogador();

    if (subfase_inicial == 2)
    {
        carregarSubfaseParte2();
    }
    else if (subfase_inicial == 3)
    {
        carregarSubfaseLakeFathomP1();
    }
    else
    {
        XGM2_play(musica_fase1);
        XGM2_setPSGVolume(75);
        XGM2_setFMVolume(100);

        camera_x = 0;
        camera_y = 0;
        ultima_col_esq = -1;
        atualizarStreamMapa();
        iniciarInimigos();
    }
}

void iniciarFase1(u16 tile_base)
{
    iniciarFaseNaSubfase(tile_base, 1);
}

void atualizarFase1(u16 botoes, u16 botoes_novos)
{
    if (delay_musica > 0)
    {
        delay_musica--;
        if (delay_musica == 0 && proxima_musica != NULL)
        {
            XGM2_play(proxima_musica);
            XGM2_setPSGVolume(75);
            XGM2_setFMVolume(100);
            proxima_musica = NULL;
        }
    }

    atualizarSfxFM();
    atualizarJogador(botoes, botoes_novos, camera_x, camera_y);

    if (obterJogadorFaseConcluida())
    {
        timer_transicao++;
        if (timer_transicao >= 90)
        {
            if (subfase_atual == 1)
            {
                carregarSubfaseParte2();
                return;
            }
            else if (subfase_atual == 2)
            {
                carregarSubfaseLakeFathomP1();
                return;
            }
        }
    }

    if (subfase_atual == 1)
    {
        bool na_agua_agora = obterJogadorNaAgua();
        if (na_agua_agora && !musica_agua_tocando)
        {
            musica_agua_tocando = TRUE;
            agendarTrocaMusica(bgm_water);
        }
        else if (!na_agua_agora && musica_agua_tocando)
        {
            musica_agua_tocando = FALSE;
            agendarTrocaMusica(musica_fase1);
        }
    }

    s16 jog_x = obterJogadorX();
    s16 jog_y = obterJogadorY();

    if (subfase_atual == 1)
    {
        s16 alvo_cam_y = jog_y - 96;
        if (alvo_cam_y > camera_y) camera_y = alvo_cam_y;

        s16 max_cam_y = (MAPA_ALTURA * 16) - 224;
        if (camera_y > max_cam_y) camera_y = max_cam_y;
        if (camera_y < 0) camera_y = 0;

        if (jog_y < 976)
        {
            camera_x = 0;
        }
        else
        {
            s16 alvo_cam_x = jog_x - 144;
            if (alvo_cam_x > camera_x) camera_x = alvo_cam_x;
        }
    }
    else
    {
        camera_y = 0;
        s16 alvo_cam_x = jog_x - 120;
        if (alvo_cam_x > camera_x) camera_x = alvo_cam_x;
    }

    s16 max_cam_x = (largura_atual * 16) - 320;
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
