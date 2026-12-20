# Production replay and eight-hour safety record

The original Hermes client finished eight checked jobs and replayed them successfully on the existing DeepSeek TP8 engine. The replay had at least **66,048 cached opening tokens per worker** and exactly one save each. The median time to the first executed tool was 2.70 seconds. Both waves ended naturally, with 56 model calls and zero preemptions. The first wave already had 445,440 cached opening tokens overall, with a minimum of 0 on a single worker. It took 18.44 seconds to finish, followed by 10.31 seconds for the fully warmed replay. Use this pair to verify service readiness. It cannot establish cold-versus-warm speed or the lifetime of a cache entry. Other projects can displace these tokens.

[Recorded summary](service.json) · [Comparison and test conditions](README.md) · [Experiment accounting](coverage.csv)

## What the monitors saw

From 10:54:29 to 18:54:29 Eastern on 19 December 2026, the eight serving nodes supplied 210,176 node samples. The longest observed interval between consecutive samples on any node was 1.20 seconds. The smallest available RAM reading on any single machine was 10.85 GiB. Peak GPU temperature was 61°C, peak ACPI temperature 64.5°C and the highest sampled GPU clock 1,989 MHz. The serving nodes logged zero swap-outs and zero OOM kills. The swap-in counters advanced by 2,318 pages across the ranks.

The deployment and serving process matched the start of the trial. The [node readings](nodes.csv) use anonymous rank numbers. The [rail readings](rails.csv) report raw hardware counter deltas for each of the two ports per rank. The final preflight checked the 2 GHz caps on all eight ranks and the 6 GiB KV allocation per rank. The 8 GiB available-memory floor and 80°C GPU and 90°C ACPI cutoffs stayed in place. Both rails carried traffic on every rank. No request or response completion errors or out-of-buffer increases were recorded on these rails. The packet sequence counters increased by 29,985,342 in total. That counter alone does not identify packet loss or measure a latency cost.

## Controller observations

The client ran on a separate PGX. A swap-out on that machine stopped a GPU replay. The [component record](../confirmation/components.md) covers the interruption and guarded retry. The serving-node totals above exclude that machine.

The separate Hermes messaging gateway logged two reloads followed by restarts at 11:28 and 13:40 Eastern. Both services were active at final verification. The coding workers used the inference endpoint directly. The first reload overlapped the ordinary chat arm in block two of the initial 64K eight-worker screen. The primary analysis retains it. Removing that whole block as a sensitivity check gives 9.82 versus 7.41 seconds from ready for ordinary chat versus local token reuse, compared with 9.46 versus 7.45 over all four. Neither restart coincided with the later three-edit study. The trial did not identify the initiator of the reloads.

Times and temperatures are sampled observations. The final double replay used the standard Hermes production fixture. It is separate from the controlled coding comparisons.
