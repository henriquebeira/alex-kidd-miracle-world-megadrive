#ifndef INIMIGOS_H
#define INIMIGOS_H

#include <genesis.h>

void iniciarInimigos(void);
void atualizarInimigos(s16 camera_x, s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho);

#endif
