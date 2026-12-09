#include "inimigos_interno.h"
#include "resources.h"

static Inimigo inimigos[TOTAL_INIMIGOS];
static BolhaMerman bolhas[MAX_BOLHAS];
static Sprite* spr_bolinho = NULL;
static s16 bolinho_x = 1180;
static s16 bolinho_y = 1072;
static bool bolinho_ativo = TRUE;
static u16 anim_timer = 0;
static u8 anim_frame = 0;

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
    limparSpritesTentaculo();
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
        inimigos[i].hp = (inimigos[i].tipo == INIMIGO_POLVO) ? 3 : 1;
        inimigos[i].gomos_tentaculo = (inimigos[i].tipo == INIMIGO_OCTOPUS) ? MAX_GOMOS_TENTACULO : 0;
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

        if (inimigos[i].tipo == INIMIGO_OCTOPUS)
        {
            inimigos[i].spr = SPR_addSprite(&spr_octopus, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(inimigos[i].spr, 0);
            SPR_setFrame(inimigos[i].spr, 0);
        }
        else if (inimigos[i].tipo == INIMIGO_SEAHORSE)
        {
            inimigos[i].spr = SPR_addSprite(&spr_seahorse, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(inimigos[i].spr, 0);
            SPR_setFrame(inimigos[i].spr, 0);
        }
        else if (inimigos[i].tipo == INIMIGO_GOOSEKA)
        {
            inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(inimigos[i].spr, 3);
            SPR_setFrame(inimigos[i].spr, 2);
        }
        else
        {
            inimigos[i].spr = SPR_addSprite(&spr_inimigos, -32, -32, TILE_ATTR(PAL2, FALSE, FALSE, FALSE));
            SPR_setAnim(inimigos[i].spr, inimigos[i].tipo);
            SPR_setFrame(inimigos[i].spr, 0);
        }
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
        iniciarSpritesTentaculo();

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

bool verificarColisaoVasoSolido(s16 x1, s16 y1, s16 x2, s16 y2, s16* vaso_topo_y)
{
    for (u8 i = 0; i < TOTAL_INIMIGOS; i++)
    {
        if (!inimigos[i].ativo) continue;
        if (inimigos[i].tipo != INIMIGO_VASO_VAZIO && inimigos[i].tipo != INIMIGO_OCTOPUS) continue;

        s16 vx1 = inimigos[i].x + 2;
        s16 vx2 = inimigos[i].x + 21;
        s16 vy1 = inimigos[i].y + 16;
        s16 vy2 = inimigos[i].y + 31;

        if (x2 >= vx1 && x1 <= vx2 && y2 >= vy1 && y1 <= vy2)
        {
            if (vaso_topo_y != NULL) *vaso_topo_y = vy1;
            return TRUE;
        }
    }
    return FALSE;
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
            if (inimigos[i].tipo != INIMIGO_OCTOPUS && inimigos[i].tipo != INIMIGO_VASO_VAZIO)
                SPR_setVisibility(inimigos[i].spr, (inimigos[i].timer_dano & 2) ? HIDDEN : VISIBLE);
            else
                SPR_setVisibility(inimigos[i].spr, VISIBLE);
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

            if (inimigos[i].tipo == INIMIGO_VASO_VAZIO) continue;

            s16 px1 = inimigos[i].x + 3, px2 = inimigos[i].x + 20;
            s16 py1 = inimigos[i].y + 4, py2 = inimigos[i].y + 20;

            // O Polvo no pote (INIMIGO_OCTOPUS) so morre ao destruir todas as bolinhas do tentaculo
            if (inimigos[i].tipo != INIMIGO_OCTOPUS &&
                socando && inimigos[i].timer_dano == 0 &&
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

    atualizarTentaculoPolvo(inimigos, anim_timer, camera_x, camera_y,
                            punho_x1, punho_x2, punho_y1, punho_y2, socando,
                            corpo_x1, corpo_x2, corpo_y1, corpo_y2, acertou_inimigo, levou_dano);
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
