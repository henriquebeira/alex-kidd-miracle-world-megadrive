import os
import glob

os.makedirs("src", exist_ok=True)

arquivos_akmw = glob.glob("akmw_orig/src/**/*", recursive=True)
print(f"Arquivos do disassembly encontrados: {len(arquivos_akmw)}")

LEGENDA = {
    '.': 0, 'G': 1, 'P': 2, 'E': 3, 'N': 4,
    'D': 5, 'Q': 6, 'A': 7, 'C': 8, 'T': 9,
    '\\': 10, '/': 11, '~': 12, 'W': 13, 'B': 14,
    'S': 15, 'M': 16,
    '1': 17, '2': 18, '3': 19, '4': 20,
    'a': 21, 'b': 22, 'c': 23,
    'd': 24, 'e': 25, 'f': 26,
    'g': 27, 'h': 28, 'i': 29,
}

MAPA_MOUNT_ETERNAL = [
    # --- SECAO 1: Tela inicial (linhas 0..13) ---
    "...................." + "P" * 56,
    "....NN.............." + "P" * 56,
    "...............NN..." + "P" * 56,
    "...........NN......." + "P" * 56,
    "................E..." + "P" * 56,
    "GGGGGGG.......GGGGGG" + "P" * 56,
    "PPPPPP/.......\\PPPPP" + "P" * 56,
    "PPPPP/..GGGGG..\\PPPP" + "P" * 56,
    "PPPP/E..\\PPP/...\\PPP" + "P" * 56,
    "PPPP/E...........\\PP" + "P" * 56,
    "PPPP/Q.........QEPPP" + "P" * 56,
    "PPPPGG.....GGGGGGPPP" + "P" * 56,
    "PPPPPP/..QQ\\PPPPPPPP" + "P" * 56,
    "PPPPP/......\\PPPPPPP" + "P" * 56,

    # --- SECAO 2: Plataformas interligadas e blocos estrela (linhas 14..27) ---
    "PPPP/..GGGG..\\PPPPPP" + "P" * 56,
    "PPP/...\\PP/..NN\\PPPP" + "P" * 56,
    "PP/.............\\PPP" + "P" * 56,
    "P/............E..\\PP" + "P" * 56,
    "P.E....GGGG...E...\\P" + "P" * 56,
    "P.QQ...\\PP/..Q.....P" + "P" * 56,
    "PGGGGG........Q....P" + "P" * 56,
    "PPPPP/.......E.Q...P" + "P" * 56,
    "PPPP/.......GGGGGGGP" + "P" * 56,
    "PPP/.EQ.....\\PPPPPPP" + "P" * 56,
    "PP/..Q..NN....\\PPPPP" + "P" * 56,
    "P/...QQ........\\PPPP" + "P" * 56,
    "P..Q.E.QQ.......\\PPP" + "P" * 56,
    "P..Q............E.\\P" + "P" * 56,

    # --- SECAO 3: Gaiolas de blocos, caveira e sacos de dinheiro (linhas 28..41) ---
    "P..QE..EE..GGGGGG..P" + "P" * 56,
    "P..Q...E...\\PPPP/..P" + "P" * 56,
    "P..GGGGGG.......E..P" + "P" * 56,
    "P..\\PPPP/......QQ..P" + "P" * 56,
    "P............GGGGGGP" + "P" * 56,
    "P.QQQQ.......\\PPPPPP" + "P" * 56,
    "P.E..Q.........\\PPPP" + "P" * 56,
    "P.T..Q....NN....\\PPP" + "P" * 56,
    "P.E..Q...........Q.P" + "P" * 56,
    "PGGGGGG...D.....Q..P" + "P" * 56,
    "PPPPPP/.......GGGG.P" + "P" * 56,
    "PPPPP/........\\PP/.P" + "P" * 56,
    "PPPP/..D...........P" + "P" * 56,
    "PPP/..GGGGGTGGGG...P" + "P" * 56,

    # --- SECAO 4: Descida para ilhas e colunas de dinheiro (linhas 42..55) ---
    "PP/...\\PPPPPPPP/..EP" + "P" * 56,
    "P/................EP" + "P" * 56,
    "P.QQE............GGP" + "P" * 56,
    "P...Q....NN.....\\PPP" + "P" * 56,
    "P...Q...........\\PPP" + "P" * 56,
    "PGGGGGG....NN....\\PP" + "P" * 56,
    "PPPPPP/......D....\\P" + "P" * 56,
    "PPPPP/............QP" + "P" * 56,
    "PPPP/............Q.P" + "P" * 56,
    "PPP/.EQ.......EEE..P" + "P" * 56,
    "PP/..QQ.......Q..Q.P" + "P" * 56,
    "P/...GGGGGGGGGGGGGGP" + "P" * 56,
    "P.........E..\\PPPPPP" + "P" * 56,
    "P.GG..........\\PPPPP" + "P" * 56,

    # --- SECAO 5: Duas ilhas com colunas e queda livre aberta para a agua (linhas 56..61) ---
    "P....QD..GGG.EQD...P" + "P" * 56,
    "PGGG.QD..\\P/.QQD.GGP" + "P" * 56,
    "PPP/.GGGG...GGGG.\\PP" + "P" * 56,
    "PP/..D....NN......\\P" + "P" * 56,
    "P....D.........D...P" + "P" * 56,
    "P..NN......D.......P" + "P" * 56,

    # --- SECAO 6..9: Lago Azul Completo (linhas 62..75) ---
    "PP~~~~~~~~~~~~~~~~~~PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
    "PPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP",
    "PPAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACCCCCAAAAAAAAAAAAAAAAAAAAAP",
    "PPAAAAAAAAAAAAABAAAAAAAAAAGGGGGGGAAAAACCAAAAAAAAAACAAAWAAAAAAAAAAAAAAAAAAAAP",
    "PPGGGGGGAAAAAAAAAAAAAAAAAACCCCCCCAAAAACAAAAAAAAAAACAAAWAAAAAAAAAAAAAAAAAAACP",
    "PPCCCCCCAAAAAAACCAAAAAAAAAAACCCCAAAAAAWAAAAAAAAAAACAAAWAAAAAAAAAAAAAAAAACCCP",
    "PPTAAAACAAAAAAAACAAAAAAAAAAAACCEAAAAAAAAAAAAAAAAAACAAAWAAAAAAAAAAAAAAAAACWAP",
    "PPEAAAACAAAAAAACCAAAAAAAAAAAAAAAAAAAAACAAAAAAAAAAACAAAWAAAAAAAAAAAAAAAAACWEP",
    "PPCCAAACAAAAAAACAAAAAABAAAAAAAAAAAAAAACAAAAAAAAAAACAAAWAAAAAAAAAAAAAAAACWWEP",
    "PPCCAAACAAAAAAWAAAAAAABAAWGGGGGGAAAAAACCAAAAAAAAAATAAAWAAAAAAAAACWWAAAAWWWEP",
    "PPAAAAACAAABAAAAAAAAAABAAAPPPPPPPAAAAAAAAAABAAAAAAWAAAWAAAABBAAACWWAACWWWCAP",
    "PPAAAAAWAAABAAAEEAAAAABAAAPPPPPPPAAAAAAAAAABAAAAAAWAAAWAAAABBAAACWEAAWWWCCAP",
    "PPGGGGGGGGGGGGGGGGGGGGGGGPPPPPPPGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGP",
    "PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
]

