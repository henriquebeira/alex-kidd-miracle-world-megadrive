#include <genesis.h>
#include "resources.h"

int main(bool hardReset)
{
    u16 ind = TILE_USER_INDEX;
    u16 estado_jogo = 0; // 0 = Tela de Titulo, 1 = Fase 1

    // Variaveis de fisica do Alex Kidd
    Sprite* alex = NULL;
    fix16 alex_x = FIX16(60);
    fix16 alex_y = FIX16(152);
    fix16 vel_y = FIX16(0);
    bool no_chao = TRUE;
    u16 timer_soco = 0;

    const fix16 CHAO_Y = FIX16(152);
    const fix16 GRAVIDADE = FIX16(0.25);
    const fix16 FORCA_PULO = FIX16(-4.8);
    const fix16 VEL_ANDAR = FIX16(1.6);

    VDP_setScreenWidth320();

    // Carrega Tela de Titulo
    PAL_setPalette(PAL0, img_titulo.palette->data, DMA);
    VDP_drawImageEx(BG_B, &img_titulo, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, ind), 0, 0, FALSE, TRUE);
    XGM2_play(musica_titulo);

    while(TRUE)
    {
        u16 botoes = JOY_readJoypad(JOY_1);

        if (estado_jogo == 0)
        {
            if (botoes & BUTTON_START)
            {
                estado_jogo = 1;

                // Troca para musica da Fase 1
                XGM2_stop();
                XGM2_play(musica_fase1);

                // Limpa tela e cria ceu azul + chao verde/marrom
                VDP_clearPlane(BG_B, TRUE);
                PAL_setColor(0, RGB24_TO_VDPCOLOR(0x0055FF)); // Azul ceu
                PAL_setColor(1, RGB24_TO_VDPCOLOR(0x00AA00)); // Verde grama
                PAL_setColor(2, RGB24_TO_VDPCOLOR(0xAA5500)); // Marrom terra

                // Preenche o chao na parte inferior (linhas 22 a 27)
                VDP_fillTileMapRect(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, 1), 0, 22, 40, 1);
                VDP_fillTileMapRect(BG_B, TILE_ATTR_FULL(PAL0, FALSE, FALSE, FALSE, 2), 0, 23, 40, 5);

                // Inicializa motor de sprites e cria o Alex Kidd na Paleta 1
                SPR_init();
                PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
                alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
            }
        }
        else if (estado_jogo == 1)
        {
            bool movendo = FALSE;

            // Movimento Horizontal
            if (botoes & BUTTON_LEFT)
            {
                alex_x -= VEL_ANDAR;
                SPR_setHFlip(alex, TRUE); // Vira para esquerda
                movendo = TRUE;
            }
            else if (botoes & BUTTON_RIGHT)
            {
                alex_x += VEL_ANDAR;
                SPR_setHFlip(alex, FALSE); // Vira para direita
                movendo = TRUE;
            }

            // Limites da tela
            if (alex_x < FIX16(8)) alex_x = FIX16(8);
            if (alex_x > FIX16(296)) alex_x = FIX16(296);

            // Pulo (Botao C ou A)
            if ((botoes & (BUTTON_C | BUTTON_A)) && no_chao)
            {
                vel_y = FORCA_PULO;
                no_chao = FALSE;
            }

            // Soco (Botao B)
            if ((botoes & BUTTON_B) && timer_soco == 0)
            {
                timer_soco = 12; // Dura 12 quadros
            }

            // Aplica gravidade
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

            // Controle dos quadros de animacao
            if (timer_soco > 0)
            {
                timer_soco--;
                SPR_setFrame(alex, 3); // Quadro de soco
            }
            else if (!no_chao)
            {
                SPR_setFrame(alex, 3); // Quadro de pulo
            }
            else if (movendo)
            {
                // Alterna entre quadros 1 e 2 enquanto anda
                u16 passo = (fix16ToInt(alex_x) >> 3) & 1;
                SPR_setFrame(alex, 1 + passo);
            }
            else
            {
                SPR_setFrame(alex, 0); // Parado
            }

            // Atualiza posicao do sprite na tela
            SPR_setPosition(alex, fix16ToInt(alex_x), fix16ToInt(alex_y));
            SPR_update();
        }

        SYS_doVBlankProcess();
    }

    return 0;
}
