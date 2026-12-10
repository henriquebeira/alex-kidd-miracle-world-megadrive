#ifndef SHOP_H
#define SHOP_H

#include <genesis.h>
#include "jogador.h"

/* Preco da Sukopako Motorcycle no jogo original: $200 */
#define PRECO_MOTO 200

/* Subfase onde fica a tenda SHOP: Mt. Eternal Part 2 */
#define SHOP_SUBFASE 2

bool shopAberto(void);
bool jogadorNaFrenteDoShop(const EstadoJogador* jog, u8 subfase);
void processarShopJogador(EstadoJogador* jog, u16 botoes_novos, u8 subfase);

#endif
