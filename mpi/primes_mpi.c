/*
 * primes_mpi.c
 * -----------------------------------------------------------------------
 * Versao MPI da contagem de primos em [2, N] por divisoes sucessivas
 * (mesmo is_prime, mesma contagem de "trabalho", mesmo CSV da versao
 * OpenMP primes_omp.c), para comparar OpenMP x MPI no trabalho de PCD.
 *
 * Estrategias (analogas as politicas do OpenMP):
 *   block   : cada processo recebe 1 bloco contiguo de N/p numeros
 *             (decomposicao em blocos, como no maxmin.c)  ~ schedule(static)
 *   cyclic  : blocos de <chunk> numeros distribuidos ciclicamente
 *             (chunk=1 e o ciclico puro do exemplo do pi) ~ schedule(static,chunk)
 *   master  : mestre-trabalhador. O rank 0 so distribui; cada trabalhador
 *             pede um bloco de <chunk> numeros por MPI_Send/MPI_Recv
 *             (MPI_ANY_SOURCE) quando termina o anterior ~ schedule(dynamic,chunk)
 *             => com -np p+1 processos, p trabalhadores computam.
 *
 * Compilar:  mpicc -O2 -o primes_mpi primes_mpi.c -lm
 * Executar:  mpirun -np P ./primes_mpi <N> <block|cyclic|master> <chunk> [reps] [csv]
 *
 * CSV: mesmas colunas do OpenMP. 'schedule' = estrategia,
 *      'threads_pedidas' = nº de processos lancados (-np),
 *      'threads_efetivas' = nº de processos que computam
 *      (= -np, exceto master, onde = -np - 1).
 *      speedup/eficiencia ficam vazios: recalcular na analise.
 * Esperado para N=100000000: 5761455 primos, 23285621701 divisoes.
 * -----------------------------------------------------------------------
 */
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define TAG_REQ  1
#define TAG_TASK 2

static inline int is_prime(int64_t n, int64_t *work_out) {
    int64_t work = 0;
    if (n < 2) { *work_out = work; return 0; }
    if (n == 2) { *work_out = 1; return 1; }
    if (n % 2 == 0) { *work_out = 1; return 0; }
    int64_t limit = (int64_t)sqrtl((long double)n);
    for (int64_t i = 3; i <= limit; i += 2) {
        work++;
        if (n % i == 0) { *work_out = work; return 0; }
    }
    *work_out = work;
    return 1;
}

