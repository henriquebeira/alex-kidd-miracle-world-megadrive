import os
from collections import deque
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

# 1. Converte a Tela de Título original para 320x224 16 cores
if os.path.exists("res/title_orig.png"):
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")

# 2. Extrai os 9 quadros limpos do Alex Kidd (288x32)
# Frames 0..3: Parado e Corrida | Frame 4: Pulando | Frame 5: Socando em pe
# Frames 6..7: Nadando (horizontal) | Frame 8: Socando nadando
if os.path.exists("res/alex_sheet_orig.png"):
    sheet_orig = Image.open("res/alex_sheet_orig.png").convert("RGB")
    w_orig, h_orig = sheet_orig.size
    if w_orig != 168:
        nova_altura = round(h_orig * (168 / w_orig))
        sheet_orig = sheet_orig.resize((168, nova_altura), Image.NEAREST)

    cor_fundo = sheet_orig.getpixel((0, 0))
    px = sheet_orig.load()
    W, H = sheet_orig.size

    def eh_fundo(rgb):
        return (
            abs(rgb[0] - cor_fundo[0]) < 45 and
            abs(rgb[1] - cor_fundo[1]) < 45 and
            abs(rgb[2] - cor_fundo[2]) < 45
        )

    limite_y = min(145, H)
    visitado = [[False] * W for _ in range(limite_y)]
    objetos = []

    for y in range(limite_y):
        for x in range(W):
            if not visitado[y][x] and not eh_fundo(px[x, y]):
                fila = deque([(x, y)])
                visitado[y][x] = True
                pixels_obj = []
                min_x, max_x, min_y, max_y = x, x, y, y

                while fila:
                    cx, cy = fila.popleft()
                    pixels_obj.append((cx, cy, px[cx, cy]))
                    if cx < min_x: min_x = cx
                    if cx > max_x: max_x = cx
                    if cy < min_y: min_y = cy
                    if cy > max_y: max_y = cy

                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < limite_y and not visitado[ny][nx]:
                                if not eh_fundo(px[nx, ny]):
                                    visitado[ny][nx] = True
                                    fila.append((nx, ny))

                if (max_x - min_x + 1) >= 10 and (max_y - min_y + 1) >= 10:
                    objetos.append({
                        "box": (min_x, min_y, max_x, max_y),
                        "pixels": pixels_obj,
                        "cy": (min_y + max_y) // 2
                    })

    f1 = sorted([o for o in objetos if o["cy"] < 26], key=lambda o: o["box"][0])
    f2 = sorted([o for o in objetos if 26 <= o["cy"] < 55], key=lambda o: o["box"][0])
    f5 = sorted([o for o in objetos if 112 <= o["cy"] < 140], key=lambda o: o["box"][0])

    def montar_quadro_32x32(obj, alinhar_esquerda=False):
        bloco = Image.new("RGB", (32, 32), cor_fundo)
        if not obj:
            return bloco
        min_x, min_y, max_x, max_y = obj["box"]
        rw = max_x - min_x + 1
        rh = max_y - min_y + 1
        off_x = 2 if alinhar_esquerda else max(0, (32 - rw) // 2)
        off_y = max(0, 32 - rh)
        bpx = bloco.load()
        for ox, oy, rgb in obj["pixels"]:
            tx = off_x + (ox - min_x)
            ty = off_y + (oy - min_y)
            if 0 <= tx < 32 and 0 <= ty < 32:
                bpx[tx, ty] = rgb
        return bloco

    q_parado      = montar_quadro_32x32(f1[3] if len(f1) > 3 else (f1[0] if f1 else None))
    q_passo1      = montar_quadro_32x32(f1[0] if len(f1) > 0 else None)
    q_passo2      = montar_quadro_32x32(f1[1] if len(f1) > 1 else None)
    q_passo3      = montar_quadro_32x32(f1[2] if len(f1) > 2 else None)
    q_pulando     = montar_quadro_32x32(f2[2] if len(f2) > 2 else None)
    q_socando     = montar_quadro_32x32(f2[1] if len(f2) > 1 else None, alinhar_esquerda=True)
    q_nadando1    = montar_quadro_32x32(f5[0] if len(f5) > 0 else q_pulando)
    q_nadando2    = montar_quadro_32x32(f5[1] if len(f5) > 1 else q_nadando1)
    q_soco_nado   = montar_quadro_32x32(f5[2] if len(f5) > 2 else q_nadando1, alinhar_esquerda=True)

    quadros = [
        q_parado, q_passo1, q_passo2, q_passo3,
        q_pulando, q_socando,
        q_nadando1, q_nadando2, q_soco_nado
    ]

    tira_rgb = Image.new("RGB", (32 * len(quadros), 32), cor_fundo)
    for i, q in enumerate(quadros):
        tira_rgb.paste(q, (i * 32, 0))

    tira_quant = tira_rgb.quantize(colors=16, method=Image.Quantize.FASTOCTREE)
    idx_fundo = tira_quant.getpixel((0, 0))
    if idx_fundo != 0:
        pal = tira_quant.getpalette()
        c0 = pal[0:3]
        cf = pal[idx_fundo*3 : idx_fundo*3 + 3]
        pal[0:3] = cf
        pal[idx_fundo*3 : idx_fundo*3 + 3] = c0
        tira_quant.putpalette(pal)
        qpx = tira_quant.load()
        for y in range(32):
            for x in range(32 * len(quadros)):
                if qpx[x, y] == idx_fundo:
                    qpx[x, y] = 0
                elif qpx[x, y] == 0:
                    qpx[x, y] = idx_fundo

    tira_quant.save("res/alex_sprite.png")

# 3. Cria o tileset vertical da Fase 1 (16x160 -> 10 blocos de 16x16)
PALETA_FASE1 = [
    (0, 0, 255),      # 0: Azul céu
    (0, 0, 0),        # 1: Preto
    (0, 170, 0),      # 2: Verde grama escuro
    (85, 255, 85),    # 3: Verde grama brilho
    (170, 85, 0),     # 4: Marrom pedra
    (85, 0, 0),       # 5: Marrom escuro sombra
    (255, 170, 85),   # 6: Bege brilho pedra
    (255, 255, 0),    # 7: Amarelo bloco estrela / moeda
    (255, 170, 0),    # 8: Laranja sombra
    (255, 255, 255),  # 9: Branco nuvem / pedra redonda
    (170, 170, 255),  # 10: Azul claro sombra nuvem
    (85, 170, 255),   # 11: Azul agua
    (170, 0, 170),    # 12: Roxo bloco armadilha / caveira
    (0, 0, 0),        # 13
    (0, 0, 0),        # 14
    (255, 255, 255),  # 15: Branco puro para o texto do placar (VDP_drawText)
]

pal_f1 = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
tiles_f1 = Image.new("P", (16, 160), 0)
tiles_f1.putpalette(pal_f1)
d = ImageDraw.Draw(tiles_f1)

# Bloco 0 (y = 0..15): Ceu azul

# Bloco 1 (y = 16..31): Grama com terra
d.rectangle([0, 16, 15, 31], fill=4)
d.rectangle([0, 16, 15, 22], fill=2)
d.rectangle([1, 17, 6, 19], fill=3)
d.rectangle([9, 17, 14, 19], fill=3)
d.line([0, 16, 15, 16], fill=1)
d.line([0, 23, 3, 23], fill=1)
d.line([4, 24, 8, 24], fill=1)
d.line([9, 23, 15, 23], fill=1)

# Bloco 2 (y = 32..47): Pedra / Terra solida
d.rectangle([0, 32, 15, 47], fill=5)
d.rounded_rectangle([1, 33, 8, 39], radius=2, fill=4, outline=1)
d.point((3, 34), fill=6)
d.rounded_rectangle([9, 33, 14, 40], radius=2, fill=4, outline=1)
d.point((11, 34), fill=6)
d.rounded_rectangle([1, 40, 6, 46], radius=2, fill=4, outline=1)
d.point((3, 41), fill=6)
d.rounded_rectangle([7, 41, 14, 46], radius=2, fill=4, outline=1)
d.point((9, 42), fill=6)

# Bloco 3 (y = 48..63): Bloco Estrela / ?
d.rectangle([0, 48, 15, 63], fill=7, outline=1)
d.line([1, 62, 14, 62], fill=8)
d.line([14, 49, 14, 62], fill=8)
estrela_pts = [(7, 51), (9, 54), (12, 54), (10, 57), (11, 60), (7, 58), (3, 60), (4, 57), (2, 54), (5, 54)]
d.polygon(estrela_pts, fill=8, outline=1)

# Bloco 4 (y = 64..79): Nuvem decorativa
d.ellipse([2, 68, 9, 75], fill=9)
d.ellipse([6, 66, 13, 75], fill=9)
d.ellipse([1, 70, 14, 77], fill=9)
d.line([2, 77, 13, 77], fill=10)

# Bloco 5 (y = 80..95): Saco de Dinheiro
d.ellipse([3, 84, 12, 94], fill=7, outline=1)
d.polygon([(5, 81), (10, 81), (8, 84), (7, 84)], fill=8, outline=1)
d.line([7, 87, 8, 91], fill=1)

# Bloco 6 (y = 96..111): Pedra Quebravel
d.rounded_rectangle([1, 97, 14, 110], radius=4, fill=6, outline=1)
d.arc([3, 99, 12, 108], start=180, end=270, fill=9)
d.arc([3, 99, 12, 108], start=0, end=90, fill=4)

# Bloco 7 (y = 112..127): Agua
d.rectangle([0, 112, 15, 127], fill=11)
d.point((3, 115), fill=9)
d.point((11, 120), fill=9)
d.point((6, 124), fill=9)

# Bloco 8 (y = 128..143): Coral / Parede Subaquatica
d.rectangle([0, 128, 15, 143], fill=2, outline=1)
d.rounded_rectangle([2, 130, 7, 135], radius=2, fill=3, outline=1)
d.rounded_rectangle([8, 136, 13, 141], radius=2, fill=3, outline=1)

# Bloco 9 (y = 144..159): Bloco Caveira / Armadilha
d.rectangle([0, 144, 15, 159], fill=12, outline=1)
d.ellipse([4, 146, 11, 153], fill=9, outline=1)
d.rectangle([5, 153, 10, 157], fill=9, outline=1)
d.point((6, 149), fill=1)
d.point((9, 149), fill=1)

tiles_f1.save("res/tiles_fase1.png")

# 4. Cria folha de sprites dos Inimigos e Bolinho de Arroz (72x24)
PALETA_INIMIGOS = [
    (255, 0, 255),    # 0: Transparente
    (0, 0, 0),        # 1: Preto contorno
    (170, 170, 0),    # 2: Verde-oliva passaro
    (255, 255, 85),   # 3: Amarelo bico/barriga
    (255, 0, 0),      # 4: Vermelho olho
    (255, 255, 255),  # 5: Branco bolinho de arroz (Onigiri)
    (85, 85, 85),     # 6: Alga nori escura
] + [(0, 0, 0)] * 9

pal_ini = [c for cor in PALETA_INIMIGOS for c in cor] + [0] * (768 - len(PALETA_INIMIGOS) * 3)
spr_ini = Image.new("P", (72, 24), 0)
spr_ini.putpalette(pal_ini)
di = ImageDraw.Draw(spr_ini)

di.ellipse([5, 7, 19, 17], fill=2, outline=1)
di.polygon([(2, 11), (6, 9), (6, 14)], fill=3, outline=1)
di.point((8, 10), fill=4)
di.polygon([(10, 8), (15, 2), (18, 9)], fill=3, outline=1)
di.line([18, 12, 22, 10], fill=1)

di.ellipse([29, 7, 43, 17], fill=2, outline=1)
di.polygon([(26, 11), (30, 9), (30, 14)], fill=3, outline=1)
di.point((32, 10), fill=4)
di.polygon([(34, 13), (38, 21), (42, 13)], fill=3, outline=1)
di.line([42, 12, 46, 14], fill=1)

di.polygon([(60, 4), (50, 21), (70, 21)], fill=5, outline=1)
di.rectangle([56, 15, 64, 21], fill=6, outline=1)

spr_ini.save("res/inimigos_sprite.png")
