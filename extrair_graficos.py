import struct
from PIL import Image

# Paleta aproximada do Alex Kidd (16 cores RGB) para visualização e rescomp do SGDK
PALETA_SMS = [
    (0, 85, 255),     # 0: Fundo / Transparente (Azul céu)
    (0, 0, 0),        # 1: Preto (contornos)
    (255, 255, 255),  # 2: Branco (olhos / brilho)
    (255, 170, 85),   # 3: Pele
    (255, 0, 0),      # 4: Vermelho (macacão)
    (255, 255, 0),    # 5: Amarelo (detalhes / ouro)
    (0, 170, 0),      # 6: Verde escuro
    (85, 255, 85),    # 7: Verde claro
    (170, 85, 0),     # 8: Marrom
    (255, 170, 0),    # 9: Laranja
    (85, 85, 255),    # 10: Azul médio
    (0, 0, 170),      # 11: Azul escuro
    (170, 170, 170),  # 12: Cinza claro
    (85, 85, 85),     # 13: Cinza escuro
    (255, 85, 255),   # 14: Rosa / Magenta
    (85, 255, 255),   # 15: Ciano
]

def decodificar_tiles_4bpp(dados, offset_inicio, qtd_tiles, colunas=16):
    linhas_tiles = (qtd_tiles + colunas - 1) // colunas
    img = Image.new("P", (colunas * 8, linhas_tiles * 8))
    
    # Aplica a paleta indexada (exigida pelo rescomp do SGDK)
    paleta_plana = [c for cor in PALETA_SMS for c in cor] + [0] * (768 - len(PALETA_SMS) * 3)
    img.putpalette(paleta_plana)
    pixels = img.load()

    for t in range(qtd_tiles):
        base = offset_inicio + (t * 32)
        if base + 32 > len(dados):
            break
        tile_x = (t % colunas) * 8
        tile_y = (t // colunas) * 8

        for y in range(8):
            b0 = dados[base + y * 4 + 0]
            b1 = dados[base + y * 4 + 1]
            b2 = dados[base + y * 4 + 2]
            b3 = dados[base + y * 4 + 3]

            for x in range(8):
                bit = 7 - x
                cor = (
                    ((b0 >> bit) & 1) |
                    (((b1 >> bit) & 1) << 1) |
                    (((b2 >> bit) & 1) << 2) |
                    (((b3 >> bit) & 1) << 3)
                )
                pixels[tile_x + x, tile_y + y] = cor

    return img

with open("alexkidd.sms", "rb") as f:
    rom = f.read()

# Extrai os 388 tiles principais (Alex Kidd, inimigos e itens) a partir de 0x1C069
sheet_sprites = decodificar_tiles_4bpp(rom, 0x1C069, 388, colunas=16)
sheet_sprites.save("res/sprites_brutos.png")
print("Sprites extraidos com sucesso em res/sprites_brutos.png!")
