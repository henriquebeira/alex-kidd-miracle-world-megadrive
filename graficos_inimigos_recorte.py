from collections import deque
from graficos_paletas import PALETA_INIMIGOS


def extrair_caixas_folha(img, min_w=14, min_h=12, max_w=65):
    W, H = img.size
    px = img.load()
    bg_ext = px[0, 0]
    vis = [[False] * W for _ in range(H)]
    caixas = []

    def eh_fundo_bege(c):
        return abs(c[0] - bg_ext[0]) < 20 and abs(c[1] - bg_ext[1]) < 20 and abs(c[2] - bg_ext[2]) < 20

    for y in range(H):
        for x in range(W):
            if not vis[y][x] and not eh_fundo_bege(px[x, y]):
                fila = deque([(x, y)])
                vis[y][x] = True
                x0, x1, y0, y1 = x, x, y, y
                while fila:
                    cx, cy = fila.popleft()
                    if cx < x0: x0 = cx
                    if cx > x1: x1 = cx
                    if cy < y0: y0 = cy
                    if cy > y1: y1 = cy
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < H and not vis[ny][nx] and not eh_fundo_bege(px[nx, ny]):
                                vis[ny][nx] = True
                                fila.append((nx, ny))
                rw = x1 - x0 + 1
                rh = y1 - y0 + 1
                if min_w <= rw <= max_w and rh >= min_h:
                    caixas.append((x0, y0, x1, y1))
    return caixas


def contar_cores_caixa(img, box):
    x0, y0, x1, y1 = box
    rec = img.crop((x0, y0, x1 + 1, y1 + 1))
    pxs = list(rec.getdata())
    verdes = sum(1 for r, g, b in pxs if g > r + 20 and g > b + 20)
    amarelos = sum(1 for r, g, b in pxs if r > 170 and g > 170 and b < 90)
    laranjas = sum(1 for r, g, b in pxs if r > 180 and 70 <= g <= 170 and b < 70)
    vermelhos = sum(1 for r, g, b in pxs if r > 140 and g < 70 and b < 70)
    return verdes, amarelos, laranjas, vermelhos


def colar_quadro_slot(spr_rgb, img_src, box, metade_idx, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    if rw >= 30 and rh <= 36:
        meio = rw // 2
        recorte = recorte.crop((metade_idx * meio, 0, (metade_idx + 1) * meio, rh))
        rw, rh = recorte.size

    cor_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()
    dpx = spr_rgb.load()

    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (32 - rh) // 2)

    for y in range(min(32, rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            if abs(r - cor_caixa[0]) < 15 and abs(g - cor_caixa[1]) < 15 and abs(b - cor_caixa[2]) < 15:
                continue
            dpx[ox + x, oy + y] = (r, g, b)
