@echo off
REM Sweep MPI no Windows nativo (MS-MPI). Uso: sweep_mpi.bat resultados_mpi_win.csv
REM Para menos repeticoes: set REPS=5 antes de rodar.
setlocal enabledelayedexpansion
set N=100000000
if "%REPS%"=="" set REPS=10
set OUT=%1
if "%OUT%"=="" set OUT=resultados_mpi.csv
set BIN=primes_mpi.exe

echo ^>^> aquecimento (descartado)
mpiexec -n 2 %BIN% 5000000 block 0 1 NUL >NUL

for %%P in (1 2 4 8 12) do (
  echo ##### p = %%P computando #####
  mpiexec -n %%P %BIN% %N% block 0 %REPS% %OUT%
  if not "%%P"=="1" (
    for %%C in (1 100 1000 10000) do mpiexec -n %%P %BIN% %N% cyclic %%C %REPS% %OUT%
    set /a Q=%%P+1
    for %%C in (100 1000 10000 100000) do mpiexec -n !Q! %BIN% %N% master %%C %REPS% %OUT%
  )
)
echo OK -^> %OUT%
