# SACI

A local assistant for documents, spreadsheets and coding projects. Add experts as you need them and teach SACI the corrections you want it to remember. The installer includes 4B parameters. The 27B setup requires separate local files.

[Website](https://runsaci.com/) · [Quick start](https://runsaci.com/docs.html#start) · [Experts](https://runsaci.com/experts.html) · [Latest release](https://github.com/PedroBSB/saci/releases/latest)

## Install

**macOS, Linux or Android with Termux**

```sh
curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex
```

Run `saci` in a terminal or `saci web` in a browser. After the initial download, you can work offline.

Already using SACI? Run `saci update` or type `/update` in chat, then restart. [How update prompts work](https://runsaci.com/docs.html#updates)

## Solve a multi-step problem in SACI 1.0.3

Try `saci solve --transfer` for English word problems with a whole-number answer. Give it the question alone. SACI uses the local 4B model to propose calculations and shows the equation, intermediate steps and unused numbers. The mode is experimental and requires no equation pack. Ordinary `saci solve` still runs without a model.

```sh
saci pull saci-4b-q4-qkv5-abl
saci solve --transfer --json "A seed bank receives 14 boxes of 25 packets. After setting aside 30 packets, it splits the rest equally among 8 sites. How many packets does each site get?"
```

The calculation is `(14 × 25 − 30) ÷ 8 = 40` packets per site. **All transfer answers are unverified.** Check the quantities, units and operation order. In JSON, read `status` first. An answer has `status` set to `unverified` and a number in `solution.answer`. An abstention has `status` set to `abstained` and a null solution.

The planner answered 517 of 600 quantitative questions correctly across 100 fields. It made 50 errors and declined 33 answerable questions. It also answered three of 100 controls that lacked enough information. [See the test scope, uncertainty and live results](https://github.com/PedroBSB/saci/releases/tag/v1.0.3).

## Check an integer calculation without the planner

Run the following commands in a terminal. The ten built-in quantitative experts work offline without a model download.

```sh
saci solve --list
saci solve "What is 15% of 240?"
saci solve --field transport --json "How far in km does a train go in 45 minutes at 80 km/h?"
```

The first calculation gives `15*240/100 = 36`. The second gives 60 km. Check the displayed equation against the question, especially the units and operand order. An unsupported calculation can return `abstained`. These experts cover [20 specific types of English word problem](https://runsaci.com/docs.html#release-1-0-2). They run only through `saci solve`. Your chat model, automatic routing and the [28 downloadable experts](https://runsaci.com/experts.html) stay unchanged.

For more varied wording, [download the equation pack](https://github.com/PedroBSB/saci/releases/download/v1.0.2/saci-equations-1.0.2.pack) and specify a field. Run from the folder where you saved the pack.

```sh
saci pull saci-4b-q4-qkv5-abl
saci solve --field transport --hybrid saci-equations-1.0.2.pack --json "How far in km does a train go in 45 minutes at 80 km/h?"
```

Hybrid mode compares the learned equation with a second calculation. A fallback from the local 4B carries `status: unverified`. Check the equation and any fallback answer before using it.

## Find a downloadable expert

The [marketplace](https://runsaci.com/experts.html) has 28 resumable downloads across 11 fields. A local suggestion model can pick a candidate before you install anything. It can also decline a weak match. The individual expert decides whether to activate after installation.

```sh
saci expert suggest "Diagnose a failing pytest assertion"
saci --model saci-4b-q4-qkv5-abl expert add debugger-test-smoe-v2
saci expert info debugger-test-smoe-v2
saci --model saci-4b-q4-qkv5-abl expert explain "Write a pytest failure checklist for the Atlas project."
```

Use `/update` to update SACI. Install updated specialists separately. The standard 4B can train 26 of the output heads. The other two require `saci-compact`. Each head stores weights, router features, optimizer state, model identity and probe results. Local continuation retains the original specialist files. Earlier revisions remain available with `/experts load <id-version>`.

For a fresh example, save the [training data](https://runsaci.com/examples/depot.jsonl) as `examples.jsonl` and the [test data](https://runsaci.com/examples/depot-held.jsonl) as `held-out.jsonl`. These samples demonstrate the commands. Evaluate your own examples before relying on a trained revision.

[Search commands](https://runsaci.com/help.html) · [Results and limitations](https://runsaci.com/docs.html#checks-1-0-1) · [Download 1.0.3](https://github.com/PedroBSB/saci/releases/tag/v1.0.3)

## Run a compact specialist

Train a small specialist, inspect its routing and pass the checkpoint to someone who can keep training it. Your main model stays unchanged. The default 4B is the general-purpose option. For a smaller install, the compact model has about 805 MB of weights and two example experts for structured reports.

```sh
saci pull saci-compact
saci --model saci-compact expert pack compact-reports
saci --model saci-compact chat
```

In chat, try `/experts explain Warehouse receiving log for Cedar depot`, `/experts unload receiving-log` and `/experts load receiving-log`. For your own data, put one prompt and answer per line in a JSONL file. For example, one line could be `{"prompt":"When do we inspect crates?","answer":"Before storage."}`.

```sh
saci --model saci-compact expert train depot examples.jsonl
saci --model saci-compact expert correct depot "Where do damaged crates go?" "To the inspection bay."
saci --model saci-compact expert marketplace depot depot-release
```

The folder includes the checkpoint archive, a local registry and a listing for review. Install the archive on the same base model with `saci --model saci-compact expert add <archive.tar.gz>` and train the same ID on new examples to continue. Review token sequences for sensitive material before sharing. Training and packaging stay local.

[Training guide](https://runsaci.com/docs.html#train-expert) · [Share safely](https://runsaci.com/docs.html#share)

## SACI 0.6.1

SACI now shows what it is doing while it works. Web chats start from a small tested one that needs only Python, and pages are checked against their own script. `saci pull saci-moe` checks your computer's memory before it downloads anything, and offers the general knowledge subject in the same step. Four experts have a new tested knowledge card: ICMS inside the price (right answers without and with the card: 3 and 27 of 30), termination by agreement under the CLT (0 and 18 of 30), RAID (15 and 24 of 24), and rate limits (8 and 19 of 24).

Bigger changes to a web chat often fail with the default 4B, and questions that join two facts of a document are weak. The release notes have the numbers.

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.6.1) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## SACI 0.6.0

An optional bigger model that grows by subject. `saci pull saci-moe` installs a core (11.7 GB, plan for 24 GB of memory), and `saci grow` adds general knowledge, Brazilian tax and labour law, or training language models, 2.3 GB each. With all three subjects it got 434 of 600 general knowledge questions right and 610 of 680 mostly calculation questions; the default 4B got 344 and 485. With the experts' knowledge cards it got 337 of 357 expert questions, against 301 for the 4B with the same experts. It does not match the complete Qwen3.6-35B-A3B it was cut from, above all on general knowledge. The default stays the 4B.

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.6.0) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## SACI 0.5.10

SACI now suggests the expert that fits your question, in everyday words, in English or Portuguese. Nine experts are suggested, because each one measurably helps: on 357 questions in their own subjects, SACI got 151 right without them and 301 with them. They have 13 new tested knowledge cards on Brazilian tax and pay, LGPD and GDPR, contracts, LLM training, supply chain and statistics.

If you use the Simples Nacional expert from 0.5.9, update it before January 1, 2027, when the MEI limit changes: `saci expert add finance-tax-simples-smoe-v2`.

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.5.10) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## SACI 0.5.8

SACI now suggests an expert only when installing it was measured to improve SACI's own final answers, and every suggestion states the measurement. In 0.5.8 no catalog expert meets that bar yet, so SACI makes no proactive expert suggestions; experts stay installable from `/search-model` and the [Experts Marketplace](https://runsaci.com/experts.html). Seven experts were retrained (math, quantitative ops, causal models, computer science, LLM training and two finance-tax experts). SQL checks now work on Python 3.10, and mistyped workspace paths resolve inside the working folder. On the frozen 200-question offline set SACI 0.5.8 scores 192/200, the same as 0.5.6.

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.5.8) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## SACI 0.5.7

After SACI suggests improvements to a project, pick the ones you want by number: “Do 1 and 2”, “implement 1, 3” or “do the first two”. SACI implements only those items, checks the project and reports what changed. In 0.5.6 these replies were answered as chat. Before code work starts, SACI names the software-engineering expert to enable or install; after installing it, enter “do it” to rerun the task. Documentation items are now completed as Markdown edits. Project checks stop after `SACI_CHECK_SECONDS` (default 300 s), so a slow test suite no longer stops SACI from responding.

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.5.7) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## SACI 0.5.6

SACI 0.5.6 expands the [Experts Marketplace](https://runsaci.com/experts.html) to **26 verified experts across 13 packs**, adding seven shared-latent Growing MoE `.smoe` experts (3.3 MB Q4_K_M weights each + `.sacik` knowledge cards): **Math Reasoning**, **Quantitative Ops**, **STEM Reasoning**, **Computer Science & Algorithms**, **Supply Chain & Logistics Ops**, **Causal Models & Inference**, and **LLM Trainers & Post-Training**. SACI proactively offers matching catalog experts when your task enters a new domain or complexity tier, and notifies you when verified consensus solutions are ready to distill locally via `saci expert grow` / `/experts grow`.

An independent pure-Rust mathematical reasoning and verification engine checks step-by-step derivations without invoking a shell, paired with entropy-calibrated 4B vs 27B arbitration. On **200 completely fresh, zero-overlap questions**, the frozen 0.5.6 offline worker scored **[192/200 (96.0%)](https://runsaci.com/#offline-results)** with zero errors (**99/100** fresh mixed, **93/100** fresh public; **34/35 = 97.1%** on GSM8K multi-step word problems and **75/75 = 100%** on ARC-Easy).

[Optional consensus](https://runsaci.com/docs.html#consensus) sends eligible prompts to Claude, Codex and Agy and may incur charges. Run `saci trace status` to check whether SACI is saving raw replies locally.

[Release notes and fresh evaluation](https://github.com/PedroBSB/saci/releases/tag/v0.5.6) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## Causal Semantics 1.0.1

The 1.0.1 package preserves the analysis runtime and reference files from 0.1.8 and adds a resumable checklist head for the standard 4B. The original runtime results follow.

Ask whether X causes Y in your CSV and get a verdict (causal, reverse or no path) with the controls to adjust for. On 100 mostly simulated scenarios with a known answer, it passed 266 of 300 runs, up from 108 in 0.1.7. [Example, results and limits](https://runsaci.com/docs.html#causal-discovery) · [Release](https://github.com/PedroBSB/saci/releases/tag/causal-semantics-v0.1.8)

Ask “How can I estimate the causal effect of my ad campaign on sales?” SACI 0.5.6 can recommend [Causal Semantics](https://runsaci.com/experts.html#causal-semantics) or [Causal Models & Inference](https://runsaci.com/experts.html) on the default 4B model or Pro. Install with `saci expert add causal-semantics` or `saci expert add causal-models-smoe`. To use the analysis tools, follow the [runtime setup and worked example](https://runsaci.com/docs.html#causal-semantics).

[401(k) example and results](https://runsaci.com/docs.html#retirement-401k) · [Python script](examples/retirement_401k.py) · [Terminal GIF](examples/retirement_401k.gif)

## Connect your editor

Follow the setup guide for [Word, Excel and PowerPoint](https://runsaci.com/docs.html#office) or [Google Docs, Sheets and Slides](https://runsaci.com/docs.html#google).

[Release checks](https://runsaci.com/docs.html#release-checks) · [Troubleshooting](https://runsaci.com/docs.html#help) · [Report an issue](https://github.com/PedroBSB/saci/issues) · [License](LICENSE.md)
