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

# 3. Extrai e limpa os sprites oficiais do Alex Kidd (5 quadros de 24x24 = 120x24)
if os.path.exists("res/alex_sheet_orig.png"):
    sheet_orig = Image.open("res/alex_sheet_orig.png").convert("RGB")
    w_orig, h_orig = sheet_orig.size
    if w_orig != 168:
        nova_altura = round(h_orig * (168 / w_orig))
        sheet_orig = sheet_orig.resize((168, nova_altura), Image.NEAREST)

    cor_fundo = sheet_orig.getpixel((0, 0))

    def eh_fundo(rgb):
        # Considera fundo qualquer tom próximo ao cinza de fundo da folha
        return abs(rgb[0] - cor_fundo[0]) < 15 and abs(rgb[1] - cor_fundo[1]) < 15 and abs(rgb[2] - cor_fundo[2]) < 15

    def encontrar_sprites_na_faixa(y_ini, y_fim):
        """Encontra automaticamente a caixa exata de cada sprite separado por colunas de fundo."""
        px = sheet_orig.load()
        sprites_encontrados = []
        em_sprite = False
        x_inicio = 0

        for x in range(sheet_orig.width):
            tem_pixel = any(not eh_fundo(px[x, y]) for y in range(y_ini, min(y_fim, sheet_orig.height)))
            if tem_pixel and not em_sprite:
                em_sprite = True
                x_inicio = x
            elif not tem_pixel and em_sprite:
                em_sprite = False
                if x - x_inicio >= 8: # Ignora sujeiras isoladas menores que 8px
                    # Descobre topo e base exatos dentro dessa largura
                    ys = [y for y in range(y_ini, min(y_fim, sheet_orig.height)) for xx in range(x_inicio, x) if not eh_fundo(px[xx, y])]
                    if ys:
                        sprites_encontrados.append((x_inicio, min(ys), x, max(ys) + 1))
        return sprites_encontrados

    # Detecta automaticamente os bonequinhos da Fileira 1 (andando) e Fileira 2 (soco/pulo)
    fileira1 = encontrar_sprites_na_faixa(0, 25)
    fileira2 = encontrar_sprites_na_faixa(25, 50)

    def centralizar_em_24x24(caixa, alinhar_esquerda=False):
        bloco = Image.new("RGB", (24, 24), cor_fundo)
        recorte = sheet_orig.crop(caixa)
        rw, rh = recorte.size
        # Limpa qualquer pixel que seja parecido com o fundo para a cor exata cor_fundo
        rpx = recorte.load()
        for yy in range(rh):
            for xx in range(rw):
                if eh_fundo(rpx[xx, yy]):
                    rpx[xx, yy] = cor_fundo
        pos_x = 0 if alinhar_esquerda else max(0, (24 - rw) // 2)
        pos_y = max(0, 24 - rh) # Encosta os pés na base do quadro de 24px
        bloco.paste(recorte, (pos_x, pos_y))
        return bloco

    # Monta os 5 quadros limpos: [Parado, Andando1, Andando2, Pulando, Socando]
    q_parado   = centralizar_em_24x24(fileira1[0]) if len(fileira1) > 0 else Image.new("RGB", (24, 24), cor_fundo)
    q_andando1 = centralizar_em_24x24(fileira1[1]) if len(fileira1) > 1 else q_parado
    q_andando2 = centralizar_em_24x24(fileira1[2]) if len(fileira1) > 2 else q_parado
    q_socando  = centralizar_em_24x24(fileira2[1], alinhar_esquerda=True) if len(fileira2) > 1 else q_parado
    q_pulando  = centralizar_em_24x24(fileira2[2]) if len(fileira2) > 2 else q_parado

    tira_rgb = Image.new("RGB", (120, 24), cor_fundo)
    for i, q in enumerate([q_parado, q_andando1, q_andando2, q_pulando, q_socando]):
        tira_rgb.paste(q, (i * 24, 0))

    tira_quant = tira_rgb.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    idx_fundo = tira_quant.getpixel((0, 0))
    if idx_fundo != 0:
        pal = tira_quant.getpalette()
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
    print(f"Sprites limpos gerados! F1={len(fileira1)}, F2={len(fileira2)}")
