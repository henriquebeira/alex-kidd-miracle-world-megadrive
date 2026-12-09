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
    caminho = "res/title_screen.png"
    if not os.path.exists(caminho):
        return

    img = Image.open(caminho)
    if img.mode != "P":
        img = img.convert("P", palette=Image.ADAPTIVE, colors=16)

    W, H = img.size
    px = img.load()
    idx_fundo = px[0, 0]
    idx_preto = _encontrar_indice_preto(img)

    texto = "HBEIRA 2026"
    passo_x = 9
    largura_total = len(texto) * passo_x - 1
    # Centralizado exatamente abaixo de "© SEGA 1986" (coluna X ~ 142..241)
    inicio_x = 192 - (largura_total // 2)
    inicio_y = 205

    # Limpa a faixa caso o script rode mais de uma vez
    for y in range(inicio_y - 1, min(H, inicio_y + 9)):
        for x in range(inicio_x - 2, min(W, inicio_x + largura_total + 2)):
            px[x, y] = idx_fundo

    for idx_ch, ch in enumerate(texto):
        glif = FONTE_TITULO_8X8.get(ch, FONTE_TITULO_8X8[' '])
        gx = inicio_x + idx_ch * passo_x
        for dy, linha in enumerate(glif):
            for dx, bit in enumerate(linha):
                if bit == 'X' and 0 <= gx + dx < W and 0 <= inicio_y + dy < H:
                    px[gx + dx, inicio_y + dy] = idx_preto

    img.save(caminho)
