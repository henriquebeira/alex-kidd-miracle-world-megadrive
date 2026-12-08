import os
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS, mapear_para_paleta

CORES_INI = {
    '.': 0, 'K': 1, 'G': 2, 'Y': 3, 'R': 4,
    'W': 5, 'E': 6, 'O': 7, 'P': 8
}

SPR_PASSARO_1 = [
    "..........KK............",
    ".........KYYK...........",
    "........KYYYYK..........",
    ".......KYYYYYYK.........",
    "....KKKKYYYYYYK.........",
    "..KKGGGGKKYYYYK.........",
    ".KGWWGGGGGGKKYK.........",
    "KGGWRGGGGGGGGGGKK.......",
    "YYYYGGGGGGGGGGGGGKK.....",
    ".YYYGGGGGGGGGGGGGGGKK...",
    "..KKGGGGGGGGGGGGGGKK....",
    "....KKKKGGGGGGGGKK......",
    "........KKKKKKKK........",
]

SPR_PASSARO_2 = [
    "....KKKK................",
    "..KKGGGGKK..............",
    ".KGWWGGGGGGKK...........",
    "KGGWRGGGGGGGGGGKK.......",
    "YYYYGGGGGGGGGGGGGKK.....",
    ".YYYGGGGGGGGGGGGGGGKK...",
    "..KKGGGGGGGGGGGGGGKK....",
    "....KKKKYYYYYYKKKK......",
    ".......KYYYYYYK.........",
    "........KYYYYK..........",
    ".........KYYK...........",
    "..........KK............",
    "........................",
]

SPR_ONIGIRI = [
    ".........KKKK...........",
    "........KWWWWK..........",
    ".......KWWWWWWK.........",
    "......KWWWWWWWWK........",
    ".....KWWWWWWWWWWK.......",
    "....KWWWWWWWWWWWWK......",
    "...KWWKKWWWWWWKKWWK.....",
    "..KWWWKKWWWWWWKKWWWK....",
    ".KWWWWWWWWKKWWWWWWWWK...",
    ".KWWWWWWEEEEEEWWWWWWK...",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    "KWWWWWWWEEEEEEWWWWWWWK..",
    ".KKKKKKKKKKKKKKKKKKKK...",
]

# Killer Fish fiel ao Master System (verde com barriga amarela e cauda articulada)
SPR_PEIXE_1 = [
    ".........KKKK...........",
    ".......KKGGGGKK.........",
    ".....KKGGGGGGGGGK...KK..",
    "...KKGGGGGGGGGGGOK.KGGK.",
    "..KGGGWWGGGGGGGGGGKGGGK.",
    ".KGGGWKKGGGGGGGGGGKGGGK.",
    "KGGGGGWWGGGGGGGGGGKGGGK.",
    "KGGGGGGGGGGGGGGGGGKGGGK.",
    ".KKKYYYYYYYYYYYYYYKGGGK.",
    "...KKKYYYYYYYYYYYYKGGGK.",
    "..KWWWYYYYYYYYYYYYK.KGGK",
    "...KKKKKKKKKKKKKKK...KK.",
    ".......KKYYYYKK.........",
]

SPR_PEIXE_2 = [
    ".........KKKK...........",
    ".......KKGGGGKK.........",
    ".....KKGGGGGGGGGK.......",
    "...KKGGGGGGGGGGGOK..KK..",
    "..KGGGWWGGGGGGGGGGKKGGK.",
    ".KGGGWKKGGGGGGGGGGKGGGK.",
    "KGGGGGWWGGGGGGGGGGKGGGK.",
    "KGGGGGGGGGGGGGGGGGKGGGK.",
    ".KKKYYYYYYYYYYYYYYKGGGK.",
    "...KKKYYYYYYYYYYYYKKGGK.",
    "..KWWWYYYYYYYYYYYYK.KK..",
    "...KKKKKKKKKKKKKKK......",
    ".......KKYYYYKK.........",
]

