import os
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta
from graficos_inimigos_arte import (
    SPR_KILLER_FALLBACK,
    SPR_FROG_IDLE,
    SPR_FROG_JUMP,
    SPR_SCORPION,
    SPR_GOOSEKA_1,
    SPR_GOOSEKA_2,
    SPR_OCTOPUS_POTE,
    SPR_GOMO_TENTACULO,
    SPR_SEAHORSE,
    desenhar_bolhas_merman,
    desenhar_onigiri,
    desenhar_grade_slot,
)
from graficos_inimigos_folhas import extrair_de_enemies_orig, extrair_de_bosses_orig

def preparar_sprites_inimigos():
    os.makedirs("res", exist_ok=True)
    # 3 colunas x 8 linhas de 24x32 = 72x256 pixels
    spr_rgb = Image.new("RGB", (72, 256), PALETA_INIMIGOS[0])

    for col in (0, 24, 48):
        desenhar_grade_slot(spr_rgb, col, 96, SPR_KILLER_FALLBACK, 8)
        desenhar_grade_slot(spr_rgb, col, 160, SPR_SCORPION, 14)

    desenhar_grade_slot(spr_rgb, 0, 128, SPR_FROG_IDLE, 12)
    desenhar_grade_slot(spr_rgb, 24, 128, SPR_FROG_JUMP, 10)
    desenhar_grade_slot(spr_rgb, 48, 128, SPR_FROG_IDLE, 12)

    desenhar_grade_slot(spr_rgb, 0, 192, SPR_GOOSEKA_1, 4)
    desenhar_grade_slot(spr_rgb, 24, 192, SPR_GOOSEKA_2, 4)
    desenhar_grade_slot(spr_rgb, 48, 192, SPR_GOOSEKA_1, 4)

    # Anim 7 (y = 224):
    # frame 0 (0, 224) = Polvo unido ao vaso sem linha divisoria
    # frame 1 (24, 224) = Bolinha vermelha do tentaculo com miolo amarelo
    # frame 2 (48, 224) = Cavalo-Marinho
    desenhar_grade_slot(spr_rgb, 0, 224, SPR_OCTOPUS_POTE, 5)
    desenhar_grade_slot(spr_rgb, 24, 224, SPR_GOMO_TENTACULO, 12)
    desenhar_grade_slot(spr_rgb, 48, 224, SPR_SEAHORSE, 9)

    extrair_de_enemies_orig(spr_rgb)
    extrair_de_bosses_orig(spr_rgb)

    desenhar_bolhas_merman(spr_rgb, 48, 64)
    desenhar_onigiri(spr_rgb, 48, 0)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
