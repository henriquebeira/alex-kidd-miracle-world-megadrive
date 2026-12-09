from PIL import Image, ImageDraw

# Id 15: Chao de pedrinhas cinzas arredondadas (identico a image_j008Ix / image_jXpe8C)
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

# Id 16: Areia Movedica (QUICKSAND - identica ao recorte image_OPkNg_)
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

# Placa SHOP pixel-art (24x10 px) identica a image_ZPFDcf
PLACA_SHOP_ASCII = [
    "KKKKKKKKKKKKKKKKKKKKKKKK",
    "KYYYYYYYYYYYYYYYYYYYYYYK",
    "KYKKKKKKKKKKKKKKKKKKKKYK",
    "KYKRRRKRRRKKRRRKRRRRKKYK",
    "KYKRKKKRLRKRLLLRRLLRKKYK",
    "KYKRRRKRRRKRKLRKRRRRKKYK",
    "KYKKKRKRKLRRLLLRRKKKKKYK",
    "KYKRRRKRKLRKRRRKRRRRKKYK",
    "KYKKKKKKKKKKKKKKKKKKKKYK",
    "KKKKKKKKKKKKKKKKKKKKKKKK",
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

    # Ids 21..29: Loja SHOP amarela (3x3 blocos = 48x48 px)
    shop = Image.new("P", (48, 48), 0)
    shop.putpalette(tiles_base.getpalette())
    ds = ImageDraw.Draw(shop)
    ds.pieslice([2, 4, 45, 36], 180, 360, fill=9, outline=1)
    ds.arc([4, 6, 43, 34], 180, 360, fill=7)
    ds.line([23, 5, 23, 20], fill=8)
    ds.line([14, 7, 11, 20], fill=8)
    ds.line([33, 7, 36, 20], fill=8)
    ds.rectangle([5, 20, 42, 47], fill=9, outline=1)
    ds.rectangle([5, 32, 42, 47], fill=7, outline=1)
    ds.line([11, 20, 11, 47], fill=8)
    ds.line([36, 20, 36, 47], fill=8)
    ds.rectangle([16, 22, 31, 47], fill=9, outline=1)
    ds.rectangle([18, 24, 29, 47], fill=11, outline=1)
    ds.polygon([(18, 47), (24, 34), (29, 39), (29, 47)], fill=1)

    # Cola a placa "SHOP" legivel (vermelho/laranja indice 8 + brilho branco 9 + borda amarela 7)
    spx = shop.load()
    mapa_shop = {'K': 1, 'Y': 7, 'R': 8, 'L': 9}
    ox_placa = 12
    oy_placa = 10
    for py, linha in enumerate(PLACA_SHOP_ASCII):
        for px_i, ch in enumerate(linha):
            spx[ox_placa + px_i, oy_placa + py] = mapa_shop[ch]

    idx_shop = 21
    for by in range(3):
        for bx in range(3):
            rec = shop.crop((bx * 16, by * 16, (bx + 1) * 16, (by + 1) * 16))
            tiles_base.paste(rec, (0, idx_shop * 16))
            idx_shop += 1
