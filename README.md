# PCD-Unifesp

Trabalho desenvolvido para a disciplina de Programação Concorrente e Distribuída da Universidade Federal de São Paulo (UNIFESP). O projeto investiga o efeito das políticas de escalonamento do OpenMP e do tamanho do bloco (*chunk size*) sobre o desempenho e o balanceamento de carga em uma carga severamente irregular: a contagem de números primos até `N` por divisões sucessivas.

## Equipe

- Felipe Bagnatori Rolim
- Henrique Rodrigues Ribeiro
- Letícia Abraão Moreira
- Lucas Alves Gazale
- Nícolas Marcelo Estevam de Jesus Cabanas
- Pedro Henrique Novello D'Elia Porto de Almeida

## Ambientes experimentais

Os experimentos foram realizados em três ambientes. Todos utilizaram o mesmo algoritmo, o mesmo protocolo geral, `N = 100.000.000`, dez repetições por configuração e as políticas `static`, `dynamic` e `guided` com *chunk sizes* `1`, `100`, `1000` e `10000`.

### macOS

MacBook com Apple M4 Pro, 12 núcleos físicos (8 de desempenho e 4 de eficiência), 24 GB de memória unificada, macOS 27.0.1, Apple clang 16.0.0 e `libomp` 23.1.2. Foram testadas 1, 2, 4, 8 e 12 threads.

### Windows nativo

Notebook com Intel Core i5-1235U, 10 núcleos físicos (2 de desempenho e 8 de eficiência), 12 threads lógicas, Windows 11 e gcc 6.3.0 do MinGW.org. Foram testadas 1, 2, 4, 8 e 12 threads. Parte das execuções ocorreu na bateria e, por isso, os resultados do Windows devem ser interpretados principalmente como tendências entre as políticas, não como comparação absoluta com as outras plataformas.

### Windows com WSL2

Notebook com Intel Core i7-13620H, 10 núcleos físicos (6 de desempenho e 4 de eficiência), 16 threads lógicas, Windows 11 com WSL2/Ubuntu 26.04.1 LTS e gcc 15.2.0. Foram testadas 1, 2, 4, 8, 12 e 16 threads. Como o Linux executa sobre o *hypervisor* do Windows, as threads são alocadas pelo escalonador do Windows.

## Arquivos principais

| Arquivo | Função |
|---|---|
| `primes_omp_macos.c` | Código C/OpenMP da contagem de primos e coleta das métricas |
| `build_macos.sh` | Compilação do programa no macOS |
| `sweep.sh` | Varredura automática das configurações experimentais |
| `resultados.csv` | Dados experimentais em formato CSV |
| `scripts/plot_results.py` | Geração reproduzível dos gráficos do artigo |
| `run_with_power.sh` | Experimento auxiliar de potência no macOS |

## Compilação

No macOS, instale o `libomp` pelo Homebrew e compile:

```bash
chmod +x build_macos.sh sweep.sh run_with_power.sh
./build_macos.sh
```

Isso gera o executável `primes_omp_macos`.

O programa também pode ser executado diretamente:

```bash
./primes_omp_macos <N> <schedule> <chunk> <threads> [repeticoes] [csv_out]
```

Exemplos:

```bash
# Execução sequencial de referência
./primes_omp_macos 10000000 seq 0 1 10 resultados.csv

# OpenMP com dynamic, chunk=1000 e 8 threads
./primes_omp_macos 10000000 dynamic 1000 8 10 resultados.csv
```

## Varredura experimental

Para executar a varredura configurada no script:

```bash
./sweep.sh
```

O script executa a versão sequencial e as combinações de políticas, *chunk sizes* e números de threads definidos no início do arquivo. Ajuste `N`, `THREAD_LIST`, `SCHEDULES` e `CHUNKS` conforme o ambiente disponível.

Cada linha do CSV registra, entre outras métricas:

- tempo de parede;
- contagem de primos;
- tempo máximo, mínimo e médio por thread;
- razão de desbalanceamento;
- trabalho total e trabalho máximo/mínimo por thread.

O resultado correto deve ser 5.761.455 primos e 23.285.621.701 divisões.

## Geração dos gráficos do artigo

O script `scripts/plot_results.py` usa `pandas` e `matplotlib` para gerar os seis arquivos PNG usados no artigo:

- `c_tempo.png` — tempo de execução;
- `c_speedup.png` — *speedup*;
- `c_eficiencia.png` — eficiência paralela;
- `c_imbalance.png` — razão de desbalanceamento por número de threads;
- `c_chunk.png` — eficiência em função do *chunk size*;
- `c_barras.png` — desbalanceamento médio por política e ambiente.

Instale as dependências, se necessário:

```bash
python3 -m pip install pandas matplotlib
```

Para gerar os gráficos a partir de um CSV:

```bash
python3 scripts/plot_results.py \
  --csv resultados.csv \
  --labels macOS \
  --outdir figuras
```

Para combinar os três ambientes, use um CSV por ambiente:

```bash
python3 scripts/plot_results.py \
  --csv resultados_macos.csv resultados_windows.csv resultados_wsl2.csv \
  --labels macOS Windows WSL2 \
  --outdir figuras
```

O script recalcula o *speedup* e a eficiência a partir dos tempos brutos. Para cada ambiente, o baseline `T1` é o menor tempo observado entre as execuções OpenMP com uma thread, conforme a versão revisada da metodologia. Portanto, os valores das colunas `speedup` e `eficiencia` já existentes no CSV não são usados para os gráficos.

O número de threads do gráfico de *chunk* pode ser escolhido explicitamente:

```bash
python3 scripts/plot_results.py \
  --csv resultados.csv \
  --labels macOS \
  --threads 12 \
  --outdir figuras
```

## Métricas

A razão de desbalanceamento usada no projeto é:

```text
(tempo máximo da thread - tempo médio das threads) / tempo médio das threads
```

Valores próximos de zero indicam uma divisão equilibrada do trabalho. O código também registra o número de divisões realizadas por thread, uma medida de trabalho independente do relógio.

## Energia e limitações

O consumo de energia não foi medido nos experimentos principais. O repositório contém `run_with_power.sh` como recurso auxiliar para experimentos de potência no macOS, mas esses dados não fazem parte das conclusões principais do artigo.

As principais limitações são:

- ausência de isolamento de CPU e de afinidade uniforme entre as plataformas;
- processadores híbridos com núcleos de desempenho e eficiência;
- virtualização no WSL2;
- condições de energia diferentes no Windows;
- apenas dez repetições por configuração e um único tamanho principal de problema.

As conclusões do estudo estão restritas a desempenho, eficiência paralela e balanceamento de carga para a aplicação e as máquinas avaliadas.

## Artigo

O artigo discute os resultados completos, incluindo a tabela numérica, os gráficos, o tratamento do baseline do Windows e as ameaças à validade.
