import os
from collections import deque
from PIL import Image, ImageDraw
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

SPR_ONIGIRI = [
    ".......KK.......",
    "......KWWK......",
    ".....KWWWWK.....",
    "....KWWWWWWK....",
    "...KWWWWWWWWK...",
    "..KWWWWWWWWWWK..",
    ".KWWWKKKKKKWWWK.",
    ".KWWKKKKKKKKWWK.",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    ".KWWKKKKKKKKWWK.",
    "..KKKKKKKKKKKK..",
]

SPR_KILLER_FALLBACK = [
    ".........KKKKKK.........",
    ".......KKGGGGGGKK.......",
    "......KGGKGGGGGGGK......",
    ".KK..KGGGKGGGGGGGGK.....",
    "KGGK.KGGGKGGGGGGGGGK....",
    "KGGGK.KKGGGGKKKKKKGGK...",
    ".KGGGK.KGGGGYYYYYKGGGK..",
    "..KGGKKGGGGGYKKKYKGGGGK.",
    "..KGGGGGGGGGYKKKYKGGGGK.",
    ".KGGGKGGGGGGYYYYYKGGGGGK",
    "KGGGK.KGGGGGGGGGGGGGGGGK",
    "KGGK..KGGGGGRRRRRRRRRRK.",
    ".KK...KGGGGGRWRWRWRWRRK.",
    "......KGGGGGRRRRRRRRRKK.",
    ".......KGGGGGGGGGGGGGKK.",
    "........KKKKKKKKKKKKKK..",
]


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
                if rw >= 15 and rh >= 14 and rw <= 65:
                    caixas.append((x0, y0, x1, y1))
    return caixas


def _contar_cores_caixa(img, box):
    x0, y0, x1, y1 = box
    rec = img.crop((x0, y0, x1 + 1, y1 + 1))
    pxs = list(rec.getdata())
    verdes = sum(1 for r, g, b in pxs if g > r + 20 and g > b + 20)
    amarelos = sum(1 for r, g, b in pxs if r > 170 and g > 170 and b < 90)
    laranjas = sum(1 for r, g, b in pxs if r > 180 and 70 <= g <= 170 and b < 70)
    vermelhos = sum(1 for r, g, b in pxs if r > 140 and g < 70 and b < 70)
    return verdes, amarelos, laranjas, vermelhos


def _colar_quadro_enemies(spr_rgb, img_src, box, metade_idx, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    if rw >= 30 and rh <= 34:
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


def _desenhar_bolhas_merman(spr_rgb, slot_x, slot_y):
    d = ImageDraw.Draw(spr_rgb)
    d.rectangle([slot_x, slot_y, slot_x + 23, slot_y + 31], fill=PALETA_INIMIGOS[0])
    for cx, cy, r in [(slot_x + 9, slot_y + 13, 3), (slot_x + 15, slot_y + 19, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETA_INIMIGOS[5], outline=PALETA_INIMIGOS[1])


def _desenhar_onigiri(spr_rgb, slot_x, slot_y):
    mapa = {'K': PALETA_INIMIGOS[1], 'W': PALETA_INIMIGOS[5]}
    dpx = spr_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    ox = slot_x + 4
    oy = slot_y + 10
    for y, linha in enumerate(SPR_ONIGIRI):
        for x, ch in enumerate(linha):
            if ch in mapa:
                dpx[ox + x, oy + y] = mapa[ch]


def _desenhar_killer_fallback(spr_rgb, slot_x, slot_y, linhas):
    mapa = {
        'K': PALETA_INIMIGOS[1],
        'G': PALETA_INIMIGOS[2],
        'Y': PALETA_INIMIGOS[3],
        'R': PALETA_INIMIGOS[4],
        'W': PALETA_INIMIGOS[5],
    }
    dpx = spr_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    oy = slot_y + 8
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            if ch in mapa:
                dpx[slot_x + x, oy + y] = mapa[ch]


def preparar_sprites_inimigos():
    os.makedirs("res", exist_ok=True)
    bg_rosa = PALETA_INIMIGOS[0]
    spr_rgb = Image.new("RGB", (72, 128), bg_rosa)

    # Preenche fallback seguro para Killer Fish antes de tentar extrair do PNG original
    _desenhar_killer_fallback(spr_rgb, 0, 96, SPR_KILLER_FALLBACK)
    _desenhar_killer_fallback(spr_rgb, 24, 96, SPR_KILLER_FALLBACK)
    _desenhar_killer_fallback(spr_rgb, 48, 96, SPR_KILLER_FALLBACK)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        caixas = _extrair_caixas_enemies(enem)

        # 1. MONSTER BIRD: anim 0 (y = 0)
        birds = sorted([c for c in caixas if c[1] < H * 0.08 and c[0] < W * 0.5], key=lambda c: c[0])
        if birds:
            topo_b = min(c[1] for c in birds)
            birds = [c for c in birds if abs(c[1] - topo_b) <= 4]
            for i in range(2):
                b = birds[min(i, len(birds) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, b, i if len(birds) == 1 else 0, i * 24, 0)

        # 2. SMALL FISH: anim 1 (y = 32)
        candidatos_fish = []
        for c in caixas:
            if c[0] < W * 0.45 and H * 0.15 <= c[1] <= H * 0.45:
                rw = c[2] - c[0] + 1
                rh = c[3] - c[1] + 1
                verdes, _, laranjas, vermelhos = _contar_cores_caixa(enem, c)
                if rw <= 38 and rh <= 20 and verdes >= 45 and laranjas < 20 and vermelhos <= 4:
                    candidatos_fish.append(c)

        topo_sf = None
        if candidatos_fish:
            candidatos_fish.sort(key=lambda c: (c[1], c[0]))
            topo_sf = candidatos_fish[0][1]
            small_fishes = [c for c in candidatos_fish if abs(c[1] - topo_sf) <= 4]
            for i in range(2):
                sf = small_fishes[min(i, len(small_fishes) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, sf, i if len(small_fishes) == 1 else 0, i * 24, 32)
            _colar_quadro_enemies(spr_rgb, enem, small_fishes[0], 0, 48, 32)

        # 3. MERMAN: anim 2 (y = 64)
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
                _colar_quadro_enemies(spr_rgb, enem, mm, i if len(mermen) == 1 else 0, i * 24, 64)

        # 4. KILLER FISH: anim 3 (y = 96) - extraido direto de enemies_orig.png (logo abaixo do SMALL FISH)
        candidatos_killer = []
        for c in caixas:
            if c[0] < W * 0.55 and H * 0.14 <= c[1] <= H * 0.48:
                if topo_sf is not None and c[1] <= topo_sf + 6:
                    continue
                rw = c[2] - c[0] + 1
                rh = c[3] - c[1] + 1
                verdes, amarelos, laranjas, vermelhos = _contar_cores_caixa(enem, c)
                if 20 <= rw <= 55 and 14 <= rh <= 22 and verdes >= 80 and amarelos >= 6 and vermelhos >= 2 and laranjas < 25:
                    candidatos_killer.append(c)

        if candidatos_killer:
            candidatos_killer.sort(key=lambda c: (c[1], c[0]))
            topo_k = candidatos_killer[0][1]
            killers = [c for c in candidatos_killer if abs(c[1] - topo_k) <= 4]
            for i in range(2):
                kf = killers[min(i, len(killers) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, kf, i if len(killers) == 1 else 0, i * 24, 96)
            _colar_quadro_enemies(spr_rgb, enem, killers[0], 0, 48, 96)

    _desenhar_bolhas_merman(spr_rgb, 48, 64)
    _desenhar_onigiri(spr_rgb, 48, 0)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
