[1mdiff --git a/README.md b/README.md[m
[1mindex 9d17bd1..b19d527 100644[m
[1m--- a/README.md[m
[1m+++ b/README.md[m
[36m@@ -1,6 +1,6 @@[m
 # PCD-Unifesp[m
 [m
[31m-Trabalho desenvolvido para a disciplina de Programação Concorrente e Distribuída da Universidade Federal de São Paulo (UNIFESP). O projeto investiga o efeito das políticas de escalonamento do OpenMP e do tamanho do bloco (*chunk size*) sobre o desempenho e o balanceamento de carga em uma carga severamente irregular: a contagem de números primos até `N` por divisões sucessivas.[m
[32m+[m[32mProjeto da disciplina de Programação Concorrente e Distribuída da Universidade Federal de São Paulo (UNIFESP). O trabalho avalia como as políticas de escalonamento do OpenMP e o tamanho do bloco (*chunk size*) afetam o desempenho e o balanceamento de carga em uma aplicação severamente irregular: a contagem de números primos por divisões sucessivas.[m
 [m
 ## Equipe[m
 [m
[36m@@ -11,98 +11,97 @@[m [mTrabalho desenvolvido para a disciplina de Programação Concorrente e Distribu[m
 - Nícolas Marcelo Estevam de Jesus Cabanas[m
 - Pedro Henrique Novello D'Elia Porto de Almeida[m
 [m
[31m-## Ambientes experimentais[m
[32m+[m[32m## Experimento[m
 [m
[31m-Os experimentos foram realizados em três ambientes. Todos utilizaram o mesmo algoritmo, o mesmo protocolo geral, `N = 100.000.000`, dez repetições por configuração e as políticas `static`, `dynamic` e `guided` com *chunk sizes* `1`, `100`, `1000` e `10000`.[m
[32m+[m[32mForam comparadas as políticas `static`, `dynamic` e `guided`, com *chunk sizes* `1`, `100`, `1000` e `10000`, e diferentes números de threads. O problema principal usa `N = 100.000.000` e cada configuração foi repetida dez vezes.[m
 [m
[31m-### macOS[m
[31m-[m
[31m-MacBook com Apple M4 Pro, 12 núcleos físicos (8 de desempenho e 4 de eficiência), 24 GB de memória unificada, macOS 27.0.1, Apple clang 16.0.0 e `libomp` 23.1.2. Foram testadas 1, 2, 4, 8 e 12 threads.[m
[31m-[m
[31m-### Windows nativo[m
[31m-[m
[31m-Notebook com Intel Core i5-1235U, 10 núcleos físicos (2 de desempenho e 8 de eficiência), 12 threads lógicas, Windows 11 e gcc 6.3.0 do MinGW.org. Foram testadas 1, 2, 4, 8 e 12 threads. Parte das execuções ocorreu na bateria e, por isso, os resultados do Windows devem ser interpretados principalmente como tendências entre as políticas, não como comparação absoluta com as outras plataformas.[m
[32m+[m[32mOs experimentos foram realizados nos seguintes ambientes:[m
 [m
[31m-### Windows com WSL2[m
[32m+[m[32m| Ambiente | Características principais | Threads testadas |[m
[32m+[m[32m|---|---|---|[m
[32m+[m[32m| macOS | Apple M4 Pro, 12 núcleos físicos, macOS 27.0.1, Apple clang e `libomp` | 1, 2, 4, 8, 12 |[m
[32m+[m[32m| Windows | Intel Core i5-1235U, 10 núcleos físicos, Windows 11 e MinGW gcc | 1, 2, 4, 8, 12 |[m
[32m+[m[32m| WSL2 | Intel Core i7-13620H, 10 núcleos físicos, Windows 11 com WSL2/Ubuntu e gcc | 1, 2, 4, 8, 12, 16 |[m
 [m
[31m-Notebook com Intel Core i7-13620H, 10 núcleos físicos (6 de desempenho e 4 de eficiência), 16 threads lógicas, Windows 11 com WSL2/Ubuntu 26.04.1 LTS e gcc 15.2.0. Foram testadas 1, 2, 4, 8, 12 e 16 threads. Como o Linux executa sobre o *hypervisor* do Windows, as threads são alocadas pelo escalonador do Windows.[m
[32m+[m[32mAs máquinas possuem processadores e condições de execução diferentes. Parte dos testes do Windows ocorreu na bateria; no WSL2, o Linux executa sobre o *hypervisor* do Windows. Por isso, os resultados entre plataformas devem ser interpretados como tendências, e não como um ranking absoluto de hardware.[m
 [m
 ## Arquivos principais[m
 [m
[31m-| Arquivo | Função |[m
[32m+[m[32m| Arquivo | Descrição |[m
 |---|---|[m
[31m-| `primes_omp_macos.c` | Código C/OpenMP da contagem de primos e coleta das métricas |[m
[31m-| `build_macos.sh` | Compilação do programa no macOS |[m
[31m-| `sweep.sh` | Varredura automática das configurações experimentais |[m
[31m-| `resultados.csv` | Dados experimentais em formato CSV |[m
[31m-| `scripts/plot_results.py` | Geração reproduzível dos gráficos do artigo |[m
[32m+[m[32m| `primes_omp_macos.c` | Código C/OpenMP e coleta das métricas |[m
[32m+[m[32m| `build_macos.sh` | Compilação automatizada no macOS |[m
[32m+[m[32m| `sweep.sh` | Varredura das configurações experimentais |[m
[32m+[m[32m| `resultados.csv` | Dados experimentais em CSV |[m
[32m+[m[32m| `scripts/plot_results.py` | Gerador reproduzível dos gráficos do artigo |[m
[32m+[m[32m| `requirements.txt` | Dependências Python para os gráficos |[m
 | `run_with_power.sh` | Experimento auxiliar de potência no macOS |[m
 [m
[31m-## Compilação[m
[32m+[m[32m## Compilação e execução[m
[32m+[m
[32m+[m[32mO código usa C e OpenMP. Os comandos dependem do ambiente:[m
[32m+[m
[32m+[m[32m### macOS[m
 [m
[31m-No macOS, instale o `libomp` pelo Homebrew e compile:[m
[32m+[m[32mO script automatiza a instalação/verificação do `libomp` pelo Homebrew e a compilação:[m
 [m
 ```bash[m
 chmod +x build_macos.sh sweep.sh run_with_power.sh[m
 ./build_macos.sh[m
 ```[m
 [m
[31m-Isso gera o executável `primes_omp_macos`.[m
[32m+[m[32m### Linux ou WSL2[m
 [m
[31m-O programa também pode ser executado diretamente:[m
[32m+[m[32mCom GCC e OpenMP instalados:[m
 [m
 ```bash[m
[31m-./primes_omp_macos <N> <schedule> <chunk> <threads> [repeticoes] [csv_out][m
[32m+[m[32mgcc -O2 -Wall -fopenmp -o primes_omp primes_omp_macos.c -lm[m
 ```[m
 [m
[31m-Exemplos:[m
[32m+[m[32m### Windows[m
 [m
[31m-```bash[m
[31m-# Execução sequencial de referência[m
[31m-./primes_omp_macos 10000000 seq 0 1 10 resultados.csv[m
[32m+[m[32mCom MinGW-w64/GCC configurado no `PATH`:[m
 [m
[31m-# OpenMP com dynamic, chunk=1000 e 8 threads[m
[31m-./primes_omp_macos 10000000 dynamic 1000 8 10 resultados.csv[m
[32m+[m[32m```bash[m
[32m+[m[32mgcc -O2 -Wall -fopenmp -o primes_omp.exe primes_omp_macos.c -lm[m
 ```[m
 [m
[31m-## Varredura experimental[m
[32m+[m[32mO programa pode ser executado com:[m
[32m+[m
[32m+[m[32m```bash[m
[32m+[m[32m./primes_omp <N> <schedule> <chunk> <threads> [repeticoes] [csv_out][m
[32m+[m[32m```[m
 [m
[31m-Para executar a varredura configurada no script:[m
[32m+[m[32mExemplos:[m
 [m
 ```bash[m
[31m-./sweep.sh[m
[32m+[m[32m./primes_omp 10000000 seq 0 1 10 resultados.csv[m
[32m+[m[32m./primes_omp 10000000 dynamic 1000 8 10 resultados.csv[m
 ```[m
 [m
[31m-O script executa a versão sequencial e as combinações de políticas, *chunk sizes* e números de threads definidos no início do arquivo. Ajuste `N`, `THREAD_LIST`, `SCHEDULES` e `CHUNKS` conforme o ambiente disponível.[m
[32m+[m[32mNo macOS, o executável produzido por `build_macos.sh` chama-se `primes_omp_macos`. Para usar o `sweep.sh` em Linux/WSL2 ou Windows, ajuste a variável `BIN` no início do script para apontar para o executável compilado nesse ambiente.[m
 [m
[31m-Cada linha do CSV registra, entre outras métricas:[m
[32m+[m[32m## Varredura experimental[m
 [m
[31m-- tempo de parede;[m
[31m-- contagem de primos;[m
[31m-- tempo máximo, mínimo e médio por thread;[m
[31m-- razão de desbalanceamento;[m
[31m-- trabalho total e trabalho máximo/mínimo por thread.[m
[32m+[m[32mO script `sweep.sh` executa, no ambiente configurado no arquivo, a versão sequencial e as combinações definidas nas variáveis `N`, `THREAD_LIST`, `SCHEDULES` e `CHUNKS` no início do arquivo:[m
 [m
[31m-O resultado correto deve ser 5.761.455 primos e 23.285.621.701 divisões.[m
[32m+[m[32m```bash[m
[32m+[m[32m./sweep.sh[m
[32m+[m[32m```[m
 [m
[31m-## Geração dos gráficos do artigo[m
[32m+[m[32mO CSV registra tempo de parede, contagem de primos, tempos por thread, razão de desbalanceamento e quantidade de divisões realizadas. O resultado correto para `N = 100.000.000` é 5.761.455 primos e 23.285.621.701 divisões.[m
 [m
[31m-O script `scripts/plot_results.py` usa `pandas` e `matplotlib` para gerar os seis arquivos PNG usados no artigo:[m
[32m+[m[32m## Gráficos[m
 [m
[31m-- `c_tempo.png` — tempo de execução;[m
[31m-- `c_speedup.png` — *speedup*;[m
[31m-- `c_eficiencia.png` — eficiência paralela;[m
[31m-- `c_imbalance.png` — razão de desbalanceamento por número de threads;[m
[31m-- `c_chunk.png` — eficiência em função do *chunk size*;[m
[31m-- `c_barras.png` — desbalanceamento médio por política e ambiente.[m
[32m+[m[32mO gerador em `scripts/plot_results.py` produz os gráficos usados no artigo: tempo, *speedup*, eficiência, desbalanceamento e efeito do *chunk size*.[m
 [m
[31m-Instale as dependências, se necessário:[m
[32m+[m[32mInstale as dependências com:[m
 [m
 ```bash[m
[31m-python3 -m pip install pandas matplotlib[m
[32m+[m[32mpython3 -m pip install -r requirements.txt[m
 ```[m
 [m
[31m-Para gerar os gráficos a partir de um CSV:[m
[32m+[m[32mDepois, execute, por exemplo:[m
 [m
 ```bash[m
 python3 scripts/plot_results.py \[m
[36m@@ -111,7 +110,7 @@[m [mpython3 scripts/plot_results.py \[m
   --outdir figuras[m
 ```[m
 [m
[31m-Para combinar os três ambientes, use um CSV por ambiente:[m
[32m+[m[32mPara combinar resultados de mais de um ambiente, passe um CSV e um rótulo para cada plataforma:[m
 [m
 ```bash[m
 python3 scripts/plot_results.py \[m
[36m@@ -120,42 +119,26 @@[m [mpython3 scripts/plot_results.py \[m
   --outdir figuras[m
 ```[m
 [m
[31m-O script recalcula o *speedup* e a eficiência a partir dos tempos brutos. Para cada ambiente, o baseline `T1` é o menor tempo observado entre as execuções OpenMP com uma thread, conforme a versão revisada da metodologia. Portanto, os valores das colunas `speedup` e `eficiencia` já existentes no CSV não são usados para os gráficos.[m
[31m-[m
[31m-O número de threads do gráfico de *chunk* pode ser escolhido explicitamente:[m
[32m+[m[32mO script recalcula o *speedup* e a eficiência a partir dos tempos brutos, usando como `T1` o menor tempo observado entre as execuções com uma thread em cada ambiente. As opções adicionais podem ser consultadas com:[m
 [m
 ```bash[m
[31m-python3 scripts/plot_results.py \[m
[31m-  --csv resultados.csv \[m
[31m-  --labels macOS \[m
[31m-  --threads 12 \[m
[31m-  --outdir figuras[m
[32m+[m[32mpython3 scripts/plot_results.py --help[m
 ```[m
 [m
[31m-## Métricas[m
[32m+[m[32m## Métricas e limitações[m
 [m
[31m-A razão de desbalanceamento usada no projeto é:[m
[32m+[m[32mO balanceamento é medido por:[m
 [m
 ```text[m
 (tempo máximo da thread - tempo médio das threads) / tempo médio das threads[m
 ```[m
 [m
[31m-Valores próximos de zero indicam uma divisão equilibrada do trabalho. O código também registra o número de divisões realizadas por thread, uma medida de trabalho independente do relógio.[m
[31m-[m
[31m-## Energia e limitações[m
[31m-[m
[31m-O consumo de energia não foi medido nos experimentos principais. O repositório contém `run_with_power.sh` como recurso auxiliar para experimentos de potência no macOS, mas esses dados não fazem parte das conclusões principais do artigo.[m
[31m-[m
[31m-As principais limitações são:[m
[32m+[m[32mQuanto mais próximo de zero, mais equilibrada é a divisão do trabalho. O código também registra o número de divisões por thread, uma medida complementar independente do relógio.[m
 [m
[31m-- ausência de isolamento de CPU e de afinidade uniforme entre as plataformas;[m
[31m-- processadores híbridos com núcleos de desempenho e eficiência;[m
[31m-- virtualização no WSL2;[m
[31m-- condições de energia diferentes no Windows;[m
[31m-- apenas dez repetições por configuração e um único tamanho principal de problema.[m
[32m+[m[32mO consumo de energia não foi medido nos experimentos principais. O arquivo `run_with_power.sh` é um recurso auxiliar para testes de potência no macOS, mas seus dados não fazem parte das conclusões do artigo. As principais limitações são a ausência de isolamento e afinidade uniforme, o uso de processadores híbridos, a virtualização no WSL2 e as diferentes condições de energia no Windows.[m
 [m
[31m-As conclusões do estudo estão restritas a desempenho, eficiência paralela e balanceamento de carga para a aplicação e as máquinas avaliadas.[m
[32m+[m[32mAs conclusões estão restritas ao desempenho, à eficiência paralela e ao balanceamento de carga da aplicação e das máquinas avaliadas.[m
 [m
 ## Artigo[m
 [m
[31m-O artigo discute os resultados completos, incluindo a tabela numérica, os gráficos, o tratamento do baseline do Windows e as ameaças à validade.[m
[32m+[m[32mA versão final do artigo apresenta a metodologia, a tabela numérica, os gráficos, a discussão do baseline do Windows e as ameaças à validade.[m
