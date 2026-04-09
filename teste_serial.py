# teste_serial.py
import time
import random
import matplotlib.pyplot as plt
from sequencial import multiplicacao_sequencial

def gerar_matriz(linhas, colunas):
    """Gera matriz com valores aleatórios entre 0 e 1."""
    return [[random.random() for _ in range(colunas)] for _ in range(linhas)]

def executar_teste_serial():
    print("=" * 50)
    print("🔍 INICIANDO TESTE ISOLADO: ALGORITMO SERIAL")
    print("=" * 50)

    # Mantendo a mesma escala do seu benchmark
    tamanhos = [200, 400, 600, 800, 1000]
    tempos_seq = []

    for n in tamanhos:
        print(f"Processando matriz {n}x{n}...")
        matriz_A = gerar_matriz(n, n)
        matriz_B = gerar_matriz(n, n)

        inicio = time.time()
        _ = multiplicacao_sequencial(matriz_A, matriz_B)
        tempo = time.time() - inicio
        
        tempos_seq.append(tempo)

    # ==========================================
    # GERAÇÃO DA TABELA (Para o Slide)
    # ==========================================
    print("\n" + "+" + "-"*24 + "+" + "-"*27 + "+")
    print(f"| {'Dimensão (N x N)':^22} | {'Tempo de Execução (s)':^25} |")
    print("+" + "-"*24 + "+" + "-"*27 + "+")
    for n, t in zip(tamanhos, tempos_seq):
        print(f"| {f'{n} x {n}':^22} | {t:>18.4f} seg |")
    print("+" + "-"*24 + "+" + "-"*27 + "+")

    # ==========================================
    # GERAÇÃO DO GRÁFICO IDÊNTICO AO SEU ESTILO
    # ==========================================
    plt.figure(figsize=(10, 6))
    
    # A exata mesma linha cinza do seu benchmark
    plt.plot(tamanhos, tempos_seq, marker='o', color='gray', label='Algoritmo Sequencial', linewidth=2)

    # Título direto e simples
    plt.title('Algoritmo Sequencial', fontsize=16, fontweight='bold')
    plt.xlabel('Dimensão da Matriz Quadrada (N x N)', fontsize=12)
    plt.ylabel('Tempo de Execução (Segundos)', fontsize=12)
    
    plt.legend(loc='upper left')
    plt.grid(True, linestyle=':', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig('00_gargalo_serial_limpo.png', dpi=300)
    print("\nGráfico salvo com sucesso como '00_gargalo_serial_limpo.png'!")
    
    plt.show()

if __name__ == '__main__':
    executar_teste_serial()