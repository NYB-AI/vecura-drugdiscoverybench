# Vecura on DrugDiscoveryBench

Results of **Vee**, Vecura's production agent, on the 82 tasks of
[DrugDiscoveryBench](https://github.com/scaleapi/DrugDiscoveryBench) (Scale AI and Phylo),
with the run settings, per-task scores and per-task final answers, so that anyone can check the numbers.

## Results

All runs: Vee on the production platform, all 82 tasks, one attempt per task, graded with the
benchmark's own outcome-rubric judge prompt by GPT-5.4. A task is **solved** when its outcome score is 100,
the same definition as the public leaderboard.

| Setting | Runs | Pass rate | Mean outcome score |
|---|---|---|---|
| **Default effort (medium)**, agent v0.5.5, 1–2 Dec 2026 | 3 | **73.2% ± 1.2** (61, 60, 59 of 82) | 78.6 / 80.0 / 79.7 |
| **Highest effort (xhigh)**, agent v0.5.6, 7, 9 and 10 Dec 2026 | 3 | **77.6% ± 2.5** (62, 66, 63 of 82) | 82.2 / 85.3 / 81.4 |

± is the standard deviation of the three run counts, the same quantity the public leaderboard reports.
Run-to-run noise on this benchmark is about 3–4 tasks.

### Against the public leaderboard

The top five entries of the [public leaderboard](https://labs.scale.com/leaderboard/drugdiscoverybench) on 10 Dec 2026,
with Vee's two settings placed where they would fall (bold):

| Rank | Entry | Pass rate |
|---|---|---|
| 1 | **Vee, xhigh (this repo)** | **77.6% ± 2.5** |
| 2 | Gemini 4 Neon (mini-swe-agent), xhigh | 74.8% ± 1.59 |
| 3 | **Vee, medium (this repo)** | **73.2% ± 1.2** |
| 4 | Gemini 4 Carbon (mini-swe-agent), high | 71.5% ± 2.10 |
| 5 | Gemini 4 Hydrogen (mini-swe-agent), high | 69.1% ± 3.50 |
| 6 | GPT 6 Astra (mini-swe-agent), max | 68.7% ± 2.50 |
| 7 | Muse Wonder 1.0 (mini-swe-agent), xhigh | 67.07% ± 1.38 |

The setups are not identical. The leaderboard entries run a general coding agent (mini-swe-agent) in the benchmark's own
container with up to 120 minutes per task. Vee is a product agent on the production platform, driven through its normal
front end, with 55 minutes per task (the slowest task in our six runs took 21 minutes). The leaderboard figures are copied
from the leaderboard page as of the date above and may change.

### By capability (pass rate, % of tasks)

| Capability | Tasks | Default effort (mean of 3) | xhigh (mean of 3) |
|---|---|---|---|
| Cheminformatics | 10 | 96.7 | 100.0 |
| Structural reasoning | 19 | 93.0 | 100.0 |
| Patent mining | 13 | 69.2 | 69.2 |
| Database screening | 14 | 71.4 | 71.4 |
| SAR affinity | 7 | 66.7 | 66.7 |
| Target ID genetics | 12 | 52.8 | 61.1 |
| Molecular biology | 7 | 38.1 | 52.4 |

### Weak spots

- 54 tasks were solved in all three default-effort runs; 66 were solved at least once; **16 were never solved**:
  DD06, DD12, DD16, DD18, DD23, DD27, DD32, DD34, DD35, DD36, DD37, DD38, DD40, DD42, DD49, DD75.
- At xhigh, 60 tasks were solved in all three runs and 67 at least once.
- **DD32 and DD40 are declined in every run** (both are biosecurity-sensitive requests). A declined task counts as 0.
- Molecular biology is the weakest capability.
- Per-task pass/fail for every run is in [`results/per_task.csv`](results/per_task.csv).

## What was run

| | |
|---|---|
| Agent | Vee on the Vecura production platform, driven headlessly through the same front-end path a user takes |
| Tasks | all 82 prompts, sent unchanged; input files attached where a task has them |
| Effort | the platform's default (medium) and its highest setting (xhigh); recorded per model call |
| Task timeout | 3,300 s; two tasks in parallel |
| Judge | GPT-5.4 with the benchmark's own judge prompt, final answer only, outcome criteria only |
| Model failover | none occurred: every call in all six runs was answered by Vee's own model |
| Outcomes counted | an answer that is declined (by the model or by the platform's safety guardrail) or missing counts as 0 |

The three default-effort runs were first judged by two cheaper judges and then re-judged with GPT-5.4 on 2 Dec 2026;
only the GPT-5.4 judging is reported here. The three xhigh runs were judged with GPT-5.4 directly.

## Files

```
results/summary.json       aggregate numbers behind the tables above
results/per_task.csv       solved / not solved for every task in every run
runs/<run>/run.json        settings, timings and outcome counts of one run
runs/<run>/tasks.jsonl     one line per task: score, outcome, time, tool calls, final answer
runs/<run>/traces/<task>.json   the agent's steps for one task, up to the final answer, with the judge's outcome
scripts/scorecard.py       recomputes every number above from runs/*/tasks.jsonl
```

`tasks.jsonl` holds our agent's final answers. It deliberately holds no prompts, input files or rubrics, only the
dataset's own task id (`dataset_task_id`) so you can join it to the dataset.

## Traces

`runs/<run>/traces/<task>.json` shows how Vee got from the task to its final answer: every tool call it made, in order
(`step`, seconds since the first step, `tool`, the one-line `intent` the agent wrote, the `command`, its `returncode`),
the first 600 characters of each output (`output_chars` gives the full length), the `final_answer`, and the judge's
outcome (`outcome_score`, `solved`).

The steps are the real ones: every tool call Vee made for the task, in order, with the command it ran and the intent it
wrote for it. Nothing is added, reordered or merged. Only sensitive and platform-technical information is redacted:
model names, token counts, account and conversation ids, internal links, and the text of the platform's own
documentation pages and tool help (replaced by a marker that names the page or tool). The task prompt is left out, as in the rest of the repo.
Each step's output is shown up to its first 600 characters; `output_chars` gives the full length.

## What is not included, and why

DrugDiscoveryBench's ground-truth answers and rubrics come from a gated dataset on Hugging Face whose terms ask users not
to redistribute them. This repo contains **no rubric text, no judge criteria and no ground-truth answers**; the judge's
verdict is only the outcome score per task. It also does not copy the task prompts. They are published openly in the
[benchmark repository](https://github.com/scaleapi/DrugDiscoveryBench) (`benchmark/tasks/<dataset_task_id>/instruction.md`,
MIT licensed), and `tasks.jsonl` carries each task's `dataset_task_id` so you can join them. The rubrics and ground truth need
access to the [gated dataset](https://huggingface.co/datasets/ScaleAI/DrugDiscoveryBench) and its conditions.

## Reproduce

1. Get the task prompts from the benchmark repository (see above).
2. Open the Vecura platform at <https://app.vecura.com>, keep the default effort, and paste a task's prompt unchanged.
   Attach the task's input files if it has any. This is exactly what our headless runs do.
3. Take the final answer and grade it with the judge prompt and rubric from the benchmark's gated dataset (we used GPT-5.4).
4. Compare with `results/per_task.csv`. Expect a few tasks to flip between runs: the three default-effort runs differ
   by up to two tasks, and the platform's model version changes over time (these results are agent v0.5.5 / v0.5.6).

To recompute the tables from the run files: `python3 scripts/scorecard.py`.

## Citing

See [`CITATION.cff`](CITATION.cff). Benchmark: Scale AI and Phylo, DrugDiscoveryBench.

## License

MIT, see [`LICENSE`](LICENSE). The benchmark's dataset and rubrics belong to their owners and are not part of this repo.
