import os
import glob
import gzip
import wave
import struct
from collections import deque
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

# 1. Descompacta arquivos .vgm que vierem em GZip (.vgz)
for caminho_vgm in glob.glob("res/*.vgm"):
    with open(caminho_vgm, "rb") as f:
        cabecalho = f.read(2)
    if cabecalho == b"\x1f\x8b":
        with gzip.open(caminho_vgm, "rb") as fg:
            dados_descomprimidos = fg.read()
        with open(caminho_vgm, "wb") as fout:
            fout.write(dados_descomprimidos)

# 2. Converte os efeitos sonoros originais para WAV 14000Hz 8-bit Mono em Python puro
def converter_wav_para_xgm2(origem, destino):
    with wave.open(origem, "rb") as wf:
        canais = wf.getnchannels()
        largura = wf.getsampwidth()
        taxa = wf.getframerate()
        raw = wf.readframes(wf.getnframes())

    # Converte as amostras brutas para lista de valores normalizados (-1.0 a 1.0) em mono
    amostras_mono = []
    passo_quadro = canais * largura
    for i in range(0, len(raw), passo_quadro):
        soma = 0.0
        for c in range(canais):
            pos = i + c * largura
            if largura == 1:
                val = (raw[pos] - 128) / 128.0
            elif largura == 2:
                val = struct.unpack("<h", raw[pos:pos+2])[0] / 32768.0
            elif largura == 3:
                b = raw[pos:pos+3] + (b"\xff" if raw[pos+2] & 0x80 else b"\x00")
                val = struct.unpack("<i", b)[0] / 8388608.0
            else:
                val = struct.unpack("<i", raw[pos:pos+4])[0] / 2147483648.0
            soma += val
        amostras_mono.append(soma / canais)

    # Reamostra para 14000 Hz e converte para 8-bit unsigned (0..255, silencio = 128)
    if not amostras_mono:
        saida_bytes = bytes([128] * 1400)
    else:
        nova_qtd = max(1, int(len(amostras_mono) * 14000 / taxa))
        saida = bytearray(nova_qtd)
        for j in range(nova_qtd):
            idx_orig = min(len(amostras_mono) - 1, int(j * taxa / 14000))
            v8 = int(128 + amostras_mono[idx_orig] * 127)
            saida[j] = max(0, min(255, v8))
        saida_bytes = bytes(saida)

    with wave.open(destino, "wb") as wout:
        wout.setnchannels(1)
        wout.setsampwidth(1)
        wout.setframerate(14000)
        wout.writeframes(saida_bytes)

def gerar_wav_silencio(caminho):
    with wave.open(caminho, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)
        wf.setframerate(14000)
        wf.writeframes(bytes([128] * 1400))

for nome_sfx in ["pulo_curto", "pulo_longo", "soco", "quebrar"]:
    arq_orig = f"res/sfx_{nome_sfx}_orig.wav"
    arq_dest = f"res/sfx_{nome_sfx}.wav"
    if os.path.exists(arq_orig):
        converter_wav_para_xgm2(arq_orig, arq_dest)
    else:
        gerar_wav_silencio(arq_dest)

# 3. Converte a Tela de Título original para 320x224 16 cores
if os.path.exists("res/title_orig.png"):
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")

