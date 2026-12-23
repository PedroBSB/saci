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

## SACI 0.5.9

SACI 0.5.9 adds deterministic domain-aware expert routing with anti-bleed precedence, enables `router_v2`, `expert_v2` and `expert_escalate` by default, and resumes proactive expert suggestions for four experts that passed blind final-answer evaluation under the strict `n ≥ 5` rule (quoting exact numbers): **SME Tax Compliance (Simples/MEI) v2** (6/6 vs 2/6 without), **Tax Reform & Litigation v2** (5/6 vs 4/6 without), **LLM Trainers & Post-Training SMOE** (18/22 vs 15/22 without) and **Computer Science & Algorithms SMOE** (19/22 vs 18/22 without). The other 22 catalog experts stay installable without automatic suggestions until they show blind final-answer gains. Five expert packages ship updated universal domain formula cards (fixing the missing `+ safety_stock` term in Supply Chain MRP). On the untouched 116-question 0.5.8 held-back set, 0.5.9 reverses 0.5.8's 100 → 98 regression to 99 → 101 (+2).

[Release notes and tests](https://github.com/PedroBSB/saci/releases/tag/v0.5.9) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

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

## Causal Semantics 0.1.8

Ask whether X causes Y in your CSV and get a verdict (causal, reverse or no path) with the controls to adjust for. On 100 mostly simulated scenarios with a known answer, it passed 266 of 300 runs, up from 108 in 0.1.7. [Example, results and limits](https://runsaci.com/docs.html#causal-discovery) · [Release](https://github.com/PedroBSB/saci/releases/tag/causal-semantics-v0.1.8)

Ask “How can I estimate the causal effect of my ad campaign on sales?” SACI 0.5.6 can recommend [Causal Semantics](https://runsaci.com/experts.html#causal-semantics) or [Causal Models & Inference](https://runsaci.com/experts.html) on the default 4B model or Pro. Install with `saci expert add causal-semantics` or `saci expert add causal-models-smoe`. To use the analysis tools, follow the [runtime setup and worked example](https://runsaci.com/docs.html#causal-semantics).

[401(k) example and results](https://runsaci.com/docs.html#retirement-401k) · [Python script](examples/retirement_401k.py) · [Terminal GIF](examples/retirement_401k.gif)

## Connect your editor

Follow the setup guide for [Word, Excel and PowerPoint](https://runsaci.com/docs.html#office) or [Google Docs, Sheets and Slides](https://runsaci.com/docs.html#google).

[Release checks](https://runsaci.com/docs.html#release-checks) · [Troubleshooting](https://runsaci.com/docs.html#help) · [Report an issue](https://github.com/PedroBSB/saci/issues) · [License](LICENSE.md)
