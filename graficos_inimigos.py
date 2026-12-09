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
    SPR_VASO_VAZIO,
    SPR_GOMO_TENTACULO,
    SPR_SEAHORSE,
    desenhar_bolhas_merman,
    desenhar_onigiri,
    desenhar_grade_slot,
)
from graficos_inimigos_folhas import extrair_de_enemies_orig, extrair_de_bosses_orig
from graficos_inimigos_recorte import extrair_caixas_folha, contar_cores_caixa

def _eh_fundo_folha(r, g, b, bg_ext, bg_caixa=None):
    if abs(r - bg_ext[0]) <= 24 and abs(g - bg_ext[1]) <= 24 and abs(b - bg_ext[2]) <= 24:
        return True
    if bg_caixa is not None and abs(r - bg_caixa[0]) <= 24 and abs(g - bg_caixa[1]) <= 24 and abs(b - bg_caixa[2]) <= 24:
        return True
    if r >= 55 and g >= 55 and b >= 55 and abs(r - g) <= 22 and abs(g - b) <= 30:
        return True
    return False

def _fechar_emenda_horizontal(destino_rgb, slot_x, slot_y):
    dpx = destino_rgb.load()
    transp = PALETA_INIMIGOS[0]
    for y in range(10, 22):
        for x in range(2, 22):
            if dpx[slot_x + x, slot_y + y] == transp:
                acima = dpx[slot_x + x, slot_y + y - 1]
                abaixo = dpx[slot_x + x, slot_y + y + 1]
                if acima != transp and abaixo != transp:
                    dpx[slot_x + x, slot_y + y] = acima

