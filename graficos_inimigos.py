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
    if abs(r - bg_ext[0]) <= 22 and abs(g - bg_ext[1]) <= 22 and abs(b - bg_ext[2]) <= 22:
        return True
    # Remove qualquer cinza neutro das caixas internas da folha (claro ou escuro), mantendo preto (r<40)
    if r >= 80 and g >= 80 and b >= 80 and abs(r - g) <= 16 and abs(g - b) <= 20:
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

    if len(pixels) < 12:
        return False

    dpx = destino_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    for px_x, px_y, cor in pixels:
        dpx[px_x, px_y] = cor
    dpx[slot_x, slot_y] = PALETA_INIMIGOS[0]
    return True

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

        # 1. Cavalo-Marinho original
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

        # 2. Polvo + Pote originais na coluna extrema esquerda (x < 18% W, y >= 84% H)
        caixas_octo = [c for c in caixas if c[0] < W * 0.18 and c[1] >= H * 0.84]
        if caixas_octo:
            caixas_octo.sort(key=lambda c: (c[1], c[0]))
            cab = caixas_octo[0]
            potes = [c for c in caixas_octo if c[1] > cab[1] and abs(c[0] - cab[0]) <= 10]

            if potes:
                vaso = potes[0]
                x0 = min(cab[0], vaso[0])
                x1 = max(cab[2], vaso[2])
                rec_cab = enem.crop((x0, cab[1], min(W, x1 + 1), cab[3] + 1))
                rec_vaso = enem.crop((x0, vaso[1], min(W, x1 + 1), vaso[3] + 1))

                comb = Image.new("RGB", (rec_cab.width, rec_cab.height + rec_vaso.height), bg_ext)
                comb.paste(rec_cab, (0, 0))
                comb.paste(rec_vaso, (0, rec_cab.height))
                if comb.width > 24:
                    comb = comb.crop((comb.width - 24, 0, comb.width, comb.height))
                _colar_recorte_limpo(octo_rgb, comb, bg_ext, 0, 0)
            else:
                rec_cab = enem.crop((cab[0], cab[1], min(W, cab[2] + 1), min(H, cab[3] + 1)))
                if rec_cab.width > 24:
                    rec_cab = rec_cab.crop((rec_cab.width - 24, 0, rec_cab.width, rec_cab.height))
                _colar_recorte_limpo(octo_rgb, rec_cab, bg_ext, 0, 0)

            # 3. Bolinha vermelha original logo a direita do polvo (x entre cab[2] e 28% W, y >= 84% H)
            gomos = [
                c for c in caixas
                if cab[2] < c[0] < W * 0.28 and c[1] >= H * 0.84 and (c[3] - c[1]) <= 14
            ]
            if gomos:
                gomos.sort(key=lambda c: (c[1], c[0]))
                g = gomos[0]
                rec_gomo = enem.crop((g[0], g[1], g[2] + 1, g[3] + 1))
                _colar_recorte_limpo(octo_rgb, rec_gomo, bg_ext, 24, 0)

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
