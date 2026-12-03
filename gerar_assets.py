import os
from PIL import Image

os.makedirs("res", exist_ok=True)

arquivos_para_ler = [
    "akmw_ref/src/engine/states/title/update.asm",
    "akmw_ref/src/engine/states/title/loadSprites.asm",
    "akmw_ref/src/engine/decompressNametable.asm",
    "akmw_ref/src/engine/decompressTilesToVram.asm",
]

for arq in arquivos_para_ler:
    print(f"\n================ {arq} ================")
    if os.path.exists(arq):
        with open(arq, "r", encoding="utf-8", errors="ignore") as f:
            print(f.read())

# Mantém imagem azul válida para o SGDK compilar sem erro enquanto lemos as rotinas
if not os.path.exists("res/title_screen.png"):
    img = Image.new("P", (320, 224), 0)
    img.putpalette([0, 85, 255] + [0] * 765)
    img.save("res/title_screen.png")