def _colar_recorte_limpo(destino_rgb, recorte, bg_ext, slot_x, slot_y, bg_caixa=None, unir_emenda=False, offset_y_forcado=None, ignorar_vermelho=False):
    rw, rh = recorte.size
    rpx = recorte.load()
    pixels = []

    ox = slot_x + max(0, (24 - rw) // 2)
    if offset_y_forcado is not None:
        oy = slot_y + offset_y_forcado
    else:
        oy = slot_y + max(0, (32 - rh) // 2)

    for y in range(min(32 - (oy - slot_y), rh)):
        for x in range(min(24, rw)):
            r, g, b = rpx[x, y]
            if _eh_fundo_folha(r, g, b, bg_ext, bg_caixa):
                continue
            if ignorar_vermelho and r > 130 and g < 80 and b < 80:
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
    if unir_emenda:
        _fechar_emenda_horizontal(destino_rgb, slot_x, slot_y)
    dpx[slot_x, slot_y] = PALETA_INIMIGOS[0]
    return True

def _extrair_polvo_e_gomo_originais(enem, bg_ext, octo_rgb, caixas):
    W, H = enem.size
    px = enem.load()

    y_ini = max(0, H - 48)
    x_lim = int(W * 0.45)

    colunas_vermelhas = {}
    for y in range(y_ini, H):
        for x in range(0, x_lim):
            r, g, b = px[x, y]
            if r > 140 and g < 70 and b < 70:
                colunas_vermelhas.setdefault(x, []).append(y)

    if not colunas_vermelhas:
        return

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

    cab_xs = clusters[0]
    centro_x = (min(cab_xs) + max(cab_xs) + 1) // 2
    cx0 = max(0, centro_x - 13)
    cx1 = min(W, cx0 + 24)

    ys_cab = [y for x in cab_xs for y in colunas_vermelhas[x]]
    cy0 = max(0, min(ys_cab) - 1)
    bg_caixa = enem.getpixel((cx0, cy0))

    y_div = min(H - 2, cy0 + 16)
    y_fim = min(H, cy0 + 34)
    for y in range(min(H - 1, cy0 + 36), cy0 + 20, -1):
        tem_valido = False
        for x in range(cx0, cx1):
            r, g, b = px[x, y]
            if not _eh_fundo_folha(r, g, b, bg_ext, bg_caixa):
                tem_valido = True
                break
        if tem_valido:
            y_fim = y + 1
            break

    rec_topo = enem.crop((cx0, cy0, cx1, y_div))
    rec_base = enem.crop((cx0, y_div + 2, cx1, y_fim))

    comb = Image.new("RGB", (cx1 - cx0, rec_topo.height + rec_base.height), bg_ext)
    comb.paste(rec_topo, (0, 0))
    comb.paste(rec_base, (0, rec_topo.height))
    _colar_recorte_limpo(octo_rgb, comb, bg_ext, 0, 0, bg_caixa, unir_emenda=True)

    # Localiza a caixa exata do vaso vazio na folha original (a direita do polvo e sem vermelho)
    oy_comb = max(0, (32 - comb.height) // 2)
    oy_vaso = oy_comb + rec_topo.height

    vasos_candidatos = []
    for c in caixas:
        if c[0] >= cx1 - 2 and c[0] < W * 0.45 and c[1] >= y_div - 2:
            rw, rh = c[2] - c[0] + 1, c[3] - c[1] + 1
            _, amarelos, _, vermelhos = contar_cores_caixa(enem, c)
            if 14 <= rw <= 26 and 10 <= rh <= 18 and vermelhos == 0 and amarelos >= 4:
                vasos_candidatos.append(c)

    if vasos_candidatos:
        vasos_candidatos.sort(key=lambda c: c[0])
        vc = vasos_candidatos[0]
        bg_caixa_vaso = enem.getpixel((vc[0], vc[1]))
        rec_vaso = enem.crop((vc[0], vc[1], vc[2] + 1, vc[3] + 1))
        # Alinha a base do vaso exatamente com a base do polvo no slot 0
        base_slot0 = oy_comb + comb.height
        oy_vaso_exato = max(0, base_slot0 - rec_vaso.height)
        _colar_recorte_limpo(octo_rgb, rec_vaso, bg_ext, 48, 0, bg_caixa_vaso, offset_y_forcado=oy_vaso_exato, ignorar_vermelho=True)
    else:
        vx0 = min(W - 24, cx1 + 2)
        vx1 = min(W, vx0 + 24)
        bg_caixa_vaso = enem.getpixel((vx0, y_div + 3))
        rec_vaso = enem.crop((vx0, y_div + 3, vx1, y_fim))
        _colar_recorte_limpo(octo_rgb, rec_vaso, bg_ext, 48, 0, bg_caixa_vaso, offset_y_forcado=oy_vaso + 1, ignorar_vermelho=True)

    if len(clusters) >= 2:
        g_xs = clusters[1]
        if len(g_xs) <= 12:
            gx0 = max(0, min(g_xs) - 1)
            gx1 = min(W, max(g_xs) + 2)
            ys_g = [y for x in g_xs for y in colunas_vermelhas[x]]
            gy0 = max(0, min(ys_g) - 1)
            gy1 = min(H, max(ys_g) + 2)
            rec_gomo = enem.crop((gx0, gy0, gx1, gy1))
            _colar_recorte_limpo(octo_rgb, rec_gomo, bg_ext, 24, 0, bg_caixa)

def _gerar_sprites_dedicados_lake_fathom():
    octo_rgb = Image.new("RGB", (72, 32), PALETA_INIMIGOS[0])
    desenhar_grade_slot(octo_rgb, 0, 0, SPR_OCTOPUS_POTE, 5)
    desenhar_grade_slot(octo_rgb, 24, 0, SPR_GOMO_TENTACULO, 12)
    desenhar_grade_slot(octo_rgb, 48, 0, SPR_VASO_VAZIO, 5)

    sh_rgb = Image.new("RGB", (24, 32), PALETA_INIMIGOS[0])
    desenhar_grade_slot(sh_rgb, 0, 0, SPR_SEAHORSE, 9)

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        bg_ext = enem.getpixel((0, 0))
        caixas = extrair_caixas_folha(enem, min_w=6, min_h=6, max_w=70)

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
            bg_caixa_sh = enem.getpixel((c[0], c[1]))
            rec_sh = enem.crop((c[0], c[1], c[2] + 1, c[3] + 1))
            if rec_sh.width > 24:
                rec_sh = rec_sh.crop((0, 0, 24, rec_sh.height))
            _colar_recorte_limpo(sh_rgb, rec_sh, bg_ext, 0, 0, bg_caixa_sh)

        _extrair_polvo_e_gomo_originais(enem, bg_ext, octo_rgb, caixas)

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
