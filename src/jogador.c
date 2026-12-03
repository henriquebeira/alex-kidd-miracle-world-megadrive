#include "jogador.h"
#include "mapa_fase1.h"
#include "inimigos.h"
#include "sfx_fm.h"
#include "resources.h"

static Sprite* alex = NULL;
static fix16 alex_x = FIX16(36);
static fix16 alex_y = FIX16(48);
static fix16 vel_x = FIX16(0);
static fix16 vel_y = FIX16(0);
static bool no_chao = FALSE;
static bool olhando_esquerda = FALSE;
static u16 timer_soco = 0;
static u16 timer_invencivel = 0;
static u16 timer_segurando_pulo = 0;
static bool pulo_longo_ativado = FALSE;
static u16 anim_timer = 0;
static u16 anim_passo = 0;
static bool fase_concluida = FALSE;

static u16 dinheiro = 0;
static char texto_hud[32];

static const fix16 GRAVIDADE = FIX16(0.28);
static const fix16 FORCA_PULO_CURTO = FIX16(-3.8);
static const fix16 FORCA_PULO_LONGO = FIX16(-5.4);
static const fix16 VEL_MAX = FIX16(2.2);
static const fix16 ACELERACAO = FIX16(0.24);
static const fix16 ATRITO = FIX16(0.18);
static const u8 CICLO_CORRIDA[4] = { 1, 2, 3, 2 };

extern void atualizarBlocoNaVRAM(u16 bx, u16 by);

static bool blocoEhSolido(u8 id)
{
    return (id == 1 || id == 2 || id == 3 || id == 6);
}

static bool blocoEhQuebravel(u8 id)
{
    return (id == 3 || id == 6);
}

static void atualizarHUD(void)
{
    sprintf(texto_hud, "MONEY: $%04d", dinheiro);
    VDP_drawText(texto_hud, 2, 1);
}

void iniciarJogador(void)
{
    alex_x = FIX16(36);
    alex_y = FIX16(48);
    vel_x = FIX16(0);
    vel_y = FIX16(0);
    no_chao = FALSE;
    olhando_esquerda = FALSE;
    timer_soco = 0;
    timer_invencivel = 0;
    fase_concluida = FALSE;
    dinheiro = 0;

    atualizarHUD();

    PAL_setPalette(PAL1, spr_alex.palette->data, DMA);
    alex = SPR_addSprite(&spr_alex, fix16ToInt(alex_x), fix16ToInt(alex_y), TILE_ATTR(PAL1, FALSE, FALSE, FALSE));
    SPR_setAnim(alex, 0);
}

s16 obterJogadorY(void)
{
    return fix16ToInt(alex_y);
}

void atualizarPosicaoVisualJogador(s16 camera_y)
{
    SPR_setPosition(alex, fix16ToInt(alex_x), fix16ToInt(alex_y) - camera_y);
}

