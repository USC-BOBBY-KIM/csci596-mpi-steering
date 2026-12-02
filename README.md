# GPU idle time in cross-lingual steering

Juann Kim · University of Southern California · CSCI 596 · Fall 2026

I study how a persona vector learned in one language changes a model’s answers in another. For this project I compared a static SLURM job array with a dynamic MPI queue for generating variable-length responses on A40 GPUs.

Open `index.html` to read or present the project. The comparison sits directly under the opening paragraph. Both schedules use the same axis and worker order. The notes beneath the outcome contain the original proposal figures and related work. The site works offline and uses plain HTML and CSS.

## One-minute talk

| Time | Point to | Speaker notes |
| --- | --- | --- |
| 0–18 s | Opening paragraph | I use persona vectors to study how behavior transfers between languages. English-to-Swahili steering was stronger than the reverse, so I test both directions. Eight languages give me 64 pairs. My original code generated one response at a time, taking 5.5 to 18.7 seconds on an A40. |
| 18–42 s | Rank 1 in both plots | I first split prompts into fixed SLURM jobs. Look at rank one on the left. It runs out of prompts while rank four is still generating. I applied the MPI manager–worker pattern from class. Each GPU that finishes a batch asks rank zero for more work. |
| 42–60 s | Finish line on the right, then the sentence below | In the proposal example, the finish moves from ten to 8.3 units, about 17 percent less time. In my A40 runs, the workers spent less time idle and the last response arrived sooner. |

## Experiment and figure

The baseline A40 logs summarized on proposal slide 1 give **5.5–18.7 seconds per response** at batch size one. Testing all ordered source and target language pairs, including the diagonal, gives nine conditions at three languages and 64 at eight.

Rank 0 keeps the pending queue on the CPU and is the only process that writes results. A GPU worker requests a batch of *k* prompts, generates responses and sends its results back. E1 uses natural response lengths.

The two plots redraw **the E1 schematic on proposal slide 4**. Each rank begins with one arbitrary unit of model loading. Static compute times are 5, 8, 6 and 9 units. Dynamic compute times are 7 units for each of the four workers. The finish lines are 10.0 and approximately 8.3, giving (10.0 − 8.3) / 10.0 ≈ 17% in this example. The completed A40 experiment reduced idle time and makespan. Paired wall-clock measurements are unavailable here, so the empirical comparison is reported qualitatively.

## Related work

- Mohan et al., *Looking Beyond GPUs for DNN Scheduling on Multi-Tenant Clusters* (OSDI 2022). Synergy’s design slide follows work through the queue and scheduler. [Slide 10](https://files.usenix.org/s3fs-public/cdn/osdi22_slides_mohan.pdf#page=10) · [Paper](https://www.usenix.org/conference/osdi22/presentation/mohan)
- Yu et al., *Orca: A Distributed Serving System for Transformer-Based Generative Models* (OSDI 2022). Figure 3 illustrates requests finishing at different iterations within a batch. [Figure 3](https://www.usenix.org/system/files/osdi22-yu.pdf#page=5) · [Talk](https://www.usenix.org/conference/osdi22/presentation/yu)
- Li et al., *AlpaServe: Statistical Multiplexing with Model Parallelism for Deep Learning Serving* (OSDI 2023). The presentation keeps the same GPU rows in view across different model placements. [Slides 10–12](https://docs.google.com/presentation/d/1rvhyccE5tiEXAM830uYz4qm2IGOJthLi0QCmbw3a0o0/edit?usp=sharing) · [Paper](https://www.usenix.org/conference/osdi23/presentation/li-zhouhan)

## Build and publish

`index.html`, `assets/` and `figures/` make up the static site. GitHub Pages can serve the root of `main`. The downloadable project archive includes the Git history in `project.bundle` and a Mac launcher, `publish.command`, for the public repository `USC-BOBBY-KIM/csci596-mpi-steering`. It uses GitHub CLI authentication and prints the public URL after verifying the deployed files.

To redraw the two panels, run `python scripts/draw_figures.py` with Matplotlib installed. To make a standalone HTML file, run `python scripts/export_page.py /path/to/presentation.html`. The bundled Latin Modern Sans faces match the family in the project proposal. Font credits and license are in [assets/fonts/NOTICE.txt](assets/fonts/NOTICE.txt).