LARGURA = 160
MAPA_MOUNT_ETERNAL = [(linha[:75] + "P").ljust(LARGURA, "P") for linha in MAPA_MOUNT_ETERNAL]
ALTURA = len(MAPA_MOUNT_ETERNAL)

MAPA_NUMERICO = [[LEGENDA[ch] for ch in linha] for linha in MAPA_MOUNT_ETERNAL]

with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write(f"#define MAPA_LARGURA {LARGURA}\n")
    fh.write(f"#define MAPA_ALTURA  {ALTURA}\n\n")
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

# --- MT. ETERNAL PART 2 (160 x 14 blocos horizontal terrestre) ---
LARGURA_P2 = 160
ALTURA_P2 = 14
grade_p2 = [['.' for _ in range(LARGURA_P2)] for _ in range(ALTURA_P2)]

# Chao de pedrinhas cinzas nas linhas 12 e 13
for x in range(LARGURA_P2):
    grade_p2[12][x] = 'S'
    grade_p2[13][x] = 'S'

# Nuvens espalhadas no ceu
for nx in (6, 18, 30, 46, 62, 78, 94, 110, 126, 142):
    grade_p2[2][nx] = 'N'
    grade_p2[2][nx + 1] = 'N'

for nx in (12, 24, 40, 56, 70, 86, 102, 118, 134, 150):
    grade_p2[4][nx] = 'N'
    grade_p2[4][nx + 1] = 'N'

