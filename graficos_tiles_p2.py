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

# Placa SHOP pixel-art (28x13 px) fiel ao recorte image_cBGTL2.png
# K=preto(1), Y=amarelo(7), R=vermelho(8), W=branco(9), C=azul-claro(10)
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

    # Ids 21..29: Loja SHOP amarela (3x3 blocos = 48x48 px, 3 blocos de altura como image_x9m7Oi)
    shop = Image.new("P", (48, 48), 0)
    shop.putpalette(tiles_base.getpalette())
    ds = ImageDraw.Draw(shop)

    # Cupula arredondada ocupando o terco superior (y = 1..18)
    ds.pieslice([2, 1, 45, 34], 180, 360, fill=9, outline=1)
    ds.arc([3, 2, 44, 32], 180, 360, fill=7)
    ds.line([23, 2, 23, 18], fill=8)
    ds.line([13, 4, 10, 18], fill=8)
    ds.line([34, 4, 37, 18], fill=8)

    # Corpo inferior com 2 andares de paineis amarelos (y = 18..47)
    ds.rectangle([4, 18, 43, 47], fill=9, outline=1)
    ds.rectangle([4, 33, 43, 47], fill=7, outline=1)
    ds.line([4, 18, 43, 18], fill=1)
    ds.line([4, 33, 43, 33], fill=8)
    ds.line([10, 18, 10, 47], fill=8)
    ds.line([37, 18, 37, 47], fill=8)

    # Porta central azul/preta com moldura branca (y = 22..47)
    ds.rectangle([16, 22, 31, 47], fill=9, outline=1)
    ds.rectangle([18, 24, 29, 47], fill=11, outline=1)
    ds.polygon([(18, 47), (24, 34), (29, 39), (29, 47)], fill=1)

    # Placa "SHOP" nitida centralizada no topo da tenda (x = 10..37, y = 8..20)
    spx = shop.load()
    mapa_shop = {'K': 1, 'Y': 7, 'R': 8, 'W': 9, 'C': 10}
    ox_placa = 10
    oy_placa = 8
    for py, linha in enumerate(PLACA_SHOP_ASCII):
        for px_i, ch in enumerate(linha):
            spx[ox_placa + px_i, oy_placa + py] = mapa_shop[ch]

    idx_shop = 21
    for by in range(3):
        for bx in range(3):
            rec = shop.crop((bx * 16, by * 16, (bx + 1) * 16, (by + 1) * 16))
            tiles_base.paste(rec, (0, idx_shop * 16))
            idx_shop += 1
