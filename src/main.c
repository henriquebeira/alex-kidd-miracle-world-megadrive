#include <genesis.h>

int main(bool hardReset)
{
    // Desenha texto na tela (Plano A) nas coordenadas X e Y
    VDP_drawText("ALEX KIDD IN MIRACLE WORLD", 7, 11);
    VDP_drawText("MEGA DRIVE PORT - TESTE", 8, 13);

    // Loop infinito principal do jogo
    while(TRUE)
    {
        // Atualiza a tela e aguarda o proximo quadro (60 FPS)
        SYS_doVBlankProcess();
    }

    return 0;
}
