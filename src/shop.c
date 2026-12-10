#include "shop.h"
#include "jogador_visual.h"
#include "sfx_fm.h"

/*
 * Loja do Alex Kidd: Sukopako Motorcycle.
 *
 * A tenda SHOP fica na Parte 2 (Mt. Eternal Part 2), em
 * mapa_dados_p2.py: blocos 4x4 nas colunas 3..6, linhas 8..11.
 * A porta e central na tenda (graficos_tiles_p2.py: porta em
 * x=22..41 dentro da imagem 64x64 da tenda, ou seja, no mundo
 * x=70..89, centro ~80). O jogador comeca a Parte 2 em x=32,
 * y=160, andando no chao das linhas 12..13 (y=192).
 *
 * Abrir: pressionar para cima (BUTTON_UP) com o jogador parado
 * no chao, na frente da porta (centro do jogador entre x=64 e
 * x=96, y entre 144 e 176). Na terra o UP nao faz mais nada
 * (so serve para nadar para cima), entao nao conflita com
 * pulo (A/C) nem soco (B).
 *
 * Menu: A compra, B sai. Enquanto o menu/mensagem esta aberto
 * o jogo fica pausado (o jogador nao anda, nao soca e os
 * inimigos nao sao atualizados, porque atualizarJogador retorna
 * antes da fisica).
 */

#define SHOP_FECHADO  0
#define SHOP_MENU     1
#define SHOP_MENSAGEM 2

/* Porta: centro do jogador (x + 16) tem que estar aqui */
#define SHOP_PORTA_X_MIN 64
#define SHOP_PORTA_X_MAX 96
/* Jogador em pe no chao da Parte 2: y = 160 (pes em 192) */
#define SHOP_JOG_Y_MIN 144
#define SHOP_JOG_Y_MAX 176

#define SHOP_MSG_TEMPO 90

static u8 estado_shop = SHOP_FECHADO;
static u16 timer_msg = 0;

bool shopAberto(void)
{
    return (estado_shop != SHOP_FECHADO);
}

bool jogadorNaFrenteDoShop(const EstadoJogador* jog, u8 subfase)
{
    s16 ax;
    s16 ay;
    s16 centro;

    if (subfase != SHOP_SUBFASE) return FALSE;
    if (!jog->no_chao || jog->na_agua) return FALSE;

    ax = fix32ToInt(jog->x);
    ay = fix32ToInt(jog->y);
    centro = ax + 16;

    return (centro >= SHOP_PORTA_X_MIN && centro <= SHOP_PORTA_X_MAX &&
            ay >= SHOP_JOG_Y_MIN && ay <= SHOP_JOG_Y_MAX);
}

static void limparLinhaShop(u16 y)
{
    VDP_drawText("                    ", 6, y);
}

static void limparMenuShop(void)
{
    limparLinhaShop(6);
    limparLinhaShop(8);
    limparLinhaShop(10);
    limparLinhaShop(12);
}

static void desenharMenuShop(const EstadoJogador* jog)
{
    char linha[32];

    VDP_drawText("SHOP", 6, 6);
    VDP_drawText("SUKOPAKO MOTO $200", 6, 8);
    VDP_drawText("A: COMPRAR  B: SAIR", 6, 10);
    sprintf(linha, "MONEY: $%04d", jog->dinheiro);
    VDP_drawText(linha, 6, 12);
}

static void mostrarMensagemShop(const char* texto)
{
    limparMenuShop();
    VDP_drawText(texto, 6, 8);
    estado_shop = SHOP_MENSAGEM;
    timer_msg = SHOP_MSG_TEMPO;
}

void processarShopJogador(EstadoJogador* jog, u16 botoes_novos, u8 subfase)
{
    if (estado_shop == SHOP_MENSAGEM)
    {
        if (timer_msg > 0) timer_msg--;
        if (timer_msg == 0)
        {
            limparLinhaShop(8);
            estado_shop = SHOP_FECHADO;
        }
        return;
    }

    if (estado_shop == SHOP_MENU)
    {
        if (botoes_novos & BUTTON_B)
        {
            limparMenuShop();
            estado_shop = SHOP_FECHADO;
        }
        else if (botoes_novos & BUTTON_A)
        {
            if (jog->tem_moto)
            {
                mostrarMensagemShop("JA TEM A MOTO!");
            }
            else if (jog->dinheiro >= PRECO_MOTO)
            {
                jog->dinheiro -= PRECO_MOTO;
                jog->tem_moto = TRUE;
                jog->olhando_esquerda = FALSE;
                definirDirecaoSpriteJogador(FALSE);
                atualizarHUDJogador(jog);
                tocarSfxDinheiro();
                mostrarMensagemShop("MOTO COMPRADA!");
            }
            else
            {
                mostrarMensagemShop("SEM DINHEIRO!");
            }
        }
        return;
    }

    /* SHOP_FECHADO: so abre com UP na frente da porta */
    if ((botoes_novos & BUTTON_UP) && jogadorNaFrenteDoShop(jog, subfase))
    {
        jog->vel_x = FIX32(0);
        jog->vel_y = FIX32(0);
        desenharMenuShop(jog);
        estado_shop = SHOP_MENU;
    }
}
