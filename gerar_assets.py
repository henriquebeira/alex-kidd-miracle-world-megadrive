import os
from PIL import Image, ImageDraw

os.makedirs("res", exist_ok=True)

if os.path.exists("res/title_orig.png"):
    # Carrega a imagem original (256x192 ou qualquer tamanho) e ajusta para 256x192 pixel-perfect
    orig = Image.open("res/title_orig.png").convert("RGB").resize((256, 192), Image.NEAREST)
    
    # Reduz para 16 cores indexadas (obrigatório para o SGDK)
    quant = orig.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    
    # Usa a cor do canto superior esquerdo (fundo amarelo-claro) como cor 0
    fundo_idx = quant.getpixel((0, 0))
    final = Image.new("P", (320, 224), fundo_idx)
    final.putpalette(quant.getpalette())
    final.paste(quant, (32, 16))
    final.save("res/title_screen.png")
    print("Tela de titulo original convertida para SGDK com sucesso!")
else:
    # Tela limpa enquanto res/title_orig.png não for enviado
    img = Image.new("P", (320, 224), 0)
    img.putpalette([255, 255, 170, 0, 0, 0, 255, 0, 0, 255, 255, 255] + [0] * 756)
    draw = ImageDraw.Draw(img)
    draw.text((85, 95), "ALEX KIDD IN MIRACLE WORLD", fill=2)
    draw.text((115, 125), "PRESS START", fill=1)
    img.save("res/title_screen.png")
    print("Aviso: Envie res/title_orig.png para usar a arte original.")
