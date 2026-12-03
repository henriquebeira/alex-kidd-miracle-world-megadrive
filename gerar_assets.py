import os
import re
import struct
from PIL import Image

os.makedirs("res", exist_ok=True)

def encontrar_dados_rotulo(pasta_src, nome_rotulo):
    """Procura um rótulo nos arquivos .asm/.inc e extrai os bytes (.db / .dw / .incbin)."""
    padrao = re.compile(rf"^\s*{re.escape(nome_rotulo)}\s*:", re.MULTILINE)
    for root, _, files in os.walk(pasta_src):
        for f in files:
            if not (f.endswith(".asm") or f.endswith(".inc")):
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
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*:", linha_limpa):
                    break
                if linha_limpa.startswith(".incbin"):
                    arq_bin = linha_limpa.split('"')[1]
                    for base in [os.path.dirname(caminho), pasta_src, os.path.join(pasta_src, "data"), os.path.join(pasta_src, "graphics")]:
                        cand = os.path.join(base, arq_bin)
                        if os.path.exists(cand):
                            with open(cand, "rb") as fb:
                                dados.extend(fb.read())
                            break
                elif linha_limpa.startswith(".db") or linha_limpa.startswith(".byte"):
                    resto = linha_limpa.split(None, 1)[1]
                    itens = re.split(r"[\s,]+", resto.strip())
                    for it in itens:
                        if not it:
                            continue
                        if it.startswith("$"):
                            dados.append(int(it[1:], 16))
                        elif it.startswith("0x"):
                            dados.append(int(it, 16))
                        elif it.isdigit():
                            dados.append(int(it))
                elif linha_limpa.startswith(".dw") or linha_limpa.startswith(".word"):
                    resto = linha_limpa.split(None, 1)[1]
                    itens = re.split(r"[\s,]+", resto.strip())
                    for it in itens:
                        if not it:
                            continue
                        val = int(it[1:], 16) if it.startswith("$") else (int(it, 16) if it.startswith("0x") else int(it))
                        dados.extend(struct.pack("<H", val))
            if dados:
                print(f"Encontrado {nome_rotulo}: {len(dados)} bytes em {caminho}")
                return bytes(dados)
    return b""

def descomprimir_ps_rle_exato(dados):
    """
    Exata tradução linha por linha de decompressTilesToVram.asm:
    b = 4 bitplanes. Em cada bitplane, lê byte de controle:
    - se == $00, termina o bitplane
    - bit 7 == 1: repete o próximo byte (ctrl & $7F) vezes na VRAM pulando de 4 em 4 bytes
    - bit 7 == 0: copia (ctrl & $7F) bytes literais na VRAM pulando de 4 em 4 bytes
    """
    pos = 0
    saida = bytearray(0x4000)
    max_dest = 0

    for plano in range(4):
        dest = plano
        while pos < len(dados):
            ctrl = dados[pos]
            pos += 1
            if ctrl == 0:
                break
            qtd = ctrl & 0x7F
            if ctrl & 0x80:
                val = dados[pos]
                pos += 1
                for _ in range(qtd):
                    if dest < len(saida):
                        saida[dest] = val
                    dest += 4
            else:
                for _ in range(qtd):
                    if pos < len(dados) and dest < len(saida):
                        saida[dest] = dados[pos]
                    pos += 1
                    dest += 4
        if dest > max_dest:
            max_dest = dest

    return bytes(saida[:max_dest])

def converter_paleta_sms(bytes_pal):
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

with open(os.path.join(src_dir, "data", "titleScreen.bin"), "rb") as f:
    tiles_comp = f.read()

logo_top = encontrar_dados_rotulo(src_dir, "logoTopNametable")
logo_bot = encontrar_dados_rotulo(src_dir, "logoBottomNametable")
pal_bytes = encontrar_dados_rotulo(src_dir, "titleScreenPalette")

# Monta VRAM exatamente como o jogo:
# Tile $20 (espaço vazio) = zeros; titleScreenTiles carregado em $4020 (tile 1 -> offset 0x0020)
vram = bytearray(0x4000)
tiles_desc = descomprimir_ps_rle_exato(tiles_comp)
vram[0x0020 : 0x0020 + len(tiles_desc)] = tiles_desc

paleta_rgb = converter_paleta_sms(pal_bytes) if pal_bytes else [(255, 255, 170)] + [(0, 0, 0)] * 15
pal_plana = [c for cor in paleta_rgb for c in cor] + [0] * (768 - len(paleta_rgb) * 3)

img = Image.new("P", (320, 224), 0)
img.putpalette(pal_plana)
pixels = img.load()

margem_x = (320 - 256) // 2  # 32 px
margem_y = (224 - 192) // 2  # 16 px

def desenhar_bloco(nametable_bytes, vram_dest, linhas, cols):
    offset_nt = (vram_dest - 0x7800) // 2
    start_row = offset_nt // 32
    start_col = offset_nt % 32
    esperado = linhas * cols * 2
    # Garante leitura exata dos bytes sem cabeçalho extra
    inicio = len(nametable_bytes) - esperado if len(nametable_bytes) > esperado else 0

    for r in range(linhas):
        for c in range(cols):
            idx = inicio + (r * cols + c) * 2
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

# Dimensões exatas do update.asm:
# logoTopNametable -> $788E, ld bc, $061C (6 linhas x 28 colunas!)
# logoBottomNametable -> $79D0, ld bc, $071A (7 linhas x 26 colunas!)
if logo_top:
    desenhar_bloco(logo_top, 0x788E, 6, 28)
if logo_bot:
    desenhar_bloco(logo_bot, 0x79D0, 7, 26)

img.save("res/title_screen.png")
print("Tela de titulo gerada com 6x28 e 7x26!")
