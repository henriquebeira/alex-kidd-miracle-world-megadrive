import os
from PIL import Image, ImageDraw

FONTE_TITULO_8X8 = {
    'H': ["XX....XX", "XX....XX", "XX....XX", "XXXXXXXX", "XX....XX", "XX....XX", "XX....XX", "........"],
    'B': ["XXXXXXX.", "XX....XX", "XX....XX", "XXXXXXX.", "XX....XX", "XX....XX", "XXXXXXX.", "........"],
    'E': ["XXXXXXXX", "XX......", "XX......", "XXXXXX..", "XX......", "XX......", "XXXXXXXX", "........"],
    'I': [".XXXXXX.", "...XX...", "...XX...", "...XX...", "...XX...", "...XX...", ".XXXXXX.", "........"],
    'R': ["XXXXXXX.", "XX....XX", "XX....XX", "XXXXXXX.", "XX..XX..", "XX...XX.", "XX....XX", "........"],
    'A': ["..XXXX..", ".XX..XX.", "XX....XX", "XXXXXXXX", "XX....XX", "XX....XX", "XX....XX", "........"],
    'L': ["XX......", "XX......", "XX......", "XX......", "XX......", "XX......", "XXXXXXXX", "........"],
    'X': ["XX....XX", ".XX..XX.", "..XXXX..", "...XX...", "..XXXX..", ".XX..XX.", "XX....XX", "........"],
    'K': ["XX...XX.", "XX..XX..", "XX.XX...", "XXXX....", "XX.XX...", "XX..XX..", "XX...XX.", "........"],
    'D': ["XXXXXX..", "XX...XX.", "XX....XX", "XX....XX", "XX....XX", "XX...XX.", "XXXXXX..", "........"],
    'N': ["XX....XX", "XXX...XX", "XXXX..XX", "XX.XX.XX", "XX..XXXX", "XX...XXX", "XX....XX", "........"],
    'M': ["XX....XX", "XXX..XXX", "XXXXXXXX", "XX.XX.XX", "XX....XX", "XX....XX", "XX....XX", "........"],
    'C': [".XXXXXX.", "XX....XX", "XX......", "XX......", "XX......", "XX....XX", ".XXXXXX.", "........"],
    'W': ["XX....XX", "XX....XX", "XX....XX", "XX.XX.XX", "XXXXXXXX", "XXX..XXX", "XX....XX", "........"],
    'O': [".XXXXXX.", "XX....XX", "XX....XX", "XX....XX", "XX....XX", "XX....XX", ".XXXXXX.", "........"],
    'P': ["XXXXXXX.", "XX....XX", "XX....XX", "XXXXXXX.", "XX......", "XX......", "XX......", "........"],
    'U': ["XX....XX", "XX....XX", "XX....XX", "XX....XX", "XX....XX", "XX....XX", ".XXXXXX.", "........"],
    'S': [".XXXXXX.", "XX....XX", "XX......", ".XXXXXX.", "......XX", "XX....XX", ".XXXXXX.", "........"],
    'T': ["XXXXXXXX", "...XX...", "...XX...", "...XX...", "...XX...", "...XX...", "...XX...", "........"],
    'G': [".XXXXXX.", "XX....XX", "XX......", "XX..XXXX", "XX....XX", "XX....XX", ".XXXXXX.", "........"],
    '2': [".XXXXXX.", "XX....XX", "......XX", "..XXXXX.", ".XX.....", "XX......", "XXXXXXXX", "........"],
    '0': [".XXXXXX.", "XX...XXX", "XX..XXXX", "XX.XX.XX", "XXXX..XX", "XXX...XX", ".XXXXXX.", "........"],
    '6': [".XXXXXX.", "XX......", "XX......", "XXXXXXX.", "XX....XX", "XX....XX", ".XXXXXX.", "........"],
    '1': ["...XX...", ".XXXX...", "...XX...", "...XX...", "...XX...", "...XX...", ".XXXXXX.", "........"],
    '9': [".XXXXXX.", "XX....XX", "XX....XX", ".XXXXXXX", "......XX", "XX....XX", ".XXXXXX.", "........"],
    '8': [".XXXXXX.", "XX....XX", "XX....XX", ".XXXXXX.", "XX....XX", "XX....XX", ".XXXXXX.", "........"],
    '©': [".XXXXXX.", "XX....XX", "XX.XXX.X", "XX.X...X", "XX.XXX.X", "XX....XX", ".XXXXXX.", "........"],
    ' ': ["........", "........", "........", "........", "........", "........", "........", "........"],
}


