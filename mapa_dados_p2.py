from mapa_dados_p1 import LEGENDA

LARGURA_P2 = 160
ALTURA_P2 = 14


def gerar_matriz_parte2():
    grade_p2 = [['.' for _ in range(LARGURA_P2)] for _ in range(ALTURA_P2)]

    for x in range(LARGURA_P2):
        grade_p2[12][x] = 'S'
        grade_p2[13][x] = 'S'

    for nx in (6, 18, 30, 46, 62, 78, 94, 110, 126, 142):
        grade_p2[2][nx] = 'N'
        grade_p2[2][nx + 1] = 'N'

    for nx in (12, 24, 40, 56, 70, 86, 102, 118, 134, 150):
        grade_p2[4][nx] = 'N'
        grade_p2[4][nx + 1] = 'N'

    # Tenda SHOP amarela grande (4x4 blocos nas colunas 3..6, linhas 8..11)
    shop_chars = [
        ['a', 'b', 'c', 'd'],
        ['e', 'f', 'g', 'h'],
        ['i', 'j', 'k', 'l'],
        ['m', 'n', 'o', 'p'],
    ]
    for dy in range(4):
        for dx in range(4):
            grade_p2[8 + dy][3 + dx] = shop_chars[dy][dx]

    # Morrinhos verdes decorativos
    for mx in (11, 16, 20, 25, 29, 67, 72, 77, 82, 87, 126, 131, 144, 149, 154):
        grade_p2[10][mx], grade_p2[10][mx + 1] = '1', '2'
        grade_p2[11][mx], grade_p2[11][mx + 1] = '3', '4'

    # 4 Piramides de blocos quebraveis (Q) + pocos de Areia Movedica (M)
    for px in (34, 50, 96, 112):
        grade_p2[12][px - 2] = 'M'
        grade_p2[13][px - 2] = 'M'
        grade_p2[12][px + 1] = 'M'
        grade_p2[13][px + 1] = 'M'

        for nivel in range(5):
            y = 11 - nivel
            largura_nivel = 9 - (nivel * 2)
            inicio_x = px + nivel
            for dx in range(largura_nivel):
                grade_p2[y][inicio_x + dx] = 'Q'
        grade_p2[10][px + 3] = 'D'
        grade_p2[11][px + 5] = 'D'
        grade_p2[9][px + 4] = 'E'
        grade_p2[9][px + 11] = 'D'

    # Colunas de Bolas Vermelhas brilhantes ('O' = id 37)
    for y in range(9, 12):
        grade_p2[y][136] = 'O'
    for y in range(2, 10):
        grade_p2[y][138] = 'O'
    for y in range(10, 12):
        grade_p2[y][140] = 'O'

    for y in range(ALTURA_P2):
        grade_p2[y][159] = 'P'

    return [[LEGENDA[ch] for ch in linha] for linha in grade_p2]
