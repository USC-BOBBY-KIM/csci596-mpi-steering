# GPU scheduling for cross-lingual steering

Juann Kim · University of Southern California · CSCI 596 · Fall 2026

I study whether a persona direction extracted in one language also changes a model’s answers in another. For this project I compared a static SLURM job array with an MPI manager–worker queue on A40 GPUs. The page follows one workload, one batch, and one scheduling comparison.

Open `index.html` in a browser. The talk starts on the first of three screens. The arrow keys and arrow buttons change slides. **Read all** or **Esc** opens the scrolling version. **Figure notes & references** opens the original proposal figure and related research. The page also works offline and without JavaScript.

## One-minute talk

| Time | Screen | Speaker notes |
| --- | --- | --- |
| 0–20 s | Workload | I study whether a persona vector learned in English also steers a model’s answers in Swahili. Reversing the languages is a separate test. With eight languages I have 64 pairs. My original pipeline generated one response at a time, taking 5.5 to 18.7 seconds on an A40. |
| 20–40 s | Scheduling | My SLURM job array split prompts in advance. A GPU that drew short answers could finish early and sit idle. I applied the MPI manager–worker pattern from class. When a GPU finishes, it asks rank zero for another batch. |
| 40–60 s | Result | In my A40 experiment this cut waiting and the workload finished sooner. In the proposal illustration, follow the first row. Its long idle interval nearly disappears. The finish moves from 10 to 8.3 arbitrary units, about 17 percent shorter in this example. |

## Reading the figures

| Figure | Basis |
| --- | --- |
| 1 · Language pairs | The workload has one cell per ordered source/target pair, including the diagonal. Three languages give nine pairs. Eight give 64. The grid shows experimental design. |
| 2 · One batch | Rank 0 owns the queue and writes results. A GPU worker requests work, receives a batch of *k* prompts, generates the responses and returns the results. |
| 3 · GPU timelines | E1 on proposal slide 4 is a schematic, reproduced in the page’s figure notes. Both schedules have 28 compute units. The finish lines are at about 10.0 and 8.3. The illustrated makespan reduction is (10.0 − 8.3) / 10.0 ≈ 17%. |
| Measured and reported | Proposal slide 1 reports 5.5–18.7 seconds **per response** with batch size one. The completed A40 scheduling comparison is reported qualitatively because paired elapsed times are unavailable here. |

## Related work and presentation sources

- **Synergy** — Mohan et al., *Looking Beyond GPUs for DNN Scheduling on Multi-Tenant Clusters* (OSDI 2022). Slide 10 places the queue and work handoff in one diagram. Figure 2 follows a batch between this project’s rank 0 and one GPU. [Talk slides, p. 10](https://files.usenix.org/s3fs-public/cdn/osdi22_slides_mohan.pdf#page=10) · [Paper](https://www.usenix.org/conference/osdi22/presentation/mohan)
- **Orca** — Yu et al., *Orca: A Distributed Serving System for Transformer-Based Generative Models* (OSDI 2022). Figure 3 shows the effect of unequal request lengths inside a batch. This project assigns whole prompt batches across GPUs. [Paper, Fig. 3](https://www.usenix.org/system/files/osdi22-yu.pdf#page=5) · [USENIX talk](https://www.usenix.org/conference/osdi22/presentation/yu)
- **AlpaServe** — Li et al., *AlpaServe: Statistical Multiplexing with Model Parallelism for Deep Learning Serving* (OSDI 2023). Slides 10–12 preserve GPU row identities across scheduling illustrations. Figure 3 uses fixed worker rows and a common time axis. [Talk slides, pp. 10–12](https://docs.google.com/presentation/d/1rvhyccE5tiEXAM830uYz4qm2IGOJthLi0QCmbw3a0o0/edit?usp=sharing) · [Paper](https://www.usenix.org/conference/osdi23/presentation/li-zhouhan)

## Files and publication

`index.html`, `assets/`, and `figures/` are the complete static site. GitHub Pages can serve these files from the root of `main`. The archive includes this repository’s Git bundle and a `publish.command` launcher for the authorized public repository `USC-BOBBY-KIM/csci596-mpi-steering`. The launcher uses GitHub CLI authentication and prints the public URL after verifying the deployed files.

To regenerate the three diagrams, install Matplotlib and run `python scripts/draw_figures.py`. To export a self-contained presentation, run `python scripts/export_page.py /path/to/presentation.html`.

The presentation bundles STIX General for consistent offline typography. Its license is in [assets/LICENSE-STIX.txt](assets/LICENSE-STIX.txt).
