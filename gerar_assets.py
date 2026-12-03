import os
import re
import struct
from PIL import Image

os.makedirs("res", exist_ok=True)

def encontrar_dados_rotulo(pasta_src, nome_rotulo):
    """Procura um rótulo nos arquivos .asm e extrai os bytes (.db / .dw / .incbin)."""
    padrao = re.compile(rf"^{re.escape(nome_rotulo)}\s*:", re.MULTILINE)
    for root, _, files in os.walk(pasta_src):
        for f in files:
            if not f.endswith(".asm"):
                continue
            caminho = os.path.join(root, f)
            with open(caminho, "r", encoding="utf-8", errors="ignore") as arq:
                texto = arq.read()
            m = padrao.search(texto)
            if not m:
                continue

            dados = bytearray()
            linhas = texto[m.end():].splitlines()
            for linha in linhas:
                linha_limpa = linha.split(";")[0].strip()
                if not linha_limpa:
                    continue
                # Para ao encontrar o próximo rótulo global
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*:", linha_limpa):
                    break
                if linha_limpa.startswith(".incbin"):
                    arq_bin = linha_limpa.split('"')[1]
                    # Procura o .bin relativo a src/ ou ao arquivo atual
                    for base in [os.path.dirname(caminho), pasta_src, os.path.join(pasta_src, "data"), os.path.join(pasta_src, "graphics")]:
                        cand = os.path.join(base, arq_bin)
                        if os.path.exists(cand):
                            with open(cand, "rb") as fb:
                                dados.extend(fb.read())
                            break
                elif linha_limpa.startswith(".db") or linha_limpa.startswith(".byte"):
                    itens = linha_limpa.split(None, 1)[1].split(",")
                    for it in itens:
                        it = it.strip()
                        if it.startswith("$"):
                            dados.append(int(it[1:], 16))
                        elif it.startswith("0x"):
                            dados.append(int(it, 16))
                        elif it.isdigit():
                            dados.append(int(it))
                elif linha_limpa.startswith(".dw") or linha_limpa.startswith(".word"):
                    itens = linha_limpa.split(None, 1)[1].split(",")
                    for it in itens:
                        it = it.strip()
                        val = int(it[1:], 16) if it.startswith("$") else (int(it, 16) if it.startswith("0x") else int(it))
                        dados.extend(struct.pack("<H", val))
            if dados:
                print(f"Encontrado {nome_rotulo}: {len(dados)} bytes em {caminho}")
                return bytes(dados)
    print(f"Aviso: Rotulo {nome_rotulo} nao encontrado!")
    return b""

def descomprimir_ps_rle(dados):
    """Descomprime tiles no formato Phantasy Star RLE (4 bitplanes)."""
    pos = 0
    planos = [[], [], [], []]
    for p in range(4):
        while pos < len(dados):
            ctrl = dados[pos]
            pos += 1
            if ctrl == 0:
                break
            qtd = ctrl & 0x7F
            if ctrl & 0x80:
                val = dados[pos]
                pos += 1
                planos[p].extend([val] * qtd)
            else:
                planos[p].extend(dados[pos : pos + qtd])
                pos += qtd

    qtd_tiles = len(planos[0]) // 8
    saida = bytearray(qtd_tiles * 32)
    for t in range(qtd_tiles):
        for y in range(8):
            idx_p = t * 8 + y
            idx_s = t * 32 + y * 4
            for b in range(4):
                if idx_p < len(planos[b]):
                    saida[idx_s + b] = planos[b][idx_p]
    return bytes(saida)

def converter_paleta_sms(bytes_pal):
    """Converte cores 6-bit RGB (--BBGGRR) do Master System para RGB 24-bit."""
    cores = []
    for b in bytes_pal[:16]:
        r = ((b >> 0) & 3) * 85
        g = ((b >> 2) & 3) * 85
        bl = ((b >> 4) & 3) * 85
        cores.append((r, g, bl))
    while len(cores) < 16:
        cores.append((0, 0, 0))
    return cores

def decodificar_tile(vram_bytes, tile_idx):
    matriz = [[0]*8 for _ in range(8)]
    base = tile_idx * 32
    if base < 0 or base + 32 > len(vram_bytes):
        return matriz
    for y in range(8):
        b0, b1, b2, b3 = vram_bytes[base + y*4 : base + y*4 + 4]
        for x in range(8):
            bit = 7 - x
            matriz[y][x] = (
                ((b0 >> bit) & 1) |
                (((b1 >> bit) & 1) << 1) |
                (((b2 >> bit) & 1) << 2) |
                (((b3 >> bit) & 1) << 3)
            )
    return matriz

src_dir = "akmw_ref/src"
tiles_comp = encontrar_dados_rotulo(src_dir, "titleScreenTiles")
logo_top = encontrar_dados_rotulo(src_dir, "logoTopNametable")
logo_bot = encontrar_dados_rotulo(src_dir, "logoBottomNametable")
pal_bytes = encontrar_dados_rotulo(src_dir, "titleScreenPalette")

# Monta VRAM exatamente como no jogo: tile 0 vazio ($0000), titleScreenTiles a partir do $4020 (tile 1)
vram = bytearray(0x4000)
if tiles_comp:
    tiles_desc = descomprimir_ps_rle(tiles_comp)
    vram[0x0020 : 0x0020 + len(tiles_desc)] = tiles_desc

paleta_rgb = converter_paleta_sms(pal_bytes) if pal_bytes else [(0, 85, 255)] + [(255, 255, 255)] * 15

# Cria tela 320x224 com fundo da cor 0
img = Image.new("P", (320, 224), 0)
pal_plana = [c for cor in paleta_rgb for c in cor] + [0] * (768 - len(paleta_rgb) * 3)
img.putpalette(pal_plana)
pixels = img.load()

margem_x = (320 - 256) // 2  # 32 px
margem_y = (224 - 192) // 2  # 16 px

def desenhar_bloco(nametable_bytes, vram_dest, cols, linhas):
    # Calcula linha e coluna inicial na tela a partir do endereço VRAM ($7800 = base da nametable)
    offset_nt = (vram_dest - 0x7800) // 2
    start_row = offset_nt // 32
    start_col = offset_nt % 32
    for r in range(linhas):
        for c in range(cols):
            idx = (r * cols + c) * 2
            if idx + 2 > len(nametable_bytes):
                return
            entrada = struct.unpack("<H", nametable_bytes[idx : idx + 2])[0]
            tile_id = entrada & 0x01FF
            flip_h = bool(entrada & 0x0200)
            flip_v = bool(entrada & 0x0400)
            tile = decodificar_tile(vram, tile_id)
            for y in range(8):
                py = 7 - y if flip_v else y
                for x in range(8):
                    px = 7 - x if flip_h else x
                    tx = margem_x + (start_col + c) * 8 + x
                    ty = margem_y + (start_row + r) * 8 + y
                    if 0 <= tx < 320 and 0 <= ty < 224:
                        pixels[tx, ty] = tile[py][px]

# Coordenadas exatas tiradas do update.asm:
# logoTopNametable -> $788E (16 cols x 6 rows)
# logoBottomNametable -> $79D0 (26 cols x 7 rows)
if logo_top:
    desenhar_bloco(logo_top, 0x788E, 16, 6)
if logo_bot:
    desenhar_bloco(logo_bot, 0x79D0, 26, 7)

img.save("res/title_screen.png")
print("Tela de titulo original gerada com sucesso!")
