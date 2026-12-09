from mapa_dados_p1 import LEGENDA

LARGURA_F2_P1 = 100
ALTURA_F2_P1 = 14


def gerar_matriz_fase2_p1():
    # Fase 100% submersa: linha 0 = superficie (~), linhas 1..13 = agua (A)
    grade = [['A' for _ in range(LARGURA_F2_P1)] for _ in range(ALTURA_F2_P1)]
    for x in range(LARGURA_F2_P1):
        grade[0][x] = '~'

    # Parede esquerda (colunas 0..1)
    for y in range(1, ALTURA_F2_P1):
        grade[y][0] = 'P'
        grade[y][1] = 'P'

    # Helper para chao de grama (G) e terra (P)
    def chao_terra(x_ini, x_fim, topo_y=12):
        for x in range(x_ini, x_fim + 1):
            grade[topo_y][x] = 'G'
            for y in range(topo_y + 1, ALTURA_F2_P1):
                grade[y][x] = 'P'

    # Helper para bambus aquaticos (B)
    def bambu(x, y_base, altura=4):
        for dy in range(altura):
            if y_base - dy >= 1:
                grade[y_base - dy][x] = 'B'

    # --- TELA 1 (colunas 0..23): Escada esquerda, plataforma central, ilha suspensa e 1o Polvo ---
    chao_terra(2, 17, topo_y=12)
    chao_terra(18, 28, topo_y=13)
    for dy, larg in enumerate([1, 2, 3, 4, 5, 5, 5]):
        for dx in range(larg):
            grade[2 + dy][2 + dx] = 'C'
    grade[8][2] = 'E'
    grade[9][2], grade[9][3], grade[9][4], grade[9][5], grade[9][6] = 'C', 'C', 'W', 'W', 'C'
    grade[10][2], grade[10][3], grade[10][4], grade[10][5], grade[10][6] = 'C', 'C', 'W', 'W', 'C'
    grade[11][2], grade[11][3], grade[11][4], grade[11][5], grade[11][6] = 'C', 'C', 'C', 'C', 'C'
    bambu(8, 11, 5)
    bambu(9, 11, 5)

    # Plataforma central da Tela 1 + blocos estrela
    for x in range(10, 15):
        grade[7][x] = 'G'
        grade[8][x] = 'C'
    grade[11][11] = 'E'
    grade[11][12] = 'E'

    # Degrau direito da Tela 1 com blocos quebraveis
    for x in range(15, 19):
        grade[9][x] = 'W' if x < 17 else 'C'
        grade[10][x] = 'W' if x < 17 else 'C'
        grade[11][x] = 'C'
    grade[10][18] = 'E'
    grade[7][18], grade[7][19] = 'G', 'G'
    grade[8][18], grade[8][19] = 'C', 'C'

    # Ilha invertida suspensa antes do 1o Polvo
    for x in range(21, 27):
        grade[1][x] = 'G'
        grade[2][x] = 'C'
        grade[3][x] = 'C'
    for x in range(22, 26):
        grade[4][x] = 'C'
    grade[5][23], grade[5][24] = 'C', 'C'
    grade[5][26] = 'E'
    bambu(28, 12, 4)

    # --- TELA 2 (colunas 29..47): Piramide de coral e Cavalos-Marinhos ---
    chao_terra(29, 55, topo_y=12)
    bambu(30, 11, 4)
    for nivel in range(5):
        y = 11 - nivel
        larg = 11 - (nivel * 2)
        for dx in range(larg):
            grade[y][32 + nivel + dx] = 'C'
    bambu(37, 6, 4)
    bambu(45, 11, 5)
    bambu(46, 11, 5)

    # --- TELA 3 (colunas 48..67): Anel quadrado flutuante e coluna sobre degrau ---
    bambu(50, 11, 4)
    for x in range(52, 57):
        grade[4][x] = 'C'
        grade[8][x] = 'C'
    for y in range(5, 8):
        grade[y][52] = 'C'
        grade[y][56] = 'C'
    grade[7][52] = 'W'
    grade[7][55] = 'E'
    bambu(58, 11, 4)

    chao_terra(59, 68, topo_y=10)
    for y in range(2, 6):
        for x in range(61, 66):
            grade[y][x] = 'C'
    for x in range(61, 66):
        grade[1][x] = 'G'
    grade[4][62] = 'E'
    grade[4][64] = 'W'
    grade[4][65] = 'W'
    for y in range(6, 10):
        for x in range(62, 66):
            grade[y][x] = 'W'
    grade[9][65] = 'E'

    # --- TELA 4 (colunas 69..85): Degrau alto e grande arco em U sobre o 2o Polvo ---
    chao_terra(69, 71, topo_y=7)
    bambu(68, 9, 4)
    chao_terra(72, 81, topo_y=13)
    bambu(73, 12, 4)

    # Grande arco em U suspenso
    arco_coords = [
        (73, 1), (73, 2), (74, 3), (75, 4), (76, 5), (77, 6), (78, 6), (79, 6), (80, 6),
        (81, 5), (82, 4), (83, 3), (84, 2), (84, 1)
    ]
    for ax, ay in arco_coords:
        grade[ay][ax] = 'C'
    grade[2][75] = 'E'
    grade[3][76] = 'E'
    grade[4][76] = 'E'
    grade[3][79], grade[3][80] = 'W', 'W'
    grade[4][79] = 'C'
    grade[5][80], grade[5][81] = 'W', 'W'
    bambu(77, 5, 4)
    bambu(83, 11, 4)

    # --- TELA 5 (colunas 82..99): Plataformas em T, peixes e escadaria final do Onigiri ---
    chao_terra(82, 95, topo_y=12)
    bambu(85, 11, 4)
    for x in range(86, 90):
        grade[1][x] = 'C'
        grade[2][x] = 'W'
        grade[3][x] = 'G'
        grade[4][x] = 'C'
    for x in range(90, 94):
        grade[6][x] = 'G'
        grade[7][x] = 'C'
    grade[5][90] = 'W'
    grade[8][92] = 'W'
    grade[9][92] = 'W'
    grade[10][92] = 'W'
    grade[11][92] = 'W'
    bambu(92, 5, 4)
    bambu(95, 11, 4)

    # Escadaria de terra a direita com Onigiri no degrau
    chao_terra(96, 96, topo_y=11)
    chao_terra(97, 97, topo_y=9)
    chao_terra(98, 99, topo_y=7)
    for y in range(1, 7):
        grade[y][99] = 'P'

    return [[LEGENDA[ch] for ch in linha] for linha in grade]

