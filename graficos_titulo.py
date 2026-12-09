import os
from PIL import Image

FONTE_TITULO_8X8 = {
    'H': [
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XXXXXXXX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "........",
    ],
    'B': [
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "........",
    ],
    'E': [
        "XXXXXXXX",
        "XX......",
        "XX......",
        "XXXXXX..",
        "XX......",
        "XX......",
        "XXXXXXXX",
        "........",
    ],
    'I': [
        ".XXXXXX.",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        ".XXXXXX.",
        "........",
    ],
    'R': [
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "XX..XX..",
        "XX...XX.",
        "XX....XX",
        "........",
    ],
    'A': [
        "..XXXX..",
        ".XX..XX.",
        "XX....XX",
        "XXXXXXXX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "........",
    ],
    '2': [
        ".XXXXXX.",
        "XX....XX",
        "......XX",
        "..XXXXX.",
        ".XX.....",
        "XX......",
        "XXXXXXXX",
        "........",
    ],
    '0': [
        ".XXXXXX.",
        "XX...XXX",
        "XX..XXXX",
        "XX.XX.XX",
        "XXXX..XX",
        "XXX...XX",
        ".XXXXXX.",
        "........",
    ],
    '6': [
        ".XXXXXX.",
        "XX......",
        "XX......",
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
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


def _desenhar_palavra(px, palavra, x0, y0, cor_idx, passo_x=7):
    for idx_ch, ch in enumerate(palavra):
        glif = FONTE_TITULO_8X8[ch]
        gx = x0 + idx_ch * passo_x
        for dy, linha in enumerate(glif):
            for dx, bit in enumerate(linha):
                if bit == 'X' and 0 <= gx + dx < 320 and 0 <= y0 + dy < 224:
                    px[gx + dx, y0 + dy] = cor_idx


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

    # Alinha 'H' de HBEIRA diretamente sob 'S' de SEGA (x = 166) e '2026' sob '1986' (x = 208)
    y_texto = 207
    _desenhar_palavra(px, "HBEIRA", 166, y_texto, idx_preto, passo_x=6)
    _desenhar_palavra(px, "2026", 208, y_texto, idx_preto, passo_x=8)

    tela.save(destino)
