# Amazon Ergo GB10 preflight

The target was [Amazon-FMR/Ergo at 5700ec7d](https://huggingface.co/Amazon-FMR/Ergo/tree/5700ec7df58ec686f71aff5705e640c03aa530f9). The two official ARM64 release images were pinned by manifest digest.

| Image | Digest | Packaged source revision |
| --- | --- | --- |
| `lmsysorg/sglang` | `sha256:2bbb1c9c8748a0693c4630c3033fa3693430e6d08fbefa057960f5d406b17863` | `64f2f82a2c42563a978e045ecbc9240cc15bccb3` |
| `vllm/vllm-openai` | `sha256:76fa1e0c83d260a2c2590af53b7a699037bc1f7c2bbcc34f12a6707aabad16bc` | `7fd7b0f9381ec3f4582b0e756eeffe720b6ce6be` |

The tests used ARM64, NVIDIA GB10 SM121, Linux 7.0.0-1024-nvidia and driver 580.178.04. Each GPU probe used a single rank, a 6 GiB container memory limit, four CPU cores of quota and a private network namespace. Both clocks were capped at 2 GHz. The available-memory floor was 8 GiB. The GPU and ACPI cutoffs were 80°C and 90°C. [Recorded guard samples](safety-summary.json)

## Startup checks

Use the released model and tokenizer metadata and mount it read-only. Set `--tp-size 1 --ep-size 1 --context-length 8192 --max-running-requests 1 --mem-fraction-static 0.04 --quantization mxfp4 --load-format safetensors --disable-decode-cuda-graph --disable-prefill-cuda-graph` in the SGLang image. The two recorded cases used automatic backend selection and an explicit `--moe-runner-backend flashinfer_mxfp4 --moe-a2a-backend none`. Both ended at the same platform check before weight loading. The image source file `sglang/srt/arg_groups/model_overrides/ergo.py` has SHA-256 `3809a3be556bcdb34fe5ee30fea8a5322a48c4fbb438f095d4ec7913679483b1`.

The public recipes describe larger NVIDIA hardware. The vLLM launch benchmark used 1K input, 1K output and DSpark with two GB300 trays. Those settings were a proposed next serving screen and were unused for the tests here. [SGLang launch report](https://www.lmsys.org/blog/2026-12-01-amazon-ergo) · [Pinned vLLM recipe](https://github.com/vllm-project/vllm/blob/d98eaeac8a03e3e65c104a96ac6f4c74bfddc8bc/recipes/models/Amazon-FMR/Ergo.yaml)

## Released expert weights

Read the byte ranges for layer 1, experts 0 and 1, and verify SHA-256 before using them. Each expert has a packed uint8 up matrix of shape 4096 × 4096 and down matrix of shape 8192 × 2048. Each input group of 32 weights has one E8M0 scale. The output RMSNorm uses the matching 8,192-element scale vector. [Expert 0 range identity](expert-0-ranges.json) · [Expert 1 range identity](expert-1-ranges.json)

Repack with `prepare_moe_mxfp4_layer_for_marlin` and call the shipped `fused_marlin_moe` with BF16 input, `num_bits=4`, `is_gated=False`, `activation="relu2"`, `no_combine=True` and `no_combine_keep_router_weight=False`. The file `sglang/srt/layers/moe/fused_moe_triton/fused_marlin_moe.py` has SHA-256 `04c0565bd8761ada00b80ca7977e757b24812a1d2d93f7ff6610d2ab4ab82e18`.

Seed the random input with 20261201. Use one and eight rows, with one or two routes per row as recorded. Alternate expert IDs by row and use the first one or two weights from 0.275 and 0.725. Check that substituting 0.125 for all router weights leaves the raw outputs unchanged. Apply per-expert RMSNorm with epsilon 1e-12, multiply by the assigned weight and sum. Compare raw and combined outputs to independent FP32 CPU matrix multiplication over unpacked E2M1 weights. The relative RMS gate was 2%. The dequantized BF16 timing control uses ordinary PyTorch matrix multiplications followed by the same normalization and sum. The kernel timings are CUDA-event medians of seven groups of 24 calls after ten warmup calls. [Packed route checks and raw timing samples](packed-experts.json) · [Latency CSV](expert-latency.csv)

## Model and protocol checks

The deterministic synthetic checkpoint has four layers, 512 hidden dimensions, eight experts, top two routed experts, one dense block and 1,024 vocabulary entries. For vLLM set one sequence, eager execution, Triton attention, explicit Marlin MoE, 512-token context and 16 MiB KV. Use seed 0, prefill 48 token IDs and decode eight greedy tokens. Compare the 55 scored token positions with the independent SGLang Ergo reference. The preset gate is a 90th-percentile absolute log-probability difference below 0.1. vLLM's Ergo Marlin path emulates MXFP8 expert activations, while the reference uses dequantized weights and ordinary matrix multiplications. The receipt retains the largest difference and every scored position. [vLLM synthetic receipt](vllm-synthetic.json)

The parser check uses the released tokenizer identified by SHA-256 and supplied token streams. It checks literal marker handling, thinking-off framing, separating reasoning from visible output, and two complete calls with nested, null and Unicode arguments. The in-memory fixture saves once per call. Streams are replayed one token at a time, in three-token groups and all at once. [Offline protocol checks](offline-protocol.json)

The patched SGLang test used the same synthetic weights, prompt, token count, CPU reference and tolerance. The [GB10 override](sglang-gb10-override.patch) applies only to the serialized MXFP4 checkpoint with explicit Marlin on SM121 and the standard dispatcher. The launch used Triton attention, a 512-token cache pool, one request and eager prefill and decode. The second and third attempts used a 600-second engine watchdog and the cache retained from earlier compilation. The final pass requested prompt log probabilities from position zero and checked the returned token IDs against the prompt and continuation. [SGLang synthetic receipts](sglang-synthetic.json)
