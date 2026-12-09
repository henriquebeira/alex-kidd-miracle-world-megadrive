import os
from PIL import Image
from graficos_inimigos_recorte import extrair_caixas_folha, contar_cores_caixa, colar_quadro_slot
from graficos_paletas import PALETA_INIMIGOS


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


def _eh_fundo_folha(r, g, b, bg_ext):
    # Remove tanto o bege externo quanto o cinza/bege das caixas internas da folha
    if abs(r - bg_ext[0]) < 22 and abs(g - bg_ext[1]) < 22 and abs(b - bg_ext[2]) < 22:
        return True
    if 155 <= r <= 235 and 155 <= g <= 235 and 145 <= b <= 225 and abs(r - g) < 18 and abs(g - b) < 25:
        return True
    return False


def _colar_recorte_limpo(spr_rgb, recorte, bg_ext, slot_x, slot_y):
    rw, rh = recorte.size
    if rw > 24:
        recorte = recorte.resize((24, rh), Image.NEAREST)
        rw = 24
    if rh > 32:
        recorte = recorte.resize((rw, 32), Image.NEAREST)
        rh = 32

    rpx = recorte.load()
    dpx = spr_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (32 - rh) // 2)
    for y in range(rh):
        for x in range(rw):
            r, g, b = rpx[x, y]
            if _eh_fundo_folha(r, g, b, bg_ext):
                continue
            dpx[ox + x, oy + y] = (r, g, b)


def _extrair_octopus_e_seahorse(spr_rgb, enem, caixas):
    W, H = enem.size
    bg_ext = enem.getpixel((0, 0))

    # 1. SEA HORSE (roxo/azul na faixa y = 42%..56%, x < 45%)
    seahorses = []
    for c in caixas:
        if c[0] < W * 0.45 and H * 0.42 <= c[1] <= H * 0.56:
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            verdes, amarelos, laranjas, vermelhos = contar_cores_caixa(enem, c)
            if rw <= 34 and rh >= 14 and verdes < 15 and vermelhos < 15 and laranjas < 15:
                seahorses.append(c)

    if seahorses:
        seahorses.sort(key=lambda c: (c[1], c[0]))
        topo_sh = seahorses[0][1]
        sh_lista = [c for c in seahorses if abs(c[1] - topo_sh) <= 6]
        colar_quadro_slot(spr_rgb, enem, sh_lista[0], 0, 48, 224)

    # 2. OCTOPUS real no pote (canto inferior esquerdo: y > 80% de H, x < 35% de W)
    caixas_octo = [c for c in caixas if c[0] < W * 0.35 and c[1] >= H * 0.80]
    if caixas_octo:
        min_x0 = min(c[0] for c in caixas_octo)
        principais = [c for c in caixas_octo if c[0] <= min_x0 + 10]
        x0 = min(c[0] for c in principais)
        x1 = max(c[2] for c in principais)
        y0 = min(c[1] for c in principais)
        y1 = max(c[3] for c in principais)

        rec_octo = enem.crop((x0, y0, min(W, x1 + 1), min(H, y1 + 1)))
        _colar_recorte_limpo(spr_rgb, rec_octo, bg_ext, 0, 224)
        _colar_recorte_limpo(spr_rgb, rec_octo, bg_ext, 24, 224)

        # Gomo vermelho do tentaculo (8x8 logo a direita do polvo)
        gx0 = min(W - 8, x1 + 2)
        gy0 = min(H - 8, y0 + 6)
        rec_gomo = enem.crop((gx0, gy0, min(W, gx0 + 10), min(H, gy0 + 10)))
        _colar_recorte_limpo(spr_rgb, rec_gomo, bg_ext, 48, 192)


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
        if c[0] < W * 0.45 and H * 0.50 <= c[1] <= H * 0.72:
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

    # 7. OCTOPUS real no pote + gomo do tentaculo + SEA HORSE
    _extrair_octopus_e_seahorse(spr_rgb, enem, caixas)


def extrair_de_bosses_orig(spr_rgb):
    if not os.path.exists("res/bosses_orig.png"):
        return

    bosses = Image.open("res/bosses_orig.png").convert("RGB")
    W, H = bosses.size
    caixas = extrair_caixas_folha(bosses, min_w=14, min_h=24, max_w=60)

    goosekas = [c for c in caixas if c[0] < W * 0.30 and H * 0.20 <= c[1] <= H * 0.42]
    _preencher_animacao(spr_rgb, bosses, goosekas, 192, repetir_terceiro=False)
