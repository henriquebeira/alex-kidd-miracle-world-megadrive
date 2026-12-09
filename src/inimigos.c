#include "inimigos_interno.h"
#include "resources.h"

#define MAX_GOMOS_TENTACULO 8

static Inimigo inimigos[TOTAL_INIMIGOS];
static BolhaMerman bolhas[MAX_BOLHAS];
static Sprite* spr_tentaculo[MAX_GOMOS_TENTACULO];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 1180;
static s16 bolinho_y = 1072;
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;
static u8 angulo_tentaculo = 0;

// Tabela de seno/cosseno de 16 direcoes (raio = 64 px) para girar o tentaculo do polvo
static const s8 COS_16[16] = { 64, 59, 45, 24, 0, -24, -45, -59, -64, -59, -45, -24, 0, 24, 45, 59 };
static const s8 SEN_16[16] = { 0, 24, 45, 59, 64, 59, 45, 24, 0, -24, -45, -59, -64, -59, -45, -24 };

static void limparSpritesInimigos(void)
{
    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (inimigos[i].spr != NULL)
        {
            SPR_releaseSprite(inimigos[i].spr);
            inimigos[i].spr = NULL;
        }
        inimigos[i].ativo = FALSE;
    }
    for (u8 b = 0; b < MAX_BOLHAS; b++)
    {
        if (bolhas[b].spr != NULL)
        {
            SPR_releaseSprite(bolhas[b].spr);
            bolhas[b].spr = NULL;
        }
        bolhas[b].ativa = FALSE;
    }
    for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
    {
        if (spr_tentaculo[g] != NULL)
        {
            SPR_releaseSprite(spr_tentaculo[g]);
            spr_tentaculo[g] = NULL;
        }
    }
    if (spr_bolinho != NULL)
    {
        SPR_releaseSprite(spr_bolinho);
        spr_bolinho = NULL;
    }
}

static void carregarListaInimigos(const s16 configs[TOTAL_INIMIGOS][5], bool habilitar_ataque_merman, bool habilitar_tentaculo, s16 onigiri_x, s16 onigiri_y)
{
    limparSpritesInimigos();
    PAL_setPalette(PAL2, spr_inimigos.palette->data, DMA);

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        inimigos[i].tipo = (u8)configs[i][0];
        inimigos[i].hp = (inimigos[i].tipo == INIMIGO_POLVO || inimigos[i].tipo == INIMIGO_OCTOPUS) ? 3 : 1;
        inimigos[i].timer_dano = 0;
        inimigos[i].timer_ataque = habilitar_ataque_merman ? 45 : 9999;
        inimigos[i].fase_onda = (i * 3) & 15;
        inimigos[i].x = configs[i][1];
        inimigos[i].y = configs[i][2];
        inimigos[i].y_base = configs[i][2];
        inimigos[i].lim_min = configs[i][3];
        inimigos[i].lim_max = configs[i][4];
        inimigos[i].dir = (i % 2 == 0) ? 1 : -1;
        inimigos[i].ativo = TRUE;
        inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
        u8 anim_ini = (inimigos[i].tipo >= INIMIGO_OCTOPUS) ? 7 : inimigos[i].tipo;
        SPR_setAnim(inimigos[i].spr, anim_ini);
        SPR_setFrame(inimigos[i].spr, (inimigos[i].tipo == INIMIGO_SEAHORSE) ? 2 : 0);
    }

    if (habilitar_ataque_merman)
    {
        for (u8 b = 0; b < MAX_BOLHAS; b++)
        {
            bolhas[b].ativa = FALSE;
            bolhas[b].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(bolhas[b].spr, INIMIGO_POLVO);
            SPR_setFrame(bolhas[b].spr, 2);
        }
    }

    if (habilitar_tentaculo)
    {
        for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
        {
            spr_tentaculo[g] = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(spr_tentaculo[g], 6);
            SPR_setFrame(spr_tentaculo[g], 2);
        }
    }

    bolinho_x = onigiri_x;
    bolinho_y = onigiri_y;
    bolinho_ativo = TRUE;
    spr_bolinho = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
    SPR_setAnim(spr_bolinho, 0);
    SPR_setFrame(spr_bolinho, 2);
}

void iniciarInimigos(void)
{
    carregarListaInimigos(CONFIGS_INIMIGOS_P1, TRUE, FALSE, 1180, 1072);
}

void iniciarInimigosParte2(void)
{
    carregarListaInimigos(CONFIGS_INIMIGOS_P2, FALSE, FALSE, 2512, 160);
}

void iniciarInimigosFase2P1(void)
{
    carregarListaInimigos(CONFIGS_INIMIGOS_F2_P1, FALSE, TRUE, 1536, 120);
}

