import os
import gzip
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

# 1. Verifica se res/title_music.vgm está comprimido em GZip (.vgz) e descompacta automaticamente
caminho_vgm = "res/title_music.vgm"
if os.path.exists(caminho_vgm):
    with open(caminho_vgm, "rb") as f:
        cabecalho = f.read(2)
    # Arquivos GZip sempre começam com os bytes 0x1f 0x8b
    if cabecalho == b"\x1f\x8b":
        with gzip.open(caminho_vgm, "rb") as fg:
            dados_descomprimidos = fg.read()
        with open(caminho_vgm, "wb") as fout:
            fout.write(dados_descomprimidos)
        print("title_music.vgm descompactado de GZip (.vgz) para VGM puro!")

# 2. Converte a Tela de Título original para o formato 320x224 16 cores do SGDK
if os.path.exists("res/title_orig.png"):
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")
    print("Tela de titulo original convertida para SGDK com sucesso!")
else:
    img = Image.new("P", (320, 224), 0)
    img.putpalette([255, 255, 170, 0, 0, 0, 255, 0, 0, 255, 255, 255] + [0] * 756)
    draw = ImageDraw.Draw(img)
    draw.text((85, 95), "ALEX KIDD IN MIRACLE WORLD", fill=2)
    draw.text((115, 125), "PRESS START", fill=1)
    img.save("res/title_screen.png")
