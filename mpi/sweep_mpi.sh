#!/usr/bin/env bash
# Sweep MPI (macOS / Linux / WSL).  Uso: ./sweep_mpi.sh <saida.csv> [PROCS...]
# Ex.:  ./sweep_mpi.sh resultados_mpi_mac.csv            (1 2 4 8 12)
#       ./sweep_mpi.sh resultados_mpi_wsl.csv 1 2 4 8 12 16
# REPS=5 ./sweep_mpi.sh ...   (se quiser menos repeticoes)
set -e
N=100000000
REPS=${REPS:-10}
OUT=${1:-resultados_mpi.csv}; shift || true
PROCS=("$@"); [ ${#PROCS[@]} -eq 0 ] && PROCS=(1 2 4 8 12)
BIN=./primes_mpi
MPIRUN="mpirun --oversubscribe"          # Open MPI
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1

mpicc -O2 -o primes_mpi primes_mpi.c -lm
echo ">> aquecimento (descartado)"; $MPIRUN -np 2 $BIN 5000000 block 0 1 /dev/null >/dev/null

for p in "${PROCS[@]}"; do
  echo "##### p = $p computando #####"
  $MPIRUN -np $p $BIN $N block 0 $REPS $OUT
  [ "$p" -eq 1 ] && continue                # com 1 processo as 3 estrategias sao iguais
  for c in 1 100 1000 10000; do
    $MPIRUN -np $p $BIN $N cyclic $c $REPS $OUT
  done
  for c in 100 1000 10000 100000; do        # master: p+1 processos (1 mestre + p trabalhadores)
    $MPIRUN -np $((p+1)) $BIN $N master $c $REPS $OUT
  done
done
echo "OK -> $OUT"
