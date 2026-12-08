import os
from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta

CORES_ASCII = {
    '.': 0, 'K': 1, 'G': 2, 'L': 3, 'M': 4, 'S': 5, 'B': 6,
    'Y': 7, 'O': 8, 'W': 9, 'C': 10, 'A': 11, 'R': 12, 'E': 13, 'V': 14
}

# Rocha arredondada fiel a secao MOUNTAIN do Master System
TILE_GRAMA = [
    "KKKKKKKKKKKKKKKK",
    "GLLGGLLGGLLGGLLG",
    "LLGGLLGGLLGGLLGG",
    "LGGLLGGLLGGLLGGL",
    "GGLLGGLLGGLLGGLL",
    "KKKKKKKKKKKKKKKK",
    "MBBBMMKMMMMMBBMM",
    "MBBMMMKMMMMMBBMM",
    "MMMMMKSMMMMMMMKS",
    "SSSKKKSSMMMMKKKS",
    "KKKKMBBBMMKKMMMM",
    "MMMKMBBMMMKKMBBM",
    "MMMKMMMMMMKSMBBM",
    "SSSKSMMMMMKSMMMM",
    "KKKKSSSKKKKSSSKK",
    "KKKKKKKKKKKKKKKK",
]

TILE_TERRA = [
    "MBBBMMKMMMMMBBMM",
    "MBBMMMKMMMMMBBMM",
    "MMMMMKSMMMMMMMKS",
    "SSSKKKSSMMMMKKKS",
    "KKKKMBBBMMKKMMMM",
    "MMMKMBBMMMKKMBBM",
    "MMMKMMMMMMKSMBBM",
    "SSSKSMMMMMKSMMMM",
    "KKKKSSSKKKKSSSKK",
    "MBBBMMKMMMMMBBMM",
    "MBBMMMKMMMMMBBMM",
    "MMMMMKSMMMMMMMKS",
    "SSSKKKSSMMMMKKKS",
    "KKKKMBBBMMKKMMMM",
    "MMMKMBBMMMKKMBBM",
    "KKKKKKKKKKKKKKKK",
]

# Rampa inclinada para direita (paredes esquerdas e fundo esquerdo de ilhas)
TILE_RAMPA_DIR = [
    "MBBBMMK.........",
    "MBBMMMKK........",
    "MMMMMKSKK.......",
    "SSSKKKSSKK......",
    "KKKKMBBBMKK.....",
    "MMMKMBBMMMKK....",
    "MMMKMMMMMMKK....",
    "SSSKSMMMMMMKK...",
    "KKKKSSSKKKKMKK..",
    "MBBBMMKMMMMMMKK.",
    "MBBMMMKMMMMMMMKK",
    "MMMMMKSMMMMMMMKS",
    "SSSKKKSSMMMMKKKS",
    "KKKKMBBBMMKKMMMM",
    "MMMKMBBMMMKKMBBM",
    "KKKKKKKKKKKKKKKK",
]

# Rampa inclinada para esquerda (paredes direitas e fundo direito de ilhas)
TILE_RAMPA_ESQ = [
    ".........KMMMMBB",
    "........KKMMMMBB",
    ".......KKSKMMMMM",
    "......KKSSKKKSSS",
    ".....KKMBBBMKKKK",
    "....KKMMMBBMKMMM",
    "....KKMMMMMMKMMM",
    "...KKMMMMMMSKSSS",
    "..KKMKKKKSSSKKKK",
    ".KKMMMMMMKMMBBBM",
    "KKMMMMMMMKMMBBBM",
    "SKMMMMMMMSKMMMMM",
    "SKKKMMMMSSKKKSSS",
    "MMMMKKMMBBBMKKKK",
    "MBBMKKMMMBBMKMMM",
    "KKKKKKKKKKKKKKKK",
]

TILE_INTERROGACAO = [
    "KKKKKKKKKKKKKKKK",
    "KYYYYYYYYYYYYYYO",
    "KYWWWWWWWWWWWWYO",
    "KYWYYKKKKKYYYYYO",
    "KYWYKKAAAKKYYYYO",
    "KYWYKAAYAAKYYYYO",
    "KYWYKKYYAAKYYYYO",
    "KYWYYYYKAAKYYYYO",
    "KYWYYYKKAAKYYYYO",
    "KYWYYYKAAKYYYYYO",
    "KYWYYYKKKKYYYYYO",
    "KYWYYYYYYYYYYYYO",
    "KYWYYYKKKKYYYYYO",
    "KYWYYYKAAKYYYYYO",
    "KYOOOOOKKOOOOOOO",
    "KKKKKKKKKKKKKKKK",
]

