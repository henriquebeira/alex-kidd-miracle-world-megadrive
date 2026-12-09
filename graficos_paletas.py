from PIL import Image

PALETA_FASE1 = [
    (0, 112, 236),    # 0: Azul ceu / transparente
    (0, 0, 0),        # 1: Preto contorno
    (0, 168, 0),      # 2: Verde grama
    (128, 208, 16),   # 3: Verde claro
    (168, 80, 0),     # 4: Marrom terra
    (120, 48, 0),     # 5: Marrom escuro
    (216, 128, 48),   # 6: Marrom claro pedra
    (248, 216, 0),    # 7: Amarelo bloco ?
    (216, 128, 0),    # 8: Laranja sombra
    (255, 255, 255),  # 9: Branco puro (Saco de Dinheiro / Brilho)
    (164, 228, 252),  # 10: Azul claro nuvem / cinza claro
    (0, 80, 184),     # 11: Azul agua
    (224, 0, 0),      # 12: Vermelho vivo (SHOP / Bolas Vermelhas)
    (248, 168, 0),    # 13: Dourado brilho
    (248, 112, 248),  # 14: Rosa/Magenta do "?" original (PRIZE)
    (255, 255, 255),  # 15: Branco texto VDP_drawText (MONEY)
]

PALETA_ALEX = [
    (255, 0, 255),    # 0: Magenta transparente
    (0, 0, 0),        # 1: Preto contorno
    (224, 0, 0),      # 2: Vermelho macacao
    (248, 184, 112),  # 3: Pele rosto/mao
    (112, 64, 0),     # 4: Castanho cabelo
    (0, 64, 216),     # 5: Azul bota/detalhe
    (255, 255, 255),  # 6: Branco olho/faixa
    (248, 128, 0),    # 7: Laranja sombra
    (160, 0, 0),      # 8: Vermelho escuro
    (176, 112, 48),   # 9: Pele sombra
    (64, 32, 0),      # 10: Castanho escuro
    (0, 168, 248),    # 11: Azul claro
    (248, 216, 0),    # 12: Amarelo
    (0, 168, 0),      # 13: Verde
    (192, 192, 192),  # 14: Cinza claro
    (96, 96, 96),     # 15: Cinza escuro
]

PALETA_INIMIGOS = [
    (255, 0, 255),    # 0: Magenta transparente
    (0, 0, 0),        # 1: Preto contorno
    (0, 168, 0),      # 2: Verde
    (248, 216, 0),    # 3: Amarelo
    (224, 0, 0),      # 4: Vermelho
    (255, 255, 255),  # 5: Branco
    (248, 128, 0),    # 6: Laranja
    (128, 208, 16),   # 7: Verde claro
    (0, 80, 184),     # 8: Azul
    (168, 80, 0),     # 9: Marrom
    (248, 184, 112),  # 10: Pele
    (160, 0, 0),      # 11: Vermelho escuro
    (0, 112, 0),      # 12: Verde escuro
    (164, 228, 252),  # 13: Azul claro
    (128, 128, 128),  # 14: Cinza
    (64, 64, 64),     # 15: Cinza escuro
]


def _distancia_cor(c1, c2):
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    return dr * dr + dg * dg + db * db


def mapear_para_paleta(img_rgb, paleta, indice_transparente=0):
    W, H = img_rgb.size
    img_p = Image.new("P", (W, H), 0)
    pal_flat = [c for cor in paleta for c in cor] + [0] * (768 - len(paleta) * 3)
    img_p.putpalette(pal_flat)

    px_src = img_rgb.load()
    px_dst = img_p.load()
    cor_transp = paleta[indice_transparente] if indice_transparente is not None else None
    cache = {}

    for y in range(H):
        for x in range(W):
            cor = px_src[x, y]
            if cor in cache:
                px_dst[x, y] = cache[cor]
                continue

            if cor_transp is not None and _distancia_cor(cor, cor_transp) < 900:
                idx = indice_transparente
            else:
                melhor_idx = 1 if indice_transparente == 0 else 0
                melhor_dist = 10**9
                inicio = 1 if indice_transparente == 0 else 0
                for i in range(inicio, len(paleta)):
                    d = _distancia_cor(cor, paleta[i])
                    if d < melhor_dist:
                        melhor_dist = d
                        melhor_idx = i
                idx = melhor_idx

            cache[cor] = idx
            px_dst[x, y] = idx

    return img_p
