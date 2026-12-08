import os
from graficos_alex import preparar_tela_titulo, preparar_sprites_alex
from graficos_cenario import preparar_tiles_fase1, preparar_sprites_inimigos

os.makedirs("res", exist_ok=True)

preparar_tela_titulo()
preparar_sprites_alex()
preparar_tiles_fase1()
preparar_sprites_inimigos()
