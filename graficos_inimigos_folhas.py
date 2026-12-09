import os
from PIL import Image
from graficos_inimigos_recorte import extrair_caixas_folha, contar_cores_caixa, colar_quadro_slot


def _preencher_animacao(spr_rgb, img_src, lista, linha_y, repetir_terceiro=True):
    if not lista:
        return
    lista.sort(key=lambda c: (c[1], c[0]))
    topo = lista[0][1]
    filtrados = [c for c in lista if abs(c[1] - topo) <= 6]
    for i in range(2):
        item = filtrados[min(i, len(filtrados) - 1)]
        colar_quadro_slot(spr_rgb, img_src, item, i if len(filtrados) == 1 else 0, i * 24, linha_y)
    if repetir_terceiro:
        colar_quadro_slot(spr_rgb, img_src, filtrados[0], 0, 48, linha_y)


def extrair_de_enemies_orig(spr_rgb):
    if not os.path.exists("res/enemies_orig.png"):
        return

    enem = Image.open("res/enemies_orig.png").convert("RGB")
    W, H = enem.size
    caixas = extrair_caixas_folha(enem)

    # 1. MONSTER BIRD (anim 0, y = 0)
    birds = [c for c in caixas if c[1] < H * 0.08 and c[0] < W * 0.5]
    topo_b = min(c[1] for c in birds) if birds else None
    _preencher_animacao(spr_rgb, enem, birds, 0, repetir_terceiro=False)

    # 2. MONSTER FROG (anim 4, y = 128)
    frogs = []
    for c in caixas:
        if c[0] < W * 0.50 and H * 0.05 <= c[1] <= H * 0.16:
            if topo_b is not None and c[1] <= topo_b + 8:
                continue
            verdes, _, laranjas, _ = contar_cores_caixa(enem, c)
            if verdes >= 50 and laranjas < 15:
                frogs.append(c)
    topo_frog = min(c[1] for c in frogs) if frogs else None
    _preencher_animacao(spr_rgb, enem, frogs, 128)

    # 3. SCORPION (anim 5, y = 160)
    scorps = []
    for c in caixas:
        if c[0] < W * 0.50 and H * 0.10 <= c[1] <= H * 0.24:
            if topo_frog is not None and c[1] <= topo_frog + 8:
                continue
            verdes, _, _, vermelhos = contar_cores_caixa(enem, c)
            if vermelhos >= 35 and verdes < 10:
                scorps.append(c)
    _preencher_animacao(spr_rgb, enem, scorps, 160)

    # 4. SMALL FISH (anim 1, y = 32)
    fishes = []
    for c in caixas:
        if c[0] < W * 0.45 and H * 0.18 <= c[1] <= H * 0.45:
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            verdes, _, laranjas, vermelhos = contar_cores_caixa(enem, c)
            if rw <= 38 and rh <= 20 and verdes >= 45 and laranjas < 20 and vermelhos <= 4:
                fishes.append(c)
    topo_sf = min(c[1] for c in fishes) if fishes else None
    _preencher_animacao(spr_rgb, enem, fishes, 32)

    # 5. MERMAN (anim 2, y = 64)
    mermen = []
    for c in caixas:
        if c[0] < W * 0.45 and c[1] > H * 0.50:
            rh = c[3] - c[1] + 1
            verdes, amarelos, laranjas, _ = contar_cores_caixa(enem, c)
            if rh >= 21 and verdes >= 50 and amarelos >= 25 and laranjas < 30:
                mermen.append(c)
    _preencher_animacao(spr_rgb, enem, mermen, 64, repetir_terceiro=False)

    # 6. KILLER FISH (anim 3, y = 96)
    killers = []
    for c in caixas:
        if c[0] < W * 0.55 and H * 0.22 <= c[1] <= H * 0.48:
            if topo_sf is not None and c[1] <= topo_sf + 6:
                continue
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            verdes, amarelos, laranjas, vermelhos = contar_cores_caixa(enem, c)
            if 20 <= rw <= 55 and 14 <= rh <= 22 and verdes >= 80 and amarelos >= 6 and vermelhos >= 2 and laranjas < 25:
                killers.append(c)
    _preencher_animacao(spr_rgb, enem, killers, 96)


def extrair_de_bosses_orig(spr_rgb):
    if not os.path.exists("res/bosses_orig.png"):
        return

    bosses = Image.open("res/bosses_orig.png").convert("RGB")
    W, H = bosses.size
    caixas = extrair_caixas_folha(bosses, min_w=14, min_h=24, max_w=60)

    # Chefe GOOSEKA (Stone-Head) na 2a fileira (TAUNT) de res/bosses_orig.png
    goosekas = [c for c in caixas if c[0] < W * 0.30 and H * 0.20 <= c[1] <= H * 0.42]
    _preencher_animacao(spr_rgb, bosses, goosekas, 192)