void atualizarJogador(u16 botoes, u16 botoes_novos, s16 camera_y)
{
    if (fase_concluida)
    {
        SPR_setFrame(alex, 0);
        return;
    }

    s16 ax = fix16ToInt(alex_x);
    s16 ay = fix16ToInt(alex_y);
    bool na_agua = (ay >= 950);

    // Soco + Quebra de blocos
    if ((botoes_novos & BUTTON_B) && timer_soco == 0)
    {
        timer_soco = 12;
        if (no_chao && !na_agua) vel_x = FIX16(0);

        s16 punho_x = olhando_esquerda ? (ax + 2) : (ax + 28);
        s16 punho_y = ay + 18;
        u16 bx = punho_x / 16;
        u16 by = punho_y / 16;

        if (bx < MAPA_LARGURA && by < MAPA_ALTURA && blocoEhQuebravel(mapa_fase1[by][bx]))
        {
            u8 tipo_antigo = mapa_fase1[by][bx];
            mapa_fase1[by][bx] = (tipo_antigo == 3) ? 5 : 0;
            atualizarBlocoNaVRAM(bx, by);
            XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
        }
        else
        {
            XGM2_playPCM(sfx_soco, sizeof(sfx_soco), SOUND_PCM_CH1);
        }
    }

    // Movimento horizontal
    if (timer_soco > 0 && no_chao && !na_agua)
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

    // Limites fisicos das bordas esquerda e direita da tela
    if (alex_x < FIX16(8)) { alex_x = FIX16(8); vel_x = FIX16(0); }
    if (alex_x > FIX16(280)) { alex_x = FIX16(280); vel_x = FIX16(0); }

    ax = fix16ToInt(alex_x);

    // Colisao horizontal com blocos solidos
    u16 by_topo = (ay + 8) / 16;
    u16 by_base = (ay + 29) / 16;
    if (vel_x > FIX16(0))
    {
        u16 bx_dir = (ax + 22) / 16;
        if (bx_dir < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_dir])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_dir]))))
        {
            alex_x = FIX16((bx_dir * 16) - 23);
            vel_x = FIX16(0);
        }
    }
    else if (vel_x < FIX16(0))
    {
        u16 bx_esq = (ax + 8) / 16;
        if (bx_esq < MAPA_LARGURA && ((by_topo < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_topo][bx_esq])) ||
                                      (by_base < MAPA_ALTURA && blocoEhSolido(mapa_fase1[by_base][bx_esq]))))
        {
            alex_x = FIX16(((bx_esq + 1) * 16) - 8);
            vel_x = FIX16(0);
        }
    }

    // Pulo variavel ou nado
    if (na_agua)
    {
        if (botoes_novos & (BUTTON_C | BUTTON_A))
        {
            vel_y = FIX16(-2.4);
            tocarSfxPuloCurto();
        }
    }
    else
    {
        if ((botoes_novos & (BUTTON_C | BUTTON_A)) && no_chao)
        {
            vel_y = FORCA_PULO_CURTO;
            no_chao = FALSE;
            timer_segurando_pulo = 1;
            pulo_longo_ativado = FALSE;
            tocarSfxPuloCurto();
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
                    tocarSfxPuloLongo();
                }
            }
            else
            {
                timer_segurando_pulo = 0;
            }
        }
    }

    // Gravidade e colisao vertical (velocidade maxima limitada a 4.2 para nunca atravessar blocos)
    alex_y += vel_y;
    vel_y += na_agua ? FIX16(0.10) : GRAVIDADE;
    if (vel_y > FIX16(4.2)) vel_y = FIX16(4.2);

    // Limite superior para nao subir acima da camera
    if (alex_y < FIX16(camera_y + 16))
    {
        alex_y = FIX16(camera_y + 16);
        if (vel_y < FIX16(0)) vel_y = FIX16(0);
    }

    // Trava absoluta no fundo do lago (y = 1040)
    if (alex_y > FIX16(1040))
    {
        alex_y = FIX16(1040);
        vel_y = FIX16(0);
        no_chao = TRUE;
    }

    ax = fix16ToInt(alex_x);
    ay = fix16ToInt(alex_y);
    u16 bx_pes_esq = (ax + 9) / 16;
    u16 bx_pes_dir = (ax + 21) / 16;

    if (vel_y >= FIX16(0))
    {
        u16 by_pes = (ay + 32) / 16;
        if (by_pes < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_pes][bx_pes_dir]))))
        {
            alex_y = FIX16((by_pes * 16) - 32);
            vel_y = FIX16(0);
            no_chao = TRUE;
        }
        else
        {
            no_chao = FALSE;
        }
    }
    else
    {
        u16 by_cabeca = (ay + 6) / 16;
        if (by_cabeca < MAPA_ALTURA &&
           ((bx_pes_esq < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_esq])) ||
            (bx_pes_dir < MAPA_LARGURA && blocoEhSolido(mapa_fase1[by_cabeca][bx_pes_dir]))))
        {
            alex_y = FIX16(((by_cabeca + 1) * 16) - 6);
            vel_y = FIX16(0);
        }
    }

    // Coleta de sacos de dinheiro
    ax = fix16ToInt(alex_x);
    ay = fix16ToInt(alex_y);
    u16 bx_centro = (ax + 15) / 16;
    u16 by_centro = (ay + 20) / 16;
    if (bx_centro < MAPA_LARGURA && by_centro < MAPA_ALTURA && mapa_fase1[by_centro][bx_centro] == 5)
    {
        mapa_fase1[by_centro][bx_centro] = 0;
        atualizarBlocoNaVRAM(bx_centro, by_centro);
        dinheiro += 20;
        atualizarHUD();
        tocarSfxDinheiro();
    }

    // Atualiza inimigos e verifica interacoes
    bool acertou_inimigo = FALSE, levou_dano = FALSE, pegou_bolinho = FALSE;
    atualizarInimigos(camera_y, ax, ay, (timer_soco > 0), olhando_esquerda,
                      &acertou_inimigo, &levou_dano, &pegou_bolinho);

    if (acertou_inimigo)
    {
        XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
        dinheiro += 10;
        atualizarHUD();
    }
    else if (levou_dano && timer_invencivel == 0)
    {
        timer_invencivel = 60;
        vel_y = FIX16(-3.2);
        no_chao = FALSE;
        tocarSfxPuloCurto();
    }

    if (pegou_bolinho)
    {
        fase_concluida = TRUE;
        tocarSfxDinheiro();
        VDP_drawText("FASE 1 CONCLUIDA!", 11, 12);
    }

    if (timer_invencivel > 0)
    {
        timer_invencivel--;
        SPR_setVisibility(alex, (timer_invencivel & 2) ? HIDDEN : VISIBLE);
    }
    else
    {
        SPR_setVisibility(alex, VISIBLE);
    }

    // Animacao do sprite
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
}
