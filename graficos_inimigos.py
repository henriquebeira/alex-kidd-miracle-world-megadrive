from PIL import Image
from graficos_paletas import PALETA_INIMIGOS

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

SPR_PEIXE_1 = [
    ".........KKKK...........",
    ".......KKYYYYKK.........",
    ".....KKOOOOOOOOOK...KK..",
    "...KKOOOOOOOOOOOOK.KYYK.",
    "..KOOOWWOOOOOOOOOOKYYYK.",
    ".KOOOWKKOOOOOOOOOOKYYYK.",
    "KOOOOOWWOOOOOOOOOOKYYYK.",
    "KOOOOOOOOOOOOOOOOOKYYYK.",
    ".KKKOOOOOOOOOOOOOOKYYYK.",
    "...KKKOOOOOOOOOOOOKYYYK.",
    "..KWWWOOOOOOOOOOOOK.KYYK",
    "...KKKKKKKKKKKKKKK...KK.",
    ".......KKYYYYKK.........",
]

SPR_PEIXE_2 = [
    ".........KKKK...........",
    ".......KKYYYYKK.........",
    ".....KKOOOOOOOOOK.......",
    "...KKOOOOOOOOOOOOK..KK..",
    "..KOOOWWOOOOOOOOOOKKYYK.",
    ".KOOOWKKOOOOOOOOOOKYYYK.",
    "KOOOOOWWOOOOOOOOOOKYYYK.",
    "KOOOOOOOOOOOOOOOOOKYYYK.",
    ".KKKOOOOOOOOOOOOOOKYYYK.",
    "...KKKOOOOOOOOOOOOKKYYK.",
    "..KWWWOOOOOOOOOOOOK.KK..",
    "...KKKKKKKKKKKKKKK......",
    ".......KKYYYYKK.........",
]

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
    spr_p = Image.new("P", (72, 72), 0)
    spr_p.putpalette(pal_flat)

    # Linha 0: Passaro + Onigiri
    _colar_sprite_24x24(spr_p, 0, 0, SPR_PASSARO_1)
    _colar_sprite_24x24(spr_p, 24, 0, SPR_PASSARO_2)
    _colar_sprite_24x24(spr_p, 48, 0, SPR_ONIGIRI)

    # Linha 1: Peixe-Assassino
    _colar_sprite_24x24(spr_p, 0, 24, SPR_PEIXE_1)
    _colar_sprite_24x24(spr_p, 24, 24, SPR_PEIXE_2)
    _colar_sprite_24x24(spr_p, 48, 24, SPR_PEIXE_1)

    # Linha 2: Polvo
    _colar_sprite_24x24(spr_p, 0, 48, SPR_POLVO_1)
    _colar_sprite_24x24(spr_p, 24, 48, SPR_POLVO_2)
    _colar_sprite_24x24(spr_p, 48, 48, SPR_POLVO_1)

    spr_p.save("res/inimigos_sprite.png")

