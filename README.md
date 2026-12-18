# SACI — Collaborative, Fast, Unlimited-Context Local Agents (v0.4.0)

SACI (Superior Automaton for Collaborative Intelligence) runs fast, private AI agents locally on your CPU or GPU with flat 0.28 GB context memory (1M+ tokens, no truncation), modular shared-latent Growing MoE (`.smoe`) experts (**98/100** real-user business benchmark, **19 verified experts**), automatic cross-OS GPU-to-CPU fallback, optional abliterated **Pro 27B Ternary** (`saci-pro-27b-tq1-abl`), collaborative team sharing, and universal cross-OS USB boot.

Install (the program and the default model, about 2.6 GB):

```
curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh        # macOS, Linux, Android (Termux)
irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex             # Windows PowerShell
```

- Website & Experts Marketplace: https://pedrobsb.github.io/saci/ (`site/index.html`, `site/experts.html`, `site/experts.json`)
- User documentation: https://pedrobsb.github.io/saci/docs.html (`site/docs.html`)
- Release notes: [v0.4.0 Release](https://github.com/PedroBSB/saci/releases/tag/v0.4.0) · [Docs: What's new in 0.4.0](https://pedrobsb.github.io/saci/docs.html#release-0-4-0)

To take SACI offline on a **Universal Cross-OS USB drive** (macOS, Linux, Windows, and Android Termux sharing one copy of `model.gguf`, `latent_basis.bin`, and `.smoe` experts):
```
python3 site/prepare-usb.py "/Volumes/FIELD/SACI" \
  --macos-arm64 ./saci-macos-arm64 --linux-x64 ./saci-linux-x64 \
  --android-arm64 ./saci-android-arm64 --windows-x64 ./saci-windows-x64.exe
```
[Universal USB instructions](site/docs.html#usb).

The layout borrows llm.asm’s practice of packaging a native inference engine with its quantized weights. SACI uses its existing GGUF reader and the host operating system. [llm.asm deployment guide](https://github.com/alesha-pro/llm.asm/tree/main/02-baremetal-os#running--deploying)

```
saci read contracts/ -q "Which contract has the earliest renewal date?" --save contracts.smem
saci ask "Which contract has the earliest renewal date?" -m contracts.smem
saci chat --doc ./repo/                           # interactive
saci web                                          # browser chat on http://127.0.0.1:8765/
saci plugins install | serve | token              # Word / Excel / PowerPoint, Google Docs / Sheets / Slides, browser
saci compress big.txt -q "..." --budget 300       # up to 300 selected tokens
saci context status | update | export f | import f | enable | disable | forget
saci do "summarise every PDF in this folder into notes.md"   # plan and run a task (--plan-only to preview)
saci correct "question" "right answer" -m contracts.smem      # remember a correction
saci mcp list | add | tools | call | suggest | search | remove
saci expert list | packs | pack <name> [--from <dir|URL>] | ladder | add <id|file|URL> | share <id> <file.tar.gz> | search <need> | explain <prompt>
saci do --ralph [--until "<check command>"] [--max N] "<task>"   # keep trying until checks pass (auto-escalates L1 -> L2 -> L3 when SACI_EXPERT_ESCALATE=1)
saci trace on | off | clear | status   local activity log of the chat, to improve SACI (next version)
saci chat --continue                              # reopen this folder's last conversation (next version)
# in the chat (next version): /undo  /ralph <task>  /resume  /export [file.md]  /init  /memory [add <note>]
#   /status  /compact  /review  /experts  and your own commands from .saci/commands/<name>.md ($ARGUMENTS)
# every file SACI writes is shown as a diff; SACI.md (or AGENTS.md / CLAUDE.md) is the folder's project memory
saci pull                                         # list models; saci pull <name> | --max-loss 2
saci update                                       # install the newest SACI
saci doctor
```

Browser chat keeps the installed reader loaded and sends each message and its recent conversation to local SACI.
Start `saci web` and open the address it prints. For a chat page created in the CLI, use
`saci web --page chat-saci.html`. Both use the same TypeScript client. Each tab keeps its own
conversation. **New chat** clears it. Use `--port` when you need a different local port.
To use the chat in your own HTML layout, put `<saci-chat></saci-chat>` in its body and pass the file to `--page`.

A reader package can include a trained `reader.lora.gguf` alongside `model.gguf`. SACI checks the
adapter against `reader_update.json` when loading it. A package with a learned request scope activates
the adapter on matching chat or file-generation requests and uses the parent reader for existing
document memory. `saci doctor` reports which mode the selected package uses.

## Plugins: Office, Google Workspace, Browser & Hardware Companions

SACI works inside **Microsoft Word, Excel, and PowerPoint** (`plugins/office`, one HTTPS Office add-in), **Google Docs, Sheets, and Slides** (`plugins/google`, one Apps Script add-on), and **Chrome / Edge / Firefox / Safari** (`plugins/browser`, side-panel extension). Select text, cells, slides, or a web page and insert verified local answers. Every plugin talks to the same authenticated local API (`POST /api/plugin` on `127.0.0.1` with `X-SACI-Token`).

For pocket hardware and microcontrollers (**Flipper Zero** in `plugins/flipper/` and **Arduino / ESP32** in `plugins/arduino/`), lightweight USB-CDC Serial bridges and `SaciClient.h` connect directly to SACI's offline local plugin API running on a host laptop, Raspberry Pi, Android phone, or USB stick.

```
saci plugins install    # once: access token, localhost certificate for Office, registers the Office add-in
saci plugins serve      # chat + plugin API on http://127.0.0.1:8765, Office task pane on https://localhost:8766
saci plugins token      # the token to paste into the Google add-on and the browser extension
```

Only this computer can reach the API. Requests must carry the per-install token, and only plugin origins (Apps Script
sidebars, browser extensions, the Office task pane itself) get CORS headers, so other web pages cannot use the model.
A document longer than one chat turn is read into SACI's memory first (the same long-context reading as `saci read`).
Install steps, use and limits per app: `plugins/office/README.md`, `plugins/google/README.md`,
`plugins/browser/README.md`.

## Plan and execute a task

Start SACI in the folder where you want the results. In Auto mode, an action request prints a
plan and starts working. Each step shows the tool it called and the result. To review the steps
first, enter `/plan <task>` in the interactive CLI, then `/run` or `go ahead`. After a failed
step, `/plan` shows progress and `/run` resumes that plan in the same session.
Shift+Tab cycles execution modes. Ctrl+C interrupts the current operation.

```sh
saci do --plan-only "Read orders.csv, sum the units, write totals.json and verify it against the CSV."
saci do "Read orders.csv, sum the units, write totals.json and verify it against the CSV."
saci do "Search the web for six furniture retailers and build a directory with a saved photo and description for each."
```

A photo directory includes responsive HTML, local copies of credited images and a
`sources.json` file with the summaries, sources and image licenses. It opens offline after the
research pass. For an open-ended popularity request the directory ranks the researched
candidates by English Wikipedia article views across common reporting dates. The page identifies
the measure. Provide a sales, footprint or other ranking criterion in the prompt when needed.
When Brave Search MCP is registered, the directory uses its search results. Built-in web
search uses DuckDuckGo with English Wikipedia as a fallback. To use a SearXNG
instance that serves JSON, set `SACI_SEARCH_URL` to its search endpoint.

## Connect MCP tools

SACI can launch a registered local MCP server over stdio or connect to a Streamable HTTP
endpoint. It reads the server's advertised tools and input schemas before making a call.
During planning it suggests relevant connectors with their registration commands. You can
also ask for suggestions directly. Search, browser automation, GitHub, Microsoft Learn and
shared folders have built-in recommendations. To explore other integrations, search the public
MCP Registry by capability.

```sh
saci mcp suggest "Research furniture stores on the web and test the website in a browser"
saci mcp search "postgres"
saci mcp add files -- npx -y @modelcontextprotocol/server-filesystem "$PWD"
saci mcp add-remote learn https://learn.microsoft.com/api/mcp
saci mcp list
saci mcp tools files
saci mcp call files list_allowed_directories '{}'
saci do "Use the files MCP to list the directories it is allowed to access."
saci mcp remove files
```

Run the registration command for a server you choose. A stdio command needs its executable on
the local PATH (`npx` in the example). For an HTTP server using a bearer token, pass
`--token-env VARIABLE_NAME`; SACI reads the value when it connects. Settings are in
`$SACI_HOME/mcp.json`, defaulting to `~/.saci/mcp.json`. Recommendations run locally.
Registry searches and remote tool calls contact their named services. Auto mode can run a
registered tool advertised as read-only. Other MCP actions prompt for permission. In the
interactive CLI, `/mcp`, `/mcp tools <server>` and `/mcp suggest <task>` are available.

## How it works

* **Support-Vector KV cache.** A learned selector scores each token. The reader retains
  the top K entries, including attention sinks and the question header within the budget.
  The native backend compacts and repositions their keys. The Python research implementation
  can also add log α to attention logits. Reading time grows with the input length.
* **Optional 8-bit memory store (0.1.5).** `SACI_KV=q8_0` stores the retained keys and values as 8-bit blocks
  (llama.cpp `q8_0`, flash attention on): the same perplexity as 16-bit, about half the bytes per token, `.smem`
  states about 45% smaller and 31% lower peak memory on the 4B. It is off by default because it scored lower on our
  everyday-task eval (8.1 vs 8.5). `SACI_KV=<k>,<v>` for developers. If a backend cannot create the quantized store,
  SACI falls back to 16-bit by itself.
* **Daily context update.** With the journal on (`saci context enable`, asked once), SACI keeps
  your prompts, documents and answers locally. The native daily update reads them into
  `profile/personal.smem`. LoRA weight training runs in the separate Python training pipeline
  (the runtime cannot train its 4-bit model yet; `saci context update` updates the memory only).
* **Expert add-ons (next version).** `/search-model <need>` recommends expert add-ons: LoRA adapters trained for one
  subject, listed in `experts.json` next to `models.json` in `$SACI_REGISTRY` and cached in `~/.saci/experts/`.
  `saci expert add <id>` (or a `.tar.gz` package or folder) installs one after checking its checksum; several can be
  installed. They load with the model they were built for, and for each request (on a conversation without
  documents) the router picks at most one: the expert whose word scope scores highest above zero, or none, so the
  base model answers everything else; the chat then says which expert answered. `/experts` and `saci expert list`
  show them; `on`/`off` switch one without removing it; a new version installs next to the old one (the old one is
  switched off, never deleted); `SACI_EXPERTS=off` disables them all. They are built and published with
  `../experts-training/`; design of `/fine-tune` and the marketplace: `FINETUNE-MARKETPLACE.md`. Not to be confused with `/learn-from-experts` and `/ask-expert`, which
  consult an outside expert (Claude, ChatGPT or a person).
* **Portable trained context.** `saci context export me.sacictx` packs settings, adapter,
  posterior, long-term memory (and optionally the journal) into one file.
  `saci context import me.sacictx` restores it on a new installation or machine (existing
  files are backed up first).

## Layout of `~/.saci` (or `$SACI_HOME`)

```
settings.json                    journal opt-in, last update / offer, model, lambda
journal/YYYY-MM-DD.jsonl         prompts, documents, answers (only if opted in)
profile/adapter.safetensors      learned LoRA weights
profile/posterior.safetensors    Laplace posterior (theta*, diagonal precision, history)
profile/personal.smem            long-term Support-Vector memory
profile/manifest.json            model id, number of updates, items, history
models/<id>/                     model.gguf + selector.safetensors + saci.json
mcp.json                         registered MCP servers
experts/                         consulted-expert corrections and preference pairs (/learn-from-experts)
experts/experts.json             cached expert add-ons catalog (/search-model)
trace/YYYY-MM-DD.jsonl           chat activity log (only after `saci trace on`): input, time, outcome, answer
experts/installed/<id>-<version>/ installed expert add-ons (expert.json + expert.lora.gguf; `disabled` = off)
bin/                             the saci program (installer)
```

## Settings (environment variables)

| variable | effect |
|---|---|
| `SACI_HOME` | data folder (default `~/.saci`) |
| `SACI_EXPERTS=off` | do not use installed expert add-ons (next version) |
| `SACI_REGISTRY` | where models (and the expert add-ons catalog) are downloaded from, e.g. a company mirror or `file://` |
| `SACI_KV=q8_0` | 8-bit memory store (default 16-bit); developers: any llama.cpp cache type or `<k>,<v>` |
| `SACI_MOBILE=1` | phone settings (smaller batches, package KV budget) on a desktop |
| `SACI_THREADS` | CPU threads |
| `SACI_SEARCH_URL`, `SACI_BUDGET` | web search endpoint; reading budget |
| `SACI_NO_DAILY=1`, `SACI_NO_UPDATE_CHECK=1`, `SACI_NO_DOWNLOAD=1`, `SACI_NO_QUEUE=1` | turn off the daily update offer, the update check, downloads by task tools, the typing queue |
| `SACI_LLAMA_LOG=1`, `SACI_DEBUG=1` | llama.cpp start-up log; raw model steps (bug reports) |
| `SACI_MODEL`, `SACI_GPU=vulkan`, `SACI_VERSION`, `SACI_NO_SHELL`, `SACI_REPO`, `SACI_DOWNLOAD_BASE` | installer only: model to install, Vulkan GPU build, version, no new shell, fork or mirror |

## Status

| part | state |
|---|---|
| memory (selection, sinks, dilation, budget) | done, parity-tested against the Python reference |
| selector (MLP / linear, safetensors) | done, parity-tested against PyTorch |
| reader, `.smem` states, progress bars, CLI | done |
| daily update | local journal and document memory on the native backend |
| export / import of the trained context | done |
| native inference | GGUF decoder, KV eviction and K-shift, final or intermediate hidden-state selectors |
| model packages | `saci pull <name>` downloads from the configured release registry |
| terminal planning, web research and MCP tool client | available for stdio and Streamable HTTP |
| PDF / DOCX input and OpenAI-compatible server | planned |
| packaging: cargo-dist → GitHub Releases, Homebrew tap (`packaging/saci.rb`), winget | planned |

## Phones

The Android ARM64 CLI runs under Termux. The mobile profile uses the model package's support
budget and decodes at most 64 tokens per native batch. Selection still happens at the trained
segment size. Supply the question with `read -q` for the best chance of retaining its evidence.
Set `SACI_MOBILE=1` to exercise the same profile on a desktop, or `SACI_BUDGET` to test another K.
`SACI_KV=q8_0` halves the memory store on devices short of memory.

Web research and Streamable HTTP MCP connections use `curl` on PATH. A phone can call a remote
MCP server without running that server's software locally. For a stdio connection, the registered
command and its dependencies must run on the device. The generated photo directory opens in a
mobile browser after copying the HTML and its accompanying photo folder together.

Mobile reads and chat use the bounded support set by default. On desktop, reading without a
question also builds a block index. Mobile users can request it with `read --cache`. The index
occupies RAM proportional to document length during construction and retrieval. Large files
are tokenized in UTF-8 chunks of up to 32 KiB. A rare split inside a long word can change BPE
segmentation at that boundary. When journaling is enabled, chunks are recorded under the same
document name.

Run `sh install/bench-phone.sh` with an installed native build and model to measure retrieval
and sampled peak RSS on a handset. See the [device verification record](install/TESTED.md) and
[SV-KV feasibility study](../docs/svkv_feasibility.md).

## Remember a correction

After a factual error, save the corrected answer with the same question and document state. In chat, use `/correct <answer>` after a reply. The app uses the correction in subsequent sessions. Detected tool failures are also recorded in the local profile for that task. A successful retry updates the record.

```sh
saci correct "What is the service interval?" "Every 90 days" -m manual.smem
saci ask "What is the service interval?" -m manual.smem
```

## Develop

```
cargo test                                     # unit + parity tests
python ../export_saci.py --fixture tests/fixtures/parity.json   # regenerate parity fixtures
python ../export_saci.py --base <reasoner> --scorer <svkv.pt> --out ~/.saci/models/saci-reasoner-0.5b
cargo build --release --features llama
```
The default feature set uses a deterministic mock for development. A native build and a
GGUF package with its matching selector are required for mobile inference.

New model packages: build steps (abliteration first, then compression) and release gates (no refusals, quality,
long context) are in [MODEL-RELEASE.md](MODEL-RELEASE.md).

Measured ingestion throughput, indexed answer latency, streaming latency and commands for
repeating the 4B comparison are in the [SV-KV runtime benchmark](../logs/benchmarks/svkv-runtime-20261127/REPORT.md).
