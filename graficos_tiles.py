import os
from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta

CORES_ASCII = {
    '.': 0, 'K': 1, 'G': 2, 'L': 3, 'M': 4, 'S': 5, 'B': 6,
    'Y': 7, 'O': 8, 'W': 9, 'C': 10, 'A': 11, 'R': 12, 'E': 13, 'V': 14
}

TILE_GRAMA = [
    "KKKKKKKKKKKKKKKK",
    "GLLGGLLGGLLGGLLG",
    "LLGGLLGGLLGGLLGG",
    "LGGLLGGLLGGLLGGL",
    "GGLLGGLLGGLLGGLL",
    "GLLGGLLGGLLGGLLG",
    "KKKKKKKKKKKKKKKK",
    "MMMMSSMMMMSSMMMM",
    "MMMBBMMMMBBMMMMM",
    "MMMMSSMMMMSSMMMM",
    "SSMMMMSSMMMMSSMM",
    "MMMMMMMBBMMMMMMM",
    "MMMMSSMMMMSSMMMM",
    "MMBBMMMMMMBBMMMM",
    "MMMMSSMMMMSSMMMM",
    "SSMMMMSSMMMMSSMM",
]

TILE_TERRA = [
    "KMMMMMMKMMMMMMMK",
    "MBBBBBMKMBBBBBMK",
    "MBMMMMMKMBMMMMMK",
    "MBMMMMMKMBMMMMMK",
    "MMMMSSSKMMMMSSSK",
    "KKKKKKKKKKKKKKKK",
    "MMMKKMMMMMMKKMMM",
    "MBBMKMBBBBBMKMBB",
    "MBMMKMBMMMMMKMBM",
    "MMMMKMMMMSSSKMMM",
    "KKKKKKKKKKKKKKKK",
    "MMMMMMKMMMMMMKMM",
    "MBBBBBKMBBBBBKMB",
    "MBMMMMKMBMMMMKMB",
    "MMMMSSKMMMMSSKMM",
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
    pal_flat = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
    tiles_base = Image.new("P", (16, 160), 0)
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

    saco = [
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
    ]
    for y, linha in enumerate(saco):
        for x, ch in enumerate(linha):
            px[x, 82 + y] = CORES_ASCII.get(ch, 0)

    _desenhar_grade_16x16(tiles_base, 96, TILE_PEDRA_QUEBRAVEL)

    for y in range(112, 128):
        for x in range(16):
            px[x, y] = 11
    px[3, 115] = 9
    px[11, 121] = 9

    _desenhar_grade_16x16(tiles_base, 128, TILE_ALGA_CORAL)
    _desenhar_grade_16x16(tiles_base, 144, TILE_CAVEIRA)

    tiles_rgb = tiles_base.convert("RGB")

    # Extrai o bloco ? original e o bloco caveira original da coluna PRIZE/MAGIC (sem texto perto)
    if os.path.exists("res/tiles_orig.png"):
        folha = Image.open("res/tiles_orig.png").convert("RGB")
        W, H = folha.size
        bg = folha.getpixel((0, 0))
        achou_inter = achou_caveira = False

        for y in range(int(H * 0.05), int(H * 0.25)):
            for x in range(0, int(W * 0.16)):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                bg_cnt = sum(1 for r, g, b in pxs if abs(r - bg[0]) < 15 and abs(g - bg[1]) < 15 and abs(b - bg[2]) < 15)
                if bg_cnt != 0:
                    continue

                amarelos = sum(1 for r, g, b in pxs if r > 210 and g > 200 and b < 80)
                roxos = sum(1 for r, g, b in pxs if r > 120 and b > 120 and g < 80)

                if not achou_inter and 130 <= amarelos <= 210:
                    tiles_rgb.paste(bloco, (0, 48))
                    achou_inter = True
                elif not achou_caveira and roxos >= 90:
                    tiles_rgb.paste(bloco, (0, 144))
                    achou_caveira = True

    # Extrai o Saco de Dinheiro ($) original da barra de itens em items_orig.png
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

