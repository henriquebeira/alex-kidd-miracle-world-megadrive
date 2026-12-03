#include <genesis.h>
#include "resources.h"

void desenharBloco16(u16 tile_base, u16 bloco_id, u16 bx, u16 by)
{
    u16 t = tile_base + (bloco_id * 4);
    u16 tx = bx * 2;
    u16 ty = by * 2;
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t),     tx,     ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 1), tx + 1, ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 2), tx,     ty + 1);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 3), tx + 1, ty + 1);
}

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0;

    Sprite* alex = NULL;
    fix16 alex_x = FIX16(48);
    fix16 alex_y = FIX16(128);
    fix16 vel_x = FIX16(0);
    fix16 vel_y = FIX16(0);
    bool no_chao = TRUE;
    bool olhando_esquerda = FALSE;
    u16 timer_soco = 0;
    u16 timer_segurando_pulo = 0;
    bool pulo_longo_ativado = FALSE;
    u16 anim_timer = 0;
    u16 anim_passo = 0;
    u16 botoes_anteriores = 0;

    u16 estado_bloco = 0;
    u16 dinheiro = 0;
    char texto_hud[32];

    const fix16 CHAO_Y = FIX16(128);
    const fix16 GRAVIDADE = FIX16(0.28);
    const fix16 FORCA_PULO_CURTO = FIX16(-3.8);
    const fix16 FORCA_PULO_LONGO = FIX16(-5.4);
    const fix16 VEL_MAX = FIX16(2.2);
    const fix16 ACELERACAO = FIX16(0.24);
    const fix16 ATRITO = FIX16(0.18);

    const u8 CICLO_CORRIDA[4] = { 1, 2, 3, 2 };

    VDP_setScreenWidth320();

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

                XGM2_stop();
                PSG_reset();
                SYS_doVBlankProcess();
                SYS_doVBlankProcess();

                XGM2_play(musica_fase1);
                XGM2_setMusicVolume(75);
                XGM2_setPCMVolume(100);

                VDP_clearPlane(BG_B, TRUE);
                PAL_setPalette(PAL0, pal_fase1.data, DMA);
                VDP_loadTileSet(&ts_fase1, ind, DMA);

                desenharBloco16(ind, 4, 3, 2);
                desenharBloco16(ind, 4, 4, 2);
                desenharBloco16(ind, 4, 14, 3);
                desenharBloco16(ind, 4, 15, 3);

                for (u16 bx = 0; bx < 20; bx++)
                {
                    desenharBloco16(ind, 1, bx, 10);
                    desenharBloco16(ind, 2, bx, 11);
                    desenharBloco16(ind, 2, bx, 12);
                    desenharBloco16(ind, 2, bx, 13);
                    desenharBloco16(ind, 2, bx, 14);
                }

                desenharBloco16(ind, 3, 14, 9);

                sprintf(texto_hud, "MONEY: $%04d", dinheiro);
                VDP_drawText(texto_hud, 2, 1);

                SPR_init();
                PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
                alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
                SPR_setAnim(alex, 0);
            }
        }
        else if (estado_jogo == 1)
        {
            // Soco + Quebra de bloco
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
                    desenharBloco16(ind, 5, 14, 9);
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
                desenharBloco16(ind, 0, 14, 9);
                dinheiro += 20;
                sprintf(texto_hud, "MONEY: $%04d", dinheiro);
                VDP_drawText(texto_hud, 2, 1);
                XGM2_playPCM(sfx_pulo_curto, sizeof(sfx_pulo_curto), SOUND_PCM_CH1);
            }

            if (alex_x < FIX16(4)) { alex_x = FIX16(4); vel_x = FIX16(0); }
            if (alex_x > FIX16(284)) { alex_x = FIX16(284); vel_x = FIX16(0); }

            // Pulo variavel: toque rapido = pulo curto; segurar botao = pulo longo
            if ((botoes_novos & (BUTTON_C | BUTTON_A)) && no_chao)
            {
                vel_y = FORCA_PULO_CURTO;
                no_chao = FALSE;
                timer_segurando_pulo = 1;
                pulo_longo_ativado = FALSE;
                XGM2_playPCM(sfx_pulo_curto, sizeof(sfx_pulo_curto), SOUND_PCM_CH1);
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
                        XGM2_playPCM(sfx_pulo_longo, sizeof(sfx_pulo_longo), SOUND_PCM_CH1);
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

        SYS_doVBlankProcess();
    }

    return 0;
}
