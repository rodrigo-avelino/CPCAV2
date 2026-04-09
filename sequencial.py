# sequencial.py

def multiplicacao_sequencial(A, B):
    """
    Multiplica duas matrizes A e B de forma puramente sequencial.
    Complexidade de tempo: O(N^3).
    """
    linhas_A = len(A)
    colunas_A = len(A[0])
    linhas_B = len(B)
    colunas_B = len(B[0])

    # Verificação matemática básica para garantir que as matrizes podem ser multiplicadas
    if colunas_A != linhas_B:
        raise ValueError("O número de colunas de A deve ser igual ao número de linhas de B.")

    # Cria a matriz resultante C preenchida com zeros
    # Tem o tamanho de (linhas de A) x (colunas de B)
    C = [[0.0 for _ in range(colunas_B)] for _ in range(linhas_A)]

    # Multiplicação sequencial (3 loops aninhados)
    for i in range(linhas_A):
        for j in range(colunas_B):
            for k in range(colunas_A):
                C[i][j] += A[i][k] * B[k][j]

    return C