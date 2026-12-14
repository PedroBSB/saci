# Third-party notices

SACI includes or builds on the following components. Each remains under its own license.

| Component | Use | License |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Inference engine | MIT |
| [llama-cpp-2](https://github.com/utilityai/llama-cpp-rs) | Rust bindings for the engine | MIT or Apache-2.0 |
| [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) by Alibaba Cloud | Base weights of the `saci-4b-*` model packages, converted and quantized; the rotated packages (`saci-4b-q4`, `saci-4b-small`, `saci-4b-q5`, `saci-4b-rot64-qkv8`) are modified as described in each package's COMPRESSION.md | Apache-2.0 |
| [ring](https://github.com/briansmith/ring) | TLS and accelerated hashing of installed model files | Apache-2.0 and ISC |
| [SQLite](https://sqlite.org/) | On-device full-text index for saved document tokens | Public domain |
| Rust crates listed by the program's dependency manifest | Libraries | MIT, Apache-2.0 or BSD |

SACI's own components, including its reading method, selector weights, runtime and assistant, are
proprietary. See [LICENSE.md](LICENSE.md).
