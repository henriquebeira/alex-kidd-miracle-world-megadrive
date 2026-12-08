#ifndef INIMIGOS_H
#define INIMIGOS_H

#include <genesis.h>

#define INIMIGO_PASSARO 0
#define INIMIGO_PEIXE   1
#define INIMIGO_POLVO   2

void iniciarInimigos(void);
void atualizarInimigos(s16 camera_x, s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho);

#endif

