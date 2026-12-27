# Third-party notices

SACI includes or builds on the following components. Each remains under its own license.

| Component | Use | License |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Inference engine | MIT |
| [llama-cpp-2](https://github.com/utilityai/llama-cpp-rs) | Rust bindings for the engine | MIT or Apache-2.0 |
| [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) by Alibaba Cloud | Optional saci-compact decoder, converted to GGUF and quantized to Q8_0. The model package includes LICENSE-QWEN. | Apache-2.0 |
| [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) by Alibaba Cloud | Base weights of the `saci-4b-*` model packages, converted and quantized; the rotated packages (`saci-4b-q4`, `saci-4b-small`, `saci-4b-q5`, `saci-4b-rot64-qkv8`) are modified as described in each package's COMPRESSION.md | Apache-2.0 |
| [Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) by Alibaba Cloud, in the 4-bit GGUF version by [Unsloth](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF) | Weights of the optional `saci-moe` model and its subject files; modified: only part of the built-in experts of each layer is kept, and the direction behind refusals is removed from the weights | Apache-2.0 |
| Rust crates listed by the program's dependency manifest | Libraries | MIT, Apache-2.0 or BSD |

SACI's own components, including its reading method, selector weights, runtime and assistant, are
proprietary. See [LICENSE.md](LICENSE.md).
