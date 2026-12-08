import os
from collections import deque
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

CORES_INI = {
    '.': 0, 'K': 1, 'G': 2, 'Y': 3, 'R': 4,
    'W': 5, 'E': 6, 'O': 7, 'P': 8
}

SPR_PASSARO_1 = [
    ".........KKKKKK.........",
    ".......KKYYYYYYKK.......",
    "......KYYYYYYYYYYK......",
    ".....KYYYYYYYYYYYYK.....",
    "....KKKYYYYYYYYYYYK.....",
    "..KKGGGKKYYYYYYYYYK.....",
    ".KGWWGGGGKKYYYYYYK......",
    "KGGWRGGGGGGKKKKKK.......",
    "YYYYGGGGGGGGGGGGGKK.....",
    "KYYYGGGGGGGGGGGGGGGKK...",
    ".KKKGGGGGGGGGGGGGGKK....",
    "....KKKKGGGGGGGGKK......",
    "........KKKKKKKK........",
]

SPR_PASSARO_2 = [
    "....KKKK................",
    "..KKGGGGKK..............",
    ".KGWWGGGGKK.............",
    "KGGWRGGGGGGKKKKKK.......",
    "YYYYGGGGGGGGGGGGGKK.....",
    "KYYYGGGGGGGGGGGGGGGKK...",
    ".KKKGGGGGGGGGGGGGGKK....",
    "....KKKKGGGGGGGGKK......",
    "......KKYYYYYYYYKK......",
    ".....KYYYYYYYYYYK.......",
    "......KYYYYYYYYK........",
    ".......KKYYYYKK.........",
    ".........KKKK...........",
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

def _colar_sprite_24x24(img_p, slot_x, slot_y, linhas):
    px = img_p.load()
    off_y = max(0, (24 - len(linhas)) // 2)
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            val = CORES_INI.get(ch, 0)
            if val != 0:
                px[slot_x + x, slot_y + off_y + y] = val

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
                if (x1 - x0 + 1) >= 15 and (y1 - y0 + 1) >= 15 and (x1 - x0 + 1) <= 65:
                    caixas.append((x0, y0, x1, y1))
    return caixas

def _colar_quadro_enemies(spr_rgb, img_src, box, metade_idx, slot_x, slot_y):
    x0, y0, x1, y1 = box
    recorte = img_src.crop((x0, y0, x1 + 1, y1 + 1))
    rw, rh = recorte.size
    if rw >= 30 and rh <= 28:
        meio = rw // 2
        recorte = recorte.crop((metade_idx * meio, 0, (metade_idx + 1) * meio, rh))
        rw, rh = recorte.size

    cor_caixa = recorte.getpixel((0, 0))
    rpx = recorte.load()
    ox = slot_x + max(0, (24 - rw) // 2)
    oy = slot_y + max(0, (24 - rh) // 2)
    dpx = spr_rgb.load()

    for y in range(24):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]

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

    # Linha 0: Passaro + Onigiri limpo
    _colar_sprite_24x24(spr_base, 0, 0, SPR_PASSARO_1)
    _colar_sprite_24x24(spr_base, 24, 0, SPR_PASSARO_2)
    _colar_sprite_24x24(spr_base, 48, 0, SPR_ONIGIRI)

    spr_rgb = spr_base.convert("RGB")

    if os.path.exists("res/enemies_orig.png"):
        enem = Image.open("res/enemies_orig.png").convert("RGB")
        W, H = enem.size
        caixas = _extrair_caixas_enemies(enem)

        # 1. SMALL FISH: primeira fileira no topo de enemies_orig.png (y < 14% de H)
        small_fishes = sorted([c for c in caixas if c[1] < H * 0.14 and c[0] < W * 0.45], key=lambda c: c[0])
        if small_fishes:
            topo_sf = min(c[1] for c in small_fishes)
            small_fishes = [c for c in small_fishes if abs(c[1] - topo_sf) <= 4]
            for i in range(2):
                sf = small_fishes[min(i, len(small_fishes) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, sf, i if len(small_fishes) == 1 else 0, i * 24, 24)
            _colar_quadro_enemies(spr_rgb, enem, small_fishes[0], 0, 48, 24)

        # 2. MERMAN: mini-boss alto (altura >= 21px) na metade inferior de enemies_orig.png (y > 60% de H)
        mermen = sorted([c for c in caixas if c[1] > H * 0.60 and (c[3] - c[1] + 1) >= 21 and c[0] < W * 0.45], key=lambda c: c[0])
        if mermen:
            topo_m = min(c[1] for c in mermen)
            mermen = [c for c in mermen if abs(c[1] - topo_m) <= 4]
            for i in range(2):
                mm = mermen[min(i, len(mermen) - 1)]
                _colar_quadro_enemies(spr_rgb, enem, mm, i if len(mermen) == 1 else 0, i * 24, 48)
            _colar_quadro_enemies(spr_rgb, enem, mermen[0], 0, 48, 48)

    spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
    spr_p.save("res/inimigos_sprite.png")