static void atualizarTentaculoPolvo(s16 camera_x, s16 camera_y, s16 corpo_x1, s16 corpo_x2, s16 corpo_y1, s16 corpo_y2, bool* levou_dano)
{
    if (spr_tentaculo[0] == NULL) return;

    if ((anim_timer & 3) == 0)
        angulo_tentaculo = (angulo_tentaculo + 1) & 15;

    // Encontra o polvo ativo mais proximo da camera
    s16 octo_x = -999, octo_y = -999;
    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (inimigos[i].ativo && inimigos[i].tipo == INIMIGO_OCTOPUS)
        {
            s16 tx = inimigos[i].x - camera_x;
            if (tx > -80 && tx < 400)
            {
                octo_x = inimigos[i].x;
                octo_y = inimigos[i].y + 8;
                break;
            }
        }
    }

    if (octo_x == -999)
    {
        for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
            SPR_setPosition(spr_tentaculo[g], -32, -32);
        return;
    }

    s16 cx = COS_16[angulo_tentaculo];
    s16 sy = SEN_16[angulo_tentaculo];

    for (u8 g = 0; g < MAX_GOMOS_TENTACULO; g++)
    {
        s16 dist = (g + 1) * 7;
        s16 gx = octo_x + ((cx * dist) >> 6);
        s16 gy = octo_y + ((sy * dist) >> 6);
        s16 tx = gx - camera_x;
        s16 ty = gy - camera_y;

        if (tx > -16 && tx < 328 && ty > -16 && ty < 232)
        {
            SPR_setPosition(spr_tentaculo[g], tx, ty);
            if (corpo_x2 >= gx + 8 && corpo_x1 <= gx + 15 &&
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

void atualizarInimigos(s16 camera_x, s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho)
{
    *acertou_inimigo = FALSE;
    *levou_dano = FALSE;
    *pegou_bolinho = FALSE;

    anim_timer++;
    if (anim_timer >= 8)
    {
        anim_timer = 0;
        anim_frame ^= 1;
    }

    s16 punho_x1 = olhando_esq ? (alex_x - 2) : (alex_x + 18);
    s16 punho_x2 = punho_x1 + 14;
    s16 punho_y1 = alex_y + 10;
    s16 punho_y2 = alex_y + 26;

    s16 corpo_x1 = alex_x + 8;
    s16 corpo_x2 = alex_x + 22;
    s16 corpo_y1 = alex_y + 10;
    s16 corpo_y2 = alex_y + 28;

    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (!inimigos[i].ativo) continue;

        if (inimigos[i].timer_dano > 0)
        {
            inimigos[i].timer_dano--;
            SPR_setVisibility(inimigos[i].spr, (inimigos[i].timer_dano & 2) ? HIDDEN : VISIBLE);
        }
        else
        {
            SPR_setVisibility(inimigos[i].spr, VISIBLE);
        }

        atualizarComportamentoInimigo(&inimigos[i], alex_x, anim_frame, anim_timer, bolhas);

        s16 tela_x = inimigos[i].x - camera_x;
        s16 tela_y = inimigos[i].y - camera_y;

        if (tela_x > -24 && tela_x < 328 && tela_y > -24 && tela_y < 232)
        {
            SPR_setPosition(inimigos[i].spr, tela_x, tela_y);
            s16 px1 = inimigos[i].x + 3, px2 = inimigos[i].x + 20;
            s16 py1 = inimigos[i].y + 4, py2 = inimigos[i].y + 20;

            if (socando && inimigos[i].timer_dano == 0 &&
                punho_x2 >= px1 && punho_x1 <= px2 && punho_y2 >= py1 && punho_y1 <= py2)
            {
                if (inimigos[i].hp > 1)
                {
                    inimigos[i].hp--;
                    inimigos[i].timer_dano = 24;
                    *acertou_inimigo = TRUE;
                }
                else
                {
                    inimigos[i].ativo = FALSE;
                    SPR_setPosition(inimigos[i].spr, -32, -32);
                    *acertou_inimigo = TRUE;
                }
            }
            else if (corpo_x2 >= px1 && corpo_x1 <= px2 && corpo_y2 >= py1 && corpo_y1 <= py2)
            {
                *levou_dano = TRUE;
            }
        }
        else
        {
            SPR_setPosition(inimigos[i].spr, -32, -32);
        }
    }

    atualizarTentaculoPolvo(camera_x, camera_y, corpo_x1, corpo_x2, corpo_y1, corpo_y2, levou_dano);
    atualizarBolhasMerman(bolhas, camera_x, camera_y, corpo_x1, corpo_x2, corpo_y1, corpo_y2, levou_dano);

    if (bolinho_ativo)
    {
        s16 bx_tela = bolinho_x - camera_x;
        s16 by_tela = bolinho_y - camera_y;
        if (bx_tela > -24 && bx_tela < 328 && by_tela > -24 && by_tela < 232)
        {
            SPR_setPosition(spr_bolinho, bx_tela, by_tela);
            if (corpo_x2 >= bolinho_x + 4 && corpo_x1 <= bolinho_x + 20 &&
                corpo_y2 >= bolinho_y + 4 && corpo_y1 <= bolinho_y + 20)
            {
                bolinho_ativo = FALSE;
                SPR_setPosition(spr_bolinho, -32, -32);
                *pegou_bolinho = TRUE;
            }
        }
        else
        {
            SPR_setPosition(spr_bolinho, -32, -32);
        }
    }
}