# Tenda SHOP amarela (3x3 blocos nas colunas 3..5, linhas 9..11)
grade_p2[9][3], grade_p2[9][4], grade_p2[9][5] = 'a', 'b', 'c'
grade_p2[10][3], grade_p2[10][4], grade_p2[10][5] = 'd', 'e', 'f'
grade_p2[11][3], grade_p2[11][4], grade_p2[11][5] = 'g', 'h', 'i'

# Morrinhos verdes decorativos (2x2 blocos nas linhas 10..11)
for mx in (11, 16, 20, 25, 29, 67, 72, 77, 82, 87, 126, 131, 145, 150):
    grade_p2[10][mx], grade_p2[10][mx + 1] = '1', '2'
    grade_p2[11][mx], grade_p2[11][mx + 1] = '3', '4'

# 4 Piramides de blocos quebraveis (Q) + musgo verde (M) embaixo
for px in (34, 50, 96, 112):
    for mx in range(px - 1, px + 10):
        grade_p2[12][mx] = 'M'
        grade_p2[13][mx] = 'M'
    for nivel in range(5):
        y = 11 - nivel
        largura_nivel = 9 - (nivel * 2)
        inicio_x = px + nivel
        for dx in range(largura_nivel):
            grade_p2[y][inicio_x + dx] = 'Q'
    grade_p2[10][px + 3] = 'D'
    grade_p2[11][px + 5] = 'D'
    grade_p2[9][px + 4] = 'E'
    grade_p2[9][px + 11] = 'D'

# Coluna vertical de bolas/caveiras vermelhas antes do final (colunas 136..140)
for y in range(9, 12):
    grade_p2[y][136] = 'T'
for y in range(3, 10):
    grade_p2[y][138] = 'T'
for y in range(10, 12):
    grade_p2[y][140] = 'T'

# Parede final no extremo direito (coluna 159)
for y in range(ALTURA_P2):
    grade_p2[y][159] = 'P'

MAPA_P2_NUM = [[LEGENDA[ch] for ch in linha] for linha in grade_p2]

with open("src/mapa_parte2.h", "w") as fh2:
    fh2.write("#ifndef MAPA_PARTE2_H\n#define MAPA_PARTE2_H\n\n#include <genesis.h>\n\n")
    fh2.write(f"#define MAPA_P2_LARGURA {LARGURA_P2}\n")
    fh2.write(f"#define MAPA_P2_ALTURA  {ALTURA_P2}\n\n")
    fh2.write("extern const u8 MAPA_PARTE2_INICIAL[MAPA_P2_ALTURA][MAPA_P2_LARGURA];\n\n#endif\n")

with open("src/mapa_parte2.c", "w") as fc2:
    fc2.write('#include "mapa_parte2.h"\n\n')
    fc2.write("const u8 MAPA_PARTE2_INICIAL[MAPA_P2_ALTURA][MAPA_P2_LARGURA] = {\n")
    for linha in MAPA_P2_NUM:
        fc2.write("    {" + ",".join(str(x) for x in linha) + "},\n")
    fc2.write("};\n")

print(f"Mapas gerados: Parte 1 ({LARGURA}x{ALTURA}) e Parte 2 ({LARGURA_P2}x{ALTURA_P2})!")
