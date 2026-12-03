import os
import struct
from PIL import Image

os.makedirs("res", exist_ok=True)

# Paleta oficial de 16 cores da Tela de Título do Alex Kidd (SMS RGB)
PALETA_TITULO_SMS = [
    (0, 85, 255),     # 0: Azul céu
    (0, 0, 0),        # 1: Preto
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

def aplicar_paleta(img):
    pal = [c for cor in PALETA_TITULO_SMS for c in cor] + [0] * (768 - len(PALETA_TITULO_SMS) * 3)
    img.putpalette(pal)

def descomprimir_ps_rle(dados, offset=0):
    """Descomprime tiles no formato Phantasy Star / Alex Kidd RLE (4 bitplanes)."""
    pos = offset
    planos = [[], [], [], []]
    for p in range(4):
        while pos < len(dados):
            ctrl = dados[pos]
            pos += 1
            if ctrl == 0:
                break
            qtd = ctrl & 0x7F
            if ctrl & 0x80:
                val = dados[pos]
                pos += 1
                planos[p].extend([val] * qtd)
            else:
                planos[p].extend(dados[pos : pos + qtd])
                pos += qtd

    qtd_tiles = len(planos[0]) // 8
    saida = bytearray(qtd_tiles * 32)
    for t in range(qtd_tiles):
        for y in range(8):
            idx_p = t * 8 + y
            idx_s = t * 32 + y * 4
            if idx_p < len(planos[0]): saida[idx_s + 0] = planos[0][idx_p]
            if idx_p < len(planos[1]): saida[idx_s + 1] = planos[1][idx_p]
            if idx_p < len(planos[2]): saida[idx_s + 2] = planos[2][idx_p]
            if idx_p < len(planos[3]): saida[idx_s + 3] = planos[3][idx_p]
    return saida, pos

def decodificar_tile(tiles_bytes, tile_idx):
    matriz = [[0]*8 for _ in range(8)]
    base = tile_idx * 32
    if base + 32 > len(tiles_bytes):
        return matriz
    for y in range(8):
        b0, b1, b2, b3 = tiles_bytes[base + y*4 : base + y*4 + 4]
        for x in range(8):
            bit = 7 - x
            matriz[y][x] = (
                ((b0 >> bit) & 1) |
                (((b1 >> bit) & 1) << 1) |
                (((b2 >> bit) & 1) << 2) |
                (((b3 >> bit) & 1) << 3)
            )
    return matriz

# 1. Reconstrói a Tela de Título original a partir de akmw_ref/src/data/titleScreen.bin
caminho_titulo = "akmw_ref/src/data/titleScreen.bin"
if os.path.exists(caminho_titulo):
    with open(caminho_titulo, "rb") as f:
        dados_titulo = f.read()

    # Os últimos 1536 bytes (32x24x2) são o tilemap da tela; o início são os tiles comprimidos
    tamanho_mapa = 32 * 24 * 2
    if len(dados_titulo) > tamanho_mapa:
        tiles_vram, _ = descomprimir_ps_rle(dados_titulo, 0)
        offset_mapa = len(dados_titulo) - tamanho_mapa
    else:
        # Caso titleScreen.bin contenha apenas o tilemap, usa mainTileset.bin
        with open("akmw_ref/src/graphics/mainTileset.bin", "rb") as ft:
            tiles_vram = ft.read()
        offset_mapa = 0

    img = Image.new("P", (320, 224), 0)
    aplicar_paleta(img)
    pixels = img.load()

    margem_x = (320 - 256) // 2
    margem_y = (224 - 192) // 2

    for linha in range(24):
        for col in range(32):
            pos_m = offset_mapa + (linha * 32 + col) * 2
            entrada = struct.unpack("<H", dados_titulo[pos_m : pos_m + 2])[0]
            tile_id = entrada & 0x01FF
            flip_h = bool(entrada & 0x0200)
            flip_v = bool(entrada & 0x0400)

            tile = decodificar_tile(tiles_vram, tile_id)
            for y in range(8):
                py = 7 - y if flip_v else y
                for x in range(8):
                    px = 7 - x if flip_h else x
                    pixels[margem_x + col*8 + x, margem_y + linha*8 + y] = tile[py][px]

    img.save("res/title_screen.png")
    print("Tela de titulo original gerada em res/title_screen.png!")

# 2. Já extrai o mainTileset.bin (tiles principais do jogo) para visualização
caminho_main_tiles = "akmw_ref/src/graphics/mainTileset.bin"
if os.path.exists(caminho_main_tiles):
    with open(caminho_main_tiles, "rb") as f:
        t_bytes = f.read()
    qtd = len(t_bytes) // 32
    cols = 16
    lins = (qtd + cols - 1) // cols
    img_t = Image.new("P", (cols * 8, lins * 8), 0)
    aplicar_paleta(img_t)
    px_t = img_t.load()
    for t in range(qtd):
        mat = decodificar_tile(t_bytes, t)
        tx, ty = (t % cols) * 8, (t // cols) * 8
        for y in range(8):
            for x in range(8):
                px_t[tx + x, ty + y] = mat[y][x]
    img_t.save("res/tiles_principais.png")
