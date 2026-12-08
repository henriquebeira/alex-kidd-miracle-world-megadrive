import os
from collections import deque
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

CORES_INI = {
    '.': 0, 'K': 1, 'G': 2, 'Y': 3, 'R': 4,
    'W': 5, 'E': 6, 'O': 7, 'P': 8
}

SPR_PASSARO_FALLBACK_1 = [
    ".........KKKKKK.........",
    ".......KKYYYYYYKK.......",
    "..KKGGGKKYYYYYYYYYK.....",
    ".KGWWGGGGKKYYYYYYK......",
    "KGGWRGGGGGGKKKKKK.......",
    "YYYYGGGGGGGGGGGGGKK.....",
    "KYYYGGGGGGGGGGGGGGGKK...",
    ".KKKGGGGGGGGGGGGGGKK....",
    "....KKKKGGGGGGGGKK......",
]

SPR_ONIGIRI = [
    ".........KKKK...........",
    "........KWWWWK..........",
    ".......KWWWWWWK.........",
    "......KWWWWWWWWK........",
    ".....KWWWWWWWWWWK.......",
    "....KWWWWWWWWWWWWK......",
    "...KWWKKWWWWWWKKWWK.....",
    "..KWWWKKWWWWWWKKWWWK....",
    ".KWWWWWWWWKKWWWWWWWWK...",
    ".KWWWWWWEEEEEEWWWWWWK...",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    ".KKKKKKKKKKKKKKKKKKKK...",
]

SPR_PEIXE_1 = [
    ".........KKKK...........",
    ".......KKGGGGKK.........",
    ".....KKGGGGGGGGGK...KK..",
    "...KKGGGGGGGGGGGOK.KGGK.",
    "..KGGGWWGGGGGGGGGGKGGGK.",
    ".KGGGWKKGGGGGGGGGGKGGGK.",
    "KGGGGGWWGGGGGGGGGGKGGGK.",
    "KGGGGGGGGGGGGGGGGGKGGGK.",
    ".KKKYYYYYYYYYYYYYYKGGGK.",
    "...KKKYYYYYYYYYYYYKGGGK.",
    "..KWWWYYYYYYYYYYYYK.KGGK",
    "...KKKKKKKKKKKKKKK...KK.",
    ".......KKYYYYKK.........",
]

SPR_PEIXE_2 = [
    ".........KKKK...........",
    ".......KKGGGGKK.........",
    ".....KKGGGGGGGGGK.......",
    "...KKGGGGGGGGGGGOK..KK..",
    "..KGGGWWGGGGGGGGGGKKGGK.",
    ".KGGGWKKGGGGGGGGGGKGGGK.",
    "KGGGGGWWGGGGGGGGGGKGGGK.",
    "KGGGGGGGGGGGGGGGGGKGGGK.",
    ".KKKYYYYYYYYYYYYYYKGGGK.",
    "...KKKYYYYYYYYYYYYKKGGK.",
    "..KWWWYYYYYYYYYYYYK.KK..",
    "...KKKKKKKKKKKKKKK......",
    ".......KKYYYYKK.........",
]

SPR_POLVO_1 = [
    ".......KKKKKKKK.........",
    ".....KKRRRRRRRRKK.......",
    "....KRRPPRRRRRRRRK......",
    "...KRRPPRRRRRRRRRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "....KRRRRRRRRRRRRK......",
    ".....KKKKKKKKKKKK.......",
    "....KRRK.KRRK.KRRK......",
    "...KRRK..KRRK..KRRK.....",
    "..KRRK...KRRK...KRRK....",
    "..KKK....KKK....KKK.....",
]

SPR_POLVO_2 = [
    ".......KKKKKKKK.........",
    ".....KKRRRRRRRRKK.......",
    "....KRRPPRRRRRRRRK......",
    "...KRRPPRRRRRRRRRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "....KRRRRRRRRRRRRK......",
    ".....KKKKKKKKKKKK.......",
    ".....KRRK.KRRK.KRRK.....",
    ".....KRRK.KRRK.KRRK.....",
    "......KRRKKRRKKRRK......",
    ".......KKKKKKKKKK.......",
]


