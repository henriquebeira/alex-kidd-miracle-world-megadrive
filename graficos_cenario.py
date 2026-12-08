from PIL import Image, ImageDraw

PALETA_FASE1 = [
    (0, 0, 255),      # 0: Azul ceu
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
    (255, 255, 255),  # 15: Branco puro para o texto do placar
]

PALETA_INIMIGOS = [
    (255, 0, 255),    # 0: Transparente
    (0, 0, 0),        # 1: Preto contorno
    (170, 170, 0),    # 2: Verde-oliva passaro
    (255, 255, 85),   # 3: Amarelo bico / barriga / peixe
    (255, 0, 0),      # 4: Vermelho olho / polvo
    (255, 255, 255),  # 5: Branco bolinho de arroz (Onigiri) / brilho
    (85, 85, 85),     # 6: Alga nori escura
    (255, 170, 0),    # 7: Laranja peixe-assassino
    (255, 85, 170),   # 8: Rosa sombra polvo
] + [(0, 0, 0)] * 7

def preparar_tiles_fase1():
    pal_f1 = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
    tiles_f1 = Image.new("P", (16, 160), 0)
    tiles_f1.putpalette(pal_f1)
    d = ImageDraw.Draw(tiles_f1)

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

    # Bloco 3 (y = 48..63): Bloco Estrela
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

def preparar_sprites_inimigos():
    pal_ini = [c for cor in PALETA_INIMIGOS for c in cor] + [0] * (768 - len(PALETA_INIMIGOS) * 3)
    spr_ini = Image.new("P", (72, 72), 0)
    spr_ini.putpalette(pal_ini)
    di = ImageDraw.Draw(spr_ini)

    # --- LINHA 0 (y = 0..23): Passaro (frames 0, 1) + Onigiri (frame 2) ---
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

    # --- LINHA 1 (y = 24..47): Peixe-Assassino (frames 0, 1, 2) ---
    for col, cauda_dx in enumerate([0, -2, 0]):
        ox = col * 24
        di.ellipse([ox + 3, 30, ox + 17, 41], fill=7, outline=1)
        di.polygon([(ox + 16, 35), (ox + 22, 29 + cauda_dx), (ox + 22, 41 - cauda_dx)], fill=3, outline=1)
        di.polygon([(ox + 9, 30), (ox + 13, 26), (ox + 14, 30)], fill=3, outline=1)
        di.point((ox + 6, 33), fill=5)
        di.point((ox + 6, 34), fill=1)
        di.line([ox + 3, 37, ox + 8, 37], fill=1)

    # --- LINHA 2 (y = 48..71): Polvo (frames 0, 1, 2) ---
    for col, spread in enumerate([0, 2, 0]):
        ox = col * 24
        di.ellipse([ox + 5, 50, ox + 18, 62], fill=4, outline=1)
        di.ellipse([ox + 7, 52, ox + 11, 55], fill=8)
        di.rectangle([ox + 8, 56, ox + 10, 58], fill=5)
        di.rectangle([ox + 13, 56, ox + 15, 58], fill=5)
        di.point((ox + 9, 57), fill=1)
        di.point((ox + 14, 57), fill=1)
        # Tentaculos
        di.line([ox + 7, 61, ox + 5 - spread, 68], fill=4, width=2)
        di.line([ox + 10, 62, ox + 10, 69], fill=4, width=2)
        di.line([ox + 13, 62, ox + 13, 69], fill=4, width=2)
        di.line([ox + 16, 61, ox + 18 + spread, 68], fill=4, width=2)

    spr_ini.save("res/inimigos_sprite.png")

