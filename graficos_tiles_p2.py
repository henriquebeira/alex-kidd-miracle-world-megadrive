from PIL import Image, ImageDraw

# Id 15: Chao de pedrinhas cinzas arredondadas
TILE_CHAO_CINZA = [
    "KKKKKKKKKKKKKKKK",
    "KWWWWKKKKWWWWKKK",
    "WWCCWWKKWWCCWWKK",
    "WCCCCWKKWCCCCWKK",
    "KWWWWKKKKWWWWKKK",
    "KKKKKKKKKKKKKKKK",
    "KKKWWWWKKKKWWWWK",
    "KKWWCCWWKKWWCCWW",
    "KKWCCCCWKKWCCCCW",
    "KKKWWWWKKKKWWWWK",
    "KKKKKKKKKKKKKKKK",
    "KWWWWKKKKWWWWKKK",
    "WWCCWWKKWWCCWWKK",
    "WCCCCWKKWCCCCWKK",
    "KWWWWKKKKWWWWKKK",
    "KKKKKKKKKKKKKKKK",
]

# Id 16: Areia Movedica (QUICKSAND)
TILE_QUICKSAND = [
    "AAKAAAAAKAAAAKAA",
    "AKGKAAAKGKAAKGKA",
    "KGLGKAKGLGKAKGLG",
    "GLMLGKGOMOGKGLML",
    "MOKOMGMKMKMGMOKO",
    "KGLGKGOMOGKGLGKG",
    "GLMLGMKMKMGMOMOG",
    "MOKOMGLGLGMOKOMO",
    "KGLGKGOMOGKGLGKG",
    "GLMLGMKMKMGMOMOG",
    "MOKOMGLGLGMOKOMO",
    "KGLGKGOMOGKGLGKG",
    "GLMLGMKMKMGMOMOG",
    "MOKOMGLGLGMOKOMO",
    "KGLGKGOMOGKGLGKG",
    "GLMLGMKMKMGMOMOG",
]

# Id 37: Bola Vermelha brilhante (identica a image_5b4aGa.png / image_7Fbs8J.png)
TILE_BOLA_VERMELHA = [
    "....KKKKKKKK....",
    "..KKRRRRRRRRKK..",
    ".KRRWWWWWRRRRRK.",
    ".KRWWWRRRRRRRRK.",
    "KRRWRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    "KRRWRRRRRRRRRRRK",
    "KRRRRRRRRRRRRRRK",
    ".KRRRRRRRRRRRRK.",
    ".KRRRRRRRRRRRRK.",
    "..KKRRRRRRRRKK..",
    "....KKKKKKKK....",
]

# Placa SHOP pixel-art (28x13 px) com vermelho vivo (R=12) e brilho branco (W=9)
PLACA_SHOP_ASCII = [
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KYYYYYYYYYYYYYYYYYYYYYYYYYYK",
    "KYKKKKKKKKKKKKKKKKKKKKKKKKYK",
    "KYKKKRRRRKKRKKRKRRRRKRRRRKYK",
    "KYKKRWKKKKKRKKRKRKKRKRKKRKYK",
    "KYKKRWKKKKKRKKRKRKKRKRKKRKYK",
    "KYKKKRRRRKKRRRRKRKKRKRWWRKYK",
    "KYKKKKKKWRKRKKRKRKKRKRKKKKYK",
    "KYKKKKKKWRKRKKRKRKKRKRKKKKYK",
    "KYKKKRRRRKKRKKRKRRRRKRKKKKYK",
    "KYKKKKKKKKKKKKKKKKKKKKKKKKYK",
    "KYYYYYYYYYYYYYYYYYYYYYYYYYYK",
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKK",
]


def _desenhar_ascii_bloco(tiles_base, bloco_id, linhas):
    mapa = {
        '.': 0, 'K': 1, 'G': 2, 'L': 3, 'M': 4, 'S': 5, 'B': 6,
        'Y': 7, 'O': 8, 'W': 9, 'C': 10, 'A': 11, 'R': 12, 'E': 13
    }
    px = tiles_base.load()
    y0 = bloco_id * 16
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:16]):
            px[x, y0 + y] = mapa.get(ch, 0)


