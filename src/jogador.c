#include "jogador.h"
#include "jogador_fisica.h"
#include "jogador_acoes.h"
#include "jogador_visual.h"
#include "shop.h"
#include "mapa_fase1.h"
#include "inimigos.h"
#include "sfx_fm.h"
#include "resources.h"

static EstadoJogador jog;
static u8 subfase_jogador = 1;

void definirSubfaseJogador(u8 subfase)
{
    subfase_jogador = subfase;
}

void iniciarJogador(void)
{
    jog.x = FIX32(36);
    jog.y = FIX32(48);
    jog.vel_x = FIX32(0);
    jog.vel_y = FIX32(0);
    jog.no_chao = FALSE;
    jog.olhando_esquerda = FALSE;
    jog.na_agua = FALSE;
    jog.agachado = FALSE;
    jog.fase_concluida = FALSE;
    jog.timer_soco = 0;
    jog.timer_invencivel = 0;
    jog.timer_segurando_pulo = 0;
    jog.timer_entrada_agua = 0;
    jog.pulo_longo_ativado = FALSE;
    jog.dinheiro = 0;
    jog.tem_moto = FALSE;

    iniciarVisualJogador(&jog);
}

void reposicionarJogadorParte2(void)
{
    jog.x = FIX32(32);
    jog.y = FIX32(160);
    jog.vel_x = FIX32(0);
    jog.vel_y = FIX32(0);
    jog.no_chao = TRUE;
    jog.olhando_esquerda = FALSE;
    jog.na_agua = FALSE;
    jog.agachado = FALSE;
    jog.fase_concluida = FALSE;
    jog.timer_soco = 0;
    jog.timer_invencivel = 0;
    jog.timer_segurando_pulo = 0;
    jog.timer_entrada_agua = 0;
    jog.pulo_longo_ativado = FALSE;
    jog.tem_moto = FALSE;
    definirDirecaoSpriteJogador(FALSE);
    atualizarHUDJogador(&jog);
}

void reposicionarJogadorFase2P1(void)
{
    // Entra nadando na esquerda do Lake Fathom Part 1 (x=120, y=144)
    jog.x = FIX32(120);
    jog.y = FIX32(144);
    jog.vel_x = FIX32(0);
    jog.vel_y = FIX32(0);
    jog.no_chao = FALSE;
    jog.olhando_esquerda = FALSE;
    jog.na_agua = TRUE;
    jog.agachado = FALSE;
    jog.fase_concluida = FALSE;
    jog.timer_soco = 0;
    jog.timer_invencivel = 0;
    jog.timer_segurando_pulo = 0;
    jog.timer_entrada_agua = 0;
    jog.pulo_longo_ativado = FALSE;
    /* A moto nao entra na agua: perde a moto ao entrar no lago */
    jog.tem_moto = FALSE;
    definirDirecaoSpriteJogador(FALSE);
    atualizarHUDJogador(&jog);
}

s16 obterJogadorX(void)
{
    return fix32ToInt(jog.x);
}

s16 obterJogadorY(void)
{
    return fix32ToInt(jog.y);
}

bool obterJogadorNaAgua(void)
{
    return jog.na_agua;
}

bool obterJogadorFaseConcluida(void)
{
    return jog.fase_concluida;
}

void atualizarPosicaoVisualJogador(s16 camera_x, s16 camera_y)
{
    atualizarPosicaoSpriteJogador(&jog, camera_x, camera_y);
}

void atualizarJogador(u16 botoes, u16 botoes_novos, s16 camera_x, s16 camera_y)
{
    if (jog.fase_concluida)
    {
        atualizarAnimacaoJogador(&jog);
        return;
    }

    /* Loja: UP na frente da porta do SHOP abre o menu e pausa o jogo */
    processarShopJogador(&jog, botoes_novos, subfase_jogador);
    if (shopAberto())
    {
        atualizarAnimacaoJogador(&jog);
        return;
    }

    s16 ax = fix32ToInt(jog.x);
    s16 ay = fix32ToInt(jog.y);
    u16 bx_atual = (ax + 15) / 16;
    u16 by_atual = (ay + 24) / 16;

    bool estava_na_agua = jog.na_agua;
    u8 tile_corpo = (bx_atual < MAPA_LARGURA && by_atual < MAPA_ALTURA) ? mapa_fase1[by_atual][bx_atual] : 0;

    if (by_atual >= 60)
    {
        jog.na_agua = estava_na_agua ? (ay >= 960) : (tile_corpo == 7 || by_atual >= 62);
    }
    else if (mapa_fase1[0][2] == 12)
    {
        // Lake Fathom Part 1: linha 0 tem superficie (~ = 12), toda a fase e submersa
        jog.na_agua = TRUE;
    }
    else
    {
        jog.na_agua = FALSE;
    }

    if (jog.na_agua && !estava_na_agua)
    {
        jog.timer_soco = 0;
        jog.timer_entrada_agua = 8;
    }
    else if (jog.timer_entrada_agua > 0)
    {
        jog.timer_entrada_agua--;
    }

    jog.agachado = (!jog.tem_moto && !jog.na_agua && jog.no_chao && (botoes & BUTTON_DOWN));

    /* A moto nao entra na agua: ao tocar na agua, perde a moto */
    if (jog.na_agua && jog.tem_moto)
    {
        jog.tem_moto = FALSE;
        jog.vel_x = FIX32(0);
    }

    /* Na moto nao ha soco: as rochas quebram ao encostar */
    if (!jog.tem_moto)
        processarSocoJogador(&jog, botoes_novos);
    else
        quebrarBlocoComMoto(&jog);

    atualizarFisicaJogador(&jog, botoes, botoes_novos, camera_x, camera_y);
    verificarColetaItensJogador(&jog);

    ax = fix32ToInt(jog.x);
    ay = fix32ToInt(jog.y);

    s16 ay_colisao = jog.agachado ? (ay + 10) : ay;

    bool acertou_inimigo = FALSE, levou_dano = FALSE, pegou_bolinho = FALSE;
    atualizarInimigos(camera_x, camera_y, ax, ay_colisao, (jog.timer_soco > 0), jog.olhando_esquerda,
                      &acertou_inimigo, &levou_dano, &pegou_bolinho);

    if (acertou_inimigo)
    {
        XGM2_playPCM(sfx_quebrar, sizeof(sfx_quebrar), SOUND_PCM_CH1);
        jog.dinheiro += 10;
        atualizarHUDJogador(&jog);
    }
    else if (levou_dano && jog.timer_invencivel == 0)
    {
        if (jog.tem_moto)
        {
            /* Dano na moto: perde a moto, sem o empurrao do soco */
            jog.tem_moto = FALSE;
            jog.timer_invencivel = 60;
            jog.vel_x = FIX32(0);
        }
        else
        {
            jog.timer_invencivel = 60;
            jog.vel_y = FIX32(-3.2);
            jog.no_chao = FALSE;
            tocarSfxPuloCurto();
        }
    }

    if (pegou_bolinho)
    {
        jog.fase_concluida = TRUE;
        tocarSfxDinheiro();
        exibirMensagemFaseConcluida();
    }

    atualizarAnimacaoJogador(&jog);
}

