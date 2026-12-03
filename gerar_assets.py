import os
import glob
from PIL import Image

os.makedirs("res", exist_ok=True)

# Paleta padrão do Alex Kidd (16 cores RGB indexadas)
PALETA_AK = [
    (0, 85, 255),     # 0: Azul céu (fundo)
    (0, 0, 0),        # 1: Preto
    (255, 255, 255),  # 2: Branco
    (255, 170, 85),   # 3: Pele
    (255, 0, 0),      # 4: Vermelho
    (255, 255, 0),    # 5: Amarelo
    (0, 170, 0),      # 6: Verde escuro
    (85, 255, 85),    # 7: Verde claro
    (170, 85, 0),     # 8: Marrom
    (255, 170, 0),    # 9: Laranja
    (85, 85, 255),    # 10: Azul médio
    (0, 0, 170),      # 11: Azul escuro
    (170, 170, 170),  # 12: Cinza claro
    (85, 85, 85),     # 13: Cinza escuro
    (255, 85, 255),   # 14: Rosa
    (85, 255, 255),   # 15: Ciano
]

def aplicar_paleta(img):
    pal = [c for cor in PALETA_AK for c in cor] + [0] * (768 - len(PALETA_AK) * 3)
    img.putpalette(pal)

def converter_bin_4bpp_para_png(dados, caminho_saida, colunas=16):
    qtd_tiles = len(dados) // 32
    if qtd_tiles == 0:
        return
    linhas = (qtd_tiles + colunas - 1) // colunas
    img = Image.new("P", (colunas * 8, linhas * 8), 0)
    aplicar_paleta(img)
    pixels = img.load()

    for t in range(qtd_tiles):
        base = t * 32
        tx = (t % colunas) * 8
        ty = (t // colunas) * 8
        for y in range(8):
            b0, b1, b2, b3 = dados[base + y*4 : base + y*4 + 4]
            for x in range(8):
                bit = 7 - x
                cor = (
                    ((b0 >> bit) & 1) |
                    (((b1 >> bit) & 1) << 1) |
                    (((b2 >> bit) & 1) << 2) |
                    (((b3 >> bit) & 1) << 3)
                )
                pixels[tx + x, ty + y] = cor
    img.save(caminho_saida)

# Procura arquivos binários de tiles dentro do repositório clonado
arquivos_bin = glob.glob("akmw_ref/**/*.bin", recursive=True)
print(f"Arquivos binarios encontrados no disassembly: {len(arquivos_bin)}")

for idx, arq in enumerate(arquivos_bin):
    with open(arq, "rb") as f:
        conteudo = f.read()
    nome_limpo = os.path.splitext(os.path.basename(arq))[0]
    converter_bin_4bpp_para_png(conteudo, f"res/sheet_{nome_limpo}.png")

# Gera uma imagem base 320x224 indexada para a Tela de Título caso ainda não exista
if not os.path.exists("res/title_screen.png"):
    titulo = Image.new("P", (320, 224), 0)
    aplicar_paleta(titulo)
    titulo.save("res/title_screen.png")
