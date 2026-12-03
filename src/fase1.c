#include "fase1.h"
#include "resources.h"

static u16 ind_tiles = 0;
static Sprite* alex = NULL;
static fix16 alex_x = FIX16(48);
static fix16 alex_y = FIX16(128);
static fix16 vel_x = FIX16(0);
static fix16 vel_y = FIX16(0);
static bool no_chao = TRUE;
static bool olhando_esquerda = FALSE;
static u16 timer_soco = 0;
static u16 timer_segurando_pulo = 0;
static bool pulo_longo_ativado = FALSE;
static u16 anim_timer = 0;
static u16 anim_passo = 0;

// Sintetizador exclusivo no Canal FM 0 (Porta 0, Canal 0 - nunca usado pelo XGM2 PSG/PCM)
static u16 sfx_duracao_total = 0;
static u16 sfx_tempo_atual = 0;
static u16 sfx_fnum_inicio = 0;
static u16 sfx_fnum_fim = 0;
static u8 sfx_bloco_oitava = 4;

static u16 estado_bloco = 0;
static u16 dinheiro = 0;
static char texto_hud[32];

static const fix16 CHAO_Y = FIX16(128);
static const fix16 GRAVIDADE = FIX16(0.28);
static const fix16 FORCA_PULO_CURTO = FIX16(-3.8);
static const fix16 FORCA_PULO_LONGO = FIX16(-5.4);
static const fix16 VEL_MAX = FIX16(2.2);
static const fix16 ACELERACAO = FIX16(0.24);
static const fix16 ATRITO = FIX16(0.18);
static const u8 CICLO_CORRIDA[4] = { 1, 2, 3, 2 };

static void configurarCanalFMPulo(void)
{
    Z80_requestBus(TRUE);
    YM2612_writeReg(0, 0x22, 0x00); // LFO desligado
    YM2612_writeReg(0, 0xB0, 0x07); // Canal 0: Algoritmo 7 (4 operadores somados em paralelo = volume maximo)
    YM2612_writeReg(0, 0xB4, 0xC0); // Canal 0: Saida estereo L+R

    // Configura os 4 operadores do Canal 0 (0x30, 0x34, 0x38, 0x3C) com volume 0x00 (100% maximo)
    for (u8 op = 0; op < 4; op++)
    {
        u8 off = op * 4;
        YM2612_writeReg(0, 0x30 + off, 0x01); // Multiplicador 1x
        YM2612_writeReg(0, 0x40 + off, 0x00); // Total Level 0x00 = Volume Maximo Absoluto
        YM2612_writeReg(0, 0x50 + off, 0x1F); // Attack instantaneo
        YM2612_writeReg(0, 0x60 + off, 0x00); // Decay 0 (mantem volume cheio)
        YM2612_writeReg(0, 0x70 + off, 0x00); // Sustain 0 (nivel maximo)
        YM2612_writeReg(0, 0x80 + off, 0x0F); // Release rapido
    }
    Z80_releaseBus();
}

static void iniciarSlideFM(u16 fnum_ini, u16 fnum_fim, u8 oitava, u16 frames)
{
    sfx_fnum_inicio = fnum_ini;
    sfx_fnum_fim = fnum_fim;
    sfx_bloco_oitava = oitava & 7;
    sfx_duracao_total = frames;
    sfx_tempo_atual = 0;

    u8 byte_alto = (sfx_bloco_oitava << 3) | ((fnum_ini >> 8) & 0x07);
    u8 byte_baixo = fnum_ini & 0xFF;

    Z80_requestBus(TRUE);
    YM2612_writeReg(0, 0x28, 0x00);       // Key Off canal 0
    YM2612_writeReg(0, 0xA4, byte_alto);  // Frequencia inicial (sempre A4 antes de A0!)
    YM2612_writeReg(0, 0xA0, byte_baixo);
    YM2612_writeReg(0, 0x28, 0xF0);       // Key On nos 4 operadores do canal 0
    Z80_releaseBus();
}

