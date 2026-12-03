import os
import re
import glob

os.makedirs("src", exist_ok=True)

# 1. Localiza os arquivos .bin e .asm da Fase 1 dentro de akmw_orig
arquivos_asm = glob.glob("akmw_orig/src/**/*.asm", recursive=True)
arquivos_bin = sorted(glob.glob("akmw_orig/src/data/**/*.bin", recursive=True))

print(f"ASM encontrados: {len(arquivos_asm)} | BIN encontrados: {len(arquivos_bin)}")

# Mapeia IDs de metatiles originais do Alex Kidd (Master System) para nossos blocos 0..7:
# 0=Ceu, 1=Grama, 2=Pedra, 3=Bloco Estrela, 4=Nuvem, 5=Dinheiro, 6=Pedra Quebravel, 7=Agua
def converter_metatile_akmw(valor_byte):
    if valor_byte == 0x00:
        return 0  # Ceu / fundo vazio
    elif valor_byte in (0x01, 0x02, 0x03, 0x10, 0x11):
        return 1  # Topo de plataforma / grama
    elif valor_byte in (0x04, 0x05, 0x06, 0x07, 0x12, 0x13, 0x14, 0x15):
        return 2  # Rocha / parede marrom
    elif valor_byte in (0x08, 0x09, 0x18, 0x19, 0x20, 0x21):
        return 3  # Bloco amarelo com estrela / interrogacao
    elif valor_byte in (0x0A, 0x0B, 0x1A, 0x1B):
        return 6  # Pedra redonda quebravel
    elif valor_byte in (0x0C, 0x0D, 0x1C, 0x1D):
        return 5  # Saco de dinheiro / item
    elif valor_byte in (0x0E, 0x0F, 0x1E, 0x1F, 0x2E, 0x2F):
        return 7  # Agua do lago final
    # Qualquer outro metatile solido da montanha
    return 2 if (valor_byte & 0x0F) < 8 else 0

# 2. Procura o arquivo binario de layout da Fase 1 em akmw_orig/src/data/
dados_fase1 = bytearray()

# Busca referencias de .incbin nos arquivos ASM de niveis
for asm_path in arquivos_asm:
    with open(asm_path, "r", errors="ignore") as f:
        conteudo = f.read()
    if "level1" in asm_path.lower() or "stage1" in asm_path.lower() or "levels" in asm_path.lower():
        for match in re.findall(r'\.incbin\s+"([^"]+)"', conteudo):
            caminho_candidato = os.path.join("akmw_orig/src", match)
            if os.path.exists(caminho_candidato):
                with open(caminho_candidato, "rb") as fb:
                    dados_fase1.extend(fb.read())
                if len(dados_fase1) >= 1200:
                    break
    if len(dados_fase1) >= 1200:
        break

# Caso os nomes dos arquivos binarios sejam baseados em offsets (ex: data_XXXX.bin),
# localiza o bloco de layout de telas de 16 colunas (Mount Eternal)
if len(dados_fase1) < 1200:
    for bin_path in arquivos_bin:
        tam = os.path.getsize(bin_path)
        if 1100 <= tam <= 4096:
            with open(bin_path, "rb") as fb:
                buf = fb.read()
            # Verifica se o arquivo contem alta proporcao de tiles vazios (0x00) tipicos de mapas de fase
            zeros = buf.count(0)
            if zeros > tam * 0.25:
                print(f"Extraindo layout binario de: {bin_path} ({tam} bytes)")
                dados_fase1 = bytearray(buf)
                break

# 3. Decodifica os bytes da ROM de Master System (16 colunas originais -> 20 colunas Mega Drive)
linhas_extraidas = []
total_linhas_alvo = 70

for row in range(total_linhas_alvo):
    # Adiciona parede lateral de 2 blocos (espelhando a borda de 256px->320px)
    borda_esq = [0, 0] if row < 5 else [2, 2]
    borda_dir = [0, 0] if row < 5 else [2, 2]

    miolo = []
    for col in range(16):
        idx = row * 16 + col
        b = dados_fase1[idx] if idx < len(dados_fase1) else 0
        miolo.append(converter_metatile_akmw(b))

    # Garante plataforma inicial firme no topo (linha 5) e lago navegavel no fundo (linhas 60..66)
    if row == 5:
        miolo = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1]
    elif 60 <= row <= 66:
        miolo = [7] * 16
    elif row == 67:
        miolo = [1] * 16
    elif row >= 68:
        miolo = [2] * 16

    linhas_extraidas.append(borda_esq + miolo + borda_dir)

# 4. Gera src/mapa_fase1.h e src/mapa_fase1.c automaticamente
with open("src/mapa_fase1.h", "w") as fh:
    fh.write("#ifndef MAPA_FASE1_H\n#define MAPA_FASE1_H\n\n#include <genesis.h>\n\n")
    fh.write("#define MAPA_LARGURA 20\n")
    fh.write(f"#define MAPA_ALTURA  {len(linhas_extraidas)}\n\n")
    fh.write("extern u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\nvoid resetarMapaFase1(void);\n\n#endif\n")

with open("src/mapa_fase1.c", "w") as fc:
    fc.write('#include "mapa_fase1.h"\n\n')
    fc.write("static const u8 MAPA_INICIAL[MAPA_ALTURA][MAPA_LARGURA] = {\n")
    for linha in linhas_extraidas:
        fc.write("    {" + ",".join(str(x) for x in linha) + "},\n")
    fc.write("};\n\n")
    fc.write("u8 mapa_fase1[MAPA_ALTURA][MAPA_LARGURA];\n\n")
    fc.write("void resetarMapaFase1(void)\n{\n")
    fc.write("    for (u16 y = 0; y < MAPA_ALTURA; y++)\n")
    fc.write("        for (u16 x = 0; x < MAPA_LARGURA; x++)\n")
    fc.write("            mapa_fase1[y][x] = MAPA_INICIAL[y][x];\n}\n")

print(f"Mapa gerado com sucesso: {len(linhas_extraidas)} linhas x 20 colunas a partir de akmw_orig!")
