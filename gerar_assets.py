import os
import re
import glob
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

PALETA_TITULO_SMS = [
    (0, 85, 255),     # 0: Azul céu de fundo
    (0, 0, 0),        # 1: Preto (contorno)
    (255, 255, 255),  # 2: Branco
    (255, 170, 85),   # 3: Pele
    (255, 0, 0),      # 4: Vermelho
    (255, 255, 0),    # 5: Amarelo
    (0, 170, 0),      # 6: Verde escuro
    (85, 255, 85),    # 7: Verde claro
    (170, 85, 0),     # 8: Marrom
    (255, 170, 0),    # 9: Laranja
    (85, 170, 255),   # 10: Azul claro
    (0, 0, 170),      # 11: Azul escuro
    (170, 170, 170),  # 12: Cinza claro
    (85, 85, 85),     # 13: Cinza escuro
    (255, 85, 170),   # 14: Rosa
    (85, 255, 255),   # 15: Ciano
]

def criar_imagem_indexada(largura, altura, cor_fundo=0):
    img = Image.new("P", (largura, altura), cor_fundo)
    pal = [c for cor in PALETA_TITULO_SMS for c in cor] + [0] * (768 - len(PALETA_TITULO_SMS) * 3)
    img.putpalette(pal)
    return img

# Cria a tela de título 320x224 com moldura e texto estilizado enquanto mapeamos os offsets do asm
img = criar_imagem_indexada(320, 224, 0)
draw = ImageDraw.Draw(img)

# Chão verde e marrom na parte inferior
draw.rectangle([0, 184, 319, 191], fill=7)
draw.rectangle([0, 192, 319, 223], fill=8)

# Caixa do logotipo central
draw.rectangle([40, 36, 280, 116], fill=11, outline=2)
draw.rectangle([44, 40, 276, 112], fill=1, outline=5)

# Textos do título usando índices da paleta
draw.text((88, 56), "ALEX KIDD IN", fill=4)
draw.text((82, 76), "MIRACLE WORLD", fill=5)
draw.text((98, 145), "PRESS START", fill=2)
draw.text((76, 202), "MEGA DRIVE PORT 2026", fill=5)

img.save("res/title_screen.png")
print("res/title_screen.png gerado com sucesso!")
