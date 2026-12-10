import os
from graficos_tiles import preparar_tiles_fase1
from graficos_alex import preparar_sprites_alex
from graficos_inimigos import preparar_sprites_inimigos
from graficos_titulo import personalizar_tela_titulo
from graficos_moto_piloto import preparar_moto_piloto


def main():
    os.makedirs("res", exist_ok=True)
    personalizar_tela_titulo()
    preparar_tiles_fase1()
    preparar_sprites_alex()
    preparar_moto_piloto()
    preparar_sprites_inimigos()
    print("Graficos preparados com sucesso!")


if __name__ == "__main__":
    main()
