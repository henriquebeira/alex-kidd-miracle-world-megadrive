import os
from collections import deque
from PIL import Image

def preparar_tela_titulo():
    if not os.path.exists("res/title_orig.png"):
        return
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")

def preparar_sprites_alex():
    if not os.path.exists("res/alex_sheet_orig.png"):
        return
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

    limite_y = min(155, H)
    visitado = [[False] * W for _ in range(limite_y)]
    objetos = []

    for y in range(limite_y):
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
                            if 0 <= nx < W and 0 <= ny < limite_y and not visitado[ny][nx]:
                                if not eh_fundo(px[nx, ny]):
                                    visitado[ny][nx] = True
                                    fila.append((nx, ny))

                if (max_x - min_x + 1) >= 8 and (max_y - min_y + 1) >= 8:
                    objetos.append({
                        "box": (min_x, min_y, max_x, max_y),
                        "pixels": pixels_obj,
                        "cy": (min_y + max_y) // 2
                    })

    f1 = sorted([o for o in objetos if o["cy"] < 26], key=lambda o: o["box"][0])
    f2 = sorted([o for o in objetos if 26 <= o["cy"] < 55], key=lambda o: o["box"][0])
    f5 = sorted([o for o in objetos if 114 <= o["cy"] < 148], key=lambda o: o["box"][0])

    def montar_quadro_32x32(obj, alinhar_esquerda=False, delta_y=0):
        bloco = Image.new("RGB", (32, 32), cor_fundo)
        if not obj:
            return bloco
        min_x, min_y, max_x, max_y = obj["box"]
        rw = max_x - min_x + 1
        rh = max_y - min_y + 1

        # Se o sprite exceder 32px de largura (ex.: 33px), ajusta para caber inteiro sem cortar a ponta
        if rw > 32:
            temp = Image.new("RGB", (rw, 32), cor_fundo)
            off_y = max(0, min(32 - rh, (32 - rh) + delta_y))
            tpx = temp.load()
            for ox, oy, rgb in obj["pixels"]:
                tx = ox - min_x
                ty = off_y + (oy - min_y)
                if 0 <= tx < rw and 0 <= ty < 32:
                    tpx[tx, ty] = rgb
            return temp.resize((32, 32), Image.NEAREST)

        if alinhar_esquerda:
            off_x = 0 if rw >= 30 else 2
        else:
            off_x = max(0, (32 - rw) // 2)
        off_y = max(0, min(32 - rh, (32 - rh) + delta_y))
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
    q_socando  = montar_quadro_32x32(f2[1] if len(f2) > 1 else None, alinhar_esquerda=True)
    q_pulando  = montar_quadro_32x32(f2[2] if len(f2) > 2 else None)
    q_agachado = montar_quadro_32x32(f2[3] if len(f2) > 3 else (f2[2] if len(f2) > 2 else None))

    if len(f5) >= 3:
        q_nadando1  = montar_quadro_32x32(f5[0], alinhar_esquerda=False, delta_y=0)
        q_nadando2  = montar_quadro_32x32(f5[1], alinhar_esquerda=False, delta_y=0)
        q_soco_nado = montar_quadro_32x32(f5[2], alinhar_esquerda=True, delta_y=0)
    elif len(f5) == 2:
        q_nadando1  = montar_quadro_32x32(f5[0], alinhar_esquerda=False, delta_y=0)
        q_nadando2  = montar_quadro_32x32(f5[0], alinhar_esquerda=False, delta_y=-1)
        q_soco_nado = montar_quadro_32x32(f5[1], alinhar_esquerda=True, delta_y=0)
    elif len(f5) == 1:
        q_nadando1  = montar_quadro_32x32(f5[0], alinhar_esquerda=False, delta_y=0)
        q_nadando2  = montar_quadro_32x32(f5[0], alinhar_esquerda=False, delta_y=-1)
        q_soco_nado = q_socando.copy()
    else:
        q_nadando1  = q_pulando.copy()
        q_nadando2  = q_pulando.copy()
        q_soco_nado = q_socando.copy()

    tira_rgb = Image.new("RGB", (192, 64), cor_fundo)
    linha0 = [q_parado, q_passo1, q_passo2, q_passo3, q_pulando, q_socando]
    linha1 = [q_nadando1, q_nadando2, q_soco_nado, q_agachado, q_nadando1, q_nadando2]

    for i, q in enumerate(linha0):
        tira_rgb.paste(q, (i * 32, 0))
    for i, q in enumerate(linha1):
        tira_rgb.paste(q, (i * 32, 32))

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
        for y in range(64):
            for x in range(192):
                if qpx[x, y] == idx_fundo:
                    qpx[x, y] = 0
                elif qpx[x, y] == 0:
                    qpx[x, y] = idx_fundo

    tira_quant.save("res/alex_sprite.png")
