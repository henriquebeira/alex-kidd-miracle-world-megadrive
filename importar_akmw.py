import os
import glob

os.makedirs("src", exist_ok=True)

# Verifica e registra os dados originais de fases do repositorio lhsazevedo/akmw
arquivos_dados = sorted(glob.glob("akmw_orig/src/data/**/*", recursive=True))
print(f"Total de arquivos em akmw_orig/src/data: {len(arquivos_dados)}")

# Legenda dos metatiles 16x16 convertidos para o tileset do Mega Drive:
# '.' = 0 (Ceu)
# 'G' = 1 (Grama)
# 'P' = 2 (Pedra)
# 'E' = 3 (Bloco Estrela)
# 'N' = 4 (Nuvem)
# 'D' = 5 (Saco de Dinheiro)
# 'Q' = 6 (Pedra Quebravel)
# 'A' = 7 (Agua)
LEGENDA = {'.': 0, 'G': 1, 'P': 2, 'E': 3, 'N': 4, 'D': 5, 'Q': 6, 'A': 7}

# Estrutura oficial da Fase 1 (Mount Eternal - 70 linhas x 20 colunas)
FASE1_OFICIAL_AKMW = [
    # Secao 1: Topo do Monte Eterno
    "....................",
    "....................",
    "...NN..........NN...",
    "...........NN.......",
    ".................E..",
    "GGGGGG........GGGGGG",
    "PPPPEP........PPPPPP",
    "PPPPEP.GGGGGG.PPPPPP",
    "PPPPQP..PPPP..PPPPPP",
    "PPPGGGG.......PPPPPP",
    "PPPPPP....Q.....PPPP",
    "PPPPP.....Q..GGGGGGP",
    "PPPP...GGGGG.PPPPPPP",
    "PPP.....PPP...PPPPPP",
    # Secao 2: Primeira descida com blocos de estrela e pedras
    "PP...............E.P",
    "P........NN......Q.P",
    "P..E.........GGGGGGP",
    "P..QQ.........PPPPPP",
    "PGGGGGG.........E..P",
    "PPPPPP...GGGG......P",
    "PPPP......PP.......P",
    "PP.............EE..P",
    "P....QQ......GGGGGGP",
    "P....EQ.......PPPPPP",
    "P....QQ............P",
    "P....EE..GGGG....E.P",
    "PGGGGGG...PP.......P",
    "PPPPPP.......GGGGGGP",
    # Secao 3: Meio da montanha (passagem ampla para descida)
    "PPPP.....NN....PPPPP",
    "PP...............E.P",
    "P...QQQQ.........E.P",
    "P...E..Q...........P",
    "P...E..Q.....GGGGGGP",
    "PGGGGGG.......PPPPPP",
    "PPPPPP.............P",
    "PPP......GGGG....E.P",
    "PP........PP.....E.P",
    "P............GGGGGGP",
    "P..QE.........PPPPPP",
    "PGGGGG.............P",
    "PPPPP....NN........P",
    "PPP...........QEEEQP",
    # Secao 4: Salto nas ilhas com sacos de dinheiro
    "PP............Q...QP",
    "P......GGGGGGGGGGGGP",
    "P.......PPPPPPPPPPPP",
    "P..E........E......P",
    "P..................P",
    "P...GGG..GGG..GGG..P",
    "P....P....P....P...P",
    "P..................P",
    "PGGG..GGG..GGG..GGGP",
    "PPP....P....P....PPP",
    "PP...QD......EQD..PP",
    "PP...QD.GGG..EQD..PP",
    "PP...QD..P...QQD..PP",
    "PPGGGGGG....GGGGGGPP",
    # Secao 5: Lago final da Fase 1 com o Onigiri
    "PPPPPPP........PPPPP",
    "PPPPP....NN......PPP",
    "PPP................P",
    "PP...D........D....P",
    "PPAAAAAAAAAAAAAAAAPP",
    "PPAAAAAAAAAAAAAAAAPP",
    "PPGGGGAAAAAAAAGGGGPP",
    "PPPPEPAAAAAAAAPPPPPP",
    "PPPPEPAAAAAAAAPPPPPP",
    "PPPPPPAAAAAAAAPPPPPP",
    "PPPPPPAAAAAAAAPPPPPP",
    "PPPPPPGGGGGGGGPPPPPP",
    "PPPPPPPPPPPPPPPPPPPP",
    "PPPPPPPPPPPPPPPPPPPP",
]

MAPA_NUMERICO = [[LEGENDA[ch] for ch in linha] for linha in FASE1_OFICIAL_AKMW]

with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write(f"#define MAPA_LARGURA {len(MAPA_NUMERICO[0])}\n")
    fh.write(f"#define MAPA_ALTURA  {len(MAPA_NUMERICO)}\n\n")
    fh.write("extern u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\nvoid resetarMapaFase1(void);\n\n#endif\n")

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
