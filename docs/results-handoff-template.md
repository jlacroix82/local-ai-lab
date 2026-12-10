# Local AI Lab results handoff

Give this template to a local Codex project that produces results for James’s Local AI Lab. The tracker checks the public `main` branch of [`jlacroix82/local-ai-lab`](https://github.com/jlacroix82/local-ai-lab) for new or substantially updated results.

## Instructions for local Codex

1. Prepare an evidence packet when a result is ready for James to review. Include useful failures, regressions, and inconclusive outcomes alongside successful runs.
2. For a new result, draft `notes/NN-short-slug.md` using the next available note number and add a one-sentence entry under **Lab Notes** in `README.md`. For a follow-up, add a dated section to the existing note, state what changed, and preserve the earlier result and evidence.
3. Put small, shareable evidence in `data/<short-slug>/<run-id>/` and charts or screenshots in `media/<short-slug>/`. If artifacts belong in another public project repository, link to their exact commit and file paths from the lab note.
4. Check that every reported number matches the evidence and that links resolve. Remove credentials, private inputs, and sensitive logs or artifacts. Keep drafts local until James clears them for public release.
5. Add or refresh the project row in [Benchmark comparisons](comparisons.md). Give the scorecard local before and after values, the closest outside reference, and what differs in the setup or method. Include checked-quality and resource results when available.
6. Give James the lab note or pull request link and the evidence commit. The tracker can pick up the handoff once the note or its update lands on public `main`.

## Copy this into the results note

```markdown
# <Title that states the finding or question>

- **Status** — Measured / Failed / Inconclusive
- **Run date** — YYYY-MM-DD
- **Run ID** — <unique ID>
- **Suggested section** — Lab Notes / Recipes / Experiments
- **Source revision** — <commit-pinned link to the tested code>

## Finding

<One or two sentences covering the result, baseline, and trade-off.>

## Setup

- **Hardware** — <node count, accelerator, memory, clock or power caps if known>
- **Model** — <exact checkpoint and revision, quantization>
- **Runtime** — <engine, version or commit, launch configuration>
- **Workload** — <test suite or prompts, context, concurrency, sample count>

## Results

| Metric | Baseline | Variant | Unit and measurement conditions |
| --- | --- | --- | --- |
| <metric> | <value> | <value> | <unit, statistic, sample count> |

## Evidence and reproduction

- <Raw CSV or JSON, including failed attempts>
- <Configuration and run command or script>
- <Plots, screenshots, or playable artifacts if applicable>

## Limitations

<What failed, what was excluded, and what remains unknown. Mark missing values
as “not measured” or “not recorded”.>
```

## Extra fields for the local-model game jam

Record the exact brief, starter commit, tool and time budgets, model revision, time to first playable build, and repair turns. Link the first build and any repaired build separately. For each build, record **launch**, **movement**, **scoring**, **round end**, and **restart** as pass, fail, or not tested.
