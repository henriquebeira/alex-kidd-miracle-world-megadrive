#include "inimigos_interno.h"
#include "resources.h"

static Sprite* spr_tentaculo[MAX_GOMOS_TENTACULO];
static u8 fase_tentaculo = 0;

// Onda senoidal de 16 passos igual ao video original e a image_Wrg6GJ.png
static const s8 ONDA_TENT[16] = {
    0, 3, 6, 8, 9, 8, 6, 3, 0, -3, -6, -8, -9, -8, -6, -3
};

void iniciarSpritesTentaculo(void)
{
    fase_tentaculo = 0;
    for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
    {
        spr_tentaculo[g] = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        SPR_setAnim(spr_tentaculo[g], 7);
        SPR_setFrame(spr_tentaculo[g], 1);
    }
}

void limparSpritesTentaculo(void)
{
    for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
    {
        if (spr_tentaculo[g] != NULL)
        {
            SPR_releaseSprite(spr_tentaculo[g]);
            spr_tentaculo[g] = NULL;
        }
    }
}

void atualizarTentaculoPolvo(Inimigo inimigos[TOTAL_INIMIGOS], u16 anim_timer, s16 camera_x, s16 camera_y,
                             s16 punho_x1, s16 punho_x2, s16 punho_y1, s16 punho_y2, bool socando,
                             s16 corpo_x1, s16 corpo_x2, s16 corpo_y1, s16 corpo_y2,
                             bool* acertou_inimigo, bool* levou_dano)
{
    if (spr_tentaculo[0] == NULL) return;

    if ((anim_timer & 1) == 0)
        fase_tentaculo = (fase_tentaculo + 1) & 15;

    Inimigo* octo = NULL;
    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (inimigos[i].ativo && inimigos[i].tipo == INIMIGO_OCTOPUS && inimigos[i].gomos_tentaculo > 0)
        {
            s16 tx = inimigos[i].x - camera_x;
            if (tx > -100 && tx < 420)
            {
                octo = &inimigos[i];
                break;
            }
        }
    }

    if (octo == NULL)
    {
        for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
            SPR_setPosition(spr_tentaculo[g], -32, -32);
        return;
    }

    s16 base_x = octo->x - 4;
    s16 base_y = octo->y + 4;
    bool destruiu_gomo_neste_frame = FALSE;

    // Elevacao geral do braco (chicoteia entre elevado como image_Wrg6GJ.png e abaixado)
    s8 elevacao_geral = ONDA_TENT[fase_tentaculo];

    for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
    {
        if (g >= octo->gomos_tentaculo)
        {
            SPR_setPosition(spr_tentaculo[g], -32, -32);
            continue;
        }

        u8 idx_onda = (fase_tentaculo + (g * 2)) & 15;
        s16 gx = base_x - (g * 8);
        s16 gy = base_y - (g * 3) + ((elevacao_geral * (g + 1)) >> 2) + (ONDA_TENT[idx_onda] >> 1);

        s16 tx = gx - camera_x;
        s16 ty = gy - camera_y;

        if (tx > -16 && tx < 328 && ty > -16 && ty < 232)
        {
            SPR_setPosition(spr_tentaculo[g], tx, ty);

            if (socando && !destruiu_gomo_neste_frame && octo->timer_dano == 0 &&
                punho_x2 >= gx + 6 && punho_x1 <= gx + 17 &&
                punho_y2 >= gy + 6 && punho_y1 <= gy + 17)
            {
                destruiu_gomo_neste_frame = TRUE;
                octo->gomos_tentaculo--;
                octo->timer_dano = 10;
                *acertou_inimigo = TRUE;

                if (octo->gomos_tentaculo == 0)
                {
                    octo->ativo = FALSE;
                    SPR_setPosition(octo->spr, -32, -32);
                }
            }
            else if (corpo_x2 >= gx + 8 && corpo_x1 <= gx + 15 &&
                     corpo_y2 >= gy + 8 && corpo_y1 <= gy + 15)
            {
                *levou_dano = TRUE;
            }
        }
        else
        {
            SPR_setPosition(spr_tentaculo[g], -32, -32);
        }
    }
}