TILE_SACO_DINHEIRO = [
    "................",
    ".....KKKKKK.....",
    "....KYYYYYYK....",
    ".....KKKKKK.....",
    "....KYYYYYYK....",
    "...KYYYYYYYYK...",
    "..KYYWYYYYYYOK..",
    ".KYYWYYYYYYYYOK.",
    ".KYYYYVYYVYYYOK.",
    ".KYYYYYYYYYYYOK.",
    ".KYYYYVYYVYYYOK.",
    "..KYYYYYYYYOOK..",
    "...KKOOOOOOKK...",
    ".....KKKKKK.....",
    "................",
    "................",
]

TILE_PEDRA_QUEBRAVEL = [
    "....KKKKKKKK....",
    "..KKBBBBBBBBKK..",
    ".KBBWWWWWWWWBBK.",
    "KBWWBBBBBBBBMMBK",
    "KBWBBBBBBBBMMMMK",
    "KBBBBBBBBMMMMMMK",
    "KBBBBBBBMMMMMMMK",
    "KBBBBBBMMMMMMMMK",
    "KBBBBMMMMMMMMSSK",
    "KBBBMMMMMMMMSSSK",
    "KBBMMMMMMMMSSSSK",
    "KBMMMMMMMMSSSSSK",
    ".KMMMMMMMSSSSSK.",
    "..KKSSSSSSSKKK..",
    "....KKKKKKKK....",
    "................",
]

TILE_ALGA_CORAL = [
    "AAKKAAKKKKAAKKAA",
    "AKLLKKLLLLKKLLKA",
    "KLLLLGLLLLGLLLLK",
    "KLGLLGLLLLGLLGLK",
    "KLGLLGGLLGGLLGLK",
    "KKGGLLGGGGLLGGKK",
    "AKKGGGGGGGGGGKKA",
    "KLLGGGGGGGGGGLLK",
    "KLGGLGGGGGGLLGLK",
    "KLGGLLGGGGLLGGLK",
    "KKGGLLGGGGLLGGKK",
    "AKKGGGGGGGGGGKKA",
    "KLLGGEEEEEEGGLLK",
    "KLGGGEEEEEEGGGLK",
    "AKGGGGEEEEGGGGKA",
    "AAKKKKKKKKKKKKAA",
]

TILE_CAVEIRA = [
    "KKKKKKKKKKKKKKKK",
    "KRRRRRRRRRRRRRRK",
    "KRRKKKKKKKKKRRRK",
    "KRKWWWWWWWWWKRKK",
    "KRKWWWWWWWWWKRKK",
    "KRKWKKWWWKKWKRKK",
    "KRKWKKWWWKKWKRKK",
    "KRKWWWWKWWWWKRKK",
    "KRRKWWWWWWWKRKKK",
    "KRRRKWWKWWKRKKKK",
    "KRRRRKKKKKRRKKKK",
    "KRRRRKWWWKRKKKKK",
    "KRRRRKKKKKRRRRKK",
    "KRRRRRRRRRRRRRKK",
    "KKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKK",
]


def _desenhar_grade_16x16(img_p, y_offset, linhas):
    px = img_p.load()
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:16]):
            px[x, y_offset + y] = CORES_ASCII.get(ch, 0)


def _limpar_fundo_transparente(bloco_rgb, bg_ref, cor_substituta):
    px = bloco_rgb.load()
    for y in range(16):
        for x in range(16):
            r, g, b = px[x, y]
            if abs(r - bg_ref[0]) < 18 and abs(g - bg_ref[1]) < 18 and abs(b - bg_ref[2]) < 18:
                px[x, y] = cor_substituta
    return bloco_rgb


