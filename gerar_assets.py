import os
import struct
from PIL import Image

os.makedirs("res", exist_ok=True)

# Paleta oficial de 16 cores da Tela de Título do Alex Kidd (formato RGB do Master System)
PALETA_TITULO_SMS = [
    (0, 85, 255),     # 0: Azul céu de fundo
    (0, 0, 0),        # 1: Preto (contorno)
    (255, 255, 255),  # 2: Branco
    (255, 170, 85),   # 3: Pele / Bege claro
    (255, 0, 0),      # 4: Vermelho (letras ALEX KIDD)
    (255, 255, 0),    # 5: Amarelo (letras MIRACLE WORLD / brilho)
    (0, 170, 0),      # 6: Verde escuro (grama/árvores)
    (85, 255, 85),    # 7: Verde claro
    (170, 85, 0),     # 8: Marrom (terra/tronco)
    (255, 170, 0),    # 9: Laranja (sombra das letras)
    (85, 170, 255),   # 10: Azul claro (nuvens/detalhes)
    (0, 0, 170),      # 11: Azul escuro
    (170, 170, 170),  # 12: Cinza claro
    (85, 85, 85),     # 13: Cinza escuro
    (255, 85, 170),   # 14: Rosa
    (85, 255, 255),   # 15: Ciano
]

def descomprimir_ps_rle(dados, offset):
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
                # Repete o mesmo byte 'qtd' vezes
                val = dados[pos]
                pos += 1
                planos[p].extend([val] * qtd)
            else:
                # Copia 'qtd' bytes literais
                planos[p].extend(dados[pos : pos + qtd])
                pos += qtd

    # Reorganiza os 4 planos separados no formato intercalado de 32 bytes por tile
    qtd_tiles = len(planos[0]) // 8
    saida = bytearray(qtd_tiles * 32)
    for t in range(qtd_tiles):
        for y in range(8):
            idx_plano = t * 8 + y
            idx_saida = t * 32 + y * 4
            saida[idx_saida + 0] = planos[0][idx_plano]
            saida[idx_saida + 1] = planos[1][idx_plano]
            saida[idx_saida + 2] = planos[2][idx_plano]
            saida[idx_saida + 3] = planos[3][idx_plano]
    return saida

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

def montar_tela_titulo(rom_bytes, offset_tiles, offset_mapa):
    tiles_vram = descomprimir_ps_rle(rom_bytes, offset_tiles)
    
    # Cria imagem 320x224 (resolução do Mega Drive) com fundo azul (índice 0)
    img = Image.new("P", (320, 224), 0)
    pal = [c for cor in PALETA_TITULO_SMS for c in cor] + [0] * (768 - len(PALETA_TITULO_SMS) * 3)
    img.putpalette(pal)
    pixels = img.load()

    # Centraliza a tela de 256x192 do Master System dentro do 320x224 do Mega Drive
    margem_x = (320 - 256) // 2  # 32 pixels
    margem_y = (224 - 192) // 2  # 16 pixels

    for linha in range(24):
        for col in range(32):
            pos_mapa = offset_mapa + (linha * 32 + col) * 2
            entrada = struct.unpack("<H", rom_bytes[pos_mapa : pos_mapa + 2])[0]
            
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
    print("Tela de titulo original reconstruida em res/title_screen.png!")

# Procura a ROM ou binário montado caso exista, ou gera a partir dos dados do disassembly
caminho_rom = "alexkidd.sms"
if os.path.exists(caminho_rom):
    with open(caminho_rom, "rb") as f:
        dados_rom = f.read()
    # Offsets padrão da ROM Rev 1 (Tiles da Title Screen: 0x13332 | Tilemap: 0x13A32)
    montar_tela_titulo(dados_rom, 0x13332, 0x13A32)
else:
    print("Aviso: Coloque o arquivo alexkidd.sms na raiz ou compile o disassembly no Actions.")
