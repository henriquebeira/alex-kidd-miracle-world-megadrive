import os
import glob

os.makedirs("src", exist_ok=True)

arquivos_akmw = glob.glob("akmw_orig/src/**/*", recursive=True)
print(f"Arquivos do disassembly encontrados: {len(arquivos_akmw)}")

LEGENDA = {
    '.': 0, 'G': 1, 'P': 2, 'E': 3, 'N': 4,
    'D': 5, 'Q': 6, 'A': 7, 'C': 8, 'T': 9,
    '\\': 10, '/': 11, '~': 12, 'W': 13, 'B': 14
}

MAPA_MOUNT_ETERNAL = [
    # --- SECAO 1: Tela inicial (image_tAbiCS) - linhas 0..13 ---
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

    # --- SECAO 2: Plataformas interligadas e blocos estrela (image_d4TTHG / image_T-MfVF) - linhas 14..27 ---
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

    # --- SECAO 3: Gaiolas de blocos, caveira e sacos de dinheiro (image_gc012u / image_LnSJ6n) - linhas 28..41 ---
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

    # --- SECAO 4: Descida para ilhas e colunas de dinheiro (image_BrFkgN / image_ZWIlu3) - linhas 42..55 ---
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

    # --- SECAO 5: Tres ilhas e colunas finais antes do lago (image_ZWIlu3 / image_YN4fe7) - linhas 56..61 ---
    "P.E....GGG...GGG..EP" + "P" * 56,
    "P..D...\\P/...\\P/.GGP" + "P" * 56,
    "P..D.GGG.GGG.GGG.\\PP" + "P" * 56,
    "P....QD..QD..EQD..\\P" + "P" * 56,
    "PGGGGQD..GGG.QQD..GP" + "P" * 56,
    "PPPP/GGGG\\P/GGGGGGPP" + "P" * 56,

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

LARGURA = 76
MAPA_MOUNT_ETERNAL = [linha[:75] + "P" for linha in MAPA_MOUNT_ETERNAL]
ALTURA = len(MAPA_MOUNT_ETERNAL)

for idx, linha in enumerate(MAPA_MOUNT_ETERNAL):
    assert len(linha) == LARGURA, f"Linha {idx} tem tamanho {len(linha)}, esperado {LARGURA}"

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

print(f"Mapa completo gerado: {LARGURA}x{ALTURA} blocos!")
