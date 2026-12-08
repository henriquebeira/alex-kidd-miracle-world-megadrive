import os
import glob

os.makedirs("src", exist_ok=True)

arquivos_akmw = glob.glob("akmw_orig/src/**/*", recursive=True)
print(f"Arquivos do disassembly encontrados: {len(arquivos_akmw)}")

# Legenda de blocos (16x16 px cada):
# . = 0: Ceu / Vazio
# G = 1: Grama (solido)
# P = 2: Pedra / Terra (solido)
# E = 3: Bloco Estrela / ? (quebravel -> vira dinheiro)
# N = 4: Nuvem (fundo)
# D = 5: Saco de Dinheiro (coletavel)
# Q = 6: Pedra Quebravel
# A = 7: Agua (natacao)
# C = 8: Coral / Parede Subaquatica (solido)
# T = 9: Bloco Armadilha / Caveira (quebravel -> paralisa/dano)
LEGENDA = {
    '.': 0, 'G': 1, 'P': 2, 'E': 3, 'N': 4,
    'D': 5, 'Q': 6, 'A': 7, 'C': 8, 'T': 9
}

# Descida vertical (colunas 0..19) + Lago horizontal (colunas 20..75)
# Todas as linhas tem exatamente 76 caracteres!
MAPA_MOUNT_ETERNAL = [
    # --- TELA 1: Topo do Monte Eterno (linhas 0..13) ---
    "...................." + "P" * 56,
    "...................." + "P" * 56,
    "...NN..........NN..." + "P" * 56,
    "...........NN......." + "P" * 56,
    "................E..." + "P" * 56,
    "GGGGGG........GGGGGG" + "P" * 56,
    "PPPPEP........PPPPPP" + "P" * 56,
    "PPPPEP.GGGGGG.PPPPPP" + "P" * 56,
    "PPPPQP..PPPP..PPPPPP" + "P" * 56,
    "PPPGGGG.......PPPPPP" + "P" * 56,
    "PPPPPP....Q.....PPPP" + "P" * 56,
    "PPPPP.....Q..GGGGGGP" + "P" * 56,
    "PPPP...GGGGG.PPPPPPP" + "P" * 56,
    "PPP.....PPP...PPPPPP" + "P" * 56,

    # --- TELA 2: Plataformas alternadas e blocos ? (linhas 14..27) ---
    "PP...............E.P" + "P" * 56,
    "P........NN......Q.P" + "P" * 56,
    "P..E.........GGGGGGP" + "P" * 56,
    "P..QQ.........PPPPPP" + "P" * 56,
    "PGGGGGG.........E..P" + "P" * 56,
    "PPPPPP...GGGG......P" + "P" * 56,
    "PPPP......PP.......P" + "P" * 56,
    "PP.............EE..P" + "P" * 56,
    "P....QQ......GGGGGGP" + "P" * 56,
    "P....EQ.......PPPPPP" + "P" * 56,
    "P....QQ............P" + "P" * 56,
    "P....EE..GGGG....E.P" + "P" * 56,
    "PGGGGGG...PP.......P" + "P" * 56,
    "PPPPPP.......GGGGGGP" + "P" * 56,

    # --- TELA 3: Armadilha a esquerda e descida central (linhas 28..41) ---
    "PPPP.....NN....PPPPP" + "P" * 56,
    "PP...............E.P" + "P" * 56,
    "P.T.QQQQ.........E.P" + "P" * 56,
    "P.Q.E..Q...........P" + "P" * 56,
    "P.Q.E..Q......GGGGGP" + "P" * 56,
    "PGGGGG.........PPPPP" + "P" * 56,
    "PPPPP..............P" + "P" * 56,
    "PPP......GGGG....E.P" + "P" * 56,
    "PP........PP.....E.P" + "P" * 56,
    "P.............GGGGGP" + "P" * 56,
    "P..QE..........PPPPP" + "P" * 56,
    "PGGGG..............P" + "P" * 56,
    "PPPP.....NN........P" + "P" * 56,
    "PPP...........QEEEQP" + "P" * 56,

    # --- TELA 4: Ilhas flutuantes e colunas de dinheiro (linhas 42..55) ---
    "PP............Q...QP" + "P" * 56,
    "P........GGGGGG....P" + "P" * 56,
    "P.........PPPP.....P" + "P" * 56,
    "P..E............E..P" + "P" * 56,
    "P..................P" + "P" * 56,
    "P...GGG..GGG..GGG..P" + "P" * 56,
    "P....P....P....P...P" + "P" * 56,
    "P..................P" + "P" * 56,
    "PGGG..GGG..GGG..GGGP" + "P" * 56,
    "PPP....P....P....PPP" + "P" * 56,
    "PP...QD......EQD..PP" + "P" * 56,
    "PP...QD.GGG..EQD..PP" + "P" * 56,
    "PP...QD..P...QQD..PP" + "P" * 56,
    "PPGGGGGG....GGGGGGPP" + "P" * 56,

    # --- TELA 5: Base da montanha antes do lago (linhas 56..61) ---
    "PPPPPPP........PPPPP" + "P" * 56,
    "PPPPP....NN......PPP" + "P" * 56,
    "PPP................P" + "P" * 56,
    "PP...D........D....P" + "P" * 56,
    "PP................PP" + "P" * 56,
    "PP................PP" + "P" * 56,

    # --- TELA 6..9: Lago Azul Horizontal navegavel ate o Onigiri (linhas 62..75) ---
    "PPAAAAAAAAAAAAAAAAAAPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
    "PPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP",
    "PPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP",
    "PPAAACCCAAAAACCCAAAAACCCCCAAAAAAACCCAAAAACCCCCAAAAACCCCCCAAAAAAAACCCAAAAAAAP",
    "PPAAACACAAAAACAAAAAAACCCCAAAAAAAACACAAAAACAAACAAAAACAAAACAAAAAAAACAAAAEEAAAP",
    "PPAAACACAAAAACCCAAAAACCCCCCCAAAAACACAAAAACAAACAAAAACAAAACAAAAAAAACAAAAEEAAAP",
    "PPAAACAAAAAAAAAAAAAAACCCCCCAAAAAACACAAAAACATAACAAAACAAAACAAAAAAAACAAAAAAAAAP",
    "PPAAACAAAAAAACCCAAAAACCCAAAAAAAAACACAAAAACQQAACAAAACAAAACAAAAAAAAAAAAAAAAAAP",
    "PPAAACAAAAAAACAAAAAAAAAAAAAAAAAAACACAAAAACQQAACAAAACAAAACAAAAAAAACCCAAAAAAAP",
    "PPATACAAAAAAACAAAAAAACCCCAAAAAAAAAAAAAAAACAAAACAAAAAAAAACAAACCCCACACAAAAAAAP",
    "PPQQACAAAAADAAAAAAAAACCCCAAAAAAAACCCAAAAACAAAACAAAACAAAACAAACAAAACACAAEEAAAP",
    "PPQQACAAAACCCAAAAAAAACCCCAAAAAAAACACAAAAACAAAACAAAACAAAACAAACAAAACACAAEEAAAP",
    "PPGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGP",
    "PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
]

LARGURA = len(MAPA_MOUNT_ETERNAL[0])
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
