#include <genesis.h>
#include "resources.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0;

    Sprite* alex = NULL;
    fix16 alex_x = FIX16(60);
    fix16 alex_y = FIX16(144);
    fix16 vel_x = FIX16(0);
    fix16 vel_y = FIX16(0);
    bool no_chao = TRUE;
    u16 timer_soco = 0;
    u16 anim_timer = 0;
    u16 anim_passo = 0;
    u16 botoes_anteriores = 0;

    const fix16 CHAO_Y = FIX16(144);
    const fix16 GRAVIDADE = FIX16(0.25);
    const fix16 FORCA_PULO = FIX16(-4.8);
    const fix16 VEL_MAX = FIX16(1.8);
    const fix16 ACELERACAO = FIX16(0.18);
    const fix16 ATRITO = FIX16(0.14);

    // Sequencia suave de corrida: Passo 1 -> Passo 2 -> Passo 3 -> Passo 2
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
                PAL_setColor(0, RGB24_TO_VDPCOLOR(0x0055FF)); // Azul ceu
                PAL_setColor(1, RGB24_TO_VDPCOLOR(0x00AA00)); // Verde grama
                PAL_setColor(2, RGB24_TO_VDPCOLOR(0xAA5500)); // Marrom terra

                VDP_fillTileMapRect(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, 1), 0, 22, 40, 1);
                VDP_fillTileMapRect(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, 2), 0, 23, 40, 7);

                SPR_init();
                PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
                alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
                SPR_setAnim(alex, 0);
            }
        }
        else if (estado_jogo == 1)
        {
            // Se apertar soco (toque unico no B)
            if ((botoes_novos & BUTTON_B) && timer_soco == 0)
            {
                timer_soco = 12;
                // Se estiver no chao, trava o movimento horizontal durante o soco
                if (no_chao)
                {
                    vel_x = FIX16(0);
                }
            }

            // Movimentacao horizontal (bloqueada no chao enquanto soca)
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
                    // Desaceleracao suave (inercia classica do Alex Kidd)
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

            // Limites da tela
            if (alex_x < FIX16(4)) { alex_x = FIX16(4); vel_x = FIX16(0); }
            if (alex_x > FIX16(284)) { alex_x = FIX16(284); vel_x = FIX16(0); }

            // Pulo (toque unico no C ou A)
            if ((botoes_novos & (BUTTON_C | BUTTON_A)) && no_chao)
            {
                vel_y = FORCA_PULO;
                no_chao = FALSE;
            }

            // Gravidade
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

            // Controle de animacao
            if (timer_soco > 0)
            {
                timer_soco--;
                SPR_setFrame(alex, 5); // Quadro 5: Soco
            }
            else if (!no_chao)
            {
                SPR_setFrame(alex, 4); // Quadro 4: Pulando
            }
            else if (vel_x != FIX16(0))
            {
                anim_timer++;
                if (anim_timer >= 6) // Troca o passo a cada 6 frames (10 FPS de animacao)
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
                SPR_setFrame(alex, 0); // Quadro 0: Parado
            }

            SPR_setPosition(alex, fix16ToInt(alex_x), fix16ToInt(alex_y));
            SPR_update();
        }

        SYS_doVBlankProcess();
    }

    return 0;
}
