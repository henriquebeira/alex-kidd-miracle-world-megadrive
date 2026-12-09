import os
from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta
from graficos_tiles_p2 import adicionar_tiles_parte2

CORES_ASCII = {
    '.': 0, 'K': 1, 'G': 2, 'L': 3, 'M': 4, 'S': 5, 'B': 6,
    'Y': 7, 'O': 8, 'W': 9, 'C': 10, 'A': 11, 'R': 12, 'E': 13, 'V': 14
}

TILE_GRAMA = [
    "KKKKKKKKKKKKKKKK",
    "GLLGGLLGGLLGGLLG",
    "LLGGLLGGLLGGLLGG",
    "GLLGGLLGGLLGGLLG",
    "KGGKKGGKKGGKKGGK",
    ".KK..KK..KK..KK.",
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

TILE_RAMPA_DIR = [
    "KKKKKKKKKKKKKKKK",
    "KMBBBMMKMMMMMBBM",
    ".KMBBMMMKMMMMMBB",
    "..KMMMMMKSMMMMMM",
    "...KSSSKKKSSMMMM",
    "....KKKKMBBBMMKK",
    ".....KMMKMBBMMMK",
    "......KMMKMMMMMM",
    ".......KSSKSMMMM",
    "........KKKKSSSK",
    ".........KMBBBMM",
    "..........KMBBMM",
    "...........KMMMM",
    "............KSSS",
    ".............KKK",
    "................",
]

TILE_RAMPA_ESQ = [
    "KKKKKKKKKKKKKKKK",
    "MBBBMMKMMMMMBBMK",
    "MBBMMMKMMMMMBBK.",
    "MMMMMKSMMMMMMK..",
    "SSSKKKSSMMMMK...",
    "KKKKMBBBMMKK....",
    "MMMKMBBMMMK.....",
    "MMMKMMMMMK......",
    "SSSKSMMMK.......",
    "KKKKSSSK........",
    "MBBBMMK.........",
    "MBBMMK..........",
    "MMMMK...........",
    "SSSK............",
    "KKK.............",
    "................",
]

TILE_INTERROGACAO = [
    "WYYYYYYYYYYYYYYO",
    "WWYYYYYYYYYYYYOO",
    "WWKKKKKKKKKKKKOO",
    "WWKYYYYYYYYYYKOO",
    "WWKYYKKKKKYYYKOO",
    "WWKYKVVVVVKKYKOO",
    "WWKYKVKKKVVKYKOO",
    "WWKYKKYYKVVKYKOO",
    "WWKYYYYKVVKKYKOO",
    "WWKYYYYKVKKYYKOO",
    "WWKYYYYKKKYYYKOO",
    "WWKYYYYKVYYYYKOO",
    "WWKYYYYKKKYYYKOO",
    "WWKKKKKKKKKKKKOO",
    "WOOOOOOOOOOOOOOO",
    "OOOOOOOOOOOOOOOO",
]

TILE_SACO_DINHEIRO = [
    "..KKKK....KKKK..",
    ".KWWWWKKKKWWWWK.",
    ".KWWWWWWWWWWWWK.",
    "..KKWWWWWWWWKK..",
    "....KKKYYKKK....",
    "...KKWWYYWWKK...",
    "..KWWWWWWWWWWK..",
    ".KWWWWKWWKWWWWK.",
    "KWWWWKKKKKKWWWWK",
    "KWWWWWKWWKWWWWWK",
    "KWWWWKKKKKKWWWWK",
    "KWWWWWKWWKWWWWWK",
    ".KWWWWWWWWWWWWK.",
    ".KKWWWWWWWWWWKK.",
    "..KKKKKKKKKKKK..",
    "................",
]

TILE_SACO_DINHEIRO_AGUA = [
    "AAKKKKAAAAKKKKAA",
    "AKWWWWKKKKWWWWKA",
    "CKWWWWWWWWWWWWKA",
    "AAKKWWWWWWWWKKAA",
    "AAAAKKKYYKKKAAAA",
    "AAAKKWWYYWWKKACA",
    "AAKWWWWWWWWWWKAA",
    "AKWWWWKWWKWWWWKA",
    "KWWWWKKKKKKWWWWK",
    "KWWWWWKWWKWWWWWK",
    "KWWWWKKKKKKWWWWK",
    "KWWWWWKWWKWWWWWK",
    "AKWWWWWWWWWWWWKA",
    "AAKKWWWWWWWWKKAA",
    "AAAAKKKKKKKKACAA",
    "AAAAAAAAAAAAAAAA",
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
    "AAKKKKKKKKKKKKAA",
    "AKLLLLGGGGGGGGKA",
    "KLLGGGGGGGGGGGGK",
    "KLGGGGKKKKGGGGGK",
    "KGGGGKGGGGKGGGGK",
    "KGGGGGGGGGGGGGGK",
    "KGGGGGGGGGGEEEEG",
    "KGGGGGGGGEEEEEEk",
    "KGGGGGGEEEEEEEEk",
    "KGGGGEEEEEEEEEEk",
    "KGGEEEEEEEEEEEEk",
    "KGEEEEEEEEEEEEEk",
    "KGGGGEEEEEEEEEEk",
    "KGGGGGGEEEEEEEEk",
    "AKGGGGGGEEEEEEKA",
    "AAKKKKKKKKKKKKAA",
]

TILE_CORAL_QUEBRAVEL = [
    "AAKKKKKKKKKKKKAA",
    "AKGGGGGGGGGGGGKA",
    "KGGLLLLGGGGGGGGK",
    "KGLWWWWLLLLGGGGK",
    "KGLWWWWWWLLGGGGK",
    "KGGLLWWWWYYLLGGK",
    "KGGGGLLWWYYYYLGK",
    "KGGGLLWWYYYYYYGK",
    "KGGLLWWYYYYYYLGK",
    "KGLLWWYYYYLLLLGK",
    "KGLLWWYYLLGGGGGK",
    "KGGLLLLGGGGGGGGK",
    "KGGGGGGGGGGGGGGK",
    "KGGGGGGGGGGGGGGK",
    "AKGGGGGGGGGGGGKA",
    "AAKKKKKKKKKKKKAA",
]

TILE_SUPERFICIE_AGUA = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..CC........CC..",
    ".CAAC..CC..CAAC.",
    "CAAAACCAACAAAAAC",
    "AAAAAAAAAAAAAAAA",
    "AAAAAAAAAAAAAAAA",
]

