import os
from PIL import Image

os.makedirs("res", exist_ok=True)

print("==========================================")
print("LISTA DE ARQUIVOS EM akmw_ref/src:")
print("==========================================")

if os.path.exists("akmw_ref/src"):
    for root, dirs, files in os.walk("akmw_ref/src"):
        for f in sorted(files):
            caminho = os.path.join(root, f)
            tamanho = os.path.getsize(caminho)
            print(f"{caminho} ({tamanho} bytes)")
else:
    print("Pasta akmw_ref/src nao encontrada!")

print("==========================================")

# Garante que res/title_screen.png exista para o SGDK não dar erro de compilação
if not os.path.exists("res/title_screen.png"):
    img = Image.new("P", (320, 224), 0)
    img.putpalette([0, 85, 255] + [0] * 765)
    img.save("res/title_screen.png")
