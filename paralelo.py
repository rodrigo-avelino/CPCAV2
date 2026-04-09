# paralelo.py
import concurrent.futures

# =====================================================================
# 1. PARALELISMO POR ELEMENTO (Fine-Grained - Demonstra Overhead)
# =====================================================================
def calcular_elemento(args):
    """Calcula apenas uma célula da matriz resultante (Sem Aglomeração)."""
    linha_A, matriz_B, j = args
    colunas_A = len(linha_A)
    soma = 0.0
    for k in range(colunas_A):
        soma += linha_A[k] * matriz_B[k][j]
    return soma

def multiplicacao_paralela_elemento(A, B):
    linhas_A = len(A)
    colunas_B = len(B[0])
    
    # Cria uma tarefa independente para CADA elemento da matriz!
    # Matriz 100x100 = 10.000 tarefas. O overhead do Python será massivo.
    tarefas = [(A[i], B, j) for i in range(linhas_A) for j in range(colunas_B)]
    
    C = [[0.0 for _ in range(colunas_B)] for _ in range(linhas_A)]
    
    with concurrent.futures.ProcessPoolExecutor() as executor:
        # map executa as tarefas e devolve na ordem
        resultados = list(executor.map(calcular_elemento, tarefas))
        
    # Reconstruindo a matriz a partir da lista linear de resultados
    idx = 0
    for i in range(linhas_A):
        for j in range(colunas_B):
            C[i][j] = resultados[idx]
            idx += 1
            
    return C

# =====================================================================
# 2. PARALELISMO POR LINHA (Equilibrado)
# =====================================================================
def calcular_linha(args):
    """Calcula uma linha inteira da matriz resultante (Aglomeração Moderada)."""
    linha_A, matriz_B = args
    colunas_B = len(matriz_B[0])
    colunas_A = len(linha_A) 
    linha_resultado = [0.0 for _ in range(colunas_B)]
    
    for j in range(colunas_B):
        for k in range(colunas_A):
            linha_resultado[j] += linha_A[k] * matriz_B[k][j]
            
    return linha_resultado

def multiplicacao_paralela_linha(A, B):
    linhas_A = len(A)
    tarefas = [(A[i], B) for i in range(linhas_A)]
    
    C = []
    with concurrent.futures.ProcessPoolExecutor() as executor:
        resultados = executor.map(calcular_linha, tarefas)
        for linha in resultados:
            C.append(linha)
            
    return C

# =====================================================================
# 3. PARALELISMO POR BLOCO (Coarse-Grained - Otimizado)
# =====================================================================
def calcular_bloco(args):
    """Calcula várias linhas de uma vez (Alta Aglomeração)."""
    bloco_A, matriz_B = args
    colunas_B = len(matriz_B[0])
    colunas_A = len(bloco_A[0])
    bloco_resultado = []
    
    for linha_A in bloco_A:
        linha_resultado = [0.0 for _ in range(colunas_B)]
        for j in range(colunas_B):
            for k in range(colunas_A):
                linha_resultado[j] += linha_A[k] * matriz_B[k][j]
        bloco_resultado.append(linha_resultado)
        
    return bloco_resultado

def multiplicacao_paralela_bloco(A, B, tamanho_bloco=20):
    linhas_A = len(A)
    tarefas = []
    
    # Fatiando a matriz A em blocos maiores para enviar aos processos
    for i in range(0, linhas_A, tamanho_bloco):
        bloco_A = A[i:i+tamanho_bloco]
        tarefas.append((bloco_A, B))
        
    C = []
    with concurrent.futures.ProcessPoolExecutor() as executor:
        resultados = executor.map(calcular_bloco, tarefas)
        for bloco in resultados:
            C.extend(bloco) # Adiciona todas as linhas do bloco na matriz final
            
    return C