TILE_ALGA_FUNDO = [
    "AAKAAKAAAAKAAKAA",
    "AKGKAKGAAKAKGAKA",
    "AKGKAKGAAKAKGAKA",
    "AKLKAKLAAKAKLAKA",
    "AAKAAKAAAAKAAKAA",
    "AKGKAKGAAKAKGAKA",
    "AKLKAKLAAKAKLAKA",
    "AKGKAKGAAKAKGAKA",
    "AAKAAKAAAAKAAKAA",
    "AKLKAKLAAKAKLAKA",
    "AKGKAKGAAKAKGAKA",
    "AKGKAKGAAKAKGAKA",
    "AAKAAKAAAAKAAKAA",
    "AKGKAKGAAKAKGAKA",
    "AKLKAKLAAKAKLAKA",
    "AAKAAKAAAAKAAKAA",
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
            val = CORES_ASCII.get(ch.upper(), 0)
            if ch == 'k':
                val = 1
            px[x, y_offset + y] = val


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
    # 39 blocos verticais (16x624): ids 0..14 (Parte 1) + ids 15..37 (Parte 2) + id 38 (Dinheiro na agua)
    tiles_base = Image.new("P", (16, 624), 0)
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
    px[2, 114] = 10
    px[10, 118] = 10
    px[5, 123] = 10
    px[13, 126] = 10

    _desenhar_grade_16x16(tiles_base, 128, TILE_ALGA_CORAL)
    _desenhar_grade_16x16(tiles_base, 144, TILE_CAVEIRA)
    _desenhar_grade_16x16(tiles_base, 160, TILE_RAMPA_DIR)
    _desenhar_grade_16x16(tiles_base, 176, TILE_RAMPA_ESQ)
    _desenhar_grade_16x16(tiles_base, 192, TILE_SUPERFICIE_AGUA)
    _desenhar_grade_16x16(tiles_base, 208, TILE_CORAL_QUEBRAVEL)
    _desenhar_grade_16x16(tiles_base, 224, TILE_ALGA_FUNDO)

    adicionar_tiles_parte2(tiles_base)
    _desenhar_grade_16x16(tiles_base, 38 * 16, TILE_SACO_DINHEIRO_AGUA)

    tiles_rgb = tiles_base.convert("RGB")

    if os.path.exists("res/tiles_orig.png"):
        folha = Image.open("res/tiles_orig.png").convert("RGB")
        W, H = folha.size
        bg = folha.getpixel((0, 0))
        achou = {"caveira": False, "pedra_q": False}

        for y in range(int(H * 0.05), int(H * 0.25)):
            for x in range(0, int(W * 0.22)):
                bloco = folha.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                bg_cnt = sum(1 for r, g, b in pxs if abs(r - bg[0]) < 15 and abs(g - bg[1]) < 15 and abs(b - bg[2]) < 15)
                roxos = sum(1 for r, g, b in pxs if r > 120 and b > 120 and g < 80)
                marrons = sum(1 for r, g, b in pxs if 110 <= r <= 220 and 50 <= g <= 140 and b < 70)
                brancos = sum(1 for r, g, b in pxs if r > 235 and g > 235 and b > 235)

                if not achou["caveira"] and bg_cnt == 0 and roxos >= 90:
                    tiles_rgb.paste(bloco, (0, 144))
                    achou["caveira"] = True
                elif not achou["pedra_q"] and 24 <= bg_cnt <= 56 and marrons >= 130 and brancos == 0:
                    tiles_rgb.paste(_limpar_fundo_transparente(bloco.copy(), bg, PALETA_FASE1[0]), (0, 96))
                    achou["pedra_q"] = True

    tiles_p = mapear_para_paleta(tiles_rgb, PALETA_FASE1, indice_transparente=None)
    tiles_p.save("res/tiles_fase1.png")
