import os
from collections import deque
from PIL import Image

PALETA_FASE1 = [
    (0, 85, 255),     # 0: Azul ceu Master System
    (0, 0, 0),        # 1: Preto
    (0, 170, 0),      # 2: Verde grama escuro
    (85, 255, 85),    # 3: Verde grama claro
    (170, 85, 0),     # 4: Marrom terra
    (85, 0, 0),       # 5: Marrom escuro
    (255, 170, 85),   # 6: Bege claro / pedra
    (255, 255, 0),    # 7: Amarelo bloco ? / dinheiro
    (255, 170, 0),    # 8: Laranja sombra
    (255, 255, 255),  # 9: Branco nuvem
    (170, 170, 255),  # 10: Azul claro nuvem
    (0, 170, 255),    # 11: Azul agua
    (170, 0, 170),    # 12: Roxo caveira
    (0, 85, 0),       # 13: Verde musgo escuro (alga)
    (255, 85, 85),    # 14: Vermelho detalhe
    (255, 255, 255),  # 15: Branco puro texto HUD
]

PALETA_INIMIGOS = [
    (255, 0, 255),    # 0: Transparente
    (0, 0, 0),        # 1: Preto contorno
    (0, 170, 0),      # 2: Verde passaro
    (255, 255, 85),   # 3: Amarelo bico / barriga / peixe
    (255, 0, 0),      # 4: Vermelho olho / polvo
    (255, 255, 255),  # 5: Branco Onigiri / olho
    (0, 85, 0),       # 6: Verde escuro alga Onigiri
    (255, 170, 0),    # 7: Laranja peixe-assassino
    (255, 85, 170),   # 8: Rosa brilho polvo
] + [(0, 0, 0)] * 7


def mapear_para_paleta(img_rgb, paleta_lista, indice_transparente=None):
    w, h = img_rgb.size
    out = Image.new("P", (w, h), 0)
    pal_flat = [c for cor in paleta_lista for c in cor] + [0] * (768 - len(paleta_lista) * 3)
    out.putpalette(pal_flat)
    px_in = img_rgb.load()
    px_out = out.load()
    cor_bg = px_in[0, 0]

    for y in range(h):
        for x in range(w):
            r, g, b = px_in[x, y]
            if indice_transparente is not None and abs(r - cor_bg[0]) < 25 and abs(g - cor_bg[1]) < 25 and abs(b - cor_bg[2]) < 25:
                px_out[x, y] = indice_transparente
                continue
            melhor_idx = 1
            melhor_dist = 999999
            for idx, (pr, pg, pb) in enumerate(paleta_lista):
                if (indice_transparente is not None and idx == indice_transparente) or idx == 15:
                    continue
                dist = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
                if dist < melhor_dist:
                    melhor_dist = dist
                    melhor_idx = idx
            px_out[x, y] = melhor_idx
    return out


def extrair_sprites_folha(caminho):
    if not os.path.exists(caminho):
        return []
    img = Image.open(caminho).convert("RGB")
    cor_bg = img.getpixel((0, 0))
    px = img.load()
    W, H = img.size
    vis = [[False] * W for _ in range(H)]
    objetos = []

    def fundo(c):
        return abs(c[0] - cor_bg[0]) < 30 and abs(c[1] - cor_bg[1]) < 30 and abs(c[2] - cor_bg[2]) < 30

    for y in range(H):
        for x in range(W):
            if not vis[y][x] and not fundo(px[x, y]):
                fila = deque([(x, y)])
                vis[y][x] = True
                pixels = []
                x0, x1, y0, y1 = x, x, y, y
                while fila:
                    cx, cy = fila.popleft()
                    pixels.append((cx, cy, px[cx, cy]))
                    if cx < x0: x0 = cx
                    if cx > x1: x1 = cx
                    if cy < y0: y0 = cy
                    if cy > y1: y1 = cy
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < H and not vis[ny][nx] and not fundo(px[nx, ny]):
                                vis[ny][nx] = True
                                fila.append((nx, ny))
                if (x1 - x0 + 1) >= 12 and (y1 - y0 + 1) >= 12:
                    objetos.append({"box": (x0, y0, x1, y1), "pixels": pixels})
    return objetos


def colar_centralizado(destino, obj, slot_x, slot_y, slot_w, slot_h):
    x0, y0, x1, y1 = obj["box"]
    rw, rh = x1 - x0 + 1, y1 - y0 + 1
    ox = slot_x + max(0, (slot_w - rw) // 2)
    oy = slot_y + max(0, (slot_h - rh) // 2)
    dpx = destino.load()
    for px_x, px_y, rgb in obj["pixels"]:
        tx = ox + (px_x - x0)
        ty = oy + (px_y - y0)
        if slot_x <= tx < slot_x + slot_w and slot_y <= ty < slot_y + slot_h:
            dpx[tx, ty] = rgb
