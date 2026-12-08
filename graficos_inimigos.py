import os
from collections import deque
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

def _extrair_caixas_enemies(img):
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
                if (x1 - x0 + 1) >= 15 and (y1 - y0 + 1) >= 15 and (x1 - x0 + 1) <= 65:
                    caixas.append((x0, y0, x1, y1))
    return caixas

def _colar_quadro_enemies(spr_rgb, img_src, box, metade_idx, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    # Se os 2 frames estiverem na mesma caixa cinza (ex: 32x16 ou 48x24), divide ao meio
    if rw >= 30 and rh <= 28:
        meio = rw // 2
        recorte = recorte.crop((metade_idx * meio, 0, (metade_idx + 1) * meio, rh))
        rw, rh = recorte.size

    cor_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()
    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (24 - rh) // 2)
    dpx = spr_rgb.load()

    for y in range(24):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

    for y in range(min(24, rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            # Remove a caixa cinza escura interna (~95,95,95)
            if abs(r - cor_caixa[0]) < 15 and abs(g - cor_caixa[1]) < 15 and abs(b - cor_caixa[2]) < 15:
                continue
            dpx[ox + x, oy + y] = (r, g, b)

def preparar_sprites_inimigos():
    bg_rosa = PALETA_INIMIGOS[0]
    spr_rgb = Image.new("RGB", (72, 72), bg_rosa)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        caixas = _extrair_caixas_enemies(enem)

        # 1. MONSTER BIRD (linha 0: topo absoluto, y < 7% de H)
        birds = sorted([c for c in caixas if c[1] < H * 0.07 and c[0] < W * 0.5], key=lambda c: c[0])
        if birds:
            topo_b = min(c[1] for c in birds)
            birds = [c for c in birds if abs(c[1] - topo_b) <= 4]
            for i in range(2):
                b = birds[min(i, len(birds) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, b, i if len(birds) == 1 else 0, i * 24, 0)

        # 2. SMALL FISH (linha 1: peixinho verde redondo logo abaixo dos 4 primeiros inimigos, y ~ 16%..23% de H)
        small_fishes = sorted([c for c in caixas if H * 0.15 <= c[1] <= H * 0.23 and c[0] < W * 0.45], key=lambda c: c[0])
        if small_fishes:
            topo_sf = min(c[1] for c in small_fishes)
            small_fishes = [c for c in small_fishes if abs(c[1] - topo_sf) <= 4]
            for i in range(2):
                sf = small_fishes[min(i, len(small_fishes) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, sf, i if len(small_fishes) == 1 else 0, i * 24, 24)
            _colar_quadro_enemies(spr_rgb, enem, small_fishes[0], 0, 48, 24)

        # 3. MERMAN (linha 2: mini-boss verde com peito amarelo, altura >= 22px, y ~ 45%..56% de H)
        mermen = sorted([c for c in caixas if H * 0.44 <= c[1] <= H * 0.57 and (c[3] - c[1] + 1) >= 21 and c[0] < W * 0.45], key=lambda c: c[0])
        if mermen:
            topo_m = min(c[1] for c in mermen)
            mermen = [c for c in mermen if abs(c[1] - topo_m) <= 4]
            for i in range(2):
                mm = mermen[min(i, len(mermen) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, mm, i if len(mermen) == 1 else 0, i * 24, 48)
            _colar_quadro_enemies(spr_rgb, enem, mermen[0], 0, 48, 48)

    # 4. ONIGIRI original extraido de items_orig.png
    if os.path.exists("res/items_orig.png"):
        itens = Image.open("res/items_orig.png").convert("RGB")
        iw, ih = itens.size
        bg_it = itens.getpixel((0, 0))
        achou_onigiri = False
        for y in range(int(ih * 0.72), int(ih * 0.86)):
            if achou_onigiri:
                break
            for x in range(int(iw * 0.25), int(iw * 0.55)):
                bloco = itens.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                brancos = sum(1 for r, g, b in pxs if r > 230 and g > 230 and b > 230)
                pretos = sum(1 for r, g, b in pxs if r < 30 and g < 30 and b < 30)
                if 70 <= brancos <= 125 and 35 <= pretos <= 80:
                    bpx = bloco.load()
                    dpx = spr_rgb.load()
                    for by in range(16):
                        for bx in range(16):
                            r, g, b = bpx[bx, by]
                            if abs(r - bg_it[0]) < 15 and abs(g - bg_it[1]) < 15 and abs(b - bg_it[2]) < 15:
                                continue
                            dpx[48 + 4 + bx, 4 + by] = (r, g, b)
                    achou_onigiri = True
                    break

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
