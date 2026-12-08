from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta

# Mapa de cores por caractere para sprites 16x16 pixel-perfect:
# . = 0 (ceu)     K = 1 (preto)      G = 2 (verde escuro)  L = 3 (verde claro)
# M = 4 (marrom)  S = 5 (marrom esc) B = 6 (bege claro)    Y = 7 (amarelo)
# O = 8 (laranja) W = 9 (branco)     C = 10 (azul claro)   A = 11 (agua)
# R = 12 (roxo)   E = 13 (musgo esc) V = 14 (vermelho)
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


def preparar_tiles_fase1():
    pal_flat = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
    tiles_p = Image.new("P", (16, 160), 0)
    tiles_p.putpalette(pal_flat)
    px = tiles_p.load()

    # Bloco 0 (0..15): Ceu azul (ja preenchido com 0)
    _desenhar_grade_16x16(tiles_p, 16, TILE_GRAMA)
    _desenhar_grade_16x16(tiles_p, 32, TILE_TERRA)
    _desenhar_grade_16x16(tiles_p, 48, TILE_INTERROGACAO)

    # Bloco 4 (64..79): Nuvem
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

    # Bloco 5 (80..95): Saco de Dinheiro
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

    _desenhar_grade_16x16(tiles_p, 96, TILE_PEDRA_QUEBRAVEL)

    # Bloco 7 (112..127): Agua com bolhinhas sutis
    for y in range(112, 128):
        for x in range(16):
            px[x, y] = 11
    px[3, 115] = 9
    px[11, 121] = 9

    _desenhar_grade_16x16(tiles_p, 128, TILE_ALGA_CORAL)
    _desenhar_grade_16x16(tiles_p, 144, TILE_CAVEIRA)

    tiles_p.save("res/tiles_fase1.png")