def _desenhar_texto_8x8(px, W, H, texto, x0, y0, cor_idx, passo_x=8):
    for idx_ch, ch in enumerate(texto):
        glif = FONTE_TITULO_8X8.get(ch, FONTE_TITULO_8X8[' '])
        gx = x0 + idx_ch * passo_x
        for dy, linha in enumerate(glif):
            for dx, bit in enumerate(linha):
                if bit == 'X' and 0 <= gx + dx < W and 0 <= y0 + dy < H:
                    px[gx + dx, y0 + dy] = cor_idx


def _criar_tela_titulo_base(caminho):
    # Cria imagem 320x224 indexada de 16 cores (PAL0 da tela titulo)
    paleta = [
        (255, 248, 184),  # 0: Creme fundo
        (0, 0, 0),        # 1: Preto texto/contorno
        (224, 0, 0),      # 2: Vermelho logo ALEX KIDD
        (0, 168, 0),      # 3: Verde sombra logo / grama
        (0, 80, 216),     # 4: Azul escuro quadros / SEGA
        (0, 168, 248),    # 5: Azul claro agua
        (248, 216, 0),    # 6: Amarelo
        (255, 255, 255),  # 7: Branco nuvens
        (168, 80, 0),     # 8: Marrom pedra
        (248, 184, 112),  # 9: Pele
    ] + [(0, 0, 0)] * 6

    img = Image.new("P", (320, 224), 0)
    pal_flat = [c for cor in paleta for c in cor]
    img.putpalette(pal_flat)
    d = ImageDraw.Draw(img)

    # 4 quadros decorativos ao redor do logotipo (fiel a tela titulo original)
    d.rectangle([42, 24, 90, 72], fill=4, outline=1)
    d.rectangle([68, 25, 89, 71], fill=8, outline=1)
    d.ellipse([47, 42, 65, 60], fill=5, outline=1)

    d.rectangle([184, 24, 278, 72], fill=5, outline=1)
    d.rectangle([42, 88, 120, 198], fill=4, outline=1)
    d.polygon([(80, 197), (98, 148), (119, 148), (119, 197)], fill=8, outline=1)

    d.rectangle([136, 140, 232, 168], fill=4, outline=1)
    d.rectangle([137, 158, 231, 167], fill=5)

    d.rectangle([244, 88, 278, 198], fill=4, outline=1)
    d.ellipse([250, 165, 275, 182], fill=7)

    # Logotipo grande "ALEX KIDD" com sombra verde e contorno preto
    px = img.load()
    for sx, sy, cor in [(106, 44, 3), (105, 43, 1), (104, 42, 2)]:
        for esc_y in range(2):
            for esc_x in range(2):
                _desenhar_texto_8x8(px, 320, 224, "ALEX", sx + esc_x, sy + esc_y, cor, passo_x=16)
    for sx, sy, cor in [(122, 92, 3), (121, 91, 1), (120, 90, 2)]:
        for esc_y in range(2):
            for esc_x in range(2):
                _desenhar_texto_8x8(px, 320, 224, "KIDD", sx + esc_x, sy + esc_y, cor, passo_x=16)

    _desenhar_texto_8x8(px, 320, 224, "IN", 174, 62, 2, passo_x=8)
    _desenhar_texto_8x8(px, 320, 224, "MIRACLE", 182, 74, 2, passo_x=8)
    _desenhar_texto_8x8(px, 320, 224, "WORLD", 198, 86, 2, passo_x=8)

    # PUSH START BUTTON e © SEGA 1986
    _desenhar_texto_8x8(px, 320, 224, "PUSH START BUTTON", 136, 178, 1, passo_x=8)
    _desenhar_texto_8x8(px, 320, 224, "©", 148, 192, 1, passo_x=8)
    _desenhar_texto_8x8(px, 320, 224, "SEGA", 164, 192, 4, passo_x=8)
    _desenhar_texto_8x8(px, 320, 224, "1986", 204, 192, 1, passo_x=8)

    img.save(caminho)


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
        # Procura qualquer imagem de titulo original na pasta res/ antes de gerar a base
        for candidato in ("res/title_orig.png", "res/titulo_orig.png"):
            if os.path.exists(candidato):
                Image.open(candidato).save(caminho)
                break
        if not os.path.exists(caminho):
            _criar_tela_titulo_base(caminho)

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
    inicio_x = 192 - (largura_total // 2)
    inicio_y = 205

    for y in range(inicio_y - 1, min(H, inicio_y + 9)):
        for x in range(inicio_x - 2, min(W, inicio_x + largura_total + 2)):
            px[x, y] = idx_fundo

    _desenhar_texto_8x8(px, W, H, texto, inicio_x, inicio_y, idx_preto, passo_x=passo_x)
    img.save(caminho)
