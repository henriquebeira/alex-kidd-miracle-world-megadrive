from PIL import Image, ImageDraw
from graficos_paletas import (
    PALETA_INIMIGOS,
    mapear_para_paleta,
    extrair_sprites_folha,
    colar_centralizado,
)


def preparar_sprites_inimigos():
    bg_rosa = PALETA_INIMIGOS[0]
    spr_rgb = Image.new("RGB", (72, 72), bg_rosa)
    di = ImageDraw.Draw(spr_rgb)

    # Linha 0: Passaro + Onigiri
    di.ellipse([5, 7, 19, 17], fill=PALETA_INIMIGOS[2], outline=PALETA_INIMIGOS[1])
    di.polygon([(2, 11), (6, 9), (6, 14)], fill=PALETA_INIMIGOS[3], outline=PALETA_INIMIGOS[1])
    di.point((8, 10), fill=PALETA_INIMIGOS[4])
    di.polygon([(10, 8), (15, 2), (18, 9)], fill=PALETA_INIMIGOS[3], outline=PALETA_INIMIGOS[1])

    di.ellipse([29, 7, 43, 17], fill=PALETA_INIMIGOS[2], outline=PALETA_INIMIGOS[1])
    di.polygon([(26, 11), (30, 9), (30, 14)], fill=PALETA_INIMIGOS[3], outline=PALETA_INIMIGOS[1])
    di.point((32, 10), fill=PALETA_INIMIGOS[4])
    di.polygon([(34, 13), (38, 21), (42, 13)], fill=PALETA_INIMIGOS[3], outline=PALETA_INIMIGOS[1])

    di.polygon([(60, 4), (50, 21), (70, 21)], fill=PALETA_INIMIGOS[5], outline=PALETA_INIMIGOS[1])
    di.rectangle([56, 15, 64, 21], fill=PALETA_INIMIGOS[6], outline=PALETA_INIMIGOS[1])
    di.point((57, 11), fill=PALETA_INIMIGOS[1])
    di.point((63, 11), fill=PALETA_INIMIGOS[1])

    # Linha 1: Peixe-Assassino
    for col, cauda_dx in enumerate([0, -2, 0]):
        ox = col * 24
        di.ellipse([ox + 3, 30, ox + 17, 41], fill=PALETA_INIMIGOS[7], outline=PALETA_INIMIGOS[1])
        di.polygon([(ox + 16, 35), (ox + 22, 29 + cauda_dx), (ox + 22, 41 - cauda_dx)], fill=PALETA_INIMIGOS[3], outline=PALETA_INIMIGOS[1])
        di.point((ox + 6, 33), fill=PALETA_INIMIGOS[5])
        di.point((ox + 6, 34), fill=PALETA_INIMIGOS[1])

    # Linha 2: Polvo
    for col, spread in enumerate([0, 2, 0]):
        ox = col * 24
        di.ellipse([ox + 5, 50, ox + 18, 62], fill=PALETA_INIMIGOS[4], outline=PALETA_INIMIGOS[1])
        di.rectangle([ox + 8, 56, ox + 10, 58], fill=PALETA_INIMIGOS[5])
        di.rectangle([ox + 13, 56, ox + 15, 58], fill=PALETA_INIMIGOS[5])
        di.line([ox + 7, 61, ox + 5 - spread, 68], fill=PALETA_INIMIGOS[4], width=2)
        di.line([ox + 11, 62, ox + 11, 69], fill=PALETA_INIMIGOS[4], width=2)
        di.line([ox + 15, 61, ox + 17 + spread, 68], fill=PALETA_INIMIGOS[4], width=2)

    objs_inimigos = extrair_sprites_folha("res/enemies_orig.png")
    if objs_inimigos:
        passaros, peixes, polvos = [], [], []
        for obj in objs_inimigos:
            x0, y0, x1, y1 = obj["box"]
            if (x1 - x0) > 26 or (y1 - y0) > 26:
                continue
            verdes = sum(1 for _, _, c in obj["pixels"] if c[1] > c[0] + 30 and c[1] > c[2] + 30)
            laranjas = sum(1 for _, _, c in obj["pixels"] if c[0] > 180 and 70 <= c[1] <= 190 and c[2] < 80)
            vermelhos = sum(1 for _, _, c in obj["pixels"] if c[0] > 180 and c[1] < 80 and c[2] < 80)
            if verdes > 25:
                passaros.append(obj)
            elif laranjas > 25:
                peixes.append(obj)
            elif vermelhos > 25:
                polvos.append(obj)

        for idx, p in enumerate(sorted(passaros, key=lambda o: o["box"][0])[:2]):
            di.rectangle([idx * 24, 0, idx * 24 + 23, 23], fill=bg_rosa)
            colar_centralizado(spr_rgb, p, idx * 24, 0, 24, 24)
        for idx, px_obj in enumerate(sorted(peixes, key=lambda o: o["box"][0])[:3]):
            di.rectangle([idx * 24, 24, idx * 24 + 23, 47], fill=bg_rosa)
            colar_centralizado(spr_rgb, px_obj, idx * 24, 24, 24, 24)
        for idx, pl_obj in enumerate(sorted(polvos, key=lambda o: o["box"][0])[:3]):
            di.rectangle([idx * 24, 48, idx * 24 + 23, 71], fill=bg_rosa)
            colar_centralizado(spr_rgb, pl_obj, idx * 24, 48, 24, 24)

    objs_itens = extrair_sprites_folha("res/items_orig.png")
    for obj in objs_itens:
        x0, y0, x1, y1 = obj["box"]
        if 14 <= (x1 - x0 + 1) <= 22 and 14 <= (y1 - y0 + 1) <= 22:
            brancos = sum(1 for _, _, c in obj["pixels"] if c[0] > 220 and c[1] > 220 and c[2] > 220)
            if brancos > 60:
                di.rectangle([48, 0, 71, 23], fill=bg_rosa)
                colar_centralizado(spr_rgb, obj, 48, 0, 24, 24)
                break

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
