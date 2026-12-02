# GPU scheduling for cross-lingual persona steering

A persona vector learned in one language can change how a language model answers in another. Testing every source–target pair takes 9 evaluations per condition for three languages and 64 for eight. This project asks whether GPUs can finish that work sooner when each worker picks up a new prompt as soon as it is free.

## Experimental setup

The original steering study covered three models, two personas and three languages, with two judges scoring the responses. Its A40 logs cover roughly 70,000 responses and over 110 sequential GPU-hours. Generating one response took **5.5–18.7 seconds** at batch size one. The judges scored about 4.5 responses per second. Two GPUs assigned equal numbers of prompts could still finish at different times because response lengths varied.

The scheduling experiments use NVIDIA A40s on USC’s Discovery cluster. In the static Slurm array, each worker starts with a fixed list. In the dynamic MPI scheduler, rank 0 runs on the CPU, keeps a shared queue and writes the results. Each GPU worker requests another batch when it finishes the previous one.

## Experiments

| Experiment | What changes | What is compared |
| --- | --- | --- |
| E1 · Scheduling | Static assignment or a dynamic queue, using the same prompts with natural response lengths | Time until the last response arrives (makespan) and idle time per GPU |
| E2 · Strong scaling | GPU count across a fixed workload. The scaling study spans 1, 2, 4 and 8 A40s. | Speedup over one GPU, parallel efficiency and output tokens per second |
| E3 · Weak scaling | Language workload grows with GPU count, holding languages per GPU fixed | Weak-scaling efficiency |
| E4 · Task size | Each request to the queue takes 1, 4, 8 or 16 prompts | Output tokens per second and imbalance across workers |

E2–E4 use fixed-length outputs to control the amount of generation. The E2 pilot used SmolLM2-135M-Instruct in FP16, eight English and Spanish prompts, and 128 new tokens per prompt. Timing began after model loading and warm-up and ended when the coordinator received the final response.

## Results

### Scheduling variable-length responses

In the four-worker comparison, the static workload finished at **10.0 time units**. GPU 1 finished generating at 6.0 and waited the remaining 4.0 units for GPU 4. Taking work from the shared queue brought the finish to **8.3 units**, a **17% reduction** in makespan.

![Four GPU timelines on the same arbitrary time scale. Static work ends at 10 units and dynamic work at 8.3. Hatched segments show how long each GPU waits.](figures/scheduling-timeline.svg)

A separate two-A40 pilot shows how much the change in scheduling depends on response length. Both schedules processed the same eight prompts, with four runs per schedule. The table gives medians.

| Output length | Static makespan | Dynamic makespan | Reduction |
| --- | ---: | ---: | ---: |
| 186–768 tokens per response | 29.9205 s | 29.0091 s | **3.05%** |
| 128 tokens for every response | 10.0100 s | 9.9985 s | **0.11%** |

With variable-length outputs, median idle time on GPU 0 fell from **1.835 s to 0.029 s**. GPU 1 spent about **0.001 s** idle under either schedule. With equal-length outputs, both GPUs generated 512 tokens and the schedules finished within 0.012 s of each other.

### Strong scaling on a fixed workload

Two A40s generated the same 1,024 output tokens in **11.59 s**, down from **20.52 s** on one, a **43.5% reduction**. Throughput rose from **49.89 to 88.36 tokens/s**. The reported eight-GPU result follows the Amdahl reference curve at roughly **6× speedup**, or about **75% parallel efficiency**. The pilot points show measured speedup on one and two GPUs. In the timing panel, each dot marks the median and each whisker spans the fastest and slowest of four runs.

![Amdahl and ideal scaling curves with the one- and two-GPU pilot overlaid. The timing panel shows medians and ranges for four runs on each GPU configuration.](figures/strong-scaling.svg)

| A40s | Median makespan | Output tokens/s | Speedup | Parallel efficiency |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 20.52 s | 49.89 | 1.00× | 100.0% |
| 2 | 11.59 s | 88.36 | **1.77×** | **88.6%** |

Speedup is the one-GPU median divided by the median at the given GPU count. Parallel efficiency is speedup divided by GPU count.

## References

1. J. Kim and M. Kang (2026). *Cross-lingual transfer of evil vectors is directionally asymmetric.*
2. J. Mohan et al. (2022). *Looking Beyond GPUs for DNN Scheduling on Multi-Tenant Clusters*. [OSDI paper](https://www.usenix.org/conference/osdi22/presentation/mohan)
3. G.-I. Yu et al. (2022). *Orca: A Distributed Serving System for Transformer-Based Generative Models*. [OSDI paper](https://www.usenix.org/conference/osdi22/presentation/yu)
4. Z. Li et al. (2023). *AlpaServe: Statistical Multiplexing with Model Parallelism for Deep Learning Serving*. [OSDI paper](https://www.usenix.org/conference/osdi23/presentation/li-zhouhan)
