import os
from collections import deque
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

def _extrair_blocos_grade_enemies(img):
    W, H = img.size
    px = img.load()
    # Na folha enemies_orig.png, cada sprite tem uma caixa cinza escura (~95,95,95) sobre fundo bege (~165,160,130)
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
                # Ignora letras de texto pequenas (< 14px) e pega os blocos de sprite (16x16, 16x24, 24x24)
                if (x1 - x0 + 1) >= 15 and (y1 - y0 + 1) >= 15 and (x1 - x0 + 1) <= 60:
                    caixas.append((x0, y0, x1, y1))
    return caixas

def _colar_sprite_limpo(destino_rgb, img_src, box, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    # Se duas frames estiverem coladas na mesma caixa cinza (ex: 32x16), corta a primeira metade
    if rw >= 30 and rh <= 26:
        recorte = recorte.crop((0, 0, rw // 2, rh))
        rw, rh = recorte.size

    cor_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()
    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (24 - rh) // 2)
    dpx = destino_rgb.load()

    for y in range(min(24, rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            # Remove a caixa cinza interna (~95,95,95) tornando-a transparente (PALETA_INIMIGOS[0])
            if abs(r - cor_caixa[0]) < 15 and abs(g - cor_caixa[1]) < 15 and abs(b - cor_caixa[2]) < 15:
                continue
            dpx[ox + x, oy + y] = (r, g, b)

def preparar_sprites_inimigos():
    bg_rosa = PALETA_INIMIGOS[0]
    spr_rgb = Image.new("RGB", (72, 72), bg_rosa)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        caixas = _extrair_blocos_grade_enemies(enem)

        # 1. MONSTER BIRD (topo da folha, y < 8% de H)
        birds = sorted([c for c in caixas if c[1] < H * 0.08 and c[0] < W * 0.5], key=lambda c: c[0])
        if birds:
            b0 = birds[0]
            bw = b0[2] - b0[0] + 1
            if bw >= 30:
                mid = b0[0] + bw // 2
                _colar_sprite_limpo(spr_rgb, enem, (b0[0], b0[1], mid - 1, b0[3]), 0, 0)
                _colar_sprite_limpo(spr_rgb, enem, (mid, b0[1], b0[2], b0[3]), 24, 0)
            else:
                _colar_sprite_limpo(spr_rgb, enem, birds[0], 0, 0)
                _colar_sprite_limpo(spr_rgb, enem, birds[min(1, len(birds) - 1)], 24, 0)

        # 2. KILLER FISH (peixe verde na faixa y ~ 35%..45% de H)
        fishes = sorted([c for c in caixas if H * 0.34 <= c[1] <= H * 0.44 and c[0] < W * 0.5], key=lambda c: c[0])
        if fishes:
            f0 = fishes[0]
            fw = f0[2] - f0[0] + 1
            if fw >= 30:
                mid = f0[0] + fw // 2
                _colar_sprite_limpo(spr_rgb, enem, (f0[0], f0[1], mid - 1, f0[3]), 0, 24)
                _colar_sprite_limpo(spr_rgb, enem, (mid, f0[1], f0[2], f0[3]), 24, 24)
                _colar_sprite_limpo(spr_rgb, enem, (f0[0], f0[1], mid - 1, f0[3]), 48, 24)
            else:
                for i in range(3):
                    _colar_sprite_limpo(spr_rgb, enem, fishes[min(i, len(fishes) - 1)], i * 24, 24)

        # 3. OCTOPUS (polvo vermelho na base, y > 85% de H)
        octos = sorted([c for c in caixas if c[1] > H * 0.85 and c[0] < W * 0.45], key=lambda c: c[0])
        if octos:
            o0 = octos[0]
            ow = o0[2] - o0[0] + 1
            if ow >= 30:
                mid = o0[0] + ow // 2
                _colar_sprite_limpo(spr_rgb, enem, (o0[0], o0[1], mid - 1, o0[3]), 0, 48)
                _colar_sprite_limpo(spr_rgb, enem, (mid, o0[1], o0[2], o0[3]), 24, 48)
                _colar_sprite_limpo(spr_rgb, enem, (o0[0], o0[1], mid - 1, o0[3]), 48, 48)
            else:
                for i in range(3):
                    _colar_sprite_limpo(spr_rgb, enem, octos[min(i, len(octos) - 1)], i * 24, 48)

    # 4. ONIGIRI original extraido de items_orig.png (icone JA na barra inferior de itens)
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
                # O Onigiri tem formato triangular branco com alga preta na base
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
