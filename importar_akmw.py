import os

os.makedirs("src", exist_ok=True)

MAPA_ASCII_BRUTO = [
    "....@........*..",
    "====........====",
    "#.*...=====....#",
    "#.*....###.....#",
    "#.*.......======",
    "#...*.......###.",
    "#..===..........",
    "#...#........*..",
    "#...P.......===#",
    "#....=====...#.#",
    "#*....###.....*#",
    "#===..P......**#",
    "###........====#",
    "##..**..P...###.",
    "##..*...........",
    "##..*?==.......*",
    "##..*..#...P...*",
    "##..***#......==",
    "##............##",
    "##====........##",
    "##.??.........##",
    "##.....P....*.##",
    "##=====....===##",
    "##.###......#.##",
    "##............##",
    "##...=====S=..##",
    "##....#####...##",
    "##............##",
    "##**.....P...###",
    "##*.........====",
    "##............##",
    "##*.....$.....##",
    "##*....P.....***",
    "##===========###",
    "####.........###",
    "#.......*.....##",
    "#.....=====...##",
    "#......###....##",
    "#==.P.......*.##",
    "###........===##",
    "#.$.........#.##",
    "#.$..===......##",
    "#.P...#....===##",
    "#...........#.##",
    "#...===.===.==.................................................O",
    "#...$.$..=..*...................=======.....O.......OOOOO.....OO",
    "#...===.===.*...................OOOOOOO.....O......O.....G....OO",
    "#===.#...#..*...=====............OOOOO*..<..OO.....O.....G....OO",
    "###...P.....*...OOOOO.....O.................O......O.....G..P.GF",
    "#..$............!OOOO.....OO....G======.....O......O.....G...GG*",
    "#..*............*O>OO.....O<O...#######.....OO.....!.....G...O.*",
    "#..$............OOO.O.....OO....#######..<..O......O..M..G.OOO?.",
    "#...............OO..O.....G.>..#######.....O......G.....G.OGG.O.",
    "#...........$...OO..G.......**..#######.....O......G.....OOOG*OO",
    "#..$............================================================",
    "#===============################################################",
]

LARGURA = 64
ALTURA = len(MAPA_ASCII_BRUTO)
LINHA_AGUA = 44

# Preenche a parede direita das linhas 0..43 ate completar 64 colunas
MAPA_NORMALIZADO = []
for y, linha in enumerate(MAPA_ASCII_BRUTO):
    if len(linha) < LARGURA:
        linha = linha + ("#" * (LARGURA - len(linha)))
    MAPA_NORMALIZADO.append(linha[:LARGURA])

# Converte cada simbolo ASCII para o ID de tile do motor:
# 0=Ceu, 1=Grama, 2=Terra, 3=Estrela/?, 5=Dinheiro, 6=Quebravel, 7=Agua, 8=Coral, 9=Caveira
MAPA_NUMERICO = []
inimigos_detectados = []
spawn_x, spawn_y = 64, 0
onigiri_x, onigiri_y = 1008, 768

for y, linha in enumerate(MAPA_NORMALIZADO):
    row = []
    na_zona_agua = (y >= LINHA_AGUA)
    for x, ch in enumerate(linha):
        vazio = 7 if (na_zona_agua and x >= 15) else 0
        if ch == '@':
            spawn_x, spawn_y = x * 16, y * 16
            row.append(vazio)
        elif ch == '#':
            row.append(2)
        elif ch == '=':
            row.append(1)
        elif ch == 'O':
            row.append(8)
        elif ch == 'G':
            row.append(6)
        elif ch in ('*', '?'):
            row.append(3)
        elif ch == '!':
            row.append(9)
        elif ch == '$':
            row.append(5)
        elif ch == 'F':
            onigiri_x, onigiri_y = x * 16, y * 16
            row.append(vazio)
        elif ch in ('P', 'S', '<', '>', 'M'):
            inimigos_detectados.append((ch, x, y))
            row.append(vazio)
        else:
            row.append(vazio)
    MAPA_NUMERICO.append(row)

with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write(f"#define MAPA_LARGURA {LARGURA}\n")
    fh.write(f"#define MAPA_ALTURA  {ALTURA}\n")
    fh.write(f"#define LINHA_INICIO_AGUA {LINHA_AGUA}\n")
    fh.write(f"#define SPAWN_ALEX_X {spawn_x}\n")
    fh.write(f"#define SPAWN_ALEX_Y {spawn_y}\n")
    fh.write(f"#define ONIGIRI_X    {onigiri_x}\n")
    fh.write(f"#define ONIGIRI_Y    {onigiri_y}\n\n")
    fh.write("extern u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\n")
    fh.write("void resetarMapaFase1(void);\n\n#endif\n")

with open("src/mapa_fase1.c", "w") as fc:
    fc.write('#include "mapa_fase1.h"\n\n')
    fc.write("static const u8 MAPA_INICIAL[MAPA_ALTURA][MAPA_LARGURA] = {\n")
    for linha in MAPA_NUMERICO:
        fc.write("    {" + ",".join(str(x) for x in linha) + "},\n")
    fc.write("};\n\n")
    fc.write("u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\n\n")
    fc.write("void resetarMapaFase1(void)\n{\n")
    fc.write("    for (u16 y = 0; y < MAPA_ALTURA; y++)\n")
    fc.write("        for (u16 x = 0; x < MAPA_LARGURA; x++)\n")
    fc.write("            mapa_fase1[y][x] = MAPA_INICIAL[y][x];\n}\n")

print(f"Mapa 1:1 gerado: {LARGURA}x{ALTURA} blocos | Inimigos: {len(inimigos_detectados)} | Onigiri: ({onigiri_x}, {onigiri_y})")