def preparar_tiles_fase1():
    pal_flat = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
    # 12 blocos verticais (16x192): ids 0..11
    tiles_base = Image.new("P", (16, 192), 0)
    tiles_base.putpalette(pal_flat)
    px = tiles_base.load()

    _desenhar_grade_16x16(tiles_base, 16, TILE_GRAMA)
    _desenhar_grade_16x16(tiles_base, 32, TILE_TERRA)
    _desenhar_grade_16x16(tiles_base, 48, TILE_INTERROGACAO)

    nuvem = [
        "................",
        ".....KKKK.......",
        "...KKWWWWKK.....",
        "..KWWWWWWWWKK...",
        ".KWWWWWWWWWWWK..",
        "KWWWWWWWWWWWWWK.",
        "KWWWWWWWWWWWWWWK",
        "KCCCCCCCCCCCCWWK",
        ".KKKKKKKKKKKKKK.",
    ]
    for y, linha in enumerate(nuvem):
        for x, ch in enumerate(linha):
            px[x, 67 + y] = CORES_ASCII.get(ch, 0)

    _desenhar_grade_16x16(tiles_base, 80, TILE_SACO_DINHEIRO)
    _desenhar_grade_16x16(tiles_base, 96, TILE_PEDRA_QUEBRAVEL)

    for y in range(112, 128):
        for x in range(16):
            px[x, y] = 11
    px[3, 115] = 9
    px[11, 121] = 9

    _desenhar_grade_16x16(tiles_base, 128, TILE_ALGA_CORAL)
    _desenhar_grade_16x16(tiles_base, 144, TILE_CAVEIRA)
    _desenhar_grade_16x16(tiles_base, 160, TILE_RAMPA_DIR)
    _desenhar_grade_16x16(tiles_base, 176, TILE_RAMPA_ESQ)

    tiles_rgb = tiles_base.convert("RGB")

    if os.path.exists("res/tiles_orig.png"):
        folha = Image.open("res/tiles_orig.png").convert("RGB")
        W, H = folha.size
        bg = folha.getpixel((0, 0))
        achou = {"inter": False, "caveira": False, "grama": False, "terra": False, "pedra_q": False, "alga": False}

        # 1. PRIZE / MAGIC / GENERIC (topo esquerdo)
        for y in range(int(H * 0.05), int(H * 0.25)):
            for x in range(0, int(W * 0.22)):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                bg_cnt = sum(1 for r, g, b in pxs if abs(r - bg[0]) < 15 and abs(g - bg[1]) < 15 and abs(b - bg[2]) < 15)
                amarelos = sum(1 for r, g, b in pxs if r > 210 and g > 200 and b < 80)
                roxos = sum(1 for r, g, b in pxs if r > 120 and b > 120 and g < 80)
                marrons = sum(1 for r, g, b in pxs if 110 <= r <= 220 and 50 <= g <= 140 and b < 70)
                brancos = sum(1 for r, g, b in pxs if r > 235 and g > 235 and b > 235)

                if not achou["inter"] and bg_cnt == 0 and 130 <= amarelos <= 210:
                    tiles_rgb.paste(bloco, (0, 48))
                    achou["inter"] = True
                elif not achou["caveira"] and bg_cnt == 0 and roxos >= 90:
                    tiles_rgb.paste(bloco, (0, 144))
                    achou["caveira"] = True
                elif not achou["pedra_q"] and 24 <= bg_cnt <= 56 and marrons >= 130 and brancos == 0:
                    tiles_rgb.paste(_limpar_fundo_transparente(bloco.copy(), bg, PALETA_FASE1[0]), (0, 96))
                    achou["pedra_q"] = True

        # 2. Secao MOUNTAIN (y ~ 0.18..0.33, x < 0.16): grama verde puro + rocha marrom pura (sem roxo!)
        for y in range(int(H * 0.18), int(H * 0.34)):
            for x in range(0, int(W * 0.16)):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                bg_cnt = sum(1 for r, g, b in pxs if abs(r - bg[0]) < 15 and abs(g - bg[1]) < 15 and abs(b - bg[2]) < 15)
                if bg_cnt != 0:
                    continue
                verdes = sum(1 for r, g, b in pxs if g > 140 and g > r + 40 and g > b + 40)
                marrons = sum(1 for r, g, b in pxs if 100 <= r <= 210 and 40 <= g <= 130 and b < 60)
                roxos = sum(1 for r, g, b in pxs if r > 110 and b > 110 and g < 90)

                if not achou["grama"] and 50 <= verdes <= 130 and marrons >= 60 and roxos == 0:
                    tiles_rgb.paste(bloco, (0, 16))
                    achou["grama"] = True
                elif not achou["terra"] and marrons >= 180 and verdes == 0 and roxos == 0:
                    tiles_rgb.paste(bloco, (0, 32))
                    achou["terra"] = True

        # 3. Secao UNDERWATER (alga verde original sobre azul agua)
        for y in range(int(H * 0.65), int(H * 0.85)):
            for x in range(0, int(W * 0.16)):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                verdes = sum(1 for r, g, b in pxs if g > 130 and g > r + 35 and g > b + 35)
                azuis = sum(1 for r, g, b in pxs if b > 190 and g > 110 and r < 80)
                marrons = sum(1 for r, g, b in pxs if 100 <= r <= 210 and 40 <= g <= 130 and b < 60)
                if not achou["alga"] and verdes >= 95 and azuis >= 25 and marrons == 0:
                    tiles_rgb.paste(bloco, (0, 128))
                    achou["alga"] = True

    tiles_p = mapear_para_paleta(tiles_rgb, PALETA_FASE1, indice_transparente=None)
    tiles_p.save("res/tiles_fase1.png")
