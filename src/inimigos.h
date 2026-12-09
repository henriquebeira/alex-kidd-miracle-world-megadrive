#ifndef INIMIGOS_H
#define INIMIGOS_H

#include <genesis.h>

#define INIMIGO_PASSARO     0
#define INIMIGO_PEIXE       1
#define INIMIGO_POLVO       2
#define INIMIGO_KILLER_FISH 3
#define INIMIGO_FROG        4
#define INIMIGO_SCORPION    5
#define INIMIGO_GOOSEKA     6
#define INIMIGO_OCTOPUS     7
#define INIMIGO_SEAHORSE    8
#define INIMIGO_VASO_VAZIO  9

void iniciarInimigos(void);
void iniciarInimigosParte2(void);
void iniciarInimigosFase2P1(void);
void atualizarInimigos(s16 camera_x, s16 camera_y, s16 alex_x, s16 alex_y, bool socando, bool olhando_esq,
                       bool* acertou_inimigo, bool* levou_dano, bool* pegou_bolinho);
bool verificarColisaoVasoSolido(s16 x1, s16 y1, s16 x2, s16 y2, s16* vaso_topo_y);

#endif
