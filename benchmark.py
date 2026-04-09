# benchmark.py
import time
import random
import os
import cProfile
import pstats
import matplotlib.pyplot as plt
from sequencial import multiplicacao_sequencial
from paralelo import (
    multiplicacao_paralela_elemento, 
    multiplicacao_paralela_linha, 
    multiplicacao_paralela_bloco
)

# Variável Global para o P (Fração Paralelizável)
P_GLOBAL = 0.95 

def gerar_matriz(linhas, colunas):
    """Gera matriz com valores aleatórios entre 0 e 1."""
    return [[random.random() for _ in range(colunas)] for _ in range(linhas)]

def executar_profiling(tamanho):
    """Calcula a Fração Paralelizável (P) exata do sistema."""
    global P_GLOBAL
    print("=" * 60)
    print(f"🔬 ETAPA 1: PROFILING DO CÓDIGO SEQUENCIAL ({tamanho}x{tamanho})")
    print("=" * 60)
    
    profiler = cProfile.Profile()
    profiler.enable()
    
    matriz_A = gerar_matriz(tamanho, tamanho)
    matriz_B = gerar_matriz(tamanho, tamanho)
    _ = multiplicacao_sequencial(matriz_A, matriz_B)
    
    profiler.disable()
    
    stats = pstats.Stats(profiler)
    tempo_total = stats.total_tt
    tempo_multiplicacao = 0.0
    
    for func_tuple, func_info in stats.stats.items():
        if func_tuple[2] == 'multiplicacao_sequencial':
            tempo_multiplicacao = func_info[3]
            break
            
    if tempo_total > 0:
        P_GLOBAL = tempo_multiplicacao / tempo_total
        
    print(f"Fração Paralelizável (P) Mapeada: {P_GLOBAL:.2%} \n")

