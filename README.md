# Keeping GPUs busy between prompts

Juann Kim · University of Southern California · CSCI 596

I study whether a change to an LLM’s behavior transfers from one language to another. This project compares a static SLURM job array with a pull-based MPI scheduler for variable-length generation on A40 GPUs.

On GitHub Pages, open [the presentation](https://usc-bobby-kim.github.io/csci596-mpi-steering/) and select **Present** for the three-screen walkthrough. For an offline copy, open `index.html` directly. Use the arrow keys or the on-screen controls to advance and **Esc** to return to the page. The site also works as a single scrolling page with JavaScript disabled.

## One-minute walkthrough

| Time | Screen | Speaker notes |
| --- | --- | --- |
| 0–15 s | Research | I study whether steering a model’s behavior in English carries over to a language like Swahili. With eight languages there are 64 directions to test. My original pipeline generated one prompt at a time, and responses took 5.5 to 18.7 seconds each. |
| 15–40 s | Scheduling | With a static split, some GPUs finished their prompts while others were still generating. The hatching shows that wait. I applied the MPI master–worker pattern we learned in class. Rank zero holds a queue, and when a GPU finishes a batch, it immediately asks for the next one. |
| 40–60 s | Result | In my A40 runs, this reduced waiting and the workload finished sooner. In the proposal illustration, the finish line moves from 10 to 8.3 normalized units, about 17 percent less elapsed time. |

## Reading the numbers

| Item | Source | Meaning |
| --- | --- | --- |
| 5.5–18.7 s | Original A40 SLURM logs, summarized on proposal slide 1 | Time to generate one response at batch size one |
| Less waiting and a shorter run | Completed A40 experiment, reported by the project author | Direction of the static versus dynamic scheduling effect |
| 10.0 → 8.3 units, approximately 17% shorter | E1 schematic on proposal slide 4, reproduced under the page’s figure notes | Illustrated makespan reduction, calculated as (10.0 − 8.3) / 10.0 |

The fixed and dynamic timelines share an axis. Each row has one unit of model loading. The static compute segments span 5, 8, 6 and 9 units. The dynamic segments span 7 units each.

## Running the site

Open `index.html` in a browser. The page, styles, presentation controls and source figure are included in that file. For GitHub Pages, publish the root of the `main` branch.
