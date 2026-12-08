import os
from collections import deque
from PIL import Image, ImageDraw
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
                rw = x1 - x0 + 1
                rh = y1 - y0 + 1
                if rw >= 15 and rh >= 15 and rw <= 65:
                    caixas.append((x0, y0, x1, y1))
    return caixas


def _contar_cores_caixa(img, box):
    x0, y0, x1, y1 = box
    rec = img.crop((x0, y0, x1 + 1, y1 + 1))
    pxs = list(rec.getdata())
    verdes = sum(1 for r, g, b in pxs if g > r + 25 and g > b + 25)
    amarelos = sum(1 for r, g, b in pxs if r > 180 and g > 180 and b < 90)
    laranjas = sum(1 for r, g, b in pxs if r > 180 and 70 <= g <= 170 and b < 70)
    vermelhos = sum(1 for r, g, b in pxs if r > 190 and g < 60 and b < 60)
    return verdes, amarelos, laranjas, vermelhos


def _colar_quadro_enemies(spr_rgb, img_src, box, metade_idx, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    if rw >= 30 and rh <= 32:
        meio = rw // 2
        recorte = recorte.crop((metade_idx * meio, 0, (metade_idx + 1) * meio, rh))
        rw, rh = recorte.size

    cor_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()

    limpo = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    lpx = limpo.load()
    for y in range(rh):
        for x in range(rw):
            r, g, b = rpx[x, y]
            if abs(r - cor_caixa[0]) < 15 and abs(g - cor_caixa[1]) < 15 and abs(b - cor_caixa[2]) < 15:
                continue
            lpx[x, y] = (r, g, b, 255)

    if rw > 24 or rh > 24:
        escala = min(24 / rw, 24 / rh)
        nw = max(1, round(rw * escala))
        nh = max(1, round(rh * escala))
        limpo = limpo.resize((nw, nh), Image.NEAREST)
        rw, rh = nw, nh

    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (24 - rh) // 2)
    dpx = spr_rgb.load()
    lpx = limpo.load()

    for y in range(24):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

    for y in range(rh):
        for x in range(rw):
            r, g, b, a = lpx[x, y]
            if a > 128:
                dpx[ox + x, oy + y] = (r, g, b)


def _desenhar_bolhas_merman(spr_rgb, slot_x, slot_y):
    d = ImageDraw.Draw(spr_rgb)
    d.rectangle([slot_x, slot_y, slot_x + 23, slot_y + 23], fill=PALETA_INIMIGOS[0])
    # Duas bolhas brancas com contorno escuro (identicas as bolhas do Merman no Master System)
    for cx, cy, r in [(slot_x + 9, slot_y + 9, 3), (slot_x + 15, slot_y + 15, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETA_INIMIGOS[5], outline=PALETA_INIMIGOS[1])


def preparar_sprites_inimigos():
    os.makedirs("res", exist_ok=True)
    bg_rosa = PALETA_INIMIGOS[0]
    spr_rgb = Image.new("RGB", (72, 72), bg_rosa)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        caixas = _extrair_caixas_enemies(enem)

        # 1. MONSTER BIRD: linha 0 (frames 0 e 1)
        birds = sorted([c for c in caixas if c[1] < H * 0.08 and c[0] < W * 0.5], key=lambda c: c[0])
        if birds:
            topo_b = min(c[1] for c in birds)
            birds = [c for c in birds if abs(c[1] - topo_b) <= 4]
            for i in range(2):
                b = birds[min(i, len(birds) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, b, i if len(birds) == 1 else 0, i * 24, 0)

        # 2. SMALL FISH: linha 1 (frames 0, 1 e 2)
        candidatos_fish = []
        for c in caixas:
            if c[0] < W * 0.45 and H * 0.15 <= c[1] <= H * 0.45:
                rw = c[2] - c[0] + 1
                rh = c[3] - c[1] + 1
                verdes, _, laranjas, vermelhos = _contar_cores_caixa(enem, c)
                if rw <= 38 and rh <= 20 and verdes >= 45 and laranjas < 20 and vermelhos <= 4:
                    candidatos_fish.append(c)

        if candidatos_fish:
            candidatos_fish.sort(key=lambda c: (c[1], c[0]))
            topo_sf = candidatos_fish[0][1]
            small_fishes = [c for c in candidatos_fish if abs(c[1] - topo_sf) <= 4]
            for i in range(2):
                sf = small_fishes[min(i, len(small_fishes) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, sf, i if len(small_fishes) == 1 else 0, i * 24, 24)
            _colar_quadro_enemies(spr_rgb, enem, small_fishes[0], 0, 48, 24)

        # 3. MERMAN: linha 2 (frames 0 e 1 = Merman | frame 2 = Bolhas de ataque)
        candidatos_merman = []
        for c in caixas:
            if c[0] < W * 0.45 and c[1] > H * 0.50:
                rh = c[3] - c[1] + 1
                verdes, amarelos, laranjas, _ = _contar_cores_caixa(enem, c)
                if rh >= 21 and verdes >= 50 and amarelos >= 25 and laranjas < 30:
                    candidatos_merman.append(c)

        if candidatos_merman:
            candidatos_merman.sort(key=lambda c: (c[1], c[0]))
            topo_m = candidatos_merman[0][1]
            mermen = [c for c in candidatos_merman if abs(c[1] - topo_m) <= 4]
            for i in range(2):
                mm = mermen[min(i, len(mermen) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, mm, i if len(mermen) == 1 else 0, i * 24, 48)

    # Frame 2 da linha 2 (anim 2, frame 2): Bolhas disparadas pelo Merman
    _desenhar_bolhas_merman(spr_rgb, 48, 48)

    # 4. ONIGIRI original extraido de items_orig.png (anim 0, frame 2)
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
