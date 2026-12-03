import os
import glob
import gzip
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

# 1. Descompacta automaticamente todos os arquivos .vgm que vierem em formato GZip (.vgz)
for caminho_vgm in glob.glob("res/*.vgm"):
    with open(caminho_vgm, "rb") as f:
        cabecalho = f.read(2)
    if cabecalho == b"\x1f\x8b":
        with gzip.open(caminho_vgm, "rb") as fg:
            dados_descomprimidos = fg.read()
        with open(caminho_vgm, "wb") as fout:
            fout.write(dados_descomprimidos)
        print(f"{caminho_vgm} descompactado para VGM puro!")

# 2. Converte a Tela de Título original para o formato 320x224 16 cores do SGDK
if os.path.exists("res/title_orig.png"):
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")

# 3. Prepara a folha de sprites do Alex Kidd (4 quadros de 16x24 = 64x24 indexado 16 cores)
# Paleta fixa do personagem (índice 0 = transparente)
PALETA_ALEX = [
    (255, 0, 255),    # 0: Transparente (Magenta)
    (0, 0, 0),        # 1: Preto (cabelo / contorno)
    (255, 170, 85),   # 2: Pele (rosto / mãos)
    (255, 0, 0),      # 3: Vermelho (macacão)
    (255, 255, 0),    # 4: Amarelo (detalhes)
    (255, 255, 255),  # 5: Branco (olhos)
    (170, 85, 0),     # 6: Marrom (sapatos)
] + [(0, 0, 0)] * 9

pal_plana = [c for cor in PALETA_ALEX for c in cor] + [0] * (768 - len(PALETA_ALEX) * 3)
sheet = Image.new("P", (64, 24), 0)
sheet.putpalette(pal_plana)
draw = ImageDraw.Draw(sheet)

# Desenha 4 quadros pixel-art do Alex Kidd (Parado, Andando 1, Andando 2, Pulando)
for frame in range(4):
    ox = frame * 16
    # Cabelo e orelha
    draw.rectangle([ox+3, 2, ox+12, 9], fill=1)
    draw.rectangle([ox+2, 5, ox+4, 8], fill=2)
    # Rosto e olho
    draw.rectangle([ox+5, 4, ox+13, 10], fill=2)
    draw.rectangle([ox+11, 5, ox+12, 7], fill=5)
    draw.point((ox+12, 6), fill=1)
    # Macacão vermelho
    draw.rectangle([ox+4, 11, ox+11, 18], fill=3)
    draw.rectangle([ox+6, 12, ox+9, 14], fill=4)
    # Braços e pés variando por quadro de animação
    if frame == 0: # Parado
        draw.rectangle([ox+4, 19, ox+7, 22], fill=6)
        draw.rectangle([ox+9, 19, ox+12, 22], fill=6)
    elif frame == 1: # Passo 1
        draw.rectangle([ox+2, 19, ox+6, 22], fill=6)
        draw.rectangle([ox+10, 18, ox+13, 21], fill=6)
    elif frame == 2: # Passo 2
        draw.rectangle([ox+10, 19, ox+14, 22], fill=6)
        draw.rectangle([ox+3, 18, ox+6, 21], fill=6)
    elif frame == 3: # Pulando / Soco
        draw.rectangle([ox+11, 11, ox+15, 14], fill=2) # Punho estendido
        draw.rectangle([ox+3, 17, ox+7, 20], fill=6)
        draw.rectangle([ox+9, 19, ox+13, 22], fill=6)

sheet.save("res/alex_sprite.png")
print("Folha de sprites res/alex_sprite.png gerada com sucesso!")