# 4. Extrai os 6 quadros limpos do Alex Kidd (192x32)
if os.path.exists("res/alex_sheet_orig.png"):
    sheet_orig = Image.open("res/alex_sheet_orig.png").convert("RGB")
    w_orig, h_orig = sheet_orig.size
    if w_orig != 168:
        nova_altura = round(h_orig * (168 / w_orig))
        sheet_orig = sheet_orig.resize((168, nova_altura), Image.NEAREST)

    cor_fundo = sheet_orig.getpixel((0, 0))
    px = sheet_orig.load()
    W, H = sheet_orig.size

    def eh_fundo(rgb):
        return (
            abs(rgb[0] - cor_fundo[0]) < 45 and
            abs(rgb[1] - cor_fundo[1]) < 45 and
            abs(rgb[2] - cor_fundo[2]) < 45
        )

    visitado = [[False] * W for _ in range(min(65, H))]
    objetos = []

    for y in range(min(65, H)):
        for x in range(W):
            if not visitado[y][x] and not eh_fundo(px[x, y]):
                fila = deque([(x, y)])
                visitado[y][x] = True
                pixels_obj = []
                min_x, max_x, min_y, max_y = x, x, y, y

                while fila:
                    cx, cy = fila.popleft()
                    pixels_obj.append((cx, cy, px[cx, cy]))
                    if cx < min_x: min_x = cx
                    if cx > max_x: max_x = cx
                    if cy < min_y: min_y = cy
                    if cy > max_y: max_y = cy

                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < min(65, H) and not visitado[ny][nx]:
                                if not eh_fundo(px[nx, ny]):
                                    visitado[ny][nx] = True
                                    fila.append((nx, ny))

                if (max_x - min_x + 1) >= 10 and (max_y - min_y + 1) >= 14:
                    objetos.append({
                        "box": (min_x, min_y, max_x, max_y),
                        "pixels": pixels_obj,
                        "cy": (min_y + max_y) // 2
                    })

    f1 = sorted([o for o in objetos if o["cy"] < 26], key=lambda o: o["box"][0])
    f2 = sorted([o for o in objetos if 26 <= o["cy"] < 55], key=lambda o: o["box"][0])

    def montar_quadro_32x32(obj, alinhar_esquerda=False):
        bloco = Image.new("RGB", (32, 32), cor_fundo)
        if not obj:
            return bloco
        min_x, min_y, max_x, max_y = obj["box"]
        rw = max_x - min_x + 1
        rh = max_y - min_y + 1
        off_x = 4 if alinhar_esquerda else max(0, (32 - rw) // 2)
        off_y = max(0, 32 - rh)
        bpx = bloco.load()
        for ox, oy, rgb in obj["pixels"]:
            tx = off_x + (ox - min_x)
            ty = off_y + (oy - min_y)
            if 0 <= tx < 32 and 0 <= ty < 32:
                bpx[tx, ty] = rgb
        return bloco

    q_parado   = montar_quadro_32x32(f1[3] if len(f1) > 3 else (f1[0] if f1 else None))
    q_passo1   = montar_quadro_32x32(f1[0] if len(f1) > 0 else None)
    q_passo2   = montar_quadro_32x32(f1[1] if len(f1) > 1 else None)
    q_passo3   = montar_quadro_32x32(f1[2] if len(f1) > 2 else None)
    q_pulando  = montar_quadro_32x32(f2[2] if len(f2) > 2 else None)
    q_socando  = montar_quadro_32x32(f2[1] if len(f2) > 1 else None, alinhar_esquerda=True)

    tira_rgb = Image.new("RGB", (192, 32), cor_fundo)
    for i, q in enumerate([q_parado, q_passo1, q_passo2, q_passo3, q_pulando, q_socando]):
        tira_rgb.paste(q, (i * 32, 0))

    tira_quant = tira_rgb.quantize(colors=16, method=Image.Quantize.FASTOCTREE)
    idx_fundo = tira_quant.getpixel((0, 0))
    if idx_fundo != 0:
        pal = tira_quant.getpalette()
        c0 = pal[0:3]
        cf = pal[idx_fundo*3 : idx_fundo*3 + 3]
        pal[0:3] = cf
        pal[idx_fundo*3 : idx_fundo*3 + 3] = c0
        tira_quant.putpalette(pal)
        qpx = tira_quant.load()
        for y in range(32):
            for x in range(192):
                if qpx[x, y] == idx_fundo:
                    qpx[x, y] = 0
                elif qpx[x, y] == 0:
                    qpx[x, y] = idx_fundo

    tira_quant.save("res/alex_sprite.png")

# 5. Cria o tileset vertical da Fase 1 (16x96)
PALETA_FASE1 = [
    (0, 0, 255),      # 0: Azul céu
    (0, 0, 0),        # 1: Preto
    (0, 170, 0),      # 2: Verde grama escuro
    (85, 255, 85),    # 3: Verde grama brilho
    (170, 85, 0),     # 4: Marrom pedra
    (85, 0, 0),       # 5: Marrom escuro sombra
    (255, 170, 85),   # 6: Bege brilho pedra
    (255, 255, 0),    # 7: Amarelo bloco estrela / moeda
    (255, 170, 0),    # 8: Laranja sombra
    (255, 255, 255),  # 9: Branco nuvem
    (170, 170, 255),  # 10: Azul claro sombra nuvem
] + [(0, 0, 0)] * 5

pal_f1 = [c for cor in PALETA_FASE1 for c in cor] + [0] * (768 - len(PALETA_FASE1) * 3)
tiles_f1 = Image.new("P", (16, 96), 0)
tiles_f1.putpalette(pal_f1)
d = ImageDraw.Draw(tiles_f1)

d.rectangle([0, 16, 15, 31], fill=4)
d.rectangle([0, 16, 15, 22], fill=2)
d.rectangle([1, 17, 6, 19], fill=3)
d.rectangle([9, 17, 14, 19], fill=3)
d.line([0, 16, 15, 16], fill=1)
d.line([0, 23, 3, 23], fill=1)
d.line([4, 24, 8, 24], fill=1)
d.line([9, 23, 15, 23], fill=1)

d.rectangle([0, 32, 15, 47], fill=5)
d.rounded_rectangle([1, 33, 8, 39], radius=2, fill=4, outline=1)
d.point((3, 34), fill=6)
d.rounded_rectangle([9, 33, 14, 40], radius=2, fill=4, outline=1)
d.point((11, 34), fill=6)
d.rounded_rectangle([1, 40, 6, 46], radius=2, fill=4, outline=1)
d.point((3, 41), fill=6)
d.rounded_rectangle([7, 41, 14, 46], radius=2, fill=4, outline=1)
d.point((9, 42), fill=6)

d.rectangle([0, 48, 15, 63], fill=7, outline=1)
d.line([1, 62, 14, 62], fill=8)
d.line([14, 49, 14, 62], fill=8)
estrela_pts = [(7, 51), (9, 54), (12, 54), (10, 57), (11, 60), (7, 58), (3, 60), (4, 57), (2, 54), (5, 54)]
d.polygon(estrela_pts, fill=8, outline=1)

d.ellipse([2, 68, 9, 75], fill=9)
d.ellipse([6, 66, 13, 75], fill=9)
d.ellipse([1, 70, 14, 77], fill=9)
d.line([2, 77, 13, 77], fill=10)

d.ellipse([3, 84, 12, 94], fill=7, outline=1)
d.polygon([(5, 81), (10, 81), (8, 84), (7, 84)], fill=8, outline=1)
d.line([7, 87, 8, 91], fill=1)

tiles_f1.save("res/tiles_fase1.png")
