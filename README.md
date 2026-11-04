# PCD-Unifesp

Projeto da disciplina de Programação Concorrente e Distribuída da Universidade Federal de São Paulo (UNIFESP). O trabalho avalia como as políticas de escalonamento do OpenMP e o tamanho do bloco (*chunk size*) afetam o desempenho e o balanceamento de carga em uma aplicação severamente irregular: a contagem de números primos por divisões sucessivas.

## Equipe

- Felipe Bagnatori Rolim
- Henrique Rodrigues Ribeiro
- Letícia Abraão Moreira
- Lucas Alves Gazale
- Nícolas Marcelo Estevam de Jesus Cabanas
- Pedro Henrique Novello D'Elia Porto de Almeida

## Experimento

Foram comparadas as políticas `static`, `dynamic` e `guided`, com *chunk sizes* `1`, `100`, `1000` e `10000`, e diferentes números de threads. O problema principal usa `N = 100.000.000` e cada configuração foi repetida dez vezes.

Os experimentos foram realizados nos seguintes ambientes:

| Ambiente | Características principais | Threads testadas |
|---|---|---|
| macOS | Apple M4 Pro, 12 núcleos físicos, macOS 27.0.1, Apple clang e `libomp` | 1, 2, 4, 8, 12 |
| Windows | Intel Core i5-1235U, 10 núcleos físicos, Windows 11 e MinGW gcc | 1, 2, 4, 8, 12 |
| WSL2 | Intel Core i7-13620H, 10 núcleos físicos, Windows 11 com WSL2/Ubuntu e gcc | 1, 2, 4, 8, 12, 16 |

As máquinas possuem processadores e condições de execução diferentes. Parte dos testes do Windows ocorreu na bateria; no WSL2, o Linux executa sobre o *hypervisor* do Windows. Por isso, os resultados entre plataformas devem ser interpretados como tendências, e não como um ranking absoluto de hardware.

## Arquivos principais

| Arquivo | Descrição |
|---|---|
| `primes_omp_macos.c` | Código C/OpenMP e coleta das métricas |
| `build_macos.sh` | Compilação automatizada no macOS |
| `sweep.sh` | Varredura das configurações experimentais |
| `resultados.csv` | Dados experimentais em CSV |
| `scripts/plot_results.py` | Gerador reproduzível dos gráficos do artigo |
| `requirements.txt` | Dependências Python para os gráficos |
| `run_with_power.sh` | Experimento auxiliar de potência no macOS |

## Compilação e execução

O código usa C e OpenMP. Os comandos dependem do ambiente.

### macOS

O script automatiza a instalação/verificação do `libomp` pelo Homebrew e a compilação:

```bash
chmod +x build_macos.sh sweep.sh run_with_power.sh
./build_macos.sh
```

### Linux ou WSL2

Com GCC e OpenMP instalados:

```bash
gcc -O2 -Wall -fopenmp -o primes_omp primes_omp_macos.c -lm
```

### Windows

Com MinGW-w64/GCC configurado no `PATH`:

```bash
gcc -O2 -Wall -fopenmp -o primes_omp.exe primes_omp_macos.c -lm
```

O programa pode ser executado com:

```bash
./primes_omp <N> <schedule> <chunk> <threads> [repeticoes] [csv_out]
```

Exemplos:

```bash
./primes_omp 10000000 seq 0 1 10 resultados.csv
./primes_omp 10000000 dynamic 1000 8 10 resultados.csv
```

No macOS, o executável produzido por `build_macos.sh` chama-se `primes_omp_macos`. Para usar o `sweep.sh` em Linux/WSL2 ou Windows, ajuste a variável `BIN` no início do script para apontar para o executável compilado nesse ambiente.

## Varredura experimental

O script `sweep.sh` executa, no ambiente configurado no arquivo, a versão sequencial e as combinações definidas nas variáveis `N`, `THREAD_LIST`, `SCHEDULES` e `CHUNKS`:

```bash
./sweep.sh
```

O CSV registra tempo de parede, contagem de primos, tempos por thread, razão de desbalanceamento e quantidade de divisões realizadas. O resultado correto para `N = 100.000.000` é 5.761.455 primos e 23.285.621.701 divisões.

## Gráficos

O gerador em `scripts/plot_results.py` produz os gráficos usados no artigo:

- `c_tempo.png` — tempo de execução;
- `c_speedup.png` — *speedup*;
- `c_eficiencia.png` — eficiência paralela;
- `c_imbalance.png` — razão de desbalanceamento;
- `c_chunk.png` — eficiência em função do *chunk size*;
- `c_barras.png` — desbalanceamento médio por política e ambiente.

Instale as dependências com:

```bash
python3 -m pip install -r requirements.txt
```

Depois, execute:

```bash
python3 scripts/plot_results.py \
  --csv resultados.csv \
  --labels macOS \
  --outdir figuras
```

Para combinar resultados de mais de um ambiente, passe um CSV e um rótulo para cada plataforma:

```bash
python3 scripts/plot_results.py \
  --csv resultados_macos.csv resultados_windows.csv resultados_wsl2.csv \
  --labels macOS Windows WSL2 \
  --outdir figuras
```

O script recalcula o *speedup* e a eficiência a partir dos tempos brutos, usando como `T1` o menor tempo observado entre as execuções com uma thread em cada ambiente. As opções adicionais podem ser consultadas com:

```bash
python3 scripts/plot_results.py --help
```

## Métricas e limitações

O balanceamento é medido por:

```text
(tempo máximo da thread - tempo médio das threads) / tempo médio das threads
```

Quanto mais próximo de zero, mais equilibrada é a divisão do trabalho. O código também registra o número de divisões por thread, uma medida complementar independente do relógio.

O consumo de energia não foi medido nos experimentos principais. O arquivo `run_with_power.sh` é um recurso auxiliar para testes de potência no macOS, mas seus dados não fazem parte das conclusões do artigo.

As principais limitações são:

- ausência de isolamento e afinidade uniforme;
- uso de processadores híbridos;
- virtualização no WSL2;
- diferentes condições de energia no Windows;
- diferenças entre processadores, sistemas operacionais e compiladores.

As conclusões estão restritas ao desempenho, à eficiência paralela e ao balanceamento de carga da aplicação e das máquinas avaliadas.

## Artigo

A versão final do artigo apresenta a metodologia, a tabela numérica, os gráficos, a discussão do baseline do Windows e as ameaças à validade.
