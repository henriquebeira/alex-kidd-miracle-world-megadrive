import os
import glob
from mapa_dados_p1 import LEGENDA, MAPA_MOUNT_ETERNAL
from mapa_dados_p2 import LARGURA_P2, ALTURA_P2, gerar_matriz_parte2
from mapa_dados_f2_p1 import LARGURA_F2_P1, ALTURA_F2_P1, gerar_matriz_fase2_p1
from preparar_graficos import main as gerar_todos_graficos

os.makedirs("src", exist_ok=True)
gerar_todos_graficos()

arquivos_akmw = glob.glob("akmw_orig/src/**/*", recursive=True)
print(f"Arquivos do disassembly encontrados: {len(arquivos_akmw)}")

LARGURA = 160
mapa_p1_pad = [(linha[:75] + "P").ljust(LARGURA, "P") for linha in MAPA_MOUNT_ETERNAL]
ALTURA = len(mapa_p1_pad)
MAPA_NUMERICO = [[LEGENDA[ch] for ch in linha] for linha in mapa_p1_pad]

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

def _exportar_mapa_horizontal(nome_base, macro_prefixo, largura, altura, matriz):
    with open(f"src/{nome_base}.h", "w") as fh:
        fh.write(f"#ifndef {macro_prefixo}_H\n#define {macro_prefixo}_H\n\n#include <genesis.h>\n\n")
        fh.write(f"#define {macro_prefixo}_LARGURA {largura}\n")
        fh.write(f"#define {macro_prefixo}_ALTURA  {altura}\n\n")
        fh.write(f"extern const u8 {macro_prefixo}_INICIAL[{macro_prefixo}_ALTURA][{macro_prefixo}_LARGURA];\n\n#endif\n")

    with open(f"src/{nome_base}.c", "w") as fc:
        fc.write(f'#include "{nome_base}.h"\n\n')
        fc.write(f"const u8 {macro_prefixo}_INICIAL[{macro_prefixo}_ALTURA][{macro_prefixo}_LARGURA] = {{\n")
        for linha in matriz:
            fc.write("    {" + ",".join(str(x) for x in linha) + "},\n")
        fc.write("};\n")

_exportar_mapa_horizontal("mapa_parte2", "MAPA_PARTE2", LARGURA_P2, ALTURA_P2, gerar_matriz_parte2())
_exportar_mapa_horizontal("mapa_fase2_p1", "MAPA_FASE2_P1", LARGURA_F2_P1, ALTURA_F2_P1, gerar_matriz_fase2_p1())

print("Mapas e graficos gerados com sucesso!")
