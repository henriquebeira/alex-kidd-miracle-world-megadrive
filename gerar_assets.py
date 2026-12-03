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

# 2. Converte a Tela de Título original para o formato 320x224 16 cores do SGDK
if os.path.exists("res/title_orig.png"):
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")

# 3. Extrai os sprites reais do Alex Kidd de res/alex_sheet_orig.png (5 quadros de 24x24 = 120x24)
if os.path.exists("res/alex_sheet_orig.png"):
    sheet_orig = Image.open("res/alex_sheet_orig.png").convert("RGB")
    w_orig, h_orig = sheet_orig.size
    # Ajusta caso a imagem salva tenha sido redimensionada pelo navegador (a original tem largura ~168px)
    if w_orig != 168:
        nova_altura = round(h_orig * (168 / w_orig))
        sheet_orig = sheet_orig.resize((168, nova_altura), Image.NEAREST)

    cor_fundo = sheet_orig.getpixel((0, 0))

    # Função para recortar uma caixa e remover a cor de fundo cinza
    def extrair_quadro(x1, y1, x2, y2, offset_x=4):
        bloco = Image.new("RGB", (24, 24), cor_fundo)
        recorte = sheet_orig.crop((x1, y1, x2, y2))
        bloco.paste(recorte, (offset_x, 0))
        return bloco

    # Coordenadas exatas da folha GORSAL (168px de largura):
    q_parado  = extrair_quadro(0,  1, 16, 25, offset_x=4)
    q_andando1 = extrair_quadro(16, 1, 32, 25, offset_x=4)
    q_andando2 = extrair_quadro(32, 1, 48, 25, offset_x=4)
    q_pulando = extrair_quadro(41, 25, 57, 49, offset_x=4)
    q_socando = extrair_quadro(16, 25, 40, 49, offset_x=0) # 24px de largura com o punho!

    tira_rgb = Image.new("RGB", (120, 24), cor_fundo)
    quadros = [q_parado, q_andando1, q_andando2, q_pulando, q_socando]
    for i, q in enumerate(quadros):
        tira_rgb.paste(q, (i * 24, 0))

    # Quantiza para 16 cores garantindo que a cor de fundo seja o índice 0 (transparente no Mega Drive)
    tira_quant = tira_rgb.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    idx_fundo = tira_quant.getpixel((0, 0))
    if idx_fundo != 0:
        pal = tira_quant.getpalette()
        # Troca a entrada 0 com idx_fundo na paleta e nos pixels
        c0 = pal[0:3]
        cf = pal[idx_fundo*3 : idx_fundo*3 + 3]
        pal[0:3] = cf
        pal[idx_fundo*3 : idx_fundo*3 + 3] = c0
        tira_quant.putpalette(pal)
        px = tira_quant.load()
        for y in range(24):
            for x in range(120):
                if px[x, y] == idx_fundo:
                    px[x, y] = 0
                elif px[x, y] == 0:
                    px[x, y] = idx_fundo

    tira_quant.save("res/alex_sprite.png")
    print("Sprites oficiais do Alex Kidd recortados com sucesso!")
else:
    # Fallback caso alex_sheet_orig.png ainda não tenha sido enviado
    img = Image.new("P", (120, 24), 0)
    img.putpalette([255, 0, 255, 255, 0, 0] + [0] * 762)
    draw = ImageDraw.Draw(img)
    for i in range(5):
        draw.rectangle([i*24+4, 2, i*24+18, 22], fill=1)
    img.save("res/alex_sprite.png")