/* conta primos em [lo, hi] */
static inline void count_range(int64_t lo, int64_t hi, int64_t *cnt, int64_t *wk) {
    for (int64_t i = lo; i <= hi; i++) {
        int64_t w = 0;
        if (is_prime(i, &w)) (*cnt)++;
        *wk += w;
    }
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (argc < 4) {
        if (rank == 0)
            fprintf(stderr, "Uso: mpirun -np P %s <N> <block|cyclic|master> <chunk> [reps] [csv]\n", argv[0]);
        MPI_Finalize();
        return 1;
    }
    int64_t n = atoll(argv[1]);
    const char *strat = argv[2];
    int64_t chunk = atoll(argv[3]);
    int reps = (argc >= 5) ? atoi(argv[4]) : 1;
    const char *csv_path = (argc >= 6) ? argv[5] : "resultados_mpi.csv";

    int mode;
    if (!strcmp(strat, "block")) mode = 0;
    else if (!strcmp(strat, "cyclic")) mode = 1;
    else if (!strcmp(strat, "master")) mode = 2;
    else {
        if (rank == 0) fprintf(stderr, "estrategia invalida: %s\n", strat);
        MPI_Finalize();
        return 1;
    }
    if (mode != 0 && chunk < 1) {
        if (rank == 0) fprintf(stderr, "chunk deve ser >= 1\n");
        MPI_Finalize();
        return 1;
    }
    if (mode == 2 && size < 2) {
        if (rank == 0) fprintf(stderr, "master precisa de >= 2 processos (1 mestre + trabalhadores)\n");
        MPI_Finalize();
        return 1;
    }
    int workers = (mode == 2) ? size - 1 : size;   /* quem computa */

    FILE *csv = NULL;
    if (rank == 0) {
        csv = fopen(csv_path, "a");
        if (!csv) { perror("fopen csv"); MPI_Abort(MPI_COMM_WORLD, 1); }
        fseek(csv, 0, SEEK_END);
        if (ftell(csv) == 0)
            fprintf(csv,
                "n,schedule,chunk,threads_pedidas,threads_efetivas,repeticao,"
                "wall_time_s,prime_count,speedup,eficiencia,"
                "tempo_max_thread_s,tempo_min_thread_s,tempo_medio_thread_s,"
                "imbalance_ratio,total_work,work_max_thread,work_min_thread\n");
        char host[MPI_MAX_PROCESSOR_NAME]; int hl;
        MPI_Get_processor_name(host, &hl);
        printf("=== MPI primos ate N=%lld | %s | chunk=%lld | np=%d (computam: %d) | host %s ===\n",
               (long long)n, strat, (long long)chunk, size, workers, host);
    }

    int64_t *gcnt = NULL, *gwk = NULL; double *gtm = NULL;
    if (rank == 0) {
        gcnt = malloc(size * sizeof(int64_t));
        gwk  = malloc(size * sizeof(int64_t));
        gtm  = malloc(size * sizeof(double));
    }

    for (int rep = 1; rep <= reps; rep++) {
        int64_t cnt = 0, wk = 0;
        double tloc = 0.0;

        MPI_Barrier(MPI_COMM_WORLD);
        double t0 = MPI_Wtime();

        if (mode == 0) {
            /* blocos contiguos; ultimo processo leva o resto */
            int64_t total = n - 1;                 /* numeros 2..n */
            int64_t base = total / size;
            int64_t lo = 2 + rank * base;
            int64_t hi = (rank == size - 1) ? n : lo + base - 1;
            count_range(lo, hi, &cnt, &wk);
            tloc = MPI_Wtime() - t0;
        } else if (mode == 1) {
            /* ciclico em blocos de 'chunk' */
            for (int64_t lo = 2 + (int64_t)rank * chunk; lo <= n; lo += (int64_t)size * chunk) {
                int64_t hi = lo + chunk - 1; if (hi > n) hi = n;
                count_range(lo, hi, &cnt, &wk);
            }
            tloc = MPI_Wtime() - t0;
        } else {
            if (rank == 0) {
                /* MESTRE: responde a cada pedido com o proximo bloco; -1 = fim */
                int64_t next = 2; int active = workers; int64_t dummy;
                MPI_Status st;
                while (active > 0) {
                    MPI_Recv(&dummy, 1, MPI_INT64_T, MPI_ANY_SOURCE, TAG_REQ, MPI_COMM_WORLD, &st);
                    int64_t task;
                    if (next <= n) { task = next; next += chunk; }
                    else { task = -1; active--; }
                    MPI_Send(&task, 1, MPI_INT64_T, st.MPI_SOURCE, TAG_TASK, MPI_COMM_WORLD);
                }
                tloc = 0.0;
            } else {
                /* TRABALHADOR: pede, computa, repete */
                int64_t req = 0, task;
                for (;;) {
                    MPI_Send(&req, 1, MPI_INT64_T, 0, TAG_REQ, MPI_COMM_WORLD);
                    MPI_Recv(&task, 1, MPI_INT64_T, 0, TAG_TASK, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
                    if (task < 0) break;
                    int64_t hi = task + chunk - 1; if (hi > n) hi = n;
                    count_range(task, hi, &cnt, &wk);
                }
                tloc = MPI_Wtime() - t0;
            }
        }

        /* resultados de todos os ranks; wall = ate o root ter tudo (como o join do OpenMP) */
        MPI_Gather(&cnt, 1, MPI_INT64_T, gcnt, 1, MPI_INT64_T, 0, MPI_COMM_WORLD);
        MPI_Gather(&wk,  1, MPI_INT64_T, gwk,  1, MPI_INT64_T, 0, MPI_COMM_WORLD);
        MPI_Gather(&tloc,1, MPI_DOUBLE,  gtm,  1, MPI_DOUBLE,  0, MPI_COMM_WORLD);
        double wall = MPI_Wtime() - t0;
        MPI_Bcast(&wall, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);  /* so p/ sincronizar */

        if (rank == 0) {
            int first = (mode == 2) ? 1 : 0;
            int64_t tc = 0, tw = 0, wmax = 0, wmin = INT64_MAX;
            double tmax = -1, tmin = 1e18, tsum = 0;
            for (int i = first; i < size; i++) {
                tc += gcnt[i]; tw += gwk[i];
                if (gwk[i] > wmax) wmax = gwk[i];
                if (gwk[i] < wmin) wmin = gwk[i];
                if (gtm[i] > tmax) tmax = gtm[i];
                if (gtm[i] < tmin) tmin = gtm[i];
                tsum += gtm[i];
            }
            double tmean = tsum / workers;
            double imb = (tmean > 0) ? (tmax - tmean) / tmean : 0.0;
            printf("[rep %2d] tempo=%.6fs  primos=%lld  imbalance=%.3f\n",
                   rep, wall, (long long)tc, imb);
            fprintf(csv, "%lld,%s,%lld,%d,%d,%d,%.6f,%lld,,,%.6f,%.6f,%.6f,%.6f,%lld,%lld,%lld\n",
                    (long long)n, strat, (long long)(mode == 0 ? 0 : chunk), size, workers, rep,
                    wall, (long long)tc, tmax, tmin, tmean, imb,
                    (long long)tw, (long long)wmax, (long long)wmin);
            fflush(csv);
        }
    }

    if (rank == 0) { fclose(csv); free(gcnt); free(gwk); free(gtm); }
    MPI_Finalize();
    return 0;
}
