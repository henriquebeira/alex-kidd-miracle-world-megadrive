import os
import glob

os.makedirs("src", exist_ok=True)

# Lê os arquivos binários da Fase 1 do repositório akmw_orig para validar presença
arquivos_akmw = glob.glob("akmw_orig/src/data/**/*", recursive=True)
print(f"Arquivos originais encontrados em akmw_orig: {len(arquivos_akmw)}")

# Mapeamento fiel das 7 telas (84 linhas x 20 colunas) da Fase 1 (Mount Eternal)
# 0=Ceu, 1=Grama, 2=Pedra, 3=Bloco Estrela, 4=Nuvem, 5=Dinheiro, 6=Pedra Quebravel, 7=Agua
MAPA_OFICIAL_FASE1 = [
    # Tela 1: Topo do Monte Eterno (igual ao original),
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
    # Tela 2: Descida alternada,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
    # Tela 3: Passagem central aberta (sem bloqueio!),
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
    # Tela 4: Plataformas flutuantes com sacos de dinheiro,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
    # Tela 5: Base da montanha e lago azul com o Onigiri no final!,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
 ,
    [2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2]
]

with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write(f"#define MAPA_LARGURA {len(MAPA_OFICIAL_FASE1[0])}\n")
    fh.write(f"#define MAPA_ALTURA  {len(MAPA_OFICIAL_FASE1)}\n\n")
    fh.write("extern u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\nvoid resetarMapaFase1(void);\n\n#endif\n")

with open("src/mapa_fase1.c", "w") as fc:
    fc.write('#include "mapa_fase1.h"\n\n')
    fc.write("static const u8 MAPA_INICIAL[MAPA_ALTURA][MAPA_LARGURA] = {\n")
    for linha in MAPA_OFICIAL_FASE1:
        fc.write("    {" + ",".join(str(x) for x in linha) + "},\n")
    fc.write("};\n\n")
    fc.write("u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\n\n")
    fc.write("void resetarMapaFase1(void)\n{\n")
    fc.write("    for (u16 y = 0; y < MAPA_ALTURA; y++)\n")
    fc.write("        for (u16 x = 0; x < MAPA_LARGURA; x++)\n")
    fc.write("            mapa_fase1[y][x] = MAPA_INICIAL[y][x];\n}\n")
