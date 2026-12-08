import os
from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta

def _recortar_bloco_relativo(img, rx, ry, rw=16, rh=16):
    W, H = img.size
    x = round(rx * W)
    y = round(ry * H)
    return img.crop((x, y, x + rw, y + rh))

def _limpar_fundo_transparente(bloco_rgb, cor_substituta):
    bg = bloco_rgb.getpixel((0, 0))
    px = bloco_rgb.load()
    for y in range(16):
        for x in range(16):
            r, g, b = px[x, y]
            if abs(r - bg[0]) < 20 and abs(g - bg[1]) < 20 and abs(b - bg[2]) < 20:
                px[x, y] = cor_substituta
    return bloco_rgb

def preparar_tiles_fase1():
    tiles_rgb = Image.new("RGB", (16, 160), PALETA_FASE1[0])

    # Preenche agua (bloco 7) e nuvem base
    for y in range(112, 128):
        for x in range(16):
            tiles_rgb.putpixel((x, y), PALETA_FASE1[11])

    if os.path.exists("res/tiles_orig.png"):
        folha = Image.open("res/tiles_orig.png").convert("RGB")
        W, H = folha.size

        # Varredura inteligente pelos blocos exatos de 16x16 da sheet Haku-Shinigami
        achou = {"grama": False, "terra": False, "inter": False, "pedra_q": False, "alga": False, "caveira": False, "nuvem": False}
        bg = folha.getpixel((0, 0))

        for y in range(0, H - 15):
            for x in range(0, W - 15):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                bg_cnt = sum(1 for r, g, b in pxs if abs(r - bg[0]) < 15 and abs(g - bg[1]) < 15 and abs(b - bg[2]) < 15)

                verdes = sum(1 for r, g, b in pxs if g > 140 and g > r + 40 and g > b + 40)
                marrons = sum(1 for r, g, b in pxs if 110 <= r <= 210 and 45 <= g <= 130 and b < 60)
                amarelos = sum(1 for r, g, b in pxs if r > 210 and g > 200 and b < 80)
                roxos = sum(1 for r, g, b in pxs if r > 120 and b > 120 and g < 80)
                azuis_agua = sum(1 for r, g, b in pxs if b > 200 and g > 120 and r < 80)
                brancos = sum(1 for r, g, b in pxs if r > 230 and g > 230 and b > 230)

                # Bloco 1: Grama Lowlands (y ~ 35% da folha, lado esquerdo)
                if not achou["grama"] and x < W * 0.25 and 0.28 * H < y < 0.45 * H and verdes >= 50 and marrons >= 70 and bg_cnt == 0:
                    tiles_rgb.paste(bloco, (0, 16))
                    achou["grama"] = True

                # Bloco 2: Terra solida Lowlands
                elif not achou["terra"] and x < W * 0.25 and 0.30 * H < y < 0.48 * H and marrons >= 180 and verdes == 0 and bg_cnt == 0:
                    tiles_rgb.paste(bloco, (0, 32))
                    achou["terra"] = True

                # Bloco 3: Bloco ? amarelo (topo esquerdo)
                elif not achou["inter"] and x < W * 0.20 and y < 0.25 * H and 130 <= amarelos <= 210 and bg_cnt == 0:
                    tiles_rgb.paste(bloco, (0, 48))
                    achou["inter"] = True

                # Bloco 4: Nuvem (lado esquerdo meio)
                elif not achou["nuvem"] and x < W * 0.15 and 0.50 * H < y < 0.65 * H and brancos >= 90 and azuis_agua >= 40:
                    tiles_rgb.paste(_limpar_fundo_transparente(bloco.copy(), PALETA_FASE1[0]), (0, 64))
                    achou["nuvem"] = True

                # Bloco 6: Pedra quebravel marrom/laranja (topo esquerdo GENERIC)
                elif not achou["pedra_q"] and x < W * 0.25 and y < 0.25 * H and 80 <= marrons <= 170 and 20 <= bg_cnt <= 80:
                    tiles_rgb.paste(_limpar_fundo_transparente(bloco.copy(), PALETA_FASE1[0]), (0, 96))
                    achou["pedra_q"] = True

                # Bloco 8: Alga verde Underwater (canto inferior esquerdo)
                elif not achou["alga"] and x < W * 0.20 and y > 0.65 * H and verdes >= 90 and azuis_agua >= 30:
                    tiles_rgb.paste(bloco, (0, 128))
                    achou["alga"] = True

                # Bloco 9: Bloco Caveira roxo (topo esquerdo MAGIC)
                elif not achou["caveira"] and x < W * 0.15 and y < 0.25 * H and roxos >= 90 and bg_cnt == 0:
                    tiles_rgb.paste(bloco, (0, 144))
                    achou["caveira"] = True

    # Saco de dinheiro ($) extraido de items_orig.png (barra inferior de itens 16x16)
    if os.path.exists("res/items_orig.png"):
        itens = Image.open("res/items_orig.png").convert("RGB")
        iw, ih = itens.size
        for y in range(int(ih * 0.72), int(ih * 0.86)):
            achou_saco = False
            for x in range(int(iw * 0.10), int(iw * 0.45)):
                bloco = itens.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                brancos = sum(1 for r, g, b in pxs if r > 230 and g > 230 and b > 230)
                pretos = sum(1 for r, g, b in pxs if r < 30 and g < 30 and b < 30)
                if 55 <= brancos <= 115 and 35 <= pretos <= 85:
                    tiles_rgb.paste(_limpar_fundo_transparente(bloco.copy(), PALETA_FASE1[0]), (0, 80))
                    achou_saco = True
                    break
            if achou_saco:
                break

    tiles_p = mapear_para_paleta(tiles_rgb, PALETA_FASE1, indice_transparente=None)
    tiles_p.save("res/tiles_fase1.png")
