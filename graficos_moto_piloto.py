"""Gera res/moto_piloto.png: Alex pilotando a Sukopako Motorcycle.

Sprite novo, desenhado a partir dos assets do projeto (nao e o sprite
original do SMS, que nao esta em nenhuma folha do repo):
- Alex: quadro parado extraido de res/alex_sheet_orig.png, com a mesma
  deteccao por componentes conexos de graficos_alex.py.
- Moto: desenhada com as cores do icone original em
  res/items_orig.png (vermelho 255,0,0, azul 0,0,255, preto e branco).

Saida: 48x32, 1 quadro, paleta de 16 cores com fundo no indice 0
(transparente), no mesmo padrao de res/alex_sprite.png.
Uso: python graficos_moto_piloto.py
"""
import os
from collections import deque
from PIL import Image, ImageDraw

LARGURA = 48
ALTURA = 32

VERMELHO = (224, 0, 0)
AZUL = (0, 80, 184)
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
AMARELO = (252, 220, 0)


def _extrair_alex_parado():
    """Retorna uma imagem RGB do Alex parado, ou None."""
    if not os.path.exists("res/alex_sheet_orig.png"):
        return None
    sheet = Image.open("res/alex_sheet_orig.png").convert("RGB")
    w, h = sheet.size
    if w != 168:
        sheet = sheet.resize((168, round(h * (168 / w))), Image.NEAREST)
    cor_fundo = sheet.getpixel((0, 0))
    px = sheet.load()
    W, H = sheet.size

    def eh_fundo(rgb):
        return (abs(rgb[0] - cor_fundo[0]) < 45 and
                abs(rgb[1] - cor_fundo[1]) < 45 and
                abs(rgb[2] - cor_fundo[2]) < 45)

    limite_y = min(155, H)
    visitado = [[False] * W for _ in range(limite_y)]
    objetos = []
    for y in range(limite_y):
        for x in range(W):
            if not visitado[y][x] and not eh_fundo(px[x, y]):
                fila = deque([(x, y)])
                visitado[y][x] = True
                pixels = []
                min_x, max_x, min_y, max_y = x, x, y, y
                while fila:
                    cx, cy = fila.popleft()
                    pixels.append((cx, cy, px[cx, cy]))
                    min_x, max_x = min(min_x, cx), max(max_x, cx)
                    min_y, max_y = min(min_y, cy), max(max_y, cy)
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < limite_y and not visitado[ny][nx]:
                                if not eh_fundo(px[nx, ny]):
                                    visitado[ny][nx] = True
                                    fila.append((nx, ny))
                if (max_x - min_x + 1) >= 8 and (max_y - min_y + 1) >= 8:
                    objetos.append({"box": (min_x, min_y, max_x, max_y),
                                    "pixels": pixels,
                                    "cy": (min_y + max_y) // 2})
    f1 = sorted([o for o in objetos if o["cy"] < 26], key=lambda o: o["box"][0])
    if not f1:
        return None
    obj = f1[3] if len(f1) > 3 else f1[0]
    min_x, min_y, max_x, max_y = obj["box"]
    rw, rh = max_x - min_x + 1, max_y - min_y + 1
    img = Image.new("RGB", (rw, rh), cor_fundo)
    ipx = img.load()
    for ox, oy, rgb in obj["pixels"]:
        ipx[ox - min_x, oy - min_y] = rgb
    return img, cor_fundo


def _desenhar_moto(d, fundo):
    """Desenha a moto de lado, rodas em (10,25) e (38,25), raio 6."""
    # Rodas: aro preto, pneu azul, cubo branco
    for cx in (10, 38):
        d.ellipse([cx - 6, 19, cx + 6, 31], fill=PRETO)
        d.ellipse([cx - 5, 20, cx + 5, 30], fill=AZUL)
        d.ellipse([cx - 2, 23, cx + 2, 27], fill=BRANCO)
    # Corpo vermelho: tanque + banco + para-lama
    d.polygon([(12, 20), (36, 20), (34, 15), (16, 15)], fill=VERMELHO, outline=PRETO)
    d.rectangle([28, 13, 40, 16], fill=VERMELHO, outline=PRETO)
    # Guidao
    d.line([36, 15, 42, 10], fill=PRETO, width=2)
    d.line([42, 10, 44, 10], fill=PRETO, width=2)
    # Garfo dianteiro e raios
    d.line([38, 19, 42, 13], fill=PRETO, width=2)
    d.line([10, 19, 10, 31], fill=BRANCO, width=1)
    d.line([38, 19, 38, 31], fill=BRANCO, width=1)


def preparar_moto_piloto():
    if not os.path.exists("res/alex_sheet_orig.png"):
        return None
    res = _extrair_alex_parado()
    if res is None:
        return None
    alex, cor_fundo = res

    quadro = Image.new("RGB", (LARGURA, ALTURA), cor_fundo)
    d = ImageDraw.Draw(quadro)
    _desenhar_moto(d, cor_fundo)

    # Alex sentado na moto: reduzido para caber acima do banco (y=0..19),
    # centralizado sobre a moto, pernas sobre o corpo vermelho.
    alex_p = alex.resize((16, 20), Image.NEAREST)
    # Recorta o fundo do Alex: cola pixel a pixel, ignorando o fundo.
    apx = alex_p.load()
    qpx = quadro.load()
    for y in range(20):
        for x in range(16):
            rgb = apx[x, y]
            if abs(rgb[0] - cor_fundo[0]) >= 45 or abs(rgb[1] - cor_fundo[1]) >= 45 or abs(rgb[2] - cor_fundo[2]) >= 45:
                qpx[16 + x, y] = rgb

    # Quantiza para 16 cores, com o fundo no indice 0 (transparente).
    quant = quadro.quantize(colors=16, method=Image.Quantize.FASTOCTREE)
    idx_fundo = quant.getpixel((0, 0))
    if idx_fundo != 0:
        pal = quant.getpalette()
        c0 = pal[0:3]
        cf = pal[idx_fundo * 3: idx_fundo * 3 + 3]
        pal[0:3] = cf
        pal[idx_fundo * 3: idx_fundo * 3 + 3] = c0
        quant.putpalette(pal)
        qpx = quant.load()
        for y in range(ALTURA):
            for x in range(LARGURA):
                if qpx[x, y] == idx_fundo:
                    qpx[x, y] = 0
                elif qpx[x, y] == 0:
                    qpx[x, y] = idx_fundo

    os.makedirs("res", exist_ok=True)
    quant.save("res/moto_piloto.png")
    return "res/moto_piloto.png"


if __name__ == "__main__":
    print(preparar_moto_piloto() or "res/alex_sheet_orig.png nao encontrado")
