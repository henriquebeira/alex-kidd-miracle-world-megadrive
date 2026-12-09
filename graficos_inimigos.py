import os
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta
from graficos_inimigos_arte import (
    SPR_KILLER_FALLBACK,
    SPR_FROG_IDLE,
    SPR_FROG_JUMP,
    SPR_SCORPION,
    SPR_GOOSEKA_1,
    SPR_OCTOPUS_POTE,
    SPR_GOMO_TENTACULO,
    SPR_SEAHORSE,
    desenhar_bolhas_merman,
    desenhar_onigiri,
    desenhar_grade_slot,
)
from graficos_inimigos_folhas import extrair_de_enemies_orig, extrair_de_bosses_orig
from graficos_inimigos_recorte import extrair_caixas_folha, contar_cores_caixa

def _eh_fundo_folha(r, g, b, bg_ext):
    if abs(r - bg_ext[0]) <= 24 and abs(g - bg_ext[1]) <= 24 and abs(b - bg_ext[2]) <= 24:
        return True
    # Remove qualquer cinza neutro das caixas internas da folha, mantendo preto do contorno (r < 45)
    if r >= 70 and g >= 70 and b >= 70 and abs(r - g) <= 18 and abs(g - b) <= 22:
        return True
    return False

def _colar_recorte_limpo(destino_rgb, recorte, bg_ext, slot_x, slot_y):
    rw, rh = recorte.size
    rpx = recorte.load()
    pixels = []

    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (32 - rh) // 2)

    for y in range(min(32, rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            if _eh_fundo_folha(r, g, b, bg_ext):
                continue
            pixels.append((ox + x, oy + y, (r, g, b)))

    if len(pixels) < 10:
        return False

    dpx = destino_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    for px_x, px_y, cor in pixels:
        dpx[px_x, px_y] = cor
    dpx[slot_x, slot_y] = PALETA_INIMIGOS[0]
    return True

def _extrair_polvo_e_gomo_originais(enem, bg_ext, octo_rgb):
    W, H = enem.size
    px = enem.load()

    # Varre a faixa inferior (ultimos 45px de altura da folha, metade esquerda)
    y_ini = max(0, H - 48)
    x_lim = int(W * 0.45)

    # Mapeia colunas que contem vermelho vivo (r > 140, g < 70, b < 70)
    colunas_vermelhas = {}
    for y in range(y_ini, H):
        for x in range(0, x_lim):
            r, g, b = px[x, y]
            if r > 140 and g < 70 and b < 70:
                colunas_vermelhas.setdefault(x, []).append(y)

    if not colunas_vermelhas:
        return

    # Agrupa clusters horizontais de vermelho:
    # Cluster 1 = Cabeca do Polvo (esquerda)
    # Cluster 2 = Bolinha solta do tentaculo (logo a direita da cabeca)
    xs_ord = sorted(colunas_vermelhas.keys())
    clusters = []
    grupo = [xs_ord[0]]
    for x in xs_ord[1:]:
        if x <= grupo[-1] + 2:
            grupo.append(x)
        else:
            clusters.append(grupo)
            grupo = [x]
    clusters.append(grupo)

    # Cluster 1: Cabeca do Polvo + Pote logo abaixo
    cab_xs = clusters[0]
    cx0 = max(0, min(cab_xs) - 1)
    cx1 = min(W, max(cab_xs) + 2)
    ys_cab = [y for x in cab_xs for y in colunas_vermelhas[x]]
    cy0 = max(0, min(ys_cab) - 1)
    cy1 = min(H, max(ys_cab) + 2)

    # Pote fica imediatamente abaixo de cy1 (na mesma faixa horizontal cx0..cx1)
    ys_pote = []
    xs_pote = []
    for y in range(cy1, H):
        for x in range(max(0, cx0 - 2), min(W, cx1 + 2)):
            r, g, b = px[x, y]
            if not _eh_fundo_folha(r, g, b, bg_ext):
                ys_pote.append(y)
                xs_pote.append(x)

    if ys_pote:
        px0 = min(cx0, min(xs_pote))
        px1 = min(W, max(cx1, max(xs_pote) + 1))
        py0 = min(ys_pote)
        py1 = min(H, max(ys_pote) + 1)

        rec_cab = enem.crop((px0, cy0, px1, cy1))
        rec_vaso = enem.crop((px0, py0, px1, py1))

        comb = Image.new("RGB", (px1 - px0, rec_cab.height + rec_vaso.height), bg_ext)
        comb.paste(rec_cab, (0, 0))
        comb.paste(rec_vaso, (0, rec_cab.height))
        if comb.width > 24:
            comb = comb.crop((comb.width - 24, 0, comb.width, comb.height))
        _colar_recorte_limpo(octo_rgb, comb, bg_ext, 0, 0)

    # Cluster 2: Bolinha vermelha do tentaculo (logo a direita da cabeca do Polvo)
    if len(clusters) >= 2:
        g_xs = clusters[1]
        if len(g_xs) <= 12:
            gx0 = max(0, min(g_xs) - 1)
            gx1 = min(W, max(g_xs) + 2)
            ys_g = [y for x in g_xs for y in colunas_vermelhas[x]]
            gy0 = max(0, min(ys_g) - 1)
            gy1 = min(H, max(ys_g) + 2)
            rec_gomo = enem.crop((gx0, gy0, gx1, gy1))
            _colar_recorte_limpo(octo_rgb, rec_gomo, bg_ext, 24, 0)

def _gerar_sprites_dedicados_lake_fathom():
    octo_rgb = Image.new("RGB", (48, 32), PALETA_INIMIGOS[0])
    desenhar_grade_slot(octo_rgb, 0, 0, SPR_OCTOPUS_POTE, 5)
    desenhar_grade_slot(octo_rgb, 24, 0, SPR_GOMO_TENTACULO, 12)

    sh_rgb = Image.new("RGB", (24, 32), PALETA_INIMIGOS[0])
    desenhar_grade_slot(sh_rgb, 0, 0, SPR_SEAHORSE, 9)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        bg_ext = enem.getpixel((0, 0))
        caixas = extrair_caixas_folha(enem, min_w=6, min_h=6, max_w=70)

        # Cavalo-Marinho original
        seahorses = []
        for c in caixas:
            if c[0] < W * 0.45 and H * 0.35 <= c[1] <= H * 0.65:
                rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
                verdes, _, laranjas, vermelhos = contar_cores_caixa(enem, c)
                if 10 <= rw <= 36 and 14 <= rh <= 28 and verdes < 20 and vermelhos < 20 and laranjas < 20:
                    seahorses.append(c)
        if seahorses:
            seahorses.sort(key=lambda c: (c[1], c[0]))
            c = seahorses[0]
            rec_sh = enem.crop((c[0], c[1], c[2] + 1, c[3] + 1))
            if rec_sh.width > 24:
                rec_sh = rec_sh.crop((0, 0, 24, rec_sh.height))
            _colar_recorte_limpo(sh_rgb, rec_sh, bg_ext, 0, 0)

        _extrair_polvo_e_gomo_originais(enem, bg_ext, octo_rgb)

    mapear_para_paleta(octo_rgb, PALETA_INIMIGOS, indice_transparente=0).save("res/octopus_sprite.png")
    mapear_para_paleta(sh_rgb, PALETA_INIMIGOS, indice_transparente=0).save("res/seahorse_sprite.png")

def preparar_sprites_inimigos():
    os.makedirs("res", exist_ok=True)
    spr_rgb = Image.new("RGB", (72, 192), PALETA_INIMIGOS[0])

    for col in (0, 24):
        desenhar_grade_slot(spr_rgb, col, 96, SPR_KILLER_FALLBACK, 8)
        desenhar_grade_slot(spr_rgb, col, 160, SPR_SCORPION, 14)

    desenhar_grade_slot(spr_rgb, 0, 128, SPR_FROG_IDLE, 12)
    desenhar_grade_slot(spr_rgb, 24, 128, SPR_FROG_JUMP, 10)
    desenhar_grade_slot(spr_rgb, 48, 96, SPR_GOOSEKA_1, 4)

    extrair_de_enemies_orig(spr_rgb)
    extrair_de_bosses_orig(spr_rgb)

    desenhar_bolhas_merman(spr_rgb, 48, 64)
    desenhar_onigiri(spr_rgb, 48, 0)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")

    _gerar_sprites_dedicados_lake_fathom()
