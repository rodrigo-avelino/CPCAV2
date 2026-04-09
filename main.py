# main.py
import argparse
import benchmark

def main():
    # Configurando o parser de argumentos de linha de comando
    parser = argparse.ArgumentParser(
        description="Software de Demonstração de Computação Paralela (Metodologia de Foster)"
    )
    
    # Adicionando a flag -b / --benchmark
    parser.add_argument(
        '-b', '--benchmark', 
        action='store_true', 
        help="Ativa o modo de benchmark pesado para coleta de dados de slides (até 1000x1000)."
    )
    
    # Lendo o que o usuário digitou no terminal
    args = parser.parse_args()

    print("=" * 60)
    print("🎓 TRABALHO DE COMPUTAÇÃO PARALELA E CONCORRENTE")
    print("=" * 60)

    # 1. Faz o Profiling (usa tamanho 300 só para extrair o P rapidamente)
    benchmark.executar_profiling(tamanho=300)
    
    # 2. Executa a bateria de testes de acordo com o argumento
    if args.benchmark:
        benchmark.rodar_testes(modo_pesado=True)
    else:
        benchmark.rodar_testes(modo_pesado=False)

if __name__ == '__main__':
    main()