def _colar_sprite_24x24(img_p, slot_x, slot_y, linhas):
    px = img_p.load()
    off_y = max(0, (24 - len(linhas)) // 2)
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            val = CORES_INI.get(ch, 0)
            if val != 0:
                px[slot_x + x, slot_y + off_y + y] = val


def _extrair_passaros_originais(spr_rgb):
    if not os.path.exists("res/enemies_orig.png"):
        return
    enem = Image.open("res/enemies_orig.png").convert("RGB")
    W, H = enem.size
    px = enem.load()
    bg_ext = px[0, 0]
    vis = [[False] * W for _ in range(int(H * 0.12))]
    caixas = []

    def eh_fundo_bege(c):
        return abs(c[0] - bg_ext[0]) < 20 and abs(c[1] - bg_ext[1]) < 20 and abs(c[2] - bg_ext[2]) < 20

    for y in range(int(H * 0.12)):
        for x in range(int(W * 0.5)):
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
                            if 0 <= nx < int(W * 0.5) and 0 <= ny < int(H * 0.12) and not vis[ny][nx] and not eh_fundo_bege(px[nx, ny]):
                                vis[ny][nx] = True
                                fila.append((nx, ny))
                if (x1 - x0 + 1) >= 15 and (y1 - y0 + 1) >= 15:
                    caixas.append((x0, y0, x1, y1))

    if not caixas:
        return
    topo_y = min(c[1] for c in caixas)
    birds = sorted([c for c in caixas if abs(c[1] - topo_y) <= 4], key=lambda c: c[0])

    for idx in range(2):
        box = birds[min(idx, len(birds) - 1)]
        x0, y0, x1, y1 = box
        recorte = enem.crop((x0, y0, x1 + 1, y1 + 1))
        rw, rh = recorte.size
        if rw >= 30:
            metade = rw // 2
            recorte = recorte.crop((idx * metade, 0, (idx + 1) * metade, rh))
            rw, rh = recorte.size
        cor_caixa = recorte.getpixel((0, 0))
        rpx = recorte.load()
        ox = idx * 24 + max(0, (24 - rw) // 2)
        oy = max(0, (24 - rh) // 2)
        dpx = spr_rgb.load()
        for y in range(24):
            for x in range(24):
                dpx[idx * 24 + x, y] = PALETA_INIMIGOS[0]
        for y in range(min(24, rh)):
            for x in range(min(24, rw)):
                r, g, b = rpx[x, y]
                if abs(r - cor_caixa[0]) < 15 and abs(g - cor_caixa[1]) < 15 and abs(b - cor_caixa[2]) < 15:
                    continue
                dpx[ox + x, oy + y] = (r, g, b)


def preparar_sprites_inimigos():
    pal_flat = [c for cor in PALETA_INIMIGOS for c in cor] + [0] * (768 - len(PALETA_INIMIGOS) * 3)
    spr_base = Image.new("P", (72, 72), 0)
    spr_base.putpalette(pal_flat)

    _colar_sprite_24x24(spr_base, 0, 0, SPR_PASSARO_FALLBACK_1)
    _colar_sprite_24x24(spr_base, 24, 0, SPR_PASSARO_FALLBACK_1)
    _colar_sprite_24x24(spr_base, 48, 0, SPR_ONIGIRI)

    _colar_sprite_24x24(spr_base, 0, 24, SPR_PEIXE_1)
    _colar_sprite_24x24(spr_base, 24, 24, SPR_PEIXE_2)
    _colar_sprite_24x24(spr_base, 48, 24, SPR_PEIXE_1)

    _colar_sprite_24x24(spr_base, 0, 48, SPR_POLVO_1)
    _colar_sprite_24x24(spr_base, 24, 48, SPR_POLVO_2)
    _colar_sprite_24x24(spr_base, 48, 48, SPR_POLVO_1)

    spr_rgb = spr_base.convert("RGB")
    _extrair_passaros_originais(spr_rgb)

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