def rodar_testes(modo_pesado=False):
    """
    Roda a bateria de testes. 
    Se modo_pesado=True, roda até 1000x1000 para gerar dados para o slide.
    Se modo_pesado=False, roda até 500x500 e pula o teste por elemento para a apresentação.
    """
    global P_GLOBAL
    
    # 1. Configuração dos cenários
    if modo_pesado:
        print("🚀 INICIANDO MODO BENCHMARK PESADO (COLETA DE DADOS PARA O SLIDE)")
        tamanhos = [200, 400, 600, 800, 1000]
    else:
        print("⚡ INICIANDO MODO APRESENTAÇÃO (RÁPIDO E DIRETO)")
        tamanhos = [100, 200, 300, 400, 500]

    tempos_seq = []
    tempos_par_elem = []
    tempos_par_linha = []
    tempos_par_bloco = []

    print("=" * 60)

    # 2. Execução
    for n in tamanhos:
        print(f"\nTestando matrizes {n}x{n}...")
        matriz_A = gerar_matriz(n, n)
        matriz_B = gerar_matriz(n, n)

        # -- Sequencial --
        t0 = time.time()
        _ = multiplicacao_sequencial(matriz_A, matriz_B)
        t_seq = time.time() - t0
        tempos_seq.append(t_seq)
        print(f"  [Sequencial]           {t_seq:.4f} seg")

        # -- Paralelo (Elemento) --
        if modo_pesado:
            # Trava de segurança no 400 para o PC não congelar (160.000 processos já é loucura)
            if n <= 400:
                t0 = time.time()
                _ = multiplicacao_paralela_elemento(matriz_A, matriz_B)
                t_elem = time.time() - t0
                tempos_par_elem.append(t_elem)
                print(f"  [Paralelo - Elemento]  {t_elem:.4f} seg")
            else:
                tempos_par_elem.append(None)
                print(f"  [Paralelo - Elemento]  Ignorado (Travaria o SO)")
        else:
            # No modo apresentação, nem tentamos o elemento
            tempos_par_elem.append(None)
            print(f"  [Paralelo - Elemento]  Suprimido no modo apresentação")

        # -- Paralelo (Linha) --
        t0 = time.time()
        _ = multiplicacao_paralela_linha(matriz_A, matriz_B)
        t_linha = time.time() - t0
        tempos_par_linha.append(t_linha)
        print(f"  [Paralelo - Linha]     {t_linha:.4f} seg")

        # -- Paralelo (Bloco) --
        t0 = time.time()
        tamanho_bloco = max(20, n // os.cpu_count()) 
        _ = multiplicacao_paralela_bloco(matriz_A, matriz_B, tamanho_bloco) 
        t_bloco = time.time() - t0
        tempos_par_bloco.append(t_bloco)
        print(f"  [Paralelo - Bloco]     {t_bloco:.4f} seg")

    # 3. Métricas Finais
    t_seq_final = tempos_seq[-1]
    t_par_final = tempos_par_bloco[-1]
    n_cores = os.cpu_count()
    speedup = t_seq_final / t_par_final
    eficiencia = speedup / n_cores
    s_max = 1 / ((1 - P_GLOBAL) + (P_GLOBAL / n_cores))

    print("\n" + "=" * 60)
    print(f"📊 MÉTRICAS FINAIS (Matriz {tamanhos[-1]}x{tamanhos[-1]})")
    print(f"Speedup: {speedup:.2f}x | Eficiência: {eficiencia:.2%} | Amdahl (Máx): {s_max:.2f}x")
    print("=" * 60)

    # 4. Geração dos Gráficos (Apenas no modo pesado/slides)
    if modo_pesado:
        # =================================================================
        # GRÁFICO 1: O Impacto do Overhead (Todos os métodos)
        # =================================================================
        plt.figure(figsize=(10, 6))
        plt.plot(tamanhos, tempos_seq, marker='o', color='gray', label='Sequencial', linewidth=2)
        
        tam_elem = [t for t, v in zip(tamanhos, tempos_par_elem) if v is not None]
        val_elem = [v for v in tempos_par_elem if v is not None]
        if val_elem:
            plt.plot(tam_elem, val_elem, marker='x', color='red', label='Paralelismo de Granularidade Fina (Elemento)', linestyle='--')
                
        plt.plot(tamanhos, tempos_par_linha, marker='s', color='blue', label='Paralelismo de Granularidade Média (Linha)')
        plt.plot(tamanhos, tempos_par_bloco, marker='^', color='green', label='Paralelismo de Granularidade Grossa (Bloco)', linewidth=2)
        
        # Título Acadêmico
        plt.title('Análise de Desempenho: Impacto do Overhead de Comunicação IPC', fontsize=14, fontweight='bold')
        plt.xlabel('Dimensão da Matriz Quadrada (N x N)', fontsize=12)
        plt.ylabel('Tempo de Execução (Segundos)', fontsize=12)
        plt.legend(loc='upper left')
        plt.grid(True, linestyle=':', alpha=0.7)
        
        plt.tight_layout()
        plt.savefig('01_analise_overhead.png', dpi=300)
        print("\nGráfico 1 salvo como '01_analise_overhead.png'!")

        # =================================================================
        # GRÁFICO 2: Escala e Eficiência (Apenas os métodos viáveis)
        # =================================================================
        plt.figure(figsize=(10, 6))
        plt.plot(tamanhos, tempos_seq, marker='o', color='gray', label='Algoritmo Sequencial Base', linewidth=2)
        plt.plot(tamanhos, tempos_par_linha, marker='s', color='blue', label='Aglomeração por Linha')
        plt.plot(tamanhos, tempos_par_bloco, marker='^', color='green', label='Aglomeração por Bloco Otimizado', linewidth=2)
        
        # Título Acadêmico
        plt.title('Avaliação de Escalabilidade: Algoritmo Sequencial vs. Aglomeração Estratégica', fontsize=14, fontweight='bold')
        plt.xlabel('Dimensão da Matriz Quadrada (N x N)', fontsize=12)
        plt.ylabel('Tempo de Execução (Segundos)', fontsize=12)
        plt.legend(loc='upper left')
        plt.grid(True, linestyle=':', alpha=0.7)
        
        plt.tight_layout()
        plt.savefig('02_analise_escalabilidade.png', dpi=300)
        print("Gráfico 2 salvo como '02_analise_escalabilidade.png'!")
        
        plt.show() # Exibe as duas janelas de gráfico

    else:
        # =================================================================
        # GRÁFICO DO MODO APRESENTAÇÃO (Rápido e direto em sala)
        # =================================================================
        plt.figure(figsize=(10, 6))
        plt.plot(tamanhos, tempos_seq, marker='o', color='gray', label='Sequencial', linewidth=2)
        plt.plot(tamanhos, tempos_par_linha, marker='s', color='blue', label='Aglomeração por Linha')
        plt.plot(tamanhos, tempos_par_bloco, marker='^', color='green', label='Aglomeração por Bloco', linewidth=2)
        
        plt.title('Demonstração de Desempenho: Metodologia de Foster', fontsize=14)
        plt.xlabel('Dimensão da Matriz (N x N)')
        plt.ylabel('Tempo (Segundos)')
        plt.legend()
        plt.grid(True, linestyle=':', alpha=0.7)
        
        plt.tight_layout()
        plt.savefig('grafico_apresentacao.png', dpi=300)
        print("\nGráfico salvo como 'grafico_apresentacao.png'!")