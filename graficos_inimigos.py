import os
from PIL import Image
from graficos_paletas import PALETA_INIMIGOS

CORES_INI = {
    '.': 0, 'K': 1, 'G': 2, 'Y': 3, 'R': 4,
    'W': 5, 'E': 6, 'O': 7, 'P': 8
}

# 1. MONSTER BIRD (frame 1 - asa esticada para tras, fiel a imagem original)
SPR_PASSARO_1 = [
    "........................",
    "........................",
    ".KKKKK.........KKKKK....",
    "KGGGGKKKK....KKGGGGYKK..",
    ".KKGGGGGGKKKKGGGGGRRYK..",
    "...KKGGGGGGGGGGGGGRRYWK.",
    "....KGGGGGGGGGGGGGGKKWWK",
    "....KGGWWGGGGGGGGGRRRKK.",
    ".....KKWWGGGGGGGGRRRK...",
    ".....KGGGGGGGGGGGRKK....",
    "....KGGGGGGGGGGGKK......",
    "...KGGKKGGGGGGKK........",
    "....KK..KKYYKK..........",
    ".........KYYKK..........",
    "........KYYYYYK.........",
    "........KKKKKKK.........",
]

# 1b. MONSTER BIRD (frame 2 - asa levantada para cima, fiel a imagem original)
SPR_PASSARO_2 = [
    "........................",
    "....KKKKKK..............",
    "..KKGGGGGGKK...KKKKK....",
    ".KGGGGGGGGGGKKKGGGGYKK..",
    "KGGGGKKKKGGGGGGGGGRRYK..",
    "KGGGKKKKKGGGGGGGGGRRYWK.",
    ".KKK.....KGGGGGGGGGKKWWK",
    ".........KGGGGGGGGRRRKK.",
    "........KGGGGGGGGRRRK...",
    ".......KGGGGGGGGGRKK....",
    "......KGGGGGGGGGKK......",
    ".....KGGKKGGGGKK........",
    "......KK..KKYYKK........",
    "...........KYYKK........",
    "..........KYYYYYK.......",
    "..........KKKKKKK.......",
]

# 2. SMALL FISH (peixinho verde redondo da Fase 1 - olha para a esquerda)
SPR_SMALL_FISH_1 = [
    "........KKKKKK..........",
    "......KKGGGGGGKK........",
    ".....KGGGGGGGGGGK...KK..",
    "....KGGGWWGGGGGGGK.KGGK.",
    "...KGGGGWWGGGGGGGGKGGGK.",
    "..KGGGGGGGGGGGGGGGKGGGK.",
    ".KGGGGGGGGGGGGGGGGKGGGK.",
    "KRRGGGGGGGGGGGGGGGKGGGK.",
    "KRRGGGGGGGGGGGGGGGKGGGK.",
    ".KKGGGGGGGGGGGGGGGKGGGK.",
    "...KGGGGGGGGGGGGGGK.KGGK",
    "....KKGGGGGGGGGGKK...KK.",
    "......KKKKKKKKKK........",
]

SPR_SMALL_FISH_2 = [
    "........KKKKKK..........",
    "......KKGGGGGGKK........",
    ".....KGGGGGGGGGGK.......",
    "....KGGGWWGGGGGGGK..KK..",
    "...KGGGGWWGGGGGGGGKKGGK.",
    "..KGGGGGGGGGGGGGGGKGGGK.",
    ".KGGGGGGGGGGGGGGGGKGGGK.",
    "KRRGGGGGGGGGGGGGGGKGGGK.",
    "KRRGGGGGGGGGGGGGGGKGGGK.",
    ".KKGGGGGGGGGGGGGGGKGGGK.",
    "...KGGGGGGGGGGGGGGKKGGK.",
    "....KKGGGGGGGGGGKK..KK..",
    "......KKKKKKKKKK........",
]

# 3. MERMAN (tritao verde com orelhas brancas, peito e pes amarelos)
SPR_MERMAN_1 = [
    ".......KKKKKKKK.........",
    ".....KKGGGGGGGGKK.......",
    "....KGGGGGGGGGGGGK......",
    "..KKKGGWWGGGGWWGGKKK....",
    ".KWWKGGWKGGGGWKGGKWWK...",
    ".KWWKGGGGGGGGGGGGKWWK...",
    "..KKKGGGGKKKKGGGGKKK....",
    "....KKGKKYYYYKKGKK......",
    "..KKGGGYYYYYYYYGGGKK....",
    ".KGGGGKYYYYYYYYKGGGGK...",
    "KGGGGK.KYYYYYYK.KGGGGK..",
    "KGGKK..KYYYYYYK..KKGGK..",
    ".KK....KGGKKGGK....KK...",
    "......KGGG..GGGK........",
    ".....KGGG....GGGK.......",
    "....KYYY......YYYK......",
    "....KKKK......KKKK......",
]

SPR_MERMAN_2 = [
    ".......KKKKKKKK.........",
    ".....KKGGGGGGGGKK.......",
    "....KGGGGGGGGGGGGK......",
    "..KKKGGWWGGGGWWGGKKK....",
    ".KWWKGGWKGGGGWKGGKWWK...",
    ".KWWKGGGGGGGGGGGGKWWK...",
    "..KKKGGGGKKKKGGGGKKK....",
    "....KKGKKYYYYKKGKK......",
    ".KKKGGGYYYYYYYYGGGKKK...",
    "KGGGGGKYYYYYYYYKGGGGGK..",
    "KGGGKK.KYYYYYYK.KKGGGK..",
    ".KK....KYYYYYYK....KK...",
    ".......KGGKKGGK.........",
    "......KGGG..GGGK........",
    ".....KYYY....YYYK.......",
    ".....KKKK....KKKK.......",
]

# 4. ONIGIRI (bolinho de arroz branco com alga verde escura)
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


def _colar_sprite_24x24(img_p, slot_x, slot_y, linhas):
    px = img_p.load()
    off_y = max(0, (24 - len(linhas)) // 2)
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            val = CORES_INI.get(ch, 0)
            if val != 0:
                px[slot_x + x, slot_y + off_y + y] = val


def preparar_sprites_inimigos():
    os.makedirs("res", exist_ok=True)
    pal_flat = [c for cor in PALETA_INIMIGOS for c in cor] + [0] * (768 - len(PALETA_INIMIGOS) * 3)
    spr_p = Image.new("P", (72, 72), 0)
    spr_p.putpalette(pal_flat)

    # Linha 0 (anim 0): Monster Bird (frames 0, 1) + Onigiri (frame 2)
    _colar_sprite_24x24(spr_p, 0, 0, SPR_PASSARO_1)
    _colar_sprite_24x24(spr_p, 24, 0, SPR_PASSARO_2)
    _colar_sprite_24x24(spr_p, 48, 0, SPR_ONIGIRI)

    # Linha 1 (anim 1): Small Fish (frames 0, 1, 2)
    _colar_sprite_24x24(spr_p, 0, 24, SPR_SMALL_FISH_1)
    _colar_sprite_24x24(spr_p, 24, 24, SPR_SMALL_FISH_2)
    _colar_sprite_24x24(spr_p, 48, 24, SPR_SMALL_FISH_1)

    # Linha 2 (anim 2): Merman (frames 0, 1, 2)
    _colar_sprite_24x24(spr_p, 0, 48, SPR_MERMAN_1)
    _colar_sprite_24x24(spr_p, 24, 48, SPR_MERMAN_2)
    _colar_sprite_24x24(spr_p, 48, 48, SPR_MERMAN_1)

    spr_p.save("res/inimigos_sprite.png")
