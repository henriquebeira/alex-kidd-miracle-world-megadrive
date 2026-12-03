import os
import re
from PIL import Image

os.makedirs("res", exist_ok=True)

# Procura onde 'titleScreenTiles' é definido em todos os arquivos .asm/.inc
for root, _, files in os.walk("akmw_ref/src"):
    for f in files:
        if f.endswith(".asm") or f.endswith(".inc"):
            caminho = os.path.join(root, f)
            with open(caminho, "r", encoding="utf-8", errors="ignore") as arq:
                linhas = arq.readlines()
            for idx, linha in enumerate(linhas):
                if "titleScreen" in linha or "logoTop" in linha:
                    print(f"[{caminho}:{idx+1}] {linha.strip()}")
                    # Mostra as 5 linhas seguintes para vermos o .incbin exato
                    for sub in linhas[idx+1 : idx+6]:
                        print("    ", sub.strip())

# Mantém uma imagem válida para o build não falhar enquanto pegamos o nome exato
img = Image.new("P", (320, 224), 0)
img.putpalette([255, 255, 170] + [0] * 765)
img.save("res/title_screen.png")
