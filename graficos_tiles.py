import os
from PIL import Image, ImageDraw
from graficos_paletas import PALETA_FASE1, mapear_para_paleta


def preparar_tiles_fase1():
    tiles_rgb = Image.new("RGB", (16, 160), PALETA_FASE1[0])
    d = ImageDraw.Draw(tiles_rgb)

    # Bloco 1 (16..31): Grama diagonal + terra
    d.rectangle([0, 16, 15, 31], fill=PALETA_FASE1[4])
    d.rectangle([0, 16, 15, 22], fill=PALETA_FASE1[2])
    for x in range(0, 16, 4):
        d.line([x, 17, x + 2, 21], fill=PALETA_FASE1[3])
    d.line([0, 16, 15, 16], fill=PALETA_FASE1[1])
    d.line([0, 23, 15, 23], fill=PALETA_FASE1[1])
    for bx, by in [(2, 25), (9, 26), (5, 29), (12, 29)]:
        d.rectangle([bx, by, bx + 2, by + 1], fill=PALETA_FASE1[5])

    # Bloco 2 (32..47): Pedra / Terra organica
    d.rectangle([0, 32, 15, 47], fill=PALETA_FASE1[5])
    for rx0, ry0, rx1, ry1 in [(1, 33, 7, 39), (9, 33, 14, 39), (1, 41, 5, 46), (7, 41, 14, 46)]:
        d.rectangle([rx0, ry0, rx1, ry1], fill=PALETA_FASE1[4], outline=PALETA_FASE1[1])
        d.line([rx0 + 1, ry0 + 1, rx1 - 1, ry0 + 1], fill=PALETA_FASE1[6])

    # Bloco 3 (48..63): Bloco ? amarelo com interrogacao azul
    d.rectangle([0, 48, 15, 63], fill=PALETA_FASE1[7], outline=PALETA_FASE1[1])
    d.line([1, 49, 14, 49], fill=PALETA_FASE1[9])
    d.line([1, 62, 14, 62], fill=PALETA_FASE1[8])
    for qx, qy in [(6, 51), (7, 51), (8, 51), (9, 52), (9, 53), (8, 54), (7, 55), (7, 56), (7, 59), (7, 60)]:
        d.point((qx, qy), fill=PALETA_FASE1[0])

    # Bloco 4 (64..79): Nuvem
    d.ellipse([2, 68, 9, 75], fill=PALETA_FASE1[9])
    d.ellipse([6, 66, 13, 75], fill=PALETA_FASE1[9])
    d.ellipse([1, 70, 14, 77], fill=PALETA_FASE1[9])
    d.line([2, 77, 13, 77], fill=PALETA_FASE1[10])

    # Bloco 5 (80..95): Saco de Dinheiro
    d.ellipse([3, 84, 12, 94], fill=PALETA_FASE1[7], outline=PALETA_FASE1[1])
    d.polygon([(5, 81), (10, 81), (8, 84), (7, 84)], fill=PALETA_FASE1[8], outline=PALETA_FASE1[1])
    d.line([7, 87, 8, 91], fill=PALETA_FASE1[14])

    # Bloco 6 (96..111): Pedra Quebravel
    d.rounded_rectangle([1, 97, 14, 110], radius=4, fill=PALETA_FASE1[6], outline=PALETA_FASE1[1])
    d.arc([3, 99, 12, 108], start=180, end=270, fill=PALETA_FASE1[9])
    d.arc([3, 99, 12, 108], start=0, end=90, fill=PALETA_FASE1[4])

    # Bloco 7 (112..127): Agua
    d.rectangle([0, 112, 15, 127], fill=PALETA_FASE1[11])
    d.point((3, 115), fill=PALETA_FASE1[9])
    d.point((11, 120), fill=PALETA_FASE1[9])
    d.point((6, 124), fill=PALETA_FASE1[9])

    # Bloco 8 (128..143): Alga / Coral Subaquatico
    d.rectangle([0, 128, 15, 143], fill=PALETA_FASE1[13], outline=PALETA_FASE1[1])
    for ax, ay in [(2, 130), (9, 130), (5, 134), (2, 138), (9, 138)]:
        d.ellipse([ax, ay, ax + 4, ay + 3], fill=PALETA_FASE1[2], outline=PALETA_FASE1[3])

    # Bloco 9 (144..159): Bloco Caveira
    d.rectangle([0, 144, 15, 159], fill=PALETA_FASE1[12], outline=PALETA_FASE1[1])
    d.ellipse([4, 146, 11, 153], fill=PALETA_FASE1[9], outline=PALETA_FASE1[1])
    d.rectangle([5, 153, 10, 157], fill=PALETA_FASE1[9], outline=PALETA_FASE1[1])
    d.point((6, 149), fill=PALETA_FASE1[1])
    d.point((9, 149), fill=PALETA_FASE1[1])

    if os.path.exists("res/tiles_orig.png"):
        folha = Image.open("res/tiles_orig.png").convert("RGB")
        fw, fh = folha.size
        achou_interrogacao = False
        for y in range(0, fh - 15):
            if achou_interrogacao:
                break
            for x in range(0, fw - 15):
                amarelos = sum(
                    1 for dy in range(16) for dx in range(16)
                    if folha.getpixel((x + dx, y + dy))[0] > 210
                    and folha.getpixel((x + dx, y + dy))[1] > 200
                    and folha.getpixel((x + dx, y + dy))[2] < 80
                )
                if 130 <= amarelos <= 210:
                    tiles_rgb.paste(folha.crop((x, y, x + 16, y + 16)), (0, 48))
                    achou_interrogacao = True
                    break

    tiles_p = mapear_para_paleta(tiles_rgb, PALETA_FASE1, indice_transparente=None)
    tiles_p.save("res/tiles_fase1.png")