# Octopus fiel ao Master System (polvo vermelho com olhos brancos e tentaculos animados)
SPR_POLVO_1 = [
    ".......KKKKKKKK.........",
    ".....KKRRRRRRRRKK.......",
    "....KRRPPRRRRRRRRK......",
    "...KRRPPRRRRRRRRRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "....KRRRRRRRRRRRRK......",
    ".....KKKKKKKKKKKK.......",
    "....KRRK.KRRK.KRRK......",
    "...KRRK..KRRK..KRRK.....",
    "..KRRK...KRRK...KRRK....",
    "..KKK....KKK....KKK.....",
]

SPR_POLVO_2 = [
    ".......KKKKKKKK.........",
    ".....KKRRRRRRRRKK.......",
    "....KRRPPRRRRRRRRK......",
    "...KRRPPRRRRRRRRRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRWWKRRRRWWKRRK.....",
    "...KRRRRRRRRRRRRRRK.....",
    "....KRRRRRRRRRRRRK......",
    ".....KKKKKKKKKKKK.......",
    ".....KRRK.KRRK.KRRK.....",
    ".....KRRK.KRRK.KRRK.....",
    "......KRRKKRRKKRRK......",
    ".......KKKKKKKKKK.......",
]


def _colar_sprite_24x24(img_p, slot_x, slot_y, linhas):
    px = img_p.load()
    off_y = max(0, (24 - len(linhas)) // 2)
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            val = CORES_INI.get(ch, 0)
            if val != 0:
                px[slot_x + x, slot_y + off_y + y] = val


def preparar_sprites_inimigos():
    pal_flat = [c for cor in PALETA_INIMIGOS for c in cor] + [0] * (768 - len(PALETA_INIMIGOS) * 3)
    spr_base = Image.new("P", (72, 72), 0)
    spr_base.putpalette(pal_flat)

    # Linha 0: Passaro + Onigiri
    _colar_sprite_24x24(spr_base, 0, 0, SPR_PASSARO_1)
    _colar_sprite_24x24(spr_base, 24, 0, SPR_PASSARO_2)
    _colar_sprite_24x24(spr_base, 48, 0, SPR_ONIGIRI)

    # Linha 1: Peixe-Assassino (Killer Fish)
    _colar_sprite_24x24(spr_base, 0, 24, SPR_PEIXE_1)
    _colar_sprite_24x24(spr_base, 24, 24, SPR_PEIXE_2)
    _colar_sprite_24x24(spr_base, 48, 24, SPR_PEIXE_1)

    # Linha 2: Polvo (Octopus)
    _colar_sprite_24x24(spr_base, 0, 48, SPR_POLVO_1)
    _colar_sprite_24x24(spr_base, 24, 48, SPR_POLVO_2)
    _colar_sprite_24x24(spr_base, 48, 48, SPR_POLVO_1)

    # Extrai apenas o Onigiri original de items_orig.png (que ja funcionou perfeitamente)
    if os.path.exists("res/items_orig.png"):
        spr_rgb = spr_base.convert("RGB")
        itens = Image.open("res/items_orig.png").convert("RGB")
        iw, ih = itens.size
        bg_it = itens.getpixel((0, 0))
        achou_onigiri = False
        for y in range(int(ih * 0.72), int(ih * 0.86)):
            if achou_onigiri:
                break
            for x in range(int(iw * 0.25), int(iw * 0.55)):
                bloco = itens.crop((x, y, x + 16, y + 16))
                pxs = list(bloco.getdata())
                brancos = sum(1 for r, g, b in pxs if r > 230 and g > 230 and b > 230)
                pretos = sum(1 for r, g, b in pxs if r < 30 and g < 30 and b < 30)
                if 70 <= brancos <= 125 and 35 <= pretos <= 80:
                    bpx = bloco.load()
                    dpx = spr_rgb.load()
                    for by in range(16):
                        for bx in range(16):
                            r, g, b = bpx[bx, by]
                            if abs(r - bg_it[0]) < 15 and abs(g - bg_it[1]) < 15 and abs(b - bg_it[2]) < 15:
                                continue
                            dpx[48 + 4 + bx, 4 + by] = (r, g, b)
                    achou_onigiri = True
                    break
        spr_p = mapear_para_paleta(spr_rgb, PALETA_INIMIGOS, indice_transparente=0)
        spr_p.save("res/inimigos_sprite.png")
    else:
        spr_base.save("res/inimigos_sprite.png")