def adicionar_tiles_parte2(tiles_base):
    _desenhar_ascii_bloco(tiles_base, 15, TILE_CHAO_CINZA)
    _desenhar_ascii_bloco(tiles_base, 16, TILE_QUICKSAND)

    # Ids 17..20: Morrinho verde/marrom LOWLANDS (2x2 blocos)
    morro = Image.new("P", (32, 32), 0)
    morro.putpalette(tiles_base.getpalette())
    dm = ImageDraw.Draw(morro)
    dm.rectangle([4, 17, 27, 31], fill=4, outline=1)
    dm.line([9, 18, 9, 31], fill=5)
    dm.line([15, 18, 15, 31], fill=8)
    dm.line([21, 18, 21, 31], fill=5)
    dm.ellipse([3, 5, 22, 22], fill=2, outline=1)
    dm.ellipse([6, 7, 18, 15], fill=3)
    dm.ellipse([18, 10, 29, 22], fill=2, outline=1)
    dm.ellipse([20, 12, 26, 17], fill=3)

    tiles_base.paste(morro.crop((0, 0, 16, 16)), (0, 17 * 16))
    tiles_base.paste(morro.crop((16, 0, 32, 16)), (0, 18 * 16))
    tiles_base.paste(morro.crop((0, 16, 16, 32)), (0, 19 * 16))
    tiles_base.paste(morro.crop((16, 16, 32, 32)), (0, 20 * 16))

    # Ids 21..36: Loja SHOP amarela grande (4x4 blocos = 64x64 px, identica a image_YTQCe3.png)
    shop = Image.new("P", (64, 64), 0)
    shop.putpalette(tiles_base.getpalette())
    ds = ImageDraw.Draw(shop)

    # Cupula arredondada ocupando o topo (y = 2..24)
    ds.pieslice([2, 2, 61, 44], 180, 360, fill=9, outline=1)
    ds.arc([3, 3, 60, 42], 180, 360, fill=7)
    ds.line([31, 3, 31, 23], fill=8)
    ds.line([18, 5, 13, 23], fill=8)
    ds.line([45, 5, 50, 23], fill=8)

    # Corpo da tenda (y = 23..63) com paineis amarelos e divisoes verticais
    ds.rectangle([4, 23, 59, 63], fill=9, outline=1)
    ds.rectangle([4, 43, 59, 63], fill=7, outline=1)
    ds.line([4, 23, 59, 23], fill=1)
    ds.line([4, 43, 59, 43], fill=8)
    ds.line([13, 23, 13, 63], fill=8)
    ds.line([50, 23, 50, 63], fill=8)

    # Porta central alta azul/preta com moldura branca (x = 22..41, y = 27..63)
    ds.rectangle([22, 27, 41, 63], fill=9, outline=1)
    ds.rectangle([24, 29, 39, 63], fill=11, outline=1)
    ds.polygon([(24, 63), (31, 45), (39, 51), (39, 63)], fill=1)

    # Placa "SHOP" vermelha nitida centralizada no topo da tenda
    spx = shop.load()
    mapa_shop = {'K': 1, 'Y': 7, 'R': 12, 'W': 9}
    ox_placa = 18
    oy_placa = 11
    for py, linha in enumerate(PLACA_SHOP_ASCII):
        for px_i, ch in enumerate(linha):
            spx[ox_placa + px_i, oy_placa + py] = mapa_shop[ch]

    idx_shop = 21
    for by in range(4):
        for bx in range(4):
            rec = shop.crop((bx * 16, by * 16, (bx + 1) * 16, (by + 1) * 16))
            tiles_base.paste(rec, (0, idx_shop * 16))
            idx_shop += 1

    # Id 37: Bola Vermelha brilhante
    _desenhar_ascii_bloco(tiles_base, 37, TILE_BOLA_VERMELHA)
