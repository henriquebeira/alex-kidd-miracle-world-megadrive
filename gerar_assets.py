import os
import glob
import struct
from PIL import Image

os.makedirs("res", exist_ok=True)

# Lista todos os arquivos de gráficos e dados no log para sabermos o nome exato
print("=== ARQUIVOS EM akmw_ref/src ===")
for root, dirs, files in os.walk("akmw_ref/src"):
    for f in sorted(files):
        print(os.path.join(root, f))
