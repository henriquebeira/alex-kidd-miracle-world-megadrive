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

def _eh_fundo_folha(r, g, b, bg_ext, bg_caixa):
    if abs(r - bg_caixa[0]) < 24 and abs(g - bg_caixa[1]) < 24 and abs(b - bg_caixa[2]) < 24:
        return True
    if abs(r - bg_ext[0]) < 24 and abs(g - bg_ext[1]) < 24 and abs(b - bg_ext[2]) < 24:
        return True
    return False

def _colar_recorte_limpo(spr_rgb, recorte, bg_ext, slot_x, slot_y, offset_y_custom=None):
    rw, rh = recorte.size
    bg_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()
    dpx = spr_rgb.load()

    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

    ox = slot_x + max(0, (24 - rw) // 2)
    oy = (slot_y + offset_y_custom) if offset_y_custom is not None else (slot_y + max(0, (32 - rh) // 2))

    for y in range(min(32 - (oy - slot_y), rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            if _eh_fundo_folha(r, g, b, bg_ext, bg_caixa):
                continue
            dpx[ox + x, oy + y] = (r, g, b)

def _extrair_octopus_e_seahorse(spr_rgb, enem, caixas):
    W, H = enem.size
    bg_ext = enem.getpixel((0, 0))

    # 1. SEA HORSE -> anim 7, frame 2 (slot 48, 224)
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

    # 2. OCTOPUS + POTE sem linha divisoria -> anim 7, frame 0 (slot 0, 224)
    caixas_octo = [c for c in caixas if c[0] < W * 0.35 and c[1] >= H * 0.80]
    if caixas_octo:
        min_x0 = min(c[0] for c in caixas_octo)
        principais = sorted([c for c in caixas_octo if c[0] <= min_x0 + 10], key=lambda c: c[1])

        # Junta cabeca (principais[0]) e vaso (principais[1]) colados sem a linha bege intermediaria
        if len(principais) >= 2:
            cab = principais[0]
            vaso = principais[1]
            x0 = min(cab[0], vaso[0])
            x1 = max(cab[2], vaso[2])
            rec_cab = enem.crop((x0, cab[1], min(W, x1 + 1), cab[3] + 1))
            rec_vaso = enem.crop((x0, vaso[1], min(W, x1 + 1), vaso[3] + 1))

            w_comb = rec_cab.width
            h_comb = rec_cab.height + rec_vaso.height
            comb = Image.new("RGB", (w_comb, h_comb), enem.getpixel((x0, cab[1])))
            comb.paste(rec_cab, (0, 0))
            comb.paste(rec_vaso, (0, rec_cab.height))

            # Se passar de 24px na esquerda (pontinha do tentaculo), alinha pela direita para nao cortar o polvo/vaso
            if w_comb > 24:
                comb = comb.crop((w_comb - 24, 0, w_comb, h_comb))
            _colar_recorte_limpo(spr_rgb, comb, bg_ext, 0, 224)

        # 3. Bolinha vermelha do tentaculo (caixa pequena a direita da cabeca do polvo) -> anim 7, frame 1 (slot 24, 224)
        x_lim_octo = max(c[2] for c in principais)
        gomos = [c for c in caixas if c[0] > x_lim_octo and c[0] < W * 0.40 and c[1] >= H * 0.80 and (c[3] - c[1]) <= 14]
        if gomos:
            gomos.sort(key=lambda c: (c[1], c[0]))
            g = gomos[0]
            rec_gomo = enem.crop((g[0], g[1], g[2] + 1, g[3] + 1))
            _colar_recorte_limpo(spr_rgb, rec_gomo, bg_ext, 24, 224)
        else:
            # Fallback: busca caixa 8x8 em todo o canto inferior esquerdo
            for dy in range(0, 16):
                px_teste = enem.getpixel((min(W - 1, x_lim_octo + 4), min(H - 1, principais[0][1] + dy)))
                if px_teste[0] > 180 and px_teste[1] < 60:
                    gy0 = max(0, principais[0][1] + dy - 2)
                    rec_gomo = enem.crop((x_lim_octo + 1, gy0, min(W, x_lim_octo + 10), min(H, gy0 + 9)))
                    _colar_recorte_limpo(spr_rgb, rec_gomo, bg_ext, 24, 224)
                    break

def extrair_de_enemies_orig(spr_rgb):
    if not os.path.exists("res/enemies_orig.png"):
        return

    enem = Image.open("res/enemies_orig.png").convert("RGB")
    W, H = enem.size
    caixas = extrair_caixas_folha(enem, min_w=7, min_h=7, max_w=65)

    birds = [c for c in caixas if c[1] < H * 0.08 and c[0] < W * 0.5 and (c[2] - c[0]) >= 13]
    topo_b = min(c[1] for c in birds) if birds else None
    _preencher_animacao(spr_rgb, enem, birds, 0, repetir_terceiro=False)

    frogs = []
    for c in caixas:
        if c[0] < W * 0.50 and H * 0.05 <= c[1] <= H * 0.16 and (c[2] - c[0]) >= 13:
            if topo_b is not None and c[1] <= topo_b + 8:
                continue
            verdes, _, laranjas, _ = contar_cores_caixa(enem, c)
            if verdes >= 50 and laranjas < 15:
                frogs.append(c)
    topo_frog = min(c[1] for c in frogs) if frogs else None
    _preencher_animacao(spr_rgb, enem, frogs, 128)

    scorps = []
    for c in caixas:
        if c[0] < W * 0.50 and H * 0.10 <= c[1] <= H * 0.24 and (c[2] - c[0]) >= 13:
            if topo_frog is not None and c[1] <= topo_frog + 8:
                continue
            verdes, _, _, vermelhos = contar_cores_caixa(enem, c)
            if vermelhos >= 35 and verdes < 10:
                scorps.append(c)
    _preencher_animacao(spr_rgb, enem, scorps, 160)

    fishes = []
    for c in caixas:
        if c[0] < W * 0.45 and H * 0.18 <= c[1] <= H * 0.45 and (c[2] - c[0]) >= 13:
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            verdes, _, laranjas, vermelhos = contar_cores_caixa(enem, c)
            if rw <= 38 and rh <= 20 and verdes >= 45 and laranjas < 20 and vermelhos <= 4:
                fishes.append(c)
    topo_sf = min(c[1] for c in fishes) if fishes else None
    _preencher_animacao(spr_rgb, enem, fishes, 32)

    mermen = []
    for c in caixas:
        if c[0] < W * 0.45 and H * 0.50 <= c[1] <= H * 0.72 and (c[2] - c[0]) >= 13:
            rh = c[3] - c[1] + 1
            verdes, amarelos, laranjas, _ = contar_cores_caixa(enem, c)
            if rh >= 21 and verdes >= 50 and amarelos >= 25 and laranjas < 30:
                mermen.append(c)
    _preencher_animacao(spr_rgb, enem, mermen, 64, repetir_terceiro=False)

    killers = []
    for c in caixas:
        if c[0] < W * 0.55 and H * 0.22 <= c[1] <= H * 0.48 and (c[2] - c[0]) >= 13:
            if topo_sf is not None and c[1] <= topo_sf + 6:
                continue
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            verdes, amarelos, laranjas, vermelhos = contar_cores_caixa(enem, c)
            if 20 <= rw <= 55 and 14 <= rh <= 22 and verdes >= 80 and amarelos >= 6 and vermelhos >= 2 and laranjas < 25:
                killers.append(c)
    _preencher_animacao(spr_rgb, enem, killers, 96)

    _extrair_octopus_e_seahorse(spr_rgb, enem, caixas)

def extrair_de_bosses_orig(spr_rgb):
    if not os.path.exists("res/bosses_orig.png"):
        return

    bosses = Image.open("res/bosses_orig.png").convert("RGB")
    W, H = bosses.size
    caixas = extrair_caixas_folha(bosses, min_w=14, min_h=24, max_w=60)

    goosekas = [c for c in caixas if c[0] < W * 0.30 and H * 0.20 <= c[1] <= H * 0.42]
    _preencher_animacao(spr_rgb, bosses, goosekas, 192, repetir_terceiro=False)
