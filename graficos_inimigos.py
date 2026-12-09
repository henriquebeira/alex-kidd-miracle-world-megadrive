import os
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta
from graficos_inimigos_arte import (
    SPR_KILLER_FALLBACK,
    SPR_FROG_IDLE,
    SPR_FROG_JUMP,
    SPR_SCORPION,
    SPR_GOOSEKA_1,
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
    # 3 colunas x 6 linhas de 24x32 = 72x192 pixels (cabe 100% na VRAM sem invadir a fonte!)
    spr_rgb = Image.new("RGB", (72, 192), PALETA_INIMIGOS[0])

    for col in (0, 24):
        desenhar_grade_slot(spr_rgb, col, 96, SPR_KILLER_FALLBACK, 8)
        desenhar_grade_slot(spr_rgb, col, 160, SPR_SCORPION, 14)

    desenhar_grade_slot(spr_rgb, 0, 128, SPR_FROG_IDLE, 12)
    desenhar_grade_slot(spr_rgb, 24, 128, SPR_FROG_JUMP, 10)

    # Coluna 2 (x = 48) guarda os sprites especiais de cada fase:
    # (48, 0)   = Onigiri
    # (48, 32)  = Cavalo-Marinho (anim 1, frame 2)
    # (48, 64)  = Bolhas Merman (anim 2, frame 2)
    # (48, 96)  = Chefe Gooseka (anim 3, frame 2)
    # (48, 128) = Polvo no pote (anim 4, frame 2)
    # (48, 160) = Bolinha vermelha do tentaculo (anim 5, frame 2)
    desenhar_grade_slot(spr_rgb, 48, 32, SPR_SEAHORSE, 9)
    desenhar_grade_slot(spr_rgb, 48, 96, SPR_GOOSEKA_1, 4)
    desenhar_grade_slot(spr_rgb, 48, 128, SPR_OCTOPUS_POTE, 5)
    desenhar_grade_slot(spr_rgb, 48, 160, SPR_GOMO_TENTACULO, 12)

    extrair_de_enemies_orig(spr_rgb)
    extrair_de_bosses_orig(spr_rgb)

    desenhar_bolhas_merman(spr_rgb, 48, 64)
    desenhar_onigiri(spr_rgb, 48, 0)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
