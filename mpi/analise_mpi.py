#!/usr/bin/env python3
"""OpenMP x MPI. Uso: python analise_mpi.py <dir_com_csvs> <saida>
Espera no dir: resultados_{mac,windows,wsl}.csv (OpenMP) e
resultados_mpi_{mac,windows,wsl}.csv (MPI). Faltando algum, ele pula.
Baseline T1 = menor tempo com 1 thread/processo (mesma logica do artigo), por
modelo e maquina. Speedup/eficiencia das colunas do CSV sao ignorados."""
import sys, os, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
rows = []
for m, f in [("macOS","mac"),("Windows","windows"),("WSL","wsl")]:
    for model, pre in [("OpenMP","resultados_"),("MPI","resultados_mpi_")]:
        p = f"{D}/{pre}{f}.csv"
        if os.path.exists(p):
            d = pd.read_csv(p); d = d[d.schedule != "seq"].copy()
            d["maq"], d["modelo"] = m, model; rows.append(d)
df = pd.concat(rows, ignore_index=True)
base = df[df.threads_efetivas == 1].groupby(["maq","modelo"]).wall_time_s.min()
df["T1"] = [base[(a,b)] for a,b in zip(df.maq, df.modelo)]
df["sp"] = df.T1 / df.wall_time_s; df["ef"] = df.sp / df.threads_efetivas
df["cfg"] = df.schedule + "," + df.chunk.astype(str)
print("Baselines T1 (s):\n", base.round(3))
# correcao: toda config deve achar 5761455 primos
print("primos distintos:", sorted(df.prime_count.unique()))
g = df.groupby(["maq","modelo","cfg","threads_efetivas"]).agg(
    t=("wall_time_s","mean"), sp=("sp","mean"), ef=("ef","mean"), imb=("imbalance_ratio","mean")).reset_index()
g.to_csv(f"{OUT}/resumo_openmp_mpi.csv", index=False)
# melhor config de cada modelo por maquina e nº de threads/processos
best = g.loc[g.groupby(["maq","modelo","threads_efetivas"]).t.idxmin()]
best.round(3).to_csv(f"{OUT}/melhor_config.csv", index=False)
print(best.round(3).to_string(index=False))
# grafico: melhor tempo e eficiencia, OpenMP x MPI
maqs = [m for m in ["macOS","Windows","WSL"] if m in set(df.maq)]
fig, ax = plt.subplots(2, len(maqs), figsize=(4*len(maqs), 6.2), squeeze=False)
col = {"OpenMP":"#2a78d6","MPI":"#eb6834"}
for j, m in enumerate(maqs):
    for mod in ["OpenMP","MPI"]:
        b = best[(best.maq==m)&(best.modelo==mod)]
        ax[0][j].plot(b.threads_efetivas, b.t, "o-", color=col[mod], label=mod)
        ax[1][j].plot(b.threads_efetivas, b.ef, "o-", color=col[mod], label=mod)
    ax[0][j].set_title(m); ax[0][j].set_yscale("log"); ax[1][j].set_ylim(0,1.1)
    ax[1][j].set_xlabel("Threads / processos que computam")
    for a in (ax[0][j], ax[1][j]): a.spines[["top","right"]].set_visible(False)
ax[0][0].set_ylabel("Tempo (s) da melhor config"); ax[1][0].set_ylabel("Eficiência da melhor config")
ax[0][0].legend(frameon=False)
fig.tight_layout(); fig.savefig(f"{OUT}/openmp_vs_mpi.png", dpi=200)
