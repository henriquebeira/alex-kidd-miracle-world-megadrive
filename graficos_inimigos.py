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
    spr_rgb = Image.new("RGB", (72, 192), PALETA_INIMIGOS[0])

    for col in (0, 24):
        desenhar_grade_slot(spr_rgb, col, 96, SPR_KILLER_FALLBACK, 8)
        desenhar_grade_slot(spr_rgb, col, 160, SPR_SCORPION, 14)

    desenhar_grade_slot(spr_rgb, 0, 128, SPR_FROG_IDLE, 12)
    desenhar_grade_slot(spr_rgb, 24, 128, SPR_FROG_JUMP, 10)

    # Preenche fallbacks antes de recortar os originais de enemies_orig.png
    desenhar_grade_slot(spr_rgb, 48, 32, SPR_SEAHORSE, 9)
    desenhar_grade_slot(spr_rgb, 48, 96, SPR_GOOSEKA_1, 4)
    desenhar_grade_slot(spr_rgb, 48, 128, SPR_OCTOPUS_POTE, 5)
    desenhar_grade_slot(spr_rgb, 48, 160, SPR_GOMO_TENTACULO, 12)

    # Sobrescreve com os recortes originais de res/enemies_orig.png e res/bosses_orig.png
    extrair_de_enemies_orig(spr_rgb)
    extrair_de_bosses_orig(spr_rgb)

    desenhar_bolhas_merman(spr_rgb, 48, 64)
    desenhar_onigiri(spr_rgb, 48, 0)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")

    # Copia os recortes originais extraidos de enemies_orig.png para os sprites dedicados
    octo_rgb = Image.new("RGB", (48, 32), PALETA_INIMIGOS[0])
    octo_rgb.paste(spr_rgb.crop((48, 128, 72, 160)), (0, 0))
    octo_rgb.paste(spr_rgb.crop((48, 160, 72, 192)), (24, 0))
    mapear_para_paleta(octo_rgb, PALETA_INIMIGOS, indice_transparente=0).save("res/octopus_sprite.png")

    sh_rgb = spr_rgb.crop((48, 32, 72, 64))
    mapear_para_paleta(sh_rgb, PALETA_INIMIGOS, indice_transparente=0).save("res/seahorse_sprite.png")
