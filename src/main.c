#include <genesis.h>
#include "resources.h"

// Funcao auxiliar para desenhar um bloco 16x16 (2x2 tiles) do tileset da Fase 1
void desenharBloco16(u16 tile_base, u16 bloco_id, u16 bx, u16 by)
{
    u16 t = tile_base + (bloco_id * 2);
    u16 tx = bx * 2;
    u16 ty = by * 2;
    // Cada bloco 16x16 na tira de 80x16 (10 tiles de largura) ocupa 2 tiles em cima e 2 embaixo
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t),      tx,     ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 1),  tx + 1, ty);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 10), tx,     ty + 1);
    VDP_setTileMapXY(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, t + 11), tx + 1, ty + 1);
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
    u16 timer_soco = 0;
    u16 anim_timer = 0;
    u16 anim_passo = 0;
    u16 botoes_anteriores = 0;

    // Fisica calibrada pelo jogo original
    const fix16 CHAO_Y = FIX16(128);
    const fix16 GRAVIDADE = FIX16(0.28);
    const fix16 FORCA_PULO = FIX16(-5.6);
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

                VDP_clearPlane(BG_B, TRUE);
                PAL_setPalette(PAL0, img_tiles_f1.palette->data, DMA);
                VDP_loadTileSet(img_tiles_f1.tileset, ind, DMA);

                // Desenha nuvens no ceu
                desenharBloco16(ind, 4, 3, 2);
                desenharBloco16(ind, 4, 4, 2);
                desenharBloco16(ind, 4, 14, 3);
                desenharBloco16(ind, 4, 15, 3);

                // Desenha o chao de grama (linha 10 de blocos = y 160) e pedras ate o fim
                for (u16 bx = 0; bx < 20; bx++)
                {
                    desenharBloco16(ind, 1, bx, 10);
                    desenharBloco16(ind, 2, bx, 11);
                    desenharBloco16(ind, 2, bx, 12);
                    desenharBloco16(ind, 2, bx, 13);
                }

                // Desenha blocos de estrela decorativos na tela como no inicio da Fase 1
                desenharBloco16(ind, 3, 14, 9);

                SPR_init();
                PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
                alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
                SPR_setAnim(alex, 0);
            }
        }
        else if (estado_jogo == 1)
        {
            if ((botoes_novos & BUTTON_B) && timer_soco == 0)
            {
                timer_soco = 12;
                if (no_chao) vel_x = FIX16(0);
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
                    SPR_setHFlip(alex, TRUE);
                }
                else if (botoes & BUTTON_RIGHT)
                {
                    vel_x += ACELERACAO;
                    if (vel_x > VEL_MAX) vel_x = VEL_MAX;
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

            if (alex_x < FIX16(4)) { alex_x = FIX16(4); vel_x = FIX16(0); }
            if (alex_x > FIX16(284)) { alex_x = FIX16(284); vel_x = FIX16(0); }

            if ((botoes_novos & (BUTTON_C | BUTTON_A)) && no_chao)
            {
                vel_y = FORCA_PULO;
                no_chao = FALSE;
            }

            if (!no_chao)
            {
                alex_y += vel_y;
                vel_y += GRAVIDADE;

                if (alex_y >= CHAO_Y)
                {
                    alex_y = CHAO_Y;
                    vel_y = FIX16(0);
                    no_chao = TRUE;
                }
            }

            // Ritmo de animacao fiel ao jogo original (troca a cada 4 frames)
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
