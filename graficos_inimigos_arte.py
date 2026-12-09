from PIL import ImageDraw
from graficos_paletas import PALETA_INIMIGOS

SPR_ONIGIRI = [
    ".......KK.......",
    "......KWWK......",
    ".....KWWWWK.....",
    "....KWWWWWWK....",
    "...KWWWWWWWWK...",
    "..KWWWWWWWWWWK..",
    ".KWWWKKKKKKWWWK.",
    ".KWWKKKKKKKKWWK.",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    "KWWWKKKKKKKKWWWK",
    ".KWWKKKKKKKKWWK.",
    "..KKKKKKKKKKKK..",
]

SPR_KILLER_FALLBACK = [
    ".........KKKKKK.........",
    ".......KKGGGGGGKK.......",
    "......KGGKGGGGGGGK......",
    ".KK..KGGGKGGGGGGGGK.....",
    "KGGK.KGGGKGGGGGGGGGK....",
    "KGGGK.KKGGGGKKKKKKGGK...",
    ".KGGGK.KGGGGYYYYYKGGGK..",
    "..KGGKKGGGGGYKKKYKGGGGK.",
    "..KGGGGGGGGGYKKKYKGGGGK.",
    ".KGGGKGGGGGGYYYYYKGGGGGK",
    "KGGGK.KGGGGGGGGGGGGGGGGK",
    "KGGK..KGGGGGRRRRRRRRRRK.",
    ".KK...KGGGGGRWRWRWRWRRK.",
    "......KGGGGGRRRRRRRRRKK.",
    ".......KGGGGGGGGGGGGGKK.",
    "........KKKKKKKKKKKKKK..",
]

SPR_FROG_IDLE = [
    ".....KKKK..KKKK.....",
    "....KWWWWKKWWWWK....",
    "....KWKKWKKWKKWK....",
    "...KKWWWWKKWWWWKK...",
    "..KGGGGGGGGGGGGGGK..",
    ".KGGGGGGGGGGGGGGGGK.",
    "KGGGGKKKKKKKKKKGGGGK",
    "KGGGKYYYYYYYYYYKGGGK",
    ".KKKYYYYYYYYYYYYKKK.",
    "..KKGGGGYYYYGGGGKK..",
    ".KGGKKKKGGGGKKKKGGK.",
    "KKKK....KKKK....KKKK",
]

SPR_FROG_JUMP = [
    ".....KKKK..KKKK.....",
    "....KWWWWKKWWWWK....",
    "....KWKKWKKWKKWK....",
    "...KKWWWWKKWWWWKK...",
    "..KGGGGGGGGGGGGGGK..",
    ".KGGGGGGGGGGGGGGGGK.",
    "KGGGGKKKKKKKKKKGGGGK",
    ".KKKYYYYYYYYYYYYKKK.",
    "..KKGGGGYYYYGGGGKK..",
    "..KGGK..KKKK..KGGK..",
    ".KGGK..........KGGK.",
    "KKKK............KKKK",
]

SPR_SCORPION = [
    "..............KKKK..",
    ".............KRRRRK.",
    "............KRRKKRRK",
    "...........KRRK..KK.",
    "....KKKK..KRRK......",
    "..KKRRRRKKRRK.......",
    ".KRRWWRRRRRRK.......",
    "KRRRRRRRRRRRRK......",
    "KKKKKKKKKKKKKK......",
    ".KK..KK..KK..KK.....",
]

SPR_GOOSEKA_1 = [
    ".....KKKKKKKK.....",
    "...KKOOYOOYOOYKK..",
    "..KOOYOOYOOYOOYOK.",
    ".KOYOOYOOYOOYOOYOK",
    ".KOYOOYOOYOKKKKYOK",
    "KOYOOYOOYOKWWWWKYK",
    "KOYOOYOOYOKWKKWKYK",
    "KOYOOYOOYOKWWWWKYK",
    "KOYKKKKKYYOKKKKYOK",
    "KOYKKKKKYYOOOOOOK.",
    ".KOOOOOOYOOOOOOK..",
    "..KKKKKKYKKKKKK...",
    "..KBBBBKYKBBBBK...",
    ".KYBBBBKYKBBBBYK..",
    ".KYBBBBKYKBBBBYK..",
    "KYYBBBBKYKBBBBYYK.",
    "KYYBBBBYYYBBBBYYK.",
    "KYYKKKKYYYKKKKYYK.",
    ".KK.KWWWWWWWWK.KK.",
    "....KWWWWWWWWK....",
    "....KWWKKKKWWK....",
    "....KWWK..KWWK....",
    "....KWWK..KWWK....",
    "....KRRK..KRRK....",
    "...KRRRK..KRRRK...",
    "...KKKKK..KKKKK...",
]

SPR_GOOSEKA_2 = SPR_GOOSEKA_1

