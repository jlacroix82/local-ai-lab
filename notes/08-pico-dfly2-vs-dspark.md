# DFly2 and DSpark on Pico at 64K

*Lab Note 08 · November 27, 2026*

I tested a DFly2 prototype in Pico using the official DeepSeek V4.1 Flash 1017 checkpoint on four GB10s. Both profiles completed all ten checked Hermes jobs. At eight concurrent workers, DSpark finished the wave in **66.6 seconds** and the DFly2 prototype took **99.3 seconds**. The prototype produced useful drafts, and generating those drafts added more time than it saved.

![Two panels compare DSpark and the DFly2 reference port. Correct Hermes jobs per hour were 335 versus 124 at C1 and 432 versus 290 at C8. Median first executed tool was 8.9 versus 14.6 seconds at C1 and 60.9 versus 69.0 seconds at C8.](../media/pico-dfly2-hermes-64k.png)

## Checked work at C1 and C8

| Concurrent workers | Drafter | Checked | Elapsed | Correct jobs/hour | Median first model output | Median first tool | End-to-end output |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DSpark | 2/2 | 21.48 s | 335.2 | 7.49 s | 8.88 s | 10.75 tok/s |
| 1 | DFly2 prototype | 2/2 | 58.20 s | 123.7 | 7.51 s | 14.60 s | 3.97 tok/s |
| 8 | DSpark | 8/8 | 66.59 s | 432.5 | 33.24 s | 60.87 s | 13.88 tok/s |
| 8 | DFly2 prototype | 8/8 | 99.27 s | 290.1 | 37.18 s | 68.98 s | 9.23 tok/s |

C1 aggregates two serial jobs per profile, one coding fix and one stateful tool job. Each C8 wave included four of each, with eight overlapping initial model requests in both profiles. The same frozen task prompts were used for both profiles. Initial model requests contained 66,341–66,355 native input tokens, with zero cached tokens on every first turn. Hermes added three wrapper tokens on the prototype because its workspace path differed. Subsequent turns could reuse the session. The jobs ran with greedy sampling, thinking off, and the server’s default generation limit. [Wave measurements](../data/pico-dfly2-hermes/hermes-summary.csv) · [Per-job timings and checks](../data/pico-dfly2-hermes/hermes-jobs.csv)

Hermes returned the same final receipts and used the same tool order in all ten pairs. Every saved state matched, and all five code patches per profile passed independent tests. Four of the five patch pairs matched byte for byte. C8 generated 924 native output tokens with DSpark and 916 with DFly2. The whole-wave rates start at worker release and include prefill, tool calls and checking the final result. First model output is timed from the initial model request. First tool is timed from the start of each Hermes job to the first executed tool.

## Where the prototype spent time

Pico gathers the selected attention latents from target layers 28, 32 and 36, plus the normalized hidden state for the last accepted row. A head-local PyTorch worker uses those inputs and the released DFly2 weights to generate proposals. Pico’s existing 1017 verifier checks the proposals. Both profiles disabled decode step-ahead for this comparison. The DFly2 arm still used Pico’s existing DSpark session and prefill setup. [Pico source](https://github.com/Picom-code/pico-dgx-ds4/tree/f2117916f2a4cac0f79fa41680ebd39bf5d42b51) · [DFly2 draft weights](https://huggingface.co/AngelSlim/DS-V4.1-Flash-DFly2-B6/tree/d08e55a6897b1974307ea9771038838de5986e66) · [Runtime identities](../data/pico-dfly2-hermes/runtime.json)

At long context, the worker took a median **208 ms** to prepare and generate proposals for one entry. Across **50 eight-entry steps**, it took **406 ms**, with a separate median of **9.3 ms** in the worker’s socket read. Those are timings of the reference implementation, including its tensor preparation. In a separate short C1 qualification, the 1017 verifier accepted 82 of 84 checked DFly2 drafts and 80 of 94 checked DSpark drafts. Four short greedy responses in the comparison run matched on visible text and native completion counts. The Hermes pilot uses one C8 wave per profile. [Proposal timings by active entries](../data/pico-dfly2-hermes/draft-worker.csv)

## Resource use

The same four serving nodes used **2 GHz CPU and GPU caps**, an **8 GiB available-memory floor**, a 131,072-token configured context and eight slots. Both RoCE rails recorded activity on every rank. I restored and verified the resident DSpark service after the experiment.

| Drafter | Minimum sampled available RAM | Peak GPU | Peak ACPI |
| --- | ---: | ---: | ---: |
| DSpark | 25.02 GiB | 65°C | 67.8°C |
| DFly2 prototype | 11.15 GiB | 67°C | 69.7°C |

[Per-rank readings](../data/pico-dfly2-hermes/resources.csv) · [Measurement files](../data/pico-dfly2-hermes/) · [Lab index](../README.md)
