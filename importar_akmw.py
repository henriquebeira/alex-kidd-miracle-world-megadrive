import os
import glob

os.makedirs("src", exist_ok=True)

# 1. Verifica os arquivos originais do repositorio lhsazevedo/akmw
arquivos_akmw = glob.glob("akmw_orig/src/**/*", recursive=True)
print(f"Arquivos do disassembly encontrados: {len(arquivos_akmw)}")

# 2. Planta completa da Fase 1 (Mount Eternal - 70 linhas x 20 colunas)
# Garante jogabilidade completa do topo ate o lago com o Onigiri no final!
# '.' = 0 (Ceu), 'G' = 1 (Grama), 'P' = 2 (Pedra), 'E' = 3 (Bloco Estrela),
# 'N' = 4 (Nuvem), 'D' = 5 (Dinheiro), 'Q' = 6 (Pedra Quebravel), 'A' = 7 (Agua)
LEGENDA = {'.': 0, 'G': 1, 'P': 2, 'E': 3, 'N': 4, 'D': 5, 'Q': 6, 'A': 7}

MAPA_MOUNT_ETERNAL = [
    # Tela 1: Topo do Monte Eterno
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
    # Tela 2: Descida pelas plataformas alternadas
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
    # Tela 3: Meio da montanha com passagem central aberta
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
    # Tela 4: Plataformas flutuantes com sacos de dinheiro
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
    # Tela 5: Base da montanha e lago azul com o Onigiri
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

MAPA_NUMERICO = [[LEGENDA[ch] for ch in linha] for linha in MAPA_MOUNT_ETERNAL]

with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write("#define MAPA_LARGURA 20\n")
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

print(f"Mapa completo da Fase 1 gerado: {len(MAPA_NUMERICO)} linhas x 20 colunas!")