# Polvo Vermelho no pote unido sem linha divisoria (22x30 px, identico a image_chrBOv.png)
SPR_OCTOPUS_POTE = [
    "......KKKKKKKKKK......",
    "....KKRRRRRRRRRRKK....",
    "...KRRRRRRRRRRRRRRK...",
    "..KRRRRRRRRRRRRRRRRK..",
    "..KRRRRRRRRRRRRRRRRK..",
    "..KRRRRRRKRRKRRRRRRK..",
    "..KRRRRRRRRRRRRRRRRK..",
    "..KRRKKKRRRRRRKKKRRK..",
    "..KRKYYKRRRRRRKYYKRK..",
    "..KRRKKKRRRRRRKKKRRK..",
    "..KRRRRRRKKKKRRRRRRK..",
    "..KRRRRRKYYYYKRRRRRK..",
    "...KRRRRKYKKYKRRRRK...",
    "...KRRRRKYKKYKRRRRK...",
    "..KKRRRRKYYYYKRRRRKK..",
    ".KRRKKKKKKKKKKKKKKRRK.",
    ".KRKCCCCCCCCCCCCCCKRK.",
    ".KRKCYYYYYYYYYYYYCKRK.",
    "KRRKCCYYCCYYCCYYCCKRRK",
    "KRRKCCCCCCCCCCCCCCKRRK",
    "KRRKCCCBCCCCCCBCCCKRRK",
    "KRRKCCBCCBCCCBCCBCKRRK",
    ".KKKCBCCCCBCCCCCCBKKK.",
    "...KCCCCCCCCCCCCCCK...",
    "...KCCCCCCCCCCCCCCK...",
    "....KCCCCCCCCCCCCK....",
    ".....KKKKKKKKKKKK.....",
]

# Vaso vazio sem a cabeca do polvo (mesma altura exata da base do SPR_OCTOPUS_POTE)
SPR_VASO_VAZIO = [
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "....KKKKKKKKKKKKKK....",
    "...KCCCCCCCCCCCCCCK...",
    "...KCYYYYYYYYYYYYCK...",
    "..KKCCYYCCYYCCYYCCKK..",
    "..KCCCCCCCCCCCCCCCCK..",
    "..KCCCCBCCCCCCBCCCCK..",
    "..KCCBCCBCCCBCCBCCCK..",
    "...KCBCCCCBCCCCCCBK...",
    "...KCCCCCCCCCCCCCCK...",
    "...KCCCCCCCCCCCCCCK...",
    "....KCCCCCCCCCCCCK....",
    ".....KKKKKKKKKKKK.....",
]

# Bolinha vermelha do tentaculo com miolo amarelo (8x8 px, identica a image_MZAKSz.png)
SPR_GOMO_TENTACULO = [
    "..KKKK..",
    ".KRRRRK.",
    "KRRYYRRK",
    "KRYYYYRK",
    "KRYYYYRK",
    "KRRYYRRK",
    ".KRRRRK.",
    "..KKKK..",
]

SPR_SEAHORSE = [
    ".....KKKK...",
    "....KCCCCK..",
    "...KCWCCCCK.",
    "..KCCCCCCCCK",
    "...KKKCCCCCK",
    ".....KCCCCCK",
    "....KCCCCCCK",
    "...KCCCCCCK.",
    "...KCCCCCK..",
    "....KCCCCK..",
    ".....KCCCK..",
    "....KCCCK...",
    "....KCCK....",
    ".....KK.....",
]

def desenhar_bolhas_merman(spr_rgb, slot_x, slot_y):
    d = ImageDraw.Draw(spr_rgb)
    d.rectangle([slot_x, slot_y, slot_x + 23, slot_y + 31], fill=PALETA_INIMIGOS[0])
    for cx, cy, r in [(slot_x + 9, slot_y + 13, 3), (slot_x + 15, slot_y + 19, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETA_INIMIGOS[5], outline=PALETA_INIMIGOS[1])

def desenhar_onigiri(spr_rgb, slot_x, slot_y):
    mapa = {'K': PALETA_INIMIGOS[1], 'W': PALETA_INIMIGOS[5]}
    dpx = spr_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    ox = slot_x + 4
    oy = slot_y + 10
    for y, linha in enumerate(SPR_ONIGIRI):
        for x, ch in enumerate(linha):
            if ch in mapa:
                dpx[ox + x, oy + y] = mapa[ch]

def desenhar_grade_slot(spr_rgb, slot_x, slot_y, linhas, offset_y=8):
    mapa = {
        'K': PALETA_INIMIGOS[1],
        'G': PALETA_INIMIGOS[2],
        'Y': PALETA_INIMIGOS[3],
        'R': PALETA_INIMIGOS[4],
        'W': PALETA_INIMIGOS[5],
        'O': PALETA_INIMIGOS[6],
        'B': PALETA_INIMIGOS[8],
        'C': PALETA_INIMIGOS[13],
    }
    dpx = spr_rgb.load()
    for y in range(32):
        for x in range(24):
            dpx[slot_x + x, slot_y + y] = PALETA_INIMIGOS[0]
    ox = slot_x + max(0, (24 - len(linhas[0])) // 2)
    oy = slot_y + offset_y
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha[:24]):
            if ch in mapa:
                dpx[ox + x, oy + y] = mapa[ch]
