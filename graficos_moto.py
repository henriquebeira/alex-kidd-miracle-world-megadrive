"""Extrai o icone da moto Sukopako do jogo original.

Fonte no projeto: res/items_orig.png
  - folha "PAUSE, SHOP N ITEMS SEGA MS", 256x784
  - o icone da moto esta na grade de itens, segunda linha,
    coluna 7 (0 = abobora, 1 = Alex, 2/3 = saco de dinheiro,
    4 = onigiri, 5 = hamburguer, 6 = peticopter, 7 = moto,
    8 = barco)
  - celula exata: x=156, y=610, 16x16
  - fundo da celula: (83, 79, 113), vira transparente (indice 0)

Nao ha ROM .sms no repo. A "extracao da ROM" do projeto e
na verdade a partir das folhas PNG em res/, igual a
graficos_alex.py (res/alex_sheet_orig.png) e
graficos_tiles.py (res/tiles_orig.png).

O sprite grande do Alex pilotando a moto nao esta em
nenhuma folha em res/. So o icone 16x16 do shop.

Uso:
    python graficos_moto.py
Saida:
    res/moto_sukopako.png  (16x16, paleta PALETA_FASE1)
"""
import os
from PIL import Image
from graficos_paletas import PALETA_FASE1, mapear_para_paleta

# Celula do icone da moto em res/items_orig.png
MOTO_BOX = (156, 610, 172, 626)
COR_FUNDO_CELULA = (83, 79, 113)


def preparar_moto_sukopako():
    if not os.path.exists("res/items_orig.png"):
        return None
    folha = Image.open("res/items_orig.png").convert("RGB")
    tile_rgb = folha.crop(MOTO_BOX)

    # O mapeador do projeto usa a cor do indice transparente
    # como referencia. Aqui o fundo da celula vira indice 0.
    # Troca o fundo roxo pelo azul do indice 0 da paleta,
    # para o mapeador tratar como transparente.
    px = tile_rgb.load()
    for y in range(16):
        for x in range(16):
            r, g, b = px[x, y]
            if abs(r - COR_FUNDO_CELULA[0]) < 15 and abs(g - COR_FUNDO_CELULA[1]) < 15 and abs(b - COR_FUNDO_CELULA[2]) < 15:
                px[x, y] = PALETA_FASE1[0]

    tile_p = mapear_para_paleta(tile_rgb, PALETA_FASE1, indice_transparente=0)
    tile_p.save("res/moto_sukopako.png")
    return "res/moto_sukopako.png"


if __name__ == "__main__":
    os.makedirs("res", exist_ok=True)
    saida = preparar_moto_sukopako()
    print(saida if saida else "res/items_orig.png nao encontrado")