static void atualizarSlideFM(void)
{
    if (sfx_duracao_total == 0) return;

    if (sfx_tempo_atual >= sfx_duracao_total)
    {
        Z80_requestBus(TRUE);
        YM2612_writeReg(0, 0x28, 0x00); // Key Off canal 0
        Z80_releaseBus();
        sfx_duracao_total = 0;
        return;
    }

    s32 diff = (s32)sfx_fnum_fim - (s32)sfx_fnum_inicio;
    u16 fnum = (u16)((s32)sfx_fnum_inicio + (diff * sfx_tempo_atual) / sfx_duracao_total);

    u8 byte_alto = (sfx_bloco_oitava << 3) | ((fnum >> 8) & 0x07);
    u8 byte_baixo = fnum & 0xFF;

    Z80_requestBus(TRUE);
    YM2612_writeReg(0, 0xA4, byte_alto);
    YM2612_writeReg(0, 0xA0, byte_baixo);
    Z80_releaseBus();

    sfx_tempo_atual++;
}

static void desenharBloco16(u16 bloco_id, u16 bx, u16 by)
{
    u16 t = ind_tiles + (bloco_id * 4);
    u16 tx = bx * 2;
    u16 ty = by * 2;
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t),     tx,     ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 1), tx + 1, ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 2), tx,     ty + 1);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 3), tx + 1, ty + 1);
}

void iniciarFase1(u16 tile_base)
{
    ind_tiles = tile_base;

    XGM2_stop();
    PSG_reset();
    SYS_doVBlankProcess();
    SYS_doVBlankProcess();

    XGM2_play(musica_fase1);
    XGM2_setPSGVolume(65);
    XGM2_setFMVolume(100);

    configurarCanalFMPulo();

    VDP_clearPlane(BG_B, TRUE);
    PAL_setPalette(PAL0, pal_fase1.data, DMA);
    VDP_loadTileSet(&ts_fase1, ind_tiles, DMA);

    desenharBloco16(4, 3, 2);
    desenharBloco16(4, 4, 2);
    desenharBloco16(4, 14, 3);
    desenharBloco16(4, 15, 3);

    for (u16 bx = 0; bx < 20; bx++)
    {
        desenharBloco16(1, bx, 10);
        desenharBloco16(2, bx, 11);
        desenharBloco16(2, bx, 12);
        desenharBloco16(2, bx, 13);
        desenharBloco16(2, bx, 14);
    }

    desenharBloco16(3, 14, 9);

    sprintf(texto_hud, "MONEY: $%04d", dinheiro);
    VDP_drawText(texto_hud, 2, 1);

    SPR_init();
    PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
    alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
    SPR_setAnim(alex, 0);
}

