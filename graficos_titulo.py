import os
from PIL import Image

# Glifos 7x7 em grade 8x8 (1px de espacamento garantido a direita, identico a fonte original da Sega)
FONTE_TITULO_8X8 = {
    'H': [
        "XX...XX.",
        "XX...XX.",
        "XX...XX.",
        "XXXXXXX.",
        "XX...XX.",
        "XX...XX.",
        "XX...XX.",
        "........",
    ],
    'B': [
        "XXXXXX..",
        "XX...XX.",
        "XX...XX.",
        "XXXXXX..",
        "XX...XX.",
        "XX...XX.",
        "XXXXXX..",
        "........",
    ],
    'E': [
        "XXXXXXX.",
        "XX......",
        "XX......",
        "XXXXX...",
        "XX......",
        "XX......",
        "XXXXXXX.",
        "........",
    ],
    'I': [
        ".XXXXX..",
        "...X....",
        "...X....",
        "...X....",
        "...X....",
        "...X....",
        ".XXXXX..",
        "........",
    ],
    'R': [
        "XXXXXX..",
        "XX...XX.",
        "XX...XX.",
        "XXXXXX..",
        "XX..XX..",
        "XX...XX.",
        "XX...XX.",
        "........",
    ],
    'A': [
        "..XXX...",
        ".XX.XX..",
        "XX...XX.",
        "XXXXXXX.",
        "XX...XX.",
        "XX...XX.",
        "XX...XX.",
        "........",
    ],
    '2': [
        ".XXXXX..",
        "XX...XX.",
        ".....XX.",
        "..XXXX..",
        ".XX.....",
        "XX......",
        "XXXXXXX.",
        "........",
    ],
    '0': [
        ".XXXXX..",
        "XX..XXX.",
        "XX.XXXX.",
        "XX.X.XX.",
        "XXXX.XX.",
        "XXX..XX.",
        ".XXXXX..",
        "........",
    ],
    '6': [
        ".XXXXX..",
        "XX......",
        "XX......",
        "XXXXXX..",
        "XX...XX.",
        "XX...XX.",
        ".XXXXX..",
        "........",
    ],
    ' ': [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ],
}


def _encontrar_indice_preto(img_p):
    pal = img_p.getpalette() or []
    melhor_idx = 1
    melhor_soma = 10**9
    for i in range(min(16, len(pal) // 3)):
        r, g, b = pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]
        soma = r + g + b
        if soma < melhor_soma:
            melhor_soma = soma
            melhor_idx = i
    return melhor_idx


def personalizar_tela_titulo():
    origem = "res/title_orig.png"
    destino = "res/title_screen.png"

    if not os.path.exists(origem):
        return

    orig = Image.open(origem)
    if orig.mode != "P":
        orig = orig.convert("P", palette=Image.ADAPTIVE, colors=16)

    ow, oh = orig.size
    idx_fundo = orig.getpixel((0, 0))

    tela = Image.new("P", (320, 224), idx_fundo)
    tela.putpalette(orig.getpalette())
    ox = max(0, (320 - ow) // 2)
    oy = max(0, (224 - oh) // 2)
    tela.paste(orig, (ox, oy))

    px = tela.load()
    idx_preto = _encontrar_indice_preto(tela)

    # Na tela 320x224 (ox=32):
    # - O 'S' de 'SEGA' inicia exatamente em x = ox + 136 (x = 168)
    # - O '1986' inicia exatamente em x = ox + 184 (x = 216)
    # Com passo de 8px: "HBEIRA" (6 letras = 48px) vai de x=168 ate x=215,
    # e "2026" inicia exatamente em x=216!
    texto = "HBEIRA 2026"
    passo_x = 8
    inicio_x = ox + 136
    inicio_y = oy + 189

    for idx_ch, ch in enumerate(texto):
        glif = FONTE_TITULO_8X8.get(ch, FONTE_TITULO_8X8[' '])
        gx = inicio_x + idx_ch * passo_x
        for dy, linha in enumerate(glif):
            for dx, bit in enumerate(linha):
                if bit == 'X' and 0 <= gx + dx < 320 and 0 <= inicio_y + dy < 224:
                    px[gx + dx, inicio_y + dy] = idx_preto

    tela.save(destino)