void atualizarFase1(u16 botoes, u16 botoes_novos)
{
    atualizarSlideFM();

    if ((botoes_novos & BUTTON_B) && timer_soco == 0)
    {
        timer_soco = 12;
        if (no_chao) vel_x = FIX16(0);

        s16 ax = fix16ToInt(alex_x);
        s16 ay = fix16ToInt(alex_y);
        bool acertou_bloco = FALSE;
        if (estado_bloco == 0 && ay >= 116 && ay <= 134)
        {
            if (!olhando_esquerda && ax >= 198 && ax <= 222) acertou_bloco = TRUE;
            if (olhando_esquerda && ax >= 226 && ax <= 250) acertou_bloco = TRUE;
        }

        if (acertou_bloco)
        {
            estado_bloco = 1;
            XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
            desenharBloco16(5, 14, 9);
        }
        else
        {
            XGM2_playPCM(sfx_soco, sizeof(sfx_soco), SOUND_PCM_CH1);
        }
    }

    if (timer_soco > 0 && no_chao)
    {
        vel_x = FIX16(0);
    }
    else
    {
        if (botoes & BUTTON_LEFT)
        {
            vel_x -= ACELERACAO;
            if (vel_x < -VEL_MAX) vel_x = -VEL_MAX;
            olhando_esquerda = TRUE;
            SPR_setHFlip(alex, TRUE);
        }
        else if (botoes & BUTTON_RIGHT)
        {
            vel_x += ACELERACAO;
            if (vel_x > VEL_MAX) vel_x = VEL_MAX;
            olhando_esquerda = FALSE;
            SPR_setHFlip(alex, FALSE);
        }
        else
        {
            if (vel_x > FIX16(0))
            {
                vel_x -= ATRITO;
                if (vel_x < FIX16(0)) vel_x = FIX16(0);
            }
            else if (vel_x < FIX16(0))
            {
                vel_x += ATRITO;
                if (vel_x > FIX16(0)) vel_x = FIX16(0);
            }
        }
    }

    alex_x += vel_x;

    s16 ax_atual = fix16ToInt(alex_x);
    s16 ay_atual = fix16ToInt(alex_y);
    if (estado_bloco == 0 && ay_atual > 114)
    {
        if (ax_atual > 202 && ax_atual < 220 && vel_x > FIX16(0))
        {
            alex_x = FIX16(202);
            vel_x = FIX16(0);
        }
        else if (ax_atual < 236 && ax_atual > 220 && vel_x < FIX16(0))
        {
            alex_x = FIX16(236);
            vel_x = FIX16(0);
        }
    }

    if (estado_bloco == 1 && ax_atual >= 206 && ax_atual <= 236 && ay_atual >= 116)
    {
        estado_bloco = 2;
        desenharBloco16(0, 14, 9);
        dinheiro += 20;
        sprintf(texto_hud, "MONEY: $%04d", dinheiro);
        VDP_drawText(texto_hud, 2, 1);

        iniciarSlideFM(900, 1400, 5, 8);
    }

    if (alex_x < FIX16(4)) { alex_x = FIX16(4); vel_x = FIX16(0); }
    if (alex_x > FIX16(284)) { alex_x = FIX16(284); vel_x = FIX16(0); }

    if ((botoes_novos & (BUTTON_C | BUTTON_A)) && no_chao)
    {
        vel_y = FORCA_PULO_CURTO;
        no_chao = FALSE;
        timer_segurando_pulo = 1;
        pulo_longo_ativado = FALSE;

        iniciarSlideFM(620, 980, 4, 7);
    }
    else if (!no_chao && !pulo_longo_ativado && timer_segurando_pulo > 0)
    {
        if (botoes & (BUTTON_C | BUTTON_A))
        {
            timer_segurando_pulo++;
            if (timer_segurando_pulo >= 6)
            {
                pulo_longo_ativado = TRUE;
                vel_y = FORCA_PULO_LONGO;

                iniciarSlideFM(980, 1650, 4, 12);
            }
        }
        else
        {
            timer_segurando_pulo = 0;
        }
    }

    if (!no_chao)
    {
        alex_y += vel_y;
        vel_y += GRAVIDADE;

        s16 ax_pulo = fix16ToInt(alex_x);
        if (estado_bloco == 0 && vel_y > FIX16(0) && ax_pulo >= 205 && ax_pulo <= 233 && alex_y >= FIX16(112) && alex_y <= FIX16(122))
        {
            alex_y = FIX16(112);
            vel_y = FIX16(0);
            no_chao = TRUE;
        }
        else if (alex_y >= CHAO_Y)
        {
            alex_y = CHAO_Y;
            vel_y = FIX16(0);
            no_chao = TRUE;
        }
    }
    else if (estado_bloco == 0 && alex_y == FIX16(112))
    {
        s16 ax_cima = fix16ToInt(alex_x);
        if (ax_cima < 205 || ax_cima > 233)
        {
            no_chao = FALSE;
        }
    }

    if (timer_soco > 0)
    {
        timer_soco--;
        SPR_setFrame(alex, 5);
    }
    else if (!no_chao)
    {
        SPR_setFrame(alex, 4);
    }
    else if (vel_x != FIX16(0))
    {
        anim_timer++;
        if (anim_timer >= 4)
        {
            anim_timer = 0;
            anim_passo = (anim_passo + 1) & 3;
        }
        SPR_setFrame(alex, CICLO_CORRIDA[anim_passo]);
    }
    else
    {
        anim_timer = 0;
        anim_passo = 0;
        SPR_setFrame(alex, 0);
    }

    SPR_setPosition(alex, fix16ToInt(alex_x), fix16ToInt(alex_y));
    SPR_update();
}
